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

    def test_shift_starts_from_the_floor(self):
        # a stored value below the floor (1) is read by the engine as 5, so +3 points must give 20 (as the pilot expects)
        b = base(); b['teams'][0]['players'][0]['attributes'][ID1] = 1; c = config(); c['sign'][0] = 1
        s, shifts = S.apply_config(b, 0, XI, c, [('A', ID1)])
        self.assertEqual(s['teams'][0]['players'][0]['attributes'][ID1], 20); self.assertEqual(shifts[0], 3.0)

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


SLOTS = [(0, 0), (4, 4), (3, 3), (3, 3), (2, 2), (5, 5), (5, 7), (10, 7), (11, 11), (12, 12), (12, 12)]   # rating ids of each slot (in, out of possession)


def pos_config(**levels):
    c = config(); c['pos'] = [20] * 11
    for j, v in levels.items(): c['pos'][int(j[1:])] = v
    return c


class Positions(unittest.TestCase):
    def test_draw_positions_frequencies(self):
        rng = random.Random(2); pos = []
        for _ in range(20000): pos += S.draw(rng, positions=True)['pos']
        share = lambda v: pos.count(v) / len(pos)
        self.assertAlmostEqual(share(20), 0.5, delta=0.01)
        for v in S.POSITION: self.assertAlmostEqual(share(v), 0.5 / len(S.POSITION), delta=0.006)
        self.assertEqual(set(pos), {20, *S.POSITION})

    def test_draw_without_positions_unchanged(self):
        d = S.draw(random.Random(3)); self.assertNotIn('pos', d); self.assertEqual(d, S.draw(random.Random(3), positions=False))

    def test_positions_written_to_played_slots(self):
        s, _ = S.apply_config(base(), 0, XI, pos_config(j3=10, j6=5, j0=5), [('A', ID1)], SLOTS); p = s['teams'][0]['players']
        self.assertEqual(p[3]['attributes'][3], 10)
        self.assertEqual((p[6]['attributes'][5], p[6]['attributes'][7], p[6]['attributes'][4]), (5, 5, 10))   # both slots, nothing else
        self.assertEqual(p[1]['attributes'][4], 20)              # natural is written too
        self.assertEqual(p[0]['attributes'][0], 10)              # the goalkeeper's rating is not drawn
        self.assertEqual(p[15]['attributes'][:15], [10] * 15)    # substitutes unchanged

    def test_no_slots_no_position_change(self):
        s, _ = S.apply_config(base(), 0, XI, pos_config(j3=10), [('A', ID1)]); self.assertEqual(s['teams'][0]['players'][3]['attributes'][:15], [10] * 15)

    def test_dump_mismatches_with_positions(self):
        cfg = pos_config(j3=8); natural = dump(base()); applied = dump(S.apply_config(base(), 0, XI, cfg, [('A', ID1)], SLOTS)[0])
        self.assertEqual(S.dump_mismatches(cfg, XI, applied, natural, 0, [('A', ID1)], SLOTS), [])
        applied['teams'][0]['players'][3]['attributes'][3] = 20
        msgs = S.dump_mismatches(cfg, XI, applied, natural, 0, [('A', ID1)], SLOTS); self.assertEqual(len(msgs), 1); self.assertIn('slot 3', msgs[0])


def full_config(**edits):
    """A configuration with every factor drawn by --positions --others --jadedness, all at their baseline, then edits
    (key=(list name, starter index, value)), e.g. full_config(a=('oth', 3, 10))."""
    c = config(); c['pos'] = [20] * 11; c['oth'] = [20] * 11; c['jade'] = [0] * 11
    for kind, j, v in edits.values(): c[kind][j] = v
    return c


def base_with_profiles():
    b = base()
    for t in b['teams']:
        for k, p in enumerate(t['players']):
            p['native_profile']['fatigue_raw'] = 65036 if k % 2 else 250   # saved values: -500 and 250
            p['attributes'][:15] = [12, 1, 20, 16, 6, 14, 9, 18, 3, 11, 13, 7, 19, 4, 8]   # varied position ratings
    return b


class OthersAndJadedness(unittest.TestCase):
    def test_draw_others_and_jadedness_frequencies(self):
        rng = random.Random(4); oth, jade = [], []
        for _ in range(20000):
            d = S.draw(rng, positions=True, others=True, jadedness=True); oth += d['oth']; jade += d['jade']
        share = lambda xs, v: xs.count(v) / len(xs)
        self.assertAlmostEqual(share(oth, 20), 0.5, delta=0.01); self.assertAlmostEqual(share(jade, 0), 0.5, delta=0.01)
        for v in S.OTHERS: self.assertAlmostEqual(share(oth, v), 0.5 / len(S.OTHERS), delta=0.008)
        for v in S.JADED: self.assertAlmostEqual(share(jade, v), 0.5 / len(S.JADED), delta=0.006)
        self.assertEqual(set(oth), {20, *S.OTHERS}); self.assertEqual(set(jade), {0, *S.JADED})

    def test_new_factors_leave_earlier_draws_unchanged(self):
        old = S.draw(random.Random(5), positions=True); new = S.draw(random.Random(5), positions=True, others=True, jadedness=True)
        old['sharp'] = [100 if jd else v for v, jd in zip(old['sharp'], new['jade'])]   # a jaded starter's sharpness is not drawn
        self.assertEqual({k: new[k] for k in old}, old)

    def test_jaded_starters_have_no_sharpness_level(self):
        # The engine lowers a jaded player's sharpness at kick-off (about 1 point per 20 jadedness above ~390), so a
        # written sharpness fails the host's readback: a jaded starter keeps his saved sharpness (level 100 = not written).
        rng = random.Random(7); seen = set()
        for _ in range(3000):
            d = S.draw(rng, jadedness=True)
            for v, jd in zip(d['sharp'], d['jade']):
                if jd: self.assertEqual(v, 100)
                else: seen.add(v)
        self.assertEqual(seen, {100, *S.SHARPNESS})

    def test_jaded_starters_sharpness_left_as_saved(self):
        c = full_config(a=('jade', 3, 850)); c['sharp'] = [60] * 11; c['sharp'][3] = 100
        s, _ = S.apply_config(base_with_profiles(), 0, XI, c, [('A', ID1)], SLOTS); p = s['teams'][0]['players']
        self.assertEqual((p[3]['native_profile']['sharpness'], p[3]['native_profile']['sharpness_secondary']), (7565, 7565))
        self.assertEqual(p[3]['native_profile']['condition'], 10000)
        self.assertEqual((p[4]['native_profile']['sharpness'], p[4]['native_profile']['sharpness_secondary']), (6000, 6000))
        self.assertEqual(S.draw(random.Random(6)), S.draw(random.Random(6), others=False, jadedness=False))

    def test_others_capped_never_raised_slots_kept(self):
        c = full_config(a=('oth', 6, 10), b=('pos', 6, 15), g=('oth', 0, 5))
        s, _ = S.apply_config(base_with_profiles(), 0, XI, c, [('A', ID1)], SLOTS); p = s['teams'][0]['players']
        want = [min(v, 10) for v in [12, 1, 20, 16, 6, 14, 9, 18, 3, 11, 13, 7, 19, 4, 8]]; want[5] = want[7] = 15   # slots 5 and 7: the drawn rating
        self.assertEqual(p[6]['attributes'][:15], want)
        self.assertEqual(p[5]['attributes'][:15], [12, 1, 20, 16, 6, 20, 9, 18, 3, 11, 13, 7, 19, 4, 8])   # no cap drawn: as saved, slot natural
        self.assertEqual(p[0]['attributes'][:15], [12, 1, 20, 16, 6, 14, 9, 18, 3, 11, 13, 7, 19, 4, 8])   # the goalkeeper is never capped
        self.assertEqual(p[15]['attributes'][:15], [12, 1, 20, 16, 6, 14, 9, 18, 3, 11, 13, 7, 19, 4, 8])  # substitutes unchanged

    def test_jadedness_written_and_substitutes_rested(self):
        c = full_config(a=('jade', 3, 850), g=('jade', 0, 1000))
        s, _ = S.apply_config(base_with_profiles(), 0, XI, c, [('A', ID1)], SLOTS); p = s['teams'][0]['players']
        self.assertEqual((p[3]['native_profile']['fatigue_raw'], p[0]['native_profile']['fatigue_raw']), (850, 1000))
        self.assertEqual(p[4]['native_profile']['fatigue_raw'], 0)       # a starter at the baseline: 0, not the saved -500
        self.assertEqual(p[15]['native_profile']['fatigue_raw'], 0)      # substitutes at 0 (no cost), like their 100% condition
        self.assertEqual(s['teams'][1]['players'][3]['native_profile']['fatigue_raw'], 65036)   # the opponent as saved

    def test_without_the_new_factors_nothing_new_is_written(self):
        b = base_with_profiles(); s, _ = S.apply_config(b, 0, XI, pos_config(j6=15), [('A', ID1)], SLOTS); p = s['teams'][0]['players']
        self.assertEqual(p[3]['native_profile']['fatigue_raw'], 65036); self.assertEqual(p[6]['attributes'][2], 20)

    def test_cap_drop(self):
        b = base_with_profiles(); c = full_config(a=('oth', 6, 10))
        s, _ = S.apply_config(b, 0, XI, c, [('A', ID1)], SLOTS)
        drop = S.cap_drop(b['teams'][0], s['teams'][0], XI, SLOTS)
        others = [v for r, v in enumerate([12, 1, 20, 16, 6, 14, 9, 18, 3, 11, 13, 7, 19, 4, 8]) if r not in (5, 7)]
        self.assertAlmostEqual(drop[6], sum(max(0, v - 10) for v in others) / len(others)); self.assertEqual(drop[5], 0.0)

    def test_dump_mismatches_checks_caps_and_jadedness(self):
        def jdump(b):
            d = dump(b)
            for t, td in zip(b['teams'], d['teams']):
                for p, pd in zip(t['players'], td['players']): pd['profile'][18] = p['native_profile']['fatigue_raw']
            return d
        b = base_with_profiles(); cfg = full_config(a=('oth', 6, 5), b=('jade', 2, 700), c=('pos', 2, 13))
        natural = jdump(b); applied = jdump(S.apply_config(b, 0, XI, cfg, [('A', ID1)], SLOTS)[0])
        self.assertEqual(S.dump_mismatches(cfg, XI, applied, natural, 0, [('A', ID1)], SLOTS), [])
        applied['teams'][0]['players'][6]['attributes'][2] = 20; applied['teams'][0]['players'][15]['profile'][18] = 65036
        msgs = S.dump_mismatches(cfg, XI, applied, natural, 0, [('A', ID1)], SLOTS)
        self.assertEqual(len(msgs), 2); self.assertTrue(any('slot 6' in m for m in msgs)); self.assertTrue(any('substitute 15' in m for m in msgs))


try:
    import numpy
    HAVE_NUMPY = True
except ImportError: HAVE_NUMPY = False
MEASURES = ('xPts', 'Pts', 'xGD', 'GD', 'GA', 'xGA', 'GF', 'xGF')


def synthetic_rows(n, seed=5, matches=5, positions=False, others=False, jadedness=False):
    """Rows as load_rows returns them, with known effects: -0.07 per outfield starter at condition 80, -0.10 per one
    at sharpness 50, +0.02 per in-game point of outfield attribute shift, a constant per match, noise sd 1; with
    positions, -0.15 per outfield starter at position rating 8; with others, -0.12 per outfield starter with every other
    position capped at 5 and a further -0.20 if his slot rating is also 10 or lower; with jadedness, -0.09 per
    outfield starter at 850."""
    rng = random.Random(seed); const = [rng.gauss(0, 0.5) for _ in range(matches)]; rows = []
    for c in range(n):
        d = S.draw(rng, positions=positions, others=others, jadedness=jadedness); shift = [3.0 * s for s in d['sign']]; out = range(1, 11)
        y = (-0.07 * sum(d['cond'][j] == 80 for j in out) - 0.10 * sum(d['sharp'][j] == 50 for j in out)
             + 0.02 * sum(shift[j] for j in out) + const[c % matches] + rng.gauss(0, 1))
        if positions: y -= 0.15 * sum(d['pos'][j] == 8 for j in out)
        if others: y -= sum(0.12 + (0.20 if d['pos'][j] <= 10 else 0) for j in out if d['oth'][j] == 5)
        if jadedness: y -= 0.09 * sum(d['jade'][j] == 850 for j in out)
        rows.append({'c': c, 'k': c % matches, **d, 'shift': shift, 'groups': GROUPS, 'm': {k: y for k in MEASURES}, 'minutes': [90.0] * 11})
    return rows, {'matches': [{'xi': XI, 'side': 0} for _ in range(matches)], 'positions': positions, 'others': others, 'jadedness': jadedness}


@unittest.skipUnless(HAVE_NUMPY, 'numpy not installed')
class Analysis(unittest.TestCase):
    def test_fit_recovers_known_effects(self):
        rows, meta = synthetic_rows(6000); f = S.fit(rows, meta, 'xPts', False)
        coef = lambda name: (f['b'][f['names'].index(name)], f['se'][f['names'].index(name)])
        for name, true in (('cond80|OUT', -0.07), ('sharp50|OUT', -0.10), ('cond90|OUT', 0.0), ('attr|CB', 0.02)):
            b, se = coef(name); self.assertLess(abs(b - true), 4 * se, name)

    def test_fit_recovers_position_effect(self):
        rows, meta = synthetic_rows(8000, positions=True); f = S.fit(rows, meta, 'xPts', False)
        coef = lambda name: (f['b'][f['names'].index(name)], f['se'][f['names'].index(name)])
        for name, true in (('pos8|OUT', -0.15), ('pos18|OUT', 0.0), ('cond80|OUT', -0.07)):
            b, se = coef(name); self.assertLess(abs(b - true), 4 * se, name)

    def test_matrix_columns_with_positions(self):
        rows, meta = synthetic_rows(50, positions=True)
        Z, names = S.matrix(rows, meta, False); self.assertEqual(Z.shape, (50, 36 + 2 * len(S.POSITION)))
        self.assertEqual(len(S.matrix(rows, meta, True)[1]), 76 + 6 * len(S.POSITION))
        r = rows[7]; self.assertEqual(Z[7, names.index('pos10|OUT')], sum(r['pos'][j] == 10 for j in range(1, 11)))
        self.assertNotIn('pos10|GK', names)

    def test_fit_recovers_others_and_jadedness(self):
        rows, meta = synthetic_rows(12000, positions=True, others=True, jadedness=True); f = S.fit(rows, meta, 'xPts', False)
        coef = lambda name: (f['b'][f['names'].index(name)], f['se'][f['names'].index(name)])
        for name, true in (('oth5|OUT', -0.12), ('oth5×lowslot|OUT', -0.20), ('oth15|OUT', 0.0), ('jade850|OUT', -0.09),
                           ('jade400|OUT', 0.0), ('pos8|OUT', -0.15), ('cond80|OUT', -0.07)):
            b, se = coef(name); self.assertLess(abs(b - true), 4 * se, name)

    def test_matrix_columns_with_others_and_jadedness(self):
        rows, meta = synthetic_rows(50, positions=True, others=True, jadedness=True)
        Z, names = S.matrix(rows, meta, False)
        self.assertEqual(Z.shape, (50, 36 + 2 * len(S.POSITION) + 3 * len(S.OTHERS) + 3 * len(S.JADED)))
        self.assertEqual(len(S.matrix(rows, meta, True)[1]), 76 + 6 * len(S.POSITION) + 7 * len(S.OTHERS) + 7 * len(S.JADED))
        r = rows[7]; out = range(1, 11)
        self.assertEqual(Z[7, names.index('oth10|OUT')], sum(r['oth'][j] == 10 for j in out))
        self.assertEqual(Z[7, names.index('oth10×lowslot|OUT')], sum(r['oth'][j] == 10 and r['pos'][j] <= 10 for j in out))
        self.assertEqual(Z[7, names.index('jade700|GK')], int(r['jade'][0] == 700)); self.assertNotIn('oth10|GK', names)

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


def write_study(folder, n, seed=9, matches=5, positions=False, others=False, jadedness=False):
    """A study folder with synthetic design.json, meta.json and results.jsonl in the runner's format."""
    import json
    rng = random.Random(seed); configs, lines = [], []
    for c in range(n):
        d = S.draw(rng, positions=positions, others=others, jadedness=jadedness); k = c % matches; configs.append({'c': c, 'k': k, 'seed': c // matches + 1, **d, 'shift': [3.0 * s for s in d['sign']]})
        xg = [round(rng.uniform(0.3, 2.5), 4) for _ in range(2)]
        lines.append({'exp': 'P', 'cond': f'P|{c}|{k}', 'seed': c // matches + 1, 'score': [rng.randint(0, 3), rng.randint(0, 3)], 'xg': xg,
                      'subs': [[0, 70.0, 9, 12, 9]], 'end': 94.0})
    ms = [{'name': f'Home{k}_v_Away{k}_1', 'path': f'/x/Sky_Bet_League_Two/Home{k}_v_Away{k}_1_VER_fm.pkm', 'side': k % 2,
           'competition': 'Sky_Bet_League_Two', 'xi': XI} for k in range(matches)]
    (folder / 'design.json').write_text(json.dumps({'configs': configs}))
    (folder / 'meta.json').write_text(json.dumps({'title': 'Study 31', 'team': 'Any', 'matches': ms, 'fixtures': matches, 'configs': n,
                                                   'pilot': n, 'control_seeds': 20, 'fields': [], 'problems': [], 'positions': positions,
                                                   'others': others, 'jadedness': jadedness}))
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
        self.assertNotIn('Position familiarity', text)

    def test_report_positions_section(self):
        out = Path(tempfile.mkdtemp()); write_study(out, 400, positions=True)
        S.report(argparse.Namespace(out=str(out), season_games=46)); text = (out / 'report.md').read_text()
        self.assertIn('Position familiarity curve', text); self.assertIn('| 8 |', text); self.assertNotIn('nan', text.lower())
        self.assertNotIn('Positions around the slot', text); self.assertNotIn('Jadedness', text)

    def test_report_others_and_jadedness_sections(self):
        out = Path(tempfile.mkdtemp()); write_study(out, 600, positions=True, others=True, jadedness=True)
        S.report(argparse.Namespace(out=str(out), season_games=46)); text = (out / 'report.md').read_text()
        for h in ('Positions around the slot', 'Jadedness, one player', '| 850 |', 'jadedness 1000'):
            self.assertIn(h, text)
        self.assertNotIn('nan', text.lower())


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
