"""Study 31: what one player's condition and match sharpness at kick-off are worth, by position, on your saved matches.

In each replay every starter of your team gets, independently: condition 100% (half the time) or 90, 85, 80, 70 or 60%
(a tenth each); sharpness 100% (half) or 90, 75, 60, 50 or 35% (a tenth each; both sharpness fields); every attribute
+3 (a quarter), unchanged (half) or -3 (a quarter), within 1-20. Substitutes start at 100% and are not changed; the
opponent is unchanged; your assistant manages the match. Each configuration is one saved match on its own seed. One
regression with a constant per saved match gives the cost of one player at each level (pooled outfield, goalkeeper,
and per position), the value of a point of every attribute, and whether the cost grows with the player's quality.

  .venv/bin/python port/validation/study31_player_condition.py build runs/study31 --team "Your Club" [--exclude Friendly]
        [--configs 15000] [--pilot 2000] [--seed 31]
  .venv/bin/python port/validation/study31_player_condition.py pilot runs/study31 [--workers 6]   # checks, then noise
  .venv/bin/python port/validation/study31_player_condition.py run runs/study31 [--workers 6]     # resumable
  .venv/bin/python port/validation/study31_player_condition.py report runs/study31 [--season-games 46]

Matches come from the backup of every match FM27 saved (src/match_backup.py). Results stay in the study folder; keep it
under the git-ignored runs/. Design: OUT/design.json (levels, attribute signs and realised shifts per starter).
"""
import argparse, copy, json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ('scripts', 'src', 'port/validation'): sys.path.insert(0, str(ROOT / p))
from random_study import GK_ONLY, GROUP_OF

CONDITION = (90, 85, 80, 70, 60)
SHARPNESS = (90, 75, 60, 50, 35)
STEP = 3                                    # in-game attribute points (stored values are x5, 5-100)
SKIP = {'LeftFoot', 'RightFoot'}
HIDDEN = {'Consistency', 'Dirtiness', 'ImportantMatches', 'InjuryProneness', 'Versatility'}   # not in the app's rating
OUTFIELD = ('FB', 'CB', 'DM', 'AM', 'ST')
GROUPS = ('GK',) + OUTFIELD
CONTROL_SEEDS = 20                          # every match also unchanged (all at 100%) on seeds 1-20, for the pilot check
NAME = re.compile(r'^(?P<home>.+)_v_(?P<away>.+)_(?P<seed>\d+)_VER_fm\.pkm$')


def level(rng, levels): return 100 if rng.random() < 0.5 else rng.choice(levels)


def draw(rng, n=11):
    """One configuration: per starter a condition level, a sharpness level and an attribute sign (-1, 0, +1)."""
    return {'cond': [level(rng, CONDITION) for _ in range(n)], 'sharp': [level(rng, SHARPNESS) for _ in range(n)],
            'sign': [rng.choice((-1, 0, 0, 1)) for _ in range(n)]}


def attribute_fields():
    """[(label, attribute id)] of the attributes shifted: the catalogue's, minus the feet and the hidden ones."""
    import study
    return [(label, aid) for aid, label in sorted(study.attribute_ids().values()) if label not in SKIP | HIDDEN]


def apply_config(base, side, xi, cfg, fields):
    """A copy of the scenario with one configuration applied to side's team; returns (scenario, realised mean attribute
    shift per starter in in-game points). xi = [(roster index, group)] in lineup order."""
    s = copy.deepcopy(base); t = s['teams'][side]; t['in_match'] = 'assistant'
    starters = {i for i, _ in xi}
    for i in range(t.get('roster_size', len(t['players']))):
        if i not in starters: t['players'][i]['native_profile'].update(condition=10000, sharpness=10000, sharpness_secondary=10000)
    shifts = []
    for j, (i, g) in enumerate(xi):
        p = t['players'][i]; c, sh = cfg['cond'][j] * 100, cfg['sharp'][j] * 100
        p['native_profile'].update(condition=c, sharpness=sh, sharpness_secondary=sh)
        used = [a for label, a in fields if g == 'GK' or label not in GK_ONLY]; total = 0
        for a in used:
            old = p['attributes'][a]; new = min(100, max(5, old + cfg['sign'][j] * STEP * 5)); p['attributes'][a] = new; total += (new - old) / 5
        shifts.append(total / len(used) if used else 0.0)
    return s, shifts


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
    found = sorted((m for m in exec_real.matches(a.team.replace(' ', '_')) if not any(x in m[1] for x in a.exclude)), key=lambda m: m[1])
    if not found: raise SystemExit(f'No saved matches of {a.team} (after --exclude) in {exec_real.SAVED}')
    A = study.app(); out.mkdir(parents=True, exist_ok=True); bins = out / 'bins'; bins.mkdir(exist_ok=True)
    matches, bases = [], []
    for name, path, side in found:
        b = A.validate_scenario(A.SAVED_MATCHES.open(path).default)
        xi = [(i, GROUP_OF[ns.position_group(ip)]) for i, ip, _ in ns.starters(b['teams'][side])]
        matches.append({'name': name, 'path': str(Path(path).resolve()), 'side': side, 'competition': Path(path).parent.name, 'xi': xi})
        bases.append(b)
    nfix = fixtures(matches)
    for m in matches: print(f"  {m['competition']}: {m['name']}")
    print(f'{len(matches)} saved matches, {nfix} different fixtures')
    if nfix < 10: print(f'WARNING: {nfix} different fixtures; the study design asks for at least 10')
    fields = attribute_fields(); rng = random.Random(a.seed); M = len(matches); configs, jobs, problems = [], [], []
    for k, m in enumerate(matches):
        s, _ = apply_config(bases[k], m['side'], m['xi'], {'cond': [100] * 11, 'sharp': [100] * 11, 'sign': [0] * 11}, fields)
        f = bins / f'control_{k}.bin'; f.write_bytes(A.encode_scenario(A.validate_scenario(s)))
        jobs.append(['P', f'C|{k}', m['path'], str(f), {}, CONTROL_SEEDS])
    for c in range(a.configs):
        k = c % M; m = matches[k]; d = draw(rng)
        s, shift = apply_config(bases[k], m['side'], m['xi'], d, fields); v = A.validate_scenario(s)
        if c < 50:   # the validator must keep every change
            for i, _ in m['xi']:
                want, got = s['teams'][m['side']]['players'][i], v['teams'][m['side']]['players'][i]
                if want['attributes'] != got['attributes'] or any(want['native_profile'][f] != got['native_profile'][f] for f in ('condition', 'sharpness', 'sharpness_secondary')):
                    problems.append(f'configuration {c}, roster index {i}: the validator changed the edited values')
        f = bins / f'{c}.bin'; f.write_bytes(A.encode_scenario(v)); seed = c // M + 1
        configs.append({'c': c, 'k': k, 'seed': seed, **d, 'shift': [round(x, 4) for x in shift]})
        jobs.append(['P', f'P|{c}|{k}', m['path'], str(f), {}, 1, seed])
        if c and c % 2000 == 0: print(f'built {c} of {a.configs}', flush=True)
    (out / 'design.json').write_text(json.dumps({'configs': configs}))
    (out / 'jobs_all.json').write_text(json.dumps(jobs)); (out / 'jobs.json').write_text(json.dumps(jobs))
    meta = {'title': "Study 31: one player's condition and sharpness", 'team': a.team, 'matches': matches, 'fixtures': nfix,
            'configs': a.configs, 'pilot': min(a.pilot, a.configs), 'control_seeds': CONTROL_SEEDS, 'seed': a.seed,
            'fields': [label for label, _ in fields], 'problems': problems}
    (out / 'meta.json').write_text(json.dumps(meta, indent=1))
    print(f'{a.configs} configurations and {M} control scenarios; {len(problems)} validator problems')
    for p in problems[:10]: print('  PROBLEM', p)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('out'); b.add_argument('--team', required=True)
    b.add_argument('--exclude', action='append', default=[], help='leave out matches whose path contains this text (repeatable)')
    b.add_argument('--configs', type=int, default=15000); b.add_argument('--pilot', type=int, default=2000); b.add_argument('--seed', type=int, default=31)
    a = p.parse_args(); {'build': build}[a.cmd](a)


if __name__ == '__main__':
    main()
