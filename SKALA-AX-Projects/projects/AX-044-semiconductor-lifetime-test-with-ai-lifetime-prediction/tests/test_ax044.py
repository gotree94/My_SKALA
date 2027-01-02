import unittest
from pathlib import Path
from src.engine import run, arrhenius_af


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["group_count"], 3)
        self.assertGreater(arrhenius_af(0.7, 150, 40), arrhenius_af(0.7, 125, 40))
        self.assertEqual(r["verdict"], "목표 수명 충족")
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
