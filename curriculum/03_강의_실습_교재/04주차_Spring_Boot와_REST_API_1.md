# 4주차: Spring Boot와 REST API 1

> **소속 영역:** Java/Spring Boot 백엔드 | **주차 시간:** 40h | **과목별 배분:** Spring Boot·REST API 40h (합 40h)  
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)  
> **주차 이동:** [03주차로 이동](./03주차_Java_객체지향_프로그래밍.md) | [05주차로 이동](./05주차_Spring_Boot_심화와_SQL.md)

---

## 1. 학습 개요

### 1.1 학습 목표

1. 서블릿/Spring/Spring Boot의 관계와 자동 설정, 내장 톰캣, Maven 기반 프로젝트 구조를 이해할 수 있습니다.
2. IoC/DI 원리를 설명하고 `@Component/@Service/@Repository`, 생성자 주입, 계층형 아키텍처를 적용할 수 있습니다.
3. REST 설계 원칙과 HTTP 메서드/상태 코드를 이해하고 `@RequestParam/@PathVariable/@RequestBody`, `ResponseEntity`를 사용할 수 있습니다.
4. Spring Data JPA의 영속성 컨텍스트 개념을 이해하고 `@Entity`, `JpaRepository`, `@Transactional`로 CRUD를 구현할 수 있습니다.
5. 연관관계(`@ManyToOne`, `@OneToMany`, LAZY), N+1 개념, 메서드 쿼리/`@Query`, `Pageable` 페이징을 실습할 수 있습니다.
6. 쇼핑몰 API를 단계적으로 구현하며 트랜잭션 기반 주문 생성/재고 차감 흐름을 설명할 수 있습니다.

### 1.2 선수 지식

- 3주차 Java OOP(클래스, 인터페이스, 예외, 컬렉션, Optional) 이해
- HTTP 요청/응답, JSON 기본 구조 이해
- Git 기본 사용법(브랜치, 커밋, PR)
- JDK 17, IntelliJ, Postman 설치([개발환경 설치 가이드](./00_개발환경_설치_가이드.md) 참고)

### 1.3 핵심 키워드

`Servlet`, `Spring`, `Spring Boot`, `Auto Configuration`, `Embedded Tomcat`, `Maven`, `pom.xml`, `IoC`, `DI`, `Controller-Service-Repository`, `DTO`, `REST`, `ResponseEntity`, `Spring Data JPA`, `Entity`, `JpaRepository`, `@Transactional`, `@ManyToOne`, `LAZY`, `N+1`, `Pageable`

### 1.4 이번 주 최종 산출물

- Spring Initializr 기반 첫 Spring Boot 프로젝트(Hello API 포함)
- 계층 분리된 Product API(Controller/Service/Repository/DTO)
- Postman으로 테스트한 상품 CRUD REST API
- H2 연동 JPA 기반 상품 CRUD
- Member-Order-Product 연관관계와 페이징 조회가 포함된 **쇼핑몰 API 2단계**

---

## 2. 주차 시간표 (40시간)

| 일차 | 과목(시간) | 오전 (3h) | 오후 (5h) | 일일 산출물 |
|---|---:|---|---|---|
| D16 | Spring Boot·REST API (8h) | 퀴즈 0.5h + 서블릿·Spring·Spring Boot 자동설정·내장톰캣·Maven 2.5h | Initializr 프로젝트 생성, application.yml, 첫 @RestController 4h + 리뷰/회고 1h | Hello Spring Boot API |
| D17 | Spring Boot·REST API (8h) | 퀴즈 0.5h + IoC/DI(@Component/@Service/@Repository, 생성자 주입), 계층형 아키텍처(Controller-Service-Repository), DTO 2.5h | Product 계층 분리 실습 4h + 리뷰/회고 1h | 계층 분리 Product API |
| D18 | Spring Boot·REST API (8h) | 퀴즈 0.5h + REST 설계 원칙, HTTP 메서드·상태 코드, @RequestParam/@PathVariable/@RequestBody, ResponseEntity 2.5h | 쇼핑몰 API 1단계(상품 CRUD, Postman 테스트) 4h + 리뷰/회고 1h | 상품 CRUD + Postman 결과 |
| D19 | Spring Boot·REST API (8h) | 퀴즈 0.5h + Spring Data JPA, 영속성 컨텍스트, @Entity, JpaRepository, @Transactional 2.5h | H2 연동, JPA 기반 상품 CRUD 전환 4h + 리뷰/회고 1h | JPA CRUD + H2 연동 |
| D20 | Spring Boot·REST API (8h) | 퀴즈 0.5h + 연관관계(@ManyToOne, @OneToMany, LAZY), N+1 개념, 메서드 쿼리/@Query, Pageable 페이징 2.5h | 쇼핑몰 API 2단계(Member-Order-Product 연관관계, 주문 생성·재고 차감 트랜잭션, 페이징 조회) 4h + 리뷰/회고 1h | 쇼핑몰 API 2단계 |

> **운영 원칙:** 하루 8시간은 `오전 3h(퀴즈 0.5h + 이론 2.5h) + 오후 5h(실습 4h + 리뷰/회고 1h)`로 운영합니다. API 실습은 "요청 → 컨트롤러 → 서비스 → 저장소 → 응답" 흐름을 로그와 Postman으로 확인합니다.

---

## 3. 이론 정리 (강의 노트)

### 3.1 서블릿, Spring, Spring Boot의 관계

웹 애플리케이션은 HTTP 요청을 받아 비즈니스 로직을 실행하고 응답을 반환합니다. Java 진영에서 이 기본 규약을 제공하는 것이 서블릿(Servlet)입니다. 하지만 순수 서블릿만으로 실무 애플리케이션을 만들면 설정과 공통 코드가 많아집니다. Spring은 DI, 트랜잭션, MVC 등 엔터프라이즈 기능을 제공하는 프레임워크이고, Spring Boot는 Spring을 빠르게 시작할 수 있도록 자동 설정과 스타터 의존성, 내장 서버를 제공합니다.

**흐름 비교**

| 기술 | 역할 | 개발자 체감 |
|---|---|---|
| Servlet | HTTP 요청/응답 저수준 API | 직접 처리 코드 많음 |
| Spring | 객체 관리(DI), MVC, 트랜잭션 등 제공 | 구조는 좋아지지만 설정 부담 |
| Spring Boot | Spring + 자동설정 + 내장 톰캣 + 스타터 | 빠르게 실행 가능한 프로젝트 |

```text
[Client/Postman]
   -> HTTP Request
      -> Embedded Tomcat
         -> DispatcherServlet (Spring MVC)
            -> Controller -> Service -> Repository -> DB
         <- JSON Response
   <- HTTP Response
```

**흔한 실수와 해결법**
- 실수: Spring과 Spring Boot를 같은 것으로 혼동합니다. → 해결: Spring은 프레임워크, Spring Boot는 Spring을 쉽게 쓰게 해주는 도구/스타터 세트라고 구분합니다.
- 실수: 자동 설정이 "마법"이라고 생각하고 오류를 읽지 않습니다. → 해결: 에러 메시지, 의존성, `application.yml`, 빈 등록 상태를 차근히 확인합니다.

### 3.2 Maven과 프로젝트 구조, 내장 톰캣

Maven은 빌드 도구이자 의존성 관리 도구입니다. `pom.xml`에 필요한 라이브러리와 빌드 설정을 선언하면 Maven이 의존성을 내려받고 빌드합니다. Spring Boot는 Maven/Gradle을 지원하지만, 본 주차는 **Maven(`pom.xml`) 기준**으로 실습합니다.

```xml
<!-- pom.xml (핵심 의존성 예시) -->
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>

  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.3.2</version>
    <relativePath/>
  </parent>

  <groupId>com.skala</groupId>
  <artifactId>shop-api</artifactId>
  <version>0.0.1-SNAPSHOT</version>
  <name>shop-api</name>
  <description>SKALA Spring Boot practice</description>

  <properties>
    <java.version>17</java.version>
  </properties>

  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-data-jpa</artifactId>
    </dependency>
    <dependency>
      <groupId>com.h2database</groupId>
      <artifactId>h2</artifactId>
      <scope>runtime</scope>
    </dependency>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-validation</artifactId>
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

```text
shop-api/
  pom.xml
  src/main/java/com/skala/shopapi/
    ShopApiApplication.java
    controller/
    service/
    repository/
    domain/
    dto/
  src/main/resources/
    application.yml
  src/test/java/
```

**내장 톰캣(Embedded Tomcat)**

Spring Boot 웹 애플리케이션은 별도 톰캣 설치 없이 `main` 메서드 실행만으로 서버가 올라갑니다. 이는 학습과 배포를 단순하게 만듭니다.

```java
package com.skala.shopapi;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class ShopApiApplication {
    public static void main(String[] args) {
        SpringApplication.run(ShopApiApplication.class, args);
    }
}
```

**흔한 실수와 해결법**
- 실수: `pom.xml` 의존성을 추가하고도 IntelliJ에서 Maven reload를 하지 않습니다. → 해결: Maven 탭에서 Reload All Maven Projects를 수행합니다.
- 실수: 패키지 구조를 무분별하게 만들어 컴포넌트 스캔이 꼬입니다. → 해결: `@SpringBootApplication`이 있는 패키지 하위에 controller/service/repository를 배치합니다.

### 3.3 application.yml과 첫 @RestController

`application.yml`은 애플리케이션 설정 파일입니다. 포트, DB 연결, 로그 레벨, JPA 옵션 등을 관리합니다. `@RestController`는 HTTP 요청을 받아 JSON 형태의 응답을 반환하는 컨트롤러입니다.

```yaml
# src/main/resources/application.yml
server:
  port: 8080

spring:
  application:
    name: shop-api
  datasource:
    url: jdbc:h2:mem:shopdb;MODE=MySQL
    driver-class-name: org.h2.Driver
    username: sa
    password:
  h2:
    console:
      enabled: true
      path: /h2-console
  jpa:
    hibernate:
      ddl-auto: update
    properties:
      hibernate:
        format_sql: true
    show-sql: true

logging:
  level:
    org.hibernate.SQL: debug
```

```java
package com.skala.shopapi.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import java.util.Map;

@RestController
public class HelloController {

    @GetMapping("/api/hello")
    public Map<String, String> hello() {
        // Spring이 Map을 JSON으로 직렬화해 응답합니다.
        return Map.of(
            "message", "Hello, Spring Boot!",
            "course", "SKALA"
        );
    }
}
```

**흔한 실수와 해결법**
- 실수: 포트 충돌(`Port 8080 was already in use`)이 발생합니다. → 해결: 기존 프로세스를 종료하거나 `server.port=8081`로 변경합니다.
- 실수: `application.properties`와 `application.yml`에 같은 설정을 중복해서 혼란이 생깁니다. → 해결: 학습 단계에서는 `application.yml` 하나로 통일합니다.

### 3.4 IoC/DI와 계층형 아키텍처

IoC(Inversion of Control)는 객체 생성과 의존성 관리를 개발자가 아닌 스프링 컨테이너가 담당하는 개념입니다. DI(Dependency Injection)는 필요한 의존 객체를 외부(컨테이너)에서 주입받는 방식입니다. 생성자 주입은 의존성이 명확하고 테스트가 쉬워 가장 권장됩니다.

계층형 아키텍처는 책임을 분리합니다.

- **Controller:** HTTP 요청/응답 처리, 입력 바인딩
- **Service:** 비즈니스 로직, 트랜잭션 경계
- **Repository:** 데이터 접근(JPA)
- **DTO:** 계층 간 데이터 전달 객체

```java
// ProductDto.java
package com.skala.shopapi.dto;

public class ProductDto {
    public record CreateRequest(String name, int price, int stock) {}
    public record Response(Long id, String name, int price, int stock) {}
}
```

```java
// ProductRepository.java (D17에서는 메모리 저장소, D19에서 JPA로 전환)
package com.skala.shopapi.repository;

import com.skala.shopapi.domain.Product;
import org.springframework.stereotype.Repository;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

@Repository
public class ProductMemoryRepository {
    private final Map<Long, Product> store = new ConcurrentHashMap<>();
    private final AtomicLong sequence = new AtomicLong(1);

    public Product save(Product product) {
        if (product.getId() == null) {
            product.assignId(sequence.getAndIncrement());
        }
        store.put(product.getId(), product);
        return product;
    }

    public Optional<Product> findById(Long id) {
        return Optional.ofNullable(store.get(id));
    }

    public List<Product> findAll() {
        return new ArrayList<>(store.values());
    }

    public void deleteById(Long id) {
        store.remove(id);
    }
}
```

```java
// ProductService.java
package com.skala.shopapi.service;

import com.skala.shopapi.domain.Product;
import com.skala.shopapi.dto.ProductDto;
import com.skala.shopapi.repository.ProductMemoryRepository;
import org.springframework.stereotype.Service;
import java.util.List;

@Service
public class ProductService {
    private final ProductMemoryRepository productRepository;

    // 생성자 주입: 스프링이 ProductMemoryRepository 빈을 주입합니다.
    public ProductService(ProductMemoryRepository productRepository) {
        this.productRepository = productRepository;
    }

    public ProductDto.Response create(ProductDto.CreateRequest request) {
        Product product = new Product(request.name(), request.price(), request.stock());
        Product saved = productRepository.save(product);
        return toResponse(saved);
    }

    public List<ProductDto.Response> findAll() {
        return productRepository.findAll().stream().map(this::toResponse).toList();
    }

    public ProductDto.Response findById(Long id) {
        Product product = productRepository.findById(id)
            .orElseThrow(() -> new IllegalArgumentException("상품을 찾을 수 없습니다. id=" + id));
        return toResponse(product);
    }

    private ProductDto.Response toResponse(Product product) {
        return new ProductDto.Response(product.getId(), product.getName(), product.getPrice(), product.getStock());
    }
}
```

**흔한 실수와 해결법**
- 실수: Controller에서 바로 Repository를 호출하고 비즈니스 로직을 모두 넣습니다. → 해결: 역할을 분리해 Controller는 요청/응답, Service는 규칙/흐름을 담당하게 합니다.
- 실수: 필드 주입(`@Autowired` 필드)을 습관적으로 씁니다. → 해결: 생성자 주입을 기본으로 사용합니다.

### 3.5 REST 설계 원칙, HTTP 메서드/상태 코드, ResponseEntity

REST API는 리소스(자원)를 URL로 표현하고, HTTP 메서드로 행위를 표현합니다. 좋은 API는 URL만 봐도 무엇을 다루는지 알 수 있고, 상태 코드로 결과를 명확히 전달합니다.

**REST 기본 규칙**

| 목적 | 메서드 | URL 예시 | 성공 상태 |
|---|---|---|---|
| 상품 목록 조회 | GET | `/api/products` | 200 OK |
| 상품 단건 조회 | GET | `/api/products/{id}` | 200 OK |
| 상품 생성 | POST | `/api/products` | 201 Created |
| 상품 수정 | PUT/PATCH | `/api/products/{id}` | 200 OK |
| 상품 삭제 | DELETE | `/api/products/{id}` | 204 No Content |

```java
package com.skala.shopapi.controller;

import com.skala.shopapi.dto.ProductDto;
import com.skala.shopapi.service.ProductService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.net.URI;
import java.util.List;

@RestController
@RequestMapping("/api/products")
public class ProductController {
    private final ProductService productService;

    public ProductController(ProductService productService) {
        this.productService = productService;
    }

    @PostMapping
    public ResponseEntity<ProductDto.Response> create(@RequestBody ProductDto.CreateRequest request) {
        ProductDto.Response response = productService.create(request);
        return ResponseEntity
            .created(URI.create("/api/products/" + response.id()))
            .body(response);
    }

    @GetMapping
    public ResponseEntity<List<ProductDto.Response>> findAll(
            @RequestParam(required = false) String name) {
        // name 파라미터가 있으면 필터링 로직을 서비스에 위임할 수 있습니다.
        return ResponseEntity.ok(productService.findAll());
    }

    @GetMapping("/{id}")
    public ResponseEntity<ProductDto.Response> findById(@PathVariable Long id) {
        return ResponseEntity.ok(productService.findById(id));
    }
}
```

**흔한 실수와 해결법**
- 실수: URL에 동사를 넣어 `/createProduct`, `/getProducts`처럼 만듭니다. → 해결: 리소스는 명사 복수형(`/products`), 행위는 HTTP 메서드로 표현합니다.
- 실수: 실패해도 항상 200을 반환합니다. → 해결: 400(요청 오류), 404(없음), 409(충돌), 500(서버 오류)을 구분합니다.

### 3.6 Spring Data JPA, 영속성 컨텍스트, @Entity, JpaRepository

JPA(Java Persistence API)는 자바 객체와 관계형 DB 테이블을 매핑하는 ORM 표준입니다. Spring Data JPA는 JPA를 더 쉽게 사용할 수 있게 Repository 인터페이스를 제공합니다. `JpaRepository`를 상속하면 기본 CRUD 메서드(`save`, `findById`, `findAll`, `deleteById`)를 바로 사용할 수 있습니다.

영속성 컨텍스트(Persistence Context)는 엔티티를 관리하는 1차 캐시 같은 환경입니다. 트랜잭션 안에서 조회한 엔티티는 영속 상태가 되고, 값이 바뀌면 커밋 시점에 변경 감지(dirty checking)로 UPDATE SQL이 반영될 수 있습니다.

```java
package com.skala.shopapi.domain;

import jakarta.persistence.*;

@Entity
@Table(name = "products")
public class Product {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 100)
    private String name;

    @Column(nullable = false)
    private int price;

    @Column(nullable = false)
    private int stock;

    protected Product() {
        // JPA는 기본 생성자를 필요로 합니다(접근 수준은 protected 권장).
    }

    public Product(String name, int price, int stock) {
        validate(name, price, stock);
        this.name = name;
        this.price = price;
        this.stock = stock;
    }

    public void assignId(Long id) { this.id = id; }

    public void update(String name, int price, int stock) {
        validate(name, price, stock);
        this.name = name;
        this.price = price;
        this.stock = stock;
    }

    public void decreaseStock(int quantity) {
        if (quantity <= 0) throw new IllegalArgumentException("수량은 1 이상이어야 합니다.");
        if (this.stock < quantity) throw new IllegalStateException("재고가 부족합니다.");
        this.stock -= quantity;
    }

    private void validate(String name, int price, int stock) {
        if (name == null || name.isBlank()) throw new IllegalArgumentException("상품명은 필수입니다.");
        if (price < 0) throw new IllegalArgumentException("가격은 0 이상이어야 합니다.");
        if (stock < 0) throw new IllegalArgumentException("재고는 0 이상이어야 합니다.");
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public int getPrice() { return price; }
    public int getStock() { return stock; }
}
```

```java
package com.skala.shopapi.repository;

import com.skala.shopapi.domain.Product;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ProductRepository extends JpaRepository<Product, Long> {
    // 메서드 이름으로 쿼리 생성 가능
    boolean existsByName(String name);
}
```

**흔한 실수와 해결법**
- 실수: 엔티티에 기본 생성자가 없어 JPA가 오류를 냅니다. → 해결: `protected` 기본 생성자를 추가합니다.
- 실수: 엔티티를 모든 계층에 그대로 노출합니다. → 해결: 요청/응답은 DTO를 사용하고 엔티티는 도메인 내부에 유지합니다.

### 3.7 @Transactional과 서비스 계층

`@Transactional`은 메서드 실행을 트랜잭션 경계로 묶습니다. 트랜잭션 안에서는 여러 DB 작업이 하나의 작업 단위로 처리되어, 중간에 오류가 나면 롤백됩니다. 주문 생성 시 "주문 저장 + 재고 차감"은 반드시 같은 트랜잭션으로 묶어야 합니다.

```java
package com.skala.shopapi.service;

import com.skala.shopapi.domain.Product;
import com.skala.shopapi.dto.ProductDto;
import com.skala.shopapi.repository.ProductRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.util.List;

@Service
@Transactional(readOnly = true)
public class ProductJpaService {
    private final ProductRepository productRepository;

    public ProductJpaService(ProductRepository productRepository) {
        this.productRepository = productRepository;
    }

    @Transactional
    public ProductDto.Response create(ProductDto.CreateRequest request) {
        if (productRepository.existsByName(request.name())) {
            throw new IllegalArgumentException("이미 존재하는 상품명입니다: " + request.name());
        }
        Product saved = productRepository.save(new Product(request.name(), request.price(), request.stock()));
        return toResponse(saved);
    }

    public List<ProductDto.Response> findAll() {
        return productRepository.findAll().stream().map(this::toResponse).toList();
    }

    public ProductDto.Response findById(Long id) {
        return productRepository.findById(id).map(this::toResponse)
                .orElseThrow(() -> new IllegalArgumentException("상품을 찾을 수 없습니다. id=" + id));
    }

    @Transactional
    public ProductDto.Response update(Long id, ProductDto.CreateRequest request) {
        Product product = productRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("상품을 찾을 수 없습니다. id=" + id));
        product.update(request.name(), request.price(), request.stock()); // 변경 감지
        return toResponse(product);
    }

    @Transactional
    public void delete(Long id) {
        if (!productRepository.existsById(id)) {
            throw new IllegalArgumentException("상품을 찾을 수 없습니다. id=" + id);
        }
        productRepository.deleteById(id);
    }

    private ProductDto.Response toResponse(Product product) {
        return new ProductDto.Response(product.getId(), product.getName(), product.getPrice(), product.getStock());
    }
}
```

**흔한 실수와 해결법**
- 실수: 서비스 메서드에 `@Transactional`이 없어 변경 감지가 반영되지 않거나 원자성이 깨집니다. → 해결: 쓰기 로직은 `@Transactional`, 조회는 `@Transactional(readOnly = true)`를 기본으로 둡니다.
- 실수: 컨트롤러에 트랜잭션을 겁니다. → 해결: 트랜잭션 경계는 보통 서비스 계층에 둡니다.

### 3.8 연관관계(@ManyToOne, @OneToMany, LAZY)와 N+1

관계형 DB에서는 테이블이 외래키로 연결됩니다. JPA는 이를 객체 연관관계로 매핑합니다. 주문(Order)은 한 회원(Member)에 속하므로 `@ManyToOne`, 회원은 여러 주문을 가질 수 있으므로 `@OneToMany`로 표현할 수 있습니다. 실무에서는 기본적으로 `LAZY` 로딩을 사용해 불필요한 조회를 줄입니다.

```java
package com.skala.shopapi.domain;

import jakarta.persistence.*;

@Entity
@Table(name = "members")
public class Member {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true)
    private String email;

    @Column(nullable = false)
    private String name;

    protected Member() {}
    public Member(String email, String name) {
        this.email = email;
        this.name = name;
    }
    public Long getId() { return id; }
    public String getEmail() { return email; }
    public String getName() { return name; }
}
```

```java
package com.skala.shopapi.domain;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "orders")
public class Order {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY) // 기본 권장: 필요할 때 조회
    @JoinColumn(name = "member_id", nullable = false)
    private Member member;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "product_id", nullable = false)
    private Product product;

    @Column(nullable = false)
    private int quantity;

    @Column(nullable = false)
    private LocalDateTime orderedAt;

    protected Order() {}

    public Order(Member member, Product product, int quantity) {
        this.member = member;
        this.product = product;
        this.quantity = quantity;
        this.orderedAt = LocalDateTime.now();
    }

    public Long getId() { return id; }
    public Member getMember() { return member; }
    public Product getProduct() { return product; }
    public int getQuantity() { return quantity; }
    public LocalDateTime getOrderedAt() { return orderedAt; }
}
```

**N+1 문제**

주문 목록 1번 조회 후, 각 주문의 회원/상품을 지연 로딩으로 N번 추가 조회하는 현상입니다. 데이터가 많아지면 성능 문제가 됩니다.

```text
1) select * from orders;          (1번)
2) select * from members where id=?;  (주문 수만큼 N번)
3) select * from products where id=?; (주문 수만큼 N번)
```

해결 방법(개념): fetch join, DTO 조회, batch size 설정 등이 있습니다. 4주차에서는 개념을 이해하고, 로그로 N+1을 관찰하는 것이 목표입니다.

**흔한 실수와 해결법**
- 실수: 모든 연관관계를 EAGER로 설정합니다. → 해결: 기본은 `LAZY`로 두고 필요한 조회를 명시적으로 설계합니다.
- 실수: 양방향 연관관계를 무분별하게 만듭니다. → 해결: 학습 단계에서는 단방향 `@ManyToOne` 중심으로 시작합니다.

### 3.9 메서드 쿼리, @Query, Pageable 페이징

Spring Data JPA는 메서드 이름 규칙으로 쿼리를 생성할 수 있습니다. 복잡한 조건은 `@Query`로 JPQL을 작성합니다. 목록 API는 데이터가 많아지므로 `Pageable`을 사용해 페이징해야 합니다.

```java
package com.skala.shopapi.repository;

import com.skala.shopapi.domain.Order;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface OrderRepository extends JpaRepository<Order, Long> {

    // 메서드 쿼리: member.id로 주문 조회 + 페이징
    Page<Order> findByMemberId(Long memberId, Pageable pageable);

    // JPQL: 주문과 상품 이름 조건 조회
    @Query("select o from Order o join o.product p where p.name like %:keyword%")
    Page<Order> searchByProductName(@Param("keyword") String keyword, Pageable pageable);
}
```

```java
// Controller 예시
@GetMapping("/api/orders")
public Page<OrderResponse> findOrders(
        @RequestParam(defaultValue = "0") int page,
        @RequestParam(defaultValue = "10") int size) {
    Pageable pageable = PageRequest.of(page, size, Sort.by(Sort.Direction.DESC, "id"));
    return orderService.findOrders(pageable);
}
```

**페이징 응답 핵심 필드**

| 필드 | 의미 |
|---|---|
| `content` | 현재 페이지 데이터 |
| `totalElements` | 전체 데이터 수 |
| `totalPages` | 전체 페이지 수 |
| `number` | 현재 페이지 번호(0부터) |
| `size` | 페이지 크기 |

**흔한 실수와 해결법**
- 실수: 전체 목록을 무조건 `findAll()`로 반환합니다. → 해결: 목록 API는 기본적으로 페이징 파라미터를 받습니다.
- 실수: JPQL에서 테이블명을 사용합니다. → 해결: JPQL은 엔티티 이름과 필드 이름을 사용합니다(`Order o`, `o.member`).

### 3.10 Postman 테스트와 API 품질 체크

REST API는 코드만 작성하면 끝이 아니라, 실제 요청/응답을 검증해야 합니다. Postman은 HTTP 요청을 저장/반복 실행할 수 있어 수동 테스트에 매우 유용합니다. 테스트 시 정상 케이스뿐 아니라 오류 케이스(없는 ID, 잘못된 입력, 재고 부족)도 확인해야 합니다.

**Postman 테스트 체크리스트**

```text
[상품 생성]
POST /api/products
Body: {"name":"Keyboard","price":39000,"stock":10}
기대: 201 Created, Location 헤더, 응답 JSON에 id 포함

[상품 목록]
GET /api/products
기대: 200 OK, 배열 반환

[상품 단건 조회]
GET /api/products/1
기대: 200 OK

[없는 상품 조회]
GET /api/products/999
기대: 404 또는 400(정책에 맞는 에러 응답)

[주문 생성]
POST /api/orders
Body: {"memberId":1,"productId":1,"quantity":2}
기대: 201 Created, 상품 재고 감소, 주문 저장

[재고 부족 주문]
POST /api/orders (quantity가 재고보다 큼)
기대: 비즈니스 오류 응답, 재고/주문 롤백 확인
```

**흔한 실수와 해결법**
- 실수: 성공 케이스만 테스트합니다. → 해결: 잘못된 값, 없는 리소스, 중복, 재고 부족 같은 실패 케이스를 반드시 함께 테스트합니다.
- 실수: 에러 응답 형식이 제각각입니다. → 해결: 다음 주에 배울 전역 예외 처리(`@RestControllerAdvice`)를 염두에 두고, 현재는 일관된 메시지 구조를 유지합니다.

---## 4. 실습 가이드 (단계별 따라하기)

### 실습 1: Spring Boot 프로젝트 생성과 Hello API (90분)

**목표:** Spring Initializr로 프로젝트를 만들고 첫 REST API를 실행합니다.

**준비물:** JDK 17, IntelliJ IDEA, 인터넷 연결, Postman

#### 단계
1. **Spring Initializr 설정**
   - Project: Maven
   - Language: Java
   - Spring Boot: 3.x
   - Group: `com.skala`
   - Artifact: `shop-api`
   - Packaging: Jar
   - Java: 17
   - Dependencies: Spring Web, Spring Data JPA, H2 Database, Validation
2. **프로젝트 열기**
   - IntelliJ에서 `pom.xml`을 열어 Maven 프로젝트로 import 합니다.
3. **`application.yml` 작성**
   - 서버 포트, H2 콘솔, JPA `show-sql` 설정을 추가합니다.
4. **Hello Controller 작성**
   ```java
   @RestController
   public class HelloController {
       @GetMapping("/api/hello")
       public Map<String, String> hello() {
           return Map.of("message", "Hello Spring Boot");
       }
   }
   ```
5. **실행**
   - `ShopApiApplication` 실행 후 콘솔에서 Tomcat started 로그 확인.
6. **요청 테스트**
   - 브라우저: `http://localhost:8080/api/hello`
   - Postman: GET 요청으로 JSON 응답 확인
7. **의도적 오류 실습**
   - 포트를 8080에서 8081로 바꿔보고 설정 반영을 확인합니다.

**검증 방법(기대 출력)**
- 응답 JSON: `{"message":"Hello Spring Boot"}`
- 콘솔에 `Tomcat started on port(s): 8080` 또는 설정 포트가 표시됩니다.

**막힐 때 체크리스트**
- JDK 17이 프로젝트 SDK로 설정됐는지 확인합니다.
- Maven 의존성 다운로드가 끝났는지 확인합니다.
- `@SpringBootApplication` 클래스 위치가 루트 패키지인지 확인합니다.

### 실습 2: Product 계층 분리(Controller-Service-Repository-DTO) (120분)

**목표:** 메모리 저장소 기반으로 계층형 아키텍처를 구현합니다.

**준비물:** 실습 1 프로젝트

#### 단계
1. **패키지 생성**
   - `controller`, `service`, `repository`, `domain`, `dto`
2. **도메인/DTO 작성**
   - `Product` 도메인(검증 포함)
   - `ProductDto.CreateRequest`, `ProductDto.Response` 작성
3. **메모리 저장소 구현**
   - `Map<Long, Product>` + `AtomicLong` 시퀀스 사용
4. **서비스 작성**
   - 생성자 주입으로 저장소를 받고 생성/조회/목록 기능 구현
5. **컨트롤러 작성**
   - `POST /api/products`, `GET /api/products`, `GET /api/products/{id}`
6. **Postman 테스트**
   - JSON 요청:
     ```json
     { "name": "Keyboard", "price": 39000, "stock": 10 }
     ```
7. **예외 케이스 테스트**
   - 빈 이름, 음수 가격, 없는 ID 조회를 테스트합니다.

**검증 방법(기대 출력)**
- POST 시 생성된 상품 JSON이 반환됩니다.
- GET 목록에서 방금 등록한 상품이 보입니다.

**막힐 때 체크리스트**
- `@RequestBody`를 빼먹지 않았는지 확인합니다.
- JSON 필드명과 DTO 필드명이 일치하는지 확인합니다.
- Controller에 비즈니스 로직을 과도하게 넣지 않았는지 점검합니다.

### 실습 3: 쇼핑몰 API 1단계 - 상품 CRUD + ResponseEntity (120분)

**목표:** REST 규칙에 맞춰 상품 CRUD와 상태 코드를 적용합니다.

**준비물:** 실습 2 프로젝트, Postman

#### 단계
1. **엔드포인트 설계**
   - `POST /api/products` (201)
   - `GET /api/products` (200)
   - `GET /api/products/{id}` (200/404)
   - `PUT /api/products/{id}` (200)
   - `DELETE /api/products/{id}` (204)
2. **Controller에 ResponseEntity 적용**
   ```java
   @PostMapping
   public ResponseEntity<ProductDto.Response> create(@RequestBody ProductDto.CreateRequest request) {
       ProductDto.Response response = productService.create(request);
       return ResponseEntity.created(URI.create("/api/products/" + response.id())).body(response);
   }
   ```
3. **Service에 update/delete 추가**
   - 없는 ID 수정/삭제 시 예외 발생
4. **검증 애너테이션 맛보기(선택)**
   - DTO에 `@NotBlank`, `@Min` 등을 붙이고 컨트롤러에 `@Valid` 적용
5. **Postman 컬렉션 정리**
   - Create/Read/List/Update/Delete 요청을 저장합니다.
6. **오류 응답 확인**
   - 잘못된 JSON, 없는 ID, 음수 값 입력 시 응답 코드를 확인합니다.
7. **HTTP 메서드/상태 코드 표 작성**
   - README에 엔드포인트 표를 정리합니다.

**검증 방법(기대 출력)**
- 생성: 201 + Location 헤더
- 삭제: 204 No Content
- 조회: JSON 본문과 200 상태 코드

**막힐 때 체크리스트**
- `@PathVariable` 이름과 URL 변수명이 일치하는지 확인합니다.
- `PUT` 요청 Body 형식이 JSON인지 확인합니다.
- 상태 코드가 항상 200으로 고정되지 않도록 확인합니다.

### 실습 4: JPA 전환 + H2 연동 + 연관관계/주문 트랜잭션 (150분)

**목표:** 메모리 저장소를 JPA로 바꾸고 Member-Order-Product 주문 API를 구현합니다.

**준비물:** 실습 3 프로젝트

#### 단계
1. **JPA 엔티티 작성**
   - `Product`, `Member`, `Order` (`@Entity`, `@Id`, `@GeneratedValue`)
2. **Repository 인터페이스 작성**
   ```java
   public interface ProductRepository extends JpaRepository<Product, Long> {}
   public interface MemberRepository extends JpaRepository<Member, Long> {}
   public interface OrderRepository extends JpaRepository<Order, Long> {
       Page<Order> findByMemberId(Long memberId, Pageable pageable);
   }
   ```
3. **Service를 JPA 기반으로 교체**
   - `@Transactional` 적용
   - 상품 수정은 변경 감지로 처리
4. **주문 생성 로직 구현**
   ```java
   @Transactional
   public OrderResponse create(OrderCreateRequest request) {
       Member member = memberRepository.findById(request.memberId()).orElseThrow();
       Product product = productRepository.findById(request.productId()).orElseThrow();
       product.decreaseStock(request.quantity()); // 재고 부족 시 예외
       Order order = orderRepository.save(new Order(member, product, request.quantity()));
       return OrderResponse.from(order);
   }
   ```
5. **H2 콘솔 확인**
   - `http://localhost:8080/h2-console` 접속
   - JDBC URL: `jdbc:h2:mem:shopdb`
6. **페이징 조회 테스트**
   - `GET /api/orders?page=0&size=5`
7. **트랜잭션 확인**
   - 재고 부족 주문을 시도해 주문 저장이 롤백되는지 확인합니다.

**검증 방법(기대 출력)**
- 주문 생성 성공 시 주문 row와 재고 감소가 함께 반영됩니다.
- 재고 부족 시 에러가 발생하고 주문 row가 남지 않습니다.
- 페이징 응답에 `content`, `totalElements`, `totalPages`가 포함됩니다.

**막힐 때 체크리스트**
- 엔티티 기본 생성자가 있는지 확인합니다.
- `@Transactional`이 서비스 메서드에 있는지 확인합니다.
- H2 JDBC URL이 `application.yml`과 일치하는지 확인합니다.

## 5. 미니 프로젝트 / 종합 과제

### 과제명
**쇼핑몰 REST API 2단계 (상품/회원/주문 + JPA)**

### 목표
Spring Boot의 핵심 흐름(Controller-Service-Repository), REST 설계, JPA 연관관계, 트랜잭션을 하나의 API 프로젝트로 통합합니다. 단순 CRUD를 넘어서 주문 시 재고 차감이라는 비즈니스 규칙을 안전하게 처리하는 것이 목표입니다.

### 필수 요구사항 (5개)
1. **프로젝트 구성:** Spring Boot 3.x + Maven + Java 17 기반으로 실행 가능한 프로젝트를 구성합니다.
2. **상품 CRUD API:** 상품 생성/조회/목록/수정/삭제 API를 구현하고 Postman 테스트 결과를 남깁니다.
3. **JPA 연동:** `Product`, `Member`, `Order` 엔티티와 `JpaRepository`를 사용해 H2 DB와 연동합니다.
4. **연관관계/주문 기능:** `Order`가 `Member`, `Product`와 `@ManyToOne` 관계를 가지며 주문 생성 API를 구현합니다.
5. **트랜잭션 규칙:** 주문 생성 시 재고를 차감하고, 재고 부족 시 예외를 발생시켜 주문이 저장되지 않도록 합니다.

### 도전 요구사항 (2개)
1. **페이징/검색:** 주문 목록 또는 상품 목록에 `Pageable` 기반 페이징과 간단한 검색 조건을 추가합니다.
2. **검증/에러 응답 개선:** `@Valid`와 일관된 에러 응답 형식(예: timestamp, message, path)을 적용합니다.

### 제출물
- GitHub 저장소 주소
- 실행 가능한 Spring Boot 소스 코드(`pom.xml` 포함)
- `README.md` (실행 방법, API 엔드포인트 표, H2 접속 정보, 테스트 방법)
- Postman 컬렉션(JSON) 또는 요청/응답 캡처
- 제출 기한: **다음 주 월요일 09:00** (4주차 학습 내용을 주말에 정리/보완할 수 있도록 부여)

### 평가표 (총 100점)

| 항목 | 배점 | 기준 |
|---|---:|---|
| 프로젝트 구조/설정 | 15 | Maven/Spring Boot 구조, 실행 가능, 패키지 분리 적절 |
| REST API 설계 | 20 | URL/HTTP 메서드/상태 코드가 일관적임 |
| 계층 분리/DI | 15 | Controller-Service-Repository 역할 분리, 생성자 주입 |
| JPA/도메인 모델링 | 20 | 엔티티/연관관계/Repository 설계 적절 |
| 트랜잭션/비즈니스 규칙 | 15 | 주문 생성·재고 차감·예외 처리 정확 |
| 테스트/문서화 | 15 | Postman 검증, README, API 명세 명확 |
| **합계** | **100** |  |

### 참고용 핵심 뼈대 코드

```java
// OrderService.java (핵심 뼈대)
@Service
@RequiredArgsConstructor // Lombok 사용 시. 미사용 시 생성자 직접 작성
@Transactional(readOnly = true)
public class OrderService {
    private final OrderRepository orderRepository;
    private final MemberRepository memberRepository;
    private final ProductRepository productRepository;

    @Transactional
    public OrderResponse create(OrderCreateRequest request) {
        Member member = memberRepository.findById(request.memberId())
                .orElseThrow(() -> new IllegalArgumentException("회원이 없습니다."));
        Product product = productRepository.findById(request.productId())
                .orElseThrow(() -> new IllegalArgumentException("상품이 없습니다."));

        product.decreaseStock(request.quantity()); // 도메인 규칙
        Order order = new Order(member, product, request.quantity());
        Order saved = orderRepository.save(order);

        return new OrderResponse(saved.getId(), member.getId(), product.getId(),
                saved.getQuantity(), saved.getOrderedAt());
    }

    public Page<OrderResponse> findByMember(Long memberId, Pageable pageable) {
        return orderRepository.findByMemberId(memberId, pageable)
                .map(OrderResponse::from);
    }
}
```

```java
// OrderController.java (핵심 뼈대)
@RestController
@RequestMapping("/api/orders")
public class OrderController {
    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @PostMapping
    public ResponseEntity<OrderResponse> create(@RequestBody OrderCreateRequest request) {
        OrderResponse response = orderService.create(request);
        return ResponseEntity.created(URI.create("/api/orders/" + response.id())).body(response);
    }

    @GetMapping
    public ResponseEntity<Page<OrderResponse>> findByMember(
            @RequestParam Long memberId,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "10") int size) {
        Page<OrderResponse> responses = orderService.findByMember(memberId, PageRequest.of(page, size));
        return ResponseEntity.ok(responses);
    }
}
```

## 6. 복습 퀴즈 (10문항)

### Q1. (객관식) Spring Boot의 설명으로 가장 적절한 것은?
1. HTML/CSS를 자동 생성하는 프론트엔드 프레임워크다.
2. Spring 기반 애플리케이션을 자동 설정과 내장 서버 등으로 빠르게 시작하게 해준다.
3. 데이터베이스 자체를 대체하는 도구다.
4. JVM 없이 실행되는 Java 도구다.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** Spring Boot는 Spring 애플리케이션 개발을 빠르게 시작하도록 자동 설정, 스타터 의존성, 내장 톰캣 등을 제공합니다.

</details>

### Q2. (단답형) Controller-Service-Repository 계층 분리의 이유를 한 문장으로 쓰세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** 요청 처리, 비즈니스 로직, 데이터 접근 책임을 분리해 코드의 유지보수성과 테스트 용이성을 높이기 위해서입니다.
- **해설:** 계층이 섞이면 변경 영향 범위가 커지고 테스트가 어려워집니다. 역할 분리는 확장성과 가독성을 높입니다.

</details>

### Q3. (객관식) REST API 설계로 가장 적절한 것은?
1. `POST /getProducts`
2. `GET /createProduct`
3. `GET /api/products/1`
4. `DELETE /deleteProduct?id=1`

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 3
- **해설:** REST에서는 리소스를 URL(명사)로 표현하고 행위를 HTTP 메서드로 표현합니다. 단건 조회는 `GET /api/products/{id}`가 적절합니다.

</details>

### Q4. (코드 빈칸) 상품 생성 성공 시 201 상태 코드와 Location 헤더를 반환하려고 합니다.
```java
return ResponseEntity.____(URI.create("/api/products/" + response.id())).body(response);
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `created`
- **해설:** `ResponseEntity.created(location)`은 201 Created 상태와 Location 헤더를 설정합니다. 생성 API에 적절한 응답 방식입니다.

</details>

### Q5. (객관식) `@Transactional`에 대한 설명으로 옳은 것은?
1. 컨트롤러의 JSON 변환을 담당한다.
2. 메서드 실행을 트랜잭션으로 묶어 오류 시 롤백할 수 있게 한다.
3. SQL을 자동으로 화면에 출력하는 애너테이션이다.
4. 엔티티의 기본키를 생성한다.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** 트랜잭션은 여러 작업을 하나의 단위로 묶습니다. 주문 저장과 재고 차감 중 하나라도 실패하면 전체를 롤백해야 데이터 정합성이 유지됩니다.

</details>

### Q6. (단답형) JPA에서 `FetchType.LAZY`를 권장하는 이유를 간단히 쓰세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** 연관 엔티티를 실제로 필요할 때 조회해 불필요한 즉시 로딩과 성능 문제를 줄이기 위해서입니다.
- **해설:** EAGER는 편해 보이지만 예상치 못한 쿼리와 N+1 문제를 유발하기 쉽습니다. 기본은 LAZY로 두고 조회 전략을 명시적으로 설계합니다.

</details>

### Q7. (객관식) N+1 문제 설명으로 가장 적절한 것은?
1. SQL 문법 오류가 N개 발생하는 문제
2. 목록 1번 조회 후 연관 데이터 조회가 N번 추가로 발생하는 문제
3. 트랜잭션이 N번 커밋되는 문제
4. 엔티티 필드가 N개 이상일 때 생기는 문제

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** 예를 들어 주문 목록 1회 조회 후 각 주문의 회원을 지연 로딩으로 개별 조회하면 추가 N회 쿼리가 발생합니다.

</details>

### Q8. (코드/개념 빈칸) Spring Data JPA에서 페이징 조회를 위해 흔히 사용하는 타입은?
- `Page<Order> findByMemberId(Long memberId, ______ pageable);`

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `Pageable`
- **해설:** `Pageable`은 페이지 번호, 크기, 정렬 정보를 담는 인터페이스입니다. 컨트롤러에서 `PageRequest.of(page, size)`로 생성해 전달할 수 있습니다.

</details>

### Q9. (단답형) `@RequestBody`와 `@PathVariable`의 차이를 쓰세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** `@RequestBody`는 HTTP 요청 본문(JSON 등)을 객체로 바인딩하고, `@PathVariable`은 URL 경로 변수 값을 바인딩합니다.
- **해설:** 예: `POST /api/products`의 JSON 본문은 `@RequestBody`, `GET /api/products/1`의 `1`은 `@PathVariable`로 받습니다.

</details>

### Q10. (객관식) 아래 상황에서 가장 적절한 HTTP 상태 코드는? "요청한 상품 ID가 존재하지 않는다"
1. 200 OK
2. 201 Created
3. 404 Not Found
4. 500 Internal Server Error

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 3
- **해설:** 요청 형식은 맞지만 대상 리소스가 없으므로 404가 적절합니다. 500은 서버 내부 예외/버그 상황에 사용합니다.

</details>

## 7. 다음 주 예고 및 추천 자료

### 7.1 다음 주 예고 (5주차: Spring Boot 심화와 SQL)

다음 주에는 4주차에 만든 API를 실무형으로 다듬습니다. Bean Validation, 전역 예외 처리(`@RestControllerAdvice`), 테스트 코드, Spring Security/JWT 기초를 배우고, MyBatis/JPA 비교와 SQL 심화(JOIN, GROUP BY, 인덱스 기초)를 함께 학습합니다. 4주차의 CRUD API를 기반으로 인증/검증/테스트가 붙으면서 "동작하는 API"를 "운영 가능한 API"로 발전시키게 됩니다.

### 7.2 추천 자료 (공식 문서 위주)

| 자료 | 링크 | 포인트 |
|---|---|---|
| Spring Boot 공식 문서 | https://docs.spring.io/spring-boot/documentation.html | 자동 설정, 설정 파일, 스타터 이해 |
| Spring Web(MVC) 문서 | https://docs.spring.io/spring-framework/reference/web/webmvc.html | Controller, 요청 매핑, 응답 처리 |
| Spring Data JPA 문서 | https://docs.spring.io/spring-data/jpa/reference/ | Repository, 쿼리 메서드, 페이징 |
| Jakarta Persistence(개념) | https://jakarta.ee/specifications/persistence/ | JPA 표준 개념 확인 |
| H2 Database 문서 | https://www.h2database.com/html/main.html | H2 콘솔/메모리 DB 사용법 |

### 7.3 주차 이동

- 이전 주차: [03주차 Java 객체지향 프로그래밍](./03주차_Java_객체지향_프로그래밍.md)
- 다음 주차: [05주차 Spring Boot 심화와 SQL](./05주차_Spring_Boot_심화와_SQL.md)

---
