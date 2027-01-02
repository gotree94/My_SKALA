from __future__ import annotations
import json
import re
from pathlib import Path

FK = {
    ("orders", "customers"): "orders.customer_id = customers.id",
    ("order_items", "orders"): "order_items.order_id = orders.id",
    ("order_items", "products"): "order_items.product_id = products.id",
}


def _resolve_cols(cols: list[str], tables: dict) -> list[str]:
    out = []
    for c in cols:
        if '.' in c:
            out.append(c)
        else:
            for t in tables:
                if c in tables[t]:
                    out.append(f"{t}.{c}")
                    break
            else:
                out.append(c)
    return out


def generate(q: dict, tables: dict) -> dict:
    joined = q.get("joins", [])
    present = set(joined)
    edges = [(child, parent, cond) for (child, parent), cond in FK.items()
             if child in present and parent in present]
    errors = []
    if joined and not edges:
        errors.append("조인 조건을 추론할 수 없음(FK 정의 부족)")

    select_cols = []
    if q.get("select"):
        select_cols = _resolve_cols(q["select"], tables)
    elif q.get("aggregates") or q.get("group_by"):
        select_cols = list(q.get("group_by", []))
        for a in q.get("aggregates", []):
            select_cols.append(f"{a['func']}({a['col']}) AS {a['alias']}")
    else:
        select_cols = [f"{t}.*" for t in joined] or ["*"]

    for c in select_cols:
        m = re.match(r"(\w+)\.(\w+)", c)
        if m and m.group(2) != '*' and m.group(2) not in tables.get(m.group(1), []):
            errors.append(f"존재하지 않는 컬럼: {c}")

    children = {c for c, _, _ in edges}
    roots = [tb for tb in joined if tb not in children]
    root = roots[0] if roots else joined[0]
    sql = f"SELECT {', '.join(select_cols)}\nFROM {root}"
    added = {root}
    remaining = list(edges)
    while True:
        progressed = False
        for child, parent, cond in remaining:
            if parent in added and child not in added:
                sql += f"\nJOIN {child} ON {cond}"
                added.add(child)
                progressed = True
            elif child in added and parent not in added:
                sql += f"\nJOIN {parent} ON {cond}"
                added.add(parent)
                progressed = True
        remaining = [(c, p, cd) for c, p, cd in remaining if not (c in added and p in added)]
        if not progressed or not remaining:
            break
    if len(added) < len(joined):
        errors.append("고립된 테이블 존재: " + ", ".join(tb for tb in joined if tb not in added))

    if q.get("where"):
        sql += f"\nWHERE {q['where']}"
    if q.get("group_by"):
        sql += f"\nGROUP BY {', '.join(q['group_by'])}"
    sql = (f"CREATE VIEW {q.get('name','v_result')} AS\n" + sql + ";"
           if q.get("type") == "VIEW" else sql + ";")

    checks = {
        "join_condition_present": (not joined) or bool(edges),
        "no_select_star": "*" not in sql.replace(".*", ""),
        "valid_columns": not any("존재하지 않는 컬럼" in e for e in errors),
        "view_has_name": (q.get("type") != "VIEW") or bool(q.get("name")),
        "all_tables_connected": len(added) == len(joined),
    }
    return {
        "id": q.get("id"),
        "type": q.get("type"),
        "intent": q.get("intent", ""),
        "sql": sql,
        "join_conditions": [cond for _, _, cond in edges],
        "errors": errors,
        "checks": checks,
        "valid": all(checks.values()) and not errors,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    tables = data.get("tables", {})
    generated = [generate(q, tables) for q in data.get("queries", [])]
    valid = sum(1 for g in generated if g["valid"])
    result = {
        "dialect": data.get("dialect", "SQL"),
        "table_count": len(tables),
        "query_count": len(generated),
        "valid_count": valid,
        "queries": generated,
        "summary_ko": f"{data.get('dialect','SQL')} 조인/뷰 SQL 생성: {len(generated)}건 중 {valid}건 정적검증 통과 (테이블 {len(tables)}개).",
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "generated_queries.sql").write_text("\n\n".join(g["sql"] for g in generated) + "\n", encoding="utf-8")

    md = ["# AX-128 생성형 AI 조인/뷰 SQL 리포트", "",
          f"- 방언: {result['dialect']} / 요약: {result['summary_ko']}", ""]
    for g in generated:
        md += [f"## {g['id']} ({g['type']}) — {g['intent']}", "",
               f"- 정적검증: {'PASS' if g['valid'] else 'FAIL'} ({', '.join(k for k, v in g['checks'].items() if not v) or 'all ok'})",
               "", "```sql", g["sql"], "```", ""]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")

    sections = "".join(
        f"<h3>{g['id']} ({g['type']}) <span class=\"{'PASS' if g['valid'] else 'FAIL'}\">{'PASS' if g['valid'] else 'FAIL'}</span></h3>"
        f"<p>{g['intent']}</p><pre>{g['sql']}</pre>"
        + (f"<ul>{''.join('<li>' + e + '</li>' for e in g['errors'])}</ul>" if g['errors'] else "")
        for g in generated
    )
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-128 조인/뷰 SQL</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}pre{{background:#f4f7fa;padding:12px;border:1px solid #d9e2ec;overflow:auto}}.PASS{{color:#2e7d32;font-weight:700}}.FAIL{{color:#c62828;font-weight:700}}</style></head>
<body><h1>AX-128 생성형 AI 조인/뷰 SQL 생성</h1><p>{result['summary_ko']}</p>{sections}</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
