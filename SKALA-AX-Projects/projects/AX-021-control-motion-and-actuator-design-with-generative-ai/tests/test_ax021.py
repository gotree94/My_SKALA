import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        names = [x["name"] for x in r["recommendations"]]
        self.assertTrue(any("서보" in n or "리니어" in n for n in names))
        self.assertGreater(r["profile"]["total_time_s"], 0)
        self.assertAlmostEqual(r["profile"]["samples"][-1]["pos_mm"], 200, delta=1)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
