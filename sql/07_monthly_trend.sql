-- Monthly revenue and return rate, with month-over-month growth
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date)                         AS month,
           SUM(gross_revenue)                                    AS gross_revenue,
           SUM(net_revenue)                                      AS net_revenue,
           100.0 * SUM(is_returned) / COUNT(*)                   AS return_rate_pct
    FROM order_lines
    GROUP BY month
)
SELECT month,
       ROUND(gross_revenue, 0)                                   AS gross_revenue,
       ROUND(net_revenue, 0)                                     AS net_revenue,
       ROUND(return_rate_pct, 1)                                 AS return_rate_pct,
       ROUND(100.0 * (net_revenue - LAG(net_revenue) OVER (ORDER BY month))
             / LAG(net_revenue) OVER (ORDER BY month), 1)        AS mom_growth_pct
FROM monthly
ORDER BY month;
