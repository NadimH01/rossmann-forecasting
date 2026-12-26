import lightgbm as lgb
import numpy as np
import pandas as pd

from baseline import baseline_prediction, score, split_data
from features import load_features

CATEGORIES = ["store_type", "assortment", "state_holiday"]
FEATURES = CATEGORIES + [
    "day_of_week", "day", "month", "year",
    "promo", "school_holiday", "promo2", "competition_distance",
    "lag_7", "lag_14", "weekday_avg_4", "store_avg_28",
]


def prepare_data():
    data = load_features()
    for column in CATEGORIES:
        data[column] = data[column].astype("category")
    return data


def train_model(train, valid):
    model = lgb.LGBMRegressor(
        n_estimators=2000,
        learning_rate=0.05,
        num_leaves=63,
        random_state=42,
        verbose=-1,
    )
    model.fit(
        train[FEATURES], np.log(train["sales"]),
        eval_X=valid[FEATURES], eval_y=np.log(valid["sales"]),
        callbacks=[lgb.early_stopping(50), lgb.log_evaluation(100)],
    )
    return model


def predict_sales(model, data):
    return np.exp(model.predict(data[FEATURES]))


if __name__ == "__main__":
    train, valid, test = split_data(prepare_data())
    model = train_model(train, valid)

    baseline = baseline_prediction(valid, "lag_14", train["sales"].median())
    base_mae, base_mape = score(valid["sales"], baseline)
    model_mae, model_mape = score(valid["sales"], predict_sales(model, valid))

    print("\nResults on the validation period")
    print(f"Baseline   MAE: {base_mae:>6.0f}   MAPE: {base_mape:>5.1f}%")
    print(f"LightGBM   MAE: {model_mae:>6.0f}   MAPE: {model_mape:>5.1f}%")
    print(f"MAE reduced by {100 * (1 - model_mae / base_mae):.1f}%")

    importance = pd.Series(
        model.booster_.feature_importance(importance_type="gain"), index=FEATURES
    )
    share = 100 * importance / importance.sum()
    print("\nMost useful features (% of total gain)")
    print(share.sort_values(ascending=False).head(8).round(1).to_string())