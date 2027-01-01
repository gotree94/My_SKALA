"""배치안 비교 리포트(HTML/SVG, Markdown, JSON) 생성."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from .model import LayoutCandidate, ProjectInput

BUILDING_COLORS = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#B279A2", "#72B7B2"]
PARKING_COLOR = "#D9D9D9"


def _esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _svg_plan(candidate: LayoutCandidate, project: ProjectInput,
              size: int = 520) -> str:
    site = project.site
    pad = 28.0
    scale = (size - 2 * pad) / max(site.width, site.height)

    def sx(x: float) -> float:
        return pad + x * scale

    def sy(y: float) -> float:
        return size - pad - y * scale

    parts: list[str] = [
        f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg" '
        f'role="img" aria-label="{_esc(candidate.title_ko)} 배치 평면도">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]
    bx0, by0, bx1, by1 = site.buildable_rect
    parts.append(
        f'<rect x="{sx(bx0):.1f}" y="{sy(by1):.1f}" '
        f'width="{(bx1 - bx0) * scale:.1f}" height="{(by1 - by0) * scale:.1f}" '
        'fill="#F7FAFD" stroke="#9FB6CD" stroke-width="1" stroke-dasharray="5,4"/>'
    )
    parts.append(
        f'<rect x="{sx(0):.1f}" y="{sy(site.height):.1f}" '
        f'width="{site.width * scale:.1f}" height="{site.height * scale:.1f}" '
        'fill="none" stroke="#333333" stroke-width="2"/>'
    )
    ent = site.entrance
    parts.append(
        f'<circle cx="{sx(float(ent["x"])):.1f}" cy="{sy(float(ent["y"])):.1f}" '
        'r="6" fill="#E45756" stroke="#ffffff" stroke-width="1.5"/>'
    )
    for pb in candidate.parking_blocks:
        parts.append(
            f'<rect x="{sx(pb.x):.1f}" y="{sy(pb.y + pb.d):.1f}" '
            f'width="{pb.w * scale:.1f}" height="{pb.d * scale:.1f}" '
            f'fill="{PARKING_COLOR}" stroke="#888888" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{sx(pb.x + pb.w / 2):.1f}" y="{sy(pb.y + pb.d / 2) + 4:.1f}" '
            'text-anchor="middle" font-size="12" fill="#333333">'
            f'주차 {pb.spaces}면</text>'
        )
    for idx, p in enumerate(candidate.placements):
        fill = BUILDING_COLORS[idx % len(BUILDING_COLORS)]
        parts.append(
            f'<rect x="{sx(p.x):.1f}" y="{sy(p.y + p.d):.1f}" '
            f'width="{p.w * scale:.1f}" height="{p.d * scale:.1f}" '
            f'fill="{fill}" fill-opacity="0.82" stroke="#333333" stroke-width="1.2"/>'
        )
        cx, cy = sx(p.x + p.w / 2), sy(p.y + p.d / 2)
        parts.append(
            f'<text x="{cx:.1f}" y="{cy - 3:.1f}" text-anchor="middle" '
            'font-size="13" font-weight="bold" fill="#ffffff">'
            f'{_esc(p.name)}</text>'
        )
        parts.append(
            f'<text x="{cx:.1f}" y="{cy + 13:.1f}" text-anchor="middle" '
            'font-size="11" fill="#ffffff">{0}층 / {1:.0f}×{2:.0f}m</text>'.format(
                p.floors, p.w, p.d
            )
        )
    parts.append(
        f'<text x="{sx(0):.1f}" y="{sy(site.height) - 8:.1f}" font-size="11" fill="#555555">'
        f'대지 {site.width:.0f}m × {site.height:.0f}m · 점선: 건축가능영역 · 빨간점: 진입점</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def _metric_rows(candidates: list[LayoutCandidate]) -> str:
    rows = []
    for c in candidates:
        m = c.metrics
        mark = " **최우선**" if c is candidates[0] else ""
        rows.append(
            "| {} | {} | {:.1f}% | {:.2f} | {}/{} | {:.1f}m | {} | {:.0f} |".format(
                _esc(c.id + mark),
                _esc(c.title_ko),
                m.coverage * 100,
                m.far,
                m.parking_provided,
                m.parking_required,
                m.actual_min_gap,
                "충족" if m.constraints_satisfied else "미충족",
                m.score,
            )
        )
    return "\n".join(rows)


def render_html(candidates: list[LayoutCandidate],
                project: ProjectInput, out_path: str) -> str:
    site = project.site
    cards = []
    for c in candidates:
        m = c.metrics
        viol_html = (
            "<ul>" + "".join(f"<li>{_esc(v)}</li>" for v in m.violations) + "</ul>"
            if m.violations else "<p class='ok'>위반 사항 없음</p>"
        )
        badge = "<span class='badge best'>최우선 후보</span>" if c is candidates[0] else ""
        cards.append(f"""
        <section class="card">
          <h2>{_esc(c.title_ko)} {badge}</h2>
          <div class="grid">
            <div>{_svg_plan(c, project)}</div>
            <div class="info">
              <table class="kv">
                <tr><th>전략</th><td>{_esc(c.strategy)}</td></tr>
                <tr><th>건폐율</th><td>{m.coverage * 100:.1f}% / 허용 {site.max_coverage * 100:.1f}%</td></tr>
                <tr><th>용적률</th><td>{m.far:.2f} / 허용 {site.max_far:.2f}</td></tr>
                <tr><th>연면적</th><td>{m.total_floor_area:.0f} m²</td></tr>
                <tr><th>주차</th><td>{m.parking_provided} / {m.parking_required} 면</td></tr>
                <tr><th>최소 건물 간격</th><td>{m.actual_min_gap:.1f} m / 기준 {project.constraints.min_building_gap:.1f} m</td></tr>
                <tr><th>세트백 충족</th><td>{'예' if m.setback_ok else '아니오'}</td></tr>
                <tr><th>겹침 없음</th><td>{'예' if m.overlap_free else '아니오'}</td></tr>
                <tr><th>종합 점수</th><td><b>{m.score:.0f} / 100</b></td></tr>
              </table>
              <h3>AI 배치 설명</h3>
              <p>{_esc(c.description_ko)}</p>
              <h3>제약 검토</h3>
              {viol_html}
            </div>
          </div>
        </section>""")

    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AX-001 배치안 비교 리포트 · {_esc(site.name)}</title>
<style>
body {{ font-family: 'Malgun Gothic','Apple SD Gothic Neo',sans-serif; margin: 0; padding: 28px;
        background: #f2f5f9; color: #1f2933; }}
.container {{ max-width: 1180px; margin: 0 auto; }}
h1 {{ font-size: 24px; margin-bottom: 4px; }}
h2 {{ font-size: 19px; margin: 0 0 16px; }}
h3 {{ font-size: 14px; margin: 16px 0 6px; color: #334e68; }}
.sub {{ color: #52606d; margin-top: 0; }}
.card {{ background: #fff; border-radius: 10px; padding: 22px; margin: 18px 0;
         box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
.summary {{ background: #fff; border-radius: 10px; padding: 22px; }}
table {{ border-collapse: collapse; width: 100%; font-size: 13px; }}
th, td {{ border: 1px solid #d9e2ec; padding: 7px 10px; text-align: left; }}
th {{ background: #f0f4f8; }}
.grid {{ display: grid; grid-template-columns: minmax(300px, 520px) 1fr; gap: 24px; align-items: start; }}
.grid svg {{ width: 100%; height: auto; border: 1px solid #e4e7eb; border-radius: 6px; }}
.kv th {{ width: 40%; }}
.badge {{ font-size: 12px; background: #e6f4ea; color: #137333; padding: 3px 8px;
          border-radius: 12px; margin-left: 8px; }}
.ok {{ color: #137333; }}
ul {{ margin: 6px 0; padding-left: 20px; color: #b3261e; }}
@media (max-width: 820px) {{ .grid {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="container">
  <h1>AX-001 · 단지 배치계획 AI 배치안 비교</h1>
  <p class="sub">{_esc(site.name)} · 대지 {site.width:.0f}m × {site.height:.0f}m ·
     건폐율 ≤ {site.max_coverage * 100:.0f}% · 용적률 ≤ {site.max_far:.2f} ·
     최대 높이 {site.max_height:.0f}m · 최소 건물 간격 {project.constraints.min_building_gap:.1f}m</p>
  <div class="summary">
    <h2>후보 비교 요약</h2>
    <table>
      <thead><tr><th>안</th><th>전략명</th><th>건폐율</th><th>용적률</th><th>주차</th>
      <th>최소 간격</th><th>제약</th><th>점수</th></tr></thead>
      <tbody>
{_metric_rows(candidates)}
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


def render_markdown(candidates: list[LayoutCandidate],
                    project: ProjectInput, out_path: str) -> str:
    s = project.site
    lines = [
        "# AX-001 배치안 비교 리포트",
        "",
        f"- **단지명**: {s.name}",
        f"- **대지**: {s.width:.0f}m × {s.height:.0f}m ({s.area:.0f} m²)",
        f"- **세트백**: 북 {s.setback['north']:.0f}m / 남 {s.setback['south']:.0f}m / "
        f"동 {s.setback['east']:.0f}m / 서 {s.setback['west']:.0f}m",
        f"- **법규 제약**: 건폐율 ≤ {s.max_coverage * 100:.0f}%, 용적률 ≤ {s.max_far:.2f}, "
        f"최대 높이 {s.max_height:.0f}m",
        f"- **설계 조건**: 최소 건물 간격 {project.constraints.min_building_gap:.1f}m, "
        f"주차 {project.parking.required_spaces}면, 도로 폭 {project.constraints.road_width:.1f}m",
        "",
        "## 후보 비교표",
        "",
        "| 안 | 전략명 | 건폐율 | 용적률 | 주차 | 최소 간격 | 제약 충족 | 점수 |",
        "|---|---|---:|---:|---:|---:|---|---:|",
        _metric_rows(candidates),
        "",
    ]
    for c in candidates:
        m = c.metrics
        lines += [
            f"## {c.title_ko}",
            "",
            f"- **전략**: `{c.strategy}`",
            f"- **AI 설명**: {c.description_ko}",
            f"- **연면적**: {m.total_floor_area:.0f} m² / 건축면적 {m.building_footprint_area:.0f} m²",
            f"- **제약 충족**: {'예' if m.constraints_satisfied else '아니오'}",
        ]
        if m.violations:
            lines.append("- **위반 사항**:")
            lines.extend(f"  - {v}" for v in m.violations)
        lines.append("- **건물 배치**:")
        for p in c.placements:
            lines.append(
                f"  - {p.name}: ({p.x:.0f}, {p.y:.0f}) {p.w:.0f}×{p.d:.0f}m, "
                f"{p.floors}층, 회전 {p.rotation}°"
            )
        if c.parking_blocks:
            lines.append("- **주차 구역**:")
            for pb in c.parking_blocks:
                lines.append(
                    f"  - ({pb.x:.0f}, {pb.y:.0f}) {pb.w:.0f}×{pb.d:.0f}m, {pb.spaces}면"
                )
        lines.append("")

    best = candidates[0]
    lines += [
        "## 권고",
        "",
        f"제약 충족 및 종합 점수 기준 최우선 후보는 **{best.title_ko}**"
        f"(점수 {best.metrics.score:.0f}/100)입니다.",
        "",
    ]
    text = "\n".join(lines)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    return text


def results_to_json(candidates: list[LayoutCandidate],
                    project: ProjectInput, out_path: str) -> None:
    payload: dict[str, Any] = {
        "project": project.to_dict(),
        "candidates": [c.to_dict() for c in candidates],
        "recommended_id": candidates[0].id if candidates else None,
    }
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
