# 3주차: Java 객체지향 프로그래밍

> **소속 영역:** Java 백엔드 기초 | **주차 시간:** 40h | **과목별 배분:** Java 40h (합 40h)  
> **관련 문서:** [주차별 강의계획서](../02_교육_운영_기획/02_주차별_강의계획서.md) · [평가 계획서와 루브릭](../02_교육_운영_기획/03_평가_계획서와_루브릭.md) · [개발환경 설치 가이드](./00_개발환경_설치_가이드.md)  
> **주차 이동:** [02주차로 이동](./02주차_JavaScript_심화와_Vue.md) | [04주차로 이동](./04주차_Spring_Boot와_REST_API_1.md)

---

## 1. 학습 개요

### 1.1 학습 목표

1. JDK/JVM/JRE의 역할과 Java 프로그램 실행 흐름을 이해하고 JDK 17 기반 개발 환경에서 코드를 실행할 수 있습니다.
2. 기본 자료형, 제어문, 배열, `String`의 불변성과 `equals` 비교 원리를 이해하고 안전한 코드로 작성할 수 있습니다.
3. 클래스/객체, 생성자, 접근제어자, 캡슐화, `static/final`을 활용해 도메인 클래스를 설계할 수 있습니다.
4. 상속, 오버라이딩, 다형성, `abstract`/`interface`, `Object` 메서드 오버라이드를 적용해 확장 가능한 구조를 만들 수 있습니다.
5. 예외 처리, 제네릭, 컬렉션(List/Set/Map)을 사용해 안정적인 데이터 처리 로직을 구현할 수 있습니다.
6. Lambda/Stream/Optional/파일 입출력 기초를 활용해 콘솔 기반 주문·재고 관리 시스템을 완성할 수 있습니다.

### 1.2 선수 지식

- 변수, 조건문, 반복문, 함수/메서드 개념의 기초 이해
- VS Code 또는 IntelliJ에서 프로젝트를 열고 실행해 본 경험
- 1~2주차의 Git 사용 경험(커밋/푸시/브랜치)
- Java 설치가 완료되어 있어야 합니다([개발환경 설치 가이드](./00_개발환경_설치_가이드.md) 참고)

### 1.3 핵심 키워드

`JDK`, `JVM`, `JRE`, `Java 17 LTS`, `primitive type`, `String`, `equals`, `class`, `object`, `constructor`, `encapsulation`, `static`, `final`, `inheritance`, `polymorphism`, `interface`, `abstract`, `exception`, `generic`, `List/Set/Map`, `Lambda`, `Stream`, `Optional`, `File I/O`

### 1.4 이번 주 최종 산출물

- 문자열·배열 기반 **단어 빈도 분석기**
- `BankAccount`, `Product` 등 도메인 클래스 설계 실습 코드
- 결제수단 다형성/할인정책 인터페이스 실습 코드
- 컬렉션 기반 주문 처리기 실습 코드
- **주문·재고 관리 콘솔 시스템**(CSV 저장 포함, Java 종합 실습)

---

## 2. 주차 시간표 (40시간)

| 일차 | 과목(시간) | 오전 (3h) | 오후 (5h) | 일일 산출물 |
|---|---:|---|---|---|
| D11 | Java (8h) | 퀴즈 0.5h + JDK/JVM/JRE, 기본 자료형·제어문·배열·String 불변성/equals 2.5h | 문자열·배열 단어 빈도 분석기 4h + 리뷰/회고 1h | 단어 빈도 분석기 |
| D12 | Java (8h) | 퀴즈 0.5h + 클래스·객체·생성자·접근제어자·캡슐화·static·final 2.5h | BankAccount·Product 도메인 클래스 설계 4h + 리뷰/회고 1h | 도메인 클래스 2종 |
| D13 | Java (8h) | 퀴즈 0.5h + 상속·super·오버라이딩·다형성·abstract·interface·Object(toString/equals/hashCode) 2.5h | 결제수단 다형성·할인정책 인터페이스 실습 4h + 리뷰/회고 1h | 결제/할인 모델 |
| D14 | Java (8h) | 퀴즈 0.5h + 예외(try-catch-finally, throw, 커스텀 예외)·제네릭·컬렉션(List/Set/Map) 2.5h | 주문 처리기·컬렉션 관리 실습 4h + 리뷰/회고 1h | 주문 처리기 |
| D15 | Java (8h) | 퀴즈 0.5h + Lambda·Stream(filter/map/collect/groupingBy)·Optional·파일 입출력 기초 2.5h | Java 종합 실습(주문·재고 관리 콘솔 시스템, CSV 저장) 4h + 리뷰/회고 1h | 콘솔 시스템 + CSV |

> **운영 원칙:** 하루 8시간은 `오전 3h(퀴즈 0.5h + 이론 2.5h) + 오후 5h(실습 4h + 리뷰/회고 1h)`로 운영합니다. Java는 에러 메시지를 읽는 훈련이 매우 중요하므로, 컴파일 에러를 숨기지 말고 원인을 직접 확인합니다.

---

## 3. 이론 정리 (강의 노트)

### 3.1 JDK/JVM/JRE와 Java 실행 흐름

Java는 "한 번 작성하면 어디서나 실행"되는 것을 목표로 설계된 객체지향 언어입니다. 개발자가 작성한 `.java` 소스 코드는 `javac` 컴파일러에 의해 바이트코드(`.class`)로 변환되고, JVM(Java Virtual Machine)이 이 바이트코드를 운영체제에 맞게 실행합니다. 이 구조 덕분에 같은 바이트코드를 Windows, macOS, Linux에서 실행할 수 있습니다.

**구성 요소 비교**

| 구성 요소 | 의미 | 포함 관계 |
|---|---|---|
| JVM | 바이트코드를 실행하는 가상 머신 | 실행 엔진 |
| JRE | Java 실행 환경(JVM + 표준 라이브러리) | JVM 포함 |
| JDK | Java 개발 도구(JRE + 컴파일러/디버거 등) | JRE 포함 |

```text
Hello.java  --javac-->  Hello.class  --java(JVM)-->  실행 결과
(소스 코드)            (바이트코드)                 (콘솔 출력)
```

```java
// HelloSkala.java
public class HelloSkala {
    public static void main(String[] args) {
        // JVM은 main 메서드를 프로그램 시작점으로 실행합니다.
        String course = "SKALA AI 서비스 개발자 양성 과정";
        int week = 3;
        System.out.println("Welcome to " + course);
        System.out.println("Current week: " + week);
    }
}
```

```bash
# 터미널 실행 예시 (JDK 17)
javac HelloSkala.java
java HelloSkala
```

**흔한 실수와 해결법**
- 실수: JRE만 설치하고 `javac`가 없다고 당황합니다. → 해결: 개발에는 JDK 17이 필요합니다. `java -version`, `javac -version`을 모두 확인합니다.
- 실수: 파일명과 public class 이름이 달라 컴파일 에러가 납니다. → 해결: `public class HelloSkala`이면 파일명은 `HelloSkala.java`여야 합니다.

### 3.2 기본 자료형, 제어문, 배열

Java는 정적 타입 언어입니다. 변수의 타입이 컴파일 시점에 결정되므로, 타입 오류를 early하게 발견할 수 있습니다. 기본 자료형(primitive)은 값 자체를 저장하고, 참조 타입(reference)은 객체의 주소를 저장합니다.

**기본 자료형**

| 타입 | 크기/특징 | 예시 |
|---|---|---|
| `byte` | 1 byte 정수 | `byte b = 10;` |
| `short` | 2 byte 정수 | `short s = 100;` |
| `int` | 4 byte 정수(기본) | `int age = 25;` |
| `long` | 8 byte 정수 | `long count = 10L;` |
| `double` | 8 byte 실수(기본) | `double rate = 3.14;` |
| `float` | 4 byte 실수 | `float f = 3.14f;` |
| `boolean` | true/false | `boolean done = true;` |
| `char` | 문자 1개(UTF-16) | `char grade = 'A';` |

```java
public class BasicSyntax {
    public static void main(String[] args) {
        int score = 87;
        String grade;

        // 조건문
        if (score >= 90) {
            grade = "A";
        } else if (score >= 80) {
            grade = "B";
        } else {
            grade = "C";
        }

        // switch 표현식 스타일(가독성 향상)
        String message = switch (grade) {
            case "A" -> "Excellent";
            case "B" -> "Good";
            default -> "Keep going";
        };

        // 배열
        int[] numbers = {10, 20, 30, 40, 50};
        int sum = 0;
        for (int i = 0; i < numbers.length; i++) {
            sum += numbers[i];
        }

        // 향상된 for문
        int min = Integer.MAX_VALUE;
        for (int n : numbers) {
            if (n < min) {
                min = n;
            }
        }

        System.out.println("grade=" + grade + ", message=" + message);
        System.out.println("sum=" + sum + ", min=" + min);
    }
}
```

**흔한 실수와 해결법**
- 실수: 배열 인덱스 범위를 넘어서 `ArrayIndexOutOfBoundsException`이 발생합니다. → 해결: 인덱스는 `0`부터 `length - 1`까지입니다. 반복 조건을 확인합니다.
- 실수: 정수 나눗셈으로 소수점이 사라집니다(`5 / 2 == 2`). → 해결: `5 / 2.0` 또는 형변환 `(double) 5 / 2`를 사용합니다.

### 3.3 String 불변성(immutability)과 equals

`String`은 Java에서 가장 많이 쓰는 참조 타입이지만, **불변 객체**라는 특징을 반드시 이해해야 합니다. 문자열을 변경하는 것처럼 보이는 연산(`+`, `replace`, `toUpperCase`)은 기존 문자열을 수정하지 않고 새 문자열 객체를 생성합니다.

```java
public class StringExample {
    public static void main(String[] args) {
        String a = "hello";
        String b = a;
        a = a.toUpperCase(); // 새 객체 생성

        System.out.println(a); // HELLO
        System.out.println(b); // hello (원본 불변)

        String s1 = new String("java");
        String s2 = new String("java");

        System.out.println(s1 == s2);      // false: 참조(주소) 비교
        System.out.println(s1.equals(s2)); // true: 내용 비교

        // 문자열 연결이 많을 때는 StringBuilder를 사용합니다.
        StringBuilder sb = new StringBuilder();
        for (int i = 1; i <= 5; i++) {
            sb.append("item-").append(i).append("\n");
        }
        System.out.println(sb.toString());
    }
}
```

**`==` vs `equals`**

| 비교 방식 | 의미 | 문자열 비교 권장 |
|---|---|---|
| `==` | 같은 객체(참조)인지 비교 | 권장하지 않음 |
| `equals()` | 내용(값)이 같은지 비교 | 권장 |

**흔한 실수와 해결법**
- 실수: 문자열 비교에 `==`를 사용해 결과가 들쭉날쭉합니다. → 해결: 문자열 내용 비교는 항상 `equals()`를 사용합니다.
- 실수: `null` 문자열에 `equals`를 호출해 `NullPointerException`이 발생합니다. → 해결: `"admin".equals(input)`처럼 상수를 앞에 두거나 `Objects.equals(a,b)`를 사용합니다.

### 3.4 클래스, 객체, 생성자, 접근제어자, 캡슐화

객체지향 프로그래밍(OOP)은 데이터(필드)와 행동(메서드)을 객체 단위로 묶어 모델링하는 방식입니다. 클래스는 설계도, 객체는 설계도로 만든 실제 인스턴스입니다. 캡슐화는 필드를 외부에서 직접 건드리지 못하게 숨기고(`private`), 필요한 접근만 메서드로 제공하는 원칙입니다.

```java
// BankAccount.java
public class BankAccount {
    // 필드는 private으로 숨깁니다(캡슐화).
    private final String accountNumber;
    private String ownerName;
    private long balance;

    // 생성자: 객체가 생성될 때 초기 상태를 설정합니다.
    public BankAccount(String accountNumber, String ownerName, long initialBalance) {
        if (accountNumber == null || accountNumber.isBlank()) {
            throw new IllegalArgumentException("계좌번호는 필수입니다.");
        }
        if (initialBalance < 0) {
            throw new IllegalArgumentException("초기 잔액은 0 이상이어야 합니다.");
        }
        this.accountNumber = accountNumber;
        this.ownerName = ownerName;
        this.balance = initialBalance;
    }

    // getter: 읽기 전용 접근
    public String getAccountNumber() {
        return accountNumber;
    }

    public String getOwnerName() {
        return ownerName;
    }

    public long getBalance() {
        return balance;
    }

    // 비즈니스 메서드: 상태 변경은 규칙을 통해서만 허용합니다.
    public void deposit(long amount) {
        if (amount <= 0) {
            throw new IllegalArgumentException("입금액은 0보다 커야 합니다.");
        }
        balance += amount;
    }

    public void withdraw(long amount) {
        if (amount <= 0) {
            throw new IllegalArgumentException("출금액은 0보다 커야 합니다.");
        }
        if (amount > balance) {
            throw new IllegalStateException("잔액이 부족합니다.");
        }
        balance -= amount;
    }

    @Override
    public String toString() {
        return "BankAccount{accountNumber='" + accountNumber + "', ownerName='" + ownerName + "', balance=" + balance + "}";
    }
}
```

```java
// Main.java
public class Main {
    public static void main(String[] args) {
        BankAccount account = new BankAccount("123-456-789", "홍길동", 10000);
        account.deposit(5000);
        account.withdraw(3000);
        System.out.println(account.getBalance()); // 12000
        System.out.println(account);
    }
}
```

**접근 제어자**

| 제어자 | 같은 클래스 | 같은 패키지 | 자식 클래스 | 전체 |
|---|:---:|:---:|:---:|:---:|
| `private` | O | X | X | X |
| (default) | O | O | X | X |
| `protected` | O | O | O | X |
| `public` | O | O | O | O |

**흔한 실수와 해결법**
- 실수: 필드를 `public`으로 열어두고 어디서든 값을 바꿉니다. → 해결: 필드는 `private`, 상태 변경은 검증 로직이 있는 메서드로 제한합니다.
- 실수: 생성자에서 유효성 검증을 하지 않아 잘못된 객체가 생성됩니다. → 해결: 생성자/메서드에서 불변 조건(invariant)을 검사합니다.

### 3.5 static, final, 불변 값 다루기

`static`은 인스턴스가 아니라 클래스에 속하는 멤버를 의미합니다. 모든 객체가 공유해야 하는 값이나 유틸리티 메서드에 사용합니다. `final`은 변경 불가를 의미하며, 변수에 붙으면 재할당 불가, 메서드에 붙으면 오버라이드 불가, 클래스에 붙으면 상속 불가입니다.

```java
public class Product {
    // static final: 클래스 공통 상수
    public static final double VAT_RATE = 0.1;

    // 인스턴스 필드
    private final long id;       // final: 생성 후 변경 불가
    private String name;
    private int price;

    // static 필드: 생성된 상품 수를 공유
    private static long sequence = 1;

    public Product(String name, int price) {
        this.id = sequence++; // 객체마다 다른 id 부여
        this.name = name;
        this.price = price;
    }

    public long getId() { return id; }
    public String getName() { return name; }
    public int getPrice() { return price; }

    public int getPriceWithVat() {
        return (int) Math.round(price * (1 + VAT_RATE));
    }

    public static long getSequence() {
        return sequence;
    }
}
```

```java
public class ProductApp {
    public static void main(String[] args) {
        Product p1 = new Product("Keyboard", 39000);
        Product p2 = new Product("Mouse", 25000);

        System.out.println(p1.getId()); // 1
        System.out.println(p2.getId()); // 2
        System.out.println(Product.VAT_RATE); // 0.1
        System.out.println(p1.getPriceWithVat()); // 42900
    }
}
```

**흔한 실수와 해결법**
- 실수: 모든 것을 `static`으로 만들어 객체지향 설계를 무너뜨립니다. → 해결: 공유 상수/유틸리티에만 제한적으로 사용하고, 상태는 객체에 둡니다.
- 실수: `final`이 "객체 내부 상태까지 완전 불변"이라고 오해합니다. → 해결: 참조 변수 재할당만 막습니다. 컬렉션 내부 요소 변경은 별도 설계가 필요합니다.

### 3.6 상속, 오버라이딩, 다형성, abstract/interface

상속은 기존 클래스의 속성과 동작을 확장하는 메커니즘입니다. 하지만 무분별한 상속은 결합도를 높이므로, "진짜 is-a 관계"일 때만 사용해야 합니다. 다형성은 같은 타입(부모/인터페이스)으로 여러 구현체를 다룰 수 있는 능력으로, 확장성 있는 설계의 핵심입니다.

```java
// PaymentMethod.java (인터페이스: 역할/규약)
public interface PaymentMethod {
    void pay(int amount);
    String name();
}
```

```java
// CardPayment.java
public class CardPayment implements PaymentMethod {
    private final String cardNumber;

    public CardPayment(String cardNumber) {
        this.cardNumber = cardNumber;
    }

    @Override
    public void pay(int amount) {
        System.out.println("[CARD] " + amount + "원 결제 (card=" + mask() + ")");
    }

    @Override
    public String name() {
        return "CARD";
    }

    private String mask() {
        return "****-****-****-" + cardNumber.substring(cardNumber.length() - 4);
    }
}
```

```java
// KakaoPayPayment.java
public class KakaoPayPayment implements PaymentMethod {
    private final String phone;

    public KakaoPayPayment(String phone) {
        this.phone = phone;
    }

    @Override
    public void pay(int amount) {
        System.out.println("[KAKAOPAY] " + amount + "원 결제 (phone=" + phone + ")");
    }

    @Override
    public String name() {
        return "KAKAOPAY";
    }
}
```

```java
// PaymentService.java
public class PaymentService {
    // 다형성: PaymentMethod 구현체라면 무엇이든 받을 수 있습니다.
    public void checkout(PaymentMethod method, int amount) {
        if (amount <= 0) {
            throw new IllegalArgumentException("결제 금액은 0보다 커야 합니다.");
        }
        System.out.println("결제 수단: " + method.name());
        method.pay(amount);
    }
}
```

```java
public class PaymentApp {
    public static void main(String[] args) {
        PaymentService service = new PaymentService();
        PaymentMethod card = new CardPayment("1234567812345678");
        PaymentMethod kakao = new KakaoPayPayment("010-1234-5678");

        service.checkout(card, 39000);
        service.checkout(kakao, 25000);
    }
}
```

**abstract class vs interface**

| 구분 | abstract class | interface |
|---|---|---|
| 목적 | 공통 상태/기능 일부 공유 + 확장 | 역할/규약 정의 |
| 필드 | 인스턴스 필드 가능 | 상수 중심(public static final) |
| 상속/구현 | 단일 상속 | 다중 구현 가능 |
| 사용 예 | `Animal` 공통 동작 | `PaymentMethod`, `DiscountPolicy` |

**흔한 실수와 해결법**
- 실수: 코드 재사용만을 위해 상속을 남용합니다. → 해결: 역할 분리는 인터페이스, 공통 구현 공유가 명확할 때만 추상 클래스/상속을 고려합니다.
- 실수: 오버라이드 메서드에 `@Override`를 붙이지 않아 오타를 놓칩니다. → 해결: 오버라이드는 항상 `@Override`를 명시합니다.

### 3.7 Object 메서드(toString, equals, hashCode)

Java의 모든 클래스는 `Object`를 상속합니다. `toString`, `equals`, `hashCode`는 컬렉션과 로깅에서 매우 자주 사용되므로 올바르게 재정의해야 합니다. 특히 `equals`를 재정의하면 `hashCode`도 반드시 함께 재정의해야 `HashSet`, `HashMap`이 정상 동작합니다.

```java
import java.util.Objects;

public class Member {
    private final Long id;
    private final String email;
    private final String name;

    public Member(Long id, String email, String name) {
        this.id = id;
        this.email = email;
        this.name = name;
    }

    public Long getId() { return id; }
    public String getEmail() { return email; }
    public String getName() { return name; }

    @Override
    public String toString() {
        return "Member{id=" + id + ", email='" + email + "', name='" + name + "'}";
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Member member)) return false;
        return Objects.equals(id, member.id);
    }

    @Override
    public int hashCode() {
        return Objects.hash(id);
    }
}
```

**흔한 실수와 해결법**
- 실수: `equals`만 재정의하고 `hashCode`를 재정의하지 않습니다. → 해결: 두 메서드는 항상 함께 재정의합니다. 같은 값이면 같은 hashCode를 가져야 합니다.
- 실수: `toString`이 없어 객체를 출력하면 `Member@6d06d69c` 같은 값만 보입니다. → 해결: 디버깅과 로그를 위해 핵심 필드를 담은 `toString`을 구현합니다.

### 3.8 예외 처리와 커스텀 예외

예외(Exception)는 프로그램 실행 중 발생하는 비정상 상황입니다. 예외 처리를 통해 오류를 사용자에게 의미 있게 전달하고, 프로그램이 무조건 종료되지 않도록 제어할 수 있습니다. 다만 예외를 무조건 잡아 삼키는 것은 디버깅을 어렵게 만드므로 주의해야 합니다.

```java
// InsufficientStockException.java
public class InsufficientStockException extends RuntimeException {
    public InsufficientStockException(String productName, int requested, int stock) {
        super("재고 부족: 상품=" + productName + ", 요청=" + requested + ", 재고=" + stock);
    }
}
```

```java
public class OrderService {
    public void decreaseStock(String productName, int stock, int quantity) {
        if (quantity <= 0) {
            throw new IllegalArgumentException("주문 수량은 1 이상이어야 합니다.");
        }
        if (stock < quantity) {
            throw new InsufficientStockException(productName, quantity, stock);
        }
        System.out.println(productName + " 재고 차감 완료: " + (stock - quantity));
    }
}
```

```java
public class ExceptionApp {
    public static void main(String[] args) {
        OrderService service = new OrderService();

        try {
            service.decreaseStock("Keyboard", 2, 5);
        } catch (InsufficientStockException e) {
            System.out.println("[비즈니스 오류] " + e.getMessage());
        } catch (IllegalArgumentException e) {
            System.out.println("[입력 오류] " + e.getMessage());
        } finally {
            System.out.println("주문 시도 종료 (자원 정리 위치)");
        }
    }
}
```

**예외 처리 원칙**
- 복구 가능한 비즈니스 오류는 의미 있는 메시지로 전달합니다.
- 예외를 잡았다면 로그/메시지/대응 중 하나는 반드시 수행합니다.
- `catch (Exception e) {}`처럼 무시하지 않습니다.
- 입력 검증 오류와 시스템 오류를 구분합니다.

**흔한 실수와 해결법**
- 실수: 모든 예외를 `catch(Exception)`로 뭉뚱그려 처리합니다. → 해결: 예외 유형별로 대응하고, 원인 메시지를 보존합니다.
- 실수: `finally`와 `return`을 섞어 흐름이 꼬입니다. → 해결: `finally`는 자원 정리 용도로 단순하게 사용합니다.

### 3.9 제네릭과 컬렉션(List/Set/Map)

컬렉션 프레임워크는 여러 데이터를 저장/조회/삭제하는 표준 자료구조입니다. 제네릭(Generic)은 컬렉션에 담을 타입을 컴파일 시점에 명시해 타입 안전성을 높입니다. `List`는 순서와 중복을 허용, `Set`은 중복을 허용하지 않음, `Map`은 키-값 쌍을 저장합니다.

```java
import java.util.*;

public class CollectionExample {
    public static void main(String[] args) {
        // List: 순서 O, 중복 O
        List<String> names = new ArrayList<>();
        names.add("Kim");
        names.add("Lee");
        names.add("Kim");
        System.out.println(names); // [Kim, Lee, Kim]

        // Set: 중복 X
        Set<String> uniqueNames = new HashSet<>(names);
        System.out.println(uniqueNames); // [Lee, Kim] (순서는 보장되지 않을 수 있음)

        // Map: key-value
        Map<String, Integer> stockMap = new HashMap<>();
        stockMap.put("keyboard", 10);
        stockMap.put("mouse", 5);
        stockMap.put("keyboard", 7); // 같은 키는 덮어씀

        System.out.println(stockMap.get("keyboard")); // 7
        System.out.println(stockMap.containsKey("mouse")); // true

        for (Map.Entry<String, Integer> entry : stockMap.entrySet()) {
            System.out.println(entry.getKey() + " = " + entry.getValue());
        }
    }
}
```

**컬렉션 선택 기준**

| 컬렉션 | 특징 | 사용 예 |
|---|---|---|
| `ArrayList` | 순서 유지, 인덱스 조회 빠름 | 주문 목록, 조회 결과 |
| `HashSet` | 중복 제거, 빠른 포함 검사 | 고유 카테고리, 방문 사용자 ID |
| `HashMap` | 키로 값 빠르게 조회 | 상품코드→상품, 사용자ID→사용자 |

**흔한 실수와 해결법**
- 실수: raw type(`List list = new ArrayList();`)을 사용합니다. → 해결: 항상 제네릭을 명시합니다(`List<String>`).
- 실수: `HashMap` 순서를 기대합니다. → 해결: 순서가 필요하면 `LinkedHashMap`, 정렬이 필요하면 `TreeMap`을 사용합니다.

### 3.10 Lambda, Stream, Optional, 파일 입출력 기초

Lambda는 익명 함수를 간결하게 표현하는 문법이고, Stream은 컬렉션 데이터를 선언적으로 필터링/변환/집계하는 API입니다. Optional은 `null` 가능성을 명시적으로 다루는 컨테이너입니다. 파일 입출력(I/O)은 프로그램 데이터를 파일로 저장하고 다시 읽는 기능으로, 이번 주에는 CSV 저장을 실습합니다.

```java
import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Collectors;

public class StreamFileExample {
    record Product(String name, String category, int price) {}

    public static void main(String[] args) throws IOException {
        List<Product> products = List.of(
            new Product("Keyboard", "IT", 39000),
            new Product("Mouse", "IT", 25000),
            new Product("Desk", "Office", 120000),
            new Product("Chair", "Office", 89000)
        );

        // filter + map + collect
        List<String> itProductNames = products.stream()
            .filter(p -> p.category().equals("IT"))
            .map(Product::name)
            .collect(Collectors.toList());
        System.out.println(itProductNames); // [Keyboard, Mouse]

        // groupingBy
        Map<String, List<Product>> byCategory = products.stream()
            .collect(Collectors.groupingBy(Product::category));
        System.out.println(byCategory.keySet()); // [IT, Office]

        // Optional: 값이 없을 수 있음을 명시
        Optional<Product> expensive = products.stream()
            .filter(p -> p.price() > 100000)
            .findFirst();
        System.out.println(expensive.map(Product::name).orElse("없음")); // Desk

        // 파일 저장 (CSV)
        Path path = Paths.get("products.csv");
        List<String> lines = new ArrayList<>();
        lines.add("name,category,price");
        for (Product p : products) {
            lines.add(String.join(",", p.name(), p.category(), String.valueOf(p.price())));
        }
        Files.write(path, lines, StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING);

        // 파일 읽기
        List<String> loaded = Files.readAllLines(path);
        loaded.forEach(System.out::println);
    }
}
```

**흔한 실수와 해결법**
- 실수: Stream을 "항상 for문보다 좋은 것"으로 오해합니다. → 해결: 간단한 로직은 for문이 더 명확할 수 있습니다. 가독성을 기준으로 선택합니다.
- 실수: `Optional.get()`을 무조건 호출합니다. → 해결: `orElse`, `orElseThrow`, `ifPresent`를 사용해 안전하게 처리합니다.
- 실수: 파일 경로를 하드코딩하고 예외를 무시합니다. → 해결: `Path`를 사용하고 입출력 예외를 명확히 처리합니다.

---## 4. 실습 가이드 (단계별 따라하기)

### 실습 1: Java 기본 문법 + 단어 빈도 분석기 (120분)

**목표:** 문자열/배열/반복문/Map을 사용해 단어 빈도 분석기를 구현합니다.

**준비물:** JDK 17, IntelliJ 또는 VS Code + Java 확장

#### 단계
1. **프로젝트 생성**
   - IntelliJ: New Project > Java > JDK 17 선택
   - 패키지: `com.skala.week3.day11`
2. **실행 클래스 생성**
   ```java
   package com.skala.week3.day11;
   public class WordCounterApp {
       public static void main(String[] args) {
           System.out.println("Word Counter Start");
       }
   }
   ```
3. **분석할 문자열 준비**
   ```java
   String text = "Java is fun and Java is powerful. Spring makes Java productive.";
   ```
4. **전처리(소문자 변환, 특수문자 제거)**
   ```java
   String normalized = text.toLowerCase().replaceAll("[^a-z0-9\\s]", " ");
   String[] words = normalized.trim().split("\\s+");
   ```
5. **빈도 계산(Map 사용)**
   ```java
   Map<String, Integer> freq = new HashMap<>();
   for (String word : words) {
       freq.put(word, freq.getOrDefault(word, 0) + 1);
   }
   ```
6. **결과 출력(빈도 내림차순)**
   ```java
   List<Map.Entry<String, Integer>> entries = new ArrayList<>(freq.entrySet());
   entries.sort((a, b) => b.getValue().compareTo(a.getValue()));
   for (Map.Entry<String, Integer> entry : entries) {
       System.out.println(entry.getKey() + " = " + entry.getValue());
   }
   ```
7. **검증용 입력 추가**
   - 빈 문자열, 공백 여러 개, 대소문자 섞인 문자열을 테스트합니다.

**검증 방법(기대 출력 예시)**
```text
java = 3
is = 2
fun = 1
and = 1
...
```

**막힐 때 체크리스트**
- `split("\\s+")`를 사용했는지 확인합니다(공백 여러 개 대응).
- 문자열 비교는 `equals`를 사용합니다.
- JDK 버전이 17인지 `Project Structure`에서 확인합니다.

### 실습 2: BankAccount/Product 도메인 클래스 설계 (120분)

**목표:** 캡슐화와 생성자 검증을 적용한 도메인 클래스를 작성합니다.

**준비물:** 실습 1 프로젝트

#### 단계
1. **패키지 생성:** `com.skala.week3.day12`
2. **`BankAccount` 클래스 생성**
   - 필드: `accountNumber`, `ownerName`, `balance`(private)
   - 생성자에서 null/빈값/음수 검증
3. **입출금 메서드 구현**
   ```java
   public void deposit(long amount) {
       if (amount <= 0) throw new IllegalArgumentException("입금액은 0보다 커야 합니다.");
       balance += amount;
   }
   public void withdraw(long amount) {
       if (amount <= 0) throw new IllegalArgumentException("출금액은 0보다 커야 합니다.");
       if (amount > balance) throw new IllegalStateException("잔액이 부족합니다.");
       balance -= amount;
   }
   ```
4. **`Product` 클래스 생성**
   - 필드: `id`, `name`, `price`, `stock`
   - `static` 시퀀스 또는 생성자 id 주입 방식 선택
5. **비즈니스 메서드 추가**
   - `increaseStock`, `decreaseStock`, `changePrice`에 검증 로직 포함
6. **테스트용 `Main` 작성**
   ```java
   BankAccount account = new BankAccount("123-456", "홍길동", 10000);
   account.deposit(5000);
   account.withdraw(3000);
   System.out.println(account);

   Product product = new Product(1L, "Keyboard", 39000, 10);
   product.decreaseStock(2);
   System.out.println(product.getStock());
   ```
7. **실패 케이스 테스트**
   - 음수 입금, 잔액 초과 출금, 음수 가격 설정을 시도하고 예외 메시지를 확인합니다.

**검증 방법(기대 출력)**
- 정상 흐름에서 잔액/재고가 올바르게 변경됩니다.
- 잘못된 입력 시 `IllegalArgumentException` 또는 `IllegalStateException`이 발생합니다.

**막힐 때 체크리스트**
- 필드가 `public`으로 노출되지 않았는지 확인합니다.
- 생성자에서 유효성 검증이 빠지지 않았는지 확인합니다.
- `toString()`을 구현해 디버깅을 쉽게 합니다.

### 실습 3: 결제수단 다형성 + 할인정책 인터페이스 (120분)

**목표:** 인터페이스와 다형성으로 결제/할인 로직을 확장 가능하게 설계합니다.

**준비물:** 실습 2 코드

#### 단계
1. **인터페이스 생성**
   ```java
   public interface PaymentMethod { void pay(int amount); String name(); }
   public interface DiscountPolicy { int discount(int originalPrice); String name(); }
   ```
2. **결제 구현체 작성**
   - `CardPayment`, `BankTransferPayment`, `KakaoPayPayment`
   - 각 클래스에 `@Override` 사용
3. **할인 정책 구현체 작성**
   - `NoDiscountPolicy`, `FixedDiscountPolicy`, `RateDiscountPolicy`
4. **`CheckoutService` 작성**
   ```java
   public class CheckoutService {
       public int checkout(int originalPrice, DiscountPolicy discountPolicy, PaymentMethod paymentMethod) {
           int discount = discountPolicy.discount(originalPrice);
           int finalPrice = Math.max(originalPrice - discount, 0);
           System.out.println("정책=" + discountPolicy.name() + ", 할인=" + discount);
           paymentMethod.pay(finalPrice);
           return finalPrice;
       }
   }
   ```
5. **`main`에서 조합 테스트**
   - 같은 상품 가격에 결제수단/할인정책 조합을 바꿔 실행합니다.
6. **`Object` 메서드 실습**
   - `Member` 클래스에 `toString`, `equals`, `hashCode`를 구현하고 `HashSet`에서 중복 여부를 확인합니다.
7. **리팩터링**
   - `if/else`로 결제수단을 분기하던 코드를 인터페이스 다형성으로 바꿉니다.

**검증 방법(기대 출력)**
- 결제수단/정책 조합에 따라 결과 금액과 메시지가 달라집니다.
- 같은 id를 가진 `Member`는 `HashSet`에서 중복으로 처리됩니다.

**막힐 때 체크리스트**
- 인터페이스 타입으로 변수를 선언했는지 확인합니다(`PaymentMethod method = new CardPayment(...);`).
- `equals`를 바꾸면 `hashCode`도 같이 바꿨는지 확인합니다.

### 실습 4: 컬렉션 주문 처리기 + 콘솔 시스템(CSV 저장) (150분)

**목표:** 예외/컬렉션/Stream/파일 I/O를 통합해 주문·재고 관리 콘솔 시스템을 완성합니다.

**준비물:** 실습 3 코드

#### 단계
1. **도메인 클래스 준비**: `Product`, `Order`, `OrderItem`(또는 단순화된 주문 구조)
2. **저장소 역할 컬렉션 구성**
   ```java
   Map<Long, Product> productStore = new HashMap<>();
   List<Order> orders = new ArrayList<>();
   ```
3. **주문 서비스 로직 작성**
   - 상품 존재 여부 확인
   - 재고 부족 시 커스텀 예외(`InsufficientStockException`) 발생
   - 성공 시 재고 차감 + 주문 생성
4. **Stream으로 조회 기능 구현**
   - 카테고리별 상품 목록, 가격 이상 상품, 주문 총액 계산
5. **CSV 저장 기능 구현**
   ```java
   Path path = Paths.get("orders.csv");
   List<String> lines = new ArrayList<>();
   lines.add("orderId,productName,quantity,totalPrice");
   for (Order order : orders) {
       lines.add(order.toCsvLine());
   }
   Files.write(path, lines);
   ```
6. **CSV 읽기 기능 구현**
   - 프로그램 시작 시 기존 파일이 있으면 읽어 콘솔에 출력합니다.
7. **메뉴 기반 콘솔 UI 구성**
   - 1) 상품 등록 2) 상품 목록 3) 주문 생성 4) 주문 목록 5) CSV 저장 0) 종료

**검증 방법(기대 출력)**
- 주문 생성 시 재고가 감소합니다.
- 재고 부족 주문 시 예외 메시지가 출력되고 주문이 저장되지 않습니다.
- `orders.csv` 파일이 생성되고 내용이 열립니다.

**막힐 때 체크리스트**
- 파일 입출력 예외(`IOException`)를 처리했는지 확인합니다.
- 수량/가격 검증이 서비스 로직에 있는지 확인합니다.
- CSV 컬럼 순서와 헤더가 일치하는지 확인합니다.

## 5. 미니 프로젝트 / 종합 과제

### 과제명
**콘솔 기반 주문·재고 관리 시스템 (Java OOP 종합)**

### 목표
3주차 Java 핵심 문법과 객체지향 설계를 종합하여, 작은 도메인 모델과 비즈니스 로직을 스스로 설계하고 구현합니다. 단순 문법 암기가 아니라 "역할 분리된 클래스 설계"가 핵심입니다.

### 필수 요구사항 (5개)
1. **도메인 클래스 설계:** `Product`, `Member`(또는 Customer), `Order` 중 최소 3개 클래스를 구현하고 캡슐화를 적용합니다.
2. **검증 로직:** 가격/수량/재고/입력값에 대한 유효성 검증을 생성자 또는 메서드에 포함합니다.
3. **다형성 또는 인터페이스 1개 이상:** 예) 할인정책(`DiscountPolicy`) 또는 결제수단(`PaymentMethod`) 인터페이스를 사용합니다.
4. **컬렉션 활용:** `List`/`Map`을 사용해 상품/주문 데이터를 관리하고 조회 기능을 제공합니다.
5. **파일 저장:** 주문 또는 상품 데이터를 CSV 파일로 저장하는 기능을 구현합니다.

### 도전 요구사항 (2개)
1. **Stream 통계:** 카테고리별 상품 수, 총 매출, 평균 주문 금액 등을 Stream으로 계산합니다.
2. **커스텀 예외:** `InsufficientStockException` 같은 커스텀 예외를 만들고 의미 있는 메시지를 제공합니다.

### 제출물
- GitHub 저장소 주소
- 실행 가능한 Java 소스 코드
- `README.md` (실행 방법, 클래스 설계 설명, 기능 목록, 예외 처리 사례, 실행 화면 캡처)
- 샘플 CSV 파일(`products.csv` 또는 `orders.csv`)
- 제출 기한: **3주차 금요일 18:00**

### 평가표 (총 100점)

| 항목 | 배점 | 기준 |
|---|---:|---|
| 객체지향 설계 | 25 | 클래스 책임 분리, 캡슐화, 생성자/메서드 설계 적절 |
| 문법/기능 구현 | 20 | 조건문/반복문/컬렉션/예외 처리 정확 |
| 다형성/인터페이스 활용 | 15 | 인터페이스 또는 추상화 적용이 실제 기능에 연결됨 |
| 데이터 처리/파일 I/O | 15 | 주문/재고 처리 및 CSV 저장/읽기 동작 |
| 예외 처리/안정성 | 10 | 잘못된 입력과 비즈니스 오류를 안전하게 처리 |
| 코드 품질/문서화 | 15 | 패키지 구조, 네이밍, README, 실행 방법 명확 |
| **합계** | **100** |  |

### 참고용 핵심 뼈대 코드

```java
package com.skala.week3.project;

import java.util.*;

public class Product {
    private final Long id;
    private String name;
    private int price;
    private int stock;

    public Product(Long id, String name, int price, int stock) {
        if (name == null || name.isBlank()) throw new IllegalArgumentException("상품명은 필수입니다.");
        if (price < 0 || stock < 0) throw new IllegalArgumentException("가격/재고는 0 이상이어야 합니다.");
        this.id = id;
        this.name = name;
        this.price = price;
        this.stock = stock;
    }

    public void decreaseStock(int quantity) {
        if (quantity <= 0) throw new IllegalArgumentException("수량은 1 이상이어야 합니다.");
        if (stock < quantity) throw new IllegalStateException("재고 부족: " + name);
        stock -= quantity;
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public int getPrice() { return price; }
    public int getStock() { return stock; }

    public String toCsv() {
        return id + "," + name + "," + price + "," + stock;
    }
}
```

```java
package com.skala.week3.project;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;

public class StoreApp {
    public static void main(String[] args) throws IOException {
        Map<Long, Product> products = new HashMap<>();
        products.put(1L, new Product(1L, "Keyboard", 39000, 10));
        products.put(2L, new Product(2L, "Mouse", 25000, 5));

        // 주문 예시
        Product keyboard = products.get(1L);
        keyboard.decreaseStock(2);
        System.out.println("남은 재고: " + keyboard.getStock());

        // CSV 저장 예시
        List<String> lines = new ArrayList<>();
        lines.add("id,name,price,stock");
        for (Product p : products.values()) {
            lines.add(p.toCsv());
        }
        Files.write(Paths.get("products.csv"), lines);
        System.out.println("products.csv 저장 완료");
    }
}
```

## 6. 복습 퀴즈 (10문항)

### Q1. (객관식) JDK/JRE/JVM 관계로 올바른 것은?
1. JVM이 JDK를 포함한다.
2. JDK가 JRE를 포함하고, JRE는 JVM을 포함한다.
3. JRE가 JDK를 포함한다.
4. 세 가지는 동일한 용어다.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** JDK는 개발 도구를 포함한 상위 개념이고, JRE는 실행 환경, JVM은 바이트코드를 실행하는 가상 머신입니다.

</details>

### Q2. (단답형) Java에서 문자열 비교 시 `==` 대신 `equals()`를 권장하는 이유를 쓰세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** `==`는 참조(같은 객체) 비교이고, `equals()`는 문자열 내용 비교이기 때문입니다.
- **해설:** 내용이 같아도 서로 다른 객체이면 `==`는 false가 될 수 있습니다. 문자열 값 비교는 `equals()`를 사용해야 합니다.

</details>

### Q3. (코드 출력 예측) 출력 결과는?
```java
String a = "hello";
String b = a;
a = a.toUpperCase();
System.out.println(b);
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `hello`
- **해설:** `String`은 불변 객체입니다. `toUpperCase()`는 새 문자열을 반환하며 기존 `b`가 가리키는 문자열은 변하지 않습니다.

</details>

### Q4. (객관식) 캡슐화에 대한 설명으로 가장 적절한 것은?
1. 필드를 모두 public으로 열어 접근성을 높인다.
2. 필드를 private으로 숨기고 필요한 접근을 메서드로 제공한다.
3. 상속을 금지하는 기능이다.
4. 예외를 자동으로 처리하는 기능이다.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** 캡슐화는 객체의 내부 상태를 보호하고, 유효성 검증이 포함된 메서드를 통해서만 상태를 변경하도록 하는 원칙입니다.

</details>

### Q5. (코드 빈칸) 재고가 부족할 때 예외를 던지려고 합니다. 빈칸을 채우세요.
```java
if (stock < quantity) {
    ____ new IllegalStateException("재고가 부족합니다.");
}
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `throw`
- **해설:** `throw`는 예외 객체를 실제로 발생시킵니다. `throws`는 메서드 선언부에서 예외 가능성을 알릴 때 사용합니다.

</details>

### Q6. (객관식) `HashSet`과 `HashMap`에 대한 설명으로 옳은 것은?
1. `HashSet`은 키-값 쌍을 저장한다.
2. `HashMap`은 중복 없는 단일 값만 저장한다.
3. `HashSet`은 중복을 허용하지 않고, `HashMap`은 키-값을 저장한다.
4. 둘 다 인덱스로만 접근한다.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 3
- **해설:** `Set`은 중복 없는 값 집합, `Map`은 키-값 구조입니다. `HashMap`의 키는 중복될 수 없고, 같은 키에 값을 넣으면 덮어씁니다.

</details>

### Q7. (단답형) `equals()`를 재정의할 때 `hashCode()`도 함께 재정의해야 하는 이유를 쓰세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** `HashMap`, `HashSet` 같은 해시 기반 컬렉션이 `hashCode`를 먼저 사용하기 때문에, equals만 재정의하면 동일 객체를 중복으로 처리하거나 찾지 못할 수 있습니다.
- **해설:** equals가 true인 두 객체는 반드시 같은 hashCode를 가져야 해시 컬렉션이 정상 동작합니다.

</details>

### Q8. (코드 출력 예측) 아래 Stream 코드의 출력은?
```java
List<Integer> nums = List.of(1,2,3,4,5,6);
List<Integer> result = nums.stream().filter(n -> n % 2 == 0).map(n -> n * 10).toList();
System.out.println(result);
```

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** `[20, 40, 60]`
- **해설:** 짝수(2,4,6)만 필터링된 후 각각 10배로 변환되어 `[20, 40, 60]`이 됩니다.

</details>

### Q9. (객관식) `Optional` 사용법으로 가장 적절한 것은?
1. 값이 없어도 `optional.get()`을 바로 호출한다.
2. `orElse`, `orElseThrow`, `ifPresent` 등으로 안전하게 처리한다.
3. `Optional`은 null을 완전히 제거하므로 검증이 필요 없다.
4. 모든 필드를 Optional로 선언해야 한다.

<details>
<summary>정답 및 해설 보기</summary>

- **정답:** 2
- **해설:** Optional은 값 부재 가능성을 표현하는 도구입니다. `get()`을 무조건 호출하면 `NoSuchElementException` 위험이 있으므로 안전한 메서드를 사용합니다.

</details>

### Q10. (단답형) `ArrayList` 대신 `HashMap`이 더 적합한 상황을 하나 쓰세요.

<details>
<summary>정답 및 해설 보기</summary>

- **정답 예시:** 상품 ID로 상품을 빠르게 조회해야 하는 경우(키: productId, 값: Product).
- **해설:** `HashMap`은 키 기반 조회에 강점이 있습니다. 순차 목록이 필요하면 `List`, 고유 키 조회가 필요하면 `Map`이 적합합니다.

</details>

## 7. 다음 주 예고 및 추천 자료

### 7.1 다음 주 예고 (4주차: Spring Boot와 REST API 1)

다음 주에는 3주차에 만든 Java 객체지향 코드를 웹 백엔드 구조로 확장합니다. Spring Boot 프로젝트를 생성하고, Controller-Service-Repository 계층 구조와 DI를 적용해 API를 만듭니다. 또한 REST 원칙에 따라 상품 CRUD API를 구현하고, Spring Data JPA와 H2를 사용해 DB 연동까지 진행합니다. 3주차의 클래스 설계와 예외 처리 경험이 그대로 서비스/도메인 설계의 기초가 됩니다.

### 7.2 추천 자료 (공식 문서 위주)

| 자료 | 링크 | 포인트 |
|---|---|---|
| Oracle Java Tutorials | https://docs.oracle.com/javase/tutorial/ | Java 기본 문법과 OOP 공식 튜토리얼 |
| Java SE 17 API Docs | https://docs.oracle.com/en/java/javase/17/docs/api/ | 표준 라이브러리 클래스/메서드 확인 |
| Java Collections Framework | https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/doc-files/coll-overview.html | 컬렉션 구조와 선택 기준 |
| Baeldung Java Collections(보조) | https://www.baeldung.com/java-collections | 예제 중심 복습(공식 문서 보완용) |
| IntelliJ IDEA Docs | https://www.jetbrains.com/help/idea/getting-started.html | 프로젝트 생성/디버깅/실행 설정 |

### 7.3 주차 이동

- 이전 주차: [02주차 JavaScript 심화와 Vue](./02주차_JavaScript_심화와_Vue.md)
- 다음 주차: [04주차 Spring Boot와 REST API 1](./04주차_Spring_Boot와_REST_API_1.md)

---
