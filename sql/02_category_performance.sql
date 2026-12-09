-- Revenue, profit and return rate by product category
SELECT
    category,
    SUM(quantity)                                                AS units_sold,
    ROUND(SUM(gross_revenue), 0)                                 AS gross_revenue,
    ROUND(SUM(net_profit), 0)                                    AS net_profit,
    ROUND(100.0 * SUM(net_profit) / SUM(gross_revenue), 1)       AS profit_pct_of_gross,
    ROUND(100.0 * SUM(is_returned) / COUNT(*), 1)                AS return_rate_pct,
    ROUND(SUM(CASE WHEN is_returned = 1 THEN gross_revenue ELSE 0 END), 0) AS revenue_lost_to_returns
FROM order_lines
GROUP BY category
ORDER BY net_profit DESC;
