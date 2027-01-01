from __future__ import annotations
import html, json
from pathlib import Path
from .model import FloorInput

COLORS={"public":"#8ecae6","private":"#b7e4c7","service":"#ffd6a5"}

def _svg(inp:FloorInput, cand:dict, size=520):
    pad=20; scale=(size-2*pad)/max(inp.width,inp.depth)
    def sx(x): return pad+x*scale
    def sy(y): return size-pad-y*scale
    parts=[f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">']
    parts.append(f'<rect x="{sx(0):.1f}" y="{sy(inp.depth):.1f}" width="{inp.width*scale:.1f}" height="{inp.depth*scale:.1f}" fill="#fff" stroke="#333" stroke-width="2"/>')
    cy=inp.depth/2; cw=inp.corridor_width
    parts.append(f'<rect x="{sx(0):.1f}" y="{sy(cy+cw/2):.1f}" width="{inp.width*scale:.1f}" height="{cw*scale:.1f}" fill="#eee" stroke="#aaa" stroke-dasharray="4,3"/>')
    for p in cand['placements']:
        color=COLORS.get(p['zone'],"#ddd")
        parts.append(f'<rect x="{sx(p["x"]):.1f}" y="{sy(p["y"]+p["h"]):.1f}" width="{p["w"]*scale:.1f}" height="{p["h"]*scale:.1f}" fill="{color}" stroke="#333"/>')
        parts.append(f'<text x="{sx(p["x"]+p["w"]/2):.1f}" y="{sy(p["y"]+p["h"]/2):.1f}" font-size="10" text-anchor="middle">{html.escape(p["name"])}</text>')
    parts.append('</svg>'); return "\n".join(parts)

def write_reports(inp:FloorInput, cands:list[dict], out_dir:str):
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    rows="".join(f"<tr><td>{html.escape(c['name'])}</td><td>{c['metrics']['score']}</td><td>{c['metrics']['adjacency_score']}</td><td>{c['metrics']['circulation_index']}</td><td>{'예' if c['metrics']['overlap_free'] else '아니오'}</td></tr>" for c in cands)
    cards="".join(f"<div class='card'><h2>{html.escape(c['name'])}</h2>{_svg(inp,c)}<p>점수 {c['metrics']['score']} / 인접성 {c['metrics']['adjacency_score']} / 동선지수 {c['metrics']['circulation_index']}</p></div>" for c in cands)
    (out/"report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-005 평면안</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px;background:#f5f7fa}}.card{{background:#fff;padding:16px;margin:12px 0;border-radius:10px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}svg{{max-width:520px;width:100%;height:auto;border:1px solid #ddd}}</style></head>
<body><h1>AX-005 · AI 평면안/동선 계획</h1><p>{html.escape(inp.name)} ({inp.width}m×{inp.depth}m)</p>
<table><thead><tr><th>안</th><th>점수</th><th>인접성</th><th>동선지수</th><th>겹침없음</th></tr></thead><tbody>{rows}</tbody></table>{cards}</body></html>""", encoding='utf-8')
    md=[f"# AX-005 평면안 리포트","",f"- 층: {inp.name} ({inp.width}m x {inp.depth}m)","", "| 안 | 점수 | 인접성 | 동선지수 | 겹침없음 |","|---|---:|---:|---:|---|"]
    for c in cands: md.append(f"| {c['name']} | {c['metrics']['score']} | {c['metrics']['adjacency_score']} | {c['metrics']['circulation_index']} | {'예' if c['metrics']['overlap_free'] else '아니오'} |")
    (out/"report.md").write_text("\n".join(md)+"\n",encoding='utf-8')
    (out/"results.json").write_text(json.dumps({"input":inp.to_dict(),"candidates":cands}, ensure_ascii=False, indent=2), encoding='utf-8')
