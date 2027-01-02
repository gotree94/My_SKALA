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


def detect(step: dict, z_thr: float) -> dict:
    series = step.get("series", [])
    variables = step.get("variables", [])
    anomalies = []
    baseline = {}
    for var in variables:
        vals = [float(row[var]) for row in series if var in row]
        m, sd = mean_std(vals)
        baseline[var] = {"mean": round(m, 2), "std": round(sd, 2)}
        for idx, row in enumerate(series):
            if var not in row:
                continue
            v = float(row[var])
            z = (v - m) / sd
            if abs(z) >= z_thr:
                anomalies.append({
                    "sample": row.get("sample", idx), "variable": var,
                    "value": v, "z": round(z, 2),
                    "direction": "상향" if z > 0 else "하향",
                })
    top_var = {}
    for a in anomalies:
        top_var[a["variable"]] = top_var.get(a["variable"], 0) + 1
    suspect = max(top_var, key=top_var.get) if top_var else None
    return {
        "step": step.get("step"), "sample_count": len(series),
        "anomaly_count": len(anomalies), "baseline": baseline,
        "suspect_variable": suspect, "anomalies": anomalies,
        "action": f"{suspect} 변수 드리프트 점검(설비 교정/가스유량·온도 확인)" if suspect else "정상 - 추가 조치 불필요",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    z_thr = float(data.get("z_threshold", 2.5))
    steps = [detect(s, z_thr) for s in data.get("steps", [])]
    total = sum(s["anomaly_count"] for s in steps)
    result = {
        "process": data.get("process", ""), "z_threshold": z_thr,
        "step_count": len(steps), "anomaly_count": total, "steps": steps,
        "summary_ko": f"{data.get('process','')} 공정 이상탐지(Z≥{z_thr}): {len(steps)}단계, 이상 {total}건. " +
                      ("; ".join(f"{s['step']} 의심={s['suspect_variable']}({s['anomaly_count']}건)" for s in steps if s["anomaly_count"]) or "이상 없음"),
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{s['step']}</td><td>{a['sample']}</td><td>{a['variable']}</td><td>{a['value']}</td><td>{a['z']}</td><td>{a['direction']}</td></tr>"
        for s in steps for a in s["anomalies"]
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-045 공정 이상탐지</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-045 · 단위공정 이상탐지</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>공정단계</th><th>샘플</th><th>변수</th><th>값</th><th>Z</th><th>방향</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-045 단위공정 이상탐지 리포트", "", f"- 요약: {result['summary_ko']}", ""]
    for s in steps:
        md += [f"## {s['step']} (이상 {s['anomaly_count']}건)", f"- 권고: {s['action']}", ""]
        if s["anomalies"]:
            md += ["| 샘플 | 변수 | 값 | Z | 방향 |", "|---|---|---:|---:|---|"]
            for a in s["anomalies"]:
                md.append(f"| {a['sample']} | {a['variable']} | {a['value']} | {a['z']} | {a['direction']} |")
            md.append("")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
