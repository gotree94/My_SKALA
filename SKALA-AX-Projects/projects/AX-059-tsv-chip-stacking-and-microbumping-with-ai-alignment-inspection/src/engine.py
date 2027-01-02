from __future__ import annotations
import json
from pathlib import Path


def check(b: dict, dx_max: float, r_max: float) -> dict:
    dx = float(b.get("offset_um", 0))
    r = float(b.get("resistance_mohm", 0))
    reasons = []
    if abs(dx) > dx_max:
        reasons.append(f"정렬오차 {dx}μm > {dx_max}μm")
    if b.get("open", False):
        reasons.append("개방(Open)")
    elif r > r_max:
        reasons.append(f"접촉저항 {r}mΩ > {r_max}mΩ")
    return {
        "bump": b.get("id"), "stack": b.get("stack", ""),
        "offset_um": dx, "resistance_mohm": r,
        "defects": reasons, "status": "합격" if not reasons else "불합격",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    dx_max = float(data.get("offset_limit_um", 3.0))
    r_max = float(data.get("resistance_limit_mohm", 50.0))
    bumps = [check(b, dx_max, r_max) for b in data.get("bumps", [])]
    good = sum(1 for x in bumps if x["status"] == "합격")
    result = {
        "package": data.get("package", ""), "bump_count": len(bumps),
        "pass_count": good, "yield_pct": round(good / len(bumps) * 100, 1) if bumps else 0.0,
        "bumps": bumps,
        "summary_ko": f"{data.get('package','')} TSV·마이크로범프 검사: {len(bumps)}범프 중 합격 {good}(수율 {good/len(bumps)*100:.1f}%), 불량 {len(bumps)-good}건.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{x['bump']}</td><td>{x['stack']}</td><td>{x['offset_um']}μm</td><td>{x['resistance_mohm']}mΩ</td><td>{', '.join(x['defects']) or '-'}</td><td>{x['status']}</td></tr>"
        for x in bumps
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-059 TSV 정렬검사</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-059 · TSV 칩적층·마이크로범프 정렬검사</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>범프</th><th>적층</th><th>오프셋</th><th>저항</th><th>불량사유</th><th>판정</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-059 TSV 정렬검사 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 범프 | 적층 | 오프셋(μm) | 저항(mΩ) | 불량사유 | 판정 |", "|---|---|---:|---:|---|---|"]
    for x in bumps:
        md.append(f"| {x['bump']} | {x['stack']} | {x['offset_um']} | {x['resistance_mohm']} | {', '.join(x['defects']) or '-'} | {x['status']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
