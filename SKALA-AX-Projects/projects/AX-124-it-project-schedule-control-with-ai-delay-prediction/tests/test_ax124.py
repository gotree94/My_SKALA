import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["task_count"], 5)
        self.assertEqual(r["total_delay_d"], 3)
        self.assertEqual(r["tasks"][0]["id"], "T2")
        self.assertIn("T3", r["tasks"][0]["impacts"])
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
