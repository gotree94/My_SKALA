from __future__ import annotations
import json, math
from pathlib import Path

KB_EV = 8.617333262e-5  # Boltzmann constant eV/K


def arrhenius_af(ea, t_stress_c, t_use_c):
    t_s = t_stress_c + 273.15
    t_u = t_use_c + 273.15
    return math.exp((ea / KB_EV) * (1.0 / t_u - 1.0 / t_s))


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    ea = float(data.get("activation_energy_ev", 0.7))
    t_use = float(data.get("use_temp_c", 40.0))
    target_years = float(data.get("target_years", 10.0))
    groups = []
    for g in data.get("stress_groups", []):
        ts = float(g["temp_c"])
        hours = [float(h) for h in g.get("failure_hours", [])]
        n = int(g.get("samples", len(hours)))
        fails = len(hours)
        if hours:
            mttf_s = sum(hours) / fails
        else:
            mttf_s = float(g.get("censored_hours", 1000.0)) * 3
        af = arrhenius_af(ea, ts, t_use)
        mttf_use_h = mttf_s * af
        mttf_use_y = mttf_use_h / 8760.0
        groups.append({
            "lot": g.get("lot", ""), "temp_c": ts, "samples": n, "failures": fails,
            "mttf_stress_h": round(mttf_s, 1), "af": round(af, 2),
            "mttf_use_hours": round(mttf_use_h, 1), "mttf_use_years": round(mttf_use_y, 2),
            "meets_target": mttf_use_y >= target_years,
        })
    avg_years = sum(x["mttf_use_years"] for x in groups) / len(groups) if groups else 0.0
    verdict = "목표 수명 충족" if groups and all(x["meets_target"] for x in groups) else "목표 수명 미달"
    result = {
        "product": data.get("product", ""), "ea_ev": ea, "use_temp_c": t_use,
        "target_years": target_years, "group_count": len(groups),
        "avg_use_years": round(avg_years, 2), "verdict": verdict, "groups": groups,
        "summary_ko": f"{data.get('product','')} 수명예측(Ea={ea}eV, 사용 {t_use}°C): {len(groups)}개 가속조건 평균 사용수명 {avg_years:.1f}년, 목표 {target_years}년 대비 {verdict}.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{x['lot']}</td><td>{x['temp_c']}°C</td><td>{x['samples']}</td><td>{x['failures']}</td><td>{x['mttf_stress_h']}h</td><td>{x['af']}</td><td>{x['mttf_use_years']}년</td><td>{'충족' if x['meets_target'] else '미달'}</td></tr>"
        for x in groups
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-044 수명예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-044 · 가속 수명시험 기반 수명예측</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>로트</th><th>스트레스온도</th><th>표본</th><th>고장</th><th>가속 MTTF</th><th>AF</th><th>사용수명</th><th>판정</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-044 수명예측 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 로트 | 온도 | AF | 사용수명(년) | 판정 |", "|---|---:|---:|---:|---|"]
    for x in groups:
        md.append(f"| {x['lot']} | {x['temp_c']}°C | {x['af']} | {x['mttf_use_years']} | {'충족' if x['meets_target'] else '미달'} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
