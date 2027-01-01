import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertIn(r["overall"], ("적정", "검토필요"))
        self.assertGreater(r["qa_recommend_kpa"], 0)
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertTrue((base / "output" / "report.md").exists())
        self.assertIn("지반 조건", r["report"]["narrative"])


if __name__ == "__main__":
    unittest.main()
