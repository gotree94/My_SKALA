import unittest
from pathlib import Path
from src.model import ProjectInput
from src.engine import review

class T(unittest.TestCase):
    def test_review(self):
        p = ProjectInput.from_json(Path(__file__).resolve().parents[1]/"data/sample_input.json")
        r = review(p)
        self.assertLess(r["score"], 100)
        codes = {i["code"] for i in r["issues"]}
        self.assertIn("MISS-DISC", codes)
        self.assertIn("MISS-SPEC", codes)
        self.assertIn("NO-NORTH", codes)

if __name__ == "__main__": unittest.main()
