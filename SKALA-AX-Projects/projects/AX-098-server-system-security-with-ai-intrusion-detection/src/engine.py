from __future__ import annotations
import json
import math
from pathlib import Path

CONFIG = json.loads(r'''["rules", "서버 시스템 침해탐지 구현", "호스트", [["ids_enabled", "IDS 활성", "eq", "Y", "침해탐지 에이전트 활성화"], ["log_retention", "로그보관(일)", "gte", "90", "로그 보관 기간 90일 이상"], ["patch_current", "패치최신", "eq", "Y", "보안 패치 적용"], ["baseline_hash", "기준해시", "eq", "Y", "핵심 파일 무결성 기준 등록"]], null]''')


def _mean(vals):
    return sum(vals) / len(vals) if vals else 0.0


def _std(vals):
    if len(vals) < 2:
        return 0.0
    m = _mean(vals)
    return math.sqrt(sum((x - m) ** 2 for x in vals) / len(vals))


def _z(val, m, s, direction):
    if s == 0:
        return (10.0 if val > m else 0.0) if direction == "high" else (10.0 if val < m else 0.0)
    z = (val - m) / s
    return z if direction == "high" else -z


def _render(out, result):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    overall = result.get("overall", "PASS")
    css = "body{font-family:'Malgun Gothic',sans-serif;margin:24px}table{border-collapse:collapse;width:100%;margin:8px 0 18px}th,td{border:1px solid #d9e2ec;padding:7px;font-size:13px;vertical-align:top}th{background:#f0f4f8}.FAIL,.고위험{color:#c62828;font-weight:700}.WARN,.주의{color:#ef6c00;font-weight:700}.PASS,.정상{color:#2e7d32;font-weight:700}"
    md = [f"# {result['title']} 리포트", "", f"- 대상: {result['system']}", f"- 종합: **{overall}**",
          f"- 요약: {result['summary_ko']}", ""]
    html = [f"<!doctype html><html lang=ko><head><meta charset=utf-8><title>{result['title']}</title><style>{css}</style></head><body>",
            f"<h1>{result['title']}</h1><p><b>대상:</b> {result['system']} / <b>종합:</b> <span class='{overall}'>{overall}</span></p><p>{result['summary_ko']}</p>"]
    for sec in result.get("sections", []):
        md += [f"## {sec['heading']}", "", "| " + " | ".join(sec["columns"]) + " |",
               "|" + "|".join("---" for _ in sec["columns"]) + "|"]
        for row in sec["rows"]:
            md.append("| " + " | ".join(str(x) for x in row) + " |")
        md.append("")
        html.append(f"<h2>{sec['heading']}</h2><table><thead><tr>" +
                    "".join(f"<th>{c}</th>" for c in sec["columns"]) + "</tr></thead><tbody>")
        for row in sec["rows"]:
            html.append("<tr>" + "".join(f"<td>{x}</td>" for x in row) + "</tr>")
        html.append("</tbody></table>")
    html.append("</body></html>")
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")
    (out / "report.html").write_text("\n".join(html), encoding="utf-8")


def _anomaly(data, cfg):
    metrics = cfg[3]
    baseline_n = int(data.get("baseline_runs", 6))
    threshold = float(data.get("zscore_threshold", cfg[4]))
    rows = []
    total = 0
    failed = 0
    for ent in data.get("entities", []):
        runs = ent.get("runs", [])
        base = runs[:baseline_n]
        test = runs[baseline_n:]
        stats = {k: (_mean([float(r.get(k, 0)) for r in base]), _std([float(r.get(k, 0)) for r in base]))
                 for k, _, _, _ in metrics}
        hits = []
        for r in test:
            mlist = []
            mz = 0.0
            for k, label, direction, _ in metrics:
                m, s = stats[k]
                z = _z(float(r.get(k, 0)), m, s, direction)
                if z >= threshold:
                    mlist.append(f"{label}({r.get(k)},z={z:.1f})")
                    mz = max(mz, z)
            if mlist:
                hits.append((r.get("ts"), "높음" if mz >= threshold * 2 else "중간", "; ".join(mlist)))
        verdict = "FAIL" if len(hits) >= 2 or any(h[1] == "높음" for h in hits) else ("WARN" if hits else "PASS")
        total += len(hits)
        if verdict == "FAIL":
            failed += 1
        rows.append([ent.get("id"), ent.get("name"), len(test), len(hits), verdict])
    overall = "FAIL" if failed else ("WARN" if total else "PASS")
    detail = [(e.get("id"), h[0], h[1], h[2]) for e in data.get("entities", [])
              for h in _entity_hits(e, metrics, baseline_n, threshold)]
    result = {
        "title": f"{cfg[1]} AI 이상탐지", "system": data.get("system", ""), "mode": "anomaly",
        "threshold": threshold, "overall": overall,
        "stats": {"entity_count": len(rows), "anomaly_count": total, "failed_count": failed},
        "summary_ko": f"{data.get('system','')}: 대상 {len(rows)}건, 이상 {total}건, FAIL {failed}건 -> {overall}.",
        "sections": [
            {"heading": "대상별 판정", "columns": ["ID", "대상", "시험구간", "이상건수", "판정"], "rows": rows},
            {"heading": "이상 상세", "columns": ["ID", "시각", "심각도", "지표"], "rows": detail or [["-", "-", "-", "이상 없음"]]},
        ],
    }
    return result


def _entity_hits(ent, metrics, baseline_n, threshold):
    runs = ent.get("runs", [])
    base, test = runs[:baseline_n], runs[baseline_n:]
    stats = {k: (_mean([float(r.get(k, 0)) for r in base]), _std([float(r.get(k, 0)) for r in base]))
             for k, _, _, _ in metrics}
    hits = []
    for r in test:
        mlist, mz = [], 0.0
        for k, label, direction, _ in metrics:
            m, s = stats[k]
            z = _z(float(r.get(k, 0)), m, s, direction)
            if z >= threshold:
                mlist.append(f"{label}({r.get(k)},z={z:.1f})")
                mz = max(mz, z)
        if mlist:
            hits.append((r.get("ts"), "높음" if mz >= threshold * 2 else "중간", "; ".join(mlist)))
    return hits


def _scoring(data, cfg):
    metrics = cfg[3]
    threshold = float(data.get("threshold", cfg[4]))
    wsum = sum(m[3] for m in metrics) or 1.0
    rows = []
    for it in data.get("items", []):
        contrib = []
        for k, label, direction, ref in metrics:
            val = float(it.get(k, 0))
            norm = min(val / ref, 1.0) if direction == "high" else min(1.0 - val / ref, 1.0)
            norm = max(0.0, norm)
            contrib.append((norm, label))
        score = round(sum(c * w for (c, _), w in zip(contrib, [m[3] for m in metrics])) / wsum, 3)
        grade = "고위험" if score >= threshold else ("주의" if score >= threshold * 0.7 else "정상")
        drivers = [lb for _, lb in sorted(contrib, key=lambda x: -x[0])[:2]]
        action = {"고위험": "집중 점검/설계 재검토 및 조치 계획 수립",
                  "주의": "모니터링 강화 및 개선 항목 반영",
                  "정상": "현행 기준 유지"}[grade]
        rows.append((score, [it.get("id"), it.get("name"), score, grade, ", ".join(drivers), action]))
    rows.sort(key=lambda x: -x[0])
    high = sum(1 for _, r in rows if r[3] == "고위험")
    overall = "FAIL" if high else ("WARN" if any(r[3] == "주의" for _, r in rows) else "PASS")
    result = {
        "title": f"{cfg[1]} AI 위험평가", "system": data.get("system", ""), "mode": "scoring",
        "threshold": threshold, "overall": overall,
        "stats": {"item_count": len(rows), "high_count": high},
        "summary_ko": f"{data.get('system','')}: 평가 {len(rows)}건, 고위험 {high}건"
                      + (f", 최고 {rows[0][1][1]}({rows[0][0]})" if rows else "") + f" -> {overall}.",
        "sections": [
            {"heading": "평가 결과", "columns": ["ID", "대상", "점수", "등급", "주요요인", "조치"],
             "rows": [r for _, r in rows]},
        ],
    }
    return result


def _eval_op(actual, op, value):
    if op == "eq":
        return str(actual) == str(value)
    if op == "neq":
        return str(actual) != str(value)
    if op in ("gte", "lte"):
        try:
            a = float(actual)
        except (TypeError, ValueError):
            return False
        v = float(str(value).replace("Y", "1").replace("N", "0"))
        return a >= v if op == "gte" else a <= v
    return True


def _rules(data, cfg):
    rules = cfg[3]
    rows, findings = [], []
    for it in data.get("items", []):
        fails = []
        for field, label, op, value, advice in rules:
            actual = it.get(field, "")
            if not _eval_op(actual, op, value):
                fails.append(label)
                findings.append([it.get("id"), it.get("name"), label, str(actual), advice])
        rows.append([it.get("id"), it.get("name"), len(fails), "FAIL" if fails else "PASS",
                     ", ".join(fails) or "-"])
    fail_cnt = sum(1 for r in rows if r[3] == "FAIL")
    overall = "FAIL" if fail_cnt else "PASS"
    result = {
        "title": f"{cfg[1]} AI 규칙점검", "system": data.get("system", ""), "mode": "rules",
        "overall": overall,
        "stats": {"item_count": len(rows), "finding_count": len(findings), "fail_count": fail_cnt},
        "summary_ko": f"{data.get('system','')}: 점검 {len(rows)}건, 미준수 {fail_cnt}건, 발견 {len(findings)}건 -> {overall}.",
        "sections": [
            {"heading": "점검 결과", "columns": ["ID", "대상", "미준수", "판정", "항목"], "rows": rows},
            {"heading": "발견 및 조치 권고", "columns": ["ID", "대상", "항목", "실제값", "조치"],
             "rows": findings or [["-", "-", "-", "-", "이상 없음"]]},
        ],
    }
    return result


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    cfg = CONFIG
    mode = cfg[0]
    result = {"anomaly": _anomaly, "scoring": _scoring, "rules": _rules}[mode](data, cfg)
    result["summary_ko"] = result["summary_ko"].replace(" -> " + result["overall"], "")
    _render(out_dir, result)
    return result
