# AX-127 - 생성형 AI로 짜는 프로시저, 트리거 SQL

## 1. 개요
- **카테고리**: 소프트웨어/IT
- **상태**: in_progress
- **목표**: 자연어 의도와 테이블/감사 스키마를 입력으로 가드 조건이 포함된 프로시저 및 감사 트리거 SQL을 자동 생성·정적검증하고 동작을 시뮬레이션한다.

## 2. 문제 정의 및 현장 활용 시나리오
- 상태 변경 가드·감사 로그 등 반복적인 루틴 SQL 작성 오류(조건 누락/DELIMITER 누락)를 사전 방지.
- 생성 SQL 정적검증 + 이벤트 기반 동작 시험으로 안전성 확인.

## 3. 범위
### 포함 범위
- 조건부 UPDATE 프로시저, AFTER UPDATE 감사 트리거 생성
- 정적검증(가드/DELIMITER/트리거 타이밍/감사테이블 존재)
- 동작 시뮬레이션 및 리포트

### 제외 범위
- 실제 DBMS 배포/권한 설정, 복잡 커서·트랜잭션 루틴

## 4. 시스템 구성
- 입력: `data/sample_input.json` (테이블 + 루틴 정의 + 시험 이벤트)
- 생성/검증: `src/engine.py`
- 출력: `output/generated_routines.sql`, `output/results.json`, `output/report.md/html`

## 5.1 실행 방법
```powershell
python run.py
python -m unittest discover -s tests -v
```
