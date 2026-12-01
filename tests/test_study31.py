"""Study 31 (one player's condition and sharpness at random levels on saved matches): design, scenario edits, analysis.
Run: .venv/bin/python -m unittest tests.test_study31"""
import argparse, copy, random, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in ('src', 'scripts', 'port/validation'): sys.path.insert(0, str(ROOT / p))
import study31_player_condition as S

HAVE_CATALOG = (ROOT / 'private/catalog.json').is_file()
GROUPS = ['GK', 'FB', 'CB', 'CB', 'FB', 'DM', 'DM', 'AM', 'AM', 'ST', 'ST']
XI = [(i, g) for i, g in enumerate(GROUPS)]
ID1, ID2, REFLEXES = 20, 21, 22   # attribute ids used by the synthetic tests


def team():
    players = [{'attributes': [10] * 15 + [50] * 54,
                'native_profile': {'condition': 9000, 'sharpness': 7565, 'sharpness_secondary': 7565}} for _ in range(18)]
    return {'players': players, 'lineup': list(range(11)), 'roster_size': 18, 'in_match': 'saved'}


def base(): return {'teams': [team(), team()]}


def config(cond=100, sharp=100, sign=0):
    return {'cond': [cond] * 11, 'sharp': [sharp] * 11, 'sign': [sign] * 11}


class Design(unittest.TestCase):
    def test_draw_frequencies(self):
        rng = random.Random(1); n = 20000; cond, sharp, sign = [], [], []
        for _ in range(n):
            d = S.draw(rng); cond += d['cond']; sharp += d['sharp']; sign += d['sign']
        share = lambda xs, v: xs.count(v) / len(xs)
        self.assertAlmostEqual(share(cond, 100), 0.5, delta=0.01); self.assertAlmostEqual(share(sharp, 100), 0.5, delta=0.01)
        for v in S.CONDITION: self.assertAlmostEqual(share(cond, v), 0.1, delta=0.006)
        for v in S.SHARPNESS: self.assertAlmostEqual(share(sharp, v), 0.1, delta=0.006)
        self.assertAlmostEqual(share(sign, 1), 0.25, delta=0.008); self.assertAlmostEqual(share(sign, -1), 0.25, delta=0.008)
        self.assertEqual(set(cond), {100, *S.CONDITION}); self.assertEqual(set(sharp), {100, *S.SHARPNESS}); self.assertEqual(set(sign), {-1, 0, 1})

    def test_fixtures_counts_duplicates_once(self):
        m = [{'path': '/b/Sky_Bet_League_Two/Home_v_Away_1_VER_fm.pkm'}, {'path': '/b/Sky_Bet_League_Two/Home_v_Away_2_VER_fm.pkm'},
             {'path': '/b/Sky_Bet_League_Two/Away_v_Home_3_VER_fm.pkm'}]
        self.assertEqual(S.fixtures(m), 2)


class ApplyConfig(unittest.TestCase):
    def test_level_100_overwrites_saved(self):
        b = base(); s, _ = S.apply_config(b, 0, XI, config(), [('A', ID1)])
        for p in s['teams'][0]['players']:
            self.assertEqual([p['native_profile'][k] for k in ('condition', 'sharpness', 'sharpness_secondary')], [10000] * 3)
        self.assertEqual(s['teams'][1], b['teams'][1])

    def test_levels_written(self):
        c = config(); c['cond'][3] = 70; c['sharp'][3] = 35
        s, _ = S.apply_config(base(), 0, XI, c, [('A', ID1)])
        prof = s['teams'][0]['players'][3]['native_profile']
        self.assertEqual((prof['condition'], prof['sharpness'], prof['sharpness_secondary']), (7000, 3500, 3500))
        self.assertEqual(s['teams'][0]['in_match'], 'assistant'); self.assertEqual(s['teams'][1]['in_match'], 'saved')

    def test_shift_clamped_and_realised(self):
        b = base(); p = b['teams'][0]['players'][5]; p['attributes'][ID1] = 95; p['attributes'][ID2] = 10
        c = config(); c['sign'][5] = 1
        s, shifts = S.apply_config(b, 0, XI, c, [('A', ID1), ('B', ID2)])
        self.assertEqual(s['teams'][0]['players'][5]['attributes'][ID1], 100); self.assertEqual(s['teams'][0]['players'][5]['attributes'][ID2], 25)
        self.assertEqual(shifts[5], 2.0); self.assertEqual(shifts[4], 0.0)
        self.assertEqual(b['teams'][0]['players'][5]['attributes'][ID1], 95)   # the base is not changed

    def test_gk_only_and_outfield(self):
        s, shifts = S.apply_config(base(), 0, XI, config(sign=-1), [('Reflexes', REFLEXES)])
        self.assertEqual(s['teams'][0]['players'][0]['attributes'][REFLEXES], 35)
        self.assertEqual(s['teams'][0]['players'][1]['attributes'][REFLEXES], 50)
        self.assertEqual(shifts[0], -3.0); self.assertEqual(shifts[1], 0.0)

    def test_substitutes_untouched_but_fit(self):
        s, _ = S.apply_config(base(), 0, XI, config(cond=60, sharp=35, sign=1), [('A', ID1)])
        sub = s['teams'][0]['players'][15]
        self.assertEqual(sub['attributes'][ID1], 50); self.assertEqual(sub['native_profile']['condition'], 10000)


def dump(b):
    """A host input dump (the fields the pilot reads) of a synthetic scenario: profile 15-17 = condition, sharpness x2."""
    return {'teams': [{'players': [{'attributes': list(p['attributes']), 'profile': [0] * 15 + [p['native_profile']['condition'],
             p['native_profile']['sharpness'], p['native_profile']['sharpness_secondary']] + [0] * 5} for p in t['players']]} for t in b['teams']]}


class PilotChecks(unittest.TestCase):
    def setUp(self):
        self.cfg = config(); self.cfg['cond'][3] = 70; self.cfg['sharp'][3] = 50; self.cfg['sign'][3] = 1
        self.fields = [('A', ID1)]; self.natural = dump(base())
        self.applied = dump(S.apply_config(base(), 0, XI, self.cfg, self.fields)[0])

    def test_dump_mismatches_clean(self):
        self.assertEqual(S.dump_mismatches(self.cfg, XI, self.applied, self.natural, 0, self.fields), [])

    def test_dump_mismatches_finds_neighbour_change(self):
        self.applied['teams'][0]['players'][4]['profile'][15] = 8000
        msgs = S.dump_mismatches(self.cfg, XI, self.applied, self.natural, 0, self.fields)
        self.assertEqual(len(msgs), 1); self.assertIn('slot 4', msgs[0])

    def test_dump_mismatches_opponent(self):
        self.applied['teams'][1]['players'][0]['attributes'][ID1] = 55
        self.assertEqual(len(S.dump_mismatches(self.cfg, XI, self.applied, self.natural, 0, self.fields)), 1)

    def test_differ_share(self):
        row = lambda cond, seed, xg: {'cond': cond, 'seed': seed, 'score': [1, 0], 'xg': xg}
        rows = [row('C|0', 1, [1.0, 0.5]), row('C|1', 1, [0.8, 0.9])] + [row('P|0|0', 1, [1.0, 0.5]), row('P|2|0', 1, [1.1, 0.5]),
                row('P|1|1', 1, [0.7, 0.9]), row('P|3|1', 1, [0.8, 1.0]), row('P|9|1', 25, [0.8, 0.9])]
        self.assertEqual(S.differ_share(rows), 0.75)


try:
    import numpy
    HAVE_NUMPY = True
except ImportError: HAVE_NUMPY = False
MEASURES = ('xPts', 'Pts', 'xGD', 'GD', 'GA', 'xGA', 'GF', 'xGF')


def synthetic_rows(n, seed=5, matches=5):
    """Rows as load_rows returns them, with known effects: -0.07 per outfield starter at condition 80, -0.10 per one
    at sharpness 50, +0.02 per in-game point of outfield attribute shift, a constant per match, noise sd 1."""
    rng = random.Random(seed); const = [rng.gauss(0, 0.5) for _ in range(matches)]; rows = []
    for c in range(n):
        d = S.draw(rng); shift = [3.0 * s for s in d['sign']]; out = range(1, 11)
        y = (-0.07 * sum(d['cond'][j] == 80 for j in out) - 0.10 * sum(d['sharp'][j] == 50 for j in out)
             + 0.02 * sum(shift[j] for j in out) + const[c % matches] + rng.gauss(0, 1))
        rows.append({'c': c, 'k': c % matches, **d, 'shift': shift, 'groups': GROUPS, 'm': {k: y for k in MEASURES}, 'minutes': [90.0] * 11})
    return rows, {'matches': [{'xi': XI, 'side': 0} for _ in range(matches)]}


@unittest.skipUnless(HAVE_NUMPY, 'numpy not installed')
class Analysis(unittest.TestCase):
    def test_fit_recovers_known_effects(self):
        rows, meta = synthetic_rows(6000); f = S.fit(rows, meta, 'xPts', False)
        coef = lambda name: (f['b'][f['names'].index(name)], f['se'][f['names'].index(name)])
        for name, true in (('cond80|OUT', -0.07), ('sharp50|OUT', -0.10), ('cond90|OUT', 0.0), ('attr|CB', 0.02)):
            b, se = coef(name); self.assertLess(abs(b - true), 4 * se, name)

    def test_fit_skips_missing_configs(self):
        rows, meta = synthetic_rows(3000); rows = [r for r in rows if r['c'] % 3]
        self.assertEqual(S.fit(rows, meta, 'xPts', False)['n'], len(rows))

    def test_matrix_columns(self):
        rows, meta = synthetic_rows(50)
        Z, names = S.matrix(rows, meta, False); self.assertEqual(Z.shape, (50, 36))
        self.assertEqual(len(S.matrix(rows, meta, True)[1]), 76)
        r = rows[7]; self.assertEqual(Z[7, names.index('cond70|OUT')], sum(r['cond'][j] == 70 for j in range(1, 11)))

    def test_too_few_rows_is_a_clear_error(self):
        rows, meta = synthetic_rows(20)
        with self.assertRaises(ValueError): S.fit(rows, meta, 'xPts', False)

    def test_differs_flags_a_deviating_group(self):
        rows, meta = synthetic_rows(8000)
        self.assertGreater(S.differs(S.fit(rows, meta, 'xPts', True), 'cond80')['ST'], -3)   # control: no deviation planted
        for r in rows: r['m']['xPts'] -= 0.4 * sum(r['cond'][j] == 80 for j in (9, 10))   # strikers at 80 cost 0.4 more
        t = S.differs(S.fit(rows, meta, 'xPts', True), 'cond80')
        self.assertLess(t['ST'], -3); self.assertEqual(min(t, key=t.get), 'ST')

    def test_minutes_by_level(self):
        rows, _ = synthetic_rows(300)
        for r in rows: r['minutes'] = [60.0 if c == 60 else 90.0 for c in r['cond']]
        m = S.minutes_by_level(rows)
        self.assertEqual(m['cond'][60][0], 60.0); self.assertEqual(m['cond'][100][0], 90.0); self.assertEqual(m['sharp'][35][0], 90.0)
        self.assertEqual(list(m['cond']), [100, 90, 85, 80, 70, 60])

    def test_minutes_from_subs(self):
        r = {'cond': 'P|0|0', 'seed': 1, 'score': [0, 0], 'xg': [0.5, 0.5], 'end': 94.0, 'subs': [[0, 63.0, 4, 12, 4], [1, 70.0, 3, 14, 3]]}
        self.assertEqual(S.starter_minutes(r, 0, XI), [94.0] * 4 + [63.0] + [94.0] * 6)


def write_study(folder, n, seed=9, matches=5):
    """A study folder with synthetic design.json, meta.json and results.jsonl in the runner's format."""
    import json
    rng = random.Random(seed); configs, lines = [], []
    for c in range(n):
        d = S.draw(rng); k = c % matches; configs.append({'c': c, 'k': k, 'seed': c // matches + 1, **d, 'shift': [3.0 * s for s in d['sign']]})
        xg = [round(rng.uniform(0.3, 2.5), 4) for _ in range(2)]
        lines.append({'exp': 'P', 'cond': f'P|{c}|{k}', 'seed': c // matches + 1, 'score': [rng.randint(0, 3), rng.randint(0, 3)], 'xg': xg,
                      'subs': [[0, 70.0, 9, 12, 9]], 'end': 94.0})
    ms = [{'name': f'Home{k}_v_Away{k}_1', 'path': f'/x/Sky_Bet_League_Two/Home{k}_v_Away{k}_1_VER_fm.pkm', 'side': k % 2,
           'competition': 'Sky_Bet_League_Two', 'xi': XI} for k in range(matches)]
    (folder / 'design.json').write_text(json.dumps({'configs': configs}))
    (folder / 'meta.json').write_text(json.dumps({'title': 'Study 31', 'team': 'Any', 'matches': ms, 'fixtures': matches, 'configs': n,
                                                   'pilot': n, 'control_seeds': 20, 'fields': [], 'problems': []}))
    (folder / 'results.jsonl').write_text(''.join(json.dumps(l) + '\n' for l in lines))


@unittest.skipUnless(HAVE_NUMPY, 'numpy not installed')
class Report(unittest.TestCase):
    def test_report_sections(self):
        out = Path(tempfile.mkdtemp()); write_study(out, 300)
        S.report(argparse.Namespace(out=str(out), season_games=46)); text = (out / 'report.md').read_text()
        for h in ('Outfield condition curve', 'Outfield sharpness curve', 'Goalkeeper', 'Attribute value', 'Does the cost grow with quality?',
                  'Per-position curves', 'Minutes', 'For Part B'):
            self.assertIn(h, text)
        self.assertNotIn('nan', text.lower()); self.assertNotIn('Home0', text)   # no team names from the save


class Level(unittest.TestCase):
    def test_level_sets_every_player_on_both_sides(self):
        b = base(); s = S.apply_level(b, [ID1, ID2], 8)
        for t in s['teams']:
            for p in t['players']: self.assertEqual((p['attributes'][ID1], p['attributes'][ID2], p['attributes'][REFLEXES]), (40, 40, 50))
        self.assertEqual(b['teams'][0]['players'][0]['attributes'][ID1], 50)   # the base is not changed

    def test_level_then_random_shift(self):
        s = S.apply_level(base(), [ID1], 20); c = config(sign=1)
        out, shifts = S.apply_config(s, 0, XI, c, [('A', ID1)])
        self.assertEqual(out['teams'][0]['players'][1]['attributes'][ID1], 100); self.assertEqual(shifts[1], 0.0)   # 20 cannot go up

    @unittest.skipUnless(HAVE_CATALOG, 'private/catalog.json not prepared')
    def test_level_ids_keep_the_feet(self):
        ids = S.level_ids(); import study
        names = {label for aid, label in study.attribute_ids().values() if aid in ids}
        self.assertEqual(len(ids), 52); self.assertFalse(names & {'LeftFoot', 'RightFoot'}); self.assertIn('Consistency', names)


class HeldFamiliarity(unittest.TestCase):
    def test_familiarity_env(self):
        env = S.familiarity_env(80)['FM27_MAC_EXEC_FIELDS'].split(',')
        self.assertEqual(len(env), 2 * 24 + 2 * 2)   # 24 area bytes and the two complexity bytes, both sides
        self.assertIn('0:1=80', env); self.assertIn('1:24=80', env); self.assertIn(f'0:{0x19}=50', env); self.assertIn(f'1:{0x1a}=50', env)

    def test_saved_familiarity_is_no_env(self):
        self.assertEqual(S.familiarity_env(None), {})


class Build(unittest.TestCase):
    def test_build_refuses_existing_results(self):
        out = Path(tempfile.mkdtemp()); (out / 'results.jsonl').write_text('{}\n')
        a = argparse.Namespace(out=str(out), team=['Any'], exclude=[], configs=10, pilot=5, seed=31, level=None, tactic=None, familiarity=None)
        with self.assertRaises(SystemExit): S.build(a)

    @unittest.skipUnless(HAVE_CATALOG, 'private/catalog.json not prepared')
    def test_attribute_fields(self):
        f = S.attribute_fields(); names = {n for n, _ in f}
        self.assertEqual(len(f), 47)
        self.assertFalse(names & (S.HIDDEN | {'LeftFoot', 'RightFoot'}))
        self.assertTrue(all(i >= 15 for _, i in f))


if __name__ == '__main__':
    unittest.main()
