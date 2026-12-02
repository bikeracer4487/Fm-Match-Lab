"""Tests for port/validation/study37_real_swap.py: the six swaps, what each arm exchanges, the lab's prediction."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'port/validation'))
import study37_real_swap as S

# GK, DR, DC, DC, DL, DM/MC (split), AMC/MC (split), DM, AMR, AML, ST: Study 35's League Two layout
SLOTS = [(0, 0), (4, 4), (3, 3), (3, 3), (2, 2), (5, 7), (10, 7), (5, 5), (11, 11), (9, 9), (12, 12)]


def player(k):
    attrs = [((k * 7 + i) % 20) + 1 for i in range(15)] + [((k * 3 + i) % 18 + 2) * 5 for i in range(15, 69)]
    prof = {'height_cm': 170 + k, 'age': 20 + k, 'morale': 10 + k, 'traits_low': k, 'condition': 9000 + k, 'sharpness': 8000 + k,
            'sharpness_secondary': 8000 + k, 'fatigue_raw': 100 + k, 'team_cohesion': 50 + k, 'club_cohesion': 60 + k}
    return {'attributes': attrs, 'native_profile': prof}


def base():
    t = {'players': [player(k) for k in range(18)], 'lineup': list(range(11))}
    return {'teams': [t, {'players': [player(k + 30) for k in range(18)], 'lineup': list(range(11))}]}


class Pairs(unittest.TestCase):
    def test_six_swaps_found(self):
        p = S.find_pairs6(SLOTS)
        self.assertEqual(set(p), set(S.SWAPS))
        self.assertEqual(p['CB-ST'], (2, 10)); self.assertEqual(p['FB-MC'][0], 4)   # the left back first
        self.assertIn(SLOTS[p['FB-MC'][1]][0], (5, 7)); self.assertIn(7, SLOTS[p['FB-MC'][1]])


class Arms(unittest.TestCase):
    def check(self, arm, ratings, rest):
        b = base(); s = S.exchange(b, 0, (2, 10), arm); P, Q = b['teams'][0]['players'][2], b['teams'][0]['players'][10]
        p, q = s['teams'][0]['players'][2], s['teams'][0]['players'][10]
        for i in range(69):
            moved = ratings if i in S.RATINGS else rest
            self.assertEqual((p['attributes'][i], q['attributes'][i]), (Q['attributes'][i], P['attributes'][i]) if moved else (P['attributes'][i], Q['attributes'][i]), (arm, i))
        for key in P['native_profile']:
            moved = rest and key not in S.STAYS
            self.assertEqual(p['native_profile'][key], (Q if moved else P)['native_profile'][key], (arm, key))
        self.assertEqual(s['teams'][0]['lineup'], b['teams'][0]['lineup']); self.assertEqual(s['teams'][1], b['teams'][1])

    def test_ratings_only(self): self.check('R', True, False)
    def test_attributes_only(self): self.check('A', False, True)
    def test_whole(self): self.check('W', True, True)


class Prediction(unittest.TestCase):
    def test_attribute_prediction(self):
        # one attribute differs: the CB (slot group CB) has Jumping Reach 18, the striker 8; everything else equal
        jr = S.attribute_id('JumpingReach'); a = [60] * 69; b = list(a); a[jr], b[jr] = 90, 40
        attrs = {2: a, 10: b}; groups = ['GK', 'FB', 'CB', 'CB', 'FB', 'DM', 'AM', 'DM', 'AM', 'AM', 'ST']
        got = S.attribute_prediction(attrs, groups, (2, 10))
        # the CB slot gets 8 instead of 18 (-10 levels × CB value), the ST slot 18 instead of 8 (+10 × ST value)
        want = (-10 * S.VALUES_13B['JumpingReach']['CB'] + 10 * S.VALUES_13B['JumpingReach']['ST']) / 38
        self.assertAlmostEqual(got, want)


if __name__ == '__main__':
    unittest.main()
