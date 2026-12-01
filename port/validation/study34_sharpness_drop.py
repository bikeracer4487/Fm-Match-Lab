"""Study 34 Part 1: how much match sharpness the engine takes off a jaded player at kick-off, at every saved sharpness.

The lineup app's design (its 2026-12-01-fm27-jadedness-and-sharpness-together-lab-study-design.md, section 4). Every
player of both sides of a few saved matches gets a written sharpness (100, 90, 75, 60, 50 or 35%) and jadedness (0,
300, 400, 500, 600, 700, 850 or 1,000), condition 100% or 70%, so that every pair is written for at least five players.
The host (with the `sharpness_at_kickoff` log, port/mac_host/fm27_mac_scenario.h) logs each jaded player's sharpness
after the engine's preparation and is stopped there: no match is played. Jadedness 0 is not logged; the host's
readback passing shows its sharpness was not changed.

  .venv/bin/python port/validation/study34_sharpness_drop.py read runs/study34-part1 --matches 3 4 8 13 [--host PATH]
  .venv/bin/python port/validation/study34_sharpness_drop.py report runs/study34-part1     # table, fit, what moves it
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


def read(a):
    import study, desktop_platform
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True); (out / 'bins').mkdir(exist_ok=True); (out / 'logs').mkdir(exist_ok=True)
    meta = json.loads((STUDY34 / 'meta.json').read_text()); A = study.app(); ids = study.attribute_ids()
    nf, st = ids['naturalfitness'][0], ids['stamina'][0]
    bases = [(k, A.validate_scenario(A.SAVED_MATCHES.open(meta['matches'][k]['path']).default)) for k in a.matches]
    sizes = [sum(len(t['players']) for t in b['teams']) for _ in range(a.runs) for _, b in bases]
    plan = assign(sizes); host = Path(a.host).resolve() if a.host else ROOT / 'private/engine_dev/fm27_native/fm27_mac_host'
    env = dict(os.environ, FM27_ENGINE_ROOT=str(host.parent.parent), FM27_GAME_ROOT=os.environ.get('FM27_GAME_ROOT') or str(desktop_platform.find_game_root()))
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
            proc = subprocess.Popen([str(host), '--fixture', meta['matches'][k]['path'], '--seed', '1', '--scenario-file', str(f), '--output', str(log)],
                                    env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            t0 = time.time(); status = None
            while time.time() - t0 < 300:
                txt = log.read_text() if log.exists() else ''
                if 'native_scenario_readback_verified' in txt: status = 'ok'; break
                if 'host_exit' in txt or proc.poll() is not None: status = 'exit'; break
                time.sleep(0.5)
            proc.kill(); proc.wait(); txt = log.read_text() if log.exists() else ''
            got = {(e['side'], e['player']): e for e in map(json.loads, txt.splitlines()) if e.get('event') == 'sharpness_at_kickoff'}
            print(f'match {k} run {r}: {status}, {len(got)} jaded players read', flush=True)
            if status != 'ok': print('  ', [l[:160] for l in txt.splitlines() if 'mismatch' in l or 'host_exit' in l]); continue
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
    a = p.parse_args(); {'read': read, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
