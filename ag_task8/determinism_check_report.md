# Holistic Audit v6 (Determinism Mode - Pass 2 Verification) - ag_task8

In-house pre-platform replay of Holistic Audit v6 (Step 0, Part A, and Part B only; no difficulty pricing) on staged isolated workspace `/tmp/det-ag_task8-v2/` on 2026-12-11, following application of all Pass 1 `FIX_NOW` edits.

- `prompt.txt` md5: `4fe73c9dea462a60c64715e67a48e297` (unchanged from Pass 1)
- `submission.md` md5: `df8187b47fa7831cbfc79f97ce2a61b7` (Pass 2 updated)
- `golden/drpdn_2027_nonpersistence_model.xlsx` md5: `599d406d598145deec14e3e29d66c391` (Pass 2 updated; matches `golden.zip`)
- `golden/drpdn_2027_regional_interventions.csv` md5: `0de221ca0ea005e69e3785cb40710aae` (unchanged; matches `golden.zip`)
- `golden/drpdn_2027_safety_board_deck.pptx` md5: `ebe5c751a96aac068718f7d907ec6380` (Pass 2 updated; matches `golden.zip`)
- `golden.zip` md5: `52c78fc3521e6a52b4c4fda8ce896f9f` (all 3 member MD5s verified byte-identical to `golden/`)
- `target/` (15 files): all 15 individual MD5s verified byte-identical to Pass 1 (3 PDFs, 6 XLSX workbooks, 6 CSV files).

## Summary Verdict and Audit Lines

**Verdict:** DETERMINISTIC
**Disposition:** APPROVE

- **correctness:** passed (all 6 regional F1, F2, F3, combined rates, margins, classifications, means, data-hygiene counts, 3,136 Cartesian grid check, out-of-time falsification RMSEs, composite ratios, and shortcut/over-correction totals reproduce from `/tmp/det-ag_task8-v2/target/`; all 161/161 Excel formulas evaluate with 0 errors and carry exact cached `<v>` values matching fresh LibreOffice recalculation with 0 diffs at `1e-6` tolerance; `.csv`, `.xlsx`, `.pptx`, and `submission.md` are fully synchronized)
- **figures_checked:** 60 deciding and supporting figures checked (6 regions x 5 headline metrics = 30, 6 channel/overall means, 15 falsification RMSEs, 3 data-hygiene deduplication/date/crosswalk pipelines, 1 Cartesian 3,136 grid check, 5 shortcut/over-correction combined totals) - 60/60 agree
- **mismatches:** 0 blocking or substantive mismatches (all Pass 1 `FIX_NOW` defects closed; 1 tiny optional prose-scope note on `submission.md` line 88 where `ROSK-SJA at 33.08 to 33.26` cites the two activity-log routes rather than the 4-route span `33.08 to 35.34`, while all 4 routes sit well inside the stated `ROSK-SJA` band `32.08 to 38.25`)
- **decision_reproduces:** yes (`INTERVENTION_REQUIRED`: `AARH-MID` 247.97, `KOBE-HOV` 196.39, `ESBJ-VES` 184.65, `ODEN-SYD` 171.96; `STANDARD_MONITORING`: `ROSK-SJA` 146.24, `AALB-NOR` 134.20)
- **determinism:** pinned (0 classification flips across all 3,136 author Cartesian combinations `14 x 16 x 14`, min margin `4.95`; 0 classification flips across all 1,056 broader adversarial blind combinations, min margin `0.81`; every defensible blind rival across Steps 1, 2, and 3 - including Direct Activity-Log Calibration `theta = 139.10`, Joint Panel + Activity-Log Poisson MLE `theta = 137.43`, and MLE Negative Binomial Step 1 `AARH-MID 88.05-88.91` - lands cleanly inside all stated bands while every wrong shortcut remains cleanly excluded)
- **unpinned_forks:** none (0 decision-flipping unpinned forks; 0 unbanded defensible rivals)
- **giveaway_check:** pass (0 giveaways across all 15 files in `target/`; all numeric substring matches such as `2744`, `44.04`, `33.60` verified in code as unrelated row IDs `FRM-902744`/`CYC-302744`, exposure `344.0468`, or packaging invoice total `6033.60`; `INTERVENTION_REQUIRED` appears only as the statutory status definition in `DRPDN_Adherence_Intervention_Standard_2027.pdf`)
- **prompt_instructions:** 3/3 prompt sentences followed literally by the author's answer and deliverables
- **margin:** Deciding clearance against inclusive `160.0` per 1,000 py is `+11.96` (`ODEN-SYD 171.96`) on the flagged side and `-13.76` (`ROSK-SJA 146.24`) on the standard side; across the 3,136 author Cartesian combinations minimum clearance is `4.95` (`ODEN-SYD 164.95`); across 1,056 broader adversarial blind combinations minimum clearance is `0.81` (`ROSK-SJA 159.20`) - status: **clear** (0/4,192 tested combinations cross `160.0`)
- **reproducibility:** no random step (deterministic MLE / WLS / OLS estimators; multi-start L-BFGS-B optimization across random feasible starts converges to identical headline rates and calls)

---

## Pass 2 Closure Check of All Pass 1 `FIX_NOW` Items

| Pass 1 `FIX_NOW` Item | Verification in Pass 2 Code & Files | Status |
|---|---|---|
| 1. Step 2 bands & Activity-Log / Joint MLE rival (`clinical_outreach_activity_log_2026.csv`) | `04_Sensitivity_44_Variants` now includes `V_S2_actlog_cal` (`theta = 139.10`: `ODEN 99.60`, `AALB 46.23`, `ROSK 33.08`, min margin `16.01`) and `V_S2_joint_actlog_mle` (`theta = 137.43`: `ODEN 98.89`, `AALB 46.87`, `ROSK 33.26`, min margin `15.83`). All 16 Step 2 variants yield `14 x 16 x 14 = 3,136` Cartesian combinations with **0/3,136 flips** (`min margin = 4.9499`). Updated Step 2 bands in `submission.md` and `02_Step2_Outreach_Lapsing` (`ODEN-SYD 86.87-100.60`, `AALB-NOR 45.23-57.16`, `ROSK-SJA 32.08-38.25`, `MEAN 53.35-56.19`) admit all 16 variants while still cleanly excluding proportional (`52.86 / 87.89 / 43.26`), log-prop (`51.47`), 2026 raw (`45.65 / 100.26 / 51.65`), and zero-outreach (`102.57 / 113.49 / 83.03`). Route added to `Alternative Answers / Paths` line 88 and Slide 4/6. | **CLOSED** |
| 1b. Check exact MLE Negative Binomial Step 1 `AARH-MID` vs band `[77.59, 92.73]` | True MLE Negative Binomial (`statsmodels` `negativebinomial` estimating `alpha` from data) gives `alpha = 1.0e-8` (`p = 0.998`) on 36 region-by-cycle cells -> `AARH-MID = 88.05`, and `alpha = 0.0075` (`p = 0.334`) on 108 region-year-cycle cells -> `AARH-MID = 88.91`. Pass 1's `93.76` resulted solely from an arbitrary fixed `alpha = 0.05` (nearly 7x the data MLE). True MLE NB2 sits dead-center inside `[77.59, 92.73]`; no Step 1 band change needed. | **VERIFIED (No band change needed)** |
| 2. Populate cached `<v>` values on all Excel formula cells | `openpyxl(..., data_only=True)` on `golden/drpdn_2027_nonpersistence_model.xlsx` reads **161/161** formula cells with **`null_cached = 0`** and **`err_cached = 0`**, and matches fresh LibreOffice headless recalculation with **0 diffs** (`tol 1e-6`). `golden.zip` carries the exact updated `.xlsx` byte-for-byte. | **CLOSED** |
| 3. Slide 3 bullet 2 shortcut attribution + `submission.md` range sorting & rebuild clarifications | Slide 3 bullet 2 now states `(pushing ROSK-SJA to 175.24 alone, or 189.32 under the combined standard shortcut workflow)`. Slides 4 and 6 updated cleanly to `113.49`, `activity-log 139.1`, `44-Variant`, and `3,136`. In `submission.md`, lines 85 (`32.19 to 33.98`, `138.39 to 139.14`), 87 (`90.91 to 91.88`, `53.20 to 53.93`), 89 (`77.58 to 79.89`), and 90 (`41.46 to 42.61`) are sorted ascending and aligned; line 63 specifies first-order Fourier harmonic `season_t`; line 64 & 94 align `113.49` and `193.83`; line 72 specifies converted-exposure-weighted within-region DiD (`62.19`). | **CLOSED** |

---

## Step 0: Pre-Flight Verification

1. **Answer present:** PASS. `submission.md` carries a complete Final Recommendation, Supplementary Questions (deliverables descriptions plus all 6 regions' F1, F2, F3 point estimates, bands, and 6-region means), labeled Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and filled `Alternative Answers / Paths` (6 valid route bullets and 2 tempting wrong approach bullets).
2. **Inputs belong to this task:** PASS. All 15 files in `/tmp/det-ag_task8-v2/target/` match DRPDN Denmark as of archive close 31 December 2026 (2 governing PDFs, 10 clinical registry/schedule files, 3 non-clinical administrative distractors excluded per `DRPDN-ADH-2027` Sec 1.2).
3. **Deliverables present and packaged:** PASS. All three deliverables requested in `prompt.txt` and `DRPDN-ADH-2027` Sec 3 exist in `golden/` and match `golden.zip` byte-for-byte.
4. **Action vocabulary check (Gate B):** PASS. Every operative term in Final Recommendation (`INTERVENTION_REQUIRED`, `STANDARD_MONITORING`, `DRPDN-ADH-2027`, all six canonical region codes, `F1`, `F2`, `F3`, `160` per 1,000 chronic patient-years) appears verbatim in the shipped standard, manual, and planning workbooks.

---

## Part A: Independent Numerical Verification and Deliverable Audit

### A1. Data Hygiene and Bulletin Reconciliation

All data cleaning counts in `submission.md` and `06_Data_Controls` reproduced identically in Python (`python3 -I`):

| File | Raw Rows | Exact ID Dups | Clean Rows | Slash Dates (`DD/MM/YYYY`) | Legacy `DK-R*` Rows (2024) | Status |
|---|---:|---:|---:|---:|---:|---|
| `titration_cycle_adverse_events_2024_2026.csv` | 36,180 | 180 | 36,000 | 8,987 | 11,963 | Agree (exact) |
| `monthly_outreach_lapsing_panel_2024_2026.csv` | 228 | 12 | 216 | 55 | 72 | Agree (exact) |
| `formulary_renewal_discontinuations_2024_2026.csv` | 36,180 | 180 | 36,000 | 8,933 | 11,904 | Agree (exact) |
| 4 planning workbooks (`ACTIVE_2027` / `DRAFT_2026`) | 32 | 0 | 24 active | n/a | 8 `DRAFT_2026` dropped | Agree (exact) |

Cross-file reconciliation with `annual_persistence_bulletin_2024_2026.xlsx` verified exact agreement on all 6 regions for 2024-2026 average enrolled patients (to the integer) and 2026 outreach callbacks (`AARH-MID 1947`, `KOBE-HOV 1936`, `ESBJ-VES 1886`, `ODEN-SYD 1942`, `ROSK-SJA 963`, `AALB-NOR 963`). All 6 regions' 2027 cycle shares in `cohort_cycle_mix_plan_2027.xlsx` sum to exactly `1.0000`.

### A2. Independent Blind Derivation vs Author Golden Figures and Bands

| Region | F1 (Repro / Author) | F1 Band | F2 (Repro / Author) | F2 Band | F3 (Repro / Author) | F3 Band | Combined | Margin vs 160 | Classification | Status |
|---|---:|---|---:|---|---:|---|---:|---:|---|---|
| `AARH-MID` | 86.44 / 86.44 | 77.59-92.73 | 70.51 / 70.51 | 66.94-73.07 | 91.02 / 91.02 | 79.64-98.77 | 247.97 | +87.97 | `INTERVENTION_REQUIRED` | Agree |
| `KOBE-HOV` | 139.63 / 139.63 | 133.53-149.17 | 33.60 / 33.60 | 31.37-36.32 | 23.16 / 23.16 | 20.08-26.73 | 196.39 | +36.39 | `INTERVENTION_REQUIRED` | Agree |
| `ESBJ-VES` | 62.51 / 62.51 | 59.13-68.91 | 44.04 / 44.04 | 41.05-47.16 | 78.10 / 78.10 | 66.97-83.16 | 184.65 | +24.65 | `INTERVENTION_REQUIRED` | Agree |
| `ODEN-SYD` | 59.31 / 59.31 | 55.03-65.56 | 91.21 / 91.21 | 86.87-100.60 | 21.44 / 21.44 | 18.55-23.33 | 171.96 | +11.96 | `INTERVENTION_REQUIRED` | Agree |
| `ROSK-SJA` | 34.78 / 34.78 | 30.19-38.30 | 35.33 / 35.33 | 32.08-38.25 | 76.13 / 76.13 | 65.63-83.15 | 146.24 | -13.76 | `STANDARD_MONITORING` | Agree |
| `AALB-NOR` | 37.54 / 37.54 | 33.03-44.54 | 53.86 / 53.86 | 45.23-57.16 | 42.80 / 42.80 | 37.26-45.60 | 134.20 | -25.80 | `STANDARD_MONITORING` | Agree |
| **6-Region Mean** | **70.03 / 70.03** | **66.52-75.51** | **54.76 / 54.76** | **53.35-56.19** | **55.44 / 55.44** | **49.39-58.53** | **180.23** | **+20.23** | **4 Flagged / 2 Standard** | **Agree** |

- Flagged 4-region mean: `200.24` (exact); standard 2-region mean: `140.22` (exact).
- Exact parameter verification: Step 1 `theta_k = [20.0534, 19.4722, 22.2184, 30.4563, 127.1830, 191.3557]` vs Excel `[20.0533, 19.4722, 22.2183, 30.4561, 127.1821, 191.3611]`; Step 2 seasonal Poisson MLE `theta = 119.25` (Excel `119.2581`), WLS `119.7817`, count OLS `119.128`, activity log `139.10`, joint MLE `137.43`; Step 3 additive Poisson MLE `delta_bio = 62.5995`, cell WLS `61.9420`, converted-exposure-weighted DiD `62.1891`, aggregate cohort-share monthly WLS `61.9802`.

### A3. Falsification, Shortcuts, 3,136 Cartesian Grid, and Deliverable Integrity

- **Falsification (`05_Falsification_F1_F3`):** Golden `7.806 / 4.086 / 7.658` (`1.00x`) vs Rigorous Standard `33.330 / 13.484 / 19.649` (`3.38x`), Direct Naive `69.914 / 9.974 / 28.498` (`5.04x`), Single-Fact Shortcuts `65.812 / 14.905 / 28.108` (`5.25x`), Over-Corrections `96.220 / 36.502 / 20.054` (`7.96x`) - all verified in code.
- **Shortcut / over-correction totals:** Combined 3-shortcut `ROSK-SJA = 189.32` (`63.78 + 43.26 + 82.28`), `ODEN-SYD = 132.19` (`59.80 + 52.86 + 19.54`), Step 1 linear alone `ROSK-SJA = 175.24`, Step 1 over-correction `ROSK-SJA = 285.81`, Step 2 over-correction `AALB-NOR = 193.83` (`37.54 + 113.49 + 42.80`), Step 3 over-correction `AALB-NOR = 177.24` (`37.54 + 53.86 + 85.84`) - all verified.
- **3,136 Cartesian grid (`04_Sensitivity_44_Variants`):** Verified in Python across all `14 x 16 x 14 = 3,136` combinations: **0/3,136 flips**, exact min Cartesian margin **`4.9499` (`4.95`)** at `ODEN-SYD = 164.95` (`V_S1_yr2425_only + V_S2_count_2526 + V_S3_yr2425_only`).
- **Deliverable integrity:**
  - `drpdn_2027_nonpersistence_model.xlsx`: 7 tabs, 161 live formulas, **0 null cached values**, **0 error cached values**, **0 diffs vs fresh LibreOffice recalc**, 45/45 `MATCH` on `04_Sensitivity_44_Variants`, all bands identical to `submission.md`.
  - `drpdn_2027_regional_interventions.csv`: 6 rows x 10 columns, exact agreement with Excel summary and `submission.md`.
  - `drpdn_2027_safety_board_deck.pptx`: 6 slides, all headline tables, charts, channel rates, Slide 3 (`175.24` alone / `189.32` combined), Slide 4 (`113.49`, `activity-log 139.1`), and Slide 6 (`44-Variant`, `3,136`, `0/3,136 flips`) fully consistent.

---

## Part B: Determinism, Evidence Fork Battery, and Convention Audit

### B1. Prompt-Instruction Replay (Part B Step 6)

| Prompt Sentence | Literal Solver Action | Author Matches? | Finding |
|---|---|---|---|
| "Which regional pharmacy networks in the Danish Regional Pharmacovigilance and Dispensing Network need mandatory adherence intervention in 2027?" | Filter to the 6 `ACTIVE_2027` networks per `DRPDN-ADH-2027` Sec 1.1 (drop `DRAFT_2026`), compute 2027 combined rate per region, classify each independently. | Yes | Pass |
| "Intervention triggers at 160 discontinuations per 1,000 patient-years across multi-cycle adverse events, routine lapsing, and formulary conversion in a linked Excel workbook and CSV register." | Sum `F1 + F2 + F3` at full precision (`DRPDN-ADH-2027` Sec 2), apply inclusive `>= 160.0` line (`Sec 1.1`), exclude non-clinical files (`Sec 1.2`), deliver linked `.xlsx` (with cached values) and `.csv`. | Yes | Pass |
| "A short slide deck leads on the flagged regions with their channel breakdown." | Deliver concise slide deck opening on Slide 1 with the 4 flagged regions and full channel breakdown. | Yes | Pass |

### B2. Evidence Fork Table (24 Forks Run in Code via `python3 -I`)

| # | Dimension / Fork Tested | Source | Key Figure(s) Computed | Min Margin (Region) | Band Breach (Pass 2)? | Call Flip? | Pin or Assessment |
|---|---|---|---|---:|---|---|---|
| 1 | **Who counts:** Include `DRAFT_2026` rows (last-row-wins) vs `ACTIVE_2027` only | Choice point | Alters KOBE/ROSK mix, ODEN/AALB staffing, AALB/ESBJ formulary, threshold 145 | Flips multiple | Yes | Yes | **Pinned (stated):** `DRPDN-ADH-2027` Sec 1.1 explicitly excludes `DRAFT_2026`. |
| 2 | **Clinical scope:** Exclude vs include courier, HVAC, packaging files | Choice point | Non-clinical logistics/facility metrics do not map to per-1,000 py rates | n/a | No | No | **Pinned (stated):** `DRPDN-ADH-2027` Sec 1.2 explicitly excludes non-clinical files. |
| 3 | **Duplicates:** Keep raw 372 replay rows vs deduplicate by obs ID | Choice point | S1 mean 70.08 vs 70.03; S2 ODEN 89.91; S3 ESBJ 78.09 | 10.28 (`ODEN-SYD`) | No | No | **Pinned (stated):** `DRPDN-REG-2026` Sec 1 counts exact ID replays once; harmless even if missed. |
| 4 | **Legacy codes / Window:** Drop 2024 `DK-R1..R6` (2025-2026 only across all 3 steps) | Choice point | AARH 245.99, KOBE 200.07, ESBJ 189.98, ODEN 167.68, ROSK 146.40, AALB 138.49 | 7.68 (`ODEN-SYD`) | No | No | **Pinned (stated):** `DRPDN-REG-2026` Sec 1 + crosswalk map 2024 legacy codes; call survives even if dropped. |
| 5 | **Step 1 estimator:** Pooled cycle rates 2024-2026 (no region FE) | Blind rival | F1: AARH 80.12, KOBE 139.70, ESBJ 66.61, ODEN 57.62, ROSK 35.60, AALB 40.71 | 10.28 (`ODEN-SYD`) | **No** (0/7 OOB) | No | Valid route; 100% inside stated F1 bands. |
| 6 | **Step 1 estimator:** Multiplicative log-link Poisson (`Cycle + Region`) | Blind rival / Box | F1: AARH 88.05, KOBE 138.39, ESBJ 66.62, ODEN 59.78, ROSK 33.98, AALB 36.03 | 12.44 (`ODEN-SYD`) | **No** (0/7 OOB) | No | Valid route; 100% inside stated F1 bands. |
| 7 | **Step 1 estimator:** Empirical Bayes Gamma-Poisson shrinkage (`M = 100, 200, 300, 600`) | Blind rival / Box | F1 KOBE 135.29-138.63, ROSK 34.09-34.57, ESBJ 66.78-67.07 | 11.43 (`ODEN-SYD`) | **No** (0/7 OOB) | No | Valid route; 100% inside stated F1 bands. |
| 8 | **Step 1 estimator:** True MLE Negative Binomial (`Cycle + Region`, estimated `alpha`) | Blind rival | 36-cell `alpha=1e-8`: AARH 88.05; 108-cell `alpha=0.0075`: AARH 88.91, KOBE 138.39, ROSK 34.10 | 12.50 (`ODEN-SYD`) | **No** (0/7 OOB) | No | Valid neighbor; 100% inside stated F1 bands (`p = 0.33-0.998` zero overdispersion). |
| 9 | **Step 1 window:** Pooled 2026-only cycle rates (no region FE) | Blind rival | F1: AARH 84.23, KOBE 143.72, ESBJ 70.32, ODEN 61.31, ROSK 39.35, AALB 44.15 | 9.19 (`ROSK-SJA`) | Minor (`ESBJ` 70.32, `ROSK` 39.35) | No | Discards 2/3 of 36,000 rows despite no year trend (LRT `p = 0.163`); call unchanged. |
| 10 | **Step 1 unpooled cells:** Raw region x cycle cell rates (no shrinkage/pooling) | Blind rival | F1: KOBE 122.61 (only 4 events in C5 / 8 in C6), ROSK 33.88 | 12.19 (`ODEN-SYD`) | `KOBE` 122.61 vs 133.53 | No | Ruled out by standard practice (KOBE C5/C6 SE > 20/1k py on 40-46 py); call still `KOBE = 179.37 >= 160`. |
| 11 | **Step 1 wrong shortcut:** Linear-in-cycle WLS (and Binary C1 vs C2+ split) | Box wrong | Linear ROSK F1 63.78 (comb 175.24 alone; 189.32 all-3); Binary KOBE F1 36.11 | Flips ROSK / KOBE | Yes | Yes | **Pinned (data falsification):** 2026 OOT cycle RMSE `33.33` (linear) and `65.81` (binary) vs `7.81` discrete. |
| 12 | **Step 2 STRONGEST RIVAL #1:** Direct Activity-Log Calibration (`theta = 139.10` from `clinical_outreach_activity_log_2026.csv`) | Blind rival / Box | F2: AARH 71.58, KOBE 32.56, ESBJ 43.04, ODEN 99.60, ROSK 33.08, AALB 46.23; OOT26 RMSE 4.19 | 16.01 (`ROSK-SJA`) | **No** (0/7 OOB - CLOSED in Pass 2!) | No | Valid route; now 100% inside updated Step 2 bands and 3,136 Cartesian battery. |
| 13 | **Step 2 STRONGEST RIVAL #2:** Joint Poisson MLE combining 2024-2026 panel + 2026 activity log (`theta = 137.43`) | Blind rival / Box | F2: AARH 71.49, KOBE 32.64, ESBJ 43.13, ODEN 98.89, ROSK 33.26, AALB 46.87; OOT26 RMSE 4.02 | 15.83 (`ROSK-SJA`) | **No** (0/7 OOB - CLOSED in Pass 2!) | No | Valid route; now 100% inside updated Step 2 bands and 3,136 Cartesian battery. |
| 14 | **Step 2 STRONGEST RIVAL #3:** Log-link Poisson GLM on `teams / enrolled_k` (`rate ~ region + seas + tpk`) | Blind rival | F2: ODEN 115.28, AALB 38.49, ROSK 35.79; OOT26 RMSE `4.76` | 13.51 (`ROSK-SJA`) | Yes (`ODEN`, `AALB`, mean) | No | Physically refuted: worse OOT RMSE (`4.76` vs `4.09`), and exponential extrapolation at `ODEN tpk = 0.095` exceeds `ODEN`'s own zero-outreach baseline (`102.57` panel / `105.3` activity-log net), violating positive averted-lapses identity. Call unchanged. |
| 15 | **Step 2 functional form:** WLS linear in `enrolled_k + teams` or load `enrolled_k / teams` | Blind rival | `N+T`: ODEN 97.65, AALB 53.53 (OOT 5.78); `kpt`: ODEN 99.56, AALB 54.18 (OOT 6.09) | 11.06 (`ROSK-SJA`) | `N+T`: **No** (0/7 OOB!); `kpt`: minor `AARH`/mean | No | Worse OOT RMSE (`5.78-6.09` vs `4.09`) and higher AIC (`1680.9-1686.8` vs `1677.7`); `N+T` now also fits inside expanded `ODEN` band while all wrong shortcuts remain excluded. |
| 16 | **Step 2 seasonality/spec:** 12-month dummies, quadratic `tpk^2`, `calendar_year` FE (2026) | Blind rival | 12-mo: ODEN 90.95 (OOT 3.90); quad: ODEN 91.19 (OOT 4.01); yr26: ODEN 89.39 | 10.14 (`ODEN-SYD`) | **No** (0/7 OOB) | No | Valid routes; 100% inside stated F2 bands. |
| 17 | **Step 2 no region FE:** Pooled WLS `rate ~ seas + tpk` (no region FE) | Blind rival | F2: ODEN 86.87, AALB 24.42; OOT26 RMSE `12.58` | 7.62 (`ODEN-SYD`) | Yes (5/7 OOB) | No | **Pinned (data):** Region FE F-test `p = 4.20e-37`, R2 drops `0.812 -> 0.557`, OOT RMSE triples to `12.58`; call still unchanged. |
| 18 | **Step 2 wrong shortcut:** Proportional team-count OLS / log-prop / 2026 raw | Box wrong | Prop ODEN F2 52.86 (comb 133.61; 132.19 all-3), AALB F2 87.89 (comb 168.23) | Flips ODEN & AALB | Yes | Yes | **Pinned (data falsification):** 2026 OOT RMSE `13.48` (prop), `14.90` (log-prop), `9.97` (2025 raw) vs `4.09` golden. |
| 19 | **Step 3 estimator:** Pooled branded/biosimilar (no region FE) | Blind rival | F3: AARH 81.82, ESBJ 75.64, ROSK 81.82, AALB 41.00, KOBE/ODEN 22.44 | 8.07 (`ROSK-SJA`) | **No** (0/7 OOB) | No | Valid route; 100% inside stated F3 bands. |
| 20 | **Step 3 timing boundary:** Half-month renewal switch (`0.5` in month 0) vs strict after month 0 (`>`) | Choice point | Half-mo: ESBJ 78.16, AALB 41.20; Strict `>`: ESBJ 72.44, AALB 37.61 | 11.96 (`ODEN-SYD`) | **No** (0/7 OOB) | No | **Pinned (data):** Month-0 day-half rates (`day 1-15: 103.82`, `day 16-31: 97.85`) prove conversion applies from start of anniversary month; even half-month/strict stay 100% inside bands with 0 flips. |
| 21 | **Step 3 calendar weights:** Exact 2027 calendar days (31/28/31...) & empirical regional renewal-month shares | Choice point | Cal-days: ESBJ 78.17, AALB 42.92; Empirical RM: ESBJ 78.41, AALB 42.73 | 11.96 (`ODEN-SYD`) | **No** (0/7 OOB) | No | Valid variants; differ by `<0.35`, 100% inside stated F3 bands. |
| 22 | **Step 3 functional form:** Switch-month spike (`switched + switch_mo`), Year-FE Log-Poisson (`2026`), Region-own post-switch rates | Blind rival | Spike: ESBJ 77.57, AALB 43.55; Yr26 Log: ESBJ 78.63, AALB 44.52; RegOwn: ESBJ 88.68 | 11.42 (`ROSK-SJA`) | Only RegOwn `ESBJ` 88.68 vs 83.16 | No | Spike & Yr26 inside bands (switch-month LRT `p = 0.271`); RegOwn uses only 24 ESBJ post-switch events (SE 19.7) and still keeps ESBJ `INTERVENTION_REQUIRED`. |
| 23 | **Rounding & threshold:** Round F1/F2/F3 to 0, 1, 2, or 4 decimals before summing; strict `>` vs inclusive `>= 160.0` | Choice point | Identical 4 flagged / 2 standard across all 4 rounding levels and `>` vs `>=` | 11.00-11.96 (`ODEN-SYD`) | No | No | **Pinned (stated):** `DRPDN-ADH-2027` Sec 1.1 & 2 specify full precision before inclusive `>= 160.0`; invariant to all rounding choices. |
| 24 | **Joint extreme cross-channel grids:** Author `14 x 16 x 14 = 3,136` + Adversarial `11 x 12 x 8 = 1,056` | Stress test | Author: **0/3,136 flips** (`min margin 4.95`); Adversarial: **0/1,056 flips** (`min margin 0.81`) | 4.95 / 0.81 | See individual steps | **No (0/4,192)** | Global call determinism proved across every combination of defensible estimators. |

### B3. Convention Check (Part B Step 5)

| Deciding Convention | Author Rule | Classification | Evidence |
|---|---|---|---|
| Active 2027 regional scope & draft exclusion | `status = ACTIVE_2027` only; drop `DRAFT_2026` | **Stated** | `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 1.1 |
| Clinical channel boundary | Exclude courier, HVAC, packaging files | **Stated** | `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 1.2 |
| Additive accounting identity & threshold | `Total = F1 + F2 + F3` at full precision; `>= 160.0` inclusive | **Stated** | `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 1.1 & Sec 2 |
| Deduplication, slash dates, 2024 legacy codes | Drop exact ID replays; parse ISO + `DD/MM/YYYY`; map `DK-R1..R6` | **Stated** | `DRPDN_Dispensing_Registry_Manual_2026.pdf` Sec 1 + `region_code_crosswalk.csv` |
| Step 1 discrete nonlinear cycle hazard | Cycles 1-6 discrete indicator hazard weighted by 2027 cycle mix | **Forced** | Flat C1-4 (`19.2-30.0`) then step jump C5-6 (`127.3, 191.5`); OOT RMSE `7.81` vs linear `33.33` |
| Step 2 fixed-count outreach dilution (`teams / enrolled_k`) | Regional gross baseline minus fixed `theta * teams / enrolled_k` (panel or activity-log/joint MLE) | **Forced + Banded** | Mechanism forced by `DRPDN-REG-2026` Sec 3 + `clinical_outreach_activity_log_2026.csv` + OOT RMSE (`4.09` / `4.02` vs prop `13.48`); updated bands admit all 16 variants (`theta = 119.1-139.1`) with 0 flips |
| Step 3 renewal-anniversary conversion timing | Convert on first annual renewal month on/after effective date (`obs_ym >= first_ren_ym`) | **Stated + Forced** | `DRPDN-REG-2026` Sec 4 + month-0 day-half check (`103.8` / `97.9`) + OOT RMSE (`7.66` vs H2-25 `19.65`) |

---

## Fix

**None (APPROVE).** No changes required to `prompt.txt`, `target/`, `submission.md`, or `golden/`.

*(Optional non-blocking polish note: on `submission.md` line 88, `ROSK-SJA at 33.08 to 33.26` reports the two activity-log routes' range rather than the 4-route span `33.08 to 35.34` including `count_ols 35.34` and `first_diff 34.70`, all of which lie well within the stated `ROSK-SJA` band `32.08 to 38.25`.)*
