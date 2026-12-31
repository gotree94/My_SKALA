# 6주차: Python과 기초통계 1

> **소속 영역:** 데이터·ML (120시간) | **주차 시간:** 40h (5일 × 8h)
> **과목별 배분:** Python 32h + 기초통계 8h = **40h**
> **기준 기술 스택:** Python 3.11 · venv/pip · Jupyter Notebook · requests · BeautifulSoup4 · SQLite3 · argparse · statistics · NumPy · SciPy · Matplotlib
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)

---

## 1. 학습 개요

5주차까지 우리는 Java·Spring Boot로 **데이터를 생산하는 API**와 PostgreSQL로 **데이터를 저장·집계하는 SQL**을 다뤘습니다. 6주차부터는 그 데이터를 **Python으로 수집·정제·해석하는 데이터 개발자**로 전환합니다. AI 서비스는 모델 하나로 완성되지 않습니다. 공개 API와 웹 페이지에서 데이터를 안정적으로 가져오고, 로그를 파싱해 문제를 진단하고, 숫자가 "평범한 흔들림"인지 "이상 징후"인지 통계로 판단하는 능력이 RAG·ML·MLOps 전 단계의 토대가 됩니다.

이번 주는 Python 문법의 실무적 사용(자료구조·컴프리헨션·함수·클래스·예외)에서 출발해, 파일 입출력과 HTTP 크롤링을 거쳐 **재현 가능한 데이터 수집 파이프라인**을 완성하고, 기술통계와 확률분포로 데이터의 성격을 수치화합니다.

**학습 목표**

1. `venv` 가상환경과 `requirements.txt`로 프로젝트별 의존성을 격리하고, Jupyter Notebook에서 코드·설명·결과를 함께 기록할 수 있습니다.
2. list/tuple/dict/set과 컴프리헨션, 문자열·정규식을 활용해 실제 로그·텍스트 데이터를 원하는 형태로 변환할 수 있습니다.
3. 함수(기본값, `*args`/`**kwargs`, 타입 힌트), 모듈·패키지, 클래스·dunder 메서드, 예외 처리를 읽고 쓸 수 있습니다.
4. CSV·JSON 파일을 안전하게 읽고 쓰며, 로그 분석 스크립트를 작성해 오류 빈도·응답 시간 요약을 뽑아낼 수 있습니다.
5. `requests`와 BeautifulSoup으로 공개 API(키 불필요)·RSS·공개 페이지를 수집하고, `robots.txt`·윤리 규칙을 준수하며 SQLite/CSV에 저장하는 CLI 프로그램을 만들 수 있습니다.
6. 평균·중앙값·분산·표준편차·IQR·왜도/첨도와 정규·이항·균등분포, Z-score를 계산하고 IQR 방식과 Z-score 방식의 이상치 탐지 차이를 설명할 수 있습니다.

**선수 지식**
5주차 SQL의 SELECT·GROUP BY·집계 개념, HTTP 메서드·상태 코드·JSON 구조, 기본적인 파일 경로 개념(절대/상대 경로), 터미널 명령어(`cd`, `ls`/`dir`).

**핵심 키워드**
`venv`, `requirements.txt`, `Jupyter`, `컴프리헨션`, `정규식(re)`, `타입 힌트`, `dunder`, `CSV/JSON`, `requests`, `open-meteo`, `BeautifulSoup`, `robots.txt`, `argparse`, `SQLite`, `기술통계`, `IQR`, `Z-score`, `정규분포`, `이항분포`, `왜도/첨도`

**이번 주 최종 산출물**
- `collector.py`: 공개 API + RSS/공개 페이지를 수집→정제→SQLite/CSV 저장하는 CLI 데이터 수집 프로그램 (`argparse`, `logging`, `robots.txt` 준수)
- `log_analyzer.py`: 접근 로그 요약 스크립트
- `stats_lab.ipynb`: 기술통계·분포 시뮬레이션·IQR/Z-score 이상치 탐지 비교 노트북

---

## 2. 주차 시간표 (40시간)

매일 **오전 3h(퀴즈 0.5h + 이론 2.5h)** + **오후 5h(실습 4h + 리뷰/회고 1h)** 로 진행합니다.

| 일차 | 과목(시간) | 오전 3h (퀴즈 0.5h + 이론 2.5h) | 오후 5h (실습 4h + 리뷰/회고 1h) | 일일 산출물 |
|---|---|---|---|---|
| **D26** | Python 8h | 가상환경(`venv`, `pip`, `requirements.txt`), Jupyter Notebook, 자료구조(list/tuple/dict/set), 컴프리헨션 | 개발환경 구축, 컴프리헨션·문자열·정규식 기초 실습 | `requirements.txt`, `basics_lab.ipynb`, `regex_practice.py` |
| **D27** | Python 8h | 함수(기본값, `*args`/`**kwargs`, 타입 힌트), 모듈·패키지, 클래스·dunder 메서드, 예외 처리 | CSV·JSON 파일 처리와 로그 분석 스크립트 작성 | `log_analyzer.py`, `sample_access.log`, 분석 요약 JSON |
| **D28** | Python 8h | `requests` 라이브러리, HTTP 헤더·쿼리 파라미터·JSON, 오픈 API 명세 읽기 | 공개 API(날씨 open-meteo 등 키 없이 쓸 수 있는 공개 API 우선 활용) 호출·수집·저장 스크립트 | `weather_collector.py`, `weather_seoul.csv` |
| **D29** | Python 8h | BeautifulSoup 크롤링 기초, `robots.txt`·법적/윤리적 주의사항, 스케줄링, 데이터 수집→정제→저장 파이프라인 | 데이터 수집 프로그램 완성(공개 API+RSS 또는 공개 페이지를 SQLite/CSV에 저장, 로깅, CLI 인자 `argparse` 지원) | `collector.py`, `skala_data.db`, `crawl_log.txt` |
| **D30** | 기초통계 8h | 기술통계(평균·중앙값·최빈값·분산·표준편차·IQR·왜도/첨도), 확률 기초, 정규분포·이항분포·균등분포, Z-score | `statistics`·`scipy.stats`·`numpy` 시뮬레이션, matplotlib 히스토그램·박스플롯, IQR·Z-score 이상치 탐지 비교 | `stats_lab.ipynb`, 이상치 비교 표·차트 |

> **시간 검증:** Python 8h × 4일 = 32h, 기초통계 8h × 1일 = 8h, **합계 40h**.

---

## 3. 이론 정리 (강의 노트)

### 3.1 가상환경(venv), pip, requirements.txt와 Jupyter Notebook

Python은 프로젝트마다 필요한 라이브러리 버전이 다릅니다. 어떤 프로젝트는 `numpy 1.26`, 다른 프로젝트는 `numpy 2.x`를 요구할 수 있는데, 전역(시스템) 파이썬에 모두 설치하면 충돌이 발생합니다. **가상환경(virtual environment)** 은 프로젝트 폴더 안에 독립된 Python 인터프리터와 `site-packages`를 만들어 이 충돌을 막습니다. Python 3.11 표준 라이브러리의 `venv`만으로 충분하며, `conda` 같은 별도 도구는 필요하지 않습니다.

`pip freeze > requirements.txt`로 현재 환경의 설치 목록을 파일로 고정하면, 동료나 배포 서버에서 `pip install -r requirements.txt` 한 줄로 **재현 가능한 환경**을 복원할 수 있습니다. 실무에서는 버전을 `==`로 고정하되, 직접 설치한 최상위 의존성과 자동 설치된 하위 의존성을 구분해 관리하기도 합니다(`pip-tools`, `poetry` 등). Jupyter Notebook은 `.ipynb` 파일에 **코드 + 마크다운 설명 + 실행 결과(그래프 포함)** 를 셀 단위로 저장하므로, 분석 과정과 근거를 함께 남기는 교재·보고서로 적합합니다.

| 명령 | Windows (PowerShell) | macOS/Linux | 의미 |
|---|---|---|---|
| 가상환경 생성 | `python -m venv .venv` | `python3 -m venv .venv` | `.venv` 폴더 생성 |
| 활성화 | `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` | 프롬프트에 `(.venv)` 표시 |
| 비활성화 | `deactivate` | `deactivate` | 전역 환경으로 복귀 |
| 패키지 설치 | `pip install requests` | `pip install requests` | 현재 가상환경에 설치 |
| 목록 저장 | `pip freeze > requirements.txt` | 동일 | 버전 고정 파일 생성 |
| 목록 복원 | `pip install -r requirements.txt` | 동일 | 환경 재현 |
| Jupyter 실행 | `jupyter notebook` 또는 `jupyter lab` | 동일 | 브라우저에서 Notebook 열기 |

```text
# requirements.txt (6주차 공통 기준)
requests==2.32.3
beautifulsoup4==4.12.3
numpy==1.26.4
scipy==1.13.1
matplotlib==3.9.2
pandas==2.2.3
jupyterlab==4.2.5
```

```python
# .gitignore에 반드시 포함할 항목
# .venv/
# __pycache__/
# *.pyc
# .ipynb_checkpoints/
# *.db
# .env
```

```python
# Jupyter 첫 셀: 환경 확인과 한글 폰트(Windows/Mac 공통) 설정
import sys
import platform
import matplotlib.pyplot as plt

print("Python:", sys.version.split()[0], "| OS:", platform.system())

if platform.system() == "Windows":
    plt.rcParams["font.family"] = "Malgun Gothic"
elif platform.system() == "Darwin":
    plt.rcParams["font.family"] = "AppleGothic"
else:
    plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False     # 음수 기호 깨짐 방지
```

**흔한 실수와 해결법**
- **실수:** PowerShell에서 `.\.venv\Scripts\activate` 실행 시 "실행 정책 때문에 차단됨" → `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 후 `.\.venv\Scripts\Activate.ps1`을 실행합니다.
- **실수:** `pip install`은 성공했는데 `ModuleNotFoundError` → 터미널 프롬프트에 `(.venv)`가 붙어 있는지, VS Code 인터프리터가 `.venv`를 가리키는지 확인합니다.
- **실수:** Jupyter 커널이 전역 Python을 바라봄 → 가상환경 활성화 상태에서 `pip install ipykernel` 후 `python -m ipykernel install --user --name skala-py311 --display-name "Python 3.11 (skala)"`로 커널을 등록합니다.

### 3.2 자료구조(list/tuple/dict/set)와 컴프리헨션

Python의 4대 내장 컬렉션은 **순서·변경 가능성·중복 허용 여부**로 구분합니다. `list`는 순서가 있고 수정 가능하며 중복을 허용합니다. `tuple`은 순서가 있지만 **불변**이라 좌표·DB 레코드·함수 반환값처럼 바뀌면 안 되는 데이터에 씁니다. `dict`는 `key: value` 매핑으로 Python 3.7부터 삽입 순서를 보장하며 조회가 평균 O(1)입니다. `set`은 순서가 없고 중복을 자동 제거하며 교집합·차집합 같은 집합 연산에 최적화되어 있습니다.

**컴프리헨션(comprehension)** 은 반복문 + `append`를 한 줄로 표현하는 Python 특유의 문법입니다. `[표현식 for 항목 in 반복대상 if 조건]` 형태이며, 리스트·딕셔너리·세트·제너레이터 모두에 적용할 수 있습니다. 데이터 전처리에서 필터링과 파생 컬럼 생성을 반복적으로 수행하므로 반드시 손에 익혀야 합니다. 단, **2중 이상 중첩하거나 조건이 3개를 넘어가면 가독성이 급격히 떨어지므로 일반 `for` 루프로 되돌리는 것이 좋습니다.**

| 자료구조 | 순서 | 수정 | 중복 | 표기 | 대표 메서드 |
|---|---|---|---|---|---|
| `list` | O | O | O | `[1, 2, 2]` | `append`, `extend`, `sort`, `pop` |
| `tuple` | O | X | O | `(1, 2, 2)` | `count`, `index`, 언패킹 |
| `dict` | O(3.7+) | O | key X | `{"a": 1}` | `get`, `items`, `keys`, `update` |
| `set` | X | O | X | `{1, 2}` | `add`, `union`, `intersection`, `difference` |

```python
# collections_lab.py — 4대 자료구조와 컴프리헨션 실습
from collections import Counter

orders = [
    {"id": 1, "customer": "김민수", "amount": 129000, "city": "Seoul"},
    {"id": 2, "customer": "이서연", "amount":  45000, "city": "Busan"},
    {"id": 3, "customer": "김민수", "amount":  28000, "city": "Seoul"},
    {"id": 4, "customer": "박준호", "amount":  89000, "city": "Daegu"},
    {"id": 5, "customer": "이서연", "amount": 150000, "city": "Busan"},
]

# 1) 리스트 컴프리헨션: 10만원 이상 주문의 금액만 추출
high_amounts = [o["amount"] for o in orders if o["amount"] >= 100_000]
print("고액 주문:", high_amounts)                     # [129000, 150000]

# 2) 파생값 + 조건부 표현식(삼항 연산)
labels = ["VIP" if o["amount"] >= 100_000 else "NORMAL" for o in orders]
print("등급 라벨:", labels)

# 3) 딕셔너리 컴프리헨션: 고객별 총 주문금액
totals: dict[str, int] = {}
for o in orders:
    totals[o["customer"]] = totals.get(o["customer"], 0) + o["amount"]
print("고객별 합계:", totals)                         # {'김민수': 157000, ...}

# 4) 세트: 중복 제거 및 집합 연산
seoul_customers = {o["customer"] for o in orders if o["city"] == "Seoul"}
busan_customers = {o["customer"] for o in orders if o["city"] == "Busan"}
print("서울 고객:", seoul_customers)
print("양 도시 모두:", seoul_customers & busan_customers)
print("서울만:", seoul_customers - busan_customers)

# 5) 제너레이터 표현식: 전체 리스트를 만들지 않고 합계만 계산(메모리 절약)
total_revenue = sum(o["amount"] for o in orders)
print("총 매출:", f"{total_revenue:,}원")

# 6) Counter: 빈도 집계(로그 분석에서 자주 사용)
city_counts = Counter(o["city"] for o in orders)
print("도시별 주문 수:", city_counts.most_common())

# 7) tuple 언패킹과 불변성
coord = (37.5665, 126.9780)
lat, lon = coord
print(f"위도={lat}, 경도={lon}")
```

**흔한 실수와 해결법**
- **실수:** 가변 객체를 기본값으로 사용(`def add(item, bucket=[])`) → 모든 호출이 같은 리스트를 공유합니다. `bucket=None`으로 두고 함수 내부에서 `bucket = [] if bucket is None else bucket`으로 생성합니다.
- **실수:** `d["없는키"]`로 조회해 `KeyError` → `d.get("없는키", 0)` 또는 `d.setdefault("키", [])`을 사용합니다.
- **실수:** `set`에 리스트를 넣음(`TypeError: unhashable type`) → `tuple`로 바꿔 넣습니다.
- **실수:** `sorted(orders, key=lambda o: o["amount"], reverse=True)`에서 `o`를 `x`로 오타 → 컴프리헨션/람다 변수명을 일관되게 유지합니다.

### 3.3 문자열과 정규식 기초

로그·HTML·JSON 텍스트에서 원하는 패턴을 뽑아낼 때 정규식(Regular Expression)이 핵심 도구입니다. Python의 `re` 모듈은 `re.search`(처음 일치 위치 찾기), `re.findall`(모든 일치 문자열 리스트), `re.sub`(치환), `re.compile`(패턴 재사용·속도 개선)을 제공합니다. 자주 쓰는 메타문자는 `.`(임의 1글자), `\d`(숫자), `\w`(영문·숫자·밑줄), `\s`(공백), `+`(1회 이상), `*`(0회 이상), `?`(0 또는 1회, 또는 비탐욕), `{m,n}`(횟수 범위), `^/$`(문자열 시작/끝), `(...)`(그룹 캡처)입니다.

정규식은 **가능하면 단순하게**, 그리고 **필요하면 `re.VERBOSE`로 주석을 달아** 작성합니다. 이메일·전화번호처럼 완벽한 검증이 필요한 경우 정규식만으로는 한계가 있으므로, 5주차에서 배운 `@Email` 검증 라이브러리나 전용 파서를 함께 쓰는 것이 안전합니다. 로그 파싱에서는 `(?P<name>...)` 이름 붙은 그룹을 쓰면 `match.groupdict()`로 바로 딕셔너리를 얻을 수 있어 실무에서 매우 편리합니다.

| 패턴 | 의미 | 예시 매칭 |
|---|---|---|
| `\d{4}-\d{2}-\d{2}` | 날짜형 8자리 | `2025-01-20` |
| `[A-Za-z0-9_]+` | 영문·숫자·밑줄 | `user_01` |
| `(?P<status>\d{3})` | 이름 붙은 3자리 숫자 그룹 | `200`, `404` |
| `\S+` | 공백 아닌 문자열 1개 이상 | `/api/products` |
| `.*?` | 비탐욕 임의 문자 | 태그 내부 최소 매칭 |

```python
# regex_practice.py — 접근 로그 한 줄 파싱
import re

LOG_PATTERN = re.compile(
    r"^(?P<ip>\d{1,3}(?:\.\d{1,3}){3})\s+"
    r"-\s+-\s+\[(?P<timestamp>[^\]]+)\]\s+"
    r'"(?P<method>GET|POST|PUT|PATCH|DELETE)\s+'
    r'(?P<path>\S+)\s+HTTP/(?P<version>[\d.]+)"\s+'
    r"(?P<status>\d{3})\s+(?P<bytes>\d+|-)"
    r"(?:\s+(?P<latency_ms>\d+(?:\.\d+)?))?$"
)

sample_lines = [
    '127.0.0.1 - - [20/Jan/2025:10:15:03 +0900] "GET /api/products HTTP/1.1" 200 1234 18.4',
    '10.0.0.5 - - [20/Jan/2025:10:15:07 +0900] "POST /api/orders HTTP/1.1" 401 128 6.2',
    '10.0.0.7 - - [20/Jan/2025:10:15:09 +0900] "DELETE /api/products/3 HTTP/1.1" 403 - 3.1',
]

for line in sample_lines:
    m = LOG_PATTERN.match(line)
    if m is None:
        print("파싱 실패:", line)
        continue
    data = m.groupdict()
    print(f"{data['method']:6} {data['path']:20} -> {data['status']} "
          f"({data['latency_ms']} ms)")

# 문자열 기본 처리와 치환
raw = "  SKALA, Python 3.11 ; 데이터수집  "
cleaned = ",".join(part.strip() for part in raw.split(","))
print("정제:", cleaned)
print("숫자만 추출:", re.findall(r"\d+(?:\.\d+)?", "Python 3.11, 40시간, 0.95점"))
print("마스킹:", re.sub(r"(\d{3})-\d{4}-\d{4}", r"\1-****-****", "010-1234-5678"))
```

**흔한 실수와 해결법**
- **실수:** `re.match`로 문자열 중간의 패턴을 찾으려 함 → `match`는 **시작만** 검사합니다. 중간 검색은 `re.search` 또는 `re.findall`을 사용합니다.
- **실수:** `.*`를 탐욕적으로 써 HTML 태그가 한 줄 다 잡힘 → `.*?`(비탐욕) 또는 `[^>]+`를 씁니다.
- **실수:** 백슬래시 이스케이프를 잊어 `"\d"` 경고가 뜸 → raw string `r"\d"`를 사용합니다.

### 3.4 함수(기본값, *args/**kwargs, 타입 힌트), 모듈·패키지

함수는 입력을 받아 출력을 돌려주는 재사용 가능한 단위입니다. **기본값 인자**는 호출 편의를 높이지만 앞서 말한 가변 객체 함정이 있습니다. `*args`는 개수가 불확실한 위치 인자를 `tuple`로, `**kwargs`는 키워드 인자를 `dict`로 받습니다. **타입 힌트**(`def f(x: int, y: str = "a") -> list[float]:`)는 런타임에 강제하지는 않지만, IDE 자동완성·정적 검사(`mypy`, `pyright`)·문서화에 큰 도움이 되므로 실무 코드의 표준입니다.

**모듈**은 `.py` 파일 하나, **패키지**는 `__init__.py`(Python 3.3+ 네임스페이스 패키지는 생략 가능)를 포함한 디렉터리입니다. `if __name__ == "__main__":` 블록은 "이 파일을 직접 실행할 때만" 동작하므로, 모듈로 import될 때 부수 효과(파일 삭제·API 호출 등)를 막아줍니다. 패키지 구조를 `src/`로 분리하면 테스트와 배포가 깔끔해집니다.

```python
# stats_utils.py — 모듈 예시 (재사용 가능한 함수 모음)
from typing import Iterable

def mean(values: Iterable[float]) -> float:
    """산술 평균을 반환합니다. 빈 이터러블은 0.0으로 처리합니다."""
    nums = list(values)
    return sum(nums) / len(nums) if nums else 0.0

def summarize(*numbers: float, label: str = "요약", unit: str = "") -> dict[str, float | str]:
    """가변 인자 *numbers와 키워드 인자 **kwargs를 함께 사용합니다."""
    return {
        "label": label,
        "count": len(numbers),
        "mean": round(mean(numbers), 3),
        "min": min(numbers) if numbers else 0,
        "max": max(numbers) if numbers else 0,
        "unit": unit,
    }

if __name__ == "__main__":
    print(summarize(10, 20, 30, label="주문금액", unit="천원"))
```

```python
# 패키지 사용 예시
# 프로젝트 구조:
#   skala_utils/
#     __init__.py       -> from .stats_utils import mean, summarize
#     stats_utils.py
#   run.py
from skala_utils import mean, summarize
print(mean([2, 4, 4, 4, 5, 5, 7, 9]))
```

**흔한 실수와 해결법**
- **실수:** `def f(a, *args, b=1)`처럼 `*args` 뒤에 위치 인자를 둠 → 문법 오류입니다. 키워드 전용 인자는 `*args` 뒤에 올 수 있습니다.
- **실수:** `ModuleNotFoundError: No module named 'skala_utils'` → 실행 위치가 패키지 상위 폴더인지, `PYTHONPATH`가 맞는지 확인하고 가상환경 인터프리터로 실행합니다.
- **실수:** 타입 힌트를 `list[str]`로 썼는데 Python 3.8 이하에서 오류 → 6주차 기준 Python 3.11이므로 `list[str]`, `dict[str, int]`, `int | None`을 그대로 사용할 수 있습니다.

### 3.5 클래스·dunder 메서드와 예외 처리

클래스는 **데이터(속성)** 와 **동작(메서드)** 을 묶는 설계 단위입니다. `__init__`은 객체 생성 시 초기화, `__str__`은 `print(obj)`의 출력, `__repr__`은 개발자용 표현, `__len__`은 `len(obj)`, `__eq__`는 `==` 비교, `__call__`은 `obj()` 호출을 정의하는 **dunder(double underscore) 메서드**입니다. `@dataclass`를 쓰면 `__init__`, `__repr__`, `__eq__`를 자동 생성해 데이터 전달 객체(DTO)를 간결하게 만들 수 있습니다.

예외 처리는 `try / except / else / finally` 구조로 작성합니다. **필요한 예외만 좁게 잡는 것**이 원칙입니다. `except Exception: pass`로 모든 오류를 삼키면 API 응답 오류·파일 손상 같은 장애가 조용히 묻혀 디버깅이 불가능해집니다. 사용자 정의 예외를 만들어 "수집 실패"와 "파싱 실패"를 구분하면 재시도 정책을 세울 수 있습니다. `raise ... from e`로 원인 예외를 보존하면 traceback이 끊기지 않습니다.

```python
# models.py — dataclass와 dunder 메서드
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class WeatherRecord:
    city: str
    observed_at: datetime
    temperature: float
    precipitation: float
    tags: list[str] = field(default_factory=list)   # 가변 기본값은 default_factory!

    @property
    def is_raining(self) -> bool:
        return self.precipitation > 0.0

    def __str__(self) -> str:
        return (f"[{self.city}] {self.observed_at:%Y-%m-%d %H:%M} "
                f"{self.temperature:.1f}°C, 강수 {self.precipitation:.1f}mm")

# 예외 계층과 안전한 파싱
class CollectorError(Exception):
    """수집 파이프라인 공통 예외"""

class ParseError(CollectorError):
    """응답 형식이 예상과 다를 때"""

def to_float(value: object, field_name: str) -> float:
    try:
        return float(value)          # type: ignore[arg-type]
    except (TypeError, ValueError) as exc:
        raise ParseError(f"필드 '{field_name}'를 숫자로 변환할 수 없습니다: {value!r}") from exc

if __name__ == "__main__":
    rec = WeatherRecord("Seoul", datetime(2025, 1, 20, 12), 3.5, 0.0)
    print(rec)
    print("비 오는가?", rec.is_raining)
    print("온도:", to_float("3.5", "temperature"))
    try:
        to_float("N/A", "temperature")
    except ParseError as e:
        print("예외 처리:", e, "| 원인:", type(e.__cause__).__name__)
```

**흔한 실수와 해결법**
- **실수:** `@dataclass` 필드에 `tags: list[str] = []` → 모든 인스턴스가 같은 리스트를 공유합니다. `field(default_factory=list)`를 사용합니다.
- **실수:** `except ValueError, KeyError:` → Python 3 문법 오류. `except (ValueError, KeyError):`로 튜플에 담습니다.
- **실수:** 예외를 로그만 남기고 계속 진행해 빈 파일이 저장됨 → 실패는 명시적으로 재 던지거나(`raise`), 실패 건수와 성공 건수를 분리해 기록합니다.

### 3.6 CSV·JSON 파일 처리와 로그 분석 기초

실무 데이터는 대부분 CSV(표 형태)와 JSON(계층 형태)으로 주고받습니다. Python 표준 라이브러리 `csv`·`json`만으로 충분히 처리할 수 있으며, **파일은 반드시 `with open(..., encoding="utf-8")`로 열어** 닫힘을 보장합니다. Windows에서 한글 CSV를 열 때 인코딩이 `cp949`로 저장된 경우가 있으므로, 직접 만드는 파일은 항상 UTF-8로 통일하고 외부 파일은 `utf-8-sig`(BOM 제거)를 시도합니다.

로그 분석은 "텍스트 → 구조화된 딕셔너리 → 집계"의 전형적인 파이프라인입니다. 3.3절 정규식으로 각 줄을 파싱하고, `collections.Counter`로 상태 코드별 건수를 세고, 응답 시간 리스트로 평균·최대·p95를 구합니다. **p95(95백분위수)** 는 "빠른 요청 95%가 이 시간 이내"를 뜻하는 실무 핵심 지표로, 평균보다 이상치(느린 요청)에 덜 흔들립니다.

| 형식 | 계층 | 장점 | 주의점 |
|---|---|---|---|
| CSV | 2차원 표 | 엑셀·DB 호환, 용량 작음 | 타입 정보 없음, 쉼표/개행 이스케이프 |
| JSON | 트리(중첩) | API 표준, 계층 표현 | 용량 큼, `NaN`/`Infinity` 비표준 |
| SQLite | 관계형 표 | SQL 조회·인덱스·트랜잭션 | 단일 파일, 동시 쓰기 제약 |

```python
# file_io_lab.py — CSV/JSON 읽기·쓰기와 기본 집계
import csv
import json
from pathlib import Path

rows = [
    {"timestamp": "2025-01-20T10:15:03", "method": "GET",  "path": "/api/products", "status": 200, "latency_ms": 18.4},
    {"timestamp": "2025-01-20T10:15:07", "method": "POST", "path": "/api/orders",   "status": 401, "latency_ms":  6.2},
    {"timestamp": "2025-01-20T10:15:09", "method": "GET",  "path": "/api/products/1", "status": 200, "latency_ms": 42.1},
]

out_dir = Path("outputs")
out_dir.mkdir(parents=True, exist_ok=True)

# 1) CSV 쓰기 (newline="" 필수: Windows에서 빈 줄 방지)
with (out_dir / "access.csv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

# 2) CSV 읽기 + 숫자 타입 변환
parsed: list[dict] = []
with (out_dir / "access.csv").open("r", encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        row["status"] = int(row["status"])
        row["latency_ms"] = float(row["latency_ms"])
        parsed.append(row)

# 3) JSON 저장/로드 (ensure_ascii=False로 한글 유지, indent로 가독성)
summary = {
    "total_requests": len(parsed),
    "error_count": sum(1 for r in parsed if r["status"] >= 400),
    "avg_latency_ms": round(sum(r["latency_ms"] for r in parsed) / len(parsed), 2),
}
(out_dir / "summary.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
loaded = json.loads((out_dir / "summary.json").read_text(encoding="utf-8"))
print(loaded)
```

**흔한 실수와 해결법**
- **실수:** `open(..., "w")`에서 `newline=""`을 빼먹어 Windows에서 행 사이에 빈 줄이 생김 → 항상 `newline=""`을 지정합니다.
- **실수:** `json.dumps` 결과에 `\uae40\ubbfc\uc218` 같이 한글이 유니코드 이스케이프로 나옴 → `ensure_ascii=False`를 추가합니다.
- **실수:** CSV 값을 문자열로 둔 채 `sum(row["latency_ms"])` → `TypeError` 또는 문자열 이어붙임. 읽는 시점에 `float()`으로 변환합니다.

### 3.7 `requests` 라이브러리와 HTTP·오픈 API 명세 읽기

`requests`는 HTTP 요청을 가장 직관적으로 보내는 Python 라이브러리입니다. `requests.get(url, params={...}, headers={...}, timeout=10)`에서 **쿼리 파라미터는 `params` 딕셔너리로 넘기면 URL 인코딩을 자동으로 처리**합니다. 응답 객체의 `status_code`, `headers`, `.json()`, `.text`, `.raise_for_status()`를 읽어 결과를 검증합니다. `timeout`을 반드시 지정하지 않으면 네트워크 장애 시 프로그램이 무한정 멈출 수 있습니다.

오픈 API 명세를 읽을 때 확인할 항목은 ① 엔드포인트 URL과 버전, ② 필수/선택 쿼리 파라미터와 단위(예: 섭씨/화씨, UTC/로컬), ③ 인증 방식(API Key 헤더 vs 쿼리), ④ 응답 JSON의 키 구조, ⑤ 호출 제한(Rate Limit)과 이용 약관입니다. **6주차에서는 API 키가 필요 없는 `open-meteo`를 우선 사용**해 환경 변수 설정 없이도 모든 교육생이 동일하게 실습할 수 있게 합니다.

| HTTP 상태 | 의미 | 실무 대응 |
|---|---|---|
| `200 OK` | 성공 | 응답 파싱 |
| `400 Bad Request` | 파라미터 오류 | 필수 파라미터·값 범위 점검 |
| `401 / 403` | 인증/권한 | 키·토큰 확인(5주차 JWT와 연결) |
| `404 Not Found` | 경로 없음 | URL 오타 확인 |
| `429 Too Many Requests` | 호출 한도 초과 | `Retry-After` 대기 + 지수 백오프 |
| `500 / 503` | 서버 장애 | 재시도(최대 3회) 후 실패 기록 |

```python
# api_basics.py — open-meteo(API 키 불필요) 호출 예시
import requests

ENDPOINT = "https://api.open-meteo.com/v1/forecast"
PARAMS = {
    "latitude": 37.5665,          # 서울 시청 위도
    "longitude": 126.9780,        # 서울 시청 경도
    "hourly": "temperature_2m,precipitation",
    "timezone": "Asia/Seoul",
    "past_days": 1,
    "forecast_days": 1,
}

try:
    response = requests.get(ENDPOINT, params=PARAMS, timeout=10)
    response.raise_for_status()   # 4xx/5xx면 HTTPError 발생
    payload = response.json()
    times = payload["hourly"]["time"]
    temps = payload["hourly"]["temperature_2m"]
    print("요청 URL:", response.url)
    print("시간 개수:", len(times), "| 첫 시각:", times[0], "| 첫 기온:", temps[0], "°C")
except requests.exceptions.Timeout:
    print("요청 시간 초과: timeout을 늘리거나 네트워크를 확인하세요")
except requests.exceptions.HTTPError as exc:
    print("HTTP 오류:", exc.response.status_code, exc.response.text[:200])
except requests.exceptions.RequestException as exc:
    print("네트워크 오류:", exc)
```

**흔한 실수와 해결법**
- **실수:** `requests.get(url, timeout=10)`에서 `timeout` 생략 → 서버가 응답하지 않으면 스크립트가 영구 정지됩니다. 항상 5~15초를 둡니다.
- **실수:** `response.json()` 전에 `raise_for_status()`를 안 함 → HTML 에러 페이지에서 `JSONDecodeError`가 발생해 원인이 흐려집니다.
- **실수:** URL에 `?`와 `&`를 손으로 이어 붙임 → 값에 `&`, 한글, 공백이 들어가면 깨집니다. `params`를 사용합니다.

### 3.8 BeautifulSoup, robots.txt, 윤리·스케줄링·데이터 파이프라인

`BeautifulSoup`은 HTML/XML을 파싱해 태그 트리로 탐색하는 라이브러리입니다. `soup.select("css_selector")`로 CSS 선택자(`h2.title`, `article a`, `div#content`)를 쓰면 직관적으로 원소를 찾을 수 있고, `.get_text(strip=True)`로 태그를 벗긴 순수 텍스트를 얻습니다. RSS(XML)는 `xml.etree.ElementTree`(표준 라이브러리)로 파싱할 수 있으며, 별도 `feedparser` 없이도 `<item>`의 `<title>`, `<link>`, `<pubDate>`를 읽을 수 있습니다.

**크롤링 윤리·법적 주의사항**은 실습 첫 시간에 반드시 짚습니다. ① `/robots.txt`의 `User-agent`, `Disallow`, `Crawl-delay`를 `urllib.robotparser.RobotFileParser`로 확인합니다. ② 비회원 공개 페이지·공개 API·RSS만 대상으로 하고, 로그인 뒤나 개인정보가 포함된 데이터는 수집하지 않습니다. ③ 저작권이 있는 본문을 그대로 재배포하지 않고 **제목·링크·요약·메타데이터** 수준으로 제한합니다. ④ 짧은 간격(예: 1~3초)의 `time.sleep`과 명확한 `User-Agent`로 서버에 부담을 주지 않습니다. ⑤ 서비스 약관(Terms of Service)과 개인정보 보호법을 준수합니다.

데이터 파이프라인은 **수집(Extract) → 정제(Transform) → 저장(Load)** 의 ET(L) 단계로 나누고, 각 단계의 실패를 로그에 남깁니다. 주기적 실행은 운영체제 스케줄러(Windows 작업 스케줄러 / Linux cron) 또는 `schedule`, `APScheduler` 라이브러리로 구현합니다. CLI 인자는 `argparse`로 받아 `--source api|rss|all`, `--days 7`, `--db skala_data.db`, `--log-level INFO`처럼 실행 조건을 외부에서 주입합니다.

```python
# robots_and_rss.py — robots.txt 확인 + RSS 파싱 예시
import time
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET

def can_fetch(base_url: str, path: str, user_agent: str = "SKALA-Edu-Collector/1.0") -> bool:
    parser = urllib.robotparser.RobotFileParser()
    parser.set_url(base_url.rstrip("/") + "/robots.txt")
    try:
        parser.read()
    except Exception as exc:                 # robots.txt가 없거나 접속 불가면 보수적으로 False
        print(f"robots.txt 확인 실패({exc}): 수집을 중단합니다")
        return False
    return parser.can_fetch(user_agent, path)

def parse_rss(xml_text: str) -> list[dict[str, str]]:
    root = ET.fromstring(xml_text)
    items = []
    for item in root.findall(".//item"):
        items.append({
            "title": (item.findtext("title") or "").strip(),
            "link": (item.findtext("link") or "").strip(),
            "pub_date": (item.findtext("pubDate") or "").strip(),
        })
    return items

if __name__ == "__main__":
    base = "https://www.python.org"
    print("파이썬 공식 블로그 RSS 수집 허용?", can_fetch(base, "/blogs/rss.xml"))
    req = urllib.request.Request(
        base + "/blogs/rss.xml",
        headers={"User-Agent": "SKALA-Edu-Collector/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        entries = parse_rss(resp.read().decode("utf-8"))
    for e in entries[:3]:
        print("-", e["title"], "|", e["link"])
    time.sleep(1)   # 서버 예의: 요청 사이 간격 두기
```

**흔한 실수와 해결법**
- **실수:** `robots.txt` 검사 없이 무한 루프로 페이지 긁기 → 차단·법적 분쟁 위험. 허용 여부와 `Crawl-delay`를 먼저 확인합니다.
- **실수:** `soup.get_text()` 결과에 탭·개행이 잔뜩 남음 → `" ".join(soup.get_text().split())`로 공백을 정규화합니다.
- **실수:** 한국어 사이트에서 `UnicodeDecodeError` → `response.encoding = response.apparent_encoding` 또는 `response.content.decode("utf-8", errors="replace")`를 적용합니다.
- **실수:** `argparse` 없이 하드코딩한 경로 → 실행 환경마다 수정해야 합니다. `--output`, `--days`로 옵션화합니다.

### 3.9 기술통계와 확률 기초 (직관 + 숫자 계산)

기술통계(Descriptive Statistics)는 **수집한 데이터를 왜곡 없이 요약**하는 첫 단계입니다. 중심 경향을 나타내는 평균(mean), 중앙값(median), 최빈값(mode)이 있고, 퍼짐 정도를 나타내는 범위(range), 분산(variance), 표준편차(standard deviation), 사분위수 범위(IQR)가 있습니다. 데이터에 **이상치(extreme value)** 가 있으면 평균은 크게 끌려가지만 중앙값은 거의 그대로이므로, 이상치 가능성이 있는 금액·지연 시간 데이터는 **중앙값 + IQR**을 함께 봅니다.

예로 데이터 `[2, 4, 4, 4, 5, 5, 7, 9]`를 계산해 봅시다. 합계는 `40`, 개수는 `8`이므로 **평균 = 40 / 8 = 5.0** 입니다. 오름차순 정렬 시 가운데 두 값은 4번째 `4`와 5번째 `5`이므로 **중앙값 = (4 + 5) / 2 = 4.5**, 가장 자주 나온 `4`가 **최빈값**입니다. 편차 제곱합은 `9+1+1+1+0+0+4+16 = 32`이므로 **모분산 = 32 / 8 = 4.0, 모표준편차 = 2.0** 입니다(표본분산은 `32 / 7 ≈ 4.571`, 표본표준편차 `≈ 2.138`). 마지막 값을 `9` 대신 `90`으로 바꾸면 평균은 `131 / 8 = 16.375`로 튀지만 중앙값은 여전히 `4.5`입니다. 이것이 평균의 민감성과 중앙값의 강건성(robustness)을 보여주는 직관적 예시입니다.

**사분위수와 IQR**: 데이터를 오름차순으로 늘어놓고 25%(Q1), 50%(Q2=중앙값), 75%(Q3)로 나눕니다. `IQR = Q3 - Q1`은 **가운데 50% 데이터가 차지하는 폭**입니다. 흔한 **이상치 기준(Tukey fence)** 은 `Q1 - 1.5 × IQR` 미만 또는 `Q3 + 1.5 × IQR` 초과입니다. 예: `[10, 12, 14, 15, 18, 20, 22, 100]`에서 Q1=13.5, Q3=21, IQR=7.5 → 상한 = `21 + 1.5×7.5 = 32.25` → `100`이 이상치로 판정됩니다.

| 지표 | 계산식 | 직관 | 이상치 영향 |
|---|---|---|---|
| 평균 | $\bar{x} = \frac{1}{n}\sum x_i$ | 무게 중심 | 큼 |
| 중앙값 | 정렬 후 가운데 값 | 정확히 반의 경계 | 작음 |
| 모분산 | $\sigma^2 = \frac{1}{n}\sum (x_i-\mu)^2$ | 평균 거리의 제곱 | 큼 |
| 표본분산 | $s^2 = \frac{1}{n-1}\sum (x_i-\bar{x})^2$ | 모분산의 불편 추정량 | 큼 |
| 표준편차 | $\sqrt{\sigma^2}$ | 평균과 같은 단위의 퍼짐 | 큼 |
| IQR | $Q3 - Q1$ | 중간 50%의 폭 | 작음 |
| 왜도(Skewness) | 3차 모멘트 표준화 | 꼬리의 방향(오른쪽 긴 꼬리 = 양의 왜도) | 큼 |
| 첨도(Kurtosis) | 4차 모멘트 표준화 | 꼬리 두께·뾰족함(정규분포 초과첨도 = 0) | 큼 |

**확률 기초**: 확률은 `0 ≤ P(A) ≤ 1`이고, 모든 상호 배타적 사건의 확률 합은 1입니다. 조건부 확률은 $P(A|B) = \frac{P(A \cap B)}{P(B)}$이며, **독립**은 $P(A \cap B) = P(A)P(B)$일 때를 말합니다. 흔한 함정인 **베이즈 정리**는 $P(A|B) = \frac{P(B|A)P(A)}{P(B)}$로, "양성 판정을 받았을 때 실제 질병일 확률"처럼 사전 확률(기저율)을 고려할 때 필수입니다. 예: 유병률 1%, 검사 민감도 99%, 위양성률 5%라면 $P(\text{질병}|+) = \frac{0.99 \times 0.01}{0.99\times0.01 + 0.05\times0.99} \approx 16.7\%$로, 직관보다 훨씬 낮습니다.

```python
# descriptive_stats.py — 직접 계산 + statistics 모듈 교차 검증
import statistics as st

data = [2, 4, 4, 4, 5, 5, 7, 9]
n = len(data)
mean = sum(data) / n
median = st.median(data)
mode = st.multimode(data)[0]
pvar = sum((x - mean) ** 2 for x in data) / n        # 모분산
svar = st.variance(data)                             # 표본분산 (n-1)
pstd, sstd = pvar ** 0.5, svar ** 0.5
q1 = st.quantiles(data, n=4)[0]
q3 = st.quantiles(data, n=4)[2]
iqr = q3 - q1

print(f"평균={mean}, 중앙값={median}, 최빈값={mode}")
print(f"모분산={pvar:.3f}, 모표준편차={pstd:.3f}")
print(f"표본분산={svar:.3f}, 표본표준편차={sstd:.3f}")
print(f"Q1={q1}, Q3={q3}, IQR={iqr:.2f}")
print("이상치 상한(Q3+1.5IQR):", round(q3 + 1.5 * iqr, 2))

# 이상치 하나가 평균을 어떻게 끌어올리는지 확인
outlier_data = data[:-1] + [90]
print("90 삽입 후 평균:", round(sum(outlier_data) / n, 3),
      "| 중앙값:", st.median(outlier_data))
```

**흔한 실수와 해결법**
- **실수:** `statistics.variance`와 `numpy.var`의 값이 다름 → `statistics.variance`는 **표본(n-1)**, `numpy.var` 기본은 **모분산(n)** 입니다. `numpy.var(..., ddof=1)`로 맞춥니다.
- **실수:** `statistics.mode([1, 1, 2, 2])`에서 Python 3.8 이하 오류 → 3.8+에서는 `multimode()`로 모든 최빈값을 받습니다.
- **실수:** 평균만 보고 "대부분 정상"이라고 결론 → 분포·중앙값·IQR·히스토그램을 함께 봅니다.

### 3.10 정규·이항·균등분포, Z-score와 이상치 탐지 비교

**균등분포** `Uniform(a, b)`는 구간 `[a, b]`의 모든 값이 같은 확률로 나오는 분포로, 난수 생성·시뮬레이션의 출발점입니다. 기댓값은 `(a+b)/2`, 분산은 `(b-a)²/12`입니다. **이항분포** `Binomial(n, p)`는 성공 확률 `p`인 독립 시행을 `n`번 했을 때 성공 횟수의 분포로, "100명 중 광고를 클릭한 사람 수", "API 호출 20번 중 실패 횟수"에 적합합니다. 확률 질량함수는 $P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}$, 기댓값 `np`, 분산 `np(1-p)`입니다.

**정규분포** `N(μ, σ²)`는 종 모양의 대칭 분포로, 자연현상·측정 오차·많은 독립 변수의 합에서 자주 나타납니다. **경험칙(68-95-99.7)**: μ±1σ 안에 약 68%, μ±2σ 안에 약 95%, μ±3σ 안에 약 99.7%의 데이터가 있습니다. **Z-score**는 $z = \frac{x - \mu}{\sigma}$로, "그 값이 평균에서 표준편차 몇 개 떨어져 있는지"를 알려주는 표준화 점수입니다. 예: 평균 응답시간 200ms, 표준편차 30ms일 때 290ms의 Z-score는 `(290-200)/30 = 3.0` → 정규분포를 가정하면 약 0.13%에 해당하는 드문 값입니다.

| 분포 | 파라미터 | 기댓값 | 분산 | 전형적 예 |
|---|---|---|---|---|
| 균등 `Uniform(a,b)` | `a, b` | `(a+b)/2` | `(b-a)²/12` | 0~10 난수 |
| 이항 `Binomial(n,p)` | 시행수 n, 성공률 p | `np` | `np(1-p)` | 10건 중 불량 건수 |
| 정규 `Normal(μ,σ)` | 평균 μ, 표준편차 σ | `μ` | `σ²` | 키·응답시간·오차 |

**IQR 방식 vs Z-score 방식 이상치 탐지**: IQR은 분포 형태를 가정하지 않고(비모수적) 중앙값·사분위수에 기반하므로 **왜도가 큰 금액·지연 데이터에 강건**합니다. Z-score는 평균·표준편차에 의존하므로 **정규분포에 가까운 데이터**에서 의미가 있고, 이상치 자체가 평균과 표준편차를 왜곡해 "이상치가 이상치를 가리는(masking)" 문제가 생길 수 있습니다. 실무에서는 두 방법을 동시에 적용해 **교집합(둘 다 이상치)은 확정 이상치, 하나만 해당하면 검토 대상**으로 분류합니다.

```python
# outlier_comparison.py — IQR vs Z-score 비교 (재현 가능한 시드)
import numpy as np
from scipy import stats

rng = np.random.default_rng(42)
normal_data = rng.normal(loc=200, scale=30, size=1000)   # 평균 200ms, 표준편차 30ms
normal_data = np.append(normal_data, [290, 310, 20])     # 이상치 3개 주입

# 1) Z-score 방식 |z| > 3
z_scores = np.abs(stats.zscore(normal_data))
z_outliers = normal_data[z_scores > 3]

# 2) IQR 방식
q1, q3 = np.percentile(normal_data, [25, 75])
iqr = q3 - q1
lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
iqr_outliers = normal_data[(normal_data < lower) | (normal_data > upper)]

print(f"평균={normal_data.mean():.1f}, 표준편차={normal_data.std(ddof=1):.1f}")
print(f"Z-score 이상치(|z|>3): {np.round(z_outliers, 1).tolist()} ({len(z_outliers)}건)")
print(f"IQR 경계: [{lower:.1f}, {upper:.1f}] -> 이상치 {np.round(iqr_outliers, 1).tolist()} ({len(iqr_outliers)}건)")

# 3) 확률 계산 예시: 이항분포와 정규분포
# 10번 호출 중 성공률 0.8일 때 정확히 8번 성공할 확률
print("P(X=8), Binomial(10,0.8):", round(stats.binom.pmf(8, 10, 0.8), 4))
# 정규분포 N(200,30)에서 290ms 초과 확률 (upper tail)
print("P(X>290), N(200,30):", round(stats.norm.sf(290, 200, 30), 5))
# 균등분포 U(0,10)에서 2~7 사이 확률
print("P(2<X<7), U(0,10):", round(stats.uniform.cdf(7, 0, 10) - stats.uniform.cdf(2, 0, 10), 2))
```

**흔한 실수와 해결법**
- **실수:** `stats.norm.pdf(290, 200, 30)`을 "290 초과 확률"로 오해 → `pdf`는 밀도(값 자체가 확률이 아님), **꼬리 확률은 `sf`(survival function)** 또는 `1 - cdf`입니다.
- **실수:** `np.random.normal()`에 시드를 안 줘 매번 결과가 달라짐 → `np.random.default_rng(42)`로 재현성을 확보합니다.
- **실수:** Z-score 기준을 무작정 `|z| > 2`로 적용해 정상 데이터를 대량 제거 → `3`을 기본으로 쓰고, 데이터 분포와 업무 맥락(예: 장애 알림 민감도)에 맞춰 조정합니다.

---

## 4. 실습 가이드 (단계별 따라하기)

### 실습 1. 개발환경 구축과 컴프리헨션·정규식 실습 (D26, 4h)

**목표:** `venv`로 격리 환경을 만들고, Jupyter에서 자료구조·컴프리헨션·정규식 실습을 완료합니다.
**준비물:** Python 3.11 설치, PowerShell(또는 터미널), VS Code / JupyterLab.

**1단계 — 프로젝트 폴더와 가상환경 생성**
```powershell
mkdir skala-python-w6
cd skala-python-w6
python --version                       # Python 3.11.x 확인
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

**2단계 — 패키지 설치 및 requirements.txt 고정**
```powershell
pip install "numpy==1.26.4" "scipy==1.13.1" "matplotlib==3.9.2" "requests==2.32.3" "beautifulsoup4==4.12.3" "jupyterlab==4.2.5"
pip freeze > requirements.txt
python -m ipykernel install --user --name skala-py311 --display-name "Python 3.11 (skala)"
jupyter lab
```
브라우저에 열린 JupyterLab에서 `Python 3.11 (skala)` 커널을 선택합니다.

**3단계 — 노트북 첫 셀: 환경·한글 폰트 설정**
3.1절의 환경 확인 코드를 붙여 넣고 실행합니다. Windows면 `Malgun Gothic`으로 한글이 깨지지 않아야 합니다.

**4단계 — 자료구조·컴프리헨션 실습**
3.2절 `collections_lab.py`의 코드를 셀 단위로 쪼개 실행하고, 아래 추가 과제를 완성합니다.

```python
# 추가 과제: 10만원 이상 주문만 골라 고객별 합계를 딕셔너리로 구하기
orders = [
    {"id": 1, "customer": "김민수", "amount": 129000},
    {"id": 2, "customer": "이서연", "amount":  45000},
    {"id": 3, "customer": "김민수", "amount":  28000},
    {"id": 4, "customer": "박준호", "amount": 150000},
]
vip_totals = {}
for o in (x for x in orders if x["amount"] >= 100_000):
    vip_totals[o["customer"]] = vip_totals.get(o["customer"], 0) + o["amount"]
print(vip_totals)     # 기대: {'김민수': 129000, '박준호': 150000}
```

**5단계 — 정규식 실습 파일 작성**
3.3절 `regex_practice.py`를 저장하고 `python regex_practice.py`로 실행합니다. 이후 아래 패턴을 직접 추가해 봅니다.

```python
import re
text = "주문번호: ORD-20250120-0031, 금액: 129,000원 / ORD-20250121-0042"
order_ids = re.findall(r"ORD-\d{8}-\d{4}", text)
amounts = re.findall(r"\d{1,3}(?:,\d{3})+", text)
print("주문번호:", order_ids)
print("금액:", amounts)
# 기대: ['ORD-20250120-0031', 'ORD-20250121-0042'] / ['129,000']
```

**6단계 — 검증 방법(기대 출력)**
`pip freeze` 결과에 설치한 패키지 버전이 모두 기록되어 있고, `python regex_practice.py`가 3줄의 메서드·경로·상태 코드를 오류 없이 출력하며, Jupyter 셀에서 `고액 주문: [129000, 150000]`와 `총 매출: 441,000원`이 나오면 성공입니다.

**막힐 때 체크리스트**
- `Activate.ps1` 실행policy 오류 → `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 후 재시도.
- Jupyter에서 `ModuleNotFoundError` → 커널이 `.venv`인지 확인하고 커널 재등록.
- 정규식이 `None`을 반환 → `re.match` 대신 `re.search`인지, 로그 줄의 공백·따옴표가 패턴과 정확히 일치하는지 확인.

### 실습 2. CSV·JSON 처리와 로그 분석 스크립트 (D27, 4h)

**목표:** 접근 로그 파일을 정규식으로 파싱해 CSV/JSON으로 저장하고, 상태 코드·응답 시간 요약 리포트를 출력하는 CLI 스크립트를 작성합니다.
**준비물:** 실습 1 가상환경, VS Code.

**1단계 — 샘플 로그 파일 생성**
`sample_access.log`에 3.3절 형식의 로그 20줄 이상(200/404/401/500 혼보, 지연 시간 5~1200ms)을 직접 작성합니다. 아래 생성 스크립트를 이용해도 됩니다.

```python
# make_sample_log.py
from pathlib import Path
import random

random.seed(7)
lines = []
for i in range(1, 31):
    status = random.choice([200, 200, 200, 200, 201, 400, 401, 404, 500])
    latency = round(random.uniform(3, 45) if status < 500 else random.uniform(300, 1200), 1)
    method = "GET" if i % 3 else "POST"
    path = "/api/products" if method == "GET" else "/api/orders"
    lines.append(
        f'10.0.0.{i % 10 + 1} - - [20/Jan/2025:10:{i:02d}:03 +0900] '
        f'"{method} {path} HTTP/1.1" {status} 512 {latency}')
Path("sample_access.log").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("로그", len(lines), "줄 생성 완료")
```

**2단계 — 분석 스크립트 전체 작성**

```python
# log_analyzer.py
"""접근 로그를 파싱해 상태 코드·지연 시간 요약을 CSV/JSON으로 저장합니다."""
import argparse
import csv
import json
import logging
import re
import statistics as st
from collections import Counter
from pathlib import Path

LOG_PATTERN = re.compile(
    r"^(?P<ip>\d{1,3}(?:\.\d{1,3}){3})\s+-\s+-\s+\[(?P<timestamp>[^\]]+)\]\s+"
    r'"(?P<method>[A-Z]+)\s+(?P<path>\S+)\s+HTTP/[\d.]+"\s+'
    r"(?P<status>\d{3})\s+(?P<bytes>\d+|-)\s+(?P<latency_ms>\d+(?:\.\d+)?)$"
)

class LogParseError(Exception):
    """한 줄 파싱 실패 시 발생"""

def parse_line(line: str, line_no: int) -> dict:
    m = LOG_PATTERN.match(line.strip())
    if m is None:
        raise LogParseError(f"{line_no}번째 줄 형식 불일치: {line[:80]}")
    rec = m.groupdict()
    rec["status"] = int(rec["status"])
    rec["latency_ms"] = float(rec["latency_ms"])
    return rec

def percentile(values: list[float], p: float) -> float:
    """선형 보간 백분위수 (numpy 없이 구현)"""
    s = sorted(values)
    if not s:
        return 0.0
    idx = (len(s) - 1) * p / 100
    lo, hi = int(idx), min(int(idx) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (idx - lo)

def analyze(log_path: Path, out_dir: Path) -> dict:
    records, failures = [], 0
    with log_path.open("r", encoding="utf-8-sig") as f:
        for no, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                records.append(parse_line(line, no))
            except LogParseError as exc:
                failures += 1
                logging.warning(str(exc))

    latencies = [r["latency_ms"] for r in records]
    status_counts = Counter(r["status"] for r in records)
    summary = {
        "source": str(log_path),
        "total_lines": len(records),
        "parse_failures": failures,
        "status_counts": dict(sorted(status_counts.items())),
        "error_rate_pct": round(100 * sum(v for k, v in status_counts.items() if k >= 400)
                                / max(len(records), 1), 2),
        "avg_latency_ms": round(st.mean(latencies), 2) if latencies else 0,
        "median_latency_ms": round(st.median(latencies), 2) if latencies else 0,
        "p95_latency_ms": round(percentile(latencies, 95), 2),
        "max_latency_ms": max(latencies) if latencies else 0,
        "slow_requests": [
            {"timestamp": r["timestamp"], "path": r["path"],
             "status": r["status"], "latency_ms": r["latency_ms"]}
            for r in records if r["latency_ms"] > 300
        ],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "parsed_access.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()) if records else ["status"])
        writer.writeheader()
        writer.writerows(records)
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary

def main() -> None:
    parser = argparse.ArgumentParser(description="접근 로그 요약 분석기")
    parser.add_argument("--log", default="sample_access.log", help="입력 로그 경로")
    parser.add_argument("--out", default="outputs", help="결과 폴더")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING"])
    args = parser.parse_args()

    logging.basicConfig(level=getattr(logging, args.log_level),
                        format="%(asctime)s %(levelname)s %(message)s")
    result = analyze(Path(args.log), Path(args.out))
    print(f"총 {result['total_lines']}건 | 오류율 {result['error_rate_pct']}% | "
          f"평균 {result['avg_latency_ms']}ms | p95 {result['p95_latency_ms']}ms")

if __name__ == "__main__":
    main()
```

**3단계 — 실행 및 결과 확인**
```powershell
python make_sample_log.py
python log_analyzer.py --log sample_access.log --out outputs --log-level INFO
```

**4단계 — 코드 리뷰 포인트 확인**
`percentile`의 선형 보간 공식, `max(len(records), 1)`로 0 나눗셈 방지, `encoding="utf-8-sig"`, `csv.DictWriter`의 `newline=""`을 각자 설명합니다.

**5단계 — 확장 실습**
상태 코드별 평균 지연 시간을 `status_latency` 키로 추가하고, `outputs/summary.json`에 함께 저장해 봅니다.

**6단계 — 검증 방법(기대 출력)**
```text
총 30건 | 오류율 30.0% | 평균 ...ms | p95 ...ms
```
`outputs/parsed_access.csv`에 30행 + 헤더, `outputs/summary.json`에 `status_counts`, `p95_latency_ms`, `slow_requests`가 존재하면 통과입니다.

**막힐 때 체크리스트**
- 파싱 실패가 다수 → 로그 줄 끝의 지연 시간이 없는 줄이 있는지, 정규식 `$` 앵커를 조정해야 하는지 확인.
- `ZeroDivisionError` → 빈 로그 파일을 넣었을 때 대비한 `max(..., 1)`이 적용됐는지 확인.
- 한글이 깨짐 → `encoding="utf-8-sig"`로 읽고 `ensure_ascii=False`로 씁니다.

### 실습 3. 공개 API + RSS 데이터 수집 파이프라인 완성 (D28~D29, 8h)

**목표:** 키 없이 호출 가능한 `open-meteo` 날씨 API와 Python 공식 블로그 RSS를 수집→정제→SQLite/CSV로 저장하는 **CLI 데이터 수집 프로그램**을 완성합니다. `argparse`, `logging`, `robots.txt`, 재시도, 중복 방지(`UNIQUE`)를 모두 포함합니다.
**준비물:** 실습 1~2 완성 환경, 인터넷 연결.

**1단계 — API 응답 구조 먼저 관찰하기**
3.7절 코드를 실행해 `payload.keys()`와 `payload["hourly"]`의 키를 확인합니다. 명세를 읽지 않고 필드명을 추측하지 않는 습관을 들입니다.

```python
import requests
r = requests.get("https://api.open-meteo.com/v1/forecast",
                 params={"latitude": 37.5665, "longitude": 126.9780,
                         "hourly": "temperature_2m,precipitation",
                         "timezone": "Asia/Seoul", "past_days": 7, "forecast_days": 1},
                 timeout=10)
r.raise_for_status()
data = r.json()
print("최상위 키:", list(data.keys()))
print("hourly 키:", list(data["hourly"].keys()))
print("첫 시각/기온/강수:", data["hourly"]["time"][0],
      data["hourly"]["temperature_2m"][0], data["hourly"]["precipitation"][0])
```

**2단계 — SQLite 테이블 설계**
```sql
CREATE TABLE IF NOT EXISTS weather (
    city TEXT NOT NULL,
    observed_at TEXT NOT NULL,
    temperature REAL NOT NULL,
    precipitation REAL NOT NULL,
    source TEXT NOT NULL,
    PRIMARY KEY (city, observed_at)      -- 재실행 시 중복 방지
);
CREATE TABLE IF NOT EXISTS articles (
    title TEXT NOT NULL,
    link TEXT NOT NULL UNIQUE,
    pub_date TEXT,
    source TEXT NOT NULL
);
```

**3단계 — 전체 수집 프로그램 작성 (`collector.py`)**

```python
#!/usr/bin/env python3
"""SKALA 데이터 수집 파이프라인: 공개 API + RSS -> SQLite/CSV.

사용 예:
    python collector.py --source all --days 7 --db skala_data.db --out outputs
"""
from __future__ import annotations

import argparse
import csv
import json
import logging
import sqlite3
import time
import urllib.robotparser
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

LOG = logging.getLogger("collector")
USER_AGENT = "SKALA-Edu-Collector/1.0 (+https://www.skala.ai)"
OPEN_METEO = "https://api.open-meteo.com/v1/forecast"
PYTHON_RSS = "https://www.python.org/blogs/rss.xml"

CITIES = {
    "Seoul": (37.5665, 126.9780),
    "Busan": (35.1796, 129.0756),
    "Daegu": (35.8714, 128.6014),
}


def check_robots(base_url: str, path: str) -> bool:
    """robots.txt를 확인해 수집 허용 여부를 반환합니다."""
    parser = urllib.robotparser.RobotFileParser()
    parser.set_url(base_url.rstrip("/") + "/robots.txt")
    try:
        parser.read()
        return parser.can_fetch(USER_AGENT, path)
    except Exception as exc:
        LOG.warning("robots.txt 조회 실패(%s) -> %s 수집 건너뜀", exc, base_url)
        return False


def request_with_retry(url: str, params: dict | None = None,
                       tries: int = 3, timeout: int = 10) -> requests.Response:
    """일시적 네트워크/5xx 오류에 대해 지수 백오프로 재시도합니다."""
    for attempt in range(1, tries + 1):
        try:
            resp = requests.get(
                url, params=params, timeout=timeout,
                headers={"User-Agent": USER_AGENT, "Accept": "application/json, application/xml"})
            resp.raise_for_status()
            return resp
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError,
                requests.exceptions.HTTPError) as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if status and 400 <= status < 500:
                raise                       # 클라이언트 오류는 재시도해도 해결되지 않음
            if attempt == tries:
                raise
            wait = 2 ** (attempt - 1)
            LOG.warning("요청 실패(%s), %d초 후 재시도 %d/%d", exc, wait, attempt + 1, tries)
            time.sleep(wait)
    raise RuntimeError("재시도 종료")


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS weather (
            city TEXT NOT NULL, observed_at TEXT NOT NULL,
            temperature REAL NOT NULL, precipitation REAL NOT NULL,
            source TEXT NOT NULL, PRIMARY KEY (city, observed_at)
        );
        CREATE TABLE IF NOT EXISTS articles (
            title TEXT NOT NULL, link TEXT NOT NULL UNIQUE,
            pub_date TEXT, source TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS crawl_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            started_at TEXT NOT NULL, source TEXT NOT NULL,
            fetched INTEGER NOT NULL, saved INTEGER NOT NULL
        );
    """)
    conn.commit()


def fetch_weather(days: int) -> list[dict]:
    """open-meteo 시간별 예보/실측을 도시별로 수집해 정제합니다."""
    records: list[dict] = []
    for city, (lat, lon) in CITIES.items():
        params = {
            "latitude": lat, "longitude": lon,
            "hourly": "temperature_2m,precipitation",
            "timezone": "Asia/Seoul", "past_days": days, "forecast_days": 1,
        }
        resp = request_with_retry(OPEN_METEO, params=params)
        hourly = resp.json()["hourly"]
        times, temps, rains = (hourly["time"], hourly["temperature_2m"],
                               hourly["precipitation"])
        for t, temp, rain in zip(times, temps, rains):
            if temp is None or rain is None:      # NaN/결측은 제외
                continue
            records.append({
                "city": city, "observed_at": t,
                "temperature": round(float(temp), 2),
                "precipitation": round(float(rain), 2),
                "source": "open-meteo",
            })
        LOG.info("%s 날씨 %d건 수집", city, len(times))
        time.sleep(0.5)                          # API 예의
    return records


def fetch_rss() -> list[dict]:
    """공개 RSS를 파싱해 제목·링크·발행일만 추출합니다(본문 재배포 금지)."""
    if not check_robots("https://www.python.org", "/blogs/rss.xml"):
        return []
    resp = request_with_retry(PYTHON_RSS)
    root = ET.fromstring(resp.content)
    records = []
    for item in root.findall(".//item"):
        title = " ".join((item.findtext("title") or "").split())
        link = (item.findtext("link") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        if title and link:
            records.append({"title": title, "link": link,
                            "pub_date": pub_date, "source": "python.org-blogs-rss"})
    return records


def fetch_html_headline() -> list[dict]:
    """BeautifulSoup 기초: 공개 페이지의 <title>과 메타 설명만 읽습니다."""
    url = "https://www.python.org/"
    if not check_robots("https://www.python.org", "/"):
        return []
    resp = request_with_retry(url)
    resp.encoding = resp.apparent_encoding or "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    meta = soup.find("meta", attrs={"name": "description"})
    description = meta.get("content", "").strip() if meta else ""
    return [{"title": title, "link": url, "pub_date": "",
             "source": "python.org-home-html", "description": description}]


def save_all(conn: sqlite3.Connection, weather: list[dict],
             articles: list[dict], out_dir: Path) -> tuple[int, int]:
    """SQLite UPSERT + CSV 스냅샷 저장. 중복 재실행에 안전합니다."""
    before = conn.total_changes
    conn.executemany("""
        INSERT INTO weather (city, observed_at, temperature, precipitation, source)
        VALUES (:city, :observed_at, :temperature, :precipitation, :source)
        ON CONFLICT(city, observed_at) DO UPDATE SET
            temperature=excluded.temperature,
            precipitation=excluded.precipitation
    """, weather)
    conn.executemany("""
        INSERT OR IGNORE INTO articles (title, link, pub_date, source)
        VALUES (:title, :link, :pub_date, :source)
    """, articles)
    conn.commit()
    saved = conn.total_changes - before

    out_dir.mkdir(parents=True, exist_ok=True)
    if weather:
        with (out_dir / "weather.csv").open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(weather[0].keys()))
            w.writeheader(); w.writerows(weather)
    if articles:
        (out_dir / "articles.json").write_text(
            json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(weather) + len(articles), saved


def main() -> None:
    parser = argparse.ArgumentParser(description="SKALA 공개 데이터 수집기")
    parser.add_argument("--source", choices=["api", "rss", "html", "all"], default="all")
    parser.add_argument("--days", type=int, default=7, help="open-meteo 과거 조회 일수(1~90)")
    parser.add_argument("--db", default="skala_data.db", help="SQLite 경로")
    parser.add_argument("--out", default="outputs", help="CSV/JSON 출력 폴더")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING"])
    args = parser.parse_args()
    if not 1 <= args.days <= 90:
        parser.error("--days는 1~90 사이여야 합니다")

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler("crawl_log.txt", encoding="utf-8")])
    started = datetime.now(timezone.utc).isoformat()
    LOG.info("수집 시작: source=%s, days=%d", args.source, args.days)

    weather: list[dict] = []
    articles: list[dict] = []
    if args.source in ("api", "all"):
        weather = fetch_weather(args.days)
    if args.source in ("rss", "all"):
        articles.extend(fetch_rss())
    if args.source in ("html", "all"):
        articles.extend(fetch_html_headline())

    with sqlite3.connect(args.db) as conn:
        init_db(conn)
        fetched, saved = save_all(conn, weather, articles, Path(args.out))
        conn.execute(
            "INSERT INTO crawl_runs (started_at, source, fetched, saved) VALUES (?, ?, ?, ?)",
            (started, args.source, fetched, saved))
        conn.commit()
    LOG.info("수집 완료: 가져온 건=%d, DB 반영(신규/갱신)=%d", fetched, saved)


if __name__ == "__main__":
    main()
```

**4단계 — 실행과 DB 확인**
```powershell
python collector.py --source api --days 7 --out outputs
python collector.py --source all --days 7 --out outputs --log-level INFO
python -c "import sqlite3; c=sqlite3.connect('skala_data.db'); print(c.execute('SELECT city, count(*), round(avg(temperature),1) FROM weather GROUP BY city').fetchall()); print(c.execute('SELECT count(*) FROM articles').fetchone())"
```

**5단계 — 스케줄링 설정(선택 실습)**
Windows 작업 스케줄러에서 `프로그램 시작: C:\...\skala-python-w6\.venv\Scripts\python.exe`, `인수: C:\...\collector.py --source all --days 1`로 매일 오전 9시 실행을 등록합니다. Linux라면 크론탭 `0 9 * * * /path/.venv/bin/python /path/collector.py --source all --days 1`을 사용합니다.

**6단계 — 검증 방법(기대 출력)**
- `crawl_log.txt`에 `수집 시작` → 도시별 `날씨 N건 수집` → `수집 완료: 가져온 건=..., DB 반영...` 기록.
- `outputs/weather.csv`에 `city,observed_at,temperature,precipitation,source` 헤더와 3개 도시 × (7+1)일 × 24시간 ≈ 576행.
- **동일 명령을 두 번 실행했을 때 `DB 반영`이 0(또는 갱신만)이어야 함** → `PRIMARY KEY`/`UNIQUE` 중복 방지 검증.

**막힐 때 체크리스트**
- `429 Too Many Requests` → `time.sleep` 간격 늘리기, 재시도 백오프 확인.
- `robots.txt 확인 실패`로 RSS가 0건 → `check_robots`의 User-Agent와 네트워크 상태 확인(수집을 강행하지 않습니다).
- SQLite `UNIQUE constraint failed` → `INSERT OR IGNORE` / `ON CONFLICT` 절이 적용됐는지 확인.
- `BeautifulSoup` 경고 `Guessed at Parser` → `html.parser`를 명시했는지 확인.

### 실습 4. 기술통계·분포 시뮬레이션·이상치 탐지 비교 (D30, 4h)

**목표:** `statistics`·`scipy.stats`·`numpy`로 기술통계와 확률을 계산하고, 히스토그램·박스플롯으로 분포를 눈으로 확인한 뒤 IQR과 Z-score 이상치 탐지 결과를 비교합니다.
**준비물:** `stats_lab.ipynb`, 실습 1 가상환경.

**1단계 — 셀 1: 환경·폰트·재현성 설정**
```python
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import statistics as st

rng = np.random.default_rng(2025)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
```

**2단계 — 셀 2: 손계산과 라이브러리 교차 검증**
3.9절 `descriptive_stats.py`를 실행해 평균 5.0, 중앙값 4.5, 모분산 4.0, 표본분산 ≈4.571이 나오는지 확인합니다.

**3단계 — 셀 3: 세 분포 시뮬레이션과 확률 계산**
```python
uniform = rng.uniform(0, 10, 10_000)
binomial = rng.binomial(n=20, p=0.3, size=10_000)
normal = rng.normal(loc=200, scale=30, size=10_000)

print("균등 U(0,10) 이론 mean=5, var=8.33 | 실측:",
      round(uniform.mean(), 2), round(uniform.var(), 2))
print("이항 B(20,0.3) 이론 mean=6, var=4.2 | 실측:",
      round(binomial.mean(), 2), round(binomial.var(), 2))
print("정규 N(200,30) 이론 mean=200, std=30 | 실측:",
      round(normal.mean(), 2), round(normal.std(), 2))
print("와이도가 0.3일 확률(이항 정확값):", round(stats.binom.pmf(3, 20, 0.3), 4))
print("Z-score 290ms의 상위 꼬리 확률:", round(stats.norm.sf(290, 200, 30), 5))
```

**4단계 — 셀 4: 히스토그램과.boxplot 시각화**
```python
fig, axes = plt.subplots(1, 3, figsize=(15, 4))
for ax, data, title in zip(axes, [uniform, binomial, normal],
                           ["균등분포", "이항분포", "정규분포"]):
    ax.hist(data, bins=40, edgecolor="white", alpha=0.8)
    ax.set_title(title)
    ax.set_xlabel("값"); ax.set_ylabel("빈도")
plt.tight_layout(); plt.show()

plt.figure(figsize=(6, 4))
plt.boxplot([uniform, binomial, normal],
            tick_labels=["균등", "이항", "정규"])
plt.title("세 분포의 박스플롯 비교"); plt.ylabel("값")
plt.grid(axis="y", alpha=0.3); plt.show()
```

**5단계 — 셀 5: IQR vs Z-score 이상치 탐지 비교 표**
```python
latency = rng.normal(200, 30, 2_000)
latency = np.append(latency, [290, 310, 25, 950])       # 이상치 주입

z = np.abs(stats.zscore(latency))
q1, q3 = np.percentile(latency, [25, 75])
iqr = q3 - q1
lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr

z_mask = z > 3
iqr_mask = (latency < lo) | (latency > hi)

print(f"Q1={q1:.1f}, Q3={q3:.1f}, IQR={iqr:.1f}, 정상 범위=[{lo:.1f}, {hi:.1f}]")
print("Z-score 이상치:", np.round(latency[z_mask], 1).tolist())
print("IQR 이상치    :", np.round(latency[iqr_mask], 1).tolist())
print("둘 다 이상치(교집합):", np.round(latency[z_mask & iqr_mask], 1).tolist())
print("왜도:", round(float(stats.skew(latency)), 2),
      "| 초과첨도:", round(float(stats.kurtosis(latency)), 2))
```

**6단계 — 검증 방법(기대 출력)**
- 세 분포의 실측 평균·분산이 이론값 근처(표본 1만 건이므로 오차 < 3%)인지 확인합니다.
- `950`은 두 방법 모두에서 잡히고, `290`은 Z-score(약 3σ) 경계 부근에서 방법별 판정이 달라질 수 있음을 기록합니다.
- 노트북을 **Kernel → Restart & Run All**로 처음부터 끝까지 재실행해 오류가 없는지 검증합니다(제출 전 필수).

**막힐 때 체크리스트**
- `boxplot(tick_labels=...)` 경고 → Matplotlib 3.9+는 `tick_labels`, 이전 버전은 `labels`를 사용합니다.
- 한글 글자가 네모로 나옴 → `plt.rcParams["font.family"]`가 현재 OS에 설치된 폰트인지 확인합니다.
- `stats.kurtosis` 값이 0이 아니라 3으로 나옴 → SciPy는 **초과첨도**(정규분포 = 0)를 반환합니다. `fisher=False`로 일반 첨도를 얻을 수 있습니다.

---

## 5. 미니 프로젝트 / 종합 과제

### 과제명: 「공개 데이터 수집 파이프라인 + 데이터 품질 통계 리포트」

**목표:** API 키가 필요 없는 공개 데이터원을 조합해 **자동으로 갱신 가능한 수집 프로그램**을 만들고, 수집된 데이터의 품질(결측·중복·이상치·분포)을 통계로 진단하는 리포트를 제출합니다. 7주차 Pandas 전처리·EDA와 9주차 RAG 데이터 파이프라인의 입력 데이터를 직접 설계해 보는 과제입니다.

**필수 요구사항 (5개)**
1. **두 개 이상의 공개 데이터원:** `open-meteo` 날씨 API + 공개 RSS/공개 페이지(BeautifulSoup)를 모두 수집해야 합니다(API 키 요구 사이트 사용 금지).
2. **CLI·로깅:** `argparse`로 `--source`, `--days`, `--db`, `--out`, `--log-level`을 받고, `logging`으로 콘솔 + `crawl_log.txt`에 실행 이력을 남겨야 합니다.
3. **안정성:** `requests` `timeout`·`raise_for_status`·재시도, `robots.txt` 확인, `User-Agent` 명시, 요청 간 간격(≥0.3초)을 구현해야 합니다.
4. **정제·저장·멱등성:** 결측값 제거·타입 변환·중복 제거(`PRIMARY KEY`/`UNIQUE`, UPSERT) 후 SQLite + CSV/JSON으로 저장하며, **같은 명령을 두 번 실행해도 중복 행이 생기지 않아야** 합니다.
5. **통계 진단:** 수집한 수치 데이터(기온·강수 등)에 대해 평균·중앙값·표준편차·IQR·왜도/첨도를 계산하고, IQR과 Z-score 이상치 탐지 결과를 표로 비교해 `report.ipynb`에 시각화(히스토그램·박스플롯 2종 이상)와 해석 문장을 포함해야 합니다.

**도전 요구사항 (2개)**
1. **스케줄러 연동:** Windows 작업 스케줄러 또는 cron 등록 스크린샷/명령과 24시간 실행 로그를 첨부합니다.
2. **데이터 품질 알림:** 수집 건수가 직전 실행 대비 50% 미만이거나 오류율이 20%를 넘으면 `WARNING` 로그 + 요약 파일을 남기는 기능을 추가합니다.

**제출물**
- **GitHub 저장소 주소** (`collector.py`, `requirements.txt`, `.gitignore`, `README.md`, `sample_access.log`, `outputs/`, `report.ipynb`)
- **README 필수 항목:** 설치·실행 명령, 사용한 공개 데이터원 URL과 이용 약관/robots.txt 확인 결과, CLI 옵션 표, DB 스키마, 재실행 멱등성 검증 방법, 통계 요약
- **제출 기한:** D30 오후 리뷰 종료 전(금요일 17:00), 저장소 링크를 LMS에 제출

**평가표 (배점 합계 100점)**

| 평가 항목 | 세부 기준 | 배점 |
|---|---|---|
| Python 기초·코드 품질 | 자료구조·컴프리헨션·함수/클래스·타입 힌트·예외 처리 적절성 | 15 |
| 수집 구현 | 공개 API + RSS/HTML 2원 이상, 파라미터·파싱 정확성 | 20 |
| 윤리·안정성 | `robots.txt`, timeout, 재시도, User-Agent, 요청 간격 | 15 |
| 저장·멱등성·CLI | SQLite/CSV 저장, UPSERT 중복 방지, `argparse`, `logging` | 20 |
| 통계 리포트 | 기술통계 계산 정확성, IQR vs Z-score 비교 논리, 시각화·해석 | 25 |
| 도전 과제(가산) | 스케줄링 또는 품질 알림 구현 시 가산(총점 100점 내 반영) | +5 |
| **합계** | | **100** |

**참고용 핵심 뼈대 코드 (시작 구조만 제시합니다)**

```python
# collector.py 뼈대 — 직접 완성하세요
def fetch_source(name: str, days: int) -> list[dict]:
    # TODO: 1) robots.txt 확인 2) request_with_retry 3) 응답 파싱/정제
    raise NotImplementedError

def save_records(conn: sqlite3.Connection, table: str, rows: list[dict]) -> int:
    # TODO: ON CONFLICT DO UPDATE / INSERT OR IGNORE 로 멱등 저장
    raise NotImplementedError

def main() -> None:
    # TODO: argparse 옵션 정의 + logging.basicConfig + fetch -> save -> crawl_runs 기록
    pass
```

```python
# report.ipynb 첫 셀 뼈대
# TODO: SQLite에서 weather 테이블을 읽어 city별 기술통계를 계산하고
#       IQR / Z-score 이상치 건수를 비교 표로 출력하세요.
```

---

## 6. 복습 퀴즈 (10문항)

**Q1.** PowerShell에서 `python -m venv .venv`로 만든 가상환경을 활성화하는 명령은?
A. `source .venv/bin/activate` / B. `.\.venv\Scripts\Activate.ps1` / C. `activate .venv` / D. `pip venv on`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
Windows PowerShell에서는 `.\.venv\Scripts\Activate.ps1`을 실행합니다. A는 macOS/Linux용입니다. 실행 정책 오류가 나면 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`로 현재 사용자 범위만 완화합니다. 비활성화는 어느 OS나 `deactivate`입니다.
</details>

**Q2.** 다음 코드의 결과는?
```python
nums = [1, 2, 3, 4, 5]
print([x * 2 for x in nums if x % 2 == 1])
```
A. `[2, 4, 6, 8, 10]` / B. `[2, 6, 10]` / C. `[1, 3, 5]` / D. `[6, 10]`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`if x % 2 == 1`로 홀수 `[1, 3, 5]`만 남기고, 표현식 `x * 2`를 적용해 `[2, 6, 10]`이 됩니다. 컴프리헨션의 평가 순서는 **`for` → `if` → 표현식**입니다.
</details>

**Q3.** `@dataclass`에서 리스트 필드의 기본값으로 올바른 작성법은?
A. `tags: list[str] = []` / B. `tags: list[str] = field(default_factory=list)` / C. `tags: list[str] = None` / D. `tags: list[str] = ()`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`= []`는 클래스 정의 시 **단 하나의 리스트 객체**를 만들고 모든 인스턴스가 공유합니다. `field(default_factory=list)`는 인스턴스 생성마다 새 빈 리스트를 호출해 만듭니다. 일반 함수의 가변 기본 인자 함정과 같은 원리입니다.
</details>

**Q4.** `requests.get(url, params=...)`에서 `timeout=10`을 지정하지 않으면 생길 수 있는 가장 큰 위험은?
A. 한글이 깨짐 / B. 서버 무응답 시 프로그램이 무한 대기 / C. JSON 파싱 실패 / D. 쿼리 파라미터가 인코딩되지 않음

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`requests`의 `timeout` 기본값은 `None`(무제한 대기)입니다. 수집 스케줄러에서 한 번 멈추면 이후 작업이 영구히 막히므로 항상 5~15초의 타임아웃을 명시하고 예외·재시도를 처리합니다.
</details>

**Q5.** 정규식에서 `(?P<status>\d{3})`의 의미는?
A. 3자리 숫자를 `status`라는 이름으로 그룹 캡처 / B. 3번 반복 / C. `status` 문자열로 치환 / D. 3자리 이상 매칭

<details><summary>정답 및 해설 보기</summary>

**정답: A**
`(?P<이름>패턴)`은 이름 붙은 캡처 그룹입니다. `match.groupdict()["status"]`로 바로 값을 얻을 수 있어 로그 파서에서 유용합니다. `(?:...)`는 캡처하지 않는 그룹이라는 점과 구분합니다.
</details>

**Q6.** 데이터 `[2, 4, 4, 4, 5, 5, 7, 9]`의 평균과 중앙값은 각각?
A. 평균 4.5, 중앙값 5.0 / B. 평균 5.0, 중앙값 4.5 / C. 평균 5.0, 중앙값 5.0 / D. 평균 4.75, 중앙값 4.0

<details><summary>정답 및 해설 보기</summary>

**정답: B**
합계 40 ÷ 8 = **평균 5.0**. 정렬된 8개 값의 가운데는 4번째 `4`와 5번째 `5`이므로 **중앙값 = (4+5)/2 = 4.5**입니다. 최빈값은 3번 나온 `4`입니다.
</details>

**Q7.** `statistics.variance(data)`와 `numpy.var(data)`의 차이 как 바른 설명은?
A. 둘 다 항상 같다 / B. 전자는 표본분산(n-1), 후자는 기본 모분산(n) / C. 전자는 모분산, 후자는 표본분산 / D. 전자는 표준편차를 반환한다

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`statistics.variance`는 **표본분산**(분모 `n-1`), `numpy.var`의 기본은 **모분산**(분모 `n`)입니다. NumPy에서 표본분산이 필요하면 `np.var(data, ddof=1)`을 지정합니다. 값이 살짝 달라 당황하기 쉬운 지점입니다.
</details>

**Q8.** 평균 200, 표준편차 30인 정규분포에서 값 290의 Z-score와 "290 초과 확률" 계산으로 올바른 것은?
A. `z=3.0`, `stats.norm.pdf(290, 200, 30)` / B. `z=3.0`, `stats.norm.sf(290, 200, 30)` / C. `z=0.3`, `stats.norm.cdf(290, 200, 30)` / D. `z=90`, `stats.norm.sf(290, 200, 30)`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
$z = (290-200)/30 = 3.0$입니다. 연속분포에서 특정 값 초과 확률은 **생존함수 `sf` = `1 - cdf`** 로 구합니다. `pdf`는 밀도값이지 확률이 아니므로 A는 틀렸습니다. `sf(290,200,30) ≈ 0.00135`(약 0.135%)입니다.
</details>

**Q9.** 이상치가 섞여 오른쪽으로 긴 꼬리를 가진 데이터(예: 주문금액)에 더 강건한 탐지 방식은?
A. Z-score(|z|>3) / B. IQR(Tukey fence) / C. 평균 ± 1표준편차 / D. 최댓값 직접 제거

<details><summary>정답 및 해설 보기</summary>

**정답: B**
IQR은 중앙값·사분위수에 기반하므로 극단값에 덜 흔들립니다(비모수적). 반면 Z-score는 평균·표준편차를 쓰는데, 이상치 자체가 평균을 끌올리고 표준편차를 키워 이상치를 놓치는 **마스킹(masking)** 이 생길 수 있습니다. 실무에서는 두 결과의 교집합을 확정 이상치로 봅니다.
</details>

**Q10.** `with open("data.csv", "w", encoding="utf-8", newline="") as f:`에서 `newline=""`을 지정하는 이유는?
A. 파일 크기를 줄이기 위해 / B. Windows에서 CSV 행 사이에 빈 줄이 생기는 것을 막기 위해 / C. 한글 인코딩을 강제하기 위해 / D. 파일 닫힘을 자동화하기 위해

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`csv` 모듈은 자체적으로 `\r\n`을 줄바꿈 문자로 씁니다. `newline=""`을 주지 않으면 Python의 텍스트 모드가 `\n`을 또 `\r\n`으로 변환해 **빈 줄이 두 배**로 들어갑니다. 파일 닫힘 자동화는 `with`의 역할입니다.
</details>

---

## 7. 다음 주 예고 및 추천 자료

**다음 주(7주차) 연결 포인트**
이번 주에 만든 `collector.py`가 생산한 CSV/SQLite 데이터는 7주차에서 **Pandas DataFrame**으로 곧바로 불러와 결측치 처리·그룹 집계·멀티 테이블 merge·시각화 대상이 됩니다. 6주차에 익힌 기술통계와 IQR/Z-score 감각은 7주차 **가설검정(t-검정·카이제곱·상관분석)** 로 확장되고, "평균이 다른가?", "두 변수가 함께 움직이는가?"를 p-value로 판정하게 됩니다. 5주차 SQL의 `GROUP BY`·`JOIN`이 `pandas.groupby`·`merge`로 대응된다는 점도 함께 확인합니다.

**공식 문서 및 추천 자료**
1. Python 3.11 공식 튜토리얼 — https://docs.python.org/3.11/tutorial/
2. Requests 공식 문서(Quickstart) — https://requests.readthedocs.io/en/latest/user/quickstart/
3. BeautifulSoup 공식 문서 — https://www.crummy.com/software/BeautifulSoup/bs4/doc/
4. Open-Meteo 무료 기상 API 문서 — https://open-meteo.com/en/docs
5. SciPy 통계 모듈 레퍼런스 — https://docs.scipy.org/doc/scipy/reference/stats.html

**주차 이동**
- 이전 주: [5주차: Spring Boot 심화와 SQL](./05주차_Spring_Boot_심화와_SQL.md)
- 다음 주: [7주차: 기초통계 2와 데이터 분석](./07주차_기초통계_2와_데이터_분석.md)
