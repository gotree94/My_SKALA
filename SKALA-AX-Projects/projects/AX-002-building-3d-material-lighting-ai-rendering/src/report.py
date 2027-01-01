"""분위기별 렌더 비교 리포트(HTML/Markdown/JSON) 생성."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from .model import RenderResult, SceneInput


def _esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _rgb(color: tuple[int, int, int]) -> str:
    return f"rgb({color[0]}, {color[1]}, {color[2]})"


def _table_rows(results: list[RenderResult]) -> str:
    rows = []
    for r in results:
        rows.append(
            "| {} | {} | {} | {} | {:.0f} |".format(
                _esc(r.mood_name),
                _esc(r.lighting.name),
                _esc(", ".join(sorted(set(r.mass_materials.values())))),
                "최우선" if r is results[0] else "",
                r.score,
            )
        )
    return "\n".join(rows)


def render_html(results: list[RenderResult], scene: SceneInput,
                out_path: str) -> str:
    mat_map = scene.material_map()
    cards = []
    for r in results:
        img_name = Path(r.image_path).name
        swatches = "".join(
            f"<span class='sw' style='background:{_rgb(mat_map[mid].color)}' "
            f"title='{_esc(mat_map[mid].name)}'></span>"
            for mid in sorted(set(r.mass_materials.values()))
        )
        badge = "<span class='badge'>최우선 콘셉트</span>" if r is results[0] else ""
        cards.append(f"""
        <section class="card">
          <h2>{_esc(r.mood_name)} {badge}</h2>
          <div class="grid">
            <img src="{_esc(img_name)}" alt="{_esc(r.mood_name)} 렌더링">
            <div class="info">
              <table class="kv">
                <tr><th>조명 프리셋</th><td>{_esc(r.lighting.name)}</td></tr>
                <tr><th>태양 방위/고도</th><td>{r.lighting.sun_azimuth:.0f}° / {r.lighting.sun_elevation:.0f}°</td></tr>
                <tr><th>환경광</th><td>{r.lighting.ambient:.2f}</td></tr>
                <tr><th>실내 발광</th><td>{r.lighting.interior_glow:.2f}</td></tr>
                <tr><th>추천 재질</th><td>{swatches} {_esc(', '.join(sorted(set(mat_map[mid].name for mid in r.mass_materials.values()))))}</td></tr>
                <tr><th>추천 신뢰도</th><td><b>{r.score:.0f} / 100</b></td></tr>
              </table>
              <h3>AI 추천 근거</h3>
              <p>{_esc(r.rationale_ko)}</p>
            </div>
          </div>
        </section>""")

    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AX-002 재질·조명 AI 렌더링 비교 · {_esc(scene.site.name)}</title>
<style>
body {{ font-family: 'Malgun Gothic','Apple SD Gothic Neo',sans-serif; margin: 0; padding: 28px;
        background: #f2f5f9; color: #1f2933; }}
.container {{ max-width: 1120px; margin: 0 auto; }}
h1 {{ font-size: 24px; margin-bottom: 4px; }}
h2 {{ font-size: 19px; margin: 0 0 14px; }}
h3 {{ font-size: 14px; margin: 14px 0 6px; color: #334e68; }}
.sub {{ color: #52606d; margin-top: 0; }}
.card {{ background: #fff; border-radius: 10px; padding: 22px; margin: 18px 0;
         box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
.summary {{ background: #fff; border-radius: 10px; padding: 22px; }}
table {{ border-collapse: collapse; width: 100%; font-size: 13px; }}
th, td {{ border: 1px solid #d9e2ec; padding: 7px 10px; text-align: left; }}
th {{ background: #f0f4f8; }}
.grid {{ display: grid; grid-template-columns: minmax(340px, 1.4fr) 1fr; gap: 22px; align-items: start; }}
.grid img {{ width: 100%; height: auto; border: 1px solid #e4e7eb; border-radius: 6px; }}
.kv th {{ width: 42%; }}
.sw {{ display: inline-block; width: 16px; height: 16px; border-radius: 3px;
       border: 1px solid #8898aa; vertical-align: middle; margin-right: 3px; }}
.badge {{ font-size: 12px; background: #e6f4ea; color: #137333; padding: 3px 8px;
          border-radius: 12px; margin-left: 8px; }}
@media (max-width: 820px) {{ .grid {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="container">
  <h1>AX-002 · 건축 3D 재질·조명 AI 렌더링 비교</h1>
  <p class="sub">{_esc(scene.site.name)} · 매스 {len(scene.masses)}개 ·
     재질 {len(scene.materials)}종 · 조명 {len(scene.lighting)}종 · 분위기 {len(results)}종</p>
  <div class="summary">
    <h2>콘셉트 비교 요약</h2>
    <table>
      <thead><tr><th>분위기</th><th>조명</th><th>추천 재질 ID</th><th>권고</th><th>신뢰도</th></tr></thead>
      <tbody>
{_table_rows(results)}
      </tbody>
    </table>
  </div>
  {"".join(cards)}
</div>
</body>
</html>
"""
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(doc)
    return doc


def render_markdown(results: list[RenderResult], scene: SceneInput,
                    out_path: str) -> str:
    mat_map = scene.material_map()
    lines = [
        "# AX-002 재질·조명 AI 렌더링 비교 리포트",
        "",
        f"- **단지명**: {scene.site.name}",
        f"- **매스**: {len(scene.masses)}개 / **재질**: {len(scene.materials)}종 / "
        f"**조명**: {len(scene.lighting)}종",
        "",
        "## 콘셉트 비교표",
        "",
        "| 분위기 | 조명 | 추천 재질 | 권고 | 신뢰도 |",
        "|---|---|---|---|---:|",
        _table_rows(results),
        "",
    ]
    for r in results:
        lines += [
            f"## {r.mood_name}",
            "",
            f"- **렌더 이미지**: `{Path(r.image_path).name}`",
            f"- **조명**: {r.lighting.name} (방위 {r.lighting.sun_azimuth:.0f}°, "
            f"고도 {r.lighting.sun_elevation:.0f}°, 환경광 {r.lighting.ambient:.2f}, "
            f"실내발광 {r.lighting.interior_glow:.2f})",
            f"- **AI 추천 근거**: {r.rationale_ko}",
            "- **매스별 재질**:",
        ]
        for mid, mat_id in r.mass_materials.items():
            lines.append(f"  - {mid}: {mat_map[mat_id].name} (`{mat_id}`)")
        lines.append("")
    lines += [
        "## 권고",
        "",
        f"추천 신뢰도 기준 최우선 콘셉트는 **{results[0].mood_name}**"
        f"(신뢰도 {results[0].score:.0f}/100)입니다.",
        "",
    ]
    text = "\n".join(lines)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    return text


def results_to_json(results: list[RenderResult], scene: SceneInput,
                    out_path: str) -> None:
    payload: dict[str, Any] = {
        "scene": scene.to_dict(),
        "results": [r.to_dict() for r in results],
        "recommended_mood": results[0].mood_id if results else None,
    }
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
