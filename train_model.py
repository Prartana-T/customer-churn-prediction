import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import joblib

# Load training dataset
df = pd.read_csv("training_data.csv")

# Drop unnecessary columns if present
df = df.drop(columns=["user_id", "signup_date"], errors="ignore")

# Encode categorical column
df["plan_type"] = LabelEncoder().fit_transform(df["plan_type"])

# Encode target variable
df["churn"] = df["churn"].map({"Yes": 1, "No": 0})

# Split features and target
X = df.drop("churn", axis=1)
y = df["churn"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ML pipeline
pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression())
])

# Train model
pipeline.fit(X_train, y_train)

# Save trained model
joblib.dump(pipeline, "model/churn_model.pkl")

print("✅ Model trained and saved as churn_model.pkl")
