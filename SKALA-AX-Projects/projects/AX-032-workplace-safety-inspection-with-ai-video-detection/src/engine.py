from __future__ import annotations
import json
from pathlib import Path

CRITERIA = {
    "helmet": {"label": "안전모 착용", "weight": 3, "action": "전 작업자 안전모 착용 지도 및 출입 통제"},
    "vest": {"label": "안전조끼/형광복 착용", "weight": 2, "action": "형광 안전조끼 지급·착용 확인"},
    "guardrail": {"label": "안전난간/추락방호", "weight": 3, "action": "난간·발끝막이판 설치, 추락방호망 보강"},
    "housekeeping": {"label": "정리정돈/통로 확보", "weight": 2, "action": "자재 적치 정리 및 대피통로 확보"},
    "extinguisher": {"label": "소화기/화재설비 비치", "weight": 2, "action": "소화기 점검·보충 및 유효기간 확인"},
    "electrical": {"label": "전기설비/배선 안전", "weight": 3, "action": "누전차단기·접지·피복 손상 점검"},
    "signage": {"label": "안전표지/경고 signage", "weight": 1, "action": "안전표지 부착 및 노후 표지 교체"},
    "ppe_gloves": {"label": "보호장갑/보호구 착용", "weight": 1, "action": "작업별 보호구 착용 지도"},
}


def inspect(area: dict) -> dict:
    checks = area.get("checks", {})
    findings = []
    score = max_score = 0
    for key, crit in CRITERIA.items():
        if key not in checks:
            continue
        w = crit["weight"]
        max_score += w
        ok = bool(checks[key])
        if ok:
            score += w
        else:
            findings.append({
                "key": key, "label": crit["label"], "weight": w,
                "result": "부적합", "action": crit["action"],
                "deadline": "즉시" if w >= 3 else "3일 이내",
            })
    rate = (score / max_score * 100) if max_score else 0.0
    if rate >= 90 and not findings:
        grade, verdict = "우수", "적합"
    elif rate >= 70:
        grade, verdict = "보통", "조건부 적합"
    else:
        grade, verdict = "불량", "시정 필요"
    return {
        "area_id": area.get("id"), "area": area.get("name"),
        "checked_items": len([k for k in CRITERIA if k in checks]),
        "score": score, "max_score": max_score, "compliance_rate": round(rate, 1),
        "grade": grade, "verdict": verdict,
        "findings": findings,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    areas = [inspect(a) for a in data.get("areas", [])]
    areas.sort(key=lambda a: (a["compliance_rate"], a["area_id"]))
    total_max = sum(a["max_score"] for a in areas)
    total_score = sum(a["score"] for a in areas)
    overall_rate = round((total_score / total_max * 100), 1) if total_max else 0.0
    findings = [f for a in areas for f in a["findings"]]
    result = {
        "site": data.get("site", ""), "date": data.get("date", ""), "inspector": data.get("inspector", ""),
        "area_count": len(areas), "finding_count": len(findings),
        "overall_rate": overall_rate,
        "areas": areas,
        "summary_ko": f"{data.get('site','')} 안전점검: {len(areas)}개 구역 적합률 {overall_rate}%, 부적합 {len(findings)}건. 최저 구역: {areas[0]['area']}({areas[0]['compliance_rate']}%, {areas[0]['verdict']}).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{a['area_id']}</td><td>{a['area']}</td><td>{a['score']}/{a['max_score']}</td><td>{a['compliance_rate']}%</td><td>{a['grade']}</td><td>{a['verdict']}</td><td>{len(a['findings'])}</td></tr>"
        for a in areas
    )
    finding_rows = "".join(
        f"<tr><td>{a['area']}</td><td>{f['label']}</td><td>{f['weight']}</td><td>{f['deadline']}</td><td>{f['action']}</td></tr>"
        for a in areas for f in a["findings"]
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-032 사업장 안전점검</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin-bottom:18px}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-032 · 사업장 안전 점검 리포트</h1><p>{result['summary_ko']}</p>
<h2>구역별 적합률</h2><table><thead><tr><th>ID</th><th>구역</th><th>점수</th><th>적합률</th><th>등급</th><th>판정</th><th>부적합</th></tr></thead><tbody>{rows}</tbody></table>
<h2>시정조치 목록</h2><table><thead><tr><th>구역</th><th>항목</th><th>가중치</th><th>기한</th><th>조치</th></tr></thead><tbody>{finding_rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-032 사업장 안전 점검 리포트", "", f"- 현장: {result['site']}", f"- 요약: {result['summary_ko']}", "", "| ID | 구역 | 점수 | 적합률 | 등급 | 판정 | 부적합 |", "|---|---|---|---:|---|---|---:|"]
    for a in areas:
        md.append(f"| {a['area_id']} | {a['area']} | {a['score']}/{a['max_score']} | {a['compliance_rate']}% | {a['grade']} | {a['verdict']} | {len(a['findings'])} |")
    md += ["", "## 시정조치", "", "| 구역 | 항목 | 기한 | 조치 |", "|---|---|---|---|"]
    for a in areas:
        for f in a["findings"]:
            md.append(f"| {a['area']} | {f['label']} | {f['deadline']} | {f['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
