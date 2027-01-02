from __future__ import annotations
import json
from pathlib import Path


def diagnose(c: dict) -> dict:
    drift = abs(float(c.get("sensor_drift_pct", 0)))
    resp = float(c.get("actuator_delay_ms", 0))
    comm_err = int(c.get("comm_errors", 0))
    noise = float(c.get("signal_noise", 0))
    scores = {
        "센서 드리프트": drift * 2.0,
        "액추에이터 응답지연": resp * 0.5,
        "통신 오류": comm_err * 8.0,
        "신호 노이즈": noise * 15.0,
    }
    kind = max(scores, key=scores.get)
    top = scores[kind]
    risk = min(100.0, round(sum(scores.values()), 1))
    if risk >= 70:
        grade, action = "긴급", "즉시 점검·센서/액추에이터 교체 검토"
    elif risk >= 40:
        grade, action = "주의", "추세 모니터링 및 교정 예약"
    else:
        grade, action = "정상", "정기 점검 유지"
    return {
        "component": c.get("id"), "scores": {k: round(v, 1) for k, v in scores.items()},
        "fault_type": kind if top > 0 else "없음", "risk_score": risk,
        "grade": grade, "action": action,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    items = [diagnose(c) for c in data.get("components", [])]
    items.sort(key=lambda x: -x["risk_score"])
    alert = [x for x in items if x["grade"] != "정상"]
    result = {
        "system": data.get("system", ""), "component_count": len(items),
        "alert_count": len(alert), "components": items,
        "summary_ko": f"{data.get('system','')} 고장진단: {len(items)}개 요소 중 이상 {len(alert)}건" +
                      (f", 최우선 {alert[0]['component']}({alert[0]['fault_type']}, {alert[0]['risk_score']}점)" if alert else "(전체 정상)") + ".",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{x['component']}</td><td>{x['fault_type']}</td><td>{x['risk_score']}</td><td>{x['grade']}</td><td>{x['action']}</td></tr>"
        for x in items
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-061 고장진단</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-061 · 자동제어시스템 고장진단</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>요소</th><th>고장유형</th><th>위험점수</th><th>등급</th><th>조치</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-061 고장진단 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 요소 | 고장유형 | 위험점수 | 등급 | 조치 |", "|---|---|---:|---|---|"]
    for x in items:
        md.append(f"| {x['component']} | {x['fault_type']} | {x['risk_score']} | {x['grade']} | {x['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
