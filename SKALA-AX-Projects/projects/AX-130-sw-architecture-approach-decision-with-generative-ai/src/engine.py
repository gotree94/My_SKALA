from __future__ import annotations
import json
from pathlib import Path

CRITERIA = ["운영단순성", "확장성", "배포독립성", "데이터일관성", "개발생산성", "비용효율"]

# 후보 아키텍처 접근법별 기준 적합도(0~5) + 제약 조건 매칭 규칙
APPROACHES = {
    "모놀리식(단일 배포)": {
        "scores": {"운영단순성": 5, "확장성": 2, "배포독립성": 1, "데이터일관성": 5, "개발생산성": 4, "비용효율": 5},
        "fit": "소규모 팀·초기 검증·강한 트랜잭션 일관성에 적합",
        "risk": "규모 확대 시 변경 충돌 및 배포 병목",
        "stack": ["단일 애플리케이션", "단일 RDB", "수직 확장"],
    },
    "모듈러 모놀리식": {
        "scores": {"운영단순성": 4, "확장성": 3, "배포독립성": 2, "데이터일관성": 5, "개발생산성": 4, "비용효율": 4},
        "fit": "중간 규모 팀·도메인 경계를 먼저 잡고 단일 배포로 운영 단순성 유지",
        "risk": "모듈 간 경계가 무너지면 모놀리식으로 퇴행",
        "stack": ["도메인 모듈 분리", "단일 RDB", "모듈 내 계약 테스트"],
    },
    "마이크로서비스": {
        "scores": {"운영단순성": 1, "확장성": 5, "배포독립성": 5, "데이터일관성": 2, "개발생산성": 2, "비용효율": 2},
        "fit": "대규모 트래픽·다수 독립 팀·서비스별 탄력 확장 필요 시",
        "risk": "분산 트랜잭션·운영 복잡도·관측성 인프라 부담",
        "stack": ["서비스별 DB", "API Gateway", "메시지 큐", "컨테이너 오케스트레이션"],
    },
    "이벤트 기반(Events-Driven)": {
        "scores": {"운영단순성": 2, "확장성": 5, "배포독립성": 4, "데이터일관성": 2, "개발생산성": 3, "비용효율": 3},
        "fit": "비동기 통합·서비스 결합도 완화·최종 일관성 허용 도메인",
        "risk": "이벤트 순서/중복 처리, 최종 일관성 디버깅 난이도",
        "stack": ["이벤트 브로커", "아웃박스 패턴", "멱등 소비자"],
    },
    "서버리스": {
        "scores": {"운영단순성": 4, "확장성": 5, "배포독립성": 4, "데이터일관성": 3, "개발생산성": 4, "비용효율": 4},
        "fit": "간헐적/스파이크 트래픽·소규모 팀·운영 부담 최소화",
        "risk": "콜드스타트, 벤더 종속, 장시간 트랜잭션 제약",
        "stack": ["FaaS", "관리형 API", "관리형 DB/큐"],
    },
}


def constraint_hints(c: dict) -> list[str]:
    hints = []
    team = int(c.get("team_size", 5))
    rps = int(c.get("traffic_rps", 100))
    consistency = c.get("data_consistency", "strong")
    deploy = c.get("deploy_frequency", "weekly")
    if team <= 10:
        hints.append(f"팀 규모 {team}인: 운영/분산 복잡도가 낮은 접근법 우선")
    if rps >= 1000:
        hints.append(f"트래픽 {rps} RPS: 수평 확장·탄력성 중요")
    if consistency == "strong":
        hints.append("강한 일관성 요구: 단일 트랜잭션 경계 유지 유리")
    if deploy in ("daily", "on-demand"):
        hints.append("잦은 배포: 배포 독립성 가중")
    if c.get("time_to_market") == "fast":
        hints.append("빠른 출시: 개발 생산성·운영 단순성 우선")
    return hints


def evaluate(weights: dict, constraints: dict) -> list[dict]:
    wsum = sum(weights.values()) or 1.0
    out = []
    for name, info in APPROACHES.items():
        weighted = sum(info["scores"][k] * weights.get(k, 0) for k in CRITERIA) / wsum
        # constraint-based bonus/penalty
        adj = 0.0
        team = int(constraints.get("team_size", 5))
        if team <= 10 and name in ("마이크로서비스", "이벤트 기반(Events-Driven)"):
            adj -= 0.4
        if constraints.get("data_consistency") == "strong" and name in ("마이크로서비스", "이벤트 기반(Events-Driven)", "서버리스"):
            adj -= 0.4
        if constraints.get("data_consistency") == "eventual" and name in ("모놀리식(단일 배포)", "모듈러 모놀리식"):
            adj -= 0.2
        if int(constraints.get("traffic_rps", 100)) >= 1000 and name in ("모놀리식(단일 배포)",):
            adj -= 0.4
        final = round(weighted + adj, 3)
        out.append({
            "approach": name,
            "base_score": round(weighted, 3),
            "constraint_adjustment": round(adj, 3),
            "score": final,
            "scores": info["scores"],
            "fit": info["fit"],
            "risk": info["risk"],
            "stack": info["stack"],
        })
    out.sort(key=lambda x: -x["score"])
    for i, x in enumerate(out, 1):
        x["rank"] = i
    return out


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    weights = data.get("quality_weights", {k: 1 for k in CRITERIA})
    constraints = data.get("constraints", {})
    ranked = evaluate(weights, constraints)
    top = ranked[0]
    runner = ranked[1]
    hints = constraint_hints(constraints)

    result = {
        "system": data.get("system", ""),
        "constraints": constraints,
        "weights": weights,
        "constraint_hints": hints,
        "candidates": ranked,
        "selected": top["approach"],
        "selected_score": top["score"],
        "runner_up": runner["approach"],
        "summary_ko": (
            f"{data.get('system','')} 아키텍처 접근법 결정: {top['approach']}({top['score']}점) 채택, "
            f"차선 {runner['approach']}({runner['score']}점), 후보 {len(ranked)}개 평가. 사유: {top['fit']}."
        ),
    }

    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# AX-130 생성형 AI 활용 SW아키텍처 접근법 결정 리포트 (ADR)", "",
        f"- 대상 시스템: {result['system']}",
        f"- **결정: {top['approach']}** (점수 {top['score']} / 5.0)",
        f"- 차선책: {runner['approach']} ({runner['score']})",
        f"- 요약: {result['summary_ko']}", "",
        "## 제약 조건", "",
    ]
    for k, v in constraints.items():
        md.append(f"- {k}: {v}")
    md += ["", "## 제약 기반 힌트", ""] + [f"- {h}" for h in hints] + [""]
    md += ["## 품질 가중치", ""] + [f"- {k}: {weights.get(k,0)}" for k in CRITERIA] + [""]
    md += ["## 후보 평가", "", "| 순위 | 접근법 | 기본점수 | 제약보정 | 최종점수 | 적합 | 리스크 |", "|---:|---|---:|---:|---:|---|---|"]
    for c in ranked:
        md.append(f"| {c['rank']} | {c['approach']} | {c['base_score']} | {c['constraint_adjustment']} | {c['score']} | {c['fit']} | {c['risk']} |")
    md += ["", "## 채택 근거 및 권장 구성", "", f"- 채택: **{top['approach']}** — {top['fit']}",
           f"- 주 리스크 및 완화: {top['risk']}",
           "- 권장 구성 요소: " + ", ".join(top["stack"]), ""]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")

    rows = "".join(
        f"<tr><td>{c['rank']}</td><td>{c['approach']}</td><td>{c['base_score']}</td><td>{c['constraint_adjustment']}</td>"
        f"<td class=\"{'selected' if c['rank']==1 else ''}\">{c['score']}</td><td>{c['fit']}</td><td>{c['risk']}</td></tr>"
        for c in ranked
    )
    hints_html = "".join(f"<li>{h}</li>" for h in hints)
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-130 아키텍처 접근법 결정</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:8px 0 18px}}th,td{{border:1px solid #d9e2ec;padding:7px;font-size:13px;vertical-align:top}}th{{background:#f0f4f8}}.selected{{color:#2e7d32;font-weight:700;background:#e8f5e9}}</style></head>
<body><h1>AX-130 생성형 AI 활용 SW아키텍처 접근법 결정 (ADR)</h1>
<p><b>대상:</b> {result['system']}</p>
<p><b>결정:</b> {top['approach']} ({top['score']}) / <b>차선:</b> {runner['approach']} ({runner['score']})</p>
<p>{result['summary_ko']}</p>
<h2>제약 기반 힌트</h2><ul>{hints_html}</ul>
<h2>후보 평가</h2><table><thead><tr><th>순위</th><th>접근법</th><th>기본</th><th>제약보정</th><th>최종</th><th>적합</th><th>리스크</th></tr></thead><tbody>{rows}</tbody></table>
<h2>채택 구성</h2><ul>{''.join('<li>'+s+'</li>' for s in top['stack'])}</ul>
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
