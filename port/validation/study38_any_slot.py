"""Study 38: any squad member in any slot, at random (the lineup app's design,
2026-12-02-fm27-squad-member-in-any-slot-lab-study-design.md).

Study 37's 19 saved matches, the squads as saved (not levelled), every player of the team at 100% condition and
sharpness and 0 jadedness, the assistant managing, the saved tactic. One configuration a replay, each on its own seed.
For each of the ten outfield slots, independently: two thirds of the time unchanged; one third of the time a donor is
drawn evenly from the team's other outfield players in the match-day squad, and the slot's man takes, evenly:
  A  the donor's attributes and profile (Study 37's Attributes only: everything but ratings, feet, fitness, cohesion);
  R  the donor's fourteen position ratings and both feet (Study 37's Ratings only);
  W  both.
The donor's values are copied from the saved squad, not exchanged: the donor keeps his own.

  P=port/validation/study38_any_slot.py
  .venv/bin/python $P build runs/study38-any-slot [--configs 40000] [--pilot 300] [--seed 38]
  .venv/bin/python $P pilot runs/study38-any-slot --workers 6   # input check, changed differs, unchanged repeats, GK check
  .venv/bin/python $P run runs/study38-any-slot --workers 6
  .venv/bin/python $P report runs/study38-any-slot             # report.md, analysis.json, squads.json, configs.jsonl
"""
import argparse, copy, json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import study31_player_condition as S31, study35_position_neighbours as S35, study37_real_swap as S37

STUDY37 = ROOT / 'runs/study37-real-swap'
KINDS = ('A', 'R', 'W')
KIND_NAME = {'A': 'Attributes', 'R': 'Ratings', 'W': 'Whole'}
OUTFIELD = ('FB', 'CB', 'DM', 'AM', 'ST')
RGROUP = {2: 'FB', 4: 'FB', 13: 'FB', 14: 'FB', 3: 'CB', 5: 'DM', 7: 'DM', 6: 'AM', 8: 'AM', 9: 'AM', 10: 'AM', 11: 'AM', 12: 'ST'}
LEFT, RIGHT = {2, 6, 9, 13}, {4, 8, 11, 14}       # flank positions by rating id
CHECK_SEEDS = 160                                 # the striker's values in goal, on 4 matches (Study 37's check swap)
ATTR_VALUE = 0.0338                               # Study 34: one point on every attribute of an outfield starter


def natural_group(ratings, slot_group=None):
    """The group a player is counted in: his highest outfield rating's group; on a tie between groups, the group of the
    slot he starts in if it is among them, else the first of CB, FB, DM, AM, ST. Also whether that rating is 18 or more."""
    best = max(ratings[r] for r in RGROUP); tied = {RGROUP[r] for r in RGROUP if ratings[r] == best}
    g = slot_group if slot_group in tied else next(x for x in ('CB', 'FB', 'DM', 'AM', 'ST') if x in tied)
    return g, best >= 18


def squad(team, xi):
    """The match-day squad: [(roster index, starting place or None)] for the outfield players (every outfield starter and
    every substitute who is not a goalkeeper: GK rating 15 or more and not an outfield starter)."""
    places = {i: j for j, (i, g) in enumerate(xi)}; out = []
    for i, p in enumerate(team['players']):
        j = places.get(i)
        if j is not None and xi[j][1] == 'GK': continue
        if j is None and p['attributes'][0] >= 15: continue
        out.append((i, j))
    return out


def draw(rng, outfield_places, pool):
    """{place: (kind, donor roster index)} for the changed slots. pool = [(roster index, place or None)]."""
    d = {}
    for j, me in outfield_places:
        if rng.random() < 1 / 3:
            donors = [i for i, _ in pool if i != me]; d[j] = (rng.choice(KINDS), rng.choice(donors))
    return d


def copy_into(base, side, xi, changes):
    """A copy of the scenario in which each changed slot's man takes, from the SAVED squad, what his kind moves."""
    s = copy.deepcopy(base); t = s['teams'][side]; saved = base['teams'][side]['players']
    for j, (kind, donor) in changes.items():
        P = t['players'][xi[j][0]]; D = saved[donor]
        for i in range(len(P['attributes'])):
            if (i in S37.RATINGS and kind in 'WR') or (i not in S37.RATINGS and kind in 'WA'): P['attributes'][i] = D['attributes'][i]
        if kind in 'WA':
            for key in set(P['native_profile']) & set(D['native_profile']):
                if key not in S37.STAYS: P['native_profile'][key] = copy.deepcopy(D['native_profile'][key])
    return s


# ---- build ----
def build(a):
    import study, neutral_study as ns
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    src = json.loads((STUDY37 / 'meta.json').read_text())['matches']; matches, bases, jobs, configs = [], [], [], []
    for k, s in enumerate(src):
        b = A.validate_scenario(A.SAVED_MATCHES.open(s['path']).default); t = b['teams'][s['side']]
        xi = [tuple(x) for x in s['xi']]; pool = squad(t, xi)
        outfield = [(j, i) for j, (i, g) in enumerate(xi) if g != 'GK']
        nat = {i: natural_group(t['players'][i]['attributes'][:15], xi[j][1] if j is not None else None) for i, j in pool}
        m = {'path': s['path'], 'side': s['side'], 'competition': s.get('competition'), 'xi': xi, 'slots': s['slots'], 'pool': pool,
             'natural': {str(i): v for i, v in nat.items()}}
        f = bins / f'control_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(S37.full_fitness(b, s['side'], xi))))
        gk = next(j for j, (i, g) in enumerate(xi) if g == 'GK'); stp = next((j for j, sl in enumerate(s['slots']) if sl[0] == 12), None)
        if k < 4 and stp is not None:   # the pilot's check: the striker's values (whole) copied into the goalkeeper
            v = A.validate_scenario(S37.full_fitness(copy_into(b, s['side'], xi, {gk: ('W', xi[stp][0])}), s['side'], xi))
            g = bins / f'check_{k}.bin'; g.write_bytes(A.encode_scenario(v)); m['check'] = ['P', f'X|{k}', s['path'], str(g), {}, CHECK_SEEDS, 1]
        matches.append(m); bases.append(b)
    rng = random.Random(a.seed)
    for c in range(a.configs):
        k = c % len(matches); m = matches[k]; seed = c // len(matches) + 1
        outfield = [(j, i) for j, (i, g) in enumerate(m['xi']) if g != 'GK']
        ch = draw(rng, outfield, m['pool'])
        s = S37.full_fitness(copy_into(bases[k], m['side'], m['xi'], ch), m['side'], m['xi'])
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
        configs.append({'c': c, 'k': k, 'seed': seed, 'changes': {str(j): list(v) for j, v in ch.items()}})
        jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, seed])
        if c and c % 5000 == 0: print(f'built {c} of {a.configs}', flush=True)
    meta = {'title': 'Study 38: any squad member in any slot, at random', 'matches': matches, 'configs': a.configs, 'pilot': a.pilot, 'seed': a.seed}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'design.json').write_text(json.dumps({'configs': configs}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f'{len(matches)} matches, {a.configs} configurations')


# ---- pilot ----
def input_mismatches(m, ch, got, natural):
    """The engine's input for a configuration against the unchanged match: each changed slot's man holds the donor's
    values for what his kind moves and his own for the rest; everyone else as before."""
    msgs = []; side = m['side']; gp, np_ = got['teams'][side]['players'], natural['teams'][side]['players']
    changed = {m['xi'][int(j)][0]: v for j, v in ch.items()}
    for me in range(len(np_)):
        kind, donor = changed.get(me, ('-', me))
        for i, g in enumerate(gp[me]['attributes']):
            moved = (i in S37.RATINGS and kind in 'WR') or (i not in S37.RATINGS and kind in 'WA')
            want = np_[donor if moved else me]['attributes'][i]
            if g != want: msgs.append(f'roster {me} ({kind}) attribute {i}: {g}, expected {want}')
        for i, g in enumerate(gp[me]['profile']):
            if i in (15, 16, 17, 18) + S37.COHESION_FIELDS: continue
            want = np_[donor if kind in 'WA' else me]['profile'][i]
            if g != want: msgs.append(f'roster {me} ({kind}) profile field {i}: {g}, expected {want}')
    return msgs


def pilot(a):
    import overnight
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text())
    design = json.loads((out / 'design.json').read_text())['configs']; n = meta['pilot']; d = out / 'pilot_dumps'; d.mkdir(exist_ok=True)
    bad, checked = [], 0
    for cfg in design[:8]:
        m = meta['matches'][cfg['k']]
        nat = S31.host_dump(m['path'], out / 'bins' / f"control_{cfg['k']}.bin", d / f"control_{cfg['k']}.json")
        got = S31.host_dump(m['path'], out / 'bins' / f"{cfg['c']}.bin", d / f"{cfg['c']}.json")
        bad += input_mismatches(m, cfg['changes'], got, nat); checked += len(cfg['changes'])
    print(f'Input check (8 configurations, {checked} changed slots): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    seeds = {}
    for cfg in design[:n]: seeds[cfg['k']] = max(seeds.get(cfg['k'], 0), cfg['seed'])
    pj = jobs[:n] + [['P', f'C|{k}', meta['matches'][k]['path'], str(out / 'bins' / f'control_{k}.bin'), {}, max(s, CHECK_SEEDS if 'check' in meta['matches'][k] else 0), 1]
                     for k, s in seeds.items()] + [m['check'] for m in meta['matches'] if 'check' in m]
    (out / 'jobs.json').write_text(json.dumps(pj))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = S31.rows_of(out); base = {(r['cond'].split('|')[1], r['seed']): r for r in rows if r['cond'].startswith('C|')}
    key = lambda r: (r['xg'], r['passes'], r['score']); byc = {c['c']: c for c in design}
    diff = nch = same0 = n0 = 0; ga = []
    for r in rows:
        if r['cond'].startswith('P|'):
            c, k = r['cond'].split('|')[1:]; b = base.get((k, r['seed']))
            if not b: continue
            if byc[int(c)]['changes']: nch += 1; diff += key(r) != key(b)
            else: n0 += 1; same0 += key(r) == key(b)
        elif r['cond'].startswith('X|'):
            k = r['cond'].split('|')[1]; b = base.get((k, r['seed'])); side = meta['matches'][int(k)]['side']
            if b: ga.append(r['score'][1 - side] - b['score'][1 - side])
    played = sum(1 for r in rows if r['cond'].startswith('P|'))
    gm = sum(ga) / len(ga) if ga else 0; gse = math.sqrt(sum((x - gm) ** 2 for x in ga) / max(1, len(ga) - 1) / max(1, len(ga)))
    print(f'Results for {played / n:.1%} of the {n} pilot configurations (need 98%)')
    print(f'Changed configurations that differ from the unchanged match on the same seed: {diff} of {nch} (need 99%)')
    print(f'Configurations with nothing changed that repeat the unchanged match exactly: {same0} of {n0} (need all)')
    print(f"Check (the striker's values copied into the goalkeeper): {gm:+.2f} goals conceded a game (SE {gse:.2f}, {len(ga)} pairs; need t >= 3)")
    ok = not bad and played >= 0.98 * n and nch and diff >= 0.99 * nch and same0 == n0 and ga and gm / gse >= 3
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); jobs = json.loads((out / 'jobs_all.json').read_text())
    (out / 'jobs.json').write_text(json.dumps(jobs)); overnight.run(out, a.workers)


# ---- report ----
def ids_by_label():
    return {label: aid for aid, label in S37.attribute_names().items()}


def blind_values():
    """Study 13b's values with the position taken out: each attribute's mean over the five outfield groups."""
    return {lab: sum(v.values()) / len(v) for lab, v in S37.VALUES_13B.items()}


def slot_terms(m, j, kind, donor, P, fa_b, fa_names, ids, blind):
    """What one changed slot contributes to each fit's terms. P = the saved players' attributes and profiles."""
    me = m['xi'][j][0]; g = m['xi'][j][1]; slot = tuple(m['slots'][j]); own, dn = P[me], P[donor]
    t = {}
    if kind in 'RW':
        w = {}
        for k_, v in S35.rule_weights(dn['attributes'][:15], slot).items(): w[k_] = w.get(k_, 0) + v
        for k_, v in S35.rule_weights(own['attributes'][:15], slot).items(): w[k_] = w.get(k_, 0) - v
        t['rule'] = sum(v * fa_b[fa_names.index(k_)] for k_, v in w.items() if k_ in fa_names)
        ip = slot[0]
        if ip in LEFT | RIGHT:
            def foot(p):
                l, r = p['attributes'][39] / 5, p['attributes'][40] / 5; strong_left = l >= r
                return (1.0 if strong_left == (ip in LEFT) else 0.0), min(l, r)
            (s1, w1), (s0, w0) = foot(dn), foot(own); t['flank_side'] = s1 - s0; t['weak_foot'] = w1 - w0
    if kind in 'AW':
        spec = blindv = 0.0
        for lab, v in S37.VALUES_13B.items():
            dl = (dn['attributes'][ids[lab]] - own['attributes'][ids[lab]]) / 5
            spec += v.get(g, 0) * dl / 38; blindv += blind[lab] * dl / 38
        t['attr13b'] = spec; t['attr_blind'] = blindv; t['attr_spec'] = spec - blindv
        t['ca'] = ((dn['profile'].get('current_ability') or 0) - (own['profile'].get('current_ability') or 0))
        t['attrs'] = {aid: (dn['attributes'][aid] - own['attributes'][aid]) / 5 for aid in OWN_FIT_IDS}
    return t


OWN_FIT_IDS = []   # filled by report(): the outfield attributes (not ratings, feet or goalkeeping)


def fe_ols(rows, names, yname, group='k'):
    """OLS with a constant per saved match (absorbed by demeaning within match). rows: dicts with 'x' {name: value}."""
    import numpy as np
    X = np.array([[r['x'].get(nm, 0.0) for nm in names] for r in rows], float); y = np.array([r[yname] for r in rows], float)
    gs = np.array([r[group] for r in rows])
    for gval in np.unique(gs):
        sel = gs == gval; X[sel] -= X[sel].mean(0); y[sel] -= y[sel].mean()
    keep = np.where(np.abs(X).sum(0) > 1e-12)[0]; X = X[:, keep]; nm = [names[i] for i in keep]
    XtX = X.T @ X; inv = np.linalg.pinv(XtX); b = inv @ (X.T @ y); e = y - X @ b
    df = len(y) - len(nm) - len(np.unique(gs)); s2 = float(e @ e) / df; cov = s2 * inv
    return {'names': nm, 'b': b.tolist(), 'se': np.sqrt(np.diag(cov)).tolist(), 'cov': cov.tolist(), 'sd': math.sqrt(s2), 'n': len(y),
            'r2': 1 - float(e @ e) / float(y @ y)}


def get(f, name):
    i = f['names'].index(name) if name in f['names'] else None
    return (f['b'][i], f['se'][i]) if i is not None else (0.0, float('nan'))


def load(out):
    """One row per played configuration with its outcome, the slot terms and the cells of the owner's tables."""
    import study, league
    meta = json.loads((out / 'meta.json').read_text()); design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}
    A = study.app(); saved = []
    for m in meta['matches']:
        b = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default)
        saved.append([{'attributes': p['attributes'], 'profile': p['native_profile']} for p in b['teams'][m['side']]['players']])
    fa = json.loads((ROOT / 'runs/study35-partA/analysis.json').read_text())['pooled']['xPts']; ids = ids_by_label(); blind = blind_values()
    names = S37.attribute_names(); gk_only = {'Handling', 'AerialReach', 'CommandOfArea', 'Communication', 'Kicking', 'Throwing', 'OneOnOnes',
                                               'Reflexes', 'RushingOut', 'TendencyToPunch', 'Eccentricity'}
    OWN_FIT_IDS[:] = [aid for aid, lab in sorted(names.items()) if aid not in S37.RATINGS and lab not in gk_only]
    rows = []
    for r in S31.rows_of(out):
        if not r['cond'].startswith('P|'): continue
        c, k = map(int, r['cond'].split('|')[1:]); m = meta['matches'][k]; cfg = design[c]; me = m['side']; o = 1 - me
        mins = S31.starter_minutes(r, me, [tuple(x) for x in m['xi']])
        x = {}; cells = []
        for js, (kind, donor) in cfg['changes'].items():
            j = int(js); g = m['xi'][j][1]; dg = m['natural'][str(donor)][0]
            t = slot_terms(m, j, kind, donor, saved[k], fa['b'], fa['names'], ids, blind)
            add = lambda nm, v: x.__setitem__(nm, x.get(nm, 0.0) + v)
            if 'rule' in t: add('rule', t['rule'])
            if 'attr13b' in t:
                add('attr13b', t['attr13b']); add('attr_blind', t['attr_blind']); add('attr_spec', t['attr_spec']); add('ca', t['ca'] / 10)
                for aid, dl in t['attrs'].items():
                    if dl: add(f'{g}|{aid}', dl)
            if kind == 'W': add('both', t.get('rule', 0.0) + t.get('attr13b', 0.0))
            if 'flank_side' in t: add('flank_side', t['flank_side']); add('weak_foot', t['weak_foot'])
            add(f'cell|{kind}|{dg}|{g}', 1.0); add(f'n|{kind}', 1.0); cells.append((kind, dg, g, mins[j]))
        rows.append({'c': c, 'k': k, 'seed': r['seed'], 'x': x, 'cells': cells, 'minutes': mins, 'changes': cfg['changes'],
                     'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'xGD': r['xg'][me] - r['xg'][o], 'xGF': r['xg'][me], 'xGA': r['xg'][o],
                     'GF': r['score'][me], 'GA': r['score'][o]})
    return meta, rows, saved


def report(a):
    out = Path(a.out).resolve(); meta, rows, saved = load(out); av = a.attr_value or ATTR_VALUE; names = S37.attribute_names()
    L = [f"# {meta['title']}", '', f"{len(rows)} replays of {len(meta['matches'])} saved matches, each configuration on its own seed; "
         f"a constant per saved match in every fit. Attribute points E = cost ÷ {av} for ONE player (a slot). t or SE in brackets.", '']
    an = {'rows': len(rows)}
    # 1. the owner's tables
    cells = sorted({nm for r in rows for nm in r['x'] if nm.startswith('cell|')})
    ft = fe_ols(rows, cells, 'xPts'); an['cells'] = ft; mins = {}
    for r in rows:
        for kind, dg, g, mn in r['cells']: mins.setdefault((kind, dg, g), []).append(mn)
    for kind in KINDS:
        L += [f'## {KIND_NAME[kind]}: the slot\'s man takes the donor\'s {"attributes and profile" if kind == "A" else "position ratings and feet" if kind == "R" else "attributes, profile, ratings and feet"}', '',
              'Rows: the donor\'s natural group; columns: the slot\'s group. xPts a game for one slot (t), E (SE), mean minutes of the slot\'s man, slots drawn.', '',
              '| Donor ↓ / slot → | ' + ' | '.join(OUTFIELD) + ' |', '|---|' + '---|' * len(OUTFIELD)]
        for dg in OUTFIELD:
            cellstr = []
            for g in OUTFIELD:
                b, se = get(ft, f'cell|{kind}|{dg}|{g}'); mm = mins.get((kind, dg, g), [])
                cellstr.append(f'{b:+.3f} ({b / se:+.1f}); E {-b / av:.2f} ({se / av:.2f}); {sum(mm) / len(mm):.0f} min; n {len(mm)}' if mm and se == se else '–')
            L.append(f'| **{dg}** | ' + ' | '.join(cellstr) + ' |')
        L.append('')
    # 2. the slopes
    L += ["## The lab's prediction: slopes", '', 'Each term is the predicted change in xPts a game, summed over the changed slots; a slope of 1 means the '
          'prediction is right in size. "Both" is the sum of the two predictions over the slots that got both (0 if the parts add up).', '',
          '| Fit | Term | Slope (SE) | t against 0 | t against 1 |', '|---|---|---|---|---|']
    fits = {'lab': fe_ols(rows, ['rule', 'attr13b', 'both'], 'xPts'), 'ca': fe_ols(rows, ['rule', 'ca'], 'xPts'),
            'lab_rule_only': fe_ols(rows, ['rule', 'attr13b'], 'xPts'), 'blind': fe_ols(rows, ['rule', 'attr_blind', 'attr_spec'], 'xPts')}
    an['fits'] = {k: {kk: v for kk, v in f.items() if kk != 'cov'} for k, f in fits.items()}
    for fn, terms in (('lab', ('rule', 'attr13b', 'both')), ('lab_rule_only', ('rule', 'attr13b')), ('blind', ('rule', 'attr_blind', 'attr_spec')), ('ca', ('rule', 'ca'))):
        for tn in terms:
            b, se = get(fits[fn], tn)
            L.append(f'| {fn} | {tn} | {b:+.3f} ({se:.3f}) | {b / se:+.1f} | {(b - 1) / se:+.1f} |' if tn != 'ca' else
                     f'| {fn} | current ability, per 10 points of the donor over the own man | {b:+.4f} xPts ({se:.4f}) | {b / se:+.1f} | |')
    L += ['', f"Fit quality (share of the within-match variance): lab {fits['lab']['r2']:.4f}, current ability {fits['ca']['r2']:.4f}; "
          f"the attributes with position taken out (attr_blind) against the position's own part (attr_spec) in the 'blind' fit.", '']
    # 3. own fit by slot group and attribute
    own_names = [f'{g}|{aid}' for g in OUTFIELD for aid in OWN_FIT_IDS]
    fo = fe_ols(rows, own_names + ['rule'], 'xPts'); an['own'] = {k: v for k, v in fo.items() if k != 'cov'}
    L += ['## Its own fit: one level of each attribute for each slot group (xPts a season, ×38), |t| ≥ 3', '', '| Group | Attribute | Per season (SE) | t | Study 13b |', '|---|---|---|---|---|']
    agree = []
    for nm in own_names:
        b, se = get(fo, nm)
        if se != se: continue
        g, aid = nm.split('|'); lab = names[int(aid)]; v13 = S37.VALUES_13B.get(lab, {}).get(g)
        if abs(b / se) >= 3: L.append(f'| {g} | {lab} | {38 * b:+.3f} ({38 * se:.3f}) | {b / se:+.1f} | {"" if v13 is None else f"{v13:+.2f}"} |')
        if v13 is not None: agree.append((g, lab, 38 * b, 38 * se, v13))
    L += ['', "Against Study 13b's ten attributes (per season):", '', '| Group | Attribute | Own fit (SE) | Study 13b | Differ by 2 SE? |', '|---|---|---|---|---|']
    for g, lab, b, se, v in agree: L.append(f'| {g} | {lab} | {b:+.3f} ({se:.3f}) | {v:+.2f} | {"yes" if abs(b - v) > 2 * se else ""} |')
    if agree:
        import numpy as np
        o_, t_ = np.array([x[2] for x in agree]), np.array([x[4] for x in agree])
        L += ['', f'Correlation of the own fit with Study 13b over these {len(agree)} values: {np.corrcoef(o_, t_)[0, 1]:+.2f}; '
              f'{sum(abs(x[2] - x[4]) > 2 * x[3] for x in agree)} differ by more than 2 SE.', '']
    # 4. feet
    ff = fe_ols(rows, ['rule', 'attr13b', 'flank_side', 'weak_foot'], 'xPts'); an['feet'] = {k: v for k, v in ff.items() if k != 'cov'}
    fs, fse = get(ff, 'flank_side'); wf, wse = get(ff, 'weak_foot')
    L += ['## The feet (flank slots that took ratings and feet)', '', f'- Stronger foot on the flank\'s side against the other: {fs:+.4f} xPts a game (t {fs / fse:+.1f}).',
          f'- One level of the weaker foot: {wf:+.4f} (t {wf / wse:+.1f}).', '']
    # 5. goals for and against for the lab fit
    L += ['## Goals for and against (lab fit)', '', '| Outcome | rule | attr13b | both |', '|---|---|---|---|']
    for yn in ('xGD', 'xGF', 'xGA', 'GF', 'GA'):
        f = fe_ols(rows, ['rule', 'attr13b', 'both'], yn); L.append(f'| {yn} | ' + ' | '.join(f'{get(f, t)[0]:+.2f} ({get(f, t)[1]:.2f})' for t in ('rule', 'attr13b', 'both')) + ' |')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'analysis.json').write_text(json.dumps(an)); print('\n'.join(L))
    write_data(out, meta, rows, saved)


def number_map(m):
    """Players numbered within their match: starters by lineup place (0-10), then the other outfield players in roster order."""
    nums = {i: j for j, (i, _) in enumerate(m['xi'])}; nxt = len(m['xi'])
    for i, j in m['pool']:
        if i not in nums: nums[i] = nxt; nxt += 1
    return nums


def write_data(out, meta, rows, saved):
    """squads.json and configs.jsonl for the lineup app (no names)."""
    import study
    A = study.app(); names = S37.attribute_names(); code = {v: k for k, v in __import__('neutral_study').RATING.items()}; data = []
    for k, m in enumerate(meta['matches']):
        b = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default); t = b['teams'][m['side']]; ph = t['phases']
        slots = [{'place': j, 'group': g, 'in_possession': {'position': ph[0][j]['position'], 'role': A.ROLES[ph[0][j]['role']]['label']},
                  'out_of_possession': {'position': ph[-1][j]['position'], 'role': A.ROLES[ph[-1][j]['role']]['label']}} for j, (i, g) in enumerate(m['xi'])]
        nums = number_map(m); places = {i: j for j, (i, _) in enumerate(m['xi'])}; players = []
        for i, num in sorted(nums.items(), key=lambda x: x[1]):
            p = t['players'][i]; at = p['attributes']; pr = p['native_profile']; ng = m['natural'].get(str(i))
            players.append({'number': num, 'starts': i in places, 'slot': places.get(i), 'attributes': {names[x]: at[x] / 5 for x in sorted(names)},
                            'ratings': {code[r]: at[r] for r in sorted(code) if r != 1}, 'feet': {'left': at[39] / 5, 'right': at[40] / 5},
                            'height_cm': pr.get('height_cm'), 'age': pr.get('age'), 'current_ability': pr.get('current_ability'),
                            'natural_group': ng[0] if ng else 'GK', 'natural_rated_18_or_more': ng[1] if ng else True})
        data.append({'match': k, 'competition': m.get('competition'), 'slots': slots, 'players': players})
    doc = {'study': 'FM27 Match Lab Study 38', 'units': "attributes on the game's 1-20 scale (stored ÷ 5); ratings 1-20",
           'natural_group': "the group of the player's highest outfield rating; on a tie between groups, the group of the slot he starts in, "
                            "else the first of CB, FB, DM, AM, ST", 'matches': data}
    (out / 'squads.json').write_text(json.dumps(doc, indent=1))
    with open(out / 'configs.jsonl', 'w') as f:
        for r in sorted(rows, key=lambda r: r['c']):
            m = meta['matches'][r['k']]; nums = number_map(m); n = len(m['xi'])
            att = [nums[i] for i, _ in m['xi']]; rat = list(att)
            for js, (kind, donor) in r['changes'].items():
                j = int(js)
                if kind in 'AW': att[j] = nums[donor]
                if kind in 'RW': rat[j] = nums[donor]
            f.write(json.dumps({'config': r['c'], 'match': r['k'], 'seed': r['seed'], 'attributes_of': att, 'ratings_and_feet_of': rat,
                                'xPts': round(r['xPts'], 5), 'xGF': round(r['xGF'], 4), 'xGA': round(r['xGA'], 4), 'GF': r['GF'], 'GA': r['GA'],
                                'minutes': [round(x, 1) for x in r['minutes']]}) + '\n')
    print(f'squads.json ({len(data)} matches) and configs.jsonl ({len(rows)} configurations) written')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--configs', type=int, default=40000); b.add_argument('--pilot', type=int, default=300); b.add_argument('--seed', type=int, default=38)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out'); t.add_argument('--attr-value', type=float)
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
