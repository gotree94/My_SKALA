import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["overall"], "PASS")
        self.assertEqual(r["definition_count"], 2)
        self.assertEqual(r["test_passed"], 3)
        self.assertIn("CREATE PROCEDURE sp_cancel_order", r["definitions"][0]["sql"])
        self.assertIn("CREATE TRIGGER trg_orders_status_audit", r["definitions"][1]["sql"])
        self.assertTrue((base / "output" / "generated_routines.sql").exists())
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
