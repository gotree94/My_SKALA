# AX-041 - LLM 코드생성 기반 디지털회로 HDL 설계

## 1. 개요
- **카테고리**: 전자/반도체
- **상태**: in_progress
- **목표**: 회로 명세를 입력받아 Verilog HDL 모듈과 테스트벤치 초안을 자동 생성하고 정적 검증한다.

## 2. 문제 정의 및 활용 시나리오
- 반복적인 디지털 회로(카운터, FSM, FIFO 등)의 HDL 작성과 테스트벤치 준비에 시간이 걸린다.
- 회로 유형/파라미터를 입력하면 매개변수화된 Verilog 코드와 TB, 기능 시뮬레이션(Python 모델)을 생성한다.

## 3. 범위
### 포함 범위
- 샘플 회로 명세 입력(JSON)
- 카운터/가산기/FSM/mux 등 Verilog 모듈 생성 + 테스트벤치
- Python 기능모델로 기대동작 검증, 정적 구문 검사, HTML/MD/JSON 리포트, 테스트

### 제외 범위
- 실제 LLM, 종합(synthesis)/타이밍 해석, iverilog 시뮬레이터 연동

## 5.1 실행 방법
```powershell
python run.py
python -m unittest discover -s tests -v
```
