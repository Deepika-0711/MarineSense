
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR /
    "data" /
    "cleaned_marine_water_quality.csv"
)

REPORT_DIR = (
    BASE_DIR /
    "reports" /
    "environmental_analysis"
)

REPORT_DIR.mkdir(parents=True, exist_ok=True)

PARAMETERS = ["SST", "SSS", "pH_sw", "DOXY", "NTU"]

# ==========================================
# 2. LOAD REFERENCE DATA
# ==========================================

def load_reference_data():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    missing = [p for p in PARAMETERS if p not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    return df


# ==========================================
# 3. INTERPRET ENVIRONMENTAL PARAMETERS
# ==========================================

def interpret_results(user_values):

    df = load_reference_data()

    interpretations = []

    descriptions = {

        "SST": {
            "name": "Sea Surface Temperature",
            "unit": "°C",
            "high": (
                "Higher than the observed sample range. "
                "Temperature changes may affect marine metabolism "
                "and dissolved oxygen availability."
            ),
            "low": (
                "Lower than the observed sample range. "
                "Temperature changes may influence marine organisms "
                "and local ocean conditions."
            ),
            "normal": (
                "Within the observed sample range. "
                "Continue monitoring temperature variations."
            )
        },

        "SSS": {
            "name": "Sea Surface Salinity",
            "unit": "PSU",
            "high": (
                "Higher than the observed sample range. "
                "Changes in salinity may create osmotic stress "
                "for organisms sensitive to salinity."
            ),
            "low": (
                "Lower than the observed sample range. "
                "Freshwater input or rainfall may influence "
                "local salinity."
            ),
            "normal": (
                "Within the observed sample range. "
                "Continue monitoring salinity changes."
            )
        },

        "pH_sw": {
            "name": "Seawater pH",
            "unit": "pH",
            "high": (
                "Higher than the observed sample range. "
                "Check for changes in local carbonate chemistry."
            ),
            "low": (
                "Lower than the observed sample range. "
                "A decrease in seawater pH may affect organisms "
                "that build calcium carbonate shells or skeletons."
            ),
            "normal": (
                "Within the observed sample range. "
                "Continue monitoring seawater pH."
            )
        },

        "DOXY": {
            "name": "Dissolved Oxygen",
            "unit": "Check dataset units",
            "high": (
                "Higher than the observed sample range. "
                "Investigate local biological and physical conditions."
            ),
            "low": (
                "Lower than the observed sample range. "
                "Persistently low dissolved oxygen can stress "
                "marine organisms."
            ),
            "normal": (
                "Within the observed sample range. "
                "Continue monitoring dissolved oxygen."
            )
        },

        "NTU": {
            "name": "Turbidity",
            "unit": "NTU",
            "high": (
                "Higher than the observed sample range. "
                "Increased suspended particles may reduce "
                "light penetration and affect photosynthesis."
            ),
            "low": (
                "Lower than the observed sample range. "
                "This indicates lower turbidity relative to "
                "the available sample records."
            ),
            "normal": (
                "Within the observed sample range. "
                "Continue monitoring water clarity."
            )
        }
    }

    # ======================================
    # 4. COMPARE WITH OBSERVED SAMPLE RANGE
    # ======================================

    for parameter in PARAMETERS:

        if parameter not in user_values:
            raise ValueError(
                f"Missing input parameter: {parameter}"
            )

        value = float(user_values[parameter])

        if pd.isna(value) or not (-float("inf") < value < float("inf")):
            raise ValueError(
                f"Invalid numeric value for {parameter}"
            )

        reference = df[parameter].dropna()

        if reference.empty:
            continue

        minimum = reference.min()
        maximum = reference.max()

        if value > maximum:
            status = "Above Observed Sample Range"
            explanation = descriptions[parameter]["high"]

        elif value < minimum:
            status = "Below Observed Sample Range"
            explanation = descriptions[parameter]["low"]

        else:
            status = "Within Observed Sample Range"
            explanation = descriptions[parameter]["normal"]

        interpretations.append({

            "Parameter": parameter,

            "Parameter_Name": descriptions[parameter]["name"],

            "Entered_Value": value,

            "Observed_Minimum": round(minimum, 3),

            "Observed_Maximum": round(maximum, 3),

            "Status": status,

            "Possible_Environmental_Significance": explanation

        })

    return interpretations


# ==========================================
# 5. SAVE ENVIRONMENTAL REPORT
# ==========================================

def save_report(results):

    report = pd.DataFrame(results)

    output_file = (
        REPORT_DIR /
        "environmental_interpretation.csv"
    )

    report.to_csv(
        output_file,
        index=False
    )

    print("\nEnvironmental report saved:")
    print(output_file)


# ==========================================
# 6. TEST MODULE
# ==========================================

if __name__ == "__main__":

    sample_input = {

        "SST": 26.0,

        "SSS": 34.8,

        "pH_sw": 7.9,

        "DOXY": 5.0,

        "NTU": 1.2

    }

    print("\n========================================")
    print("MARINE ENVIRONMENTAL INTERPRETATION")
    print("========================================")

    results = interpret_results(sample_input)

    for item in results:

        print("\nParameter:", item["Parameter_Name"])

        print("Entered value:", item["Entered_Value"])

        print("Status:", item["Status"])

        print(
            "Possible environmental significance:",
            item["Possible_Environmental_Significance"]
        )

    save_report(results)

    print("\n===== ENVIRONMENTAL ANALYSIS COMPLETED =====")
