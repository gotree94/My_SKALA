import unittest
from pathlib import Path
from src.engine import run

class T(unittest.TestCase):
    def test(self):
        base=Path(__file__).resolve().parents[1]
        r=run(str(base/'data/sample_input.json'), str(base/'output'))
        by={i['component']:i for i in r['items']}
        self.assertIn('누수/침투', [c['cause'] for c in by['바닥판']['causes']])
        self.assertEqual(by['교각']['primary_cause'],'하중/구조균열')
        self.assertIn(by['난간벽']['severity'],('C','D'))

if __name__=='__main__': unittest.main()
