# Rossmann Sales Forecasting

Predicting daily sales for 1,115 drugstores up to one week ahead, using PostgreSQL, Python (LightGBM) and Power BI.

**Result:** 9.9% average error (MAPE) on six unseen weeks, with a 16% lower MAE than a simple baseline.

![Sales overview](images/sales_overview.png)

## Business problem
Store managers need sales forecasts to plan staff and stock. Low forecasts risk empty shelves, and high forecasts waste money.

## How it works
CSV files → PostgreSQL star schema → LightGBM → forecasts saved to PostgreSQL → Power BI

## Key findings
- Sales were 39% higher on promotion days. The gap was largest on Mondays (57%) and smallest on Fridays (22%).
- December was the strongest month, at about 8,600 per store per day.
- Type B stores had the highest average daily sales (10,233), but there are only 17 of them.

These are patterns in past data, not proof of cause.

## Model results
Test period: 20 June to 31 July 2015.

| Model | MAE | MAPE |
|---|---|---|
| Baseline (same day two weeks earlier) | 801 | 11.6% |
| LightGBM | **671** | **9.9%** |

- Data was split by time, so the model never trained on future days.
- Past sales features are at least 7 days old, to avoid data leakage.
- Overall bias was -0.2%.

![Forecast](images/forecast.png)
![Model accuracy](images/model_accuracy.png)

## What I learned from the errors
Store 292 had the highest error (68.5%). Its sales jumped to 29,161 on 29 June, then it closed from 11 July until the data ends. Past sales could not show this in advance, so planned closures would be a useful feature.

## Limitations
- The data covers 2013 to 2015, so the model needs recent data before real use.
- 180 stores have no data from July to December 2014.
- The model assumes that opening days and promotions are known in advance.

## Run it yourself
1. Download `train.csv` and `store.csv` from [Kaggle](https://www.kaggle.com/c/rossmann-store-sales/data) into a `data` folder.
2. Create a PostgreSQL database called `rossmann`.
3. Create a `.env` file containing `DB_PASSWORD='your-password'`.
4. Run these commands:

```bash
pip install -r requirements.txt
psql -U postgres -d rossmann -f sql/01_create_tables.sql
psql -U postgres -d rossmann -f sql/02_load_data.sql
psql -U postgres -d rossmann -f sql/03_clean_data.sql
python src/predict.py
```

5. Open `powerbi/rossmann_report.pbit` in Power BI Desktop.