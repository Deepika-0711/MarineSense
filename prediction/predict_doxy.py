
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from datetime import datetime, timezone

# =====================================
# PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_FILE = (
    BASE_DIR / "models" / "saved_models" / "best_model.joblib"
)

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = REPORT_DIR / "doxy_predictions.csv"

FEATURES = ["SST", "SSS", "pH_sw", "NTU"]

# =====================================
# LOAD MODEL
# =====================================

print("\n====================================")
print(" MARINE WATER QUALITY ANALYSIS")
print("       DOXY PREDICTION")
print("====================================")

if not MODEL_FILE.exists():
    raise FileNotFoundError(
        "Trained model not found. Run train_models.py first."
    )

model = joblib.load(MODEL_FILE)

print("\nSVR model loaded successfully.")

# =====================================
# GET USER INPUT
# =====================================

print("\nEnter Water Quality Measurements")

measurements = {}

for feature in FEATURES:

    while True:

        try:
            value = float(
                input(f"Enter {feature}: ")
            )

            if not np.isfinite(value):
                print("Enter a valid finite number.")
                continue

            measurements[feature] = value
            break

        except ValueError:
            print("Invalid input. Please enter a number.")

# =====================================
# PREPARE INPUT
# =====================================

input_df = pd.DataFrame(
    [measurements],
    columns=FEATURES
)

# =====================================
# PREDICT DOXY
# =====================================

predicted_doxy = float(
    model.predict(input_df)[0]
)

# =====================================
# DISPLAY RESULT
# =====================================

print("\n====================================")
print("       PREDICTION RESULT")
print("====================================")

print(f"SST       : {measurements['SST']}")
print(f"SSS       : {measurements['SSS']}")
print(f"pH_sw     : {measurements['pH_sw']}")
print(f"NTU       : {measurements['NTU']}")

print("------------------------------------")

print(f"Predicted DOXY: {predicted_doxy:.4f}")

print("------------------------------------")

print("Model used: Support Vector Regression")
print("Dataset: Synthetic testing dataset")

print(
    "Warning: Experimental prediction only. "
    "Not validated for real marine conditions."
)

# =====================================
# SAVE PREDICTION
# =====================================

result = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "SST": measurements["SST"],
    "SSS": measurements["SSS"],
    "pH_sw": measurements["pH_sw"],
    "NTU": measurements["NTU"],
    "Predicted_DOXY": predicted_doxy,
    "Model": "SVR",
    "Dataset_Type": "Synthetic testing"
}

result_df = pd.DataFrame([result])

result_df.to_csv(
    OUTPUT_FILE,
    mode="a",
    header=not OUTPUT_FILE.exists(),
    index=False
)

print("\nPrediction saved successfully!")
print("Saved location:", OUTPUT_FILE)

print("\n===== PREDICTION COMPLETED =====")
