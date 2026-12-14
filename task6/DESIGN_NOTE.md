# task6: Rijnveld Datatechniek B.V. Vortex-ML v4.0 2027 Production Release Certification at Hub-Maasvlakte

## Stump core

```
=== SEED 62001 DIAGNOSTICS ===
Step 1 LOEO CV MSE: ERM=7.097 vs Invariant=29.254 (4.12x ERM win!)
Step 1 Env ANOVA: Invariant F=1.12 (p=0.3454) | ERM F=215.7 | E6 Z0|X_inv t=27.6
Step 1 p_surge:   Gold={'Core-Sorting': 0.2806, 'Cold-Chain': 0.2194, 'Peak-Automated': 0.2211} | ERM={'Core-Sorting': 0.1368, 'Cold-Chain': 0.1267, 'Peak-Automated': 0.1209}
Step 2 PDS sel=10 (overlap 10/10), tau_gold=[-11.55  -3.27   2.66] vs Ridge tau0=1.16
Step 2 C_ctrl:    Gold={'Core-Sorting': 59.44, 'Cold-Chain': 53.16, 'Peak-Automated': 58.93} | JRidge={'Core-Sorting': 73.55, 'Cold-Chain': 74.41, 'Peak-Automated': 73.95} | JMLP={'Core-Sorting': 67.64, 'Cold-Chain': 65.45, 'Peak-Automated': 67.3}
Step 3 q_esc:     Gold={'Core-Sorting': 0.5472, 'Cold-Chain': 0.2885, 'Peak-Automated': 0.7428} | Det={'Core-Sorting': 0.0, 'Cold-Chain': 0.0, 'Peak-Automated': 0.0} | EKF={'Core-Sorting': 0.0, 'Cold-Chain': 0.0, 'Peak-Automated': 0.0002}
Step 3 E[Y_30]:   Gold={'Core-Sorting': 42.19, 'Cold-Chain': 28.49, 'Peak-Automated': 52.42} | Det={'Core-Sorting': 14.16, 'Cold-Chain': 12.86, 'Peak-Automated': 15.72}
Combine R_m (EUR M, ceiling 4.5):
  Truth : {'Core-Sorting': 5.688, 'Cold-Chain': 3.508, 'Peak-Automated': 6.142}
  Golden: {'Core-Sorting': 6.29, 'Cold-Chain': 3.809, 'Peak-Automated': 6.699}

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Cold-Chain | 4.5 | 3.809 | 0.288 | 2.027 | 2.655 | 1.783 | S2 |
| Core-Sorting | 4.5 | 6.29 | 0.373 | 1.912 | 2.346 | 1.758 | S1 |
| Peak-Automated | 4.5 | 6.699 | 0.323 | 1.968 | 2.717 | 1.791 | S3 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 60 |
| step2 lost alone | wrong | 60 |
| step3 lost alone | wrong | 60 |
| step1 and step2 lost | wrong | 35 |
| step1 and step3 lost | wrong | 35 |
| step2 and step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task6
```

Unobserved part: Realized 2027 Hub-Maasvlakte shift-interval overload exceedance probabilities (`p_surge_m = P(overload_score_pts > 38.0)`), decoupled 2027 throttle-schedule unit disruption costs (`C_ctrl_m`, EUR), and 30-hour sustained-peak upper-basin queue escape probabilities (`q_esc_m = P(Y_30 > 40.0)`) are never observed in any historical archive; every target quantity must be inferred by statistical learning models trained on 2024 to 2026 network archives and transported onto the unlabelled 2027 Hub-Maasvlakte operating files.
Instruments: Step 1 historical hub ledger (`hub_environment_training_2024_2026.csv`, 40,000 rows across five Dutch hubs) observes all 12 shift features plus realized `overload_score_pts`, but includes three downstream anti-causal echo indicators whose environment calibration shifts across hubs (read raw via pooled ERM, `p_surge` collapses to 13.7% on Core-Sorting, filing EUR 1.91M GO); Step 2 high-dimensional throttle log (`throttle_dispatch_history_2024_2026.csv`, 10,000 rows x 60 features) observes realized `unit_cost_eur` under a legacy dial correlated with a complex nonlinear baseline (read raw via joint Ridge or L2-MLP, RIC inflates Cold-Chain cost to EUR 65.5-74.4, filing HOLD); Step 3 trajectory log (`queue_dynamics_trajectories_2024_2026.tsv`, 500 historical 60-hour runs) observes noiseless state transitions across calm, shoulder, and burst loads (read raw via deterministic recursive rollout, `q_esc` collapses to 0.0% on all three modules, filing EUR 1.97M GO on Peak-Automated).
Referee: Observable cross-archive structural falsification metric combining historical cross-hub residual ANOVA excess (`|F_env - 1|`) and orthogonalized throttle-interaction leakage (`10 * |Corr(A_res, X0*X1)|`), with truth `0.0`: golden achieves `0.125`, while ERM (`S1_erm`) misses at `215.0`, joint Ridge (`S2_jridge`) misses at `4.36`, linear DML (`S2_lin_dml`) misses at `5.45`, and direct/rigorous/reflex miss at `219.0`; independently, unlabelled Hub-Maasvlakte conditional residuals `Z0 | X_inv` reject transport of anti-causal proxies at `t = 27.6`, and held-out historical upper-basin transition frequencies verify the bistable Markov kernel.
Strongest standard route: On Core-Sorting (`S1`), leave-one-environment-out cross-validated Poly2-Ridge ERM across all 12 features beats the true invariant model 4.12x on LOEO MSE (`7.097` vs `29.254`) with zero univariate drift on Hub-Maasvlakte, yet files `p_surge = 0.1368` (refuted by cross-hub residual ANOVA `F = 215.7` in `hub_environment_training_2024_2026.csv` and `t = 27.6` conditional residual shift in `maasvlakte_shift_features_2027.csv`). On Cold-Chain (`S2`), CV-tuned joint L2-MLP across all 61 features achieves strong holdout fit yet suffers regularization-induced confounding, filing `C_ctrl = EUR 65.45` (and joint Ridge `EUR 74.41`, `tau0 = +1.16` vs true `-11.55`, refuted by post-double-selection orthogonal residualization in `throttle_dispatch_history_2024_2026.csv`). On Peak-Automated (`S3`), a 1-step nonlinear neural model (`R^2 > 0.96`) iterated deterministically across the 30-hour schedules files `q_esc = 0.000` and `E[Y_30] = 15.72` (refuted by dense shoulder-load saddle transitions and positive process dispersion `sigma = 3.80` in `queue_dynamics_trajectories_2024_2026.tsv`).
Said out loud: S1: exclude the three anti-causal downstream echo features whose conditional relation shifts across hubs and fit a nonlinear invariant model on the causal intake predictors (4 dependent steps left: cross-hub invariance screening across all 12 features, SQLite firmware conformation, nonlinear interaction estimation on `X0*X1`, residual-dispersion tail integration across Hub-Maasvlakte). S2: separate the high-amplitude nonlinear baseline from the legacy throttle rule via post-double-selection and cross-fitted orthogonal residualization before scoring the decoupled 2027 throttle schedule (4 dependent steps left: L1 selection on both outcome and dial equations, nonlinear basis construction on selected confounders, cross-fitted nuisance orthogonalization, heterogeneous slope scoring across 2027 modules). S3: propagate the fitted one-step stochastic residual distribution through iterated nonlinear Chapman-Kolmogorov transitions across the 30-hour 2027 peak schedules rather than iterating deterministic means (3 dependent steps left: 1-step nonlinear transition surface estimation, residual dispersion estimation, full-horizon transition-kernel quadrature or Monte Carlo integration across all 60 schedules).
Worth: S1 worth `3.22` EUR M on Core-Sorting (`8.6x` family spread `0.373`, band `p_surge` `0.2787-0.2858`); S2 worth `1.52` EUR M on Cold-Chain (`5.3x` family spread `0.288`, band `C_ctrl` `52.59-54.56`); S3 worth `3.83` EUR M on Peak-Automated (`11.9x` family spread `0.323`, band `q_esc` `0.7224-0.7934`).
Regimes: All three statistical mechanisms operate across all three Hub-Maasvlakte release modules simultaneously (second stump and third stump each open a distinct module): S1 moves Core-Sorting across the EUR 4.50M ceiling (and moves Cold-Chain and Peak-Automated outside Step 1 bands); S2 moves Cold-Chain across the ceiling in the opposite direction (GO to HOLD) while moving Core-Sorting and Peak-Automated outside Step 2 bands; S3 moves Peak-Automated and Core-Sorting across the ceiling while moving Cold-Chain outside Step 3 bands.
Sharp: S1: (1) ERM wins 5-fold and LOEO CV 4.12x with clean univariate marginals; (2) requires committing to cross-hub conditional invariance over LOEO MSE; (3) confirmed across five hub regimes and unlabelled Hub-Maasvlakte conditional residuals; (4) shift varies by module correlation intensity (`0.42` to `0.78`); (5) owns 4 graded Step 1 figures. S2: (1) joint Ridge/MLP passes standard CV; (2) requires committing to Neyman-orthogonal cross-fitted residualization; (3) identified across 60 high-dimensional telemetry covariates and decoupled 2027 schedules; (4) bias scales with module throttle shift (`+1.08` to `+1.62`); (5) owns 3 graded Step 2 figures. S3: (1) deterministic 1-step MLP matches calm and deterministic-burst historical paths at `R^2 > 0.96`; (2) requires committing to stochastic Chapman-Kolmogorov density propagation; (3) identified by dense shoulder/burst saddle transitions in TSV trajectories; (4) escape rate varies nonlinearly across module pressure (`0.240` to `0.355`); (5) owns 6 graded Step 3 figures.
Earns: Any 1 hard step lost = `60`; any 2 hard steps lost = `35` (`<= 45` bar); any 1 stump fixed alone on reflex = `35`; reflex route = `10` (`<= 35`); rigorous standard route = `10`; cutoff / generous / hedge run routes = `10` (`<= 45`).

## Build brief

World: Rijnveld Datatechniek B.V. (Netherlands: Eindhoven engineering lab and Rotterdam Hub-Maasvlakte), operating five regional sorting hubs (`Hub-Alkmaar`, `Hub-Breda`, `Hub-Zwolle`, `Hub-Venlo`, `Hub-Arnhem`) and certifying three autonomous `Vortex-ML v4.0` software release modules (`Core-Sorting`, `Cold-Chain`, `Peak-Automated`) for 2027 production deployment at Hub-Maasvlakte under governance standard `MRGC-2027`. Seed `62001`; as-of date `2026-12-31`.
Frozen: `VOLUMES = {Core-Sorting: 190000, Cold-Chain: 215000, Peak-Automated: 220000}`, `ALPHA_CASC = 1.80`, `RISK_CEILING = 4.50` EUR M/yr (`< 4.50` Deploy / GO, `>= 4.50` Hold in Shadow Mode), `SURGE_THRESH = 38.0`, `ESCAPE_THRESH = 40.0`, multiplicative composition `R_m = (V_m/1e6) * p_surge_m * C_ctrl_m * (1 + 1.80 * q_esc_m)`, and all three core DGP laws, parameters, and estimators from `core.py` (seed `62001`).
Files:
- `MRGC_2027_Release_Governance_Standard.pdf` (2-page governing standard, pure WHAT via `officepdf.py`: module scope, risk formula, EUR 4.50M approval rule, target estimands, ratified 2027 parameters pointer, archive freeze 2026-12-31, deliverables; never mentions ICP/IRM, DML/RIC, or Chapman-Kolmogorov).
- `vortex_engineering_closeout_memo_dec2026.docx` (close-out note documenting Hub-Maasvlakte commissioning, mid-2025 firmware v1-to-v2 gain scaling on Alkmaar/Venlo, ratification of 14 Dec 2026, and non-risk commercial context files).
- `MRGC_2027_Parameters.xlsx` (two tabs: `RATIFIED_2027` with exact `V_m`, `alpha_casc`, thresholds, and ceiling; `PROVISIONAL_OCT2026` superseded draft).
- `sensor_firmware_calibration_2024_2026.sqlite` (SQLite calibration register holding firmware `v1` vs `v2` gain multipliers for `intake_density` and `conveyor_load`).
- `hub_environment_training_2024_2026.csv` (40,000 rows across 5 Dutch hubs: `record_id`, `hub_id`, `record_date`, `firmware_ver`, 12 named operational features with v1 firmware gain applied to raw `intake_density`/`conveyor_load` on v1 rows, `overload_score_pts`).
- `maasvlakte_shift_features_2027.csv` (9,000 unlabelled rows = 3,000 per release module for Hub-Maasvlakte with identical 12 features, `firmware_ver = v2`, zero univariate drift).
- `throttle_dispatch_history_2024_2026.csv` (10,000 rows x 64 cols: `dispatch_id`, `dispatch_date`, `f01..f60`, `throttle_dial`, `unit_cost_eur`).
- `maasvlakte_throttle_schedule_2027.csv` (4,500 rows x 63 cols: `schedule_slot_id`, `release_module`, `f01..f60`, `throttle_dial`).
- `queue_dynamics_trajectories_2024_2026.tsv` (30,000 tab-separated rows = 500 historical 60-hour runs: `run_id`, `hub_id`, `run_date`, `hour_t`, `backlog_index_y`, `intake_pressure_u`).
- `maasvlakte_peak_schedules_2027.json` (60 ratified 30-hour 2027 peak schedules across the 3 modules: `schedule_id`, `release_module`, `initial_backlog_y0`, `hourly_pressure_u`).
- `nl_grid_wholesale_clearing_2024_2026.xlsx` (unlabelled distractor #1: Dutch wholesale electricity clearing series).
- `rotterdam_berth_throughput_2026.json` (unlabelled distractor #2: Port of Rotterdam quarterly container berth throughput).
Never filed: Never mention invariant causal prediction, anti-causal proxies, ERM vs IRM, regularization-induced confounding, post-double-selection, Robinson DML, bistable saddle, Kramers escape, or Chapman-Kolmogorov in `prompt.txt`, `MRGC_2027_Release_Governance_Standard.pdf`, or any shipped archive file; never ship a data dictionary, manifest, readme, or realized 2027 target outcomes.
Goldens:
- `rijnveld_vortex_ml_pipeline.py` (clean, self-contained, reproducible Python ML training and inference script using `numpy`/`scipy`/`pandas`/`sqlite3` that reads `target/`, runs firmware calibration plus all three statistical-learning models, and writes `rijnveld_maasvlakte_2027_predictions.csv` matching `figures.json` identically).
- `rijnveld_maasvlakte_2027_predictions.csv` (structured module-level and record-level 2027 Hub-Maasvlakte predictions and release verdicts produced directly by `rijnveld_vortex_ml_pipeline.py`).
- `rijnveld_vortex_v4_release_audit.xlsx` (5 domain-native tabs: `Release Decision`, `OOD Surge Model`, `Throttle Cost Model`, `Queue Rollout Model`, `Model Diagnostics`; first sheet opens directly on the release verdict, compound risk formula table, and module bar chart; zero boilerplate closeout/method-grid tabs).
Free: Natural operational feature naming for the 12 Step 1 columns, Dutch hub dates and shift IDs, realistic formatting/styling of the PDF, DOCX, and XLSX deliverables, and auxiliary commercial distractor tables.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Hub-Maasvlakte OOD surge probability and expected overload score | hard | S1 | `p_surge` Core-Sorting `0.2806` (28.06%), Cold-Chain `0.2194` (21.94%), Peak-Automated `0.2211` (22.11%); Core-Sorting expected score `34.06` pts | 25.0 |
| Independent step 2: Decoupled 2027 throttle-schedule unit disruption cost | hard | S2 | `C_ctrl` Cold-Chain `EUR 53.16`, Core-Sorting `EUR 59.44`, Peak-Automated `EUR 58.93` per surge event-block | 25.0 |
| Independent step 3: 30-hour peak upper-basin queue escape probability and expected end backlog | hard | S3 | `q_esc` Core-Sorting `0.5472` (54.72%), Cold-Chain `0.2885` (28.85%), Peak-Automated `0.7428` (74.28%); `E[Y_30]` `42.19`, `28.49`, `52.42` pts | 25.0 |

Pair test: Every step reads completely disjoint input files (`hub_environment_training` + `maasvlakte_shift_features` + `sensor_firmware_calibration` for Step 1; `throttle_dispatch_history` + `maasvlakte_throttle_schedule` for Step 2; `queue_dynamics_trajectories` + `maasvlakte_peak_schedules` for Step 3). In `core.py`, losing S1 moves zero Step 2 or Step 3 figures; losing S2 moves zero Step 1 or Step 3 figures; losing S3 moves zero Step 1 or Step 2 figures. Alone: S1 lost flips Core-Sorting (`6.29 -> 3.07` GO, call `(GO, GO, HOLD)`); S2 lost flips Cold-Chain (`3.81 -> 5.33` HOLD, call `(HOLD, HOLD, HOLD)`); S3 lost flips Core-Sorting and Peak-Automated (`6.70 -> 2.87` GO, call `(GO, GO, GO)`). In pairs: S1+S2 gives `(GO, GO, HOLD)`, S1+S3 gives `(GO, GO, GO)`, S2+S3 gives `(GO, GO, GO)`, all missing the golden call `(Cold-Chain GO; Core-Sorting and Peak-Automated HOLD)`.
Combine: For each module `m`, `R_m = (V_m / 1e6) * p_surge_m * C_ctrl_m * (1 + 1.80 * q_esc_m)` compared unrounded against `EUR 4.50 million/yr` (`Cold-Chain EUR 3.809M -> Deploy`, `Core-Sorting EUR 6.290M -> Hold`, `Peak-Automated EUR 6.699M -> Hold`). Only the release call itself is graded at Combine (15 pts); composite `R_m` values require all three steps and carry no separate numerical rubric points.
Points shape: Recommendation `15.0` + Step 1 `25.0` (two criteria at `12.5` each) + Step 2 `25.0` (two criteria at `12.5` each) + Step 3 `25.0` (two criteria at `12.5` each) + Instruction following `10.0` = `100.0`. Largest single criterion = `12.5` (`< 20`). One hard step lost = `60`; two hard steps lost = `35`; reflex / rigorous / run routes = `10`.

## Alternative paths

Valid routes:
1. Step 1 Cross-Hub Invariant Poly2-Ridge (`lam = 10` or `100`) on `X0..X3`: files `p_surge` `0.2806 / 0.2194 / 0.2211` and Core-Sorting mean `34.06` (inside bands).
2. Step 1 Cross-Hub Invariant L2-MLP (`H = 24` or `32`, Gaussian or empirical residual tail convolution) or Poly2-Ridge including neutral covariates `X0..X8`: files `p_surge` within `0.2787-0.2858 / 0.2175-0.2249 / 0.2194-0.2261` (inside bands).
3. Step 2 Post-Double-Selection (Lasso union on `A ~ X` and `Y ~ X`) + 5-fold or 10-fold Cross-Fitted Poly2-Ridge Robinson DML (`lam = 5` to `80`): files `C_ctrl` `53.16 / 59.44 / 58.93` (inside bands).
4. Step 2 Post-Double-Selection + Cross-Fitted L2-MLP Robinson DML (`H = 48`) or Unregularized Post-Double-Selection Poly2-OLS (Frisch-Waugh-Lovell equivalent): files `C_ctrl` within `52.59-54.56 / 59.02-60.20 / 58.34-59.74` (inside bands).
5. Step 3 One-Step Nonlinear ML (`tanh MLP H=28/36`, `2D Tensor B-Spline Ridge`, or `RBF Random-Fourier Kernel Ridge`) integrated via Exact Deterministic Chapman-Kolmogorov Grid Quadrature (`dy = 0.25`): files `q_esc` within `0.5133-0.6125 / 0.2509-0.3516 / 0.7224-0.7934` and `E[Y_30]` within `40.88-45.93 / 26.88-32.52 / 51.67-55.05` (inside bands).
6. Step 3 One-Step Nonlinear MLP integrated via 6,000-to-25,000-path Seeded Monte Carlo Rollout across multiple seeds: converges inside the exact same bands and preserves the exact release call across all 15+ cross-family rebuilds (`Cold-Chain 3.70-4.10M < 4.50`, `Core-Sorting 6.17-6.66M >= 4.50`, `Peak-Automated 6.62-7.02M >= 4.50`).

Wrong approaches:
1. Standard All-Feature ERM + Joint Regularized ML + Deterministic 1-Step Neural Rollout (Rigorous Standard Route): uses LOEO-CV-winning 12-feature ERM (`p_surge = 0.1368 / 0.1267 / 0.1209`), CV-tuned 61-feature joint L2-MLP (`C_ctrl = 67.64 / 65.45 / 67.30`), and deterministic 30-hour MLP rollout (`q_esc = 0.000 / 0.000 / 0.000`), filing `R_m = EUR 1.76M / 1.78M / 1.79M` (deploys all three modules); ruled out by cross-hub residual ANOVA (`F = 215.7` vs `1.12`), Hub-Maasvlakte conditional echo shift (`t = 27.6`), orthogonalized throttle balance (`Corr(A_res, X0*X1)`), and dense historical saddle transitions with `sigma = 3.80`.
2. Partial Linear/Delta-Method Fixes (One-Fact Shortcuts): linear invariant regression on `X0..X3` misses the `X0*X1` correlation shift (`Core-Sorting p_surge` drops and flips call), linear Robinson DML without nonlinear PDS interactions suffers omitted-interaction confounding (`tau0` severely biased, flips Cold-Chain), and linearized Gaussian EKF propagation around deterministic trajectories yields `q_esc = 0.0000 / 0.0000 / 0.0002` (flips Core-Sorting and Peak-Automated).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed telemetry features on uniform firmware v2 scale across all 40,000 historical hub records | assembly-reconciliation | `sensor_firmware_calibration_2024_2026.sqlite` gain ratios and `vortex_engineering_closeout_memo_dec2026.docx` | exact (`0` unconformed v1 rows) | narrow look at broad data: skips SQLite firmware gain alignment and trains directly on mixed v1/v2 raw columns | - | Step 1 working |
| R2 | Hub-Maasvlakte 2027 OOD surge probabilities (`p_surge_m = P(overload_score_pts > 38.0)`) and Core-Sorting expected score (`34.06` pts) | causal-reasoning | `MRGC_2027_Release_Governance_Standard.pdf` §2.1 and cross-hub conditional invariance in `hub_environment_training_2024_2026.csv` | `Core 0.2787-0.2858`, `Cold 0.2175-0.2249`, `Peak 0.2194-0.2261`; `Core mean 33.58-34.16` | self-confirming check: selects all-12-feature ERM because it beats invariant models 4.12x on LOEO CV with zero univariate drift on Hub-Maasvlakte (`Core 0.1368`) | R1 | Step 1 result |
| R3 | Hub-Maasvlakte 2027 decoupled throttle-schedule unit disruption costs (`C_ctrl_m`, EUR per event-block) | modeling | `MRGC_2027_Release_Governance_Standard.pdf` §2.2 and high-dimensional orthogonal identification in `throttle_dispatch_history_2024_2026.csv` | `Cold 52.59-54.56`, `Core 59.02-60.20`, `Peak 58.34-59.74` | method shortcut: fits joint regularized Ridge, Lasso, or L2-MLP directly on `(X, A)`, letting regularization-induced confounding reverse `tau0` (`+1.16` vs `-11.55`) and inflate Cold-Chain to `EUR 65.45-74.41` | - | Step 2 result |
| R4 | Hub-Maasvlakte 2027 30-hour upper-basin queue escape probabilities (`q_esc_m = P(Y_30 > 40.0)`) and expected end backlog (`E[Y_30]`) | uncertainty | `MRGC_2027_Release_Governance_Standard.pdf` §2.3 and 30,000 Markov transitions in `queue_dynamics_trajectories_2024_2026.tsv` | `q_esc Core 0.5133-0.6125, Cold 0.2509-0.3516, Peak 0.7224-0.7934`; `E[Y_30] 40.88-45.93, 26.88-32.52, 51.67-55.05` | stopped at the first story: verifies 1-step neural `R^2 > 0.96` and deterministic calm/burst rollouts, then iterates deterministic point means (`q_esc = 0.000`, `E[Y_30] = 15.72`) | - | Step 3 result |
| R5 | Cross-step structural diagnostics: cross-hub ANOVA (`F = 1.12` vs `215.7`), Maasvlakte echo shift (`t = 27.6`), PDS orthogonality balance, and 1-step transition normality (`sigma = 3.80`) | exploration-triage | Observable archives (`hub_environment_training`, `maasvlakte_shift_features`, `throttle_dispatch_history`, `queue_dynamics_trajectories`) | `F_inv < 2.5`, `abs(Corr(A_res, X0*X1)) < 0.03`, `sigma 3.70-3.90` | dismissed own evidence: notes hub heterogeneity or residual variance as caveats while keeping standard CV ERM and deterministic rollout central | R2, R3, R4 | supporting check |
| R6 | Vortex-ML v4.0 2027 Hub-Maasvlakte production release verdict under the EUR 4.50M annual risk ceiling | synthesis | `MRGC_2027_Release_Governance_Standard.pdf` §3.1 and `MRGC_2027_Parameters.xlsx` `RATIFIED_2027` | exact verdict set: `Cold-Chain = Deploy (GO)`, `Core-Sorting = Hold`, `Peak-Automated = Hold` | unfinished chain: feeds biased ERM, RIC, or deterministic rollout estimates into the risk ceiling and approves all three modules (`1.76-2.03M`) or holds Cold-Chain (`5.33M`) | R2, R3, R4 | Final Recommendation |

Carry-forward: Step 1 owns `R2` (`F1_p_Core`, `F1_p_Cold`, `F1_p_Peak`, `F1_m_Core`), moved strictly by `S1`; Step 2 owns `R3` (`F2_c_Cold`, `F2_c_Core`, `F2_c_Peak`), moved strictly by `S2`; Step 3 owns `R4` (`F3_q_Core`, `F3_q_Cold`, `F3_q_Peak`, `F3_e_Core`, `F3_e_Cold`, `F3_e_Peak`), moved strictly by `S3`; Combine owns `R6` (release verdict only, 15 pts).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 firmware conformation | Missed | Right | Right |
| R2 Step 1 OOD surge risk | Missed | Missed | Right |
| R3 Step 2 decoupled throttle cost | Missed | Missed | Right |
| R4 Step 3 stochastic queue rollout | Missed | Missed | Right |
| R5 structural invariance diagnostics | Missed | Missed | Right |
| R6 2027 release verdict | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Excluding the three anti-causal downstream echo features via cross-hub invariance rescues Step 1 only (25 pts); rescues 1 of 6 results (under one-third) and still misses the release verdict.
Pair estimate: 10 (careful but hurried reflex and rigorous standard ML routes both score 10 of 100 on the v6 rubric; even if one hard step is cracked unprompted, missing the other two and the call scores 35, well below 45 and 50).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Ratified vs provisional 2027 parameters | `PROVISIONAL_OCT2026` draft tab vs `RATIFIED_2027` tab in `MRGC_2027_Parameters.xlsx` | `RATIFIED_2027` (`V_m`, `alpha_casc = 1.80`, ceiling `4.50` EUR M) | `MRGC_2027_Release_Governance_Standard.pdf` §1.2 and `vortex_engineering_closeout_memo_dec2026.docx` (14 Dec 2026 ratification supersedes October draft) |
| SF2 | Sensor firmware v1 vs v2 scale basis | Raw unscaled `intake_density`/`conveyor_load` vs calibrated v2-equivalent scale | Conformed v2-equivalent scale (`raw / gain_factor` from SQLite) | `MRGC_2027_Release_Governance_Standard.pdf` §2.1 and `sensor_firmware_calibration_2024_2026.sqlite` |
| SF3 | Step 1 surge probability definition | Share of conditional means `mean(mu_hat > 38)` vs full predictive tail `mean(P(Y > 38 | X))` integrating residual dispersion | Full predictive exceedance `mean(P(Y > 38 | X))` | `MRGC_2027_Release_Governance_Standard.pdf` §2.1 explicitly defines `p_surge_m` as the expected fraction of realized 2027 shift intervals whose `overload_score_pts` strictly exceeds `38.0` |
| SF4 | Step 1 invariant model family | Poly2-Ridge on `X0..X3` (`lam=10/100`), Poly2-Ridge on `X0..X8`, L2-MLP (`H=24/32`), Gaussian vs empirical residual tail | Poly2-Ridge on `X0..X3` (`lam=10`) | `same call` across all 12+ invariant variants (`p_surge` spread `< 0.008`, `R_m` spread `< 0.37M`) |
| SF5 | Step 2 orthogonal DML estimator family | Cross-fitted PDS-Poly2 DML (`5`/`10`-fold, `lam=5..80`), PDS-MLP DML, wide-PDS DML, unregularized PDS-Poly2 OLS | 5-fold Cross-Fitted PDS-Poly2 DML (`lam=5`) | `same call` across all 12+ orthogonal/debiased variants (`C_ctrl` spread `< 1.97 EUR`) |
| SF6 | Step 3 stochastic rollout integration method | Exact Chapman-Kolmogorov grid quadrature (`MLP H=28/36`, `2D B-Spline`, `RBF Kernel`) vs 6,000-25,000-path seeded Monte Carlo | Exact Chapman-Kolmogorov grid quadrature on 1-step MLP (`H=28`, seed `62062`) | `same call` across all 12+ stochastic rollout variants (`q_esc` spread `< 0.09`, `R_m` margin `> 4x` spread) |
| SF7 | Rounding before threshold comparison | Compare rounded `R_m` vs unrounded `R_m` against `EUR 4.50M` | Unrounded `R_m` (`< 4.50` Deploy, `>= 4.50` Hold) | `MRGC_2027_Release_Governance_Standard.pdf` §3.1 and `same call` (nearest margin is `0.69M`) |
| SF8 | Commercial distractor files (grid clearing, berth throughput) | Include as extra features/cost terms vs exclude from `R_m` | Excluded from `R_m` (commercial context only) | `MRGC_2027_Release_Governance_Standard.pdf` §1.3 defines `R_m` strictly from the three Vortex-ML risk streams |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Module annualized block volumes `V_m` | Core-Sorting `190,000`, Cold-Chain `215,000`, Peak-Automated `220,000` | `MRGC_2027_Parameters.xlsx` (`RATIFIED_2027`) and `MRGC_2027_Release_Governance_Standard.pdf` §3.1 |
| Cascading queue recovery multiplier `alpha_casc` | `1.80` | `MRGC_2027_Parameters.xlsx` (`RATIFIED_2027`) and `MRGC_2027_Release_Governance_Standard.pdf` §3.1 |
| Annual composite SLA risk ceiling | `EUR 4.50 million/yr` (`< 4.50` Deploy, `>= 4.50` Hold) | `MRGC_2027_Parameters.xlsx` (`RATIFIED_2027`) and `MRGC_2027_Release_Governance_Standard.pdf` §3.1 |
| Step 1 overload exceedance threshold | `> 38.0` pts | `MRGC_2027_Parameters.xlsx` (`RATIFIED_2027`) and `MRGC_2027_Release_Governance_Standard.pdf` §2.1 |
| Step 3 upper-basin queue escape threshold | `> 40.0` pts at hour `t = 30` | `MRGC_2027_Parameters.xlsx` (`RATIFIED_2027`) and `MRGC_2027_Release_Governance_Standard.pdf` §2.3 |
| Firmware v1 sensor calibration gains | Stored per `(hub_id, sensor_channel, firmware_ver)` | `sensor_firmware_calibration_2024_2026.sqlite` (`sensor_gains` table) and `MRGC_2027_Release_Governance_Standard.pdf` §2.1 |
| Step 1 invariant OOD surge estimates `p_surge_m` | `0.2806 / 0.2194 / 0.2211` (spread `<= 0.0074` across 13 variants) | Measured from `hub_environment_training_2024_2026.csv` + `maasvlakte_shift_features_2027.csv` (13-variant family spread) |
| Step 2 orthogonal DML costs `C_ctrl_m` | `EUR 59.44 / 53.16 / 58.93` (spread `<= 1.97 EUR` across 14 variants) | Measured from `throttle_dispatch_history_2024_2026.csv` + `maasvlakte_throttle_schedule_2027.csv` (14-variant family spread) |
| Step 3 Chapman-Kolmogorov escape `q_esc_m` | `0.5472 / 0.2885 / 0.7428` (spread `<= 0.10` across 13 variants) | Measured from `queue_dynamics_trajectories_2024_2026.tsv` + `maasvlakte_peak_schedules_2027.json` (13-variant family spread) |

Variant battery: 2,366 variants (13 x 14 x 13 cross-step valid combinations across Poly2-Ridge regularization sweeps, invariant neutral-covariate inclusion, L2-MLP hidden sizes/seeds, empirical vs Gaussian tail convolution, 5-fold/10-fold PDS-Poly2 DML, homogeneous and full-modifier DML, PDS-MLP DML, unregularized PDS-Poly2 OLS, 2D B-Spline Ridge, RBF Kernel Ridge, empirical-residual CK, and 7 seeded Monte Carlo trajectory ensembles), all filing one answer (`Cold-Chain Deploy; Core-Sorting and Peak-Automated Hold`).

## Tried and rejected

- Architecture 5 (Oro Rosso, Nov 2026): both runs assembled homes from the settlement file's shared card reference and landed the call; spent.
- Architecture 6-7 (tracing SLIs, Nov-Dec 2026): held back at review on untraced-hours estimation fork (2-6 vs 7-30 load bands); superseded by 2026-12-07 Batch 5 multi-step bar.
- Architecture 8 (Brynmor heating engineers, Dec 9 2026): single-response platform run landed exact 15-engineer call (~83-92/100; R121-R123 logged); retired.
- Architecture 9 (Setouchi Precision Photonics, Dec 10 2026): platform Response 1 stumped on Step 2 sequential-MAR CSP-1 (L122) and missed call, but cracked Step 1 calibration EM (R128) and Step 3 hourly load-temperature logit (R129) for 0.60 (>= 0.50); retired.
- Architecture 10 (Consorcio Acuicola Austral, Dec 10 2026): withdrawn pre-submission due to biological/aquaculture domain framing.
- Architecture 11 (Veltro AeroPropulsion, Dec 10 2026): platform Response 1 (1h 26m, 255 resources) landed exact EUR 19.2M call and cracked all 3 mechanisms (R137 3-class Gaussian EM, R138 W=50 lag-kernel HT IPW, R139 censored Weibull + AJ); retired.
- Architecture 12 (Helvetia Glasfaser, Dec 11 2026): platform Response 1 (32m, 146 resources) landed exact 3-ring call and 21/21 figures via R146 (2SLS IV), R147 (profiled EMA), and R148 (split-half/district EIV); retired.
- Architecture 13 (Boreal Intermodal Freight, Dec 11 2026): prompt sentence 2 telegraphed regime shifts, Step 1 left a clean <1.0h observable Day-0 sub-cohort bypass (R149), and Steps 2-3 had high-R^2 joined tabular surfaces cracked by class-blocked quadratic Ridge CV (R150) and wide 3x3 cross-price OLS (R151); retired.
- Architecture 14 (Tasman Precision Instruments Ltd., New Zealand, Dec 11-12 2026): platform Response 1 (394 resources) missed the call via Step 1 starting-point anchoring (L136), but cracked Step 3 cleanly (7/7 via per-network Logistic/Probit MNAR MLE, R159) and Step 2 core unprompted (date+rig FE + cycle-marginal Gaussian drift covariance MLE, R158); in-house Holistic Audit v6 failed (score 1, determinism `not_pinned` on missing Step 1 form-randomization provenance, 0.90 provisional / 0.50 counterfactual); post-pull guard also flagged OS-07 closed strategy on Step 3 and 5/6 house-template tells; retired and re-rooted to Architecture 15.
- Architecture 15 (Danube Industrial Systems Mutual GmbH, Austria, EUR, Dec 12 2026): platform Response 1 cracked Step 1 exact full-window 2-state MMPP MLE including zero-visit survival (7/7 within 0.021, R173) and Step 3 dormant servicing-cycle backlog surge-release periodic steady-state model (6/7 strict / 7/7 fair, F3 = 0.371 h/day, R174) unprompted, while on Step 2 it cracked exact 3-edition log-shift MLE (0.00000000 NLL diff, identical F2 = 1.6612 pp, R175) and proved mathematically that without an unanchored control arm relative worksheet shifts cannot identify absolute severity location or (1 - gamma) variance compression, anchoring at WS_2 ("Edition II Standard Field Appraisal Form"); Holistic Audit v6 failed (score 1, determinism `not_pinned`, 1.00 provisional / 0.60-0.66 post-pin counterfactual) and triage routed REDESIGN; retired MMPP, dormant surge-release backlog, and uncalibrated 3-arm anchoring.
- Architecture 16 (Pohjola Massatutkimus Oy, Finland, EUR, seed 61601, Dec 12 2026): platform Response 1 (26m, 148 resources) cracked all 3 steps unprompted and landed the exact 6-stream dial call (`100/100`, Holistic Audit v6 failed score 2 / `1.00`, determinism `pinned`, route `REDESIGN`); logged `R181`, `R182`, `R183` and retired all three mechanisms.
- Architecture 17 (Krakowskie Zaklady Optyki Precyzyjnej S.A., Poland, PLN, seed 61701, Dec 13 2026): platform Response 1 (2h 39m, 904 resources) missed the call solely via Kiln B/C collinearity (`not_pinned`), while cracking R188-R191; Holistic Audit v6 failed score 1; routed REDESIGN.
- Architecture 18 (Schelde Procesinstallaties NV, Flanders, Belgium, EUR, seed 61801, Dec 13 2026): platform Response 1 (2h 45m, 213 resources) missed via Step 1 SEM non-identifiability (`R199`, `not_pinned`), while cracking Step 2 Weibull+Gamma shared-frailty EB cyclic renewal (`R200`) and Step 3 reflected-Gamma + K3 GMM numerical convolution (`R201`); Holistic Audit v6 failed score 1; routed REDESIGN.
- Architecture 19 (Vasteras Keramik och Fiber AB, Sweden, SEK, seed 61901, Dec 13 2026): platform Response 1 (298 resources) landed the exact 3-of-5 qualification call and 14/15 component rates via `R202` (Bach finite-thickness Beta/2-Beta-mixture MLE), `R203` (65-trip bench-clock CLT Weibull moment inversion bypassing Cox-Smith), and `R204` (direct Python Monte Carlo strip-merging Gamma moment matching bypassing Matheron-Hall); retired all three physical-deconvolution mechanisms and pivoted to pure Statistical Learning / Machine Learning Architecture 20.
- Architecture 20 rejected sub-ideas (Dec 13 2026): rejected PU learning and multi-class anchor-free label noise (either close to OS-08/OS-37 or hits the Catch-22 between `not_pinned` without confession vs trivial inversion with confession/replicates), rejected bag-level LLP (3-line bag-sum sigmoid MLE once bag table ships), rejected Marchenko-Pastur high-dim covariance shrinkage (standard 5-fold CV auto-tunes Ridge/Ledoit-Wolf), rejected sparse saddle sampling in Step 3 (`54` rows in `[18,36] x [0.20,0.42]` caused cross-family spread `1.38M`; fixed by adding dense shoulder-ramp trajectories cutting spread to `0.32M`).
