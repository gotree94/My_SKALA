from __future__ import annotations
import json
from pathlib import Path
from statistics import pstdev


def analyze_sensor(s: dict) -> dict:
    vals_raw = s["readings"]
    vals = [v for v in vals_raw if v is not None]
    alerts = []
    status = "정상"
    lo, hi = s.get("normal_min"), s.get("normal_max")
    name = s["name"]

    # missing/open circuit
    missing = sum(1 for v in vals_raw if v is None)
    if missing > 0:
        alerts.append({"type": "단선/통신이상", "severity": "경고", "detail": f"결측 {missing}건"})
        status = "경고"

    if not vals:
        return {"name": name, "unit": s.get("unit", ""), "status": "고장", "alerts": alerts or [{"type":"데이터없음","severity":"고장","detail":"유효값 없음"}], "last": None}

    last = vals[-1]
    vmin, vmax, vavg = min(vals), max(vals), sum(vals) / len(vals)
    vstd = pstdev(vals) if len(vals) > 1 else 0.0

    # range
    if lo is not None and vmin < lo:
        alerts.append({"type": "하한이탈", "severity": "경고", "detail": f"최소 {vmin} < 하한 {lo}"})
    if hi is not None and vmax > hi:
        alerts.append({"type": "상한이탈", "severity": "경고", "detail": f"최대 {vmax} > 상한 {hi}"})

    # stuck
    w = int(s.get("stuck_window", 4))
    if len(vals) >= w and len(set(vals[-w:])) == 1:
        alerts.append({"type": "고착", "severity": "주의", "detail": f"최근 {w}개 동일값 {vals[-1]}"})

    # noise
    noise_th = s.get("noise_std")
    if noise_th is not None and vstd > noise_th:
        alerts.append({"type": "노이즈/불안정", "severity": "주의", "detail": f"표준편차 {vstd:.3f} > {noise_th}"})

    # rapid change
    max_delta = s.get("max_delta")
    if max_delta is not None:
        for i in range(1, len(vals)):
            dv = abs(vals[i] - vals[i - 1])
            if dv > max_delta:
                alerts.append({"type": "급변", "severity": "경고", "detail": f"변화량 {dv} > {max_delta}"})
                break

    # drift
    drift_th = s.get("drift_per_step")
    if drift_th is not None and len(vals) >= 3:
        slope = (vals[-1] - vals[0]) / (len(vals) - 1)
        if abs(slope) > drift_th:
            alerts.append({"type": "드리프트", "severity": "주의", "detail": f"기울기 {slope:.3f}/step"})

    sev_rank = {"정상": 0, "주의": 1, "경고": 2, "고장": 3}
    for a in alerts:
        if sev_rank[a["severity"]] > sev_rank[status]:
            status = a["severity"]
    # escalate: range + rapid change => fault
    types = {a["type"] for a in alerts}
    if ("상한이탈" in types or "하한이탈" in types) and "급변" in types:
        status = "고장"

    if not alerts:
        alerts.append({"type": "정상", "severity": "정상", "detail": "점검 범위 내"})

    action = {
        "정상": "정기 점검 유지",
        "주의": "추세 모니터링 및 현장 확인",
        "경고": "센서 점검/교정 및 배선 확인",
        "고장": "즉시 센서 교체/격리 및 안전 인터락 확인",
    }[status]

    return {
        "name": name,
        "unit": s.get("unit", ""),
        "last": last,
        "min": vmin,
        "max": vmax,
        "avg": round(vavg, 3),
        "std": round(vstd, 3),
        "status": status,
        "alerts": alerts,
        "action": action,
    }


def run(input_path: str, out_dir: str) -> dict:
    d = json.loads(Path(input_path).read_text(encoding="utf-8"))
    sensors = [analyze_sensor(s) for s in d["sensors"]]
    counts = {k: sum(1 for s in sensors if s["status"] == k) for k in ["정상", "주의", "경고", "고장"]}
    result = {
        "equipment": d.get("equipment", ""),
        "inspection_date": d.get("inspection_date", ""),
        "sensors": sensors,
        "counts": counts,
        "summary_ko": f"센서 {len(sensors)}개 점검: 정상 {counts['정상']}, 주의 {counts['주의']}, 경고 {counts['경고']}, 고장 {counts['고장']}.",
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{s['name']}</td><td>{s['last']}{s['unit']}</td><td>{s['min']}</td><td>{s['max']}</td><td>{s['avg']}</td><td>{s['std']}</td><td>{s['status']}</td><td>{'; '.join(a['type']+':'+a['detail'] for a in s['alerts'])}</td><td>{s['action']}</td></tr>"
        for s in sensors
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-019 센서 동작점검</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px;font-size:13px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-019 · 설비 센서 동작점검 / AI 고장 알림</h1><p>{result['equipment']} / {result['inspection_date']}</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>센서</th><th>최신값</th><th>최소</th><th>최대</th><th>평균</th><th>표준편차</th><th>상태</th><th>알림</th><th>조치</th></tr></thead><tbody>{rows}</tbody></table>
</body></html>""", encoding="utf-8")
    md = ["# AX-019 센서 동작점검 리포트", "", f"- 설비: {result['equipment']}", f"- 요약: {result['summary_ko']}", "", "| 센서 | 최신값 | 상태 | 알림 | 조치 |", "|---|---:|---|---|---|"]
    for s in sensors:
        md.append(f"| {s['name']} | {s['last']}{s['unit']} | {s['status']} | {'; '.join(a['type'] for a in s['alerts'])} | {s['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
