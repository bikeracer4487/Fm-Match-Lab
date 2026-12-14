"""Study 48: the cost of a player out of position, by slot and by phase (random designs on your saved matches).

Study 47 priced a real out-of-position player on average and, at a rating of 1 only, by position group. This study
prices every group at every level, each phase of a slot with two positions, slots Study 47 did not have, and whether
the costs of several such players add up. Every lowered starter is in Study 47's "realistic" state: his slot ratings
at the level, one unrelated other position at 20, every other outfield rating at 1. Nobody is left natural nowhere.

Each replay is one configuration on one seed: a saved match, a state for each of the ten outfield starters, and every
attribute of each starter moved by -2, 0 or +2 in-game points (so one regression gives the costs and the value of an
attribute point on the same replays). Everything else is Study 47's reference: natural starters rated 20 in their
slots, 100% condition and sharpness, the assistant managing.

  --design slots    one tactic's matches; 70% of the configurations: each starter lowered with probability 0.6 to 15,
                    12, 10, 5 or 1 (both phases); 25%: k = 1, 2, 4 or 10 starters at random, all at 10 or all at 1
                    (the fit with k and k squared); 5%: nobody lowered
  --design phases   starters with two positions: natural, or the in-possession rating, the out-of-possession rating or
                    both at 10 or 1 (the other rating 20). Wide midfielders also with both low and natural as the wide
                    attacker on their side (the closest related pair). Starters with one position: natural, 10 or 1
  --design levels   each starter natural, at 10 or at 1 (both phases); for a tactic with few saved matches

--tactic picks the saved matches by their shape: old (two strikers, two wide attackers), current (three strikers who
are attacking midfielders out of possession), early (one striker behind an attacking midfielder, two defensive
midfielders).

  P=port/validation/study48_position_slots.py
  .venv/bin/python $P build runs/s48a --team "Your Club" --tactic old --design slots --configs 72000 [--exclude Friendly]
  .venv/bin/python $P pilot runs/s48a                 # the engine's number at kick-off for each state (Study 47), one match
  .venv/bin/python $P scan runs/s48a [--captain]      # no replays scored: each starter alone out of position; whose
                                                      # team-mates' numbers fall (with --captain: the same with each starter named captain)
  .venv/bin/python $P run runs/s48a [--workers 10]    # resumable
  .venv/bin/python $P report runs/s48a                # prints and writes runs/s48a/report.md

Results stay in the study folder under the git-ignored runs/.
"""
import argparse, copy, json, math, os, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ('scripts', 'src', 'port/validation'): sys.path.insert(0, str(ROOT / p))
import study47_position_check as S47

GENERIC = {2: 'FB', 4: 'FB', 3: 'CB', 5: 'DM', 6: 'WM', 8: 'WM', 7: 'MC', 9: 'AMW', 11: 'AMW', 10: 'AMC', 12: 'ST', 13: 'WB', 14: 'WB'}
THIRD = {'FB': 5, 'CB': 5, 'MC/DM': 4, 'AMW': 4, 'ST': 4, 'DM/CB': 12, 'WM/FB': 12, 'ST/AMC': 3, 'ST/AMW': 3, 'AMC/MC': 4, 'DM': 4, 'DM/MC': 4}   # the unrelated position kept at 20
MERGE = {'ST/AMC': 'ST/AM', 'ST/AMW': 'ST/AM'}
TACTICS = {'old': lambda s: s.count((12, 12)) == 2, 'current': lambda s: (12, 10) in s, 'early': lambda s: (10, 7) in s}
LEVELS = (15, 12, 10, 5, 1)
SHIFTS = (-2, 0, 0, 2)


def group(a, b): return GENERIC[a] if a == b else f'{GENERIC[a]}/{GENERIC[b]}'


def label(st):
    """A starter's state as a cell label: '' natural, both10, ip1, oop10, both1c (natural in the closest related position)."""
    ip, oop, var = st
    if ip == 20 and oop == 20: return ''
    return ('both' + str(ip) if ip == oop else 'ip' + str(ip) if oop == 20 else 'oop' + str(oop)) + var


def find(a):
    import study, neutral_study as ns
    A = study.app(); out = []
    for name, path, side in S47.find_matches(a):
        base = A.validate_scenario(A.SAVED_MATCHES.open(path).default); st = ns.starters(base['teams'][side])
        slots = [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st]
        if TACTICS[a.tactic](slots[1:]): out.append((name, str(Path(path).resolve()), side, base, [i for i, _, _ in st], slots))
    if not out: raise SystemExit(f'No saved matches of the {a.tactic} tactic')
    return A, out


def apply(team, m, states, shifts, fields):
    """Write one configuration into a reference team; returns the realised attribute shift per outfield starter (in-game points)."""
    real = []
    for j in range(1, 11):
        r = team['players'][m['xi'][j]]['attributes']; x, y = m['slots'][j]; ip, oop, var = states[j - 1]
        if ip < 20 or oop < 20:
            for k in S47.OUTFIELD_IDS: r[k] = 1
            r[x] = ip; r[y] = oop if x != y else ip
            g = group(x, y)
            r[(9 if x == 6 else 11) if var == 'c' else THIRD[g]] = 20
        was = [r[k] for k in fields]
        for k in fields: r[k] = min(100, max(5, max(5, r[k]) + 5 * shifts[j - 1]))
        real.append(round(sum(r[k] - w for k, w in zip(fields, was)) / 5 / max(1, len(fields)), 3))
    return real


def draw(rng, design, m):
    """(kind, states) for one configuration."""
    nat = (20, 20, ''); both = lambda L: (L, L, '')
    if design == 'slots':
        u = rng.random()
        if u < 0.05: return 'zero', [nat] * 10
        if u < 0.30:
            L = rng.choice((10, 1)); who = set(rng.sample(range(10), rng.choice((1, 2, 4, 10))))
            return f'count{L}', [both(L) if j in who else nat for j in range(10)]
        return 'free', [both(rng.choice(LEVELS)) if rng.random() < 0.6 else nat for _ in range(10)]
    if design == 'levels':
        return 'free', [nat if (u := rng.random()) < 0.4 else both(10 if u < 0.7 else 1) for _ in range(10)]
    if rng.random() < 0.03: return 'zero', [nat] * 10
    states = []
    for j in range(1, 11):
        x, y = m['slots'][j]
        if x == y: states.append(nat if (u := rng.random()) < 0.6 else both(10 if u < 0.8 else 1)); continue
        opts = [(L, 20, '') for L in (10, 1)] + [(20, L, '') for L in (10, 1)] + [both(10), both(1)]
        if group(x, y) == 'WM/FB': opts += [(10, 10, 'c'), (1, 1, 'c')]
        states.append(nat if rng.random() < 0.4 else rng.choice(opts))
    return 'free', states


def build(a):
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    import study31_player_condition as S31
    from random_study import GK_ONLY
    A, found = find(a); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    fields = [aid for lab, aid in S31.attribute_fields() if lab not in GK_ONLY]; rng = random.Random(a.seed); matches, bases, jobs, configs = [], [], [], []
    for name, path, side, base, xi, slots in found:
        ref, _ = S47.arm(base, side, xi, slots, 'ref', []); bases.append(ref)
        matches.append({'name': name, 'path': path, 'side': side, 'competition': Path(path).parent.name, 'xi': xi, 'slots': slots})
    for n in range(a.configs):
        k = rng.randrange(len(matches)); m = matches[k]; kind, states = draw(rng, a.design, m)
        shifts = [0] * 10 if kind == 'zero' else [rng.choice(SHIFTS) for _ in range(10)]
        s = copy.deepcopy(bases[k]); real = apply(s['teams'][m['side']], m, states, shifts, fields); v = A.validate_scenario(s)
        for i in m['xi']:
            if s['teams'][m['side']]['players'][i]['attributes'] != v['teams'][m['side']]['players'][i]['attributes']: raise SystemExit(f'configuration {n}: the validator changed it')
        f = bins / f'{n}.bin'; f.write_bytes(A.encode_scenario(v)); configs.append({'m': k, 'kind': kind, 'st': states, 'at': real})
        jobs.append(['P', f'{k}|c{n}', m['path'], str(f), {}, 1, 1 + n])
        if (n + 1) % 5000 == 0: print(f'built {n + 1} of {a.configs}', flush=True)
    (out / 'jobs.json').write_text(json.dumps(jobs))
    (out / 'meta.json').write_text(json.dumps({'team': a.team, 'tactic': a.tactic, 'design': a.design, 'matches': matches, 'configs': configs}))
    import collections
    print(f'{len(matches)} saved matches, {len(configs)} configurations; groups: {dict(collections.Counter(group(*s) for m in matches for s in m["slots"][1:]))}')


def play_numbers(A, m, base, states, work, captain=None):
    s = copy.deepcopy(base); apply(s['teams'][m['side']], m, states, [0] * 10, [])
    if captain is not None: s['teams'][m['side']]['captains'] = [captain]
    return S47.kickoff_numbers(m['path'], A.encode_scenario(A.validate_scenario(s)), m['side'], m['xi'], work)


def pilot(a):
    """The engine's number at kick-off for every state of the design, all eligible starters at once, on the first match."""
    from concurrent.futures import ThreadPoolExecutor
    import study
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); A = study.app(); m = meta['matches'][a.match]
    base, _ = S47.arm(A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default), m['side'], m['xi'], m['slots'], 'ref', [])
    labels = sorted({label(s) for c in meta['configs'] for s in c['st']} - {''}); nat = (20, 20, '')
    def state(lab, j):
        x, y = m['slots'][j]; var = 'c' if lab.endswith('c') else ''; L = int(lab.strip('bothipc')); kind = lab.rstrip('0123456789c')
        if var and group(x, y) != 'WM/FB' or kind != 'both' and x == y: return nat
        return (L, L, var) if kind == 'both' else (L, 20, '') if kind == 'ip' else (20, L, '')
    def one(lab): return lab, play_numbers(A, m, base, [state(lab, j) if lab else nat for j in range(1, 11)], out / 'work_numbers' / f'pilot_{lab or "ref"}')
    with ThreadPoolExecutor(a.workers) as ex: got = dict(ex.map(one, [''] + labels))
    print('groups: ' + ' '.join(group(*s) for s in m['slots'][1:])); print('ref    ' + ' '.join(f'{sum(v) / 2:5.1f}' for v in got['']))
    for lab in labels: print(f'{lab:7s}' + ' '.join(f'{100 * sum(v) / sum(r):4.0f}%' if sum(r) else '    -' for v, r in zip(got[lab], got[''])))


def scan(a):
    """Each outfield starter alone out of position (slot ratings 1), every saved match: his own number's fall and the mean
    fall of the other nine, as shares. With --captain the same again with that starter first in the captain order."""
    from concurrent.futures import ThreadPoolExecutor
    import study
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); A = study.app(); f = out / ('scan_captain.json' if a.captain else 'scan.json')
    got = json.loads(f.read_text()) if f.exists() else {}; nat = (20, 20, '')
    for k, m in enumerate(meta['matches'][:a.matches or None]):
        if str(k) in got: continue
        base, _ = S47.arm(A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default), m['side'], m['xi'], m['slots'], 'ref', [])
        def one(j):
            states = [(1, 1, '') if i == j else nat for i in range(10)]; cap = m['xi'][j + 1] if a.captain and j >= 0 else None
            row = [play_numbers(A, m, base, states, out / 'work_numbers' / f'scan_{k}_{j}_{c}', cap if c else None) for c in ((0, 1) if a.captain else (0,))]
            return j, row
        with ThreadPoolExecutor(a.workers) as ex: res = dict(ex.map(one, range(-1, 10)))
        ref = [sum(v) / 2 for v in res[-1][0]]; rows = []
        for j in range(10):
            cells = []
            for c, v in enumerate(res[j]):
                x = [sum(q) / 2 for q in v]; cells += [round(1 - x[j] / ref[j], 3), round(sum(1 - x[i] / ref[i] for i in range(10) if i != j) / 9, 3)]
            if a.captain:   # named captain and natural: do his team-mates' numbers change?
                s = copy.deepcopy(base); s['teams'][m['side']]['captains'] = [m['xi'][j + 1]]
                x = [sum(q) / 2 for q in S47.kickoff_numbers(m['path'], A.encode_scenario(A.validate_scenario(s)), m['side'], m['xi'], out / 'work_numbers' / f'scan_{k}_{j}_n')]
                cells.append(round(sum(1 - x[i] / ref[i] for i in range(10)) / 10, 3))
            rows.append(cells)
        got[str(k)] = rows; f.write_text(json.dumps(got))
        print(f"{k} {m['competition'][:12]:12s} " + ' '.join(f'{group(*m["slots"][j + 1])}:' + '/'.join(f'{100 * c:.0f}' for c in rows[j]) for j in range(10)), flush=True)
    print(f'own fall / team-mates\' mean fall (%), per starter' + (' | the same as named captain | all ten natural with him named captain' if a.captain else '') + f'; {f}')


def load(out):
    meta = json.loads((out / 'meta.json').read_text()); rows = []
    for line in open(out / 'results.jsonl'):
        r = json.loads(line); k, c = r['cond'].split('|'); m = meta['matches'][int(k)]; rows.append((int(k), meta['configs'][int(c[1:])], S47.measures(r, m['side'])))
    return meta, rows


def fit(meta, rows, measure, cells, attr, extra=(), sel=None):
    """OLS with a constant per saved match. cells(match, j, state) -> cell name or None; attr(match, j) -> attribute-value
    name; extra = [(name, f(match index, config))]. Returns {name: (coefficient, SE)}, cov by name pair, n, fixture constants."""
    import numpy as np
    rows = [r for r in rows if sel is None or sel(r)]; nm = len(meta['matches']); names = {}
    def col(name): return names.setdefault(name, nm + len(names))
    data = []
    for k, c, v in rows:
        m = meta['matches'][k]; d = {k: 1.0}
        for j in range(10):
            if (name := cells(m, j + 1, tuple(c['st'][j]))): d[col(name)] = d.get(col(name), 0) + 1
            if (name := attr(m, j + 1)) and c['at'][j]: d[col(name)] = d.get(col(name), 0) + c['at'][j]
        for name, f in extra:
            if (x := f(k, c)): d[col(name)] = x
        data.append(d)
    X = np.zeros((len(rows), nm + len(names)))
    for i, d in enumerate(data):
        for j, x in d.items(): X[i, j] = x
    y = np.array([v[measure] for _, _, v in rows]); b, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ b
    cov = np.linalg.pinv(X.T @ X) * (res @ res) / (len(y) - np.linalg.matrix_rank(X))
    return {n: (b[i], math.sqrt(cov[i, i])) for n, i in names.items()}, (lambda p, q: cov[names[p], names[q]]), len(rows), b[:nm]


def report(a):
    out = Path(a.out).resolve(); meta, rows = load(out); design = meta['design']; G = lambda m, j: MERGE.get(g := group(*m['slots'][j]), g)
    cell = lambda m, j, st: f'{G(m, j)}|{label(st)}' if label(st) else None
    by_level = lambda m, j, st: f'all|{label(st)}' if label(st) else None
    groups = sorted({G(m, j) for m in meta['matches'] for j in range(1, 11)}); labels = sorted({label(tuple(s)) for c in meta['configs'] for s in c['st']} - {''}, key=lambda x: (x.rstrip('0123456789c'), -int(x.strip('bothipc')), x))
    per = {g: sum(G(m, j) == g for m in meta['matches'] for j in range(1, 11)) / len(meta['matches']) for g in groups}
    lines = [f"# Study 48 ({design}, {meta['tactic']} tactic): {', '.join(meta['team'])}", '',
             f"{len(rows)} replays of {len(meta['matches'])} saved matches, one seed each. A lowered starter has his slot rating(s) at the level, one unrelated other position at 20 and every other outfield rating at 1. One regression with a constant per saved match; standard errors in brackets.", '',
             'Starters a match by group: ' + ', '.join(f'{g} {per[g]:.2f}' for g in groups), '']
    pooled, _, _, fe = fit(meta, rows, 'xPts', by_level, lambda m, j: 'attr')
    value, vse = pooled['attr']; lines += [f'One point on every attribute of one outfield starter: {value:.4f} xPts a game (SE {vse:.4f}).', '']
    full = {x: fit(meta, rows, x, cell, lambda m, j: f'attr|{G(m, j)}') for x in ('xPts', 'xGF', 'xGA', 'Pts')}; co, cov = full['xPts'][0], full['xPts'][1]
    lines += ['## The value of an attribute point by group (xPts a game for one starter)', '', '| Group | Value (SE) |', '|---|---|'] + [f"| {g} | {co[f'attr|{g}'][0]:.4f} ({co[f'attr|{g}'][1]:.4f}) |" for g in groups] + ['']
    lines += ['## Cost of one starter, all groups together', '', '| State | xPts (SE) | t | Attribute points (SE) |', '|---|---|---|---|']
    for lab in labels:
        if f'all|{lab}' in pooled: b, se = pooled[f'all|{lab}']; lines.append(f'| {lab} | {b:+.4f} ({se:.4f}) | {b / se:+.1f} | {-b / value:.2f} ({se / value:.2f}) |')
    lines += ['', '## Cost of one starter by group', '', '| Group | State | xPts (SE) | t | Attribute points (SE) | In his own attribute points (SE) | xGF | xGA | Pts |', '|---' * 9 + '|']
    for g in groups:
        for lab in labels:
            if f'{g}|{lab}' not in co: continue
            b, se = co[f'{g}|{lab}']; own, ose = co[f'attr|{g}']; own_se = abs(b / own) * math.sqrt((se / b) ** 2 + (ose / own) ** 2) if b else float('nan')
            lines.append(f"| {g} | {lab} | {b:+.4f} ({se:.4f}) | {b / se:+.1f} | {-b / value:.2f} ({se / value:.2f}) | {-b / own:.2f} ({own_se:.2f}) | {full['xGF'][0][f'{g}|{lab}'][0]:+.3f} | {full['xGA'][0][f'{g}|{lab}'][0]:+.3f} | {full['Pts'][0][f'{g}|{lab}'][0]:+.3f} |")
    top = next((g for g in ('ST', 'ST/AM') if g in groups), None)
    if top:   # the striker against the mean of the other groups, level by level: a multiple and an amount
        lines += ['', f'## {top} against the mean of the other groups', '', '| State | ' + top + ' | Others (mean) | Extra amount (SE) | t | Multiple (SE) | In attribute points: ' + top + ', others, extra |', '|---' * 7 + '|']
        for lab in labels:
            others = [g for g in groups if g != top and f'{g}|{lab}' in co]
            if f'{top}|{lab}' not in co or not others: continue
            s, sse = co[f'{top}|{lab}']; o = sum(co[f'{g}|{lab}'][0] for g in others) / len(others)
            vo = sum(cov(f'{g}|{lab}', f'{h}|{lab}') for g in others for h in others) / len(others) ** 2; cso = sum(cov(f'{top}|{lab}', f'{g}|{lab}') for g in others) / len(others)
            dse = math.sqrt(sse ** 2 + vo - 2 * cso); ratio = s / o if o else float('nan'); rse = abs(ratio) * math.sqrt((sse / s) ** 2 + vo / o ** 2 - 2 * cso / (s * o)) if o and s else float('nan')
            lines.append(f'| {lab} | {s:+.4f} ({sse:.4f}) | {o:+.4f} ({math.sqrt(vo):.4f}) | {s - o:+.4f} ({dse:.4f}) | {(s - o) / dse:+.1f} | {ratio:.2f} ({rse:.2f}) | {-s / value:.2f}, {-o / value:.2f}, {-(s - o) / value:.2f} ({dse / value:.2f}) |')
    if design == 'slots':
        lines += ['', '## How many at once (the configurations with k starters at one level, and those with nobody lowered)', '']
        for L in (10, 1):
            sel = lambda r, L=L: r[1]['kind'] in ('zero', f'count{L}'); kk = lambda k, c: sum(1 for s in c['st'] if s[0] < 20)
            bk, _, n, _ = fit(meta, rows, 'xPts', lambda m, j, st: None, lambda m, j: 'attr', [(f'k{q}', lambda k, c, q=q: 1.0 * (kk(k, c) == q)) for q in (1, 2, 4, 10)], sel)
            sq, cv, _, _ = fit(meta, rows, 'xPts', lambda m, j, st: None, lambda m, j: 'attr', [('a', lambda k, c: float(kk(k, c))), ('c', lambda k, c: float(kk(k, c)) ** 2)], sel)
            one = sq['a'][0] + sq['c'][0]; ten = 10 * sq['a'][0] + 100 * sq['c'][0]; se10 = math.sqrt(100 * cv('a', 'a') + 1e4 * cv('c', 'c') + 2000 * cv('a', 'c')); se1 = math.sqrt(cv('a', 'a') + cv('c', 'c') + 2 * cv('a', 'c'))
            lines += [f'At {L} ({n} replays): ' + '; '.join(f'k = {q}: {bk[f"k{q}"][0]:+.3f} ({bk[f"k{q}"][1]:.3f}), per starter {bk[f"k{q}"][0] / q:+.4f} ({bk[f"k{q}"][1] / q:.4f})' for q in (1, 2, 4, 10)), '',
                      f"Fit cost = a × k + c × k²: a = {sq['a'][0]:+.4f} ({sq['a'][1]:.4f}), c = {sq['c'][0]:+.5f} ({sq['c'][1]:.5f}, t {sq['c'][0] / sq['c'][1]:+.1f}); one starter {one:+.4f} ({se1:.4f}), ten {ten:+.3f} ({se10:.3f}), ten times one {10 * one:+.3f}", '']
        nlow = lambda k, c: float(sum(1 for s in c['st'] if s[0] < 20)) ** 2
        sq, _, _, _ = fit(meta, rows, 'xPts', cell, lambda m, j: f'attr|{G(m, j)}', [('k2', nlow)])
        lines += [f"All replays, the full model plus (number lowered)²: {sq['k2'][0]:+.5f} ({sq['k2'][1]:.5f}, t {sq['k2'][0] / sq['k2'][1]:+.1f})", '']
    order = sorted(range(len(fe)), key=lambda k: fe[k]); half = len(order) // 2; lines += ['', '## By strength of the favourite (saved matches split at the median of their constant: xPts with nobody lowered)', '']
    for name, ks in (('closer half', set(order[:half])), ('other half', set(order[half:]))):
        p, _, n, f2 = fit(meta, rows, 'xPts', by_level, lambda m, j: 'attr', sel=lambda r: r[0] in ks); v2, v2se = p['attr']
        lines += [f'**The {name}** ({n} replays; constant {sum(fe[k] for k in ks) / len(ks):.2f} xPts, from {min(fe[k] for k in ks):.2f} to {max(fe[k] for k in ks):.2f}): an attribute point {v2:.4f} ({v2se:.4f}).', '',
                  '| State | xPts (SE) | Attribute points of this half (SE) |', '|---|---|---|'] + [f"| {lab} | {p[f'all|{lab}'][0]:+.4f} ({p[f'all|{lab}'][1]:.4f}) | {-p[f'all|{lab}'][0] / v2:.2f} ({p[f'all|{lab}'][1] / v2:.2f}) |" for lab in labels if f'all|{lab}' in p] + ['']
    lines += ['Saved matches by constant (xPts with nobody lowered): ' + ', '.join(f'{fe[k]:.2f}' for k in order), '']
    if (out / 'scan.json').exists():   # the team-mate effect: the starter whose lowering takes most off his team-mates' numbers
        sc = json.loads((out / 'scan.json').read_text()); trig = {int(k): max(range(10), key=lambda j: v[j][1]) for k, v in sc.items() if max(x[1] for x in v) >= 0.03}
        if trig:
            lines += ['## The team-mate effect', '', f"In {len(trig)} of {len(sc)} scanned matches one starter's lowering takes 3% or more off his team-mates' numbers. That starter lowered, beyond his group's cost at the level (xPts):", '']
            for name, top in (('to any level', 19), ('to 10 or lower', 10), ('to 1', 1)):
                low = lambda k, c: 1.0 * (k in trig and c['st'][trig[k]][0] <= top)
                bits = []
                for key in ('xPts', 'xGF', 'xGA'):
                    t, _, n, _ = fit(meta, rows, key, cell, lambda m, j: f'attr|{G(m, j)}', [('trigger', low)], sel=lambda r: str(r[0]) in sc)
                    bits.append(f"{key} {t['trigger'][0]:+.4f} ({t['trigger'][1]:.4f}, t {t['trigger'][0] / t['trigger'][1]:+.1f})")
                lines.append(f"- {name}: {'; '.join(bits)}; {sum(low(r[0], r[1]) > 0 for r in rows if str(r[0]) in sc)} replays with him lowered, of {n}")
            lines.append('')
    text = '\n'.join(lines) + '\n'; (out / 'report.md').write_text(text); print(text)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--team', action='append', required=True); b.add_argument('--exclude', action='append', default=[])
    b.add_argument('--tactic', choices=sorted(TACTICS), required=True); b.add_argument('--design', choices=('slots', 'phases', 'levels'), required=True)
    b.add_argument('--configs', type=int, default=20000); b.add_argument('--seed', type=int, default=48); b.add_argument('--matches', type=int, default=1000); b.add_argument('--keep-repeats', action='store_true')
    for name in ('pilot', 'scan', 'run', 'report'):
        q = sub.add_parser(name); q.add_argument('out'); q.add_argument('--workers', type=int, default=10 if name == 'run' else 4)
        if name == 'pilot': q.add_argument('--match', type=int, default=0)
        if name == 'scan': q.add_argument('--captain', action='store_true'); q.add_argument('--matches', type=int, default=0)
    a = p.parse_args()
    if a.cmd == 'run':
        import overnight
        overnight.run(Path(a.out).resolve(), a.workers)
    else: {'build': build, 'pilot': pilot, 'scan': scan, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
