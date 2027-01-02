import unittest
from pathlib import Path
from src.engine import run
class T(unittest.TestCase):
    def test(self):
        base=Path(__file__).resolve().parents[1]
        r=run(str(base/'data/sample_input.json'), str(base/'output'))
        self.assertTrue(r['reachable'])
        self.assertEqual(len(r['order']),4)
        self.assertTrue((base/'output/path.svg').exists())
if __name__=='__main__': unittest.main()
