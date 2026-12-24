from features import load_features

VALID_START = "2015-05-09"
TEST_START = "2015-06-20"


def split_data(data):
    train = data[data["sale_date"] < VALID_START]
    valid = data[(data["sale_date"] >= VALID_START) & (data["sale_date"] < TEST_START)]
    test = data[data["sale_date"] >= TEST_START]
    return train, valid, test


def score(actual, predicted):
    error = (actual - predicted).abs()
    return error.mean(), 100 * (error / actual).mean()


def baseline_prediction(data, column, typical_sales):
    # If the past value is missing, use the store average, then a typical day
    return data[column].fillna(data["store_avg_28"]).fillna(typical_sales)


if __name__ == "__main__":
    train, valid, test = split_data(load_features())
    for name, part in [("Train", train), ("Validation", valid), ("Test", test)]:
        first, last = part["sale_date"].min().date(), part["sale_date"].max().date()
        print(f"{name:<11}{len(part):>8} rows   {first} to {last}")

    typical_sales = train["sales"].median()
    print("\nBaseline results on the validation period")
    for column in ["lag_7", "lag_14", "weekday_avg_4"]:
        predicted = baseline_prediction(valid, column, typical_sales)
        mae, mape = score(valid["sales"], predicted)
        print(f"{column:<15} MAE: {mae:>6.0f}   MAPE: {mape:>5.1f}%")