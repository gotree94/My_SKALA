from __future__ import annotations
import json
from pathlib import Path


def analyze(path: dict, clk_ns: float) -> dict:
    stages = path.get("stages", [])
    gate_ns = float(path.get("tclk_q_ns", 0.05)) + float(path.get("tsetup_ns", 0.04))
    wire_ns = 0.0
    details = []
    for s in stages:
        length_um = float(s.get("wire_len_um", 0))
        fanout = int(s.get("fanout", 1))
        r_per_um = float(path.get("r_per_um", 0.008))
        c_per_um = float(path.get("c_per_um", 0.0002))
        c_load = float(s.get("cell_cap_ff", 2.0))
        w_delay = (r_per_um * length_um) * (c_per_um * length_um + c_load * fanout) / 1000.0
        g_delay = float(s.get("cell_delay_ns", 0.08)) * (1 + 0.05 * (fanout - 1))
        wire_ns += w_delay + g_delay
        details.append({"cell": s.get("cell", ""), "len_um": length_um,
                        "fanout": fanout, "delay_ns": round(w_delay + g_delay, 4)})
    data_ns = gate_ns + wire_ns
    slack = clk_ns - data_ns
    return {
        "path": path.get("id"), "launch": path.get("launch", ""), "capture": path.get("capture", ""),
        "data_path_ns": round(data_ns, 3), "clock_ns": clk_ns, "slack_ns": round(slack, 3),
        "met": slack >= 0, "details": details,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    clk = float(data.get("clock_period_ns", 5.0))
    paths = [analyze(p, clk) for p in data.get("paths", [])]
    paths.sort(key=lambda x: x["slack_ns"])
    viol = [p for p in paths if not p["met"]]
    worst = paths[0] if paths else None
    result = {
        "block": data.get("block", ""), "clock_ns": clk, "path_count": len(paths),
        "violation_count": len(viol), "critical_path": worst["path"] if worst else None,
        "worst_slack_ns": worst["slack_ns"] if worst else None, "paths": paths,
        "summary_ko": f"{data.get('block','')} 타이밍예측(클럭 {clk}ns): {len(paths)}경로 중 위반 {len(viol)}건, 최악 슬랙 {worst['slack_ns']}ns(경로 {worst['path']})." if worst else "경로 없음",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{p['path']}</td><td>{p['launch']}→{p['capture']}</td><td>{p['data_path_ns']}ns</td><td>{p['clock_ns']}ns</td><td>{p['slack_ns']}ns</td><td>{'충족' if p['met'] else '위반'}</td></tr>"
        for p in paths
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-060 타이밍예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-060 · 자동 배치·배선 타이밍예측</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>경로</th><th>Launch→Capture</th><th>데이터지연</th><th>클럭</th><th>슬랙</th><th>판정</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-060 타이밍예측 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 경로 | 데이터지연(ns) | 클럭(ns) | 슬랙(ns) | 판정 |", "|---|---:|---:|---:|---|"]
    for p in paths:
        md.append(f"| {p['path']} | {p['data_path_ns']} | {p['clock_ns']} | {p['slack_ns']} | {'충족' if p['met'] else '위반'} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
