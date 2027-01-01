from __future__ import annotations
import html, json
from pathlib import Path

def _e(v): return html.escape(str(v))

def write_reports(result: dict, out_dir: str):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    rows = "".join(f"<tr><td>{_e(i['severity'])}</td><td>{_e(i['code'])}</td><td>{_e(i['location'])}</td><td>{_e(i['message'])}</td><td>{_e(i['suggestion'])}</td></tr>" for i in result["issues"]) or "<tr><td colspan=5>이슈 없음</td></tr>"
    (out/"report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-004 도면 검토</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-004 · 설계도서/도면 AI 검토</h1><p>{_e(result['project_name'])} · 점수 {result['score']}/100</p><p>{_e(result['summary_ko'])}</p>
<table><thead><tr><th>심각도</th><th>코드</th><th>위치</th><th>내용</th><th>권고</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-004 도면 검토 리포트","",f"- 프로젝트: {result['project_name']}",f"- 점수: {result['score']}/100",f"- 요약: {result['summary_ko']}","", "## 이슈 목록","","| 심각도 | 코드 | 위치 | 내용 | 권고 |","|---|---|---|---|---|"]
    for i in result["issues"]: md.append(f"| {i['severity']} | {i['code']} | {i['location']} | {i['message']} | {i['suggestion']} |")
    (out/"report.md").write_text("\n".join(md)+"\n", encoding="utf-8")
    (out/"results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
