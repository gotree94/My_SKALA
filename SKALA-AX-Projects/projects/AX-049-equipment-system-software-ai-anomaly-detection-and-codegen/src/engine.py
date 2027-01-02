from __future__ import annotations
import json
from pathlib import Path


def detect(events: list, timeout_limit_ms: float) -> list:
    anomalies = []
    seq = []
    for e in events:
        code = e.get("code", "OK")
        rt = float(e.get("response_ms", 0))
        step = e.get("step", "")
        reasons = []
        if code not in ("OK", "INFO"):
            reasons.append(f"에러코드 {code}")
        if rt > timeout_limit_ms:
            reasons.append(f"응답지연 {rt}ms > {timeout_limit_ms}ms")
        if reasons:
            anomalies.append({
                "timestamp": e.get("ts", ""), "step": step, "code": code,
                "response_ms": rt, "reasons": reasons,
            })
        seq.append(step)
    return anomalies


def gen_handler(anomalies: list) -> str:
    codes = sorted({a["code"] for a in anomalies if a["code"] not in ("OK", "INFO")})
    lines = [
        "from __future__ import annotations",
        "",
        "RETRY_LIMIT = 3",
        f"WATCH_CODES = {codes!r}",
        "",
        "def handle_event(event: dict) -> str:",
        "    code = event.get('code', 'OK')",
        "    rt = float(event.get('response_ms', 0))",
        "    if code in WATCH_CODES:",
        "        return 'RESET_AND_RETRY' if event.get('retry', 0) < RETRY_LIMIT else 'ALARM_AND_HALT'",
        "    if rt > 500:",
        "        return 'WARN_TIMEOUT'",
        "    return 'CONTINUE'",
        "",
    ]
    return "\n".join(lines)


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    timeout = float(data.get("timeout_limit_ms", 500))
    events = data.get("events", [])
    anomalies = detect(events, timeout)
    handler = gen_handler(anomalies)
    result = {
        "equipment": data.get("equipment", ""), "event_count": len(events),
        "anomaly_count": len(anomalies), "anomalies": anomalies,
        "handler_code": handler,
        "summary_ko": f"{data.get('equipment','')} 제어SW 로그: {len(events)}건 중 이상 {len(anomalies)}건 탐지, 복구 핸들러 코드 생성 완료.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "recovery_handler.py").write_text(handler, encoding="utf-8")
    rows = "".join(
        f"<tr><td>{a['timestamp']}</td><td>{a['step']}</td><td>{a['code']}</td><td>{a['response_ms']}ms</td><td>{', '.join(a['reasons'])}</td></tr>"
        for a in anomalies
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-049 제어SW 이상탐지</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}pre{{background:#f4f6f8;padding:12px}}</style></head>
<body><h1>AX-049 · 장비제어 SW 이상탐지·코드생성</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>시각</th><th>단계</th><th>코드</th><th>응답</th><th>사유</th></tr></thead><tbody>{rows}</tbody></table>
<h2>생성된 복구 핸들러</h2><pre>{handler}</pre></body></html>""", encoding="utf-8")
    md = [f"# AX-049 제어SW 이상탐지·코드생성 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 시각 | 단계 | 코드 | 응답 | 사유 |", "|---|---|---|---:|---|"]
    for a in anomalies:
        md.append(f"| {a['timestamp']} | {a['step']} | {a['code']} | {a['response_ms']}ms | {', '.join(a['reasons'])} |")
    md += ["", "## 생성된 복구 핸들러", "", "```python", handler, "```"]
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
