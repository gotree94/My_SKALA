# 16주차: 클라우드 완성 모델 서빙과 MLOps

> **소속 영역:** 배포·운영 (컨테이너 24시간 · 클라우드 24시간 · 모델 서빙 16시간 · MLOps 16시간, 총 80시간)
> **주차 시간:** 40시간 (D76~D80, 일 8시간 = 오전 3시간[퀴즈 0.5h + 이론 2.5h] + 오후 5시간[실습 4h + 리뷰/회고 1h])
> **과목별 배분:** 클라우드 8시간 + 모델 서빙 16시간 + MLOps 16시간 = **40시간**
> **연계 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)
> **이전 주차:** [15주차: 컨테이너와 클라우드 1](./15주차_컨테이너와_클라우드_1.md) · **다음 주차:** [17주차: 프로젝트 기획과 설계 착수](./17주차_프로젝트_기획과_설계_착수.md)

---

## 1. 학습 개요

이번 주는 배포·운영 영역의 **완성편**입니다. D76에서 GitHub Actions + ECR로 클라우드 자동 배포 파이프라인을 완성하고, D77~D78에서 모델을 **실제 추론 API**로 서빙(Ollama/vLLM·스트리밍·성능 측정)하며, D79~D80에서 **MLflow(실험·버전 관리) + Prometheus/Grafana(모니터링) + 롤백**을 한 번의 통합 스택으로 구축합니다.

**학습 목표**

1. Elastic Beanstalk·ECS Fargate·App Runner·ECR의 역할 차이와 RDS·ALB/HTTPS 구성 시 보안·비용 주의점을 설명할 수 있습니다.
2. GitHub Actions YAML(트리거·jobs·secrets)로 `docker build → ECR push → EC2/App Runner 배포` 자동화 파이프라인을 작성하고 키를 코드에 노출하지 않을 수 있습니다.
3. FastAPI `lifespan`으로 모델을 시작 시 1회 로드하고, Pydantic 스키마·`/health`·`/predict`·`/metrics`를 갖춘 추론 API를 구현할 수 있습니다.
4. Ollama·vLLM의 동작 원리(Continuous Batching·PagedAttention)와 TTFT·TPOT·Tokens/sec·Throughput·VRAM 계산법을 설명하고 OpenAI 호환 엔드포인트를 호출할 수 있습니다.
5. MLflow Tracking/Model Registry(최신 alias `@champion`)로 5회 이상 실험을 기록하고, 버전별 모델을 로드·교체할 수 있습니다.
6. `prometheus_client`로 지표를 노출하고, docker-compose로 추론 API+Prometheus+Grafana+MLflow를 기동해 PromQL 대시보드와 롤백을 시연할 수 있습니다.

**선수 지식**

- 15주차: Docker·`docker compose`, AWS IAM/EC2/ECR 개념, Budgets 알람, 보안그룹, 비용 정리 습관
- FastAPI·Pydantic, Python 3.11, 8주차 머신러닝 모델(이탈 예측/Churn) 학습 코드
- Git·GitHub 기본, 13~14주차 Agent/MCP·LoRA 개념

**핵심 키워드**

`Elastic Beanstalk` · `ECS Fargate` · `App Runner` · `ECR` · `RDS` · `ALB` · `GitHub Actions` · `GitHub Secrets` · `lifespan` · `Pydantic BaseModel` · `async def vs 블로킹` · `Ollama` · `vLLM` · `Continuous Batching` · `PagedAttention` · `TTFT` · `TPOT` · `Throughput` · `WebClient SSE` · `MLflow` · `Model Registry` · `set_registered_model_alias` · `DVC` · `PSI` · `prometheus_client` · `PromQL` · `Grafana` · `재학습 트리거` · `롤백`

**이번 주 최종 산출물**

- `.github/workflows/deploy.yml`: ECR 빌드·푸시·배포 자동화 + 정리 체크리스트
- `serving/`: FastAPI 추론 API(`/health`, `/predict`, `/metrics`) + 동시 요청 벤치마크 + Ollama/OpenAI 호환 호출 + Spring Boot SSE 예제
- `mlops/`: MLflow 5회 실험·Registry 등록·alias 전환 스크립트, `docker-compose.yml`(추론 API+Prometheus+Grafana+MLflow), Grafana PromQL 대시보드 캡처, 롤백 시연 기록

---

## 2. 주차 시간표 (40시간)

| 일차 | 과목(시간) | 오전 3h (퀴즈 0.5h + 이론 2.5h) | 오후 5h (실습 4h + 리뷰/회고 1h) | 일일 산출물 |
|---|---|---|---|---|
| **D76** | 클라우드 8h | PaaS·관리형 컨테이너 비교(Elastic Beanstalk, ECS Fargate, App Runner, ECR 역할), RDS(PostgreSQL) 생성 시 보안그룹·서브넷 그룹·비용 주의, ALB/HTTPS 개요, GitHub Actions 기초(YAML 트리거·jobs·secrets·docker build/push·SSH 배포) | **클라우드 서비스 배포 완성**: ECR 리포지토리 생성, GitHub Actions로 빌드→ECR 푸시→EC2(또는 App Runner) 자동 배포, 민감정보 GitHub Secrets 등록, 헬스체크 확인, **EC2·ECR·EIP 정리 체크리스트 실행** | `.github/workflows/deploy.yml`, 배포 헬스체크·정리 캡처 |
| **D77** | 모델 서빙 8h | 추론 API vs 일반 CRUD API(모델 상주 메모리, GPU vs CPU, 동시 요청 큐, 지연 측정), FastAPI 라우터·Pydantic `BaseModel`·`lifespan` 컨텍스트로 시작 시 모델 1회 로드, `async def` vs 동기 블로킹 호출 주의, `/health` | FastAPI로 스킷런/PyTorch 또는 `sentence-transformers` 임베딩 모델을 서빙하는 `/predict` API 구현, Pydantic 요청/응답 스키마, Swagger `/docs` 테스트, 동시 요청 벤치마크 스크립트 | `serving/main.py`, `benchmark.py`, `/docs` 캡처 |
| **D78** | 모델 서빙 8h | LLM 서빙 도구(Ollama, vLLM Continuous Batching·PagedAttention, TGI/Triton 개요), OpenAI 호환 엔드포인트, 성능 지표 TTFT·TPOT·Tokens/sec·Throughput·GPU VRAM 계산(파라미터 수 × 바이트) | **추론 API 구축**: 로컬 Ollama 설치·`ollama pull`·`ollama serve` 및 `http://localhost:11434/v1` OpenAI 클라이언트 호출(외부망 불가 시 Colab GPU vLLM 또는 CPU 소형 모델 대체 안내), Spring Boot `WebClient` SSE 스트리밍 예제, 지연시간 측정 스크립트 | `ollama_client.py`, `spring-sse` 예제, 지연 측정 로그 |
| **D79** | MLOps 8h | MLOps 성숙도(수동→파이프라인→CI/CD/CT), MLflow 구조(Tracking Server·Backend Store·Artifact Store), 파라미터·지표·아티팩트 로깅, Model Registry(버전, 최신 alias `@champion`/`@latest` — `set_registered_model_alias`), DVC 데이터 버전 관리 개념 | `mlflow server --host 0.0.0.0 --port 5000` 실행, 8주차 모델 학습 코드에 Tracking 부착해 **실험 5회 이상** 비교, `mlflow.sklearn.log_model(..., registered_model_name="churn-model")` Registry 등록·`models:/churn-model@champion` 로드 | `mlflow_experiments.py`, MLflow UI 실험 비교 캡처 |
| **D80** | MLOps 8h | AI 모니터링 3계층(인프라 CPU/GPU/메모리·지연, 모델 드리프트 PSI·평균 변화·정확도/재현율 하락, LLM 토큰·비용·지연·평점), Prometheus scrape·PromQL 기초·Grafana 패널, 알림 임계값, 재학습 트리거와 롤백 전략 | **MLOps 종합 실습**: FastAPI 추론 서버에 `prometheus_client` Counter·Histogram(`/metrics`) 장착, docker-compose로 추론 API+Prometheus+Grafana+MLflow 기동, Grafana 대시보드(요청률·P95·에러율 PromQL), 부하 관찰 및 이전 모델 URI로 **롤백 시연** | `docker-compose.yml`, `prometheus.yml`, Grafana 대시보드·롤백 캡처 |

---

## 3. 이론 정리 (강의 노트)

### 3.1 PaaS·관리형 컨테이너 배포 비교와 RDS/ALB

**개념.** 15주차에서 EC2에 직접 Docker를 설치해 배포했다면, 이번 주는 **관리형 배포 서비스**로 운영 부담을 줄입니다. **ECR(Elastic Container Registry)**은 Docker 이미지를 저장하는 프라이빗 레지스트리이며, 빌드 파이프라인의 중심 허브입니다.

| 서비스 | 추상화 수준 | 적합 사례 | 운영자가 관리하는 것 |
|---|---|---|---|
| **EC2 + Docker** | IaaS | 세밀한 제어, GPU 서빙 | OS·Docker·보안 패치·배포 스크립트 |
| **Elastic Beanstalk** | PaaS(전통) | Spring Boot/Vue 초기 배포, 환경 변수 관리 | 플랫폼 설정(EC2·ALB는 자동 생성) |
| **ECS Fargate** | 관리형 컨테이너 | Docker Compose를 프로덕션으로 확장, 멀티 서비스 | Task Definition·서비스·VPC/보안그룹(서버 없음) |
| **App Runner** | 최간단 컨테이너 PaaS | 단일 컨테이너 웹/API, HTTPS 자동 | 소스/이미지만 지정(ALB·TLS 자동) |
| **EKS** | 관리형 Kubernetes | 대규모 멀티팀·복잡한 오케스트레이션 | K8s 매니페스트·노드/노드그룹 |

**RDS(PostgreSQL) 생성 시 주의**

- **서브넷 그룹**: 최소 2개 AZ의 **프라이빗 서브넷** 지정 → 퍼블릭 접근 **비활성화**
- **보안그룹**: `skala-db-sg`의 5432 인바운드 소스를 **애플리케이션 SG ID**로만 제한
- **비용**: 인스턴스 클래스(`db.t4g.micro`), **할당 스토리지(GB)**, **백업 보관 기간**, Multi-AZ(이중화 = 2배) 모두 과금 → 실습 후 삭제 필수
- **자격증명**: 마스터 비밀번호를 **Secrets Manager**에 보관하거나 GitHub Secrets에 등록, 코드에 절대 미기재

**ALB / HTTPS 개요**: ALB(Application Load Balancer)는 L7 로드밸런서로 경로 기반 라우팅(`/api/*` → Spring, `/ai/*` → AI)과 ACM 인증서로 HTTPS 종료를 담당합니다. App Runner는 이걸 자동으로 제공해 실습 난이도가 가장 낮습니다.

**흔한 실수와 해결법**

- *실수:* RDS를 생성하며 "Publicly accessible = Yes"를 켜고 5432를 `0.0.0.0/0`으로 오픈. *해결:* **퍼블릭 DB 접근 금지**를 팀 규칙으로 고정하고, 운영자 접근은 EC2/Bastion 터널로 제한합니다.
- *실수:* Fargate Task에 `assignPublicIp=ENABLED`를 켜고 보안그룹을 넓게 열어둠. *해결:* 프라이빗 서브넷 + NAT/ALB 경로만 허용합니다.

---

### 3.2 GitHub Actions 기초와 배포 보안

**개념.** GitHub Actions는 `.github/workflows/*.yml`에 선언한 이벤트(트리거) 발생 시 GitHub 호스팅 러너에서 job을 실행하는 CI/CD입니다. **민감정보(AWS 키, EC2 호스트, SSH 키)는 반드시 GitHub Secrets(`Settings → Secrets and variables → Actions`)에 등록**하고 `${{ secrets.NAME }}`으로 참조합니다. 더 안전한 방법은 **OIDC 연동**으로 장기 Access Key 없이 Role을 가정(assume)하는 것입니다.

```yaml
name: CI / Deploy
on:
  push:
    branches: [ main ]
  workflow_dispatch:        # 수동 실행 버튼

permissions:
  id-token: write           # OIDC 사용 시 필요
  contents: read

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: AWS 자격증명 설정
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-region: ap-northeast-2
          role-to-assume: ${{ secrets.AWS_DEPLOY_ROLE_ARN }}   # OIDC 권장
          # 또는 access-key-id / secret-access-key (Secrets에서만)
      - name: ECR 로그인
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v2
      - name: 빌드 & 푸시
        run: |
          docker build -t ${{ steps.login-ecr.outputs.registry }}/skala-ai:${{ github.sha }} ./serving
          docker push ${{ steps.login-ecr.outputs.registry }}/skala-ai:${{ github.sha }}
      - name: EC2 원격 배포
        uses: appleboy/ssh-action@v1.0.3
        with:
          host: ${{ secrets.EC2_HOST }}
          username: ubuntu
          key: ${{ secrets.EC2_SSH_KEY }}
          script: |
            aws ecr get-login-password --region ap-northeast-2 | docker login --username AWS --password-stdin ${{ secrets.ECR_REGISTRY }}
            docker pull ${{ secrets.ECR_REGISTRY }}/skala-ai:${{ github.sha }}
            docker stop skala-ai || true
            docker rm skala-ai || true
            docker run -d --name skala-ai -p 8080:8000 --restart unless-stopped ${{ secrets.ECR_REGISTRY }}/skala-ai:${{ github.sha }}
            curl -fsS http://localhost:8080/health
```

**흔한 실수와 해결법**

- *실수:* 워크플로에 `AWS_ACCESS_KEY_ID: AKIA...`를 직접 적어 커밋 → 키 즉시 노출. *해결:* **Secrets 또는 OIDC만** 사용하고, 이미 노출됐다면 즉시 IAM 키 비활성화 후 재발급합니다.
- *실수:* `on:` 트리거를 `push`만 걸어 수동 테스트가 불가. *해결:* `workflow_dispatch:`를 함께 추가합니다.
- *실수:* GitHub 호스팅 러너가 프라이빗 EC2에 직접 SSH 못 함. *해결:* EC2를 퍼블릭 서브넷에 두고 SG 22번을 **GitHub Actions 러너 IP 대역** 또는 Bastion/VPN으로 제한합니다.

---

### 3.3 추론 API vs 일반 CRUD API

**개념.** 일반 CRUD API는 요청마다 DB를 조회하고 프로세스를 가볍게 재사용합니다. **추론 API**는 모델을 **서버 시작 시 메모리(VRAM/RAM)에 1회 로드**해 상주시키므로, ① 인스턴스당 동시 처리 가능 요청 수가 모델 메모리로 제한되고 ② 요청 큐와 타임아웃 설계가 필수이며 ③ CPU 추론은 블로킹이라 이벤트 루프를 막습니다.

| 항목 | CRUD API | 추론 API |
|---|---|---|
| 시작 비용 | 거의 없음 | 모델 로드 수 초~수 분, 메모리 GB 단위 |
| 병목 | DB I/O | GPU 연산 / CPU 행렬곱 |
| 동시성 | 스레드/비동기 I/O | 배치(Batching)·큐·GPU VRAM |
| 지연 | ~10~100ms | 임베딩 ~10~50ms, LLM 수백 ms~수 초 |
| 확장 | 인스턴스 수 증가 | GPU 인스턴스·vLLM 배치·모델 경량화 |
| 헬스체크 | DB 연결 | **모델 로드 완료 여부** 포함 |

**흔한 실수와 해결법**

- *실수:* `/health`가 단순히 `{"ok": true}`만 반환해 모델 로드 전에 트래픽이 들어와 500 오류. *해결:* `lifespan`에서 로드 완료 플래그를 세우고 `/health`가 `model_loaded: true`일 때만 200을 반환하게 합니다.
- *실수:* 요청마다 `AutoModelForCausalLM.from_pretrained()` 호출 → 매 요청 3~10초, OOM. *해결:* **앱 시작 시 1회만 로드**해 전역 상태에 보관합니다.

---

### 3.4 FastAPI `lifespan` + Pydantic + `/predict` 완성형

**개념.** FastAPI의 `lifespan`은 `@asynccontextmanager`로 감싼 비동기 컨텍스트 매니저로, 앱 시작 전/종료 후 자원을 관리합니다(구버전 `@app.on_event("startup")`은 deprecated). Pydantic `BaseModel`로 요청·응답 스키마를 정의하면 자동 검증과 Swagger `/docs` 문서가 생성됩니다.

**`serving/main.py` (sentence-transformers 임베딩 서빙, 완결형)**

```python
# -*- coding: utf-8 -*-
"""D77: FastAPI lifespan으로 모델 1회 로드 + /health + /predict"""
from __future__ import annotations
from contextlib import asynccontextmanager
import os
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer

MODEL_ID = os.getenv("EMBEDDING_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
MODEL_VERSION = os.getenv("MODEL_VERSION", "v1.0.0")
state: dict = {"model": None, "loaded": False}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 시작 시 모델 1회 로드 (CPU/GPU 자동 배치)
    state["model"] = SentenceTransformer(MODEL_ID)
    state["loaded"] = True
    print(f"[startup] model loaded: {MODEL_ID} ({MODEL_VERSION})")
    yield
    # 종료 시 자원 해제
    state["model"] = None
    state["loaded"] = False
    print("[shutdown] model released")

app = FastAPI(title="SKALA Embedding Serving", version=MODEL_VERSION, lifespan=lifespan)

class PredictRequest(BaseModel):
    texts: list[str] = Field(min_length=1, max_length=32, description="임베딩할 텍스트 목록")

class PredictResponse(BaseModel):
    model_version: str
    dimension: int
    embeddings: list[list[float]]

@app.get("/health")
def health() -> dict:
    return {"status": "ok" if state["loaded"] else "loading", "model": MODEL_ID,
            "model_version": MODEL_VERSION, "model_loaded": state["loaded"]}

@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest) -> PredictResponse:
    if not state["loaded"] or state["model"] is None:
        raise HTTPException(status_code=503, detail="모델이 아직 로드되지 않았습니다.")
    vectors = state["model"].encode(req.texts, convert_to_numpy=True, normalize_embeddings=True)
    return PredictResponse(
        model_version=MODEL_VERSION,
        dimension=int(vectors.shape[1]),
        embeddings=np.asarray(vectors, dtype=float).tolist(),
    )
```

**`serving/requirements.txt`**

```text
fastapi==0.115.6
uvicorn[standard]==0.34.0
pydantic==2.10.4
numpy==2.2.1
sentence-transformers==3.3.1
httpx==0.28.1
prometheus-client==0.21.1
```

```powershell
cd serving
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
# 브라우저: http://localhost:8000/docs  →  /predict "Try it out"
```

**흔한 실수와 해결법**

- *실수:* `response_model`에 전체 임베딩(768차 × 32건)을 그대로 반환해 응답이 수 MB. *해결:* 응답 필드를 요약하거나 `dim` 파라미터로 차원 축소, 대량은 배치 API로 분리합니다.
- *실수:* `Field(min_length=1)` 없이 빈 리스트 허용 → 모델 `encode([])` 오류 500. *해결:* Pydantic 제약으로 400 응답을 유도합니다.

---

### 3.5 `async def` vs 동기 블로킹과 동시 요청 벤치마크

**개념.** FastAPI에서 `async def` 핸들러는 **이벤트 루프 위에서 실행**됩니다. 그 안에서 CPU/GPU 바인딩 동기 함수(모델 `predict`, `generate`)를 직접 호출하면 **모든 다른 요청이 멈춥니다(blocking)**. 해결책은 ① 동기 `def` 핸들러로 선언해 FastAPI가 스레드풀로 넘기게 하거나(CPU/넘파이 연산의 GIL 해제), ② `async def` 안에서 `await asyncio.to_thread(fn, ...)`로 격리하거나, ③ 전용 추론 워커 큐(vLLM/Triton)로 분리하는 것입니다.

```python
# ❌ 위험: async 핸들러에서 무거운 동기 추론을 직접 호출 → 이벤트 루프 블로킹
@app.post("/bad")
async def bad(req: PredictRequest):
    return state["model"].encode(req.texts)     # 다른 요청 전부 대기

# ✅ 안전 A: 동기 def → FastAPI가 AnyIO 스레드풀로 실행
@app.post("/predict-a")
def predict_a(req: PredictRequest):
    return state["model"].encode(req.texts)

# ✅ 안전 B: async 유지 + to_thread로 오프로드
import asyncio
@app.post("/predict-b")
async def predict_b(req: PredictRequest):
    return await asyncio.to_thread(state["model"].encode, req.texts)
```

**동시 요청 벤치마크 스크립트**

```python
# -*- coding: utf-8 -*-
"""D77: /predict 동시 요청 지연 측정 (완결형)"""
import asyncio
import time
import httpx

URL = "http://localhost:8000/predict"
PAYLOAD = {"texts": ["SKALA AI 과정 수강 문의입니다", "배송 상태를 확인하고 싶습니다"]}

async def one(client: httpx.AsyncClient) -> float:
    t0 = time.perf_counter()
    r = await client.post(URL, json=PAYLOAD, timeout=30.0)
    r.raise_for_status()
    return time.perf_counter() - t0

async def main() -> None:
    concurrency, total = 8, 32
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=concurrency)) as client:
        sem = asyncio.Semaphore(concurrency)
        async def limited():
            async with sem:
                return await one(client)
        latencies = sorted(await asyncio.gather(*(limited() for _ in range(total))))
    print(f"total={total}, concurrency={concurrency}")
    print(f"avg={sum(latencies)/len(latencies):.3f}s  p50={latencies[len(latencies)//2]:.3f}s  "
          f"p95={latencies[int(0.95*(len(latencies)-1))]:.3f}s  max={latencies[-1]:.3f}s")

if __name__ == "__main__":
    asyncio.run(main())
```

**흔한 실수와 해결법**

- *실수:* `uvicorn --workers 4`로 띄워 모델을 **프로세스마다 4번 로드**해 VRAM/RAM 4배 사용. *해결:* 모델 상주 서빙은 `--workers 1` + 배치/큐 또는 별도 추론 서버(vLLM)로 확장합니다.

---

### 3.6 LLM 서빙 도구: Ollama · vLLM · TGI · Triton

**개념.**

| 도구 | 특징 | 적합 환경 |
|---|---|---|
| **Ollama** | 로컬 실행·Modelfile·OpenAI 호환 `/v1`, 설치 가장 간단 | 개발/로컬/소규모 CPU·GPU |
| **vLLM** | **PagedAttention**(KV 캐시를 페이지 단위로 관리해 낭비 제거) + **Continuous Batching**(요청 완료 즉시 새 요청 투입) + OpenAI 호환 API | 고처리량 GPU 프로덕션 |
| **TGI**(Text Generation Inference) | HF의 프로덕션 서버, tensor parallelism·양자화 지원 | HF 모델 GPU 서빙 |
| **NVIDIA Triton** | 다중 프레임워크(ONNX·TensorRT·PyTorch) 통합 서빙, 동적 배칭 | 이종 모델·고성능 GPU 인프라 |

**Continuous Batching 직관**: 기존 Static Batching은 배치 안의 **가장 긴 응답이 끝날 때까지** 모든 슬롯이 기다립니다. Continuous Batching은 토큰 단위로 완료된 요청을 즉시 빼고 다음 요청을 채워 GPU 활용률을 급격히 높입니다(처리량 수 배 개선).

**OpenAI 호환 엔드포인트**: Ollama(`http://localhost:11434/v1`), vLLM(`http://localhost:8000/v1`)은 OpenAI SDK로 그대로 호출할 수 있어 기존 코드(`ChatOpenAI(base_url=...)`, `OpenAI(base_url=...)`) 변경이 최소화됩니다.

```python
# -*- coding: utf-8 -*-
"""D78: Ollama / vLLM OpenAI 호환 엔드포인트 호출 + TTFT 측정 (완결형)"""
import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
BASE_URL = os.getenv("INFERENCE_BASE_URL", "http://localhost:11434/v1")
MODEL = os.getenv("INFERENCE_MODEL", "qwen2.5:1.5b")
client = OpenAI(base_url=BASE_URL, api_key=os.getenv("INFERENCE_API_KEY", "ollama"))

PROMPT = "SKALA AI 서비스 개발자 과정을 한 문장으로 소개해 주세요."

t0 = time.perf_counter()
first_chunk_at = None
tokens = 0
parts = []
with client.chat.completions.create(
    model=MODEL, messages=[{"role": "user", "content": PROMPT}],
    stream=True, temperature=0,
) as stream:
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            if first_chunk_at is None:
                first_chunk_at = time.perf_counter()
            text = chunk.choices[0].delta.content
            parts.append(text)
            tokens += 1          #근사치: 청크 수 (정확 토큰은 usage로 측정)
total = time.perf_counter() - t0
ttft = (first_chunk_at - t0) if first_chunk_at else total
print("응답:", "".join(parts))
print(f"TTFT={ttft:.3f}s  총지연={total:.3f}s  청크≈{tokens}  처리량≈{tokens/max(total-ttft,1e-6):.1f} chunk/s")
```

**흔한 실수와 해결법**

- *실수:* Ollama에 `api_key`를 안 넘겨 OpenAI SDK가 `AuthenticationError`. *해결:* Ollama는 검증하지 않으므로 임의 문자열(예: `"ollama"`)을 넣습니다. vLLM은 `--api-key <키>`를 지정한 경우 동일 키를 전달합니다.
- *실수:* `stream=True`인데 `chunk.choices`가 비어 있는 최초 청크를 `chunk.choices[0]`으로 접근해 IndexError. *해결:* 위 코드처럼 `if chunk.choices and ...`로 가드합니다.

---

### 3.7 성능 지표 TTFT · TPOT · Throughput · VRAM 계산

**개념.**

| 지표 | 정의 | 개선 레버 |
|---|---|---|
| **TTFT** (Time To First Token) | 요청 → 첫 토큰 도착까지 | 프리필 최적화, 짧은 프롬프트, KV 캐시, PagedAttention |
| **TPOT** (Time Per Output Token) | 디코딩 시 토큰 간 평균 시간 | 양자화, 배치 크기, GPU 연산/메모리 대역폭 |
| **Tokens/sec** | `1 / TPOT` ( 단일 요청 생성 속도 ) | 소형 모델·양자화 |
| **Throughput** | 전체 초당 생성 토큰(동시 요청 합) | **Continuous Batching**, 다중 GPU |
| **E2E Latency** | `TTFT + TPOT × 출력토큰수` | 출력 길이 제한(`max_tokens`) |

**GPU VRAM 계산 (실무 근사식)**

```text
필요 VRAM ≈ 모델 파라미터 수 × 파라미터당 바이트 + KV 캐시 + 오버헤드
  fp16 : 2 bytes/param  → 1.5B ≈ 3.0 GB,  7B ≈ 14 GB
  8bit : 1 byte/param   → 7B ≈ 7 GB
  4bit : 0.5 byte/param → 7B ≈ 3.5 GB,  1.5B ≈ 0.75 GB
  KV 캐시 ≈ 2( K,V ) × 레이어수 × 배치 × 시퀀스길이 × head_dim × heads × bytes
  예: T4(16GB)에서 Qwen2.5-1.5B fp16(3GB) → 여유 ~11GB를 KV 캐시/배치로 사용 가능
```

**Spring Boot `WebClient` SSE 스트리밍 예제**

```java
// src/main/java/com/skala/ai/client/LlmStreamClient.java (Spring WebFlux WebClient)
package com.skala.ai.client;

import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Flux;

@Service
public class LlmStreamClient {
    private final WebClient webClient;

    public LlmStreamClient(WebClient.Builder builder) {
        this.webClient = builder.baseUrl("http://localhost:11434/v1").build();
    }

    /** Ollama / vLLM OpenAI 호환 /chat/completions 스트리밍(SSE) 호출 */
    public Flux<String> stream(String userPrompt) {
        String body = """
            {"model":"qwen2.5:1.5b","stream":true,"temperature":0,
             "messages":[{"role":"user","content":"%s"}]}
            """.formatted(userPrompt.replace("\"", "\\\""));
        return webClient.post()
                .uri("/chat/completions")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(body)
                .retrieve()
                .bodyToFlux(String.class)
                .filter(line -> line.startsWith("data:") && !line.contains("[DONE]"))
                .map(line -> line.substring(5).trim())
                .map(json -> extractDelta(json))
                .filter(delta -> !delta.isEmpty());
    }

    /** 단순 파싱 예시: 실제 운영에서는 Jackson ObjectMapper로 안전하게 파싱합니다. */
    private String extractDelta(String json) {
        int idx = json.indexOf("\"content\":\"");
        if (idx < 0) return "";
        int start = idx + "\"content\":\"".length();
        int end = json.indexOf('"', start);
        return end > start ? json.substring(start, end) : "";
    }
}
```

> **운영 권장:** 위 `extractDelta`는 교육용 단순 파싱입니다. 실제 서비스에서는 `ObjectMapper`로 `choices[0].delta.content`를 역직렬화하고, `max_tokens`·타임아웃·백프레셔를 함께 설정합니다.

```java
// application.yml
server:
  port: 8080
spring:
  webflux:
    codecs:
      max-in-memory-size: 2MB
```

**Colab/망 제한 대체 안내**: 로컬에 Ollama 설치가 불가하거나 외부 모델 다운로드가 막힌 경우, ① **Colab GPU에서 vLLM**(`!pip install vllm`, `!vllm serve Qwen/Qwen2.5-1.5B-Instruct --port 8000 --api-key skala`) 후 Colab 공개 URL/터널로 호출하거나, ② CPU에서 소형 모델(`Qwen/Qwen2.5-0.5B-Instruct` + `llama-cpp-python` 또는 `transformers`)으로 `stream=True` 지연 측정만 수행해도 지표 해석 역량은 동일하게 달성합니다.

**흔한 실수와 해결법**

- *실수:* TTFT와 E2E 지연을 혼동해 "응답이 빠르다"고 보고. *해결:* 스트리밍에서는 **TTFT(체감 속도)**와 **TPOT(토큰 생성 속도)**를 분리해 기록합니다.
- *실수:* VRAM 계산 시 KV 캐시를 빼먹어 7B fp16을 16GB T4에 올리려다 OOM. *해결:* 가중치 + KV 캐시 + 프레임워크 오버헤드(약 1~2GB)를 합산해 여유를 둡니다.

---

### 3.8 MLOps 성숙도 · MLflow 구조 · DVC

**개념.** MLOps 성숙도는 ① **수동**(노트북에서 복사·붙여넣기, 버전 불명) → ② **파이프라인**(학습·평가 스크립트화, 메트릭 로깅) → ③ **CI/CD/CT**(코드 변경 시 자동 학습·검증·배포, **CT=Continuous Training** 드리프트/성능 하락 시 재학습)로 발전합니다.

**MLflow 4 구성**

| 컴포넌트 | 역할 | 실습 설정 |
|---|---|---|
| Tracking Server | REST API·UI(`http://localhost:5000`) | `mlflow server --host 0.0.0.0 --port 5000` |
| Backend Store | 실험·파라미터·지표·메타데이터 | 실습 sqlite(`mlflow.db`), 운영 **RDS PostgreSQL** |
| Artifact Store | 모델 파일·플롯·데이터 스냅샷 | 실습 로컬 볼륨(`mlartifacts`), 운영 **S3** |
| Model Registry | 모델 버전·별칭(alias)·승인 흐름 | `churn-model` v1~v5, `@champion` |

**최신 alias 방식**: MLflow 2.x의 ` stages(Staging/Production)`은 deprecated 방향이며, **MLflow 2.x 후반/3.x에서는 `set_registered_model_alias(name, alias, version)`과 `models:/<name>@<alias>`**를 사용합니다. `@champion`(현재 서빙), `@latest`(최신 후보), `@challenger`(비교 후보) 같은 별칭을 자유롭게 만들 수 있습니다.

**DVC(Data Version Control)**: Git에는 코드만, **대용량 데이터/모델은 DVC 원격 저장소(S3 등)에 두고 `.dvc` 메타 파일만 Git에 커밋**합니다. `dvc add data/train.csv` → `git add data/train.csv.dvc .gitignore` → `dvc push`. 학습 재현성의 핵심은 "어떤 데이터 버전으로 학습했는가"를 남기는 것입니다.

**흔한 실수와 해결법**

- *실수:* `mlflow.sklearn.log_model`에 `artifact_path`를 쓰는 게 최신 권장인 줄 아는 경우. *해결:* **MLflow 3.x는 `name="model"`**, 2.x는 `artifact_path="model"`입니다. `registered_model_name="churn-model"`과 함께 쓰면 Registry에 자동 등록됩니다.
- *실수:* Tracking Server를 끄면 UI가 안 보인다고 로그가 사라졌다고 오해. *해결:* Backend Store(sqlite/RDS)와 Artifact Store(S3/볼륨)에 저장되므로 서버 재시작 후에도 복원됩니다.

---

### 3.9 MLflow 실험 5회 + Registry 등록/로드 완결형

**개념.** 8주차 이탈 예측(Churn) 모델을 `mlflow.start_run()` 안에서 하이퍼파라미터 조합 5회 학습시키고, 각 실행에 파라미터·정확도·F1·혼동행렬·모델 아티팩트를 기록합니다. 최고 성능 버전에 `@champion` alias를 붙여 서빙 로더가 `models:/churn-model@champion`으로 불러옵니다.

```python
# -*- coding: utf-8 -*-
"""D79: MLflow Tracking 5회 실험 + Model Registry + alias @champion (완결형)"""
import os
import numpy as np
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
mlflow.set_tracking_uri(TRACKING_URI)
mlflow.set_experiment("skala-churn")
client = MlflowClient(tracking_uri=TRACKING_URI)

X, y = make_classification(n_samples=1200, n_features=12, n_informative=6,
                           n_redundant=2, weights=[0.8, 0.2], random_state=42)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

CONFIGS = [
    {"n_estimators": 50,  "max_depth": 4, "min_samples_leaf": 5},
    {"n_estimators": 100, "max_depth": 6, "min_samples_leaf": 3},
    {"n_estimators": 150, "max_depth": 8, "min_samples_leaf": 2},
    {"n_estimators": 200, "max_depth": 10, "min_samples_leaf": 1},
    {"n_estimators": 100, "max_depth": None, "min_samples_leaf": 2},
]

best_f1, best_version = -1.0, None
for cfg in CONFIGS:
    with mlflow.start_run(run_name=f"rf_{cfg['n_estimators']}_{cfg['max_depth']}") as run:
        # MLflow 3.x: name="model" / MLflow 2.x: artifact_path="model"
        mlflow.log_params(cfg)
        model = RandomForestClassifier(**cfg, random_state=42, n_jobs=-1)
        model.fit(X_tr, y_tr)
        pred = model.predict(X_te)
        acc, f1 = accuracy_score(y_te, pred), f1_score(y_te, pred)
        mlflow.log_metric("accuracy", acc)
        mlflow.log_metric("f1", f1)
        mlflow.sklearn.log_model(
            sk_model=model,
            name="model",                          # 2.x에서는 artifact_path="model"
            registered_model_name="churn-model",   # Model Registry 자동 등록
            input_example=X_tr[:3],
        )
        print(f"run={run.info.run_id[:8]} params={cfg} acc={acc:.3f} f1={f1:.3f}")
        if f1 > best_f1:
            best_f1 = f1
            # 방금 등록된 최신 버전 번호 조회
            versions = client.search_model_versions("name='churn-model'")
            best_version = max(int(v.version) for v in versions)

assert best_version is not None
client.set_registered_model_alias("churn-model", "champion", best_version)
client.set_registered_model_alias("churn-model", "latest", best_version)
print(f"@champion = churn-model v{best_version} (f1={best_f1:.3f})")

# 별칭으로 모델 로드 (배포 코드에서 버전 번호를 하드코딩할 필요 없음)
champion = mlflow.sklearn.load_model("models:/churn-model@champion")
print("champion 예측:", champion.predict(X_te[:3]))
```

```powershell
# Tracking Server 실행 (별도 터미널, 실습용 sqlite + 로컬 아티팩트)
mlflow server --host 0.0.0.0 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
# 브라우저: http://localhost:5000
```

> **운영 권장:** `--backend-store-uri postgresql://...`, `--default-artifact-root s3://skala-mlflow-artifacts`로 분리하고, Tracking Server 자체도 ECS/App Runner + ALB HTTPS로 배포합니다. sqlite는 **단일 사용자 실습 전용**입니다.

---

### 3.10 AI 모니터링 3계층 · 재학습 트리거 · 롤백

**개념.**

| 계층 | 감시 항목 | 대표 지표/기법 |
|---|---|---|
| **인프라** | CPU·GPU·메모리·디스크·지연·가용성 | Prometheus node_exporter/DCGM, 요청률, P95 지연, 에러율 |
| **모델/데이터** | 입력 분포 변화(**드리프트**), 성능 하락 | **PSI(Population Stability Index)**, 평균/분산 비교, 정확도·재현율·F1, 혼동행렬 |
| **LLM 특화** | 토큰·비용·지연·품질 피드백 | 토큰/요청,비용/일, TTFT·TPOT, 거부율, 사용자 평점(👍/👎), 인젝션 차단율 |

**PSI 해석 기준**: `PSI < 0.1` 안정 / `0.1~0.2` 경미한 변화(관찰) / `> 0.2` **유의미한 드리프트 → 재학습 검토**.

**재학습 트리거 3종**

1. **주기적**: 매주 월요일 02:00 자동 파이프라인(CI/CD/CT)
2. **드리프트 기반**: 입력 PSI > 0.2 또는 범주형 신규 값 비율 급증
3. **성능 하락 기반**: 최근 7일 F1 < `@champion` 기준 -5%p 또는 LLM 평점 하락

**롤백 전략**: 새 버전 배포 후 지표 악화 시 **이전 Model Registry 버전 URI(`models:/churn-model@previous` 또는 `models:/churn-model/3`)**로 교체해 재배포합니다. 블루/그린 또는 카나리(5% → 50% → 100%)로 리스크를 제한하고, **어댑터/모델 버전을 환경변수 `MODEL_URI`로 주입**해 코드 재배포 없이 즉시 전환하게 설계합니다.

```python
# psi 계산 예시 (범주/구간별 분포 비교)
import numpy as np

def psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    edges = np.unique(np.quantile(expected, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:
        return 0.0
    e_hist, _ = np.histogram(expected, bins=edges)
    a_hist, _ = np.histogram(actual, bins=edges)
    e_pct = np.clip(e_hist / len(expected), 1e-6, None)
    a_pct = np.clip(a_hist / len(actual), 1e-6, None)
    return float(np.sum((a_pct - e_pct) * np.log(a_pct / e_pct)))

print("PSI:", psi(np.random.normal(0, 1, 1000), np.random.normal(0.3, 1, 1000)))
```

**흔한 실수와 해결법**

- *실수:* 정확도만 감시해 클래스 불균형(이탈 20%)에서 "정확도 80%라 괜찮다"고 오판. *해결:* **F1·재현율·PR-AUC**를 함께 기록하고 알림 임계값을 겁니다.
- *실수:* 롤백용 이전 모델 아티팩트를 삭제해 롤백 불가. *해결:* Registry 버전과 아티팩트 보존 정책(최소 최근 3버전)을 명시합니다.

---

### 3.11 Prometheus + Grafana + MLflow 통합 스택 (D80)

**개념.** `prometheus_client`로 FastAPI에 `/metrics`를 노출하면 Prometheus가 `scrape_interval`마다 풀링하고, Grafana가 PromQL로 패널을 그립니다. `docker-compose` 한 파일로 **추론 API + Prometheus + Grafana + MLflow**를 동시에 기동해 로컬 종합 관측 환경을 만듭니다.

**`serving/main.py`에 지표 부착 (D80 최종본, 완결형)**

```python
# -*- coding: utf-8 -*-
"""D80: 추론 API + prometheus_client Counter/Histogram (/metrics)"""
from __future__ import annotations
from contextlib import asynccontextmanager
import os
import time
import numpy as np
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from sentence_transformers import SentenceTransformer

MODEL_ID = os.getenv("EMBEDDING_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
MODEL_URI = os.getenv("MODEL_URI", "models:/churn-model@champion")

REQUESTS = Counter("inference_requests_total", "Total inference requests", ["model_uri", "status"])
LATENCY = Histogram("inference_latency_seconds", "Inference latency in seconds", ["model_uri"],
                    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0))
state: dict = {"model": None, "loaded": False}

@asynccontextmanager
async def lifespan(app: FastAPI):
    state["model"] = SentenceTransformer(MODEL_ID)
    state["loaded"] = True
    yield
    state["model"] = None
    state["loaded"] = False

app = FastAPI(title="SKALA Monitored Inference", lifespan=lifespan)

class PredictRequest(BaseModel):
    texts: list[str] = Field(min_length=1, max_length=32)

@app.get("/health")
def health() -> dict:
    return {"status": "ok" if state["loaded"] else "loading", "model_uri": MODEL_URI,
            "model_loaded": state["loaded"]}

@app.post("/predict")
def predict(req: PredictRequest) -> dict:
    """동기 def: 스레드풀에서 실행해 async 이벤트 루프를 블로킹하지 않습니다."""
    if not state["loaded"] or state["model"] is None:
        REQUESTS.labels(MODEL_URI, "error").inc()
        raise HTTPException(status_code=503, detail="모델이 준비되지 않았습니다.")
    try:
        with LATENCY.labels(MODEL_URI).time():
            vectors = state["model"].encode(req.texts, convert_to_numpy=True, normalize_embeddings=True)
        REQUESTS.labels(MODEL_URI, "success").inc()
        return {"model_uri": MODEL_URI, "dimension": int(vectors.shape[1]),
                "embeddings": vectors.astype(float).tolist()}
    except Exception as exc:
        REQUESTS.labels(MODEL_URI, "error").inc()
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/metrics")
def metrics() -> Response:
    """Prometheus scrape 엔드포인트"""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
```

**`prometheus.yml`**

```yaml
global:
  scrape_interval: 5s
  evaluation_interval: 5s

scrape_configs:
  - job_name: "inference-api"
    metrics_path: "/metrics"
    static_configs:
      - targets: ["inference-api:8000"]
    labels:
      env: "skala-lab"

  - job_name: "mlflow"
    metrics_path: "/metrics"
    static_configs:
      - targets: ["mlflow:5000"]
```

**`grafana/provisioning/datasources/prometheus.yml`**

```yaml
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    editable: true
```

**`grafana/provisioning/dashboards/dashboard.yml`**

```yaml
apiVersion: 1
providers:
  - name: "SKALA MLOps"
    orgId: 1
    folder: "SKALA"
    type: file
    disableDeletion: false
    options:
      path: /etc/grafana/provisioning/dashboards
```

**`grafana/provisioning/dashboards/skala-mlops.json` (요청률·P95·에러율 패널 포함)**

```json
{
  "title": "SKALA Inference & MLOps",
  "uid": "skala-mlops",
  "schemaVersion": 39,
  "version": 1,
  "refresh": "5s",
  "time": {"from": "now-15m", "to": "now"},
  "panels": [
    {
      "id": 1,
      "title": "요청률 (req/s, status별)",
      "type": "timeseries",
      "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0},
      "targets": [{"expr": "sum(rate(inference_requests_total[1m])) by (status)", "legendFormat": "{{status}}"}]
    },
    {
      "id": 2,
      "title": "P95 추론 지연 (초)",
      "type": "timeseries",
      "gridPos": {"h": 8, "w": 12, "x": 12, "y": 0},
      "targets": [{"expr": "histogram_quantile(0.95, sum(rate(inference_latency_seconds_bucket[5m])) by (le, model_uri))", "legendFormat": "P95 {{model_uri}}"}]
    },
    {
      "id": 3,
      "title": "에러율 (%)",
      "type": "stat",
      "gridPos": {"h": 6, "w": 8, "x": 0, "y": 8},
      "targets": [{"expr": "100 * sum(rate(inference_requests_total{status=\"error\"}[5m])) / clamp_min(sum(rate(inference_requests_total[5m])), 0.0001)", "legendFormat": "error %"}]
    },
    {
      "id": 4,
      "title": "P50 / P99 지연 (초)",
      "type": "timeseries",
      "gridPos": {"h": 6, "w": 16, "x": 8, "y": 8},
      "targets": [
        {"expr": "histogram_quantile(0.50, sum(rate(inference_latency_seconds_bucket[5m])) by (le))", "legendFormat": "P50"},
        {"expr": "histogram_quantile(0.99, sum(rate(inference_latency_seconds_bucket[5m])) by (le))", "legendFormat": "P99"}
      ]
    }
  ]
}
```

**`docker-compose.yml` (추론 API + Prometheus + Grafana + MLflow, 전체 내용)**

```yaml
services:
  inference-api:
    build:
      context: ./serving
      dockerfile: Dockerfile
    image: skala/inference-api:local
    container_name: skala-inference-api
    restart: unless-stopped
    environment:
      MODEL_URI: ${MODEL_URI:-models:/churn-model@champion}
      EMBEDDING_MODEL: ${EMBEDDING_MODEL:-sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2}
      MLFLOW_TRACKING_URI: http://mlflow:5000
    ports:
      - "8000:8000"
    networks:
      - mlops-net
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 60s

  prometheus:
    image: prom/prometheus:v3.1.0
    container_name: skala-prometheus
    restart: unless-stopped
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prom-data:/prometheus
    ports:
      - "9090:9090"
    depends_on:
      - inference-api
    networks:
      - mlops-net

  grafana:
    image: grafana/grafana:11.4.0
    container_name: skala-grafana
    restart: unless-stopped
    environment:
      GF_SECURITY_ADMIN_USER: admin
      GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_PASSWORD:-skala-local-only}
      GF_USERS_ALLOW_SIGN_UP: "false"
    volumes:
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - grafana-data:/var/lib/grafana
    ports:
      - "3000:3000"
    depends_on:
      - prometheus
    networks:
      - mlops-net

  mlflow:
    image: ghcr.io/mlflow/mlflow:v2.17.2
    container_name: skala-mlflow
    restart: unless-stopped
    command: >
      mlflow server --host 0.0.0.0 --port 5000
      --backend-store-uri sqlite:////mlflow/mlflow.db
      --default-artifact-root /mlflow/mlartifacts
      --allowed-hosts '*'
    volumes:
      - mlflow-data:/mlflow
    ports:
      - "5000:5000"
    networks:
      - mlops-net

volumes:
  prom-data:
  grafana-data:
  mlflow-data:

networks:
  mlops-net:
    driver: bridge
```

> **참고:** `ghcr.io/mlflow/mlflow:v2.17.2` 이미지에는 `sentence-transformers`가 없습니다. 실습에서 MLflow Tracking은 별도 Python 환경(`pip install mlflow scikit-learn`)에서 `http://localhost:5000`으로 로깅하거나, `serving/Dockerfile`에 `mlflow`를 함께 설치해 추론 서비스에서 로깅하도록 확장할 수 있습니다. `sqlite`는 실습용이며 운영에서는 RDS+S3로 교체합니다.

**PromQL 핵심 쿼리 모음**

| 목적 | PromQL |
|---|---|
| 전체 요청률 | `sum(rate(inference_requests_total[1m]))` |
| 상태별 요청률 | `sum(rate(inference_requests_total[1m])) by (status)` |
| P95 지연 | `histogram_quantile(0.95, sum(rate(inference_latency_seconds_bucket[5m])) by (le, model_uri))` |
| 에러율(%) | `100 * sum(rate(inference_requests_total{status="error"}[5m])) / sum(rate(inference_requests_total[5m]))` |
| 평균 지연 | `sum(rate(inference_latency_seconds_sum[5m])) / sum(rate(inference_latency_seconds_count[5m]))` |
| 모델 버전별 트래픽 | `sum(rate(inference_requests_total[5m])) by (model_uri)` |

**알림 임계값 예시**: P95 > 0.5초 3분 지속, 에러율 > 2% 1분 지속, 요청률 = 0(서버 다운) 2분 지속.

**흔한 실수와 해결법**

- *실수:* `generate_latest()` 대신 `generate_latest(REGISTRY)`를 잘못 임포트하거나 `CONTENT_TYPE_LATEST`를 문자열로 하드코딩. *해결:* `from prometheus_client import generate_latest, CONTENT_TYPE_LATEST`를 그대로 사용합니다.
- *실수:* Histogram 라벨에 `user_id`·프롬프트 원문을 넣어 **라벨 카디널리티 폭발** → Prometheus 메모리 초과. *해결:* 라벨은 `model_uri`, `status`처럼 **낮은 카디널리티**로만 유지합니다.
- *실수:* Grafana가 Prometheus 데이터를 못 읽음. *해결:* datasource URL을 컨테이너 서비스명 `http://prometheus:9090`으로 지정했는지(호스트 `localhost` 아님), `prometheus.yml`의 target이 `inference-api:8000`인지 확인합니다.

---

### 3.12 배포·운영 마감 안전 체크리스트

**개념.** 15~16주차를 통틀어 가장 흔한 사고는 "배포 확인 후 리소스 미정리"와 "키 노출"입니다. 제출 전 아래를 반드시 확인합니다.

```text
[ ] GitHub Secrets에만 키 등록, 코드/커밋/로그에 AWS·OpenAI·HF 토큰 없음
[ ] GitHub Actions 워크플로에 하드코딩된 IP·키·비밀번호 없음 (OIDC 권장)
[ ] EC2·ECR·EIP·EBS·RDS·S3 중 실습용으로 남은 리소스 전부 삭제
[ ] 보안그룹 22/8080 규칙이 특정 IP로 제한됐는지 / 0.0.0.0/0 잔존 없음
[ ] RDS 퍼블릭 접근 비활성화 및 스냅샷 정리
[ ] docker compose down 후에도 남는 볼륨이 의도된 것인지 확인
[ ] Grafana 기본 admin 비밀번호를 로컬용으로만 두고 공개 배포하지 않음
[ ] Budgets 알람 Actual cost 재확인 및 캡처
```

**흔한 실수와 해결법**

- *실수:* Actions 로그에 `docker login` 또는 `curl` 응답으로 ECR 토큰이 출력됨. *해결:* `aws-actions/amazon-ecr-login@v2`의 출력을 마스킹하고 `set -x`를 끕니다.
- *실수:* ECR 리포지토리를 삭제하지 않아 이미지 저장 비용이 소액 이어짐. *해결:* `aws ecr delete-repository --force --repository-name skala-ai --region ap-northeast-2`로 정리합니다.

---

## 4. 실습 가이드 (단계별 따라하기)

### 실습 1: ECR + GitHub Actions 자동 배포와 정리 (D76, 4시간)

**목표:** ECR 리포지토리를 만들고, `main` 푸시 시 빌드→ECR 푸시→EC2 배포→헬스체크가 자동 실행되는 파이프라인을 구현한 뒤 리소스를 정리합니다.

**준비물:** 15주차에서 정리하지 않고 남겨둔 실습용 EC2 1대(또는 새로 `t3.micro` 생성), GitHub 저장소, AWS CLI, Budgets 알람 활성 확인.

**1단계 — ECR 리포지토리 생성**

```powershell
aws ecr create-repository --repository-name skala-ai --region ap-northeast-2
aws ecr describe-repositories --region ap-northeast-2 --query "repositories[].repositoryUri"
```

**2단계 — GitHub Secrets 등록**: `Settings → Secrets and variables → Actions → New repository secret`에 `AWS_DEPLOY_ROLE_ARN`(OIDC Role) 또는 `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY`, `ECR_REGISTRY`(예: `123456789012.dkr.ecr.ap-northeast-2.amazonaws.com`), `EC2_HOST`, `EC2_SSH_KEY`(`.pem` 전체 내용) 등록. **코드에는 절대 입력하지 않습니다.**

**3단계 — OIDC Role 구성(권장)**: IAM → Identity providers → **Add provider → OpenID Connect**, Provider URL `https://token.actions.githubusercontent.com`, Audience `sts.amazonaws.com` → Role `skala-github-deploy` 생성 → 신뢰 정책에 `repo:<본인>/<저장소>:ref:refs/heads/main` 조건 지정 → `AmazonEC2ContainerRegistryPowerUser` 연결.

**4단계 — 워크플로 작성**: 3.2절 YAML을 `.github/workflows/deploy.yml`에 저장(`./serving` 경로는 실제 Dockerfile 위치로 조정), `workflow_dispatch`로 수동 실행 가능하게 구성합니다.

**5단계 — 실행 및 헬스체크**: GitHub → Actions → `CI / Deploy` → `Run workflow` → 로그에서 `docker push` 성공, EC2 `curl -fsS http://localhost:8080/health`의 `{"status":"ok"}` 확인 → 로컬에서 `http://<EC2_IP>:8080/health` 접속 확인.

**6단계 — 정리 체크리스트 실행**: 3.12절 전 항목 수행 → `aws ec2 terminate-instances --instance-ids i-... --region ap-northeast-2` → 미사용 EIP Release → `aws ecr delete-repository --force --repository-name skala-ai --region ap-northeast-2` → Budgets `Actual cost` 캡처.

**검증 방법(기대 출력)**: Actions 초록색 체크, ECR에 이미지 태그 존재, `/health` 200, 정리 후 EC2/ECR 목록 비어 있음.

**막힐 때 체크리스트**: ① OIDC 신뢰 정책의 `repo:` 문자열 오타 ② `permissions: id-token: write` 누락 ③ EC2 SG 22번이 GitHub 러너 IP 허용인지 ④ `appleboy/ssh-action`의 키에 `\n`이 실제 개행으로 들어갔는지 ⑤ ECR 로그인 레지스트리 URI 리전 일치.

**비용 주의**: GitHub Actions 퍼블릭 저장소 무료/프라이빗 포함 무료 한도 확인, EC2·ECR·EIP·EBS는 **즉시 정리**합니다.

---

### 실습 2: FastAPI 임베딩 추론 API + 동시 요청 벤치마크 (D77, 4시간)

**목표:** `lifespan`으로 모델 1회 로드, Pydantic 검증, `/health`·`/predict`, Swagger `/docs`, 동시 요청 지연 측정을 완성합니다.

**준비물:** Python 3.11, `pip install -r serving/requirements.txt` (모델 최초 다운로드 ~470MB).

**1단계 — 코드 저장**: 3.4절 `main.py`와 `requirements.txt`를 `serving/`에 저장합니다.

**2단계 — 실행**

```powershell
cd serving
.\.venv\Scripts\Activate.ps1
uvicorn main:app --host 0.0.0.0 --port 8000
```

로그에 `[startup] model loaded:`가 **한 번만** 출력되는지 확인합니다.

**3단계 — Swagger `/docs` 테스트**: `http://localhost:8000/docs` → `/health` 실행(`model_loaded: true`) → `/predict`에 `{"texts": ["환불 규정이 궁금합니다", "배송 조회"]}` 입력 → 768차원 배열 응답 확인. 빈 배열 `{"texts": []}` 입력 시 **422 Validation Error**가 나는지도 확인합니다.

**4단계 — curl/PowerShell 호출**

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -ContentType "application/json" -Body '{"texts":["SKALA 테스트"]}'
```

**5단계 — 벤치마크 실행**: 3.5절 `benchmark.py` 실행 → `avg`, `p50`, `p95`, `max` 기록.

**6단계 — 블로킹 비교(선택)**: 3.5절 `/bad`를 추가하고 동시 요청 시 P95가 급증하는 것을 관찰한 뒤, `def`/`asyncio.to_thread`로 개선해 차이를 표로 정리합니다.

**검증 방법(기대 출력)**: `/health` 200 & `model_loaded: true`, `/predict` 200 & `dimension: 768`, `benchmark`의 p95 수치 기록, 잘못된 입력 422.

**막힐 때 체크리스트**: ① `lifespan`을 `FastAPI(..., lifespan=lifespan)`에 전달했는지 ② `sentence-transformers` 최초 모델 다운로드 중 타임아웃 → 재실행 ③ `--reload` 사용 시 워커 재시작으로 모델 재로드됨(벤치마크 시 `--reload` 제거) ④ `pydantic` v2 `Field(min_length=...)` 문법 확인.

---

### 실습 3: Ollama OpenAI 호환 서빙 + Spring Boot SSE + 지연 측정 (D78, 4시간)

**목표:** 로컬 Ollama로 LLM을 띄우고 OpenAI 클라이언트 스트리밍·TTFT 측정·Spring Boot `WebClient` SSE 호출을 확인합니다.

**준비물:** Ollama 설치(Windows <https://ollama.com/download> 또는 WSL2/Linux `curl -fsSL https://ollama.com/install.sh | sh`), 최소 8GB RAM(1.5B 모델 기준).

**1단계 — 설치 및 모델 다운로드**

```powershell
ollama --version
ollama serve                       # 별도 터미널 (Windows 설치 시 백그라운드 자동 실행)
ollama pull qwen2.5:1.5b           # 약 1GB, 외부망 불가 시 3.7절 대체 안내 적용
ollama list
```

**2단계 — 대화 테스트 & OpenAI 호환 확인**

```powershell
ollama run qwen2.5:1.5b "SKALA AI 과정을 한 문장으로 소개해 주세요"
Invoke-RestMethod http://localhost:11434/v1/models
```

**3단계 — TTFT/처리량 측정**: 3.6절 `ollama_client.py` 실행 → `TTFT`, `총지연`, `청크≈`, `처리량` 출력 저장.

**4단계 — LangChain/Ollama 연동(선택)**

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(base_url="http://localhost:11434/v1", api_key="ollama",
                 model="qwen2.5:1.5b", temperature=0)
print(llm.invoke("환불 규정 요약해 줘").content)
```

**5단계 — Spring Boot `WebClient` SSE**: 3.7절 `LlmStreamClient.java`를 프로젝트에 추가하고 컨트롤러에서 `Flux<String>`을 `text/event-stream`으로 반환 → `curl -N http://localhost:8080/api/stream?q=...`로 실시간 토큰 수신 확인.

**6단계 — 리뷰**: TTFT·TPOT·VRAM 근사치를 표로 정리하고, vLLM Continuous Batching이 동시 요청 처리량에 미치는 영향(이론)을 Ollama 단일 요청 결과와 비교 논의합니다.

**검증 방법(기대 출력)**: `ollama list`에 모델, `/v1/models` 200, 스트리밍 청크 실시간 출력, TTFT 수치 기록.

**막힐 때 체크리스트**: ① `Connection refused:11434` → `ollama serve` 실행 여부 ② OpenAI SDK `api_key` 누락 → `"ollama"` 임의값 ③ `stream=True` 빈 choice 가드 ④ Windows 방화벽/WSL2 포트 바인딩 ⑤ Spring `WebFlux` 의존성(`spring-boot-starter-webflux`) 추가 여부.

**비용 주의**: 로컬 Ollama는 API 비용 0원(전기료·로컬 GPU만 사용). Colab vLLM 대체 시 세션 종료를 잊지 않습니다.

---

### 실습 4: MLflow + Prometheus + Grafana 종합 MLOps (D79~D80, 8시간)

**목표:** MLflow Tracking Server에 5회 실험을 기록하고 `@champion` alias를 지정한 뒤, docker-compose로 추론 API+Prometheus+Grafana+MLflow를 기동해 부하 지표 관찰과 모델 롤백을 시연합니다.

**준비물:** Docker Desktop, Python 3.11(`pip install mlflow scikit-learn pandas matplotlib`), `mlops/` 폴더.

**1단계 — MLflow 서버 기동**: `mlflow server --host 0.0.0.0 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts` → `http://localhost:5000` 접속.

**2단계 — 5회 실험·Registry 등록**: 3.9절 `mlflow_experiments.py` 실행 → UI에서 `skala-churn` 실험 5건, `churn-model` v1~v5, `@champion` alias 확인 → `models:/churn-model@champion` 로드 성공 확인.

**3단계 — 통합 스택 파일 작성**: 3.11절 `serving/main.py`(지표 부착), `serving/Dockerfile`(3.5절), `prometheus.yml`, `grafana/provisioning/...`, `docker-compose.yml`을 `mlops/`에 저장합니다.

**4단계 — 기동**

```powershell
cd mlops
docker compose up -d --build
docker compose ps
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:9090/-/healthy
Invoke-RestMethod http://localhost:5000/health
```

**5단계 — Grafana 대시보드 확인**: `http://localhost:3000`(admin / `GRAFANA_PASSWORD`) → Dashboards → `SKALA` → 「SKALA Inference & MLOps」에서 4개 패널이 로드되는지 확인(데이터 없으면 1~2분 대기).

**6단계 — 부하 발생 & 지표 변화 관찰**: 별도 터미널에서 반복 호출 후 Grafana 패널의 요청률·P95·에러율 변화를 확인합니다.

```powershell
1..10 | ForEach-Object {
  Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -ContentType "application/json" -Body '{"texts":["부하 테스트 문장"]}'
}
Invoke-RestMethod http://localhost:8000/metrics | Select-String "inference_"
```

**7단계 — 롤백 시연**: `MODEL_URI=models:/churn-model@champion`으로 기동된 상태에서, Registry의 **이전 버전(예: v3)**을 새 alias `@rollback_candidate`로 지정하거나 `MODEL_URI=models:/churn-model/3`으로 입력해 `docker compose up -d --force-recreate inference-api` → `/health`의 `model_uri`가 이전 버전으로 바뀌고 Grafana의 `model_uri` 라벨이 전환되는 것을 캡처합니다.

```python
from mlflow.tracking import MlflowClient
client = MlflowClient(tracking_uri="http://localhost:5000")
client.set_registered_model_alias("churn-model", "champion", "3")   # v3으로 롤백
```

**8단계 — 정리**: `docker compose down`(볼륨 유지) 또는 `docker compose down -v`(완전 초기화), 로컬 MLflow 프로세스 종료.

**검증 방법(기대 출력)**: MLflow UI 실험 5건 + `@champion`, Prometheus `/metrics`에 `inference_requests_total`/`inference_latency_seconds_bucket`, Grafana P95 패널 값 표시, 롤백 전/후 `model_uri` 캡처.

**막힐 때 체크리스트**: ① `mlflow` 이미지가 `ghcr.io/mlflow/mlflow` 접근 실패 → 로컬 `pip install mlflow`로 서버 실행 후 Compose에서 `inference-api`만 띄움 ② Prometheus target `DOWN` → 서비스명 `inference-api:8000` 오타/healthcheck 완료 전 접근 ③ Grafana 빈 패널 → datasource URL `http://prometheus:9090` 확인 ④ `docker compose up --force-recreate`로 환경변수 변경 반영 ⑤ 포트 충돌(실습 2의 로컬 8000 uvicorn 종료).

**비용 주의**: 전부 로컬 Docker이므로 AWS 비용 0원. 클라우드로 옮길 때는 RDS+S3+ECS Fargate 비용과 Budgets 알람을 다시 설정합니다.

---

## 5. 미니 프로젝트 / 종합 과제

### 과제명: 「자동 배포되는 모니터링형 AI 추론 서비스」

**목표:** GitHub Actions로 ECR→EC2(또는 App Runner) 자동 배포가 되는 추론 API를 만들고, MLflow Registry로 모델 버전을 관리하며, Prometheus/Grafana로 실시간 성능을 관측·롤백하는 운영 체계를 제출합니다.

**필수 요구사항 (5개)**

1. GitHub Actions YAML(`.github/workflows/deploy.yml`)로 `build → ECR push → 배포 → /health 확인`을 자동화하고, **모든 민감정보를 GitHub Secrets/OIDC로만** 참조할 것.
2. FastAPI 추론 서버가 `lifespan`으로 모델을 1회 로드하고 Pydantic 요청/응답 스키마, `/health`, `/predict`, `/metrics`를 제공할 것.
3. Ollama(또는 Colab vLLM) OpenAI 호환 엔드포인트를 호출해 **TTFT·총지연**을 측정한 로그와, Spring Boot `WebClient` SSE 스트리밍 예제 코드를 제출할 것.
4. MLflow Tracking Server에 **5회 이상 실험**을 기록하고 `registered_model_name="churn-model"`로 Registry 등록 후 `set_registered_model_alias`로 `@champion`을 지정·로드할 것.
5. `docker compose`로 추론 API + Prometheus + Grafana + MLflow를 기동하고, **요청률·P95 지연·에러율 PromQL 대시보드**와 이전 버전으로의 **롤백 시연 캡처**를 제출할 것.

**도전 요구사항 (2개)**

1. 입력 데이터 PSI를 계산하는 모니터링 엔드포인트(`/drift`)를 추가하고 `PSI > 0.2` 시 재학습 알림 로그를 남길 것.
2. ECS Fargate 또는 App Runner에 동일 컨테이너를 배포하고 ALB/HTTPS + RDS(퍼블릭 차단) + Secrets Manager로 운영 구성 확장안을 아키텍처 다이어그램으로 제출할 것(실습 후 전 리소스 삭제 전제).

**제출물**

- GitHub 저장소 주소(`.env`, `*.pem`, `mlflow.db`, `mlartifacts` 제외)
- `README.md`: GitHub Secrets 항목표, 배포 명령, `docker compose up -d --build`, PromQL 쿼리표, 롤백 절차, **AWS 리소스 정리 체크리스트**
- 캡처: Actions 성공 로그, `/docs`·`/metrics`, Ollama TTFT 로그, MLflow UI(5실험+alias), Grafana 대시보드, 롤백 전/후, 정리 완료 화면
- **제출 기한:** D80 오후 리뷰 종료 후 24시간 이내

**평가표 (100점)**

| 항목 | 배점 | 채점 기준 |
|---|---|---|
| 클라우드 CI/CD 파이프라인 | 20 | Actions YAML 완결성, Secrets/OIDC 보안, 헬스체크, 정리 |
| 추론 API 구현 | 20 | `lifespan`, Pydantic, `/health`·`/predict`, 블로킹 회피 |
| LLM 서빙·성능 측정 | 15 | Ollama/vLLM 호환 호출, TTFT·지연 로그, SSE 예제 |
| MLflow 실험·Registry | 20 | 5회 이상 파라미터/지표/모델 로깅, `@champion`, 로드 확인 |
| Prometheus/Grafana·롤백 | 20 | `/metrics`, 통합 Compose, PromQL 3종, 롤백 시연 |
| 문서화·비용 안전 | 5 | README 재현성, 키 비노출, 리소스 정리 증빙 |

**참고용 핵심 뼈대 코드 (환경변수 기반 모델 전환)**

```python
# serving/config.py — 코드 수정 없이 MODEL_URI만 바꿔 롤백/승격
import os
MODEL_URI = os.getenv("MODEL_URI", "models:/churn-model@champion")
# 배포: MODEL_URI=models:/churn-model@champion (현재)
# 롤백: MODEL_URI=models:/churn-model/3         (이전 버전)
# 승격: MLflowClient.set_registered_model_alias("churn-model", "champion", "4")
```

---

## 6. 복습 퀴즈 (10문항)

**Q1.** AWS에서 컨테이너 이미지를 저장·관리하고 ECS Fargate/App Runner가 pull해 오는 서비스는?
- ① S3 ② ECR ③ EBS ④ RDS

<details><summary>정답 및 해설 보기</summary>

**정답: ② ECR(Elastic Container Registry)**
Docker 이미지용 프라이빗 레지스트리입니다. GitHub Actions에서 `amazon-ecr-login` 후 `docker push`, 배포 대상(EC2/Fargate/App Runner)에서 `docker pull`하는 허브 역할을 합니다. S3는 객체 저장소로 이미지 레지스트리 프로토콜을 제공하지 않습니다.

</details>

**Q2.** GitHub Actions 워크플로에서 AWS 자격증명을 다루는 가장 안전한 방법은?
- ① YAML에 Access Key 직접 기재
- ② README에 키 공유
- ③ GitHub Secrets 또는 OIDC Role 가정(`role-to-assume`, `permissions: id-token: write`)
- ④ EC2에 키 파일을 공개 업로드

<details><summary>정답 및 해설 보기</summary>

**정답: ③**
OIDC를 쓰면 **장기 Access Key를 아예 발급하지 않고** GitHub 러너가 신뢰 정책에 맞는 AWS Role을 일시적으로 가정합니다. 불가피하게 키를 쓸 경우에도 반드시 GitHub Secrets에 등록하고 `${{ secrets.* }}`로만 참조합니다.

</details>

**Q3.** FastAPI에서 모델을 시작 시 한 번만 로드하려면 어떤 기능을 쓰는가? (구버전 `on_event` 대신 최신 권장)
- ① `@app.startup_model()`
- ② `FastAPI(..., lifespan=lifespan)` + `@asynccontextmanager`
- ③ 전역 변수에 매 요청 로드
- ④ `uvicorn --preload-model`

<details><summary>정답 및 해설 보기</summary>

**정답: ②**
`@asynccontextmanager`로 정의한 `lifespan`을 `FastAPI(lifespan=lifespan)`에 전달하면, 앱 시작 시 `yield` 앞 코드가 1회 실행되고 종료 시 `yield` 뒤 코드로 자원을 정리합니다. `@app.on_event("startup")`은 deprecated되었습니다.

</details>

**Q4.** (코드 오류 찾기) 아래 FastAPI 코드의 성능 문제를 지적하세요.

```python
@app.post("/generate")
async def generate(req: Req):
    return model.generate(**req.dict())    # GPU/CPU 동기 연산, 수 초 소요
```

<details><summary>정답 및 해설 보기</summary>

**정답:** `async def` 안에서 무거운 **동기 블로킹 연산**을 직접 호출해 이벤트 루프 전체가 멈춥니다. 다른 사용자의 요청·`/health`까지 대기하게 됩니다.
해결: ① `def generate(req: Req):`로 선언해 FastAPI가 스레드풀로 오프로드하거나, ② `await asyncio.to_thread(model.generate, ...)`를 쓰거나, ③ vLLM/Triton 등 전용 추론 워커로 분리합니다.

</details>

**Q5.** (단답형) vLLM의 두 핵심 최적화 기법 이름과 각각이 해결하는 문제를 쓰세요.

<details><summary>정답 및 해설 보기</summary>

**정답:** **PagedAttention**(KV 캐시를 페이지 단위로 관리해 예약 낭비를 줄이고 메모리 효율을 높임)과 **Continuous Batching**(토큰 단위로 완료된 요청을 즉시 교체해 GPU 유휴 시간을 없애고 처리량을 높임).

</details>

**Q6.** 7B 모델을 fp16으로 서빙할 때 가중치 VRAM 근사치와, T4(16GB)에서 OOM을 피하려면 어떻게 해야 하나요?
- ① 약 3.5GB → 그대로 충분
- ② 약 14GB → KV캐시/오버헤드 때문에 T4에서는 4bit(≈3.5GB) 양자화 또는 더 큰 GPU 필요
- ③ 약 28GB → 불가능
- ④ VRAM과 모델 크기는 무관

<details><summary>정답 및 해설 보기</summary>

**정답: ②**
`7B × 2bytes = 14GB`이며 여기에 **KV 캐시와 프레임워크 오버헤드(1~2GB+)**가 추가돼 T4 16GB에서는 쉽게 OOM이 납니다. 4bit(≈3.5GB) 양자화·짧은 컨텍스트·작은 배치로 줄이거나 A100 등으로 올립니다.

</details>

**Q7.** 최신 MLflow(2.x 후반/3.x)에서 모델을 별칭으로 로드하는 올바른 URI는?
- ① `models:/churn-model/Production`
- ② `models:/churn-model@champion`
- ③ `s3://churn-model@champion`
- ④ `mlflow://churn-model/v1`

<details><summary>정답 및 해설 보기</summary>

**정답: ②**
`MlflowClient.set_registered_model_alias("churn-model", "champion", version)`으로 별칭을 지정하고 `models:/churn-model@champion`으로 로드합니다. 구버전 Stage(`Staging`/`Production`) 방식은 deprecated 방향이며, alias가 버전 관리의 최신 표준입니다.

</details>

**Q8.** Prometheus에서 P95 추론 지연을 구하는 PromQL로 올바른 것은?
- ① `avg(inference_latency_seconds)`
- ② `histogram_quantile(0.95, sum(rate(inference_latency_seconds_bucket[5m])) by (le, model_uri))`
- ③ `rate(inference_requests_total[1m]) * 0.95`
- ④ `sum(inference_latency_seconds_count) / 95`

<details><summary>정답 및 해설 보기</summary>

**정답: ②**
Histogram의 누적 버킷(`_bucket`)에 대해 `rate`를 구하고 `le` 라벨로 합산한 뒤 `histogram_quantile(0.95, ...)`로 분위수를 추정합니다. `model_uri` 등으로 그룹화하면 모델 버전별 P95를 비교할 수 있습니다.

</details>

**Q9.** (상황 판단) 새 모델 v5 배포 후 에러율이 5%로 치솟았습니다. 가장 먼저 취해야 할 조치는?
- ① 데이터가 더 쌓일 때까지 1주일 대기
- ② Registry의 이전 안정 버전(예: v3) alias를 `@champion`으로 되돌리거나 `MODEL_URI=models:/churn-model/3`으로 롤백 후 원인 분석
- ③ Grafana 알림을 끄기
- ④ Prometheus를 재시작

<details><summary>정답 및 해설 보기</summary>

**정답: ②**
운영 중 성능·에러율 악화 시 **복구(롤백)가 먼저**, 원인 분석은 그 다음입니다. 이때를 대비해 Registry에 이전 버전 아티팩트를 보존하고, `MODEL_URI` 같은 설정으로 코드 재배포 없이 즉시 전환할 수 있게 설계해야 합니다.

</details>

**Q10.** 모델 입력 분포의 드리프트를 정량적으로 감지할 때 주로 쓰는 지표와 "재학습 검토" 임계값은?
- ① BLEU / 0.95 이상
- ② PSI / 0.2 초과
- ③ 정확도 / 1.0
- ④ TTFT / 2초 초과

<details><summary>정답 및 해설 보기</summary>

**정답: ②**
**PSI(Population Stability Index)**는 기준 분포 대비 현재 입력 분포의 변화량입니다. 일반적으로 `<0.1` 안정, `0.1~0.2` 관찰, **`>0.2` 유의미한 드리프트**로 보고 재학습 트리거로 활용합니다. 정확도·F1 하락은 성능 기반 트리거로 별도 감시합니다.

</details>

---

## 7. 다음 주 예고 및 추천 자료

**다음 주 연결 포인트 (17주차: 프로젝트 기획과 설계 착수, 40h / 프로젝트 영역 160시간의 시작)**

- 지금까지 16주간 익힌 **SW 기초 → 데이터·ML → 생성형 AI → 고도화(Agent·MCP·LoRA) → 배포·운영(컨테이너·클라우드·서빙·MLOps)** 전 스택을 종합해, 17주차부터 4주간 **팀별 생성형 AI 서비스**를 기획·설계·개발·배포·발표합니다.
- 17주차에서는 문제 정의서·요구사항·성공 지표(KPI), 사용자 여정, 아키텍처(Frontend/Backend/RAG or Agent/MCP/DB/서빙), API·DB 설계서, 보안·비용 계획을 확정합니다. **이번 주의 GitHub Actions·Docker Compose·MLflow·모니터링 패턴을 그대로 재사용**하면 개발 후반부 리스크가 크게 줄어듭니다.
- 특히 프로젝트 제출 시에는 **API 키 비노출, DB 퍼블릭 접근 금지, Budgets 알람, 실습 종료 후 리소스 정리**가 평가의 필수 안전 항목으로 이어집니다.

**추천 공식 자료**

1. MLflow 공식 문서 (Tracking · Model Registry · Aliases) — <https://mlflow.org/docs/latest/>
2. Prometheus 공식 문서 (PromQL 기초) — <https://prometheus.io/docs/prometheus/latest/querying/basics/>
3. vLLM 공식 문서 — <https://docs.vllm.ai>
4. FastAPI 공식 문서 (Lifespan · benchmarking) — <https://fastapi.tiangolo.com>
5. GitHub Actions 공식 문서 / AWS ECR·ECS 문서 — <https://docs.github.com/actions> · <https://aws.amazon.com>

**상대 링크**

- 이전 주차: [15주차: 컨테이너와 클라우드 1](./15주차_컨테이너와_클라우드_1.md)
- 다음 주차: [17주차: 프로젝트 기획과 설계 착수](./17주차_프로젝트_기획과_설계_착수.md)
- [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)
