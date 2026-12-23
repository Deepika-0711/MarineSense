import pandas as pd
from pathlib import Path

project_path = Path(__file__).resolve().parent.parent

file_path = project_path / "data" / "Cleaned_marine_water_quality.csv"

df = pd.read_csv(file_path)

# Match column names regardless of spaces and underscores
column_map = {
    "".join(ch for ch in str(col).lower() if ch.isalnum()): col
    for col in df.columns
}

required_features = {
    "ph": "pH",
    "temperature": "Temperature",
    "dissolvedoxygen": "Dissolved Oxygen",
    "salinity": "Salinity",
    "turbidity": "Turbidity"
}

missing = [
    name for key, name in required_features.items()
    if key not in column_map
]

if missing:
    print("Missing columns:", missing)
    print("Available columns:", df.columns.tolist())
    raise ValueError("Check dataset column names.")

# Select features
X = df[
    [column_map[key] for key in required_features]
].copy()

X.columns = list(required_features.values())

# Convert to numeric
X = X.apply(pd.to_numeric, errors="coerce")

print("\nSELECTED FEATURES:")
print(X.head())

print("\nMISSING VALUES:")
print(X.isnull().sum())

print("\nDATASET SIZE:")
print(X.shape)

# Save features
output_path = project_path / "data" / "marine_features.csv"
X.to_csv(output_path, index=False)

print("\nFEATURE PREPARATION COMPLETED!")