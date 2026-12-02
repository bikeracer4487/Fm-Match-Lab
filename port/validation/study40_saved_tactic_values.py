"""Study 40: what each attribute is worth in each slot of the saved tactic (the lineup app's design,
2026-12-02-fm27-attribute-values-in-the-saved-tactic-lab-study-design.md): Study 13b again, on the two saves' own
squads and tactics.

Study 37's 19 saved matches, the squads as saved, the saved tactic with its roles and instructions, every player of
the team at 100% condition and sharpness and 0 jadedness, the assistant managing. In every replay, every attribute of
every starter moves -4, 0 or +4 levels (a third each; held within 1-20), the goalkeeping attributes for the goalkeeper
only, the seven personality fields Study 13b moved likewise, and each starter's weaker foot -4, 0 or +4. Groups by the
slot as the saved tactic has it: full backs, centre backs, each kind of midfield slot by its two phases (MC/DM, DM,
DM/MC, AMC/MC), wide attacking midfielders, strikers, the goalkeeper.

  P=port/validation/study40_saved_tactic_values.py
  .venv/bin/python $P build runs/study40-tactic-values [--configs 40000] [--pilot 300] [--seed 40]
  .venv/bin/python $P pilot runs/study40-tactic-values --workers 6   # every change kept, results, fabricated effects recovered
  .venv/bin/python $P run runs/study40-tactic-values --workers 6
  .venv/bin/python $P report runs/study40-tactic-values             # report.md, analysis.json, squads.json, configs.jsonl
"""
import argparse, copy, json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import study37_real_swap as S37

STUDY37 = ROOT / 'runs/study37-real-swap'
LEVELS = (-4, 0, 4)
STEP = 5                                   # stored attributes are 5 per level
PROFILE = ['pressure', 'professionalism', 'temperament', 'sportsmanship', 'ambition', 'loyalty', 'adaptability']
GK_ONLY = {'Handling', 'AerialReach', 'CommandOfArea', 'Communication', 'Kicking', 'Throwing', 'OneOnOnes', 'Reflexes',
           'RushingOut', 'TendencyToPunch', 'Eccentricity'}
CODE = {0: 'GK', 2: 'DL', 3: 'DC', 4: 'DR', 5: 'DM', 6: 'ML', 7: 'MC', 8: 'MR', 9: 'AML', 10: 'AMC', 11: 'AMR', 12: 'ST', 13: 'WBL', 14: 'WBR'}
LEFT, RIGHT = {2, 6, 9, 13}, {4, 8, 11, 14}
WEAK = 'WeakerFoot'
SEASON = 38
ATTR_VALUE = 0.0338


def slot_group(ip, op):
    """The design's groups, by the slot as the saved tactic has it."""
    if ip == 0: return 'GK'
    if ip in (2, 4, 13, 14): return 'FB'
    if ip == 3: return 'CB'
    if ip in (9, 11, 6, 8): return 'W'
    if ip == 12: return 'ST'
    return CODE[ip] if ip == op else f'{CODE[ip]}/{CODE[op]}'   # midfield: by its two phases


def fields():
    """[(label, kind, key)]: 'a' a stored attribute (5-100), 'p' a profile field (1-20), 'f' the weaker foot."""
    names = S37.attribute_names()
    return ([(lab, 'a', aid) for aid, lab in sorted(names.items()) if aid not in S37.RATINGS] + [(p.capitalize(), 'p', p) for p in PROFILE]
            + [(WEAK, 'f', None)])


def applies(label, group): return group == 'GK' or label not in GK_ONLY


def weaker_foot(attrs, ip):
    """The weaker foot's attribute id (39 left, 40 right); a two-footed player's foot away from his flank, else left."""
    l, r = attrs[39], attrs[40]
    if l != r: return 39 if l < r else 40
    return 40 if ip in LEFT else 39


def draw_apply(base, side, xi, slots, F, rng):
    """A copy of the scenario with every starter's fields moved; returns it and the realised level changes [j][f]."""
    s = copy.deepcopy(base); t = s['teams'][side]; X = []
    for j, (i, _) in enumerate(xi):
        p = t['players'][i]; g = slot_group(*slots[j]); row = []
        for label, kind, key in F:
            d = rng.choice(LEVELS) if applies(label, g) else 0
            if kind == 'a':
                old = p['attributes'][key]; new = min(100, max(5, old + d * STEP)); p['attributes'][key] = new; row.append(round((new - old) / STEP))
            elif kind == 'p':
                old = p['native_profile'][key]; new = min(20, max(1, old + d)); p['native_profile'][key] = new; row.append(new - old)
            else:
                w = weaker_foot(p['attributes'], slots[j][0]); old = p['attributes'][w]; new = min(100, max(5, old + d * STEP))
                p['attributes'][w] = new; row.append(round((new - old) / STEP))
        X.append(row)
    return s, X


# ---- build ----
def build(a):
    import numpy as np, study
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    src = json.loads((STUDY37 / 'meta.json').read_text())['matches']; F = fields(); matches, bases = [], []
    for k, s in enumerate(src):
        b = A.validate_scenario(A.SAVED_MATCHES.open(s['path']).default); xi = [tuple(x) for x in s['xi']]; slots = [tuple(x) for x in s['slots']]
        t = b['teams'][s['side']]
        flank = []
        for j, (i, _) in enumerate(xi):
            ip = slots[j][0]; at = t['players'][i]['attributes']
            flank.append(None if ip not in LEFT | RIGHT else ('same' if (at[39] > at[40]) == (ip in LEFT) and at[39] != at[40] else 'two-footed' if at[39] == at[40] else 'other'))
        matches.append({'path': s['path'], 'side': s['side'], 'competition': s.get('competition'), 'xi': xi, 'slots': slots,
                        'groups': [slot_group(*sl) for sl in slots], 'flank': flank})
        bases.append(S37.full_fitness(b, s['side'], xi))
    rng = random.Random(a.seed); n = a.configs; X = np.zeros((n, 11, len(F)), dtype=np.int8); jobs, problems = [], []
    for c in range(n):
        k = c % len(matches); m = matches[k]; seed = c // len(matches) + 1
        s, x = draw_apply(bases[k], m['side'], m['xi'], m['slots'], F, rng); X[c] = np.array(x, dtype=np.int8)
        v = A.validate_scenario(s)
        if c < 50:   # the validator must keep every change
            vt, wt = v['teams'][m['side']], s['teams'][m['side']]
            for j, (i, _) in enumerate(m['xi']):
                if vt['players'][i]['attributes'] != wt['players'][i]['attributes'] or any(vt['players'][i]['native_profile'][p] != wt['players'][i]['native_profile'][p] for p in PROFILE):
                    problems.append(f'configuration {c}, starter {j}: the validator changed the edited values')
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(v)); jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, seed])
        if c and c % 5000 == 0: print(f'built {c} of {n}', flush=True)
    np.savez_compressed(out / 'design.npz', X=X, match=np.arange(n) % len(matches))
    meta = {'title': "Study 40: what each attribute is worth in each slot of the saved tactic", 'matches': matches, 'configs': n, 'pilot': a.pilot,
            'fields': [l for l, _, _ in F], 'field_kind': [k_ for _, k_, _ in F], 'levels': list(LEVELS), 'problems': problems, 'seed': a.seed}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f'{len(matches)} matches, {n} configurations; {len(problems)} validator problems')


# ---- the fits ----
def columns(meta):
    """[(group, field index)] over the groups the matches hold."""
    groups = sorted({g for m in meta['matches'] for g in m['groups']}, key=lambda g: (g != 'GK', g))
    return [(g, f) for g in groups for f, lab in enumerate(meta['fields']) if applies(lab, g)]


def design_matrix(meta, X, ks, cols):
    """Z[c, col] = the sum of the level changes of that field over the starters of that group in configuration c."""
    import numpy as np
    G = np.array([meta['matches'][k]['groups'] for k in range(len(meta['matches']))])   # (matches, 11)
    Z = np.zeros((len(ks), len(cols)))
    for ci, (g, f) in enumerate(cols):
        mask = (G[ks] == g).astype(float)          # (n, 11)
        Z[:, ci] = (X[:, :, f] * mask).sum(1)
    return Z


def fe_regress(y, Z, ks):
    """OLS with a constant per saved match (demeaned within match): (b, se, cov)."""
    import numpy as np
    y = y.astype(float).copy(); Z = Z.astype(float).copy()
    for k in np.unique(ks):
        sel = ks == k; Z[sel] -= Z[sel].mean(0); y[sel] -= y[sel].mean()
    XtX = Z.T @ Z; inv = np.linalg.pinv(XtX); b = inv @ (Z.T @ y); e = y - Z @ b
    df = len(y) - Z.shape[1] - len(np.unique(ks)); s2 = float(e @ e) / df; cov = inv * s2
    return b, np.sqrt(np.diag(cov)), cov


def outcomes(out, meta):
    import league
    res = {}
    for line in open(out / 'results.jsonl'):
        r = json.loads(line)
        if not r['cond'].startswith('P|'): continue
        _, c, k = r['cond'].split('|'); me = meta['matches'][int(k)]['side']; o = 1 - me; gf, ga = r['score'][me], r['score'][o]
        res[int(c)] = {'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'Pts': 3 if gf > ga else 1 if gf == ga else 0, 'xGD': r['xg'][me] - r['xg'][o],
                       'xGF': r['xg'][me], 'xGA': r['xg'][o], 'GF': gf, 'GA': ga, 'seed': r['seed']}
    return res


# ---- pilot ----
def recover_check(meta, X, ks, rng_seed=7):
    """Fabricated results from known effects (a few attributes in a few groups) must be recovered by the fit."""
    import numpy as np
    cols = columns(meta); Z = design_matrix(meta, X, ks, cols); rng = np.random.default_rng(rng_seed)
    true = np.zeros(len(cols)); picks = rng.choice(len(cols), 6, replace=False); true[picks] = rng.choice((-1, 1), 6) * 0.01
    y = Z @ true + 0.3 * ks + rng.normal(0, 0.5, len(ks))
    b, se, _ = fe_regress(y, Z, ks); t = (b[picks] - true[picks]) / se[picks]; z0 = b[picks] / se[picks]
    return [(cols[i], true[i], b[i], se[i]) for i in picks], bool(np.all(np.abs(t) < 3.5)), bool(np.all(np.abs(z0) > 2))


def pilot(a):
    import numpy as np, overnight
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text()); n = meta['pilot']
    (out / 'jobs.json').write_text(json.dumps(jobs[:n]))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    res = outcomes(out, meta); played = sum(1 for c in res if c < n)
    d = np.load(out / 'design.npz'); X, ks = d['X'].astype(float), d['match']
    picks, near, seen = recover_check(meta, X, ks)
    print(f'Validator problems in the first 50 configurations: {len(meta["problems"])} (need 0)')
    print(f'Results for {played / n:.1%} of the {n} pilot configurations (need 98%)')
    print('Fabricated effects on the full design (40,000 rows, noise SD 0.5 xPts):')
    for (g, f), tv, b, se in picks: print(f'   {g} {meta["fields"][f]}: true {tv:+.3f}, fitted {b:+.4f} (SE {se:.4f})')
    print(f'Recovered within 3.5 SE: {near}; each distinguishable from 0: {seen}')
    ok = not meta['problems'] and played >= 0.98 * n and near and seen
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- report ----
def study13b_team():
    """Study 13b's Gegenpress team values (per season, +1 level, one player) from its study page's expected-points table;
    the attributes it does not list were within ±0.04."""
    import re
    page = (ROOT / 'docs/studies/13b-value-by-position-random.md').read_text().split('## Expected points by position')[1].split('\n## ')[0]
    out = {}
    for line in page.splitlines():
        m = re.match(r'\| ([A-Za-z ]+) \| ([+−-][0-9.]+) \|', line)
        if m: out[m.group(1).replace(' ', '')] = float(m.group(2).replace('−', '-'))
    return out


def bend_matrix(meta, X, ks, fsel):
    """Team-level (all outfield starters) sums of the negative and positive parts of each selected field's change."""
    import numpy as np
    G = np.array([meta['matches'][k]['groups'] for k in range(len(meta['matches']))])
    outf = (G[ks] != 'GK').astype(float); cols = []
    for f in fsel:
        cols.append((np.minimum(X[:, :, f], 0) * outf).sum(1)); cols.append((np.maximum(X[:, :, f], 0) * outf).sum(1))
    return np.stack(cols, 1)


def report(a):
    import numpy as np
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); res = outcomes(out, meta)
    d = np.load(out / 'design.npz'); idx = np.array(sorted(res)); X, ks = d['X'][idx].astype(float), d['match'][idx]
    cols = columns(meta); Z = design_matrix(meta, X, ks, cols); F = meta['fields']; av = ATTR_VALUE; T13 = study13b_team()
    groups = sorted({g for g, _ in cols}, key=lambda g: (g != 'GK', g)); outfield = [g for g in groups if g != 'GK']
    an = {'n': len(idx), 'cols': [[g, F[f]] for g, f in cols], 'measures': {}}
    fits = {}
    for mname in ('xPts', 'xGD', 'xGF', 'xGA', 'GF', 'GA', 'Pts'):
        y = np.array([res[c][mname] for c in idx], float); b, se, cov = fe_regress(y, Z, ks); fits[mname] = (b, se, cov)
        an['measures'][mname] = {'b': b.tolist(), 'se': se.tolist()}
    # team values: one coefficient per field over all outfield starters
    tf = [f for f, lab in enumerate(F) if lab not in GK_ONLY]
    G = np.array([meta['matches'][k]['groups'] for k in range(len(meta['matches']))])
    outf = (G[ks] != 'GK').astype(float); gkm = (G[ks] == 'GK').astype(float)
    Zt = np.hstack([np.stack([(X[:, :, f] * outf).sum(1) for f in tf], 1), np.stack([(X[:, :, f] * gkm).sum(1) for f, lab in enumerate(F)], 1)])
    y = np.array([res[c]['xPts'] for c in idx], float); bt, st, ct = fe_regress(y, Zt, ks); team = {F[f]: (bt[i], st[i]) for i, f in enumerate(tf)}
    an['team'] = {k: list(v) for k, v in team.items()}
    b, se, cov = fits['xPts']; ci = {c: i for i, c in enumerate(cols)}
    L = [f"# {meta['title']}", '', f"{len(idx)} replays of {len(meta['matches'])} saved matches, one configuration each on its own seed; a constant "
         f"per saved match. Every attribute of every starter −4, 0 or +4 levels at random. Per SEASON ({SEASON} games) for +1 level in ONE "
         f"player of the group; t in brackets. Attribute points: ÷ {av} per game.", '',
         'Groups: ' + ', '.join(f"{g} ({sum(m['groups'].count(g) for m in meta['matches'])} slots over the matches)" for g in groups), '']
    # 1. the table: team and groups, for every attribute above the noise somewhere
    L += ['## Expected points a season for one level, by group', '', '| Attribute | Team | ' + ' | '.join(outfield) + ' | Study 13b team (Gegenpress) |',
          '|---|---|' + '---|' * len(outfield) + '---|']
    shown = []
    for f in tf:
        lab = F[f]; tb, ts = team[lab]
        cells = []; strong = abs(tb / ts) >= 3
        for g in outfield:
            if (g, f) not in ci: cells.append('–'); continue
            v, s_ = b[ci[(g, f)]], se[ci[(g, f)]]; strong |= abs(v / s_) >= 3
            cells.append(f"{SEASON * v:+.2f} ({v / s_:+.1f})")
        v13 = T13.get(lab); v13s = f"{v13:+.2f}" if v13 is not None else 'within ±0.04'
        if strong: shown.append(f); L.append(f"| {lab} | {SEASON * tb:+.2f} ({tb / ts:+.1f}) | " + ' | '.join(cells) + f' | {v13s} |')
    L += ['', f"Shown: every field with |t| ≥ 3 for the team or any group ({len(shown)} of {len(tf)}). Typical SE a season: team "
          f"{SEASON * float(np.median([team[F[f]][1] for f in tf])):.3f}; a group of two slots about {SEASON * float(np.median(se)):.3f}.", '']
    # 2. each group's value over the team's value, with SE (delta method), for the shown fields
    L += ["## Each group's value over the team's value (the app's multiplier), where the team's value has |t| ≥ 3", '',
          '| Attribute | ' + ' | '.join(outfield) + ' |', '|---|' + '---|' * len(outfield)]
    ratios = {}
    for f in tf:
        lab = F[f]; tb, ts = team[lab]
        if abs(tb / ts) < 3: continue
        row = []
        for g in outfield:
            if (g, f) not in ci: row.append('–'); continue
            v, s_ = b[ci[(g, f)]], se[ci[(g, f)]]; r = v / tb; rse = abs(r) * math.sqrt((s_ / v) ** 2 + (ts / tb) ** 2) if v else s_ / abs(tb)
            ratios.setdefault(lab, {})[g] = (r, rse); row.append(f"{r:.2f} ({rse:.2f}){' ≠1' if abs(r - 1) > 2 * rse else ''}")
        L.append(f'| {lab} | ' + ' | '.join(row) + ' |')
    an['ratios'] = {k: {g: list(v) for g, v in d_.items()} for k, d_ in ratios.items()}
    # 3. league points a season for one level, by group (all fields together: one level on every attribute)
    L += ['', '## One level on every attribute, by group (expected points a season, one player)', '', '| Group | Per season (SE) | Per game in attribute points |', '|---|---|---|']
    for g in groups:
        ii = [ci[(g, f)] for f in range(len(F)) if (g, f) in ci and F[f] not in ('WeakerFoot',) and meta['field_kind'][f] == 'a']
        w = np.zeros(len(cols)); w[ii] = 1; v = float(w @ b); s_ = math.sqrt(float(w @ cov @ w))
        L.append(f'| {g} | {SEASON * v:+.2f} ({SEASON * s_:.2f}) | {v / av:.2f} |')
    # 4. the bend: team-level, for the fields that matter
    fsel = [f for f in tf if abs(team[F[f]][0] / team[F[f]][1]) >= 4 and F[f] != WEAK]
    if fsel:
        Zb = bend_matrix(meta, X, ks, fsel); bb, sb, cb = fe_regress(y, np.hstack([Zb, Z[:, [i for i, (g, f) in enumerate(cols) if g == 'GK']]]), ks)
        L += ['', '## The bend (team, all outfield starters): per level from −4 to 0 against per level from 0 to +4', '',
              '| Attribute | −4 → 0, per level a season | 0 → +4 | Difference (t) |', '|---|---|---|---|']
        for i, f in enumerate(fsel):
            bn, bp = bb[2 * i], bb[2 * i + 1]; sn, sp = sb[2 * i], sb[2 * i + 1]; dv = bn - bp; ds = math.sqrt(cb[2 * i, 2 * i] + cb[2 * i + 1, 2 * i + 1] - 2 * cb[2 * i, 2 * i + 1])
            L.append(f'| {F[f]} | {SEASON * bn:+.3f} ({SEASON * sn:.3f}) | {SEASON * bp:+.3f} ({SEASON * sp:.3f}) | {SEASON * dv:+.3f} ({dv / ds:+.1f}) |')
    # 5. the weaker foot, by group and by flank
    wf = F.index(WEAK)
    L += ['', '## The weaker foot (one level, a season)', '', '| Group | Per season (t) |', '|---|---|']
    for g in groups:
        if (g, wf) in ci: v, s_ = b[ci[(g, wf)]], se[ci[(g, wf)]]; L.append(f'| {g} | {SEASON * v:+.3f} ({v / s_:+.1f}) |')
    flank_cols = []
    for kind in ('same', 'other', 'two-footed'):
        mask = np.array([[1.0 if meta['matches'][k]['flank'][j] == kind else 0.0 for j in range(11)] for k in range(len(meta['matches']))])[ks]
        flank_cols.append((X[:, :, wf] * mask).sum(1))
    Zf = np.hstack([Z[:, [i for i, (g, f) in enumerate(cols) if f != wf]], np.stack(flank_cols, 1)]); bf, sf, _ = fe_regress(y, Zf, ks)
    L += ['', 'Flank slots, the weaker foot by which side the stronger foot is on:', '']
    for i, kind in enumerate(('stronger foot on the flank\'s side', 'stronger foot on the other side', 'two-footed')):
        v, s_ = bf[-3 + i], sf[-3 + i]; L.append(f'- {kind}: {SEASON * v:+.3f} a season per level (t {v / s_:+.1f})')
    # 6. goals for and against apart, for the shown fields
    L += ['', '## Goals for and against (per season, one level, one player): the shown fields', '', '| Attribute | Group | xGF | xGA |', '|---|---|---|---|']
    for f in shown:
        for g in outfield:
            if (g, f) not in ci: continue
            i = ci[(g, f)]; v, s_ = b[i], se[i]
            if abs(v / s_) < 3: continue
            gf, gfs = fits['xGF'][0][i], fits['xGF'][1][i]; ga, gas = fits['xGA'][0][i], fits['xGA'][1][i]
            L.append(f'| {F[f]} | {g} | {SEASON * gf:+.2f} ({gf / gfs:+.1f}) | {SEASON * ga:+.2f} ({ga / gas:+.1f}) |')
    L += ['', '## Goalkeeper (goals against and expected points a season, one level)', '', '| Attribute | Goals against (t) | xG against (t) | xPts (t) |', '|---|---|---|---|']
    for f, lab in enumerate(F):
        if ('GK', f) not in ci: continue
        i = ci[('GK', f)]
        if max(abs(fits[m_][0][i] / fits[m_][1][i]) for m_ in ('GA', 'xGA', 'xPts')) < 3: continue
        L.append(f"| {lab} | " + ' | '.join(f"{SEASON * fits[m_][0][i]:+.2f} ({fits[m_][0][i] / fits[m_][1][i]:+.1f})" for m_ in ('GA', 'xGA', 'xPts')) + ' |')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'analysis.json').write_text(json.dumps(an)); print('\n'.join(L))
    write_data(out, meta, res, X, idx)


def write_data(out, meta, res, X, idx):
    """squads.json (Study 38's layout) and configs.jsonl: each starter's change to each field, and the outcome."""
    import study, study38_any_slot as S38
    A = study.app(); names = S37.attribute_names(); code = {v: k for k, v in __import__('neutral_study').RATING.items()}; data = []
    for k, m in enumerate(meta['matches']):
        b = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default); t = b['teams'][m['side']]; ph = t['phases']
        slots = [{'place': j, 'group': m['groups'][j], 'in_possession': {'position': ph[0][j]['position'], 'role': A.ROLES[ph[0][j]['role']]['label']},
                  'out_of_possession': {'position': ph[-1][j]['position'], 'role': A.ROLES[ph[-1][j]['role']]['label']}} for j in range(len(m['xi']))]
        players = []
        for j, (i, g) in enumerate(m['xi']):
            p = t['players'][i]; at = p['attributes']; pr = p['native_profile']
            players.append({'number': j, 'starts': True, 'slot': j, 'attributes': {names[x]: at[x] / 5 for x in sorted(names)},
                            'personality': {x: pr.get(x) for x in PROFILE}, 'ratings': {code[r]: at[r] for r in sorted(code) if r != 1},
                            'feet': {'left': at[39] / 5, 'right': at[40] / 5}, 'weaker_foot': 'left' if weaker_foot(at, m['slots'][j][0]) == 39 else 'right',
                            'height_cm': pr.get('height_cm'), 'age': pr.get('age'), 'current_ability': pr.get('current_ability')})
        data.append({'match': k, 'competition': m.get('competition'), 'slots': slots, 'players': players})
    (out / 'squads.json').write_text(json.dumps({'study': 'FM27 Match Lab Study 40', 'units': "attributes on the game's 1-20 scale; changes in levels",
                                                 'fields': meta['fields'], 'matches': data}, indent=1))
    with open(out / 'configs.jsonl', 'w') as fh:
        for row, c in enumerate(idx):
            r = res[int(c)]; k = int(c) % len(meta['matches'])
            ch = {str(j): {meta['fields'][f]: int(X[row, j, f]) for f in range(len(meta['fields'])) if X[row, j, f]} for j in range(11)}
            fh.write(json.dumps({'config': int(c), 'match': k, 'seed': r['seed'], 'changes': ch, 'xPts': round(r['xPts'], 5), 'xGF': round(r['xGF'], 4),
                                 'xGA': round(r['xGA'], 4), 'GF': r['GF'], 'GA': r['GA']}) + '\n')
    print(f'squads.json and configs.jsonl ({len(idx)} configurations) written')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--configs', type=int, default=40000); b.add_argument('--pilot', type=int, default=300); b.add_argument('--seed', type=int, default=40)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
