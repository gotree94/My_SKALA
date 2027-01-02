from __future__ import annotations
import json
from pathlib import Path


def calibrate(p: dict) -> dict:
    target = float(p["target"])
    before = float(p["before_pm"])
    after = float(p["after_pm"])
    tol = float(p.get("tol", 1.0))
    delta_before = before - target
    delta_after = after - target
    correction = -delta_after
    adjusted = round(after + correction, 4)
    ok = abs(delta_after) <= tol
    return {
        "param": p.get("name"), "unit": p.get("unit", ""),
        "target": target, "before_pm": before, "after_pm": after,
        "delta_before": round(delta_before, 4), "delta_after": round(delta_after, 4),
        "correction": round(correction, 4), "adjusted": adjusted,
        "tol": tol, "status": "승인" if ok else "교정 필요",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    rows = [calibrate(p) for p in data.get("parameters", [])]
    ok_cnt = sum(1 for r in rows if r["status"] == "승인")
    verdict = "레시피 재개 승인" if ok_cnt == len(rows) else "교정 후 재검증"
    result = {
        "equipment": data.get("equipment", ""), "pm_id": data.get("pm_id", ""),
        "param_count": len(rows), "approved_count": ok_cnt, "verdict": verdict,
        "parameters": rows,
        "summary_ko": f"{data.get('equipment','')} PM 후 레시피 교정: {len(rows)}개 파라미터 중 {ok_cnt}개 승인, 최종 {verdict}.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{r['param']}</td><td>{r['target']}</td><td>{r['before_pm']}</td><td>{r['after_pm']}</td><td>{r['delta_after']:+.3f}</td><td>{r['correction']:+.3f}</td><td>±{r['tol']}</td><td>{r['status']}</td></tr>"
        for r in rows
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-053 레시피 교정</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-053 · PM 후 레시피 교정</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>파라미터</th><th>타겟</th><th>PM전</th><th>PM후</th><th>PM후편차</th><th>보정량</th><th>허용</th><th>판정</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-053 레시피 교정 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 파라미터 | 타겟 | PM후 | 편차 | 보정량 | 허용 | 판정 |", "|---|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        md.append(f"| {r['param']} | {r['target']} | {r['after_pm']} | {r['delta_after']:+.3f} | {r['correction']:+.3f} | ±{r['tol']} | {r['status']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
