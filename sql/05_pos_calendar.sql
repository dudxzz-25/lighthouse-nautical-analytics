-- Reproducible analysis cutoff used in the challenge report.
WITH params AS (
    SELECT DATE '2026-08-16' AS analysis_date
),
calendar AS (
    SELECT
        day::date AS date,
        CASE EXTRACT(ISODOW FROM day)
            WHEN 1 THEN 'Segunda-feira'
            WHEN 2 THEN 'Terça-feira'
            WHEN 3 THEN 'Quarta-feira'
            WHEN 4 THEN 'Quinta-feira'
            WHEN 5 THEN 'Sexta-feira'
            WHEN 6 THEN 'Sábado'
            WHEN 7 THEN 'Domingo'
        END AS weekday
    FROM params,
    generate_series(
        (SELECT MIN(placed_at)::date FROM orders),
        analysis_date,
        INTERVAL '1 day'
    ) AS day
),
daily_sales AS (
    SELECT
        placed_at::date AS date,
        SUM(total) AS sales_value
    FROM orders, params
    WHERE channel = 'pos'
      AND placed_at::date <= analysis_date
    GROUP BY placed_at::date
)
SELECT
    c.date,
    c.weekday,
    COALESCE(s.sales_value, 0) AS sales_value
FROM calendar c
LEFT JOIN daily_sales s
    ON s.date = c.date
ORDER BY c.date;
