import json, unittest
from pathlib import Path
from src.detector import run_batch

class T(unittest.TestCase):
    def test_run(self):
        base=Path(__file__).resolve().parents[1]
        out=base/'output'
        r=run_batch(str(base/'data/sample_input.json'), str(out))
        self.assertEqual(r['count'],2)
        self.assertTrue((out/'overlay_sample_wall_1.png').exists())
        self.assertTrue((out/'report.html').exists())

if __name__=='__main__': unittest.main()
