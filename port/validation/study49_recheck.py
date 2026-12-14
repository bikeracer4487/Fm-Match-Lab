"""Study 49: does FM27 27.2 change what the lineup app already relies on? Earlier studies replayed on the installed engine.

Each earlier study's own configurations (its saved matches, scenario files and seeds, kept in its runs/ folder) are
played again on the installed host, a subset of them, and the study's own report is run twice: on the new results and
on the earlier results of the same configurations. So the two columns differ only in the engine.

  setup     for every study below: runs/s49-<name> (the first N configurations, to play) and runs/s49-<name>-before (the
            earlier results of those configurations); nothing is built, the scenario files stay in the earlier folder
  run       play one study's configurations (resumable)
  report    the study's own report on both folders (written to each folder's report.md)
  compare   the fitted terms of both folders side by side, each difference with its SE (runs/s49-<name>/compare.md)
  curves    condition, sharpness, jadedness and slot-rating costs over the reruns that carry them, in attribute points

  P=port/validation/study49_recheck.py
  .venv/bin/python $P setup
  .venv/bin/python $P run condition [--workers 10]
  .venv/bin/python $P report condition
  .venv/bin/python $P compare condition

Studies (name: earlier folder, configurations replayed, the script whose report is used):
  condition    Study 43, runs/study43-stamina-condition, 12,000: one outfield starter's condition at kick-off, and Stamina
  sharpness    Study 31, runs/study31-partA, 12,000: condition, sharpness and attributes of every starter
  jadedness    Study 34 Part 2, runs/study34-others-jadedness, 12,000: jadedness with sharpness, and the other ratings
  loss         Study 36, runs/study36-condition, 3,000 (every third, so all three tactics): condition lost in a match
  injuries     Study 39, runs/study39-injuries, 20,000: injuries by condition, sharpness, jadedness, Injury Proneness
  values       Study 40, runs/study40-tactic-values, 20,000: attribute values by slot
  roles        Study 42, runs/study42-role-fit, 16,000: the role share

Results stay under the git-ignored runs/.
"""
import argparse, json, math, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIES = {   # name: (earlier folder, configurations, step, script, report command)
    'condition': ('study43-stamina-condition', 12000, 1, 'study43_stamina_condition.py', 'report'),
    'sharpness': ('study31-partA', 12000, 1, 'study31_player_condition.py', 'report'),
    'jadedness': ('study34-others-jadedness', 12000, 1, 'study31_player_condition.py', 'report'),
    'loss': ('study36-condition', 3000, 3, 'study36_condition_loss.py', 'report'),
    'injuries': ('study39-injuries', 20000, 1, 'study39_injuries.py', 'report'),
    'values': ('study40-tactic-values', 20000, 1, 'study40_saved_tactic_values.py', 'report'),
    'roles': ('study42-role-fit', 16000, 1, 'study42_role_fit.py', 'report'),
}
SKIP = {'results.jsonl', 'jobs.json', 'jobs_all.json', 'analysis.json', 'analysis_jaded.json', 'report.md', 'run.log', 'run_main.log', 'pilot.log', 'host_build.log'}


def setup(a):
    for name, (src, n, step, _, _) in STUDIES.items():
        old = ROOT / 'runs' / src; jobs = json.loads((old / 'jobs.json').read_text())
        control = [j for j in jobs if not j[1].startswith('P|')]; main = [j for j in jobs if j[1].startswith('P|')][::step][:n]; keep = control + main
        want = {(j[1], s) for j in keep for s in range(j[6] if len(j) > 6 else 1, (j[6] if len(j) > 6 else 1) + j[5])}
        for folder, results in ((ROOT / 'runs' / f's49-{name}', False), (ROOT / 'runs' / f's49-{name}-before', True)):
            if (folder / 'jobs.json').exists(): print(f'{folder.name}: already set up'); continue
            folder.mkdir(parents=True, exist_ok=True)
            for f in old.iterdir():
                if f.is_file() and f.name not in SKIP: shutil.copy2(f, folder / f.name)
            (folder / 'jobs.json').write_text(json.dumps(keep)); (folder / 'jobs_all.json').write_text(json.dumps(keep))
            if results:
                with open(folder / 'results.jsonl', 'w') as out:
                    k = 0
                    for line in open(old / 'results.jsonl'):
                        r = json.loads(line)
                        if (r['cond'], r['seed']) in want: out.write(line); k += 1
                print(f'{folder.name}: {k} earlier results of {len(want)} replays')
            else: print(f'{folder.name}: {len(keep)} jobs, {len(want)} replays')


def run(a):
    sys.path.insert(0, str(ROOT / 'port/validation')); import overnight
    overnight.run((ROOT / 'runs' / f's49-{a.name}').resolve(), a.workers)


def report(a):
    _, _, _, script, cmd = STUDIES[a.name]
    for folder in (f's49-{a.name}-before', f's49-{a.name}'):
        r = subprocess.run([sys.executable, '-W', 'ignore', str(ROOT / 'port/validation' / script), cmd, str(ROOT / 'runs' / folder)], capture_output=True, text=True)
        (ROOT / 'runs' / folder / 'report.out').write_text(r.stdout + r.stderr); print(f'{folder}: exit {r.returncode}, {len(r.stdout)} characters; runs/{folder}/report.out')


def _an(folder): return json.loads((ROOT / 'runs' / folder / 'analysis.json').read_text())


def _rows(names, b0, s0, b1, s1, keep, scale=1.0, fmt='{:+.4f}'):
    """Markdown rows: term, earlier engine, installed engine, difference with its SE and t (the two runs taken as independent)."""
    L = ['| Term | Earlier engine (SE) | Installed engine (SE) | Difference (SE) | t |', '|---|---|---|---|---|']
    for i, n in enumerate(names):
        if not keep(n): continue
        d = b1[i] - b0[i]; sd = math.hypot(s0[i], s1[i])
        L.append(f"| {n} | {fmt.format(scale * b0[i])} ({fmt.format(scale * s0[i]).lstrip('+')}) | {fmt.format(scale * b1[i])} ({fmt.format(scale * s1[i]).lstrip('+')}) | {fmt.format(scale * d)} ({fmt.format(scale * sd).lstrip('+')}) | {d / sd if sd else 0:+.1f} |")
    return L


def compare(a):
    """Each study's fitted terms on the earlier engine and on the installed one, side by side, with the difference and its SE."""
    name = a.name; A, B = _an(f's49-{name}-before'), _an(f's49-{name}'); L = [f'# Study 49, {name}: the same configurations on the earlier engine and on the installed one', '']
    if name in ('sharpness', 'jadedness'):
        fa, fb = A['pooled']['xPts'], B['pooled']['xPts']; assert fa['names'] == fb['names']
        meta = json.loads((ROOT / 'runs' / f's49-{name}' / 'meta.json').read_text()); cnt = {}
        for m in meta['matches']:
            for _, g in m['xi']: cnt[g] = cnt.get(g, 0) + 1
        def point(f):   # one point on every attribute of one outfield starter: the groups weighted by their starters
            w = {g: c for g, c in cnt.items() if g != 'GK'}; tot = sum(w.values()); ix = {n: i for i, n in enumerate(f['names'])}
            return sum(w[g] * f['b'][ix[f'attr|{g}']] for g in w) / tot, math.sqrt(sum((w[g] * f['se'][ix[f'attr|{g}']]) ** 2 for g in w)) / tot
        (pa, sa), (pb, sb) = point(fa), point(fb)
        L += [f"One point on every attribute of one outfield starter: {pa:.4f} xPts a game (SE {sa:.4f}) on the earlier engine, {pb:.4f} ({sb:.4f}) on the installed one; ratio {pb / pa:.3f} (SE {pb / pa * math.hypot(sa / pa, sb / pb):.3f}).", '',
              '## Expected points a game, one starter', ''] + _rows(fa['names'], fa['b'], fa['se'], fb['b'], fb['se'], lambda n: (n.endswith('|OUT') and '×' not in n) or n.startswith('attr|'))
        L += ['', '## In attribute points of each engine (cost ÷ that engine\'s attribute point)', '', '| Term | Earlier engine | Installed engine | Difference (SE) |', '|---|---|---|---|']
        for i, n in enumerate(fa['names']):
            if not n.endswith('|OUT') or '×' in n: continue
            ea, eb = -fa['b'][i] / pa, -fb['b'][i] / pb; sd = math.hypot(fa['se'][i] / pa, fb['se'][i] / pb, ea * sa / pa, eb * sb / pb)
            L.append(f'| {n} | {ea:.2f} | {eb:.2f} | {eb - ea:+.2f} ({sd:.2f}) |')
    elif name == 'condition':
        for key, title in (('xPts', 'Expected points a game, one starter (n: condition at kick-off, stam: one Stamina level, i: Stamina × condition)'), ('linear', 'The straight-line Stamina × condition fit')):
            L += [f'## {title}', ''] + _rows(A[key]['names'], A[key]['b'], A[key]['se'], B[key]['b'], B[key]['se'], lambda n: True) + ['']
    elif name == 'loss':
        sa, sb = [math.sqrt(A['cov'][i][i]) for i in range(len(A['b']))], [math.sqrt(B['cov'][i][i]) for i in range(len(B['b']))]
        L += [f"Average outfield starter at 100%, whole match: {A['avg_loss']:.2f} points (sd {A['sd']:.2f}) on the earlier engine, {B['avg_loss']:.2f} (sd {B['sd']:.2f}) on the installed one.", '',
              '## Points of condition lost', ''] + _rows(A['names'], A['b'], sa, B['b'], sb, lambda n: not n.startswith('match'), fmt='{:+.2f}')
    elif name == 'roles':
        for fit in ('no_roles', 'roles', 'split'):
            fa, fb = A['fits'][fit], B['fits'][fit]; (x0, e0), (x1, e1) = A[f'share|{fit}'], B[f'share|{fit}']
            L += [f'## Fit "{fit}": role share {x0:.3f} (SE {e0:.3f}) on the earlier engine, {x1:.3f} ({e1:.3f}) on the installed one; difference {x1 - x0:+.3f} (SE {math.hypot(e0, e1):.3f})', '']
            L += _rows(fa['names'], fa['b'], fa['se'], fb['b'], fb['se'], lambda n: n in ('pos', 'role', 'rule'), fmt='{:+.5f}') + ['']
    elif name == 'values':
        import numpy as np
        cols = A['cols']; assert cols == B['cols']; S = 38
        for m in ('xPts', 'GF'):
            for label, sel in (('outfield', [i for i, (g, f) in enumerate(cols) if g != 'GK']), ('goalkeeper', [i for i, (g, f) in enumerate(cols) if g == 'GK'])):
                x, sx, y, sy = (np.array(d['measures'][m][k])[sel] for d in (A, B) for k in ('b', 'se')); z = (y - x) / np.sqrt(sx ** 2 + sy ** 2)
                tv = [max(np.var(v) - np.mean(s_ ** 2), 0) / np.var(v) for v, s_ in ((x, sx), (y, sy))]
                L.append(f"- **{m}, {label}** ({len(sel)} values by slot group): correlation {np.corrcoef(x, y)[0, 1]:.2f} (expected with no change, from the SEs: {math.sqrt(tv[0] * tv[1]):.2f}); chi-squared of the differences {np.sum(z ** 2):.1f} on {len(sel)}; "
                         f"differences of 2 SE or more: {int((abs(z) >= 2).sum())} (expected by chance {0.0455 * len(sel):.1f}), of 3 SE or more: {int((abs(z) >= 3).sum())} ({0.0027 * len(sel):.1f}); sum of the values a season {S * x.sum():+.2f} and {S * y.sum():+.2f} (SE of the difference {S * math.sqrt((sx ** 2 + sy ** 2).sum()):.2f})")
                if m == 'xPts' and label == 'outfield':
                    L += ['', '| Slot group, attribute | Earlier engine, a season | Installed engine | Difference (SE) | t |', '|---|---|---|---|---|']
                    for i in np.argsort(-abs(z)):
                        if abs(z[i]) < 2: break
                        g, f = cols[sel[i]]; f = f if isinstance(f, str) else str(f)
                        L.append(f"| {g}, {f} | {S * x[i]:+.3f} | {S * y[i]:+.3f} | {S * (y[i] - x[i]):+.3f} ({S * math.hypot(sx[i], sy[i]):.3f}) | {z[i]:+.1f} |")
                    L.append('')
        na = list(A['team']); x, sx, y, sy = (np.array([d['team'][k][j] for k in na]) for d in (A, B) for j in (0, 1)); z = (y - x) / np.sqrt(sx ** 2 + sy ** 2)
        L += ['', f"- **Team values** ({len(na)} attributes, xPts): correlation {np.corrcoef(x, y)[0, 1]:.2f}; chi-squared {np.sum(z ** 2):.1f} on {len(na)}; 2 SE or more: {int((abs(z) >= 2).sum())}; sum a season {S * x.sum():+.3f} and {S * y.sum():+.3f} (SE of the difference {S * math.sqrt((sx ** 2 + sy ** 2).sum()):.3f})"]
    elif name == 'injuries':
        sys.path.insert(0, str(ROOT / 'port/validation')); import study39_injuries as S39
        rows = [S39.player_rows(ROOT / 'runs' / f)[1] for f in (f's49-{name}-before', f's49-{name}')]
        def count(rr, f): rr = [r for r in rr if f(r)]; return sum(r['injured'] for r in rr), len(rr)
        def line(label, f, base=None):
            (k0, n0), (k1, n1) = count(rows[0], f), count(rows[1], f); r = (k1 / n1) / (k0 / n0); out = f'| {label} | {1000 * k0 / n0:.1f} ({1000 * math.sqrt(k0) / n0:.1f}) | {1000 * k1 / n1:.1f} ({1000 * math.sqrt(k1) / n1:.1f}) | {r:.2f} ({r * math.sqrt(1 / k0 + 1 / k1):.2f}) |'
            if base:
                for (k, n), (kb, nb) in (((k0, n0), base[0]), ((k1, n1), base[1])): q = (k / n) / (kb / nb); out += f' {q:.2f} ({q * math.sqrt(1 / k + 1 / kb):.2f}) |'
            return out
        top = lambda r: r['cond'] >= 95; base = (count(rows[0], top), count(rows[1], top))
        L += ['## Injured starters in 1,000 a match, by condition at kick-off', '', '| Condition | Earlier engine (SE) | Installed engine (SE) | Installed ÷ earlier (SE) | Ratio to 95-100%, earlier (SE) | Installed (SE) |', '|---|---|---|---|---|---|']
        for lo, hi in ((95, 100), (90, 94), (85, 89), (80, 84), (75, 79), (70, 74), (65, 69), (60, 64), (55, 59), (50, 54)): L.append(line(f'{lo}-{hi}', lambda r, lo=lo, hi=hi: lo <= r['cond'] <= hi, base))
        L += ['', '## All starters, the app\'s range, and by group', '', '| Starters | Earlier engine (SE) | Installed engine (SE) | Installed ÷ earlier (SE) |', '|---|---|---|---|', line('all', lambda r: True), line('75-100% condition', lambda r: r['cond'] >= 75)]
        for g in sorted({r['group'] for r in rows[0]}): L.append(line(g, lambda r, g=g: r['group'] == g))
        for lab, f in (('Injury Proneness 1-5', lambda r: r['ip'] <= 5), ('6-10', lambda r: 6 <= r['ip'] <= 10), ('11-15', lambda r: 11 <= r['ip'] <= 15), ('16-20', lambda r: r['ip'] >= 16)): L.append(line(lab, f))
        import numpy as np
        L += ['', '## The app\'s range, 75-100% condition: ratio for one step (Poisson per minute on the pitch, a constant per saved match and group)', '', '| Step | Earlier engine (SE) | Installed engine (SE) |', '|---|---|---|']
        fits = []
        for rr in rows:
            rr = [r for r in rr if r['cond'] >= 75]; ks = sorted({r['k'] for r in rr}); gs = sorted({r['group'] for r in rr})
            X = np.array([[1, (100 - r['cond']) / 10, (100 - r['sharp']) / 10, r['jade'] / 100, r['ip']] + [float(r['k'] == k) for k in ks[1:]] + [float(r['group'] == g) for g in gs[1:]] for r in rr])
            fits.append(S39.poisson(X, np.array([r['injured'] for r in rr], float), np.array([r['minutes'] for r in rr]), None))
        for i, lab in ((1, '10 points less condition'), (2, '10 points less sharpness'), (3, '100 more jadedness'), (4, 'one point more Injury Proneness')):
            L.append(f'| {lab} | ' + ' | '.join(f"{math.exp(f['b'][i]):.3f} ({math.exp(f['b'][i]) * f['se'][i]:.3f})" for f in fits) + ' |')
        fa, fb = A['fit'], B['fit']; L += ['', '## The Poisson fit over every condition (log rate per step)', ''] + _rows(fa['names'], fa['b'], fa['se'], fb['b'], fb['se'], lambda n: n in ('cond_minus10', 'sharp_minus10', 'jade_per100', 'ip', 'age', 'natfit') or n.startswith('g:'))
    out = ROOT / 'runs' / f's49-{name}' / 'compare.md'; out.write_text('\n'.join(L) + '\n'); print('\n'.join(L))


def curves(a):
    """The condition and sharpness curves over the three reruns that carry them, in attribute points of each engine:
    the sharpness and jadedness reruns measure the attribute point themselves; the condition rerun (Study 43's design
    moves only Stamina) uses Study 43's 0.0338 on the earlier engine and 0.0338 × the other two reruns' ratio on the
    installed one."""
    runs = {}
    for name in ('sharpness', 'jadedness'):
        A, B = _an(f's49-{name}-before')['pooled']['xPts'], _an(f's49-{name}')['pooled']['xPts']; meta = json.loads((ROOT / 'runs' / f's49-{name}' / 'meta.json').read_text()); cnt = {}
        for m in meta['matches']:
            for _, g in m['xi']:
                if g != 'GK': cnt[g] = cnt.get(g, 0) + 1
        tot = sum(cnt.values()); pt = []
        for f in (A, B):
            ix = {n: i for i, n in enumerate(f['names'])}; pt.append((sum(c * f['b'][ix[f'attr|{g}']] for g, c in cnt.items()) / tot, math.sqrt(sum((c * f['se'][ix[f'attr|{g}']]) ** 2 for g, c in cnt.items())) / tot))
        runs[name] = (A, B, pt)
    w = [1 / ((pt[1][0] / pt[0][0]) * math.hypot(pt[0][1] / pt[0][0], pt[1][1] / pt[1][0])) ** 2 for _, _, pt in runs.values()]
    ratio = sum(wi * pt[1][0] / pt[0][0] for wi, (_, _, pt) in zip(w, runs.values())) / sum(w); rse = 1 / math.sqrt(sum(w))
    print(f'Attribute point, installed ÷ earlier engine: ' + ', '.join(f'{n} {pt[1][0] / pt[0][0]:.3f}' for n, (_, _, pt) in runs.items()) + f'; together {ratio:.3f} (SE {rse:.3f})')
    C0, C1 = _an('s49-condition-before')['xPts'], _an('s49-condition')['xPts']
    print('\n| Level | Earlier engine | Installed engine | Difference (SE) | t | By rerun: earlier → installed |\n|---|---|---|---|---|---|')
    for kind, levels in (('cond', (90, 85, 80, 70, 60)), ('sharp', (90, 75, 60, 50, 35)), ('jade', (400, 500, 600, 700, 850, 1000)), ('pos', (18, 15, 13, 10, 8, 5))):
        for lv in levels:
            est = []   # (earlier, installed, se of difference, label)
            for name, (A, B, pt) in runs.items():
                if f'{kind}{lv}|OUT' not in A['names']: continue
                i = A['names'].index(f'{kind}{lv}|OUT'); ea, eb = -A['b'][i] / pt[0][0], -B['b'][i] / pt[1][0]
                est.append((ea, eb, math.hypot(A['se'][i] / pt[0][0], B['se'][i] / pt[1][0], ea * pt[0][1] / pt[0][0], eb * pt[1][1] / pt[1][0]), name))
            if kind == 'cond' and f'n{lv}' in C0['names']:
                i = C0['names'].index(f'n{lv}'); ea, eb = -C0['b'][i] / 0.0338, -C1['b'][i] / (0.0338 * ratio); est.append((ea, eb, math.hypot(C0['se'][i] / 0.0338, C1['se'][i] / (0.0338 * ratio), eb * rse / ratio), 'condition'))
            ws = [1 / e[2] ** 2 for e in est]; W = sum(ws); ea = sum(x * e[0] for x, e in zip(ws, est)) / W; eb = sum(x * e[1] for x, e in zip(ws, est)) / W; sd = 1 / math.sqrt(W)
            print(f"| {kind} {lv} | {ea:.2f} | {eb:.2f} | {eb - ea:+.2f} ({sd:.2f}) | {(eb - ea) / sd:+.1f} | " + '; '.join(f'{e[3]} {e[0]:.2f} → {e[1]:.2f}' for e in est) + ' |')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('setup')
    for name in ('run', 'report', 'compare'):
        q = sub.add_parser(name); q.add_argument('name', choices=sorted(STUDIES)); q.add_argument('--workers', type=int, default=10)
    sub.add_parser('curves')
    a = p.parse_args(); {'setup': setup, 'run': run, 'report': report, 'compare': compare, 'curves': curves}[a.cmd](a)


if __name__ == '__main__': main()
