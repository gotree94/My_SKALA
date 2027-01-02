from __future__ import annotations
import json
from pathlib import Path
from heapq import heappush, heappop


def astar(grid, start, goal):
    h, w = len(grid), len(grid[0])
    sx, sy = start; gx, gy = goal
    def ok(x,y): return 0<=x<h and 0<=y<w and grid[x][y]==0
    if not ok(sx,sy) or not ok(gx,gy):
        return []
    openh=[]; heappush(openh,(abs(sx-gx)+abs(sy-gy),0,(sx,sy)))
    came={(sx,sy):None}; g={(sx,sy):0}
    dirs=[(1,0),(-1,0),(0,1),(0,-1)]
    while openh:
        _,cost,cur = heappop(openh)
        if cur==(gx,gy):
            path=[]
            while cur is not None:
                path.append(cur); cur=came[cur]
            return list(reversed(path))
        if cost>g.get(cur,10**9): continue
        x,y=cur
        for dx,dy in dirs:
            nx,ny=x+dx,y+dy
            if not ok(nx,ny): continue
            nc=cost+1
            if nc < g.get((nx,ny),10**9):
                g[(nx,ny)]=nc; came[(nx,ny)]=cur
                heappush(openh,(nc+abs(nx-gx)+abs(ny-gy),nc,(nx,ny)))
    return []


def plan_routes(inp: dict):
    grid = inp['grid']  # 0 free, 1 obstacle
    start = tuple(inp['start'])
    tasks = inp['tasks']  # list of {name, pos}
    # greedy nearest-neighbor order
    remaining = tasks[:]
    cur = start
    order = []
    while remaining:
        # pick task with shortest path from cur
        best=None; best_path=None
        for t in remaining:
            p=astar(grid, cur, tuple(t['pos']))
            d=len(p)-1 if p else 10**9
            if best is None or d < best[2]:
                best=(t,p,d)
        t,p,d = best
        order.append({'task':t['name'],'pos':t['pos'],'path':p,'distance':d})
        remaining.remove(t)
        cur = tuple(t['pos'])
    # return to home
    back = astar(grid, cur, start)
    total = sum(o['distance'] for o in order) + (len(back)-1 if back else 0)
    speed = float(inp.get('speed_mps',1.0))
    cell_m = float(inp.get('cell_m',1.0))
    return {
        'cell': inp.get('name',''),
        'grid_size': [len(grid), len(grid[0])],
        'start': list(start),
        'order': order,
        'return_path': back,
        'return_distance': (len(back)-1 if back else 0),
        'total_distance_cells': total,
        'total_distance_m': round(total*cell_m,2),
        'estimated_time_sec': round((total*cell_m)/max(speed,0.1),1),
        'reachable': all(o['distance']<10**8 for o in order) and (len(back)>0 if order else True),
    }


def render_svg(grid, plan, out_path: str):
    rows, cols = len(grid), len(grid[0])
    cell=28; pad=20
    w,h = cols*cell+pad*2, rows*cell+pad*2
    def pt(rc): r,c=rc; return pad+c*cell+cell//2, pad+r*cell+cell//2
    parts=[f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' font-family='Malgun Gothic' font-size='10'>",
           f"<rect width='100%' height='100%' fill='#fbfdff'/>"]
    for r in range(rows):
        for c in range(cols):
            fill = '#7b8a97' if grid[r][c]==1 else '#eef5ea'
            parts.append(f"<rect x='{pad+c*cell}' y='{pad+r*cell}' width='{cell}' height='{cell}' fill='{fill}' stroke='#cbd5e1'/>")
    # paths
    colors=['#2563eb','#16a34a','#dc2626','#9333ea']
    for i,step in enumerate(plan['order']):
        p=step['path']
        if len(p)>1:
            pts=' '.join(f"{pt(x)[0]},{pt(x)[1]}" for x in p)
            parts.append(f"<polyline points='{pts}' fill='none' stroke='{colors[i%len(colors)]}' stroke-width='3' stroke-linecap='round' stroke-linejoin='round' />")
    if len(plan.get('return_path',[]))>1:
        pts=' '.join(f"{pt(x)[0]},{pt(x)[1]}" for x in plan['return_path'])
        parts.append(f"<polyline points='{pts}' fill='none' stroke='#f59e0b' stroke-width='2' stroke-dasharray='5 3' />")
    # start
    sx,sy=pt(tuple(plan['start']))
    parts.append(f"<circle cx='{sx}' cy='{sy}' r='8' fill='#111827'/><text x='{sx+10}' y='{sy-10}'>START</text>")
    for i,step in enumerate(plan['order']):
        x,y=pt(tuple(step['pos']))
        parts.append(f"<circle cx='{x}' cy='{y}' r='8' fill='{colors[i%len(colors)]}'/><text x='{x+10}' y='{y-10}'>{i+1}.{step['task']}</text>")
    parts.append("</svg>")
    Path(out_path).write_text('\n'.join(parts), encoding='utf-8')


def run(input_path: str, out_dir: str):
    inp = json.loads(Path(input_path).read_text(encoding='utf-8'))
    plan = plan_routes(inp)
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    render_svg(inp['grid'], plan, str(out/'path.svg'))
    result = {**plan, 'summary_ko': f"작업 {len(plan['order'])}개 경로 생성. 총 이동 {plan['total_distance_m']}m, 예상 {plan['estimated_time_sec']}초, 도달가능={plan['reachable']}."}
    (out/'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    rows="".join(f"<tr><td>{i+1}</td><td>{s['task']}</td><td>{s['pos']}</td><td>{s['distance']}</td></tr>" for i,s in enumerate(plan['order']))
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-016 로봇 경로</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-016 · 로봇 협업 동선/경로 생성</h1><p>{result['cell']}</p><p>{result['summary_ko']}</p>
<img src='path.svg' style='max-width:100%;border:1px solid #ddd'>
<table><thead><tr><th>순서</th><th>작업</th><th>위치</th><th>이동거리(셀)</th></tr></thead><tbody>{rows}</tbody></table>
<p>복귀거리: {plan['return_distance']}셀 / 총 {plan['total_distance_m']}m / 예상 {plan['estimated_time_sec']}초</p></body></html>""", encoding='utf-8')
    md=["# AX-016 로봇 경로 생성 리포트","",f"- 셀: {result['cell']}",f"- 요약: {result['summary_ko']}","","| 순서 | 작업 | 위치 | 이동거리(셀) |","|---:|---|---|---:|"]
    for i,s in enumerate(plan['order']): md.append(f"| {i+1} | {s['task']} | {s['pos']} | {s['distance']} |")
    (out/'report.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    return result
