# AX-066 - AI 간섭 분류 활용 전기BIM 간섭검토 및 물량산출

## 1. 개요
- **카테고리**: 전기/에너지/제어
- **상태**: in_progress
- **목표**: 대상(간섭)별 항목(간섭해소, 이격거리(mm), 물량대조, 사양태깅)을 규칙 점검해 미준수를 탐지하고 조치 권고를 제공한다.

## 2. 문제 정의 및 현장 활용 시나리오
- 현장 데이터를 정형 입력으로 분석해 이상/위험/미준수를 자동 식별하고 조치 근거를 리포트로 제공한다.

## 3. 범위
### 포함 범위
- 입력 스키마 기반 분석 엔진, 판정/등급, JSON/MD/HTML 리포트, 유닛테스트

### 제외 범위
- 실제 현장 시스템/DB 연동, 온라인 학습 모델 서빙

## 4. 시스템 구성
- 입력: `data/sample_input.json`
- 분석: `src/engine.py`
- 출력: `output/results.json`, `output/report.md`, `output/report.html`

## 5.1 실행 방법
```powershell
python run.py
python -m unittest discover -s tests -v
```
