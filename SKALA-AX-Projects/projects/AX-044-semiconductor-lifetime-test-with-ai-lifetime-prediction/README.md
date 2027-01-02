# AX-044 - AI 수명예측 기반 반도체 수명시험

## 1. 개요
- **카테고리**: 전자/반도체
- **상태**: in_progress
- **목표**: 가속 수명시험(HTOL/TC 등) 데이터로부터 활성화에너지 기반 수명과 신뢰도를 예측한다.

## 2. 문제 정의 및 활용 시나리오
- 반도체 수명 검증은 고온/전압 가속시험 후 Arrhenius 모델로 사용 수명을 외삽한다.
- 시험온도별 고장시간/생존 데이터를 입력하면 활성화에너지, 가속계수, 사용조건 MTTF를 산출한다.

## 3. 범위
### 포함 범위
- 샘플 가속시험 데이터 입력(JSON)
- Arrhenius 가속계수/AF, MTTF, 신뢰도 곡선 산출
- 수명예측 리포트/HTML/MD/JSON, 테스트

### 제외 범위
- 실제 Weibull MLE 최적화, 다중 스트레스 모델

## 5.1 실행 방법
```powershell
python run.py
python -m unittest discover -s tests -v
```
