import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["service_count"], 3)
        self.assertEqual(r["overall_verdict"], "FAIL")
        self.assertIn("payment-service", r["failed_services"])
        self.assertIn("api-gateway", r["failed_services"])
        self.assertEqual(r["services"][1]["service"], "order-service")
        self.assertEqual(r["services"][1]["verdict"], "PASS")
        self.assertGreater(r["total_anomalies"], 0)
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertTrue((base / "output" / "report.md").exists())
        self.assertTrue((base / "output" / "results.json").exists())


if __name__ == "__main__":
    unittest.main()
