from __future__ import annotations
import json
from pathlib import Path


def generate_procedure(d: dict) -> str:
    lg = d.get("logic", {})
    params = ", ".join(d.get("params", []))
    return (
        f"DELIMITER $$\n"
        f"CREATE PROCEDURE {d['name']}({params})\n"
        f"BEGIN\n"
        f"    UPDATE {lg['table']}\n"
        f"    SET {lg['set_col']} = '{lg['set_value']}'\n"
        f"    WHERE {lg['key']} = {lg['key_param']}\n"
        f"      AND {lg['guard_col']} = '{lg['guard_value']}';\n"
        f"END$$\n"
        f"DELIMITER ;"
    )


def generate_trigger(d: dict) -> str:
    au = d.get("audit", {})
    return (
        f"DELIMITER $$\n"
        f"CREATE TRIGGER {d['name']}\n"
        f"{d.get('timing','AFTER')} {d.get('event','UPDATE')} ON {d['table']}\n"
        f"FOR EACH ROW\n"
        f"BEGIN\n"
        f"    INSERT INTO {au['table']} ({au['order_col']}, {au['old_col']}, {au['new_col']}, {au['time_col']})\n"
        f"    VALUES (NEW.id, OLD.status, NEW.status, NOW());\n"
        f"END$$\n"
        f"DELIMITER ;"
    )


def simulate(ev: dict, defs: dict) -> dict:
    kind = defs.get(ev["def"], {}).get("type")
    if kind == "PROCEDURE":
        ok = ev.get("status") == "CREATED"
        actual = "UPDATED" if ok else "SKIPPED"
    elif kind == "TRIGGER":
        ok = bool(ev.get("changed"))
        actual = "AUDIT_WRITTEN" if ok else "NO_ACTION"
    else:
        ok, actual = False, "UNKNOWN_DEF"
    return {"def": ev["def"], "expect": ev["expect"], "actual": actual, "pass": actual == ev["expect"]}


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    tables = data.get("tables", {})
    defs = {d["id"]: d for d in data.get("definitions", [])}
    generated = []
    for d in data.get("definitions", []):
        sql = generate_procedure(d) if d["type"] == "PROCEDURE" else generate_trigger(d)
        # static checks
        checks = {
            "name_unique": sum(1 for x in defs.values() if x["name"] == d["name"]) == 1,
            "guard_present": (d["type"] != "PROCEDURE") or ("guard_col" in d.get("logic", {})),
            "delimiter_present": "DELIMITER $$" in sql and "DELIMITER ;" in sql,
        }
        if d["type"] == "TRIGGER":
            checks["trigger_timing_valid"] = d.get("timing") in ("BEFORE", "AFTER")
            checks["audit_table_defined"] = d.get("audit", {}).get("table") in tables
        generated.append({
            "id": d["id"], "type": d["type"], "name": d["name"], "intent": d["intent"],
            "sql": sql, "checks": checks, "valid": all(checks.values()),
        })

    sims = [simulate(ev, defs) for ev in data.get("test_events", [])]
    sim_pass = sum(1 for s in sims if s["pass"])
    valid = sum(1 for g in generated if g["valid"])
    overall = "PASS" if valid == len(generated) and sim_pass == len(sims) else "FAIL"
    result = {
        "dialect": data.get("dialect", "SQL"),
        "definition_count": len(generated),
        "valid_count": valid,
        "test_total": len(sims),
        "test_passed": sim_pass,
        "overall": overall,
        "definitions": generated,
        "tests": sims,
        "summary_ko": (
            f"{data.get('dialect','SQL')} 프로시저/트리거 SQL 생성: {len(generated)}건 중 {valid}건 정적검증, "
            f"동작시험 {sim_pass}/{len(sims)} 통과 -> {overall}."
        ),
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "generated_routines.sql").write_text("\n\n".join(g["sql"] for g in generated) + "\n", encoding="utf-8")

    md = ["# AX-127 생성형 AI 프로시저/트리거 SQL 리포트", "",
          f"- 방언: {result['dialect']} / 종합: **{overall}**", f"- 요약: {result['summary_ko']}", ""]
    for g in generated:
        md += [f"## {g['id']} {g['type']} {g['name']} — {g['intent']}", "",
               f"- 정적검증: {'PASS' if g['valid'] else 'FAIL'}", "", "```sql", g["sql"], "```", ""]
    md += ["## 동작 시험", "", "| 정의 | 기대 | 실제 | 결과 |", "|---|---|---|---|"]
    for s in sims:
        md.append(f"| {s['def']} | {s['expect']} | {s['actual']} | {'PASS' if s['pass'] else 'FAIL'} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    sections = "".join(
        f"<h3>{g['id']} {g['type']} {g['name']} <span class=\"{'PASS' if g['valid'] else 'FAIL'}\">{'PASS' if g['valid'] else 'FAIL'}</span></h3>"
        f"<p>{g['intent']}</p><pre>{g['sql']}</pre>" for g in generated
    )
    trows = "".join(f"<tr><td>{s['def']}</td><td>{s['expect']}</td><td>{s['actual']}</td><td class=\"{'PASS' if s['pass'] else 'FAIL'}\">{'PASS' if s['pass'] else 'FAIL'}</td></tr>" for s in sims)
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-127 프로시저/트리거 SQL</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}pre{{background:#f4f7fa;padding:12px;border:1px solid #d9e2ec;overflow:auto}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}.PASS{{color:#2e7d32;font-weight:700}}.FAIL{{color:#c62828;font-weight:700}}</style></head>
<body><h1>AX-127 생성형 AI 프로시저/트리거 SQL 생성</h1><p>{result['summary_ko']}</p>{sections}
<h2>동작 시험</h2><table><thead><tr><th>정의</th><th>기대</th><th>실제</th><th>결과</th></tr></thead><tbody>{trows}</tbody></table>
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
