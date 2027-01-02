from __future__ import annotations
import json
from pathlib import Path


def analyze_phase(p: dict) -> dict:
    planned = float(p.get("planned_w", 0))
    actual = float(p.get("actual_w", 0))
    issues = p.get("issues", [])
    delay = round(actual - planned, 2)
    status = "미착수" if actual == 0 else ("지연" if delay > 0 else ("조기" if delay < 0 else "정상"))
    progress = round(min(actual / planned, 1.0) * 100, 1) if planned > 0 else 0.0
    # 생성형 AI 산출물/체크리스트 제안
    deliverables = list(p.get("deliverables", []))
    actions = []
    if status == "지연":
        actions.append("범위 변경 이력 재정리 및 잔여 일정 재배분")
    if issues:
        actions.append("이슈별 결정사항/영향도 문서화(결정로그)")
    actions.append(f"{p['name']} 산출물 템플릿/체크리스트 자동 생성: {', '.join(deliverables)}")
    return {
        "id": p.get("id"), "name": p.get("name"), "planned_w": planned, "actual_w": actual,
        "delay_w": delay, "progress_pct": progress, "status": status,
        "issues": issues, "deliverables": deliverables, "actions": actions,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    phases = [analyze_phase(p) for p in data.get("phases", [])]
    total_planned = sum(p["planned_w"] for p in phases)
    total_actual = sum(p["actual_w"] for p in phases)
    overall_progress = round(sum(p["progress_pct"] * p["planned_w"] for p in phases) / total_planned, 1) if total_planned else 0.0
    delayed = [p["name"] for p in phases if p["status"] == "지연"]
    issues = [(p["name"], i) for p in phases for i in p["issues"]]
    all_actions = [a for p in phases for a in p["actions"]]

    result = {
        "system": data.get("system", ""),
        "milestone_date": data.get("milestone_date", ""),
        "total_planned_w": total_planned,
        "total_actual_w": total_actual,
        "overall_progress_pct": overall_progress,
        "delayed_phases": delayed,
        "issue_count": len(issues),
        "phases": phases,
        "action_plan": all_actions,
        "summary_ko": (
            f"{data.get('system','')} 구축관리: 전체 진도 {overall_progress}%, "
            f"지연 단계 {len(delayed)}건({', '.join(delayed) or '없음'}), 이슈 {len(issues)}건."
        ),
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = ["# AX-125 생성형 AI 정보시스템 구축관리 리포트", "",
          f"- 시스템: {result['system']} / 마일스톤: {result['milestone_date']}",
          f"- 요약: {result['summary_ko']}", "",
          "| 단계 | 계획(w) | 실적(w) | 지연(w) | 진도(%) | 상태 | 이슈 |", "|---|---:|---:|---:|---:|---|---|"]
    for p in phases:
        md.append(f"| {p['name']} | {p['planned_w']} | {p['actual_w']} | {p['delay_w']} | {p['progress_pct']} | {p['status']} | {'; '.join(p['issues']) or '-'} |")
    md += ["", "## 생성형 AI 권고/산출물 계획", ""] + [f"- {a}" for a in all_actions] + [""]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")

    rows = "".join(f"<tr><td>{p['name']}</td><td>{p['planned_w']}</td><td>{p['actual_w']}</td><td>{p['delay_w']}</td><td>{p['progress_pct']}</td><td>{p['status']}</td><td>{'; '.join(p['issues']) or '-'}</td></tr>" for p in phases)
    acts = "".join(f"<li>{a}</li>" for a in all_actions)
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-125 구축관리</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-125 생성형 AI 정보시스템 구축관리</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>단계</th><th>계획</th><th>실적</th><th>지연</th><th>진도%</th><th>상태</th><th>이슈</th></tr></thead><tbody>{rows}</tbody></table>
<h2>권고/산출물 계획</h2><ul>{acts}</ul></body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
