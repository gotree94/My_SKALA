import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["tool_count"], 6)
        self.assertEqual(r["outlier_count"], 1)
        by = {x["tool"]: x for x in r["tools"]}
        self.assertEqual(by["CVD-05"]["flag"], "이상 편차")
        self.assertEqual(by["CVD-03"]["performance_index"], 100.0)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
