-- Repeat customers: how much revenue comes from customers with 3+ orders?
WITH per_customer AS (
    SELECT customer_id,
           COUNT(DISTINCT order_id) AS orders,
           SUM(net_revenue)         AS net_revenue
    FROM order_lines
    GROUP BY customer_id
)
SELECT
    CASE WHEN orders = 1 THEN '1 order'
         WHEN orders = 2 THEN '2 orders'
         WHEN orders BETWEEN 3 AND 5 THEN '3-5 orders'
         ELSE '6+ orders' END                                    AS customer_group,
    COUNT(*)                                                     AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)           AS pct_of_customers,
    ROUND(SUM(net_revenue), 0)                                   AS net_revenue,
    ROUND(100.0 * SUM(net_revenue) / SUM(SUM(net_revenue)) OVER (), 1) AS pct_of_revenue
FROM per_customer
GROUP BY customer_group
ORDER BY MIN(orders);

-- Basket size vs return rate ("bracketing": buying several sizes, keeping one)
SELECT
    CASE WHEN items >= 4 THEN '4+ items' ELSE items || ' item(s)' END AS basket_size,
    COUNT(*)                                                     AS lines,
    ROUND(100.0 * SUM(is_returned) / COUNT(*), 1)                AS return_rate_pct
FROM (
    SELECT o.*, COUNT(*) OVER (PARTITION BY order_id) AS items
    FROM order_lines o
)
GROUP BY basket_size
ORDER BY MIN(items);

-- Return rate by age band
SELECT c.age_band,
       ROUND(100.0 * SUM(o.is_returned) / COUNT(*), 1)           AS return_rate_pct
FROM order_lines o
JOIN customers c USING (customer_id)
GROUP BY c.age_band
ORDER BY c.age_band;
