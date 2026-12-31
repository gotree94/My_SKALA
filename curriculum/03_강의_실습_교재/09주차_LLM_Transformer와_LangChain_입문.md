# 9주차: LLM·Transformer와 LangChain 입문

> **소속 영역:** 생성형 AI (120시간 중 9주차 40시간)  
> **주차 시간:** 40시간 (오전 3h = 퀴즈 0.5h + 이론 2.5h / 오후 5h = 실습 4h + 리뷰·회고 1h)  
> **과목 배분:** LLM·Transformer 24시간 + LangChain 16시간 = **합계 40시간**  
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)

---

## 1. 학습 개요

이번 주는 생성형 AI 영역의 문을 여는 주입니다. 8주차까지 다룬 머신러닝·딥러닝의 개념(행렬 연산, 손실 함수, 역전파, 임베딩)을 토대로, **언어 모델이 어떻게 단어를 숫자로 바꾸고 다음 토큰을 예측하는지**를 내부 원리부터 손으로 계산해 보고, 그 결과물인 LLM을 **OpenAI API와 LangChain LCEL로 호출하는 개발자 역량**까지 연결합니다.

"API를 호출할 줄 아는 사람"과 "왜 이런 프롬프트·파라미터를 골라야 하는지 설명할 수 있는 사람"의 차이는 이번 주에 만들어집니다. 토큰 비용이 왜 한글에서 더 비싸게 느껴지는지, Attention이 왜 문맥을 보는지, 체인을 왜 `prompt | model | parser`로 조립하는지 직접 코드로 확인하겠습니다.

### 학습 목표

1. NLP 발전 흐름(Rule 기반 → 통계 → Word2Vec/RNN → Transformer → LLM)을 시대별 한계와 함께 설명할 수 있다.
2. BPE 토크나이저와 토큰 ID 변환 원리를 이해하고, 한글·영문 텍스트의 토큰 수 차이를 `tiktoken`으로 측정할 수 있다.
3. 임베딩 벡터와 코사인 유사도를 계산해 "의미적 유사도"를 수치로 표현할 수 있다.
4. Transformer의 Q·K·V Self-Attention 수식을 NumPy로 직접 구현하고, Multi-Head·Positional Encoding·Decoder-only 다음 토큰 예측 원리를 설명할 수 있다.
5. OpenAI 최신 SDK로 Chat Completions/Responses 호출, 스트리밍, 다중 턴 대화, temperature 실험, 토큰 비용 계산을 수행하고 `.env`로 API 키를 안전하게 관리할 수 있다.
6. LangChain **LCEL**(`prompt | model | parser`)로 요약·번역·감성분석 체인을 만들고, Pydantic 구조화 출력·`RunnableParallel`·세션별 대화 기록을 구현할 수 있다.

### 선수 지식

| 선수 지식 | 확인 포인트 | 대비 방법 |
|---|---|---|
| Python 3.11 문법 | f-string, 타입 힌트, 딕셔너리, 리스트 컴프리헨션 | 1~2주차 교재 복습 |
| NumPy 행렬 연산 | `@` 내적, `np.exp`, `axis=` 차원, 브로드캐스팅 | 3주차 데이터 분석 교재 |
| 딥러닝 기초 | 가중치, 활성화 함수, Softmax, 역전파 개념 | 8주차 `08주차_머신러닝과_딥러닝.md` |
| Git·가상환경 | `venv`, `pip`, `.gitignore` | 1주차·개발환경 설치 가이드 |
| HTTP/JSON 기초 | GET/POST, JSON 직렬화, 상태 코드 | 5~6주차 SW 기초 |

### 핵심 키워드

`Token` · `BPE` · `Embedding` · `Cosine Similarity` · `Self-Attention` · `Q/K/V` · `Scaled Dot-Product` · `Multi-Head` · `Positional Encoding` · `Decoder-only` · `Next Token Prediction` · `Chat Completions` · `Responses API` · `Streaming` · `Temperature` · `.env` · `Ollama` · `LCEL` · `ChatPromptTemplate` · `StrOutputParser` · `with_structured_output` · `RunnableWithMessageHistory`

### 이번 주 최종 산출물

- **개인 저장소** `week09-llm-langchain`: 토큰화/임베딩 실험 노트북, NumPy Attention 구현 스크립트, OpenAI API 비용 계산기, LCEL 기반 **"AI 기술 뉴스 인사이트 어시스턴트"**(요약·번역·감성분석·구조화 키워드 추출·세션별 다중 턴 대화 + CLI).
- **학습 회고 문서** `retrospective.md`: "토큰 수와 비용", "Attention 직관", "LCEL 조립 감각" 3축 자기 평가.

---

## 2. 주차 시간표 (40시간)

하루 8시간 = **오전 3h(퀴즈 0.5h + 이론 2.5h)** + **오후 5h(실습 4h + 리뷰/회고 1h)** 입니다.

| 일차 | 과목(시간) | 오전 3h (퀴즈 0.5h + 이론 2.5h) | 오후 5h (실습 4h + 리뷰·회고 1h) | 일일 산출물 |
|---|---|---|---|---|
| **D41** | LLM·Transformer 8h | NLP 발전 흐름(Rule → 통계 → Word2Vec/RNN → Transformer → LLM), 토큰·BPE 토크나이저(한영 토큰 수 차이), 임베딩·코사인 유사도 | Hugging Face `transformers`/`tiktoken` 토큰화 실습, `sentence-transformers` 임베딩·코사인 유사도 계산 | `token_embedding_lab.py`, 한영 토큰 수 비교표, 유사도 매트릭스 |
| **D42** | LLM·Transformer 8h | Transformer 구조(Encoder-Decoder, Q·K·V Self-Attention 수식과 직관, Scaled Dot-Product, Multi-Head, Positional Encoding, FFN, LayerNorm·Residual, Decoder-only 다음 토큰 예측 원리) | NumPy로 Attention Score·Softmax·가중합 행렬 연산 직접 구현(간단한 한글 예문 벡터로 시각화), Hugging Face `pipeline`으로 사전학습 모델 추론 | `attention_from_scratch.py`, Attention 히트맵 PNG, `hf_pipeline_demo.py` |
| **D43** | LLM·Transformer 8h | LLM API 구조(system/user/assistant 메시지, Chat Completions/Responses), temperature·top_p·max_tokens, 스트리밍, 토큰 비용 계산, API 키 보안(.env), 로컬 모델 대안 Ollama(`http://localhost:11434/v1`) 소개 | LLM API 호출 실습(기본 호출·스트리밍·다중 턴 대화·temperature 실험·토큰 사용량 비용 계산기 작성) | `openai_api_lab.py`, `cost_calculator.py`, `ollama_local_demo.py`, 실험 결과 CSV |
| **D44** | LangChain 8h | LangChain 개요·LCEL 문법, `ChatOpenAI`, `PromptTemplate`/`ChatPromptTemplate`, 메시지 프롬프트, `StrOutputParser` | LCEL(`prompt | model | parser`)로 요약·번역·감성분석 체인 구현, `.invoke()`/`.batch()`/`.stream()` 사용 | `lcel_chains.py`, 3종 체인 실행 로그 |
| **D45** | LangChain 8h | 구조화 출력(Pydantic `with_structured_output`), `RunnableParallel`·`RunnablePassthrough`, 대화 기록(`RunnableWithMessageHistory`, `InMemoryChatMessageHistory` — `langchain_core.chat_history` 기준) | Pydantic 스키마로 뉴스 요약+키워드 JSON 추출 체인 구현, 세션 ID(`session_id`)별 메모리를 가진 다중 턴 대화 체인 구현 | `structured_news.py`, `session_chat.py`, `outputs/*.json` |
| **합계** | **LLM·Transformer 24h + LangChain 16h = 40h** | **15h** | **25h** | 미니 프로젝트 1차 완성 |

---

## 3. 이론 정리 (강의 노트)

### 3.1 NLP 발전 흐름: 규칙에서 거대 언어 모델까지

언어를 컴퓨터가 다루게 만든 방법은 **"지식을 사람이 직접 적어 넣느냐"에서 "데이터에서 자동으로 배우느냐"**로 바뀌어 왔습니다. 각 시대의 한계가 다음 시대를 등장시켰다는 흐름으로 기억하시면 좋습니다.

| 시대 | 대표 기법 | 핵심 아이디어 | 한계 |
|---|---|---|---|
| 1950~1980 | Rule-based / Symbolic | 문법 규칙·사전을 사람이 직접 작성 | 규칙 폭발, 예외 처리 불가, 유지보수 비용 |
| 1990~2010 | 통계적 NLP (n-gram, HMM, CRF) | 코퍼스에서 확률을 추정 (`P(w_t \mid w_{t-1})`) | 희소성(sparsity), **장거리 의존성** 포착 불가 |
| 2013~2017 | Word2Vec / GloVe / RNN·LSTM | 단어를 저차원 밀집 벡터로, 순차 재귀로 문맥 반영 | Word2Vec은 **다의어** 처리 불가, RNN은 **순차 처리**로 병목·기울기 소실 |
| 2017~2020 | Transformer (Attention Is All You Need) | Self-Attention으로 모든 토큰을 **병렬**로 연결 | 대규모 학습 인프라 비용, 문맥 길이 제한 |
| 2020~현재 | GPT 계열 LLM / Instruction Tuning / RLHF | 사전학습 + 지시 tune + 인간 피드백, 창발(emergent) 능력 | 할루시네이션, 최신성, 비용·보안, 추론 검증 필요 |

Word2Vec의 유명한 예시 `vec(왕) - vec(남자) + vec(여자) ≈ vec(여왕)`은 **의미가 벡터 공간의 방향으로 표현된다**는 사실을 보여줍니다. 그러나 "bank(은행/강둑)"처럼 문맥에 따라 뜻이 달라지는 단어에는 하나의 벡터만 배정되므로 한계가 있었습니다. RNN/LSTM은 이전 토큰의 은닉 상태를 넘겨 받아 문맥을 반영했지만, `h_t = f(h_{t-1}, x_t)` 구조 때문에 **t번째 계산이 끝나기 전에는 t+1을 계산할 수 없어** GPU 병렬화가 어려웠습니다.

Transformer는 이 제약을 "재귀를 버리고 **Attention으로 모든 위치를 한 번에 비교**한다"는 발상으로 해결했습니다. 그 결과 2022년 이후의 LLM은 수백~수천 토큰을 병렬로 처리하며 대규모 사전학습이 가능해졌습니다.

```python
# n-gram 언어 모델의 직관: 앞의 (n-1)개 단어로 다음 단어 확률을 추정
from collections import Counter, defaultdict

corpus = [
    "고객은 환불을 원합니다",
    "고객은 배송을 기다립니다",
    "환불은 영업일 기준 3일이 걸립니다",
]

def build_bigram_table(sentences: list[str]) -> dict[str, Counter]:
    table: dict[str, Counter] = defaultdict(Counter)
    for sent in sentences:
        tokens = sent.split()
        for prev, nxt in zip(tokens, tokens[1:]):
            table[prev][nxt] += 1
    return table

bigrams = build_bigram_table(corpus)
print("'고객' 다음에 올 수 있는 토큰:", dict(bigrams["고객"]))
# '고객' 다음에 올 수 있는 토큰: {'환불을': 1, '배송을': 1}
# → 문맥이 길어지면(예: '지난주 결제한 고객은 ...') 앞의 1개 토큰만으로는 부족합니다.
```

**흔한 실수와 해결법**
- **실수:** "RNN은 완전히 쓸모없어졌다"고 단정하기. → **해결:** 소형 임베디드·시계열에서는 여전히 유효합니다. "Transformer가 *대규모 병렬 학습*에 유리하다"로 정확히 표현하십시오.
- **실수:** Word2Vec과 LLM 임베딩을 같은 것으로 오해하기. → **해결:** Word2Vec은 **단어 단위 정적 벡터**, LLM 임베딩은 **문장 단위·문맥 의존 벡터**임을 구분하십시오.

---

### 3.2 토큰과 BPE 토크나이저: 왜 한글이 토큰을 더 먹는가

LLM은 글자를 그대로 읽지 않습니다. 텍스트를 **토큰(token)**이라는 더 작은 단위로 쪼개고, 각 토큰을 vocabulary의 정수 ID로 바꾼 뒤 임베딩 테이블에서 벡터를 조회합니다.

현대 LLM이 쓰는 **BPE(Byte-Pair Encoding)**는 다음 순서로 동작합니다.

1. 모든 텍스트를 **바이트** 단위로 분해합니다(UTF-8 기준).
2. 코퍼스에서 **가장 자주 함께 등장하는 인접 쌍(pair)**을 하나의 새 토큰으로 병합합니다.
3. 원하는 vocabulary 크기에 도달할 때까지 2번을 반복합니다.
4. 추론 시에는 학습된 병합 규칙(merge ranks)을 역순으로 적용해 입력을 분할합니다.

영어는 `unhappiness` → `un` + `happi` + `ness`처럼 **의미 있는 조각**으로 잘 쪼개지지만, UTF-8에서 한 글자가 3바이트를 차지하고 한국어 어미 변화가 풍부한 이유로 **한글 1~2음절이 1토큰**이 되는 경우가 많습니다. 같은 의미의 문장이라도 한글 입력이 영문보다 2~4배 많은 토큰을 소비할 수 있으며, 이는 곧 **API 비용과 컨텍스트 윈도우 점유율**로 직결됩니다.

```text
[입력 문장] "환불 처리 부탁드립니다"
      │  BPE 인코딩 (gpt-4o: o200k_base)
      ▼
[토큰]  ["환", "불", " 처리", " 부", "탁", "드립", "니다"]   (예시)
      │  vocab 조회
      ▼
[ID]    [68452, 38117, 71564, 46920, 51203, 88712, 49130]  (예시 값)
      │  Embedding Table (vocab_size × d_model)
      ▼
[행렬]  shape = (7, d_model)
```

```python
# pip install tiktoken
import tiktoken

def inspect_tokens(text: str, model: str = "gpt-4o") -> None:
    enc = tiktoken.encoding_for_model(model)
    ids = enc.encode(text)
    pieces = [enc.decode([i]) for i in ids]
    print(f"모델={model} / 인코딩={enc.name} / 문자={len(text)} / 토큰={len(ids)}")
    print("토큰 조각:", pieces)
    print("토큰 ID  :", ids)
    print("복원 확인:", enc.decode(ids) == text)

ko = "죄송하지만 주문하신 상품의 환불 처리가 지연되고 있습니다."
en = "We are sorry, but the refund for your order has been delayed."
inspect_tokens(ko)
inspect_tokens(en)
print(f"한/영 토큰 비율 ≈ {len(tiktoken.encoding_for_model('gpt-4o').encode(ko)) / len(tiktoken.encoding_for_model('gpt-4o').encode(en)):.2f}배")
```

**흔한 실수와 해결법**
- **실수:** `len(text)`(문자 수)로 토큰 비용을 추정하다가 청구서가 3배 나오는 경우. → **해결:** 항상 `tiktoken`으로 실제 토큰 수를 측정하고, `usage.total_tokens`를 로그로 남기십시오.
- **실수:** 다른 모델의 토크나이저를 섞어 쓰기. → **해결:** `encoding_for_model("gpt-4o")`처럼 **호출할 모델과 동일한 인코딩**을 사용하십시오. `cl100k_base`와 `o200k_base`는 vocabulary가 다릅니다.

---

### 3.3 임베딩과 코사인 유사도: "의미"를 각도로 재기

**임베딩(embedding)**은 토큰이나 문장을 고정 차원의 실수 벡터로 매핑한 것입니다. 학습된 공간에서는 **의미가 비슷한 문장이 서로 가까운 방향**에 놓입니다. 두 벡터의 방향이 얼마나 닮았는지는 **코사인 유사도**로 측정합니다.

$$
\cos(\mathbf{a}, \mathbf{b}) = \frac{\mathbf{a} \cdot \mathbf{b}}{\|\mathbf{a}\| \, \|\mathbf{b}\|} = \frac{\sum_{i=1}^{d} a_i b_i}{\sqrt{\sum_{i=1}^{d} a_i^2}\,\sqrt{\sum_{i=1}^{d} b_i^2}}
$$

- 값의 범위: `-1 ~ 1` (1 = 같은 방향, 0 = 직교, -1 = 반대 방향)
- **벡터의 크기(length)에 영향을 받지 않고 방향만 비교**하므로, 문장 길이가 달라도 공정한 비교가 가능합니다.
- 검색 엔진은 보통 **내적(dot product)**을 쓰는데, 임베딩을 미리 L2 정규화해 두면 `dot(a, b) == cos(a, b)`가 되어 계산이 빨라집니다.

```text
[문장] ──Embedding Model──▶ [벡터 d=1024] ──L2 정규화──▶ [단위 벡터]
  "환불 신청"                 [0.02, -0.11, ...]                │
                                                            코사인 유사도
  "결제 취소 요청드립니다" ──▶ [0.03, -0.09, ...] ────────────▶ 0.87 (높음)
  "오늘 날씨가 좋네요"    ──▶ [-0.21, 0.44, ...] ────────────▶ 0.12 (낮음)
```

| 수식/연산 | 입력 shape | 출력 shape | 의미 |
|---|---|---|---|
| `Embedding(vocab, d)` | `(B, L)` 정수 ID | `(B, L, d)` | 토큰별 벡터 조회 |
| `cos_sim(a, b)` | `(d,)`, `(d,)` | 스칼라 | 두 문장 유사도 |
| `util.cos_sim(A, B)` | `(N, d)`, `(M, d)` | `(N, M)` | N×M 유사도 행렬 |

```python
# pip install sentence-transformers
import numpy as np
from sentence_transformers import SentenceTransformer, util

# 다국어 지원 오픈소스 모델. 최초 실행 시 가중치 다운로드가 발생합니다.
model = SentenceTransformer("BAAI/bge-m3")  # 또는 가벼운 실습: "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

queries = [
    "주문한 상품을 환불하고 싶습니다",
    "배송이 언제쯤 오나요?",
    "비밀번호를 잊어버렸어요",
]
docs = [
    "결제 취소 및 환불 신청 절차 안내",
    "택배 배송 조회와 지연 안내",
    "계정 비밀번호 재설정 방법",
]

q_emb = model.encode(queries, normalize_embeddings=True)  # shape: (3, 1024)
d_emb = model.encode(docs, normalize_embeddings=True)      # shape: (3, 1024)
sim = util.cos_sim(q_emb, d_emb).numpy()                   # shape: (3, 3)

for i, q in enumerate(queries):
    best = int(np.argmax(sim[i]))
    print(f"Q: {q}\n  → 최적 문서: {docs[best]} (유사도 {sim[i][best]:.3f})\n")
```

**흔한 실수와 해결법**
- **실수:** 한국어 질문에 영어 전용 모델(`all-MiniLM-L6-v2`)을 사용해 검색 정확도가 급락. → **해결:** `BAAI/bge-m3`, `intfloat/multilingual-e5-large`, `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` 같은 **다국어 모델**을 선택하십시오.
- **실수:** 코사인 유사도 0.6을 "무조건 정답"으로 신뢰. → **해결:** 도메인마다 적정 임계값이 다릅니다. 10~20개 QA 쌍으로 임계값을 직접 캘리브레이션하십시오.

---

### 3.4 Transformer 전체 구조: Encoder-Decoder와 Decoder-only

2017년 논문 「Attention Is All You Need」의 원형은 **Encoder-Decoder** 구조였습니다.

```text
              ┌──────────────── Encoder ────────────────┐
입력(원문) ──▶ Token Embedding + Positional Encoding ──▶ │
              │  [Multi-Head Self-Attention]            │ × N
              │  [Add & LayerNorm]                      │
              │  [Feed Forward Network]                 │
              │  [Add & LayerNorm] ───────────────────┬─┘
              └───────────────────────────────────────┼──▶ Encoder 출력 K, V
                                                      │
              ┌──────────────── Decoder ───────────────▼─┐
목표(번역문) ─▶ Token Embedding + Positional Encoding ──▶ │
              │  [Masked Multi-Head Self-Attention]    │ × N
              │  [Add & LayerNorm]                     │
              │  [Cross-Attention (Q=Dec, K/V=Enc)]    │
              │  [Add & LayerNorm]                     │
              │  [Feed Forward Network]                │
              │  [Add & LayerNorm] ──▶ Linear ──▶ Softmax
              └────────────────────────────────────────┘
                        다음 토큰 확률 분포
```

| 구조 | 대표 모델 | 특징 | 주요 용도 |
|---|---|---|---|
| Encoder-only | BERT, RoBERTa | 양방향(bidirectional) 문맥 | 분류, 개체명 인식, 임베딩 |
| Encoder-Decoder | T5, BART | 입력→출력 변환 | 번역, 요약 |
| **Decoder-only** | **GPT, Llama, Qwen** | **Causal(인과) 마스킹**, 다음 토큰 예측 | 대화, 생성, 코딩, Tool Calling |

오늘날 ChatGPT·GPT-4o 같은 LLM은 **Decoder-only**입니다. 입력 sequence를 길이 `L`이라고 할 때, 위치 `i`의 토큰은 **오직 자기 자신과 왼쪽 토큰(0..i)만 참조**할 수 있습니다(우측은 `-∞`로 마스킹). 이 **Causal Mask** 덕분에 학습 시 `L`개 위치의 다음 토큰 예측을 ** 한 번의 순전파로 병렬 계산**할 수 있고, 추론 시에는 앞에서 생성된 토큰을 KV Cache에 쌓아가며 이어 씁니다.

```python
import numpy as np

def causal_mask(seq_len: int) -> np.ndarray:
    """우상단(미래 토큰)을 -inf로 가리는 인과 마스크. shape = (L, L)"""
    mask = np.triu(np.ones((seq_len, seq_len), dtype=bool), k=1)
    return np.where(mask, -np.inf, 0.0)

L = 5
scores = np.arange(L * L, dtype=float).reshape(L, L)  # 예시 score 행렬
masked = scores + causal_mask(L)
print(masked)
# [[ 0., -inf, -inf, -inf, -inf],
#  [ 5.,  6., -inf, -inf, -inf],
#  [10., 11., 12., -inf, -inf], ...]
# 즉 0번 토큰은 자기 자신만, 2번 토큰은 0~2번만 봅니다.
```

**흔한 실수와 해결법**
- **실수:** Decoder-only 모델에 "양방향으로 전체 문장을 이해한다"고 설명하기. → **해결:** **좌→우 단방향 Causal Attention**임을 명시하십시오. 단, *프롬프트 전체*가 한 번에 입력되므로 프롬프트 내 앞 문맥은 모두 참조 가능합니다.
- **실수:** Softmax 전에 마스킹하는 대신 후에 0으로 곱하기. → **해결:** 반드시 **Softmax 직전에 `-1e9` 또는 `-inf`를 더한 뒤** Softmax를 적용해야 미래 토큰 확률이 정확히 0이 됩니다.

---

### 3.5 Self-Attention의 수식과 직관: Q·K·V

Attention은 **"지금 이 토큰이 다른 모든 토큰을 얼마나 주목해야 하는가"**를 계산하는 연산입니다. 직관적인 비유는 **도서관 검색**입니다.

| 기호 | 역할 | 도서관 비유 |
|---|---|---|
| **Q (Query)** | 내가 지금 찾는 것 | "환불 조건이 궁금해"라는 질문 |
| **K (Key)** | 각 토큰이 내거는 표지 | 책 제목·색인 |
| **V (Value)** | 실제로 가져올 정보 | 책 본문 내용 |

계산 순서는 다음과 같습니다.

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^{\top}}{\sqrt{d_k}}\right) V
$$

1. **Score** $= QK^\top$: `(L, d_k) @ (d_k, L) → (L, L)`. 행 `i`, 열 `j`는 "토큰 i가 토큰 j에 얼마나 관심 있는가".
2. **Scale** $\div \sqrt{d_k}$: `d_k`가 커지면 내적 분산이 커져 Softmax가 한쪽으로 포화(gradient 소실)하므로 나눕니다. `d_k = 64`면 `8`로 나눕니다.
3. **Mask +(선택) Causal Mask**: Decoder에서는 미래 열을 `-inf`로 설정합니다.
4. **Softmax**: 각 행의 합이 1인 **주의 가중치(attention weights)**가 됩니다. shape `(L, L)`.
5. **가중합** `weights @ V`: `(L, L) @ (L, d_v) → (L, d_v)`. 각 토큰은 **다른 토큰의 V를 가중 평균**해 풍부해진 표현을 얻습니다.

**Multi-Head Attention**은 이 과정을 `h`개의 독립된 투영 행렬로 병렬 수행합니다. 한 헤드는 주어-서술어 관계를, 다른 헤드는 대명사 참조를, 또 다른 헤드는 위치 관계를 포착합니다.

$$
\text{MultiHead}(Q,K,V) = \text{Concat}(\text{head}_1,\dots,\text{head}_h) W^O,\quad
\text{head}_i = \text{Attention}(QW_i^Q, KW_i^K, VW_i^V)
$$

| 심볼 | shape (배치 B, 길이 L, 모델 차원 d_model=256, 헤드 h=4) |
|---|---|
| `X` (입력 임베딩) | `(B, L, 256)` |
| `W_Q, W_K, W_V` | `(256, 64)` ← `d_k = d_model / h = 64` |
| `Q, K, V` | `(B, 4, L, 64)` 로 reshape (헤드 분리) |
| `scores = Q @ K.transpose(-2,-1)` | `(B, 4, L, L)` |
| `weights = softmax(scores / 8)` | `(B, 4, L, L)` |
| `out = weights @ V` | `(B, 4, L, 64)` |
| `Concat + W_O` | `(B, L, 256)` |

```python
import numpy as np

def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    x_shift = x - np.max(x, axis=axis, keepdims=True)  # 수치 안정성
    e = np.exp(x_shift)
    return e / np.sum(e, axis=axis, keepdims=True)

def scaled_dot_product_attention(
    Q: np.ndarray, K: np.ndarray, V: np.ndarray, causal: bool = True
) -> tuple[np.ndarray, np.ndarray]:
    d_k = Q.shape[-1]
    scores = Q @ K.swapaxes(-1, -2) / np.sqrt(d_k)          # (..., L, L)
    if causal:
        L = scores.shape[-1]
        mask = np.triu(np.full((L, L), -1e9), k=1)
        scores = scores + mask
    weights = softmax(scores, axis=-1)                       # (..., L, L)
    return weights @ V, weights                              # (..., L, d_v), (..., L, L)

# 간단한 검증: 4개 토큰, d_k = 8
rng = np.random.default_rng(42)
Q = rng.normal(size=(1, 1, 4, 8))
K = rng.normal(size=(1, 1, 4, 8))
V = rng.normal(size=(1, 1, 4, 8))
out, attn = scaled_dot_product_attention(Q, K, V, causal=True)
print("출력 shape:", out.shape, " / 주의 가중치 shape:", attn.shape)
print("rowing sum (행합=1):", attn.sum(axis=-1).round(4))
print("미래 토큰 가중치(0→3):", attn[0, 0, 0, 3])  # 0.0
```

**흔한 실수와 해결법**
- **실수:** `sqrt(d_k)`를 빠뜨려 초기 학습 시 Softmax가 원-핫으로 고정됨. → **해결:** 스케일링은 필수입니다. D42 실습에서 직접 제거해 보며 차이를 관찰하십시오.
- **실수:** `K.T`만 생각하고 배치·헤드 차원을 실수로 전치. → **해결:** `K.swapaxes(-1, -2)`처럼 **마지막 두 차원만** 바꾸십시오.

---

### 3.6 Positional Encoding, FFN, LayerNorm·Residual

Self-Attention 자체는 토큰의 **순서를 모릅니다**(`Q@K.T`는 집합에 대한 연산). 따라서 위치 정보를 명시적으로 더해야 합니다.

- **Sinusoidal PE**: `PE(pos, 2i) = sin(pos / 10000^(2i/d))`, `PE(pos, 2i+1) = cos(...)`. 학습 파라미터가 없고 상대 위치를 선형으로 표현할 수 있습니다.
- **Learned PE / RoPE**: 학습 가능한 위치 임베딩(BERT) 또는 회전 위치 인코딩(RoPE, Llama·Qwen 등이 사용)이 현재 주류입니다. RoPE는 `Q`, `K`에 회전을 적용해 상대 거리를 자연스럽게 반영합니다.

**FFN(Feed-Forward Network)**은 각 토큰 위치에 **독립적으로** 적용되는 2층 MLP입니다. 보통 `d_model → 4·d_model → d_model`로 확장 후 축소하며, `GELU`/`SiLU` 활성화를 씁니다. Attention이 "토큰 간 정보 교환"이라면 FFN은 "토큰 내부 정보 가공·저장"을 담당합니다.

**Residual + LayerNorm**은 깊은 층을 학습 가능하게 하는 장치입니다. `out = LayerNorm(x + Sublayer(x))` (Post-LN) 또는 `x = x + Sublayer(LayerNorm(x))` (Pre-LN, 현재 주류) 형태로 **gradient highway**를 열어둡니다.

```text
[토큰 임베딩] + [Positional Encoding]
        │
        ▼
   ┌──────────── Residual 블록 × N ────────────┐
   │  x ──▶ LayerNorm ──▶ Multi-Head Attention │
   │  └──────────────(+ Residual)──────────┐   │
   │                                       ▼   │
   │  h ──▶ LayerNorm ──▶ FFN(d→4d→d)      │   │
   │  └──────────────(+ Residual)──────────┘   │
   └───────────────────────────────────────────┘
        │
        ▼  Linear(d_model → vocab_size) + Softmax
   "다음 토큰" 확률 분포 → 샘플링 / argmax
```

| 하이퍼파라미터 | 의미 | 전형적 값 |
|---|---|---|
| `d_model` | 토큰 표현 차원 | 768 ~ 4096+ |
| `n_heads` | Attention 헤드 수 | 12 ~ 32 |
| `d_ff` | FFN 은닉 차원 | `4 × d_model` |
| `n_layers` | 블록 반복 수 | 12 ~ 80+ |
| `max_seq_len` | 컨텍스트 길이 | 4K ~ 128K+ |

**흔한 실수와 해결법**
- **실수:** PE를 더한 뒤 FFN을 먼저 적용하거나 Residual을 빼먹음. → **해결:** 블록 순서(Attention → Residual/Norm → FFN → Residual/Norm)를 다이어그램과 함께 외우십시오.
- **실수:** 컨텍스트 길이 초과(`context_length_exceeded`) 발생. → **해결:** 입력 토큰 수를 `tiktoken`으로 사전 점검하고, 긴 문서는 10~11주차에서 배울 **청킹+RAG**로 처리하십시오.

---

### 3.7 LLM API 구조와 생성 파라미터

최신 OpenAI Python SDK(`openai>=1.x`)는 `from openai import OpenAI`로 시작합니다. 두 가지 호출 경로를 알아두십시오.

| API | 호출 예 | 특징 |
|---|---|---|
| **Chat Completions** | `client.chat.completions.create(model=..., messages=[...])` | 고전적 메시지 배열, tool calling·structured output·logprobs 지원, 폭넓은 호환성(Ollama 등) |
| **Responses** | `client.responses.create(model=..., input=...)` | 상태(state)·내장 도구(web_search 등)·reasoning 모델에 최적화된 차세대 인터페이스 |

**메시지 역할(role) 계약**

| role | 누가 | 용도 |
|---|---|---|
| `system` | 개발자 | 페르소나, 응답 형식, 금지 사항, 도메인 규칙 ("너는 친절한 고객 상담원이다") |
| `user` | 최종 사용자 | 실제 질문 |
| `assistant` | 모델 | 이전 답변(다중 턴 대화에서 반드시 포함) |
| `tool` | 외부 도구 실행 결과 | 12주차 Tool Calling에서 사용 |

```text
messages = [
  {"role": "system",    "content": "너는 사내 인사규정 안내 봇이다. 규정에 없는 내용은 모른다고 답한다."},
  {"role": "user",      "content": "연차는 몇 일인가요?"},
  {"role": "assistant", "content": "입사 1년 차 기준 연차는 12일입니다."},
  {"role": "user",      "content": "그럼 3년 차는요?"},   # ← 이전 대화가 문맥이 됨
]
```

**주요 생성 파라미터**

| 파라미터 | 의미 | 실무 팁 |
|---|---|---|
| `temperature` (0~2) | 샘플링 무작위성. 0에 가까울수록 결정적 |사실 추출·JSON·코드 = `0`, 창작·브레인스토밍 = `0.7~1.0` |
| `top_p` (0~1) | 누적 확률 `p`가 되는 upper-cut 후보만 고려 | 보통 `temperature` **둘 중 하나만** 조정 |
| `max_tokens` / `max_completion_tokens` | 응답 토큰 상한 | 비용·실행 시간 통제, 잘림 방지 |
| `stream` | 토큰 단위 실시간 수신 | `stream=True` → `for chunk in response:` |
| `stop` | 생성 중단 문자열 | 포맷 종료 제어 |
| `seed` | 재현성(베타) | 실험 비교 시 유용 |

**스트리밍과 비용 계산**

API 응답의 `response.usage`에는 `prompt_tokens`, `completion_tokens`, `total_tokens`가 옵니다. 비용은 다음과 같이 계산합니다.

$$
\text{비용(USD)} = \frac{\text{input\_tokens}}{10^6} \times P_{\text{in}} + \frac{\text{output\_tokens}}{10^6} \times P_{\text{out}}
$$

> **교육용 예시 단가** (실제 청구 전에 반드시 [OpenAI Pricing](https://openai.com/api/pricing/)에서 확인하십시오): `gpt-4o-mini` ≈ \$0.15 / \$0.60 (입력/출력 1M 토큰), `gpt-4o` ≈ \$2.50 / \$10.00. `stream_options={"include_usage": True}`를 주면 스트리밍 마지막 청크에 usage가 포함됩니다.

```python
# pip install openai python-dotenv
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # .env 파일의 OPENAI_API_KEY를 환경 변수로 로드
# OpenAI()는 기본적으로 환경 변수 OPENAI_API_KEY를 읽습니다.
# 명시적으로 쓰려면 client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) 도 동일합니다.
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "너는 간결하게 답하는 Python 강사다."},
        {"role": "user", "content": "리스트 컴프리헨션을 한 문장으로 설명해 줘."},
    ],
    temperature=0.2,
    max_tokens=200,
)
print(response.choices[0].message.content)
u = response.usage
print(f"토큰: in={u.prompt_tokens}, out={u.completion_tokens}, total={u.total_tokens}")
```

**흔한 실수와 해결법**
- **실수:** `temperature`와 `top_p`를 동시에 극단적으로 조정해 출력이 불안정해짐. → **해결:** 하나만 바꾸며 실험하십시오.
- **실수:** `max_tokens`를 너무 작게 잡아 JSON이 중간에 잘림. → **해결:** 구조화 출력 시 여유를 두고 `finish_reason == "length"`를 검사하십시오.
- **실수:** 스트리밍에서 `usage`가 `None`. → **해결:** `stream_options={"include_usage": True}`를 추가하십시오.

---

### 3.8 API 키 보안(.env)과 로컬 모델 대안 Ollama

**절대 하지 말 것**: API 키를 소스 코드에 하드코딩하거나 GitHub에 커밋하는 행위. 키가 유출되면 즉시 폐기·재발급해야 합니다.

```text
# .env (프로젝트 루트, 커밋 금지)
OPENAI_API_KEY=sk-proj-...발급받은키...
LANGCHAIN_TRACING_V2=false
```

```gitignore
# .gitignore — 최우선으로 추가할 항목
.env
.env.*
!.env.example
__pycache__/
.venv/
*.log
chroma_db/
```

팀 협업 시에는 **`.env.example`**(키 값만 비워 둔 템플릿)만 커밋하고, 실제 키는 각자 로컬 `.env` 또는 비밀 관리 시스템(OS Keychain, AWS Secrets Manager 등)에서 주입합니다.

**Ollama**는 로컬에서 오픈소스 LLM을 띄우고 **OpenAI 호환 엔드포인트**를 제공하므로, `base_url`만 바꾸면 동일한 SDK 코드로 로컬 추론을 실험할 수 있습니다. 인터넷 비용 없이 무제한 토큰 실험이 가능하다는 큰 장점이 있습니다(단, 로컬 GPU/CPU 성능에 속도가 좌우됩니다).

```bash
ollama pull qwen2.5:7b      # 한국어 성능이 좋은 경량 다국어 모델
ollama serve                # 기본 주소 http://localhost:11434
```

```python
import os
from openai import OpenAI

# Ollama의 OpenAI 호환 API. api_key는 형식상 아무 문자열이나 OK (로컬이라 검증 안 함)
local_client = OpenAI(
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
    api_key="ollama",
)
res = local_client.chat.completions.create(
    model="qwen2.5:7b",
    messages=[{"role": "user", "content": "한국어로 자기소개를 두 문장으로 해 줘."}],
    temperature=0.3,
)
print(res.choices[0].message.content)
```

| 구분 | OpenAI API | Ollama 로컬 |
|---|---|---|
| 비용 | 사용량 과금 | 무료(전기·하드웨어 비용) |
| 데이터 전송 | 외부 전송 | 로컬 내 완결(민감 데이터 유리) |
| 품질/속도 | 최신 대형 모델, 빠름 | 모델 크기·하드웨어 의존 |
| 전환 비용 | — | `base_url` + `model`만 변경 |

**흔한 실수와 해결법**
- **실수:** `.env`를 커밋한 뒤에야 깨달음. → **해결:** `git check-ignore -v .env`로 무시 규칙을 먼저 검증하고, 이미 올렸다면 **키 재발급이 유일한 복구책**입니다(히스토리 삭제만으로 부족).
- **실수:** Ollama 연결 거부(`ConnectionError`). → **해결:** `ollama serve` 실행 여부와 `base_url` 끝의 `/v1`을 확인하십시오.

---

### 3.9 LangChain 개요와 LCEL 문법

LangChain은 LLM을 **조립 가능한 컴포넌트(Runnable)**로 연결해 파이프라인을 만드는 프레임워크입니다. 설치는 최신 패키지 분리 구조를 따릅니다.

```bash
pip install langchain langchain-openai langchain-core langchain-text-splitters
```

| 패키지 | 역할 |
|---|---|
| `langchain-core` | `Runnable`, `PromptTemplate`, 메시지, 출력 파서, 메모리 인터페이스 |
| `langchain-openai` | `ChatOpenAI`, `OpenAIEmbeddings` |
| `langchain` | 체인·에이전트 고수준 빌더 |
| `langchain-community` | 서드파티 로더·벡터스토어 (10주차) |
| `langchain-chroma` | Chroma 통합 (10주차) |
| `langgraph` | 상태 그래프 기반 Agent (12주차) |

**LCEL(LangChain Expression Language)**은 `|` 연산자로 Runnable을 파이프처럼 잇습니다.

```text
  prompt        │      model          │      parser
ChatPromptTemplate ──▶ ChatOpenAI ──▶ StrOutputParser
 (dict → messages)   (messages → AIMessage)  (AIMessage → str)

  chain = prompt | model | parser
  chain.invoke({"topic": "Transformer"})   → str
  chain.batch([{...}, {...}])              → list[str]
  chain.stream({...})                      → Iterator[str]
```

`|`는 내부적으로 `RunnableSequence`를 생성합니다. **앞 단계의 출력이 다음 단계의 입력**으로 그대로 전달되므로, 각 컴포넌트의 입출력 타입만 맞으면 조립이 끝납니다. 이 단순함 덕분에 스트리밍·배치·병렬·재시도·콜백이 자동으로 적용됩니다.

> **버전 안내:** LangChain 0.1~0.2 시절의 `LLMChain`, `SequentialChain`, `RetrievalQA`는 **deprecated**입니다. 이 과정에서는 **LCEL만 사용**하며, 10주차 RAG 역시 `RetrievalQA` 대신 LCEL로 직접 조립합니다.

```python
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
model = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=os.getenv("OPENAI_API_KEY"))
prompt = ChatPromptTemplate.from_messages([
    ("system", "너는 초보자에게 친절하게 설명하는 AI 강사다. 두 문장 이하로 답한다."),
    ("user", "{topic}를 쉽게 설명해 줘."),
])
parser = StrOutputParser()

chain = prompt | model | parser
print(chain.invoke({"topic": "Self-Attention"}))
```

**흔한 실수와 해결법**
- **실수:** `prompt | model`까지 실행하고 `AIMessage` 객체를 화면에 그대로 출력. → **해결:** 마지막에 `StrOutputParser()`를 붙여 문자열로 변환하십시오.
- **실수:** 프롬프트 변수 `{topic}`과 `invoke({"주제": ...})`의 키 불일치. → **해결:** `prompt.input_variables`로 기대 키를 먼저 확인하십시오.

---

### 3.10 프롬프트 템플릿과 메시지 프롬프트

| 클래스 | 입력 형태 | 사용 시점 |
|---|---|---|
| `PromptTemplate` | 단일 문자열 템플릿 | 완성형(completion) 모델, 단순 치환 |
| `ChatPromptTemplate` | `(role, content)` 메시지 리스트 | **Chat 모델 권장**, system/user/assistant 분리 |
| `MessagesPlaceholder` | 메시지 리스트 변수 | 대화 이력·few-shot 메시지 삽입 |
| `SystemMessagePromptTemplate` / `HumanMessagePromptTemplate` | 개별 메시지 객체 | 세밀한 메시지 구성 |

`ChatPromptTemplate.from_messages()`에 튜플 리스트를 넘기면 각 튜플의 첫 원소가 `role`, 두 번째가 **f-string 스타일 `{변수}` 템플릿**이 됩니다. 중괄호를 문자 그대로 쓰고 싶을 때는 `{{` `}}`로 이스케이프합니다(JSON 예시를 프롬프트에 넣을 때 자주 겪는 함정입니다).

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "다음 형식의 JSON만 출력한다: {{\"score\": 0~1, \"reason\": \"문장\"}}"),
    ("user", "텍스트: {text}\n위 텍스트의 긍정 점수를 매겨 줘."),
])
msgs = prompt.format_messages(text="배송이 빨라서 만족했습니다.")
for m in msgs:
    print(f"[{m.type}] {m.content}")
# [system] 다음 형식의 JSON만 출력한다: {"score": 0~1, "reason": "문장"}
# [human] 텍스트: 배송이 빨라서 만족했습니다. ...
```

**프롬프트 설계 5원칙**

1. **역할 부여**: "너는 ~전문가다"로 출력 톤과 도메인 경계 설정.
2. **명시적 지시**: "~해 줘"보다 "3개 불릿으로, 각 20자 이내로 작성"이 더 정확.
3. **예시(Few-shot)**: 형식이 중요하면 2~3개 입출력 예시 포함(10주차 D46에서 다룸).
4. **경계 조건**: "문서에 없는 내용은 '모릅니다'라고 답한다"로 할루시네이션 억제.
5. **변수 분리**: 고정 지시는 `system`, 매 요청 바뀌는 입력은 `user`에 둠.

**흔한 실수와 해결법**
- **실수:** JSON 예시의 `{` 때문에 `KeyError: 'score'` 발생. → **해결:** `{{"score": 1}}`처럼 중괄호를 **두 번** 씁니다.
- **실수:** `str` 변수에 리스트를 넣어 `"['a', 'b']"` 문자열이 그대로 들어감. → **해결:** 리스트는 `"\n".join(items)`로 미리 포맷하거나 `MessagesPlaceholder`를 쓰십시오.

---

### 3.11 구조화 출력: Pydantic + `with_structured_output`

자연어 답변을 그대로 파싱하면 `"아래는 JSON입니다: ```json ... ```"` 같은 꾸미기가 섞여 `json.loads()`가 자주 실패합니다. **Pydantic 스키마 + `with_structured_output`**은 모델의 디코딩 단계 자체를 제약해 **검증된 객체**를 돌려받게 합니다(OpenAI Structured Outputs / JSON Schema 기반).

```python
# pip install pydantic
from typing import Literal
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI

class NewsInsight(BaseModel):
    """뉴스 기사 요약 결과"""
    summary: str = Field(description="한국어 2~3문장 요약")
    sentiment: Literal["positive", "neutral", "negative"] = Field(
        description="기사 톤 분류"
    )
    keywords: list[str] = Field(description="핵심 키워드 3~5개", min_length=3, max_length=5)
    confidence: float = Field(description="분류 신뢰도 0.0~1.0", ge=0.0, le=1.0)

model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
structured = model.with_structured_output(NewsInsight)

result = structured.invoke(
    "SKALA가 생성형 AI 개발자 양성 과정을 신설했다. "
    "현장 프로젝트 중심 커리큘럼으로 수료생 취업률이 크게 올랐다는 평가다."
)
print(type(result), result)
print(result.model_dump_json(indent=2, ensure_ascii=False))
```

| 방식 | 장점 | 주의 |
|---|---|---|
| `with_structured_output(PydanticClass)` | 스키마 강제, 타입 보장, 재시도 불필요 | `temperature=0` 권장, 모든 모델이 지원하진 않음 |
| `with_structured_output(JsonOutputToolsParser())` | 툴 호출 기반 | 모델별 tool 호출 지원 필요 |
| 프롬프트에 JSON 지시 + `JsonOutputParser` | 구버전/로컬 모델 대응 | 파싱 실패 가능, 예외 처리 필수 |

**흔한 실수와 해결법**
- **실수:** `Literal` 대신 `str`로 감정 라벨을 두어 `"긍정적"`, `"positive"`, `"호의적"`이 뒤섞임. → **해결:** 분류 필드는 `Literal[...]`로 후보를 고정하십시오.
- **실수:** `Field(description=...)`을 빼먹어 필드 의미가 모호해짐. → **해결:** description은 모델에게 주는 **가장 강력한 힌트**입니다. 반드시 한글로 명확히 적으십시오.

---

### 3.12 `RunnableParallel`, `RunnablePassthrough`, 대화 기록

**여러 작업을 동시에** 수행하려면 `RunnableParallel`( 축약 `dict`)을 사용합니다. **입력을 그대로 다음 단계로 넘기거나 가공**하려면 `RunnablePassthrough`를 씁니다. 이 두 조합이 10주차 RAG 체인의 뼈대가 됩니다.

```python
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda

# 입력을 세 갈래로 동시에 보내 결과를 딕셔너리로 모음
branch = RunnableParallel(
    original=RunnablePassthrough(),                     # 원문 그대로
    length=RunnableLambda(lambda x: len(x)),            # 문자 수
    upper=RunnableLambda(lambda x: x.upper()),          # 대문자화
)
print(branch.invoke("hello"))
# {'original': 'hello', 'length': 5, 'upper': 'HELLO'}
```

**대화 기록(Memory)**은 LangChain 0.3 / 1.x에서 `langchain_core.chat_history`가 기준입니다.

| 컴포넌트 | import 경로 | 역할 |
|---|---|---|
| `InMemoryChatMessageHistory` | `langchain_core.chat_history` | **세션별** `HumanMessage`/`AIMessage` 리스트 보관 (프로세스 종료 시 소실) |
| `RunnableWithMessageHistory` | `langchain_core.runnables.history` | 체인을 감싸 `session_id`에 맞는 히스토리를 자동 주입·저장 |
| `MessagesPlaceholder` | `langchain_core.prompts` | 프롬프트에 대화 이력 끼워 넣는 자리 |

```text
[사용자 입력 + session_id]
        │
        ▼
RunnableWithMessageHistory
  1) session_id → get_session_history() → 이전 메시지 로드
  2) {"input": ..., "history": [...]} → 내부 체인 실행
  3) 새 HumanMessage + AIMessage를 해당 세션 히스토리에 append
        │
        ▼
   최종 답변
```

> **버전 안내:** LangChain 1.x에서는 **Agent 계열에서 Checkpointer(`MemorySaver`) 기반 메모리**를 권장합니다(12주차에서 다룸). 단순 LCEL 체인에서는 위 `RunnableWithMessageHistory` + `InMemoryChatMessageHistory` 조합이 지금도 `langchain_core`의 공식 인터페이스이며, 이 주차에는 이 방식을 사용합니다. 운영 환경에서는 Redis·DB 기반 `ChatMessageHistory` 구현체로 교체하십시오.

**흔한 실수와 해결법**
- **실수:** `get_session_history`에서 매번 `InMemoryChatMessageHistory()`를 새로 만들어 대화가 기억되지 않음. → **해결:** `store: dict[str, InMemoryChatMessageHistory] = {}`를 **외부에 두고** `store.setdefault(session_id, InMemoryChatMessageHistory())`로 재사용하십시오.
- **실수:** 프롬프트에 `MessagesPlaceholder(variable_name="history")`를 빼먹어 `RunnableWithMessageHistory`가 이력을 주입할 위치를 못 찾음. → **해결:** `history_messages_key="history"`와 플레이스홀더 이름을 **정확히 일치**시키십시오.

---

## 4. 실습 가이드 (단계별 따라하기)

### 공통 환경 준비

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` (9주차 공통):

```text
openai>=1.60
python-dotenv>=1.0
tiktoken>=0.8
numpy>=1.26
matplotlib>=3.9
transformers>=4.46
sentence-transformers>=3.2
torch>=2.4
langchain>=0.3
langchain-core>=0.3
langchain-openai>=0.2
langchain-community>=0.3
pydantic>=2.9
streamlit>=1.40
```

> **GPU 안내:** `torch`는 [pytorch.org](https://pytorch.org/get-started/locally/)에서 CUDA 버전에 맞춰 설치하십시오. CPU만 있어도 이번 주 모든 실습이 동작합니다(단, `sentence-transformers` 최초 다운로드와 추론이 다소 느립니다).

---

### 실습 1: 토큰화·임베딩·코사인 유사도 (D41, 4시간)

**목표:** BPE 토큰화 결과를 눈으로 확인하고, 한영 토큰 수 차이를 정량화하며, 문장 임베딩 간 코사인 유사도 행렬을 만든다.

**준비물:** Python 3.11 가상환경, `tiktoken`, `sentence-transformers`, 인터넷(모델 최초 다운로드).

**1단계 — 프로젝트 폴더와 `.env` 생성**
```bash
mkdir week09-lab && cd week09-lab
type nul > .env          # Windows PowerShell: New-Item .env
```
`.env`에 `OPENAI_API_KEY=sk-proj-...`를 적고, `.gitignore`에 `.env`를 반드시 추가합니다.

**2단계 — `token_embedding_lab.py` 작성 (완성 코드)**
```python
"""D41 실습: BPE 토큰 수 비교 + 다국어 임베딩 코사인 유사도"""
import os
import numpy as np
import tiktoken
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer, util

load_dotenv()
assert os.getenv("OPENAI_API_KEY"), ".env에 OPENAI_API_KEY가 설정되지 않았습니다."

ENCODING = tiktoken.encoding_for_model("gpt-4o")

SAMPLES = {
    "ko_short": "환불 부탁드립니다.",
    "en_short": "Please refund my order.",
    "ko_long": "죄송하지만 지난주에 결제한 주문의 상품이 파손되어 도착했으므로 교환이나 환불을 요청드립니다.",
    "en_long": "Sorry, the item I paid for last week arrived damaged, so I would like to request an exchange or a refund.",
}

def token_report(name: str, text: str) -> int:
    ids = ENCODING.encode(text)
    pieces = [ENCODING.decode([i]) for i in ids]
    print(f"[{name}] 문자={len(text):3d} 토큰={len(ids):3d}")
    print("  조각:", pieces)
    return len(ids)

print("=== 1) BPE 토큰화 비교 (gpt-4o / o200k_base) ===")
counts = {k: token_report(k, v) for k, v in SAMPLES.items()}
print(f"짧은 문장 한/영 비율: {counts['ko_short'] / counts['en_short']:.2f}배")
print(f"긴 문장 한/영 비율  : {counts['ko_long'] / counts['en_long']:.2f}배")

print("\n=== 2) 다국어 임베딩 & 코사인 유사도 ===")
model = SentenceTransformer("BAAI/bge-m3")
docs = [
    "주문한 상품의 환불을 요청합니다.",
    "배송 상태를 확인하고 싶습니다.",
    "비밀번호 재설정 링크를 보내 주세요.",
    "We would like to request a refund for our order.",
    "Today's weather is sunny and warm.",
]
emb = model.encode(docs, normalize_embeddings=True)  # (5, 1024)
sim = util.cos_sim(emb, emb).numpy()
print("유사도 행렬 shape:", sim.shape)
print(np.round(sim, 3))

print("\n=== 3) 질의 → 최적 문서 매칭 ===")
query = "결제한 물건을 취소하고 돈을 돌려받고 싶어요"
q_emb = model.encode([query], normalize_embeddings=True)
scores = util.cos_sim(q_emb, emb).numpy()[0]
for idx in np.argsort(-scores)[:3]:
    print(f"  {scores[idx]:.3f} | {docs[idx]}")
```

**3단계 — 실행**
```bash
python token_embedding_lab.py
```
최초 실행 시 `BAAI/bge-m3` 가중치(약 2GB)가 `~/.cache/huggingface`에 내려받아집니다.

**4단계 — 응용: 토큰 예산 계산기 추가**
```python
# 1M 토큰당 교육용 예시 단가 (USD)
PRICE = {"gpt-4o-mini": (0.15, 0.60), "gpt-4o": (2.50, 10.00)}
def estimate_cost(text: str, model_name: str = "gpt-4o-mini", out_tokens: int = 300) -> float:
    n_in = len(ENCODING.encode(text))
    p_in, p_out = PRICE[model_name]
    return (n_in / 1_000_000) * p_in + (out_tokens / 1_000_000) * p_out

for k, v in SAMPLES.items():
    print(f"{k:9s} → {estimate_cost(v):.6f} USD (출력 300토큰 가정)")
```

**5단계 — 검증(기대 출력)**
- `ko_short`의 토큰 수가 `en_short`보다 크거나 같은 비율이 출력됨(모델·버전에 따라 수치는 다를 수 있음).
- 유사도 행렬의 대각선은 `1.000`, `docs[0]`과 `docs[3]`(한/영 환불 문장)의 유사도가 `0.7` 이상으로 높게 나옴.
- `"Today's weather..."`와 환불 문장의 유사도는 `0.2` 이하로 낮게 나옴.

**6단계 — 막힐 때 체크리스트**
- [ ] `AssertionError: .env에 OPENAI_API_KEY...` → `.env` 파일이 **스크립트와 같은 폴더**에 있는지, `load_dotenv()` 호출 위치가 import보다 앞인지 확인.
- [ ] `HFHubConnectionError` → 네트워크/프록시 확인, 또는 `HF_ENDPOINT=https://hf-mirror.com` 설정.
- [ ] `OutOfMemoryError` → 더 가벼운 `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`로 교체.
- [ ] 한영 토큰 비율이 예상과 반대 → 사용한 `encoding_for_model`이 무엇인지 출력하고 `o200k_base`인지 확인.

---

### 실습 2: NumPy로 Attention 직접 구현 + Hugging Face 추론 (D42, 4시간)

**목표:** 가중치 행렬 없이 **손으로 만든 한글 토큰 벡터**로 Q·K·V → Score → Causal Mask → Softmax → 가중합을 계산하고, 히트맵으로 시각화한다. 이어 `pipeline`으로 사전학습 모델 추론을 경험한다.

**준비물:** `numpy`, `matplotlib`, `transformers`, `torch`.

**1단계 — `attention_from_scratch.py` 작성 (완성 코드)**
```python
"""D42 실습: NumPy로 Scaled Dot-Product Causal Attention 직접 구현"""
import numpy as np
import matplotlib.pyplot as plt

# 한글 예문: "고객 은 환불 을 원합니다" (5토큰, 이해를 위해 4차원으로 직접 설계)
TOKENS = ["고객", "은", "환불", "을", "원합니다"]

# 각 행이 토큰 벡터, 열이 [주체성, 대상성, 감정/요청, 조사] 축의 의미라고 가정
X = np.array([
    [0.9, 0.1, 0.0, 0.2],   # 고객   : 주체성 높음
    [0.1, 0.0, 0.0, 0.9],   # 은     : 조사
    [0.1, 0.9, 0.2, 0.1],   # 환불   : 대상성 높음
    [0.0, 0.2, 0.0, 0.9],   # 을     : 조사
    [0.2, 0.5, 0.9, 0.0],   # 원합니다: 요청/감정 높음
], dtype=np.float32)        # shape = (L=5, d_model=4)

rng = np.random.default_rng(7)
d_model, d_k = 4, 4
W_Q = rng.normal(0, 0.6, (d_model, d_k)).astype(np.float32)
W_K = rng.normal(0, 0.6, (d_model, d_k)).astype(np.float32)
W_V = rng.normal(0, 0.6, (d_model, d_k)).astype(np.float32)

Q, K, V = X @ W_Q, X @ W_K, X @ W_V   # 각각 (5, 4)

def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    z = x - np.max(x, axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)

def attention(Q, K, V, scale: bool = True, causal: bool = True):
    d_k = Q.shape[-1]
    scores = Q @ K.T                              # (5, 5)
    if scale:
        scores = scores / np.sqrt(d_k)            # Scaled Dot-Product
    if causal:
        L = scores.shape[0]
        scores = scores + np.triu(np.full((L, L), -1e9), k=1)
    weights = softmax(scores, axis=-1)            # 각 행 합 = 1
    return weights @ V, weights                   # (5, 4), (5, 5)

out, attn = attention(Q, K, V)

print("X, Q, K, V shape:", X.shape, Q.shape, K.shape, V.shape)
print("Attention Score(스케일 적용, 마스킹 전):")
print(np.round((Q @ K.T) / np.sqrt(d_k), 3))
print("\nAttention Weights (행=질의 토큰, 열=참조 토큰):")
print("        " + "  ".join(f"{t:>6s}" for t in TOKENS))
for tok, row in zip(TOKENS, attn):
    print(f"{tok:>6s} " + "  ".join(f"{v:6.3f}" for v in row))
print("\n행 합 검증:", attn.sum(axis=1).round(4))
print("출력 벡터 shape:", out.shape)

# 스케일링을 빼먹었을 때 분포가 어떻게 달라지는지 비교
_, attn_unscaled = attention(Q, K, V, scale=False, causal=True)
print("스케일 적용 최대 가중치:", attn.max().round(4))
print("스케일 미적용 최대 가중치:", attn_unscaled.max().round(4))

plt.figure(figsize=(6, 5))
plt.imshow(attn, cmap="viridis")
plt.xticks(range(len(TOKENS)), TOKENS)
plt.yticks(range(len(TOKENS)), TOKENS)
plt.colorbar(label="attention weight")
plt.title("Causal Self-Attention Weights (한글 예문)")
for i in range(len(TOKENS)):
    for j in range(len(TOKENS)):
        plt.text(j, i, f"{attn[i, j]:.2f}", ha="center", va="center",
                 color="white" if attn[i, j] > 0.5 else "black", fontsize=8)
plt.tight_layout()
plt.savefig("attention_heatmap.png", dpi=140)
print("히트맵 저장: attention_heatmap.png")
```

**2단계 — 실행 및 히트맵 확인**
```bash
python attention_from_scratch.py
```
우상단 삼각형(미래 토큰)이 전부 `0.000`이고 각 행의 합이 `1.0000`임을 확인합니다.

**3단계 — Multi-Head 확장 실습 (같은 파일에 추가)**
```python
def multi_head_attention(X, h=2, d_model=4, causal=True):
    """헤드 수 h로 나누어 병렬 Attention 후 Concat → W_O"""
    d_k = d_model // h
    heads = []
    for _ in range(h):
        Wq = rng.normal(0, 0.6, (d_model, d_k)).astype(np.float32)
        Wk = rng.normal(0, 0.6, (d_model, d_k)).astype(np.float32)
        Wv = rng.normal(0, 0.6, (d_model, d_k)).astype(np.float32)
        h_out, h_attn = attention(X @ Wq, X @ Wk, X @ Wv, causal=causal)
        heads.append((h_out, h_attn))
    concat = np.concatenate([o for o, _ in heads], axis=-1)   # (5, 4)
    W_o = rng.normal(0, 0.4, (d_model, d_model)).astype(np.float32)
    return concat @ W_o, [a for _, a in heads]

mha_out, head_attns = multi_head_attention(X, h=2)
print("MHA 출력 shape:", mha_out.shape, " / 헤드 수:", len(head_attns))
```

**4단계 — `hf_pipeline_demo.py` 작성 (Hugging Face 사전학습 모델 추론)**
```python
"""D42 실습: Hugging Face pipeline으로 사전학습 모델 추론"""
from transformers import pipeline

# ①Masked Language Modeling: 문맥으로 빈칸을 채움 (Encoder 계열 BERT)
fill = pipeline("fill-mask", model="bert-base-multilingual-cased")
for pred in fill("고객은 [MASK]을 원합니다.", top_k=3):
    print(f"  {pred['score']:.3f} → {pred['token_str']} | {pred['sequence']}")

# ②Text Generation: 다음 토큰을 이어 생성 (Decoder-only 계열 GPT-2)
gen = pipeline("text-generation", model="gpt2")
out = gen("The Transformer uses self-", max_new_tokens=20, do_sample=False)
print("\nGPT-2 생성:", out[0]["generated_text"])
```

**5단계 — 검증(기대 출력)**
- `attention_heatmap.png` 파일이 생성되고, 대각선 아래쪽만 색이 칠해짐.
- `"원합니다"` 행에서 `"환불"` 열의 가중치가 상대적으로 높게 나오는 경향 관찰(초기화 시드에 따라 다를 수 있음 — **이것이 "학습된 가중치와 랜덤 가중치의 차이"를 토론하는 포인트**).
- `bert-base-multilingual-cased`가 `[MASK]`에 그럴듯한 다국어 토큰을 제안함.

**6단계 — 막힐 때 체크리스트**
- [ ] `matplotlib` 한글 깨짐 → `plt.rcParams['font.family'] = 'Malgun Gothic'` (Windows) 또는 `'AppleGothic'`(macOS) 추가.
- [ ] `gpt2` 다운로드 실패/게이트 오류 → `distilgpt2`로 교체하거나 `HF_TOKEN` 설정(`huggingface_hub.login()`).
- [ ] `np.exp` 오버플로 경고 → `softmax`에서 `x - np.max(x)`를 **반드시** 먼저 빼십시오.
- [ ] 행 합이 1이 아님 → 마스킹을 Softmax **이후**에 적용했는지 확인.

---

### 실습 3: OpenAI API 호출·스트리밍·다중 턴·비용 계산기 (D43, 4시간)

**목표:** 최신 `openai` SDK로 5가지 핵심 패턴(기본 호출, 스트리밍, 다중 턴, temperature 실험, 토큰 비용 계산)을 구현하고, Ollama 로컬 전환까지 확인한다.

**준비물:** `.env`의 `OPENAI_API_KEY`, `openai>=1.60`, `python-dotenv`, `tiktoken`. (Ollama는 선택)

**1단계 — `openai_api_lab.py` 작성 (완성 코드)**
```python
"""D43 실습: OpenAI 최신 SDK 5가지 패턴"""
import csv
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = "gpt-4o-mini"

# 1) 기본 호출
def basics() -> None:
    res = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "너는 친절한 한국어 AI 강사다. 답변은 2문장으로 제한한다."},
            {"role": "user", "content": "Transformer가 무엇인지 설명해 줘."},
        ],
        temperature=0.2,
        max_tokens=200,
    )
    print("[1) 기본 호출]", res.choices[0].message.content)
    print("   usage:", res.usage)

# 2) 스트리밍
def streaming() -> None:
    print("[2) 스트리밍] ", end="", flush=True)
    stream = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": "NLP 발전 흐름을 4단계로 요약해 줘."}],
        stream=True,
        stream_options={"include_usage": True},
        temperature=0.2,
    )
    usage = None
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
        if chunk.usage is not None:
            usage = chunk.usage
    print(f"\n   스트리밍 usage: {usage}")

# 3) 다중 턴 대화 (히스토리를 리스트로 직접 유지)
def multi_turn() -> None:
    history = [
        {"role": "system", "content": "너는 주문 상담 봇이다. 답은 한 문장으로 한다."},
    ]
    for user_msg in ["주문 번호는 A-100입니다.", "제 주문 번호가 뭐였죠?"]:
        history.append({"role": "user", "content": user_msg})
        res = client.chat.completions.create(model=MODEL, messages=history, temperature=0)
        answer = res.choices[0].message.content
        print(f"[3) 다중 턴] Q: {user_msg} → A: {answer}")
        history.append({"role": "assistant", "content": answer})

# 4) temperature 실험: 같은 질문을 서로 다른 온도로 3회 호출
def temperature_experiment() -> None:
    question = "AI 서비스 개발자가 가장 먼저 배워야 할 역량 한 가지를 말해 줘."
    for temp in [0.0, 0.7, 1.2]:
        res = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": question}],
            temperature=temp,
            max_tokens=100,
            seed=42,
        )
        print(f"[4) temp={temp}] {res.choices[0].message.content.strip()}")

# 5) Responses API 맛보기
def responses_api() -> None:
    res = client.responses.create(
        model=MODEL,
        input="코사인 유사도를 한 줄로 정의해 줘.",
    )
    print("[5) Responses API]", res.output_text)

if __name__ == "__main__":
    basics()
    print()
    streaming()
    print()
    multi_turn()
    print()
    temperature_experiment()
    print()
    responses_api()
```

**2단계 — `cost_calculator.py` 작성 (토큰 사용량 로깅 + 비용 계산)**
```python
"""D43 실습: 토큰 사용량을 CSV로 기록하고 USD 비용을 계산"""
import csv
import os
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
import tiktoken

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 교육용 예시 단가 (USD / 1M tokens). 실제 청구 전 공식 가격표 확인 필수!
PRICING = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
}

def calc_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    p_in, p_out = PRICING[model]
    return (prompt_tokens / 1_000_000) * p_in + (completion_tokens / 1_000_000) * p_out

def run_and_log(system: str, user: str, model: str = "gpt-4o-mini") -> float:
    enc = tiktoken.encoding_for_model(model)
    estimated_in = len(enc.encode(system + user))
    res = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.1,
        max_tokens=300,
    )
    u = res.usage
    cost = calc_cost(model, u.prompt_tokens, u.completion_tokens)
    row = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "model": model,
        "est_input_tokens": estimated_in,
        "prompt_tokens": u.prompt_tokens,
        "completion_tokens": u.completion_tokens,
        "total_tokens": u.total_tokens,
        "cost_usd": f"{cost:.8f}",
    }
    with open("usage_log.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if f.tell() == 0:
            w.writeheader()
        w.writerow(row)
    print(row)
    return cost

if __name__ == "__main__":
    total = 0.0
    for text in [
        "환불 부탁드립니다.",
        "죄송하지만 지난주 결제한 상품이 파손되어 도착해 교환 또는 환불을 요청드립니다.",
    ]:
        total += run_and_log("너는 간결한 고객 상담원이다.", text)
    print(f"누적 비용: {total:.8f} USD")
```

**3단계 — Ollama 로컬 전환 확인(선택)**
```bash
ollama pull qwen2.5:7b
ollama serve
```
```python
# ollama_local_demo.py
import os
from openai import OpenAI
client = OpenAI(base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"), api_key="ollama")
res = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=[{"role": "user", "content": "코사인 유사도를 한국어로 두 문장으로 설명해 줘."}],
)
print(res.choices[0].message.content)
```

**4단계 — 실행**
```bash
python openai_api_lab.py
python cost_calculator.py
python ollama_local_demo.py
```

**5단계 — 검증(기대 출력)**
- 스트리밍은 한 글자씩 실시간 출력되고 마지막에 `usage`가 표시됨.
- 다중 턴에서 두 번째 질문에 `"A-100"`을 기억해 답함.
- `temperature=0.0`은 `seed=42`로 재현 가능한 반면 `1.2`는 표현이 더 다양함.
- `usage_log.csv`에 `est_input_tokens`와 실제 `prompt_tokens`가 기록되어 **한글 추정 오차**를 비교할 수 있음.

**6단계 — 막힐 때 체크리스트**
- [ ] `AuthenticationError 401` → `.env` 키 오타, 앞뒤 공백, 만료 여부 확인.
- [ ] `RateLimitError 429` → 호출 간격 두기, `max_tokens` 줄이기, 재시도 백오프 적용.
- [ ] `RuntimeError: Event loop is closed` → 스트림을 `with` 블록으로 감싸거나 동기/비동기 클라이언트 혼용 금지.
- [ ] `ConnectionError` (Ollama) → `ollama serve` 프로세스와 `/v1` 경로 확인.

---

### 실습 4: LCEL 체인 3종 + 구조화 출력 + 세션 메모리 (D44~D45, 8시간)

**목표:** `prompt | model | parser`로 요약·번역·감성분석 체인을 만들고, Pydantic 구조화 출력과 `session_id` 기반 다중 턴 대화를 구현한다.

**준비물:** `langchain-openai`, `langchain-core`, `pydantic`, `python-dotenv`.

**1단계 — `lcel_chains.py` 작성 (D44, 완성 코드)**
```python
"""D44 실습: LCEL 요약 / 번역 / 감성분석 체인 + invoke / batch / stream"""
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
model = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=os.getenv("OPENAI_API_KEY"))
parser = StrOutputParser()

summarize_prompt = ChatPromptTemplate.from_messages([
    ("system", "너는 뉴스 편집자다. 입력 기사를 한국어 3줄 불릿으로 요약한다."),
    ("user", "기사:\n{article}"),
])
translate_prompt = ChatPromptTemplate.from_messages([
    ("system", "너는 전문 번역가다. 원문의 뉘앙스를 살려 {target_lang}로만 번역한다. 설명을 붙이지 않는다."),
    ("user", "{text}"),
])
sentiment_prompt = ChatPromptTemplate.from_messages([
    ("system", "다음 텍스트의 감정을 positive / neutral / negative 중 하나로만 답한다."),
    ("user", "{text}"),
])

summarize_chain = summarize_prompt | model | parser
translate_chain = translate_prompt | model | parser
sentiment_chain = sentiment_prompt | model | parser

ARTICLES = [
    "SKALA가 20주 800시간 규모의 생성형 AI 개발자 양성 과정을 개설했다. "
    "실습 비중이 높고 LLM·RAG·Agent까지 아우르는 커리큘럼이 특징이다.",
    "일부 클라우드 서비스에서 장시간 장애가 발생해 다수 기업의 API 호출이 지연됐다. "
    "사업자는 원인을 분석하고 복구 완료를 발표했다.",
]

if __name__ == "__main__":
    print("=== invoke (요약) ===")
    print(summarize_chain.invoke({"article": ARTICLES[0]}))

    print("\n=== batch (감성분석 2건 병렬) ===")
    print(sentiment_chain.batch([{"text": a} for a in ARTICLES]))

    print("\n=== stream (영문 번역) ===")
    for token in translate_chain.stream({"text": ARTICLES[0], "target_lang": "English"}):
        print(token, end="", flush=True)
    print()
```

**2단계 — `structured_news.py` 작성 (D45, Pydantic 구조화 출력)**
```python
"""D45 실습: Pydantic 스키마로 뉴스 요약 + 키워드 JSON 추출"""
import os
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

class NewsInsight(BaseModel):
    summary: str = Field(description="한국어 2~3문장 요약")
    sentiment: Literal["positive", "neutral", "negative"] = Field(description="기사 감성")
    keywords: list[str] = Field(description="핵심 키워드 3~5개", min_length=3, max_length=5)
    category: Literal["AI", "장애", "비즈니스", "기타"] = Field(description="기사 분류")

prompt = ChatPromptTemplate.from_messages([
    ("system", "너는 뉴스 데이터 분석가다. 주어진 스키마에 맞춰 정확히 추출한다."),
    ("user", "다음 기사를 분석하라:\n{article}"),
])
base_model = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))
chain = prompt | base_model.with_structured_output(NewsInsight)

if __name__ == "__main__":
    article = (
        "SKALA가 생성형 AI 서비스 개발자 양성 과정을 신설하고 첫 수료생 40명을 배출했다. "
        "현장 프로젝트 중심 교육으로 만족도가 높았다는 후속 평가가 공개됐다."
    )
    result = chain.invoke({"article": article})
    print(result.model_dump_json(indent=2, ensure_ascii=False))
    assert 3 <= len(result.keywords) <= 5
    assert result.sentiment in ("positive", "neutral", "negative")
```

**3단계 — `session_chat.py` 작성 (D45, 세션별 다중 턴 대화)**
```python
"""D45 실습: session_id별 InMemoryChatMessageHistory로 메모리 유지"""
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
model = ChatOpenAI(model="gpt-4o-mini", temperature=0.3, api_key=os.getenv("OPENAI_API_KEY"))

prompt = ChatPromptTemplate.from_messages([
    ("system", "너는 친절한 스터디 멘토다. 이전 대화를 기억하고 한국어로 간결히 답한다."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])
chain = prompt | model | StrOutputParser()

# 세션별 히스토리를 보관하는 전역 저장소 (프로세스 수명 동안 유지)
store: dict[str, InMemoryChatMessageHistory] = {}

def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]

chat_with_history = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)

if __name__ == "__main__":
    config_a = {"configurable": {"session_id": "student-A"}}
    config_b = {"configurable": {"session_id": "student-B"}}

    print("A:", chat_with_history.invoke({"input": "내 목표는 AI 서비스 개발자야."}, config=config_a))
    print("A:", chat_with_history.invoke({"input": "내 목표가 뭐였지?"}, config=config_a))
    print("B:", chat_with_history.invoke({"input": "내 목표가 뭐였지?"}, config=config_b))
    print("A 히스토리 메시지 수:", len(get_session_history("student-A").messages))
    print("B 히스토리 메시지 수:", len(get_session_history("student-B").messages))
```

**4단계 — `RunnableParallel`·`RunnablePassthrough` 응용 (미니 프로젝트 준비)**
```python
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda

# 요약과 감성분석을 동시에 수행하고 원문도 함께 반환
combined = RunnableParallel(
    original=RunnablePassthrough(),
    summary=summarize_chain,
    sentiment=sentiment_chain,
)
print(combined.invoke(ARTICLES[0])["sentiment"])
```

**5단계 — 검증(기대 출력)**
- `lcel_chains.py`: 요약 3줄, 감성 리스트 `["positive", "negative"]`, 영문 번역이 스트리밍됨.
- `structured_news.py`: `summary`, `sentiment`, `keywords`(3~5개), `category`를 가진 JSON이 **코드 블록 없이** 출력됨.
- `session_chat.py`: `student-A`는 "AI 서비스 개발자"를 기억하고, `student-B`는 모른다고 답함. A 히스토리는 4개(2 user + 2 assistant), B는 2개(1 user + 1 assistant).

**6단계 — 막힐 때 체크리스트**
- [ ] `KeyError: 'history'` → `MessagesPlaceholder(variable_name="history")`와 `history_messages_key="history"` 이름 일치 확인.
- [ ] 세션이 섞임 → `config`딕셔너리를 매 호출마다 **새로** 만들고 `session_id`를 확인.
- [ ] `with_structured_output`에서 `BadRequestError` → `temperature=0`, 모델이 `gpt-4o-mini` 이상인지, Pydantic 필드에 `description`이 있는지 확인.
- [ ] `.batch()`가 느림 → 기본 `max_concurrency` 조정 또는 `max_workers` 지정.

---

## 5. 미니 프로젝트 / 종합 과제

### 과제명: **AI 기술 뉴스 인사이트 어시스턴트 (CLI 버전)**

**목표:** 이번 주에 배운 LCEL·구조화 출력·메모리·OpenAI API 비용 계산을 하나의 프로그램으로 통합해, 기술 뉴스 기사를 입력받아 **요약·번역·감성/키워드 추출·후속 질문 대화**를 제공하는 서비스를 완성합니다. 10주차에서는 이 프로젝트에 RAG를 붙여 확장합니다.

### 필수 요구사항 (5개)

1. `python-dotenv` + `os.getenv("OPENAI_API_KEY")`로 키를 로드하고, `.env`가 `.gitignore`에 등록되어 있을 것.
2. `ChatPromptTemplate | ChatOpenAI | StrOutputParser` LCEL 체인을 **최소 3개**(요약/번역/감성) 구현할 것.
3. Pydantic `BaseModel` + `with_structured_output`으로 `summary`, `sentiment(Literal)`, `keywords(3~5개)`를 검증된 JSON으로 반환할 것.
4. `RunnableWithMessageHistory` + `InMemoryChatMessageHistory`로 `session_id`별 대화 이력을 분리하고, 최소 3턴 대화가 유지됨을 시연할 것.
5. 모든 호출의 `usage`를 `usage_log.csv`에 기록하고 누적 USD 비용을 계산해 출력할 것(단가 표는 주석에 출처 명시).

### 도전 요구사항 (2개)

1. `RunnableParallel`로 요약·감성·키워드를 **동시에** 실행해 응답 지연을 줄이고, 실행 시간을 측정해 병렬/직렬 비교표를 작성할 것.
2. `Ollama`(`http://localhost:11434/v1`)로 전환 가능한 `--local` 플래그를 추가해, 동일 질문의 품질·속도·비용을 OpenAI와 비교할 것.

### 제출물

| 항목 | 내용 |
|---|---|
| GitHub 주소 | `week09-llm-langchain` 저장소 링크 (`.env` 미포함 확인) |
| README 항목 | 환경 설치(`requirements.txt`), `.env.example`, 실행 명령, 아키텍처(LCEL 파이프라인 ASCII), 샘플 출력 3건, 비용 로그 요약, 회고 |
| 시연 방법 | `python app.py --article samples/news01.txt --session demo-1` 실행 후 3턴 대화 + `usage_log.csv` 확인 |
| 제출 기한 | **D45 오후 17:00** (리뷰·회고 시간 전) |

### 평가표 (100점)

| 평가 항목 | 배점 | 채점 기준 |
|---|---|---|
| API 키 보안·환경 설정 | 15 | `.env` 분리, `.gitignore`, `requirements.txt` 재현성 |
| LCEL 체인 구성(3종) | 20 | `prompt \| model \| parser` 준수, 변수 바인딩 정확성 |
| 구조화 출력 | 20 | Pydantic 스키마·`Literal` 제약, 검증 통과 JSON |
| 세션별 대화 메모리 | 20 | `session_id` 격리, 3턴 이상 맥락 유지 |
| 비용 계산·로깅 | 15 | `usage` 정확 집계, 단가 근거 주석 |
| 코드 품질·예외 처리 | 10 | 타입 힌트, `try/except`, 가독성 |
| **합계** | **100** | |

### 참고용 핵심 뼈대 코드 (시작 구조 — 정답 아님)

```python
# app.py — 직접 완성해 보십시오
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

load_dotenv()
model = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=os.getenv("OPENAI_API_KEY"))

# TODO 1: 요약 / 번역 / 감성 프롬프트를 정의하고 LCEL 체인을 조립하십시오.
# TODO 2: Pydantic NewsInsight 스키마를 정의해 with_structured_output 체인을 만드십시오.
# TODO 3: store 딕셔너리와 get_session_history()를 구현해 RunnableWithMessageHistory를 감싸십시오.
# TODO 4: while 루프로 사용자 입력을 받다가 "exit" 종료, usage 로그를 남기십시오.

def main() -> None:
    session_id = input("session_id 입력: ").strip() or "default"
    # ... 직접 완성 ...

if __name__ == "__main__":
    main()
```

---

## 6. 복습 퀴즈 (10문항)

> **Q1.** NLP 발전 순서로 옳은 것은?  
> A. Rule → Word2Vec/RNN → 통계 → Transformer → LLM  
> B. Rule → 통계 → Word2Vec/RNN → Transformer → LLM  
> C. 통계 → Rule → Transformer → RNN → LLM  
> D. Word2Vec → Rule → 통계 → LLM → Transformer

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
규칙 기반(사람이 문법·사전을 직접 기술) → 통계적 NLP(n-gram 확률 추정) → 신경망 기반 분산 표현(Word2Vec)과 순차 모델(RNN/LSTM) → Self-Attention 기반 Transformer → 대규모 사전학습 LLM 순서입니다. A는 통계와 Word2Vec 순서가 바뀌었고, Transformer가 RNN보다 *이전*에 나온 C·D는 시대 순서가 틀렸습니다.

</details>

> **Q2.** 한글 문장이 같은 의미의 영문보다 API 비용이 더 높게 나오는 주된 이유는?  
> A. 한글은 UTF-8에서 문자당 바이트가 더 많아 BPE 토큰 수가 늘어나기 때문  
> B. OpenAI가 한국어에 별도 할증 요금을 부과하기 때문  
> C. 한글 임베딩 차원이 영어보다 2배 크기 때문  
> D. `temperature`가 자동으로 상승하기 때문

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
BPE는 UTF-8 바이트에서 출발해 자주 나오는 쌍을 병합합니다. 한 글자가 3바이트이고 조사·어미 변화가 많아, 동일 의미를 표현할 때 영문 대비 토큰 수가 2~4배까지 늘어날 수 있습니다. 과금은 **토큰 수** 기준이므로 입력 비용이 증가합니다. 할증 요금이나 차원 차이는 존재하지 않습니다.

</details>

> **Q3.** 코사인 유사도 `cos(a, b)`의 값 범위와, 벡터의 크기를 정규화했을 때 내적과의 관계로 옳은 것은?  
> A. `0~1`, 정규화 후에도 내적과 코사인은 다르다  
> B. `-1~1`, L2 정규화하면 `a·b == cos(a, b)`이다  
> C. `-∞~∞`, 크기를 나누면 항상 1이 된다  
> D. `0~100`, 백분율로 해석한다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
코사인 유사도는 두 벡터의 **방향**만 비교하므로 `-1 ~ 1`입니다. 각 벡터를 L2 정규화(`||a|| = ||b|| = 1`)하면 분모가 1이 되어 `a·b = cos(a, b)`가 성립합니다. 벡터 DB가 내적(Inner Product) 인덱스를 빠르게 쓰는 이유이기도 합니다.

</details>

> **Q4.** Scaled Dot-Product Attention에서 `QKᵀ`를 `√d_k`로 나누는 목적은?  
> A. 계산량을 줄이기 위해  
> B. 내적 분산이 커져 Softmax가 포화되는 것을 막기 위해  
> C. 미래 토큰을 가리기 위해  
> D. 헤드 수를 늘리기 위해

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`d_k`가 커질수록 독립 차원의 곱이 누적되어 내적의 분산이 `d_k`에 비례해 커집니다. 그대로 Softmax에 넣으면 한 원소가 압도적으로 커져 **gradient가 거의 0이 되는 포화**가 발생합니다. `√d_k`로 나누면 분산이 1 근처로 안정화됩니다. 미래 토큰 차단은 **Causal Mask(`-inf`)**의 역할입니다.

</details>

> **Q5.** Decoder-only LLM에서 Causal Mask를 적용하는 위치로 옳은 것은?  
> A. Softmax 계산 **이후**에 미래 가중치를 0으로 곱한다  
> B. Embedding 테이블 조회 전에 적용한다  
> C. Softmax 계산 **직전**에 미래 score에 `-inf`를 더한다  
> D. FFN 출력에만 적용한다

<details><summary>정답 및 해설 보기</summary>

**정답: C**  
`exp(-inf) = 0`이므로 Softmax **직전**에 `-inf`(구현상 `-1e9`)를 더하면 해당 열의 확률이 정확히 0이 되고, 행의 합은 여전히 1로 유지됩니다. Softmax 이후에 0을 곱하면 정규화가 이미 끝났으므로 행 합이 1보다 작아져 확률 분포가 깨집니다.

</details>

> **Q6.** 다음 코드의 출력은? (SF는 `d_model=8, h=4`인 Multi-Head Attention이라고 가정)
> ```python
> scores = Q @ K.swapaxes(-1, -2)   # Q, K: shape (2, 4, 5, 2)
> ```
> `scores.shape`은?  
> A. `(2, 4, 5, 5)`  B. `(2, 4, 2, 2)`  C. `(2, 4, 5, 2)`  D. `(5, 5)`

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
배치 `B=2`, 헤드 `h=4`, 길이 `L=5`, `d_k = d_model / h = 2`입니다. `(2, 4, 5, 2) @ (2, 4, 2, 5)` → `(2, 4, 5, 5)`가 됩니다. 마지막 두 차원만 전치(`swapaxes(-1, -2)`)해야 헤드·배치 축이 섞이지 않습니다.

</details>

> **Q7.** API 키 관리로 가장 안전한 방법은?  
> A. `config.py`에 문자열로 저장 후 GitHub에 커밋  
> B. `.env`에 저장하고 `.gitignore`에 `.env`를 추가해 `.env.example`만 공유  
> C. 프롬프트에 키를 넣어 모델에게 전달  
> D. 브라우저 콘솔에 출력해 두기

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`load_dotenv()`로 `.env`를 읽고 `os.getenv("OPENAI_API_KEY")`로 주입하는 것이 표준입니다. `.env`는 반드시 git에서 제외하고, 팀에는 값이 비어 있는 `.env.example`만 배포합니다. 이미 커밋된 키는 히스토리 삭제로 안전해지지 않으므로 **즉시 재발급**해야 합니다.

</details>

> **Q8.** LCEL 체인에서 `AIMessage` 객체 대신 최종 문자열을 받으려면 어떤 컴포넌트를 마지막에 붙여야 하는가?  
> A. `ChatPromptTemplate`  B. `StrOutputParser`  C. `RunnablePassthrough`  D. `InMemoryChatMessageHistory`

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`ChatOpenAI`의 출력은 `AIMessage`입니다. `StrOutputParser()`는 `AIMessage.content`를 꺼내 `str`로 반환합니다. 따라서 `prompt | model | StrOutputParser()`가 가장 기본적인 LCEL 패턴입니다. `RunnablePassthrough`는 입력을 그대로 통과시킬 때 씁니다.

</details>

> **Q9.** `RunnableWithMessageHistory`를 사용할 때 대화가 전혀 기억되지 않는 가장 흔한 원인은?  
> A. `get_session_history`가 호출마다 새 `InMemoryChatMessageHistory()`를 반환해서  
> B. `temperature`가 0이라서  
> C. `StrOutputParser`를 붙여서  
> D. `tiktoken` 인코딩이 달라서

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
히스토리 객체는 **`session_id`별로 한 번만 생성해 딕셔너리에 보관**해야 합니다. 매 호출마다 새 객체를 만들면 이전 메시지가 즉시 버려집니다. 또한 프롬프트의 `MessagesPlaceholder(variable_name="history")`와 `history_messages_key="history"` 이름이 일치해야 합니다.

</details>

> **Q10.** Pydantic 스키마와 `with_structured_output`을 쓸 때 분류 필드를 `str` 대신 `Literal["positive","neutral","negative"]`로 정의하는 이유는?  
> A. 토큰 비용을 0으로 만들기 위해  
> B. 모델이 허용된 라벨 집합 안에서만 값을 생성하게 제약하기 위해  
> C. 스트리밍을 강제하기 위해  
> D. 메모리를 자동으로 초기화하기 위해

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`Literal`은 JSON Schema의 `enum`으로 변환되어 모델 출력 후보를 고정합니다. `str`로 두면 `"긍정"`, `"positive"`, `"호의적"`처럼 표기가 제각각 나와 집계·후속 분기가 깨집니다. `Field(description=...)`과 함께 쓰면 분류 정확도와 안정성이 크게 올라갑니다.

</details>

---

## 7. 다음 주 예고 및 추천 자료

### 다음 주 연결 포인트 (10주차: LangChain 완성과 RAG·Vector DB 1)

이번 주 만든 **LCEL 조립 감각**은 그대로 10주차로 이어집니다. 다음 주에는 `RunnablePassthrough.assign`과 `RunnableParallel`에 **검색기(retriever)**를 끼워 넣어 RAG 체인을 완성하고, 문서 로딩 → 청킹 → 임베딩 → **Chroma 영구 저장** → 출처(source, page)가 포함된 답변 생성까지 구현합니다. 또한 Few-shot 프롬프트, fallbacks·retry, LangSmith 디버깅을 익혀 **대화형 여행 플래너/스터디 멘토 챗봇(Streamlit UI)**을 완성합니다. 이번 주 `session_chat.py`의 세션 메모리 패턴이 그대로 재사용됩니다.

### 추천 공식 자료

| 자료 | 주소 | 활용 포인트 |
|---|---|---|
| OpenAI API Docs | https://platform.openai.com/docs | Chat Completions / Responses / Structured Outputs / Pricing |
| LangChain Python 문서 (LCEL) | https://python.langchain.com/docs/concepts/lcel/ | `\|` 파이프라인, `RunnableParallel`, `RunnableWithMessageHistory` |
| LangChain API 레퍼런스 | https://python.langchain.com/api_reference/ | 클래스별 정확한 import 경로 확인 |
| Hugging Face transformers | https://huggingface.co/docs/transformers/index | `pipeline`, 토크나이저, 모델 카드 |
| Ollama | https://ollama.com/library | 로컬 모델 목록·한국어 모델(`qwen2.5` 등) |

### 주차 이동

- **이전 주차:** [08주차: 머신러닝과 딥러닝](./08주차_머신러닝과_딥러닝.md)
- **다음 주차:** [10주차: LangChain 완성과 RAG·Vector DB 1](./10주차_LangChain_완성과_RAG_VectorDB_1.md)
