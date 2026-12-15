from decimal import Decimal
from flask import Flask, jsonify, render_template
from sqlalchemy import text
from db import engine
from train_model import train_and_save

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/predictions")
def get_predictions():
    with engine.connect() as conn:
        rows = conn.execute(text("""
            SELECT prediction_date, actual_sales, predicted_sales, model_name
            FROM predictions
            ORDER BY prediction_date
        """)).mappings().all()
    return jsonify([
        {
            "date": str(r["prediction_date"]),
            "actual": r["actual_sales"],
            "predicted": float(r["predicted_sales"]),
            "model": r["model_name"],
        }
        for r in rows
    ])


@app.get("/api/metrics")
def get_metrics():
    with engine.connect() as conn:
        row = conn.execute(text(
            "SELECT * FROM model_runs ORDER BY run_id DESC LIMIT 1"
        )).mappings().first()
    if row is None:
        return jsonify({"error": "No model has been trained yet"}), 404
    return jsonify({k: float(v) if isinstance(v, Decimal) else v for k, v in row.items()})


@app.post("/api/train")
def train():
    metrics = train_and_save()
    return jsonify({"message": "Model retrained", "metrics": metrics}), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)