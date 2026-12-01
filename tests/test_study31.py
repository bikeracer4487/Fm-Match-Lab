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


class Build(unittest.TestCase):
    def test_build_refuses_existing_results(self):
        out = Path(tempfile.mkdtemp()); (out / 'results.jsonl').write_text('{}\n')
        a = argparse.Namespace(out=str(out), team='Any', exclude=[], configs=10, pilot=5, seed=31)
        with self.assertRaises(SystemExit): S.build(a)

    @unittest.skipUnless(HAVE_CATALOG, 'private/catalog.json not prepared')
    def test_attribute_fields(self):
        f = S.attribute_fields(); names = {n for n, _ in f}
        self.assertEqual(len(f), 47)
        self.assertFalse(names & (S.HIDDEN | {'LeftFoot', 'RightFoot'}))
        self.assertTrue(all(i >= 15 for _, i in f))


if __name__ == '__main__':
    unittest.main()
