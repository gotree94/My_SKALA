import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(len(r["sections"]), 6)
        self.assertEqual(r["trade_count"], 4)
        self.assertGreater(len(r["checklist"]), 15)
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertTrue((base / "output" / "safety_plan.md").exists())


if __name__ == "__main__":
    unittest.main()
