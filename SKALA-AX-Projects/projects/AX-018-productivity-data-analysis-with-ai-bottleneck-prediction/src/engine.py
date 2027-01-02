from __future__ import annotations
import json
from pathlib import Path


def analyze(d: dict) -> dict:
    procs = d["processes"]
    takt = float(d.get("takt_sec", 60))
    max_cycle = max(p["cycle_sec"] for p in procs)
    rows = []
    for p in procs:
        cycle = float(p["cycle_sec"])
        wait = float(p.get("wait_sec", 0))
        down = float(p.get("downtime_min_per_shift", 0))
        wip = float(p.get("wip", 0))
        util = min(1.5, cycle / takt)  # >1 means over takt
        cap_per_shift = int((8 * 3600) / cycle) if cycle > 0 else 0
        bottleneck_score = round((cycle / max_cycle) * 45 + (wait / max(1, max_cycle)) * 20 + (down / 60) * 20 + min(wip, 50) * 0.3, 1)
        reasons = []
        if cycle >= max_cycle:
            reasons.append("최대 사이클타임(병목 후보)")
        if util > 1:
            reasons.append(f"TAKT 초과(이론 용량 부족, util {util:.2f})")
        if wait > 30:
            reasons.append("대기시간 큼")
        if down > 20:
            reasons.append("다운타임 큼")
        if wip > 20:
            reasons.append("WIP 적체")
        if not reasons:
            reasons.append("안정")
        rows.append({
            **p,
            "utilization_vs_takt": round(util, 3),
            "capacity_per_shift": cap_per_shift,
            "bottleneck_score": bottleneck_score,
            "reasons": reasons,
            "recommendation": "병렬설비/작업분할/자동화 검토" if cycle >= max_cycle else ("정비/예방보전 강화" if down > 20 else "표준작업/버퍼 조정"),
        })
    rows.sort(key=lambda x: -x["bottleneck_score"])
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    top = rows[0]
    result = {
        "line": d.get("line", ""),
        "takt_sec": takt,
        "processes": rows,
        "bottleneck": top["name"],
        "summary_ko": f"병목 공정은 '{top['name']}'(점수 {top['bottleneck_score']}). 라인 TAKT {takt}s 대비 최대 사이클 {max_cycle}s.",
    }
    return result


def run(input_path: str, out_dir: str):
    d = json.loads(Path(input_path).read_text(encoding="utf-8"))
    result = analyze(d)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows_html = "".join(
        f"<tr><td>{r['rank']}</td><td>{r['name']}</td><td>{r['cycle_sec']}</td><td>{r['wait_sec']}</td><td>{r['downtime_min_per_shift']}</td><td>{r['wip']}</td><td>{r['bottleneck_score']}</td><td>{'; '.join(r['reasons'])}</td><td>{r['recommendation']}</td></tr>"
        for r in result["processes"]
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-018 병목 분석</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-018 · 생산성 병목 분석</h1><p>{result['line']}</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>순위</th><th>공정</th><th>사이클(s)</th><th>대기(s)</th><th>다운타임(분/shift)</th><th>WIP</th><th>병목점수</th><th>사유</th><th>권고</th></tr></thead><tbody>{rows_html}</tbody></table>
</body></html>""", encoding="utf-8")
    md = ["# AX-018 생산성 병목 분석 리포트", "", f"- 라인: {result['line']}", f"- 요약: {result['summary_ko']}", "", "| 순위 | 공정 | 사이클(s) | 대기(s) | 다운타임(분) | WIP | 병목점수 | 권고 |", "|---:|---|---:|---:|---:|---:|---:|---|"]
    for r in result["processes"]:
        md.append(f"| {r['rank']} | {r['name']} | {r['cycle_sec']} | {r['wait_sec']} | {r['downtime_min_per_shift']} | {r['wip']} | {r['bottleneck_score']} | {r['recommendation']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
