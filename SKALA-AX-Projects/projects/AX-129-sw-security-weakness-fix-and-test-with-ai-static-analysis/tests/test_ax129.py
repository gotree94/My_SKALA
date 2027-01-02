import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["file_count"], 3)
        self.assertEqual(r["finding_count"], 5)
        self.assertEqual(r["overall"], "PASS")
        self.assertEqual(r["test_passed"], 5)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
