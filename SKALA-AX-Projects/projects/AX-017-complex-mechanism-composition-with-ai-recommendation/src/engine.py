from __future__ import annotations
import json
from pathlib import Path

CATALOG = [
    {"name":"볼스크류+리니어가이드","motions":["linear"],"load":"high","precision":"high","speed":"mid","cost":"high","notes":"고정밀 위치결정, 백래시 관리 필요"},
    {"name":"벨트/체인 구동","motions":["linear","rotary-transfer"],"load":"mid","precision":"low","speed":"high","cost":"low","notes":"장거리 고속 이송, 장력 유지 필요"},
    {"name":"랙앤피니언","motions":["linear"],"load":"high","precision":"mid","speed":"high","cost":"mid","notes":"장행정/고하중, 백래시 보정 필요"},
    {"name":"링크/4절 기구","motions":["oscillate","path"],"load":"mid","precision":"mid","speed":"mid","cost":"low","notes":"반복 궤적에 유리, 특이점 확인"},
    {"name":"캠-팔로워","motions":["oscillate","index"],"load":"mid","precision":"mid","speed":"high","cost":"mid","notes":"고속 반복 동작, 마모/윤활 관리"},
    {"name":"유성기어 감속기","motions":["rotary"],"load":"high","precision":"high","speed":"mid","cost":"mid","notes":"고토크 감속, 백래시/정격토크 확인"},
    {"name":"하모닉드라이브","motions":["rotary"],"load":"mid","precision":"high","speed":"low","cost":"high","notes":"제로백래시 정밀 회전"},
    {"name":"스카라/병렬 링크","motions":["path","pickplace"],"load":"mid","precision":"high","speed":"high","cost":"high","notes":"고속 픽앤플레이스, 작업영역 제한"},
]

LEVEL = {"low":1,"mid":2,"high":3}

def _match(req_val, cand_val):
    if req_val == cand_val: return 1.0
    if abs(LEVEL.get(req_val,2)-LEVEL.get(cand_val,2))==1: return 0.5
    return 0.1

def recommend(req: dict):
    results=[]
    for m in CATALOG:
        score=0.0; reasons=[]
        motion=req.get('motion')
        if motion in m['motions']: score+=35; reasons.append(f"요구 동작({motion}) 적합")
        else: score+=5; reasons.append(f"요구 동작({motion}) 직접 적합도 낮음")
        for k,label in [('load','하중'),('precision','정밀도'),('speed','속도'),('cost','비용')]:
            s=_match(req.get(k,'mid'), m[k]); score+=s*12.5
            reasons.append(f"{label} 적합도 {s}")
        # space constraint
        if req.get('space')=='compact' and m['name'] in ('벨트/체인 구동','랙앤피니언'):
            score-=8; reasons.append('소형 공간에 불리')
        if req.get('space')=='compact' and m['name'] in ('하모닉드라이브','볼스크류+리니어가이드'):
            score+=3
        results.append({"mechanism":m['name'],"score":round(score,1),"reasons":reasons,"notes":m['notes'],
                        "suggested_bom":[m['name'],'모터/감속기','센서(엔코더/리미트)','컨트롤러']})
    results.sort(key=lambda x:-x['score'])
    for i,r in enumerate(results,1): r['rank']=i
    top=results[:3]
    return top, results

def run(input_path,out_dir):
    d=json.loads(Path(input_path).read_text(encoding='utf-8'))
    top,allr = recommend(d['requirements'])
    result={"project":d.get('project',''),"requirements":d['requirements'],"recommendations":top,"all":allr,
            "summary_ko":f"요구사항(동작={d['requirements'].get('motion')}, 정밀도={d['requirements'].get('precision')}, 하중={d['requirements'].get('load')}) 기준 상위 추천: {top[0]['mechanism']} ({top[0]['score']}점)."}
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows="".join(f"<tr><td>{r['rank']}</td><td>{r['mechanism']}</td><td>{r['score']}</td><td>{r['notes']}</td><td>{', '.join(r['suggested_bom'])}</td></tr>" for r in top)
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-017 메커니즘 추천</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-017 · 복잡 메커니즘 구성 AI 추천</h1><p>{result['project']}</p><p>{result['summary_ko']}</p>
<h2>요구사항</h2><pre>{json.dumps(d['requirements'],ensure_ascii=False,indent=2)}</pre>
<h2>추천 TOP3</h2><table><thead><tr><th>순위</th><th>메커니즘</th><th>점수</th><th>비고</th><th>권장 BOM</th></tr></thead><tbody>{rows}</tbody></table>
</body></html>""",encoding='utf-8')
    md=["# AX-017 메커니즘 추천 리포트","",f"- 프로젝트: {result['project']}",f"- 요약: {result['summary_ko']}","","| 순위 | 메커니즘 | 점수 | 비고 |","|---:|---|---:|---|"]
    for r in top: md.append(f"| {r['rank']} | {r['mechanism']} | {r['score']} | {r['notes']} |")
    (out/'report.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    return result
