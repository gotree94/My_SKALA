from __future__ import annotations
import json, math
from pathlib import Path


def inspect(u: dict, dx_max: float, dy_max: float, theta_max: float) -> dict:
    dx = float(u.get("dx_um", 0))
    dy = float(u.get("dy_um", 0))
    theta = float(u.get("theta_deg", 0))
    defects = []
    if u.get("bridge_count", 0) > 0:
        defects.append("브릿지")
    if u.get("open_count", 0) > 0:
        defects.append("단선")
    if u.get("void_count", 0) > 0:
        defects.append("보이드")
    align_bad = abs(dx) > dx_max or abs(dy) > dy_max or abs(theta) > theta_max
    if align_bad:
        defects.append("정렬오차")
    ok = not defects
    return {
        "unit": u.get("id"), "layer": u.get("layer", ""),
        "dx_um": dx, "dy_um": dy, "theta_deg": theta,
        "defects": defects, "status": "합격" if ok else "불합격",
        "action": "통과" if ok else "리워크/재정렬 및 검사 재수행",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    dx_max = float(data.get("dx_limit_um", 2.0))
    dy_max = float(data.get("dy_limit_um", 2.0))
    theta_max = float(data.get("theta_limit_deg", 0.05))
    units = [inspect(u, dx_max, dy_max, theta_max) for u in data.get("units", [])]
    good = sum(1 for x in units if x["status"] == "합격")
    dist = {}
    for x in units:
        for d in x["defects"]:
            dist[d] = dist.get(d, 0) + 1
    result = {
        "lot": data.get("lot", ""), "unit_count": len(units), "pass_count": good,
        "yield_pct": round(good / len(units) * 100, 1) if units else 0.0,
        "defect_distribution": dist, "units": units,
        "summary_ko": f"{data.get('lot','')} RDL·적층 비전검사: {len(units)}개 중 합격 {good}(수율 {good/len(units)*100:.1f}%), 주요결함 {max(dist, key=dist.get) if dist else '없음'}.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{x['unit']}</td><td>{x['layer']}</td><td>{x['dx_um']}</td><td>{x['dy_um']}</td><td>{x['theta_deg']}</td><td>{', '.join(x['defects']) or '-'}</td><td>{x['status']}</td></tr>"
        for x in units
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-058 RDL 비전검사</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-058 · 웨이퍼 레벨 RDL·적층 비전검사</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>유닛</th><th>레이어</th><th>Δx(μm)</th><th>Δy(μm)</th><th>θ(°)</th><th>결함</th><th>판정</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-058 RDL 비전검사 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 유닛 | 레이어 | Δx | Δy | θ | 결함 | 판정 |", "|---|---|---:|---:|---:|---|---|"]
    for x in units:
        md.append(f"| {x['unit']} | {x['layer']} | {x['dx_um']} | {x['dy_um']} | {x['theta_deg']} | {', '.join(x['defects']) or '-'} | {x['status']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
