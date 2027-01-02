import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["task_count"], 3)
        by = {a["task_id"]: a for a in r["assessments"]}
        self.assertEqual(by["T-01"]["matched_cases"][0]["case_id"], "C-01")
        self.assertEqual(by["T-02"]["matched_cases"][0]["case_id"], "C-02")
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
