"""Study 35 (position ratings around the slot): neighbour table, design draws, scenario edits, analysis.
Run: .venv/bin/python -m unittest tests.test_study35"""
import argparse, json, random, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in ('src', 'scripts', 'port/validation'): sys.path.insert(0, str(ROOT / p))
import study35_position_neighbours as S

try:
    import numpy
    HAVE_NUMPY = True
except ImportError: HAVE_NUMPY = False

ID = {'DL': 2, 'DC': 3, 'DR': 4, 'DM': 5, 'ML': 6, 'MC': 7, 'MR': 8, 'AML': 9, 'AMC': 10, 'AMR': 11, 'ST': 12, 'WBL': 13, 'WBR': 14}
SPEC_TABLE = {'DL': 'DC WBL', 'DC': 'DL DR DM', 'DR': 'DC WBR', 'WBL': 'DL DM ML', 'WBR': 'DR DM MR', 'DM': 'DC WBL WBR MC',
              'ML': 'WBL MC AML', 'MC': 'DM ML MR AMC', 'MR': 'WBR MC AMR', 'AML': 'ML AMC', 'AMC': 'MC AML AMR ST',
              'AMR': 'MR AMC', 'ST': 'AMC'}   # the design's section 5, verbatim
GROUPS = ['GK', 'FB', 'CB', 'CB', 'FB', 'DM', 'DM', 'AM', 'AM', 'ST', 'ST']
XI = [(i, g) for i, g in enumerate(GROUPS)]
# the League Two layout: GK, DR, DC, DC, DL, DM/MC, AMC/MC (split), DM, AMR, AML, ST
SLOTS = [(0, 0), (4, 4), (3, 3), (3, 3), (2, 2), (5, 7), (10, 7), (5, 5), (11, 11), (9, 9), (12, 12)]
SAVED_RATINGS = [12, 1, 20, 16, 6, 14, 9, 18, 3, 11, 13, 7, 19, 4, 8]
FIELD = 20   # an attribute id the synthetic tests shift


def team():
    players = [{'attributes': list(SAVED_RATINGS) + [60] * 54,
                'native_profile': {'condition': 9000, 'sharpness': 7565, 'sharpness_secondary': 7565}} for _ in range(18)]
    return {'players': players, 'lineup': list(range(11)), 'roster_size': 18, 'in_match': 'saved'}


def base(): return {'teams': [team(), team()]}


class Table(unittest.TestCase):
    def test_next_to_is_the_designs_table(self):
        for code, names in SPEC_TABLE.items():
            self.assertEqual(S.next_to(ID[code]), {ID[n] for n in names.split()}, code)

    def test_groups_for_a_split_starter(self):
        slot, nxt, other = S.rating_groups((10, 7))   # AMC in possession, MC out
        self.assertEqual(slot, {10, 7}); self.assertEqual(nxt, {9, 11, 12, 5, 6, 8})
        self.assertEqual(other, set(S.OUTFIELD_IDS) - {10, 7, 9, 11, 12, 5, 6, 8})
        self.assertNotIn(0, other); self.assertNotIn(1, other)   # goalkeeper and the unused id 1 never touched

    def test_relations(self):
        r = S.relation
        self.assertEqual(r(ID['DC'], ID['DL']), 'beside'); self.assertEqual(r(ID['DC'], ID['DM']), 'ahead')
        self.assertEqual(r(ID['AMC'], ID['MC']), 'behind'); self.assertEqual(r(ID['DM'], ID['ML']), 'diagonal')
        self.assertEqual(r(ID['DL'], ID['DR']), 'other flank'); self.assertEqual(r(ID['ML'], ID['AMR']), 'other flank')
        self.assertEqual(r(ID['DL'], ID['ML']), 'far'); self.assertEqual(r(ID['ST'], ID['DC']), 'far')
        self.assertEqual(r(ID['ST'], ID['AML']), 'diagonal')
        self.assertEqual(S.relation_to_slots((10, 7), ID['DM']), 'behind')   # nearest of the two: one step behind MC
        self.assertEqual(set(S.RELATIONS), {'beside', 'ahead', 'behind', 'diagonal', 'far', 'other flank'})


class DesignA(unittest.TestCase):
    def test_draw_frequencies(self):
        rng = random.Random(1); slot, ip, nxt, sign = [], [], [], []
        for _ in range(12000):
            d = S.draw_a(rng, SLOTS); slot += [d['slot'][j] for j in (1, 2, 3, 4, 7, 8, 9, 10)]; ip += [d['ip'][j] for j in (5, 6)]
            nxt += d['next'][1:]; sign += d['sign']
            self.assertIsNone(d['slot'][0]); self.assertIsNone(d['next'][0]); self.assertIsNone(d['slot'][5]); self.assertIsNone(d['ip'][1])
        share = lambda xs, v: xs.count(v) / len(xs)
        self.assertAlmostEqual(share(slot, 20), 0.5, delta=0.01)
        for v in S.SLOT_LEVELS: self.assertAlmostEqual(share(slot, v), 0.125, delta=0.008)
        self.assertAlmostEqual(share(ip, 20), 0.5, delta=0.015)
        for v in S.SPLIT_LEVELS: self.assertAlmostEqual(share(ip, v), 0.25, delta=0.015)
        self.assertAlmostEqual(share(nxt, S.SAVED), 0.4, delta=0.01)
        for v in S.AROUND: self.assertAlmostEqual(share(nxt, v), 0.2, delta=0.01)
        self.assertAlmostEqual(share(sign, 1), 0.25, delta=0.01)

    def test_apply_writes_slot_next_other(self):
        d = S.draw_a(random.Random(2), SLOTS)
        d['slot'][2], d['next'][2], d['other'][2] = 10, 1, S.SAVED       # DC: slot 10, next to it at 1, others as saved
        d['ip'][6], d['oop'][6], d['next'][6], d['other'][6] = 1, 20, 20, 10
        d['sign'] = [0] * 11; d['sign'][2] = 1
        s, shifts = S.apply_a(base(), 0, XI, SLOTS, d, [('A', FIELD)]); p = s['teams'][0]['players']
        want = list(SAVED_RATINGS); want[3] = 10
        for r in (2, 4, 5): want[r] = 1
        self.assertEqual(p[2]['attributes'][:15], want); self.assertEqual(p[2]['attributes'][FIELD], 75); self.assertEqual(shifts[2], 3.0)
        want = [12, 1] + [10] * 13; want[10], want[7] = 1, 20
        for r in (9, 11, 12, 5, 6, 8): want[r] = 20
        self.assertEqual(p[6]['attributes'][:15], want)
        self.assertEqual(p[0]['attributes'][:15], SAVED_RATINGS)        # goalkeeper never changed
        self.assertEqual(p[15]['attributes'][:15], SAVED_RATINGS)       # substitutes unchanged
        self.assertEqual(p[15]['native_profile']['condition'], 10000); self.assertEqual(p[2]['native_profile']['sharpness'], 10000)
        self.assertEqual(s['teams'][0]['in_match'], 'assistant'); self.assertEqual(s['teams'][1], base()['teams'][1])

    def test_saved_means(self):
        m = S.saved_means(base()['teams'][0], XI, SLOTS)
        self.assertIsNone(m[0])
        nxt = [SAVED_RATINGS[r] for r in (2, 4, 5)]; other = [SAVED_RATINGS[r] for r in S.OUTFIELD_IDS if r not in (3, 2, 4, 5)]
        self.assertAlmostEqual(m[2][0], sum(nxt) / 3); self.assertAlmostEqual(m[2][1], sum(other) / len(other))

    def test_dump_check_agrees_and_finds_a_change(self):
        d = S.draw_a(random.Random(3), SLOTS); fields = [('A', FIELD)]
        natural = dump(base()); applied = dump(S.apply_a(base(), 0, XI, SLOTS, d, fields)[0])
        self.assertEqual(S.dump_mismatches_a(d, XI, SLOTS, applied, natural, 0, fields), [])
        applied['teams'][0]['players'][4]['attributes'][9] = 17; applied['teams'][1]['players'][2]['attributes'][3] = 2
        msgs = S.dump_mismatches_a(d, XI, SLOTS, applied, natural, 0, fields)
        self.assertEqual(len(msgs), 2); self.assertTrue(any('slot 4' in m for m in msgs)); self.assertTrue(any('opponent' in m for m in msgs))


def dump(b):
    return {'teams': [{'players': [{'attributes': list(p['attributes']), 'profile': [0] * 15 + [p['native_profile']['condition'],
             p['native_profile']['sharpness'], p['native_profile']['sharpness_secondary']] + [0] * 5} for p in t['players']]} for t in b['teams']]}


class DesignB(unittest.TestCase):
    def test_draw_and_apply(self):
        rng = random.Random(4); low = []
        for _ in range(3000):
            d = S.draw_b(rng, SLOTS); self.assertIsNone(d['low'][0]); low.append(len(d['low'][2]))
            self.assertTrue(set(d['low'][6]) <= set(S.OUTFIELD_IDS) - {10, 7})
        self.assertAlmostEqual(sum(low) / len(low), 6.0, delta=0.1)   # 12 candidates, half at 1
        d = S.draw_b(random.Random(5), SLOTS); d['low'][2] = [2, 12]
        s, _ = S.apply_b(base(), 0, XI, SLOTS, d, [('A', FIELD)]); a = s['teams'][0]['players'][2]['attributes'][:15]
        self.assertEqual(a[:2], [12, 1]); self.assertEqual((a[2], a[12], a[3], a[4], a[9]), (1, 1, 20, 20, 20))
        self.assertEqual(s['teams'][0]['players'][0]['attributes'][:15], SAVED_RATINGS)
        natural = dump(base()); applied = dump(s)
        self.assertEqual(S.dump_mismatches_b(d, XI, SLOTS, applied, natural, 0, [('A', FIELD)]), [])


class DesignD(unittest.TestCase):
    def test_find_pairs(self):
        p = S.find_pairs(SLOTS)
        self.assertEqual(p['FB-W'], (4, 9))      # left back (DL) and the left winger (AML)
        self.assertEqual(p['CB-M'], (2, 5))      # first centre back and the first DM/MC
        self.assertEqual(p['MC-AM'], (5, 6))     # a midfielder and the AMC
        self.assertEqual(p['W-ST'], (8, 10))     # a winger and the striker
        champ = [(0, 0), (4, 4), (3, 3), (3, 3), (2, 2), (7, 5), (7, 5), (11, 11), (9, 9), (12, 12), (12, 12)]
        q = S.find_pairs(champ); self.assertEqual(q['FB-W'], (4, 8)); self.assertEqual(q['MC-AM'], (5, 7))

    def test_rule_weights(self):
        nat = [1, 1] + [20] * 13
        self.assertEqual(S.rule_weights(nat, (3, 3)), {})
        r = list(nat); r[3] = 10; self.assertEqual(S.rule_weights(r, (3, 3)), {'slot10': 1.0})
        r[3] = 12.5; w = S.rule_weights(r, (3, 3)); self.assertAlmostEqual(w['slot15'], 0.5); self.assertAlmostEqual(w['slot10'], 0.5)
        r = list(nat); r[3] = 1
        for q in (2, 4, 5): r[q] = 10   # next-to mean 10: low, so the interaction counts
        self.assertEqual(S.rule_weights(r, (3, 3)), {'slot1': 1.0, 'next10': 1.0, 'slotlow×nextlow': 1.0})
        r = list(nat); r[10] = 1; r[7] = 15.5   # split AMC/MC: ip at 1, oop between 20 and 10
        w = S.rule_weights(r, (10, 7)); self.assertEqual(w['ip1'], 1.0); self.assertAlmostEqual(w['oop10'], 0.45)

    def test_swap_prediction_weights(self):
        fb = [1, 1, 20, 12, 1, 1, 1, 1, 1, 1, 1, 1, 1, 15, 1]    # a left back: natural DL, WBL 15
        w = [1, 1, 1, 1, 1, 1, 20, 1, 1, 18, 1, 1, 1, 1, 1]      # a left winger: natural ML, AML 18
        ratings = [None] * 11; ratings[4], ratings[9] = fb, w
        pred = S.swap_weights(ratings, SLOTS, (4, 9))
        before = {}
        for k, v in list(S.rule_weights(fb, (2, 2)).items()) + list(S.rule_weights(w, (9, 9)).items()): before[k] = before.get(k, 0) - v
        after = {}
        for k, v in list(S.rule_weights(fb, (9, 9)).items()) + list(S.rule_weights(w, (2, 2)).items()): after[k] = after.get(k, 0) + v
        want = {k: after.get(k, 0) + before.get(k, 0) for k in set(after) | set(before)}
        self.assertEqual({k: round(v, 9) for k, v in pred.items() if abs(v) > 1e-12}, {k: round(v, 9) for k, v in want.items() if abs(v) > 1e-12})

    def test_swap_exchanges_ratings_and_feet_not_lineup_places(self):
        # Exchanging lineup places does not move players on the pitch (a striker swapped into goal conceded no more), so a
        # swap gives each player the other's position ratings (ids 0-14) and feet (39, 40): all that --level leaves apart.
        b = base(); t = b['teams'][0]; pa, pb = t['lineup'][4], t['lineup'][9]
        for j in list(range(15)) + [39, 40]: t['players'][pa]['attributes'][j] = 3; t['players'][pb]['attributes'][j] = 17
        t['players'][pa]['attributes'][20] = 60; t['players'][pb]['attributes'][20] = 65
        s = S.swap(b, 0, (4, 9)); u = s['teams'][0]
        self.assertEqual(u['lineup'], t['lineup'])
        for j in list(range(15)) + [39, 40]:
            self.assertEqual(u['players'][pa]['attributes'][j], 17); self.assertEqual(u['players'][pb]['attributes'][j], 3)
        self.assertEqual((u['players'][pa]['attributes'][20], u['players'][pb]['attributes'][20]), (60, 65))
        self.assertEqual(t['players'][pa]['attributes'][0], 3)


MEASURES = S.MEASURES


def synthetic_rows(n, seed=6, matches=4):
    """Part A rows with known effects per outfield starter: slot 10 -0.05, slot 1 -0.10, next 1 -0.08, other 1 -0.04,
    as saved next -0.004 per point of shortfall, slot low with next low a further -0.06, ip 1 -0.07; attribute +0.03 a
    point; noise sd 1."""
    rng = random.Random(seed); const = [rng.gauss(0, 0.5) for _ in range(matches)]; rows = []
    saved = [None] + [[rng.uniform(1, 12), rng.uniform(1, 6)] for _ in range(10)]
    for c in range(n):
        d = S.draw_a(rng, SLOTS); y = const[c % matches] + rng.gauss(0, 1); shift = [3.0 * s for s in d['sign']]
        for j in range(1, 11):
            y += {10: -0.05, 1: -0.10}.get(d['slot'][j], 0) + (-0.07 if d['ip'][j] == 1 else 0)
            y += -0.08 * (d['next'][j] == 1) - 0.04 * (d['other'][j] == 1) + 0.03 * shift[j]
            if d['next'][j] == S.SAVED: y -= 0.004 * (20 - saved[j][0])
            if S.slot_low(d, j) and S.around_low(d['next'][j], saved[j][0]): y -= 0.06
        rows.append({**d, 'c': c, 'k': c % matches, 'shift': shift, 'groups': GROUPS, 'saved': saved, 'm': {k: y for k in MEASURES},
                     'minutes': [90.0] * 11})
    return rows, {'matches': [{'xi': XI, 'slots': SLOTS, 'saved': saved} for _ in range(matches)], 'part': 'A'}


@unittest.skipUnless(HAVE_NUMPY, 'numpy not installed')
class AnalysisA(unittest.TestCase):
    def test_fit_recovers_known_effects(self):
        rows, meta = synthetic_rows(15000); f = S.fit_a(rows, 'xPts', False)
        coef = lambda name: (f['b'][f['names'].index(name)], f['se'][f['names'].index(name)])
        for name, true in (('slot10', -0.05), ('slot1', -0.10), ('slot15', 0.0), ('next1', -0.08), ('other1', -0.04), ('next10', 0.0),
                           ('nextS_short', -0.004), ('slotlow×nextlow', -0.06), ('ip1', -0.07), ('oop1', 0.0), ('attr|CB', 0.03)):
            b, se = coef(name); self.assertLess(abs(b - true), 4 * se, name)

    def test_per_group_columns(self):
        rows, meta = synthetic_rows(400); Z, names = S.matrix_a(rows, True)
        self.assertIn('slot10|CB', names); self.assertIn('next1|ST', names); self.assertNotIn('slot10|GK', names)
        r = rows[3]; self.assertEqual(Z[3, names.index('slot10|CB')], sum(r['slot'][j] == 10 for j in (2, 3)))


def write_study(folder, n, seed=7, matches=4):
    rows, meta = synthetic_rows(n, seed, matches); configs, lines = [], []
    rng = random.Random(seed)
    for r in rows:
        configs.append({k: r[k] for k in ('c', 'k', 'slot', 'ip', 'oop', 'next', 'other', 'sign', 'shift')})
        xg = [round(rng.uniform(0.3, 2.5), 4) for _ in range(2)]; passes = [rng.randint(300, 600) for _ in range(2)]
        lines.append({'exp': 'P', 'cond': f"P|{r['c']}|{r['k']}", 'seed': r['c'] // matches + 1, 'score': [rng.randint(0, 3), rng.randint(0, 3)],
                      'xg': xg, 'possession': [0.5, 0.5], 'passes': passes, 'completed_passes': [int(p * 0.8) for p in passes],
                      'subs': [], 'end': 94.0})
    ms = [{'name': f'Home{k}_v_Away{k}_1', 'path': f'/x/Sky_Bet_League_Two/Home{k}_v_Away{k}_1_VER_fm.pkm', 'side': k % 2,
           'competition': 'Sky_Bet_League_Two', 'xi': XI, 'slots': SLOTS, 'saved': meta['matches'][0]['saved']} for k in range(matches)]
    (folder / 'design.json').write_text(json.dumps({'configs': configs}))
    (folder / 'meta.json').write_text(json.dumps({'title': 'Study 35 Part A', 'part': 'A', 'team': ['Any'], 'matches': ms, 'fixtures': matches,
                                                   'configs': n, 'pilot': n, 'fields': [], 'problems': [], 'level': 12}))
    (folder / 'results.jsonl').write_text(''.join(json.dumps(l) + '\n' for l in lines))


@unittest.skipUnless(HAVE_NUMPY, 'numpy not installed')
class ReportA(unittest.TestCase):
    def test_report_sections(self):
        out = Path(tempfile.mkdtemp()); write_study(out, 1500)
        S.report(argparse.Namespace(out=str(out), season_games=46, rule=None)); text = (out / 'report.md').read_text()
        for h in ('Slot rating', 'Next to the slot', 'Every other outfield position', 'Do they add up', 'In possession and out',
                  'A typical natural', 'Specialist', 'Minutes', 'factor'):
            self.assertIn(h, text)
        self.assertNotIn('nan', text.lower()); self.assertNotIn('Home0', text)


@unittest.skipUnless(HAVE_NUMPY, 'numpy not installed')
class ReportD(unittest.TestCase):
    def test_measured_against_predicted(self):
        out, rule = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()); rng = random.Random(8); lines = []
        ratings = [[1, 1] + [rng.choice((1, 1, 10, 15, 20)) for _ in range(13)] for _ in range(11)]
        for j, (ip, op) in enumerate(SLOTS): ratings[j][ip] = ratings[j][op] = 20
        ms = [{'name': f'Home{k}_v_Away{k}_1', 'side': 0, 'competition': 'Sky_Bet_League_Two', 'xi': XI, 'slots': SLOTS,
               'ratings': ratings, 'pairs': {n: list(p) for n, p in S.find_pairs(SLOTS).items()}} for k in range(2)]
        for k in range(2):
            for seed in range(1, 41):
                for cond in [f'C|{k}'] + [f'D|{n}|{k}' for n in S.SWAPS]:
                    lines.append({'cond': cond, 'seed': seed, 'score': [1, 1], 'xg': [rng.uniform(0.5, 2), rng.uniform(0.5, 2)],
                                  'possession': [0.5, 0.5], 'passes': [400, 400], 'completed_passes': [320, 320]})
        (out / 'results.jsonl').write_text(''.join(json.dumps(l) + '\n' for l in lines))
        (out / 'meta.json').write_text(json.dumps({'title': 'Study 35 Part D', 'part': 'D', 'matches': ms, 'fixtures': 2}))
        names = ['slot15', 'slot10', 'slot5', 'slot1', 'ip10', 'ip1', 'oop10', 'oop1', 'next10', 'next1', 'other10', 'other1',
                 'slotlow×nextlow', 'slotlow×otherlow']
        n = len(names); cov = [[0.0001 if i == j else 0.0 for j in range(n)] for i in range(n)]
        (rule / 'analysis.json').write_text(json.dumps({'pooled': {'xPts': {'names': names, 'b': [-0.01 * (i + 1) for i in range(n)], 'cov': cov}}}))
        S.report(argparse.Namespace(out=str(out), season_games=46, rule=str(rule))); text = (out / 'report.md').read_text()
        self.assertIn('Predicted', text); self.assertNotIn('nan', text.lower()); self.assertNotIn('Home0', text)
        for n_ in S.SWAPS: self.assertIn(f'| {n_} |', text)
        self.assertEqual(text.count('| – |'), 0)


if __name__ == '__main__':
    unittest.main()
