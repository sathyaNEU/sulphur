# task33 Architecture 9 Design Note: AURC Primary Reference Recalibration Timing (Chile)

## Draw

- Analysis type: data-quality-monitoring
- Answer shape: timeline
- Weight: attribution
- Depth level: 5 (three strictly independent all-hard steps, 25/25/25 + 15 REC + 10 IF)
- Domain / Subdomain: physical-environmental-sciences / sensor-calibration-measurement
- Organisation: Andean University Radiometry Consortium (AURC), operating six high-altitude solar radiometry observatories in northern Chile (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Pampa Salar, Taltal Bluff; currency CLP).
- Decision: Following the 2027-Q2 baseline certification, choose ONE scheduled campaign quarter q* among the eleven candidate quarters from 2027-Q4 through 2030-Q2 (Q02_2027Q4 through Q12_2030Q2, fixing the recurring primary recalibration interval q in {2, ..., 12} quarters) that minimizes annualized equivalent quality-assurance cost J(q) (in CLP millions/year).
- Golden recommendation: Schedule the network-wide primary reference recalibration campaign in **2029-Q1 (Q07_2029Q1, 7-quarter recurring cycle)** at annualized equivalent QA cost **CLP 2,226.31 M/yr** (clearing Q06_2028Q4 at CLP 2,288.28 M/yr by 61.97 M/yr [15.39x 64-variant spread] and Q08_2029Q2 at CLP 2,259.07 M/yr by 32.76 M/yr [7.25x 64-variant spread]).

## Deep reasoning

- Task type: sensor-calibration-measurement (network-wide ISO-9060 / BSRN primary reference recalibration interval optimization under three disjoint radiometric metrology estimations).
- Domain test: Every core mechanism is physical solar-radiometry instrumentation metrology: (1) shared Andean synoptic aerosol variation concealing quiet slow-ramping upstream optical-bench spectral cascades that amplify 2.4x into noisy downstream receivers after a 3-hour advection/propagation lag; (2) radiative night-sky cooling micro-condensation endogenously driving broadband pyranometer dome-heater duty under a solar-battery headroom constraint while dome heating adds modest mean thermal warming (+0.25 W/m^2 per W) alongside strong upper-tail dispersion compression (-0.335 W/m^2 per W, yielding true 90th-percentile slope -0.179 W/m^2 per W); and (3) continuous-time live cavity-watchdog comparator crossings of a smooth second-order thermal-capacitance Gaussian process (CAR(2) / Matern-3/2) logged only at 4-hour WMO synoptic snapshots. Swapping nouns into finance or retail breaks the physical laws and measurement architecture.
- Swap: Swapping observatories into stores or portfolios destroys synoptic aerosol coherence, radiative dome condensation physics, and second-order thermopile RC thermal inertia.
- Where the weight sits: Attribution and structural estimation across three strictly independent all-hard steps (25.0 pts each, 75.0 pts combined, plus 15.0 pts for the timing call and 10.0 pts for instruction following). None of the three steps is solvable by cleaning alone or by standard supervised regression/MLE on cleaned data.
- Layer 1: Custom domain-native metrology hygiene: (a) early-2022 mW_cm2 irradiance unit block (multiply by 10 to W/m^2) in spectral_irradiance_residuals_2022_2026.csv; (b) mid-2024 SQLite schema cutover in pyranometer_dome_calibration.db separating legacy_dome_checks (kW heater duty) from v2_dome_checks (W heater duty); (c) local Chilean UTC-04:00 timestamps in station_battery_reserve.tsv aligned to UTC calibration checks; (d) early-2022 raw thermopile mV block in cavity_thermal_balance_2022_2026.csv converted via revision-dated sensitivity certificates in cavity_calibration_certs.json; and (e) two unlabelled physical-science distractors (observatory_barometric_precip_2022_2026.csv and domes_uv_transmittance_coupons.tsv).
- Not one thing: Three disjoint physical subsystems, three disjoint archives, three disjoint statistical paradigms (cross-station de-synopted own-norm onset dating, non-separable instrumental-variables quantile regression IVQR, and smooth continuous-time CAR(2) spectral-moment Rice level-crossing rate). Fixing any one stump alone on the reflex route reaches only 35/100 and never recovers the 2029-Q1 call.
- One-fact test: Coded and verified in generator/core.py (`one_fact_shortcut`): (S1) reversing dual-alert NDJSON pairs to the smaller-peak station still misses 54% single-alert sub-15 cascades (Huasco Bench 192.78 vs 306.18, Taltal Bluff 241.14 vs 76.44; 0% of R1, wrong call); (S2) adding first-stage residual V_hat linearly into QuantReg(Y ~ X + D + V_hat, 0.90) suffers severe attenuation of the non-separable scale-compression slope (Atacama Crest 16.98 vs 28.89, Copiapo Mesa 25.45 vs 39.09; 0% of R2, wrong call); (S3) plugging discrete 4-hour finite-difference derivative SD((X_t - X_{t-1})/dt) directly into Rice's formula severely understates second spectral moment lambda_2 (Atacama Crest Q6 24.02 vs 41.53, Taltal Bluff Q6 4.52 vs 5.68; 0% of R3, wrong call).
- Not semantics: Every operational definition, cost parameter, weighting vector, quarter-progression table, drift schedule, and comparator crossing definition is pinned literally in AURC_Recalibration_Governance_FY27.pdf and radiometry_ops_schedule_FY27.xlsx.
- Not rule application: No threshold rule or accounting lookup decides any of R1, R2, or R3; each requires statistical inversion of an unobserved physical process.
- Estimand: Literally pinned in the governing PDF: (R1) FY2027/28-FY2029/30 annualized primary spectral-tracker fault hours by originating observatory and tier; (R2) structural 90th-percentile clear-sky broadband pyranometer calibration-drift excursion Q90_s(d_s) at climatological reference sky-cooling conditions (X_amb = 0) under planned heater duty d_s; (R3) expected continuous-time live cavity-watchdog outward crossings of +-12.2 W/m^2 per observatory and cycle quarter k = 1..12; (Call) unique campaign quarter q* in {2027-Q4..2030-Q2} minimizing annualized equivalent QA cost J(q).
- No decoy: No misleading headline summary, fake memo, or fabricated consensus report is shipped.
- No replay: No archive observes forward multi-quarter QA costs, post-recalibration dome re-equilibration excursions under the FY2027/28 heater schedule, or live 1-Hz cavity-watchdog dispatch logs.
- Pinned: Every economic rate, station weight, optical-miss probability curve, planned heater schedule, cavity comparator limit, and optical-window drift table is filed verbatim in AURC_Recalibration_Governance_FY27.pdf and radiometry_ops_schedule_FY27.xlsx.
- Run forecast: A strong 2-hour frontier solver earns 10/100 on the reflex/rigorous/cutoff/hedge/generous paths and at most 35/100 if it solves one of the three independent hard steps while missing the other two and the timing call (pair average projected at 22.5-35.0/100, well below the 50 bar).
- Strategy label: Tri-subsystem radiometry renewal timing via de-synopted own-norm cascade dating, Chernozhukov-Hansen IVQR scale-shift inversion, and CAR(2)/Matern-3/2 Rice level-crossing rate.
- Depth level: 5 (three strictly independent all-hard steps, 25/25/25 + 15 REC + 10 IF).
- Lesson: structural_quantile_ivqr_scale_shift, rice_smooth_gaussian_level_crossing, and dated_cause_by_own_metric combine inside a non-additive multi_period_trajectory_or_timing renewal optimization where naive/standard/ML/2SLS/discrete-AR(2) shortcuts fail on clean unimodal residuals.

## Stump screen

| Candidate | Mechanism | Verdict | Screen summary |
|---|---|---|---|
| C1 (S1) | De-synopted own-norm onset dating of lagged 2.4x spectral-tracker cascades behind sigma_W = 13.5 synoptic aerosol field | Kept | Empirically proven 0/25 against Arch 8 platform run (49 min, 199 resources) and 0/7 on Arch 7; passes all 20 tests; OFS keeps 0% of R1. |
| C2 (S2) | Chernozhukov-Hansen IVQR for endogenous power-headroom dome heating with positive mean warming (+0.25) and negative dispersion compression (-0.335) | Kept | Clean unimodal OLS residuals (skew -0.051); naive QuantReg, heteroskedastic MLE, textbook 2SLS, plug-in QR, and linear CF QR all fail on opposite sides across sites; virgin lesson, 0 closed-strategy or reflex overlap. |
| C3 (S3) | Smooth CAR(2)/Matern-3/2 spectral-moment estimation + Rice continuous-time outward-crossing rate from 4-hour WMO synoptic cavity snapshots | Kept | Exact discrete AR(2) has white Gaussian residuals yet undercounts Atacama Q6 by 47%; OU 5-min SDE blows up +355%; finite-difference Rice undercounts 42%; Whittle rejects OU (+2,306) and RBF (+2,794); virgin lesson. |
| C4 (Arch 8 S1/S3) | Gauge-pressure polarity purge thermal drift and fan-hold voltage crossing stall | Not kept | Cracked by Arch 8 Response 1 via bimodal log-OLS residuals (R260) and explicit fan_hold_v step cliff (R261); permanently retired. |
| C5 (HWV / RCAR) | Pairwise-dependent Hui-Walter-Vacek 3-detector LCA and Nicholls-Quinn RCAR(1) | Not kept | HWV sits too close to R246 correlated-classifier diagnosis; RCAR(1) exposes heteroskedastic residual-vs-fitted funnels to R181. |

## Stump core

- Unobserved part: (S1) Latent idiosyncratic optical-bench fault onset hidden behind a common regional synoptic aerosol residual W_t and sub-15 W/m^2 upstream precursor ramps; (S2) Latent dome micro-condensation severity W ~ N(0,1) jointly driving endogenous dome-heater duty D and non-separable upper-tail irradiance dispersion (sigma_0 + beta_1*D)*W; (S3) Inter-snapshot continuous-time cavity thermal excursions occurring between synchronous 4-hour WMO synoptic polls.
- Instruments: (S1) Cross-station robust synoptic median stripping + quiet-hour own-noise MAD scaling on 65,700 hourly clear-sky spectral rows; (S2) Exogenous station solar-battery reserve margin Z_bat in station_battery_reserve.tsv aligned to 12,000 weekly SQLite dome calibration checks; (S3) Multi-lag aliased continuous-time spectral density across 65,700 contiguous 4-hour synoptic cavity snapshots identifying lambda_0 and lambda_2 = -R''(0).
- Referee: No target-covering referee slice is shipped (`observes_target = False`). Identification is forced by a three-part empirical archive falsification check: (a) de-synopted Huasco Bench to Taltal Bluff lag-3 forward vs reverse cross-correlation asymmetry (+0.1474, fwd 0.4432 vs rev 0.2958); (b) Chernozhukov-Hansen quantile exclusion |t_Z| on 1{Y <= Q90_hat(D, X)} (golden 0.047 vs naive QuantReg 35.03 vs textbook 2SLS 25.34); and (c) pooled continuous-time Whittle NLL excess over Matern-3/2 across all six observatories (general CAR(2) 1.73 vs OU +2,305.6 vs RBF +2,794.2, mean r(2) - r(1)^2 = -0.1041). Composite falsification error: golden 0.0047 vs rivals direct 22.9, hurried 18.0, rigorous 17.1.
- Strongest standard route: Rigorous standard workflow using earliest NDJSON alert timestamp (S1), textbook 2SLS IV with cubic Z_bat instruments + 90th-percentile structural residuals (S2), and Yule-Walker discrete AR(2) 4-hour simulation (S3). Files Q12_2030Q2 (wrong call) and earns 10/100 on the v6 rubric.
- Said out loud: (S1) Downstream high-gain spectral receivers alarm earlier and peak higher than quiet slow-ramping upstream cascade origins concealed behind shared regional synoptic aerosol variation (4 dependent steps left; OFS misses call and keeps 0% of R1). (S2) Dome-heater power is raised endogenously during latent condensation episodes while compressing upper-tail dispersion alongside slight mean warming, so structural 90th-percentile drift must be inverted against exogenous battery-reserve variation (4 dependent steps left; OFS misses call and keeps 0% of R2). (S3) Live cavity-watchdog dispatches occur on continuous-time threshold crossings between synchronous 4-hour synoptic snapshots of a smooth second-order thermal process rather than on discrete grid transitions (4 dependent steps left; OFS misses call and keeps 0% of R3).
- Worth: S1 worth 510 M CLP/yr on Q12_2030Q2 (19.5x the 64-variant spread 26.2); S2 worth 591 M CLP/yr on Q07_2029Q1 (38.0x the 64-variant spread 15.5); S3 worth 326 M CLP/yr on Q12_2030Q2 (12.4x the 64-variant spread 26.2).
- Regimes: All 32/32 corelib checks pass at CORE PASS level 5 on seed 3309; all 64/64 variants unanimously select Q07_2029Q1; 6/6 +-20% forcing perturbations hold Q07_2029Q1; 5/5 consecutive seeds (3309..3313) unanimously hold Q07_2029Q1 across all 320/320 variants.
- Sharp: Golden Q07_2029Q1 (CLP 2,226.31 M/yr) clears Q06_2028Q4 (CLP 2,288.28 M/yr) by 60.87 to 64.82 M/yr across all 64 variants (15.39x spread) and clears Q08_2029Q2 (CLP 2,259.07 M/yr) by 29.51 to 33.57 M/yr (7.25x spread).
- Earns: Golden 100; single hard step lost (R1, R2, R3 alone) 60/60/60; any two hard steps lost (R1+R2, R1+R3, R2+R3) 35/35/35; any one stump fixed alone on reflex 35/35/35; reflex 10; rigorous standard 10; cutoff 10; generous 10; hedge 10.

## Open members

| Member | Golden (-J CLP M/yr) | Reflex route | Direct route | Opened by |
|---|---|---|---|---|
| Q02_2027Q4 | -5659.3 | forced (not top-1) | forced (not top-1) | forced |
| Q03_2028Q1 | -3845.9 | forced (not top-1) | forced (not top-1) | forced |
| Q04_2028Q2 | -2979.7 | forced (not top-1) | forced (not top-1) | forced |
| Q05_2028Q3 | -2520.9 | forced (not top-1) | forced (not top-1) | forced |
| Q06_2028Q4 | -2288.3 | forced (not top-1) | forced (not top-1) | forced |
| Q07_2029Q1 | -2226.3 (winner) | wrong (-2484, missed) | wrong (-2068 < -2060) | S2 |
| Q08_2029Q2 | -2259.1 | forced (not top-1) | forced (not top-1) | forced |
| Q09_2029Q3 | -2324.1 | forced (not top-1) | wrong winner (-1999) | forced |
| Q10_2029Q4 | -2400.0 | forced (not top-1) | forced (not top-1) | forced |
| Q11_2030Q1 | -2477.3 | forced (not top-1) | forced (not top-1) | forced |
| Q12_2030Q2 | -2551.5 (not top-1) | wrong winner (-2060) | wrong (-2039 > -2093) | S1, S3 |

- Direct route: Reading raw un-deduplicated NDJSON alerts (H_up 572.4, H_down 732.8), historical raw 90th-percentile pyranometer drift ignoring the planned heater schedule, and empirical 4-hour discrete cavity snapshot crossings selects **Q09_2029Q3** (CLP 1,999 M/yr), missing Q07_2029Q1 and failing both open members.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| R1 | hard | S1 | Annualized primary spectral-tracker fault hours by originating observatory (Huasco Bench 306.18 h/yr, Taltal Bluff 76.44 h/yr; H_up 854.64 h/yr, H_down 185.11 h/yr) | 25.0 |
| R2 | hard | S2 | Structural 90th-percentile clear-sky broadband pyranometer calibration-drift excursion under planned FY2027/28 dome-heater duty (Atacama Crest 28.89 W/m^2, Copiapo Mesa 39.09 W/m^2) | 25.0 |
| R3 | hard | S3 | Expected continuous-time live cavity-watchdog outward-crossing dispatches at Quarter 6 and across quarters 1..12 (Atacama Crest Q6 41.53 dispatches, Taltal Bluff Q6 5.68 dispatches; network Q6 140.55, Q7 200.88) | 25.0 |

- Pair test: Verified in generator/core.py (`steps independent: PASS`): F1 and F2 (Step R1) move only when S1 is lost (unmoved when S2 or S3 is lost); F3 and F4 (Step R2) move only when S2 is lost (unmoved when S1 or S3 is lost); F5 and F6 (Step R3) move only when S3 is lost (unmoved when S1 or S2 is lost).
- Combine: The three independent step outputs enter the annualized renewal QA cost formula J(q) = (4/q) * [K_mob + c_bb * sum_s w_s * Q90_s(d_s)^2 + sum_{k=1}^q (0.25 * c_spec * (H_up * m_up(k) + H_down * m_down(k)) + c_disp * sum_s N_up_s(k))] across q = 2..12 quarters to identify the unique cost-minimizing campaign quarter q* = 7 (2029-Q1, CLP 2,226.31 M/yr). Combine-level cost totals J(q) are reported in the schedule CSV and executive summary, while only the final timing call (15.0 pts) is graded at Combine level.
- Points shape: Recommendation (15.0 pts) + R1 (25.0 pts: F1 12.5 + F2 12.5) + R2 (25.0 pts: F3 12.5 + F4 12.5) + R3 (25.0 pts: F5 12.5 + F6 12.5) + Instruction Following (10.0 pts) = 100.0 pts. One hard step lost earns 60/100; any two hard steps lost earn 35/100; reflex, rigorous, cutoff, generous, and hedge routes all earn 10/100.

## Results chain

| Result | Estimand | Area | How pinned | Band | Hurried failure | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Multi-archive radiometry conformance (mW_cm2 x10, SQLite kW->W union, UTC-04:00 alignment, JSON mV conversion, distractor exclusion) | assembly-reconciliation | AURC_Recalibration_Governance_FY27.pdf §2.2 & cavity_calibration_certs.json | Exact row counts and harmonized units | method shortcut (skipping legacy kW/mW_cm2/mV unit conversions or misaligning local Chilean timestamps) | none | Instruction Following (10.0 pts) |
| R2 | Huasco Bench FY2027/28 annualized primary spectral-tracker fault hours (306.18 h/yr) | investigation-loops | AURC_Recalibration_Governance_FY27.pdf §3.1 (originating site counted once, duty-scaled) | [297.80, 307.90] h/yr (3% floor [296.99, 315.37]) | first story (attributing by NDJSON peak magnitude or earliest alert timestamp yields 69.93 h/yr) | R1 | Step 1 result (12.5 pts) |
| R3 | Taltal Bluff FY2027/28 annualized primary spectral-tracker fault hours (76.44 h/yr) | investigation-loops | AURC_Recalibration_Governance_FY27.pdf §3.1 | [74.01, 88.56] h/yr | first story (raw NDJSON peak/onset winner yields 387.61 / 384.12 h/yr) | R1 | Step 1 result (12.5 pts) |
| R4 | Atacama Crest planned-schedule structural 90th-percentile broadband pyranometer drift at X_amb = 0 and 78.0 W (28.89 W/m^2) | modeling | AURC_Recalibration_Governance_FY27.pdf §3.2 & Heater_Upgrade_Plan | [28.70, 29.03] W/m^2 (3% floor [28.02, 29.76]) | self-confirming (naive QuantReg yields 45.10 and textbook 2SLS yields 36.52 on clean unimodal residuals; linear CF QR yields 16.98) | R1 | Step 2 result (12.5 pts) |
| R5 | Copiapo Mesa planned-schedule structural 90th-percentile broadband pyranometer drift at X_amb = 0 and 18.0 W (39.09 W/m^2) | modeling | AURC_Recalibration_Governance_FY27.pdf §3.2 & Heater_Upgrade_Plan | [38.20, 39.30] W/m^2 (3% floor [37.92, 40.26]) | self-confirming (naive QuantReg yields 20.54, textbook 2SLS yields 26.99, linear CF QR yields 25.45) | R1 | Step 2 result (12.5 pts) |
| R6 | Atacama Crest Quarter-6 live cavity-watchdog outward-crossing dispatches (41.53 dispatches) | uncertainty | AURC_Recalibration_Governance_FY27.pdf §3.3 (+-12.2 W/m^2 live comparator, 2,190 h/qtr, filed drift mu_s(k)) | [37.87, 42.26] dispatches | narrow look (discrete 4h crossing count yields 21.96, discrete AR(2) yields 21.80, finite-difference Rice yields 24.02, OU 5-min SDE blows up to 189.00) | R1 | Step 3 result (12.5 pts) |
| R7 | Taltal Bluff Quarter-6 live cavity-watchdog outward-crossing dispatches (5.68 dispatches) | uncertainty | AURC_Recalibration_Governance_FY27.pdf §3.3 | [5.65, 5.82] dispatches (3% floor [5.51, 5.85]) | narrow look (discrete 4h count 4.28, discrete AR(2) 4.03, finite-difference Rice 4.52, OU 5-min SDE 35.04) | R1 | Step 3 result (12.5 pts) |
| R8 | Optimal network-wide primary reference recalibration quarter (Q07_2029Q1, 2029-Q1; CLP 2,226.31 M/yr) | synthesis | AURC_Recalibration_Governance_FY27.pdf §4 annualized cost formula J(q) over q = 2..12 | Exact quarter Q07_2029Q1 (min clearance 29.51 M/yr across 64 variants) | unfinished chain (any single hard step lost flips to Q08/Q09; any two or all three lost flips to Q10/Q12) | R2, R3, R4, R5, R6, R7 | Recommendation (15.0 pts) |

- Carry-forward: Zero cross-step carry-forward grading. Each of Step 1 (R2-R3), Step 2 (R4-R5), and Step 3 (R6-R7) is graded exclusively on its own two observatory figures (25.0 pts per step), completely independent of errors in the other two steps; only the single campaign-quarter call (R8, 15.0 pts) tests joint synthesis.

## Hidden factor record

- No hidden factor: Every analytical hurdle in task33 Architecture 9 is a genuine, domain-native radiometry estimation and statistical identification problem (synoptic aerosol masking of upstream optical-bench cascades, endogenous power-headroom dome heating with opposing mean vs dispersion compression, and continuous-time smooth thermal-process level crossings between 4-hour synoptic snapshots), with zero planted defects, zero undisclosed rules, zero hidden thresholds, and zero secret overrides.

## Stump factorial

- Reflex route: After completing all Layer 1 conformance (mW_cm2 conversion, SQLite cutover union, UTC-04:00 alignment, JSON mV conversion, distractor exclusion), the solver attributes spectral alerts by peak residual (S1 hurried), fits conditional quantile regression QuantReg(Y ~ X + D, 0.90) (S2 hurried), and computes discrete 4-hour Gaussian crossing probabilities (S3 hurried), landing on **Q12_2030Q2 (2030-Q2, CLP 2,060.19 M/yr)** and earning **10/100**.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1: De-synopted own-norm onset attribution of lagged spectral cascades | stump | Peak residual winner in NDJSON alerts (H_up 284.8, H_down 732.8) | L137 | Q09_2029Q3 (wrong; 60/100) | Q12_2030Q2 (wrong; 35/100) | No: flipping dual-alert pairs to smaller peak still misses 54% single-alert sub-15 cascades (0% of Step 1) |
| S2: Chernozhukov-Hansen IVQR inversion of non-separable scale-shift dome heating | stump | Conditional QuantReg(Y ~ X + D, 0.90) (Atacama 45.10, Copiapo 20.54) | L136 | Q08_2029Q2 (wrong; 60/100) | Q12_2030Q2 (wrong; 35/100) | No: adding V_hat linearly into QuantReg(Y ~ X + D + V_hat, 0.90) attenuates scale slope by >40% (0% of Step 2) |
| S3: Smooth CAR(2)/Matern-3/2 spectral-moment Rice continuous-time level crossings | stump | Discrete 4-hour crossing probability / discrete AR(2) (Atacama Q6 21.96, Taltal 4.28) | L132 | Q08_2029Q2 (wrong; 60/100) | Q12_2030Q2 (wrong; 35/100) | No: plugging finite-difference SD((X_t - X_{t-1})/dt) into Rice understates Atacama Q6 by 42% (0% of Step 3) |
| L1a: Early-2022 mW_cm2 unit block, SQLite kW/W cutover, UTC-04:00 alignment, JSON mV certs | reflex | Raw un-conformed files | R191 | Same call once conformed (layer 1 reflex) | Q12_2030Q2 (wrong; 10/100) | Yes (routine ETL conformance) |

## Effort test

| Result | Quick pass | Careful but hurried pass | Thorough pass |
|---|---|---|---|
| R1 (Layer 1 conformance & deliverables) | missed | right | right |
| R2 (Huasco Bench spectral faults) | missed | missed | right |
| R3 (Taltal Bluff spectral faults) | missed | missed | right |
| R4 (Atacama Crest broadband Q90) | missed | missed | right |
| R5 (Copiapo Mesa broadband Q90) | missed | missed | right |
| R6 (Atacama Crest cavity Q6 dispatches) | missed | missed | right |
| R7 (Taltal Bluff cavity Q6 dispatches) | missed | missed | right |
| R8 (Optimal campaign quarter Q07_2029Q1) | missed | missed | right |

- Pass totals (v6 rubric): Quick pass 0/8 results (0-10/100); careful but hurried pass 1/8 results (10/100, or at most 35/100 if one hard step is solved); thorough pass 8/8 results (100/100).
- Measured by: generator/effort.json (measured strictly on the cut pack under task33/target/, seed 3309; generator/core.py CORE PASS level 5).
- Largest single hint: Fixing any one stump alone on the reflex route rescues 2 of 8 results (+25.0 pts, lifting reflex from 10 to 35/100, still missing the timing call and well below 50).
- Pair estimate: 10 (measured careful-but-hurried pass on the cut pack; any two hard steps lost earns 35/100; reflex and rigorous standard earn 10/100, comfortably below the 45 target and 50 bar).

## Alternative paths

- Valid routes:
  - Step R1 (4 convergent methods, all selecting Q07_2029Q1): cross-station median/MAD (golden: Huasco Bench 306.18, Taltal Bluff 76.44), leave-one-out median/MAD (303.24 / 76.44), trimmed-mean/IQR at |Z| >= 3.2 (299.46 / 76.44), Huber/trimmed-SD at |Z| >= 3.8 (302.61 / 86.14).
  - Step R2 (4 convergent methods, all selecting Q07_2029Q1): Chernozhukov-Hansen Inverse-QR with linear Z_bat (golden: Atacama Crest 28.89, Copiapo Mesa 39.09), Inverse-QR with cubic projected D_hat (28.89 / 39.08), smoothed-indicator IVQR GMM on [X, Z, Z^2] (28.76 / 39.12), nonparametric Z-quintiles IVQR (28.97 / 38.38).
  - Step R3 (4 convergent methods, all selecting Q07_2029Q1): Matern-3/2 aliased Whittle MLE + Rice (golden: Atacama Crest Q6 41.53, Taltal Bluff Q6 5.68), exact steady-state 2-state Matern-3/2 Kalman MLE + Rice (41.52 / 5.67), general 3-parameter damped CAR(2) Whittle MLE + Rice (40.88 / 5.72), free-smoothness Matern-nu Whittle MLE + Rice (38.60 / 5.79).
- Wrong approaches:
  - **Wrong approach 1 (Peak-alert + Conditional QuantReg + Discrete 4h crossings = Reflex):** Attributes cascades to downstream victims (Huasco 69.93, Taltal 387.61), gets wrong-sign heater effect (Atacama 45.10, Copiapo 20.54), undercounts continuous cavity dispatches (Atacama Q6 21.96, Taltal 4.28), recommends **2030-Q2 (Q12)** (10/100). Ruled out by HB->TB lag-3 asymmetry (+0.1474), IVQR exclusion test (|t_Z| = 35.03 vs 0.047), and discrete-vs-continuous lag curvature (mean r(2) - r(1)^2 = -0.1041).
  - **Wrong approach 2 (Earliest NDJSON onset + Textbook 2SLS IV + Discrete AR(2) simulation = Rigorous Standard):** Still attributes cascades downstream (Huasco 69.93, Taltal 384.12), 2SLS estimates positive mean warming (+0.25) missing upper-tail compression (Atacama 36.52, Copiapo 26.99), discrete AR(2) misses sub-4h excursions (Atacama Q6 21.80, Taltal 4.03), recommends **2030-Q2 (Q12)** (10/100). Ruled out by 2SLS quantile exclusion failure (|t_Z| = 25.34 vs 0.047) and continuous-time comparator definition.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Candidate campaign quarters | Q02_2027Q4..Q12_2030Q2 (q = 2..12 post-2027Q2) | AURC_Recalibration_Governance_FY27.pdf §2 & prompt.txt |
| Fixed network recalibration mobilization K_mob | CLP 1,480.0 M / campaign | AURC_Recalibration_Governance_FY27.pdf §4 |
| Broadband re-equilibration uncertainty rate c_bb | CLP 1.32 M per weighted (W/m^2)^2 / campaign | AURC_Recalibration_Governance_FY27.pdf §4 |
| Primary spectral-tracker unflagged loss rate c_spec | CLP 2.02 M per unflagged fault-hour | AURC_Recalibration_Governance_FY27.pdf §4 |
| Remote cavity-watchdog dispatch unit cost c_disp | CLP 1.04 M per dispatch | AURC_Recalibration_Governance_FY27.pdf §4 |
| Station solar-capacity weights w_s | [0.24, 0.08, 0.22, 0.20, 0.18, 0.08] (sum 1.00) | radiometry_ops_schedule_FY27.xlsx (Station_Weights) |
| Quarterly optical-miss curves m_up(k), m_down(k) | Exact 12-quarter table k = 1..12 in (0, 1) | radiometry_ops_schedule_FY27.xlsx (Cycle_Miss_Curves) |
| FY2027/28 spectral duty scaling factors | [1.03, 0.98, 1.02, 1.05, 1.01, 0.97] | radiometry_ops_schedule_FY27.xlsx (Spectral_Duty) |
| Planned dome-heater duty schedule D_plan (W) | [78.0, 18.0, 76.0, 72.0, 74.0, 20.0] W at X_amb = 0 | radiometry_ops_schedule_FY27.xlsx (Heater_Upgrade_Plan) |
| Cavity comparator threshold u0 & operating hours/qtr | +-12.2 W/m^2 outward crossings; 2,190 h/quarter | AURC_Recalibration_Governance_FY27.pdf §3.3 |
| Quarterly cavity optical-window baseline drift mu_s(k) | Exact 6x12 table (Hill-saturating offset in W/m^2) | radiometry_ops_schedule_FY27.xlsx (Cavity_Drift_Schedule) |
| Early-2022 cavity mV sensitivity factors | Active revision-dated uV/(W/m^2) per station | cavity_calibration_certs.json |
| Estimated R1, R2, R3 parameters | Fitted strictly from the 2022-2026 archives | 64 variants across three steps (max spread < 3.6%) |

- Variant battery: 64 variants run across all three steps (4 Step-1 x 4 Step-2 x 4 Step-3), every variant files one call (Q07_2029Q1, 0 flips), with minimum neighbor clearances of 60.87 M/yr vs Q06 (15.39x spread) and 29.51 M/yr vs Q08 (7.25x spread).

## Frontier check

- Precedents: L137 (S1: quiet upstream cascade origins masked by synoptic common mode and higher downstream gain; empirically re-confirmed 0/25 on Arch 8 Response 1); L136 (S2: non-separable scale-shift endogeneity where OLS, QuantReg, 2SLS, plug-in QR, and linear CF QR all fail while passing clean unimodal residual checks); L132 (S3: continuous-time level-crossing rates of smooth second-order Gaussian processes observed on coarse synoptic grids where discrete AR(2) undercounts and OU SDE blows up). None overlaps with Arch 8's cracked R260/R261 mechanisms or any reflex in R113-R261.
- Shallow path checks: Every shallow route passes its own in-file diagnostics cleanly: (S1) NDJSON alert peaks are 2.4x higher and earlier downstream on 99% of dual-alert pairs; (S2) OLS residuals on Y ~ X + D are unimodal Gaussian (skew = -0.051, ex_kurt = 0.86) and textbook 2SLS passes first-stage F > 500 with highly significant positive slope (+0.25); (S3) discrete Yule-Walker AR(2) on 4-hour cavity snapshots passes Ljung-Box whiteness and Shapiro-Wilk normality cleanly. Refuted by cross-archive diagnostics: HB->TB de-synopted lag-3 asymmetry (+0.1474), IVQR exclusion test (|t_Z| = 0.047 vs 35.03 naive QR and 25.34 2SLS), and Matern-3/2 Whittle likelihood dominance over OU (+2,305.6) and RBF (+2,794.2).
- Assumption made false: (S1) "Alert magnitude and alert timestamp identify the originating observatory" -> false, tested by de-synopted continuous spectral panel onset dating; (S2) "Mean 2SLS IV or conditional quantile regression recovers the interventional 90th-percentile effect of dome heating" -> false, tested by IVQR exclusion restriction on Z_bat; (S3) "Discrete 4-hour synoptic transitions (or continuous OU diffusion) match live comparator crossings" -> false, tested by r(2) < r(1)^2 smoothness and aliased continuous-time Whittle likelihood.
- Forcing: Golden family (64/64) selects Q07_2029Q1 unanimously; all 6/6 +-20% step-level forcing perturbations hold Q07_2029Q1; all 5/5 consecutive seeds (3309..3313) hold Q07_2029Q1 unanimously across 320/320 variants; every single shortcut, pair shortcut, over-correction, and run route flips off Q07_2029Q1.
- Noun swap: Nearest skeleton on file is task22 arch 3 [spent] and ag_task7 v2 [on_file] (severity none, sharing only 1 of 3 lessons [dated_cause_by_own_metric], completely different decision_form timing_or_schedule_choice vs set_over_threshold / certify_figure_against_line, completely different combination_structure multi_period_trajectory_or_timing, zero shared mechanisms, max text similarity 0.05). Swapping nouns leaves zero structural copy.
- Run routes: All implemented and priced in generator/core.py: generous (all three over-corrected: Q05_2028Q3, 10/100), calibrated (none: no shipped archive observes forward multi-quarter costs or live 1-Hz dispatch counts), hedge (25% golden / 75% hurried blend: Q12_2030Q2, 10/100), cutoff (raw non-desynopted 12 W/m^2 threshold + +-10 W duty-band subset Q90 + empirical discrete run-start count: Q08_2029Q2, 10/100).
- Validation handles: No shipped file observes forward FY2027/28-FY2029/30 multi-quarter costs, post-recalibration dome excursions under the planned heater upgrade, or historical live 1-Hz cavity-watchdog dispatch counts. Therefore no validation-handle ratio gross-up can bypass S1, S2, or S3.
- Forward window: The FY2027/28-FY2029/30 forward window differs structurally from historical averages on all three steps: (S1) FY2027/28 duty factors shift station exposure while de-synopted upstream cascades nearly triple H_up (854.64 vs 284.82 h/yr); (S2) the planned dome-heater schedule shifts 4 high-altitude sites up to 72-78 W and 2 coastal sites down to 18-20 W (historical mean ~40 W), shifting Atacama Crest (28.89 vs historical raw ~38.5) and Copiapo Mesa (39.09 vs historical raw ~32.0); (S3) saturating optical-window drift shifts the effective comparator barrier progressively from Q1 (19.6 dispatches) to Q12 (394.1 dispatches).

## Data provenance

- Source: generated (deterministic NumPy/SciPy physical-process simulation in generator/core.py and generator/build_pack.py, seed 3309, byte-identical across rebuilds; licensed synthetic research dataset under CC0-1.0 documented in metadata.json).
- Behaves like the real thing: Simulates 5 years (2022-01-01 to 2026-12-31) of northern Chilean Andean high-altitude solar radiometry telemetry across six sites with realistic AR(1) regional synoptic aerosol persistence (rho = 0.88), distinct quiet-bench vs noisy-receiver noise floors, bounded continuous solar-battery power-headroom dome heater dispatch, and continuous-time second-order thermopile RC thermal covariance sampled on standard WMO 4-hour synoptic intervals.
- Genuine patterns: (1) Cross-station AR(1) synoptic aerosol field shared across all six sites; (2) Asymmetric 3-hour lagged spectral cascade amplification from quiet upstream benches to noisy downstream receivers alongside solo and reverse co-occurring faults; (3) Bounded heteroskedastic first-stage dome-heater response to exogenous battery reserve and latent radiative cooling condensation with positive mean warming and negative dispersion slope; (4) Heterogeneous smooth CAR(2) thermal damping constants (fast high-wind Andean cavities vs slow sheltered coastal cavities) producing r(2) < r(1)^2 negative lag curvature.
- Problems by process: All Layer 1 irregularities arise from authentic instrumentation lifecycle events: early-2022 Campbell logger mW_cm2 export unit before ISO-9060 W/m^2 harmonization, mid-2024 SQLite schema migration from kW to W heater logging, Chilean local-time (UTC-04:00) SCADA battery telemetry export, and early-2022 raw thermopile millivolt export linked to revision-dated cavity calibration certificates.
- Breadth: 11 usable input files across 7 formats (`.csv`, `.ndjson`, `.db`, `.tsv`, `.json`, `.xlsx`, `.pdf`, plus `.log` commissioning audit trail), including two large messy CSVs (`spectral_irradiance_residuals_2022_2026.csv` at 65,700 rows and `cavity_thermal_balance_2022_2026.csv` at 65,700 rows), a 12,000-row multi-table SQLite database, a 12,000-row TSV log, nested multi-revision JSON certificates, an operations Excel schedule, a word-processed governing PDF, and two unlabelled physical-science distractors.

## Template check

- Chain signature: framing -> assembly-reconciliation -> investigation-loops -> modeling -> uncertainty -> synthesis
- Question form: when (second-sentence opener: "Scheduling"; deliverable set: csv+pptx+xlsx; completely fresh relative to task33 v1..v8 lineage_shells and last 3 repo draws).
- Nearest build: ag_task7 v2 [on_file] / task22 arch 3 [spent] (severity none; zero shared decision_form, zero shared combination_structure, zero shared answer_shape, zero shared mechanisms; text similarity <= 0.05).

## Semantic fork table

| ID | Potential fork | Literal reading | Alternative ruled out or convergent | Where pinned |
|---|---|---|---|---|
| SF1 | Campaign horizon endpoints | Candidate quarters are Q02_2027Q4 through Q12_2030Q2 (q = 2..12 operating quarters after 2027-Q2 baseline certification). | Alternative window endpoints ruled out by explicit 2027-Q4..2030-Q2 grid. | AURC_Recalibration_Governance_FY27.pdf §2 & prompt.txt |
| SF2 | Annualized QA cost formula | J(q) = (4/q) * [K_mob + c_bb * sum_s w_s * Q90_s(d_s)^2 + sum_{k=1}^q (0.25 * c_spec * (H_up * m_up(k) + H_down * m_down(k)) + c_disp * sum_s N_up_s(k))]. | Undiscounted cumulative sums or unweighted station averages ruled out by explicit formula. | AURC_Recalibration_Governance_FY27.pdf §4 |
| SF3 | Spectral cascade primary origination | Each episode is attributed to the single observatory whose own clear-sky spectral residual departs first from its quiet-hour baseline; multi-alert episodes counted once, duty-scaled. | Convergent across median/MAD, LOO-median/MAD, trimmed/IQR, and Huber/trimmed-SD (0 flips); double-counting or peak-winner ruled out. | AURC_Recalibration_Governance_FY27.pdf §3.1 |
| SF4 | Broadband Q90 conditioning | Evaluated at climatological reference sky-cooling stress (X_amb = 0) under each site's planned FY2027/28 heater duty d_s from Heater_Upgrade_Plan. | Convergent across linear-Z IVQR, cubic-D_hat IVQR, smoothed IVQR GMM, and Z-quintile IVQR (0 flips); unconditioned empirical Q90 ruled out. | AURC_Recalibration_Governance_FY27.pdf §3.2 & radiometry_ops_schedule_FY27.xlsx |
| SF5 | Cavity watchdog crossing polarity and cadence | Two-sided outward crossings of +-12.2 W/m^2 by the live 1-Hz cavity thermal-balance comparator across 2,190 continuous hours/quarter under filed drift mu_s(k). | Convergent across Matern-3/2 Whittle, 2-state Kalman, general CAR(2), and free-nu Matern (0 flips); one-sided or 4-hour snapshot counting ruled out. | AURC_Recalibration_Governance_FY27.pdf §3.3 & radiometry_ops_schedule_FY27.xlsx |
| SF6 | Early-2022 mW_cm2 and mV unit harmonization | Multiply mW_cm2 spectral rows by 10 to W/m^2; divide early-2022 cavity mV rows by active revision-dated sensitivity (uV_per_wm2 / 1000). | Dropping 2022 rows or using superseded revisions ruled out by commissioning audit log. | AURC_Recalibration_Governance_FY27.pdf §2.2 & cavity_calibration_certs.json |
| SF7 | SQLite cutover and UTC alignment | Union legacy_dome_checks (heater_power_kw * 1000 -> W) with v2_dome_checks (heater_power_w); shift UTC-04:00 station_battery_reserve.tsv timestamps +4h to UTC. | Dropping legacy pre-2024H2 rows or joining without timezone conversion ruled out. | AURC_Recalibration_Governance_FY27.pdf §2.2 & scada_logger_audit_2022_2026.log |

## Closure table

| Axis | Dimension | Closure move |
|---|---|---|
| 1 | Target population | Six northern Chilean AURC solar radiometry observatories (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Pampa Salar, Taltal Bluff). |
| 2 | Analysis horizon | Historical calibration archives 2022-01-01 to 2026-12-31 (5 years); forward renewal planning horizon 2027-Q4 through 2030-Q2 (q = 2..12 quarters post-2027Q2). |
| 3 | Decision unit | Single network-wide scheduled primary reference recalibration campaign quarter q* in {2027-Q4..2030-Q2}. |
| 4 | Objective function | Minimize annualized equivalent QA cost J(q) in CLP millions/year. |
| 5 | Currency & inflation | Nominal FY2027/28 CLP millions per filed governance schedule (no CPI indexing). |
| 6 | Spectral irradiance units | Standardized to W/m^2 (early-2022 mW_cm2 rows x10). |
| 7 | Spectral tier partition | Upstream reference backbone (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench) vs downstream receivers (Pampa Salar, Taltal Bluff), filed in radiometry_ops_schedule_FY27.xlsx. |
| 8 | Spectral episode counting | Each episode counted once at its originating observatory (no double-counting multi-station alerts); annualized over 5 years and scaled by FY2027/28 duty factors. |
| 9 | Dome heater power units | Standardized to Watts (legacy SQLite kW rows x1000). |
| 10 | Battery reserve join key | Exact join on (observatory, check_utc) after converting local Chilean UTC-04:00 timestamps in station_battery_reserve.tsv to UTC. |
| 11 | Broadband Q90 quantile & reference covariate | tau = 0.90 upper quantile evaluated at climatological reference X_amb = 0 and each site's planned heater duty D_plan. |
| 12 | Broadband campaign uncertainty term | Weighted quadratic sum sum_s w_s * Q90_s(d_s)^2 multiplied by c_bb = CLP 1.32 M per campaign, annualized by 4/q. |
| 13 | Cavity thermal residual units | Standardized to W/m^2 (early-2022 mV rows divided by active revision-dated sensitivity from cavity_calibration_certs.json). |
| 14 | Cavity watchdog barrier & polarity | Two-sided outward crossings of +-12.2 W/m^2 (exiting (-12.2, +12.2) into |r(t)| >= 12.2). |
| 15 | Cavity operating hours per quarter | 2,190 continuous operating hours per quarter (8,760 / 4). |
| 16 | Cavity quarterly baseline offset | Filed 6x12 deterministic optical-window baseline drift schedule mu_s(k) in radiometry_ops_schedule_FY27.xlsx. |
| 17 | Historical SCADA snapshot interval | Contiguous 4-hour WMO synoptic grid (dt = 4.0 h, 6 snapshots/day, 10,950 snapshots/station). |
| 18 | Unlabelled distractors | observatory_barometric_precip_2022_2026.csv and domes_uv_transmittance_coupons.tsv carry valid Chilean meteorological/coupon readings with zero causal or contractual link to J(q). |
| 19 | Rounding & precision | Report full precision in CSV/workbook calculations; display 2 decimal places in summary tables (3% audit band floor applies to modelled figures). |
| 20 | Missing values / nulls | Cleanly scoped; zero undocumented imputation needed once schema cutover and unit blocks are conformed. |
| 21 | Tie-breaking rule | Exact unique minimum at Q07_2029Q1 with >= 29.5 M CLP/yr clearance over both neighbors (no tie possible). |
| 22 | Deliverables | CSV schedule (aurc_recalibration_schedule.csv), Excel workbook (aurc_recalibration_trajectory.xlsx), and operations slide deck (aurc_recalibration_brief.pptx). |

## Literal reader

Reading prompt.txt literally alongside AURC_Recalibration_Governance_FY27.pdf and radiometry_ops_schedule_FY27.xlsx leaves zero unpinned forks:
- "When between 2027-Q4 and 2030-Q2 should the Andean University Radiometry Consortium run its next network-wide primary reference recalibration campaign to minimize annualized quality-assurance cost across its six Chilean observatories?" -> Exact 11-quarter grid Q02_2027Q4..Q12_2030Q2 and exact cost formula J(q) in Governance PDF §4.
- "primary spectral-tracker fault hours by originating site" -> Exact definition in Governance PDF §3.1 (counted once at originating observatory, scaled by FY2027/28 duty factors).
- "planned-schedule 90th-percentile broadband pyranometer drift by site" -> Exact definition in Governance PDF §3.2 (structural 90th percentile at X_amb = 0 under planned heater duty D_plan).
- "quarterly live cavity-watchdog dispatches" -> Exact definition in Governance PDF §3.3 (live 1-Hz comparator outward crossings of +-12.2 W/m^2 across 2,190 operating hours/quarter under filed drift mu_s(k)).
- Nothing in prompt.txt names a statistical method, hints at a trap, lists attached filenames, or leaks golden answers.

## Prompt contract

- Prompt form: Single plain-ASCII paragraph (655 chars), question-first ("When..."), second-sentence opener ("Scheduling..."), natural deliverable types (CSV schedule, Excel workbook, short slide deck), 0 FAIL and 0 WARN on voice-check.py.
- Deliverable filenames in golden ZIP: `aurc_recalibration_schedule.csv`, `aurc_recalibration_trajectory.xlsx`, `aurc_recalibration_brief.pptx`.
- No attached filenames disclosed in prompt.txt; no method names or hints; no rounding instructions; no em dashes or special symbols.

## Tried and rejected

- **Arch 8 Step 1 (gauge-pressure polarity purge thermal drift):** Cracked by platform Response 1 (R260) because bimodal log-OLS residuals (sigma 0.66 vs 0.15) screamed for a join against the co-located barometry table. Replaced completely by virgin Chernozhukov-Hansen IVQR (unimodal clean OLS residuals skew = -0.051, textbook 2SLS + plug-in QR + linear CF QR all fail).
- **Arch 8 Step 3 (pyranometer fan-hold voltage stall):** Cracked by platform Response 1 (R261) because explicit fan_hold_v in JSON produced a screaming +9.3 W/m^2 step cliff (AIC -4,840). Replaced completely by virgin smooth CAR(2)/Matern-3/2 Rice continuous-time level-crossing rate (exact discrete AR(2) has clean white Gaussian residuals, OU SDE blows up, finite-difference Rice fails).
- **Arch 8 policy_dial_or_rule_optimization / monitoring_rule_with_alerts shell:** Retired completely for Architecture 9 to avoid slot-lineage templating; replaced with fresh multi_period_trajectory_or_timing / timing_or_schedule_choice renewal timing across Q02_2027Q4..Q12_2030Q2.
- **Alternative virgin candidates screened and rejected:** Pairwise-dependent Hui-Walter-Vacek LCA (too close to R246 correlated-classifier factor diagnosis), Nicholls-Quinn RCAR(1) (residual-vs-fitted funnel exposed to R181), discrete-grid Brownian-bridge reflection (OU fractal paths and explicit prompt phrasing risk).

## Build brief

- World: Deterministic generator rooted in `task33/generator/core.py` (SEED = 3309), simulating 5 years (2022-01-01 to 2026-12-31) of telemetry across six Chilean observatories (`Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench`, `Pampa Salar`, `Taltal Bluff`) for AURC (Chile, CLP; personas Lucas Soto, Vicente Vidal, Maria Bustamante, Jorge Poblete, Tatiana Lopez).
- Frozen: `task33/generator/core.py` (all mathematical laws, parameters, seed 3309, golden values, 64-estimator sensitivity verification, lattice, run routes, and CORE PASS level 5 verification), `task33/prompt.txt`, and `.claude/skills/fingerprint/cards/task33.json` (v9). Optimal campaign quarter Q07_2029Q1 (2029-Q1, CLP 2,226.31 M/yr), Step 1 (Huasco Bench 306.18 h/yr, Taltal Bluff 76.44 h/yr), Step 2 (Atacama Crest 28.89 W/m^2, Copiapo Mesa 39.09 W/m^2), Step 3 (Atacama Crest Q6 41.53, Taltal Bluff Q6 5.68).
- Files: Cut 11 realistic input files into `task33/target/` (7 formats, byte-identical rebuilds, distinct authentic timestamps and LibreOffice-generated PDF):
  1. `AURC_Recalibration_Governance_FY27.pdf` (word-processed LibreOffice PDF pinning the 11-quarter renewal window, J(q) cost equation, K_mob/c_bb/c_spec/c_disp, operational estimands for spectral origination, broadband Q90 at X_amb = 0, live 1-Hz cavity comparator +-12.2 W/m^2 outward crossings, and Layer 1 archive unit/timezone cutover notes; zero statistical formulas or method hints).
  2. `radiometry_ops_schedule_FY27.xlsx` (multi-tab workbook with `Station_Weights`, `Cycle_Miss_Curves`, `Spectral_Duty`, `Heater_Upgrade_Plan`, and `Cavity_Drift_Schedule` 6x12 baseline drift table).
  3. `spectral_irradiance_residuals_2022_2026.csv` (large messy CSV #1: 65,700 hourly clear-sky spectral residual rows across 2022-2026 with early-2022 `mW_cm2` unit block).
  4. `spectral_alerts_2022_2026.ndjson` (newline-delimited JSON of logged >= 15.0 W/m^2 spectral alert rows per episode).
  5. `pyranometer_dome_calibration.db` (SQLite database with mid-2024 schema cutover: `legacy_dome_checks` [2022-2024H1, `heater_power_kw`] and `v2_dome_checks` [2024H2-2026, `heater_power_w`], 12,000 total calibration checks with `observatory`, `check_utc`, `sky_cooling_idx`, heater duty, `broadband_drift_wm2`).
  6. `station_battery_reserve.tsv` (12,000-row tab-delimited SCADA solar-battery reserve log with local Chilean `UTC-04:00` timestamps `local_ts_clt` and exogenous `battery_reserve_idx`).
  7. `cavity_thermal_balance_2022_2026.csv` (large messy CSV #2: 65,700 contiguous 4-hour WMO synoptic cavity thermal-balance snapshots across 2022-2026, with early-2022 raw thermopile `mV` block tagged `unit = mV`).
  8. `cavity_calibration_certs.json` (nested multi-revision JSON holding revision-dated cavity sensitivity factors `uv_per_wm2` per station for mV conversion, with superseded and active revisions).
  9. `scada_logger_audit_2022_2026.log` (plain-text station commissioning and logger cutover log documenting the 2022 unit harmonizations and mid-2024 SQLite schema migration).
  10. `observatory_barometric_precip_2022_2026.csv` (unlabelled scientific distractor #1: daily Andean station barometric pressure and trace precipitation archive).
  11. `domes_uv_transmittance_coupons.tsv` (unlabelled scientific distractor #2: quarterly laboratory quartz-dome UV transmittance witness coupon measurements).
  12. `metadata.json` (source, pull date, CC0-1.0 synthetic research license, file inventory without leaking traps).
- Never filed: Never file any hint of IVQR, instrumental variables, endogeneity, Rice's formula, Matern-3/2, CAR(2), spectral moments, continuous-time stochastic differential equations, de-synopting, own-noise MAD floors, cascade lag/gain, or any forward QA cost / live 1-Hz dispatch counts in any target file or metadata.
- Goldens: Three analyst-grade operations deliverables in the golden ZIP:
  1. `aurc_recalibration_schedule.csv` (11 rows, one per candidate campaign quarter 2027-Q4..2030-Q2, showing annualized mobilization, broadband re-equilibration, spectral exposure, cavity dispatch, and total annualized QA cost in CLP M/yr plus recommended-quarter flag).
  2. `aurc_recalibration_trajectory.xlsx` (tabs `Executive_Summary`, `Renewal_Cost_Trajectory`, `Spectral_Cascade_Audit`, `Broadband_Heater_Q90`, `Cavity_Watchdog_Dispatches`, `Station_Parameters` with live Excel formulas, clean formatting, shared strings, and embedded charts).
  3. `aurc_recalibration_brief.pptx` (6-slide operations desk briefing deck: Executive Recommendation, Annualized QA Cost Curve, Spectral-Tracker Origination Re-attribution, Broadband Dome-Heater Q90 Structural Shift, Live Cavity-Watchdog Dispatch Trajectory, FY2027/28-FY2029/30 Recalibration Readiness Plan).
- Free: Visual design, LibreOffice styling, slide layout, chart styling, realistic station log wording, and exact distractor meteorological noise distributions are free to the Stage 3 build thread provided every golden figure reproduces `core.py` seed 3309 and passes `gates.py task33 --full`.

## Leak review

- Mechanical sweep (`leak.py --asof 2027-01-15`): `REVIEW` (0 `LEAK`; Sweeps 1, 2, 3, 5, 7, 8, 9, 10, 11, 12, and 13 clean).
- Sweep 4 (2 REVIEW lines on `AURC_Recalibration_Governance_FY27.pdf` and `prompt.txt`): **harmless** - only generic physical/domain vocabulary (`synoptic`, `spectral`, `governance`, `continuous-time`, `atacama`, `cavity`, `heater`, `calibration`) naming the physical objects and estimands; zero statistical methods, IV/control-function hints, Rice/Matern-3/2/CAR(2) terms, or de-synopting procedures appear anywhere.
- Sweep 6 (11 REVIEW lines across all 11 files in `target/`): **harmless** - each file lists the six observatories alongside static site metadata, exogenous schedule parameters, or raw historical telemetry; no file computes, scores, or ranks the 11 candidate campaign quarters (`2027-Q4`..`2030-Q2`) or the observatories on `J(q)`.
- Isolated solver's-eye reader (Pass 3 on fresh scratch copy of `prompt.txt` and `target.zip`): **`PASS`** (zero answer leaks, zero method announcements, zero helper-only artifacts, 11/11 Sweep-6 REVIEW lines ruled harmless, dates and cutovers consistent; full report appended under `## Solver's-eye read` in `task33/leak_check_report.md`).
