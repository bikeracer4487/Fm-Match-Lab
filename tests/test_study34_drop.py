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


FIT = {'floor': 50.0, 'lifted': True, 'best': 'points', 'points': {'threshold': 383, 'rate': 0.05, 'sd': 0.8}}


class KickoffCheck(unittest.TestCase):
    XI = [(i, 'GK' if i == 0 else 'CB') for i in range(11)]

    def cfg(self):
        return {'sharp': [100, 90, 60, 35, 75, 100, 100, 100, 100, 100, 100], 'jade': [0, 700, 850, 600, 400, 400, 0, 0, 0, 0, 0]}

    def events(self, reads):
        return [{'side': 1, 'player': i, 'jadedness': j, 'sharpness': int(round(v * 100))} for i, (v, j) in reads.items()]

    def test_engine_values_pass(self):
        # 90 at 700 -> 74.15; 60 at 850 -> 50 (floor); 35 at 600 -> lifted to 50; 400: unchanged or the formula
        ev = self.events({1: (74.0, 700), 2: (50.0, 850), 3: (50.0, 600), 4: (75.0, 400), 5: (99.2, 400)})
        self.assertEqual(D.kickoff_mismatches(self.cfg(), self.XI, 1, ev, FIT), [])

    def test_wrong_or_missing_values_fail(self):
        ev = self.events({1: (90.0, 700), 2: (50.0, 850), 3: (35.0, 600), 4: (60.0, 400)})
        msgs = D.kickoff_mismatches(self.cfg(), self.XI, 1, ev, FIT)
        self.assertEqual(len(msgs), 4)   # 1 not lowered, 3 not lifted, 4 too low, 5 not read
        self.assertTrue(any('slot 5' in m and 'not read' in m for m in msgs))


try:
    import numpy
    HAVE_NUMPY = True
except ImportError: HAVE_NUMPY = False
import study31_player_condition as S31
GROUPS6 = ('GK', 'FB', 'CB', 'CB', 'FB', 'DM', 'DM', 'AM', 'AM', 'AM', 'ST')
TENT = {100: 0.0, 90: -0.01, 75: -0.04, 60: -0.07, 50: -0.09, 35: -0.12}   # true cost per outfield starter by sharpness


def tent_cost(v):
    ks = sorted(TENT)
    for lo, hi in zip(ks, ks[1:]):
        if lo <= v <= hi: return TENT[lo] + (TENT[hi] - TENT[lo]) * (v - lo) / (hi - lo)
    return TENT[35]


def rows_effective(n, leftover=0.0, seed=3, matches=5):
    """Study 34 rows in which a starter costs the sharpness curve at his kick-off sharpness (Part 1's rule), plus
    leftover per outfield starter at jadedness 850, a constant per match and noise sd 0.5."""
    rng = random.Random(seed); const = [rng.gauss(0, 0.3) for _ in range(matches)]; rows = []
    for c in range(n):
        d = S31.draw(rng, positions=True, others=True, jadedness=True); shift = [3.0 * x for x in d['sign']]
        y = const[c % matches] + rng.gauss(0, 0.5) + 0.03 * sum(shift[1:])
        for j in range(1, 11):
            y += tent_cost(D.kickoff(d['sharp'][j], d['jade'][j], FIT)) + (leftover if d['jade'][j] == 850 else 0)
        rows.append({'c': c, 'k': c % matches, **d, 'oth_drop': [0.0] * 11, 'shift': shift, 'groups': GROUPS6,
                     'm': {'xPts': y}, 'minutes': [90.0] * 11})
    return rows, {'positions': True, 'others': True, 'jadedness': True}


@unittest.skipUnless(HAVE_NUMPY, 'numpy not installed')
class Together(unittest.TestCase):
    def test_effective_sharpness_leaves_nothing_when_it_is_the_whole_cost(self):
        rows, meta = rows_effective(12000); e = D.fit_effective(rows, meta, 'xPts', FIT)
        for L in S31.JADED:
            b, se = D.coef(e, f'jade{L}|OUT'); self.assertLess(abs(b), 4 * se, L)
        b, se = D.coef(e, 'esharp60|OUT'); self.assertLess(abs(b - TENT[60]), 4 * se)
        sep = D.fit_separate(rows, meta, 'xPts')
        b, se = D.coef(sep, 'jade1000|OUT'); self.assertLess(b + 4 * se, 0)   # separately, jadedness looks costly
        b, se = D.coef(sep, 'unsharp×jaded|OUT'); self.assertGreater(b - 3 * se, 0)   # the floor makes the pair cheaper

    def test_leftover_found(self):
        rows, meta = rows_effective(12000, leftover=-0.05, seed=4); e = D.fit_effective(rows, meta, 'xPts', FIT)
        b, se = D.coef(e, 'jade850|OUT'); self.assertLess(abs(b + 0.05), 4 * se)


if __name__ == '__main__':
    unittest.main()
