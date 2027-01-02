import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        by = {x["item"]: x for x in r["results"]}
        self.assertEqual(by["샘플-정상1"]["judgement"], "합격")
        self.assertEqual(by["샘플-미충진"]["judgement"], "불합격")
        self.assertIn(by["샘플-스크래치"]["judgement"], ("재검", "불합격"))
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
