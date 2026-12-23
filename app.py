
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from flask import Flask, render_template, request, send_from_directory

from comparison.compare_parameters import compare_parameters
from environmental_analysis.interpret_results import (
    interpret_results,
    save_report
)

app = Flask(__name__)

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models" / "saved_models"
REPORT_DIR = BASE_DIR / "reports"

FEATURES = ["SST", "SSS", "pH_sw", "NTU"]

PARAMETERS = ["SST", "SSS", "pH_sw", "DOXY", "NTU"]

# ==========================================
# 2. LOAD EXISTING MODELS
# ==========================================

best_model = joblib.load(
    MODEL_DIR / "best_model.joblib"
)

anomaly_model = joblib.load(
    MODEL_DIR / "isolation_forest.joblib"
)


# ==========================================
# 3. SAFE CSV READER
# ==========================================

def read_csv_safely(path):

    try:
        if path.exists():
            return pd.read_csv(path)

    except Exception as error:
        print(f"Could not read {path.name}: {error}")

    return pd.DataFrame()


# ==========================================
# 4. DASHBOARD
# ==========================================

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

    # Read the new SHAP output
    shap_data = read_csv_safely(
        REPORT_DIR / "explainable_ai" /
        "shap_feature_importance.csv"
    )

    prediction_history = read_csv_safely(
        REPORT_DIR / "prediction" /
        "water_quality_prediction.csv"
    )

    normal_count = 0
    anomaly_count = 0

    if (
        not anomaly_data.empty
        and "Anomaly_Status" in anomaly_data.columns
    ):

        normal_count = int(
            (
                anomaly_data["Anomaly_Status"] == "Normal"
            ).sum()
        )

        anomaly_count = int(
            (
                anomaly_data["Anomaly_Status"]
                == "Potential Anomaly"
            ).sum()
        )

    # Prepare SHAP table
    shap_summary = []

    if not shap_data.empty:

        if {
            "Parameter",
            "Mean_Absolute_SHAP"
        }.issubset(shap_data.columns):

            shap_summary = (
                shap_data
                .rename(columns={
                    "Parameter": "Feature",
                    "Mean_Absolute_SHAP":
                        "Mean_SHAP_Importance"
                })
                .sort_values(
                    "Mean_SHAP_Importance",
                    ascending=False
                )
                .to_dict(orient="records")
            )

    return render_template(

        "index.html",

        total_records=len(water_data),

        model_comparison=model_comparison.to_dict(
            orient="records"
        ),

        anomaly_data=anomaly_data.head(10).to_dict(
            orient="records"
        ),

        normal_count=normal_count,

        anomaly_count=anomaly_count,

        shap_summary=shap_summary,

        prediction_history=prediction_history.to_dict(
            orient="records"
        )
    )


# ==========================================
# 5. WATER QUALITY ANALYSIS PAGE
# ==========================================

@app.route("/analysis", methods=["GET", "POST"])
def analysis_page():

    comparison_results = None
    environmental_results = None
    anomaly_result = None
    error = None
    values = {}

    if request.method == "POST":

        try:

            # Collect all five measurements
            values = {
                parameter: float(request.form[parameter])
                for parameter in PARAMETERS
            }

            # Validate numeric inputs
            if not all(
                np.isfinite(value)
                for value in values.values()
            ):
                raise ValueError(
                    "Please enter finite numeric values."
                )

            # ----------------------------------
            # A. PARAMETER COMPARISON
            # ----------------------------------

            comparison_results = compare_parameters(
                values
            )

            # ----------------------------------
            # B. LIVE ANOMALY DETECTION
            # ----------------------------------

            input_data = pd.DataFrame(
                [values],
                columns=PARAMETERS
            )

            anomaly_prediction = int(
                anomaly_model.predict(input_data)[0]
            )

            anomaly_score = float(
                anomaly_model.decision_function(
                    input_data
                )[0]
            )

            anomaly_result = {

                "status": (
                    "Normal"
                    if anomaly_prediction == 1
                    else "Potential Anomaly"
                ),

                "score": round(anomaly_score, 5)

            }

            # ----------------------------------
            # C. ENVIRONMENTAL INTERPRETATION
            # ----------------------------------

            environmental_results = interpret_results(
                values
            )

            save_report(environmental_results)

        except (ValueError, KeyError) as exception:

            error = str(exception)

        except Exception as exception:

            error = (
                "Analysis failed: "
                + str(exception)
            )

    return render_template(

        "analysis.html",

        values=values,

        comparison_results=comparison_results,

        environmental_results=environmental_results,

        anomaly_result=anomaly_result,

        error=error
    )


# ==========================================
# 6. DOXY PREDICTION
# ==========================================

@app.route("/predict", methods=["POST"])
def predict():

    values = {}

    try:

        values = {
            feature: float(request.form[feature])
            for feature in FEATURES
        }

        if not all(
            np.isfinite(value)
            for value in values.values()
        ):
            raise ValueError(
                "Enter valid finite numeric values."
            )

        input_data = pd.DataFrame(
            [values],
            columns=FEATURES
        )

        prediction = float(
            best_model.predict(input_data)[0]
        )

        # Save prediction history
        history_path = (
            REPORT_DIR /
            "prediction" /
            "water_quality_prediction.csv"
        )

        history_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        new_row = pd.DataFrame([{

            **values,

            "Predicted_DOXY": prediction,

            "Prediction_Model": "Best Model (SVR)"

        }])

        if history_path.exists():

            old_data = pd.read_csv(history_path)

            updated_data = pd.concat(
                [old_data, new_row],
                ignore_index=True
            )

        else:

            updated_data = new_row

        updated_data.to_csv(
            history_path,
            index=False
        )

        return render_template(

            "prediction.html",

            prediction=round(prediction, 4),

            values=values,

            error=None
        )

    except (ValueError, KeyError) as exception:

        return render_template(

            "prediction.html",

            prediction=None,

            values=values,

            error=f"Invalid input: {exception}"
        )

    except Exception as exception:

        return render_template(

            "prediction.html",

            prediction=None,

            values=values,

            error=f"Prediction failed: {exception}"
        )


@app.route("/prediction")
def prediction_page():

    return render_template(

        "prediction.html",

        prediction=None,

        values={},

        error=None
    )


# ==========================================
# 7. REPORT FILE ACCESS
# ==========================================

@app.route("/reports/<path:filename>")
def report_file(filename):

    return send_from_directory(
        REPORT_DIR,
        filename
    )


# ==========================================
# 8. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=8000,
        debug=True
    )
