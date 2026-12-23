
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "cleaned_marine_water_quality.csv"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load cleaned dataset
df = pd.read_csv(INPUT_FILE)
df["time"] = pd.to_datetime(df["time"])

parameters = ["SST", "SSS", "pH_sw", "DOXY", "NTU"]

# 1. Descriptive statistics
print("\n===== DESCRIPTIVE STATISTICS =====")

statistics = df[parameters].describe()
print(statistics)

statistics.to_csv(REPORT_DIR / "descriptive_statistics.csv")

# 2. Missing values chart
missing = df[parameters].isnull().sum()

plt.figure(figsize=(8, 5))
missing.plot(kind="bar")
plt.title("Missing Values in Water Quality Parameters")
plt.xlabel("Parameters")
plt.ylabel("Number of Missing Values")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(REPORT_DIR / "missing_values.png")
plt.close()

# 3. Parameter distribution histograms
df[parameters].hist(figsize=(12, 9), bins=10, edgecolor="black")

plt.suptitle("Distribution of Marine Water Quality Parameters")
plt.tight_layout()
plt.savefig(REPORT_DIR / "parameter_distributions.png")
plt.close()

# 4. Correlation heatmap
correlation = df[parameters].corr()

plt.figure(figsize=(8, 6))
plt.imshow(correlation, cmap="coolwarm", vmin=-1, vmax=1)

plt.colorbar(label="Correlation")

plt.xticks(range(len(parameters)), parameters)
plt.yticks(range(len(parameters)), parameters)

for i in range(len(parameters)):
    for j in range(len(parameters)):
        plt.text(j, i, f"{correlation.iloc[i, j]:.2f}",
                 ha="center", va="center")

plt.title("Correlation Heatmap")
plt.tight_layout()
plt.savefig(REPORT_DIR / "correlation_heatmap.png")
plt.close()

# 5. Time-series analysis
fig, axes = plt.subplots(5, 1, figsize=(12, 15))

for i, parameter in enumerate(parameters):
    axes[i].plot(df["time"], df[parameter], marker="o")
    axes[i].set_title(f"{parameter} Over Time")
    axes[i].set_xlabel("Time")
    axes[i].set_ylabel(parameter)
    axes[i].grid(True)

plt.tight_layout()
plt.savefig(REPORT_DIR / "time_series_analysis.png")
plt.close()

print("\n===== EDA COMPLETED SUCCESSFULLY =====")
print("All graphs and statistics saved in reports folder.")

print("\nGenerated Files:")
print("1. descriptive_statistics.csv")
print("2. missing_values.png")
print("3. parameter_distributions.png")
print("4. correlation_heatmap.png")
print("5. time_series_analysis.png")
