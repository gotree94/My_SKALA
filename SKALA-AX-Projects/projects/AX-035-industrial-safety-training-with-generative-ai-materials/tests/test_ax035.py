import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["module_count"], 6)
        self.assertEqual(len(r["quiz"]), 6)
        self.assertTrue(all(0 <= q["answer"] < len(q["options"]) for q in r["quiz"]))
        self.assertTrue((base / "output" / "training.md").exists())
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
