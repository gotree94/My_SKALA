from __future__ import annotations
from .model import Issue, ProjectInput

def review(p: ProjectInput) -> dict:
    issues: list[Issue] = []
    seen = set()
    for dr in p.drawings:
        if dr.id in seen:
            issues.append(Issue("high","DUP-ID",dr.id,f"도면 ID 중복: {dr.id}","ID를 유일하게 정정"))
        seen.add(dr.id)
        if not dr.has_titleblock:
            issues.append(Issue("high","NO-TITLE",dr.id,f"{dr.name} 표제란 누락","표제란(도면명/축척/개정) 추가"))
        if not dr.has_dimensions:
            issues.append(Issue("medium","NO-DIM",dr.id,f"{dr.name} 치수 표기 누락","주요 치수/레벨 표기"))
        if dr.discipline == "건축" and not dr.has_north:
            issues.append(Issue("medium","NO-NORTH",dr.id,f"{dr.name} 방위표 누락","방위표 추가"))
        if not dr.scale or dr.scale.upper() in ("N/A","NONE"):
            issues.append(Issue("low","NO-SCALE",dr.id,f"{dr.name} 축척 미기재","축척 명시"))
    present = {d.discipline for d in p.drawings}
    for disc in p.required_disciplines:
        if disc not in present:
            issues.append(Issue("high","MISS-DISC",disc,f"필수 분야 도면 누락: {disc}",f"{disc} 도면 세트 추가"))
    for s in p.specs:
        if s.required and not s.provided:
            issues.append(Issue("high","MISS-SPEC",s.id,f"필수 설계도서 누락: {s.title}",s.note or "문서 작성/첨부"))
    score = max(0, 100 - sum({"high":15,"medium":7,"low":3}.get(i.severity,5) for i in issues))
    summary = f"총 {len(issues)}건 이슈(High {sum(i.severity=='high' for i in issues)} / Medium {sum(i.severity=='medium' for i in issues)} / Low {sum(i.severity=='low' for i in issues)})가 발견되었습니다."
    return {"project_name": p.project_name, "score": score, "summary_ko": summary,
            "issues":[i.to_dict() for i in issues],
            "stats": {"drawings": len(p.drawings), "specs": len(p.specs), "issues": len(issues)}}
