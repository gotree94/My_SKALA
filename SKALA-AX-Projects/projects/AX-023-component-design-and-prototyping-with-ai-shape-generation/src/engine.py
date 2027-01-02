from __future__ import annotations
import json, math
from pathlib import Path

MAT = {
    "PLA": {"density": 1.24e-6, "yield_mpa": 50, "ename": "PLA"},
    "ABS": {"density": 1.04e-6, "yield_mpa": 40, "ename": "ABS"},
    "AL6061": {"density": 2.70e-6, "yield_mpa": 240, "ename": "AL6061"},
    "STEEL": {"density": 7.85e-6, "yield_mpa": 250, "ename": "STEEL"},
}

def _box(x,y,z, dx,dy,dz):
    # returns list of triangles (n, (p1,p2,p3))
    x2,y2,z2=x+dx,y+dy,z+dz
    faces=[
        ((0,0,-1), [(x,y,z),(x2,y2,z),(x2,y,z)]), ((0,0,-1),[(x,y,z),(x,y2,z),(x2,y2,z)]),
        ((0,0,1),  [(x,y,z2),(x2,y,z2),(x2,y2,z2)]), ((0,0,1),[(x,y,z2),(x2,y2,z2),(x,y2,z2)]),
        ((0,-1,0), [(x,y,z),(x2,y,z),(x2,y,z2)]), ((0,-1,0),[(x,y,z),(x2,y,z2),(x,y,z2)]),
        ((0,1,0),  [(x,y2,z),(x2,y2,z2),(x2,y2,z)]), ((0,1,0),[(x,y2,z),(x,y2,z2),(x2,y2,z2)]),
        ((-1,0,0), [(x,y,z),(x,y,z2),(x,y2,z2)]), ((-1,0,0),[(x,y,z),(x,y2,z2),(x,y2,z)]),
        ((1,0,0),  [(x2,y,z),(x2,y2,z2),(x2,y,z2)]), ((1,0,0),[(x2,y,z),(x2,y2,z),(x2,y2,z2)]),
    ]
    return faces

def _tri_prism_rib(w, t, h, d):
    # triangular rib in corner between base and vertical plate: right angle at (0,t,t)
    # prism along y (depth)
    p1=(t,t,t); p2=(t+h_rib(t,h),t,t); p3=(t,t,t+h_rib(t,h))
    # limit rib size
    rs=min(h-t*2, w-t*2, h*0.4)
    if rs<=5: return []
    p1=(t,t,t); p2=(t+rs,t,t); p3=(t,t,t+rs)
    q1=(t,t+d,t); q2=(t+rs,t+d,t); q3=(t,t+d,t+rs)
    # two triangular faces + 3 quads
    faces=[
        ((0,-1,0), [p1,p3,p2]), # front (y=t?) actually on y=t plane
        ((0,1,0),  [q1,q2,q3]),
        ((0,0,-1), [p1,p2,q2]), ((0,0,-1),[p1,q2,q1]),
        ((-1,0,0), [p1,q1,q3]), ((-1,0,0),[p1,q3,p3]),
    ]
    # hypotenuse
    # normal approx
    nx,ny,nz=1,0,1
    l=math.sqrt(nx*nx+nz*nz); nx,nz=nx/l,nz/l
    faces += [((nx,0,nz), [p2,p3,q3]), ((nx,0,nz), [p2,q3,q2])]
    return faces

def h_rib(t,h):
    return min(h-t*2, h*0.4)

def generate_variant(name, req):
    w=float(req['width_mm']); h=float(req['height_mm']); d=float(req['depth_mm']); t=float(req['thickness_mm'])
    hole=float(req.get('hole_dia_mm',8))
    mat=MAT.get(req.get('material','PLA'), MAT['PLA'])
    faces=[]
    # base plate
    faces += _box(0,0,0, w,d,t)
    # vertical plate at back
    faces += _box(0,0,t, t,d,h-t)
    volume = w*d*t + t*d*(h-t)  # mm3 approx
    # variant features
    cutouts=[]
    if name=='ribbed':
        rs=min(h-t*2, w-t*2, h*0.45)
        if rs>5:
            faces += _tri_prism_rib(w,t,h,d)
            volume += 0.5*rs*rs*d
            # no mass reduction, stiffness gain
    elif name=='lightweight':
        # pockets: reduce volume by cutting two rectangular pockets in base/vertical (represented as mass reduction)
        pw=max(5,w-3*t); pd=max(5,d-2*t); ph=max(2,t*0.5)
        pocket_vol = (pw*pd*ph) * 0.6  # two shallow pockets
        volume -= pocket_vol
        cutouts=[{"type":"pocket","count":2,"saved_mm3":round(pocket_vol,1)}]
    mass_g = volume * mat['density'] * 1000  # kg? density kg/mm3? use g: mm3 * g/mm3
    # actually density g/mm3
    mass_g = volume * (mat['density']*1000)  # mat density given as kg/mm3? wait
    # fix: PLA 1.24 g/cm3 = 0.00124 g/mm3
    dens_g_mm3 = {"PLA":0.00124,"ABS":0.00104,"AL6061":0.00270,"STEEL":0.00785}.get(req.get('material','PLA'),0.00124)
    mass_g = volume * dens_g_mm3

    # rough stiffness/strength score (cantilever bracket, load at top of vertical)
    load=float(req.get('load_n',100))
    # second moment approx for vertical plate section (rect b=d, h=t)
    I = d*(t**3)/12
    defl = (load*(h**3))/(3*mat['yield_mpa']*1000*I + 1e-9)  # not physically exact, but relative
    # adjust by variant
    stiff_factor = 1.0
    if name=='ribbed': stiff_factor=1.35
    if name=='lightweight': stiff_factor=0.9
    rel_defl = defl / stiff_factor
    stress_mpa = (6*load*h)/(d*(t**2)*stiff_factor + 1e-9)
    safety = (mat['yield_mpa'])/max(stress_mpa,0.01)

    mfg = req.get('manufacturing','3d_print')
    mfg_score = {"3d_print": {"solid":70,"ribbed":75,"lightweight":85},
                 "cnc": {"solid":85,"ribbed":70,"lightweight":55}}.get(mfg,{}).get(name,70)
    score = round((min(safety,3)/3)*35 + (1/max(rel_defl,0.001))*0.5 + mfg_score*0.3 + (1/max(mass_g,1))*100*0.2,2)
    # normalize score simpler
    score = round(min(100, (min(safety,2)/2)*40 + mfg_score*0.3 + (30 if name=='lightweight' else (25 if name=='ribbed' else 20)) + max(0,10-mass_g/50)),1)
    return {
        "variant":name, "material":req.get('material','PLA'), "volume_mm3":round(volume,1), "mass_g":round(mass_g,2),
        "est_max_stress_mpa":round(stress_mpa,2), "safety_factor":round(safety,2), "relative_deflection":round(rel_defl,4),
        "manufacturability":mfg_score, "score":score, "cutouts":cutouts, "faces":faces,
        "dims":{"w":w,"h":h,"d":d,"t":t,"hole_dia":hole}
    }

def write_stl(faces, path):
    lines=["solid part"]
    for n,tri in faces:
        lines.append(f"  facet normal {n[0]} {n[1]} {n[2]}")
        lines.append("    outer loop")
        for p in tri:
            lines.append(f"      vertex {p[0]} {p[1]} {p[2]}")
        lines.append("    endloop")
        lines.append("  endfacet")
    lines.append("endsolid part")
    Path(path).write_text("\n".join(lines), encoding="utf-8")

def write_svg(v, path):
    w,h,d,t=v['dims']['w'],v['dims']['h'],v['dims']['d'],v['dims']['t']
    pad=30; scale=2
    sw=int(w*scale+pad*2); sh=int(h*scale+pad*2)
    def sx(x): return pad+x*scale
    def sy(y): return pad+(h-y)*scale
    parts=[f"<svg xmlns='http://www.w3.org/2000/svg' width='{sw}' height='{sh}' font-family='Malgun Gothic' font-size='12'>",
           f"<rect width='100%' height='100%' fill='#fbfdff'/>",
           f"<text x='{pad}' y='18'>AX-023 형상: {v['variant']} ({v['material']})</text>",
           # side view L bracket
           f"<rect x='{sx(0)}' y='{sy(t)}' width='{w*scale}' height='{t*scale}' fill='#c7d2fe' stroke='#334155'/>",
           f"<rect x='{sx(0)}' y='{sy(h)}' width='{t*scale}' height='{(h-t)*scale}' fill='#a5b4fc' stroke='#334155'/>"]
    if v['variant']=='ribbed':
        rs=min(h-t*2, w-t*2, h*0.45)
        pts=f"{sx(t)},{sy(t)} {sx(t+rs)},{sy(t)} {sx(t)},{sy(t+rs)}"
        parts.append(f"<polygon points='{pts}' fill='#fca5a5' stroke='#991b1b'/>")
    if v['variant']=='lightweight':
        parts.append(f"<rect x='{sx(t*1.5)}' y='{sy(t-2)}' width='{(w-3*t)*scale}' height='{(t*0.4)*scale}' fill='#fbfdff' stroke='#64748b' stroke-dasharray='4'/>")
    # dims
    parts.append(f"<line x1='{sx(0)}' y1='{sy(-5)}' x2='{sx(w)}' y2='{sy(-5)}' stroke='#111'/><text x='{sx(w/2)-10}' y='{sy(-8)}'>W={w}</text>")
    parts.append(f"<line x1='{sx(-5)}' y1='{sy(0)}' x2='{sx(-5)}' y2='{sy(h)}' stroke='#111'/><text x='2' y='{sy(h/2)}'>H={h}</text>")
    parts.append(f"<text x='{pad}' y='{sh-8}'>mass={v['mass_g']}g SF={v['safety_factor']} score={v['score']}</text>")
    parts.append("</svg>")
    Path(path).write_text('\n'.join(parts), encoding='utf-8')

def run(input_path, out_dir):
    req=json.loads(Path(input_path).read_text(encoding='utf-8'))
    variants=[generate_variant(n, req) for n in ['solid','ribbed','lightweight']]
    variants.sort(key=lambda x:-x['score'])
    best=variants[0]
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    # export best stl and all svgs
    write_stl(best['faces'], out/f"best_{best['variant']}.stl")
    for v in variants:
        write_svg(v, out/f"{v['variant']}.svg")
        # don't store faces in json
    safe=[]
    for v in variants:
        vv={k:val for k,val in v.items() if k!='faces'}
        safe.append(vv)
    result={"part":req.get('part_name','bracket'),"requirements":req,"variants":safe,"best":safe[0]['variant'],
            "summary_ko":f"3개 형상 후보 생성. 최적: {safe[0]['variant']} (점수 {safe[0]['score']}, 질량 {safe[0]['mass_g']}g, 안전계수 {safe[0]['safety_factor']}). STL/SVG 산출."}
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    rows="".join(f"<tr><td>{v['variant']}</td><td>{v['mass_g']}</td><td>{v['est_max_stress_mpa']}</td><td>{v['safety_factor']}</td><td>{v['manufacturability']}</td><td>{v['score']}</td></tr>" for v in safe)
    imgs="".join(f"<div style='display:inline-block;margin:8px'><div>{v['variant']}</div><img src='{v['variant']}.svg' width='260'></div>" for v in safe)
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-023 형상 생성</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-023 · AI 형상 생성/시제품</h1><p>{result['part']}</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>형상</th><th>질량(g)</th><th>응력(MPa)</th><th>안전계수</th><th>제작성</th><th>점수</th></tr></thead><tbody>{rows}</tbody></table>
<h2>형상 후보</h2>{imgs}<p>최적 형상 STL: best_{best['variant']}.stl</p></body></html>""",encoding='utf-8')
    md=["# AX-023 형상 생성 리포트","",f"- 부품: {result['part']}",f"- 요약: {result['summary_ko']}","","| 형상 | 질량(g) | 응력(MPa) | 안전계수 | 제작성 | 점수 |","|---|---:|---:|---:|---:|---:|"]
    for v in safe: md.append(f"| {v['variant']} | {v['mass_g']} | {v['est_max_stress_mpa']} | {v['safety_factor']} | {v['manufacturability']} | {v['score']} |")
    (out/'report.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    return result
