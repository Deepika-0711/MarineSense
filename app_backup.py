
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, render_template, request, send_from_directory

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models" / "saved_models"
REPORT_DIR = BASE_DIR / "reports"

FEATURES = ["SST", "SSS", "pH_sw", "NTU"]

# Load saved models
best_model = joblib.load(MODEL_DIR / "best_model.joblib")
anomaly_model = joblib.load(MODEL_DIR / "isolation_forest.joblib")


def read_csv_safely(path):
    try:
        if path.exists():
            return pd.read_csv(path)
    except Exception as error:
        print(f"Could not read {path.name}: {error}")
    return pd.DataFrame()


@app.route("/")
def dashboard():
    water_data = read_csv_safely(
        DATA_DIR / "cleaned_marine_water_quality.csv"
    )

    model_comparison = read_csv_safely(
        REPORT_DIR / "model_comparison.csv"
    )

    anomaly_data = read_csv_safely(
        REPORT_DIR / "anomaly_results.csv"
    )

    shap_data = read_csv_safely(
        REPORT_DIR / "shap_analysis" / "combined_shap_importance.csv"
    )

    prediction_history = read_csv_safely(
        REPORT_DIR / "prediction" / "water_quality_prediction.csv"
    )

    normal_count = 0
    anomaly_count = 0

    if not anomaly_data.empty and "Anomaly_Status" in anomaly_data:
        normal_count = int(
            (anomaly_data["Anomaly_Status"] == "Normal").sum()
        )
        anomaly_count = int(
            (anomaly_data["Anomaly_Status"] == "Potential Anomaly").sum()
        )

    shap_summary = []
    if not shap_data.empty:
        shap_summary = (
            shap_data.groupby("Feature")["Mean_SHAP_Importance"]
            .mean()
            .sort_values(ascending=False)
            .reset_index()
            .to_dict(orient="records")
        )

    return render_template(
        "index.html",
        total_records=len(water_data),
        model_comparison=model_comparison.to_dict(orient="records"),
        anomaly_data=anomaly_data.head(10).to_dict(orient="records"),
        normal_count=normal_count,
        anomaly_count=anomaly_count,
        shap_summary=shap_summary,
        prediction_history=prediction_history.to_dict(orient="records"),
    )


@app.route("/predict", methods=["POST"])
def predict():
    try:
        values = {
            feature: float(request.form[feature])
            for feature in FEATURES
        }

        input_data = pd.DataFrame([values], columns=FEATURES)
        prediction = float(best_model.predict(input_data)[0])

        history_path = REPORT_DIR / "prediction" / "water_quality_prediction.csv"
        history_path.parent.mkdir(parents=True, exist_ok=True)

        new_row = pd.DataFrame([{
            **values,
            "Predicted_DOXY": prediction,
            "Prediction_Model": "Best Model (SVR)"
        }])

        if history_path.exists():
            old_data = pd.read_csv(history_path)
            updated_data = pd.concat(
                [old_data, new_row], ignore_index=True
            )
        else:
            updated_data = new_row

        updated_data.to_csv(history_path, index=False)

        return render_template(
            "prediction.html",
            prediction=round(prediction, 4),
            values=values,
            error=None
        )

    except (ValueError, KeyError) as error:
        return render_template(
            "prediction.html",
            prediction=None,
            values={},
            error=f"Please enter valid numeric values. {error}"
        )

    except Exception as error:
        return render_template(
            "prediction.html",
            prediction=None,
            values={},
            error=f"Prediction failed: {error}"
        )


@app.route("/prediction")
def prediction_page():
    return render_template(
        "prediction.html",
        prediction=None,
        values={},
        error=None
    )


@app.route("/reports/<path:filename>")
def report_file(filename):
    return send_from_directory(REPORT_DIR, filename)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
