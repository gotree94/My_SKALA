import unittest
from pathlib import Path
from src.model import FloorInput
from src.engine import generate

class T(unittest.TestCase):
    def test_generate(self):
        inp=FloorInput.from_json(Path(__file__).resolve().parents[1]/'data/sample_input.json')
        c=generate(inp)
        self.assertGreaterEqual(len(c),2)
        self.assertTrue(c[0]['metrics']['overlap_free'])
        self.assertIn('score', c[0]['metrics'])

if __name__=='__main__': unittest.main()
