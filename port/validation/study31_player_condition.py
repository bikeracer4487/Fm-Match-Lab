"""Study 31: what one player's condition and match sharpness at kick-off are worth, by position, on your saved matches.

In each replay every starter of your team gets, independently: condition 100% (half the time) or 90, 85, 80, 70 or 60%
(a tenth each); sharpness 100% (half) or 90, 75, 60, 50 or 35% (a tenth each; both sharpness fields); every attribute
+3 (a quarter), unchanged (half) or -3 (a quarter), within 1-20. Substitutes start at 100% and are not changed; the
opponent is unchanged; your assistant manages the match. Each configuration is one saved match on its own seed. One
regression with a constant per saved match gives the cost of one player at each level (pooled outfield, goalkeeper,
and per position), the value of a point of every attribute, and whether the cost grows with the player's quality.

  .venv/bin/python port/validation/study31_player_condition.py build runs/study31 --team "Your Club" [--exclude Friendly]
        [--configs 15000] [--pilot 2000] [--seed 31] [--level 12] [--tactic preset:Gegenpress] [--familiarity 80] [--positions]
        [--others] [--jadedness]
        [--team "Another Club" ...]
  .venv/bin/python port/validation/study31_player_condition.py pilot runs/study31 [--workers 6]   # checks, then noise
  .venv/bin/python port/validation/study31_player_condition.py run runs/study31 [--workers 6]     # resumable
  .venv/bin/python port/validation/study31_player_condition.py report runs/study31 [--season-games 46]

--level N first sets every attribute (except the feet) of every player of both sides to N, as in Study 2's levelled
squads: run it at several levels (same --seed, so the same draws) to see whether the costs depend on ability.
--tactic puts a preset or .fmf tactic on your side (the XI is picked by position for it, as in the lab's tactic studies);
--familiarity holds tactical familiarity for both sides, so tactics are compared at equal familiarity.
--positions also draws each outfield starter's rating for the slot he plays (natural 20 half the time, otherwise 18, 15,
13, 10, 8 or 5), for the cost of playing one player out of position.
--others also caps every other position rating of each outfield starter (all but the slots he plays; never raised) at
15, 10 or 5 (a sixth each; uncapped half the time), as Study 17b did for the whole team: the positions he moves into.
--jadedness also draws each starter's jadedness (0 half the time, otherwise 400, 500, 600, 700, 850 or 1000; profile
field fatigue_raw); substitutes are set to 0, which costs nothing (Study 32).

Matches come from the backup of every match FM27 saved (src/match_backup.py). Results stay in the study folder; keep it
under the git-ignored runs/. Design: OUT/design.json (levels, attribute signs and realised shifts per starter).
"""
import argparse, copy, json, math, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ('scripts', 'src', 'port/validation'): sys.path.insert(0, str(ROOT / p))
from random_study import GK_ONLY, GROUP_OF

CONDITION = (90, 85, 80, 70, 60)
SHARPNESS = (90, 75, 60, 50, 35)
POSITION = (18, 15, 13, 10, 8, 5)           # with --positions: an outfield starter's rating for the slot he plays (20 = natural)
OTHERS = (15, 10, 5)                        # with --others: cap on his other position ratings (20 = uncapped)
JADED = (400, 500, 600, 700, 850, 1000)     # with --jadedness: a starter's jadedness (0 = rested, no cost)
LOW_SLOT = 10                               # a slot rating at or below this counts as out of position (for oth×lowslot)
STEP = 3                                    # in-game attribute points (stored values are x5, 5-100)
SKIP = {'LeftFoot', 'RightFoot'}
HIDDEN = {'Consistency', 'Dirtiness', 'ImportantMatches', 'InjuryProneness', 'Versatility'}   # not in the app's rating
OUTFIELD = ('FB', 'CB', 'DM', 'AM', 'ST')
GROUPS = ('GK',) + OUTFIELD
CONTROL_SEEDS = 20                          # every match also unchanged (all at 100%) on seeds 1-20, for the pilot check
NAME = re.compile(r'^(?P<home>.+)_v_(?P<away>.+)_(?P<seed>\d+)_VER_fm\.pkm$')


def level(rng, levels): return 100 if rng.random() < 0.5 else rng.choice(levels)


def draw(rng, n=11, positions=False, others=False, jadedness=False):
    """One configuration: per starter a condition level, a sharpness level and an attribute sign (-1, 0, +1); with
    positions also a position rating (20 half the time, otherwise one of POSITION); with others a cap on his other
    position ratings (20 = none half the time, otherwise one of OTHERS); with jadedness a jadedness (0 half the time,
    otherwise one of JADED). Later factors are drawn after earlier ones, so a seed gives the same earlier draws."""
    d = {'cond': [level(rng, CONDITION) for _ in range(n)], 'sharp': [level(rng, SHARPNESS) for _ in range(n)],
         'sign': [rng.choice((-1, 0, 0, 1)) for _ in range(n)]}
    if positions: d['pos'] = [20 if rng.random() < 0.5 else rng.choice(POSITION) for _ in range(n)]
    if others: d['oth'] = [20 if rng.random() < 0.5 else rng.choice(OTHERS) for _ in range(n)]
    if jadedness: d['jade'] = [0 if rng.random() < 0.5 else rng.choice(JADED) for _ in range(n)]
    return d


def attribute_fields():
    """[(label, attribute id)] of the attributes shifted: the catalogue's, minus the feet and the hidden ones."""
    import study
    return [(label, aid) for aid, label in sorted(study.attribute_ids().values()) if label not in SKIP | HIDDEN]


def level_ids():
    """Attribute ids set by --level: every catalogue attribute except the feet (players keep their preferred foot)."""
    import study
    return sorted(aid for aid, label in study.attribute_ids().values() if label not in SKIP)


def apply_level(base, ids, n):
    """A copy of the scenario with every player of both sides at n (in-game, 1-20) in each attribute of ids."""
    s = copy.deepcopy(base)
    for t in s['teams']:
        for p in t['players']:
            for a in ids: p['attributes'][a] = n * 5
    return s


def familiarity_env(level):
    """Host settings that hold tactical familiarity at level (0-100) in all eight areas for both sides, with team and role
    complexity at 50, as the lab's tactic studies do (league.py); None = the saved familiarity, no settings."""
    if level is None: return {}
    areas = [o + k for o in range(1, 25, 3) for k in (0, 1, 2)]
    return {'FM27_MAC_EXEC_FIELDS': ','.join([f'{x}:{o}={level}' for x in (0, 1) for o in areas] + [f'{x}:{o}=50' for x in (0, 1) for o in (0x19, 0x1a)])}


def apply_config(base, side, xi, cfg, fields, slots=None):
    """A copy of the scenario with one configuration applied to side's team; returns (scenario, realised mean attribute
    shift per starter in in-game points). xi = [(roster index, group)] in lineup order; slots = per starter the rating ids
    of the slots he plays in and out of possession, where cfg['pos'] is written and which cfg['oth'] leaves alone
    (outfield starters only). cfg['jade'] sets the starters' jadedness and puts the substitutes at 0."""
    s = copy.deepcopy(base); t = s['teams'][side]; t['in_match'] = 'assistant'
    starters = {i for i, _ in xi}
    for i in range(t.get('roster_size', len(t['players']))):
        if i not in starters:
            t['players'][i]['native_profile'].update(condition=10000, sharpness=10000, sharpness_secondary=10000)
            if 'jade' in cfg: t['players'][i]['native_profile']['fatigue_raw'] = 0
    shifts = []
    for j, (i, g) in enumerate(xi):
        p = t['players'][i]; c, sh = cfg['cond'][j] * 100, cfg['sharp'][j] * 100
        p['native_profile'].update(condition=c, sharpness=sh, sharpness_secondary=sh)   # a jaded one's is lowered at kick-off
        if 'jade' in cfg: p['native_profile']['fatigue_raw'] = cfg['jade'][j]
        used = [a for label, a in fields if g == 'GK' or label not in GK_ONLY]; total = 0
        for a in used:
            old = max(5, p['attributes'][a])   # a stored value below the floor (seen: 1) is read by the engine as 5
            new = min(100, max(5, old + cfg['sign'][j] * STEP * 5)); p['attributes'][a] = new; total += (new - old) / 5
        shifts.append(total / len(used) if used else 0.0)
        if slots and 'oth' in cfg and g != 'GK':
            for r in range(15):
                if r not in slots[j]: p['attributes'][r] = min(p['attributes'][r], cfg['oth'][j])
        if slots and 'pos' in cfg and g != 'GK':
            for r in set(slots[j]): p['attributes'][r] = cfg['pos'][j]
    return s, shifts


def cap_drop(before, after, xi, slots):
    """Per starter the mean fall (in-game points) of his position ratings other than the slots he plays: how much a cap
    from --others actually lowered (a player already below the cap loses nothing)."""
    out = []
    for j, (i, _) in enumerate(xi):
        rs = [r for r in range(15) if r not in slots[j]]
        out.append(sum(before['players'][i]['attributes'][r] - after['players'][i]['attributes'][r] for r in rs) / len(rs))
    return out


def fixtures(matches):
    """The number of different fixtures (competition, home, away): two files of one fixture count once."""
    keys = set()
    for m in matches:
        p = Path(m['path']); n = NAME.match(p.name); keys.add((p.parent.name, n['home'], n['away']))
    return len(keys)


def build(a):
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists():
        raise SystemExit(f'{out} already has results; build a new study in a new folder (the design would no longer match them)')
    import exec_real, study, neutral_study as ns
    found = {}
    for team in a.team:   # a match of two listed clubs is tested for the first one listed
        for m in exec_real.matches(team.replace(' ', '_')):
            if not any(x in m[1] for x in a.exclude): found.setdefault(m[1], m)
    found = sorted(found.values(), key=lambda m: m[1])
    if not found: raise SystemExit(f'No saved matches of {", ".join(a.team)} (after --exclude) in {exec_real.SAVED}')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    matches, bases, ids = [], [], level_ids() if a.level else []
    tactic = study.tactic_sources([a.tactic], out)[0] if a.tactic else None; env = familiarity_env(a.familiarity)
    for name, path, side in found:
        b = A.validate_scenario(A.SAVED_MATCHES.open(path).default)
        if a.level: b = A.validate_scenario(apply_level(b, ids, a.level))
        if tactic: b = A.validate_scenario(study.apply_tactic(b, side, tactic, out))   # also picks the XI for it
        st = ns.starters(b['teams'][side]); xi = [(i, GROUP_OF[ns.position_group(ip)]) for i, ip, _ in st]
        matches.append({'name': name, 'path': str(Path(path).resolve()), 'side': side, 'competition': Path(path).parent.name, 'xi': xi,
                        'slots': [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st]})
        bases.append(b)
    nfix = fixtures(matches)
    for m in matches: print(f"  {m['competition']}: {m['name']}")
    print(f'{len(matches)} saved matches, {nfix} different fixtures')
    if nfix < 10: print(f'WARNING: {nfix} different fixtures; the study design asks for at least 10')
    fields = attribute_fields(); rng = random.Random(a.seed); M = len(matches); configs, jobs, problems = [], [], []
    for k, m in enumerate(matches):
        ctl = {'cond': [100] * 11, 'sharp': [100] * 11, 'sign': [0] * 11, **({'pos': [20] * 11} if a.positions else {}),
               **({'oth': [20] * 11} if a.others else {}), **({'jade': [0] * 11} if a.jadedness else {})}
        s, _ = apply_config(bases[k], m['side'], m['xi'], ctl, fields, m['slots'])
        f = bins / f'control_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
        jobs.append(['P', f'C|{k}', m['path'], str(f), env, CONTROL_SEEDS])
    for c in range(a.configs):
        k = c % M; m = matches[k]; d = draw(rng, positions=a.positions, others=a.others, jadedness=a.jadedness)
        for key in ('pos', 'oth'):
            if key in d: d[key] = [20 if g == 'GK' else v for (_, g), v in zip(m['xi'], d[key])]
        s, shift = apply_config(bases[k], m['side'], m['xi'], d, fields, m['slots']); v = A.validate_scenario(s)
        if a.others: d['oth_drop'] = [round(x, 3) for x in cap_drop(bases[k]['teams'][m['side']], s['teams'][m['side']], m['xi'], m['slots'])]
        if c < 50:   # the validator must keep every change
            prof = ('condition', 'sharpness', 'sharpness_secondary') + (('fatigue_raw',) if a.jadedness else ())
            for i in range(len(s['teams'][m['side']]['players'])):
                want, got = s['teams'][m['side']]['players'][i], v['teams'][m['side']]['players'][i]
                if want['attributes'] != got['attributes'] or any(want['native_profile'].get(f) != got['native_profile'].get(f) for f in prof):
                    problems.append(f'configuration {c}, roster index {i}: the validator changed the edited values')
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(v)); seed = c // M + 1
        configs.append({'c': c, 'k': k, 'seed': seed, **d, 'shift': [round(x, 4) for x in shift]})
        jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), env, 1, seed])
        if c and c % 2000 == 0: print(f'built {c} of {a.configs}', flush=True)
    (out / 'design.json').write_text(json.dumps({'configs': configs}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    title = ("Study 31: one player's condition and sharpness" + (f', every player of both sides at {a.level}' if a.level else '')
             + (f', {tactic[0]}' if tactic else '') + (f', familiarity held at {a.familiarity}' if a.familiarity is not None else '')
             + (', position ratings at random' if a.positions else '') + (', other positions capped at random' if a.others else '')
             + (', jadedness at random' if a.jadedness else ''))
    meta = {'title': title, 'team': a.team, 'level': a.level, 'positions': a.positions, 'others': a.others, 'jadedness': a.jadedness, 'tactic': tactic and tactic[0], 'familiarity': a.familiarity, 'matches': matches, 'fixtures': nfix,
            'configs': a.configs, 'pilot': min(a.pilot, a.configs), 'control_seeds': CONTROL_SEEDS, 'seed': a.seed,
            'fields': [label for label, _ in fields], 'problems': problems}
    (out / 'meta.json').write_text(json.dumps(meta, indent=1))
    print(f'{a.configs} configurations and {M} control scenarios; {len(problems)} validator problems')
    for p in problems[:10]: print('  PROBLEM', p)


# ---- analysis ----
MEASURES = ('xPts', 'Pts', 'xGD', 'GD', 'GA', 'xGA', 'GF', 'xGF')


def starter_minutes(r, side, xi):
    """Minutes each starter played: the minute he was substituted, else the whole match (red cards are not counted)."""
    off = {o: minute for s, minute, o, _, _ in r.get('subs', []) if s == side}
    return [off.get(i, r['end']) for i, _ in xi]


def load_rows(out):
    """One row per played configuration (controls excluded): its design, position groups, measures and minutes."""
    import league
    out = Path(out); meta = json.loads((out / 'meta.json').read_text())
    design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}; rows = []
    for r in rows_of(out):
        if not r['cond'].startswith('P|'): continue
        c, k = map(int, r['cond'].split('|')[1:]); m = meta['matches'][k]; me = m['side']; o = 1 - me
        gf, ga = r['score'][me], r['score'][o]
        ms = {'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'Pts': 3 if gf > ga else 1 if gf == ga else 0, 'xGD': r['xg'][me] - r['xg'][o],
              'GD': gf - ga, 'GA': ga, 'xGA': r['xg'][o], 'GF': gf, 'xGF': r['xg'][me]}
        rows.append({**design[c], 'groups': [g for _, g in m['xi']], 'm': ms, 'minutes': starter_minutes(r, me, m['xi'])})
    return rows


def matrix(rows, meta, per_group):
    """Regressors: per level and group the number of starters at that level; per group the summed attribute shift;
    per level the outfield shift at that level (does the cost grow with quality). Returns (Z, column names)."""
    import numpy as np
    gs = OUTFIELD + ('GK',) if per_group else ('OUT', 'GK')
    key = lambda g: g if per_group or g == 'GK' else 'OUT'
    pos, oth, jade = bool(meta.get('positions')), bool(meta.get('others')), bool(meta.get('jadedness'))
    names = ([f'cond{L}|{G}' for L in CONDITION for G in gs] + [f'sharp{L}|{G}' for L in SHARPNESS for G in gs] + [f'attr|{G}' for G in GROUPS]
             + [f'attr×cond{L}|OUT' for L in CONDITION] + [f'attr×sharp{L}|OUT' for L in SHARPNESS])
    if pos: names += [f'pos{L}|{G}' for L in POSITION for G in gs if G != 'GK'] + [f'attr×pos{L}|OUT' for L in POSITION]
    if oth: names += ([f'oth{L}|{G}' for L in OTHERS for G in gs if G != 'GK'] + [f'attr×oth{L}|OUT' for L in OTHERS]
                      + ([f'oth{L}×lowslot|OUT' for L in OTHERS] if pos else []))
    if jade: names += [f'jade{L}|{G}' for L in JADED for G in gs] + [f'attr×jade{L}|OUT' for L in JADED]
    col = {n: i for i, n in enumerate(names)}; Z = np.zeros((len(rows), len(names)))
    for r, row in enumerate(rows):
        for j, g in enumerate(row['groups']):
            c, s, x = row['cond'][j], row['sharp'][j], row['shift'][j]
            if c != 100: Z[r, col[f'cond{c}|{key(g)}']] += 1
            if s != 100: Z[r, col[f'sharp{s}|{key(g)}']] += 1
            Z[r, col[f'attr|{g}']] += x
            if g != 'GK':
                if c != 100: Z[r, col[f'attr×cond{c}|OUT']] += x
                if s != 100: Z[r, col[f'attr×sharp{s}|OUT']] += x
                if pos and row['pos'][j] != 20: Z[r, col[f'pos{row["pos"][j]}|{key(g)}']] += 1; Z[r, col[f'attr×pos{row["pos"][j]}|OUT']] += x
                if oth and row['oth'][j] != 20:
                    L = row['oth'][j]; Z[r, col[f'oth{L}|{key(g)}']] += 1; Z[r, col[f'attr×oth{L}|OUT']] += x
                    if pos and row['pos'][j] <= LOW_SLOT: Z[r, col[f'oth{L}×lowslot|OUT']] += 1
                if jade and row['jade'][j]: Z[r, col[f'attr×jade{row["jade"][j]}|OUT']] += x
            if jade and row['jade'][j]: Z[r, col[f'jade{row["jade"][j]}|{key(g)}']] += 1
    return Z, names


def fit(rows, meta, measure, per_group):
    """OLS of one measure on matrix() and a constant per saved match: names, b, se, cov, n and the residual sd."""
    import numpy as np
    Z, names = matrix(rows, meta, per_group); y = np.array([r['m'][measure] for r in rows], float)
    ks = sorted({r['k'] for r in rows}); D = np.zeros((len(rows), len(ks))); D[np.arange(len(rows)), [ks.index(r['k']) for r in rows]] = 1
    M = np.hstack([Z, D])
    if len(rows) <= M.shape[1] or np.linalg.matrix_rank(M) < M.shape[1]:
        raise ValueError(f'{len(rows)} configurations are too few for the regression ({M.shape[1]} terms)')
    XtX = M.T @ M; b = np.linalg.solve(XtX, M.T @ y); e = y - M @ b; s2 = e @ e / (len(y) - M.shape[1])
    cov = np.linalg.inv(XtX) * s2; k = Z.shape[1]
    return {'names': names, 'b': b[:k].tolist(), 'se': np.sqrt(np.diag(cov))[:k].tolist(), 'cov': cov[:k, :k].tolist(), 'n': len(rows), 'sd': float(np.sqrt(s2))}


def differs(f, name_level):
    """Per outfield group, t of (its coefficient at one level, e.g. 'cond80') minus the inverse-variance-weighted mean
    of the five outfield groups' coefficients at that level (f from a per-group fit)."""
    import numpy as np
    idx = [f['names'].index(f'{name_level}|{g}') for g in OUTFIELD]; b = np.array(f['b'])[idx]; C = np.array(f['cov'])[np.ix_(idx, idx)]
    w = 1 / np.diag(C); w = w / w.sum(); out = {}
    for n, g in enumerate(OUTFIELD):
        c = -w.copy(); c[n] += 1; out[g] = float(c @ b / np.sqrt(c @ C @ c))
    return out


def minutes_by_level(rows):
    """Mean minutes of outfield starters at each condition level (sharpness 100) and each sharpness level (condition 100)."""
    res = {'cond': {}, 'sharp': {}}
    for r in rows:
        for j, g in enumerate(r['groups']):
            if g == 'GK': continue
            for kind, other in (('cond', 'sharp'), ('sharp', 'cond')):
                if r[other][j] == 100: res[kind].setdefault(r[kind][j], []).append(r['minutes'][j])
    return {kind: {L: (sum(v) / len(v), len(v)) for L, v in sorted(d.items(), reverse=True)} for kind, d in res.items()}


# ---- pilot ----
PROFILE = {15: 'condition', 16: 'sharpness', 17: 'secondary sharpness', 18: 'jadedness'}   # indices in a dumped player's profile


def dump_mismatches(cfg, xi, dumped, natural, side, fields, slots=None):
    """Compare the host's input dump of a configuration with what it should hold: each starter's levels and shifted
    attributes, substitutes at 100% and otherwise unchanged, the opponent exactly as saved. [] = applied correctly."""
    msgs, slot = [], {i: j for j, (i, _) in enumerate(xi)}
    for i, (got, nat) in enumerate(zip(dumped['teams'][side]['players'], natural['teams'][side]['players'])):
        want = list(nat['attributes'])
        if i in slot:
            j = slot[i]; g = xi[j][1]; who = f'slot {j}'; prof = {15: cfg['cond'][j] * 100, 16: cfg['sharp'][j] * 100, 17: cfg['sharp'][j] * 100}
            for label, a in fields:
                if g == 'GK' or label not in GK_ONLY: want[a] = min(100, max(5, want[a] + cfg['sign'][j] * STEP * 5))
            if slots and 'oth' in cfg and g != 'GK':
                for r in range(15):
                    if r not in slots[j]: want[r] = min(want[r], cfg['oth'][j])
            if slots and 'pos' in cfg and g != 'GK':
                for r in set(slots[j]): want[r] = cfg['pos'][j]
            if 'jade' in cfg: prof[18] = cfg['jade'][j]
        else:
            who = f'substitute {i}'; prof = {15: 10000, 16: 10000, 17: 10000, **({18: 0} if 'jade' in cfg else {})}
        msgs += [f'{who}: {PROFILE[k]} {got["profile"][k]}, expected {v}' for k, v in prof.items() if got['profile'][k] != v]
        msgs += [f'{who}: attribute {a} {x}, expected {w}' for a, (x, w) in enumerate(zip(got['attributes'], want)) if x != w]
    for i, (got, nat) in enumerate(zip(dumped['teams'][1 - side]['players'], natural['teams'][1 - side]['players'])):
        if got['attributes'] != nat['attributes'] or got['profile'] != nat['profile']: msgs.append(f'opponent player {i}: changed')
    return msgs


def differ_share(rows):
    """Of the configurations played on a control seed, the share whose score or xG differs from the unchanged replay."""
    control = {(r['cond'].split('|')[1], r['seed']): (r['score'], r['xg']) for r in rows if r['cond'].startswith('C|')}
    pairs = [(r['score'], r['xg']) != control[(r['cond'].split('|')[2], r['seed'])] for r in rows
             if r['cond'].startswith('P|') and (r['cond'].split('|')[2], r['seed']) in control]
    return sum(pairs) / len(pairs) if pairs else float('nan')


def host_dump(path, scenario, target):
    """The host's match-input dump of a saved match, with a scenario applied (None = as saved). Nothing is played."""
    import os, subprocess, desktop_platform
    env = dict(os.environ, FM27_ENGINE_ROOT=str(ROOT / 'private/engine'), FM27_GAME_ROOT=os.environ.get('FM27_GAME_ROOT') or str(desktop_platform.find_game_root()))
    cmd = [str(ROOT / 'private/engine/fm27_native/fm27_mac_host'), '--fixture', str(path), '--dump-input', str(target), '--inspect-fixture',
           '--output', str(target.with_suffix('.jsonl'))] + (['--scenario-file', str(scenario)] if scenario else [])
    subprocess.run(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    if not target.is_file(): raise SystemExit(f'The host did not dump {path} (see {target.with_suffix(".jsonl")})')
    return json.loads(target.read_text())


def rows_of(out):
    return [json.loads(l) for l in open(out / 'results.jsonl')] if (out / 'results.jsonl').exists() else []


def pilot(a):
    import overnight, study
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); design = json.loads((out / 'design.json').read_text())['configs']
    fields = [(label, aid) for aid, label in sorted(study.attribute_ids().values()) if label in set(meta['fields'])]
    d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = []
    for cfg in design[:3]:   # 1. the engine's input holds exactly the configuration
        m = meta['matches'][cfg['k']]
        # the reference is the match's control scenario: levelled (with --level) and at 100%, before the draw
        natural = host_dump(m['path'], out / 'bins' / f"control_{cfg['k']}.bin", d / f"control_{cfg['k']}.json")
        got = host_dump(m['path'], out / 'bins' / f"{cfg['c']}.bin", d / f"{cfg['c']}.json")
        bad += [f"configuration {cfg['c']}: {x}" for x in dump_mismatches(cfg, m['xi'], got, natural, m['side'], fields, m.get('slots'))]
    print(f'Input check (3 configurations): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    if meta.get('jadedness'):   # 1b. a jaded starter's sharpness after preparation is what Study 34 Part 1 measured
        import study34_sharpness_drop as SD
        kfit = json.loads((Path(a.kickoff_fit).resolve() / 'fit.json').read_text()); host = ROOT / 'private/engine/fm27_native/fm27_mac_host'
        env, kd, kbad, n = SD.host_env(host), out / 'kickoff_logs', [], 0; kd.mkdir(exist_ok=True)
        for cfg in [c for c in design if any(c['jade'])][:10]:
            m = meta['matches'][cfg['k']]
            status, events, lines = SD.prepare(host, m['path'], out / 'bins' / f"{cfg['c']}.bin", kd / f"{cfg['c']}.jsonl", env)
            if status != 'ok': kbad.append(f"configuration {cfg['c']}: host {status} ({[l[:120] for l in lines if 'mismatch' in l or 'host_exit' in l]})"); continue
            n += sum(1 for x in cfg['jade'] if x)
            kbad += [f"configuration {cfg['c']}: {x}" for x in SD.kickoff_mismatches(cfg, m['xi'], m['side'], events, kfit)]
        print(f'Kick-off check (10 configurations, {n} jaded starters): {len(kbad)} mismatches'); [print('  ', x) for x in kbad[:20]]
        bad += kbad
    jobs = json.loads((out / 'jobs_all.json').read_text())   # 2. play the pilot and the unchanged controls
    (out / 'jobs.json').write_text(json.dumps([j for j in jobs if j[1].startswith('C|') or int(j[1].split('|')[1]) < meta['pilot']]))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = rows_of(out); played = {int(r['cond'].split('|')[1]) for r in rows if r['cond'].startswith('P|')}
    done = len(played & set(range(meta['pilot']))) / meta['pilot']; share = differ_share(rows)
    print(f"Results for {done:.1%} of the {meta['pilot']} pilot configurations (need 98%)")
    print(f'Changed replays that differ from the unchanged one on the same seed: {share:.1%} (need 95%)')
    ok = not bad and done >= 0.98 and share >= 0.95 and not meta['problems']
    try:   # 3. the noise, and the error the full run will reach for one level of a two-player group
        prow = [r for r in load_rows(out) if r['c'] < meta['pilot']]
        f = fit(prow, meta, 'xPts', False); fg = fit(prow, meta, 'xPts', True); se = fg['se'][fg['names'].index('cond80|FB')]
        print(f"Noise: residual sd of expected points {f['sd']:.3f} per replay ({f['n']} replays). Condition 80 for one full "
              f"back: standard error {se:.3f} now, about {se * math.sqrt(f['n'] / meta['configs']):.3f} at {meta['configs']} configurations (target 0.02)")
    except ImportError: print('Noise estimate skipped: numpy is not installed')
    except ValueError as e: print(f'Noise estimate skipped: {e}')
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- report ----
def report(a):
    import numpy as np, league
    from collections import Counter
    from random_study import chi2_sf
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); rows = load_rows(out); G = a.season_games
    if not rows: raise SystemExit('No results yet.')
    f = {m: fit(rows, meta, m, False) for m in MEASURES}; fg = fit(rows, meta, 'xPts', True)
    def get(fit_, name): i = fit_['names'].index(name); return fit_['b'][i], fit_['se'][i]
    def cell(fit_, name, scale=1): b, se = get(fit_, name); return f'{b * scale:+.3f} ({b / se:+.1f})'
    venues = Counter((m['competition'].replace('_', ' '), 'home' if m['side'] == 0 else 'away') for m in meta['matches'])
    control = [league.xpts(r['xg'][meta['matches'][int(r['cond'][2:])]['side']], r['xg'][1 - meta['matches'][int(r['cond'][2:])]['side']])
               for r in rows_of(out) if r['cond'].startswith('C|')]
    L = [f"# {meta['title']}", '', f"{len(rows)} replays of {len(meta['matches'])} saved matches ({meta.get('fixtures', '?')} different fixtures: "
         + ', '.join(f'{n} {c} {v}' for (c, v), n in sorted(venues.items())) + '), one random configuration each. '
         + (f'Unchanged replays (all starters at 100%): {sum(control) / len(control):.2f} expected points per game ({len(control)} replays). ' if control else '')
         + f'Costs are for ONE starter at that level against 100%, per game, t in brackets; per season = × {G} games. '
         + 'A regression with a constant per saved match; the other starters are at random levels.', '']
    for kind, levels, title in (('cond', CONDITION, 'Outfield condition curve'), ('sharp', SHARPNESS, 'Outfield sharpness curve')):
        L += [f'## {title}', '', '| Level | Expected points | Per season | Points | xG difference |', '|---|---|---|---|---|']
        L += [f"| {v}% | {cell(f['xPts'], f'{kind}{v}|OUT')} | {get(f['xPts'], f'{kind}{v}|OUT')[0] * G:+.2f} | {cell(f['Pts'], f'{kind}{v}|OUT')} | "
              f"{cell(f['xGD'], f'{kind}{v}|OUT')} |" for v in levels] + ['']
    if meta.get('positions'):
        L += ['## Position familiarity curve', '', "One outfield starter's rating for the slot he plays (in and out of possession) "
              'against natural (20); 1-20 as the game shows it.', '', '| Rating | Expected points | Per season | Points | xG difference | '
              'Extra per attribute point |', '|---|---|---|---|---|---|']
        L += [f"| {v} | {cell(f['xPts'], f'pos{v}|OUT')} | {get(f['xPts'], f'pos{v}|OUT')[0] * G:+.2f} | {cell(f['Pts'], f'pos{v}|OUT')} | "
              f"{cell(f['xGD'], f'pos{v}|OUT')} | {cell(f['xPts'], f'attr×pos{v}|OUT')} |" for v in POSITION] + ['']
        flagged = [(g, v, t) for v in POSITION for g, t in differs(fg, f'pos{v}').items() if abs(t) >= 3]
        L += [f"- {g} at rating {v}: {cell(fg, f'pos{v}|{g}')} expected points, differs from the pooled curve with t {t:+.1f}"
              for g, v, t in flagged] or ['No position group differs from the pooled position curve at |t| ≥ 3.']
        L += ['']
    if meta.get('others'):
        drops = {L: [d for r in rows for j, d in enumerate(r.get('oth_drop', [])) if r['oth'][j] == L and r['groups'][j] != 'GK'] for L in OTHERS}
        low = meta.get('positions')
        L += ['## Positions around the slot', '', "One outfield starter's ratings for every position except the slots he plays, capped "
              '(never raised), against as saved; his slot rating is drawn separately. Mean fall: how much the cap lowered those ratings '
              'on average (in-game points).' + (f' Extra with a slot rating of {LOW_SLOT} or lower: what the cap adds for a player who '
              'is also out of position in his slot.' if low else ''), '',
              '| Cap | Expected points | Per season | Points | xG difference | Mean fall | ' + ('Extra, slot rating low | ' if low else '')
              + 'Extra per attribute point |', '|---|---|---|---|---|---|' + ('---|' if low else '') + '---|']
        L += [f"| {v} | {cell(f['xPts'], f'oth{v}|OUT')} | {get(f['xPts'], f'oth{v}|OUT')[0] * G:+.2f} | {cell(f['Pts'], f'oth{v}|OUT')} | "
              f"{cell(f['xGD'], f'oth{v}|OUT')} | {f'{sum(drops[v]) / len(drops[v]):.1f}' if drops[v] else '–'} | "
              + (f"{cell(f['xPts'], f'oth{v}×lowslot|OUT')} | " if low else '') + f"{cell(f['xPts'], f'attr×oth{v}|OUT')} |" for v in OTHERS]
        flagged = [(g, v, t) for v in OTHERS for g, t in differs(fg, f'oth{v}').items() if abs(t) >= 3]
        L += [''] + ([f"- {g} with other positions capped at {v}: {cell(fg, f'oth{v}|{g}')} expected points, differs from the pooled "
                      f'curve with t {t:+.1f}' for g, v, t in flagged] or ['No position group differs from the pooled curve at |t| ≥ 3.']) + ['']
    if meta.get('jadedness'):
        L += ['## Jadedness, one player', '', "One outfield starter's jadedness against 0 (rested; Study 32: no cost up to 400). "
              'Substitutes at 0.', '', '| Jadedness | Expected points | Per season | Points | xG difference | Extra per attribute point |',
              '|---|---|---|---|---|---|']
        L += [f"| {v} | {cell(f['xPts'], f'jade{v}|OUT')} | {get(f['xPts'], f'jade{v}|OUT')[0] * G:+.2f} | {cell(f['Pts'], f'jade{v}|OUT')} | "
              f"{cell(f['xGD'], f'jade{v}|OUT')} | {cell(f['xPts'], f'attr×jade{v}|OUT')} |" for v in JADED]
        flagged = [(g, v, t) for v in JADED for g, t in differs(fg, f'jade{v}').items() if abs(t) >= 3]
        L += [''] + ([f"- {g} at jadedness {v}: {cell(fg, f'jade{v}|{g}')} expected points, differs from the pooled curve with t {t:+.1f}"
                      for g, v, t in flagged] or ['No position group differs from the pooled jadedness curve at |t| ≥ 3.']) + ['']
    L += ['## Goalkeeper', '', 'Shot-stopping changes goals more than expected goals (Studies 17b and 21), so goals against matter here.', '',
          '| Level | Goals against | xG against | Expected points |', '|---|---|---|---|']
    for kind, levels, word in (('cond', CONDITION, 'condition'), ('sharp', SHARPNESS, 'sharpness')) + ((('jade', JADED, 'jadedness'),) if meta.get('jadedness') else ()):
        L += [f"| {word} {v}{'' if kind == 'jade' else '%'} | {cell(f['GA'], f'{kind}{v}|GK')} | {cell(f['xGA'], f'{kind}{v}|GK')} | {cell(f['xPts'], f'{kind}{v}|GK')} |" for v in levels]
    L += ['', '## Attribute value', '', 'Every attribute one in-game point higher, for one starter of that position.', '',
          '| Position | Expected points | Per season | xG difference |', '|---|---|---|---|']
    L += [f"| {g} | {cell(f['xPts'], f'attr|{g}')} | {get(f['xPts'], f'attr|{g}')[0] * G:+.2f} | {cell(f['xGD'], f'attr|{g}')} |" for g in GROUPS]
    idx = [i for i, n in enumerate(f['xPts']['names']) if n.startswith(('attr×cond', 'attr×sharp'))]
    b = np.array(f['xPts']['b'])[idx]; C = np.array(f['xPts']['cov'])[np.ix_(idx, idx)]; w = float(b @ np.linalg.solve(C, b))
    L += ['', '## Does the cost grow with quality?', '', 'Extra cost per in-game point of attribute for an outfield starter at that level, in '
          'expected points. Negative: a better player loses more when tired or unsharp (what a factor multiplying the rating assumes); '
          'zero: the cost is the same for every player.', '', '| Level | Condition | Sharpness |', '|---|---|---|']
    for vc, vs in zip(CONDITION, SHARPNESS): L.append(f"| {vc}% / {vs}% | {cell(f['xPts'], f'attr×cond{vc}|OUT')} | {cell(f['xPts'], f'attr×sharp{vs}|OUT')} |")
    L += ['', f'All ten together: chi-square {w:.1f} on 10 df, p {chi2_sf(w, 10):.3f}.', '', '## Per-position curves', '']
    flagged = [(g, kind, v, t) for kind, levels in (('cond', CONDITION), ('sharp', SHARPNESS)) for v in levels
               for g, t in differs(fg, f'{kind}{v}').items() if abs(t) >= 3]
    L += [f"- {g} at {'condition' if kind == 'cond' else 'sharpness'} {v}%: {cell(fg, f'{kind}{v}|{g}')} expected points, differs from the pooled "
          f'outfield curve with t {t:+.1f}' for g, kind, v, t in flagged] or ['No position differs from the pooled curve at |t| ≥ 3.']
    mins = minutes_by_level(rows); lv = sorted(set(mins['cond']) | set(mins['sharp']), reverse=True)
    fm = lambda d, v: f'{d[v][0]:.1f} ({d[v][1]})' if v in d else ''
    L += ['', '## Minutes', '', 'Mean minutes played by outfield starters at each level (the other factor at 100%); fewer minutes at low '
          'levels means the assistant substitutes them sooner, which hides part of the cost.', '', '| Level | Condition | Sharpness |', '|---|---|---|']
    L += [f"| {v}% | {fm(mins['cond'], v)} | {fm(mins['sharp'], v)} |" for v in lv]
    L += ['', '## For Part B', '', "Eleven times one player's cost (ten outfield players and the goalkeeper), against all starters and "
          'substitutes at 100% with the assistant managing. `scripts/study.py` `start:condition=…` / `start:sharpness=…` is not quite the '
          'same comparison: it also changes the substitutes, and its reference is the saved match at its saved levels (usually a '
          'little below 100%) with the saved in-match management. Expect its costs to be smaller by roughly the cost of the '
          'saved levels; a like-for-like check needs a whole-squad condition against the 100% baseline.', '','| Whole squad at | Points per game | xG difference | Expected points |', '|---|---|---|---|']
    def eleven(fit_, name):
        i, j = fit_['names'].index(f'{name}|OUT'), fit_['names'].index(f'{name}|GK'); C = np.array(fit_['cov'])
        v = 10 * fit_['b'][i] + fit_['b'][j]; se = math.sqrt(100 * C[i, i] + C[j, j] + 20 * C[i, j]); return f'{v:+.3f} ({v / se:+.1f})'
    L += [f"| {word} {v}% | {eleven(f['Pts'], f'{kind}{v}')} | {eleven(f['xGD'], f'{kind}{v}')} | {eleven(f['xPts'], f'{kind}{v}')} |"
          for kind, v, word in (('cond', 90, 'condition'), ('cond', 80, 'condition'), ('sharp', 75, 'sharpness'), ('sharp', 50, 'sharpness'))]
    (out / 'analysis.json').write_text(json.dumps({'pooled': f, 'per_group_xPts': fg, 'minutes': mins}))
    text = '\n'.join(L) + '\n'; (out / 'report.md').write_text(text); print(text)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--team', action='append', required=True, help='your club (repeatable)')
    b.add_argument('--level', type=int, choices=range(1, 21), metavar='1-20', help='every attribute of every player of both sides at this value first')
    b.add_argument('--tactic', help='your side plays this instead of the saved tactic: preset:STYLE or FILE.fmf (XI picked by position)')
    b.add_argument('--familiarity', type=int, choices=range(0, 101), metavar='0-100', help='tactical familiarity held at this level for both sides')
    b.add_argument('--exclude', action='append', default=[], help='leave out matches whose path contains this text (repeatable)')
    b.add_argument('--positions', action='store_true', help="also draw each outfield starter's rating for the slot he plays (20 or one of POSITION)")
    b.add_argument('--others', action='store_true', help="also cap each outfield starter's other position ratings (none or one of OTHERS)")
    b.add_argument('--jadedness', action='store_true', help="also draw each starter's jadedness (0 or one of JADED); substitutes at 0")
    b.add_argument('--configs', type=int, default=15000); b.add_argument('--pilot', type=int, default=2000); b.add_argument('--seed', type=int, default=31)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    pl.add_argument('--kickoff-fit', default=str(ROOT / 'runs/study34-part1'), help="with --jadedness: Study 34 Part 1's folder (fit.json)")
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out'); t.add_argument('--season-games', type=int, default=46)
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__':
    main()
