# Holistic Audit v6 (Determinism Mode, Pass 2): ag_task5

- Task: `ag_task5` (Lindholmen Precision Assembly AB, Gothenburg 2027 Workplace Ergonomics Review)
- Workspace: `/tmp/holistic-ag_task5/` (strict isolation maintained; 0 files read or written outside workspace)
- Verdict: **DETERMINISTIC**
- Disposition: **PROCEED** (APPROVE)
- `correctness`: pass
- `figures_checked`: 21/21 cell-step graded rates, 7/7 combined totals and threshold margins, 7/7 designations, 4/4 primary risk channels, and 40+ control, diagnostic, held-out validation, independence-lattice, shortcut, and alternative-route figures reproduced from `/tmp/holistic-ag_task5/inputs/`
- `mismatches`: 0 on graded figures, designations, primary channels, or bands (only minor 0.0001 to 0.0002 rounding/tolerance differences on auxiliary diagnostics and exact RNG path of optional SIMEX alternative)
- `decision_reproduces`: yes
- `determinism`: pinned
- `unpinned_forks`: none
- `giveaway_check`: clean
- `must_fix`: none

---

## Step 0: Pre-flight (Completeness and Input Match)

1. **Answer present: PASS.** Final Recommendation, Answers to Supplementary Questions (all 3 numbered asks across all 7 cells with explicit bands, plus explicit reference to Combine and workbook for totals/margins/primary channels), Step-by-Step Solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task: PASS.** All 18 files listed in `audit_prompt.md` exist in `/tmp/holistic-ag_task5/inputs/` and match the Gothenburg Hisingen plant setting, dates (2024-01-01 through 2026-12-30 historical logs; 2027 operating schedule and capital plan), canonical cell codes (`VALV-01`, `PUMP-02`, `ACTU-03`, `GEAR-04`, `SENS-05`, `HYDR-06`, `SEAL-07`), and pre-2024-04-01 legacy codes (`LPA-C1` through `LPA-C7`). Three clean unlabelled distractors (`LPA_Facility_Energy_Audit_2026.pdf`, `plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`) contain no contradictory ergonomic rules.

---

## Part A: Independent End-to-End Solution Correctness

All scripts were written from scratch in `/tmp/holistic-ag_task5/work/` and executed with `python3 -I` against `/tmp/holistic-ag_task5/inputs/` only.

### A1. Graded Cell-Level Figures, Combined Totals, Designations, and Primary Channels

| Cell | S1 MSD (Mine / Auth) | S1 Band | S2 Cog (Mine / Auth) | S2 Band | S3 Tool (Mine / Auth) | S3 Band | Total (Mine / Auth) | Margin vs 20.00 | Designation | Primary Channel | Match |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PUMP-02 | 15.82 / 15.82 | [15.06, 17.97] | 5.67 / 5.67 | [5.35, 5.86] | 4.15 / 4.15 | [4.02, 4.28] | 25.64 / 25.64 | +5.64 | Mandatory Workstation Redesign | Musculoskeletal Overexertion | Exact |
| VALV-01 | 15.63 / 15.63 | [13.45, 17.03] | 5.11 / 5.11 | [4.64, 5.37] | 3.55 / 3.55 | [3.43, 3.68] | 24.29 / 24.29 | +4.29 | Mandatory Workstation Redesign | Musculoskeletal Overexertion | Exact |
| SEAL-07 | 4.10 / 4.10 | [3.80, 4.23] | 11.91 / 11.91 | [11.13, 13.11] | 7.07 / 7.07 | [6.71, 7.29] | 23.08 / 23.08 | +3.08 | Mandatory Workstation Redesign | Cognitive Assembly Error | Exact |
| ACTU-03 | 3.79 / 3.79 | [3.67, 3.91] | 16.12 / 16.12 | [15.02, 16.61] | 1.89 / 1.89 | [1.83, 1.97] | 21.80 / 21.80 | +1.80 | Mandatory Workstation Redesign | Cognitive Assembly Error | Exact |
| SENS-05 | 8.38 / 8.38 | [8.13, 8.95] | 5.33 / 5.33 | [5.04, 5.81] | 4.76 / 4.76 | [4.61, 4.92] | 18.47 / 18.47 | -1.53 | Routine Ergonomic Monitoring | N/A | Exact |
| GEAR-04 | 4.56 / 4.56 | [4.14, 4.83] | 5.61 / 5.61 | [5.23, 6.21] | 4.12 / 4.12 | [3.99, 4.26] | 14.29 / 14.29 | -5.71 | Routine Ergonomic Monitoring | N/A | Exact |
| HYDR-06 | 4.38 / 4.38 | [4.24, 4.53] | 5.82 / 5.82 | [5.50, 6.00] | 3.98 / 3.98 | [3.86, 4.11] | 14.18 / 14.18 | -5.82 | Routine Ergonomic Monitoring | N/A | Exact |

Notes on arithmetic consistency:
- Total planned 2027 operator-hours across all 7 cells = `447,360` (exact match).
- Unrounded sums (`25.6403`, `24.2896`, `23.0834`, `21.7972`, `18.4721`, `14.2892`, `14.1831`) round identically to the sum of 2-decimal rounded components on all 7 cells.
- Thinnest golden threshold clearance is `SENS-05` at `1.53` below `20.00` (`ACTU-03` is `1.80` above `20.00`). Thinnest primary-channel lead on a redesigned cell is `SEAL-07` at `4.84` (`11.91` vs `7.07`). All match author claims exactly.

### A2. Control Figures, Intermediate Estimands, Held-Out Checks, and Shortcut Claims

1. **Step 1 (MSD Overexertion & Wearable IMU EIV):**
   - Data conformation: `195` exact duplicate rows removed from `ergo_imu_shift_telemetry_2024_2026.csv` -> `128,918` clean readings (`104,010` `PRIMARY_IMU` sessions, `24,908` paired `SECONDARY_AUDIT` checks); `5,410` EHS incidents all match valid `PRIMARY_IMU` sessions with 0 cell/date mismatches. Exact match.
   - Paired error variance: `sigma_eps = 0.85211` (author `0.8521`), within-cell `sigma_x = 0.65015` (author `0.6501`), reliability `lambda = 0.36795` (author `0.3679`). Exact match.
   - Slopes: `beta_naive = 0.3556` (exact), `beta_avg = 0.3796` (author `0.3795`, 0.0001 rounding diff), `beta_RC = 0.9663` (exact), Structural MGF dual EIV-MLE = `0.9580` (author `0.9579`), 11-pt Gauss-Hermite dual marginal MLE = `0.9526` (exact), Symmetric Dual-Sensor Replicate IV = `0.9844` (author `0.9846`), 21 Cell-Year Grouped-Mean Wald FE-Poisson = `0.9473` (author `0.9474`).
   - Out-of-time 2026 check (`F1`): RC MSE `0.4606` / MAE `0.525` (author `0.461` / `0.525`) vs naive `6.4422` (`6.442`), raw dual-avg `5.9503` (`5.950`), trailing 2024-2025 `15.3003` (`15.300`). Exact match.
   - Trailing 2026 rates (`PUMP-02 6.38`, `VALV-01 4.93`, `GEAR-04 13.33`), naive FE-Poisson (`7.09`, `6.85`, `11.33`), and dual-avg (`7.32`, `7.08` vs `7.07`, `10.94`) all match.
2. **Step 2 (Cognitive Assembly Error, Attrition, and Learning Curve):**
   - Data conformation: `215` exact duplicate rows removed from `badge_shift_attendance_log_2024_2026.csv` -> `130,576` clean shifts across `305` badge-active operators (0 month-level attendance gaps, 0 multi-cell operators); `383` certification rows (`78` pre-2024 exits); `7,238` QA defects (100% match valid operator shift dates). Dec-2026 active badge counts match `active_seats_dec_2026` in `2027_Cell_Targets` on all 7 cells. Exact match.
   - Survival-MLE annual attrition: `ACTU-03 57.81%`, `SEAL-07 26.61%`, `PUMP-02 10.18%`, `GEAR-04 9.96%`, `SENS-05 7.89%`, `VALV-01 6.21%`, `HYDR-06 3.09%`, pooled `18.29%`. Exact to 0.00% on all 8 figures.
   - Learning curve Poisson MLE: `err_asym = 3.4733`, `err_nov = 27.3856` (author `27.3857`), `tau = 151.60` shifts. Exact match.
   - Out-of-time 2026 check (`F2`): Cell Survival-MLE Brier MSE `0.0072` / MAE `0.055` vs zero-attrition `0.0453` and pooled `0.0251`. Exact match.
   - Zero-attrition (`ACTU-03 12.19`, `SEAL-07 10.07`), trailing 2026 (`ACTU-03 12.39`, `HYDR-06 11.33`), `V_S2_badge_exit_km` (`16.32`, `12.01`, `5.31`), and `V_S2_badge_km_eom` (`16.04`, `11.84`) all match to 0.00.
3. **Step 3 (Hand-Arm Tooling Vibration & Left-Truncated Impact-Cycle Survival):**
   - Data conformation: `252` monthly rows in `cell_tooling_exposure_2024_2026.csv` sum to badge shift hours with max abs difference `0.0000` (ratio `1.0000`); `6,271` vibration incidents (`5,643` legacy, `628` DC) give pooled hazards `10.83` (`10.8289`) legacy and `1.20` (`1.1996`) DC per 1,000 hours; `358` wear-out removals + `236` active legacy wrenches on `2026-12-31` reconcile exactly to `APPROVED_2027` fleet counts (`3` `DRAFT_2026` immediate-scrap rows excluded). Exact match.
   - Survival fits: Left-truncated impact-cycle Weibull `k = 1.9831`, `eta = 2.0396M` (author `1.983`, `2.040M`); non-left-truncated impact-cycle Weibull `eta = 2.8696M` (+40.7% inflation); non-left-truncated operating-hours Weibull `k = 1.6917`, `eta = 4996.9` hrs (author `1.692`, `4996.8`). Exact match.
   - 2027 legacy shares: `SENS-05 36.94%`, `SEAL-07 61.00%`. Exact match.
   - Out-of-time 2026 check (`F3`, 237 legacy wrenches active on `2025-12-31`, evaluated on observed 2026 tool duty): LT impact-cycle MSE `0.0084` / RMSE `0.092` (author `0.0085` / `0.092`) vs no-LT cycles `0.0374` (`0.0373`), LT hours `0.0408` (`0.0408`), no-LT hours `0.0650` (`0.0649`), zero-removal `0.1978` (`0.1978`).
4. **Independence Lattice, Shortcut Routes, and Joint Alternative (`V_J1`):**
   - Omitting Step 1 alone (naive S1 + gold S2 + gold S3): `PUMP-02 16.91`, `VALV-01 15.50`, `GEAR-04 21.06` (3 flips). Exact match.
   - Omitting Step 2 alone (gold S1 + zero-attrition S2 + gold S3): `ACTU-03 17.86` (1 flip). Exact match.
   - Omitting Step 3 alone (gold S1 + gold S2 + no-LT hours S3): `SENS-05 22.78` (1 flip). Exact match.
   - `rigorous` route: `PUMP-02 16.60`, `VALV-01 15.29`, `SEAL-07 19.58`, `ACTU-03 18.40`, `SENS-05 20.40`, `GEAR-04 20.81` (6 of 7 flips; composite F1/F2/F3 ratio `9.30x`). Exact match.
   - `direct` trailing 2026 route: `PUMP-02 16.77`, `VALV-01 13.58`, `SEAL-07 19.66`, `ACTU-03 17.89`, `SENS-05 25.25`, `GEAR-04 24.50`, `HYDR-06 21.51` (7 of 7 flips; composite ratio `20.94x`). Exact match.
   - `V_J1_gh_km_gamma` (Structural MGF EIV-MLE + BadgeKM EOM + LT-Gamma): `PUMP-02 25.25`, `VALV-01 23.87`, `SEAL-07 22.78`, `ACTU-03 21.69`, `SENS-05 18.25`. Exact match.

---

## Part B: Adversarial Determinism Audit

### B1. Committed Answer and Deciding Steps

- **Committed answer:** Designate `PUMP-02` (25.64, Musculoskeletal Overexertion), `VALV-01` (24.29, Musculoskeletal Overexertion), `SEAL-07` (23.08, Cognitive Assembly Error), and `ACTU-03` (21.80, Cognitive Assembly Error) for `Mandatory Workstation Redesign` (`>= 20.00`); retain `SENS-05` (18.47), `GEAR-04` (14.29), and `HYDR-06` (14.18) on `Routine Ergonomic Monitoring` (`< 20.00`).
- **Deciding steps:**
  1. **Step 1 (MSD):** Deconvolving classical IMU measurement error (`lambda = 0.3679`) before projecting 2027 fixture load deltas (`+1.06`, `+1.00`, `-1.10` LSI) onto each cell's 2026 operating baseline.
  2. **Step 2 (Cognitive):** Estimating cell-specific operator attrition (`3.1%` to `57.8%`) and learning-curve tenure decay (`tau = 151.6` shifts) to propagate expanding 2027 rosters (`ACTU-03` 26->50, `SEAL-07` 18->28).
  3. **Step 3 (Tooling):** Modeling legacy pneumatic wrench wear-out under left-truncated impact-cycle survival (`cmms_entry_cycles_m` conditioning, excluding `DRAFT_2026` rows) across 2027 planned cycle duty (`SENS-05` 2.888M vs `SEAL-07` 0.896M cycles/tool).

### B2. Comprehensive Evidence Fork Table (26 Forks Tested in Code)

Every fork below was implemented and run in code in `/tmp/holistic-ag_task5/work/`.

| # | Step | Alternative / Fork | Source | Key Rates / Call (Code) | In Bands? | Flips? | Pin / Disposition |
|---|---|---|---|---|---|---|---|
| 1 | S1 | Structural MGF dual EIV-MLE (`beta=0.9580`) | Box valid | PUMP 15.65, VALV 15.46, GEAR 4.62; same call | 7/7 | 0 | Valid route (admitted by bands) |
| 2 | S1 | 11-pt Gauss-Hermite dual marginal MLE (`beta=0.9526`) | Notes / You | PUMP 15.54, VALV 15.35, GEAR 4.66; same call | 7/7 | 0 | Valid route (admitted by bands) |
| 3 | S1 | 21 Cell-Year Grouped-Mean Wald FE-Poisson (`beta=0.9473`) | Box valid | PUMP 15.44, VALV 15.24, GEAR 4.69; same call | 7/7 | 0 | Valid route (admitted by bands) |
| 4 | S1 | Nonlinear Rational SIMEX (`B=50`, CRN across 5 seeds: `0.928-0.983`; auth `0.9301`) | Box valid / Repro | PUMP 15.05-16.15 (auth 15.10), VALV 14.89-15.96; same call | 7/7 | 0 | Valid route (admitted by bands; 0 flips across seeds) |
| 5 | S1 | Symmetric Dual-Sensor Replicate IV (`beta=0.9844`) | Notes / You | PUMP 16.19, VALV 16.01, GEAR 4.44; same call | 7/7 | 0 | Valid route (admitted by bands) |
| 6 | S1 | Empirical 2026 baseline (`Emp26_RC`, `Emp26_Wald`, `Emp26_RepIV`) | Notes / Choice pt | PUMP 16.45-17.07, VALV 13.45-13.99, SENS 8.92-8.94; same call | 7/7 | 0 | Valid route (admitted by bands) |
| 7 | S1 | Recent 2025-2026 window (`Rec2526_3yr` / `Rec2526_2yr`, `beta=1.0307`) | Notes / Choice pt | PUMP 17.19 / 17.97, VALV 17.03 / 16.24; same call | 7/7 | 0 | Valid route (admitted by bands) |
| 8 | S1 | Alternative FE / variance specs (`RC_21FE`, `Shift_CY_RC`, `RC_mixed_avg`, `RC_per_cell_lam`, `RC_ws_FE`, `NegBin_RC`, `NoDedup_RC`, `LSI_Avg_Base`) | Choice pt / You | PUMP 15.42-15.88, VALV 15.22-15.70, GEAR 4.54-4.70; same call | 7/7 | 0 | Valid routes (all 8 admitted by bands) |
| 9 | S1 | Per-cell unpooled EIV slopes (`PerCell_RC`, 7 separate `beta_c`) | Strong rival (You) | PUMP 17.25, VALV 13.19*, SENS 8.97*, GEAR 5.32*, HYDR 4.09*, SEAL 3.69*; **0 flips** (SENS 19.06, VALV 21.85) | 2/7 | 0 | Standard practice favors pooled instrument elasticity with cell FE; unpooled overfits (`SEAL-07` n=278, SE 0.179; F1 MSE worsens 0.481 -> 0.618), and still yields 0 flips |
| 10 | S1 | Naive shift-level FE-Poisson on primary IMU (`beta=0.3556`) or raw dual-avg (`0.3796`) | Box wrong | PUMP 7.09 / 7.32, VALV 6.85 / 7.08, GEAR 11.33 / 10.94; flips 3 cells | 0/7 | 3 | Pinned by standard practice (severe classical EIV attenuation `lambda=0.368` directly revealed by 24,908 ISO audit pairs in Charter 2.1; F1 MSE 6.442 / 5.950 vs 0.461) |
| 11 | S1 | Shrinking 2026 shift predictions to 3-yr cell mean `mu_c` instead of 2026 baseline `mu_{c,2026}` | You (first try) | PUMP 13.05*, VALV 13.09*, SENS 6.95*, GEAR 5.79*; 0 flips | 1/7 | 0 | Mathematical error in RC under known 2026 mean shift (+/-0.53 LSI, SE 0.015); contradicts Charter 2.1 ("relative to each cell's 2026 operating baseline") and blows up F1 MSE to 6.459 |
| 12 | S1 | Badge hours denominator instead of monitored IMU hours; or `LUMBAR_LOWER_BACK` / `MED+REST` filter | Choice pt | PUMP 10.47* (badge), 7.31* (lumbar), 8.40* (med+rest) | 0-1/7 | 2-4 | Explicitly pinned out verbatim by Charter 2.1 ("monitored workstation shift hours rather than plant turnstile badge hours") and Standard 1.2(a) ("all logged musculoskeletal overexertion cases across all severity tiers") |
| 13 | S2 | Pure badge-log exit Kaplan-Meier (`BadgeKM_SOM`, `BadgeKM_EOM`, `BadgeKM24`, `Rec24_Cons`) | Box valid / Notes | ACTU 15.86-16.32, SEAL 11.84-12.47, GEAR 5.24-5.65; same call | 7/7 | 0 | Valid routes (all 4 admitted by bands) |
| 14 | S2 | Timing & cadence variants (`Surv_EOM`, `Continuous_20sub`, `Surv_ExactDays`, `ObsCadence`, `NoDedup_Badge`, `MC_Sim_2000`) | Choice pt / You | ACTU 15.85-16.13, SEAL 11.75-11.94, HYDR 5.79-5.82; same call | 7/7 | 0 | Valid routes (all 6 admitted by bands) |
| 15 | S2 | Alternative learning curves (`ExactShift_LC`, `CalMonths_LC`, `PowerLaw`, `StepBin`, `MulCellFE+Surv`, `AddCellFE+Surv`, `MulCellFE+BKM`, `JointMLE`) | Notes / Choice pt | ACTU 15.38-16.19, SEAL 11.69-12.78, GEAR 5.60-6.21; same call | 7/7 | 0 | Valid routes (all 8 admitted by bands; `AddCellFE+BKM` is 6/7 with HYDR 5.49 vs 5.50, 0 flips) |
| 16 | S2 | Zero-attrition Dec-2026 aging or pooled 18.29% flat attrition or trailing 2026 QA rates | Box wrong | Zero: ACTU 12.19*, SEAL 10.07* (flips ACTU); Pooled: ACTU 13.25*, HYDR 7.15*; Tr26: ACTU 12.39*, HYDR 11.33* | 0-1/7 | 1-3 | Pinned by data and standard workforce modeling (19x observed turnover divergence across 383 certs and 305 badge histories; F2 Brier MSE 0.0453 / 0.0251 vs 0.0072) |
| 17 | S2 | Zero pre-2024 tenure init (`NoPre24Init`), 2024-only certs (`Inc2024_Attr`), or unregularized per-cell Weibull attrition | Choice pt / You | NoPre24: ACTU 9.38*; Inc24: GEAR 9.42*; Weib: SENS 12.64* (`k=16.15`) | 0-3/7 | 0-2 | Contradicts Charter 2.2 / `cert_issue_date = 2022-01-03` (NoPre24), drops 67% of register leaving n=5-9/cell (Inc24), or fails LR homogeneity test `chi2(7)=9.74, p=0.204` with degenerate `k=16.15` (Weib) |
| 18 | S3 | Left-truncated parametric alternatives (`LT_Gamma`, `LT_LogNorm`, `LT_LogLogistic`, `LT_PiecewiseExp`, `Rec2526_LT_Weib`) | Box valid / Notes | SEAL 6.71-7.15, SENS 4.61-4.87, PUMP 4.04-4.20; same call | 7/7 | 0 | Valid routes (all 5 admitted by bands) |
| 19 | S3 | Non-parametric Lynden-Bell LT Kaplan-Meier (`exp` / `flat` tail), LT Nelson-Aalen, and 12-month discrete integration | Box valid / Notes | SEAL 7.07-7.08, SENS 4.75-4.92, PUMP 4.14-4.15; same call | 7/7 | 0 | Valid routes (all 4 admitted by bands) |
| 20 | S3 | Vibration rate specs (`EB_cell_rates`, `CellFE_vib_rates`, `Vib_2026_only`, `RawCell_vib_rate`) | Notes / Choice pt | SEAL 6.98-7.19, SENS 4.68-4.85, GEAR 4.16-4.26; same call | 7/7 | 0 | Valid routes (all 4 admitted by bands; cell homogeneity passes `p=0.621` legacy, `p=0.071` DC) |
| 21 | S3 | Incident-cohort-only survival (`cmms_entry_cycles_m == 0`, 420 new 2024-2026 tools only) | Strong rival (You) | `IncOnly_Weib`: SEAL 7.13, SENS 4.90 (7/7 in band!); `IncOnly_KM`: SENS 4.99*; `IncOnly_Gamma`: SENS 5.22*; **0 flips** | 7/7 (Weib) / 5-6/7 (KM/Gam) | 0 | Discards 117 of 118 failures >3.0M cycles, leaving zero upper-tail support for `SENS-05` (2.98M-8.65M); standard survival practice retains left-truncated prevalent tools (Charter 3.2). Even Weibull incident-only lands 7/7 in band and all 3 give 0 flips |
| 22 | S3 | Per-cell LT-Weibull (7 separate survival models) | Choice pt (You) | SEAL 7.14, SENS 5.19*, ACTU 1.76*; **0 flips** | 5/7 | 0 | Homogeneity LR test across 7 cells strongly supports pooled wear-out law (`chi2(12)=12.47, p=0.409`); 0 flips even unpooled |
| 23 | S3 | Impact-cycle Weibull omitting left-truncation (`eta=2.870M`, +40.7%) | Box wrong | SEAL 7.85*, SENS 6.44*, PUMP 4.64*; SENS total 20.16 (flips SENS!) | 0/7 | 1 | Pinned by Charter 3.2 (pre-2024 CMMS onboarding) and standard survival analysis (omitting left-truncation causes length/survivor bias; F3 MSE 0.0374 vs 0.0084) |
| 24 | S3 | Operating-hours Weibull (no-LT `eta=4997h` or LT `eta=3432h`), static Dec-2026 share, or trailing 2026 rates | Box wrong | NoLT-Hrs: SENS 9.07*, SEAL 6.30*; LT-Hrs: SENS 7.81*, SEAL 4.92* (flips SENS!) | 0-1/7 | 1-2 | Pinned by physical duty divergence (0.28 vs 1.75 k-cycles/h) and F3 held-out check (MSE 0.0408 / 0.0650 / 0.1978 vs 0.0084) |
| 25 | S3 | Including superseded `DRAFT_2026` (`IMMEDIATE_JAN_2027_SCRAP`) rows | Choice pt | SEAL 1.20*, SENS 1.20*, GEAR 1.20* (flips SEAL to Monitoring!) | 4/7 | 1 | Explicitly pinned out verbatim by Standard 1.1 ("superseded 2026 preliminary drafts are excluded") and Charter 3.1 ("REPLACE_ON_REMOVAL ... rather than scrapping serviceable legacy tools") |
| 26 | S3 | Memoryless exponential (`k=1`) or 1-point annual midpoint/start-end quadrature | Choice pt (You) | Exp: SENS 5.86*; Mid1: SENS 3.97*; EndAvg: SENS 6.19* (0 flips) | 4-6/7 | 0 | Wear-out physics strongly rejects `k=1` (`k=1.983`); 1-point quadrature has 15-30% integration error over >95% annual turnover (12-month quadrature matches exact integral to 0.01) |

### B3. Convention Check

Every deciding convention in the author's answer was checked in both directions against the prompt and all 18 input files:
1. **Additive total risk rate, unweighted sum, per 1,000 planned 2027 operator-hours, 20.00 inclusive Redesign threshold, single-highest-stream Primary Risk Channel:** **Stated** verbatim in `LPA_Ergonomic_Safety_Standard_2027.pdf` Sections 1.2 and 2.1.
2. **All 7 cells evaluated for 1 Jan to 31 Dec 2027; `DRAFT_2026` excluded; `REPLACE_ON_REMOVAL` policy:** **Stated** verbatim in `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.1 and `LPA_Plant_Operations_Charter_2026.pdf` Section 3.1.
3. **All EHS severity tiers and all 4 QA defect types included:** **Stated** verbatim in `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a)-(b).
4. **Legacy Q1-2024 cell code mapping (`LPA-C1..C7` -> `VALV-01..SEAL-07`):** **Stated** verbatim in `LPA_Plant_Operations_Charter_2026.pdf` Section 1.2 and `cell_code_crosswalk.csv`.
5. **Monitored workstation shift hours (not badge hours) as historical MSD exposure denominator; 2027 fixture shifts relative to 2026 operating baseline effective 1 Jan 2027 alongside 2027 staffing/hour targets:** **Stated** verbatim in `LPA_Plant_Operations_Charter_2026.pdf` Section 2.1.
6. **Pre-2024 CMMS left-truncation onboarding (`2024-01-01` opening odometers, prior retirements absent):** **Stated** verbatim in `LPA_Plant_Operations_Charter_2026.pdf` Section 3.2.
7. **Tooling legacy operator-hour share equals active legacy tool fleet fraction:** **Forced** by exact data identity in `cell_tooling_exposure_2024_2026.csv` vs `cell_tool_fleet_register_2026.csv` (Dec-2026 difference `0.0000` on 5 cells and `0.0037-0.0080` on 2 cells with Dec-2026 retirements) and `1.0000` reconciliation of tooling exposure hours to badge shift hours.
8. **Zero unstated or contradicted deciding rules found.**

### B4. Prompt-Instruction Replay

1. *"Does each Lindholmen Precision Assembly Gothenburg cell require mandatory workstation redesign or routine ergonomic monitoring for 2027, and which risk channel is primary for each redesigned cell?"* -> Literal solver classifies all 7 cells against `20.00` (`LPA-ERG-2027` Section 2.1) and names the highest stream for each redesigned cell. Author follows literally.
2. *"Report the designations and primary channels in a linked Excel workbook for the 2027 workplace ergonomics review."* -> Literal solver builds a linked `.xlsx` workbook (`lpa_ergonomic_redesign_2027.xlsx`, 7 linked sheets with live formulas). Author follows literally.
3. *"Include each cell's projected 2027 musculoskeletal overexertion rate and cognitive assembly error rate."* -> Literal solver reports both rates per 1,000 planned 2027 operator-hours for all 7 cells. Author follows literally.
4. *"Show each cell's projected 2027 hand-arm tooling incident rate and combined total ergonomic risk rate against the redesign threshold."* -> Literal solver reports hand-arm tooling rates, combined additive totals, and threshold comparison against `20.00`. Author follows literally (Ask 3 + Combine + workbook).
- **Zero departures from prompt instructions.**

### B5. Cartesian Stability, Perturbations, and Margin Analysis

Across **960 Cartesian cross-specification combinations** (`16` defensible Step 1 EIV variants x `10` defensible Step 2 attrition/LC variants x `6` defensible Step 3 LT-survival/rate variants, including independent rivals `IncidentOnly_Weib`, `NegBin_RC`, `Surv_ExactDays`, `StepBin_LC`, `CellFE_BKM`, `Vib_2026_only`):
- **Designation flips:** `0 / 960`
- **Primary-channel flips:** `0 / 960` (thinnest primary lead across all 960 combos = `4.56` on `SEAL-07`)
- **Single-component `+/-5%` perturbations (6 shocks):** `0 / 6` flips (closest cell `ACTU-03` at `20.99` under `-5%` Step 2; `SENS-05` at `18.89` under `+5%` Step 1)
- **Worst-case box sum of filed bands (`[lo1+lo2+lo3, hi1+hi2+hi3]`):** **0 of 7 cells cross 20.00** (`ACTU-03` `[20.52, 22.49]`, `SENS-05` `[17.78, 19.68]`, `VALV-01` `[21.52, 26.08]`, `SEAL-07` `[21.64, 24.63]`, `PUMP-02` `[24.43, 28.11]`, `GEAR-04` `[13.36, 15.30]`, `HYDR-06` `[13.60, 14.64]`).

| Cell | Golden Total | 960-Combo Min | 960-Combo Max | Variant Spread | Gap to 20.00 | 2x Spread | Margin Status |
|---|---|---|---|---|---|---|---|
| PUMP-02 | 25.64 | 24.67 | 27.94 | 3.26 | +5.64 | 6.52 | 0 crossings (thin note: gap < 2x spread) |
| VALV-01 | 24.29 | 21.66 | 25.87 | 4.21 | +4.29 | 8.41 | 0 crossings (thin note: gap < 2x spread) |
| SEAL-07 | 23.08 | 22.22 | 24.18 | 1.96 | +3.08 | 3.93 | 0 crossings (thin note: gap < 2x spread) |
| ACTU-03 | 21.80 | 20.91 | 22.16 | 1.25 | +1.80 | 2.49 | 0 crossings (thin note: gap < 2x spread) |
| SENS-05 | 18.47 | 18.14 | 19.47 | 1.33 | -1.53 | 2.66 | 0 crossings (thin note: gap < 2x spread) |
| GEAR-04 | 14.29 | 13.38 | 15.24 | 1.86 | -5.71 | 3.72 | Comfortable (gap >= 2x spread) |
| HYDR-06 | 14.18 | 13.83 | 14.56 | 0.73 | -5.82 | 1.46 | Comfortable (gap >= 2x spread) |

No defensible variant crosses the 20.00 threshold on any cell (minimum distance to 20.00 across all 960 combinations is `0.53` on `SENS-05` max `19.47` and `0.91` on `ACTU-03` min `20.91`). Under the Part B Step 7 margin rule, gaps smaller than `2x` full Cartesian spread are noted under `improve` only and do not block determinism.

### B6. Reproducibility and Data Anomalies

- **Reproducibility (Seeds):** The golden pipeline across all three steps is 100% deterministic (closed-form/convex MLE and numerical quadrature; zero RNG calls). The optional SIMEX alternative in the Alternatives Box explicitly states `B = 50, seed = 20270517`; rerunning CRN SIMEX across 5 seeds (`20270517`, `42`, `12345`, `99999`, `20270101`) keeps `beta` in `[0.9276, 0.9825]` (`PUMP-02` `15.05-16.15`), inside every band with 0 flips. Stochastic Monte Carlo integer simulation of Step 2 roster turnover (2,000 replications across 3 seeds `20270517`, `42`, `99999`) reproduces the deterministic expectation to within `+/-0.03` on all 7 cells.
- **Data anomalies:**
  - `195` exact duplicate rows in `ergo_imu_shift_telemetry_2024_2026.csv` and `215` exact duplicate rows in `badge_shift_attendance_log_2024_2026.csv` (0 non-exact key duplicates). Even omitting deduplication leaves all 14 Step 1/Step 2 cell figures within `0.06` and 7/7 inside bands.
  - Zero nulls, zero whitespace issues, zero post-2026 dates, zero cross-table cell/date mismatches, zero operator attendance month gaps. All structural cutovers (`2024-04-01` cell codes, `2024-01-01` CMMS onboarding, `DRAFT_2026` exclusion) are explicitly documented in the shipped PDFs.

---

## Giveaway Check

Scanned all 18 input files (full text of 3 PDFs, all cells/formulas/comments/sheet visibility/properties of 3 `.xlsx` workbooks, and headers/full contents of 12 `.csv` files):
- **PDFs (`LPA_Ergonomic_Safety_Standard_2027.pdf`, `LPA_Plant_Operations_Charter_2026.pdf`, `LPA_Facility_Energy_Audit_2026.pdf`):** Clean operational governance and accounting standards only. Zero golden rates, zero redesign calls, zero method names (no mention of Regression Calibration, SIMEX, Gauss-Hermite, Weibull, Kaplan-Meier, Lynden-Bell, left-truncation, errors-in-variables, attenuation, learning curves, or attrition models). Clean LibreOffice Writer metadata with realistic December 2026 dates and named plant officers.
- **Excel workbooks (`production_schedule_and_staffing_2027.xlsx`, `capital_ergonomics_plan_2027.xlsx`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`):** All sheets visible, 0 cell comments, 0 formulas leaking answers, 0 hidden tabs.
- **CSV files:** Clean transactional/register/telemetry records only; no scripts, no solution memos, no summary rankings.
- **Result:** `giveaway_check: clean`

---

## Final Verdict and Improvement Notes

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `PROCEED` (APPROVE)
- **`correctness`:** `pass`
- **`decision_reproduces`:** `yes`
- **`determinism`:** `pinned`
- **`unpinned_forks`:** `none`
- **`giveaway_check`:** `clean`
- **`must_fix`:** `[]`
- **`improve` (non-blocking notes only):**
  1. **Thin margin note (Part B Step 7):** While zero defensible combinations (0/960 Cartesian, 0/6 +/-5% perturbations, and 0/7 worst-case band-box corners) cross the 20.00 threshold, the gap to 20.00 on `SENS-05` (`-1.53`, 960-combo range `18.14-19.47`, spread `1.33`) and `ACTU-03` (`+1.80`, range `20.91-22.16`, spread `1.25`) is less than `2x` full Cartesian spread (likewise on `PUMP-02`, `VALV-01`, `SEAL-07` due to empirical-2026-baseline Step 1 spread). This is informational only and does not affect determinism.
  2. **SIMEX variance note:** The golden Step 1 estimator (`beta_RC`) is fully deterministic; for the optional `V_S1_simex_rat` route in the Alternatives Box, common random numbers (CRN) across lambda points ensures tight cross-seed stability (`0.93-0.98`), whereas independent uncoupled noise draws on a 5-point grid with an unconstrained 3-parameter rational fit can show higher seed variance.
