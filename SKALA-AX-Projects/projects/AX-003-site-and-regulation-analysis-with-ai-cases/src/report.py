"""AX-003 결과 리포트 생성."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from .model import AnalysisResult, ProjectInput


def _esc(v: Any) -> str:
    return html.escape(str(v), quote=True)


def render_html(project: ProjectInput, result: AnalysisResult, out_path: str) -> str:
    rows = "".join(
        f"<tr><td>{_esc(c.name)}</td><td>{_esc(c.value)}</td><td>{_esc(c.limit)}</td>"
        f"<td class='{'ok' if c.status=='적합' else 'bad'}'>{_esc(c.status)}</td><td>{_esc(c.message)}</td></tr>"
        for c in result.checks
    )
    cases = "".join(
        f"<tr><td>{_esc(m['name'])}</td><td>{_esc(m['zone'])}</td><td>{m['similarity']}</td>"
        f"<td>{_esc(m['outcome'])}</td><td>{_esc(m['lesson'])}</td></tr>"
        for m in result.case_matches
    ) or "<tr><td colspan='5'>사례 없음</td></tr>"
    opp = "".join(f"<li>{_esc(x)}</li>" for x in result.opportunities) or "<li>없음</li>"
    risk = "".join(f"<li>{_esc(x)}</li>" for x in result.risks)
    doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>AX-003 대지·법규 분석</title>
<style>
body{{font-family:'Malgun Gothic','Apple SD Gothic Neo',sans-serif;margin:24px;background:#f5f7fa;color:#1f2933}}
.card{{background:#fff;border-radius:10px;padding:20px;margin:16px 0;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{border:1px solid #d9e2ec;padding:7px 10px;text-align:left}}th{{background:#f0f4f8}}
.ok{{color:#137333;font-weight:600}} .bad{{color:#b3261e;font-weight:600}}
</style></head><body>
<h1>AX-003 · AI 사례 비교 기반 대지·법규 분석</h1>
<div class="card"><h2>대지 개요</h2>
<p><b>{_esc(project.site.name)}</b> ({_esc(project.site.address)}) · 용도지역: {_esc(project.site.zone)} ·
대지면적 {project.site.area_sqm:.0f}㎡ ({project.site.width:.0f}m×{project.site.depth:.0f}m) ·
접면도로 {project.site.road_width:.1f}m · 경사 {project.site.slope_pct:.1f}%</p>
<p>{_esc(result.summary_ko)}</p><p><b>적합도 점수:</b> {result.score:.1f}/100</p></div>
<div class="card"><h2>법규 체크</h2><table><thead><tr><th>항목</th><th>계획값</th><th>기준</th><th>판정</th><th>메시지</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="card"><h2>유사 사례 비교</h2><table><thead><tr><th>사례</th><th>용도지역</th><th>유사도</th><th>결과</th><th>시사점</th></tr></thead><tbody>{cases}</tbody></table></div>
<div class="card"><h2>기회 요소</h2><ul>{opp}</ul><h2>리스크/주의</h2><ul>{risk}</ul></div>
</body></html>"""
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(doc, encoding="utf-8")
    return doc


def render_markdown(project: ProjectInput, result: AnalysisResult, out_path: str) -> str:
    lines = [
        "# AX-003 대지·법규 분석 리포트", "",
        f"- **대지**: {project.site.name} ({project.site.address}, {project.site.zone})",
        f"- **면적**: {project.site.area_sqm:.0f}㎡ / 접면도로 {project.site.road_width:.1f}m / 경사 {project.site.slope_pct:.1f}%",
        f"- **적합도 점수**: {result.score:.1f}/100",
        f"- **요약**: {result.summary_ko}", "",
        "## 법규 체크", "",
        "| 항목 | 계획값 | 기준 | 판정 | 메시지 |", "|---|---:|---:|---|---|",
    ]
    for c in result.checks:
        lines.append(f"| {c.name} | {c.value} | {c.limit} | {c.status} | {c.message} |")
    lines += ["", "## 유사 사례 비교", "", "| 사례 | 용도지역 | 유사도 | 결과 | 시사점 |", "|---|---|---:|---|---|"]
    for m in result.case_matches:
        lines.append(f"| {m['name']} | {m['zone']} | {m['similarity']} | {m['outcome']} | {m['lesson']} |")
    lines += ["", "## 기회 요소", *[f"- {x}" for x in result.opportunities], "", "## 리스크/주의", *[f"- {x}" for x in result.risks], ""]
    text = "\n".join(lines)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(text, encoding="utf-8")
    return text


def results_to_json(project: ProjectInput, result: AnalysisResult, out_path: str) -> None:
    payload = {"input": project.to_dict(), "result": result.to_dict()}
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
