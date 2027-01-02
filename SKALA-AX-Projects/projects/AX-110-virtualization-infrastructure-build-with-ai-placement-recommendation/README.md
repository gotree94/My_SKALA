# AX-110 - AI 배치추천으로 가상화 인프라 구축

## 1. 개요
- **카테고리**: 소프트웨어/IT
- **상태**: in_progress
- **목표**: 대상(호스트)별 지표(CPU오버커밋(%), 메모리오버커밋(%), VM수, I/O대기(%))를 정규화·가중 평가해 위험점수와 등급(고위험/주의/정상) 및 조치를 도출한다.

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
