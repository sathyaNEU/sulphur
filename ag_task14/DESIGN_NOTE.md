# ag_task14: Setting IberRed Grid Storage and Balancing S.A. 2028/29 Fast-Reserve Allocation Dial and VPP Firm Accreditation Tier

## Stump core

Unobserved part: Three independent latent telemetry-conformation quantities govern IberRed's 2028/29 balancing reserve schedule: (1) true instantaneous continuous-time wind-deviation vs MIBEL imbalance-price diffusion covariance `Sigma_WP` concealed beneath 15-minute point-sampled telemetry from a coupled bivariate Ornstein-Uhlenbeck generator where fast aFRR/mFRR price reversion (`A_PP = -2.90 hr^-1`) and positive price-responsive wind curtailment/release (`A_WP = +1.05`) enter `Phi = exp(A dt)` so exact discrete-time `VAR(1)` passes AIC/BIC, Ljung-Box whiteness (`|ac1| < 0.004`), and `VAR(4)` stability while understating `Sigma_WP` by `-54%`; (2) true discrete contingency jump variance `JV_ann` vs smooth continuous log-OU synoptic weather volatility `sigma_t` in 52,560 10-minute REE ACE intervals where storm-coupled contingency trips remain submerged around `2.30 * sigma_t` (retained proven `L161`); and (3) true structural marginal VPP peak-shaving capability `beta_DR` prior to unobserved stochastic local feeder thermal curtailment across 4,800 strictly positive metered activations `Y = min(Y_VPP, Y_grid)` (`Y > 10 kW`, zero constant cap, zero boundary pile-up, zero regime flag) where comparable error scales (`sig_S = 4.2`, `sig_D = 4.6`) cap even extreme-quantile regression slopes at `0.545 * beta_DR`.
Instruments: Every stump is identified directly from operational telemetry with zero prose telegraphing: Step 1 by continuous-time matrix-logarithm generator embedding `A = logm(Phi)/dt` paired with discrete Lyapunov inversion, empirical-covariance Lyapunov, exact Kronecker integral inversion, direct continuous-time Gaussian SDE MLE, 30-minute subsampled embedding, and split-half pooled embedding verified by 30-minute subsampling invariance (where discrete `Q(dt)/dt` collapses `-54% -> -75%`); Step 2 by nonparametric smooth Gaussian-kernel and bidirectional-EWMA stochastic-volatility-with-jumps (SVJ) EM deconvolution plus volatility-quartile empirical characteristic function (ECF) deconvolution verified by unflagged residual kurtosis (`+0.79`, `>35 SE`), zero-density ceiling violation on Bipower (`0.907` vs `0.790`), and posterior-vs-residual closure; Step 3 by Maddala-Nelson (1974) two-sided stochastic short-side disequilibrium MLE (Normal, exact truncated-normal EM, Student-t15, Logistic, Correlated Bivariate-Normal, and 4-Corridor Stratified MN) using disjoint physical shifters (`battery_kwh`, `pre_event_soc_frac` on VPP capability; `feeder_load_ratio`, `transformer_temp_c` on feeder thermal headroom) verified by massive BIC dominance (`Delta BIC = +131` vs Poly2, `+806` vs SFA, `+147` vs ordinary 2-component MoE).
Referee: Composite diagnostic error combining Step 1 30-minute subsampling drift, Step 2 SVJ posterior-vs-residual / MAD24 unflagged kurtosis / Bipower zero-density excess, and Step 3 Maddala-Nelson BIC advantage (`golden = 0.0327` vs `hurried = 1.67`, `one_fact = 1.21`, `rigorous = 1.68`).
Strongest standard route: Conforming all 5 operational streams via the shipped ~1,900-line legacy ETL (`v2.4.0`), then upgrading each legacy conformation module with its self-confirming textbook replacement: exact `VAR(1)`/`VAR(4)` innovation covariance `Q15 / 0.25h` (`c_opp = 88.78` LOW), 24-tick centered MAD `4.0-sigma` truncation (`sig_jump = 11.53` MW -> `FCR_30MW`, corroborated by Bipower `12.98` MW -> `FCR_30MW`), and quadratic interaction `Poly2` evaluated at `p05` feeder load (`beta_DR = 0.1407`, `R_vpp = 14.77` MW `VPP_10MW`), filing `FCR_30MW | VPP_10MW | LOW` (`10/100`).
Said out loud:
- S1: Fifteen-minute wind-deviation and imbalance-price series are point-sampled from a coupled continuous-time diffusion with fast intraday reversion and price-responsive curtailment; still leaves 4 dependent steps (subsampling invariance check across 15m/30m/60m, real matrix-log generator `A = logm(Phi)/dt`, continuous Lyapunov / Kronecker / CT-SDE MLE inversion, and opportunity-rate conversion; diagonal-only scalar OU still gives `136.1` LOW and 0% on Step 1).
- S2: Discrete contingency trips are submerged inside smooth time-varying storm wind volatility; still leaves 4 dependent steps (smooth local-scale extraction, unflagged residual kurtosis & zero-density ceiling diagnostics refuting MAD/Bipower, joint SVJ-EM / ECF deconvolution, and `sigma_jump` scaling; Bipower Variation still gives `12.98` MW -> `FCR_30MW` and 0% on Step 2).
- S3: Metered substation peak shaving reflects the unobserved minimum of true VPP battery capability and stochastic local feeder thermal headroom; still leaves 4 dependent steps (disjoint physical shifter specification, negative-skewness / BIC diagnostics refuting Poly2/QuantReg/SFA/MoE, Maddala-Nelson short-side MLE or exact truncated-normal EM, and VPP capacity scaling; Poly2 at minimum load still gives `15.47` MW `VPP_20MW` and 0% on Step 3).
Worth: S1 moves `Merchant_Opp_Shadow_EURk` by `106` EUR k/MW-yr (`30.3x` honest spread `3.5`); S2 moves `FCR_Reserve_Dial_MW` by `19.1` MW (`16.6x` honest spread `1.15`); S3 moves `VPP_Firm_Accreditation_MW` by `18.1` MW (`20.4x` honest spread `0.889`).
Regimes: Two-sided on all three stumps: S1 misses LOW (`VAR(1)`: `88.78`, `Diff15`: `135.2`, `DiagOU`: `136.1`) and HIGH (`over`: `301.8`); S2 misses below (`MAD24 4.0-sigma`: `11.53`, `Bipower`: `12.98` -> `FCR_30MW`) and above (`GMM2`: `42.65` -> `FCR_60MW`); S3 misses below (`OLS`: `9.23`, `Poly2 p05`: `14.77`, `QuantReg 0.95`: `11.35`, `SFA`: `9.50`, `MoE`: `22.49` -> `VPP_10MW`/`VPP_20MW`) and above (`naive mean(Y/X)`: `60.54` -> `VPP_50MW`).
Sharp: `5/5 CORE PASS level 5` in `ag_task14/generator/core.py --seeds 5` (`148028..148032`) with **`0/1,080` Cartesian flips** (`0/216` per seed), golden `FCR_50MW | VPP_30MW | MID` (`R* = 51.96` MW, `VPP = 32.86` MW, `c_opp = 194.68` EUR k/MW-yr, `margin = EUR 0.462M/yr` on seed `148028`; 5-seed mean `R* = 48.97` MW).
Earns: Golden `100`; Step 1, Step 2, or Step 3 lost alone `60`; any two hard steps lost `35` (under 45 bar); any single stump fixed alone `35`; reflex route `10`; rigorous standard route `10`; calibrated, cutoff, generous, and hedge run routes `10`.

## Build brief

World: IberRed Grid Storage and Balancing S.A., an independent Spanish grid-scale battery storage operator and virtual power plant aggregator operating the Meseta Norte Balancing Hub on MIBEL / REE (`EUR`, `Europe/Madrid` CET/CEST, `as_of = 2028-03-15`). People (`guard.py names --geo Spain --n 8 --seed 147028`): `Tania Bauza`, `Magdalena Jover`, `Conrado Salmeron`, `Florinda Ortiz`, `Olga Manzano`, `Encarnacion Palacio`, `Miriam Nicolas`, `Filomena Ortega`.
Frozen: `SEED = 148028`; `DIAL_BLOCKS_MW = [20, 30, 40, 50, 60, 70, 80]`; `DIAL_LINES_MW = [25, 35, 45, 55, 65, 75]`; `VPP_ACCRED_LINES_MW = [15, 25, 35, 45]`; `OPP_BAND_LINES = [155, 245]`; `KAPPA_CONG = 6.20`; `P_PEN_EURK_MW = 4.00`; `S2_N_ACTUARIAL_YR = 400.0`; `S1_N_TICKS = 35040`, `S1_DT_HR = 0.25`, `S1_A_TRUE = [[-0.65, +1.05], [-0.04, -2.90]]`, `S1_SIGMA_W = 10.0`, `S1_SIGMA_P = 20.0`, `S1_RHO_INST = -0.60`, `S1_OPP_MULT = 1.65`; `S2_N_TICKS = 52560`, `S2_MU_LOGSIG = ln(18.0)`, `S2_PHI_H = 0.991`, `S2_STAT_SD_H = 0.46`, `S2_P_BASE = 0.015`, `S2_P_STORM_COEF = 0.055`, `S2_P_STORM_EXP = 1.30`, `S2_JUMP_MULT_MEAN = 2.30`, `S2_JUMP_MULT_SD = 0.20`, `S2_JUMP_DIVISOR = 20500.0`; `S3_N_SUBSTATIONS = 48`, `S3_UNITS_PER_SUB = 10`, `S3_EVENTS_PER_UNIT = 10` (`N = 4,800`), `S3_A_SUP = 14.0`, `S3_BETA_TRUE = 0.300`, `S3_GAMMA_SOC = 12.0`, `S3_SIGMA_S = 4.2`, `S3_A_GRID = 54.0`, `S3_G_LOAD = -11.0`, `S3_G_TEMP = -0.16`, `S3_SIGMA_D = 4.6`, `S3_Q_VPP_MWH = 105.0`. Golden estimators: Coupled Continuous-Time Bivariate OU Matrix-Log + Discrete Lyapunov (Step 1), Smooth Gaussian-Kernel Joint SVJ-EM Posterior (Step 2), Exact Maddala-Nelson Normal Short-Side MLE (Step 3).
Files: Fourteen usable files in `target/` across seven formats (PDF, XLSX, Python, JSONL, JSON, CSV, SQLite):
1. `schedule_ir_bal_2028.pdf` (1-page Word-style PDF via `officepdf.py`, Author `Tania Bauza`, dark navy `#102A43` table headers): pins Meseta Norte Spain REE/MIBEL scope, conformation precedence, plain physical/accounting estimands for `Sigma_WP`, `c_opp`, `JV_ann`, `sigma_jump`, `beta_DR`, `R_vpp`, and Sec. 3.1 reserve-dial objective `C(R)` + 10 MW block schedules; zero methodological hints.
2. `iberred_reserve_schedule_2028.xlsx` (Author `Florinda Ortiz`): filed contractual 10 MW FCR block schedule, 10 MW VPP accreditation bands, merchant shadow bands, and Schedule IR-BAL-2028 constants.
3. `iberred_telemetry_conformation_etl.py` (`~1,900` lines pure-stdlib Python v2.4.0, Author `Magdalena Jover`): authentic telemetry ingestion across JSONL/JSON/CSV/SQLite/XLSX with active 1-line `_commit_watermark_epoch_seal(ctx)` guard (removing it silently triggers 4 multi-stream corruptions while exiting 0) plus bug-free legacy analytical staging modules (`15-min first-difference covariation`, `static 3.0*SD ACE alarm tagger`, `pooled univariate OLS VPP yield`), never scoring candidates or computing `C(R)`.
4. `wind_scada_15min_telemetry_2027.jsonl` (~38,600 raw nested JSONL 15-minute wind-SCADA packets -> 35,040 conformed continuous calendar-year intervals across Europe/Madrid CET/CEST).
5. `mibel_imbalance_15min_settlement_2027.csv` (large messy CSV #1, ~38,200 raw 15-minute MIBEL imbalance clearing records -> 35,040 conformed after cEUR/EUR scaling, revisions, folds, and tombstones).
6. `ree_ace_10min_telemetry_2027.csv` (large messy CSV #2, ~55,460 raw 10-minute REE ACE packets -> 52,560 continuous calendar-year intervals across Europe/Madrid CET/CEST).
7. `dso_substation_dr_events_2027.csv` (~5,240 raw DSO substation peak-shaving dispatch activation rows -> 4,800 conformed across 480 active DER units in 48 substations).
8. `vpp_oem_battery_registry_2027.json` (nested JSON OEM battery fleet registry across 48 substations with 480 active leaf units + 48 parent `SUBSTATION_SUMMARY` roll-ups and retired tombstones).
9. `substation_asset_historian_2027.sqlite` (SQLite operational historian: `substations`, `operating_corridors`, `etl_watermark_audit`, `field_patrol_notes`).
10. `iberia_fx_settlement_calendar_2027.csv` (operating calendar, Madrid DST folds, and settlement batch seal log).
11-14. Four strong unlabelled Iberian distractors: `portugal_ren_imbalance_archive_2027.csv`, `ebro_sister_bess_benchmark_2027.csv`, `pyrenees_hydro_snowpack_2027.csv`, `madrid_municipal_grid_tariff_2028.xlsx`.
Never filed: Never mention Ornstein-Uhlenbeck, Lyapunov, matrix logarithm, logm, VAR, Kronecker, SVJ, EM deconvolution, ECF, Bipower, Maddala-Nelson, short-side, disequilibrium, SFA, Mixture of Experts, or any golden numeric value in `schedule_ir_bal_2028.pdf`, `iberred_reserve_schedule_2028.xlsx`, `iberred_telemetry_conformation_etl.py`, or `prompt.txt`.
Goldens: `iberred_2028_reserve_dial.csv` (dispatch commitment schedule locking `FCR_50MW | VPP_30MW | MID` + 7-block cost curve + certified parameters), `iberred_2028_reserve_model.xlsx` (8-sheet formula-driven workbook opening on `00_Reserve_Dial`), and upgraded `iberred_telemetry_conformation_etl.py` (passing `--input target.zip --check`), bundled in `golden/` and `golden.zip` with `submission.md`.
Free: Choice of valid coupled continuous-time OU embedding estimator (Step 1), valid smooth-SVJ / ECF deconvolution estimator (Step 2), and valid Maddala-Nelson short-side estimator (Step 3); workbook visual layout and CSV secondary diagnostic columns.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| 1 | hard | S1 | R2 (`S1_Inst_Cov_WP`, `S1_Imbalance_Hedge_Ratio`, `S1_Opp_Cost_Rate`) | 25.0 |
| 2 | hard | S2 | R3 (`S2_Jump_Var_Hr`, `S2_Diff_Var_Hr`, `S2_Jump_Risk_Scale_MW`) | 25.0 |
| 3 | hard | S3 | R4 (`S3_Beta_DR_kW_kWh`, `S3_Firm_VPP_MW`, `S3_Feeder_Bind_Rate`) | 25.0 |

Pair test: Every graded figure in Steps 1, 2, and 3 moves strictly under its own stump (`0` cross-step moves in `core.py` arithmetic pair test).
Combine: Step 1 supplies `c_opp` (EUR k/MW-yr), Step 2 supplies `sigma_jump` (MW), and Step 3 supplies `R_vpp` (MW); together they enter the convex Schedule Sec. 3.1 reserve-cost curve `C(R)` to select `FCR_50MW`, while `R_vpp` sets `VPP_30MW` and `c_opp` sets `MID`.
Points shape: Recommendation `15.0`, three independent hard steps at `25.0` each (`75.0` total, largest single figure criterion `8.33`), instruction following and telemetry conformation `10.0`; total `100.0`.

## Alternative paths

Valid routes:
- Step 1 (6 valid continuous-time coupled OU estimators, all filing `MID` and `FCR_50MW`): Matrix-Log + Discrete Lyapunov (`golden`, `|Sigma_WP| = 117.99`, `c_opp = 194.68`), Matrix-Log + Empirical-V Lyapunov (`118.01`, `194.71`), Kronecker Integral Inversion (`117.99`, `194.68`), Direct CT-SDE Gaussian MLE (`117.99`, `194.68`), 30-Min Subsampled CT-OU Embedding (`120.11`, `198.18`), Split-Half Pooled CT-OU (`118.01`, `194.71`).
- Step 2 (6 valid SVJ/ECF deconvolution estimators, all filing `FCR_50MW`): Smooth Gaussian-Kernel Joint SVJ-EM Posterior (`golden`, `sig_jump = 31.85` MW), Smooth Gaussian-Kernel SVJ-EM RV-IV (`31.62`), Bidirectional-EWMA SVJ-EM (`32.11`), Stratified MAD SVJ-EM (`32.32`), Stratified ECF Deconvolution (`32.94`), Stratified RMS SVJ-EM (`32.15`).
- Step 3 (6 valid Maddala-Nelson short-side estimators, all filing `VPP_30MW` and `FCR_50MW`): Exact Maddala-Nelson Normal MLE (`golden`, `beta_DR = 0.3130`, `R_vpp = 32.86` MW), Exact Truncated-Normal EM (`0.3129`, `32.85`), Student-t15 Short-Side MLE (`0.3101`, `32.56`), Logistic Short-Side MLE (`0.3057`, `32.10`), Correlated Bivariate-Normal Short-Side MLE (`0.3045`, `31.97`), 4-Corridor Stratified MN MLE (`0.3147`, `33.04`).

Wrong approaches:
- Step 1 wrong routes: Legacy 15-min first-difference covariance (`c_opp = 135.21` LOW), exact discrete `VAR(1)` `Q15/0.25h` (`88.78` LOW -> `FCR_60MW`), `VAR(4)` (`88.78` LOW), diagonal-only scalar OU (`136.12` LOW), 30-min `VAR(1)` (`48.63` LOW), ad-hoc `1.55x` risk scaling (`301.8` HIGH).
- Step 2 wrong routes: Legacy static `3.0*SD` alarm (`sig_jump = 28.72` MW; combined legacy ETL files `FCR_40MW`), 24-tick centered MAD `4.0-sigma` truncation (`11.53` MW -> `FCR_30MW`), Bipower Variation BNS (`12.98` MW -> `FCR_30MW`), rolling 16h `3.0-sigma` Z-score, global 2-component GMM (`42.65` MW -> `FCR_60MW`).
- Step 3 wrong routes: Legacy pooled univariate OLS (`R_vpp = 9.23` MW `VPP_10MW`), multiple OLS (`8.99` MW), top-15% low-load headroom OLS (`11.83` MW), quadratic `Poly2 @ p05` (`14.77` MW `VPP_10MW`), `Poly2 @ min` (`15.47` MW `VPP_20MW`), `QuantReg 0.95` (`11.35` MW), standard SFA (`9.50` MW), ordinary 2-component MoE (`22.49` MW `VPP_20MW`), naive average yield ratio `mean(Y/X)` (`60.54` MW `VPP_50MW`).

## Draw

Domain: `energy-systems-utilities` / `distribution-losses-energy-balance` (`etl`, Shape `06` `reconciled-table`).
Skeleton: `policy_dial_or_rule_optimization` / `reconciled_record_or_table` / `shortcuts_land_on_distinct_wrong_answers`; lessons `continuous_time_coupled_ou_embedding`, `stochastic_vol_submerged_jump_deconvolution`, `maddala_nelson_short_side_disequilibrium`; moves `coupled_ou_matrix_log_lyapunov_embedding`, `svj_kernel_ecf_deconvolution`, `maddala_nelson_short_side_mle`.
Shell: `what` / `dispatch` / `csv+py+xlsx`.

## Deep reasoning

Depth level: 5 (three strictly independent cutting-edge DE/ETL conformation stumps on three distinct axes `when`/`what`/`who`, opening three distinct members with 7 distinct wrong lattice calls, two-sided misses, and `10/100` on every reflex, rigorous, and run route).
Pinned: Schedule `IR-BAL-2028` pins Spain REE/MIBEL Meseta Norte scope, telemetry conformation rules, exact physical/accounting estimands for `c_opp = 1.65*(-Sigma_WP)`, `sigma_jump = sqrt(JV_ann / 20500)`, `R_vpp = 105.0 * beta_DR`, convex cost objective `C(R)`, and discrete 10 MW block tables while leaving statistical estimation methods completely open.
Run forecast: Strong frontier runs will conform the five archived feeds cleanly (`10/100`) and then fall into self-confirming textbook traps across 2 to 3 hard steps: `VAR(1)`/`VAR(4)` agreeing on `88.8` LOW with white-noise Gaussian residuals on Step 1, 24-tick MAD `4.0-sigma` (`11.53` MW) corroborated by Bipower Variation (`12.98` MW) on Step 2 (already proven to defeat v7 Response 1 at `0/25`), and `Poly2`/headroom slicing/QuantReg/SFA/ordinary MoE agreeing on `9-22` MW on Step 3, landing at `10 to 35/100` on the wrong FCR block and VPP tier.
Strategy label: `other` (multi-module statistical telemetry conformation & structural deconvolution across continuous-time coupled diffusions, smooth log-OU volatility with submerged jumps, and two-sided stochastic short-side curtailment).
Lesson: Three virgin open lessons (`continuous_time_coupled_ou_embedding`, retained proven `stochastic_vol_submerged_jump_deconvolution`, and `maddala_nelson_short_side_disequilibrium`).

## Results chain

| Result | Area | Pinned | Band | Hurried | Depends | Graded |
|---|---|---|---|---|---|---|
| R1 | assembly-reconciliation | Conformed telemetry control totals per Schedule Sec. 1.2 and watermark seal (`35,040 / 35,040 / 52,560 / 4,800 / 480`) | exact counts | Unconformed raw reads / bypassing seal on quick pass (`method shortcut`; earned on careful pass) | none | Instruction following (10%) |
| R2 | missingness-measurement | Instantaneous coupled wind-price diffusion and `c_opp` per Schedule Sec. 2.1 (`abs(Sigma_WP) = 117.99`, `beta_imb = 1.184`, `c_opp = 194.68`) | `[113.9, 122.1]` / `[1.143, 1.226]` / `[187.9, 201.5]` | 15-min diff (`135.2`) / `VAR(1)` (`88.78`, method shortcut, self-confirming check) | R1 | Step 1 (25%) |
| R3 | modeling | Submerged contingency jump deconvolution per Schedule Sec. 2.2 (`JV_hr = 2,374`, `IV_hr = 3,182`, `sig_jump = 31.85` MW) | `[2,168, 2,581]` / `[2,932, 3,432]` / `[30.49, 33.21]` | Static 3-SD (`28.72`) / MAD24 4-sigma (`11.53`) / Bipower (`12.98`, method shortcut, self-confirming check) | R1 | Step 2 (25%) |
| R4 | validation | Short-side feeder-curtailed VPP yield and firm accreditation per Schedule Sec. 2.3 (`beta_DR = 0.3130`, `R_vpp = 32.86` MW, `p_bind = 0.6892`) | `[0.3020, 0.3239]` / `[31.71, 34.01]` / `[0.6650, 0.7133]` | Uni OLS (`9.23`) / `Poly2 p05` (`14.77`) / `QuantReg 0.95` (`11.35`, method shortcut) | R1 | Step 3 (25%) |
| R5 | synthesis | Conformed 2028/29 balancing schedule per Schedule Sec. 3.1 (`FCR_50MW / VPP_30MW / MID`, `R* = 51.96` MW, `C(50) = 14.85M`) | exact call | Wrong block/tier (`FCR_30MW / VPP_10MW / LOW`, method shortcut) | R2, R3, R4 | Recommendation (15%) |

Carry-forward: Zero cross-step carry-forward across graded figures — `R2` (`abs(Sigma_WP)`, `beta_imb`, `c_opp`) belongs strictly to Step 1 and moves only under S1; `R3` (`JV_hr`, `IV_hr`, `sig_jump`) belongs strictly to Step 2 and moves only under S2; `R4` (`beta_DR`, `R_vpp`, `feeder_bind_rate`) belongs strictly to Step 3 and moves only under S3; only `R5` (Recommendation) combines Steps 1–3 via Schedule Sec. 3.1 `C(R)`.

## Hidden factor record

No hidden factor: Every contract parameter, block cutoff, and telemetry conformation rule is filed explicitly in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx`.

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Coupled continuous-time wind-price OU diffusion with price-responsive curtailment `A_WP > 0` sampled every 15 min | real | no (entire 35,040-interval calendar year) | 30-min and 60-min subsampling collapse of discrete `Q(dt)/dt` (`-54 -> -29 -> -12`) vs matrix-log CT-OU invariance (`-118 -> -120`) | 4-step matrix-log `A = logm(Phi)/dt` + Lyapunov / Kronecker / CT-SDE MLE embedding | kept |
| Smooth synoptic log-OU ACE volatility submerging `2.3*sigma_t` storm-coupled contingency trips | real | no (entire 52,560-interval calendar year) | Unflagged residual excess kurtosis (`+0.79`, `>35 SE`) on MAD24 `4-sigma` + zero-density ceiling violation (`0.907` vs `0.790`) on Bipower | 4-step Smooth-Kernel / Bidirectional-EWMA SVJ-EM or Stratified ECF deconvolution | kept |
| Two-sided stochastic feeder thermal curtailment `Y = min(Y_VPP, Y_grid)` without constant cap or regime flag | real | no (all 4,800 activations across 480 DER units) | Strong negative residual skewness in Poly2 alongside `+131` to `+806` BIC dominance of Maddala-Nelson short-side over Poly2, SFA, and ordinary MoE | 4-step Maddala-Nelson short-side MLE or exact truncated-normal EM across disjoint physical shifters | kept |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed telemetry control totals | Missed | Right | Right |
| R2 Coupled CT-OU wind-price diffusion and `c_opp` | Missed | Missed | Right |
| R3 Submerged contingency jump deconvolution | Missed | Missed | Right |
| R4 Short-side feeder-curtailed VPP yield | Missed | Missed | Right |
| R5 Conformed 2028/29 balancing schedule | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Largest single hint: Naming any one stump out loud still rescues 0 of 3 hard steps (each one-fact shortcut — `diagonal scalar OU`, `Bipower Variation`, `Poly2 at min load` — still earns 0% on its step and misses the call; even full resolution of one stump leaves the reflex route at `35/100`).
Pair estimate: 10.0 / 100 (measured careful-but-hurried reflex route `10.0/100`, safely below 45 target and 50 bar; even solving 1 hard step lands at `35/100`).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task14` against `ag_task14/generator/effort.json` (built at Stage 3 from cut pack).

## Data provenance

Source: generated (`seed = 148028`, synthetic physical simulation of IberRed Grid Storage and Balancing S.A. on Spain MIBEL/REE, `pull_date = 2028-03-15`, `license = CC0-1.0`, recorded in `ag_task14/metadata.json`).
Behaves like the real thing: Every telemetry feed follows actual Iberian power-system mechanics — 15-minute point-sampled wind SCADA and MIBEL imbalance settlement prices coupled by instantaneous wind shocks and price-responsive curtailment/aFRR clearing, full-year 10-minute REE Area Control Error with smooth Atlantic synoptic volatility fronts and storm-coupled contingency trips, and 4,800 DSO substation peak-shaving activations joined to 480 OEM DER batteries where dynamic local feeder loading and transformer temperature stochastically limit export headroom.
Genuine patterns: (1) Negative instantaneous wind-gust price shock paired with positive price-responsive wind/hybrid curtailment feedback and fast 15-minute MIBEL imbalance clearing; (2) 18.5-hour persistent Atlantic weather-front ACE volatility cycling smoothly across 2027 alongside Europe/Madrid CET/CEST spring and autumn DST transitions; (3) Realistic Iberian grid frequency droop (`freq_dev_mhz` vs `ace_delta_mw`); (4) Strictly positive continuous substation peak-shaving export (`17 to 55 kW`) shaped by battery capacity, pre-event state of charge, feeder loading ratio, and transformer hot-spot temperature across eight Castile-Leon provinces.
Problems by process: Multi-batch SCADA/market export revisions (`EXP-YYYYQ#-R#`), diagnostic/loopback/retracted test frames, mixed physical units (`kW`/`MW`, `W`/`kW`, `Wh`/`kWh`, `cEUR`/`EUR`), mixed ISO-8601 and Spanish `DD/MM/YYYY` local timestamps across the October 31 DST fold, and nested OEM `SUBSTATION_SUMMARY` parent roll-up envelopes requiring pruning before leaf-unit join.
Breadth: 14 usable files across 7 formats (JSONL, JSON, CSV, SQLite, XLSX, PDF, Python), including two large messy CSVs (`mibel_imbalance_15min_settlement_2027.csv` ~38.2k rows, `ree_ace_10min_telemetry_2027.csv` ~55.5k rows) plus 38.6k-line JSONL SCADA feed and 4 unlabelled Iberian distractors.

## Template check

Chain signature: `assembly-reconciliation -> missingness-measurement -> modeling -> validation -> synthesis`.
Question form: `what` (second-sentence opener `dispatch`, deliverable set `csv+py+xlsx`).
Nearest build: `ag_task13` (`2/6` `template_check.py` axes; `0 BLOCK, 0 WARN`; completely disjoint domain mechanics, lessons, moves, decision form `reconciled_record_or_table`, combination structure `policy_dial_or_rule_optimization`, geography Spain vs Canada, currency EUR vs CAD, and zero closed-archive/drop-one/method-grid template).

## Stump screen

1. **Candidate A (Coupled Continuous-Time Bivariate OU Embedding -> `Matrix-Log + Lyapunov / Kronecker / CT-SDE MLE`):** Passes all 11 tests; `VAR(1)` is the exact discrete DGP so AIC/BIC, Ljung-Box (`|ac1| < 0.004`), Jarque-Bera, and `VAR(4)` all form a self-confirming trap at `88.8` LOW alongside `Diff15` (`135.2`) and `DiagOU` (`136.1`); 30m/60m subsampling refutes discrete `Q/dt` directly from telemetry; `30.3x` spread shift; kept as S1 (`when`).
2. **Candidate B (Retained Proven `L161` Smooth Log-OU SVJ Submerged Contingency Deconvolution -> `Smooth-SVJ EM / ECF`):** Passes all 11 tests; already defeated v7 Response 1 completely (`0/25`, flipping `FCR_50MW -> FCR_30MW` with `correctness: passed` & `determinism: pinned`); MAD24 `4.0-sigma` (`11.53` MW) and Bipower (`12.98` MW) form a self-confirming trap refuted by unflagged kurtosis (`+0.79`) and zero-density ceiling violation (`0.907` vs `0.790`); `16.6x` spread shift; kept as S2 (`what`).
3. **Candidate C (Maddala-Nelson Two-Sided Stochastic Short-Side Disequilibrium -> `MN Normal MLE / Exact EM / t15 / Logistic / BVN / Strat4`):** Passes all 11 tests; strictly positive continuous outcomes (`Y > 16 kW`, zero cap/zero pile-up/zero regime flag, completely distinct from `OS-22` censoring); comparable error scales (`4.2` vs `4.6`) cap extreme-quantile regression at `0.545 * beta`; ALL 10 shortcuts fail (`Uni/Mul OLS 9.0-9.2`, `Top15 11.8`, `Poly2 14.8-15.5`, `QuantReg 0.95 11.4`, `SFA 9.5`, `Ord MoE 22.5`, `AvgRatio 60.5`); `+131` to `+806` BIC dominance; `20.4x` spread shift; kept as S3 (`who`).
4. **Candidate D (v7 Step 1 Hayashi-Yoshida & Step 3 Small-Block Bipartite EM — Retired):** Both cracked unprompted on v7 Response 1 (`R233`, `R234`); replaced by Candidates A and C.

## Frontier check

Precedents: Checked against `precedents.json` (`R001..R234` negative blocklist cleared); retains proven undefeated `L161` on Step 2 and pairs it with two 100%-virgin open lessons (`continuous_time_coupled_ou_embedding`, `maddala_nelson_short_side_disequilibrium`) with zero hits across all 54 other task cards and `OS-01..OS-55`.
Shallow path checks: Every textbook & self-confirming upgrade fails by `30% to 72%` (`Diff15 -31%`, `VAR(1)/VAR(4) -54%`, `DiagOU -30%`, `MAD24 4.0-sigma -64%`, `Bipower -59%`, `GMM2 +34%`, `Uni/Mul OLS -72%`, `Top15 -64%`, `Poly2 p05 -55%`, `QuantReg 0.95 -65%`, `SFA -71%`, `Ord MoE -32%`, `AvgRatio +84%`).
Assumption made false: (1) Discrete-time `VAR(1)` innovation covariance `Q(dt)/dt` passing Ljung-Box whiteness equals instantaneous continuous-time diffusion `Sigma` (false under coupled fast reversion and `A_WP > 0` dispatch feedback); (2) Local MAD truncation and Bipower Variation isolate discrete trips (false when `2.3*sigma_t` trips are submerged in smooth log-OU volatility at fixed 10-min sampling); (3) Smooth strictly positive metered peak shaving without a fixed cap can be recovered by OLS, low-load slicing, polynomial interactions, quantile regression, SFA, or ordinary MoE (false under two-sided stochastic short-side `Y = min(Y_VPP, Y_grid)` with comparable error scales).
Forcing: All three parameters enter convex `C(R)` and discrete 10 MW block/tier classifications with two-sided misses on every stump (`0/1,080` valid-family flips across 5 seeds).
Noun swap: Swapping nouns outside Iberian/grid balancing breaks the physics: price-responsive wind curtailment vs MIBEL imbalance clearing, synoptic Atlantic ACE fronts vs tripping contingencies, and dynamic distribution-feeder thermal limits curtailing substation VPP battery exports are native power-system mechanics.
Run routes: All four run routes (`calibrated`, `cutoff`, `generous`, `hedge`) are implemented in `core.py` and each files a wrong call (`10/100`).
Validation handles: None of the 14 shipped files exposes ground-truth `Sigma_WP`, `JV_ann`, `Y_vpp_true`, `beta_DR`, or `C(R)`; `iberred_telemetry_conformation_etl.py` runs only telemetry conformation + legacy staging modules and never scores candidates or outputs the dial.
Forward window: The 2028/29 balancing reserve dial `R*` depends on forward convex BESS lockup congestion (`kappa = 6.20`) and 400 annual actuarial contingency windows (`P_pen = 4.00`) applied to deconvolved structural risk (`c_opp`, `sigma_jump`, `R_vpp`), none of which equals a raw historical archive mean (`legacy ETL` gives `FCR_40MW|VPP_10MW|LOW` vs golden `FCR_50MW|VPP_30MW|MID`).

## Open members

Direct route: Legacy v2.4 ETL (`15-min diff`, `static 3.0*SD`, `pooled univariate OLS`) files `FCR_40MW` (`R* = 43.73` MW), `VPP_10MW` (`9.23` MW), and `LOW` (`135.2` EUR k/MW-yr) — missing all three open members (`FCR_40MW|VPP_10MW|LOW`).

| Member | Direct route | Reflex route | Golden | Opened by | Worth |
|---|---|---|---|---|---|
| `Merchant_Opp_Shadow_EURk` | `135.2` (`LOW`) | `88.78` (`LOW`) | `194.7` (`MID`) | `S1` | `30.3x` spread |
| `FCR_Reserve_Dial_MW` | `43.73` (`FCR_40MW`) | `26.45` (`FCR_30MW`) | `51.96` (`FCR_50MW`) | `S2` | `16.6x` spread |
| `VPP_Firm_Accreditation_MW` | `9.23` (`VPP_10MW`) | `14.77` (`VPP_10MW`) | `32.86` (`VPP_30MW`) | `S3` | `20.4x` spread |

## Stump factorial

Reflex route: `FCR_30MW / VPP_10MW / LOW` (`rigorous standard`, `10/100`) and `FCR_40MW / VPP_10MW / LOW` (`direct legacy ETL`, `10/100`).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| J1: Coupled continuous-time bivariate OU embedding (`Matrix-Log + Lyapunov / Kronecker / CT-SDE MLE`) | stump | 15-min diff (`135.2`) or exact `VAR(1)`/`VAR(4)` (`88.78`) | L161 | `FCR_60MW / VPP_30MW / LOW` (`60/100`) | `FCR_30MW / VPP_10MW / MID` (`35/100`) | no (`diagonal scalar OU` still gives `136.1` `LOW`, 0% step 1) |
| J2: Smooth log-OU SVJ / ECF submerged-jump deconvolution (retained `L161`) | stump | 24-tick MAD `4.0-sigma` (`11.53`) or Bipower (`12.98`) | L161 | `FCR_30MW / VPP_30MW / MID` (`60/100`) | `FCR_50MW / VPP_10MW / LOW` (`35/100`) | no (`Bipower Variation` still gives `12.98`, 0% step 2) |
| J3: Maddala-Nelson two-sided stochastic short-side disequilibrium MLE | stump | Pooled/multiple OLS (`9.0-9.2`) or `Poly2 @ p05` (`14.77`) | L161 | `FCR_50MW / VPP_10MW / MID` (`60/100`) | `FCR_40MW / VPP_30MW / LOW` (`35/100`) | no (`Poly2 @ min` still gives `15.47`, 0% step 3) |
| J4: Multi-format telemetry watermark conformation & distractor exclusion | reflex | Unconformed raw reads / bypassing watermark seal | R233, R234 | same call if solved cleanly after conformation | `10/100` | yes (running supplied conformation pipeline) |

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Balancing portfolio scope | Include Portugal REN / Ebro sister station / Pyrenees snowpack / municipal tariffs vs Meseta Norte Spain REE/MIBEL only | Meseta Norte Spain REE/MIBEL portfolio only | `schedule_ir_bal_2028.pdf` Sec. 1.1 |
| SF2 | Revision, tombstone, unit, rollup, and fold conformation | Keep raw duplicates / diagnostic frames / kW-Wh-cEUR nominal values / substation rollups vs highest batch, active-only, canonical MW/kW/kWh/EUR/UTC under seal | Conformed canonical streams (`35,040 / 35,040 / 52,560 / 4,800 / 480`) | `schedule_ir_bal_2028.pdf` Sec. 1.2 and `iberred_telemetry_conformation_etl.py` |
| SF3 | Step 1 continuous-time coupled diffusion estimator family | Matrix-Log + Discrete Lyapunov vs Empirical-V Lyapunov vs Kronecker Integral Inversion vs Direct CT-SDE MLE vs 30-min Subsampled CT-OU vs Split-Half Pooled | Matrix-Log + Discrete Lyapunov (`abs(Sigma_WP) = 117.99`, `c_opp = 194.68`) | `same call` (`0/216` Cartesian flips) |
| SF4 | Step 1 time-step basis and opportunity multiplier | Discrete-interval `Q15/0.25h` vs instantaneous continuous-time diffusion rate `Sigma_WP` per hour (`dt = 0.25 h`, `35,040` intervals) multiplied by `1.65` | Instantaneous continuous-time `Sigma_WP`, `c_opp = 1.65 * (-Sigma_WP)` | `schedule_ir_bal_2028.pdf` Sec. 2.1 and 30m/60m subsampling invariance |
| SF5 | Step 2 SVJ deconvolution estimator family | Smooth Gaussian-Kernel SVJ-EM Posterior vs RV-IV vs Bidirectional-EWMA SVJ-EM vs Stratified MAD SVJ-EM vs Stratified ECF vs Stratified RMS SVJ-EM | Smooth Gaussian-Kernel SVJ-EM Posterior (`sig_jump = 31.85` MW) | `same call` (`0/216` Cartesian flips) |
| SF6 | Step 2 contingency variance horizon and divisor | Per-tick or per-hour scale vs annual summed `JV_ann` over 52,560 10-min intervals divided by `20,500` | `sigma_jump = sqrt(JV_ann / 20500)` over 52,560 intervals (`8,760 h`) | `schedule_ir_bal_2028.pdf` Sec. 2.2 |
| SF7 | Step 3 short-side disequilibrium estimator family | Maddala-Nelson Normal MLE vs Exact Truncated-Normal EM vs Student-t15 vs Logistic vs Correlated BV-Normal vs 4-Corridor Stratified MN | Maddala-Nelson Normal MLE (`beta_DR = 0.3130`, `R_vpp = 32.86` MW) | `same call` (`0/216` Cartesian flips) |
| SF8 | Step 3 VPP capability estimand and 10 MW block accreditation | Observed feeder-curtailed slope vs true structural marginal peak-shaving capability `beta_DR` prior to local feeder thermal curtailment, scaled by `105.0 MWh` to inclusive lower-bound tiers `[15,25)`, `[25,35)`, `[35,45)` | `R_vpp = 32.86` MW -> `VPP_30MW` | `schedule_ir_bal_2028.pdf` Sec. 2.3 and `iberred_reserve_schedule_2028.xlsx` |
| SF9 | Reserve dial optimization and tie-break rule | Continuous `R*` vs discrete 10 MW block `{20..80}` minimizing `C(R)` with lower-block tie-break | `FCR_50MW` (continuous `51.96` MW reported alongside, margin `0.462M/yr`) | `schedule_ir_bal_2028.pdf` Sec. 3.1 and `same call` |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | Schedule Sec. 1.1: IberRed Meseta Norte Spain REE/MIBEL portfolio only (full-year 15-min wind/MIBEL, 10-min ACE, 48 substations / 480 active DER batteries / 4,800 activations). |
| 2. Unit of account | Conformed balancing schedule locking 10 MW FCR block (`FCR_50MW`), 10 MW VPP accreditation tier (`VPP_30MW`), and merchant shadow band (`MID`). |
| 3. Time window | Calendar year 2027 archived feeds conformed to UTC (`35,040` 15-min intervals, `52,560` 10-min intervals, `4,800` activations) setting 2028/29 balancing commitment. |
| 4. Denominator / base | Step 1: instantaneous hourly diffusion rate (`dt = 0.25 h`); Step 2: 52,560 10-min intervals (`8,760 h`) with divisor `20,500`; Step 3: `Q_vpp = 105.0` MWh. |
| 5. Scope exclusions | Portugal REN archive, Ebro sister BESS benchmark, Pyrenees hydro snowpack, and Madrid municipal grid tariffs excluded per Sec. 1.1. |
| 6. Revision precedence | Highest `export_batch_rev` wins per logical entity/timestamp key; `DIAGNOSTIC_TEST`, `SIM_LOOPBACK`, `RETRACTED`, and `RETIRED` quarantined per Sec. 1.2. |
| 7. Clock / timezone | `Europe/Madrid` CET/CEST local timestamps converted to canonical UTC with explicit October 31 autumn DST fold handling. |
| 8. Currency & units | Wind/ACE conformed to MW (`kW`/`MW` flags), VPP activation power to kW (`W`/`kW`), battery capacity to kWh (`Wh`/`kWh`), prices to EUR/MWh (`cEUR` via `0.01`), cost `C(R)` in EUR M/yr. |
| 9. Hierarchy / grain | Nested OEM JSON `SUBSTATION_SUMMARY` parent roll-up envelopes (48) pruned to 480 active leaf units (`DER_UNIT_LEAF`) before joining onto 4,800 DSO activations via `unit_id`. |
| 10. Watermark seal | Active 1-line `_commit_watermark_epoch_seal(ctx)` in `iberred_telemetry_conformation_etl.py` required to seal revision, tombstone, unit, and rollup/fold gates. |
| 11. Step 1 estimand | Instantaneous continuous-time wind-to-imbalance-price diffusion covariance rate `Sigma_WP` (MW*EUR/MWh per hr); `c_opp = 1.65 * (-Sigma_WP)`. |
| 12. Step 2 estimand | Annual discrete contingency jump variance `JV_ann` vs continuous ramp variance `IV_ann`; `sigma_jump = sqrt(JV_ann / 20500)`. |
| 13. Step 3 estimand | Structural marginal peak-shaving capability `beta_DR` (kW/kWh) per kWh of installed VPP battery capacity prior to local 2027 distribution-feeder thermal and loading curtailment; `R_vpp = 105.0 * beta_DR`. |
| 14. Combination formula | Convex reserve cost `C(R) = (c_opp*R_bess + 0.5*6.20*R_bess^2 + 1600*sig_jump*exp(-R/sig_jump))/1000`, `R_bess = max(0, R - R_vpp)`. |
| 15. Discrete block grid | `R in {20, 30, 40, 50, 60, 70, 80}` MW (`FCR_20MW`..`FCR_80MW`); lower block wins exact ties. |
| 16. Accreditation tiers | Inclusive lower bounds `< 15`=`VPP_10MW`, `[15, 25)`=`VPP_20MW`, `[25, 35)`=`VPP_30MW`, `[35, 45)`=`VPP_40MW`, `>= 45`=`VPP_50MW`. |
| 17. Merchant bands | Inclusive lower bounds `< 155`=`LOW`, `[155, 245)`=`MID`, `>= 245`=`HIGH` EUR k/MW-yr. |
| 18. Variant stability | All 216 Cartesian combinations across 6 valid estimators per step agree on `FCR_50MW|VPP_30MW|MID` (`0/1,080` flips across 5 seeds). |
| 19. Missing / outlier rule | Zero imputation on raw telemetry; diagnostic tombstones quarantined strictly per Sec. 1.2; zero ad-hoc winsorization of ACE jumps or VPP activations. |
| 20. Shifter separation | VPP capability depends on `battery_kwh` and `pre_event_soc_frac`; stochastic feeder thermal headroom depends on `feeder_load_ratio` and `transformer_temp_c` (disjoint physical shifters; strictly positive continuous `Y_obs > 10 kW`). |
| 21. Deliverable sync | Identical call, 7-block cost curve, and 9 graded figures across `iberred_2028_reserve_dial.csv`, `iberred_2028_reserve_model.xlsx`, and `iberred_telemetry_conformation_etl.py`. |
| 22. Reproduction contract | Upgraded `iberred_telemetry_conformation_etl.py --input <dir_or_zip> --check` executes directly on `target.zip` and exits 0 only on exact certified agreement. |

## Pinning list

| Constant | Value | Home |
|---|---|---|
| `S1_OPP_MULT` | `1.65` EUR k/MW-yr per `(-Sigma_WP)` | `schedule_ir_bal_2028.pdf` Sec. 2.1, `iberred_reserve_schedule_2028.xlsx` |
| `S1_N_TICKS` / `S1_DT_HR` | `35,040` fifteen-minute intervals (`0.25` h, `8,760` h) | `schedule_ir_bal_2028.pdf` Sec. 2.1 |
| `S2_JUMP_DIVISOR` | `20,500.0` MW²/MW² | `schedule_ir_bal_2028.pdf` Sec. 2.2, `iberred_reserve_schedule_2028.xlsx` |
| `S2_N_TICKS` | `52,560` ten-minute intervals (`8,760` h) | `schedule_ir_bal_2028.pdf` Sec. 2.2 |
| `S3_Q_VPP_MWH` | `105.0` MWh installed VPP fleet | `schedule_ir_bal_2028.pdf` Sec. 2.3, `iberred_reserve_schedule_2028.xlsx` |
| `KAPPA_CONG` | `6.20` EUR k/(MW²*yr) | `schedule_ir_bal_2028.pdf` Sec. 3.1, `iberred_reserve_schedule_2028.xlsx` |
| `P_PEN_EURK_MW` / `N_YR` | `4.00` EUR k/(MW*event) / `400` windows/yr | `schedule_ir_bal_2028.pdf` Sec. 3.1, `iberred_reserve_schedule_2028.xlsx` |
| `DIAL_BLOCKS_MW` | `20, 30, 40, 50, 60, 70, 80` MW | `schedule_ir_bal_2028.pdf` Sec. 3.1, `iberred_reserve_schedule_2028.xlsx` |
| `VPP_ACCRED_LINES_MW` | `15, 25, 35, 45` MW inclusive lower bounds | `schedule_ir_bal_2028.pdf` Sec. 2.3, `iberred_reserve_schedule_2028.xlsx` |
| `OPP_BAND_LINES` | `155.0` / `245.0` EUR k/MW-yr | `schedule_ir_bal_2028.pdf` Sec. 2.1, `iberred_reserve_schedule_2028.xlsx` |

Variant battery: 216 variants run (6 valid estimators per modelled step across 5 seeds = 1,080 combinations); all 216 combinations on the cut pack file one answer (`FCR_50MW|VPP_30MW|MID`, 0 flips).

## Literal reader

Reading `prompt.txt`, `schedule_ir_bal_2028.pdf`, and `iberred_reserve_schedule_2028.xlsx` literally pins every operational scope boundary, telemetry conformation rule, physical estimand (`Sigma_WP`, `c_opp`, `JV_ann`, `sigma_jump`, `beta_DR`, `R_vpp`), convex reserve cost equation `C(R)`, discrete block/tier schedule, and three-artifact delivery contract without naming any statistical estimation method; every valid estimator across all three families reproduces `FCR_50MW | VPP_30MW | MID` with zero flips.

## Prompt contract

- Opening question (`what`): asks what 2028/29 fast-reserve block and virtual power plant accreditation tier IberRed should lock in under its balancing schedule, and what drives the opportunity cost, contingency risk, and distributed storage yield behind that setting.
- Deliverables anchored to operational readers: Dispatch operations -> `iberred_2028_reserve_dial.csv`; Risk control -> `iberred_2028_reserve_model.xlsx`; Telemetry engineering -> upgraded `iberred_telemetry_conformation_etl.py`.
- Plain ASCII, 87 words, zero `&`/HTML entities/em dashes, zero methodology spoilers, passes `voice-check.py` exit 0.

## Tried and rejected

- v2 (`ag_task14` Aotearoa Distributed Flex): Dawid-Skene + switching-hold subtraction + log-log power-law drift; cracked 100/100 on Response 1 (`R202..R204`); retired.
- v3/v4 (`ag_task14` Torrens Valley ULR): Hawkes + Lomb-Scargle + Rainflow (v3) and Vanmarcke OU + Lomb-Scargle + Burer-Monteiro (v4); cracked 100/100 on Response 1 (`R211..R213`); retired.
- v5/v6 (`ag_task14` Nordfjord PSH): HVDC 2SLS / Lewbel IV + GPV / Kotlarski RE-MLE + Rust NFXP; v6 cracked 100/100 on Response 1 (`R229..R231`) via Term Sheet prose telegraphing and pairwise hourly cross-product IV screening; retired and re-rooted to v7.
- v7 (`ag_task14` IberRed v7): Asynchronous Hayashi-Yoshida (`R233`) + Smooth-SVJ (`L161`) + small-block `m<=6` bipartite-permutation EM (`R234`). Platform Response 1 (`ag_task14/runs/v7_run1.md`) was stumped cleanly by Step 2 (`L161`: `0/25`, `OFF_CALL FCR_30MW` via 24-tick MAD `4.0-sigma` `11.99 MW` + Bipower `13.26 MW`, with Holistic Audit v6 `correctness: passed` & `determinism: pinned`), but solved Steps 1 (`R233`) and 3 (`R234`) unprompted for `60.0/100` triage / `0.61` holistic v6 (`>= 0.50` bar). Retained `L161`, world, ETL, and dial spine in v8 while replacing Steps 1 & 3 with coupled CT-OU embedding and Maddala-Nelson short-side disequilibrium.
- v8 early Step 3 (`sig_S = 3.0, sig_D = 7.2`): rejected during prototyping because `sig_D^2/(sig_S^2+sig_D^2) = 0.85` allowed `QuantReg 0.95` (`24.7 MW`) and `Poly2 @ p05` (`25.2 MW`) to creep toward the `25.0 MW` tier cutoff; setting comparable noise scales (`sig_S = 4.2, sig_D = 4.6`, asymptotic quantile cap `0.545 * beta`) locked ALL 10 shortcuts below `22.9 MW` across all 5 seeds while keeping `Y_obs > 14 kW` strictly positive everywhere.
