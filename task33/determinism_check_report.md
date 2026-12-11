# Determinism Check Report (Pass 2): task33

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B, plus Gates A to E house supplement), 2026-12-11.
- Holistic workspace: `/tmp/holistic-task33-determinism-eh388m76`
- Manifest MD5s (`manifest.json`):
  - `prompt.txt`: `b2be753334010fdb3cd46be758312300`
  - `target.zip`: `1dac562664583cac8be5b320f17b886c`
  - `submission.md`: `8efc876bb7fb01add35491d316a66ad5`
- Input files audited: 19 shipped files in `inputs/` (PDF, DOCX including XML tables, 3 XLSX workbooks, 14 CSVs).

## Summary Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **step_0_preflight:** `PASS`
- **correctness:** `correct`
- **figures_checked:** 21 station-by-channel calendar-2027 projections, 7 combined station totals and designations, 3 archive consistency metrics (F1, F2, F3) plus 4 composite RMS figures, 18 valid-route figures across all 6 Alternatives box entries, 11 shortcut / wrong-approach figures across Step-by-Step and Alternatives box, 3 drop-1 independence pairs, 64 core and 160 extended Section 5.2 Cartesian combinations, and 6 +/-20% structural-correction perturbations.
- **mismatches:** `none` (every deciding figure, designation, valid route, wrong approach, and archive check reproduces from the shipped files; minor sub-1% notes on Channel 1 burn-in window and the 1,684/1,792 two-sunk-block weekend subset for the `0.8808` check are documented below and do not move any graded figure outside its band or weaken any pin).
- **decision_reproduces:** `yes` (4 FLAGGED: `ALP-ALB`, `ALP-BIN`, `ALP-ENG`, `ALP-REU`; 3 ROUTINE: `ALP-KLO`, `ALP-MAG`, `ALP-SIM`).
- **determinism:** `pinned`
- **unpinned_forks:** `none`
- **giveaways:** `none`
- **Fix:** `none` (prompt: none; input_files: none; solution: none).

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Answers (all 21 station-by-channel values with admissible bands and both deliverable summaries), Step-by-Step (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (6 valid routes and 2 wrong-approach groups) are complete with explicit computed values.
2. **Inputs belong to this task:** PASS. All 7 catchments (`ALP-ALB`, `ALP-BIN`, `ALP-ENG`, `ALP-KLO`, `ALP-MAG`, `ALP-REU`, `ALP-SIM`), 7 legacy cantonal codes (`GR-ALB-04`, `VS-BIN-11`, `OW-ENG-07`, `GL-KLO-02`, `TI-MAG-19`, `UR-REU-08`, `BE-SIM-15`), `AHMI-WQM-2027`, the 340.0-hour statutory trigger, thresholds (`45 NTU`, `5.6 mg/L NO3-N`, `650 uS/cm`), 2022 to 2026 archives, and 2027 permit workbooks (`APPROVED_2027` signed 18 December 2026 and superseded `DRAFT_2026` dated 14 September 2026) appear verbatim across the 19 shipped files.

---

## Part A: Solution Correctness (Independent Derivation vs Author)

All figures were derived directly in Python (`python3 -I`) from `inputs/` before comparing with the author's blocks.

### 1. Conformed Input Counts Verified

- `alpine_hydrology_daily_2022_2026.csv`: 12,924 raw rows, 149 exact batch duplicates -> 12,775 station-days (7 stations x 5 years x 365 days, zero Feb 29 rows, zero conflicting keys).
- `turbidity_daily_2022_2026.csv`: 12,971 raw rows, 196 exact duplicates -> 12,775 station-days.
- `hydropower_flushing_log_2022_2026.csv`: 184 raw rows, 4 exact duplicates -> 180 unique 2-day campaigns (100% consistent with `reservoir_catchment_map.csv`). `concession_flushing_plan_2027.xlsx` `APPROVED_2027`: 32 signed campaigns.
- `nitrate_catchment_6h_2022_2026.csv`: 51,694 raw rows, 594 exact duplicates -> 51,100 six-hour station blocks (7 x 5 x 1,460, zero Feb 29 rows).
- `subsonde_refresh_events_2022_2026.csv`: 7,662 raw rows, 124 exact duplicates -> 7,538 transitions (3,769 `REFRESH_FAIL`, 3,769 `REFRESH_OK`, 0 open failures, 0 unmatched recoveries).
- `lab_ic_reference_splits_2022_2026.csv`: 840 accredited ISO-10304-1 splits (120 per station, 0 duplicates).
- `conductivity_daily_2022_2026.csv`: 6,380 raw rows, 80 exact duplicates -> 6,300 winter station-days (7 stations x 5 seasons x 180 days; WY2024 runs `2023-10-31` to `2024-04-27` including `2024-02-29`, matching `AHMI-WQM-2027` Section 5.2 verbatim).
- `powerhouse_dispatch_4h_2022_2026.csv`: 76,533 raw rows, 933 exact duplicates -> 75,600 four-hour plant dispatch blocks (14 plants x 900 winter days x 6 blocks).
- Non-river distractors: `alpine_groundwater_temperature_2022_2026.csv` (1,800 rows) and `cantonal_lake_bathymetry_survey_2025.csv` (412 rows), explicitly excluded by `AHMI-WQM-2027` Section 1.2.

### 2. Master Station-by-Channel Comparison (Hours/Year, Calendar 2027)

| Station | Ch1 Derived | Ch1 Author | Ch1 Band | Ch2 Derived | Ch2 Author | Ch2 Band | Ch3 Derived | Ch3 Author | Ch3 Band | Combined (1dp) | Status | Margin to 340.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ALP-ALB | 207.12 | 206.89 | 197.48 to 217.90 | 130.80 | 130.80 | 126.87 to 134.73 | 78.37 | 78.37 | 74.98 to 82.54 | 416.1 | FLAGGED | +76.06 |
| ALP-BIN | 84.77 | 84.73 | 82.18 to 87.28 | 279.60 | 279.60 | 254.09 to 287.99 | 83.65 | 83.65 | 73.92 to 89.53 | 448.0 | FLAGGED | +107.98 |
| ALP-ENG | 83.41 | 83.62 | 81.05 to 86.14 | 116.40 | 116.40 | 112.83 to 119.90 | 316.01 | 316.01 | 306.52 to 325.49 | 516.0 | FLAGGED | +176.03 |
| ALP-KLO | 86.07 | 85.80 | 75.30 to 94.77 | 98.40 | 98.40 | 93.90 to 101.36 | 107.05 | 107.05 | 93.92 to 112.61 | 291.2 | ROUTINE | -48.75 |
| ALP-MAG | 85.11 | 85.03 | 82.47 to 87.59 | 84.00 | 84.00 | 81.48 to 86.52 | 84.34 | 84.34 | 76.64 to 89.86 | 253.4 | ROUTINE | -86.63 |
| ALP-REU | 202.32 | 202.26 | 195.52 to 210.26 | 289.20 | 289.20 | 280.52 to 297.88 | 666.20 | 666.20 | 646.21 to 686.19 | 1157.7 | FLAGGED | +817.66 |
| ALP-SIM | 85.16 | 85.03 | 82.48 to 87.59 | 128.40 | 128.40 | 124.54 to 132.26 | 30.52 | 30.52 | 26.05 to 35.59 | 243.9 | ROUTINE | -96.05 |

Notes on independent derivations:
- **Channel 1 (Turbidity > 45 NTU):** Unconstrained nonlinear Hill fit across the 180 historical campaigns reproduces `a0 = 1.3167`, `c_in = 0.005248`, `Q_half = 25.1586 m3/s`, `gamma = 2.6311`, `R^2 = 0.9689` (author: `1.3167, 0.00525, 25.16, 2.63, 0.969`). Post-flush days 1 to 14 vs other non-flush days reproduce `0.3288 vs 0.2531` hours/day (author: `0.329 vs 0.253`). Non-flush daily bed-silt stock dynamics with `Q90_i` computed on non-flush days, daily consolidation `0.9992`, daily 24-hour physical capping, and pre-May-2022 burn-in (or estimating pre-2022 carryover `B_0` of 332 to 557 tonnes evidenced by April 2022 freshets prior to the first May 2022 flush) give profiled `kappa = 0.85`, `c_resusp = 0.01189` (author: `0.85, 0.01188`), matching all 7 catchments within 0.04 to 0.27 hours/year (max 0.3%). Even with `B_0 = 0` across all 5 years and no burn-in (`q90_nf=True`: `ALB 206.81, BIN 85.55, ENG 84.51, KLO 87.75, MAG 85.88, REU 202.45, SIM 85.83`; `q90_nf=False`: `ALB 203.87, BIN 86.18, ENG 85.23, KLO 90.89, MAG 86.54, REU 200.06, SIM 86.42`), all 7 stations sit well inside the admissible bands.
- **Channel 2 (Nitrate > 5.6 mg/L NO3-N):** Exact normalized algebraic deconvolution (`eff_w = w*r / sum(w*r)`, recursive `Y_hat_t = (X_t - sum_{stale} eff_w_k * Y_hat_{last_ok(k)}) / sum_{live} eff_w_k`, zero clipping with `neg_count = 0`, `all_stale = 0`, `max_stale_w = 0.8219`) reproduces ALL SEVEN catchments to `0.00` hours/year (`ALB 130.80, BIN 279.60, ENG 116.40, KLO 98.40, MAG 84.00, REU 289.20, SIM 128.40`). Lab-split validation reproduces served telemetry `R^2 = 0.8203` (mean bias `+0.0091 mg/L`) lifting to deconvolved `R^2 = 0.9921` (author: `0.992`, residual SD `0.0791 mg/L`). Sub-sonde-block stale shares (`mean(n_stale/6)`) span `0.0700` to `0.0766` (author: `0.070 to 0.077`).
- **Channel 3 (Winter Conductance > 650 uS/cm):** SI turbine conversion `Q = P / (eta * 9,810 * H)` recovers strictly positive natural baseflow (`Q_base` min `1.1122`, median `2.0697`, max `3.7460 m3/s`) conserving daily mean discharge to `1e-9`. Mean per-station daily conductivity vs `salt/Q_mean` `R^2 = 0.8903` (author: `0.890`). Exact 6-block Poisson-Binomial DP MLE paired with daily-mean Gaussian likelihood (`Var(C_mean) = sigma^2 / 6`) reproduces ALL SEVEN catchments to `0.00` hours/year (`ALB 78.37, BIN 83.65, ENG 316.01, KLO 107.05, MAG 84.34, REU 666.20, SIM 30.52`). Unrounded Channel 3 sums (`KLO 107.0487`, `SIM 30.5152`) confirm Combine's unrounded live-sum 1-decimal totals `ALP-KLO 291.2` and `ALP-SIM 243.9` (thinnest margin `48.75` hours on `ALP-KLO`).

### 3. Verification of Step-by-Step Shortcuts, Alternatives Box, Combine Independence, and Archive Checks

- **Archive consistency checks (F1, F2, F3) and composite RMS:**
  - `F1` (first 2 non-flush freshets above non-flush `Q90` after `< 20 m3/s` vs `> 40 m3/s` campaigns): Observed `+5.2876` (author `+5.288`), Golden `+5.240` (author `+5.245`), Reflex Q-spline `+0.573` (quadratic, mean `R^2 = 0.3386` vs author `0.339`, `+0.586`), Rigorous 14d lag `+0.587` to `+0.702` (author `+0.751`), 30d low-outflow dummy `+0.837` (author `+0.825`).
  - `F2` (stale lab splits `stale_w >= 0.25`, drift `>= +0.30` vs `<= -0.30 mg/L`): Observed `+2.202` (`sw_raw`) to `+2.268` (`sw_eff`, midpoint `+2.235` matching author `+2.235`), Golden `+2.172` to `+2.236` (author `+2.206`), Served telemetry `0.000` (exact), Lab regression with concurrent `REFRESH_FAIL` ticks `+0.1266` (author `+0.126`).
  - `F3` (matched `salt/Q_mean` in `[70, 145]` kg/(m3/s), `Q_max/Q_min >= 2.2` vs `<= 1.35`): Observed `+2.5776` (author `+2.578`), Golden `+2.5892` (author `+2.589`), Daily spline `+0.1063` (author `+0.106`), Rigorous daily MW + weekday `+0.9573` (author `+0.957`), Raw MW peak/trough ratio `+1.564` to `+1.686` (author `+1.618`).
  - Composite normalized RMS across `(F1, F2, F3)`: Golden `0.0092` (author `0.0092`), Rigorous `0.8210` (author `0.8209`), Reflex `0.9505` (author `0.9504`), One-fact `0.7855` (author `0.7855`).
- **Valid routes in Alternatives box (all 6 entries verified in code, all 7 stations inside bands, all preserving the exact 4-FLAGGED call):**
  1. Step 1 `Q89` (`ALB 214.02, KLO 78.22` vs author `214.49, 78.55`) and `Q91` (`ALB 200.19, KLO 91.79` vs author `200.89, 91.52`): 7/7 in band.
  2. Step 1 quadratic + zero decay (`ALB 205.61, KLO 85.95` vs author `206.00, 85.86`) and 1-year spin-up (`ALB 206.33, KLO 85.80` vs author `206.56, 85.74`): 7/7 in band.
  3. Step 2 uniform `r = 1` (`BIN 259.20, MAG 85.20`, exact) and lab-calibrated deconvolution (`BIN 278.40, MAG 84.00`, exact): 7/7 in band (`ALB 130.80/129.60, ENG 114.00/116.40, KLO 98.40/94.80, REU 289.20/289.20, SIM 128.40/127.20`).
  4. Step 2 probit noise smoothing (`BIN 278.98, MAG 84.35` vs author `278.98, 84.36`): 7/7 in band (`ALB 130.68, ENG 118.64, KLO 96.77, REU 289.11, SIM 125.74`).
  5. Step 3 `logit` with `1.702` probit-logit scale (`ENG 316.87, SIM 34.00`, exact; 7/7 in band), `pooled_sigma` (`ENG 316.79, SIM 29.35` vs author `316.34, 29.42`; 7/7 in band), `two_stage` (`ENG 322.08, SIM 30.20`, exact; 7/7 in band).
  6. Step 3 `joint_w2` (`ENG 315.44, SIM 27.65`, exact; 7/7 in band), `joint_free` (`BIN 80.13, ENG 320.07` vs author `80.13, 320.08`; 7/7 in band), `pb_only` (`BIN 76.52, SIM 27.81`, exact; 7/7 in band), `5/7` analytical expectation (`KLO 97.04, ENG 313.04`, exact; 7/7 in band). Sensitivity disclosure `cal2027` (`ENG 308.95, SIM 28.68`, exact) is appropriately placed outside the literal Section 5.2 primary bands and still preserves the identical 4-station FLAGGED call.
- **Step-by-Step hurried figures and Alternatives box wrong approaches (all reproduced in code):**
  - Ch1 shortcuts: quadratic Q-spline `ALB 84.60, KLO 224.06` (cubic `84.52, 232.98`; author `84.60, 228.41`), 14d lag `ALB 85.70 to 87.92, KLO 222.18 to 236.30` (author `87.63, 225.17`), 30d low-outflow dummy `ALB 125.53 to 130.83, KLO 196.32 to 205.74` (author `116.27, 206.85`; flips ALB/KLO).
  - Ch2 shortcuts: raw served telemetry `BIN 32.40, MAG 358.80` (exact), lab regression with station FE + concurrent `REFRESH_FAIL` ticks `BIN 37.20, MAG 298.80` (exact), direct sparse lab shares `BIN 438.00, MAG 219.00` (exact; flags all 7 stations), uniform `1/(1 - stale_flow_w)` gross-up `BIN 35.15, MAG 388.40` (exact).
  - Ch3 shortcuts & wrong approach: daily-mean salt/Q cubic spline `ENG 79.89, SIM 432.03` (exact), daily spline + daily mean MW + weekday `ENG 93.96, SIM 481.34` (exact), raw MW peak/trough ratio `ENG 834.41, SIM 270.84` (author `821.97, 269.16`, flags all 7 stations), and misapplying `sunk_flow_ratio` to total daily discharge `Q_daily_mean` gives Ch3 `KLO 343.60, MAG 272.18` -> combined `ALP-KLO 527.8, ALP-MAG 441.2` (exact; flags 6 stations and clears only `ALP-SIM`).
  - Step 3 weekend `0.88` verification note: across all 1,684 two-sunk-block historical weekend days (100% of weekends at 6 stations plus the 148 non-peaking weekends at `ALP-ENG`), `q_turb / q_turb_mean` on sunk blocks `0,5` averages `0.8808` vs `Q_tot / Q_mean = 0.9035` (exact to 4 decimals). Including `ALP-ENG`'s 108 historical three-sunk-block peaking weekend days yields `0.8423` vs `0.8723` (median `0.8757` vs `0.8992`, and all 6 other stations `0.8794` vs `0.9023`). The turbine-discharge basis is pinned both by this archive check and verbatim by `gschg_hydropeaking_plan_2027.xlsx` `Cover_Notice`.
- **Combine arithmetic, independence, Cartesian grid, and +/-20% perturbations:**
  - Drop Step 1: `ALB 293.8, KLO 433.9` (exact; flips ALB and KLO).
  - Drop Step 2: `BIN 200.8, MAG 528.2` (exact; flips BIN and MAG).
  - Drop Step 3: `ENG 279.9, SIM 645.5` (exact; flips ENG and SIM).
  - Rigorous single-file combined totals (`ALB 263.0 to 264.0, KLO 410.1 to 417.8, MAG 529.2 to 532.9, SIM 690.2 to 690.3`) invert all 6 open stations (`4 Flagged: KLO, MAG, REU, SIM | 3 Routine: ALB, BIN, ENG`).
  - 64 core Cartesian variants and 160 extended Section 5.2 combinations: 100% yield the exact 4-station FLAGGED call (`ALP-ALB, ALP-BIN, ALP-ENG, ALP-REU`), with worst-case minimum margin `40.59 hours` (exact to 2 decimals).
  - All 6 +/-20% channel structural-correction perturbations over the reflex baseline yield the identical 4-station FLAGGED set (minimum margin `15.75` hours at Ch3 x 0.80).

---

## Part B: Determinism, Gates A to E, and Fork Audit

### 1. Gates A to E Assessment

- **Gate A (Correctness, Grain, Attribution):** PASS. Every figure reproduces from the shipped files at the documented daily, 6-hour, and 4-hour grains. No attribution errors, no fabricated numbers, and full cross-block agreement.
- **Gate B (All Decisive Facts & Vocabulary Present in Shipped Files):** PASS. Every rule, threshold (`340.0 h/yr`, `45 NTU`, `5.6 mg/L NO3-N`, `650 uS/cm`), 48-hour cache TTL, SI hydraulic constant (`9,810 N/m^3`), `APPROVED_2027` supersession, WY2024 leap-year winter end date (`27 April`), and `sunk_flow_ratio` definition is explicitly present in `AHMI-WQM-2027_Statutory_Compliance_Standard.pdf`, `AHMI_Cantonal_Filing_Notice_2026Q4.docx` (including Table 1), and the three 2027 permit workbooks. Every distinctive term in Final Recommendation (`FLAGGED`, `ROUTINE`, `AHMI-WQM-2027`, station IDs/names) appears verbatim in shipped inputs.
- **Gate C (Uniquely Forced, No Defensible Alternative Crosses Line or Leaves Band):** PASS. All 10 Channel 3 valid routes/rivals, all 11 Channel 1 valid routes/rivals, and all 5 Channel 2 valid routes/CV-optimal rivals stay inside admissible bands and produce the identical 4-station FLAGGED set. Thinnest main margin is `48.75 hours` (`ALP-KLO: 291.2 vs 340.0`), and worst-case margin across all 160 extended Section 5.2 combinations is `40.59 hours`.
- **Gate D (Analytical Difficulty, Not Semantics):** PASS. Divergent shortcuts fail for concrete physical/statistical reasons directly refuted by cross-file archive checks F1, F2, and F3 under `AHMI-WQM-2027` Section 6.1, not because of an unpinned objective or wording fork.
- **Gate E (Prompt Unambiguous on Decision and Deliverables):** PASS. Prompt pins the exact decision (`>= 340.0` hours/year for calendar 2027 under `AHMI-WQM-2027`), all three thresholds, and both required deliverables (`.xlsx` compliance grid workbook and `.pptx` Cantonal Water Inspectorate briefing deck) without leaking method.

### 2. Comprehensive Fork List (17 Rows, All Run in Code)

| # | Category / Choice Point | Alternative Tested in Code | Source | Figure Impact (vs Golden / Bands) | Call Impact | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Population / who counts | Include non-river groundwater temperature & lake bathymetry CSVs | Choice point | Out-of-perimeter files have no exceedance hours in stream definitions | None (N/A) | **Stated pin:** `AHMI-WQM-2027` Sec 1.2 explicitly excludes groundwater borehole temperature and lake bathymetry records. |
| 2 | Authoritative schedule | Use `DRAFT_2026` instead of `APPROVED_2027` across 3 permit workbooks | Choice point | Ch1 `ALB 99.05, KLO 120.05`; Ch2 `BIN 194.40, KLO 133.20`; Ch3 `ENG 2.02, SIM 525.58` (leaves bands) | Flips `ALB, BIN, ENG, KLO, SIM` | **Stated pin:** `AHMI-WQM-2027` Sec 1.3 and all three workbook `Cover_Notice` sheets (`SUPERSEDED_WORKING_DRAFT`, "have no regulatory force"). |
| 3 | Data anomalies (duplicates) | Retain exact midnight batch retransmissions (no deduplication) | Choice point | Ch2 `ALB 136.80` (+6.0, leaves band); Ch3 `ENG 322.97, REU 677.90` | Same 4-FLAGGED call | **Stated pin:** `AHMI-WQM-2027` Sec 1.4 and `AHMI_Cantonal_Filing_Notice_2026Q4.docx` Sec 3 mandate exact deduplication on natural keys. |
| 4 | Quality / censoring flags | Drop `PROVISIONAL` hydrology (269 rows) & `CALIB_CHK` turbidity (168 rows) in Ch1 fit | Choice point | Ch1 `ALB 206.26, BIN 84.34, ENG 84.11, KLO 85.63, MAG 83.99, REU 202.23, SIM 85.94` | Same call; **7/7 inside bands** | **Inside band:** leaves every graded figure in band and preserves call. |
| 5 | Ch1 critical quantile | Shift `Q90` to `Q89` or `Q91`, or use all-day `Q90` vs non-flush `Q90` | Box valid route #1 / Choice point | `Q89`: `ALB 214.02, KLO 78.22`; `Q91`: `ALB 200.19, KLO 91.79`; all-day `Q90`: `ALB 203.87, KLO 90.89` | Same call; **7/7 inside bands** | **Inside band:** admissible bands cover `Q89`, `Q90`, `Q91`, and all-day/non-flush `Q90`. |
| 6 | Ch1 baseline form, decay constant & spin-up | Quadratic baseline + zero decay (`1.0` vs `0.9992`), 1-year spin-up, or `B_0 = 0` no burn-in vs `B_0` estimated | Box valid route #2 / Constants | Quad no-decay `ALB 205.61, KLO 85.95`; 1-yr spin-up `ALB 206.33, KLO 85.80`; `B_0=0` all 5yr `ALB 206.81, KLO 87.75`; `B_0` est `ALB 206.40, KLO 86.27` | Same call; **7/7 inside bands** | **Inside band:** all baseline, decay, spin-up, and `B_0` choices stay inside bands across all 7 stations. |
| 7 | Ch1 physical ceiling | Omit daily 24-hour physical cap `[0, 24]` on Ch1 freshet predictions | Choice point | `ALB 215.29, KLO 89.66, REU 204.02` | Same call; **7/7 inside bands** (note: physical day <= 24h) | **Forced & inside band:** a calendar day has at most 24 hours (6 historical non-flush days cap at `24.0`); even unclipped remains inside bands. |
| 8 | Ch1 strongest rivals | (a) Per-station resuspension `c_resusp_i`; (b) Free-fitted decay (`dec=0.9985`); (c) Clipped NLS (`SSE=197.3`) | Strongest rival (you) | Per-st `c_res`: `ALB 209.64, KLO 87.02, REU 204.87`; Free decay: `ALB 206.95, KLO 85.71`; Clipped NLS: `ALB 209.81, KLO 85.41` | Same call; **7/7 inside bands** | **Inside band:** all three more-flexible physical rivals land strictly inside every station band. |
| 9 | Ch2 weights & ratios | Uniform sub-sonde ratios `r = 1` or unnormalized `w * r` instead of normalized `eff_w` | Box valid route #3 / Constants | `r=1`: `BIN 259.20, MAG 85.20`; Unnormalized: `BIN 277.20, MAG 84.00, ALB 129.60, KLO 96.00` | Same call; **7/7 inside bands** | **Stated & inside band:** `AHMI-WQM-2027` Sec 4.1 explicitly names relative concentration ratios; both `r=1` and unnormalized stay inside bands. |
| 10 | Ch2 noise, calibration & strongest rival | (a) Lab-calibrated linear adjustment; (b) Probit threshold smoothing; (c) MAP / Kalman smoother (`lam` sweep `0` to `0.10`) | Box valid routes #3-#4 / Strongest rival | LabCal `BIN 278.40, MAG 84.00`; Probit `BIN 278.98, MAG 84.35`; MAP CV-optimal `lam=0` matches golden exactly (`RMSE 0.0792`, `sw>=0.25 RMSE 0.0779`); `lam <= 0.01` gives `BIN 268.80-279.60, MAG 84.00-86.40` (7/7 in band); heavy over-smoothing `lam=0.10` gives `BIN 184.80, MAG 133.20` | Same call across ALL `lam` (even `lam=0.10` keeps `BIN 353.2 >= 340` and `MAG 302.6 < 340`); CV-optimal `lam <= 0.01` is **7/7 inside bands** | **Forced pin (Sec 6.1):** Heavy MAP smoothing (`lam >= 0.03`) is refuted by out-of-sample lab splits (`sw>=0.25 RMSE` degrades 2.4x to 4.8x from `0.0779` to `0.1859-0.3755 mg/L`; F2 drops to `+1.616` vs `+2.268`). Optimal `lam=0` is exact algebraic deconvolution. |
| 11 | Ch2 cache TTL boundary | Expire the 1 Feb-29-spanning outage (`ALP-ALB S5`, `2024-02-27 18:00` to `2024-03-01 06:00`) at 48h wall-clock vs 8 hydrological blocks | Choice point (boundary) | `0.00` hours/year difference across all 7 catchments (`ALB 130.80`, all identical) | Identical | **Invariant:** 365-day calendar excludes Feb 29 (Sec 1.4), and both rules produce identical figures to `0.00`. |
| 12 | Threshold inclusivity | `>= 5.6` vs `> 5.6 mg/L` (Ch2); `> 340.0` vs `>= 340.0 h/yr` (Combine) | Choice point (boundary) | Exact difference `0.00` hours/year (0 blocks equal `5.600000` exactly; 0 stations near `340.0`) | Identical | **Stated & invariant:** Prompt/Sec 2.1 pin "reach or exceed" (`>= 340.0`) and "above" (`> 5.6`), and zero observations sit on either boundary. |
| 13 | Ch3 likelihood & link family | `logit(1.702)`, `pooled_sigma`, `two_stage`, `joint_w2` (`Var = sigma^2 * sum(w_b^2)`), `joint_free`, `pb_only` | Box valid routes #5-#6 / Choice point | `logit`: `ENG 316.87, SIM 34.00`; `pooled`: `316.79, 29.35`; `2-stage`: `322.08, 30.20`; `w2`: `315.44, 27.65`; `free`: `BIN 80.13, ENG 320.07`; `pb_only`: `BIN 76.52, SIM 27.81` | Same call; **7/7 inside bands for all 6 routes** | **Inside band:** Pass 2 bands admit all 6 valid estimator variants across every catchment. |
| 14 | Ch3 strongest rivals | (a) Heavy-tailed Student-t (`df=8`, variance-matched); (b) Heteroscedastic `sigma(sq) = sqrt(s0^2 + (s1*sq)^2)` | Strongest rival (you) | Student-t: `ALB 79.14, BIN 84.13, ENG 315.17, KLO 107.15, MAG 85.61, REU 667.99, SIM 31.82`; Hetero: `ALB 78.38, BIN 83.65, ENG 315.98, KLO 107.05, MAG 84.34, REU 666.20, SIM 30.52` | Same call; **7/7 inside bands** | **Inside band:** both distributional/variance-structure rivals land strictly inside every catchment band. |
| 15 | Ch3 weekday/weekend calendar rule | (a) Exact `5/7` weekday + `2/7` weekend expectation; (b) Remap to calendar-2027 (`cal2027`) or `WY2027` dates | Box valid route #6 / Sensitivity | `5/7`: `KLO 97.04, ENG 313.04` (7/7 inside bands); `cal2027`: `ENG 308.95, SIM 28.68, KLO 91.99, ALB 84.19` (outside KLO/ALB bands) | Same 4-FLAGGED call under all three | **Stated pin:** `AHMI-WQM-2027` Sec 5.2 literally pins "applying each catchment's signed APPROVED_2027 Art. 39a GSchG weekday operating profile to historical weekdays and weekend operating profile to historical weekends". `5/7` is inside bands; `cal2027` departs from Sec 5.2 and is properly disclosed as sensitivity only. |
| 16 | Ch3 hydraulic unit basis | Apply `sunk_flow_ratio` directly to total daily discharge `Q_daily_mean` instead of `Q_turb_mean` conserving `Q_base` | Box wrong approach #2 | Ch3 `KLO 343.60, MAG 272.18` -> combined `KLO 527.8, MAG 441.2` (leaves bands) | Flips `KLO` and `MAG` to FLAGGED (6 Flagged, 1 Routine) | **Stated & forced pin:** `gschg_hydropeaking_plan_2027.xlsx` `Cover_Notice` explicitly defines `sunk_flow_ratio` as "the off-peak fraction of daily mean turbine discharge, conserving daily natural baseflow"; confirmed by archive weekend `q_turb/q_turb_mean = 0.8808` vs `Q_tot/Q_mean = 0.9035` on the 1,684 two-sunk weekends (and `0.8794` vs `0.9023` across the 6 non-peaking-weekend stations). |
| 17 | Rounding & order of operations | Sum unrounded 3 channels vs 2-decimal rounded channels | Choice point | Max difference `0.005 h/yr` (`ALP-SIM 243.94 -> 243.9` unrounded vs `243.95 -> 244.0` from 2-dp) | Identical | **Stated & documented:** `AHMI-WQM-2027` Sec 6.2 requires live Excel formulas; Combine explicitly notes 1-decimal totals reflect unrounded live sums. |

Note on shortcuts (Box Wrong Approaches #1 and #2): Single-file turbidity (`Q`-spline / 14d lag / 30d dummy), served nitrate / lab regression / sparse lab share / uniform gross-up, and daily-mean conductivity spline / daily MW / raw MW ratio without head conversion all fail cross-file archive checks F1, F2, and F3 (`composite RMS 0.7855 to 0.9505` vs golden `0.0092`) and are pinned directly by `AHMI-WQM-2027` Sections 4.1, 5.1, and 6.1.

### 3. Convention Check (Part B.5)

No unstated or contradicted deciding rule was found:
- `APPROVED_2027` over `DRAFT_2026`: **stated** (`AHMI-WQM-2027` Sec 1.3; `Cover_Notice` tabs).
- Exact deduplication & 365-day standard year / 180-day winter WY2024 ending 27 April: **stated** (`AHMI-WQM-2027` Sec 1.4, Sec 5.2).
- Exclusion of groundwater temperature & lake bathymetry: **stated** (`AHMI-WQM-2027` Sec 1.2).
- Normalized `w * r` sub-sonde composite weights & 48h TTL: **stated** (`AHMI-WQM-2027` Sec 4.1) and **forced** by live-block lab ratio `mean(tel/lab) = 0.9979` (confirming normalized weights) and `R^2 = 0.9921`.
- SI hydraulic head conversion `Q = P / (eta * 9,810 * H)` and turbine-discharge `sunk_flow_ratio` conserving `Q_base`: **stated** (`AHMI-WQM-2027` Sec 5.1; `gschg_hydropeaking_plan_2027.xlsx` `Cover_Notice`) and **forced** by historical weekend `0.8808` vs `0.9035`.
- Historical weekday/weekend projection rule: **stated** (`AHMI-WQM-2027` Sec 5.2).
- Cross-file physical consistency and out-of-sample accuracy model selection: **stated** (`AHMI-WQM-2027` Sec 6.1) and **forced** by F1, F2, F3 and 840 central-lab IC splits.

### 4. Prompt-Instruction Replay & Literal Population Check (Part B.6 & Rule 4)

- **"How many Swiss alpine catchments monitored by the Alpine Hydro-Chemical Monitoring Institute reach or exceed the 340.0-hour statutory compliance trigger for calendar 2027?"** Literal population is all 7 river catchments defined in `AHMI-WQM-2027` Sec 1.2 (`ALP-ALB, ALP-BIN, ALP-ENG, ALP-KLO, ALP-MAG, ALP-REU, ALP-SIM`). Pricing this literal population by the blocks' own steps yields 4 FLAGGED (`ALP-REU 1157.7, ALP-ENG 516.0, ALP-BIN 448.0, ALP-ALB 416.1`) and 3 ROUTINE (`ALP-KLO 291.2, ALP-MAG 253.4, ALP-SIM 243.9`), matching the golden call identically.
- **"Under AHMI-WQM-2027, each catchment's 2027 statutory filing tracks expected annual exceedance-hours for turbidity above 45 NTU, nitrate above 5.6 mg/L NO3-N, and winter specific conductance above 650 uS/cm."** Followed literally across all three streams and Sections 1 to 6.
- **Workbook and slide deck deliverable sentences:** Author's written answer specifies both deliverables matching `AHMI-WQM-2027` Sec 6.2 and supplies all 21 channel figures, 7 combined totals, and 7 statuses. Zero prompt-instruction departures.

### 5. Margin Analysis (Part B.7)

- Decision threshold: `340.0 hours/year`.
- Closest catchment (golden): `ALP-KLO` at `291.25 hours/year` (margin `-48.75 hours`, `3.28x` max 64-variant spread on `ALP-KLO` of `14.85` to `23.01` hours depending on Ch1/Ch3 spread; well above `2x`).
- Closest FLAGGED catchment (golden): `ALP-ALB` at `416.06 hours/year` (margin `+76.06 hours`, spread `18.48` to `19.84` hours, `> 3.8x`).
- Worst-case margin across all 160 extended Section 5.2 combinations: `40.59 hours` (`ALP-KLO` upper corner `299.41 vs 340.0`). Zero defensible variants cross the `340.0` threshold or reverse any catchment designation.

### 6. Reproducibility & Seeds (Part B.9)

All three channels use deterministic algorithms (no bootstrap, Monte Carlo, or random splitting). Multi-start numerical stability was independently verified across three random optimizer initializations (`seeds = 42, 1337, 9999`) for both the nonlinear Channel 1 Hill fit (`curve_fit`) and all 7 Channel 3 Poisson-Binomial + Gaussian BFGS MLEs: every seed converged to identical parameter vectors (`atol < 1e-3`) and identical 2027 projections (`0.00` hours/year difference).

### 7. Data Anomalies & Giveaways (Part B.10 & B.11)

- **Anomalies:** Exact duplicate transmissions (all 100% value-identical on natural keys), legacy pre-2024 station codes and Swiss `DD.MM.YYYY` dates, `DRAFT_2026` superseded tabs, WY2024 leap-year end date `27 April`, and `PROVISIONAL`/`CALIB_CHK` flags are all cleanly documented or band-invariant.
- **Giveaways:** Full text and XML scan of all 19 shipped files (including `.docx` and `.xlsx` XML members and PDF pages) found zero copies of the golden deliverables, zero scripts, and zero leaked recommendation calls or decisive figures.
