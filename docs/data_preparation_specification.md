# MarineSense — Scientific Data Preparation Specification (Phase 8.1)

- **Document Status:** Planning & Specification Only (pipeline **not yet implemented**)
- **Date:** 2026-12-23
- **Project Root:** `C:\Users\admin\projects\Marine_Water_Quality_Analysis`
- **Prerequisite Audit:** [noaa_nerrs_inspection.md](../data/inspection/noaa_nerrs_inspection.md) (Phase 7 read-only inspection)

> **Scope Rule:** This specification defines *exactly* how the future Phase 8.2 preprocessing pipeline must transform raw NOAA NERRS CDMO observations into auditable, leak-free, model-ready datasets. Original raw files in `data/raw/noaa_nerrs/apacpwq/` remain permanently immutable. No data cleaning, merging, model training, or Flask modifications are performed in Phase 8.1.

---

## 1. Data Source Specification

| Property | Primary Dataset (`Experiment A`) | Extended Dataset (`Experiment B`) | Excluded (Held Out) |
|---|---|---|---|
| **Source System** | NOAA NERRS CDMO (SWMP) | NOAA NERRS CDMO (SWMP) | NOAA NERRS CDMO (SWMP) |
| **Reserve / Station** | Apalachicola Bay Reserve, FL — Cat Point (`apacpwq`, Primary `isSWMP=P`) | Same (`apacpwq`) | Same (`apacpwq`) |
| **Location / Coordinates** | `29°42'7.63574"N; 84°52'48.8123"W` (`apawq01-12.24m.docx`) / `29.7021, -84.8802` (`sampling_stations.csv`) | Same | Same |
| **Raw Folder** | `data/raw/noaa_nerrs/apacpwq/` | Same | Same |
| **Files** | `apacpwq2023.csv`, `apacpwq2024.csv` | `apacpwq2022.csv`, `apacpwq2023.csv`, `apacpwq2024.csv` | `apacpwq2025.csv` |
| **Authentication Status** | **`Historical=1`, `ProvisionalPlus=1`** (finalized tertiary QA/QC) | **`Historical=1`, `ProvisionalPlus=1`** | **`Historical=0`, `ProvisionalPlus=1`** (`ProvisionalPlus` only — **excluded**) |
| **Raw Row Count** | `70,176` (`35,040` + `35,136` leap year) | `105,216` (`35,040` + `35,040` + `35,136`) | `35,040` |
| **Strict Clean Rows (All 5, Flag `<0>`)** | **`58,073`** (`25,468` in 2023 + `32,605` in 2024) | **`83,752`** (`25,679` + `25,468` + `32,605`) | `26,698` *(0 clean in Aug 2025)* |
| **Citation Requirement** | NERRS SWMP citation (`doi:10.25921/vw8a-8031`) | Same | Same |

- **Legacy synthetic & mock datasets (`data/sample_data.csv.csv`, `data/cleaned_marine_water_quality.csv`, `data/marine_water_quality.csv`, etc.):** Permanently **forbidden** from being merged into any real training, validation, or testing dataset.
- **`data/noaa_marine_water_quality.csv.csv` (legacy ERDDAP export):** **Excluded** (0 valid `pH_sw`, `DOXY`, and `NTU` rows; unrelated station/mooring schema).

---

## 2. Model Variable Definitions, Units & Exclusions

### Selected Model Variables (YSI EXO2 Sondes, 2022–2025)

| Role | Raw CDMO Column | Canonical Pipeline Name* | Unit | Sensor / Model (`apawq01-12.24m.docx`) | Manufacturer Range | Accuracy |
|---|---|---|---|---|---|---|
| Input | `Temp` | `Temp` | `°C` | Wiped thermistor (`599827`) | `-5 to 50 °C` | `±0.2 °C` |
| Input | `Sal` | `Sal` | `psu` | Wiped 4-electrode cell (`599827`, from Cond + Temp) | `0 to 70 ppt` | `±2%` or `0.2 ppt` |
| Input | `pH` | `pH` | `pH units` | Glass combination electrode (`599701` or `599702`) | `0 to 14` | `±0.1` (±10° cal) / `±0.2` full |
| Input | `Turb` | `Turb` | **`FNU`** | Optical 90° scatter (`599101-01`) | `0 to 4000 FNU` | `0.3 FNU` or `±2%` (0–999) |
| **Target** | **`DO_mgl`** | **`DO_mgl`** | **`mg/L`** | Optical probe (`599100-01`, from DO%, Temp, Sal) | `0 to 50 mg/L` | `±0.1 mg/L` or `±1%` (0–20) |

*\*Compatibility note:* Canonical CDMO names (`Temp`, `Sal`, `pH`, `DO_mgl`, `Turb`) avoid silently conflating estuarine surface-bottom/fixed-sonde measurements with open-ocean satellite terms (`SST`, `SSS`). Any future mapping to MarineSense's web UI labels (`SST`/`SSS`/`pH_sw`/`DOXY`/`NTU`) must happen explicitly in a documented UI/inference adapter — **never** by renaming `FNU` to `NTU` without documenting the sensor unit.

### Explicitly Excluded Variables (and Why)

| Excluded Column(s) | Reason for Exclusion |
|---|---|
| **`DO_Pct`** *(dissolved oxygen % saturation)* | **Direct target leakage.** Per `apawq01-12.24m.docx`, `DO_mgl` is *mathematically calculated from `DO_Pct`, `Temp`, and `Sal`*. Passing `DO_Pct` as an input allows a model to invert the solubility equation instead of predicting dissolved oxygen from independent water parameters, producing artificially near-1.0 R² scores and failing completely in real-world deployments lacking a DO probe. |
| **`SpCond`** *(specific conductivity, mS/cm)* | **Near-perfect collinearity / derived leakage with `Sal`.** Per `apawq01-12.24m.docx`, `Sal` is *calculated directly from conductivity and temperature*. Including both `SpCond` and `Sal` injects redundant information, destabilizes feature attribution / SHAP explanations, and creates mismatched expectations with the 4-input prediction interface. |
| `Depth`, `cDepth`, `Level`, `cLevel` | Discontinued/inconsistent across years (`Depth`/`cDepth` empty after early 2022; `Level`/`cLevel` affected by barometric offsets and missing blocks). Excluded from the baseline 4-feature model; may be studied separately in future feature experiments. |
| `ChlFluor` | 100% missing (`0` valid rows) across all 4 years (2022–2025). |
| `Unnamed: 30` | Artifact created by trailing commas at the end of every CDMO CSV line (zero data). |

> **Scientific Note on `Temp` and `Sal`:** Because `DO_mgl` depends physically on oxygen solubility (a function of `Temp` and `Sal`), using `Temp` and `Sal` as predictors is **legitimate domain modeling** — they remain available when no DO sensor is installed, and biological/physical disequilibrium (photosynthesis, respiration, mixing) creates the residual variation captured alongside `pH` and `Turb`.

---

## 3. Strict Quality Control (QC) Filtering Policy

Every raw row must be assigned an explicit **disposition status** (`ACCEPTED_CLEAN`, `QUARANTINED_FLAG1`, `REJECTED_MISSING`, `REJECTED_QC`, `REJECTED_FLAG5_REVIEW`, `REJECTED_PHYSICAL`, or `REJECTED_OTHER_FLAG`) and **never silently dropped**.

### Flag-Level Rules (Base Numeric Flag Parsed from `<N>`)

| Base Flag | CDMO Meaning | Pipeline Disposition | Rationale |
|---:|---|---|---|
| **`<0>`** | Passed initial QA/QC checks | **ACCEPT** *(only if **all 5** target columns are non-missing **and** have base flag `0`, and pass physical bounds)* | Strict baseline training & evaluation quality tier. |
| **`<1>`** | Suspect data | **QUARANTINE (separate file)** | Do **not** include in primary regression training or clean test sets. Retain separately for future anomaly-detection benchmarking and robustness experiments. |
| **`<5>`** | Corrected data | **NEVER equate to `<0>` — isolate separately** | Measured count across `F_Temp`, `F_Sal`, `F_pH`, `F_DO_mgl`, and `F_Turb` is **`0`** in 2022–2025 (only `F_Level` in 2022 used `<5>`). If `<5>` appears in future downloads, route to a dedicated review file (`corrected_flag5/`) and explicitly evaluate before deciding whether to use. |
| **`<-2>`** | Missing data | **REJECT → audit dataset** | No interpolation allowed in the baseline scientific pipeline. |
| **`<-3>`** | Rejected due to QA/QC | **REJECT → audit dataset** | Captures verified failures (e.g., `2023` `Turb=38,830 [STS]`, `2024` `DO=-4.2 [SSM]`, `2025` `Temp=-99 / pH=17.5 / DO=69.4 [GPF]`). |
| **`<-4>`, `<-5>`** | Outside low/high sensor range | **REJECT → audit dataset** | Hardware-confirmed out-of-range measurements (`0` rows in 2022–2025). |
| **`<-1>`, `<2>`, `<3>`, `<4>`** | Not collected / reserved / calculated / pre-auto QA/QC | **REJECT → audit dataset** | Not valid primary sensor observations (`0` rows on target 5 params in 2022–2025). |

### Secondary Code Handling (Do Not Discard Legitimate Extreme Events)
- **`<0> (CDA)`** (*DO hypoxia, `<3 mg/L`*; e.g., `105` rows in 2024): **KEEP** in the clean dataset. Genuine hypoxia events passed QA/QC and are scientifically vital for coastal monitoring and anomaly detection.
- **`<0> (CSM)`** (*see metadata*; e.g., `3,288` rows in `F_Turb` in 2024 around the turbidity standard change): **KEEP** in the clean dataset, **preserve raw `F_Turb` string**, and attach a boolean indicator column `flag_turb_cal_transition_2024` so sensitivity analyses can compare metrics with and without that period.
- **`<0> (CND)`, `(CDF)`, `(CRE)`, `(CWE)`, `(CMC)`**: Base flag is `0`; **KEEP** while preserving raw `F_*` strings and `F_Record` in the audit/processed columns for traceability (note `(CMC)` = maintenance/cleaning; optionally inspect during residual analysis).

### Audit Preservation Requirement
Every rejected or quarantined row must be written to a corresponding audit CSV containing: `source_file`, `source_row_number`, `DateTimeStamp`, `StationCode`, all 5 raw values, all 5 raw `F_*` strings (including secondary `[...]` / `(...)` codes), `F_Record`, `Historical`, `ProvisionalPlus`, and a human-readable `disposition_reason` column. Total count reconciliation must assert:
`raw_rows == accepted_clean + quarantined_flag1 + rejected_rows` (zero silent losses!).

---

## 4. Data Handling & Cleaning Rules (Phase 8.2 Specification)

1. **`StationCode` trailing spaces:**
   - Observed raw value: `'apacpwq  '` (2 trailing spaces).
   - Rule: Strip leading/trailing whitespace (`str.strip()`), normalize lowercase/canonical ID (`'apacpwq'`), and assert `unique == ['apacpwq']` (fail loudly if any unexpected station appears).
2. **Empty `Unnamed: 30` column:**
   - Caused by the trailing comma on every line of CDMO CSVs.
   - Rule: Verify programmatically that the trailing unnamed column contains **100% null values** before dropping it; fail loudly if it contains unexpected data.
3. **Timestamp parsing:**
   - Raw format example: `01/01/2023 0:00` (`MM/DD/YYYY H:MM` / `HH:MM`).
   - Rule: Parse explicitly (`%m/%d/%Y %H:%M` with fallback check; zero coerced `NaT` allowed — fail or quarantine any unparseable row). Sort strictly ascending by timestamp.
4. **EST timezone handling:**
   - Verified in 2023 DOC, 2024 DOCX, 2025 DOCX, and `sampling_stations.csv` (`GMT Offset: -5`): all readings are **fixed Eastern Standard Time (`EST`, `UTC-05:00`)** with **no Daylight Saving Time shifts**.
   - Rule: Store **both** `timestamp_est` (offset `-05:00`, ISO-8601) and `timestamp_utc` (`timestamp_est + 5 hours`, ISO-8601 `Z`), using a fixed UTC-5 offset (`timezone(timedelta(hours=-5))`) — **never** `America/New_York`, which would wrongly apply DST shifts!
5. **Duplicate timestamps:**
   - Verified `0` duplicate timestamps across all 4 years (`2022–2025`).
   - Rule: Enforce strict uniqueness check on `(station_id, timestamp_utc)`. If duplicates appear in future files, **halt with an error** (or route all colliding rows to audit review) rather than silently keeping first/last.
6. **Missing observations:**
   - Verified partial missingness = `0` rows; all missing rows have all 5 parameters `NaN` with `<-2>`.
   - Rule: **Do NOT interpolate or impute** missing observations for regression training, testing, or reference statistics. Reject `<-2>` rows to the audit table and log contiguous missing blocks (`>15 min` durations, e.g., June 2022 `7.6 days` and Sept 2024 Hurricane Helene `6.9 days`) inside the data quality report.
7. **Physical range validation (no arbitrary thresholds!):**
   - Apply **only two non-arbitrary tiers** as defense-in-depth *after* QC flag filtering:
     - **Physical definition bounds:** `pH ∈ [0, 14]`, `Turb >= 0`, `DO_mgl >= 0`, `Sal >= 0`.
     - **YSI EXO2 manufacturer sensor limits** (cited from `apawq01-12.24m.docx` Section II-9): `Temp ∈ [-5, 50] °C`, `Sal ∈ [0, 70] psu`, `pH ∈ [0, 14]`, `DO_mgl ∈ [0, 50] mg/L`, `Turb ∈ [0, 4000] FNU`.
   - Rows failing either check are routed to `rejected_physical` with exact reason logged (never silently clipped/winsorized).
   - **No arbitrary site-specific cutoffs** (such as capping `Turb < 50` or `DO_mgl < 12`) may be used to drop valid `<0>` observations without peer-reviewed/agency citations.
   - **Separate from row cleaning:** Empirical **training-set distribution bounds** (`min`, `max`, `p1`, `p99`, `mean`, `std`) are computed *strictly on the training split* and saved to `dataset_metadata.json` solely for **out-of-distribution (OOD) warnings** in the web UI.
8. **Sensor metadata & `FNU` vs `NTU` documentation:**
   - Verified `apacpwq` used **YSI EXO2** across all 2022–2025 deployments.
   - Record `Turb` unit canonically as **`FNU`** (matching EXO2 sensor spec `599101-01`). Explicitly document in `dataset_metadata.json` that legacy `readme.rtf` (2011) and Section I-4 prose still informally mention `"NTU"`. Never silently mix `NTU` (pre-2015 YSI 6600) and `FNU` (EXO2) data without recording `sensor_model` and `turbidity_unit` per row.
9. **2024 turbidity calibration standard reformulation:**
   - Per `apawq01-12.24m.docx`:
     - `2024-07-24 07:30` to `2024-08-20 07:15` (EST): calibrated with old YSI 124 NTU/FNU standard, post-deployment checked in new formulation.
     - `2024-08-22 10:00` to `2024-09-23 11:45` (EST): calibrated with newly formulated YSI 124 NTU/FNU standard (metadata states *"The data seemed unaffected by the change"*; verify full window dates directly from `apawq01-12.24m.docx` during Phase 8.2 implementation!).
   - Rule: Keep all `<0>` rows from this period, add metadata column `turb_cal_std_version` (`"legacy_124"` / `"post_cal_new_124"` / `"new_124"` / `"unverified_after_transition"` — **do not guess** beyond exact documented dates!), and require a **sensitivity evaluation** comparing 2024 test error inside vs outside this window.

---

## 5. Chronological Data Splitting Experiments

Random `train_test_split()` is **strictly prohibited** because 15-minute estuarine readings are heavily autocorrelated — random splitting would leak near-duplicate adjacent timestamps across train and test and dramatically overstate performance.

| Experiment | Training Split | Test Split | Clean Rows (`Train` / `Test`) | Advantages | Limitations |
|---|---|---|---:|---|---|
| **Experiment A** *(Primary 2-year benchmark)* | **2023** (`Historical=1`) | **2024** (`Historical=1`) | `25,468` / `32,605` *(58,073 total)* | • Both years are **all-12-month** clean coverage.<br>• Simplest, cleanest 1-year → 1-year forward generalization test.<br>• No June/July missing-season gap in training (unlike 2022). | • Model sees only **one seasonal cycle** (risk of overfitting to 2023's specific salinity/rain/weather regime, e.g., Hurricane Idalia).<br>• Year-to-year climate variability cannot be averaged across training years. |
| **Experiment B** *(Extended 3-year benchmark)* | **2022–2023** (`Historical=1`) | **2024** (`Historical=1`) | `51,147` / `32,605` *(83,752 total)* | • **Doubles training volume** (~2× more clean observations).<br>• Exposes models to **two distinct annual regimes** (2022 Hurricane Ian + dry summer vs 2023 Hurricane Idalia + wet/low-salinity events).<br>• Identical `2024` test set enables **direct apples-to-apples comparison** with Experiment A! | • `2022` has **`0` clean flag-`<0>` rows in June and July** (so summer diversity still comes primarily from 2023).<br>• Longer training time (especially for KernelSHAP / SVR with 51k rows — RBF SVR scales $O(n^2\text{–}n^3)$!). |

### Boundary Embargo / Leakage Control
- `2023-12-31 23:45 EST` and `2024-01-01 00:00 EST` are only **15 minutes apart**.
- **Rule:** Evaluate with an explicit **temporal buffer / embargo** (candidate: drop the first/last **24–72 hours** around the year boundary in training or test — exact duration to be locked and documented before training in Phase 8.3). Because `2024` has `32,605` clean rows, a 72-hour buffer removes `< 1%` of test rows while eliminating immediate boundary autocorrelation.

---

## 6. Data Leakage Prevention Checklist

Before any model trains in Phase 8.3, verify all 8 invariants:
1. `DO_Pct` and `SpCond` are **absent** from all feature matrices `X`.
2. Every scaler (`StandardScaler`), outlier detector (`IsolationForest`), and feature statistic is `.fit()` **exclusively on the training split** — never on combined 2022–2024 or 2023–2024 data.
3. `test_data` (2024) is **never** used for hyperparameter tuning, feature selection, or early stopping (use **expanding-window / quarterly blocked cross-validation inside the training year(s)** for tuning!).
4. Anomaly detection (`IsolationForest`) is evaluated on held-out 2024 clean rows AND separately tested against quarantined `flag 1` / `flag -3` rows (never evaluated only on its own training set).
5. SHAP explanations are computed on a **representative stratified/seasonal sample of the 2024 test set** (not `train_data`!).
6. No interpolation bridges across train/test boundaries or large gaps.
7. Zero timestamp overlap (`max(train.timestamp_utc) < min(test.timestamp_utc)` minus optional embargo).
8. Legacy synthetic datasets and `2025` (`ProvisionalPlus`) never touch primary training or test files.

---

## 7. Validation Strategy (Beyond Naive 15-Minute Metrics)

1. **Primary metrics (on held-out 2024):** `MAE`, `RMSE`, `R²`, plus comparison against two baselines:
   - Naive mean baseline (`DummyRegressor(strategy="mean")`).
   - *(Recommended physics baseline in modeling phase)*: Theoretical **dissolved oxygen equilibrium solubility** computed from `Temp` and `Sal` alone — proves whether ML + `pH` + `Turb` truly improves over pure chemistry!
2. **Seasonal / monthly breakdown:** Report `MAE` and `RMSE` per calendar month in `2024` (catches summer hypoxia or winter cold-water failures masked by annual averages).
3. **Calibration-transition sensitivity check:** Compare `2024` metrics *including* vs *excluding* the documented Jul–Sep 2024 turbidity calibration-standard transition window.
4. **Autocorrelation-robust check (resampling):** Report metrics on **hourly** and **daily aggregated** test series (alongside 15-min) so evaluators see performance independent of high-frequency smoothness.
5. **Hypoxia (`DO_mgl < 3 mg/L`, `<0> (CDA)`) error check:** Report error specifically on low-oxygen events (`105` rows in 2024), which carry the highest ecological risk.
6. **Extreme-value / `flag 1` robustness test:** Run trained models and `IsolationForest` separately against quarantined `flag 1` (`apacpwq` suspect readings) and known `<-3>` faults to measure anomaly-detection recall without contaminating clean regression scores.
7. **Experiment A vs B comparison:** Evaluate both on the **exact same 2024 test set** to quantify whether adding 2022 actually helps generalization.

---

## 8. Proposed Output Directory Structure (Future Phase 8.2)

*(Not created yet — specification only. Existing `data/raw/noaa_nerrs/apacpwq/` and legacy synthetic files stay untouched.)*

```text
data/
├── raw/
│   └── noaa_nerrs/
│       └── apacpwq/                        # IMMUTABLE original CDMO downloads (2022–2025 + DOC/DOCX/RTF)
├── inspection/
│   └── noaa_nerrs_inspection.md            # Phase 7 read-only inspection report (exists)
├── processed/
│   └── apacpwq/
│       ├── apacpwq_clean_2022_2024.csv     # All-5 flag <0> + physical pass (with EST/UTC, raw F_*, cal flag)
│       ├── apacpwq_clean_2023_2024.csv     # Subset view or filtered copy for Experiment A
│       ├── apacpwq_flag1_suspect_2022_2024.csv   # Quarantined <1> rows (anomaly/robustness experiments)
│       └── apacpwq_flag5_corrected_2022_2024.csv # Only written if <5> rows ever appear (0 expected here)
├── rejected/
│   └── apacpwq/
│       └── apacpwq_rejected_audit_2022_2024.csv  # Every <-2>, <-3>, <-4>, <-5>, physical-fail row w/ reason
├── metadata/
│   └── apacpwq/
│       ├── dataset_metadata.json           # Source, station, coords, EST/UTC, EXO2 specs, FNU note, OOD train bounds
│       └── calibration_events.json         # Documented 2022–2024 events (Jun 2022 gap, Helene, Aug 2024 turb std)
├── reports/
│   └── data_quality/
│       ├── cleaning_audit_summary.md       # Reconciliation table (raw == clean + flag1 + rejected)
│       └── missing_blocks_summary.csv      # Contiguous outage log & monthly clean-count matrix
└── model_ready/
    └── apacpwq/
        ├── exp_a_2023_train_2024_test/
        │   ├── train.csv                   # Columns: timestamp_utc, Temp, Sal, pH, Turb, DO_mgl
        │   └── test.csv
        └── exp_b_2022_2023_train_2024_test/
            ├── train.csv                   # Columns: timestamp_utc, Temp, Sal, pH, Turb, DO_mgl
            └── test.csv
```

*(Naming convention keeps real `apacpwq` artifacts strictly isolated from legacy synthetic CSVs in `data/`.)*

---

## 9. Known Limitations & Unresolved Scientific Questions

### Known Limitations
1. **Single-station scope:** `apacpwq` represents one subtropical Gulf Coast oyster-bar estuary (`Apalachicola Bay, FL`). Models trained here cannot be claimed to generalize to other estuaries, open oceans, or Indian coastal waters without multi-station validation.
2. **2022 summer gap:** `2022` has zero clean flag-`<0>` rows in June and July (limits summer coverage in Experiment B's added year).
3. **2024 Hurricane Helene outage:** `6.9`-day gap (`2024-09-24` to `2024-10-01`) means extreme hurricane conditions are absent from clean test records.
4. **Compute scaling for SVR:** With `25k–51k` rows (vs `24` synthetic rows), RBF-kernel `SVR` becomes slow ($O(n^2\text{–}n^3)$ memory/time). Modeling phase may need subsampling, `hourly` aggregation, or tree/gradient-boosting models (`RandomForest`, `HistGradientBoosting`, `XGBoost`) — decision deferred to Phase 8.3.
5. **Derived `DO_mgl` & `Sal` metadata nuance:** Sonde reports `DO_mgl` rounded to `0.1 mg/L` in CSV exports (check precision vs EXO2 spec resolution `0.01 mg/L` — observed CSV rows show 1 decimal place like `7.9`, `8.0`!) and calculates it from `DO_Pct`, `Temp`, and `Sal`.
6. **Legacy `readme.rtf` lag:** `readme.rtf` is dated 2011 and describes pre-EXO2 (`NTU`) sondes; annual DOC/DOCX files override it.

### Unresolved Scientific Questions (Decide Before Modeling / UI Integration)
1. **Should modeling use native `15-minute` cadence or `hourly` aggregates?** Hourly reduces autocorrelation and speeds up SVR/SHAP ~16×, while 15-minute preserves brief hypoxia/turbidity spikes — compare both or decide explicitly before Phase 8.3.
2. **Exact embargo buffer duration** at the `2023 → 2024` split boundary (`24 h`, `48 h`, or `72 h`?).
3. **Exact full date span of 2024 turbidity calibration transitions** across all Cat Point deployments (verify every deployment table row in `apawq01-12.24m.docx` during Phase 8.2 implementation).
4. **Whether `(CMC)` (*maintenance/cleaning*) rows flagged `<0>`** introduce brief post-swap stabilization noise (inspect during Phase 8.2/8.3 residual analysis).
5. **Exact pH measurement scale (`NBS` vs `total scale`)** — calibration uses `pH 7` and `pH 10` buffers (typically NBS scale for YSI glass electrodes, **exact scale label not yet verified verbatim** in the DOC/DOCX excerpt).
6. **Official environmental/ecological interpretation thresholds** for the Flask UI (e.g., EPA / Florida DEP / NOAA estuarine DO hypoxia `< 2` vs `< 3` vs `< 5 mg/L` criteria, turbidity criteria) — must be sourced from cited agency standards rather than sample min/max.
7. **Schema mapping between canonical `apacpwq` names (`Temp`, `Sal`, `pH`, `Turb`, `DO_mgl`, `FNU`) and existing web UI names (`SST`, `SSS`, `pH_sw`, `NTU`, `DOXY`, `mg/L`)** — decide whether to update UI labels to match coastal estuarine terminology accurately.
8. **Role of `2025` (`ProvisionalPlus`)** — leave excluded until CDMO publishes `Historical=1`, or test strictly as an *unauthenticated external stress test* later?
9. **Meaning of `GCS` secondary code** (seen only in `F_cLevel` in 2025, not on the 5 target parameters) — confirm in updated CDMO QA/QC documentation.
