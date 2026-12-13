"""Study 45: the game's roles, their names and duties (Part 0), and the choice of role again, with duties (Part C).

Part 0 (no replays) lists every role in FM27's catalogue by phase and position, spelled as the game's English language
file spells it, with the duty the game gives it:
  names     the game's table of role names in data/game_simulation/languages.fmf (english.ltc, string ids 688068 to
            688146: the out-of-possession roles, then the in-possession roles whose names differ from them), read in
            place; every other spelling of the same name found in that file is listed beside it;
  positions the game's own role-eligibility function, as the lab's catalogue holds it (scripts/build_catalog.py), in
            the four formation contexts the catalogue keeps (three centre backs or not, one defensive midfielder or not);
  duties    every cell of the 90 tactic presets installed with the game and of every saved match (both sides): the
            duty bits in each role's cell. Names and counts only; nothing from a save is written.

Part C replays Study 42's draw of roles with each changed role's duty drawn too (see `build`).

  P=port/validation/study45_roles.py
  .venv/bin/python $P names docs/app-findings/2026-12-03-role-names-and-duties.md
  .venv/bin/python $P build runs/study45-role-choice [--configs 24000] [--pilot 300] [--seed 45]
  .venv/bin/python $P pilot runs/study45-role-choice --workers 6
  .venv/bin/python $P run runs/study45-role-choice --workers 6
  .venv/bin/python $P report runs/study45-role-choice
"""
import argparse, collections, copy, json, math, random, re, shutil, struct, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))

STUDY37 = ROOT / 'runs/study37-real-swap'
APP_ROLES = Path.home() / 'Github/fm26-lineup-optimizer/LineupEngine/Sources/LineupEngine/Resources/fm27_roles.json'
DUTY = {0: 'none', 2097152: 'Defend', 4194304: 'Support', 8388608: 'Attack', 33554432: 'Defend (Stopper)',
        67108864: 'Defend (Covering)', 17179869184: 'Float'}
DUTY_MASK = sum(DUTY)
NAME_IDS = range(688068, 688147)        # the game's role-name table in english.ltc
SUFFIX = '[%person#1-hidden]'
ALIAS = {'LineKeeper': 'LineHoldingGoalkeeper', 'WideCoverCentralMidfielder': 'WideCoveringCentralMidfielder',
         'WideCoverDefensiveMidfielder': 'WideCoveringDefensiveMidfielder'}
CONTEXTS = {'0:0': 'two centre backs or fewer, not one DM', '0:1': 'two centre backs or fewer, one DM',
            '3:0': 'three centre backs, not one DM', '3:1': 'three centre backs, one DM'}


# ---- the game's English language file (read only) ----
def languages_fmf():
    import desktop_platform
    root = Path(desktop_platform.find_game_root())
    app = next((p for p in [root, *root.parents] if p.name == 'fm.app'), None) or next(root.rglob('fm.app'))
    return app / 'Contents/PlugIns/game_plugin.bundle/Contents/Resources/data/game_simulation/languages.fmf'


def unzstd(raw):
    try:
        from compression import zstd           # Python 3.14
        return zstd.decompress(raw)
    except ImportError:
        if not shutil.which('zstd'): raise SystemExit('Part 0 needs Python 3.14 or the zstd command to read the language file')
        return subprocess.run(['zstd', '-d', '-c'], input=raw, capture_output=True, check=True).stdout


def fmf_file(path, want):
    """One file of an FMF v8 archive: the table of contents (a zstd frame after the second header) gives each file's
    offset, compressed and full size; the file is one or more zstd frames."""
    f = path.read_bytes(); toc_at = 9 + struct.unpack_from('<Q', f, 9)[0]; base = 9 + struct.unpack_from('<Q', f, 17)[0]
    toc = unzstd(f[toc_at + 9:])
    for m in re.finditer(rb'([\x01-\x40])\x00\x00\x00([a-z0-9_ \-]+)\x04\x00\x00\x00(\.[a-z]{3})', toc):
        if (m.group(2) + m.group(3)).decode() != want: continue
        off, clen, ulen = struct.unpack_from('<QQQ', toc, m.end()); data = unzstd(f[base + off:base + off + clen])
        if len(data) != ulen: raise SystemExit(f'{want}: {len(data)} bytes read, {ulen} expected')
        return data
    raise SystemExit(f'{want} is not in {path}')


def ltc_strings(data):
    """{string id: text} of an .ltc table: the index (count, then id and offset pairs; offsets from byte 8, the top bit a
    flag) follows the strings; each string is 0x01, its length and its UTF-8 bytes."""
    st = 8 + struct.unpack_from('<I', data, 8)[0]; n = struct.unpack_from('<I', data, st)[0]; out = {}
    for k in range(n):
        i, o = struct.unpack_from('<II', data, st + 4 + 8 * k); p = 8 + (o & 0x7fffffff)
        if p < st and data[p] == 1: out[i & 0xffffff] = data[p + 5:p + 5 + struct.unpack_from('<I', data, p + 1)[0]].decode('utf8', 'replace')
    return out


def norm(s): return re.sub(r'[^a-z]', '', s.lower())


def names(a):
    import study
    A = study.app(); strings = ltc_strings(fmf_file(languages_fmf(), 'english.ltc'))
    table = {i: strings[i].removesuffix(SUFFIX) for i in NAME_IDS if i in strings}
    short = {}
    for i, s in strings.items():
        t = s.removesuffix(SUFFIX)
        if len(t) <= 45 and re.fullmatch(r"[A-Za-z][A-Za-z' \-]+", t): short.setdefault(norm(t), collections.Counter())[t] += 1
    roles = A.CATALOG['roles']; game = {}
    for r in roles:
        key = r['id'][2:] if r['phase'] == 1 else r['id']; want = norm(ALIAS.get(key, key))
        # the out-of-possession roles come first in the table; an in-possession role takes the later entry where both phases have the name
        hits = [(i, t) for i, t in table.items() if norm(t) == want]
        hits = sorted(hits, reverse=r['phase'] == 0)
        if hits: game[(r['phase'], r['id'])] = (hits[0][1], hits[0][0])
        elif want in short: game[(r['phase'], r['id'])] = (short[want].most_common(1)[0][0], None)
        else: raise SystemExit(f"no English name for {r['id']}")
    # duties written by the game: presets and saved matches
    seen = collections.defaultdict(collections.Counter); flag = {(r['phase'], int(r['flags'])): r['id'] for r in roles}
    cache = Path(a.cache).resolve(); cache.mkdir(parents=True, exist_ok=True); study.presets(cache); ncell = 0
    pres = [r for r in map(json.loads, (cache / 'presets.jsonl').read_text().splitlines()) if r.get('event') == 'installed_tactic_preset']
    for p in pres:   # every preset record (study.presets keeps one a style)
        ph = p['phases'] if isinstance(p['phases'], list) else json.loads(p['phases'].replace("'", '"'))
        for phase, cells in enumerate(ph):
            for c in cells:
                f = int(c['role_flags']); seen[(phase, flag[(phase, f & ~DUTY_MASK)])][f & DUTY_MASK] += 1; ncell += 1
    nsaved = 0
    for item in A.SAVED_MATCHES.list()['matches']:
        b = A.validate_scenario(A.SAVED_MATCHES.open(item['path']).default); nsaved += 1
        for side in (0, 1):
            for phase in (0, 1):
                for c in b['teams'][side]['phases'][phase]: seen[(phase, c['role'])][int(c['duty'])] += 1; ncell += 1
    ctx = A.CATALOG['role_eligibility_context']; app = app_names()
    L = ['# The game\'s roles: their names as FM27 spells them, where each is allowed, and the one duty the game gives each', '',
         '**Status:** final', '**Study:** docs/studies/45-roles-and-duties.md (Part 0) · **Runs:** none (no replays) · '
         '**Game:** FM27 27.1.1 · **Finished:** 3 December 2026',
         '**Evidence label for the app:** FM27 game data (FM27 Match Lab, Study 45, Part 0)', '',
         '## Parameters', '',
         '| Parameter | Now (app) | Measured | Suggested | Confidence |', '|---|---|---|---|---|']
    diffs = []
    for (ph, rid), (nm, sid) in sorted(game.items()):
        mine = app.get(('ip', 'oop')[ph], {}).get(norm(nm))
        if mine is not None and mine != nm: diffs.append((ph, nm, mine))
    for ph, nm, mine in diffs:
        L.append(f'| role name in `fm27_roles.json` ({("in", "out of")[ph]} possession) | "{mine}" | the game spells it "{nm}" | "{nm}"; keep reading "{mine}" from saved tactics and training marks | the game\'s own text |')
    if not diffs and app['ip']:
        L.append(f'| role names in `fm27_roles.json` | "Half Back", "Wide Covering Central Midfielder", "Wide Covering Defensive Midfielder", "Box-To-Box Midfielder", … | '
                 f'all {len(game)} of the game\'s roles are in the app\'s file, each spelled as the game spells it | no change. Study 42 said three differ: '
                 'the lab\'s own labels differed (now corrected), not the app\'s | the game\'s own text |')
    missing = [(ph, nm) for (ph, rid), (nm, sid) in sorted(game.items()) if norm(nm) not in app.get(('ip', 'oop')[ph], {})]
    if missing: L.append('| roles the app\'s file lacks | ' + '; '.join(f'{nm} ({("IP", "OOP")[ph]})' for ph, nm in missing) + ' | in the game\'s catalogue | add them | the game\'s own data |')
    one = sum(len(seen[k]) == 1 for k in game if k in seen); unseen = [k for k in game if k not in seen]
    L += ['| a role\'s duty | not modelled (the app\'s tactics name a role and no duty) | one duty a role: ' + f'{one} of the {len(game) - len(unseen)} roles seen carry the same duty in every one of {ncell:,} cells' + ' | nothing to change: name the role, the duty follows | the game\'s own tactics |', '',
          '## How to convert', '',
          '- **Names:** use the "Game\'s name" column as the role\'s name. Where "Also spelled" lists another spelling, the game itself uses it',
          '  elsewhere in its text (help pages, advice). Read both from saved tactics and training marks; write the first.',
          '- **Duties:** FM27 gives each role one duty and the tactics screen offers no choice of duty. A role names its duty.',
          '  The lab\'s own editor and Study 42 gave a changed role duty bits 0 ("none"), which no game-written tactic has (Study 45, Part C, measures what that did).',
          '- **Where a role is allowed:** the game\'s eligibility depends on the formation. The table lists a role at a position if it is allowed there in any of',
          '  the four contexts the lab\'s catalogue keeps; a context in brackets means the role is allowed there only then.', '',
          '## What was measured', '',
          f'- **Names:** the game\'s English language file (`languages.fmf`, `english.ltc`), its table of role names (string ids {NAME_IDS.start}-{NAME_IDS.stop - 1}),',
          '  read in place. The lab\'s earlier labels came from its own spelling of the game\'s role ids (`src/catalog_en.py`), not from this file.',
          f'- **Duties:** the duty bits of every role cell in the {len(pres)} tactic presets installed with the game and in {nsaved} saved matches',
          f'  (both sides, both phases): {ncell:,} cells. The bit names are the game\'s own (`OPDefendDuty`, `OPSupportDuty`, …, in its metadata).',
          '- **Positions:** the game\'s role-eligibility function, called by the lab\'s host for every role and position (`--policy-audit`).', '']
    for ph, title in ((0, 'In possession'), (1, 'Out of possession')):
        L += [f'## {title}', '', "| Game's name | Also spelled (in the game's text) | Lab id | Duty the game gives it (cells) | Positions | App's name |", '|---|---|---|---|---|---|']
        for (p, rid), (nm, sid) in sorted(game.items(), key=lambda x: x[1][0]):
            if p != ph: continue
            other = sorted(t for t in short.get(norm(nm), {}) if t != nm and t[0].isupper())
            d = seen.get((p, rid)); duty = '; '.join(f'{DUTY[k]} ({v})' for k, v in d.most_common()) if d else 'never seen in a game-written tactic'
            where = collections.defaultdict(set)
            for c, posmap in ctx.items():
                for pos, phases in posmap.items():
                    if rid in phases[p]: where[pos].add(c)
            pos = ', '.join(f"{x}{'' if len(cs) == len(ctx) else ' (' + '; '.join(CONTEXTS[c] for c in sorted(cs)) + ')'}" for x, cs in sorted(where.items()))
            mine = app.get(('ip', 'oop')[p], {}).get(norm(nm), '—')
            L.append(f"| {nm} | {', '.join(other) or ''} | `{rid}` | {duty} | {pos} | {mine if mine != nm else 'same'} |")
        L.append('')
    L += ['## Caveats', '',
          f'- **Six roles never appear in a game-written tactic:** ' + ', '.join(game[k][0] + (' (OOP)' if k[0] else '') for k in unseen) + '. Their duty is not observed.',
          '  Study 45 gives each the duty its family has (in possession: centre backs Defend, wingers Support, forwards Attack, Half Back Defend like the',
          '  defensive midfielder; out of possession: every centre back Defend) and says so wherever they appear.',
          '- **One language.** The English file only. The game also spells "Box-to-Box" and "Line-Holding Keeper" in some text; the role-name table is the',
          '  one with every role once.',
          '- **Positions by context.** The game checks the whole formation. The lab\'s catalogue keeps four contexts; others (for example two DMs and three',
          '  centre backs together) follow the same function but are not listed separately.', '',
          '## Not answered', '', '- What the duty bits do in the engine when a tactic carries another duty than the game\'s: Study 45, Part C.', '',
          '**History:** 3 December 2026: first version.']
    Path(a.out).write_text('\n'.join(L) + '\n'); print('\n'.join(L[:20])); print(f'... written to {a.out}')
    (ROOT / 'runs/study45-role-choice').mkdir(parents=True, exist_ok=True)
    (ROOT / 'runs/study45-role-choice/game_roles.json').write_text(json.dumps(
        {f'{p}|{rid}': {'name': nm, 'string_id': sid, 'duties': {str(k): v for k, v in seen.get((p, rid), {}).items()}} for (p, rid), (nm, sid) in game.items()}, indent=0))


def app_names():
    """{phase: {normalised name: the app's name}} from the app's fm27_roles.json (read only)."""
    out = {'ip': {}, 'oop': {}}
    if APP_ROLES.is_file():
        for r in json.loads(APP_ROLES.read_text())['roles']: out[r['phase']][norm(r['name'])] = r['name']
    return out


# ---- Part C: the choice of role again, with duties ----
# Part 0 found one duty a role. Each cell's duty is drawn: the game's own duty for the role half the time, otherwise 0
# ("none", what Study 42 and the lab's editor gave a changed role). The six roles no game-written tactic shows take
# their family's duty.
UNSEEN_DUTY = {'AdvancedCentreBack': 2097152, 'OverlappingCentreBack': 2097152, 'HalfBack': 2097152, 'FalseNine': 8388608,
               'PlaymakingWinger': 4194304, 'OPCoveringWideCentreBack': 2097152}
CONTROL_SEED = 5001        # fresh seeds: Study 42 used 1 to about 1,300 a match


def game_duty(gr, phase, role):
    d = gr.get(f'{phase}|{role}', {}).get('duties')
    return int(max(d, key=d.get)) if d else UNSEEN_DUTY[role]


def set_cell(A, s, side, ph, j, role, duty):
    """The cell's role and duty; the slot's player instructions the new role and duty do not allow go back to the default."""
    c = s['teams'][side]['phases'][ph][j]; c['role'] = role; c['duty'] = str(duty)
    pol = A.cell_policy(side, ph, j, c, A.base_of(s))
    for g in A.PIS.values():
        v = c['instructions'][str(g['id'])]
        if v and (g['phase'] != ph or pol[v] != '0'): c['instructions'][str(g['id'])] = 0


def build_c(a):
    import study, study37_real_swap as S37, study38_any_slot as S38, study42_role_fit as S42
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    gr = json.loads((out / 'game_roles.json').read_text())   # written by `names`
    src = json.loads((STUDY37 / 'meta.json').read_text())['matches']; matches, bases = [], []
    for k, s in enumerate(src):
        b = A.validate_scenario(A.SAVED_MATCHES.open(s['path']).default); t = b['teams'][s['side']]; xi = [tuple(x) for x in s['xi']]
        m = {'path': s['path'], 'side': s['side'], 'xi': xi, 'pool': S38.squad(t, xi), 'roles': [[c['role'] for c in t['phases'][ph]] for ph in (0, 1)],
             'duties': [[int(c['duty']) for c in t['phases'][ph]] for ph in (0, 1)], 'options': S42.options(A, t)}
        m['nums'] = {str(i): n for i, n in S38.number_map(m).items()}
        for ph in (0, 1):
            for j, (i, g) in enumerate(xi):
                if g != 'GK' and m['duties'][ph][j] != game_duty(gr, ph, m['roles'][ph][j]):
                    raise SystemExit(f'match {k} phase {ph} place {j}: saved duty {m["duties"][ph][j]} is not the game\'s for {m["roles"][ph][j]}')
        m['names'] = {r: gr[f'{ph}|{r}']['name'] for ph in (0, 1) for o in m['options'][ph] for r in o}
        f = bins / f'control_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(S37.full_fitness(b, s['side'], xi))))
        matches.append(m); bases.append(b)
    rng = random.Random(a.seed); jobs, configs = [], []
    for c in range(a.configs):
        k = c % len(matches); m = matches[k]; seed = CONTROL_SEED + c // len(matches); d = {'ip': {}, 'oop': {}}
        s = S37.full_fitness(bases[k], m['side'], m['xi'])
        for j, (i, g) in enumerate(m['xi']):
            if g == 'GK': continue
            for ph, key in ((0, 'ip'), (1, 'oop')):
                role = m['roles'][ph][j]
                if rng.random() < 0.5:
                    others = [r for r in m['options'][ph][j] if r != role]
                    if others: role = rng.choice(others)
                duty = game_duty(gr, ph, role) if rng.random() < 0.5 else 0
                d[key][str(j)] = [role, duty]
                if role != m['roles'][ph][j] or duty != m['duties'][ph][j]: set_cell(A, s, m['side'], ph, j, role, duty)
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
        configs.append({'c': c, 'k': k, 'seed': seed, **d}); jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, seed])
        if c and c % 4000 == 0: print(f'built {c} of {a.configs}', flush=True)
    meta = {'title': 'Study 45, Part C: the choice of role again, with duties', 'matches': matches, 'configs': a.configs, 'pilot': a.pilot, 'seed': a.seed}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'design.json').write_text(json.dumps({'configs': configs}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    nroles = {(ph, m['xi'][j][1], r) for m in matches for ph in (0, 1) for j, o in enumerate(m['options'][ph]) if m['xi'][j][1] != 'GK' for r in o}
    print(f'{len(matches)} matches, {a.configs} configurations; {len(nroles)} roles at a slot group and phase')


def pilot_c(a):
    import overnight, study, study42_role_fit as S42
    A = study.app(); out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text())
    design = json.loads((out / 'design.json').read_text())['configs']; n = meta['pilot']; d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = []; checked = 0
    for cfg in design[:6]:
        m = meta['matches'][cfg['k']]; side = m['side']
        got = S31_dump(m['path'], out / 'bins' / f"{cfg['c']}.bin", d / f"{cfg['c']}.json")['teams'][side]
        for ph, key in ((0, 'ip'), (1, 'oop')):
            for j, (i, g) in enumerate(m['xi']):
                if g == 'GK': continue
                role, duty = cfg[key][str(j)]; native = got['oop_map'][j] if ph else j
                word = struct.unpack_from('<Q', bytes.fromhex(got['tactical_slots'][ph][native]), 64)[0]; checked += 1
                if word & A.ROLE_MASK != int(A.ROLES[role]['flags']) & A.ROLE_MASK: bad.append(f"config {cfg['c']} phase {ph} place {j}: role flags {word & A.ROLE_MASK:#x}, expected {role}")
                if word & ~A.ROLE_MASK != duty: bad.append(f"config {cfg['c']} phase {ph} place {j}: duty bits {word & ~A.ROLE_MASK}, expected {duty}")
    print(f'Input check (6 configurations, {checked} cells, role and duty): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    seeds = {}
    for cfg in design[:n]: seeds[cfg['k']] = max(seeds.get(cfg['k'], 0), cfg['seed'])
    pj = jobs[:n] + [['P', f'C|{k}', meta['matches'][k]['path'], str(out / 'bins' / f'control_{k}.bin'), {}, s - CONTROL_SEED + 1, CONTROL_SEED] for k, s in seeds.items()]
    (out / 'jobs.json').write_text(json.dumps(pj))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = [json.loads(l) for l in open(out / 'results.jsonl')]; base = {(r['cond'].split('|')[1], r['seed']): r for r in rows if r['cond'].startswith('C|')}
    key = lambda r: (r['xg'], r['passes'], r['score']); played = diff = nb = 0; byc = {c['c']: c for c in design}
    for r in rows:
        if not r['cond'].startswith('P|'): continue
        played += 1; c, k = r['cond'].split('|')[1:]; b = base.get((k, r['seed'])); cfg = byc[int(c)]; m = meta['matches'][int(k)]
        changed = any(cfg[key_][str(j)] != [m['roles'][ph][j], m['duties'][ph][j]] for ph, key_ in ((0, 'ip'), (1, 'oop')) for j in range(len(m['xi'])) if str(j) in cfg[key_])
        if b and changed: nb += 1; diff += key(r) != key(b)
    print(f'Results for {played / n:.1%} of the {n} pilot configurations (need 98%)')
    print(f'Changed configurations that differ from the unchanged match on the same seed: {diff} of {nb} (need 99%)')
    ok = not bad and played >= 0.98 * n and nb and diff >= 0.99 * nb
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def S31_dump(path, scenario, target):
    import study31_player_condition as S31
    return S31.host_dump(path, scenario, target)


def run_c(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


def rows_c(out, meta):
    import league
    design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}; rows = []
    for r in map(json.loads, open(out / 'results.jsonl')):
        if not r['cond'].startswith('P|'): continue
        c, k = map(int, r['cond'].split('|')[1:]); m = meta['matches'][k]; cfg = design[c]; me = m['side']; o = 1 - me; x = {}
        for j, (i, g) in enumerate(m['xi']):
            if g == 'GK': continue
            for ph, key in ((0, 'ip'), (1, 'oop')):
                role, duty = cfg[key][str(j)]
                x[f'R|{g}|{key}|{role}'] = x.get(f'R|{g}|{key}|{role}', 0.0) + 1
                if duty == 0: x[f'D|{g}|{key}|{role}'] = x.get(f'D|{g}|{key}|{role}', 0.0) + 1
        rows.append({'c': c, 'k': k, 'x': x, 'cfg': cfg, 'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'xGD': r['xg'][me] - r['xg'][o],
                     'xGF': r['xg'][me], 'xGA': r['xg'][o], 'GF': r['score'][me], 'GA': r['score'][o]})
    return rows


POS = {0: 'GK', 2: 'DL', 3: 'DC', 4: 'DR', 5: 'DM', 6: 'ML', 7: 'MC', 8: 'MR', 9: 'AML', 10: 'AMC', 11: 'AMR', 12: 'ST', 13: 'WBL', 14: 'WBR'}


def fe_ols(rows, names, yname):
    """Study 38's fit (a constant per saved match, absorbed by demeaning) with the pseudo-inverse's small eigenvalues set
    to 0 (relative 1e-10). The role terms of a family (below) add up to the number of its places in every match, so
    each family leaves one direction the match constants absorb; without the tolerance, rounding in that direction
    swamps the covariance."""
    import numpy as np
    X = np.array([[r['x'].get(nm, 0.0) for nm in names] for r in rows], float); y = np.array([r[yname] for r in rows], float)
    gs = np.array([r['k'] for r in rows])
    for gval in np.unique(gs):
        sel = gs == gval; X[sel] -= X[sel].mean(0); y[sel] -= y[sel].mean()
    keep = np.where(np.abs(X).sum(0) > 1e-12)[0]; X = X[:, keep]; nm = [names[i] for i in keep]
    XtX = X.T @ X; inv = np.linalg.pinv(XtX, rcond=1e-10, hermitian=True); b = inv @ (X.T @ y); e = y - X @ b
    rank = int(np.linalg.matrix_rank(XtX, tol=1e-10 * np.linalg.eigvalsh(XtX).max()))
    df = len(y) - rank - len(np.unique(gs)); s2 = float(e @ e) / df; cov = s2 * inv
    return {'names': nm, 'b': b.tolist(), 'se': np.sqrt(np.clip(np.diag(cov), 0, None)).tolist(), 'cov': cov.tolist(),
            'sd': math.sqrt(s2), 'n': len(y), 'rank': rank}


def families(A, meta):
    """{(group, 'ip'|'oop'): [(label, [role ids])]}: the roles of a slot group and phase that share places, linked through
    the places where the game allows them. Only contrasts within a family are measured: a family's role terms add up
    to its number of places, which the match constants absorb (e.g. AM: the wingers' roles at AML/AMR, the central
    roles at AMC)."""
    par, pos = {}, collections.defaultdict(set)
    def find(x):
        while par.setdefault(x, x) != x: x = par[x]
        return x
    for m in meta['matches']:
        t = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default)['teams'][m['side']]
        for ph, key in ((0, 'ip'), (1, 'oop')):
            for j, (i, g) in enumerate(m['xi']):
                if g == 'GK': continue
                opts = m['options'][ph][j]
                for r in opts: find((g, key, r))
                for r in opts[1:]: par[find((g, key, r))] = find((g, key, opts[0]))
                pp = t['phases'][ph][j]['position']; pos[(g, key, opts[0])].add(POS.get(pp, str(pp)) if isinstance(pp, int) else str(pp))
    fam = collections.defaultdict(list); where = collections.defaultdict(set)
    for x in list(par): fam[find(x)].append(x[2])
    for (g, key, r), ps in pos.items(): where[find((g, key, r))] |= ps
    out = collections.defaultdict(list)
    for root, rs in sorted(fam.items()):
        out[root[:2]].append(('/'.join(sorted(where[root])), sorted(rs)))
    return out


def contrasts(f, terms, ref):
    """{role: (estimate, SE)}: for each role, sum_t w_t b_t minus the mean of the same over the roles in `ref`.
    terms: {role: {term name: weight}}. SEs from the fit's covariance (the pseudo-inverse's, valid for these
    estimable contrasts)."""
    import numpy as np
    idx = {nm: i for i, nm in enumerate(f['names'])}; b = np.array(f['b']); cov = np.array(f['cov']); out = {}
    def vec(ws):
        v = np.zeros(len(b))
        for nm, w in ws.items():
            if nm in idx: v[idx[nm]] += w
        return v
    mean = sum(vec(terms[r]) for r in ref) / len(ref)
    for r, ws in terms.items():
        c = vec(ws) - mean; out[r] = (float(c @ b), float(math.sqrt(max(0.0, c @ cov @ c))))
    return out


def report_c(a):
    import study38_any_slot as S38, study42_role_fit as S42, study
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); rows = rows_c(out, meta); gr = json.loads((out / 'game_roles.json').read_text())
    A = study.app(); name = lambda ph, r: gr[f'{ph}|{r}']['name']
    rn = sorted({nm for r in rows for nm in r['x']}); f = fe_ols(rows, rn, 'xPts'); fams = families(A, meta)
    # Study 42 on the same footing: its 'roles' fit, roles by id
    s42 = ROOT / 'runs/study42-role-fit'; m42, rows42, _ = S42.load(s42)
    lab2id = {(v['phase'], v['label']): k for k, v in A.ROLES.items()}
    rid = lambda nm: lab2id[(0 if nm.split('|')[2] == 'ip' else 1, nm.split('|')[3])]
    for r in rows42:
        r['x'] = {(f"R|{nm.split('|')[1]}|{nm.split('|')[2]}|{rid(nm)}" if nm.startswith('R|') else nm): v for nm, v in r['x'].items()}
    rn42 = sorted({nm for r in rows42 for nm in r['x'] if nm.startswith('R|')}); f42 = fe_ols(rows42, rn42 + ['pos', 'role', 'rule'], 'xPts')
    L = [f"# {meta['title']}", '', f"{len(rows)} replays of {len(meta['matches'])} saved matches, each configuration on its own seed; everyone fit, the men "
         "as saved, the saved tactic otherwise, the assistant managing. One fit with a constant per saved match, a term for each role at each slot "
         "group and phase, and for each role a term for its duty at 0 (\"none\") rather than the game's. xPts a game for one slot, against the mean of the "
         "roles drawn in both studies among the roles that share its places (its family: e.g. the wingers' roles at AML/AMR, the central roles at AMC; "
         "roles of different families are not comparable, because each match fixes how many places each family has); SE in brackets; |t| ≥ 2 marked *. "
         f"Fit: {f['n']} replays, {len(f['names'])} terms, rank {f['rank']}; Study 42 refit: {f42['n']} replays.", '']
    an = {'roles': {}}; groups = sorted({(nm.split('|')[1], nm.split('|')[2]) for nm in rn if nm.startswith('R|')})
    held, tested, duty_hits = [], 0, []
    t_ = lambda e: e[0] / e[1] if e[1] else 0.0
    for (g, key), where, fr in ((gk, w, fr) for gk in groups for w, fr in fams[gk]):
        ph = 0 if key == 'ip' else 1
        roles = sorted(nm.split('|')[3] for nm in rn if nm.startswith(f'R|{g}|{key}|') and nm.split('|')[3] in fr)
        r42 = sorted(nm.split('|')[3] for nm in rn42 if nm.startswith(f'R|{g}|{key}|') and nm.split('|')[3] in fr)
        common = [r for r in roles if r in r42] or roles
        game = contrasts(f, {r: {f'R|{g}|{key}|{r}': 1} for r in roles}, common)
        none = contrasts(f, {r: {f'R|{g}|{key}|{r}': 1, f'D|{g}|{key}|{r}': 1} for r in roles}, common)
        pooled = contrasts(f, {r: {f'R|{g}|{key}|{r}': 1, f'D|{g}|{key}|{r}': 0.5} for r in roles}, common)
        dd = {r: S38.get(f, f'D|{g}|{key}|{r}') for r in roles}
        old = contrasts(f42, {r: {f'R|{g}|{key}|{r}': 1} for r in r42}, [r for r in r42 if r in roles] or r42) if len(r42) > 1 else {}
        L += [f"## {g} ({where}), {'in' if key == 'ip' else 'out of'} possession", '',
              "| Role | at the game's duty | at duty none | pooled over the two | none − game's duty | Study 42 | holds in both | the two runs weighted |", '|---|---|---|---|---|---|---|---|']
        for r in roles:
            e1, e0, ep, dv = game[r], none[r], pooled[r], dd[r]; o = old.get(r)
            mark = lambda e: f"{e[0]:+.3f} ({e[1]:.3f}){' *' if abs(t_(e)) >= 2 else ''}"
            hold = ''; comb = ''
            if o:
                tested += 1; ok = abs(t_(ep)) >= 2 and abs(t_(o)) >= 2 and (ep[0] > 0) == (o[0] > 0); hold = 'yes' if ok else ''
                if ok:
                    w1, w2 = 1 / ep[1] ** 2, 1 / o[1] ** 2; comb = f"{(ep[0] * w1 + o[0] * w2) / (w1 + w2):+.3f} ({math.sqrt(1 / (w1 + w2)):.3f})"
                    held.append((g, key, r, ep, o))
            if abs(t_(dv)) >= 2: duty_hits.append((g, key, r, dv))
            an['roles'][f'{g}|{key}|{r}'] = {'name': name(ph, r), 'places': where, 'game_duty': e1, 'none': e0, 'pooled': ep, 'none_minus_game': dv, 'study42': o, 'holds': bool(hold)}
            L.append(f"| {name(ph, r)} | {mark(e1)} | {mark(e0)} | {mark(ep)} | {mark(dv)} | {mark(o) if o else 'not drawn'} | {hold} | {comb} |")
        L.append('')
    ndty = sum(1 for nm in rn if nm.startswith('D|'))
    L += ['## Summary', '', f"- Roles at a group and phase in both runs: {tested}; holding in both (same sign, |t| ≥ 2 in each, pooled over duties here): {len(held)}.",
          f"- A role's duty at none rather than the game's moves its effect by 2 SE or more in {len(duty_hits)} of {ndty} roles "
          f"(about {0.046 * ndty:.0f} expected by chance): " + '; '.join(f"{g} {k} {name(0 if k == 'ip' else 1, r)} {v[0]:+.3f} ({v[1]:.3f})" for g, k, r, v in duty_hits), '']
    an['held'] = [list(h[:3]) for h in held]; an['duty_hits'] = [list(h[:3]) + [list(h[3])] for h in duty_hits]
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'analysis.json').write_text(json.dumps(an)); print('\n'.join(L))
    with open(out / 'configs.jsonl', 'w') as fh:
        for r in sorted(rows, key=lambda r: r['c']):
            m = meta['matches'][r['k']]; nums = {int(i): n for i, n in m['nums'].items()}; places = []
            for j, (i, g) in enumerate(m['xi']):
                cell = {'man': nums[i]}
                if g != 'GK':
                    (ri, di), (ro, do) = r['cfg']['ip'][str(j)], r['cfg']['oop'][str(j)]
                    cell.update(ip_role=name(0, ri), ip_duty=DUTY[di], oop_role=name(1, ro), oop_duty=DUTY[do])
                places.append(cell)
            fh.write(json.dumps({'config': r['c'], 'match': r['k'], 'places': places, 'xPts': round(r['xPts'], 5), 'xGF': round(r['xGF'], 4),
                                 'xGA': round(r['xGA'], 4), 'GF': r['GF'], 'GA': r['GA']}) + '\n')
    print(f'configs.jsonl ({len(rows)} configurations) written; men numbered as Study 42\'s roles_input.json')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    n = sub.add_parser('names'); n.add_argument('out'); n.add_argument('--cache', default=str(ROOT / 'runs/study45-role-choice'))
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--configs', type=int, default=24000); b.add_argument('--pilot', type=int, default=300); b.add_argument('--seed', type=int, default=45)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=10)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=10)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'names': names, 'build': build_c, 'pilot': pilot_c, 'run': run_c, 'report': report_c}[a.cmd](a)


if __name__ == '__main__': main()
