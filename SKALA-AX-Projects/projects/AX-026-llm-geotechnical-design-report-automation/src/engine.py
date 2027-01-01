from __future__ import annotations
import json, math
from pathlib import Path


def avg_n(layers, z0, z1):
    vals = []
    for ly in layers:
        top, bot = float(ly["top_m"]), float(ly["bottom_m"])
        n = ly.get("spt_n")
        if n is None:
            continue
        # overlap
        a = max(top, z0)
        b = min(bot, z1)
        if b > a:
            vals.extend([float(n)] * int(max(1, round((b - a) * 10))))
    if not vals:
        # fallback all
        for ly in layers:
            if ly.get("spt_n") is not None:
                vals.append(float(ly["spt_n"]))
    return sum(vals) / len(vals) if vals else 10.0


def classify_soil(layers):
    types = [ly.get("type", "").lower() for ly in layers]
    clay_kw = ["clay", "silt", "점토", "실트"]
    sand_kw = ["sand", "gravel", "모래", "자갈", "사질"]
    clay = sum(1 for t in types if any(k in t for k in clay_kw))
    sand = sum(1 for t in types if any(k in t for k in sand_kw))
    return "점토지반" if clay >= sand else "사질지반"


def calc(req: dict) -> dict:
    f = req["foundation"]
    B = float(f["width_m"])
    L = float(f["length_m"])
    Df = float(f["embedment_m"])
    load_kpa = float(req["loading"]["service_pressure_kpa"])
    fs_req = float(req.get("criteria", {}).get("min_fs", 3.0))
    settle_limit = float(req.get("criteria", {}).get("max_settlement_mm", 25.0))
    layers = req["ground"]["layers"]
    gw = req["ground"].get("groundwater_m", 99.0)
    gamma = float(req["ground"].get("unit_weight_kn_m3", 18.0))

    z0 = Df
    z1 = Df + max(1.5 * B, 2.0)
    n_design = avg_n(layers, z0, z1)
    soil = classify_soil(layers)

    # bearing capacity (simplified)
    if soil == "사질지반":
        phi = min(40.0, max(28.0, 27.1 + 0.3 * n_design - 0.00054 * n_design * n_design))
        phi_r = math.radians(phi)
        Nq = math.exp(math.pi * math.tan(phi_r)) * (math.tan(math.radians(45 + phi / 2)) ** 2)
        Ng = 2 * (Nq + 1) * math.tan(phi_r)
        Nc = (Nq - 1) / math.tan(phi_r) if phi > 0 else 5.7
        shape_sq = 1.3 if abs(B - L) < 0.1 else (1 + 0.3 * B / L)
        shape_sg = 0.8 if abs(B - L) < 0.1 else (1 - 0.2 * B / L)
        # groundwater correction (simple)
        gamma_eff = gamma - 10.0 if gw <= Df + B else gamma
        qult = gamma_eff * Df * Nq * shape_sq + 0.5 * gamma_eff * B * Ng * shape_sg
        method = "Meyerhof(간이, 사질토)"
    else:
        cu = max(20.0, 6.0 * n_design)  # kPa
        phi = 0.0
        Nc = 5.14
        shape = 1 + 0.2 * B / L
        qult = cu * Nc * shape + gamma * Df
        method = "Terzaghi/Meyerhof(간이, 점토)"

    qa = qult / fs_req
    # settlement (elastic, simplified)
    Es = max(3000.0, 500.0 * (n_design + 15.0))  # kPa
    mu = 0.3
    Is = 0.62  # approx for rigid rectangular
    settlement_mm = load_kpa * B * (1 - mu * mu) / Es * Is * 1000
    # bowles empirical
    qa_bowles = 10.0 * n_design  # kPa for 25mm
    if B > 1.2:
        qa_bowles = qa_bowles * ((B + 0.3) / B) ** 2
    qa_bowles = min(qa_bowles, 300.0)

    qa_recommend = min(qa, qa_bowles)
    ok_bearing = load_kpa <= qa_recommend
    ok_settle = settlement_mm <= settle_limit
    overall = "적정" if (ok_bearing and ok_settle) else "검토필요"

    actions = []
    if not ok_bearing:
        actions.append(f"지지력 부족: 기초 확대(B 증대) 또는 지반개량/말뚝기초 검토 (요구 {load_kpa} kPa > 허용 {qa_recommend:.1f} kPa)")
    if not ok_settle:
        actions.append(f"침하 초과: 기초 크기 확대, 선행압밀/지반개량 검토 (예측 {settlement_mm:.1f} mm > 허용 {settle_limit} mm)")
    if gw <= Df + B:
        actions.append("지하수위 영향 있음: 굴착 중 배수/흙막이 및 양압력 검토")
    if not actions:
        actions.append("현 조건에서 얕은기초 적용 가능. 시공 시 지반 확인시험(평판재하시험 등) 권고")

    return {
        "project": req.get("project", ""),
        "location": req.get("location", ""),
        "foundation": f,
        "soil_type": soil,
        "n_design": round(n_design, 2),
        "groundwater_m": gw,
        "method": method,
        "qult_kpa": round(qult, 1),
        "qa_calc_kpa": round(qa, 1),
        "qa_bowles_kpa": round(qa_bowles, 1),
        "qa_recommend_kpa": round(qa_recommend, 1),
        "service_pressure_kpa": load_kpa,
        "predicted_settlement_mm": round(settlement_mm, 2),
        "settlement_limit_mm": settle_limit,
        "fs_required": fs_req,
        "ok_bearing": ok_bearing,
        "ok_settlement": ok_settle,
        "overall": overall,
        "actions": actions,
        "phi_deg": round(phi, 2) if soil == "사질지반" else None,
    }


def build_report(res: dict, req: dict) -> dict:
    lines = []
    lines.append(f"본 보고서는 {res['project']} ({res['location']}) 대상의 지반조건 및 기초 설계 적정성을 예비 검토한 결과이다.")
    lines.append(f"검토 대상 기초는 폭 {res['foundation']['width_m']}m, 길이 {res['foundation']['length_m']}m, 근입깊이 {res['foundation']['embedment_m']}m의 얕은기초이며, 작용 소요접지압은 {res['service_pressure_kpa']} kPa이다.")
    lines.append("")
    lines.append("2. 지반 조건")
    lines.append(f"- 대표 지반: {res['soil_type']}, 설계 N값(근입부~하부 영향구간 평균): {res['n_design']}")
    lines.append(f"- 지하수위: GL-{res['groundwater_m']} m")
    for i, ly in enumerate(req["ground"]["layers"], 1):
        lines.append(f"- 층 {i}: {ly.get('name',ly.get('type'))} (GL-{ly['top_m']}~{ly['bottom_m']}m, SPT-N={ly.get('spt_n','-')})")
    lines.append("")
    lines.append("3. 검토 결과")
    lines.append(f"- 산정 방법: {res['method']}")
    if res.get("phi_deg") is not None:
        lines.append(f"- 추정 내부마찰각 φ = {res['phi_deg']}°")
    lines.append(f"- 극한지지력 qult = {res['qult_kpa']} kPa, 허용지지력(안전율 {res['fs_required']}) = {res['qa_calc_kpa']} kPa")
    lines.append(f"- 경험식 허용지지력(Bowles) = {res['qa_bowles_kpa']} kPa")
    lines.append(f"- 권고 허용지지력 = {res['qa_recommend_kpa']} kPa (소요접지압 {res['service_pressure_kpa']} kPa → {'만족' if res['ok_bearing'] else '불만족'})")
    lines.append(f"- 예측 침하량 = {res['predicted_settlement_mm']} mm (허용 {res['settlement_limit_mm']} mm → {'만족' if res['ok_settlement'] else '불만족'})")
    lines.append("")
    lines.append("4. 종합 판정 및 권고")
    lines.append(f"- 종합 판정: {res['overall']}")
    for a in res["actions"]:
        lines.append(f"- {a}")
    lines.append("")
    lines.append("5. 한계")
    lines.append("- 본 결과는 예비 검토용 간이 계산이며, 상세 설계 시 지반조사 결과에 따른 정밀 지지력/침하 검토 및 구조기준을 확인해야 한다.")
    narrative = "\n".join(lines)
    return {"title": f"{res['project']} 지반/기초 설계 예비 검토 보고서", "narrative": narrative}


def run(input_path: str, out_dir: str) -> dict:
    req = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    res = calc(req)
    report = build_report(res, req)
    result = {**res, "report": report}
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "report.md").write_text(f"# {report['title']}\n\n## 1. 개요\n{report['narrative']}\n", encoding="utf-8")
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-026 지반설계 보고서</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px;line-height:1.6}}table{{border-collapse:collapse}}th,td{{border:1px solid #d9e2ec;padding:6px 10px}}th{{background:#f0f4f8}}pre{{white-space:pre-wrap;background:#f8fafc;padding:12px;border:1px solid #e5e7eb}}</style></head>
<body><h1>{report['title']}</h1>
<p><b>종합판정:</b> {res['overall']} / 권고 허용지지력 {res['qa_recommend_kpa']} kPa / 예측침하 {res['predicted_settlement_mm']} mm</p>
<h2>요약 지표</h2><table><tr><th>N설계</th><th>qult(kPa)</th><th>qa권고(kPa)</th><th>소요접지압(kPa)</th><th>침하(mm)</th><th>판정</th></tr>
<tr><td>{res['n_design']}</td><td>{res['qult_kpa']}</td><td>{res['qa_recommend_kpa']}</td><td>{res['service_pressure_kpa']}</td><td>{res['predicted_settlement_mm']}</td><td>{res['overall']}</td></tr></table>
<h2>보고서(자동생성 초안)</h2><pre>{report['narrative']}</pre></body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
