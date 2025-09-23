SELECT
  c.name,
  SUM(oi.quantity * oi.price) AS total_spent
FROM clients c
JOIN orders o ON o.client_id = c.id
JOIN order_items oi ON oi.order_id = o.id
GROUP BY c.name
ORDER BY c.name;

