"""Study 41: does the lineup app's pick of the starting eleven win more than simpler picks?

Every study before this one measured one part of the app's rating. This one measures the app as a whole: its own
selection (the optimizer's LineupEngine, run by private/app_select on a copy of the engine at a fixed commit) against
the saved eleven and a pick by position rating, and with one of its rules switched off at a time.

Study 37's 19 saved matches, the squads as saved, the saved tactic, the assistant managing. The goalkeeper stays the
match's own; the ten outfield places are filled from the match-day squad's outfield players.
  Part A  the squad's fitness as saved (one state a match);
  Part B  every outfield squad member's fitness drawn, as in a busy run of fixtures: condition 100% (35%) or evenly
          65-99%, sharpness 100% (35%) or evenly 40-99%, jadedness 0 (60%) or evenly 250-900; the goalkeeper fit.
For each state every arm picks an eleven:
  saved        the saved eleven, whatever the state
  by_rating    the lab app's "Pick by position": each slot in turn takes the unused player with the best rating for
               its in-possession position (ties by current ability); fitness not looked at
  app          the lineup app as installed (its standard profile and parameters)
  app_floor70  the app with conditionFloor 0.70 (Study 39's suggestion) in place of 0.85
  app_nofit    the app picking as if every player were fully fit
  app_nofam    the app with no familiarity cost
  app_role08   the app with the role score's share 0.08 (Study 38's fit) in place of 0.30
Each distinct eleven of a state is replayed on the state's seeds, so arms are compared on the same seeds. A chosen man
is put in his slot by moving his whole record (attributes, profile, fitness, ratings) into the roster place that
starts there; the men left over fill the bench places, so everyone in the squad appears once.

  P=port/validation/study41_app_lineup.py
  .venv/bin/python $P build runs/study41-app-lineup [--states 60] [--seeds-a 40] [--seeds-b 4] [--seed 41]
  .venv/bin/python $P pilot runs/study41-app-lineup --workers 6   # input check, results, the worst eleven costs (t >= 3)
  .venv/bin/python $P run runs/study41-app-lineup --workers 6
  .venv/bin/python $P report runs/study41-app-lineup
"""
import argparse, copy, json, math, random, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import study31_player_condition as S31, study37_real_swap as S37, study38_any_slot as S38
from study6_tactics import POS_ATTR

STUDY37 = ROOT / 'runs/study37-real-swap'
SELECT = ROOT / 'private/app_select'
PROFILE = ('pressure', 'professionalism', 'temperament', 'sportsmanship', 'ambition', 'loyalty', 'adaptability')
APP_ARMS = ('app', 'app_floor70', 'app_nofit', 'app_nofam', 'app_role08')
ARMS = ('saved', 'by_rating') + APP_ARMS
CHECK_SEEDS = 40
SEASON = 46


def draw_fitness(rng):
    return [100 if rng.random() < 0.35 else rng.randint(65, 99), 100 if rng.random() < 0.35 else rng.randint(40, 99),
            0 if rng.random() < 0.6 else rng.randint(250, 900)]


def with_fitness(base, side, fit, nums):
    """A copy of the scenario with the drawn fitness {number: [cond %, sharp %, jadedness]} written; the assistant manages."""
    s = copy.deepcopy(base); t = s['teams'][side]; t['in_match'] = 'assistant'; inv = {n: i for i, n in nums.items()}
    for n, (c, sh, j) in fit.items():
        t['players'][inv[int(n)]]['native_profile'].update(condition=c * 100, sharpness=sh * 100, sharpness_secondary=sh * 100, fatigue_raw=j)
    return s


def place_eleven(s, side, m, nums, eleven):
    """Move each chosen man's record into the roster place that starts in his slot; the rest of the outfield squad fills
    the bench places. eleven = the number at each lineup place (the goalkeeper's place keeps its own)."""
    t = s['teams'][side]; inv = {n: i for i, n in nums.items()}; pool = [i for i, _ in m['pool']]
    old = {i: (copy.deepcopy(t['players'][i]['attributes']), copy.deepcopy(t['players'][i]['native_profile'])) for i in pool}
    chosen = {}; used = set()
    for j, (i, g) in enumerate(m['xi']):
        if g == 'GK': continue
        src = inv[eleven[j]]; chosen[i] = src; used.add(src)
    bench = [i for i, j in m['pool'] if j is None]; left = [i for i in pool if i not in used]
    if len(bench) != len(left) or len(used) != len(chosen): raise ValueError(f'eleven {eleven} is not a lineup of distinct squad players')
    chosen.update(zip(bench, left))
    for dst, src in chosen.items():   # cohesion stays with the roster place (the native input's team cohesion range is the starters')
        keep = {x: old[dst][1][x] for x in ('team_cohesion', 'club_cohesion') if x in old[dst][1]}
        t['players'][dst]['attributes'] = copy.deepcopy(old[src][0]); t['players'][dst]['native_profile'] = {**copy.deepcopy(old[src][1]), **keep}
    return s


def by_rating(m, t, nums, worst=False):
    """The lab app's Pick by position over the outfield squad (the goalkeeper's place kept): places in order, each
    taking the unused player with the best (worst=True: the lowest) rating for its in-possession position."""
    ph = t['phases'][0]; used = set(); out = [None] * len(m['xi'])
    for j, (i, g) in enumerate(m['xi']):
        if g == 'GK': out[j] = nums[i]; continue
        attr = POS_ATTR[ph[j]['position']]; sign = -1 if worst else 1
        best = max((p for p, _ in m['pool'] if p not in used),
                   key=lambda p: (sign * t['players'][p]['attributes'][attr], t['players'][p]['native_profile'].get('current_ability') or 0, -p))
        used.add(best); out[j] = nums[best]
    return out


def squad_json(m, t, nums):
    """The match for app_select: slots and players (numbers as Study 38's squads.json), without names."""
    import neutral_study
    import study
    A = study.app(); names = S37.attribute_names(); code = {v: k for k, v in neutral_study.RATING.items()}; ph = t['phases']
    slots = [{'place': j, 'group': g, 'in_possession': {'position': ph[0][j]['position'], 'role': A.ROLES[ph[0][j]['role']]['label']},
              'out_of_possession': {'position': ph[-1][j]['position'], 'role': A.ROLES[ph[-1][j]['role']]['label']}} for j, (i, g) in enumerate(m['xi'])]
    players = []
    for i, n in sorted(nums.items(), key=lambda x: x[1]):
        p = t['players'][i]; at = p['attributes']; pr = p['native_profile']
        players.append({'number': n, 'attributes': {names[x]: max(5, at[x]) / 5 for x in sorted(names)}, 'personality': {x: pr.get(x) for x in PROFILE},
                        'ratings': {code[r]: at[r] for r in sorted(code) if r != 1}, 'age': pr.get('age'), 'current_ability': pr.get('current_ability')})
    return {'slots': slots, 'players': players}


def build(a):
    import study
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    src = json.loads((STUDY37 / 'meta.json').read_text())['matches']; matches, bases, app_matches, states = [], [], [], []
    rng = random.Random(a.seed)
    for k, s in enumerate(src):
        b = A.validate_scenario(A.SAVED_MATCHES.open(s['path']).default); t = b['teams'][s['side']]; xi = [tuple(x) for x in s['xi']]
        m = {'path': s['path'], 'side': s['side'], 'competition': s.get('competition'), 'xi': xi, 'slots': s['slots'], 'pool': S38.squad(t, xi)}
        nums = S38.number_map(m); m['nums'] = {str(i): n for i, n in nums.items()}
        matches.append(m); bases.append(b); app_matches.append({'match': k, **squad_json(m, t, nums)})
        saved = {n: [round((t['players'][i]['native_profile'].get('condition') or 10000) / 100), round((t['players'][i]['native_profile'].get('sharpness') or 10000) / 100),
                     t['players'][i]['native_profile'].get('fatigue_raw') or 0] for i, n in nums.items()}
        states.append({'part': 'A', 'k': k, 'q': 0, 'fitness': saved, 'first_seed': 1, 'nseeds': a.seeds_a})
        for q in range(a.states):
            fit = {n: ([100, 100, 0] if n < len(xi) and xi[n][1] == 'GK' else draw_fitness(rng)) for n in nums.values()}
            states.append({'part': 'B', 'k': k, 'q': q + 1, 'fitness': fit, 'first_seed': 1000 + q * a.seeds_b, 'nseeds': a.seeds_b})
    for n, st in enumerate(states): st['state'] = n
    app_in = {'matches': app_matches, 'states': [{'state': st['state'], 'match': st['k'],
                                                  'fitness': [[n, f[0] / 100, f[1] / 100, f[2]] for n, f in st['fitness'].items()]} for st in states]}
    (out / 'app_input.json').write_text(json.dumps(app_in))
    print(f'{len(states)} states; running the app\'s selection ...', flush=True)
    subprocess.run(['swift', 'run', '-c', 'release', '-q', 'app-select', str(out / 'app_input.json'), str(out / 'app_picks.json')], cwd=SELECT, check=True)
    picks = {p['state']: p for p in json.loads((out / 'app_picks.json').read_text())['states']}
    jobs, nbin = [], 0
    for st in states:
        k = st['k']; m = matches[k]; t = bases[k]['teams'][m['side']]; nums = {int(i): n for i, n in m['nums'].items()}
        elevens = {'saved': [nums[i] for i, _ in m['xi']], 'by_rating': by_rating(m, t, nums), **picks[st['state']]['xi']}
        st['refilled'] = picks[st['state']]['refilled']
        lineups, arms = [], {}
        for arm in ARMS:
            e = elevens[arm]
            if e not in lineups: lineups.append(e)
            arms[arm] = lineups.index(e)
        st['lineups'] = lineups; st['arms'] = arms
        base = bases[k] if st['part'] == 'A' else with_fitness(bases[k], m['side'], st['fitness'], nums)
        if st['part'] == 'A': base = copy.deepcopy(base); base['teams'][m['side']]['in_match'] = 'assistant'
        for lid, e in enumerate(lineups):
            f = bins / f"{st['state']}_{lid}.bin"; f.write_bytes(A.encode_scenario(A.validate_scenario(place_eleven(copy.deepcopy(base), m['side'], m, nums, e))))
            jobs.append(['P', f"L|{st['state']}|{lid}", m['path'], str(f), {}, st['nseeds'], st['first_seed']]); nbin += 1
        if st['part'] == 'A':   # the pilot's check: the worst eleven by position rating
            e = by_rating(m, t, nums, worst=True); st['worst'] = e
            f = bins / f"worst_{k}.bin"; f.write_bytes(A.encode_scenario(A.validate_scenario(place_eleven(copy.deepcopy(base), m['side'], m, nums, e))))
            m['check'] = ['P', f'W|{st["state"]}', m['path'], str(f), {}, CHECK_SEEDS, 1]
        if st['state'] and st['state'] % 200 == 0: print(f"built {st['state']} of {len(states)} states", flush=True)
    meta = {'title': "Study 41: the lineup app's eleven against simpler picks", 'matches': matches, 'arms': ARMS,
            'engine_commit': json.loads((out / 'app_picks.json').read_text()).get('engine_commit'),
            'fallbacks': json.loads((out / 'app_picks.json').read_text()).get('fallbacks'), 'seed': a.seed}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'design.json').write_text(json.dumps({'states': states}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f"{len(matches)} matches, {len(states)} states, {nbin} distinct elevens, {sum(j[5] for j in jobs)} replays")
    differ = {arm: sum(st['arms'][arm] != st['arms']['app'] for st in states if st['part'] == 'B') for arm in ARMS}
    print('Part B states where the arm\'s eleven differs from the app\'s:', differ)


def pilot(a):
    import overnight
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text())
    states = json.loads((out / 'design.json').read_text())['states']; d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = []
    import study
    A = study.app()
    for st in [s for s in states if s['part'] == 'B'][:3] + [s for s in states if s['part'] == 'A'][:1]:
        m = meta['matches'][st['k']]; side = m['side']; nums = {int(i): n for i, n in m['nums'].items()}; inv = {n: i for i, n in nums.items()}
        saved = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default)['teams'][side]['players']
        lid = max(st['arms'].values()); e = st['lineups'][lid]
        got = S31.host_dump(m['path'], out / 'bins' / f"{st['state']}_{lid}.bin", d / f"{st['state']}_{lid}.json")['teams'][side]['players']
        for j, (i, g) in enumerate(m['xi']):
            n = e[j]; src = inv[n]; want_at = [max(5, x) for x in saved[src]['attributes'][:20]]; have_at = [max(5, x) for x in got[i]['attributes'][:20]]
            if want_at != have_at: bad.append(f"state {st['state']} place {j}: attributes are not number {n}'s")
            if st['part'] == 'B' and g != 'GK':
                c, sh, jd = st['fitness'][str(n)]
                if abs(got[i]['profile'][15] - c * 100) > 5: bad.append(f"state {st['state']} place {j}: condition {got[i]['profile'][15]}, expected {c * 100}")
                if abs(got[i]['profile'][18] - jd) > 1: bad.append(f"state {st['state']} place {j}: jadedness {got[i]['profile'][18]}, expected {jd}")
    print(f'Input check (4 states, every place): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    a_states = [s for s in states if s['part'] == 'A'][:6]; b_states = [s for s in states if s['part'] == 'B'][:60]
    want = {f"L|{s['state']}|" for s in a_states + b_states}
    pj = [j for j in jobs if any(j[1].startswith(w) for w in want)] + [meta['matches'][s['k']]['check'] for s in a_states]
    pj = [j[:5] + [min(j[5], CHECK_SEEDS)] + j[6:] for j in pj]
    (out / 'jobs.json').write_text(json.dumps(pj))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    import league
    rows = S31.rows_of(out); res = {}
    for r in rows:
        me = meta['matches'][0]['side']
        parts = r['cond'].split('|'); st = states[int(parts[1])]; side = meta['matches'][st['k']]['side']
        res[(r['cond'], r['seed'])] = league.xpts(r['xg'][side], r['xg'][1 - side])
    expected = sum(j[5] for j in pj); played = len(rows)
    diffs = []
    for s in a_states:
        sv = s['arms']['saved']
        for seed in range(1, CHECK_SEEDS + 1):
            x, y = res.get((f"W|{s['state']}", seed)), res.get((f"L|{s['state']}|{sv}", seed))
            if x is not None and y is not None: diffs.append(x - y)
    mean = sum(diffs) / len(diffs) if diffs else 0; se = math.sqrt(sum((x - mean) ** 2 for x in diffs) / max(1, len(diffs) - 1) / max(1, len(diffs)))
    print(f'Results for {played / expected:.1%} of the {expected} pilot replays (need 98%)')
    print(f'Check: the worst eleven by position rating against the saved eleven: {mean:+.3f} xPts a game (SE {se:.3f}, {len(diffs)} pairs; need t <= -3)')
    ok = not bad and played >= 0.98 * expected and diffs and mean / se <= -3
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- report ----
def paired(states, res, arm, ref, part, measure):
    """Per state the mean over its seeds of arm - ref; returns (mean, SE over states, states, share of states where the
    elevens differ, mean over those states only, its SE)."""
    per, per_diff = [], []
    for st in states:
        if st['part'] != part: continue
        la, lr = st['arms'][arm], st['arms'][ref]; xs = []
        for seed in range(st['first_seed'], st['first_seed'] + st['nseeds']):
            x, y = res.get((st['state'], la, seed)), res.get((st['state'], lr, seed))
            if x is not None and y is not None: xs.append(x[measure] - y[measure])
        if not xs: continue
        v = sum(xs) / len(xs); per.append(v)
        if la != lr: per_diff.append(v)
    ms = lambda v: (sum(v) / len(v), math.sqrt(sum((x - sum(v) / len(v)) ** 2 for x in v) / max(1, len(v) - 1) / len(v))) if len(v) > 1 else (float('nan'), float('nan'))
    m, se = ms(per); md, sed = ms(per_diff)
    return m, se, len(per), len(per_diff) / max(1, len(per)), md, sed


def report(a):
    import league
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); states = json.loads((out / 'design.json').read_text())['states']
    res = {}
    for r in S31.rows_of(out):
        if not r['cond'].startswith('L|'): continue
        _, s, lid = r['cond'].split('|'); st = states[int(s)]; side = meta['matches'][st['k']]['side']; o = 1 - side
        gf, ga = r['score'][side], r['score'][o]
        res[(int(s), int(lid), r['seed'])] = {'xPts': league.xpts(r['xg'][side], r['xg'][o]), 'xGD': r['xg'][side] - r['xg'][o],
                                              'Pts': 3 if gf > ga else 1 if gf == ga else 0, 'xGF': r['xg'][side], 'xGA': r['xg'][o]}
    L = [f"# {meta['title']}", '', f"{len(res)} replays; the app's engine at commit {meta.get('engine_commit')}. Differences are per game, "
         f"averaged first over each state's seeds and then over states (SE over states); a season is {SEASON} matches.", '']
    if meta.get('fallbacks'): L += ['Roles the app\'s catalogue lacks at a slot (another of its roles used there): ' + '; '.join(meta['fallbacks']), '']
    an = {}
    for part, title in (('A', 'Part A: fitness as saved'), ('B', 'Part B: fitness drawn, as in a busy run of fixtures')):
        for ref in ('app', 'by_rating'):
            L += [f'## {title}: each arm against {ref}', '', '| Arm | xPts a game (SE) | t | a season | xGD (SE) | real points (SE) | elevens differ | xPts where they differ (SE) |',
                  '|---|---|---|---|---|---|---|---|']
            for arm in ARMS:
                if arm == ref: continue
                m, se, n, share, md, sed = paired(states, res, arm, ref, part, 'xPts')
                g, gse, *_ = paired(states, res, arm, ref, part, 'xGD'); p, pse, *_ = paired(states, res, arm, ref, part, 'Pts')
                an[f'{part}|{arm}|{ref}'] = {'xPts': [m, se], 'xGD': [g, gse], 'Pts': [p, pse], 'states': n, 'differ': share, 'xPts_differ': [md, sed]}
                L.append(f'| {arm} | {m:+.4f} ({se:.4f}) | {m / se if se else float("nan"):+.1f} | {m * SEASON:+.2f} | {g:+.4f} ({gse:.4f}) | '
                         f'{p:+.4f} ({pse:.4f}) | {share:.0%} of {n} | {md:+.4f} ({sed:.4f}) |')
            L.append('')
    # how different the elevens are
    L += ['## How far the elevens differ from the app\'s (Part B)', '', '| Arm | Outfield places with another man, mean | States refilled (floor left too few) |', '|---|---|---|']
    for arm in ARMS:
        ds = [sum(1 for x, y in zip(st['lineups'][st['arms'][arm]], st['lineups'][st['arms']['app']]) if x != y) for st in states if st['part'] == 'B']
        ref_ = sum(1 for st in states if st['part'] == 'B' and st.get('refilled', {}).get(arm))
        L.append(f'| {arm} | {sum(ds) / len(ds):.2f} | {ref_ if arm in APP_ARMS else ""} |')
    L += ['', '## Fitness of the chosen starters (Part B, mean over states)', '', '| Arm | Condition | Sharpness | Jadedness | Starters below 75% condition |', '|---|---|---|---|---|']
    for arm in ARMS:
        cs, ss, js, low = [], [], [], 0
        for st in states:
            if st['part'] != 'B': continue
            e = st['lineups'][st['arms'][arm]]; xi = meta['matches'][st['k']]['xi']
            for j, n in enumerate(e):
                if xi[j][1] == 'GK': continue
                c, sh, jd = st['fitness'][str(n)]; cs.append(c); ss.append(sh); js.append(jd); low += c < 75
        nst = sum(1 for st in states if st['part'] == 'B')
        L.append(f'| {arm} | {sum(cs) / len(cs):.1f}% | {sum(ss) / len(ss):.1f}% | {sum(js) / len(js):.0f} | {low / nst:.2f} a match |')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'analysis.json').write_text(json.dumps(an)); print('\n'.join(L))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--states', type=int, default=60); b.add_argument('--seeds-a', type=int, default=40)
    b.add_argument('--seeds-b', type=int, default=4); b.add_argument('--seed', type=int, default=41)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
