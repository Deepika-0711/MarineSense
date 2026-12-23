
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path
from joblib import dump

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.dummy import DummyRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# =====================================
# 1. PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"
MODEL_DIR = BASE_DIR / "models" / "saved_models"

REPORT_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

TRAIN_FILE = DATA_DIR / "train_data.csv"
TEST_FILE = DATA_DIR / "test_data.csv"

# =====================================
# 2. LOAD DATA
# =====================================

print("\n===== ML MODEL DEVELOPMENT =====")

train_df = pd.read_csv(TRAIN_FILE)
test_df = pd.read_csv(TEST_FILE)

features = ["SST", "SSS", "pH_sw", "NTU"]
target = "DOXY"

X_train = train_df[features]
y_train = train_df[target]

X_test = test_df[features]
y_test = test_df[target]

print("\nTraining shape:", X_train.shape)
print("Testing shape:", X_test.shape)

# =====================================
# 3. DEFINE MODELS
# =====================================

models = {

    "Random Forest": Pipeline([
        ("model", RandomForestRegressor(
            n_estimators=200,
            max_depth=3,
            min_samples_leaf=2,
            random_state=42
        ))
    ]),

    "Gradient Boosting": Pipeline([
        ("model", GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.05,
            max_depth=2,
            random_state=42
        ))
    ]),

    "SVR": Pipeline([
        ("scaler", StandardScaler()),
        ("model", SVR(
            kernel="rbf",
            C=10,
            epsilon=0.1
        ))
    ])
}

# =====================================
# 4. TRAIN AND EVALUATE
# =====================================

results = []
predictions = pd.DataFrame()

predictions["Actual_DOXY"] = y_test.to_numpy()

for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)

    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    r2 = r2_score(y_test, y_pred)

    results.append({
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    })

    predictions[name] = y_pred

    # Save trained model
    filename = name.lower().replace(" ", "_") + ".joblib"

    dump(model, MODEL_DIR / filename)

    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2:", round(r2, 4))

# =====================================
# 5. BASELINE COMPARISON
# =====================================

baseline = DummyRegressor(strategy="mean")

baseline.fit(X_train, y_train)

baseline_pred = baseline.predict(X_test)

baseline_mae = mean_absolute_error(y_test, baseline_pred)

baseline_rmse = np.sqrt(
    mean_squared_error(y_test, baseline_pred)
)

baseline_r2 = r2_score(y_test, baseline_pred)

results.append({
    "Model": "Mean Baseline",
    "MAE": baseline_mae,
    "RMSE": baseline_rmse,
    "R2": baseline_r2
})

predictions["Mean_Baseline"] = baseline_pred

# =====================================
# 6. SAVE RESULTS
# =====================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="MAE"
).reset_index(drop=True)

results_df.to_csv(
    REPORT_DIR / "model_comparison.csv",
    index=False
)

predictions.to_csv(
    REPORT_DIR / "model_predictions.csv",
    index=False
)

# =====================================
# 7. SELECT BEST ML CANDIDATE
# =====================================

ml_results = results_df[
    results_df["Model"] != "Mean Baseline"
]

best_model_name = ml_results.iloc[0]["Model"]

best_model = models[best_model_name]

dump(
    best_model,
    MODEL_DIR / "best_model.joblib"
)

print("\n===== MODEL COMPARISON =====")
print(results_df.to_string(index=False))

print("\nBest ML candidate:", best_model_name)

# =====================================
# 8. MODEL COMPARISON GRAPH
# =====================================

plt.figure(figsize=(10, 6))

plt.bar(
    results_df["Model"],
    results_df["MAE"]
)

plt.title("ML Model Comparison - MAE")
plt.xlabel("Machine Learning Models")
plt.ylabel("Mean Absolute Error")
plt.xticks(rotation=15)
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "model_comparison.png",
    dpi=300
)

plt.close()

# =====================================
# 9. ACTUAL VS PREDICTED GRAPH
# =====================================

plt.figure(figsize=(10, 6))

plt.plot(
    predictions["Actual_DOXY"].values,
    marker="o",
    label="Actual DOXY"
)

for name in models:
    plt.plot(
        predictions[name].values,
        marker="x",
        label=name
    )

plt.title("Actual vs Predicted Dissolved Oxygen")
plt.xlabel("Test Record")
plt.ylabel("DOXY")
plt.legend()
plt.grid(alpha=0.3)

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "actual_vs_predicted.png",
    dpi=300
)

plt.close()

# =====================================
# 10. FINAL STATUS
# =====================================

print("\n===== ML DEVELOPMENT COMPLETED =====")

print("Model files saved in:", MODEL_DIR)

print("\nGenerated reports:")
print("1. model_comparison.csv")
print("2. model_predictions.csv")
print("3. model_comparison.png")
print("4. actual_vs_predicted.png")

print("\nNOTE:")
print("Results are based on 30 synthetic testing records.")
print("They are not real-world scientific validation.")
