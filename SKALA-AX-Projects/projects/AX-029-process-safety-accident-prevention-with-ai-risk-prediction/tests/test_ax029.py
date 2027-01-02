import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["count"], 5)
        by = {s["id"]: s for s in r["scenarios"]}
        self.assertEqual(by["S-01"]["risk_level"], "정상")
        self.assertIn(by["S-02"]["risk_level"], ("긴급", "경고"))
        self.assertIn(by["S-03"]["risk_level"], ("긴급", "경고"))
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertTrue((base / "output" / "report.md").exists())


if __name__ == "__main__":
    unittest.main()
