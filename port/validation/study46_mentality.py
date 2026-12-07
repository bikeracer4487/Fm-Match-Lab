"""Study 46: one fixed mentality, or a mentality sized to the opponent? And is the coach's advice worth following?

Your current squad from an FM27 save against every opponent of this season's fixtures, at that fixture's venue (the
matches optimise.py --save builds: the opponent's current players, its XI and tactic picked by its AI manager, which
also manages it during the match). Your saved tactic, the assistant making substitutions, your players' eight tactical
areas held at 70. Conditions, every one on the same seeds of every fixture (paired):

  M1..M7  your tactic at one mentality, Very defensive (1) to Very attacking (7), held for the whole match by the host
          (FM27_MAC_HOLD_MENTALITY): the in-match manager resets a side's mentality to Positive at kick-off and raises
          it when behind; the host undoes that every engine step and counts it;
  ASST    the assistant managing mentality as it does when the game plays your match (instant result): Positive at
          kick-off, then moved with the score.

The report: each mentality against your saved one; how the gain of each depends on the strength gap (the XIs' average
current ability) and the venue; then policies, each scored on seeds it was not chosen on (half the seeds choose, the
other half score, and the reverse): one fixed mentality for every match; a mentality per third of the fixtures by
strength gap and venue; the coach's advice where given (--advice: a JSON file {"Opponent@home": "Cautious", ...},
written from what the game recommends before each match); the best per fixture (an upper bound).

  P=port/validation/study46_mentality.py
  .venv/bin/python $P build runs/study46-mentality --save SAVE.fm --team "Your Club" [--seeds 20]
  .venv/bin/python $P pilot runs/study46-mentality --workers 6     # 3 fixtures x 8 conditions x 2 seeds; checks the hold
  .venv/bin/python $P run runs/study46-mentality --workers 6       # resumable
  .venv/bin/python $P report runs/study46-mentality [--advice private/coach_advice.json]
"""
import argparse, copy, hashlib, json, math, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'port/validation')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'src'))
import optimise   # builds the fixtures (sets up paths and the app environment)
from study import AREAS

NAMES = {1: 'Very defensive', 2: 'Defensive', 3: 'Cautious', 4: 'Balanced', 5: 'Positive', 6: 'Attacking', 7: 'Very attacking'}
CONDS = [f'M{m}' for m in NAMES] + ['ASST']
SEASON = 38
FAMILIARITY = 70


def label(c): return 'Assistant in-match' if c == 'ASST' else NAMES[int(c[1:])]


def xi_ca(t): v = [t['players'][i]['native_profile'].get('current_ability') or 0 for i in t['lineup'][:11]]; return sum(v) / max(1, len(v))


def build(a):
    out = Path(a.out).resolve(); (out / 'bins').mkdir(parents=True, exist_ok=True)
    ns = argparse.Namespace(out=str(out / 'search'), team=a.team, match=None, holdout=None, start_tactic=None, familiarity=FAMILIARITY,
                            save=str(Path(a.save).expanduser().resolve()), club=None, pool=1000, min_opponent_ca=0.0, seed=46, workers=6)
    S = optimise.Search(ns); A = S.A
    print(S.pool_note)
    fixtures, jobs = [], []
    for name, path, side in S.search:
        s, _, _ = S.bases[name]
        info = {'name': name, 'path': path, 'side': side, 'home': side == 0, 'ours_ca': round(xi_ca(s['teams'][side]), 1),
                'opp_ca': round(xi_ca(s['teams'][1 - side]), 1), 'saved_mentality': s['teams'][side]['mentality'],
                'opp_mentality': s['teams'][1 - side]['mentality']}
        info['gap'] = round(info['ours_ca'] - info['opp_ca'], 1)
        env = {'FM27_MAC_EXEC_FIELDS': ','.join(f'{side}:{o}={FAMILIARITY}' for o in AREAS)}
        tag = hashlib.sha1(name.encode()).hexdigest()[:8]; mine = []
        for c in CONDS:
            x = copy.deepcopy(s)
            if c != 'ASST': x['teams'][side]['mentality'] = int(c[1:])
            try: v = A.validate_scenario(x)
            except Exception as e: print('skipped', name, c, str(e)[:100]); break
            if c != 'ASST' and v['teams'][side]['mentality'] != int(c[1:]): print('skipped', name, c, 'mentality not kept'); break
            f = out / 'bins' / f'{c}_{tag}.bin'; f.write_bytes(A.encode_scenario(v))
            e = dict(env, FM27_MAC_HOLD_MENTALITY=f'{side}:{c[1:]}') if c != 'ASST' else env
            mine.append(['M46', f'{name}|{c}', path, str(f), e, a.seeds, 1])
        else:
            fixtures.append(info); jobs += mine
    (out / 'fixtures.json').write_text(json.dumps(fixtures, indent=1))
    (out / 'jobs_all.json').write_text(json.dumps(jobs))
    pilot_names = {f['name'] for f in sorted(fixtures, key=lambda f: f['gap'])[::max(1, len(fixtures) // 3)][:3]}
    (out / 'jobs_pilot.json').write_text(json.dumps([j[:5] + [2, 9001] for j in jobs if j[1].split('|')[0] in pilot_names]))
    gaps = sorted(f['gap'] for f in fixtures)
    print(f'{len(fixtures)} fixtures ({sum(f["home"] for f in fixtures)} at home); strength gap (our XI minus theirs, average CA) '
          f'{gaps[0]:+.0f} to {gaps[-1]:+.0f}, median {statistics.median(gaps):+.0f}; {len(jobs)} conditions, {len(jobs) * a.seeds} matches')


def play(out, which, workers):
    import overnight
    out = Path(out).resolve(); jobs = json.loads((out / f'jobs_{which}.json').read_text())
    (out / 'jobs.json').write_text(json.dumps(jobs)); overnight.run(out, workers)


def pilot(a):
    play(a.out, 'pilot', a.workers)
    rows = [json.loads(l) for l in open(Path(a.out) / 'results.jsonl') if json.loads(l)['seed'] >= 9001]
    fx = {f['name']: f for f in json.loads((Path(a.out) / 'fixtures.json').read_text())}
    bad = 0; xg = {}
    for r in rows:
        name, c = r['cond'].split('|'); side = fx[name]['side']; m = r.get('mentality'); held = r.get('mentality_held', {}).get(str(side))
        ch = [x for x in r.get('mentality_changes', []) if x[0] == side]
        if c != 'ASST':
            if not held or held[0] != int(c[1:]) or m[side] != [int(c[1:])] * 2 or ch:
                print('not held', r['cond'], r['seed'], held, m and m[side], ch[:3]); bad += 1
            else: print(f"{r['cond']} seed {r['seed']}: held, {held[1]} overrides (first at minute {held[2] / 240 if held[2] >= 0 else '-'})")
        else: print(f"{r['cond']} seed {r['seed']}: assistant, changes {ch[:4]}")
        xg.setdefault(c, []).append(r['xg'][side] - r['xg'][1 - side])
    print(f'{len(rows)} pilot matches, {bad} not held. xGD by condition (pilot, noisy):',
          ', '.join(f'{c} {sum(v) / len(v):+.2f}' for c, v in sorted(xg.items())))


def report(a):
    import numpy as np
    out = Path(a.out).resolve(); fx = {f['name']: f for f in json.loads((out / 'fixtures.json').read_text())}
    data = {}   # (name, cond) -> {seed: (xPts, xGD, pts, xGF, xGA)}
    for line in open(out / 'results.jsonl'):
        r = json.loads(line)
        if r['seed'] >= 9001: continue
        name, c = r['cond'].split('|'); s = fx[name]['side']; o = 1 - s; g, h = r['score'][s], r['score'][o]
        data.setdefault((name, c), {})[r['seed']] = (optimise.xpts(r['xg'][s], r['xg'][o]), r['xg'][s] - r['xg'][o],
                                                       3 if g > h else 1 if g == h else 0, r['xg'][s], r['xg'][o])
    names = sorted(n for n in fx if all((n, c) in data for c in CONDS))
    S = {n: sorted(set.intersection(*(set(data[(n, c)]) for c in CONDS))) for n in names}   # seeds each fixture finished under every condition
    L = []; say = L.append
    saved = statistics.mode(fx[n]['saved_mentality'] for n in names); ref = f'M{saved}'
    say('# Study 46: mentality against opponent strength'); say('')
    say(f'{len(names)} fixtures × {min(map(len, S.values()))}-{max(map(len, S.values()))} seeds per condition; your saved mentality: {NAMES[saved]}. Per game, against '
        f'{NAMES[saved]} held all match, on the same fixtures and seeds; t in brackets.'); say('')

    def diff(c, m):
        v = [data[(n, c)][sd][m] - data[(n, ref)][sd][m] for n in names for sd in S[n]]
        return sum(v) / len(v), statistics.stdev(v) / math.sqrt(len(v))
    say('| Condition | xPts | xGD | Points | xG for | xG against |'); say('|---|---|---|---|---|---|')
    for c in CONDS:
        cells = []
        for m in range(5):
            mu, se = diff(c, m); cells.append(f'{mu:+.3f} ({mu / se:+.1f})' if se else f'{mu:+.3f}')
        say(f'| {label(c)} | ' + ' | '.join(cells) + ' |')
    say('')

    # how the gain of each mentality depends on the strength gap and venue: per condition, least squares of the
    # per-fixture mean difference on [1, gap / 10, home]
    say('Gain against your saved mentality by fixture (xPts a game): at an even match away, change per 10 CA of strength '
        'in your favour, and at home. Standard errors from the fixtures (each a mean over its seeds).'); say('')
    say('| Condition | even, away | per +10 CA | home |'); say('|---|---|---|---|')
    X = np.array([[1, fx[n]['gap'] / 10, fx[n]['home']] for n in names], float)
    for c in CONDS:
        if c == ref: continue
        y = np.array([sum(data[(n, c)][sd][0] - data[(n, ref)][sd][0] for sd in S[n]) / len(S[n]) for n in names])
        w, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ w
        se = np.sqrt(np.diag(np.linalg.inv(X.T @ X) * (res @ res) / max(1, len(y) - 3)))
        say(f'| {label(c)} | ' + ' | '.join(f'{w[i]:+.3f} ({w[i] / se[i]:+.1f})' for i in range(3)) + ' |')
    say('')

    # policies, scored out of sample: choose on one half of the seeds, score on the other, and the reverse
    def mean(n, c, i):   # i: 0 or 1 for a half of the fixture's seeds, None for all
        ss = S[n] if i is None else S[n][i::2]; return sum(data[(n, c)][sd][0] for sd in ss) / len(ss)
    gaps = sorted(fx[n]['gap'] for n in names); cut = [gaps[len(gaps) // 3], gaps[2 * len(gaps) // 3]]   # thirds by gap
    third = lambda n: 0 if fx[n]['gap'] < cut[0] else 1 if fx[n]['gap'] < cut[1] else 2
    held = [c for c in CONDS if c != 'ASST']
    def fixed(ch, n): return max(held, key=lambda c: sum(mean(k, c, ch) for k in names))
    def band(ch, n):
        ks = [k for k in names if (third(k), fx[k]['home']) == (third(n), fx[n]['home'])]
        return max(held, key=lambda c: sum(mean(k, c, ch) for k in ks))
    def best(ch, n): return max(held, key=lambda c: mean(n, c, ch))
    advice = json.loads(Path(a.advice).read_text()) if a.advice else {}
    code = {v.lower(): k for k, v in NAMES.items()}
    def coach(ch, n):
        v = advice.get(n.split('-')[0]) or advice.get(n.split('-')[0].replace('_', ' '))
        return f'M{code[v.lower()]}' if v else None
    pol = {f'{NAMES[saved]}, always (your saved mentality)': lambda ch, n: ref,
           'Best single mentality, always': fixed,
           f'Best per third by strength gap (cuts at {cut[0]:+.0f} and {cut[1]:+.0f} CA) and venue': band,
           'The assistant, in-match (Positive, then moved with the score)': lambda ch, n: 'ASST',
           'The coach\'s advice (fixtures with advice only)': coach,
           'Best per fixture (upper bound, not a usable rule)': best}
    say(f'Policies, scored on seeds they were not chosen on (xPts a game; a season = {SEASON} games):'); say('')
    say('| Policy | xPts a game | against your saved (t) | per season | chose |'); say('|---|---|---|---|---|')
    for lab, f in pol.items():
        tot, gotx, chosen = [], [], {}
        for i in (0, 1):
            ch, sc = i, 1 - i
            for n in names:
                c = f(ch, n)
                if c is None: continue
                chosen[c] = chosen.get(c, 0) + 1; tot.append(mean(n, c, sc) - mean(n, ref, sc)); gotx.append(mean(n, c, sc))
        if len(tot) < 4: continue
        g = sum(tot) / len(tot); se = statistics.stdev(tot) / math.sqrt(len(tot))
        top = ', '.join(f'{label(c)} {k // 2}' for c, k in sorted(chosen.items(), key=lambda x: -x[1])[:3])
        say(f'| {lab} | {sum(gotx) / len(gotx):.3f} | {g:+.3f} ({g / se if se else 0:+.1f}) | {g * SEASON:+.1f} | {top} |')
    say('')
    say('Best mentality by third of the fixtures (all seeds; xPts a game at each level):'); say('')
    say('| Third | Gap (CA) | Venue | n | ' + ' | '.join(NAMES[int(c[1:])] for c in held) + ' | Assistant |'); say('|---' * (5 + len(held)) + '|')
    for t in range(3):
        for h in (True, False):
            ks = [k for k in names if third(k) == t and fx[k]['home'] == h]
            if not ks: continue
            g = [fx[k]['gap'] for k in ks]
            say(f'| {("largest gap", "middle", "smallest gap")[t]} | {min(g):+.0f} to {max(g):+.0f} | {"home" if h else "away"} | {len(ks)} | '
                + ' | '.join(f'{sum(mean(k, c, None) for k in ks) / len(ks):.2f}' for c in CONDS) + ' |')
    say('')
    (out / 'report.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--save', required=True); b.add_argument('--team', required=True)
    b.add_argument('--seeds', type=int, default=20)
    for k in ('pilot', 'run'):
        x = sub.add_parser(k); x.add_argument('out'); x.add_argument('--workers', type=int, default=6)
    t = sub.add_parser('report'); t.add_argument('out')
    t.add_argument('--advice', help='JSON {"Opponent@home": "Cautious", ...}: the coach\'s advice per fixture (name as in fixtures.json, before the season)')
    a = p.parse_args()
    if a.cmd == 'build': build(a)
    elif a.cmd == 'pilot': pilot(a)
    elif a.cmd == 'run': play(a.out, 'all', a.workers)
    else: report(a)


if __name__ == '__main__':
    main()
