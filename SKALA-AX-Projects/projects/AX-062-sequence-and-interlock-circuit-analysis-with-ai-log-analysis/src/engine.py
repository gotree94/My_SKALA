from __future__ import annotations
import json
from pathlib import Path


def analyze(data: dict) -> dict:
    expected = data.get("expected_sequence", [])
    log = data.get("event_log", [])
    raw_interlocks = data.get("interlock_conditions", {})
    interlocks = {k: v for k, v in raw_interlocks.items()} if isinstance(raw_interlocks, dict) else {i["condition"]: i for i in raw_interlocks}

    events = []
    issues = []
    seq_pos = 0
    for e in log:
        step = e.get("step")
        ts = e.get("ts", "")
        conds = e.get("conditions", {})
        ev = {"ts": ts, "step": step, "status": e.get("status", "OK"), "notes": []}

        # sequence order check
        if expected and step in expected:
            exp_idx = expected.index(step)
            if exp_idx < seq_pos:
                ev["notes"].append("시퀀스 역전/중복")
                issues.append({"ts": ts, "type": "시퀀스 위반", "detail": f"{step} 순서 역전"})
            else:
                seq_pos = max(seq_pos, exp_idx)
        # condition check
        for cname, ok in conds.items():
            if not ok:
                rule = interlocks.get(cname, {})
                reason = rule.get("reason", f"{cname} 미충족")
                ev["notes"].append(f"인터록: {reason}")
                issues.append({"ts": ts, "type": "인터록 발동", "detail": reason})
        if e.get("status") == "ABORT":
            ev["notes"].append("시퀀스 중단(ABORT)")
            issues.append({"ts": ts, "type": "비정상 중단", "detail": f"{step}에서 ABORT"})
        events.append(ev)
    return {
        "system": data.get("system", ""), "event_count": len(events),
        "issue_count": len(issues), "issues": issues, "events": events,
        "summary_ko": f"{data.get('system','')} 시퀀스·인터록 분석: {len(events)}이벤트 중 이상 {len(issues)}건" +
                      ("(주요: " + issues[0]["type"] + " - " + issues[0]["detail"] + ")" if issues else "(정상)") + ".",
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    result = analyze(data)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{e['ts']}</td><td>{e['step']}</td><td>{e['status']}</td><td>{', '.join(e['notes']) or '-'}</td></tr>"
        for e in result["events"]
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-062 시퀀스·인터록</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-062 · 시퀀스·인터록 회로분석</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>시각</th><th>단계</th><th>상태</th><th>분석</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-062 시퀀스·인터록 분석 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 시각 | 유형 | 상세 |", "|---|---|---|"]
    for i in result["issues"]:
        md.append(f"| {i['ts']} | {i['type']} | {i['detail']} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
