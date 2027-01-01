import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["status"], "CRITICAL")
        issues = {(f["device"], f["issue"]) for f in r["findings"]}
        self.assertIn(("EDGE-R1", "반복 인증 실패"), issues)
        self.assertIn(("CORE-SW1", "링크 플랩/불안정"), issues)
        self.assertIn(("BR-RT2", "반복 재부팅"), issues)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
