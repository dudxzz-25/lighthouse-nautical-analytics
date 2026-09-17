WITH customer_sales AS (
    SELECT
        customer_id,
        SUM(total) AS total_revenue,
        COUNT(id) AS frequency,
        SUM(total) / COUNT(id) AS average_ticket
    FROM orders
    GROUP BY customer_id
),
category_diversity AS (
    SELECT
        o.customer_id,
        COUNT(DISTINCT p.category_id) AS category_diversity
    FROM orders o
    JOIN order_items oi
        ON oi.order_id = o.id
    JOIN product_variants pv
        ON pv.id = oi.product_variant_id
    JOIN products p
        ON p.id = pv.product_id
    GROUP BY o.customer_id
)
SELECT
    s.customer_id,
    ROUND(s.total_revenue, 2) AS total_revenue,
    s.frequency,
    ROUND(s.average_ticket, 2) AS average_ticket,
    d.category_diversity
FROM customer_sales s
JOIN category_diversity d
    ON d.customer_id = s.customer_id
WHERE d.category_diversity >= 13
ORDER BY
    s.average_ticket DESC,
    s.customer_id ASC
LIMIT 10;
