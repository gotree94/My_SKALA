import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["status"], "지연")
        self.assertEqual(r["progress_gap_p"], -7.0)
        self.assertEqual(r["high_issue_count"], 1)
        self.assertEqual(r["milestone_done"], 1)
        self.assertIn("상황보고서", r["report_text"])
        self.assertTrue((base / "output" / "status_report.md").exists())


if __name__ == "__main__":
    unittest.main()
