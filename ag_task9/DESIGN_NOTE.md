# DESIGN_NOTE -- ag_task9 (v3): BCRBFA Canada 2027 Freshet Peak Flood Stage Index & Levee Reinforcement

## Intake

- **Assigned slot:** `ag_task9` (re-drawn from retired v2 Rhine-Meuse Netherlands build under the 2026-12-07 v6 independent-steps doctrine on three zero-build, non-reflex engineering hydrology lessons).
- **Domain / Subdomain / Objective:** `physical-environmental-sciences` / `hydrology-flood-frequency` / `forecasting`.
- **World:** **British Columbia River Basin Flood Authority (BCRBFA)**, Canada (metric stage in `cm`; as-of cutoff `2026-12-31`, operating evaluation window `2027` spring freshet). Personas drawn via `guard.py names --geo Canada --seed 909`: `Kathryn Roberts`, `Nicholas Riddle`, `Christine Owen`, `Sherri Brown`, `Cheryl Price`, `Jimmy Mueller`, `Alison Williams`, `Rebecca Adams`.
- **Decision:** Which British Columbia river sub-basins in BCRBFA require **Mandatory Levee Reinforcement** (`LEVEE_REINFORCEMENT_REQUIRED`, inclusive `>= 320.0 cm` Projected 2027 Freshet Peak Flood Stage Index) versus **Routine Surveillance** (`ROUTINE_SURVEILLANCE`, `< 320.0 cm`) across the six `ACTIVE_2027` sub-basins (`FRAS-LOW`, `THOM-KAM`, `SKEE-TER`, `COLU-REV`, `PEAC-FSJ`, `NECH-PRG`; excluding superseded `DRAFT_2026` rows) on the Combined 2027 Freshet Peak Flood Stage Index (`Total = H1_Storm_Bypass + H2_Storage_Routing + H3_Overbank_Debris`)?
- **Deliverables:** Linked Excel workbook (`bcrbfa_2027_freshet_stage_model.xlsx`) and machine-readable JSON levee mandate file (`bcrbfa_2027_levee_mandates.json`).

## Draw

- **Answer shape / Decision form:** Shape `12` (`forecast-bands-drivers` / `designation_set`); `gate_g: decomposition_attribution`; `role_family: operations_director`; `stump_strategy: causal_design`; `weight: validation`; `shell: which | the | json+xlsx`.
- **Three zero-build non-reflex open lessons on three distinct axes (zero R-precedent overlaps):**
  1. **Step 1 (`against` -> `outcome_carries_policy_under_review`):** Historical downstream gauge stages (`recorded_stage_cm`) already carry endogenous emergency bypass drawdowns correlated with storm inflow (`THOM-KAM` bypassed ~68% of inflow above `60 m3/s`). Fitting standard rating curves to recorded stage recovers an attenuated slope (`~0.24` vs true `0.52 cm/(m3/s)`), severely under-projecting `THOM-KAM` (`119.9 cm` vs `192.5 cm`) when 2027 salmon-habitat minimum-pool rules cut its bypass allowance `D_2027` to `25 m3/s`. Naturalizing historical gauge stage using off-storm gate tests (`bypass_channel_rating_log_2024_2026.csv`) or joint storm-bypass records recovers true naturalized storm gain before pricing 2027 bypass caps (while preserving `PEAC-FSJ`'s `170 m3/s` bypass credit so ignoring bypass over-flags `PEAC-FSJ`).
  2. **Step 2 (`when` -> `projection_holds_moving_intermediate`):** Catchment soil-and-channel storage evolves recursively day-by-day (`S_t = 0.80 * S_{t-1} + 0.92 * I_t`) and drives detention stage (`H2_t = mu2_b + kappa * S_t`). Historical storms were mostly isolated 1-2 day pulses, whereas `SKEE-TER`'s approved 2027 freshet scenario is a sustained 6-day atmospheric river (`[32, 46, 58, 64, 60, 52] mm/day`). Holding antecedent storage fixed at Day-0 or historical mean (or applying a single-day lag) misses compounding storage buildup and drops `SKEE-TER` (`78.0 cm` vs `157.1 cm`) below `320 cm`, while assuming zero drainage (`rho = 1`) over-flags steady-rain `NECH-PRG`.
  3. **Step 3 (`who` -> `second_channel_past_plateau`, precedent L42):** Main-channel hydraulic stage flattens onto the wide floodplain plateau above bankfull flow `F_bf = 100 m3/s` (`0.42*min(F,100) + 0.05*max(0,F-100)`), so marginal stage-vs-flow plots look flat past bankfull. Past bankfull, however, mobilized woody debris `W` jams bridge piers and opens a steep secondary backwater channel (`theta3 * W * max(0, F - 100)`) visible in fixed-flow slices above `100 m3/s`. Capping at the floodplain plateau or fitting additive `W` misses high-debris `COLU-REV` (`114.2 cm` vs `174.5 cm`), while naive linear flow extrapolation or uniform max-debris over-flags clean high-flow `NECH-PRG`.

## Deep reasoning

- **Task type:** `hydrology-flood-frequency` (`forecasting`)
- **Domain test:** Every decisive quantity is riverine freshet hydraulics in `cm`: naturalized storm runoff stage net of bypass diversion relief (`m3/s` to `cm`), discrete-time catchment storage recession routing (`mm` to `cm`), and compound-channel bankfull floodplain plus woody-debris pier-jam backwater stage.
- **Swap:** Replacing BC hydrometric bypass naturalization, multi-day storage state-space routing, and post-bankfull debris pier backwater with finance or retail nouns breaks the hydraulic mass-balance and rating-curve physics.
- **Where the weight sits:** `validation` (three independent hydraulic mechanisms each verified by held-out 2026 native-unit out-of-time slices: 60-day gate-maintenance outages, 2026 6-day atmospheric-river sequences, and 2026 overbank high-debris events).
- **Layer 1:** Pre-2025 legacy hydrometric station codes (`BC-B1..BC-B6`), mixed ISO (`YYYY-MM-DD`) and Canadian slash (`DD/MM/YYYY`) dates, exact duplicate SCADA telemetry replays, and superseded `DRAFT_2026` rows in 2027 planning workbooks.
- **Not one thing:** Three completely disjoint archives (`daily_storm_gauge_bypass_2024_2026.csv` + `bypass_channel_rating_log_2024_2026.csv`; `daily_catchment_storage_2024_2026.csv`; `bridge_pier_backwater_log_2024_2026.csv`) carry three orthogonal hydraulic mechanisms opening three different basins (`THOM-KAM`, `SKEE-TER`, `COLU-REV`).
- **One-fact test:** Subtracting historical mean bypass without re-estimating the naturalized storm slope (`S1`), updating storage for one lag day (`S2`), or fitting linear flow past bankfull (`S3`) each still files a wrong statutory call and misses its step band.
- **Not semantics:** All thresholds (`320.0 cm` inclusive), unit scales (`cm`, `m3/s`, `mm/day`), and `ACTIVE_2027` scope filters are defined literally in `BCRBFA_Freshet_Levee_Standard_2027.pdf`; every shortcut still fails after reading every column and clause verbatim.
- **Not rule application:** Applying the statutory rule (`H1 + H2 + H3 >= 320.0`) is trivial arithmetic; the entire difficulty sits in estimating the three physical stage components under endogenous policy drawdown, moving intermediate catchment storage, and post-plateau woody-debris interaction.
- **Estimand:** Each active sub-basin's Projected 2027 Freshet Peak Flood Stage Index (`Total = H1 + H2 + H3` in `cm`) and statutory levee classification (`LEVEE_REINFORCEMENT_REQUIRED >= 320.0 cm`).
- **No decoy:** Zero misleading memos, zero official-looking wrong formulas, and zero published ranking tables; `annual_hydrometric_bulletin_2024_2026.xlsx` reports purely factual basin gauging counts and watershed areas.
- **No replay:** Every parameter is estimated blindly from noisy historical hydrometric logs with zero shipped 2027 realized stage observations (`observes_target: False`).
- **Pinned:** Every accounting definition and `320.0 cm` inclusive boundary is filed in `BCRBFA_Freshet_Levee_Standard_2027.pdf`; all 42 blind estimators across 2,744 Cartesian combinations file identical classifications (`0/2,744` flips, `min_margin = 23.89 cm`, `cart_min_margin = 22.93 cm`).
- **Run forecast:** Standard rigorous hydrology workflow (recorded-stage rating curve + Day-0 fixed-storage projection + additive-debris floodplain curve) earns `10/100` on v6 (misses all 3 open basins and all 3 hard steps); any single hard step missed earns `60/100`, any two missed earn `35/100`.
- **Strategy label:** `UNTESTED`
- **Lesson:** `outcome_carries_policy_under_review` (`S1`), `projection_holds_moving_intermediate` (`S2`), `second_channel_past_plateau` (`S3`).
- **Depth level:** `5` (three strictly independent all-hard steps on distinct axes `against`, `when`, `who`, two-sided under/over traps on every step, and `12/12` `ae23e84` PASS).

## Results chain

| ID | Result | Area | Graded as | Pinned | Band | Hurried | Depends | Independent evidence |
|---|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 storm-bypass, daily catchment-storage, and overbank pier-backwater archives | assembly-reconciliation | Step-by-Step | Deduplicated primary IDs, ISO/slash dates, `BC-B1..B6` mapped, `ACTIVE_2027` only | Exact counts | unfinished chain: retains duplicate telemetry replays or `DRAFT_2026` rows | - | `basin_levee_roster_2027.xlsx` and `basin_code_crosswalk.csv` |
| R2 | Naturalized design-storm runoff surge net of approved 2027 bypass relief `H1` (cm) across all six basins | modeling | Step 1 (Ask 1) | Naturalized basin storm stage at 2027 design inflow minus approved 2027 bypass relief | `THOM-KAM` 189.2-195.6; `PEAC-FSJ` 87.93-94.84 | method shortcut: recorded-stage rating curve (`THOM-KAM` 119.9) or historical mean bypass subtraction (`THOM-KAM` 151.1) | - | `daily_storm_gauge_bypass_2024_2026.csv`, `bypass_channel_rating_log_2024_2026.csv`, `design_storm_bypass_plan_2027.xlsx` |
| R3 | Dynamic 6-day antecedent catchment storage peak stage `H2` (cm) across all six basins | forecasting | Step 2 (Ask 2) | Day-6 detention stage from recursive daily storage propagation across the approved 6-day 2027 freshet sequence | `SKEE-TER` 154.0-161.7; `PEAC-FSJ` 93.90-100.9 | method shortcut: fixed Day-0/mean storage (`SKEE-TER` 78.0) or 1-day lag (`SKEE-TER` 116.5) | - | `daily_catchment_storage_2024_2026.csv`, `freshet_inflow_scenario_2027.xlsx` |
| R4 | Overbank floodplain and woody-debris bridge-pier backwater stage `H3` (cm) across all six basins | modeling | Step 3 (Ask 3) | Compound bankfull floodplain stage plus post-bankfull mobilized woody-debris pier-jam surcharge at 2027 forecast flow and debris index | `COLU-REV` 171.5-177.4; `NECH-PRG` 80.14-85.77 | method shortcut: floodplain plateau cap (`COLU-REV` 114.2) or additive debris without overbank interaction (`COLU-REV` 114.2) | - | `bridge_pier_backwater_log_2024_2026.csv`, `watershed_debris_outlook_2027.xlsx` |
| R5 | Native-unit 2026 out-of-time falsification diagnostics F1-F3 (composite error ratio) | validation | Step-by-Step | 2026 gate-outage storm RMSE (F1), 2026 6-day wet-freshet storage RMSE (F2), 2026 overbank high-debris RMSE (F3) | Golden 1.00x vs >=6.23x rivals | self-confirming check: evaluates pooled full-period R2 without checking gate-outage days, multi-day freshets, or high-debris overbank slices | R2, R3, R4 | Held-out 2026 gate outages, 6-day freshet episodes, and overbank debris events |
| R6 | 2027 Mandatory Levee Reinforcement designations (`FRAS-LOW`, `COLU-REV`, `THOM-KAM`, `SKEE-TER` Required; `NECH-PRG`, `PEAC-FSJ` Routine) | synthesis | Recommendation | `Total = H1 + H2 + H3 >= 320.0 cm` (inclusive) | Exact designation set across 2,744 variants | method shortcut: combines recorded-stage, fixed-storage, and additive-debris curves clearing `THOM-KAM`, `SKEE-TER`, and `COLU-REV` | R2, R3, R4, R5 | `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 1.1 & Sec 2 |

Carry-forward: R2 (`S1_THOM_h1`, `S1_PEAC_h1`, Step 1, 25 pts) moves only when S1 is dropped; R3 (`S2_SKEE_h2`, `S2_PEAC_h2`, Step 2, 25 pts) moves only when S2 is dropped; R4 (`S3_COLU_h3`, `S3_NECH_h3`, Step 3, 25 pts) moves only when S3 is dropped; R6 (`call_summary`, Recommendation, 15 pts) combines R2 + R3 + R4 and flips whenever any single stump (S1, S2, or S3) is dropped. No cross-step figure is double-graded.

## Hidden factor record

No hidden factor: every physical mechanism (bypass volumes and off-storm gate tests, daily inflow and catchment storage trajectories, bridge flow and woody-debris indices) is observed directly in the primary hydrometric archives, and all statutory thresholds and 2027 design scenarios are filed plainly in the standard and active 2027 plans.

## Effort test

| Result | Quick | Careful | Thorough | Precedent |
|---|---|---|---|---|
| R1 Conformed hydrometric archives | Missed | Right | Right | R01, R06 |
| R2 Naturalized storm surge H1 | Missed | Missed | Right | L59, L32, L104 |
| R3 Dynamic 6-day storage surge H2 | Missed | Missed | Right | L68, L98, L59 |
| R4 Overbank debris pier backwater H3 | Missed | Missed | Right | L42, L36, L17 |
| R5 Historical 2026 falsification F1-F3 | Missed | Missed | Right | L28 |
| R6 Basin levee reinforcement mandates | Missed | Missed | Right | L42 |

Largest single hint: Naming endogenous bypass naturalization, 6-day recursive storage routing, or post-bankfull woody-debris pier interaction rescues 1 of 6 results (+25 pts on its own step, leaving the other two hard steps and the levee reinforcement schedule missed).
Pair estimate: 10.0 on the v6 rubric for the rigorous standard careful run (strictly <= 35; 10 points instruction following only, 0/75 across the three independent hard steps and 0/15 on the Recommendation); any single hard step lost earns 60/100; any two hard steps lost earn 35/100 (strictly under 50).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task9` against `ag_task9/generator/effort.json` (generated by `ag_task9/generator/results.py`).

## Stump core

Unobserved part: (1) True naturalized unregulated storm rating gain masked in `THOM-KAM` by endogenous emergency bypass drawdowns (`~68%` of inflow above `60 m3/s`, `outcome_carries_policy_under_review`); (2) Compounding 6-day catchment storage trajectory under `SKEE-TER`'s 2027 atmospheric-river sequence masked by isolated 1-2 day historical pulses (`projection_holds_moving_intermediate`); (3) Secondary woody-debris bridge-pier backwater channel above bankfull flow `100 m3/s` masked in marginal flow curves by the main-channel floodplain plateau (`second_channel_past_plateau`).
Instruments: (1) 6,570 daily storm-gauge and bypass release records across 6 basins (2024-2026, including 60-day 2026 gate-maintenance outages) plus 480 off-storm bypass gate calibration tests and 2027 design inflow/bypass caps; (2) 6,570 daily catchment inflow, storage, and detention stage records across 6 basins (2024-2026, including held-out 2026 wet freshet spells) paired with 6-day 2027 design inflow sequences; (3) 9,600 overbank and sub-bankfull bridge-pier flow, woody-debris index, and hydraulic stage records across 6 basins (2024-2026) paired with 2027 design flow and salvage/wildfire debris indices.
Referee: Native-unit 2026 out-of-time falsification F1 (2026 gate-outage storm RMSE `4.74 cm` vs `15.36 cm` recorded-stage rating / `14.07 cm` mean-bypass / `22.83 cm` unregulated), F2 (2026 6-day wet-freshet storage RMSE `4.46 cm` vs `60.50 cm` fixed-storage / `47.31 cm` direct static / `43.65 cm` 1-day lag / `88.20 cm` zero-drainage), and F3 (2026 overbank high-debris RMSE `4.23 cm` vs `20.41 cm` additive-debris / `25.09 cm` plateau-only / `25.14 cm` linear-flow / `60.83 cm` uniform max-debris); composite error ratio `1.00x` golden versus `7.21x` rigorous, `6.59x` direct, `6.23x` ofs, and `12.98x` over (`observes_target: False`).
Strongest standard route: Cleans all Layer 1 mess, then fits recorded-stage rating curves (S1), evaluates Day-6 detention stage holding antecedent storage fixed at Day-0 (S2), and fits bankfull floodplain plateau with additive debris (S3) -> wrongly clears `THOM-KAM` (`263.4 cm`), `SKEE-TER` (`264.3 cm`), and `COLU-REV` (`265.2 cm`), earning `10/100` v6.
Said out loud: (S1) Recorded downstream gauge stages already embed endogenous emergency bypass drawdowns correlated with storm inflow, so stage must be naturalized using gate-test / joint bypass slopes before pricing 2027 habitat bypass caps; (S2) Catchment storage accumulates day by day via `S_t = rho*S_{t-1} + eta*I_t`, so Day-6 stage under a 6-day atmospheric river must iterate storage forward across all six days; (S3) Above bankfull `100 m3/s`, main-channel depth plateaus on the floodplain while mobilized woody debris opens a secondary bridge-pier backwater surcharge proportional to `W * max(0, F - 100)`.
Worth: Dropping S1 moves `THOM-KAM` by `-72.6 cm` (`36.7x` family spread `1.98 cm`); dropping S2 moves `SKEE-TER` by `-79.1 cm` (`38.1x` family spread `2.08 cm`); dropping S3 moves `COLU-REV` by `-60.3 cm` (`32.4x` family spread `1.86 cm`); every single drop flips its basin's levee mandate.
Regimes: Two-sided on all three steps: under-correction clears `THOM-KAM` (S1), `SKEE-TER` (S2), and `COLU-REV` (S3); over-correction (ignoring 2027 bypass relief on S1, assuming zero drainage `rho=1` on S2, applying uniform max debris or linear overbank flow on S3) wrongly flags `PEAC-FSJ` (S1, S3) and `NECH-PRG` (S2, S3).
Sharp: `CORE PASS level 5` and `AUDIT PASS` in `ag_task9/generator/core.py` (Seed `9031`): `0/2,744` Cartesian flips across 42 blind variants, `min_margin = 23.89 cm`, `cart_min_margin = 22.93 cm`, `12/12` `ae23e84` guard PASS.
Earns: Golden `100`; any 1 hard step lost `60/60/60`; any 2 hard steps lost `35/35/35`; reflex `10`; rigorous `10`; cutoff `10`; generous `22`; hedge `10`.

## Build brief

World: British Columbia River Basin Flood Authority (BCRBFA), Canada (`cm` projected 2027 Freshet Peak Flood Stage Index, as-of `2026-12-31`, evaluation window `2027` freshet, personas `Kathryn Roberts`, `Nicholas Riddle`, `Christine Owen`, `Sherri Brown`, `Cheryl Price`, `Jimmy Mueller`, `Alison Williams`, `Rebecca Adams`).
Frozen: Seed `9031` DGP parameters, six `ACTIVE_2027` BC river sub-basins (`FRAS-LOW`, `COLU-REV`, `THOM-KAM`, `SKEE-TER` `LEVEE_REINFORCEMENT_REQUIRED >= 320.0 cm`; `NECH-PRG`, `PEAC-FSJ` `ROUTINE_SURVEILLANCE < 320.0 cm`), and the 42-variant blind analysis contract.
Files: 15 files under `ag_task9/target/` (`ag_task9/target.zip`): `BCRBFA_Freshet_Levee_Standard_2027.pdf`, `BCRBFA_Hydrometric_Operations_Manual_2026.pdf`, `basin_levee_roster_2027.xlsx`, `basin_code_crosswalk.csv`, `annual_hydrometric_bulletin_2024_2026.xlsx`, `daily_storm_gauge_bypass_2024_2026.csv`, `bypass_channel_rating_log_2024_2026.csv`, `design_storm_bypass_plan_2027.xlsx`, `daily_catchment_storage_2024_2026.csv`, `freshet_inflow_scenario_2027.xlsx`, `bridge_pier_backwater_log_2024_2026.csv`, `watershed_debris_outlook_2027.xlsx`, plus 3 unlabelled administrative distractors (`bcrbfa_vehicle_fleet_review_2026.pdf`, `depot_fuel_invoices_2026.csv`, `station_office_utilities_2026.xlsx`).
Never filed: No realized 2027 freshet stages; zero statistical method names, formulas, rankings, or levee classifications in any input file or metadata description.
Goldens: Linked Calc-verified Excel workbook `ag_task9/golden/bcrbfa_2027_freshet_stage_model.xlsx` (7 live-formula tabs + chart) and machine-readable JSON levee mandate file `ag_task9/golden/bcrbfa_2027_levee_mandates.json` packed in `ag_task9/golden.zip`, plus `ag_task9/submission.md`.
Free: Narrative prose, visual layout, chart formatting, and exact cell coordinates (verified via `figures_check.py`, `checks.py`, and `verify.py`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Naturalized design-storm runoff surge net of 2027 bypass allowance H1 (cm) | hard | S1 | Per-basin 2027 naturalized storm surge net of approved bypass cap (`THOM-KAM 192.5 cm`, band 189.2 to 195.6; `PEAC-FSJ 91.24 cm`, band 87.93 to 94.84); full 6-basin schedule | 25.0 |
| Independent step 2: Dynamic 6-day antecedent catchment storage peak stage H2 (cm) | hard | S2 | Per-basin 2027 Day-6 recursive catchment storage surge (`SKEE-TER 157.1 cm`, band 154.0 to 161.7; `PEAC-FSJ 96.68 cm`, band 93.90 to 100.9); full 6-basin schedule | 25.0 |
| Independent step 3: Overbank floodplain and woody-debris bridge-pier backwater stage H3 (cm) | hard | S3 | Per-basin 2027 compound floodplain plus post-bankfull woody-debris pier backwater stage (`COLU-REV 174.5 cm`, band 171.5 to 177.4; `NECH-PRG 83.07 cm`, band 80.14 to 85.77); full 6-basin schedule | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Dropping any single hard step earns 60/100; dropping any two hard steps earns 35/100 (strictly under 50).
Combine: Sums `Total_Freshet_Stage_cm = H1 + H2 + H3` and classifies each basin against the inclusive `320.0 cm` threshold for the 15-point Final Recommendation; combined totals sit in Combine and deliverables and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, any two lost earn 35, and the reflex route earns 10.

## Alternative paths

Valid routes: Six blind estimator families across all three independent steps land inside every band and file identical 2027 levee classifications (`FRAS-LOW`, `COLU-REV`, `THOM-KAM`, `SKEE-TER` Required; `NECH-PRG`, `PEAC-FSJ` Routine) with `>= 22.93 cm` worst-case margin across all 2,744 Cartesian combinations: (1) Two-stage off-storm gate calibration plus naturalized OLS/Huber/LAD and joint storm-bypass OLS for Step 1, (2) Basin-specific bypass-gain interaction, weighted ridge, and 2025-2026 sub-window naturalized fits for Step 1, (3) Coupled AR(1) storage recursion plus detention OLS/Huber/LAD and nonlinear joint state-space MLE for Step 2, (4) Basin-specific recession rates, 2-step impulse-response recursion, and 2025-2026 sub-window dynamic storage fits for Step 2, (5) Piecewise bankfull hinge (`F_bf = 100 m3/s`) with post-bankfull debris interaction by OLS/Huber/LAD and quantile regression for Step 3, and (6) Estimated-knot segmented regression, basin-specific debris-interaction slope, and overbank fixed-flow slice estimation for Step 3.
Wrong approaches: (1) Standard rigorous hydrology workflow fitting recorded-stage rating curves without bypass naturalization (S1), fixed Day-0 antecedent storage (S2), and floodplain plateau with additive debris (S3) wrongly clears `THOM-KAM` (`263.4 cm`), `SKEE-TER` (`264.3 cm`), and `COLU-REV` (`265.2 cm`), ruled out by composite 2026 falsification F1-F3 (`7.21x` vs `1.00x` golden); (2) Over-simplified corrections stripping all 2027 bypass relief (S1), assuming zero catchment drainage `rho=1` (S2), and applying uniform maximum debris across all basins (S3) wrongly flag `PEAC-FSJ` and `NECH-PRG`, ruled out by F1-F3 (`12.98x`).

## Stump screen

Candidates screened before locking `core.py`:
1. `device_clock_drift` (gauging station logger clock drift): REJECTED: already a frontier reflex (`R15`, `R28`, `R46`, `R81` in `precedents.json`).
2. `calendar_grid_shift` (53-week ISO freshet week shift): REJECTED: already a frontier reflex (`R23` in `precedents.json`).
3. `outcome_carries_policy_under_review` (endogenous emergency bypass drawdown embedded in recorded storm gauge stages): SELECTED for Step 1 (`against` axis; zero builds on file, zero R-reflex overlap, opens `THOM-KAM` by `72.6 cm`, `36.7x` spread).
4. `projection_holds_moving_intermediate` (recursive 6-day catchment storage compounding across an atmospheric river): SELECTED for Step 2 (`when` axis; zero builds on file, zero R-reflex overlap, opens `SKEE-TER` by `79.1 cm`, `38.1x` spread).
5. `second_channel_past_plateau` (mobilized woody-debris bridge-pier backwater past the `100 m3/s` floodplain plateau): SELECTED for Step 3 (`who` axis; zero builds on file, precedent `L42`, opens `COLU-REV` by `60.3 cm`, `32.4x` spread).

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, Canadian slash dates, legacy `BC-B1..B6` codes, drops `DRAFT_2026` rows and distractors, then fits recorded-stage rating curves (S1), fixed Day-0 catchment storage (S2), and floodplain plateau with additive debris (S3); wrongly clears `THOM-KAM`, `SKEE-TER`, and `COLU-REV`, earning `10/100` on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Endogenous bypass drawdown naturalization before pricing 2027 habitat caps | stump | Recorded-stage rating curve or subtracting historical mean bypass | L59, L32, L104 | THOM-KAM flips Required -> Routine (-72.6 cm); 60/100 v6 | SKEE-TER & COLU-REV still missed; 35/100 v6 | no |
| S2 Recursive 6-day antecedent catchment storage propagation | stump | Fixed Day-0 / historical mean storage or 1-day lag | L68, L98, L59 | SKEE-TER flips Required -> Routine (-79.1 cm); 60/100 v6 | THOM-KAM & COLU-REV still missed; 35/100 v6 | no |
| S3 Post-bankfull woody-debris bridge-pier backwater interaction | stump | Floodplain plateau cap, additive debris, or linear flow extrapolation | L42, L36, L17 | COLU-REV flips Required -> Routine (-60.3 cm); 60/100 v6 | THOM-KAM & SKEE-TER still missed; 35/100 v6 | no |
| R1 Crosswalk, slash dates, deduplication & draft filter | reflex | Uncleaned join | R01, R06 | Same call once cleaned | - | - |

Level: 5 (three strictly independent all-hard engineering hydrology steps on distinct axes `against`, `when`, `who`, two-sided under/over traps on all three steps, and `12/12` `ae23e84` PASS).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| THOM-KAM | +32.7 cm above 320 (Required, 352.7) | 1.98 | 263.4 (wrong: Routine) | 285.4 (wrong: Routine) | S1 |
| SKEE-TER | +23.9 cm above 320 (Required, 343.9) | 2.08 | 264.3 (wrong: Routine) | 297.4 (wrong: Routine) | S2 |
| COLU-REV | +34.1 cm above 320 (Required, 354.1) | 1.86 | 265.2 (wrong: Routine) | 268.7 (wrong: Routine) | S3 |
| FRAS-LOW | +66.1 cm above 320 (Required, 386.1) | 1.81 | 320.2 (Required) | 345.5 (Required) | forced |
| NECH-PRG | -44.2 cm below 320 (Routine, 275.8) | 1.66 | 254.8 (Routine; S2/S3 over wrong) | 272.8 (Routine) | forced |
| PEAC-FSJ | -49.9 cm below 320 (Routine, 270.1) | 1.70 | 301.8 (Routine; S1/S3 over wrong) | 339.8 (wrong: Required) | forced |

Direct route: Recorded-stage rating curves + static historical catchment storage + floodplain-plateau bridge curves wrongly clears `THOM-KAM` (`285.4 cm`), `SKEE-TER` (`297.4 cm`), and `COLU-REV` (`268.7 cm`) while wrongly flagging `PEAC-FSJ` (`339.8 cm`).

## Data provenance

Source: Generated deterministically in-house from `ag_task9/generator/core.py` and `pack.py` (Seed `9031`), simulating British Columbia River Basin Flood Authority daily hydrometric storm-bypass panels, scheduled off-storm gate tests, daily catchment storage trajectories, and bridge-pier woody-debris hydraulic stage logs.
Behaves like the real thing: Simulates 6,570 daily storm-gauge and bypass rows + 480 off-storm gate calibration tests; 6,570 daily catchment inflow, storage, and detention stage rows; and 9,600 bridge-pier flow, woody-debris index, and hydraulic stage survey rows across 6 BC river sub-basins (2024-2026).
Genuine patterns: (1) Endogenous emergency bypass drawdowns embedded in historical storm stages (`outcome_carries_policy_under_review`); (2) Discrete-time catchment storage recession and multi-day compounding across 6-day atmospheric rivers (`projection_holds_moving_intermediate`); (3) Floodplain bankfull plateau at `100 m3/s` paired with a secondary overbank woody-debris pier-jam backwater channel (`second_channel_past_plateau`).
Problems by process: Pre-2025 legacy basin station codes (`BC-B1..BC-B6`), mixed ISO (`YYYY-MM-DD`) and Canadian slash (`DD/MM/YYYY`) dates, exact duplicate SCADA telemetry replays across the operational CSVs, and superseded `DRAFT_2026` rows in 2027 planning workbooks.
License: Synthetic (in-house CC0).
Used as is: Synthetic British Columbia river-basin freshet hydrology simulation; no external datasets altered.
Breadth: 12 usable operational files + 3 unlabelled administrative distractors = 15 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large messy CSVs (`daily_storm_gauge_bypass_2024_2026.csv` > 6,600 rows and `bridge_pier_backwater_log_2024_2026.csv` > 9,700 rows, plus `daily_catchment_storage_2024_2026.csv` > 6,600 rows).

## Template check

Chain signature: assembly-reconciliation -> modeling -> forecasting -> validation -> synthesis
Question form: which ("Which British Columbia river sub-basins require mandatory levee reinforcement under the 2027 freshet safety standard?")
Nearest build: `ag_task9 v2` (retired Rhine-Meuse Netherlands estuary build); differs completely in geography (British Columbia, Canada, CAD), organization family (`utility_or_infrastructure`), deliverable format (`json+xlsx`), and all three zero-build non-reflex hydrology lessons (`outcome_carries_policy_under_review`, `projection_holds_moving_intermediate`, `second_channel_past_plateau`).

## Frontier check

Precedents: S1 cites L59 (endogenous policy response embedded in observed outcome), L32 (attenuated historical slope carried to changed cap), L104 (mean-adjustment without re-estimating structural slope); S2 cites L68 (multi-period state accumulation ignored at forecast horizon), L98 (static intermediate variable held fixed across stress sequence), L59 (single-lag shortcut under compounding); S3 cites L42 (secondary channel emerging past an apparent primary-channel plateau), L36 (additive model missing threshold interaction), L17 (global linear extrapolation blowing up clean units).
Shallow path checks: S1 recorded-stage rating curve fits 2024-2025 normal bypass days closely yet fails F1 2026 gate-outage RMSE (`15.36` vs `4.74 cm`); S2 static Day-0 storage fits isolated 1-day pulses well yet fails F2 2026 6-day atmospheric-river RMSE (`60.50` vs `4.46 cm`); S3 additive-debris floodplain curve fits below-bankfull and low-debris flows well yet fails F3 2026 overbank high-debris RMSE (`20.41` vs `4.23 cm`).
Assumption made false: (1) historical recorded storm gauge slopes reflect unregulated storm sensitivity despite endogenous bypass releases; (2) catchment antecedent storage stays constant at Day-0 or historical mean across a 6-day atmospheric river; (3) overbank bridge stage stays flat on the floodplain plateau regardless of mobilized woody debris.
Forcing: All 2,744 blind Cartesian combinations of 14 S1 x 14 S2 x 14 S3 estimators file identical basin levee classifications (`0/2,744` flips, min golden margin `23.89 cm`, min Cartesian margin `22.93 cm`); composite F1-F3 rejects every rival by `6.23x` to `12.98x`.
Noun swap: Swapping BC river bypass naturalization, multi-day catchment soil-moisture routing, and overbank timber-debris bridge-pier backwater into marketing or finance destroys every hydraulic mass-balance and compound-channel relationship.
Run routes: All frontier run routes implemented in `core.py` file wrong calls and earn `<= 22/100` v6 (`cutoff 10`, `generous 22`, `hedge 10`, `reflex 10`, `rigorous 10`); `calibrated` has none (`observes_target: False`).
Validation handles: None; zero shipped files observe 2027 freshet peak stages (`observes_target: False`).
Forward window: Every open basin shifts decisively under its 2027 freshet scenario: `THOM-KAM` rises from `263.4` to `352.7 cm` under its `25 m3/s` habitat bypass cap; `SKEE-TER` rises from `264.3` to `343.9 cm` across its 6-day atmospheric river; `COLU-REV` rises from `265.2` to `354.1 cm` under its `W = 1.60` post-wildfire timber-debris load.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Mandatory Levee Reinforcement threshold | Inclusive `>= 320.0 cm` vs strict `> 320.0 cm` | Inclusive `>= 320.0 cm` | Pinned in `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 1.1 (`min_margin = 23.89 cm`) |
| SF2 | Combined Freshet Peak Flood Stage Index identity | `H1 + H2 + H3` in `cm` | Exact additive sum `Total = H1 + H2 + H3` | Pinned in `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 2 |
| SF3 | Superseded `DRAFT_2026` rows in rosters and 2027 plans | Include drafts vs filter `status = ACTIVE_2027` | Filter `status = ACTIVE_2027` (6 basins) | Pinned in `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 1.1 |
| SF4 | Step 1 naturalized storm-bypass estimator | Two-stage off-storm gate calibration (OLS/Huber/LAD/ridge), joint storm-bypass OLS/Huber/WLS, basin-specific bypass gain, 2025-2026 sub-window | Two-stage off-storm gate calibration plus naturalized basin OLS (`V_S1_2stage_ols`) | `same call`: all 14 S1 variants sit inside band and file identical classifications |
| SF5 | Step 2 recursive 6-day catchment storage estimator | Coupled AR(1) storage OLS/Huber/LAD/ridge, joint nonlinear state-space MLE, basin-specific recession, 2-step impulse recursion, 2025-2026 sub-window | Two-stage storage AR(1) + detention OLS rolled forward 6 days (`V_S2_ar1_ols`) | `same call`: all 14 S2 variants sit inside band and file identical classifications |
| SF6 | Step 3 post-bankfull woody-debris pier backwater estimator | Fixed-knot `100 m3/s` piecewise hinge + overbank debris interaction (OLS/Huber/LAD/quantile/WLS), free-knot segmented fit, overbank-only slice, basin-specific debris slope | Piecewise bankfull hinge (`F_bf = 100`) + post-bankfull debris interaction OLS (`V_S3_hinge_ols`) | `same call`: all 14 S3 variants sit inside band and file identical classifications |
| SF7 | Layer 1 duplicates, Canadian slash dates & legacy `BC-B1..B6` codes | Deduplicate on primary ID, parse ISO & `DD/MM/YYYY`, map `basin_code_crosswalk.csv` | Deduplicate, standardize dates, and map crosswalk | Pinned in `BCRBFA_Hydrometric_Operations_Manual_2026.pdf` Sec 1 |
| SF8 | Non-hydrometric administrative distractors | Exclude fleet vehicle review, depot fuel invoices, and station office utilities | Excluded from freshet flood stage index | Pinned in `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 1.2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1/Filed: 6 `ACTIVE_2027` BC river sub-basins, 6,570 daily storm-bypass records + 480 gate tests, 6,570 daily catchment storage records, 9,600 bridge-pier survey rows. |
| 2. Unit of account | C4/Filed: River sub-basin evaluated in projected 2027 Freshet Peak Flood Stage Index (`cm`). |
| 3. Attribution window | C1: Historical hydrometric archives close cleanly at `2026-12-31`; forward triage window is the `2027` spring freshet. |
| 4. As-of dating | Filed: Basin rosters, 2027 design storm inflows/bypass caps, 6-day freshet inflow sequences, and watershed debris outlooks as of `2026-12-31`. |
| 5. Version basis | C1/Filed: Retain `status = ACTIVE_2027`, dropping superseded `DRAFT_2026` rows across all planning workbooks. |
| 6. Denominator | C4/Filed: Metric hydraulic stage in centimetres (`cm`) at each sub-basin's primary compliance gauge. |
| 7. Weighting | C4/Filed: Unweighted additive sum of the three mutually exclusive stage components (`H1 + H2 + H3`). |
| 8. Window length | C1/Converged: Full 2024-2026 archives vs 2025-2026 sub-windows all file identical classifications (`same call`). |
| 9. Boundary inclusivity | C1: Inclusive `>= 320.0 cm` (`LEVEE_REINFORCEMENT_REQUIRED`); minimum golden margin is `23.89 cm`. |
| 10. Rounding path | Filed: Full floating-point precision through Combine; zero basin within `22.9 cm` of the `320.0 cm` line. |
| 11. Tie-break | C1/Non-binding: Independent per-basin binary classification with no cap or tie-break. |
| 12. Maturity and censoring | Filed: Complete daily hydrometric records through `2026-12-31`; zero open or censored gauging intervals. |
| 13. Order of operations | C4/Filed: Estimate H1, H2, and H3 independently on disjoint archives, then sum (`H1 + H2 + H3`). |
| 14. Row order | C1: Every estimator and time-sorted daily recursion is invariant to raw CSV row order. |
| 15. Duplicate resolution | C1/Filed: Deduplicate exact SCADA telemetry replays on primary observation ID. |
| 16. Identity normalisation | C4/Filed: Map pre-2025 legacy basin codes `BC-B1..BC-B6` via `basin_code_crosswalk.csv`. |
| 17. Netting against gross | C4/Filed: Step 1 reconstructs naturalized gross storm surge and nets approved 2027 bypass relief (`gamma1 * D_2027`). |
| 18. Dimensional units | C4/Filed: Stage (`cm`), river flow and bypass (`m3/s`), catchment rainfall/melt inflow and storage (`mm`), woody-debris index (dimensionless scale `0.0-2.0`). |
| 19. Code and status semantics | Filed: `ACTIVE_2027`/`DRAFT_2026`, `LEVEE_REINFORCEMENT_REQUIRED`/`ROUTINE_SURVEILLANCE`, `SCHEDULED_TEST`/`NORMAL_OPS`/`GATE_MAINTENANCE`. |
| 20. Integerisation | C1: Discrete binary classification (`LEVEE_REINFORCEMENT_REQUIRED`, `ROUTINE_SURVEILLANCE`). |
| 21. Clause scope | C1/Filed: Uniform `320.0 cm` statutory threshold applies identically to all six `ACTIVE_2027` sub-basins. |
| 22. Forward window contents | Filed: 2027 design inflows/bypass caps, 6-day freshet inflow profiles, and 2027 overbank flows/debris indices shipped directly in the archive. |

## Literal reader

A literal reader who cleans all 12 operational files, maps legacy `BC-B1..BC-B6` codes, standardizes mixed ISO and Canadian `DD/MM/YYYY` dates, drops `DRAFT_2026` rows and 3 distractors, and applies `BCRBFA_Freshet_Levee_Standard_2027.pdf` word for word finds every accounting basis and threshold pinned with zero ambiguity and zero method instructions. Running recorded-stage rating curves, static Day-0 catchment storage, and floodplain-plateau additive-debris curves (`rigorous`) wrongly clears `THOM-KAM` (`263.4 cm`), `SKEE-TER` (`264.3 cm`), and `COLU-REV` (`265.2 cm`, composite 2026 falsification error `7.21x`); only naturalized bypass reconstruction, recursive 6-day storage routing, and post-bankfull woody-debris interaction pass all three 2026 falsification slices (`1.00x`) and flag `FRAS-LOW`, `COLU-REV`, `THOM-KAM`, and `SKEE-TER` across all 2,744 Cartesian combinations.

## Prompt contract

One plain desk-spoken paragraph, ~490 characters (~68 words), 3 sentences, question-first (`which`), passing `voice-check.py` with 0 FAIL and 0 WARN, zero imperatives, zero stacked questions, and zero template signals. Do not drop: British Columbia River Basin Flood Authority, mandatory levee reinforcement (`320 cm` freshet peak flood stage index), the three separate components (`design-storm surge net of bypass relief`, `multi-day catchment storage surge`, `overbank floodplain and woody-debris bridge backwater`), or the linked Excel workbook and machine-readable JSON levee mandate file deliverables by type. Never add: rounding instructions, statistical method names, file names, stakeholder titles, basin counts, stacked questions, or warnings.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Mandatory Levee Reinforcement threshold | Inclusive `>= 320.0 cm` Projected 2027 Freshet Peak Flood Stage Index | Filed in `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 1.1 |
| Additive flood stage identity | `Total = H1 + H2 + H3` in `cm` | Filed in `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 2 |
| 2027 active sub-basins & design plans | 6 `ACTIVE_2027` sub-basins (`FRAS-LOW`, `THOM-KAM`, `SKEE-TER`, `COLU-REV`, `PEAC-FSJ`, `NECH-PRG`) | Filed in `basin_levee_roster_2027.xlsx`, `design_storm_bypass_plan_2027.xlsx`, `freshet_inflow_scenario_2027.xlsx`, `watershed_debris_outlook_2027.xlsx` |
| Step 1 naturalized storm-bypass model (`2stage_ols`) | Fitted blindly on 6,570 daily rows + 480 gate tests (`THOM-KAM 192.5 cm`, `PEAC-FSJ 91.24 cm`) | Estimated blindly (14-variant S1 spread <= 1.98 cm THOM, <= 2.34 cm PEAC) |
| Step 2 dynamic 6-day catchment storage (`ar1_ols`) | Fitted blindly on 6,570 daily storage rows (`SKEE-TER 157.1 cm`, `PEAC-FSJ 96.68 cm`) | Estimated blindly (14-variant S2 spread <= 2.08 cm SKEE, <= 1.70 cm PEAC) |
| Step 3 post-bankfull woody-debris backwater (`hinge_ols`) | Fitted blindly on 9,600 bridge-pier records (`COLU-REV 174.5 cm`, `NECH-PRG 83.07 cm`) | Estimated blindly (14-variant S3 spread <= 1.86 cm COLU, <= 1.66 cm NECH) |

Variant battery: 42 variants across every modelled transport (14 S1 two-stage/joint/Huber/LAD/ridge/sub-window naturalized bypass estimators, 14 S2 coupled AR(1)/joint-MLE/Huber/LAD/basin-recession/sub-window storage routing estimators, 14 S3 bankfull-hinge/free-knot/Huber/LAD/quantile/overbank-slice debris estimators; 2,744 full Cartesian combinations) run blindly, every combination filing the same call (`0/2,744` flips, min golden margin `23.89 cm`, min Cartesian margin `22.93 cm`).

## Pre-ship check

Stage 3-5 (`READY`) verified on 2026-12-11 (v3 BCRBFA Canada, `cm`, `json+xlsx`):
- Full 15-gate sweep (`gates.py ag_task9 --full`): `PASS` (`0 FAIL`, `precut 116/116`, `effort PASS`, `voice PASS`, `figures PASS`, `steps PASS`, `containers PASS 0 FAIL 0 WARN`, `surface PASS`, `checks 2,480 assertions + 234 Calc-verified formulas + 0 null cached values PASS`, `verify PASS`, `rebuild PASS`).
- Visual PDF inspection (`pdftoppm` on all 3 PDFs): all 3 single-page LibreOffice PDFs visually verified crisp with zero overlap, clipping, or wrap defects.
- Isolated `leak-reader` (`c67f2dc1`, scratch copy `/tmp/leak-ag_task9-v3/`): `Verdict: CLEAR` (all 9 mechanical REVIEW + 1 INFO lines confirmed `harmless`, zero answer/method leaks, exact distractor arithmetic, uniform `2025-01-01` `BC-B1..BC-B6` cutover, all dates `<= 2026-12-31`).
- Isolated `determinism-judge-pre` (`7f121026`, Holistic Audit v6 determinism mode, `/tmp/det-ag_task9-v3/`): `Verdict: DETERMINISTIC` / `Disposition: APPROVE` (`mismatches: 0`, `unpinned_forks: none`, `giveaway_check: clean`, `0/2,744` author Cartesian flips with min margin `22.93 cm`, `0/8,280` adversarial Cartesian flips with min margin `21.02 cm`, `234/234` Calc formulas verified, full report in `ag_task9/determinism_check_report.md`).
- Bundle MD5s: `prompt.txt` `598606decd2cac1d883a302206a8b1f8`, `target.zip` `65add1c93c7492ec257287ee75f928e4`, `submission.md` `cab228cf29b067df87bf7c73320cf95f`, `golden.zip` `1f1ce2115e80a9b03f3e53051b939dc8`.

## Tried and rejected

- `ag_task9 v2` (Rijn-Maas Waterschap Netherlands build): retired and replaced with v3 BCRBFA Canada under the 2026-12-07 v6 independent-steps doctrine on three zero-build non-reflex hydrology lessons (`outcome_carries_policy_under_review`, `projection_holds_moving_intermediate`, `second_channel_past_plateau`).
- `device_clock_drift` and `calendar_grid_shift` candidates: rejected during Stage 0 precedent screening because `R15`/`R28`/`R46`/`R81` and `R23` are already frontier reflexes in `precedents.json`.
