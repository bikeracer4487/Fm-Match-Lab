"""Study 44: the size of the familiarity cost, in play (the lineup app charges 0.05 attribute points a position-rating
point below 20, held at 5, `familiarityCost`; Study 38 fits 0.047 (SE 0.005), Study 42 0.025 (SE 0.006)), and the app's
four emphasis cells from Study 40, in play.

Study 41's design on the app as it is now (LineupEngine at the commit in private/app_select/ENGINE_COMMIT, run by its
`app-select-cost` harness). Study 37's 19 saved matches, the squads as saved, the saved tactic, the assistant managing;
the goalkeeper stays the match's own. Two kinds of state, half each:
  T  tired: every outfield squad member's condition, sharpness and jadedness drawn as Study 41's Part B; goalkeeper fit;
  M  men missing: everyone at full fitness, and two, three or four of the saved eleven's outfield starters (drawn) not
     available to any arm: the app is told they are injured; in the replay their records are gone and the last
     substitutes' places hold copies of the match's goalkeeper instead, whom the assistant does not bring on outfield
     (0 of 410 substitutions in a test; the squad size record, roster_size, does not keep a man off the bench, and a
     man at 10% condition still came on in 51 of 439).
Arms, each the app's pick with one thing changed:
  fam000, fam0125, fam025, fam0375, fam050 (the app now), fam075   familiarityCost.perPoint 0 to 0.075, heldAt 5
  nocells                                                            the standard profile with "labEmphasis": {}
Each distinct eleven of a state is replayed on the state's four seeds; arms that pick the same eleven share them. When
the floors leave a slot unfilled the harness keeps the app's picks and fills the rest with the floors off (Study 41).

States are numbered in the order (i, kind) with i the state's number within its kind, and each is drawn from its own
random stream, so `build --states N` on a folder that already has fewer states keeps them and adds the rest.

  P=port/validation/study44_cost_size.py
  .venv/bin/python $P build runs/study44-cost-size --states 200          # states of each kind (the pilot)
  .venv/bin/python $P pilot runs/study44-cost-size --workers 10          # checks; differ shares; run size
  .venv/bin/python $P build runs/study44-cost-size --states 2500         # extend to the run's size (Study 44: 2500)
  .venv/bin/python $P run runs/study44-cost-size --workers 10
  .venv/bin/python $P report runs/study44-cost-size                      # report.md, analysis.json, states.jsonl
"""
import argparse, copy, json, math, random, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import study31_player_condition as S31, study38_any_slot as S38, study41_app_lineup as S41

STUDY37 = ROOT / 'runs/study37-real-swap'
SELECT = ROOT / 'private/app_select'
COST = {'fam000': 0.0, 'fam0125': 0.0125, 'fam025': 0.025, 'fam0375': 0.0375, 'fam050': 0.05, 'fam075': 0.075}
ARMS = tuple(COST) + ('nocells',)
REF = 'fam050'
KINDS = {'T': 'tired', 'M': 'men missing'}
SEEDS = 4
FIRST_SEED = {'T': 20000, 'M': 60000}
CHECK_SEEDS = 40
SEASON = 46
RATING_CODE = {'GK': 'GK', 'DL': 'DL', 'DR': 'DR', 'DC': 'DC', 'DCL': 'DC', 'DCR': 'DC', 'WBL': 'WBL', 'WBR': 'WBR', 'DM': 'DM',
               'DMC': 'DM', 'DML': 'DM', 'DMR': 'DM', 'ML': 'ML', 'MR': 'MR', 'MC': 'MC', 'MCL': 'MC', 'MCR': 'MC', 'AML': 'AML',
               'AMR': 'AMR', 'AMC': 'AMC', 'AMCL': 'AMC', 'AMCR': 'AMC', 'ST': 'ST', 'STC': 'ST', 'STL': 'ST', 'STR': 'ST'}
OUTFIELD = ('DL', 'DC', 'DR', 'WBL', 'WBR', 'DM', 'ML', 'MC', 'MR', 'AML', 'AMC', 'AMR', 'ST')


def place(s, side, m, nums, eleven, missing):
    """Study 41's placing (each chosen man's record moved into the roster place that starts in his slot; the others fill
    the substitutes' places), with the last substitutes' places, as many as men are missing, holding copies of the
    match's goalkeeper in place of the missing men."""
    t = s['teams'][side]; inv = {n: i for i, n in nums.items()}; pool = [i for i, _ in m['pool']]; n = len(t['players'])
    old = {i: (copy.deepcopy(t['players'][i]['attributes']), copy.deepcopy(t['players'][i]['native_profile'])) for i in pool}
    gk = next(i for i, g in m['xi'] if g == 'GK'); keeper = (copy.deepcopy(t['players'][gk]['attributes']), copy.deepcopy(t['players'][gk]['native_profile']))
    chosen, used = {}, set()
    for j, (i, g) in enumerate(m['xi']):
        if g == 'GK': continue
        src = inv[eleven[j]]
        if eleven[j] in missing: raise ValueError(f'eleven {eleven} fields missing man {eleven[j]}')
        chosen[i] = src; used.add(src)
    bench = sorted(i for i, j in m['pool'] if j is None); left = [i for i in pool if i not in used]
    ok = [i for i in left if nums[i] not in missing]; out = [i for i in left if nums[i] in missing]
    if len(bench) != len(left) or len(used) != len(chosen): raise ValueError(f'eleven {eleven} is not a lineup of distinct squad players')
    if out and bench[-len(out):] != list(range(n - len(out), n)): raise ValueError('the last roster places are not substitutes')
    chosen.update(zip(bench, ok + out))
    for dst, src in chosen.items():
        keep = {x: old[dst][1][x] for x in ('team_cohesion', 'club_cohesion') if x in old[dst][1]}
        rec = keeper if nums[src] in missing else old[src]
        t['players'][dst]['attributes'] = copy.deepcopy(rec[0]); t['players'][dst]['native_profile'] = {**copy.deepcopy(rec[1]), **keep}
    return s


def draw_state(seed, kind, i, k, m, nums):
    rng = random.Random(f'{seed}|{kind}|{i}'); gk = {nums[x[0]] for x in m['xi'] if x[1] == 'GK'}
    if kind == 'T':
        fit = {n: ([100, 100, 0] if n in gk else S41.draw_fitness(rng)) for n in nums.values()}; missing = []
    else:
        fit = {n: [100, 100, 0] for n in nums.values()}
        starters = [nums[x[0]] for x in m['xi'] if x[1] != 'GK']; missing = sorted(rng.sample(starters, rng.choice((2, 3, 4))))
    return {'kind': kind, 'i': i, 'k': k, 'fitness': fit, 'missing': missing, 'first_seed': FIRST_SEED[kind] + SEEDS * i, 'nseeds': SEEDS}


def build(a):
    import study
    out = Path(a.out).resolve(); A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    old = json.loads((out / 'design.json').read_text())['states'] if (out / 'design.json').exists() else []
    if old and (out / 'meta.json').exists() and json.loads((out / 'meta.json').read_text())['seed'] != a.seed: raise SystemExit('extend with the same --seed')
    src = json.loads((STUDY37 / 'meta.json').read_text())['matches']; matches, bases, app_matches = [], [], []
    for k, s in enumerate(src):
        b = A.validate_scenario(A.SAVED_MATCHES.open(s['path']).default); t = b['teams'][s['side']]; xi = [tuple(x) for x in s['xi']]
        m = {'path': s['path'], 'side': s['side'], 'competition': s.get('competition'), 'xi': xi, 'slots': s['slots'], 'pool': S38.squad(t, xi)}
        nums = S38.number_map(m); m['nums'] = {str(i): n for i, n in nums.items()}
        m['nplay'] = len(t['players']); sq = S41.squad_json(m, t, nums); m['ratings'] = {p['number']: p['ratings'] for p in sq['players']}
        m['slot_pos'] = [[sl['in_possession']['position'], sl['out_of_possession']['position']] for sl in sq['slots']]
        matches.append(m); bases.append(b); app_matches.append({'match': k, **sq})
    states = []
    for i in range(a.states):
        for kind in KINDS:
            k = i % len(matches); m = matches[k]; nums = {int(x): n for x, n in m['nums'].items()}
            states.append(draw_state(a.seed, kind, i, k, m, nums))
    for n, st in enumerate(states): st['state'] = n
    if old and [(s['kind'], s['i'], s['k'], s['missing']) for s in old] != [(s['kind'], s['i'], s['k'], s['missing']) for s in states[:len(old)]]:
        raise SystemExit('the existing states differ from the ones drawn now; build a new study in a new folder')
    app_in = {'matches': app_matches, 'states': [{'state': st['state'], 'match': st['k'], 'missing': st['missing'],
                                                  'fitness': [[n, f[0] / 100, f[1] / 100, f[2]] for n, f in st['fitness'].items()]} for st in states]}
    (out / 'app_input.json').write_text(json.dumps(app_in))
    print(f"{len(states)} states ({len(old)} kept); running the app's selection ...", flush=True)
    subprocess.run(['swift', 'run', '-c', 'release', '-Xswiftc', '-enable-testing', '-q', 'app-select-cost', str(out / 'app_input.json'),
                    str(out / 'app_picks.json')], cwd=SELECT, check=True)
    pk = json.loads((out / 'app_picks.json').read_text()); picks = {p['state']: p for p in pk['states']}
    jobs, nbin = [], 0
    for st in states:
        k = st['k']; m = matches[k]; nums = {int(i): n for i, n in m['nums'].items()}; p = picks[st['state']]
        lineups, arms = [], {}
        for arm in ARMS:
            e = p['xi'][arm]
            if e not in lineups: lineups.append(e)
            arms[arm] = lineups.index(e)
        st['lineups'] = lineups; st['arms'] = arms; st['refilled'] = p['refilled']
        if st['state'] < len(old) and (old[st['state']]['lineups'] != lineups or old[st['state']]['arms'] != arms):
            raise SystemExit(f"state {st['state']}: the app now picks otherwise than when it was built")
        base = S41.with_fitness(bases[k], m['side'], st['fitness'], nums)
        for lid, e in enumerate(lineups):
            f = bins / f"{st['state']}_{lid}.bin"
            if not f.exists(): f.write_bytes(A.encode_scenario(A.validate_scenario(place(copy.deepcopy(base), m['side'], m, nums, e, set(st['missing']))))); nbin += 1
            jobs.append(['P', f"L|{st['state']}|{lid}", m['path'], str(f), {}, st['nseeds'], st['first_seed']])
        if st['state'] and st['state'] % 1000 == 0: print(f"built {st['state']} of {len(states)} states", flush=True)
    for k, m in enumerate(matches):   # the pilot's check, as Study 41's: the worst eleven by position rating against the saved eleven
        b = copy.deepcopy(bases[k]); b['teams'][m['side']]['in_match'] = 'assistant'; t = b['teams'][m['side']]; nums = {int(i): n for i, n in m['nums'].items()}
        for tag, e in (('W', S41.by_rating(m, t, nums, worst=True)), ('S', [nums[i] for i, _ in m['xi']])):
            f = bins / f'check_{tag}_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(place(copy.deepcopy(b), m['side'], m, nums, e, set()))))
            m.setdefault('check', []).append(['P', f'{tag}|{k}', m['path'], str(f), {}, CHECK_SEEDS, 1])
    meta = {'title': 'Study 44: the size of the familiarity cost, in play', 'matches': matches, 'arms': ARMS, 'seed': a.seed,
            'engine_commit': pk.get('engine_commit'), 'parameters': pk.get('parameters'), 'fallbacks': pk.get('fallbacks')}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'design.json').write_text(json.dumps({'states': states}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f"{len(matches)} matches, {len(states)} states, {sum(len(s['lineups']) for s in states)} distinct elevens ({nbin} new), "
          f"{sum(j[5] for j in jobs)} replays; engine {meta['engine_commit']}; fallbacks {meta['fallbacks']}")
    for kind in KINDS:
        ks = [s for s in states if s['kind'] == kind]
        print(f"  {KINDS[kind]}: elevens differ from {REF}'s: " + ', '.join(f"{arm} {sum(s['arms'][arm] != s['arms'][REF] for s in ks) / len(ks):.0%}" for arm in ARMS if arm != REF))


# ---- results ----
def results(out, meta, states):
    import league
    res = {}
    for r in S31.rows_of(out):
        if not r['cond'].startswith('L|'): continue
        _, s, lid = r['cond'].split('|'); st = states[int(s)]; side = meta['matches'][st['k']]['side']; o = 1 - side
        gf, ga = r['score'][side], r['score'][o]
        res[(int(s), int(lid), r['seed'])] = {'xPts': league.xpts(r['xg'][side], r['xg'][o]), 'xGD': r['xg'][side] - r['xg'][o],
                                              'Pts': 3 if gf > ga else 1 if gf == ga else 0, 'xGF': r['xg'][side], 'xGA': r['xg'][o], 'GF': gf, 'GA': ga,
                                              'GmxG': gf - r['xg'][side]}
    return res


def per_state(states, res, arm, ref, measure='xPts', keep=lambda st: True):
    """[(state, mean over its seeds of arm - ref)] for the states `keep` passes and that have results on both."""
    out = []
    for st in states:
        if not keep(st): continue
        la, lr = st['arms'][arm], st['arms'][ref]; xs = []
        for seed in range(st['first_seed'], st['first_seed'] + st['nseeds']):
            x, y = res.get((st['state'], la, seed)), res.get((st['state'], lr, seed))
            if x is not None and y is not None: xs.append(x[measure] - y[measure])
        if xs: out.append((st, sum(xs) / len(xs)))
    return out


def ms(v):
    if len(v) < 2: return float('nan'), float('nan')
    m = sum(v) / len(v); return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def pilot(a):
    import overnight, study
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text())
    states = json.loads((out / 'design.json').read_text())['states']; d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = []
    A = study.app(); checked = 0
    for st in [s for s in states if s['kind'] == 'T'][:3] + [s for s in states if s['kind'] == 'M'][:3]:
        m = meta['matches'][st['k']]; side = m['side']; nums = {int(i): n for i, n in m['nums'].items()}; inv = {n: i for i, n in nums.items()}
        saved = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default)['teams'][side]['players']; nplay = len(saved)
        lid = max(st['arms'].values()); e = st['lineups'][lid]
        got = S31.host_dump(m['path'], out / 'bins' / f"{st['state']}_{lid}.bin", d / f"{st['state']}_{lid}.json")['teams'][side]
        want_count = nplay - len(st['missing'])   # the places from here on hold goalkeeper copies
        sc = place(copy.deepcopy(S41.with_fitness(A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default), side,
                                                  {int(x): v for x, v in st['fitness'].items()}, nums)), side, m, nums, e, set(st['missing']))
        sc = A.validate_scenario(sc)['teams'][side]
        at = lambda p: [max(5, x) for x in p['attributes'][:20]]
        for j, (i, g) in enumerate(m['xi']):
            n = e[j]; checked += 1
            if at(saved[inv[n]]) != at(got['players'][i]): bad.append(f"state {st['state']} place {j}: attributes are not number {n}'s")
            if g != 'GK':
                c, sh, jd = st['fitness'][str(n)]
                if abs(got['players'][i]['profile'][15] - c * 100) > 5: bad.append(f"state {st['state']} place {j}: condition {got['players'][i]['profile'][15]}, expected {c * 100}")
                if abs(got['players'][i]['profile'][18] - jd) > 1: bad.append(f"state {st['state']} place {j}: jadedness {got['players'][i]['profile'][18]}, expected {jd}")
        keeper = at(saved[next(i for i, g in m['xi'] if g == 'GK')])
        for n in st['missing']:   # a missing man's record is nowhere, in the scenario or in the engine's input
            if any(at(p) == at(saved[inv[n]]) for p in sc['players']) or any(at(p) == at(saved[inv[n]]) for p in got['players']):
                bad.append(f"state {st['state']}: missing man {n}'s record is still in the match")
        for q in range(want_count, nplay):
            if at(got['players'][q]) != keeper: bad.append(f"state {st['state']}: roster place {q} is not a goalkeeper copy in the engine's input")
    print(f'Input check (6 states, {checked} places and every missing man): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    checks = [c for m in meta['matches'] for c in m['check']]
    (out / 'jobs.json').write_text(json.dumps(jobs + checks))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    import league
    rows = S31.rows_of(out); played = sum(1 for r in rows if r['cond'].startswith('L|')); expected = sum(j[5] for j in jobs)
    chk = {}
    for r in rows:
        if r['cond'][0] in 'WS':
            tag, k = r['cond'].split('|'); side = meta['matches'][int(k)]['side']; chk[(tag, int(k), r['seed'])] = league.xpts(r['xg'][side], r['xg'][1 - side])
    diffs = [chk[('W', k, s)] - chk[('S', k, s)] for k in range(len(meta['matches'])) for s in range(1, CHECK_SEEDS + 1) if ('W', k, s) in chk and ('S', k, s) in chk]
    cm, cse = ms(diffs)
    subs_on = out_of_squad = keeper_for_injury = 0   # no goalkeeper copy comes on in a state with men missing
    for r in rows:
        if not r['cond'].startswith('L|'): continue
        st = states[int(r['cond'].split('|')[1])]
        if st['kind'] != 'M': continue
        m = meta['matches'][st['k']]
        hurt = {(i[0], i[4]) for i in r.get('injuries', [])}   # (side, minute) of each injury
        for sb in r.get('subs', []):
            if sb[0] != m['side']: continue
            subs_on += 1
            if sb[3] >= m['nplay'] - len(st['missing']):
                gk = next(i for i, g in m['xi'] if g == 'GK')
                if (sb[0], sb[1]) in hurt or sb[2] == gk: keeper_for_injury += 1   # for the keeper, or for a hurt man with no outfield substitute left
                else: out_of_squad += 1
    print(f'Substitutes in the states with men missing: {subs_on}; a goalkeeper copy {keeper_for_injury} times for the keeper or for an injured man '
          f'with no outfield substitute left, {out_of_squad} times otherwise (need 0)')
    bad += ['a goalkeeper copy came on'] * out_of_squad
    print(f'Results for {played / expected:.1%} of the {expected} replays (need 98%)')
    print(f'Check: the worst eleven by position rating against the saved eleven: {cm:+.3f} xPts a game (SE {cse:.3f}, {len(diffs)} pairs; need t <= -3)')
    res = results(out, meta, states); ok_differ = True; per_all = []
    for kind in KINDS:
        ks = [s for s in states if s['kind'] == kind]; share = sum(s['arms']['fam025'] != s['arms'][REF] for s in ks) / len(ks)
        v = [x for _, x in per_state(ks, res, 'fam025', REF)]; per_all += v; m, se = ms(v)
        print(f'{KINDS[kind]}: fam025 picks another eleven than fam050 in {share:.0%} of {len(ks)} states (need 25%); '
              f'fam025 - fam050 {m:+.4f} xPts a game (SE {se:.4f})')
        ok_differ &= share >= 0.25
    m, se = ms(per_all); sd = se * math.sqrt(len(per_all)); need = math.ceil((sd / 0.004) ** 2)
    print(f'Both kinds: fam025 - fam050 {m:+.4f} (SE {se:.4f}, SD a state {sd:.3f}): about {need} states bring the SE to 0.004 '
          f'(average {sum(len(s["lineups"]) for s in states) * SEEDS / len(states):.1f} replays a state: {need * sum(len(s["lineups"]) for s in states) * SEEDS / len(states):,.0f} replays)')
    ok = not bad and played >= 0.98 * expected and diffs and cm / cse <= -3 and ok_differ
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- report ----
def slot_rating(m, n, j):
    """The man's position rating at the slot's in-possession position (1-20)."""
    return m['ratings'][str(n)][RATING_CODE[m['slot_pos'][j][0]]]


def best_position(m, n):
    r = m['ratings'][str(n)]
    return max(OUTFIELD, key=lambda p: (r.get(p, 0), -OUTFIELD.index(p)))


def report(a):
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); states = json.loads((out / 'design.json').read_text())['states']
    res = results(out, meta, states); M = meta['matches']; par = meta.get('parameters') or {}
    done = [s for s in states if all((s['state'], lid, s['first_seed'] + q) in res for lid in range(len(s['lineups'])) for q in range(s['nseeds']))]
    L = [f"# {meta['title']}", '', f"{len(res)} replays, {len(done)} of {len(states)} states complete; the app's engine at commit {meta.get('engine_commit')} "
         f"(familiarityCost {par.get('familiarityCost')}, conditionFloor {par.get('conditionFloor')}, injuryProneFloor {par.get('injuryProneFloor')}, "
         f"roleShare {par.get('roleShare')}, labEmphasis {par.get('labEmphasis')}). Differences are per game, averaged over each state's "
         f"seeds and then over states (SE over states); a season is {SEASON} matches.", '']
    an = {'arms': {}, 'engine_commit': meta.get('engine_commit'), 'parameters': par}
    groups = (('both', 'both kinds together', lambda s: True), ('T', 'tired', lambda s: s['kind'] == 'T'), ('M', 'men missing', lambda s: s['kind'] == 'M'))
    for g, title, keep in groups:
        L += [f'## Each arm against {REF} ({title})', '', '| Arm | perPoint | xPts a game (SE) | t | a season | xGD (SE) | real points (SE) | elevens differ | places changed (where they differ) | xPts where they differ (SE) |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for arm in ARMS:
            if arm == REF: continue
            ps = per_state(states, res, arm, REF, 'xPts', keep); v = [x for _, x in ps]; m_, se = ms(v)
            vd = [x for st, x in ps if st['arms'][arm] != st['arms'][REF]]; md, sed = ms(vd)
            gd, gse = ms([x for _, x in per_state(states, res, arm, REF, 'xGD', keep)]); p, pse = ms([x for _, x in per_state(states, res, arm, REF, 'Pts', keep)])
            sel = [s for s in states if keep(s)]; share = sum(s['arms'][arm] != s['arms'][REF] for s in sel) / max(1, len(sel))
            ch = [sum(x != y for x, y in zip(s['lineups'][s['arms'][arm]], s['lineups'][s['arms'][REF]])) for s in sel if s['arms'][arm] != s['arms'][REF]]
            an['arms'][f'{g}|{arm}'] = {'xPts': [m_, se], 'xGD': [gd, gse], 'Pts': [p, pse], 'states': len(v), 'differ': share,
                                         'places_changed': sum(ch) / max(1, len(ch)), 'xPts_differ': [md, sed]}
            L.append(f"| {arm} | {COST.get(arm, 0.05)} | {m_:+.4f} ({se:.4f}) | {m_ / se if se else float('nan'):+.1f} | {m_ * SEASON:+.2f} | {gd:+.4f} ({gse:.4f}) | "
                     f"{p:+.4f} ({pse:.4f}) | {share:.0%} of {len(sel)} | {sum(ch) / max(1, len(ch)):.2f} | {md:+.4f} ({sed:.4f}) |")
        L.append('')
        # the best size: highest mean against fam050, then every arm against it
        means = {arm: (an['arms'][f'{g}|{arm}']['xPts'][0] if arm != REF else 0.0) for arm in COST}
        best = max(means, key=means.get); rows = []
        for arm in COST:
            if arm == best: continue
            mm, se = ms([x for _, x in per_state(states, res, arm, best, 'xPts', keep)]); rows.append((arm, mm, se))
        within = [arm for arm, mm, se in rows if abs(mm) <= se]
        an[f'best|{g}'] = {'best': best, 'within_one_se': within, 'against_best': {arm: [mm, se] for arm, mm, se in rows}}
        L += [f"**The best size ({title}):** {best} (perPoint {COST[best]}), {means[best]:+.4f} against {REF}. Each other size against it: "
              + '; '.join(f"{arm} {mm:+.4f} ({se:.4f})" for arm, mm, se in rows) + f". Within one SE of it: {', '.join(within) or 'none'}.", '']
    # where fam025 and the best arm disagree with fam050: by the pair of positions involved
    for arm in sorted({'fam025', an['best|both']['best']} - {REF}):
        pairs = {}
        for st, x in per_state(states, res, arm, REF):
            if st['arms'][arm] == st['arms'][REF]: continue
            m = M[st['k']]; ea, er = st['lineups'][st['arms'][arm]], st['lineups'][st['arms'][REF]]; keys = set()
            for j, (na, nr) in enumerate(zip(ea, er)):
                if na == nr: continue
                ra, rr = slot_rating(m, na, j), slot_rating(m, nr, j); slot = RATING_CODE[m['slot_pos'][j][0]]
                who, n_ = (arm, na) if ra < rr else (REF, nr) if rr < ra else (None, None)
                if who: keys.add((who, best_position(m, n_), slot))
            for kk in keys: pairs.setdefault(kk, []).append(x)
        L += [f'## Where {arm} and {REF} disagree: by who is out of position', '',
              f"For each state where the elevens differ, every place where they field different men is classed by the man with the lower rating at the slot: "
              f"which arm fields him, his best position and the slot. The difference is {arm} − {REF} in that state (a state with several such places counts in each).", '',
              '| Fielded by | His best position | Slot | States | xPts a game (SE) |', '|---|---|---|---|---|']
        rows = sorted(pairs.items(), key=lambda kv: -len(kv[1]))
        an[f'pairs|{arm}'] = {f'{w}|{b}|{s}': [len(v), *ms(v)] for (w, b, s), v in rows}
        for (w, b, s), v in rows:
            if len(v) < a.min_pair: continue
            mm, se = ms(v); L.append(f'| {w} | {b} | {s} | {len(v)} | {mm:+.4f} ({se:.4f}) |')
        L.append('')
    # who is fielded out of position
    L += ['## Starters out of position (rating at the slot\'s in-possession position), a match', '', '| Arm | under 10, tired | under 6, tired | under 10, men missing | under 6, men missing | under 10, both | under 6, both |', '|---|---|---|---|---|---|---|']
    low = lambda st, arm, lim: sum(1 for j, n in enumerate(st['lineups'][st['arms'][arm]]) if M[st['k']]['xi'][j][1] != 'GK' and slot_rating(M[st['k']], n, j) < lim)
    for arm in ARMS:
        cells = []
        for g, _, keep in (groups[1], groups[2], groups[0]):
            sel = [s for s in states if keep(s)]; cells += [f"{sum(low(s, arm, 10) for s in sel) / len(sel):.3f}", f"{sum(low(s, arm, 6) for s in sel) / len(sel):.3f}"]
        an.setdefault('out_of_position', {})[arm] = cells; L.append(f'| {arm} | ' + ' | '.join(cells) + ' |')
    L += ['', '## Fielding a man rated under 6 at his slot, where an arm and fam050 disagree about it', '',
          'States where the arm and fam050 field a different number of men rated under 6 at their slot; the difference is (the eleven with more of them) − (the other).', '',
          '| Arm | States | xPts a game (SE) | of which the arm fields more |', '|---|---|---|---|']
    for arm in ARMS:
        if arm == REF: continue
        v, more = [], 0
        for st, x in per_state(states, res, arm, REF):
            na, nr = low(st, arm, 6), low(st, REF, 6)
            if na != nr: v.append(x if na > nr else -x); more += na > nr
        mm, se = ms(v); an.setdefault('under6', {})[arm] = [len(v), mm, se, more]
        L.append(f'| {arm} | {len(v)} | {mm:+.4f} ({se:.4f}) | {more} |')
    L += ['', '## Refills (the floors left a slot unfilled; the harness filled it with the floors off)', '', '| Arm | tired | men missing |', '|---|---|---|']
    for arm in ARMS:
        L.append(f"| {arm} | " + ' | '.join(f"{sum(1 for s in states if s['kind'] == kind and s['refilled'].get(arm))} of {sum(1 for s in states if s['kind'] == kind)}" for kind in KINDS) + ' |')
    L += ['', '## xG for and against (both kinds, each arm against fam050)', '', '| Arm | xG for (SE) | xG against (SE) | goals − xG (SE) |', '|---|---|---|---|']
    for arm in ARMS:
        if arm == REF: continue
        f_ = ms([x for _, x in per_state(states, res, arm, REF, 'xGF')]); g_ = ms([x for _, x in per_state(states, res, arm, REF, 'xGA')])
        h_ = ms([x for _, x in per_state(states, res, arm, REF, 'GmxG')])
        L.append(f'| {arm} | {f_[0]:+.4f} ({f_[1]:.4f}) | {g_[0]:+.4f} ({g_[1]:.4f}) | {h_[0]:+.4f} ({h_[1]:.4f}) |')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'analysis.json').write_text(json.dumps(an)); print('\n'.join(L))
    write_data(out, meta, states, res)


def write_data(out, meta, states, res):
    """states.jsonl for the app's own scoring (no names; players numbered as app_input.json, which holds each match's
    slots and players): each state's kind, match, every squad member's fitness and whether he was missing; each arm's
    eleven (the number at each place); each distinct eleven's result on each seed."""
    with open(out / 'states.jsonl', 'w') as f:
        for st in states:
            rs = {str(lid): {str(seed): {k: (round(v, 5) if isinstance(v, float) else v) for k, v in res[(st['state'], lid, seed)].items() if k not in ('Pts', 'GmxG')}
                             for seed in range(st['first_seed'], st['first_seed'] + st['nseeds']) if (st['state'], lid, seed) in res}
                  for lid in range(len(st['lineups']))}
            f.write(json.dumps({'state': st['state'], 'kind': KINDS[st['kind']], 'match': st['k'],
                                'squad': [{'number': int(n), 'condition': c / 100, 'sharpness': sh / 100, 'jadedness': j, 'missing': int(n) in st['missing']}
                                          for n, (c, sh, j) in sorted(st['fitness'].items(), key=lambda x: int(x[0]))],
                                'elevens': st['lineups'], 'arms': st['arms'], 'refilled': st['refilled'], 'results': rs}) + '\n')
    print(f'states.jsonl ({len(states)} states) written; players and slots are in app_input.json')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--states', type=int, default=200, help='states of each kind'); b.add_argument('--seed', type=int, default=44)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=10)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=10)
    t = sub.add_parser('report'); t.add_argument('out'); t.add_argument('--min-pair', type=int, default=20)
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
