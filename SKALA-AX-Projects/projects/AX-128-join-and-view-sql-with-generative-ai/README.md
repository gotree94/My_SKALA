# AX-128 - 생성형 AI로 쓰는 조인, 뷰 SQL

## 1. 개요
- **카테고리**: 소프트웨어/IT
- **상태**: in_progress
- **목표**: 자연어 의도와 테이블 스키마를 입력으로 FK 기반 JOIN / CREATE VIEW SQL을 자동 생성하고 정적 검증한다.

## 2. 문제 정의 및 현장 활용 시나리오
- 보고/분석 요청마다 반복되는 다중 테이블 조인·뷰 작성 부하를 AI 생성으로 경감.
- FK 관계 추론으로 조인 조건을 자동 완성하고 컬럼/구문 오류를 사전 차단.

## 3. 범위
### 포함 범위
- FK 메타 기반 조인 경로 추론 및 JOIN 절 생성
- GROUP BY/집계, WHERE, CREATE VIEW 생성
- 컬럼 유효성·조인조건·SELECT * 금지 등 정적검증

### 제외 범위
- 실제 DB 실행/최적화 계획 튜닝, 임의 복잡 서브쿼리

## 4. 시스템 구성
- 입력: `data/sample_input.json` (테이블 스키마 + 쿼리 의도)
- 생성/검증: `src/engine.py`
- 출력: `output/generated_queries.sql`, `output/results.json`, `output/report.md/html`

## 5.1 실행 방법
```powershell
python run.py
python -m unittest discover -s tests -v
```
