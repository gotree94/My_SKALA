from __future__ import annotations
import json
import math
from pathlib import Path

METRICS = [
    ("latency_ms", "high", "지연시간(ms)"),
    ("error_rate_pct", "high", "에러율(%)"),
    ("throughput_rps", "low", "처리량(rps)"),
    ("cpu_pct", "high", "CPU(%)"),
    ("mem_pct", "high", "메모리(%)"),
]


def _mean(vals: list[float]) -> float:
    return sum(vals) / len(vals) if vals else 0.0


def _std(vals: list[float]) -> float:
    if len(vals) < 2:
        return 0.0
    m = _mean(vals)
    return math.sqrt(sum((v - m) ** 2 for v in vals) / len(vals))


def _z(value: float, m: float, s: float, direction: str) -> float:
    if s == 0:
        if direction == "high":
            return 10.0 if value > m else 0.0
        return 10.0 if value < m else 0.0
    z = (value - m) / s
    return z if direction == "high" else -z


def analyze_service(svc: dict, baseline_n: int, threshold: float) -> dict:
    runs = svc.get("runs", [])
    base_runs = runs[:baseline_n]
    test_runs = runs[baseline_n:]
    stats = {}
    for key, direction, label in METRICS:
        vals = [float(r.get(key, 0)) for r in base_runs]
        stats[key] = {"mean": _mean(vals), "std": _std(vals), "direction": direction, "label": label}

    anomalies = []
    for r in test_runs:
        hit_metrics = []
        max_z = 0.0
        for key, direction, label in METRICS:
            st = stats[key]
            z = _z(float(r.get(key, 0)), st["mean"], st["std"], direction)
            if z >= threshold:
                hit_metrics.append({
                    "metric": label,
                    "key": key,
                    "value": r.get(key),
                    "baseline_mean": round(st["mean"], 3),
                    "zscore": round(z, 2),
                })
                max_z = max(max_z, z)
        if hit_metrics:
            kinds = {m["key"] for m in hit_metrics}
            if "error_rate_pct" in kinds or ("latency_ms" in kinds and "throughput_rps" in kinds):
                atype = "서비스 장애 징후"
            elif "cpu_pct" in kinds or "mem_pct" in kinds:
                atype = "리소스 포화 이상"
            elif "latency_ms" in kinds:
                atype = "성능 지연 이상"
            elif "throughput_rps" in kinds:
                atype = "처리량 저하 이상"
            else:
                atype = "복합 이상"
            anomalies.append({
                "ts": r.get("ts"),
                "type": atype,
                "severity": "높음" if max_z >= threshold * 2 else "중간",
                "max_zscore": round(max_z, 2),
                "metrics": hit_metrics,
            })

    fail = len(anomalies) > 0
    high = sum(1 for a in anomalies if a["severity"] == "높음")
    if not fail:
        verdict, action = "PASS", "정상 범위 내. 현행 기준선 유지."
    elif high > 0 or len(anomalies) >= 2:
        verdict, action = "FAIL", "배포 차단/롤백 검토. 원인 로그·트레이스 추적 및 부하/의존성 점검 필요."
    else:
        verdict, action = "WARN", "재테스트 및 모니터링 강화. 임계치 근접 원인 확인."

    return {
        "service": svc.get("name"),
        "endpoint": svc.get("endpoint", ""),
        "baseline_runs": len(base_runs),
        "test_runs": len(test_runs),
        "anomaly_count": len(anomalies),
        "high_severity_count": high,
        "verdict": verdict,
        "action": action,
        "anomalies": anomalies,
        "stats": {k: {"mean": round(v["mean"], 3), "std": round(v["std"], 3)} for k, v in stats.items()},
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    baseline_n = int(data.get("baseline_runs", 10))
    threshold = float(data.get("zscore_threshold", 3.0))
    services = [analyze_service(s, baseline_n, threshold) for s in data.get("services", [])]

    total_anom = sum(s["anomaly_count"] for s in services)
    failed = [s["service"] for s in services if s["verdict"] == "FAIL"]
    warned = [s["service"] for s in services if s["verdict"] == "WARN"]
    overall = "FAIL" if failed else ("WARN" if warned else "PASS")

    result = {
        "system": data.get("system", ""),
        "test_id": data.get("test_id", ""),
        "zscore_threshold": threshold,
        "baseline_runs": baseline_n,
        "service_count": len(services),
        "total_anomalies": total_anom,
        "failed_services": failed,
        "warned_services": warned,
        "overall_verdict": overall,
        "services": services,
        "summary_ko": (
            f"{data.get('system','')} 통합/시스템 테스트({data.get('test_id','')}): "
            f"{len(services)}개 서비스 중 FAIL {len(failed)}건, WARN {len(warned)}건, 총 이상 {total_anom}건 -> {overall}."
        ),
    }

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# AX-133 SW아키텍처 통합/시스템 테스트 AI 이상탐지 리포트",
        "",
        f"- 시스템: {result['system']}",
        f"- 테스트 ID: {result['test_id']}",
        f"- 기준선 구간: 처음 {baseline_n}회 실행",
        f"- Z-score 임계치: {threshold}",
        f"- 종합 판정: **{overall}**",
        f"- 요약: {result['summary_ko']}",
        "",
        "## 서비스별 결과",
        "",
        "| 서비스 | 엔드포인트 | 테스트구간 | 이상건수 | 판정 | 조치 |",
        "|---|---|---:|---:|---|---|",
    ]
    for s in services:
        md.append(f"| {s['service']} | {s['endpoint']} | {s['test_runs']} | {s['anomaly_count']} | {s['verdict']} | {s['action']} |")
    md += ["", "## 이상 상세", ""]
    any_detail = False
    for s in services:
        if not s["anomalies"]:
            continue
        any_detail = True
        md.append(f"### {s['service']}")
        md.append("")
        md.append("| 시각 | 유형 | 심각도 | max Z | 지표(값/기준평균/z) |")
        md.append("|---|---|---|---:|---|")
        for a in s["anomalies"]:
            metrics_str = "; ".join(f"{m['metric']}={m['value']} (avg {m['baseline_mean']}, z={m['zscore']})" for m in a["metrics"])
            md.append(f"| {a['ts']} | {a['type']} | {a['severity']} | {a['max_zscore']} | {metrics_str} |")
        md.append("")
    if not any_detail:
        md.append("이상 없음.")
        md.append("")
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")

    rows = "".join(
        f"<tr><td>{s['service']}</td><td>{s['endpoint']}</td><td>{s['test_runs']}</td>"
        f"<td>{s['anomaly_count']}</td><td class='{s['verdict']}'>{s['verdict']}</td><td>{s['action']}</td></tr>"
        for s in services
    )
    detail_sections = []
    for s in services:
        if not s["anomalies"]:
            continue
        dr = "".join(
            f"<tr><td>{a['ts']}</td><td>{a['type']}</td><td>{a['severity']}</td><td>{a['max_zscore']}</td><td>" +
            "; ".join(f"{m['metric']}={m['value']} (avg {m['baseline_mean']}, z={m['zscore']})" for m in a['metrics']) +
            "</td></tr>" for a in s["anomalies"]
        )
        detail_sections.append(f"<h3>{s['service']}</h3><table><thead><tr><th>시각</th><th>유형</th><th>심각도</th><th>max Z</th><th>지표</th></tr></thead><tbody>{dr}</tbody></table>")
    detail_html = "\n".join(detail_sections) if detail_sections else "<p>이상 없음.</p>"
    html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<title>AX-133 통합/시스템 테스트 AI 이상탐지</title>
<style>
body{{font-family:'Malgun Gothic','Apple SD Gothic Neo',sans-serif;margin:24px;color:#1a1a1a}}
table{{border-collapse:collapse;width:100%;margin:8px 0 20px}}
th,td{{border:1px solid #d9e2ec;padding:7px;font-size:13px;vertical-align:top}}
th{{background:#f0f4f8}} .FAIL{{color:#c62828;font-weight:700}} .WARN{{color:#ef6c00;font-weight:700}} .PASS{{color:#2e7d32;font-weight:700}}
.summary{{background:#f7fafc;border:1px solid #d9e2ec;padding:12px;border-radius:6px}}
</style></head><body>
<h1>AX-133 SW아키텍처 통합/시스템 테스트 AI 이상탐지</h1>
<div class="summary">
<p><b>시스템:</b> {result['system']} / <b>테스트 ID:</b> {result['test_id']}</p>
<p><b>기준선:</b> 처음 {baseline_n}회 / <b>Z-score 임계치:</b> {threshold} / <b>종합판정:</b> <span class="{overall}">{overall}</span></p>
<p>{result['summary_ko']}</p>
</div>
<h2>서비스별 결과</h2>
<table><thead><tr><th>서비스</th><th>엔드포인트</th><th>테스트구간</th><th>이상건수</th><th>판정</th><th>조치</th></tr></thead>
<tbody>{rows}</tbody></table>
<h2>이상 상세</h2>
{detail_html}
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
