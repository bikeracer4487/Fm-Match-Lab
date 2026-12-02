"""Tests for port/validation/study38_any_slot.py: who counts as a donor, the draw, the copy, the natural group, the fit."""
import random, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'port/validation'))
import study38_any_slot as S

XI = [(0, 'GK'), (1, 'FB'), (2, 'CB'), (3, 'CB'), (4, 'FB'), (5, 'DM'), (6, 'DM'), (7, 'AM'), (8, 'AM'), (9, 'AM'), (10, 'ST')]


def player(k, gk=False):
    at = [1] * 15 + [((k * 3 + i) % 18 + 2) * 5 for i in range(15, 69)]
    at[0] = 20 if gk else 1; at[3] = 20 if not gk else 1
    prof = {'height_cm': 170 + k, 'age': 20 + k, 'current_ability': 80 + k, 'condition': 9000, 'sharpness': 8000, 'sharpness_secondary': 8000,
            'fatigue_raw': 0, 'team_cohesion': 50 + k, 'club_cohesion': 60 + k}
    return {'attributes': at, 'native_profile': prof}


def team():
    players = [player(k, gk=k in (0, 11)) for k in range(16)]
    return {'teams': [{'players': players, 'lineup': list(range(11))}, {'players': [player(40 + k) for k in range(16)], 'lineup': list(range(11))}]}


class Squad(unittest.TestCase):
    def test_outfield_pool_leaves_out_goalkeepers(self):
        pool = S.squad(team()['teams'][0], XI)
        self.assertEqual([i for i, _ in pool], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15])
        self.assertEqual(dict(pool)[12], None); self.assertEqual(dict(pool)[5], 5)


class Draw(unittest.TestCase):
    def test_frequencies(self):
        rng = random.Random(1); pool = S.squad(team()['teams'][0], XI); out = [(j, i) for j, (i, g) in enumerate(XI) if g != 'GK']
        n = changed = 0; kinds = {k: 0 for k in S.KINDS}
        for _ in range(6000):
            d = S.draw(rng, out, pool); n += 10; changed += len(d)
            for j, (kind, donor) in d.items():
                kinds[kind] += 1; self.assertNotEqual(donor, XI[j][0]); self.assertNotIn(donor, (0, 11))
        self.assertAlmostEqual(changed / n, 1 / 3, delta=0.01)
        for v in kinds.values(): self.assertAlmostEqual(v / changed, 1 / 3, delta=0.015)


class Copy(unittest.TestCase):
    def check(self, kind, ratings, rest):
        b = team(); s = S.copy_into(b, 0, XI, {2: (kind, 13)}); me, dn = s['teams'][0]['players'][2], s['teams'][0]['players'][13]
        B, D = b['teams'][0]['players'][2], b['teams'][0]['players'][13]
        for i in range(69):
            moved = ratings if i in S.S37.RATINGS else rest
            self.assertEqual(me['attributes'][i], (D if moved else B)['attributes'][i], (kind, i))
        for key in B['native_profile']:
            self.assertEqual(me['native_profile'][key], (D if rest and key not in S.S37.STAYS else B)['native_profile'][key], (kind, key))
        self.assertEqual(dn, D)   # the donor keeps his own
        self.assertEqual(s['teams'][1], b['teams'][1])

    def test_attributes(self): self.check('A', False, True)
    def test_ratings(self): self.check('R', True, False)
    def test_whole(self): self.check('W', True, True)

    def test_copied_from_saved_values_when_the_donor_also_changes(self):
        b = team(); s = S.copy_into(b, 0, XI, {2: ('W', 3), 3: ('W', 4)})
        self.assertEqual(s['teams'][0]['players'][2]['attributes'], b['teams'][0]['players'][3]['attributes'])


class Natural(unittest.TestCase):
    def test_highest_rating_and_ties(self):
        r = [1] * 15; r[3] = 20; self.assertEqual(S.natural_group(r), ('CB', True))
        r = [1] * 15; r[12] = 17; r[10] = 12; self.assertEqual(S.natural_group(r), ('ST', False))
        r = [1] * 15; r[2] = 20; r[5] = 20; self.assertEqual(S.natural_group(r, 'DM'), ('DM', True)); self.assertEqual(S.natural_group(r), ('FB', True))


class Fit(unittest.TestCase):
    def test_recovers_slopes_with_match_constants(self):
        rng = random.Random(3); rows = []
        for c in range(4000):
            k = c % 5; x = {'rule': rng.gauss(0, 0.05), 'attr13b': rng.gauss(0, 0.05)}
            rows.append({'k': k, 'x': x, 'xPts': 0.3 * k + 0.5 * x['rule'] + 1.0 * x['attr13b'] + rng.gauss(0, 0.02)})
        f = S.fe_ols(rows, ['rule', 'attr13b'], 'xPts')
        self.assertAlmostEqual(S.get(f, 'rule')[0], 0.5, delta=0.03); self.assertAlmostEqual(S.get(f, 'attr13b')[0], 1.0, delta=0.03)


if __name__ == '__main__':
    unittest.main()
