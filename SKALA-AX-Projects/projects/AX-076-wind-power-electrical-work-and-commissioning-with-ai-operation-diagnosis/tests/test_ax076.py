import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["stats"]["entity_count"], 4)
        self.assertGreater(r["stats"]["anomaly_count"], 0)
        self.assertEqual(r["overall"], "FAIL")
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertTrue((base / "output" / "report.md").exists())
        self.assertTrue((base / "output" / "results.json").exists())


if __name__ == "__main__":
    unittest.main()
