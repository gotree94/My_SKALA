# AX-132 - AI 코딩 보조 활용 SW아키텍처 구현 및 단위 테스트

## 1. 개요
- **카테고리**: 소프트웨어/IT
- **상태**: in_progress
- **목표**: 요구사항(케이스) 명세를 입력으로 AI 코딩 보조 방식(결정적 코드 생성 템플릿)으로 서비스 구현 코드와 단위테스트를 생성·실행해 통과 여부를 검증한다.

## 2. 문제 정의 및 현장 활용 시나리오
- 아키텍처 설계 후 구현/단위테스트 작성이 반복·지연되는 구간을 AI 보조로 가속.
- 요구사항별 기대 동작을 케이스로 정의하면 구현/테스트 코드 생성 및 자동 검증 리포트를 산출.

## 3. 범위
### 포함 범위
- 주문 도메인 샘플(생성/상태전이/할인) 구현 코드 자동 생성
- 요구사항 기반 케이스 실행·합격/실패 판정
- 생성 산출물(`generated_order_service.py`, `generated_test_order_service.py`) 및 리포트

### 제외 범위
- 실제 LLM API 연동, 저장소/프레임워크 통합 배포

## 4. 시스템 구성
- 입력: `data/sample_input.json` (요구사항/케이스)
- 생성/검증: `src/engine.py` (구현 코드 생성 + 케이스 실행)
- 출력: `output/generated_*.py`, `output/results.json`, `output/report.md/html`

## 5.1 실행 방법
```powershell
python run.py
python -m unittest discover -s tests -v
```
