from __future__ import annotations
from .model import Assessment, ProjectInput, Component

ENV_FACTOR = {"실내":0.9,"일반대기":1.0,"해안":1.25,"제설염":1.3,"지하":1.1}

def _clamp(v, lo=0.0, hi=1.0): return max(lo, min(hi, v))

def assess_one(c: Component) -> Assessment:
    ef = ENV_FACTOR.get(c.env, 1.0)
    carb = _clamp((c.carbonation_mm / max(c.cover_mm, 1.0)) * ef)
    chloride = _clamp((c.chloride_pct / 0.4) * ef)  # 0.4% 임계 기준
    crack = _clamp(c.crack_width_mm / 0.5)
    spall = _clamp(c.spall_pct / 20.0)
    corr = _clamp(c.rebar_corrosion_pct / 30.0)
    age = _clamp(c.age_years / max(c.design_life, 1.0))

    # weighted deterioration index 0~100
    di = (0.18*carb + 0.22*chloride + 0.18*crack + 0.16*spall + 0.16*corr + 0.10*age) * 100
    di = round(min(100.0, di), 1)

    if di < 20: grade = "A"; priority="낮음"
    elif di < 40: grade="B"; priority="보통"
    elif di < 60: grade="C"; priority="높음"
    elif di < 80: grade="D"; priority="매우 높음"
    else: grade="E"; priority="긴급"

    consumed = max(di/100.0, age*0.7)
    remaining = max(0.0, round(c.design_life*(1-consumed), 1))

    actions=[]
    if carb>0.6: actions.append("탄산화 깊이 진행: 표면 보호도장/단면보수 검토")
    if chloride>0.6: actions.append("염화물 침투 우려: 염해 보수 및 방청/침투차단 조치")
    if crack>0.6: actions.append("균열 폭 확대: 균열 주입/보수 및 원인(하중·건조수축) 점검")
    if spall>0.3: actions.append("박락/박리 발생: 단면복구 및 철근 노출부 방식")
    if corr>0.4: actions.append("철근 부식 진행: 부식 제거 후 단면복구, 필요시 보강")
    if not actions: actions.append("정기 점검 주기 유지(경미한 열화)")

    return Assessment(c.id, c.name, di, grade, remaining, priority, actions,
                      {"carbonation":round(carb,3),"chloride":round(chloride,3),"crack":round(crack,3),
                       "spall":round(spall,3),"corrosion":round(corr,3),"age":round(age,3),"env_factor":ef})

def analyze(inp: ProjectInput):
    results=[assess_one(c) for c in inp.components]
    results.sort(key=lambda r:(-r.deterioration_index, r.remaining_life_years))
    avg = round(sum(r.deterioration_index for r in results)/max(1,len(results)),1)
    return {"facility_name":inp.facility_name,"inspection_date":inp.inspection_date,
            "average_index":avg, "components":[r.to_dict() for r in results],
            "summary_ko": f"{inp.facility_name} 점검 대상 {len(results)}개 부재의 평균 열화지수는 {avg}입니다. 우선 조치 필요 부재: " +
                          ", ".join([r.name for r in results if r.grade in ('D','E')]) or "없음"}
