import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["step_count"], 2)
        self.assertGreater(r["anomaly_count"], 0)
        by = {s["step"]: s for s in r["steps"]}
        self.assertEqual(by["ETCH-01"]["suspect_variable"], "rf_power_w")
        self.assertEqual(by["CVD-02"]["anomaly_count"], 0)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
