import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["event_count"], 6)
        self.assertEqual(r["anomaly_count"], 2)
        self.assertIn("RESET_AND_RETRY", r["handler_code"])
        self.assertTrue((base / "output" / "recovery_handler.py").exists())
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
