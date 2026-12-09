-- Why are items coming back? Share of returns by reason, split by category type
SELECT
    CASE WHEN category IN ('Jeans', 'Dresses', 'Trainers') THEN 'Fit-sensitive' ELSE 'Other' END AS category_group,
    return_reason,
    COUNT(*)                                                     AS returned_lines,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (
        PARTITION BY CASE WHEN category IN ('Jeans', 'Dresses', 'Trainers') THEN 1 ELSE 0 END), 1) AS pct_of_group_returns
FROM order_lines
WHERE is_returned = 1
GROUP BY category_group, return_reason
ORDER BY category_group, returned_lines DESC;
