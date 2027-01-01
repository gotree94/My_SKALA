from __future__ import annotations
import json
from pathlib import Path

def analyze_sensor(s):
    vals=[p['value'] for p in s['readings']]
    ts=[p['ts'] for p in s['readings']]
    limit=s.get('limit')
    warn=s.get('warn', limit*0.8 if limit else None)
    alerts=[]
    status='정상'
    # threshold
    maxv=max(vals); minv=min(vals); avg=sum(vals)/len(vals)
    if limit is not None and maxv >= limit:
        status='위험'; alerts.append(f"임계치 초과: 최대 {maxv} >= 한계 {limit}")
    elif warn is not None and maxv >= warn:
        status='주의'; alerts.append(f"경고치 근접/초과: 최대 {maxv} >= 경고 {warn}")
    # rapid change
    for i in range(1,len(vals)):
        dv=abs(vals[i]-vals[i-1])
        if dv >= s.get('max_delta', 10**9):
            status='위험' if status!='위험' else status
            alerts.append(f"급변 감지: {ts[i-1]}->{ts[i]} 변화량 {dv}")
            break
    # trend
    if len(vals)>=3:
        slope = (vals[-1]-vals[0]) / max(1,len(vals)-1)
        if s.get('trend_limit') and slope > s['trend_limit']:
            if status=='정상': status='주의'
            alerts.append(f"상승 추세: 기울기 {slope:.3f}/step")
    return {"name":s['name'],"unit":s.get('unit',''),"min":minv,"max":maxv,"avg":round(avg,3),
            "status":status,"alerts":alerts or ["특이사항 없음"],"last":vals[-1]}

def run(input_path,out_dir):
    d=json.loads(Path(input_path).read_text(encoding='utf-8'))
    sensors=[analyze_sensor(s) for s in d['sensors']]
    danger=sum(1 for s in sensors if s['status']=='위험')
    warn=sum(1 for s in sensors if s['status']=='주의')
    result={'facility':d.get('facility',''),'date':d.get('date',''),'sensors':sensors,
            'summary_ko':f"센서 {len(sensors)}개 중 위험 {danger}건, 주의 {warn}건."}
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows="".join(f"<tr><td>{s['name']}</td><td>{s['last']}{s['unit']}</td><td>{s['min']}</td><td>{s['max']}</td><td>{s['avg']}</td><td>{s['status']}</td><td>{'; '.join(s['alerts'])}</td></tr>" for s in sensors)
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-012 IoT 모니터링</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-012 · IoT 시설물 상태 모니터링</h1><p>{result['facility']} / {result['date']}</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>센서</th><th>최신값</th><th>최소</th><th>최대</th><th>평균</th><th>상태</th><th>알림</th></tr></thead><tbody>{rows}</tbody></table></body></html>""",encoding='utf-8')
    md=["# AX-012 IoT 모니터링 리포트","",f"- 시설물: {result['facility']}",f"- 요약: {result['summary_ko']}","","| 센서 | 최신값 | 상태 | 알림 |","|---|---:|---|---|"]
    for s in sensors: md.append(f"| {s['name']} | {s['last']}{s['unit']} | {s['status']} | {'; '.join(s['alerts'])} |")
    (out/'report.md').write_text("\n".join(md)+"\n",encoding='utf-8')
    return result
