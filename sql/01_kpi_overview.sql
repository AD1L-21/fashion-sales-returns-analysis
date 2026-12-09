-- Headline KPIs by year
SELECT
    strftime('%Y', order_date)                                   AS year,
    COUNT(DISTINCT order_id)                                     AS orders,
    COUNT(DISTINCT customer_id)                                  AS customers,
    ROUND(SUM(gross_revenue), 0)                                 AS gross_revenue,
    ROUND(SUM(net_revenue), 0)                                   AS net_revenue,
    ROUND(SUM(net_profit), 0)                                    AS net_profit,
    ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 1)         AS net_margin_pct,
    ROUND(SUM(gross_revenue) / COUNT(DISTINCT order_id), 2)      AS avg_order_value,
    ROUND(100.0 * SUM(is_returned) / COUNT(*), 1)                AS return_rate_pct
FROM order_lines
GROUP BY year
ORDER BY year;
