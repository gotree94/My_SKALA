from __future__ import annotations
import json
from pathlib import Path


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    start = float(data.get("start_hour", 0))
    lots = data.get("lots", [])
    strategy = data.get("strategy", "EDD")

    def key(l):
        if strategy == "PRIORITY":
            return (-int(l.get("priority", 5)), float(l.get("due_hour", 1e9)))
        if strategy == "SPT":
            return (float(l["proc_hours"]), float(l.get("due_hour", 1e9)))
        return (float(l.get("due_hour", 1e9)), -int(l.get("priority", 5)))

    ordered = sorted(lots, key=key)
    t = start
    rows = []
    for rank, l in enumerate(ordered, 1):
        proc = float(l["proc_hours"])
        due = float(l.get("due_hour", 1e9))
        wait = max(0.0, t - start)
        finish = t + proc
        late = max(0.0, finish - due)
        rows.append({
            "rank": rank, "lot": l.get("id"), "recipe": l.get("recipe", ""),
            "priority": int(l.get("priority", 5)), "proc_hours": proc,
            "due_hour": due if due < 1e8 else None,
            "start": round(t, 2), "finish": round(finish, 2),
            "wait_hours": round(wait, 2), "late_hours": round(late, 2),
        })
        t = finish
    total_late = sum(r["late_hours"] for r in rows)
    on_time = sum(1 for r in rows if r["late_hours"] == 0)
    makespan = round(t - start, 2)
    result = {
        "tool": data.get("tool", ""), "strategy": strategy, "lot_count": len(rows),
        "makespan_hours": makespan, "on_time_count": on_time,
        "total_late_hours": round(total_late, 2), "schedule": rows,
        "summary_ko": f"{data.get('tool','')} CTC 스케줄({strategy}): {len(rows)}로트, 총 처리 {makespan}h, 납기준수 {on_time}/{len(rows)}, 총 지연 {total_late:.1f}h.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{r['rank']}</td><td>{r['lot']}</td><td>{r['recipe']}</td><td>{r['priority']}</td><td>{r['proc_hours']}h</td><td>{r['start']}~{r['finish']}</td><td>{r['wait_hours']}h</td><td>{r['late_hours']}h</td></tr>"
        for r in rows
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-052 CTC 스케줄</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-052 · 장비 CTC 스케줄링</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>순번</th><th>로트</th><th>레시피</th><th>우선순위</th><th>공정시간</th><th>시작~완료</th><th>대기</th><th>지연</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-052 CTC 스케줄 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 순번 | 로트 | 레시피 | 우선순위 | 공정시간 | 시작~완료 | 대기 | 지연 |", "|---:|---|---|---:|---:|---|---:|---:|"]
    for r in rows:
        md.append(f"| {r['rank']} | {r['lot']} | {r['recipe']} | {r['priority']} | {r['proc_hours']}h | {r['start']}~{r['finish']} | {r['wait_hours']}h | {r['late_hours']}h |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
