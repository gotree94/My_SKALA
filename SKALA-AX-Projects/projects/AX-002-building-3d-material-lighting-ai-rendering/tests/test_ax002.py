"""AX-002 씬/추천/렌더/리포트 단위 테스트."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from src.advisor import recommend
from src.model import SceneInput
from src.renderer import render_scene
from src.report import render_html, render_markdown, results_to_json

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_scene.json"


class TestModel(unittest.TestCase):
    def setUp(self) -> None:
        self.scene = SceneInput.from_json(DATA_PATH)

    def test_loads_all_sections(self) -> None:
        self.assertEqual(len(self.scene.materials), 5)
        self.assertEqual(len(self.scene.lighting), 4)
        self.assertEqual(len(self.scene.masses), 4)
        self.assertEqual(len(self.scene.moods), 3)

    def test_roundtrip(self) -> None:
        self.assertEqual(SceneInput.from_dict(self.scene.to_dict()).to_dict(),
                         self.scene.to_dict())

    def test_invalid_material_id_raises(self) -> None:
        d = self.scene.to_dict()
        d["masses"][0]["material_id"] = "unknown"
        with self.assertRaises(ValueError):
            SceneInput.from_dict(d)

    def test_mass_out_of_site_raises(self) -> None:
        d = self.scene.to_dict()
        d["masses"][0]["x"] = 999
        with self.assertRaises(ValueError):
            SceneInput.from_dict(d)

    def test_invalid_color_raises(self) -> None:
        d = self.scene.to_dict()
        d["materials"][0]["color"] = [300, 0, 0]
        with self.assertRaises(ValueError):
            SceneInput.from_dict(d)


class TestAdvisor(unittest.TestCase):
    def setUp(self) -> None:
        self.scene = SceneInput.from_json(DATA_PATH)

    def test_recommendation_shape_and_rationale(self) -> None:
        for mood in self.scene.moods:
            mm, light, rationale, score = recommend(self.scene, mood)
            self.assertEqual(set(mm.keys()), {m.id for m in self.scene.masses})
            self.assertIn(light.id, self.scene.lighting_map())
            self.assertIn(mood.name, rationale)
            self.assertGreaterEqual(score, 0)
            self.assertLessEqual(score, 100)

    def test_deterministic(self) -> None:
        m = self.scene.moods[0]
        self.assertEqual(recommend(self.scene, m), recommend(self.scene, m))

    def test_distinct_lighting_for_night_vs_day(self) -> None:
        night = next(x for x in self.scene.moods if x.id == "urban_night")
        day = next(x for x in self.scene.moods if x.id == "minimal_office")
        self.assertNotEqual(recommend(self.scene, night)[1].id,
                            recommend(self.scene, day)[1].id)


class TestRenderer(unittest.TestCase):
    def setUp(self) -> None:
        self.scene = SceneInput.from_json(DATA_PATH)

    def test_render_png_created_with_size(self) -> None:
        mm, light, _, _ = recommend(self.scene, self.scene.moods[0])
        with tempfile.TemporaryDirectory() as td:
            p = str(Path(td) / "test.png")
            render_scene(self.scene, light, mm, p, width=640, height=420)
            self.assertTrue(Path(p).exists())
            with Image.open(p) as im:
                self.assertEqual(im.size, (640, 420))
                self.assertEqual(im.mode, "RGB")

    def test_different_lighting_changes_image(self) -> None:
        mm, _, _, _ = recommend(self.scene, self.scene.moods[0])
        with tempfile.TemporaryDirectory() as td:
            p1, p2 = str(Path(td) / "a.png"), str(Path(td) / "b.png")
            lights = self.scene.lighting_map()
            render_scene(self.scene, lights["day_clear"], mm, p1)
            render_scene(self.scene, lights["night"], mm, p2)
            self.assertNotEqual(Path(p1).read_bytes(), Path(p2).read_bytes())


class TestReport(unittest.TestCase):
    def test_outputs_created_and_utf8(self) -> None:
        from src.model import RenderResult

        scene = SceneInput.from_json(DATA_PATH)
        with tempfile.TemporaryDirectory() as td:
            results = []
            for mood in scene.moods:
                mm, light, rationale, score = recommend(scene, mood)
                img = str(Path(td) / f"render_{mood.id}.png")
                render_scene(scene, light, mm, img)
                results.append(RenderResult(mood.id, mood.name, light, mm,
                                            rationale, img, score))
            hp, mp, jp = (str(Path(td) / n) for n in ("report.html", "report.md", "results.json"))
            render_html(results, scene, hp)
            render_markdown(results, scene, mp)
            results_to_json(results, scene, jp)
            self.assertIn("charset=\"utf-8\"", Path(hp).read_text(encoding="utf-8").lower())
            self.assertIn("콘셉트 비교표", Path(mp).read_text(encoding="utf-8"))
            payload = json.loads(Path(jp).read_text(encoding="utf-8"))
            self.assertEqual(len(payload["results"]), 3)


if __name__ == "__main__":
    unittest.main()
