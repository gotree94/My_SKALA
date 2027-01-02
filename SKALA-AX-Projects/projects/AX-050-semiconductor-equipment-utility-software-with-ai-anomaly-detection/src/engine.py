from __future__ import annotations
import json
from pathlib import Path


def check(u: dict) -> dict:
    val = float(u["value"])
    lo = float(u.get("min", -1e9))
    hi = float(u.get("max", 1e9))
    base_v = u.get("nominal")
    dev_pct = (abs(val - float(base_v)) / float(base_v) * 100) if base_v else 0.0
    dev_thr = float(u.get("dev_limit_pct", 10.0))
    reasons = []
    if val < lo:
        reasons.append(f"하한 미달({val} < {lo})")
    if val > hi:
        reasons.append(f"상한 초과({val} > {hi})")
    if dev_pct > dev_thr:
        reasons.append(f"공칭 대비 편차 {dev_pct:.1f}% > {dev_thr}%")
    if not reasons:
        status, severity = "정상", 0
    elif val < lo or val > hi:
        status, severity = "긴급", 2
    else:
        status, severity = "주의", 1
    return {
        "utility": u.get("id"), "type": u.get("type", ""), "unit": u.get("unit", ""),
        "value": val, "min": lo if lo > -1e8 else None, "max": hi if hi < 1e8 else None,
        "dev_pct": round(dev_pct, 1), "status": status, "severity": severity, "reasons": reasons,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    items = [check(u) for u in data.get("utilities", [])]
    items.sort(key=lambda x: (-x["severity"], -x["dev_pct"]))
    anomalies = [x for x in items if x["status"] != "정상"]
    result = {
        "fab": data.get("fab", ""), "utility_count": len(items),
        "anomaly_count": len(anomalies), "utilities": items,
        "summary_ko": f"{data.get('fab','')} 유틸리티 이상탐지: {len(items)}개 중 이상 {len(anomalies)}건" +
                      ("(최우선: " + anomalies[0]["utility"] + " " + anomalies[0]["status"] + ")" if anomalies else "(전체 정상)") + ".",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{x['utility']}</td><td>{x['type']}</td><td>{x['value']} {x['unit']}</td><td>{x['dev_pct']}%</td><td>{x['status']}</td><td>{', '.join(x['reasons']) or '-'}</td></tr>"
        for x in items
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-050 유틸리티 이상탐지</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-050 · 반도체 유틸리티 이상탐지</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>유틸리티</th><th>유형</th><th>계측값</th><th>편차</th><th>상태</th><th>사유</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-050 유틸리티 이상탐지 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 우선순위 | 유틸리티 | 유형 | 계측값 | 편차% | 상태 | 사유 |", "|---|---|---|---:|---:|---|---|"]
    for i, x in enumerate(items, 1):
        md.append(f"| {i} | {x['utility']} | {x['type']} | {x['value']} {x['unit']} | {x['dev_pct']} | {x['status']} | {', '.join(x['reasons']) or '-'} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
