# task6: 2027 Canadian rail-port intermodal terminal Wave-1 modernization sequence (Boreal Intermodal Freight Corp., Standard BIF-OPS-2027)

## Stump core

Frozen in `task6/generator/core.py` (`SEED = 61301`), exiting `0` at **`CORE PASS level 5  task6 architecture 13 (seed 61301)`**.

```text
Term   | S1_g  S1_tl S1_pl | S2_g  S2_cm S2_ad S2_pq | S3_g  S3_ow S3_pl | Tot_g  Tot_t  Wave1  MaxDev Mrg/D
VAN-01 |  25.4 125.0  37.8 | 134.8 137.6 138.8 136.4 | 203.8 243.9 210.2 |  137.0  140.0 wave2   5.32  15.83x
PRU-02 | 126.4  54.1  72.4 |  95.7  97.5  98.0  96.7 | 207.0 244.6 209.5 |  221.2  225.5 WAVE1   6.14   6.41x
CGY-03 |  54.8  95.4  55.9 | 123.5 231.3 207.4 205.2 | 207.2 250.3 211.1 |  162.2  163.9 wave2   3.78  15.61x
WPG-04 |  56.3  97.3  58.0 | 134.7 136.1 137.2 134.4 | 132.4 415.7 376.1 |  150.1  150.6 wave2  12.29   5.79x
TOR-05 |  63.2 100.8  59.8 | 284.8 143.0 148.8 165.6 | 207.4 238.9 208.3 |  243.2  235.9 WAVE1   3.75  16.37x
MTL-06 |  67.1 108.2  90.4 | 159.7 242.6 262.2 272.8 | 171.8 254.3 213.2 |  181.9  179.9 wave2   4.36   9.02x
HAL-07 |  61.8  98.5  57.2 | 134.1 134.1 135.1 133.3 | 427.8 215.5 183.1 |  229.1  224.2 WAVE1   3.75  12.57x
Golden Wave 1: ('HAL-07', 'PRU-02', 'TOR-05')  (truth=('HAL-07', 'PRU-02', 'TOR-05'), crew-weeks=108/110)
Cartesian 1,728 crosses: flips=0, worst_gap34=CAD 29.76k, min_mrg/dev=5.79x (WPG-04)

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| CGY-03 | 201.532 | 162.2 | 3.24 | 262.1 | 273.7 | 262.1 | forced |
| HAL-07 | 201.532 | 229.1 | 3.28 | 212.7 | 230 | 212.7 | S3 |
| MTL-06 | 201.532 | 181.9 | 4.02 | 280.9 | 277.9 | 280.9 | forced |
| PRU-02 | 201.532 | 221.2 | 5.81 | 159.1 | 185.9 | 159.1 | S1 |
| TOR-05 | 201.532 | 243.2 | 3.2 | 224.9 | 250.1 | 224.9 | S2 |
| VAN-01 | 201.532 | 137 | 4.16 | 247.9 | 266.6 | 247.9 | forced |
| WPG-04 | 201.532 | 150.1 | 7.78 | 262.5 | 280.9 | 262.5 | forced |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_MTL-06 | Step1 | 67.06 | 65.68 to 72.15 | moves | - | - | lost |
| S1_PRU-02 | Step1 | 126.4 | 118.7 to 134.9 | moves | - | - | lost |
| S1_VAN-01 | Step1 | 25.4 | 21.86 to 31.1 | moves | - | - | lost |
| S2_CGY-03 | Step2 | 123.5 | 122.2 to 124.9 | - | moves | - | lost |
| S2_MTL-06 | Step2 | 159.7 | 159.4 to 160.3 | - | moves | - | lost |
| S2_TOR-05 | Step2 | 284.8 | 284.5 to 285.4 | - | moves | - | lost |
| S3_HAL-07 | Step3 | 427.8 | 426.3 to 430.3 | - | - | moves | lost |
| S3_MTL-06 | Step3 | 171.8 | 162.2 to 174.5 | - | - | moves | lost |
| S3_WPG-04 | Step3 | 132.4 | 109.8 to 139.3 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 27 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task6 architecture 13 (seed 61301)
```

Unobserved part: Each terminal's 2027 annual operational exposure `E_g = 1.00*S1_g + 0.45*S2_g + 0.25*S3_g` (CAD k per 1,000 lifts) under three simultaneous 2027 operational regime shifts never directly tabulated in historical summaries: (1) moving `PRIORITY_LANE` enrollment from mid-stay activation to Day-0 gate-in (`S1`), (2) shifting terminal rail-window compression from balanced ~+3% history to diverging 2027 schedules (`TOR-05 +16%`, `CGY-03 -14%`, `MTL-06 +16%`) alongside new shipper mixes (`S2`), and (3) raising multi-window gate surcharges simultaneously and asymmetrically across `PEAK_DAY`, `EVENING`, and `OVERNIGHT` (`S3`).

Instruments:
- Step 1 (`import_container_dwell_2024_2026.csv` 42,000 spells + `priority_lane_activations_2024_2026.csv` mid-stay activation timestamps): raw `final_lane == PRIORITY_LANE` mean penalty suffers two-way immortal-time bias (reads `VAN-01` high at `125.0` vs true `25.4`, reads `PRU-02` low at `54.1` vs true `126.4`); raw `STANDARD` ignores the lane benefit entirely (inflates `MTL-06` to `179.3`).
- Step 2 (`yard_turnaround_events_2024_2026.csv` 42,000 events + `shipper_service_agreements_2024_2026.csv` 4,200 contract-year agreements): raw terminal means and 2027-mix reweighted historical class means ignore cross-grain `window_compression_pct` (reads `TOR-05` low at `143.0` vs true `284.8`, reads `CGY-03` high at `231.3` vs true `123.5`); pooled linear or class-pooled quadratic compression cancels opposite-signed `EXPRESS_REEFER` and `HEAVY_BULK` curves (`TOR-05` `148.8`/`165.6`, `CGY-03` `207.4`/`205.2`, `MTL-06` `262.2`/`272.8`).
- Step 3 (`terminal_gate_volumes_2024_2026.csv` 23,016 daily terminal-window rows + `gate_surcharge_tariffs_2024_2026.csv` effective-dated tariff schedule): staggered 2024 to 2025 single-window moves give own-price log-log regression mean `R^2 = 0.890` (`min t = 18.7`) while missing cross-window substitution and dual-turn complementarity (reads `WPG-04` high at `415.7` vs true `132.4`, reads `HAL-07` low at `215.5` vs true `427.8`).

Referee: Three-part chronological 2024-2025 -> 2026 observable falsification check (`observes_target: False`; zero validation handle on 2027 targets):
- `F1` (held-out 2026 Day-0 activated cohort mean penalty RMSE across 7 terminals, CAD k/1k): golden `6.26` vs rigorous T-learner `54.94` (8.8x), static IPW `66.28` (10.6x), direct final-lane `59.31` (9.5x), pooled TD `28.99` (4.6x), over-corrected no-prio `89.93` (14.4x).
- `F2` (held-out 2026 outer-tail compression agreements `|comp| >= 10%` mean rehandle hours RMSE): golden `4.76` vs rigorous class-mix `92.99` (19.5x), additive linear `91.34` (19.2x), pooled quadratic `90.79` (19.1x), direct terminal mean `93.37` (19.6x), over-corrected EXP-all `126.54` (26.6x).
- `F3` (held-out late-2026 lockstep simultaneous multi-window surcharge episodes total-TEU RMSE per 1,000 baseline lifts): golden `6.69` vs rigorous own-quad `104.77` (15.7x), direct own-price `106.29` (15.9x), pooled cross `101.92` (15.2x), over-corrected HAL-comp `213.01` (31.8x).
- Composite normalized ratio vs golden `1.00`: direct `14.99x`, rigorous `14.65x`, frontier_comb_b `15.22x`, one_fact_pooled `12.98x`, over_all `24.26x`. Calibrating directly on `F1` raw Day-0 compliers or `F3` collinear simultaneous episodes fails (`calibrated` earns `10/100`, wrong call `('CGY-03', 'MTL-06', 'PRU-02')`).

Strongest standard route:
- `PRU-02` (opened by `S1`): 5-covariate quadratic T-learner (G-computation on `final_lane == PRIORITY_LANE`, passive 2026 CV `R^2 = 0.282`) predicts `54.1` vs golden `126.4` (drops `PRU-02` out of Wave 1 to `159.1`), refuted by `F1` (`54.94` vs `6.26`) and `priority_lane_activations_2024_2026.csv`.
- `TOR-05` (opened by `S2`): 2027-mix reweighting of historical `terminal x shipper_class` means (`143.0`) or class-FE additive compression (`148.8`) vs golden `284.8` (drops `TOR-05` out of Wave 1 to `179.4`), refuted by `F2` (`92.99`/`91.34` vs `4.76`) and `shipper_service_agreements_2024_2026.csv`.
- `HAL-07` (opened by `S3`): quadratic-controlled single-window own-price log-log regression (`R^2 = 0.890`, `min t = 18.7`) predicts `215.5` vs golden `427.8` (drops `HAL-07` out of Wave 1 to `176.0`), refuted by `F3` (`104.77` vs `6.69`) and `gate_surcharge_tariffs_2024_2026.csv`.

Said out loud:
- `S1`: "Historical priority-lane activations occur mid-stay only on containers still in the yard, so static covariate-adjusted models conditioned on final lane suffer two-way immortal-time bias from early express clearances and early rail-cutoff misses when projecting Day-0 enrollment." Still leaves 4 dependent steps: join activation timestamps to spell dwell clocks, build per-terminal time-dependent competing-risks hazard models (`EXPRESS_CLEAR` vs `RAIL_CUTOFF_MISS` vs `EXTENDED_STORAGE`), estimate covariate-adjusted penalty severities, and integrate Day-0 survival curves (`ofs_pooled_td` shares the slope across terminals -> misses call and keeps `0%` of Step 1).
- `S2`: "Train-block crane rehandle overruns follow opposite-signed curved shipper-class responses to contract-year window compression stored in a separate agreement register whose historical terminal means sit tightly balanced near +3%." Still leaves 4 dependent steps: reconcile contract-year agreement keys across grain, separate `EXPRESS_REEFER`, `STANDARD_DOMESTIC`, and `HEAVY_BULK` nonlinear response surfaces per terminal, evaluate each class at `APPROVED_2027` compression controlling for ambient temperature and yard utilization, and combine under `APPROVED_2027` class shares (`ofs_pooled_quad_nocls` fits a class-pooled quadratic -> misses call and keeps `0%` of Step 2).
- `S3`: "Gate volume demand across daily windows carries terminal-specific cross-window substitution and dual-turn complementarity that single-window own-price elasticities miss under asymmetric simultaneous 2027 multi-window surcharge changes." Still leaves 4 dependent steps: expand effective-dated tariff schedules across 1,096 days x 3 windows, estimate per-terminal full `3 x 3` log-price elasticity matrices controlling for freight index, holidays, and seasonality, verify on late-2026 simultaneous episodes, and integrate baseline-to-2027 diverted TEU volume (`ofs_pooled_cross` shares cross-elasticity across terminals -> misses call and keeps `0%` of Step 3).

Worth:
- `S1` on `PRU-02`: worth `72.3k` (`12.5x` honest family spread `5.81k`; band `118.7 to 134.9`).
- `S2` on `TOR-05`: worth `63.8k` (`19.9x` honest family spread `3.20k`; band `284.5 to 285.4` hrs, 3% floor `276.3 to 293.3`).
- `S3` on `HAL-07`: worth `53.1k` (`16.2x` honest family spread `3.28k`; band `426.3 to 430.3` TEU, 3% floor `415.0 to 440.6`).

Regimes: Every mechanism spans all seven terminals (`R5`): mid-stay activation occurs in all 7 terminals (`VAN-01` & `PRU-02` opposite immortal-time directions, `MTL-06` high no-prio over-correction guard); opposite-signed curved `EXPRESS_REEFER`/`HEAVY_BULK` compression spans all 7 terminals (`TOR-05` +16% EXP, `CGY-03` -14% EXP, `MTL-06` +16% BULK guard); `3 x 3` cross-window elasticity spans all 7 terminals (`WPG-04` substitutes, `HAL-07` complements, `MTL-06` asymmetric guard).

Sharp:
- `S1`: (1) Real operational mechanism (mid-stay priority upgrades after discharge delays); (2) Fails even on perfectly clean data after reading `BIF-OPS-2027`; (3) Reassuring passive CV `R^2 = 0.282` & clean covariate balance lure static T-learner/IPW; (4) One-fact pooled TD fix keeps `0%` and flips call; (5) 12 time-dependent valid estimators (4h/6h/8h/12h discrete-time, cloglog, binary logit, cubic spline, AG-Cox, PWE-MLE, CCW-DR, quad-W, Huber) agree within `<= 5.81k`.
- `S2`: (1) Real operational mechanism (contract-year rail-window compression vs shipper cargo classes); (2) Fails on clean data even with exact 2027 shipper-mix reweighting; (3) Balanced historical compression ~+3% and flat annual terminal means (max span `7.97` hrs) lure mix-reweighting and additive linear fits; (4) One-fact class-pooled quadratic keeps `0%` and flips call; (5) 12 per-class curved estimators (quad/cubic/hinge/B-spline/quartic OLS, Huber, Ridge, agreement-grain quad/cubic, local-quad, WLS, 2025-26) agree within `<= 1.1` hrs.
- `S3`: (1) Real operational mechanism (drayage appointment window substitution vs dual-turn complementarity); (2) Fails on clean data under `L118` single-window own-price regression; (3) Staggered 2024 to 2025 moves give own-price `R^2 = 0.890`, `min t = 18.7`; (4) One-fact pooled cross-elasticity keeps `0%` and flips call; (5) 12 multivariate `3 x 3` estimators (OLS, SUR, Poisson/Gamma GLM, Huber, Ridge, first-diff, Slutsky-symmetric, vol-WLS, quarterly FE, quad controls, 2025-26) agree tightly.

Earns: Golden `100`; Step 1, Step 2, or Step 3 lost alone `60`; any two hard steps lost `35` (`<= 45`); any one stump fixed alone `35`; reflex route `10` (`<= 35`); rigorous standard route `10`, calibrated `10`, cutoff `10`, hedge `10`, generous `27` (all `<= 45`).

## Build brief

World: **Boreal Intermodal Freight Corp.** (Canada, CAD, `AS_OF = 2027-01-15`), operating seven Canadian regional rail-to-truck intermodal terminals west-to-east: `VAN-01` (Vancouver, BC, 35 crew-weeks), `PRU-02` (Prince Rupert, BC, 36), `CGY-03` (Calgary, AB, 34), `WPG-04` (Winnipeg, MB, 35), `TOR-05` (Toronto-Vaughan, ON, 38), `MTL-06` (Montreal, QC, 35), and `HAL-07` (Halifax, NS, 34). Standard `BIF-OPS-2027` defines the additive exposure formula `E_g = 1.00*S1_g + 0.45*S2_g + 0.25*S3_g` (CAD k per 1,000 lifts) and greedy descending unrounded Wave-1 sequencing under the 110 crew-week national engineering capacity cap (108 crew-weeks used by `TOR-05`, `HAL-07`, `PRU-02`).

Frozen: `task6/generator/core.py` (`SEED = 61301`, all `S1_PARAMS`, `S2_PARAMS`, `S3_PARAMS`, `CREW_WEEKS`, `WAVE1_CAP_WEEKS = 110`, `W1 = 1.00`, `W2 = 0.45`, `W3 = 0.25`, all 36 valid estimators, all 1,728 Cartesian crosses = 0 flips, and exact golden totals `TOR-05 243.2`, `HAL-07 229.1`, `PRU-02 221.2` Wave 1 vs `MTL-06 181.9`, `CGY-03 162.2`, `WPG-04 150.1`, `VAN-01 137.0` Wave 2). The build may not move any core parameter, estimator, or call.

Files: Twelve usable files across four formats (`.pdf`, `.docx`, `.xlsx`, `.csv`), zero data dictionaries/readmes/manifests:
1. `BIF_OPS_2027_Charter.pdf` (2-page governing standard via `officepdf.py`): pins seven-terminal scope, archive conformance (legacy Q1 2024 crosswalk, exact key dedup, `APPROVED_2027` vs `DRAFT_2026`), statutory weights (`1.00`, `0.45`, `0.25`), 110 crew-week greedy descending Wave-1 rule, three WHAT estimand definitions, chronological 2026 verification requirement, and JSON + Excel deliverables. Zero method hints.
2. `terminal_ops_review_minutes_dec2026.docx` (Board/ops review minutes via `postprocess.py`): routine Canadian rail-port agenda (winter crane de-icing, Port of Montreal chassis staging, ratification of `APPROVED_2027` on 10 Dec 2026, year-end archive freeze on 31 Dec 2026). Zero distractor mentions, zero method hints.
3. `terminal_code_crosswalk.csv` (7 rows): maps Q1 2024 legacy regional yard codes (`CA-BC-V1` .. `CA-NS-H7`) to canonical codes (`VAN-01` .. `HAL-07`) and provinces/corridors.
4. `terminal_operating_plan_2027.xlsx` (`APPROVED_2027` + superseded `DRAFT_2026` sheets via `postprocess.py`): per-terminal 2027 crew-weeks, rail-window compression pct, shipper-class target shares (`EXPRESS_REEFER`, `STANDARD_DOMESTIC`, `HEAVY_BULK`), baseline and 2027 approved gate surcharge tariffs (`PEAK_DAY`, `EVENING`, `OVERNIGHT`).
5. `import_container_dwell_2024_2026.csv` (42,000 clean rows + 312 exact duplicate ingestion rows = 42,312 raw rows; legacy Q1 2024 codes): container spell log with `spell_id`, `terminal_code`, `discharge_ts`, `exit_ts`, `dwell_hours`, `final_lane`, `exit_outcome`, `penalty_cad`, `customs_risk_score`, `vessel_delay_hrs`, `container_equipment`, `operating_season`.
6. `priority_lane_activations_2024_2026.csv` (~19,000 activation rows; separate TOS event log): `activation_id`, `spell_id`, `terminal_code`, `activated_ts`, `hours_since_discharge`, `activation_channel`.
7. `yard_turnaround_events_2024_2026.csv` (42,000 clean rows + 286 exact duplicates = 42,286 raw rows; legacy Q1 2024 codes): `turnaround_id`, `agreement_id`, `terminal_code`, `event_date`, `shipper_class`, `air_celsius`, `yard_util_pct`, `rehandle_overrun_hrs_per_1k`.
8. `shipper_service_agreements_2024_2026.csv` (4,200 contract-year agreement rows): `agreement_id`, `terminal_code`, `contract_year`, `shipper_class`, `window_compression_pct`, `contract_tier`.
9. `terminal_gate_volumes_2024_2026.csv` (23,016 clean rows + 194 exact duplicates = 23,210 raw rows; long format 1,096 days x 3 windows x 7 terminals; NO fee column): `gate_obs_id`, `terminal_code`, `obs_date`, `gate_window`, `teu_volume`, `rail_freight_index`, `holiday_status`.
10. `gate_surcharge_tariffs_2024_2026.csv` (~1,500 effective-dated tariff step rows): `tariff_schedule_id`, `terminal_code`, `gate_window`, `effective_from`, `effective_to`, `surcharge_cad_per_teu`, `tariff_notice_ref`.
11. `cn_cpkc_locomotive_diesel_index_2024_2026.csv` (unlabelled distractor 1, monthly regional locomotive fuel indices).
12. `provincial_drayage_bridge_tolls_2024_2026.csv` (unlabelled distractor 2, quarterly Canadian port-access bridge/corridor toll tables).
13. `terminal_winter_snow_removal_ledger_2024_2026.xlsx` (unlabelled distractor 3, seasonal yard snow-clearing contractor invoices via `postprocess.py`).

Never filed: Never use words like immortal-time, competing risks, Cox, Clone-Censor-Weight, quadratic, opposite-signed, curvature, cross-price, elasticity matrix, substitution, complementarity, synthetic, planted, decoy, or any golden number in `target/` or `prompt.txt`.

Goldens:
- `boreal_2027_wave1_schedule.json`: Wave-1/Wave-2 schedule, 110 crew-week utilization (`108/110`), all 7 terminal S1/S2/S3 point estimates, bands, statutory component exposures, unrounded totals, and chronological 2026 verification summary (100% from `figures.json`).
- `boreal_2027_terminal_risk_model.xlsx` (formula-driven via `postprocess.py`, 0 LibreOffice Calc errors): `00 Wave-1 Decision` (single-sentence call at top + linked formula table), `01 Exposure Schedule` (live `=1.0*S1+0.45*S2+0.25*S3` formulas + greedy crew-week cumulative cap), `02 Step 1 Dwell Hazard`, `03 Step 2 Crane Rehandles`, `04 Step 3 Gate Cross-Price`, `05 2026 Verification`, `06 Rival & Shortcut Routes`, `07 Archive Reconciliation`.

Free: Texture details (corridor names, realistic Canadian port weather/winter agenda items, non-constant ID increments, distinct file timestamps before `2027-01-15`), formatting styles, and chart palette in the golden workbook.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Expected 2027 Day-0 PRIORITY_LANE residual demurrage and rail-cutoff penalty | hard | S1 | `VAN-01` 25.40 (21.86 to 31.10), `PRU-02` 126.40 (118.70 to 134.90), `MTL-06` 67.06 (65.68 to 72.15) CAD k per 1,000 lifts (plus neutral terminals) | 25.0 |
| Independent step 2: Expected 2027 yard crane rehandle-overrun hours under approved window compression and shipper mix | hard | S2 | `CGY-03` 123.50 (119.80 to 127.20), `TOR-05` 284.80 (276.26 to 293.34), `MTL-06` 159.70 (154.91 to 164.49) hrs per 1,000 lifts (plus neutral terminals) | 25.0 |
| Independent step 3: Expected 2027 diverted gate TEU volume under approved simultaneous multi-window gate surcharges | hard | S3 | `WPG-04` 132.40 (109.80 to 139.30), `HAL-07` 427.80 (414.97 to 440.63), `MTL-06` 171.80 (162.20 to 176.95) diverted TEU per 1,000 lifts (plus neutral terminals) | 25.0 |

Pair test: Verified in `core.py` (exact 0-cross-talk arithmetic across all 3 steps): losing `S1` moves only Step 1 figures (`PRU-02` 126.4 -> 54.1, `VAN-01` 25.4 -> 125.0; call flips to `HAL-07, TOR-05, VAN-01`); losing `S2` moves only Step 2 figures (`TOR-05` 284.8 -> 143.0, `CGY-03` 123.5 -> 231.3; call flips to `HAL-07, MTL-06, PRU-02`); losing `S3` moves only Step 3 figures (`HAL-07` 427.8 -> 215.5, `WPG-04` 132.4 -> 415.7; call flips to `PRU-02, TOR-05, WPG-04`). Losing any pair (`S1+S2`, `S1+S3`, `S2+S3`) drops the v6 score to `35/100` with a distinct wrong Wave-1 set.

Combine: Ungraded synthesis `E_g = 1.00*S1_g + 0.45*S2_g + 0.25*S3_g` ranked strictly descending under the 110 crew-week cap -> Wave 1: `TOR-05` (`243.2`, 38 wks), `HAL-07` (`229.1`, 34 wks), `PRU-02` (`221.2`, 36 wks) = 108 crew-weeks; Wave 2: `MTL-06` (`181.9`), `CGY-03` (`162.2`), `WPG-04` (`150.1`), `VAN-01` (`137.0`). No Combine figure is graded.

Points shape: Recommendation `15`, Step 1 `25.0`, Step 2 `25.0`, Step 3 `25.0` (total steps `75.0`), instruction following `10`, largest single item `8.3` (under `20`). One hard step lost earns `60`; any two hard steps lost earn `35`; reflex route earns `10`.

## Alternative paths

Valid routes:
1. Step 1 Andersen-Gill time-dependent competing-risks Cox PH (`ag_cox_td`): `VAN-01 28.4`, `PRU-02 124.2`, `MTL-06 69.5` CAD k/1k -> keeps exact Wave-1 call `TOR-05, HAL-07, PRU-02`.
2. Step 1 continuous-time piecewise-exponential cause-specific MLE (`pwe_td_mle`): `VAN-01 25.8`, `PRU-02 126.1`, `MTL-06 67.3` CAD k/1k -> keeps exact Wave-1 call.
3. Step 1 doubly-robust Clone-Censor-Weight target-trial estimator (`ccw_dr`): `VAN-01 28.1`, `PRU-02 121.0`, `MTL-06 69.0` CAD k/1k -> keeps exact Wave-1 call.
4. Step 2 per-class cubic B-spline / agreement-grain regression (`cls_bspline_ols`, `cls_quad_agr`): `CGY-03 124.4/123.5`, `TOR-05 284.7/284.9`, `MTL-06 160.1/159.6` hrs/1k -> keeps exact Wave-1 call.
5. Step 3 multivariate Poisson/Gamma GLM (`poisson_glm_3p`, `gamma_glm_3p`) and Slutsky-symmetric `3 x 3` log-log (`sym_cross_3p`): `WPG-04 132.4/132.4/131.9`, `HAL-07 427.8/427.8/427.5`, `MTL-06 171.8/171.8/171.5` TEU/1k -> keeps exact Wave-1 call.
6. Step 3 12-quarter fixed-effects `3 x 3` log-log system (`quarterly_fe_3p`) and first-differenced `3 x 3` log-log (`first_diff_3p`): all keep exact Wave-1 call across all 1,728 Cartesian crosses (`0` flips, `worst_gap34 = CAD 29.76k`).

Wrong approaches:
1. Static covariate-adjusted final-lane T-learner / IPW on Step 1 (`VAN-01 125.0`, `PRU-02 54.1`, `MTL-06 108.2` -> flips Wave 1 to `HAL-07, TOR-05, VAN-01`): ruled out by `BIF-OPS-2027` Clause 2.1 (Day-0 gate-in enrollment estimand), `priority_lane_activations_2024_2026.csv` mid-stay timestamps, and 2026 `F1` RMSE (`54.94` vs `6.26`).
2. Historical shipper-class mix reweighting or class-pooled quadratic compression on Step 2 (`TOR-05 143.0/165.6`, `CGY-03 231.3/205.2`, `MTL-06 242.6/272.8` -> flips Wave 1 to `HAL-07, MTL-06, PRU-02`): ruled out by `BIF-OPS-2027` Clause 2.2 (evaluated at `APPROVED_2027` compression & mix), `shipper_service_agreements_2024_2026.csv` opposite-signed class curves, and 2026 `F2` RMSE (`92.99`/`90.79` vs `4.76`).
3. Single-window own-price log-log regression or pooled cross-elasticity on Step 3 (`WPG-04 415.7/376.1`, `HAL-07 215.5/183.1` -> flips Wave 1 to `PRU-02, TOR-05, WPG-04`): ruled out by `BIF-OPS-2027` Clause 2.3 (simultaneous multi-window 2027 surcharge schedule) and late-2026 simultaneous episode `F3` RMSE (`104.77`/`101.92` vs `6.69`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Clean 2024 to 2026 conformed archive counts (42,000 dwell spells, 42,000 crane turnarounds, 23,016 gate-window rows, `APPROVED_2027` schedule) | assembly-reconciliation | `BIF_OPS_2027_Charter.pdf` Clause 1.2 + `terminal_code_crosswalk.csv` | Exact counts | narrow look: leaves duplicate ingestion rows or reads `DRAFT_2026` | - | Instruction following |
| R2 | Expected 2027 Day-0 `PRIORITY_LANE` demurrage and rail-cutoff penalty (CAD k / 1,000 lifts) across all 7 terminals (`VAN-01` 25.40, `PRU-02` 126.40, `MTL-06` 67.06) | causal-reasoning | `BIF_OPS_2027_Charter.pdf` Clause 2.1 + `import_container_dwell_2024_2026.csv` + `priority_lane_activations_2024_2026.csv` | `VAN-01` 21.86 to 31.10; `PRU-02` 118.70 to 134.90; `MTL-06` 65.68 to 72.15 | method shortcut: fits static covariate-adjusted final-lane T-learner/IPW ignoring mid-stay activation timing (`VAN-01` 125.0, `PRU-02` 54.1) | R1 | Step 1 result |
| R3 | Expected 2027 yard crane rehandle-overrun hours per 1,000 lifts (`CGY-03` 123.50, `TOR-05` 284.80, `MTL-06` 159.70) | modeling | `BIF_OPS_2027_Charter.pdf` Clause 2.2 + `yard_turnaround_events_2024_2026.csv` + `shipper_service_agreements_2024_2026.csv` | `CGY-03` 119.80 to 127.20; `TOR-05` 276.26 to 293.34; `MTL-06` 154.91 to 164.49 | self-confirming check: reweights historical shipper-class means or fits pooled linear/quadratic compression after seeing balanced historical terminal means (`TOR-05` 143.0/165.6, `CGY-03` 231.3/205.2) | R1 | Step 2 result |
| R4 | Expected 2027 diverted gate TEU volume per 1,000 baseline lifts (`WPG-04` 132.40, `HAL-07` 427.80, `MTL-06` 171.80) | decomposition-attribution | `BIF_OPS_2027_Charter.pdf` Clause 2.3 + `terminal_gate_volumes_2024_2026.csv` + `gate_surcharge_tariffs_2024_2026.csv` | `WPG-04` 109.80 to 139.30; `HAL-07` 414.97 to 440.63; `MTL-06` 162.20 to 176.95 | method shortcut: extrapolates simultaneous 2027 multi-window hikes from single-window own-price log-log regressions (`WPG-04` 415.7, `HAL-07` 215.5) | R1 | Step 3 result |
| R5 | Chronological 2024-2025 -> 2026 observable falsification RMSEs (`F1` 6.26, `F2` 4.76, `F3` 6.69 vs rivals 12.98x to 24.26x) | validation | `BIF_OPS_2027_Charter.pdf` Clause 3.1 + observable 2026 records | Golden beats every rival >= 4.5x on each axis | dismissed own evidence: scores only passive full-sample CV (`R^2 = 0.282` / `0.890`) rather than regime-shifted 2026 slices | R2, R3, R4 | Instruction following |
| R6 | 2027 Wave-1 modernization sequence under 110 crew-week cap (`TOR-05`, `HAL-07`, `PRU-02`, 108/110 crew-weeks) | synthesis | `BIF_OPS_2027_Charter.pdf` Clause 1.3 | Exact 3-terminal set (`0/1,728` Cartesian flips) | unfinished chain: combines biased single-step projections into wrong Wave-1 set (`CGY-03`, `MTL-06`, `WPG-04`) | R2, R3, R4 | Final Recommendation |

Carry-forward: Step 1 owns `R2` (`S1` moves `VAN-01`, `PRU-02`, `MTL-06`); Step 2 owns `R3` (`S2` moves `CGY-03`, `TOR-05`, `MTL-06`); Step 3 owns `R4` (`S3` moves `WPG-04`, `HAL-07`, `MTL-06`); `R6` (Final Recommendation call only, never Combine totals) combines all three steps independently.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Archive conformance and APPROVED_2027 selection | Missed | Right | Right |
| R2 Step 1 Day-0 PRIORITY_LANE competing-risks penalty | Missed | Missed | Right |
| R3 Step 2 shipper-class curved compression crane rehandles | Missed | Missed | Right |
| R4 Step 3 3x3 cross-price multi-window gate TEU diversion | Missed | Missed | Right |
| R5 Chronological 2026 falsification suite (F1, F2, F3) | Missed | Missed | Right |
| R6 2027 Wave-1 modernization sequence (110 crew-week cap) | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one step's mechanism without per-terminal/per-class modeling rescues 0 of 6 results (fixing one full step completely rescues at most 1 of 3 graded steps, 25 points, still missing the call and landing at 35/100); rescues 1 of 6 results
Pair estimate: 10/100 (reflex/rigorous) to 35/100 (one full hard step solved, two missed), well below 45

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Statutory exposure weighting | Equal sum vs Charter weights (`1.00`, `0.45`, `0.25`) | `1.00*S1 + 0.45*S2 + 0.25*S3` (CAD k/1k lifts) | `BIF_OPS_2027_Charter.pdf` Clause 1.3 |
| SF2 | Wave-1 sequencing & cap rule | Fractional allocation vs integer knapsack vs greedy descending unrounded under 110 crew-week cap | Strictly descending unrounded `E_g` under 110 crew-week cap (every 3 terminals sum 103-109 <= 110, every 4 >= 138 > 110 -> identical to top 3) | `BIF_OPS_2027_Charter.pdf` Clause 1.3 + `same call` |
| SF3 | 2027 operating plan tab | `DRAFT_2026` vs `APPROVED_2027` | `APPROVED_2027` in `terminal_operating_plan_2027.xlsx` | `BIF_OPS_2027_Charter.pdf` Clause 1.2 |
| SF4 | Step 1 estimand (Day-0 vs final-lane observed) | Static final-lane mean/T-learner vs Day-0 gate-in continuous `PRIORITY_LANE` counterfactual | Day-0 gate-in `PRIORITY_LANE` expected penalty over 72h competing-risks horizon | `BIF_OPS_2027_Charter.pdf` Clause 2.1 + 2026 `F1` (`6.26` vs `54.94`) |
| SF5 | Step 1 time-dependent estimator family | 4h/6h/8h/12h discrete-time multinomial, cloglog, binary logit, cubic spline, AG-Cox, PWE-MLE, CCW-DR, quad-W, Huber | 12-variant battery (`dt_logit_4h` primary) | `same call` (all 12 converge inside band, `0/1,728` flips) |
| SF6 | Step 2 estimand (mix-reweighted vs compression-adjusted) | Historical class mix reweighting / additive linear vs per-class curved response at `APPROVED_2027` compression | Per-terminal per-class curved response evaluated at `APPROVED_2027` `window_compression_pct` and shipper mix | `BIF_OPS_2027_Charter.pdf` Clause 2.2 + 2026 `F2` (`4.76` vs `92.99`) |
| SF7 | Step 2 curved estimator family | Quad, cubic, hinge, B-spline, quartic OLS, Huber, Ridge, agreement-grain quad/cubic, local-quad, WLS, 2025-26 | 12-variant battery (`cls_quad_ols` primary) | `same call` (all 12 within `<= 1.1` hrs, `0/1,728` flips) |
| SF8 | Step 3 estimand (own-price vs simultaneous multi-window) | Single-window own-price vs full `3 x 3` cross-window simultaneous surcharge response | Full per-terminal `3 x 3` cross-price system applied to simultaneous `APPROVED_2027` 3-window tariff vector | `BIF_OPS_2027_Charter.pdf` Clause 2.3 + 2026 `F3` (`6.69` vs `104.77`) |
| SF9 | Step 3 `3 x 3` estimator family | Log-log OLS, SUR, Poisson/Gamma GLM, Huber, Ridge, first-diff, Slutsky-symmetric, vol-WLS, quarterly FE, quad controls, 2025-26 | 12-variant battery (`mv_log_ols` primary) | `same call` (all 12 converge inside band, `0/1,728` flips) |
| SF10 | Archive hygiene (crosswalk & duplicates) | Raw exports vs legacy Q1 2024 crosswalk + exact primary-key dedup | Mapped legacy codes via `terminal_code_crosswalk.csv`, exact primary-key dedup once | `BIF_OPS_2027_Charter.pdf` Clause 1.2 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Wave-1 national capacity cap | 110 crew-weeks | `BIF_OPS_2027_Charter.pdf` Clause 1.3 and `terminal_operating_plan_2027.xlsx` (`APPROVED_2027`) |
| Per-terminal crew-week requirements | 34 to 38 crew-weeks (VAN 35, PRU 36, CGY 34, WPG 35, TOR 38, MTL 35, HAL 34) | `terminal_operating_plan_2027.xlsx` (`APPROVED_2027`) |
| Statutory S1 weight | 1.00 CAD k per CAD k penalty / 1,000 lifts | `BIF_OPS_2027_Charter.pdf` Clause 1.3 |
| Statutory S2 weight | 0.45 CAD k per crane rehandle hour (CAD 450/hr) | `BIF_OPS_2027_Charter.pdf` Clause 1.3 |
| Statutory S3 weight | 0.25 CAD k per diverted TEU (CAD 250/TEU) | `BIF_OPS_2027_Charter.pdf` Clause 1.3 |
| Extended storage horizon cutoff | 72.0 dwell hours | `BIF_OPS_2027_Charter.pdf` Clause 2.1 and `import_container_dwell_2024_2026.csv` |
| 2027 rail-window compression & shipper-class targets | Per-terminal values in `APPROVED_2027` (`TOR-05 +16%`, `CGY-03 -14%`, `MTL-06 +16%`) | `terminal_operating_plan_2027.xlsx` (`APPROVED_2027`) |
| 2027 baseline and approved 3-window gate surcharges | Per-terminal `PEAK_DAY`, `EVENING`, `OVERNIGHT` CAD/TEU schedules | `terminal_operating_plan_2027.xlsx` (`APPROVED_2027`) |
| Step 1 time-dependent hazard spread | Max spread `5.81k` across 12 valid estimators | Measured spread in `generator/core.py` (12-variant battery) |
| Step 2 per-class curved response spread | Max spread `1.1` hrs (`0.50k`) across 12 valid estimators | Measured spread in `generator/core.py` (12-variant battery) |
| Step 3 `3 x 3` cross-price diversion spread | Max spread `12.3` TEU (`3.07k`) across 12 valid estimators | Measured spread in `generator/core.py` (12-variant battery) |

Variant battery: 36 variants (12 per step) and all 1,728 Cartesian crosses (`12 x 12 x 12`) varying time-grid resolution, hazard link/parametric family, DR/CCW weighting, polynomial/spline/local-quad basis, estimation grain, robust/GLM/FE/first-diff/Slutsky-symmetric demand specifications, all filing one answer (`TOR-05`, `HAL-07`, `PRU-02`, 0 flips, `worst_gap34 = CAD 29.76k`).

## Draw
Analysis type: descriptive-distribution
Answer shape: 06 (schedule-capacity)
Weight: allocation
Data-native sentence: Sequence Boreal Intermodal Freight Corp.'s seven regional Canadian rail-port terminals into 2027 Wave-1 modernization under a 110 crew-week capacity cap by estimating three shifted 2027 operational exposure distributions from 2024 to 2026 logs.
People: Courtney Bruce, Tara Lucero, Jessica Peters, Nicholas Huber, Joshua Perez, Cindy Newton, David Fields, John Hendricks (all drawn via `guard.py names --geo Canada`, zero collisions).

## Template check
Chain signature: `assembly-reconciliation -> missingness-measurement -> causal-reasoning -> modeling -> validation -> synthesis`.
Question form: `what` (second sentence `because`, deliverable set `json+xlsx`; zero corpus shell repeats).
Nearest build: `ag_task1 (v2)` triggered a benign `WARN template.chain_near`; Architecture 13 differs completely in domain (Canadian intermodal rail-port freight vs `ag_task1`), decision form (`timing_or_schedule_choice` 110 crew-week cap), and all three statistical mechanisms (mid-stay immortal-time competing risks, opposite-signed curved cross-grain shipper compression, and `3 x 3` cross-window gate-surcharge substitution/complementarity; `skeleton.py check` reports **`PASS severity: none`** against every build, lineage entry, and client example, with max external driver similarity `0.04`).

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision rule & cutoff | C1 pinned in `BIF_OPS_2027_Charter.pdf` Clause 1.3 (greedy descending unrounded `E_g` under 110 crew-week cap; top 3 sum 103-109 <= 110, any 4 >= 138 > 110) |
| 2. Population scope | C1 pinned in Clause 1.1: all 7 Canadian regional terminals (`VAN-01` .. `HAL-07`) |
| 3. Time window | C1 pinned: 2024-01-01 to 2026-12-31 historical logs (`AS_OF = 2027-01-15`), forward target full-year 2027 |
| 4. Exposure formula weights | C1 pinned in Clause 1.3: `1.00 * S1 + 0.45 * S2 + 0.25 * S3` (CAD k / 1,000 lifts) |
| 5. Operating plan version | C1 pinned in Clause 1.2: `APPROVED_2027` tab only (`DRAFT_2026` excluded, sensitivity only) |
| 6. Legacy code mapping | C1 pinned in Clause 1.2: Q1 2024 legacy codes mapped via `terminal_code_crosswalk.csv` |
| 7. Duplicate handling | C1 pinned in Clause 1.2: exact primary-key deduplication once on `spell_id`, `turnaround_id`, `gate_obs_id` |
| 8. Step 1 outcome & clock | C1 pinned in Clause 2.1: Day-0 gate-in `PRIORITY_LANE` expected demurrage + rail-cutoff penalty over 72h horizon |
| 9. Step 1 estimator choice | C4 forced by 2026 `F1` (`6.26` vs `54.94`) + C1 converged across 12 valid time-dependent estimators (`0` flips) |
| 10. Step 2 outcome & baseline | C1 pinned in Clause 2.2: expected crane rehandle-overrun hours/1k lifts at `APPROVED_2027` compression & shipper mix over 2024-2026 weather/utilization baseline |
| 11. Step 2 estimator choice | C4 forced by 2026 `F2` (`4.76` vs `92.99`) + C1 converged across 12 per-class curved estimators (`0` flips) |
| 12. Step 3 outcome & baseline | C1 pinned in Clause 2.3: expected diverted TEU/1k baseline lifts from baseline tariff to simultaneous `APPROVED_2027` 3-window tariff over 2024-2026 freight/holiday/season baseline |
| 13. Step 3 estimator choice | C4 forced by 2026 `F3` (`6.69` vs `104.77`) + C1 converged across 12 `3 x 3` cross-price estimators (`0` flips) |
| 14. Tie-break & rounding | C1 pinned in Clause 1.3: strictly unrounded point estimates rank terminals; thinnest golden gap is `CAD 39.3k` (`29.76k` worst Cartesian) |
| 15. Extrapolation check | C2 confirmed: every `APPROVED_2027` compression (`-14%` to `+16%`) lies strictly inside historical agreement support (`[-19%, +19.5%]`), and 2027 surcharges lie cleanly on the observed log-linear demand system verified on 2026 simultaneous episodes |
| 16. Random seeds | C1 deterministic optimization (L-BFGS-B / OLS / WLS / IRLS); simulation seed `61301` fixed in generator |
| 17. Missing values | C1 clean analytic columns (only `priority_lane_activations_2024_2026.csv` holds rows solely for containers that activated `PRIORITY_LANE`, by process) |
| 18. Covariate centering | C1 invariant across all linear/additive/log-linear covariate standardizations (`same call` + identical predictions) |
| 19. Chronological 2026 checks | C2 confirmed: train 2024-2025, score observable 2026 slices (`F1`, `F2`, `F3`) -> `12.98x` to `24.26x` separation |
| 20. Distractor exclusion | C1 diesel fuel index, bridge tolls, and winter snow-removal invoices carry no Clause 1.3 exposure inputs; deletion test asserted in `checks.py` |
| 21. Deliverables | C1 pinned in Clause 3.2: `boreal_2027_wave1_schedule.json` and `boreal_2027_terminal_risk_model.xlsx` |
| 22. Precision & bands | C1 2 decimals in tables/prose; bands cover all 12 valid variants per step with a 3% minimum floor |

## Literal reader
A literal reader executes `BIF_OPS_2027_Charter.pdf` word for word: maps Q1 2024 legacy yard codes through `terminal_code_crosswalk.csv`, deduplicates exact primary keys once, reads `APPROVED_2027` from `terminal_operating_plan_2027.xlsx`, estimates each terminal's 2027 Day-0 `PRIORITY_LANE` residual penalty (`S1`), crane rehandle-overrun hours at `APPROVED_2027` rail-window compression and shipper mix (`S2`), and diverted gate TEUs under simultaneous `APPROVED_2027` three-window gate surcharges (`S3`) corroborated on observable 2026 records, forms `E_g = 1.00*S1 + 0.45*S2 + 0.25*S3`, and sequences the top three terminals fitting inside 110 crew-weeks: `TOR-05` (`243.2`, 38 wks), `HAL-07` (`229.1`, 34 wks), and `PRU-02` (`221.2`, 36 wks) = 108 crew-weeks in Wave 1, deferring `MTL-06` (`181.9`), `CGY-03` (`162.2`), `WPG-04` (`150.1`), and `VAN-01` (`137.0`) to Wave 2.

## Prompt contract
A voice rewrite of `prompt.txt` must keep: (1) question-first `What` opener asking what Wave-1 modernization sequence to lock for Boreal Intermodal's regional Canadian rail-port terminals in 2027 after estimating 2027 operational exposure from 2024 to 2026 logs; (2) `Because` second sentence explaining the 2027 regime shifts (gate-in priority-lane enrollment, rail-window compression, shipper mixes, multi-window gate surcharges); (3) all three independent exposure estimates + 2026 actual checks + modeling alternatives; (4) deliverables by type (JSON file + Excel workbook); and must NEVER add counts, thresholds, formulas, methods, file names, rounding rules, personas, or warnings.

## Frontier check
Precedents: `L123`, `L127`, `L118`, `L115`, `L15`, `L16`, `L09` (specifically designed to avoid cracked textbook reflexes `R121-R148`).
Shallow path checks: All three steps have reassuring Layer-A observational lures (`S1` static 2026 CV `R^2 = 0.282` with balanced covariates; `S2` balanced ~+3% historical terminal compression, max annual span `7.97` hrs, near-zero pooled linear beta; `S3` staggered own-price log-log `R^2 = 0.890`, `min t = 18.7`).
Assumption made false: (1) final-lane indicator equals Day-0 treatment assignment (`S1`); (2) flat historical terminal means or class-pooled compression slopes carry to diverging 2027 compression and shipper mix (`S2`); (3) single-window own-price elasticities carry to simultaneous multi-window surcharge shifts (`S3`).
Forcing: All 1,728 Cartesian valid crosses produce `0` flips (`worst_gap34 = CAD 29.76k`, `min_mrg/dev = 5.79x`), while every shortcut and run route lands wrong.
Noun swap: Swapping intermodal rail-port containers, crane rehandles, and drayage gate windows for another domain breaks the discharge-to-cutoff dwell physics, shipper-class rail-window compression, and dual-turn port appointment complementarity.
Run routes: All four (`calibrated`, `cutoff`, `generous`, `hedge`) plus 6 further frontier routes implemented in `core.py`, every one filing a wrong Wave-1 set and earning `10` to `27` on v6.
Validation handles: None; no shipped file scores any 2027 counterfactual target.
Forward window: Full calendar year 2027 under `APPROVED_2027` operating schedules.

## Tried and rejected
- **Architectures 1-6 (2026-10-18 to 2026-11-09):** Spent across stage-4 reader passes (arch 1-2), portal determinism return on single-step heart-failure survival (arch 3), reflex screen on motor claim lag channel join (arch 4), card-token household linkage landed by both runs (arch 5), and final review shallow-hidden-factor return on single-step Rotalinha trace keep-share weighting (arch 6).
- **Architecture 7 (Rotalinha latency budgets, 2026-11-09 to 2026-12-08):** Spent on re-root to the 2026-12-07 Batch 5 independent-steps spec after the 12-07 bucket-boundary repair turned the early hours into a deterministic count rather than an independent hard analytical step.
- **Architecture 8 (Brynmor County Borough Council heating engineers, seed 60801, 2026-12-09):** Spent on platform Response 1 (~83 to 92/100; exact 15-engineer call landed via reflexes R121-R123: left-truncated two-Weibull + `q^2` MLE, joint employer + list-length thinning, cohort decay).
- **Architecture 9 (Setouchi Precision Photonics K.K. Kansai wafer lines, seed 60901, 2026-12-10):** Spent on platform Response 1 (Holistic Audit v6 score 0.60, verdict failed / too easy): Response 1 cracked Step 1 cross-classified calibration-reset EM (`R128`, 25/25) and Step 3 hourly load-temperature threshold logit (`R129`, 25/25), while failing Step 2 sequential-MAR Dodge CSP-1 (`L122`, 0/25).
- **Architecture 10 (Consorcio Acuicola Austral S.A. Patagonian marine salmonid biosecurity, seed 60999, 2026-12-10):** Withdrawn before platform submission because marine biology / salmon pathology read biological in framing.
- **Architecture 11 (Veltro AeroPropulsion S.p.A. 2027 engine warranty reserves, EUR 19.2M, seed 61101, 2026-12-10):** Spent on platform Response 1 (not stumped, 0/3 fired, exact EUR 19.2M call landed across 1h 26m / 255 resources; reflexes `R137`, `R138`, `R139` logged).
- **Architecture 12 (Helvetia Glasfaser AG Swiss optical backbone rings, CHF 240.0k threshold, seed 61201, 2026-12-11):** Spent on platform Response 1 (not stumped, 0/3 fired, exact 3-ring call `LAU-02, BRN-03, ZUR-05` and 21/21 figures landed in 32m / 146 resources; reflexes `R146` 2SLS IV on wrong-signed OLS + unmentioned availability CSV, `R147` profiled EMA latent state, `R148` split-half/district binomial EIV logged in `precedents.json`).
- **Architecture 13 candidate Step 3 rejections (2026-12-11):** Chassis infant-mortality + survivor attrition and dual-system weather-confounded capture-recapture were killed before coding because both sat too close to locked approved `ag_task5`; operational-time disposal completion was skipped as locked in `ag_task10`; replaced cleanly with `L118` multi-window `3 x 3` cross-price substitution and dual-turn complementarity (`skeleton.py` `severity: none`).
- **Architecture 13 dialing iterations (`core.py`, seed 61301, Boreal Intermodal Freight Corp.):**
  - Dial 1: Initial Step 1 `PRU-02` had low `clr_late = 0.068` so mid-stay survivors hit `EXTENDED_STORAGE` (making static `PRIORITY_LANE` rise to `138.8` instead of plunging), and Step 3 included linear-in-levels `lin_level_3p` (`MaxDev = 54.02` on `HAL-07`). Fixed Step 1 late clearance (`clr_late = 0.380`) + fractional bin exposure, enforced exact Slutsky share-weighted symmetry on Step 3 elasticity matrices with asymmetric 2027 window shifts and `quarterly_fe_3p`, and tightened `PRU-02` Day-0/late activation balance, achieving **35/35 `CORE PASS level 5`**, `0/1,728` Cartesian flips (`worst_gap34 = CAD 29.76k`, `min_mrg/dev = 5.79x`), and `12.98x` to `24.26x` 2026 falsification ratios.
