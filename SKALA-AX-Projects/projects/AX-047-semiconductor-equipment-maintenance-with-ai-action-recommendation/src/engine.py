from __future__ import annotations
import json
from pathlib import Path


def assess(eq: dict) -> dict:
    vib = float(eq.get("vibration_mm_s", 0))
    temp = float(eq.get("bearing_temp_c", 0))
    alarms = int(eq.get("alarm_count_30d", 0))
    hours = float(eq.get("hours_since_service", 0))
    service_interval = float(eq.get("service_interval_h", 1000))

    penalty = 0.0
    flags = []
    if vib > 4.5:
        penalty += 35; flags.append("진동 과다")
    elif vib > 3.0:
        penalty += 15; flags.append("진동 상승")
    if temp > 80:
        penalty += 30; flags.append("베어링 온도 과다")
    elif temp > 70:
        penalty += 12; flags.append("베어링 온도 상승")
    if alarms >= 5:
        penalty += 25; flags.append("알람 다발")
    elif alarms >= 2:
        penalty += 10; flags.append("알람 증가")
    util = hours / service_interval if service_interval else 0
    if util >= 1.0:
        penalty += 25; flags.append("정기보전 초과")
    elif util >= 0.85:
        penalty += 10; flags.append("정기보전 근접")

    health = max(0.0, 100.0 - penalty)
    if health >= 80:
        risk, action = "낮음", "정상 가동, 정기 점검 유지"
    elif health >= 60:
        risk, action = "보통", "인라인 모니터링 강화, 다음 가동정지 시 점검"
    elif health >= 40:
        risk, action = "높음", "예방보전(PM) 조기 실시, 진동·베어링 정밀진단"
    else:
        risk, action = "긴급", "즉시 가동중단 및 부품 교체 점검"
    return {
        "equipment": eq.get("id"), "type": eq.get("type", ""),
        "vibration_mm_s": vib, "bearing_temp_c": temp, "alarms": alarms,
        "utilization_pct": round(util * 100, 1), "health_score": round(health, 1),
        "risk_level": risk, "flags": flags, "action": action,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    items = [assess(e) for e in data.get("equipment", [])]
    urgent = [x for x in items if x["risk_level"] in ("긴급", "높음")]
    result = {
        "fab": data.get("fab", ""), "equipment_count": len(items),
        "high_risk_count": len(urgent), "items": items,
        "summary_ko": f"{data.get('fab','')} 설비보전: {len(items)}대 중 고위험(높음/긴급) {len(urgent)}대. " +
                      ("; ".join(f"{x['equipment']}={x['risk_level']}({x['health_score']}점)" for x in urgent) or "전체 정상"),
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{x['equipment']}</td><td>{x['type']}</td><td>{x['vibration_mm_s']}</td><td>{x['bearing_temp_c']}°C</td><td>{x['alarms']}</td><td>{x['utilization_pct']}%</td><td>{x['health_score']}</td><td>{x['risk_level']}</td><td>{x['action']}</td></tr>"
        for x in items
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-047 설비보전</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-047 · 반도체 설비보전 조치권고</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>설비</th><th>유형</th><th>진동</th><th>베어링온도</th><th>알람</th><th>점검주기사용률</th><th>건전성</th><th>위험</th><th>조치</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-047 설비보전 조치권고 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 설비 | 건전성 | 위험 | 징후 | 조치 |", "|---|---:|---|---|---|"]
    for x in items:
        md.append(f"| {x['equipment']} | {x['health_score']} | {x['risk_level']} | {', '.join(x['flags']) or '-'} | {x['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
