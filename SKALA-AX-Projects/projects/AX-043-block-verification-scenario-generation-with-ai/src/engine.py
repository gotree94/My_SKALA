from __future__ import annotations
import json
from pathlib import Path


def gen_scenarios(block: dict) -> list:
    name = block["name"]
    proto = block.get("protocol", "generic")
    width = int(block.get("data_width", 8))
    fifo = bool(block.get("has_fifo", False))
    rst = bool(block.get("has_reset", True))
    maxv = (1 << width) - 1
    sc = []

    sc.append({"id": f"{name}-TC01", "category": "정상", "name": "기본 동작 전송",
               "stimulus": f"유효 데이터 1프레임 정상 인가", "check": "출력 데이터/핸드셰이크 일치"})
    sc.append({"id": f"{name}-TC02", "category": "정상", "name": "연속 다중 전송",
               "stimulus": f"연속 8프레임 백투백 전송", "check": "순서·데이터 무손실 확인"})
    sc.append({"id": f"{name}-TC03", "category": "경계", "name": "데이터 상한값",
               "stimulus": f"데이터 = {maxv} (2^{width}-1)", "check": "오버플로/포화 처리 확인"})
    sc.append({"id": f"{name}-TC04", "category": "경계", "name": "데이터 하한값",
               "stimulus": "데이터 = 0", "check": "제로 처리 확인"})
    if rst:
        sc.append({"id": f"{name}-TC05", "category": "리셋", "name": "동작 중 비동기 리셋",
                   "stimulus": "전송 중 rst_n 하강", "check": "출력/상태 초기화, X/Z 전파 없음"})
    if fifo:
        sc.append({"id": f"{name}-TC06", "category": "백프레셔", "name": "FIFO Full 백프레셔",
                   "stimulus": "full 상태에서 추가 write 인가", "check": "ready deassert, 데이터 손실 없음"})
        sc.append({"id": f"{name}-TC07", "category": "백프레셔", "name": "FIFO Empty read",
                   "stimulus": "empty 상태에서 read 인가", "check": "valid deassert, 언더런 없음"})
    if proto == "axi":
        sc.append({"id": f"{name}-TC08", "category": "프로토콜", "name": "AXI out-of-order/urst 조합",
                   "stimulus": "MID 변경 및 버스트 길이 변경 전송", "check": "프로토콜 규칙·응답 순서 준수"})
    sc.append({"id": f"{name}-TC09", "category": "에러", "name": "비정상 valid/ready 타이밍",
               "stimulus": "valid without ready 유지", "check": "데이터 홀드 및 타임아웃 없음"})
    return sc


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    blocks = []
    for b in data.get("blocks", []):
        s = gen_scenarios(b)
        cats = {}
        for x in s:
            cats[x["category"]] = cats.get(x["category"], 0) + 1
        blocks.append({"name": b["name"], "protocol": b.get("protocol", "generic"),
                       "scenario_count": len(s), "category_coverage": cats, "scenarios": s})
    total = sum(b["scenario_count"] for b in blocks)
    result = {
        "project": data.get("project", ""), "block_count": len(blocks),
        "scenario_count": total, "blocks": blocks,
        "summary_ko": f"{data.get('project','')} 검증 시나리오 생성: {len(blocks)}개 블록, 총 {total}개 시나리오(정상/경계/리셋/백프레셔/에러 포함).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{b['name']}</td><td>{x['id']}</td><td>{x['category']}</td><td>{x['name']}</td><td>{x['stimulus']}</td><td>{x['check']}</td></tr>"
        for b in blocks for x in b["scenarios"]
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-043 검증 시나리오</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-043 · 블록 검증 시나리오 생성</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>블록</th><th>ID</th><th>범주</th><th>시나리오</th><th>자극</th><th>체크포인트</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-043 블록 검증 시나리오 리포트", "", f"- 요약: {result['summary_ko']}", ""]
    for b in blocks:
        md += [f"## {b['name']} ({b['protocol']})", "", "| ID | 범주 | 시나리오 | 자극 | 체크 |", "|---|---|---|---|---|"]
        for x in b["scenarios"]:
            md.append(f"| {x['id']} | {x['category']} | {x['name']} | {x['stimulus']} | {x['check']} |")
        md.append("")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
