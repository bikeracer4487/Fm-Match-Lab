"""Study 34 Part 1: how much match sharpness the engine takes off a jaded player at kick-off, at every saved sharpness.

The lineup app's design (its 2026-12-01-fm27-jadedness-and-sharpness-together-lab-study-design.md, section 4). Every
player of both sides of a few saved matches gets a written sharpness (100, 90, 75, 60, 50 or 35%) and jadedness (0,
300, 400, 500, 600, 700, 850 or 1,000), condition 100% or 70%, so that every pair is written for at least five players.
The host (with the `sharpness_at_kickoff` log, port/mac_host/fm27_mac_scenario.h) logs each jaded player's sharpness
after the engine's preparation and is stopped there: no match is played. Jadedness 0 is not logged; the host's
readback passing shows its sharpness was not changed.

  .venv/bin/python port/validation/study34_sharpness_drop.py read runs/study34-part1 --matches 3 4 8 13 [--host PATH]
  .venv/bin/python port/validation/study34_sharpness_drop.py report runs/study34-part1     # table, fit, what moves it
  .venv/bin/python port/validation/study34_sharpness_drop.py analyse runs/study34-others-jadedness   # Part 2: the two forms
"""
import argparse, json, math, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
SHARP = (100, 90, 75, 60, 50, 35)
JADE = (0, 300, 400, 500, 600, 700, 850, 1000)
STUDY34 = ROOT / 'runs/study34-others-jadedness'


def assign(sizes):
    """Per run (sizes = players per run), a (sharpness %, jadedness, condition %) per player: the 48 pairs in turn, each
    pair's condition alternating between its passes, so every pair meets both conditions once it has two players."""
    pairs = [(s, j) for s in SHARP for j in JADE]; out, n = [], 0
    for size in sizes:
        run = []
        for _ in range(size):
            s, j = pairs[n % len(pairs)]; run.append((s, j, 100 if (n // len(pairs)) % 2 == 0 else 70)); n += 1
        out.append(run)
    return out


def fit(rows):
    """Fits the drop (written − read, in sharpness points) as rate × max(0, jadedness − threshold) points ('points') or
    the same times saved sharpness ÷ 100 ('share'); threshold searched 250-450. The floor: the lowest sharpness read
    for clearly jaded players (500 and above) when it is reached from at least two pairs of levels; 'lifted' when
    players written below it are read at it. Readings at or below the floor are left out of the fit."""
    T = [r for r in rows if r['jade'] >= 500]; lo = min(r['read'] for r in T)
    floor = round(lo, 2) if len({(r['written'], r['jade']) for r in T if r['read'] <= lo + 0.01}) >= 2 else None
    res = {'floor': floor, 'lifted': bool(floor is not None and any(r['written'] < floor - 0.01 and abs(r['read'] - floor) < 0.01 for r in T))}
    use = [r for r in rows if floor is None or not r['jade'] or (r['read'] > floor + 0.01 and r['written'] > floor + 0.01)]
    for model in ('points', 'share'):
        best = None
        for t in range(250, 451):
            x = [max(0, r['jade'] - t) * (r['written'] / 100 if model == 'share' else 1) for r in use]
            y = [r['written'] - r['read'] for r in use]; sxx = sum(v * v for v in x)
            if not sxx: continue
            rate = sum(a * b for a, b in zip(x, y)) / sxx; e = [b - rate * a for a, b in zip(x, y)]
            sd = math.sqrt(sum(v * v for v in e) / max(1, len(e) - 2))
            if best is None or sd < best['sd'] - 1e-12: best = {'threshold': t, 'rate': rate, 'sd': sd}
        res[model] = best
    res['best'] = min(('points', 'share'), key=lambda m: res[m]['sd'])
    return res


def kickoff(sharpness, jadedness, f):
    """Sharpness (%) at kick-off from the saved sharpness and jadedness, by fit f: unchanged up to the threshold, then
    the fitted drop, not below the floor (and lifted to it from below when f says the engine does that)."""
    m = f[f['best']]; over = max(0, jadedness - m['threshold'])
    if not over: return sharpness
    v = sharpness - m['rate'] * over * (sharpness / 100 if f['best'] == 'share' else 1)
    if f['floor'] is None: return v
    return max(f['floor'], v) if (f['lifted'] or sharpness >= f['floor']) else sharpness


TOLERANCE = 3.5   # sharpness points: Part 1's largest miss away from 400 was 2.2; one Study 34 starter misses by 2.9


def kickoff_mismatches(cfg, xi, side, events, fit, tol=TOLERANCE):
    """Each jaded starter's sharpness after preparation (events: the host's sharpness_at_kickoff lines) against the
    fit's value for his written sharpness and jadedness. At 400 the engine's threshold varies by player, so there the
    written value is accepted too. [] = as Part 1 says."""
    got = {e['player']: e['sharpness'] / 100 for e in events if e['side'] == side}; msgs = []
    for j, (i, _) in enumerate(xi):
        s, jd = cfg['sharp'][j], cfg['jade'][j]
        if not jd: continue
        if i not in got: msgs.append(f'slot {j}: jadedness {jd} written, sharpness not read'); continue
        want = kickoff(s, jd, fit); ok = abs(got[i] - want) <= tol or (jd <= 400 and abs(got[i] - s) < 0.01)
        if not ok: msgs.append(f'slot {j}: sharpness {got[i]:.2f} at kick-off, expected {want:.2f} (written {s}, jadedness {jd})')
    return msgs


def prepare(host, fixture, scenario, log, env, timeout=300):
    """Runs the host on one scenario until its readback is verified (or it exits), then stops it: no match is played.
    Returns ('ok' | 'exit' | 'timeout', the sharpness_at_kickoff events, the log's lines)."""
    proc = subprocess.Popen([str(host), '--fixture', str(fixture), '--seed', '1', '--scenario-file', str(scenario), '--output', str(log)],
                            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0, status = time.time(), 'timeout'
    while time.time() - t0 < timeout:
        txt = log.read_text() if log.exists() else ''
        if 'native_scenario_readback_verified' in txt: status = 'ok'; break
        if 'host_exit' in txt or proc.poll() is not None: status = 'exit'; break
        time.sleep(0.5)
    proc.kill(); proc.wait(); lines = (log.read_text() if log.exists() else '').splitlines()
    return status, [e for e in map(json.loads, lines) if e.get('event') == 'sharpness_at_kickoff'], lines


def host_env(host):
    import desktop_platform
    return dict(os.environ, FM27_ENGINE_ROOT=str(Path(host).parent.parent), FM27_GAME_ROOT=os.environ.get('FM27_GAME_ROOT') or str(desktop_platform.find_game_root()))


KNOTS = (90, 75, 60, 50, 35)   # Study 31's sharpness levels: the effective-sharpness curve is straight between them


def tent(v):
    """Weights on KNOTS (100 = no cost, no term) for a sharpness v: straight lines between neighbouring levels."""
    pts = (100,) + KNOTS; v = max(min(v, 100), KNOTS[-1]); w = {}
    for hi, lo in zip(pts, pts[1:]):
        if lo <= v <= hi:
            x = (hi - v) / (hi - lo)
            if hi != 100 and 1 - x: w[hi] = 1 - x
            if x: w[lo] = x
            return w
    return w


def ols(Z, names, rows, measure):
    """OLS with a constant per saved match; all-zero columns left out. {'names', 'b', 'se', 'cov', 'n', 'sd'}."""
    import numpy as np
    keep = [i for i in range(Z.shape[1]) if Z[:, i].any()]; Z = Z[:, keep]; names = [names[i] for i in keep]
    y = np.array([r['m'][measure] for r in rows], float); ks = sorted({r['k'] for r in rows})
    D_ = np.zeros((len(rows), len(ks))); D_[np.arange(len(rows)), [ks.index(r['k']) for r in rows]] = 1; M = np.hstack([Z, D_])
    XtX = M.T @ M; b = np.linalg.solve(XtX, M.T @ y); e = y - M @ b; s2 = e @ e / (len(y) - M.shape[1]); cov = np.linalg.inv(XtX) * s2; k = Z.shape[1]
    return {'names': names, 'b': b[:k].tolist(), 'se': np.sqrt(np.diag(cov))[:k].tolist(), 'cov': cov[:k, :k].tolist(), 'n': len(rows), 'sd': float(np.sqrt(s2))}


def coef(f, name):
    i = f['names'].index(name); return f['b'][i], f['se'][i]


def lin(f, weights):
    """A linear combination {name: weight} of a fit's coefficients (names it lacks count 0): (value, standard error)."""
    import numpy as np
    w = {n: v for n, v in weights.items() if n in f['names']}
    if not w: return 0.0, 0.0
    idx = [f['names'].index(n) for n in w]; v = np.array(list(w.values())); C = np.array(f['cov'])[np.ix_(idx, idx)]
    return float(v @ np.array(f['b'])[idx]), float(np.sqrt(v @ C @ v))


def fit_separate(rows, meta, measure):
    """The app's present form: Study 31's terms (a term per sharpness level and per jadedness level) and their
    interaction, pooled to unsharp (75% and below) with jaded (600 and above), per outfield starter."""
    import numpy as np, study31_player_condition as S31
    Z, names = S31.matrix(rows, meta, False)
    x = [sum(1 for s, j, g in zip(r['sharp'], r['jade'], r['groups']) if g != 'GK' and s <= 75 and j >= 600) for r in rows]
    return ols(np.hstack([Z, np.array(x, float)[:, None]]), names + ['unsharp×jaded|OUT'], rows, measure)


def fit_effective(rows, meta, measure, kfit):
    """Each starter's sharpness replaced by his kick-off sharpness from Part 1 (kfit), costed on a curve straight between
    Study 31's levels (terms esharpK|OUT and |GK); the jadedness terms are what is left over."""
    import numpy as np, study31_player_condition as S31
    Z, names = S31.matrix(rows, meta, False)
    keep = [i for i, n in enumerate(names) if not n.startswith(('sharp', 'attr×sharp'))]
    extra = [f'esharp{K}|{G}' for K in KNOTS for G in ('OUT', 'GK')]; col = {n: i for i, n in enumerate(extra)}; E = np.zeros((len(rows), len(extra)))
    for r, row in enumerate(rows):
        for s, j, g in zip(row['sharp'], row['jade'], row['groups']):
            for K, w in tent(kickoff(s, j, kfit)).items(): E[r, col[f"esharp{K}|{'GK' if g == 'GK' else 'OUT'}"]] += w
    return ols(np.hstack([Z[:, keep], E]), [names[i] for i in keep] + extra, rows, measure)


STUDY32 = {400: 0.0, 500: 0.2, 600: 0.7, 700: 0.9, 850: 1.3, 1000: 1.8}   # whole squad ÷ 11, attribute points


def analyse(a):
    """Part 2: the two fits of Study 34's replays, in attribute points, with Part 1's formula; report_jaded.md."""
    import study31_player_condition as S31
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); rows = S31.load_rows(out)
    kfit = json.loads((Path(a.fit).resolve() / 'fit.json').read_text()); km = kfit[kfit['best']]
    sep, eff = fit_separate(rows, meta, 'xPts'), fit_effective(rows, meta, 'xPts', kfit)
    from collections import Counter
    mix = Counter(g for r in rows for g in r['groups'] if g != 'GK'); tot = sum(mix.values())
    av, av_se = lin(sep, {f'attr|{g}': mix[g] / tot for g in S31.OUTFIELD})
    E = lambda v_se: (-v_se[0] / av, v_se[1] / abs(av))
    cell = lambda v_se: f'{E(v_se)[0]:.2f} ({E(v_se)[1]:.2f})'
    tcell = lambda v_se: f'{v_se[0]:+.3f} (t {v_se[0] / v_se[1]:+.1f})' if v_se[1] else '0'
    sharp_w = lambda s: {} if s == 100 else {f'sharp{s}|OUT': 1}
    def sep_cost(s, j):
        w = {**sharp_w(s), **({f'jade{j}|OUT': 1} if j else {})}
        if s <= 75 and j >= 600: w['unsharp×jaded|OUT'] = 1
        return lin(sep, w)
    def eff_cost(s, j, left=True):
        w = {f'esharp{K}|OUT': v for K, v in tent(kickoff(s, j, kfit)).items()}
        if left and j: w[f'jade{j}|OUT'] = w.get(f'jade{j}|OUT', 0) + 1
        return lin(eff, w)
    L = ['# Study 34: a jaded player who is also unsharp (one outfield starter; the two clubs\' own squads)', '',
         f"{len(rows)} replays of {len(meta['matches'])} saved matches. E = cost in attribute points (÷ {av:.4f}, SE {av_se:.4f}, the value of one "
         'point on every attribute of an outfield starter in this run). Per game; t or standard error in brackets. One regression per form, '
         'with a constant per saved match; residual sd ' + f"{sep['sd']:.3f} (separate) and {eff['sd']:.3f} (effective sharpness).", '',
         '## Part 1\'s formula', '',
         f"Kick-off sharpness = max({kfit['floor']:.0f}%, saved − (jadedness − {km['threshold']}) ÷ {1 / km['rate']:.1f}) above jadedness {km['threshold']}"
         + (f"; a jaded player below {kfit['floor']:.0f}% is lifted to it" if kfit['lifted'] else '') + f" (residual sd {km['sd']:.2f} points).", '',
         '## Jadedness at 100% saved sharpness (separate costs)', '',
         '| Jadedness | xPts | E (SE) | Study 32 ÷ 11 | Effective sharpness alone predicts, E | Left over, E (SE) | Left over, xPts |', '|---|---|---|---|---|---|---|']
    for j in S31.JADED:
        L.append(f"| {j} | {tcell(lin(sep, {f'jade{j}|OUT': 1}))} | {cell(lin(sep, {f'jade{j}|OUT': 1}))} | {STUDY32[j]:.1f} | "
                 f"{E(eff_cost(100, j, False))[0]:.2f} (kick-off {kickoff(100, j, kfit):.1f}%) | {cell(lin(eff, {f'jade{j}|OUT': 1}))} | {tcell(lin(eff, {f'jade{j}|OUT': 1}))} |")
    L += ['', f"Interaction, unsharp (75% and below) with jaded (600 and above), per outfield starter: {tcell(lin(sep, {'unsharp×jaded|OUT': 1}))}, "
          f"E {cell(lin(sep, {'unsharp×jaded|OUT': 1}))}.", '',
          '## Sharpness curves (no jadedness)', '', '| Sharpness | Separate: E (SE) | Effective-sharpness curve: E (SE) |', '|---|---|---|']
    for K in KNOTS: L.append(f"| {K}% | {cell(lin(sep, {f'sharp{K}|OUT': 1}))} | {cell(lin(eff, {f'esharp{K}|OUT': 1}))} |")
    lowest = min(kickoff(s, j, kfit) for s in (100,) + KNOTS for j in (0,) + S31.JADED)
    L += ['', f'Lowest effective sharpness reached: {lowest:.0f}%' + (' (the floor lifts jaded players; nothing below 35% to measure)' if lowest >= 35 else ''), '',
          '## The two forms at each pair of levels (E against 100% and rested)', '',
          '| Sharpness | ' + ' | '.join(str(j) for j in (0,) + S31.JADED) + ' |', '|---' * (len(S31.JADED) + 2) + '|']
    worst = 0.0
    for sh in (100,) + KNOTS:
        cells = []
        for j in (0,) + S31.JADED:
            a_, b_ = E(sep_cost(sh, j))[0], E(eff_cost(sh, j))[0]; worst = max(worst, abs(a_ - b_)); cells.append(f'{a_:.2f} / {b_:.2f}')
        L.append(f'| {sh}% | ' + ' | '.join(cells) + ' |')
    L += ['', f'Separate / effective sharpness with its left-over terms. Largest difference: {worst:.2f} attribute points.', '',
          '## Goalkeeper', '', '| Jadedness | Separate, xPts | Left over, xPts |', '|---|---|---|']
    L += [f"| {j} | {tcell(lin(sep, {f'jade{j}|GK': 1}))} | {tcell(lin(eff, {f'jade{j}|GK': 1}))} |" for j in S31.JADED]
    (out / 'report_jaded.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))
    (out / 'analysis_jaded.json').write_text(json.dumps({'separate': sep, 'effective': eff, 'attr_value': [av, av_se], 'kickoff_fit': kfit}))


def read(a):
    import study
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True); (out / 'bins').mkdir(exist_ok=True); (out / 'logs').mkdir(exist_ok=True)
    meta = json.loads((STUDY34 / 'meta.json').read_text()); A = study.app(); ids = study.attribute_ids()
    nf, st = ids['naturalfitness'][0], ids['stamina'][0]
    bases = [(k, A.validate_scenario(A.SAVED_MATCHES.open(meta['matches'][k]['path']).default)) for k in a.matches]
    sizes = [sum(len(t['players']) for t in b['teams']) for _ in range(a.runs) for _, b in bases]
    plan = assign(sizes); host = Path(a.host).resolve() if a.host else ROOT / 'private/engine_dev/fm27_native/fm27_mac_host'
    env = host_env(host)
    rows, n = [], 0
    for r in range(a.runs):
        for k, b in bases:
            s = json.loads(json.dumps(b)); levels = plan[n]; n += 1; who = []
            for side, t in enumerate(s['teams']):
                for i, p in enumerate(t['players']):
                    sh, jd, cd = levels[len(who)]
                    p['native_profile'].update(condition=cd * 100, sharpness=sh * 100, sharpness_secondary=sh * 100, fatigue_raw=jd)
                    who.append({'side': side, 'player': i, 'written': sh, 'jade': jd, 'cond': cd, 'starter': i in t['lineup'],
                                'nf': p['attributes'][nf] / 5, 'stamina': p['attributes'][st] / 5, 'age': p['native_profile'].get('age')})
            v = A.validate_scenario(s); f = out / 'bins' / f'{k}_{r}.bin'; f.write_bytes(A.encode_scenario(v)); log = out / 'logs' / f'{k}_{r}.jsonl'
            status, events, lines = prepare(host, meta['matches'][k]['path'], f, log, env)
            got = {(e['side'], e['player']): e for e in events}
            print(f'match {k} run {r}: {status}, {len(got)} jaded players read', flush=True)
            if status != 'ok': print('  ', [l[:160] for l in lines if 'mismatch' in l or 'host_exit' in l]); continue
            for w in who:
                e = got.get((w['side'], w['player']))
                if w['jade'] and not e: continue   # no jadedness edit (the saved value already): not read
                rows.append({**w, 'k': k, 'run': r, 'read': e['sharpness'] / 100 if e else w['written'],
                             'secondary': e['secondary'] / 100 if e else w['written'], 'cond_read': e['condition'] / 100 if e else w['cond']})
    (out / 'readings.jsonl').write_text(''.join(json.dumps(x) + '\n' for x in rows))
    print(f'{len(rows)} readings written to {out / "readings.jsonl"}')


def report(a):
    out = Path(a.out).resolve(); rows = [json.loads(l) for l in open(out / 'readings.jsonl')]
    for r in rows: r['drop'] = r['written'] - r['read']
    f = fit(rows); m = f[f['best']]
    pred = lambda r: r['written'] - kickoff(r['written'], r['jade'], f)
    L = ['# Study 34 Part 1: sharpness taken off at kick-off, by saved sharpness and jadedness', '',
         f"{len(rows)} readings ({len({(r['k'], r['run']) for r in rows})} preparations of {len({r['k'] for r in rows})} saved matches, both sides, "
         'starters and substitutes); sharpness points (of 100) taken off: mean (lowest-highest), n.', '',
         '| Saved sharpness | ' + ' | '.join(str(j) for j in JADE) + ' |', '|---' * (len(JADE) + 1) + '|']
    for s in SHARP:
        cells = []
        for j in JADE:
            d = [r['drop'] for r in rows if r['written'] == s and r['jade'] == j]
            cells.append(f'{sum(d) / len(d):.1f} ({min(d):.1f}-{max(d):.1f}), {len(d)}' if d else '-')
        L.append(f'| {s}% | ' + ' | '.join(cells) + ' |')
    L += ['', '## The formula', '']
    for model, words in (('points', 'the same number of points at every sharpness'), ('share', 'a share of the saved sharpness')):
        mm = f[model]; L.append(f"- **{model}** ({words}): {mm['rate'] * 20:.3f} points per 20 jadedness above {mm['threshold']}"
                                f"{' at 100%' if model == 'share' else ''}; residual sd {mm['sd']:.2f} points")
    L.append(f"- **Better:** {f['best']}. **Floor:** " + (f"{f['floor']:.2f}%: no jaded player is read below it"
                                                           + ("; players written below it are lifted to it" if f['lifted'] else '')
                                                           + ' (those readings are left out of the fit)' if f['floor'] is not None
                                                           else f"none seen (lowest reading {min(r['read'] for r in rows):.2f}%)"))
    res = lambda rs: [r['drop'] - pred(r) for r in rs if r['jade'] > m['threshold'] + 50]
    def line(label, xs, ys):
        if not xs or not ys: return f'- {label}: not enough readings'
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        se = math.sqrt((sum((v - mx) ** 2 for v in xs) / max(1, len(xs) - 1)) / len(xs) + (sum((v - my) ** 2 for v in ys) / max(1, len(ys) - 1)) / len(ys))
        return f'- {label}: residual {mx:+.2f} against {my:+.2f} points (difference {mx - my:+.2f}, SE {se:.2f}; n {len(xs)} / {len(ys)})'
    J = [r for r in rows if r['jade'] > m['threshold'] + 50]
    med = lambda key: sorted(r[key] for r in J)[len(J) // 2]
    L += ['', '## What else moves it (residuals from the formula, jaded players only)', '',
          line('condition 70% against 100%', res([r for r in J if r['cond'] == 70]), res([r for r in J if r['cond'] == 100])),
          line('substitutes against starters', res([r for r in J if not r['starter']]), res([r for r in J if r['starter']])),
          line(f"Natural Fitness above {med('nf'):.0f} against at or below", res([r for r in J if r['nf'] > med('nf')]), res([r for r in J if r['nf'] <= med('nf')])),
          line(f"Stamina above {med('stamina'):.0f} against at or below", res([r for r in J if r['stamina'] > med('stamina')]), res([r for r in J if r['stamina'] <= med('stamina')])),
          line(f"age above {med('age')} against at or below", res([r for r in J if r['age'] > med('age')]), res([r for r in J if r['age'] <= med('age')])),
          f"- condition after preparation unchanged: {sum(abs(r['cond_read'] - r['cond']) < 0.01 for r in rows)} of {len(rows)}; "
          f"second sharpness field unchanged: {sum(abs(r['secondary'] - r['written']) < 0.01 for r in rows)} of {len(rows)}"]
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'fit.json').write_text(json.dumps(f)); print('\n'.join(L))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('read'); r.add_argument('out'); r.add_argument('--matches', type=int, nargs='+', default=[3, 4, 8, 13])
    r.add_argument('--runs', type=int, default=3); r.add_argument('--host', help='host built with the sharpness_at_kickoff log (default private/engine_dev/...)')
    t = sub.add_parser('report'); t.add_argument('out')
    n = sub.add_parser('analyse', help="Part 2: Study 34's replays in the two forms"); n.add_argument('out'); n.add_argument('--fit', default=str(ROOT / 'runs/study34-part1'))
    a = p.parse_args(); {'read': read, 'report': report, 'analyse': analyse}[a.cmd](a)


if __name__ == '__main__': main()
