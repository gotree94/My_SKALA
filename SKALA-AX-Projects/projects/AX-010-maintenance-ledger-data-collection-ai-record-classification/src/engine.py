from __future__ import annotations
import json
from pathlib import Path

CATS = {
    "점검": ["점검","조사","순찰","계측"],
    "보수": ["보수","보강","교체","도장","주입","방수"],
    "민원": ["민원","불편","신고"],
    "안전": ["위험","사고","낙하","미끄럼","화재"],
}

def classify(text:str):
    scores={}
    for cat, kws in CATS.items():
        scores[cat]=sum(1 for k in kws if k in text)
    best=max(scores, key=lambda k:(scores[k],k))
    if scores[best]==0: best="기타"
    conf = min(0.95, 0.4 + 0.2*scores.get(best,0))
    return best, round(conf,2)

def run(input_path,out_dir):
    d=json.loads(Path(input_path).read_text(encoding='utf-8'))
    rows=[]
    for r in d['records']:
        cat,conf = classify(r.get('text',''))
        rows.append({**r,'category':cat,'confidence':conf})
    by={}
    for r in rows: by[r['category']]=by.get(r['category'],0)+1
    result={'facility':d.get('facility',''),'total':len(rows),'by_category':by,'records':rows,
            'summary_ko':f"총 {len(rows)}건 기록을 분류했습니다. 분포: {by}"}
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows_html="".join(f"<tr><td>{r.get('date','')}</td><td>{r.get('component','')}</td><td>{r.get('text','')}</td><td>{r['category']}</td><td>{r['confidence']}</td></tr>" for r in rows)
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-010 유지관리 대장 분류</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-010 · 유지관리 기록 AI 분류</h1><p>{result['facility']}</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>일자</th><th>부재</th><th>내용</th><th>분류</th><th>신뢰도</th></tr></thead><tbody>{rows_html}</tbody></table></body></html>""",encoding='utf-8')
    md=["# AX-010 유지관리 기록 분류 리포트","",f"- 시설물: {result['facility']}",f"- 요약: {result['summary_ko']}","","| 일자 | 부재 | 내용 | 분류 | 신뢰도 |","|---|---|---|---|---:|"]
    for r in rows: md.append(f"| {r.get('date','')} | {r.get('component','')} | {r.get('text','')} | {r['category']} | {r['confidence']} |")
    (out/'report.md').write_text("\n".join(md)+"\n",encoding='utf-8')
    return result
