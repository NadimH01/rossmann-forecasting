/* Q4: How do average sales change by month and year? */
SELECT d.month_name,
       ROUND(AVG(f.sales) FILTER (WHERE d.year = 2013)) AS avg_2013,
       ROUND(AVG(f.sales) FILTER (WHERE d.year = 2014)) AS avg_2014,
       ROUND(AVG(f.sales) FILTER (WHERE d.year = 2015)) AS avg_2015
FROM fact_sales f
JOIN dim_date d ON d.date = f.sale_date
WHERE f.is_open = 1 AND f.sales > 0
GROUP BY d.month, d.month_name
ORDER BY d.month;

/* Q5: How many stores open on holidays, and what do they sell? */
SELECT state_holiday,
       COUNT(*) AS store_days,
       ROUND(100.0 * AVG(is_open), 1) AS pct_open,
       ROUND(AVG(sales) FILTER (WHERE is_open = 1 AND sales > 0)) AS avg_sales_when_open
FROM fact_sales
GROUP BY state_holiday
ORDER BY store_days DESC;

/* Q6: Do stores near a competitor sell less? */
SELECT CASE
           WHEN s.competition_distance < 500 THEN 'Under 500 m'
           WHEN s.competition_distance < 2000 THEN '500 m to 2 km'
           WHEN s.competition_distance < 10000 THEN '2 to 10 km'
           WHEN s.competition_distance >= 10000 THEN '10 km or more'
           ELSE 'Unknown'
       END AS competitor,
       COUNT(DISTINCT s.store_id) AS stores,
       ROUND(AVG(f.sales)) AS avg_daily_sales
FROM fact_sales f
JOIN dim_store s ON s.store_id = f.store_id
WHERE f.is_open = 1 AND f.sales > 0
GROUP BY competitor
ORDER BY MIN(s.competition_distance);