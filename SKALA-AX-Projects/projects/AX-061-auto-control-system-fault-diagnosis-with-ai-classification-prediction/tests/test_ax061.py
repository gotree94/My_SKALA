import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["component_count"], 4)
        self.assertEqual(r["components"][0]["component"], "MV-201")
        self.assertEqual(r["components"][0]["fault_type"], "액추에이터 응답지연")
        self.assertEqual(r["alert_count"], 2)
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
