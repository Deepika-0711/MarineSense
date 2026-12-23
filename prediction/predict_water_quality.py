
import pandas as pd
import numpy as np

from pathlib import Path
from joblib import load

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR /
    "models" /
    "saved_models" /
    "best_model.joblib"
)

REPORT_DIR = BASE_DIR / "reports" / "prediction"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = ["SST", "SSS", "pH_sw", "NTU"]

# ==========================================
# 2. LOAD TRAINED MODEL
# ==========================================

print("\n====================================")
print("MARINE WATER QUALITY PREDICTION")
print("====================================")

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Trained model not found: {MODEL_PATH}"
    )

model = load(MODEL_PATH)

print("\nBest trained ML model loaded successfully.")

# ==========================================
# 3. INPUT VALIDATION
# ==========================================

def get_input(parameter, description):

    while True:

        try:

            value = float(
                input(f"Enter {parameter} ({description}): ")
            )

            if not np.isfinite(value):
                print("Please enter a finite number.")
                continue

            return value

        except ValueError:

            print("Invalid input. Please enter a numeric value.")


# ==========================================
# 4. GET MARINE PARAMETERS
# ==========================================

print("\nEnter Marine Water Quality Parameters")
print("------------------------------------")

sst = get_input(
    "SST",
    "Sea Surface Temperature in degree C"
)

sss = get_input(
    "SSS",
    "Sea Surface Salinity in PSU"
)

ph = get_input(
    "pH_sw",
    "Seawater pH"
)

ntu = get_input(
    "NTU",
    "Turbidity in NTU"
)

# ==========================================
# 5. CREATE INPUT DATAFRAME
# ==========================================

input_data = pd.DataFrame(
    [[sst, sss, ph, ntu]],
    columns=FEATURES
)

print("\nInput Parameters:")
print(input_data.to_string(index=False))

# ==========================================
# 6. PREDICT DISSOLVED OXYGEN
# ==========================================

predicted_doxy = float(
    model.predict(input_data)[0]
)

print("\n====================================")
print("PREDICTION RESULT")
print("====================================")

print(
    f"Predicted Dissolved Oxygen (DOXY): "
    f"{predicted_doxy:.4f}"
)

# ==========================================
# 7. SAVE PREDICTION
# ==========================================

result = input_data.copy()

result["Predicted_DOXY"] = predicted_doxy

result["Prediction_Model"] = "Best Model"

output_file = REPORT_DIR / "water_quality_prediction.csv"

if output_file.exists():

    old_results = pd.read_csv(output_file)

    result = pd.concat(
        [old_results, result],
        ignore_index=True
    )

result.to_csv(
    output_file,
    index=False
)

print("\nPrediction saved successfully.")

print("Report location:", output_file)

print("\n===== PREDICTION COMPLETED =====")
