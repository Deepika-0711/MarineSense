import pandas as pd

file_path = "data/sample_data.csv.csv"

df = pd.read_csv(file_path)

print("\nDATASET INFORMATION")
print(df.info())

print("\nCOLUMN NAMES")
print(df.columns.tolist())

print("\nNON-MISSING VALUES")
print(df.notna().sum())

print("\nMISSING VALUES")
print(df.isna().sum())

print("\nFIRST 20 RAW ROWS")
print(df.head(20).to_string())