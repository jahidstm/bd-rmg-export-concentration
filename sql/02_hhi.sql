-- How concentrated is export across products and across markets?
-- HHI = sum of squared percentage shares: near 0 means spread out, 10,000 means one item has everything.
WITH items AS (
    SELECT 'product (5 named + other)' AS measure, fy, value FROM products
    UNION ALL
    SELECT 'market (each country)', fy, total FROM markets
    UNION ALL
    -- "Other Countries" is many countries in one row, so leave it out as a check
    SELECT 'market (without Other Countries)', fy, total FROM markets WHERE NOT is_aggregate
    UNION ALL
    SELECT 'market block (EU as one)', fy, SUM(total) FROM markets GROUP BY fy, block
),
shares AS (
    SELECT measure, fy, 100 * value / SUM(value) OVER (PARTITION BY measure, fy) AS share
    FROM items
)
SELECT measure, fy, ROUND(SUM(share * share), 0) AS hhi, COUNT(*) AS items
FROM shares
GROUP BY measure, fy
ORDER BY measure, fy;
