from __future__ import annotations
import json
from collections import defaultdict
from pathlib import Path


def delay_risk(t: dict) -> float:
    over = max(t.get("actual_d", 0) - t.get("baseline_d", 0), 0)
    return round(min(0.15 * over + 0.12 * t.get("risks", 0), 0.99), 3)


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    tasks = data.get("tasks", [])
    by_id = {t["id"]: t for t in tasks}
    succ = defaultdict(list)
    for t in tasks:
        for p in t.get("predecessors", []):
            succ[p].append(t["id"])
    results = []
    for t in tasks:
        risk = delay_risk(t)
        propagated = [s for s in succ.get(t["id"], [])]
        level = "높음" if risk >= 0.5 else ("중간" if risk >= 0.25 else "낮음")
        action = {
            "높음": "즉시 자원 보강/범위 조정 및 후속 태스크 일정 재산정",
            "중간": "버퍼 점검 및 선행 완료 조건 재확인",
            "낮음": "현행 일정 유지",
        }[level]
        results.append({
            "id": t["id"], "name": t["name"], "baseline_d": t["baseline_d"],
            "actual_d": t.get("actual_d", 0), "delay_d": max(t.get("actual_d", 0) - t["baseline_d"], 0),
            "risk_score": risk, "level": level, "depends_on": t.get("predecessors", []),
            "impacts": propagated, "action": action,
        })
    results.sort(key=lambda x: -x["risk_score"])
    high = [r for r in results if r["level"] == "높음"]
    total_delay = sum(r["delay_d"] for r in results)
    result = {
        "project": data.get("project", ""),
        "task_count": len(results),
        "total_delay_d": total_delay,
        "high_risk_count": len(high),
        "tasks": results,
        "summary_ko": (
            f"{data.get('project','')} 일정 통제/지연예측: {len(results)}개 태스크, 누적 지연 {total_delay}일, "
            f"고위험 {len(high)}건" + (f"(최고 {results[0]['name']}, {results[0]['risk_score']})" if results else "") + "."
        ),
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = ["# AX-124 AI 지연예측 기반 IT프로젝트 일정 통제 리포트", "",
          f"- 프로젝트: {result['project']}", f"- 요약: {result['summary_ko']}", "",
          "| 태스크 | 계획(d) | 실적(d) | 지연(d) | 위험점수 | 수준 | 영향(후속) | 조치 |",
          "|---|---:|---:|---:|---:|---|---|---|"]
    for r in results:
        md.append(f"| {r['name']} | {r['baseline_d']} | {r['actual_d']} | {r['delay_d']} | {r['risk_score']} | {r['level']} | {', '.join(r['impacts']) or '-'} | {r['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    rows = "".join(f"<tr><td>{r['name']}</td><td>{r['baseline_d']}</td><td>{r['actual_d']}</td><td>{r['delay_d']}</td><td>{r['risk_score']}</td><td class='{r['level']}'>{r['level']}</td><td>{', '.join(r['impacts']) or '-'}</td><td>{r['action']}</td></tr>" for r in results)
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-124 지연예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px;font-size:13px}}th{{background:#f0f4f8}}.높음{{color:#c62828;font-weight:700}}.중간{{color:#ef6c00;font-weight:700}}.낮음{{color:#2e7d32;font-weight:700}}</style></head>
<body><h1>AX-124 AI 지연예측 기반 일정 통제</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>태스크</th><th>계획</th><th>실적</th><th>지연</th><th>위험</th><th>수준</th><th>후속영향</th><th>조치</th></tr></thead><tbody>{rows}</tbody></table></body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
