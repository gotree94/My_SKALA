from __future__ import annotations
import json
from pathlib import Path

FAULT_MAP = {
    "TIMEOUT": ("응답 타임아웃", "재전송 및 타임아웃 임계 재설정, 회선 지연 점검"),
    "NAK": ("메시지 거부(NAK)", "메시지 포맷/Stream·Function 매핑 검증"),
    "DISCONNECT": ("연결 끊김", "소켓/네트워크 재접속, 호스트 세션 복구"),
    "RETRY": ("재전송 다발", "재전송 횟수 초과 점검, 링크 품질 확인"),
    "OK": (None, None),
}


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    timeout_ms = float(data.get("timeout_ms", 1000))
    msgs = data.get("messages", [])
    faults = []
    counts = {}
    for m in msgs:
        code = m.get("status", "OK")
        rt = float(m.get("rtt_ms", 0))
        kind, action = FAULT_MAP.get(code, ("알 수 없는 오류", "로그 상세 분석"))
        if code == "OK" and rt > timeout_ms:
            kind, action = FAULT_MAP["TIMEOUT"]
            code = "TIMEOUT"
        if kind:
            counts[code] = counts.get(code, 0) + 1
            faults.append({
                "ts": m.get("ts", ""), "stream": m.get("stream", ""),
                "code": code, "kind": kind, "rtt_ms": rt, "action": action,
            })
    total = len(msgs)
    health = round((1 - len(faults) / total) * 100, 1) if total else 0.0
    status = "정상" if health >= 98 else ("주의" if health >= 90 else "고장 의심")
    top = max(counts, key=counts.get) if counts else None
    result = {
        "equipment": data.get("equipment", ""), "host": data.get("host", ""),
        "message_count": total, "fault_count": len(faults),
        "health_pct": health, "status": status, "top_fault": top,
        "fault_counts": counts, "faults": faults,
        "summary_ko": f"{data.get('equipment','')}↔{data.get('host','')} 통신: {total}건 중 고장 {len(faults)}건, 건전성 {health}% / {status}" +
                      (f", 주요 고장={FAULT_MAP[top][0]}" if top else "") + ".",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{f['ts']}</td><td>{f['stream']}</td><td>{f['code']}</td><td>{f['kind']}</td><td>{f['rtt_ms']}ms</td><td>{f['action']}</td></tr>"
        for f in faults
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-051 통신 고장탐지</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-051 · 장비·호스트 통신 고장탐지</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>시각</th><th>Stream</th><th>코드</th><th>유형</th><th>RTT</th><th>조치</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-051 통신 고장탐지 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 시각 | Stream | 코드 | 유형 | RTT | 조치 |", "|---|---|---|---|---:|---|"]
    for f in faults:
        md.append(f"| {f['ts']} | {f['stream']} | {f['code']} | {f['kind']} | {f['rtt_ms']}ms | {f['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
