import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        by = {t["name"]: t for t in r["tag_results"]}
        self.assertEqual(by["유입유량"]["status"], "정상")
        self.assertEqual(by["펌프토출압력"]["status"], "위험")
        self.assertEqual(by["저수조수위"]["status"], "주의")  # stuck
        self.assertEqual(by["잔류염소"]["status"], "위험")  # low
        self.assertGreaterEqual(len(r["layout"]["sections"]), 3)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
