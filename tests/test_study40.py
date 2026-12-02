"""Tests for port/validation/study40_saved_tactic_values.py: slot groups, the weaker foot, the draw, the fit."""
import random, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'port/validation'))
import study40_saved_tactic_values as S

SLOTS = [(0, 0), (4, 4), (3, 3), (3, 3), (2, 2), (7, 5), (7, 5), (11, 11), (9, 9), (12, 12), (12, 12)]
XI = [(i, 'x') for i in range(11)]


def team():
    def player(k):
        at = [1] * 15 + [60] * 54; at[39], at[40] = (100, 40) if k % 2 else (40, 100)
        if k == 3: at[39] = at[40] = 70
        at[50] = 100; at[51] = 5
        return {'attributes': at, 'native_profile': {p: 10 for p in S.PROFILE}}
    return {'teams': [{'players': [player(k) for k in range(16)], 'lineup': list(range(11))}, {'players': [], 'lineup': []}]}


class Groups(unittest.TestCase):
    def test_slot_groups(self):
        self.assertEqual([S.slot_group(*s) for s in SLOTS], ['GK', 'FB', 'CB', 'CB', 'FB', 'MC/DM', 'MC/DM', 'W', 'W', 'ST', 'ST'])
        self.assertEqual(S.slot_group(5, 5), 'DM'); self.assertEqual(S.slot_group(10, 7), 'AMC/MC'); self.assertEqual(S.slot_group(5, 7), 'DM/MC')


class Foot(unittest.TestCase):
    def test_weaker_foot(self):
        at = [0] * 69; at[39], at[40] = 40, 100; self.assertEqual(S.weaker_foot(at, 9), 39)
        at[39], at[40] = 70, 70; self.assertEqual(S.weaker_foot(at, 9), 40); self.assertEqual(S.weaker_foot(at, 11), 39)


class Draw(unittest.TestCase):
    def test_levels_clamped_and_recorded(self):
        F = S.fields(); rng = random.Random(4); b = team(); counts = {-4: 0, 0: 0, 4: 0}; gk_ids = {i for i, (lab, k, _) in enumerate(F) if lab in S.GK_ONLY}
        for _ in range(300):
            s, X = S.draw_apply(b, 0, XI, SLOTS, F, rng)
            for j in range(11):
                p, q = b['teams'][0]['players'][j], s['teams'][0]['players'][j]
                for f, (lab, kind, key) in enumerate(F):
                    if kind == 'a': self.assertEqual(q['attributes'][key] - p['attributes'][key], X[j][f] * 5)
                    if kind == 'a' and j > 0 and f in gk_ids: self.assertEqual(X[j][f], 0)   # goalkeeping fields: the goalkeeper only
                    if kind == 'p': self.assertEqual(q['native_profile'][key] - p['native_profile'][key], X[j][f])
                    if lab not in S.GK_ONLY and kind == 'a' and key not in (50, 51): counts[X[j][f]] += 1
                self.assertLessEqual(max(q['attributes'][15:]), 100); self.assertGreaterEqual(min(q['attributes'][15:]), 5)
                wf = F.index((S.WEAK, 'f', None)); w = S.weaker_foot(p['attributes'], SLOTS[j][0])
                self.assertEqual(q['attributes'][w] - p['attributes'][w], X[j][wf] * 5)
        n = sum(counts.values())
        for v in counts.values(): self.assertAlmostEqual(v / n, 1 / 3, delta=0.02)
        self.assertEqual(b['teams'][0]['players'][0]['attributes'][50], 100)   # the base is not changed


class Fit(unittest.TestCase):
    def test_recovers_fabricated_effects(self):
        import numpy as np
        rng = np.random.default_rng(1); n = 6000; meta = {'matches': [{'groups': [S.slot_group(*s) for s in SLOTS]}] * 3, 'fields': ['Pace', 'Handling', S.WEAK]}
        X = rng.choice((-4, 0, 4), size=(n, 11, 3)).astype(float); ks = np.arange(n) % 3
        cols = S.columns(meta); Z = S.design_matrix(meta, X, ks, cols)
        true = np.zeros(len(cols)); true[cols.index(('ST', 0))] = 0.02; true[cols.index(('CB', 2))] = -0.01
        y = Z @ true + ks * 0.5 + rng.normal(0, 0.2, n)
        b, se, _ = S.fe_regress(y, Z, ks)
        self.assertAlmostEqual(b[cols.index(('ST', 0))], 0.02, delta=4 * se[cols.index(('ST', 0))])
        self.assertNotIn(('FB', 1), cols)   # Handling only for the goalkeeper


if __name__ == '__main__':
    unittest.main()
