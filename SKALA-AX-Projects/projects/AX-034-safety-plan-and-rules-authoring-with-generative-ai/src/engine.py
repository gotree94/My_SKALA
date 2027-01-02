from __future__ import annotations
import json
from pathlib import Path

WORK_RULES = {
    "excavation": ("굴착 작업 안전수칙", [
        "굴착 전 지반조사·지하매설물 확인 및 굴착계획서 승인 후 착공",
        "깊이 1.5m 이상 굴착 시 흙막이/경사면 설치 및 일일 점검",
        "굴착기 선회반경 내 작업자 출입 금지 및 신호수 배치",
        "우천·지반 침하 징후 시 즉시 작업 중지 및 대피",
    ]),
    "height": ("고소작업 안전수칙", [
        "2m 이상 고소작업 시 전신형 안전대 착용 및 걸이시설 확인",
        "비계·작업발판 조립 후 점검표 확인, 난간·발끝막이판 설치",
        "풍속 10m/s 이상·악천후 시 작업 중지",
        "공구 결속 및 하부 출입통제로 낙하물 방지",
    ]),
    "hot_work": ("화기작업 안전수칙", [
        "화기작업허가서 발급 및 화재감시자 배치(종료 후 30분 감시)",
        "가연물 제거·격리 및 불티 비산방지포 설치",
        "소화기 비치 및 자동전격방지기·접지 확인",
        "용접흄 배기 및 호흡용 보호구 착용",
    ]),
    "electrical": ("전기작업 안전수칙", [
        "정전 확인·전기작업허가 및 활선 접근금리 준수",
        "누전차단기·접지·절연 보호구 점검",
        "배선 피복 손상 및 임시전선 정리정돈",
    ]),
    "lifting": ("양중작업 안전수칙", [
        "양중계획서 및 정격하중 준수, 줄걸이·후크 점검",
        "아웃트리거 설치 및 지반 안정성 확인",
        "신호수 지정, 양중물 하부 출입통제",
    ]),
}

COMMON_RULES = [
    "작업 전 TBM(안전점검회의) 실시 및 위험요인 공유",
    "안전모·안전화 등 필수 보호구 착용",
    "안전표지·경고등 설치 및 대피로 상시 확보",
    "사고·이상 징후 발생 시 즉시 작업 중지 및 보고",
]


def build(data: dict) -> dict:
    project = data.get("project", "")
    trades = data.get("trades", [])
    hazards = data.get("key_hazards", [])
    rules = []
    for tr in trades:
        title, items = WORK_RULES.get(tr, (f"{tr} 작업 안전수칙", ["작업계획서 승인 후 실시", "전담 안전감시자 배치"]))
        rules.append({"trade": tr, "title": title, "items": items})

    sections = []
    sections.append(("1. 공사 개요", [
        f"- 공사명: {project}",
        f"- 발주/시공: {data.get('owner','-')} / {data.get('contractor','-')}",
        f"- 기간: {data.get('period','-')}",
        f"- 공종: {', '.join(trades)}",
    ]))
    sections.append(("2. 안전관리 조직 및 책임", [
        "- 안전관리책임자 지정 및 직무수행기록 유지",
        "- 공종별 안전감시자 배치, 작업 전 TBM 주관",
        "- 협력업체 안전관리자 포함 합동 안전점검 주 1회 실시",
    ]))
    sections.append(("3. 주요 위험요인 및 대책", [
        (f"- {h.get('hazard')} ({h.get('level','보통')}): {h.get('measure','대책 수립')}") for h in hazards
    ] or ["- 공종별 위험성평가 결과에 따라 대책 수립"]))
    sections.append(("4. 작업별 안전수칙", [
        line for r in rules for line in [f"[{r['title']}]"] + [f"  {i+1}. {it}" for i, it in enumerate(r["items"])]
    ]))
    sections.append(("5. 공통 안전수칙", [f"- {c}" for c in COMMON_RULES]))
    sections.append(("6. 비상대응 및 점검", [
        "- 비상연락망·대피경로 게시, 응급구호키트 비치",
        "- 일일 안전점검·주간 합동점검 기록 보관",
        "- 사고 발생 시 즉시 보고 및 재발방지 대책 수립",
    ]))

    checklist = [{"item": c, "freq": "상시"} for c in COMMON_RULES]
    for r in rules:
        for it in r["items"]:
            checklist.append({"item": f"[{r['trade']}] {it}", "freq": "작업 전"})

    return {
        "project": project,
        "trade_count": len(trades),
        "rule_count": sum(len(r["items"]) for r in rules) + len(COMMON_RULES),
        "sections": [{"heading": h, "lines": ls} for h, ls in sections],
        "rules": rules,
        "checklist": checklist,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    r = build(data)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# {r['project']} 안전관리계획서(초안)", ""]
    for s in r["sections"]:
        md += ["## " + s["heading"], ""] + s["lines"] + [""]
    md += ["## 부록: 안전점검 체크리스트", "", "| 점검 항목 | 주기 |", "|---|---|"]
    md += [f"| {c['item']} | {c['freq']} |" for c in r["checklist"]]
    (out / "safety_plan.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    body = "".join(f"<h2>{s['heading']}</h2><ul>" + "".join(f"<li>{ln.lstrip('- ')}</li>" for ln in s["lines"]) + "</ul>" for s in r["sections"])
    chk = "".join(f"<tr><td>{c['item']}</td><td>{c['freq']}</td></tr>" for c in r["checklist"])
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-034 안전관리계획서</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px;line-height:1.6}}table{{border-collapse:collapse}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>{r['project']} 안전관리계획서(초안)</h1>{body}
<h2>안전점검 체크리스트</h2><table><thead><tr><th>항목</th><th>주기</th></tr></thead><tbody>{chk}</tbody></table></body></html>""", encoding="utf-8")
    return r
