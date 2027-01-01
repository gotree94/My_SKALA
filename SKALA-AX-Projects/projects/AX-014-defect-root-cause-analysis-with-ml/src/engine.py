from __future__ import annotations
import json
from pathlib import Path
from collections import defaultdict


def _rate(records):
    n = len(records)
    d = sum(1 for r in records if r.get("result") == "defect")
    return {"count": n, "defects": d, "defect_rate_pct": round(d * 100 / n, 2) if n else 0.0}


def _by_dim(rows, key):
    buckets = defaultdict(list)
    for r in rows:
        buckets[r.get(key, "UNKNOWN")].append(r)
    out = []
    for k, recs in buckets.items():
        item = {"dimension": key, "value": k, **_rate(recs)}
        out.append(item)
    out.sort(key=lambda x: (-x["defect_rate_pct"], -x["defects"]))
    return out


def _param_insights(rows, params):
    insights = []
    defects = [r for r in rows if r.get("result") == "defect"]
    oks = [r for r in rows if r.get("result") == "ok"]
    for p in params:
        dv = [float(r[p]) for r in defects if p in r]
        ov = [float(r[p]) for r in oks if p in r]
        if not dv or not ov:
            continue
        d_avg = sum(dv) / len(dv)
        o_avg = sum(ov) / len(ov)
        diff = d_avg - o_avg
        # simple threshold suggestion: midpoint
        threshold = round((d_avg + o_avg) / 2, 3)
        direction = "높음" if diff > 0 else "낮음"
        # how many defects fall on risky side
        if diff > 0:
            hit = sum(1 for v in dv if v >= threshold)
        else:
            hit = sum(1 for v in dv if v <= threshold)
        coverage = round(hit * 100 / len(dv), 1)
        insights.append({
            "param": p,
            "defect_avg": round(d_avg, 3),
            "ok_avg": round(o_avg, 3),
            "diff": round(diff, 3),
            "risk_direction": direction,
            "suggested_threshold": threshold,
            "defect_coverage_pct": coverage,
        })
    insights.sort(key=lambda x: (-abs(x["diff"]), -x["defect_coverage_pct"]))
    return insights


def run(input_path: str, out_dir: str) -> dict:
    d = json.loads(Path(input_path).read_text(encoding="utf-8"))
    rows = d["logs"]
    total = _rate(rows)
    by_machine = _by_dim(rows, "machine")
    by_shift = _by_dim(rows, "shift")
    by_product = _by_dim(rows, "product")
    by_defect = _by_dim([r for r in rows if r.get("result") == "defect"], "defect_type")

    params = d.get("parameters", ["temperature", "pressure", "speed"])
    param_insights = _param_insights(rows, params)

    # cause candidates
    causes = []
    if by_machine:
        top = by_machine[0]
        if top["defect_rate_pct"] > total["defect_rate_pct"]:
            causes.append({"cause": f"설비 {top['value']} 불량률 높음", "evidence": f"{top['defect_rate_pct']}% ({top['defects']}/{top['count']})", "priority": "HIGH", "action": f"{top['value']} 설비 점검/정비 및 조건 재확인"})
    if by_shift:
        top = by_shift[0]
        if top["defect_rate_pct"] > total["defect_rate_pct"] * 1.2:
            causes.append({"cause": f"{top['value']} 근무조 불량 집중", "evidence": f"{top['defect_rate_pct']}%", "priority": "MEDIUM", "action": "작업표준/교육/인계 프로세스 점검"})
    for p in param_insights[:2]:
        if p["defect_coverage_pct"] >= 50:
            causes.append({"cause": f"{p['param']} {p['risk_direction']} 구간 위험", "evidence": f"불량평균 {p['defect_avg']} vs 정상 {p['ok_avg']}, 커버리지 {p['defect_coverage_pct']}%", "priority": "HIGH", "action": f"{p['param']} {('상한' if p['risk_direction']=='높음' else '하한')} {p['suggested_threshold']} 기준 관리"})
    if not causes:
        causes.append({"cause": "뚜렷한 단일 원인 미식별", "evidence": "추가 데이터 필요", "priority": "LOW", "action": "샘플 확대 및 추가 센서/검사항목 로그 수집"})

    result = {
        "factory": d.get("factory", ""),
        "period": d.get("period", ""),
        "total": total,
        "by_machine": by_machine,
        "by_shift": by_shift,
        "by_product": by_product,
        "by_defect_type": by_defect,
        "parameter_insights": param_insights,
        "cause_candidates": causes,
        "summary_ko": f"총 {total['count']}건 중 불량 {total['defects']}건({total['defect_rate_pct']}%). 주요 후보: {causes[0]['cause']}.",
    }

    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    def tbl(rows, cols):
        head = "".join(f"<th>{c}</th>" for c in cols)
        body = ""
        for r in rows:
            body += "<tr>" + "".join(f"<td>{r.get(c,'')}</td>" for c in cols) + "</tr>"
        return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"

    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-014 불량원인 분석</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:8px 0}}th,td{{border:1px solid #d9e2ec;padding:7px;font-size:13px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-014 · 임시로그 기반 불량원인 분석</h1>
<p>{result['factory']} / {result['period']}</p><p>{result['summary_ko']}</p>
<h2>설비별</h2>{tbl(by_machine,['value','count','defects','defect_rate_pct'])}
<h2>근무조별</h2>{tbl(by_shift,['value','count','defects','defect_rate_pct'])}
<h2>파라미터 인사이트</h2>{tbl(param_insights,['param','defect_avg','ok_avg','risk_direction','suggested_threshold','defect_coverage_pct'])}
<h2>원인 후보/조치</h2>{tbl(causes,['priority','cause','evidence','action'])}
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")

    md = [f"# AX-014 불량원인 분석 리포트", "", f"- 공장: {result['factory']}", f"- 기간: {result['period']}", f"- 요약: {result['summary_ko']}", "", "## 설비별 불량률", "| 설비 | 건수 | 불량 | 불량률(%) |", "|---|---:|---:|---:|"]
    for r in by_machine: md.append(f"| {r['value']} | {r['count']} | {r['defects']} | {r['defect_rate_pct']} |")
    md += ["", "## 원인 후보", "| 우선순위 | 원인 | 근거 | 조치 |", "|---|---|---|---|"]
    for c in causes: md.append(f"| {c['priority']} | {c['cause']} | {c['evidence']} | {c['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
