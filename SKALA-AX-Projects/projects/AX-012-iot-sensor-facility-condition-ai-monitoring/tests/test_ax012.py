import unittest
from pathlib import Path
from src.engine import run
class T(unittest.TestCase):
    def test(self):
        base=Path(__file__).resolve().parents[1]
        r=run(str(base/'data/sample_input.json'), str(base/'output'))
        by={s['name']:s for s in r['sensors']}
        self.assertEqual(by['G1 가속도']['status'],'위험')
        self.assertIn(by['S1 균열폭']['status'],('주의','위험'))
if __name__=='__main__': unittest.main()
