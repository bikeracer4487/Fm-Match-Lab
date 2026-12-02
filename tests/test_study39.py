"""Tests for port/validation/study39_injuries.py: the draws, what is written, and the Poisson fit."""
import math, random, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'port/validation'))
import study39_injuries as S

XI = [(i, 'GK' if i == 0 else 'CB') for i in range(11)]


def team():
    pl = [{'attributes': [50] * 69, 'native_profile': {'condition': 9500, 'sharpness': 9000, 'sharpness_secondary': 9000, 'fatigue_raw': 50}} for _ in range(18)]
    return {'teams': [{'players': pl, 'lineup': list(range(11)), 'in_match': 'saved'}, {'players': [], 'lineup': []}]}


class Draw(unittest.TestCase):
    def test_ranges(self):
        rng = random.Random(1); ds = [S.draw(rng) for _ in range(3000)]
        cond = [x for d in ds for x in d['cond']]; jade = [x for d in ds for x in d['jade']]; ip = [x for d in ds for x in d['ip']]; sh = [x for d in ds for x in d['sharp']]
        self.assertEqual((min(cond), max(cond)), (50, 100)); self.assertEqual((min(sh), max(sh)), (35, 100)); self.assertEqual((min(ip), max(ip)), (1, 20))
        self.assertAlmostEqual(jade.count(0) / len(jade), 0.5, delta=0.01); self.assertEqual((min(x for x in jade if x), max(jade)), (400, 1000))


class Apply(unittest.TestCase):
    def test_starters_written_rest_as_saved(self):
        b = team(); d = {'cond': [60] * 11, 'sharp': [40] * 11, 'jade': [700] * 11, 'ip': [18] * 11}
        s = S.apply(b, 0, XI, d); p = s['teams'][0]['players']
        self.assertEqual(p[3]['native_profile'], {'condition': 6000, 'sharpness': 4000, 'sharpness_secondary': 4000, 'fatigue_raw': 700})
        self.assertEqual(p[3]['attributes'][S.IP], 90); self.assertEqual(p[14], b['teams'][0]['players'][14])   # substitutes as saved
        self.assertEqual(s['teams'][0]['in_match'], 'assistant')


class Fit(unittest.TestCase):
    def test_poisson_recovers_rate_ratio(self):
        import numpy as np
        rng = np.random.default_rng(2); n = 40000; x = rng.integers(0, 2, n).astype(float); e = rng.uniform(30, 96, n)
        lam = e * 0.0002 * np.exp(math.log(2.0) * x); y = rng.poisson(lam).astype(float)
        f = S.poisson(np.column_stack([np.ones(n), x]), y, e, ['const', 'x'])
        self.assertAlmostEqual(math.exp(f['b'][1]), 2.0, delta=4 * 2.0 * f['se'][1])


if __name__ == '__main__':
    unittest.main()
