"""Explicit timestamp parsing, fixed-EST timezone assignment, and validation."""

from datetime import timedelta, timezone
from typing import Any

import pandas as pd

from .config import (
    DataIngestionError,
    EXPECTED_INTERVAL,
    FIXED_EST_TIMEZONE,
    TIMESTAMP_FORMAT,
)


def parse_and_validate_timestamps(
    df: pd.DataFrame,
    expected_year: int,
    expected_interval: timedelta = EXPECTED_INTERVAL,
    source_tz: timezone = FIXED_EST_TIMEZONE,
    timestamp_format: str = TIMESTAMP_FORMAT,
    strict_interval: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Parse raw EST timestamps explicitly and add tz-aware EST and UTC columns.

    The original ``DateTimeStamp`` column is preserved untouched.
    Fixed ``UTC-05:00`` (EST) is applied with NO daylight-saving shifts.
    """
    if "DateTimeStamp" not in df.columns:
        raise DataIngestionError("Missing required column: 'DateTimeStamp'.")

    raw_ts = df["DateTimeStamp"].astype(str)
    blank_mask = raw_ts.str.strip() == ""
    if blank_mask.any():
        count = int(blank_mask.sum())
        raise DataIngestionError(
            f"Found {count} blank DateTimeStamp value(s) for year {expected_year}."
        )

    try:
        naive_ts = pd.to_datetime(
            raw_ts.str.strip(),
            format=timestamp_format,
            errors="raise",
        )
    except (ValueError, TypeError) as exc:
        raise DataIngestionError(
            f"Failed to parse DateTimeStamp with format '{timestamp_format}' "
            f"for year {expected_year}: {exc}"
        ) from exc

    if naive_ts.isna().any():
        raise DataIngestionError(
            f"Found {int(naive_ts.isna().sum())} null parsed timestamp(s) "
            f"for year {expected_year}."
        )

    # Localize to fixed UTC-05:00 offset (never America/New_York, which applies DST).
    est_ts = naive_ts.dt.tz_localize(source_tz)
    utc_ts = est_ts.dt.tz_convert(timezone.utc)

    # Validate year against source EST calendar year (not UTC, which rolls over
    # to the next year on Dec 31 19:00-23:45 EST).
    est_years = est_ts.dt.year
    bad_year_mask = est_years != expected_year
    if bad_year_mask.any():
        bad_years = sorted(est_years[bad_year_mask].unique().tolist())
        sample_bad = raw_ts[bad_year_mask].head(3).tolist()
        raise DataIngestionError(
            f"Timestamp year mismatch for expected year {expected_year}: "
            f"found {int(bad_year_mask.sum())} row(s) with EST year(s) {bad_years}; "
            f"examples: {sample_bad}."
        )

    # Fail loudly on duplicate timestamps.
    dup_mask = est_ts.duplicated(keep=False)
    dup_count = int(est_ts.duplicated(keep="first").sum())
    if dup_count > 0:
        sample_dups = raw_ts[dup_mask].unique()[:5].tolist()
        raise DataIngestionError(
            f"Found {dup_count} duplicate timestamp(s) for year {expected_year}; "
            f"examples: {sample_dups}."
        )

    # Fail loudly if timestamps are not strictly chronological ascending.
    if not est_ts.is_monotonic_increasing:
        diffs_raw = est_ts.diff()
        bad_pos = diffs_raw[diffs_raw <= pd.Timedelta(0)].index[:3].tolist()
        raise DataIngestionError(
            f"Timestamps are not strictly chronologically ascending for year "
            f"{expected_year}; first out-of-order row index(es): {bad_pos}."
        )

    # Check sampling intervals.
    diffs = est_ts.diff().dropna()
    interval_counts = {
        str(interval): int(count)
        for interval, count in diffs.value_counts().sort_index().items()
    }
    expected_td = pd.Timedelta(expected_interval)
    non_expected_mask = diffs != expected_td
    unexpected_interval_count = int(non_expected_mask.sum())

    warnings: list[str] = []
    if unexpected_interval_count > 0:
        msg = (
            f"Found {unexpected_interval_count} interval(s) != {expected_td} "
            f"in year {expected_year}: {interval_counts}"
        )
        if strict_interval:
            raise DataIngestionError(msg)
        warnings.append(msg)

    result = df.copy()
    result["timestamp_est"] = est_ts.map(lambda ts: ts.isoformat())
    result["timestamp_utc"] = utc_ts.map(lambda ts: ts.isoformat())

    stats: dict[str, Any] = {
        "min_est": est_ts.iloc[0].isoformat(),
        "max_est": est_ts.iloc[-1].isoformat(),
        "min_utc": utc_ts.iloc[0].isoformat(),
        "max_utc": utc_ts.iloc[-1].isoformat(),
        "duplicate_count": dup_count,
        "is_monotonic_increasing": True,
        "all_years_match_expected": True,
        "interval_counts": interval_counts,
        "unexpected_interval_count": unexpected_interval_count,
        "expected_interval": str(expected_td),
        "warnings": warnings,
    }
    return result, stats
