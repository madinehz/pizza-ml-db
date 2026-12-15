CREATE TABLE pizza_types (
    pizza_type_id VARCHAR(50) PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    category      VARCHAR(50)  NOT NULL,
    ingredients   TEXT
);

CREATE TABLE pizzas (
    pizza_id      VARCHAR(50) PRIMARY KEY,
    pizza_type_id VARCHAR(50) NOT NULL REFERENCES pizza_types(pizza_type_id),
    size          VARCHAR(5)  NOT NULL,
    price         NUMERIC(6,2) NOT NULL
);

CREATE TABLE orders (
    order_id   INTEGER PRIMARY KEY,
    order_date DATE NOT NULL,
    order_time TIME NOT NULL
);

CREATE TABLE order_details (
    order_details_id INTEGER PRIMARY KEY,
    order_id  INTEGER NOT NULL REFERENCES orders(order_id),
    pizza_id  VARCHAR(50) NOT NULL REFERENCES pizzas(pizza_id),
    quantity  INTEGER NOT NULL CHECK (quantity > 0)
);

CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_details_order ON order_details(order_id);

CREATE TABLE predictions (
    prediction_id   SERIAL PRIMARY KEY,
    prediction_date DATE NOT NULL,
    actual_sales    INTEGER,
    predicted_sales NUMERIC(8,2) NOT NULL,
    model_name      VARCHAR(50) NOT NULL,
    created_at      TIMESTAMP DEFAULT NOW()
);

CREATE TABLE model_runs (
    run_id       SERIAL PRIMARY KEY,
    model_name   VARCHAR(50) NOT NULL,
    mae          NUMERIC(8,2),
    rmse         NUMERIC(8,2),
    r2           NUMERIC(6,3),
    mape         NUMERIC(6,2),
    baseline_mae NUMERIC(8,2),
    train_rows   INTEGER,
    test_rows    INTEGER,
    trained_at   TIMESTAMP DEFAULT NOW()
);