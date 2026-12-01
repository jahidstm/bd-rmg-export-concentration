-- How much of RMG export does each product and each market take in a given year?
SELECT 'product' AS kind, fy, product AS item,
       ROUND(100 * value / SUM(value) OVER (PARTITION BY fy), 2) AS share_pct
FROM products
UNION ALL
SELECT 'market', fy, market,
       ROUND(100 * total / SUM(total) OVER (PARTITION BY fy), 2)
FROM markets
UNION ALL
SELECT 'block', fy, block,
       ROUND(100 * SUM(total) / SUM(SUM(total)) OVER (PARTITION BY fy), 2)
FROM markets
GROUP BY fy, block
ORDER BY kind, fy, share_pct DESC;
