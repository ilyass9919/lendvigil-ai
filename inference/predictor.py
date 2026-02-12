import joblib
import pandas as pd
import os

# Base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(BASE_DIR, "model", "loan_rf_model.pkl")
THRESHOLD_PATH = os.path.join(BASE_DIR, "model", "decision_threshold.pkl")
FEATURES_PATH = os.path.join(BASE_DIR, "model", "feature_columns.pkl")

# Load artifacts
model = joblib.load(MODEL_PATH)
threshold = joblib.load(THRESHOLD_PATH)
feature_columns = joblib.load(FEATURES_PATH)

# Define fields as they arrive from the Frontend/Test
NUMERIC_FIELDS = [
    "person_age",
    "person_income",
    "person_emp_exp",
    "loan_amnt",
    "loan_percent_income",
    "credit_score",
]

CATEGORICAL_FIELDS = {
    "person_home_ownership": ["RENT", "OWN", "MORTGAGE", "OTHER"],
    "loan_intent": ["EDUCATION", "MEDICAL", "PERSONAL", "VENTURE", "HOMEIMPROVEMENT", "DEBTCONSOLIDATION"],
    "previous_loan_defaults_on_file": ["Yes", "No"] # Move this to Categorical
}

def validate_input(data: dict):
    errors = []
    for field in NUMERIC_FIELDS:
        if field not in data:
            errors.append(f"Missing field: {field}")
        elif not isinstance(data[field], (int, float)):
            errors.append(f"Invalid type for field: {field}")

    for field, allowed in CATEGORICAL_FIELDS.items():
        if field not in data:
            errors.append(f"Missing field: {field}")
        elif data[field] not in allowed:
            errors.append(f"Invalid value for {field}")
    return errors

def preprocess_input(data: dict) -> pd.DataFrame:
    df = pd.DataFrame([data])

    # Map Yes/No to 1/0 before encoding
    df['previous_loan_defaults_on_file'] = df['previous_loan_defaults_on_file'].map({'Yes': 1, 'No': 0})

    # Encode only the string categories
    df = pd.get_dummies(
        df,
        columns=["person_home_ownership", "loan_intent"],
        drop_first=True
    )

    # Align columns with training data
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0

    return df[feature_columns]


def predict_loan_default(data: dict):
    errors = validate_input(data)
    if errors:
        return {"errors": errors}

    X = preprocess_input(data)

    # Get the raw probability (0 to 1)
    proba = model.predict_proba(X)[0][1]
    
    # Use the saved threshold
    decision = "Approved" if proba >= threshold else "Rejected"

    # DEBUG
    print(f"DEBUG: Probability: {proba:.3f} | Threshold: {threshold} | Decision: {decision}")

    return {
        "default_probability": round(float(proba), 3),
        "loan_decision": decision,
        "threshold_used": threshold
    }








