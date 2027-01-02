import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["overall"], "PASS")
        self.assertEqual(r["requirement_count"], 3)
        self.assertEqual(r["total_cases"], 8)
        self.assertEqual(r["failed"], 0)
        self.assertTrue((base / "output" / "generated_order_service.py").exists())
        self.assertTrue((base / "output" / "generated_test_order_service.py").exists())
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
