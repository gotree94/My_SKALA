from __future__ import annotations
import json
from pathlib import Path
import math

ACTUATORS = [
    {"name":"서보모터+볼스크류", "motion":"linear", "load":"high", "precision":"high", "speed":"mid", "cost":"high", "notes":"고정밀 위치제어, 강성 우수"},
    {"name":"스테퍼모터+리드스크류", "motion":"linear", "load":"mid", "precision":"mid", "speed":"low", "cost":"low", "notes":"저비용/간단 제어, 탈조 주의"},
    {"name":"리니어 액추에이터(전동)", "motion":"linear", "load":"mid", "precision":"mid", "speed":"mid", "cost":"mid", "notes":"일체형 구성, 유지보수 용이"},
    {"name":"공압 실린더", "motion":"linear", "load":"mid", "precision":"low", "speed":"high", "cost":"low", "notes":"고속/단순 왕복, 위치정밀도 낮음"},
    {"name":"서보모터+감속기(회전)", "motion":"rotary", "load":"high", "precision":"high", "speed":"mid", "cost":"high", "notes":"회전 토크 제어, 감속비 선정 필요"},
    {"name":"BLDC 직접구동", "motion":"rotary", "load":"mid", "precision":"mid", "speed":"high", "cost":"mid", "notes":"고속 회전, 저유지보수"},
]
LEVEL={"low":1,"mid":2,"high":3}
def _m(a,b):
    if a==b: return 1.0
    return 0.5 if abs(LEVEL.get(a,2)-LEVEL.get(b,2))==1 else 0.1

def recommend(req):
    res=[]
    for a in ACTUATORS:
        s=0; reasons=[]
        if a['motion']==req.get('motion','linear'): s+=35; reasons.append('동작 방식 적합')
        else: s+=0; reasons.append('동작 방식 불일치')
        for k,label in [('load','하중'),('precision','정밀도'),('speed','속도'),('cost','비용')]:
            ms=_m(req.get(k,'mid'),a[k]); s+=ms*12.5; reasons.append(f"{label} {ms}")
        res.append({**a,'score':round(s,1),'reasons':reasons})
    res.sort(key=lambda x:-x['score'])
    for i,r in enumerate(res,1): r['rank']=i
    return res[:3], res

def trapezoid_profile(stroke_mm: float, vmax_mm_s: float, accel_mm_s2: float):
    # trapezoidal velocity profile
    if vmax_mm_s<=0 or accel_mm_s2<=0 or stroke_mm<=0:
        return {"error":"invalid"}
    t_acc = vmax_mm_s/accel_mm_s2
    d_acc = 0.5*accel_mm_s2*t_acc*t_acc
    if 2*d_acc >= stroke_mm:
        # triangular
        t_acc = math.sqrt(stroke_mm/accel_mm_s2)
        vmax_mm_s = accel_mm_s2*t_acc
        d_acc = stroke_mm/2
        t_const = 0.0
    else:
        d_const = stroke_mm - 2*d_acc
        t_const = d_const / vmax_mm_s
    total = 2*t_acc + t_const
    # sample points
    pts=[]
    for i in range(11):
        t = total*i/10
        if t < t_acc:
            pos = 0.5*accel_mm_s2*t*t
            vel = accel_mm_s2*t
        elif t < t_acc + t_const:
            dt = t-t_acc
            pos = d_acc + vmax_mm_s*dt
            vel = vmax_mm_s
        else:
            dt = t-(t_acc+t_const)
            vel = max(0.0, vmax_mm_s - accel_mm_s2*dt)
            pos = d_acc + vmax_mm_s*t_const + vmax_mm_s*dt - 0.5*accel_mm_s2*dt*dt
        pts.append({"t_s":round(t,3),"pos_mm":round(min(stroke_mm,pos),3),"vel_mm_s":round(max(0.0,vel),3)})
    return {"stroke_mm":stroke_mm,"vmax_mm_s":round(vmax_mm_s,3),"accel_mm_s2":accel_mm_s2,
            "t_acc_s":round(t_acc,3),"t_const_s":round(t_const,3),"total_time_s":round(total,3),"samples":pts}

def run(input_path:str, out_dir:str):
    d=json.loads(Path(input_path).read_text(encoding='utf-8'))
    req=d['requirements']
    top,allr=recommend(req)
    profile=trapezoid_profile(float(req.get('stroke_mm',100)), float(req.get('speed_mm_s',100)), float(req.get('accel_mm_s2',500)))
    # basic sizing
    load_kg=float(req.get('load_kg',10))
    force_n=round(load_kg*9.81*1.5,1) # safety factor 1.5
    result={"project":d.get('project',''),"requirements":req,"recommendations":top,"all":allr,
            "profile":profile,"sizing":{"load_kg":load_kg,"required_force_n":force_n,"safety_factor":1.5,
            "note":"상세 선정은 감속비/볼스크류 리드/관성비를 추가 검토 필요"},
            "summary_ko":f"추천 액추에이터: {top[0]['name']} ({top[0]['score']}점). 이동 {profile['stroke_mm']}mm, 총 {profile['total_time_s']}s 사다리꼴 프로파일 생성. 필요 추력(안전계수1.5) {force_n}N."}
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows="".join(f"<tr><td>{r['rank']}</td><td>{r['name']}</td><td>{r['score']}</td><td>{r['notes']}</td></tr>" for r in top)
    prof_rows="".join(f"<tr><td>{p['t_s']}</td><td>{p['pos_mm']}</td><td>{p['vel_mm_s']}</td></tr>" for p in profile['samples'])
    html=f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-021 액추에이터/동작 설계</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:8px 0}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-021 · 제어동작/액추에이터 설계</h1><p>{result['project']}</p><p>{result['summary_ko']}</p>
<h2>추천 액추에이터 TOP3</h2><table><thead><tr><th>순위</th><th>후보</th><th>점수</th><th>비고</th></tr></thead><tbody>{rows}</tbody></table>
<h2>사이징</h2><ul><li>하중: {load_kg} kg</li><li>필요 추력(안전계수 1.5): {force_n} N</li><li>{result['sizing']['note']}</li></ul>
<h2>사다리꼴 속도 프로파일</h2><p>총 시간 {profile['total_time_s']}s (가속 {profile['t_acc_s']}s / 등속 {profile['t_const_s']}s)</p>
<table><thead><tr><th>t(s)</th><th>위치(mm)</th><th>속도(mm/s)</th></tr></thead><tbody>{prof_rows}</tbody></table>
</body></html>"""
    (out/'report.html').write_text(html,encoding='utf-8')
    md=["# AX-021 제어동작/액추에이터 설계 리포트","",f"- 프로젝트: {result['project']}",f"- 요약: {result['summary_ko']}","",
        "## 추천","| 순위 | 후보 | 점수 | 비고 |","|---:|---|---:|---|"]
    for r in top: md.append(f"| {r['rank']} | {r['name']} | {r['score']} | {r['notes']} |")
    md+=["","## 프로파일",f"- 총 시간: {profile['total_time_s']}s, Vmax {profile['vmax_mm_s']}mm/s, Accel {profile['accel_mm_s2']}mm/s^2"]
    (out/'report.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    return result
