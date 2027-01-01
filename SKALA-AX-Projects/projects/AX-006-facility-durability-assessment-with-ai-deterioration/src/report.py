from __future__ import annotations
import html, json
from pathlib import Path

def _e(v): return html.escape(str(v))

def write_reports(result: dict, out_dir: str):
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    rows="".join(f"<tr><td>{_e(c['name'])}</td><td>{c['deterioration_index']}</td><td>{_e(c['grade'])}</td><td>{c['remaining_life_years']}</td><td>{_e(c['priority'])}</td><td>{_e('; '.join(c['actions']))}</td></tr>" for c in result['components'])
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-006 내구성 평가</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px;font-size:13px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-006 · 시설물 내구성 평가</h1><p>{_e(result['facility_name'])} (점검일 { _e(result['inspection_date']) })</p>
<p>{_e(result['summary_ko'])}</p>
<table><thead><tr><th>부재</th><th>열화지수</th><th>등급</th><th>잔여수명(년)</th><th>우선순위</th><th>권고 조치</th></tr></thead><tbody>{rows}</tbody></table>
</body></html>""", encoding='utf-8')
    md=[f"# AX-006 시설물 내구성 평가 리포트","",f"- 시설물: {result['facility_name']}",f"- 점검일: {result['inspection_date']}",f"- 평균 열화지수: {result['average_index']}",f"- 요약: {result['summary_ko']}","",
        "| 부재 | 열화지수 | 등급 | 잔여수명(년) | 우선순위 | 권고 조치 |","|---|---:|:---:|---:|---|---|"]
    for c in result['components']: md.append(f"| {c['name']} | {c['deterioration_index']} | {c['grade']} | {c['remaining_life_years']} | {c['priority']} | {'; '.join(c['actions'])} |")
    (out/'report.md').write_text("\n".join(md)+"\n",encoding='utf-8')
    (out/'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')