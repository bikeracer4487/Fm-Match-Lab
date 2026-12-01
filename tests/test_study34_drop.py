"""Tests for port/validation/study34_sharpness_drop.py: the level assignment and the fit of the kick-off drop."""
import random, sys, unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'port/validation'))
import study34_sharpness_drop as D


class Assign(unittest.TestCase):
    def test_every_pair_at_least_five_players_both_conditions(self):
        plan = D.assign([38] * 12)
        flat = [x for run in plan for x in run]
        self.assertEqual(len(flat), 38 * 12)
        pairs = Counter((s, j) for s, j, _ in flat)
        self.assertEqual(set(pairs), {(s, j) for s in D.SHARP for j in D.JADE})
        self.assertGreaterEqual(min(pairs.values()), 5)
        both = {(s, j) for s, j, c in flat if c == 70} & {(s, j) for s, j, c in flat if c == 100}
        self.assertEqual(len(both), len(pairs))


def synthetic(model, rate=0.05, threshold=390, noise=0.0, seed=1, floor=None):
    rng = random.Random(seed); out = []
    for s in D.SHARP:
        for j in D.JADE:
            for _ in range(6):
                over = max(0, j - threshold); drop = rate * over * (s / 100 if model == 'share' else 1)
                read = max(floor, s - drop) if over > 0 and floor is not None else s - drop
                out.append({'written': s, 'jade': j, 'read': read + rng.gauss(0, noise), 'cond': 100})
    return out


class Fit(unittest.TestCase):
    def test_points_model_recovered(self):
        f = D.fit(synthetic('points'))
        self.assertEqual(f['best'], 'points'); self.assertAlmostEqual(f['points']['rate'], 0.05, places=4)
        self.assertLessEqual(abs(f['points']['threshold'] - 390), 2)

    def test_share_model_recovered(self):
        f = D.fit(synthetic('share', rate=0.0005 * 100))
        self.assertEqual(f['best'], 'share'); self.assertLessEqual(abs(f['share']['threshold'] - 390), 2)


class Floor(unittest.TestCase):
    def test_floor_found_and_players_below_it_lifted(self):
        # The engine: a jaded player's sharpness falls (jadedness - 390) / 20 points but not below 50%, and one below
        # 50% is lifted to 50%.
        f = D.fit(synthetic('points', floor=50))
        self.assertEqual(f['floor'], 50); self.assertEqual(f['best'], 'points')
        self.assertAlmostEqual(f['points']['rate'], 0.05, places=4); self.assertLessEqual(abs(f['points']['threshold'] - 390), 2)
        self.assertTrue(f['lifted'])
        self.assertAlmostEqual(D.kickoff(35, 700, f), 50); self.assertAlmostEqual(D.kickoff(90, 700, f), 74.5, places=1)
        self.assertEqual(D.kickoff(35, 300, f), 35)


if __name__ == '__main__':
    unittest.main()
