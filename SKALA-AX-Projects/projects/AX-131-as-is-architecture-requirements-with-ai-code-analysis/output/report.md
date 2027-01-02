# AX-131 현행 아키텍처 요구사항(AI 코드분석) 리포트

- 시스템: 레거시 주문 플랫폼(As-Is)
- 위험도: **HIGH**
- 요약: 레거시 주문 플랫폼(As-Is) As-Is 분석: 모듈 8개, 의존 18건, 이슈 6건(HIGH 2), 도출 요구사항 7건 (위험 HIGH).

## 레이어 구성

- **application**: OrderService
- **batch**: BatchJob
- **crosscutting**: AuthUtil
- **data**: OrderRepository
- **integration**: InventoryClient, NotificationClient, PaymentClient
- **presentation**: OrderController

## 모듈 메트릭

| 모듈 | 레이어 | LOC | Fan-in | Fan-out | API | Tables |
|---|---|---:|---:|---:|---:|---:|
| OrderService | application | 860 | 1 | 4 | 0 | 0 |
| OrderRepository | data | 310 | 2 | 2 | 0 | 2 |
| OrderController | presentation | 420 | 0 | 3 | 2 | 0 |
| PaymentClient | integration | 150 | 1 | 2 | 0 | 0 |
| InventoryClient | integration | 120 | 1 | 2 | 0 | 0 |
| NotificationClient | integration | 95 | 1 | 2 | 0 | 0 |
| BatchJob | batch | 200 | 0 | 2 | 0 | 1 |
| AuthUtil | crosscutting | 60 | 1 | 1 | 0 | 0 |

## 발견 이슈

| 심각도 | 모듈 | 유형 | 상세 | 요구사항 |
|---|---|---|---|---|
| MED | OrderController | 코드스멜 | god_class_hint | 리팩터링 요구사항화 |
| HIGH | OrderService | 대형 모듈 | LOC 860 (>=500). 책임 분리 필요. | 모듈 분해/책임 경계 명세 |
| HIGH | OrderService | 높은 결합도 | 의존성 4개. 변경 파급 위험. | 인터페이스/포트 분리 |
| MED | OrderService | 코드스멜 | high_coupling | 리팩터링 요구사항화 |
| MED | OrderService | 코드스멜 | long_method_hint | 리팩터링 요구사항화 |
| MED | OrderRepository,BatchJob | 공유 테이블 결합 | 테이블 ORDERS 공동 접근(OrderRepository, BatchJob) | 소유권/접근 경계 명세 |

## 도출 요구사항

| ID | 영역 | 우선순위 | 요구사항 | 근거 |
|---|---|---|---|---|
| AR-01 | 계층 구조 | HIGH | 프레젠테이션/애플리케이션/데이터/연동 계층 의존 방향을 단방향으로 강제한다. | 현행 레이어: application, batch, crosscutting, data, integration, presentation |
| AR-02 | 외부 연동 | HIGH | 외부 시스템 호출은 integration 어댑터로 격리하고 타임아웃/재시도/서킷브레이커를 명세한다. | 외부 연동 결합 및 장애 전파 방지 |
| AR-03 | 데이터 소유권 | HIGH | 테이블 소유 모듈을 단일화하고 타 모듈은 API/도메인 서비스로만 접근한다. | 공유 테이블 결합 제거 |
| AR-04 | 의존성 관리 | HIGH | OrderService의 외부 의존을 포트/인터페이스로 추상화하고 의존성 개수를 제한한다. | 고결합 모듈 발견 |
| AR-05 | 모듈 분해 | MED | 500 LOC 이상 모듈을 유스케이스 단위로 분해하고 단일 책임을 명세한다. | 대형 모듈 발견 |
| AR-06 | 테스트 용이성 | MED | 핵심 유스케이스에 대해 계약 테스트/단위 테스트 기준(커버리지·경계조건)을 명세한다. | 회귀 방지 |
| AR-07 | 관측성 | MED | 서비스 간 호출에 상관관계 ID, 구조화 로그, 핵심 지표(지연/에러율)를 표준화한다. | 통합/운영 가시성 |
