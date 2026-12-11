## Final Recommendation

Mandate **Levee Crest Reinforcement** (`LEVEE_REINFORCEMENT_REQUIRED`, inclusive `>= 320 cm` Projected 2027 Freshet Peak Flood Stage Index per `BCRBFA_Freshet_Levee_Standard_2027.pdf` Section 1.1) for four active British Columbia sub-basins: **`FRAS-LOW`** (386.12 cm), **`COLU-REV`** (354.05 cm), **`THOM-KAM`** (352.70 cm), and **`SKEE-TER`** (343.88 cm). Retain **`NECH-PRG`** (275.75 cm) and **`PEAC-FSJ`** (270.08 cm) on **Routine Surveillance** (`ROUTINE_SURVEILLANCE`, `< 320 cm`).

Three independent hydraulic adjustments separate the true statutory compliance schedule from standard hydrometric shortcuts: (1) historical storm gauge stages already embed endogenous emergency bypass drawdowns (`THOM-KAM` bypassed 41.90 m3/s on average), so naturalizing gauge stages via off-storm calibration tests before applying 2027 habitat bypass caps raises `THOM-KAM` `H1` to 192.53 cm (versus 119.89 cm on recorded-stage rating curves); (2) iterating the daily catchment storage recursion across `SKEE-TER`'s 6-day 2027 atmospheric river builds Day-6 storage to 189.18 mm and lifts `H2` to 157.14 cm (versus 78.04 cm holding Day-0 storage fixed); and (3) estimating the post-bankfull mobilized woody-debris bridge-pier interaction past the `100` m3/s floodplain plateau places high-debris `COLU-REV` `H3` at 174.45 cm (versus 114.12 cm under an additive-debris plateau curve) while keeping clean high-flow `NECH-PRG` at 83.07 cm.

### bcrbfa_2027_freshet_stage_model.xlsx

Linked seven-tab engineering hydrology workbook connecting independent models for naturalized storm-bypass stage (`H1`), dynamic 6-day catchment storage routing (`H2`), and overbank floodplain plus woody-debris pier backwater (`H3`) into the 2027 levee reinforcement decision table, stacked component chart, 42-variant sensitivity audit, and 2026 out-of-time falsification schedule.

### bcrbfa_2027_levee_mandates.json

Machine-readable six-basin 2027 flood-dispatch mandate register carrying each active sub-basin's `H1`, `H2`, `H3`, combined projected peak stage (`cm`), margin relative to `320 cm`, statutory classification, dispatch action, and component tolerance bands.

## Supplementary Questions

1. **Naturalized design-storm runoff surge net of approved 2027 bypass relief `H1` (cm) across all six active sub-basins (six-basin mean 120.17 cm, band 118.58 to 121.91):**
   a. FRAS-LOW (Fraser Lower Mainland Basin): 158.84 cm (band 155.57 to 161.95).
   b. COLU-REV (Columbia Revelstoke Trench Basin): 92.77 cm (band 90.15 to 95.71).
   c. THOM-KAM (Thompson Kamloops Interior Basin): 192.53 cm (band 189.15 to 195.59).
   d. SKEE-TER (Skeena Terrace Coastal Basin): 98.96 cm (band 96.28 to 102.26).
   e. NECH-PRG (Nechako Prince George Plateau Basin): 86.70 cm (band 84.00 to 89.71).
   f. PEAC-FSJ (Peace Fort Nelson Foothills Basin): 91.24 cm (band 87.93 to 94.84).

2. **Dynamic 6-day antecedent catchment storage peak stage `H2` (cm) across all six active sub-basins (six-basin mean 108.82 cm, band 107.21 to 112.11):**
   a. FRAS-LOW (Fraser Lower Mainland Basin): 125.92 cm (band 122.99 to 130.14).
   b. COLU-REV (Columbia Revelstoke Trench Basin): 86.83 cm (band 84.22 to 91.23).
   c. THOM-KAM (Thompson Kamloops Interior Basin): 80.36 cm (band 77.72 to 84.80).
   d. SKEE-TER (Skeena Terrace Coastal Basin): 157.14 cm (band 154.04 to 161.54).
   e. NECH-PRG (Nechako Prince George Plateau Basin): 105.98 cm (band 103.34 to 110.07).
   f. PEAC-FSJ (Peace Fort Nelson Foothills Basin): 96.68 cm (band 93.89 to 100.86).

3. **Overbank floodplain and woody-debris bridge-pier backwater stage `H3` (cm) across all six active sub-basins (six-basin mean 101.44 cm, band 99.85 to 103.03):**
   a. FRAS-LOW (Fraser Lower Mainland Basin): 101.36 cm (band 98.74 to 104.13).
   b. COLU-REV (Columbia Revelstoke Trench Basin): 174.45 cm (band 171.53 to 177.44).
   c. THOM-KAM (Thompson Kamloops Interior Basin): 79.80 cm (band 77.11 to 82.49).
   d. SKEE-TER (Skeena Terrace Coastal Basin): 87.78 cm (band 85.11 to 90.67).
   e. NECH-PRG (Nechako Prince George Plateau Basin): 83.07 cm (band 80.14 to 85.77).
   f. PEAC-FSJ (Peace Fort Nelson Foothills Basin): 82.17 cm (band 79.50 to 84.84).

## Step-by-Step

### Independent step 1: Naturalized design-storm runoff surge net of 2027 bypass relief (H1)

1. Load `basin_levee_roster_2027.xlsx` (`Basin_Roster_2027`) and `design_storm_bypass_plan_2027.xlsx` (`Design_Storm_Plan_2027`), filtering strictly on `status = ACTIVE_2027` to retain the 6 active BC sub-basins while excluding 2 roster and 2 design-plan `DRAFT_2026` rows per `BCRBFA_Freshet_Levee_Standard_2027.pdf` Section 1.1; exclude the three non-hydrometric administrative files (`bcrbfa_vehicle_fleet_review_2026.pdf`, `depot_fuel_invoices_2026.csv`, and `station_office_utilities_2026.xlsx`) per Section 1.2.
2. Load `daily_storm_gauge_bypass_2024_2026.csv` (6,700 raw rows) and `bypass_channel_rating_log_2024_2026.csv` (492 raw rows), drop 130 daily and 12 gate-test exact primary-ID replays to keep 6,570 daily records and 480 off-storm calibration releases, standardize mixed ISO and Canadian slash dates (1,454 daily and 102 test slash strings), and map pre-2025 legacy station codes (`BC-B1` to `BC-B6`) via `basin_code_crosswalk.csv`.
3. Calibrate bypass relief gain from the 480 off-storm gate tests (`gamma = 0.4200` cm per m3/s bypassed; confirmed by joint daily storm-bypass OLS at `0.4235`), reconstruct daily naturalized storm stage (`Y_nat = recorded_stage_cm + gamma * bypass_diversion_m3s`), and fit basin-specific unregulated storm rating slopes (`THOM-KAM` naturalized slope `0.5196` cm per m3/s versus attenuated recorded-stage slope `0.2379`). Evaluating at each basin's approved 2027 design inflow and permitted bypass cap (`H1_b = alpha_b + beta_b * Q_2027 - gamma * D_2027`) places `THOM-KAM` (`Q = 325.0`, `D = 25.0`) at `H1 = 192.53` cm (versus 119.89 cm under recorded-stage rating curves and 133.72 cm adjusting only mean historical bypass) and keeps high-allowance `PEAC-FSJ` (`D = 175.0`) at `H1 = 91.24` cm (versus 164.74 cm ignoring 2027 bypass relief).
4. Validate chronologically by training on 2024-2025 and scoring held-out 2026 `GATE_MAINTENANCE` storm days (`FRAS-LOW`, `NECH-PRG`) plus high-bypass days (`THOM-KAM`, `PEAC-FSJ`, 173 evaluation days): naturalized storm-bypass modeling achieves F1 RMSE 4.74 cm versus 15.36 cm recorded-stage rating, 14.07 cm mean-bypass adjustment, and 22.83 cm unregulated projection.

Result: Naturalized design-storm runoff surge `H1` is FRAS-LOW 158.84 cm (band 155.57 to 161.95); COLU-REV 92.77 cm (band 90.15 to 95.71); THOM-KAM 192.53 cm (band 189.15 to 195.59); SKEE-TER 98.96 cm (band 96.28 to 102.26); NECH-PRG 86.70 cm (band 84.00 to 89.71); PEAC-FSJ 91.24 cm (band 87.93 to 94.84) (six-basin mean 120.17 cm, band 118.58 to 121.91).

### Independent step 2: Dynamic 6-day antecedent catchment storage peak stage (H2)

1. Load `daily_catchment_storage_2024_2026.csv` (6,700 raw rows), drop 130 exact `storage_obs_id` replays to retain 6,570 unique daily basin observations (6,564 consecutive daily lag pairs after chronological sorting), standardize 1,413 slash dates, and map 2,190 pre-2025 legacy codes. Load `freshet_inflow_scenario_2027.xlsx` (`Freshet_Scenario_2027`), keeping the 6 `ACTIVE_2027` schedules while dropping 2 `DRAFT_2026` rows.
2. Estimate the coupled daily state-space system: first fit catchment storage evolution `S_t = rho * S_{t-1} + eta * I_t` (`rho = 0.8001`, `eta = 0.9204`), then fit detention stage `H2_t = mu2_b + kappa * S_t + phi * I_t` (`kappa = 0.5766`, `phi = 0.3525`).
3. Propagate each basin's Day-0 antecedent storage recursively through all 6 approved 2027 daily freshet inflows (`S_1` through `S_6`) and evaluate Day-6 detention stage `H2_b = mu2_b + kappa * S_6 + phi * I_6`: `SKEE-TER`'s sustained 6-day atmospheric river drives storage from `52.0` mm to `189.18` mm (`H2 = 157.14` cm versus 78.04 cm holding Day-0 storage fixed and 101.77 cm with a 1-day lag), while dry-antecedent `PEAC-FSJ` holds `H2 = 96.68` cm and steady-rain `NECH-PRG` drains to `H2 = 105.98` cm (versus 160.73 cm under zero-drainage cumulative storage).
4. Validate chronologically by training on 2024-2025 and forecasting Day-6 stage across held-out 2026 6-day wet freshet bursts (8 multi-day sequences): recursive storage routing achieves F2 RMSE 4.63 cm versus 62.65 cm fixed Day-0 storage, 47.28 cm static same-day inflow, 44.90 cm 1-day lag, and 85.60 cm zero-drainage accumulation.

Result: Dynamic 6-day catchment storage peak stage `H2` is FRAS-LOW 125.92 cm (band 122.99 to 130.14); COLU-REV 86.83 cm (band 84.22 to 91.23); THOM-KAM 80.36 cm (band 77.72 to 84.80); SKEE-TER 157.14 cm (band 154.04 to 161.54); NECH-PRG 105.98 cm (band 103.34 to 110.07); PEAC-FSJ 96.68 cm (band 93.89 to 100.86) (six-basin mean 108.82 cm, band 107.21 to 112.11).

### Independent step 3: Overbank floodplain and woody-debris bridge-pier backwater stage (H3)

1. Load `bridge_pier_backwater_log_2024_2026.csv` (9,750 raw rows), drop 150 exact `survey_event_id` replays to keep 9,600 hydraulic survey observations, standardize 2,068 slash dates, and map 3,139 pre-2025 legacy codes. Load `watershed_debris_outlook_2027.xlsx` (`Debris_Outlook_2027`), retaining the 6 `ACTIVE_2027` outlooks while dropping 2 `DRAFT_2026` drafts.
2. Inspect overbank fixed-flow slices above the `100` m3/s bankfull inflection (confirmed blindly by profile-knot search at `100.0` m3/s) and fit the compound-channel hydraulic model `H3 = mu3_b + c1 * min(F, 100) + c2 * max(0, F - 100) + theta3 * W * max(0, F - 100)`, recovering steep in-channel rise (`c1 = 0.4831` cm per m3/s), flat floodplain plateau (`c2 = 0.0391` cm per m3/s), and strong post-bankfull woody-debris pier backwater (`theta3 = 0.7793` cm per m3/s per debris unit).
3. Evaluate at each basin's active 2027 peak flow and watershed woody-debris index: burn-scar `COLU-REV` (`F = 178.0` m3/s, `W = 1.60`) reaches `H3 = 174.45` cm (versus 114.12 cm under additive debris and 101.74 cm under a plateau-only curve), while clean high-flow `NECH-PRG` (`F = 176.0` m3/s, `W = 0.10`) remains on the floodplain plateau at `H3 = 83.07` cm (versus 100.02 cm under linear overbank extrapolation and 171.91 cm under uniform high-debris loading).
4. Validate chronologically by training on 2024-2025 and scoring held-out 2026 overbank survey events (`F >= 120` m3/s, 703 events): compound bankfull plus overbank-debris modeling achieves F3 RMSE 4.21 cm versus 18.30 cm additive debris, 22.46 cm plateau-only, 18.42 cm linear flow, and 60.53 cm uniform max-debris.

Result: Overbank floodplain and woody-debris bridge-pier backwater stage `H3` is FRAS-LOW 101.36 cm (band 98.74 to 104.13); COLU-REV 174.45 cm (band 171.53 to 177.44); THOM-KAM 79.80 cm (band 77.11 to 82.49); SKEE-TER 87.78 cm (band 85.11 to 90.67); NECH-PRG 83.07 cm (band 80.14 to 85.77); PEAC-FSJ 82.17 cm (band 79.50 to 84.84) (six-basin mean 101.44 cm, band 99.85 to 103.03).

### Combine

Sum each active sub-basin's three mutually exclusive hydraulic stage components at full precision per `BCRBFA_Freshet_Levee_Standard_2027.pdf` Section 2 (`Total = H1 + H2 + H3`) and classify against the inclusive `320 cm` statutory line: FRAS-LOW 386.12 cm (+66.12 cm, LEVEE_REINFORCEMENT_REQUIRED); COLU-REV 354.05 cm (+34.05 cm, LEVEE_REINFORCEMENT_REQUIRED); THOM-KAM 352.70 cm (+32.70 cm, LEVEE_REINFORCEMENT_REQUIRED); SKEE-TER 343.88 cm (+23.88 cm, LEVEE_REINFORCEMENT_REQUIRED); NECH-PRG 275.75 cm (-44.25 cm, ROUTINE_SURVEILLANCE); PEAC-FSJ 270.08 cm (-49.92 cm, ROUTINE_SURVEILLANCE). Six-basin unweighted mean equals 330.43 cm (flagged four-basin mean 359.19 cm; routine two-basin mean 272.92 cm), with minimum clearance 23.88 cm (`SKEE-TER`). Across all 2,744 Cartesian combinations of the 14 Step 1, 14 Step 2, and 14 Step 3 blind estimators, 0 flip any basin's statutory classification (minimum Cartesian margin 22.93 cm).

## Alternative Answers / Paths

Valid routes:
- Step 1 two-stage off-storm gate calibration using intercept-free OLS, intercept-included OLS, median ratio, Huber-robust regression, and inflow-weighted WLS: place `THOM-KAM` at 192.24 to 192.55 cm and `PEAC-FSJ` at 90.89 to 91.56 cm, keeping all six classifications unchanged.
- Step 1 joint storm-bypass panel OLS, Huber-robust joint estimation, basin-specific bypass gains, and 2025-2026 sub-window naturalized fits: place `THOM-KAM` at 192.26 to 193.09 cm and `PEAC-FSJ` at 90.43 to 91.58 cm, keeping all six classifications unchanged.
- Step 2 coupled storage-recursion Huber-robust regression, storage-weighted WLS, ridge-regularized stage fits, and basin-specific recession dynamics: place `SKEE-TER` at 157.14 to 157.43 cm and `PEAC-FSJ` at 96.62 to 96.81 cm, keeping all six classifications unchanged.
- Step 2 reduced-form 12-day Koyck distributed-lag profile estimation, 2025-2026 sub-window routing, and leave-`SKEE-TER`-out shared catchment dynamics: place `SKEE-TER` at 156.87 to 159.04 cm and `PEAC-FSJ` at 96.52 to 98.36 cm, keeping all six classifications unchanged.
- Step 3 profile-estimated bankfull knot (`100.0` m3/s), Huber-robust and flow-weighted bankfull-hinge fits, and smooth softplus overbank transition models: place `COLU-REV` at 174.31 to 174.45 cm and `NECH-PRG` at 83.04 to 83.12 cm, keeping all six classifications unchanged.
- Step 3 strictly overbank-slice regression (`F >= 105` m3/s), additive-plus-interaction debris hinge, and 2025-2026 sub-window estimation: place `COLU-REV` at 174.27 to 174.56 cm and `NECH-PRG` at 83.00 to 83.11 cm, filing identical levee mandates across all 2,744 Cartesian combinations.

Tempting wrong approaches:
- Standard rigorous hydrology workflow using recorded-stage rating curves without bypass naturalization (Step 1), fixed Day-0 antecedent storage (Step 2), and floodplain plateau with additive debris (Step 3): wrongly clears `THOM-KAM` (263.31 cm), `SKEE-TER` (264.30 cm), and `COLU-REV` (265.17 cm), leaving only `FRAS-LOW` (320.18 cm) flagged, ruled out by composite 2026 out-of-time falsification F1-F3 (5.75 times versus 1.00 golden; `F1` 15.36 vs 4.74, `F2` 62.65 vs 4.63, `F3` 18.30 vs 4.21).
- Over-simplified uniform corrections ignoring approved 2027 bypass relief (Step 1), assuming zero catchment drainage `rho = 1` (Step 2), and applying uniform maximum watershed debris across every basin (Step 3): wrongly flag `PEAC-FSJ` (343.59 cm under Step 1 over-correction and 338.35 cm under Step 3 over-correction) and `NECH-PRG` (330.50 cm under Step 2 over-correction and 364.60 cm under Step 3 over-correction), ruled out by composite falsification F1-F3 (10.85 times versus 1.00 golden).
