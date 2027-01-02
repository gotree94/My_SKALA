from __future__ import annotations
import json
from pathlib import Path


def moving_avg(vals, k=3):
    out = []
    for i in range(len(vals)):
        s = max(0, i - k + 1)
        out.append(sum(vals[s:i+1]) / (i - s + 1))
    return out


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    capacity = float(data.get("parking_capacity", 100))
    slots = data.get("timeslots", [])
    occupancy = [float(s["occupancy"]) for s in slots]
    power = [float(s.get("power_kw", 0)) for s in slots]
    pred_occ = moving_avg(occupancy, 3)
    pred_pow = moving_avg(power, 3)

    rows = []
    for i, s in enumerate(slots):
        occ = occupancy[i]
        pocc = pred_occ[i]
        ratio = pocc / capacity if capacity else 0
        congestion = "혼잡" if ratio >= 0.85 else ("주의" if ratio >= 0.65 else "원활")
        # staffing based on predicted occupancy + power load
        staff = 2 if congestion == "혼잡" else (1 if congestion == "주의" else 1)
        guides = 2 if congestion == "혼잡" else (1 if congestion == "주의" else 0)
        actions = []
        if congestion == "혼잡":
            actions += ["진입 유도요원 배치", "만차 안내/대기차량 분산", "주차유도등·전광판 갱신"]
        elif congestion == "주의":
            actions += ["주차 유도 및 빈자리 안내"]
        if pred_pow[i] >= 0.85 * max(pred_pow):
            actions.append("설비 부하 피크 대응(냉방/충전 출력 조정)")
        if not actions:
            actions.append("상시 중앙감시 유지")
        rows.append({
            "time": s["time"],
            "occupancy": occ, "predicted_occupancy": round(pocc, 1),
            "occupancy_ratio": round(ratio, 3),
            "power_kw": power[i], "predicted_power_kw": round(pred_pow[i], 1),
            "congestion": congestion, "monitors": staff, "guides": guides,
            "actions": actions,
        })

    peak = max(rows, key=lambda r: r["predicted_occupancy"])
    peak_pow = max(rows, key=lambda r: r["predicted_power_kw"])
    result = {
        "facility": data.get("facility", ""),
        "parking_capacity": capacity,
        "timeslot_count": len(rows),
        "peak_time": peak["time"],
        "peak_occupancy": peak["predicted_occupancy"],
        "peak_power_kw": peak_pow["predicted_power_kw"],
        "slots": rows,
        "summary_ko": f"{data.get('facility','')} 중앙감시·주차관제: 예측 피크 {peak['time']}({peak['predicted_occupancy']}/{capacity}, {peak['congestion']}), 전력 피크 {peak_pow['predicted_power_kw']}kW. 피크시 감시 {peak['monitors']}명/유도 {peak['guides']}명 배치 권고.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(f"<tr><td>{r['time']}</td><td>{r['occupancy']:.0f}</td><td>{r['predicted_occupancy']}</td><td>{r['occupancy_ratio']*100:.0f}%</td><td>{r['predicted_power_kw']}</td><td>{r['congestion']}</td><td>{r['monitors']}/{r['guides']}</td><td>{'; '.join(r['actions'])}</td></tr>" for r in rows)
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-036 중앙감시·주차관제</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-036 · AI 부하예측 기반 중앙감시·주차관제</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>시간</th><th>실측</th><th>예측점유</th><th>점유율</th><th>예측전력(kW)</th><th>혼잡</th><th>감시/유도</th><th>권고</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-036 중앙감시·주차관제 설계 리포트", "", f"- 시설: {result['facility']}", f"- 요약: {result['summary_ko']}", "", "| 시간 | 예측점유 | 점유율 | 예측전력(kW) | 혼잡 | 감시/유도 |", "|---|---:|---:|---:|---|---|"]
    for r in rows:
        md.append(f"| {r['time']} | {r['predicted_occupancy']} | {r['occupancy_ratio']*100:.0f}% | {r['predicted_power_kw']} | {r['congestion']} | {r['monitors']}/{r['guides']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
