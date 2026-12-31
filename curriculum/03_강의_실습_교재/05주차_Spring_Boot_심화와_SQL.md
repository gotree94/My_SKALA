# 5주차: Spring Boot 심화와 SQL

> **소속 영역:** SW 기초 (200시간) | **주차 시간:** 40h (5일 × 8h)
> **과목별 배분:** Spring Boot·REST API 16h + SQL 24h = **40h**
> **기준 기술 스택:** Java 17 · Spring Boot 3.x · Maven · Spring Data JPA · Spring Security 6 · PostgreSQL 16 · springdoc OpenAPI · jjwt 0.12.x
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)

---

## 1. 학습 개요

이번 주는 4주차에 완성한 쇼핑몰 REST API를 **운영 가능한 수준으로 끌어올리고**, 그 데이터를 저장·분석할 **관계형 데이터베이스 역량**을 함께 익히는 주간입니다. 백엔드 개발자는 API를 만들는 데서 멈추지 않고, 잘못된 입력을 막고, 인증·인가로 자산을 보호하며, 쿼리가 0.1초에서 5초로 느려지는 원인을 실행계획으로 설명할 수 있어야 합니다. 5주차의 두 과목은 "서비스의 입구(Spring)"와 "서비스의 저장소(SQL)"로 맞물려 하나의 완성된 흐름을 만듭니다.

**학습 목표**

1. Bean Validation으로 요청 DTO를 선언적으로 검증하고, `@RestControllerAdvice`로 모든 에러를 하나의 `ErrorResponse` 형식으로 표준화할 수 있습니다.
2. `@Slf4j` 로깅과 JUnit 5 단위/통합 테스트를 작성해 검증 실패·예외 처리 동작을 자동으로 확인할 수 있습니다.
3. Spring Security 6의 필터 체인 구조를 이해하고, jjwt 0.12.x 기반 JWT 로그인·회원가입·권한별 접근 제어 및 CORS·profile 분리·Swagger UI 연동을 구현할 수 있습니다.
4. RDBMS 정규화와 ERD를 읽고, PostgreSQL에 고객·상품·주문·주문상세 스키마를 DDL로 설계하고 충분한 샘플 데이터로 DML을 수행할 수 있습니다.
5. 4종의 JOIN, 집계·GROUP BY·HAVING, 서브쿼리, CTE를 활용해 고객별 주문금액·월별 매출·인기 상품 Top N·재구매율 같은 실무 분석 쿼리를 작성할 수 있습니다.
6. B-Tree/복합/커버링 인덱스와 `EXPLAIN ANALYZE`를 읽어 10만 건 이상 데이터에서 인덱스 전후 성능을 정량 비교하고 튜닝 보고서로 작성할 수 있습니다.

**선수 지식**
Java 17 문법(클래스·인터페이스·제네릭·람다·스트림), Spring Boot 3.x 기본(Spring MVC·`@RestController`·`@Service`·`@Repository`), JPA 엔티티 매핑과 `@RequestMapping`, REST HTTP 메서드 및 상태 코드, Git 브랜치 관리.

**핵심 키워드**
`@Valid`, `ErrorResponse`, `@RestControllerAdvice`, `@Slf4j`, `Spring Security 6`, `FilterChain`, `JWT(HMAC-SHA)`, `jjwt 0.12.x`, `CORS`, `springdoc OpenAPI`, `ERD`, `PostgreSQL`, `DISTINCT/NULL`, `JOIN`, `CTE`, `B-Tree`, `EXPLAIN ANALYZE`, `커버링 인덱스`, `ACID`, `N+1`

**이번 주 최종 산출물**
- JWT 인증·권한 제어·표준 에러 응답·Swagger UI를 갖춘 **쇼핑몰 API v2** (GitHub 저장소 + Postman 컬렉션 + JUnit 테스트 리포트)
- PostgreSQL **쇼핑몰 분석 스키마 및 실전 분석 쿼리 모음** (`schema.sql`, `sample_data.sql`, `analytics.sql`)
- **10만 건 더미 데이터 인덱스 튜닝 보고서** (실행계획 캡처· before/after 측정표·결론)

---

## 2. 주차 시간표 (40시간)

매일 **오전 3h(퀴즈 0.5h + 이론 2.5h)** + **오후 5h(실습 4h + 리뷰/회고 1h)** 로 진행합니다.

| 일차 | 과목(시간) | 오전 3h (퀴즈 0.5h + 이론 2.5h) | 오후 5h (실습 4h + 리뷰/회고 1h) | 일일 산출물 |
|---|---|---|---|---|
| **D21** | Spring Boot·REST API 8h | Bean Validation(`@Valid`, `@NotNull`, `@Size` 등), 전역 예외 처리(`@RestControllerAdvice`, `@ExceptionHandler`, `ErrorResponse`), `@Slf4j` 로깅 | 요청 DTO 검증·에러 응답 표준화·JUnit 단위/통합 테스트 기초 | 검증·예외 처리 적용 API + `GlobalExceptionHandler` + `AccountApiTest` |
| **D22** | Spring Boot·REST API 8h | Spring Security·JWT 개요(인증 vs 인가, 필터, 토큰 구조), CORS, profile 분리, Swagger(springdoc OpenAPI) | 쇼핑몰 API 최종 완성(JWT 로그인·회원가입·권한별 접근 제어, Swagger UI 연동, Postman 시나리오) | JWT 보안 쇼핑몰 API + `postman_collection.json` |
| **D23** | SQL 8h | RDBMS·ERD 기초, PostgreSQL·DBeaver, `SELECT`/`WHERE`/`ORDER BY`/`LIMIT`/`DISTINCT`/`NULL` | 쇼핑몰 스키마 DDL(고객·상품·주문·주문상세) 생성 및 DML 실습 | `schema.sql`, `sample_data.sql` (고객 20·상품 20·주문 80건 이상) |
| **D24** | SQL 8h | `INNER`/`LEFT`/`RIGHT`/`FULL OUTER`/`SELF JOIN`, `GROUP BY`·`HAVING`, 집계 함수, 서브쿼리, CTE(`WITH`) | 고객별 주문금액, 월별 매출, 인기 상품 Top N, 재구매율 분석 쿼리 실습 | `analytics.sql` (분석 쿼리 8개 + 결과 해석 노트) |
| **D25** | SQL 8h | B-Tree 인덱스·복합 인덱스·커버링 인덱스, `EXPLAIN ANALYZE` 실행계획 읽기, N+1·페이징 최적화, 트랜잭션·격리 수준·ACID | 10만 건 이상 더미 데이터 생성(`generate_series` 활용) 후 인덱스 전후 실행계획·시간 비교 실험 및 튜닝 보고서 작성 | `index_lab.sql` + `tuning_report.md` |

> **시간 검증:** Spring Boot 8h + 8h = 16h, SQL 8h + 8h + 8h = 24h, **합계 40h**.

---

## 3. 이론 정리 (강의 노트)

### 3.1 Bean Validation과 요청 DTO 검증

클라이언트가 보낸 JSON은 타입이 맞더라도 **업무 규칙을 위반**할 수 있습니다. 예컨대 `price: -1000`, `email: "not-an-email"`, `name: ""` 같은 값은 역직렬화에는 성공하지만 DB에 저장되면 장애나 오염 데이터를 만듭니다. Bean Validation(`jakarta.validation`)은 모델 필드에 제약 애노테이션을 붙여 컨트롤러 진입 전에 선언적으로 검증하는 표준입니다. Spring Boot 3.x는 `spring-boot-starter-validation`을 의존성에 추가하면 `Hibernate Validator`가 자동 구성됩니다.

검증은 **DTO에서 수행**하는 것이 원칙입니다. 엔티티에 `@NotBlank`를 붙이면 JPA가 엔티티를 저장할 때도 검증을 시도해 예상치 못한 단계에서 `ConstraintViolationException`이 발생할 수 있고, API 응답 형식과 어긋나기 때문입니다. 컨트롤러 파라미터에는 `@Valid`를, `@RequestBody`와 함께 선언합니다. `@Validated`는 클래스 수준에서 `@Validated`를 붙이고 메서드 파라미터에 제약을 거는 방식으로, 주로 `@PathVariable`·`@RequestParam` 검증에 사용합니다.

| 애노테이션 | 의미 | 자주 쓰는 옵션 |
|---|---|---|
| `@NotNull` | `null` 불가 (빈 문자열은 허용) | - |
| `@NotBlank` | `null`·`""`·공백만 있는 문자열 불가 | - |
| `@NotEmpty` | `null`·빈 컬렉션/배열 불가 | - |
| `@Size` | 문자열·컬렉션 길이 | `min`, `max` |
| `@Email` | 이메일 형식 | `regexp` |
| `@Min` / `@Max` | 숫자 하한/상한 | `value` |
| `@Positive` / `@PositiveOrZero` | 양수 / 0 이상 | - |
| `@Pattern` | 정규식 일치 | `regexp`, `message` |
| `@Future` / `@Past` | 날짜 비교 | - |

```java
// package com.skala.shop.dto;
import jakarta.validation.constraints.*;
import java.math.BigDecimal;

/** 회원가입 요청 DTO: 화면/API 입력 규칙을 한곳에 선언합니다. */
public record SignUpRequest(
    @NotBlank(message = "이메일은 필수입니다")
    @Email(message = "올바른 이메일 형식이 아닙니다")
    String email,

    @NotBlank(message = "비밀번호는 필수입니다")
    @Size(min = 8, max = 64, message = "비밀번호는 8~64자여야 합니다")
    @Pattern(regexp = "^(?=.*[A-Za-z])(?=.*\\d).+$",
             message = "비밀번호는 영문과 숫자를 각각 1개 이상 포함해야 합니다")
    String password,

    @NotBlank(message = "이름은 필수입니다")
    @Size(min = 2, max = 30, message = "이름은 2~30자여야 합니다")
    String name
) {}

/** 상품 등록 요청 DTO */
public record ProductCreateRequest(
    @NotBlank @Size(max = 100) String name,
    @NotNull @Positive(message = "가격은 0보다 커야 합니다") BigDecimal price,
    @NotNull @Min(0) Integer stock,
    @NotBlank @Size(max = 30) String category
) {}
```

**흔한 실수와 해결법**
- **실수:** `@Valid`를 빼먹고 DTO에만 애노테이션을 붙임 → 검증이 전혀 실행되지 않습니다. `@RequestBody @Valid SignUpRequest request`처럼 반드시 함께 선언합니다.
- **실수:** Spring Boot 3.x에서 `javax.validation.*`를 import → 컴파일은 되어도 검증이 동작하지 않습니다. `jakarta.validation.*`로 통일합니다.
- **실수:** `record`의 컴팩트 생성자에서 검증 로직을 또 작성 → `@Valid`와 규칙이 중복됩니다. 검증은 애노테이션에 맡기고, 생성자는 정규화(예: 이메일 소문자 변환)만 담당합니다.

### 3.2 전역 예외 처리와 에러 응답 표준화

`@Valid` 검증이 실패하면 Spring은 `MethodArgumentNotValidException`을 던집니다. 이를 그대로 두면 Tomcat 기본 에러 페이지나 제각각의 JSON이 나가 프론트엔드가 매번 파싱 로직을 달리 만들어야 합니다. `@RestControllerAdvice`는 모든 컨트롤러에서 발생한 예외를 한 곳에서 가로채 **동일한 구조의 에러 응답**으로 변환하는 장치입니다.

실무 에러 응답에는 최소한 `timestamp`, `status`, `code`, `message`, `errors`(필드별 상세)가 들어갑니다. `code`는 사람이 읽는 메시지와 기계가 분기하는 코드를 분리하기 위해 필요합니다(예: `INVALID_INPUT`, `DUPLICATE_EMAIL`, `UNAUTHORIZED`). 필드 오류는 `FieldError`의 `getField()`와 `getDefaultMessage()`를 맵으로 모아 전달합니다.

| 예외 | 발생 상황 | 권장 상태 코드 |
|---|---|---|
| `MethodArgumentNotValidException` | `@RequestBody @Valid` 실패 | 400 Bad Request |
| `ConstraintViolationException` | `@RequestParam`·`@PathVariable` 검증 실패 | 400 Bad Request |
| `MethodArgumentTypeMismatchException` | 경로/쿼리 타입 변환 실패 | 400 Bad Request |
| `HttpMessageNotReadableException` | JSON 문법 오류 | 400 Bad Request |
| `NoSuchElementException` / 전용 `NotFoundException` | 리소스 없음 | 404 Not Found |
| `IllegalStateException` | 재고 부족 등 업무 규칙 위반 | 409 Conflict |
| `AccessDeniedException` | 권한 부족 | 403 Forbidden |
| `Exception` | 예상 못 한 오류 | 500 Internal Server Error |

```java
// package com.skala.shop.exception;
import org.springframework.http.HttpStatus;
import java.time.LocalDateTime;
import java.util.Map;

public record ErrorResponse(
    LocalDateTime timestamp,
    int status,
    String code,
    String message,
    Map<String, String> errors
) {
    public static ErrorResponse of(HttpStatus status, String code, String message) {
        return new ErrorResponse(LocalDateTime.now(), status.value(), code, message, Map.of());
    }
    public static ErrorResponse of(HttpStatus status, String code, String message,
                                   Map<String, String> errors) {
        return new ErrorResponse(LocalDateTime.now(), status.value(), code, message, errors);
    }
}
```

```java
// package com.skala.shop.exception;
import jakarta.validation.ConstraintViolationException;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.*;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import java.util.*;
import java.util.stream.Collectors;

@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleValidation(MethodArgumentNotValidException ex) {
        Map<String, String> errors = ex.getBindingResult().getFieldErrors().stream()
            .collect(Collectors.toMap(
                FieldError::getField,
                fe -> fe.getDefaultMessage() == null ? "유효하지 않은 값입니다" : fe.getDefaultMessage(),
                (first, second) -> first,          // 같은 필드에 여러 규칙이 걸리면 첫 메시지 유지
                LinkedHashMap::new));
        log.warn("입력 검증 실패: {}", errors);
        return ResponseEntity.badRequest().body(ErrorResponse.of(
            HttpStatus.BAD_REQUEST, "INVALID_INPUT", "요청 값이 올바르지 않습니다", errors));
    }

    @ExceptionHandler(ConstraintViolationException.class)
    public ResponseEntity<ErrorResponse> handleConstraint(ConstraintViolationException ex) {
        Map<String, String> errors = ex.getConstraintViolations().stream()
            .collect(Collectors.toMap(
                v -> v.getPropertyPath().toString(),
                v -> v.getMessage(),
                (first, second) -> first,
                LinkedHashMap::new));
        return ResponseEntity.badRequest().body(ErrorResponse.of(
            HttpStatus.BAD_REQUEST, "INVALID_PARAMETER", "요청 파라미터가 올바르지 않습니다", errors));
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public ResponseEntity<ErrorResponse> handleTypeMismatch(MethodArgumentTypeMismatchException ex) {
        return ResponseEntity.badRequest().body(ErrorResponse.of(
            HttpStatus.BAD_REQUEST, "TYPE_MISMATCH",
            "파라미터 '" + ex.getName() + "'의 타입이 올바르지 않습니다"));
    }

    @ExceptionHandler(NoSuchElementException.class)
    public ResponseEntity<ErrorResponse> handleNotFound(NoSuchElementException ex) {
        log.info("리소스 없음: {}", ex.getMessage());
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(ErrorResponse.of(
            HttpStatus.NOT_FOUND, "NOT_FOUND", ex.getMessage()));
    }

    @ExceptionHandler(IllegalStateException.class)
    public ResponseEntity<ErrorResponse> handleConflict(IllegalStateException ex) {
        log.warn("업무 규칙 위반: {}", ex.getMessage());
        return ResponseEntity.status(HttpStatus.CONFLICT).body(ErrorResponse.of(
            HttpStatus.CONFLICT, "BUSINESS_CONFLICT", ex.getMessage()));
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleException(Exception ex) {
        log.error("처리되지 않은 예외", ex);        // 스택 트레이스는 서버 로그에만 남깁니다
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(ErrorResponse.of(
            HttpStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR", "서버 내부 오류가 발생했습니다"));
    }
}
```

**흔한 실수와 해결법**
- **실수:** 500 에러 응답에 `ex.getMessage()`나 스택 트레이스를 그대로 노출 → 내부 패키지·DB 구조가 유출됩니다. 500은 일반 문구만 반환하고 `log.error`로 서버에만 기록합니다.
- **실수:** `@ExceptionHandler(Exception.class)` 하나만 두고 Business 예외를 구분하지 않음 → 클라이언트가 재시도 여부를 판단할 수 없습니다. 상태 코드와 `code`를 구분합니다.
- **실수:** `Collectors.toMap`에서 키 충돌 시 `IllegalStateException` 발생 → 병합 함수 `(first, second) -> first`를 반드시 지정합니다.

### 3.3 `@Slf4j` 로깅과 관측 가능성 기초

로그는 장애 발생 시 "무엇이, 언제, 어떤 입력으로 일어났는지"를 복원하는 유일한 증거입니다. Lombok의 `@Slf4j`는 클래스에 `private static final Logger log = LoggerFactory.getLogger(...)`를 자동 생성합니다. `System.out.println`은 레벨·시간·스레드 정보가 없고 출력이 동기적이라 운영 환경에서 성능과 관리 모두 뒤떨어집니다.

로그 레벨은 `TRACE < DEBUG < INFO < WARN < ERROR` 순서이며, `application.yml`의 `logging.level`로 패키지별로 조절합니다. 운영에서는 `INFO` 기본, 개발에서는 `DEBUG`를 쓰고, **비밀번호·JWT·카드번호 등 민감 정보는 절대 로그에 남기지 않습니다**. 파라미터는 `{}` 플레이스홀더로 넘겨야 문자열 결합 비용을 아낄 수 있습니다.

| 레벨 | 용도 | 예 |
|---|---|---|
| `DEBUG` | 개발 중 흐름 추적, 쿼리 파라미터 | 요청 DTO 요약, SQL 실행 로그 |
| `INFO` | 정상 주요 이벤트 | 회원가입 완료, 주문 생성 완료 |
| `WARN` | 복구 가능한 이상 | 검증 실패, 재고 부족, 로그인 실패 |
| `ERROR` | 즉시 확인 필요한 장애 | 예상치 못한 예외, DB 연결 실패 |

```yaml
# src/main/resources/application.yml
logging:
  level:
    root: INFO
    com.skala.shop: DEBUG
    org.hibernate.SQL: DEBUG          # 개발 환경에서만 활성화
  pattern:
    console: "%d{yyyy-MM-dd HH:mm:ss.SSS} %-5level [%thread] %logger{36} - %msg%n"
```

```java
@Slf4j
@Service
@RequiredArgsConstructor
public class OrderService {

    private final ProductRepository productRepository;
    private final OrderRepository orderRepository;

    @Transactional
    public OrderResponse createOrder(Long productId, int quantity) {
        log.debug("주문 생성 시도: productId={}, quantity={}", productId, quantity);
        Product product = productRepository.findById(productId)
            .orElseThrow(() -> new NoSuchElementException("상품을 찾을 수 없습니다: " + productId));
        if (product.getStock() < quantity) {
            log.warn("재고 부족: productId={}, 요청={}, 보유={}",
                productId, quantity, product.getStock());
            throw new IllegalStateException("재고가 부족합니다");
        }
        product.decreaseStock(quantity);
        Order saved = orderRepository.save(Order.of(product, quantity));
        log.info("주문 생성 완료: orderId={}, productId={}", saved.getId(), productId);
        return OrderResponse.from(saved);
    }
}
```

**흔한 실수와 해결법**
- **실수:** `log.info("password=" + request.password())` → 비밀번호가 로그 파일에 평문 저장됩니다. 식별자·요약 정보만 남깁니다.
- **실수:** 모든 클래스에 `DEBUG`를 켜두고 운영 배포 → 로그 I/O가 병목이 됩니다. profile로 분리합니다.
- **실수:** 예외를 잡고 `log.error("실패", ex.getMessage())` → 스택 트레이스가 사라집니다. `log.error("주문 처리 실패", ex)`처럼 예외 객체 자체를 마지막 인자로 전달합니다.

### 3.4 Spring Security 6 필터 체인과 인증·인가

Spring Security는 서블릿 **필터 체인** 위에서 동작합니다. 요청이 컨트롤러에 닿기 전에 `SecurityFilterChain`의 필터들이 순서대로 인증 정보를 확인하고, 통과시킨 요청만 DispatcherServlet으로 보냅니다. 핵심 용어를 구분해야 합니다. **인증(Authentication)**은 "너 누구냐"를 확인하는 절차이고, **인가(Authorization)**는 "그 신분으로 이 URL을 쓸 수 있느냐"를 판단하는 절차입니다.

Spring Boot 3.x / Spring Security 6에서는 `.authorizeHttpRequests(...)` 람다 DSL을 사용하며, CSRF는 JWT 기반 무상태(stateless) API에서 비활성화합니다. 세션도 `SessionCreationPolicy.STATELESS`로 끄고, 요청마다 JWT를 검증하는 커스텀 필터를 `UsernamePasswordAuthenticationFilter` 앞에 끼워 넣습니다. `SecurityContextHolder`는 스레드 로컬에 인증 객체를 담으며, 필터 종료 시 반드시 컨텍스트가 정리됩니다.

| 설정 항목 | 세션 기반 로그인 | JWT 무상태 API |
|---|---|---|
| 자격 증명 저장 | 서버 세션 + 쿠키 | 클라이언트가 Bearer 토큰 보관 |
| `SessionCreationPolicy` | `IF_REQUIRED` | `STATELESS` |
| CSRF 방어 | 필요 | 불필요(`csrf.disable()`) |
| 확장성 | 세션 공유/스티키 세션 필요 | 서버 무상태, 수평 확장 용이 |
| 로그아웃 | 세션 무효화 | 토큰 만료 또는 블랙리스트 |

```java
// package com.skala.shop.config;
import com.skala.shop.security.JwtAuthenticationFilter;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

@Configuration
@EnableWebSecurity
@RequiredArgsConstructor
public class SecurityConfig {

    private final JwtAuthenticationFilter jwtAuthenticationFilter;

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();   // 평문 저장 금지, salt 자동 포함
    }

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        return http
            .csrf(csrf -> csrf.disable())       // Stateless JWT이므로 CSRF 비활성화
            .httpBasic(basic -> basic.disable())
            .formLogin(form -> form.disable())
            .sessionManagement(session -> session
                .sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/auth/**", "/swagger-ui/**",
                                 "/v3/api-docs/**", "/swagger-ui.html").permitAll()
                .requestMatchers(HttpMethod.GET, "/api/products/**").permitAll()
                .requestMatchers(HttpMethod.POST, "/api/products/**").hasRole("ADMIN")
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())
            .addFilterBefore(jwtAuthenticationFilter,
                             UsernamePasswordAuthenticationFilter.class)
            .build();
    }
}
```

**흔한 실수와 해결법**
- **실수:** `hasRole("ADMIN")`에 토큰 클레임을 `"ADMIN"`으로 넣음 → Spring은 `ROLE_` 접두사를 자동 붙이므로 클레임에는 `"ROLE_ADMIN"`이 들어가야 합니다(또는 `hasAuthority("ADMIN")` 사용).
- **실수:** `.requestMatchers(...)` 순서를 `anyRequest()` 뒤에 둠 → 앞의 규칙에 가려져 적용되지 않습니다. **구체적인 규칙부터, `anyRequest()`는 맨 마지막**에 둡니다.
- **실수:** Spring Security 5 스타일의 `.authorizeRequests().antMatchers(...)` 사용 → Spring Security 6에서 deprecation/제거되었습니다.

### 3.5 JWT 구조와 jjwt 0.12.x 구현, CORS·profile·Swagger

JWT(JSON Web Token)는 `header.payload.signature` 세 부분을 Base64URL로 인코딩한 문자열입니다. `header`는 알고리즘(`HS256` 등)과 타입, `payload`는 `sub`(사용자 식별자)·`iat`(발급 시각)·`exp`(만료 시각)·`roles` 같은 클레임, `signature`는 `HMAC-SHA256(secret, header + "." + payload)`입니다. **서명은 위·변조 검증용이지 암호화가 아니므로** payload에 비밀번호를 넣으면 안 됩니다.

`io.jsonwebtoken:jjwt-*:0.12.x`부터 API가 크게 바뀌었습니다. 예전의 `Jwts.builder().setSubject(...).signWith(key, SignatureAlgorithm.HS256)` 대신 `subject(...)`, `signWith(key)`, `Jwts.parser().verifyWith(key).build().parseSignedClaims(token)`을 사용합니다. HMAC용 `SecretKey`는 `Keys.hmacShaKeyFor(byte[])`로 만들며 HS256 기준 **최소 32바이트(256비트)** 이상이어야 합니다. 키는 `application.yml`에 평문 커밋하지 않고 환경 변수로 주입합니다.

| 항목 | Access Token | Refresh Token |
|---|---|---|
| 수명 | 15분~1시간 | 1~14일 |
| 저장 위치 | 메모리(프론트) / Authorization 헤더 | HttpOnly Secure 쿠키 권장 |
| 용도 | API 인증 | Access Token 재발급 |
| 유출 시 영향 | 제한적(짧은 만료) | 큼 → 저장·폐기 정책 필수 |

```xml
<!-- pom.xml: Spring Boot 3.2.x + Java 17 기준 -->
<dependencies>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-data-jpa</artifactId></dependency>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-validation</artifactId></dependency>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-security</artifactId></dependency>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-test</artifactId><scope>test</scope></dependency>
  <dependency><groupId>org.springframework.security</groupId><artifactId>spring-security-test</artifactId><scope>test</scope></dependency>
  <dependency><groupId>org.postgresql</groupId><artifactId>postgresql</artifactId><scope>runtime</scope></dependency>
  <dependency><groupId>org.projectlombok</groupId><artifactId>lombok</artifactId><optional>true</optional></dependency>

  <!-- jjwt 0.12.x: API/impl/jackson 세 가지를 함께 선언합니다 -->
  <dependency><groupId>io.jsonwebtoken</groupId><artifactId>jjwt-api</artifactId><version>0.12.6</version></dependency>
  <dependency><groupId>io.jsonwebtoken</groupId><artifactId>jjwt-impl</artifactId><version>0.12.6</version><scope>runtime</scope></dependency>
  <dependency><groupId>io.jsonwebtoken</groupId><artifactId>jjwt-jackson</artifactId><version>0.12.6</version><scope>runtime</scope></dependency>

  <!-- springdoc OpenAPI 3 (Spring Boot 3.x 전용) -->
  <dependency><groupId>org.springdoc</groupId><artifactId>springdoc-openapi-starter-webmvc-ui</artifactId><version>2.6.0</version></dependency>
</dependencies>
```

```java
// package com.skala.shop.security;
import io.jsonwebtoken.*;
import io.jsonwebtoken.io.Decoders;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import javax.crypto.SecretKey;
import java.nio.charset.StandardCharsets;
import java.util.Date;

@Component
public class JwtTokenProvider {

    private final SecretKey key;
    private final long accessTokenValidityMs;
    private final long refreshTokenValidityMs;

    public JwtTokenProvider(
        @Value("${jwt.secret}") String secret,
        @Value("${jwt.access-expiration-ms:3600000}") long accessTokenValidityMs,
        @Value("${jwt.refresh-expiration-ms:604800000}") long refreshTokenValidityMs) {

        // Base64로 인코딩된 시크릿이면 디코딩, 일반 문자열이면 UTF-8 바이트 사용
        byte[] keyBytes = secret.matches("^[A-Za-z0-9+/=]+$") && secret.length() % 4 == 0
            ? Decoders.BASE64.decode(secret)
            : secret.getBytes(StandardCharsets.UTF_8);
        this.key = Keys.hmacShaKeyFor(keyBytes);   // HS256 → 32바이트 이상 필수
        this.accessTokenValidityMs = accessTokenValidityMs;
        this.refreshTokenValidityMs = refreshTokenValidityMs;
    }

    public String createAccessToken(String subject, String role) {
        Date now = new Date();
        return Jwts.builder()
            .subject(subject)                      // setSubject() → subject()
            .claim("role", role)
            .issuedAt(now)
            .expiration(new Date(now.getTime() + accessTokenValidityMs))
            .signWith(key)                         // 알고리즘은 키 크기로부터 자동 결정
            .compact();
    }

    public String createRefreshToken(String subject) {
        Date now = new Date();
        return Jwts.builder()
            .subject(subject)
            .issuedAt(now)
            .expiration(new Date(now.getTime() + refreshTokenValidityMs))
            .signWith(key)
            .compact();
    }

    /** 서명·만료를 함께 검증하고 subject를 반환합니다. 실패하면 JwtException 계열을 던집니다. */
    public String validateAndGetSubject(String token) {
        Jws<Claims> jws = Jwts.parser()
            .verifyWith(key)                       // setSigningKey() → verifyWith()
            .build()
            .parseSignedClaims(token);             // parseClaimsJws() → parseSignedClaims()
        return jws.getPayload().getSubject();      // getBody() → getPayload()
    }

    public String getRole(String token) {
        Claims claims = Jwts.parser().verifyWith(key).build()
            .parseSignedClaims(token).getPayload();
        return claims.get("role", String.class);
    }
}
```

```java
// package com.skala.shop.security;
import io.jsonwebtoken.JwtException;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpHeaders;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import java.io.IOException;
import java.util.List;

@Component
@RequiredArgsConstructor
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    private static final String BEARER_PREFIX = "Bearer ";
    private final JwtTokenProvider jwtTokenProvider;

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain filterChain)
        throws ServletException, IOException {

        String header = request.getHeader(HttpHeaders.AUTHORIZATION);
        if (header != null && header.startsWith(BEARER_PREFIX)) {
            String token = header.substring(BEARER_PREFIX.length());
            try {
                String subject = jwtTokenProvider.validateAndGetSubject(token);
                String role = jwtTokenProvider.getRole(token);
                var authorities = List.of(new SimpleGrantedAuthority(role));
                var authentication = new UsernamePasswordAuthenticationToken(
                    subject, null, authorities);
                SecurityContextHolder.getContext().setAuthentication(authentication);
            } catch (JwtException | IllegalArgumentException ex) {
                // 인증 실패 시 컨텍스트를 비우고 401을 반환합니다
                SecurityContextHolder.clearContext();
                response.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
                response.setContentType("application/json;charset=UTF-8");
                response.getWriter().write(
                    "{\"status\":401,\"code\":\"INVALID_TOKEN\",\"message\":\"토큰이 유효하지 않습니다\"}");
                return;
            }
        }
        filterChain.doFilter(request, response);
    }
}
```

**CORS·profile·Swagger 설정**

CORS는 브라우저가 다른 origin(예: `http://localhost:5173`)에서 API(`http://localhost:8080`)를 호출할 때 적용되는 브라우저 보안 정책입니다. `allowedOrigins`에 실제 프론트 주소만 명시하고 와일드카드 `*`는 자격 증명과 함께 쓸 수 없으므로 피합니다. profile은 `application.yml`(공통) + `application-dev.yml`(로컬 PostgreSQL, SQL 로그) + `application-prod.yml`(환경 변수 주입, 최소 로그)로 나누고 `spring.profiles.active`로 선택합니다. Swagger UI는 `http://localhost:8080/swagger-ui/index.html`에서 확인하며, `@Operation`·`@Tag`로 문서를 보강하고 `SecurityScheme`을 등록하면 "Authorize" 버튼으로 JWT를 바로 넣어 테스트할 수 있습니다.

```java
// package com.skala.shop.config;
import io.swagger.v3.oas.models.Components;
import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.security.SecurityRequirement;
import io.swagger.v3.oas.models.security.SecurityScheme;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
            .allowedOrigins("http://localhost:5173", "http://localhost:3000")
            .allowedMethods("GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS")
            .allowedHeaders("*")
            .allowCredentials(true)
            .maxAge(3600);
    }

    @Bean
    public OpenAPI shopOpenAPI() {
        String schemeName = "bearerAuth";
        return new OpenAPI()
            .info(new Info().title("SKALA 쇼핑몰 API").version("v2.0")
                .description("JWT 인증이 적용된 REST API 명세"))
            .addSecurityItem(new SecurityRequirement().addList(schemeName))
            .components(new Components().addSecuritySchemes(schemeName,
                new SecurityScheme().name(schemeName)
                    .type(SecurityScheme.Type.HTTP)
                    .scheme("bearer")
                    .bearerFormat("JWT")));
    }
}
```

```yaml
# src/main/resources/application.yml (공통 설정)
spring:
  application:
    name: skala-shop
  profiles:
    active: dev
  jpa:
    open-in-view: false          # 지연 로딩을 컨트롤러 밖으로 새지 않게 차단
    hibernate:
      ddl-auto: validate         # 운영/개발 모두 스키마는 SQL로 관리

jwt:
  access-expiration-ms: 3600000
  refresh-expiration-ms: 604800000
```

```yaml
# src/main/resources/application-dev.yml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/skala_shop
    username: skala
    password: ${DB_PASSWORD:skala1234}
  jpa:
    show-sql: true
    properties:
      hibernate:
        format_sql: true
jwt:
  secret: ${JWT_SECRET:dev-only-secret-key-must-be-at-least-32-bytes-long}
```

**흔한 실수와 해결법**
- **실수:** `jjwt 0.11.x` 문서를 보고 `setSubject`/`parseClaimsJws`를 사용 → 0.12.x에서 컴파일 오류가 납니다. 위의 최신 API를 그대로 따릅니다.
- **실수:** `jwt.secret`이 32바이트 미만 → `WeakKeyException: The specified key byte array is 16 bits which is not secure enough`가 발생합니다. 충분히 긴 랜덤 키를 사용합니다.
- **실수:** CORS 설정을 했는데도 403 → Spring Security의 `.cors(cors -> cors.configurationSource(...))` 허용 또는 프리플라이트(`OPTIONS`) 요청이 `permitAll`인지 확인합니다.

### 3.6 RDBMS·ERD 기초와 PostgreSQL 환경

RDBMS(Relational Database Management System)는 데이터를 **행(row)과 열(column)로 이루어진 표(table)** 로 저장하고, 표 사이의 관계(relation)를 외래 키로 표현합니다. PostgreSQL은 표준 SQL을 충실히 따르면서 `generate_series`, CTE, JSONB, 윈도우 함수 등 강력한 확장을 제공하는 오픈소스 RDBMS입니다. GUI 도구로는 DBeaver가 널리 쓰이며, `psql` CLI와 함께 익혀두면 원격 서버에서도 동일하게 작업할 수 있습니다.

ERD(Entity-Relationship Diagram)는 엔티티(표), 속성(컬럼), 관계(1:N, N:M)를 시각화한 설계도입니다. 쇼핑몰의 핵심 관계는 다음과 같습니다. `customers 1 : N orders`, `orders 1 : N order_items`, `products 1 : N order_items`. 주문과 상품은 `N:M`이지만 **주문 시점의 가격·수량**을 보존하기 위해 중간 표 `order_items`를 두고 `unit_price`를 스냅샷으로 저장합니다. 상품 가격이 나중에 바뀌어도 과거 주문 금액이 변하지 않도록 하는 설계입니다.

| 설계 원칙 | 의미 | 쇼핑몰 적용 예 |
|---|---|---|
| 기본 키(PK) | 행을 유일하게 식별 | `BIGINT GENERATED ALWAYS AS IDENTITY` |
| 외래 키(FK) | 참조 무결성 보장 | `order_items.order_id → orders.id` |
| NOT NULL | 필수 값 보장 | `orders.order_date`, `products.price` |
| UNIQUE | 중복 방지 | `customers.email` |
| CHECK | 값 도메인 제약 | `price >= 0`, `quantity > 0` |
| 정규화 | 중복 제거로 이상 현상 방지 | 고객 이름을 주문마다 반복 저장하지 않음 |

```sql
-- psql 접속 예시
-- psql -h localhost -U skala -d skala_shop
SELECT current_database(), current_user, version();
```

**흔한 실수와 해결법**
- **실수:** 가격을 `FLOAT`/`REAL`로 저장 → 부동소수점 오차로 합계가 0.01원 어긋납니다. **금액은 항상 `NUMERIC(12,2)` 또는 `BIGINT`(원 단위 정수)** 로 저장합니다.
- **실수:** FK 제약 없이 애플리케이션에서만 관계 관리 → 고아 주문상세가 생깁니다. DB 수준에서 FK를 선언합니다.
- **실수:** DBeaver에서 `ALTER TABLE` 후 커밋을 잊음 → DBeaver는 자동 커밋이 꺼져 있을 수 있습니다. 실행 후 커밋(✔) 여부를 확인합니다.

### 3.7 SELECT 기초와 NULL·DISTINCT·정렬의 함정

`SELECT`는 관계형 데이터를 조회하는 기본 명령입니다. 실행 순서는 작성 순서와 다릅니다. **FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT** 순으로 평가되므로, `WHERE`에서는 `SELECT`에서 만든 별칭을 쓸 수 없지만 `ORDER BY`에서는 쓸 수 있습니다. 이 순서만 이해해도 대부분의 "왜 이 컬럼이 안 보이지?" 오류가 해결됩니다.

`NULL`은 "값이 없다"는 뜻이지 0이나 빈 문자열이 아닙니다. 따라서 `NULL = NULL`은 `TRUE`가 아니라 **`UNKNOWN`** 입니다. NULL 비교에는 반드시 `IS NULL` / `IS NOT NULL`을 쓰고, 합계·평균 집계는 NULL을 무시하지만 `COUNT(*)`는 NULL 행도 세고 `COUNT(col)`은 NULL이 아닌 행만 셉니다. NULL 대체가 필요하면 `COALESCE(col, 0)`을 사용합니다.

| 구문 | 역할 | 주의점 |
|---|---|---|
| `DISTINCT` | 중복 행 제거 | 여러 컬럼에 적용 시 **컬럼 조합**으로 중복 판단 |
| `ORDER BY col DESC NULLS LAST` | 내림차순, NULL 맨 뒤 | PostgreSQL은 기본적으로 `DESC` 시 NULL이 맨 앞 |
| `LIMIT n OFFSET m` | n개 건너뛰고 m개 | 페이징 시 `OFFSET`이 클수록 느려짐(커서 페이징 권장) |
| `BETWEEN a AND b` | a 이상 b 이하 | **양 끝 포함**, 날짜는 `>=` AND `<`가 더 안전 |
| `IN (...)` | 목록 포함 | NULL과 함께 쓰면 `NOT IN`이 예상과 다르게 동작 |

```sql
-- 1) 기본 조회 + 정렬 + 제한
SELECT customer_id, name, email, city, created_at
FROM customers
WHERE city = 'Seoul'
ORDER BY created_at DESC NULLS LAST, customer_id
LIMIT 10;

-- 2) DISTINCT: 고객이 주문한 도시 조합의 중복 제거
SELECT DISTINCT city, tier FROM customers ORDER BY city, tier;

-- 3) NULL 처리: 전화번호가 없는 고객을 0 대신 '미등록'으로 표시
SELECT customer_id, name, COALESCE(phone, '미등록') AS phone_label
FROM customers
WHERE phone IS NULL
ORDER BY customer_id;

-- 4) BETWEEN 대신 반개 구간으로 날짜 필터링 (시간 포함 데이터에 안전)
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE order_date >= TIMESTAMP '2025-01-01'
  AND order_date <  TIMESTAMP '2025-02-01'
ORDER BY total_amount DESC NULLS LAST;
```

**흔한 실수와 해결법**
- **실수:** `WHERE phone = NULL` → 항상 0행입니다. `WHERE phone IS NULL`을 씁니다.
- **실수:** `WHERE YEAR(order_date) = 2025`처럼 컬럼에 함수를 적용 → 인덱스를 타지 못합니다. 위처럼 **범위 조건**으로 바꿉니다.
- **실수:** `SELECT DISTINCT name, email`인데도 이름만 중복 제거되길 기대 → 두 컬럼 값이 모두 같아야 중복으로 판단합니다.

### 3.8 쇼핑몰 스키마 DDL과 DML 설계

이번 주 실습에서 사용할 공식 스키마입니다. 네 개의 핵심 표(`customers`, `products`, `orders`, `order_items`)와 조회 성능을 위한 인덱스 후보를 포함합니다. `NUMERIC(12,2)`로 금액을, `TIMESTAMPTZ`로 시각을 저장해 타임존 문제를 줄입니다. `orders.total_amount`는 주문 생성 시 `order_items` 합계를 계산해 저장하는 **비정규화 캐시 컬럼**으로, 매출 집계를 빠르게 하기 위해 둡니다(정합성은 트랜잭션으로 보장).

| 표 | 주요 컬럼 | 관계 |
|---|---|---|
| `customers` | `customer_id(PK)`, `email(UNIQUE)`, `name`, `city`, `tier`, `created_at` | 1:N → `orders` |
| `products` | `product_id(PK)`, `name`, `category`, `price`, `stock` | 1:N → `order_items` |
| `orders` | `order_id(PK)`, `customer_id(FK)`, `order_date`, `status`, `total_amount` | N:1 → `customers` |
| `order_items` | `order_item_id(PK)`, `order_id(FK)`, `product_id(FK)`, `quantity`, `unit_price` | N:1 → `orders`, `products` |

```sql
-- 4주차/5주차 공통 쇼핑몰 스키마 (PostgreSQL 16)
DROP TABLE IF EXISTS order_items, orders, products, customers CASCADE;

CREATE TABLE customers (
    customer_id  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email        VARCHAR(120) NOT NULL UNIQUE,
    name         VARCHAR(50)  NOT NULL,
    city         VARCHAR(40),
    tier         VARCHAR(10)  NOT NULL DEFAULT 'BASIC'
                 CHECK (tier IN ('BASIC', 'SILVER', 'GOLD')),
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE products (
    product_id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    category     VARCHAR(40)  NOT NULL,
    price        NUMERIC(12,2) NOT NULL CHECK (price > 0),
    stock        INTEGER      NOT NULL DEFAULT 0 CHECK (stock >= 0)
);

CREATE TABLE orders (
    order_id     BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id  BIGINT       NOT NULL REFERENCES customers(customer_id),
    order_date   TIMESTAMPTZ  NOT NULL DEFAULT now(),
    status       VARCHAR(15)  NOT NULL DEFAULT 'PAID'
                 CHECK (status IN ('PAID', 'CANCELLED', 'REFUNDED')),
    total_amount NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (total_amount >= 0)
);

CREATE TABLE order_items (
    order_item_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id      BIGINT        NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id    BIGINT        NOT NULL REFERENCES products(product_id),
    quantity      INTEGER       NOT NULL CHECK (quantity > 0),
    unit_price    NUMERIC(12,2) NOT NULL CHECK (unit_price > 0),
    UNIQUE (order_id, product_id)
);
```

```sql
-- DML: 샘플 데이터 삽입 (실습에서는 아래 패턴으로 20명/20개/80건 이상 확장합니다)
INSERT INTO customers (email, name, city, tier, created_at) VALUES
 ('kim@skala.kr', '김민수', 'Seoul', 'GOLD',   '2025-01-05'),
 ('lee@skala.kr', '이서연', 'Busan', 'SILVER', '2025-01-18'),
 ('park@skala.kr','박준호', 'Seoul', 'BASIC',  '2025-02-02'),
 ('choi@skala.kr','최지우', 'Daegu', 'GOLD',   '2025-02-14');

INSERT INTO products (name, category, price, stock) VALUES
 ('무선 이어폰 Pro',   '전자기기', 129000, 120),
 ('기계식 키보드',     '전자기기',  89000,  80),
 ('에코 백팩',         '잡화',      45000, 200),
 ('프리미엄 원두 1kg', '식품',      28000, 150);

INSERT INTO orders (customer_id, order_date, status, total_amount) VALUES
 (1, '2025-01-20 10:15:00+09', 'PAID', 129000),
 (1, '2025-02-03 14:22:00+09', 'PAID', 134000),
 (2, '2025-02-07 09:40:00+09', 'PAID',  45000),
 (3, '2025-02-11 18:05:00+09', 'CANCELLED', 89000);

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
 (1, 1, 1, 129000),
 (2, 1, 1, 129000), (2, 4, 1,  5000),
 (3, 3, 1,  45000),
 (4, 2, 1,  89000);
```

**흔한 실수와 해결법**
- **실수:** 부모 행보다 자식 행을 먼저 INSERT → 외래 키 위반입니다. `customers → products → orders → order_items` 순서로 넣습니다.
- **실수:** `total_amount`를 수동으로 입력해 `order_items` 합계와 불일치 → 실습에서는 `UPDATE orders o SET total_amount = (SELECT SUM(oi.quantity * oi.unit_price) FROM order_items oi WHERE oi.order_id = o.order_id);`로 정합성을 맞춥니다.
- **실수:** `TRUNCATE`로 초기화 시 `RESTART IDENTITY`를 빼먹어 ID가 계속 증가 → `TRUNCATE ... RESTART IDENTITY CASCADE`를 사용합니다.

### 3.9 JOIN 4종과 GROUP BY·HAVING 집계

JOIN은 두 표를 관계 컬럼으로 연결해 하나의 결과 집합으로 합칩니다. `INNER JOIN`은 양쪽 모두 일치하는 행만 남기고, `LEFT JOIN`은 왼쪽 표를 모두 유지하며 오른쪽이 없으면 `NULL`을 채웁니다. `RIGHT JOIN`은 반대, `FULL OUTER JOIN`은 양쪽 모두 유지합니다. **SELF JOIN**은 같은 표를 별칭 두 개로 자기 자신과 연결하는 기법으로, "같은 도시에 사는 고객", "상위 관리자" 같은 관계를 다룹니다.

`GROUP BY`는 행을 그룹으로 묶고 `COUNT`/`SUM`/`AVG`/`MIN`/`MAX`로 요약합니다. **WHERE는 그룹화 전에 행을 걸러내고, HAVING은 그룹화 후에 요약 결과를 걸러냅니다.** 따라서 "주문이 2건 이상인 고객"처럼 집계 결과로 필터링할 때는 반드시 `HAVING`을 씁니다.

| JOIN 종류 | 유지되는 행 | 대표 사용 예 |
|---|---|---|
| `INNER JOIN` | 양쪽 일치 | 주문이 있는 고객만 조회 |
| `LEFT JOIN` | 왼쪽 전체 | **주문이 없는 고객**까지 포함한 고객별 매출(`WHERE o.order_id IS NULL`) |
| `RIGHT JOIN` | 오른쪽 전체 | 주문 전체에 고객 정보 붙이기(드물게 사용) |
| `FULL OUTER JOIN` | 양쪽 전체 | 양쪽에만 있는 데이터 비교·정합성 검사 |
| `SELF JOIN` | 같은 표끼리 | 같은 도시 고객 쌍, 이전 주문과의 비교 |

```sql
-- INNER JOIN: 주문 상세에 상품명·고객명 붙이기
SELECT o.order_id, c.name AS customer_name, p.name AS product_name,
       oi.quantity, oi.unit_price, oi.quantity * oi.unit_price AS line_amount
FROM orders o
JOIN customers c   ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p    ON p.product_id = oi.product_id
WHERE o.status = 'PAID'
ORDER BY o.order_date DESC;

-- LEFT JOIN + IS NULL: 한 번도 주문하지 않은 고객 찾기
SELECT c.customer_id, c.name, c.email
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL;

-- GROUP BY + HAVING: 결제 완료 주문이 2건 이상이고 총 10만원 이상인 고객
SELECT c.customer_id, c.name,
       COUNT(o.order_id) AS order_count,
       SUM(o.total_amount) AS total_spent
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
WHERE o.status = 'PAID'
GROUP BY c.customer_id, c.name
HAVING COUNT(o.order_id) >= 2 AND SUM(o.total_amount) >= 100000
ORDER BY total_spent DESC;
```

```sql
-- SELF JOIN: 같은 도시에 거주하는 고객 쌍(자기 자신 제외, 순서 중복 제거)
SELECT a.name AS customer_a, b.name AS customer_b, a.city
FROM customers a
JOIN customers b ON a.city = b.city AND a.customer_id < b.customer_id
ORDER BY a.city, a.name;
```

**흔한 실수와 해결법**
- **실수:** `LEFT JOIN` 후 `WHERE o.status = 'PAID'` → 오른쪽이 NULL인 행이 걸러져 `INNER JOIN`과 같아집니다. 이 조건은 `ON` 절에 두거나 `WHERE (o.status = 'PAID' OR o.order_id IS NULL)`로 씁니다.
- **실수:** `SELECT c.name, SUM(...)`인데 `GROUP BY c.customer_id`만 씀 → PostgreSQL은 `c.name`이 함수적으로 종속되지 않았다고 오류를 냅니다. `GROUP BY c.customer_id, c.name`처럼 선택한 비집계 컬럼을 모두 나열합니다.
- **실수:** `COUNT(1)`과 `COUNT(*)`의 차이를 혼동 → 결과는 같지만 `LEFT JOIN`에서 `COUNT(o.order_id)`는 NULL을 세지 않아 "주문 0건"을 정확히 표시합니다.

### 3.10 서브쿼리와 CTE(WITH)

서브쿼리는 쿼리 안에 들어 있는 쿼리입니다. `WHERE`에서는 `IN`/`EXISTS`/`ANY`/`ALL`과 함께, `FROM`에서는 파생 테이블로, `SELECT`에서는 스칼라 서브쿼리로 쓰입니다. `EXISTS`는 **존재 여부만** 확인하므로 `IN`보다 중복·NULL 함정이 적고, 상관 서브쿼리(바깥 행을 참조)에서 특히 유용합니다.

CTE(`WITH`)는 이름 붙은 임시 결과 집합으로, 복잡한 다단계 집계를 **위에서 아래로 읽히는 형태**로 분해합니다. PostgreSQL 12 이후 CTE는 기본적으로 인라인 최적화되므로 성능 손해 없이 가독성을 높일 수 있습니다. 재귀 CTE(`WITH RECURSIVE`)는 계층 구조(조직도·카테고리 트리) 처리에도 쓰입니다.

| 기법 | 특징 | 적합한 상황 |
|---|---|---|
| `IN (SELECT ...)` | 목록 비교 | 서브쿼리가 NULL을 포함하지 않을 때 |
| `EXISTS (SELECT 1 ...)` | 존재 여부, 생략 가능 | 상관 서브쿼리, 대용량 부모 집합 |
| `FROM (SELECT ...) AS t` | 파생 테이블 | 집계 결과를 다시 집계할 때 |
| `WITH cte AS (...)` | 이름 붙인 단계별 결과 | 3단계 이상 파이프라인, 가독성·재사용 |

```sql
-- CTE 파이프라인: 2025년 결제 주문 → 고객별 집계 → 상위 3명
WITH paid_orders AS (
    SELECT order_id, customer_id, total_amount, order_date
    FROM orders
    WHERE status = 'PAID'
      AND order_date >= TIMESTAMP '2025-01-01'
      AND order_date <  TIMESTAMP '2026-01-01'
),
customer_totals AS (
    SELECT customer_id,
           COUNT(*) AS paid_order_count,
           SUM(total_amount) AS paid_amount
    FROM paid_orders
    GROUP BY customer_id
)
SELECT c.name, c.tier, ct.paid_order_count, ct.paid_amount,
       RANK() OVER (ORDER BY ct.paid_amount DESC) AS amount_rank
FROM customer_totals ct
JOIN customers c ON c.customer_id = ct.customer_id
ORDER BY ct.paid_amount DESC
LIMIT 3;

-- EXISTS: 상품을 한 번이라도 구매한 고객
SELECT c.customer_id, c.name
FROM customers c
WHERE EXISTS (
    SELECT 1 FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.customer_id = c.customer_id AND o.status = 'PAID'
);
```

**흔한 실수와 해결법**
- **실수:** `WHERE customer_id NOT IN (SELECT customer_id FROM orders)`인데 `orders.customer_id`에 NULL이 있어 **0행**이 나옴 → `NOT EXISTS`로 바꿉니다.
- **실수:** `SELECT (SELECT MAX(price) FROM products)`를 행마다 실행해 느려짐 → 스칼라 서브쿼리 결과를 CTE로 한 번만 계산합니다.
- **실수:** CTE 안에서 `ORDER BY`를 넣고 정렬이 유지되길 기대 → CTE는 집합입니다. 최종 바깥 쿼리에서 `ORDER BY`해야 합니다.

### 3.11 인덱스와 EXPLAIN ANALYZE 실행계획

인덱스는 테이블 행에 대한 **보조 색인 자료구조**입니다. PostgreSQL의 기본 인덱스는 B-Tree로, 정렬된 키와 행 위치(TID)를 담아 `WHERE`, `JOIN`, `ORDER BY`, `MIN/MAX`를 빠르게 찾습니다. 인덱스가 없으면 `Seq Scan`(전체 테이블 스캔)으로 10만 행을 하나씩 읽지만, 적절한 인덱스가 있으면 `Index Scan` 또는 `Index Only Scan`으로 몇 천 건만 읽습니다.

**복합 인덱스**는 `(col1, col2)`처럼 여러 컬럼을 함께 저장하며 **왼쪽 접두사 규칙**을 따릅니다. `(customer_id, order_date)` 인덱스는 `WHERE customer_id = 1`과 `WHERE customer_id = 1 AND order_date >= ...`에는 타지만 `WHERE order_date >= ...` 단독에는 타지 않습니다. **커버링 인덱스**는 쿼리가 필요로 하는 모든 컬럼이 인덱스에 포함되어 테이블을 방문하지 않고 `Index Only Scan`으로 끝나는 상태를 말합니다(`INCLUDE` 절 활용).

`EXPLAIN ANALYZE`는 예상 비용뿐 아니라 **실제 실행 시간과 행 수**를 보여주는 가장 신뢰할 수 있는 진단 도구입니다. 반드시 읽어야 할 항목은 `Scan Type`(Seq/Index/Index Only), `rows`(예상) vs `actual rows`(실제), `Buffers: shared hit/read`(캐시 vs 디스크), `Execution Time`입니다. 예상과 실제 행 수가 100배 이상 벌어지면 통계 정보가 낡았다는 신호이므로 `ANALYZE table_name;`을 실행합니다.

| 실행계획 노드 | 의미 | 튜닝 포인트 |
|---|---|---|
| `Seq Scan` | 전체 스캔 | 대용량이면 WHERE/JOIN 컬럼 인덱스 검토 |
| `Index Scan` | 인덱스로 찾고 테이블 방문 | 정상적, 선택도 높을 때 유리 |
| `Index Only Scan` | 인덱스만으로 완결 | 커버링 인덱스·`INCLUDE`로 유도 |
| `Bitmap Heap Scan` | 여러 인덱스 결과 비트맵 합치기 | 조건이 여러 개일 때 |
| `Nested Loop` | 외부 행마다 내부 조회 | 내부에 인덱스 없으면 급격히 느려짐 |
| `Hash Join` | 해시 테이블로 대량 조인 | 대량 조인에 유리 |
| `Sort` / `Sort Method: external merge Disk` | 정렬이 메모리 초과 | `work_mem` 또는 인덱스 순서 활용 |

```sql
-- 인덱스 생성 전 실행계획 확인
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, customer_id, total_amount, order_date
FROM orders
WHERE customer_id = 42 AND order_date >= TIMESTAMP '2025-01-01'
ORDER BY order_date DESC;

-- 복합 인덱스 + INCLUDE(커버링): 조건/정렬/출력 컬럼을 모두 담습니다
CREATE INDEX idx_orders_customer_date
    ON orders (customer_id, order_date DESC)
    INCLUDE (total_amount);

-- 생성 후 다시 비교: Index Only Scan + Execution Time 감소 확인
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, customer_id, total_amount, order_date
FROM orders
WHERE customer_id = 42 AND order_date >= TIMESTAMP '2025-01-01'
ORDER BY order_date DESC;

-- 통계 갱신 및 인덱스 사용 여부 모니터링
ANALYZE orders;
SELECT schemaname, tablename, indexname, idx_scan, idx_tup_read
FROM pg_stat_user_indexes WHERE tablename = 'orders' ORDER BY idx_scan DESC;
```

**흔한 실수와 해결법**
- **실수:** 인덱스를 무조건 많이 만듦 → 쓰기(INSERT/UPDATE)마다 모든 인덱스를 갱신해야 해서 쓰기 성능과 디스크가 나빠집니다. 실제 쿼리 패턴을 기반으로 **선택도(selectivity)가 높은 컬럼**에만 만듭니다.
- **실수:** `WHERE LOWER(email) = 'abc@x.com'` → 함수 적용으로 인덱스 미사용. `CREATE INDEX ON customers (LOWER(email));` 같은 **표현식 인덱스**를 만듭니다.
- **실수:** `EXPLAIN`만 보고 판단 → 실제 데이터 분포와 캐시 상태를 모릅니다. 반드시 `EXPLAIN (ANALYZE, BUFFERS)`로 측정합니다.

### 3.12 페이징·N+1 최적화와 트랜잭션·ACID

**오프셋 페이징**(`LIMIT 20 OFFSET 100000`)은 건너뛸 행을 모두 읽어 버리므로 페이지 번호가 커질수록 선형적으로 느려집니다. 대안은 **커서(keyset) 페이징**입니다. 마지막으로 본 `(order_date, order_id)`를 조건으로 넘겨 인덱스를 타고 바로 다음 페이지로 이동합니다. JPA에서도 `Pageable` 대신 커서 기반 조회나 `fetch join`/`@EntityGraph`로 **N+1 문제**를 해결합니다. N+1은 부모 100건을 조회한 뒤 연관 자식 조회가 100번 더 발생하는 현상으로, `spring.jpa.show-sql`로 SQL 개수를 세면 바로 드러납니다.

트랜잭션은 여러 SQL을 **하나의 논리적 작업 단위**로 묶습니다. ACID는 원자성(Atomicity: 전부 성공하거나 전부 롤백), 일관성(Consistency: 제약·규칙 유지), 격리성(Isolation: 동시 트랜잭션이 서로 간섭하지 않음), 지속성(Durability: 커밋 결과가 영구 보존)을 뜻합니다. PostgreSQL의 기본 격리 수준은 **`READ COMMITTED`** 이며, 동시 재고 차감 같은 경쟁 조건에는 `SELECT ... FOR UPDATE`(비관적 락) 또는 낙관적 락(`@Version`)으로 대응합니다.

| 격리 수준 | Dirty Read | Non-repeatable Read | Phantom Read | PostgreSQL 기본 |
|---|---|---|---|---|
| `READ UNCOMMITTED` | 가능 | 가능 | 가능 | (PostgreSQL은 READ COMMITTED로 승격) |
| `READ COMMITTED` | 불가 | 가능 | 가능 | ✅ 기본값 |
| `REPEATABLE READ` | 불가 | 불가 | 가능(PostgreSQL은 불가) | - |
| `SERIALIZABLE` | 불가 | 불가 | 불가 | - |

```sql
-- 커서 페이징: 마지막 페이지의 (order_date, order_id)를 이어서 조회
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE (order_date, order_id) < (TIMESTAMP '2025-02-01 12:00:00+09', 1050)
ORDER BY order_date DESC, order_id DESC
LIMIT 20;

-- 트랜잭션 + 재고 차감(비관적 락): 잔여 재고 음수 방지
BEGIN;
SELECT stock FROM products WHERE product_id = 1 FOR UPDATE;
-- 애플리케이션에서 stock >= quantity 확인 후
UPDATE products SET stock = stock - 1 WHERE product_id = 1;
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (1001, 1, 1, 129000);
COMMIT;
-- 실패 시 ROLLBACK;
```

```java
// JPA N+1 해결: fetch join으로 부모+자식을 한 번의 SQL로 조회
// OrderRepository.java
public interface OrderRepository extends JpaRepository<Order, Long> {
    @Query("SELECT DISTINCT o FROM Order o JOIN FETCH o.orderItems WHERE o.id = :id")
    Optional<Order> findWithItemsById(@Param("id") Long id);
}
```

**흔한 실수와 해결법**
- **실수:** `OFFSET` 페이징에서 정렬 기준이 유일하지 않아 페이지 경계에서 행이 중복/누락 → 정렬 키 마지막에 **PK**를 추가합니다(`ORDER BY order_date DESC, order_id DESC`).
- **실수:** `@Transactional` 없이 여러.repository 호출 → 중간 실패 시 일부만 저장됩니다. 서비스 계층 메서드에 `@Transactional`을 붙입니다.
- **실수:** 재고 확인(`SELECT`)과 차감(`UPDATE`) 사이에 다른 트랜잭션이 끼어들어 음수 재고 발생 → `FOR UPDATE`로 행 락을 잡거나 원자적 `UPDATE ... WHERE stock >= quantity`를 사용합니다.

---

## 4. 실습 가이드 (단계별 따라하기)

### 실습 1. DTO 검증·전역 예외 처리·테스트 자동화 (D21, 4h)

**목표:** 요청 DTO 검증을 적용하고, 모든 실패 응답을 `ErrorResponse`로 표준화한 뒤 JUnit 5로 성공/실패 케이스를 자동 검증합니다.
**준비물:** JDK 17, IntelliJ IDEA(또는 VS Code), Maven, 4주차 쇼핑몰 프로젝트 폴더, Postman.

**1단계 — 의존성 추가 및 엔티티 정리**
`pom.xml`에 `spring-boot-starter-validation`, `lombok`, `h2`(테스트용)를 추가합니다. 엔티티는 `Account`(회원)와 `Product`(상품) 두 개로 통일합니다.

```java
// src/main/java/com/skala/shop/domain/Account.java
package com.skala.shop.domain;

import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "accounts")
@Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class Account {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 120)
    private String email;

    @Column(nullable = false)
    private String password;      // BCrypt 해시 저장

    @Column(nullable = false, length = 50)
    private String name;

    @Column(nullable = false, length = 20)
    private String role;          // ROLE_USER / ROLE_ADMIN

    @Builder
    public Account(String email, String password, String name, String role) {
        this.email = email;
        this.password = password;
        this.name = name;
        this.role = role == null ? "ROLE_USER" : role;
    }
}
```

```java
// src/main/java/com/skala/shop/domain/Product.java
package com.skala.shop.domain;

import jakarta.persistence.*;
import lombok.*;
import java.math.BigDecimal;

@Entity
@Table(name = "products")
@Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class Product {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 100)
    private String name;

    @Column(nullable = false, length = 40)
    private String category;

    @Column(nullable = false, precision = 12, scale = 2)
    private BigDecimal price;

    @Column(nullable = false)
    private Integer stock;

    @Builder
    public Product(String name, String category, BigDecimal price, Integer stock) {
        this.name = name;
        this.category = category;
        this.price = price;
        this.stock = stock;
    }

    public void decreaseStock(int quantity) {
        if (this.stock < quantity) {
            throw new IllegalStateException("재고가 부족합니다: 보유=" + this.stock);
        }
        this.stock -= quantity;
    }
}
```

**2단계 — DTO 작성**
3.1절의 `SignUpRequest`, `ProductCreateRequest`를 `com.skala.shop.dto` 패키지에 생성하고, 응답 DTO `ProductResponse`를 추가합니다.

```java
// src/main/java/com/skala/shop/dto/ProductResponse.java
package com.skala.shop.dto;

import com.skala.shop.domain.Product;
import java.math.BigDecimal;

public record ProductResponse(Long id, String name, String category,
                              BigDecimal price, Integer stock) {
    public static ProductResponse from(Product p) {
        return new ProductResponse(p.getId(), p.getName(), p.getCategory(),
                                   p.getPrice(), p.getStock());
    }
}
```

**3단계 — Repository·Service 작성**
이메일 중복 검사와 재고 차감 로직을 서비스에 둡니다.

```java
// src/main/java/com/skala/shop/repository/AccountRepository.java
package com.skala.shop.repository;

import com.skala.shop.domain.Account;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.Optional;

public interface AccountRepository extends JpaRepository<Account, Long> {
    Optional<Account> findByEmail(String email);
    boolean existsByEmail(String email);
}
```

```java
// src/main/java/com/skala/shop/repository/ProductRepository.java
package com.skala.shop.repository;

import com.skala.shop.domain.Product;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ProductRepository extends JpaRepository<Product, Long> {}
```

```java
// src/main/java/com/skala/shop/service/AccountService.java
package com.skala.shop.service;

import com.skala.shop.domain.Account;
import com.skala.shop.dto.SignUpRequest;
import com.skala.shop.repository.AccountRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
@RequiredArgsConstructor
public class AccountService {
    private final AccountRepository accountRepository;
    private final PasswordEncoder passwordEncoder;

    @Transactional
    public Long signUp(SignUpRequest request) {
        if (accountRepository.existsByEmail(request.email())) {
            log.warn("중복 이메일 가입 시도: {}", request.email());
            throw new IllegalStateException("이미 사용 중인 이메일입니다");
        }
        Account account = Account.builder()
            .email(request.email().toLowerCase())
            .password(passwordEncoder.encode(request.password()))
            .name(request.name())
            .role("ROLE_USER")
            .build();
        Account saved = accountRepository.save(account);
        log.info("회원가입 완료: accountId={}", saved.getId());
        return saved.getId();
    }
}
```

```java
// src/main/java/com/skala/shop/service/ProductService.java
package com.skala.shop.service;

import com.skala.shop.dto.ProductCreateRequest;
import com.skala.shop.dto.ProductResponse;
import com.skala.shop.domain.Product;
import com.skala.shop.repository.ProductRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.util.List;
import java.util.NoSuchElementException;

@Slf4j
@Service
@RequiredArgsConstructor
public class ProductService {
    private final ProductRepository productRepository;

    @Transactional(readOnly = true)
    public List<ProductResponse> findAll() {
        return productRepository.findAll().stream().map(ProductResponse::from).toList();
    }

    @Transactional(readOnly = true)
    public ProductResponse findById(Long id) {
        return productRepository.findById(id).map(ProductResponse::from)
            .orElseThrow(() -> new NoSuchElementException("상품을 찾을 수 없습니다: " + id));
    }

    @Transactional
    public ProductResponse create(ProductCreateRequest request) {
        Product saved = productRepository.save(Product.builder()
            .name(request.name()).category(request.category())
            .price(request.price()).stock(request.stock()).build());
        log.info("상품 등록: id={}", saved.getId());
        return ProductResponse.from(saved);
    }

    @Transactional
    public ProductResponse purchase(Long id, int quantity) {
        Product product = productRepository.findById(id)
            .orElseThrow(() -> new NoSuchElementException("상품을 찾을 수 없습니다: " + id));
        product.decreaseStock(quantity);   // 더티 체킹으로 UPDATE 자동 반영
        return ProductResponse.from(product);
    }
}
```

**4단계 — 컨트롤러와 예외 핸들러 연결**
3.2절의 `ErrorResponse`, `GlobalExceptionHandler`를 `com.skala.shop.exception`에 생성하고 컨트롤러에 `@Valid`를 붙입니다.

```java
// src/main/java/com/skala/shop/controller/AccountController.java
package com.skala.shop.controller;

import com.skala.shop.dto.SignUpRequest;
import com.skala.shop.service.AccountService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/accounts")
@RequiredArgsConstructor
public class AccountController {
    private final AccountService accountService;

    @PostMapping("/signup")
    public ResponseEntity<Long> signUp(@RequestBody @Valid SignUpRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED).body(accountService.signUp(request));
    }
}
```

```java
// src/main/java/com/skala/shop/controller/ProductController.java
package com.skala.shop.controller;

import com.skala.shop.dto.ProductCreateRequest;
import com.skala.shop.dto.ProductResponse;
import com.skala.shop.service.ProductService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.List;

@RestController
@RequestMapping("/api/products")
@RequiredArgsConstructor
public class ProductController {
    private final ProductService productService;

    @GetMapping
    public List<ProductResponse> list() { return productService.findAll(); }

    @GetMapping("/{id}")
    public ProductResponse detail(@PathVariable Long id) { return productService.findById(id); }

    @PostMapping
    public ResponseEntity<ProductResponse> create(
        @RequestBody @Valid ProductCreateRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED).body(productService.create(request));
    }

    @PostMapping("/{id}/purchase")
    public ProductResponse purchase(@PathVariable Long id,
                                    @RequestParam(defaultValue = "1") int quantity) {
        return productService.purchase(id, quantity);
    }
}
```

**5단계 — JUnit 5 단위 테스트와 MockMvc 통합 테스트 작성**

```java
// src/test/java/com/skala/shop/service/ProductServiceTest.java
package com.skala.shop.service;

import com.skala.shop.domain.Product;
import com.skala.shop.repository.ProductRepository;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import java.math.BigDecimal;
import java.util.NoSuchElementException;
import java.util.Optional;
import static org.assertj.core.api.Assertions.*;
import static org.mockito.BDDMockito.*;

@ExtendWith(MockitoExtension.class)
class ProductServiceTest {
    @Mock ProductRepository productRepository;
    @InjectMocks ProductService productService;

    @Test @DisplayName("재고가 충분하면 차감이 성공한다")
    void purchaseSuccess() {
        Product p = Product.builder().name("키보드").category("전자기기")
            .price(new BigDecimal("89000")).stock(5).build();
        given(productRepository.findById(1L)).willReturn(Optional.of(p));

        var result = productService.purchase(1L, 2);

        assertThat(result.stock()).isEqualTo(3);
        then(productRepository).should().findById(1L);
    }

    @Test @DisplayName("재고보다 많이 주문하면 IllegalStateException이 발생한다")
    void purchaseOutOfStock() {
        Product p = Product.builder().name("키보드").category("전자기기")
            .price(new BigDecimal("89000")).stock(1).build();
        given(productRepository.findById(1L)).willReturn(Optional.of(p));

        assertThatThrownBy(() -> productService.purchase(1L, 3))
            .isInstanceOf(IllegalStateException.class)
            .hasMessageContaining("재고가 부족");
        assertThat(p.getStock()).isEqualTo(1);   // 롤백 대상이므로 변경되지 않음
    }

    @Test @DisplayName("없는 상품 조회 시 NoSuchElementException이 발생한다")
    void notFound() {
        given(productRepository.findById(99L)).willReturn(Optional.empty());
        assertThatThrownBy(() -> productService.purchase(99L, 1))
            .isInstanceOf(NoSuchElementException.class);
    }
}
```

```java
// src/test/java/com/skala/shop/controller/ProductApiTest.java
package com.skala.shop.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.skala.shop.dto.ProductCreateRequest;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;
import java.math.BigDecimal;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class ProductApiTest {
    @Autowired MockMvc mockMvc;
    @Autowired ObjectMapper objectMapper;

    @Test @DisplayName("잘못된 상품 등록 요청은 400과 필드별 오류를 반환한다")
    void invalidCreateReturns400() throws Exception {
        String body = objectMapper.writeValueAsString(
            new ProductCreateRequest("", new BigDecimal("-100"), -1, ""));

        mockMvc.perform(post("/api/products")
                .contentType(MediaType.APPLICATION_JSON).content(body))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.code").value("INVALID_INPUT"))
            .andExpect(jsonPath("$.errors.price").exists())
            .andExpect(jsonPath("$.errors.stock").exists())
            .andExpect(jsonPath("$.errors.name").exists());
    }

    @Test @DisplayName("올바른 요청은 201과 생성된 상품을 반환한다")
    void validCreateReturns201() throws Exception {
        String body = objectMapper.writeValueAsString(
            new ProductCreateRequest("에코 백팩", "잡화", new BigDecimal("45000"), 10));

        mockMvc.perform(post("/api/products")
                .contentType(MediaType.APPLICATION_JSON).content(body))
            .andExpect(status().isCreated())
            .andExpect(jsonPath("$.name").value("에코 백팩"))
            .andExpect(jsonPath("$.stock").value(10));
    }
}
```

**6단계 — 검증 방법(기대 출력)**
`mvn test` 실행 시 `BUILD SUCCESS`, 테스트 5건 이상 통과를 확인합니다. 애플리케이션을 띄우고 Postman으로 `POST /api/accounts/signup`에 `{"email":"bad","password":"123","name":"a"}`를 보내면 다음과 같은 응답이 나와야 합니다.

```json
{
  "timestamp": "2026-01-12T10:20:30.123",
  "status": 400,
  "code": "INVALID_INPUT",
  "message": "요청 값이 올바르지 않습니다",
  "errors": {
    "email": "올바른 이메일 형식이 아닙니다",
    "password": "비밀번호는 8~64자여야 합니다",
    "name": "이름은 2~30자여야 합니다"
  }
}
```

**막힐 때 체크리스트**
- `MethodArgumentNotValidException`이 잡히지 않는가? → `spring-boot-starter-validation` 의존성과 `@Valid`를 확인합니다.
- `mvn test`에서 `Hibernate` Dialect 오류가 나는가? → `src/test/resources/application.yml`에 H2(`jdbc:h2:mem:testdb`, `MODE=PostgreSQL`)를 설정합니다.
- `ErrorResponse`의 `timestamp` 직렬화 오류가 나는가? → `spring-boot-starter-web`에 `jackson-datatype-jsr310`이 기본 포함되는지 확인합니다.
- `@Transactional` 테스트에서 데이터가 남는가? → 테스트 클래스에 `@Transactional`을 붙이면 각 테스트 종료 시 롤백됩니다.

### 실습 2. JWT 로그인·권한 제어·Swagger 연동 (D22, 4h)

**목표:** jjwt 0.12.x로 Access/Refresh 토큰을 발급·검증하고, 역할별 URL 접근 제어와 Swagger UI 인증 버튼을 완성합니다.
**준비물:** 실습 1 완성 프로젝트, 3.5절의 `pom.xml` 의존성.

**1단계 — 인증 DTO와 설정 클래스 작성**
`LoginRequest`, `TokenResponse` 레코드와 3.4절 `SecurityConfig`, 3.5절 `JwtTokenProvider`·`JwtAuthenticationFilter`·`WebConfig`를 각 패키지에 배치합니다.

```java
// src/main/java/com/skala/shop/dto/AuthDtos.java
package com.skala.shop.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;

public final class AuthDtos {
    private AuthDtos() {}

    public record LoginRequest(
        @NotBlank @Email String email,
        @NotBlank String password) {}

    public record TokenResponse(
        String grantType, String accessToken, String refreshToken, Long expiresIn) {}
}
```

**2단계 — AuthService 구현 (회원가입·로그인·재발급)**

```java
// src/main/java/com/skala/shop/service/AuthService.java
package com.skala.shop.service;

import com.skala.shop.domain.Account;
import com.skala.shop.dto.*;
import com.skala.shop.repository.AccountRepository;
import com.skala.shop.security.JwtTokenProvider;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
@RequiredArgsConstructor
public class AuthService {
    private final AccountRepository accountRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtTokenProvider jwtTokenProvider;

    @Transactional
    public Long register(SignUpRequest request) {
        if (accountRepository.existsByEmail(request.email().toLowerCase())) {
            throw new IllegalStateException("이미 사용 중인 이메일입니다");
        }
        Account account = accountRepository.save(Account.builder()
            .email(request.email().toLowerCase())
            .password(passwordEncoder.encode(request.password()))
            .name(request.name())
            .role("ROLE_USER")
            .build());
        log.info("가입 완료: {}", account.getEmail());
        return account.getId();
    }

    @Transactional(readOnly = true)
    public AuthDtos.TokenResponse login(AuthDtos.LoginRequest request) {
        Account account = accountRepository.findByEmail(request.email().toLowerCase())
            .orElseThrow(() -> new IllegalStateException("이메일 또는 비밀번호가 올바르지 않습니다"));
        if (!passwordEncoder.matches(request.password(), account.getPassword())) {
            log.warn("로그인 실패: {}", request.email());
            throw new IllegalStateException("이메일 또는 비밀번호가 올바르지 않습니다");
        }
        String access = jwtTokenProvider.createAccessToken(
            String.valueOf(account.getId()), account.getRole());
        String refresh = jwtTokenProvider.createRefreshToken(String.valueOf(account.getId()));
        return new AuthDtos.TokenResponse("Bearer", access, refresh, 3600L);
    }

    @Transactional(readOnly = true)
    public AuthDtos.TokenResponse refresh(String refreshToken) {
        String subject = jwtTokenProvider.validateAndGetSubject(refreshToken);
        Account account = accountRepository.findById(Long.valueOf(subject))
            .orElseThrow(() -> new IllegalStateException("회원을 찾을 수 없습니다"));
        String access = jwtTokenProvider.createAccessToken(
            subject, account.getRole());
        return new AuthDtos.TokenResponse("Bearer", access, refreshToken, 3600L);
    }
}
```

**3단계 — AuthController와 관리자 전용 엔드포인트**

```java
// src/main/java/com/skala/shop/controller/AuthController.java
package com.skala.shop.controller;

import com.skala.shop.dto.AuthDtos;
import com.skala.shop.dto.SignUpRequest;
import com.skala.shop.service.AuthService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@Tag(name = "인증", description = "회원가입·로그인·토큰 재발급")
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {
    private final AuthService authService;

    @Operation(summary = "회원가입")
    @PostMapping("/register")
    public ResponseEntity<Long> register(@RequestBody @Valid SignUpRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED).body(authService.register(request));
    }

    @Operation(summary = "로그인 후 Access/Refresh 토큰 발급")
    @PostMapping("/login")
    public AuthDtos.TokenResponse login(@RequestBody @Valid AuthDtos.LoginRequest request) {
        return authService.login(request);
    }

    @Operation(summary = "Refresh 토큰으로 Access 토큰 재발급")
    @PostMapping("/refresh")
    public AuthDtos.TokenResponse refresh(@RequestBody java.util.Map<String, String> body) {
        return authService.refresh(body.get("refreshToken"));
    }
}
```

```java
// src/main/java/com/skala/shop/controller/AdminController.java
package com.skala.shop.controller;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;
import java.util.Map;

@Tag(name = "관리자", description = "ROLE_ADMIN만 접근 가능")
@RestController
@RequestMapping("/api/admin")
public class AdminController {

    @Operation(summary = "현재 인증된 관리자 정보 확인")
    @GetMapping("/me")
    public Map<String, Object> me(Authentication authentication) {
        return Map.of("subject", authentication.getName(),
                      "authorities", authentication.getAuthorities());
    }
}
```

**4단계 — profile 분리 및 관리자 계정 부트스트랩**

```yaml
# src/main/resources/application-prod.yml
spring:
  datasource:
    url: ${DB_URL}
    username: ${DB_USERNAME}
    password: ${DB_PASSWORD}
  jpa:
    show-sql: false
    hibernate:
      ddl-auto: validate
jwt:
  secret: ${JWT_SECRET}     # 32바이트 이상 랜덤 문자열, 저장소에 커밋 금지
logging:
  level:
    root: WARN
    com.skala.shop: INFO
```

```java
// src/main/java/com/skala/shop/config/AdminBootstrap.java
package com.skala.shop.config;

import com.skala.shop.domain.Account;
import com.skala.shop.repository.AccountRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.security.crypto.password.PasswordEncoder;

@Configuration
@Profile("dev")           // 개발 환경에서만 관리자 계정을 자동 생성합니다
@RequiredArgsConstructor
public class AdminBootstrap {
    private final AccountRepository accountRepository;
    private final PasswordEncoder passwordEncoder;

    @Bean
    public CommandLineRunner createAdmin() {
        return args -> {
            if (!accountRepository.existsByEmail("admin@skala.kr")) {
                accountRepository.save(Account.builder()
                    .email("admin@skala.kr")
                    .password(passwordEncoder.encode("Admin1234!"))
                    .name("관리자")
                    .role("ROLE_ADMIN")
                    .build());
            }
        };
    }
}
```

**5단계 — Postman 시나리오 및 Swagger 확인**
① `POST /api/auth/login`에 `{"email":"admin@skala.kr","password":"Admin1234!"}` → Access/Refresh 토큰 획득. ② `GET /api/products`는 토큰 없이 200. ③ `POST /api/products`는 토큰 없이 403, `Authorization: Bearer <ADMIN_TOKEN>`이면 201. ④ 일반 회원 토큰으로 `POST /api/products` → 403. ⑤ `http://localhost:8080/swagger-ui/index.html` 접속 → 우측 상단 **Authorize**에 `Bearer <ADMIN_TOKEN>` 입력 후 `Try it out` 실행. ⑥ 변조된 토큰 마지막 문자를 바꿔 호출 → 401 + `INVALID_TOKEN`.

**6단계 — 검증 방법(기대 출력)**
로그인 성공 응답 예시:

```json
{
  "grantType": "Bearer",
  "accessToken": "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIiwicm9sZSI6IlJPTEVfQURNSU4iLCJpYXQiOjE3Njc4MDgwMDAsImV4cCI6MTc2NzgxMTYwMH0.signature",
  "refreshToken": "eyJhbGciOiJIUzI1NiJ9...",
  "expiresIn": 3600
}
```

`https://jwt.io`에 accessToken을 붙여 넣으면 `role: "ROLE_ADMIN"` 클레임이 보입니다. (실습용 토큰이므로 실제 키는 입력하지 않습니다.)

**막힐 때 체크리스트**
- `WeakKeyException` → `jwt.secret`이 32바이트 이상인지 확인합니다.
- 로그인은 성공하는데 `POST /api/products`가 403 → 토큰의 `role`이 `ROLE_ADMIN`인지, `SecurityConfig`의 `requestMatchers` 순서가 올바른지 확인합니다.
- Swagger에서 403 → `permitAll`에 `/v3/api-docs/**`, `/swagger-ui/**`가 포함됐는지, `springdoc` 버전이 Boot 3.x용인지 확인합니다.
- CORS 오류가 브라우저 콘솔에만 남음 → `OPTIONS` 프리플라이트 허용과 프론트 origin 문자열을 정확히 맞춥니다.

### 실습 3. PostgreSQL 스키마 구축과 매출 분석 쿼리 (D23~D24, 8h)

**목표:** DBeaver/psql로 쇼핑몰 4개 표를 생성하고 샘플 데이터를 넣은 뒤, 4종 JOIN·GROUP BY·CTE로 실무 분석 쿼리 8개를 작성합니다.
**준비물:** PostgreSQL 16, DBeaver, 3.6~3.10절 SQL 블록.

**1단계 — DB 및 사용자 생성**
```sql
-- 관리자(postgres)로 실행
CREATE USER skala WITH PASSWORD 'skala1234';
CREATE DATABASE skala_shop OWNER skala;
GRANT ALL PRIVILEGES ON DATABASE skala_shop TO skala;
```

**2단계 — DDL 실행**
3.8절의 `CREATE TABLE` 전체를 `schema.sql`로 저장하고 `psql -h localhost -U skala -d skala_shop -f schema.sql`로 실행합니다. `\dt`로 4개 표를 확인합니다.

**3단계 — 샘플 데이터 충분히 적재**
고객 20명(도시 Seoul/Busan/Daegu/Incheon, 등급 BASIC/SILVER/GOLD), 상품 20개(카테고리 4종), 주문 80건(2025-01 ~ 2025-06), 주문상세 120건 이상을 `generate_series`로 생성합니다.

```sql
-- sample_data.sql
TRUNCATE TABLE order_items, orders, products, customers RESTART IDENTITY CASCADE;

INSERT INTO customers (email, name, city, tier, created_at)
SELECT 'user' || n || '@skala.kr',
       '고객' || lpad(n::text, 2, '0'),
       (ARRAY['Seoul','Busan','Daegu','Incheon'])[1 + (n - 1) % 4],
       (ARRAY['BASIC','SILVER','GOLD'])[1 + (n - 1) % 3],
       TIMESTAMP '2025-01-01' + (n || ' days')::interval
FROM generate_series(1, 20) AS n;

INSERT INTO products (name, category, price, stock)
SELECT (ARRAY['무선 이어폰','기계식 키보드','에코 백팩','프리미엄 원두',
              '모니터 암','USB-C 허브','텀블러','데스크 매트',
              '노트북 파우치','블루투스 스피커'])[1 + (n - 1) % 10] || ' ' || n,
       (ARRAY['전자기기','잡화','식품','생활용품'])[1 + (n - 1) % 4],
       (10000 + n * 6500)::numeric(12,2),
       50 + n * 10
FROM generate_series(1, 20) AS n;

-- 주문 80건: 고객 1~20, 2025년 1~6월에 고르게 분포
INSERT INTO orders (customer_id, order_date, status, total_amount)
SELECT 1 + ((n - 1) % 20),
       TIMESTAMP '2025-01-01 09:00:00+09'
         + ((n * 2) % 180) * INTERVAL '1 day'
         + ((n % 10)) * INTERVAL '1 hour',
       CASE WHEN n % 17 = 0 THEN 'CANCELLED' ELSE 'PAID' END,
       0
FROM generate_series(1, 80) AS n;

-- 주문상세: 주문마다 1~2개 상품
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT o.order_id,
       1 + ((o.order_id + s.i - 1) % 20),
       CASE WHEN s.i = 1 THEN 1 + (o.order_id % 3) ELSE 1 END,
       p.price
FROM orders o
CROSS JOIN (VALUES (1), (2)) AS s(i)
JOIN products p ON p.product_id = 1 + ((o.order_id + s.i - 1) % 20)
WHERE s.i = 1 OR o.order_id % 2 = 0;

-- 주문 총액을 상세 합계로 보정 (비정규화 컬럼 정합성)
UPDATE orders o
SET total_amount = sub.line_sum
FROM (
    SELECT order_id, SUM(quantity * unit_price) AS line_sum
    FROM order_items GROUP BY order_id
) sub
WHERE o.order_id = sub.order_id;

SELECT (SELECT count(*) FROM customers) AS customers,
       (SELECT count(*) FROM products)   AS products,
       (SELECT count(*) FROM orders)     AS orders,
       (SELECT count(*) FROM order_items) AS order_items;
-- 기대 출력: 20 | 20 | 80 | 120
```

**4단계 — 분석 쿼리 1~4: 고객별 주문금액·월별 매출**
```sql
-- ① 고객별 결제 주문 건수와 총 주문금액 (주문 0건 고객 포함)
SELECT c.customer_id, c.name, c.tier,
       COUNT(o.order_id) FILTER (WHERE o.status = 'PAID') AS paid_orders,
       COALESCE(SUM(o.total_amount) FILTER (WHERE o.status = 'PAID'), 0) AS paid_amount
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name, c.tier
ORDER BY paid_amount DESC, c.customer_id
LIMIT 10;

-- ② 월별 매출(결제 완료 기준) + 전월 대비 증감률
WITH monthly AS (
    SELECT date_trunc('month', order_date)::date AS sales_month,
           SUM(total_amount) AS revenue,
           COUNT(*) AS order_count
    FROM orders
    WHERE status = 'PAID'
    GROUP BY 1
)
SELECT sales_month, revenue, order_count,
       LAG(revenue) OVER (ORDER BY sales_month) AS prev_revenue,
       ROUND((revenue - LAG(revenue) OVER (ORDER BY sales_month))
             / NULLIF(LAG(revenue) OVER (ORDER BY sales_month), 0) * 100, 1) AS mom_pct
FROM monthly
ORDER BY sales_month;
```

**5단계 — 분석 쿼리 5~8: 인기 상품 Top N·재구매율 등**
```sql
-- ③ 인기 상품 Top 5 (판매 수량 기준)
SELECT p.product_id, p.name, p.category,
       SUM(oi.quantity) AS units_sold,
       SUM(oi.quantity * oi.unit_price) AS sales_amount
FROM order_items oi
JOIN orders o  ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'PAID'
GROUP BY p.product_id, p.name, p.category
ORDER BY units_sold DESC, sales_amount DESC
LIMIT 5;

-- ④ 재구매율: 결제 주문이 2건 이상인 고객 / 결제 고객 전체
WITH per_customer AS (
    SELECT customer_id, COUNT(*) AS paid_count
    FROM orders
    WHERE status = 'PAID'
    GROUP BY customer_id
)
SELECT COUNT(*) AS paid_customers,
       COUNT(*) FILTER (WHERE paid_count >= 2) AS repeat_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE paid_count >= 2) / NULLIF(COUNT(*), 0), 1)
         AS repeat_rate_pct
FROM per_customer;

-- ⑤ 카테고리별 매출 비중
SELECT p.category, SUM(oi.quantity * oi.unit_price) AS sales_amount,
       ROUND(100.0 * SUM(oi.quantity * oi.unit_price)
             / SUM(SUM(oi.quantity * oi.unit_price)) OVER (), 1) AS share_pct
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'PAID'
GROUP BY p.category ORDER BY sales_amount DESC;

-- ⑥ 최근 30일 주문이 없는 휴면 고객
SELECT c.customer_id, c.name, MAX(o.order_date) AS last_order_date
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.status = 'PAID'
GROUP BY c.customer_id, c.name
HAVING MAX(o.order_date) IS NULL
    OR MAX(o.order_date) < TIMESTAMP '2025-06-01'
ORDER BY last_order_date NULLS FIRST;
```

**6단계 — 검증 방법(기대 출력)**
①의 합계는 ②의 월별 매출 합계와 일치해야 합니다. ④의 재구매율은 0~100 사이의 백분율로 출력됩니다. `EXPLAIN`을 붙여 각 쿼리가 `Hash Join`·`HashAggregate`를 쓰는지 확인하고, 결과를 `analytics.sql` 주석에 기록합니다.

**막힐 때 체크리스트**
- `generate_series`에서 `(ARRAY[...])[1 + ...]` 인덱스 오류 → PostgreSQL 배열은 **1부터** 시작합니다.
- `total_amount`이 0으로 남음 → `UPDATE ... FROM` 실행 순서를 확인합니다.
- `FILTER (WHERE ...)` 문법 오류 → PostgreSQL 9.4 이상인지, 괄호가 올바른지 확인합니다.
- `NULLIF(..., 0)`을 빼먹어 0으로 나누기 오류 → 분모가 0일 수 있는 증감률·비율은 항상 `NULLIF`로 감쌉니다.

### 실습 4. 10만 건 더미 데이터 인덱스 튜닝 실험 (D25, 4h)

**목표:** `generate_series`로 10만 건 이상 주문 데이터를 생성하고, 인덱스 생성 전/후 `EXPLAIN (ANALYZE, BUFFERS)` 시간·스캔 방식·버퍼 수를 비교해 튜닝 보고서를 작성합니다.
**준비물:** 실습 3 DB, `psql` 또는 DBeaver, 스톱워치(측정 기록용).

**1단계 — 대용량 데이터 생성**
```sql
-- index_lab.sql : 기존 80건에 12만 건 추가 (총 120,080건)
INSERT INTO orders (customer_id, order_date, status, total_amount)
SELECT 1 + ((n - 1) % 20),
       TIMESTAMP '2024-01-01 00:00:00+09'
         + ((n * 37) % 730) * INTERVAL '1 day'
         + (n % 24) * INTERVAL '1 hour',
       CASE WHEN n % 20 = 0 THEN 'CANCELLED' ELSE 'PAID' END,
       (10000 + (n % 200) * 750)::numeric(12,2)
FROM generate_series(1, 120000) AS n;

ANALYZE orders;
SELECT count(*) FROM orders;   -- 120080
```

**2단계 — 인덱스 전 기본 검증 쿼리**
```sql
\timing on
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, customer_id, total_amount, order_date
FROM orders
WHERE customer_id = 7 AND order_date >= TIMESTAMP '2025-01-01'
ORDER BY order_date DESC
LIMIT 20;
```
기대 출력: `Seq Scan on orders` / `Rows Removed by Filter: ~119900` / `Execution Time: 수백 ms ~ 1s 이상` / `Buffers: shared read` 다수.

**3단계 — 복합 + 커버링 인덱스 생성**
```sql
CREATE INDEX idx_orders_customer_date_cover
    ON orders (customer_id, order_date DESC)
    INCLUDE (total_amount);
ANALYZE orders;
```

**4단계 — 인덱스 후 동일 쿼리 재측정**
```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, customer_id, total_amount, order_date
FROM orders
WHERE customer_id = 7 AND order_date >= TIMESTAMP '2025-01-01'
ORDER BY order_date DESC
LIMIT 20;
```
기대 출력: `Index Only Scan using idx_orders_customer_date_cover` / `Heap Fetches: 0~적은 수` / `Execution Time: 0.1~2 ms` / `Buffers: shared hit` 소수.

**5단계 — 페이징 최적화 비교**
```sql
-- 느린 오프셋 페이징
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, order_date, total_amount FROM orders
ORDER BY order_date DESC, order_id DESC LIMIT 20 OFFSET 100000;

-- 빠른 커서 페이징
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, order_date, total_amount FROM orders
WHERE (order_date, order_id) < (TIMESTAMP '2024-08-15 12:00:00+09', 60000)
ORDER BY order_date DESC, order_id DESC LIMIT 20;
```

**6단계 — 튜닝 보고서 작성 및 검증**
`tuning_report.md`에 아래 표를 채워 제출합니다.

| 측정 항목 | 인덱스 전 | 인덱스 후 | 개선 배수 |
|---|---|---|---|
| Scan Type | `Seq Scan` | `Index Only Scan` | - |
| Execution Time | 예: 640 ms | 예: 0.18 ms | 약 3,500배 |
| Shared Buffers | 예: 1,500 | 예: 4 | 약 375배 |
| Rows Removed by Filter | 예: 119,900 | 예: 0 | - |

**막힐 때 체크리스트**
- `Index Only Scan`인데 `Heap Fetches`가 많음 → `VACUUM ANALYZE orders;`로 가시성 맵을 갱신합니다.
- 인덱스를 만들었는데도 `Seq Scan`이 나옴 → 조건이 전체 행의 대부분을 선택하거나, 컬럼 순서가 왼쪽 접두사 규칙을 어겼습니다. `ORDER BY`·`WHERE` 조합을 점검합니다.
- 실행 시간이 매번 다름 → 첫 실행은 디스크 read, 두 번째는 캐시 hit입니다. 3회 이상 실행해 중앙값을 기록합니다.
- INSERT가 느려짐 → 인덱스가 쓰기 비용을 높이는 정상 현상입니다. 대량 적재는 **인덱스 생성 전에** 수행하는 순서를 권장합니다.

---

## 5. 미니 프로젝트 / 종합 과제

### 과제명: 「보안 쇼핑몰 API v2 + PostgreSQL 매출 분석 대시보드 데이터셋」

**목표:** JWT 인증·표준 에러 응답을 갖춘 쇼핑몰 백엔드 API와, 그 도메인을 PostgreSQL에 적재해 의사결정에 쓸 수 있는 분석 쿼리·인덱스 튜닝 결과를 하나의 저장소로 완성합니다. 9주차 이후 Spring AI·Tool Calling에서 "주문 조회 도구"로 확장할 데이터 계약(API·스키마)을 미리 정립하는 것이 핵심입니다.

**필수 요구사항 (5개)**
1. **검증·에러 표준화:** 모든 요청 DTO에 Bean Validation을 적용하고, `ErrorResponse` + `@RestControllerAdvice`로 400/404/409/500이 동일한 JSON 스키마를 반환해야 합니다.
2. **JWT 보안:** jjwt 0.12.x로 Access/Refresh 토큰을 발급·검증하고, `ROLE_USER`는 조회/구매만, `ROLE_ADMIN`은 상품 등록·수정·삭제를 할 수 있어야 합니다. 비밀번호는 BCrypt로 저장합니다.
3. **문서화·테스트:** Swagger UI에서 인증 버튼으로 모든 엔드포인트를 호출 가능해야 하며, JUnit 5 테스트가 검증 실패·인증 실패·정상 흐름을 최소 10건 이상 커버해야 합니다.
4. **DB 적재·분석:** PostgreSQL 4개 표에 고객 20명·상품 20개·주문 10만 건 이상을 적재하고, 고객별 주문금액·월별 매출·인기 상품 Top 5·재구매율 쿼리를 `analytics.sql`로 제출해야 합니다.
5. **성능 튜닝:** `EXPLAIN (ANALYZE, BUFFERS)` 전/후 캡처와 측정표를 포함한 `tuning_report.md`를 작성하고, `Seq Scan → Index Only Scan` 전환을 설명해야 합니다.

**도전 요구사항 (2개)**
1. **Refresh Token 회전(Rotation):** 재발급 시 기존 Refresh Token을 무효화하고 새 토큰을 발급하도록 개선합니다.
2. **커서 페이징 API:** `GET /api/orders?cursorDate=...&cursorId=...&size=20` 엔드포인트를 구현하고 `OFFSET` 대비 실행 시간을 비교합니다.

**제출물**
- **GitHub 저장소 주소** (README 포함, `.env`/`application-prod.yml`의 시크릿 값은 커밋 금지, `.gitignore` 적용)
- `backend/` (Spring Boot 프로젝트 + `src/test` 리포트), `sql/schema.sql`, `sql/sample_data.sql`, `sql/analytics.sql`, `sql/index_lab.sql`, `docs/tuning_report.md`, `postman/skala-shop.postman_collection.json`
- **README 필수 항목:** 실행 방법(Java 17·PostgreSQL 16·`mvn spring-boot:run`), profile 설명, API 목록 표, ERD 이미지 또는 Mermaid 다이어그램, 튜닝 요약 표, 팀원 역할 분담
- **제출 기한:** D25 오후 리뷰 종료 전(금요일 17:00), GitHub 링크를 LMS에 제출

**평가표 (배점 합계 100점)**

| 평가 항목 | 세부 기준 | 배점 |
|---|---|---|
| DTO 검증·예외 표준화 | 애노테이션 적절성, 필드 오류 맵, 상태 코드 일관성 | 15 |
| JWT 인증·인가 | jjwt 0.12.x 정확성, BCrypt, 역할별 접근 제어, 만료 처리 | 20 |
| 테스트·문서화 | JUnit 커버리지, MockMvc 검증, Swagger Authorize 동작 | 15 |
| 스키마·샘플 데이터 | PK/FK/CHECK 제약, 정규화, 10만 건 이상 적재 정합성 | 15 |
| 분석 쿼리 | 4대 분석 지표 정확성, CTE·JOIN·HAVING 활용, NULL 안전성 | 20 |
| 튜닝 보고서 | 실행계획 해석, before/after 정량 비교, 결론 논리성 | 10 |
| 도전 과제(가산) | Refresh 회전 또는 커서 페이징 구현 시 +5점(총점 100점 내 가산 반영) | +5 |
| **합계** | | **100** |

**참고용 핵심 뼈대 코드 (시작 구조만 제시합니다)**

```java
// TODO: 아래 구조를 채워 종합 과제를 완성하세요.
@RestController
@RequestMapping("/api/orders")
@RequiredArgsConstructor
public class OrderController {
    private final OrderService orderService;

    @GetMapping
    public ResponseEntity<?> list(
        @RequestParam(required = false) String cursorDate,   // TODO: 커서 페이징 구현
        @RequestParam(defaultValue = "20") @Min(1) @Max(100) int size) {
        // TODO: 인증된 사용자 ID를 SecurityContext에서 꺼내 본인 주문만 반환
        return ResponseEntity.ok(orderService.findOrders(cursorDate, size));
    }

    @Transactional
    @PostMapping
    public ResponseEntity<?> create(@RequestBody @Valid OrderCreateRequest request) {
        // TODO: 1) 재고 확인 및 FOR UPDATE 락
        //       2) order_items 생성 + unit_price 스냅샷 저장
        //       3) orders.total_amount 갱신
        return ResponseEntity.status(HttpStatus.CREATED).build();
    }
}
```

```sql
-- TODO: 아래 인덱스 후보를 직접 검증하고 최종 인덱스를 결정하세요.
-- CREATE INDEX ... ON orders (...);
-- EXPLAIN (ANALYZE, BUFFERS) SELECT ... ;
```

---

## 6. 복습 퀴즈 (10문항)

**Q1.** Spring Boot 3.x에서 요청 DTO 검증을 위해 `@Valid`와 함께 사용해야 하는 애노테이션 패키지는?
A. `javax.validation.constraints` / B. `jakarta.validation.constraints` / C. `org.springframework.validation.annotation` / D. `java.beans.validation`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
Spring Boot 3.x는 Jakarta EE 9+로 전환되어 `javax.validation`이 `jakarta.validation`으로 바뀌었습니다. `spring-boot-starter-validation`을 추가하면 Hibernate Validator가 `jakarta.validation.constraints`의 `@NotBlank`, `@Size` 등을 처리합니다. A는 Spring Boot 2.x 문법입니다.
</details>

**Q2.** `@Valid`가 붙은 `@RequestBody` 검증이 실패할 때 `GlobalExceptionHandler`가 가장 먼저 잡아야 할 예외는?
A. `ConstraintViolationException` / B. `MethodArgumentNotValidException` / C. `HttpMessageNotReadableException` / D. `IllegalArgumentException`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`@RequestBody @Valid`의 바인딩 오류는 `MethodArgumentNotValidException`으로 던져지며, `getBindingResult().getFieldErrors()`로 필드별 메시지를 뽑을 수 있습니다. A는 `@Validated`를 클래스에 붙이고 `@RequestParam`/`@PathVariable`을 검증할 때 발생합니다. C는 JSON 자체가 문법적으로 깨졌을 때입니다.
</details>

**Q3.** jjwt 0.12.x에서 서명 검증과 클레임 파싱으로 올바른 코드는?
A. `Jwts.parser().setSigningKey(key).parseClaimsJws(token).getBody()`
B. `Jwts.parser().verifyWith(key).build().parseSignedClaims(token).getPayload()`
C. `Jwts.parserBuilder().setSigningKey(key).build().parseClaimsJws(token)`
D. `Jwts.verifier().withKey(key).verify(token)`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
jjwt 0.12.x에서는 `verifyWith(SecretKey)` → `build()` → `parseSignedClaims(token)` → `getPayload()`가 표준 흐름입니다. A와 C는 0.11.x 이전 API이고, D는 존재하지 않는 메서드입니다. 토큰 생성도 `setSubject` 대신 `subject`, `parseClaimsJws` 대신 `parseSignedClaims`를 사용합니다.
</details>

**Q4.** Spring Security 6에서 `hasRole("ADMIN")`으로 통과하려면 JWT의 `role` 클레임 값은 무엇이어야 하나요?
A. `"ADMIN"` / B. `"ROLE_ADMIN"` / C. `"authority:ADMIN"` / D. `"admin"`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`hasRole("X")`는 내부적으로 `"ROLE_" + "X"` 권한을 요구합니다. 따라서 `SimpleGrantedAuthority`에 넣는 값, 곧 JWT 클레임은 `"ROLE_ADMIN"`이어야 합니다. 만약 클레임을 `"ADMIN"`으로 유지하고 싶다면 `hasAuthority("ADMIN")`을 사용해야 합니다.
</details>

**Q5.** 다음 SQL의 결과 행 수는? `SELECT * FROM customers WHERE phone = NULL;`
A. `phone`이 NULL인 고객 수 / B. 0행 / C. 전체 고객 수 / D. `phone`이 빈 문자열인 고객 수

<details><summary>정답 및 해설 보기</summary>

**정답: B**
SQL에서 `NULL = NULL`은 `TRUE`가 아니라 `UNKNOWN`이며, `WHERE`는 `TRUE`인 행만 통과시킵니다. NULL 여부는 반드시 `IS NULL` / `IS NOT NULL`로 비교합니다. NULL을 기본값으로 바꾸려면 `COALESCE(phone, '미등록')`을 씁니다.
</details>

**Q6.** `LEFT JOIN orders o ON ...`으로 고객 전체를 조회한 뒤 "주문이 없는 고객"만 남기려면 어떤 조건이 필요합니까?
A. `WHERE o.status = 'PAID'` / B. `WHERE o.order_id IS NULL` / C. `HAVING COUNT(*) = 0` / D. `WHERE c.customer_id IS NULL`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`LEFT JOIN`에서 매칭되는 주문이 없는 행은 오른쪽 표의 모든 컬럼이 `NULL`이 됩니다. 따라서 `o.order_id IS NULL`(FK인 NOT NULL 컬럼 기준)로 걸러내면 주문이 없는 고객만 남습니다. A처럼 오른쪽 컬럼으로 WHERE를 걸면 `INNER JOIN`으로 퇴행합니다.
</details>

**Q7.** `WHERE city = 'Seoul'`과 `SUM(total_amount)`이 포함된 쿼리에서 "도시별 합계가 100만원 이상인 곳"을 걸러내는 절은?
A. `WHERE SUM(total_amount) >= 1000000` / B. `HAVING SUM(total_amount) >= 1000000` / C. `ORDER BY SUM(total_amount) >= 1000000` / D. `LIMIT`

<details><summary>정답 및 해설 보기</summary>

**정답: B**
`WHERE`는 그룹화 **전** 개별 행을 필터링하므로 집계 함수를 쓸 수 없습니다. 그룹화 **후** 요약값으로 필터링할 때는 `HAVING`을 사용합니다. 실행 순서는 `WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`입니다.
</details>

**Q8.** `CREATE INDEX idx ON orders (customer_id, order_date DESC);`가 있을 때 인덱스를 **타지 못할** 가능성이 가장 높은 조건은?
A. `WHERE customer_id = 7`
B. `WHERE customer_id = 7 AND order_date >= '2025-01-01'`
C. `WHERE order_date >= '2025-01-01'`
D. `WHERE customer_id = 7 ORDER BY order_date DESC`

<details><summary>정답 및 해설 보기</summary>

**정답: C**
복합 인덱스는 **왼쪽 접두사(leftmost prefix)** 규칙을 따릅니다. `(customer_id, order_date)` 인덱스는 첫 컬럼 `customer_id` 조건이 있어야 효율적으로 사용됩니다. C는 두 번째 컬럼만 조건으로 주므로 `Seq Scan`이 선택될 가능성이 높습니다. D는 조건과 정렬이 인덱스 순서와 일치해 가장 이상적입니다.
</details>

**Q9.** `EXPLAIN (ANALYZE, BUFFERS)` 결과에서 `Index Only Scan`이 나왔지만 `Heap Fetches`가 매우 많을 때 가장 먼저 확인·조치할 것은?
A. `VACUUM ANALYZE`로 가시성 맵 갱신 / B. 인덱스 삭제 / C. `LIMIT` 제거 / D. `work_mem` 증가

<details><summary>정답 및 해설 보기</summary>

**정답: A**
`Index Only Scan`은 PostgreSQL의 **가시성 맵(Visibility Map)**을 보고 테이블 방문을 생략합니다. UPDATE/INSERT 후 맵이 갱신되지 않으면 인덱스만으로는 행 가시성을 확정할 수 없어 `Heap Fetches`가 늘어납니다. `VACUUM ANALYZE <table>`로 맵과 통계를 갱신하면 개선됩니다.
</details>

**Q10.** 다음 JPA 코드에서 발생하는 전형적인 성능 문제와 가장 직접적인 해결책은?
```java
List<Order> orders = orderRepository.findAll();   // 100건
for (Order o : orders) { o.getOrderItems().size(); } // 주문마다 SELECT
```
A. N+1 문제 → `JOIN FETCH` 또는 `@EntityGraph` / B. 데드락 → `FOR UPDATE` / C. 커버링 인덱스 부족 → `INCLUDE` / D. 영속성 컨텍스트 오염 → `clear()`

<details><summary>정답 및 해설 보기</summary>

**정답: A**
부모 100건 조회 1회 + 연관 컬렉션 조회 100회 = 총 101회의 SQL이 발생하는 **N+1 문제**입니다. `@Query("SELECT DISTINCT o FROM Order o JOIN FETCH o.orderItems")` 또는 `@EntityGraph(attributePaths = "orderItems")`로 한 번의 조인 쿼리에 가져오면 해결됩니다. `spring.jpa.show-sql: true`로 SQL 개수를 직접 세어 확인할 수 있습니다.
</details>

---

## 7. 다음 주 예고 및 추천 자료

**다음 주(6주차) 연결 포인트**
이번 주에 설계한 쇼핑몰 데이터와 API는 6주차부터 **Python으로 직접 호출·수집·분석하는 대상**이 됩니다. 6주차에는 `venv`·Jupyter·자료구조로 개발 환경을 잡고, `requests`로 5주차의 REST API와 공개 오픈 API를 호출하며, BeautifulSoup으로 공개 페이지를 수집해 SQLite/CSV에 적재하는 **데이터 수집 파이프라인**을 완성합니다. 5주차 SQL에서 익힌 `GROUP BY`·`JOIN` 감각은 7주차 Pandas의 `groupby`·`merge`로 자연스럽게 이어집니다.

**공식 문서 및 추천 자료**
1. Spring Boot 공식 문서 — https://spring.io/projects/spring-boot
2. Spring Security 6 레퍼런스 — https://docs.spring.io/spring-security/reference/
3. springdoc OpenAPI 가이드 — https://springdoc.org/
4. PostgreSQL 16 공식 문서(`EXPLAIN`, 인덱스, `generate_series`) — https://www.postgresql.org/docs/current/
5. JJWT 0.12.x API 문서 — https://javadoc.io/doc/io.jsonwebtoken/jjwt-api/latest/index.html

**주차 이동**
- 이전 주: [4주차: Spring Boot와 REST API 1](./04주차_Spring_Boot와_REST_API_1.md)
- 다음 주: [6주차: Python과 기초통계 1](./06주차_Python과_기초통계_1.md)
