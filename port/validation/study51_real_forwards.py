"""Study 51: real forwards in the forward slots (Study 38's method, on the forward slots only).

Between real forwards, is the better man worth more at striker than at wide or central attacking midfield, and does
the forward with more Finishing score more than his other attributes predict?

Saved matches: Study 38's 19 and Study 48's fixtures (friendlies left out), each once. The squads as saved, every
player at 100% condition and sharpness and 0 jadedness, the saved tactic, the assistant managing. One configuration a
replay, each on its own seed. Each forward slot (in-possession position striker, wide attacking midfield or attacking
midfield centre), independently: unchanged half the time; otherwise its man takes the attributes and profile (Study
38's kind A: everything but position ratings, feet, fitness and cohesion) of another member of the match-day squad who
is rated 15 or more at striker or at an attacking midfield position, drawn evenly. The slot keeps its own man's
position ratings and feet, so no familiarity changes. Every other slot is as saved.

  P=port/validation/study51_real_forwards.py
  .venv/bin/python $P build runs/s51 [--configs 40000] [--dry]   # --dry: only the expected standard errors
  .venv/bin/python $P pilot runs/s51                # the engine's input for eight configurations
  .venv/bin/python $P run runs/s51 [--workers 10]   # resumable
  .venv/bin/python $P report runs/s51               # report.md, and squads.json and configs.jsonl for the app (Study 38's format)

Results stay in the study folder under the git-ignored runs/.
"""
import argparse, json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ('scripts', 'src', 'port/validation'): sys.path.insert(0, str(ROOT / p))
import study31_player_condition as S31, study37_real_swap as S37, study38_any_slot as S38

SOURCES = ('study37-real-swap', 's48a', 's48b', 's48c')   # run folders whose meta.json lists saved matches
FORWARD = {12: 'ST', 9: 'W', 11: 'W', 10: 'AMC'}          # the slot's kind, by its in-possession position
KINDS = ('ST', 'W', 'AMC'); NAME = {'ST': 'striker', 'W': 'wide attacking midfield', 'AMC': 'attacking midfield centre', 'other': 'wide and central attacking midfield'}
SEASON = 38; SD_XPTS = 0.527
MEASURES = (('xPts', 'expected points'), ('Pts', 'real points'), ('GF', 'goals for'), ('GF-xGF', 'goals minus xG'))


def sources(exclude):
    seen, out = set(), []
    for name in SOURCES:
        f = ROOT / 'runs' / name / 'meta.json'
        if not f.exists(): continue
        for m in json.loads(f.read_text())['matches']:
            if m['path'] in seen or (m.get('competition') or '') in exclude: continue
            seen.add(m['path']); out.append({'path': m['path'], 'side': m['side'], 'competition': m.get('competition'), 'study38': name == SOURCES[0]})
    return out


def predictions(m, saved, ch):
    """Study 13b's predicted change in expected points a game, by the kind of the changed slot."""
    ids = S38.ids_by_label(); x = {}
    for j, (_, donor) in ch.items():
        j = int(j); me = m['xi'][j][0]; g = m['xi'][j][1]; T = FORWARD[m['slots'][j][0]]
        x[T] = x.get(T, 0.0) + sum(v.get(g, 0) * (saved[donor]['attributes'][ids[lab]] - saved[me]['attributes'][ids[lab]]) / 5 / 38 for lab, v in S37.VALUES_13B.items())
    return x


def build(a):
    import study, neutral_study as ns
    out = Path(a.out).resolve()
    if not a.dry and (out / 'results.jsonl').exists(): raise SystemExit(f'{out} already has results; build a new study in a new folder')
    A = study.app(); bins = out / 'bins'
    if not a.dry: bins.mkdir(parents=True, exist_ok=True)
    matches, bases = [], []
    for s in sources(set(a.exclude)):
        b = A.validate_scenario(A.SAVED_MATCHES.open(s['path']).default); t = b['teams'][s['side']]; st = ns.starters(t)
        xi = [(i, S31.GROUP_OF[ns.position_group(ip)]) for i, ip, _ in st]; slots = [(ns.rating_index(ip), ns.rating_index(op)) for _, ip, op in st]
        pool = S38.squad(t, xi); fw = [i for i, _ in pool if max(t['players'][i]['attributes'][r] for r in FORWARD) >= 15]
        fslots = [j for j, sl in enumerate(slots) if sl[0] in FORWARD]
        if not fslots or len(fw) < 2: continue
        nat = {i: S38.natural_group(t['players'][i]['attributes'][:15], xi[j][1] if j is not None else None) for i, j in pool}
        matches.append({**s, 'xi': xi, 'slots': slots, 'pool': pool, 'natural': {str(i): v for i, v in nat.items()}, 'forwards': fw, 'forward_slots': fslots})
        bases.append(b)
        if not a.dry:
            f = bins / f'control_{len(matches) - 1}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(S37.full_fitness(b, s['side'], xi))))
    rng = random.Random(a.seed); configs, jobs = [], []; sums = {}
    for c in range(a.configs):
        k = c % len(matches); m = matches[k]; seed = c // len(matches) + 1; ch = {}
        for j in m['forward_slots']:
            if rng.random() < 0.5: ch[j] = ('A', rng.choice([i for i in m['forwards'] if i != m['xi'][j][0]]))
        configs.append({'c': c, 'k': k, 'seed': seed, 'changes': {str(j): list(v) for j, v in ch.items()}})
        saved = [{'attributes': p['attributes']} for p in bases[k]['teams'][m['side']]['players']]
        for T, v in predictions(m, saved, ch).items(): sums.setdefault(k, {}).setdefault(T, []).append(v)
        for T in KINDS: sums.setdefault(k, {}).setdefault(T, [])
        if a.dry: continue
        s = S37.full_fitness(S38.copy_into(bases[k], m['side'], m['xi'], ch), m['side'], m['xi'])
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s))); jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, seed])
        if c and c % 5000 == 0: print(f'built {c} of {a.configs}', flush=True)
    per = a.configs / len(matches); ss = {T: 0.0 for T in KINDS}   # the predictor's sum of squares within match (unchanged replays count as 0)
    for k, d in sums.items():
        for T in KINDS:
            v = d[T]; mean = sum(v) / per; ss[T] += sum((x - mean) ** 2 for x in v) + (per - len(v)) * mean ** 2
    print(f"{len(matches)} saved matches ({sum(m['study38'] for m in matches)} of Study 38's), {a.configs} configurations; forward slots a match: "
          + ', '.join(f"{NAME[T]} {sum(FORWARD[m['slots'][j][0]] == T for m in matches for j in m['forward_slots']) / len(matches):.2f}" for T in KINDS)
          + f"; forwards in the match-day squad {min(len(m['forwards']) for m in matches)} to {max(len(m['forwards']) for m in matches)}")
    print('Expected SE of the slope of Study 13b\'s prediction: ' + ', '.join(f"{NAME[T]} {SD_XPTS / math.sqrt(ss[T]):.3f}" for T in KINDS if ss[T])
          + f"; wide and central together {SD_XPTS / math.sqrt(ss['W'] + ss['AMC']):.3f}")
    if a.dry: return
    meta = {'title': 'Study 51: real forwards in the forward slots', 'matches': matches, 'configs': a.configs, 'seed': a.seed}
    (out / 'meta.json').write_text(json.dumps(meta)); (out / 'design.json').write_text(json.dumps({'configs': configs})); (out / 'jobs.json').write_text(json.dumps(jobs))


def pilot(a):
    out = Path(a.out).resolve(); meta = json.loads((out / 'meta.json').read_text()); design = json.loads((out / 'design.json').read_text())['configs']
    d = out / 'pilot_dumps'; d.mkdir(exist_ok=True); bad = 0; done = 0
    for cfg in design:
        if not cfg['changes']: continue
        m = meta['matches'][cfg['k']]; nat = S31.host_dump(m['path'], out / 'bins' / f"control_{cfg['k']}.bin", d / f"control_{cfg['k']}.json")
        got = S31.host_dump(m['path'], out / 'bins' / f"{cfg['c']}.bin", d / f"{cfg['c']}.json")
        msgs = S38.input_mismatches(m, cfg['changes'], got, nat); bad += len(msgs); done += 1
        print(f"configuration {cfg['c']} (match {cfg['k']}, {len(cfg['changes'])} slots changed): {len(msgs)} mismatches" + ''.join(f'\n  {x}' for x in msgs[:5]))
        if done == 8: break
    print('PILOT', 'PASS' if not bad else 'FAIL'); sys.exit(0 if not bad else 1)


def run(a):
    import overnight
    overnight.run(Path(a.out).resolve(), a.workers)


def load(out):
    import study, league
    meta = json.loads((out / 'meta.json').read_text()); design = {d['c']: d for d in json.loads((out / 'design.json').read_text())['configs']}
    A = study.app(); names = S37.attribute_names(); ids = S38.ids_by_label(); blind = S38.blind_values()
    fa = json.loads((ROOT / 'runs/study35-partA/analysis.json').read_text())['pooled']['xPts']
    gk_only = {'Handling', 'AerialReach', 'CommandOfArea', 'Communication', 'Kicking', 'Throwing', 'OneOnOnes', 'Reflexes', 'RushingOut', 'TendencyToPunch', 'Eccentricity'}
    S38.OWN_FIT_IDS[:] = [aid for aid, lab in sorted(names.items()) if aid not in S37.RATINGS and lab not in gk_only]
    saved = []
    for m in meta['matches']:
        b = A.validate_scenario(A.SAVED_MATCHES.open(m['path']).default)
        saved.append([{'attributes': p['attributes'], 'profile': p['native_profile']} for p in b['teams'][m['side']]['players']])
    rows = []
    for r in S31.rows_of(out):
        if not r['cond'].startswith('P|'): continue
        c, k = map(int, r['cond'].split('|')[1:]); m = meta['matches'][k]; cfg = design[c]; me = m['side']; o = 1 - me; x = {}
        add = lambda nm, v: x.__setitem__(nm, x.get(nm, 0.0) + v)
        for js, (kind, donor) in cfg['changes'].items():
            j = int(js); T = FORWARD[m['slots'][j][0]]; t = S38.slot_terms(m, j, kind, donor, saved[k], fa['b'], fa['names'], ids, blind)
            for grp in {T, 'ST' if T == 'ST' else 'other'}:
                add(f'v13|{grp}', t['attr13b']); add(f'ca|{grp}', t['ca'] / 10); add(f'n|{grp}', 1.0)
                for aid, dl in t['attrs'].items():
                    if dl: add(f'{names[aid]}|{grp}', dl)
        gf, ga = r['score'][me], r['score'][o]
        rows.append({'c': c, 'k': k, 'seed': r['seed'], 'x': x, 'changes': cfg['changes'], 'minutes': S31.starter_minutes(r, me, [tuple(v) for v in m['xi']]),
                     'new': not m['study38'], 'xPts': league.xpts(r['xg'][me], r['xg'][o]), 'Pts': 3 if gf > ga else 1 if gf == ga else 0, 'xGF': r['xg'][me],
                     'xGA': r['xg'][o], 'GF': gf, 'GA': ga, 'GF-xGF': gf - r['xg'][me]})
    return meta, rows, saved


def ratio(f, p, q):
    """b_p / b_q with its SE (delta method) from an S38.fe_ols fit."""
    (bp, sp), (bq, sq) = S38.get(f, p), S38.get(f, q); i, j = f['names'].index(p), f['names'].index(q); cpq = f['cov'][i][j]
    r = bp / bq; return r, abs(r) * math.sqrt(max(0.0, (sp / bp) ** 2 + (sq / bq) ** 2 - 2 * cpq / (bp * bq)))


def report(a):
    out = Path(a.out).resolve(); meta, rows, saved = load(out); names = S37.attribute_names(); M = meta['matches']
    L = [f"# {meta['title']}", '', f"{len(rows)} replays of {len(M)} saved matches ({sum(m['study38'] for m in M)} of Study 38's), each configuration on its own seed; a constant per "
         "saved match in every fit; standard errors in brackets.", '',
         'Slots changed: ' + ', '.join(f"{NAME[T]} {sum(r['x'].get(f'n|{T}', 0) for r in rows):.0f}" for T in KINDS), '']
    def slopes(title, sel, term, unit):
        R = [r for r in rows if sel(r)]; out_ = [f'**{title}** ({len(R)} replays)', '', f'| Outcome | Striker slots | Wide and central attacking midfield | Striker ÷ the others (SE) | Difference (SE, t) | Wide | Central |', '|---|---|---|---|---|---|---|']
        for key, nm in MEASURES:
            f = S38.fe_ols(R, [f'{term}|ST', f'{term}|other'], key); (bs, ss), (bo, so) = S38.get(f, f'{term}|ST'), S38.get(f, f'{term}|other')
            i, j = f['names'].index(f'{term}|ST'), f['names'].index(f'{term}|other'); sd = math.sqrt(ss ** 2 + so ** 2 - 2 * f['cov'][i][j]); rt, rs = ratio(f, f'{term}|ST', f'{term}|other')
            g = S38.fe_ols(R, [f'{term}|ST', f'{term}|W', f'{term}|AMC'], key); w, c = S38.get(g, f'{term}|W'), S38.get(g, f'{term}|AMC')
            out_.append(f'| {nm} | {bs:+.3f} ({ss:.3f}) | {bo:+.3f} ({so:.3f}) | {rt:.2f} ({rs:.2f}) | {bs - bo:+.3f} ({sd:.3f}, t {(bs - bo) / sd:+.1f}) | {w[0]:+.3f} ({w[1]:.3f}) | {c[0]:+.3f} ({c[1]:.3f}) |')
        return out_ + ['', unit, '']
    L += ["## Study 13b's values: the slope by the kind of slot", '']
    for title, sel in (('All saved matches', lambda r: True), ("Study 38's saved matches", lambda r: not r['new']), ('The newer fixtures', lambda r: r['new'])):
        L += slopes(title, sel, 'v13', "The outcome's change for each expected point a game Study 13b's values predict from the donor's attributes against the own man's; 1 for expected points means the values are right in size.")
    L += ['## Current ability: the slope by the kind of slot', '']
    L += slopes('All saved matches', lambda r: True, 'ca', "The outcome's change a game for 10 points of current ability of the donor over the own man.")
    # Finishing
    fin = 'Finishing'; others = sorted({nm.split('|')[0] for r in rows for nm in r['x'] if '|' in nm and nm.split('|')[0] not in ('v13', 'ca', 'n', fin)})
    L += ['## Finishing among these men (one level in one player, a season of 38 matches)', '', '| Fit | Outcome | Striker slots | Wide and central attacking midfield |', '|---|---|---|---|']
    for label, extra in (('Finishing alone', []), ("with Study 13b's prediction", ['v13|ST', 'v13|other']), ('with every other attribute', [f'{o}|{g}' for o in others for g in ('ST', 'other')])):
        for key, nm in (('GF-xGF', 'goals minus xG'), ('GF', 'goals for'), ('Pts', 'real points'), ('xPts', 'expected points')):
            f = S38.fe_ols(rows, [f'{fin}|ST', f'{fin}|other'] + extra, key); (bs, ss), (bo, so) = S38.get(f, f'{fin}|ST'), S38.get(f, f'{fin}|other')
            L.append(f'| {label} | {nm} | {SEASON * bs:+.3f} ({SEASON * ss:.3f}, t {bs / ss:+.1f}) | {SEASON * bo:+.3f} ({SEASON * so:.3f}, t {bo / so:+.1f}) |')
    import numpy as np
    d = np.array([abs(dl) for r in rows for nm, dl in r['x'].items() if nm == f'{fin}|ST'])
    men = {(M[r['k']]['path'], dn) for r in rows for _, (_, dn) in r['changes'].items()}
    L += ['', f"Finishing differences at striker slots: mean size {d.mean() if len(d) else 0:.1f} levels a changed replay; {len(men)} donor and saved-match pairs.", '']
    (out / 'report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))
    S38.write_data(out, meta, rows, saved); f = out / 'squads.json'; doc = json.loads(f.read_text()); doc['study'] = 'FM27 Match Lab Study 51'; f.write_text(json.dumps(doc, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--configs', type=int, default=40000); b.add_argument('--seed', type=int, default=51)
    b.add_argument('--exclude', nargs='*', default=['Friendly']); b.add_argument('--dry', action='store_true')
    pl = sub.add_parser('pilot'); pl.add_argument('out')
    r = sub.add_parser('run'); r.add_argument('out'); r.add_argument('--workers', type=int, default=10)
    t = sub.add_parser('report'); t.add_argument('out')
    a = p.parse_args(); {'build': build, 'pilot': pilot, 'run': run, 'report': report}[a.cmd](a)


if __name__ == '__main__': main()
