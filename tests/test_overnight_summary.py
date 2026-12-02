"""Tests for port/validation/overnight.py's summarise: a host log becomes one results row (Study 36: condition)."""
import json, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'port/validation'))
import overnight


def log(events):
    f = Path(tempfile.mkdtemp()) / 'run.jsonl'; f.write_text(''.join(json.dumps(e) + '\n' for e in events)); return f


BASE = [{'event': 'native_match_statistics', 'teams': [{'xg': 1.2, 'shots': 10, 'shots_on_target': 4, 'possession': 0.5, 'passes': 400, 'completed_passes': 300}] * 2},
        {'event': 'natural_match_finished', 'score': [1, 0], 'clock': 23040}]


class Condition(unittest.TestCase):
    def test_condition_readings_kept(self):
        ev = [{'event': 'native_condition_kickoff', 'side': 0, 'players': [[0, 9700], [5, 9600], [12, 9200]]},
              {'event': 'native_condition_kickoff', 'side': 1, 'players': [[0, 10000]]},
              {'event': 'native_on_pitch_change', 'side': 0, 'roster_index': 5, 'on': False, 'slot': 255, 'clock': 16800, 'tick': 1, 'condition': 7100},
              {'event': 'native_on_pitch_change', 'side': 0, 'roster_index': 12, 'on': True, 'slot': 5, 'clock': 16800, 'tick': 1, 'condition': 9200},
              {'event': 'native_condition_full_time', 'side': 0, 'clock': 23040, 'players': [[0, 8300, 1, 9709, 10000, 0], [5, 7100, 0, 9600, 10000, 0], [12, 8500, 1, 9200, 10000, 0]]},
              {'event': 'native_condition_full_time', 'side': 1, 'clock': 23040, 'players': [[0, 8800, 1, 10000, 10000, 0]]}] + BASE
        r = overnight.summarise(log(ev))
        self.assertEqual(r['condition']['ko'], [[0, 0, 9700], [0, 5, 9600], [0, 12, 9200], [1, 0, 10000]])
        self.assertEqual(r['condition']['off'], [[0, 5, 70.0, 7100]])
        self.assertEqual(r['condition']['ft'], [[0, 0, 8300, 1], [0, 5, 7100, 0], [0, 12, 8500, 1], [1, 0, 8800, 1]])
        self.assertEqual(r['subs'], [[0, 70.0, 5, 12, 5]])

    def test_injury_found_from_incident_and_pitch(self):
        # incident type 6 at 43' on side 0; the player who left with his slot (not 255) and did not return is roster 4,
        # a starter; roster 2's brief exit (back on) and roster 7's earlier, returned exit are not him
        ev = [{'event': 'native_on_pitch_initial', 'side': 0, 'roster_indices': list(range(11))},
              {'event': 'native_on_pitch_change', 'side': 0, 'roster_index': 7, 'on': False, 'slot': 7, 'clock': 30 * 240},
              {'event': 'native_on_pitch_change', 'side': 0, 'roster_index': 7, 'on': True, 'slot': 7, 'clock': 30 * 240 + 3},
              {'event': 'native_on_pitch_change', 'side': 0, 'roster_index': 4, 'on': False, 'slot': 4, 'clock': int(41.7 * 240), 'condition': 7252},
              {'event': 'native_on_pitch_change', 'side': 0, 'roster_index': 2, 'on': False, 'slot': 2, 'clock': 42 * 240},
              {'event': 'native_on_pitch_change', 'side': 0, 'roster_index': 2, 'on': True, 'slot': 2, 'clock': 42 * 240 + 2},
              {'event': 'native_on_pitch_change', 'side': 0, 'roster_index': 21, 'on': True, 'slot': 4, 'clock': int(42.5 * 240)},
              {'event': 'native_final_incident_registry', 'incidents': [{'native_type': 6, 'side': 0, 'roster_index': 9, 'nominal_minute': 43, 'added_minute': 0}]}] + BASE
        r = overnight.summarise(log(ev))
        self.assertEqual(r['injuries'], [[0, 4, 43, True, 41.7, 21, 7252]])
        self.assertEqual(overnight.summarise(log(BASE))['injuries'], [])

    def test_without_condition_events_no_key(self):
        self.assertNotIn('condition', overnight.summarise(log(BASE)))


if __name__ == '__main__':
    unittest.main()
