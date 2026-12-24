import pandas as pd

from db import engine

QUERY = """
    SELECT f.store_id, f.sale_date, f.sales, f.is_open, f.promo,
           f.state_holiday, f.school_holiday,
           s.store_type, s.assortment, s.competition_distance, s.promo2
    FROM fact_sales f
    JOIN dim_store s ON s.store_id = f.store_id
"""


def add_features(df):
    df = df.copy()

    # Calendar features
    df["day_of_week"] = df["sale_date"].dt.day_of_week + 1
    df["day"] = df["sale_date"].dt.day
    df["month"] = df["sale_date"].dt.month
    df["year"] = df["sale_date"].dt.year

    # One row per date, one column per store. Closed days become empty.
    normal_day = (df["is_open"] == 1) & (df["sales"] > 0)
    wide = (
        df.assign(sales=df["sales"].where(normal_day))
        .pivot(index="sale_date", columns="store_id", values="sales")
        .asfreq("D")
    )

    # Past sales features: all use data at least 7 days old
    same_weekday = wide.groupby(wide.index.day_of_week)
    past = {
        "lag_7": wide.shift(7),
        "lag_14": wide.shift(14),
        "weekday_avg_4": same_weekday.transform(
            lambda s: s.shift(1).rolling(4, min_periods=1).mean()
        ),
        "store_avg_28": wide.shift(7).rolling(28, min_periods=7).mean(),
    }
    for name, table in past.items():
        df = df.join(table.unstack().rename(name), on=["store_id", "sale_date"])

    return df


def load_features():
    df = pd.read_sql(QUERY, engine, parse_dates=["sale_date"])
    df = add_features(df)
    return df[(df["is_open"] == 1) & (df["sales"] > 0)].reset_index(drop=True)


if __name__ == "__main__":
    data = load_features()
    print("Rows and columns:", data.shape)

    columns = ["sale_date", "promo", "sales", "lag_7", "lag_14", "weekday_avg_4", "store_avg_28"]
    store_1 = data[data["store_id"] == 1].sort_values("sale_date")
    print(store_1[columns].tail(8).to_string(index=False, float_format="%.0f"))