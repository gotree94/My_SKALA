from __future__ import annotations
import json
from collections import defaultdict
from pathlib import Path


def analyze(modules: list[dict], desired: list[str]) -> dict:
    by_name = {m["name"]: m for m in modules}
    layers = defaultdict(list)
    deps = []
    inbound = defaultdict(int)
    outbound = defaultdict(int)
    for m in modules:
        layers[m.get("layer","unknown")].append(m["name"])
        for imp in m.get("imports", []):
            deps.append({"from": m["name"], "to": imp, "kind": "import"})
            outbound[m["name"]] += 1
            if imp in by_name:
                inbound[imp] += 1
        for ext in m.get("calls_external", []):
            deps.append({"from": m["name"], "to": ext, "kind": "external_call"})
            outbound[m["name"]] += 1

    findings = []
    for m in modules:
        name = m["name"]
        loc = int(m.get("loc", 0))
        out = outbound[name]
        if loc >= 500:
            findings.append({"module": name, "severity": "HIGH", "type": "대형 모듈", "detail": f"LOC {loc} (>=500). 책임 분리 필요.", "req":"모듈 분해/책임 경계 명세"})
        if out >= 4:
            findings.append({"module": name, "severity": "HIGH", "type": "높은 결합도", "detail": f"의존성 {out}개. 변경 파급 위험.", "req":"인터페이스/포트 분리"})
        if m.get("layer") == "presentation" and m.get("db_access"):
            findings.append({"module": name, "severity": "HIGH", "type": "계층 위반", "detail": "프레젠테이션 계층의 직접 DB 접근.", "req":"계층 분리(서비스/리포지토리 경유)"})
        if m.get("layer") == "integration" and not m.get("calls_external"):
            findings.append({"module": name, "severity": "MED", "type": "연동 명세 불명확", "detail": "integration 레이어이나 외부 호출 명세 없음.", "req":"외부 인터페이스 계약 명세"})
        for iss in m.get("issues", []):
            findings.append({"module": name, "severity": "MED", "type": "코드스멜", "detail": iss, "req":"리팩터링 요구사항화"})
        if m.get("db_access") and m.get("layer") not in ("data","batch"):
            findings.append({"module": name, "severity": "HIGH", "type": "데이터 접근 산재", "detail": f"{m.get('layer')} 계층에서 DB 직접 접근.", "req":"데이터 접근 계층 일원화"})
    table_owners = defaultdict(list)
    for m in modules:
        for t in m.get("tables", []):
            table_owners[t].append(m["name"])
    for t, owners in table_owners.items():
        if len(owners) > 1:
            findings.append({"module": ",".join(owners), "severity":"MED","type":"공유 테이블 결합","detail":f"테이블 {t} 공동 접근({', '.join(owners)})","req":"소유권/접근 경계 명세"})

    reqs = []
    rid = 1
    def add_req(area, statement, rationale, priority):
        nonlocal rid
        reqs.append({"id": f"AR-{rid:02d}", "area": area, "statement": statement, "rationale": rationale, "priority": priority})
        rid += 1
    layer_names = list(layers.keys())
    add_req("계층 구조", "프레젠테이션/애플리케이션/데이터/연동 계층 의존 방향을 단방향으로 강제한다.", f"현행 레이어: {', '.join(sorted(layer_names))}", "HIGH")
    add_req("외부 연동", "외부 시스템 호출은 integration 어댑터로 격리하고 타임아웃/재시도/서킷브레이커를 명세한다.", "외부 연동 결합 및 장애 전파 방지", "HIGH")
    add_req("데이터 소유권", "테이블 소유 모듈을 단일화하고 타 모듈은 API/도메인 서비스로만 접근한다.", "공유 테이블 결합 제거", "HIGH")
    if any(f["type"]=="높은 결합도" for f in findings):
        add_req("의존성 관리", "OrderService의 외부 의존을 포트/인터페이스로 추상화하고 의존성 개수를 제한한다.", "고결합 모듈 발견", "HIGH")
    if any(f["type"]=="대형 모듈" for f in findings):
        add_req("모듈 분해", "500 LOC 이상 모듈을 유스케이스 단위로 분해하고 단일 책임을 명세한다.", "대형 모듈 발견", "MED")
    add_req("테스트 용이성", "핵심 유스케이스에 대해 계약 테스트/단위 테스트 기준(커버리지·경계조건)을 명세한다.", "회귀 방지", "MED")
    add_req("관측성", "서비스 간 호출에 상관관계 ID, 구조화 로그, 핵심 지표(지연/에러율)를 표준화한다.", "통합/운영 가시성", "MED")

    metrics = []
    for m in modules:
        name=m["name"]
        metrics.append({"module":name,"layer":m.get("layer"),"loc":m.get("loc",0),"fan_out":outbound[name],"fan_in":inbound.get(name,0),"endpoints":len(m.get("endpoints",[])),"tables":len(m.get("tables",[]))})
    metrics.sort(key=lambda x:(-x["fan_out"]-x["fan_in"], -x["loc"]))

    risk = "HIGH" if any(f["severity"]=="HIGH" for f in findings) else ("MED" if findings else "LOW")
    return {
        "modules": metrics,
        "layers": {k: sorted(v) for k,v in sorted(layers.items())},
        "dependencies": deps,
        "findings": findings,
        "requirements": reqs,
        "risk": risk,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    a = analyze(data.get("modules", []), data.get("desired_quality", []))
    result = {
        "system": data.get("system",""),
        "module_count": len(data.get("modules",[])),
        "dependency_count": len(a["dependencies"]),
        "finding_count": len(a["findings"]),
        "high_finding_count": sum(1 for f in a["findings"] if f["severity"]=="HIGH"),
        "requirement_count": len(a["requirements"]),
        "risk": a["risk"],
        "layers": a["layers"],
        "modules": a["modules"],
        "dependencies": a["dependencies"],
        "findings": a["findings"],
        "requirements": a["requirements"],
        "desired_quality": data.get("desired_quality",[]),
        "summary_ko": f"{data.get('system','')} As-Is 분석: 모듈 {len(data.get('modules',[]))}개, 의존 {len(a['dependencies'])}건, 이슈 {len(a['findings'])}건(HIGH {sum(1 for f in a['findings'] if f['severity']=='HIGH')}), 도출 요구사항 {len(a['requirements'])}건 (위험 {a['risk']}).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out/"results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# AX-131 현행 아키텍처 요구사항(AI 코드분석) 리포트","",
        f"- 시스템: {result['system']}",
        f"- 위험도: **{result['risk']}**",
        f"- 요약: {result['summary_ko']}","",
        "## 레이어 구성","",
    ]
    for k,v in result["layers"].items():
        md.append(f"- **{k}**: {', '.join(v)}")
    md += ["","## 모듈 메트릭","","| 모듈 | 레이어 | LOC | Fan-in | Fan-out | API | Tables |","|---|---|---:|---:|---:|---:|---:|"]
    for m in result["modules"]:
        md.append(f"| {m['module']} | {m['layer']} | {m['loc']} | {m['fan_in']} | {m['fan_out']} | {m['endpoints']} | {m['tables']} |")
    md += ["","## 발견 이슈","","| 심각도 | 모듈 | 유형 | 상세 | 요구사항 |","|---|---|---|---|---|"]
    for f in result["findings"]:
        md.append(f"| {f['severity']} | {f['module']} | {f['type']} | {f['detail']} | {f['req']} |")
    md += ["","## 도출 요구사항","","| ID | 영역 | 우선순위 | 요구사항 | 근거 |","|---|---|---|---|---|"]
    for r in result["requirements"]:
        md.append(f"| {r['id']} | {r['area']} | {r['priority']} | {r['statement']} | {r['rationale']} |")
    (out/"report.md").write_text("\n".join(md)+"\n", encoding="utf-8")

    mod_rows = "".join(f"<tr><td>{m['module']}</td><td>{m['layer']}</td><td>{m['loc']}</td><td>{m['fan_in']}</td><td>{m['fan_out']}</td><td>{m['endpoints']}</td><td>{m['tables']}</td></tr>" for m in result["modules"])
    f_rows = "".join(f"<tr><td>{f['severity']}</td><td>{f['module']}</td><td>{f['type']}</td><td>{f['detail']}</td><td>{f['req']}</td></tr>" for f in result["findings"])
    r_rows = "".join(f"<tr><td>{r['id']}</td><td>{r['area']}</td><td>{r['priority']}</td><td>{r['statement']}</td><td>{r['rationale']}</td></tr>" for r in result["requirements"])
    layers_html = "".join(f"<li><b>{k}</b>: {', '.join(v)}</li>" for k,v in result["layers"].items())
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-131 As-Is 아키텍처 분석</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:8px 0 18px}}th,td{{border:1px solid #d9e2ec;padding:6px;font-size:13px;vertical-align:top}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-131 현행 아키텍처 요구사항 도출 (AI 코드분석)</h1>
<p><b>시스템:</b> {result['system']} / <b>위험도:</b> {result['risk']}</p><p>{result['summary_ko']}</p>
<h2>레이어 구성</h2><ul>{layers_html}</ul>
<h2>모듈 메트릭</h2><table><thead><tr><th>모듈</th><th>레이어</th><th>LOC</th><th>Fan-in</th><th>Fan-out</th><th>API</th><th>Tables</th></tr></thead><tbody>{mod_rows}</tbody></table>
<h2>발견 이슈</h2><table><thead><tr><th>심각도</th><th>모듈</th><th>유형</th><th>상세</th><th>요구사항</th></tr></thead><tbody>{f_rows}</tbody></table>
<h2>도출 요구사항</h2><table><thead><tr><th>ID</th><th>영역</th><th>우선순위</th><th>요구사항</th><th>근거</th></tr></thead><tbody>{r_rows}</tbody></table>
</body></html>"""
    (out/"report.html").write_text(html, encoding="utf-8")
    return result
