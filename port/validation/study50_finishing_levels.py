"""Study 50: Finishing for forwards, by level, in goals (paired arms on Study 40's saved matches).

Expected points cannot see finishing, so this study counts goals. Study 40's 19 saved matches and set-up: the squads as
saved, every player at 100% condition and sharpness and 0 jadedness, the saved tactic, the assistant managing. Each arm
sets ONE attribute to the same level for every starter of ONE group and leaves everything else as saved:

  Finishing   strikers at 8, 12, 16, 20; wide attacking midfielders at 8, 12, 16, 20; every other outfield starter at
              8 and 16 (control)
  Strength    wide attacking midfielders at 8 and 16; strikers at 8 and 16
  Composure   strikers at 8 and 16
and the unchanged squad. Every arm replays the same matches on the same seeds.

  P=port/validation/study50_finishing_levels.py
  .venv/bin/python $P build runs/s50 [--seeds 210] [--striker-seeds 400]   # seeds a match and arm
  .venv/bin/python $P pilot runs/s50                # the engine's input for each arm on one match: only the arm's field moved
  .venv/bin/python $P run runs/s50 [--workers 10]   # resumable
  .venv/bin/python $P report runs/s50               # prints and writes runs/s50/report.md

Results stay in the study folder under the git-ignored runs/.
"""
import argparse, copy, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ('scripts', 'src', 'port/validation'): sys.path.insert(0, str(ROOT / p))
import study31_player_condition as S31, study37_real_swap as S37, study40_saved_tactic_values as S40

STUDY37 = ROOT / 'runs/study37-real-swap'
SEASON = 38                      # Study 40's season, for its figures; the report also gives 46
GROUPS = {'ST': 'strikers', 'W': 'wide attacking midfielders', 'other': 'every other outfield starter'}
ARMS = ([('Finishing', 'ST', L) for L in (8, 12, 16, 20)] + [('Finishing', 'W', L) for L in (8, 12, 16, 20)] + [('Finishing', 'other', L) for L in (8, 16)]
        + [('Strength', 'W', L) for L in (8, 16)] + [('Strength', 'ST', L) for L in (8, 16)] + [('Composure', 'ST', L) for L in (8, 16)])
MEASURES = (('GF-xGF', 'goals minus xG'), ('GF', 'goals for'), ('Pts', 'real points'), ('xPts', 'expected points'), ('xGF', 'xG for'))
PUBLISHED = {('Finishing', 'ST'): '+0.34 (0.06)', ('Finishing', 'W'): '+0.16 (0.05)', ('Finishing', 'other'): '−0.03 (0.03)',
             ('Strength', 'W'): '+0.20 (0.05)', ('Composure', 'ST'): '+0.17 (0.06)'}   # Study 40, goals minus xG a season


def arm_name(attr, group, level): return f'{attr}.{group}.{level}'
def in_group(g, group): return g == group if group != 'other' else g not in ('GK', 'ST', 'W')


def build(a):
    import study
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    ids = {lab: aid for aid, lab in S37.attribute_names().items()}; matches, jobs = [], []
    for k, s in enumerate(json.loads((STUDY37 / 'meta.json').read_text())['matches']):
        b = A.validate_scenario(A.SAVED_MATCHES.open(s['path']).default); xi = [tuple(x) for x in s['xi']]; slots = [tuple(x) for x in s['slots']]
        groups = [S40.slot_group(*sl) for sl in slots]; base = S37.full_fitness(b, s['side'], xi); t = base['teams'][s['side']]
        m = {'path': s['path'], 'side': s['side'], 'competition': s.get('competition'), 'xi': xi, 'slots': slots, 'groups': groups,
             'saved': {lab: [t['players'][i]['attributes'][ids[lab]] / S40.STEP for i, _ in xi] for lab in ('Finishing', 'Strength', 'Composure')}}
        f = bins / f'ref_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(base))); jobs.append(['P', f'ref|{k}', s['path'], str(f), {}, a.seeds, 1])
        for attr, group, level in ARMS:
            sc = copy.deepcopy(base)
            for j, (i, _) in enumerate(xi):
                if in_group(groups[j], group): sc['teams'][s['side']]['players'][i]['attributes'][ids[attr]] = level * S40.STEP
            v = A.validate_scenario(sc); name = arm_name(attr, group, level)
            for j, (i, _) in enumerate(xi):
                want = level * S40.STEP if in_group(groups[j], group) else t['players'][i]['attributes'][ids[attr]]
                if v['teams'][s['side']]['players'][i]['attributes'][ids[attr]] != want: raise SystemExit(f'{name}, match {k}: the validator changed the edited value')
            f = bins / f'{name}_{k}.bin'; f.write_bytes(A.encode_scenario(v))
            jobs.append(['P', f'{name}|{k}', s['path'], str(f), {}, a.striker_seeds if (attr, group) == ('Finishing', 'ST') else a.seeds, 1])
        matches.append(m)
    (out / 'meta.json').write_text(json.dumps({'title': 'Study 50: Finishing for forwards, by level, in goals', 'matches': matches, 'seeds': a.seeds,
                                               'striker_seeds': a.striker_seeds, 'arms': [list(x) for x in ARMS]}))
    (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f"{len(matches)} matches, {len(ARMS)} arms and the unchanged squad, {sum(j[5] for j in jobs)} replays; starters a match: "
          + ', '.join(f"{GROUPS[g]} {sum(in_group(x, g) for m in matches for x in m['groups']) / len(matches):.2f}" for g in GROUPS))


def pilot(a):
    """The engine's input for every arm on the first match: the arm's attribute at the level for the group's starters, every other value as in the unchanged squad."""
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); m = meta['matches'][0]; d = out / 'pilot_dumps'; d.mkdir(exist_ok=True)
    ids = {lab: aid for aid, lab in S37.attribute_names().items()}; ref = S31.host_dump(m['path'], out / 'bins' / 'ref_0.bin', d / 'ref.json'); bad = 0
    rp = ref['teams'][m['side']]['players']
    for attr, group, level in meta['arms']:
        name = arm_name(attr, group, level); got = S31.host_dump(m['path'], out / 'bins' / f'{name}_0.bin', d / f'{name}.json')['teams'][m['side']]['players']
        place = {i: j for j, (i, _) in enumerate(m['xi'])}; moved = 0
        for i, p in enumerate(got):
            for x, v in enumerate(p['attributes']):
                want = level * S40.STEP if x == ids[attr] and i in place and in_group(m['groups'][place[i]], group) else rp[i]['attributes'][x]
                if v != want: bad += 1; print(f'{name}: roster {i} attribute {x} is {v}, expected {want}')
                moved += v != rp[i]['attributes'][x]
            if p['profile'] != rp[i]['profile']: bad += 1; print(f'{name}: roster {i} profile differs')
        print(f'{name}: {moved} values differ from the unchanged squad')
    print('PILOT', 'PASS' if not bad else 'FAIL'); sys.exit(0 if not bad else 1)


def run(a):
    import overnight
    overnight.run(Path(a.out).resolve(), a.workers)


def load(out):
    import league
    meta = json.loads((out / 'meta.json').read_text()); rows = []
    for line in open(out / 'results.jsonl'):
        r = json.loads(line); arm, k = r['cond'].rsplit('|', 1); m = meta['matches'][int(k)]; me = m['side']; o = 1 - me; gf, ga = r['score'][me], r['score'][o]
        rows.append((arm, int(k), {'GF-xGF': gf - r['xg'][me], 'GF': gf, 'Pts': 3 if gf > ga else 1 if gf == ga else 0, 'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'xGF': r['xg'][me]}))
    return meta, rows


def fit(meta, rows, measure, terms):
    """OLS with a constant per saved match. terms = {name: f(arm, match index) -> value}. Returns {name: (b, se)}, cov(name, name), n."""
    import numpy as np
    names = list(terms); nm = len(meta['matches']); X = np.zeros((len(rows), nm + len(names))); y = np.zeros(len(rows))
    for r, (arm, k, v) in enumerate(rows):
        X[r, k] = 1; y[r] = v[measure]
        for c, n in enumerate(names): X[r, nm + c] = terms[n](arm, k)
    b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b; cov = np.linalg.pinv(X.T @ X) * (e @ e) / (len(y) - np.linalg.matrix_rank(X))
    return {n: (b[nm + c], math.sqrt(cov[nm + c, nm + c])) for c, n in enumerate(names)}, (lambda p, q: cov[nm + names.index(p), nm + names.index(q)]), len(rows)


def report(a):
    out = Path(a.out).resolve(); meta, rows = load(out); M = meta['matches']; L = [f"# {meta['title']}", '']
    count = {}
    for arm, _, _ in rows: count[arm] = count.get(arm, 0) + 1
    n_of = lambda k, group: sum(in_group(g, group) for g in M[k]['groups'])
    dose_saved = lambda k, attr, group: sum(x for x, g in zip(M[k]['saved'][attr], M[k]['groups']) if in_group(g, group))
    L += [f"{len(rows)} replays of {len(M)} saved matches; every arm on the same seeds, a constant per saved match in every fit. Figures are for ONE level "
          f"in ONE player, a season of {SEASON} matches (×{46 / SEASON:.2f} for 46); standard errors in brackets.", '',
          'Replays an arm: ' + ', '.join(f'{k} {v}' for k, v in sorted(count.items())), '']
    pairs = sorted({(at, g) for at, g, _ in ARMS}, key=lambda x: [(q[0], q[1]) for q in ARMS].index(x))
    # 1. one line: the slope over the arms' levels (level x starters of the group), the unchanged squad at its saved levels
    L += ['## One level in one player, a season (a straight line over the arms and the unchanged squad)', '',
          '| Attribute | Group | ' + ' | '.join(n for _, n in MEASURES) + ' | Study 40, goals minus xG |', '|---|---|' + '---|' * (len(MEASURES) + 1)]
    for attr, group in pairs:
        own = {arm_name(attr, group, lv): lv for at, g, lv in ARMS if (at, g) == (attr, group)}
        sel = [r for r in rows if r[0] in own or r[0] == 'ref']
        dose = lambda arm, k: own[arm] * n_of(k, group) if arm in own else dose_saved(k, attr, group)
        cells = []
        for key, _ in MEASURES:
            t, _, _ = fit(meta, sel, key, {'dose': dose}); b, se = t['dose']; cells.append(f'{SEASON * b:+.3f} ({SEASON * se:.3f}, t {b / se:+.1f})')
        L.append(f'| {attr} | {GROUPS[group]} | ' + ' | '.join(cells) + f" | {PUBLISHED.get((attr, group), '')} |")
    L.append('')
    # 2. each step apart, for the pairs with more than two levels, and the two-level pairs' one step
    L += ['## Each step apart (a level in one player, a season)', '']
    for attr, group in pairs:
        levels = sorted(lv for at, g, lv in ARMS if (at, g) == (attr, group)); own = {arm_name(attr, group, lv): lv for lv in levels}
        sel = [r for r in rows if r[0] in own]; steps = list(zip(levels, levels[1:]))
        L += [f'**{attr}, {GROUPS[group]}**', '', '| Step | ' + ' | '.join(n for _, n in MEASURES) + ' |', '|---|' + '---|' * len(MEASURES)]
        # cumulative coding: term s is the starters of the group times the levels climbed within step s
        terms = {f'{lo}-{hi}': (lambda arm, k, lo=lo, hi=hi: n_of(k, group) * max(0, min(own[arm], hi) - lo)) for lo, hi in steps}
        res = {key: fit(meta, sel, key, terms) for key, _ in MEASURES}
        for lo, hi in steps:
            L.append(f'| {lo} to {hi} | ' + ' | '.join(f"{SEASON * res[key][0][f'{lo}-{hi}'][0]:+.3f} ({SEASON * res[key][0][f'{lo}-{hi}'][1]:.3f})" for key, _ in MEASURES) + ' |')
        for lo, hi in steps:   # the step as measured, per game for the whole group
            t, _, _ = fit(meta, sel, 'GF-xGF', {'s': lambda arm, k: 1.0 * (own[arm] >= hi)} if len(steps) == 1 else {f'{x}-{y}': (lambda arm, k, y=y: 1.0 * (own[arm] >= y)) for x, y in steps})
            key = 's' if len(steps) == 1 else f'{lo}-{hi}'; g, _, _ = fit(meta, sel, 'GF', {'s': lambda arm, k: 1.0 * (own[arm] >= hi)} if len(steps) == 1 else {f'{x}-{y}': (lambda arm, k, y=y: 1.0 * (own[arm] >= y)) for x, y in steps})
            L.append(f'| {lo} to {hi}, the whole step for the group, a game | {t[key][0]:+.4f} ({t[key][1]:.4f}) | {g[key][0]:+.4f} ({g[key][1]:.4f}) |' + ' |' * (len(MEASURES) - 2))
        if len(steps) > 1:
            L.append('')
            for key, name in MEASURES[:3]:
                t, cov, _ = res[key]; ks = list(terms); line = fit(meta, sel, key, {'dose': lambda arm, k: own[arm] * n_of(k, group)})[0]['dose']
                d1 = t[ks[-1]][0] - t[ks[0]][0]; s1 = math.sqrt(cov(ks[-1], ks[-1]) + cov(ks[0], ks[0]) - 2 * cov(ks[-1], ks[0]))
                bend = fit(meta, sel, key, {'dose': lambda arm, k: own[arm] * n_of(k, group), 'sq': lambda arm, k: n_of(k, group) * (own[arm] - 14) ** 2})[0]['sq']
                L.append(f"- {name}: a straight line gives {SEASON * line[0]:+.3f} a level ({SEASON * line[1]:.3f}); the last step less the first {SEASON * d1:+.3f} ({SEASON * s1:.3f}, t {d1 / s1:+.1f}); "
                         f"squared term t {bend[0] / bend[1]:+.1f}")
        L.append('')
    # 3. the arms themselves
    L += ['## Every arm against the unchanged squad (a game, for the whole group)', '', '| Arm | Replays | ' + ' | '.join(n for _, n in MEASURES) + ' |', '|---|---|' + '---|' * len(MEASURES)]
    arms = [arm_name(*x) for x in ARMS]; res = {key: fit(meta, rows, key, {arm: (lambda x, k, arm=arm: 1.0 * (x == arm)) for arm in arms})[0] for key, _ in MEASURES}
    for arm in arms: L.append(f'| {arm} | {count.get(arm, 0)} | ' + ' | '.join(f'{res[key][arm][0]:+.4f} ({res[key][arm][1]:.4f})' for key, _ in MEASURES) + ' |')
    L += ['', 'Saved levels (mean over the starters of the group): ' + '; '.join(
        f"{attr} {GROUPS[g]} {sum(dose_saved(k, attr, g) for k in range(len(M))) / max(1, sum(n_of(k, g) for k in range(len(M)))):.1f}" for attr, g in pairs), '']
    (out / 'report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--seeds', type=int, default=210); b.add_argument('--striker-seeds', type=int, default=400)
    pl = sub.add_parser('pilot'); pl.add_argument('out')
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=10)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
