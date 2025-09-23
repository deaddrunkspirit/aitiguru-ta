WITH last_month AS (
    SELECT NOW() - INTERVAL '30 days' AS cutoff
)
SELECT
    p.name,
    COALESCE(pc.name, c.name) AS root_category,
    SUM(oi.quantity) AS items_sold
FROM products p
JOIN order_items oi ON oi.product_id = p.id
JOIN orders o ON oi.order_id = o.id
JOIN categories c ON p.category_id = c.id
LEFT JOIN categories pc ON c.parent_id = pc.id
WHERE o.created_at >= (SELECT cutoff FROM last_month)
GROUP BY p.id, p.name, COALESCE(pc.name, c.name)
ORDER BY SUM(oi.quantity) DESC
LIMIT 5;

