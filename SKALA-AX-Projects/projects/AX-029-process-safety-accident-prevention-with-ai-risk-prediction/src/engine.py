from __future__ import annotations
import json
from pathlib import Path


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def level_from_score(score: float):
    if score >= 75:
        return "긴급", "즉시 운전중단/비상대응"
    if score >= 50:
        return "경고", "부하감축 및 현장점검"
    if score >= 25:
        return "주의", "모니터링 강화/원인점검"
    return "정상", "정상 운전 유지"


def predict_accident(signals: dict) -> str:
    t = signals.get("temperature_c", 0)
    t_hi = signals.get("temp_limit_c", 999)
    p = signals.get("pressure_bar", 0)
    p_hi = signals.get("pressure_limit_bar", 999)
    gas = signals.get("gas_leak_ppm", 0)
    flow = signals.get("flow_ratio", 1.0)  # 1.0 normal
    vib = signals.get("vibration_mm_s", 0)
    level = signals.get("level_pct", 50)
    if gas >= 100 or (gas >= 20 and t > t_hi * 0.9):
        return "가스 누출/화재·폭발"
    if p > p_hi * 1.05 or (p > p_hi * 0.9 and t > t_hi * 0.9):
        return "과압 파열/폭발"
    if t > t_hi * 1.05:
        return "폭주반응/화재"
    if flow < 0.3 and t > t_hi * 0.8:
        return "냉각실패/열폭주"
    if level >= 95 or level <= 5:
        return "탱크 오버플로/드레인 이상"
    if vib >= 10:
        return "회전체 파손/누출"
    if signals.get("score", 0) >= 25:
        return "공정 이상(복합)"
    return "없음"


def eval_scenario(s: dict) -> dict:
    t = float(s.get("temperature_c", 0))
    p = float(s.get("pressure_bar", 0))
    gas = float(s.get("gas_leak_ppm", 0))
    vib = float(s.get("vibration_mm_s", 0))
    level_pct = float(s.get("level_pct", 50))
    flow = float(s.get("flow_ratio", 1.0))
    t_lim = float(s.get("temp_limit_c", 100))
    p_lim = float(s.get("pressure_limit_bar", 10))
    gas_lim = float(s.get("gas_limit_ppm", 25))
    vib_lim = float(s.get("vibration_limit_mm_s", 7.1))

    reasons = []
    score = 0.0

    def add(cond, pts, reason):
        nonlocal score
        if cond:
            score += pts
            reasons.append(reason)

    t_ratio = t / t_lim if t_lim else 0
    p_ratio = p / p_lim if p_lim else 0
    gas_ratio = gas / gas_lim if gas_lim else 0
    vib_ratio = vib / vib_lim if vib_lim else 0

    add(t_ratio >= 1.1, 35, f"온도 상한 초과({t}C/{t_lim}C)")
    add(1.0 <= t_ratio < 1.1, 22, f"온도 상한 근접/초과({t}C/{t_lim}C)")
    add(0.9 <= t_ratio < 1.0, 10, f"온도 상승 주의({t}C/{t_lim}C)")

    add(p_ratio >= 1.1, 35, f"압력 상한 초과({p}bar/{p_lim}bar)")
    add(1.0 <= p_ratio < 1.1, 22, f"압력 상한 근접/초과({p}bar/{p_lim}bar)")
    add(0.9 <= p_ratio < 1.0, 10, f"압력 상승 주의({p}bar/{p_lim}bar)")

    add(gas_ratio >= 2.0, 55, f"가스 누출 심각({gas}ppm/{gas_lim}ppm)")
    add(1.0 <= gas_ratio < 2.0, 30, f"가스 누출 감지({gas}ppm/{gas_lim}ppm)")
    add(0.4 <= gas_ratio < 1.0, 10, f"가스 미량 감지({gas}ppm/{gas_lim}ppm)")

    add(vib_ratio >= 1.5, 15, f"진동 위험({vib}/{vib_lim}mm/s)")
    add(1.0 <= vib_ratio < 1.5, 8, f"진동 주의({vib}/{vib_lim}mm/s)")

    add(flow < 0.3, 12, f"유량 저하({flow*100:.0f}%)")
    add(flow > 1.3, 8, f"유량 과다({flow*100:.0f}%)")
    add(level_pct >= 95, 12, f"레벨 상한 위험({level_pct}%)")
    add(level_pct <= 5, 12, f"레벨 하한 위험({level_pct}%)")

    # compound risks
    add(t_ratio >= 0.9 and p_ratio >= 0.9, 10, "온도-압력 동시 상승(복합위험)")
    add(gas_ratio >= 1.0 and t_ratio >= 0.9, 10, "가스누출+고온(발화위험)")
    add(flow < 0.3 and t_ratio >= 0.9, 10, "냉각유량 부족+고온(열폭주 위험)")

    score = clamp(score, 0, 100)
    risk_level, action = level_from_score(score)
    signals = dict(s)
    signals["score"] = score
    accident = predict_accident(signals)

    actions = [action]
    if gas_ratio >= 1.0:
        actions.append("누출원 차단/환기 및 가스감지기 경보 확인")
    if p_ratio >= 1.0:
        actions.append("압력방출장치(PSV) 상태 확인 및 감압 운전")
    if t_ratio >= 1.0:
        actions.append("냉각수/열교환기 점검 및 반응기 온도 제어")
    if flow < 0.3:
        actions.append("펌프/밸브/라인 막힘 점검")
    if vib_ratio >= 1.0:
        actions.append("회전체 정렬/베어링 점검 및 정지 준비")
    # unique preserve order
    seen=set(); uniq=[]
    for a in actions:
        if a not in seen: seen.add(a); uniq.append(a)

    return {
        "id": s.get("id"),
        "unit": s.get("unit"),
        "description": s.get("description", ""),
        "risk_score": round(score, 1),
        "risk_level": risk_level,
        "predicted_accident": accident,
        "reasons": reasons,
        "recommended_actions": uniq,
        "metrics": {
            "temperature_c": t, "temp_limit_c": t_lim,
            "pressure_bar": p, "pressure_limit_bar": p_lim,
            "gas_leak_ppm": gas, "vibration_mm_s": vib, "flow_ratio": flow, "level_pct": level_pct,
        },
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    scenarios = [eval_scenario(s) for s in data.get("scenarios", [])]
    scenarios.sort(key=lambda x: (-x["risk_score"], x["id"]))
    for i, s in enumerate(scenarios, 1):
        s["rank"] = i
    urgent = sum(1 for s in scenarios if s["risk_level"] == "긴급")
    warn = sum(1 for s in scenarios if s["risk_level"] == "경고")
    result = {
        "plant": data.get("plant", ""),
        "period": data.get("period", ""),
        "count": len(scenarios),
        "urgent_count": urgent,
        "warning_count": warn,
        "scenarios": scenarios,
        "summary_ko": f"{data.get('plant','')} 공정 위험예측: {len(scenarios)}건 중 긴급 {urgent}건, 경고 {warn}건. 최우선: {scenarios[0]['unit']}({scenarios[0]['risk_level']}, {scenarios[0]['risk_score']}점, {scenarios[0]['predicted_accident']}).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{s['rank']}</td><td>{s['id']}</td><td>{s['unit']}</td><td>{s['risk_score']}</td><td>{s['risk_level']}</td><td>{s['predicted_accident']}</td><td>{'; '.join(s['reasons'][:3])}</td><td>{'; '.join(s['recommended_actions'][:3])}</td></tr>"
        for s in scenarios
    )
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-029 공정안전 위험예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px;font-size:13px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-029 · 프로세스 안전 위험예측</h1>
<p>{result['summary_ko']}</p>
<table><thead><tr><th>순위</th><th>ID</th><th>설비/유닛</th><th>점수</th><th>등급</th><th>예상 사고유형</th><th>주요 원인</th><th>권고 조치</th></tr></thead><tbody>{rows}</tbody></table>
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    md = [f"# AX-029 프로세스 안전 위험예측 리포트", "", f"- 플랜트: {result['plant']}", f"- 요약: {result['summary_ko']}", "", "| 순위 | ID | 유닛 | 점수 | 등급 | 예상 사고유형 | 주요 원인 |", "|---:|---|---|---:|---|---|---|"]
    for s in scenarios:
        md.append(f"| {s['rank']} | {s['id']} | {s['unit']} | {s['risk_score']} | {s['risk_level']} | {s['predicted_accident']} | {'; '.join(s['reasons'][:3])} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
