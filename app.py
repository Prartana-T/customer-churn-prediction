from flask import (
    Flask, request, jsonify, send_file,
    render_template, redirect, url_for
)
from services.graphs import generate_all_graphs
import pandas as pd
import os
import joblib
from time import time
import random

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
GRAPH_FOLDER = "static/graphs"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(GRAPH_FOLDER, exist_ok=True)

# Load trained model
model = joblib.load("model/churn_model.pkl")

# =========================
# Home Route
# =========================
@app.route("/")
def home():
    return "Customer Churn Prediction Backend Running"

# =========================
# Upload CSV & Predict
# =========================
@app.route("/upload", methods=["POST"])
def upload_csv():
    try:
        file = request.files["file"]
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        df = pd.read_csv(filepath)

        # Encode categorical column
        df["plan_type"] = df["plan_type"].map({
            "Basic": 0,
            "Standard": 1,
            "Premium": 2
        })

        features = [
            "plan_type",
            "monthly_fee",
            "avg_weekly_usage_hours",
            "support_tickets",
            "payment_failures",
            "tenure_months",
            "last_login_days_ago"
        ]

        X = df[features]

        # =========================
        # Prediction
        # =========================
        df["churn_risk"] = model.predict_proba(X)[:, 1]
        df["churn_prediction"] = df["churn_risk"].apply(
            lambda x: "Yes" if x >= 0.5 else "No"
        )

        # =========================
        # 🔥 REALISTIC CHURN REASON LOGIC
        # =========================
        def get_churn_reason(row):
            reasons = []

            if row["monthly_fee"] > 800 and row["avg_weekly_usage_hours"] < 4:
                reasons.append("High cost with low usage")

            if row["support_tickets"] >= 3:
                reasons.append("Frequent support issues")

            if row["payment_failures"] >= 2:
                reasons.append("Payment failures")

            if row["last_login_days_ago"] > 35:
                reasons.append("Low engagement")

            if row["tenure_months"] < 6:
                reasons.append("New customer instability")

            if reasons:
                return random.choice(reasons)

            return "General churn risk"

        df["churn_reason"] = df.apply(get_churn_reason, axis=1)

        # =========================
        # TOP 10% HIGH‑RISK
        # =========================
        top_n = max(1, int(len(df) * 0.10))

        top_risk_df = (
            df.sort_values("churn_risk", ascending=False)
              .head(top_n)
        )

        top_risk_df.to_csv(
            "uploads/top_10_percent_risk.csv",
            index=False
        )

        # =========================
        # Generate graphs
        # =========================
        generate_all_graphs(df)

        # Save full results
        df.to_csv("uploads/results.csv", index=False)

        return redirect(url_for("dashboard"))

    except Exception as e:
        return f"Upload error: {e}"

# =========================
# Results API
# =========================
@app.route("/results", methods=["GET"])
def get_results():
    path = "uploads/results.csv"
    if not os.path.exists(path):
        return jsonify([])
    df = pd.read_csv(path)
    return jsonify(df.to_dict(orient="records"))

# =========================
# Top 10% API
# =========================
@app.route("/top-risk", methods=["GET"])
def top_risk():
    path = "uploads/top_10_percent_risk.csv"
    if not os.path.exists(path):
        return jsonify([])
    df = pd.read_csv(path)
    return jsonify(df.to_dict(orient="records"))

# =========================
# Download Full Results
# =========================
@app.route("/download")
def download_results():
    return send_file("uploads/results.csv", as_attachment=True)

# =========================
# Download Top 10%
# =========================
@app.route("/download-top-risk")
def download_top_risk():
    return send_file(
        "uploads/top_10_percent_risk.csv",
        as_attachment=True
    )

# =========================
# Dashboard Page
# =========================
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", time=time())

# =========================
# Run App
# =========================
if __name__ == "__main__":
    app.run(debug=True)
