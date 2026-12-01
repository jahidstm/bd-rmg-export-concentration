-- Which products and market groups gained or lost share from one year to the next?
-- The 'Non-traditional' rows answer whether non-traditional markets are growing in share.
WITH shares AS (
    SELECT 'product' AS kind, fy, fy_start, product AS item,
           100 * value / SUM(value) OVER (PARTITION BY fy) AS share
    FROM products
    UNION ALL
    SELECT 'block', fy, fy_start, block,
           100 * SUM(total) / SUM(SUM(total)) OVER (PARTITION BY fy)
    FROM markets
    GROUP BY fy, fy_start, block
)
SELECT kind, item, fy, ROUND(share, 2) AS share_pct,
       ROUND(share - LAG(share) OVER (PARTITION BY kind, item ORDER BY fy_start), 2) AS change_pct_points
FROM shares
ORDER BY kind, item, fy;
