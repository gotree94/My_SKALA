# 2주차: JavaScript 심화와 Vue

> **소속 영역:** 웹 프론트엔드 / Vue 3 | **주차 시간:** 40h | **과목별 배분:** HTML/CSS/JS 8h + Vue 32h (합 40h)  
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)  
> **주차 이동:** [01주차로 이동](./01주차_Git과_웹프론트엔드_기초.md) | [03주차로 이동](./03주차_Java_객체지향_프로그래밍.md)

---

## 1. 학습 개요

### 1.1 학습 목표

1. `localStorage`, JSON 직렬화, ES Module, `Promise/async/await/fetch`를 사용해 브라우저 데이터 저장과 비동기 통신을 구현할 수 있습니다.
2. Vite 기반 Vue 3 프로젝트를 생성하고 SFC(Single File Component)와 `<script setup>` Composition API 구조를 이해할 수 있습니다.
3. `ref/reactive`, `v-if/v-for/v-bind/v-on`, `v-model`, `computed`, `watch`를 활용해 반응형 UI를 구현할 수 있습니다.
4. 컴포넌트를 props/emits/slot으로 분리하고 생명주기(`onMounted`)를 이해하여 재사용 가능한 화면을 구성할 수 있습니다.
5. composable로 로직을 재사용하고 Pinia(state/getters/actions)와 Vue Router 기초를 적용해 작은 SPA를 구성할 수 있습니다.
6. 1주차 Todo 앱을 Vue 방식으로 마이그레이션하며 상태 중심 UI 개발 흐름을 설명할 수 있습니다.

### 1.2 선수 지식

- 1주차 Git 기본 명령(`add/commit/push/branch`) 사용 경험
- HTML/CSS 레이아웃(Flexbox/Grid)과 기본 JavaScript 문법
- DOM 선택/이벤트 처리, 배열 메서드(`map/filter/reduce`) 이해
- Node.js LTS 설치(설치 방법은 [개발환경 설치 가이드](./00_개발환경_설치_가이드.md) 참고)

### 1.3 핵심 키워드

`localStorage`, `JSON`, `ES Module`, `Promise`, `async/await`, `fetch`, `Vite`, `Vue 3`, `SFC`, `<script setup>`, `Composition API`, `ref`, `reactive`, `computed`, `watch`, `props`, `emits`, `slot`, `Pinia`, `Vue Router`, `SPA`

### 1.4 이번 주 최종 산출물

- `localStorage`와 `fetch`가 적용된 **Todo 앱 완성본**(필터 포함) + GitHub Pages 배포 URL
- Vue 3로 마이그레이션한 **Todo 앱(Vue 버전)**
- 컴포넌트 분리된 Todo 화면(`TodoHeader/Form/List/Item/Filter`)
- Pinia + Vue Router가 적용된 **Todo·북마크 대시보드 미니 프로젝트**

---

## 2. 주차 시간표 (40시간)

| 일차 | 과목(시간) | 오전 (3h) | 오후 (5h) | 일일 산출물 |
|---|---:|---|---|---|
| D06 | HTML/CSS/JS (8h) | 퀴즈 0.5h + localStorage·JSON·ES Module·Promise/async/await·fetch 2.5h | Todo 앱 완성(필터, localStorage, fetch) 및 GitHub Pages 배포 4h + 리뷰/회고 1h | Todo 앱 완성본, 배포 URL |
| D07 | Vue (8h) | 퀴즈 0.5h + Vite 프로젝트 생성, SFC·script setup, ref/reactive, v-if/v-for/v-bind/v-on 2.5h | Todo 앱을 Vue로 마이그레이션 4h + 리뷰/회고 1h | Vue Todo 1차 |
| D08 | Vue (8h) | 퀴즈 0.5h + computed, watch, methods, v-model, class/style 바인딩 2.5h | 검색·정렬·통계 computed, 필터 탭 4h + 리뷰/회고 1h | 검색/필터/통계 기능 |
| D09 | Vue (8h) | 퀴즈 0.5h + 컴포넌트 설계, props·emits·slot, 생명주기(onMounted) 2.5h | TodoHeader/Form/List/Item/Filter로 컴포넌트 분리 4h + 리뷰/회고 1h | 컴포넌트 분리 구조 |
| D10 | Vue (8h) | 퀴즈 0.5h + composable 재사용, Pinia(state/getters/actions), Vue Router 기초 2.5h | 컴포넌트 기반 화면 미니 프로젝트(Pinia+Router 적용 Todo·북마크 대시보드) 4h + 리뷰/회고 1h | 대시보드 미니 프로젝트 |

> **운영 원칙:** 하루 8시간은 `오전 3h(퀴즈 0.5h + 이론 2.5h) + 오후 5h(실습 4h + 리뷰/회고 1h)`로 운영합니다. Vue 실습은 "상태가 바뀌면 화면이 바뀐다"는 흐름을 눈으로 확인하며 진행합니다.

---

## 3. 이론 정리 (강의 노트)

### 3.1 localStorage와 JSON

`localStorage`는 브라우저에 키-값 문자열 데이터를 영구 저장하는 Web Storage API입니다. 새로고침이나 브라우저 재시작 후에도 데이터가 유지되므로 Todo 목록, 사용자 설정(다크모드, 필터 상태) 같은 가벼운 클라이언트 상태 저장에 적합합니다. 단, 문자열만 저장할 수 있기 때문에 객체/배열은 `JSON.stringify`로 직렬화하고, 읽을 때 `JSON.parse`로 역직렬화해야 합니다.

```javascript
// storage.js - localStorage 유틸리티
const STORAGE_KEY = "skala.todos.v1";

export function loadTodos() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return []; // 저장된 값이 없으면 빈 배열
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch (error) {
    // JSON 파싱 실패(손상된 데이터) 시 앱이 죽지 않도록 방어합니다.
    console.error("Failed to load todos:", error);
    return [];
  }
}

export function saveTodos(todos) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(todos));
}

export function clearTodos() {
  localStorage.removeItem(STORAGE_KEY);
}
```

```javascript
// 사용 예시
import { loadTodos, saveTodos } from "./storage.js";

const todos = loadTodos();
todos.push({ id: Date.now(), text: "Vue 공부", done: false });
saveTodos(todos);
```

**localStorage 주의사항**

| 항목 | 설명 |
|---|---|
| 저장 형식 | 문자열만 저장 가능 (객체는 JSON 변환 필요) |
| 용량 | 브라우저별 대략 5~10MB |
| 수명 | 직접 삭제하거나 브라우저 데이터 삭제 전까지 유지 |
| 보안 | 민감정보(토큰/비밀번호) 저장 금지 |
| 동기 API | 메인 스레드에서 동작하므로 큰 데이터 빈번 저장은 피함 |

**흔한 실수와 해결법**
- 실수: 객체를 그대로 저장해 `[object Object]`가 저장됩니다. → 해결: 반드시 `JSON.stringify`/`JSON.parse`를 사용합니다.
- 실수: `JSON.parse`가 예외를 던져 앱이 멈춥니다. → 해결: `try/catch`와 기본값(`[]`, `{}`)을 둡니다.
- 실수: 저장 키 이름이 충돌합니다. → 해결: `appName.feature.version` 형태로 키 네임스페이스를 사용합니다.

### 3.2 ES Module

ES Module(ESM)은 JavaScript 코드를 파일 단위로 분리하고 `import/export`로 연결하는 표준 모듈 시스템입니다. 모듈을 사용하면 전역 변수 충돌을 줄이고, 기능별로 파일을 나눠 유지보수하기 쉬워집니다. 브라우저에서 ESM을 사용하려면 `script` 태그에 `type="module"`을 지정합니다.

```html
<!-- index.html -->
<script type="module" src="./js/main.js"></script>
```

```javascript
// js/utils.js
export function formatDate(date = new Date()) {
  return new Intl.DateTimeFormat("ko-KR").format(date);
}

export function uid() {
  return crypto.randomUUID ? crypto.randomUUID() : String(Date.now());
}
```

```javascript
// js/todoService.js
import { uid } from "./utils.js";

export function createTodo(text) {
  return {
    id: uid(),
    text: text.trim(),
    done: false,
    createdAt: new Date().toISOString(),
  };
}
```

```javascript
// js/main.js
import { createTodo } from "./todoService.js";
import { loadTodos, saveTodos } from "./storage.js";

const todos = loadTodos();
todos.push(createTodo("ES Module 실습"));
saveTodos(todos);
console.log(todos);
```

**흔한 실수와 해결법**
- 실수: `file://`로 HTML을 열어 모듈 로딩/CORS 문제가 발생합니다. → 해결: VS Code Live Server 또는 `vite` 개발 서버로 실행합니다.
- 실수: import 경로에서 확장자(`.js`)를 빼먹어 브라우저가 찾지 못합니다. → 해결: 브라우저 ESM에서는 실제 파일 경로를 정확히 적습니다.
- 실수: default export와 named export를 혼동합니다. → 해결: 팀 규칙을 정하되, 학습 단계에서는 named export가 명시적이라 추천합니다.

### 3.3 Promise, async/await, fetch

비동기 처리는 네트워크 요청처럼 시간이 걸리는 작업을 기다리는 동안 화면이 멈추지 않게 하는 방식입니다. JavaScript에서 비동기 결과는 Promise로 표현됩니다. Promise는 `pending`(대기), `fulfilled`(성공), `rejected`(실패) 상태를 가집니다. `async/await`는 Promise를 더 읽기 쉬운 문법으로 다루게 해줍니다.

```javascript
// Promise 기본
const wait = (ms) =>
  new Promise((resolve) => {
    setTimeout(() => resolve(`${ms}ms 대기 완료`), ms);
  });

wait(500).then((message) => console.log(message));
```

```javascript
// fetch + async/await
async function fetchTodoSamples() {
  const response = await fetch("https://jsonplaceholder.typicode.com/todos?_limit=5");

  // HTTP 상태 코드 확인 (fetch는 404도 reject하지 않음)
  if (!response.ok) {
    throw new Error(`HTTP error: ${response.status}`);
  }

  const data = await response.json();
  return data.map((todo) => ({
    id: todo.id,
    text: todo.title,
    done: todo.completed,
  }));
}

async function main() {
  try {
    const todos = await fetchTodoSamples();
    console.log("fetched todos:", todos);
  } catch (error) {
    console.error("데이터를 불러오지 못했습니다:", error.message);
  }
}

main();
```

**async/await 흐름**

```text
call fetchTodoSamples()
  -> await fetch()        (네트워크 응답 대기)
  -> await response.json() (본문 파싱 대기)
  -> return mapped data
  -> try/catch에서 성공 또는 실패 처리
```

**흔한 실수와 해결법**
- 실수: `fetch` 후 `response.ok`를 확인하지 않습니다. → 해결: 4xx/5xx도 명시적으로 검사해 에러를 던집니다.
- 실수: `await`를 빼먹어 Promise 객체 자체를 사용합니다. → 해결: 비동기 함수 호출 결과를 사용할 때 `await` 또는 `then`을 적용합니다.
- 실수: 반복문 안에서 불필요한 순차 await를 남발합니다. → 해결: 독립 요청은 `Promise.all`로 병렬 처리합니다.

### 3.4 Vite 프로젝트 생성과 Vue SFC / `<script setup>`

Vite는 빠른 개발 서버와 빌드 도구입니다. Vue 3 공식 시작 방식으로 적합하며, 개발 중 변경 사항을 즉시 반영(HMR)해 학습 효율이 높습니다. Vue SFC(Single File Component)는 `.vue` 파일 하나에 `template`, `script`, `style`을 함께 두는 구성 방식입니다.

```bash
# 프로젝트 생성
npm create vite@latest vue-todo -- --template vue
cd vue-todo
npm install
npm run dev
```

```text
vue-todo/
  index.html
  package.json
  vite.config.js
  src/
    main.js
    App.vue
    components/
    assets/
```

```vue
<!-- src/App.vue -->
<script setup>
import { ref } from "vue";

// ref는 반응형 상태를 만듭니다. 템플릿에서는 자동으로 .value가 언랩됩니다.
const title = ref("SKALA Vue Todo");
const count = ref(0);

function increment() {
  count.value += 1; // script에서는 .value로 접근합니다.
}
</script>

<template>
  <main class="container">
    <h1>{{ title }}</h1>
    <p>현재 카운트: {{ count }}</p>
    <button type="button" @click="increment">+1</button>
  </main>
</template>

<style scoped>
.container {
  max-width: 720px;
  margin: 40px auto;
  font-family: Arial, sans-serif;
}
button {
  padding: 8px 14px;
}
</style>
```

```javascript
// src/main.js
import { createApp } from "vue";
import App from "./App.vue";

createApp(App).mount("#app");
```

**흔한 실수와 해결법**
- 실수: `script setup`에서 `ref` 값을 `count++`처럼 바꿉니다. → 해결: script에서는 `count.value++`를 사용합니다. 템플릿에서는 `{{ count }}`로 씁니다.
- 실수: Vue를 CDN 예제와 Vite 프로젝트 구조를 섞어 사용합니다. → 해결: 본 과정은 Vite + SFC + `<script setup>` 기준으로 통일합니다.

### 3.5 ref/reactive와 템플릿 디렉티브(v-if/v-for/v-bind/v-on)

Vue의 핵심은 **반응형 상태(state)**입니다. 상태가 바뀌면 Vue가 필요한 DOM을 자동으로 갱신합니다. `ref`는 원시값/객체 모두 감쌀 수 있는 일반적인 반응형 컨테이너이고, `reactive`는 객체 자체를 반응형으로 만듭니다. 초보 단계에서는 `ref`를 기본으로 사용하는 것을 권장합니다.

```vue
<script setup>
import { ref, reactive } from "vue";

const newTodo = ref("");
const filter = ref("all");
const state = reactive({
  todos: [
    { id: 1, text: "HTML 복습", done: true },
    { id: 2, text: "Vue 시작", done: false },
  ],
});

function addTodo() {
  const text = newTodo.value.trim();
  if (!text) return;
  state.todos.push({ id: Date.now(), text, done: false });
  newTodo.value = "";
}

function removeTodo(id) {
  state.todos = state.todos.filter((todo) => todo.id !== id);
}
</script>

<template>
  <section>
    <h2>Todo</h2>

    <input
      v-model="newTodo"
      type="text"
      placeholder="할 일을 입력하세요"
      @keyup.enter="addTodo"
    />
    <button type="button" @click="addTodo">추가</button>

    <p v-if="state.todos.length === 0">할 일이 없습니다.</p>

    <ul v-else>
      <li v-for="todo in state.todos" :key="todo.id">
        <label>
          <input type="checkbox" v-model="todo.done" />
          <span :class="{ done: todo.done }">{{ todo.text }}</span>
        </label>
        <button type="button" @click="removeTodo(todo.id)">삭제</button>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.done {
  text-decoration: line-through;
  color: #888;
}
</style>
```

**디렉티브 요약**

| 디렉티브 | 역할 | 예시 |
|---|---|---|
| `v-if` / `v-else` | 조건부 렌더링 | 빈 목록 메시지 표시 |
| `v-for` | 목록 렌더링 | todo 배열 반복 |
| `v-bind` (`:`) | 속성 바인딩 | `:class`, `:key`, `:href` |
| `v-on` (`@`) | 이벤트 바인딩 | `@click`, `@keyup.enter` |
| `v-model` | 양방향 입력 바인딩 | input/checkbox 값 연결 |

**흔한 실수와 해결법**
- 실수: `v-for`에 `:key`를 빼먹거나 index를 습관적으로 사용합니다. → 해결: 가능한 고유 id를 key로 사용합니다.
- 실수: `reactive`로 선언한 객체를 통째로 재할당해 반응성을 잃습니다. → 해결: 객체 속성을 갱신하거나 `ref`를 사용합니다.
- 실수: DOM을 직접 조작(`document.querySelector`)하려 합니다. → 해결: Vue에서는 상태를 바꾸고 템플릿이 반응하도록 설계합니다.

### 3.6 computed, watch, methods, v-model, class/style 바인딩

`computed`는 기존 상태로부터 계산되는 파생 상태입니다. 캐싱되기 때문에 의존값이 바뀔 때만 다시 계산되어 성능과 가독성에 유리합니다. `watch`는 특정 상태 변화에 반응해 부수 효과(저장, API 호출, 로그)를 수행할 때 사용합니다. 단순 화면 계산은 computed, 부수 효과는 watch라는 기준을 기억하면 됩니다.

```vue
<script setup>
import { computed, ref, watch } from "vue";

const todos = ref([
  { id: 1, text: "Vue 문법 복습", done: true },
  { id: 2, text: "Pinia 예습", done: false },
]);
const keyword = ref("");
const filter = ref("all"); // all | active | done
const sortBy = ref("latest"); // latest | name

const filteredTodos = computed(() => {
  const lowered = keyword.value.trim().toLowerCase();
  let result = todos.value.filter((todo) =>
    todo.text.toLowerCase().includes(lowered)
  );

  if (filter.value === "active") result = result.filter((t) => !t.done);
  if (filter.value === "done") result = result.filter((t) => t.done);

  if (sortBy.value === "name") {
    result = [...result].sort((a, b) => a.text.localeCompare(b.text, "ko"));
  } else {
    result = [...result].sort((a, b) => b.id - a.id);
  }
  return result;
});

const stats = computed(() => {
  const total = todos.value.length;
  const done = todos.value.filter((t) => t.done).length;
  const active = total - done;
  const rate = total === 0 ? 0 : Math.round((done / total) * 100);
  return { total, done, active, rate };
});

watch(
  todos,
  (newTodos) => {
    localStorage.setItem("vue.todos", JSON.stringify(newTodos));
  },
  { deep: true }
);
</script>

<template>
  <section>
    <input v-model="keyword" placeholder="검색어" />
    <select v-model="sortBy">
      <option value="latest">최신순</option>
      <option value="name">이름순</option>
    </select>

    <div class="filters">
      <button :class="{ active: filter === 'all' }" @click="filter = 'all'">전체</button>
      <button :class="{ active: filter === 'active' }" @click="filter = 'active'">진행중</button>
      <button :class="{ active: filter === 'done' }" @click="filter = 'done'">완료</button>
    </div>

    <p :style="{ fontWeight: 'bold', color: stats.rate === 100 ? 'green' : '#333' }">
      총 {{ stats.total }}개 / 완료 {{ stats.done }}개 / 진행 {{ stats.active }}개 ({{ stats.rate }}%)
    </p>

    <ul>
      <li v-for="todo in filteredTodos" :key="todo.id">{{ todo.text }}</li>
    </ul>
  </section>
</template>
```

**흔한 실수와 해결법**
- 실수: computed 안에서 API 호출이나 localStorage 저장 같은 부수 효과를 수행합니다. → 해결: computed는 계산만, 부수 효과는 watch나 이벤트 핸들러에서 처리합니다.
- 실수: `watch(todos, ...)`가 객체 내부 변경을 감지하지 못합니다. → 해결: 배열/객체 깊은 감시는 `{ deep: true }`를 사용합니다.

### 3.7 컴포넌트 설계, props/emits/slot, 생명주기

컴포넌트는 UI를 재사용 가능한 단위로 분리한 것입니다. 분리 기준은 "재사용 가능성", "책임의 명확성", "데이터 흐름의 단순성"입니다. Vue에서는 부모가 자식에게 `props`로 데이터를 전달하고, 자식은 `emits`로 부모에게 사건(event)을 알립니다. 이를 단방향 데이터 흐름이라고 합니다.

```vue
<!-- src/components/TodoItem.vue -->
<script setup>
defineProps({
  todo: { type: Object, required: true },
});

const emit = defineEmits(["toggle", "remove"]);
</script>

<template>
  <li class="todo-item">
    <label>
      <input
        type="checkbox"
        :checked="todo.done"
        @change="emit('toggle', todo.id)"
      />
      <span :class="{ done: todo.done }">{{ todo.text }}</span>
    </label>
    <button type="button" @click="emit('remove', todo.id)">삭제</button>
  </li>
</template>
```

```vue
<!-- src/components/TodoList.vue -->
<script setup>
import TodoItem from "./TodoItem.vue";

defineProps({
  todos: { type: Array, required: true },
});
const emit = defineEmits(["toggle", "remove"]);
</script>

<template>
  <ul>
    <TodoItem
      v-for="todo in todos"
      :key="todo.id"
      :todo="todo"
      @toggle="emit('toggle', $event)"
      @remove="emit('remove', $event)"
    />
  </ul>
  <p v-if="todos.length === 0">
    <slot name="empty">표시할 항목이 없습니다.</slot>
  </p>
</template>
```

```vue
<!-- 생명주기(onMounted) 예시 -->
<script setup>
import { onMounted, ref } from "vue";

const todos = ref([]);

onMounted(() => {
  // 컴포넌트가 화면에 마운트된 후 1회 실행됩니다.
  const raw = localStorage.getItem("vue.todos");
  todos.value = raw ? JSON.parse(raw) : [];
});
</script>
```

**흔한 실수와 해결법**
- 실수: 자식 컴포넌트가 props를 직접 수정합니다. → 해결: 자식은 emit으로 요청하고 부모가 실제 상태를 변경합니다.
- 실수: 컴포넌트를 너무 잘게 쪼개거나 반대로 한 파일에 다 넣습니다. → 해결: 입력(Form), 목록(List), 항목(Item), 필터(Filter)처럼 역할 기준으로 분리합니다.

### 3.8 Composable, Pinia, Vue Router 기초

Composable은 Vue Composition API 로직을 재사용하는 함수입니다. 보통 `useXxx` 이름을 사용합니다. 상태 관리가 여러 컴포넌트에 걸쳐 복잡해지면 Pinia를 사용합니다. Pinia는 `state`, `getters`, `actions`로 구성되며 Vue 공식 권장 상태 관리 라이브러리입니다. Vue Router는 URL 경로에 따라 컴포넌트를 보여주는 SPA 라우팅 도구입니다.

```javascript
// src/composables/useLocalStorage.js
import { ref, watch } from "vue";

export function useLocalStorage(key, defaultValue) {
  const stored = localStorage.getItem(key);
  const state = ref(stored ? JSON.parse(stored) : defaultValue);

  watch(
    state,
    (value) => {
      localStorage.setItem(key, JSON.stringify(value));
    },
    { deep: true }
  );

  return state;
}
```

```javascript
// src/stores/todoStore.js
import { defineStore } from "pinia";

export const useTodoStore = defineStore("todo", {
  state: () => ({
    todos: [],
    filter: "all",
  }),
  getters: {
    totalCount: (state) => state.todos.length,
    doneCount: (state) => state.todos.filter((t) => t.done).length,
    filteredTodos: (state) => {
      if (state.filter === "active") return state.todos.filter((t) => !t.done);
      if (state.filter === "done") return state.todos.filter((t) => t.done);
      return state.todos;
    },
  },
  actions: {
    addTodo(text) {
      const value = text.trim();
      if (!value) return;
      this.todos.push({ id: Date.now(), text: value, done: false });
    },
    toggleTodo(id) {
      const target = this.todos.find((t) => t.id === id);
      if (target) target.done = !target.done;
    },
    removeTodo(id) {
      this.todos = this.todos.filter((t) => t.id !== id);
    },
    setFilter(filter) {
      this.filter = filter;
    },
  },
});
```

```javascript
// src/router/index.js
import { createRouter, createWebHistory } from "vue-router";
import TodoPage from "../pages/TodoPage.vue";
import BookmarkPage from "../pages/BookmarkPage.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", redirect: "/todos" },
    { path: "/todos", component: TodoPage },
    { path: "/bookmarks", component: BookmarkPage },
  ],
});

export default router;
```

```javascript
// src/main.js
import { createApp } from "vue";
import { createPinia } from "pinia";
import App from "./App.vue";
import router from "./router";

createApp(App).use(createPinia()).use(router).mount("#app");
```

**흔한 실수와 해결법**
- 실수: 모든 상태를 Pinia에 넣습니다. → 해결: 여러 화면이 공유하는 상태만 Pinia에 두고, 입력값 같은 로컬 상태는 컴포넌트에 둡니다.
- 실수: 라우터를 설치했지만 `router-view`를 배치하지 않습니다. → 해결: `App.vue`에 `<RouterLink>`와 `<RouterView />`를 배치합니다.
- 실수: composable 안에서 컴포넌트 외부 문맥을 고려하지 않고 무분별하게 사용합니다. → 해결: composable은 재사용 가능한 상태/로직 단위로 작게 설계합니다.

### 3.9 GitHub Pages 배포와 Vite 설정

정적 프론트엔드 프로젝트는 GitHub Pages로 간단히 배포할 수 있습니다. Vite 프로젝트는 저장소 하위 경로(`/repo-name/`)에 배포되는 경우가 많으므로 `base` 설정이 중요합니다. 또한 배포 후 새로고침 시 라우터 경로가 404가 될 수 있어, 학습 단계에서는 Hash History 또는 404 처리 전략을 이해해야 합니다.

```javascript
// vite.config.js
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  base: "/vue-todo/", // GitHub 저장소 이름으로 변경
});
```

```bash
# 빌드
npm run build

# dist 폴더가 생성됩니다. GitHub Actions 또는 gh-pages 브랜치로 배포할 수 있습니다.
npm run preview
```

**흔한 실수와 해결법**
- 실수: 배포 후 화면이 하얗고 JS/CSS가 404입니다. → 해결: `vite.config.js`의 `base`가 저장소 이름과 일치하는지 확인합니다.
- 실수: 로컬에서는 되는데 GitHub Pages에서 라우팅이 깨집니다. → 해결: 기초 과정에서는 `createWebHashHistory()`를 사용하거나 GitHub Pages SPA fallback을 설정합니다.

### 3.10 Vue 디버깅과 개발 습관

Vue 개발에서는 "상태 → 템플릿 → 이벤트 → 상태 변경" 흐름을 추적하는 습관이 중요합니다. Vue Devtools를 설치하면 컴포넌트 트리, props, 반응형 상태, Pinia 스토어를 시각적으로 확인할 수 있습니다.

```vue
<script setup>
import { ref, watchEffect } from "vue";

const keyword = ref("");

watchEffect(() => {
  // 의존하는 반응형 값(keyword)이 바뀔 때마다 실행됩니다.
  console.log("keyword changed:", keyword.value);
});
</script>
```

**디버깅 체크리스트**

- 템플릿에 값이 안 보이면: `ref`를 script에서 `.value`로 바꿨는지 확인합니다.
- 목록이 안 그려지면: `v-for`의 `:key`와 배열 데이터 구조를 확인합니다.
- 이벤트가 안 먹히면: `@click="fn()"`와 `@click="fn"` 사용을 구분하고 emit 이름을 확인합니다.
- 저장이 안 되면: `watch`의 `deep: true`, localStorage 키, JSON 파싱 에러를 확인합니다.
- 라우터가 안 되면: `main.js`의 `app.use(router)`와 `App.vue`의 `<RouterView />`를 확인합니다.

**흔한 실수와 해결법**
- 실수: Vue와 DOM 조작을 섞어 상태와 화면이 불일치합니다. → 해결: 화면은 상태의 함수가 되도록 유지합니다(`UI = f(state)`).
- 실수: 컴포넌트가 커질수록 어디서 상태가 바뀌는지 모릅니다. → 해결: computed/watch/액션의 책임을 분리하고 Pinia로 공유 상태를 중앙화합니다.

---## 4. 실습 가이드 (단계별 따라하기)

### 실습 1: localStorage + JSON으로 Todo 저장/복원 (90분)

**목표:** Todo 배열을 localStorage에 저장하고 새로고침 후 복원합니다.

**준비물:** 1주차 Todo 앱 코드 또는 새 폴더, VS Code, 브라우저

#### 단계
1. **프로젝트 구조 준비**
   ```text
   todo-advanced/
     index.html
     app.js
     storage.js
   ```
2. **storage 모듈 작성 (`storage.js`)**
   ```javascript
   const STORAGE_KEY = "skala.todos.v2";
   export function loadTodos() {
     try {
       const raw = localStorage.getItem(STORAGE_KEY);
       return raw ? JSON.parse(raw) : [];
     } catch (e) {
       console.error("loadTodos error", e);
       return [];
     }
   }
   export function saveTodos(todos) {
     localStorage.setItem(STORAGE_KEY, JSON.stringify(todos));
   }
   ```
3. **모듈 연결 (`index.html`)**
   ```html
   <script type="module" src="./app.js"></script>
   ```
4. **앱 시작 시 로드 (`app.js`)**
   ```javascript
   import { loadTodos, saveTodos } from "./storage.js";
   let todos = loadTodos();
   ```
5. **상태 변경 시 저장**
   - 추가/삭제/토글 함수 끝에 `saveTodos(todos); render();`를 호출합니다.
6. **개발자 도구 확인**
   - Application 탭 > Local Storage에서 키와 JSON 값을 확인합니다.
7. **손상 데이터 방어 실습**
   - 일부러 잘못된 문자열을 넣어보고 앱이 크래시 없이 빈 배열로 복구되는지 확인합니다.

**검증 방법(기대 출력)**
- 새로고침 후에도 Todo 목록이 유지됩니다.
- Local Storage에 `skala.todos.v2` 키가 JSON 배열로 저장됩니다.

**막힐 때 체크리스트**
- `type="module"` 누락 여부를 확인합니다.
- 파일 경로/확장자(`./storage.js`)가 정확한지 확인합니다.
- Live Server로 실행했는지 확인합니다(`file://` 금지).

### 실습 2: ES Module 분리 + fetch로 초기 데이터 로드 (120분)

**목표:** 코드를 모듈로 분리하고 `fetch`/`async await`로 샘플 데이터를 불러옵니다.

**준비물:** 실습 1 코드

#### 단계
1. **모듈 파일 분리**
   - `todoService.js`: Todo 생성/필터링
   - `api.js`: 원격 데이터 호출
   - `ui.js`: 렌더링
2. **API 모듈 작성 (`api.js`)**
   ```javascript
   export async function fetchSampleTodos(limit = 5) {
     const res = await fetch(`https://jsonplaceholder.typicode.com/todos?_limit=${limit}`);
     if (!res.ok) throw new Error(`HTTP ${res.status}`);
     const data = await res.json();
     return data.map((item) => ({ id: item.id, text: item.title, done: item.completed }));
   }
   ```
3. **초기 로드 로직 (`app.js`)**
   ```javascript
   import { fetchSampleTodos } from "./api.js";
   import { loadTodos, saveTodos } from "./storage.js";

   let todos = loadTodos();

   async function init() {
     if (todos.length === 0) {
       try {
         todos = await fetchSampleTodos(5);
         saveTodos(todos);
       } catch (error) {
         console.error("초기 데이터 로드 실패:", error);
       }
     }
     render();
   }
   init();
   ```
4. **로딩/에러 UI 추가**
   - `#status` 영역에 "불러오는 중..." / "불러오기 실패" 메시지를 표시합니다.
5. **필터 기능 추가**
   - 전체/진행중/완료 버튼을 만들고 `currentFilter` 상태로 렌더링을 제어합니다.
6. **중복 렌더 방지**
   - 상태 변경 함수는 상태만 바꾸고, 렌더는 `render()` 한 곳에서 처리합니다.

**검증 방법(기대 출력)**
- 최초 실행 시 샘플 Todo 5개가 표시됩니다(로컬 저장소가 비어 있을 때).
- 네트워크 실패 시 앱이 죽지 않고 에러 메시지가 표시됩니다.

**막힐 때 체크리스트**
- `await`는 `async` 함수 안에서만 사용했는지 확인합니다.
- `response.ok`를 검사했는지 확인합니다.
- CORS가 아니라 단순 파일 실행 문제인지 확인합니다(Live Server 사용).

### 실습 3: Vite + Vue 3로 Todo 마이그레이션 (120분)

**목표:** 1주차 DOM 기반 Todo를 Vue SFC(`script setup`) 방식으로 재구성합니다.

**준비물:** Node.js LTS, npm

#### 단계
1. **프로젝트 생성**
   ```bash
   npm create vite@latest vue-todo -- --template vue
   cd vue-todo
   npm install
   npm run dev
   ```
2. **기본 구조 확인**: `src/main.js`, `src/App.vue`
3. **`App.vue`를 Todo 화면으로 교체**
   ```vue
   <script setup>
   import { ref } from 'vue'
   const newTodo = ref('')
   const todos = ref([])
   function addTodo() {
     const text = newTodo.value.trim()
     if (!text) return
     todos.value.push({ id: Date.now(), text, done: false })
     newTodo.value = ''
   }
   function toggleTodo(id) {
     const t = todos.value.find(v => v.id === id)
     if (t) t.done = !t.done
   }
   function removeTodo(id) {
     todos.value = todos.value.filter(v => v.id !== id)
   }
   </script>
   ```
4. **템플릿 작성**: `v-model`, `@submit.prevent`, `v-for`, `:key`, `@click`
5. **빈 목록 메시지 처리**: `v-if="todos.length === 0"`
6. **스타일 추가**: 완료 항목 취소선 `.done`
7. **동작 확인**: 추가/토글/삭제가 즉시 반영되는지 확인합니다.

**검증 방법(기대 출력)**
- 입력 후 추가하면 목록이 즉시 갱신됩니다.
- 체크 토글 시 취소선이 적용됩니다.
- 삭제 버튼 클릭 시 항목이 제거됩니다.

**막힐 때 체크리스트**
- script에서 `ref` 값은 `.value`로 접근했는지 확인합니다.
- `v-for`에 고유 `:key`를 지정했는지 확인합니다.
- `npm run dev` 실행 폴더가 프로젝트 루트인지 확인합니다.

### 실습 4: computed/watch + 컴포넌트 분리 + Pinia/Router 대시보드 (150분)

**목표:** 검색/필터/통계와 컴포넌트 분리, Pinia/Router를 적용한 미니 대시보드를 완성합니다.

**준비물:** 실습 3 프로젝트

#### 단계
1. **패키지 설치**
   ```bash
   npm install pinia vue-router
   ```
2. **컴포넌트 분리**
   - `TodoHeader.vue`, `TodoForm.vue`, `TodoFilter.vue`, `TodoList.vue`, `TodoItem.vue`
3. **props/emits 연결**
   - 부모(`TodoPage.vue`)가 상태를 소유하고, 자식은 이벤트만 emit 합니다.
4. **computed로 파생 상태 계산**
   - `filteredTodos`, `totalCount`, `doneCount`, `activeCount`, `completionRate`
5. **watch로 저장**
   ```javascript
   watch(todos, (v) => localStorage.setItem('vue.todos', JSON.stringify(v)), { deep: true })
   ```
6. **Pinia 스토어 생성 (`stores/todoStore.js`)**
   - state/getters/actions로 add/toggle/remove/setFilter 구현
7. **Router 구성 (`router/index.js`)**
   - `/todos`, `/bookmarks` 경로 생성, `App.vue`에 `RouterLink`, `RouterView` 배치
8. **Bookmark 페이지 추가**
   - 간단한 북마크 추가/삭제(배열 + localStorage 또는 Pinia) 구현

**검증 방법(기대 출력)**
- `/todos`에서 검색/필터/통계가 즉시 반영됩니다.
- `/bookmarks`로 이동해도 앱이 새로고침 없이 동작합니다(SPA).
- 새로고침 후에도 Pinia 또는 localStorage 연동 데이터가 유지됩니다.

**막힐 때 체크리스트**
- `main.js`에 `app.use(createPinia()).use(router)`가 있는지 확인합니다.
- `RouterView`가 `App.vue`에 있어야 페이지가 렌더링됩니다.
- 자식 컴포넌트에서 props를 직접 수정하지 않았는지 확인합니다.

## 5. 미니 프로젝트 / 종합 과제

### 과제명
**Vue 기반 개인 생산성 대시보드 (Todo + Bookmark)**

### 목표
2주차 학습 내용을 통합하여 Vue 3 Composition API 기반의 작은 SPA를 구현합니다. 상태 관리, 컴포넌트 분리, 라우팅, 로컬 저장을 실제 화면에서 연결하는 것이 핵심입니다.

### 필수 요구사항 (5개)
1. **Vue 3 + `<script setup>` 사용:** Vite 프로젝트로 구성하고 Composition API를 사용합니다.
2. **Todo 기능 완성:** 추가/삭제/완료 토글/검색/필터(전체·진행중·완료)/통계(computed) 기능이 동작해야 합니다.
3. **컴포넌트 분리:** 최소 4개 이상 컴포넌트로 분리합니다(예: Header/Form/List/Item).
4. **상태 유지:** localStorage 또는 Pinia + localStorage 연동으로 새로고침 후 데이터가 유지되어야 합니다.
5. **라우팅:** Vue Router로 `/todos`, `/bookmarks` 두 화면 이상을 구성합니다.

### 도전 요구사항 (2개)
1. **composable 분리:** `useLocalStorage` 또는 `useTodos` composable을 만들어 로직을 분리합니다.
2. **배포:** GitHub Pages에 배포하고 `base` 설정을 올바르게 적용합니다.

### 제출물
- GitHub 저장소 주소
- 실행 가능한 소스 코드(Vite 프로젝트)
- `README.md` (실행 방법, 라우트 목록, 주요 기능, 스크린샷, 배포 URL)
- 제출 기한: **2주차 금요일 18:00**

### 평가표 (총 100점)

| 항목 | 배점 | 기준 |
|---|---:|---|
| Vue 기본 문법 활용 | 20 | ref/reactive, v-model, v-for/v-if, 이벤트 바인딩 적절 |
| 컴포넌트 구조/통신 | 20 | props/emits 역할 분리, 컴포넌트 책임 명확 |
| 상태/파생 로직 | 20 | computed/watch/Pinia 또는 composable 활용 적절 |
| 기능 완성도 | 20 | Todo/Bookmark/필터/검색/저장 기능 정상 동작 |
| 라우팅/UX/문서화 | 10 | Router 구성, 화면 사용성, README 명확 |
| 코드 품질/정리 | 10 | 네이밍, 폴더 구조, 불필요 코드 정리 |
| **합계** | **100** |  |

### 참고용 핵심 뼈대 코드

```vue
<!-- src/pages/TodoPage.vue -->
<script setup>
import { computed, ref, watch } from 'vue'
import TodoForm from '../components/TodoForm.vue'
import TodoFilter from '../components/TodoFilter.vue'
import TodoList from '../components/TodoList.vue'

const STORAGE_KEY = 'skala.vue.todos'
const todos = ref(JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]'))
const filter = ref('all')
const keyword = ref('')

watch(todos, (v) => localStorage.setItem(STORAGE_KEY, JSON.stringify(v)), { deep: true })

const filteredTodos = computed(() => {
  const k = keyword.value.trim().toLowerCase()
  return todos.value
    .filter(t => t.text.toLowerCase().includes(k))
    .filter(t => filter.value === 'all' ? true : filter.value === 'done' ? t.done : !t.done)
})

const stats = computed(() => {
  const total = todos.value.length
  const done = todos.value.filter(t => t.done).length
  return { total, done, active: total - done }
})

function addTodo(text) {
  todos.value.push({ id: Date.now(), text, done: false })
}
function toggleTodo(id) {
  const t = todos.value.find(v => v.id === id)
  if (t) t.done = !t.done
}
function removeTodo(id) {
  todos.value = todos.value.filter(v => v.id !== id)
}
</script>

<template>
  <section>
    <h2>Todo Dashboard</h2>
    <input v-model="keyword" placeholder="검색어를 입력하세요" />
    <p>총 {{ stats.total }} / 완료 {{ stats.done }} / 진행 {{ stats.active }}</p>
    <TodoForm @add="addTodo" />
    <TodoFilter :model-value="filter" @update:modelValue="filter = $event" />
    <TodoList :todos="filteredTodos" @toggle="toggleTodo" @remove="removeTodo" />
  </section>
</template>
```

```javascript
// src/stores/bookmarkStore.js (Pinia 예시 뼈대)
import { defineStore } from 'pinia'

export const useBookmarkStore = defineStore('bookmark', {
  state: () => ({ bookmarks: [] }),
  actions: {
    addBookmark(title, url) {
      if (!title || !url) return
      this.bookmarks.push({ id: Date.now(), title, url })
    },
    removeBookmark(id) {
      this.bookmarks = this.bookmarks.filter(b => b.id !== id)
    }
  }
})
```

## 6. 복습 퀴즈 (10문항)

### Q1. (객관식) `localStorage`에 객체 배열을 저장하는 올바른 방법은?
1. `localStorage.setItem('todos', todos)`
2. `localStorage.setItem('todos', JSON.stringify(todos))`
3. `localStorage.save('todos', todos)`
4. `localStorage.setItem('todos', todos.join(','))`

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** localStorage는 문자열만 저장합니다. 객체/배열은 `JSON.stringify`로 직렬화해야 하며, 읽을 때는 `JSON.parse`를 사용합니다.

</details>

### Q2. (단답형) `fetch`가 404 응답을 받았을 때 `catch`로 바로 가지 않는 이유를 설명하세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** `fetch`는 네트워크 자체 실패에서만 reject되고, 404/500 같은 HTTP 오류 응답은 성공적으로 응답을 받은 것으로 처리하기 때문입니다.
- **해설:** 따라서 `if (!response.ok) throw new Error(...)`처럼 상태 코드를 직접 확인해야 합니다.

</details>

### Q3. (객관식) Vue 3 `<script setup>`에서 `ref` 값 변경으로 올바른 것은?
1. `count++` (count는 ref)
2. `count.value++`
3. `setCount(count + 1)`만 가능
4. `this.count++`

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** `ref`는 값을 `.value` 속성에 담습니다. 템플릿에서는 자동 언랩되지만 script 내부에서는 `.value`를 사용해야 합니다.

</details>

### Q4. (코드 빈칸) 배열을 렌더링할 때 필요한 디렉티브를 채우세요.
```vue
<li ____="todo in todos" :____="todo.id">{{ todo.text }}</li>
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `v-for`, `key`
- **해설:** `v-for`로 목록을 반복하고, 각 항목은 고유한 `:key`를 가져야 Vue가 변경을 효율적으로 추적할 수 있습니다.

</details>

### Q5. (객관식) `computed`와 `watch`의 사용 기준으로 가장 적절한 것은?
1. 둘 다 저장/호출 같은 부수 효과에만 사용한다.
2. `computed`는 파생 값 계산, `watch`는 부수 효과 처리에 적합하다.
3. `watch`는 템플릿에서만 사용한다.
4. `computed`는 비동기 API 호출 전용이다.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** `computed`는 의존 상태로부터 값을 계산하는 용도이고 캐싱됩니다. `watch`는 값 변경을 감지해 저장, 로깅, API 호출 같은 부수 효과를 수행할 때 적합합니다.

</details>

### Q6. (단답형) 자식 컴포넌트가 부모의 상태를 직접 바꾸지 않고 `emit`을 사용하는 이유는?

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** 단방향 데이터 흐름을 유지해 상태 변경 지점을 부모로 모으고, 디버깅과 재사용성을 높이기 위해서입니다.
- **해설:** 부모가 상태를 소유하면 데이터 흐름이 명확해지고, 자식은 표시/이벤트 발생 역할에 집중할 수 있습니다.

</details>

### Q7. (코드 출력/동작 예측) 아래 computed의 결과는? `todos`에 done이 2개, 전체가 5개일 때 `stats.rate`는?
```javascript
const stats = computed(() => {
  const total = todos.value.length
  const done = todos.value.filter(t => t.done).length
  return { total, done, rate: total === 0 ? 0 : Math.round((done / total) * 100) }
})
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `40`
- **해설:** 완료율은 `(2 / 5) * 100 = 40`입니다. `Math.round`를 사용했으므로 정수 40이 됩니다.

</details>

### Q8. (객관식) Pinia에 두기 가장 적절한 상태는?
1. 특정 input의 포커스 여부
2. 여러 페이지에서 공유하는 Todo 목록과 필터
3. 버튼 hover 여부
4. 단일 컴포넌트 내부의 임시 모달 열림 상태(공유 필요 없음)

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** Pinia는 여러 컴포넌트/페이지가 공유하는 전역 상태에 적합합니다. 로컬 UI 상태는 해당 컴포넌트에 두는 것이 단순합니다.

</details>

### Q9. (단답형) Vue Router 사용 시 `App.vue`에 반드시 배치해야 하는 컴포넌트 1개를 쓰세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `<RouterView />` (또는 `<RouterView>`)
- **해설:** `RouterView`는 현재 경로에 매칭되는 페이지 컴포넌트를 렌더링하는 자리입니다. `RouterLink`는 이동 링크로 함께 자주 사용됩니다.

</details>

### Q10. (코드 빈칸) GitHub Pages 배포 시 Vite 저장소 이름이 `vue-todo`일 때 설정을 채우세요.
```javascript
export default defineConfig({
  plugins: [vue()],
  base: '____'
})
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `'/vue-todo/'`
- **해설:** GitHub Pages는 보통 `https://<id>.github.io/<repo>/` 경로에 배포되므로 Vite의 `base`를 저장소 이름과 맞춰야 JS/CSS 경로가 깨지지 않습니다.

</details>

## 7. 다음 주 예고 및 추천 자료

### 7.1 다음 주 예고 (3주차: Java 객체지향 프로그래밍)

다음 주에는 프론트엔드에서 백엔드 언어인 Java로 넘어갑니다. JDK/JVM 구조와 Java 기본 문법을 익힌 뒤, 클래스/객체/캡슐화/상속/인터페이스 같은 객체지향 핵심 개념을 실습합니다. 또한 예외, 컬렉션, Lambda/Stream, 파일 입출력을 통해 콘솔 기반 주문·재고 관리 시스템을 완성합니다. 2주차에 경험한 "상태와 로직 분리" 감각은 Java의 클래스 설계로 자연스럽게 이어집니다.

### 7.2 추천 자료 (공식 문서 위주)

| 자료 | 링크 | 포인트 |
|---|---|---|
| Vue.js 공식 문서 | https://vuejs.org/guide/introduction.html | Composition API, SFC 기본 |
| Vue Router 공식 문서 | https://router.vuejs.org/ | SPA 라우팅 기본 개념 |
| Pinia 공식 문서 | https://pinia.vuejs.org/ | state/getters/actions 패턴 |
| Vite 공식 문서 | https://vite.dev/guide/ | 프로젝트 생성/빌드/base 설정 |
| MDN Fetch API | https://developer.mozilla.org/ko/docs/Web/API/Fetch_API | fetch/Response/에러 처리 |
| MDN Web Storage API | https://developer.mozilla.org/ko/docs/Web/API/Web_Storage_API | localStorage 사용법 |

### 7.3 주차 이동

- 이전 주차: [01주차 Git과 웹 프론트엔드 기초](./01주차_Git과_웹프론트엔드_기초.md)
- 다음 주차: [03주차 Java 객체지향 프로그래밍](./03주차_Java_객체지향_프로그래밍.md)

---
