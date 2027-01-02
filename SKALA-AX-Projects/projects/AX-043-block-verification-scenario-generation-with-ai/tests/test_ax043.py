import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["block_count"], 2)
        by = {b["name"]: b for b in r["blocks"]}
        self.assertGreater(by["axi_dma"]["scenario_count"], by["uart_tx"]["scenario_count"])
        self.assertIn("백프레셔", by["axi_dma"]["category_coverage"])
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
