import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import os

GRAPH_FOLDER = "static/graphs"

def clear_old_graphs():
    for file in os.listdir(GRAPH_FOLDER):
        if file.endswith(".png"):
            os.remove(os.path.join(GRAPH_FOLDER, file))

def generate_all_graphs(df):
    os.makedirs(GRAPH_FOLDER, exist_ok=True)

    # 🔥 DELETE OLD GRAPHS FIRST
    clear_old_graphs()

    # 1️⃣ Churn Distribution
    plt.figure()
    df["churn_prediction"].value_counts().plot(kind="bar")
    plt.title("Churn Distribution")
    plt.tight_layout()
    plt.savefig(f"{GRAPH_FOLDER}/churn_distribution.png")
    plt.close()

    # 2️⃣ Plan vs Churn
    plt.figure()
    df.groupby("plan_type")["churn_risk"].mean().plot(kind="bar")
    plt.title("Plan vs Churn Risk")
    plt.tight_layout()
    plt.savefig(f"{GRAPH_FOLDER}/plan_vs_churn.png")
    plt.close()

    # 3️⃣ Usage vs Churn
    plt.figure()
    df.groupby("churn_prediction")["avg_weekly_usage_hours"].mean().plot(kind="bar")
    plt.title("Usage vs Churn Risk")
    plt.tight_layout()
    plt.savefig(f"{GRAPH_FOLDER}/usage_vs_churn.png")
    plt.close()
