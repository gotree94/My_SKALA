import unittest
from pathlib import Path
from src.engine import run
class T(unittest.TestCase):
    def test(self):
        base=Path(__file__).resolve().parents[1]
        r=run(str(base/'data/sample_input.json'), str(base/'output'))
        self.assertEqual(r['components'][0]['name'],'P2 교각')
        self.assertTrue(all('order' in c for c in r['components']))
if __name__=='__main__': unittest.main()
