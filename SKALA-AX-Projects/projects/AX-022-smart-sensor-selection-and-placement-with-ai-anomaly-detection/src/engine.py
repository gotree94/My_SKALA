from __future__ import annotations
import json
from pathlib import Path
import math

CATALOG = [
    {"type":"진동센서","detects":["진동","베어링","불균형"],"cost":15,"coverage_m2":4,"mount":"설비 표면"},
    {"type":"온도센서","detects":["과열","온도"],"cost":5,"coverage_m2":9,"mount":"표면/근접"},
    {"type":"전류센서","detects":["과부하","전류이상","모터이상"],"cost":8,"coverage_m2":25,"mount":"전원 라인"},
    {"type":"음향센서","detects":["누설","이상음","베어링"],"cost":12,"coverage_m2":16,"mount":"주변 공간"},
    {"type":"압력센서","detects":["압력","누설","막힘"],"cost":10,"coverage_m2":9,"mount":"배관/라인"},
    {"type":"습도센서","detects":["누수","결로","습도"],"cost":6,"coverage_m2":20,"mount":"벽/천장"},
    {"type":"가스센서","detects":["가스누설","유해가스"],"cost":20,"coverage_m2":30,"mount":"주변 공간"},
]

def score_sensor(sensor, targets):
    hits = sum(1 for t in targets if t in sensor['detects'])
    if hits == 0: return 0.0
    return hits * 10 + (1/sensor['cost'])*5 + (sensor['coverage_m2']*0.05)

def plan_zone(zone, budget_left):
    targets = zone.get('targets', [])
    area = float(zone.get('area_m2', 10))
    critical = {"high": 1.3, "mid": 1.0, "low": 0.8}.get(zone.get('criticality', 'mid'), 1.0)
    picks = []
    covered = set()
    remaining_targets = targets[:]
    spent = 0.0
    # greedy
    for _ in range(10):
        best = None
        best_s = 0
        for s in CATALOG:
            if s['cost'] > budget_left:
                continue
            uncov = [t for t in remaining_targets if t in s['detects']]
            if not uncov:
                continue
            sscore = (len(uncov) * 20 * critical) + (s['coverage_m2'] / max(area, 1)) * 5 - s['cost'] * 0.2
            if sscore > best_s:
                best_s = sscore
                best = s
        if not best:
            break
        qty = max(1, math.ceil(area / (best['coverage_m2'] * 2)))  # overlap factor
        max_qty = max(1, int(budget_left / best['cost']))
        qty = min(qty, max_qty, 4)
        cost = qty * best['cost']
        picks.append({"sensor": best['type'], "qty": qty, "unit_cost": best['cost'], "cost": cost,
                      "detects": best['detects'], "mount": best['mount'],
                      "reason": f"목표 {', '.join([t for t in remaining_targets if t in best['detects']])} 감지"})
        spent += cost
        budget_left -= cost
        for t in best['detects']:
            if t in remaining_targets:
                remaining_targets.remove(t)
        covered.update(best['detects'])
    total_cov = sum(p['qty'] * next(c['coverage_m2'] for c in CATALOG if c['type'] == p['sensor']) for p in picks)
    cov_pct = min(100, round(total_cov / max(area, 1) * 100, 1))
    blind = [t for t in targets if t not in covered]
    return {"zone": zone['name'], "area_m2": area, "criticality": zone.get('criticality', 'mid'),
            "targets": targets, "picks": picks, "spent": spent, "coverage_pct": cov_pct, "blind_spots": blind}

def run(input_path:str, out_dir:str):
    d=json.loads(Path(input_path).read_text(encoding='utf-8'))
    budget=float(d.get('budget',100))
    left=budget
    zones=[]
    for z in d['zones']:
        # allocate proportional budget
        z_budget = budget * (float(z.get('area_m2',10)) / max(1,sum(float(x.get('area_m2',10)) for x in d['zones'])))
        z_budget = min(left, round(z_budget*{"high":1.3,"mid":1.0,"low":0.8}.get(z.get('criticality','mid'),1.0),1))
        plan = plan_zone(z, z_budget)
        # if we underspent, give room later (simple)
        left -= plan['spent']
        zones.append(plan)
    total_spent=sum(z['spent'] for z in zones)
    blind_total=sum(len(z['blind_spots']) for z in zones)
    result={"site":d.get('site',''),"budget":budget,"total_spent":total_spent,"budget_remaining":round(budget-total_spent,1),
            "zones":zones,
            "summary_ko":f"구역 {len(zones)}개, 총 {total_spent}만원 사용(예산 {budget}만원), 미감지 목표 {blind_total}건."}
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows=""
    for z in zones:
        for p in z['picks']:
            rows+=f"<tr><td>{z['zone']}</td><td>{p['sensor']}</td><td>{p['qty']}</td><td>{p['cost']}</td><td>{', '.join(p['detects'])}</td><td>{p['mount']}</td><td>{p['reason']}</td></tr>"
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-022 센서 선정/배치</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px;font-size:13px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-022 · 스마트센서 선정/배치 최적화</h1><p>{result['site']}</p><p>{result['summary_ko']}</p>
<h2>배치 계획</h2><table><thead><tr><th>구역</th><th>센서</th><th>수량</th><th>비용(만원)</th><th>감지항목</th><th>설치위치</th><th>선정사유</th></tr></thead><tbody>{rows}</tbody></table>
<h2>구역 요약</h2><ul>{''.join(f"<li>{z['zone']}: 커버리지 {z['coverage_pct']}%, 사용 {z['spent']}만원, 사각지대 {z['blind_spots']}</li>" for z in zones)}</ul>
</body></html>""",encoding='utf-8')
    md=["# AX-022 스마트센서 선정/배치 리포트","",f"- 사이트: {result['site']}",f"- 요약: {result['summary_ko']}","","| 구역 | 센서 | 수량 | 비용(만원) | 감지항목 | 설치위치 |","|---|---|---:|---:|---|---|"]
    for z in zones:
        for p in z['picks']: md.append(f"| {z['zone']} | {p['sensor']} | {p['qty']} | {p['cost']} | {', '.join(p['detects'])} | {p['mount']} |")
    (out/'report.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    return result
