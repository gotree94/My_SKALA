from __future__ import annotations
import json
from pathlib import Path
from collections import Counter, defaultdict

RULES = [
    ("보안", "인증실패", ["login failed", "authentication failure", "invalid password", "auth fail"], "HIGH"),
    ("보안", "권한거부", ["denied", "unauthorized", "acl drop"], "MEDIUM"),
    ("링크", "링크다운", ["link down", "interface down", "port down"], "HIGH"),
    ("링크", "링크업", ["link up", "interface up", "port up"], "INFO"),
    ("시스템", "재부팅", ["reboot", "reload", "startup", "cold start"], "HIGH"),
    ("시스템", "과열", ["overheat", "temperature high", "high temperature"], "HIGH"),
    ("성능", "CPU높음", ["cpu high", "cpu utilization", "high cpu"], "MEDIUM"),
    ("성능", "메모리높음", ["memory high", "out of memory", "malloc fail"], "HIGH"),
    ("성능", "패킷드롭", ["drop", "crc error", "collision", "discard"], "MEDIUM"),
]

ACTIONS = {
    "인증실패": "계정 잠금/접속원 IP 확인, 비밀번호 정책·MFA 점검",
    "권한거부": "ACL/권한 정책 검토 및 불필요 접근 차단",
    "링크다운": "케이블/포트/SFP 점검, 상대 장비 상태 확인",
    "링크업": "링크 플랩 여부 모니터링",
    "재부팅": "전원/팬/발열 점검, 크래시 덤프 분석",
    "과열": "냉각/흡기 먼지/팬 상태 점검, 실내 온도 확인",
    "CPU높음": "트래픽 급증/프로세스 점검, 펌웨어 이슈 확인",
    "메모리높음": "메모리 누수/세션 수 확인, 펌웨어 업그레이드 검토",
    "패킷드롭": "인터페이스 오류/케이블/속도듀플렉스 점검",
    "기타": "원문 로그 상세 확인",
}

SEV_RANK = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1, "INFO": 0}


def classify(msg: str):
    m = msg.lower()
    for cat, etype, kws, sev in RULES:
        if any(k in m for k in kws):
            return cat, etype, sev
    return "기타", "기타", "LOW"


def analyze_logs(data: dict) -> dict:
    events = []
    for row in data.get("logs", []):
        msg = row.get("message", "")
        cat, etype, sev = classify(msg)
        events.append({
            "ts": row.get("ts", ""),
            "device": row.get("device", "unknown"),
            "severity_source": row.get("severity", ""),
            "message": msg,
            "category": cat,
            "event_type": etype,
            "severity": sev,
        })

    by_device = defaultdict(list)
    for e in events:
        by_device[e["device"]].append(e)

    findings = []
    for dev, evs in by_device.items():
        counts = Counter(e["event_type"] for e in evs)
        # patterns
        if counts.get("인증실패", 0) >= 3:
            findings.append({"device": dev, "issue": "반복 인증 실패", "severity": "HIGH", "count": counts["인증실패"], "action": ACTIONS["인증실패"]})
        if counts.get("링크다운", 0) >= 2:
            findings.append({"device": dev, "issue": "링크 플랩/불안정", "severity": "HIGH", "count": counts["링크다운"], "action": ACTIONS["링크다운"]})
        if counts.get("재부팅", 0) >= 2:
            findings.append({"device": dev, "issue": "반복 재부팅", "severity": "CRITICAL", "count": counts["재부팅"], "action": ACTIONS["재부팅"]})
        if counts.get("과열", 0) >= 1:
            findings.append({"device": dev, "issue": "과열 경고", "severity": "HIGH", "count": counts["과열"], "action": ACTIONS["과열"]})
        if counts.get("메모리높음", 0) >= 1:
            findings.append({"device": dev, "issue": "메모리 이상", "severity": "HIGH", "count": counts["메모리높음"], "action": ACTIONS["메모리높음"]})
        if counts.get("패킷드롭", 0) >= 2:
            findings.append({"device": dev, "issue": "패킷 드롭/오류 증가", "severity": "MEDIUM", "count": counts["패킷드롭"], "action": ACTIONS["패킷드롭"]})
        if not any(f["device"] == dev for f in findings):
            # still report top issue if any non-info/high
            bad = [(k, v) for k, v in counts.items() if k not in ("기타", "링크업") and v > 0]
            if bad:
                k, v = max(bad, key=lambda x: x[1])
                findings.append({"device": dev, "issue": f"{k} 발생", "severity": "MEDIUM", "count": v, "action": ACTIONS.get(k, ACTIONS["기타"])})

    findings.sort(key=lambda x: (-SEV_RANK.get(x["severity"], 0), -x["count"], x["device"]))
    type_counts = Counter(e["event_type"] for e in events)
    cat_counts = Counter(e["category"] for e in events)
    status = "CRITICAL" if any(f["severity"] == "CRITICAL" for f in findings) else ("HIGH" if any(f["severity"] == "HIGH" for f in findings) else "NORMAL")
    return {
        "site": data.get("site", ""),
        "period": data.get("period", ""),
        "total_logs": len(events),
        "status": status,
        "event_type_counts": dict(type_counts),
        "category_counts": dict(cat_counts),
        "findings": findings,
        "events": events,
        "summary_ko": f"총 {len(events)}건 로그 분석: 상태 {status}, 주요 이슈 {len(findings)}건. 최우선: {(findings[0]['device'] + ' - ' + findings[0]['issue']) if findings else '없음'}.",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    result = analyze_logs(data)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    frows = "".join(f"<tr><td>{f['device']}</td><td>{f['issue']}</td><td>{f['severity']}</td><td>{f['count']}</td><td>{f['action']}</td></tr>" for f in result["findings"]) or "<tr><td colspan=5>없음</td></tr>"
    erows = "".join(f"<tr><td>{e['ts']}</td><td>{e['device']}</td><td>{e['category']}</td><td>{e['event_type']}</td><td>{e['severity']}</td><td>{e['message']}</td></tr>" for e in result["events"])
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-025 로그 분석</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:8px 0}}th,td{{border:1px solid #d9e2ec;padding:7px;font-size:12px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-025 · 네트워크/통신장비 로그 분석</h1>
<p>{result['site']} / {result['period']}</p><p>{result['summary_ko']}</p>
<h2>유지보수 이슈</h2><table><thead><tr><th>장비</th><th>이슈</th><th>심각도</th><th>건수</th><th>권고 조치</th></tr></thead><tbody>{frows}</tbody></table>
<h2>분류된 이벤트</h2><table><thead><tr><th>시각</th><th>장비</th><th>분류</th><th>유형</th><th>심각도</th><th>메시지</th></tr></thead><tbody>{erows}</tbody></table>
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    md = ["# AX-025 로그 분석 리포트", "", f"- 사이트: {result['site']}", f"- 기간: {result['period']}", f"- 요약: {result['summary_ko']}", "", "## 이슈", "| 장비 | 이슈 | 심각도 | 건수 | 권고 조치 |", "|---|---|---|---:|---|"]
    for f in result["findings"]:
        md.append(f"| {f['device']} | {f['issue']} | {f['severity']} | {f['count']} | {f['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
