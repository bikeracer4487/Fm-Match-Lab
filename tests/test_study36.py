"""Tests for port/validation/study36_condition_loss.py Part A: draws, the edit, and each player's loss from a row."""
import random, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'port/validation'))
import study36_condition_loss as S

XI = [(i, 'GK' if i == 0 else 'CB') for i in range(11)]


def team():
    players = [{'attributes': [60] * 69, 'native_profile': {'condition': 9500, 'sharpness': 8000, 'sharpness_secondary': 8000, 'fatigue_raw': 100}}
               for _ in range(18)]
    for p in players: p['attributes'][S.STAMINA] = 90; p['attributes'][S.WORKRATE] = 15; p['attributes'][S.NATFIT] = 50
    return {'players': players, 'lineup': list(range(11)), 'in_match': 'saved'}


class Draw(unittest.TestCase):
    def test_frequencies(self):
        rng = random.Random(2); cond, st = [], []
        for _ in range(6000):
            d = S.draw(rng); cond += d['cond']; st += d['stamina'] + d['workrate'] + d['natfit']
        share = lambda xs, v: xs.count(v) / len(xs)
        self.assertAlmostEqual(share(cond, 100), 0.5, delta=0.01)
        for v in (90, 80, 70): self.assertAlmostEqual(share(cond, v), 1 / 6, delta=0.01)
        self.assertAlmostEqual(share(st, 0), 0.5, delta=0.01)
        for v in (-5, 5): self.assertAlmostEqual(share(st, v), 0.25, delta=0.01)


class Apply(unittest.TestCase):
    def test_starters_condition_and_shifts_clamped_rest_as_saved(self):
        b = {'teams': [team(), team()]}
        d = {'cond': [70] + [100] * 10, 'stamina': [5] * 11, 'workrate': [-5] * 11, 'natfit': [0] * 10 + [5]}
        s, levels = S.apply(b, 0, XI, d); p = s['teams'][0]['players']
        self.assertEqual(p[0]['native_profile']['condition'], 7000); self.assertEqual(p[1]['native_profile']['condition'], 10000)
        self.assertEqual(p[0]['native_profile']['sharpness'], 8000)            # sharpness as saved
        self.assertEqual(p[3]['attributes'][S.STAMINA], 100)                   # 18 + 5 held at 20
        self.assertEqual(p[3]['attributes'][S.WORKRATE], 5)                    # 3 - 5 held at 1
        self.assertEqual(p[10]['attributes'][S.NATFIT], 75)
        self.assertEqual(p[15], b['teams'][0]['players'][15])                  # substitutes as saved
        self.assertEqual(s['teams'][0]['in_match'], 'assistant'); self.assertEqual(s['teams'][1], b['teams'][1])
        self.assertEqual(levels['stamina'][3], 20); self.assertEqual(levels['workrate'][3], 1)


class Readings(unittest.TestCase):
    def test_loss_and_minutes(self):
        row = {'end': 95.0, 'subs': [[0, 70.0, 5, 12, 5]],
               'condition': {'ko': [[0, 0, 9700], [0, 5, 9600], [0, 12, 9200], [1, 0, 9900]], 'off': [[0, 5, 70.0, 7100]],
                             'ft': [[0, 0, 8300, 1], [0, 5, 7100, 0], [0, 12, 8500, 1], [1, 0, 8800, 1]]}}
        got = {x['roster']: x for x in S.readings(row, 0, XI)}
        self.assertEqual((got[0]['loss'], got[0]['minutes'], got[0]['role']), (14.0, 95.0, 'whole'))
        self.assertEqual((got[5]['loss'], got[5]['minutes'], got[5]['role']), (25.0, 70.0, 'off'))
        self.assertEqual((got[12]['loss'], got[12]['minutes'], got[12]['role'], got[12]['place']), (7.0, 25.0, 'sub', 5))
        self.assertNotIn(1, got)   # no kick-off reading for him in this row: not read


if __name__ == '__main__':
    unittest.main()
