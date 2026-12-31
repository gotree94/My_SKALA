# 11주차: RAG 심화와 Spring AI

> **소속 영역:** 생성형 AI (120시간 중 11주차 40시간)  
> **주차 시간:** 40시간 (오전 3h = 퀴즈 0.5h + 이론 2.5h / 오후 5h = 실습 4h + 리뷰·회고 1h)  
> **과목 배분:** RAG·Vector DB 16시간 + Spring AI 24시간 = **합계 40시간**  
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)

---

## 1. 학습 개요

10주차에서 "문서를 넣고 검색해 출처와 함께 답하는" RAG의 뼈대를 만들었습니다. 이번 주 전반부는 그 뼈대의 **정확도를 측정하고 끌어올리는** 시간입니다. 질문을 여러 각도로 바꿔 검색 재현율을 높이고(Multi-Query), 키워드 검색과 벡터 검색을 섞고(Hybrid), 재랭커로 순위를 교정한 뒤(Reranker), **Ragas로 20개 Q&A 테스트셋을 숫자로 평가**합니다.

후반부는 같은 개념을 **Java·Spring Boot 진영으로 옮기는** 시간입니다. 5~6주차에 익힌 Spring Boot REST API 위에 **Spring AI 1.0.x GA**의 `ChatClient`를 붙여 `/api/chat`, SSE 스트리밍, `conversationId` 기반 대화 메모리, Record DTO 구조화 출력, `QuestionAnswerAdvisor` 기반 RAG까지 구현합니다. "Python으로 실험한 AI 기능을 실제 웹 백엔드 서비스로 배포 가능한 형태로 옮기는" 것이 이번 주의 핵심 전환점입니다.

### 학습 목표

1. 쿼리 재작성·`MultiQueryRetriever`, Hybrid Search(BM25+ Dense + RRF), Cross-Encoder Reranker의 원리를 설명하고 적용할 수 있다.
2. Ragas의 `faithfulness`, `answer_relevancy`, `context_precision`, `context_recall` 지표를 계산하고 RAG 실패 패턴을 분류할 수 있다.
3. 샘플 사내 인사규정·경비지침 문서를 직접 생성해 **Q&A 20개 테스트셋 평가표**를 포함한 사내 문서 질의응답 시스템을 완성할 수 있다.
4. Spring AI 1.0.x GA 의존성(`spring-ai-bom`, `spring-ai-starter-model-openai`)과 `application.yml`을 구성하고 `ChatClient.Builder`로 동기/스트리밍(SSE) API를 구현할 수 있다.
5. `ChatMemory` + `MessageChatMemoryAdvisor` + `MessageWindowChatMemory`로 `conversationId` 기반 다중 턴 대화를, `.entity(Record.class)`로 구조화 출력을 구현할 수 있다.
6. `SimpleVectorStore`·`EmbeddingModel`·`TokenTextSplitter`·`QuestionAnswerAdvisor`로 Spring AI RAG API를 만들고 HTML/Vue fetch 스트리밍 페이지와 연동할 수 있다.

### 선수 지식

| 선수 지식 | 확인 포인트 | 대비 방법 |
|---|---|---|
| LCEL RAG 체인·Chroma | 출처 반환 `RunnablePassthrough.assign` | 10주차 `10주차_LangChain_완성과_RAG_VectorDB_1.md` |
| Java 17·Spring Boot 3.4+/3.5 | `@RestController`, `@GetMapping`, DI | 5~6주차 SW 기초 교재 |
| Maven `pom.xml` | `dependencyManagement`, BOM import | 6주차 쇼핑몰 API |
| REST·JSON·HTTP SSE | `produces`, `Flux<String>`, `fetch()` | 6주차·9주차 스트리밍 |
| React/Vue 기초 | `fetch`, `ReadableStream` | 4주차 Vue |

### 핵심 키워드

`MultiQueryRetriever` · `Query Rewriting` · `Hybrid Search` · `BM25` · `RRF` · `Reranker` · `Cross-Encoder` · `Ragas` · `Faithfulness` · `Answer Relevancy` · `Context Precision/Recall` · `Spring AI 1.0.x` · `spring-ai-bom` · `spring-ai-starter-model-openai` · `ChatClient.Builder` · `MediaType.TEXT_EVENT_STREAM_VALUE` · `Flux<String>` · `ChatMemory` · `MessageWindowChatMemory` · `MessageChatMemoryAdvisor` · `.entity(Record.class)` · `BeanOutputConverter` · `SimpleVectorStore` · `TokenTextSplitter` · `QuestionAnswerAdvisor`

### 이번 주 최종 산출물

1. **사내 문서 질의응답 시스템(Python 완성판)**: 인사규정·경비지침 샘플 문서 + Multi-Query + Ragas 20개 Q&A 평가표(`ragas_eval.csv`, `evaluation_report.md`).
2. **Spring AI 웹 서비스**: `/api/chat`, `/api/chat/stream`(SSE), `/api/conversation`(메모리), `/api/summary`(Record DTO), `/api/rag`(QuestionAnswerAdvisor) + HTML/Vue fetch 스트리밍 시연 페이지.

---

## 2. 주차 시간표 (40시간)

하루 8시간 = **오전 3h(퀴즈 0.5h + 이론 2.5h)** + **오후 5h(실습 4h + 리뷰·회고 1h)** 입니다.

| 일차 | 과목(시간) | 오전 3h (퀴즈 0.5h + 이론 2.5h) | 오후 5h (실습 4h + 리뷰·회고 1h) | 일일 산출물 |
|---|---|---|---|---|
| **D51** | RAG·Vector DB 8h | RAG 고도화(쿼리 재작성·`MultiQueryRetriever`, Hybrid Search 개념, Reranker 개념·Cross-Encoder, 할루시네이션 방지) | `MultiQueryRetriever` 적용 전후 비교, 한국어로 쿼리 변형 생성 및 답변 품질 개선 실험 | `multiquery_compare.py`, 변형 질문 로그, 전후 비교표 |
| **D52** | RAG·Vector DB 8h | RAG 평가(Ragas `faithfulness`, `answer_relevancy`, `context_precision`/`context_recall` 개념 및 사용법), Q&A 테스트셋 구성, RAG 실패 패턴 분석표 | **사내 문서 질의응답 시스템 완성**(샘플 사내 인사규정·경비지침 텍스트/PDF 제공용 코드 포함 — 직접 샘플 문서를 파일로 생성, RAG 챗봇 구축 + Q&A 20개 테스트셋 평가표 작성) | `company_rag_app.py`, `samples/` 문서, `qa_testset.json`(20건), `ragas_eval.csv` |
| **D53** | Spring AI 8h | Spring AI 개요·LangChain과 비교, 프로젝트 설정(`spring-ai-bom`, `spring-ai-starter-model-openai`), `application.yml`(`spring.ai.openai.api-key: ${OPENAI_API_KEY}`), `ChatClient`·`Prompt`·`ChatResponse` 구조 | `/api/chat` REST 컨트롤러 구현, 스트리밍 SSE 엔드포인트(`produces = MediaType.TEXT_EVENT_STREAM_VALUE`, `Flux<String>`) 구현 및 curl/브라우저 확인 | Spring Boot 프로젝트, `ChatController.java`, curl 응답 캡처 |
| **D54** | Spring AI 8h | `PromptTemplate`, 구조화 출력(`.entity(Record.class)`, `BeanOutputConverter`), `ChatMemory`와 `MessageChatMemoryAdvisor`·`MessageWindowChatMemory`로 대화 이력 관리 | `conversationId` 기반 다중 턴 대화 REST API 구현, 자바 Record DTO로 응답받는 문서 요약 API 구현, 완성 가능한 `@SpringBootApplication`·`@RestController`·설정 코드 전부 제시 | `AiConfig.java`, `MemoryChatController.java`, `SummaryController.java` |
| **D55** | Spring AI 8h | Spring AI RAG(`VectorStore`, `SimpleVectorStore`·`EmbeddingModel`·`DocumentReader`·`TokenTextSplitter`, `QuestionAnswerAdvisor`로 컨텍스트 주입), 비용·보안 고려사항 | **Spring AI 웹 서비스 연동 프로젝트**: Spring Boot 백엔드에 사내 문서/상품 문서 RAG + 대화 메모리 + SSE 스트리밍을 갖춘 챗봇 API를 만들고, 간단한 HTML/Vue fetch 스트리밍 페이지 또는 4~5주차 쇼핑몰 API와 연동해 시연 | `RagController.java`, `index.html`(Vue fetch SSE), 시연 영상/스크린샷 |
| **합계** | **RAG·Vector DB 16h + Spring AI 24h = 40h** | **15h** | **25h** | 사내 RAG + Spring AI 서비스 완성 |

---

## 3. 이론 정리 (강의 노트)

### 3.1 쿼리 재작성과 `MultiQueryRetriever`

사용자 질문은 짧고 대명사·은어·오타가 섞여 있습니다. 예컨대 `"그거 언제까지야?"`를 그대로 임베딩하면 관련 청크를 놓칩니다. **쿼리 재작성(Query Rewriting)**은 LLM으로 질문을 **여러 개의 다른 표현**으로 바꾼 뒤 각각 검색해 결과를 합칩니다.

```text
원 질문: "연차 쓰고 병가도 쓸 수 있나?"
   │ LLM 재작성
   ├─▶ "연차와 병가를 동시에 사용할 수 있나요?"        → 검색 결과 A
   ├─▶ "연차와 병가 신청 조건은 각각 무엇인가요?"  → 검색 결과 B
   └─▶ "휴가 및 결근 관련 인사규정 조항"              → 검색 결과 C
        │ 중복 제거(합집합)
        ▼
   최종 컨텍스트 → LLM 답변 생성
```

이 방식은 **재현율(recall)**을 높이는 대신, 질문 수만큼 임베딩 호출·검색이 늘어 **비용과 지연이 배수로 증가**합니다. 실무에서는 3~5개 변형으로 제한하고, MMR·Reranker로 다시 압축합니다.

```python
# LangChain 0.3.x:
# from langchain.retrievers.multi_query import MultiQueryRetriever
# LangChain 1.x에서는 langchain-classic으로 분리된 경우가 있습니다:
# pip install langchain-classic
from langchain_classic.retrievers.multi_query import MultiQueryRetriever
from langchain_openai import ChatOpenAI

rewrite_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
mq_retriever = MultiQueryRetriever.from_llm(retriever=base_retriever, llm=rewrite_llm)
docs = mq_retriever.invoke("연차 쓰고 병가도 쓸 수 있나?")
print("검색 문서 수:", len(docs))
```

> **버전 안내:** 설치된 LangChain 버전에 따라 `from langchain.retrievers.multi_query import MultiQueryRetriever`(0.3.x) 또는 `langchain_classic` 경로(1.x)가 달라집니다. `python -c "import langchain; print(langchain.__version__)"`으로 확인하시고, 두 경로를 `try/except ImportError`로 같이 적어 두면 안전합니다.

**흔한 실수와 해결법**
- **실수:** 변형 질문이 원 질문과 **의미가 다른 방향으로 drift**되어 엉뚱한 문서가 섞임. → **해결:** 재작성 프롬프트에 "원래 질문의 의미와 사실 관계를 절대 바꾸지 말 것"을 명시하고 `temperature=0~0.3`으로 낮추십시오.
- **실수:** 변형 10개로 비용 폭증. → **해결:** `prompt`에 "정확히 3개의 질문을 한 줄씩 생성"을 지정하십시오.

---

### 3.2 Hybrid Search: 키워드와 의미 검색의 상호 보완

| 검색 | 원리 | 잘 맞는 질문 | 약점 |
|---|---|---|---|
| **Dense (벡터)** | 임베딩 코사인 유사도 | "환불 기간이 궁금해", 유의어·개념 질문 | 정확한 제품 코드·고유명사·숫자 기재를 놓침 |
| **Sparse (BM25)** | 토큰 빈도·역문서빈도(term frequency) | `A-100`, `제7조`, `2026-12-30`, 오타 없는 고유번호 | 유의어·표현 차이에 취약 |

**Hybrid Search**는 두 순위를 합칩니다. 단순 점수 합산은 스케일이 달라 왜곡되므로 **RRF(Reciprocal Rank Fusion)**를 자주 씁니다.

$$
\text{RRF}(d) = \sum_{r \in \{\text{dense}, \text{sparse}\}} \frac{1}{k + \text{rank}_r(d)}, \quad k \approx 60
$$

랭크 기반이므로 점수 스케일 조정이 필요 없고, **한쪽 순위에서라도 상위에 있으면** 최종 결과에 살아남습니다.

```python
def rrf_fuse(dense_ids: list[str], sparse_ids: list[str], k: int = 60) -> list[tuple[str, float]]:
    """두 검색 결과의 순위 리스트를 RRF로 결합"""
    scores: dict[str, float] = {}
    for ranking in (dense_ids, sparse_ids):
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: -x[1])

dense = ["doc-03", "doc-01", "doc-07"]
sparse = ["doc-07", "doc-09", "doc-03"]
print(rrf_fuse(dense, sparse))
# doc-03, doc-07 이 상위: 각기 다른 검색에서 1위를 한 문서들이 함께 부상
```

**흔한 실수와 해결법**
- **실수:** BM25 점수(0~20)와 코사인 유사도(0~1)를 그대로 더함. → **해결:** RRF처럼 **순위만** 쓰거나, 각 점수를 min-max 정규화한 뒤 가중 합하십시오.

---

### 3.3 Reranker: Cross-Encoder로 순위 교정

1단계 검색(Retrieval)은 **속도**가 중요해 Bi-Encoder(질문과 문서를 **각자 따로** 임베딩)를 쓰고, 2단계 재랭킹은 **정확도**가 중요해 **Cross-Encoder**를 씁니다.

```text
[Bi-Encoder]  Q → vec(Q) ,  D₁..D₁₀₀ → vec(Dᵢ)   (사전 계산, O(1) 검색)
                    │ Top-20 후보
                    ▼
[Cross-Encoder]  model(Q, Dᵢ) → relevance score   (쌍을 함께 읽음, 정확도 높음)
                    │ 정렬
                    ▼
              Top-4 만 LLM 컨텍스트로 전달  ← 토큰 비용 ↓, 정확도 ↑
```

| 구분 | Bi-Encoder | Cross-Encoder |
|---|---|---|
| 입력 | `Q`, `D` 개별 | `(Q, D)` 쌍 |
| 비용 | 문서 임베딩 사전 계산 | 후보마다 순전파(수십~수백 ms) |
| 정확도 | 보통 | **높음**(상호 세밀한 토큰 상호작용) |
| 대표 모델 | `BAAI/bge-m3`, `text-embedding-3-large` | `BAAI/bge-reranker-v2-m3`, `cross-encoder/ms-marco-MiniLM-L-6-v2` |

```python
# pip install sentence-transformers
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")  # 다국어(한국어 포함) reranker
query = "환불 처리 기간은 영업일 기준 몇일인가요?"
candidates = [
    "배송은 오후 2시 이전 결제 시 당일 출고됩니다.",
    "단순 변심 환불은 수령일로부터 7일 이내 신청 가능합니다.",
    "환불 처리 기간은 영업일 기준 3일 이내입니다.",
    "연차는 입사 1년 차에 12일 부여됩니다.",
]
pairs = [(query, c) for c in candidates]
scores = reranker.predict(pairs)
for s, c in sorted(zip(scores, candidates), reverse=True):
    print(f"  {s:7.3f} | {c}")
```

**할루시네이션 방지 5중 장치**

1. 검색 품질: Multi-Query + Hybrid + Reranker로 **근거 자체**를 정확히 확보.
2. 프롬프트 제약: "오직 `<context>`만, 없으면 모른다고 답함" +Few-shot 거부 예시.
3. 출처 강제: `[출처: file p.N]` 표기 → 근거와 답을 사람이 대조 가능.
4. 수치·기한 검증: 규칙 기반으로 답변에 포함된 숫자가 컨텍스트에 존재하는지 체크.
5. 평가 루프: Ragas `faithfulness`로 회귀 추적(3.4절).

---

### 3.4 RAG 평가: Ragas 지표와 실패 패턴

"잘 되는 것 같다"는 느낌은 신뢰할 수 없습니다. **고정 Q&A 테스트셋 + 지표**가 필요합니다.

| 지표 | 질문 | 높을 때 의미 | 낮을 때 원인 |
|---|---|---|---|
| **Faithfulness** (충실성) | 답변의 모든 주장이 검색 컨텍스트에서 뒷받침되는가? | 근거 없는 지어내기 없음 | 프롬프트 제약 약함, 컨텍스트 부족 |
| **Answer Relevancy** (답변 관련성) | 답변이 질문을 직접 겨냥하는가? | 질문 요지에 집중 | 컨텍스트 잡음, 프롬프트 모호 |
| **Context Precision** (컨텍스트 정밀도) | 검색된 상위 문서 중 정답 근거가 앞쪽에 있는가? | Reranker·MMR 효과 | 검색 순위 오염, `k` 과다 |
| **Context Recall** (컨텍스트 재현율) | 정답에 필요한 근거가 검색 결과에 **다 들어 있는가?** | 검색이 놓치지 않음 | 청킹이 문장 절단, 쿼리 재작성 필요 |

> `faithfulness`는 **생성 품질**, `context_recall`은 **검색 품질**을 보는 축입니다. Recall이 낮으면 아무리 프롬프트를 고쳐도 답이 나아지지 않습니다. **먼저 검색을 고치고 생성을 고치십시오.**

```python
# pip install ragas datasets pandas
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision, context_recall

rows = [
    {
        "question": "1년 차 연차는 몇 일인가요?",
        "answer": "입사 1년 차에는 12일의 연차가 부여됩니다.",
        "contexts": ["제1조 연차: 입사 1년 차에는 12일의 연차가 부여됩니다."],
        "ground_truth": "12일",
    },
    # ... 20건
]
dataset = Dataset.from_dict({
    "question": [r["question"] for r in rows],
    "answer": [r["answer"] for r in rows],
    "contexts": [r["contexts"] for r in rows],
    "ground_truth": [r["ground_truth"] for r in rows],
})
result = evaluate(
    dataset,
    metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
)
print(result)
result.to_pandas().to_csv("ragas_eval.csv", index=False, encoding="utf-8-sig")
```

> **버전 안내:** Ragas 0.2.x는 위처럼 `evaluate(dataset, metrics=[...])`에 `OPENAI_API_KEY`만으로 동작합니다. **Ragas 0.3+/1.x에서는 LLM·Embedding을 명시적으로 주입**해야 합니다(`from ragas.llms import LangchainLLMWrapper`, `from ragas.embeddings import LangchainEmbeddingsWrapper`, `evaluate(ds, metrics=[...], llm=..., embeddings=...)`). 설치 버전을 `pip show ragas`로 확인하십시오. Ragas는 **LLM-as-a-Judge**이므로 평가 자체에도 API 비용이 발생합니다.

**RAG 실패 패턴 분석표**

| 증상 | 주 원인 | 진단 지표 | 교정 |
|---|---|---|---|
| 엉뚱한 문서 인용 | 쿼리 모호·임베딩 불일치 | `context_recall ↓` | Multi-Query / 재작성 / 임베딩 통일 |
| 정답 문서가 있어도 틀린 답 | 컨텍스트 잡음·프롬프트 느슨 | `faithfulness ↓` | Reranker, `k` 축소, 거부 규칙 강화 |
| 숫자·기한이 바뀜 | 청킹에서 표·조항 잘림 | `faithfulness ↓` | `overlap ↑`, 표 단위 청킹, 인용 검증 |
| "모른다"를 남발 | 과도한 거부 프롬프트·임계값 | `context_recall ↓` + 거부율 ↑ | `k` ↑, MMR → similarity 전환 |
| 응답이 느림·비용 폭증 | `k=20`, Multi-Query 10개, 재랭킹 전체 | 지연·토큰 로그 | Top-20 재랭킹, 변형 3개 제한, 캐시 |

---

### 3.5 Spring AI 1.0.x GA 개요와 프로젝트 설정

**Spring AI**는 Spring 생태계에서 LLM·임베딩·Vector Store·Tool Calling·MCP를 **Spring DI·설정· 관측성(AOT/Actuator)**과 함께 다루는 프레임워크입니다. 2025년 **1.0.0 GA**가 릴리스되어 API가 안정화되었습니다.

| 구분 | LangChain (Python) | Spring AI 1.0.x (Java) |
|---|---|---|
| 조립 방식 | LCEL `prompt \| model \| parser` | `ChatClient.prompt().user(...).call().content()` |
| 프롬프트 | `ChatPromptTemplate` | `PromptTemplate` / `.user(t -> t.template(...))` |
| 대화 메모리 | `RunnableWithMessageHistory` | `ChatMemory` + `MessageChatMemoryAdvisor` |
| RAG | `as_retriever` + LCEL | `VectorStore` + `QuestionAnswerAdvisor` |
| 구조화 출력 | `with_structured_output(Pydantic)` | `.entity(Record.class)` / `BeanOutputConverter` |
| 스트리밍 | `.stream()` Iterator | `.stream().content()` → `Flux<String>` (SSE) |
| 강점 | 실험·데이터 과학·에이전트 생태계 | **기존 Spring Boot 서비스와 통합**, 타입 안전, 운영·보안 |

**`pom.xml` (Spring Boot 3.5 + Java 17 + Spring AI 1.0.0 GA)**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.5.0</version>
        <relativePath/>
    </parent>
    <groupId>com.skala</groupId>
    <artifactId>ai-chat-service</artifactId>
    <version>0.0.1-SNAPSHOT</version>

    <properties>
        <java.version>17</java.version>
        <spring-ai.version>1.0.0</spring-ai.version>
    </properties>

    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.ai</groupId>
                <artifactId>spring-ai-bom</artifactId>
                <version>${spring-ai.version}</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <!-- OpenAI Chat + Embedding 자동 구성 (1.0.x GA artifact명) -->
        <dependency>
            <groupId>org.springframework.ai</groupId>
            <artifactId>spring-ai-starter-model-openai</artifactId>
        </dependency>
        <!-- QuestionAnswerAdvisor 등 VectorStore Advisor -->
        <dependency>
            <groupId>org.springframework.ai</groupId>
            <artifactId>spring-ai-advisors-vector-store</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-test</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>
```

> **버전 안내:** 1.0.0-M* 마일스톤에서는 `spring-ai-openai-spring-boot-starter`였으나, **1.0.x GA에서는 `spring-ai-starter-model-openai`**가 공식 artifact입니다. BOM으로 버전을 관리하므로 starter에는 `<version>`을 적지 않습니다.

**`src/main/resources/application.yml`**

```yaml
spring:
  application:
    name: ai-chat-service
  ai:
    openai:
      api-key: ${OPENAI_API_KEY}          # 환경 변수 또는 로컬 .env에서 주입
      chat:
        options:
          model: gpt-4o-mini
          temperature: 0.2
      embedding:
        options:
          model: text-embedding-3-small
    vectorstore:
      simple:
        enabled: true                     # SimpleVectorStore 자동 구성

server:
  port: 8080
```

환경 변수 주입: PowerShell에서 `$env:OPENAI_API_KEY="sk-proj-..."` 후 `mvn spring-boot:run`, 또는 IntelliJ Run Configuration의 Environment variables에 설정합니다. **`.env`는 Git에 커밋하지 않습니다.**

---

### 3.6 `ChatClient`·`Prompt`·`ChatResponse` 구조

Spring AI 1.0.x의 중심은 **`ChatClient`**입니다(구버전 `ChatTemplate`/`ChatClient` 정적 빌더는 deprecated).

```text
ChatClient.Builder  (Spring Boot가 ChatModel로부터 자동 주입)
        │  .defaultSystem(...) / .defaultAdvisors(...)  ← 공통 설정
        ▼
ChatClient
        │  chatClient.prompt()
        │     .system("...")     ← 페르소나·규칙
        │     .user("...")       ← 사용자 입력
        │     .advisors(...)     ← 메모리 / RAG 컨텍스트 주입
        │     .options(...)      ← temperature / maxTokens
        ├──── .call()  → ChatResponse  → .content() / .entity(Record.class)
        └──── .stream()→ Flux<ChatResponse> → .content() → Flux<String>
```

| 타입 | 역할 |
|---|---|
| `Prompt` | `List<Message>`(`SystemMessage`, `UserMessage`, `AssistantMessage`) + `ChatOptions` |
| `ChatResponse` | `Generation`(출력 `Message`, `finishReason`, `metadata`) + `usage`(입출력 토큰 수) |
| `ChatClient.Builder` | `ChatClient` 생성 빌더, DI로 주입받아 **한 번** `ChatClient` 빈으로 만들거나 컨트롤러에서 빌드 |

```java
@Configuration
public class AiConfig {
    @Bean
    public ChatClient chatClient(ChatClient.Builder builder) {
        return builder
                .defaultSystem("너는 SKALA AI 과정의 친절한 한국어 강사다. 답은 3문장 이내로 한다.")
                .build();
    }
}
```

```java
import org.springframework.ai.chat.model.ChatResponse;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
public class DebugChatController {
    private final ChatClient chatClient;

    public DebugChatController(ChatClient chatClient) {
        this.chatClient = chatClient;
    }

    @GetMapping("/chat/meta")
    public String chatWithMeta(@RequestParam String q) {
        ChatResponse response = chatClient.prompt().user(q).call().chatResponse();
        return "answer=" + response.getResult().getOutput().getContent()
                + " / tokens=" + response.getMetadata().getUsage().getTotalTokens();
    }
}
```

**흔한 실수와 해결법**
- **실수:** 요청마다 `ChatClient.builder(...).build()`를 새로 호출. → **해결:** `@Bean`으로 **싱글턴** `ChatClient`를 등록하고 주입하십시오.
- **실수:** `application.yml`에 `api-key: sk-...`를 직접 커밋. → **해결:** 반드시 `${OPENAI_API_KEY}` 플레이스홀더로 환경 변수 주입.

---

### 3.7 스트리밍 SSE: `Flux<String>` + `TEXT_EVENT_STREAM_VALUE`

LLM은 전체 문장을 다 만든 뒤가 아니라 **토큰이 생기는 대로** 내보냅니다. Spring MVC/WebFlux에서는 `Flux<String>`을 반환하고 `produces = MediaType.TEXT_EVENT_STREAM_VALUE`를 지정하면 **SSE(Server-Sent Events)**로 실시간 스트림이 전송됩니다.

```java
@GetMapping(value = "/chat/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
public Flux<String> stream(@RequestParam String q) {
    return chatClient.prompt()
            .user(q)
            .stream()
            .content();          // Flux<String>
}
```

```bash
curl -N "http://localhost:8080/api/chat/stream?q=Transformer를+설명해줘"
# data: Transformer
# data: 는
# data: ...
```

```javascript
// 브라우저 EventSource (GET, 단순 텍스트 스트림에 가장 간단)
const es = new EventSource('/api/chat/stream?q=' + encodeURIComponent(question));
es.onmessage = (e) => { outputEl.textContent += e.data; };
es.onerror = () => es.close();
```

| 방식 | 장점 | 주의 |
|---|---|---|
| `EventSource` | 자동 재연결, 구현 최소 | **GET만** 지원, 커스텀 헤더 불가 |
| `fetch` + `ReadableStream` | POST·헤더·인증 가능, 진행률 제어 | `data: ` 프레임 파싱 직접 구현(D55 실습) |

**흔한 실수와 해결법**
- **실수:** `produces`를 빼고 `Flux<String>` 반환 → JSON 배열로 한꺼번에 응답되어 실시간성이 사라짐. → **해결:** `MediaType.TEXT_EVENT_STREAM_VALUE` 필수.
- **실수:** `curl`에 `-N`을 빼서 버퍼링되는 것 같음 → **해결:** `-N`(no-buffer) 옵션 사용.

---

### 3.8 `PromptTemplate`과 구조화 출력(`.entity(Record.class)`)

**PromptTemplate**은 변수 치환을 재사용 가능하게 합니다(`{topic}`, `{level}`).

```java
PromptTemplate template = new PromptTemplate("""
    너는 {level} 개발자 대상 강사다.
    주제: {topic}
    핵심 개념 3가지를 번호 붙여 한국어로 설명하라.
    """);
Prompt prompt = template.create(Map.of("topic", "RAG", "level", "입문"));
String answer = chatClient.prompt(prompt).call().content();
```

**구조화 출력**은 Java 17 `record`를 선언해 `.entity(...)`로 바로 역직렬화합니다. 9주차 Pydantic `with_structured_output`의 Java 버전입니다.

```java
public record NewsSummary(
        String summary,
        String sentiment,          // positive / neutral / negative
        java.util.List<String> keywords
) {}

NewsSummary result = chatClient.prompt()
        .user("SKALA가 AI 과정 신설... 기사 요약해 줘")
        .call()
        .entity(NewsSummary.class);   // JSON Schema 제약 + DTO 매핑
```

`BeanOutputConverter`는 **JSON Schema 문자열 자체**가 필요할 때(예: 프롬프트에 스키마를 명시하거나 직접 파싱할 때) 사용합니다.

```java
BeanOutputConverter<NewsSummary> converter = new BeanOutputConverter<>(NewsSummary.class);
String schema = converter.getJsonSchema();      // 프롬프트에 삽입 가능
String prompt = "다음 스키마에 맞춰 JSON만 출력하라:\n" + schema + "\n기사: ...";
NewsSummary parsed = converter.convert(chatClient.prompt().user(prompt).call().content());
```

| 방식 | 사용 시점 |
|---|---|
| `.entity(Record.class)` | **권장** — 모델이 스키마를 지켜 생성하고 바로 DTO 반환 |
| `BeanOutputConverter` | 스키마를 프롬프트에 직접 넣거나, 비구조화 응답을 수동 변환할 때 |

**흔한 실수와 해결법**
- **실수:** `record` 필드에 `description`이 없어 모델이 `sentiment`에 `"긍정"`을 넣음. → **해결:** `@JsonPropertyDescription("positive, neutral, negative 중 하나")`를 필드에 붙이거나 system 프롬프트에 허용값을 명시하십시오.
- **실수:** `record`가 `public`이 아닌 내부 클래스라 역직렬화 실패. → **해결:** `public record`로 선언하십시오.

---

### 3.9 `ChatMemory` + `MessageChatMemoryAdvisor`

Spring AI는 대화 이력을 **Advisor**로 주입합니다. `MessageWindowChatMemory`는 **최근 N개 메시지**만 유지해 컨텍스트 폭증을 막습니다.

```java
@Configuration
public class MemoryConfig {
    @Bean
    public ChatMemoryRepository chatMemoryRepository() {
        return new InMemoryChatMemoryRepository();   // 운영 시 JDBC/Redis 구현으로 교체
    }

    @Bean
    public ChatMemory chatMemory(ChatMemoryRepository repository) {
        return MessageWindowChatMemory.builder()
                .chatMemoryRepository(repository)
                .maxMessages(20)                     // 최근 20개 메시지 윈도우
                .build();
    }

    @Bean
    public ChatClient memoryChatClient(ChatClient.Builder builder, ChatMemory chatMemory) {
        return builder
                .defaultAdvisors(MessageChatMemoryAdvisor.builder(chatMemory).build())
                .build();
    }
}
```

요청마다 **어떤 대화방인지**를 `ChatMemory.CONVERSATION_ID`로 알려줍니다.

```java
@GetMapping("/conversation")
public String conversation(@RequestParam String conversationId, @RequestParam String q) {
    return memoryChatClient.prompt()
            .user(q)
            .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, conversationId))
            .call()
            .content();
}
```

```text
conversationId=user-1  → [user:"내 이름은 민수야"] → [ai:"반갑습니다 민수님!"] → 저장
conversationId=user-1  → [user:"내 이름 뭐였지?"]  → 이력 주입 → "민수님입니다"
conversationId=user-2  → [user:"내 이름 뭐였지?"]  → 별도 이력 → 모름
```

> **버전 안내:** Spring AI 1.0.0 GA에서 `MessageWindowChatMemory`는 `ChatMemoryRepository`를 **빌더에 명시적으로 주입**합니다(`MessageWindowChatMemory.builder().chatMemoryRepository(repo).build()`). 마일스톤 버전의 `MessageWindowChatMemory.builder().maxMessages(...)` 단독 사용 방식과 다르므로 1.0.x 문서를 따르십시오.

**흔한 실수와 해결법**
- **실수:** `conversationId` 파라미터를 빼먹어 모든 사용자가 한 이력을 공유. → **해결:** `a.param(ChatMemory.CONVERSATION_ID, conversationId)`를 **모든 메모리 호출에** 넣으십시오.
- **실수:** `InMemoryChatMemoryRepository`로 운영 배포 후 재시작 시 이력 전부 손실. → **해결:** 운영에서는 `JdbcChatMemoryRepository` 또는 Redis 기반 저장소로 교체하십시오.

---

### 3.10 Spring AI RAG: `VectorStore`·`TokenTextSplitter`·`QuestionAnswerAdvisor`

Spring AI도 10주차와 **동일한 7단계**를 따릅니다. `Document` → `TokenTextSplitter` → `EmbeddingModel` → `VectorStore` → `QuestionAnswerAdvisor` 순서입니다.

```text
사내 문서 .txt/.md (ClassPathResource)
   │ TextReader.get()  → List<Document> (metadata: source)
   ▼
TokenTextSplitter.apply(docs)  → 청크 List<Document>
   │ EmbeddingModel (text-embedding-3-small) 가 자동 호출
   ▼
SimpleVectorStore.add(chunks)  (인메모리 벡터 저장, 애플리케이션 수명 동안 유지)
   │
   ▼ 질문 수신
QuestionAnswerAdvisor.builder(vectorStore).build()
   │ 질문 임베딩 → Top-k 유사 문서 검색 → 프롬프트에 context로 주입
   ▼
ChatClient.prompt().user(q).advisors(qaAdvisor).call().content()
```

```java
@Configuration
public class RagConfig {
    @Bean
    public VectorStore vectorStore(EmbeddingModel embeddingModel) {
        return SimpleVectorStore.builder(embeddingModel).build();  // 수동 생성 시
        // 또는 application.yml의 spring.ai.vectorstore.simple.enabled=true 로 자동 구성된 VectorStore 빈 주입
    }
}
```

```java
@Component
public class DocumentIngestor {
    private final VectorStore vectorStore;
    private final TokenTextSplitter splitter =
            new TokenTextSplitter(300, 50, 5, 10000, true);
    // (chunkSize, minChunkSizeChars, minChunkLengthToEmbed, maxNumChunks, keepSeparator)

    public DocumentIngestor(VectorStore vectorStore) { this.vectorStore = vectorStore; }

    public int ingest(Resource resource, String sourceName) {
        TextReader reader = new TextReader(resource);
        reader.getCustomMetadata().put("source", sourceName);
        List<Document> chunks = splitter.apply(reader.get());
        vectorStore.add(chunks);
        return chunks.size();
    }
}
```

```java
@RestController
@RequestMapping("/api/rag")
public class RagController {
    private final ChatClient chatClient;
    private final VectorStore vectorStore;

    public RagController(ChatClient chatClient, VectorStore vectorStore) {
        this.chatClient = chatClient;
        this.vectorStore = vectorStore;
    }

    @GetMapping
    public String ask(@RequestParam String q) {
        var advisor = QuestionAnswerAdvisor.builder(vectorStore)
                .searchRequest(SearchRequest.builder()
                        .topK(4)
                        .similarityThreshold(0.35)
                        .build())
                .build();
        return chatClient.prompt()
                .user(q)
                .advisors(advisor)
                .call()
                .content();
    }
}
```

> **버전 안내:** Spring AI 1.0.0 GA에서 `QuestionAnswerAdvisor`의 패키지는 **`org.springframework.ai.chat.client.advisor.vectorstore.QuestionAnswerAdvisor`**입니다. 1.0.0-M*에서는 `org.springframework.ai.chat.client.advisor.QuestionAnswerAdvisor`였으므로 import 오류 시 versions를 확인하십시오. `SearchRequest`는 `org.springframework.ai.vectorstore.SearchRequest`입니다.

**흔한 실수와 해결법**
- **실수:** `VectorStore`가 비어 있는데 `QuestionAnswerAdvisor`만 붙여 답을 기대. → **해결:** 애플리케이션 시작 시 `CommandLineRunner`로 문서를 ingest 했는지 로그로 확인하십시오.
- **실수:** `SimpleVectorStore`를 재시작 후에도 유지된다고 오해. → **해결:** **인메모리**입니다. 영구 저장이 필요하면 Chroma/PGVector/Qdrant starter로 교체하십시오.

---

### 3.11 비용·보안 고려사항과 웹 연동 아키텍처

| 영역 | 체크리스트 |
|---|---|
| **API 키** | `${OPENAI_API_KEY}` 환경 변수, 코드·Git·프론트엔드에 절대 노출 금지 |
| **비용 통제** | `temperature` 고정, `maxTokens` 상한, `topK` 제한, 스트리밍 시 usage 로그, 사용자별 호출 횟수 제한(RateLimiter) |
| **프롬프트 인젝션** | 사용자 입력을 `system`과 분리(`user()`로만 주입), 문서 출처 신뢰도 구분, 도구 권한 최소화 |
| **데이터 권한** | RAG 문서에 부서 메타데이터를 붙이고 `SearchRequest.filterExpression(...)`으로 필터링 |
| **로깅** | 개인정보·API 키 마스킹, `ChatResponse.getMetadata().getUsage()` 수집 |
| **타임아웃** | `spring.ai.openai.chat.options` 및 HTTP client timeout 설정으로 장애 전파 방지 |

```text
 [브라우저 index.html / Vue]
      │ fetch POST /api/chat/stream  (SSE)
      ▼
 [Spring Boot 3.5 + Spring AI 1.0.x]
   ChatClient
    ├─ MessageChatMemoryAdvisor  ← ChatMemory(conversationId)
    └─ QuestionAnswerAdvisor     ← SimpleVectorStore(Top-k)
      │
      ▼ OpenAI API (gpt-4o-mini + text-embedding-3-small)
```

---

## 4. 실습 가이드 (단계별 따라하기)

### 4.1 공통 환경 준비

**Python 실습(D51~D52)**

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` (11주차 Python):

```text
openai>=1.60
python-dotenv>=1.0
langchain>=0.3
langchain-core>=0.3
langchain-openai>=0.2
langchain-community>=0.3
langchain-classic>=1.0
langchain-text-splitters>=0.3
langchain-chroma>=0.2
chromadb>=0.5
pypdf>=5.0
reportlab>=4.2
sentence-transformers>=3.2
ragas>=0.2
datasets>=2.20
pandas>=2.2
fastapi>=0.115
uvicorn>=0.32
streamlit>=1.40
```

**Java 실습(D53~D55):** JDK 17+, Maven 3.9+, IntelliJ IDEA 또는 VS Code, `OPENAI_API_KEY` 환경 변수.

---

### 실습 1: `MultiQueryRetriever` 전후 비교 (D51, 4시간)

**목표:** 모호한 한국어 질문에 대해 단일 검색 vs multi-query 검색의 **재현율·답변 품질 차이**를 실측한다.

**1단계 — `.env`와 `.gitignore` 확인**
```text
OPENAI_API_KEY=sk-proj-...
```
`.gitignore`에 `.env`, `chroma_db/`, `__pycache__/` 포함.

**2단계 — `multiquery_compare.py` 작성 (완성 코드)**
```python
"""D51: 단일 검색 vs MultiQueryRetriever 전후 비교"""
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")
emb = OpenAIEmbeddings(model="text-embedding-3-small", api_key=API_KEY)
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=API_KEY)

# 테스트용 사내 문서 (직접 생성해 인덱싱)
DOCS = [
    Document(page_content="제1조 연차: 입사 1년 차에는 12일의 연차가 부여되며 매년 1일씩 증가해 최대 25일입니다.",
             metadata={"file_name": "인사규정.md", "page": 0}),
    Document(page_content="제2조 병가: 질병·부상 시 연간 10일 이내 병가를 신청할 수 있으며 3일 초과 시 진단서가 필요합니다.",
             metadata={"file_name": "인사규정.md", "page": 0}),
    Document(page_content="제5조 휴가 중복: 연차와 병가는 별도로 산정되며 동시 사용은 결재 시 협의합니다.",
             metadata={"file_name": "인사규정.md", "page": 1}),
    Document(page_content="경비지침: 출장 교통비는 실비 정산하며 숙박비는 1박 12만원 한도입니다.",
             metadata={"file_name": "경비지침.txt", "page": None}),
]
chunks = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50).split_documents(DOCS)
db = Chroma.from_documents(chunks, emb)
base_retriever = db.as_retriever(search_kwargs={"k": 3})

try:
    from langchain_classic.retrievers.multi_query import MultiQueryRetriever
except ImportError:
    from langchain.retrievers.multi_query import MultiQueryRetriever

rewrite_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=API_KEY)
mq = MultiQueryRetriever.from_llm(retriever=base_retriever, llm=rewrite_llm)

prompt = ChatPromptTemplate.from_messages([
    ("system", "오직 <context>에 있는 내용만 근거로 한국어로 답한다. 없으면 '모른다'고 답한다."),
    ("human", "<context>\n{context}\n</context>\n질문: {question}"),
])
def fmt(docs):
    return "\n\n".join(d.page_content for d in docs)

single_chain = RunnablePassthrough.assign(context=lambda x: fmt(base_retriever.invoke(x["question"]))) | prompt | llm | StrOutputParser()
multi_chain = RunnablePassthrough.assign(context=lambda x: fmt(mq.invoke(x["question"]))) | prompt | llm | StrOutputParser()

QUESTIONS = [
    "연차 쓰고 병가도 쓸 수 있나?",
    "아프면 휴가 어떻게 쓰는 거예요?",
    "쉬는 날이 몇 개 주어지나요?",
]
for q in QUESTIONS:
    single_docs = base_retriever.invoke(q)
    multi_docs = mq.invoke(q)
    print(f"\nQ: {q}")
    print("  [단일 검색]", [d.metadata["file_name"] for d in single_docs])
    print("  [Multi-Query]", [d.metadata["file_name"] for d in multi_docs])
    print("  [단일 답변]", single_chain.invoke({"question": q}).replace("\n", " "))
    print("  [Multi 답변]", multi_chain.invoke({"question": q}).replace("\n", " "))
```

**3단계 — 실행**
```bash
python multiquery_compare.py
```

**4단계 — 검증(기대 출력)**
- `"연차 쓰고 병가도 쓸 수 있나?"`에서 단일 검색은 `제1조 연차`만 잡고 `제5조 휴가 중복`을 놓치는 반면, Multi-Query는 **제5조 문서가 포함**되어 "별도 산정·결재 협의"까지 답함.
- 콘솔에 LLM이 생성한 **변형 질문 3개**가 로그로 출력됨(`MultiQueryRetriever` 기본 로깅).

**5단계 — 막힐 때 체크리스트**
- [ ] `ImportError: langchain.retrievers` → `pip install langchain-classic` 후 `try/except` 확인.
- [ ] 변형 질문이 5개 초과로 비용 ↑ → `MultiQueryRetriever`에 `prompt=` 직접 지정해 "정확히 3줄"로 제한.
- [ ] 답변이 둘 다 동일 → 질문을 더 모호하게 바꾸거나 문서를 10건 이상으로 늘려 비교.

---

### 실습 2: 사내 문서 질의응답 시스템 완성 + 20개 Q&A 평가 (D52, 4시간)

**목표:** 샘플 **인사규정·경비지침** 문서를 직접 파일로 생성하고, Multi-Query + 출처 반환 RAG 챗봇을 구축한 뒤 **Q&A 20개 테스트셋**으로 Ragas/규칙 기반 평가표를 작성한다.

**1단계 — 샘플 사내 문서 생성(`make_company_docs.py`, 완성 코드)**
```python
"""D52: 실습용 사내 인사규정·경비지침 텍스트/PDF 생성"""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

OUT = Path("samples")
OUT.mkdir(exist_ok=True)

(OUT / "인사규정.md").write_text("""# 사내 인사규정 (2026년 개정판)

## 제1조 근무시간
표준 근무시간은 평일 09:00~18:00이며 점심시간은 12:00~13:00입니다.
탄력근무제 적용 시 코어타임은 10:00~15:00입니다.

## 제2조 연차
입사 1년 차에는 12일의 연차가 부여됩니다. 2년 차부터 매년 1일씩 증가하여
최대 25일까지 부여됩니다. 연차는 사용 3일 전까지 결재를 신청해야 합니다.

## 제3조 병가
질병 또는 부상으로 결근이 불가피한 경우 연간 10일 이내로 병가를 신청할 수 있습니다.
3일을 초과하는 경우 진단서를 제출해야 합니다. 병가 유급 여부는 사규 별도 조항에 따릅니다.

## 제4조 경조사 휴가
결혼 시 5일, 부모·배우자 사망 시 5일, 자녀 출생 시 3일의 유급 휴가를 부여합니다.

## 제5조 퇴직
퇴직은 사직서 제출 후 30일 전에 통지해야 합니다.
""", encoding="utf-8")

(OUT / "경비지침.txt").write_text("""사내 경비지침 (2026년 개정판)

1. 출장 교통비: 실비 정산하며 1회 5만원 초과 시 사전 승인을 받아야 합니다.
2. 숙박비: 1박당 12만원 이내로 정산합니다.
3. 식비: 1일 3만원 한도로 정산합니다.
4. 영수증 제출: 지출일로부터 14일 이내에 제출해야 하며, 미제출 시 정산이 보류됩니다.
5. 자기계발비: 분기별 30만원 한도로 사전 신청 후 지원합니다.
6. 정산 처리 기간: 제출 완료 후 영업일 기준 5일 이내 입금됩니다.
""", encoding="utf-8")

(OUT / "환불정책.md").write_text("""# 고객 환불 정책

- 단순 변심 환불은 상품 수령일로부터 7일 이내 신청 가능합니다.
- 훼손된 상품은 환불이 제한될 수 있습니다.
- 환불 처리 기간은 영업일 기준 3일 이내입니다.
- 카드 결제 취소 반영은 카드사 사정에 따라 최대 5영업일이 추가 소요될 수 있습니다.
""", encoding="utf-8")

try:
    pdfmetrics.registerFont(TTFont("Malgun", r"C:\Windows\Fonts\malgun.ttf"))
    font = "Malgun"
except Exception:
    font = "Helvetica"
c = canvas.Canvas(str(OUT / "보안수칙.pdf"), pagesize=A4)
c.setFont(font, 14)
c.drawString(50, 800, "정보보안 수칙 (1페이지)")
c.setFont(font, 11)
for idx, line in enumerate([
    "1. API 키는 .env에 보관하며 Git에 커밋하지 않습니다.",
    "2. 고객 개인정보는 암호화하여 저장합니다.",
    "3. 접근 권한은 최소 권한 원칙을 적용합니다.",
]):
    c.drawString(50, 760 - idx * 26, line)
c.showPage()
c.setFont(font, 14)
c.drawString(50, 800, "정보보안 수칙 (2페이지)")
c.setFont(font, 11)
c.drawString(50, 760, "4. 비밀번호는 분기별 1회 이상 교체합니다.")
c.save()
print("샘플 문서 생성:", sorted(p.name for p in OUT.iterdir()))
```

**2단계 — `company_rag_app.py` 작성 (RAG 챗봇 + 출처 + 평가, 완성 코드)**
```python
"""D52: 사내 문서 Q&A 시스템 + Q&A 20개 테스트셋 평가"""
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableParallel, RunnableLambda
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")
PERSIST = "./company_chroma"
COLLECTION = "company-policy"

def load_company_docs() -> list:
    docs = []
    for path in sorted(Path("samples").iterdir()):
        loaded = PyPDFLoader(str(path)).load() if path.suffix == ".pdf" \
            else TextLoader(str(path), encoding="utf-8").load()
        for d in loaded:
            d.metadata["file_name"] = path.name
            d.metadata["source_type"] = path.suffix.lstrip(".")
        docs.extend(loaded)
    return docs

def build_or_load_db():
    emb = OpenAIEmbeddings(model="text-embedding-3-small", api_key=API_KEY)
    if not os.path.exists(PERSIST):
        chunks = RecursiveCharacterTextSplitter(
            chunk_size=500, chunk_overlap=100,
            separators=["\n\n", "\n", ". ", " ", ""],
        ).split_documents(load_company_docs())
        db = Chroma.from_documents(chunks, emb, persist_directory=PERSIST, collection_name=COLLECTION)
        print("인덱스 최초 구축:", db._collection.count(), "청크")
    else:
        db = Chroma(persist_directory=PERSIST, embedding_function=emb, collection_name=COLLECTION)
        print("기존 인덱스 로드:", db._collection.count(), "청크")
    return db

def format_docs(docs) -> str:
    out = []
    for i, d in enumerate(docs, 1):
        page = d.metadata.get("page")
        label = d.metadata.get("file_name", "unknown")
        if page is not None:
            label += f" p.{int(page) + 1}"
        out.append(f"[문서 {i} | {label}]\n{d.page_content}")
    return "\n\n".join(out)

def build_chain():
    db = build_or_load_db()
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=API_KEY)
    try:
        from langchain_classic.retrievers.multi_query import MultiQueryRetriever
    except ImportError:
        from langchain.retrievers.multi_query import MultiQueryRetriever
    rewriter = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=API_KEY)
    retriever = MultiQueryRetriever.from_llm(
        retriever=db.as_retriever(search_type="mmr", search_kwargs={"k": 4, "fetch_k": 16, "lambda_mult": 0.4}),
        llm=rewriter,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", "너는 사내 규정 Q&A 어시스턴트다.\n"
                   "1. 오직 <context>의 내용만 답변 근거로 사용한다.\n"
                   "2. 각 근거 뒤에 [출처: 파일명 p.N]을 표기한다.\n"
                   "3. <context>에 없으면 '제공된 사내 문서에서 확인할 수 없습니다.'라고만 답한다."),
        ("human", "<context>\n{context}\n</context>\n질문: {question}"),
    ])
    retrieved = RunnablePassthrough.assign(docs=retriever)
    answer = RunnablePassthrough.assign(context=lambda x: format_docs(x["docs"])) | prompt | llm | StrOutputParser()
    sources = RunnableLambda(lambda x: sorted({d.metadata.get("file_name") for d in x["docs"]}))
    return retrieved | RunnableParallel(answer=answer, sources=sources)

if __name__ == "__main__":
    chain = build_chain()
    while True:
        q = input("\n질문 (exit 종료): ").strip()
        if q.lower() == "exit":
            break
        res = chain.invoke({"question": q})
        print("A:", res["answer"])
        print("참조 문서:", res["sources"])
```

**3단계 — Q&A 20개 테스트셋 생성(`qa_testset.json`)**
```python
# make_testset.py — 정답 근거까지 포함한 20건
import json
QA = [
    ("표준 근무시간은 몇 시부터 몇 시까지인가요?", "09:00~18:00", "인사규정.md"),
    ("점심시간은 몇 시인가요?", "12:00~13:00", "인사규정.md"),
    ("탄력근무제 코어타임은?", "10:00~15:00", "인사규정.md"),
    ("1년 차 연차는 몇 일인가요?", "12일", "인사규정.md"),
    ("연차는 최대 몇 일까지 늘어나나요?", "25일", "인사규정.md"),
    ("연차는 며칠 전에 신청해야 하나요?", "3일 전", "인사규정.md"),
    ("병가는 연간 몇 일까지 신청할 수 있나요?", "10일", "인사규정.md"),
    ("병가 3일 초과 시 필요한 서류는?", "진단서", "인사규정.md"),
    ("결혼 시 경조사 휴가는 몇 일인가요?", "5일", "인사규정.md"),
    ("자녀 출생 시 휴가는 몇 일인가요?", "3일", "인사규정.md"),
    ("퇴직 통지는 몇 일 전에 해야 하나요?", "30일", "인사규정.md"),
    ("출장 교통비 사전 승인 기준 금액은?", "5만원 초과", "경비지침.txt"),
    ("숙박비 1박 한도는 얼마인가요?", "12만원", "경비지침.txt"),
    ("식비 1일 한도는 얼마인가요?", "3만원", "경비지침.txt"),
    ("영수증은 며칠 이내에 제출해야 하나요?", "14일", "경비지침.txt"),
    ("자기계발비는 분기별 얼마인가요?", "30만원", "경비지침.txt"),
    ("경비 정산 입금은 영업일 기준 며칠인가요?", "5일", "경비지침.txt"),
    ("단순 변심 환불 신청 기한은 수령일로부터 며칠인가요?", "7일", "환불정책.md"),
    ("환불 처리 기간은 영업일 기준 몇 일인가요?", "3일", "환불정책.md"),
    ("비밀번호 교체 주기는 어떻게 되나요?", "분기별 1회 이상", "보안수칙.pdf"),
]
with open("qa_testset.json", "w", encoding="utf-8") as f:
    json.dump([{"question": q, "ground_truth": a, "expected_source": s} for q, a, s in QA],
              f, ensure_ascii=False, indent=2)
print("테스트셋", len(QA), "건 생성")
```

**4단계 — 평가 스크립트(`evaluate_rag.py`, Ragas + 규칙 기반 병행)**
```python
"""D52: 20개 Q&A 테스트셋으로 Ragas 지표 + 규칙 기반 정답/출처 적중률 계산"""
import csv
import json
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision, context_recall
from company_rag_app import build_chain

chain = build_chain()
testset = json.load(open("qa_testset.json", encoding="utf-8"))

rows = []
for item in testset:
    res = chain.invoke({"question": item["question"]})
    answer = res["answer"]
    hit = item["ground_truth"] in answer
    src_hit = item["expected_source"] in str(res["sources"]) or item["expected_source"] in answer
    rows.append({
        "question": item["question"],
        "ground_truth": item["ground_truth"],
        "answer": answer,
        "contexts": res["sources"],        # 실제로는 검색된 Document.page_content 리스트 권장
        "answer_hit": hit,
        "source_hit": src_hit,
    })

with open("evaluation_report.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

print("규칙 기반 정답 포함률:", sum(r["answer_hit"] for r in rows), "/", len(rows))
print("출처 적중률          :", sum(r["source_hit"] for r in rows), "/", len(rows))

# Ragas (LLM-as-a-Judge). Ragas 0.3+/1.x는 llm/embeddings 명시 필요 → 버전 주석 참고
try:
    ds = Dataset.from_dict({
        "question": [r["question"] for r in rows],
        "answer": [r["answer"] for r in rows],
        "contexts": [r["contexts"] for r in rows],
        "ground_truth": [r["ground_truth"] for r in rows],
    })
    result = evaluate(ds, metrics=[faithfulness, answer_relevancy, context_precision, context_recall])
    print(result)
    result.to_pandas().to_csv("ragas_eval.csv", index=False, encoding="utf-8-sig")
except Exception as e:
    print("Ragas 평가 건너뜀(버전/키 확인 필요):", e)
```

**5단계 — 실행 및 검증**
```bash
python make_company_docs.py
python make_testset.py
python company_rag_app.py     # 대화형 확인
python evaluate_rag.py        # evaluation_report.csv, ragas_eval.csv 생성
```
- 20건 중 **정답 포함률 18/20 이상, 출처 적중률 18/20 이상**을 목표로 삼고, 실패 케이스를 `evaluation_report.csv`에서 골라 **실패 패턴 분석표(3.4절)**와 매핑해 원인을 기록합니다.

**6단계 — 막힐 때 체크리스트**
- [ ] Ragas `ImportError` / `LLM is required` → `pip show ragas` 확인 후 0.3+의 경우 `LangchainLLMWrapper(ChatOpenAI(...))`, `LangchainEmbeddingsWrapper(OpenAIEmbeddings(...))`를 `evaluate(..., llm=..., embeddings=...)`로 전달.
- [ ] 평가 비용이 너무 많이 나옴 → Ragas는 20건 × 4지표도 수십 회 LLM 호출입니다. `faithfulness`, `context_recall` 2개 지표부터 시작.
- [ ] 문서 수정 후에도 예전 답이 나옴 → `company_chroma/` 폴더를 삭제하고 재인덱싱.

---

### 실습 3: Spring Boot + `/api/chat` + SSE 스트리밍 (D53, 4시간)

**목표:** Maven으로 Spring AI 1.0.x 프로젝트를 만들고 동기 채팅과 SSE 스트리밍 엔드포인트를 구현·검증한다.

**1단계 — 프로젝트 생성**
```bash
mvn archetype:generate -DgroupId=com.skala -DartifactId=ai-chat-service ^
  -DarchetypeArtifactId=maven-archetype-quickstart -DinteractiveMode=false
cd ai-chat-service
```
`pom.xml`은 **3.5절 코드로 전체 교체**, `src/main/resources/application.yml`은 **3.5절 YAML로 생성**.

**2단계 — 메인 애플리케이션**
```java
// src/main/java/com/skala/aichat/AiChatApplication.java
package com.skala.aichat;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class AiChatApplication {
    public static void main(String[] args) {
        SpringApplication.run(AiChatApplication.class, args);
    }
}
```

**3단계 — `ChatClient` 빈 설정**
```java
// src/main/java/com/skala/aichat/config/AiConfig.java
package com.skala.aichat.config;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class AiConfig {
    @Bean
    public ChatClient chatClient(ChatClient.Builder builder) {
        return builder
                .defaultSystem("너는 SKALA 생성형 AI 과정의 친절한 한국어 강사다. 답변은 3문장 이내로 한다.")
                .build();
    }
}
```

**4단계 — `/api/chat` + SSE 컨트롤러**
```java
// src/main/java/com/skala/aichat/controller/ChatController.java
package com.skala.aichat.controller;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;

@RestController
@RequestMapping("/api")
public class ChatController {
    private final ChatClient chatClient;

    public ChatController(ChatClient chatClient) {
        this.chatClient = chatClient;
    }

    @GetMapping("/chat")
    public String chat(@RequestParam String q) {
        return chatClient.prompt().user(q).call().content();
    }

    @GetMapping(value = "/chat/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<String> stream(@RequestParam String q) {
        return chatClient.prompt().user(q).stream().content();
    }
}
```

**5단계 — 실행·검증**
```powershell
$env:OPENAI_API_KEY="sk-proj-..."
mvn spring-boot:run
```
새 터미널에서:
```bash
curl "http://localhost:8080/api/chat?q=Transformer를+한+문장으로+설명해줘"
curl -N "http://localhost:8080/api/chat/stream?q=NLP+발전+흐름을+설명해줘"
```
- `/api/chat`은 3문장 이내의 한국어 문자열 JSON/텍스트 응답.
- `/api/chat/stream`은 `data: ...` SSE 청크가 **조금씩 연속** 출력됨.

**6단계 — 막힐 때 체크리스트**
- [ ] `Could not resolve dependency: spring-ai-starter-model-openai` → BOM 버전 `1.0.0` 및 Maven Central 접속 확인, `mvn -U`로 메타데이터 갱신.
- [ ] `api-key` null → `$env:OPENAI_API_KEY`를 **같은 PowerShell 세션**에서 설정했는지 확인.
- [ ] 스트리밍이 한 번에 나옴 → `produces = MediaType.TEXT_EVENT_STREAM_VALUE`와 `curl -N` 확인.
- [ ] `ChatClient.Builder` 빈 없음 → `spring-ai-starter-model-openai`가 정상 추가됐는지, `@SpringBootApplication` 패키지 스캔 범위 확인.

---

### 실습 4: 대화 메모리 + Record DTO 요약 API (D54, 4시간)

**목표:** `conversationId`별 다중 턴 대화 API와 `record` DTO 기반 구조화 요약 API를 **완성 가능한 전체 코드**로 구현한다.

**1단계 — `MemoryConfig.java` (메모리 빈 3종)**
```java
// src/main/java/com/skala/aichat/config/MemoryConfig.java
package com.skala.aichat.config;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.ai.chat.memory.ChatMemoryRepository;
import org.springframework.ai.chat.memory.InMemoryChatMemoryRepository;
import org.springframework.ai.chat.memory.MessageWindowChatMemory;
import org.springframework.ai.chat.client.advisor.MessageChatMemoryAdvisor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class MemoryConfig {
    @Bean
    public ChatMemoryRepository chatMemoryRepository() {
        return new InMemoryChatMemoryRepository();
    }

    @Bean
    public ChatMemory chatMemory(ChatMemoryRepository repository) {
        return MessageWindowChatMemory.builder()
                .chatMemoryRepository(repository)
                .maxMessages(20)
                .build();
    }

    @Bean
    public ChatClient memoryChatClient(ChatClient.Builder builder, ChatMemory chatMemory) {
        return builder
                .defaultSystem("너는 이전 대화를 기억하는 친절한 상담원이다. 한국어로 간결히 답한다.")
                .defaultAdvisors(MessageChatMemoryAdvisor.builder(chatMemory).build())
                .build();
    }
}
```

**2단계 — `ConversationController.java`**
```java
// src/main/java/com/skala/aichat/controller/ConversationController.java
package com.skala.aichat.controller;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;

@RestController
@RequestMapping("/api/conversation")
public class ConversationController {
    private final ChatClient chatClient;

    public ConversationController(ChatClient memoryChatClient) {
        this.chatClient = memoryChatClient;
    }

    @GetMapping
    public String chat(@RequestParam String conversationId, @RequestParam String q) {
        return chatClient.prompt()
                .user(q)
                .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, conversationId))
                .call()
                .content();
    }

    @GetMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<String> stream(@RequestParam String conversationId, @RequestParam String q) {
        return chatClient.prompt()
                .user(q)
                .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, conversationId))
                .stream()
                .content();
    }
}
```

**3단계 — `SummaryController.java` (Java Record 구조화 출력)**
```java
// src/main/java/com/skala/aichat/controller/SummaryController.java
package com.skala.aichat.controller;

import com.fasterxml.jackson.annotation.JsonPropertyDescription;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.web.bind.annotation.*;
import java.util.List;

@RestController
@RequestMapping("/api/summary")
public class SummaryController {
    public record DocumentSummary(
            @JsonPropertyDescription("한국어 2~3문장 요약")
            String summary,
            @JsonPropertyDescription("positive, neutral, negative 중 하나")
            String sentiment,
            @JsonPropertyDescription("핵심 키워드 3~5개")
            List<String> keywords
    ) {}

    private final ChatClient chatClient;

    public SummaryController(ChatClient chatClient) {
        this.chatClient = chatClient;
    }

    @PostMapping
    public DocumentSummary summarize(@RequestBody SummarizeRequest request) {
        return chatClient.prompt()
                .system("너는 문서 요약기다. sentiment는 positive/neutral/negative만 사용하고 "
                        + "keywords는 3~5개로 제한한다.")
                .user("다음 문서를 요약하라:\n" + request.text())
                .call()
                .entity(DocumentSummary.class);
    }

    public record SummarizeRequest(String text) {}
}
```

**4단계 — 검증 curl**
```bash
curl "http://localhost:8080/api/conversation?conversationId=u1&q=내+이름은+민수야"
curl "http://localhost:8080/api/conversation?conversationId=u1&q=내+이름+뭐였지"
curl "http://localhost:8080/api/conversation?conversationId=u2&q=내+이름+뭐였지"
curl -X POST http://localhost:8080/api/summary -H "Content-Type: application/json" ^
  -d "{\"text\":\"SKALA가 AI 개발자 과정을 신설해 수료생 만족도가 높았다.\"}"
```

**5단계 — 기대 출력**
- `u1` 두 번째 호출 → `"민수님입니다..."`, `u2` → 모른다고 답함(**세션 격리**).
- `/api/summary` → `{"summary":"...","sentiment":"positive","keywords":["SKALA","AI 개발자 과정","만족도"]}` 형태의 **JSON DTO**.

**6단계 — 막힐 때 체크리스트**
- [ ] `MessageWindowChatMemory.builder().chatMemoryRepository(...)` 컴파일 오류 → Spring AI **1.0.x GA**인지, `ChatMemoryRepository` 빈이 등록됐는지 확인.
- [ ] `.entity()`가 `null` 반환 → `record`에 `@JsonPropertyDescription` 추가, `temperature=0` 지정, 응답 로그 확인.
- [ ] `conversationId`가 같은데 이력이 안 붙음 → `AiConfig.chatClient`가 아니라 **`memoryChatClient`**를 주입했는지 확인.

---

### 실습 5: Spring AI 웹 서비스 연동 — RAG + 메모리 + SSE + HTML/Vue (D55, 4시간)

**목표:** `SimpleVectorStore`에 사내/상품 문서를 적재하고 `QuestionAnswerAdvisor` + `MessageChatMemoryAdvisor` + SSE를 결합한 챗봇 API와 **fetch 스트리밍 프론트엔드**를 연동해 시연한다.

**1단계 — 문서 리소스와 적재기**
`src/main/resources/docs/company-policy.txt`에 인사·경비·환불 요약을 저장한 뒤:

```java
// src/main/java/com/skala/aichat/config/RagConfig.java
package com.skala.aichat.config;

import org.springframework.ai.document.Document;
import org.springframework.ai.reader.TextReader;
import org.springframework.ai.transformer.splitter.TokenTextSplitter;
import org.springframework.ai.vectorstore.SearchRequest;
import org.springframework.ai.vectorstore.SimpleVectorStore;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.Resource;
import java.util.List;

@Configuration
public class RagConfig {
    @Value("classpath:docs/company-policy.txt")
    private Resource policy;

    @Bean
    public VectorStore vectorStore(org.springframework.ai.embedding.EmbeddingModel embeddingModel) {
        return SimpleVectorStore.builder(embeddingModel).build();
    }

    @Bean
    public CommandLineRunner ingestCompanyDocs(VectorStore vectorStore) {
        return args -> {
            TextReader reader = new TextReader(policy);
            reader.getCustomMetadata().put("source", "company-policy.txt");
            TokenTextSplitter splitter = new TokenTextSplitter(300, 50, 5, 10000, true);
            List<Document> chunks = splitter.apply(reader.get());
            vectorStore.add(chunks);
            System.out.println("RAG 문서 적재 완료: " + chunks.size() + " 청크");
        };
    }
}
```

> `application.yml`의 `spring.ai.vectorstore.simple.enabled=true`로 `VectorStore` 빈이 **자동 구성**되는 경우 위 `vectorStore` `@Bean`은 중복이므로 **둘 중 하나만** 두십시오. 자동 구성 빈을 그대로 주입받는 것이 가장 간단합니다.

**2단계 — RAG + 메모리 + SSE 컨트롤러**
```java
// src/main/java/com/skala/aichat/controller/RagChatController.java
package com.skala.aichat.controller;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.client.advisor.vectorstore.QuestionAnswerAdvisor;
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.ai.vectorstore.SearchRequest;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;

@RestController
@RequestMapping("/api/rag-chat")
public class RagChatController {
    private final ChatClient chatClient;
    private final VectorStore vectorStore;

    public RagChatController(ChatClient memoryChatClient, VectorStore vectorStore) {
        this.chatClient = memoryChatClient;
        this.vectorStore = vectorStore;
    }

    @GetMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<String> stream(@RequestParam String conversationId, @RequestParam String q) {
        var qaAdvisor = QuestionAnswerAdvisor.builder(vectorStore)
                .searchRequest(SearchRequest.builder().topK(4).similarityThreshold(0.35).build())
                .build();
        return chatClient.prompt()
                .system("오직 검색된 사내 문서만 근거로 답하고, 없으면 '문서에서 확인할 수 없습니다'라고 답한다.")
                .user(q)
                .advisors(
                        a -> a.param(ChatMemory.CONVERSATION_ID, conversationId),
                        qaAdvisor
                )
                .stream()
                .content();
    }
}
```

**3단계 — `src/main/resources/static/index.html` (Vue 3 + fetch SSE)**
```html
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <title>SKALA 사내 문서 챗봇</title>
  <script src="https://unpkg.com/vue@3/dist/vue.global.prod.js"></script>
  <style>
    body { font-family: "Malgun Gothic", sans-serif; max-width: 760px; margin: 30px auto; }
    .msg { padding: 10px 14px; margin: 8px 0; border-radius: 10px; white-space: pre-wrap; }
    .user { background: #e8f0fe; text-align: right; }
    .bot  { background: #f4f4f6; }
    input, button { padding: 9px; font-size: 15px; }
  </style>
</head>
<body>
<div id="app">
  <h2>📄 사내 문서 챗봇 (Spring AI RAG + SSE)</h2>
  <label>conversationId: <input v-model="conversationId" /></label>
  <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.role">
    <b>{{ m.role === 'user' ? '나' : '봇' }}</b>: {{ m.text }}
  </div>
  <form @submit.prevent="send">
    <input v-model="question" placeholder="인사·경비·환불 규정을 물어보세요" style="width: 78%" />
    <button type="submit" :disabled="loading">{{ loading ? '생성 중...' : '전송' }}</button>
  </form>
</div>
<script>
const { createApp, ref } = Vue;
createApp({
  setup() {
    const conversationId = ref('web-user-1');
    const question = ref('');
    const messages = ref([]);
    const loading = ref(false);

    async function send() {
      const q = question.value.trim();
      if (!q || loading.value) return;
      messages.value.push({ role: 'user', text: q });
      question.value = '';
      const botMsg = { role: 'bot', text: '' };
      messages.value.push(botMsg);
      loading.value = true;
      try {
        const url = `/api/rag-chat/stream?conversationId=${encodeURIComponent(conversationId.value)}&q=${encodeURIComponent(q)}`;
        const res = await fetch(url);
        const reader = res.body.getReader();
        const decoder = new TextDecoder('utf-8');
        let buffer = '';
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          // SSE 프레임은 "data: ...\n\n" 형태
          const frames = buffer.split('\n\n');
          buffer = frames.pop();
          for (const frame of frames) {
            for (const line of frame.split('\n')) {
              if (line.startsWith('data:')) {
                botMsg.text += line.slice(5).trimStart();
              }
            }
          }
        }
      } catch (e) {
        botMsg.text += '\n[오류] ' + e.message;
      } finally {
        loading.value = false;
      }
    }
    return { conversationId, question, messages, loading, send };
  }
}).mount('#app');
</script>
</body>
</html>
```

**4단계 — 실행·시연**
```powershell
$env:OPENAI_API_KEY="sk-proj-..."
mvn spring-boot:run
```
브라우저 `http://localhost:8080` 접속 → `"1년 차 연차는 몇 일인가요?"` → `"그럼 3년 차는요?"` 순서로 입력해 **토큰이 실시간으로 찍히고, 이전 대화 문맥이 유지**되는지 확인.

**5단계 — 검증 체크**
- [ ] 시작 로그에 `RAG 문서 적재 완료: N 청크` 출력.
- [ ] SSE 스트리밍이 글자 단위로 화면에 누적됨.
- [ ] `conversationId`를 바꾸면 이전 대화가 보이지 않음.

**6단계 — 막힐 때 체크리스트**
- [ ] `VectorStore` 빈 중복(`NoUniqueBeanDefinitionException`) → `SimpleVectorStore` 자동 구성 vs 수동 `@Bean` **하나만** 유지.
- [ ] `advisors(a -> ..., qaAdvisor)` 컴파일 오류 → 1.0.x `ChatClient.AdvisorSpec`은 `advisors(Advisor...)`, `advisors(Consumer<AdvisorSpec>)`, `advisors(Advisor..., Consumer<AdvisorSpec>)` 오버로드를 제공합니다. 오류 시 `.advisors(MessageChatMemoryAdvisor.builder(chatMemory).build(), qaAdvisor)` 후 별도 `.advisors(a -> a.param(...))`로 두 번 호출해도 동일합니다.
- [ ] 프론트에 텍스트가 안 붙음 → 브라우저 개발자 도구 Network에서 `data:` 프레임 형태와 `Content-Type: text/event-stream` 확인.
- [ ] RAG가 문서를 못 찾음 → `similarityThreshold`를 `0.2`로 낮추거나 `topK`를 6으로 올려 테스트.

---

## 5. 미니 프로젝트 / 종합 과제

### 과제명: **Spring AI 기반 사내 지식 챗봇 API + 스트리밍 웹 UI**

**목표:** Python으로 검증한 RAG 품질을 **Spring Boot 3.5 + Spring AI 1.0.x GA** 백엔드로 이전해, 대화 메모리·구조화 요약·SSE 스트리밍·문서 근거 답변을 모두 제공하는 REST 서비스를 완성합니다.

### 필수 요구사항 (5개)

1. `spring-ai-bom(1.0.0)` + `spring-ai-starter-model-openai` + `application.yml`의 `${OPENAI_API_KEY}` 설정, `.gitignore`에 키 파일 제외.
2. `/api/chat`(동기)과 `/api/chat/stream`(SSE `Flux<String>`, `MediaType.TEXT_EVENT_STREAM_VALUE`) 엔드포인트 구현.
3. `ChatMemory` + `MessageWindowChatMemory` + `MessageChatMemoryAdvisor`로 `conversationId` 기반 **세션 격리 다중 턴 대화** 구현.
4. Java 17 `record` DTO + `.entity(...)`로 **구조화 문서 요약 API** 구현(`summary`, `sentiment`, `keywords`).
5. `TextReader`·`TokenTextSplitter`·`SimpleVectorStore`·`QuestionAnswerAdvisor`로 사내 문서 RAG API 구현 + HTML/Vue fetch 스트리밍 페이지 시연.

### 도전 요구사항 (2개)

1. `SearchRequest.filterExpression("source == '인사규정.md'")`로 **문서 출처별 필터 API**를 추가하고, 부서별 권한 시나리오를 시연할 것.
2. 4~5주차 쇼핑몰 API의 상품 데이터를 `Document`로 적재해 "재고·가격·배송" 질문에 답하는 **상품 RAG**를 추가하고, Python Ragas 평가표와 정확도를 비교할 것.

### 제출물

| 항목 | 내용 |
|---|---|
| GitHub 주소 | `week11-spring-ai-rag` 저장소(`src/`, `pom.xml`, `application.yml`, `README.md`, `.env.example`) |
| README 항목 | Java/Maven 버전, 환경 변수 주입 방법, 전체 API 명세(curl 예시), SSE 시연 방법, RAG 인덱싱 절차, 회고 |
| 시연 방법 | `mvn spring-boot:run` → `http://localhost:8080`에서 3턴 대화 + `/api/summary` JSON 응답 + RAG 근거 답변 캡처 |
| 제출 기한 | **D55 오후 17:00** |

### 평가표 (100점)

| 평가 항목 | 배점 | 채점 기준 |
|---|---|---|
| Spring AI 1.0.x 설정·보안 | 15 | BOM·starter 정확, `${OPENAI_API_KEY}`, `.env` 미커밋 |
| `/api/chat` + SSE 스트리밍 | 20 | `Flux<String>`, `TEXT_EVENT_STREAM_VALUE`, 실시간 확인 |
| 대화 메모리·세션 격리 | 20 | `MessageWindowChatMemory` + `conversationId` 분리 검증 |
| 구조화 출력(Record DTO) | 15 | `.entity(Record.class)`, `@JsonPropertyDescription`, JSON 검증 |
| RAG 파이프라인 | 20 | `TokenTextSplitter`·`SimpleVectorStore`·`QuestionAnswerAdvisor` 정상 동작 |
| 프론트 연동·문서화 | 10 | fetch SSE 파싱, README·curl 재현성 |
| **합계** | **100** | |

### 참고용 핵심 뼈대 코드 (시작 구조 — 정답 아님)

```java
// TODO 1: application.yml에 api-key: ${OPENAI_API_KEY} 설정
// TODO 2: AiConfig에서 ChatClient.Builder 주입 → ChatClient 빈
// TODO 3: MemoryConfig에서 ChatMemoryRepository + MessageWindowChatMemory + memoryChatClient
// TODO 4: RagChatController에서 QuestionAnswerAdvisor + ChatMemory.CONVERSATION_ID + Flux<String>
// TODO 5: static/index.html에서 fetch() reader로 "data: " 프레임 파싱

@RestController
@RequestMapping("/api/rag-chat")
public class RagChatController {
    // private final ChatClient memoryChatClient;
    // private final VectorStore vectorStore;
    // public Flux<String> stream(String conversationId, String q) { ... }
}
```

---

## 6. 복습 퀴즈 (10문항)

> **Q1.** `MultiQueryRetriever`가 주로 개선하는 지표는?  
> A. 응답 속도  B. 검색 재현율(context recall)  C. 토큰 단가  D. 모델 파라미터 수

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
질문을 여러 표현으로 바꿔 각각 검색한 뒤 합집합을 만들므로, **한 표현으로는 놓쳤던 정답 문서를 찾아낼 확률(recall)**이 올라갑니다. 대신 LLM 재작성 호출과 검색 횟수가 늘어 **지연·비용은 증가**합니다.

</details>

> **Q2.** Hybrid Search에서 RRF를 쓰는 이유는?  
> A. 벡터 차원을 줄이기 위해  
> B. 서로 스케일이 다른 Dense/BM25 점수를 **순위 기준**으로 안전하게 결합하기 위해  
> C. API 키를 암호화하기 위해  
> D. 토큰을 캐싱하기 위해

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
BM25 점수와 코사인 유사도는 분포·범위가 달라 직접 더하면 한쪽이 압도합니다. RRF는 `1/(k + rank)`로 **순위만** 결합하므로 스케일 보정이 필요 없고, 어느 한쪽에서라도 상위인 문서가 살아남습니다.

</details>

> **Q3.** Bi-Encoder와 Cross-Encoder의 차이로 옳은 것은?  
> A. Cross-Encoder는 문서 임베딩을 미리 계산해 저장한다  
> B. Bi-Encoder는 질문·문서를 함께 입력받아 정확도가 더 높다  
> C. Bi-Encoder로 1차 검색 후 Cross-Encoder로 Top-N을 재랭킹하는 것이 일반적이다  
> D. 둘 다 동일한 연산이다

<details><summary>정답 및 해설 보기</summary>

**정답: C**  
Bi-Encoder는 `Q`, `D`를 **각자 따로** 인코딩해 대량 사전 계산·고속 검색이 가능하고, Cross-Encoder는 `(Q, D)` **쌍을 함께 읽어** 상호작용을 반영하므로 정확하지만 느립니다. 따라서 "Bi-Encoder Top-20 → Cross-Encoder 재랭킹 → Top-4" 2단계가 실무 표준입니다.

</details>

> **Q4.** Ragas에서 검색이 정답 근거를 **놓쳤을 때** 가장 직접적으로 낮아지는 지표는?  
> A. `faithfulness`  B. `context_recall`  C. `answer_relevancy`  D. `temperature`

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`context_recall`은 "정답에 필요한 근거가 검색된 컨텍스트에 **모두 포함됐는가**"를 재므로, 검색 누락 시 바로 떨어집니다. `faithfulness`는 **검색된 근거를 답변이 충실히 따랐는가**를 보는 생성 축 지표입니다.

</details>

> **Q5.** Spring AI 1.0.x GA에서 OpenAI 모델 의존성의 올바른 artifact는?  
> A. `spring-ai-openai-spring-boot-starter`  
> B. `spring-ai-starter-model-openai`  
> C. `spring-boot-starter-openai`  
> D. `langchain-spring`

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
1.0.0 GA에서 `org.springframework.ai:spring-ai-starter-model-openai`가 공식 artifact이며, `org.springframework.ai:spring-ai-bom`으로 버전을 관리합니다. A는 1.0.0-M* 마일스톤 시절 이름입니다.

</details>

> **Q6.** SSE 스트리밍 엔드포인트 선언으로 옳은 것은?  
> A. `@GetMapping(value="/stream", produces=MediaType.TEXT_EVENT_STREAM_VALUE)` + `Flux<String>` 반환  
> B. `@PostMapping` + `String` 반환  
> C. `produces=MediaType.APPLICATION_JSON_VALUE` + `Flux<String>` 반환  
> D. `@GetMapping` + `void` 반환 후 `System.out.println`

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
`Flux<String>`을 `MediaType.TEXT_EVENT_STREAM_VALUE`로 반환하면 Spring이 `data: ...\n\n` SSE 프레임으로 토큰을 실시간 전송합니다. JSON으로 반환하면 스트림 전체가 완성된 뒤 한 번에 전달되어 실시간성이 사라집니다.

</details>

> **Q7.** `conversationId` 기반 대화 이력 관리에서 올바른 조합은?  
> A. `MessageWindowChatMemory` + `MessageChatMemoryAdvisor` + `.advisors(a -> a.param(ChatMemory.CONVERSATION_ID, conversationId))`  
> B. `PromptTemplate`만 사용  
> C. `SimpleVectorStore`에 대화 저장  
> D. `BeanOutputConverter`에 `conversationId` 전달

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
`MessageWindowChatMemory`가 최근 N개 메시지를 `ChatMemoryRepository`에 보관하고, `MessageChatMemoryAdvisor`가 요청 프롬프트에 끼워 넣습니다. `ChatMemory.CONVERSATION_ID` 파라미터로 **사용자/세션별 이력을 분리**합니다.

</details>

> **Q8.** Spring AI에서 Java `record` DTO를 바로 반환받는 메서드는?  
> A. `.call().content()` 후 `JSON.parse`  
> B. `.call().entity(MyRecord.class)`  
> C. `.stream().content()`  
> D. `.advisors(...)`

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`.entity(MyRecord.class)`는 JSON Schema 제약을 활용해 모델이 스키마에 맞춰 생성하도록 하고, 결과를 `record` 인스턴스로 역직렬화해 반환합니다. 스키마 문자열 자체가 필요할 때는 `BeanOutputConverter.getJsonSchema()`를 씁니다.

</details>

> **Q9.** `QuestionAnswerAdvisor`의 역할은?  
> A. 대화 이력을 요약한다  
> B. `VectorStore`에서 질문과 유사한 문서를 검색해 프롬프트 컨텍스트로 주입한다  
> C. API 키를 검증한다  
> D. SSE 프레임을 압축한다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`QuestionAnswerAdvisor`는 Spring AI의 RAG Advisor로, `VectorStore`에 `SearchRequest`(topK·similarityThreshold·filterExpression)를 보내 관련 `Document`를 가져와 **프롬프트에 자동으로 컨텍스트 추가**합니다.

</details>

> **Q10.** `SimpleVectorStore`에 대한 설명으로 옳은 것은?  
> A. 디스크에 자동 영구 저장되는 운영용 분산 DB다  
> B. 인메모리 벡터 저장소로, 애플리케이션 재시작 시 데이터가 사라진다  
> C. PostgreSQL 확장이다  
> D. 임베딩 모델 없이 동작한다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`SimpleVectorStore`는 학습·프로토타입용 **인메모리** VectorStore입니다. `EmbeddingModel`이 필요하고 재시작 시 인덱스가 초기화되므로, 매 시작 시 `CommandLineRunner`로 적재하거나 운영에서는 Chroma·PGVector·Qdrant 등으로 교체해야 합니다.

</details>

---

## 7. 다음 주 예고 및 추천 자료

### 다음 주 연결 포인트 (12주차: Tool Calling과 Agent 1)

지금까지의 RAG는 **"문서를 읽어 답하는"** 읽기 전용 패턴이었습니다. 12주차부터는 LLM이 **외부 함수를 호출해 실제 작업을 수행**합니다. D56에서 OpenAI SDK로 `tools`·`tool_calls`·`role: 'tool'` 5단계 흐름을 순수 구현하고, D57에서 **SQLite 주문 DB 조회 도구**를 만들어 자연어로 주문 상태·배송 지연·고객별 합계를 조회합니다. D58~D60에서는 `create_agent`와 **LangGraph `StateGraph`**로 상담 라우팅·HITL(사용자 승인) Agent까지 확장합니다. 이번 주 Spring AI에서 익힌 REST API 설계 감각은 이후 Agent API 서빙에 그대로 쓰입니다.

### 추천 공식 자료

| 자료 | 주소 | 활용 포인트 |
|---|---|---|
| Spring AI 공식 문서 | https://docs.spring.io/spring-ai/reference/ | 1.0.x GA `ChatClient`, Advisors, VectorStore |
| Spring AI RAG 튜토리얼 | https://docs.spring.io/spring-ai/reference/recipes/chat/rag.html | `TextReader`·`TokenTextSplitter`·`QuestionAnswerAdvisor` |
| Ragas 문서 | https://docs.ragas.io/ | 지표 정의·`evaluate`·버전별 LLM 주입 |
| LangChain Retrievers | https://python.langchain.com/docs/concepts/retrievers/ | `MultiQueryRetriever`, MMR, `as_retriever` |
| OpenAI Pricing | https://openai.com/api/pricing/ | 임베딩·채팅 단가 및 평가 비용 추정 |

### 주차 이동

- **이전 주차:** [10주차: LangChain 완성과 RAG·Vector DB 1](./10주차_LangChain_완성과_RAG_VectorDB_1.md)
- **다음 주차:** [12주차: Tool Calling과 Agent 1](./12주차_Tool_Calling과_Agent_1.md)
