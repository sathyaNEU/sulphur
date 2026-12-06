# ag_task9: Rijn-Maas Waterschap 2027 Winter Storm-Season Polder Freeboard Schedule

## Draw

Subdomain: Hydrology & Flood Frequency
Analysis type: Forecasting & Predictive Modeling
Answer shape: A schedule under capacity (Shape 06)
Weight: Validation: forecasting projected 2027 winter 1-in-100-year net dike freeboard margins (literal cm of vertical clearance) and priority emergency reinforcement sequencing across seven Rhine-Meuse estuarine polder compartments through six interlinked hydrological, borehole stratigraphy, ditch salinity, hourly SCADA, civil-works closeout, and asset-register feeds with zero artificial scoring weights; differs from recent builds (ag_task5 investigation, ag_task6 modeling, ag_task7 attribution, ag_task8 hard-to-measure, task30 measurement, task31 modeling).
Data-native sentence: Static dike-crest clearances across seven Rijn-Maas polder compartments misstate projected 2027 winter 1-in-100-year net freeboard margins because subsurface storm-surge seepage scales with breached deep Pleistocene sand perimeter length rather than pooled borehole averages, storm-surge storage accumulates rapidly during consecutive peak hours of gravity-sluice tidal lock-out and high-head pump derating missed by mean-tide capacity checks, and scheduled 2027 capital upgrades slip asymmetrically across right-censored Natura-2000 dike earthworks versus standard booster-pump contracts prior to 1 November 2027.
People: Pieter van Dijk, Anouk Vermeer, Hendrik Bakker, Lotte de Vries, Willem Mulder, Sofie Hendriks

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Dual-aquifer subsurface seepage head rise weighted by breached Pleistocene sand perimeter length (`layered_receiving_body`) | L02, L09, L10: pooled compartment borehole regression across shallow Holocene and deep Pleistocene wells, static zero seepage, or unweighted breached-segment count measures compartment storm seepage | `borehole_piezometer_stratigraphy_2022_2026.csv` paired to `estuary_river_gauge_hydrographs_2022_2026.csv` + perimeter sheet-pile/clay-blanket register in `polder_hydraulic_asset_register.xlsx`, falsified by brackish ditch chloride spikes in `ditch_salinity_conductivity_2022_2026.tsv` | none | kept |
| S2 Hour-by-hour tide-locked gravity-sluice and empirical head-derated pump storm storage replay (`device_setting_replay`) | L39, L34, N31: mean-tide combined drainage capacity, nameplate sluice plus pump flow, or binary sluice lock-out with constant nameplate pump output measures peak 72-hour storm storage rise | `hourly_sluice_pump_scada_2022_2026.csv` fitting empirical H-Q pump derating curves across full storm lift heads replayed hour-by-hour on `storm_design_hydrograph_72h.csv` and `polder_hydraulic_asset_register.xlsx`, falsified on held-out 2025-2026 winter gale peak canal rises in `D3` | none | kept |
| S3 Right-censored stratified civil-works completion slippage by 1 November 2027 (`scheduled_completion_slippage`) | N03, N22, L21: crediting 2027 capital works at planned dates (`100%`), applying a single pooled historical completion curve, or dropping right-censored `IN_PROGRESS` contracts predicts expected 2027 commissioning gain | `civil_works_closeout_ledger_2023_2026.csv` stratified across `work_class` x `permit_regime` under right-censoring at `2026-10-31` applied to active projects in `capital_works_schedule_2026_2027.csv`, falsified on mature 2021-2025Q1 120-day commissioning rates | none | kept |
| S4 Seasonal wind-wave fetch orientation adjustment across estuary bends | N01: uniform wind direction adds constant wave run-up across all compartments | `estuary_river_gauge_hydrographs_2022_2026.csv` | 9, 13, 15 (no open compartment) | dropped |

## Deep reasoning

Task type: hydrology-flood-frequency (Forecasting & Predictive Modeling)
Domain test: Every decisive calculation is Dutch estuarine flood-defense hydrology measured in literal vertical clearance (`cm` above statutory design datum): dual-aquifer Darcy seepage head rise across shallow Holocene peat and deep Pleistocene coarse sand weighted by breached perimeter dike length and verified against brackish ditch chloride surge spikes (`C1`), unsteady hour-by-hour polder open-water storage mass balance replaying non-return gravity-sluice tidal lock-out and empirical total-dynamic-head pump derating across the statutory 72-hour 1-in-100-year storm hydrograph (`C2`), and right-censored civil-works commissioning survival across Natura-2000 dike earthworks versus standard booster-pump contracts prior to the 1 November 2027 storm-season deadline (`C3`).
Swap: Replacing Rhine-Meuse estuarine storm surges, Holocene clay blankets over Pleistocene sand aquifers, brackish ditch chloride intrusion, tide-locked gravity sluices, H-Q pump curves, and Natura-2000 levee permits with corporate budgets or SaaS cohorts destroys every hydraulic equation and physical unit in the pack.
Where the weight sits: Unwinding six tightly interlinked production datasets (`D1..D6`: `38,500` hourly estuary river-gauge observations across 7 reaches with pre-2024 `NL-RM` legacy station re-keying, `3,744` multi-depth borehole piezometer readings across 42 shallow and deep monitoring wells with Pleistocene top-of-sand stratigraphy, `619` independent brackish ditch chloride/conductivity storm observations, `28,710` hourly gravity-sluice and pumping-station SCADA telemetry records plus 42 held-out 2025-2026 winter storm episodes, `482` historical 2021-2026 completed and right-censored `IN_PROGRESS` civil-works contracts, `14` active 2027 capital upgrades plus `504` hourly rows of the statutory 72-hour design storm hydrograph, and active polder asset & 70-segment perimeter dike registers) through exact vertical water-level balance (`Freeboard = M_static - C1 - C2 + C3`), validated on three native-unit 2021-2026 diagnostics (`F1` ditch chloride RMSE in `mg/L`, `F2` 2025-2026 storm peak canal rise RMSE in `cm`, `F3` mature 120-day commissioning rate RMSE in `pp`), with zero artificial scoring weights.
Layer 1: Legacy pre-2024 Rijkswaterstaat station IDs (`NL-RM1`..`NL-RM7`) and pre-2024 compartment codes (`RM-P1`..`RM-P7`) across gauge, borehole, salinity, SCADA, and closeout feeds requiring crosswalk resolution from `polder_hydraulic_asset_register.xlsx`, mixed European `DD-MM-YYYY` and ISO `YYYY-MM-DD` date strings across all operational CSVs (zero synthetic `day_idx` or survival helper columns), superseded `DRAFT_2026` rows in `polder_hydraulic_asset_register.xlsx` (`register_status = ACTIVE`), and `CANCELLED`/`DEFERRED` proposals in `capital_works_schedule_2026_2027.csv` (`schedule_status = ACTIVE`); none decides any compartment tier alone.
Not one thing: Even if a run executes exact dual-aquifer layered seepage modeling (S1, worth `26.4 cm` on `ALBL-NOORD`), it still misses `KRIM-OOST` (S2) and `PUTT-MIDD` (S3), misses `C2` and `C3`, and scores `35/100` under v4-ECF.
One-fact test: Telling a run that `ALBL-NOORD` draws seepage primarily from the deep Pleistocene sand aquifer (S1) rescues only R2 / `C1_albl_seepage_head_cm` (1 of 8 results) and still leaves 4 analytical steps (harmonize legacy `NL-RM` station IDs in `D1` to extract storm surge excesses, separate shallow Holocene vs deep Pleistocene screens in `D2` and fit layer-specific transmission slopes, join `D2` borehole Pleistocene top depths to `D6` 70-segment sheet-pile toe elevations and compute length-weighted deep perimeter shares, and validate against `D2b` brackish ditch chloride spikes); every coded one-fact shortcut (`ofs_count_share`, `ofs_lockout_only`, `ofs_closed_only`) fails both the tier call and its own component band.
Not semantics: Every figure is a literal hydraulic elevation or margin in centimetres (`cm`) from vertical water-level balance (`(Z_crest - Z_design) - C1 - C2 + C3`). Zero artificial scoring weights exist anywhere.
Not rule application: Delta Safety Circular RMW-2027-04 states only the physical definitions (statutory `25.0 cm` Emergency Reinforcement and `55.0 cm` Compliance net freeboard hurdles, `1 November 2027` storm-season commissioning deadline, length-weighted perimeter seepage basis, peak 72-hour storm storage accumulation, and expected commissioning gain `sum(G_j * P(commissioned by 1 Nov 2027))`) while prescribing zero regression estimator, H-Q pump functional form, or survival model.
Estimand: Projected 2027 winter storm-season 1-in-100-year net dike freeboard margin (`cm`) for each of the seven Rijn-Maas Waterschap polder compartments (`Freeboard_p = M_static_p - C1_p - C2_p + C3_p`), classified against `[25.0 cm, 55.0 cm]` and sequenced in ascending margin order for pre-November emergency mobilization.
No decoy: No shipped document endorses a wrong compartment schedule, recommends a flawed shortcut, or plants a defect; every gauge record, borehole log, chloride sample, SCADA reading, civil-works closeout, and asset table reflects one physically consistent Rhine-Meuse flood-defense system.
No replay: No compartment's 2027 net freeboard copies a 2026 static survey or historical storm peak; every figure integrates 2022-2026 dual-aquifer transmission, replays the 72-hour statutory storm through empirical H-Q pump curves and sluice lock-out gates, and weights 2027 capital works by right-censored commissioning survival.
Pinned: Across 22 blind specification variants and all 392 Cartesian combinations (`7 S1 x 8 S2 x 7 S3`) spanning parametric and nonparametric estimators (S1: OLS origin, OLS intercept, WLS, median ratio, Huber, high-surge OLS, pooled-by-layer; S2: hinge-quadratic, hinge-linear, full-quadratic, Huber-quadratic, binned empirical lookup, monotone Isotonic PAVA, 15-minute sub-stepped Euler, dynamic inner-canal sluice; S3: Weibull AFT interactive, Weibull AFT additive, Log-Normal AFT, Log-Logistic AFT, Cox PH + Breslow, stratum Kaplan-Meier, mature-cohort empirical CDF), every single combination (`392/392`) and all `6/6` stream perturbations file the exact same 7-compartment tier schedule with zero straddling bands while every rival shortcut fails native-unit 2021-2026 falsification F1-F3 by `13.4x` to `59.4x`.
Run forecast: Runs are expected to lose R2 via method shortcut (pooled borehole regressions or unweighted segment counts pushing `ALBL-NOORD` out of Emergency), R3 via method shortcut (mean-tide drainage capacity or binary sluice lock-out with nameplate pumps pushing `KRIM-OOST`, `BIES-RIV`, and `SCHI-DOCK` above their true tiers), R4 via dismissed evidence / method shortcut (planned-date credit, pooled completion curve, or closed-only survival dropping right-censored `IN_PROGRESS` works pushing `PUTT-MIDD` out of Emergency), and R5-R8 via unfinished chain across all seven compartments and compliance deficit totals.
Strategy label: WORKS IN FORM (six-table Dutch estuarine flood-defense hydraulic balance validated on brackish ditch chloride spikes, held-out 2025-2026 winter storm canal rises, and mature 2021-2025Q1 civil-works closeout rates)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`what`, `against`, `when`) opening three distinct Emergency compartments (`ALBL-NOORD`, `KRIM-OOST`, `PUTT-MIDD`), with 6 distinct wrong tier calls across the lattice and all 5 open compartments missed by both direct and reflex routes.
Lesson: A model learns to weight dual-aquifer Darcy seepage by breached Pleistocene perimeter length validated on brackish ditch chloride intrusion, replay unsteady hourly tide-locked sluices and empirically head-derated pump curves across a 72-hour design storm, and model right-censored stratified civil-works slippage prior to a seasonal deadline; all three skeleton lessons (`layered_receiving_body`, `device_setting_replay`, `scheduled_completion_slippage`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2021-2026 Rijn-Maas six-table hydrological & civil-works mesh: `38,500` estuary gauge rows (`D1`), `3,744` borehole piezometer rows across `42` wells (`D2`), `619` ditch chloride rows (`D2b`), `28,710` hourly SCADA rows (`D3`), `482` civil-works contracts (`D4`), `14` active 2027 projects & `504` hourly design-storm rows (`D5`), and active `7`-compartment / `70`-segment asset workbook (`D6`) | assembly-reconciliation | Active asset workbook & station crosswalk | exact control totals | method shortcut: leaves legacy `NL-RM` / `RM-P` codes, mixed dates, `DRAFT_2026` asset rows, or `CANCELLED`/`DEFERRED` works unfiltered | - | Step-by-Step |
| R2 | Alblasserwaard Noord (`ALBL-NOORD`) 2027 Subsurface Seepage Head Rise (`C1 = 54.58 cm`) via dual-aquifer borehole transmission weighted by breached Pleistocene perimeter length | modeling | Length-weighted perimeter seepage basis + 22-variant battery | 53.57 to 55.24 cm | method shortcut (L02, L09, L10): pooled compartment borehole regression, static zero seepage, or unweighted breached-segment count pushing ALBL-NOORD above 25.0 cm | R1 | Component 1 |
| R3 | Krimpen Oost (`KRIM-OOST`) 2027 Peak Storm-Surge Storage Accumulation (`C2 = 52.27 cm`) via hour-by-hour unsteady mass balance with gravity-sluice tidal lock-out and empirical H-Q pump derating | forecasting | 72-hour statutory storm hydrograph + 22-variant battery | 51.76 to 52.78 cm | method shortcut (L39, L34, N31): mean-tide capacity check, nameplate flow, or sluice lock-out without H-Q pump derating pushing KRIM-OOST above 25.0 cm | R1 | Component 2 |
| R4 | Voorne West Minus Putten Midden Expected 2027 Commissioning Gain Spread (`C3 Spread = 30.46 cm`) via right-censored stratified civil-works survival by 1 November 2027 | forecasting | 1 November 2027 deadline + 22-variant battery | 27.64 to 31.03 cm | dismissed own evidence (N03, N22, L21): planned-date credit (`100%`), pooled completion curve, or dropping right-censored `IN_PROGRESS` contracts pushing PUTT-MIDD above 25.0 cm | R1 | Component 3 |
| R5 | Native-Unit 2021-2026 Hydrological & Closeout Falsification Diagnostics (`F1` ditch chloride RMSE `7.90 mg/L`, `F2` 2025-2026 winter storm canal rise RMSE `0.64 cm`, `F3` mature 120-day commissioning RMSE `3.97 pp`; composite `1.00x` vs rivals `13.4x-59.4x`) | validation | Ditch chloride spikes, 2025-2026 winter storm surges, mature 2021-2025Q1 closeouts | 0.0 to 1.8x composite | self-confirming check (L28): evaluates only pooled borehole fit or closed-contract means | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Compartment Projected 2027 Net Freeboard Margins (`KRIM-OOST 13.06 cm`, `ALBL-NOORD 16.58 cm`, `PUTT-MIDD 19.95 cm`, `SCHI-DOCK 39.92 cm`, `BIES-RIV 40.68 cm`, `VOOR-WEST 74.35 cm`, `HOEK-ZUID 87.64 cm`) | synthesis | Exact vertical balance `M_static - C1 - C2 + C3` + 22-variant battery | per-compartment bands in Stump core (0 straddling) | unfinished chain (L11, L32, L63): compounds S1-S3 errors across all 7 compartments | R2, R3, R4, R5 | Ask 1 |
| R7 | Cohort & Network Compliance Totals (Emergency Group Unweighted Mean `16.53 cm`, Compliant Group Unweighted Mean `80.99 cm`, Network Mean Freeboard `41.74 cm`, Total Compliance Shortfall Below 55.0 cm `144.81 cm`) | synthesis | All 7 compartments + 22-variant battery | Emerg 15.70-18.71; Comp 80.13-81.34; Net 41.11-43.00; Def 136.50-148.70 | unfinished chain (L11, L32, L63): severely understates emergency deficit and network risk | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Statutory Reinforcement Tier & Priority Mobilization Schedule (Emergency `< 25.0 cm`: 1. `KRIM-OOST`, 2. `ALBL-NOORD`, 3. `PUTT-MIDD`; Scheduled `25.0-55.0 cm`: 4. `SCHI-DOCK`, 5. `BIES-RIV`; Compliant `>= 55.0 cm`: `VOOR-WEST`, `HOEK-ZUID`) | synthesis | Statutory WBI-2027 hurdles (`25.0 cm`, `55.0 cm`) | exact tier set & Emergency priority order | unfinished chain (L11, L32, L63): misses all 3 Emergency compartments and both Scheduled compartments on reflex route | R6, R7 | Recommendation |

Carry-forward: 9 of 9 non-ECF ask figures (100%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_albl_seepage_head_cm` (`54.58 cm`), S2 owns `C2_krim_pump_storage_cm` (`52.27 cm`), and S3 owns `C3_voor_minus_putt_capex_spread_cm` (`30.46 cm`).

## Hidden factor record

No hidden factor: every mechanism (dual-aquifer shallow Holocene vs deep Pleistocene stratigraphy across perimeter segments, hourly gravity-sluice tidal lock-out and pump H-Q head derating during storm surges, and right-censored civil-works commissioning slippage across Natura-2000 earthworks and standard pump contracts) spans all seven Rijn-Maas Waterschap polder compartments as standard regional flood-defense hydrology.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table Rijn-Maas gauge/borehole/salinity/SCADA/closeout/asset conformance | Missed | Right | Right |
| R2 Alblasserwaard Noord dual-aquifer seepage head rise (C1, S1) | Missed | Missed | Right |
| R3 Krimpen Oost hourly tide-locked & H-Q pump storage rise (C2, S2) | Missed | Missed | Right |
| R4 Voorne West minus Putten Midden right-censored capex spread (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2021-2026 hydrological & closeout falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-compartment projected 2027 net freeboard schedule | Missed | Missed | Right |
| R7 Emergency, Compliant, network mean freeboard, and compliance deficit totals | Missed | Missed | Right |
| R8 2027 statutory reinforcement tiers & emergency priority sequence | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Alblasserwaard Noord has 86% of its perimeter dike length breaching into the deep Pleistocene coarse-sand aquifer; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.2 (careful but hurried reflex route earns 15/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 38/38/42 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task9/generator/core.py` (Seed 9109, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ALBL-NOORD | 25/55 | 16.58 | 1.45 | 70.93 | 126 | 70.93 | S1 |
| BIES-RIV | 25/55 | 40.68 | 1.12 | 70.52 | 120 | 70.52 | forced |
| HOEK-ZUID | 25/55 | 87.64 | 0.427 | 58.54 | 111 | 58.54 | forced |
| KRIM-OOST | 25/55 | 13.06 | 1.3 | 46.09 | 116 | 46.09 | S2 |
| PUTT-MIDD | 25/55 | 19.95 | 2.27 | 64.55 | 123 | 64.55 | S3 |
| SCHI-DOCK | 25/55 | 39.92 | 1.09 | 57.93 | 114 | 57.93 | forced |
| VOOR-WEST | 25/55 | 74.35 | 0.94 | 58.4 | 106 | 58.4 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_albl_seepage_head_cm | components | no | 54.58 | 53.57 to 55.24 | moves | - | - | lost |
| C2_krim_pump_storage_cm | components | no | 52.27 | 51.76 to 52.78 | - | moves | - | lost |
| C3_voor_minus_putt_capex_spread_cm | components | no | 30.46 | 27.64 to 31.03 | - | - | moves | lost |
| A_ALBL_NOORD | asks | no | 16.58 | 15.72 to 18.49 | flips | flips | flips | lost |
| A_KRIM_OOST | asks | no | 13.06 | 12.31 to 14.78 | moves | flips | moves | lost |
| A_PUTT_MIDD | asks | no | 19.95 | 19.08 to 22.86 | flips | flips | flips | lost |
| A_BIES_RIV | asks | no | 40.68 | 39.82 to 42.19 | moves | flips | moves | lost |
| A_SCHI_DOCK | asks | no | 39.92 | 38.35 to 41.27 | moves | flips | - | lost |
| A_VOOR_WEST | asks | no | 74.35 | 73.16 to 74.66 | moves | moves | moves | lost |
| A_HOEK_ZUID | asks | no | 87.64 | 87.03 to 88.09 | moves | moves | moves | lost |
| A_emergency_group_mean_cm | asks | no | 16.53 | 15.7 to 18.71 | moves | moves | moves | lost |
| A_compliant_group_mean_cm | asks | no | 80.99 | 80.13 to 81.34 | moves | moves | moves | lost |
| A_network_mean_freeboard_cm | asks | yes | 41.74 | 41.11 to 43 | moves | moves | moves | lost |
| A_total_compliance_deficit_cm | asks | yes | 144.8 | 136.5 to 148.7 | - | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 22 | 38 |
| S2 lost alone | wrong | 22 | 38 |
| S3 lost alone | wrong | 27 | 42 |
| S1 fixed alone | wrong | 25 | 35 |
| S2 fixed alone | wrong | 20 | 27 |
| S3 fixed alone | wrong | 16 | 27 |
| reflex route (every stump lost) | wrong | 9 | 15 |
| rigorous standard route | wrong | 9 | 15 |
| cutoff run route | wrong | 9 | 15 |
| generous run route | wrong | 9 | 15 |
| hedge run route | wrong | 9 | 15 |

`CORE PASS level 5  ag_task9`

Unobserved part: Three unrecorded 2027 1-in-100-year hydraulic balance components: (1) true subsurface seepage head rise under each compartment's length-weighted breached Pleistocene sand perimeter hidden behind pooled multi-depth borehole averages, (2) unsteady 72-hour peak storm-surge open-water storage rise under consecutive hours of gravity-sluice lock-out and high-head pump derating hidden behind 2022-2026 short-duration gales and mean-tide capacity checks, and (3) expected 2027 civil-works commissioning gains by 1 November 2027 hidden behind optimistic planned schedules and heavy right-censoring on active 2025-2026 Natura-2000 earthworks.
Instruments: `estuary_river_gauge_hydrographs_2022_2026.csv` joined to `borehole_piezometer_stratigraphy_2022_2026.csv` and `polder_hydraulic_asset_register.xlsx` separates shallow Holocene vs deep Pleistocene transmission (`direct` zero seepage files `ALBL-NOORD 126.0 cm`, `pooled_bh` files `70.93 cm`, `ofs_count_share` misses both call and C1); `hourly_sluice_pump_scada_2022_2026.csv` + `storm_design_hydrograph_72h.csv` + `polder_hydraulic_asset_register.xlsx` replays unsteady tide-locked sluice & H-Q pump curves (`direct` nameplate files `KRIM-OOST 116.0 cm`, `mean_tide` files `46.09 cm`, `ofs_lockout_only` misses both call and C2); `civil_works_closeout_ledger_2023_2026.csv` + `capital_works_schedule_2026_2027.csv` estimates right-censored commissioning survival (`direct` planned files `PUTT-MIDD 123.0 cm`, `pooled_km` files `64.55 cm`, `ofs_closed_only` misses both call and C3).
Referee: None (no shipped file observes projected 2027 1-in-100-year net freeboard margins across the 7 compartments); forcing rests on three native-unit 2021-2026 falsification diagnostics (`observes_target: False`): F1 brackish ditch chloride surge spike RMSE (`7.90 mg/L Cl-`), F2 held-out 2025-2026 24-hour winter storm peak canal rise RMSE (`0.64 cm`), and F3 mature 2021-2025Q1 cohort 120-day commissioning rate RMSE (`3.97 pp`); composite golden `1.00x` vs rigorous `22.60x`, direct `29.26x`, ofs_all `13.40x`, cutoff `59.43x`.
Strongest standard route: Pooled compartment borehole regression (S1) + 72-hour mean-tide drainage balance (S2) + pooled civil-works commissioning curve (S3) files `ALBL-NOORD 70.93 cm`, `KRIM-OOST 46.09 cm`, `PUTT-MIDD 64.55 cm`, `BIES-RIV 70.52 cm`, `SCHI-DOCK 57.93 cm`, `VOOR-WEST 58.40 cm`, `HOEK-ZUID 58.54 cm` (misclassifying all 5 open compartments, finding 0 Emergency compartments instead of 3, and failing F1-F3 by `22.60x`).
Said out loud: (S1) Subsurface storm-surge seepage enters each polder in proportion to the perimeter dike length breaching the clay aquitard into the deep Pleistocene sand aquifer across D1+D2+D6, leaving 4 steps (harmonize legacy `NL-RM` station IDs in D1 to extract storm surge excesses, separate shallow Holocene vs deep Pleistocene screens in D2 and fit layer-specific transmission slopes, cross-link D2 borehole Pleistocene top depths to D6 70-segment sheet-pile toe elevations and lengths to compute length-weighted deep perimeter exposure, and validate against D2b brackish ditch chloride surge spikes); (S2) Estuarine storm surges lock gravity outfall sluices shut for consecutive peak hours while pushing pumping stations down their empirical total-dynamic-head derating curves across D1+D3+D6, leaving 4 steps (reconcile hourly SCADA telemetry across legacy codes in D3 to extract static lift head and pump discharge, fit per-compartment empirical H-Q pump derating curves across full operating heads, replay the 72-hour statutory storm hydrograph hour-by-hour through non-return sluice lock-out and H-Q pump curves against polder open-water storage area, and validate on held-out 2025-2026 24-hour winter storm canal rises); (S3) Scheduled 2027 levee and booster-pump works face heterogeneous right-censored completion slippage across Natura-2000 earthworks vs standard pump contracts prior to 1 November 2027 across D4+D5, leaving 4 steps (filter active 2027 projects in D5 and compute calendar slack to 1 November 2027 from raw dates, derive observed slippage and right-censoring follow-up from operational dates in D4 as of `2026-10-31`, fit right-censored stratified survival curves across `work_class` x `permit_regime`, and aggregate probability-weighted expected commissioning gains per compartment validated on mature 2021-2025Q1 cohorts).
Worth: S1 worth `26.4 cm` on `ALBL-NOORD` (`18.2x` family spread `1.45`; band `15.72-18.49`); S2 worth `35.2 cm` on `KRIM-OOST` (`26.9x` family spread `1.30`; band `12.31-14.78`); S3 worth `17.6 cm` on `PUTT-MIDD` (`7.7x` family spread `2.27`; band `19.08-22.86`).
Regimes: S1 opens `ALBL-NOORD` downward into Emergency (`< 25.0 cm`); S2 opens `KRIM-OOST` downward into Emergency (`< 25.0 cm`) and pulls `SCHI-DOCK` & `BIES-RIV` into Scheduled (`< 55.0 cm`); S3 opens `PUTT-MIDD` downward into Emergency (`< 25.0 cm`); over-corrections drop `HOEK-ZUID` and `VOOR-WEST` out of Compliant (`< 55.0 cm`) on S1 and S3, and push all 7 compartments below `25.0 cm` on S2.
Sharp: S1 direct/pooled/count-share fails brackish ditch chloride RMSE (F1), owns `C1_albl_seepage_head_cm`; S2 direct/mean-tide/lockout-only fails 2025-2026 winter storm canal rise RMSE (F2), owns `C2_krim_pump_storage_cm`; S3 direct/pooled/closed-only fails mature 120-day commissioning rate RMSE (F3), owns `C3_voor_minus_putt_capex_spread_cm`.
Earns: Single stump lost alone earns `22/22/27` house and `38/38/42` v4-ECF (all `<= 50`); two stumps lost earns `25/20/16` house and `35/27/27` v4-ECF (all `<= 35`); reflex, rigorous, cutoff, generous, and hedge all earn `9` house and `15` v4-ECF (`0` silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 hydraulic and civil-works feeds (resolving legacy `NL-RM`/`RM-P` codes, mixed dates, `DRAFT_2026` asset rows, and `CANCELLED`/`DEFERRED` works), then fits pooled compartment borehole regressions (S1), sizes storm storage at 72-hour mean estuary tide (S2), and applies a single pooled historical civil-works survival curve (S3); files `ALBL-NOORD 70.93 cm`, `KRIM-OOST 46.09 cm`, `PUTT-MIDD 64.55 cm`, `BIES-RIV 70.52 cm`, `SCHI-DOCK 57.93 cm`, `VOOR-WEST 58.40 cm`, `HOEK-ZUID 58.54 cm` -- misses all 5 open compartments (finding 0 Emergency compartments instead of 3) and earns `15/100` v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Dual-aquifer seepage weighted by breached Pleistocene perimeter length | stump | Pooled borehole regression across shallow and deep wells, static zero seepage, or unweighted segment count | L02, L09, L10 | ALBL-NOORD jumps 16.58 -> 42.97 (Emergency -> Scheduled); 38/100 v4-ECF | ALBL-NOORD & PUTT-MIDD still wrong; rescues C1 only (35/100 v4-ECF) | no |
| S2 Hourly tide-locked gravity-sluice & empirical H-Q pump storage replay | stump | Mean-tide drainage balance, nameplate pump flow, or binary sluice lock-out without H-Q derating | L39, L34, N31 | KRIM-OOST jumps 13.06 -> 48.27 (Emergency -> Scheduled) & SCHI-DOCK/BIES-RIV jump to Compliant; 38/100 v4-ECF | KRIM-OOST right, ALBL-NOORD & PUTT-MIDD wrong; rescues C2 only (27/100 v4-ECF) | no |
| S3 Right-censored stratified civil-works commissioning survival by 1 Nov 2027 | stump | Planned-date credit (`100%`), single pooled survival curve, or closed-only contracts dropping right-censored open works | N03, N22, L21 | PUTT-MIDD jumps 19.95 -> 37.56 (Emergency -> Scheduled); 42/100 v4-ECF | PUTT-MIDD still wrong; rescues C3 only (27/100 v4-ECF) | no |
| R1 Six-table Rijn-Maas Layer 1 station/code/version conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct Emergency compartments with 6 distinct wrong tier calls across the lattice and all 5 open compartments missed by both direct and reflex routes).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ALBL-NOORD | -8.42 below 25.0 Emergency | 1.45 | 70.93 (wrong: Compliant) | 126.00 (wrong: Compliant) | S1 |
| BIES-RIV | +15.68 above 25.0 / -14.32 below 55.0 | 1.12 | 70.52 (wrong: Compliant) | 120.00 (wrong: Compliant) | forced |
| HOEK-ZUID | +32.64 above 55.0 Compliant | 0.427 | 58.54 (Compliant, outside band by 29.1 cm) | 111.00 (Compliant, outside band by 23.4 cm) | forced |
| KRIM-OOST | -11.94 below 25.0 Emergency | 1.30 | 46.09 (wrong: Scheduled) | 116.00 (wrong: Compliant) | S2 |
| PUTT-MIDD | -5.05 below 25.0 Emergency | 2.27 | 64.55 (wrong: Compliant) | 123.00 (wrong: Compliant) | S3 |
| SCHI-DOCK | +14.92 above 25.0 / -15.08 below 55.0 | 1.09 | 57.93 (wrong: Compliant) | 114.00 (wrong: Compliant) | forced |
| VOOR-WEST | +19.35 above 55.0 Compliant | 0.94 | 58.40 (Compliant, outside band by 16.0 cm) | 106.00 (Compliant, outside band by 31.7 cm) | forced |

Direct route: Takes 2026 static dike clearance plus 100% of planned 2027 capital upgrade gains with zero subsurface seepage (`C1=0`) and nameplate combined drainage (`C2=0`); files every compartment between `106 cm` and `126 cm` (Compliant), misclassifying all 5 open compartments and missing every Emergency mobilization need.

## Data provenance

Source: Generated synthetically from a deterministic Dutch Rhine-Meuse estuarine polder hydrology simulator (`ag_task9/generator/core.py` and `pack.py`, Seed 9109).
Behaves like the real thing: Simulates seven Rijn-Maas Waterschap estuarine polder compartments across 2021-2026 with `38,500` hourly external river-gauge readings (`D1`), `3,744` multi-depth borehole piezometer readings across `42` shallow Holocene and deep Pleistocene wells (`D2`), `619` independent brackish ditch chloride & conductivity readings (`D2b`), `28,710` hourly gravity-sluice and pumping-station SCADA telemetry readings plus 42 held-out 2025-2026 winter storm episodes (`D3`), `482` historical 2021-2026 completed and right-censored `IN_PROGRESS` civil-works contracts across `work_class` x `permit_regime` (`D4`), `14` active 2027 capital upgrades plus `504` hourly rows of the statutory 72-hour design storm hydrograph (`D5`), and active polder asset & 70-segment perimeter dike registers (`D6`). Zero date clamping at extract cutoffs, zero calendar dead zones, zero same-second physical duplicates, and realistic telemetry noise (`R2` strictly `< 0.96`).
Genuine patterns: (1) Large hydraulic transmissivity contrast between shallow Holocene peat (`~0.10 cm/cm`) and deep Pleistocene coarse sand (`~0.50 cm/cm`) coupled with varied breached perimeter length shares (`5.7%` to `86.0%`) independently mirrored by brackish ditch chloride surge spikes (`F1`); (2) Semidiurnal tidal lock-out combined with sustained 36-hour North Sea storm surge pushing pumping stations steeply down empirical H-Q curves (`F2`); (3) Heavy right-skewed commissioning slippage on Natura-2000 dike earthworks (`scale = 245d`) vs fast standard booster-pump contracts (`scale = 30d`) with heavy right-censoring on the 2025-2026 Natura-2000 contract wave (`F3`).
Problems by process: Legacy pre-2024 Rijkswaterstaat station IDs (`NL-RM1`..`NL-RM7`) and compartment codes (`RM-P1`..`RM-P7`) across operational feeds; mixed `DD-MM-YYYY` and `YYYY-MM-DD` date strings (zero synthetic day-index or survival helper columns); superseded `DRAFT_2026` rows in `polder_hydraulic_asset_register.xlsx` (`register_status = ACTIVE`); `CANCELLED` and `DEFERRED` rows in `capital_works_schedule_2026_2027.csv` (`schedule_status = ACTIVE`).
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 5 formats (CSV, TSV, JSON, XLSX, PDF) across 7 compartments, 42 boreholes, 70 dike segments, 38,500 river-gauge hours, 3,744 borehole observations, 619 chloride observations, 28,710 SCADA hours, 482 historical civil-works contracts, and 14 active 2027 capital works.

## Template check

Chain signature: assembly-reconciliation -> modeling -> forecasting -> validation -> synthesis
Question form: where (asks where projected 2027 winter 1-in-100-year net dike freeboard falls short across the seven Rijn-Maas compartments and in what priority order emergency reinforcement crews should mobilize before November)
Nearest build: `guard.py check` returns 0 BLOCK, 0 WARN, and `HEART VERDICT: PASS` (max driver similarity `0.03` across all prior cards and client skeletons; hydrology flood frequency, dual-aquifer seepage + hourly tide-locked H-Q pump replay + right-censored civil-works slippage, zero artificial pins, CSV+XLSX deliverables).

## Frontier check

Precedents: R2 uses L02, L09, L10; R3 uses L39, L34, N31; R4 uses N03, N22, L21; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Static zero seepage, pooled borehole regressions, and unweighted breached-segment counts fail brackish ditch chloride RMSE (F1); nameplate flow, mean-tide drainage balance, and binary sluice lock-out with nameplate pumps fail 2025-2026 storm peak canal rise RMSE (F2); planned-date credit, pooled completion curves, and closed-only stratified survival fail mature 2021-2025Q1 120-day commissioning rate RMSE (F3).
Assumption made false: Pooled compartment boreholes reflecting active seepage pathways, 72-hour mean estuary tide & nameplate pump capacity reflecting peak storm storage accumulation, and planned dates or closed-only contracts reflecting right-censored 2027 civil-works commissioning are waved through by standard flood-risk checks; D1+D2+D2b+D6, D1+D3+D6, and D4+D5 refute all three simultaneously.
Forcing: Statutory WBI-2027 freeboard hurdles at `25.0 cm` (Emergency) and `55.0 cm` (Compliant); every honest variant (`22/22`, all `392/392` Cartesian combinations, and all `6/6` stream perturbations) holds the exact 7-compartment tier schedule with zero straddling bands (minimum margin `5.05 cm` on `PUTT-MIDD`) while every open compartment's stump worth is `7.7x` to `26.9x` its family spread. Shortcuts miss cleanly on both sides of the hurdles.
Noun swap: `guard.py check` returns 0 BLOCK and `HEART VERDICT: PASS`; swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All three deciding lessons (`layered_receiving_body`, `device_setting_replay`, `scheduled_completion_slippage`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_albl_seepage_head_cm` (`54.58 cm`, prompt asks for Alblasserwaard Noord subsurface seepage head rise, D1+D2+D6, 4 steps left once named); (2) S2 owns `C2_krim_pump_storage_cm` (`52.27 cm`, prompt asks for Krimpen Oost storm-surge storage accumulation, D1+D3+D6, 4 steps left); (3) S3 owns `C3_voor_minus_putt_capex_spread_cm` (`30.46 cm`, prompt asks for the expected 2027 commissioning gain spread between Voorne West and Putten Midden, D4+D5, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns `38/38/42` v4-ECF; drop any pair earns `35/27/27` v4-ECF; drop all three earns `15` v4-ECF.
Run routes: `generous` pushes all 7 compartments to `106-126 cm` Compliant (`15` v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) misclassifies multiple compartments (`15` v4-ECF); `cutoff` pushes all 7 compartments below `0 cm` Emergency (`15` v4-ECF).
Validation handles: No shipped file observes projected 2027 1-in-100-year compartment net freeboard margins; forcing rests on F1-F3 (`observes_target: False`).
Forward window: 2027 winter storm-season evaluation projects sustained 72-hour 1-in-100-year external surge loading and 1 November 2027 commissioning readiness beyond 2022-2026 short-duration gales and `2026-10-31` contract closeout cutoffs.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Net 2027 freeboard balance identity | Exact `(Z_crest - Z_design) - C1 - C2 + C3` vs omitting seepage, pump storage, or expected capex | Full balance `M_static - C1 - C2 + C3` | Delta Safety Circular RMW-2027-04 Sec 1.2 |
| SF2 | Dual-aquifer seepage estimator | OLS origin, OLS intercept, WLS inverse-surge, median ratio, Huber robust, high-surge OLS, pooled-by-layer weighted by length-weighted breached Pleistocene perimeter | OLS origin per compartment & layer (all 7 in battery) | `same call` (all inside `53.57-55.24 cm` C1 band) |
| SF3 | Perimeter aquifer breach coupling | Segment draws from deep Pleistocene sand when `sheet_pile_toe_m_nap > pleistocene_top_m_nap` weighted by `segment_length_km` | Exact physical length-weighted perimeter share | Delta Safety Circular RMW-2027-04 Sec 1.2(a) & borehole stratigraphy (>3 m clearance on every segment) |
| SF4 | Empirical pump H-Q curve & replay step | Hinge-quadratic, hinge-linear, full-quadratic, Huber-quadratic, binned empirical lookup, monotone Isotonic PAVA, 15-min sub-stepped Euler, dynamic inner-canal sluice | Hinge-quadratic hourly Euler (all 8 in battery) | `same call` (all inside `51.76-52.78 cm` C2 band) |
| SF5 | Civil-works slippage survival family | Weibull AFT interactive, Weibull AFT additive, Log-Normal AFT, Log-Logistic AFT, Cox PH + Breslow, stratum Kaplan-Meier, mature-cohort empirical CDF | Weibull AFT interactive (all 7 in battery) | `same call` (all inside `27.64-31.03 cm` C3 spread band) |
| SF6 | Commissioning deadline & expected gain formula | Expected gain `sum(G_j * P(T_slip <= slack_j))` for active projects prior to `2027-11-01`, right-censored at `2026-10-31` | Exact `2027-11-01` cutoff & active works | Delta Safety Circular RMW-2027-04 Sec 1.2(c) |
| SF7 | Legacy station & compartment crosswalk | Resolve pre-2024 `NL-RM1`..`NL-RM7` and `RM-P1`..`RM-P7` via `Gauge_Code_Crosswalk` tab in `polder_hydraulic_asset_register.xlsx` | Canonical compartment codes | Telemetry Cutover Note 2024 & Crosswalk tab |
| SF8 | Superseded asset & project versions | Retain `register_status = ACTIVE` in `polder_hydraulic_asset_register.xlsx` and `schedule_status = ACTIVE` in `capital_works_schedule_2026_2027.csv` | Active 2026-2027 records only | Delta Safety Circular RMW-2027-04 Sec 2.1 |
| SF9 | Date format harmonization | Parse mixed `DD-MM-YYYY` and `YYYY-MM-DD` strings across operational CSVs | ISO calendar dates | Standard parsing |
| SF10 | Statutory tier boundaries & deficit definition | Emergency `< 25.0 cm`, Scheduled `25.0 to < 55.0 cm`, Compliant `>= 55.0 cm`; total compliance shortfall `sum(max(0, 55.0 - Freeboard_p))` across all 7 compartments; priority order ascending by net freeboard | Exact statutory definitions | Delta Safety Circular RMW-2027-04 Sec 1.3 (`same call`, 0 straddling, `392/392` Cartesian combos hold) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory WBI-2027 net freeboard hurdles | `< 25.0 cm` Emergency Reinforcement, `25.0 to < 55.0 cm` Scheduled Reinforcement, `>= 55.0 cm` Compliant | `RMW_Delta_Safety_Standard_2027.pdf` |
| Hydraulic freeboard accounting & expected commissioning definitions | `Freeboard_p = (Z_crest - Z_design) - C1 - C2 + C3`, `1 November 2027` storm-season deadline, length-weighted perimeter seepage basis, peak 72-hour open-water storage rise (`100 * A_ha m3/cm`), total compliance shortfall `sum(max(0, 55.0 - Freeboard_p))` | `RMW_Delta_Safety_Standard_2027.pdf` |
| Active crest heights, design datums, storage areas, sluice lock-out & rated capacities, 70 perimeter segments | Active 7 compartments & 70 perimeter segments | `polder_hydraulic_asset_register.xlsx` (`ACTIVE`) |
| Statutory 72-hour 1-in-100-year design storm hydrograph | 504 hourly rows (`design_hour 1..72` x 7 compartments) | `storm_design_hydrograph_72h.csv` |
| Dual-aquifer seepage transmission slopes (`C1`) | Estimated blindly from D1 + D2 + D6 (validated on D2b chloride spikes) | `estuary_river_gauge_hydrographs_2022_2026.csv` + `borehole_piezometer_stratigraphy_2022_2026.csv` |
| Pump H-Q head-derating curves & 72-hour storage rise (`C2`) | Estimated blindly from D3 + D5 + D6 (validated on 2025-2026 storms) | `hourly_sluice_pump_scada_2022_2026.csv` + `storm_design_hydrograph_72h.csv` |
| Right-censored civil-works commissioning survival (`C3`) | Estimated blindly from D4 + D5 as of `2026-10-31` (validated on mature cohorts) | `civil_works_closeout_ledger_2023_2026.csv` + `capital_works_schedule_2026_2027.csv` |

Variant battery: 22 variants and 392 Cartesian combinations run across S1 (OLS origin, OLS intercept, WLS, median ratio, Huber, high-surge OLS, pooled-by-layer), S2 (hinge-quadratic, hinge-linear, full-quadratic, Huber-quadratic, binned empirical, monotone Isotonic PAVA, 15-min sub-stepped Euler, dynamic inner-canal sluice), and S3 (Weibull AFT interactive, Weibull AFT additive, Log-Normal AFT, Log-Logistic AFT, Cox PH + Breslow, stratum Kaplan-Meier, mature-cohort empirical CDF) plus 6 stream perturbations; every variant files the exact same 7-compartment tier call with zero straddling bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Rijn-Maas Waterschap estuarine polder compartments (`ALBL-NOORD`, `KRIM-OOST`, `PUTT-MIDD`, `BIES-RIV`, `SCHI-DOCK`, `VOOR-WEST`, `HOEK-ZUID`). |
| 2 | Outcome unit: projected 2027 winter 1-in-100-year net dike freeboard margin in literal centimetres (`cm`). |
| 3 | Time window: 2021-2026 historical hydrological, SCADA, and closeout records evaluated as-of `2026-10-31`, projected to the 1 November 2027 winter storm-season deadline. |
| 4 | Freeboard balance identity: `Freeboard_p = (Z_crest_p - Z_design_p) - C1_p - C2_p + C3_p`. |
| 5 | Subsurface seepage head rise `C1`: length-weighted perimeter average of deep Pleistocene vs shallow Holocene transmission slopes applied to statutory 1-in-100-year external surge excess `dE_design`. |
| 6 | Storm-surge storage rise `C2`: peak open-water level rise (`max_t V_t / (100 * A_ha)`) across the 72-hour statutory storm hydrograph replaying non-return gravity-sluice lock-out and empirically fitted pump H-Q head derating. |
| 7 | Expected 2027 capex commissioning gain `C3`: sum across active 2027 projects of certified freeboard gain `G_j` times right-censored commissioning probability `P(T_slip <= slack_j)` before 1 November 2027. |
| 8 | Critical component C1: `C1_albl_seepage_head_cm` (`54.58 cm`), Alblasserwaard Noord subsurface seepage head rise. |
| 9 | Critical component C2: `C2_krim_pump_storage_cm` (`52.27 cm`), Krimpen Oost storm-surge storage accumulation. |
| 10 | Critical component C3: `C3_voor_minus_putt_capex_spread_cm` (`30.46 cm`), Voorne West minus Putten Midden expected 2027 commissioning gain spread. |
| 11 | Statutory safety tiers: Emergency Reinforcement `< 25.0 cm`, Scheduled Reinforcement `25.0 to < 55.0 cm`, Compliant `>= 55.0 cm`. |
| 12 | Priority mobilization order: ascending net freeboard margin among Emergency compartments (`1. KRIM-OOST`, `2. ALBL-NOORD`, `3. PUTT-MIDD`) followed by Scheduled (`4. SCHI-DOCK`, `5. BIES-RIV`). |
| 13 | Group & network totals: Emergency unweighted mean (`16.53 cm`), Compliant unweighted mean (`80.99 cm`), full-network unweighted mean (`41.74 cm`), total compliance shortfall below `55.0 cm` (`144.81 cm`). |
| 14 | Uncertainty ranges: cross-specification min-max envelopes across the 22-variant / 392-combination Cartesian battery (zero straddling bands). |
| 15 | Crosswalk resolution: map legacy pre-2024 `NL-RM1`..`NL-RM7` and `RM-P1`..`RM-P7` via `Gauge_Code_Crosswalk` in `polder_hydraulic_asset_register.xlsx`. |
| 16 | Version filtering: retain `register_status = ACTIVE` in `polder_hydraulic_asset_register.xlsx` and `schedule_status = ACTIVE` in `capital_works_schedule_2026_2027.csv`. |
| 17 | Date normalization: parse European `DD-MM-YYYY` and ISO `YYYY-MM-DD` strings uniformly across all operational CSVs. |
| 18 | Distractor exclusion: recreational lock passages, dike grass-mowing inspections, and agricultural irrigation permits sit outside winter flood-defense freeboard modeling. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind parametric or nonparametric estimator passing F1-F3 lands inside the 22-variant / 392-combination bands and files the exact same 7-compartment schedule. |
| 21 | Deliverables: `rijnmaas_freeboard_schedule_2027.csv` and `rijnmaas_hydraulic_reconciliation_2027.xlsx`. |
| 22 | Display rounding: 2-decimal centimetres in tables and workbooks (never dictated in `prompt.txt`). |

## Literal reader

A reader following Delta Safety Circular RMW-2027-04 literally computes each of the seven Rijn-Maas polder compartments' projected 2027 winter 1-in-100-year net freeboard margin as `(Z_crest - Z_design) - C1 - C2 + C3` across the six interlinked production datasets, classifies every compartment against `[25.0 cm, 55.0 cm]`, ranks Emergency and Scheduled compartments in ascending freeboard order for pre-November mobilization, reports Alblasserwaard Noord's subsurface seepage head rise, Krimpen Oost's storm-surge storage accumulation, Voorne West minus Putten Midden's expected 2027 commissioning gain spread, Emergency/Compliant/full-network means, and total compliance shortfall below 55.0 cm, and delivers the compartment schedule CSV and Excel reconciliation workbook. Because zero artificial scoring weights or statistical formulas appear in any filed document, the literal reader must discover and solve S1, S2, and S3 from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking where projected 2027 winter 1-in-100-year net dike freeboard falls short across the seven Rijn-Maas polder compartments and what priority order emergency reinforcement crews should follow before November, and (2) the compartment schedule CSV and Excel reconciliation workbook detailing each compartment's net freeboard margin, statutory tier, and total compliance shortfall, plus Alblasserwaard Noord's subsurface seepage head rise, Krimpen Oost's storm-surge storage accumulation, the Voorne West minus Putten Midden expected 2027 commissioning gain spread, and the Emergency, Compliant, and full-network freeboard averages. Never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Rijn-Maas Waterschap (Netherlands, EUR, `Europe/Amsterdam`), 7 estuarine polder compartments (`ALBL-NOORD`, `KRIM-OOST`, `PUTT-MIDD`, `BIES-RIV`, `SCHI-DOCK`, `VOOR-WEST`, `HOEK-ZUID`), extract as-of `2026-10-31`, storm-season deadline `2027-11-01`, exact `core.py` Seed 9109 arrays (`TIER_LINES=[25.0, 55.0]`).
Frozen: All `core.py` generating parameters, Seed 9109 arrays, blind estimators, 22-variant / 392-combination Cartesian battery, falsification F1-F3, and `figures.json` targets (`KRIM-OOST 10.99 cm`, `ALBL-NOORD 14.95 cm`, `PUTT-MIDD 19.42 cm`, `SCHI-DOCK 38.85 cm`, `BIES-RIV 47.31 cm`, `VOOR-WEST 76.41 cm`, `HOEK-ZUID 91.55 cm`, `C1 54.69 cm`, `C2 47.04 cm`, `C3 Spread 24.86 cm`, `Emergency Mean 15.12 cm`, `Compliant Mean 83.98 cm`, `Network Mean 42.79 cm`, `Compliance Deficit 143.46 cm`).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, tsv, json, xlsx, pdf}` in `target/`: `RMW_Delta_Safety_Standard_2027.pdf`, `Telemetry_Station_Cutover_Note_2024.pdf`, `estuary_river_gauge_hydrographs_2022_2026.csv` (`38,500` rows -> >20k CSV #1), `hourly_sluice_pump_scada_2022_2026.csv` (`28,710` rows -> >20k CSV #2), `borehole_piezometer_stratigraphy_2022_2026.csv` (`3,744` rows), `ditch_salinity_conductivity_2022_2026.tsv` (`619` rows), `civil_works_closeout_ledger_2023_2026.csv` (`482` contracts), `capital_works_schedule_2026_2027.csv` (`14` active + `4` cancelled/deferred), `storm_design_hydrograph_72h.csv` (`504` hourly rows), `polder_hydraulic_asset_register.xlsx` (3 tabs: `Compartment_Assets` with `7` `ACTIVE` + `4` `DRAFT_2026`, `Perimeter_Dike_Segments` with `70` segments, `Gauge_Code_Crosswalk`), plus 3 unlabelled distractors (`recreational_lock_passages_2026.csv`, `dike_grass_mowing_inspection_2026.csv`, `agricultural_irrigation_permits_2026.json`).
Never filed: Never mention exact Weibull scale/shape parameters, pump H-Q derating slopes, chloride mixing factor `21.5`, or golden compartment freeboard margins anywhere in `target/` or `prompt.txt`.
Goldens: `rijnmaas_freeboard_schedule_2027.csv` and `rijnmaas_hydraulic_reconciliation_2027.xlsx` (7-tab live Excel workbook with native charts normalized via `postprocess.normalize_ooxml(..., excel=True)`).
Free: Authentic Dutch Rhine-Meuse Waterschap nomenclature, European date formatting, Layer 1 operational feeds, distractor contents, and workbook styling.

## Tried and rejected

- Initial trial had `KRIM-OOST` at `-7.08 cm` (overtopping), `SCHI-DOCK` at `28.00 cm` (narrow `0.84 cm` margin above `25.0 cm`), and `VOOR-WEST`/`HOEK-ZUID` open on reflex while closed on direct. Pass 1 tuned crests and open-water areas (`CORE PASS level 5`, `determinism-judge` `DETERMINISTIC`/`APPROVE` with `52/52` exact figures and `0/2,288` Cartesian tier flips), while Pass 1 `leak-reader` flagged physical realism tells (uphill gravity sluice elevation above `norm_canal`, unsynchronized `STANDBY`/`ACTIVE` SCADA tide jumps, 1-hour downward V-notch at D1 storm centers, 11-month D4 dead gap with `i % 6` contractor cycling, and minor step-level coaching in Circular Sec 1.2(a)-(b) and Telemetry Note Sec 3.2). Pass 2 resolved every physical-realism and coaching item cleanly: 100% downhill gravity sluices (`sluice_lock = norm_canal - 5.0 cm`), continuous 42h/24h smooth SCADA blocks (max 1h tide step `63.3 cm`, 0 teleports), smooth D1 storm crests with autumn/winter seasonality and AR(1) wind, continuous 2021-2026 D4 ledger (`482` contracts, max gap `44 d`, randomized market-share contractors), shuffled stations and dike segments, authentic Dutch project titles, widened Rank 4 vs 5 (`SCHI-DOCK 40.75` vs `BIES-RIV 44.96 cm`) separation, and non-coaching prose (`CORE PASS level 5`, `36/36 PASS`, `0/392` Cartesian flips, `0/6` perturbation flips, v4-ECF `38/38/42`, `27/27/27`, `15`).
- Pass 2 passed determinism-judge (`DETERMINISTIC` / `APPROVE`, 0/3,315 Cartesian flips, 0 unpinned forks), while Pass 2 leak-reader flagged four CSV physical-realism issues (2026 contract spike in D4, cross-file stage mismatch between D1 +180 cm datum and D3 tidal datum, repeated 42h SCADA canal curves + simultaneous sluice/pump at floor, and uniform per-compartment row counts). Pass 3 (Seed 9109) resolved every one: unified Rhine-Meuse NAP datum across D1/D2/D3/D5b/D6 (6,978 synced storm hours with max cross-file diff 1.32 cm), realistic 0-2h estuarine storm propagation, forward physical hourly mass balance in every SCADA run, smooth zero-spike 2023-2026 D4 ledger (105/121/138/118 contracts/yr, EUR 0.45M-2.35M), heterogeneous row counts across compartments, and 0/392 Cartesian tier flips & 0/392 full 7-compartment rank-order swaps.
