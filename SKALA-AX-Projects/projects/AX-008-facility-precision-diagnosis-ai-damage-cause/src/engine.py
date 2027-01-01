from __future__ import annotations
import json
from pathlib import Path

CAUSE_RULES = [
    ("염해", lambda f: f.get("chloride_pct",0)>0.15 or f.get("env")=="해안" or f.get("env")=="제설염"),
    ("탄산화", lambda f: f.get("carbonation_mm",0) >= f.get("cover_mm",999)),
    ("철근부식", lambda f: f.get("corrosion",False) or f.get("spall_pct",0)>0),
    ("하중/구조균열", lambda f: f.get("crack_width_mm",0)>=0.3 and f.get("pattern") in ("사선","전단","휨")),
    ("건조수축/온도", lambda f: f.get("crack_width_mm",0)>0 and f.get("pattern") in ("망상","수축")),
    ("누수/침투", lambda f: f.get("leakage",False) or f.get("moisture_high",False)),
]

ACTIONS = {
    "염해":"염화물 제거/침투차단, 단면복구, 방식 처리",
    "탄산화":"재알칼리화/표면보호, 단면보수",
    "철근부식":"녹 제거·방청·단면복구, 필요시 철근보강",
    "하중/구조균열":"구조안전성 검토 후 보강(탄소섬유/강판/단면증대)",
    "건조수축/온도":"균열 주입/실링, 신축줄눈·양생 개선",
    "누수/침투":"누수원 차단, 방수층 보수, 배수 개선",
}

def analyze_one(f: dict):
    causes=[]
    for name, rule in CAUSE_RULES:
        if rule(f):
            conf = 0.6
            if name=="염해" and f.get("chloride_pct",0)>0.3: conf=0.9
            if name=="탄산화" and f.get("carbonation_mm",0)>f.get("cover_mm",999): conf=0.9
            if name=="하중/구조균열" and f.get("crack_width_mm",0)>=0.5: conf=0.85
            causes.append({"cause":name,"confidence":conf,"action":ACTIONS[name]})
    if not causes:
        causes.append({"cause":"기타/복합","confidence":0.4,"action":"추가 정밀조사(비파괴/재료시험) 필요"})
    causes.sort(key=lambda x:-x['confidence'])
    sev = "D" if any(c['confidence']>=0.85 and c['cause'] in ("하중/구조균열","철근부식","염해") for c in causes) else ("C" if len(causes)>1 else "B")
    return {"id":f.get("id"),"component":f.get("component"),"symptom":f.get("symptom"),"severity":sev,
            "causes":causes, "primary_cause":causes[0]['cause']}

def run(input_path:str, out_dir:str):
    d=json.loads(Path(input_path).read_text(encoding='utf-8'))
    items=[analyze_one(f) for f in d['findings']]
    result={"facility":d.get('facility',''),"inspection_date":d.get('inspection_date',''),
            "items":items,
            "summary_ko":f"{len(items)}건 진단 중 구조/부식 관련 고위험(D) {sum(i['severity']=='D' for i in items)}건."}
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows="".join(f"<tr><td>{i['component']}</td><td>{i['symptom']}</td><td>{i['primary_cause']}</td><td>{i['severity']}</td><td>{'; '.join(c['cause']+'('+str(c['confidence'])+')' for c in i['causes'])}</td><td>{i['causes'][0]['action']}</td></tr>" for i in items)
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-008 손상원인 분석</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-008 · 정밀안전진단 손상원인 분석</h1><p>{result['facility']} / {result['inspection_date']}</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>부재</th><th>증상</th><th>주요 원인</th><th>심각도</th><th>원인(신뢰도)</th><th>권고 조치</th></tr></thead><tbody>{rows}</tbody></table></body></html>""",encoding='utf-8')
    md=["# AX-008 손상원인 분석 리포트","",f"- 시설물: {result['facility']}",f"- 요약: {result['summary_ko']}","",
        "| 부재 | 증상 | 주요 원인 | 심각도 | 권고 |","|---|---|---|:---:|---|"]
    for i in items: md.append(f"| {i['component']} | {i['symptom']} | {i['primary_cause']} | {i['severity']} | {i['causes'][0]['action']} |")
    (out/'report.md').write_text("\n".join(md)+"\n",encoding='utf-8')
    return result
