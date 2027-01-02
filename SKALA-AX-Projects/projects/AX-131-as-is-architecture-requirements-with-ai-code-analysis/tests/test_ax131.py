import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["module_count"], 8)
        self.assertEqual(r["risk"], "HIGH")
        self.assertGreaterEqual(r["high_finding_count"], 2)
        self.assertGreaterEqual(r["requirement_count"], 5)
        mods = {m["module"] for m in r["modules"]}
        self.assertIn("OrderService", mods)
        self.assertTrue(any(f["type"] == "높은 결합도" for f in r["findings"]))
        self.assertTrue((base / "output" / "report.html").exists())
        self.assertTrue((base / "output" / "report.md").exists())


if __name__ == "__main__":
    unittest.main()
