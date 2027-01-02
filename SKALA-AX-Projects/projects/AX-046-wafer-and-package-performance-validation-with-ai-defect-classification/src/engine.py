from __future__ import annotations
import json
from pathlib import Path


def classify(d: dict) -> dict:
    reasons = []
    if d.get("open_net", 0) > 0:
        reasons.append("개방(Open)")
    if d.get("short_net", 0) > 0:
        reasons.append("단락(Short)")
    if float(d.get("leakage_ua", 0)) > float(d.get("leakage_limit_ua", 10)):
        reasons.append("누설전류 초과")
    if float(d.get("delay_ns", 0)) > float(d.get("delay_limit_ns", 20)):
        reasons.append("지연 초과")
    if not reasons and d.get("func_pass", True):
        kind, grade = "정상", "A"
    elif reasons:
        kind = reasons[0]
        grade = "B" if len(reasons) == 1 else "C"
    else:
        kind, grade = "파라미터 불량", "B"
    return {
        "die": d.get("die"), "wafer": d.get("wafer", ""),
        "defect": kind, "grade": grade, "reasons": reasons,
        "pass": grade == "A",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    dies = [classify(d) for d in data.get("dies", [])]
    n = len(dies)
    good = sum(1 for x in dies if x["pass"])
    dist = {}
    for x in dies:
        dist[x["defect"]] = dist.get(x["defect"], 0) + 1
    top_defect = max((k for k in dist if k != "정상"), key=lambda k: dist[k], default=None)
    by_wafer = {}
    for x in dies:
        w = by_wafer.setdefault(x["wafer"], {"total": 0, "good": 0})
        w["total"] += 1
        w["good"] += 1 if x["pass"] else 0
    wafers = [{"wafer": k, "total": v["total"], "good": v["good"],
               "yield_pct": round(v["good"] / v["total"] * 100, 1)} for k, v in sorted(by_wafer.items())]
    result = {
        "lot": data.get("lot", ""), "die_count": n, "pass_count": good,
        "yield_pct": round(good / n * 100, 1) if n else 0.0,
        "defect_distribution": dist, "top_defect": top_defect,
        "wafers": wafers, "dies": dies,
        "summary_ko": f"{data.get('lot','')} 웨이퍼·패키지 검증: {n}다이 중 합격 {good}(수율 {good/n*100:.1f}%), 주요결함 {top_defect or '없음'}.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{x['die']}</td><td>{x['wafer']}</td><td>{x['defect']}</td><td>{x['grade']}</td><td>{', '.join(x['reasons']) or '-'}</td></tr>"
        for x in dies
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-046 결함분류</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-046 · 웨이퍼·패키지 결함분류</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>다이</th><th>웨이퍼</th><th>결함유형</th><th>등급</th><th>사유</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-046 결함분류 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 결함유형 | 건수 |", "|---|---:|"]
    for k, v in sorted(dist.items(), key=lambda kv: -kv[1]):
        md.append(f"| {k} | {v} |")
    md += ["", "| 웨이퍼 | 총수 | 합격 | 수율 |", "|---|---:|---:|---:|"]
    for w in wafers:
        md.append(f"| {w['wafer']} | {w['total']} | {w['good']} | {w['yield_pct']}% |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
