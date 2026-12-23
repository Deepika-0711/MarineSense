
import pandas as pd
import numpy as np
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "cleaned_marine_water_quality.csv"

DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

DATA_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)

print("\n===== ML DATASET PREPARATION =====")

# 1. Load dataset
df = pd.read_csv(INPUT_FILE)

# 2. Define input features and target
features = ["SST", "SSS", "pH_sw", "NTU"]
target = "DOXY"

required_columns = ["time"] + features + [target]

# 3. Validate columns
if not all(col in df.columns for col in required_columns):
    raise ValueError("Required columns are missing.")

df = df[required_columns].copy()

# 4. Convert numeric columns
for col in features + [target]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["time"] = pd.to_datetime(df["time"], errors="coerce", utc=True)

# 5. Validate missing and invalid values
if df.isnull().any().any():
    raise ValueError("Missing or invalid values detected.")

if not np.isfinite(df[features + [target]].to_numpy()).all():
    raise ValueError("Infinite values detected.")

# 6. Arrange records chronologically
df = df.sort_values("time").reset_index(drop=True)

# 7. Check dataset size
if len(df) < 10:
    raise ValueError("Insufficient records for pipeline testing.")

# 8. Separate training and testing data chronologically
split_index = int(len(df) * 0.80)

train_data = df.iloc[:split_index].copy()
test_data = df.iloc[split_index:].copy()

# 9. Save prepared datasets
full_file = DATA_DIR / "ml_dataset.csv"
train_file = DATA_DIR / "train_data.csv"
test_file = DATA_DIR / "test_data.csv"

df.to_csv(full_file, index=False)
train_data.to_csv(train_file, index=False)
test_data.to_csv(test_file, index=False)

# 10. Generate preparation report
report_file = REPORT_DIR / "ml_dataset_report.txt"

with open(report_file, "w") as file:
    file.write("MACHINE LEARNING DATASET REPORT\n")
    file.write("===============================\n\n")

    file.write(f"Total records: {len(df)}\n")
    file.write(f"Training records: {len(train_data)}\n")
    file.write(f"Testing records: {len(test_data)}\n")

    file.write(f"\nInput features: {features}\n")
    file.write(f"Prediction target: {target}\n")

    file.write("\nTraining and testing split: 80:20\n")
    file.write("Split method: Chronological\n")

    file.write("\nNOTE: Dataset is synthetic and intended")
    file.write(" for implementation testing only.\n")

print("\n===== DATASET PREPARATION COMPLETED =====")

print("Total records:", len(df))
print("Training records:", len(train_data))
print("Testing records:", len(test_data))

print("\nInput features:", features)
print("Prediction target:", target)

print("\nGenerated files:")
print("1. ml_dataset.csv")
print("2. train_data.csv")
print("3. test_data.csv")
print("4. ml_dataset_report.txt")
