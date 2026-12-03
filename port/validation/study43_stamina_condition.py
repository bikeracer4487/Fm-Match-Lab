"""Study 43: does Stamina change what low condition costs? (the lineup app charges every player the same condition
curve, Study 31's; whether a high-Stamina player loses less at the same condition was listed as not answered.)

Study 37's 19 saved matches, the squads as saved (not levelled), the saved tactic, the assistant managing. One
configuration a replay, each on its own seed. For each of the ten outfield starters, independently:
  condition  100% half the time, otherwise evenly one of 90, 80, 70, 60%;
  Stamina    -5, 0 or +5 levels (a third each), held within 1-20.
Sharpness 100% and jadedness 0 for everyone; the goalkeeper and the substitutes at 100%.

The fit (a constant per saved match): per condition level the number of starters at it; the summed Stamina change; and
per condition level the summed Stamina change of the starters at it (the interaction). A negative cost that shrinks
with Stamina shows as a positive interaction.

  P=port/validation/study43_stamina_condition.py
  .venv/bin/python $P build runs/study43-stamina-condition [--configs 16000] [--pilot 300] [--seed 43]
  .venv/bin/python $P pilot runs/study43-stamina-condition --workers 6
  .venv/bin/python $P run runs/study43-stamina-condition --workers 6
  .venv/bin/python $P report runs/study43-stamina-condition
"""
import argparse, copy, json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import study31_player_condition as S31

STUDY37 = ROOT / 'runs/study37-real-swap'
STAMINA = 52                     # attribute id
LEVELS = (90, 80, 70, 60)
STEP = 5                         # levels
ATTR_VALUE = 0.0338              # Study 34: one point on every attribute of an outfield starter, xPts a game
SEASON = 46


def draw(rng, outfield):
    """{'cond': [...], 'stam': [...]} for the eleven places; the goalkeeper's entries are 100 and 0."""
    cond = [100 if j not in outfield or rng.random() < 0.5 else rng.choice(LEVELS) for j in range(11)]
    stam = [0 if j not in outfield else rng.choice((-1, 0, 1)) for j in range(11)]
    return {'cond': cond, 'stam': stam}


def apply(base, side, xi, d):
    """Condition and Stamina of the starters; everyone at 100% sharpness and 0 jadedness; the assistant manages.
    Returns (scenario, the realised Stamina change of each starter in levels)."""
    s = copy.deepcopy(base); t = s['teams'][side]; t['in_match'] = 'assistant'
    for i in range(t.get('roster_size', len(t['players']))):
        t['players'][i]['native_profile'].update(condition=10000, sharpness=10000, sharpness_secondary=10000, fatigue_raw=0)
    real = []
    for j, (i, _) in enumerate(xi):
        p = t['players'][i]; p['native_profile']['condition'] = d['cond'][j] * 100
        old = max(5, p['attributes'][STAMINA]); new = min(100, max(5, old + d['stam'][j] * STEP * 5))
        p['attributes'][STAMINA] = new; real.append((new - old) / 5)
    return s, real


def build(a):
    import study
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    src = json.loads((STUDY37 / 'meta.json').read_text())['matches']; matches, bases = [], []
    for k, m in enumerate(src):
        b = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default); t = b['teams'][m['side']]; xi = [tuple(x) for x in m['xi']]
        matches.append({'path': m['path'], 'side': m['side'], 'competition': m.get('competition'), 'xi': xi, 'slots': m.get('slots'),
                        'stamina': [round(t['players'][i]['attributes'][STAMINA] / 5) for i, _ in xi]})
        bases.append(b)
        f = bins / f'control_{k}.bin'
        f.write_bytes(A.encode_scenario(A.validate_scenario(apply(b, m['side'], xi, {'cond': [100] * 11, 'stam': [0] * 11})[0])))
    rng = random.Random(a.seed); jobs, configs = [], []
    for c in range(a.configs):
        k = c % len(matches); m = matches[k]; outfield = {j for j, (_, g) in enumerate(m['xi']) if g != 'GK'}
        d = draw(rng, outfield); s, real = apply(bases[k], m['side'], m['xi'], d); seed = c // len(matches) + 1
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
        configs.append({'c': c, 'k': k, 'seed': seed, **d, 'real': real}); jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, seed])
        if c and c % 4000 == 0: print(f'built {c} of {a.configs}', flush=True)
    meta = {'title': 'Study 43: Stamina and the cost of low condition', 'matches': matches, 'configs': a.configs, 'pilot': a.pilot, 'seed': a.seed}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'design.json').write_text(json.dumps({'configs': configs}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f'{len(matches)} matches, {a.configs} configurations')


def pilot(a):
    import overnight
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text())
    design = json.loads((out / 'design.json').read_text())['configs']; n = meta['pilot']; d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = []
    for cfg in design[:4]:
        m = meta['matches'][cfg['k']]; got = S31.host_dump(m['path'], out / 'bins' / f"{cfg['c']}.bin", d / f"{cfg['c']}.json")
        for j, (i, _) in enumerate(m['xi']):
            p = got['teams'][m['side']]['players'][i]
            want = {'stamina': max(5, min(100, max(5, m['stamina'][j] * 5) + cfg['stam'][j] * STEP * 5)), 'condition': cfg['cond'][j] * 100,
                    'sharpness': 10000, 'jadedness': 0}
            have = {'stamina': p['attributes'][STAMINA], 'condition': p['profile'][15], 'sharpness': p['profile'][16], 'jadedness': p['profile'][18]}
            bad += [f"config {cfg['c']} starter {j} {k_}: {have[k_]}, expected {v}" for k_, v in want.items() if abs(have[k_] - v) > 5]
    print(f'Input check (4 configurations, every starter): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    seeds = {}
    for cfg in design[:n]: seeds[cfg['k']] = max(seeds.get(cfg['k'], 0), cfg['seed'])
    pj = jobs[:n] + [['P', f'C|{k}', meta['matches'][k]['path'], str(out / 'bins' / f'control_{k}.bin'), {}, s, 1] for k, s in seeds.items()]
    (out / 'jobs.json').write_text(json.dumps(pj))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = S31.rows_of(out); base = {(r['cond'].split('|')[1], r['seed']): r for r in rows if r['cond'].startswith('C|')}
    key = lambda r: (r['xg'], r['passes'], r['score']); played = diff = nb = 0
    for r in rows:
        if not r['cond'].startswith('P|'): continue
        played += 1; c, k = r['cond'].split('|')[1:]; b = base.get((k, r['seed']))
        if b: nb += 1; diff += key(r) != key(b)
    print(f'Results for {played / n:.1%} of the {n} pilot configurations (need 98%)')
    print(f'Configurations that differ from the unchanged match on the same seed: {diff} of {nb} (need 95%; a few draw nothing)')
    ok = not bad and played >= 0.98 * n and nb and diff >= 0.95 * nb
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- report ----
def ols(rows, names, y):
    """OLS with a constant per saved match (demeaned within match)."""
    import numpy as np
    X = np.array([[r['x'].get(nm, 0.0) for nm in names] for r in rows], float); Y = np.array([r[y] for r in rows], float)
    g = np.array([r['k'] for r in rows])
    for v in np.unique(g):
        s = g == v; X[s] -= X[s].mean(0); Y[s] -= Y[s].mean()
    inv = np.linalg.pinv(X.T @ X); b = inv @ X.T @ Y; e = Y - X @ b; s2 = float(e @ e) / (len(Y) - len(names) - len(np.unique(g)))
    return {'names': names, 'b': b.tolist(), 'se': np.sqrt(np.diag(inv) * s2).tolist(), 'cov': (inv * s2).tolist(), 'n': len(Y)}


def report(a):
    import league
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text())
    design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}; rows, prow = [], []
    for r in S31.rows_of(out):
        if not r['cond'].startswith('P|'): continue
        c, k = map(int, r['cond'].split('|')[1:]); m = meta['matches'][k]; d = design[c]; me = m['side']; o = 1 - me
        xi = [tuple(x) for x in m['xi']]; mins = S31.starter_minutes(r, me, xi); x = {}
        for j, (_, g) in enumerate(xi):
            if g == 'GK': continue
            c_, s_ = d['cond'][j], d['real'][j]
            x['stam'] = x.get('stam', 0) + s_
            if c_ != 100: x[f'n{c_}'] = x.get(f'n{c_}', 0) + 1; x[f'i{c_}'] = x.get(f'i{c_}', 0) + s_
            x['ilin'] = x.get('ilin', 0) + s_ * (100 - c_) / 10
            prow.append({'k': k, 'cond': c_, 'stam': s_, 'base_stamina': m['stamina'][j], 'group': g, 'min': mins[j]})
        rows.append({'k': k, 'x': x, 'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'xGD': r['xg'][me] - r['xg'][o],
                     'xGF': r['xg'][me], 'xGA': r['xg'][o], 'Pts': 3 if r['score'][me] > r['score'][o] else 1 if r['score'][me] == r['score'][o] else 0})
    av = ATTR_VALUE; L = [f"# {meta['title']}", '', f"{len(rows)} replays of {len(meta['matches'])} saved matches, each on its own seed; a constant "
                         f"per saved match. One outfield starter at a time; E = attribute points (xPts ÷ {av}). SE in brackets.", '']
    names = [f'n{c}' for c in LEVELS] + ['stam'] + [f'i{c}' for c in LEVELS]
    an = {}
    for y in ('xPts', 'xGD', 'Pts'):
        f = ols(rows, names, y); an[y] = {k: v for k, v in f.items() if k != 'cov'}
    f = ols(rows, names, 'xPts'); g = lambda nm: (f['b'][names.index(nm)], f['se'][names.index(nm)])
    L += ['## The cost of one starter at each condition, at his own Stamina, and how Stamina changes it', '',
          '| Condition | Cost, xPts a game (SE) | E | Change in the cost per Stamina level (SE) | t | Share of the cost per level |', '|---|---|---|---|---|---|']
    for c in LEVELS:
        b, se = g(f'n{c}'); ib, ise = g(f'i{c}')
        L.append(f'| {c}% | {b:+.4f} ({se:.4f}) | {-b / av:.2f} | {ib:+.4f} ({ise:.4f}) | {ib / ise:+.1f} | {ib / -b if b else float("nan"):+.1%} |')
    sb, sse = g('stam')
    L += ['', f'- One Stamina level for one starter at 100% condition: {sb:+.4f} xPts a game (SE {sse:.4f}), {sb * SEASON:+.3f} a {SEASON}-match season.', '']
    fl = ols(rows, [f'n{c}' for c in LEVELS] + ['stam', 'ilin'], 'xPts'); il, ise = fl['b'][-1], fl['se'][-1]; an['linear'] = {k: v for k, v in fl.items() if k != 'cov'}
    L += [f'- One straight-line interaction (Stamina level × each 10 points below 100%): {il:+.4f} xPts a game (SE {ise:.4f}, t {il / ise:+.1f}); '
          f'{il / av:+.3f} attribute points per level per 10 points of condition.', '']
    # minutes
    import statistics as st
    L += ['## Minutes played by the starter (the assistant takes tired players off)', '', '| Condition | Stamina −5 | 0 | +5 |', '|---|---|---|---|']
    for c in (100,) + LEVELS:
        cells = []
        for s in (-1, 0, 1):
            mm = [p['min'] for p in prow if p['cond'] == c and (p['stam'] > 0 if s > 0 else p['stam'] < 0 if s < 0 else p['stam'] == 0)]
            cells.append(f'{st.mean(mm):.1f} (n {len(mm)})' if mm else '–')
        L.append(f'| {c}% | ' + ' | '.join(cells) + ' |')
    L += ['', '## Other outcomes (cost per starter; interaction per Stamina level)', '', '| Outcome | ' + ' | '.join(f'{c}%' for c in LEVELS) + ' | Stamina | ' + ' | '.join(f'×{c}%' for c in LEVELS) + ' |',
          '|---|' + '---|' * (2 * len(LEVELS) + 1)]
    for y in ('xGD', 'xGF', 'xGA', 'Pts'):
        fy = ols(rows, names, y); L.append(f'| {y} | ' + ' | '.join(f"{b:+.3f} ({se:.3f})" for b, se in zip(fy['b'], fy['se'])) + ' |')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'analysis.json').write_text(json.dumps(an)); print('\n'.join(L))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--configs', type=int, default=16000); b.add_argument('--pilot', type=int, default=300); b.add_argument('--seed', type=int, default=43)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
