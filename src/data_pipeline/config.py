"""Configuration and schema constants for NOAA NERRS apacpwq ingestion."""

from dataclasses import dataclass
from datetime import timedelta, timezone
from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
RAW_DATA_DIR: Path = PROJECT_ROOT / "data" / "raw" / "noaa_nerrs" / "apacpwq"
INGESTED_DATA_DIR: Path = PROJECT_ROOT / "data" / "processed" / "apacpwq" / "ingested"
REPORT_OUTPUT_PATH: Path = (
    PROJECT_ROOT / "data" / "reports" / "data_quality" / "ingestion_report.md"
)

EXPECTED_STATION_CODE: str = "apacpwq"
EXPECTED_STATION_TYPE: str = "P"
EXPECTED_INTERVAL: timedelta = timedelta(minutes=15)

# Per CDMO station metadata & sampling_stations.csv (GMT Offset = -5):
# All observations are recorded in fixed Eastern Standard Time (no DST).
FIXED_EST_TIMEZONE: timezone = timezone(timedelta(hours=-5), name="EST")
TIMESTAMP_FORMAT: str = "%m/%d/%Y %H:%M"

# Primary Phase 8.2 ingestion uses finalized Historical years 2023 and 2024.
# 2022 remains available for later experiments (Experiment B).
# 2025 is ProvisionalPlus (Historical=0) and excluded from primary ingestion.
PRIMARY_YEARS: tuple[int, ...] = (2023, 2024)
HISTORICAL_YEARS: tuple[int, ...] = (2022, 2023, 2024)
EXCLUDED_PROVISIONAL_YEARS: tuple[int, ...] = (2025,)

REQUIRED_COLUMNS: tuple[str, ...] = (
    "StationCode",
    "isSWMP",
    "DateTimeStamp",
    "Historical",
    "ProvisionalPlus",
    "F_Record",
    "Temp",
    "F_Temp",
    "SpCond",
    "F_SpCond",
    "Sal",
    "F_Sal",
    "DO_Pct",
    "F_DO_Pct",
    "DO_mgl",
    "F_DO_mgl",
    "Depth",
    "F_Depth",
    "cDepth",
    "F_cDepth",
    "Level",
    "F_Level",
    "cLevel",
    "F_cLevel",
    "pH",
    "F_pH",
    "Turb",
    "F_Turb",
    "ChlFluor",
    "F_ChlFluor",
)

MEASUREMENT_COLUMNS: tuple[str, ...] = (
    "Temp",
    "SpCond",
    "Sal",
    "DO_Pct",
    "DO_mgl",
    "Depth",
    "cDepth",
    "Level",
    "cLevel",
    "pH",
    "Turb",
    "ChlFluor",
)

TARGET_PARAMETERS: tuple[str, ...] = ("Temp", "Sal", "pH", "DO_mgl", "Turb")

QC_FLAG_COLUMNS: tuple[str, ...] = (
    "F_Record",
    "F_Temp",
    "F_SpCond",
    "F_Sal",
    "F_DO_Pct",
    "F_DO_mgl",
    "F_Depth",
    "F_cDepth",
    "F_Level",
    "F_cLevel",
    "F_pH",
    "F_Turb",
    "F_ChlFluor",
)

STATUS_COLUMNS: tuple[str, ...] = ("Historical", "ProvisionalPlus")

# Documented YSI EXO2 sensor units (no conversions applied during ingestion).
DOCUMENTED_UNITS: dict[str, str] = {
    "Temp": "°C",
    "Sal": "psu",
    "pH": "pH units",
    "DO_mgl": "mg/L",
    "Turb": "FNU (YSI EXO2 spec; legacy readme.rtf prose says NTU)",
}


class DataIngestionError(ValueError):
    """Raised when structural, schema, or timestamp validation fails."""


@dataclass(frozen=True)
class IngestionConfig:
    """Runtime settings for the ingestion pipeline."""

    raw_dir: Path = RAW_DATA_DIR
    output_dir: Path = INGESTED_DATA_DIR
    report_path: Path = REPORT_OUTPUT_PATH
    expected_station_code: str = EXPECTED_STATION_CODE
    expected_station_type: str = EXPECTED_STATION_TYPE
    expected_interval: timedelta = EXPECTED_INTERVAL
    source_timezone: timezone = FIXED_EST_TIMEZONE
    timestamp_format: str = TIMESTAMP_FORMAT
    preferred_format: str = "parquet"
    strict_interval: bool = True
    years: tuple[int, ...] = PRIMARY_YEARS
    allow_provisional: bool = False
