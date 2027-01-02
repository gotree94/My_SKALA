from __future__ import annotations
import json
from pathlib import Path

SEV_ORDER = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}


def detect_anomalies(tag: dict) -> dict:
    vals = [p["value"] for p in tag["readings"]]
    ts = [p["ts"] for p in tag["readings"]]
    lo, hi = tag.get("lo"), tag.get("hi")
    roc = tag.get("max_delta")
    alerts = []
    for i, v in enumerate(vals):
        if hi is not None and v > hi:
            alerts.append({"ts": ts[i], "type": "상한초과", "detail": f"{v} > {hi}", "severity": "HIGH"})
        if lo is not None and v < lo:
            alerts.append({"ts": ts[i], "type": "하한미달", "detail": f"{v} < {lo}", "severity": "HIGH"})
        if i > 0 and roc is not None and abs(v - vals[i - 1]) > roc:
            alerts.append({"ts": ts[i], "type": "급변", "detail": f"delta={abs(v - vals[i - 1])}", "severity": "MEDIUM"})
    if len(vals) >= 4 and len(set(vals[-4:])) == 1:
        alerts.append({"ts": ts[-1], "type": "고착/정체", "detail": f"최근 4개 동일값 {vals[-1]}", "severity": "MEDIUM"})
    if any(a["severity"] == "HIGH" for a in alerts):
        level = "위험"
    elif alerts:
        level = "주의"
    else:
        level = "정상"
    return {
        "tag": tag["id"],
        "name": tag["name"],
        "group": tag.get("group", "기타"),
        "unit": tag.get("unit", ""),
        "status": level,
        "alerts": alerts,
        "last": vals[-1] if vals else None,
        "min": min(vals) if vals else None,
        "max": max(vals) if vals else None,
    }


def build_hmi_layout(tags: list[dict]) -> dict:
    groups = {}
    for t in tags:
        groups.setdefault(t.get("group", "기타"), []).append(t)
    sections = []
    for g, items in groups.items():
        kpis = [t["name"] for t in items[:3]]
        trends = [t["name"] for t in items]
        sections.append({
            "section": g,
            "widgets": [
                {"type": "KPI 카드", "items": kpis},
                {"type": "트렌드 차트", "items": trends},
                {"type": "상태 표시등", "items": [t["name"] for t in items]},
            ],
            "alarm_panel": True,
        })
    return {
        "screen_title": "플랜트 통합 관제 HMI",
        "sections": sections,
        "global_widgets": [
            {"type": "알람 요약 배너", "items": ["HIGH/MEDIUM/LOW 카운트"]},
            {"type": "이벤트 타임라인", "items": ["최근 이상징후"]},
            {"type": "운전모드/통신상태", "items": ["SCADA 통신", "제어모드"]},
        ],
    }


def run(input_path: str, out_dir: str) -> dict:
    d = json.loads(Path(input_path).read_text(encoding="utf-8"))
    tags = d["tags"]
    analyses = [detect_anomalies(t) for t in tags]
    layout = build_hmi_layout(tags)
    # flatten alarms
    all_alerts = []
    for a in analyses:
        for al in a["alerts"]:
            all_alerts.append({"tag": a["tag"], "name": a["name"], "group": a["group"], **al})
    all_alerts.sort(key=lambda x: (-SEV_ORDER.get(x["severity"], 0), x["tag"], x["ts"]))
    danger = sum(1 for a in analyses if a["status"] == "위험")
    warn = sum(1 for a in analyses if a["status"] == "주의")
    result = {
        "plant": d.get("plant", ""),
        "date": d.get("date", ""),
        "layout": layout,
        "tag_results": analyses,
        "alarms": all_alerts,
        "summary_ko": f"태그 {len(analyses)}개 분석: 위험 {danger}건, 주의 {warn}건, 알람 {len(all_alerts)}건. HMI 섹션 {len(layout['sections'])}개 제안.",
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    # report
    sec_html = "".join(
        f"<h3>{s['section']}</h3><ul>" + "".join(f"<li><b>{w['type']}</b>: {', '.join(w['items'])}</li>" for w in s["widgets"]) + "</ul>"
        for s in layout["sections"]
    )
    alarm_rows = "".join(
        f"<tr><td>{a['severity']}</td><td>{a['group']}</td><td>{a['name']}({a['tag']})</td><td>{a['ts']}</td><td>{a['type']}</td><td>{a['detail']}</td></tr>"
        for a in all_alerts
    ) or "<tr><td colspan=6>알람 없음</td></tr>"
    tag_rows = "".join(
        f"<tr><td>{t['group']}</td><td>{t['name']}</td><td>{t['last']}{t['unit']}</td><td>{t['status']}</td><td>{len(t['alerts'])}</td></tr>"
        for t in analyses
    )
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-013 SCADA HMI</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:8px 0}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}.pill{{display:inline-block;padding:2px 8px;border-radius:10px;background:#eef}}</style></head>
<body><h1>AX-013 · SCADA HMI 설계 + AI 이상징후 탐지</h1>
<p>{result['plant']} / {result['date']}</p><p>{result['summary_ko']}</p>
<h2>HMI 화면 구성안</h2>{sec_html}
<h2>태그 상태</h2><table><thead><tr><th>그룹</th><th>태그</th><th>최신값</th><th>상태</th><th>알람수</th></tr></thead><tbody>{tag_rows}</tbody></table>
<h2>이상 알람</h2><table><thead><tr><th>심각도</th><th>그룹</th><th>태그</th><th>시각</th><th>유형</th><th>상세</th></tr></thead><tbody>{alarm_rows}</tbody></table>
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    md = [f"# AX-013 SCADA HMI/이상징후 리포트", "", f"- 플랜트: {result['plant']}", f"- 요약: {result['summary_ko']}", "", "## HMI 섹션"]
    for s in layout["sections"]:
        md.append(f"- {s['section']}: " + "; ".join(f"{w['type']}({', '.join(w['items'])})" for w in s['widgets']))
    md += ["", "## 알람", "| 심각도 | 태그 | 시각 | 유형 | 상세 |", "|---|---|---|---|---|"]
    for a in all_alerts:
        md.append(f"| {a['severity']} | {a['name']} | {a['ts']} | {a['type']} | {a['detail']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
