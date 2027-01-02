# AX-001 - 단지 배치계획과 AI 배치안 생성

![](AX-001.png)

## 1. 개요
- **카테고리**: 건축/건설
- **상태**: in_progress
- **목표**: 단지/캠퍼스 배치 대안을 AI로 생성하고, 주요 지표를 기준으로 비교 가능한 후보안을 빠르게 도출한다.
- **대상 사용자/현장**: 건축/도시 계획 초기 단계, 사업 제안 및 검토 단계

## 2. 문제 정의 및 활용 시나리오
- **문제 정의**: 초기 배치안은 법규(건폐율/용적률/이격거리), 동선, 주차, 일조/조망 등 제약을 동시에 고려해야 해 반복 수정이 많다.
- **실제 활용 시나리오**: 대지 조건과 요구 프로그램(건물 용도/연면적/층수/주차 대수 등)을 입력하면 배치 후보 2~3개와 비교 지표를 자동 생성한다.
- **성공 기준**: 입력 제약을 만족하는 배치안 후보와 지표(건폐율/용적률/주차 충족률/진입 동선 요약)를 생성한다.

## 3. 범위
### 포함 범위
- 대지/건물 프로그램/제약조건 입력 스키마 정의
- 규칙 기반 + AI 보조 배치 후보 생성 프로토타입
- 배치안 비교 지표 산출 및 요약 리포트

### 제외 범위
- 인허가용 최종 설계 도서 작성
- 구조/설비/토목 상세 설계
- 고정밀 일조·조망 시뮬레이션

## 4. 제안 접근 방식
- **데이터/입력**: 대지 경계, 세트백/이격거리, 건폐율·용적률, 건물 유형/면적, 주차 요구, 진입로 위치
- **AI 방식**: 제약 기반 배치 생성(룰/휴리스틱) + LLM으로 요구사항 정리 및 대안 설명 생성
- **시스템 구성**: 입력(JSON/폼) -> 배치 생성기 -> 지표 계산기 -> 결과 비교 뷰/리포트
- **작업 흐름**: 요구사항 입력 -> 제약 정규화 -> 후보 배치 생성 -> 지표 평가 -> 비교/선정

## 5. 산출물
- [x] 기획/설계 문서 (본 README)
- [x] 프로토타입/구현 (Python 표준 라이브러리)
- [x] 데모 시나리오 (`data/sample_site.json`)
- [x] 테스트/검증 기록 (`tests/test_ax001.py`, 16개 테스트 통과)

## 5.1 실행 방법
프로젝트 폴더에서 실행합니다 (외부 패키지 설치 불필요, Python 3.10+):

```powershell
python run.py
```

옵션:

```powershell
python run.py --input data/sample_site.json --out output --candidates 3 --seed 42
```

- `--input`: 대지/건물/주차/제약 조건 JSON
- `--out`: 결과 저장 디렉토리 (기본 `output`)
- `--candidates`: 생성 후보 수 (기본 3)
- `--seed`: 난수 시드 (같은 시드면 동일 결과 재현)

테스트:

```powershell
python -m unittest discover -s tests -v
```

## 5.2 입력 JSON 스키마
| 섹션 | 주요 필드 | 설명 |
|---|---|---|
| `site` | `name`, `width`, `height`, `setback{north,south,east,west}`, `max_coverage`, `max_far`, `max_height`, `entrance{x,y,side}` | 대지 규모, 세트백, 법규 상한, 진입점 |
| `buildings[]` | `id`, `name`, `footprint_w`, `footprint_d`, `floors`, `required` | 건물별 평면 치수·층수 |
| `parking` | `required_spaces`, `space_area`, `stall_w`, `stall_d` | 주차면 수 및 면적 기준 |
| `constraints` | `min_building_gap`, `road_width` | 최소 건물 간격, 도로 폭 |

좌표계: 원점 `(0,0)`은 대지 남서쪽 모서리, `x`는 동쪽, `y`는 북쪽 방향(미터).

## 5.3 산출물
| 파일 | 내용 |
|---|---|
| `output/report.html` | 후보별 배치 평면도(SVG) + 비교표 + AI 설명이 포함된 자체 완결 한글 리포트 |
| `output/report.md` | 동일 내용의 한글 Markdown 리포트 |
| `output/results.json` | 입력/후보/지표 전체 구조화 데이터 |

## 5.4 파일 구조
```text
AX-001-site-layout-ai-plan-generation/
  README.md
  run.py                 # CLI 진입점
  requirements.txt       # 표준 라이브러리 전용
  data/sample_site.json  # 샘플 대지 입력
  src/
    __init__.py
    model.py             # 입력/결과 데이터 모델 및 검증
    generator.py         # 전략별(남향·중앙마당·외곽) 배치 후보 생성
    metrics.py           # 건폐율/용적률/주차/간격/겹침/점수 계산
    report.py            # HTML/SVG, Markdown, JSON 리포트 생성
  tests/test_ax001.py    # 단위 테스트 16개
  output/                # 실행 결과
```

## 5.5 데모 시나리오
1. `data/sample_site.json`(60m × 45m 대지, 건물 4동, 주차 24면, 최소 간격 6m)을 입력한다.
2. 세 가지 배치 전략(남향·일조 우선 / 중앙 마당형 / 외곽 라인)으로 후보 3개를 생성한다.
3. 각 후보의 건폐율·용적률·주차 충족·최소 간격·제약 충족 여부·종합 점수를 계산한다.
4. `output/report.html`에서 평면도를 비교하고 최우선 후보를 선정한다.
5. 입력 JSON을 바꿔 다른 대지/프로그램으로 재실행할 수 있다.

## 5.6 확장 포인트
- `generator.py`의 `describe_candidate_ko()`는 오프라인 템플릿 설명을 기본으로 하며,
  `SKALA_LLM_ENDPOINT` 환경변수 설정 시 LLM 연동 슬롯을 활성화하도록 설계되어 있습니다.

## 6. 구현 현황
1. [x] 입력 스키마 및 샘플 대지 데이터 정의
2. [x] 전략별 배치 후보 생성 로직(그리드 탐색 + 시드 기반 재현) 구현
3. [x] 지표 계산 및 비교 리포트(HTML/SVG·Markdown·JSON) 출력

## 7. 검증
- **테스트 케이스**: 동일 대지에 서로 다른 프로그램/제약 조건 입력
- **평가 지표**: 제약 충족 여부, 후보 생성 시간, 지표 계산 정확성
- **리스크/한계**: 실제 법규/현장 제약의 단순화로 초기 검토용으로 한정

## 8. 메모
- 첫 번째 파일럿 프로젝트로 우선 진행 후보.
