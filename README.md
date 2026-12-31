# 나만의 교육 프로그램 초안: 임베디드·반도체 × AI

> 작성일 2026-12-31 · SKALA 교과 구성을 참고한 초안입니다. 2장부터는 확정안이 아닌 제안입니다.

## 1. 벤치마킹: SKALA 요약

| 항목 | 내용 (2026년 4기 기준) |
|---|---|
| 운영 | SK AX, 채용연계형 |
| 목표 인력 | AI 서비스 애플리케이션 개발자 |
| 대상 | 만 19~34세 대학(원) 졸업(예정)자, 전공 무관 |
| 기간 | 약 5개월, 평일 09~18시, 오프라인 |
| 강사 | SK 현직 전문가 |
| 프로젝트 | SK 현업 과제 기반 팀 프로젝트, 현직자 멘토링 |

### SKALA에서 무엇을 가르치나
공개 자료와 교육생 실습 기록을 묶은 것으로, 공식 시간표는 아닙니다.

| 영역 | 주요 내용 |
|---|---|
| SW 기초 | Git, HTML/CSS/JavaScript, Vue, Java, Spring Boot, REST API, SQL |
| 데이터·ML | Python, 기초통계, 데이터 분석, 머신러닝·딥러닝 |
| 생성형 AI | LLM·Transformer, LangChain, RAG, Vector DB, Spring AI |
| 고도화 | Tool Calling, Agent, MCP, LoRA 파인튜닝 |
| 배포·운영 | 컨테이너, 클라우드, 모델 서빙, MLOps |
| 프로젝트 | 생성형 AI 서비스 기획·설계·개발 |

출처: [SK AX 소개글](https://www.skax.co.kr/case-study/story/3384), [4기 모집 사이트](https://2026skala.co.kr/), 교육생 저장소 [1](https://github.com/Chaehyunli/SKALA)·[2](https://github.com/RohEunSeo/SKALA-4th)

## 2. 차별화 방향 (제안)

- **SKALA:** 웹 백엔드 + 생성형 AI + 클라우드
- **우리 과정:** 임베디드·FPGA + 온디바이스 AI + Agent
- **목표 인력:** AI 모델을 실제 하드웨어에 올리고 현장에서 운영할 수 있는 개발자

## 3. 무엇을 가르치나 (제안: 20주, 800시간)

| 모듈 | 영역 | 주요 내용 | 주 | 시간 | 산출물 |
|---|---|---|---|---|---|
| M1 | SW 기초 | C/C++, Python, Linux, Git | 3 | 120 | 장치 제어 CLI 도구 |
| M2 | 디지털 설계·FPGA | Verilog, 타이밍 제약, Vivado, HLS | 3 | 120 | UART·가속기 IP |
| M3 | MCU·임베디드 OS | STM32, FreeRTOS, Embedded Linux | 3 | 120 | 센서 수집 장치 |
| M4 | 데이터·ML/DL | 기초통계, 전처리, CNN, 모델 평가 | 2 | 80 | MNIST 학습 모델 |
| M5 | 온디바이스 AI | Int8 양자화, TFLite Micro, NPU, FPGA 추론 | 3 | 120 | MCU/FPGA 추론 데모 |
| M6 | 생성형 AI·Agent | LLM, RAG, Tool Calling, MCP | 2 | 80 | 장비 진단 Agent |
| M7 | 배포·운영 | 컨테이너, OTA, 로깅, 모니터링 | 1 | 40 | 원격 배포 파이프라인 |
| M8 | 팀 프로젝트 | 현장 과제 기획·설계·구현·발표 | 3 | 120 | 시제품, 포트폴리오 |
| **합계** | | | **20** | **800** | |

### 실습 장비 후보
- MCU: NUCLEO-F411RE, NUCLEO-N657X0-Q(NPU 내장)
- FPGA: Basys3, Zybo Z7-20, Kria KV260
- Edge AI: Jetson

### 과정을 잇는 대표 실습
MNIST 하나를 `PC 학습 → Int8 양자화 → STM32 추론 → FPGA 가속` 순서로 옮기며 속도, 메모리, 정확도를 비교합니다.

## 4. 다음에 정할 것

- [ ] 교육 대상: 취업준비생, 재직자, 대학생
- [ ] 운영 형태: 장기 과정(800시간), 단기 모듈(3~5일)
- [ ] 수요처: 훈련기관, 기업 연수, 대학
- [ ] 협력 기업과 프로젝트 과제
- [ ] 장비 수량과 예산
- [ ] 과정명
