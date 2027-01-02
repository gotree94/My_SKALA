import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["total"]["defects"], 4)
        # M2 should be top defect machine
        self.assertEqual(r["by_machine"][0]["value"], "M2")
        self.assertTrue(any("temperature" == p["param"] for p in r["parameter_insights"]))
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
