
import pandas as pd
import numpy as np
import shap
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from pathlib import Path
from joblib import load

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "train_data.csv"

MODEL_PATH = (
    BASE_DIR /
    "models" /
    "saved_models" /
    "best_model.joblib"
)

REPORT_DIR = BASE_DIR / "reports" / "explainable_ai"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = ["SST", "SSS", "pH_sw", "NTU"]

# ==========================================
# 2. LOAD MODEL AND DATA
# ==========================================

print("\n========================================")
print("MARINE WATER QUALITY - EXPLAINABLE AI")
print("========================================")

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

model = load(MODEL_PATH)
df = pd.read_csv(DATA_PATH)

X = df[FEATURES].dropna()

if X.empty:
    raise ValueError("No valid feature records found.")

print("\nModel loaded successfully.")
print("Dataset shape:", X.shape)

# ==========================================
# 3. PREPARE SHAP DATA
# ==========================================

background = X.sample(
    n=min(10, len(X)),
    random_state=42
)

X_explain = X.sample(
    n=min(20, len(X)),
    random_state=21
)

# ==========================================
# 4. PREDICTION FUNCTION
# ==========================================

# Pass a normal function to SHAP.
# This avoids the Pipeline feature_names_in_
# compatibility error.

def predict_function(data):

    input_df = pd.DataFrame(
        data,
        columns=FEATURES
    )

    return model.predict(input_df)


# ==========================================
# 5. CALCULATE SHAP VALUES
# ==========================================

print("\nCalculating SHAP values...")

explainer = shap.KernelExplainer(
    predict_function,
    background.to_numpy()
)

shap_values = explainer.shap_values(
    X_explain.to_numpy(),
    nsamples=100
)

shap_values = np.asarray(shap_values)

# Handle different SHAP output shapes.
if shap_values.ndim == 3:
    shap_values = shap_values[..., 0]

if shap_values.shape != (len(X_explain), len(FEATURES)):
    raise ValueError(
        f"Unexpected SHAP shape: {shap_values.shape}"
    )

print("SHAP calculation completed.")

# ==========================================
# 6. FEATURE IMPORTANCE
# ==========================================

importance = np.abs(shap_values).mean(axis=0)

importance_df = pd.DataFrame({
    "Parameter": FEATURES,
    "Mean_Absolute_SHAP": importance
})

importance_df = importance_df.sort_values(
    by="Mean_Absolute_SHAP",
    ascending=False
)

importance_file = (
    REPORT_DIR / "shap_feature_importance.csv"
)

importance_df.to_csv(
    importance_file,
    index=False
)

print("\n===== SHAP FEATURE IMPORTANCE =====")
print(importance_df.to_string(index=False))

# ==========================================
# 7. FEATURE IMPORTANCE GRAPH
# ==========================================

plt.figure(figsize=(9, 5))

plt.barh(
    importance_df["Parameter"],
    importance_df["Mean_Absolute_SHAP"]
)

plt.xlabel("Mean Absolute SHAP Value")
plt.ylabel("Input Parameter")

plt.title(
    "SHAP Feature Importance - DOXY Prediction"
)

plt.gca().invert_yaxis()

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "shap_feature_importance.png",
    dpi=300
)

plt.close()

# ==========================================
# 8. SHAP SUMMARY GRAPH
# ==========================================

shap.summary_plot(
    shap_values,
    X_explain,
    show=False
)

plt.title("SHAP Summary - DOXY Prediction")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "shap_summary.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 9. INDIVIDUAL EXPLANATIONS
# ==========================================

explanation_df = pd.DataFrame(
    shap_values,
    columns=FEATURES
)

explanation_df.insert(
    0,
    "Observation_Index",
    X_explain.index.to_numpy()
)

explanation_df.to_csv(
    REPORT_DIR / "individual_shap_explanations.csv",
    index=False
)

# ==========================================
# 10. SAVE EXPLANATION SUMMARY
# ==========================================

summary = pd.DataFrame({
    "Parameter": FEATURES,
    "Mean_SHAP": shap_values.mean(axis=0),
    "Mean_Absolute_SHAP": np.abs(shap_values).mean(axis=0)
})

summary.to_csv(
    REPORT_DIR / "shap_summary_values.csv",
    index=False
)

# ==========================================
# 11. FINAL STATUS
# ==========================================

print("\n===== EXPLAINABLE AI COMPLETED =====")

print("\nGenerated reports:")

print("1. shap_feature_importance.csv")
print("2. shap_feature_importance.png")
print("3. shap_summary.png")
print("4. individual_shap_explanations.csv")
print("5. shap_summary_values.csv")

print("\nReports saved in:")
print(REPORT_DIR)

print("\nNOTE:")
print("SHAP explains model behaviour.")
print("It does not establish environmental causation.")

print("\n===== XAI MODULE COMPLETED =====")
