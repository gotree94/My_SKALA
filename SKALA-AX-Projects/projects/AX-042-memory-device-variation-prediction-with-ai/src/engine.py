from __future__ import annotations
import json, math
from pathlib import Path


def mean_std(vals):
    n = len(vals)
    if n == 0:
        return 0.0, 1.0
    m = sum(vals) / n
    v = sum((x - m) ** 2 for x in vals) / n
    return m, math.sqrt(v) or 1e-9


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    cells = data.get("cells", [])
    metric = data.get("metric", "vth_mv")
    spec_lo = float(data.get("spec_low", -1e9))
    spec_hi = float(data.get("spec_high", 1e9))
    z_thr = float(data.get("z_threshold", 2.5))

    vals = [float(c[metric]) for c in cells]
    m, sd = mean_std(vals)
    outliers = []
    by_region = {}
    for c in cells:
        v = float(c[metric])
        z = (v - m) / sd
        reg = c.get("region", "R0")
        by_region.setdefault(reg, []).append(v)
        if abs(z) >= z_thr or v < spec_lo or v > spec_hi:
            reasons = []
            if abs(z) >= z_thr:
                reasons.append(f"Z={z:+.2f}")
            if v < spec_lo or v > spec_hi:
                reasons.append("규격 초과")
            outliers.append({
                "cell": c.get("id"), "region": reg, "value": v,
                "z": round(z, 2), "reasons": reasons,
            })

    regions = []
    for reg, rvals in sorted(by_region.items()):
        rm, rsd = mean_std(rvals)
        bad = sum(1 for v in rvals if v < spec_lo or v > spec_hi)
        regions.append({
            "region": reg, "count": len(rvals), "mean": round(rm, 2),
            "std": round(rsd, 2), "out_of_spec": bad,
            "yield_pct": round((1 - bad / len(rvals)) * 100, 1),
        })
    overall_yield = round((1 - len(outliers) / len(cells)) * 100, 1) if cells else 0.0
    risk = "높음" if overall_yield < 90 else ("보통" if overall_yield < 97 else "낮음")
    result = {
        "lot": data.get("lot", ""), "metric": metric, "cell_count": len(cells),
        "mean": round(m, 2), "std": round(sd, 2),
        "cv_pct": round(sd / abs(m) * 100, 2) if m else 0.0,
        "outlier_count": len(outliers), "yield_pct": overall_yield, "risk_level": risk,
        "outliers": outliers, "regions": regions,
        "summary_ko": f"{data.get('lot','')} 메모리 편차({metric}): {len(cells)}셀 평균 {m:.2f}, 표준편차 {sd:.2f}(CV {sd/abs(m)*100:.1f}%), 이상 {len(outliers)}셀, 추정수율 {overall_yield}% / 리스크 {risk}.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rr = "".join(f"<tr><td>{x['region']}</td><td>{x['count']}</td><td>{x['mean']}</td><td>{x['std']}</td><td>{x['out_of_spec']}</td><td>{x['yield_pct']}%</td></tr>" for x in regions)
    oo = "".join(f"<tr><td>{x['cell']}</td><td>{x['region']}</td><td>{x['value']}</td><td>{x['z']}</td><td>{', '.join(x['reasons'])}</td></tr>" for x in outliers)
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-042 메모리 편차예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin-bottom:18px}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-042 · 메모리소자 편차 예측</h1><p>{result['summary_ko']}</p>
<h2>영역별 통계</h2><table><thead><tr><th>영역</th><th>셀</th><th>평균</th><th>표준편차</th><th>규격초과</th><th>수율</th></tr></thead><tbody>{rr}</tbody></table>
<h2>이상 셀</h2><table><thead><tr><th>셀</th><th>영역</th><th>값</th><th>Z</th><th>사유</th></tr></thead><tbody>{oo}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-042 메모리소자 편차 예측 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 영역 | 셀 | 평균 | 표준편차 | 수율 |", "|---|---:|---:|---:|---:|"]
    for x in regions:
        md.append(f"| {x['region']} | {x['count']} | {x['mean']} | {x['std']} | {x['yield_pct']}% |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
