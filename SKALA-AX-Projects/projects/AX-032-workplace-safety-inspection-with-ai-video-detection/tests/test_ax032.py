import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["area_count"], 3)
        by = {a["area_id"]: a for a in r["areas"]}
        self.assertEqual(by["A-01"]["compliance_rate"], 100.0)
        self.assertEqual(by["A-02"]["verdict"], "시정 필요")
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
