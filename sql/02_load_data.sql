TRUNCATE sales, stores;

\copy stores FROM 'data/store.csv' WITH (FORMAT csv, HEADER true) 
\copy sales FROM 'data/train.csv' WITH (FORMAT csv, HEADER true)

SELECT COUNT(*) AS store_rows FROM stores;
SELECT COUNT(*) AS sales_rows, MIN(sale_date) AS first_day, MAX(sale_date) AS last_day FROM sales;