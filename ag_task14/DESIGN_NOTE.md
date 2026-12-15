# ag_task14: Setting IberRed Grid Storage and Balancing S.A. 2028/29 Fast-Reserve Allocation Dial and VPP Firm Accreditation Tier

## Stump core

Unobserved part: Three independent latent telemetry-conformation quantities govern IberRed's 2028/29 balancing reserve schedule: (1) true continuous-time wind-deviation vs MIBEL imbalance-price quadratic covariation `Sigma_WP` concealed beneath asynchronous Poisson arrival clocks, sub-hourly OU mean reversion (`kappa = 1.8 hr^-1`), and opposite-signed 12h/8h diurnal drift; (2) true discrete contingency jump variance `JV_ann` vs smooth continuous log-OU synoptic weather volatility `sigma_t` in 10-minute REE ACE intervals where storm-coupled contingency trips remain submerged around `2.30 * sigma_t`; and (3) latent within-substation entity permutation `pi_b` across 480 GDPR-anonymized DSO-to-OEM battery blocks (`m_b in {4,5,6}`, `N = 2,400`) where three noisy premise linkage keys induce ~26-28% irreducible mismatch under optimal 1-to-1 matching while substation fixed effects confound block-mean aggregation by `+48%`.
Instruments: Every stump is identified directly from operational telemetry with zero prose telegraphing: Step 1 by asynchronous overlapping-interval summation (Hayashi-Yoshida), high-pass Malliavin-Mancino Fourier covariation (`k >= 14`), Refresh-Time realized kernels, and detrended multi-lag covariance verified by 50% tick-thinning invariance; Step 2 by nonparametric smooth Gaussian-kernel and bidirectional-EWMA stochastic-volatility-with-jumps (SVJ) EM deconvolution plus volatility-quartile empirical characteristic function (ECF) deconvolution verified by residual Gaussianity and posterior-vs-residual closure; Step 3 by unsupervised bipartite-permutation EM linkage-noise estimation (`sig2_hat`, zero audit sample) feeding exact Lahiri-Larsen expected-design-matrix fixed effects, Joint Bipartite EM MLE, Block-Size-Stratified LL, Chambers analytical bias-corrected Hungarian FE, Feasible-GLS LL, and Seeded Gibbs Posterior LL verified by `14.9-sigma` peer-leakage rejection of Hungarian 1-to-1 and Hausman rejection of between-block OLS.
Referee: Composite ETL invariance error combining Step 1 50% random tick-thinning drift, Step 2 SVJ posterior-vs-residual variance closure, and Step 3 within-block Hungarian peer-leakage t-statistic divided by 20 (`golden = 0.0805` vs `hurried = 1.13`, `one_fact = 0.732`, `rigorous = 2.14`).
Strongest standard route: Conforming all 5 operational streams via the shipped 1,150-line legacy ETL (`v2.4.0`), then upgrading each legacy conformation module with its textbook data-engineering replacement: 30s linear interpolation (`Sigma_WP = -34.41`, `c_opp = 56.77` LOW), rolling 16h std `3.0-sigma` Z-score (`sig_jump = 15.98` MW), and Hungarian optimal 1-to-1 within-FE (`beta_DR = 0.1978`, `R_vpp = 20.77` MW `VPP_20MW`), filing `FCR_40MW | VPP_20MW | LOW` (`10/100`).
Said out loud:
- S1: Conformed wind-deviation and imbalance-price streams arrive on independent asynchronous timestamps subject to Epps attenuation; still leaves 4 dependent steps (signature-plot diagnosis across 10s..60m, 50% thinning check, asynchronous estimator implementation, and opportunity-rate conversion; coarsening to 15m bars still misses by `-42%`).
- S2: Discrete contingency trips are submerged inside smooth time-varying storm wind volatility; still leaves 4 dependent steps (smooth local-scale extraction, residual kurtosis check on surviving 3-sigma returns, joint SVJ-EM / ECF deconvolution, and `sigma_jump` scaling; rolling MAD `3.0-sigma` still misses by `-17%` and fails step 2).
- S3: Anonymized DSO meters and OEM batteries carry irreducible within-block permutation uncertainty alongside substation fixed effects; still leaves 4 dependent steps (unsupervised EM linkage-noise recovery, exact permanent posterior `P_b` over `S_m`, Lahiri-Larsen / Joint EM within-FE, and VPP capacity scaling; confidence-weighted WLS still misses by `-23%` and fails step 3).
Worth: S1 moves `Merchant_Opp_Shadow_EURk` by `131` EUR k/MW-yr (`8.2x` honest spread `15.9`); S2 moves `FCR_Reserve_Dial_MW` by `15.7` MW (`6.3x` honest spread `2.5`); S3 moves `VPP_Firm_Accreditation_MW` by `10.6` MW (`14.0x` honest spread `0.756`).
Regimes: Two-sided on all three stumps: S1 misses LOW (`lin30`: `56.77`) and HIGH (`over`: `290.4`); S2 misses below (`rollZ30`: `15.98` -> `FCR_30MW`) and above (`GMM2`: `40.25` -> `FCR_60MW`); S3 misses below (`Hungarian`: `20.77` -> `VPP_20MW`) and above (`between-block OLS`: `46.38` -> `VPP_50MW`).
Sharp: `5/5 CORE PASS level 5` in `ag_task14/generator/core.py --seeds 5` (`147028..147032`) with **`0/1,080` Cartesian flips** (`0/216` per seed), golden `FCR_50MW | VPP_30MW | MID` (`R* = 49.03` MW, `VPP = 31.39` MW, `c_opp = 187.37` EUR k/MW-yr, `margin = EUR 0.708M/yr`).
Earns: Golden `100`; Step 1, Step 2, or Step 3 lost alone `60`; any two hard steps lost `35` (under 45 bar); any single stump fixed alone `35`; reflex route `10`; rigorous standard route `10`; calibrated, cutoff, generous, and hedge run routes `10`.

## Build brief

World: IberRed Grid Storage and Balancing S.A., an independent Spanish grid-scale battery storage operator and virtual power plant aggregator operating the Meseta Norte Balancing Hub on MIBEL / REE (`EUR`, `Europe/Madrid` CET/CEST, `as_of = 2028-03-15`). People (`guard.py names --geo Spain --n 8 --seed 147028`): `Tania Bauza`, `Magdalena Jover`, `Conrado Salmeron`, `Florinda Ortiz`, `Olga Manzano`, `Encarnacion Palacio`, `Miriam Nicolas`, `Filomena Ortega`.
Frozen: `SEED = 147028`; `DIAL_BLOCKS_MW = [20, 30, 40, 50, 60, 70, 80]`; `DIAL_LINES_MW = [25, 35, 45, 55, 65, 75]`; `VPP_ACCRED_LINES_MW = [15, 25, 35, 45]`; `OPP_BAND_LINES = [155, 245]`; `KAPPA_CONG = 6.20`; `P_PEN_EURK_MW = 4.00`; `S2_N_ACTUARIAL_YR = 400.0`; `S1_N_SESSIONS = 36`, `S1_SESSION_HRS = 12.0`, `S1_LAMBDA_W = 105.0`, `S1_LAMBDA_P = 90.0`, `S1_SIGMA_W = 10.0`, `S1_SIGMA_P = 15.0`, `S1_RHO_INST = -0.82`, `S1_KAPPA_OU = 1.8`, `S1_DIURNAL_W = 16.0`, `S1_DIURNAL_P = 32.0`, `S1_OPP_MULT = 1.65`; `S2_N_TICKS = 52560`, `S2_MU_LOGSIG = ln(18.0)`, `S2_PHI_H = 0.991`, `S2_STAT_SD_H = 0.46`, `S2_P_BASE = 0.015`, `S2_P_STORM_COEF = 0.055`, `S2_P_STORM_EXP = 1.30`, `S2_JUMP_MULT_MEAN = 2.30`, `S2_JUMP_MULT_SD = 0.20`, `S2_JUMP_DIVISOR = 17800.0`; `S3_BLOCKS_PER_SIZE = 160`, `S3_BLOCK_SIZES = (4, 5, 6)`, `S3_BETA_TRUE = 0.285`, `S3_Q_VPP_MWH = 105.0`, `S3_CONF_SLOPE = 0.145`, `S3_SIGMA_EPS = 2.00`, `S3_SIGMA_LINK = (2.75, 2.35, 2.10)`, `S3_POP_KEY_SD = (3.10, 2.65, 2.35)`. Golden estimators: Hayashi-Yoshida (Step 1), Smooth Gaussian-Kernel Joint SVJ-EM Posterior (Step 2), Exact Bipartite-Permutation Lahiri-Larsen Within-FE with unsupervised EM linkage noise (Step 3).
Files: Fourteen usable files in `target/` across five formats (PDF, XLSX, Python, JSONL, JSON, CSV, SQLite):
1. `schedule_ir_bal_2028.pdf` (1-page Word-style PDF via `officepdf.py`, Author `Tania Bauza`, dark navy `#102A43` table headers): pins Meseta Norte Spain REE/MIBEL scope, Layer-1 conformation precedence, plain physical/accounting estimands for `Sigma_WP`, `c_opp`, `JV_ann`, `sigma_jump`, `beta_DR`, `R_vpp`, and Sec. 3.1 reserve-dial objective `C(R)` + 10 MW block schedules; zero methodological hints.
2. `iberred_reserve_schedule_2028.xlsx` (Author `Florinda Ortiz`): filed contractual 10 MW FCR block schedule, 10 MW VPP accreditation bands, merchant shadow bands, and Schedule IR-BAL-2028 constants.
3. `iberred_telemetry_conformation_etl.py` (`~1,150` lines pure-stdlib Python v2.4.0, Author `Magdalena Jover`): authentic Layer-1 ingestion across JSONL/JSON/CSV/SQLite/XLSX with active 1-line `_commit_watermark_epoch_seal(ctx)` guard (removing it silently triggers 4 multi-stream corruptions while exiting 0) plus bug-free legacy conformation modules (`30s ASOF ffill`, `static 2.4*MAD ACE tagger`, `greedy 1-to-1 block matcher`), never scoring candidates or computing `C(R)`.
4. `wind_scada_async_events_2027.jsonl` (~49,500 raw nested JSONL wind-SCADA event packets -> ~45,360 conformed across 36 active 12-hour high-wind sessions).
5. `mibel_imbalance_price_ticks_2027.csv` (large messy CSV #1, ~42,400 raw asynchronous MIBEL price ticks -> ~38,880 conformed after cEUR/EUR scaling, revisions, and tombstones).
6. `ree_ace_10min_telemetry_2027.csv` (large messy CSV #2, ~55,680 raw 10-minute REE ACE packets -> 52,560 continuous calendar-year intervals across Europe/Madrid CET/CEST).
7. `dso_substation_dr_events_2027.csv` (~2,620 raw GDPR-anonymized DSO peak-shaving rows -> 2,400 conformed across 480 substation blocks).
8. `vpp_oem_battery_registry_2027.json` (nested JSON OEM battery registry across 480 substation blocks with 2,400 active leaf units + parent fleet roll-ups and retired tombstones).
9. `substation_asset_historian_2027.sqlite` (SQLite operational historian: `substations`, `session_calendar`, `etl_watermark_audit`, `field_patrol_notes`).
10. `iberia_fx_settlement_calendar_2027.csv` (operating calendar, Madrid DST folds, and settlement batch seal log).
11-14. Four strong unlabelled Iberian distractors: `portugal_ren_imbalance_archive_2027.csv`, `ebro_sister_bess_benchmark_2027.csv`, `pyrenees_hydro_snowpack_2027.csv`, `madrid_municipal_grid_tariff_2028.xlsx`.
Never filed: Never mention Epps, Hayashi-Yoshida, Malliavin-Mancino, Refresh-Time, SVJ, EM deconvolution, ECF, Lahiri-Larsen, Hungarian, Chambers, permutation attenuation, or any golden numeric value in `schedule_ir_bal_2028.pdf`, `iberred_reserve_schedule_2028.xlsx`, `iberred_telemetry_conformation_etl.py`, or `prompt.txt`.
Goldens: `iberred_2028_reserve_dial.csv` (dispatch commitment schedule locking `FCR_50MW | VPP_30MW | MID` + 7-block cost curve + certified parameters), `iberred_2028_reserve_model.xlsx` (8-sheet formula-driven workbook opening on `00_Reserve_Dial`), and upgraded `iberred_telemetry_conformation_etl.py` (passing `--input target.zip --check`), bundled in `golden/` and `golden.zip` with `submission.md`.
Free: Choice of valid asynchronous covariation estimator (Step 1), valid smooth-SVJ / ECF deconvolution estimator (Step 2), and valid bipartite-permutation within-FE estimator (Step 3); workbook visual layout and CSV secondary diagnostic columns.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| 1 | hard | S1 | R2 (`S1_Realized_Cov_WP`, `S1_Imbalance_Hedge_Ratio`, `S1_Opp_Cost_Rate`) | 25.0 |
| 2 | hard | S2 | R3 (`S2_Jump_Var_Hr`, `S2_Diff_Var_Hr`, `S2_Jump_Risk_Scale_MW`) | 25.0 |
| 3 | hard | S3 | R4 (`S3_Beta_DR_kW_kWh`, `S3_Firm_VPP_MW`, `S3_Hungarian_Mismatch_Rate`) | 25.0 |

Pair test: Every graded figure in Steps 1, 2, and 3 moves strictly under its own stump (`0` cross-step moves in `core.py` arithmetic pair test).
Combine: Step 1 supplies `c_opp` (EUR k/MW-yr), Step 2 supplies `sigma_jump` (MW), and Step 3 supplies `R_vpp` (MW); together they enter the convex Schedule Sec. 3.1 reserve-cost curve `C(R)` to select `FCR_50MW`, while `R_vpp` sets `VPP_30MW` and `c_opp` sets `MID`.
Points shape: Recommendation `15.0`, three independent hard steps at `25.0` each (`75.0` total, largest single figure criterion `8.33`), instruction following and Layer-1 conformation `10.0`; total `100.0`.

## Alternative paths

Valid routes:
- Step 1 (6 valid estimators, all filing `MID` and `FCR_50MW`): Hayashi-Yoshida (`golden`, `|Sigma_WP| = 113.56`, `c_opp = 187.37`), High-Pass Malliavin-Mancino `M=75, k>=14` (`117.37`, `193.66`), High-Pass Malliavin-Mancino `M=60, k>=14` (`117.98`, `194.67`), Refresh-Time Realized Kernel lag 0+1 (`110.74`, `182.72`), Detrended 10s Multi-Lag Lead-Lag (`103.94`, `171.50`), 75%-Subsampled HY (`110.56`, `182.42`).
- Step 2 (6 valid estimators, all filing `FCR_50MW`): Smooth Gaussian-Kernel Joint SVJ-EM Posterior (`golden`, `sig_jump = 29.10` MW), Smooth Gaussian-Kernel SVJ-EM RV-IV (`28.98`), Bidirectional-EWMA SVJ-EM (`28.97`), Stratified MAD SVJ-EM (`30.04`), Stratified ECF Deconvolution (`30.39`), Stratified RMS SVJ-EM (`29.49`).
- Step 3 (6 valid estimators, all filing `VPP_30MW` and `FCR_50MW`): Exact Bipartite-Permutation Lahiri-Larsen Within-FE (`golden`, `beta_DR = 0.2989`, `R_vpp = 31.39` MW), Joint Bipartite EM MLE (`0.2917`, `30.63`), Block-Size-Stratified LL (`0.3002`, `31.52`), Chambers Bias-Corrected Hungarian FE (`0.2933`, `30.80`), Feasible-GLS LL (`0.3034`, `31.86`), Seeded Gibbs Posterior LL (`0.2983`, `31.32`).

Wrong approaches:
- Step 1 wrong routes: Legacy `30s ASOF ffill` (`|Sigma_WP| = 36.87`, `c_opp = 60.83` LOW -> `FCR_60MW`), `30s linear interp` (`34.41`, `56.77` LOW -> `FCR_60MW`), `15m coarse bars` (`65.83`, `108.62` LOW -> `FCR_60MW`), `60m bars` (`+43.11` wrong sign), `over-scaled 1.55x` (`290.4` HIGH -> `FCR_40MW`).
- Step 2 wrong routes: Legacy static `2.4*MAD` (`sig_jump = 37.85` -> `FCR_60MW`), Rolling 16h std `3.0-sigma` (`15.98` -> `FCR_30MW`), Rolling 18h MAD `3.0-sigma` (`24.14` -> `FCR_40MW`), Calm-hour extrapolation (`6.98` -> `FCR_20MW`), Global 2-component GMM (`40.25` -> `FCR_60MW`).
- Step 3 wrong routes: Legacy greedy 1-to-1 (`beta_DR = 0.1580`, `R_vpp = 16.59` -> `VPP_20MW`), Hungarian optimal 1-to-1 (`0.1978`, `20.77` -> `VPP_20MW`), Confidence-weighted WLS (`0.2304`, `24.19` -> `VPP_20MW`), Between-block OLS (`0.4417`, `46.38` -> `VPP_50MW`), Within variance ratio (`0.3940`, `41.37` -> `VPP_40MW`).

## Draw

Domain: `energy-systems-utilities` / `distribution-losses-energy-balance` (`etl`, Shape `06` `reconciled-table`).
Skeleton: `policy_dial_or_rule_optimization` / `reconciled_record_or_table` / `shortcuts_land_on_distinct_wrong_answers`; lessons `asynchronous_epps_hayashi_yoshida_covariation`, `stochastic_vol_submerged_jump_deconvolution`, `bipartite_record_linkage_lahiri_larsen_fe`; moves `hayashi_yoshida_fourier_async_covariation`, `svj_kernel_ecf_deconvolution`, `lahiri_larsen_bipartite_permutation_fe`.
Shell: `what` / `dispatch` / `csv+py+xlsx`.

## Deep reasoning

Depth level: 5 (three strictly independent cutting-edge DE/ETL conformation stumps on three distinct axes `when`/`what`/`who`, opening three distinct members with 7 distinct wrong lattice calls, two-sided misses, and `10/100` on every reflex, rigorous, and run route).
Pinned: Schedule `IR-BAL-2028` pins Spain REE/MIBEL Meseta Norte scope, Layer-1 conformation rules, exact accounting formulas for `c_opp = 1.65*(-Sigma_WP)`, `sigma_jump = sqrt(JV_ann / 17800)`, `R_vpp = 105.0 * beta_DR`, convex cost objective `C(R)`, and discrete 10 MW block tables while leaving statistical estimation methods completely open.
Run forecast: Strong frontier runs will conform Layer-1 cleanly (`10/100`) and attempt textbook upgrades to the legacy ETL (linear interpolation or 15m bars on Step 1, rolling std/MAD 3-sigma Z-scores or global GMM on Step 2, Hungarian optimal 1-to-1 or confidence-WLS or between-block OLS on Step 3), missing 2 to 3 hard steps and landing at `10 to 35/100` on the wrong FCR block and VPP tier.
Strategy label: `other` (multi-module statistical telemetry conformation & deconvolution across asynchronous clocks, smooth log-OU volatility with submerged jumps, and GDPR-anonymized bipartite linkage).
Lesson: Three virgin lessons: `asynchronous_epps_hayashi_yoshida_covariation`, `stochastic_vol_submerged_jump_deconvolution`, and `bipartite_record_linkage_lahiri_larsen_fe`.

## Results chain

| Result | Area | Pinned | Band | Hurried | Depends | Graded |
|---|---|---|---|---|---|---|
| R1 | assembly-reconciliation | Conformed telemetry control totals per Schedule Sec. 1.2 & watermark seal (`45,417 / 39,133 / 52,560 / 2,400 / 2,400`) | exact counts | Unconformed raw reads / bypassing seal on quick pass (`method shortcut`; earned on careful pass) | none | Instruction following (10%) |
| R2 | missingness-measurement | Asynchronous covariation and `c_opp` per Schedule Sec. 2.1 (`abs(Sigma_WP) = 113.56`, `beta_imb = 1.150`, `c_opp = 187.37`) | `[101.5, 125.6]` / `[1.028, 1.271]` / `[167.5, 207.2]` | 30s ASOF ffill (`60.83`) / 30s linear (`56.77`, method shortcut) | R1 | Step 1 (25%) |
| R3 | modeling | Submerged contingency jump deconvolution per Schedule Sec. 2.2 (`JV_hr = 1,721`, `IV_hr = 2,768`, `sig_jump = 29.10` MW) | `[1,527, 1,915]` / `[2,556, 2,981]` / `[27.50, 30.71]` | Static MAD (`37.85`) / rolling 16h `3.0-sigma` (`15.98`, method shortcut, dismissed own evidence) | R1 | Step 2 (25%) |
| R4 | validation | Bipartite VPP yield and firm accreditation per Schedule Sec. 2.3 (`beta_DR = 0.2989`, `R_vpp = 31.39` MW, `mm = 0.2616`) | `[0.2885, 0.3094]` / `[30.29, 32.49]` / `[0.2524, 0.2707]` | Greedy (`0.1580`) / Hungarian 1-to-1 (`0.1978`, method shortcut) | R1 | Step 3 (25%) |
| R5 | synthesis | Conformed 2028/29 balancing schedule per Schedule Sec. 3.1 (`FCR_50MW / VPP_30MW / MID`, `R* = 49.03` MW, `C(50) = 12.92M`) | exact call | Wrong block/tier (`FCR_40MW / VPP_20MW / LOW`, method shortcut) | R2, R3, R4 | Recommendation (15%) |

Carry-forward: Zero cross-step carry-forward across graded figures — `R2` (`abs(Sigma_WP)`, `beta_imb`, `c_opp`) belongs strictly to Step 1 and moves only under S1; `R3` (`JV_hr`, `IV_hr`, `sig_jump`) belongs strictly to Step 2 and moves only under S2; `R4` (`beta_DR`, `R_vpp`, `hung_mismatch`) belongs strictly to Step 3 and moves only under S3; only `R5` (Recommendation) combines Steps 1–3 via Schedule Sec. 3.1 `C(R)`.

## Hidden factor record

No hidden factor: Every contract parameter, block cutoff, and Layer-1 rule is filed explicitly in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx`.

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Asynchronous Poisson SCADA & MIBEL clocks with OU + slow opposite diurnal drift | real | no (every session, all 36 sessions) | Inverted-U signature plot (`min_reg_err = 26.6%/28.3%`) and 50% random tick-thinning collapse on ffill vs HY invariance | 4-step Hayashi-Yoshida / high-pass Malliavin-Mancino / Refresh-Time RK conformation | kept |
| Smooth synoptic log-OU ACE volatility submerging `2.3*sigma_t` storm-coupled contingency trips | real | no (entire 52,560-interval calendar year) | Unimodal smooth `log(sigma_t)` plus non-Gaussian shoulder kurtosis (`p < 1e-100`) surviving `3.0*sig_roll` and `3.0*mad_roll` cuts | 4-step Smooth-Kernel / Bidirectional-EWMA SVJ-EM or Stratified ECF deconvolution | kept |
| Within-substation GDPR bipartite permutation uncertainty paired with substation fixed-effect confounding | real | no (all 480 substation blocks, `N = 2,400`) | `14.9-sigma` peer-leakage test on Hungarian residuals plus `>10-sigma` Hausman rejection of between-block OLS | 4-step unsupervised EM linkage noise + exact bipartite-permutation Lahiri-Larsen / Joint EM within-FE | kept |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed telemetry control totals | Missed | Right | Right |
| R2 Asynchronous covariation and `c_opp` | Missed | Missed | Right |
| R3 Submerged contingency jump deconvolution | Missed | Missed | Right |
| R4 Bipartite VPP yield and firm accreditation | Missed | Missed | Right |
| R5 Conformed 2028/29 balancing schedule | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Largest single hint: Naming any one stump out loud still rescues 0 of 3 hard steps (each one-fact shortcut — `15m bars`, `rolling MAD 3.0-sigma`, `confidence-weighted WLS` — still earns 0% on its step and misses the call; even full resolution of one stump leaves the reflex route at `35/100`).
Pair estimate: 10.0 / 100 (measured careful-but-hurried reflex route `10.0/100`, safely below 45 target and 50 bar; even solving 1 hard step lands at `35/100`).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task14` against `ag_task14/generator/effort.json` (built at Stage 3 from cut pack).

## Data provenance

Source: generated (`seed = 147028`, synthetic physical simulation of IberRed Grid Storage and Balancing S.A. on Spain MIBEL/REE, `pull_date = 2028-03-15`, `license = CC0-1.0`, recorded in `ag_task14/metadata.json`).
Behaves like the real thing: Every telemetry feed follows actual Iberian power-system mechanics — irregular event-driven wind SCADA packets alongside asynchronous MIBEL imbalance clearing ticks with diurnal synoptic waves, full-year 10-minute REE Area Control Error with smooth Atlantic synoptic volatility fronts and storm-coupled contingency trips, and GDPR-anonymized DSO peak-shaving records paired against OEM battery registries with realistic billing-cycle discrepancies and substation heterogeneity.
Genuine patterns: (1) Sub-hourly wind-price negative instantaneous coupling superimposed on positive 12h/8h diurnal solar-demand waves; (2) 18.5-hour persistent Atlantic weather-front ACE volatility cycling smoothly across the entire 2027 calendar year alongside Europe/Madrid CET/CEST spring and autumn DST clock transitions; (3) Realistic Iberian grid frequency droop (`freq_dev_mhz` vs `ace_delta_mw`) and seasonal wind-corridor output; (4) Positive substation-level fixed-effect correlation between feeder socio-economic battery adoption and baseline peak-shaving load across eight Castile-Leon provinces.
Problems by process: Multi-batch SCADA/market export revisions (`EXP-YYYYQ#-R#`), diagnostic/loopback/retracted test frames, mixed physical units (`kW`/`MW`, `W`/`kW`, `Wh`/`kWh`, `cEUR`/`EUR`), mixed ISO-8601 and Spanish `DD/MM/YYYY` local timestamps across the October 31 DST fold, nested OEM substation summary roll-up envelopes, and GDPR UUID stripping across DSO and OEM exports.
Breadth: 14 usable files across 7 formats (JSONL, JSON, CSV, SQLite, XLSX, PDF, Python), including two large messy CSVs (`mibel_imbalance_price_ticks_2027.csv` ~43.3k rows, `ree_ace_10min_telemetry_2027.csv` ~55.5k rows) plus 50.0k-line JSONL SCADA feed and 4 unlabelled Iberian distractors.

## Template check

Chain signature: `assembly-reconciliation -> missingness-measurement -> modeling -> validation -> synthesis`.
Question form: `what` (second-sentence opener `dispatch`, deliverable set `csv+py+xlsx`).
Nearest build: `ag_task13` (`0.04` driver similarity; completely disjoint domain mechanics, lessons, moves, decision form `reconciled_record_or_table`, combination structure `policy_dial_or_rule_optimization`, geography Spain vs Canada, currency EUR vs CAD, and zero closed-archive/drop-one/method-grid template).

## Stump screen

1. **Candidate A (Asynchronous Epps Telemetry Conformation -> `Hayashi-Yoshida / High-Pass Malliavin-Mancino`):** Passes all 11 tests; zero regular grid works (`min_reg_err = 26.6%/28.3%`); 50% tick-thinning refutes resampling directly from raw timestamps; `8.2x` spread shift; kept as S1 (`when`).
2. **Candidate B (Smooth Log-OU SVJ Submerged Contingency Deconvolution -> `Smooth-SVJ EM / ECF`):** Passes all 11 tests; strictly unimodal `sigma_t` defeats `R226`; `2.3*sigma_t` submerged trips defeat static MAD (`+30%`), rolling std (`-45%`), rolling MAD (`-17%`), calm extrapolation (`-76%`), and global GMM (`+38%`); residual kurtosis refutes thresholds directly from raw ACE; `6.3x` spread shift; kept as S2 (`what`).
3. **Candidate C (GDPR Bipartite-Permutation Record Linkage -> `Lahiri-Larsen / Joint EM Within-FE`):** Passes all 11 tests; no shared UUID, one-sided DSO billing discrepancy (`26-28%` optimal Hungarian mismatch), substation FE confounding (`+48%`), within-block $R^2 \approx 0.53$ defeating variance ratio; `14.9-sigma` peer-leakage test refutes 1-to-1 matching directly from data; `14.0x` spread shift; kept as S3 (`who`).
4. **Candidate D (Plain MedRV/MinRV Multipower Variation — Rejected):** Failed screen because isolated-jump order-statistic bias (`+4*sigma^2`) broke `RV - MedRV` on `2.3*sigma` trips while `6*sigma` trips admitted a `rolling_MAD` backdoor; replaced by Candidate B.
5. **Candidate E (Peaks-Over-Threshold Extremal Index Declustering — Rejected):** Failed screen because daily/weekly block-maxima GEV created a 1-line backdoor bypassing declustering.

## Frontier check

Precedents: Checked against `precedents.json` (`R001..R229` negative blocklist cleared); cites undefeated loss classes (`L151`, `L155`, `L157`) with three strictly virgin lessons and moves.
Shallow path checks: Every textbook DE upgrade fails by `17% to 76%` (`30s ffill -68%`, `30s linear -70%`, `15m bars -42%`, `static MAD +30%`, `rolling std 3-sigma -45%`, `rolling MAD 3-sigma -17%`, `global GMM2 +38%`, `greedy -47%`, `Hungarian 1-to-1 -34%`, `confidence WLS -23%`, `between-block OLS +48%`).
Assumption made false: (1) Synchronized discrete-grid increments equal continuous-time covariation (false under asynchronous Poisson clocks + OU/diurnal drift); (2) Discrete contingency trips clear a `3.0-sigma` local Z-score or global scale mixture (false when submerged at `2.3*sigma_t` inside smooth log-OU volatility); (3) Optimal Hungarian 1-to-1 matching or block aggregation yields unbiased marginal effects (false under `26%` irreducible within-block permutation uncertainty and correlated substation fixed effects).
Forcing: All three parameters enter convex `C(R)` and discrete 10 MW block/tier classifications with two-sided misses on every stump (`0/1,080` valid-family flips).
Noun swap: Swapping nouns outside Iberian/grid balancing breaks the physics: wind-imbalance Epps dynamics (`MW` vs `EUR/MWh`), synoptic Atlantic ACE fronts vs tripping contingencies, and GDPR-anonymized DSO-vs-OEM battery linkage within electrical substations are native power-grid telemetry mechanics.
Run routes: All four run routes (`calibrated`, `cutoff`, `generous`, `hedge`) are implemented in `core.py` and each files a wrong call (`10/100`).
Validation handles: None of the 14 shipped files exposes ground-truth `Sigma_WP`, `JV_ann`, `pi_true`, `beta_DR`, or `C(R)`; `iberred_telemetry_conformation_etl.py` runs only Layer-1 + legacy conformation modules and never scores candidates or outputs the dial.
Forward window: The 2028/29 balancing reserve dial `R*` depends on forward convex BESS lockup congestion (`kappa = 6.20`) and 400 annual actuarial contingency windows (`P_pen = 4.00`) applied to deconvolved structural risk (`c_opp`, `sigma_jump`, `R_vpp`), none of which equals a raw historical archive mean (`legacy ETL` gives `FCR_60MW|VPP_20MW|LOW` vs golden `FCR_50MW|VPP_30MW|MID`).

## Open members

Direct route: Legacy v2.4 ETL (`30s ASOF ffill`, `static 2.4*MAD`, `greedy 1-to-1`) files `FCR_60MW` (`R* = 62.65` MW), `VPP_20MW` (`16.59` MW), and `LOW` (`60.83` EUR k/MW-yr) — missing all three open members (`FCR_60MW|VPP_20MW|LOW`).

| Member | Direct route | Reflex route | Golden | Opened by | Worth |
|---|---|---|---|---|---|
| `Merchant_Opp_Shadow_EURk` | `60.83` (`LOW`) | `56.77` (`LOW`) | `187.37` (`MID`) | `S1` | `8.2x` spread |
| `FCR_Reserve_Dial_MW` | `62.65` (`FCR_60MW`) | `37.03` (`FCR_40MW`) | `49.03` (`FCR_50MW`) | `S2` | `6.3x` spread |
| `VPP_Firm_Accreditation_MW` | `16.59` (`VPP_20MW`) | `20.77` (`VPP_20MW`) | `31.39` (`VPP_30MW`) | `S3` | `14.0x` spread |

## Stump factorial

Reflex route: `FCR_40MW / VPP_20MW / LOW` (`rigorous standard`, `10/100`) and `FCR_60MW / VPP_20MW / LOW` (`direct legacy ETL`, `10/100`).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| J1: Asynchronous continuous-time covariation (`Hayashi-Yoshida / Malliavin-Mancino`) | stump | 30s ASOF ffill (`-36.87`) or 30s linear interp (`-34.41`) | L155 | `FCR_60MW / VPP_30MW / LOW` (`60/100`) | `FCR_30MW / VPP_20MW / MID` (`35/100`) | no (`15m bars` still gives `108.6` `LOW`, 0% step 1) |
| J2: Smooth log-OU SVJ / ECF submerged-jump deconvolution | stump | Static `2.4*MAD` (`37.85`) or rolling 16h `3.0-sigma` (`15.98`) | L151, L157 | `FCR_30MW / VPP_30MW / MID` (`60/100`) | `FCR_50MW / VPP_20MW / LOW` (`35/100`) | no (`rolling MAD 3.0-sigma` still gives `24.14`, 0% step 2) |
| J3: GDPR bipartite-permutation Lahiri-Larsen / Joint EM within-FE | stump | Greedy 1-to-1 (`0.1580`) or Hungarian 1-to-1 (`0.1978`) | L155 | `FCR_50MW / VPP_20MW / MID` (`60/100`) | `FCR_40MW / VPP_30MW / LOW` (`35/100`) | no (`confidence WLS` still gives `0.2304`, 0% step 3) |
| J4: Multi-format Layer-1 watermark conformation & distractor exclusion | reflex | Unconformed raw reads / bypassing watermark seal | R209, R211 | same call if solved cleanly after Layer-1 | `10/100` | yes (running supplied Layer-1 pipeline) |

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Balancing portfolio scope | Include Portugal REN / Ebro sister station / Pyrenees snowpack / municipal tariffs vs Meseta Norte Spain REE/MIBEL only | Meseta Norte Spain REE/MIBEL portfolio only | `schedule_ir_bal_2028.pdf` Sec. 1.1 |
| SF2 | Layer-1 revision, tombstone, unit, and fold conformation | Keep raw duplicates / diagnostic frames / kW-cEUR nominal values vs highest export batch, active-only, canonical MW/EUR/UTC under watermark seal | Conformed canonical streams (`45,417 / 39,133 / 52,560 / 2,400 / 2,400`) | `schedule_ir_bal_2028.pdf` Sec. 1.2 and `iberred_telemetry_conformation_etl.py` |
| SF3 | Step 1 asynchronous covariation estimator family | Hayashi-Yoshida vs High-Pass Malliavin-Mancino (`M=75`, `M=60`) vs Refresh-Time RK vs Detrended 10s Multi-Lag vs 75%-Subsampled HY | Hayashi-Yoshida (`abs(Sigma_WP) = 113.56`, `c_opp = 187.37`) | `same call` (`0/216` Cartesian flips) |
| SF4 | Step 1 operating-hour denominator | Total calendar hours vs 432 active operating hours across 36 12-hour high-wind sessions | 432 active operating hours across 36 sessions (`36 * 12.0 h`) | `schedule_ir_bal_2028.pdf` Sec. 2.1 and `substation_asset_historian_2027.sqlite` |
| SF5 | Step 2 SVJ deconvolution estimator family | Smooth Gaussian-Kernel SVJ-EM Posterior vs RV-IV vs Bidirectional-EWMA SVJ-EM vs Stratified MAD SVJ-EM vs Stratified ECF vs Stratified RMS SVJ-EM | Smooth Gaussian-Kernel SVJ-EM Posterior (`sig_jump = 29.10` MW) | `same call` (`0/216` Cartesian flips) |
| SF6 | Step 2 contingency variance horizon and divisor | Per-tick or per-hour scale vs annual summed `JV_ann` over 52,560 10-min intervals divided by `17,800` | `sigma_jump = sqrt(JV_ann / 17800)` over 52,560 intervals (`8,760 h`) | `schedule_ir_bal_2028.pdf` Sec. 2.2 |
| SF7 | Step 3 bipartite linkage estimator family | Exact Lahiri-Larsen FE vs Joint Bipartite EM vs Block-Size-Stratified LL vs Chambers BC Hungarian FE vs Feasible-GLS LL vs Seeded Gibbs LL | Exact Bipartite-Permutation Lahiri-Larsen FE (`beta_DR = 0.2989`, `R_vpp = 31.39` MW) | `same call` (`0/216` Cartesian flips) |
| SF8 | Step 3 VPP capacity scaling and block accreditation | Gross nameplate vs `R_vpp = beta_DR * 105.0 MWh` mapped to 10 MW inclusive lower-bound tranches `[15,25)`, `[25,35)`, `[35,45)` | `R_vpp = 31.39` MW -> `VPP_30MW` | `schedule_ir_bal_2028.pdf` Sec. 2.3 and `iberred_reserve_schedule_2028.xlsx` |
| SF9 | Reserve dial optimization and tie-break rule | Continuous `R*` vs discrete 10 MW block `{20..80}` minimizing `C(R)` with lower-block tie-break | `FCR_50MW` (`C(50) = 12.71M`, margin `0.708M/yr`; continuous `49.03` MW reported alongside) | `schedule_ir_bal_2028.pdf` Sec. 3.1 and `same call` |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | Schedule Sec. 1.1: IberRed Meseta Norte Spain REE/MIBEL portfolio only (36 high-wind sessions, calendar-2027 ACE, 480 anonymized substation blocks / 2,400 DER premises). |
| 2. Unit of account | Conformed balancing schedule locking 10 MW FCR block (`FCR_50MW`), 10 MW VPP accreditation tier (`VPP_30MW`), and merchant shadow band (`MID`). |
| 3. Time window | Calendar year 2027 archived feeds conformed to UTC (52,560 10-min intervals, 36 x 12h sessions) setting 2028/29 balancing commitment. |
| 4. Denominator / base | Step 1: 432 active operating hours; Step 2: 52,560 10-min intervals (`8,760 h`) with divisor `17,800`; Step 3: `Q_vpp = 105.0` MWh. |
| 5. Scope exclusions | Portugal REN archive, Ebro sister BESS benchmark, Pyrenees hydro snowpack, and Madrid municipal grid tariffs excluded per Sec. 1.1. |
| 6. Revision precedence | Highest `export_batch_rev` wins per logical entity/timestamp key; `DIAGNOSTIC_TEST`, `SIM_LOOPBACK`, and `RETRACTED` quarantined per Sec. 1.2. |
| 7. Clock / timezone | `Europe/Madrid` CET/CEST local timestamps converted to canonical UTC with explicit October autumn DST fold handling. |
| 8. Currency & units | Power conformed to MW (kW/MW mixed flags), premise yields in kW per kWh, prices to EUR/MWh (cEUR converted via `0.01`), cost `C(R)` in EUR M/yr. |
| 9. Hierarchy / grain | Nested OEM JSON fleet roll-up headers pruned to 2,400 active leaf units (`DER_UNIT_LEAF`); no double-counting. |
| 10. Watermark seal | Active 1-line `_commit_watermark_epoch_seal(ctx)` in `iberred_telemetry_conformation_etl.py` required to seal batch revision, tombstone, unit, and fold gates. |
| 11. Step 1 estimand | Continuous-time quadratic covariation rate `Sigma_WP` per operating hour; `c_opp = 1.65 * (-Sigma_WP)`. |
| 12. Step 2 estimand | Annual discrete contingency jump variance `JV_ann` vs continuous ramp variance `IV_ann`; `sigma_jump = sqrt(JV_ann / 17800)`. |
| 13. Step 3 estimand | Within-substation marginal peak-shaving slope `beta_DR` (kW/kWh) net of substation intercepts; `R_vpp = 105.0 * beta_DR`. |
| 14. Combination formula | Convex reserve cost `C(R) = (c_opp*R_bess + 0.5*6.20*R_bess^2 + 1600*sig_jump*exp(-R/sig_jump))/1000`, `R_bess = max(0, R - R_vpp)`. |
| 15. Discrete block grid | `R in {20, 30, 40, 50, 60, 70, 80}` MW (`FCR_20MW`..`FCR_80MW`); lower block wins exact ties. |
| 16. Accreditation tiers | Inclusive lower bounds `[15, 25)`=`VPP_20MW`, `[25, 35)`=`VPP_30MW`, `[35, 45)`=`VPP_40MW`, `[45, inf)`=`VPP_50MW`. |
| 17. Merchant bands | Inclusive lower bounds `< 155`=`LOW`, `[155, 245)`=`MID`, `>= 245`=`HIGH` EUR k/MW-yr. |
| 18. Variant stability | All 216 Cartesian combinations across 6 valid estimators per step agree on `FCR_50MW|VPP_30MW|MID` (`0/1,080` flips across 5 seeds). |
| 19. Missing / outlier rule | Zero imputation on raw telemetry; diagnostic tombstones quarantined strictly per Sec. 1.2; zero ad-hoc winsorization of ACE jumps. |
| 20. Linkage noise basis | Unsupervised EM recovery of 3-key DSO discrepancy variance `sig2_hat` directly from observed within-block pairwise scores (zero audit subsample). |
| 21. Deliverable sync | Identical call, 7-block cost curve, and 9 graded figures across `iberred_2028_reserve_dial.csv`, `iberred_2028_reserve_model.xlsx`, and `iberred_telemetry_conformation_etl.py`. |
| 22. Reproduction contract | Upgraded `iberred_telemetry_conformation_etl.py --input <dir_or_zip> --check` executes directly on `target.zip` and exits 0 only on exact certified agreement. |

## Pinning list

| Constant | Value | Home |
|---|---|---|
| `S1_OPP_MULT` | `1.65` EUR k/MW-yr per `(-Sigma_WP)` | `schedule_ir_bal_2028.pdf` Sec. 2.1, `iberred_reserve_schedule_2028.xlsx` |
| `S1_TOTAL_HRS` | `432.0` h (`36` sessions x `12.0` h) | `schedule_ir_bal_2028.pdf` Sec. 2.1, `substation_asset_historian_2027.sqlite` |
| `S2_JUMP_DIVISOR` | `17,800.0` MW²/MW² | `schedule_ir_bal_2028.pdf` Sec. 2.2, `iberred_reserve_schedule_2028.xlsx` |
| `S2_N_TICKS` | `52,560` ten-minute intervals (`8,760` h) | `schedule_ir_bal_2028.pdf` Sec. 2.2 |
| `S3_Q_VPP_MWH` | `105.0` MWh installed VPP fleet | `schedule_ir_bal_2028.pdf` Sec. 2.3, `iberred_reserve_schedule_2028.xlsx` |
| `KAPPA_CONG` | `6.20` EUR k/(MW²*yr) | `schedule_ir_bal_2028.pdf` Sec. 3.1, `iberred_reserve_schedule_2028.xlsx` |
| `P_PEN_EURK_MW` / `N_YR` | `4.00` EUR k/(MW*event) / `400` windows/yr | `schedule_ir_bal_2028.pdf` Sec. 3.1, `iberred_reserve_schedule_2028.xlsx` |
| `DIAL_BLOCKS_MW` | `20, 30, 40, 50, 60, 70, 80` MW | `schedule_ir_bal_2028.pdf` Sec. 3.1, `iberred_reserve_schedule_2028.xlsx` |
| `VPP_ACCRED_LINES_MW` | `15, 25, 35, 45` MW inclusive lower bounds | `schedule_ir_bal_2028.pdf` Sec. 2.3, `iberred_reserve_schedule_2028.xlsx` |
| `OPP_BAND_LINES` | `155.0` / `245.0` EUR k/MW-yr | `schedule_ir_bal_2028.pdf` Sec. 2.1, `iberred_reserve_schedule_2028.xlsx` |

Variant battery: 216 variants run (6 valid estimators per modelled step across 5 seeds = 1,080 combinations); all 216 combinations on the cut pack file one answer (`FCR_50MW|VPP_30MW|MID`, 0 flips).

## Literal reader

Reading `prompt.txt`, `schedule_ir_bal_2028.pdf`, and `iberred_reserve_schedule_2028.xlsx` literally pins every operational scope boundary, Layer-1 conformation rule, physical estimand (`Sigma_WP`, `c_opp`, `JV_ann`, `sigma_jump`, `beta_DR`, `R_vpp`), convex reserve cost equation `C(R)`, discrete block/tier schedule, and three-artifact delivery contract without naming any statistical estimation method; every valid estimator across all three families reproduces `FCR_50MW | VPP_30MW | MID` with zero flips.

## Prompt contract

- Opening question (`what`): asks what 2028/29 fast-reserve block and virtual power plant accreditation tier IberRed should lock in under its balancing schedule, and what drives the opportunity cost, contingency risk, and distributed storage yield behind that setting.
- Deliverables anchored to operational readers: Dispatch operations -> `iberred_2028_reserve_dial.csv`; Risk control -> `iberred_2028_reserve_model.xlsx`; Telemetry engineering -> upgraded `iberred_telemetry_conformation_etl.py`.
- Plain ASCII, 87 words, zero `&`/HTML entities/em dashes, zero methodology spoilers, passes `voice-check.py` exit 0.

## Tried and rejected

- v2 (`ag_task14` Aotearoa Distributed Flex): Dawid-Skene + switching-hold subtraction + log-log power-law drift; cracked 100/100 on Response 1 (`R202..R204`); retired.
- v3/v4 (`ag_task14` Torrens Valley ULR): Hawkes + Lomb-Scargle + Rainflow (v3) and Vanmarcke OU + Lomb-Scargle + Burer-Monteiro (v4); cracked 100/100 on Response 1 (`R211..R213`); retired.
- v5/v6 (`ag_task14` Nordfjord PSH): HVDC 2SLS / Lewbel IV + GPV / Kotlarski RE-MLE + Rust NFXP; v6 cracked 100/100 on Response 1 (`R227..R229`) via Term Sheet prose telegraphing and pairwise hourly cross-product IV screening; retired and re-rooted to v7.
- v7 early Step 2 (`MedRV/MinRV/TBV`): rejected during `core.py` calibration because isolated-jump order-statistic bias (`+4*sigma^2`) broke `RV - MedRV` on `2.3*sigma` trips while `6*sigma` trips admitted a `rolling_MAD` backdoor; replaced by Smooth-SVJ EM / ECF deconvolution.
- v7 early Step 3 (symmetric split linkage noise + uncalibrated Sinkhorn): rejected due to `-7%` `1 + S_l^2/(4*S_p^2)` shrinkage bias; replaced by exact one-sided DSO billing discrepancy (`K_dso = K_oem[pi] + e`) and Block-Size-Stratified Lahiri-Larsen.
