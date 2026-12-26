import lightgbm as lgb
import numpy as np
import pandas as pd

from baseline import baseline_prediction, score, split_data
from db import engine
from train import FEATURES, predict_sales, prepare_data, train_model


def train_final_model(train, valid):
    # Use validation to choose the number of trees, then learn from both parts
    first_model = train_model(train, valid)
    settings = first_model.get_params()
    settings["n_estimators"] = first_model.best_iteration_

    history = pd.concat([train, valid])
    final_model = lgb.LGBMRegressor(**settings)
    final_model.fit(history[FEATURES], np.log(history["sales"]))
    return final_model, history


if __name__ == "__main__":
    train, valid, test = split_data(prepare_data())
    model, history = train_final_model(train, valid)

    results = test[["store_id", "sale_date"]].copy()
    results["actual_sales"] = test["sales"]
    results["baseline_forecast"] = (
        baseline_prediction(test, "lag_14", history["sales"].median()).round().astype(int)
    )
    results["model_forecast"] = predict_sales(model, test).round().astype(int)

    print("\nFinal results on the test period")
    for name, column in [("Baseline", "baseline_forecast"), ("LightGBM", "model_forecast")]:
        mae, mape = score(results["actual_sales"], results[column])
        print(f"{name:<10} MAE: {mae:>6.0f}   MAPE: {mape:>5.1f}%")

    bias = 100 * (results["model_forecast"].sum() / results["actual_sales"].sum() - 1)
    print(f"Total forecast compared with total sales: {bias:+.1f}%")

    # Where does the model make its biggest errors?
    errors = results.assign(
        day_of_week=test["day_of_week"],
        error_pct=100
        * (results["model_forecast"] - results["actual_sales"]).abs()
        / results["actual_sales"],
    )
    print("\nAverage error % by weekday (1 = Monday)")
    print(errors.groupby("day_of_week")["error_pct"].mean().round(1).to_string())

    print("\n5 stores with the highest average error %")
    by_store = errors.groupby("store_id")["error_pct"].mean()
    print(by_store.nlargest(5).round(1).to_string())

    results.to_sql("fact_forecast", engine, if_exists="replace", index=False, chunksize=5000)
    saved = pd.read_sql("SELECT COUNT(*) AS saved_rows FROM fact_forecast", engine)
    print("\nRows saved to fact_forecast:", saved["saved_rows"].iloc[0])