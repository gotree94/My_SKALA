import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(len(r["zones"]), 3)
        # should pick some sensors
        all_picks = [p["sensor"] for z in r["zones"] for p in z["picks"]]
        self.assertTrue(len(all_picks) > 0)
        self.assertTrue(any("진동센서" == p for p in all_picks))
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertLessEqual(r["total_spent"], r["budget"])


if __name__ == "__main__":
    unittest.main()
