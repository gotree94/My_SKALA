from __future__ import annotations
import json
from pathlib import Path

def score_item(it):
    # higher = more urgent
    safety = {"높음":30,"중간":15,"낮음":5}.get(it.get('safety_impact'),10)
    cond = max(0, 100 - float(it.get('condition_score',70))) * 0.4
    age = min(20, float(it.get('age_years',0))/3)
    cost = float(it.get('estimated_cost_million',0))
    budget_eff = 10 if cost < 20 else (5 if cost < 80 else 0)
    usage = {"고":10,"중":6,"저":2}.get(it.get('usage'),5)
    total = round(safety + cond + age + budget_eff + usage,1)
    if total>=60: grade='긴급'
    elif total>=45: grade='우선'
    elif total>=30: grade='계획'
    else: grade='관찰'
    return total, grade

def run(input_path,out_dir):
    d=json.loads(Path(input_path).read_text(encoding='utf-8'))
    items=[]
    for it in d['assets']:
        s,g = score_item(it)
        rec = {'긴급':'즉시 보수/보강 착수','우선':'6개월 내 보수 계획 반영','계획':'연차별 계획 편성','관찰':'정기점검 유지'}[g]
        items.append({**it,'priority_score':s,'priority_grade':g,'recommendation':rec})
    items.sort(key=lambda x:-x['priority_score'])
    budget=float(d.get('annual_budget_million',0)); used=0
    for it in items:
        c=float(it.get('estimated_cost_million',0))
        if used+c <= budget: it['in_annual_plan']=True; used+=c
        else: it['in_annual_plan']=False
    result={'facility':d.get('facility',''),'annual_budget_million':budget,'planned_cost':used,
            'items':items,'summary_ko':f"총 {len(items)}건 중 긴급 {sum(i['priority_grade']=='긴급' for i in items)}건, 연간예산 내 편성 {sum(i['in_annual_plan'] for i in items)}건."}
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows="".join(f"<tr><td>{i['name']}</td><td>{i['condition_score']}</td><td>{i['safety_impact']}</td><td>{i['estimated_cost_million']}</td><td>{i['priority_score']}</td><td>{i['priority_grade']}</td><td>{'예' if i['in_annual_plan'] else '아니오'}</td><td>{i['recommendation']}</td></tr>" for i in items)
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-009 유지관리 우선순위</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-009 · 유지관리 계획/우선순위 추천</h1><p>{result['facility']} / 예산 {budget}백만원 / 편성액 {used}백만원</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>자산</th><th>상태점수</th><th>안전영향</th><th>비용(백만원)</th><th>우선점수</th><th>등급</th><th>연간편성</th><th>권고</th></tr></thead><tbody>{rows}</tbody></table></body></html>""",encoding='utf-8')
    md=["# AX-009 유지관리 우선순위 리포트","",f"- 시설물: {result['facility']}",f"- 요약: {result['summary_ko']}","","| 자산 | 상태점수 | 안전영향 | 비용(백만원) | 우선점수 | 등급 | 연간편성 | 권고 |","|---|---:|---|---:|---:|---|:---:|---|"]
    for i in items: md.append(f"| {i['name']} | {i['condition_score']} | {i['safety_impact']} | {i['estimated_cost_million']} | {i['priority_score']} | {i['priority_grade']} | {'예' if i['in_annual_plan'] else '아니오'} | {i['recommendation']} |")
    (out/'report.md').write_text("\n".join(md)+"\n",encoding='utf-8')
    return result
