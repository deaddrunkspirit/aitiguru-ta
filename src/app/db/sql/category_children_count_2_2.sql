SELECT
  p.id,
  p.name,
  COUNT(child.id) AS children_count
FROM categories p
LEFT JOIN categories child ON child.parent_id = p.id
GROUP BY p.id, p.name
ORDER BY children_count DESC;
