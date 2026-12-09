-- Regional performance, delivery speed, and app vs web order value
SELECT
    region,
    COUNT(DISTINCT order_id)                                     AS orders,
    ROUND(SUM(net_revenue), 0)                                   AS net_revenue,
    ROUND(SUM(gross_revenue) / COUNT(DISTINCT order_id), 2)      AS avg_order_value,
    ROUND(AVG(delivery_days), 1)                                 AS avg_delivery_days,
    ROUND(100.0 * SUM(is_returned) / COUNT(*), 1)                AS return_rate_pct
FROM order_lines
GROUP BY region
ORDER BY net_revenue DESC;

-- App vs Web
SELECT
    channel,
    COUNT(DISTINCT order_id)                                     AS orders,
    ROUND(SUM(gross_revenue) / COUNT(DISTINCT order_id), 2)      AS avg_order_value,
    ROUND(1.0 * COUNT(*) / COUNT(DISTINCT order_id), 2)          AS items_per_order,
    ROUND(100.0 * SUM(is_returned) / COUNT(*), 1)                AS return_rate_pct
FROM order_lines
GROUP BY channel;
