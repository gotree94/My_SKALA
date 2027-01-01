from __future__ import annotations
import json
from pathlib import Path


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def analyze(data: dict) -> dict:
    rain = data["rainfall"]
    intensity = float(rain["intensity_mm_hr"])
    duration = float(rain["duration_hr"])
    rain_mm = intensity * duration
    zones = data["zones"]
    mean_elev = sum(float(z["elevation_m"]) for z in zones) / max(1, len(zones))

    results = []
    for z in zones:
        imp = float(z.get("impervious_ratio", 0.6))
        area = float(z.get("area_km2", 1.0))
        drain = float(z.get("drain_capacity_mm_hr", 20.0))
        elev = float(z.get("elevation_m", 10.0))
        pump = bool(z.get("pump", False))
        pop = int(z.get("population", 0))

        runoff_coeff = 0.6 * imp + 0.2 * (1 - imp)
        runoff_mm = rain_mm * runoff_coeff
        infil_mm = rain_mm * 0.15 * (1 - imp)
        drain_mm = drain * duration * (1.25 if pump else 1.0)
        pond_mm = max(0.0, runoff_mm - drain_mm - infil_mm)
        elev_factor = clamp((mean_elev - elev) * 0.08 + 1.0, 0.5, 2.0)
        flood_depth_cm = pond_mm / 10.0 * elev_factor
        flood_volume_m3 = pond_mm / 1000.0 * area * 1_000_000

        if flood_depth_cm >= 50:
            level = "심각"
            alert = "대피경보"
        elif flood_depth_cm >= 30:
            level = "경계"
            alert = "대피준비"
        elif flood_depth_cm >= 15:
            level = "주의"
            alert = "주의보"
        elif flood_depth_cm >= 5:
            level = "관심"
            alert = "모니터링"
        else:
            level = "정상"
            alert = "없음"

        actions = []
        if pond_mm > 0 and drain_mm < runoff_mm:
            actions.append("배수펌프 가동/우수관로 점검")
        if flood_depth_cm >= 15:
            actions.append("저지대 차량 이동 및 지하차도 통제")
        if flood_depth_cm >= 30:
            actions.append("주민 대피 안내 및 응급자원 배치")
        if flood_depth_cm >= 50:
            actions.append("재난안전대책본부 비상 대응")
        if not actions:
            actions.append("상시 모니터링 유지")

        results.append({
            "zone": z["name"],
            "elevation_m": elev,
            "impervious_ratio": imp,
            "drain_capacity_mm_hr": drain,
            "pump": pump,
            "population": pop,
            "rain_mm": round(rain_mm, 2),
            "runoff_mm": round(runoff_mm, 2),
            "drain_mm": round(drain_mm, 2),
            "pond_mm": round(pond_mm, 2),
            "flood_depth_cm": round(flood_depth_cm, 2),
            "flood_volume_m3": round(flood_volume_m3, 1),
            "risk_level": level,
            "alert": alert,
            "actions": actions,
        })

    results.sort(key=lambda x: (-x["flood_depth_cm"], -x["population"]))
    for i, r in enumerate(results, 1):
        r["rank"] = i
    critical = sum(1 for r in results if r["risk_level"] in ("심각", "경계"))
    return {
        "city": data.get("city", ""),
        "scenario": data.get("scenario", ""),
        "rainfall": {"intensity_mm_hr": intensity, "duration_hr": duration, "total_mm": round(rain_mm, 2)},
        "zones": results,
        "summary_ko": f"{data.get('city','')} {data.get('scenario','')}: 총강우 {rain_mm:.1f}mm, 경계 이상 구역 {critical}/{len(results)}개. 최우선 대응: {results[0]['zone']}({results[0]['risk_level']}, {results[0]['flood_depth_cm']}cm).",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    result = analyze(data)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{z['rank']}</td><td>{z['zone']}</td><td>{z['flood_depth_cm']}</td><td>{z['risk_level']}</td><td>{z['alert']}</td><td>{z['flood_volume_m3']}</td><td>{'; '.join(z['actions'])}</td></tr>"
        for z in result["zones"]
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-027 도시 침수 예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-027 · 도시 침수 예측/경보</h1>
<p>{result['city']} / {result['scenario']}</p>
<p>{result['summary_ko']}</p>
<p>강우: {result['rainfall']['intensity_mm_hr']} mm/hr × {result['rainfall']['duration_hr']} hr = {result['rainfall']['total_mm']} mm</p>
<table><thead><tr><th>순위</th><th>구역</th><th>예상침수심(cm)</th><th>위험등급</th><th>경보</th><th>침수량(m3)</th><th>권고 조치</th></tr></thead><tbody>{rows}</tbody></table>
</body></html>""", encoding="utf-8")
    md = ["# AX-027 도시 침수 예측/경보 리포트", "", f"- 도시: {result['city']}", f"- 시나리오: {result['scenario']}", f"- 요약: {result['summary_ko']}", "", "| 순위 | 구역 | 침수심(cm) | 위험등급 | 경보 | 권고 조치 |", "|---:|---|---:|---|---|---|"]
    for z in result["zones"]:
        md.append(f"| {z['rank']} | {z['zone']} | {z['flood_depth_cm']} | {z['risk_level']} | {z['alert']} | {'; '.join(z['actions'])} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
