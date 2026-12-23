
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest

# =====================================
# 1. PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" /
    "cleaned_marine_water_quality.csv"
)

REPORT_DIR = BASE_DIR / "reports"

MODEL_DIR = (
    BASE_DIR / "models" / "saved_models"
)

REPORT_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# =====================================
# 2. LOAD DATASET
# =====================================

print("\n===== ANOMALY DETECTION STARTED =====")

df = pd.read_csv(INPUT_FILE)

features = ["SST", "SSS", "pH_sw", "DOXY", "NTU"]

X = df[features].copy()

if X.isnull().any().any():
    raise ValueError("Missing values detected.")

if not np.isfinite(X.to_numpy(dtype=float)).all():
    raise ValueError("Invalid or infinite values detected.")

print("\nDataset shape:", df.shape)
print("Selected features:", features)

# =====================================
# 3. BUILD ISOLATION FOREST
# =====================================

detector = Pipeline([
    ("scaler", StandardScaler()),
    ("isolation_forest", IsolationForest(
        n_estimators=200,
        contamination="auto",
        random_state=42
    ))
])

# =====================================
# 4. TRAIN ANOMALY DETECTOR
# =====================================

detector.fit(X)

# 1 = Normal
# -1 = Potential anomaly

predictions = detector.predict(X)

# Higher score generally means more normal
scores = detector.decision_function(X)

# =====================================
# 5. STORE RESULTS
# =====================================

results = df.copy()

results["Anomaly_Status"] = [
    "Normal" if value == 1 else "Potential Anomaly"
    for value in predictions
]

results["Anomaly_Score"] = scores

anomaly_count = int(np.sum(predictions == -1))
normal_count = int(np.sum(predictions == 1))

OUTPUT_FILE = REPORT_DIR / "anomaly_results.csv"

results.to_csv(OUTPUT_FILE, index=False)

# =====================================
# 6. SAVE MODEL
# =====================================

MODEL_FILE = MODEL_DIR / "isolation_forest.joblib"

joblib.dump(detector, MODEL_FILE)

# =====================================
# 7. GENERATE VISUALIZATION
# =====================================

times = pd.to_datetime(
    results["time"],
    utc=True
)

anomaly_mask = predictions == -1

fig, axes = plt.subplots(
    5, 1,
    figsize=(13, 15),
    sharex=True
)

for i, feature in enumerate(features):

    axes[i].plot(
        times,
        results[feature],
        marker="o",
        label="Measurements"
    )

    if anomaly_mask.any():

        axes[i].scatter(
            times[anomaly_mask],
            results.loc[anomaly_mask, feature],
            color="red",
            marker="x",
            s=90,
            label="Potential Anomaly",
            zorder=3
        )

    axes[i].set_title(
        f"{feature} - Anomaly Analysis"
    )

    axes[i].set_ylabel(feature)
    axes[i].grid(alpha=0.3)
    axes[i].legend()

axes[-1].set_xlabel("Time")

plt.suptitle(
    "Marine Water Quality - Anomaly Detection",
    fontsize=15
)

plt.tight_layout()

GRAPH_FILE = REPORT_DIR / "anomaly_detection.png"

plt.savefig(
    GRAPH_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# =====================================
# 8. GENERATE SUMMARY REPORT
# =====================================

REPORT_FILE = REPORT_DIR / "anomaly_summary.txt"

with open(REPORT_FILE, "w") as file:

    file.write("MARINE WATER QUALITY ANOMALY REPORT\n")
    file.write("===================================\n\n")

    file.write(f"Total records: {len(results)}\n")
    file.write(f"Normal records: {normal_count}\n")
    file.write(f"Potential anomalies: {anomaly_count}\n")

    file.write("\nFeatures analysed:\n")

    for feature in features:
        file.write(f"- {feature}\n")

    file.write("\nAlgorithm: Isolation Forest\n")
    file.write("Scaling: StandardScaler\n")
    file.write("Contamination: auto\n")

    file.write(
        "\nNote: Results are experimental and based "
        "on synthetic testing data.\n"
    )

    file.write(
        "Potential anomalies require further "
        "scientific verification.\n"
    )

# =====================================
# 9. DISPLAY RESULTS
# =====================================

print("\n===== ANOMALY DETECTION RESULTS =====")

print("Total records:", len(results))
print("Normal records:", normal_count)
print("Potential anomalies:", anomaly_count)

print("\nAnomaly status:")
print(results["Anomaly_Status"].value_counts())

print("\nGenerated files:")
print("1. anomaly_results.csv")
print("2. anomaly_detection.png")
print("3. anomaly_summary.txt")
print("4. isolation_forest.joblib")

print("\n===== ANOMALY DETECTION COMPLETED =====")
