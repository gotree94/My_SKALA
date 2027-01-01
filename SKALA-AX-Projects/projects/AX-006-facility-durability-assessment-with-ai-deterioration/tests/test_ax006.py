import unittest
from pathlib import Path
from src.model import ProjectInput
from src.engine import analyze

class T(unittest.TestCase):
    def test_analyze(self):
        inp=ProjectInput.from_json(Path(__file__).resolve().parents[1]/'data/sample_input.json')
        r=analyze(inp)
        self.assertEqual(len(r['components']),4)
        # slab in deicing salt should be worse than wall
        by={c['name']:c for c in r['components']}
        self.assertGreater(by['바닥판']['deterioration_index'], by['측벽']['deterioration_index'])
        self.assertIn(by['바닥판']['grade'], ('C','D','E'))

if __name__=='__main__': unittest.main()
