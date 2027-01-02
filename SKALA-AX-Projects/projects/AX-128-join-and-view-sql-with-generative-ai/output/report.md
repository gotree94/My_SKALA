# AX-128 생성형 AI 조인/뷰 SQL 리포트

- 방언: SQLite / 요약: SQLite 조인/뷰 SQL 생성: 3건 중 3건 정적검증 통과 (테이블 4개).

## Q1 (JOIN) — 고객별 주문 금액 합계(고객명, 등급 포함)

- 정적검증: PASS (all ok)

```sql
SELECT customers.id, customers.name, customers.grade, SUM(orders.amount) AS total_amount
FROM customers
JOIN orders ON orders.customer_id = customers.id
GROUP BY customers.id, customers.name, customers.grade;
```

## Q2 (VIEW) — 주문상세(주문ID,고객명,상품명,수량,금액)

- 정적검증: PASS (all ok)

```sql
CREATE VIEW v_order_detail AS
SELECT orders.id, customers.name, products.name, order_items.qty, order_items.price
FROM customers
JOIN orders ON orders.customer_id = customers.id
JOIN order_items ON order_items.order_id = orders.id
JOIN products ON order_items.product_id = products.id;
```

## Q3 (JOIN) — 지역별 완료 주문 건수

- 정적검증: PASS (all ok)

```sql
SELECT customers.region, COUNT(orders.id) AS done_cnt
FROM customers
JOIN orders ON orders.customer_id = customers.id
WHERE orders.status = 'DONE'
GROUP BY customers.region;
```
