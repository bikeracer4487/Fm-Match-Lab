"""Study 39: injuries in a match (the lineup app's design, 2026-12-02-fm27-injuries-in-a-match-lab-study-design.md).

Part 0 found the engine's in-match injury: incident type 6 in the final incident registry (with the minute), and the
player leaving the pitch with his slot kept and not coming back; the runner's summary keeps it as 'injuries'
([side, roster index, minute, started, minute he left, replacement, his in-match condition then]).

  P=port/validation/study39_injuries.py
  .venv/bin/python $P count runs/study39-part0 [--configs 2000]     # Study 36's configurations replayed, injuries counted
  .venv/bin/python $P build runs/study39-injuries --configs N       # Part A: Study 34's matches, every starter drawn
  .venv/bin/python $P pilot runs/study39-injuries --workers 6       # input check, results, Injury Proneness 20 against 1
  .venv/bin/python $P run runs/study39-injuries --workers 6
  .venv/bin/python $P report runs/study39-injuries

Part A's draws, for every starter of the tested team, the goalkeeper included: condition evenly 50-100%, sharpness
evenly 35-100%, jadedness 0 (half) or evenly 400-1,000, Injury Proneness evenly 1-20. Substitutes, the opponent and
everything else as saved; the assistant manages.
"""
import argparse, copy, json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import study31_player_condition as S31

STUDY36 = ROOT / 'runs/study36-condition'
STUDY34 = ROOT / 'runs/study34-others-jadedness'
IP, NATFIT = 63, 65                  # attribute ids: Injury Proneness, Natural Fitness
CHECK_SEEDS = 16                     # the pilot's Injury Proneness check: per match, the whole XI at 20 and at 1
SEASON = 46


# ---- Part 0: the count ----
def count(a):
    import overnight
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    jobs = json.loads((STUDY36 / 'jobs_all.json').read_text())[:a.configs]; (out / 'jobs.json').write_text(json.dumps(jobs))
    meta36 = json.loads((STUDY36 / 'meta.json').read_text())
    overnight.run(out, a.workers)
    rows = S31.rows_of(out); stats = {'team': [0, 0, 0.0], 'opponent': [0, 0, 0.0]}; subs = {'team': [0, 0.0], 'opponent': [0, 0.0]}; ended = played_on = 0
    for r in rows:
        si = int(r['cond'].split('|')[2]); me = meta36['settings'][si]['side']
        for side in (0, 1):
            who = 'team' if side == me else 'opponent'; s = stats[who]; s[1] += 11
            for x in r.get('injuries', []):
                if x[0] != side: continue
                if x[1] is None: played_on += 1
                else: ended += 1
                if x[3]: s[0] += 1
                else: subs[who][0] += 1
            for sd, m, o, i, _ in r['subs']:
                if sd == side: subs[who][1] += r['end'] - m
    L = [f'# Study 39 Part 0: injuries in {len(rows)} replays of Study 36\'s configurations', '',
         'The tested team\'s starters had condition 70-100% and Stamina, Work Rate and Natural Fitness moved; the opponent is as saved.', '',
         '| Side | Injured starters | Starters | Per 1,000 starters a match (SE) | 1 starter in |', '|---|---|---|---|---|']
    for who, (k, n, _) in stats.items():
        L.append(f'| {who} | {k} | {n} | {1000 * k / n:.2f} ({1000 * math.sqrt(k) / n:.2f}) | {n / k:.0f} |' if k else f'| {who} | 0 | {n} | 0 | – |')
    for who, (k, mins) in subs.items(): L.append(f'\nSubstitutes ({who}): {k} injuries in {mins:.0f} minutes on the pitch.')
    L.append(f'\nInjuries that ended the player\'s match: {ended}; played on (no departure found): {played_on}.')
    rate = (stats['team'][0] + stats['opponent'][0]) / (stats['team'][1] + stats['opponent'][1])
    L.append(f'\nBoth sides: 1 starter in {1 / rate:.0f} a match. The design\'s threshold: 1 in 200. '
             + ('PART 0 PASS' if rate >= 1 / 200 else 'PART 0 FAIL'))
    team_rate = stats['team'][0] / stats['team'][1] if stats['team'][1] else 0.0
    size = min(40000, math.ceil(3000 / (11 * team_rate))) if team_rate else 0   # about 3,000 injuries to the team's starters
    (out / 'part0.json').write_text(json.dumps({'pass': rate >= 1 / 200, 'rate_both': rate, 'rate_team': team_rate, 'configs_for_part_a': size}))
    L.append(f'\nPart A size for about 3,000 injured starters of the team (at most 40,000): {size}')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


# ---- Part A: build ----
def draw(rng, n=11):
    return {'cond': [rng.randint(50, 100) for _ in range(n)], 'sharp': [rng.randint(35, 100) for _ in range(n)],
            'jade': [0 if rng.random() < 0.5 else rng.randint(400, 1000) for _ in range(n)], 'ip': [rng.randint(1, 20) for _ in range(n)]}


def apply(base, side, xi, d):
    """Every starter's condition, sharpness (both fields), jadedness and Injury Proneness; the rest as saved."""
    s = copy.deepcopy(base); t = s['teams'][side]; t['in_match'] = 'assistant'
    for j, (i, _) in enumerate(xi):
        p = t['players'][i]; sh = d['sharp'][j] * 100
        p['native_profile'].update(condition=d['cond'][j] * 100, sharpness=sh, sharpness_secondary=sh, fatigue_raw=d['jade'][j])
        p['attributes'][IP] = d['ip'][j] * 5
    return s


def build(a):
    import study
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    src = json.loads((STUDY34 / 'meta.json').read_text())['matches']; matches, bases = [], []
    for k, m in enumerate(src):
        b = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default); t = b['teams'][m['side']]; xi = [tuple(x) for x in m['xi']]
        matches.append({'path': m['path'], 'side': m['side'], 'competition': m.get('competition'), 'xi': xi, 'slots': m.get('slots'),
                        'age': [t['players'][i]['native_profile'].get('age') for i, _ in xi], 'natfit': [round(t['players'][i]['attributes'][NATFIT] / 5) for i, _ in xi]})
        bases.append(b)
        for arm, lv in (('hi', 20), ('lo', 1)):   # the pilot's check: the whole XI at Injury Proneness 20, and at 1
            s = copy.deepcopy(b); tt = s['teams'][m['side']]; tt['in_match'] = 'assistant'
            for i, _ in xi: tt['players'][i]['attributes'][IP] = lv * 5
            f = bins / f'ip{arm}_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
    rng = random.Random(a.seed); jobs, configs = [], []
    for c in range(a.configs):
        k = c % len(matches); m = matches[k]; d = draw(rng)
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(apply(bases[k], m['side'], m['xi'], d))))
        configs.append({'c': c, 'k': k, 'seed': c // len(matches) + 1, **d}); jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, c // len(matches) + 1])
        if c and c % 5000 == 0: print(f'built {c} of {a.configs}', flush=True)
    meta = {'title': 'Study 39: injuries in a match', 'matches': matches, 'configs': a.configs, 'pilot': a.pilot, 'seed': a.seed}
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
            want = {'IP': cfg['ip'][j] * 5, 'condition': cfg['cond'][j] * 100, 'jadedness': cfg['jade'][j]}
            have = {'IP': p['attributes'][IP], 'condition': p['profile'][15], 'jadedness': p['profile'][18]}
            if cfg['jade'][j] <= 383: want['sharpness'] = cfg['sharp'][j] * 100; have['sharpness'] = p['profile'][16]
            bad += [f"config {cfg['c']} starter {j} {k_}: {have[k_]}, expected {v}" for k_, v in want.items() if have[k_] != v]
    print(f'Input check (4 configurations, every starter): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    pj = jobs[:n] + [['P', f'X|{arm}|{k}', m['path'], str(out / 'bins' / f'ip{arm}_{k}.bin'), {}, CHECK_SEEDS, 1] for k, m in enumerate(meta['matches']) for arm in ('hi', 'lo')]
    (out / 'jobs.json').write_text(json.dumps(pj))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = S31.rows_of(out); played = sum(1 for r in rows if r['cond'].startswith('P|'))
    hurt = {'hi': 0, 'lo': 0}; reps = {'hi': 0, 'lo': 0}
    for r in rows:
        if not r['cond'].startswith('X|'): continue
        _, arm, k = r['cond'].split('|'); side = meta['matches'][int(k)]['side']; reps[arm] += 1
        hurt[arm] += sum(1 for x in r.get('injuries', []) if x[0] == side and x[3])
    h, l_ = hurt['hi'], hurt['lo']; t = (h - l_) / math.sqrt(h + l_) if h + l_ else 0.0
    print(f'Results for {played / n:.1%} of the {n} pilot configurations (need 98%)')
    print(f'Injury Proneness read: the XI at 20 had {h} injured starters in {reps["hi"]} replays, at 1 {l_} in {reps["lo"]} (t {t:+.1f}; '
          f'{"the engine reads it" if abs(t) >= 2 else "no difference seen"})')
    ok = not bad and played >= 0.98 * n
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- report ----
def player_rows(out):
    """One row per starter of the tested team in each played configuration: his draws, saved age and Natural Fitness,
    group, minutes on the pitch, whether he was injured (and when, and his in-match condition then)."""
    meta = json.loads((out / 'meta.json').read_text()); design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}
    rows, subs = [], []
    for r in S31.rows_of(out):
        if not r['cond'].startswith('P|'): continue
        c, k = map(int, r['cond'].split('|')[1:]); m = meta['matches'][k]; d = design[c]; side = m['side']; xi = [tuple(x) for x in m['xi']]
        mins = S31.starter_minutes(r, side, xi); inj = {x[1]: x for x in r.get('injuries', []) if x[0] == side}
        for j, (i, g) in enumerate(xi):
            x = inj.get(i)
            rows.append({'c': c, 'k': k, 'group': g, 'cond': d['cond'][j], 'sharp': d['sharp'][j], 'jade': d['jade'][j], 'ip': d['ip'][j],
                         'age': m['age'][j], 'natfit': m['natfit'][j], 'minutes': max(mins[j], 0.5), 'injured': int(bool(x and x[3])),
                         'minute': x[2] if x else None, 'cond_then': x[6] if x and len(x) > 6 else None})
        for sd, minute, o, on, _ in r['subs']:
            if sd != side: continue
            x = inj.get(on); subs.append({'minutes': max(r['end'] - minute, 0.5), 'injured': int(bool(x and not x[3]))})
        for x in r.get('injuries', []):
            if x[0] == side and x[1] is None: rows.append({'c': c, 'k': k, 'unplaced': True})
    return meta, [r for r in rows if not r.get('unplaced')], subs, sum(1 for r in rows if r.get('unplaced'))


def poisson(X, y, expo, names, iters=50):
    """Poisson regression with log(exposure) offset, by IRLS: {'names','b','se','cov'}."""
    import numpy as np
    b = np.zeros(X.shape[1]); b[0] = math.log(max(y.sum(), 1) / expo.sum())
    for _ in range(iters):
        mu = expo * np.exp(X @ b); W = mu; z = X @ b + (y - mu) / np.maximum(mu, 1e-12)
        XtW = X.T * W; cov = np.linalg.pinv(XtW @ X); nb = cov @ (XtW @ z)
        if np.max(np.abs(nb - b)) < 1e-9: b = nb; break
        b = nb
    return {'names': names, 'b': b, 'se': np.sqrt(np.diag(cov)), 'cov': cov}


def report(a):
    import numpy as np
    out = Path(a.out).resolve(); meta, rows, subs, unplaced = player_rows(out)
    n = len(rows); k_inj = sum(r['injured'] for r in rows); per = lambda rr: (1000 * sum(r['injured'] for r in rr) / len(rr), 1000 * math.sqrt(max(sum(r['injured'] for r in rr), 1)) / len(rr))
    L = [f"# {meta['title']}", '', f"{n // 11} replays; {n} starters of the tested team; {k_inj} injured ({1000 * k_inj / n:.2f} per 1,000 starters a match). "
         f"Injuries where no departing player could be found (played on or not placed): {unplaced}.", '']
    bands = {'condition': ('cond', [(95, 100), (85, 94), (75, 84), (65, 74), (50, 64)]), 'jadedness': ('jade', [(0, 0), (400, 599), (600, 799), (800, 1000)]),
             'sharpness': ('sharp', [(85, 100), (68, 84), (52, 67), (35, 51)]), 'Injury Proneness': ('ip', [(1, 5), (6, 10), (11, 15), (16, 20)])}
    ages = sorted({r['age'] for r in rows if r['age'] is not None})
    if ages: q = np.quantile(ages, [0, 0.33, 0.67, 1]).astype(int).tolist(); bands['age'] = ('age', [(q[0], q[1]), (q[1] + 1, q[2]), (q[2] + 1, q[3])])
    an = {'n': n, 'injured': k_inj, 'bands': {}}
    for title, (key, bs) in bands.items():
        L += [f'## By {title}', '', '| Band | Starters | Injured | Per 1,000 starters a match (SE) | Ratio to the first band (SE) |', '|---|---|---|---|---|']
        first = None
        for lo, hi in bs:
            rr = [r for r in rows if r[key] is not None and lo <= r[key] <= hi]
            if not rr: continue
            v, s_ = per(rr); kk = sum(r['injured'] for r in rr)
            if first is None: first = (v, kk)
            ratio = v / first[0] if first[0] else float('nan'); rse = ratio * math.sqrt(1 / max(kk, 1) + 1 / max(first[1], 1))
            L.append(f"| {lo}-{hi} | {len(rr)} | {kk} | {v:.2f} ({s_:.2f}) | {ratio:.2f} ({rse:.2f}) |"); an['bands'].setdefault(title, []).append([lo, hi, len(rr), kk, v, s_])
        L.append('')
    # the fit: injuries per minute on the pitch
    ks = sorted({r['k'] for r in rows}); groups = sorted({r['group'] for r in rows})
    names = ['const', 'cond_minus10', 'sharp_minus10', 'jade_per100', 'ip', 'age', 'natfit'] + [f'g:{g}' for g in groups[1:]] + [f'm:{k}' for k in ks[1:]]
    def Xrow(r, inter=False):
        v = [1, (100 - r['cond']) / 10, (100 - r['sharp']) / 10, r['jade'] / 100, r['ip'] - 10, (r['age'] or 25) - 25, r['natfit'] - 10]
        v += [1.0 if r['group'] == g else 0.0 for g in groups[1:]] + [1.0 if r['k'] == k else 0.0 for k in ks[1:]]
        if inter: v.append(1.0 if (r['cond'] < 75 and r['ip'] >= 15) else 0.0); v += [1.0 if r['cond'] < 75 else 0.0, 1.0 if r['ip'] >= 15 else 0.0]
        return v
    X = np.array([Xrow(r) for r in rows]); y = np.array([r['injured'] for r in rows], float); e = np.array([r['minutes'] for r in rows], float)
    f = poisson(X, y, e, names); an['fit'] = {'names': names, 'b': f['b'].tolist(), 'se': f['se'].tolist()}
    L += ['## The fit: injuries per minute on the pitch (Poisson, a constant per saved match and per group)', '', '| Term | Ratio (95% range) | t |', '|---|---|---|']
    for nm, label in (('cond_minus10', '10 points less condition'), ('sharp_minus10', '10 points less sharpness'), ('jade_per100', '100 more jadedness'),
                      ('ip', 'one point more Injury Proneness'), ('age', 'one year older'), ('natfit', 'one level more Natural Fitness')):
        i = names.index(nm); b, s_ = f['b'][i], f['se'][i]
        L.append(f'| {label} | {math.exp(b):.3f} ({math.exp(b - 1.96 * s_):.3f}-{math.exp(b + 1.96 * s_):.3f}) | {b / s_:+.1f} |')
    for g in groups[1:]:
        i = names.index(f'g:{g}'); b, s_ = f['b'][i], f['se'][i]; L.append(f'| {g} against {groups[0]} | {math.exp(b):.2f} | {b / s_:+.1f} |')
    # do the risks multiply? tired (below 75%) and prone (15+), with each alone
    Xi = np.array([Xrow(r, True) for r in rows]); fi = poisson(Xi, y, e, names + ['tired×prone', 'tired', 'prone'])
    b, s_ = fi['b'][-3], fi['se'][-3]
    L += ['', f"**Do the risks multiply?** A tired (below 75%) and injury-prone (15 or more) starter against the product of each alone: "
          f"ratio {math.exp(b):.2f} (t {b / s_:+.1f}); 1 means they multiply.", '']
    # substitutes against starters, per minute
    sm = sum(r['minutes'] for r in rows); sk = k_inj; bm = sum(s['minutes'] for s in subs); bk = sum(s['injured'] for s in subs)
    if bm:
        rs, rb = sk / sm, bk / bm; ratio = rb / rs if rs else float('nan')
        L.append(f"**Substitutes:** {bk} injuries in {bm:.0f} minutes against starters' {sk} in {sm:.0f}: per minute {ratio:.2f} times the starters' "
                 f"rate (SE {ratio * math.sqrt(1 / max(bk, 1) + 1 / max(sk, 1)):.2f}).")
    ct = [r['cond_then'] for r in rows if r['injured'] and r['cond_then'] is not None]
    if ct: L.append(f"\n**In-match condition when hurt:** mean {np.mean(ct) / 100:.1f}% (median {np.median(ct) / 100:.0f}%), n {len(ct)}.")
    mins_ = [r['minute'] for r in rows if r['injured']]
    if mins_: L.append(f"\n**Minute of the injury:** first half {sum(1 for x in mins_ if x <= 45)}, second half {sum(1 for x in mins_ if x > 45)}.")
    # a season: base rate for a starter at 100%, 100% sharpness, no jadedness, Injury Proneness 10, mean age and NF, 90 minutes
    base = sum(r['injured'] for r in rows if r['cond'] >= 95 and r['jade'] == 0 and 6 <= r['ip'] <= 15) / max(1, sum(1 for r in rows if r['cond'] >= 95 and r['jade'] == 0 and 6 <= r['ip'] <= 15))
    rc, rj, ri = (math.exp(f['b'][names.index(x)]) for x in ('cond_minus10', 'jade_per100', 'ip'))
    L += ['', '## A season (46 matches) for one starter', '', f"Base: {SEASON * base:.2f} injuries a season at 95-100%, no jadedness, Injury Proneness 6-15 ({1000 * base:.2f} per 1,000 a match).",
          f"- At 80% condition every match instead of 100%: × {rc ** 2:.2f}, {SEASON * base * (rc ** 2 - 1):+.2f} injuries a season.",
          f"- At jadedness 700 instead of 0: × {rj ** 7:.2f}, {SEASON * base * (rj ** 7 - 1):+.2f}.",
          f"- Injury Proneness 15 instead of 5: × {ri ** 10:.2f}, {SEASON * base * (ri ** 10 - 1):+.2f}."]
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'analysis.json').write_text(json.dumps(an)); print('\n'.join(L))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('count'); c.add_argument('out'); c.add_argument('--configs', type=int, default=2000); c.add_argument('--workers', type=int, default=6)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--configs', type=int, default=27000); b.add_argument('--pilot', type=int, default=300); b.add_argument('--seed', type=int, default=39)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'count': count, 'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
