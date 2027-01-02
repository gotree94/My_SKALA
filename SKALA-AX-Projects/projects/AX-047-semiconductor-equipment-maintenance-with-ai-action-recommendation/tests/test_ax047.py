import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["equipment_count"], 3)
        by = {x["equipment"]: x for x in r["items"]}
        self.assertEqual(by["ETCH-A"]["risk_level"], "낮음")
        self.assertEqual(by["CMP-C"]["risk_level"], "긴급")
        self.assertEqual(r["high_risk_count"], 2)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
