from __future__ import annotations
import json
from pathlib import Path


def predict(m: dict, threshold: float) -> dict:
    # 코드/변경/품질 지표 가중 합산 -> 결함 발생 확률(0~1)
    raw = (
        0.18 * min(m.get("size_kloc", 0) / 6.0, 1.5)
        + 0.22 * min(m.get("complexity", 0) / 10.0, 1.5)
        + 0.20 * min(m.get("changes", 0) / 20.0, 1.5)
        + 0.18 * min(m.get("prior_defects", 0) / 8.0, 1.5)
        + 0.12 * (1 - min(m.get("test_coverage_pct", 0) / 100.0, 1.0))
        + 0.10 * min(m.get("review_issues", 0) / 6.0, 1.5)
    )
    prob = round(min(raw, 0.99), 3)
    grade = "고위험" if prob >= threshold else ("주의" if prob >= threshold * 0.7 else "정상")
    drivers = sorted([
        ("복잡도", m.get("complexity", 0)),
        ("변경횟수", m.get("changes", 0)),
        ("과거결함", m.get("prior_defects", 0)),
        ("리뷰이슈", m.get("review_issues", 0)),
    ], key=lambda x: -x[1])[:2]
    action = {
        "고위험": "집중 테스트/코드리뷰 강화, 릴리스 전 결함 밀도 점검",
        "주의": "회귀테스트 보강 및 변경 단위 축소",
        "정상": "현행 품질 게이트 유지",
    }[grade]
    return {
        "module": m.get("name"), "probability": prob, "grade": grade,
        "top_drivers": [d[0] for d in drivers], "action": action,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    threshold = float(data.get("threshold", 0.65))
    preds = [predict(m, threshold) for m in data.get("modules", [])]
    preds.sort(key=lambda x: -x["probability"])
    high = [p for p in preds if p["grade"] == "고위험"]
    result = {
        "project": data.get("project", ""),
        "threshold": threshold,
        "module_count": len(preds),
        "high_risk_count": len(high),
        "predictions": preds,
        "summary_ko": (
            f"{data.get('project','')} 품질/결함예측: {len(preds)}개 모듈 중 고위험 {len(high)}건"
            + (f", 최고 {preds[0]['module']}({preds[0]['probability']})" if preds else "") + "."
        ),
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = ["# AX-126 IT프로젝트 품질관리·AI 결함예측 리포트", "",
          f"- 프로젝트: {result['project']} / 임계치: {threshold}", f"- 요약: {result['summary_ko']}", "",
          "| 모듈 | 결함확률 | 등급 | 주요요인 | 품질조치 |", "|---|---:|---|---|---|"]
    for p in preds:
        md.append(f"| {p['module']} | {p['probability']} | {p['grade']} | {', '.join(p['top_drivers'])} | {p['action']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    rows = "".join(f"<tr><td>{p['module']}</td><td>{p['probability']}</td><td class=\"{p['grade']}\">{p['grade']}</td><td>{', '.join(p['top_drivers'])}</td><td>{p['action']}</td></tr>" for p in preds)
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-126 결함예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}.고위험{{color:#c62828;font-weight:700}}.주의{{color:#ef6c00;font-weight:700}}.정상{{color:#2e7d32;font-weight:700}}</style></head>
<body><h1>AX-126 IT프로젝트 품질관리·AI 결함예측</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>모듈</th><th>결함확률</th><th>등급</th><th>주요요인</th><th>품질조치</th></tr></thead><tbody>{rows}</tbody></table></body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
