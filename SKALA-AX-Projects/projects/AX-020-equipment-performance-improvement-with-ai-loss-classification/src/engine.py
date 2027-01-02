from __future__ import annotations
import json
from pathlib import Path

SIX_BIG = {
    "고장정지": "가동손실",
    "셋업/조정": "가동손실",
    "소정지/공전": "성능손실",
    "속도저하": "성능손실",
    "초기불량": "품질손실",
    "공정불량": "품질손실",
}

ACTIONS = {
    "고장정지": "예방보전/부품 교체 주기 최적화, 고장 이력 기반 점검",
    "셋업/조정": "SMED/작업표준화, 셋업 체크리스트 적용",
    "소정지/공전": "센서/가이드 정렬 점검, 막힘 원인 제거",
    "속도저하": "기준 속도 재설정, 마모 부품 점검/파라미터 튜닝",
    "초기불량": "초품검사 강화, 조건 표준화",
    "공정불량": "원인공정 품질관리, 검사/피드백 루프 강화",
}


def run(input_path: str, out_dir: str) -> dict:
    d = json.loads(Path(input_path).read_text(encoding="utf-8"))
    planned = float(d["planned_min"])  # shift planned time
    planned_stop = float(d.get("planned_stop_min", 0))
    run_time = planned - planned_stop
    losses = d.get("losses", [])
    down_loss = sum(float(x["minutes"]) for x in losses if SIX_BIG.get(x["type"]) == "가동손실")
    perf_loss_min = sum(float(x["minutes"]) for x in losses if SIX_BIG.get(x["type"]) == "성능손실")
    operating_time = max(0.0, run_time - down_loss)
    net_operating_time = max(0.0, operating_time - perf_loss_min)
    ideal_ct = float(d.get("ideal_cycle_sec", 60))  # sec per unit
    total_count = int(d.get("total_count", 0))
    good_count = int(d.get("good_count", 0))
    defect_count = max(0, total_count - good_count)

    # performance from speed loss minutes equivalent + count-based
    perf_by_count = ((ideal_ct * total_count) / 60) / operating_time if operating_time > 0 else 0
    performance = min(1.0, perf_by_count)
    availability = operating_time / run_time if run_time > 0 else 0
    quality = good_count / total_count if total_count > 0 else 0
    oee = availability * performance * quality

    # classify totals
    by_type = {}
    for x in losses:
        t = x["type"]
        by_type[t] = by_type.get(t, 0.0) + float(x["minutes"])
    # add quality loss as minutes equivalent
    quality_loss_min = round((defect_count * ideal_ct) / 60, 2)
    if defect_count > 0:
        # assign to process defect if not specified
        by_type.setdefault("공정불량", 0.0)
    loss_rows = []
    for t, mins in sorted(by_type.items(), key=lambda kv: -kv[1]):
        cat = SIX_BIG.get(t, "품질손실")
        loss_rows.append({"type": t, "category": cat, "minutes": round(mins, 2), "action": ACTIONS.get(t, "원인 분석 필요")})
    # include quality loss row explicitly
    if defect_count > 0:
        loss_rows.append({"type": "불량품 손실(환산)", "category": "품질손실", "minutes": quality_loss_min, "action": "불량 원인분석/검사 강화"})

    loss_rows.sort(key=lambda x: -x["minutes"])
    top = loss_rows[0] if loss_rows else None

    result = {
        "equipment": d.get("equipment", ""),
        "period": d.get("period", ""),
        "planned_min": planned,
        "run_time_min": run_time,
        "operating_time_min": operating_time,
        "net_operating_time_min": round(net_operating_time, 2),
        "total_count": total_count,
        "good_count": good_count,
        "defect_count": defect_count,
        "availability_pct": round(availability * 100, 2),
        "performance_pct": round(performance * 100, 2),
        "quality_pct": round(quality * 100, 2),
        "oee_pct": round(oee * 100, 2),
        "losses": loss_rows,
        "top_loss": top,
        "summary_ko": f"OEE {round(oee*100,2)}% (A {round(availability*100,1)}% / P {round(performance*100,1)}% / Q {round(quality*100,1)}%). 최대 손실: {top['type'] if top else '없음'}.",
    }

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{r['category']}</td><td>{r['type']}</td><td>{r['minutes']}</td><td>{r['action']}</td></tr>" for r in loss_rows
    ) or "<tr><td colspan=4>손실 없음</td></tr>"
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-020 OEE 손실분류</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}} .kpi span{{display:inline-block;margin-right:16px;padding:8px 12px;background:#f0f4f8;border-radius:8px}}</style></head>
<body><h1>AX-020 · 설비 성능개선 / 손실 분류</h1>
<p>{result['equipment']} / {result['period']}</p><p>{result['summary_ko']}</p>
<div class='kpi'><span>OEE <b>{result['oee_pct']}%</b></span><span>가동률 {result['availability_pct']}%</span><span>성능률 {result['performance_pct']}%</span><span>양품률 {result['quality_pct']}%</span></div>
<h2>손실 분류(6대 손실)</h2>
<table><thead><tr><th>분류</th><th>손실유형</th><th>시간(분)</th><th>개선 액션</th></tr></thead><tbody>{rows}</tbody></table>
</body></html>""", encoding="utf-8")
    md = ["# AX-020 OEE/손실 분류 리포트", "", f"- 설비: {result['equipment']}", f"- 요약: {result['summary_ko']}", "", "## KPI", f"- OEE: {result['oee_pct']}% (A {result['availability_pct']} / P {result['performance_pct']} / Q {result['quality_pct']})", "", "## 손실", "| 분류 | 유형 | 시간(분) | 개선 액션 |", "|---|---|---:|---|"]
    for r in loss_rows:
        md.append(f"| {r['category']} | {r['type']} | {r['minutes']} | {r['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
