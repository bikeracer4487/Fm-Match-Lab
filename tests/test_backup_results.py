"""backup_results.items() works on a clone without port/mac_host/runs (only runs/)."""
import sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for p in ('src', 'scripts'): sys.path.insert(0, str(ROOT / p))
import backup_results as B


class MissingRunFolder(unittest.TestCase):
    def test_items_skip_a_missing_runs_folder(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); (root / 'runs/s1').mkdir(parents=True); (root / 'runs/s1/report.md').write_text('x')
            (root / 'private').mkdir(); saved = root / 'saved'; saved.mkdir()
            fake = mock.Mock(backup_folder=lambda: saved)
            with mock.patch.object(B, 'ROOT', root), mock.patch.dict(sys.modules, {'match_backup': fake}):
                names = [n for n, _, _ in B.items()]
        self.assertIn('runs__s1', names)
        self.assertFalse(any(n.startswith('port_mac_host_runs') for n in names))


if __name__ == '__main__':
    unittest.main()
