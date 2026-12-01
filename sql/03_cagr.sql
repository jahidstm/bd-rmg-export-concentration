-- How fast did RMG, woven and knit export grow per year (nominal USD)?
WITH series AS (
    SELECT 'RMG total' AS series, fy, fy_start, rmg AS value FROM rmg_vs_total
    UNION ALL SELECT 'Woven', fy, fy_start, woven FROM woven_knit
    UNION ALL SELECT 'Knit', fy, fy_start, knit FROM woven_knit
),
periods AS (
    SELECT series, 'full period' AS period, MIN(fy_start) AS from_year, MAX(fy_start) AS to_year
    FROM series GROUP BY series
    UNION ALL
    -- FY2020-21 as a start is a Covid-affected low base
    SELECT series, 'last five years', MAX(fy_start) - 5, MAX(fy_start)
    FROM series GROUP BY series
)
SELECT p.series, p.period, a.fy AS from_fy, b.fy AS to_fy, p.to_year - p.from_year AS years,
       ROUND(100 * (POWER(b.value / a.value, 1.0 / (p.to_year - p.from_year)) - 1), 2) AS cagr_pct
FROM periods p
JOIN series a ON a.series = p.series AND a.fy_start = p.from_year
JOIN series b ON b.series = p.series AND b.fy_start = p.to_year
ORDER BY p.series, p.period;
