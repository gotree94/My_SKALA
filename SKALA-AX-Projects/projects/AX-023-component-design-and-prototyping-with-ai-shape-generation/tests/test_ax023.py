import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(len(r["variants"]), 3)
        self.assertTrue((base / "output" / "report.html").exists())
        # best stl exists
        stls = list((base / "output").glob("best_*.stl"))
        self.assertTrue(len(stls) >= 1)
        # svg exists
        self.assertTrue((base / "output" / "solid.svg").exists())


if __name__ == "__main__":
    unittest.main()
