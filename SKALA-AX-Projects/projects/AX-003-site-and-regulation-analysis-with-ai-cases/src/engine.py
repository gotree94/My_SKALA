"""법규 체크 및 유사 사례 비교 엔진."""

from __future__ import annotations

from .model import AnalysisResult, Case, CheckResult, ProjectInput


def _status(ok: bool) -> str:
    return "적합" if ok else "부적합"


def _check(name: str, value: float, limit: float, cmp: str, unit: str = "") -> CheckResult:
    if cmp == "le":
        ok = value <= limit + 1e-9
        msg = f"{name} {value:.2f}{unit} {'≤' if ok else '>'} 기준 {limit:.2f}{unit}"
    else:
        ok = value >= limit - 1e-9
        msg = f"{name} {value:.2f}{unit} {'≥' if ok else '<'} 기준 {limit:.2f}{unit}"
    return CheckResult(name, f"{value:.2f}{unit}", f"{limit:.2f}{unit}", _status(ok), msg)


def _case_similarity(project: ProjectInput, case: Case) -> float:
    s = project.site
    zone_bonus = 20.0 if case.zone == s.zone else 0.0
    area_gap = abs(case.area_sqm - s.area_sqm) / max(s.area_sqm, 1.0)
    area_score = max(0.0, 30.0 * (1.0 - area_gap))
    plan_cov = project.plan.building_area / s.area_sqm
    plan_far = project.plan.gross_floor_area / s.area_sqm
    cov_score = max(0.0, 25.0 * (1.0 - abs(case.coverage - plan_cov) / 0.5))
    far_score = max(0.0, 25.0 * (1.0 - abs(case.far - plan_far) / 3.0))
    return round(zone_bonus + area_score + cov_score + far_score, 1)


def analyze(project: ProjectInput) -> AnalysisResult:
    s, r, p = project.site, project.regulation, project.plan
    coverage = p.building_area / s.area_sqm
    far = p.gross_floor_area / s.area_sqm
    parking_req = (p.gross_floor_area / 100.0) * r.min_parking_per_100sqm

    checks = [
        _check("건폐율", coverage * 100, r.max_coverage * 100, "le", "%"),
        _check("용적률", far * 100, r.max_far * 100, "le", "%"),
        _check("최고높이", p.height, r.max_height, "le", "m"),
        _check("전면 이격", p.front_setback, r.front_setback, "ge", "m"),
        _check("측면 이격", p.side_setback, r.side_setback, "ge", "m"),
        _check("후면 이격", p.rear_setback, r.rear_setback, "ge", "m"),
        _check("주차 대수", float(p.parking_spaces), parking_req, "ge", "대"),
    ]

    matches = []
    for case in project.cases:
        sim = _case_similarity(project, case)
        matches.append({
            "id": case.id, "name": case.name, "zone": case.zone,
            "similarity": sim, "outcome": case.outcome, "lesson": case.lesson,
        })
    matches.sort(key=lambda x: x["similarity"], reverse=True)

    opportunities: list[str] = []
    risks: list[str] = []
    if coverage <= r.max_coverage * 0.85:
        opportunities.append("건폐율 여유가 있어 공개공지/조경 면적을 확보할 수 있습니다.")
    if far <= r.max_far * 0.9:
        opportunities.append("용적률 여유가 있어 향후 증축/용도 변경 검토 여지가 있습니다.")
    if p.height < r.max_height:
        opportunities.append("높이 제한 대비 여유가 있어 옥탑/설비 계획이 유리합니다.")
    for c in checks:
        if c.status == "부적합":
            risks.append(f"{c.name} 기준 미충족: {c.message}")
    if s.road_width < 6:
        risks.append("접면 도로 폭이 좁아 소방/진입 동선 검토가 필요합니다.")
    if s.slope_pct > 10:
        risks.append("대지 경사가 커서 옹벽/토공 및 주차 진입 계획 리스크가 있습니다.")
    if not risks:
        risks.append("중대한 법규 위반 사항은 확인되지 않았습니다(기본 검토 기준).")

    pass_count = sum(1 for c in checks if c.status == "적합")
    score = round((pass_count / len(checks)) * 100, 1)
    summary = (f"{s.name}({s.zone}) 대지에 대한 기본 법규 검토 결과 {pass_count}/{len(checks)} 항목이 적합합니다. "
               f"유사 사례 {len(matches)}건을 비교했으며, 최상위 사례는 '{matches[0]['name']}'입니다."
               ) if matches else (
               f"{s.name}({s.zone}) 대지에 대한 기본 법규 검토 결과 {pass_count}/{len(checks)} 항목이 적합합니다.")
    return AnalysisResult(checks, matches[:3], opportunities, risks, summary, score)
