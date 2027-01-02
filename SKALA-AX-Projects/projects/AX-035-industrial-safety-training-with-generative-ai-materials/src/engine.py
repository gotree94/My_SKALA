from __future__ import annotations
import json
from pathlib import Path

MODULES = {
    "ppe": {
        "title": "개인보호구(PPE) 착용",
        "points": ["안전모는 턱끈을 매고 착용, 손상·변형 시 교체", "작업별 보안경·장갑·보호구 착용", "형광 안전조끼로 차량·장비에 식별됨", "보호구 미착용은 작업중지 사유"],
        "quiz": {"q": "안전모 착용 시 반드시 확인해야 할 것은?", "options": ["색상", "턱끈 체결 및 손상 여부", "무게", "브랜드"], "answer": 1},
    },
    "fall": {
        "title": "추락 방지",
        "points": ["2m 이상 고소작업 시 전신형 안전대 착용", "안전대는 견고한 구조물에 걸이", "비계·발판 사용 전 점검표 확인", "풍속 10m/s 이상·악천후 시 작업 중지"],
        "quiz": {"q": "고소작업에서 추락 방지를 위해 반드시 필요한 것은?", "options": ["안전화만 착용", "전신형 안전대 및 걸이시설", "장갑", "헬멧만 착용"], "answer": 1},
    },
    "fire": {
        "title": "화재·화기작업 안전",
        "points": ["화기작업 전 허가서 발급·화재감시자 배치", "가연물 제거 및 불티방지포 설치", "소화기 위치·유효기간 상시 확인", "작업 종료 후 30분간 화재 감시"],
        "quiz": {"q": "용접 작업 종료 후 화재감시는 얼마간 유지해야 하나?", "options": ["즉시 종료", "5분", "30분", "2시간"], "answer": 2},
    },
    "confined": {
        "title": "밀폐공간 작업 안전",
        "points": ["진입 전 산소·유해가스 농도 측정 및 강제환기", "출입허가서 발급 및 감시인 배치", "비상 인양장비(삼각대·윈치) 준비", "무단 진입·단독 작업 금지"],
        "quiz": {"q": "밀폐공간 진입 전 가장 먼저 해야 할 조치는?", "options": ["바로 진입", "가스측정 및 강제환기", "도구 반입", "조명 설치"], "answer": 1},
    },
    "electrical": {
        "title": "전기 안전",
        "points": ["정전 확인·전기작업허가 후 작업", "누전차단기·접지 상태 점검", "절연장갑·절연도구 사용", "젖은 손으로 전기설비 조작 금지"],
        "quiz": {"q": "전기작업 전 반드시 확인해야 할 것은?", "options": ["정전 및 누전차단기·접지", "장비 색상", "작업 인원 수", "날씨"], "answer": 0},
    },
    "emergency": {
        "title": "비상대응·대피",
        "points": ["비상경보·대피경로 숙지", "사고 시 즉시 작업중지·보고", "응급구호키트·소화기 위치 숙지", "부상자 이동 전 119 신고 및 안전확인"],
        "quiz": {"q": "사고 발생 시 가장 우선하는 행동은?", "options": ["계속 작업", "작업중지 및 신고", "장비 정리", "현장 이탈"], "answer": 1},
    },
}


def build(data: dict) -> dict:
    topics = data.get("topics", [])
    audience = data.get("audience", "전체 작업자")
    modules = []
    quiz = []
    for t in topics:
        m = MODULES.get(t)
        if not m:
            continue
        modules.append({"key": t, "title": m["title"], "points": m["points"]})
        quiz.append({"topic": t, **m["quiz"]})
    return {
        "title": data.get("title", "산업안전 교육자료"),
        "audience": audience,
        "duration_min": data.get("duration_min", 30),
        "module_count": len(modules),
        "modules": modules,
        "quiz": quiz,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    r = build(data)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# {r['title']}", "", f"- 대상: {r['audience']} / 소요: {r['duration_min']}분 / 모듈 {r['module_count']}개", ""]
    for i, m in enumerate(r["modules"], 1):
        md += [f"## {i}. {m['title']}", ""] + [f"- {p}" for p in m["points"]] + [""]
    md += ["## 확인 퀴즈", ""]
    for i, q in enumerate(r["quiz"], 1):
        md.append(f"{i}. {q['q']}")
        for j, opt in enumerate(q["options"]):
            md.append(f"   - {'ABCD'[j]}. {opt}")
        md.append(f"   - 정답: {'ABCD'[q['answer']]}")
    (out / "training.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    body = "".join(f"<h2>{i}. {m['title']}</h2><ul>" + "".join(f"<li>{p}</li>" for p in m["points"]) + "</ul>" for i, m in enumerate(r["modules"], 1))
    qhtml = "".join(f"<li><b>{q['q']}</b><ol type='A'>" + "".join(f"<li>{o}</li>" for o in q["options"]) + f"</ol>정답: {'ABCD'[q['answer']]}</li>" for q in r["quiz"])
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-035 안전교육 자료</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px;line-height:1.6}}</style></head>
<body><h1>{r['title']}</h1><p>대상: {r['audience']} / 소요: {r['duration_min']}분 / 모듈 {r['module_count']}개</p>
{body}<h2>확인 퀴즈</h2><ol>{qhtml}</ol></body></html>""", encoding="utf-8")
    return r
