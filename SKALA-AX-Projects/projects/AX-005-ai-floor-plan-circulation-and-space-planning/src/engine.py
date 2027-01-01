from __future__ import annotations
import math
from .model import FloorInput, Placement

def _rects(placements):
    return {p.room_id:p for p in placements}

def _dist(a:Placement,b:Placement):
    ax,ay=a.x+a.w/2,a.y+a.h/2; bx,by=b.x+b.w/2,b.y+b.h/2
    return math.hypot(ax-bx, ay-by)

def evaluate(inp: FloorInput, pls: list[Placement]):
    area_ok = all(abs(p.w*p.h - next(r.area for r in inp.rooms if r.id==p.room_id)) <= next(r.area for r in inp.rooms if r.id==p.room_id)*0.25 for p in pls)
    inside = all(p.x>=0 and p.y>=0 and p.x+p.w<=inp.width+1e-6 and p.y+p.h<=inp.depth+1e-6 for p in pls)
    overlap=False
    for i,a in enumerate(pls):
        for b in pls[i+1:]:
            if not (a.x+a.w<=b.x+1e-6 or b.x+b.w<=a.x+1e-6 or a.y+a.h<=b.y+1e-6 or b.y+b.h<=a.y+1e-6): overlap=True
    m=_rects(pls); adj=0; total=0
    for r in inp.rooms:
        for t in r.adjacency:
            if t in m and r.id in m:
                total+=1; d=_dist(m[r.id], m[t]); adj += max(0.0, 1.0 - d/ (max(inp.width,inp.depth)))
    adj_score = (adj/total*100) if total else 100.0
    # simple corridor proxy: distance from center to corridor band at middle
    corridor_y = inp.depth/2
    circ = sum(abs((p.y+p.h/2)-corridor_y) for p in pls)/max(1,len(pls))
    score = max(0, 100 - (0 if inside else 30) - (0 if not overlap else 40) - (0 if area_ok else 10) + adj_score*0.2 - circ*0.5)
    return {"inside":inside,"overlap_free":not overlap,"area_ok":area_ok,"adjacency_score":round(adj_score,1),"circulation_index":round(circ,2),"score":round(score,1)}

def generate(inp: FloorInput):
    rooms=sorted(inp.rooms, key=lambda r:(r.zone, -r.area))
    y0=0.0; x=0.0; row_h=0.0; pls=[]
    # two zones: public bottom, private top
    zones = {}
    for r in rooms: zones.setdefault(r.zone, []).append(r)
    zone_names=list(zones.keys())
    band_h = inp.depth/len(zone_names)
    candidates=[]
    for rev in [False, True]:
        pls=[]
        for zi, z in enumerate(zone_names):
            items = list(zones[z]);
            if rev and zi%2==1: items=list(reversed(items))
            x=0.0; y=zi*band_h; row_h=0.0
            for r in items:
                ratio=1.3
                w=min(inp.width-x, max(3.0, math.sqrt(r.area*ratio)))
                h=min(band_h-0.5, max(3.0, r.area/max(1.0,w)))
                if x+w>inp.width+1e-6: x=0.0; y+=row_h+0.3; row_h=0.0
                if y+h> (zi+1)*band_h+1e-6: h=max(2.5,(zi+1)*band_h-y-0.2)
                pls.append(Placement(r.id,r.name,round(x,2),round(y,2),round(w,2),round(h,2),r.zone))
                x+=w+0.3; row_h=max(row_h,h)
        metrics=evaluate(inp,pls)
        candidates.append({"id":"A" if not rev else "B","name":"존 배치안 A" if not rev else "존 배치안 B","placements":[p.to_dict() for p in pls],"metrics":metrics})
    candidates.sort(key=lambda c:c['metrics']['score'], reverse=True)
    return candidates
