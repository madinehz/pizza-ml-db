# Pizza Sales Forecasting: Database & Machine Learning Integration

A data pipeline that reads one year of pizza restaurant sales from **PostgreSQL**, trains a **Random Forest** model to forecast daily sales, and writes the predictions back to the database. Results are served through a **Flask** API and shown on a web dashboard. The whole system runs with **Docker Compose**.

## Architecture

```
PostgreSQL  ──SQL query──▶  ML model (scikit-learn)  ──predictions──▶  PostgreSQL
                                                                           │
Browser  ◀──HTML / JSON──  Flask API  ◀────────────────────────────────────┘
```

## Tech Stack

- **Database:** PostgreSQL 16
- **Backend:** Python, Flask, SQLAlchemy
- **Machine Learning:** scikit-learn (RandomForestRegressor), pandas
- **Frontend:** HTML, JavaScript, Chart.js
- **DevOps:** Docker, Docker Compose

## Database Schema

| Table | Description |
|---|---|
| `pizza_types` | Pizza name, category and ingredients |
| `pizzas` | Each pizza type in each size, with price |
| `orders` | Order date and time |
| `order_details` | Pizzas and quantities in each order |
| `predictions` | Model output: actual vs. predicted daily sales |
| `model_runs` | Metrics of every training run |

Relationships: `pizza_types` 1–N `pizzas`, `orders` 1–N `order_details`, `pizzas` 1–N `order_details`.

## Model

- **Target:** total pizzas sold per day
- **Features:** day of week, weekend flag, previous day's sales, sales on the same day last week
- **Split:** first 80% of days for training, last 20% for testing (chronological, no shuffling)

| Metric | Value |
|---|---|
| MAE | 18.74 |
| RMSE | 27.79 |
| R² | 0.214 |
| Error rate (MAPE) | 14.25% |
| Baseline MAE (always predict the mean) | 21.70 |

## Run with Docker

```bash
git clone https://github.com/madinehz/pizza-ml-db.git
cd pizza-ml-db
docker compose up --build
```

Then open http://localhost:5000

On first start, Docker creates the tables from `schema.sql`, loads the CSV data into PostgreSQL, trains the model and starts the web app.

## Run Locally (without Docker)

1. Create a PostgreSQL database called `pizza_db` and run `schema.sql`.
2. Copy `.env.example` to `.env` and set your database password.
3. Install dependencies and run:

```bash
pip install -r requirements.txt
python load_data.py
python train_model.py
python app.py
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/api/predictions` | Actual vs. predicted sales |
| GET | `/api/metrics` | Metrics of the latest training run |
| POST | `/api/train` | Retrain the model and save new results |

## Dataset

[Pizza Place Sales](https://www.kaggle.com/datasets/mysarahmadbhat/pizza-place-sales): a year of sales (2015) from a fictitious pizza place, originally published by Maven Analytics.