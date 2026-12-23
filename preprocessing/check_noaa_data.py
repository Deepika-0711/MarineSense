import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

file_path = BASE_DIR / "data" / "noaa_marine_water_quality.csv.csv"

df = pd.read_csv(file_path)

print("\nDATASET SHAPE:")
print(df.shape)

print("\nCOLUMN NAMES:")
print(df.columns.tolist())

print("\nMISSING VALUES:")
print(df.isnull().sum())

print("\nVALID TEMPERATURE RECORDS:")
print(df["SST"].notna().sum())

print("\nVALID SALINITY RECORDS:")
print(df["SSS"].notna().sum())

print("\nTEMPERATURE RANGE:")
print(df["SST"].describe())

print("\nSALINITY RANGE:")
print(df["SSS"].describe())

print("\nFIRST 15 VALID RECORDS:")
print(df.dropna(subset=["SST", "SSS"]).head(15))