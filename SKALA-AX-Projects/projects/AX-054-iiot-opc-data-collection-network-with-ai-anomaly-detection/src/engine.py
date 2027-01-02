from __future__ import annotations
import json
from pathlib import Path


def check(node: dict, min_rate: float, max_delay_ms: float) -> dict:
    expected = int(node.get("expected_samples", 100))
    received = int(node.get("received_samples", 0))
    bad = int(node.get("bad_quality", 0))
    avg_delay = float(node.get("avg_delay_ms", 0))
    rate = (received / expected * 100) if expected else 0.0
    bad_rate = (bad / received * 100) if received else 100.0
    reasons = []
    if rate < min_rate:
        reasons.append(f"수집률 {rate:.1f}% < {min_rate}%")
    if avg_delay > max_delay_ms:
        reasons.append(f"지연 {avg_delay}ms > {max_delay_ms}ms")
    if bad_rate > 5.0:
        reasons.append(f"Bad품질 {bad_rate:.1f}%")
    status = "정상" if not reasons else ("주의" if rate >= min_rate * 0.8 else "이상")
    return {
        "node": node.get("id"), "equipment": node.get("equipment", ""),
        "rate_pct": round(rate, 1), "avg_delay_ms": avg_delay,
        "bad_rate_pct": round(bad_rate, 1), "status": status, "reasons": reasons,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    min_rate = float(data.get("min_collection_rate_pct", 95))
    max_delay = float(data.get("max_delay_ms", 500))
    nodes = [check(n, min_rate, max_delay) for n in data.get("nodes", [])]
    anomalies = [n for n in nodes if n["status"] != "정상"]
    avg_rate = sum(n["rate_pct"] for n in nodes) / len(nodes) if nodes else 0.0
    result = {
        "gateway": data.get("gateway", ""), "node_count": len(nodes),
        "avg_rate_pct": round(avg_rate, 1), "anomaly_count": len(anomalies),
        "nodes": nodes,
        "summary_ko": f"{data.get('gateway','')} IIoT/OPC 수집: {len(nodes)}노드 평균수집률 {avg_rate:.1f}%, 이상 {len(anomalies)}건" +
                      ("(" + ", ".join(n["node"] for n in anomalies) + ")" if anomalies else "(전체 정상)") + ".",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{n['node']}</td><td>{n['equipment']}</td><td>{n['rate_pct']}%</td><td>{n['avg_delay_ms']}ms</td><td>{n['bad_rate_pct']}%</td><td>{n['status']}</td><td>{', '.join(n['reasons']) or '-'}</td></tr>"
        for n in nodes
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-054 IIoT OPC 이상탐지</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-054 · IIoT OPC 데이터수집 이상탐지</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>노드</th><th>설비</th><th>수집률</th><th>평균지연</th><th>Bad품질</th><th>상태</th><th>사유</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-054 IIoT OPC 이상탐지 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 노드 | 설비 | 수집률 | 지연 | Bad% | 상태 | 사유 |", "|---|---|---:|---:|---:|---|---|"]
    for n in nodes:
        md.append(f"| {n['node']} | {n['equipment']} | {n['rate_pct']}% | {n['avg_delay_ms']}ms | {n['bad_rate_pct']}% | {n['status']} | {', '.join(n['reasons']) or '-'} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
