import pandas as pd
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Input and output paths
INPUT_FILE = BASE_DIR / "data" / "sample_data.csv.csv"
OUTPUT_FILE = BASE_DIR / "data" / "cleaned_marine_water_quality.csv"

# Read dataset
df = pd.read_csv(INPUT_FILE)

print("Original Dataset Shape:", df.shape)

# Convert time column
df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")

# Convert measurement columns to numeric
columns = ["SST", "SSS", "pH_sw", "DOXY", "NTU"]

for col in columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove invalid timestamps and duplicate records
df = df.dropna(subset=["time"])
df = df.drop_duplicates(subset=["time"])

# Handle missing values
df[columns] = df[columns].interpolate(
    method="linear",
    limit_direction="both"
)

df = df.dropna(subset=columns)

# Sort records by time
df = df.sort_values("time").reset_index(drop=True)

# Save cleaned dataset
df.to_csv(OUTPUT_FILE, index=False)

print("\nPREPROCESSING COMPLETED")
print("Final Dataset Shape:", df.shape)
print("\nMissing Values:")
print(df.isnull().sum())
print("\nCleaned Dataset Preview:")
print(df.head(10).to_string(index=False))
print("\nSaved File:", OUTPUT_FILE)