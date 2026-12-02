"""Study 37: two real starters exchanging slots, with their own attributes (the lineup app's design,
2026-12-01-fm27-real-swap-lab-study-design.md).

Study 35 Part D's saved matches, the squads as saved (not levelled), every player of the team at 100% condition and
sharpness and 0 jadedness, the assistant managing. Six swaps where the XI allows them; for each, three arms against the
unchanged match on the same seeds:
  W  whole: the two exchange every attribute, the position ratings, the feet and the profile (personality, hidden
     attributes, traits, height, weight, age, ability, reputation, morale), all but condition, sharpness and
     jadedness, which are set for the whole team, and team and club cohesion, which belong to his place in the team. Exchanging lineup places does not move a player on the pitch
     (Study 35 Part D); exchanging what tells two players apart does.
  R  ratings only: the position ratings and the feet (Study 35 Part D's swap, on real squads).
  A  attributes only: everything W exchanges except the ratings and feet.

  P=port/validation/study37_real_swap.py
  .venv/bin/python $P build runs/study37-real-swap [--seeds 200] [--full]   # --full: R and A for the near swaps too
  .venv/bin/python $P pilot runs/study37-real-swap --workers 6     # input check, every arm differs, GK-ST check
  .venv/bin/python $P run runs/study37-real-swap --workers 6
  .venv/bin/python $P report runs/study37-real-swap [--attr-value X]   # report.md and swaps.json (no names)
"""
import argparse, copy, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import study31_player_condition as S31, study35_position_neighbours as S35

SWAPS = ('FB-W', 'CB-M', 'MC-AM', 'W-ST', 'CB-ST', 'FB-MC')
FAR = ('CB-ST', 'FB-MC')
CHECK_SEEDS = 160   # the goalkeeper-striker check swap, per match on 4 matches (+0.25 goals at 40 seeds was t 1.9)
ARMS = {'W': 'Whole', 'R': 'Ratings only', 'A': 'Attributes only'}
RATINGS = set(range(15)) | {39, 40}               # position ratings and feet
FITNESS = {'condition', 'sharpness', 'sharpness_secondary', 'fatigue_raw'}
STAYS = FITNESS | {'team_cohesion', 'club_cohesion'}   # cohesion is the player's place in this team; team cohesion's range is set by
# the team (the validator rejects some exchanges) and a saved club cohesion of 255 cannot be written (limit 100): both stay
COHESION_FIELDS = (20, 21)   # their indices in the host's dumped profile
PART_D = ROOT / 'runs/study35-partD'
# Study 13b (docs/studies/13b-value-by-position-random.md): expected points per season (38 games) for +1 level in one
# player of the position; the ten attributes above ±0.04 anywhere (the other 34 are within ±0.04 and counted as 0).
VALUES_13B = {
    'Acceleration': {'ST': .20, 'AM': .15, 'DM': .15, 'FB': .17, 'CB': .20},
    'Pace': {'ST': .21, 'AM': .17, 'DM': .12, 'FB': .17, 'CB': .13},
    'JumpingReach': {'ST': .19, 'AM': .10, 'DM': .06, 'FB': .08, 'CB': .32},
    'Stamina': {'ST': .07, 'AM': .10, 'DM': .09, 'FB': .10, 'CB': .08},
    'Anticipation': {'ST': .10, 'AM': .07, 'DM': .07, 'FB': .07, 'CB': .10},
    'Balance': {'ST': .09, 'AM': .03, 'DM': .04, 'FB': .06, 'CB': .10},
    'Dribbling': {'ST': .05, 'AM': .07, 'DM': .02, 'FB': .08, 'CB': .03},
    'Concentration': {'ST': .06, 'AM': .03, 'DM': .02, 'FB': .07, 'CB': .05},
    'Vision': {'ST': .02, 'AM': .01, 'DM': .05, 'FB': -.00, 'CB': .03},
    'Strength': {'ST': .03, 'AM': .02, 'DM': .04, 'FB': .02, 'CB': .04}}


def attribute_names():
    import study
    return {aid: label for aid, label in study.attribute_ids().values()}


def attribute_id(label): return {v: k for k, v in attribute_names().items()}[label]


def find_pairs6(slots):
    """Study 35 Part D's four swaps plus the two far ones: a centre back and the striker; a full back (left first) and a
    central midfielder (MC in possession first, then a DM/MC slot, then MC out of possession, then a DM)."""
    out = dict(S35.find_pairs(slots)); ipos = [s[0] for s in slots]
    first = lambda ids: next((j for j, r in enumerate(ipos) if r in ids), None)
    cb, st = first((3,)), first((12,))
    if cb is not None and st is not None: out['CB-ST'] = (cb, st)
    fb = first((2, 13)) if first((2, 13)) is not None else first((4, 14))
    for test in (lambda s: s[0] == 7, lambda s: s == (5, 7), lambda s: 7 in s, lambda s: s[0] == 5):   # MC in possession first
        mc = next((j for j, s in enumerate(slots) if test(tuple(s))), None)
        if mc is not None: break
    if fb is not None and mc is not None: out['FB-MC'] = (fb, mc)
    return {k: out[k] for k in SWAPS if k in out}


def exchange(base, side, pair, arm):
    """A copy of the scenario in which the starters in lineup places pair exchange what the arm moves (W, R or A)."""
    s = copy.deepcopy(base); t = s['teams'][side]; P, Q = (t['players'][t['lineup'][j]] for j in pair)
    for i in range(len(P['attributes'])):
        if (i in RATINGS and arm in 'WR') or (i not in RATINGS and arm in 'WA'): P['attributes'][i], Q['attributes'][i] = Q['attributes'][i], P['attributes'][i]
    if arm in 'WA':
        for key in set(P['native_profile']) | set(Q['native_profile']):
            if key in STAYS or key not in P['native_profile'] or key not in Q['native_profile']: continue
            P['native_profile'][key], Q['native_profile'][key] = Q['native_profile'][key], P['native_profile'][key]
    return s


def full_fitness(s, side, xi):
    """Every player of the team at 100% condition and sharpness and 0 jadedness; the assistant manages."""
    n = len(xi); return S31.apply_config(s, side, xi, {'cond': [100] * n, 'sharp': [100] * n, 'sign': [0] * n, 'jade': [0] * n}, [])[0]


def attribute_prediction(attrs, groups, pair):
    """Study 13b's expected-points change per game when the two starters in lineup places pair exchange attributes:
    attrs = {place: stored attributes (5 per level)}, groups = the slot groups by place."""
    ids = {label: attribute_id(label) for label in VALUES_13B}; p, q = pair; total = 0.0
    for label, v in VALUES_13B.items():
        d = (attrs[q][ids[label]] - attrs[p][ids[label]]) / 5   # slot p gets q's level, slot q gets p's
        gp, gq = groups[p], groups[q]
        if gp in v: total += v[gp] * d
        if gq in v: total -= v[gq] * d
    return total / 38


# ---- build / pilot / run ----
def build(a):
    import study, neutral_study as ns
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    pd = json.loads((PART_D / 'meta.json').read_text()); matches, jobs = [], []
    for k, src in enumerate(pd['matches']):
        b = A.validate_scenario(A.SAVED_MATCHES.open(src['path']).default); side = src['side']; t = b['teams'][side]
        st = ns.starters(t); xi = [(i, S31.GROUP_OF[ns.position_group(ip)]) for i, ip, _ in st]
        slots = [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st]; pairs = find_pairs6(slots)
        m = {'path': src['path'], 'side': side, 'competition': src.get('competition'), 'xi': xi, 'slots': slots, 'pairs': pairs,
             'attrs': [t['players'][i]['attributes'] for i, _ in xi]}
        s = full_fitness(b, side, xi); f = bins / f'control_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
        jobs.append(['P', f'C|{k}', src['path'], str(f), {}, a.seeds])
        stp = next((j for j, sl in enumerate(slots) if sl[0] == 12), None)
        if stp is not None and k < 4: m['check'] = (0, stp)   # the pilot's check swap: goalkeeper and striker, whole
        for name, pair in pairs.items():
            for arm in ARMS:
                if arm != 'W' and name not in FAR and not a.full: continue
                v = A.validate_scenario(full_fitness(exchange(b, side, pair, arm), side, xi)); f = bins / f'{arm}_{name}_{k}.bin'
                f.write_bytes(A.encode_scenario(v)); jobs.append(['P', f'{arm}|{name}|{k}', src['path'], str(f), {}, a.seeds])
        if 'check' in m:
            v = A.validate_scenario(full_fitness(exchange(b, side, m['check'], 'W'), side, xi)); f = bins / f'X_GK-ST_{k}.bin'
            f.write_bytes(A.encode_scenario(v)); m['check_job'] = ['P', f'X|GK-ST|{k}', src['path'], str(f), {}, CHECK_SEEDS]
        matches.append(m); print(f"  match {k}: {', '.join(f'{n} {S35.CODE.get(slots[p][0])}-{S35.CODE.get(slots[q][0])}' for n, (p, q) in pairs.items())}")
    meta = {'title': 'Study 37: two real starters exchange slots (squads as saved)', 'matches': matches, 'seeds': a.seeds, 'full': a.full}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f"{len(matches)} matches, {len(jobs)} jobs, {sum(j[5] for j in jobs)} replays")


def input_mismatches(arm, pair, xi, got, natural, side):
    """The engine's input for an arm against the unchanged match's: the two players' exchanged attributes and profile
    fields (all but condition, sharpness and jadedness: dump indices 15-18) are each other's, everything else as before."""
    msgs = []; gp, np_ = got['teams'][side]['players'], natural['teams'][side]['players']; P, Q = (xi[j][0] for j in pair)
    for me, other in ((P, Q), (Q, P)):
        for i, (g, n_o, n_me) in enumerate(zip(gp[me]['attributes'], np_[other]['attributes'], np_[me]['attributes'])):
            moved = (i in RATINGS and arm in 'WR') or (i not in RATINGS and arm in 'WA')
            if g != (n_o if moved else n_me): msgs.append(f'{arm}: roster index {me} attribute {i} {g}, expected {n_o if moved else n_me}')
        for i, (g, n_o, n_me) in enumerate(zip(gp[me]['profile'], np_[other]['profile'], np_[me]['profile'])):
            if i in (15, 16, 17, 18) + COHESION_FIELDS: continue
            if g != (n_o if arm in 'WA' else n_me): msgs.append(f'{arm}: roster index {me} profile field {i} {g}, expected {n_o if arm in "WA" else n_me}')
    return msgs


def pilot(a):
    import overnight
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text())
    d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = []
    m = meta['matches'][0]; natural = S31.host_dump(m['path'], out / 'bins' / 'control_0.bin', d / 'control_0.json')
    for name, pair in m['pairs'].items():
        for arm in ARMS:
            f = out / 'bins' / f'{arm}_{name}_0.bin'
            if f.exists(): bad += input_mismatches(arm, pair, m['xi'], S31.host_dump(m['path'], f, d / f'{arm}_{name}_0.json'), natural, m['side'])
    print(f'Input check (match 0, every arm): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    pj = [j[:5] + [10] for j in jobs if j[1].split('|')[-1] in ('0', '1')]
    pj += [j[:5] + [CHECK_SEEDS] for j in jobs if j[1].startswith('C|') and int(j[1][2:]) < 4] + [m_['check_job'] for m_ in meta['matches'] if 'check_job' in m_]
    (out / 'jobs.json').write_text(json.dumps(pj))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = S31.rows_of(out); base = {(r['cond'].split('|')[-1], r['seed']): r for r in rows if r['cond'].startswith('C|')}
    key = lambda r: (r['xg'], r['passes'], r['score']); same = n = 0; ga = []
    for r in rows:
        if r['cond'].startswith('C|'): continue
        k = r['cond'].split('|')[-1]; c = base.get((k, r['seed']))
        if not c: continue
        n += 1; same += key(r) == key(c)
        if r['cond'].startswith('X|'): side = meta['matches'][int(k)]['side']; ga.append(r['score'][1 - side] - c['score'][1 - side])
    share = 1 - same / n if n else 0; gmean = sum(ga) / len(ga) if ga else 0
    gse = math.sqrt(sum((x - gmean) ** 2 for x in ga) / max(1, len(ga) - 1) / max(1, len(ga)))
    print(f'Swapped replays that differ from the unchanged one on the same seed: {share:.1%} of {n} (need 99%)')
    print(f'Check swap (goalkeeper and striker, whole): {gmean:+.2f} goals conceded a game (SE {gse:.2f}, {len(ga)} pairs; need t >= 3)')
    ok = not bad and share >= 0.99 and ga and gmean / gse >= 3
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- report ----
def paired(rows, meta):
    """{(arm, swap): {(k, seed): {measure: arm − unchanged}, plus the two players' minutes}}."""
    base = {}
    for r in rows:
        if r['cond'].startswith('C|'): k = int(r['cond'][2:]); base[(k, r['seed'])] = S35.measures(r, meta['matches'][k]['side']) | {'GF': r['score'][meta['matches'][k]['side']], 'GA': r['score'][1 - meta['matches'][k]['side']]}
    out = {}
    for r in rows:
        if r['cond'][0] not in 'WRA': continue
        arm, name, k = r['cond'].split('|'); k = int(k); c = base.get((k, r['seed']))
        if not c: continue
        m = meta['matches'][k]; me = S35.measures(r, m['side']) | {'GF': r['score'][m['side']], 'GA': r['score'][1 - m['side']]}
        mins = S31.starter_minutes(r, m['side'], [tuple(x) for x in m['xi']]); p, q = m['pairs'][name]
        out.setdefault((arm, name), {})[(k, r['seed'])] = {x: me[x] - c[x] for x in me} | {'min_p': mins[p], 'min_q': mins[q]}
    return out


def mean_se(xs):
    n = len(xs); mu = sum(xs) / n; return mu, math.sqrt(sum((x - mu) ** 2 for x in xs) / max(1, n - 1) / n)


def attr_value_34():
    """One point on every attribute of an outfield starter: Study 34's (the same matches, unlevelled), else Study 31 Part A's."""
    f = ROOT / 'runs/study34-others-jadedness/analysis_jaded.json'
    return round(json.loads(f.read_text())['attr_value'][0], 4) if f.exists() else 0.034


def report(a):
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); rows = S31.rows_of(out); P = paired(rows, meta)
    av = a.attr_value or attr_value_34(); fa = json.loads((ROOT / 'runs/study35-partA/analysis.json').read_text())['pooled']['xPts']
    L = [f"# {meta['title']}", '', f"{len(rows)} replays of {len(meta['matches'])} saved matches; {meta['seeds']} seeds a match. Each arm against the "
         f"unchanged match on the same seed, per game; t or SE in brackets. Attribute points = cost ÷ {av} (one point on every attribute "
         'of an outfield starter), over the two players together.', '',
         '| Swap | Arm | xPts | xGD | Goals for | Goals against | Possession (pp) | Minutes (the two) | E, attribute points (SE) | Pairs |', '|---|---|---|---|---|---|---|---|---|---|']
    res = {}
    for name in SWAPS:
        for arm in ARMS:
            d = P.get((arm, name))
            if not d: continue
            v = list(d.values()); x = mean_se([e['xPts'] for e in v]); res[(arm, name)] = x
            f = lambda key: f"{mean_se([e[key] for e in v])[0]:+.3f}"
            L.append(f"| {name} | {ARMS[arm]} | {x[0]:+.3f} ({x[0] / x[1]:+.1f}) | {f('xGD')} | {f('GF')} | {f('GA')} | {f('Poss')} | "
                     f"{mean_se([e['min_p'] for e in v])[0]:.0f} / {mean_se([e['min_q'] for e in v])[0]:.0f} | {-x[0] / av:.2f} ({x[1] / av:.2f}) | {len(v)} |")
    L += ['', '## Do the parts add up?', '', '| Swap | Ratings only + Attributes only − Whole, xPts (t) |', '|---|---|']
    add = {}
    for name in SWAPS:
        if all((arm, name) in P for arm in ARMS):
            ks = set(P[('W', name)]) & set(P[('R', name)]) & set(P[('A', name)])
            x = mean_se([P[('R', name)][k]['xPts'] + P[('A', name)][k]['xPts'] - P[('W', name)][k]['xPts'] for k in ks]); add[name] = x
            L.append(f'| {name} | {x[0]:+.3f} ({x[0] / x[1]:+.1f}) |')
    L += ['', "## Measured against the lab's prediction", '',
          "Ratings: Study 35's rule on both players' saved ratings (SE from its fit). Attributes: Study 13b's values by position (ten "
          'attributes; the rest counted as 0). Whole: the two added.', '',
          '| Swap | Arm | Measured, xPts (SE) | Predicted, xPts | Difference (t) | Within 2 SE? |', '|---|---|---|---|---|---|']
    pred = {}
    for name in SWAPS:
        ks = sorted({k for (arm, nm), d in P.items() if nm == name for k, _ in d})
        if not ks: continue
        w, ap = {}, 0.0
        for k in ks:
            m = meta['matches'][k]; ratings = [x[:15] for x in m['attrs']]
            for n_, v in S35.swap_weights(ratings, [tuple(s) for s in m['slots']], tuple(m['pairs'][name])).items(): w[n_] = w.get(n_, 0) + v / len(ks)
            ap += attribute_prediction({j: m['attrs'][j] for j in m['pairs'][name]}, [g for _, g in m['xi']], tuple(m['pairs'][name])) / len(ks)
        rp, rse = S35.lin(fa, {n_: v for n_, v in w.items() if abs(v) > 1e-12 and n_ in fa['names']}) if w else (0.0, 0.0)
        pred[name] = {'R': (rp, rse), 'A': (ap, 0.0), 'W': (rp + ap, rse)}
        for arm in ARMS:
            if (arm, name) not in res: continue
            (mu, se), (pv, ps) = res[(arm, name)], pred[name][arm]; t = (mu - pv) / math.sqrt(se ** 2 + ps ** 2)
            L.append(f'| {name} | {ARMS[arm]} | {mu:+.3f} ({se:.3f}) | {pv:+.3f} | {mu - pv:+.3f} ({t:+.1f}) | {"yes" if abs(t) < 2 else "no"} |')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))
    write_swaps_json(out, meta, res, av)


def write_swaps_json(out, meta, res, av):
    """swaps.json for the lineup app: per match the slots (positions and roles by phase), the eleven starters numbered
    by lineup place (every attribute by name on 1-20, the fourteen ratings by position, feet, height, age, ability)
    and each swap's measured arms. No names of players, clubs or the manager."""
    import study, neutral_study as ns
    A = study.app(); names = attribute_names(); code = {v: k for k, v in ns.RATING.items()}; data = []
    for k, m in enumerate(meta['matches']):
        b = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default); t = b['teams'][m['side']]; ph = t['phases']
        slots = []
        for j, (i, g) in enumerate(m['xi']):
            ip, op = ph[0][j], ph[-1][j]   # by lineup place, as neutral_study.starters reads them
            slots.append({'place': j, 'group': g, 'in_possession': {'position': ip['position'], 'role': A.ROLES[ip['role']]['label']},
                          'out_of_possession': {'position': op['position'], 'role': A.ROLES[op['role']]['label']}})
        starters = []
        for j, (i, g) in enumerate(m['xi']):
            p = t['players'][i]; at = p['attributes']; pr = p['native_profile']
            starters.append({'number': j, 'slot': j, 'attributes': {names[x]: at[x] / 5 for x in sorted(names)},
                             'ratings': {code[r]: at[r] for r in sorted(code) if r != 1},
                             'feet': {'left': at[39] / 5, 'right': at[40] / 5}, 'height_cm': pr.get('height_cm'), 'age': pr.get('age'),
                             'current_ability': pr.get('current_ability')})
        swaps = []
        for name, pair in m['pairs'].items():
            arms = {ARMS[arm].lower(): {'xPts': round(res[(arm, name)][0], 5), 'se': round(res[(arm, name)][1], 5),
                                        'attribute_points': round(-res[(arm, name)][0] / av, 3), 'attribute_points_se': round(res[(arm, name)][1] / av, 3)}
                    for arm in ARMS if (arm, name) in res}
            swaps.append({'swap': name, 'players': list(pair), 'measured_over_all_matches': arms})
        data.append({'match': k, 'competition': m.get('competition'), 'slots': slots, 'starters': starters, 'swaps': swaps})
    doc = {'study': 'FM27 Match Lab Study 37', 'units': 'expected points per game against the unchanged match; attribute points = '
           f'cost / {av}; attributes on the game\'s 1-20 scale; ratings 1-20', 'note': 'measured costs are pooled over every match '
           'that has the swap (the same figure under each match)', 'matches': data}
    (out / 'swaps.json').write_text(json.dumps(doc, indent=1)); print(f"swaps.json written ({len(data)} matches)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--seeds', type=int, default=200); b.add_argument('--full', action='store_true')
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out'); t.add_argument('--attr-value', type=float, help="default: Study 34's, else Study 31 Part A's 0.034")
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
