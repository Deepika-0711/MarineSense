# Phase 7: NOAA NERRS CDMO Real Data Quality Inspection (`apacpwq`)

- **Inspection Date:** 2026-12-23
- **Mode:** Strictly **read-only**. No raw CSV, DOC, DOCX, RTF, or station files were modified, renamed, merged, cleaned, interpolated, or deleted. No unit conversions were performed. No models were trained and `app.py` was not touched.
- **Data Folder Inspected:** `data/raw/noaa_nerrs/apacpwq/`
- **Station:** `apacpwq` (`apacpwq-p`, Primary SWMP Water Quality station — Cat Point, Apalachicola Bay Reserve, Florida)

> **Key Distinction:** Every count, percentage, correlation, and metadata quote below was measured directly from the downloaded files in `data/raw/noaa_nerrs/apacpwq/`. Any item that could not be verified from those files is explicitly marked **Not verified**.

---

## 1. File Verification & Data Authentication Status

### All 11 Downloaded Files

| Filename | Size (bytes) | Last Modified (File) | Type / Role | Year | QA/QC Status |
|---|---:|---|---|---:|---|
| `apacpwq2022.csv` | 5,690,787 | 2026-12-23 | Water quality data CSV | 2022 | **Historical** (`Historical=1`, `ProvisionalPlus=1` on all 35,040 rows) |
| `apacpwq2023.csv` | 5,618,170 | 2026-12-23 | Water quality data CSV | 2023 | **Historical** (`Historical=1`, `ProvisionalPlus=1` on all 35,040 rows) |
| `apacpwq2024.csv` | 5,557,028 | 2026-12-23 | Water quality data CSV | 2024 | **Historical** (`Historical=1`, `ProvisionalPlus=1` on all 35,136 rows) |
| `apacpwq2025.csv` | 5,569,577 | 2026-12-23 | Water quality data CSV | 2025 | **ProvisionalPlus** (`Historical=0`, `ProvisionalPlus=1` on all 35,040 rows) |
| `apawq01-12.22m.doc` | 464,896 | 2025-10-17 | Annual metadata (`Latest Update: October 14, 2025`) | 2022 | Authenticated metadata |
| `apawq01-12.23m.doc` | 608,256 | 2025-10-17 | Annual metadata (`Latest Update: 10/14/2025`) | 2023 | Authenticated metadata |
| `apawq01-12.24m.docx` | 134,032 | 2026-07-02 | Annual metadata (`Latest Update: 07/02/2026`) | 2024 | Authenticated metadata |
| `apawq01-12.25m.prov.doc` | 5,554,176 | 2026-01-21 | Provisional metadata (`Latest Update: 01/20/2025`* — older draft) | 2025 | **Provisional** (explicitly states subject to change) |
| `apawq01-12.25m.prov.docx` | 816,084 | 2026-04-10 | Provisional metadata (`Latest Update: 04/10/2026` — newer draft) | 2025 | **Provisional** (explicitly states subject to change) |
| `readme.rtf` | 136,168 | 2011-10-05 | CDMO general README (legacy 2011 doc) | — | Reference guide (pre-dates EXO2 upgrade) |
| `sampling_stations.csv` | 125,375 | 2026-12-23 | NERRS station registry (370 rows) | — | Contains `apacpwq` (row 12) and `apacpnut` (row 11) |

*\*Note on `apawq01-12.25m.prov.doc`: Header literally prints `Latest Update: 01/20/2025`, likely a year-typo for `01/20/2026` given the file's `2026-01-21` modification date and the newer `04/10/2026` `.docx` revision (exact author intent: **Not verified**).*

### Authentication Summary (`readme.rtf` Definitions)
- **Provisional** (`ProvisionalPlus=0`, `Historical=0`): Primary automated QA/QC only (out-of-range / missing). **0 rows** in 2022–2025.
- **ProvisionalPlus** (`ProvisionalPlus=1`, `Historical=0`): Reviewed by Reserve staff (secondary QA/QC), awaiting final tertiary CDMO authentication. **2025 only (35,040 rows).**
- **Historical** (`Historical=1`, `ProvisionalPlus=1`): Completed primary, secondary, and final tertiary CDMO QA/QC plus verified metadata. **2022, 2023, and 2024 (105,216 rows total).**

---

## 2. Data Structure (All 4 Yearly CSVs)

All four CSVs share the **exact same schema** (`30` named columns + `1` empty trailing-comma column parsed by pandas as `Unnamed: 30` = `31` total columns):

| File | Rows | Cols (incl. trailing comma) | `StationCode` (note trailing spaces!) | `isSWMP` | DateTimeStamp Range |
|---|---:|---:|---|---|---|
| `apacpwq2022.csv` | 35,040 | 31 | `'apacpwq  '` | `'P'` (all) | `2022-01-01 00:00:00` → `2022-12-31 23:45:00` |
| `apacpwq2023.csv` | 35,040 | 31 | `'apacpwq  '` | `'P'` (all) | `2023-01-01 00:00:00` → `2023-12-31 23:45:00` |
| `apacpwq2024.csv` *(leap year)* | 35,136 | 31 | `'apacpwq  '` | `'P'` (all) | `2024-01-01 00:00:00` → `2024-12-31 23:45:00` |
| `apacpwq2025.csv` | 35,040 | 31 | `'apacpwq  '` | `'P'` (all) | `2025-01-01 00:00:00` → `2025-12-31 23:45:00` |
| **Combined (2022–2025)** | **140,256** | **31** | `'apacpwq  '` | `'P'` | `2022-01-01 00:00:00` → `2025-12-31 23:45:00` |

**Exact 30 Named Column Headers:**
`StationCode`, `isSWMP`, `DateTimeStamp`, `Historical`, `ProvisionalPlus`, `F_Record`, `Temp`, `F_Temp`, `SpCond`, `F_SpCond`, `Sal`, `F_Sal`, `DO_Pct`, `F_DO_Pct`, `DO_mgl`, `F_DO_mgl`, `Depth`, `F_Depth`, `cDepth`, `F_cDepth`, `Level`, `F_Level`, `cLevel`, `F_cLevel`, `pH`, `F_pH`, `Turb`, `F_Turb`, `ChlFluor`, `F_ChlFluor` *(plus empty trailing column from trailing comma).*

- **Target 5 measurement columns:** `Temp`, `Sal`, `pH`, `DO_mgl`, `Turb`
- **Corresponding QC flag columns:** `F_Temp`, `F_Sal`, `F_pH`, `F_DO_mgl`, `F_Turb`
- **Parsing quirk:** `StationCode` has **two trailing spaces** (`'apacpwq  '`), and every row ends with a trailing comma (creating `Unnamed: 30` when read with `pandas.read_csv`).

### Auxiliary Column Non-Missing Counts (for context)

| Year | `SpCond` | `DO_Pct` | `Depth` | `cDepth` | `Level` | `cLevel` | `ChlFluor` |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2022 | 34,302 | 34,302 | 424 | 424 | 33,878 | 28,204 | 0 |
| 2023 | 35,031 | 35,031 | 0 | 0 | 35,031 | 31,492 | 0 |
| 2024 | 34,462 | 34,462 | 0 | 0 | 34,462 | 34,456 | 0 |
| 2025 | 35,025 | 35,025 | 0 | 0 | 31,571 | 31,551 | 0 |

*(Note: `ChlFluor` is 100% empty across all 4 years; `Depth`/`cDepth` were discontinued after early 2022 in favor of `Level`/`cLevel`.)*

---

## 3. Missing Data Analysis & Simultaneous Availability

In every year, **partial missingness = 0 rows** — whenever any of the 5 parameters is missing (`NaN`), all 5 are missing simultaneously (sonde removed or stopped logging).

| Year | Total Rows | `Temp` Non-Miss / Miss (%) | `Sal` Non-Miss / Miss (%) | `pH` Non-Miss / Miss (%) | `DO_mgl` Non-Miss / Miss (%) | `Turb` Non-Miss / Miss (%) | **All 5 Non-Missing** | **All 5 Flag `<0>` Only*** |
|---|---:|---|---|---|---|---|---|---|
| **2022** *(Hist)* | 35,040 | 34,302 / 738 (2.11%) | 34,302 / 738 (2.11%) | 34,302 / 738 (2.11%) | 34,302 / 738 (2.11%) | 34,302 / 738 (2.11%) | **34,302 (97.89%)** | **25,679 (73.28%)** |
| **2023** *(Hist)* | 35,040 | 35,031 / 9 (0.03%) | 35,031 / 9 (0.03%) | 35,031 / 9 (0.03%) | 35,031 / 9 (0.03%) | 35,031 / 9 (0.03%) | **35,031 (99.97%)** | **25,468 (72.68%)** |
| **2024** *(Hist)* | 35,136 | 34,462 / 674 (1.92%) | 34,462 / 674 (1.92%) | 34,462 / 674 (1.92%) | 34,462 / 674 (1.92%) | 34,462 / 674 (1.92%) | **34,462 (98.08%)** | **32,605 (92.80%)** |
| **2025** *(ProvPlus)* | 35,040 | 35,025 / 15 (0.04%) | 35,025 / 15 (0.04%) | 35,025 / 15 (0.04%) | 35,025 / 15 (0.04%) | 35,025 / 15 (0.04%) | **35,025 (99.96%)** | **26,698 (76.19%)** |

*\*Flag `<5>` (Corrected data) occurs **0 times** across `F_Temp`, `F_Sal`, `F_pH`, `F_DO_mgl`, and `F_Turb` in all 4 years (it only appears in `F_Level` in 2022: 18,561 rows).*

### Multi-Year Totals

| Combination | Total Rows | All 5 Non-Missing (%) | All 5 Flag `<0>` Only (%) |
|---|---:|---:|---:|
| **2022–2023** *(Historical)* | 70,080 | 69,333 (98.93%) | 51,147 (72.98%) |
| **2023–2024** *(Historical)* | 70,176 | 69,493 (99.03%) | **58,073 (82.75%)** |
| **2022–2024** *(All 3 Historical)* | 105,216 | 103,795 (98.65%) | **83,752 (79.60%)** |
| **2022–2025** *(incl. ProvisionalPlus)* | 140,256 | 138,820 (98.98%) | 110,450 (78.75%) |

### Descriptive Statistics — Raw Non-Missing vs Flag `<0>` Only

**Raw Non-Missing (shows uncleaned sensor errors preserved in raw CSVs):**

| Year | `Temp` (min / max / mean / std) | `Sal` (min / max / mean / std) | `pH` (min / max / mean / std) | `DO_mgl` (min / max / mean / std) | `Turb` (min / max / mean / std) |
|---|---|---|---|---|---|
| 2022 | 7.5 / 34.3 / 22.97 / 6.19 | 1.9 / 34.9 / 22.31 / 6.98 | 7.4 / 8.9 / 8.09 / 0.18 | 1.8 / 13.1 / 7.30 / 1.66 | 1.0 / **888.0** / 11.16 / 15.95 |
| 2023 | 12.1 / 33.5 / 23.42 / 5.74 | 0.1 / 34.8 / 21.32 / 8.97 | 7.4 / 8.4 / 8.02 / 0.12 | 2.3 / 11.7 / 7.21 / 1.24 | 1.0 / **38,830.0** / 17.97 / 287.76 |
| 2024 | 8.2 / 33.2 / 23.08 / 6.35 | 0.0 / 34.6 / 21.81 / 7.64 | 6.9 / 8.6 / 7.98 / 0.19 | **-4.2** / 13.1 / 7.07 / 1.88 | 2.0 / 272.0 / 12.88 / 14.69 |
| 2025 | **-99.0** / 33.6 / 23.06 / 6.38 | 0.0 / **44.2** / 22.49 / 6.57 | 7.0 / **17.5** / 8.04 / 0.21 | 0.8 / **69.4** / 7.43 / 1.81 | 1.0 / **23,489.0** / 11.83 / 127.13 |

**Confirmed extreme-value flags (all properly caught by QA/QC flag `<-3>`):**
- `2023` `Turb > 1000` (10 rows, max `38,830.0` at `06/20/2023 5:30`): all flagged **`<-3> [STS]`** (turbidity spike).
- `2024` `DO_mgl < 0` (386 rows, min `-4.2` starting `08/21/2024 0:45`): all flagged **`<-3> [SSM]`** (sensor malfunction; metadata confirms sonde swapped early on `08/28/2024` due to large negative DO readings).
- `2025` `05/01/2025 17:30` (1 row: `Temp=-99.0`, `Sal=44.2`, `pH=17.5`, `DO_mgl=69.4`): all flagged **`<-3> [GPF]`** (power failure / low battery).
- `2025` `Turb > 1000` (3 rows, max `23,489.0` at `06/02/2025 7:15`): all flagged **`<-3> [STS]`**.

**Strict Flag `<0>` Only (per parameter):**

| Year | `Temp` (min / max / mean / std) | `Sal` (min / max / mean / std) | `pH` (min / max / mean / std) | `DO_mgl` (min / max / mean / std) | `Turb` (min / max / mean / std) |
|---|---|---|---|---|---|
| 2022 | 7.5 / 34.3 / 22.97 / 6.19 | 1.9 / 34.9 / 22.54 / 7.07 | 7.4 / 8.7 / 8.08 / 0.17 | 1.9 / 13.1 / 7.34 / 1.66 | 1.0 / 398.0 / 11.13 / 15.19 |
| 2023 | 12.1 / 33.5 / 23.42 / 5.74 | 1.6 / 34.8 / 22.98 / 6.97 | 7.4 / 8.4 / 8.02 / 0.12 | 2.3 / 11.7 / 7.24 / 1.26 | 1.0 / 378.0 / 14.38 / 19.62 |
| 2024 | 8.2 / 33.2 / 23.09 / 6.35 | 0.9 / 34.6 / 21.81 / 7.64 | 6.9 / 8.6 / 7.97 / 0.18 | 1.4 / 13.1 / 7.20 / 1.51 | 2.0 / 272.0 / 12.88 / 14.69 |
| 2025 | 6.9 / 33.6 / 22.82 / 6.30 | 2.1 / 34.7 / 22.66 / 6.57 | 7.0 / 8.7 / 8.07 / 0.20 | 0.8 / 14.1 / 7.45 / 1.81 | 1.0 / 163.0 / 11.01 / 10.23 |

### Physical Correlation Sanity Check (All-5 Flag `<0>` Rows Only)

| Year (`n` clean) | `Temp` vs `DO_mgl` | `Sal` vs `DO_mgl` | `pH` vs `DO_mgl` | `Temp` vs `pH` | `Turb` vs `DO_mgl` |
|---|---:|---:|---:|---:|---:|
| **2022** (`n=25,679`) | **-0.833** | **-0.382** | +0.645 | -0.428 | +0.005 |
| **2023** (`n=25,468`) | **-0.770** | **-0.317** | +0.415 | -0.046 | -0.068 |
| **2024** (`n=32,605`) | **-0.783** | **-0.265** | +0.365 | -0.009 | -0.048 |
| **2025** (`n=26,698`) | **-0.798** | **-0.244** | +0.703 | -0.425 | -0.130 |

*Compare to the old 30-row synthetic CSV (`Temp` vs `DOXY` = `-0.068`, `SSS` vs `DOXY` = `+0.910`):* the real `apacpwq` data exhibits textbook estuarine oxygen-solubility physics — strong negative correlation with temperature (`-0.77` to `-0.83`) and negative correlation with salinity (`-0.24` to `-0.38`)!

---

## 4. Quality Control Flag Distributions (Flags `0` and `5` Kept Separate)

Every parameter column across all 4 years uses only base flags **`<0>`**, **`<1>`**, **`<-2>`**, and **`<-3>`**. Base flags **`<5>`**, **`<-5>`**, **`<-4>`**, **`<-1>`**, **`<2>`**, **`<3>`**, and **`<4>`** all have count **`0`** on these 5 parameters. *(Flag `<5>` appeared only once in the entire dataset: `F_Level` in 2022 with 18,561 rows.)*

### 2022 (`Historical=1`, `n=35,040`)

| Flag Column | `<0>` (Passed) | `<5>` (Corrected) | `<1>` (Suspect) | `<-2>` (Missing) | `<-3>` (Rejected) | `<-4>` / `<-5>` / Other |
|---|---:|---:|---:|---:|---:|---:|
| `F_Temp` | 34,302 | 0 | 0 | 738 | 0 | 0 |
| `F_Sal` | 31,764 | 0 | 2,538 | 738 | 0 | 0 |
| `F_pH` | 28,888 | 0 | 4,532 | 738 | 882 | 0 |
| `F_DO_mgl` | 33,346 | 0 | 956 | 738 | 0 | 0 |
| `F_Turb` | 34,298 | 0 | 3 | 738 | 1 | 0 |

*Notable secondary codes (2022):* `F_Sal` `<1> [SPC]` (2,534); `F_pH` `<1> [SSM]` (2,286), `<1> [SDG]` (2,079), `<-3> [SSM]` (882); `F_DO_mgl` `<1> [GSM] (CDF)` (734), `<1> [GNF] (CSM)` (191); `F_Record` `{CSM}` (220), `{CSM} {CWE}` (166).

### 2023 (`Historical=1`, `n=35,040`)

| Flag Column | `<0>` (Passed) | `<5>` (Corrected) | `<1>` (Suspect) | `<-2>` (Missing) | `<-3>` (Rejected) | `<-4>` / `<-5>` / Other |
|---|---:|---:|---:|---:|---:|---:|
| `F_Temp` | 35,031 | 0 | 0 | 9 | 0 | 0 |
| `F_Sal` | 28,741 | 0 | 2,762 | 9 | **3,528** | 0 |
| `F_pH` | 33,698 | 0 | 1,333 | 9 | 0 | 0 |
| `F_DO_mgl` | 31,503 | 0 | 0 | 9 | **3,528** | 0 |
| `F_Turb` | 33,082 | 0 | 1,937 | 9 | 12 | 0 |

*Notable secondary codes (2023):* `F_Sal` `<-3> [SCF] (CBF)` (3,325), `<-3> [SSM] (CCU)` (203), `<1> [SPC] (CSM)` (1,446), `<1> [SPC]` (1,015); `F_DO_mgl` `<-3> [SCF]` (3,523); `F_pH` `<1> [SPC] (CBF)` (1,333); `F_Turb` `<1> [SIC]` (1,928 — incorrect calibration / contaminated standard), `<-3> [STS]` (12); `F_Record` `{CRE}` (377), `{CWE}` (310), `{CWE} {CSM}` (83).

### 2024 (`Historical=1`, `n=35,136`)

| Flag Column | `<0>` (Passed) | `<5>` (Corrected) | `<1>` (Suspect) | `<-2>` (Missing) | `<-3>` (Rejected) | `<-4>` / `<-5>` / Other |
|---|---:|---:|---:|---:|---:|---:|
| `F_Temp` | 34,459 | 0 | 0 | 674 | 3 | 0 |
| `F_Sal` | 34,459 | 0 | 0 | 674 | 3 | 0 |
| `F_pH` | 33,110 | 0 | 1,349 | 674 | 3 | 0 |
| `F_DO_mgl` | 33,955 | 0 | 116 | 674 | 391 | 0 |
| `F_Turb` | 34,458 | 0 | 1 | 674 | 3 | 0 |

*Notable secondary codes (2024):* `F_pH` `<1> (CCU)` (1,348); `F_DO_mgl` `<-3> [SSM]` (386 — Aug 20–28 negative DO malfunction), `<0> (CDA)` (105 — DO hypoxia `<3 mg/L`), `<1> (CSM)` (99); `F_Turb` `<0> (CSM)` (3,288 — see Aug 2024 calibration standard change below!); `F_Record` `{CSM}` (667), `{CWE}` (411), `{CWE} {CSM}` (163).

### 2025 (`Historical=0, ProvisionalPlus=1`, `n=35,040`)

| Flag Column | `<0>` (Passed) | `<5>` (Corrected) | `<1>` (Suspect) | `<-2>` (Missing) | `<-3>` (Rejected) | `<-4>` / `<-5>` / Other |
|---|---:|---:|---:|---:|---:|---:|
| `F_Temp` | 33,939 | 0 | 1,084 | 15 | 2 | 0 |
| `F_Sal` | 33,938 | 0 | 1,085 | 15 | 2 | 0 |
| `F_pH` | 29,698 | 0 | **5,325** | 15 | 2 | 0 |
| `F_DO_mgl` | 33,104 | 0 | 1,919 | 15 | 2 | 0 |
| `F_Turb` | 35,017 | 0 | 1 | 15 | 7 | 0 |

*Notable secondary codes (2025):* `F_pH` `<1> [SDG]` (4,984 — suspect due to sensor diagnostics), `<1> (CBF)` (338 — biofouling); `F_DO_mgl` `<1> [SPC]` (1,912), `<0> (CDA)` (203); `F_Temp` & `F_Sal` `<1> (CBF)` (1,084 each); `F_Turb` `<0> (CWE)` (527), `<0> (CDF)` (263), `<-3> [STS]` (5), `<-3> [GPF]` (1); `F_Record` `{CSM}` (1,915), `{CWE}` (725).

---

## 5. Timestamp Analysis, Gaps & Monthly Coverage

### Duplicate Timestamps & Sampling Interval Consistency
- **Duplicate timestamps:** **`0`** within every single year AND **`0`** across the combined 4-year timeline (`140,256` rows).
- **Invalid timestamps:** **`0`** across all 4 years.
- **Actual sampling interval:** **100% exact 15-minute spacing** (`35,039` steps in 2022/2023/2025, `35,135` steps in leap year 2024). **Zero** timestamp-level gaps (`>15 min`, `>1 hr`, `>6 hr`, `>24 hr`) exist in any file — missing periods appear as explicit `NaN` rows with `<-2>` flags!

### Largest Contiguous Missing-Value Blocks (`<-2>` Rows)

| Year | Total All-5 Missing Rows | Longest Missing Block | Documented Cause (from metadata) |
|---|---:|---|---|
| **2022** | 738 | `06/14/2022 18:30` → `06/22/2022 09:00` (**731 rows = 182.75 hrs / 7.6 days**) | Deployment stopped early on `06/14/2022 18:15` (plus 7 single 15-min swap gaps) |
| **2023** | 9 | `09/06/2023 11:00` → `09/06/2023 11:15` (**2 rows = 0.50 hrs**) | Sonde swaps only (7 single-step gaps + 1 two-step gap) |
| **2024** | 674 | `09/24/2024 10:15` → `10/01/2024 08:45` (**667 rows = 166.75 hrs / 6.9 days**) | Sonde intentionally removed `09/24/2024` due to approaching **Hurricane Helene**, re-deployed `10/01/2024` (plus 7 single-step gaps) |
| **2025** | 15 | 3 two-step blocks (**2 rows = 0.50 hrs** each: `04/17`, `05/01`, `09/12`) | Brief sonde swap / power event gaps |

### Observations Per Month (`total` / `all-5 non-missing` / `all-5 strict flag <0>`)

| Month | 2022 *(Hist)* | 2023 *(Hist)* | 2024 *(Hist)* | 2025 *(ProvPlus)* |
|---|---|---|---|---|
| **Jan** | 2,976 / 2,975 / 2,975 | 2,976 / 2,976 / 2,976 | 2,976 / 2,976 / 2,975 | 2,976 / 2,974 / 2,974 |
| **Feb** | 2,688 / 2,688 / 2,687 | 2,688 / 2,687 / 2,687 | 2,784 / 2,783 / 2,780 | 2,688 / 2,688 / 2,687 |
| **Mar** | 2,976 / 2,975 / 2,975 | 2,976 / 2,975 / 2,974 | 2,976 / 2,975 / 2,974 | 2,976 / 2,975 / 2,975 |
| **Apr** | 2,880 / 2,880 / 2,145 | 2,880 / 2,879 / 1,284 | 2,880 / 2,880 / 2,880 | 2,880 / 2,878 / 2,539 |
| **May** | 2,976 / 2,975 / 1,762 | 2,976 / 2,975 / 1,308 | 2,976 / 2,976 / 2,976 | 2,976 / 2,973 / 1,285 |
| **Jun** | 2,880 / 2,149 / **0** | 2,880 / 2,880 / 1,281 | 2,880 / 2,880 / 2,874 | 2,880 / 2,879 / 2,651 |
| **Jul** | 2,976 / 2,976 / **0** | 2,976 / 2,975 / 1,093 | 2,976 / 2,974 / 2,964 | 2,976 / 2,975 / 969 |
| **Aug** | 2,976 / 2,975 / 1,440 | 2,976 / 2,976 / 1,909 | 2,976 / 2,975 / 2,487 | 2,976 / 2,976 / **0** |
| **Sep** | 2,880 / 2,879 / 2,867 | 2,880 / 2,878 / 2,349 | 2,880 / 2,249 / 2,249 | 2,880 / 2,878 / 1,790 |
| **Oct** | 2,976 / 2,975 / 2,973 | 2,976 / 2,975 / 1,752 | 2,976 / 2,939 / 2,939 | 2,976 / 2,975 / 2,974 |
| **Nov** | 2,880 / 2,880 / 2,880 | 2,880 / 2,879 / 2,879 | 2,880 / 2,879 / 2,439 | 2,880 / 2,879 / 2,879 |
| **Dec** | 2,976 / 2,975 / 2,975 | 2,976 / 2,976 / 2,976 | 2,976 / 2,976 / 2,068 | 2,976 / 2,975 / 2,975 |

**Seasonal Coverage Insight:**
- **2022:** Raw coverage year-round except 7.6-day June outage, **but 0 clean flag-`<0>` rows across both June & July** (heavy summer `pH` and `Sal` flagging!).
- **2023:** **All 12 months populated** with clean flag-`<0>` rows (minimum month: July, 1,093 rows).
- **2024:** **All 12 months strongly populated** with clean flag-`<0>` rows (minimum month: December, 2,068 rows; 92.80% clean overall!).
- **2025:** ProvisionalPlus — **0 clean flag-`<0>` rows in August** (all 2,976 rows carry `F_pH = <1> [SDG]`).

---

## 6. Scientific Metadata (Extracted from DOC/DOCX, `readme.rtf` & `sampling_stations.csv`)

### Station Metadata
- **Reserve Name:** Apalachicola Bay National Estuarine Research Reserve (`FL`)
- **NERR Site ID:** `apa`
- **Station Name / Code:** Cat Point (`CP`) / **`apacpwq`** (`Station Type: 1`, `isSWMP: P` — Primary, `Status: Active`, `Active Dates: Jan 2002-`)
- **Coordinates:**
  - `sampling_stations.csv`: `29° 42' 7.68 N - 84° 52' 48.72 W` (`29.7021, -84.8802` — note `Longitude` column omits minus sign: `84.8802`)
  - `apawq01-12.24m.docx`: `29°42'7.63574"N; 84°52'48.8123"W`
- **Time Zone Convention:** **Eastern Standard Time (`EST; UTC-5:00`)** — explicitly confirmed in 2023 DOC, 2024 DOCX, and 2025 DOCX (`GMT Offset: -5` in `sampling_stations.csv`; no Daylight Saving shifts).
- **Contact / QAQC:** Apalachicola NERR, 108 Island Drive, Eastpoint, FL 32328 (Megan Lamb, Research Coordinator; Michael Palandri, SWMP Technician).

### Instrumentation & Sensor Specifications (2022–2025)
All deployments across 2022, 2023, 2024, and 2025 at Cat Point used **YSI EXO2** multi-parameter data sondes (metadata notes all APA stations have used EXO2 since 2017 — consistent single sonde family across all 4 years!).

| CSV Column | Official Unit (EXO2 Specs) | Sensor / Model# | Range | Accuracy | Resolution |
|---|---|---|---|---|---|
| `Temp` | **Celsius (`°C`)** | Wiped thermistor (`599827`) | `-5 to 50 °C` | `±0.2 °C` | `0.001 °C` |
| `Sal` | **psu / ppt** | Wiped 4-electrode cell (`599827`), calculated from Cond + Temp | `0 to 70 ppt` | `±2%` or `0.2 ppt` | `0.01 psu` |
| `pH` | **pH units** | Glass combination electrode (`599701` guarded or `599702` wiped) | `0 to 14` | `±0.1` (±10° cal), `±0.2` full | `0.01` |
| `DO_mgl` | **`mg/L`** | Optical probe w/ mechanical cleaning (`599100-01`), calculated from DO%, Temp, Sal | `0 to 50 mg/L` | `±0.1 mg/L` or `±1%` (0–20 mg/L) | `0.01 mg/L` |
| `Turb` | **`FNU`** *(formazin nephelometric units)* | Optical, 90° scatter (`599101-01`) | `0 to 4000 FNU` | `0.3 FNU` or `±2%` (0–999 FNU) | `0.01 FNU` (0–999) |

### Sensor & Method Changes / Metadata Caveats
1. **Consistent sonde family (2022–2025):** **No YSI 6600 → EXO2 switch** inside 2022–2025; Cat Point ran **EXO2** throughout all 4 years (exact pH probe model `599701` vs `599702` per specific swap: **Not verified**).
2. **Turbidity unit wording discrepancy (`FNU` vs `NTU`):**
   - Section II-9 EXO2 spec tables in all 2022–2025 metadata files specify **`FNU`**.
   - Legacy `readme.rtf` (dated `2011-10-05`) and informal prose in Section I-4 still write `"NTU"` / `"124 NTU standards"`. **Record `Turb` unit as `FNU` (EXO2 optical sensor) in MarineSense metadata** and document this prose inconsistency.
3. **August 2024 turbidity calibration standard reformulation:** `apawq01-12.24m.docx` explicitly notes the switch from the old YSI 124 NTU/FNU standard to the newly formulated standard across `7/24/2024–8/20/2024` (post-cal affected) and `8/22/2024–9/23/2024` (first calibrated with new formulation; metadata states *"The data seemed unaffected by the change"* — `F_Turb` carries `<0> (CSM)` on 3,288 rows in 2024).
4. **Notable weather/event logs:** Hurricane Ian low-level event (`9/28–9/29/2022`), Hurricane Idalia (`8/30/2023`), Hurricane Helene sonde removal (`9/24–10/01/2024`), and Cat Point DO malfunction (`8/20–8/28/2024`).

### Official QC Flag & Key Secondary Code Meanings (from `readme.rtf` & `apawq01-12.24m.docx`)
- **Numeric Base Flags:** `-5` Outside high sensor range | `-4` Outside low sensor range | `-3` Data rejected due to QA/QC | `-2` Missing data | `-1` Optional parameter not collected | **`0` Passed initial QAQC checks** | `1` Suspect data | `2` Reserved | `3` Calculated data (non-vented depth/level correction) | `4` Historical: Pre-auto QA/QC | **`5` Corrected data** (kept separate; `0` rows across the 5 target parameters).
- **Frequent Secondary Codes Observed in CSVs:**
  - `CBF` biofouling | `CCU` cause unknown | `CDA` DO hypoxia (<3 mg/L) | `CDF` data appear to fit conditions | `CMC` field maintenance/cleaning | `CND` new deployment begins | `CRE` significant rain event | `CSM` see metadata | `CWE` significant weather event
  - `GNF` deployment tube clogged/no flow | `GPF` power failure/low battery | `GSM` see metadata
  - `SCF` conductivity sensor failure | `SDG` suspect due to sensor diagnostics | `SDO` DO suspect | `SIC` incorrect calibration/contaminated standard | `SPC` post calibration out of range | `SSM` sensor malfunction | `STS` turbidity spike
- **Unverified code definition:** `GCS` (seen only in `F_cLevel` in `apacpwq2025.csv` sample row) — exact text definition **Not verified** from excerpted `readme.rtf` / 2024 DOCX section.

---

## 7. Final Suitability Report & Recommendation

### Comparison Across 2022, 2023, 2024, and 2025

| Criterion | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| **QA/QC Status** | **Historical** | **Historical** | **Historical** | ProvisionalPlus (not final) |
| **All 5 Non-Missing** | 97.89% (34,302) | **99.97%** (35,031) | 98.08% (34,462) | 99.96% (35,025) |
| **All 5 Strict Flag `<0>`** | 73.28% (25,679) | 72.68% (25,468) | **92.80%** (32,605) | 76.19% (26,698) |
| **Full 12-Month Clean Coverage?** | **No** (0 clean in Jun & Jul) | **Yes** (min 1,093 in Jul) | **Yes** (min 2,068 in Dec) | **No** (0 clean in Aug) |
| **Longest Missing Block** | 7.6 days (Jun 14–22) | **0.5 hrs** | 6.9 days (Helene) | 0.5 hrs |
| **Extreme Uncleaned Sensor Errors?** | `Turb=888` (`<-3>`) | `Turb=38,830` (`<-3>`) | `DO=-4.2` (`<-3>`) | `Temp=-99`, `pH=17.5`, `DO=69.4`, `Turb=23,489` (`<-3>`) |
| **Sensor Consistency** | EXO2 (`FNU`) | EXO2 (`FNU`) | EXO2 (`FNU`, std reformulated Aug 2024) | EXO2 (`FNU`) |

### Verdict: **HIGHLY SUITABLE for MarineSense**
This real `apacpwq` dataset is **dramatically superior** to the 30-row synthetic CSV currently powering MarineSense:
- **1,000×–3,000× larger** real dataset (**58,073** strict clean rows in `2023–2024`; **83,752** across `2022–2024`).
- **Textbook marine chemistry** (`Temp` vs `DO_mgl` `r = -0.77` to `-0.83`; `Sal` vs `DO_mgl` `r = -0.24` to `-0.38`).
- **Uniform 15-minute cadence**, **zero duplicate timestamps**, **consistent YSI EXO2 instrumentation**, **`DO_mgl` already in `mg/L`** (no unit conversion needed!), and **verified EST (UTC-5) timezone**.
- **QA/QC flags catch real failures** (every `-99 °C`, `pH 17.5`, `DO -4.2 / 69.4`, and `Turb 38,830` spike is accurately flagged `<-3>`).

### Best Two Consecutive Authenticated Years: **`2023–2024`**
- Both **`2023`** and **`2024`** are **`Historical=1` (fully authenticated)**.
- Together they deliver **58,073 rows (`82.75%`)** where all 5 target parameters are simultaneously present **and** strictly flag **`<0>`**, with **all 12 calendar months represented in both years** (unlike `2022`, which has zero clean rows in June and July).
- **Do NOT include `2025` in the primary finalized training set** yet — it is still `ProvisionalPlus` (`Historical=0`) and has zero clean `pH` rows in August (`<1> [SDG]`).
- **Future Phase 8 option (recommended to consider):** Once ready for modeling, you can also evaluate using **all 3 Historical years (`2022–2024`, 83,752 clean rows)** with a **strict year-block split** (e.g., Train = `2022–2023`, Test = `2024`) so models see two full seasonal cycles and are evaluated on an entire unseen year. Always:
  1. Strip trailing spaces from `StationCode` and drop the empty trailing `Unnamed: 30` column during ingestion.
  2. Filter strictly to `<0>` (keeping flag `5` distinct, and evaluating `<1>` suspect rows separately—especially useful for testing anomaly detection!).
  3. Add physical bounds guards (`Temp`, `Sal`, `pH`, `DO_mgl`, `Turb >= 0`) as defense-in-depth alongside `F_*` flags.
  4. Document `Turb` units as **`FNU` (YSI EXO2)** and note the August 2024 calibration standard reformulation.
  5. Consider **resampling or gap-aware block splitting** so 15-minute autocorrelation does not inflate test metrics!
  6. Note that `DO_mgl` is *calculated by the sonde from `DO_Pct`, `Temp`, and `Sal`* — keep that scientific caveat visible when presenting ML results (and **never** include `DO_Pct` or `SpCond` as input features when predicting `DO_mgl` or you would leak the target directly!).
