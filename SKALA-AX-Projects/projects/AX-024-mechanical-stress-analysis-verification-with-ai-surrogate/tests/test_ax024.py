import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(len(r["cases"]), 3)
        # surrogate should be accurate
        for c in r["cases"]:
            self.assertLess(c["stress_error_pct"], 10.0)
            self.assertLess(c["deflection_error_pct"], 15.0)
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertTrue((base / "output" / "results.json").exists())


if __name__ == "__main__":
    unittest.main()
