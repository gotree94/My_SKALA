import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["event_count"], 6)
        self.assertGreater(r["urgent_count"], 0)
        self.assertTrue((base / "output" / "report.html").exists())
        # closest forklift-pedestrian should be highest risk
        self.assertEqual(r["events"][0]["forklift"], "FL-01")


if __name__ == "__main__":
    unittest.main()
