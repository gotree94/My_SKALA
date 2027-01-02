DELIMITER $$
CREATE PROCEDURE sp_cancel_order(p_order_id INT)
BEGIN
    UPDATE orders
    SET status = 'CANCELLED'
    WHERE id = p_order_id
      AND status = 'CREATED';
END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER trg_orders_status_audit
AFTER UPDATE ON orders
FOR EACH ROW
BEGIN
    INSERT INTO order_audit (order_id, old_status, new_status, changed_at)
    VALUES (NEW.id, OLD.status, NEW.status, NOW());
END$$
DELIMITER ;
