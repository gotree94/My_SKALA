SELECT customers.id, customers.name, customers.grade, SUM(orders.amount) AS total_amount
FROM customers
JOIN orders ON orders.customer_id = customers.id
GROUP BY customers.id, customers.name, customers.grade;

CREATE VIEW v_order_detail AS
SELECT orders.id, customers.name, products.name, order_items.qty, order_items.price
FROM customers
JOIN orders ON orders.customer_id = customers.id
JOIN order_items ON order_items.order_id = orders.id
JOIN products ON order_items.product_id = products.id;

SELECT customers.region, COUNT(orders.id) AS done_cnt
FROM customers
JOIN orders ON orders.customer_id = customers.id
WHERE orders.status = 'DONE'
GROUP BY customers.region;
