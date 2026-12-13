"""Study 35: what a player out of position really costs, counting the positions around his slot. The lineup app's design:
fm26-lineup-optimizer docs/superpowers/specs/2026-12-01-fm27-position-familiarity-neighbours-lab-study-design.md.

Part A (with Part C): in each replay every outfield starter of your team gets, independently, a rating for the slot he
plays (20 half the time, otherwise 15, 10, 5 or 1; a starter whose in- and out-of-possession positions differ gets each of
the two drawn on its own: 20 half the time, otherwise 10 or 1), his ratings for the positions next to his slot set
together (as saved two fifths of the time, otherwise 20, 10 or 1) and his ratings for every other outfield position set
together (the same levels); every starter's attributes +3, 0 or -3 (a quarter, a half, a quarter).
Part B: both slot ratings at 20; each of his other outfield ratings 20 or 1 on its own (one half each).
Part D: two starters exchange slots, each keeping his saved ratings, against the unchanged match on the same seeds.

Every player of both sides is first levelled (--level, 12 in the design) so that only position ratings differ; your
squad starts at 100% condition and sharpness; the assistant manages. The goalkeeper's ratings are never changed, nor
rating id 1 (a position FM27 does not use; 1 for every player). "Next to" is the design's table: the same strip one line
away or the same line one strip away, on the grid of lines (D; WB/DM; M; AM; ST) and strips (left, centre, right).

  P=port/validation/study35_position_neighbours.py
  .venv/bin/python $P build runs/s35a --part A --team "Your Club" [--team "Another Club"] [--exclude Friendly] [--level 12]
        [--configs 15000] [--pilot 2000] [--seed 35]
  .venv/bin/python $P build runs/s35b --part B ... [--configs 10000]
  .venv/bin/python $P build runs/s35d --part D ... [--seeds 125]     # seeds per match for the unchanged match and each swap
  .venv/bin/python $P pilot runs/s35a [--workers 6]     # A and B: input check, the pilot, noise; must print PILOT PASS
  .venv/bin/python $P run runs/s35a [--workers 6]       # resumable
  .venv/bin/python $P report runs/s35a                  # Part D: --rule runs/s35a predicts each swap from Part A's fit

Results stay in the study folder under the git-ignored runs/.
"""
import argparse, copy, json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ('scripts', 'src', 'port/validation'): sys.path.insert(0, str(ROOT / p))
import study31_player_condition as S31
from random_study import GROUP_OF

OUTFIELD_IDS = tuple(range(2, 15))          # position-rating ids of the outfield positions (0 goalkeeper, 1 unused)
CODE = {2: 'DL', 3: 'DC', 4: 'DR', 5: 'DM', 6: 'ML', 7: 'MC', 8: 'MR', 9: 'AML', 10: 'AMC', 11: 'AMR', 12: 'ST', 13: 'WBL', 14: 'WBR'}
GRID = {2: (0, -1), 3: (0, 0), 4: (0, 1), 13: (1, -1), 5: (1, 0), 14: (1, 1), 6: (2, -1), 7: (2, 0), 8: (2, 1),
        9: (3, -1), 10: (3, 0), 11: (3, 1), 12: (4, 0)}   # (line, strip): line 0 defence ... 4 striker; strip -1 left, 0 centre, 1 right
SLOT_LEVELS = (15, 10, 5, 1)                # the slot's rating (20 = natural)
SPLIT_LEVELS = (10, 1)                      # each of the two ratings of a starter whose positions differ (Part C)
AROUND = (20, 10, 1)                        # next-to and other ratings, set together; SAVED = as saved
SAVED = 0
LOW = 10                                    # a level at or below this counts as low for the interactions
RELATIONS = ('beside', 'ahead', 'behind', 'diagonal', 'far', 'other flank')
SWAPS = ('FB-W', 'CB-M', 'MC-AM', 'W-ST')
OUTFIELD = ('FB', 'CB', 'DM', 'AM', 'ST')
GROUPS = ('GK',) + OUTFIELD
MEASURES = ('xPts', 'Pts', 'xGD', 'xGF', 'xGA', 'Poss', 'PassPct')
APP_RATE = 0.105                            # the app's factor = 1 - 0.105 E (design section 7, its own rating profile)


# ---- the table and relations ----
def steps(p, q): return abs(GRID[q][0] - GRID[p][0]) + abs(GRID[q][1] - GRID[p][1])


def next_to(r): return {q for q in OUTFIELD_IDS if q != r and steps(r, q) == 1}


def rating_groups(slot_ids):
    """(slot ids, next-to ids, other ids) for a starter playing the slots slot_ids (in and out of possession)."""
    slot = set(slot_ids); nxt = set().union(*(next_to(s) for s in slot)) - slot
    return slot, nxt, set(OUTFIELD_IDS) - slot - nxt


def relation(p, q):
    """How position q stands to slot p: beside (same line, one strip), ahead or behind (same strip, one line), diagonal,
    other flank (left against right), far (anything else)."""
    (lp, sp), (lq, sq) = GRID[p], GRID[q]; dl, ds = lq - lp, sq - sp
    if sp * sq == -1: return 'other flank'
    if dl == 0 and abs(ds) == 1: return 'beside'
    if ds == 0 and dl in (1, -1): return 'ahead' if dl == 1 else 'behind'
    if abs(dl) == 1 and abs(ds) == 1: return 'diagonal'
    return 'far'


def relation_to_slots(slot_ids, q):
    """The relation of q to the nearer of a starter's slots (the in-possession one on a tie)."""
    return relation(min(slot_ids, key=lambda s: steps(s, q)), q)


# ---- Part A ----
def draw_a(rng, slots):
    """One configuration: per starter slot (or ip and oop when his two positions differ), next, other (SAVED or a level)
    and an attribute sign; None for the goalkeeper's ratings."""
    d = {'slot': [], 'ip': [], 'oop': [], 'next': [], 'other': []}
    for ip, op in slots:
        if ip == 0:
            for k in d: d[k].append(None)
            continue
        if ip != op:
            d['slot'].append(None); d['ip'].append(20 if rng.random() < 0.5 else rng.choice(SPLIT_LEVELS))
            d['oop'].append(20 if rng.random() < 0.5 else rng.choice(SPLIT_LEVELS))
        else:
            d['slot'].append(20 if rng.random() < 0.5 else rng.choice(SLOT_LEVELS)); d['ip'].append(None); d['oop'].append(None)
        for k in ('next', 'other'): d[k].append(SAVED if rng.random() < 0.4 else rng.choice(AROUND))
    d['sign'] = [rng.choice((-1, 0, 0, 1)) for _ in slots]
    return d


def edit_ratings_a(attrs, cfg, j, slot_ids):
    """Write starter j's drawn ratings into his attribute list (in place)."""
    ip, op = slot_ids
    if ip == 0: return
    slot, nxt, other = rating_groups(slot_ids)
    for key, ids in (('next', nxt), ('other', other)):
        if cfg[key][j] != SAVED:
            for r in ids: attrs[r] = cfg[key][j]
    if ip != op: attrs[ip], attrs[op] = cfg['ip'][j], cfg['oop'][j]
    else: attrs[ip] = cfg['slot'][j]


def common(base, side, xi, sign, fields):
    """Study 31's edit with every starter and substitute at 100%: the assistant manages, attributes shifted by sign."""
    n = len(xi); return S31.apply_config(base, side, xi, {'cond': [100] * n, 'sharp': [100] * n, 'sign': sign}, fields)


def apply_a(base, side, xi, slots, cfg, fields):
    s, shifts = common(base, side, xi, cfg['sign'], fields); t = s['teams'][side]
    for j, (i, _) in enumerate(xi): edit_ratings_a(t['players'][i]['attributes'], cfg, j, slots[j])
    return s, shifts


def saved_means(team, xi, slots):
    """Per starter [mean saved next-to rating, mean saved other rating]; None for the goalkeeper."""
    out = []
    for (i, _), sl in zip(xi, slots):
        if sl[0] == 0: out.append(None); continue
        _, nxt, other = rating_groups(sl); a = team['players'][i]['attributes']
        out.append([sum(a[r] for r in nxt) / len(nxt), sum(a[r] for r in other) / len(other)])
    return out


def slot_low(d, j):
    if d['slot'][j] is not None: return d['slot'][j] <= LOW
    return min(d['ip'][j], d['oop'][j]) <= LOW


def around_low(level, saved_mean): return level in (10, 1) or (level == SAVED and saved_mean <= LOW)


# ---- Part B ----
def draw_b(rng, slots):
    """Per outfield starter the list of his other outfield rating ids set to 1 (the rest of them 20); slots at 20."""
    low = []
    for sl in slots:
        if sl[0] == 0: low.append(None); continue
        low.append([r for r in OUTFIELD_IDS if r not in sl and rng.random() < 0.5])
    return {'low': low, 'sign': [rng.choice((-1, 0, 0, 1)) for _ in slots]}


def edit_ratings_b(attrs, cfg, j, slot_ids):
    if slot_ids[0] == 0: return
    for r in OUTFIELD_IDS: attrs[r] = 1 if r in cfg['low'][j] else 20   # slots are never in low


def apply_b(base, side, xi, slots, cfg, fields):
    s, shifts = common(base, side, xi, cfg['sign'], fields); t = s['teams'][side]
    for j, (i, _) in enumerate(xi): edit_ratings_b(t['players'][i]['attributes'], cfg, j, slots[j])
    return s, shifts


# ---- Part D ----
def find_pairs(slots):
    """Lineup places (j1, j2) of each swap the XI allows, by in-possession position (and out-of-possession for the
    midfielder): full back and the winger on his flank, centre back and a DM/MC, a DM/MC and an attacking midfielder
    (AMC first), a winger and a striker. Missing swaps are left out."""
    ipos = [s[0] for s in slots]; first = lambda ids, skip=(): next((j for j, r in enumerate(ipos) if r in ids and j not in skip), None)
    out = {}
    for fb, w in (((2, 13), (6, 9)), ((4, 14), (8, 11))):
        a, b = first(fb), first(w)
        if a is not None and b is not None: out['FB-W'] = (a, b); break
    m = next((j for j, s in enumerate(slots) if s[0] in (5, 7)), None); cb = first((3,))
    if cb is not None and m is not None: out['CB-M'] = (cb, m)
    am = first((10,)) if first((10,)) is not None else first((9, 11))
    if m is not None and am is not None: out['MC-AM'] = (m, am)
    w, st = first((9, 11, 6, 8)), first((12,))
    if w is not None and st is not None: out['W-ST'] = (w, st)
    return out


SWAPPED = tuple(range(15)) + (39, 40)   # what --level leaves apart: the position ratings and the feet


def swap(base, side, pair):
    """A copy of the scenario in which the starters in lineup places pair exchange slots: each gets the other's position
    ratings and feet, which is all that tells two levelled players apart. Exchanging lineup places does not do it: the
    host reorders the roster but the engine keeps each player where he was (a striker put in goal conceded no more)."""
    s = copy.deepcopy(base); t = s['teams'][side]; pa, pb = (t['players'][t['lineup'][j]]['attributes'] for j in pair)
    for j in SWAPPED: pa[j], pb[j] = pb[j], pa[j]
    return s


def interp(value, points):
    """Weights on coefficient names for a rating between measured levels: points = [(rating, name)] from 20 (name None:
    the baseline) down to the lowest level; straight lines between them."""
    w = {}
    for (hi, nh), (lo, nl) in zip(points, points[1:]):
        if lo <= value <= hi:
            x = (hi - value) / (hi - lo)
            for name, v in ((nh, 1 - x), (nl, x)):
                if name and v: w[name] = w.get(name, 0) + v
            return w
    return {points[-1][1]: 1.0} if value < points[-1][0] else {}


def rule_weights(ratings, slot_ids):
    """Part A's rule for one outfield starter with these fifteen position ratings in this slot, as weights on Part A's
    coefficients (their weighted sum is his cost against natural everywhere): the slot rating (or each of the two for a
    split slot) and the means of his next-to and other ratings, each between the measured levels; the interaction when
    a low slot rating comes with a low next-to mean."""
    ip, op = slot_ids; _, nxt, other = rating_groups(slot_ids); w = {}
    def add(d):
        for k, v in d.items(): w[k] = w.get(k, 0) + v
    if ip != op:
        for p, r in (('ip', ip), ('oop', op)): add(interp(ratings[r], [(20, None), (10, f'{p}10'), (1, f'{p}1')]))
        low = min(ratings[ip], ratings[op]) <= LOW
    else:
        add(interp(ratings[ip], [(20, None)] + [(L, f'slot{L}') for L in SLOT_LEVELS])); low = ratings[ip] <= LOW
    means = [sum(ratings[r] for r in ids) / len(ids) for ids in (nxt, other)]
    for k, m in zip(('next', 'other'), means): add(interp(m, [(20, None), (10, f'{k}10'), (1, f'{k}1')]))
    if low and means[0] <= LOW: add({'slotlow×nextlow': 1.0})
    if low and means[1] <= LOW: add({'slotlow×otherlow': 1.0})
    return w


def swap_weights(ratings, slots, pair):
    """The predicted change when the starters in lineup places pair exchange slots: each player's rule in the other's
    slot minus his rule in his own (weights on Part A's coefficients)."""
    a, b = pair; w = {}
    for player, new, old in ((a, slots[b], slots[a]), (b, slots[a], slots[b])):
        for k, v in rule_weights(ratings[player], new).items(): w[k] = w.get(k, 0) + v
        for k, v in rule_weights(ratings[player], old).items(): w[k] = w.get(k, 0) - v
    return w


# ---- build ----
def build(a):
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    import exec_real, study, neutral_study as ns
    found = {}
    for team in a.team:
        for m in exec_real.matches(team.replace(' ', '_')):
            if not any(x in m[1] for x in a.exclude): found.setdefault(m[1], m)
    found = sorted(found.values(), key=lambda m: m[1])
    if not found: raise SystemExit(f'No saved matches of {", ".join(a.team)} (after --exclude)')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    matches, bases, ids = [], [], S31.level_ids() if a.level else []
    for name, path, side in found:
        b = A.validate_scenario(A.SAVED_MATCHES.open(path).default)
        if a.level: b = A.validate_scenario(S31.apply_level(b, ids, a.level))
        st = ns.starters(b['teams'][side]); xi = [(i, GROUP_OF[ns.position_group(ip)]) for i, ip, _ in st]
        slots = [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st]
        matches.append({'name': name, 'path': str(Path(path).resolve()), 'side': side, 'competition': Path(path).parent.name, 'xi': xi,
                        'slots': slots, 'saved': saved_means(b['teams'][side], xi, slots)})
        bases.append(b)
    nfix = S31.fixtures(matches)
    for m in matches: print(f"  {m['competition']}: {m['name']}  split starters: {sum(1 for s in m['slots'] if s[0] != s[1])}")
    print(f'{len(matches)} saved matches, {nfix} different fixtures')
    fields = S31.attribute_fields(); rng = random.Random(a.seed); M = len(matches); configs, jobs, problems = [], [], []
    for k, m in enumerate(matches):   # the unchanged match (levelled, 100%, assistant): control for the pilot and Part D
        s, _ = common(bases[k], m['side'], m['xi'], [0] * len(m['xi']), fields)
        f = bins / f'control_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
        jobs.append(['P', f'C|{k}', m['path'], str(f), {}, a.seeds if a.part == 'D' else S31.CONTROL_SEEDS])
    if a.part == 'D':
        for k, m in enumerate(matches):
            m['pairs'] = find_pairs(m['slots']); m['ratings'] = [bases[k]['teams'][m['side']]['players'][i]['attributes'][:15] for i, _ in m['xi']]
            for name, pair in m['pairs'].items():
                s, _ = common(swap(bases[k], m['side'], pair), m['side'], m['xi'], [0] * len(m['xi']), fields)
                f = bins / f'{name}_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
                jobs.append(['P', f'D|{name}|{k}', m['path'], str(f), {}, a.seeds])
            print(f"  match {k}: swaps {', '.join(f'{n} {CODE.get(m['slots'][p][0])}-{CODE.get(m['slots'][q][0])}' for n, (p, q) in m['pairs'].items())}")
    else:
        drawf, applyf = (draw_a, apply_a) if a.part == 'A' else (draw_b, apply_b)
        for c in range(a.configs):
            k = c % M; m = matches[k]; d = drawf(rng, m['slots'])
            s, shift = applyf(bases[k], m['side'], m['xi'], m['slots'], d, fields); v = A.validate_scenario(s)
            if c < 50:
                for i in range(len(s['teams'][m['side']]['players'])):
                    if s['teams'][m['side']]['players'][i]['attributes'] != v['teams'][m['side']]['players'][i]['attributes']:
                        problems.append(f'configuration {c}, roster index {i}: the validator changed the edited values')
            f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(v)); seed = c // M + 1
            configs.append({'c': c, 'k': k, 'seed': seed, **d, 'shift': [round(x, 4) for x in shift]})
            jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, seed])
            if c and c % 2000 == 0: print(f'built {c} of {a.configs}', flush=True)
    (out / 'design.json').write_text(json.dumps({'configs': configs}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    title = {'A': 'Study 35 Part A: slot, next-to and other position ratings at random (Part C: the two positions of split starters)',
             'B': 'Study 35 Part B: each other position rating at random', 'D': 'Study 35 Part D: two starters exchange slots'}[a.part]
    title += f', every player of both sides at {a.level}' if a.level else ''
    meta = {'title': title, 'part': a.part, 'team': a.team, 'level': a.level, 'matches': matches, 'fixtures': nfix, 'seed': a.seed,
            'configs': a.configs if a.part != 'D' else 0, 'pilot': min(a.pilot, a.configs) if a.part != 'D' else 0, 'seeds': a.seeds,
            'control_seeds': a.seeds if a.part == 'D' else S31.CONTROL_SEEDS, 'fields': [label for label, _ in fields], 'problems': problems}
    (out / 'meta.json').write_text(json.dumps(meta, indent=1))
    print(f'{len(jobs)} jobs; {len(problems)} validator problems')
    for p in problems[:10]: print('  PROBLEM', p)


# ---- pilot ----
def mismatches(cfg, xi, slots, got, natural, side, fields, edit):
    """Compare the host's input dump with what the configuration should give: each starter's shifted attributes and
    edited ratings, everyone at 100%, the opponent as saved. [] = applied correctly."""
    msgs, place = [], {i: j for j, (i, _) in enumerate(xi)}
    for i, (g, nat) in enumerate(zip(got['teams'][side]['players'], natural['teams'][side]['players'])):
        want = list(nat['attributes'])
        if i in place:
            j = place[i]; who = f'slot {j}'
            for label, aid in fields:
                if xi[j][1] == 'GK' or label not in S31.GK_ONLY: want[aid] = min(100, max(5, max(5, want[aid]) + cfg['sign'][j] * S31.STEP * 5))
            edit(want, cfg, j, slots[j])
        else: who = f'substitute {i}'
        msgs += [f'{who}: {S31.PROFILE[k]} {g["profile"][k]}, expected 10000' for k in (15, 16, 17) if g['profile'][k] != 10000]
        msgs += [f'{who}: attribute {aid} {x}, expected {w}' for aid, (x, w) in enumerate(zip(g['attributes'], want)) if x != w]
    for i, (g, nat) in enumerate(zip(got['teams'][1 - side]['players'], natural['teams'][1 - side]['players'])):
        if g['attributes'] != nat['attributes'] or g['profile'] != nat['profile']: msgs.append(f'opponent player {i}: changed')
    return msgs


def dump_mismatches_a(cfg, xi, slots, got, natural, side, fields): return mismatches(cfg, xi, slots, got, natural, side, fields, edit_ratings_a)
def dump_mismatches_b(cfg, xi, slots, got, natural, side, fields): return mismatches(cfg, xi, slots, got, natural, side, fields, edit_ratings_b)


def pilot(a):
    import overnight, study
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text())
    if meta['part'] == 'D': raise SystemExit('Part D has no pilot: run it (the unchanged match and the swaps on the same seeds)')
    design = json.loads((out / 'design.json').read_text())['configs']
    fields = [(label, aid) for aid, label in sorted(study.attribute_ids().values()) if label in set(meta['fields'])]
    check = dump_mismatches_a if meta['part'] == 'A' else dump_mismatches_b
    d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = []
    for cfg in design[:3]:
        m = meta['matches'][cfg['k']]
        natural = S31.host_dump(m['path'], out / 'bins' / f"control_{cfg['k']}.bin", d / f"control_{cfg['k']}.json")
        got = S31.host_dump(m['path'], out / 'bins' / f"{cfg['c']}.bin", d / f"{cfg['c']}.json")
        bad += [f"configuration {cfg['c']}: {x}" for x in check(cfg, m['xi'], m['slots'], got, natural, m['side'], fields)]
    print(f'Input check (3 configurations): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    jobs = json.loads((out / 'jobs_all.json').read_text())
    (out / 'jobs.json').write_text(json.dumps([j for j in jobs if j[1].startswith('C|') or int(j[1].split('|')[1]) < meta['pilot']]))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = S31.rows_of(out); played = {int(r['cond'].split('|')[1]) for r in rows if r['cond'].startswith('P|')}
    done = len(played & set(range(meta['pilot']))) / meta['pilot']; share = S31.differ_share(rows)
    print(f"Results for {done:.1%} of the {meta['pilot']} pilot configurations (need 98%)")
    print(f'Changed replays that differ from the unchanged one on the same seed: {share:.1%} (need 95%)')
    ok = not bad and done >= 0.98 and share >= 0.95 and not meta['problems']
    if meta['part'] == 'A':
        try:
            prow = [r for r in load_rows(out) if r['c'] < meta['pilot']]; f = fit_a(prow, 'xPts', False); se = f['se'][f['names'].index('next10')]
            print(f"Noise: residual sd {f['sd']:.3f} xPts per replay ({f['n']} replays). Next-to at 10: standard error {se:.3f} now, "
                  f"about {se * math.sqrt(f['n'] / meta['configs']):.3f} at {meta['configs']} configurations (design: 0.004-0.005)")
        except (ImportError, ValueError) as e: print(f'Noise estimate skipped: {e}')
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- analysis ----
def measures(r, me):
    import league
    o = 1 - me; gf, ga = r['score'][me], r['score'][o]
    return {'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'Pts': 3 if gf > ga else 1 if gf == ga else 0, 'xGD': r['xg'][me] - r['xg'][o],
            'xGF': r['xg'][me], 'xGA': r['xg'][o], 'Poss': r['possession'][me] * 100,
            'PassPct': 100 * r['completed_passes'][me] / r['passes'][me] if r['passes'][me] else 0.0}


def load_rows(out):
    out = Path(out); meta = json.loads((out / 'meta.json').read_text())
    design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}; rows = []
    for r in S31.rows_of(out):
        if not r['cond'].startswith('P|'): continue
        c, k = map(int, r['cond'].split('|')[1:]); m = meta['matches'][k]
        rows.append({**design[c], 'groups': [g for _, g in m['xi']], 'saved': m['saved'], 'slots': m['slots'], 'm': measures(r, m['side']),
                     'minutes': S31.starter_minutes(r, m['side'], m['xi'])})
    return rows


def matrix_a(rows, per_group):
    """Part A's regressors. Pooled over outfield starters: slot levels, ip/oop levels (split starters), next-to and
    other levels against 20 (and as saved: a term and the shortfall 20 - his saved mean), the interactions of a low slot
    with low next-to and low other ratings; attribute shift per group. per_group: slot, next and other levels per group."""
    import numpy as np
    gs = OUTFIELD if per_group else ('OUT',); key = lambda g: f'|{g}' if per_group else ''
    names = ([f'slot{L}{key(G)}' for L in SLOT_LEVELS for G in gs] + [f'{p}{L}' for p in ('ip', 'oop') for L in SPLIT_LEVELS]
             + [f'{k}{L}{key(G)}' for k in ('next', 'other') for L in (10, 1, 'S') for G in gs] + ['nextS_short', 'otherS_short']
             + ['slotlow×nextlow', 'slotlow×otherlow'] + [f'attr|{G}' for G in GROUPS])
    col = {n: i for i, n in enumerate(names)}; Z = np.zeros((len(rows), len(names)))
    for r, row in enumerate(rows):
        for j, g in enumerate(row['groups']):
            Z[r, col[f'attr|{g}']] += row['shift'][j]
            if g == 'GK': continue
            G = key(g) if per_group else ''
            if row['slot'][j] is not None and row['slot'][j] != 20: Z[r, col[f"slot{row['slot'][j]}{G}"]] += 1
            for p in ('ip', 'oop'):
                if row[p][j] not in (None, 20): Z[r, col[f'{p}{row[p][j]}']] += 1
            for n, (k, L) in enumerate((('next', row['next'][j]), ('other', row['other'][j]))):
                if L == SAVED: Z[r, col[f'{k}S{G}']] += 1; Z[r, col[f'{k}S_short']] += 20 - row['saved'][j][n]
                elif L != 20: Z[r, col[f'{k}{L}{G}']] += 1
            if slot_low(row, j):
                Z[r, col['slotlow×nextlow']] += around_low(row['next'][j], row['saved'][j][0])
                Z[r, col['slotlow×otherlow']] += around_low(row['other'][j], row['saved'][j][1])
    return drop_empty(Z, names)


def drop_empty(Z, names):
    """Leave out columns no replay uses (a level a position group never gets, e.g. the slot level of a group whose
    starters all play two positions)."""
    keep = [i for i in range(Z.shape[1]) if Z[:, i].any()]
    return Z[:, keep], [names[i] for i in keep]


def ols(Z, names, rows, measure):
    import numpy as np
    y = np.array([r['m'][measure] for r in rows], float)
    ks = sorted({r['k'] for r in rows}); D = np.zeros((len(rows), len(ks))); D[np.arange(len(rows)), [ks.index(r['k']) for r in rows]] = 1
    M = np.hstack([Z, D])
    if len(rows) <= M.shape[1] or np.linalg.matrix_rank(M) < M.shape[1]:
        raise ValueError(f'{len(rows)} configurations are too few for the regression ({M.shape[1]} terms)')
    XtX = M.T @ M; b = np.linalg.solve(XtX, M.T @ y); e = y - M @ b; s2 = e @ e / (len(y) - M.shape[1])
    cov = np.linalg.inv(XtX) * s2; k = Z.shape[1]
    return {'names': names, 'b': b[:k].tolist(), 'se': np.sqrt(np.diag(cov))[:k].tolist(), 'cov': cov[:k, :k].tolist(), 'n': len(rows), 'sd': float(np.sqrt(s2))}


def fit_a(rows, measure, per_group):
    Z, names = matrix_a(rows, per_group); return ols(Z, names, rows, measure)


def matrix_b(rows):
    """Part B: per relation the number of an outfield starter's other ratings at 1, summed over starters; attribute shift."""
    import numpy as np
    names = list(RELATIONS) + [f'attr|{G}' for G in GROUPS]; col = {n: i for i, n in enumerate(names)}; Z = np.zeros((len(rows), len(names)))
    for r, row in enumerate(rows):
        for j, g in enumerate(row['groups']):
            Z[r, col[f'attr|{g}']] += row['shift'][j]
            if g != 'GK':
                for q in row['low'][j]: Z[r, col[relation_to_slots(row['slots'][j], q)]] += 1
    return drop_empty(Z, names)


def lin(f, weights):
    """A linear combination of a fit's coefficients {name: weight}: (value, standard error)."""
    import numpy as np
    idx = [f['names'].index(n) for n in weights]; w = np.array(list(weights.values()), float)
    b = np.array(f['b'])[idx]; C = np.array(f['cov'])[np.ix_(idx, idx)]
    return float(w @ b), float(math.sqrt(w @ C @ w))


def attr_value(f, rows):
    """The value of one point on every attribute of an outfield starter, weighted by the starting XIs' position mix."""
    from collections import Counter
    mix = Counter(g for r in rows for g in r['groups'] if g != 'GK'); n = sum(mix.values())
    return lin(f, {f'attr|{g}': mix[g] / n for g in OUTFIELD})


def differs(f, base):
    import numpy as np
    gs = [g for g in OUTFIELD if f'{base}|{g}' in f['names']]
    if len(gs) < 2: return {}
    idx = [f['names'].index(f'{base}|{g}') for g in gs]; b = np.array(f['b'])[idx]; C = np.array(f['cov'])[np.ix_(idx, idx)]
    w = 1 / np.diag(C); w = w / w.sum(); out = {}
    for n, g in enumerate(gs):
        c = -w.copy(); c[n] += 1; out[g] = float(c @ b / math.sqrt(c @ C @ c))
    return out


def report(a):
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text())
    text = {'A': report_a, 'B': report_b, 'D': report_d}[meta['part']](out, meta, a)
    (out / 'report.md').write_text(text); print(text)


def header(meta, n, what):
    from collections import Counter
    venues = Counter((m['competition'].replace('_', ' '), 'home' if m['side'] == 0 else 'away') for m in meta['matches'])
    return [f"# {meta['title']}", '', f"{n} replays of {len(meta['matches'])} saved matches ({meta.get('fixtures', '?')} different fixtures: "
            + ', '.join(f'{k} {c} {v}' for (c, v), k in sorted(venues.items())) + f'). {what}', '']


def report_a(out, meta, a):
    rows = load_rows(out)
    if not rows: raise SystemExit('No results yet.')
    G = a.season_games; f = {m: fit_a(rows, m, False) for m in MEASURES}; fg = fit_a(rows, 'xPts', True)
    av, av_se = attr_value(f['xPts'], rows)
    def cell(fit_, name, scale=1): i = fit_['names'].index(name); b, se = fit_['b'][i], fit_['se'][i]; return f'{b * scale:+.3f} ({b / se:+.1f})'
    def ecell(v, se): return f'{-v / av:.2f} ({se / abs(av):.2f})'
    def fac(v): return f'{1 - APP_RATE * (-v / av):.2f}'
    def row(name, label):
        i = f['xPts']['names'].index(name); b, se = f['xPts']['b'][i], f['xPts']['se'][i]
        return (f"| {label} | {cell(f['xPts'], name)} | {b * G:+.2f} | {cell(f['xGD'], name)} | {cell(f['Poss'], name)} | "
                f"{cell(f['PassPct'], name)} | {ecell(b, se)} | {fac(b)} |")
    head = ['| Level | Expected points | Per season | xG difference | Possession (pp) | Pass completion (pp) | E (SE) | App factor |',
            '|---|---|---|---|---|---|---|---|']
    L = header(meta, len(rows), 'Costs are for ONE outfield starter against 20 (natural), per game, t in brackets; per season = '
               f'× {G}. E = cost in attribute points (÷ {av:.4f}, SE {av_se:.4f}, the value of one point on every attribute of an '
               f'outfield starter in this run); app factor = 1 − {APP_RATE} × E (the design\'s exchange rate). One regression with a '
               'constant per saved match.')
    L += ['## Slot rating', '', 'The rating for the slot he plays (both phases), starters whose two positions are the same.', ''] + head
    L += [row(f'slot{v}', v) for v in SLOT_LEVELS]
    L += ['', '## In possession and out', '', 'Starters whose positions differ (Part C): each rating drawn on its own.', '', *head]
    L += [row(f'{p}{v}', f"{'in possession' if p == 'ip' else 'out of possession'} {v}") for p in ('ip', 'oop') for v in SPLIT_LEVELS]
    for k, title in (('next', 'Next to the slot'), ('other', 'Every other outfield position')):
        L += ['', f'## {title}', '', 'All set together, against all at 20.', '', *head] + [row(f'{k}{v}', v) for v in (10, 1)]
        L += [row(f'{k}S', 'as saved (term)'), row(f'{k}S_short', 'as saved, per point his mean falls short of 20')]
    mean_short = {n: sum(20 - r['saved'][j][n] for r in rows for j, g in enumerate(r['groups']) if g != 'GK')
                  / sum(1 for r in rows for g in r['groups'] if g != 'GK') for n in (0, 1)}
    nat = lin(f['xPts'], {'nextS': 1, 'nextS_short': mean_short[0], 'otherS': 1, 'otherS_short': mean_short[1]})
    spec = lin(f['xPts'], {'next1': 1, 'other1': 1})
    L += ['', '## A typical natural and a specialist', '',
          f"- **A typical natural** (20 in his slot, his own saved ratings elsewhere; mean shortfall {mean_short[0]:.1f} next to the slot, "
          f"{mean_short[1]:.1f} elsewhere) against natural everywhere: {nat[0]:+.3f} xPts (t {nat[0] / nat[1]:+.1f}), E {ecell(*nat)}, "
          f'app factor {fac(nat[0])}.',
          f"- **Specialist** (20 in his slot, 1 everywhere else) against natural everywhere: {spec[0]:+.3f} xPts (t {spec[0] / spec[1]:+.1f}), "
          f'E {ecell(*spec)}, app factor {fac(spec[0])}.']
    L += ['', '## Do they add up?', '', 'Extra cost when a low slot rating (10 or below) comes with low ratings around it (10 or below, '
          'or a saved mean of 10 or below). Zero: the costs add up.', '', '| Combination | Expected points | xG difference |', '|---|---|---|']
    L += [f"| low slot × low next to it | {cell(f['xPts'], 'slotlow×nextlow')} | {cell(f['xGD'], 'slotlow×nextlow')} |",
          f"| low slot × low elsewhere | {cell(f['xPts'], 'slotlow×otherlow')} | {cell(f['xGD'], 'slotlow×otherlow')} |"]
    flagged = [(g, k, v, t) for k, lv in (('slot', SLOT_LEVELS), ('next', (10, 1, 'S')), ('other', (10, 1, 'S'))) for v in lv
               for g, t in differs(fg, f'{k}{v}').items() if abs(t) >= 3]
    L += ['', '## Per position', ''] + ([f"- {g}, {k} {v}: {cell(fg, f'{k}{v}|{g}')} xPts, differs from the pooled result with t {t:+.1f}"
                                         for g, k, v, t in flagged] or ['No position group differs from the pooled result at |t| ≥ 3.'])
    L += ['', '## Attribute value', '', '| Position | Expected points per point on every attribute |', '|---|---|']
    L += [f"| {g} | {cell(f['xPts'], f'attr|{g}')} |" for g in GROUPS]
    mins = {}
    for r in rows:
        for j, g in enumerate(r['groups']):
            if g != 'GK' and r['slot'][j] is not None and r['next'][j] == 20 and r['other'][j] == 20: mins.setdefault(r['slot'][j], []).append(r['minutes'][j])
    L += ['', '## Minutes', '', 'Mean minutes of outfield starters by slot rating (ratings around it at 20): fewer means the assistant '
          'takes them off sooner.', '', '| Slot rating | Minutes (n) |', '|---|---|']
    L += [f'| {v} | {sum(x) / len(x):.1f} ({len(x)}) |' for v, x in sorted(mins.items(), reverse=True)]
    (out / 'analysis.json').write_text(json.dumps({'pooled': f, 'per_group_xPts': fg, 'attr_value': [av, av_se], 'mean_short': mean_short}))
    return '\n'.join(L) + '\n'


def report_b(out, meta, a):
    rows = load_rows(out)
    if not rows: raise SystemExit('No results yet.')
    Z, names = matrix_b(rows); f = {m: ols(Z, names, rows, m) for m in MEASURES}; av, av_se = attr_value(f['xPts'], rows)
    def cell(fit_, name): i = fit_['names'].index(name); b, se = fit_['b'][i], fit_['se'][i]; return f'{b:+.4f} ({b / se:+.1f})'
    L = header(meta, len(rows), 'Cost of ONE of an outfield starter\'s other ratings at 1 instead of 20, by how its position stands '
               f'to his slot, per game, t in brackets. E per rating = cost ÷ {av:.4f}.')
    L += ['## Which positions', '', '| Relation | Expected points | xG difference | Possession (pp) | E per rating |', '|---|---|---|---|---|']
    for n in RELATIONS:
        i = names.index(n); L.append(f"| {n} | {cell(f['xPts'], n)} | {cell(f['xGD'], n)} | {cell(f['Poss'], n)} | {-f['xPts']['b'][i] / av:.3f} |")
    (out / 'analysis.json').write_text(json.dumps({'pooled': f, 'attr_value': [av, av_se]}))
    return '\n'.join(L) + '\n'


def report_d(out, meta, a):
    import numpy as np
    rows = S31.rows_of(out); base = {}
    for r in rows:
        if r['cond'].startswith('C|'): k = int(r['cond'][2:]); base[(k, r['seed'])] = measures(r, meta['matches'][k]['side'])['xPts']
    diffs = {}
    for r in rows:
        if r['cond'].startswith('D|'):
            _, name, k = r['cond'].split('|'); k = int(k)
            if (k, r['seed']) in base: diffs.setdefault(name, []).append(measures(r, meta['matches'][k]['side'])['xPts'] - base[(k, r['seed'])])
    L = header(meta, len(rows), 'Two starters exchange slots, each keeping his saved ratings; difference from the unchanged match on '
               'the same seed, per game.')
    fa = json.loads((Path(a.rule).resolve() / 'analysis.json').read_text())['pooled']['xPts'] if getattr(a, 'rule', None) else None
    L += ['## The swaps', '', 'Predicted: Part A\'s rule applied to both players\' saved ratings, averaged over the matches played '
          '(standard error from Part A\'s fit).' if fa else 'No prediction: give --rule with Part A\'s study folder.', '',
          '| Swap | Measured, xPts (t) | Predicted, xPts (SE) | Difference (t) | Pairs |', '|---|---|---|---|---|']
    for name in SWAPS:
        if name not in diffs: continue
        d = np.array(diffs[name]); mean, se = d.mean(), d.std(ddof=1) / math.sqrt(len(d)); pred = diff = '–'
        if fa:
            ks = [int(r['cond'].split('|')[2]) for r in rows if r['cond'].startswith(f'D|{name}|')]; w = {}
            for k in ks:
                m = meta['matches'][k]
                for n_, v in swap_weights(m['ratings'], m['slots'], m['pairs'][name]).items(): w[n_] = w.get(n_, 0) + v / len(ks)
            w = {n_: v for n_, v in w.items() if abs(v) > 1e-12 and n_ in fa['names']}
            pv, ps = lin(fa, w) if w else (0.0, 0.0)
            pred = f'{pv:+.3f} ({ps:.3f})'; diff = f'{mean - pv:+.3f} ({(mean - pv) / math.sqrt(se ** 2 + ps ** 2):+.1f})'
        L.append(f'| {name} | {mean:+.3f} ({mean / se:+.1f}) | {pred} | {diff} | {len(d)} |')
    return '\n'.join(L) + '\n'


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--part', choices=('A', 'B', 'D'), required=True)
    b.add_argument('--team', action='append', required=True); b.add_argument('--exclude', action='append', default=[])
    b.add_argument('--level', type=int, default=12, choices=range(0, 21), metavar='0-20', help='0: squads as saved, not levelled')
    b.add_argument('--configs', type=int, default=15000); b.add_argument('--pilot', type=int, default=2000)
    b.add_argument('--seed', type=int, default=35); b.add_argument('--seeds', type=int, default=125, help='Part D: seeds per match and swap')
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out'); t.add_argument('--season-games', type=int, default=46)
    t.add_argument('--rule', help="Part D: Part A's study folder, to predict each swap")
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__':
    main()
