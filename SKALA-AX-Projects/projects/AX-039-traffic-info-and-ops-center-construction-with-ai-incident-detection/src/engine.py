from __future__ import annotations
import json
from pathlib import Path


def detect(s: dict) -> dict:
    speed = float(s.get("avg_speed_kmh", 60))
    free = float(s.get("free_flow_kmh", 80))
    occ = float(s.get("occupancy_pct", 10))
    stopped = int(s.get("stopped_vehicles", 0))
    volume = int(s.get("volume_vph", 800))
    ratio = speed / free if free else 1.0

    score = 0.0
    reasons = []
    if ratio <= 0.3:
        score += 40; reasons.append(f"속도 급감({speed}km/h, 자유류 대비 {ratio*100:.0f}%)")
    elif ratio <= 0.5:
        score += 25; reasons.append(f"속도 저하({speed}km/h)")
    if stopped >= 3:
        score += 35; reasons.append(f"정지차량 다수({stopped}대)")
    elif stopped >= 1:
        score += 15; reasons.append(f"정지차량({stopped}대)")
    if occ >= 40:
        score += 20; reasons.append(f"점유율 높음({occ}%)")
    if volume >= 1800 and ratio <= 0.5:
        score += 10; reasons.append("과포화 교통류")

    score = min(100.0, score)
    if score >= 60:
        event, level = "사고 의심", "긴급"
        action = "현장 확인·구조/경찰 출동 요청, 차선 통제 및 우회 안내"
    elif score >= 30:
        event, level = "정체/장애", "주의"
        action = "정체 알림·우회 경로 안내 및 신호 운영 조정"
    else:
        event, level = "원활", "정상"
        action = "상시 관제 유지"

    return {
        "segment_id": s.get("id"), "road": s.get("road"),
        "avg_speed_kmh": speed, "speed_ratio": round(ratio, 3),
        "occupancy_pct": occ, "stopped_vehicles": stopped, "volume_vph": volume,
        "score": round(score, 1), "event": event, "level": level,
        "reasons": reasons, "action": action,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    segs = [detect(s) for s in data.get("segments", [])]
    segs.sort(key=lambda x: -x["score"])
    for i, x in enumerate(segs, 1):
        x["rank"] = i
    urgent = sum(1 for x in segs if x["level"] == "긴급")
    warn = sum(1 for x in segs if x["level"] == "주의")
    result = {
        "center": data.get("center", ""), "timestamp": data.get("timestamp", ""),
        "segment_count": len(segs), "urgent_count": urgent, "warning_count": warn,
        "segments": segs,
        "summary_ko": f"{data.get('center','')} 교통관제: {len(segs)}개 구간 중 긴급 {urgent}건, 주의 {warn}건. 최우선: {segs[0]['road']}({segs[0]['event']}, {segs[0]['score']}점, {segs[0]['action']}).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{x['rank']}</td><td>{x['segment_id']}</td><td>{x['road']}</td><td>{x['avg_speed_kmh']}</td><td>{x['occupancy_pct']}%</td><td>{x['stopped_vehicles']}</td><td>{x['score']}</td><td>{x['event']}/{x['level']}</td><td>{x['action']}</td></tr>"
        for x in segs
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-039 교통관제 사고탐지</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-039 · 교통정보·관제센터 사고탐지</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>순위</th><th>ID</th><th>구간</th><th>속도</th><th>점유율</th><th>정지</th><th>점수</th><th>이벤트/등급</th><th>대응</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-039 교통관제 사고탐지 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 순위 | 구간 | 속도 | 정지 | 점수 | 이벤트 | 대응 |", "|---:|---|---:|---:|---:|---|---|"]
    for x in segs:
        md.append(f"| {x['rank']} | {x['road']} | {x['avg_speed_kmh']} | {x['stopped_vehicles']} | {x['score']} | {x['event']}({x['level']}) | {x['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
