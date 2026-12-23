
import pandas as pd
from pathlib import Path

# Dataset path
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "cleaned_marine_water_quality.csv"


def compare_parameters(user_values):

    df = pd.read_csv(DATA_PATH)

    parameters = ["SST", "SSS", "pH_sw", "DOXY", "NTU"]
    results = {}

    for parameter in parameters:

        values = df[parameter].dropna()

        user_value = float(user_values[parameter])

        mean_value = values.mean()
        min_value = values.min()
        max_value = values.max()

        difference = user_value - mean_value

        if user_value < min_value or user_value > max_value:
            status = "Outside Observed Sample Range"
        else:
            status = "Within Observed Sample Range"

        results[parameter] = {
            "user_value": round(user_value, 3),
            "sample_mean": round(mean_value, 3),
            "difference_from_mean": round(difference, 3),
            "sample_minimum": round(min_value, 3),
            "sample_maximum": round(max_value, 3),
            "status": status
        }

    return results


if __name__ == "__main__":

    sample_input = {
        "SST": 25.5,
        "SSS": 34.8,
        "pH_sw": 8.05,
        "DOXY": 5.8,
        "NTU": 0.75
    }

    comparison = compare_parameters(sample_input)

    print("\nMARINE WATER QUALITY COMPARISON")
    print("=" * 45)

    for parameter, result in comparison.items():
        print(f"\n{parameter}")
        for key, value in result.items():
            print(f"{key}: {value}")
