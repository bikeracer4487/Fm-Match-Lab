"""Tests for Studies 41-43 (port/validation/study41_app_lineup.py, study42_role_fit.py, study43_stamina_condition.py):
the draws, what is written into a scenario, and the fits, on small made-up squads (no game files)."""
import random, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'port/validation'))
import study41_app_lineup as S41, study42_role_fit as S42, study43_stamina_condition as S43

XI = [(i, 'GK' if i == 0 else 'CB') for i in range(11)]


def team(n=18):
    pl = [{'name': f'p{i}', 'native_id': i, 'attributes': [5 * (i % 20 + 1)] * 69,
           'native_profile': {'condition': 9500, 'sharpness': 9000, 'sharpness_secondary': 9000, 'fatigue_raw': 50,
                              'team_cohesion': 60 + i, 'club_cohesion': 30 + i, 'age': 20 + i}} for i in range(n)]
    return {'teams': [{'players': pl, 'lineup': list(range(11)), 'in_match': 'saved', 'phases': [[], []]}, {'players': [], 'lineup': []}]}


class Study43(unittest.TestCase):
    def test_draw_levels_and_goalkeeper(self):
        rng = random.Random(1); out = set(range(1, 11)); ds = [S43.draw(rng, out) for _ in range(3000)]
        conds = [d['cond'][j] for d in ds for j in out]; st = [d['stam'][j] for d in ds for j in out]
        self.assertAlmostEqual(conds.count(100) / len(conds), 0.5, delta=0.02); self.assertEqual(set(conds) - {100}, set(S43.LEVELS))
        self.assertEqual(set(st), {-1, 0, 1}); self.assertTrue(all(d['cond'][0] == 100 and d['stam'][0] == 0 for d in ds))

    def test_apply_writes_condition_and_clamped_stamina(self):
        b = team(); b['teams'][0]['players'][3]['attributes'][S43.STAMINA] = 90   # level 18: +5 is held at 20
        d = {'cond': [100, 100, 100, 60] + [100] * 7, 'stam': [0, 0, 0, 1] + [0] * 7}
        s, real = S43.apply(b, 0, XI, d); p = s['teams'][0]['players']
        self.assertEqual(p[3]['native_profile']['condition'], 6000); self.assertEqual(p[3]['attributes'][S43.STAMINA], 100); self.assertEqual(real[3], 2.0)
        self.assertEqual(p[15]['native_profile']['condition'], 10000); self.assertEqual(p[15]['native_profile']['fatigue_raw'], 0)
        self.assertEqual(s['teams'][0]['in_match'], 'assistant'); self.assertEqual(b['teams'][0]['players'][3]['attributes'][S43.STAMINA], 90)

    def test_ols_recovers_interaction(self):
        rng = random.Random(2); rows = []
        for c in range(20000):
            x = {'n60': rng.randint(0, 3), 'stam': rng.choice((-5, 0, 5))}; x['i60'] = x['stam'] * (x['n60'] > 0)
            rows.append({'k': c % 5, 'x': x, 'y': -0.1 * x['n60'] + 0.004 * x['stam'] + 0.01 * x['i60'] + rng.gauss(0, 1)})
        f = S43.ols(rows, ['n60', 'stam', 'i60'], 'y')
        for nm, want in (('n60', -0.1), ('stam', 0.004), ('i60', 0.01)):
            i = f['names'].index(nm); self.assertLess(abs(f['b'][i] - want), 4 * f['se'][i])


class Study41(unittest.TestCase):
    def setUp(self):
        self.m = {'xi': XI, 'pool': [(i, i if i < 11 else None) for i in range(1, 17)]}   # outfield starters 1-10, bench 11-16
        self.nums = {i: i for i in range(17)}

    def test_place_eleven_moves_records_and_keeps_everyone_once(self):
        b = team(); eleven = [0, 12, 2, 3, 4, 5, 6, 7, 8, 9, 15]   # 12 for place 1, 15 for place 10
        s = S41.place_eleven(b, 0, self.m, self.nums, eleven); p = s['teams'][0]['players']
        self.assertEqual(p[1]['attributes'], team()['teams'][0]['players'][12]['attributes']); self.assertEqual(p[10]['native_profile']['age'], 35)
        self.assertEqual(p[1]['native_profile']['team_cohesion'], 61)   # cohesion stays with the roster place
        self.assertEqual(p[1]['name'], 'p1')                               # so do name and id
        ages = sorted(p[i]['native_profile']['age'] for i in range(1, 17)); self.assertEqual(ages, list(range(21, 37)))
        self.assertEqual(p[0], team()['teams'][0]['players'][0]); self.assertEqual(p[17], team()['teams'][0]['players'][17])

    def test_place_eleven_rejects_a_repeated_man(self):
        with self.assertRaises(ValueError): S41.place_eleven(team(), 0, self.m, self.nums, [0, 12, 12, 3, 4, 5, 6, 7, 8, 9, 10])

    def test_draw_fitness_ranges(self):
        rng = random.Random(3); fs = [S41.draw_fitness(rng) for _ in range(5000)]
        c = [f[0] for f in fs]; sh = [f[1] for f in fs]; j = [f[2] for f in fs]
        self.assertEqual((min(c), max(c)), (65, 100)); self.assertEqual((min(sh), max(sh)), (40, 100))
        self.assertAlmostEqual(j.count(0) / len(j), 0.6, delta=0.02); self.assertEqual((min(x for x in j if x), max(j)), (250, 900))

    def test_with_fitness_writes_numbers(self):
        s = S41.with_fitness(team(), 0, {'12': [70, 55, 600]}, self.nums); p = s['teams'][0]['players'][12]['native_profile']
        self.assertEqual((p['condition'], p['sharpness'], p['sharpness_secondary'], p['fatigue_raw']), (7000, 5500, 5500, 600))

    def test_paired_means_over_states(self):
        states = [{'state': n, 'part': 'B', 'arms': {'a': 0, 'b': 1 if n % 2 else 0}, 'first_seed': 1, 'nseeds': 2} for n in range(4)]
        res = {}
        for st in states:
            for seed in (1, 2): res[(st['state'], 0, seed)] = {'xPts': 1.0}; res[(st['state'], 1, seed)] = {'xPts': 1.5}
        m, se, n, share, md, sed = S41.paired(states, res, 'b', 'a', 'B', 'xPts')
        self.assertAlmostEqual(m, 0.25); self.assertEqual(n, 4); self.assertAlmostEqual(share, 0.5); self.assertAlmostEqual(md, 0.5)


class Study42(unittest.TestCase):
    def test_draw_changes_only_outfield_and_never_the_same_role(self):
        m = {'xi': XI, 'pool': [(i, None) for i in range(1, 17)], 'roles': [['r0'] * 11, ['o0'] * 11]}
        opts = [[['r0', 'r1', 'r2']] * 11, [['o0', 'o1']] * 11]; rng = random.Random(4); ds = [S42.draw(rng, m, opts) for _ in range(3000)]
        self.assertTrue(all(0 not in d['ip'] and 0 not in d['oop'] and 0 not in d['man'] for d in ds))
        ip = [v for d in ds for v in d['ip'].values()]; self.assertNotIn('r0', ip); self.assertAlmostEqual(len(ip) / (3000 * 10), 0.5, delta=0.02)
        men = [(j, v) for d in ds for j, v in d['man'].items()]; self.assertTrue(all(j != v for j, v in men))
        self.assertAlmostEqual(len(men) / (3000 * 10), 1 / 3, delta=0.02)


if __name__ == '__main__':
    unittest.main()
