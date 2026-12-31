# 10주차: LangChain 완성과 RAG·Vector DB 1

> **소속 영역:** 생성형 AI (120시간 중 10주차 40시간)  
> **주차 시간:** 40시간 (오전 3h = 퀴즈 0.5h + 이론 2.5h / 오후 5h = 실습 4h + 리뷰·회고 1h)  
> **과목 배분:** LangChain 8시간 + RAG·Vector DB 32시간 = **합계 40시간**  
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)

---

## 1. 학습 개요

9주차에서 조립한 `prompt | model | parser`는 **모델이 알고 있는 지식**만으로 답합니다. 그런 지식은 금방 낡고, 회사 내부 규정·상품 명세·최신 공지는 애초에 모델에 없습니다. 이번 주는 그 한계를 **RAG(Retrieval-Augmented Generation, 검색 증강 생성)**로 해결하는 주입니다.

순서는 "LangChain 완성 → 문서를 읽고 쪼개고 벡터화 → Vector DB에 저장 → 검색 → 근거 문서와 함께 답변 생성"입니다. 특히 **검색된 문서의 출처(source, page)를 최종 답변과 함께 반환**하는 LCEL 체인을 직접 만듭니다. 이는 실무 RAG 서비스에서 신뢰성·감사(audit)를 확보하는 최소 조건입니다.

### 학습 목표

1. `FewShotChatMessagePromptTemplate`로 입출력 예시를 주입해 형식 일관성을 높이고, `with_config`·콜백·LangSmith로 LCEL 체인을 디버깅할 수 있다.
2. RAG가 할루시네이션·최신성 문제를 어떻게 완화하는지 파이프라인 7단계로 설명할 수 있다.
3. `PyPDFLoader`·`TextLoader`·`WebBaseLoader` 등으로 PDF·TXT·MD·웹 문서를 로딩하고 `Document(page_content, metadata)` 구조를 다룰 수 있다.
4. `RecursiveCharacterTextSplitter`의 `chunk_size`·`chunk_overlap`이 검색 품질에 미치는 영향을 실험으로 비교하고, 임베딩 모델 선택 기준을 설명할 수 있다.
5. Vector DB의 ANN·HNSW·IVF·거리 메트릭 원리를 이해하고, `langchain_chroma.Chroma`로 영구 저장·유사도 검색·메타데이터 필터링을 구현할 수 있다.
6. `as_retriever`의 `k`·`fetch_k`·`lambda_mult`(MMR)를 튜닝하고, **출처(source, page)가 포함된 LCEL RAG 체인**과 Streamlit 대화형 챗봇을 완성할 수 있다.

### 선수 지식

| 선수 지식 | 확인 포인트 | 대비 방법 |
|---|---|---|
| LCEL 기본 | `prompt \| model \| parser` | 9주차 `09주차_LLM_Transformer와_LangChain_입문.md` |
| `RunnableParallel`·`RunnablePassthrough` | 딕셔너리로 입출력 흐르게 하기 | 9주차 3.12절 |
| 임베딩·코사인 유사도 | 벡터 정규화, 유사도 행렬 | 9주차 D41 |
| 세션별 대화 메모리 | `RunnableWithMessageHistory` | 9주차 `session_chat.py` |
| 파일 입출력·UTF-8 | 한글 인코딩, 경로 처리 | 1~3주차 Python |

### 핵심 키워드

`FewShotChatMessagePromptTemplate` · `with_config` · `LangSmith` · `RAG` · `Hallucination` · `Document` · `PyPDFLoader` · `WebBaseLoader` · `RecursiveCharacterTextSplitter` · `chunk_size` · `chunk_overlap` · `OpenAIEmbeddings` · `BAAI/bge-m3` · `ANN` · `HNSW` · `IVF` · `Cosine` · `L2` · `Inner Product` · `Chroma` · `FAISS` · `pgvector` · `as_retriever` · `MMR` · `RunnablePassthrough.assign` · `Streamlit`

### 이번 주 최종 산출물

1. **대화형 챗봇**(여행 플래너 또는 스터디 멘토, Streamlit `st.chat_message`/`st.chat_input` UI + LCEL + 메모리 + 구조화 출력 + Few-shot).
2. **문서 10종 로딩·청킹 실험 리포트**(chunk_size 200/500/1000 × overlap 비교표).
3. **Chroma 영구 인덱스** + **출처 포함 LCEL RAG 체인**(`answer`, `sources` 동시 반환).

---

## 2. 주차 시간표 (40시간)

하루 8시간 = **오전 3h(퀴즈 0.5h + 이론 2.5h)** + **오후 5h(실습 4h + 리뷰·회고 1h)** 입니다.

| 일차 | 과목(시간) | 오전 3h (퀴즈 0.5h + 이론 2.5h) | 오후 5h (실습 4h + 리뷰·회고 1h) | 일일 산출물 |
|---|---|---|---|---|
| **D46** | LangChain 8h | Few-shot 프롬프트(`FewShotChatMessagePromptTemplate`), 프롬프트 평가, LCEL 디버깅(`with_config`/로깅 콜백)·fallbacks·retry, LangSmith 개념 | 대화형 챗봇 프로젝트(여행 플래너 또는 스터디 멘토, LCEL+메모리+구조화 출력+CLI 또는 Streamlit 웹 UI 완성) | `chatbot_app.py`, Few-shot 예시 세트, Streamlit 시연 캡처 |
| **D47** | RAG 8h | RAG 개념·할루시네이션·최신성 문제, RAG 파이프라인(로딩→청킹→임베딩→벡터 저장→검색→프롬프트 증강→생성), `PyPDFLoader`/`TextLoader`/`WebBaseLoader` | PDF·TXT·MD·웹 문서 10종 로딩 및 `Document(page_content, metadata)` 확인 | `load_documents.py`, `docs/` 10종, `documents_inspect.json` |
| **D48** | RAG 8h | Chunking 전략(`RecursiveCharacterTextSplitter`, `chunk_size`·`overlap`, 한국어 문장·표 처리), 임베딩 모델(OpenAI `text-embedding-3-small`/`3-large` vs 오픈소스 다국어 `BAAI/bge-m3` 비교) | `chunk_size` 200/500/1000 및 `overlap` 변화에 따른 검색 결과 비교 실험 코드 | `chunking_experiment.py`, `chunking_report.md` |
| **D49** | RAG 8h | Vector DB 원리(ANN, HNSW·IVF 개념, 코사인·L2·내적 메트릭, 메타데이터 필터링, Chroma vs FAISS vs pgvector·Pinecone 비교표) | `langchain_chroma.Chroma`로 `persist_directory` 영구 저장·`add_documents`·`similarity_search_with_score`·메타데이터 `filter` 검색, FAISS 비교 체험 | `chroma_lab.py`, `chroma_db/` 인덱스, `faiss_compare.py` |
| **D50** | RAG 8h | `as_retriever`·`search_kwargs`(`k`, `fetch_k`, `lambda_mult` MMR), RAG 프롬프트 설계(컨텍스트 내 답변만, 출처 표기, 모를 때 '모른다'고 답하도록 강제) | LCEL RAG 체인 구축 — retriever 결과를 포맷하는 함수와 `RunnablePassthrough.assign`을 써서 **검색된 문서 출처(source, page)를 최종 답변과 함께 반환** | `rag_chain_with_sources.py`, 질의응답 10건 평가 로그 |
| **합계** | **LangChain 8h + RAG·Vector DB 32h = 40h** | **15h** | **25h** | RAG 1차 시스템 완성 |

---

## 3. 이론 정리 (강의 노트)

### 3.1 Few-shot 프롬프트: 예시로 형식을 고정한다

Zero-shot(예시 없음)으로는 원하는 출력 형식·톤·분류 기준이 매번 흔들립니다. **Few-shot**은 프롬프트에 `2~5개`의 `(입력, 기대 출력)` 쌍을 넣어 모델이 **패턴을 모방**하게 합니다. LangChain에서는 `FewShotChatMessagePromptTemplate`을 사용합니다.

```text
[System] 너는 여행 일정 planner다. 아래 형식만 출력한다.
[Example 1 Human] 2일 부산 여행
[Example 1 AI]    DAY1: 해운대 / 광안리  |  DAY2: 감천문화마을
[Example 2 Human] 1일 경주 여행
[Example 2 AI]    DAY1: 불국사 / 첨성대
[Actual Human]    3일 제주 여행     ──▶  모델이 같은 형식으로 생성
```

```python
from langchain_core.prompts import (
    ChatPromptTemplate,
    FewShotChatMessagePromptTemplate,
)

example_prompt = ChatPromptTemplate.from_messages([
    ("human", "{query}"),
    ("ai", "{answer}"),
])
examples = [
    {"query": "1일 경주 여행", "answer": "DAY1: 불국사 / 첨성대"},
    {"query": "2일 부산 여행", "answer": "DAY1: 해운대 / 광안리 | DAY2: 감천문화마을"},
]
few_shot = FewShotChatMessagePromptTemplate(
    example_prompt=example_prompt,
    examples=examples,
)
final_prompt = ChatPromptTemplate.from_messages([
    ("system", "너는 간결한 여행 일정 planner다. 'DAYn: ...' 형식만 출력한다."),
    few_shot,
    ("human", "{query}"),
])
print(final_prompt.format_messages(query="1일 전주 여행")[-1].content)
```

| 전략 | 예시 수 | 장점 | 주의 |
|---|---|---|---|
| Zero-shot | 0 | 토큰 절약, 구현 단순 | 형식 이탈· 라벨 흔들림 |
| **Few-shot** | **2~5** | 형식·톤 안정, 분류 정확도 향상 | 토큰 비용 증가, 예시 편향 전이 |
| Dynamic few-shot | 검색으로 예시 선택 | 입력과 유사한 예시만 주입 | 예시 저장소·검색 파이프라인 필요 |

**흔한 실수와 해결법**
- **실수:** 예시를 20개 이상 넣어 컨텍스트를 잡아먹고 비용이 폭증. → **해결:** 2~5개로 시작하고, 다양한ケース(긍정/부정/경계)가 골고루 포함되게 고르십시오.
- **실수:** 예시의 형식과 system 지시가 충돌. → **해결:** 예시 자체가 **정답 규격**이므로 system 지시와 단어·구두점까지 일치시키십시오.

---

### 3.2 LCEL 디버깅: `with_config`, 콜백, LangSmith

체인이 길어지면 "어느 단계에서 잘못됐는지"가 중요합니다. LCEL은 모든 Runnable이 **config와 콜백을 전파**하므로 관측성이 기본 제공됩니다.

| 도구 | 사용법 | 얻는 정보 |
|---|---|---|
| `chain.with_config({"run_name": "..."})` |Runnable renamed| 로그·트레이스에 단계 이름 표시 |
| `BaseCallbackHandler` | `on_chain_start/end/error`, `on_llm_end` | 각 단계 입력·출력·지연 시간 |
| `LANGCHAIN_TRACING_V2=true` | LangSmith 연동 | 웹 UI에서 트리 형태 전체 추적, 토큰·비용 |
| `RunnableLambda` 로깅 | 중간에 `print` 래퍼 삽입 | 빠른 로컬 디버깅 |

```python
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.runnables import RunnableConfig

class StepLogger(BaseCallbackHandler):
    """체인·LLM 실행 시작/종료를 콘솔에 기록하는 커스텀 콜백"""

    def on_chain_start(self, serialized, inputs, *, run_id, **kwargs):
        name = serialized.get("name", "chain") if serialized else "chain"
        print(f"▶ START  {name}")

    def on_chain_end(self, outputs, *, run_id, **kwargs):
        preview = str(outputs)[:120].replace("\n", " ")
        print(f"◀ END    {preview}")

    def on_chain_error(self, error, *, run_id, **kwargs):
        print(f"✖ ERROR  {type(error).__name__}: {error}")

    def on_llm_end(self, response, *, run_id, **kwargs):
        usage = getattr(response, "llm_output", None) or {}
        print(f"  [LLM] token_usage={usage.get('token_usage')}")

# 사용: config로 콜백·run_name 주입 (체인 정의는 그대로)
config: RunnableConfig = {
    "run_name": "travel-fewshot-chain",
    "callbacks": [StepLogger()],
}
# final_chain.invoke({"query": "1일 전주 여행"}, config=config)
```

**LangSmith 연동(.env)**

```text
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__...발급키...
LANGCHAIN_PROJECT=skala-week10
```

> **프롬프트 평가**는 "같은 입력 세트(예: 10~20개)에 대해 형식 준수율·정답 일치율·토큰 수·지연 시간을 표로 기록"하는 것부터 시작합니다. 자동화된 지표가 없어도 **고정 테스트셋 + 변경 전후 비교**만으로 회귀(regression)를 상당 부분 잡을 수 있습니다.

**흔한 실수와 해결법**
- **실수:** `with_config`의 결과를 변수에 저장하지 않고 `chain.with_config(...)`만 호출. → **해결:** `logged_chain = chain.with_config({...})`처럼 **반환값을 받아** 사용하거나 `invoke(..., config=...)`에 직접 전달하십시오.
- **실수:** LangSmith 키를 `.env`에 넣고 커밋. → **해결:** 9주차와 동일하게 `.env`는 gitignore, `.env.example`만 공유.

---

### 3.3 안정성 패턴: fallbacks·retry와 Streamlit 챗봇 UI

외부 API는 언제든 `RateLimitError`, 일시적 `500`, 타임아웃을 냅니다. LCEL은 `.with_retry()`와 `.with_fallbacks()`를 체인 단위로 붙일 수 있습니다.

```python
from langchain_openai import ChatOpenAI

primary = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, timeout=20, max_retries=0)
backup = ChatOpenAI(model="gpt-4o-mini", temperature=0.0, timeout=30)

safe_model = primary.with_retry(
    retry_if_exception_type=(TimeoutError, ConnectionError),
    wait_exponential_jitter=True,
    stop_after_attempt=3,
).with_fallbacks([backup])

# 체인 전체에 적용 가능: chain = (prompt | safe_model | parser).with_fallbacks([simple_chain])
```

Streamlit은 `st.chat_message`와 `st.chat_input`만으로 메신저형 UI를 아주 간결하게 만듭니다. **세션 상태(`st.session_state`)**에 `history`와 `chain`을 보관해 페이지 리렌더링에도 대화를 유지합니다.

```python
# pip install streamlit
import streamlit as st
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

st.set_page_config(page_title="스터디 멘토", page_icon="🤖")
st.title("AI 스터디 멘토 챗봇")

if "store" not in st.session_state:
    st.session_state.store: dict[str, InMemoryChatMessageHistory] = {}
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if user_input := st.chat_input("궁금한 점을 물어보세요..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    # TODO: chat_with_history.invoke({"input": user_input}, config={"configurable": {"session_id": "web-1"}})
    # with st.chat_message("assistant"): st.markdown(answer)
```

**흔한 실수와 해결법**
- **실수:** `st.session_state`에 `ChatOpenAI` 객체를 매 리렌더링마다 새로 생성. → **해결:** 리소스는 `if "model" not in st.session_state:` 블록에서 **한 번만** 생성하십시오.
- **실수:** `with_fallbacks`에 같은 장애 모델만 넣음. → **해결:** 다른 리전/다른 모델/로컬 Ollama처럼 **실패 원인이 독립적인** 대안을 두십시오.

---

### 3.4 RAG 개념: 왜 검색이 필요한가

LLM은 학습 시점의 데이터로 가중치를 굳혀 둡니다. 따라서 세 가지 구조적 한계가 있습니다.

| 한계 | 설명 | RAG의 대응 |
|---|---|---|
| **할루시네이션** | 모르는 것을 그럴듯하게 지어냄 | 검색된 근거 문서만 참조하도록 프롬프트 제약 + 출처 표기 |
| **최신성(cutoff)** | 학습 이후 변경·신규 정보 미반영 | 문서만 갱신하면 즉시 반영(재학습 불필요) |
| **사내·비공개 데이터** | 기업 규정·상품 DB는 모델에 없음 | 권한 범위 내 문서를 벡터 DB에 적재해 검색 |

**RAG 파이프라인 7단계**

```text
 ① 로딩    PDF / TXT / MD / HTML / 웹  ──▶ Document(page_content, metadata)
 ② 청킹    긴 문서 → 의미 단위 조각     ──▶ chunk_size, chunk_overlap
 ③ 임베딩  각 청크 → 벡터              ──▶ OpenAIEmbeddings / BAAI/bge-m3
 ④ 저장    벡터 + 메타데이터 영구 저장 ──▶ Chroma / FAISS / pgvector
 ⑤ 검색    사용자 질문 → 임베딩 → Top-k ──▶ similarity / MMR + filter
 ⑥ 증강    질문 + 검색 문서 → 프롬프트  ──▶ "아래 컨텍스트만 근거로 답하라"
 ⑦ 생성    LLM → 답변 + 출처(source, page)
```

RAG는 **파인튜닝과 목적이 다릅니다.** 파인튜닝은 *행동 방식·말투·도메인 어휘*를 모델 파라미터에 새기고, RAG는 *사실 정보*를 외부 저장소에서 꺼내 붙입니다. 사실이 자주 바뀌는 업무에는 RAG가 압도적으로 경제적입니다.

**흔한 실수와 해결법**
- **실수:** "RAG를 붙이면 할루시네이션이 0이 된다"고 기대. → **해결:** 검색이 놓치거나 컨텍스트가 모순되면 여전히 틀립니다. **"모르면 모른다" 프롬프트 + 출처 검증 + 평가셋**이 함께 가야 합니다.
- **실수:** 임베딩 모델로 검색한 뒤 **다른 모델**로 쿼리를 임베딩. → **해결:** 저장 시와 조회 시의 `EmbeddingModel`은 **반드시 동일**해야 합니다(차원·벡터 공간이 달라짐).

---

### 3.5 문서 로더와 `Document` 구조

LangChain의 모든 로더는 `Document` 객체 리스트를 반환합니다. `metadata`에는최소한 `source`(파일 경로/URL), PDF라면 `page`(0-based)가 들어가며, 이 값이 **나중에 출처 표기의 재료**가 됩니다.

| 로더 | import | 입력 | 주요 metadata |
|---|---|---|---|
| `PyPDFLoader` | `langchain_community.document_loaders` | `.pdf` (pypdf 필요) | `source`, `page`, `total_pages` |
| `TextLoader` | 동일 | `.txt`, `.md`, `.csv`(utf-8) | `source` |
| `WebBaseLoader` | 동일 (bs4 필요) | `https://...` | `source` |
| `DirectoryLoader` | 동일 | 폴더 + glob | 로더별 metadata |

```python
# pip install pypdf beautifulsoup4
from langchain_community.document_loaders import PyPDFLoader, TextLoader, WebBaseLoader

pdf_docs = PyPDFLoader("docs/인사규정.pdf").load()
txt_docs = TextLoader("docs/경비지침.md", encoding="utf-8").load()
web_docs = WebBaseLoader("https://www.python.org/about/").load()

for d in pdf_docs[:2]:
    print("source:", d.metadata.get("source"), "page:", d.metadata.get("page"))
    print("내용 앞부분:", d.page_content[:120].replace("\n", " "))
# Document(page_content='...', metadata={'source': 'docs/인사규정.pdf', 'page': 0})
```

**한국어 PDF 함정:** 한글 PDF는 폰트 임베딩 방식에 따라 `PyPDFLoader`가 공백·깨진 글자를 반환할 수 있습니다. 이때 `pdfplumber` 기반 `PDFPlumberLoader` 또는 OCR(`unstructured`)을 검토하십시오. 실습에서는 `reportlab`으로 **한글 폰트를 명시해 생성한 PDF**를 사용해 이 문제를 우회합니다.

**흔한 실수와 해결법**
- **실수:** `TextLoader(...).load()`에서 `UnicodeDecodeError`. → **해결:** `encoding="utf-8"`(또는 파일 실제 인코딩 `cp949`)을 명시하십시오.
- **실수:** `WebBaseLoader`에서 `ImportError: bs4`. → **해결:** `pip install beautifulsoup4` 후 재시도.

---

### 3.6 청킹 전략: 얼마나 잘라야 하는가

청크가 **너무 크면** 검색 결과에 불필요한 내용이 섞여 LLM이 집중력을 잃고 비용이 늘며, **너무 작으면** 문맥(앞뒤 문장·표의 제목)이 잘려 답변이 단편화됩니다.

`RecursiveCharacterTextSplitter`는 구분자 리스트를 **위에서부터 재귀적으로** 시도합니다. 기본값은 `["\n\n", "\n", " ", ""]`이므로 문단 → 줄 → 단어 → 문자 순으로 최대한 의미 경계를 유지하며 자릅니다.

| 파라미터 | 의미 | 한국어 권장 출발값 |
|---|---|---|
| `chunk_size` | 청크 최대 문자 수 | `500 ~ 1000` |
| `chunk_overlap` | 이웃 청크 겹침 문자 수 | `chunk_size`의 `10~20%` (`50~200`) |
| `separators` | 우선 분리 구분자 | `["\n\n", "\n", ". ", "。", " ", ""]` |
| `length_function` | 길이 측정 함수 | `len`(문자) 또는 `tiktoken` 토큰 수 |

**한국어 special case**
- 한국어는 띄어쓰기 단위가 영어보다 길어 `" "`으로 자르면 어절이 뭉개질 수 있습니다. **문장 종결 `. ` / `?` / `!`**를 `separators`에 넣어 주십시오.
- **표(Table)**는 행 단위로 쪼개지면 열 제목이 사라집니다. 표 앞뒤에 `chunk_overlap`을 충분히 두거나, 표를 별도 `Document`로 추출해 **표 전체를 한 청크**로 유지하는 전처리를 권장합니다.
- `add_start_index=True`를 주면 원문 내 시작 오프셋이 `metadata["start_index"]`에 기록되어 하이라이트·디버깅에 유용합니다.

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100,
    separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""],
    add_start_index=True,
)
chunks = splitter.split_documents(txt_docs)
print("청크 수:", len(chunks), "최대 길이:", max(len(c.page_content) for c in chunks))
print("메타데이터 예시:", chunks[0].metadata)
# {'source': 'docs/경비지침.md', 'start_index': 0}
```

**흔한 실수와 해결법**
- **실수:** `chunk_overlap >= chunk_size` 설정 → 무한 루프 또는 경고. → **해결:** 항상 `overlap < size`, 실무적으로 `10~20%`.
- **실수:** 청크마다 `source` 메타데이터가 사라짐 → **해결:** `split_documents()`는 원본 `metadata`를 **복사해 유지**합니다. 직접 `split_text()`를 쓸 때만 `metadata=`를 수동으로 다시 붙여야 합니다.

---

### 3.7 임베딩 모델 선택: OpenAI vs 오픈소스 다국어

| 모델 | 제공 | 차원 | 강점 | 고려사항 |
|---|---|---|---|---|
| `text-embedding-3-small` | OpenAI | 1536 (`dimensions` 축소 가능) | 저렴·빠름·영문/다국어 균형 | API 비용, 외부 전송 |
| `text-embedding-3-large` | OpenAI | 3072 (축소 가능) | 최고 정확도, 다국어 성능 우수 | 단가·저장 공간 큼 |
| `BAAI/bge-m3` | 오픈소스 | 1024 | **한국어·다국어 특화**, 로컬 무료, 희소/밀집 하이브리드 | 직접 서빙·GPU 필요 |
| `intfloat/multilingual-e5-large` | 오픈소스 | 1024 | 다국어 검색 강점 | 쿼리 접두사 `query: ` 규칙 준수 |

```python
# pip install langchain-openai
from langchain_openai import OpenAIEmbeddings
import os

emb_small = OpenAIEmbeddings(model="text-embedding-3-small", api_key=os.getenv("OPENAI_API_KEY"))
emb_large = OpenAIEmbeddings(model="text-embedding-3-large", dimensions=1024, api_key=os.getenv("OPENAI_API_KEY"))
v = emb_small.embed_query("환불 규정은 무엇인가요?")
print("차원:", len(v))  # 1536
```

> **bge-m3 사용 시:** `HuggingFaceEmbeddings(model_name="BAAI/bge-m3", model_kwargs={"device": "cpu"}, encode_kwargs={"normalize_embeddings": True})` (`langchain_huggingface` 패키지, `query_passage_similarity` 또는 질문에 `"대표 질문: "` / 문서에 `"대표 구절: "` 접두사를 권장하는 모델 카드 안내를 확인하십시오).

**흔한 실수와 해결법**
- **실수:** 영어 전용 `text-embedding-ada-002`나 `all-MiniLM-L6-v2`로 한국어 사내 문서 검색. → **해결:** 한국어 성능이 검증된 `text-embedding-3-large` 또는 `bge-m3`로 교체하고 20개 QA로 비교하십시오.
- **실수:** `dimensions=1024`로 저장한 뒤 기본 차원(3072)으로 조회. → **해결:** 저장·조회 코드의 `dimensions` 값을 **상수로 공유**하십시오.

---

### 3.8 Vector DB 원리: 근사 최근접(ANN)과 인덱스

정확한 Top-k 검색은 모든 벡터와 거리를 계산하므로 `O(N·d)`입니다. 문서가 100만 건이면 실시간 불가능합니다. **ANN(Approximate Nearest Neighbor)**은 약간의 정확도를 양보하고 **로그 수준**으로 빠르게 후보를 찾습니다.

| 인덱스 | 원리 | 특징 |
|---|---|---|
| **HNSW** (Hierarchical Navigable Small World) | 다층 그래프에서 이웃을 타고 내려가며 탐색 | 고정밀·고속, 메모리 사용량 큼. Chroma·pgvector·Qdrant·Pinecone 주력 |
| **IVF** (Inverted File Index) | 벡터를 K-Means로 `nlist`개 클러스터(보존)로 나누고 가까운 클러스터만 탐색 | 대용량 메모리 절약, `nprobe`로 정확도/속도 조절. FAISS |
| **Flat** | 전수 비교 | 100% 정확, 소규모(수천 건 이하)에서 오히려 빠름 |

**거리/유사도 메트릭**

| 메트릭 | 수식 | 값이 작을/클 때 | 비고 |
|---|---|---|---|
| **Cosine** | `1 - (a·b)/(\|a\|\|b\|)` | 거리 **작을수록** 유사 | 문장 길이 영향 없음, 텍스트 기본값 |
| **L2 (Euclidean)** | `√Σ(a_i - b_i)²` | 거리 **작을수록** 유사 | 벡터 크기(강도)가 의미일 때 |
| **Inner Product (Dot)** | `a·b` | 값 **클수록** 유사 | 정규화 시 Cosine과 동일, 속도가 가장 빠름 |

> **주의:** `Chroma.similarity_search_with_score()`는 **거리(작을수록 좋음)**를 반환합니다. 반면 `FAISS.similarity_search_with_relevance_scores()`는 **유사도(클수록 좋음)**를 반환합니다. 두 값을 같은 기준으로 비교하면 해석이 뒤집히므로 반드시 라벨을 확인하십시오.

**메타데이터 필터링**은 벡터 검색과 **동시에** 조건(`WHERE source_type='pdf' AND page >= 2`)을 적용해, 부서별 권한·문서 종류·날짜 범위를 제한합니다. RAG 보안의 핵심 장치입니다.

| DB | 형태 | 장점 | 한계 |
|---|---|---|---|
| **Chroma** | 임베디드/로컬·서버 | 설치 간단, 로컬 영구 저장, 실습·프로토타입 최적 | 대규모 분산·운영 기능 제한 |
| **FAISS** | 인메모리 라이브러리 | 초고속, 인덱스 실험(HNSW/IVF) 최적 | **메타데이터 필터·분산 저장 직접 구현** 필요 |
| **pgvector** | PostgreSQL 확장 | 기존 RDB와 트랜잭션·JOIN·권한 통합 | 벡터 전용 튜닝 필요 |
| **Pinecone / Qdrant / Weaviate** | 관리형/서버 | 확장성·HA·필터·하이브리드 검색 | 비용·운영 의존성 |

**흔한 실수와 해결법**
- **실수:** Chroma 거리 `0.28`을 "28% 유사도"로 오해. → **해결:** Chroma의 score는 **거리**입니다. 유사도로 바꾸려면 `1 - distance`(코사인 기준)로 표기하십시오.
- **실수:** 권한이 다른 문서를 한 컬렉션에 넣고 필터 없이 검색. → **해결:** `filter={"department": user_dept}`를 **모든 조회 경로에 강제**하십시오.

---

### 3.9 Chroma 영구 저장·검색과 FAISS 비교

`langchain_chroma`는 별도 패키지입니다(`pip install langchain-chroma chromadb`).

```python
import os
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=os.getenv("OPENAI_API_KEY"))
PERSIST_DIR = "./chroma_db"

# 최초 적재: persist_directory를 주면 디스크에 자동 영구 저장
db = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,        # langchain-chroma 0.2+ ; 0.1.x는 embedding_function=
    persist_directory=PERSIST_DIR,
    collection_name="skala-docs",
)
print("적재 문서 수:", db._collection.count())

# 재접속: 같은 임베딩 함수·같은 collection_name으로 열기
db = Chroma(
    persist_directory=PERSIST_DIR,
    embedding_function=embeddings,
    collection_name="skala-docs",
)

hits = db.similarity_search_with_score(
    "환불 신청은 몇 영업일 안에 처리되나요?",
    k=3,
    filter={"source_type": "pdf"},   # 메타데이터 필터
)
for doc, dist in hits:
    print(f"[거리={dist:.3f}] {doc.metadata.get('source')} p.{doc.metadata.get('page', '-')}")
    print("  ", doc.page_content[:150].replace("\n", " "))
```

FAISS 비교 체험 (`pip install faiss-cpu`):

```python
from langchain_community.vectorstores import FAISS

faiss_db = FAISS.from_documents(chunks, embeddings)
faiss_db.save_local("./faiss_index")
faiss_db = FAISS.load_local("./faiss_index", embeddings, allow_dangerous_deserialization=True)
docs, scores = faiss_db.similarity_search_with_relevance_scores("환불 기간", k=3)
# FAISS는 relevance score(클수록 유사), Chroma는 distance(작을수록 유사) → 반대!
```

> `allow_dangerous_deserialization=True`는 **신뢰할 수 있는 로컬 인덱스 파일만** 열 때 사용하십시오. 출처 불명의 인덱스를 열면 pickle 역직렬화 위험이 있습니다.

**흔한 실수와 해결법**
- **실수:** `Chroma(...)` 재접속 시 `collection_name`을 바꿔 빈 결과가 나옴. → **해결:** 저장·조회의 `collection_name`과 `embedding` 모델을 상수로 통일하십시오.
- **실수:** `add_documents` 후 프로세스 종료 시 저장 안 됨 → **해결:** `persist_directory` 지정 여부와 Chroma 버전의 자동 persist 동작을 확인하십시오(명시적 `db.persist()`는 구버전 API; 최신 `langchain-chroma`는 지정 디렉터리에 자동 기록).

---

### 3.10 Retriever 튜닝: `as_retriever`, `k`, `fetch_k`, MMR

Vector Store는 `.as_retriever()`로 LangChain **Retriever** 인터페이스로 변환됩니다. 검색 전략은 `search_type`과 `search_kwargs`로 조절합니다.

| `search_type` | 동작 | 주요 `search_kwargs` |
|---|---|---|
| `"similarity"` | 코사인/거리 기준 상위 `k`개 | `k=4`, `filter={...}` |
| `"mmr"` (Maximal Marginal Relevance) | **관련성 + 다양성** 균형, 중복 문서 배제 | `k=4`, `fetch_k=20`, `lambda_mult=0.5` |
| `"similarity_score_threshold"` | 임계값 이상만 반환 | `k=5`, `score_threshold=0.3` |

$$
\text{MMR} = \arg\max_{D_i \in R \setminus S}\Big[\lambda \cdot \text{Sim}(Q, D_i) - (1-\lambda)\cdot \max_{D_j \in S}\text{Sim}(D_i, D_j)\Big]
$$

- `lambda_mult = 1.0` → 순수 관련성(중복 허용), `0.0` → 최대 다양성.
- `fetch_k` → MMR 후보 풀 크기. `k=4`, `fetch_k=20`이면 20개 중 diverse하게 4개 선택.

```python
retriever = db.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 4, "fetch_k": 20, "lambda_mult": 0.5},
)
for d in retriever.invoke("연차와 병가 규정이 궁금합니다"):
    print(d.metadata.get("source"), "p.", d.metadata.get("page", "-"))
```

**흔한 실수와 해결법**
- **실수:** `fetch_k < k`로 설정해 결과가 `k`개보다 적게 나옴. → **해결:** 항상 `fetch_k >= k`, 실무적으로 `fetch_k = 3~5 × k`.
- **실수:** MMR에서 `score_threshold`를 같이 넣어 오류. → **해결:** `search_type="mmr"`과 `score_threshold`는 함께 쓰지 않습니다.

---

### 3.11 RAG 프롬프트 설계: 근거·출처·거부 규칙

검색이 잘되어도 **프롬프트가 느슨하면** 모델은 자기 사전지식으로 답을 보태 버립니다. 아래 3규칙을 system 메시지에 **명시적으로** 박아 넣으십시오.

1. **근거 제한**: "오직 `<context>`에 있는 내용만 답변한다. 외부 지식·추측을 금지한다."
2. **출처 표기**: "각 문장 끝에 `[출처: 파일명 p.N]`을 표기한다."
3. **명시적 거부**: "컨텍스트에 답이 없으면 `제공된 문서에서 확인할 수 없습니다`라고만 답한다."

```text
[System]
너는 사내 문서 기반 Q&A 어시스턴트다. 아래 규칙을 엄격히 지킨다.
1. <context>의 내용만 근거로 답한다. 문서에 없는 지식은 절대 보태지 않는다.
2. 답변의 각 근거 뒤에 [출처: {source} p.{page}] 형식으로 출처를 표시한다.
3. <context>에 답이 없으면 "제공된 문서에서 확인할 수 없습니다."라고만 답한다.
4. 추측·요약 확대 해석을 금지하고 문서의 수치와 기한을 그대로 인용한다.

[Human]
<context>
{context}
</context>

질문: {question}
```

| 프롬프트 실패 패턴 | 증상 | 교정 |
|---|---|---|
| 근거 제약 누락 | 문서에 없는 규정을 지어냄 | "오직 context만" + 거부 문구 추가 |
| 출처 형식 모호 | `[1]`, `문서 참조` 등 제각각 | 예시를 Few-shot으로 1개 제공 |
| 컨텍스트 과다 | `k=20`으로 토큰 폭증·집중력 저하 | `k=3~5` + MMR + 재랭킹(11주차) |
| 질문 모호 | "그거 어떻게 되나요?" | 대화 메모리로 질문 재작성(11주차) |

---

### 3.12 출처 반환 LCEL RAG 체인: `RunnablePassthrough.assign`

이 주차의 **핵심 코드 패턴**입니다. 검색을 **딱 한 번** 수행해 `docs`를 확보한 뒤, `answer`와 `sources`를 병렬로 만들어 반환합니다.

```text
{"question": "환불 기간?"}
        │
        ▼ RunnablePassthrough.assign(docs=retriever)
{"question": "...", "docs": [Document(...), Document(...)]}
        │
        ├──────────────▶ RunnablePassthrough.assign(context=format_docs)
        │                      │
        │                      ▼ prompt | model | StrOutputParser
        │                   "영업일 3일 [출처: ... p.2]"
        │
        └──────────────▶ RunnableLambda(extract_sources)
                               [{"source": "...", "page": 2}, ...]
        │
        ▼ RunnableParallel
{"answer": "...", "sources": [...]}
```

```python
def format_docs(docs) -> str:
    """Document 리스트를 출처 라벨과 함께 프롬프트용 문자열로 변환"""
    parts = []
    for i, d in enumerate(docs, 1):
        src = d.metadata.get("source", "unknown")
        page = d.metadata.get("page")
        label = f"{src} p.{int(page) + 1}" if page is not None else str(src)
        parts.append(f"[문서 {i} | 출처: {label}]\n{d.page_content}")
    return "\n\n".join(parts)

def extract_sources(x: dict) -> list[dict]:
    """검색 결과에서 출처 메타데이터만 중복 제거해 반환"""
    seen, out = set(), []
    for d in x["docs"]:
        key = (d.metadata.get("source"), d.metadata.get("page"))
        if key not in seen:
            seen.add(key)
            out.append({"source": str(key[0]), "page": key[1]})
    return out

from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda

retrieved = RunnablePassthrough.assign(docs=retriever)
answer_chain = (
    RunnablePassthrough.assign(context=lambda x: format_docs(x["docs"]))
    | rag_prompt
    | model
    | StrOutputParser()
)
rag_with_sources = retrieved | RunnableParallel(
    answer=answer_chain,
    sources=RunnableLambda(extract_sources),
)

result = rag_with_sources.invoke({"question": "환불은 몇 영업일 안에 처리되나요?"})
print(result["answer"])
print(result["sources"])
# {'answer': '영업일 기준 3일 이내입니다 [출처: docs/인사규정.pdf p.2]',
#  'sources': [{'source': 'docs/인사규정.pdf', 'page': 1}]}  # PDF page는 0-based
```

**왜 이 구조인가?** `RunnablePassthrough.assign(docs=retriever)`로 검색 결과를 **한 번만** 계산해 상위 딕셔너리에 올려 두면, `answer`와 `sources`가 같은 `docs`를 공유합니다. 만약 `retriever | format_docs`와 `retriever | extract_sources`를 따로 붙이면 **검색·임베딩 호출이 2배**가 되어 비용과 지연이 늘어납니다.

**흔한 실수와 해결법**
- **실수:** `format_docs`에 리스트를 그대로 넣어 `"[Document(...)]"`가 프롬프트에 들어감. → **해결:** `page_content`와 `metadata`를 명시적으로 조합하십시오.
- **실수:** PDF `page`를 `+1`하지 않아 사용자에게 `p.0`이 표시됨. → **해결:** `PyPDFLoader`의 `page`는 **0-based**이므로 화면 출력 시 `int(page) + 1`로 변환하십시오(메타데이터 원본은 그대로 보존).

---

## 4. 실습 가이드 (단계별 따라하기)

### 공통 환경 준비

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1     # Windows PowerShell
# source .venv/bin/activate      # macOS / Linux
pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` (10주차):

```text
openai>=1.60
python-dotenv>=1.0
langchain>=0.3
langchain-core>=0.3
langchain-openai>=0.2
langchain-community>=0.3
langchain-text-splitters>=0.3
langchain-chroma>=0.2
chromadb>=0.5
faiss-cpu>=1.8
pypdf>=5.0
beautifulsoup4>=4.12
reportlab>=4.2
streamlit>=1.40
pydantic>=2.9
pandas>=2.2
```

---

### 실습 1: Few-shot·디버깅·Streamlit 대화형 챗봇 (D46, 4시간)

**목표:** Few-shot 예시와 콜백 로깅을 적용하고, 메모리 + 구조화 출력 + CLI/Streamlit UI를 갖춘 **스터디 멘토 챗봇**을 완성한다.

**준비물:** `requirements.txt` 설치, `.env`(`OPENAI_API_KEY`), `streamlit`.

**1단계 — 폴더 구조**
```bash
mkdir week10-chatbot && cd week10-chatbot
mkdir outputs
New-Item .env
```

**2단계 — `chatbot_core.py` 작성 (Few-shot + 콜백 + 메모리 + 구조화 출력)**
```python
"""D46 실습: Few-shot + LCEL 디버깅 + 세션 메모리 + 구조화 출력 코어"""
import os
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, FewShotChatMessagePromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
model = ChatOpenAI(model="gpt-4o-mini", temperature=0.3, api_key=os.getenv("OPENAI_API_KEY"))

class StudyPlan(BaseModel):
    topic: str = Field(description="학습 주제")
    steps: list[str] = Field(description="단계별 학습 항목 3~5개", min_length=3, max_length=5)
    level: Literal["입문", "중급", "고급"] = Field(description="난이도")

# ① Few-shot: 답변 톤과 형식을 예시로 고정
example_prompt = ChatPromptTemplate.from_messages([("human", "{q}"), ("ai", "{a}")])
few_shot = FewShotChatMessagePromptTemplate(
    example_prompt=example_prompt,
    examples=[
        {"q": "파이썬 입문", "a": "1) 변수·자료형 → 2) 조건/반복 → 3) 함수 → 4) 파일 입출력"},
        {"q": "SQL 중급", "a": "1) JOIN → 2) 서브쿼리 → 3) 집계·윈도우 함수 → 4) 인덱스"},
    ],
)

chat_prompt = ChatPromptTemplate.from_messages([
    ("system", "너는 친절한 스터디 멘토다. 이전 대화를 반영해 한국어로 답하고, "
               "일정 요청 시에는 번호 붙인 단계 형식을 유지한다."),
    few_shot,
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])

# ② 디버깅 콜백
class TraceLogger(BaseCallbackHandler):
    def on_chain_start(self, serialized, inputs, *, run_id, **kwargs):
        print(f"  ▶ {serialized.get('name', 'chain') if serialized else 'chain'} 시작")

    def on_chain_end(self, outputs, *, run_id, **kwargs):
        print(f"  ◀ 출력: {str(outputs)[:100]}")

store: dict[str, InMemoryChatMessageHistory] = {}

def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
    return store.setdefault(session_id, InMemoryChatMessageHistory())

base_chain = chat_prompt | model | StrOutputParser()
chat_chain = RunnableWithMessageHistory(
    base_chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)

# ③ 구조화 출력 체인 (학습 계획 JSON)
plan_prompt = ChatPromptTemplate.from_messages([
    ("system", "주어진 주제로 학습 계획을 구조화해 출력한다."),
    ("human", "주제: {topic}, 수준: {level}"),
])
plan_chain = plan_prompt | model.with_structured_output(StudyPlan)

if __name__ == "__main__":
    import json
    cfg = {"configurable": {"session_id": "cli-1"}, "callbacks": [TraceLogger()]}
    for q in ["파이썬 공부 순서 알려줘", "그다음 뭐 공부하지?", "내가 처음에 뭐라고 물었지?"]:
        print("Q:", q)
        print("A:", chat_chain.invoke({"input": q}, config=cfg))
    plan = plan_chain.invoke({"topic": "LangChain RAG", "level": "입문"})
    print("\n[구조화 출력]", json.dumps(plan.model_dump(), ensure_ascii=False, indent=2))
```

**3단계 — `streamlit_app.py` 작성 (웹 UI)**
```python
"""D46 실습: Streamlit 메신저형 챗봇"""
import streamlit as st
from chatbot_core import chat_chain, plan_chain, get_session_history

st.set_page_config(page_title="스터디 멘토", page_icon="🎓")
st.title("🎓 AI 스터디 멘토")
st.caption("LCEL + Few-shot + 세션 메모리 + 구조화 출력")

if "messages" not in st.session_state:
    st.session_state.messages = []

session_id = st.sidebar.text_input("session_id", value="web-1")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input(" 공부할 주제나 질문을 입력하세요..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("생각 중..."):
            answer = chat_chain.invoke(
                {"input": prompt},
                config={"configurable": {"session_id": session_id}},
            )
        st.markdown(answer)
        if "학습 계획" in prompt or "계획" in prompt:
            st.json(plan_chain.invoke({"topic": prompt, "level": "입문"}).model_dump())

with st.sidebar:
    st.divider()
    st.write(f"현재 세션 메시지 수: {len(get_session_history(session_id).messages)}")
```

**4단계 — 실행**
```bash
streamlit run streamlit_app.py
# 브라우저 http://localhost:8501
```

**5단계 — 검증(기대 출력)**
- 3턴 대화에서 `"파이썬"`을 기억해 후속 질문에 답함.
- 콜백이 `▶ ChatPromptTemplate 시작 → ◀ 출력 → ▶ ChatOpenAI ...` 순으로 단계를 찍어줌.
- `"학습 계획"` 포함 시 `topic / steps(3~5) / level` JSON이 화면에 렌더링됨.

**6단계 — 막힐 때 체크리스트**
- [ ] `ModuleNotFoundError: chatbot_core` → 두 파일을 **같은 폴더**에 두고 `streamlit run` 실행.
- [ ] Streamlit에서 대화가 매번 초기화 → `st.session_state.messages`와 `session_id` 고정 확인.
- [ ] `KeyError: 'history'` → `MessagesPlaceholder` 이름 확인.

---

### 실습 2: 문서 10종 로딩 + 청킹 파라미터 실험 (D47~D48, 8시간)

**목표:** 실제 PDF·TXT·MD·HTML·JSON 문서 10종을 created_and_loaded 하고, `chunk_size` 200/500/1000 × `overlap` 조합이 검색 결과에 미치는 영향을 정량 비교한다.

**준비물:** `pypdf`, `beautifulsoup4`, `reportlab`, `langchain-text-splitters`, `langchain-openai`.

**1단계 — 샘플 문서 10종 생성(`make_sample_docs.py`, 완성 코드)**
```python
"""D47: 실습용 문서 10종 자동 생성 (한글 PDF 포함)"""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

OUT = Path("docs")
OUT.mkdir(exist_ok=True)

CONTENTS = {
    "01_인사규정.md": "# 인사규정\n\n## 제1조 연차\n입사 1년 차에는 12일의 연차가 부여됩니다. "
        "2년 차부터는 매년 1일씩 증가하여 최대 25일까지 부여됩니다. 연차는 사전에 결재를 받아 사용합니다.\n\n"
        "## 제2조 병가\n질병 또는 부상으로 결근이 불가피한 경우 연간 10일 이내로 병가를 신청할 수 있습니다. "
        "3일 초과 시 진단서를 제출해야 합니다.\n",
    "02_경비지침.txt": "경비지침\n\n출장 교통비는 실비 정산하며, 1회 5만원 초과 시 사전 승인이 필요합니다. "
        "숙박비는 1박당 12만원 이내로 정산합니다. 식비는 1일 3만원 한도입니다. "
        "영수증은 지출 후 14일 이내에 제출해야 하며, 미제출 시 정산이 보류됩니다.\n",
    "03_환불정책.md": "# 환불 정책\n\n단순 변심 환불은 수령일로부터 7일 이내 신청 가능합니다. "
        "상품 훼손 시에는 환불이 제한될 수 있습니다. 환불 처리 기간은 영업일 기준 3일 이내이며, "
        "카드 결제 취소는 카드사 사정에 따라 최대 5영업일이 추가로 소요될 수 있습니다.\n",
    "04_배송안내.txt": "배송 안내\n\n오후 2시 이전 결제 건은 당일 출고됩니다. 표준 배송은 2~3영업일, "
        "제주·도서산간은 3~5영업일이 소요됩니다. 배송 지연이 2영업일을 초과하면 고객센터로 문의해 주세요. "
        "송장 번호는 출고 완료 문자로 안내됩니다.\n",
    "05_보안수칙.md": "# 정보보안 수칙\n\nAPI 키와 비밀번호는 소스 코드에 저장하지 않으며 .env 파일로 분리합니다. "
        "고객 개인정보는 암호화해 저장하고, 접근 권한은 최소 권한 원칙을 적용합니다. "
        "분기별 1회 이상 비밀번호를 교체하고, 의심스러운 접근은 즉시 보안팀에 보고합니다.\n",
    "06_ 제품매뉴얼.txt": "제품 매뉴얼 — AI 챗봇 키트\n\n전원은 5V USB-C로 공급합니다. "
        "초기 설정 시 관리자 계정 비밀번호를 반드시 변경하십시오. 펌웨어 업데이트는 설정 > 시스템에서 수행하며, "
        "업데이트 중 전원을 차단하면 안 됩니다. A/S 기간은 구매일로부터 1년입니다.\n",
    "07_ FAQ.md": "# 자주 묻는 질문\n\nQ. 회원 탈퇴는 어떻게 하나요?\nA. 마이페이지 > 계정 설정에서 신청하며, 처리 기간은 3영업일입니다.\n\n"
        "Q. 영수증을 재발급받을 수 있나요?\nA. 주문 상세 페이지에서 90일 이내 재발급 가능합니다.\n",
    "08_서비스약관.txt": "서비스 이용약관\n\n제3조 (서비스 변경) 회사는 운영상 필요한 경우 서비스 내용을 변경할 수 있으며, "
        "중요한 변경은 시행 7일 전에 공지합니다. 제7조 (면책) 천재지변 등 불가항력으로 발생한 손해에 대해서는 책임지지 않습니다.\n",
    "09_공지사항.json": '{"notices": [{"date": "2026-12-01", "title": "연말 점검 안내", '
        '"body": "12월 30일 02:00~04:00 서버 점검이 진행됩니다."}, '
        '{"date": "2026-12-15", "title": "배송사 변경", "body": "12월 20일부터 새 물류 파트너로 배송됩니다."}]}',
    "10_웹페이지.html": "<html><body><h1>교육 안내</h1><p>SKALA AI 서비스 개발자 과정은 20주 800시간입니다. "
        "매주 40시간이며 실습 비중이 60% 이상입니다. 수료 시 포트폴리오 발표가 포함됩니다.</p></body></html>",
}
# 파일명 공백 정리
CONTENTS["06_제품매뉴얼.txt"] = CONTENTS.pop("06_ 제품매뉴얼.txt")

for name, text in CONTENTS.items():
    (OUT / name).write_text(text, encoding="utf-8")

# 11번째(PDF 전용): 실제 한글 PDF를 생성해 PyPDFLoader로 읽기
try:
    pdfmetrics.registerFont(TTFont("Malgun", r"C:\Windows\Fonts\malgun.ttf"))
    font = "Malgun"
except Exception:
    font = "Helvetica"  # 한글 폰트 미확인 시 영문 폰트로 대체 (로더 동작 확인용)

pdf_path = OUT / "11_정책요약.pdf"
c = canvas.Canvas(str(pdf_path), pagesize=A4)
c.setFont(font, 14)
c.drawString(60, 790, "사내 정책 요약 (1페이지)")
c.setFont(font, 11)
for i, line in enumerate([
    "1. 연차: 1년 차 12일부터 시작해 최대 25일까지 부여됩니다.",
    "2. 경비: 숙박 1박 12만원, 식비 1일 3만원 한도입니다.",
    "3. 환불: 영업일 기준 3일 이내 처리됩니다.",
]):
    c.drawString(60, 750 - i * 28, line)
c.showPage()
c.setFont(font, 14)
c.drawString(60, 790, "사내 정책 요약 (2페이지)")
c.setFont(font, 11)
c.drawString(60, 750, "4. 보안: API 키는 .env에 보관하고 Git에 커밋하지 않습니다.")
c.save()
print("생성된 문서:", sorted(p.name for p in OUT.iterdir()))
```

**2단계 — `load_documents.py` 작성 (10종+ 로딩 & metadata 확인)**
```python
"""D47: PDF·TXT·MD·HTML·JSON 로딩 후 Document 구조 검증"""
import json
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, TextLoader, WebBaseLoader

DOCS = Path("docs")
all_docs = []

for path in sorted(DOCS.iterdir()):
    if path.suffix == ".pdf":
        loaded = PyPDFLoader(str(path)).load()
    elif path.suffix in (".txt", ".md", ".json", ".html"):
        loaded = TextLoader(str(path), encoding="utf-8").load()
    else:
        continue
    for d in loaded:
        d.metadata["source_type"] = path.suffix.lstrip(".")
        d.metadata["file_name"] = path.name
    all_docs.extend(loaded)

# 웹 문서 1건 추가 (네트워크 가능 시)
try:
    web = WebBaseLoader("https://www.python.org/about/")
    for d in web.load():
        d.metadata["source_type"] = "web"
    all_docs.extend(web.load())
except Exception as e:
    print("웹 로딩 건너뜀:", e)

print("총 Document 수:", len(all_docs))
for d in all_docs:
    print(f"  [{d.metadata.get('source_type'):>4}] {Path(str(d.metadata['source'])).name}"
          f" / page={d.metadata.get('page', '-')} / len={len(d.page_content)}")

with open("documents_inspect.json", "w", encoding="utf-8") as f:
    json.dump([{"metadata": d.metadata, "preview": d.page_content[:120]} for d in all_docs],
              f, ensure_ascii=False, indent=2)
```

**3단계 — `chunking_experiment.py` 작성 (D48, 완성 코드)**
```python
"""D48: chunk_size / overlap 조합별 청크 수·검색 결과 비교"""
import os
import tiktoken
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()
emb = OpenAIEmbeddings(model="text-embedding-3-small", api_key=os.getenv("OPENAI_API_KEY"))
enc = tiktoken.encoding_for_model("gpt-4o")

# 2단계에서 만든 all_docs를 재사용하거나 다시 로드
from load_documents import all_docs

QUERY = "환불은 영업일 기준 몇 일 안에 처리되나요?"
CONFIGS = [(200, 40), (500, 100), (1000, 200), (500, 0), (500, 250)]

print(f"{'size':>5} {'overlap':>7} {'청크수':>6} {'평균토큰':>8} {'Top1 출처':<28} {'Top1 거리':>9}")
for size, overlap in CONFIGS:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""],
    )
    chunks = splitter.split_documents(all_docs)
    avg_tok = sum(len(enc.encode(c.page_content)) for c in chunks) / max(len(chunks), 1)
    tmp = Chroma.from_documents(chunks, emb)  # 인메모리 임시 인덱스
    hit = tmp.similarity_search_with_score(QUERY, k=1)[0]
    src = hit[0].metadata.get("file_name", hit[0].metadata.get("source"))
    print(f"{size:5d} {overlap:7d} {len(chunks):6d} {avg_tok:8.1f} {str(src):<28} {hit[1]:9.4f}")
```

**4단계 — 실행**
```bash
python make_sample_docs.py
python load_documents.py
python chunking_experiment.py
```

**5단계 — 검증(기대 출력)**
- `docs/`에 TXT·MD·JSON·HTML·PDF 총 11개 파일 생성, `documents_inspect.json`에 각 `Document`의 `metadata`와 앞 120자가 기록됨.
- PDF는 `page=0`, `page=1`로 **2개의 Document**로 분리됨.
- `chunk_size=200`은 청크 수가 가장 많고, `1000`은 가장 적음. `Top1 출처`에 `03_환불정책.md`가 포함돼야 함. **검색이 놓치는 조합이 있다면 `chunk_overlap`이 문장 경계를 잘랐다는 증거**로 기록하십시오.

**6단계 — 막힐 때 체크리스트**
- [ ] 한글 PDF에서 글자가 깨짐 → `C:\Windows\Fonts\malgun.ttf` 등록 확인, 또는 해당 PDF를 TXT로 변환해 대체.
- [ ] `WebBaseLoader` 타임아웃 → `try/except`로 건너뛰도록 이미 처리되어 있음; 로컬 HTML만으로도 실습 가능.
- [ ] `chromadb` 텔레메트리 경고 → `ANONYMIZED_TELEMETRY=False` 환경 변수 설정.
- [ ] 임베딩 API 429 → `CONFIGS` 실행 사이에 `time.sleep(1)` 추가.

---

### 실습 3: Chroma 영구 저장·필터 검색 + FAISS 비교 (D49, 4시간)

**목표:** 청크를 디스크에 영구 저장하고, 재시작 후에도 검색이 유지됨을 확인하며, 메타데이터 필터와 FAISS의 점수 방향 차이를 체험한다.

**1단계 — `chroma_lab.py` 작성 (완성 코드)**
```python
"""D49: Chroma persist_directory 영구 저장 + similarity_search_with_score + filter"""
import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from load_documents import all_docs

load_dotenv()
emb = OpenAIEmbeddings(model="text-embedding-3-small", api_key=os.getenv("OPENAI_API_KEY"))
PERSIST = "./chroma_db"
COLLECTION = "skala-docs"

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
chunks = splitter.split_documents(all_docs)

# ① 최초 적재 (이미 있으면 재사용)
if not os.path.exists(PERSIST):
    db = Chroma.from_documents(chunks, emb, persist_directory=PERSIST, collection_name=COLLECTION)
    print("최초 적재 완료:", db._collection.count(), "청크")
else:
    db = Chroma(persist_directory=PERSIST, embedding_function=emb, collection_name=COLLECTION)
    print("기존 인덱스 로드:", db._collection.count(), "청크")

# ② 새 문서 1건 추가 (add_documents)
from langchain_core.documents import Document
extra = [Document(
    page_content="2026년 신규 복지: 분기별 자기계발비 30만원이 지원됩니다. 신청은 인사시스템에서 합니다.",
    metadata={"source": "docs/12_복지안내.md", "file_name": "12_복지안내.md", "source_type": "md"},
)]
new_chunks = splitter.split_documents(extra)
db.add_documents(new_chunks)
print("추가 후 총 청크:", db._collection.count())

# ③ 유사도 검색 (distance: 작을수록 유사)
print("\n=== 전체 검색 ===")
for doc, dist in db.similarity_search_with_score("자기계발비 지원 금액은?", k=3):
    print(f"  거리={dist:.4f} | {doc.metadata.get('file_name')} | {doc.page_content[:80]}")

# ④ 메타데이터 필터 검색
print("\n=== filter: md 문서만 ===")
for doc, dist in db.similarity_search_with_score(
    "연차는 몇 일인가요?", k=3, filter={"source_type": "md"}
):
    print(f"  거리={dist:.4f} | {doc.metadata.get('file_name')} | {doc.page_content[:80]}")

# ⑤ 프로세스 재시작 시뮬레이션: 같은 경로로 다시 열기
db2 = Chroma(persist_directory=PERSIST, embedding_function=emb, collection_name=COLLECTION)
print("\n재접속 후 청크 수:", db2._collection.count())
```

**2단계 — `faiss_compare.py` 작성**
```python
"""D49: FAISS 인덱스 저장·재로드·relevance score 비교"""
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from load_documents import all_docs
import os
from dotenv import load_dotenv

load_dotenv()
emb = OpenAIEmbeddings(model="text-embedding-3-small", api_key=os.getenv("OPENAI_API_KEY"))
chunks = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100).split_documents(all_docs)

faiss = FAISS.from_documents(chunks, emb)
faiss.save_local("./faiss_index")
reloaded = FAISS.load_local("./faiss_index", emb, allow_dangerous_deserialization=True)

print("=== FAISS (relevance: 클수록 유사) ===")
for doc, score in reloaded.similarity_search_with_relevance_scores("환불 처리 기간", k=3):
    print(f"  유사도={score:.4f} | {doc.metadata.get('file_name')}")

print("\n=== Chroma (distance: 작을수록 유사) ===")
from langchain_chroma import Chroma
chroma = Chroma(persist_directory="./chroma_db", embedding_function=emb, collection_name="skala-docs")
for doc, dist in chroma.similarity_search_with_score("환불 처리 기간", k=3):
    print(f"  거리={dist:.4f} → 유사도={1 - dist:.4f} | {doc.metadata.get('file_name')}")
```

**3단계 — 실행**
```bash
python chroma_lab.py
# chroma_db 폴더 확인 후 다시 실행해 "기존 인덱스 로드" 확인
python faiss_compare.py
```

**4단계 — 검증(기대 출력)**
- 첫 실행 `최초 적재 완료`, 두 번째 실행 `기존 인덱스 로드` + 동일/증가한 청크 수.
- `filter={"source_type": "md"}` 결과에 `.txt`·`.pdf`가 **전혀 섞이지 않음**.
- FAISS의 `유사도`가 클수록 좋고, Chroma의 `거리`가 작을수록 좋음 → `1 - dist` 변환 후 순위가 대체로 일치함.

**5단계 — 막힐 때 체크리스트**
- [ ] ` CollectionExpectationError: Expecting existing collection` → `collection_name` 불일치 또는 `persist_directory` 경로 오타.
- [ ] `InvalidArgumentError: Number of elements...` → 저장 시와 조회 시 임베딩 차원이 다름(모델/alias 확인).
- [ ] `filter`가 무시됨 → 메타데이터 키 오타(`source_type` vs `source`), Chroma where 문법 확인(`{"source_type": "md"}`).
- [ ] `faiss` 설치 실패 → `pip install faiss-cpu`(GPU 아님).

---

### 실습 4: 출처 포함 LCEL RAG 체인 완성 (D50, 4시간)

**목표:** 3.12절 패턴을 실제로 구현해, **답변 + 근거 문서 출처 목록**을 동시에 반환하고 Editor 프롬프트로 할루시네이션을 억제한다.

**1단계 — `rag_chain_with_sources.py` 작성 (완성 코드)**
```python
"""D50 실습: 출처(source, page)를 함께 반환하는 LCEL RAG 체인"""
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")
emb = OpenAIEmbeddings(model="text-embedding-3-small", api_key=API_KEY)
model = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=API_KEY)

db = Chroma(persist_directory="./chroma_db", embedding_function=emb, collection_name="skala-docs")

# MMR로 관련성+다양성 균형 검색
retriever = db.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 4, "fetch_k": 20, "lambda_mult": 0.5},
)

def format_docs(docs) -> str:
    parts = []
    for i, d in enumerate(docs, 1):
        src = d.metadata.get("file_name") or d.metadata.get("source", "unknown")
        page = d.metadata.get("page")
        label = f"{src} p.{int(page) + 1}" if page is not None else str(src)
        parts.append(f"[문서 {i} | 출처: {label}]\n{d.page_content}")
    return "\n\n".join(parts)

def extract_sources(x: dict) -> list[dict]:
    seen, out = set(), []
    for d in x["docs"]:
        src = d.metadata.get("file_name") or d.metadata.get("source", "unknown")
        page = d.metadata.get("page")
        page_display = int(page) + 1 if page is not None else None
        key = (src, page_display)
        if key not in seen:
            seen.add(key)
            out.append({"source": str(src), "page": page_display})
    return out

prompt = ChatPromptTemplate.from_messages([
    ("system",
     "너는 사내 문서 기반 Q&A 어시스턴트다. 아래 규칙을 엄격히 지킨다.\n"
     "1. 오직 <context>에 있는 내용만 근거로 답하고, 문서에 없는 지식은 절대 보태지 않는다.\n"
     "2. 각 근거 문장 끝에 [출처: 파일명 p.N] 형식으로 출처를 표기한다.\n"
     "3. <context>에 답이 없으면 '제공된 문서에서 확인할 수 없습니다.'라고만 답한다.\n"
     "4. 수치·기한은 문서 표현을 그대로 인용한다."),
    ("human", "<context>\n{context}\n</context>\n\n질문: {question}"),
])

retrieved = RunnablePassthrough.assign(docs=retriever)
answer_chain = (
    RunnablePassthrough.assign(context=lambda x: format_docs(x["docs"]))
    | prompt
    | model
    | StrOutputParser()
)
rag_chain = retrieved | RunnableParallel(
    answer=answer_chain,
    sources=RunnableLambda(extract_sources),
)

if __name__ == "__main__":
    questions = [
        "환불은 영업일 기준 몇 일 안에 처리되나요?",
        "1년 차 연차는 몇 일인가요?",
        "숙박비 1박 한도는 얼마인가요?",
        "2027년 신규 복지 예산은 얼마인가요?",  # 문서에 없음 → 거부 응답 확인
    ]
    for q in questions:
        res = rag_chain.invoke({"question": q})
        print(f"\nQ: {q}")
        print(f"A: {res['answer']}")
        print(f"출처: {res['sources']}")
```

**2단계 — 검색 파라미터 비교 실험(같은 파일에 추가)**
```python
def compare_retrieval(query: str) -> None:
    configs = [
        ("similarity k=3", db.as_retriever(search_kwargs={"k": 3})),
        ("similarity k=6", db.as_retriever(search_kwargs={"k": 6})),
        ("mmr k=4 fetch20 λ0.3", db.as_retriever(search_type="mmr", search_kwargs={"k": 4, "fetch_k": 20, "lambda_mult": 0.3})),
        ("mmr k=4 fetch20 λ0.8", db.as_retriever(search_type="mmr", search_kwargs={"k": 4, "fetch_k": 20, "lambda_mult": 0.8})),
    ]
    for name, r in configs:
        docs = r.invoke(query)
        print(f"  {name:24s} →", [d.metadata.get("file_name") for d in docs])

# compare_retrieval("연차와 병가 규정")
```

**3단계 — 실행**
```bash
python rag_chain_with_sources.py
```

**4단계 — 검증(기대 출력)**
- 1~3번 질문은 문서 근거 + `[출처: ... p.N]` 포함, `sources` 리스트에 해당 `file_name`과 **1-based page**가 나옴.
- 4번(문서에 없는 질문)은 `"제공된 문서에서 확인할 수 없습니다."` 같은 **거부 응답**이 나오고 `sources`는 관련 없는 문서가 그대로 붙을 수 있음 → **11주차에서 Reranker·임계값·Ragas로 개선할 지점**으로 기록.

**5단계 — 막힐 때 체크리스트**
- [ ] `answer`에 출처 표기가 안 붙음 → `temperature=0` 확인, system 규칙 2번을 더 명시적으로(`반드시`) 수정.
- [ ] `sources`가 비어 있음 → Chroma 인덱스 비어 있지 않은지, `collection_name` 확인.
- [ ] `docs`가 `answer_chain`에서 사라짐 → `RunnablePassthrough.assign`이 입력을 보존하므로 정상; `RunnableParallel` 두 분기가 같은 `docs`를 공유하는지 확인.

---

## 5. 미니 프로젝트 / 종합 과제

### 과제명: **출처 기반 사내 지식 Q&A 봇 (RAG 1차)**

**목표:** 10주차에서 만든 로딩·청킹·Chroma·출처 포함 RAG 체인에 **대화 메모리와 Streamlit UI**를 결합해, "근거 없는 답을 하지 않는" 사내 문서 질의응답 서비스 1차 버전을 완성합니다. 11주차 D52에서 Multi-Query·Ragas 평가를 붙여 완성판으로 확장합니다.

### 필수 요구사항 (5개)

1. 문서 **최소 5종**(PDF 1종 포함)을 로딩하고 `source`, `source_type`, PDF `page` 메타데이터를 보존할 것.
2. `RecursiveCharacterTextSplitter`로 청킹한 뒤 `langchain_chroma.Chroma` + `persist_directory`에 **영구 저장**할 것(프로세스 재시작 후 재현 가능).
3. `as_retriever`에 `search_type="mmr"` 및 `k/fetch_k/lambda_mult`를 명시하고, **메타데이터 `filter` 검색 경로**를 1개 이상 제공할 것.
4. RAG 프롬프트에 **근거 제한·출처 표기·'모른다' 거부** 3규칙을 모두 포함할 것.
5. LCEL `RunnablePassthrough.assign` + `RunnableParallel`로 **`{"answer": str, "sources": [...]}`**를 반환하고, UI에 출처를 표시할 것.

### 도전 요구사항 (2개)

1. `RunnableWithMessageHistory`를 RAG 체인에 붙여 후속 질문("그럼 기간은?")이 이전 문맥을 이어가게 하고, 대화 턴마다 출처를 함께 renderer 할 것.
2. `chunk_size` 3종 × `overlap` 2종 = 6조합에 대해 **동일 질문 10개**의 Top-1 정답 포함률을 표로 작성해 최적 파라미터를 근거로 선택할 것.

### 제출물

| 항목 | 내용 |
|---|---|
| GitHub 주소 | `week10-rag-v1` 저장소 (`chroma_db/`, `.env`는 `.gitignore`) |
| README 항목 | 설치·실행 순서(`make_sample_docs → ingest → app`), 청킹 실험표, 프롬프트 3규칙, 출처 응답 예시 3건, 알려진 한계 |
| 시연 방법 | `streamlit run app.py` → 질문 입력 → 답변 + `[출처: ... p.N]` 및 출처 카드 확인 → 재시작 후 동일 답변 확인 |
| 제출 기한 | **D50 오후 17:00** |

### 평가표 (100점)

| 평가 항목 | 배점 | 채점 기준 |
|---|---|---|
| 문서 로딩·메타데이터 | 15 | 5종 이상, PDF page 보존, `Document` 구조 정확 |
| 청킹 전략·실험 | 20 | `chunk_size`/`overlap` 근거, 비교표 완성도 |
| Chroma 영구 저장·필터 | 20 | `persist_directory` 재현, `similarity_search_with_score`, `filter` 동작 |
| Retriever 튜닝 | 15 | `as_retriever`, MMR 파라미터 이해 및 실험 |
| RAG 프롬프트·거부 규칙 | 15 | 근거 제한·출처 표기·모른다 응답 검증 |
| 출처 반환 LCEL 구조 | 15 | `RunnablePassthrough.assign`로 **1회 검색** 공유, `answer`+`sources` |
| **합계** | **100** | |

### 참고용 핵심 뼈대 코드 (시작 구조 — 정답 아님)

```python
# app.py — 직접 완성해 보십시오
from langchain_chroma import Chroma
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda

# TODO 1: OpenAIEmbeddings + Chroma(persist_directory=..., embedding_function=...) 로드
# TODO 2: as_retriever(search_type="mmr", search_kwargs={...}) 설정
# TODO 3: format_docs(docs) 와 extract_sources(x) 작성 (PDF page는 +1)
# TODO 4: 근거 제한 / 출처 표기 / 거부 3규칙을 system 메시지에 작성
# TODO 5: retrieved | RunnableParallel(answer=..., sources=...) 조립 후 Streamlit에 출력

def build_rag_chain():
    raise NotImplementedError("위 TODO를 순서대로 구현하십시오")
```

---

## 6. 복습 퀴즈 (10문항)

> **Q1.** RAG가 LLM의 '최신성 문제'를 해결하는 방식으로 옳은 것은?  
> A. 모델을 매일 파인튜닝한다  
> B. 외부 문서를 갱신해 검색 컨텍스트로 주입한다  
> C. `temperature`를 0으로 고정한다  
> D. 토큰 화폐 단위를 바꾼다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
RAG는 **지식을 파라미터가 아닌 외부 저장소에 둡니다.** 문서만 업데이트하면 모델 재학습 없이 최신 정보를 답변에 반영할 수 있습니다. 파인튜닝은 말투·행동 패턴을 바꾸는 데 유리하고 사실 갱신에는 부적합합니다.

</details>

> **Q2.** `PyPDFLoader`가 반환하는 `Document.metadata["page"]`의 값과 사용자 화면 표시 규칙은?  
> A. 1-based이므로 그대로 표시한다  
> B. 0-based이므로 표시 시 `+1` 해야 한다  
> C. 항상 `None`이다  
> D. PDF 파일명을 담는다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`PyPDFLoader`는 페이지 인덱스를 **0부터** 매깁니다. 사용자에게 "p.1"부터 보여주려면 `int(page) + 1`로 변환해야 합니다. 단, `metadata` 원본은 그대로 보존하고 **표시용 값만** 변환하는 것이 안전합니다.

</details>

> **Q3.** `RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)`에서 `chunk_overlap`의 역할은?  
> A. 청크 간 100문자를 겹쳐 문맥 단절을 완화한다  
> B. 앞의 100문자를 삭제한다  
> C. 벡터 차원을 100으로 줄인다  
> D. 검색 결과를 100개로 제한한다

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
이웃 청크가 일부 텍스트를 공유해 **문장이 경계에서 잘려 의미가 끊기는 문제**를 줄입니다. 보통 `chunk_size`의 10~20%로 두며, `overlap >= chunk_size`는 설정하면 안 됩니다.

</details>

> **Q4.** 한국어 사내 문서 RAG에서 피해야 할 임베딩 선택은?  
> A. `text-embedding-3-large`  B. `BAAI/bge-m3`  C. 영어 전용 `all-MiniLM-L6-v2`  D. `text-embedding-3-small`

<details><summary>정답 및 해설 보기</summary>

**정답: C**  
`all-MiniLM-L6-v2`는 영어 코퍼스 중심으로 학습되어 한국어 의미 공간이 조잡합니다. 한국어 문서에는 `text-embedding-3-small/large` 또는 다국어 특화 `BAAI/bge-m3`, `multilingual-e5` 계열을 선택하십시오.

</details>

> **Q5.** `Chroma.similarity_search_with_score()`가 반환하는 `score`의 의미는?  
> A. 클수록 유사한 유사도(0~1)  
> B. 작을수록 유사한 거리(distance)  
> C. 토큰 비용(USD)  
> D. 메타데이터 필터 일치 개수

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
Chroma는 **거리**를 반환하므로 값이 작을수록 유사합니다. 반면 FAISS의 `similarity_search_with_relevance_scores()`는 **유사도**를 반환해 클수록 유사합니다. 두 DB를 비교할 때 방향을 혼동하면 결론이 뒤집힙니다.

</details>

> **Q6.** MMR 검색에서 `k=4, fetch_k=20, lambda_mult=0.3`의 의미로 옳은 것은?  
> A. 20개 후보 중 **다양성**을 비교적 더 중시해 4개를 고른다  
> B. 상위 4개를 먼저 고른 뒤 20개로 늘린다  
> C. 관련성만 100% 기준으로 4개를 고른다  
> D. 20개 문서를 요약해 4개로 합친다

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
MMR은 `λ·관련성 - (1-λ)·기존선택과의유사도`를 최대화합니다. `lambda_mult=0.3`은 `(1-λ)=0.7`로 **중복 배제(다양성)** 가중치가 더 큼을 뜻합니다. `fetch_k`는 후보 풀 크기이므로 반드시 `fetch_k >= k`여야 합니다.

</details>

> **Q7.** 신뢰할 수 있는 출처 반환 RAG 체인에서 검색을 **한 번만** 수행하려면 어떤 조합이 적절한가?  
> A. `RunnableParallel(retriever | format_docs, retriever | extract_sources)`  
> B. `RunnablePassthrough.assign(docs=retriever) | RunnableParallel(answer=..., sources=...)`  
> C. `retriever | retriever`  
> D. `StrOutputParser() | retriever`

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`RunnablePassthrough.assign(docs=retriever)`가 검색 결과를 상위 딕셔너리의 `docs` 키에 **1회 저장**하면, 이후 `answer`와 `sources` 분기가 같은 `docs`를 공유합니다. A는 retriever를 두 번 호출해 임베딩 비용·지연이 2배가 됩니다.

</details>

> **Q8.** RAG 프롬프트에 "문서에 없으면 모른다고 답한다"를 넣는 주된 이유는?  
> A. 응답 속도를 높이기 위해  
> B. 할루시네이션(근거 없는 생성)을 억제하기 위해  
> C. 임베딩 차원을 줄이기 위해  
> D. Chroma 인덱스를 압축하기 위해

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
검색된 컨텍스트에 답이 없을 때 모델이 **자기 사전지식으로 그럴듯하게 지어내는 것**이 RAG의 대표 실패입니다. 명시적 거부 규칙은 "근거 밖 답변"을 줄이고, 운영자가 미검색 케이스를 식별하게 해 줍니다.

</details>

> **Q9.** `FewShotChatMessagePromptTemplate`을 구성할 때 반드시 함께 지정해야 하는 것은?  
> A. `example_prompt`와 `examples`  
> B. `persist_directory`  
> C. `chunk_overlap`  
> D. `ChatMemoryRepository`

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
`example_prompt`(각 예시의 human/ai 메시지 템플릿)와 `examples`(실제 입출력 쌍 리스트)가 필수입니다. 완성된 few-shot 객체는 `ChatPromptTemplate.from_messages([..., few_shot, ("human", "{input}")])`로 끼워 넣습니다.

</details>

> **Q10.** LCEL 체인의 실행 단계를 로그로 추적하고 싶을 때 올바른 방법은?  
> A. `model.temperature = "debug"`  
> B. `BaseCallbackHandler`를 구현해 `invoke(..., config={"callbacks": [...]})`로 전달하거나 LangSmith 트레이싱을 켠다  
> C. `.env`에 `DEBUG=true`만 적는다  
> D. `Chroma`의 `collection_name`을 `debug`로 바꾼다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
LCEL은 `RunnableConfig`의 `callbacks`를 전체 체인에 전파합니다. `BaseCallbackHandler`의 `on_chain_start/end/error`, `on_llm_end`로 단계별 입출력·토큰 사용량을 관찰할 수 있고, `LANGCHAIN_TRACING_V2=true` + LangSmith 키를 설정하면 웹 UI에서 트리 형태로 분석할 수 있습니다.

</details>

---

## 7. 다음 주 예고 및 추천 자료

### 다음 주 연결 포인트 (11주차: RAG 심화와 Spring AI)

이번 주 만든 **출처 포함 RAG 체인**은 11주차에서 세 가지로 고도화됩니다. ① **MultiQueryRetriever**로 한국어 질문을 여러 변형으로 재작성해 검색 재현율을 높이고, ② **Ragas**(`faithfulness`, `answer_relevancy`, `context_precision/recall`)로 Q&A 20개 테스트셋을 정량 평가하며, ③ **사내 인사규정·경비지침 Q&A 시스템**을 완성합니다. 오후에는 익숙한 RAG·메모리·스트리밍 개념을 **Spring AI 1.0.x GA**(`ChatClient`, `MessageChatMemoryAdvisor`, `QuestionAnswerAdvisor`, SSE)로 옮겨 Java 백엔드에 통합합니다.

### 추천 공식 자료

| 자료 | 주소 | 활용 포인트 |
|---|---|---|
| LangChain RAG 문서 | https://python.langchain.com/docs/tutorials/rag/ | 로딩·청킹·검색·생성 공식 튜토리얼 |
| LangChain Expression Language | https://python.langchain.com/docs/concepts/lcel/ | `RunnablePassthrough.assign`, `RunnableParallel` |
| Chroma 문서 | https://docs.trychroma.com/docs/overview/introduction | 컬렉션·메타데이터 필터·영속화 |
| LangSmith Observability | https://docs.smith.langchain.com/ | 트레이싱·프롬프트 평가·피드백 |
| OpenAI Embeddings 가이드 | https://platform.openai.com/docs/guides/embeddings | `text-embedding-3` 차원·가격 |

### 주차 이동

- **이전 주차:** [09주차: LLM·Transformer와 LangChain 입문](./09주차_LLM_Transformer와_LangChain_입문.md)
- **다음 주차:** [11주차: RAG 심화와 Spring AI](./11주차_RAG_심화와_Spring_AI.md)
