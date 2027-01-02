from __future__ import annotations
import json
from pathlib import Path

ACCESS = {"교각":"고소작업차/점검로","교대":"도보+사다리","거더":"교량점검차","바닥판":"하부 점검차","케이블":"로프접근/리프트","신축이음":"도보"}

def risk_score(c):
    s = 0.0
    s += min(30, float(c.get('sensor_anomaly',0))*30)  # 0~1
    s += min(25, float(c.get('visual_defect',0))*25)
    s += min(20, float(c.get('last_inspection_days',0))/365*20)
    s += {"상":15,"중":8,"하":3}.get(c.get('traffic_importance','중'),8)
    s += {"불량":10,"보통":5,"양호":0}.get(c.get('condition','보통'),5)
    return round(min(100,s),1)

def scenario(c, rank):
    access = ACCESS.get(c.get('type'), '도보')
    tools = ["육안점검","사진기록"]
    if c.get('sensor_anomaly',0) > 0.5: tools += ["비파괴계측","센서 로그 확인"]
    if c.get('type') in ('거더','바닥판'): tools.append("균열폭 측정")
    if c.get('type')=='케이블': tools.append("장력/부식 점검")
    duration = 30 + 10*len(tools)
    action = "정밀안전진단 의뢰" if rank=='긴급' else ("중점 점검" if rank=='우선' else "정기 점검")
    return {"access":access,"tools":tools,"duration_min":duration,"action":action}

def run(input_path, out_dir):
    d=json.loads(Path(input_path).read_text(encoding='utf-8'))
    items=[]
    for c in d['components']:
        sc=risk_score(c)
        grade = '긴급' if sc>=70 else ('우선' if sc>=45 else ('계획' if sc>=25 else '관찰'))
        scn=scenario(c,grade)
        items.append({**c,'risk_score':sc,'priority':grade, **scn})
    items.sort(key=lambda x:-x['risk_score'])
    for i,it in enumerate(items,1): it['order']=i
    result={'bridge':d.get('bridge',''),'inspection_date':d.get('inspection_date',''),
            'components':items,
            'summary_ko':f"총 {len(items)}개 부재 중 긴급 {sum(i['priority']=='긴급' for i in items)}건, 우선 {sum(i['priority']=='우선' for i in items)}건. 권장 점검 순서를 생성했습니다."}
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows="".join(f"<tr><td>{i['order']}</td><td>{i['name']}</td><td>{i['type']}</td><td>{i['risk_score']}</td><td>{i['priority']}</td><td>{i['access']}</td><td>{', '.join(i['tools'])}</td><td>{i['duration_min']}</td><td>{i['action']}</td></tr>" for i in items)
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-011 교량 점검 시나리오</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-011 · 디지털트윈 기반 교량 점검 시나리오</h1><p>{result['bridge']} / {result['inspection_date']}</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>순서</th><th>부재</th><th>유형</th><th>위험도</th><th>우선순위</th><th>접근</th><th>도구</th><th>예상(분)</th><th>조치</th></tr></thead><tbody>{rows}</tbody></table></body></html>""",encoding='utf-8')
    md=["# AX-011 교량 점검 시나리오 리포트","",f"- 교량: {result['bridge']}",f"- 요약: {result['summary_ko']}","","| 순서 | 부재 | 유형 | 위험도 | 우선순위 | 접근 | 도구 | 예상(분) | 조치 |","|---:|---|---|---:|---|---|---|---:|---|"]
    for i in items: md.append(f"| {i['order']} | {i['name']} | {i['type']} | {i['risk_score']} | {i['priority']} | {i['access']} | {', '.join(i['tools'])} | {i['duration_min']} | {i['action']} |")
    (out/'report.md').write_text("\n".join(md)+"\n",encoding='utf-8')
    return result
