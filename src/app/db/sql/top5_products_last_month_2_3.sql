WITH sales AS (
  SELECT
    p.id AS product_id,
    p.name AS product_name,
    SUM(oi.quantity) AS total_qty
  FROM order_items oi
  JOIN orders o ON oi.order_id = o.id
  JOIN products p ON oi.product_id = p.id
  WHERE o.created_at >= now() - interval '1 month'
  GROUP BY p.id, p.name
),
product_roots AS (
  SELECT
    p.id AS product_id,
    (
      SELECT a_root.name FROM (
        WITH RECURSIVE ancestors(id, parent_id, name) AS (
          SELECT c.id, c.parent_id, c.name FROM categories c WHERE c.id = p.category_id
          UNION ALL
          SELECT c2.id, c2.parent_id, c2.name FROM categories c2
          JOIN ancestors a ON c2.id = a.parent_id
        )
        SELECT * FROM ancestors WHERE parent_id IS NULL LIMIT 1
      ) a_root
    ) AS top_category
  FROM products p
)
SELECT
  s.product_name,
  COALESCE(pr.top_category, 'Uncategorized') AS top_level_category,
  s.total_qty
FROM sales s
LEFT JOIN product_roots pr ON pr.product_id = s.product_id
ORDER BY s.total_qty DESC
LIMIT 5;
