from __future__ import annotations
import json
from pathlib import Path


def predict(c: dict) -> dict:
    e_mold = float(c.get("e_mold_gpa", 12)) * 1e9
    e_si = float(c.get("e_si_gpa", 170)) * 1e9
    cte_mold = float(c.get("cte_mold_ppm", 12)) * 1e-6
    cte_si = float(c.get("cte_si_ppm", 2.6)) * 1e-6
    t_mold = float(c.get("t_mold_um", 300)) * 1e-6
    t_si = float(c.get("t_si_um", 100)) * 1e-6
    dt = float(c.get("delta_t_c", 150))
    radius_mm = float(c.get("wafer_radius_mm", 150))
    nu = float(c.get("poisson", 0.28))
    # Stoney-type curvature approximation for mismatched thermal strain
    dcte = abs(cte_mold - cte_si)
    compliance = float(c.get("compliance_factor", 0.01))
    kappa = compliance * 6 * e_mold * t_mold * dcte * dt / (e_si * t_si ** 2 * (1 - nu))
    warpage_um = 0.5 * kappa * (radius_mm * 1e-3) ** 2 * 1e6
    limit = float(c.get("warpage_limit_um", 2000))
    ok = warpage_um <= limit
    return {
        "case": c.get("case"), "delta_cte_ppm": round(abs(cte_mold - cte_si) * 1e6, 2),
        "delta_t_c": dt, "warpage_um": round(warpage_um, 1),
        "limit_um": limit, "status": "허용" if ok else "초과",
        "note": "냉각구배 완화/CTE 매칭 수지 검토" if not ok else "공정 조건 적정",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    cases = [predict(c) for c in data.get("cases", [])]
    ok_cnt = sum(1 for x in cases if x["status"] == "허용")
    result = {
        "package": data.get("package", ""), "case_count": len(cases),
        "pass_count": ok_cnt, "cases": cases,
        "summary_ko": f"{data.get('package','')} 팬아웃 휨예측: {len(cases)}조건 중 허용 {ok_cnt}개" +
                      ("(최대 휨 " + str(max(x["warpage_um"] for x in cases)) + "μm)" if cases else "") + ".",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{x['case']}</td><td>{x['delta_cte_ppm']}ppm</td><td>{x['delta_t_c']}°C</td><td>{x['warpage_um']}μm</td><td>{x['limit_um']}μm</td><td>{x['status']}</td><td>{x['note']}</td></tr>"
        for x in cases
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-056 휨예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-056 · 팬아웃 패키지 휨예측</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>조건</th><th>ΔCTE</th><th>ΔT</th><th>예측휨</th><th>허용</th><th>판정</th><th>비고</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-056 휨예측 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 조건 | ΔCTE | ΔT | 예측휨(μm) | 허용(μm) | 판정 |", "|---|---:|---:|---:|---:|---|"]
    for x in cases:
        md.append(f"| {x['case']} | {x['delta_cte_ppm']} | {x['delta_t_c']} | {x['warpage_um']} | {x['limit_um']} | {x['status']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
