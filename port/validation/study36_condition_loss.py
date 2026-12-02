"""Study 36: how much condition a player loses in a match, by position, Stamina, minutes and the condition he started at.

The lineup app's design (its 2026-12-01-fm27-condition-at-full-time-lab-study-design.md). The host reports each player's
condition as the match plays it (player record P_(0x1bc8), u16 0-10000): at kick-off (native_condition_kickoff), when
he leaves the pitch (native_on_pitch_change, "condition") and at full time (native_condition_full_time).

Part 0, the check against the game: replay one saved match on its own seed and print every player's condition.
  .venv/bin/python port/validation/study36_condition_loss.py check NEWEST|PATH.pkm [--host PATH]

Part A: Study 31's random design on the two clubs' own squads (Study 34's saved matches), each on the saved tactic,
Gegenpress (high-pressing) and Catenaccio (low tempo, wing backs). Per starter, independently: condition at kick-off
100% (half) or 90, 80, 70% (a sixth each); Stamina, Work Rate and Natural Fitness as saved (half) or -5 / +5 (a
quarter each), held within 1-20. Sharpness, jadedness and the substitutes as saved; the assistant manages.
  P=port/validation/study36_condition_loss.py
  .venv/bin/python $P build runs/study36-condition [--configs 3000]   # per tactic
  .venv/bin/python $P pilot runs/study36-condition --workers 6        # readings for everyone, none rises, GK least
  .venv/bin/python $P run runs/study36-condition --workers 6
  .venv/bin/python $P report runs/study36-condition
"""
import argparse, copy, glob, json, math, os, random, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))


STAMINA, WORKRATE, NATFIT = 52, 44, 65          # attribute ids (5 per level)
COND = (90, 80, 70)
SHIFT = (-5, 5)
TACTICS = ('saved', 'Gegenpress', 'Catenaccio')
STUDY34 = ROOT / 'runs/study34-others-jadedness'
POST_MATCH = 6   # the game's stored condition after the match = full time + 6 points, at most the kick-off value (Part 0)


def draw(rng, n=11):
    """Per starter: condition at kick-off and the shift of Stamina, Work Rate and Natural Fitness (in levels)."""
    shift = lambda: 0 if rng.random() < 0.5 else rng.choice(SHIFT)
    return {'cond': [100 if rng.random() < 0.5 else rng.choice(COND) for _ in range(n)], 'stamina': [shift() for _ in range(n)],
            'workrate': [shift() for _ in range(n)], 'natfit': [shift() for _ in range(n)]}


def apply(base, side, xi, d):
    """A copy with each starter at his drawn condition and attribute shifts (held within 1-20); sharpness, jadedness
    and the substitutes as saved; the assistant manages. Returns (scenario, the written levels per starter)."""
    s = copy.deepcopy(base); t = s['teams'][side]; t['in_match'] = 'assistant'; levels = {'stamina': [], 'workrate': [], 'natfit': []}
    for j, (i, _) in enumerate(xi):
        p = t['players'][i]; p['native_profile']['condition'] = d['cond'][j] * 100
        for key, aid in (('stamina', STAMINA), ('workrate', WORKRATE), ('natfit', NATFIT)):
            v = min(20, max(1, round(p['attributes'][aid] / 5) + d[key][j])); p['attributes'][aid] = v * 5; levels[key].append(v)
    return s, levels


def readings(row, side, xi):
    """Each player of side who took the field: {'roster', 'place', 'role' (whole/off/sub), 'ko', 'end', 'loss' (points
    of condition), 'minutes'}. Players without a kick-off and an end reading are left out."""
    c = row.get('condition') or {}; ko = {j: v / 100 for sd, j, v in c.get('ko', []) if sd == side}
    off = {j: (m, v / 100) for sd, j, m, v in c.get('off', []) if sd == side}; ft = {j: v / 100 for sd, j, v, on in c.get('ft', []) if sd == side}
    out = []
    for place, (i, _) in enumerate(xi):
        if i not in ko or (i not in off and i not in ft): continue
        m, end = off[i] if i in off else (row['end'], ft[i])
        out.append({'roster': i, 'place': place, 'role': 'off' if i in off else 'whole', 'ko': ko[i], 'end': end, 'loss': round(ko[i] - end, 2), 'minutes': m})
    for sd, minute, o, i, slot in row.get('subs', []):
        if sd != side or i not in ko: continue
        m, end = (off[i][0] - minute, off[i][1]) if i in off else (row['end'] - minute, ft.get(i))
        if end is None: continue
        out.append({'roster': i, 'place': slot, 'role': 'sub', 'ko': ko[i], 'end': end, 'loss': round(ko[i] - end, 2), 'minutes': round(m, 1)})
    return out


def condition_events(lines):
    """From a host log's lines: per (side, roster index) {'kickoff', 'off': [(minute, condition)], 'on': [minute],
    'full_time', 'on_pitch'} in condition points (0-100), and the full-time clock in minutes."""
    out, ft = {}, None
    for e in map(json.loads, lines):
        ev = e.get('event')
        if ev == 'native_condition_kickoff':
            for j, c in e['players']: out.setdefault((e['side'], j), {'off': [], 'on': []})['kickoff'] = c / 100
        elif ev == 'native_on_pitch_change' and 'condition' in e:
            d = out.setdefault((e['side'], e['roster_index']), {'off': [], 'on': []})
            (d['on'].append(round(e['clock'] / 240, 1)) if e['on'] else d['off'].append((round(e['clock'] / 240, 1), e['condition'] / 100)))
        elif ev == 'native_condition_full_time':
            ft = round(e['clock'] / 240, 1)
            for j, c, on, *_ in e['players']:
                d = out.setdefault((e['side'], j), {'off': [], 'on': []}); d['full_time'] = c / 100; d['on_pitch'] = bool(on)
    return out, ft


def check(a):
    import study
    path = Path(a.match) if a.match != 'NEWEST' else Path(max(glob.glob(str(Path.home() / 'Library/Application Support/Sports Interactive/Football Manager 27/games/*/*.pkm')) + glob.glob(str(ROOT / 'private/saved_matches/*/*.pkm')), key=os.path.getmtime))
    A = study.app(); base = A.validate_scenario(A.SAVED_MATCHES.open(str(path)).default)
    host = Path(a.host).resolve() if a.host else ROOT / 'private/engine_dev/fm27_native/fm27_mac_host'
    import study34_sharpness_drop as SD
    log = ROOT / 'runs/condition-part0' / f'check_{path.stem}.jsonl'; log.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(host), '--fixture', str(path), '--output', str(log)], env=SD.host_env(host), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    lines = log.read_text().splitlines(); ev, ft = condition_events(lines)
    score = next((json.loads(l)['score'] for l in lines if '"natural_match_finished"' in l), None)
    print(f'{path.name}: replayed on its own seed, score {score}, full time at {ft} minutes (the saved score is in the file name or the game)')
    for side, t in enumerate(base['teams']):
        print(f"\n{t.get('name') or ('Home', 'Away')[side]}")
        for j, p in enumerate(t['players']):
            d = ev.get((side, j))
            if not d or ('full_time' not in d) or (j >= 11 and not d['on'] and not d['off']): continue
            how = 'whole match' if j < 11 and not d['off'] else (f"off at {d['off'][-1][0]}'" if d['off'] and not d['on_pitch'] else f"on at {d['on'][0]}'" if d['on'] else '')
            if j < 11 and d['off'] and d['on_pitch']: how = 'whole match (treated)'
            print(f"  {p.get('name', j):28s} kick-off {d.get('kickoff', 0):5.0f}%  full time {d['full_time']:5.0f}%  ({d['full_time']:.2f})  {how}")

# ---- Part A: build / pilot / run ----
def build(a):
    import shutil, study, neutral_study as ns, study31_player_condition as S31
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True); A = study.app()
    cache = next((ROOT / 'runs').glob('*/presets.jsonl'), None)
    if cache and not (out / 'presets.jsonl').exists(): shutil.copy(cache, out / 'presets.jsonl')   # the installed presets, exported once
    src = json.loads((STUDY34 / 'meta.json').read_text())['matches']; settings, bases = [], []
    for k, m in enumerate(src):
        b0 = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default)
        for tac in TACTICS:
            b = b0 if tac == 'saved' else A.validate_scenario(study.apply_tactic(copy.deepcopy(b0), m['side'], (tac, 'preset', tac), out))
            t = b['teams'][m['side']]; st = ns.starters(t)
            ids = lambda key: {i: round(p['attributes'][key] / 5) for i, p in enumerate(t['players'])}
            settings.append({'k': k, 'tactic': tac, 'path': m['path'], 'side': m['side'], 'competition': m.get('competition'),
                             'xi': [(i, S31.GROUP_OF[ns.position_group(ip)]) for i, ip, _ in st],
                             'positions': [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st],
                             'saved': {'stamina': ids(STAMINA), 'workrate': ids(WORKRATE), 'natfit': ids(NATFIT)}})
            bases.append(b)
    rng = random.Random(a.seed); n = a.configs * len(TACTICS); jobs, configs = [], []
    for c in range(n):
        si = c % len(settings); st_ = settings[si]; d = draw(rng)
        s, levels = apply(bases[si], st_['side'], st_['xi'], d); f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
        configs.append({'c': c, 's': si, 'seed': c // len(settings) + 1, **d, **levels})
        jobs.append(['P', f'P|{c}|{si}', st_['path'], str(f), {}, 1, c // len(settings) + 1])
        if c and c % 2000 == 0: print(f'built {c} of {n}', flush=True)
    (out / 'meta.json').write_text(json.dumps({'title': 'Study 36: condition lost in a match', 'settings': settings, 'configs': n, 'pilot': a.pilot}))
    (out / 'design.json').write_text(json.dumps({'configs': configs})); (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f'{len(settings)} settings ({len(src)} matches × {len(TACTICS)} tactics), {n} configurations')


def player_rows(out):
    """Every reading of the tested side, with its configuration: one dict per player who took the field."""
    import study31_player_condition as S31
    out = Path(out); meta = json.loads((out / 'meta.json').read_text()); design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}
    rows, played = [], 0
    for r in S31.rows_of(out):
        if not r['cond'].startswith('P|'): continue
        c, si = map(int, r['cond'].split('|')[1:]); st = meta['settings'][si]; d = design[c]; played += 1
        xi = [tuple(x) for x in st['xi']]; place_of = {i: j for j, (i, _) in enumerate(xi)}
        for x in readings(r, st['side'], xi):
            j = x['place']; i = x['roster']; starter = x['role'] != 'sub'
            ip, op = st['positions'][j] if 0 <= j < len(st['positions']) else (None, None)
            lv = (lambda key: d[key][place_of[i]]) if starter else (lambda key: st['saved'][key][str(i)] if str(i) in st['saved'][key] else st['saved'][key][i])
            rows.append({**x, 'c': c, 'k': st['k'], 'tactic': st['tactic'], 'ip': ip, 'op': op, 'group': xi[j][1] if 0 <= j < len(xi) else None,
                         'cond0': d['cond'][place_of[i]] if starter else None, 'stamina': lv('stamina'), 'workrate': lv('workrate'), 'natfit': lv('natfit')})
    return rows, played


def pilot(a):
    import overnight, study31_player_condition as S31
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text())
    (out / 'jobs.json').write_text(json.dumps(jobs[:meta['pilot']]))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = [r for r in S31.rows_of(out) if r['cond'].startswith('P|')]; design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}
    missing = rises = 0; total = 0
    for r in rows:
        c, si = map(int, r['cond'].split('|')[1:]); st = meta['settings'][si]; xi = [tuple(x) for x in st['xi']]
        got = readings(r, st['side'], xi); ons = [x for x in r.get('subs', []) if x[0] == st['side']]
        missing += (11 + len(ons)) - len(got); total += 11 + len(ons); rises += sum(1 for x in got if x['end'] > x['ko'] + 1e-9)
    pr, _ = player_rows(out); whole = [x for x in pr if x['role'] == 'whole']
    by = {}
    for x in whole: by.setdefault(x['group'], []).append(x['loss'])
    means = {g: sum(v) / len(v) for g, v in by.items()}
    print(f"Results for {len(rows) / meta['pilot']:.1%} of the {meta['pilot']} pilot configurations (need 98%)")
    print(f'Readings missing: {missing} of {total} players who took the field (need 0)')
    print(f'Readings that rise during play: {rises} (need 0)')
    print('Mean loss over a whole match, points of condition: ' + ', '.join(f'{g} {v:.1f} (n {len(by[g])})' for g, v in sorted(means.items(), key=lambda x: x[1])))
    big = sum(1 for x in whole if x['loss'] > 50); print(f'Whole-match losses above 50 points (a reading caught in a dip): {big} of {len(whole)}')
    gk_least = 'GK' in means and all(means['GK'] < v for g, v in means.items() if g != 'GK')
    ok = len(rows) >= 0.98 * meta['pilot'] and missing == 0 and rises == 0 and gk_least
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- Part A: report ----
CODE = {0: 'GK', 2: 'DL', 3: 'DC', 4: 'DR', 5: 'DM', 6: 'ML', 7: 'MC', 8: 'MR', 9: 'AML', 10: 'AMC', 11: 'AMR', 12: 'ST', 13: 'WBL', 14: 'WBR'}


def ols(X, y, names):
    import numpy as np
    keep = [i for i in range(X.shape[1]) if X[:, i].any()]; X = X[:, keep]; names = [names[i] for i in keep]
    XtX = X.T @ X; b = np.linalg.solve(XtX, X.T @ y); e = y - X @ b; s2 = e @ e / (len(y) - X.shape[1]); cov = np.linalg.inv(XtX) * s2
    return {'names': names, 'b': b, 'cov': cov, 'sd': float(np.sqrt(s2)), 'n': len(y)}


def lin(f, w):
    import numpy as np
    idx = [f['names'].index(n) for n in w if n in f['names']]; v = np.array([w[f['names'][i]] for i in idx])
    return float(v @ f['b'][idx]), float(np.sqrt(v @ f['cov'][np.ix_(idx, idx)] @ v))


def slot_type(r): return CODE[r['ip']] if r['op'] in (None, r['ip']) else f"{CODE[r['ip']]}/{CODE[r['op']]}"


def fit_whole(rows, quad=False):
    """Loss over a whole match for starters: a term per slot type, the position in possession and out ('MC/DM' where
    they differ; no intercept), Stamina / Work Rate / Natural Fitness (levels − 10), kick-off condition 90/80/70,
    tactic, minutes − 95, a constant per saved match beyond the first."""
    import numpy as np
    ks = sorted({r['k'] for r in rows}); types = sorted({slot_type(r) for r in rows})
    names = ([f'pos:{t}' for t in types] + ['stamina', 'workrate', 'natfit']
             + (['stamina²'] if quad else []) + [f'ko{v}' for v in COND] + ['Gegenpress', 'Catenaccio', 'minutes'] + [f'match{k}' for k in ks[1:]])
    col = {n: i for i, n in enumerate(names)}; X = np.zeros((len(rows), len(names))); y = np.array([r['loss'] for r in rows])
    for n, r in enumerate(rows):
        X[n, col[f"pos:{slot_type(r)}"]] = 1
        for key in ('stamina', 'workrate', 'natfit'): X[n, col[key]] = r[key] - 10
        if quad: X[n, col['stamina²']] = (r['stamina'] - 10) ** 2
        if r['cond0'] != 100: X[n, col[f"ko{r['cond0']}"]] = 1
        if r['tactic'] != 'saved': X[n, col[r['tactic']]] = 1
        X[n, col['minutes']] = r['minutes'] - 95
        if r['k'] != ks[0]: X[n, col[f"match{r['k']}"]] = 1
    return ols(X, y, names)


def report(a):
    import numpy as np
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); rows, played = player_rows(out)
    whole = [r for r in rows if r['role'] == 'whole' and r['ip'] is not None]; f = fit_whole(whole); fq = fit_whole(whole, quad=True)
    outf = [r for r in whole if r['ip'] != 0]; cnt = {}
    for r in outf: cnt[slot_type(r)] = cnt.get(slot_type(r), 0) + 1
    tot = sum(cnt.values()); avg_w = {f'pos:{c}': n / tot for c, n in cnt.items()}
    # the average outfield starter at 100%, saved tactic, average match: mean of his fitted loss
    base = [r for r in outf if r['cond0'] == 100 and r['tactic'] == 'saved']
    avg = float(np.mean([r['loss'] for r in base])); sd = float(np.std([r['loss'] for r in base])); av_pos, av_se = lin(f, avg_w)
    L = [f"# {meta['title']}", '', f"{played} replays; {len(rows)} readings of the tested side ({len(whole)} starters who played the whole "
         f"match). Condition in points (0-100) as the engine plays it; the game stores {POST_MATCH} points more after the match (Part 0). "
         'Regression with a constant per saved match.', '',
         f"**The average outfield starter at 100% on the saved tactic** loses {avg:.1f} points over the whole match (sd {sd:.1f} over players "
         f"and seeds, n {len(base)}), in {np.mean([r['minutes'] for r in base]):.1f} minutes with stoppage time. Stored after the match: "
         f"{avg - POST_MATCH:.1f} points.", '', '## By slot, whole match', '',
         '| Slot (in possession / out) | n | Loss against the average outfield slot, points (SE) | Load (× average) |', '|---|---|---|---|']
    for nm in sorted((x for x in f['names'] if x.startswith('pos:')), key=lambda x: lin(f, {x: 1})[0]):
        w = {k: -v for k, v in avg_w.items()}; w[nm] = w.get(nm, 0) + 1; d, se = lin(f, w); b, _ = lin(f, {nm: 1})
        n = sum(1 for r in whole if f'pos:{slot_type(r)}' == nm); L.append(f'| {nm[4:]} | {n} | {d:+.1f} ({se:.1f}) | {b / av_pos:.2f} |')
    L += ['', '## Attributes, kick-off condition, tactic', '', '| Term | Points of condition (SE) | As a share of the average loss |', '|---|---|---|']
    for nm, label in (('stamina', 'Stamina, per level'), ('workrate', 'Work Rate, per level'), ('natfit', 'Natural Fitness, per level'),
                      ('ko90', 'kick-off 90% (against 100%)'), ('ko80', 'kick-off 80%'), ('ko70', 'kick-off 70%'),
                      ('Gegenpress', 'Gegenpress (against the saved tactic)'), ('Catenaccio', 'Catenaccio'), ('minutes', 'per minute of the match (stoppage time)')):
        v, se = lin(f, {nm: 1}); L.append(f'| {label} | {v:+.2f} ({se:.2f}) | {v / avg:+.3f} |')
    q, qs = lin(fq, {'stamina²': 1}); L += ['', f"Stamina's curve: a squared term {q:+.3f} ({qs:.3f}), t {q / qs:+.1f} (zero: a straight line over the levels read, "
          f"{min(r['stamina'] for r in whole)}-{max(r['stamina'] for r in whole)}). Residual sd {f['sd']:.2f} points."]
    # minutes: starters taken off and substitutes
    L += ['', '## By minutes', '', '| Who | n | Loss per 90 minutes, points | Loss at 0 minutes (intercept) |', '|---|---|---|---|']
    for role, label in (('whole', 'starters, whole match'), ('off', 'starters taken off'), ('sub', 'substitutes')):
        rr = [r for r in rows if r['role'] == role and r['minutes'] > 0 and (r['ip'] or 0) != 0]
        if len(rr) < 30: continue
        mins = np.array([r['minutes'] for r in rr]); y = np.array([r['loss'] for r in rr])
        if mins.std() < 1:   # (almost) the same minutes for all: the loss per 90 from the means, no intercept
            L.append(f"| {label} | {len(rr)} | {y.mean() / mins.mean() * 90:.1f} | – |"); continue
        g = ols(np.column_stack([np.ones(len(rr)), mins]), y, ['a', 'b'])
        L.append(f"| {label} | {len(rr)} | {g['b'][1] * 90:.1f} ({np.sqrt(g['cov'][1, 1]) * 90:.1f}) | {g['b'][0]:+.1f} ({np.sqrt(g['cov'][0, 0]):.1f}) |")
    (out / 'report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))
    (out / 'analysis.json').write_text(json.dumps({'avg_loss': avg, 'sd': sd, 'names': f['names'], 'b': f['b'].tolist(), 'cov': f['cov'].tolist()}))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check'); c.add_argument('match', help='NEWEST or a saved match (.pkm)'); c.add_argument('--host')
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--configs', type=int, default=3000, help='per tactic')
    b.add_argument('--pilot', type=int, default=300); b.add_argument('--seed', type=int, default=36)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'check': check, 'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
