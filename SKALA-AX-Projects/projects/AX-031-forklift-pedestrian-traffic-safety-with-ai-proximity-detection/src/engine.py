from __future__ import annotations
import json, math
from pathlib import Path


def dist(a, b):
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


def evaluate(fl, ped, blind_spot=True) -> dict:
    d = dist(fl, ped)
    # forklift velocity vector toward pedestrian (relative closing speed)
    fv = fl.get("speed_mps", 0.0)
    heading = math.radians(fl.get("heading_deg", 0.0))
    vx, vy = fv * math.cos(heading), fv * math.sin(heading)
    # pedestrian velocity
    pv = ped.get("speed_mps", 0.0)
    phead = math.radians(ped.get("heading_deg", 0.0))
    pvx, pvy = pv * math.cos(phead), pv * math.sin(phead)
    # relative position from forklift to pedestrian
    rx, ry = ped["x"] - fl["x"], ped["y"] - fl["y"]
    rlen = math.hypot(rx, ry) or 1e-6
    closing = ((vx - pvx) * rx + (vy - pvy) * ry) / rlen
    closing = max(0.0, closing)
    ttc = d / closing if closing > 0.05 else float("inf")

    # angle between heading and pedestrian direction
    ang = math.degrees(math.acos(max(-1, min(1, (vx * rx + vy * ry) / ((fv or 1e-6) * rlen))))) if fv > 0.05 else 180.0
    in_front = ang <= 60.0

    score = 0.0
    reasons = []
    if d <= 1.5:
        score += 40; reasons.append(f"근접거리 위험({d:.1f}m)")
    elif d <= 3.0:
        score += 25; reasons.append(f"근접거리 주의({d:.1f}m)")
    elif d <= 5.0:
        score += 10; reasons.append(f"접근 감지({d:.1f}m)")

    if ttc <= 2.0:
        score += 40; reasons.append(f"충돌예상시간(TTC) {ttc:.1f}초")
    elif ttc <= 4.0:
        score += 22; reasons.append(f"TTC 주의 {ttc:.1f}초")

    if blind_spot and in_front and fv > 1.0:
        score += 12; reasons.append("지게차 전방 주행/사각지대 가능")
    if ped.get("in_blind_zone"):
        score += 15; reasons.append("운전자 사각지대 진입")

    score = min(100.0, score)
    if score >= 60:
        level, action = "긴급", "즉시 정지 및 경보(부저/등)/보행자 회피 유도"
    elif score >= 35:
        level, action = "경고", "감속 및 경고방송, 유도자 배치"
    elif score >= 15:
        level, action = "주의", "모니터링 강화 및 동선 분리 확인"
    else:
        level, action = "정상", "정상 운행"

    return {
        "forklift": fl.get("id"), "pedestrian": ped.get("id"),
        "distance_m": round(d, 2),
        "closing_speed_mps": round(closing, 2),
        "ttc_s": None if math.isinf(ttc) else round(ttc, 2),
        "in_front": in_front,
        "risk_score": round(score, 1),
        "risk_level": level,
        "action": action,
        "reasons": reasons,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    fls = data.get("forklifts", [])
    peds = data.get("pedestrians", [])
    events = []
    for fl in fls:
        for ped in peds:
            e = evaluate(fl, ped, blind_spot=data.get("blind_spot_check", True))
            e["zone"] = data.get("zone", "")
            events.append(e)
    events.sort(key=lambda e: (-e["risk_score"], e["distance_m"]))
    for i, e in enumerate(events, 1):
        e["rank"] = i
    urgent = sum(1 for e in events if e["risk_level"] == "긴급")
    warn = sum(1 for e in events if e["risk_level"] == "경고")
    result = {
        "warehouse": data.get("warehouse", ""),
        "timestamp": data.get("timestamp", ""),
        "forklift_count": len(fls), "pedestrian_count": len(peds),
        "event_count": len(events), "urgent_count": urgent, "warning_count": warn,
        "events": events,
        "summary_ko": f"{data.get('warehouse','')} 근접관리: {len(fls)}대/보행자 {len(peds)}명 조합 {len(events)}건 중 긴급 {urgent}건, 경고 {warn}건. 최우선: {events[0]['forklift']}-{events[0]['pedestrian']}({events[0]['risk_level']}, 거리 {events[0]['distance_m']}m, TTC {events[0]['ttc_s']}s).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{e['rank']}</td><td>{e['forklift']}</td><td>{e['pedestrian']}</td><td>{e['distance_m']}</td><td>{e['closing_speed_mps']}</td><td>{e['ttc_s']}</td><td>{e['risk_score']}</td><td>{e['risk_level']}</td><td>{e['action']}</td></tr>"
        for e in events
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-031 지게차·보행자 근접안전</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-031 · 지게차·보행자 근접 안전관리</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>순위</th><th>지게차</th><th>보행자</th><th>거리(m)</th><th>접근속도</th><th>TTC(s)</th><th>점수</th><th>등급</th><th>조치</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-031 지게차·보행자 근접 안전관리 리포트", "", f"- 창고: {result['warehouse']}", f"- 요약: {result['summary_ko']}", "", "| 순위 | 지게차 | 보행자 | 거리(m) | TTC(s) | 점수 | 등급 | 조치 |", "|---:|---|---|---:|---:|---:|---|---|"]
    for e in events:
        md.append(f"| {e['rank']} | {e['forklift']} | {e['pedestrian']} | {e['distance_m']} | {e['ttc_s']} | {e['risk_score']} | {e['risk_level']} | {e['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
