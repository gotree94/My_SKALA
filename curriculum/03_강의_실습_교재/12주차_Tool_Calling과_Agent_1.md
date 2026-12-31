# 12주차: Tool Calling과 Agent 1

> **소속 영역:** 고도화 (120시간 중 12주차 40시간)  
> **주차 시간:** 40시간 (오전 3h = 퀴즈 0.5h + 이론 2.5h / 오후 5h = 실습 4h + 리뷰·회고 1h)  
> **과목 배분:** Tool Calling 16시간 + Agent 24시간 = **합계 40시간**  
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)

---

## 1. 학습 개요

지금까지의 LLM은 **"읽고 답하는"** 존재였습니다. 9~11주차의 프롬프트·RAG는 정보를 외부에서 가져오되, 시스템 상태를 바꾸거나 계산·조회를 직접 수행하지는 않았습니다. 이번 주부터 LLM은 **"도구를 골라 호출하는"** 존재가 됩니다.

D56~D57은 **Tool Calling의 내부 원리**를 먼저 완전히 이해하는 시간입니다. LangChain에 손을 대지 않고 **순수 OpenAI SDK**로 `tools` → `tool_calls` → 함수 실행 → `role: "tool"` 메시지 → 최종 답변의 5단계를 while 루프로 직접 구현한 뒤, SQLite 주문 DB에 연결해 자연어로 실제 데이터를 조회합니다. D58~D60은 그 도구들을 **Agent(계획·실행·관찰 루프)**와 **LangGraph `StateGraph`**로 엮어, 상담 의도별 분기·대화 스레드 유지·민감 작업 전 사용자 승인(HITL)까지 구현합니다.

"LLM이 함수를 실행한다"는 표현은 정확하지 않습니다. **LLM은 함수를 실행하지 않고, '이 함수를 이 인자로 호출해 달라'는 JSON 요청을 반환할 뿐**입니다. 실제 실행은 우리가 작성한 코드의 몫이며, 그 경계를 아는 것이 안전한 AI 서비스의 출발점입니다.

### 학습 목표

1. Tool Calling 5단계 흐름과 Tool Schema(`name`, `description`, `parameters` JSON Schema), `tool_choice`를 설명할 수 있다.
2. LangChain 없이 **순수 OpenAI Python SDK**로 `while` 루프 기반 Tool Calling 엔진(계산기·단위변환)을 직접 구현할 수 있다.
3. parallel tool calls·다중 턴 처리, 도구 description 작성 원칙, 파라미터 검증·예외 전달, 최소 권한·SQL 바인딩·실행 한도 등 보안 수칙을 적용할 수 있다.
4. SQLite 샘플 주문 DB(`customers`, `products`, `orders`)를 만들고 주문 상태·배송 지연·고객별 합계 조회 도구를 자연어 질의에 연결할 수 있다(LangChain `@tool`+`bind_tools` 병기).
5. Chain과 Agent의 차이, ReAct(Thought-Action-Observation) 트레이스를 이해하고 최신 `langchain.agents.create_agent`로 멀티 도구 Agent를 구현·관찰할 수 있다.
6. LangGraph `StateGraph`·`TypedDict` State·조건부 엣지·Reducer·`recursion_limit`과 `MemorySaver`/`thread_id`, `interrupt`+`Command(resume=...)` 기반 HITL 상담 Agent를 구현할 수 있다.

### 선수 지식

| 선수 지식 | 확인 포인트 | 대비 방법 |
|---|---|---|
| OpenAI SDK 메시지 구조 | `role`, `content`, `tool_calls`, `tool_call_id` | 9주차 D43 |
| JSON Schema 기초 | `type`, `properties`, `required`, `enum` | 9주차 Pydantic |
| LCEL·`ChatOpenAI` | `.invoke()`, `.stream()`, `AIMessage.tool_calls` | 9~10주차 |
| SQLite / SQL | `CREATE TABLE`, `INSERT`, `SELECT`, `WHERE` | 5~8주차 SQL·SW 기초 |
| Python 타입 힌트 | `TypedDict`, `Annotated`, `Literal` | 1~3주차 |

### 핵심 키워드

`Tool Calling` · `Function Calling` · `Tool Schema` · `tool_choice` · `tool_calls` · `role: "tool"` · `parallel tool calls` · `SQL Parameter Binding` · `Least Privilege` · `SQLite` · `@tool` · `bind_tools` · `AI Agent` · `Planning` · `ReAct` · `Thought-Action-Observation` · `create_agent` · `create_react_agent` · `StateGraph` · `START` · `END` · `add_conditional_edges` · `TypedDict` · `Annotated` · `add_messages` · `operator.add` · `Reducer` · `recursion_limit` · `MemorySaver` · `thread_id` · `interrupt` · `Command(resume=...)` · `HITL` · `Guardrails`

### 이번 주 최종 산출물

- `week12-agent` 저장소: 순수 SDK Tool Calling 엔진, SQLite 주문 조회 도구 3종, 멀티 도구 Agent, **LangGraph 상담 라우팅 Agent(분기 + 메모리 + 환불 승인 HITL)**, 보안 체크리스트 문서.

---

## 2. 주차 시간표 (40시간)

하루 8시간 = **오전 3h(퀴즈 0.5h + 이론 2.5h)** + **오후 5h(실습 4h + 리뷰·회고 1h)** 입니다.

| 일차 | 과목(시간) | 오전 3h (퀴즈 0.5h + 이론 2.5h) | 오후 5h (실습 4h + 리뷰·회고 1h) | 일일 산출물 |
|---|---|---|---|---|
| **D56** | Tool Calling 8h | Function/Tool Calling 개념(LLM은 함수를 직접 실행하지 않고 호출 요청 반환), Tool Schema(name, description, parameters JSON Schema), 호출 흐름 5단계(메시지→`tool_calls`→함수 실행→`role:'tool'` 메시지→최종 답변) | OpenAI Python SDK로 `tools`·`tool_choice`·`tool_calls`를 직접 다뤄 while 루프로 Tool Calling 직접 구현(계산기·단위변환 함수 포함 — 순수 SDK로 내부 원리 완전 이해) | `sdk_tool_loop.py`, 호출 트레이스 로그 |
| **D57** | Tool Calling 8h | multi-turn·parallel tool calls, 도구 description 작성 원칙, 파라미터 검증·도구 예외 처리(`try/except` 후 실패 결과를 tool 메시지로 전달), 보안(읽기 전용 DB 계정, 파라미터 바인딩 SQL, 실행 횟수·토큰 한도) | **주문 조회 도구 연동 실습**: SQLite 샘플 쇼핑몰 주문 DB(`orders`, `customers`, `products` 생성·샘플 INSERT 코드 포함)를 만들고 '주문 상태 조회', '배송 지연 확인', '고객별 주문 합계 조회' 도구를 구현해 자연어 질문에 자동 답변(LangChain `@tool` + `bind_tools` 병기) | `orders.db`, `order_tools.py`, `order_agent_sdk.py`, `order_agent_langchain.py` |
| **D58** | Agent 8h | AI Agent 개념(LLM+Planning+Memory+Tools, Chain과 Agent 차이), ReAct 패턴(Thought-Action-Observation 루프, 텍스트 예시 트레이스 포함), LangGraph/LangChain Agent 기본(`langchain` 1.x `create_agent` 기준, `model`·`tools`·`system_prompt` 전달 방식) | 검색(가짜 검색 함수)·계산기·파일 읽기·주문 조회 도구를 조합한 Agent를 만들고 `stream`/`invoke` 결과와 중간 tool 메시지를 출력해 추론 과정 관찰 | `multi_tool_agent.py`, `agent_trace.txt` |
| **D59** | Agent 8h | LangGraph 핵심(`StateGraph`, `TypedDict` State, 노드·엣지, `add_conditional_edges` 조건부 분기, `Annotated`·`operator.add`/`add_messages` Reducer, `recursion_limit` 반복 한계와 루프 탈출) | LangGraph `StateGraph`를 처음부터 직접 코딩해 **상담 라우팅 Agent**(일반 문의→FAQ 답변, 환불 요청→주문 조회 후 환불 판단, 기술 지원→기술 체크리스트 노드로 분기하고 최종 답변 생성) 구현 | `routing_graph.py`, 분기별 실행 로그 |
| **D60** | Agent 8h | 단기 메모리(`MemorySaver` Checkpointer, `thread_id` config)와 장기 메모리(Vector Store 저장 개념), Human-in-the-loop(HITL: 공식 `interrupt` + `Command(resume=...)` 및 승인 대기 로직) 개념, 안전 가드레일 | Checkpointer(`from langgraph.checkpoint.memory import MemorySaver`)로 대화 스레드를 이어가는 코드와, 환불·주문 취소 같은 민감 작업 실행 전 `input()` 또는 승인 플래그로 사용자 확인을 받는 안전한 상담 Agent 루프 구현 | `memory_hitl_agent.py`, 승인/거부 시나리오 로그 |
| **합계** | **Tool Calling 16h + Agent 24h = 40h** | **15h** | **25h** | 상담 Agent 1차 완성 |

---

## 3. 이론 정리 (강의 노트)

### 3.1 Tool Calling 개념과 5단계 호출 흐름

**Tool Calling(구 Function Calling)**은 LLM이 **사용자 요청을 처리하기 위해 어떤 외부 함수를 어떤 인자로 호출해야 하는지 구조화된 JSON으로 알려주는 기능**입니다. LLM은 Python을 실행하지 못하고, DB에 접속하지 못하며, 파일을 쓰지 못합니다. **실제 실행은 반드시 우리 애플리케이션 코드가 수행**합니다.

```text
[1] 사용자 메시지 + tools 스키마 정의 → API 요청
        │
        ▼
[2] LLM 응답: finish_reason="tool_calls", message.tool_calls = [
      {id:"call_abc", function:{name:"get_order_status", arguments:'{"order_id":"A-100"}'}}]
      ⚠ 이 시점엔 아무 함수도 실행되지 않았음!
        │
        ▼
[3] 우리 코드가 tool_calls를 파싱 → 실제 함수 실행 (DB 조회 / 계산 / API 호출)
        │
        ▼
[4] 결과를 {"role":"tool", "tool_call_id":"call_abc", "content":"{...}"} 로 messages에 추가
        │
        ▼
[5] messages 전체를 다시 LLM에 전송 → 자연어 최종 답변 생성
```

| 오해 | 정확한 사실 |
|---|---|
| "모델이 DB를 조회한다" | 모델은 **조회 요청 JSON**만 만든다. 우리 코드가 조회한다. |
| "툴 결과가 곧 답변이다" | 툴 결과는 **tool 메시지**로 주입되고, 모델이 다시 자연어로 정리한다. |
| "툴을 많이 등록할수록 좋다" | 스키마가 컨텍스트를 점유하고 선택 정확도가 떨어진다. **3~10개**가 실무적. |

```python
# 순수 OpenAI SDK로 본 최소 5단계 (D56 실습의 축소판)
import json, os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "도시의 현재 날씨를 조회한다.",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "도시명, 예: 서울"}},
            "required": ["city"],
            "additionalProperties": False,
        },
    },
}]

def get_weather(city: str) -> dict:
    # 실제로는 날씨 API 호출; 여기서는 고정 데이터
    return {"city": city, "temperature_c": 18, "condition": "맑음"}

messages = [
    {"role": "system", "content": "도구 결과를 바탕으로 한국어로 답한다."},
    {"role": "user", "content": "서울 날씨 어때?"},
]
res = client.chat.completions.create(model="gpt-4o-mini", messages=messages, tools=TOOLS)
msg = res.choices[0].message
print("① 모델이 준 tool_calls:", msg.tool_calls)         # [2]
messages.append(msg.model_dump(exclude_none=True))

for tc in msg.tool_calls:                                # [3]
    args = json.loads(tc.function.arguments)
    result = get_weather(**args)
    messages.append({                                    # [4]
        "role": "tool", "tool_call_id": tc.id,
        "content": json.dumps(result, ensure_ascii=False),
    })

final = client.chat.completions.create(model="gpt-4o-mini", messages=messages)  # [5]
print("② 최종 답변:", final.choices[0].message.content)
```

**흔한 실수와 해결법**
- **실수:** `tool_calls`가 있는 응답을 그대로 `final`로 착각해 사용자에게 JSON을 노출. → **해결:** `while msg.tool_calls:` 루프로 모든 호출을 소비한 뒤 최종 응답을 꺼내십시오.
- **실수:** assistant 메시지를 `dict`로, tool 메시지를 객체로 섞어 넣어 400 에러. → **해결:** `msg.model_dump(exclude_none=True)`로 **모두 dict**로 통일하십시오.

---

### 3.2 Tool Schema와 `tool_choice`

도구 정의는 **JSON Schema**입니다. 모델은 이 스키마만 보고 "*언제* 이 도구를 쓸지"와 "*무엇을* 인자로 넣을지" 판단하므로, 스키마 품질이 곧 에이전트 품질입니다.

| 필드 | 의미 | 작성 팁 |
|---|---|---|
| `name` | 함수 식별자 | 영문 snake_case, `get_order_status`처럼 **동사+대상** |
| `description` | 호출 조건·부수 효과 | "언제 써야 하는지" + "읽기 전인지 쓰기인지" 명시 |
| `parameters` | 인자 JSON Schema | `type`, `properties`, `required`, `enum`, `additionalProperties: false` |
| `strict` (선택) | Structured Outputs 모드 | `True`면 스키마를 엄격히 강제(지원 모델 확인) |

| `tool_choice` | 동작 | 사용 시점 |
|---|---|---|
| `"auto"` (기본) | 모델이 도구 사용 여부를 판단 | 일반적 대화 |
| `"none"` | 도구 절대 금지 | 프롬프트 인젝션 위험 구간, 요약만 수행 |
| `"required"` | **반드시** 하나 이상의 도구 호출 | 도구 결과가 필수인 워크플로우 |
| `{"type": "function", "function": {"name": "..."}}` | 지정 도구 강제 | 단일 단계 파이프라인 |

```python
TOOLS = [{
    "type": "function",
    "function": {
        "name": "calculate_order_total",
        "description": "주문 ID로 총 결제 금액을 조회한다. 읽기 전용이며 상태를 변경하지 않는다.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "pattern": "^[A-Z]-\\d{3}$",   # 예: A-100
                    "description": "주문 번호 (예: A-100)",
                },
                "include_tax": {"type": "boolean", "description": "부가세 포함 여부"},
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
}]
```

**흔한 실수와 해결법**
- **실수:** `description`이 `"주문 조회"` 한 줄뿐이라 모델이 배송 지연 질문에도 엉뚱한 도구를 고름. → **해결:** "언제 사용 / 어떤 정보 반환 / 사용 금지 조건"을 2~3문장으로 적으십시오.
- **실수:** `additionalProperties`를 열어 둬 모델이 `{"order_no": ...}` 같은 오타 키를 보냄. → **해결:** `additionalProperties: False`와 `required`로 계약을 조이십시오.

---

### 3.3 multi-turn과 parallel tool calls

**parallel tool calls**는 모델이 **한 응답에서 여러 `tool_calls`를 동시에** 반환하는 기능입니다. 예컨대 `"A-100과 B-200 주문 상태를 같이 알려줘"`면 두 개의 `tool_call_id`가 한 번에 옵니다. **순서가 중요합니다**: 각 `tool` 메시지는 **정확히 대응하는 `tool_call_id`**를 가져야 합니다.

```text
assistant 메시지 (tool_calls 2개):
  ├─ call_1 → get_order_status({"order_id": "A-100"})
  └─ call_2 → get_order_status({"order_id": "B-200"})
tool 메시지 2개 (순서·ID 매칭):
  ├─ {"role":"tool", "tool_call_id":"call_1", "content":"..."}
  └─ {"role":"tool", "tool_call_id":"call_2", "content":"..."}
```

**multi-turn**에서는 이전 턴의 `assistant(tool_calls)` + `tool(결과)` + `assistant(최종답변)` 메시지가 **모두** `messages`에 남아 다음 턴의 문맥이 됩니다. 대화가 길어지면 토큰이 폭증하므로, 오래된 tool 결과만 요약·삭제하는 **히스토리 압축**이 필요합니다.

```python
def run_tool_loop(client, messages, tools, dispatch, max_steps: int = 6):
    """multi-turn + parallel tool calls 공통 엔진 (D56~D57 재사용)"""
    for step in range(max_steps):
        res = client.chat.completions.create(
            model="gpt-4o-mini", messages=messages, tools=tools, tool_choice="auto",
        )
        msg = res.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))
        if not msg.tool_calls:
            return msg.content, step + 1
        for tc in msg.tool_calls:                    # parallel: 1개 이상
            args = json.loads(tc.function.arguments)
            result = dispatch(tc.function.name, args)
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,               # 반드시 1:1 매칭
                "content": json.dumps(result, ensure_ascii=False, default=str),
            })
    raise RuntimeError(f" Tool Calling이 {max_steps}회를 초과해 루프를 종료했습니다.")
```

**흔한 실수와 해결법**
- **실수:** `tool_call_id`를 모든 툴 메시지에 같은 값으로 넣음 → 400 `An assistant message with 'tool_calls' must be followed by tool messages responding to each 'tool_call_id'`.
- **실수:** 루프 탈출 조건이 없어 무한 호출·비용 폭탄. → **해결:** `max_steps`(실행 횟수 상한)와 `max_tokens`를 **항상** 두십시오.

---

### 3.4 도구 설계 원칙, 파라미터 검증, 예외 처리

**좋은 도구 description 체크리스트**

1. **행동 조건**: "주문 번호가 주어졌을 때", "배송 지연 여부를 확인할 때"처럼 트리거 상황을 적는다.
2. **부수 효과 명시**: "(읽기 전용)" / "(결제·환불을 실제로 실행함)"을 반드시 구분한다.
3. **반환 형식 힌트**: "주문 상태·결제 금액·예상 배송일을 JSON으로 반환"이라고 적는다.
4. **금지 범위**: "다른 고객의 주문은 조회하지 않는다" 같은 권한 경계를 적는다.

**파라미터 검증과 실패 전달**

도구 내부에서 `try/except`로 예외를 잡고, **예외를 그대로 던지지 말고 실패 결과를 `tool` 메시지로 돌려보내십시오.** 그래야 모델이 "주문번호를 다시 확인해 달라"거나 "찾을 수 없다고 정중히 사과"하는 자연스러운 복구가 가능합니다.

```python
def safe_dispatch(name: str, args: dict) -> dict:
    try:
        if name == "get_order_status":
            order_id = str(args.get("order_id", "")).strip()
            if not order_id:
                return {"ok": False, "error": "order_id가 비어 있습니다. 주문 번호를 다시 물어보세요."}
            return {"ok": True, "data": lookup_order(order_id)}
        return {"ok": False, "error": f"알 수 없는 도구: {name}"}
    except KeyError as e:
        return {"ok": False, "error": f"필수 인자가 없습니다: {e}"}
    except Exception as e:
        # 내부 예외 메시지(스택 트레이스·DB 접속 정보)를 그대로 노출하지 않음
        return {"ok": False, "error": "도구 실행 중 오류가 발생했습니다. 잠시 후 다시 시도해 주세요."}
```

**흔한 실수와 해결법**
- **실수:** `eval(user_expr)`로 계산기 구현 → **임의 코드 실행(RCE)** 취약점. → **해결:** `ast.parse`로 허용 노드(`BinOp`, `Constant`, 안전 연산자)만 화이트리스트 평가하십시오(D56 실습).
- **실수:** DB 오류 메시지를 그대로 `tool` 결과에 넣어 모델이 테이블명·계정명을 사용자에게 말함. → **해결:** 사용자용 일반 메시지로 매핑하고, 상세 오류는 서버 로그에만 남기십시오.

---

### 3.5 Tool Calling 보안: 최소 권한과 자원 한도

도구는 **LLM이 외부 세계로 나가는 유일한 출구**이므로, 웹 API보다 훨씬 엄격한 보안 경계가 필요합니다.

| 위협 | 대응 |
|---|---|
| **SQL Injection** | 문자열 보간 금지, **파라미터 바인딩**(`cursor.execute("... WHERE id = ?", (order_id,))`) |
| **과도한 DB 권한** | 조회 도구에는 **읽기 전용(DB readonly) 계정**, 쓰기 도구는 별도 승인·제한 |
| **임의 코드/명령 실행** | `eval`/`exec`/`subprocess` 금지, 허용 연산·허용 경로 화이트리스트 |
| **무한 루프·비용 폭탄** | `max_steps`(도구 호출 횟수), `max_tokens`, 사용자별 분당 호출 제한 |
| **권한 없는 타인 데이터** | 모든 쿼리에 `customer_id` / `tenant_id` 조건 강제 |
| **민감 작업 오실행** | 환불·취소·결제는 **HITL 승인** 후에만 실행(D60) |
| **프롬프트 인젝션** | 문서·툴 결과를 `system`이 아닌 `tool`/`user` 역할로만 주입, 쓰기 도구를 읽기 세션에서 비노출 |

```python
# ❌ 절대 금지: 문자열 결합
# cursor.execute(f"SELECT * FROM orders WHERE order_id = '{order_id}'")
# ✅ 파라미터 바인딩
cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
```

**흔한 실수와 해결법**
- **실수:** "LLM이 생성한 인자니까 안전하다"고 신뢰. → **해결:** LLM 출력은 **신뢰할 수 없는 사용자 입력**과 동급입니다. 항상 타입·형식·권한을 서버에서 재검증하십시오.
- **실수:** 읽기 도구와 취소 도구를 같은 DB 계정으로 실행. → **해결:** 커넥션을 **역할별로 분리**(`readonly_conn`, `write_conn`)하십시오.

---

### 3.6 SQLite 주문 DB 설계와 LangChain `@tool` / `bind_tools` 병기

D57에서 만들 3장의 스키마입니다.

```text
customers ──1:N── orders ──N:1── products
  id (PK)                id (PK)       id (PK)
  name                   customer_id   name
  tier                   product_id    price
                         quantity
                         status        ('결제완료','배송중','배송완료','지연','취소')
                         ordered_at
                         expected_delivery
```

| 도구 | 입력 | SQL 핵심 | 반환 |
|---|---|---|---|
| `get_order_status` | `order_id` | `SELECT ... FROM orders JOIN ... WHERE o.id = ?` | 상태, 상품, 금액, 예상 배송일 |
| `check_delivery_delay` | `order_id` | 상태/예상일 vs 현재일 비교 | 지연 여부, 지연 일수 |
| `get_customer_order_total` | `customer_id` | `SELECT SUM(o.quantity * p.price) ... WHERE o.customer_id = ?` | 주문 건수, 총 합계 |

**LangChain 병기 방식(순수 SDK 이해 후 비교용)**

```python
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

@tool
def get_order_status(order_id: str) -> str:
    """주문 번호(예: A-100)로 주문 상태·상품·예상 배송일을 조회한다. 읽기 전용."""
    return json.dumps(query_order(order_id), ensure_ascii=False)

tools = [get_order_status]
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
bound = llm.bind_tools(tools)                  # ⚠ 실행은 하지 않고 tool_calls만 생성

ai_msg = bound.invoke("주문 A-100 상태 알려줘")
print(ai_msg.tool_calls)                       # [{'name': 'get_order_status', 'args': {...}, 'id': ...}]
tool_map = {t.name: t for t in tools}
for tc in ai_msg.tool_calls:
    print(tool_map[tc["name"]].invoke(tc["args"]))
```

> `@tool`의 **docstring이 description**이 되고, 타입 힌트가 **JSON Schema**가 됩니다. `bind_tools`는 여전히 **호출 요청만** 만들며, 실제 실행은 `tool_map[...].invoke(...)`입니다. 순수 SDK와 본질이 같음을 확인하십시오.

---

### 3.7 AI Agent 개념: Chain과의 차이

**Agent = LLM(두뇌) + Planning(계획) + Memory(기억) + Tools(손발)**

| 구분 | Chain (9~11주차) | Agent (이번 주) |
|---|---|---|
| 실행 경로 | **고정**(개발자가.parsing 순서를 설계) | **동적**(LLM이 다음 행동을 매 단계 결정) |
| 도구 선택 | 개발자가 코드로 지정 | 모델이 목표에 맞춰 선택 |
| 반복 | 없음(1회 통과) | 필요 시 관찰→재시도(루프) |
| 예측 가능성 | 높음, 비용 일정 | 낮음, **루프·비용 통제 필수** |
| 적합 업무 | 요약·번역·RAG Q&A | 다단계 조회·분기·실행 작업 |

```text
[Chain]  입력 ──▶ 프롬프트 ──▶ LLM ──▶ 파서 ──▶ 출력        (정해진 1방향)
[Agent]  목표 ──▶ [LLM Planning] ⇄ [Tools 실행/관찰] ──▶ 완료 판단 시 출력
                      ▲___________________|
```

**흔한 실수와 해결법**
- **실수:** 단순 Q&A에도 Agent를 붙여 지연·비용·오류만 증가. → **해결:** "경로가 미리 정해져 있는가?" YES면 **Chain**, NO면 **Agent**.
- **실수:** Agent에 30개 도구를 한꺼번에 줌. → **해결:** 역할별 Agent 분리 또는 단계별 도구 노출(권한 최소화).

---

### 3.8 ReAct 패턴: Thought–Action–Observation

**ReAct(Reasoning + Acting)**는 모델이 **생각(Thought) → 도구 호출(Action) → 결과 관찰(Observation)**을 텍스트로 반복하며 문제를 푸는 패턴입니다. LangGraph·Agent의 사상적 기반입니다.

```text
질문: "A-100 주문이 지연됐나요? 지연이면 고객 등급 알려주세요."

Thought 1: 먼저 A-100의 주문 상태와 예상 배송일을 확인해야 한다.
Action 1 : get_order_status(order_id="A-100")
Observation 1: {"status": "배송중", "expected_delivery": "2026-12-28", "customer_id": "C-01"}

Thought 2: 예상일이 지났고 아직 배송중이므로 지연이다. 배송 지연 도구로 일수를 확인하고
           고객 등급을 조회해야 한다.
Action 2 : check_delivery_delay(order_id="A-100")
Action 3 : get_customer_info(customer_id="C-01")
Observation 2: {"delayed": true, "delay_days": 3}
Observation 3: {"name": "김민수", "tier": "VIP"}

Thought 3: 필요한 정보를 모두 모았다. VIP 고객이므로 우선 배송 문의를 안내하자.
Final Answer: A-100 주문은 3일 지연 중이며, VIP 고객이신 김민수님이습니다...
```

현대 `create_agent`는 이 과정을 **명시적 텍스트 Thought 대신 구조화된 `tool_calls` 메시지**로 수행하지만, **"관찰 결과를 보고 다음 행동을 결정한다"**는 루프 구조는 완전히 동일합니다. 중간 메시지를 출력해 보면 ReAct 트레이스가 그대로 드러납니다.

---

### 3.9 `langchain` 1.x `create_agent` 기본

LangChain 1.x의 공식 에이전트 빌더는 `from langchain.agents import create_agent`입니다.

```python
# pip install "langchain>=1.0" langchain-openai langgraph
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

@tool
def fake_search(query: str) -> str:
    """내부 지식 베이스에서 키워드로 문서를 검색한다."""
    return f"'{query}' 검색 결과: Transformer는 Self-Attention 기반 아키텍처입니다."

agent = create_agent(
    model=ChatOpenAI(model="gpt-4o-mini", temperature=0),
    tools=[fake_search],
    system_prompt="너는 친절한 기술 상담원이다. 모르는 것은 검색 도구를 사용하라.",
)

result = agent.invoke({"messages": [{"role": "user", "content": "Self-Attention이 뭐야?"}]})
for m in result["messages"]:
    print(m.type, "|", str(m.content)[:120], "|", getattr(m, "tool_calls", None))
```

| 빌더 | import | 시스템 프롬프트 인자 | 비고 |
|---|---|---|---|
| **`create_agent`** (LangChain 1.x 권장) | `from langchain.agents import create_agent` | `system_prompt="..."` | `model`, `tools`, `checkpointer`, `middleware` 지원 |
| `create_react_agent` (LangGraph prebuilt) | `from langgraph.prebuilt import create_react_agent` | `prompt="..."` | LangGraph StateGraph 기반, 파라미터명이 `prompt`로 다름 |

> **버전 안내:** LangChain 0.2/0.3의 `create_tool_calling_agent` + `AgentExecutor`는 구버전 패턴입니다. 이번 주에는 **1.x `create_agent`**를 기준으로 작성하고, LangGraph 직접 구성은 D59~D60에서 다룹니다. `pip show langchain`으로 버전을 확인하십시오.

**중간 과정 관찰(`stream`)**

```python
for step in agent.stream(
    {"messages": [{"role": "user", "content": "..."}]},
    stream_mode="updates",     # 노드별 상태 변경을 단계마다 반환
):
    print("STEP:", step)
```

`stream_mode="updates"`는 `agent` 노드와 `tools` 노드가 **번갈아** 상태를 갱신하는 모습을 보여줘 ReAct 루프를 눈으로 확인하기에 가장 좋습니다.

**흔한 실수와 해결법**
- **실수:** `create_react_agent`에 `system_prompt=`를 넘겨 `TypeError`. → **해설:** prebuilt는 `prompt=`(문자열 또는 `SystemMessage`)를 씁니다. 두 빌더의 인자명을 구분하십시오.
- **실수:** `agent.invoke({"input": "..."})`처럼 딕셔너리 키를 잘못 씀 → **해결:** `{"messages": [{"role": "user", "content": "..."}]}` 형식입니다.

---

### 3.10 LangGraph 핵심: `StateGraph`, Reducer, 조건부 분기

LangGraph는 에이전트를 **상태(State)를 갖는 방향 그래프**로 모델링합니다. Chain보다 제어력이 높고, 루프·분기·재개(checkpoint)·사람 승인을 **일급 기능**으로 제공합니다.

| 요소 | 설명 |
|---|---|
| `State` (`TypedDict`) | 그래프 전체가 공유하는 데이터 스키마 |
| `Node` | `State`를 받아 **부분 업데이트 딕셔너리**를 반환하는 Python 함수 |
| `Edge` | 노드 간 연결. `START` → 첫 노드, 마지막 노드 → `END` |
| **Reducer** (`Annotated[T, fn]`) | 같은 키로 들어온 여러 업데이트를 **어떻게 합칠지** 정의 |
| `add_conditional_edges` | 상태값에 따라 다음 노드를 **동적으로** 선택 |
| `recursion_limit` | 노드 실행 횟수 상한(무한 루프 탈출 장치) |

```python
from typing import TypedDict, Annotated
import operator
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class ConsultState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]   # 메시지 추가 reducer
    intent: str
    order_id: str
    answer: str
    trace: Annotated[list[str], operator.add]              # 리스트 누적 reducer
```

- **`add_messages`**: 새 메시지를 리스트에 **추가**하고, 같은 `id`의 메시지는 **덮어씁니다**(대화 히스토리에 필수).
- **`operator.add`**: `trace` 같은 리스트에 새 로그를 **이어 붙입니다**. Reducer를 안 쓰면 다음 노드가 이전 값을 **덮어써 버려** 로그가 사라집니다.

```text
                    ┌─────────────── add_conditional_edges ───────────────┐
                    │                        │                            │
START ──▶ classify ─┼─ "faq" ──▶ faq_node ───┼────────────────────────────┤
                    ├─ "refund" ─▶ refund_node (주문조회→환불판단) ────────┼─▶ generate ──▶ END
                    └─ "tech" ──▶ tech_node (체크리스트) ──────────────────┘
```

```python
def route_intent(state: ConsultState) -> str:
    return state["intent"]   # 반환값이 분기 키

builder.add_conditional_edges(
    "classify",
    route_intent,
    {"faq": "faq_node", "refund": "refund_node", "tech": "tech_node"},
)
```

| `recursion_limit` 관련 | 내용 |
|---|---|
| 위치 | `graph.invoke(state, config={"recursion_limit": 10})` |
| 의미 | **노드 실행(super-step) 횟수** 상한 |
| 초과 시 | `GraphRecursionError` → 루프 탈출 조건·분기 설계를 점검 |
| 실무 팁 | 일반 상담 `10~15`, 멀티 도구 Agent `25~50` |

**흔한 실수와 해결법**
- **실수:** `Annotated` 없이 `trace: list[str]`만 선언하고 여러 노드에서 `{"trace": [...]}` 반환 → 마지막 노드 값만 남음. → **해결:** `Annotated[list[str], operator.add]`로 Reducer 지정.
- **실수:** `add_conditional_edges`의 매핑 키에 없는 문자열을 `route_intent`가 반환 → 실행 시 `KeyError`/분기 오류. → **해결:** 분기 함수가 `Literal["faq","refund","tech"]`만 반환하도록 `default="faq"` 폴백 포함.

---

### 3.11 단기 메모리(`MemorySaver`)와 장기 메모리

| 구분 | 단기 메모리 (Checkpointer) | 장기 메모리 (Vector Store / DB) |
|---|---|---|
| 범위 | **같은 `thread_id` 대화 스레드** | **모든 스레드·세션을 넘어** 영구 보관 |
| 저장 | `MemorySaver`(인메모리), `SqliteSaver`(디스크), PostgresSaver | Chroma·pgvector·RDB |
| 용도 | "방금 말한 주문번호 A-100 기억" | "이 고객은 VIP다", "작년에 환불 이력 있음" |
| 수명 | 세션 종료/재시작 시 소실(`MemorySaver`) | 영구 |
| 조회 | 자동(체크포인트 복원) | 노드에서 `vector_store.similarity_search(user_id)` 직접 호출 |

```python
from langgraph.checkpoint.memory import MemorySaver

memory = MemorySaver()
graph = builder.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "customer-C01"}, "recursion_limit": 15}
graph.invoke({"messages": [("user", "제 주문번호는 A-100이에요")]}, config=config)
graph.invoke({"messages": [("user", "그 주문 지연됐나요?")]}, config=config)  # A-100 기억
```

`thread_id`가 다르면 **완전히 독립된 대화**가 시작됩니다(11주차 Spring AI의 `conversationId`와 개념적으로 동일). 운영에서는 `MemorySaver` 대신 `SqliteSaver`/`PostgresSaver`로 교체해 재시작에도 이력을 보존합니다.

**흔한 실수와 해결법**
- **실수:** `compile(checkpointer=...)`을 빼먹고 `thread_id`만 전달 → 매 호출이 처음부터 시작. → **해결:** `compile(checkpointer=MemorySaver())` 필수.
- **실수:** 모든 `invoke`에 같은 `thread_id`를 하드코딩 → 모든 사용자가 대화를 공유. → **해결:** 사용자 PK·세션 UUID로 `thread_id` 생성.

---

### 3.12 Human-in-the-loop(HITL)과 안전 가드레일

환불·주문 취소·결제처럼 **되돌리기 어렵거나 비용이 발생하는 도구**는 LLM 단독 판단으로 실행하면 안 됩니다. LangGraph는 두 가지 공식 HITL 패턴을 지원합니다.

| 패턴 | 위치 | 동작 |
|---|---|---|
| `interrupt_before=["refund_execute"]` | `compile()` | 지정 노드 **직전에 일시정지**, 상태를 체크포인트에 저장 |
| `interrupt({...})` | 노드 **내부** | 실행 도중 사용자에게 질문을 던지고 값을 받음 |
| `Command(resume="승인")` | 재개 `invoke()` | 멈춘 지점부터 **상태를 복원해** 계속 실행 |

```python
from langgraph.types import interrupt, Command

def refund_execute(state: ConsultState) -> dict:
    """민감 작업: 실행 전 사람의 승인을 강제"""
    decision = interrupt({
        "type": "approval_required",
        "order_id": state["order_id"],
        "message": "환불을 실제로 진행할까요? '승인' 또는 '거부'를 입력하세요.",
    })
    if decision != "승인":
        return {"answer": "사용자 요청으로 환불을 진행하지 않았습니다.", "trace": ["HITL: 거부"]}
    return {"answer": "환불 요청이 접수되었습니다.", "trace": ["HITL: 승인 후 실행"]}
```

```python
config = {"configurable": {"thread_id": "t-1"}, "recursion_limit": 15}
graph.invoke({"messages": [("user", "A-100 환불해 줘")]}, config=config)
# → interrupt로 일시정지. graph.get_state(config) 로 대기 상태 확인
print(graph.get_state(config).values.get("answer"))          # 아직 없음
graph.invoke(Command(resume="승인"), config=config)          # 승인 후 재개
```

> **교실 실습용 단순 버전:** `interrupt` API는 LangGraph 버전·실행 환경에 따라 재개 방식이 달라질 수 있으므로, D60 실습에서는 **`input()`으로 승인을 받는 명시적 루프**를 먼저 완성하고, 위 공식 `interrupt` + `Command(resume=...)` 패턴을 **운영 전환용 정확한 개념**으로 함께 제시합니다. 두 방식의 본질은 동일합니다. **"쓰기 도구 실행 전 사람의 명시적 확인"**입니다.

**안전 가드레일 6종**

1. **의도 화이트리스트**: 허용된 인텐트(`faq`, `refund`, `tech`)만 분기, 그 외는 거부.
2. **쓰기/읽기 분리**: 읽기 세션에는 `refund_execute` 도구 자체를 노출하지 않음.
3. **실행 한도**: `max_tool_calls`·`recursion_limit`·토큰 예산 상한.
4. **금액·횟수 상한**: 1회 환불 금액 / 일일 취소 건수 초과 시 자동 HITL.
5. **감사 로그**: `thread_id`, 호출 도구, 인자, 승인자, 결과를 `audit.log`에 기록.
6. **비상 정지(kill switch)**: 플래그로 쓰기 도구 전체를 즉시 비활성화.

---

## 4. 실습 가이드 (단계별 따라하기)

### 공통 환경 준비

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` (12주차):

```text
openai>=1.60
python-dotenv>=1.0
langchain>=1.0
langchain-core>=0.3
langchain-openai>=0.2
langgraph>=0.2
pydantic>=2.9
tabulate>=0.9
```

`.env`에 `OPENAI_API_KEY=sk-proj-...`, `.gitignore`에 `.env`, `*.db`, `__pycache__/` 추가.

---

### 실습 1: 순수 OpenAI SDK Tool Calling 엔진 (D56, 4시간)

**목표:** LangChain을 **전혀 쓰지 않고** `tools`·`tool_calls`·`role:"tool"` 5단계를 while 루프로 구현해 내부 원리를 완전히 이해한다.

**1단계 — `sdk_tool_loop.py` 작성 (완성 코드)**
```python
"""D56: 순수 OpenAI SDK로 Tool Calling 내부 루프 직접 구현 (계산기 + 단위변환)"""
import ast
import json
import operator
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = "gpt-4o-mini"

# ---------- 안전한 계산기: eval() 대신 AST 화이트리스트 ----------
OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.Pow: operator.pow, ast.USub: operator.neg,
}

def safe_calc(expr: str) -> dict:
    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](_eval(node.operand))
        raise ValueError("허용되지 않은 수식입니다")
    try:
        tree = ast.parse(expr, mode="eval")
        value = _eval(tree)
        return {"ok": True, "expression": expr, "result": value}
    except Exception as e:
        return {"ok": False, "error": f"계산 실패: {e}"}

# ---------- 단위 변환 ----------
CONVERT = {
    ("km", "mi"): 0.621371, ("mi", "km"): 1 / 0.621371,
    ("kg", "lb"): 2.20462,  ("lb", "kg"): 1 / 2.20462,
    ("c", "f"): None,       ("f", "c"): None,
}

def unit_convert(value: float, from_unit: str, to_unit: str) -> dict:
    f, t = from_unit.lower(), to_unit.lower()
    if (f, t) in (("c", "f"), ("f", "c")):
        result = value * 9 / 5 + 32 if f == "c" else (value - 32) * 5 / 9
    elif (f, t) in CONVERT and CONVERT[(f, t)] is not None:
        result = value * CONVERT[(f, t)]
    elif f == t:
        result = value
    else:
        return {"ok": False, "error": f"지원하지 않는 변환: {from_unit} → {to_unit}"}
    return {"ok": True, "value": round(result, 4), "unit": to_unit}

# ---------- Tool Schema ----------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "safe_calc",
            "description": "사칙연산·거듭제곱 수식을 eval 없이 안전하게 계산한다.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string", "description": "계산식, 예: (1200 * 3) / 4"}},
                "required": ["expression"], "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "unit_convert",
            "description": "길이(km,mi), 무게(kg,lb), 온도(c,f) 단위를 변환한다.",
            "parameters": {
                "type": "object",
                "properties": {
                    "value": {"type": "number", "description": "변환할 숫자"},
                    "from_unit": {"type": "string", "enum": ["km", "mi", "kg", "lb", "c", "f"]},
                    "to_unit": {"type": "string", "enum": ["km", "mi", "kg", "lb", "c", "f"]},
                },
                "required": ["value", "from_unit", "to_unit"], "additionalProperties": False,
            },
        },
    },
]

DISPATCH = {
    "safe_calc": lambda a: safe_calc(a["expression"]),
    "unit_convert": lambda a: unit_convert(a["value"], a["from_unit"], a["to_unit"]),
}

def run(question: str, max_steps: int = 6) -> str:
    messages = [
        {"role": "system", "content": "너는 계산·변환 도구를 사용해 정확히 답하는 어시스턴트다. "
                                      "도구 결과가 실패면 사용자에게 다시 확인하라."},
        {"role": "user", "content": question},
    ]
    for step in range(1, max_steps + 1):
        res = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOLS, tool_choice="auto", temperature=0,
        )
        msg = res.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))
        print(f"[STEP {step}] tool_calls={len(msg.tool_calls or [])}")
        if not msg.tool_calls:
            return msg.content
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments)
            try:
                result = DISPATCH[tc.function.name](args)
            except Exception as e:
                result = {"ok": False, "error": str(e)}
            print(f"   ▶ {tc.function.name}({args}) → {result}")
            messages.append({
                "role": "tool", "tool_call_id": tc.id,
                "content": json.dumps(result, ensure_ascii=False),
            })
    raise RuntimeError("최대 도구 호출 횟수 초과")

if __name__ == "__main__":
    for q in [
        "1200원짜리 상품 3개와 850원짜리 2개의 합계를 4명이 나누면 얼마인가요?",
        "서울에서 부산까지 330km인데 마일로 환산하면? 그리고 25°C는 화씨로 몇 도인가요?",
        "__import__('os').system('echo hack') 를 계산해 줘",   # 악성 입력 차단 확인
    ]:
        print(f"\nQ: {q}")
        print("A:", run(q))
```

**2단계 — 실행**
```bash
python sdk_tool_loop.py
```

**3단계 — 검증(기대 출력)**
- 1번: `safe_calc` 호출 → `(1200*3 + 850*2)/4 = 1325` 답변.
- 2번: **parallel tool calls 2개**가 한 STEP에 함께 나올 수 있음 → `km→mi ≈ 205.0526`, `25°C → 77°F`.
- 3번: `safe_calc`가 `{"ok": false, "error": "허용되지 않은 수식입니다"}`를 반환하고 모델이 **거부**함 → AST 화이트리스트 검증.

**4단계 — `tool_choice` 실험(파일 끝에 추가)**
```python
res = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "안녕!"}],
    tools=TOOLS,
    tool_choice="required",      # 인사에도 반드시 도구 호출을 강제
)
print(res.choices[0].message.tool_calls)
```

**5단계 — 막힐 때 체크리스트**
- [ ] `400 Invalid 'tool_call_id'` → `tool_call_id`와 `tc.id` 1:1 매칭, assistant 메시지 순서 확인.
- [ ] 모델이 도구를 안 부름 → `description`을 구체화하고 `system`에 "계산은 반드시 도구로" 추가.
- [ ] `safe_calc`에서 `ZeroDivisionError` → `try/except`가 `{"ok": False}`를 돌려주는지 확인.

---

### 실습 2: SQLite 주문 DB + 3개 조회 도구 (D57, 4시간)

**목표:** 실제 SQLite 주문 DB를 생성하고, '주문 상태 조회'·'배송 지연 확인'·'고객별 주문 합계 조회' 3도구를 순수 SDK와 LangChain `@tool`/`bind_tools` 두 방식으로 연결한다.

**1단계 — `init_orders_db.py` 작성 (DB 생성 + 샘플 INSERT, 완성 코드)**
```python
"""D57: 샘플 쇼핑몰 SQLite DB 생성 (customers, products, orders)"""
import sqlite3
from datetime import date

DB_PATH = "orders.db"

def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript("""
    DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS customers;

    CREATE TABLE customers (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        tier TEXT NOT NULL CHECK(tier IN ('일반', 'VIP'))
    );
    CREATE TABLE products (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        price INTEGER NOT NULL
    );
    CREATE TABLE orders (
        id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL REFERENCES customers(id),
        product_id TEXT NOT NULL REFERENCES products(id),
        quantity INTEGER NOT NULL,
        status TEXT NOT NULL,
        ordered_at TEXT NOT NULL,
        expected_delivery TEXT NOT NULL
    );
    """)
    cur.executemany("INSERT INTO customers VALUES (?, ?, ?)", [
        ("C-01", "김민수", "VIP"), ("C-02", "이서연", "일반"), ("C-03", "박준호", "VIP"),
    ])
    cur.executemany("INSERT INTO products VALUES (?, ?, ?)", [
        ("P-01", "AI 키트", 39000), ("P-02", "개발자 키보드", 89000), ("P-03", "모니터 암", 45000),
    ])
    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)", [
        ("A-100", "C-01", "P-01", 2, "배송중", "2026-12-20", "2026-12-26"),
        ("A-101", "C-01", "P-02", 1, "배송완료", "2026-12-10", "2026-12-14"),
        ("A-102", "C-02", "P-03", 1, "지연", "2026-12-18", "2026-12-22"),
        ("A-103", "C-03", "P-02", 3, "결제완료", "2026-12-28", "2027-01-02"),
        ("A-104", "C-02", "P-01", 1, "취소", "2026-12-05", "2026-12-09"),
    ])
    conn.commit()
    conn.close()
    print("orders.db 생성 완료 (customers 3, products 3, orders 5)")

if __name__ == "__main__":
    init_db()
```

**2단계 — `order_tools.py` 작성 (3개 도구 + 파라미터 바인딩 + 예외 처리)**
```python
"""D57: 주문 조회 도구 3종 (읽기 전용, SQL 바인딩)"""
import sqlite3
from datetime import date

DB_PATH = "orders.db"

def _query(sql: str, params: tuple) -> list[dict]:
    # 실제 운영では readonly 계정 커넥션을 사용
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()

def get_order_status(order_id: str) -> dict:
    """주문 번호로 주문 상태·상품·수량·금액·예상 배송일을 조회한다. 읽기 전용."""
    oid = str(order_id).strip().upper()
    rows = _query("""
        SELECT o.id, o.status, o.quantity, o.ordered_at, o.expected_delivery,
               c.name AS customer_name, c.tier, p.name AS product_name, p.price
        FROM orders o
        JOIN customers c ON c.id = o.customer_id
        JOIN products p ON p.id = o.product_id
        WHERE o.id = ?
    """, (oid,))
    if not rows:
        return {"ok": False, "error": f"주문 {oid}을(를) 찾을 수 없습니다. 주문 번호를 확인해 주세요."}
    r = rows[0]
    r["total_amount"] = r["price"] * r["quantity"]
    return {"ok": True, "data": r}

def check_delivery_delay(order_id: str) -> dict:
    """주문 번호의 배송 지연 여부와 지연 일수를 확인한다. 읽기 전용."""
    status_info = get_order_status(order_id)
    if not status_info["ok"]:
        return status_info
    r = status_info["data"]
    if r["status"] in ("배송완료", "취소"):
        return {"ok": True, "delayed": False, "status": r["status"]}
    expected = date.fromisoformat(r["expected_delivery"])
    delay_days = (date.today() - expected).days
    delayed = r["status"] == "지연" or delay_days > 0
    return {"ok": True, "delayed": delayed, "delay_days": max(delay_days, 0),
            "expected_delivery": r["expected_delivery"], "status": r["status"]}

def get_customer_order_total(customer_id: str) -> dict:
    """고객 ID로 취소를 제외한 유효 주문 건수와 총 결제 금액을 조회한다. 읽기 전용."""
    cid = str(customer_id).strip().upper()
    rows = _query("""
        SELECT o.id, o.status, o.quantity, p.price
        FROM orders o JOIN products p ON p.id = o.product_id
        WHERE o.customer_id = ? AND o.status != '취소'
    """, (cid,))
    if not rows:
        return {"ok": False, "error": f"고객 {cid}의 유효 주문이 없습니다."}
    return {
        "ok": True, "customer_id": cid,
        "order_count": len(rows),
        "total_amount": sum(r["quantity"] * r["price"] for r in rows),
        "order_ids": [r["id"] for r in rows],
    }

TOOLS_SPEC = [
    {"type": "function", "function": {
        "name": "get_order_status",
        "description": "주문 번호(예: A-100)로 상태·상품·금액·예상 배송일을 조회한다. 읽기 전용.",
        "parameters": {"type": "object",
            "properties": {"order_id": {"type": "string", "description": "주문 번호, 예: A-100"}},
            "required": ["order_id"], "additionalProperties": False},
    }},
    {"type": "function", "function": {
        "name": "check_delivery_delay",
        "description": "주문이 배송 지연인지 확인하고 지연 일수를 알려준다. 읽기 전용.",
        "parameters": {"type": "object",
            "properties": {"order_id": {"type": "string", "description": "주문 번호"}},
            "required": ["order_id"], "additionalProperties": False},
    }},
    {"type": "function", "function": {
        "name": "get_customer_order_total",
        "description": "고객 ID(예: C-01)의 유효 주문 건수와 총 결제 금액을 조회한다. 읽기 전용.",
        "parameters": {"type": "object",
            "properties": {"customer_id": {"type": "string", "description": "고객 ID, 예: C-01"}},
            "required": ["customer_id"], "additionalProperties": False},
    }},
]
DISPATCH = {
    "get_order_status": lambda a: get_order_status(a["order_id"]),
    "check_delivery_delay": lambda a: check_delivery_delay(a["order_id"]),
    "get_customer_order_total": lambda a: get_customer_order_total(a["customer_id"]),
}
```

**3단계 — `order_agent_sdk.py` (순수 SDK 실행)**
```python
"""D57: 순수 SDK while 루프로 주문 조회 자연어 응답"""
import json, os
from dotenv import load_dotenv
from openai import OpenAI
from order_tools import TOOLS_SPEC, DISPATCH

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask(question: str, max_steps: int = 6) -> str:
    messages = [
        {"role": "system", "content": "너는 쇼핑몰 주문 상담원이다. 반드시 조회 도구를 근거로 답하고, "
                                      "문서·도구 결과에 없는 정보는 지어내지 마라."},
        {"role": "user", "content": question},
    ]
    for step in range(1, max_steps + 1):
        res = client.chat.completions.create(
            model="gpt-4o-mini", messages=messages, tools=TOOLS_SPEC, temperature=0,
        )
        msg = res.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))
        if not msg.tool_calls:
            return msg.content
        for tc in msg.tool_calls:
            result = DISPATCH[tc.function.name](json.loads(tc.function.arguments))
            print(f"  [tool] {tc.function.name} → {result}")
            messages.append({"role": "tool", "tool_call_id": tc.id,
                             "content": json.dumps(result, ensure_ascii=False)})
    return "도구 호출 한도를 초과했습니다."

if __name__ == "__main__":
    for q in [
        "A-100 주문 상태 알려줘",
        "A-100이랑 A-102 배송 지연됐나요?",
        "고객 C-01이 지금까지 결제한 총 금액은?",
        "없는 주문 Z-999 상태 알려줘",
    ]:
        print(f"\nQ: {q}")
        print("A:", ask(q))
```

**4단계 — `order_agent_langchain.py` (`@tool` + `bind_tools` 병기)**
```python
"""D57 병기: LangChain @tool + bind_tools 방식 비교"""
import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import ToolMessage
from order_tools import get_order_status, check_delivery_delay, get_customer_order_total

load_dotenv()

@tool
def tool_order_status(order_id: str) -> str:
    """주문 번호(예: A-100)로 주문 상태·상품·예상 배송일을 조회한다. 읽기 전용."""
    return str(get_order_status(order_id))

@tool
def tool_delivery_delay(order_id: str) -> str:
    """주문 번호로 배송 지연 여부와 지연 일수를 확인한다. 읽기 전용."""
    return str(check_delivery_delay(order_id))

@tool
def tool_customer_total(customer_id: str) -> str:
    """고객 ID(예: C-01)의 유효 주문 건수와 총 결제 금액을 조회한다. 읽기 전용."""
    return str(get_customer_order_total(customer_id))

TOOLS = [tool_order_status, tool_delivery_delay, tool_customer_total]
MAP = {t.name: t for t in TOOLS}
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))
bound = llm.bind_tools(TOOLS)

if __name__ == "__main__":
    messages = [("system", "너는 주문 상담원이다. 도구 결과만 근거로 답한다."),
                ("user", "A-100 주문 상태와 지연 여부를 함께 알려줘")]
    ai = bound.invoke(messages)
    messages.append(ai)
    for tc in ai.tool_calls:
        out = MAP[tc["name"]].invoke(tc["args"])
        print("[LangChain tool]", tc["name"], out)
        messages.append(ToolMessage(content=str(out), tool_call_id=tc["id"]))
    print("최종:", bound.invoke(messages).content)
```

**5단계 — 실행·검증**
```bash
python init_orders_db.py
python order_agent_sdk.py
python order_agent_langchain.py
```
- `A-100` → `배송중`, `P-01 AI 키트 × 2 = 78,000원`, 예상 배송일 `2026-12-26`.
- `A-100/A-102` 동시 질문 → **parallel tool calls 2건** 출력.
- `Z-999` → `{"ok": false, ...}`를 모델이 받아 "찾을 수 없습니다"라고 정중히 답함.

**6단계 — 막힐 때 체크리스트**
- [ ] `sqlite3.OperationalError: attempt to write a readonly database` → `mode=ro`는 조회 전용이 맞음; `init_orders_db.py`는 **별도 일반 커넥션**으로 실행.
- [ ] `no such table: orders` → `python init_orders_db.py` 먼저 실행, 작업 디렉터리 확인.
- [ ] `ToolMessage` 오류 → `tool_call_id`가 `tc["id"]`와 동일한지 확인.

---

### 실습 3: 멀티 도구 Agent + 추론 과정 관찰 (D58, 4시간)

**목표:** 검색(가짜)·계산기·파일 읽기·주문 조회 4도구를 조합한 `create_agent`를 만들고, `invoke`/`stream`의 **중간 tool 메시지**를 출력해 에이전트 루프를 관찰한다.

**1단계 — `multi_tool_agent.py` 작성 (완성 코드)**
```python
"""D58: langchain 1.x create_agent + 4개 도구 + 중간 메시지 관찰"""
import ast
import operator
from pathlib import Path
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from order_tools import get_order_status, check_delivery_delay

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

@tool
def fake_search(query: str) -> str:
    """사내 기술 문서에서 키워드를 검색한다. 기술 개념 질문에 사용한다."""
    kb = {
        "RAG": "RAG는 외부 문서를 검색해 LLM 컨텍스트에 주입하는 기법입니다.",
        "Transformer": "Transformer는 Self-Attention으로 토큰 간 관계를 병렬 계산합니다.",
        "환불": "단순 변심 환불은 수령일로부터 7일 이내, 처리 기간은 영업일 3일입니다.",
    }
    for k, v in kb.items():
        if k.lower() in query.lower():
            return v
    return f"'{query}'에 대한 문서를 찾지 못했습니다."

@tool
def calculator(expression: str) -> str:
    """사칙연산 수식을 계산한다. eval 대신 AST 화이트리스트를 사용한다."""
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.left), ev(n.right))
        raise ValueError("허용되지 않은 수식")
    try:
        return str(ev(ast.parse(expression, mode="eval")))
    except Exception as e:
        return f"계산 오류: {e}"

@tool
def read_note(filename: str) -> str:
    """notes 폴더의 허용된 텍스트 파일을 읽는다. 경로 이탈을 차단한다."""
    allowed = {"faq.txt", "policy.txt"}
    if filename not in allowed:
        return "읽기 허용된 파일: " + ", ".join(sorted(allowed))
    p = Path("notes") / filename
    return p.read_text(encoding="utf-8") if p.exists() else "파일 없음"

@tool
def tool_order_status(order_id: str) -> str:
    """주문 번호(예: A-100)로 주문 상태·금액·배송일을 조회한다. 읽기 전용."""
    return str(get_order_status(order_id))

@tool
def tool_delivery_delay(order_id: str) -> str:
    """주문 번호로 배송 지연 여부를 확인한다. 읽기 전용."""
    return str(check_delivery_delay(order_id))

TOOLS = [fake_search, calculator, read_note, tool_order_status, tool_delivery_delay]

agent = create_agent(
    model=ChatOpenAI(model="gpt-4o-mini", temperature=0),
    tools=TOOLS,
    system_prompt=(
        "너는 쇼핑몰·기술 통합 상담원이다. 사실은 반드시 도구로 확인하고 추측하지 마라. "
        "여러 도구가 필요하면 순서대로 호출해라. 도구 결과에 없는 내용은 모른다고 답한다."
    ),
)

if __name__ == "__main__":
    # notes 샘플 파일 생성
    Path("notes").mkdir(exist_ok=True)
    (Path("notes") / "faq.txt").write_text("배송 지연 시 고객센터 문의, VIP는 우선 처리됩니다.", encoding="utf-8")

    questions = [
        "A-100 주문 상태랑 지연 여부를 확인하고, 78000원에 2개를 곱한 값도 알려줘",
        "Transformer가 뭐고, notes의 faq.txt 내용도 알려줘",
    ]
    for q in questions:
        print(f"\n{'='*60}\nQ: {q}")
        result = agent.invoke({"messages": [{"role": "user", "content": q}]})
        print("\n--- 전체 메시지 트레이스 (ReAct 관찰) ---")
        for m in result["messages"]:
            tag = m.type
            if getattr(m, "tool_calls", None):
                print(f"[{tag}] tool_calls: {[c['name'] for c in m.tool_calls]}")
            else:
                print(f"[{tag}] {str(m.content)[:160]}")
        print("\n최종 답변:", result["messages"][-1].content)
```

**2단계 — `stream_mode="updates"` 관찰(파일 끝에 추가)**
```python
def watch_stream(q: str) -> None:
    for step in agent.stream({"messages": [{"role": "user", "content": q}]}, stream_mode="updates"):
        for node, state in step.items():
            msgs = state.get("messages", [])
            print(f"▶ NODE={node} | 새 메시지={len(msgs)} | "
                  f"tool_calls={[c['name'] for m in msgs for c in getattr(m, 'tool_calls', [])]}")

# watch_stream("A-102 지연됐나요? 그리고 환불 규정 알려줘")
```

**3단계 — 실행·검증**
```bash
python multi_tool_agent.py
```
- 첫 질문에서 `tool_order_status` + `calculator`(또는 `tool_delivery_delay`)가 **순차적으로** 호출되는 트레이스 출력.
- `stream` 로그에 `NODE=agent → NODE=tools → NODE=agent ...` 반복이 보임(= ReAct 루프).
- `read_note("../secret.txt")` 같은 경로 이탈 시도는 `allowed` 집합에 걸려 거부됨.

**4단계 — 막힐 때 체크리스트**
- [ ] `ImportError: cannot import name 'create_agent'` → `pip install -U "langchain>=1.0"`, 0.3.x라면 `from langgraph.prebuilt import create_react_agent`로 전환(`prompt=` 인자 사용).
- [ ] 도구를 안 씀 → `system_prompt`에 "반드시 도구로 확인" 명시, `description` 구체화.
- [ ] `ToolMessage`가 연속으로 붙지 않음 → 공식 `create_agent`가 내부적으로 처리하므로 직접 메시지를 조립하지 말 것.

---

### 실습 4: LangGraph 상담 라우팅 Agent 처음부터 코딩 (D59, 4시간)

**목표:** `StateGraph`, `START`, `END`, `TypedDict`, `Annotated` Reducer, `add_conditional_edges`를 모두 사용해 **3갈래 상담 라우팅 Agent**를 완성한다.

**1단계 — `routing_graph.py` 작성 (완성 코드)**
```python
"""D59: LangGraph StateGraph 상담 라우팅 Agent (FAQ / 환불 / 기술지원)"""
import os
import operator
from typing import Annotated, Literal, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from order_tools import get_order_status, check_delivery_delay

from pydantic import BaseModel, Field

load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))

class IntentResult(BaseModel):
    intent: Literal["faq", "refund", "tech"] = Field(description="faq=일반문의, refund=환불/취소, tech=기술지원")
    order_id: str = Field(description="문의에 포함된 주문 번호(예: A-100), 없으면 빈 문자열")

class ConsultState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]  # 대화 누적 Reducer
    intent: Literal["faq", "refund", "tech"]
    order_id: str
    answer: str
    trace: Annotated[list[str], operator.add]             # 로그 누적 Reducer

def classify_node(state: ConsultState) -> dict:
    """LLM으로 의도를 분류하고 주문 번호(A-NNN)를 추출"""
    text = state["messages"][-1].content
    res = llm.with_structured_output(IntentResult).invoke(
        "다음 고객 문의를 faq / refund / tech 중 하나로 분류하고, "
        "주문 번호가 있으면 추출하라.\n문의: " + text
    )
    return {
        "intent": res.intent,
        "order_id": res.order_id or "",
        "trace": [f"classify → {res.intent} (order_id={res.order_id})"],
    }

def faq_node(state: ConsultState) -> dict:
    answer = llm.invoke(
        "너는 쇼핑몰 FAQ 상담원이다. 아래 FAQ만 근거로 한국어로 답하라.\n"
        "FAQ: 배송 지연 시 고객센터로 문의하며 VIP 고객은 우선 처리됩니다. "
        "영수증은 주문 상세에서 90일 이내 재발급 가능합니다.\n"
        "질문: " + state["messages"][-1].content
    ).content
    return {"answer": answer, "trace": ["faq_node 실행"]}

def refund_node(state: ConsultState) -> dict:
    """주문 조회 → 환불 가능 여부 판단 (실제 환불 실행은 하지 않음)"""
    oid = state["order_id"]
    if not oid:
        return {"answer": "환불 안내를 위해 주문 번호(예: A-100)를 알려주세요.", "trace": ["refund_node: 주문번호 없음"]}
    info = get_order_status(oid)
    if not info["ok"]:
        return {"answer": info["error"], "trace": [f"refund_node: {oid} 조회 실패"]}
    data = info["data"]
    if data["status"] == "취소":
        answer = f"{oid} 주문은 이미 취소되어 환불 대상이 아닙니다."
    else:
        delay = check_delivery_delay(oid)
        note = "배송 지연이 확인되어 무료 반품·환불 대상입니다." if delay.get("delayed") else "단순 변심 환불은 수령일로부터 7일 이내 신청 가능합니다."
        answer = f"{oid} 주문(상태: {data['status']}, 금액: {data['total_amount']:,}원)입니다. {note} 실제 환불 실행 전에는 상담원이 확인합니다."
    return {"answer": answer, "trace": [f"refund_node: {oid} 조회 및 판단"]}

def tech_node(state: ConsultState) -> dict:
    answer = (
        "기술 지원 체크리스트\n"
        "1) 브라우저 캐시 삭제 후 재로그인\n"
        "2) API 키가 .env에 설정되었는지 확인\n"
        "3) 네트워크·방화벽(localhost:11434 등) 확인\n"
        "4) 동일 오류가 계속되면 오류 로그와 주문 번호를 첨부해 문의"
    )
    return {"answer": answer, "trace": ["tech_node: 체크리스트 응답"]}

def generate_node(state: ConsultState) -> dict:
    """각 분기 결과를 자연스러운 최종 응답으로 정리"""
    msg = AIMessage(content=state["answer"])
    return {"messages": [msg], "trace": ["generate_node 완료"]}

def route_intent(state: ConsultState) -> str:
    return state["intent"]

builder = StateGraph(ConsultState)
builder.add_node("classify", classify_node)
builder.add_node("faq_node", faq_node)
builder.add_node("refund_node", refund_node)
builder.add_node("tech_node", tech_node)
builder.add_node("generate", generate_node)

builder.add_edge(START, "classify")
builder.add_conditional_edges(
    "classify", route_intent,
    {"faq": "faq_node", "refund": "refund_node", "tech": "tech_node"},
)
builder.add_edge("faq_node", "generate")
builder.add_edge("refund_node", "generate")
builder.add_edge("tech_node", "generate")
builder.add_edge("generate", END)

graph = builder.compile()

if __name__ == "__main__":
    for q in [
        "영수증 재발급은 어떻게 하나요?",
        "A-100 주문 환불하고 싶어요",
        "API 연결이 안 되는데 어떻게 확인하죠?",
    ]:
        print(f"\n{'='*60}\nQ: {q}")
        out = graph.invoke(
            {"messages": [("user", q)]},
            config={"recursion_limit": 10},
        )
        print("최종:", out["answer"])
        print("TRACE:", out["trace"])
```

**2단계 — 실행·검증**
```bash
python routing_graph.py
```
- 질문 1 → `faq` → FAQ 답변, 질문 2 → `refund` → `A-100` 조회 결과 기반 판단, 질문 3 → `tech` → 체크리스트.
- `TRACE` 리스트에 **여러 노드의 로그가 모두 누적**됨 → `operator.add` Reducer 동작 확인.
- `recursion_limit=10`으로 무한 루프 차단.

**3단계 — 막힐 때 체크리스트**
- [ ] `InvalidUpdateError: Can receive only one value per step` → `trace`에 `Annotated[list[str], operator.add]` 누락.
- [ ] `KeyError: 'faq'` → `IntentResult`가 허용 라벨 외 값을 반환; `Literal` 제약과 `route_intent` 폴백 확인.
- [ ] `GraphRecursionError` → 조건부 엣지가 `generate`로 수렴하지 못하는지 그래프 그림 점검.

---

### 실습 5: `MemorySaver` 스레드 유지 + HITL 승인 상담 루프 (D60, 4시간)

**목표:** Checkpointer로 `thread_id`별 대화를 이어가고, 환불·주문 취소 같은 **민감 작업 전 사용자 승인**을 받는 안전한 상담 Agent를 구현한다. 공식 `interrupt` + `Command(resume=...)` 패턴도 함께 확인한다.

**1단계 — `memory_hitl_agent.py` 작성 (실행 가능한 승인 루프 + 공식 API 안내)**
```python
"""D60: MemorySaver Checkpointer + HITL 승인 상담 Agent"""
import os
from typing import Annotated, Literal, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command, interrupt   # 공식 HITL API
from order_tools import get_order_status
from pydantic import BaseModel, Field

load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))

class ParseResult(BaseModel):
    intent: Literal["chat", "refund", "cancel"] = Field(description="일반상담=chat, 환불=refund, 취소=cancel")
    order_id: str = Field(description="주문 번호, 없으면 빈 문자열")

class SafeConsultState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    intent: str
    order_id: str
    pending_action: str          # "refund_execute" 등 민감 작업
    approved: bool
    answer: str

def parse_intent(state: SafeConsultState) -> dict:
    text = state["messages"][-1].content
    res = llm.with_structured_output(ParseResult).invoke(
        "문의에서 (intent: chat/refund/cancel, order_id)를 추출하라. 주문번호 없으면 빈 문자열.\n" + text
    )
    return {"intent": res.intent, "order_id": res.order_id,
            "pending_action": res.intent if res.intent in ("refund", "cancel") else ""}

def normal_reply(state: SafeConsultState) -> dict:
    ans = llm.invoke(
        "너는 친절한 상담원이다. 이전 대화를 반영해 한국어로 2문장 이내 답하라.\n"
        + state["messages"][-1].content
    ).content
    return {"answer": ans}

def sensitive_review(state: SafeConsultState) -> dict:
    """민감 작업은 실행 전 사용자 승인을 요구한다."""
    oid = state["order_id"]
    info = get_order_status(oid) if oid else {"ok": False, "error": "주문 번호가 없습니다."}
    if not info["ok"]:
        return {"answer": info["error"], "approved": False, "pending_action": ""}
    data = info["data"]
    msg = (f"[승인 요청] {oid} 주문({data['status']}, {data['total_amount']:,}원)에 대해 "
           f"'{state['pending_action']}' 작업을 진행할까요? (승인/거부)")
    return {"answer": msg, "approved": False}

def sensitive_execute(state: SafeConsultState) -> dict:
    """approved=True일 때만 실제 실행(여기서는 접수 로그)"""
    if not state["approved"]:
        return {"answer": "승인되지 않아 작업을 취소했습니다.", "pending_action": ""}
    # ✅ 실제 운영: 쓰기 전용 커넥션 + 트랜잭션 + 감사 로그 기록
    return {"answer": f"{state['order_id']} 주문의 {state['pending_action']} 요청이 접수되었습니다.",
            "pending_action": ""}

def finish(state: SafeConsultState) -> dict:
    return {"messages": [AIMessage(content=state["answer"])]}

def route_after_parse(state: SafeConsultState) -> str:
    """승인 플래그가 이미 True면 바로 실행, 아니면 승인 요청 노드로"""
    if state.get("approved") and state["pending_action"]:
        return "sensitive_execute"
    return "sensitive_review" if state["pending_action"] else "normal_reply"

builder = StateGraph(SafeConsultState)
builder.add_node("parse_intent", parse_intent)
builder.add_node("normal_reply", normal_reply)
builder.add_node("sensitive_review", sensitive_review)
builder.add_node("sensitive_execute", sensitive_execute)
builder.add_node("finish", finish)
builder.add_edge(START, "parse_intent")
builder.add_conditional_edges("parse_intent", route_after_parse, {
    "sensitive_review": "sensitive_review",
    "sensitive_execute": "sensitive_execute",
    "normal_reply": "normal_reply",
})
builder.add_edge("normal_reply", "finish")
builder.add_edge("sensitive_review", "finish")   # 승인 요청만 출력하고 종료
builder.add_edge("sensitive_execute", "finish")
builder.add_edge("finish", END)

checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)

if __name__ == "__main__":
    thread_id = "customer-C01"
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 15}

    print("Q: 제 주문번호는 A-100이에요")
    out = graph.invoke({"messages": [("user", "제 주문번호는 A-100이에요")]}, config=config)
    print("A:", out["answer"])

    print("\nQ: A-100 환불해 주세요")
    out = graph.invoke({"messages": [("user", "A-100 환불해 주세요")]}, config=config)
    print("A:", out["answer"])
    decision = input("승인하시겠습니까? (승인/거부): ").strip()
    if decision == "승인":
        out = graph.invoke({"approved": True, "pending_action": "refund"}, config=config)
        print("A:", out["answer"])
    else:
        print("A: 사용자 거부로 환불을 진행하지 않았습니다.")

    print("\nQ: 방금 말한 주문번호가 뭐였죠?  (MemorySaver로 이력 유지 확인)")
    out = graph.invoke({"messages": [("user", "방금 말한 주문번호가 뭐였죠?")]}, config=config)
    print("A:", out["answer"])

    # ── 공식 LangGraph interrupt + Command(resume=...) 개념 예시 ──────────
    # def refund_execute(state):
    #     decision = interrupt({"order_id": state["order_id"], "message": "환불 승인?"})
    #     if decision != "승인":
    #         return {"answer": "거부됨"}
    #     return {"answer": "환불 접수됨"}
    # graph2 = builder.compile(checkpointer=MemorySaver(), interrupt_before=["sensitive_execute"])
    # graph2.invoke({"messages": [("user", "A-100 환불")]}, config=config)   # 일시정지
    # graph2.get_state(config)                                              # 대기 상태 조회
    # graph2.invoke(Command(resume="승인"), config=config)                   # 재개
```

**2단계 — 실행·검증**
```bash
python memory_hitl_agent.py
```
- `"승인"` 입력 → `"A-100 주문의 refund 요청이 접수되었습니다."`
- `"거부"` 입력 → 진행하지 않음.
- 마지막 `"방금 말한 주문번호가 뭐였죠?"`에서 `A-100`을 기억 → `MemorySaver` + `thread_id` 동작 확인.
- `thread_id`를 `"customer-C02"`로 바꿔 실행하면 이전 대화가 **완전히 격리**됨.

**3단계 — 막힐 때 체크리스트**
- [ ] 승인 후에도 승인 요청만 반복됨 → 재호출 시 `{"approved": True, "pending_action": "refund"}`를 전달했는지, `route_after_parse`가 `state.get("approved")`를 확인해 `sensitive_execute`로 분기하는지 확인.
- [ ] `interrupt_before`가 안 멈춤 → `compile(checkpointer=MemorySaver(), interrupt_before=[...])`에 체크포인터가 함께 있는지 확인.
- [ ] 대화가 안 이어짐 → 매 `invoke`에 **동일한 `config["configurable"]["thread_id"]`** 사용.

---

## 5. 미니 프로젝트 / 종합 과제

### 과제명: **안전한 주문·환불 상담 Agent**

**목표:** Tool Calling·SQLite 주문 조회·LangGraph 조건부 분기·`MemorySaver`·HITL 승인을 하나의 상담 서비스로 통합합니다. "자연어로 주문을 조회하고, 민감 작업은 사람 승인 후에만 접수하는" 에이전트를 완성해 13주차 MCP·고도화 Agent의 기반으로 삼습니다.

### 필수 요구사항 (5개)

1. SQLite `customers`/`products`/`orders` 3-table + 최소 5건 샘플 데이터, **모든 조회는 SQL 파라미터 바인딩 + 읽기 전용 모드**.
2. 순수 OpenAI SDK Tool Calling 루프(`max_steps` 포함)로 **최소 3개 조회 도구**를 구현하고, LangChain `@tool`/`bind_tools` 병기본을 함께 제출.
3. LangGraph `StateGraph` + `TypedDict` + `Annotated` Reducer + `add_conditional_edges`로 **3갈래 이상 분기**(예: 일반/환불/기술지원) 구현.
4. `MemorySaver` + `thread_id`로 최소 3턴 대화가 유지되고, **서로 다른 `thread_id` 간 이력이 격리**됨을 시연.
5. 환불·취소 등 **민감 작업 실행 전 사용자 승인(HITL)** 로직과 실행 횟수·토큰 한도 가드레일 구현.

### 도전 요구사항 (2개)

1. 공식 `interrupt()` + `Command(resume=...)` 또는 `interrupt_before`를 사용해 **체크포인트 기반 재개(replay)**를 구현하고, 승인/거부 두 시나리오 로그를 제출할 것.
2. FastAPI로 `/ask`·`/approve` REST 엔드포인트를 노출해 Streamlit 또는 간단 HTML에서 승인 버튼을 누르는 HITL UI를 만들 것.

### 제출물

| 항목 | 내용 |
|---|---|
| GitHub 주소 | `week12-safe-order-agent` 저장소 (`init_orders_db.py`, `order_tools.py`, `sdk_loop.py`, `routing_graph.py`, `memory_hitl_agent.py`, `README.md`) |
| README 항목 | 설치·DB 초기화·실행 순서, 도구 스키마 표, 분기 그래프(Mermaid), 보안 체크리스트, 승인/거부 시연 캡처 |
| 시연 방법 | `python init_orders_db.py` → `python memory_hitl_agent.py` → 3턴 대화 + 환불 승인/거부 분기 확인 |
| 제출 기한 | **D60 오후 17:00** |

### 평가표 (100점)

| 평가 항목 | 배점 | 채점 기준 |
|---|---|---|
| 순수 SDK Tool Calling 이해 | 20 | 5단계·`tool_call_id` 매칭·`max_steps`·예외 전달 |
| SQLite 도구·SQL 보안 | 20 | 3도구 정상, 파라미터 바인딩, 읽기 전용 접근 |
| LangGraph 상태·분기 설계 | 20 | `StateGraph`·`TypedDict`·Reducer·`add_conditional_edges` |
| 메모리·스레드 격리 | 15 | `MemorySaver` + `thread_id` 3턴 유지 및 격리 |
| HITL·가드레일 | 15 | 민감 작업 전 승인, 실행 한도, 감사 로그 |
| 코드 품질·문서화 | 10 | 타입 힌트, Mermaid 그래프, README 재현성 |
| **합계** | **100** | |

### 참고용 핵심 뼈대 코드 (시작 구조 — 정답 아님)

```python
# routing_graph.py — 직접 완성해 보십시오
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

class State(TypedDict):
    messages: Annotated[list, add_messages]
    intent: str
    order_id: str
    approved: bool
    answer: str
    # TODO 1: operator.add Reducer를 쓰는 trace 필드 추가

# TODO 2: classify / faq / refund_check / tech_checklist / finish 노드 작성
# TODO 3: add_conditional_edges로 intent별 분기
# TODO 4: compile(checkpointer=MemorySaver()) 후 thread_id로 3턴 시연
# TODO 5: 환불 실행 직전 input() 또는 interrupt() 승인 로직 삽입
```

---

## 6. 복습 퀴즈 (10문항)

> **Q1.** Tool Calling에서 `message.tool_calls`를 받은 직후의 상태로 옳은 것은?  
> A. 이미 함수가 실행되어 DB가 변경되었다  
> B. 아직 아무 함수도 실행되지 않았고, 호출 요청 JSON만 생성된 상태다  
> C. 최종 자연어 답변이 이미 완성되었다  
> D. `tool_choice`가 자동으로 `none`으로 바뀐다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
LLM은 함수를 **실행할 수 없으므로** `name`과 `arguments` JSON만 반환합니다. 실제 실행은 우리 서버 코드가 수행하고, 결과를 `role: "tool"` 메시지로 되돌려 주어야 비로소 최종 답변이 생성됩니다.

</details>

> **Q2.** Tool Calling 5단계의 올바른 순서는?  
> A. 메시지 → 함수 실행 → `tool_calls` → tool 메시지 → 답변  
> B. 메시지 → `tool_calls` → 함수 실행 → `role:'tool'` 메시지 → 최종 답변  
> C. tool 메시지 → 메시지 → `tool_calls` → 답변 → 함수 실행  
> D. `tool_choice` → 답변 → `tool_calls` → 함수 실행

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
① 사용자 메시지+스키마 전송 → ② 모델이 `tool_calls` 반환 → ③ 애플리케이션이 함수 실행 → ④ `{"role":"tool","tool_call_id":...}`로 결과 주입 → ⑤ 모델이 최종 자연어 답변 생성, 순서입니다.

</details>

> **Q3.** parallel tool calls에서 2개의 `tool_calls`가 왔을 때 tool 메시지 작성 규칙은?  
> A. 두 메시지에 같은 `tool_call_id`를 넣는다  
> B. 각 `tool_call_id`에 대응하는 `role:'tool'` 메시지를 **각각** 보낸다  
> C. 한 tool 메시지에 결과를 이어 붙인다  
> D. tool 메시지를 생략하고 `user` 메시지로 보낸다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
각 호출의 `tc.id`와 동일한 `tool_call_id`를 가진 `role:"tool"` 메시지가 **1:1로** 따라와야 API가 400 없이 수락합니다. 순서도 요청 순서와 맞추는 것이 안전합니다.

</details>

> **Q4.** Tool Calling에서 `max_steps`(최대 반복 횟수)를 두는 주된 이유는?  
> A. 모델의 vocabulary를 줄이기 위해  
> B. 무한 루프와 예상치 못한 API 비용 폭증을 막기 위해  
> C. SQLite 인덱스를 생성하기 위해  
> D. `temperature`를 0으로 고정하기 위해

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
모델이 실패를 반복하며 같은 도구를 계속 호출하면 루프가 종료되지 않아 **토큰·DB 비용이 무한히 늘어납니다.** `max_steps`, `max_tokens`, `recursion_limit`은 에이전트의 필수 안전핀입니다.

</details>

> **Q5.** SQL Injection을 막기 위해 주문 조회 도구에서 반드시 지켜야 할 것은?  
> A. 모델이 만든 SQL 문자열을 그대로 `executescript`에 전달  
> B. `f"SELECT ... WHERE id='{order_id}'"` 문자열 보간  
> C. `cursor.execute("... WHERE id = ?", (order_id,))` 파라미터 바인딩  
> D. 주문 번호를 Base64로 인코딩

<details><summary>정답 및 해설 보기</summary>

**정답: C**  
LLM이 생성한 인자는 **신뢰할 수 없는 입력**입니다. `?` 플레이스홀더 바인딩은 값을 데이터로만 취급해 `' OR '1'='1` 같은 삽입을 원천 차단합니다. 조회 도구에는 읽기 전용 계정도 함께 적용하십시오.

</details>

> **Q6.** Chain과 Agent의 가장 본질적인 차이는?  
> A. Chain은 Python, Agent는 Java로만 만든다  
> B. Chain은 실행 경로가 고정되어 있고, Agent는 매 단계 LLM이 다음 행동을 동적으로 결정한다  
> C. Agent는 항상 RPC를 쓴다  
> D. Chain은 도구를 쓸 수 없다

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
Chain은 개발자가 `prompt | model | parser` 순서를 **미리 고정**하므로 예측 가능하고 비용이 일정합니다. Agent는 **Planning–Action–Observation 루프**로 경로가 실행 중에 결정되므로 유연하지만 루프·비용·권한 통제가 필수입니다.

</details>

> **Q7.** LangChain 1.x `create_agent`로 시스템 프롬프트를 전달하는 인자명은?  
> A. `system_prompt`  B. `prompt`  C. `prefix`  D. `instructions`

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
`from langchain.agents import create_agent`는 `model`, `tools`, `system_prompt`를 받습니다. 반면 LangGraph `from langgraph.prebuilt import create_react_agent`는 **`prompt`**를 받으므로 두 빌더의 인자명 차이에 주의하십시오.

</details>

> **Q8.** LangGraph에서 여러 노드가 같은 `trace` 키에 리스트를 반환할 때, 모든 로그를 **누적**시키려면 어떻게 선언해야 하는가?  
> A. `trace: list[str]`  
> B. `trace: Annotated[list[str], operator.add]`  
> C. `trace: str`  
> D. `trace: dict[str, str]`

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
`Annotated[list[str], operator.add]`는 **Reducer**를 지정해 새 리스트를 덮어쓰는 대신 기존 리스트에 이어 붙입니다. 대화 이력이라면 `Annotated[list[BaseMessage], add_messages]`를 사용합니다. Reducer 없이는 마지막 노드의 값만 남습니다.

</details>

> **Q9.** `MemorySaver` + `thread_id`를 사용할 때 대화가 이어지지 않는 가장 흔한 원인은?  
> A. `temperature`가 0이라서  
> B. `compile(checkpointer=MemorySaver())`을 빠뜨렸거나 매 호출 `thread_id`가 달라졌기 때문  
> C. `add_conditional_edges`를 써서  
> D. `role: "tool"` 메시지를 써서

<details><summary>정답 및 해설 보기</summary>

**정답: B**  
체크포인터가 컴파일에 연결되어 있어야 상태가 저장되고, **동일한 `config["configurable"]["thread_id"]`**로 호출해야 이전 상태가 복원됩니다. `MemorySaver`는 인메모리이므로 프로세스 재시작 시 사라집니다(운영은 `SqliteSaver` 등).

</details>

> **Q10.** 환불 실행 전 Human-in-the-loop을 구현할 때 공식 LangGraph 패턴으로 옳은 것은?  
> A. `interrupt()` 또는 `interrupt_before=[...]`로 멈춘 뒤 `Command(resume="승인")`으로 재개한다  
> B. `temperature`를 2로 올린다  
> C. `tools=[]`로 비운다  
> D. `recursion_limit`을 1로 설정한다

<details><summary>정답 및 해설 보기</summary>

**정답: A**  
`interrupt()`(노드 내부) 또는 `compile(checkpointer=..., interrupt_before=["..."])`(노드 직전)로 실행을 멈추고 체크포인트에 상태를 보관한 뒤, 사람의 결정으로 `Command(resume="승인")`을 전달해 **정확히 그 지점부터** 이어갑니다. 교실에서는 `input()` 승인 루프로 같은 원리를 먼저 체득합니다.

</details>

---

## 7. 다음 주 예고 및 추천 자료

### 다음 주 연결 포인트 (13주차: Agent 심화와 MCP 1)

이번 주 만든 **Tool Calling + LangGraph 라우팅 Agent**는 13주차에서 외부 시스템과 표준 프로토콜로 연결됩니다. **MCP(Model Context Protocol)**는 "AI 모델이 외부 도구·데이터를 조회하는 범용 규격"으로, 이번 주 직접 작성한 `tools` 스키마와 `dispatch`가 **MCP Server의 `tools/list`·`tools/call`**로 확장되는 과정을 다룹니다. 또한 멀티 에이전트 협업·Middleware·장기 메모리·관측성(LangSmith)을 통해 상담 Agent를 운영 수준으로 끌어올립니다.

### 추천 공식 자료

| 자료 | 주소 | 활용 포인트 |
|---|---|---|
| OpenAI Function Calling 가이드 | https://platform.openai.com/docs/guides/function-calling | `tools`, `tool_choice`, `tool_calls` 공식 명세 |
| LangChain Agents (`create_agent`) | https://docs.langchain.com/oss/python/langchain/agents | LangChain 1.x 에이전트·미들웨어 |
| LangChain Python 문서 | https://python.langchain.com/docs/ | `@tool`, `bind_tools`, LCEL 레퍼런스 |
| LangGraph 문서 | https://langchain-ai.github.io/langgraph/ | `StateGraph`, Reducer, Checkpointer, `interrupt`, HITL |
| Model Context Protocol | https://modelcontextprotocol.io/ | 다음 주 MCP 스펙·Server 구현 |

### 주차 이동

- **이전 주차:** [11주차: RAG 심화와 Spring AI](./11주차_RAG_심화와_Spring_AI.md)
- **다음 주차:** [13주차: Agent 심화와 MCP 1](./13주차_Agent_심화와_MCP_1.md)
