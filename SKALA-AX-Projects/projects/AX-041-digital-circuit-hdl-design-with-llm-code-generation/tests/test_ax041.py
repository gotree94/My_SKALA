import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["circuit_count"], 3)
        self.assertTrue(r["all_verified"])
        self.assertTrue((base / "output" / "hdl" / "cnt_8bit.v").exists())
        self.assertTrue((base / "output" / "hdl" / "tb_adder8.v").exists())


if __name__ == "__main__":
    unittest.main()
