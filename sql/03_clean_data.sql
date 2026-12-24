DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_store;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_store AS
SELECT store_id,
       UPPER(store_type) AS store_type,
       CASE assortment
           WHEN 'a' THEN 'Basic'
           WHEN 'b' THEN 'Extra'
           WHEN 'c' THEN 'Extended'
       END AS assortment,
       competition_distance,
       promo2
FROM stores;
ALTER TABLE dim_store ADD PRIMARY KEY (store_id);

CREATE TABLE dim_date AS
SELECT d::date AS date,
       EXTRACT(YEAR FROM d)::int AS year,
       EXTRACT(MONTH FROM d)::int AS month,
       TO_CHAR(d, 'FMMonth') AS month_name,
       EXTRACT(ISODOW FROM d)::int AS day_of_week,
       TO_CHAR(d, 'FMDay') AS day_name
FROM generate_series('2013-01-01'::date, '2015-12-31'::date, INTERVAL '1 day') AS d;
ALTER TABLE dim_date ADD PRIMARY KEY (date);

CREATE TABLE fact_sales AS
SELECT store_id, sale_date, sales, customers, is_open, promo,
       CASE state_holiday
           WHEN 'a' THEN 'Public holiday'
           WHEN 'b' THEN 'Easter'
           WHEN 'c' THEN 'Christmas'
           ELSE 'None'
       END AS state_holiday,
       school_holiday
FROM sales;
ALTER TABLE fact_sales ADD PRIMARY KEY (store_id, sale_date);
ALTER TABLE fact_sales ADD FOREIGN KEY (store_id) REFERENCES dim_store(store_id);
ALTER TABLE fact_sales ADD FOREIGN KEY (sale_date) REFERENCES dim_date(date);

SELECT (SELECT COUNT(*) FROM dim_store) AS stores,
       (SELECT COUNT(*) FROM dim_date) AS dates,
       (SELECT COUNT(*) FROM fact_sales) AS sales_rows,
       (SELECT SUM(sales) FROM sales) = (SELECT SUM(sales) FROM fact_sales) AS totals_match;

SELECT DATE_TRUNC('month', sale_date)::date AS month,
       COUNT(DISTINCT store_id) AS stores
FROM fact_sales
GROUP BY month
HAVING COUNT(DISTINCT store_id) < 1115
ORDER BY month;