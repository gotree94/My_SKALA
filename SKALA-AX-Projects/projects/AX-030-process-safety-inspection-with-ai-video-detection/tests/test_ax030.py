import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["frame_count"], 4)
        by = {f["id"]: f for f in r["frames"]}
        self.assertEqual(by["CAM-01"]["risk_level"], "정상")
        self.assertGreaterEqual(by["CAM-02"]["helmet_violations"], 1)
        self.assertTrue(by["CAM-03"]["intrusion"])
        self.assertTrue(by["CAM-04"]["fire_detected"])
        self.assertTrue((base / "output" / "frames" / "CAM-04_annotated.png").exists())
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
