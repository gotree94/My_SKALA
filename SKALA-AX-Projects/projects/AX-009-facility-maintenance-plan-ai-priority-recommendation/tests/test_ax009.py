import unittest
from pathlib import Path
from src.engine import run
class T(unittest.TestCase):
    def test(self):
        base=Path(__file__).resolve().parents[1]
        r=run(str(base/'data/sample_input.json'), str(base/'output'))
        self.assertEqual(r['items'][0]['name'],'주차장 바닥판 누수')
        self.assertTrue(isinstance(r['planned_cost'], float) or isinstance(r['planned_cost'], int))
if __name__=='__main__': unittest.main()
