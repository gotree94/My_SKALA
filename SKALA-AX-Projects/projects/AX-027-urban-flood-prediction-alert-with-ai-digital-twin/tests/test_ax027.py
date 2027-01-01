import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(len(r["zones"]), 4)
        by = {z["zone"]: z for z in r["zones"]}
        self.assertGreater(by["C 하천 인접"]["flood_depth_cm"], by["D 고지대"]["flood_depth_cm"])
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
