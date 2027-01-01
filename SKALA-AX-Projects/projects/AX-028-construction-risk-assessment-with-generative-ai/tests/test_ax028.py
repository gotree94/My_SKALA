import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["task_count"], 4)
        self.assertGreater(r["high_risk_count"], 0)
        self.assertTrue(any("화기작업 허가" in p for p in r["permits_required"]))
        self.assertTrue((base / "output" / "report.html").exists())
        # confined space should have high risk
        t4 = [t for t in r["tasks"] if t["task_id"] == "T-04"][0]
        self.assertEqual(t4["overall_level"], "고위험")


if __name__ == "__main__":
    unittest.main()
