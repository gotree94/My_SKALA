# 1주차: Git과 웹 프론트엔드 기초

> **소속 영역:** 웹 프론트엔드 기초 / 협업 도구 | **주차 시간:** 40h | **과목별 배분:** Git 8h + HTML/CSS/JS 32h (합 40h)  
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)  
> **주차 이동:** 이전 주차 없음 | [02주차로 이동](./02주차_JavaScript_심화와_Vue.md)

---

## 1. 학습 개요

### 1.1 학습 목표

1. Git의 버전 관리 개념을 이해하고 `init`, `add`, `commit`, `push`, `pull` 등 기본 명령을 능숙하게 사용할 수 있습니다.
2. `.gitignore`의 역할을 설명하고 프로젝트 성격에 맞게 작성할 수 있습니다.
3. 브랜치 전략의 기본을 이해하고 `branch`, `merge`, 충돌 해결, Pull Request(PR) 기반 코드 리뷰 흐름을 실습할 수 있습니다.
4. HTTP/URL 기반 웹 동작 원리를 설명하고, HTML5 시맨틱 태그를 활용해 의미 있는 문서 구조를 작성할 수 있습니다.
5. CSS 선택자, 박스 모델, Flexbox, Grid, 미디어쿼리를 사용해 반응형 레이아웃을 구현할 수 있습니다.
6. JavaScript 기초 문법과 DOM/이벤트를 활용해 인터랙티브한 Todo 앱 1차 버전을 완성할 수 있습니다.

### 1.2 선수 지식

- 컴퓨터 기본 조작(파일/폴더 생성, 탐색기 사용, 압축 해제)
- 웹 브라우저(Chrome/Edge) 사용 경험
- 텍스트 에디터(VS Code) 설치 및 기본 사용법
- 프로그래밍 경험은 필수가 아니지만, 변수/조건문 개념을 들어본 적이 있으면 학습에 도움이 됩니다.

### 1.3 핵심 키워드

`Git`, `GitHub`, `commit`, `branch`, `merge conflict`, `Pull Request`, `HTTP`, `URL`, `HTML5 semantic`, `form`, `accessibility`, `CSS selector`, `box model`, `Flexbox`, `Grid`, `media query`, `JavaScript`, `DOM`, `event delegation`, `Todo App`

### 1.4 이번 주 최종 산출물

- GitHub 원격 저장소에 커밋 이력이 관리되는 개인 실습 저장소
- 시맨틱 태그 기반 **개인 소개 페이지**(반응형)
- 반응형 **카드 그리드 + 내비게이션** 페이지
- DOM 조작 기반 **Todo 앱 1차 버전**(추가/삭제/완료 토글, 폼 검증 포함)

---

## 2. 주차 시간표 (40시간)

| 일차 | 과목(시간) | 오전 (3h) | 오후 (5h) | 일일 산출물 |
|---|---:|---|---|---|
| D01 | Git (8h) | 퀴즈/오리엔테이션 0.5h + 버전관리 개념, `init/add/commit`, `.gitignore`, GitHub `push/pull` 2.5h | 브랜치 전략, `merge` 충돌 해결, Pull Request 실습·코드리뷰 4h + 리뷰/회고 1h | GitHub 저장소, 커밋 로그, PR 1건 |
| D02 | HTML/CSS/JS (8h) | 퀴즈 0.5h + HTTP/URL 웹 동작원리, HTML5 시맨틱 태그, `form`/`table`, 접근성 2.5h | 개인 소개 페이지 마크업 실습 4h + 리뷰/회고 1h | `index.html` 개인 소개 페이지 |
| D03 | HTML/CSS/JS (8h) | 퀴즈 0.5h + CSS 선택자·박스모델·position·Flexbox·Grid·미디어쿼리 2.5h | 반응형 카드 그리드·내비게이션 제작 4h + 리뷰/회고 1h | 반응형 레이아웃 페이지 |
| D04 | HTML/CSS/JS (8h) | 퀴즈 0.5h + JS 기초(let/const, 타입, 조건·반복, 함수, 배열·객체, 구조분해, 스프레드, map/filter/reduce) 2.5h | 계산기·장바구니 계산 로직 실습 4h + 리뷰/회고 1h | JS 로직 스크립트 2종 |
| D05 | HTML/CSS/JS (8h) | 퀴즈 0.5h + DOM 조작, 이벤트·위임, 폼 검증 2.5h | Todo 앱 1차(추가·삭제·완료 토글) 4h + 리뷰/회고 1h | Todo 앱 1차 완성본 |

> **운영 원칙:** 하루 8시간은 `오전 3h(퀴즈 0.5h + 이론 2.5h) + 오후 5h(실습 4h + 리뷰/회고 1h)`로 운영합니다. 실습 중 막히는 부분은 즉시 질문하되, 먼저 에러 메시지와 시도한 내용을 정리하는 습관을 들입니다.

---

## 3. 이론 정리 (강의 노트)

### 3.1 Git 버전 관리 개념과 기본 명령

버전 관리는 파일의 변경 이력을 시간 순서대로 기록하고, 필요할 때 특정 시점으로 되돌리거나 변경 이유를 추적할 수 있게 해주는 체계입니다. Git은 분산 버전 관리 시스템(DVCS)으로, 각 개발자의 로컬 저장소에 전체 이력이 복제됩니다. 따라서 네트워크가 없어도 커밋, 브랜치 생성, 로그 확인 같은 핵심 작업을 수행할 수 있습니다.

Git을 처음 배울 때 가장 중요한 개념은 **작업 디렉터리(Working Directory)**, **스테이징 영역(Staging Area/Index)**, **로컬 저장소(Local Repository)**의 3단계입니다. 파일을 수정하면 작업 디렉터리에 변경이 생기고, `git add`로 커밋 후보를 스테이징 영역에 올린 뒤, `git commit`으로 의미 있는 스냅샷을 저장소에 기록합니다.

- **Working Directory:** 현재 편집 중인 실제 파일
- **Staging Area:** 다음 커밋에 포함할 변경을 모아두는 영역
- **Repository:** 커밋 이력이 저장되는 Git 데이터베이스(`.git` 디렉터리)
- **Remote:** GitHub 같은 원격 서버에 있는 저장소

```bash
# 1) 새 프로젝트를 Git 저장소로 초기화
mkdir skala-week1
cd skala-week1
git init

# 2) 사용자 정보 설정 (최초 1회, 전역)
git config --global user.name "Hong Gil-dong"
git config --global user.email "hong@example.com"

# 3) 파일 생성 후 상태 확인
echo "# SKALA Week 1" > README.md
git status

# 4) 스테이징 -> 커밋
git add README.md
git commit -m "docs: add initial README"

# 5) 커밋 이력 확인
git log --oneline --graph
```

**명령어 요약**

| 명령 | 역할 | 자주 쓰는 옵션/예시 |
|---|---|---|
| `git init` | 현재 폴더를 Git 저장소로 초기화 | 프로젝트 루트에서 1회 실행 |
| `git status` | 변경/스테이징 상태 확인 | 작업 전후 습관적으로 확인 |
| `git add` | 변경 파일을 스테이징 | `git add .`, `git add index.html` |
| `git commit` | 스냅샷 저장 | `git commit -m "feat: add nav"` |
| `git log` | 커밋 이력 조회 | `--oneline --graph --all` |

**흔한 실수와 해결법**
- 실수: `git add .`만 반복하고 커밋 메시지를 대충 작성합니다. → 해결: 커밋은 "하나의 논리적 변경" 단위로 나누고, `feat/fix/docs/style/refactor` 같은 접두어로 의도를 명확히 적습니다.
- 실수: 저장소가 아닌 하위 폴더에서 `git init`을 실행합니다. → 해결: 프로젝트 루트에서 `git status`로 현재 위치를 확인하고, 불필요한 `.git` 폴더는 삭제 후 루트에서 다시 초기화합니다.
- 실수: 사용자 이름/이메일 미설정으로 커밋 작성자가 이상하게 기록됩니다. → 해결: `git config --global --list`로 확인하고 사전에 설정합니다.

### 3.2 .gitignore와 GitHub push/pull

`.gitignore`는 Git이 추적하지 않을 파일/폴더 패턴을 정의하는 파일입니다. 운영체제 자동 생성 파일, 에디터 설정, 빌드 산출물, 의존성 폴더, 비밀키(`.env`) 등은 저장소에 올리면 안 되거나 올릴 필요가 없습니다. 특히 비밀키가 GitHub에 올라가면 즉시 노출 사고로 이어질 수 있으므로 프로젝트 시작 시 가장 먼저 `.gitignore`를 설정해야 합니다.

```gitignore
# OS
.DS_Store
Thumbs.db

# Editor
.vscode/
.idea/

# Dependencies / build
node_modules/
dist/
build/

# Env / secrets
.env
.env.local
*.pem

# Logs
npm-debug.log*
*.log
```

원격 저장소 연동은 로컬 저장소를 GitHub와 연결하는 과정입니다. `origin`은 관례적으로 사용하는 원격 이름입니다.

```bash
# GitHub에서 빈 저장소를 만든 뒤 로컬과 연결
git remote add origin https://github.com/<your-id>/skala-week1.git

# 현재 브랜치 이름 확인/변경(main 권장)
git branch -M main

# 원격으로 첫 푸시 (upstream 설정)
git push -u origin main

# 원격 변경 가져와 병합
git pull origin main

# 원격 상태만 최신화(병합은 하지 않음)
git fetch origin
```

**흔한 실수와 해결법**
- 실수: `node_modules`나 `.env`를 이미 커밋한 뒤 `.gitignore`를 추가합니다. → 해결: `git rm -r --cached node_modules` 후 다시 커밋합니다. `.env`가 노출되었다면 키를 즉시 폐기/재발급합니다.
- 실수: `push`가 거절됩니다(`rejected`, non-fast-forward). → 해결: 원격에 새 커밋이 있으므로 `git pull --rebase origin main` 또는 `git pull`로 먼저 동기화한 뒤 충돌을 해결하고 다시 push합니다.

### 3.3 브랜치, 병합 충돌 해결, Pull Request

브랜치는 독립적인 작업 흐름을 만드는 포인터입니다. `main` 브랜치를 안정 상태로 유지하고, 기능 단위로 `feature/*` 브랜치를 만들어 작업한 뒤 PR로 병합하는 방식이 실무 기본입니다. 이렇게 하면 작업 충돌을 줄이고 코드 리뷰를 통해 품질을 높일 수 있습니다.

```text
main      o---o---o-----------o  (merge)
               \             /
feature/login   o---o---o---o    (PR -> review -> merge)
```

```bash
# 브랜치 생성 및 이동
git switch -c feature/profile-page

# 작업 후 커밋
git add index.html style.css
git commit -m "feat: add profile page layout"

# 원격에 브랜치 푸시
git push -u origin feature/profile-page

# main 최신화 후 병합(로컬 예시)
git switch main
git pull origin main
git merge feature/profile-page
```

충돌(conflict)은 같은 파일의 같은 위치를 서로 다르게 수정했을 때 발생합니다. Git은 자동 병합을 멈추고 충돌 지점을 표시합니다.

```text
<<<<<<< HEAD
<h1>내 소개 페이지</h1>
=======
<h1>홍길동의 포트폴리오</h1>
>>>>>>> feature/profile-page
```

충돌 해결 절차는 다음과 같습니다.

1. `git status`로 충돌 파일을 확인합니다.
2. 파일을 열어 `<<<<<<<`, `=======`, `>>>>>>>` 표시를 기준으로 최종 내용을 선택/수정합니다.
3. 표시 기호를 모두 제거하고 파일을 저장합니다.
4. `git add <file>`로 해결 완료를 표시합니다.
5. `git commit`으로 병합 커밋을 마무리합니다.

**Pull Request 실습 흐름**

| 단계 | 수행자 | 내용 |
|---|---|---|
| 1. 브랜치 작업 | 작성자 | 기능 구현, 커밋, 원격 푸시 |
| 2. PR 생성 | 작성자 | 변경 요약, 스크린샷, 테스트 방법 작성 |
| 3. 코드 리뷰 | 리뷰어 | 질문/제안 코멘트, 승인 또는 수정 요청 |
| 4. 수정 반영 | 작성자 | 리뷰 반영 커밋 추가 |
| 5. 병합 | 팀 | Merge/Squash 후 브랜치 정리 |

**흔한 실수와 해결법**
- 실수: 충돌 표시(`<<<<<<<`)를 남긴 채 커밋합니다. → 해결: 커밋 전 `git diff`와 파일 검색으로 마커가 남아있는지 확인합니다.
- 실수: PR에 여러 무관한 변경을 한 번에 담습니다. → 해결: PR은 기능 하나/버그 하나 단위로 작게 유지합니다. 리뷰가 빨라지고 버그 추적이 쉬워집니다.

### 3.4 웹 동작 원리: HTTP/URL, 브라우저 렌더링

웹은 클라이언트(브라우저)와 서버가 HTTP 프로토콜로 요청/응답을 주고받는 구조입니다. 사용자가 주소창에 URL을 입력하면 브라우저는 DNS로 도메인의 IP를 찾고, 서버에 HTTP 요청을 보냅니다. 서버는 HTML/CSS/JS/이미지 등의 리소스를 응답하고, 브라우저는 이를 해석해 화면을 렌더링합니다.

```text
[Browser] --(1) URL 입력/클릭--> [DNS] --(2) IP 조회-->
[Browser] --(3) HTTP Request--> [Web Server]
[Browser] <--(4) HTTP Response (HTML/CSS/JS)-- [Web Server]
[Browser] --(5) Parse/Render--> [화면 표시]
```

**URL 구조**

```text
https://example.com:443/products/list?category=book&page=2#review
└protocol┘ └  host ┘ └port┘ └  path  ┘ └      query      ┘ └hash┘
```

**HTTP 핵심 요소**

| 항목 | 설명 | 예시 |
|---|---|---|
| Method | 리소스에 수행할 동작 | `GET`, `POST`, `PUT`, `DELETE` |
| Status Code | 처리 결과 상태 | `200 OK`, `404 Not Found`, `500 Server Error` |
| Header | 요청/응답 부가 정보 | `Content-Type: text/html; charset=utf-8` |
| Body | 실제 전송 데이터 | JSON, 폼 데이터, HTML |

```http
GET /index.html HTTP/1.1
Host: example.com
Accept: text/html

HTTP/1.1 200 OK
Content-Type: text/html; charset=UTF-8

<!doctype html>
<html>...</html>
```

**흔한 실수와 해결법**
- 실수: 파일 경로와 URL 경로를 혼동합니다. → 해결: 로컬 파일은 `file://` 또는 Live Server 주소로 열리고, 서버 리소스는 `http(s)://`로 요청됩니다. 상대 경로(`./`, `../`) 기준을 항상 확인합니다.
- 실수: 브라우저 캐시 때문에 수정이 반영되지 않는다고 착각합니다. → 해결: 개발자 도구 Network 탭에서 Disable cache를 켜거나 강력 새로고침(Ctrl+Shift+R)을 사용합니다.

### 3.5 HTML5 시맨틱 태그, form/table, 접근성

HTML은 문서의 구조와 의미를 담당합니다. 시맨틱 태그는 `div`에 이름만 붙인 것이 아니라, 콘텐츠의 역할을 브라우저·검색엔진·스크린리더에 전달합니다. 의미 있는 구조는 접근성, SEO, 유지보수성 모두에 이점이 있습니다.

```html
<!doctype html>
<html lang="ko">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>홍길동 소개</title>
  </head>
  <body>
    <header>
      <h1>홍길동</h1>
      <nav aria-label="주요 메뉴">
        <ul>
          <li><a href="#about">소개</a></li>
          <li><a href="#skills">기술</a></li>
          <li><a href="#contact">연락</a></li>
        </ul>
      </nav>
    </header>

    <main id="about">
      <section aria-labelledby="about-title">
        <h2 id="about-title">소개</h2>
        <p>SKALA AI 서비스 개발자 양성 과정 교육생입니다.</p>
      </section>

      <article aria-labelledby="skills-title">
        <h2 id="skills-title">기술 스택</h2>
        <table>
          <caption>보유 기술 요약</caption>
          <thead>
            <tr><th scope="col">분야</th><th scope="col">기술</th><th scope="col">수준</th></tr>
          </thead>
          <tbody>
            <tr><td>Frontend</td><td>HTML/CSS/JS</td><td>기초</td></tr>
            <tr><td>협업</td><td>Git/GitHub</td><td>기초</td></tr>
          </tbody>
        </table>
      </article>
    </main>

    <footer>
      <small>&copy; 2026 Hong Gil-dong</small>
    </footer>
  </body>
</html>
```

**폼(form)과 접근성 포인트**

```html
<form action="/signup" method="post">
  <fieldset>
    <legend>회원 가입</legend>

    <label for="email">이메일</label>
    <input id="email" name="email" type="email" required aria-describedby="email-help" />
    <p id="email-help">업무용 이메일을 입력하세요.</p>

    <label for="role">관심 직무</label>
    <select id="role" name="role">
      <option value="frontend">프론트엔드</option>
      <option value="backend">백엔드</option>
    </select>

    <button type="submit">가입하기</button>
  </fieldset>
</form>
```

- `label`의 `for`와 `input`의 `id`를 연결합니다.
- 이미지에는 의미 있는 `alt`를 제공합니다(장식 이미지는 `alt=""`).
- 제목 계층(`h1`~`h6`)을 건너뛰지 않습니다.
- 키보드(Tab/Enter/Space)만으로 조작 가능한지 확인합니다.
- 색상 대비와 포커스 표시를 제거하지 않습니다.

**흔한 실수와 해결법**
- 실수: 모든 것을 `div`로만 구성합니다. → 해결: `header`, `nav`, `main`, `section`, `article`, `aside`, `footer`를 역할에 맞게 사용합니다.
- 실수: `placeholder`를 라벨 대신 사용합니다. → 해결: placeholder는 힌트일 뿐입니다. 반드시 `label`을 제공합니다.

### 3.6 CSS 선택자, 박스모델, position

CSS는 HTML 문서의 표현(색상, 크기, 배치)을 담당합니다. 스타일이 적용되는 원리는 "선택자(selector)로 대상을 고르고, 속성(property)에 값(value)을 지정"하는 것입니다. 여러 규칙이 충돌할 때는 명시도(specificity), 선언 순서, 상속이 함께 작동합니다.

```css
/* 선택자 예시 */
* { box-sizing: border-box; }            /* 전체 */
p { line-height: 1.6; }                   /* 태그 */
.card { border-radius: 12px; }            /* 클래스 */
#main-title { color: #1a3a5c; }           /* 아이디 */
nav a:hover { text-decoration: underline; } /* 상태 */
.card > h3 { margin-bottom: 8px; }        /* 자식 */
input[type="email"] { border-color: #888; } /* 속성 */
```

**박스 모델**

모든 요소는 content, padding, border, margin으로 구성된 박스입니다. 기본 `content-box`는 width에 padding/border가 더해져 계산이 불편하므로, 실무에서는 `border-box`를 전역 설정합니다.

```text
+------------------------------- margin -------------------------------+
|  +--------------------------- border ----------------------------+  |
|  |  +------------------------ padding ------------------------+  |  |
|  |  |                                                        |  |  |
|  |  |                     content (width)                    |  |  |
|  |  |                                                        |  |  |
|  |  +--------------------------------------------------------+  |  |
|  +--------------------------------------------------------------+  |
+---------------------------------------------------------------------+
```

```css
.card {
  width: 320px;            /* border-box 기준 전체 너비 */
  padding: 20px;
  border: 1px solid #d9e2ec;
  margin: 16px;
  box-sizing: border-box;
}
```

**position 정리**

| 값 | 기준 | 특징 |
|---|---|---|
| `static` | 기본 흐름 | 기본값, top/left 미적용 |
| `relative` | 원래 자기 위치 | 원래 공간은 유지 |
| `absolute` | 가장 가까운 positioned 조상 | 흐름에서 분리, 기준 컨테이너 필요 |
| `fixed` | 뷰포트 | 스크롤해도 고정 |
| `sticky` | 스크롤 컨테이너 | 임계점까지 relative처럼, 이후 고정 |

```css
.header {
  position: sticky;
  top: 0;
  background: white;
}
.badge {
  position: absolute;
  top: 8px;
  right: 8px;
}
```

**흔한 실수와 해결법**
- 실수: width 계산이 꼬여 레이아웃이 깨집니다. → 해결: `* { box-sizing: border-box; }`를 전역에 설정합니다.
- 실수: `absolute` 요소가 예상과 다른 곳에 붙습니다. → 해결: 기준이 될 부모에 `position: relative;`를 지정합니다.

### 3.7 Flexbox, Grid, 미디어쿼리(반응형)

Flexbox는 1차원(가로 또는 세로) 정렬에 강하고, Grid는 2차원(행과 열) 레이아웃에 강합니다. 두 도구는 경쟁 관계가 아니라 함께 사용합니다. 예를 들어 페이지 전체 골격은 Grid로 잡고, 카드 내부 버튼 정렬은 Flexbox로 처리합니다.

```css
/* Flexbox: 내비게이션 */
.nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}
.nav-links {
  display: flex;
  list-style: none;
  gap: 12px;
  margin: 0;
  padding: 0;
}
```

```css
/* Grid: 카드 목록 */
.card-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 24px;
}
```

**반응형 미디어쿼리**

모바일 우선(Mobile First)으로 기본 스타일을 작성하고, 화면이 넓어질 때 레이아웃을 확장하는 방식이 관리하기 쉽습니다.

```css
/* Mobile first */
.card-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}

@media (min-width: 768px) {
  .card-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (min-width: 1024px) {
  .card-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
```

**Flexbox vs Grid 선택 기준**

| 상황 | 추천 |
|---|---|
| 한 줄/한 열 정렬, 버튼 그룹, 네비게이션 | Flexbox |
| 카드 목록, 대시보드, 페이지 골격 | Grid |
| 콘텐츠 크기에 따라 유동 배치 | Flexbox |
| 행/열을 명시적으로 제어 | Grid |

**흔한 실수와 해결법**
- 실수: Grid 아이템이 넘쳐서 가로 스크롤이 생깁니다. → 해결: `minmax(0, 1fr)`를 사용하고 이미지에는 `max-width: 100%`를 줍니다.
- 실수: 미디어쿼리 단위가 뒤섞여 유지보수가 어렵습니다. → 해결: 브레이크포인트를 `768px`, `1024px`처럼 팀 기준으로 통일하고 모바일 우선으로 작성합니다.

### 3.8 JavaScript 기초 문법

JavaScript는 웹 페이지에 동작을 부여하는 언어입니다. 1주차에는 문법의 핵심 뼈대를 정확히 익히는 것이 목표입니다. 특히 `let/const`, 배열 메서드, 객체/구조분해, 함수는 이후 Vue/React/Node 학습의 기반이 됩니다.

```javascript
// 변수 선언: 재할당이 필요 없으면 const를 기본으로 사용합니다.
const courseName = "SKALA AI 서비스 개발자 양성 과정";
let currentWeek = 1;
currentWeek = 2; // let은 재할당 가능

// 기본 타입: string, number, boolean, null, undefined, object, symbol, bigint
const learner = {
  name: "홍길동",
  age: 25,
  skills: ["HTML", "CSS", "JavaScript"],
  active: true,
};

// 조건문
function getLevel(score) {
  if (score >= 90) return "A";
  if (score >= 80) return "B";
  if (score >= 70) return "C";
  return "D";
}

// 반복문
const numbers = [1, 2, 3, 4, 5];
let sum = 0;
for (const n of numbers) {
  sum += n;
}
console.log("sum:", sum); // 15

// 함수 선언식 / 화살표 함수
function add(a, b) {
  return a + b;
}
const multiply = (a, b) => a * b;

// 구조분해 할당 / 스프레드
const { name, skills } = learner;
const newSkills = [...skills, "Git"];
const updatedLearner = { ...learner, week: 1, skills: newSkills };

console.log(name);            // 홍길동
console.log(newSkills);       // ["HTML", "CSS", "JavaScript", "Git"]
console.log(updatedLearner);
```

**배열 고차 함수(map/filter/reduce)**

```javascript
const cart = [
  { name: "Keyboard", price: 39000, qty: 1 },
  { name: "Mouse", price: 25000, qty: 2 },
  { name: "Monitor", price: 199000, qty: 1 },
];

// map: 형태 변환
const itemTotals = cart.map((item) => ({
  ...item,
  total: item.price * item.qty,
}));

// filter: 조건에 맞는 요소 선택
const expensive = cart.filter((item) => item.price >= 30000);

// reduce: 하나의 값으로 누적
const grandTotal = cart.reduce((acc, item) => acc + item.price * item.qty, 0);

console.log(itemTotals);
console.log(expensive.map((i) => i.name)); // ["Keyboard", "Monitor"]
console.log(grandTotal); // 288000
```

**흔한 실수와 해결법**
- 실수: `==`를 사용해 의도치 않은 타입 변환이 발생합니다. → 해결: 비교는 기본적으로 `===`, `!==`를 사용합니다.
- 실수: 배열/객체를 복사한다고 생각하고 `=`로 대입합니다. → 해결: 참조 복사이므로 스프레드(`...`)나 구조적 복사를 사용합니다.
- 실수: `map`과 `forEach`를 혼동합니다. → 해결: 새 배열이 필요하면 `map`, 부수 효과(로그/저장)만 필요하면 `forEach`를 사용합니다.

### 3.9 DOM 조작, 이벤트, 이벤트 위임, 폼 검증

DOM(Document Object Model)은 HTML 문서를 JavaScript가 조작할 수 있도록 객체 트리로 표현한 것입니다. JS로 요소를 선택하고, 텍스트/속성/클래스를 바꾸고, 요소를 생성·삭제할 수 있습니다. 이벤트는 사용자의 클릭/입력/제출 같은 상호작용을 감지하는 메커니즘입니다.

```javascript
// 요소 선택
const title = document.querySelector("#title");
const items = document.querySelectorAll(".todo-item");

// 내용/클래스 조작
title.textContent = "오늘의 할 일";
title.classList.add("highlight");

// 요소 생성 및 추가
const li = document.createElement("li");
li.textContent = "JavaScript 공부";
document.querySelector("#todo-list").append(li);
```

**이벤트 위임(Event Delegation)**

목록의 각 항목에 이벤트를 일일이 붙이면 항목이 늘어날 때 번거롭고 성능에도 불리할 수 있습니다. 부모 요소 하나에 리스너를 등록하고 `event.target`으로 실제 대상을 판별하는 방식이 이벤트 위임입니다.

```javascript
const list = document.querySelector("#todo-list");

list.addEventListener("click", (event) => {
  const deleteBtn = event.target.closest("[data-action='delete']");
  const toggleBtn = event.target.closest("[data-action='toggle']");

  if (deleteBtn) {
    const li = deleteBtn.closest("li");
    li?.remove();
    return;
  }

  if (toggleBtn) {
    const li = toggleBtn.closest("li");
    li?.classList.toggle("done");
  }
});
```

**폼 검증 예시**

```javascript
const form = document.querySelector("#todo-form");
const input = document.querySelector("#todo-input");
const error = document.querySelector("#error-message");

form.addEventListener("submit", (event) => {
  event.preventDefault(); // 기본 폼 제출(새로고침) 방지

  const value = input.value.trim();
  if (value.length === 0) {
    error.textContent = "할 일을 입력해 주세요.";
    input.focus();
    return;
  }
  if (value.length < 2) {
    error.textContent = "할 일은 2글자 이상 입력해 주세요.";
    input.focus();
    return;
  }

  error.textContent = "";
  addTodo(value); // 아래 실습에서 구현
  form.reset();
  input.focus();
});
```

**흔한 실수와 해결법**
- 실수: `innerHTML`에 사용자 입력을 그대로 넣어 XSS 위험을 만듭니다. → 해결: 텍스트는 `textContent`를 사용하고, 필요한 경우에만 제한적으로 DOM API를 사용합니다.
- 실수: 폼 submit 시 페이지가 새로고침되어 상태가 사라집니다. → 해결: `event.preventDefault()`를 호출합니다.
- 실수: 동적으로 추가된 요소에 이벤트가 동작하지 않습니다. → 해결: 부모 요소에 이벤트 위임을 적용합니다.

### 3.10 개발자 도구와 디버깅 기본기

프론트엔드 학습 속도를 결정하는 요소 중 하나는 디버깅 능력입니다. 브라우저 개발자 도구(Chrome DevTools)는 레이아웃, 네트워크, 콘솔 에러를 눈으로 확인할 수 있는 가장 중요한 도구입니다.

- **Elements:** HTML/CSS 구조와 적용 스타일을 실시간 확인/수정합니다.
- **Console:** `console.log`, 에러 메시지, 경고를 확인합니다.
- **Network:** 요청 URL, 상태 코드, 응답 본문, 캐시 여부를 확인합니다.
- **Application:** Local Storage, Session Storage, 쿠키를 확인합니다.
- **Sources:** 중단점(breakpoint)을 걸어 JS 실행 흐름을 추적합니다.

```javascript
function calculateTotal(price, qty) {
  console.log("price:", price, "qty:", qty); // 디버깅 로그
  const total = price * qty;
  console.assert(Number.isFinite(total), "total must be a finite number");
  return total;
}
```

**흔한 실수와 해결법**
- 실수: 에러를 읽지 않고 코드를 무작정 수정합니다. → 해결: 콘솔의 첫 번째 에러 메시지와 파일/라인 번호를 확인하고, 메시지를 그대로 해석합니다.
- 실수: CSS가 안 먹는 이유를 코드만 보고 추측합니다. → 해결: Elements 탭에서 어떤 규칙이 덮어쓰였는지(취소선) 확인합니다.

---
## 4. 실습 가이드 (단계별 따라하기)

### 실습 1: Git 저장소 생성과 GitHub 연동 (90분)

**목표:** 로컬 저장소를 만들고 첫 커밋을 GitHub 원격 저장소에 푸시합니다.

**준비물:** Git, GitHub 계정, VS Code, 터미널(Git Bash 또는 PowerShell)

#### 단계
1. **작업 폴더 생성**
   ```bash
   mkdir skala-frontend-week1
   cd skala-frontend-week1
   code .
   ```
2. **Git 저장소 초기화**
   ```bash
   git init
   git status
   ```
   기대 결과: `On branch main` 또는 `master`와 `No commits yet` 메시지.
3. **README 작성**
   ```bash
   echo "# SKALA Week 1 Practice" > README.md
   echo "" >> README.md
   echo "- Git basics" >> README.md
   echo "- HTML/CSS/JS basics" >> README.md
   ```
4. **.gitignore 생성** (Windows/VS Code 기준)
   ```gitignore
   .DS_Store
   Thumbs.db
   .vscode/
   node_modules/
   .env
   ```
5. **첫 커밋**
   ```bash
   git add .gitignore README.md
   git commit -m "docs: initialize repository with README and gitignore"
   git log --oneline
   ```
6. **GitHub 원격 연결 및 푸시**
   - GitHub에서 빈 저장소 `skala-frontend-week1` 생성(README 체크 해제).
   ```bash
   git remote add origin https://github.com/<your-id>/skala-frontend-week1.git
   git branch -M main
   git push -u origin main
   ```
7. **수정 후 두 번째 커밋**
   - README에 이름/날짜를 추가하고 커밋합니다.
   ```bash
   git add README.md
   git commit -m "docs: add author and date"
   git push
   ```

**검증 방법(기대 출력)**
- `git log --oneline`에 커밋 2개 이상이 보입니다.
- GitHub 웹 페이지에서 `README.md`와 `.gitignore`가 보입니다.

**막힐 때 체크리스트**
- `git remote -v`로 원격 주소가 맞는지 확인합니다.
- 인증 오류 시 GitHub 로그인/토큰 설정을 확인합니다.
- 기본 브랜치 이름이 `master`면 `git branch -M main`을 실행합니다.

### 실습 2: 브랜치/충돌 해결/Pull Request (120분)

**목표:** 기능 브랜치에서 작업하고 충돌을 해결한 뒤 PR을 생성합니다.

**준비물:** 실습 1 저장소, GitHub 저장소

#### 단계
1. **기능 브랜치 생성**
   ```bash
   git switch -c feature/profile-html
   ```
2. **파일 추가 및 커밋**
   - `index.html`을 만들고 기본 템플릿을 작성합니다.
   ```bash
   git add index.html
   git commit -m "feat: add profile page skeleton"
   ```
3. **원격 푸시**
   ```bash
   git push -u origin feature/profile-html
   ```
4. **main에서도 같은 위치 수정(충돌 상황 만들기)**
   ```bash
   git switch main
   ```
   - `index.html`의 `<h1>` 문구를 다르게 수정 후 커밋합니다.
   ```bash
   git add index.html
   git commit -m "docs: update heading on main"
   git push
   ```
5. **기능 브랜치로 돌아가 main 병합**
   ```bash
   git switch feature/profile-html
   git merge main
   ```
   충돌이 발생하면 VS Code에서 충돌 파일을 열고 원하는 최종 내용을 선택합니다.
6. **충돌 해결 후 마무리**
   ```bash
   git add index.html
   git commit -m "fix: resolve merge conflict in profile heading"
   git push
   ```
7. **GitHub에서 PR 생성**
   - base: `main`, compare: `feature/profile-html`
   - PR 본문에 변경 요약, 테스트 방법, 스크린샷(선택)을 적습니다.
8. **셀프 리뷰/코멘트**
   - Files changed 탭에서 본인 코드를 확인하고 코멘트 1개 이상 남깁니다.
   - Merge 후 로컬 main 동기화:
   ```bash
   git switch main
   git pull origin main
   ```

**검증 방법(기대 출력)**
- PR이 생성되고 충돌 해결 커밋이 포함됩니다.
- `git log --oneline --graph --all`에서 브랜치/병합 흐름이 보입니다.

**막힐 때 체크리스트**
- 충돌 마커(`<<<<<<<`, `=======`, `>>>>>>>`)가 파일에 남아 있지 않은지 확인합니다.
- `git status`가 clean 상태인지 확인합니다.
- PR 방향(base/compare)이 반대로 되어 있지 않은지 확인합니다.

### 실습 3: 시맨틱 HTML 개인 소개 페이지 (120분)

**목표:** HTML5 시맨틱 태그와 폼/테이블을 사용해 접근성 있는 개인 소개 페이지를 만듭니다.

**준비물:** VS Code, Live Server 확장(권장)

#### 단계
1. **파일 생성:** `profile/index.html`
2. **기본 구조 작성**
   - `<!doctype html>`, `<html lang="ko">`, `<meta charset="UTF-8">`, `<meta name="viewport">`를 포함합니다.
3. **시맨틱 레이아웃 구성**
   - `header`, `nav`, `main`, `section`, `article`, `footer`를 배치합니다.
4. **소개/기술/학습 계획 섹션 작성**
   - 소개 문단, 기술 목록(`ul`), 학습 계획 테이블(`table`, `caption`, `th scope`)을 작성합니다.
5. **연락 폼 추가**
   - 이름/이메일/메시지 입력과 `label` 연결, `required` 속성을 추가합니다.
6. **접근성 점검**
   - 이미지 `alt`, heading 순서, 링크 텍스트 의미, 키보드 포커스 이동을 확인합니다.
7. **브라우저 확인**
   - Live Server로 열고 화면/링크/폼 동작을 점검합니다.

**예시 코드(핵심 뼈대)**
```html
<main>
  <section id="about" aria-labelledby="about-title">
    <h2 id="about-title">소개</h2>
    <p>안녕하세요. AI 서비스 개발자를 목표로 학습 중인 홍길동입니다.</p>
  </section>

  <section id="plan" aria-labelledby="plan-title">
    <h2 id="plan-title">1주차 학습 계획</h2>
    <table>
      <caption>요일별 학습 계획</caption>
      <thead>
        <tr><th scope="col">요일</th><th scope="col">주제</th><th scope="col">산출물</th></tr>
      </thead>
      <tbody>
        <tr><td>D01</td><td>Git</td><td>PR 1건</td></tr>
        <tr><td>D02</td><td>HTML</td><td>소개 페이지</td></tr>
      </tbody>
    </table>
  </section>

  <section id="contact" aria-labelledby="contact-title">
    <h2 id="contact-title">연락하기</h2>
    <form>
      <label for="name">이름</label>
      <input id="name" name="name" type="text" required />
      <label for="email">이메일</label>
      <input id="email" name="email" type="email" required />
      <label for="message">메시지</label>
      <textarea id="message" name="message" rows="4" required></textarea>
      <button type="submit">보내기</button>
    </form>
  </section>
</main>
```

**검증 방법(기대 출력)**
- 브라우저에 섹션/테이블/폼이 정상 표시됩니다.
- 탭 키로 입력 필드 이동이 가능합니다.

**막힐 때 체크리스트**
- `label for`와 `input id`가 일치하는지 확인합니다.
- 한글 깨짐이 있으면 `<meta charset="UTF-8">`를 확인합니다.

### 실습 4: 반응형 카드 그리드 + 내비게이션 (150분)

**목표:** Flexbox/Grid/미디어쿼리로 반응형 카드 레이아웃을 구현합니다.

**준비물:** D02 결과물 또는 새 폴더

#### 단계
1. **폴더 구조 생성**
   ```text
   responsive-page/
     index.html
     styles.css
   ```
2. **HTML 구조 작성**: header/nav, hero section, card section, footer.
3. **기본 스타일/리셋**
   ```css
   * { box-sizing: border-box; }
   body { margin: 0; font-family: Arial, sans-serif; line-height: 1.5; }
   img { max-width: 100%; display: block; }
   ```
4. **내비게이션을 Flexbox로 배치**
   - 로고와 메뉴를 좌우 정렬하고, 모바일에서는 세로 배치로 바꿉니다.
5. **카드 목록을 Grid로 배치**
   - 모바일 1열, 태블릿 2열, 데스크톱 3열.
6. **카드 컴포넌트 스타일링**
   - border, radius, shadow, padding, 버튼 hover 스타일을 적용합니다.
7. **미디어쿼리 적용**
   ```css
   .cards { display: grid; grid-template-columns: 1fr; gap: 16px; }
   @media (min-width: 768px) { .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
   @media (min-width: 1024px) { .cards { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
   ```
8. **개발자 도구로 확인**
   - Device Toolbar에서 375px, 768px, 1024px 너비를 확인합니다.

**검증 방법(기대 출력)**
- 화면 너비에 따라 카드 열 수가 1→2→3으로 바뀝니다.
- 내비게이션이 깨지지 않고 정렬됩니다.

**막힐 때 체크리스트**
- `viewport` 메타 태그가 있는지 확인합니다.
- Grid 아이템 내부 긴 텍스트/이미지 overflow를 확인합니다.
- 미디어쿼리 `min-width` 순서를 작은 값부터 배치합니다.

### 실습 5: Todo 앱 1차 (DOM + 이벤트 위임) (150분)

**목표:** 입력 검증과 DOM 조작으로 Todo 추가/삭제/완료 토글을 구현합니다.

**준비물:** D04 JavaScript 기초 실습 코드

#### 단계
1. **HTML 구조**
   ```html
   <form id="todo-form">
     <label for="todo-input">할 일</label>
     <input id="todo-input" type="text" maxlength="50" />
     <button type="submit">추가</button>
     <p id="error-message" aria-live="polite"></p>
   </form>
   <ul id="todo-list"></ul>
   ```
2. **상태 배열 준비**
   ```javascript
   const todos = [];
   ```
3. **렌더 함수 작성**
   - todos 배열을 순회하며 `li`를 생성하고 `data-id`, 버튼 `data-action`을 부여합니다.
4. **추가 기능 구현**
   - submit 이벤트에서 `preventDefault()`, trim/길이 검증 후 todos에 push.
5. **삭제/토글 이벤트 위임**
   - `#todo-list`에 클릭 이벤트 1개만 등록하고 `closest('[data-action]')`로 분기합니다.
6. **검증 메시지 처리**
   - 빈 값/2자 미만/중복 입력 시 에러 메시지를 표시합니다.
7. **스타일 개선**
   - `.done { text-decoration: line-through; color: #777; }` 적용.

**검증 방법(기대 출력)**
- 할 일을 입력하면 목록에 추가됩니다.
- 체크/완료 버튼 클릭 시 취소선이 토글됩니다.
- 삭제 버튼 클릭 시 해당 항목만 제거됩니다.

**막힐 때 체크리스트**
- 버튼 클릭 시 `event.target`이 아이콘/텍스트일 수 있으므로 `closest`를 사용합니다.
- id 비교 시 문자열/숫자 타입을 일치시킵니다.
- 렌더 후 이벤트를 다시 붙이지 말고 위임을 사용합니다.

## 5. 미니 프로젝트 / 종합 과제

### 과제명
**나의 학습 대시보드 웹 페이지 v1 (정적 웹 + Todo 1차)**

### 목표
1주차에 배운 Git, HTML/CSS, JavaScript 기초를 하나의 결과물로 통합합니다. 단순히 따라 치는 코드가 아니라, 본인의 학습 정보와 Todo를 관리하는 작은 웹 페이지를 직접 구성해 봅니다.

### 필수 요구사항 (5개)
1. **Git 관리:** GitHub 저장소에 최소 5개 이상의 의미 있는 커밋이 있어야 합니다(예: init, html, css, js, docs).
2. **시맨틱 HTML:** `header`, `nav`, `main`, `section`, `footer`를 사용하고, 연락 폼에 `label`과 `required`를 적용합니다.
3. **반응형 CSS:** Flexbox 또는 Grid를 사용하고, 모바일/데스크톱에서 레이아웃이 깨지지 않아야 합니다(미디어쿼리 1개 이상).
4. **Todo 기능:** 할 일 추가, 삭제, 완료 토글이 동작해야 하며 빈 입력은 차단해야 합니다.
5. **문서화:** `README.md`에 프로젝트 소개, 실행 방법, 주요 기능, 배운 점, 스크린샷(또는 캡처 설명)을 작성합니다.

### 도전 요구사항 (2개)
1. **필터 버튼:** 전체/진행중/완료 필터를 추가합니다.
2. **카운터 표시:** 전체 개수/완료 개수/남은 개수를 화면에 표시합니다.

### 제출물
- GitHub 저장소 주소
- `README.md` (프로젝트명, 실행 방법, 기능 목록, 학습 회고, 폴더 구조)
- 제출 기한: **1주차 금요일 18:00**

### 평가표 (총 100점)

| 항목 | 배점 | 기준 |
|---|---:|---|
| Git 사용/이력 | 15 | 커밋 단위가 의미 있고 메시지가 명확함 |
| HTML 구조/접근성 | 20 | 시맨틱 태그, 폼 라벨, 기본 접근성 준수 |
| CSS 레이아웃/반응형 | 20 | Flexbox/Grid 활용, 모바일·데스크톱 정상 표시 |
| JavaScript 기능 | 25 | 추가/삭제/완료 토글/입력 검증 정상 동작 |
| 코드 가독성/문서화 | 10 | 파일 구조, 들여쓰기, README 작성 |
| UI 완성도/사용성 | 10 | 버튼/입력/상태 표시가 직관적임 |
| **합계** | **100** |  |

### 참고용 핵심 뼈대 코드 (시작점)

```html
<!doctype html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>나의 학습 대시보드</title>
  <link rel="stylesheet" href="./styles.css" />
</head>
<body>
  <header class="site-header">
    <h1>나의 학습 대시보드</h1>
    <nav aria-label="주요 메뉴">
      <a href="#profile">소개</a>
      <a href="#todo">Todo</a>
    </nav>
  </header>

  <main class="container">
    <section id="profile">
      <h2>소개</h2>
      <p>SKALA 1주차 학습 기록 페이지입니다.</p>
    </section>

    <section id="todo">
      <h2>오늘의 할 일</h2>
      <form id="todo-form">
        <label for="todo-input" class="sr-only">할 일 입력</label>
        <input id="todo-input" type="text" placeholder="할 일을 입력하세요" />
        <button type="submit">추가</button>
      </form>
      <p id="error-message" aria-live="polite"></p>
      <ul id="todo-list"></ul>
    </section>
  </main>

  <script src="./app.js"></script>
</body>
</html>
```

```javascript
// app.js (핵심 뼈대)
const form = document.querySelector("#todo-form");
const input = document.querySelector("#todo-input");
const list = document.querySelector("#todo-list");
const error = document.querySelector("#error-message");

let todos = [];
let nextId = 1;

function render() {
  list.innerHTML = "";
  todos.forEach((todo) => {
    const li = document.createElement("li");
    li.dataset.id = String(todo.id);
    li.className = todo.done ? "done" : "";
    li.innerHTML = `
      <button type="button" data-action="toggle">${todo.done ? "되돌리기" : "완료"}</button>
      <span>${todo.text}</span>
      <button type="button" data-action="delete">삭제</button>
    `;
    list.append(li);
  });
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (text.length < 2) {
    error.textContent = "2글자 이상 입력해 주세요.";
    return;
  }
  error.textContent = "";
  todos.push({ id: nextId++, text, done: false });
  form.reset();
  render();
});

list.addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-action]");
  if (!btn) return;
  const id = Number(btn.closest("li").dataset.id);
  if (btn.dataset.action === "delete") {
    todos = todos.filter((t) => t.id !== id);
  }
  if (btn.dataset.action === "toggle") {
    todos = todos.map((t) => (t.id === id ? { ...t, done: !t.done } : t));
  }
  render();
});

render();
```

## 6. 복습 퀴즈 (10문항)

### Q1. (객관식) Git의 스테이징 영역(Staging Area)에 대한 설명으로 가장 알맞은 것은?
1. 원격 저장소의 브랜치 목록을 저장하는 공간
2. 다음 커밋에 포함할 변경 사항을 모아두는 공간
3. 삭제된 파일만 임시 보관하는 휴지통
4. GitHub 이슈를 관리하는 공간

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** 스테이징 영역(Index)은 `git add`로 올린 변경을 다음 커밋에 포함시키기 전 준비하는 공간입니다. 작업 디렉터리의 모든 변경이 자동 커밋되지 않도록 분리해 줍니다.

</details>

### Q2. (단답형) `.gitignore`에 반드시 포함해야 하는 항목을 2가지 이상 쓰세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** `node_modules/`, `.env`, `*.log`, `.DS_Store`, `dist/`
- **해설:** 의존성 폴더, 비밀키/환경변수 파일, 로그, OS/에디터 자동 생성 파일은 저장소에 올리지 않는 것이 일반적입니다. 특히 `.env`는 보안 사고로 이어질 수 있어 최우선 제외 대상입니다.

</details>

### Q3. (객관식) 다음 중 HTTP 상태 코드의 의미가 올바르게 연결된 것은?
1. `200` - 리소스를 찾을 수 없음
2. `404` - 요청이 성공적으로 처리됨
3. `500` - 서버 내부 오류
4. `301` - 요청 본문 형식 오류

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 3
- **해설:** `200 OK`는 성공, `404 Not Found`는 리소스 없음, `500 Internal Server Error`는 서버 내부 오류입니다. `301`은 영구 이동(리다이렉트)입니다.

</details>

### Q4. (코드 빈칸) 아래 CSS가 모바일 1열, 768px 이상 2열이 되도록 빈칸을 채우세요.
```css
.cards { display: grid; grid-template-columns: 1fr; gap: 16px; }
@media (______: 768px) {
  .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `min-width`
- **해설:** 모바일 우선(Mobile First) 방식에서는 기본을 1열로 두고, 화면 너비가 768px 이상일 때 2열로 확장하므로 `min-width`를 사용합니다.

</details>

### Q5. (객관식) `const`로 선언한 배열에 대해 가능한 것은?
1. `const arr = [1]; arr = [2];`
2. `const arr = [1]; arr.push(2);`
3. `const arr = [1]; arr = arr + [2];`
4. `const arr; arr = [1];`

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** `const`는 변수 바인딩의 재할당을 막는 것이지, 배열 내부 요소 변경까지 막는 것은 아닙니다. 따라서 `push`는 가능하지만 재할당은 불가능합니다.

</details>

### Q6. (단답형) 이벤트 위임(Event Delegation)을 사용하는 이유를 한 문장으로 설명하세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** 부모 요소 하나에 이벤트 리스너를 등록해 동적으로 추가되는 자식 요소까지 효율적으로 처리하기 위해 사용합니다.
- **해설:** 목록 항목마다 리스너를 붙이는 방식보다 코드가 단순해지고, 추가/삭제되는 요소에도 자연스럽게 동작합니다.

</details>

### Q7. (코드 출력 예측) 아래 코드의 콘솔 출력 결과를 쓰세요.
```javascript
const cart = [
  { name: "Keyboard", price: 30000, qty: 1 },
  { name: "Mouse", price: 20000, qty: 2 }
];
const total = cart.reduce((acc, item) => acc + item.price * item.qty, 0);
console.log(total);
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `70000`
- **해설:** Keyboard는 30000*1=30000, Mouse는 20000*2=40000이므로 합계는 70000입니다. `reduce`의 초기값 0부터 누적됩니다.

</details>

### Q8. (객관식) HTML 접근성 측면에서 가장 바람직한 것은?
1. 모든 입력 요소를 `div`로 만들고 클릭 이벤트만 건다.
2. `placeholder`만 있고 `label`은 생략한다.
3. `label for`와 `input id`를 연결하고 키보드 조작을 확인한다.
4. 의미 없는 이미지에도 긴 설명을 `alt`로 넣는다.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 3
- **해설:** 라벨 연결은 스크린리더와 클릭 영역 모두에 도움을 줍니다. 4번의 장식 이미지에는 보통 빈 `alt=""`가 적절합니다.

</details>

### Q9. (단답형) `git merge` 중 충돌이 발생했을 때 해결 절차를 순서대로 3단계 이상 적으세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** (1) `git status`로 충돌 파일 확인 → (2) 파일에서 충돌 마커를 제거하고 최종 내용으로 수정 → (3) `git add`로 해결 표시 → (4) `git commit`으로 병합 완료
- **해설:** 충돌은 Git이 실패한 것이 아니라 사람의 판단이 필요한 상태입니다. 마커를 남기지 않는 것이 가장 중요합니다.

</details>

### Q10. (코드 빈칸) 폼 제출 시 새로고침을 막고 입력값 앞뒤 공백을 제거하려고 합니다. 빈칸을 채우세요.
```javascript
form.addEventListener("submit", (event) => {
  event.________();
  const value = input.value.________();
});
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `preventDefault`, `trim`
- **해설:** `preventDefault()`는 기본 제출 동작(페이지 새로고침)을 막습니다. `trim()`은 사용자 입력의 앞뒤 공백을 제거해 검증 정확도를 높입니다.

</details>

## 7. 다음 주 예고 및 추천 자료

### 7.1 다음 주 예고 (2주차: JavaScript 심화와 Vue)

다음 주에는 1주차 Todo 앱을 한 단계 발전시킵니다. D06에서 `localStorage`, `JSON`, ES Module, `async/await`, `fetch`를 배우며 브라우저 저장과 비동기 통신을 붙입니다. 이후 D07~D10에서는 Vue 3(Vite, `<script setup>`, Composition API)로 화면을 컴포넌트 단위로 재구성하고, Pinia/Vue Router를 사용해 작은 대시보드 SPA를 만듭니다. 1주차의 DOM 조작 경험이 "왜 Vue 같은 프레임워크가 필요한가"를 이해하는 기준이 됩니다.

### 7.2 추천 자료 (공식 문서 위주)

| 자료 | 링크 | 포인트 |
|---|---|---|
| Git 공식 문서 | https://git-scm.com/docs | 기본 명령어 옵션을 정확히 확인 |
| Pro Git Book(무료) | https://git-scm.com/book/ko/v2 | 브랜치/병합 개념을 깊게 학습 |
| GitHub Docs | https://docs.github.com/en/pull-requests | PR 생성/리뷰 흐름 참고 |
| MDN HTML | https://developer.mozilla.org/ko/docs/Web/HTML | 시맨틱 태그와 폼 요소 레퍼런스 |
| MDN CSS | https://developer.mozilla.org/ko/docs/Web/CSS | Flexbox/Grid/박스모델 레퍼런스 |
| MDN JavaScript | https://developer.mozilla.org/ko/docs/Web/JavaScript | 문법/DOM/이벤트 API 레퍼런스 |

### 7.3 주차 이동

- 이전 주차: 없음
- 다음 주차: [02주차 JavaScript 심화와 Vue](./02주차_JavaScript_심화와_Vue.md)

---
