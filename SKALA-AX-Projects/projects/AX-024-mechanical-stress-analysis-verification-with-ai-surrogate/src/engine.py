from __future__ import annotations
import json
from pathlib import Path
import math
import numpy as np

MATERIALS = {
    "AL6061": {"E_mpa": 69000, "yield_mpa": 240},
    "STEEL": {"E_mpa": 210000, "yield_mpa": 250},
    "ABS": {"E_mpa": 2300, "yield_mpa": 40},
}


def analytic(c: dict) -> dict:
    L = float(c["length_mm"])
    b = float(c["width_mm"])
    h = float(c["height_mm"])
    F = float(c["load_n"])
    mat = MATERIALS.get(c.get("material", "AL6061"), MATERIALS["AL6061"])
    E = mat["E_mpa"]
    y = mat["yield_mpa"]
    I = b * (h ** 3) / 12.0
    stress = 6 * F * L / (b * (h ** 2))  # MPa (N/mm2)
    defl = F * (L ** 3) / (3 * E * I)  # mm
    sf = y / stress if stress > 0 else float("inf")
    return {"stress_mpa": stress, "deflection_mm": defl, "safety_factor": sf, "E_mpa": E, "yield_mpa": y}


def _features(cases):
    X = []
    for c in cases:
        L = float(c["length_mm"]); b = float(c["width_mm"]); h = float(c["height_mm"]); F = float(c["load_n"])
        stress_term = F * L / max(b * h * h, 1e-9)
        defl_term = F * (L ** 3) / max(b * (h ** 3), 1e-9)
        X.append([1.0, stress_term, defl_term, L, b, h, F, L * L, h * h, F * L])
    return np.array(X, dtype=float)


def train_surrogate(seed=42, n=250):
    rng = np.random.default_rng(seed)
    cases = []
    for _ in range(n):
        c = {
            "length_mm": float(rng.uniform(50, 400)),
            "width_mm": float(rng.uniform(10, 80)),
            "height_mm": float(rng.uniform(5, 60)),
            "load_n": float(rng.uniform(10, 2000)),
            "material": "AL6061",
        }
        cases.append(c)
    y_stress = np.array([analytic(c)["stress_mpa"] for c in cases])
    y_defl = np.array([analytic(c)["deflection_mm"] for c in cases])
    X = _features(cases)
    # ridge for stability
    lam = 1e-6
    XtX = X.T @ X + lam * np.eye(X.shape[1])
    w_stress = np.linalg.solve(XtX, X.T @ y_stress)
    w_defl = np.linalg.solve(XtX, X.T @ y_defl)
    # training error
    pred_s = X @ w_stress
    pred_d = X @ w_defl
    err_s = float(np.mean(np.abs(pred_s - y_stress) / np.maximum(np.abs(y_stress), 1e-9)) * 100)
    err_d = float(np.mean(np.abs(pred_d - y_defl) / np.maximum(np.abs(y_defl), 1e-9)) * 100)
    return {"w_stress": w_stress, "w_defl": w_defl, "train_mape_stress_pct": err_s, "train_mape_defl_pct": err_d, "n": n}


def predict(model, case):
    X = _features([case])
    stress = float((X @ model["w_stress"])[0])
    defl = float((X @ model["w_defl"])[0])
    # deflection scales with 1/E; our surrogate trained on AL6061 baseline
    mat = MATERIALS.get(case.get("material", "AL6061"), MATERIALS["AL6061"])
    defl = defl * (MATERIALS["AL6061"]["E_mpa"] / mat["E_mpa"])
    return {"stress_mpa": stress, "deflection_mm": defl}


def run(input_path: str, out_dir: str) -> dict:
    d = json.loads(Path(input_path).read_text(encoding="utf-8"))
    model = train_surrogate(seed=42, n=300)
    rows = []
    for c in d["cases"]:
        base = analytic(c)
        pred = predict(model, c)
        # errors
        stress_err = abs(pred["stress_mpa"] - base["stress_mpa"]) / max(abs(base["stress_mpa"]), 1e-9) * 100
        defl_err = abs(pred["deflection_mm"] - base["deflection_mm"]) / max(abs(base["deflection_mm"]), 1e-9) * 100
        sf_pred = base["yield_mpa"] / pred["stress_mpa"] if pred["stress_mpa"] > 0 else float("inf")
        pass_sf = sf_pred >= float(c.get("min_safety_factor", 1.5))
        pass_err = stress_err <= 10.0 and defl_err <= 10.0
        rows.append({
            "name": c.get("name", ""),
            "material": c.get("material", "AL6061"),
            "load_n": c["load_n"],
            "LxWxH": f"{c['length_mm']}x{c['width_mm']}x{c['height_mm']}",
            "analytic_stress_mpa": round(base["stress_mpa"], 3),
            "pred_stress_mpa": round(pred["stress_mpa"], 3),
            "stress_error_pct": round(stress_err, 3),
            "analytic_deflection_mm": round(base["deflection_mm"], 4),
            "pred_deflection_mm": round(pred["deflection_mm"], 4),
            "deflection_error_pct": round(defl_err, 3),
            "safety_factor_pred": round(sf_pred, 3),
            "pass_safety": pass_sf,
            "pass_surrogate_accuracy": pass_err,
            "verdict": "PASS" if (pass_sf and pass_err) else ("WARN" if pass_err else "CHECK"),
        })
    summary = {
        "project": d.get("project", ""),
        "model": {
            "type": "polynomial-linear-regression(ridge)",
            "train_samples": model["n"],
            "train_mape_stress_pct": round(model["train_mape_stress_pct"], 4),
            "train_mape_defl_pct": round(model["train_mape_defl_pct"], 4),
        },
        "cases": rows,
        "summary_ko": f"{len(rows)}개 케이스 검증: PASS {sum(r['verdict']=='PASS' for r in rows)}건, WARN {sum(r['verdict']=='WARN' for r in rows)}건, CHECK {sum(r['verdict']=='CHECK' for r in rows)}건. (서러게이트 MAPE 응력 {model['train_mape_stress_pct']:.3f}%)",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    rows_html = "".join(
        f"<tr><td>{r['name']}</td><td>{r['material']}</td><td>{r['LxWxH']}</td><td>{r['load_n']}</td>"
        f"<td>{r['analytic_stress_mpa']}</td><td>{r['pred_stress_mpa']}</td><td>{r['stress_error_pct']}%</td>"
        f"<td>{r['analytic_deflection_mm']}</td><td>{r['pred_deflection_mm']}</td><td>{r['deflection_error_pct']}%</td>"
        f"<td>{r['safety_factor_pred']}</td><td>{r['verdict']}</td></tr>" for r in rows
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-024 응력해석 서러게이트 검증</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px;font-size:12px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-024 · AI 서러게이트 응력해석 검증</h1>
<p>{summary['project']}</p><p>{summary['summary_ko']}</p>
<p>모델: {summary['model']['type']} (학습 {summary['model']['train_samples']}샘플, MAPE 응력 {summary['model']['train_mape_stress_pct']}% / 처짐 {summary['model']['train_mape_defl_pct']}%)</p>
<table><thead><tr><th>케이스</th><th>재질</th><th>LxWxH</th><th>하중(N)</th><th>응력-해석</th><th>응력-예측</th><th>오차</th><th>처짐-해석</th><th>처짐-예측</th><th>오차</th><th>SF</th><th>판정</th></tr></thead><tbody>{rows_html}</tbody></table>
</body></html>""", encoding="utf-8")
    md = ["# AX-024 서러게이트 응력해석 검증 리포트", "", f"- 프로젝트: {summary['project']}", f"- 요약: {summary['summary_ko']}", "",
          f"- 모델: {summary['model']['type']} / 학습 {summary['model']['train_samples']}샘플 / MAPE 응력 {summary['model']['train_mape_stress_pct']}%", "",
          "| 케이스 | 재질 | 하중(N) | 응력해석 | 응력예측 | 오차(%) | 처짐해석(mm) | 처짐예측(mm) | SF | 판정 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        md.append(f"| {r['name']} | {r['material']} | {r['load_n']} | {r['analytic_stress_mpa']} | {r['pred_stress_mpa']} | {r['stress_error_pct']} | {r['analytic_deflection_mm']} | {r['pred_deflection_mm']} | {r['safety_factor_pred']} | {r['verdict']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return summary
