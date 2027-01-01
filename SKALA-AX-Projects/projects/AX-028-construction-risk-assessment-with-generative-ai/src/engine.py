from __future__ import annotations
import json
from pathlib import Path

RISK_LEVEL = [(15, "고위험", "작업중지/즉시개선"), (8, "중위험", "개선 후 작업"), (4, "저위험", "관리감독"), (1, "경미", "유지")]


def grade(score: int):
    for thr, level, action in RISK_LEVEL:
        if score >= thr:
            return level, action
    return "경미", "유지"


def add(hazards, name, hazard, cause, l, s, eng, admin, ppe, permit="불필요"):
    score = int(l) * int(s)
    level, action = grade(score)
    hazards.append({
        "hazard": hazard,
        "cause": cause,
        "likelihood": int(l),
        "severity": int(s),
        "risk_score": score,
        "risk_level": level,
        "action": action,
        "controls": {"engineering": eng, "admin": admin, "ppe": ppe},
        "permit": permit,
    })


def assess_task(task: dict) -> dict:
    t = task.get("type", "")
    name = task.get("name", "")
    h = []
    height = float(task.get("height_m", 0) or 0)
    depth = float(task.get("depth_m", 0) or 0)
    confined = bool(task.get("confined", False))
    flammables = bool(task.get("flammables_near", False))
    near_traffic = bool(task.get("near_traffic", False))
    weather = str(task.get("weather", ""))
    near_power = bool(task.get("near_powerline", False))
    workers = int(task.get("workers", 1) or 1)

    # common
    add(h, name, "작업장 정리정돈 불량", "자재/폐기물 방치", 3, 2,
        "통로 확보/자재 적치구역 지정", "TBM 실시·정리정돈 점검", "안전화, 장갑")

    if t == "excavation" or depth > 0:
        add(h, name, "굴착면 붕괴/매몰", "흙막이 미설치·지반 약화", 3, 5,
            "흙막이 지보공 설치, 경사굴착, 굴착면 감시", "굴착계획서/지반상태 확인, 출입통제", "안전모, 안전화", "굴착작업 허가")
        add(h, name, "장비 협착/충돌", "굴착기 선회반경 내 작업자 접근", 3, 4,
            "유도자 배치, 후방경보기/카메라", "신호수 지정, 접근금지구역 설정", "안전모, 형광조끼")
        if near_traffic:
            add(h, name, "차량 충돌", "작업구역과 차량 동선 미분리", 3, 4,
                "라바콘/가드레일 설치, 우회 동선", "교통통제 계획, 신호수 배치", "형광조끼, 안전모")
    if t == "height_work" or height >= 2:
        l = 4 if height >= 10 else 3
        s = 5
        add(h, name, "추락", f"{height}m 고소작업 중 발판/안전난간 미확보", l, s,
            "작업발판/안전난간 설치, 추락방호망", "안전대 걸이시설 확인, 작업계획서", "안전대(전신형), 안전모", "고소작업 계획")
        add(h, name, "낙하물 맞음", "상부 자재/공구 낙하", 3, 4,
            "낙하물 방지망, 발끝막이판, 공구류 결속", "하부 출입통제", "안전모")
        if "강풍" in weather or "우천" in weather or "비" in weather:
            add(h, name, "기상 악화에 따른 추락/전도", f"악천후({weather}) 시 작업 강행", 4, 5,
                "풍속 기준 초과 시 작업중지, 장비 전도방지", "작업중지 기준(풍속 10m/s 등) 운영", "안전대", "작업중지 권고")
    if t == "hot_work" or "용접" in name or "절단" in name:
        add(h, name, "화재/폭발", "불티 비산, 인근 가연물", 4 if flammables else 3, 5,
            "불티 비산방지포, 소화기 비치, 가연물 제거/격리", "화기작업허가, 화재감시자 배치(작업 후 30분)", "방염복, 보안면, 용접장갑", "화기작업 허가")
        add(h, name, "감전", "용접기 누전/손상 케이블", 2, 4,
            "자동전격방지기, 접지, 누전차단기", "장비 점검, 피복 손상 확인", "절연장갑")
        add(h, name, "유해가스/흄 흡입", "용접흄 환기 부족", 3, 3,
            "국소배기장치, 환기", "MSDS 확인, 작업시간 관리", "호흡용 보호구")
    if t == "confined_space" or confined:
        add(h, name, "산소결핍/유해가스 질식", "밀폐공간 환기 부족, 가스 체류", 3, 5,
            "강제환기, 가스농도 연속측정, 구조용 삼각대", "출입허가서, 감시인 배치, 비상연락체계", "송기마스크/공기호흡기, 안전대", "밀폐공간 출입 허가")
        add(h, name, "질식 사고 시 구조 곤란", "비상구조장비 미비", 2, 5,
            "인양용 삼각대/윈치, 송기마스크 비치", "구조훈련, 2인1조 작업", "안전대")
    if t == "crane" or any("크레인" in e for e in task.get("equipment", [])):
        add(h, name, "양중물 낙하/전도", "과하중, 지반 침하, 신호 불량", 3, 5,
            "아웃트리거 설치, 정격하중 준수", "양중계획/신호수 지정, 줄걸이 점검", "안전모, 장갑", "양중작업 계획")
    if near_power:
        add(h, name, "고압선 감전", "장비/자재가 활선 접근", 2, 5,
            "충전전로 절연용 방호구, 접근한계거리 유지", "감시인 배치, 활선 작업계획", "절연용 보호구", "전기작업 허가")
    if workers >= 5:
        add(h, name, "다수 인원 작업 혼재", "동시작업 간 간섭", 3, 3,
            "작업구역 구획", "작업조정자 지정, 동시작업 관리", "안전모, 조끼")

    # dedupe by hazard name keep highest
    uniq = {}
    for x in h:
        k = x["hazard"]
        if k not in uniq or x["risk_score"] > uniq[k]["risk_score"]:
            uniq[k] = x
    hazards = sorted(uniq.values(), key=lambda x: (-x["risk_score"], -x["severity"]))
    max_score = max((x["risk_score"] for x in hazards), default=0)
    overall_level, _ = grade(max_score)
    return {
        "task_id": task.get("id"),
        "task_name": name,
        "type": t,
        "max_risk_score": max_score,
        "overall_level": overall_level,
        "hazard_count": len(hazards),
        "hazards": hazards,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    tasks = [assess_task(t) for t in data.get("tasks", [])]
    all_hazards = [h for t in tasks for h in t["hazards"]]
    high = sum(1 for h in all_hazards if h["risk_level"] == "고위험")
    medium = sum(1 for h in all_hazards if h["risk_level"] == "중위험")
    permits = sorted({h["permit"] for h in all_hazards if h.get("permit") and h["permit"] != "불필요"})
    result = {
        "project": data.get("project", ""),
        "date": data.get("date", ""),
        "task_count": len(tasks),
        "hazard_count": len(all_hazards),
        "high_risk_count": high,
        "medium_risk_count": medium,
        "permits_required": permits,
        "tasks": tasks,
        "summary_ko": f"{data.get('project','')} 위험성평가: 작업 {len(tasks)}건, 유해위험요인 {len(all_hazards)}건(고위험 {high}, 중위험 {medium}). 필요 허가: {', '.join(permits) if permits else '없음'}.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    # markdown
    md = [f"# {result['project']} 위험성평가 보고서", "", f"- 일자: {result['date']}", f"- 요약: {result['summary_ko']}", ""]
    for t in tasks:
        md.append(f"## {t['task_id']} {t['task_name']} ({t['overall_level']}, 최대 {t['max_risk_score']})")
        md.append("| 위험요인 | 원인 | 가능성 | 중대성 | 점수 | 등급 | 공학적 대책 | 관리적 대책 | PPE |")
        md.append("|---|---|---:|---:|---:|---|---|---|---|")
        for x in t["hazards"]:
            c=x["controls"]
            md.append(f"| {x['hazard']} | {x['cause']} | {x['likelihood']} | {x['severity']} | {x['risk_score']} | {x['risk_level']} | {c['engineering']} | {c['admin']} | {c['ppe']} |")
        md.append("")
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")
    # html
    sections = []
    for t in tasks:
        rows = "".join(f"<tr><td>{x['hazard']}</td><td>{x['cause']}</td><td>{x['likelihood']}</td><td>{x['severity']}</td><td>{x['risk_score']}</td><td>{x['risk_level']}</td><td>{x['controls']['engineering']}</td><td>{x['controls']['admin']}</td><td>{x['controls']['ppe']}</td></tr>" for x in t["hazards"])
        sections.append(f"<h2>{t['task_id']} {t['task_name']} <small>({t['overall_level']}, 최대 {t['max_risk_score']})</small></h2><table><thead><tr><th>위험요인</th><th>원인</th><th>L</th><th>S</th><th>점수</th><th>등급</th><th>공학적</th><th>관리적</th><th>PPE</th></tr></thead><tbody>{rows}</tbody></table>")
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-028 위험성평가</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin-bottom:18px}}th,td{{border:1px solid #d9e2ec;padding:6px;font-size:13px}}th{{background:#f0f4f8}}</style></head>
<body><h1>{result['project']} 위험성평가 보고서</h1>
<p>{result['summary_ko']}</p><p>필요 허가: {', '.join(permits) if permits else '없음'}</p>{''.join(sections)}</body></html>""", encoding="utf-8")
    return result
