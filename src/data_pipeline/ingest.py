"""NOAA NERRS CDMO CSV loader, normalizer, and writer (no QC filtering)."""

import hashlib
import importlib.util
from pathlib import Path
from typing import Any

import pandas as pd

from .config import (
    DataIngestionError,
    EXCLUDED_PROVISIONAL_YEARS,
    INGESTED_DATA_DIR,
    IngestionConfig,
    RAW_DATA_DIR,
)
from .timestamps import parse_and_validate_timestamps
from .validation import (
    convert_measurement_and_status_types,
    normalize_and_validate_columns,
    normalize_station_code,
    summarize_ingested_year,
    validate_qc_columns_preserved,
    validate_row_preservation,
    validate_station_type,
)


def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 hex digest without modifying the file."""
    digest = hashlib.sha256()
    with file_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_raw_noaa_csv(file_path: Path) -> pd.DataFrame:
    """Read a raw CDMO CSV strictly as raw strings without altering blank QC flags."""
    if not file_path.exists():
        raise FileNotFoundError(f"Raw NOAA CSV file not found: {file_path}")
    return pd.read_csv(
        file_path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8",
    )


def ingest_dataframe(
    raw_df: pd.DataFrame,
    expected_year: int,
    config: IngestionConfig | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Normalize and structurally validate an already-loaded raw CDMO DataFrame."""
    cfg = config or IngestionConfig()
    input_rows = len(raw_df)
    raw_col_count = len(raw_df.columns)

    df, dropped_cols = normalize_and_validate_columns(raw_df)
    df, raw_station_codes = normalize_station_code(df, cfg.expected_station_code)
    df = validate_station_type(df, cfg.expected_station_type)

    # Preserve raw QC flag strings before converting measurement & status columns.
    validate_qc_columns_preserved(df)
    df = convert_measurement_and_status_types(df)
    validate_qc_columns_preserved(df)

    # Parse timestamps strictly as fixed EST (UTC-05:00) and validate order/uniqueness/interval.
    df, ts_stats = parse_and_validate_timestamps(
        df,
        expected_year=expected_year,
        expected_interval=cfg.expected_interval,
        source_tz=cfg.source_timezone,
        timestamp_format=cfg.timestamp_format,
        strict_interval=cfg.strict_interval,
    )

    validate_row_preservation(input_rows, len(df))

    meta = {
        "input_rows": input_rows,
        "raw_column_count": raw_col_count,
        "dropped_columns": dropped_cols,
        "raw_station_codes": raw_station_codes,
        "timestamp_stats": ts_stats,
    }
    return df, meta


def ingest_year(
    year: int,
    raw_dir: Path = RAW_DATA_DIR,
    config: IngestionConfig | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load, normalize, and structurally validate one yearly apacpwq CSV file."""
    cfg = config or IngestionConfig()
    if year in EXCLUDED_PROVISIONAL_YEARS and not cfg.allow_provisional:
        raise DataIngestionError(
            f"Year {year} is excluded as ProvisionalPlus (Historical=0). "
            "Pass --allow-provisional only for explicit exploratory checks."
        )

    file_path = raw_dir / f"{cfg.expected_station_code}{year}.csv"
    source_sha256 = compute_sha256(file_path)
    raw_df = load_raw_noaa_csv(file_path)
    df, meta = ingest_dataframe(raw_df, expected_year=year, config=cfg)

    meta["source_filename"] = file_path.name
    meta["source_sha256"] = source_sha256
    meta["year"] = year
    return df, meta


def parquet_engine_available() -> str | None:
    """Return available Parquet engine name ('pyarrow' or 'fastparquet'), else None."""
    for engine in ("pyarrow", "fastparquet"):
        if importlib.util.find_spec(engine) is not None:
            return engine
    return None


def save_ingested_dataset(
    df: pd.DataFrame,
    year: int,
    output_dir: Path = INGESTED_DATA_DIR,
    station_code: str = "apacpwq",
    preferred_format: str = "parquet",
) -> tuple[Path, str, str]:
    """Save normalized unfiltered dataset, documenting fallback if Parquet is unavailable."""
    output_dir.mkdir(parents=True, exist_ok=True)
    engine = parquet_engine_available()

    if preferred_format == "parquet" and engine is not None:
        out_path = output_dir / f"{station_code}_{year}_ingested.parquet"
        df.to_parquet(out_path, engine=engine, index=False)
        return out_path, "parquet", f"Written using installed Parquet engine '{engine}'."

    out_path = output_dir / f"{station_code}_{year}_ingested.csv"
    df.to_csv(out_path, index=False, encoding="utf-8")
    if preferred_format == "parquet":
        note = (
            "Parquet engines (pyarrow, fastparquet) are NOT installed in .venv_local; "
            "explicitly saved as UTF-8 CSV without changing values or QC strings."
        )
    else:
        note = "Explicitly requested UTF-8 CSV output."
    return out_path, "csv", note


def build_summary(df: pd.DataFrame, meta: dict[str, Any], out_path: Path, fmt: str, note: str) -> dict[str, Any]:
    """Combine ingestion metadata and saved-file details into a report record."""
    return summarize_ingested_year(
        df=df,
        year=meta["year"],
        source_filename=meta["source_filename"],
        input_rows=meta["input_rows"],
        raw_column_count=meta["raw_column_count"],
        dropped_columns=meta["dropped_columns"],
        raw_station_codes=meta["raw_station_codes"],
        ts_stats=meta["timestamp_stats"],
        output_filename=out_path.name,
        output_format=fmt,
        format_note=note,
        source_sha256=meta["source_sha256"],
    )
