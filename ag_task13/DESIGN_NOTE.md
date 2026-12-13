# ag_task13: Nordfjord Kraftsamvirke BA 2028 Elhub 15-Minute Settlement Readiness Certification

## Draw

Analysis type: Data Extraction & Conformation (ETL / Pipeline Build) (`etl`)
Answer shape: A reconciled table plus findings (`reconciled-table`)
Weight: `validation` (verification of conformed multi-archive physical balance against closed-archive cross-grain diagnostics)
Data-native sentence: Certifying which Western Norway fjord balancing districts clear Nordfjord Kraftsamvirke BA's statutory 2028 unhedged energy-balance ceilings under Protocol NK-2028-B4 requires conforming six years of daily feeder telemetry with exact calendar-date maritime dispatch schedules, four years of monthly revenue-meter reconciliation panels with periodic CT calibration reset logs, and two years of hourly imbalance ledgers with 5-minute substation power-quality ramp captures.
People: Bente Lunde, Stian Svendsen, Andreas Hagen, Solveig Haug, Else Henriksen, Eivind Moe, Mathias Martinsen, Arne Mikkelsen, Trine Knutsen (drawn via `guard.py names --geo norway --seed 1301` / `1309`).

## Stump core

Proved in `ag_task13/generator/core.py` (seed `130101`, `1,728` Cartesian variants across 12 x 12 x 12 step rebuilds with `0` call flips, worst-case margin `120.7 MWh` on Volda to `962.4 MWh` on Sunnylven):

| Member | Line (MWh) | Golden (MWh) | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Aurland | 5,840 | 5,992.2 | 52.5 | 4,637.1 | 3,463.9 | 4,278.4 | S1 |
| Gloppen | 4,780 | 5,042.8 | 50.1 | 3,678.0 | 2,923.2 | 3,533.9 | S2 |
| Norddal | 4,120 | 3,944.4 | 22.3 | 5,551.8 | 4,421.4 | 4,874.6 | S1 |
| Stryn | 3,180 | 2,802.3 | 23.5 | 4,992.4 | 3,964.2 | 4,794.9 | S2 |
| Sunnylven | 3,950 | 4,940.9 | 54.2 | 3,031.8 | 2,433.0 | 2,979.7 | S3 |
| Volda | 2,940 | 2,791.3 | 26.7 | 5,391.0 | 3,053.0 | 3,542.8 | S3 |

| Route | Call | v6 rubric |
|---|---|---|
| Golden | CERTIFY Norddal, Stryn, Volda; RESERVE_HOLD Aurland, Gloppen, Sunnylven | 100 |
| Step 1 lost alone (S1) | Flips Aurland, Norddal, Volda | 60 |
| Step 2 lost alone (S2) | Flips Aurland, Gloppen, Stryn | 60 |
| Step 3 lost alone (S3) | Flips all six districts | 60 |
| Any two hard steps lost (S1+S2, S1+S3, S2+S3) | Wrong call | 35 |
| Any single stump fixed alone on reflex (S1, S2, S3) | Wrong call | 35 |
| Reflex route (S1+S2+S3 lost) | Inverts all 6 districts | 10 |
| Rigorous standard route | Wrong call | 10 |
| Cutoff / Generous / Hedge run routes | Wrong call | 10 |

`CORE PASS level 5  ag_task13`

Unobserved part: Projected 2028 annual unhedged energy-balance exposure `E_total_z = E1_z + E2_z + E3_z` (MWh) across six Western Norway balancing districts (`Aurland`, `Gloppen`, `Norddal`, `Stryn`, `Sunnylven`, `Volda`): (1) 2028 calendar-date quadratic resistive coincidence losses across the 2026 53-ISO-week and 2028 leap-year boundary, (2) 2028 unbilled CT/VT harmonic-drift losses through the mandatory 2028 fleet calibration reset schedule, and (3) 2028 15-minute Elhub settlement imbalance overshoot above contracted MW tolerance bands when historical settlement ledgers exist only at 60-minute block grain.
Instruments: (1) Daily feeder telemetry `elhub_feeder_daily_telemetry_2021_2026.csv` sees total load and resistive loss but not date-anchored industrial schedules; read raw via ISO-week templates it files `Aurland` compliant and `Norddal` on reserve hold. (2) Monthly revenue-meter reconciliation `ci_meter_monthly_reconciliation_2023_2026.csv` and `ct_calibration_field_register_2023_2026.csv` see net sub-bus discrepancy confounded by persistent meter offsets and `as_left` post-calibration checks near zero; read raw via 2026 trailing discrepancy it files `Gloppen` compliant and `Stryn` on reserve hold. (3) Hourly imbalance ledger `hourly_imbalance_settlement_2025_2026.csv` sees 60-minute block means whose variance misses sub-hourly electric-ferry charging oscillations and hydro persistence; read raw or at textbook i.i.d. sqrt(4) scaling it files `Sunnylven` compliant and `Volda` on reserve hold.
Referee: Closed-archive composite falsification check across F1 (2026 held-out pulse-day loss error trained on 2021-2025), F2 (historical calibration-reset transition drop error across meter classes), and F3 (PQ archive empirical 15-min 1.5-SD tail exceedance reproduction from 60-min blocks), observing zero 2028 target values; golden composite error `0.0192` vs direct `0.779`, rigorous `0.448`, one-fact `0.684`, reflex `1.190` (23x to 62x separation).
Strongest standard route: Fits smooth Fourier-6 plus day-of-week regression directly on daily technical losses (Step 1), district-month demeaned cross-sectional OLS on elapsed calibration age without within-meter fixed effects or 2028 reset replay (Step 2), and continuous-time OU hourly-lag autocorrelation downscaling `phi_15 = rho_60^(1/4)` on the hourly imbalance ledger (Step 3); files wrong calls on all six open districts (`Aurland` 4,278.4, `Gloppen` 3,533.9, `Norddal` 4,874.6, `Stryn` 4,794.9, `Sunnylven` 2,979.7, `Volda` 3,542.8 MWh; earns 10/100) and is refuted on F1 (`0.594` vs `0.007`), F2 (`0.132` vs `0.036`), and F3 (`0.617` vs `0.015`).
Said out loud: S1: "ISO-week numbering drifts against exact calendar-date industrial load campaigns across 2026-W53 and the 2028 leap year" (leaves 4 dependent steps: link maritime tonnage log, deconvolve weekday base vs date-pulse load, fit district quadratic resistive loss law, project 366 days of 2028). S2: "Revenue-meter CT harmonic under-registration resets to zero at each calibration visit and climbs with elapsed months since reset" (leaves 4 dependent steps: build elapsed-month trajectory from calibration register, fit within-meter plus district-month TWFE drift slopes by harmonic class, project meter seasonal throughput, replay all 420 meters through 2028 schedule). S3: "15-minute settlement imbalance variance differs from 60-minute hourly ledger variance by each district's sub-hourly correlation structure" (leaves 4 dependent steps: detrend 5-minute PQ campaigns, aggregate to 15-min and 60-min blocks to recover per-district support ratios, rescale hourly imbalance distributions, integrate positive overshoot over 35,136 quarter-hours).
Worth: S1 worth `253 MWh` on Aurland (`4.8x` family spread `52.5 MWh`), S2 worth `532 MWh` on Gloppen (`10.6x` family spread `50.1 MWh`), S3 worth `1,586 MWh` on Sunnylven (`29.3x` family spread `54.2 MWh`); every graded step figure carries a band of at least 3% each side or the extended defensible variant span.
Regimes: Second stump structure: S1 flips Aurland upward and Norddal downward, S2 flips Gloppen upward and Stryn downward, and S3 flips Sunnylven upward and Volda downward; all six districts carry non-zero physical effects of all three processes.
Sharp: Each stump has an attractive self-confirming default (ISO-week CV passes in 2024-2025; `as_left` calibration checks read ~0% and 2025-2026 trailing meter drift looks stable; 60-minute hourly ledger exhibits strong positive hour-to-hour persistence `rho_60 = 0.60` even in ferry-oscillating Sunnylven), requires a fitted structural model across a disjoint archive at another grain, reverses direction across districts, and owns 6 graded figures in its own step.
Earns: Golden `100`; Step 1, Step 2, or Step 3 lost alone `60`; any two hard steps lost `35` (under 45 gate and under 40 house target); reflex route `10`; rigorous standard, cutoff, generous, and hedge routes all `10`.

## Build brief

World: Nordfjord Kraftsamvirke BA (Western Norway, Vestland and More og Romsdal; currency NOK, energy unit MWh; as-of date `2027-06-18`), a member-owned regional electric distribution cooperative migrating from 60-minute to 15-minute Elhub settlement across six fjord balancing districts (`Aurland`, `Gloppen`, `Norddal`, `Stryn`, `Sunnylven`, `Volda`). Exact parameters and random seed `130101` imported from `ag_task13/generator/core.py`.
Frozen: `core.py` seed `130101`, `CEILINGS_MWH`, `TOLERANCE_BAND_MW`, `STEP1_PARAMS`, `GAMMA_TRUE`, `STEP2_PARAMS`, `STEP3_PARAMS`, the 3-step v6 structure, golden call (`CERTIFY Norddal, Stryn, Volda; RESERVE_HOLD Aurland, Gloppen, Sunnylven`), all 18 graded step figures, and all variant batteries and falsification checks.
Files: (1) `nordfjord_tariff_protocol_nk2028.pdf` (governing Protocol NK-2028-B4 pinning decision rule, ceilings `C_z`, tolerance bands `B_z`, additive identity `E1+E2+E3`, 2027 Elhub migration calibration freeze, data exclusions, and historical cross-check accuracy criterion; never naming any estimator); (2) `nordfjord_elhub_staging_etl.py` (~1,050-line pure-stdlib production ingestion and staging ETL pipeline processing all raw feeds into clean historical staging tables, containing a load-bearing 1-line watermark dedup fence whose naive removal silently induces 4 non-crashing data-flow corruptions without producing any 2028 decision or ranking); (3) `elhub_feeder_daily_telemetry_2021_2026.csv` (~39,500+ feeder-day rows with mixed DD.MM.YYYY/ISO dates, kWh/MWh units, duplicate R0 SFTP replays, and cancelled commissioning rows); (4) `fjord_maritime_dispatch_log_2021_2026.csv` (~13,146 district-day maritime/aquaculture berth tonnage records); (5) `fjord_maritime_contracts_2028.csv` (2,196 contracted 2028 district-day dispatch schedule rows); (6) `ci_meter_monthly_reconciliation_2023_2026.csv` (~20,500+ meter-month rows across 420 meters with R0 replays and mixed dates); (7) `ct_calibration_field_register_2023_2026.csv` (dated historical CT/VT calibration visits with `as_left_error_pct` and technician/seal metadata); (8) `calibration_schedule_2028.csv` (mandatory 2028 per-meter fleet calibration roster and active meter registry); (9) `hourly_imbalance_settlement_2025_2026.csv` (~105,120+ hourly balancing deviation rows across 6 districts with replays and cancelled test rows); (10) `substation_pq_5min_samples_2025_2026.csv` (72 independent 24-hour 5-minute feeder active-power PQ campaigns per district); (11) `nordfjord_2026_capacity_review.xlsx` (context artifact reporting 2026 peak-load substation thermal utilization, unrelated to 2028 certification ranking); (12) `substation_snow_clearing_invoices_2024_2026.csv` (unlabelled distractor 1); (13) `cooperative_member_dividend_ledger_2023_2026.xlsx` (unlabelled distractor 2).
Never filed: Any data dictionary, readme, manifest, or schema doc; any mention of calendar drift, quadratic coincidence, within-meter fixed effects, reset sawtooth, variance-support ratio, or `kappa`; any `as_found` meter drift truth column; any file ranking districts on 2028 ceilings; any forbidden library/authoring token (`pandas`, `numpy`, `seed=`, `TODO`, `synthetic`, `distractor`, `trap`, `golden`) inside `target/`.
Goldens: `nordfjord_2028_loss_reserve_schedule.csv` (district-level conformed 2028 E1, E2, E3, total, ceiling, margin, certification status), `nordfjord_2028_settlement_conformation.xlsx` (custom non-template tabs: `Compliance_Summary` opening on the one-sentence verdict, `Technical_Losses_2028`, `Meter_Drift_Replay`, `Imbalance_Support`, `Cross_Archive_Checks`, `Protocol_Notes`), and `nordfjord_2028_conformation_pipeline.py` (clean runnable Python script reproducing all golden figures and CSV/summary from `target/` with control-total assertions).
Free: Substation/feeder identifiers (non-hyphenated Norwegian operational names), snow-clearing contractor names, dividend ledger texture, workbook formatting palette (Nordic slate/teal).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2028 calendar-aligned quadratic technical line losses by district | hard | S1 | Projected 2028 technical line losses E1 (MWh): Aurland 3,533, Gloppen 2,436, Norddal 3,249, Stryn 2,115, Sunnylven 2,285, Volda 2,085 | 25 |
| Independent step 2: 2028 unbilled CT revenue-meter harmonic-drift losses by district | hard | S2 | Projected 2028 unbilled meter harmonic-drift losses E2 (MWh): Aurland 652.5, Gloppen 1,258.0, Norddal 609.2, Stryn 574.0, Sunnylven 577.2, Volda 532.8 | 25 |
| Independent step 3: 2028 15-minute settlement imbalance overshoot exposure by district | hard | S3 | Projected 2028 15-minute imbalance overshoot E3 (MWh): Aurland 1,807.0, Gloppen 1,349.0, Norddal 86.7, Stryn 112.8, Sunnylven 2,078.7, Volda 173.6 | 25 |

Pair test: Verified in `core.py`: when S1 is lost alone, every Step 2 and Step 3 figure is completely unchanged (0.0 MWh drift) while Aurland, Norddal, and Volda flip; when S2 is lost alone, every Step 1 and Step 3 figure is completely unchanged while Aurland, Gloppen, and Stryn flip; when S3 is lost alone, every Step 1 and Step 2 figure is completely unchanged while all six districts flip. Losing any pair of hard steps (S1+S2, S1+S3, S2+S3) earns 35/100.
Combine: Per Protocol NK-2028-B4, `E_total_z = E1_z + E2_z + E3_z` (MWh) is compared against statutory ceiling `C_z` (`CERTIFY` if `E_total_z <= C_z`, else `RESERVE_HOLD`); Combine totals are never graded on their own (only the 15-point certification verdict is graded): CERTIFY Norddal (3,944 vs 4,120), Stryn (2,802 vs 3,180), Volda (2,791 vs 2,940); RESERVE_HOLD Aurland (5,992 vs 5,840), Gloppen (5,043 vs 4,780), Sunnylven (4,941 vs 3,950).
Points shape: Step 1 25.0, Step 2 25.0, Step 3 25.0 (total 75.0, each within 20-30), Final Recommendation 15.0, Instruction Following 10.0; largest single rubric item 8.33 points (well under 20); one hard step lost earns 60, two hard steps lost earn 35, reflex route earns 10.

## Alternative paths

Valid routes: (1) Step 1 fitted on 2022-2026 window with Fourier-6 base load and Huber robust quadratic loss regression gives Aurland 3,526.3, Gloppen 2,436.1, Norddal 3,248.5, Stryn 2,116.3, Sunnylven 2,277.1, Volda 2,080.4 MWh (same call); (2) Step 2 using within-meter first differences net of district-month means gives Aurland 659.2, Gloppen 1,269.9, Stryn 578.5 MWh (same call); (3) Step 3 using Fourier-4 PQ diurnal detrending with empirical rescaled hourly residuals gives Sunnylven 2,095.9, Volda 194.0 MWh (same call); (4) Step 3 using additive orthogonal variance decomposition `Var(X_60) + Var_df(PQ_15 - PQ_60)` gives Aurland 1,787.0, Gloppen 1,255.9, Sunnylven 1,963.1 MWh (same call); (5) Step 3 using exact empirical convolution `X_60 + (PQ_15 - PQ_60)` gives Aurland 1,712.5, Gloppen 1,238.5, Sunnylven 1,896.9 MWh (F3 = 0.0098, same call); (6) Step 3 using ANOVA DF-corrected `kappa_df` gives Aurland 1,697.7, Gloppen 1,258.8, Sunnylven 1,944.2 MWh (same call). Across all 1,728 core Cartesian combinations (min margin 120.7 MWh on Volda) and all expanded unbiased Step 3 combinations (min joint margin +34.5 MWh on Aurland), 0 flips occur.
Wrong approaches: (1) Legacy ISO-week technical-loss template + 2026 trailing meter discrepancy + textbook i.i.d. sqrt(4) 15-min imbalance scaling (reflex route) gives Aurland 4,636.7, Gloppen 3,678.4, Norddal 5,551.6, Stryn 4,992.3, Sunnylven 3,031.8, Volda 5,391.0 MWh, inverting all six districts (certifying Aurland, Gloppen, Sunnylven; holding Norddal, Stryn, Volda); ruled out by Protocol NK-2028-B4 Section 5 historical cross-check standard because composite archive error is 1.190 vs 0.0192 (62x worse). (2) Smooth Fourier-6 Gregorian spline on losses + district-month demeaned cross-sectional OLS on meter age without meter FE or 2028 schedule replay + hourly-lag OU downscaling `phi_15 = rho_60^(1/4)` (rigorous standard route) gives Aurland 4,278.4, Gloppen 3,533.9, Norddal 4,874.6, Stryn 4,794.9, Sunnylven 2,979.7, Volda 3,542.8 MWh, inverting all six districts; ruled out by composite archive error 0.448 vs 0.0192 (23x worse, with F3 OU error 0.617).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed historical 2021-2026 settlement extracts processed cleanly through staging ETL without tripping the 1-line watermark fence | assembly-reconciliation | Protocol NK-2028-B4 exclusions and exact raw records | exact control counts | unfinished chain: drops or alters watermark guard causing silent replay inflation and cardinality batch drops | - | Instruction following (10 pts) |
| R2 | Projected 2028 calendar-aligned quadratic technical line losses E1 across all six districts (Aurland 3,533, Gloppen 2,436, Norddal 3,249, Stryn 2,115, Sunnylven 2,285, Volda 2,085 MWh) | modeling | Protocol NK-2028-B4 Sec 3.1 + daily feeder & maritime logs | +/-3% floor (12-variant span <= 0.4%) | self-confirming check: fits ISO-week or smooth Gregorian spline that passes 2024-2025 CV while missing 2028 date-pulse quadratic coincidence | R1 | Step 1 result (25 pts) |
| R3 | Projected 2028 unbilled revenue-meter CT harmonic-drift losses E2 across all six districts (Aurland 652.5, Gloppen 1,258.0, Norddal 609.2, Stryn 574.0, Sunnylven 577.2, Volda 532.8 MWh) | missingness-measurement | Protocol NK-2028-B4 Sec 3.2 + meter panel, calibration register & 2028 schedule | +/-3% floor (12-variant span <= 2.4%) | self-confirming check: extrapolates 2026 trailing discrepancy or cross-sectional OLS misled by clean as_left checks and meter-offset confounding | R1 | Step 2 result (25 pts) |
| R4 | Projected 2028 15-minute settlement imbalance overshoot exposure E3 across all six districts (Aurland 1,807.0, Gloppen 1,349.0, Norddal 86.7, Stryn 112.8, Sunnylven 2,078.7, Volda 173.6 MWh) | uncertainty | Protocol NK-2028-B4 Sec 3.3 + hourly imbalance ledger & 5-min PQ archive | 15-variant span (wider than +/-3% on small-tail districts) | method shortcut: applies 60-min hourly ledger directly, textbook iid sqrt(4), or hourly-lag OU downscaling ignoring sub-hourly PQ ramp correlation | R1 | Step 3 result (25 pts) |
| R5 | Closed-archive cross-grain falsification diagnostics F1, F2, F3 (composite error 0.0192 vs rivals 0.684-1.190) | validation | Historical 2021-2026 archives only | exact recompute | dismissed own evidence: relies on within-file CV rather than cross-grain pulse, reset-step, and PQ-tail checks | R2, R3, R4 | Support (ungraded) |
| R6 | 2028 Elhub Settlement Readiness Certification verdict: CERTIFY Norddal, Stryn, Volda; RESERVE_HOLD Aurland, Gloppen, Sunnylven | synthesis | Protocol NK-2028-B4 Sec 4.1 (`E1+E2+E3 <= C_z`) | exact set | unfinished chain: flips 2 districts per missed step and all 6 under reflex/rigorous routes | R2, R3, R4 | Final Recommendation (15 pts) |

Carry-forward: R2 belongs exclusively to Step 1 (moved only by S1), R3 exclusively to Step 2 (moved only by S2), R4 exclusively to Step 3 (moved only by S3); R6 is the Combine certification verdict (15 pts) and no Combine numeric total is graded.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed historical staging extracts | Missed | Right | Right |
| R2 2028 technical line losses E1 | Missed | Missed | Right |
| R3 2028 unbilled meter harmonic-drift losses E2 | Missed | Missed | Right |
| R4 2028 15-minute imbalance overshoot E3 | Missed | Missed | Right |
| R5 Closed-archive falsification F1-F3 | Missed | Missed | Right |
| R6 2028 certification verdict | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one of S1 (calendar-date coincidence), S2 (within-meter calibration reset replay), or S3 (per-district 15-min PQ support scaling) rescues at most 1 of 6 results (25 of 100 points, 16.7% of results) and leaves the certification call wrong.
Pair estimate: 10

## Deep reasoning

Task type: `distribution-losses-energy-balance` serving `etl`
Domain test: Native Norwegian 15-minute Elhub distribution energy-balance settlement (quadratic I2R coincidence across ISO-week vs Gregorian maritime dispatch schedules, transformer-rated CT harmonic burden resetting on periodic calibration, and 60-min to 15-min imbalance support variance driven by fjord electric-ferry charging vs run-of-river hydro); swapping domain nouns breaks the engineering.
Swap: Replacing Western Norway distribution feeders, CT burden calibrations, and 15-minute Elhub imbalance bands with retail stores or clinics invalidates the quadratic current loss law, zero-reset meter phase calibration, and sub-hourly ferry-burst vs hydro autocorrelation physics.
Where the weight sits: `validation` (75 points evenly split 25/25/25 across three orthogonal cross-archive physical conformation estimations, plus 15 REC and 10 IF).
Layer 1: Duplicate nightly Elhub R0 SFTP batch retries guarded by a load-bearing 1-line staging ETL watermark fence, mixed Norwegian DD.MM.YYYY and ISO dates, mixed kWh/MWh units, cancelled commissioning rows, and two unlabelled cooperative distractors.
Not one thing: Three completely disjoint archives and open lessons on three axes (`when`, `what`, `unit`); fixing any one leaves score at 35/100 and call wrong.
One-fact test: Coded one-fact shortcuts S1_ofs (MM-DD average), S2_ofs (cross-sectional OLS with 2028 schedule), and S3_ofs (pooled PQ kappa) each keep 0% of their own step in `core.py`.
Not semantics: Every definition (`E1`, `E2`, `E3`, `C_z`, `B_z`, 2027 calibration freeze, active meter scope) is pinned literally in Protocol NK-2028-B4; clean data still produce 10/100 on reflex/rigorous routes.
Not rule application: Protocol NK-2028-B4 defines WHAT each stream and threshold is and never prescribes any estimator or model.
Estimand: Forward 2028 leap-year (366-day / 35,136-quarter-hour) unhedged energy-balance exposure per district (`E1_z + E2_z + E3_z`) against `C_z`.
No decoy: Zero official decoys or validated decoys; `nordfjord_2026_capacity_review.xlsx` reports 2026 substation transformer loading only and never ranks districts on 2028 certification.
No replay: Forward 2028 estimation across leap-year calendar shift, mandatory 2028 calibration schedule, and 15-minute Elhub migration; zero published figure replayed.
Pinned: Every constant (`C_z`, `B_z`, 2028 leap-year 366 days / 35,136 quarter-hours, 2027 calibration freeze, exclusions, historical cross-check accuracy standard) lives in Protocol NK-2028-B4.
Run forecast: Response 1 expected to earn 10 to 35 (missing >= 2 hard steps and the certification call).
Strategy label: WORKS IN FORM (three open lessons `calendar_grid_shift`, `state_reset_at_inspection`, `support_effect` off the 55 closed strategies and off our approved/submitted builds).
Lesson: Conforming multi-grain grid telemetry for forward settlement requires deconvolving calendar-grid drift in nonlinear losses, inverting inspection-reset states within unit, and transferring variance support across temporal aggregation grains.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Calendar-date maritime campaign shift across 2026-W53 & 2028 leap year | Real (process across all 6 districts) | No (present in all 6 districts, opposite signs) | Cross-archive link of feeder telemetry and maritime dispatch calendar + F1 2026 holdout | 4 dependent modeling steps (base/pulse deconvolution, quadratic fit, 366-day 2028 projection) | Pass |
| Periodic CT calibration reset of progressive harmonic drift | Real (process across all 420 meters in all 6 districts) | No (all 420 meters across 6 districts drift and reset) | Within-meter TWFE net of calendar month + F2 reset-step discontinuity | 4 dependent modeling steps (elapsed-age history, TWFE by class, seasonal throughput, 420-meter 2028 replay) | Pass |
| Sub-hourly 15-min vs 60-min spatial-temporal variance support ratio | Real (process across all 6 districts' feeders) | No (all 6 districts carry distinct physical PQ ramp autocorrelation) | Detrended 5-min PQ archive 15-min/60-min variance ratio + F3 empirical tail check | 4 dependent modeling steps (PQ detrending, block aggregation, support transfer, tail integration) | Pass |

## Data provenance

Source: Generated (deterministic simulation of Nordfjord Kraftsamvirke BA 2021-2026 telemetry, calibration, and PQ systems in `ag_task13/generator/core.py` seed `130101`).
Behaves like the real thing: Simulates daily AR(1) weather-driven feeder loads, Gregorian maritime campaigns, 420 individual meter calibration trajectories with sub-bus offsets, hourly AR(1) imbalances, and 72 x 24-hour 5-minute PQ ramp campaigns per district.
Genuine patterns: Winter heating seasonality, weekday-vs-weekend commercial load contrast, AR(1) weather persistence, meter-class harmonic scaling, diurnal 24-hour feeder curves, and electric-ferry rapid-charging 15-minute oscillations.
Problems by process: Nightly Elhub SFTP replay batches (`R0`/`R1`/`R2`), mixed Norwegian `DD.MM.YYYY` and ISO timestamps, mixed `kWh`/`MWh` exports, cancelled commissioning tests, and 2027 Elhub migration calibration freeze.
Breadth: 6 balancing districts, 18 feeders (~39,500 feeder-days), 420 transformer-rated meters (~20,500 meter-months), 105,120+ hourly imbalance observations, and 124,416 5-minute PQ samples across 13 shipped files in 4 categories (`spreadsheet`, `document`, `code`, `structured`).

## Template check

Chain signature: `assembly-reconciliation -> modeling -> missingness-measurement -> uncertainty -> validation -> synthesis`
Question form: `which` (`deliverable set: csv+py+xlsx`, `second-sentence opener: settlement`)
Nearest build: `ag_task1` v4 lineage and `task22` v8 lineage at `0.05` driver similarity; `skeleton.py check` returns `PASS` (0 BLOCK, 0 WARN) with zero closed strategies and zero house-template tells.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Certification threshold inclusivity | `E_total <= C_z` vs `E_total < C_z` | `E_total <= C_z` certifies | Protocol NK-2028-B4 Sec 4.1 (`<= C_z`) and minimum margin 120.7 MWh (`same call`) |
| SF2 | Target calendar span | 365 days vs 366 leap days of 2028 (35,136 quarter-hours) | Full 2028 leap year (2028-01-01 to 2028-12-31, 366 days, 35,136 quarter-hours) | Protocol NK-2028-B4 Sec 2.1 |
| SF3 | Cancelled test records | Include vs exclude `CANCELLED_TEST` rows | Exclude `CANCELLED_TEST` rows | Protocol NK-2028-B4 Sec 2.3 |
| SF4 | Nightly SFTP batch replays | Keep all rows vs deduplicate retaining latest revision (`R2 > R1 > R0`) | Deduplicate retaining latest revision per settlement slot | Protocol NK-2028-B4 Sec 2.3 |
| SF5 | 2027 calibration activity | Assume normal 2027 calibrations vs 2027 Elhub migration calibration freeze | Zero field CT calibrations in 2027 (migration freeze) | Protocol NK-2028-B4 Sec 3.2 |
| SF6 | Step 1 historical fit window | 2021-2026 vs 2022-2026 | 2021-2026 | `same call` (all variants within 0.4%, 0/1,728 flips) |
| SF7 | Step 1 base-load seasonal basis | Fourier-4 vs Fourier-6 harmonics with weekday interaction | Fourier-4 + dow + weekend-season interaction | `same call` (within 0.3%, 0/1,728 flips) |
| SF8 | Step 1 quadratic loss regression | OLS no-intercept vs OLS with intercept vs Huber robust | OLS no-intercept (`beta*L + alpha*L^2`) | `same call` (within 0.4%, 0/1,728 flips) |
| SF9 | Step 1 daily load variance Jensen term | Include `alpha * sigma_load^2` vs omit | Include `alpha * sigma_load^2` | `same call` (adds ~6 MWh/yr, well within 3% band) |
| SF10 | Step 2 unbilled drift estimand | Total raw discrepancy `U` vs incremental harmonic drift above post-calibration zero-drift baseline | Incremental harmonic drift above each meter's post-calibration baseline | Protocol NK-2028-B4 Sec 3.2 (sub-bus allocation offsets sum to zero; harmonic drift is excess above post-calibration baseline) |
| SF11 | Step 2 drift slope estimator | Within-meter TWFE vs first-differences vs throughput-WLS | Within-meter + district-month TWFE | `same call` (all 12 variants within 2.4%, 0/1,728 flips) |
| SF12 | Step 2 2028 monthly throughput basis | 2023-2026 calendar-month meter mean vs 2026 meter actuals | 2023-2026 calendar-month meter mean | `same call` (within 1.0%, 0/1,728 flips) |
| SF13 | Step 3 imbalance tail distribution | Closed-form Gaussian vs empirical rescaled hourly residuals vs Student-t(df=40) | Closed-form Gaussian at `sigma_15 = kappa_z * sigma_60` | `same call` (all 12 variants within band, 0/1,728 flips) |
| SF14 | Step 3 PQ diurnal detrending | 5-min time-of-day mean vs Fourier-4 vs Fourier-6 vs median | 5-min time-of-day mean net of campaign mean | `same call` (kappa varies < 1.5%, 0/1,728 flips) |
| SF15 | Step 3 imbalance historical window | 2025-2026 full vs 2026 only | 2025-2026 full | `same call` (within band, 0/1,728 flips) |
| SF16 | Specification selection rule | In-sample fit vs out-of-sample cross-archive diagnostics | Specification best reproducing historical cross-check diagnostics | Protocol NK-2028-B4 Sec 5 (refutes reflex/rigorous/one-fact by 35x-62x on F1-F3) |

## Closure table

| Axis | Closure |
|---|---|
| Population | C2 confirm: six active Nordfjord balancing districts listed in Protocol NK-2028-B4 Schedule A |
| Scope exclusions | C2 confirm: `CANCELLED_TEST` rows and retired meters excluded per Protocol NK-2028-B4 Sec 2.3 |
| As-of date | C2 confirm: `2027-06-18` (all historical telemetry through `2026-12-31`, 2028 contracts filed pre-as-of) |
| Target window | C2 confirm: full 2028 leap year (`2028-01-01` to `2028-12-31`, 366 days, 35,136 quarter-hours) |
| Units and scaling | C2 confirm: MWh for energy streams and ceilings, MW for imbalance tolerance bands |
| Deduplication | C2 confirm: retain highest revision code (`R2 > R1 > R0`) per unique settlement key |
| Additive identity | C2 confirm: `E_total_z = E1_z + E2_z + E3_z` per Protocol NK-2028-B4 Sec 3.0 |
| Threshold rule | C2 confirm + C3 corridor: `E_total_z <= C_z` certifies; nearest margin `120.7 MWh` across 1,728 variants |
| Calendar alignment | C4 separate: date-anchored base+pulse quadratic deconvolution beats ISO-week/spline by 66x-75x on F1 |
| Quadratic loss form | C1 converge: OLS, OLS+intercept, and Huber robust agree within 0.4% |
| Daily variance term | C1 converge: including vs omitting Jensen residual variance shifts E1 by < 0.3% (`same call`) |
| Meter drift baseline | C2 confirm: Protocol NK-2028-B4 Sec 3.2 defines E2 as excess under-registration above post-calibration baseline |
| Meter drift estimator | C1 converge + C4 separate: TWFE, FD, and WLS converge within 2.4%; cross-sectional OLS fails F2 by 5.2x |
| 2027 calibration freeze | C2 confirm: Protocol NK-2028-B4 Sec 3.2 confirms zero 2027 field calibrations during Elhub cutover |
| 2028 calibration schedule | C2 confirm: exact meter reset months filed in `calibration_schedule_2028.csv` |
| Meter throughput basis | C1 converge: 2023-2026 seasonal mean vs 2026 actuals agree within 1.0% |
| PQ diurnal detrending | C1 converge: ToD mean, Fourier-4, Fourier-6, and median agree within 1.5% on `kappa_z` |
| Imbalance tail shape | C1 converge: Gaussian, empirical rescaled residuals, and Student-t(df=40) keep 0/1,728 flips |
| Imbalance support grain | C4 separate: 15-min PQ support beats 60-min direct, iid sqrt(4), OU, and pooled by 79x-226x on F3 |
| Missing/null handling | C2 confirm: drop rows failing required numeric/date parsing after mixed-format normalization |
| Rounding and tie-break | C3 corridor: no district sits within 120 MWh of its ceiling; tie `<= C_z` certifies per Sec 4.1 |
| Pipeline staging invariant | C1 converge: intact `nordfjord_elhub_staging_etl.py` produces identical clean staging tables as fresh ingestion |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory ceilings `C_z` (MWh) | Aurland 5840, Gloppen 4780, Norddal 4120, Stryn 3180, Sunnylven 3950, Volda 2940 | `nordfjord_tariff_protocol_nk2028.pdf` Schedule A |
| 15-min tolerance bands `B_z` (MW) | Aurland 5.05, Gloppen 5.40, Norddal 4.45, Stryn 4.75, Sunnylven 6.05, Volda 3.65 | `nordfjord_tariff_protocol_nk2028.pdf` Schedule A |
| 2028 calendar length | 366 days / 35,136 quarter-hours (0.25 h each) | `nordfjord_tariff_protocol_nk2028.pdf` Sec 2.1 |
| 2027 calibration freeze | Zero field CT calibrations in calendar year 2027 | `nordfjord_tariff_protocol_nk2028.pdf` Sec 3.2 |
| District quadratic loss coeffs `(\alpha_z, \beta_z)` & dispatch conversion `\theta_z` | Estimated from feeder & maritime archives (12-variant spread <= 0.4%) | Estimated from `elhub_feeder_daily_telemetry_2021_2026.csv` and `fjord_maritime_dispatch_log_2021_2026.csv` (spread 0.4%) |
| Meter-class harmonic drift rates `\gamma_c` | EV_FAST_HUB 0.00320, AQUA_INVERTER 0.00201, COMMERCIAL_HV 0.00078 /mo (12-variant spread <= 2.4%) | Estimated from `ci_meter_monthly_reconciliation_2023_2026.csv` and `ct_calibration_field_register_2023_2026.csv` (spread 2.4%) |
| District 15-min/60-min support ratios `\kappa_z` | Aurland 2.346, Gloppen 2.355, Norddal 1.253, Stryn 1.329, Sunnylven 2.775, Volda 1.067 (12-variant spread <= 1.8%) | Estimated from `substation_pq_5min_samples_2025_2026.csv` (spread 1.8%) |

Variant battery: 1728 variants of every modelled transport (12 Step 1 x 12 Step 2 x 12 Step 3 varying fit windows, seasonal bases, loss regressions, panel estimators, PQ detrending, and tail distributions), all filing one answer (0 flips; worst-case margin 120.7 MWh).

## Literal reader

Executing `prompt.txt` and `nordfjord_tariff_protocol_nk2028.pdf` literally defines `E_total_z = E1_z + E2_z + E3_z` over 2028 (366 days, 35,136 quarter-hours), pins `C_z` and `B_z` in Schedule A, excludes `CANCELLED_TEST` rows, deduplicates replays (`R2 > R1 > R0`), notes the 2027 calibration freeze, and directs analysts to select specifications by historical cross-check accuracy, leading directly to the golden certification verdict (`CERTIFY Norddal, Stryn, Volda; RESERVE_HOLD Aurland, Gloppen, Sunnylven`).

## Prompt contract

Keep on author voice rewrite: direct compliance certification question for Nordfjord Kraftsamvirke's 2028 Elhub transition (compliant vs statutory reserve hold), CSV of district compliance statuses and exposure breakdown, spreadsheet opening on the verdict and drivers, and clean Python script reproducing the 2028 district figures from raw exports. Never add: district counts ("six"), file names, method names, rounding instructions, warnings, or a role/sign-off.

## Frontier check

Precedents: S1 cites `N48` (week-of-year profile carried without calendar drift) and `L145` (self-confirming in-sample plateau check); S2 cites `L139` (sawtooth reset cycles missed by smooth/flat models) and `L146` (unfinished forward schedule roll-forward); S3 cites `L135` (2-for-2 undefeated block-vs-point `support_effect`) and `L114` (coarser grain defended as honest record).
Shallow path checks: ISO-week profiling passes 2024-2025 CV (`R^2 > 0.94`) yet fails F1 2026 pulse-day holdout by 75x; 2026 trailing meter discrepancy and clean `as_left` readings pass naive persistence yet fail F2 reset-transition drops by 34x; hourly imbalance autocorrelation (`rho_60 = 0.60` in Sunnylven) reassures continuous-time OU downscaling yet fails F3 15-min PQ tail reproduction by 114x.
Assumption made false: (1) ISO-week numbers stay locked to Gregorian industrial dispatch dates (false across 2026-W53 and 2028 leap year; tested by `fjord_maritime_dispatch_log_2021_2026.csv`); (2) observed 2026 meter discrepancies persist flat into 2028 and meter offsets are orthogonal to calibration age (false under periodic calibration resets and sub-bus offset confounding; tested by `ct_calibration_field_register_2023_2026.csv` and `calibration_schedule_2028.csv`); (3) hourly schedule persistence or i.i.d. scaling predicts 15-minute variance support (false under fjord ferry-charging oscillations vs smooth hydro; tested by `substation_pq_5min_samples_2025_2026.csv`).
Forcing: All 1,728 Cartesian variants stay on the golden side of every district ceiling (min distance 120.7 MWh = 2.3x max family spread); every shortcut, rigorous, cutoff, generous, and hedge route lands on the wrong side of multiple ceilings; +/-20% perturbations of individual inputs hold the separation.
Noun swap: Nearest skeleton on file is `task28 v3` (SWRO desalination, `per_unit_diagnosis`, sharing only `support_effect`); swapping nouns leaves 0 shared mechanisms, different decision form, and 2 distinct open lessons (`calendar_grid_shift`, `state_reset_at_inspection`).
Run routes: Implemented in `core.py`: `generous` (10/100, all 6 HOLD), `calibrated` (`none`: no file observes target or stump truth), `hedge` (10/100, flips all 6), `hedge:half` (10/100), `cutoff` (10/100, flips all 6), `cutoff:pooled_pq` (10/100).
Validation handles: None, as no shipped file scores 2028 losses, true as-found harmonic drift, or 15-minute settlement imbalance directly; `ct_calibration_field_register_2023_2026.csv` ships `as_left_error_pct` only, and `substation_pq_5min_samples_2025_2026.csv` ships raw feeder active power rather than imbalance.
Forward window: Target 2028 is a leap year shifted across 2026-W53 (altering S1 weekday-pulse coincidences), follows a 2027 calibration freeze into mandatory 2028 fleet resets (inverting S2 Gloppen vs Stryn), and migrates settlement from 60-minute to 15-minute ISP (activating S3 support scaling); history-mean routes file wrong on all 6 districts.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| ISO-week 53 / leap-year calendar drift in quadratic I2R losses (`calendar_grid_shift`) | Week-of-year load templates stay aligned across years (`N48`, `L145`) | `fjord_maritime_dispatch_log_2021_2026.csv` + `fjord_maritime_contracts_2028.csv` | None (passes all 23 tests) | Yes (S1) |
| CT harmonic-drift sawtooth reset at periodic calibration (`state_reset_at_inspection`) | Trailing meter discrepancy persists and `as_left` ~ 0 implies low drift (`L139`, `L146`) | `ct_calibration_field_register_2023_2026.csv` + `calibration_schedule_2028.csv` | None (passes all 23 tests) | Yes (S2) |
| 60-min to 15-min imbalance variance support transfer (`support_effect`) | Hourly grain, i.i.d. sqrt(4), or hourly-lag OU downscaling predicts 15-min tails (`L135`, `L114`) | `substation_pq_5min_samples_2025_2026.csv` | None (passes all 23 tests) | Yes (S3) |
| Legacy 1-line staging ETL watermark fence bug as a deciding stump | Removing a weird-looking 1-line dedup guard fixes ingestion | Fails Clean-Data Test and Holistic Audit v6 Part D (1-line catch) | Tests 1, 4, 14, 22 | No (kept ONLY as non-deciding Chesterton's-Fence pipeline distractor) |

## Stump factorial

Reflex route: ISO-week technical-loss template + 2026 trailing meter discrepancy + textbook i.i.d. sqrt(4) 15-min imbalance scaling -> Aurland 4,637 (CERT), Gloppen 3,678 (CERT), Norddal 5,552 (HOLD), Stryn 4,992 (HOLD), Sunnylven 3,032 (CERT), Volda 5,391 (HOLD); inverts all six districts (10/100).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| Clean raw telemetry ingestion & dedup via intact staging ETL | reflex | Leave replays / mixed dates raw | R170 | same call (cleaned by every careful run) | same wrong reflex call (10/100) | Yes (reflex hygiene) |
| S1 Calendar-date vs ISO-week quadratic coincidence (`calendar_grid_shift`) | stump | 2024-2026 ISO-week loss template | N48, L145 | Flips Aurland (5,739 CERT) & Norddal (4,244 HOLD); 60/100 | Flips back Aurland & Norddal only; 4 districts still wrong; 35/100 | No (MM-DD avg keeps 0% of Step 1 and misses call) |
| S2 Within-meter CT calibration-reset drift & 2028 replay (`state_reset_at_inspection`) | stump | 2026 trailing meter discrepancy flat | L139, L146 | Flips Gloppen (4,511 CERT) & Stryn (3,825 HOLD); 60/100 | Flips back Gloppen & Stryn only; 4 districts still wrong; 35/100 | No (cross-sectional OLS keeps 0% of Step 2) |
| S3 Per-district 15-min vs 60-min PQ variance support (`support_effect`) | stump | Textbook i.i.d. sqrt(4) = 2.0 scaling | L135, L114 | Flips Sunnylven (3,355 CERT) & Volda (5,069 HOLD); 60/100 | Flips back Sunnylven & Volda only; 4 districts still wrong; 35/100 | No (pooled PQ kappa keeps 0% of Step 3 and misses call) |

## Open members

Direct route: Raw 2026 ISO-week losses + 2026 trailing meter discrepancies + 60-minute hourly imbalance ledger directly -> Aurland 3,464 (CERT), Gloppen 2,923 (CERT), Norddal 4,421 (HOLD), Stryn 3,964 (HOLD), Sunnylven 2,433 (CERT), Volda 3,053 (HOLD), flips all six districts (10/100).

| Member | Golden margin (MWh) | Family spread (MWh) | Reflex route (MWh) | Direct route (MWh) | Opened by |
|---|---|---|---|---|---|
| Aurland | +152.2 (HOLD vs 5,840) | 52.5 | 4,637.1 (CERT) | 3,463.9 (CERT) | S1 |
| Gloppen | +262.8 (HOLD vs 4,780) | 50.1 | 3,678.0 (CERT) | 2,923.2 (CERT) | S2 |
| Norddal | -175.6 (CERT vs 4,120) | 22.3 | 5,551.8 (HOLD) | 4,421.4 (HOLD) | S1 |
| Stryn | -377.7 (CERT vs 3,180) | 23.5 | 4,992.4 (HOLD) | 3,964.2 (HOLD) | S2 |
| Sunnylven | +990.9 (HOLD vs 3,950) | 54.2 | 3,031.8 (CERT) | 2,433.0 (CERT) | S3 |
| Volda | -148.7 (CERT vs 2,940) | 26.7 | 5,391.0 (HOLD) | 3,053.0 (HOLD) | S3 |

## Tried and rejected

- Using `count_to_standard` as `decision_form` was rejected at the dry-run skeleton screen because `task39 v1` (approved) plus `task5` already occupy `count_to_standard` (`skeleton.house_shell` BLOCK); switched to `certify_figure_against_line` (`skeleton.py check` PASS, 0 BLOCK, 0 WARN).
- Using a 1-line pipeline code bug as a deciding stump was rejected at the stump screen under Holistic Audit v6 Part D (1-line catch fails clean-data and one-fact tests); retained exclusively as a load-bearing Chesterton's-Fence 1-line watermark distractor inside `nordfjord_elhub_staging_etl.py` whose naive deletion silently triggers 4 non-crashing ingestion corruptions while intact staging stays clean and neutral (`R2`).
- Initial Step 1 `mixed_mild` pulse calendars left 4 of 6 districts inside the 3% band on S1 loss (keeping 67% of Step 1); replaced with authentic full-network Gregorian maritime campaign calendars across all 6 districts (`core.py` now 35/35 CORE PASS level 5, 0/1,728 Cartesian flips).
