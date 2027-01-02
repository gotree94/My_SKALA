# AX-127 생성형 AI 프로시저/트리거 SQL 리포트

- 방언: MySQL / 종합: **PASS**
- 요약: MySQL 프로시저/트리거 SQL 생성: 2건 중 2건 정적검증, 동작시험 3/3 통과 -> PASS.

## P1 PROCEDURE sp_cancel_order — 주문이 CREATED 상태일 때만 CANCELLED로 변경

- 정적검증: PASS

```sql
DELIMITER $$
CREATE PROCEDURE sp_cancel_order(p_order_id INT)
BEGIN
    UPDATE orders
    SET status = 'CANCELLED'
    WHERE id = p_order_id
      AND status = 'CREATED';
END$$
DELIMITER ;
```

## T1 TRIGGER trg_orders_status_audit — 주문 상태 변경 시 감사 로그 기록

- 정적검증: PASS

```sql
DELIMITER $$
CREATE TRIGGER trg_orders_status_audit
AFTER UPDATE ON orders
FOR EACH ROW
BEGIN
    INSERT INTO order_audit (order_id, old_status, new_status, changed_at)
    VALUES (NEW.id, OLD.status, NEW.status, NOW());
END$$
DELIMITER ;
```

## 동작 시험

| 정의 | 기대 | 실제 | 결과 |
|---|---|---|---|
| P1 | UPDATED | UPDATED | PASS |
| P1 | SKIPPED | SKIPPED | PASS |
| T1 | AUDIT_WRITTEN | AUDIT_WRITTEN | PASS |
