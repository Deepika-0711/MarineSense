# Phase 8.2: NOAA NERRS `apacpwq` Ingestion Report

- **Generated:** `2026-12-23 12:25:07 UTC`
- **Station:** `apacpwq` (Type `P` — Primary SWMP, Cat Point, Apalachicola Bay, FL)
- **Raw Folder:** `data/raw/noaa_nerrs/apacpwq/` (immutable; verified via SHA-256)
- **Output Folder:** `data/processed/apacpwq/ingested/`
- **Ingested Years:** `2023, 2024` *(2022 kept available for Experiment B; 2025 ProvisionalPlus excluded)*
- **Pipeline Scope:** Structural normalization & validation **only** — **no QC filtering**, **no physical-range filtering**, **no interpolation**, **no unit conversion**, and **no row deletions**.

---

## 1. Output Format Notice

- **`apacpwq_2023_ingested.csv`** (`CSV`): Parquet engines (pyarrow, fastparquet) are NOT installed in .venv_local; explicitly saved as UTF-8 CSV without changing values or QC strings.
- **`apacpwq_2024_ingested.csv`** (`CSV`): Parquet engines (pyarrow, fastparquet) are NOT installed in .venv_local; explicitly saved as UTF-8 CSV without changing values or QC strings.

---

## 2. File & Row Reconciliation Summary

| Year | Input File | Input Rows | Output Rows | Raw Cols | Output Cols | Dropped Empty Col(s) | `Historical` | `ProvisionalPlus` | Output File |
|---:|---|---:|---:|---:|---:|---|---|---|---|
| **2023** | `apacpwq2023.csv` | 35,040 | 35,040 | 31 | 32 | `Unnamed: 30` | `{1: 35040}` | `{1: 35040}` | `apacpwq_2023_ingested.csv` |
| **2024** | `apacpwq2024.csv` | 35,136 | 35,136 | 31 | 32 | `Unnamed: 30` | `{1: 35136}` | `{1: 35136}` | `apacpwq_2024_ingested.csv` |

### Raw File SHA-256 Checksums (Read-Only Integrity)

- `apacpwq2023.csv`: `bd64788fdac2f5796a2760c0320057a7a6daeeb5e3b8df2eefca02f3e3d8d74e`
- `apacpwq2024.csv`: `0404be1fa658356352852aad6f5df15b3d6d7d83cc08b9f99951f4306d376f1d`

---

## 3. Structural & Column Validation

- **Required 30 CDMO columns present:** Passed on all ingested files.
- **Added derived timestamp columns:** `timestamp_est` (fixed `UTC-05:00`) and `timestamp_utc` (`UTC`).
- **Original `DateTimeStamp` preserved untouched:** Yes.
- **All 13 raw QC flag columns (`F_Record` + 12 `F_*` cols) preserved verbatim as strings:** Yes.
- **Whitespace normalization:**
  - `2023`: Raw `StationCode` `['apacpwq  ']` → Normalized `['apacpwq']`; `isSWMP` = `['P']`.
  - `2024`: Raw `StationCode` `['apacpwq  ']` → Normalized `['apacpwq']`; `isSWMP` = `['P']`.

### Documented Units (No Conversion Applied)

| Parameter | Unit |
|---|---|
| `Temp` | °C |
| `Sal` | psu |
| `pH` | pH units |
| `DO_mgl` | mg/L |
| `Turb` | FNU (YSI EXO2 spec; legacy readme.rtf prose says NTU) |

---

## 4. Missing-Value Counts (Unfiltered — Zero Interpolation)

| Year | Total Rows | `Temp` Miss (%) | `Sal` Miss (%) | `pH` Miss (%) | `DO_mgl` Miss (%) | `Turb` Miss (%) | All 5 Non-Missing |
|---:|---:|---|---|---|---|---|---:|
| **2023** | 35,040 | 9 (0.03%) | 9 (0.03%) | 9 (0.03%) | 9 (0.03%) | 9 (0.03%) | 35,031 |
| **2024** | 35,136 | 674 (1.92%) | 674 (1.92%) | 674 (1.92%) | 674 (1.92%) | 674 (1.92%) | 34,462 |

### Base QC Flag Counts Preserved in Ingested Output (Audit Only — Zero Filtering)

*(Flags `<0>` and `<5>` are listed strictly separately. Raw secondary codes like `[SPC]`, `[SSM]`, `(CSM)`, `(CDA)` remain intact in every `F_*` column.)*

**2023:**

| Flag Column | Base Flag Counts |
|---|---|
| `F_Temp` | `{'-2': 9, '0': 35031}` |
| `F_Sal` | `{'-2': 9, '-3': 3528, '0': 28741, '1': 2762}` |
| `F_pH` | `{'-2': 9, '0': 33698, '1': 1333}` |
| `F_DO_mgl` | `{'-2': 9, '-3': 3528, '0': 31503}` |
| `F_Turb` | `{'-2': 9, '-3': 12, '0': 33082, '1': 1937}` |

**2024:**

| Flag Column | Base Flag Counts |
|---|---|
| `F_Temp` | `{'-2': 674, '-3': 3, '0': 34459}` |
| `F_Sal` | `{'-2': 674, '-3': 3, '0': 34459}` |
| `F_pH` | `{'-2': 674, '-3': 3, '0': 33110, '1': 1349}` |
| `F_DO_mgl` | `{'-2': 674, '-3': 391, '0': 33955, '1': 116}` |
| `F_Turb` | `{'-2': 674, '-3': 3, '0': 34458, '1': 1}` |

---

## 5. Timestamp, Timezone, Duplicate & Sampling Interval Validation

- **Timezone convention:** Source `DateTimeStamp` interpreted strictly as **fixed Eastern Standard Time (`EST`, `UTC-05:00`)** with **no daylight-saving adjustments** (verified against metadata & `sampling_stations.csv` `GMT Offset: -5`).
- **Parsing format:** Explicit `%m/%d/%Y %H:%M` (zero silent `NaT` coercion).

| Year | EST Range | UTC Range | Duplicates | Monotonic? | Years Match? | Sampling Interval Counts | Warnings |
|---:|---|---|---:|---|---|---|---|
| **2023** | `2023-01-01T00:00:00-05:00` → `2023-12-31T23:45:00-05:00` | `2023-01-01T05:00:00+00:00` → `2024-01-01T04:45:00+00:00` | 0 | True | True | `{'0 days 00:15:00': 35039}` | None |
| **2024** | `2024-01-01T00:00:00-05:00` → `2024-12-31T23:45:00-05:00` | `2024-01-01T05:00:00+00:00` → `2025-01-01T04:45:00+00:00` | 0 | True | True | `{'0 days 00:15:00': 35135}` | None |

---

## 6. Warnings & Failures

- **Validation failures:** None (`0` errors).
- **Format warning:** Parquet engines (`pyarrow` / `fastparquet`) are not installed in `.venv_local`; ingested outputs were written explicitly as UTF-8 CSV.
- **Data caution (expected before Phase 8.3):** Because **no QC filtering** was applied in Phase 8.2, ingested files intentionally still contain missing rows (`<-2>`), suspect rows (`<1>`), and rejected sensor-error rows (`<-3>`, e.g., 2023 `Turb=38,830` and 2024 `DO_mgl=-4.2`). Do **not** train models directly on `ingested/` outputs — apply the Phase 8.1 QC filtering step next.
