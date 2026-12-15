import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sqlalchemy import text
from db import engine

QUERY = """
SELECT o.order_date, SUM(od.quantity) AS pizzas_sold
FROM orders o
JOIN order_details od ON o.order_id = od.order_id
GROUP BY o.order_date
ORDER BY o.order_date
"""

FEATURES = ["day_of_week", "is_weekend", "lag_1", "lag_7"]


def load_sales():
    df = pd.read_sql(QUERY, engine)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["day_of_week"] = df["order_date"].dt.day_of_week
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    df["lag_1"] = df["pizzas_sold"].shift(1)
    df["lag_7"] = df["pizzas_sold"].shift(7)
    return df.dropna()


def train_and_save():
    df = load_sales()
    X = df[FEATURES]
    y = df["pizzas_sold"]

    split = int(len(df) * 0.8)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    model = RandomForestRegressor(n_estimators=200, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    baseline = np.full(len(y_test), y_train.mean())
    metrics = {
        "model_name": "RandomForest",
        "mae": round(float(mean_absolute_error(y_test, y_pred)), 2),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, y_pred))), 2),
        "r2": round(float(r2_score(y_test, y_pred)), 3),
        "mape": round(float(np.mean(np.abs((y_test - y_pred) / y_test)) * 100), 2),
        "baseline_mae": round(float(mean_absolute_error(y_test, baseline)), 2),
        "train_rows": len(X_train),
        "test_rows": len(X_test),
    }

    results = pd.DataFrame({
        "prediction_date": df["order_date"].iloc[split:].dt.date,
        "actual_sales": y_test.astype(int),
        "predicted_sales": y_pred.round(2),
        "model_name": "RandomForest",
    })

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE predictions RESTART IDENTITY"))
    results.to_sql("predictions", engine, if_exists="append", index=False)
    pd.DataFrame([metrics]).to_sql("model_runs", engine, if_exists="append", index=False)

    return metrics


if __name__ == "__main__":
    result = train_and_save()
    for key, value in result.items():
        print(f"{key}: {value}")