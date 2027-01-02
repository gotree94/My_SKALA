from __future__ import annotations
import json
from pathlib import Path


def check(t: dict) -> dict:
    measured = float(t["measured"])
    ref = float(t["reference"])
    tol_pct = float(t.get("tol_pct", 5.0))
    tol_abs = float(t.get("tol_abs", 0.0))
    diff = measured - ref
    dev_pct = (abs(diff) / ref * 100) if ref else abs(diff)
    ok = (dev_pct <= tol_pct) or (tol_abs > 0 and abs(diff) <= tol_abs)
    status = "합격" if ok else "불합격"
    if not ok:
        note = "기준 초과 - 재시험 및 원인 점검(접속/설정/계측기 교정)"
    elif dev_pct >= tol_pct * 0.7:
        note = "기준 근접 - 추세 모니터링 권고"
    else:
        note = "정상"
    return {
        "id": t.get("id"), "equipment": t.get("equipment"), "item": t["item"],
        "unit": t.get("unit", ""), "reference": ref, "measured": measured,
        "diff": round(diff, 4), "dev_pct": round(dev_pct, 2),
        "tol_pct": tol_pct, "status": status, "note": note,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    checks = [check(t) for t in data.get("tests", [])]
    fails = [c for c in checks if c["status"] == "불합격"]
    near = [c for c in checks if "근접" in c["note"]]
    passed = len(checks) - len(fails)
    verdict = "최종 합격" if not fails else "보완 후 재시험"
    result = {
        "project": data.get("project", ""), "date": data.get("date", ""),
        "test_count": len(checks), "pass_count": passed, "fail_count": len(fails),
        "near_limit_count": len(near), "verdict": verdict,
        "checks": checks,
        "summary_ko": f"{data.get('project','')} 시운전: {len(checks)}항목 중 합격 {passed}, 불합격 {len(fails)}, 기준근접 {len(near)}. 최종판정: {verdict}.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{c['id']}</td><td>{c['equipment']}</td><td>{c['item']}</td><td>{c['reference']}</td><td>{c['measured']} {c['unit']}</td><td>{c['dev_pct']}%</td><td>±{c['tol_pct']}%</td><td>{c['status']}</td><td>{c['note']}</td></tr>"
        for c in checks
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-040 시운전 진단</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-040 · 전력설비 커미셔닝 시운전 확인서</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>ID</th><th>설비</th><th>항목</th><th>기준</th><th>측정</th><th>편차</th><th>허용</th><th>판정</th><th>비고</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-040 전력설비 시운전 확인서", "", f"- 프로젝트: {result['project']}", f"- 요약: {result['summary_ko']}", "", "| ID | 설비 | 항목 | 기준 | 측정 | 편차% | 허용% | 판정 |", "|---|---|---|---:|---:|---:|---:|---|"]
    for c in checks:
        md.append(f"| {c['id']} | {c['equipment']} | {c['item']} | {c['reference']} | {c['measured']} | {c['dev_pct']} | ±{c['tol_pct']} | {c['status']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
