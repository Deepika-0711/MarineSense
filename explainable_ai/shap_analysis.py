
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import shap

from pathlib import Path
from joblib import load

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models" / "saved_models"
REPORT_DIR = BASE_DIR / "reports" / "shap_analysis"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

TRAIN_FILE = DATA_DIR / "train_data.csv"
TEST_FILE = DATA_DIR / "test_data.csv"

FEATURES = ["SST", "SSS", "pH_sw", "NTU"]

# ==========================================
# 2. LOAD DATASET
# ==========================================

print("\n===== SHAP EXPLAINABLE AI STARTED =====")

train_df = pd.read_csv(TRAIN_FILE)
test_df = pd.read_csv(TEST_FILE)

X_train = train_df[FEATURES]
X_test = test_df[FEATURES]

X_explain = X_test.head(30)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Features:", FEATURES)

# ==========================================
# 3. DEFINE TRAINED MODELS
# ==========================================

model_files = {
    "Random Forest": "random_forest.joblib",
    "Gradient Boosting": "gradient_boosting.joblib",
    "SVR": "svr.joblib"
}

all_importance = []

# ==========================================
# 4. SHAP ANALYSIS
# ==========================================

for model_name, filename in model_files.items():

    print(f"\nAnalyzing {model_name}...")

    model_path = MODEL_DIR / filename

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model not found: {model_path}"
        )

    model = load(model_path)

    # ======================================
    # TREE-BASED MODELS
    # ======================================

    if model_name in ["Random Forest", "Gradient Boosting"]:

        estimator = model.named_steps["model"]

        explainer = shap.TreeExplainer(estimator)

        shap_values = explainer.shap_values(
            X_explain,
            check_additivity=False
        )

        base_value = explainer.expected_value

    # ======================================
    # SVR MODEL
    # ======================================

    else:

        print("Using KernelExplainer for SVR...")

        background = X_train.sample(
            n=min(20, len(X_train)),
            random_state=42
        )

        # Predict using the complete saved pipeline
        # This preserves StandardScaler preprocessing.

        def svr_predict(data):
            data = pd.DataFrame(
                data,
                columns=FEATURES
            )

            return model.predict(data)

        explainer = shap.KernelExplainer(
            svr_predict,
            background.to_numpy()
        )

        shap_values = explainer.shap_values(
            X_explain.to_numpy(),
            nsamples=100
        )

        base_value = explainer.expected_value

    # ======================================
    # 5. PROCESS SHAP VALUES
    # ======================================

    shap_values = np.asarray(shap_values)

    if shap_values.ndim == 3:
        shap_values = shap_values[:, :, 0]

    base_value = float(
        np.asarray(base_value).reshape(-1)[0]
    )

    # ======================================
    # 6. CALCULATE FEATURE IMPORTANCE
    # ======================================

    importance = np.abs(shap_values).mean(axis=0)

    importance_df = pd.DataFrame({
        "Feature": FEATURES,
        "Mean_SHAP_Importance": importance
    })

    importance_df["Model"] = model_name

    importance_df = importance_df.sort_values(
        by="Mean_SHAP_Importance",
        ascending=False
    )

    all_importance.append(importance_df)

    print("\nFeature Importance:")
    print(importance_df.to_string(index=False))

    # ======================================
    # 7. SAVE SHAP VALUES
    # ======================================

    shap_df = pd.DataFrame(
        shap_values,
        columns=FEATURES
    )

    shap_df.to_csv(
        REPORT_DIR /
        f"{model_name.lower().replace(' ', '_')}_shap_values.csv",
        index=False
    )

    # ======================================
    # 8. SHAP SUMMARY PLOT
    # ======================================

    plt.figure(figsize=(9, 6))

    shap.summary_plot(
        shap_values,
        X_explain,
        feature_names=FEATURES,
        show=False
    )

    plt.title(f"SHAP Summary - {model_name}")

    plt.tight_layout()

    plt.savefig(
        REPORT_DIR /
        f"{model_name.lower().replace(' ', '_')}_summary.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    # ======================================
    # 9. SHAP FEATURE IMPORTANCE BAR PLOT
    # ======================================

    plt.figure(figsize=(9, 6))

    shap.summary_plot(
        shap_values,
        X_explain,
        feature_names=FEATURES,
        plot_type="bar",
        show=False
    )

    plt.title(f"SHAP Feature Importance - {model_name}")

    plt.tight_layout()

    plt.savefig(
        REPORT_DIR /
        f"{model_name.lower().replace(' ', '_')}_importance.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    # ======================================
    # 10. SHAP WATERFALL PLOT
    # ======================================

    explanation = shap.Explanation(
        values=shap_values[0],
        base_values=base_value,
        data=X_explain.iloc[0].values,
        feature_names=FEATURES
    )

    plt.figure(figsize=(9, 6))

    shap.plots.waterfall(
        explanation,
        show=False
    )

    plt.title(f"SHAP Waterfall - {model_name}")

    plt.tight_layout()

    plt.savefig(
        REPORT_DIR /
        f"{model_name.lower().replace(' ', '_')}_waterfall.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"{model_name} SHAP analysis completed.")

# ==========================================
# 11. COMBINE FEATURE IMPORTANCE
# ==========================================

combined_df = pd.concat(
    all_importance,
    ignore_index=True
)

combined_df.to_csv(
    REPORT_DIR / "combined_shap_importance.csv",
    index=False
)

# ==========================================
# 12. COMPARISON GRAPH
# ==========================================

pivot_df = combined_df.pivot(
    index="Feature",
    columns="Model",
    values="Mean_SHAP_Importance"
)

ax = pivot_df.plot(
    kind="bar",
    figsize=(10, 6)
)

ax.set_title("SHAP Feature Importance Comparison")
ax.set_xlabel("Marine Water Quality Parameters")
ax.set_ylabel("Mean Absolute SHAP Value")

plt.xticks(rotation=0)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "all_models_comparison.png",
    dpi=300
)

plt.close()

# ==========================================
# 13. FINAL STATUS
# ==========================================

print("\n====================================")
print("SHAP EXPLAINABLE AI COMPLETED")
print("====================================")

print("\nAll three models analyzed successfully.")

print("\nFinal Feature Importance:")
print(combined_df.to_string(index=False))

print("\nReports saved in:")
print(REPORT_DIR)

print("\nGenerated outputs:")
print("1. SHAP summary plots")
print("2. SHAP importance plots")
print("3. SHAP waterfall plots")
print("4. Individual SHAP values CSV files")
print("5. Combined SHAP importance CSV")
print("6. All models comparison graph")

print("\n===== SHAP ANALYSIS FINISHED =====")
