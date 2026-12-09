-- Do discounts pay for themselves? Margin and returns by discount level
SELECT
    CAST(discount_pct * 100 AS INTEGER) || '%'                  AS discount,
    COUNT(*)                                                     AS lines,
    ROUND(SUM(gross_revenue), 0)                                 AS gross_revenue,
    ROUND(SUM(net_profit), 0)                                    AS net_profit,
    ROUND(SUM(net_profit) / COUNT(*), 2)                         AS profit_per_line,
    ROUND(100.0 * SUM(is_returned) / COUNT(*), 1)                AS return_rate_pct
FROM order_lines
GROUP BY discount_pct
ORDER BY discount_pct;
