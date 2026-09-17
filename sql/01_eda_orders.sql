SELECT
    COUNT(*) AS total_orders,
    MIN(created_at) AS min_created_at,
    MAX(created_at) AS max_created_at,
    MIN(total) AS min_total,
    MAX(total) AS max_total,
    AVG(total) AS avg_total
FROM orders;
