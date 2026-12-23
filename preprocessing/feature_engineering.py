
import pandas as pd
import numpy as np
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "cleaned_marine_water_quality.csv"
OUTPUT_FILE = BASE_DIR / "data" / "ml_ready_features.csv"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(INPUT_FILE)

print("\n===== FEATURE ENGINEERING STARTED =====")

# Define features
features = ["SST", "SSS", "pH_sw", "DOXY", "NTU"]

# 1. Dataset information
print("\n1. DATASET INFORMATION")
print("Shape:", df.shape)
print("\nData Types:")
print(df.dtypes)

# 2. Missing value check
print("\n2. MISSING VALUE CHECK")
print(df[features].isnull().sum())

# 3. Duplicate check
print("\n3. DUPLICATE CHECK")
print("Duplicate rows:", df.duplicated().sum())

# 4. Numeric conversion and validation
for col in features:
    df[col] = pd.to_numeric(df[col], errors="coerce")

if df[features].isnull().any().any():
    raise ValueError("Missing or invalid numeric values detected.")

if not np.isfinite(df[features].to_numpy()).all():
    raise ValueError("Infinite values detected.")

# 5. Outlier inspection using IQR
print("\n4. OUTLIER INSPECTION")

outlier_report = {}

for col in features:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)

    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = ((df[col] < lower) | (df[col] > upper)).sum()

    outlier_report[col] = {
        "Lower Bound": lower,
        "Upper Bound": upper,
        "Possible Outliers": int(outliers)
    }

    print(f"{col}: {outliers} possible outliers")

# Do not automatically remove outliers.
# They need scientific verification.

# 6. Prepare ML input features
print("\n5. PREPARING ML FEATURES")

X = df[features].copy()

print("Feature columns:", list(X.columns))
print("Feature matrix shape:", X.shape)

# 7. Save prepared dataset
X.to_csv(OUTPUT_FILE, index=False)

# 8. Save inspection report
report_file = REPORT_DIR / "feature_engineering_report.txt"

with open(report_file, "w") as file:
    file.write("FEATURE ENGINEERING REPORT\n")
    file.write("==========================\n\n")

    file.write(f"Dataset shape: {df.shape}\n")
    file.write(f"Feature matrix shape: {X.shape}\n")

    file.write("\nFeatures:\n")
    for feature in features:
        file.write(f"- {feature}\n")

    file.write("\nOutlier Inspection:\n")

    for col, values in outlier_report.items():
        file.write(f"\n{col}\n")
        for key, value in values.items():
            file.write(f"{key}: {value}\n")

    file.write("\nNote: Outliers were inspected but not removed.\n")
    file.write("No target variable has been created.\n")

print("\n===== FEATURE ENGINEERING COMPLETED =====")
print("Prepared dataset saved:", OUTPUT_FILE)
print("Report saved:", report_file)
