import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["node_count"], 4)
        self.assertEqual(r["anomaly_count"], 1)
        self.assertEqual(r["nodes"][1]["node"], "N-CVD02")
        self.assertEqual(r["nodes"][1]["status"], "주의")
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
