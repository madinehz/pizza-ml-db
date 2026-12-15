import pandas as pd
from sqlalchemy import text
from db import engine


def load_data():
    with engine.connect() as conn:
        existing = conn.execute(text("SELECT COUNT(*) FROM orders")).scalar()
    if existing > 0:
        print(f"Data already loaded ({existing} orders), skipping")
        return

    pizza_types = pd.read_csv("data/pizza_types.csv", encoding="latin1")
    pizzas = pd.read_csv("data/pizzas.csv")
    orders = pd.read_csv("data/orders.csv")
    order_details = pd.read_csv("data/order_details.csv")

    orders = orders.rename(columns={"date": "order_date", "time": "order_time"})
    orders["order_date"] = pd.to_datetime(orders["order_date"]).dt.date

    pizza_types.to_sql("pizza_types", engine, if_exists="append", index=False)
    pizzas.to_sql("pizzas", engine, if_exists="append", index=False)
    orders.to_sql("orders", engine, if_exists="append", index=False)
    order_details.to_sql("order_details", engine, if_exists="append", index=False)

    for table in ["pizza_types", "pizzas", "orders", "order_details"]:
        count = pd.read_sql(f"SELECT COUNT(*) FROM {table}", engine).iloc[0, 0]
        print(f"{table}: {count} rows")


if __name__ == "__main__":
    load_data()