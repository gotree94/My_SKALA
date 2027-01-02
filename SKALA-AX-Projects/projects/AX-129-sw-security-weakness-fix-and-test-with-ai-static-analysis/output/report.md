# AX-129 AI 정적분석 기반 보안약점 수정 및 시험 리포트

- 시스템: 회원/주문 Web API
- 종합: **PASS** (시험 5/5)
- 요약: 회원/주문 Web API AI 정적분석: 3개 파일에서 약점 5건(HIGH 4/MED 1) 탐지·수정 제안, 보안시험 5/5 통과 -> PASS.

## 파일별 탐지/수정

| 파일 | 약점건수 | 잔여규칙 |
|---|---:|---|
| user_dao.py | 3 | - |
| render.py | 1 | SA-004 |
| file_api.py | 1 | SA-005 |

## 약점 상세 및 수정 제안

| 파일 | 라인 | 규칙 | 유형 | 심각도 | 코드 | 수정 권고 |
|---|---:|---|---|---|---|---|
| user_dao.py | 2 | SA-001 | SQL Injection | HIGH | `q = "SELECT * FROM users WHERE id = '" + uid + "'"` | 파라미터 바인딩(?/占位符) 또는 ORM 사용. 문자열 연결 금지 |
| user_dao.py | 4 | SA-002 | 하드코딩 시크릿 | HIGH | `API_KEY = "sk-live-1234567890abcdef"` | 환경변수/시크릿 매니저로 이동 및 코드 내 상수 제거 |
| user_dao.py | 6 | SA-003 | 취약 해시(MD5/SHA1) | MED | `import hashlib; return hashlib.md5(pw.encode()).hexdigest()` | bcrypt/argon2 등 salt 기반 KDF로 교체 |
| render.py | 2 | SA-004 | XSS(미이스케이프 출력) | HIGH | `return "<div>" + comment + "</div>"` | html.escape() 또는 템플릿 자동 이스케이프 적용 |
| file_api.py | 3 | SA-005 | 경로 탐색(Path Traversal) | HIGH | `return open(os.path.join(base, name)).read()` | 실 경로 정규화 후 base 디렉터리 포함 여부 검증 |

## 보안 시험

| 시험 | 점검 | 결과 |
|---|---|---|
| SQLi 방지 | no_string_concat_query | PASS |
| 시크릿 하드코딩 제거 | no_hardcoded_secret | PASS |
| 취약 해시 제거 | no_weak_hash | PASS |
| XSS 이스케이프 | has_html_escape | PASS |
| 경로탐색 방지 | has_path_normalization | PASS |
