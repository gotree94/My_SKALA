import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertAlmostEqual(r["oee_pct"], r["availability_pct"] * r["performance_pct"] * r["quality_pct"] / 10000, delta=0.1)
        self.assertEqual(r["defect_count"], 30)
        self.assertTrue(any(x["type"] == "고장정지" for x in r["losses"]))
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
