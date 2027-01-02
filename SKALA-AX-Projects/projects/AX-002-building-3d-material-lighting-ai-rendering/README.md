# AX-002 - 건축 3D 모델 재질, 조명과 AI 렌더링

![](AX-002.png)

## 1. 개요
- **카테고리**: 건축/건설
- **상태**: in_progress
- **목표**: 건축 3D 모델에 재질(material)과 조명(lighting)을 적용하고, 분위기/용도에 맞는 재질·조명 조합을 AI로 추천해 렌더링 결과를 비교한다.
- **대상 사용자/현장**: 건축 설계 초기~설계발전 단계의 외관 검토, 사업 제안용 이미지 콘셉트 검토

## 2. 문제 정의 및 활용 시나리오
- **문제 정의**: 동일한 매스에 대해 재질(외벽/유리/지붕)과 조명(시간대/태양 고도/색온도) 조합이 다양해, 콘셉트별 반복 렌더링과 비교에 시간이 많이 든다.
- **실제 활용 시나리오**: 건물 매스와 요구 분위기(예: "따뜻한 주간", "도시 야경", "절제된 오피스")를 입력하면 AI가 재질 팔레트와 조명 프리셋을 추천하고, 각 조합의 3D 렌더 이미지와 비교 리포트를 생성한다.
- **성공 기준**: 재질/조명 조합별로 구분 가능한 렌더 이미지가 생성되고, 추천 근거와 파라미터가 한글로 요약된다.

## 3. 범위
### 포함 범위
- 건축 3D 씬 모델(매스/창/지붕/대지) 및 재질 속성(색상, 거칠기, 금속성, 투명도) 정의
- 조명 모델(태양 방위/고도, 색온도, 환경광, 실내 발광)
- 규칙 기반 재질·조명 추천(오프라인, LLM 연동 슬롯 포함)
- 소프트웨어 렌더러(아이소메트릭 투영 + 면 노멀 기반 음영 + 그림자)로 PNG 산출
- 콘셉트별 렌더 비교 리포트(HTML/Markdown/JSON)

### 제외 범위
- 물리 기반 경로추적(Path Tracing) 포토리얼 렌더링
- 외부 3D 엔진(Blender/Unreal) 연동 및 GPU 가속
- 실제 상업용 조명 시뮬레이션(photometric 계산)

## 4. 제안 접근 방식
- **데이터/입력**: 건물 매스(박스 단위),재질 프리셋,조명 파라미터,원하는 분위기 키워드
- **AI 방식**: 분위기/용도 → 재질 팔레트·조명 프리셋 매핑(룰+점수 기반) + LLM 연동 슬롯(`SKALA_LLM_ENDPOINT`)
- **시스템 구성**: 씬 정의(JSON) → AI 추천기 → 3D 렌더러(PIL) → 비교 리포트
- **작업 흐름**: 씬/분위기 입력 → 재질·조명 후보 생성 → 렌더 이미지 생성 → 비교/선정

## 5. 산출물
- [x] 기획/설계 문서 (본 README)
- [x] 프로토타입/구현 (Python + Pillow)
- [x] 데모 시나리오 (`data/sample_scene.json`)
- [x] 테스트/검증 기록 (`tests/test_ax002.py`)

## 5.1 실행 방법
```powershell
python run.py
python run.py --input data/sample_scene.json --out output --seed 42
python -m unittest discover -s tests -v
```

## 5.2 입력 JSON 스키마
| 섹션 | 주요 필드 | 설명 |
|---|---|---|
| `site` | `name`, `width`, `height` | 대지 규모(m) |
| `materials[]` | `id`, `name`, `color`(RGB), `roughness`, `metallic`, `opacity` | 재질 프리셋 |
| `lighting[]` | `id`, `name`, `sun_azimuth`, `sun_elevation`, `sun_color`, `ambient`, `interior_glow`, `sky_color` | 조명 프리셋 |
| `masses[]` | `id`, `name`, `x`, `y`, `w`, `d`, `h`, `material_id`, `window_ratio` | 건물 매스(남서쪽 원점) |
| `moods[]` | `id`, `name`, `keywords`, `preferred_materials`, `preferred_lighting` | 분위기/콘셉트 |

## 5.3 산출물
| 파일 | 내용 |
|---|---|
| `output/render_<mood>.png` | 분위기별 3D 렌더 이미지 |
| `output/report.html` | 렌더 이미지 + 재질/조명 파라미터 비교 리포트 |
| `output/report.md` | 한글 Markdown 리포트 |
| `output/results.json` | 전체 구조화 결과 |

## 5.4 파일 구조
```text
AX-002-building-3d-material-lighting-ai-rendering/
  README.md
  run.py
  requirements.txt
  data/sample_scene.json
  src/
    __init__.py
    model.py        # 씬/재질/조명 데이터 모델 및 검증
    advisor.py      # 분위기 기반 재질·조명 AI 추천
    renderer.py     # 아이소메트릭 3D 소프트웨어 렌더러
    report.py       # HTML/Markdown/JSON 리포트
  tests/test_ax002.py
  output/
```

## 5.5 데모 시나리오
1. `data/sample_scene.json`의 주거 복합 단지 매스 4동, 재질 5종, 조명 4종, 분위기 3종을 입력한다.
2. 각 분위기마다 AI 추천기가 최적 재질 매핑과 조명 프리셋을 선택한다.
3. 렌더러가 태양 방향에 따른 음영·그림자·창 발광을 반영한 PNG를 생성한다.
4. `output/report.html`에서 분위기별 이미지와 파라미터를 비교한다.

## 6. 구현 현황
1. [x] 3D 씬/재질/조명 데이터 모델 및 샘플 정의
2. [x] 분위기 기반 재질·조명 추천 로직
3. [x] 소프트웨어 렌더러 및 비교 리포트

## 7. 검증
- **테스트 케이스**: 재질/조명 검증, 추천 결정성, 렌더 이미지 생성/크기, 리포트 UTF-8
- **평가 지표**: 분위기별 추천 차별성, 렌더 산출 성공, 테스트 통과
- **리스크/한계**: 단순 박스 매스·아이소메트릭 근사로 콘셉트 검토용으로 한정

## 8. 메모
- Pillow 기반 순수 소프트웨어 렌더러로 외부 3D 엔진 없이 동작합니다.
