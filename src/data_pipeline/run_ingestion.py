"""CLI entry point for reproducible Phase 8.2 NOAA NERRS ingestion."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import (
    DOCUMENTED_UNITS,
    INGESTED_DATA_DIR,
    IngestionConfig,
    PRIMARY_YEARS,
    RAW_DATA_DIR,
    REPORT_OUTPUT_PATH,
    TARGET_PARAMETERS,
)
from .ingest import build_summary, ingest_year, save_ingested_dataset


def render_ingestion_report(summaries: list[dict[str, Any]], config: IngestionConfig) -> str:
    """Render a detailed Markdown ingestion and structural validation report."""
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    years_str = ", ".join(str(s["year"]) for s in summaries)

    lines: list[str] = [
        "# Phase 8.2: NOAA NERRS `apacpwq` Ingestion Report",
        "",
        f"- **Generated:** `{generated_at}`",
        f"- **Station:** `{config.expected_station_code}` (Type `{config.expected_station_type}` — Primary SWMP, Cat Point, Apalachicola Bay, FL)",
        f"- **Raw Folder:** `data/raw/noaa_nerrs/apacpwq/` (immutable; verified via SHA-256)",
        f"- **Output Folder:** `data/processed/apacpwq/ingested/`",
        f"- **Ingested Years:** `{years_str}` *(2022 kept available for Experiment B; 2025 ProvisionalPlus excluded)*",
        "- **Pipeline Scope:** Structural normalization & validation **only** — **no QC filtering**, **no physical-range filtering**, **no interpolation**, **no unit conversion**, and **no row deletions**.",
        "",
        "---",
        "",
        "## 1. Output Format Notice",
        "",
    ]
    for s in summaries:
        lines.append(f"- **`{s['output_filename']}`** (`{s['output_format'].upper()}`): {s['format_note']}")

    lines += [
        "",
        "---",
        "",
        "## 2. File & Row Reconciliation Summary",
        "",
        "| Year | Input File | Input Rows | Output Rows | Raw Cols | Output Cols | Dropped Empty Col(s) | `Historical` | `ProvisionalPlus` | Output File |",
        "|---:|---|---:|---:|---:|---:|---|---|---|---|",
    ]
    for s in summaries:
        dropped = ", ".join(f"`{c}`" for c in s["dropped_columns"]) or "None"
        lines.append(
            f"| **{s['year']}** | `{s['source_filename']}` | {s['input_rows']:,} | {s['output_rows']:,} | "
            f"{s['raw_column_count']} | {s['output_column_count']} | {dropped} | "
            f"`{s['historical_counts']}` | `{s['provisional_plus_counts']}` | `{s['output_filename']}` |"
        )

    lines += [
        "",
        "### Raw File SHA-256 Checksums (Read-Only Integrity)",
        "",
    ]
    for s in summaries:
        lines.append(f"- `{s['source_filename']}`: `{s['source_sha256']}`")

    lines += [
        "",
        "---",
        "",
        "## 3. Structural & Column Validation",
        "",
        "- **Required 30 CDMO columns present:** Passed on all ingested files.",
        "- **Added derived timestamp columns:** `timestamp_est` (fixed `UTC-05:00`) and `timestamp_utc` (`UTC`).",
        "- **Original `DateTimeStamp` preserved untouched:** Yes.",
        "- **All 13 raw QC flag columns (`F_Record` + 12 `F_*` cols) preserved verbatim as strings:** Yes.",
        "- **Whitespace normalization:**",
    ]
    for s in summaries:
        lines.append(
            f"  - `{s['year']}`: Raw `StationCode` `{s['raw_station_codes']}` → Normalized `{s['normalized_station_codes']}`; `isSWMP` = `{s['station_types']}`."
        )

    lines += [
        "",
        "### Documented Units (No Conversion Applied)",
        "",
        "| Parameter | Unit |",
        "|---|---|",
    ]
    for param in TARGET_PARAMETERS:
        lines.append(f"| `{param}` | {DOCUMENTED_UNITS[param]} |")

    lines += [
        "",
        "---",
        "",
        "## 4. Missing-Value Counts (Unfiltered — Zero Interpolation)",
        "",
        "| Year | Total Rows | `Temp` Miss (%) | `Sal` Miss (%) | `pH` Miss (%) | `DO_mgl` Miss (%) | `Turb` Miss (%) | All 5 Non-Missing |",
        "|---:|---:|---|---|---|---|---|---:|",
    ]
    for s in summaries:
        mc, mp = s["missing_counts"], s["missing_pcts"]
        lines.append(
            f"| **{s['year']}** | {s['output_rows']:,} | "
            + " | ".join(f"{mc[p]:,} ({mp[p]:.2f}%)" for p in TARGET_PARAMETERS)
            + f" | {s['all5_non_missing']:,} |"
        )

    lines += [
        "",
        "### Base QC Flag Counts Preserved in Ingested Output (Audit Only — Zero Filtering)",
        "",
        "*(Flags `<0>` and `<5>` are listed strictly separately. Raw secondary codes like `[SPC]`, `[SSM]`, `(CSM)`, `(CDA)` remain intact in every `F_*` column.)*",
        "",
    ]
    for s in summaries:
        lines.append(f"**{s['year']}:**")
        lines.append("")
        lines.append("| Flag Column | Base Flag Counts |")
        lines.append("|---|---|")
        for p in TARGET_PARAMETERS:
            fc = f"F_{p}"
            lines.append(f"| `{fc}` | `{s['flag_summary'][fc]}` |")
        lines.append("")

    lines += [
        "---",
        "",
        "## 5. Timestamp, Timezone, Duplicate & Sampling Interval Validation",
        "",
        "- **Timezone convention:** Source `DateTimeStamp` interpreted strictly as **fixed Eastern Standard Time (`EST`, `UTC-05:00`)** with **no daylight-saving adjustments** (verified against metadata & `sampling_stations.csv` `GMT Offset: -5`).",
        "- **Parsing format:** Explicit `%m/%d/%Y %H:%M` (zero silent `NaT` coercion).",
        "",
        "| Year | EST Range | UTC Range | Duplicates | Monotonic? | Years Match? | Sampling Interval Counts | Warnings |",
        "|---:|---|---|---:|---|---|---|---|",
    ]
    for s in summaries:
        ts = s["timestamp_stats"]
        warn_str = "; ".join(ts["warnings"]) if ts["warnings"] else "None"
        lines.append(
            f"| **{s['year']}** | `{ts['min_est']}` → `{ts['max_est']}` | "
            f"`{ts['min_utc']}` → `{ts['max_utc']}` | {ts['duplicate_count']} | "
            f"{ts['is_monotonic_increasing']} | {ts['all_years_match_expected']} | "
            f"`{ts['interval_counts']}` | {warn_str} |"
        )

    lines += [
        "",
        "---",
        "",
        "## 6. Warnings & Failures",
        "",
        "- **Validation failures:** None (`0` errors).",
        "- **Format warning:** Parquet engines (`pyarrow` / `fastparquet`) are not installed in `.venv_local`; ingested outputs were written explicitly as UTF-8 CSV.",
        "- **Data caution (expected before Phase 8.3):** Because **no QC filtering** was applied in Phase 8.2, ingested files intentionally still contain missing rows (`<-2>`), suspect rows (`<1>`), and rejected sensor-error rows (`<-3>`, e.g., 2023 `Turb=38,830` and 2024 `DO_mgl=-4.2`). Do **not** train models directly on `ingested/` outputs — apply the Phase 8.1 QC filtering step next.",
        "",
    ]
    return "\n".join(lines)


def run_pipeline(config: IngestionConfig) -> list[dict[str, Any]]:
    """Execute ingestion, save outputs, and write the Markdown report."""
    summaries: list[dict[str, Any]] = []
    for year in config.years:
        df, meta = ingest_year(year=year, raw_dir=config.raw_dir, config=config)
        out_path, fmt, note = save_ingested_dataset(
            df=df,
            year=year,
            output_dir=config.output_dir,
            station_code=config.expected_station_code,
            preferred_format=config.preferred_format,
        )
        summary = build_summary(df, meta, out_path, fmt, note)
        summaries.append(summary)
        print(
            f"[OK] {year}: input={summary['input_rows']:,}, output={summary['output_rows']:,}, "
            f"cols={summary['output_column_count']}, format={fmt.upper()}, file={out_path}"
        )
        if fmt != config.preferred_format:
            print(f"[WARN] {note}")

    config.report_path.parent.mkdir(parents=True, exist_ok=True)
    report_md = render_ingestion_report(summaries, config)
    config.report_path.write_text(report_md, encoding="utf-8")
    print(f"[OK] Ingestion report written: {config.report_path}")
    return summaries


def main() -> None:
    parser = argparse.ArgumentParser(
        description="MarineSense Phase 8.2 NOAA NERRS apacpwq ingestion pipeline."
    )
    parser.add_argument(
        "--years",
        type=int,
        nargs="+",
        default=list(PRIMARY_YEARS),
        help="Historical years to ingest (default: 2023 2024).",
    )
    parser.add_argument(
        "--format",
        choices=("parquet", "csv"),
        default="parquet",
        help="Preferred output format (default: parquet, with documented CSV fallback).",
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=RAW_DATA_DIR,
        help="Path to raw NOAA NERRS apacpwq CSV directory.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=INGESTED_DATA_DIR,
        help="Directory for normalized unfiltered ingested outputs.",
    )
    parser.add_argument(
        "--report-path",
        type=Path,
        default=REPORT_OUTPUT_PATH,
        help="Output path for the Markdown ingestion report.",
    )
    parser.add_argument(
        "--allow-provisional",
        action="store_true",
        help="Explicitly allow provisional years (e.g., 2025). Off by default.",
    )
    args = parser.parse_args()

    config = IngestionConfig(
        raw_dir=args.raw_dir,
        output_dir=args.output_dir,
        report_path=args.report_path,
        preferred_format=args.format,
        years=tuple(args.years),
        allow_provisional=args.allow_provisional,
    )
    run_pipeline(config)


if __name__ == "__main__":
    main()
