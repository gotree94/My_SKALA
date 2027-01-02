from __future__ import annotations
import json, math
from pathlib import Path


def analyze(v: dict) -> dict:
    cmd = float(v.get("command_pct", 0))
    actual = float(v.get("actual_pct", 0))
    resp = float(v.get("response_s", 0))
    torque = float(v.get("torque_nm", 0))
    tmax = float(v.get("torque_max_nm", 100))
    cycles = int(v.get("cycles", 0))
    hysteresis = float(v.get("hysteresis_pct", 0))
    leak = float(v.get("seat_leak_pct", 0))

    err = actual - cmd
    abs_err = abs(err)
    torque_ratio = torque / tmax if tmax else 0

    score = 0.0
    reasons = []
    if abs_err >= 5.0:
        score += 30; reasons.append(f"개도 오차 큼({err:+.1f}%)")
    elif abs_err >= 2.0:
        score += 15; reasons.append(f"개도 오차 주의({err:+.1f}%)")
    if resp >= 8.0:
        score += 20; reasons.append(f"응답 지연({resp}s)")
    elif resp >= 5.0:
        score += 10; reasons.append(f"응답 다소 지연({resp}s)")
    if torque_ratio >= 0.9:
        score += 25; reasons.append(f"토크 상한 근접({torque_ratio*100:.0f}%)")
    if hysteresis >= 3.0:
        score += 20; reasons.append(f"히스테리시스/백래시({hysteresis}%)")
    if leak >= 2.0:
        score += 20; reasons.append(f"시트 누설({leak}%)")
    if cycles >= 100000:
        score += 10; reasons.append(f"누적 사이클 과다({cycles})")

    score = min(100.0, score)
    if score >= 60:
        level, action = "고위험", "정비/교체 계획 수립 및 공정 전환 대기"
    elif score >= 30:
        level, action = "주의", "캘리브레이션 재조정 및 다음 점검 단축"
    else:
        level, action = "정상", "정상 운전"

    calib_offset = round(-err, 2)
    actions = [action]
    if abs_err >= 2.0:
        actions.append(f"제로/스팬 교정(보정량 {calib_offset:+.2f}%)")
    if torque_ratio >= 0.9 or hysteresis >= 3.0:
        actions.append("스템/패킹 마모·스틱션 점검 및 윤활")
    if leak >= 2.0:
        actions.append("시트/디스크 밀봉면 점검·교체")

    return {
        "id": v.get("id"), "tag": v.get("tag"), "type": v.get("type", ""),
        "command_pct": cmd, "actual_pct": actual, "error_pct": round(err, 2),
        "calib_offset_pct": calib_offset,
        "response_s": resp, "torque_ratio": round(torque_ratio, 3),
        "risk_score": round(score, 1), "risk_level": level,
        "reasons": reasons, "actions": actions,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    vals = [analyze(v) for v in data.get("valves", [])]
    vals.sort(key=lambda x: -x["risk_score"])
    for i, x in enumerate(vals, 1):
        x["rank"] = i
    high = sum(1 for x in vals if x["risk_level"] == "고위험")
    result = {
        "plant": data.get("plant", ""), "count": len(vals), "high_risk_count": high,
        "valves": vals,
        "summary_ko": f"{data.get('plant','')} 밸브 캘리브레이션: {len(vals)}대 중 고위험 {high}대. 최우선: {vals[0]['tag']}({vals[0]['risk_level']}, {vals[0]['risk_score']}점, 오차 {vals[0]['error_pct']:+}%, 보정 {vals[0]['calib_offset_pct']:+}%).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{x['rank']}</td><td>{x['tag']}</td><td>{x['command_pct']}</td><td>{x['actual_pct']}</td><td>{x['error_pct']:+.1f}</td><td>{x['calib_offset_pct']:+.1f}</td><td>{x['response_s']}</td><td>{x['risk_score']}</td><td>{x['risk_level']}</td><td>{'; '.join(x['actions'])}</td></tr>"
        for x in vals
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-037 밸브 캘리브레이션</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-037 · 밸브 액추에이터 캘리브레이션·고장예측</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>순위</th><th>Tag</th><th>명령%</th><th>실%</th><th>오차%</th><th>보정%</th><th>응답s</th><th>점수</th><th>등급</th><th>조치</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-037 밸브 캘리브레이션·고장예측 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 순위 | Tag | 명령% | 실% | 오차% | 보정% | 점수 | 등급 |", "|---:|---|---:|---:|---:|---:|---:|---|"]
    for x in vals:
        md.append(f"| {x['rank']} | {x['tag']} | {x['command_pct']} | {x['actual_pct']} | {x['error_pct']:+.1f} | {x['calib_offset_pct']:+.1f} | {x['risk_score']} | {x['risk_level']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
