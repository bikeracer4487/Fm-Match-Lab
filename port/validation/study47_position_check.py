"""Study 47: position ratings checked again, on FM27 27.2, with the part of a saved match that rating edits do not reach.

Studies 17b, 33, 35, 37 and 38 changed position ratings in the player record and found small costs. A saved match also
carries, per player, the tactical-effectiveness record the game built before kick-off; its Role Suitability byte (+0x1d)
is lower for a starter out of position, and editing ratings does not change it. This study measures both, for the whole
outfield at once, so that the size is plain.

Every arm replays the same saved matches on the same seeds as the reference: your team with every outfield starter
natural (20) in the positions he plays in and out of possession, 100% condition and sharpness, the assistant managing.

  ref          the reference
  saved        position ratings as saved (what your real line-ups cost against all natural)
  slot15/10/5/1   every outfield starter's rating for his slot, both phases, at that level
  ip1, oop1    starters whose two positions differ: the in-possession (out-of-possession) rating at 1, the other at 20
               (any level: ip10, oop10; ipsaved, oopsaved = that rating as saved, the other at 20; ip1+oop1 = both
               ratings of those starters at 1, the starters with one position natural)
  around1      slots at 20, every other outfield rating of the ten at 1
  all10, all1  every outfield rating of the ten at that level
  overall90/50/10 the record's overall value (+0x1e) of the ten held at that level, ratings as in the reference
  suit100/50/10, cap10, slot1+suit10 (only with --arms; the pilot's check): Role Suitability (+0x1d) or Capability
               (+0x1c) of the ten held; on 27.2 they play the reference seed for seed, so the default leaves them out
  gk10, gk1    the goalkeeper's rating for goalkeeper (a control: Study 21b found it large)
  attr-1, attr-3  every attribute of the ten down 1 or 3 in-game points (the scale: cost per attribute point)
  <arm>@<group>   a ratings or attribute arm for one position group only (by in-possession position: FB, CB, CM, W, AMC,
               ST), the other starters as in the reference: slot1@ST, attr-3@CB

  P=port/validation/study47_position_check.py
  .venv/bin/python $P build runs/s47 --team "Your Club" [--exclude Friendly] [--matches 24] [--seeds 50] [--arms a,b]
        [--first-seed 101]             # fresh seeds for a second run of the same arms
        [--engine-word 0x1b010001]     # the same arms with the engine's 27.1.1 behaviour
  .venv/bin/python $P run runs/s47 [--workers 8]        # resumable
  .venv/bin/python $P report runs/s47                   # prints and writes runs/s47/report.md

The engine's own number. The engine keeps two live numbers per player (runtime record +0x21b0 and +0x2218 on 27.2.0); they
fall when his rating for the slot is under 15, less so if he is rated 15 or more in another position, least if that
position is related to the slot. `numbers` reads them at kick-off for every arm of a built study (one play per match and
arm) and `report` then prints them beside the results. Two arms are chosen by them at build time:

  near20, far20   every outfield starter: slot ratings 1, every other outfield rating 1, except one other position at 20:
               the one that keeps his number highest (near) or lowest (far)
  two20        the same with both of those positions at 20 (Study 48: is the best other position what counts?)

  .venv/bin/python $P numbers runs/s47 [--workers 4]
  .venv/bin/python $P relations runs/s47rel --team "Your Club" [--exclude Friendly] [--matches 30]   # no replays: which
        other positions hold the number up, for every outfield starter of the team (slot ratings 1, 10 and 14; each
        other position in turn at 20); prints the table by slot position and writes relations.json

How many at once (a random design, not paired): each replay draws a saved match, a level (10 or 1) and a number k from
0 to 10, and puts k outfield starters chosen at random at that level in their slots (both phases); everything else as
in the reference. The report gives the cost by k, a fit with k and k squared, and the cost by position group.

  .venv/bin/python $P build-count runs/s47n --team "Your Club" [--exclude Friendly] [--matches 24] [--configs 12000]
  .venv/bin/python $P run runs/s47n ; .venv/bin/python $P report-count runs/s47n

--keep-repeats keeps every save of a fixture saved more than once (different line-ups); the default keeps the newest.

Results stay in the study folder under the git-ignored runs/.
"""
import argparse, copy, json, math, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ('scripts', 'src', 'port/validation'): sys.path.insert(0, str(ROOT / p))

SUIT, OVERALL, CAP = 0x1d, 0x1e, 0x1c
OUTFIELD_IDS = range(2, 15)                 # position-rating ids of the outfield positions (0 goalkeeper, 1 unused)
SLOT_LEVELS = (15, 10, 5, 1)
ARMS = (['ref', 'saved'] + [f'slot{v}' for v in SLOT_LEVELS] + ['ip1', 'oop1', 'around1', 'all10', 'all1',
        'overall90', 'overall50', 'overall10', 'gk10', 'gk1', 'attr-1', 'attr-3'])
CHECK_ARMS = ['suit100', 'suit50', 'suit10', 'cap10', 'slot1+suit10']   # the pilot's: the first four play the reference seed for seed
GROUPS = {2: 'FB', 4: 'FB', 13: 'FB', 14: 'FB', 3: 'CB', 5: 'CM', 7: 'CM', 6: 'W', 8: 'W', 9: 'W', 11: 'W', 10: 'AMC', 12: 'ST'}   # by in-possession position
MEASURES = ('xPts', 'Pts', 'xGD', 'xGF', 'xGA', 'GF', 'GA')


def arm(base, side, xi, slots, name, fields, pick=None):
    """(scenario, host settings) for one arm. xi = roster indices in lineup order (goalkeeper first); slots = per
    starter the rating ids of his in- and out-of-possession positions; fields = attribute ids moved by attr-N; pick =
    {'near': [...], 'far': [...]}, per outfield starter the other position kept natural by near20 and far20."""
    s = copy.deepcopy(base); t = s['teams'][side]; t['in_match'] = 'assistant'; env = {}
    for p in t['players'][:t.get('roster_size', len(t['players']))]:
        p['native_profile'].update(condition=10000, sharpness=10000, sharpness_secondary=10000)
    out = list(zip(xi, slots))[1:]; where = f"{side}@{'.'.join(str(i) for i, _ in out)}"
    parts = name.split('+')
    for n, (i, (a, b)) in enumerate(out):
        r = t['players'][i]['attributes']
        if 'saved' in parts: continue
        was = (r[a], r[b]); r[a] = r[b] = 20
        for part in parts:
            part, _, group = part.partition('@')
            if group and GROUPS.get(a) != group: continue
            if part.startswith('slot'): r[a] = r[b] = int(part[4:])
            elif part.startswith('ip') and a != b: r[a] = was[0] if part == 'ipsaved' else int(part[2:])
            elif part.startswith('oop') and a != b: r[b] = was[1] if part == 'oopsaved' else int(part[3:])
            elif part == 'around1':
                for k in OUTFIELD_IDS:
                    if k not in (a, b): r[k] = 1
            elif part.startswith('all'):
                for k in OUTFIELD_IDS: r[k] = int(part[3:])
            elif part.startswith('two'):   # Study 48: natural in both the near and the far position
                for k in OUTFIELD_IDS: r[k] = 1
                r[pick['near'][n]] = r[pick['far'][n]] = int(part[3:])
            elif part.startswith(('near', 'far')):
                for k in OUTFIELD_IDS: r[k] = 1
                r[pick[part.rstrip('0123456789')][n]] = int(part.lstrip('nearf'))
            elif part.startswith('attr'):
                for k in fields: r[k] = min(100, max(5, max(5, r[k]) + int(part[4:]) * 5))
    for part in parts:
        if part.startswith('gk'): t['players'][xi[0]]['attributes'][0] = int(part[2:])
        for key, offset in (('suit', SUIT), ('overall', OVERALL), ('cap', CAP)):
            if part.startswith(key): env['FM27_MAC_EXEC_FIELDS'] = ','.join(filter(None, [env.get('FM27_MAC_EXEC_FIELDS'), f'{where}:{offset}={int(part[len(key):])}']))
    return s, env


NUMBERS = (0x21b0, 0x2218)   # runtime player record, 27.2.0: the engine's two live numbers (study page, "The engine's own number")


def kickoff_numbers(path, scenario, side, xi, work, env=None):
    """The engine's two numbers at kick-off for the ten outfield starters: one play of the match with the host's roster trace."""
    import subprocess, overnight, desktop_platform, desktop_saved_matches as sm
    work.mkdir(parents=True, exist_ok=True); b = work / 'scenario.bin'; b.write_bytes(scenario); snap = work / 'snap.jsonl'
    e = dict(os.environ, FM27_ENGINE_ROOT=str(ROOT / 'private/engine'), FM27_GAME_ROOT=str(desktop_platform.find_game_root()), FM27_MAC_ROSTER_TRACE=str(snap),
             FM27_MAC_ROSTER_TRACE_BYTES=hex(max(NUMBERS) + 8), FM27_MAC_ROSTER_TRACE_EVERY='100000', **(env or {}))
    subprocess.run([str(overnight.HOST), '--fixture', path, '--seed', sm.NAME.match(Path(path).name)['seed'], '--output', str(work / 'out.jsonl'), '--scenario-file', str(b)],
                   env=e, capture_output=True, timeout=900)
    recs = {}
    for line in open(snap):
        x = json.loads(line)
        if x['clock'] == 0 and x['side'] == side: recs[x['index']] = bytes.fromhex(x['object'])
    for f in work.iterdir(): f.unlink()
    work.rmdir(); return [[int.from_bytes(recs[i][o:o + 4], 'little', signed=True) for o in NUMBERS] for i in xi[1:]]


def near_far(A, base, path, side, xi, slots, work):
    """Per outfield starter, the other position that keeps his number highest and lowest when it alone is natural (slot ratings 1)."""
    from concurrent.futures import ThreadPoolExecutor
    def one(q):
        s = copy.deepcopy(base)
        for i, (a, b) in list(zip(xi, slots))[1:]:
            r = s['teams'][side]['players'][i]['attributes']
            for k in OUTFIELD_IDS: r[k] = 1
            if q not in (a, b): r[q] = 20
        return q, kickoff_numbers(path, A.encode_scenario(A.validate_scenario(s)), side, xi, work / f'q{q}')
    with ThreadPoolExecutor(4) as ex: got = dict(ex.map(one, OUTFIELD_IDS))
    pick = {'near': [], 'far': []}
    for n, (a, b) in enumerate(slots[1:]):
        order = sorted((q for q in OUTFIELD_IDS if q not in (a, b)), key=lambda q: sum(got[q][n]))
        pick['near'].append(order[-1]); pick['far'].append(order[0])
    return pick


def numbers(a):
    """The engine's kick-off numbers for every (match, arm) of a built study: <out>/numbers.json {"match|arm": [[n1, n2] x 10]}."""
    from concurrent.futures import ThreadPoolExecutor
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); f = out / 'numbers.json'; got = json.loads(f.read_text()) if f.exists() else {}
    env = {'FM27_MAC_ENGINE_VERSION': meta['engine_word']} if meta.get('engine_word') else None
    jobs = [(k, n) for k in range(len(meta['matches'])) for n in meta['arms'] if f'{k}|{n}' not in got and (out / 'bins' / f'{k}_{n}.bin').exists()
            and not n.startswith(('overall', 'suit', 'cap', 'gk', 'attr'))]
    def one(job):
        k, n = job; m = meta['matches'][k]
        return f'{k}|{n}', kickoff_numbers(m['path'], (out / 'bins' / f'{k}_{n}.bin').read_bytes(), m['side'], m['xi'], out / 'work_numbers' / f'{k}_{n}'.replace('+', '_'), env)
    with ThreadPoolExecutor(a.workers) as ex:
        for key, v in ex.map(one, jobs): got[key] = v
    f.write_text(json.dumps(got)); print(f'{len(jobs)} plays; {len(got)} match-arms in {f}')


POSITIONS = {2: 'DL', 3: 'DC', 4: 'DR', 5: 'DM', 6: 'ML', 7: 'MC', 8: 'MR', 9: 'AML', 10: 'AMC', 11: 'AMR', 12: 'ST', 13: 'WBL', 14: 'WBR'}
RELATION_LEVELS = (1, 10, 14)


def relations(a):
    """The share of his number a starter keeps with his slot ratings low and one other position natural: every outfield
    starter of the team, one play per condition and match. Shares are of his number with the slot natural."""
    from concurrent.futures import ThreadPoolExecutor
    import study, neutral_study as ns
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True); A = study.app(); f = out / 'relations.json'; rows = json.loads(f.read_text()) if f.exists() else []
    done = {r['path'] for r in rows}; conds = [('top', 0)] + [(lv, q) for lv in RELATION_LEVELS for q in [0, *OUTFIELD_IDS]]
    for name, path, side in find_matches(a):   # the team's side only: an AI opponent picks its eleven again, so its slots are not the file's
        path = str(Path(path).resolve())
        if path in done: continue
        base = A.validate_scenario(A.SAVED_MATCHES.open(path).default); st = ns.starters(base['teams'][side])
        xi = [i for i, _, _ in st]; slots = [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st]
        def one(cond):
            lv, q = cond; s = copy.deepcopy(base)
            for i, (x, y) in list(zip(xi, slots))[1:]:
                r = s['teams'][side]['players'][i]['attributes']
                for k in OUTFIELD_IDS: r[k] = 1
                r[x] = r[y] = 20 if lv == 'top' else lv
                if q and q not in (x, y): r[q] = 20
            return cond, kickoff_numbers(path, A.encode_scenario(A.validate_scenario(s)), side, xi, out / 'work_numbers' / f'{lv}_{q}')
        with ThreadPoolExecutor(a.workers) as ex: got = dict(ex.map(one, conds))
        for n, (x, y) in enumerate(slots[1:]):
            top = sum(got[('top', 0)][n])
            if top: rows.append({'path': path, 'slot': [x, y], 'top': top / 2, 'share': {f'{lv}|{q}': sum(got[(lv, q)][n]) / top for lv, q in conds[1:] if q not in (x, y)}})
        f.write_text(json.dumps(rows)); print(f'{name}: {len(rows)} starters so far', flush=True)
    mean = lambda v: sum(v) / len(v); lines = ['# The share of his number a starter keeps, by slot position and the one other position he is natural in', '',
             f'{len(rows)} outfield starters of {len({r["path"] for r in rows})} saved matches. Slot ratings at the level, every other outfield rating at 1 except the one named (20). 100% = slot natural.', '']
    for lv in RELATION_LEVELS:
        lines += [f'## Slot ratings at {lv}', '', '| Slot (in possession) | starters | natural number | none | ' + ' | '.join(POSITIONS[q] for q in OUTFIELD_IDS) + ' |', '|---' * (4 + len(OUTFIELD_IDS)) + '|']
        for x in OUTFIELD_IDS:
            sel = [r for r in rows if r['slot'][0] == x]
            if not sel: continue
            cell = lambda q: f"{100 * mean(v):.0f}" if (v := [r['share'][f'{lv}|{q}'] for r in sel if f'{lv}|{q}' in r['share']]) else ''
            lines.append(f"| {POSITIONS[x]} | {len(sel)} | {mean([r['top'] for r in sel]):.1f} | {cell(0)} | " + ' | '.join(cell(q) for q in OUTFIELD_IDS) + ' |')
        lines.append('')
    text = '\n'.join(lines) + '\n'; (out / 'report.md').write_text(text); print(text)


def find_matches(a):
    import exec_real
    found = {}
    for team in a.team:
        for m in exec_real.matches(team.replace(' ', '_')):
            if not any(x in m[1] for x in a.exclude): found.setdefault(m[1], m)
    found = sorted(found.values(), key=lambda m: os.path.getmtime(m[1])); fixtures = {}
    for m in found: fixtures[m[1] if a.keep_repeats else (Path(m[1]).parent.name, m[0].rsplit('_', 1)[0])] = m   # a fixture saved more than once: the newest save
    found = sorted(fixtures.values(), key=lambda m: os.path.getmtime(m[1]))[-a.matches:]
    if not found: raise SystemExit(f'No saved matches of {", ".join(a.team)} (after --exclude)')
    return found


def build(a):
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    import study, neutral_study as ns, study31_player_condition as S31
    from random_study import GK_ONLY
    found = find_matches(a)
    arms = a.arms.split(',') if a.arms else ARMS
    if arms[0] != 'ref': arms = ['ref'] + [x for x in arms if x != 'ref']
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    fields = [aid for label, aid in S31.attribute_fields() if label not in GK_ONLY]; matches, jobs = [], []
    for k, (name, path, side) in enumerate(found):
        base = A.validate_scenario(A.SAVED_MATCHES.open(path).default); st = ns.starters(base['teams'][side])
        xi = [i for i, _, _ in st]; slots = [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st]
        saved = [[base['teams'][side]['players'][i]['attributes'][r] for r in s] for i, s in zip(xi, slots)]
        matches.append({'name': name, 'path': str(Path(path).resolve()), 'side': side, 'competition': Path(path).parent.name, 'xi': xi, 'slots': slots,
                        'saved': saved, 'split': sum(x != y for x, y in slots)})
        pick = near_far(A, base, matches[-1]['path'], side, xi, slots, out / 'work_numbers' / str(k)) if any(x.startswith(('near', 'far', 'two')) for x in arms) else None
        if pick: matches[-1]['pick'] = pick
        for name_ in arms:
            if name_.startswith(('ip', 'oop')) and not matches[-1]['split']: continue
            s, env = arm(base, side, xi, slots, name_, fields, pick); v = A.validate_scenario(s)
            if a.engine_word: env['FM27_MAC_ENGINE_VERSION'] = a.engine_word
            for i in xi:   # the validator must keep every written value
                if s['teams'][side]['players'][i]['attributes'] != v['teams'][side]['players'][i]['attributes']: raise SystemExit(f'{name}: the validator changed arm {name_}')
            f = bins / f'{k}_{name_}.bin'; f.write_bytes(A.encode_scenario(v))
            jobs.append(['P', f'{k}|{name_}', matches[-1]['path'], str(f), env, a.seeds, a.first_seed])
        print(f"  {matches[-1]['competition']}: {name} (starters whose two positions differ: {matches[-1]['split']})", flush=True)
    (out / 'jobs.json').write_text(json.dumps(jobs))
    (out / 'meta.json').write_text(json.dumps({'team': a.team, 'matches': matches, 'arms': arms, 'seeds': a.seeds, 'engine_word': a.engine_word}, indent=1))
    print(f'{len(matches)} saved matches, {len(arms)} arms, {sum(j[5] for j in jobs)} replays')


COUNT_LEVELS = (10, 1)


def build_count(a):
    """The random design: k of the ten outfield starters at one level in their slots, one seed per configuration."""
    import random
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    import study, neutral_study as ns
    found = find_matches(a); A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    rng = random.Random(a.seed); matches, bases, jobs, configs = [], [], [], []
    for name, path, side in found:
        base = A.validate_scenario(A.SAVED_MATCHES.open(path).default); st = ns.starters(base['teams'][side])
        xi = [i for i, _, _ in st]; slots = [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st]
        ref, _ = arm(base, side, xi, slots, 'ref', []); bases.append(ref)
        matches.append({'name': name, 'path': str(Path(path).resolve()), 'side': side, 'competition': Path(path).parent.name, 'xi': xi, 'slots': slots})
    for n in range(a.configs):
        k = rng.randrange(len(matches)); m = matches[k]; level = rng.choice(COUNT_LEVELS); who = sorted(rng.sample(range(1, 11), rng.randint(0, 10)))
        s = copy.deepcopy(bases[k])
        for j in who:
            r = s['teams'][m['side']]['players'][m['xi'][j]]['attributes']; r[m['slots'][j][0]] = r[m['slots'][j][1]] = level
        v = A.validate_scenario(s)
        for i in m['xi']:
            if s['teams'][m['side']]['players'][i]['attributes'] != v['teams'][m['side']]['players'][i]['attributes']: raise SystemExit(f'configuration {n}: the validator changed it')
        f = bins / f'{n}.bin'; f.write_bytes(A.encode_scenario(v)); configs.append({'match': k, 'level': level, 'who': who})
        jobs.append(['P', f'{k}|c{n}', m['path'], str(f), {}, 1, 1 + n])
        if (n + 1) % 2000 == 0: print(f'built {n + 1} of {a.configs}', flush=True)
    (out / 'jobs.json').write_text(json.dumps(jobs))
    (out / 'meta.json').write_text(json.dumps({'team': a.team, 'matches': matches, 'configs': configs}))
    print(f'{len(matches)} saved matches, {len(configs)} configurations')


def ols(X, y):
    import numpy as np
    X = np.asarray(X, float); y = np.asarray(y, float); b, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ b
    cov = np.linalg.pinv(X.T @ X) * (res @ res) / (len(y) - np.linalg.matrix_rank(X))
    return b, np.sqrt(np.diag(cov)), cov


def report_count(a):
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); rows = []
    for line in open(out / 'results.jsonl'):
        r = json.loads(line); k, c = r['cond'].split('|'); cfg = meta['configs'][int(c[1:])]; m = meta['matches'][int(k)]
        rows.append((int(k), cfg['level'], cfg['who'], measures(r, m['side'])))
    nm = len(meta['matches']); fixed = lambda k: [1.0 * (k == i) for i in range(nm)]
    lines = [f"# Study 47, how many at once: {', '.join(meta['team'])}", '',
             f'{len(rows)} replays of {nm} saved matches. Each replay puts k outfield starters, chosen at random, at one level in their slots (both phases); the rest are natural (20). Against k = 0, with a constant per saved match; standard errors in brackets.', '']
    for measure in ('xPts', 'Pts', 'xGD'):
        y = [r[3][measure] for r in rows]; names = [(L, k) for L in COUNT_LEVELS for k in range(1, 11)]
        b, se, _ = ols([fixed(r[0]) + [1.0 * (r[1] == L and len(r[2]) == k) for L, k in names] for r in rows], y)
        lines += [f'## {measure} by number of starters at the level', '', '| k | ' + ' | '.join(f'at {L} | per player' for L in COUNT_LEVELS) + ' | replays (k, both levels) |', '|---' * (2 * len(COUNT_LEVELS) + 2) + '|']
        for k in range(1, 11):
            cells = []
            for L in COUNT_LEVELS: i = nm + names.index((L, k)); cells += [f'{b[i]:+.3f} ({se[i]:.3f})', f'{b[i] / k:+.4f} ({se[i] / k:.4f})']
            lines.append(f'| {k} | ' + ' | '.join(cells) + f' | {sum(len(r[2]) == k for r in rows)} |')
        lines += ['', f'k = 0 (the reference): {sum(not r[2] for r in rows)} replays.', '']
        b, se, cov = ols([fixed(r[0]) + [f(len(r[2])) * (r[1] == L) for L in COUNT_LEVELS for f in (float, lambda k: k * k)] for r in rows], y)
        lines += ['Fit with k and k squared (cost = a × k + c × k²):', '']
        for n, L in enumerate(COUNT_LEVELS):
            i = nm + 2 * n; one = b[i] + b[i + 1]; ten = 10 * b[i] + 100 * b[i + 1]
            se1 = math.sqrt(cov[i][i] + cov[i + 1][i + 1] + 2 * cov[i][i + 1]); se10 = math.sqrt(100 * cov[i][i] + 10000 * cov[i + 1][i + 1] + 2000 * cov[i][i + 1])
            lines.append(f'- at {L}: a = {b[i]:+.4f} ({se[i]:.4f}), c = {b[i + 1]:+.5f} ({se[i + 1]:.5f}, t {b[i + 1] / se[i + 1]:+.1f}); one starter {one:+.4f} ({se1:.4f}), ten {ten:+.3f} ({se10:.3f}), ten times one {10 * one:+.3f}')
        groups = sorted({GROUPS[i] for m in meta['matches'] for i, _ in m['slots'][1:]}); count = lambda r, g: sum(GROUPS[meta['matches'][r[0]]['slots'][j][0]] == g for j in r[2])
        b, se, _ = ols([fixed(r[0]) + [1.0 * count(r, g) * (r[1] == L) for L in COUNT_LEVELS for g in groups] for r in rows], y)
        lines += ['', 'By position group (in-possession position; cost per starter of the group at the level, linear):', '', '| Group | ' + ' | '.join(f'at {L}' for L in COUNT_LEVELS) + ' |', '|---' * (len(COUNT_LEVELS) + 1) + '|']
        for gi, g in enumerate(groups):
            lines.append(f'| {g} | ' + ' | '.join(f'{b[nm + n * len(groups) + gi]:+.4f} ({se[nm + n * len(groups) + gi]:.4f})' for n in range(len(COUNT_LEVELS))) + ' |')
        lines.append('')
    text = '\n'.join(lines) + '\n'; (out / 'report.md').write_text(text); print(text)


def run(a):
    import overnight
    overnight.run(Path(a.out).resolve(), a.workers)


def measures(r, side):
    from league import xpts
    gf, ga = r['score'][side], r['score'][1 - side]; xf, xa = r['xg'][side], r['xg'][1 - side]
    return {'xPts': xpts(xf, xa), 'Pts': 3 * (gf > ga) + (gf == ga), 'xGD': xf - xa, 'xGF': xf, 'xGA': xa, 'GF': gf, 'GA': ga}


def stats(v):
    n = len(v)
    if n < 3: return float('nan'), float('nan'), n
    m = sum(v) / n; sd = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1))
    return m, (sd / math.sqrt(n) if sd else float('nan')), n


def report(a):
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); rows = {}
    for line in open(out / 'results.jsonl'):
        r = json.loads(line); k, name = r['cond'].split('|'); m = meta['matches'][int(k)]
        rows[(name, int(k), r['seed'])] = (measures(r, m['side']), [s[1] for s in r.get('subs', []) if s[0] == m['side']])
    ref = {(k, s): v for (name, k, s), v in rows.items() if name == 'ref'}
    lines = [f"# Study 47: {', '.join(meta['team'])}" + (f" (engine version word {meta['engine_word']})" if meta.get('engine_word') else ''), '',
             f"{len(meta['matches'])} saved matches, up to {meta['seeds']} seeds; each arm against the reference (all ten outfield starters natural in their slots) on the same matches and seeds. Standard errors in brackets.", '']
    base = {x: stats([v[0][x] for v in ref.values()]) for x in MEASURES}
    lines += ['Reference: ' + ', '.join(f'{x} {base[x][0]:.3f}' for x in MEASURES) + f' ({base["xPts"][2]} replays).', '',
              '| Arm | ' + ' | '.join(MEASURES) + ' | t (xPts) | first substitution (min) | n |', '|---' * (len(MEASURES) + 4) + '|']
    table = {}
    for name in meta['arms'][1:]:
        pairs = [(v, ref[(k, s)]) for (n_, k, s), v in rows.items() if n_ == name and (k, s) in ref]
        if not pairs: continue
        d = {x: stats([p[0][0][x] - p[1][0][x] for p in pairs]) for x in MEASURES}; table[name] = d
        first = [min(p[0][1]) for p in pairs if p[0][1]]; first_ref = [min(p[1][1]) for p in pairs if p[1][1]]
        sub = f'{sum(first) / len(first):.0f} against {sum(first_ref) / len(first_ref):.0f}' if first and first_ref else ''
        lines.append(f'| {name} | ' + ' | '.join(f'{d[x][0]:+.3f} ({d[x][1]:.3f})' for x in MEASURES) + f' | {d["xPts"][0] / d["xPts"][1]:+.1f} | {sub} | {d["xPts"][2]} |')
    unit = [(-table[n][x][0] / k, table[n][x][1] / k) for n, k in (('attr-1', 1), ('attr-3', 3)) if n in table for x in ('xPts',)]
    if unit:
        w = [1 / se ** 2 for _, se in unit]; value = sum(v * wi for (v, _), wi in zip(unit, w)) / sum(w); se = 1 / math.sqrt(sum(w))
        lines += ['', f'One point on every attribute of the ten outfield starters: {value:.4f} xPts a game (SE {se:.4f}); of one of them: {value / 10:.4f}.', '',
                  'Attribute points: the arm costs as much as every attribute of each of the ten being that much lower (for the goalkeeper arms: of one outfield starter).', '',
                  '| Arm | xPts | Attribute points |', '|---|---|---|']
        for name, d in table.items():
            if name.startswith('attr'): continue
            k = value / 10 if name.startswith('gk') else value
            lines.append(f'| {name} | {d["xPts"][0]:+.3f} | {-d["xPts"][0] / k:.2f} (SE {d["xPts"][1] / k:.2f}) |')
    if (out / 'numbers.json').exists():
        num = json.loads((out / 'numbers.json').read_text()); mean = lambda v: sum(v) / len(v)
        lines += ['', "## The engine's number at kick-off", '', 'Mean of the two numbers over the ten outfield starters and the matches: as a share of the reference, and the points lost by the ten together; xPts per point lost.', '',
                  '| Arm | Share of the reference | Points lost (ten starters) | xPts | xPts per point |', '|---|---|---|---|---|']
        for name, d in table.items():
            ks = [k for k in range(len(meta['matches'])) if f'{k}|{name}' in num and f'{k}|ref' in num]
            if not ks: continue
            share = mean([mean([sum(x) / sum(y) for x, y in zip(num[f'{k}|{name}'], num[f'{k}|ref']) if sum(y)]) for k in ks])
            lost = mean([sum(sum(y) - sum(x) for x, y in zip(num[f'{k}|{name}'], num[f'{k}|ref'])) / 2 for k in ks])
            lines.append(f'| {name} | {100 * share:.0f}% | {lost:.1f} | {d["xPts"][0]:+.3f} ({d["xPts"][1]:.3f}) | ' + (f'{d["xPts"][0] / lost:+.5f} ({d["xPts"][1] / lost:.5f})' if lost > 5 else '') + ' |')
    lines += ['', '## By saved match (xPts against the reference)', '', '| Match | ' + ' | '.join(n for n in meta['arms'][1:] if n in table) + ' |', '|---' * (len(table) + 1) + '|']
    for k, m in enumerate(meta['matches']):
        cells = []
        for name in meta['arms'][1:]:
            if name not in table: continue
            v = [val[0]['xPts'] - ref[(kk, s)][0]['xPts'] for (n_, kk, s), val in rows.items() if n_ == name and kk == k and (kk, s) in ref]
            cells.append(f'{sum(v) / len(v):+.2f}' if v else '')
        lines.append(f'| {k + 1} ({m["competition"].replace("_", " ")}) | ' + ' | '.join(cells) + ' |')
    text = '\n'.join(lines) + '\n'; (out / 'report.md').write_text(text); print(text)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--team', action='append', required=True)
    b.add_argument('--exclude', action='append', default=[]); b.add_argument('--matches', type=int, default=24)
    b.add_argument('--seeds', type=int, default=50); b.add_argument('--first-seed', type=int, default=1); b.add_argument('--arms'); b.add_argument('--keep-repeats', action='store_true')
    b.add_argument('--engine-word', help='play every arm at this engine version word, e.g. 0x1b010001 for 27.1.1 (FM27_MAC_ENGINE_VERSION)')
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=8)
    rep = sub.add_parser('report'); rep.add_argument('out')
    c = sub.add_parser('build-count'); c.add_argument('out'); c.add_argument('--team', action='append', required=True)
    c.add_argument('--exclude', action='append', default=[]); c.add_argument('--matches', type=int, default=24)
    c.add_argument('--configs', type=int, default=12000); c.add_argument('--seed', type=int, default=47); c.add_argument('--keep-repeats', action='store_true')
    rc = sub.add_parser('report-count'); rc.add_argument('out')
    nu = sub.add_parser('numbers'); nu.add_argument('out'); nu.add_argument('--workers', type=int, default=4)
    rl = sub.add_parser('relations'); rl.add_argument('out'); rl.add_argument('--team', action='append', required=True); rl.add_argument('--exclude', action='append', default=[])
    rl.add_argument('--matches', type=int, default=30); rl.add_argument('--keep-repeats', action='store_true'); rl.add_argument('--workers', type=int, default=4)
    a = p.parse_args(); {'build': build, 'run': run, 'report': report, 'build-count': build_count, 'report-count': report_count, 'numbers': numbers, 'relations': relations}[a.cmd](a)


if __name__ == '__main__':
    main()
