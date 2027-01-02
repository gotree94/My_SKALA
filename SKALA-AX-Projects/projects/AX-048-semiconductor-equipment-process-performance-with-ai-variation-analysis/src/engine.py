from __future__ import annotations
import json, math
from pathlib import Path


def mean_std(vals):
    n = len(vals)
    if n == 0:
        return 0.0, 1.0
    m = sum(vals) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in vals) / n) or 1e-9
    return m, sd


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    metric = data.get("metric", "uniformity_pct")
    z_thr = float(data.get("z_threshold", 2.0))
    tools = data.get("tools", [])
    vals = [float(t[metric]) for t in tools]
    m, sd = mean_std(vals)
    best = min(vals) if data.get("lower_is_better", True) else max(vals)
    rows = []
    for t in tools:
        v = float(t[metric])
        z = (v - m) / sd
        ratio = (best / v) if (data.get("lower_is_better", True) and v) else (v / best if best else 0)
        perf = round(max(0.0, min(100.0, ratio * 100)), 1)
        flag = "이상 편차" if abs(z) >= z_thr else ("주의" if abs(z) >= z_thr * 0.7 else "정상")
        rows.append({
            "tool": t.get("id"), "group": t.get("group", ""), "value": v,
            "z": round(z, 2), "performance_index": perf, "flag": flag,
        })
    outliers = [r for r in rows if r["flag"] == "이상 편차"]
    result = {
        "process": data.get("process", ""), "metric": metric, "tool_count": len(tools),
        "group_mean": round(m, 2), "group_std": round(sd, 2),
        "outlier_count": len(outliers), "tools": rows,
        "summary_ko": f"{data.get('process','')} 편차분석({metric}): {len(tools)}대 평균 {m:.2f}±{sd:.2f}, 이상편차 {len(outliers)}대" +
                      ("(" + ", ".join(r["tool"] for r in outliers) + ")" if outliers else "") + ".",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{x['tool']}</td><td>{x['group']}</td><td>{x['value']}</td><td>{x['z']}</td><td>{x['performance_index']}</td><td>{x['flag']}</td></tr>"
        for x in rows
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-048 편차분석</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-048 · 설비·공정 편차분석</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>장비</th><th>그룹</th><th>{metric}</th><th>Z</th><th>성능지수</th><th>판정</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-048 편차분석 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 장비 | 그룹 | 값 | Z | 성능지수 | 판정 |", "|---|---|---:|---:|---:|---|"]
    for x in rows:
        md.append(f"| {x['tool']} | {x['group']} | {x['value']} | {x['z']} | {x['performance_index']} | {x['flag']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
