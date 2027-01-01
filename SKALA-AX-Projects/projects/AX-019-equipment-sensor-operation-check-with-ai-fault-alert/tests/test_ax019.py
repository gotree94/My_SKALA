import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        by = {s["name"]: s for s in r["sensors"]}
        self.assertEqual(by["모터온도"]["status"], "정상")
        self.assertEqual(by["베어링진동"]["status"], "고장")
        self.assertIn(by["압력센서"]["status"], ("주의", "경고"))
        self.assertIn(by["유량센서"]["status"], ("경고", "고장"))
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
