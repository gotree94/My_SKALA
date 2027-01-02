from __future__ import annotations
import json
from pathlib import Path


def qty(item: dict) -> dict:
    mode = item.get("unit_basis", "count")
    waste = float(item.get("waste_rate", 0))
    if mode == "area":
        base_q = float(item["length_m"]) * float(item["width_m"]) * int(item.get("count", 1))
        unit = "m2"
    elif mode == "volume":
        base_q = float(item["length_m"]) * float(item["width_m"]) * float(item["thickness_m"]) * int(item.get("count", 1))
        unit = "m3"
    elif mode == "length":
        base_q = float(item["length_m"]) * int(item.get("count", 1))
        unit = "m"
    else:
        base_q = float(item.get("count", 1))
        unit = item.get("unit", "EA")
    net = round(base_q, 3)
    gross = round(base_q * (1 + waste), 3)
    price = float(item.get("unit_price_krw", 0))
    amount = round(gross * price)
    return {
        "code": item.get("code"), "name": item["name"], "spec": item.get("spec", ""),
        "basis": mode, "net_qty": net, "waste_rate": waste, "gross_qty": gross,
        "unit": unit, "unit_price_krw": price, "amount_krw": amount,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    items = [qty(it) for it in data.get("items", [])]
    subtotal = sum(x["amount_krw"] for x in items)
    vat = round(subtotal * 0.1)
    contingency_rate = float(data.get("contingency_rate", 0.05))
    contingency = round(subtotal * contingency_rate)
    total = subtotal + vat + contingency
    top = sorted(items, key=lambda x: -x["amount_krw"])[:3]
    result = {
        "project": data.get("project", ""),
        "item_count": len(items),
        "items": items,
        "subtotal_krw": subtotal, "vat_krw": vat,
        "contingency_rate": contingency_rate, "contingency_krw": contingency,
        "total_krw": total,
        "top_items": [x["name"] for x in top],
        "summary_ko": f"{data.get('project','')} BOQ: {len(items)}개 항목, 소계 {subtotal:,}원 / 부가세 {vat:,}원 / 예비비 {contingency:,}원 / 총 {total:,}원. 최대 비중: {top[0]['name']}({top[0]['amount_krw']:,}원).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{x['code']}</td><td>{x['name']}</td><td>{x['spec']}</td><td>{x['net_qty']}</td><td>{x['waste_rate']*100:.0f}%</td><td>{x['gross_qty']} {x['unit']}</td><td>{x['unit_price_krw']:,}</td><td>{x['amount_krw']:,}</td></tr>"
        for x in items
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-038 BOQ 견적</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-038 · 건축자재 수량 산정·견적서</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>코드</th><th>항목</th><th>규격</th><th>순수량</th><th>로스</th><th>발주수량</th><th>단가(원)</th><th>금액(원)</th></tr></thead><tbody>{rows}</tbody></table>
<p><b>소계 {subtotal:,}원 | 부가세 {vat:,}원 | 예비비({contingency_rate*100:.0f}%) {contingency:,}원 | 합계 {total:,}원</b></p></body></html>""", encoding="utf-8")
    md = [f"# AX-038 건축자재 수량 산정·견적서", "", f"- 프로젝트: {result['project']}", f"- 요약: {result['summary_ko']}", "", "| 코드 | 항목 | 순수량 | 로스 | 발주수량 | 단가 | 금액 |", "|---|---|---:|---:|---:|---:|---:|"]
    for x in items:
        md.append(f"| {x['code']} | {x['name']} | {x['net_qty']} | {x['waste_rate']*100:.0f}% | {x['gross_qty']} {x['unit']} | {x['unit_price_krw']:,} | {x['amount_krw']:,} |")
    md += ["", f"**소계 {subtotal:,}원 / 부가세 {vat:,}원 / 예비비 {contingency:,}원 / 총계 {total:,}원**"]
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
