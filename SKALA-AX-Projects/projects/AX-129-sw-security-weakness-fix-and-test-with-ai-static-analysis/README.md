# AX-129 - AI 정적분석 활용 SW개발 보안약점 수정 및 시험

## 1. 개요
- **카테고리**: 소프트웨어/IT
- **상태**: in_progress
- **목표**: 소스 정적분석 규칙으로 보안약점(SQLi/시크릿/취약해시/XSS/경로탐색)을 탐지하고 AI 수정 제안을 적용한 뒤 보안시험으로 검증한다.

## 2. 문제 정의 및 현장 활용 시나리오
- 코드리뷰에서 놓치는 전형적 보안약점을 정적 규칙으로 조기 탐지.
- 약점별 수정 코드 제안 및 재검증 시험 결과를 리포트로 제공.

## 3. 범위
### 포함 범위
- 5개 정적분석 규칙 기반 라인 단위 탐지
- 규칙별 수정 제안(파라미터 바인딩/환경변수/KDF/이스케이프/경로검증)
- 수정 후 보안시험 합격 판정 및 JSON/MD/HTML 리포트

### 제외 범위
- 실제 AST/컴파일러 연동, 동적 침투테스트

## 4. 시스템 구성
- 입력: `data/sample_input.json` (파일별 코드 라인 + 보안시험 정의)
- 분석: `src/engine.py`
- 출력: `output/results.json`, `output/report.md`, `output/report.html`

## 5.1 실행 방법
```powershell
python run.py
python -m unittest discover -s tests -v
```
