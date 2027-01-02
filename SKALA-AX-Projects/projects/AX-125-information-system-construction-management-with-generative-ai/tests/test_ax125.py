import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(len(r["phases"]), 5)
        self.assertEqual(r["issue_count"], 2)
        self.assertEqual(len(r["delayed_phases"]), 2)
        self.assertGreater(r["overall_progress_pct"], 0)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
