"""AX-002 재질·조명 AI 렌더링 CLI 진입점."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.advisor import recommend
from src.model import RenderResult, SceneInput
from src.renderer import render_scene
from src.report import render_html, render_markdown, results_to_json


def main() -> int:
    parser = argparse.ArgumentParser(description="AX-002 건축 3D 재질·조명 AI 렌더링")
    parser.add_argument("--input", default=str(BASE_DIR / "data" / "sample_scene.json"))
    parser.add_argument("--out", default=str(BASE_DIR / "output"))
    args = parser.parse_args()

    try:
        scene = SceneInput.from_json(args.input)
    except (OSError, KeyError, ValueError, TypeError) as exc:
        print(f"입력 오류: {exc}", file=sys.stderr)
        return 1

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[RenderResult] = []
    for mood in scene.moods:
        mass_materials, lighting, rationale, score = recommend(scene, mood)
        img_path = out_dir / f"render_{mood.id}.png"
        render_scene(scene, lighting, mass_materials, str(img_path))
        results.append(RenderResult(
            mood_id=mood.id, mood_name=mood.name, lighting=lighting,
            mass_materials=mass_materials, rationale_ko=rationale,
            image_path=str(img_path), score=score,
            metrics={"window_ratio_avg": round(
                sum(m.window_ratio for m in scene.masses) / len(scene.masses), 3
            )},
        ))

    results.sort(key=lambda r: r.score, reverse=True)
    html_path = out_dir / "report.html"
    md_path = out_dir / "report.md"
    json_path = out_dir / "results.json"
    render_html(results, scene, str(html_path))
    render_markdown(results, scene, str(md_path))
    results_to_json(results, scene, str(json_path))

    print(f"단지: {scene.site.name} | 분위기 {len(results)}개 렌더 생성")
    for r in results:
        print(f"  {r.mood_name} | 조명 {r.lighting.name} | 신뢰도 {r.score:.0f}/100 | "
              f"재질 {', '.join(sorted(set(r.mass_materials.values())))}")
    print(f"최우선: {results[0].mood_name} ({results[0].score:.0f}/100)")
    print(f"산출물: {html_path}, {md_path}, {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
