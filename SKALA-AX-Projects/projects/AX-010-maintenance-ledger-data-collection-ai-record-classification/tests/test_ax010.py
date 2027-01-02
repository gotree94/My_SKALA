import unittest
from pathlib import Path
from src.engine import run
class T(unittest.TestCase):
    def test(self):
        base=Path(__file__).resolve().parents[1]
        r=run(str(base/'data/sample_input.json'), str(base/'output'))
        cats={x['text']:x['category'] for x in r['records']}
        self.assertEqual(cats['정기 안전점검 실시, 균열폭 계측'],'점검')
        self.assertEqual(r['total'],5)
if __name__=='__main__': unittest.main()
