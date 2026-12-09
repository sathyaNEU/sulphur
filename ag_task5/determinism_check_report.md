# Holistic Audit v6 (Determinism Mode, Pass 2) - ag_task5

Audit date: 2026-12-09
Workspace: `/tmp/holistic-ag_task5/` (18 shipped input files, no model runs yet)
Manifest MD5s:
- `prompt.txt`: `3a8ccc6cf72726526e937197b245ffd9`
- `target.zip`: `7f9914d1bd40e7c9dd3a89a28a234ad0`
- `submission.md`: `a0d499269791e9a816c889158a26bbc3`

## Summary Verdict and Audit Lines

- **Verdict:** DETERMINISTIC
- **Disposition:** FIX_NOW
- `correctness: correct`
- `figures_checked: 28`
- `mismatches: 0`
- `decision_reproduces: yes`
- `determinism: pinned`
- `unpinned_forks: 0`
- `giveaway_check: clean`

Notes on Disposition (`FIX_NOW`, answer-block polish only; zero prompt or input-pack changes required):
1. The committed 7-cell call (Redesign: `SEAL-07`, `VALV-01`, `PUMP-02`, `ACTU-03`; Monitoring: `SENS-05`, `GEAR-04`, `HYDR-06`), all 28 deciding figures, all fitted parameters, all 3 held-out checks, the independence lattice, all 6 valid routes and both tempting wrong approaches in the Alternatives box, and the 448,480 planned-hours reconciliation reproduce cleanly with 0 mismatches, 0 designation flips across 616+ Cartesian cross-specification combinations and all 6 +/-5% perturbations, and 0 giveaways in the cleaned Pass 2 PDFs and data pack.
2. Every standalone strong standard rival in Step 1 (16/16) and Step 3 (13/13) sits inside the stated 2-dp bands. In Step 2, 20/22 strong standard rivals sit inside every 2-dp band, while two genuinely standard, unpinned Step 2 variants clip a single cell's lower bound by 0.02 to 0.06 with zero impact on the call:
   - Continuous exact-day joint exact-plus-interval survival MLE with EOM exit timing (`JointExact_EOM`) gives `GEAR-04 = 6.335` (rounds to `6.34` vs stated lower bound `6.36`; discrete monthly-interval `JointMonthlyInt_EOM` gives `6.365`).
   - Natural cubic spline in raw cumulative shifts (`cr(s, df=4)` and `cr(s, df=5)`, Poisson log-link) gives `SENS-05 = 4.814` (`4.81`) and `4.847` (`4.85`) vs stated lower bound `4.87` (the bare -3% floor `5.02 * 0.97`; `cr(log(1+s), df=5)` sits on the exact `4.87` edge).
   - Additionally, stacking canonical log-link `Log_LinF` with zero Jan-1 initialization in Step 1 nudges `SENS-05` to `7.23` vs `7.26` (-0.03), and F1/F2 prose labels the out-of-time 2025->2026 trailing-rate benchmark (`1.64` / `1.86`) as "trailing 2026" / "trailing 2025/2026" rather than "trailing 2025".
3. Widening those two Step 2 lower bounds by 0.03-0.06 (`GEAR-04: 6.36 -> 6.33`, `SENS-05: 4.87 -> 4.81`, plus optional `SENS-05` S1 `7.26 -> 7.23`) and tightening the F1/F2 label in `submission.md` admits every strong standard rival while keeping every wrong approach excluded by 0.59 to 1.53+ points, with zero edits to `prompt.txt` or `target.zip`.

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, Supplementary answers (workbook layout, 21 step rates with 2-dp bands, combined totals/margins in Combine), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box (6 valid routes + 2 tempting wrong approaches) are all populated with explicit computed values.
2. **Inputs belong to this task:** PASS. All 18 files in `/tmp/holistic-ag_task5/inputs/` belong to Lindholmen Precision Assembly AB (Hisingen plant, Gothenburg, Sweden), covering all 7 active cells (`VALV-01`, `PUMP-02`, `ACTU-03`, `GEAR-04`, `SENS-05`, `HYDR-06`, `SEAL-07`), Q1-2024 legacy codes (`LPA-C1` to `LPA-C7`), 2024-2026 operating logs, 2027 schedules/standards/capital plan, and 3 unlabelled Gothenburg plant distractors (`LPA_Facility_Energy_Audit_2026.pdf`, `plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`).

---

## Part A: Solution Correctness

### A.1 Data Integrity and Control Reconciliations

All reconciliations were derived independently from `/tmp/holistic-ag_task5/inputs/` in `/tmp/holistic-ag_task5/work/` with `python3 -I`:
- Exact deduplication: `badge_shift_attendance_log_2024_2026.csv` has 119,068 raw rows, 215 exact duplicate replay rows (`pk_dups == exact_dups == 215`), 118,853 clean operator-shifts, 0 duplicate `(operator_id, shift_date)` keys, 950,898.28 total operator-hours. `mes_work_order_executions_2024_2026.csv` has 172,542 raw rows, 190 exact duplicate replay rows (`pk_dups == exact_dups == 190`), 172,352 clean executions across 42 SKUs. All other 10 CSVs have 0 exact or primary-key duplicates.
- Q1-2024 code cutover (`2024-04-01`, `cell_code_crosswalk.csv` and `LPA_Plant_Operations_Charter_2026.pdf` Sec 1.2): 0 legacy codes on/after `2024-04-01` and 0 canonical codes before `2024-04-01` across all 7 longitudinal tables (`badge`, `mes`, `ehs`, `qa`, `vib`, `texp`, `overhaul`).
- 2027 planned hours identity (`planned_hours_2027 == planned_seats_2027 * sum(2027_Crew_Shift_Calendar.planned_shift_hours)`): exact 0 diff on all 7 cells, total `448,480` hours:
  - `VALV-01`: 30 seats * 266 shifts * 8 h = 63,840 (`ROT_3_1`)
  - `PUMP-02`: 32 seats * 268 shifts * 8 h = 68,608 (`ROT_6_2`)
  - `ACTU-03`: 50 seats * 237 shifts * 8 h = 94,800 (`ROT_4_2`)
  - `GEAR-04`: 31 seats * 176 shifts * 8 h = 43,648 (`ROT_2_2`)
  - `SENS-05`: 28 seats * 237 shifts * 8 h = 53,088 (`ROT_4_2`)
  - `HYDR-06`: 34 seats * 251 shifts * 8 h = 68,272 (`ROT_5_2`)
  - `SEAL-07`: 28 seats * 251 shifts * 8 h = 56,224 (`ROT_5_2`)
- Event and exposure joins: `cell_tooling_exposure_2024_2026.csv` (252 rows) reconciles 1.000000 (`max_abs_diff = 0.000000`) to deduplicated badge hours; daily MES `sum(order_hours)` reconciles to all 118,853 badge shifts with 0 unmatched and `max_hr_diff = 0.000000`; all 6,062 EHS, 7,995 QA, and 5,935 vibration events match deduplicated badge shifts with 0 unmatched.
- Workforce and fleet registers: `training_qualification_register_2026.csv` has 425 unique certified operators (0 cell transfers, 340 observed in 2024-2026 badge logs, 85 certified in 2022-2023 who exited before 2024); active Dec-2026 badge operators match `2027_Cell_Targets.active_seats_dec_2026` exactly on all 7 cells (`VALV-01` 28, `PUMP-02` 30, `ACTU-03` 26, `GEAR-04` 30, `SENS-05` 28, `HYDR-06` 34, `SEAL-07` 22). `cell_tool_fleet_register_2026.csv` (256 active legacy pneumatic + 304 active DC nutrunners = 560 tools, 0 overlap with 75 removed tools in `tool_overhaul_and_failure_log_2022_2026.csv`) matches `capital_ergonomics_plan_2027.xlsx` (`APPROVED_2027` rows) exactly on all 7 cells; 3 `DRAFT_2026` (`IMMEDIATE_JAN_2027_SCRAP`) rows are excluded per `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 and Charter Sec 3.1.

### A.2 Independent Reproduction of All 28 Deciding Figures

| Cell | S1 Derived (Author) | S2 Derived (Author) | S3 Derived (Author) | Unrounded Total (Author) | Margin vs 20.00 | Designation | Match |
|---|---:|---:|---:|---:|---:|---|---|
| SEAL-07 | 4.2538 (4.25) | 12.3498 (12.35) | 6.4439 (6.44) | 23.0475 (23.05) | +3.05 | Mandatory Workstation Redesign | YES |
| VALV-01 | 13.1007 (13.10) | 5.8344 (5.83) | 3.2600 (3.26) | 22.1951 (22.20) | +2.20 | Mandatory Workstation Redesign | YES |
| PUMP-02 | 12.4736 (12.47) | 5.4510 (5.45) | 4.2256 (4.23) | 22.1501 (22.15) | +2.15 | Mandatory Workstation Redesign | YES |
| ACTU-03 | 2.5084 (2.51) | 17.8231 (17.82) | 1.7587 (1.76) | 22.0902 (22.09) | +2.09 | Mandatory Workstation Redesign | YES |
| SENS-05 | 7.4946 (7.49) | 5.0217 (5.02) | 5.1332 (5.13) | 17.6496 (17.65) | -2.35 | Routine Ergonomic Monitoring | YES |
| GEAR-04 | 5.8709 (5.87) | 6.6733 (6.67) | 4.0532 (4.05) | 16.5973 (16.60) | -3.40 | Routine Ergonomic Monitoring | YES |
| HYDR-06 | 3.4615 (3.46) | 6.2772 (6.28) | 4.7536 (4.75) | 14.4924 (14.49) | -5.51 | Routine Ergonomic Monitoring | YES |

All 28 deciding figures reproduce with 0 mismatches (`mismatches: 0`). Continuous optimization of Step 1 `tau` yields `tau = 2.8147` (`VALV-01 = 13.11`, `PUMP-02 = 12.48`, NLL `23103.794` vs `23103.797` at grid `tau = 2.80`), within 0.01 of the grid-profiled `tau = 2.80` solution.

### A.3 Fitted Parameters, 2026 Held-Out Checks, Independence Lattice, and Alternatives Box

- **Fitted parameters:**
  - Step 1 (`tau = 2.80`): `b0 = 1.9795` (author `1.9795`), `b1(w) = 2.2877` (author `2.2877`), `b2(F^2) = 15.6980` (author `15.6981`).
  - Step 2 vintage survival MLE attrition: `ACTU-03` 62.47%, `SEAL-07` 36.60%, `GEAR-04` 17.62%, `SENS-05` 9.96%, `VALV-01` 7.75%, `PUMP-02` 7.13%, `HYDR-06` 5.22%, plant pooled 21.70% (all 8 exact). Exp LC MLE: `err_asym = 3.3929` (author `3.3928`), `err_nov = 28.3784` (author `28.3793`), `tau = 158.67` shifts (author `158.67`).
  - Step 3 pooled incident hazards: `10.0457` (`10.05`) per 1,000 legacy pneumatic hours and `1.2027` (`1.20`) per 1,000 DC nutrunner hours. Right-censored Weibull MLE (75 failures + 256 right-censored active tools): `k = 3.9201` (`3.920`), `eta = 3424.66` (`3424.7`); uncensored Weibull: `k = 2.8494` (`2.849`), `eta = 2705.12` (`2705.1`). Projected 2027 legacy tool exposure shares: `SENS-05` 44.45%, `SEAL-07` 59.27% (both exact).
- **2026 held-out checks (F1, F2, F3):**
  - `F1`: median 2026 rolling 5-day lifted mass = `0.8716` tonnes (exact); across the 11 cell-by-load strata with `n >= 100` (excluding `HYDR-06 hi=1 n=9` and `SEAL-07 hi=1 n=28`), MAE = `0.4368` (`0.44`) vs `1.9189` (`1.92`) static-mass additive GLM vs `1.6386` (`1.64`) trailing 2025 cell rate carried out-of-time into 2026 (note: in-sample trailing 2026 cell rate yields `1.4733`; Step 1 prose says "trailing 2026" and should say "trailing 2025" to match the out-of-time evaluation).
  - `F2`: training on 2024-2025 and propagating Dec-2025 active rosters plus 2026 seat expansion (`HYDR-06` grew from 16 seats in Dec 2025 to 34 seats in 2026) yields 2026 cell QA MAE = `0.5433` (`0.54`) vs `2.1952` (`2.20`) zero-attrition vs `1.8571` (`1.86`) trailing 2025 (prose says "trailing 2025/2026"; tightening to "trailing 2025" is cleaner).
  - `F3`: 2025-12-31 active legacy fleet = `192` tools (151 active through 2026 + 41 removed in 2026); quartile removal-fraction RMSE = `0.0934` (`0.094`) vs `0.1188` (`0.119`) constant-hazard exponential vs `0.1964` (`0.197`) uncensored Weibull vs `0.2405` (`0.240`) zero-removal.
  - Composite error ratios (arithmetic mean of F1/F2/F3 ratios to golden): Golden `1.00x`, Wrong 1 `3.24x`, Wrong 2 `3.25x` (exact).
- **Independence lattice (all exact):**
  - Omit S1 alone (StaticAdd S1 + Golden S2 + Golden S3): `PUMP-02` drops to `18.25` (Monitoring) and `VALV-01` drops to `18.30` (Monitoring).
  - Omit S2 alone (Golden S1 + ZeroAttr S2 + Golden S3): `ACTU-03` drops to `17.82` (Monitoring).
  - Omit S3 alone (Golden S1 + Golden S2 + ExpConst S3): `SENS-05` rises to `21.11` (false Redesign).
- **Alternatives box verification (all 6 valid routes and both wrong approaches reproduce to 2dp):**
  - `V_S1_dist_lag_7d`: `PUMP-02` 12.18, `VALV-01` 12.98, `GEAR-04` 5.85 (exact).
  - `V_S1_init_zero_2027`: `PUMP-02` 12.41, `VALV-01` 13.07, `GEAR-04` 5.87 (exact).
  - `V_S2_badge_exit_km`: `ACTU-03` 17.80/17.81, `SEAL-07` 12.11, `GEAR-04` 7.01 (exact).
  - `V_S2_badge_km_eom`: `ACTU-03` 17.54, `SEAL-07` 11.86 (exact).
  - `V_S3_gamma_surv` / `V_S3_kaplan_meier`: `SEAL-07` 6.41 / 6.56, `SENS-05` 5.76 / 5.05 (exact).
  - `V_J1_dlag_km_gamma`: `SEAL-07` 22.75, `PUMP-02` 21.91, `VALV-01` 22.22, `ACTU-03` 22.10, `SENS-05` 18.69 (exact).
  - Wrong 1 (StaticAdd + ZeroAttr + ExpConst): `PUMP-02` 18.30, `VALV-01` 18.26, `ACTU-03` 17.92, `SENS-05` 19.79, composite `3.24x` (exact).
  - Wrong 2 (Trailing 2026 flat): `PUMP-02` 17.64, `VALV-01` 17.67, `ACTU-03` 19.76, `GEAR-04` 23.92, `SENS-05` 22.98, composite `3.25x` (exact).

---

## Part B: Determinism

### B.1 Committed Answer and Deciding Steps

- **Committed answer:** Designate `SEAL-07` (23.05), `VALV-01` (22.20), `PUMP-02` (22.15), and `ACTU-03` (22.09) for Mandatory Workstation Redesign (`>= 20.00` per 1,000 planned 2027 operator-hours); retain `SENS-05` (17.65), `GEAR-04` (16.60), and `HYDR-06` (14.49) on Routine Ergonomic Monitoring.
- **Deciding steps:** Three independent projection channels that each shift cells across the `20.00` redesign boundary:
  1. Step 1 (MSD overexertion): capturing convex multi-day biomechanical fatigue carryover under 2027 shift-block compression (`PUMP-02` `ROT_6_2`, `VALV-01` `ROT_3_1`) and decompression (`GEAR-04` `ROT_2_2`).
  2. Step 2 (Cognitive assembly error): capturing cell-specific operator attrition (`ACTU-03` 62.5%, `SEAL-07` 36.6%) and 2027 seat expansion (`ACTU-03` 26->50, `SEAL-07` 22->28) propagating along the novice-to-veteran learning curve.
  3. Step 3 (Hand-arm tooling incident): capturing right-censored wear-out aging (`k = 3.92`, `eta = 3425h`) under `APPROVED_2027` `REPLACE_ON_REMOVAL` (`SENS-05` aged fleet at 3150h duty converts rapidly to 44.45% legacy share vs `SEAL-07` fresher fleet at 59.27%).

### B.2 Evidence Fork Table (32 Rows Run in Code)

Every row below was executed in Python (`python3 -I`) in `/tmp/holistic-ag_task5/work/`. Column `Band Check` compares all 7 cells at 2-dp display precision against the author's stated bands in `submission.md`.

| # | Fork / Alternative | Category / Source | Computed Key Figures (per 1,000 h) | Band Check (7 cells) | Call Impact | Pin / Ruling |
|---:|---|---|---|---|---|---|
| 1 | S1 Continuous `tau = 2.815` (AddQuad) | Estimator / choice point | VALV 13.11, PUMP 12.48, GEAR 5.87, SENS 7.49 | 7/7 IN | No flip | Admitted inside band |
| 2 | S1 Zero Jan-1 init (`V_S1_init_zero_2027`) | Boundary / box valid | VALV 13.07, PUMP 12.41, GEAR 5.87, SENS 7.45 | 7/7 IN | No flip | Admitted inside band |
| 3 | S1 Actual Dec-2026 carryover init | Boundary / you | VALV 13.11, PUMP 12.44, GEAR 5.88, SENS 7.48 | 7/7 IN | No flip | Admitted inside band |
| 4 | S1 Additive linear + quad (`Add_LinQuad`) | Fitted form / strong rival | SEAL 4.42, VALV 12.90, PUMP 12.30, SENS 7.60 | 7/7 IN | No flip | Admitted inside band |
| 5 | S1 Canonical log-link GLM (`Log_LinF`) | Estimator / strongest rival | SEAL 4.26, VALV 13.44, PUMP 12.69, ACTU 2.63, SENS 7.28 | 7/7 IN | No flip | Admitted inside band |
| 6 | S1 Canonical log-link GLM (`Log_LinQuad`) | Estimator / strong rival | SEAL 4.43, VALV 13.03, PUMP 12.32, SENS 7.59, HYDR 3.61 | 7/7 IN | No flip | Admitted inside band |
| 7 | S1 7-day quad distributed lag (`V_S1_dist_lag_7d`) | Estimator / box valid | VALV 12.98, PUMP 12.18, GEAR 5.85, SENS 7.75 | 7/7 IN | No flip | Admitted inside band |
| 8 | S1 7d/14d log-link dist lag (`Dlag7_LogLin` / `14d`) | Estimator / strong rival | Dlag7: VALV 13.37, PUMP 12.40, GEAR 5.76; Dlag14: 13.49/12.48 | 7/7 IN | No flip | Admitted inside band |
| 9 | S1 7d log-link + roll7^2 (`Dlag7_LogQuad`) | Fitted form / you | SEAL 4.44 (4.442), VALV 12.56, PUMP 12.11, SENS 7.87 | 7/7 IN (2dp) | No flip | Admitted inside band |
| 10 | S1 Natural cubic spline `cr(F, df=4)` & NegBin `Log_LinF` | Estimator / strong rival | Spline: VALV 12.94, PUMP 12.26, SENS 7.60; NB: 13.44/12.69/7.28 | 7/7 IN | No flip | Admitted inside band |
| 11 | S1 Mass-per-8h & 2025-2026 post-cutover window | Unit & window / choice pt | Mass8h: VALV 13.11, PUMP 12.46; 25-26: VALV 13.47, PUMP 12.78 | 7/7 IN | No flip | Admitted inside band |
| 12 | S1 Stacked `Log_LinF + InitZero2027` | Double fork / you | SEAL 4.25, VALV 13.41, PUMP 12.62, SENS 7.23 (-0.03 vs 7.26) | 6/7 IN (SENS -0.03) | No flip | Optional S1 band trim `7.26 -> 7.23` (FIX_NOW) |
| 13 | S1 Additive linear-F only (`Add_LinF_Only`) | Fitted form / curvature | SEAL 5.10, VALV 11.56, PUMP 11.13, GEAR 6.30 | 0/7 IN | No flip | Rejected by curvature LRT (`2*dNLL = 60.6, p < 1e-14`) |
| 14 | S1 Static single-shift GLM (Log / Add) & Trailing 2026 | Wrong / box wrong | StaticAdd: PUMP 8.57, VALV 9.20; Tr26: PUMP 6.64, GEAR 10.83 | 1-2/7 IN | FLIPS (PUMP, VALV, GEAR) | Standard practice (ignores scheduled shift-block compression) + F1 MAE 1.92/1.64 vs 0.44 |
| 15 | S1 Exclude `FIRST_AID_MODIFIED` severity tier | Who counts / scope | Drops 3,360 of 6,062 EHS rows (-55.4% S1) | 0/7 IN | FLIPS (VALV, PUMP) | Ruled out: `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.2(a) ("all severity tiers") |
| 16 | S2 Vintage survival exact-day & EOM/MOM/ExactCal | Timing & calendar / choice pt | VintDay EOM: SEAL 12.01, ACTU 17.38, GEAR 6.40; ExactCal: 12.33/17.83 | 7/7 IN | No flip | Admitted inside band |
| 17 | S2 Badge monthly KM pooled (`badge_exit_km`) SOM & EOM | Estimator / box valid | SOM: ACTU 17.80, SEAL 12.11, GEAR 7.01; EOM: 17.54, 11.86, 6.73 | 7/7 IN | No flip | Admitted inside band |
| 18 | S2 Badge product-limit KM (`badge_km35`) SOM & EOM | Estimator / strong rival | SOM: ACTU 17.86, SEAL 12.15, GEAR 7.04; EOM: 17.60, 11.90, HYDR 5.98 | 7/7 IN | No flip | Admitted inside band |
| 19 | S2 Exact-day continuous badge hazard (`badge_cont`) SOM & EOM | Estimator / strong rival | SOM: SEAL 12.01, ACTU 17.60; EOM: SEAL 11.78, ACTU 17.34, GEAR 6.67 | 7/7 IN | No flip | Admitted inside band (with Dec-2026 active cutoff; max active gap = 11d) |
| 20 | S2 Joint survival MLE: Monthly-Int (SOM/EOM) & Exact-Day SOM | Estimator / strong rival | MoInt EOM: SEAL 11.93, ACTU 17.45, GEAR 6.37, SENS 4.88; Exact SOM: GEAR 6.56 | 7/7 IN | No flip | Admitted inside band |
| 21 | S2 Joint exact-day survival MLE + EOM (`JointExact_EOM`) | Estimator / strongest rival | SEAL 11.88, VALV 5.74, PUMP 5.38, ACTU 17.32, SENS 4.87, GEAR 6.34 (-0.02 vs 6.36) | 6/7 IN (GEAR -0.02) | No flip | **FIX_NOW**: widen `GEAR-04` S2 band `6.36 -> 6.33` in `submission.md` |
| 22 | S2 LC forms: Shift-level, Cum-Hours, 2024+ hires, PowerLC, LogSpline | Fitted form / strong rivals | 2024+ LC: ACTU 17.67, SENS 4.88; PowerLC: 17.82/4.98; `cr(log(1+s),5)`: SENS 4.87 | 7/7 IN | No flip | Admitted inside band (Wright zero-floor power law rejected: `2*dNLL = 56.7`) |
| 23 | S2 Natural cubic spline raw shifts `cr(s, df=4/5)` | Fitted form / strong rival | `df=5`: SENS 4.85 (-0.02); `df=4`: SENS 4.81 (-0.06); all other 6 cells IN | 6/7 IN (SENS -0.02/-0.06) | No flip | **FIX_NOW**: widen `SENS-05` S2 band `4.87 -> 4.81` in `submission.md` (cubic `bs(s)` rejected by boundary plunge to 2.39 at s=1300) |
| 24 | S2 Zero-attrition aging, Plant-pooled attrition, Trailing 2026 | Wrong / box wrong | Zero: ACTU 13.55, SEAL 9.51; Pool: ACTU 14.81, VALV 7.12; Tr26: ACTU 15.60, HYDR 11.36 | 0/7 IN | FLIPS (ACTU, HYDR) | Standard practice (ignores 62%/37% observed turnover & seat expansion) + F2 MAE 2.20/1.86 vs 0.54 |
| 25 | S3 Right-censored Gamma, Log-Normal, Log-Logistic MLE | Estimator / strong rivals | Gamma: SEAL 6.41, SENS 5.76; LogNorm: 6.43, 6.23; LogLog: 6.43, 5.74 | 7/7 IN | No flip | Admitted inside band |
| 26 | S3 Non-parametric KM (step & linear-interp), Nelson-Aalen (flat/zero tail) | Estimator / strong rivals | KM: SEAL 6.56, SENS 5.05; KM-lin: 6.53, 4.97; NA: 6.57, 5.14/5.09 | 7/7 IN | No flip | Admitted inside band (`S_KM(4605.2h) = 0.000` exact) |
| 27 | S3 Piecewise Exponential (fixed & quartile cuts) & Monthly 12-step quad | Estimator & quad / rivals | PWE-fix: SEAL 6.55, SENS 5.03; PWE-q: 6.63, 5.26; Monthly12: 6.45, 5.13 | 7/7 IN | No flip | Admitted inside band |
| 28 | S3 Empirical Bayes cell rates, Cell-FE Poisson GLM, 2026-only rates | Weights & window / rivals | EB: SEAL 6.47, SENS 5.16, GEAR 4.02; CellFE: GEAR 3.83 (3.826); 2026r: 6.34, 5.05 | 7/7 IN (2dp) | No flip | Admitted inside band (CellFE LRT `2*dLL = 5.77, df=6, p=0.45`; Weibull cell-scale LRT `2*dLL = 2.23, df=6, p=0.90`) |
| 29 | S3 Constant-hazard Exponential & Uncensored Weibull | Wrong / box wrong | Exp: SENS 8.60, SEAL 7.24; Uncens: SEAL 5.24, SENS 4.20 | 0/7 IN | FLIPS (SENS under Exp -> 21.11) | Standard practice (length-biased censoring omission; LRT `2*dLL = 150.6` rejects Exp) + F3 RMSE 0.119/0.197 vs 0.094 |
| 30 | S3 Include `DRAFT_2026` immediate-scrap rows | Policy / scope | Drops SEAL, SENS, GEAR S3 to 1.20 | 4/7 IN (3 OOB) | FLIPS (SEAL -> 17.80) | Ruled out: `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 & Charter Sec 3.1 (`APPROVED_2027`, `REPLACE_ON_REMOVAL`) |
| 31 | Rounding order: sum of 2-dp rounded steps vs unrounded sum | Rounding / order of ops | SEAL 23.04 vs 23.05, VALV 22.19 vs 22.20, SENS 17.64 vs 17.65, GEAR 16.59 vs 16.60 | Max diff 0.01 | No flip | Explicitly stated in `Combine` step 1; 0.01 display difference, zero threshold impact |
| 32 | Data anomalies: un-deduped badge/MES or dropping Q1-2024 legacy rows | Data anomalies / hygiene | Undedup S1: VALV 12.93, PUMP 12.30; No-Q1 S1: VALV 13.09, PUMP 12.46 | 7/7 IN | No flip | Dedup forced by exact PK replay; crosswalk stated in Charter Sec 1.2 & `cell_code_crosswalk.csv` |

### B.3 Cartesian Cross-Specification Stability, Perturbations, and Margin Check

- **616-combination core Cartesian grid** (8 Step 1 x 11 Step 2 x 7 Step 3 strong rivals): **0 designation flips** across all 616 combinations.
  - `SEAL-07`: `[22.42, 23.35]` (min distance to 20.00 = `+2.42`, dist/spread = `2.59x`)
  - `VALV-01`: `[21.85, 22.75]` (min distance = `+1.85`, dist/spread = `2.07x`)
  - `PUMP-02`: `[21.72, 22.54]` (min distance = `+1.72`, dist/spread = `2.11x`)
  - `ACTU-03`: `[21.57, 22.31]` (min distance = `+1.57`, dist/spread = `2.12x`)
  - `SENS-05`: `[17.19, 19.18]` (min distance = `-0.82`, dist/spread = `0.41x`)
  - `GEAR-04`: `[16.18, 17.23]` (min distance = `-2.77`, dist/spread = `2.63x`)
  - `HYDR-06`: `[14.18, 14.84]` (min distance = `-5.16`, dist/spread = `7.76x`)
- **Full worst-case envelope across ALL strong standard rivals** (including `JointExact_EOM`, `cr(s, df=4/5)`, `Log_LinF + InitZero`, `S3_LogNorm`, `S3_CellFE`, `S3_EB`): **0 crossings of 20.00** (`SEAL-07` min 22.30, `VALV-01` min 21.47, `PUMP-02` min 21.54, `ACTU-03` min 21.54, `SENS-05` max 19.42, `GEAR-04` max 17.24, `HYDR-06` max 15.13).
- **All 6 component +/-5% perturbations** (S1 +/-5%, S2 +/-5%, S3 +/-5%): **0 designation flips**; thinnest perturbed clearance is `ACTU-03 = 21.20` (`+1.20`) under `S2 * 0.95`.
- **Margin note (Part B step 7):** Baseline thinnest boundary clearance is `ACTU-03` at `+2.09` (`SENS-05` at `-2.35`). On `SENS-05`, the worst-case Cartesian spread (`1.99`, driven solely by heavy-tailed `S3_LogNorm` `6.23` vs Weibull `5.13` / KM `5.05`, where `LogNorm` has `2*dLL = 25.4` worse fit than Weibull) gives a baseline gap-to-spread ratio of `1.18x` (`< 2x` rule-of-thumb note), with zero variants crossing `20.00` (worst corner `19.18`, still `0.82` below `20.00`). Note only; not a fail.

### B.4 Prompt-Instruction Replay

| Prompt Sentence | Literal Solver Requirement | Author Compliance | Status |
|---|---|---|---|
| "What 2027 ergonomic action does each Lindholmen Precision Assembly Gothenburg cell require, mandatory workstation redesign or routine ergonomic monitoring?" | Assign one of the two named tiers (`Mandatory Workstation Redesign` or `Routine Ergonomic Monitoring`) to each of the 7 Gothenburg cells for 2027. | Exact 7-cell committed call using exact vocabulary from `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 2.1. | PASS |
| "Deliver the designations in a linked Excel workbook for the 2027 workplace ergonomics review." | Produce a formula-linked Excel workbook containing the designations and supporting sheets. | `lpa_ergonomic_redesign_2027.xlsx` with 7 formula-linked sheets documented in Supplementary answers. | PASS |
| "Show each cell's projected 2027 musculoskeletal overexertion rate and cognitive assembly error rate." | Report projected 2027 S1 and S2 rates per 1,000 planned 2027 operator-hours for all 7 cells. | All 7 S1 and all 7 S2 rates reported with 2-dp bands in Supplementary answers 1 and 2. | PASS |
| "Add each cell's projected 2027 hand-arm tooling incident rate and its combined total risk rate against the redesign threshold." | Report projected 2027 S3 rate, unweighted combined total (`S1 + S2 + S3`), and margin against `20.00` for all 7 cells. | All 7 S3 rates reported in Supplementary answer 3; combined totals and threshold margins reported in Combine and workbook summary sheets. | PASS |

### B.5 Convention Check (Searched Both Ways)

| Deciding Rule / Convention | Classification | Grounded Evidence (Quoted) | Conflicting Source? |
|---|---|---|---|
| Evaluation scope & period (7 cells, Jan 1 - Dec 31, 2027) | `stated` | `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1: "all seven active precision electromechanical assembly cells (VALV-01, PUMP-02, ACTU-03, GEAR-04, SENS-05, HYDR-06, and SEAL-07) for the twelve-month period from 1 January 2027 through 31 December 2027 (365 calendar days)." | None |
| Additive risk formula & denominator | `stated` + `forced` | Standard Sec 1.2: "expected 2027 events per thousand planned 2027 cell operator-hours ... unweighted sum of three mutually exclusive safety and human-reliability streams"; `planned_hours_2027 == planned_seats_2027 * sum(planned_shift_hours)` reconciles 0-diff (448,480 h). | None |
| EHS severity inclusion (all 3 tiers) | `stated` | Standard Sec 1.2(a): "encompassing all logged musculoskeletal overexertion cases in the plant EHS ergonomic incident register across all severity tiers (first-aid modified duty, medical treatment, and restricted duty)." | None |
| Redesign threshold & boundary inclusivity | `stated` | Standard Sec 2.1: "Mandatory Workstation Redesign if its projected 2027 Total Ergonomic Risk Rate is 20.00 or higher per thousand planned 2027 operator-hours (inclusive lower bound). Cells below 20.00 ... remain on Routine Ergonomic Monitoring." | None |
| Capital plan version & replacement policy | `stated` | Standard Sec 1.1: "Only formally approved 2027 capital ergonomics schedules enter the 2027 operating baseline; superseded 2026 preliminary drafts are excluded." Charter Sec 3.1: "policy code REPLACE_ON_REMOVAL, effective 1 January 2027 ... upon individual tool wear-out failure or overhaul removal rather than scrapping serviceable legacy tools ahead of failure." | None |
| Pre-Apr-2024 cell code cutover | `stated` + `forced` | Charter Sec 1.2 + `cell_code_crosswalk.csv`: 1-to-1 mapping `LPA-C1..C7 -> VALV-01..SEAL-07` on `2024-04-01`; verified 0 misplaced codes across all 7 tables. | None |
| Effective date of 2027 schedules & headcount targets | `stated` | Charter Sec 2.1: "Approved 2027 cell shift calendars, headcount targets, and SKU build allocations take effect on 1 January 2027." | None |
| Exact duplicate replay removal | `forced` | `badge` (215 exact dups) and `mes` (190 exact dups) have `exact_dups == pk_dups`; only deduplicated logs reconcile 1.000000 to `cell_tooling_exposure_2024_2026.csv` and `sum(order_hours) == shift_hours`. | None |
| Dec-2026 exit classification (4 Nov 28-30 operators) | `forced` | Max inter-shift gap across all 118,853 shifts is 11 days; active Dec-2026 badge counts match `2027_Cell_Targets.active_seats_dec_2026` 100% only when those 4 operators (30-32d absent) are treated as exited. | None |

Zero `unstated` or `contradicted` deciding rules found.

### B.6 Reproducibility and Data Anomalies

- **Reproducibility:** Zero stochastic steps (no Monte Carlo, bootstrap, or random splits). All MLEs, closed-form cohort propagations, and numerical integrals are strictly deterministic. Step 3 midpoint quadrature converges to `max_abs_diff = 2.6e-5` between `N = 100` and `N = 2000`.
- **Data anomalies audited:** (1) 215 exact duplicate rows in `badge` and 190 in `mes` (forced deduplication via PK & exact exposure reconciliation; even un-deduped S1 stays inside all 7 bands); (2) Q1-2024 legacy cell codes `LPA-C1..C7` (mapped cleanly via Charter Sec 1.2 and `cell_code_crosswalk.csv`); (3) 3 superseded `DRAFT_2026` immediate-scrap rows in `capital_ergonomics_plan_2027.xlsx` (excluded by Standard Sec 1.1 & Charter Sec 3.1); (4) 85 pre-2024 certified operators absent from 2024-2026 badge logs (handled naturally by vintage survival and joint exact+interval MLE); (5) 4 operators certified in Dec 2026 (`age_mo = 0`, zero hazard weight in vintage MLE); (6) 3 unlabelled plant distractors (unrelated to ergonomic risk streams).

### B.7 Giveaway and Vocabulary Grounding Check

- **Giveaway scan (all 18 files, PDF text/tables/metadata, XLSX XML/comments/formulas/defined names):** CLEAN (`giveaway_check: clean`).
  - `LPA_Ergonomic_Safety_Standard_2027.pdf` and `LPA_Plant_Operations_Charter_2026.pdf` (Pass 2 cleaned versions) contain ZERO golden figures, ZERO designation answers, ZERO statistical/modeling method hints (zero hits for `Weibull`, `Poisson`, `carryover`, `Kaplan`, `Nelson`, `attrition`, `learning curve`, `censored`, `Gamma`, `Log-Normal`, `Empirical Bayes`, `held-out`, `burn-in`, `distributed lag`, `tau`), while cleanly pinning all scope, denominator, severity, policy, cutover, and threshold rules.
  - Zero comments, zero hidden sheets, zero formulas, and zero external toolchain giveaways in all 3 XLSX files.
- **Gate B action vocabulary grounding:** Every distinctive term in Final Recommendation (`Mandatory Workstation Redesign`, `Routine Ergonomic Monitoring`, `SEAL-07`, `VALV-01`, `PUMP-02`, `ACTU-03`, `SENS-05`, `GEAR-04`, `HYDR-06`) appears verbatim in `LPA_Ergonomic_Safety_Standard_2027.pdf`.

---

## Fix

- **Where:** `solution` (`submission.md` answer blocks only; `prompt`: none; `input_files`: none)
- **Exact changes (micro-polish to make 100% of strong standard rivals sit inside every 2-dp band and tighten F1/F2 labels):**
  1. In Supplementary Question 2 and Step 2 Result (`GEAR-04`): widen lower band bound by `0.03` from `6.36 to 7.05` to `6.33 to 7.05` so continuous exact-day `JointExact_EOM` (`6.335 -> 6.34`) sits cleanly inside alongside monthly-interval `JointMonthlyInt_EOM` (`6.365`), while staying `1.53` above `WRONG_ZeroAttrition` (`4.80`).
  2. In Supplementary Question 2 and Step 2 Result (`SENS-05`): widen lower band bound by `0.06` from `4.87 to 5.40` to `4.81 to 5.40` so raw-shift natural cubic splines `cr(s, df=4/5)` (`4.81 / 4.85`) and exact-day `JointExact_EOM` (`4.869`) sit cleanly inside alongside `cr(log(1+s), df=5)` (`4.87`), while staying `0.75` above `WRONG_ZeroAttrition` (`4.06`).
  3. Optional polish in Supplementary Question 1 and Step 1 Result (`SENS-05`): widen lower band bound by `0.03` from `7.26 to 7.93` to `7.23 to 7.93` so the stacked `Log_LinF + InitZero2027` variant (`7.23`) sits inside while staying `0.59` above `WRONG_StaticGLM_Log` (`6.64`).
  4. In Step 1 step 3 and Step 2 step 3: change `"1.64 trailing 2026"` to `"1.64 trailing 2025"` and `"1.86 trailing 2025/2026"` to `"1.86 trailing 2025"` to accurately name the out-of-time prior-year rate benchmark evaluated on 2026.
