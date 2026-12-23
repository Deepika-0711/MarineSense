"""Structural validation and normalization (no QC filtering)."""

from typing import Any

import numpy as np
import pandas as pd

from .config import (
    DataIngestionError,
    EXPECTED_STATION_CODE,
    EXPECTED_STATION_TYPE,
    MEASUREMENT_COLUMNS,
    QC_FLAG_COLUMNS,
    REQUIRED_COLUMNS,
    STATUS_COLUMNS,
    TARGET_PARAMETERS,
)


def normalize_and_validate_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Strip column-name whitespace, drop verified-empty trailing columns, verify schema."""
    cleaned = df.copy()
    cleaned.columns = [str(col).strip() for col in cleaned.columns]

    # Trailing commas in CDMO CSVs create an empty trailing column ('Unnamed: 30' or '').
    trailing_candidates = [
        col for col in cleaned.columns if col == "" or col.startswith("Unnamed:")
    ]
    dropped_columns: list[str] = []
    for col in trailing_candidates:
        series = cleaned[col]
        is_empty = series.isna() | (series.astype(str).str.strip() == "")
        if not bool(is_empty.all()):
            non_empty_count = int((~is_empty).sum())
            samples = series[~is_empty].head(3).tolist()
            raise DataIngestionError(
                f"Trailing column '{col}' is NOT empty ({non_empty_count} non-empty "
                f"value(s)); refusing to drop. Samples: {samples}."
            )
        dropped_columns.append(col)

    if dropped_columns:
        cleaned = cleaned.drop(columns=dropped_columns)

    missing_cols = [col for col in REQUIRED_COLUMNS if col not in cleaned.columns]
    if missing_cols:
        raise DataIngestionError(
            f"Schema validation failed. Missing required column(s): {missing_cols}."
        )

    return cleaned, dropped_columns


def normalize_station_code(
    df: pd.DataFrame, expected_station: str = EXPECTED_STATION_CODE
) -> tuple[pd.DataFrame, list[str]]:
    """Strip whitespace from StationCode and validate it matches expected_station."""
    cleaned = df.copy()
    raw_unique = sorted(cleaned["StationCode"].astype(str).unique().tolist())

    normalized = cleaned["StationCode"].astype(str).str.strip()
    empty_mask = normalized == ""
    if empty_mask.any():
        raise DataIngestionError(
            f"Found {int(empty_mask.sum())} empty StationCode value(s)."
        )

    unexpected = sorted(set(normalized.unique()) - {expected_station})
    if unexpected:
        raise DataIngestionError(
            f"Unexpected StationCode value(s): {unexpected}. "
            f"Expected only '{expected_station}'."
        )

    cleaned["StationCode"] = normalized
    return cleaned, raw_unique


def validate_station_type(
    df: pd.DataFrame, expected_type: str = EXPECTED_STATION_TYPE
) -> pd.DataFrame:
    """Validate that isSWMP matches the expected station status code (e.g., 'P')."""
    cleaned = df.copy()
    normalized = cleaned["isSWMP"].astype(str).str.strip()
    unexpected = sorted(set(normalized.unique()) - {expected_type})
    if unexpected:
        raise DataIngestionError(
            f"Unexpected isSWMP station type(s): {unexpected}. "
            f"Expected only '{expected_type}'."
        )
    cleaned["isSWMP"] = normalized
    return cleaned


def convert_measurement_and_status_types(df: pd.DataFrame) -> pd.DataFrame:
    """Parse numeric measurement and status columns strictly without changing values."""
    converted = df.copy()

    for col in STATUS_COLUMNS:
        raw_vals = converted[col].astype(str).str.strip()
        if (raw_vals == "").any():
            raise DataIngestionError(
                f"Found {int((raw_vals == '').sum())} empty value(s) in status column '{col}'."
            )
        try:
            converted[col] = pd.to_numeric(raw_vals, errors="raise").astype("int64")
        except (ValueError, TypeError) as exc:
            raise DataIngestionError(
                f"Non-integer value detected in status column '{col}': {exc}"
            ) from exc

    for col in MEASUREMENT_COLUMNS:
        raw_vals = converted[col].astype(str).str.strip()
        na_mask = raw_vals.isin(["", "NA", "N/A", "nan", "NaN", "null", "NULL"])
        series_for_num = raw_vals.mask(na_mask, np.nan)
        try:
            converted[col] = pd.to_numeric(series_for_num, errors="raise").astype("float64")
        except (ValueError, TypeError) as exc:
            raise DataIngestionError(
                f"Non-numeric value detected in measurement column '{col}': {exc}"
            ) from exc

    return converted


def validate_qc_columns_preserved(df: pd.DataFrame) -> None:
    """Ensure all QC flag columns are present and remain string dtype."""
    missing_qc = [col for col in QC_FLAG_COLUMNS if col not in df.columns]
    if missing_qc:
        raise DataIngestionError(
            f"Missing QC flag column(s): {missing_qc}."
        )
    for col in QC_FLAG_COLUMNS:
        if not (pd.api.types.is_string_dtype(df[col]) or df[col].dtype == object):
            raise DataIngestionError(
                f"QC column '{col}' must remain raw string dtype; found {df[col].dtype}."
            )


def validate_row_preservation(input_rows: int, output_rows: int) -> None:
    """Fail loudly if any observation was dropped during ingestion."""
    if input_rows != output_rows:
        raise DataIngestionError(
            f"Row count mismatch during ingestion: input={input_rows}, output={output_rows}. "
            "Ingestion must not delete observations."
        )


def summarize_ingested_year(
    df: pd.DataFrame,
    year: int,
    source_filename: str,
    input_rows: int,
    raw_column_count: int,
    dropped_columns: list[str],
    raw_station_codes: list[str],
    ts_stats: dict[str, Any],
    output_filename: str,
    output_format: str,
    format_note: str,
    source_sha256: str,
) -> dict[str, Any]:
    """Build a structured verification summary dictionary for the ingestion report."""
    n = len(df)
    missing_counts = {
        col: int(df[col].isna().sum()) for col in TARGET_PARAMETERS
    }
    missing_pcts = {
        col: round((missing_counts[col] / n * 100.0), 2) if n else 0.0
        for col in TARGET_PARAMETERS
    }
    all5_non_missing = int(df[list(TARGET_PARAMETERS)].notna().all(axis=1).sum())

    # Base flag counts recorded strictly for audit visibility (0 and 5 separate; NO filtering).
    flag_summary: dict[str, dict[str, int]] = {}
    for param in TARGET_PARAMETERS:
        fc = f"F_{param}"
        extracted = df[fc].astype(str).str.extract(r"<(-?\d+)>", expand=False).fillna("OTHER")
        flag_summary[fc] = {
            str(k): int(v) for k, v in extracted.value_counts().sort_index().items()
        }

    return {
        "year": year,
        "source_filename": source_filename,
        "source_sha256": source_sha256,
        "input_rows": input_rows,
        "output_rows": n,
        "raw_column_count": raw_column_count,
        "output_column_count": len(df.columns),
        "dropped_columns": dropped_columns,
        "raw_station_codes": raw_station_codes,
        "normalized_station_codes": sorted(df["StationCode"].unique().tolist()),
        "station_types": sorted(df["isSWMP"].unique().tolist()),
        "historical_counts": {int(k): int(v) for k, v in df["Historical"].value_counts().items()},
        "provisional_plus_counts": {
            int(k): int(v) for k, v in df["ProvisionalPlus"].value_counts().items()
        },
        "missing_counts": missing_counts,
        "missing_pcts": missing_pcts,
        "all5_non_missing": all5_non_missing,
        "flag_summary": flag_summary,
        "timestamp_stats": ts_stats,
        "output_filename": output_filename,
        "output_format": output_format,
        "format_note": format_note,
    }
