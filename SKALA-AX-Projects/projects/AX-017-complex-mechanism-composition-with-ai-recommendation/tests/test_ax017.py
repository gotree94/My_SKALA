import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        names = [x["mechanism"] for x in r["recommendations"]]
        self.assertEqual(len(r["recommendations"]), 3)
        self.assertIn("볼스크류+리니어가이드", names)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
