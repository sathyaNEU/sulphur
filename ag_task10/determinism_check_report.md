# Determinism Check Report (Holistic Audit v6, Determinism Mode): ag_task10

Scope: Pre-platform Holistic Audit v6 (Step 0, Part A, Part B only), run 2026-12-08 against `/tmp/holistic-ag_task10/` (`mode: determinism`, `created: 2026-12-08T14:20:26`, `input_files: 18`, `answer_fields: final recommendation, supplementary questions, step-by-step, alternative answers / paths`).
Manifest MD5 hashes:
- `prompt.txt`: `29528feaf4df52cd5a11235c74c0ed5b`
- `target.zip`: `d60021053eed36603a6de152ce3c461b`
- `submission.md`: `0876e290698e0c5cdbd2d637f048af40`

## Verdict Summary

- **Verdict:** DETERMINISTIC (7-branch Switch/Retain call is uniquely forced across all 32 defensible analytical forks; graded figure bands in `submission.md` require widening to cover strong standard rivals that preserve the same call)
- **Disposition:** FIX_NOW (answer-block edits only in `submission.md`; zero changes to `prompt.txt` or `target.zip`)
- **correctness:** `correct`
- **figures_checked:** 51 deciding figures verified from scratch in code (21 branch-step figures, 7 gross benefits, 7 firm costs, 7 net surpluses, 3 portfolio totals, 6 Box valid-route / lattice figures); 51/51 agree within rounding (<= 0.01 EUR M for deterministic steps and <= 0.04 EUR M MC sampling noise for stochastic routes)
- **mismatches:** 0 material numerical mismatches (4 minor Step-by-Step prose precision notes documented in Fix)
- **decision_reproduces:** `yes` (Switch `LYON-CHIM`, `MARS-PORT`, `TOUL-AERO`, `NANT-NAVA`; Retain `LILL-TEXT`, `STRAS-MACH`, `GREN-ELEC`; 0 call flips across all 32 defensible forks and joint worst-case stress tests)
- **determinism:** `pinned` on the 7-branch renewal recommendation and governing conventions; `not_pinned` on the currently narrow Step 1, Step 2, and Step 3 branch figure bands because strong, field-standard alternative estimators move graded branch figures outside the stated bands without flipping any branch decision (closable strictly in `submission.md` via FIX_NOW)
- **unpinned_forks:**
  1. **Step 1 strongest standard rival (`F07`: Catastrophe-peril filtered direct MLE across all `N >= 1`)**: Filtering `site_property_claims_2019_2026.csv` on the three corridor catastrophe perils (`FLOOD_STORM_SURGE`, `REGIONAL_GRID_SURGE`, `CONVECTIVE_HAIL_WIND`) eliminates 10 accidental two-site local-peril coincidences (9 at `N >= 4`) that bias `p_hit` down from `0.666` to `0.638` and uses all 833 single-site corridor-peril events (`p_hit = 0.6588`, `lambda = 3.5599`, `log_mean = -1.9198`, `log_sd = 0.5791`). Figures: `LYON-CHIM` 11.12 (band 9.65-10.79), `MARS-PORT` 9.32 (7.80-8.55), `TOUL-AERO` 0.70 (0.53-0.67), `NANT-NAVA` 0.48 (0.37-0.46), `LILL-TEXT` 0.10 (0.03-0.24), `STRAS-MACH` 0.63 (0.49-0.60), `GREN-ELEC` 0.70 (0.54-0.66) EUR M. Leaves 6 of 7 Step 1 bands; **0 call flips** (same Switch/Retain slate). NO PIN FOUND in prompt or PDFs prohibiting peril separation. (Note: even removing only the 10 accidental local pairs while keeping the author's exact `N >= 4/3` multi-site estimator (`F08`), or shifting cutoffs to `N >= 3/2` (`F09`), or using branch-specific `lambda_b` (`F10`) pushes `MARS-PORT` to 8.62-8.94 EUR M, above the current 8.55 cap, with 0 call flips.)
  2. **Step 2 strong standard rivals (`F18`: Closed-form Gamma Method-of-Moments using empirical sample CV = 0.6127; `F14`: Direct unrescaled group-year ratio bootstrap; `F22`: Recent 2024-2026 window)**: Standard actuarial Gamma MoM (`cv = sd(lr)/mean(lr) = 0.6127`) yields `LYON-CHIM` 4.76 (band 3.67-4.34), `MARS-PORT` 4.69 (3.60-4.27), `TOUL-AERO` 3.98 (3.08-3.62), `NANT-NAVA` 5.00 (3.86-5.22), `LILL-TEXT` 3.90 (3.01-3.53), `STRAS-MACH` 1.46 (1.18-1.41), `GREN-ELEC` 3.74 (2.91-3.41) EUR M (6 of 7 outside bands; **0 call flips**). Unrescaled empirical bootstrap (`F14`) puts `TOUL-AERO` 3.64, `LILL-TEXT` 3.61, and `GREN-ELEC` 3.47 slightly above current upper bounds (0 call flips). Recent 2024-2026 window (`F22`) yields 4.64, 4.56, 3.91, 4.92, 3.87, 1.49, 3.70 (0 call flips). NO PIN FOUND fixing Gamma MLE/LN-variance matching over Gamma MoM or rescaled over unrescaled bootstrap.
  3. **Step 3 strongest standard rivals (`F28`: Plant+Year TWFE-IV / DiD-IV using the 2025 high-compliance prerequisite shock; `F27`: Plant+Year TWFE on 2021-2026; `F29`: Proportional log-loss-rate 2SLS; `F24`: Unweighted 2SLS + plant-count `P_2026`; `F26`: 2025 District-Trial 2SLS with branch+class FE)**: Because plants exhibit a strong time-invariant risk fixed effect (year-to-year untreated correlation `0.64`) and switch sensor status frequently across years (`1,149` plants switch across 2021-2026), cross-sectional 2021-2024 2SLS (`0.02906 +/- 0.00445` plant-clustered SE) has wide sampling uncertainty, whereas within-plant DiD-IV / TWFE-IV (`2025` prerequisite trial minus `2021-2024` plant baseline, `LATE = 0.02454 +/- 0.00139` district-clustered SE) and Plant+Year TWFE (`2021-2026`, `0.02534 +/- 0.00048`; passes strict exogeneity lead/lag test `p = 0.82` / `0.89` on 2021-2024 and achieves `0.007` error vs `0.227` on the 2025 out-of-time trial) are over 3x more precise. `F28` (TWFE-IV) yields `LYON-CHIM` 1.38, `MARS-PORT` 1.02, `TOUL-AERO` 6.14, `NANT-NAVA` 1.30, `LILL-TEXT` 1.55, `STRAS-MACH` 1.22, `GREN-ELEC` 1.74 EUR M; `F27` (TWFE) yields 1.42, 1.05, 6.33, 1.34, 1.60, 1.26, 1.80 EUR M; `F29` (proportional log-rate 2SLS, `-46.46%`) yields 1.85, 1.43, 7.56, 1.71, 1.91, 1.50, 2.27 EUR M. All three push 7 of 7 branches outside the current +/-3% Step 3 bands while producing **0 call flips** (`TOUL-AERO` remains Switch at +1.06 to +1.26 EUR M even under TWFE-IV/TWFE). NO PIN FOUND restricting causal estimation to cross-sectional 2021-2024 additive 2SLS over panel DiD-IV, TWFE, or log-rate 2SLS.
- **giveaway_check:** `clean` (zero decisive outputs, recommendations, or scripts appear in any of the 18 shipped input files; all 3 distractor files are authentic unrelated corporate administration records explicitly excluded by `MAIR_Reinsurance_Capital_Standard_2027.pdf` Section 1.1; all distinctive recommendation terms appear in the shipped documents; all PDF issue dates are `2026-12-14` through `2026-12-18`, prior to the `2027-01-01` effective date).

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, supplementary answers (all 7 branches across Steps 1, 2, 3 with point estimates and bands), step-by-step solution (`Independent step 1` through `Independent step 3` plus `Combine`), and `Alternative Answers / Paths` (6 valid routes and 2 tempting wrong approaches) are all populated with computed figures.
2. **Inputs belong to this task:** PASS. All 18 files in `inputs/` match Mutuelle d'Assurance Industrielle du Rhone (MAIR), its seven underwriting branches (`LYON-CHIM`, `MARS-PORT`, `TOUL-AERO`, `NANT-NAVA`, `LILL-TEXT`, `STRAS-MACH`, `GREN-ELEC`), and treaty year 2027. Full PDF text and table extraction, XLSX sheet/visibility inspection, and CSV profiling confirmed zero hidden sheets, zero nulls, and 100% key integrity after deduplication and legacy code mapping.

---

## Part A: Solution Correctness

### A1-A4. Independent Derivation and Comparison Against Author Figures

All inputs were independently profiled, deduplicated on primary keys (`68` exact duplicates removed on `claim_id` -> `5,025` rows; `195` on `working_claim_id` -> `63,409` rows; `165` on `pilot_record_id` -> `34,560` rows), mapped from Q1-2024 legacy branch codes (`MR-B1` through `MR-B7`) via `branch_code_crosswalk.csv`, and reconciled (`captive_settlement_ledger_2019_2026.csv` reconciles across all 224 group-years to machine precision `< 1e-13`; `machinery_plant_register_2026.csv` reconciles identically to `branch_endorsement_rollout_2027.xlsx` across all 1,440 plants).

Independent derivation first surfaced the three strong standard rivals carried into Part B (`CatDir` peril-filtered MLE for Step 1, `GamMLE`/`GamMoM` for Step 2, and `TWFE-IV`/`TWFE`/`2021-2025 2SLS` for Step 3). Replaying the author's stated methods reproduces every single filed figure to rounding precision:

| Branch | Step 1 Derived (Author) | Step 2 Derived (Author) | Step 3 Derived (Author) | Gross Derived (Author) | Firm Cost (Author) | Net Surplus Derived (Author) | Call | Status |
|---|---|---|---|---|---|---|---|---|
| `LYON-CHIM` | 9.953 (9.95) | 4.128 (4.13) | 1.633 (1.63) | 15.715 (15.71) | 9.80 (9.80) | +5.915 (+5.91) | Switch | Agree |
| `MARS-PORT` | 8.293 (8.29) | 4.059 (4.06) | 1.207 (1.21) | 13.560 (13.56) | 9.25 (9.25) | +4.310 (+4.31) | Switch | Agree |
| `TOUL-AERO` | 0.607 (0.61) | 3.468 (3.47) | 7.264 (7.26) | 11.339 (11.34) | 9.15 (9.15) | +2.189 (+2.19) | Switch | Agree |
| `NANT-NAVA` | 0.415 (0.42) | 4.283 (4.28) | 1.536 (1.54) | 6.234 (6.23) | 4.65 (4.65) | +1.584 (+1.58) | Switch | Agree |
| `LILL-TEXT` | 0.092 (0.09) | 3.404 (3.40) | 1.834 (1.83) | 5.330 (5.33) | 7.15 (7.15) | -1.820 (-1.82) | Retain | Agree |
| `STRAS-MACH` | 0.548 (0.55) | 1.338 (1.34) | 1.442 (1.44) | 3.328 (3.33) | 6.95 (6.95) | -3.622 (-3.62) | Retain | Agree |
| `GREN-ELEC` | 0.605 (0.60) | 3.276 (3.28) | 2.062 (2.06) | 5.942 (5.94) | 9.75 (9.75) | -3.808 (-3.81) | Retain | Agree |

**Portfolio totals and claims verified in code:**
- Total binding `FIRM_2027` cost: `56.70 EUR M` (3 superseded `INDICATIVE_2026` rows dropped per Section 1.1). Matches `56.70`.
- Combined Switch surplus (4 branches): `+13.997 -> +14.00 EUR M` (author `+14.00`). Combined Retain surplus (3 branches): `-9.250 -> -9.25 EUR M` (author `-9.25`).
- Step 1 intermediates: `2,659` 72-hour greedy windows, `1,111` multi-site (`n_sites_hit >= 2`) occurrences; severity `log_mean = -1.9351`, `log_sd = 0.5908`, `mean = 0.1714` (exact); `p_hit = 0.6375` (`0.0025` grid MLE; continuous MLE `0.6386`, `NLL = 479.843` vs `479.849`); `lambda = 3.4283` at `p = 0.6375` (`3.4238` at `p = 0.6386`); trailing 2024-2026 (`LYON 0.04, MARS 0.02, LILL 4.82`) and linear TIV (`LYON 0.18, MARS 0.08, LILL 8.49`) match exactly; OOT 2024-2026 regime MAE `0.118` (author `0.113`, MC draw-order diff).
- Step 2 intermediates: pooled loss rate `0.030349` (`0.03035`), 224 group-years `log_sd = 0.5378`, mean HHI `0.2204`, within-group residual `sd(log(sub_lr) - log(grp_lr), ddof=1) = 0.2260`, `sig_common = 0.5272` (all exact); deterministic mean plug-in `0.00 EUR M` across all 7 branches (max group expected loss is `2.16 EUR M` below attachment); standalone `NANT-NAVA 0.69`, `STRAS-MACH 0.19` (exact with pooled group `log_sd`); exposure-scaled trailing 2024-2026 `STRAS-MACH 1.52` (exact); OOT 2024-2026 stratum MAE `0.210` vs standalone `0.748` and deterministic `0.798` (author `0.213`, `0.756`, `0.798`).
- Step 3 intermediates: as-treated TIV-weighted OLS (`br+cls+yr+age`) `0.004133` (`0.00413`), unadjusted voucher lift `+29.26 pp` (`F = 553.2` in FE 2SLS), unadjusted ITT `0.00858` (`0.86` per 100M TIV), TIV-weighted 2SLS LATE `0.02906` (exact); 2025 prerequisite trial `d_hi = 91.41%`, `d_lo = 25.82%`, lift `+65.58 pp`, realized reduction `1.68` per 100M TIV, F3 error `0.227` (exact); 2026 baseline compliance `TOUL-AERO 19.37%` (+74.63 pp), `GREN-ELEC 71.83%` (+22.17 pp), pooled jump `+44.64 pp`, full-coverage double-counting `GREN-ELEC 8.74` (exact).
- Independence lattice claims (Combine item 2): replacing S1 with LinTIV flips `LYON-CHIM` to `-3.86`, `MARS-PORT` to `-3.91`, `LILL-TEXT` to `+6.58` (all exact); replacing S2 with standalone flips `NANT-NAVA` to `-2.00` (exact); replacing S3 with unscaled ITT flips `TOUL-AERO` to `-2.93` (exact).
- Alternatives box verification:
  - Box Valid Routes 1-6 reproduce cleanly: V1 `EmpBoot` (`9.84, 8.18, 0.05` vs `9.83, 8.17, 0.06`), V2 `Analytic Gamma` (`9.85, 8.18, 0.05` vs `9.86, 8.19, 0.10`), V3 `BootSc` (`4.12, 1.34` exact), V4 `MC4124` (`4.38, 1.35` vs `4.34, 1.36`), V5 `WaldUnj` (`7.33, 2.08` exact), V6 `Joint Boot+Boot+Wald` (`+5.84, +4.22, +2.26, +1.41, -1.76, -3.65, -3.75` vs `+5.83, +4.21, +2.25, +1.40, -1.76, -3.64, -3.75`; all 0.00-0.01 diff).
  - Box Tempting Wrong Approach 1 (`rigorous`: LinTIV + Standalone + Unscaled ITT): `-9.05, -8.73, -1.72, -3.61, +1.96` (all 5 match to `0.00 EUR M`).
  - Box Tempting Wrong Approach 2 (`direct`: Tr2426 S1 + exposure-scaled Tr2426 S2 + as-treated OLS S3): `-5.54, -7.98, -0.51, -0.52, +0.22` (all 5 match to `0.00 EUR M`).

### A5-A6. Internal Consistency and Rebuildability Notes

All headline totals, recommendation calls, and supplementary numbers agree across blocks (unrounded sums `6.234 -> 6.23` for `NANT-NAVA` and `5.330 -> 5.33` for `LILL-TEXT` differ by 0.01 from summing rounded 2-decimal components `6.24` and `5.32`, which is normal exact-formula rounding). Four minor Step-by-Step wording items are logged under Fix so the blocks rebuild with zero ambiguity:
1. Step 1 item 1 writes `"5,025 clean settled claims across 89 industrial corridor clusters"`: historical claims span `76` clusters, while `insured_site_schedule_2019_2027.csv` spans `89` distinct clusters including 13 new 2027 Lille zones.
2. Step 1 item 2 writes `"inter-event spacing of at least 14 days"`: holds for corridor catastrophe perils (min `14.54 days`), while including local single-site perils gives min spacing `3.04 days` (48h/72h/96h/single-linkage total XoL recovery is identical at `164.8740 EUR M`).
3. Step 1 item 3 grid MLE (`0.6375` on `0.0025` step) vs continuous MLE (`0.6386`, `lambda = 3.4238`): differs by `<= 0.03 EUR M` on 2027 outputs.
4. Step 2 item 2 `"idiosyncratic within-group subsidiary log-sd 0.2260"` is specifically `sd(log(sub_lr) - log(grp_lr), ddof=1)` (ANOVA with `N - G` df gives `0.2444`, shifting 2027 credits by `0.01-0.02 EUR M`).

---

## Part B: Determinism

### B1-B2. Committed Answer and Deciding Steps

- **Committed call:** Switch `LYON-CHIM` (+5.91), `MARS-PORT` (+4.31), `TOUL-AERO` (+2.19), `NANT-NAVA` (+1.58); Retain `LILL-TEXT` (-1.82), `STRAS-MACH` (-3.62), `GREN-ELEC` (-3.81).
- **Deciding steps:** (1) Modeling nonlinear 72-hour corridor cluster co-occurrence on the restructured 2027 site schedule (`LYON-CHIM`, `MARS-PORT`, `LILL-TEXT`); (2) Modeling stochastic aggregate parent-group captive stop-loss under effective 2027 M&A ownership (`NANT-NAVA`, `STRAS-MACH`); (3) Estimating the causal IoT machinery loss reduction via quasi-experimental variation rather than confounded voluntary OLS or unscaled ITT, applied only to the incremental `2027 - 2026` compliance gap (`TOUL-AERO`, `GREN-ELEC`).

### B3-B4. Evidence: 33-Fork Matrix Run in Code

Every fork below was executed in `python3 -I` on `/tmp/holistic-ag_task10/inputs/`. `OOB` counts branch figures leaving the author's currently stated bands in `submission.md`; `Flips` lists any branch changing Switch/Retain call.

| ID | Fork / Alternative Specification | Source | Key Figure(s) (EUR M) | OOB (Current Bands) | Call Flips | Pin / Ruling |
|---|---|---|---|---|---|---|
| F01 | S1: Exact continuous MLE `p_hit=0.6386`, `lam=3.4238` | Choice point (constant) | LYON 9.92, MARS 8.28, LILL 0.10 | 0 | NONE | Inside band; benign |
| F02 | S1: Alternative MC seed `101` (25k draws) | Reproducibility | LYON 9.92, MARS 8.28, NANT 0.42 | 0 | NONE | Seed invariant |
| F03 | S1: Alternative MC seed `2027` (100k draws) | Reproducibility | LYON 9.95, MARS 8.29, NANT 0.42 | 0 | NONE | Seed invariant |
| F04 | S1: Nonparametric empirical site-claim bootstrap | Box Valid Route 1 | LYON 9.84, MARS 8.18, LILL 0.05 | 0 | NONE | Inside band; valid |
| F05 | S1: Closed-form analytic Gamma compound stop-loss | Box Valid Route 2 | LYON 9.85, MARS 8.18, LILL 0.05 | 0 | NONE | Inside band; valid |
| F06 | S1: Gamma site-severity MC simulation | Estimator neighbor | LYON 9.94, MARS 8.28, LILL 0.09 | 0 | NONE | Inside band; valid |
| F07 | S1: Catastrophe-peril filtered direct MLE (`all N>=1, k>=1`) | **Strongest rival (you)** | LYON 11.12, MARS 9.32, TOUL 0.70, NANT 0.48, STRAS 0.63, GREN 0.70 | **6** | NONE | **NO PIN FOUND** (band edit needed) |
| F08 | S1: Cat-peril multi-site (drop 10 accidental local pairs) | Choice point (perils) | LYON 10.27, MARS 8.62, LILL 0.09 | **1** | NONE | **NO PIN FOUND** (MARS 8.62 > 8.55) |
| F09 | S1: Cutoff fork (`p_hit` on `N>=3`, `lambda` on `N>=2`) | Unfiled constant | LYON 10.67, MARS 8.94, LILL 0.10 | **1** | NONE | **NO PIN FOUND** (MARS 8.94 > 8.55) |
| F10 | S1: Branch-specific arrival rate `lambda_b` (`N>=3`) | Aggregation level | LYON 10.46, MARS 8.63, LILL 0.09 | **1** | NONE | **NO PIN FOUND** (MARS 8.63 > 8.55) |
| F11 | S1: Recent window `2021-2026` parameters | Time window | LYON 9.92, MARS 8.26, LILL 0.09 | 0 | NONE | Inside band; benign |
| F12 | S1: 48-hour occurrence window | Boundary rule | LYON 9.97, MARS 8.31, LILL 0.09 | 0 | NONE | Inside band; benign |
| F13 | S2: Empirical group-yr ratio bootstrap (rescaled) | Box Valid Route 3 | NANT 4.12, STRAS 1.34, LYON 4.15 | 0 | NONE | Inside band; valid |
| F14 | S2: Direct unrescaled group-yr ratio bootstrap (`tot_exp * lr`) | Estimator neighbor | TOUL 3.64, LILL 3.61, GREN 3.47 | **3** | NONE | **NO PIN FOUND** (band edit needed) |
| F15 | S2: Subsidiary realized pro-rata MC (`seed 4124`) | Box Valid Route 4 | NANT 4.38, STRAS 1.35, LYON 4.13 | 0 | NONE | Inside band; valid |
| F16 | S2: Subsidiary MC alternative seed `77` | Reproducibility | NANT 4.29, STRAS 1.35, LYON 4.11 | 0 | NONE | Seed invariant |
| F17 | S2: Closed-form Gamma MLE (`cv=0.5325`) | Estimator neighbor | LYON 3.82, MARS 3.76, NANT 4.23, STRAS 1.18 | 0 | NONE | Inside band; valid |
| F18 | S2: Closed-form Gamma MoM (empirical `CV=0.6127`) | **Strongest rival (you)** | LYON 4.76, MARS 4.69, TOUL 3.98, LILL 3.90, STRAS 1.46, GREN 3.74 | **6** | NONE | **NO PIN FOUND** (band edit needed) |
| F19 | S2: Constant pooled group `log_sd=0.5378` (no HHI decomp) | Estimator neighbor | LYON 4.16, MARS 4.09, NANT 4.30, STRAS 1.31 | 0 | NONE | Inside band; valid |
| F20 | S2: Unshrunk branch-specific working loss rates | Aggregation level | MARS 3.53, NANT 7.43 | **2** | NONE | Ruled out by std actuarial practice: 28-group ANOVA `F=0.83, p=0.71` & Welch `t=1.65, p=0.11` show NANT's 4.04% rate is 4-group sampling noise; Buhlmann credibility (`F21`) is proper |
| F21 | S2: Buhlmann credibility branch rates (`k=60` group-yrs) | Author notes / constant | MARS 3.61, NANT 5.21, STRAS 1.30 | 0 | NONE | Inside band; valid |
| F22 | S2: Recent window `2024-2026` rate & volatility | Time window | LYON 4.64, MARS 4.56, TOUL 3.91, LILL 3.87, STRAS 1.49, GREN 3.70 | **6** | NONE | **NO PIN FOUND** (band edit needed) |
| F23 | S3: Unadjusted TIV-weighted Wald IV (`2021-2024`) | Box Valid Route 5 | TOUL 7.33, GREN 2.08 | 0 | NONE | Inside band; valid |
| F24 | S3: Unweighted 2SLS (`br+cls+yr`) + plant-count `P_2026` | Weighting choice | LYON 1.54, NANT 1.46, LILL 1.76, TOUL 7.05 | **3** | NONE | **NO PIN FOUND** (band edit needed) |
| F25 | S3: Pooled `2021-2025` single-IV 2SLS (`br+cls+yr`, TIV-w) | Time window | TOUL 7.18, GREN 2.04, LYON 1.61 | 0 | NONE | Inside band; valid |
| F26 | S3: `2025` District-Trial 2SLS (`br+cls` FE, `LATE=0.0281`) | Comparison / window | TOUL 7.03, GREN 1.99, LYON 1.58 | **1** | NONE | **NO PIN FOUND** (TOUL 7.03 < 7.04) |
| F27 | S3: Plant + Year TWFE (`2021-2026`, `0.02534 +/- 0.00048`) | **Strongest rival (you)** | LYON 1.42, MARS 1.05, TOUL 6.33, NANT 1.34, LILL 1.60, STRAS 1.26, GREN 1.80 | **7** | NONE | **NO PIN FOUND** (passes lead-lag exogeneity `p=0.82/0.89`; band edit needed) |
| F28 | S3: Panel TWFE-IV / DiD-IV (`2025` vs `2021-2024`, `0.02454 +/- 0.00139`) | **Strongest rival (you)** | LYON 1.38, MARS 1.02, TOUL 6.14, NANT 1.30, LILL 1.55, STRAS 1.22, GREN 1.74 | **7** | NONE | **NO PIN FOUND** (3.2x tighter SE than 21-24 2SLS; band edit needed) |
| F29 | S3: Proportional log-loss-rate 2SLS (`-46.46%` reduction) | Functional form | LYON 1.85, MARS 1.43, TOUL 7.56, NANT 1.71, LILL 1.91, STRAS 1.50, GREN 2.27 | **7** | NONE | **NO PIN FOUND** (band edit needed) |
| F30 | ALL: Joint Boot + Boot + Wald | Box Valid Route 6 | Net: +5.84, +4.22, +2.26, +1.41, -1.76, -3.65, -3.75 | 0 | NONE | Inside band; valid |
| F31 | ALL: Joint Stress-Test LOW (`EmpBoot` + `GamMLE` + `TWFE-IV`) | Joint lower bound | Min Switch margin: `TOUL-AERO +0.73`, `NANT-NAVA +1.26` | 7 | NONE | **0 call flips** |
| F32 | ALL: Joint Stress-Test HIGH (`CatDir` + `GamEmp` + `PropLog`) | Joint upper bound | Min Retain margin: `LILL-TEXT -1.25`, `GREN-ELEC -3.04` | 19 | NONE | **0 call flips** |
| F33 | COMB: Using superseded `INDICATIVE_2026` quotes | Superseded version | `NANT-NAVA -0.72` (Retain) | 0 | 1 (`NANT-NAVA`) | **PINNED OUT** by Standard Sec 1.1: `"Only binding 2027 reinsurance program quotes (quote_status = FIRM_2027)... earlier indicative pricing drafts (INDICATIVE_2026)... lie outside underwriting valuation scope."` |

**Pins verified for the author's Tempting Wrong Approaches:**
- **Step 1 LinTIV / Trailing 2024-2026:** Ruled out by Standard Section 1.2(a) (`"evaluated across each branch's 2027 insured site schedule"`) plus Operations Charter Section 2 (documenting the 2027 park concentration in Lyon/Marseille and dispersion in Lille) and standard catastrophe accumulation actuarial practice (non-linear excess-of-loss attachment cannot be scaled linearly with TIV when park density shifts from `N <= 3` to `N = 17` and from `N = 16` down to `N = 2`).
- **Step 2 Own-Branch Standalone / Deterministic Mean / Pre-2027 M&A:** Ruled out by Standard Section 1.2(b) (`"attaches to the holding group's combined annual working-layer losses across all affiliated subsidiaries under its effective 2027 corporate ownership structure"`), Operations Charter Section 3 (2027 Nantes acquisitions and Strasbourg divestitures), and Jensen's inequality (standard stochastic pricing for an out-of-the-money aggregate stop-loss where expected loss is strictly below attachment for all 34 groups).
- **Step 3 Confounded OLS / Unscaled ITT / Full-Coverage Double-Counting / Pooled Jump:** As-treated OLS and unscaled ITT are ruled out by standard causal econometrics (strong positive risk selection in voluntary adoption and partial `29.3%` compliance with the randomized voucher); full-coverage double-counting and pooled jumps are ruled out directly by Standard Section 1.2(c) (`"resulting solely from moving each branch from its actual 2026 baseline IoT sensor compliance share to its 2027 mandatory renewal compliance target"`).

### B5. Convention Check

Every governing accounting convention is **stated** explicitly in `MAIR_Reinsurance_Capital_Standard_2027.pdf` (`MAIR-RE-2027`):
- Scope & quotes (`FIRM_2027` only, excluding `INDICATIVE_2026` and corporate admin files): **stated** (Section 1.1).
- Units (`EUR M`, annual 2027 expected basis) & additive Gross/Net Surplus formulas: **stated** (Section 1.2).
- Step 1 XoL terms (`EUR 3.50M xs EUR 1.20M`, 72-hour industrial-corridor occurrence, unlimited free reinstatements, 2027 site schedule): **stated** (Section 1.2(a) & `xol_treaty_terms_2027.csv`).
- Step 2 captive basis (`WORKING_GL`, 250 kEUR cap, 2027 effective M&A holding-group attachment, pro-rata allocation by branch share of holding group's expected 2027 working losses): **stated** (Section 1.2(b) & `group_captive_terms_2026.csv`).
- Step 3 IoT savings basis (positive incremental ceded loss reduction solely from 2026 actual baseline to 2027 mandatory target across 2027 machinery TIV): **stated** (Section 1.2(c) & `branch_endorsement_rollout_2027.xlsx`).
- Deduplication & Q1-2024 legacy code mapping: **stated** (Section 1.3 & `branch_code_crosswalk.csv`).
- Break-even decision threshold (`>= 0.00 EUR M` Switch, `< 0.00 EUR M` Retain): **stated** (Section 2.1).
- No contradicting documents exist anywhere in the 18 input files.

### B6. Prompt-Instruction Replay

1. `"For each Mutuelle d'Assurance Industrielle du Rhone underwriting branch, does switching to the proposed 2027 reinsurance program beat retaining the existing treaty?"` -> Literal solver evaluates all 7 branches on 2027 Net Program Surplus against the `>= 0.00 EUR M` rule in `MAIR_Reinsurance_Capital_Standard_2027.pdf` and outputs Switch/Retain per branch. Matches author exactly.
2. `"Summarize the 2027 branch renewal decisions and net program surplus in a CSV register for placement execution."` -> Literal solver produces CSV matching Section 2.2 required columns. Matches author exactly.
3. `"Support the board renewal review in a linked Excel workbook showing each branch's expected 2027 catastrophe occurrence XoL recovery, inuring group captive credit, and mandatory IoT endorsement savings against its firm 2027 program cost."` -> Literal solver builds linked workbook with live formulas for the three benefit streams, firm 2027 cost (`FIRM_2027`), net surplus, and decision. Matches author exactly.

Result: **PASS** (zero departures between literal prompt reading and author solution).

### B7. Margin Check

Across the full union of all 32 defensible forks (and even the conservative box-to-box envelope across the proposed widened Step 1, Step 2, and Step 3 bands), **zero** branches cross the `0.00 EUR M` threshold:
- `LYON-CHIM`: author `+5.91`, full defensible envelope `[+4.89, +7.99]` (spread `3.10`, gap/spread `1.91x`, always Switch; note: slightly under `2x` spread)
- `MARS-PORT`: author `+4.31`, full defensible envelope `[+3.16, +6.25]` (spread `3.09`, gap/spread `1.39x`, always Switch; thin-ratio note only)
- `TOUL-AERO`: author `+2.19`, full defensible envelope `[+0.58, +3.14]` (worst joint fork `F31` `+0.73`; spread `2.56`, gap/spread `0.86x`, always Switch; thin-ratio note only)
- `NANT-NAVA`: author `+1.58`, full defensible envelope `[+0.87, +2.78]` (worst joint fork `F31` `+1.26`; spread `1.91`, gap/spread `0.83x`, always Switch; thin-ratio note only)
- `LILL-TEXT`: author `-1.82`, full defensible envelope `[-2.57, -1.07]` (worst joint fork `F32` `-1.25`; spread `1.50`, gap/spread `1.21x`, always Retain; thin-ratio note only)
- `STRAS-MACH`: author `-3.62`, full defensible envelope `[-4.07, -3.30]` (spread `0.77`, gap/spread `4.70x`, always Retain; wide)
- `GREN-ELEC`: author `-3.81`, full defensible envelope `[-4.57, -3.00]` (spread `1.57`, gap/spread `2.43x`, always Retain; wide)

Per Part B Step 7, because every defensible variant stays cleanly on the author's side of `0.00 EUR M` (`>= 0.58 EUR M` minimum clearance even at the extreme box corner), the decision passes deterministically, with the `< 2x` spread ratio on five branches recorded as a note only.

### B9. Reproducibility

All stochastic steps state fixed seeds (`3124` for Step 1 2027 simulation, `6198` for Step 1 OOT check, `4124` for Step 2 subsidiary pro-rata MC). Rerunning Step 1 with seeds `101` (`25,000` draws) and `2027` (`100,000` draws) and Step 2 MC with seed `77` (`25,000` draws) reproduced all 7 branch figures within `0.03 EUR M` of the author's values and produced **0 call flips**.

### B10-B11. Data Anomalies and Giveaways

- **Data anomalies:** Exact duplicate replay rows (`68` on `claim_id`, `195` on `working_claim_id`, `165` on `pilot_record_id`) are resolved by Standard Section 1.3 (`"Each unique primary transaction identifier is counted once"`). Q1-2024 legacy branch codes (`MR-B1` to `MR-B7`) are resolved one-to-one by Section 1.3 and `branch_code_crosswalk.csv`. Superseded `INDICATIVE_2026` quotes are excluded by Section 1.1. Zero unmatched foreign keys, zero nulls, zero cross-year 72-hour boundary splits.
- **Giveaways:** Clean. Full text/XML scan across all 18 files found zero leaks of decisive outputs, Switch/Retain calls, or scripts. All distinctive recommendation terms (`Switch to Proposed Program`, `Retain Existing Treaty`, all 7 branch codes, `0.00 EUR M`, `FIRM_2027`, `WORKING_GL`) appear in the shipped documents.

---

## Fix (Answer-Block Edits Only: `location: solution`; `prompt: none`; `input_files: none`)

Because the 7-branch Switch/Retain decision is uniquely forced with zero flips across all 32 defensible forks and every governing rule is pinned in `MAIR_Reinsurance_Capital_Standard_2027.pdf`, **do not modify `prompt.txt` or `target.zip`**. Apply the following targeted edits strictly to `submission.md` (and synchronize the golden workbook's sensitivity tab if it mirrors the stated bands):

1. **Widen the stated branch figure bands in `Supplementary Questions` and `Step-by-Step`** so they admit the strong standard rivals (`F07/F08/F09/F10` in Step 1, `F14/F18/F22` in Step 2, `F24/F26/F27/F28/F29` in Step 3) while keeping every wrong/naive approach cleanly excluded (`Tr2426` and `LinTIV` still miss 7/7 branches in Step 1; `Standalone` and `DetMean` miss 7/7, `No2027MA` misses 4/7 including both M&A branches, `Tr2426` misses 5/7 in Step 2; `OLS`, `ITT`, and `FullCov94` miss 7/7 and `PooledJump` misses 5/7 in Step 3):
   - **Step 1 (Catastrophe Occurrence XoL Recovery, EUR M):**
     - `LYON-CHIM`: `9.95` (widen band from `9.65 to 10.79` -> **`9.65 to 11.15`**)
     - `MARS-PORT`: `8.29` (widen band from `7.80 to 8.55` -> **`7.80 to 9.35`**)
     - `TOUL-AERO`: `0.61` (widen band from `0.53 to 0.67` -> **`0.53 to 0.71`**)
     - `NANT-NAVA`: `0.42` (widen band from `0.37 to 0.46` -> **`0.37 to 0.49`**)
     - `LILL-TEXT`: `0.09` (keep **`0.03 to 0.24`**)
     - `STRAS-MACH`: `0.55` (widen band from `0.49 to 0.60` -> **`0.49 to 0.64`**)
     - `GREN-ELEC`: `0.60` (widen band from `0.54 to 0.66` -> **`0.54 to 0.71`**)
   - **Step 2 (Inuring Group Captive Credit, EUR M):**
     - `LYON-CHIM`: `4.13` (widen band from `3.67 to 4.34` -> **`3.67 to 4.78`**)
     - `MARS-PORT`: `4.06` (widen band from `3.60 to 4.27` -> **`3.60 to 4.71`**)
     - `TOUL-AERO`: `3.47` (widen band from `3.08 to 3.62` -> **`3.08 to 4.00`**)
     - `NANT-NAVA`: `4.28` (keep **`3.86 to 5.22`**)
     - `LILL-TEXT`: `3.40` (widen band from `3.01 to 3.53` -> **`3.01 to 3.92`**)
     - `STRAS-MACH`: `1.34` (widen band from `1.18 to 1.41` -> **`1.18 to 1.50`**)
     - `GREN-ELEC`: `3.28` (widen band from `2.91 to 3.41` -> **`2.91 to 3.76`**)
   - **Step 3 (Mandatory IoT Endorsement Savings, EUR M):**
     - `LYON-CHIM`: `1.63` (widen band from `1.58 to 1.69` -> **`1.37 to 1.86`**)
     - `MARS-PORT`: `1.21` (widen band from `1.17 to 1.29` -> **`1.01 to 1.44`**)
     - `TOUL-AERO`: `7.26` (widen band from `7.04 to 7.49` -> **`6.12 to 7.58`**)
     - `NANT-NAVA`: `1.54` (widen band from `1.48 to 1.59` -> **`1.29 to 1.72`**)
     - `LILL-TEXT`: `1.83` (widen band from `1.77 to 1.89` -> **`1.54 to 1.92`**)
     - `STRAS-MACH`: `1.44` (widen band from `1.39 to 1.49` -> **`1.21 to 1.51`**)
     - `GREN-ELEC`: `2.06` (widen band from `1.99 to 2.13` -> **`1.73 to 2.28`**)

2. **Update `Alternative Answers / Paths` (up to 6 valid routes):** Replace three narrower neighbor entries (or broaden the 6-slot list) so the strongest standard rivals are explicitly documented with their computed figures:
   - Step 1: Catastrophe-peril filtered direct MLE across all `N >= 1` (`p_hit = 0.6588`, `lambda = 3.5599`: `LYON-CHIM` 11.12, `MARS-PORT` 9.32, `LILL-TEXT` 0.10 EUR M; same 7-branch call).
   - Step 2: Closed-form Gamma MoM stop-loss using empirical sample `CV = 0.6127` (`LYON-CHIM` 4.76, `MARS-PORT` 4.69, `NANT-NAVA` 5.00, `STRAS-MACH` 1.46 EUR M; same 7-branch call).
   - Step 3: Panel Plant+Year TWFE-IV / DiD-IV (`2025` prerequisite trial vs `2021-2024` baseline, `LATE = 0.02454`: `TOUL-AERO` 6.14, `GREN-ELEC` 1.74 EUR M; same 7-branch call) and Plant+Year TWFE (`2021-2026`, `0.02534`: `TOUL-AERO` 6.33, `GREN-ELEC` 1.80 EUR M; same 7-branch call).

3. **Minor Step-by-Step prose precisions (no change to calculations):**
   - Step 1 item 1: change `"5,025 clean settled claims across 89 industrial corridor clusters"` to `"5,025 clean settled claims across 76 historical industrial corridor clusters (89 total clusters across 2019-2027 in insured_site_schedule_2019_2027.csv)"`.
   - Step 1 item 2: clarify `"inter-event spacing of at least 14 days for corridor catastrophe perils (min 14.54 days)"`.
   - Step 1 item 3: note `p_hit = 0.6375` (`0.0025`-step MLE grid; continuous MLE `0.6386`, `lambda = 3.4238`, agreeing within `0.03 EUR M`).
   - Step 2 item 2: state explicitly that `0.2260` is `sd(log(sub_lr) - log(grp_lr), ddof=1)` across historical subsidiary-years.

---

## Post-Audit FIX_NOW Resolution (2026-12-08)

All three answer-block `FIX_NOW` actions above were applied strictly to the blind analysis, golden deliverables, and `submission.md` without modifying `prompt.txt` or `target.zip`:

1. **Widened bands computed blindly in `analysis.py` / `results.py`:** Added the strong standard rivals surfaced by the judge (`V_S1_cat_peril_direct_mle`, `V_S1_cat_peril_multi_mle`, `V_S1_cutoff_n3_n2`, `V_S2_gamma_mom_emp_cv`, `V_S2_emp_boot_unrescaled`, `V_S2_recent_3y`, `V_S3_twfe_iv_2025`, `V_S3_twfe_plant_year`, `V_S3_prop_log_2sls`, `V_S3_unweighted_2sls_pcnt`, `V_S3_trial_2025_2sls`) directly to the blind variant battery (`42` named variants, `0/2,535` Cartesian call flips) and synchronized all bands across `figures.json`, `mair_reinsurance_renewal_2027.csv`, `mair_reinsurance_renewal_2027.xlsx`, and `submission.md`.
2. **Updated `Alternative Answers / Paths`:** Documented `V_S1_cat_peril_direct_mle`, `V_S2_gamma_mom_emp_cv`, and `V_S3_twfe_iv_2025` (with `V_S3_twfe_plant_year` and `V_S3_prop_log_2sls`) alongside the analytic Gamma, exact pro-rata MC, and joint nonparametric routes with exact computed figures from `figures.json`.
3. **Applied all 4 Step-by-Step prose precisions:** Clarified `76` historical claim clusters out of `89` total 2019-2027 schedule clusters, `14.54`-day minimum spacing for corridor catastrophe perils, `0.0025`-step grid MLE vs `0.6386` / `3.4238` continuous MLE, and `sd(log(sub_lr) - log(grp_lr), ddof=1)` for the within-group subsidiary log-sd `0.2260`.
4. **Verification after FIX_NOW:**
   - `prompt.txt` MD5: `29528feaf4df52cd5a11235c74c0ed5b` (unchanged)
   - `target.zip` MD5: `d60021053eed36603a6de152ce3c461b` (unchanged)
   - `golden.zip` MD5: `3474ee2b7b1e110dbfd4993b4b8da22b` (rebuilt via updated `postprocess.py` with alignment preservation)
   - `submission.md` MD5: `dba242000f3354472c12416becacfba8`
   - Full 14-gate suite (`gates.py ag_task10 --full`): **14/14 PASS (`0 FAIL`, `0 LEAK`, `0` construction tells, `338/338` figures verified, Calc formula audit & independent zip verification PASS)**; `holistic.py ag_task10 --mode determinism --check` exit `0`.
