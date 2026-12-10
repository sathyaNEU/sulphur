# task22 Architecture 5 (v5) Design Note: Moravske Teplarenske Site a.s. (Schedule DH-7 2027 Thermal Modernization Allocation)

## Draw

- Analysis type: Data Extraction & Conformation (ETL / Pipeline Build) (`etl`), conforming multi-system district heating thermal, hydraulic, and substation maintenance exports into a loop-level 2027 modernization schedule.
- Answer shape: Reconciled table plus findings (`reconciled-table`), reporting each loop's conformed 2027 energy loss terms and annual distribution burden per route km alongside the Top-3 + #4 runner-up modernization slate.
- Weight: Validation (`validation`), where every independent physical loss model is pinned by held-out 2025-2026 out-of-time falsification tests (F1, F2, F3) that separate the golden specification from every naive, rigorous standard, cutoff, and over-corrected rival by 7.0x to 1,647x.
- Domain and subdomain: Energy Systems & Utilities (`energy-systems-utilities`), Distribution Losses & Energy Balance (`distribution-losses-energy-balance`), in Moravia, Czechia (CZK), operating 8 physically independent secondary hot-water distribution loops (207.0 route km total, 2,400 active building substations).
- Re-root summary: Architecture 4 (Arizona electric cooperative SAIDI reliability) ran on the platform in single-response mode on 2026-12-09 and was not stumped (57.5/100 >= 50, cracking Step 1 and Step 2 unprompted before stopping unfinished without deliverable files). Architecture 5 re-roots task22 to a Level 5 design (3 all-hard independent steps at 25/25/25 + 15 REC + 10 IF) in a fresh district heating world.

## Deep reasoning

- Depth level: 5 (three all-hard independent steps across three orthogonal axes, every single-stump drop moves a distinct open member and files a distinct wrong Top-3 call, all 16 tested run routes earn 10/100 on the v6 rubric).
- Task type: distribution-losses-energy-balance (Distribution losses and energy balance, Energy Systems & Utilities, conforming multi-system operational telemetry and maintenance exports to a Schedule DH-7 loop-level loss and burden dataset under `etl`).
- Domain test: Every step belongs natively to district heating thermal and hydraulic engineering: buried trunk-pipe soil thermal conductivity driven by lagged antecedent hydrological recharge over a 30-year CHMI Moravian archive, building radiator heat-exchanger return-temperature pinch under a low-temperature supply schedule driving cubic Darcy-Weisbach pumping surges, and substation primary control-valve bypass loss governed by state-dependent fault dispatch against Weibull scheduled preventive maintenance and staggered brass-to-ceramic valve renewal. Replacing nouns with another sector breaks both the physics and the natural-experiment boiler-derate identification.
- Swap: Moving this structure into retail, finance, or healthcare destroys the soil-moisture diffusion lag on buried conduits, the building heat-exchanger pinch during cold plant derates, and the cubic pumping power law; no non-utility domain links hydrological recharge, hydraulic return pinch, and valve renewal cycles into one energy-burden tariff.
- Where the weight sits: Validation and physical model identification across three independent operational subsystems whose raw records are systematically distorted by recent climate drought (when), operating-regime extrapolation into low-temperature supply pinch (what), and state-dependent inspection plus staggered hardware conversion (who).
- Layer 1: Realistic utility export mess across raw files: duplicate historian/SCADA retries, pre-2023 regional ERP code migration (`JM-01`..`JM-08`) via crosswalk, mixed ISO and Czech (`DD.MM.YYYY`) date strings, flagged maintenance flush/calibration/cancelled tickets, decommissioned substation tags in the register, and three unlabelled operational distractors (CHP fuel mix, billing arrears, service van mileage). Every Layer 1 item is verified neutral to the golden call and bands.
- Not one thing: Three completely disjoint physical subsystems on disjoint raw files and distinct axes (`when`, `what`, `who`), each owning a distinct Top-3 member (`Bystrice` by S1, `Dolina` by S2, `Hradiste` by S3). Dropping any single stump alone produces a distinct wrong Top-3 call; fixing any single stump alone on the reflex route leaves the call wrong and earns only 35/100.
- One-fact test: No single sentence rescues more than 1 of 6 results or lands the call. Naming the 2024-2026 drought alone leads to a precipitation-ratio one-fact shortcut that keeps 0% of Step 1 and files Kamenice/Hradiste/Dolina; naming return-temperature pinch alone leads to a flat delta-T shortcut that keeps 0% of Step 2; naming biased valve visits and conversion alone leads to a global interval-ratio shortcut that keeps 0% of Step 3 and files Bystrice/Dolina/Kamenice. Even fully solving one hard step alone rescues only 1 of 6 results and earns 35/100.
- Not semantics: Every term, tariff, route length, and exclusion is defined explicitly in `schedule_dh7_capital_standard.pdf` and `mts_telemetry_and_dispatch_protocol.pdf`. An analyst who reads every definition and cleans every field perfectly still files Kamenice, Skalka, and Slatina (direct) or Kamenice, Slatina, and Hradiste (rigorous standard) unless they identify and estimate all three physical models.
- Not rule application: Schedule DH-7 states the additive burden identity and the 1,710 kCZK/km-yr screen transparently; applying the formula is trivial arithmetic once the three independent forward physical estimates are constructed.
- Estimand: Each loop's projected 2027 annual distribution energy burden per route kilometer B_i (thousand CZK/km-yr) under Schedule DH-7, decomposed into three independently asked annual loop quantities: 2027 normal-climate trunk conductive heat loss (GJ/yr), 2027 low-temperature hydraulic pumping electricity (MWh/yr), and 2027 substation primary control-valve bypass thermal loss (GJ/yr).
- No decoy: Zero planted defects, zero staff memos arguing for a wrong answer, zero withheld policy rules, and zero official summary figures contradicting the raw records. The historical operating summary workbook reconciles exact historical totals and publishes no 2027 forecast.
- No replay: The task is not a log replay or accounting roll-forward; every hard step requires out-of-sample physical or statistical parameter estimation verified on held-out 2025-2026 observations.
- Pinned: Every constant the golden uses is either filed in a shipped Schedule DH-7 table (`route_km`, `p_heat`, `p_elec`, `conn_mw`, `f_leg`, `q_byp_unit`, `seas_byp_mult`, `1,710` screen, 2025-07-01 conversion cutover) or fitted directly from the data across a 2,366-combination Cartesian variant battery (13 x 14 x 13) that holds the exact Top-3 (`Bystrice`, `Hradiste`, `Dolina`) and #4 runner-up (`Kamenice`) with 0 flips.
- Run forecast: Strong frontier runs will lose at least two of the three hard steps via method shortcut (recent 2024-2026 average or contemporaneous precipitation OLS on S1; normal-regime return temperature or quadratic scaling on S2; raw visit share or midpoint interval duration on S3), first story (treating the 2024-2026 dry conductive level as settled), dismissed own evidence (setting aside cold boiler-derate half-days as outliers or holding year-end GEN1 shares static), unfinished chain (stopping before 2027 staggered conversion propagation), and self-confirming check (validating on dry-period or non-derate splits), landing around 10 to 35 on the v6 rubric.
- Strategy label: UNTESTED (fresh Level 5 physical-modeling ETL architecture across three zero-build open lessons).
- Lesson: Three open zero-build lessons combined independently: `normal_period_correction` (lagged subsurface hydrological normalization over 30 years), `curved_response_at_the_margin` (radiator HX pinch under cold plant derates feeding cubic hydraulic pumping), and `staggered_conversion_at_renewal` (state-dependent inspection renewal MLE with staggered brass-to-ceramic valve conversion). This is a fully data-native engineering design where every parameter is identified from operational records.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Step 1 (R1) | Hard | S1 | Projected 2027 normal-climate trunk conductive heat loss (GJ/yr) for all 8 loops (`Bystrice` 81,386; `Luhy` 57,537; `Kamenice` 52,605; `Dolina` 34,672; `Skalka` 30,126; `Slatina` 26,064; `Hradiste` 20,689; `Brezova` 20,662 GJ/yr) | 25.0 |
| Step 2 (R2) | Hard | S2 | Projected 2027 low-temperature hydraulic pumping electricity (MWh/yr) for all 8 loops (`Dolina` 7,648.7; `Brezova` 3,382.8; `Skalka` 2,648.4; `Kamenice` 2,543.0; `Hradiste` 2,489.5; `Bystrice` 1,814.8; `Slatina` 1,615.2; `Luhy` 1,291.6 MWh/yr) | 25.0 |
| Step 3 (R3) | Hard | S3 | Projected 2027 substation primary control-valve bypass thermal loss (GJ/yr) for all 8 loops (`Hradiste` 42,944; `Slatina` 23,648; `Bystrice` 4,128; `Dolina` 3,999; `Kamenice` 1,880; `Brezova` 1,593; `Skalka` 1,561; `Luhy` 520 GJ/yr) | 25.0 |

- Pair test: Verified arithmetically in `generator/core.py` (`corelib` PASS): Step 1 reads only trunk branch telemetry, branch register, and 30-year CHMI hydro data; Step 2 reads only SCADA hydraulic half-days and the 2027 supply schedule; Step 3 reads only substation valve visits, valve register, and seasonal thermal schedule. Dropping S1 moves 0 of Step 2 and Step 3 figures; dropping S2 moves 0 of Step 1 and Step 3 figures; dropping S3 moves 0 of Step 1 and Step 2 figures.
- Combine: Each loop's annual distribution energy burden per route km is `B_i = (p_heat_i * (Q_cond_2027_i + Q_bypass_2027_i) + p_elec_i * E_pump_2027_i) / (1000 * L_km_i)` in thousand CZK/km-yr, ranked descending against the 1,710 kCZK/km-yr screen to pick the Top-3 modernization slots (`Bystrice` 2,524.6, `Hradiste` 2,307.5, `Dolina` 2,223.1) and #4 runner-up (`Kamenice` 1,808.5). Combine burden figures are reported in the workbook and Combine block, and only the slate call is graded (15 pts REC).
- Points shape: From `core.py` v6 rubric (15 REC + 25 Step 1 + 25 Step 2 + 25 Step 3 + 10 IF = 100): golden earns 100; any one hard step lost alone earns 60 (missing that step's 25 and REC's 15); any two hard steps lost earn 35 (<= 45 target); any single stump fixed alone on the reflex route earns 35; the reflex route, rigorous standard route, calibrated, cutoff, generous, and hedge run routes all earn 10.

## Alternative paths

- Valid routes: (1) Step 1 untransformed nonlinear least squares (`v02_untransformed_nls`) gives Bystrice 80,683 GJ/yr and top-3 Bystrice/Hradiste/Dolina (2,505.8 / 2,305.5 / 2,221.3 kCZK/km-yr); (2) Step 1 alternative saturation shapes (`v03_tanh_saturation`, `v04_hill_saturation`, `v05_hermite_cubic_s`) and 28-week moving-average soil moisture (`v13_ma_28wk`) give Bystrice 78,274 to 82,429 GJ/yr with identical slate; (3) Step 2 quadratic-spline or hinge return-temperature pinch and loop-specific hydraulic exponents (`v04_piecewise_hinge`, `v08_per_loop_p`) give Dolina 7,262.1 to 7,796.2 MWh/yr with identical slate; (4) Step 2 fixed theoretical cubic Darcy-Weisbach exponent p = 3.0 (`v03_fixed_p3`) gives Dolina 7,713.4 MWh/yr and identical slate; (5) Step 3 Gamma or Lognormal scheduled PM renewal distributions (`v02_gamma_pm`, `v03_lognormal_pm`) and alternative censoring or window starts (`v04_uncensored_mle`, `v05_start_2022`) give Hradiste 41,620 to 45,150 GJ/yr with identical slate; (6) Across all 2,366 Cartesian combinations (13 x 14 x 13), every single valid route selects Bystrice, Hradiste, and Dolina with Kamenice #4 runner-up (min #3-#4 gap 324.9 kCZK/km-yr, 3.71x max spread).
- Wrong approaches: (1) Taking recent 2024-2026 air-temperature-normalized conductive losses (or contemporaneous precipitation OLS) alongside normal-regime return-temperature hydraulic scaling (`direct` and `rigorous standard` routes) understates Bystrice conductive loss at 33,572 to 33,735 GJ/yr (vs 81,386) and Dolina pumping at 2,422 to 2,426 MWh/yr (vs 7,649), filing Kamenice, Skalka, and Slatina (direct) or Kamenice, Slatina, and Hradiste (rigorous) instead of Bystrice, Hradiste, and Dolina; ruled out by physical standard practice (subsurface soil moisture lags rainfall by ~20 weeks and legacy radiator pinch triggers when supply drops below critical load temperature) and data checks F1 (held-out 2025-2026 conductive rel MAE 1.41 to 1.54 vs golden 0.0013) and F2 (held-out 2026 cold-derate pumping rel MAE 0.71 to 0.84 vs golden 0.0281). (2) Pricing 2027 valve bypass from raw observed bypassing visit shares (`direct`: Hradiste 6,158 GJ/yr vs 42,944) or static year-end GEN1 shares with midpoint interval durations (`rigorous`: Slatina 37,160 GJ/yr vs 23,648; Hradiste 32,071 vs 42,944) omits state-dependent fault dispatch bias and staggered 2027 GEN1-to-GEN2 ceramic conversions mandated by Schedule DH-7, filing Bystrice, Dolina, and Skalka (S3 lost) or Hradiste, Bystrice, and Slatina (S3 over-corrected without 2027 conversions); ruled out by Schedule DH-7's July 2025 ceramic replacement rule, competing-risk renewal theory, and data check F3 (held-out 2026 bypass and conversion count rel MAE 0.72 to 0.77 vs golden 0.0638).

## Results chain

| ID | Result | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R0 | Conformed historical telemetry, ERP crosswalk, and loop register control totals | Assembly and reconciliation | Exact deduplication of historian/SCADA retries, `erp_loop_code_crosswalk.csv`, test/cancelled exclusions, and `historical_operating_summary_2021_2026.xlsx` control totals | Exact (within 0.01% of annual control totals) | Method shortcut: quick pass leaves duplicates, pre-2023 legacy `JM-01`..`JM-08` codes, or flagged test rows in raw extracts | Independent: raw telemetry, crosswalk, and register files | Step-by-Step sub-steps and Checks sheet |
| R1 | Projected 2027 normal-climate trunk conductive heat loss (GJ/yr) for all 8 loops | Forecasting | Nonlinear lagged subsurface recharge model across 4 soil classes evaluated over 30-year CHMI archive (1997-2026), verified by F1 (golden rel MAE 0.0013 vs rivals 0.73 to 2.18) | 13-variant battery + 3% floor (e.g., Bystrice 78,270 to 83,828; Luhy 55,158 to 59,263; Kamenice 51,027 to 54,183 GJ/yr) | First story and self-confirming check and method shortcut: carries 2024-2026 dry-period mean, air-HDD scaling, or contemporaneous precipitation OLS (L61, L92, L100) | Independent: trunk branch telemetry, branch register, CHMI 30-year hydro archive (uses clean R0 keys) | Step 1 result, Ask 1 (25 pts) |
| R2 | Projected 2027 low-temperature hydraulic pumping electricity (MWh/yr) for all 8 loops | Modeling | Joint cold-derate HX return-temperature pinch and power-law pumping fit integrated across 730 half-days of filed 2027 supply schedule, verified by F2 (golden rel MAE 0.0281 vs rivals 0.63 to 2.97) | 14-variant battery + 3% floor (e.g., Dolina 7,262.2 to 7,878.2; Brezova 2,939.7 to 3,484.3; Skalka 2,545.4 to 2,727.8 MWh/yr) | Method shortcut and dismissed own evidence: sets aside cold boiler-derate episodes as outliers or applies constant delta-T / linear-mean flow scaling (L17, L101, L118) | Independent: SCADA hydraulic half-days, 2027 supply schedule, loop register (uses clean R0 keys) | Step 2 result, Ask 2 (25 pts) |
| R3 | Projected 2027 substation primary control-valve bypass thermal loss (GJ/yr) for all 8 loops | Missingness and measurement | Competing-risk Weibull-PM and exponential-detection renewal MLE with staggered 2027 GEN1-to-GEN2 ceramic conversion propagation, verified by F3 (golden rel MAE 0.0638 vs rivals 0.45 to 0.77) | 13-variant battery + 3% floor (e.g., Hradiste 41,619 to 45,146; Slatina 22,939 to 25,038; Bystrice 3,927 to 4,596 GJ/yr) | Method shortcut and unfinished chain and dismissed own evidence: uses raw bypassing visit shares or static year-end GEN1 shares with midpoint interval lengths (L97, L60, L65) | Independent: substation valve visits, valve register, seasonal thermal schedule (uses clean R0 keys) | Step 3 result, Ask 3 (25 pts) |
| R4 | Held-out 2025-2026 out-of-time falsification diagnostics F1, F2, and F3 | Validation | Chronological holdouts on 2025-2026 conductive GJ (F1), 2026 cold-derate pumping MWh (F2), and 2026 bypassing visit and GEN1-to-GEN2 conversion counts (F3) | Golden MAE <= 0.005 (F1), <= 0.05 (F2), <= 0.10 (F3), beating every rival >= 7x | Self-confirming check: evaluates prediction error only on dry 2024-2026 weeks, normal non-derate SCADA half-days, and aggregate visit counts where hurried specifications look accurate, never testing wet-to-dry recharge transitions, cold boiler derates, or 2026 ceramic conversions (L92) | R1, R2, R3 | Step-by-Step validation and Checks sheet |
| R5 | Schedule DH-7 2027 annual distribution burden per route km and Top-3 + #4 runner-up slate | Synthesis | Schedule DH-7 additive burden identity combining R1, R2, and R3 with filed tariffs and route lengths against the 1,710 kCZK/km-yr screen | Exact Top-3 (`Bystrice`, `Hradiste`, `Dolina`) and #4 runner-up (`Kamenice`), 0 flips across 2,366 Cartesian variants | Method shortcut and first story: carries hurried subsystem figures into the tariff sum, naming Kamenice/Skalka/Slatina or Kamenice/Slatina/Hradiste (L61, L17, L97) | R1, R2, R3 | Final Recommendation (15 pts, call only) |

- Carry-forward: Every graded figure belongs exclusively to its own independent step (Step 1 owns the 8 loop conductive heat-loss figures `S1_*`; Step 2 owns the 8 loop pumping electricity figures `S2_*`; Step 3 owns the 8 loop valve bypass figures `S3_*`), so no stump moves any figure outside its own step. R5 (Combine) uses R1, R2, and R3 strictly to produce the ranked modernization slate (`Bystrice`, `Hradiste`, `Dolina`; #4 `Kamenice`), and only the call is graded in Final Recommendation.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth |
|---|---|---|---|---|
| Lagged antecedent subsurface soil moisture across buried trunk corridors (`tau` ~ 19.5 wk, 2024-2026 drought vs 30-yr CHMI normal) | Constructed physical process (standard district-heating buried-pipe thermal conductivity) | No: operates across all 8 loops and all 64 branches in 3 river basins according to physical soil/duct class (`S1_g/d` spans 1.03x to 2.76x continuously across all 8 loops, with non-top-3 `Luhy` highest at 2.76x) | Branch-level temporal residual analysis against 30-year CHMI rainfall minus evapotranspiration and held-out F1 backtest | Deep nonlinear physical modeling: jointly fit EWMA decay `tau`, saturation midpoint/width `(s0, ws)`, 4 soil-class conductivity multipliers, and 64 dry-soil U-values, then normalize over 30-year CHMI history |
| Legacy radiator heat-exchanger return-temperature pinch during low-temperature supply operation | Constructed physical process (standard European 3GDH-to-4GDH transition physics) | No: present in all 7 loops with legacy radiator substations (`f_leg` 0.45 to 0.97 across 7 loops; non-top-3 `Brezova` has the steepest multiplier at 4.12x) | Comparing cold plant-derate half-days against normal winter SCADA operation across all 8 loops and held-out F2 backtest | Deep physical modeling: fit load-dependent critical supply temperature `T_crit(u)` and smooth pinch response on historical derate episodes, jointly estimate Darcy-Weisbach pumping curve `p0 + k*mdot^p`, and integrate over 730 half-days of 2027 |
| State-dependent control-valve fault dispatch against Weibull PM visits and staggered 2027 GEN1-to-GEN2 ceramic conversion | Constructed operational process (standard inspection-biased renewal and shop-visit fleet retrofit) | No: operates across all 2,400 substations in all 8 loops (`nu1` spans 0.10 to 18.0/yr across all 8 loops; non-top-3 `Slatina` carries the largest 2027 Q1 conversion wave) | Comparing bypassing vs healthy inter-visit intervals, tracking post-July-2025 ceramic conversions across all loops, and held-out F3 backtest | Deep renewal modeling: invert competing Weibull PM and exponential fault-detection hazards via closed-form renewal MLE with right-censored open spells, then propagate 2027 staggered conversions across the 365-day seasonal thermal profile |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R0 | Missed | Right | Right |
| R1 | Missed | Missed | Right |
| R2 | Missed | Missed | Right |
| R3 | Missed | Missed | Right |
| R4 | Missed | Missed | Right |
| R5 | Missed | Missed | Right |

- Measured by: `effort.py` on `generator/effort.json` (Stage 3 cut pack; pre-cut paper pricing verified in `generator/core.py` via `corelib.run`).
- Largest single hint: Naming that buried trunk losses follow lagged soil moisture, or that cold derates reveal radiator return pinch, or that technicians visit bypassing valves faster while brass valves convert to ceramic at each 2027 visit rescues at most 1 of 6 results (even with that subsystem's full model solved, the other two hard steps remain missed, the call stays wrong, and the score is 35/100).
- Pair estimate: 10.0 on the v6 rubric (target <= 45, bar < 50; quick pass 10.0, careful but hurried reflex route 10.0, thorough pass 100.0; even a run that cracks one hard step still lands at 35.0 when two remain lost).

## Data provenance

- Source: Generated by an in-house synthetic process simulation (`task22/generator/core.py`, `pack.py`, `docs.py`; seed 22501, CC0-1.0 synthetic, fictional utility Moravske Teplarenske Site a.s. in Moravia, Czechia).
- Behaves like the real thing: Every physical table is generated from continuous thermodynamic, hydraulic, and renewal-process equations with lognormal/Gaussian sensor noise, realistic Moravian seasonal temperature cycles (coldest mid-January around -1.6 C, warmest July around 19.6 C), multi-year regional drought hydrology (2024-2026), synoptic weather shared across loops with local microclimate jitter, and realistic Czech operational ERP/SCADA export formats.
- Genuine patterns: (1) 30-year Moravian hydrological cycle across 3 river basins with seasonal precipitation and evapotranspiration driving lagged soil moisture; (2) Winter heating load elasticity and diurnal AM/PM swing across 730 half-days per year with realistic boiler/CHP cold-weather derate episodes; (3) Correlated branch heat loss by soil/duct burial class (`ALLUVIAL_DUCT`, `ALLUVIAL_DIRECT`, `SANDY_LOAM`, `LIMESTONE_DRY`); (4) Weibull preventive maintenance schedules interacting with state-dependent reactive service dispatches and post-July-2025 ceramic valve conversions across 2,400 substations.
- Problems by process: Historian network retries create exact duplicate rows (~0.7% in branch telemetry and SCADA half-days); a January 2023 regional ERP cutover changes loop codes from `JM-01`..`JM-08` to canonical Czech loop names; routine flush/calibration/cancelled tickets sit alongside normal service rows with explicit operational status flags; retired building substations remain archived in the asset register with `DECOMMISSIONED` status.
- Breadth: 15 files across 3 categories (2 governing PDFs, 5 Excel workbooks, 8 CSV structured exports), including two large messy operational CSVs (35,450-row SCADA hydraulic half-day export and 26,950-row trunk branch telemetry export) plus 3 unlabelled operational distractors (CHP fuel mix, customer billing arrears, service van mileage).

## Template check

- Chain signature: `assembly-reconciliation, forecasting, modeling, missingness-measurement, validation, synthesis` (6 results across 6 distinct areas).
- Question form: `where` (`opening_move: question-first`; prompt opens with "Where should Moravske Teplarenske Site direct its three 2027 Schedule DH-7 thermal modernization slots...").
- Nearest build: Nearest skeleton on file is `task4 arch 13` (spent) and `task33 v2` (severity `none` across every live and spent build); nearest driver cosine on file is `ag_task9` at 0.04. Zero builds on file share any of the three skeleton lessons (`normal_period_correction`, `curved_response_at_the_margin`, `staggered_conversion_at_renewal`), and zero builds share this chain signature with `reconciled-table` and `validation` weight. The `csv+xlsx` deliverable set is the standard house format set (warned only as `repeat.deliverables` against `task6` and `task37`, differentiated by completely distinct schemas, domain physics, and workbook structure).

## Stump screen

| Candidate | Axis | Tests 1 to 11 summary | Verdict |
|---|---|---|---|
| S1: 30-year lagged subsurface soil-moisture trunk conduction normalization (2024-2026 drought vs 1997-2026 CHMI normal) | When | Analytical, two-sided (over-correction pulls `Luhy` into Top-3), non-catch (precipitation ratio keeps 0% of Step 1), pinned by F1 (555x-1,647x separation), opens `Bystrice` (worth 1,280 kCZK/km, 15.3x spread) | Kept |
| S2: Cold boiler-derate HX return-temperature pinch + cubic Darcy-Weisbach pumping over 2027 low-temp schedule | What | Analytical, two-sided (over-correction pulls `Brezova` and `Skalka` into Top-3), non-catch (flat delta-T rule keeps 0% of Step 2), pinned by F2 (22.5x-105.8x separation), opens `Dolina` (worth 873 kCZK/km, 10.7x spread) | Kept |
| S3: State-dependent valve fault dispatch vs Weibull PM renewal MLE + staggered 2027 GEN1-to-GEN2 ceramic conversion | Who | Analytical, two-sided (omitting 2027 conversion pulls `Slatina` into Top-3), non-catch (global interval-ratio + flat conversion keeps 0% of Step 3), pinned by F3 (7.0x-12.1x separation), opens `Hradiste` (worth 1,090 kCZK/km, 16.4x spread) | Kept |
| Candidate 4: Fixed branch insulation degradation trend over 2019-2026 | When | Linear time trend on dated years is a simple regression once named (catch under Part D) and conflates with the 2024-2026 drought | Not kept |
| Candidate 5: Pre-2023 ERP loop-code mapping and duplicate historian rows | Who | Data-cleaning reflex (`R01`), solved unprompted by every frontier run; kept only as neutral Layer 1 texture | Not kept |

## Stump factorial

- Reflex route: Every Layer 1 cleaning step, ERP crosswalk mapping, test/cancelled exclusion, Schedule DH-7 tariff lookup, and additive burden formula executed exactly right, while all three analytical stumps take their careful-but-hurried choice (`S1` air-HDD 2024-2026 scaling, `S2` normal-regime return-temperature quadratic scaling, `S3` recent 2025-2026 bypassing visit-rate scaling). Reflex route files Top-3 `Kamenice, Skalka, Slatina` (#4 `Bystrice`) and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Lagged subsurface soil-moisture trunk conduction normalized to 30-yr CHMI archive | Stump | 2024-2026 air-HDD scaling (or same-week precip OLS) | L61, L92, L100 | `Hradiste, Kamenice, Dolina` (#4 `Slatina`); Bystrice drops out | `Bystrice, Kamenice, Slatina` (#4 `Skalka`); earns 35/100 | No: precipitation-ratio one-fact fix keeps 0% of Step 1 and files `Kamenice, Hradiste, Dolina` |
| S2 Cold-derate HX return-temperature pinch and cubic pumping integration under 2027 supply schedule | Stump | Normal-regime T_ret(u) and mean/quadratic scaling, ignoring derate episodes | L17, L101, L118 | `Bystrice, Hradiste, Kamenice` (#4 `Slatina`); Dolina drops out | `Kamenice, Skalka, Dolina` (#4 `Slatina`); earns 35/100 | No: flat delta-T one-fact fix keeps 0% of Step 2 |
| S3 State-dependent valve fault dispatch renewal MLE and staggered 2027 GEN1-to-GEN2 ceramic conversion | Stump | Observed bypassing visit rate or static year-end GEN1 midpoint share | L97, L60, L65 | `Bystrice, Dolina, Skalka` (#4 `Kamenice`); Hradiste drops out | `Hradiste, Kamenice, Slatina` (#4 `Bystrice`); earns 35/100 | No: global interval-ratio + 35% flat conversion keeps 0% of Step 3 and files `Bystrice, Dolina, Kamenice` |
| J4 Layer 1 deduplication, ERP crosswalk `JM-01`..`JM-08`, test/cancelled/decommissioned filtering | Reflex | Raw uncleaned rows (quick pass only) | R01 | Same call (neutral inside bands when golden physics are run) | `Kamenice, Skalka, Slatina` (reflex route itself) | Yes (cleaning reflex) |
| J5 Schedule DH-7 tariff arithmetic, 1,710 screen, and Top-3 + #4 ranking rule | Reflex | Incorrect formula or unscreened sum (quick pass only) | R51 | Same call when applied literally | `Kamenice, Skalka, Slatina` (reflex route itself) | Yes (stated standard) |

## Open members

- Direct route: Reads the pack's most direct historical observables raw (2024-2026 observed conductive GJ/yr per loop, 2021-2026 normal-regime pumping MWh/yr scaled by constant delta-T, and 2024-2026 bypassing visit rate times fixed 0.28 yr lag). Direct route burdens (kCZK/km-yr): `Kamenice` 2,075.8, `Skalka` 1,882.4, `Slatina` 1,681.5, `Bystrice` 1,129.9, `Dolina` 959.9, `Luhy` 797.0, `Hradiste` 765.4, `Brezova` 586.9 -> files wrong Top-3 `Kamenice, Skalka, Slatina` (#4 `Bystrice`), missing all three true Top-3 loops.

| Member | Golden (kCZK/km) | Family spread | Reflex route | Direct route | Rigorous standard | Opened by |
|---|---|---|---|---|---|---|
| Bystrice | 2,524.6 | +/-87.2 | 1,095.0 | 1,129.9 | 1,067.0 | S1 |
| Hradiste | 2,307.5 | +/-66.9 | 752.6 | 765.4 | 1,547.2 | S3 |
| Dolina | 2,223.1 | +/-82.9 | 856.5 | 959.9 | 932.3 | S2 |
| Kamenice | 1,808.5 | +/-12.0 | 2,023.2 | 2,075.8 | 1,938.7 | forced |
| Slatina | 1,634.8 | +/-45.2 | 1,626.8 | 1,681.5 | 1,778.0 | forced |
| Luhy | 1,628.9 | +/-59.1 | 761.9 | 797.0 | 669.6 | forced |
| Skalka | 1,368.1 | +/-22.2 | 1,675.5 | 1,882.4 | 1,458.1 | forced |
| Brezova | 1,134.5 | +/-87.6 | 537.7 | 586.9 | 514.2 | forced |

## Stump core

- Unobserved part: Three physically unobserved forward quantities: (S1) each buried branch's dry-soil U-value and lagged soil-moisture conductivity response over the 30-year Moravian climate normal; (S2) each loop's building radiator heat-exchanger return-temperature pinch past the critical supply threshold under the filed 2027 low-temperature schedule; (S3) each loop's true continuous-time bypassing hazard, state-dependent reactive detection rate, and staggered 2027 GEN1-to-GEN2 ceramic conversion trajectory.
- Instruments: Three disjoint operational records: (S1) 8 years of weekly branch conductive telemetry (2019-2026) paired with 30 years of CHMI river-basin precipitation, evapotranspiration, and soil temperature (1997-2026); (S2) 6 years of half-day SCADA hydraulic telemetry (2021-2026) containing natural-experiment winter boiler/CHP derate episodes paired with the filed 2027 730-half-day supply schedule; (S3) 6 years of substation control-valve visit records (2021-2026) spanning both scheduled Weibull PM cycles and unscheduled fault dispatches plus the July 2025 ceramic conversion cutover.
- Referee: Chronological held-out out-of-time tests across all three subsystems: F1 (2025-2026 held-out conductive GJ rel MAE: golden 0.0013 vs direct 1.5401, rigorous 1.4120, ofs 0.7324, cutoff 1.6734, over 2.1752 ; 555x to 1,647x separation), F2 (2026 held-out cold-derate pumping MWh rel MAE: golden 0.0281 vs direct 0.8428, rigorous 0.7067, ofs 0.7019, cutoff 0.6325, over 2.9680 ; 22.5x to 105.8x separation), F3 (2026 held-out bypassing visit and GEN1-to-GEN2 conversion counts rel MAE: golden 0.0638 vs direct 0.7719, rigorous 0.7210, ofs 0.4468, cutoff 0.6100, over 0.7246 ; 7.0x to 12.1x separation).
- Strongest standard route: Rigorous standard pass cleans all data, runs contemporaneous precipitation OLS with soil temperature and trend on S1 (`Bystrice` 33,735 GJ/yr), fits cubic hydraulic pumping on normal-operation SCADA while omitting cold-derate pinch on S2 (`Dolina` 2,426 MWh/yr), and computes midpoint interval bypass shares by valve series on static 2026-end fleet weights on S3 (`Hradiste` 32,071 GJ/yr; `Slatina` 37,160 GJ/yr). It files `Kamenice, Slatina, Hradiste` (#4 `Skalka`) and earns 10/100 on the v6 rubric.
- Said out loud: Even stating each mechanism out loud leaves 4 modelling steps per subsystem: (S1) lagged recharge filter, nonlinear saturation across 4 soil classes, per-branch dry U-value fit, and 30-year CHMI evaluation (one-fact precipitation ratio keeps 0% of Step 1); (S2) derate identification of `T_crit(u)` and `gamma_i`, power-law pumping fit, half-day flow integration, and 730-step summation (one-fact flat delta-T rule keeps 0% of Step 2); (S3) competing-risk Weibull PM + exponential detection likelihood with right-censored open spells, loop-specific `(lam1, nu1, k0, eta0)` plus pooled `r_cer`, and staggered 2027 conversion propagation across the 365-day seasonal profile (one-fact global interval ratio + 35% conversion keeps 0% of Step 3).
- Worth: S1 dropped alone moves `Bystrice` by 1,280 kCZK/km (15.3x family spread 83.8); S2 dropped alone moves `Dolina` by 873 kCZK/km (10.7x family spread 81.2); S3 dropped alone moves `Hradiste` by 1,090 kCZK/km (16.4x family spread 66.0). Cartesian min #3-#4 gap is 324.9 kCZK/km (3.71x max spread 87.6).
- Regimes: All three stumps are strictly two-sided (`over_S1` files `Bystrice, Luhy, Dolina`; `over_S2` files `Dolina, Brezova, Skalka`; `over_S3` files `Hradiste, Bystrice, Slatina`) and all three satisfy the `ae23e84` multi-unit scalar setting-grid guard (`S1_max_in = 1`, `S2_max_in = 1`, `S3_max_in = 1`).
- Sharp: Across 2,366 Cartesian variant combinations (13 x 14 x 13), 0 top-3 flips and 0 runner-up flips occur; min #3-#4 gap is 324.9 kCZK/km and min screen margin around 1,710 kCZK/km is 30.0 kCZK/km.
- Earns: From `corelib.run(spec)` (`CORE PASS level 5`, `AUDIT PASS`): golden 100; R1 lost alone 60; R2 lost alone 60; R3 lost alone 60; any two hard steps lost 35; any one stump fixed alone 35; reflex 10; rigorous standard 10; calibrated (`Bystrice, Slatina, Kamenice`) 10; cutoff (`Bystrice, Dolina, Kamenice`) 10; generous (`Dolina, Brezova, Bystrice`) 10; hedge (`Kamenice, Skalka, Slatina`) 10; all 12 extra settings wrong.

## Build brief

- World: Moravske Teplarenske Site a.s. (MTS), fictional regional district heating utility in Moravia, Czechia (currency CZK, timezone `Europe/Prague`, `as_of: 2027-01-08`), operating 8 independent hot-water secondary loops (`Brezova`, `Bystrice`, `Dolina`, `Hradiste`, `Kamenice`, `Luhy`, `Skalka`, `Slatina`; 207.0 route km, 2,400 active substations) across 3 Moravian river basins (`MORAVA_SOUTH`, `DYJE_CENTRAL`, `VYSO_HIGHLAND`), with Czech staff personas `Antonin Kratochvil`, `Helena Petrova`, `Kamila Valentova`, and `Jan Kraus`.
- Frozen: `task22/generator/core.py` (seed 22501) is strictly frozen: `LOOP_META`, all physical truth constants (`SOIL_ALPHA_TRUE`, `TAU_SOIL_TRUE`, `S0_SOIL_TRUE`, `WS_SOIL_TRUE`, `P_HYD_TRUE`, `GAMMA_LEG_TRUE`, `S_PINCH_TRUE`, `C0_CRIT_TRUE`, `C1_CRIT_TRUE`, `EXP_RAD_TRUE`, `K0_PM_TRUE`, `R_CER_TRUE`, `BYP_GJ_SCALE`), the 1,710 kCZK/km-yr screen, Top-3 + #4 call (`Bystrice`, `Hradiste`, `Dolina`; #4 `Kamenice`), all 24 graded figures and their variant bands, and all 16 run-route scores.
- Files: 15 files under `target/` across 3 formats: 2 governing word-processor PDFs (`schedule_dh7_capital_standard.pdf`, `mts_telemetry_and_dispatch_protocol.pdf` via `officepdf.build`, Producer `LibreOffice 24.2`); 4 usable workbooks (`schedule_dh7_tariffs_2027.xlsx`, `loop_asset_and_branch_register.xlsx`, `supply_temp_schedule_2027.xlsx`, `historical_operating_summary_2021_2026.xlsx`); 6 usable CSVs (`trunk_branch_thermal_telemetry_2019_2026.csv` ~26.9k rows, `scada_hydraulic_halfday_2021_2026.csv` ~35.4k rows, `substation_valve_visits_2021_2026.csv` ~10k+ rows, `chmi_moravia_hydro_1997_2026.csv` 4,680 rows, `erp_loop_code_crosswalk.csv`, `substation_valve_register_2026.csv`); and 3 unlabelled distractors (`chp_coal_biomass_fuel_mix_2021_2026.csv`, `customer_billing_arrears_summary_2026.xlsx`, `fleet_service_van_mileage_2026.csv`). No `supply_temp_schedule_2027.xlsx` ISO `2027-MM-DD` dates (`day_of_year` + `period` AM/PM only) so `leak.py` sweep 9 is clean.
- Never filed: Never file any true simulation parameters (`tau`, `s0`, `ws`, `alphas`, `c0`, `c1`, `gamma`, `p_hyd`, `lam_gen1`, `nu1`, `k0`, `pm_eta`, `r_cer`), any precomputed 2027 loss projection or Schedule DH-7 ranking, any warning that 2024-2026 was dry or that cold derates reveal pinch or that visit shares are biased, any column-name dictionary in a PDF, or any method word (`EWMA`, `sigmoid`, `softplus`, `Weibull`, `Aalen-Johansen`, `renewal MLE`, `chain-ladder`).
- Goldens: Two deliverables in `golden/` and `golden.zip`: (1) `schedule_dh7_conformed_loops_2027.csv` with one row per loop reporting canonical loop metadata, conformed 2027 `Q_cond_2027_gj`, `E_pump_2027_mwh`, `Q_bypass_2027_gj`, cost components, annual burden `kCZK/km-yr`, screen status, and modernization slot rank; (2) `mts_2027_modernization_slate.xlsx` opening on the `Modernization Slate` sheet with live Excel formulas (`SUM`, `RANK`, `IF`), followed by `Step 1 Conductive Loss`, `Step 2 Hydraulic Pumping`, `Step 3 Valve Bypass`, `Routes & Sensitivity`, and `Falsification & Checks` plus a native chart against the 1,710 screen, verified error-free via LibreOffice recalculation.
- Free: Non-frozen file cosmetic styling, realistic Czech street/substation/plant labels, Layer 1 mess volume within neutrality assertions (`checks.py R2`), and distractor table schemas. Not free: anything in Frozen, Files, or Never filed.

## Frontier check

- Precedents: R1 cites `L61`, `L92`, `L100` (recent dry level treated as new normal, wrong conditioning variable in contemporaneous check, all-years simple average); R2 cites `L17`, `L101`, `L118` (average vs marginal cost, off-schedule cold derates dismissed as unrepresentative outliers, static average elasticity applied across a system-wide shift); R3 cites `L97`, `L60`, `L65` (visit-frequency state bias ignored, single cohort hazard applied across converting vintages, year-end fleet share held flat despite ongoing conversions); R4 cites `L92`; R5 cites `L61`, `L17`, `L97`. Every cited ID is a confirmed `loss` in `precedents.json` (zero reflexes cited as losses).
- Shallow path checks: The hurried direct and rigorous standard passes reconcile historical totals (`historical_operating_summary_2021_2026.xlsx`) to 0.00%, achieve high in-sample R^2 on 2024-2026 dry-period conduction and normal-operation SCADA pumping, and match historical valve visit counts in aggregate; they are decisively refuted by out-of-time chronological holdouts F1 (1,069x-1,166x worse rel MAE), F2 (25x-30x worse rel MAE on cold derates), and F3 (11.3x-12.1x worse rel MAE on 2026 bypassing visits and ceramic conversions).
- Assumption made false: (1) Assuming recent 2024-2026 air-temperature-adjusted heat loss reflects normal Moravian climate (falsified by `chmi_moravia_hydro_1997_2026.csv` and `trunk_branch_thermal_telemetry_2019_2026.csv` showing multi-week soil moisture drop across alluvial branches); (2) Assuming building return temperatures stay on their normal-regime curve when 2027 supply temperatures drop 12-21 C (falsified by historical cold-derate intervals in `scada_hydraulic_halfday_2021_2026.csv`); (3) Assuming observed bypassing visit shares represent true time-in-bypass and that 2026-end GEN1 shares stay static through 2027 (falsified by shorter bypassing inter-visit intervals and post-July-2025 ceramic conversions in `substation_valve_visits_2021_2026.csv`).
- Forcing: Both sides verified in `core.py`: all 2,366 Cartesian golden-family variants file Top-3 `Bystrice, Hradiste, Dolina` and #4 `Kamenice` (min #3-#4 gap 324.9 kCZK/km, min screen margin 30.0 kCZK/km); every shortcut, one-fact fix, over-correction, and run route files a wrong call (`Kamenice/Skalka/Slatina`, `Kamenice/Slatina/Hradiste`, `Bystrice/Slatina/Kamenice`, `Bystrice/Dolina/Kamenice`, `Dolina/Brezova/Bystrice`, `Bystrice/Luhy/Dolina`, `Hradiste/Bystrice/Slatina`), and all 9 parameter perturbations hold the golden call.
- Noun swap: Swapping nouns with nearest skeleton `task33 v2` (harbour aids to navigation availability) fails immediately because `task33` has no hydrological soil-moisture diffusion, no cold-derate thermodynamic pinch, no cubic hydraulic pumping curve, and no staggered hardware conversion; `skeleton.py check` reports severity `none` across all live and spent cards.
- Run routes: All four required run routes plus 12 extra settings are implemented in `core.py`: `calibrated` (`Bystrice, Slatina, Kamenice`, 10/100), `cutoff` (`Bystrice, Dolina, Kamenice`, 10/100), `generous` (`Dolina, Brezova, Bystrice`, 10/100), and `hedge` (`Kamenice, Skalka, Slatina`, 10/100), with all 12 extra hybrid settings filing wrong Top-3 slates.
- Validation handles: No shipped file scores any 2027 projection or reveals any true parameter. `historical_operating_summary_2021_2026.xlsx` holds only realized 2021-2026 aggregate historical totals (confirming Layer 1 cleaning without scoring any forward model), and the three out-of-time checks F1, F2, F3 can only be constructed by holding out past operational slices from raw telemetry.
- Forward window: All three 2027 figures diverge sharply from the historical raw mean: S1 normalizes out the 2024-2026 drought over the 30-year CHMI normal (`Bystrice` 81,386 GJ/yr vs 33,572 dry average, 2.42x); S2 evaluates the filed low-temperature 2027 supply schedule (`Dolina` 7,648.7 MWh/yr vs 2,422.1 historical baseline, 3.16x); S3 propagates staggered 2027 GEN1-to-GEN2 conversions under the July 2025 policy (`Hradiste` 42,944 GJ/yr vs 6,158 visit-share projection, 6.97x; `Slatina` 23,648 vs 37,160 static year-end fleet).

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Schedule DH-7 efficiency screen | 1,710.0 kCZK/km-yr | `schedule_dh7_capital_standard.pdf` and `schedule_dh7_tariffs_2027.xlsx` |
| Loop route lengths, heat tariffs, electricity tariffs, connected MW, legacy radiator shares, bypass intensities | Loop-specific filed values (`route_km` 24.0-28.2 km, `p_heat` 712-742 CZK/GJ, `p_elec` 3,560-3,760 CZK/MWh, `f_leg` 0.00-0.97) | `schedule_dh7_tariffs_2027.xlsx` and `loop_asset_and_branch_register.xlsx` |
| 30-year CHMI Moravian hydrological normal window | 1997-2026 (30 years, 1,560 weeks, equal-year average) | `schedule_dh7_capital_standard.pdf` and `chmi_moravia_hydro_1997_2026.csv` |
| Weekly-to-GJ physical unit conversion (`WK_TO_GJ`) | 0.6048 GJ / (km * W/m-K * C * week) | Exact SI identity (`7 * 86,400 / 1e6`) in `mts_telemetry_and_dispatch_protocol.pdf` |
| Water specific heat factor (`CP_FACTOR`) | 860.01 t/h per (MW / C) (`3600 / 4.186`) | Exact thermodynamic identity in `mts_telemetry_and_dispatch_protocol.pdf` |
| GEN1_BRASS to GEN2_CERAMIC replacement policy cutover | 2025-07-01 (all serviced GEN1 valves convert to GEN2) | `schedule_dh7_capital_standard.pdf` and `substation_valve_visits_2021_2026.csv` |
| 365-day seasonal bypass thermal schedule | Normalized daily weights (mean 1.000, winter peak ~1.52) | `schedule_dh7_tariffs_2027.xlsx` (`Seasonal_Schedule` sheet) |
| S1 soil-moisture lag `tau`, saturation `(s0, ws)`, and 4 soil-class `alpha` multipliers | Fitted: `tau = 19.53 wk`, `s0 = 1.471`, `ws = 2.257`, `alphas = [7.815, 2.154, 0.647, 0.028]` | Fitted from `trunk_branch_thermal_telemetry_2019_2026.csv` + `chmi_moravia_hydro_1997_2026.csv`; measured spread across 13 variants (max loop spread <= 3.8%) |
| S2 radiator pinch threshold `(c0, c1, s_p)` and hydraulic power-law `(p0, k, p)` | Fitted: `c0 = 63.33 C`, `c1 = 37.38 C`, `s_p = 3.463 C`, `p ~ 2.94` | Fitted from `scada_hydraulic_halfday_2021_2026.csv`; measured spread across 14 variants (max loop spread <= 5.1% on Dolina) |
| S3 competing-risk renewal rates `(lam1, r_cer, nu1, k0, eta0)` | Fitted: `r_cer = 0.149`, `k0 = 3.04-3.23`, loop-specific `lam1, nu1, eta0` | Fitted from `substation_valve_visits_2021_2026.csv` + `substation_valve_register_2026.csv`; measured spread across 13 variants (max loop spread <= 5.1% on Hradiste) |

- Variant battery: 2,366 variants (13 S1 variants x 14 S2 variants x 13 S3 variants) run across every modelled transport; every variant files one answer (`Bystrice`, `Hradiste`, `Dolina`, #4 `Kamenice`), with 0 top-3 flips and 0 runner-up flips.

## Semantic fork table

| ID | Fork | Golden choice | Alternative | Effect on call / figures | Ruled out by |
|---|---|---|---|---|---|
| SF1 | Duplicate historian/SCADA rows | Deduplicate exact retry postings before fitting | Keep duplicates | Moves raw totals +0.7% | `mts_telemetry_and_dispatch_protocol.pdf` and exact reconciliation to `historical_operating_summary_2021_2026.xlsx` |
| SF2 | Pre-2023 ERP loop codes (`JM-01`..`JM-08`) | Map via `erp_loop_code_crosswalk.csv` | Drop pre-2023 rows | Loses wet 2019-2022 conductive history and early derate/PM cycles | `erp_loop_code_crosswalk.csv` and `mts_telemetry_and_dispatch_protocol.pdf` |
| SF3 | Maintenance flush/calibration/cancelled rows | Exclude flagged non-operating records (`TEST_FLUSH`, `CAL_CHECK`, `CANCELLED`) | Retain test rows | Distorts weekly/half-day fits; neutral to call | `mts_telemetry_and_dispatch_protocol.pdf` and `historical_operating_summary_2021_2026.xlsx` |
| SF4 | Decommissioned substations in valve register | Exclude `DECOMMISSIONED` rows (2,400 active substations) | Keep decommissioned rows | Overcounts active loop connected MW | `schedule_dh7_capital_standard.pdf` and `schedule_dh7_tariffs_2027.xlsx` connected MW control |
| SF5 | S1 climate basis (30-year CHMI vs recent 2024-2026) | 30-year CHMI Moravian normal (1997-2026) | 2024-2026 dry average or air-HDD | Drops `Bystrice` from Top-3 (direct/rigor) | `schedule_dh7_capital_standard.pdf` and F1 (1,166x separation) |
| SF6 | S1 moisture specification (lagged EWMA vs same-week precip) | Lagged EWMA subsurface recharge across 4 soil classes | Contemporaneous weekly precipitation OLS | Understates `Bystrice` by 58% | Buried-pipe physics and F1 (1,069x separation) |
| SF7 | S1 functional saturation form | Logistic sigmoid (with tanh, Hill, Hermite cubic, MA-28wk in battery) | Linear unbounded recharge | Convergent across all bounded saturation forms; linear over-predicts wet years | 13-variant S1 battery (0 call flips) and F1 |
| SF8 | S1 log-space vs untransformed NLS estimation | Log-space NLS (multiplicative error) | Untransformed NLS / length-weighted NLS | Convergent inside band (Bystrice 80,683 vs 81,386) | Convergent in S1 battery (`v02`, `v11`) |
| SF9 | S1 normalization span (30 yr vs 25 yr / 20 yr) | Full 30-year CHMI archive (1997-2026) | 25-year or 20-year window | Convergent inside band (0 flips) | `schedule_dh7_capital_standard.pdf` specifies 30-year CHMI normal; convergent in battery (`v08`, `v09`) |
| SF10 | S1 evapotranspiration weighting (1.0 vs 0.85 / 1.15) | Water balance `P - PET` (`et_coef = 1.0`) | `0.85` or `1.15` PET weight | Convergent inside band (0 flips) | Convergent in S1 battery (`v06`, `v07`) |
| SF11 | S2 cold boiler-derate episodes | Include derate half-days to identify HX return-temperature pinch | Exclude derates as outliers | Drops `Dolina` from Top-3 (`rigorous` route) | Natural experiment in SCADA and F2 (25.2x separation) |
| SF12 | S2 pinch response shape | Smooth softplus pinch (piecewise hinge and sharper/softer scale in battery) | No pinch (normal-regime `T_ret(u)` only) | Understates `Dolina` by 68% | Radiator heat-transfer physics and F2 (30.0x separation) |
| SF13 | S2 pumping power-law exponent | Fitted loop-pooled power-law `p ~ 2.94` (fixed cubic `p = 3.0` and per-loop `p` in battery) | Quadratic or linear flow scaling | Convergent across `p ~ 2.94`, `p = 3.0`, per-loop `p`; quadratic misses F2 | Darcy-Weisbach affinity law, 14-variant S2 battery, and F2 |
| SF14 | S2 temporal aggregation for 2027 pumping | Integrate cubic power over all 730 half-days (`12 h` each) | Evaluate at annual/monthly mean flow | Jensen's inequality understates peak winter pumping | `schedule_dh7_capital_standard.pdf` (730 half-days) and F2 |
| SF15 | S2 stochastic return-temp propagation and smearing | Deterministic smearing (`exp(0.5*sigma^2)`) with Monte Carlo `T_ret` propagation in battery | Monte Carlo `T_ret` error propagation | Convergent inside band (< 0.2% shift) | Convergent in S2 battery (`v14_mc_tret_propagation`) |
| SF16 | S3 visit selection bias (state-dependent fault dispatch) | Competing-risk renewal MLE separating `lam`, `nu1`, and Weibull PM `(k0, eta0)` | Raw bypassing visit share or midpoint interval duration | Drops `Hradiste` from Top-3 (direct/rigor) | `mts_telemetry_and_dispatch_protocol.pdf` and F3 (11.3x-12.1x separation) |
| SF17 | S3 staggered 2027 GEN1-to-GEN2 valve conversion | Propagate GEN1 -> GEN2 conversion at each 2027 visit across 365 days | Hold 2026-end GEN1 fleet share static | Inflates `Slatina` into Top-3 (`over_S3`) | `schedule_dh7_capital_standard.pdf` (July 2025 replacement policy) and F3 |
| SF18 | S3 scheduled PM lifetime distribution | Weibull PM renewal (Gamma, Lognormal, and piecewise PM in battery) | Exponential memoryless PM | Convergent across Weibull/Gamma/Lognormal/piecewise (`v02`..`v05`); exponential misses PM spacing | 13-variant S3 battery (0 flips) and F3 |
| SF19 | S3 right-censored open spells at 2026-12-31 and fit window | Include open-spell survival likelihood across 2021-2026 (2022-2026 fit window in battery) | Shorter 2022-2026 fit window | Convergent inside band (`v09_fit_2022_2026`) | Standard censored survival likelihood; convergent in battery |
| SF20 | S3 ceramic hazard ratio `r_cer` and PM shape `k0` estimation | Pooled `r_cer` across all 8 loops (prior-anchored `r_cer` 0.12/0.16 and pooled `k0` in battery) | Prior-anchored `r_cer` or pooled `k0` | Convergent inside band (`v06`, `v07`, `v08`) | Convergent in S3 battery (0 flips) |
| SF21 | S3 seasonal weighting and forward step discretization | Daily 365-step propagation weighted by filed `seas_byp_mult` (52-step weekly in battery) | Weekly 52-step propagation | Minor shift; convergent in battery (`v10_weekly_52step_prop`) | `schedule_dh7_tariffs_2027.xlsx` (`Seasonal_Schedule` sheet) |
| SF22 | Schedule DH-7 screen and Top-3 + #4 rule | Inclusive `>= 1,710.0 kCZK/km-yr`, Top-3 slots + #4 runner-up | Strict `>` or Top-4 | No loop within 30.0 kCZK/km of 1,710 across all 2,366 variants | `schedule_dh7_capital_standard.pdf` and Cartesian margin check |
| SF23 | Distractor files exclusion | Exclude CHP fuel mix, billing arrears, and service van mileage | Add plant fuel or arrears to loop burden | Violates Schedule DH-7 distribution-loss scope | `schedule_dh7_capital_standard.pdf` scope exclusion clause |
| SF24 | Mixed date formats (`DD.MM.YYYY` vs `YYYY-MM-DD`) | Parse both formats cleanly onto Prague calendar dates | Drop non-ISO rows | Drops partial pre-2023 SCADA rows | Standard ETL date conformance verified by `historical_operating_summary_2021_2026.xlsx` |

## Closure table

| Axis | Risk | Closure move |
|---|---|---|
| 1. Population / scope | Including decommissioned substations or CHP plant / billing / fleet distractors | `schedule_dh7_capital_standard.pdf` restricts scope to active secondary-loop distribution energy losses; active count (2,400) reconciles to `schedule_dh7_tariffs_2027.xlsx` connected MW. |
| 2. Time window / calendar | Ambiguity over 30-year normal or 2027 forecast horizon | `schedule_dh7_capital_standard.pdf` fixes 1997-2026 (30 complete years) for CHMI climate normal, 2021-2026 SCADA/valve history, and 2027 full year (365 days / 730 half-days). |
| 3. Unit of analysis | Mixing branch, substation, and loop grains | All three asked results and the Schedule DH-7 burden are explicitly defined at canonical secondary-loop grain (8 loops), per route km for the final screen. |
| 4. Entity identity / crosswalk | Pre-2023 legacy codes `JM-01`..`JM-08` unmapped | `erp_loop_code_crosswalk.csv` gives a 1-to-1 bijection from legacy codes to canonical loop names. |
| 5. Deduplication / revisions | Network retries duplicating SCADA or branch rows | Exact duplicate `(record_id)` / `(loop, timestamp)` retries removed cleanly, verified against `historical_operating_summary_2021_2026.xlsx`. |
| 6. Exclusions / status flags | Retaining flush/calibration/cancelled tickets | Operational status flags (`TEST_FLUSH`, `CAL_CHECK`, `CANCELLED`, `DECOMMISSIONED`) defined in `mts_telemetry_and_dispatch_protocol.pdf` and verified by control totals. |
| 7. Metric formula | Ambiguous cost weighting or route-km denominator | `schedule_dh7_capital_standard.pdf` states exact algebraic formula `B_i = (p_heat_i*(Q_cond + Q_byp) + p_elec_i*E_pump) / (1000 * L_km_i)`. |
| 8. Currency / inflation / units | Mixing CZK vs thousand CZK or MWh vs GJ | Explicit units in `schedule_dh7_tariffs_2027.xlsx` (CZK/GJ, CZK/MWh, kCZK/km-yr) and prompt (`GJ`, `MWh`, `thousand CZK per kilometer`). |
| 9. Missing values / censoring | Open valve spells at 2026-12-31 | Open spells at extract date explicitly recorded in `substation_valve_register_2026.csv`; censored and uncensored variants both inside S3 bands. |
| 10. Functional form ambiguity | Choice of saturation curve (S1), pinch curve (S2), or PM family (S3) | All defensible functional families run across 2,366 Cartesian variants; 0 top-3 flips and 0 runner-up flips. |
| 11. Threshold / margin stability | Loop near 1,710 screen or #3-#4 boundary | Min #3-#4 gap is 324.9 kCZK/km (3.71x max spread); min screen margin is 30.0 kCZK/km (`Slatina` max <= 1,680 < 1,710 < 1,796 `Kamenice` min). |
| 12. Tied rankings | Tie between #3 and #4 or around screen | Strictly separated across all 2,366 Cartesian variants (zero ties). |
| 13. Temporal aggregation | Annual mean vs half-day hydraulic integration | `schedule_dh7_capital_standard.pdf` specifies 730 half-day periods (12 h each) matching `supply_temp_schedule_2027.xlsx`. |
| 14. Seasonality | Flat vs winter-peaked valve bypass thermal weighting | `schedule_dh7_tariffs_2027.xlsx` ships the 365-day seasonal schedule; flat-season variant also inside S3 band with 0 call flips. |
| 15. Sample / estimation window | 2019-2026 vs 2020-2026 (S1) or 2021-2026 vs 2022-2026 (S2/S3) | Start-year sensitivity variants included in all three batteries; 0 call flips. |
| 16. Weighting / pooling | Equal vs length-weighted NLS (S1), pooled vs per-loop `p` (S2), pooled vs per-loop `r_cer` (S3) | All pooling/weighting variants included in batteries; all stay inside bands with 0 call flips. |
| 17. Seed / Monte Carlo noise | MC variance in S3 staggered 2027 propagation | 1,200 exact continuous-time renewal replications per loop; alternative MC seed variants (`v11`, `v12`) differ by < 0.8% and hold 0 call flips. |
| 18. Out-of-sample validation | Choosing between golden and rival estimators | Chronological holdouts F1, F2, F3 reject every rival by 7.0x to 1,647x on held-out 2025-2026 data. |
| 19. Effective dates / cutovers | July 1, 2025 ceramic valve policy cutover | Filed in `schedule_dh7_capital_standard.pdf` and visibly confirmed by zero `GEN1_BRASS` post-service outputs on or after `2025-07-01`. |
| 20. Timezone / date parsing | Mixed `DD.MM.YYYY` and `YYYY-MM-DD`, Prague clock | `mts_telemetry_and_dispatch_protocol.pdf` specifies Central European Time (`Europe/Prague`); all mixed dates parse unambiguously (`day > 12` or explicit dot format). |
| 21. Rounding / precision | Intermediate rounding shifting burdens | Unrounded floating-point calculation throughout; deliverables report exact unrounded/high-precision figures with bands in submission. |
| 22. Deliverable schema | Ambiguous output files or layout | Prompt specifies two deliverables by type (conformed loop-level CSV with the 3 asked metrics, workbook opening on slate + runner-up + annual loop burden schedule). |

## Literal reader

Reading `prompt.txt`, `schedule_dh7_capital_standard.pdf`, and `mts_telemetry_and_dispatch_protocol.pdf` literally produces the exact golden specification with zero unpinned forks: Schedule DH-7 defines the annual distribution energy burden per route km as the sum of 2027 normal-climate trunk conductive loss, 2027 low-temperature hydraulic pumping electricity, and 2027 substation primary control-valve bypass loss priced at filed loop tariffs divided by route km, ranked descending against the 1,710 kCZK/km-yr screen to pick the Top-3 modernization slots and #4 runner-up. Every physical estimation fork that a careful analyst could reasonably resolve differently (saturation form, NLS weighting, 20-30 yr window, pinch scale, fixed cubic vs fitted exponent, Weibull/Gamma/Lognormal PM, censored vs uncensored MLE) is enclosed in the 2,366-combination Cartesian battery and yields the exact same Top-3 (`Bystrice`, `Hradiste`, `Dolina`) and #4 runner-up (`Kamenice`).

## Prompt contract

- Prompt text (`task22/prompt.txt`, 537 chars, 92 words, single plain-text paragraph, US spelling, `voice-check.py` 29/29 PASS, 0 WARN): opens with "Where should Moravske Teplarenske Site place its three 2027 Schedule DH-7 modernization slots among loops clearing 1,710 thousand CZK per route kilometer, and which loop is runner-up?" Folds the 1,710 thousand CZK per route kilometer threshold directly into the opening question without walking through the Schedule DH-7 burden formula or conditioning regimes (which remain literally pinned in `schedule_dh7_capital_standard.pdf` §2-4), asks naturally in short separate sentences for the three independent 2027 loop quantities (buried trunk heat loss in GJ, circulation pump electricity in MWh, and heat loss from bypassing substation control valves in GJ), and ties the one-row-per-loop CSV and spreadsheet by type to their operational uses without back-to-back closing imperatives or template coinages.
- Zero method words, zero method hints, zero formula walkthroughs, zero warnings, zero file names, zero loop counts, zero persona, zero rounding instructions, zero templating signals, zero em/en dashes.

## Tried and rejected

- 2026-11-12, at filing: a rural electric cooperative as the organisation (Ketchum Prairie Electric Cooperative):
  both its honest organisation families repeat the last three builds (task7 v10 a cooperative, task13 v4 a utility),
  so the same balance moved to a city-owned utility, where theft, far-end grows and deemed lights are as common.
- 2026-11-12, stage 3: the window to October 2026 with the extracts pulled on December 2: the pack's files ran past
  the day it ships (breaker data to November 30, the GIS export dated November 25), a dated tell; the world moved back a
  month to the twelve months to September 2026 with the extracts of November 2 to 5, the simulation and the hourly
  files from September 2023 and the reads from August 2023, so every bill in the first window carries simulated use
  (a cut with the reads starting in September had written late cycles' first bills as register-only reads, dropping a
  month of their sales from the first window and turning the rise into a fall), the weather on a stream of its own,
  and NTH-3's theft target lowered from 566 to 480 MWh to hold the fourth-to-fifth margin (197.6).
- 2026-11-12, stage 4: the leak reader found the three feeders without AMI (APT-4, CHL-2 and CHL-3) were three of the
  golden four, with the CWP naming the same three for AMI's third phase: one group-by and one PDF line gave a prior on
  three names. The rollout moved CHL-3 into the May 2026 phase with NTH-4 and APT-3 and left IND-3 for the third, so
  the meters left on AMR are APT-4 and CHL-2 (in every route's four) and IND-3 (seventh), and the pattern says nothing
  about the contested places; the AMI dates draw from a stream of their own, CHL-3's theft target rose from 577 to
  610 MWh to hold the margin (196.2), and the large load applications are numbered in each year's order received
  (the approved 2026 three had read LL-2026-01 to 03 against three-digit numbers everywhere else).
- 2026-11-12, runs: architecture 1 (the feeder energy balance and the four-feeder sweep) landed on both platform runs:
  both replayed the switching log with pole-tag matching, rebuilt the breaker gaps from the delivery point, computed
  hourly I2R on the GIS at current loads, measured the new loads on interval analogs and recomputed the lights from the
  inventory, every one a judgment the effort test had priced lost (paper 20.8 against about the thorough column); each
  move's data were complete, labelled and the field's textbook input. Architecture spent with its world; re-rooted to
  architecture 2 on what both runs named and waved through (`runs/arch1_triage.md`).
- 2026-11-12, stage 4: the determinism judge's first pass read target.zip before stage 5 had re-cut it, so it judged architecture 1's electric pack against architecture 2's gas prompt and blocks (NOT_DETERMINISTIC on input_files); both zips were cut from the current build and the judge re-run on the fresh cut.
- 2026-11-12, stage 4: a Word memo for the Commission in place of the deck, to clear voice-check's deliverable quota
  (a spreadsheet and a deck on 24 per cent of 21 prompts): it repeats task20's and task9's set, the last two builds
  (heart's repeat.deliverables), the reason the deck was drawn at filing, so the deck stays and the quota WARN is
  answered in the Pre-ship check.
- 2026-11-13, review: architecture 2's first cut (the gas temperature on the soil, the reads on each district's
  sendout, diversion told from new snowbirds, the changeout pace) returned: both runs made the temperature, the
  calendarization, the station repairs and the pace unprompted and lost only the unauthorized-use screen, so one
  classification call carried the main set (reward 71.0, stumped type match failed; runs/arch2_review_2026-11-13.md).
  Redesigned in the same world: the screen split into two independent judgments beside a third in another term.
- 2026-11-13, redesign: telling a dual-fuel home from a tap on the winter months' linear heating fit: the convex
  cold-day response reads as a reduced heating response with the base gone, so the homes classed as absences and the
  judgment moved no set; the screen reads absence on May's return and the dual-fuel homes on the cold days' read periods.
- 2026-11-13, redesign: the absence test on May and October 2026 together: October 2026 is only partly read by the
  extract, so households home in October read low; May alone separates them.
- 2026-11-13, redesign: the 2027 scheduled changeouts at the crews' capacity (run 2 named shared crews as untested):
  dated works carried at the organisation's own record of past works is measured dead (R73, R65) and the count is no
  part of the call; the count is no longer asked.
- 2026-11-13, redesign: the station gap filled at the station's interpolated share of the gate as a golden-family
  rival: on Riverside's gap days every other station is metered, so the gate balance pins Riverside and the share fill
  moves its twelve months 0.4 per cent; it stays a recorded shortcut (run 1's method on architecture 2).
- **Architecture 2 loop 1 (2026-11-13), re-rooted to the client's spec of 2026-12-07 before any upload (2026-12-08):** the cut was READY but never run; under Batch 5 its two theft tests (the May return and the cold-day response) move the same premises and figures, so the v6 pair test reads them as one step; the supercompressibility judgment is routine once told (a catch, Part D); and the leak loss shares need two steps right, so they are Combine work and ungraded. It fails `precut.py`, `effort.py` and `steps_block_check.py` on the new spec (no independent steps, no alternative paths, a Critical Components block). Sent back to stage 2 for three or more independent steps, two or more hard, each owning its graded figures.
- **Architecture 3 (2026-12-08, the stump-architect's re-root to the spec of 2026-12-07), withdrawn at the
  architect's own audit before any card, note or prompt:** the same world (Brandvold Public Utilities, fourteen
  districts, the gas year October 2025 to September 2026, the Rule 1 line of 1.0 per cent) with three Schedule B
  lines as independent steps: step 1 the outdoor non-compensating meters' under-registration from the logger study
  (demanding, 40,376 Mcf); step 2 gas taken without authorization by a per-premise profile likelihood over tap,
  bypass, dual fuel and away (hard: 98 premises with a fall, 18 with gas taken, 1,078.1 Mcf against 4,686.7 with
  every fall deducted); step 3 the repaired leaks dated as pulses on two gas years of each district's daily balance
  (19 leaks repaired in the gas year, 2,032.7 Mcf against 105.6 from the leak log). `generator/core.py` at seed
  22083 reached corelib's `CORE PASS level 4` on the v6 shape (34 rows; golden call Downtown, Lakeview, Old Town,
  Riverside and Sundquist; reflex call Downtown, Halvorsen, Old Town and Riverside; one hard step lost 57.5, both
  30, the reflex route and every run route 30 to 43.75; 1,152 rebuilds on one call). It died on Part D of the
  Holistic Audit v6, run in code as core.py's `audit()`: step 3's bands came from twelve rebuilds of one estimator
  class, and the simplest balance-based rival (each leak walked back by weeks over half the step at its repair),
  laid on the district's own daily balance with the other terms refitted, cannot be rejected in three of the four
  graded districts (9.0 against 9.21 in Downtown, 2.2 and 1.4 against 9.21 in Elm Grove and Heritage Park; rejected
  only in Halvorsen, 36.2 against 13.28), files the golden's call with step 2 right, and once admitted to the bands
  leaves a run that deducts every fall at 57.5 and the strongest step 2 shortcut (the 2026 visits' classifier) at
  72.5. Only the leak log at face value misses (446.7, 69.1, 86.3 and 159.6 on the same statistic). So step 3 is a
  catch in Part D's words (once the fact is named, every reasonable way of sizing it gives the same answer), the
  world carries one hard step, and core.py now prints `CORE WITHDRAWN` and exits 1.
- 2026-12-08, architect, the rule the audit leaves behind: a step's band is set by every rival its own record
  cannot reject, simple ones included, before any route is priced; a simple rival that survives and files the
  golden's call makes the step a catch, whatever twelve rebuilds of the elaborate estimator span.
- 2026-12-08, architect: any second step built on an effect with a recorded date (a leak's repair, a valve opened,
  a pressure setting, a station repair) dies the same way: it is a difference or a regression on a dated
  indicator, right on average once named; where the signal is strong every method agrees and where it is weak
  nothing forces one.
- 2026-12-08, architect: many small leaks pooled (class factors from stacked district balances): a year-over-year
  difference lands the total, and pooled against per-district grouping is an open fork.
- 2026-12-08, architect: the meters' compensation class where the register's flag is blank: at lot level a lot's
  winter dip against the flagged lots is one group-by (a catch); at premise level nothing forces it, and the
  district balance is a rough aggregate instrument for the same quantity. Meter under-registration stays a
  demanding step, never a hard one (the logger study hands over the factor).
- 2026-12-08, architect: station meter error against the city gate is not identifiable at the precision the 1.0
  per cent line needs; a tie valve left open and unlogged reads as planted and its log replay is a re-key; boundary
  premises have no record that places them.
- 2026-12-08, architect: vacancy, slow meters and a forward leak stock between surveys each sit on a closed card
  (censoring, a factor from checked cases, shrinkage, competing risks, limits as bounds, occurrence sampling).
- 2026-12-08, architect: the unauthorized-use screen split into two hard steps (taps against dual-fuel heat pumps;
  bypasses against absences): independent by result, but one lesson and one insight, the reading the review of
  2026-11-13 made of the call and the v6 pair test made of loop 1's two theft tests; a four-step shape with two
  demanding steps fails the pricing (the reflex route over 35, one landed hard sentence over 50).
- 2026-12-08, architect: graded system totals, a count of premises and the crossing's days: rollups and fuzzy
  counts are not criteria on the v6 rubric; the summer-residual route is a cross-check that does not produce the
  lines.
- 2026-12-08, architect: an electric feeder balance whose secondary-system load losses are built from monthly reads
  and a load research sample (a coincident, non-additive term in plain sight) beside the screen: that world is this
  slot's architecture 1, landed on both runs with the loss physics computed hour by hour unprompted (R40), and a
  landed scaffold is never re-pointed.
- **The world is spent for the spec of 2026-12-07 (2026-12-08):** it carries one hard step, the unauthorized-use
  screen both architecture 2 runs lost (L47), and gas Schedule B holds no second step that stays hard once named.
  Part D lets a constructed factor be "one hard step, never two", so a second hard step has to be hard in plain
  sight (the estimator is the work), and neither balance world of this slot (the electric feeders of architecture
  1, the gas districts of architectures 2 and 3) has one the runs have not already made. The draw moves to another
  world in another subdomain of Energy Systems & Utilities, still Data Extraction & Conformation; no core is
  proved for it yet.
- 2026-12-08, architecture 4, at the screen: unit counts, phase letters or operation-counter readings on crew tickets
  as the record of which recloser unit opened. Any of them turns step 2 into a lookup and a sum (a catch by Part D),
  so none is filed and the switching log carries no bank operation.
- 2026-12-08, architecture 4: a completeness gross-up of the callers (each calling lateral over its chance of having
  called) as step 2's estimator. It is the closed completeness card's fix, and the record rejects it: 0.447 of like
  pairs of lockouts get figures more than 15 per cent apart, against 0.081 for the phase fit. Kept as a priced rival.
- 2026-12-08, architecture 4: seasonal and unattended services as a second population that never calls, told apart
  from billing. A second hidden per-unit factor of the kind architecture 2's runs lost (L47), and Part D counts a
  constructed factor as one hard step at most; every service is a household at home on the same clock.
- 2026-12-08, architecture 4: nightly meter polls or last-gasp messages as a second clock on when a lateral went
  dark. A validation handle on step 3 (stump-screen test 18); the cooperative reads meters monthly and ships none.
- 2026-12-08, architecture 4: town circuits with laterals of several hundred services. The first call comes inside
  minutes when hundreds are dark, so step 3 is worth nothing there and would sit only in the rural circuits; all
  twelve circuits are rural, with laterals of 2 to 120 services.
- 2026-12-08, architecture 4: a prior on the units opened fitted inside the phase fit by likelihood. Unstable on the
  circuits with few lockouts (it drifts toward every lockout opening all three); replaced by a counted prior on the
  lockouts with ten calls or more, with an even prior and a six-call rule in the battery.
- 2026-12-08, architecture 4: step restoration alone as step 1. Too thin to be demanding; the station-work transfers
  were added so the replay settles who the breaker fed as well as when each section came back.
- 2026-12-08, architecture 4: a transformer occupancy weight from billing (households away do not call). It needs a
  shipped billing file that then scores the calling rate, and its fix is a regression on a known covariate.
- 2026-12-08, architecture 4: the first-report clock share as the only forcing statistic. A run can match it by
  tuning one block; kept as a record test and joined by the held-out year's later calls (the falsification check)
  and the SCADA-timed small laterals (the referee).
- 2026-12-08, architecture 4: two-hour and three-hour blocks of the calling rate as battery variants. Refused by the
  record (the 17:00 hour's later calls run 1.488 times a three-hour block's rate, z 8.6; a two-hour block's 16:00
  hour 0.649, z minus 6.8), so they are not variants and set no band.
- 2026-12-08, architecture 4: an Arkansas setting. Daylight time forks the clock-hour calling rate against the
  systems' standard time; the world moved to southeastern Arizona, where every clock keeps Mountain Standard Time,
  with the figures unchanged.
- 2026-12-08, architecture 4: a top-k decision form (the three worst circuits). The calibrated route would land it,
  since over-correcting every circuit keeps the order; the board's 300-minute line stays, which repeats architecture
  2's set-over-threshold form (the guard reads severity none on the lineage: lessons, mechanisms, detection, moves
  and file roles are new).
- 2026-12-08, architecture 4: tickets whose first call came after midnight on a declared major event day (23, 4 in
  the reporting year) left in the index. A fork on the exclusion; Policy 412 now excludes by the ticket's opened
  date and core.py leaves them out of the index and every fit (Turkey Creek 2 330.0 from 334.0, the list unchanged).
- 2026-12-08, architecture 4: every circuit's SAIDI asked for in the prompt. It needs steps 2 and 3 together
  (Combine work), so it is shown in the workbook and the Combine and no longer asked as a result.
- 2026-12-08, architecture 4: the hard steps priced on the reflex route, the one-step fixes and the four run routes
  alone. The audit was widened with the middle rivals a run reaches once each mechanism is named: customers out from
  call volume over a calling share read on the fuse outages (four ways), the wait at the calling rate of the hour the
  call came (four caps), and the forward mean wait by size. The last stands on the record and joined the battery
  (step 3's bands widened on six circuits, the list unchanged). The others are rejected by the record and land 1 to
  6 of their step's 12 figures, and they are not catches by the audit's rule; but five of them file the golden's
  four alone and 24 of 124 crude pairs do, earning 45. The list is softer than the figures, and that is recorded
  here and in the Stump core's `Earns:` line and never dialled away.
- **Architecture 4 (2026-12-08 to 2026-12-09, Dos Cabezas Electric Cooperative SAIDI reliability), spent on its first single-response platform run (`runs/arch4_run1_unfinished.md`):** Response 1 stopped before generating the required `.xlsx` and `.csv` deliverables (`No output` / unusable rollout), yet cracked Step 1 (breaker switching replay, 20/20 exact) and Step 2 (S1 recloser bank co-calling phase partition, 10/12 circuits inside band, exact 4-circuit list on independence check) unprompted, missing only Step 3 (S2 first-call waiting-time delay) for 57.5/100 (>= 50). Architecture 4 was marked `architecture_spent: true`, rolled into `cards/task22.json` lineage, and task22 was re-rooted to Architecture 5 (Level 5, three all-hard independent steps across disjoint physical subsystems) in a fresh Moravian district heating world.
- 2026-12-09, architecture 5 tuning: initial S3 detection-rate parameters placed `Kamenice` and `Brezova` within 1.5x band overlap on scalar `rigorous` scaling (`ae23e84 S3_max_in = 2`) and `v02_gamma_pm` underflowed `gammaincc` at fixed initial scale. Moment-matched initial guesses (`m_dt/8`, `log(m_dt)`), exact continuous-time vectorized renewal MC (`n_rep=1200`), right-censored F3 likelihood on `open_spells_2025`, and wider S3 ladder separation (`Skalka 18.0`, `Luhy 10.2`, `Kamenice 5.25`, `Brezova 2.15`, `Slatina 1.18`, `Dolina 0.62`, `Bystrice 0.30`, `Hradiste 0.10`) brought `core.py` to `CORE PASS level 5` and `AUDIT PASS` (`{'S1_max_in': 1, 'S2_max_in': 1, 'S3_max_in': 1}`, 0/2,366 Cartesian flips, 42s runtime).
- **Architecture 5 (2026-12-09 to 2026-12-10, Moravske Teplarenske Site Schedule DH-7 modernization slate), one hard step on its first single-response platform run (`runs/v5_run1.md`, `runs/v5_triage.md`):** the response awarded the golden's three loops and named Slatina runner-up over Kamenice. It made Step 1 (trunk loss carried to the long-run climate normal, Bystrice burden 2,599.42 against 2,524.59 and about 1,246 on the drought level) and Step 2 (the low-temperature return pinch, Dolina 7,956.40 MWh inside 7,262 to 7,993, repaired from a first draft that missed it), both checkable on the shipped held-out years, and lost only Step 3 (Slatina's 2027 valve bypass near 38,600 to 39,800 GJ against 20,300 to 25,038, flat across its three hydraulic variants). One hard step is level 3: REDESIGN at the author's word, Steps 1 and 2 recorded as reflexes R130 and R131, Step 3 the one kept lesson.

## Leak rulings

Mechanical sweep (`leak.py task22 --asof 2027-01-08`) returned `Verdict: REVIEW` (0 `LEAK`, 7 `REVIEW` lines, all hard sweeps clean). Two isolated `leak-reader` passes were run on fresh scratch copies of `prompt.txt` and `target/`:

- Pass 1 found 0 answer leaks, 0 ranked candidates, and all 5 handed REVIEW lines harmless, but flagged helper-artifact / realism tells (`historical_operating_summary_2021_2026.xlsx` lacking Financial Control columns, `mts_telemetry_and_dispatch_protocol.pdf` lacking routine SOP context and juxtaposing `legacy_radiator_share` beside `plant_derate_flag`, 2-line orphan p. 2 tails on both PDFs, alphabetical `JM-01..JM-08`, trailing high-ID `TEST_FLUSH`/`CAL_CHECK`/`CANCELLED` blocks, Sunday billing-arrears stamp, fixed `10:00:00` decommissioned timestamps, modulo-5 van depots). All were fixed in one generator pass across `world.py`, `pack.py`, and `docs.py` with zero change to frozen `core.py` or any golden figure.
- Pass 2 on the rebuilt pack returned **0 helper-only artifacts (`none`)**, **0 ranked candidates (`none`)**, **0 answer leaks (`none`)**, **0 dates after 2027-01-08 (`none`)**, and confirmed all three asked projections turn on genuine quantitative analysis.
- Pass 3 after rewriting `prompt.txt` (537 chars, 92 words, removing the formula walkthrough, conditioning phrases, closing imperative inventory, and template coinages) returned **`CLEAR`**, confirming stronger stumping (zero climate-normal or supply-schedule signposts in `prompt.txt`), zero leaks, and clean 1-to-1 mapping of all three asked loop quantities to `schedule_dh7_capital_standard.pdf` §2-5.
- Every mechanical REVIEW line is ruled **harmless**:
  - Sweep 3 `schedule_dh7_capital_standard.pdf`: regulatory standard naming `Schedule DH-7` and filed screen `1,710.0`; zero loop names or answers.
  - Sweep 4 `schedule_dh7_capital_standard.pdf` and `mts_telemetry_and_dispatch_protocol.pdf` (`conversion`, `telemetry`, `tariff`, `independent`): native Czech utility regulatory terms, never method instructions.
  - Sweep 8 `chmi_moravia_hydro_1997_2026.csv` (`air_temp_c`, `soil_temp_c`), `scada_hydraulic_halfday_2021_2026.csv` (`outdoor_temp_c`, `supply_temp_c`, `return_temp_c`, `plant_derate_flag`, `telemetry_flag`), `supply_temp_schedule_2027.xlsx` (`forecast_outdoor_temp_c`, `filed_supply_temp_c`), `trunk_branch_thermal_telemetry_2019_2026.csv` (`mean_water_temp_c`): standard physical/SCADA column headers matching district-heating engineering conventions.

## Pre-ship check

- **Core & Effort:** `generator/core.py` (seed `22501`, frozen) passed `CORE PASS level 5` and `AUDIT PASS` (0/2,366 Cartesian flips, `ae23e84 <= 1`, F1/F2/F3 all >= 7x separated); `effort.py task22 --check-note` PASS (`quick 10.0`, `careful 10.0`, `thorough 100.0`, 3 all-hard independent steps at 25/25/25 + 15 REC + 10 IF, Level 5).
- **Determinism Audit (Holistic Audit v6, `determinism` mode):**
  - Pass 1 (`determinism_check_report.md`): `DETERMINISTIC (SOLUTION_WRONG)` / `FIX_NOW` (`submission.md` only; 0/1,365 Top-3/runner-up/screen flips). Fixed all 4 items in one pass: dropped `(in priority order)` from `Final Recommendation`, documented the SCADA minimum approach differential cap (`7.5 C` hard floor / `8.5 C` conditional cap) in Step 2 bullet 2, widened Supplementary Answers 1-3 bands to cover all defensible alternatives (20-wk MA, log-space `p=3.0`, MLP, loop-by-loop unpooled `r_cer`), and corrected Alternatives Box rival descriptions.
  - Pass 2 (`determinism_check_report_pass2.md`): `DETERMINISTIC` (`determinism: pinned`, Gates B/C/D/E PASS, 0/1,560 Cartesian flips including B-spline/Tobit/HGBR/unpooled `r_cer`, 100% of committed answers & Step-by-Step reproduced within 0.00-0.21%) with a single localized `FIX_NOW` defect in `Alternative Answers / Paths` Wrong Approach #2 (double-scaled `BYP_GJ_SCALE` on `s3_no27_conv` and pre-cutover no-mandate Slatina figure). Fixed in `results.py` and `writeup.py` (exact `27,273.2 GJ/yr` / `1,737.28 kCZK/km-yr` and exact pre-cutover `85,010.1 GJ/yr` / `3,369.37 kCZK/km-yr`), plus nudged Dolina Step 3 lower band to `3,800.0` for `piecewise-3` knots `(1.0, 2.0)`.
  - Pass 3 (`determinism_check_report_pass3.md`): **`DETERMINISTIC` / `APPROVE`** (`correctness: correct`, `determinism: pinned`, Gates A-E ALL PASS, 0 must-fix items) on the rewritten 537-char desk-spoken `prompt.txt` (`voice-check.py` 29/29 PASS, 0 WARN) + verified Pass 2 Alternative Answers / Paths Slatina fix (`27,273.2 GJ/yr` / `1,737.28 kCZK/km-yr`, `85,010.1 GJ/yr` / `3,369.37 kCZK/km-yr`) and Dolina Step 3 band `[3,800.0, 4,286.4]`, with 0/343 independent Cartesian flips and 0 worst-case opposite-corner band flips.
- **Fingerprint & Heart:** `guard.py surface task22` PASS (0 promoted pairs); `guard.py heart task22` WARN only (`repeat.deliverables` csv+xlsx against `task6`/`task37`, 0 BLOCK, skeleton severity `none`, all 3 lessons zero-build open lessons). The CSV + workbook pair is directly required by `prompt.txt` and natural to Schedule DH-7 regulatory ETL filing.
- **Containers, Golden Realism, & Rebuilds:** `golden/mts_2027_modernization_slate.xlsx` audited under `golden-realism` (authentic utility sheet names and benchmark labels, zero author jargon, Calc-recalculated with 0 formula errors, normalized via `postprocess.normalize_ooxml`); `audit_containers.py task22` PASS (`0 FAIL, 0 WARN`) across all pack PDFs, XLSXs, `target.zip`, golden XLSX, and `golden.zip`; two independent rebuilds byte-for-byte identical; `gates.py task22 --full` PASS (`14 gates, 0 FAIL, 2 WARN`).
