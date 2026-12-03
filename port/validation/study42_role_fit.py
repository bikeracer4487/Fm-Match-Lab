"""Study 42: does a player's fit to his role matter? (the lineup app's role score is 30% of every outfield rating,
`roleShare`, a derived number; Study 38's fit put it nearer 0.08, and the app's individual training advice picks roles.)

Study 37's 19 saved matches, the squads as saved, every player of the team at 100% condition and sharpness and 0
jadedness, the saved tactic, the assistant managing. One configuration a replay, each on its own seed. For each of the
ten outfield slots, independently:
  in-possession role      the saved one half the time, otherwise evenly another the game allows there;
  out-of-possession role  the same, drawn separately;
  the man                 the saved one two thirds of the time, otherwise a squad member's whole record (attributes,
                          profile, ratings, feet) copied in, as Study 38's "both".
A changed role takes its default duty and keeps the slot's player instructions that the new role allows (the game's own
rule, as the lab app's "game" mode); the others go back to the default.

The fits (a constant per saved match) set the result against the app's own scores for the man in the slot, from
private/app_select (app-roles): his position score and his role score for the roles drawn, each phase weighted as the
app weights it. The implied role share is b_role / (b_position + b_role). Dummies for each role at each slot group
take out what a role does whoever plays it.

  P=port/validation/study42_role_fit.py
  .venv/bin/python $P build runs/study42-role-fit [--configs 28000] [--pilot 300] [--seed 42]
  .venv/bin/python $P pilot runs/study42-role-fit --workers 6   # input check (roles in the engine's slots), results, differ
  .venv/bin/python $P run runs/study42-role-fit --workers 6
  .venv/bin/python $P report runs/study42-role-fit            # report.md, analysis.json, squads.json, configs.jsonl
"""
import argparse, copy, json, math, random, struct, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import study31_player_condition as S31, study37_real_swap as S37, study38_any_slot as S38, study41_app_lineup as S41

STUDY37 = ROOT / 'runs/study37-real-swap'
SELECT = ROOT / 'private/app_select'
SEASON = 46


def options(A, t):
    """Per phase and place, the role ids the game allows there in this formation (the saved role among them)."""
    return [[A.role_options(t['phases'][ph], ph, c['position']) for c in t['phases'][ph]] for ph in (0, 1)]


def set_role(A, s, side, ph, j, role):
    """Give the cell its new role at the default duty; reset the player instructions the new role does not allow."""
    c = s['teams'][side]['phases'][ph][j]; c['role'] = role; c['duty'] = '0'
    pol = A.cell_policy(side, ph, j, c, A.base_of(s))
    for g in A.PIS.values():
        v = c['instructions'][str(g['id'])]
        if v and (g['phase'] != ph or pol[v] != '0'): c['instructions'][str(g['id'])] = 0


def draw(rng, m, opts):
    """{'ip': {place: role id}, 'oop': {...}, 'man': {place: donor roster index}} for the changed slots."""
    d = {'ip': {}, 'oop': {}, 'man': {}}
    for j, (i, g) in enumerate(m['xi']):
        if g == 'GK': continue
        for ph, key in ((0, 'ip'), (1, 'oop')):
            if rng.random() < 0.5:
                others = [r for r in opts[ph][j] if r != m['roles'][ph][j]]
                if others: d[key][j] = rng.choice(others)
        if rng.random() < 1 / 3: d['man'][j] = rng.choice([p for p, _ in m['pool'] if p != i])
    return d


def configure(A, base, m, d):
    s = S38.copy_into(base, m['side'], m['xi'], {j: ('W', donor) for j, donor in d['man'].items()})
    s = S37.full_fitness(s, m['side'], m['xi'])
    for ph, key in ((0, 'ip'), (1, 'oop')):
        for j, r in d[key].items(): set_role(A, s, m['side'], ph, int(j), r)
    return A.validate_scenario(s)


def build(a):
    import study
    out = Path(a.out).resolve()
    if (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    src = json.loads((STUDY37 / 'meta.json').read_text())['matches']; matches, bases, roles_in = [], [], []
    for k, s in enumerate(src):
        b = A.validate_scenario(A.SAVED_MATCHES.open(s['path']).default); t = b['teams'][s['side']]; xi = [tuple(x) for x in s['xi']]
        m = {'path': s['path'], 'side': s['side'], 'competition': s.get('competition'), 'xi': xi, 'slots': s['slots'], 'pool': S38.squad(t, xi),
             'roles': [[c['role'] for c in t['phases'][ph]] for ph in (0, 1)]}
        nums = S38.number_map(m); m['nums'] = {str(i): n for i, n in nums.items()}; opts = options(A, t); m['options'] = opts
        m['labels'] = {r: A.ROLES[r]['label'] for ph in opts for o in ph for r in o}
        f = bins / f'control_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(S37.full_fitness(b, s['side'], xi))))
        sq = S41.squad_json(m, t, nums)
        roles_in.append({'match': k, 'players': sq['players'],
                         'slots': [{'place': j, 'ip_position': t['phases'][0][j]['position'], 'oop_position': t['phases'][1][j]['position'],
                                    'ip_roles': [A.ROLES[r]['label'] for r in opts[0][j]], 'oop_roles': [A.ROLES[r]['label'] for r in opts[1][j]]}
                                   for j, (i, g) in enumerate(xi) if g != 'GK']})
        matches.append(m); bases.append(b)
    (out / 'roles_input.json').write_text(json.dumps({'matches': roles_in}))
    print("running the app's role scores ...", flush=True)
    subprocess.run(['swift', 'run', '-c', 'release', '-q', 'app-roles', str(out / 'roles_input.json'), str(out / 'role_scores.json')], cwd=SELECT, check=True)
    # Roles the app's catalogue lacks at a position cannot be scored: they are not drawn (the saved roles all are scored).
    sc = {mm['match']: mm['scores'] for mm in json.loads((out / 'role_scores.json').read_text())['matches']}
    for k, m in enumerate(matches):
        known = next(iter(sc[k].values()))
        for ph, key in ((0, 'ip'), (1, 'oop')):
            for j, (i, g) in enumerate(m['xi']):
                if g == 'GK': continue
                m['options'][ph][j] = [r for r in m['options'][ph][j] if m['labels'][r] in known[str(j)][key]]
                if m['roles'][ph][j] not in m['options'][ph][j]: raise SystemExit(f'match {k} place {j}: the saved role {m["labels"][m["roles"][ph][j]]} has no app score')
    rng = random.Random(a.seed); jobs, configs = [], []
    for c in range(a.configs):
        k = c % len(matches); m = matches[k]; seed = c // len(matches) + 1; d = draw(rng, m, m['options'])
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(configure(A, bases[k], m, d)))
        configs.append({'c': c, 'k': k, 'seed': seed, **{key: {str(j): v for j, v in d[key].items()} for key in d}})
        jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, seed])
        if c and c % 4000 == 0: print(f'built {c} of {a.configs}', flush=True)
    meta = {'title': "Study 42: a player's fit to his role", 'matches': matches, 'configs': a.configs, 'pilot': a.pilot, 'seed': a.seed,
            'engine_commit': (SELECT / 'ENGINE_COMMIT').read_text().strip()}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'design.json').write_text(json.dumps({'configs': configs}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    print(f'{len(matches)} matches, {a.configs} configurations; roles missing from the app: {json.loads((out / "role_scores.json").read_text())["missing"]}')


def slot_role(A, dump_team, ph, j):
    """The role flags in the engine's tactical slot for lineup place j in phase ph."""
    native = dump_team['oop_map'][j] if ph else j
    raw = bytes.fromhex(dump_team['tactical_slots'][ph][native]); return struct.unpack_from('<Q', raw, 64)[0] & A.ROLE_MASK


def pilot(a):
    import overnight, study
    A = study.app(); out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); jobs = json.loads((out / 'jobs_all.json').read_text())
    design = json.loads((out / 'design.json').read_text())['configs']; n = meta['pilot']; d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = []; checked = 0
    for cfg in design[:6]:
        m = meta['matches'][cfg['k']]; side = m['side']
        got = S31.host_dump(m['path'], out / 'bins' / f"{cfg['c']}.bin", d / f"{cfg['c']}.json")['teams'][side]
        for ph, key in ((0, 'ip'), (1, 'oop')):
            for j, (i, g) in enumerate(m['xi']):
                if g == 'GK': continue
                want = cfg[key].get(str(j), m['roles'][ph][j]); have = slot_role(A, got, ph, j); checked += 1
                if have != int(A.ROLES[want]['flags']) & A.ROLE_MASK: bad.append(f"config {cfg['c']} phase {ph} place {j}: role flags {have:#x}, expected {A.ROLES[want]['label']}")
    print(f'Input check (6 configurations, {checked} cells): {len(bad)} mismatches'); [print('  ', x) for x in bad[:20]]
    seeds = {}
    for cfg in design[:n]: seeds[cfg['k']] = max(seeds.get(cfg['k'], 0), cfg['seed'])
    pj = jobs[:n] + [['P', f'C|{k}', meta['matches'][k]['path'], str(out / 'bins' / f'control_{k}.bin'), {}, s, 1] for k, s in seeds.items()]
    (out / 'jobs.json').write_text(json.dumps(pj))
    try: overnight.run(out, a.workers)
    finally: (out / 'jobs.json').write_text(json.dumps(jobs))
    rows = S31.rows_of(out); base = {(r['cond'].split('|')[1], r['seed']): r for r in rows if r['cond'].startswith('C|')}
    key = lambda r: (r['xg'], r['passes'], r['score']); played = diff = nb = 0; byc = {c['c']: c for c in design}
    for r in rows:
        if not r['cond'].startswith('P|'): continue
        played += 1; c, k = r['cond'].split('|')[1:]; b = base.get((k, r['seed'])); cfg = byc[int(c)]
        if b and (cfg['ip'] or cfg['oop'] or cfg['man']): nb += 1; diff += key(r) != key(b)
    print(f'Results for {played / n:.1%} of the {n} pilot configurations (need 98%)')
    print(f'Changed configurations that differ from the unchanged match on the same seed: {diff} of {nb} (need 99%)')
    ok = not bad and played >= 0.98 * n and nb and diff >= 0.99 * nb
    print('PILOT', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run(a):
    import overnight
    out = Path(a.out).resolve(); (out / 'jobs.json').write_text((out / 'jobs_all.json').read_text()); overnight.run(out, a.workers)


# ---- report ----
def load(out):
    import league
    meta = json.loads((out / 'meta.json').read_text()); design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}
    sc = json.loads((out / 'role_scores.json').read_text()); scores = {m['match']: m['scores'] for m in sc['matches']}; w = sc['ipWeight']
    fa = json.loads((ROOT / 'runs/study35-partA/analysis.json').read_text())['pooled']['xPts']; ids = S38.ids_by_label(); blind = S38.blind_values()
    import study
    A = study.app(); saved = []
    for m in meta['matches']:
        b = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default)
        saved.append([{'attributes': p['attributes'], 'profile': p['native_profile']} for p in b['teams'][m['side']]['players']])
    rows = []
    for r in S31.rows_of(out):
        if not r['cond'].startswith('P|'): continue
        c, k = map(int, r['cond'].split('|')[1:]); m = meta['matches'][k]; cfg = design[c]; me = m['side']; o = 1 - me
        nums = {int(i): n for i, n in m['nums'].items()}; lab = m['labels']; x = {}; sk = scores[k]
        add = lambda nm, v: x.__setitem__(nm, x.get(nm, 0.0) + v)
        for j, (i, g) in enumerate(m['xi']):
            if g == 'GK': continue
            ipr, oopr = cfg['ip'].get(str(j), m['roles'][0][j]), cfg['oop'].get(str(j), m['roles'][1][j])
            add(f'R|{g}|ip|{lab[ipr]}', 1.0); add(f'R|{g}|oop|{lab[oopr]}', 1.0)
            man = cfg['man'].get(str(j)); who = nums[man] if man is not None else nums[i]; own = nums[i]; ww = w[str(k)][str(j)]
            s_new, s_old = sk[str(who)][str(j)], sk[str(own)][str(j)]
            pos = lambda s: ww * s['pos'][0] + (1 - ww) * s['pos'][1]
            add('pos', pos(s_new) - pos(s_old))
            role_new = ww * s_new['ip'][lab[ipr]] + (1 - ww) * s_new['oop'][lab[oopr]]
            role_old = ww * s_old['ip'][lab[m['roles'][0][j]]] + (1 - ww) * s_old['oop'][lab[m['roles'][1][j]]]
            add('role', role_new - role_old)
            # the role part from the role change alone (the same man), and from the man alone (the saved roles)
            add('role_by_role', role_new - (ww * s_new['ip'][lab[m['roles'][0][j]]] + (1 - ww) * s_new['oop'][lab[m['roles'][1][j]]]))
            if man is not None:
                t = S38.slot_terms(m, j, 'W', man, saved[k], fa['b'], fa['names'], ids, blind); add('rule', t.get('rule', 0.0)); add('attr13b', t.get('attr13b', 0.0))
        rows.append({'c': c, 'k': k, 'x': x, 'cfg': cfg, 'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'xGD': r['xg'][me] - r['xg'][o],
                     'xGF': r['xg'][me], 'xGA': r['xg'][o], 'GF': r['score'][me], 'GA': r['score'][o],
                     'Pts': 3 if r['score'][me] > r['score'][o] else 1 if r['score'][me] == r['score'][o] else 0})
    return meta, rows, sc


def report(a):
    out = Path(a.out).resolve(); meta, rows, sc = load(out)
    L = [f"# {meta['title']}", '', f"{len(rows)} replays of {len(meta['matches'])} saved matches, each configuration on its own seed; a constant per "
         f"saved match in every fit; the app's scores from its engine at commit {meta.get('engine_commit')} (position and role scores 0-100, "
         f"phases weighted as the app weights them). SE in brackets.", '']
    an = {}
    rnames = sorted({nm for r in rows for nm in r['x'] if nm.startswith('R|')})
    fits = {'no_roles': S38.fe_ols(rows, ['pos', 'role', 'rule'], 'xPts'), 'roles': S38.fe_ols(rows, rnames + ['pos', 'role', 'rule'], 'xPts'),
            'split': S38.fe_ols(rows, rnames + ['pos', 'role', 'role_by_role', 'rule'], 'xPts')}
    an['fits'] = {k: {kk: v for kk, v in f.items() if kk != 'cov'} for k, f in fits.items()}
    L += ["## The app's scores against the results (xPts a game per score point, summed over the slots)", '',
          '| Fit | Position score (SE) | Role score (SE) | t (role) | Implied role share (SE) | Familiarity rule (slope, SE) |', '|---|---|---|---|---|---|']
    for fn, f in fits.items():
        bp, sp = S38.get(f, 'pos'); br, sr = S38.get(f, 'role'); bru, sru = S38.get(f, 'rule')
        import numpy as np
        ip_, ir_ = f['names'].index('pos'), f['names'].index('role'); cov = np.array(f['cov'])
        share = br / (bp + br); gp, gr = -br / (bp + br) ** 2, bp / (bp + br) ** 2
        sse = math.sqrt(max(0, gp * gp * cov[ip_, ip_] + gr * gr * cov[ir_, ir_] + 2 * gp * gr * cov[ip_, ir_]))
        an[f'share|{fn}'] = [share, sse]
        L.append(f'| {fn} | {bp:+.5f} ({sp:.5f}) | {br:+.5f} ({sr:.5f}) | {br / sr:+.1f} | {share:.2f} ({sse:.2f}) | {bru:+.2f} ({sru:.2f}) |')
    b2, s2 = S38.get(fits['split'], 'role_by_role')
    L += ['', f"- In 'split' the role score's change is also entered as the part that comes from the role drawn for the same man: "
          f"{b2:+.5f} ({s2:.5f}) beside the total. Near 0 means a man's fit to a role counts the same whether the role or the man changed.",
          f"- The app's own shares: position {sc['positionShare']:.2f}, role {sc['roleShare']:.2f}.", '']
    # what the roles themselves do in this tactic
    f = fits['roles']; groups = sorted({nm.split('|')[1] for nm in rnames})
    L += ['## What each role does at each slot group, whoever plays it (xPts a game for one slot, against the group\'s mean role; |t| ≥ 2 marked)', '']
    for g in groups:
        for ph in ('ip', 'oop'):
            nms = [nm for nm in rnames if nm.split('|')[1] == g and nm.split('|')[2] == ph and nm in f['names']]
            if len(nms) < 2: continue
            bs = [S38.get(f, nm) for nm in nms]; mean = sum(b for b, _ in bs) / len(bs)
            cells = [f"{nm.split('|')[3]} {b - mean:+.3f} ({se:.3f}){' *' if abs((b - mean) / se) >= 2 else ''}" for nm, (b, se) in zip(nms, bs)]
            L.append(f"- **{g}, {'in' if ph == 'ip' else 'out of'} possession:** " + '; '.join(cells))
    L += ['', '## Goals for and against (no_roles fit)', '', '| Outcome | position | role | rule |', '|---|---|---|---|']
    for yn in ('xGD', 'xGF', 'xGA', 'GF', 'GA', 'Pts'):
        fy = S38.fe_ols(rows, ['pos', 'role', 'rule'], yn); L.append(f'| {yn} | ' + ' | '.join(f'{S38.get(fy, t)[0]:+.4f} ({S38.get(fy, t)[1]:.4f})' for t in ('pos', 'role', 'rule')) + ' |')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); (out / 'analysis.json').write_text(json.dumps(an)); print('\n'.join(L))
    write_data(out, meta, rows)


def write_data(out, meta, rows):
    """configs.jsonl for the lineup app's own fit (no names): per configuration and place, the man (numbered as Study 38's
    squads.json, which role_scores.json and roles_input.json also use) and the two roles."""
    with open(out / 'configs.jsonl', 'w') as f:
        for r in sorted(rows, key=lambda r: r['c']):
            m = meta['matches'][r['k']]; nums = {int(i): n for i, n in m['nums'].items()}; lab = m['labels']; cfg = r['cfg']; places = []
            for j, (i, g) in enumerate(m['xi']):
                man = cfg['man'].get(str(j)); places.append({'man': nums[man] if man is not None else nums[i],
                                                             'ip_role': lab.get(cfg['ip'].get(str(j), m['roles'][0][j]), m['roles'][0][j]),
                                                             'oop_role': lab.get(cfg['oop'].get(str(j), m['roles'][1][j]), m['roles'][1][j])})
            f.write(json.dumps({'config': r['c'], 'match': r['k'], 'places': places, 'xPts': round(r['xPts'], 5), 'xGF': round(r['xGF'], 4),
                                'xGA': round(r['xGA'], 4), 'GF': r['GF'], 'GA': r['GA']}) + '\n')
    print(f'configs.jsonl ({len(rows)} configurations) written; players and slots are in roles_input.json')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--configs', type=int, default=28000); b.add_argument('--pilot', type=int, default=300); b.add_argument('--seed', type=int, default=42)
    pl = sub.add_parser('pilot'); pl.add_argument('out'); pl.add_argument('--workers', type=int, default=6)
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
