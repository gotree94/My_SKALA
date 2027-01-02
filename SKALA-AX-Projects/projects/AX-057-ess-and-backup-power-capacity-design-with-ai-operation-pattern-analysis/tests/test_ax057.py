import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["sample_count"], 24)
        self.assertEqual(r["peak_kw"], 415)
        self.assertGreater(r["ess_recommended_kwh"], 0)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
