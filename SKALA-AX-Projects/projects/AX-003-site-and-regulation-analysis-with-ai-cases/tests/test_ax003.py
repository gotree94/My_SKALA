import json, tempfile, unittest
from pathlib import Path
from src.model import ProjectInput
from src.engine import analyze
from src.report import render_html, render_markdown, results_to_json

DATA = Path(__file__).resolve().parents[1] / "data" / "sample_input.json"


class TestAX003(unittest.TestCase):
    def setUp(self):
        self.p = ProjectInput.from_json(DATA)

    def test_load(self):
        self.assertEqual(self.p.site.zone, "일반상업지역")
        self.assertEqual(len(self.p.cases), 3)

    def test_analyze_pass(self):
        r = analyze(self.p)
        self.assertGreaterEqual(r.score, 80)
        self.assertTrue(any(c.name == "건폐율" and c.status == "적합" for c in r.checks))
        self.assertEqual(r.case_matches[0]["zone"], "일반상업지역")

    def test_violation_detected(self):
        d = self.p.to_dict()
        d["plan"]["height"] = 99
        r = analyze(ProjectInput.from_dict(d))
        self.assertTrue(any(c.name == "최고높이" and c.status == "부적합" for c in r.checks))

    def test_reports(self):
        r = analyze(self.p)
        with tempfile.TemporaryDirectory() as td:
            hp, mp, jp = [str(Path(td)/n) for n in ("r.html","r.md","r.json")]
            render_html(self.p, r, hp); render_markdown(self.p, r, mp); results_to_json(self.p, r, jp)
            self.assertIn("법규 체크", Path(hp).read_text(encoding="utf-8"))
            self.assertIn("유사 사례 비교", Path(mp).read_text(encoding="utf-8"))
            self.assertIn("result", json.loads(Path(jp).read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
