"""AX-001 핵심 엔진 단위 테스트."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.generator import describe_candidate_ko, generate_candidates
from src.metrics import evaluate, format_metrics_ko
from src.model import BuildingPlacement, ParkingBlock, ProjectInput

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_site.json"


class TestModel(unittest.TestCase):
    def setUp(self) -> None:
        self.project = ProjectInput.from_json(DATA_PATH)

    def test_from_json_loads_all_sections(self) -> None:
        self.assertEqual(self.project.site.name, "샘플 주거·근린 복합 단지")
        self.assertEqual(len(self.project.buildings), 4)
        self.assertEqual(self.project.parking.required_spaces, 24)
        self.assertEqual(self.project.site.buildable_rect, (4.0, 6.0, 56.0, 40.0))

    def test_roundtrip_to_dict(self) -> None:
        d = self.project.to_dict()
        reloaded = ProjectInput.from_dict(d)
        self.assertEqual(reloaded.to_dict(), d)

    def test_invalid_dimension_raises(self) -> None:
        d = self.project.to_dict()
        d["site"]["width"] = -10
        with self.assertRaises(ValueError):
            ProjectInput.from_dict(d)

    def test_invalid_setback_raises(self) -> None:
        d = self.project.to_dict()
        d["site"]["setback"]["east"] = 59
        with self.assertRaises(ValueError):
            ProjectInput.from_dict(d)

    def test_invalid_entrance_side_raises(self) -> None:
        d = self.project.to_dict()
        d["site"]["entrance"]["side"] = "diagonal"
        with self.assertRaises(ValueError):
            ProjectInput.from_dict(d)


class TestMetrics(unittest.TestCase):
    def setUp(self) -> None:
        self.project = ProjectInput.from_json(DATA_PATH)

    def test_coverage_and_far_math(self) -> None:
        placements = [BuildingPlacement("A", "A동", 4, 6, 18, 12, 5)]
        m = evaluate(placements, [], self.project)
        self.assertAlmostEqual(m.building_footprint_area, 216.0)
        self.assertAlmostEqual(m.total_floor_area, 1080.0)
        self.assertAlmostEqual(m.coverage, 216.0 / 2700.0)
        self.assertAlmostEqual(m.far, 1080.0 / 2700.0)

    def test_overlap_detection(self) -> None:
        a = BuildingPlacement("A", "A동", 4, 6, 18, 12, 5)
        b = BuildingPlacement("B", "B동", 10, 10, 16, 12, 5)
        m = evaluate([a, b], [], self.project)
        self.assertFalse(m.overlap_free)
        self.assertIn("겹침", " ".join(m.violations))

    def test_setback_violation(self) -> None:
        p = BuildingPlacement("A", "A동", 0, 0, 18, 12, 5)
        m = evaluate([p], [], self.project)
        self.assertFalse(m.setback_ok)

    def test_min_gap_violation(self) -> None:
        a = BuildingPlacement("A", "A동", 4, 6, 18, 12, 5)
        b = BuildingPlacement("B", "B동", 26, 6, 16, 12, 5)
        m = evaluate([a, b], [], self.project)
        self.assertFalse(m.min_gap_ok)
        self.assertAlmostEqual(m.actual_min_gap, 4.0)

    def test_parking_shortfall(self) -> None:
        block = ParkingBlock(4, 6, 10, 10, 4)
        m = evaluate([], [block], self.project)
        self.assertFalse(m.parking_ok)
        self.assertEqual(m.parking_provided, 4)

    def test_score_range_and_format(self) -> None:
        c = generate_candidates(self.project, n_candidates=1, seed=42)[0]
        self.assertGreaterEqual(c.metrics.score, 0)
        self.assertLessEqual(c.metrics.score, 100)
        self.assertIn("종합점수", format_metrics_ko(c.metrics))


class TestGenerator(unittest.TestCase):
    def setUp(self) -> None:
        self.project = ProjectInput.from_json(DATA_PATH)

    def test_generates_requested_candidates(self) -> None:
        cs = generate_candidates(self.project, n_candidates=3, seed=42)
        self.assertEqual(len(cs), 3)
        self.assertTrue(all(c.id and c.title_ko and c.description_ko for c in cs))

    def test_deterministic_with_same_seed(self) -> None:
        a = generate_candidates(self.project, n_candidates=3, seed=7)
        b = generate_candidates(self.project, n_candidates=3, seed=7)
        self.assertEqual([c.to_dict() for c in a], [c.to_dict() for c in b])

    def test_sample_has_feasible_candidate(self) -> None:
        cs = generate_candidates(self.project, n_candidates=3, seed=42)
        self.assertTrue(any(c.metrics.constraints_satisfied for c in cs))

    def test_offline_korean_description(self) -> None:
        cs = generate_candidates(self.project, n_candidates=1, seed=42)
        desc = describe_candidate_ko(cs[0], self.project)
        self.assertIn("건폐율", desc)
        self.assertNotIn("http", desc)


class TestReport(unittest.TestCase):
    def setUp(self) -> None:
        self.project = ProjectInput.from_json(DATA_PATH)

    def test_outputs_created_and_utf8(self) -> None:
        from src.report import render_html, render_markdown, results_to_json

        cs = generate_candidates(self.project, n_candidates=3, seed=42)
        with tempfile.TemporaryDirectory() as td:
            hp, mp, jp = (str(Path(td) / n) for n in ("report.html", "report.md", "results.json"))
            render_html(cs, self.project, hp)
            render_markdown(cs, self.project, mp)
            results_to_json(cs, self.project, jp)
            self.assertIn("charset=\"utf-8\"", Path(hp).read_text(encoding="utf-8").lower())
            self.assertIn("후보 비교표", Path(mp).read_text(encoding="utf-8"))
            payload = json.loads(Path(jp).read_text(encoding="utf-8"))
            self.assertEqual(len(payload["candidates"]), 3)


if __name__ == "__main__":
    unittest.main()
