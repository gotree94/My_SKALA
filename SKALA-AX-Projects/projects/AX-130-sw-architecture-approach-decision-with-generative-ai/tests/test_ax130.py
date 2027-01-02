import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(len(r["candidates"]), 5)
        self.assertEqual(r["selected"], "모듈러 모놀리식")
        self.assertEqual(r["candidates"][0]["rank"], 1)
        self.assertGreater(len(r["constraint_hints"]), 0)
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertTrue((base / "output" / "report.md").exists())


if __name__ == "__main__":
    unittest.main()
