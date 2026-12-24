/* Q1: How do sales differ on promotion days? */
SELECT promo,
       COUNT(*) AS store_days,
       ROUND(AVG(sales)) AS avg_sales
FROM fact_sales
WHERE is_open = 1 AND sales > 0
GROUP BY promo
ORDER BY promo;

/* Q2: Is the difference still there within each weekday? */
SELECT d.day_name,
       ROUND(AVG(f.sales) FILTER (WHERE f.promo = 0)) AS no_promo,
       ROUND(AVG(f.sales) FILTER (WHERE f.promo = 1)) AS with_promo,
       ROUND(100.0 * (AVG(f.sales) FILTER (WHERE f.promo = 1)
                    / AVG(f.sales) FILTER (WHERE f.promo = 0) - 1), 1) AS lift_pct
FROM fact_sales f
JOIN dim_date d ON d.date = f.sale_date
WHERE f.is_open = 1 AND f.sales > 0
GROUP BY d.day_of_week, d.day_name
ORDER BY d.day_of_week;

/* Q3: Which store types perform best? */
SELECT s.store_type,
       COUNT(DISTINCT f.store_id) AS stores,
       ROUND(AVG(f.sales)) AS avg_daily_sales,
       ROUND(SUM(f.sales)::numeric / SUM(f.customers), 2) AS sales_per_customer
FROM fact_sales f
JOIN dim_store s ON s.store_id = f.store_id
WHERE f.is_open = 1 AND f.sales > 0
GROUP BY s.store_type
ORDER BY avg_daily_sales DESC;