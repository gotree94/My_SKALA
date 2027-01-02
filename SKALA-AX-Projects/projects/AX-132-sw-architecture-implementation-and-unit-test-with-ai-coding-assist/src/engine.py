from __future__ import annotations
import json
from pathlib import Path

GENERATED_IMPL = r"""# generated_order_service.py (AI 코딩 보조 생성 산출물)
from __future__ import annotations

ALLOWED_TRANSITIONS = {
    "created": {"paid", "cancelled"},
    "paid": {"shipped", "cancelled"},
    "shipped": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}
DISCOUNT_RATES = {"silver": 0.05, "gold": 0.1, "platinum": 0.2}


def create_order(payload: dict) -> dict:
    items = payload.get("items") or []
    customer_id = payload.get("customer_id")
    if not customer_id:
        return {"status": "error", "reason": "missing_customer"}
    if not items:
        return {"status": "error", "reason": "empty_items"}
    total = 0
    for it in items:
        qty = int(it.get("qty", 0))
        price = float(it.get("price", 0))
        if qty <= 0 or price < 0:
            return {"status": "error", "reason": "invalid_item"}
        total += qty * price
    return {"status": "ok", "total": total, "item_count": len(items)}


def transition_status(payload: dict) -> dict:
    current = payload.get("current")
    nxt = payload.get("next")
    allowed = ALLOWED_TRANSITIONS.get(current)
    if allowed is None:
        return {"status": "error", "reason": "unknown_status"}
    if nxt not in allowed:
        return {"status": "error", "reason": "invalid_transition"}
    return {"status": "ok", "next": nxt}


def apply_discount(payload: dict) -> dict:
    amount = payload.get("amount")
    tier = payload.get("tier")
    if amount is None or float(amount) < 0:
        return {"status": "error", "reason": "invalid_amount"}
    if tier not in DISCOUNT_RATES:
        return {"status": "error", "reason": "unknown_tier"}
    rate = DISCOUNT_RATES[tier]
    discounted = float(amount) * (1 - rate)
    if rate > 0.3:
        rate = 0.3
        discounted = float(amount) * 0.7
    return {"status": "ok", "discounted": discounted, "rate": rate}
"""


def _load_funcs():
    ns: dict = {}
    exec(GENERATED_IMPL, ns)
    return {k: ns[k] for k in ("create_order", "transition_status", "apply_discount")}


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    funcs = _load_funcs()
    req_results = []
    total = passed = failed = 0
    for req in data.get("requirements", []):
        cases_out = []
        for case in req.get("cases", []):
            total += 1
            fn = funcs.get(case.get("func"))
            if fn is None:
                ok = False
                actual = {"status": "error", "reason": "missing_function"}
            else:
                actual = fn(case.get("input", {}))
                ok = actual == case.get("expect")
            if ok:
                passed += 1
            else:
                failed += 1
            cases_out.append({
                "name": case.get("name"),
                "func": case.get("func"),
                "input": case.get("input"),
                "expected": case.get("expect"),
                "actual": actual,
                "pass": ok,
            })
        req_results.append({
            "req_id": req.get("id"),
            "name": req.get("name"),
            "desc": req.get("desc"),
            "case_count": len(cases_out),
            "pass_count": sum(1 for c in cases_out if c["pass"]),
            "fail_count": sum(1 for c in cases_out if not c["pass"]),
            "cases": cases_out,
        })

    overall = "PASS" if failed == 0 else "FAIL"
    result = {
        "module": data.get("module", ""),
        "requirement_count": len(req_results),
        "total_cases": total,
        "passed": passed,
        "failed": failed,
        "overall": overall,
        "requirements": req_results,
        "summary_ko": f"{data.get('module','')} AI 코딩보조 구현/단위테스트: 요구사항 {len(req_results)}건, 케이스 {total}건 중 {passed}건 통과/{failed}건 실패 -> {overall}.",
    }

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "generated_order_service.py").write_text(GENERATED_IMPL, encoding="utf-8")
    test_lines = [
        "# generated_test_order_service.py (AI 코딩 보조 생성 산출물)",
        "import unittest",
        "from generated_order_service import create_order, transition_status, apply_discount",
        "",
        "",
        "class GeneratedTest(unittest.TestCase):",
    ]
    for req in req_results:
        for c in req["cases"]:
            safe = (req['req_id'] + '_' + c['name']).lower()
            safe = ''.join(ch if ch.isalnum() else '_' for ch in safe)
            test_lines.append(f"    def test_{safe}(self):")
            test_lines.append(f"        self.assertEqual({c['func']}({c['input']!r}), {c['expected']!r})")
            test_lines.append("")
    test_lines += ["if __name__ == '__main__':", "    unittest.main()"]
    (out / "generated_test_order_service.py").write_text("\n".join(test_lines) + "\n", encoding="utf-8")

    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# AX-132 SW아키텍처 구현 및 단위 테스트(AI 코딩 보조) 리포트",
        "",
        f"- 모듈: {result['module']}",
        f"- 종합: **{overall}** ({passed}/{total} 통과)",
        f"- 요약: {result['summary_ko']}",
        "",
        "## 요구사항별 결과",
        "",
        "| REQ | 요구사항 | 케이스 | 통과 | 실패 |",
        "|---|---|---:|---:|---:|",
    ]
    for r in req_results:
        md.append(f"| {r['req_id']} | {r['name']} | {r['case_count']} | {r['pass_count']} | {r['fail_count']} |")
    md += ["", "## 케이스 상세", "", "| REQ | 케이스 | 함수 | 결과 |", "|---|---|---|---|"]
    for r in req_results:
        for c in r["cases"]:
            md.append(f"| {r['req_id']} | {c['name']} | `{c['func']}` | {'PASS' if c['pass'] else 'FAIL'} |")
    md += ["", "## 생성 산출물", "", "- `output/generated_order_service.py` (AI 보조 생성 구현)", "- `output/generated_test_order_service.py` (AI 보조 생성 단위테스트)"]
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    rows = "".join(f"<tr><td>{r['req_id']}</td><td>{r['name']}</td><td>{r['case_count']}</td><td>{r['pass_count']}</td><td>{r['fail_count']}</td></tr>" for r in req_results)
    detail = "".join(f"<tr><td>{r['req_id']}</td><td>{c['name']}</td><td><code>{c['func']}</code></td><td class=\"{'PASS' if c['pass'] else 'FAIL'}\">{'PASS' if c['pass'] else 'FAIL'}</td><td><code>{c['expected']}</code></td><td><code>{c['actual']}</code></td></tr>" for r in req_results for c in r['cases'])
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-132 구현/단위테스트</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:8px 0 18px}}th,td{{border:1px solid #d9e2ec;padding:6px;font-size:13px}}th{{background:#f0f4f8}}.PASS{{color:#2e7d32;font-weight:700}}.FAIL{{color:#c62828;font-weight:700}}</style></head>
<body><h1>AX-132 SW아키텍처 구현 및 단위 테스트 (AI 코딩 보조)</h1>
<p><b>모듈:</b> {result['module']} / <b>종합:</b> <span class="{overall}">{overall}</span> ({passed}/{total})</p><p>{result['summary_ko']}</p>
<h2>요구사항별 결과</h2><table><thead><tr><th>REQ</th><th>요구사항</th><th>케이스</th><th>통과</th><th>실패</th></tr></thead><tbody>{rows}</tbody></table>
<h2>케이스 상세</h2><table><thead><tr><th>REQ</th><th>케이스</th><th>함수</th><th>결과</th><th>기대</th><th>실제</th></tr></thead><tbody>{detail}</tbody></table>
<h2>생성 산출물</h2><ul><li>generated_order_service.py</li><li>generated_test_order_service.py</li></ul>
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
