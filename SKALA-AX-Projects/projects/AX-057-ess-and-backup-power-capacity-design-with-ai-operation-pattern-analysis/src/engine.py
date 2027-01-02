from __future__ import annotations
import json
from pathlib import Path


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    profile = data.get("load_profile_kw", [])
    backup_hours = float(data.get("backup_hours", 2.0))
    critical_ratio = float(data.get("critical_load_ratio", 0.4))
    dod = float(data.get("depth_of_discharge", 0.9))
    eff = float(data.get("efficiency", 0.95))
    peak_kw = max(profile) if profile else 0.0
    avg_kw = sum(profile) / len(profile) if profile else 0.0
    # peak shaving target: cap above 85% of peak
    cap_kw = 0.85 * peak_kw
    peak_excess = [max(0.0, p - cap_kw) for p in profile]
    shave_energy = sum(peak_excess)  # kWh (1h per sample)
    critical_kw = peak_kw * critical_ratio
    backup_energy = critical_kw * backup_hours
    ess_kwh = max(backup_energy, shave_energy) / (dod * eff)
    result = {
        "site": data.get("site", ""), "sample_count": len(profile),
        "peak_kw": round(peak_kw, 1), "avg_kw": round(avg_kw, 1),
        "load_factor": round(avg_kw / peak_kw, 2) if peak_kw else 0.0,
        "critical_kw": round(critical_kw, 1), "backup_hours": backup_hours,
        "backup_energy_kwh": round(backup_energy, 1),
        "peak_shave_energy_kwh": round(shave_energy, 1),
        "ess_recommended_kwh": round(ess_kwh, 1),
        "pcs_power_kw": round(max(critical_kw, max(peak_excess, default=0.0)), 1),
        "summary_ko": f"{data.get('site','')} ESS 용량설계: 피크 {peak_kw:.0f}kW, 평균 {avg_kw:.0f}kW, 백업 {backup_hours}h 기준 권장 ESS {ess_kwh:.0f}kWh(백업 {backup_energy:.0f}kWh / 피크저감 {shave_energy:.0f}kWh).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    hourly = "".join(f"<tr><td>{i:02d}:00</td><td>{p}kW</td><td>{peak_excess[i]:.1f}kW</td></tr>" for i, p in enumerate(profile))
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-057 ESS 용량설계</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-057 · ESS·백업전원 용량설계</h1><p>{result['summary_ko']}</p>
<p>피크 {result['peak_kw']}kW / 평균 {result['avg_kw']}kW / 부하율 {result['load_factor']} / 권장 ESS {result['ess_recommended_kwh']}kWh / PCS {result['pcs_power_kw']}kW</p>
<table><thead><tr><th>시간</th><th>부하</th><th>피크초과</th></tr></thead><tbody>{hourly}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-057 ESS 용량설계 리포트", "", f"- 요약: {result['summary_ko']}", "", f"- 권장 ESS: {result['ess_recommended_kwh']}kWh, PCS: {result['pcs_power_kw']}kW", "", "| 시간 | 부하(kW) | 피크초과(kW) |", "|---|---:|---:|"]
    for i, p in enumerate(profile):
        md.append(f"| {i:02d}:00 | {p} | {peak_excess[i]:.1f} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
