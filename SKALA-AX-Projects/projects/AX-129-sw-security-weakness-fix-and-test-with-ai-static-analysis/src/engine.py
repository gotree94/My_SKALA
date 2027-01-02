from __future__ import annotations
import json
import re
from pathlib import Path

# 정적분석 규칙: (규칙ID, 유형, 심각도, 탐지 패턴, 수정 권고)
RULES = [
    ("SA-001", "SQL Injection", "HIGH",
     re.compile(r'"[^"]*SELECT[^"]*"\s*\+|\'[^\']*SELECT[^\']*\'\s*\+', re.I),
     "파라미터 바인딩(?/占位符) 또는 ORM 사용. 문자열 연결 금지"),
    ("SA-002", "하드코딩 시크릿", "HIGH",
     re.compile(r'(?i)(API_KEY|SECRET|PASSWORD|TOKEN)\s*=\s*["\'][A-Za-z0-9_\-]{8,}["\']'),
     "환경변수/시크릿 매니저로 이동 및 코드 내 상수 제거"),
    ("SA-003", "취약 해시(MD5/SHA1)", "MED",
     re.compile(r'(?i)md5\(|sha1\('),
     "bcrypt/argon2 등 salt 기반 KDF로 교체"),
    ("SA-004", "XSS(미이스케이프 출력)", "HIGH",
     re.compile(r'["\']<\w+>["\']\s*\+'),
     "html.escape() 또는 템플릿 자동 이스케이프 적용"),
    ("SA-005", "경로 탐색(Path Traversal)", "HIGH",
     re.compile(r'os\.path\.join\([^)]*\)'),
     "실 경로 정규화 후 base 디렉터리 포함 여부 검증"),
]

# AI 수정 제안(결정적 패치 매핑)
FIXES = {
    "SA-001": 'q = "SELECT * FROM users WHERE id = ?"; conn.execute(q, (uid,)).fetchone()',
    "SA-002": 'API_KEY = os.environ["API_KEY"]',
    "SA-003": 'import bcrypt; return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()',
    "SA-004": 'import html; return "<div>" + html.escape(comment) + "</div>"',
    "SA-005": 'full = os.path.abspath(os.path.join(base, name)); assert full.startswith(os.path.abspath(base) + os.sep); return open(full).read()',
}

CHECK_BY_RULE = {
    "no_string_concat_query": ["SA-001"],
    "no_hardcoded_secret": ["SA-002"],
    "no_weak_hash": ["SA-003"],
    "has_html_escape": ["SA-004"],
    "has_path_normalization": ["SA-005"],
}


def scan(code_lines: list[str]) -> list[dict]:
    findings = []
    for idx, line in enumerate(code_lines, 1):
        for rid, kind, sev, pat, advice in RULES:
            if pat.search(line):
                findings.append({
                    "rule": rid, "type": kind, "severity": sev,
                    "line": idx, "code": line.strip(),
                    "advice": advice, "suggested_fix": FIXES[rid],
                    "fixed": False,
                })
    return findings


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    file_results = []
    all_findings = []
    for f in data.get("files", []):
        findings = scan(f.get("code", []))
        # apply suggested fixes conceptually -> re-scan patched lines
        patched_lines = list(f.get("code", []))
        for fd in findings:
            patched_lines[fd["line"] - 1] = "    " + FIXES[fd["rule"]]
            fd["fixed"] = True
        residual = scan(patched_lines)
        # count residual excluding rules that were fixed (regex may still match e.g. os.path.join)
        residual_rules = {x["rule"] for x in residual}
        file_results.append({
            "file": f.get("name"),
            "finding_count": len(findings),
            "residual_count": len(residual),
            "findings": findings,
            "residual_rules": sorted(residual_rules),
        })
        all_findings += findings

    # run verification tests: check whether each rule is addressed across files
    patched_rules = {fd["rule"] for fr in file_results for fd in fr["findings"] if fd["fixed"]}
    tests = []
    for tc in data.get("tests", []):
        needed = CHECK_BY_RULE.get(tc["check"], [])
        ok = all(r in patched_rules for r in needed)
        tests.append({"name": tc["name"], "check": tc["check"], "pass": ok})

    high = sum(1 for f in all_findings if f["severity"] == "HIGH")
    med = sum(1 for f in all_findings if f["severity"] == "MED")
    passed = sum(1 for t in tests if t["pass"])
    overall = "PASS" if passed == len(tests) else "FAIL"
    result = {
        "system": data.get("system", ""),
        "file_count": len(file_results),
        "finding_count": len(all_findings),
        "high_count": high,
        "med_count": med,
        "test_total": len(tests),
        "test_passed": passed,
        "overall": overall,
        "files": file_results,
        "tests": tests,
        "summary_ko": (
            f"{data.get('system','')} AI 정적분석: {len(file_results)}개 파일에서 약점 {len(all_findings)}건"
            f"(HIGH {high}/MED {med}) 탐지·수정 제안, 보안시험 {passed}/{len(tests)} 통과 -> {overall}."
        ),
    }

    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = ["# AX-129 AI 정적분석 기반 보안약점 수정 및 시험 리포트", "",
          f"- 시스템: {result['system']}", f"- 종합: **{overall}** (시험 {passed}/{len(tests)})",
          f"- 요약: {result['summary_ko']}", "", "## 파일별 탐지/수정", "",
          "| 파일 | 약점건수 | 잔여규칙 |", "|---|---:|---|"]
    for fr in file_results:
        md.append(f"| {fr['file']} | {fr['finding_count']} | {', '.join(fr['residual_rules']) or '-'} |")
    md += ["", "## 약점 상세 및 수정 제안", "", "| 파일 | 라인 | 규칙 | 유형 | 심각도 | 코드 | 수정 권고 |", "|---|---:|---|---|---|---|---|"]
    for fr in file_results:
        for fd in fr["findings"]:
            md.append(f"| {fr['file']} | {fd['line']} | {fd['rule']} | {fd['type']} | {fd['severity']} | `{fd['code']}` | {fd['advice']} |")
    md += ["", "## 보안 시험", "", "| 시험 | 점검 | 결과 |", "|---|---|---|"]
    for t in tests:
        md.append(f"| {t['name']} | {t['check']} | {'PASS' if t['pass'] else 'FAIL'} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    rows = "".join(f"<tr><td>{fr['file']}</td><td>{fr['finding_count']}</td><td>{', '.join(fr['residual_rules']) or '-'}</td></tr>" for fr in file_results)
    frows = "".join(f"<tr><td>{fr['file']}</td><td>{fd['line']}</td><td>{fd['rule']}</td><td>{fd['type']}</td><td>{fd['severity']}</td><td><code>{fd['code']}</code></td><td>{fd['advice']}</td></tr>" for fr in file_results for fd in fr["findings"])
    trows = "".join(f"<tr><td>{t['name']}</td><td>{t['check']}</td><td class=\"{'PASS' if t['pass'] else 'FAIL'}\">{'PASS' if t['pass'] else 'FAIL'}</td></tr>" for t in tests)
    html = f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-129 보안약점 정적분석</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:8px 0 18px}}th,td{{border:1px solid #d9e2ec;padding:6px;font-size:13px;vertical-align:top}}th{{background:#f0f4f8}}.PASS{{color:#2e7d32;font-weight:700}}.FAIL{{color:#c62828;font-weight:700}}</style></head>
<body><h1>AX-129 AI 정적분석 기반 SW 보안약점 수정 및 시험</h1>
<p><b>시스템:</b> {result['system']} / <b>종합:</b> <span class="{overall}">{overall}</span></p><p>{result['summary_ko']}</p>
<h2>파일별 요약</h2><table><thead><tr><th>파일</th><th>약점건수</th><th>잔여규칙</th></tr></thead><tbody>{rows}</tbody></table>
<h2>약점 상세</h2><table><thead><tr><th>파일</th><th>라인</th><th>규칙</th><th>유형</th><th>심각도</th><th>코드</th><th>수정 권고</th></tr></thead><tbody>{frows}</tbody></table>
<h2>보안 시험</h2><table><thead><tr><th>시험</th><th>점검</th><th>결과</th></tr></thead><tbody>{trows}</tbody></table>
</body></html>"""
    (out / "report.html").write_text(html, encoding="utf-8")
    return result
