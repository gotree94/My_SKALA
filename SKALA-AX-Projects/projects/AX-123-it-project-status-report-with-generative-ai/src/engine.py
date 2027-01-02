from __future__ import annotations
import json
from pathlib import Path


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    plan = float(data.get("plan_progress_pct", 0))
    actual = float(data.get("actual_progress_pct", 0))
    gap = round(actual - plan, 1)
    bp = float(data.get("budget_plan_m", 0))
    bs = float(data.get("budget_spent_m", 0))
    spend_rate = round(bs / bp * 100, 1) if bp else 0.0
    milestones = data.get("milestones", [])
    done = sum(1 for m in milestones if m.get("done"))
    issues = data.get("issues", [])
    high = [i for i in issues if i.get("level") == "HIGH"]

    if gap <= -5:
        status, summary = "지연", f"진도 {actual}%로 계획 {plan}% 대비 {abs(gap)}%p 지연"
    elif gap < 0:
        status, summary = "주의", f"진도 {actual}%, 계획 대비 {abs(gap)}%p 소폭 지연"
    else:
        status, summary = "정상", f"진도 {actual}%, 계획 {plan}% 이상 진행"

    # 생성형 AI 상황보고서 본문(템플릿 기반 자동 작성)
    lines = [
        f"[IT프로젝트 주간 상황보고서] {data.get('project','')} ({data.get('period','')})",
        f"- 수신: {data.get('audience','경영진')} / 종합 의견: {status}",
        f"1. 진도: {summary}. 예산 집행 {bs}M / {bp}M ({spend_rate}%).",
        f"2. 마일스톤: {done}/{len(milestones)} 완료 (" + ", ".join(m['name'] + ('[완료]' if m['done'] else '[진행]') for m in milestones) + ").",
        f"3. 주요 이슈: HIGH {len(high)}건 / 전체 {len(issues)}건" + (" — " + "; ".join(i['text'] for i in high) if high else "") + ".",
        "4. 다음 조치: " + ", ".join(data.get("next_actions", [])) + ".",
    ]
    report_text = "\n".join(lines)

    result = {
        "project": data.get("project", ""),
        "period": data.get("period", ""),
        "audience": data.get("audience", ""),
        "progress_gap_p": gap,
        "budget_spend_rate_pct": spend_rate,
        "milestone_done": done,
        "milestone_total": len(milestones),
        "high_issue_count": len(high),
        "status": status,
        "report_text": report_text,
        "summary_ko": f"{data.get('project','')}({data.get('period','')}) 상황보고서 생성: {summary}, HIGH 이슈 {len(high)}건.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "status_report.md").write_text("# " + lines[0] + "\n\n" + "\n".join(lines[1:]) + "\n", encoding="utf-8")

    md = ["# AX-123 생성형 AI IT프로젝트 상황보고서", "", "```text", report_text, "```", ""]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-123 상황보고서</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}pre{{background:#f4f7fa;padding:14px;border:1px solid #d9e2ec;white-space:pre-wrap}}</style></head>
<body><h1>AX-123 생성형 AI IT프로젝트 상황보고서</h1><p>{result['summary_ko']}</p><pre>{report_text}</pre></body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
