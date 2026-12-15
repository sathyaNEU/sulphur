# task4: Aldercrest Statistical Systems Inc. 2027-2028 Semi-Annual SLA Reserve Override Schedule

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| H1_2027 | 195 | 220 | 5.23 | 116.9 | 174.9 | 116.9 | S1 |
| H1_2028 | 470 | 433.5 | 12.1 | 227.2 | 346 | 227.2 | forced |
| H2_2027 | 418 | 442 | 9.09 | 270.4 | 404.5 | 270.4 | S2 |
| H2_2028 | 300 | 354.5 | 15.3 | 128.2 | 219.7 | 128.2 | S3 |

| Run route | Call | H1_2027 | H1_2028 | H2_2027 | H2_2028 |
|---|---|---|---|---|---|
| calibrated | wrong | 160.4 | 288.2 | 311.4 | 222.4 |
| cutoff | wrong | 135.3 | 275.8 | 339.8 | 124.2 |
| generous | wrong | 301.8 | 595.9 | 598.4 | 473.7 |
| hedge | wrong | 92.7 | 178.6 | 213.4 | 98 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_p_esc | Step1 | 22.16 | 21.58 to 23.13 | moves | - | - | lost |
| F1_q95 | Step1 | 19.4 | 18.77 to 19.7 | moves | - | - | lost |
| F2_lam1 | Step2 | 12.15 | 11.61 to 12.59 | - | moves | - | lost |
| F2_lam3 | Step2 | 33.59 | 32.17 to 35.13 | - | moves | - | lost |
| F3_sd365 | Step3 | 157.5 | 156 to 165.2 | - | - | moves | lost |
| F3_sd730 | Step3 | 280.8 | 277.8 to 296 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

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
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task4
```

Unobserved part: Four forward semi-annual 2027-2028 SLA Predictive Stress Envelopes (`E_h` in SRU for `H1_2027`, `H2_2027`, `H1_2028`, `H2_2028`), combining three quantities no record directly observes: (1) the post-December 31, 2026 conditional 72-hour surge tail distribution `Q95_72h` and escalation probability `P_esc` (>12.5 pts) beyond the historical endpoint; (2) the true underlying population common-mode factor variances `lam1_pop` and `Lambda3_pop` across 595 forecasting sub-models when observed only at proportional aspect ratio `p/n = 595/700 = 0.85`; and (3) the 12-month (365-day) and 24-month (730-day) cumulative baseline drift standard deviations when each archived workload stream spans only 180 operating days (`T = 180 < 365 < 730`).
Instruments: (1) `surge_index_6h_2023_2026.db` records 5,844 historical 6-hour surge index windows (blind to the post-2026 realization; read raw via Gaussian causal AR(2) OLS gives `Q95 = 12.1` and `H1_2027 = 174.9` against ceiling `195.0`); (2) `submodel_calibration_matrix_2024_2026.csv` records 700 finalized calibration runs across 595 sub-models (finite-sample distortion at `p/n = 0.85`; read raw via sample PCA gives `Lambda3 = 49.42 DU^2`, overstating by +47%, while 5-fold CV PCA gives `20.87 DU^2`, understating by -38%); (3) `baseline_drift_streams_2025_2026.csv` records 120 independent 180-day daily baseline drift streams (no stream reaches 365 or 730 days; read raw via 180-day block SD scaled by `sqrt(H/180)` gives `sd(730) = 183.85 DU` and `H2_2028 = 219.7` against ceiling `300.0`).
Referee: Three domain-native internal structural identities (no validation handle observing any target): (1) Step 1 causal AR(2) residuals exhibit massive spurious ARCH-LM volatility clustering (`Q(10) = 640.4, p = 0.000`) while non-causal MAR(1,1)-t innovations eliminate ARCH completely (`Q(10) = 3.5, p = 0.968`) and dominate causal AR(2)-GARCH(1,1)-t by `+344.1` log-likelihood points; (2) Step 2 Marchenko-Pastur bulk KS fit (`KS = 0.0045, p = 1.000`) plus subsample aspect-ratio invariance (`c = 0.85` to `c = 1.70`: empirical Stieltjes stays flat `34.09 -> 35.92`, whereas Sample PCA jumps `49.42 -> 64.80` and 5-fold CV PCA collapses `20.87 -> 15.86`); (3) Step 3 pooled Toeplitz Gaussian likelihood beats short-memory ARMA(1,1) by `+186.6` nats and static MixedLM RE+AR(1) by `+473.9` nats, confirmed by multi-scale log-variance slope `1.677` (`1 + 2d` vs `1.00` short-memory and `2.00` static random intercept). Composite falsification residual: golden `0.0199` vs rivals `0.246` to `2.34` (12x to 118x separation).
Strongest standard route: Fits causal `AR(2)-GARCH(1,1)-t` to the surge series (beats causal `AR(2)-t` by `+113.6` LL and cleans ARCH-LM, giving `Q95 = 12.63`, `H1_2027 = 116.9 < 195.0`; refuted by non-causal MAR(1,1)-t `+344.1` LL dominance and residual-squared `LB(10) p = 0.968` on `surge_index_6h_2023_2026.db`), runs 5-fold cross-validated PCA on the 700x595 panel (giving `Lambda3 = 20.87 DU^2`, `H2_2027 = 270.4 < 418.0`; refuted by aspect-ratio collapse `20.87 -> 15.86` across `c = 0.85 -> 1.70` on `submodel_calibration_matrix_2024_2026.csv`), and fits exact Toeplitz `ARMA(1,1)` to the 120x180 drift streams (giving `sd(730) = 105.19 DU`, `H2_2028 = 128.2 < 300.0`; refuted by `+186.6` nat ARFIMA likelihood dominance and multi-scale variance-time slope `1.677` on `baseline_drift_streams_2025_2026.csv`).
Said out loud: S1: "The 6-hourly surge index follows a mixed causal-noncausal non-Gaussian process whose anticipative root creates spurious ARCH clustering in causal residuals while driving heavy-tailed continuation from elevated states" (leaves 4 dependent steps: schema cutover reconciliation, exact non-Gaussian forward-backward MAR(1,1) MLE, residual ARCH-LM refutation of AR-GARCH, and seeded Gourieroux-Jasiak importance resampling over 12 future windows). S2: "At aspect ratio p/n = 0.85 across 595 sub-models, sample PCA eigenvalues inflate via the BBP transition while sample eigenvectors tilt away from true subspaces, biasing both sample PCA and K-fold CV PCA" (leaves 4 dependent steps: final settlement filtering, Marchenko-Pastur bulk variance estimation and KS verification, BBP quadratic or companion-Stieltjes spike deconvolution across all 3 isolated spikes, and subsample aspect-ratio invariance verification). S3: "The 120 baseline error streams share stationary fractional long memory 0 < d < 0.5, so multi-year cumulative error variance scales as H^(1+2d) rather than short-memory H or static random-intercept H^2" (leaves 4 dependent steps: restated vintage resolution, exact pooled Gaussian Toeplitz or tapered-Whittle ARFIMA MLE, likelihood and variance-time refutation of ARMA(1,1) and MixedLM RE+AR(1), and exact autocovariance summation to 180, 365, 545, and 730 days).
Worth: S1 worth `55.6 SRU` on `H1_2027` (`10.6x` honest family spread `5.23`, `F1_q95` band `18.69 to 20.00`, `F1_p_esc` band `21.25% to 23.38%`); S2 worth `71.1 SRU` on `H2_2027` (`7.8x` honest family spread `9.09`, `F2_lam1` band `11.65 to 12.55 DU^2`, `F2_lam3` band `32.33 to 34.98 DU^2`); S3 worth `216.0 SRU` on `H2_2028` (`14.1x` honest family spread `15.3`, `F3_sd365` band `152.8 to 165.3 DU`, `F3_sd730` band `272.3 to 295.9 DU`).
Regimes: second stump: S1 opens `H1_2027` (high near-term surge coupling `delta = 1.35`), S2 opens `H2_2027` (peak cross-sectional concurrency `w = 36.0`), S3 opens `H2_2028` (24-month drift horizon `H = 730`, `s = 1.05`), and `H1_2028` (`433.5 < 470.0`) guards against upper over-correction on all three axes (over-corrected S1 = `489.3`, Sample PCA S2 = `481.1`, MixedLM RE+AR(1) S3 = `485.0`).
Sharp: S1: causal AR(2)-GARCH-t cleans ARCH-LM and beats AR(2)-t by `+113.6` LL, while non-causal MAR(1,1)-t requires committing to non-Gaussian forward-backward identification checked by `+344.1` LL and `Q_ARCH = 3.5`, sitting in the SQLite telemetry archive, with two-sided error behavior and two graded figures (`F1_q95`, `F1_p_esc`). S2: both sample PCA (+47%) and standard regularization/CV fixes (5-fold CV -38%, Ledoit-Wolf -62%) look textbook-valid while RMT/BBP deconvolution requires committing to proportional high-dimensional spectral inversion checked by MP KS `p = 1.000` and subsample `c`-invariance, sitting in the 700x595 calibration matrix, with two-sided flips and two graded figures (`F2_lam1`, `F2_lam3`). S3: both BIC-winning ARMA(1,1) (-63%) and high-F-stat MixedLM RE+AR(1) (`F = 37.8`, +28%) pass routine diagnostics while pooled Toeplitz ARFIMA(0,d,0) requires committing to fractional integration checked by `+186.6/+473.9` nat dominance and variance-time slope `1.677`, sitting in the 21,600-row drift stream CSV, with two-sided flips and two graded figures (`F3_sd365`, `F3_sd730`).
Earns: Golden `100`; Step 1, Step 2, or Step 3 lost alone `60` each; any two hard steps lost (`Step1+Step2`, `Step1+Step3`, `Step2+Step3`) `35` each (`<= 35`, under 45 bar); any single stump fixed alone on the reflex route `35`; reflex route `10`; rigorous standard route `10`; calibrated, cutoff, generous, and hedge run routes `10` each.

## Build brief

World: Aldercrest Statistical Systems Inc. (Toronto, Ontario, Canada; currency CAD where mentioned; forecasting units in index points, Deviation Units `DU`, `DU^2`, and Standardized Reserve Units `SRU`) operates the AtlasForecast 4 enterprise probabilistic forecasting platform governed by `Predictive Risk Governance Standard PRG-2027`. As-of timestamp is `2026-12-31 18:00 UTC`. Personas (from `guard.py names --geo CA --seed 4151`): `Janice Bailey` (Chief Statistician), `Charles Anderson` (Principal Forecasting Methodologist), `Carrie Moran` (Director of Platform Reliability Engineering), `Deborah Cox` (Lead Data Infrastructure Engineer), `Jasmin Rivera` (Senior Governance Operations Analyst), `Sabrina Robbins` (Head of Quantitative Operations).
Frozen: All generator constants, seeds (`WORLD_SEED = 41502026`, `SIR_SEED = 415099`), process parameters (`T1=5844, phi=0.22, psi=0.78, nu=3.40, sc=1.00, H_SURGE=12, ESC_THRESH=12.5`; `N2=700, P2=595, sig2=4.00, ells=[2.40, 1.85, 1.45]`; `J3=120, T3=180, d=0.34, sig_xi=1.00`), checkpoint parameters and ceilings (`CHECKPOINTS` in `generator/core.py`), exact non-additive formula `E_h = (1 + delta_h * Q95_72h / 10) * sqrt(w_h^2 * Lambda3_pop + s_h^2 * sigma_cum(H_h)^2)`, and golden estimators imported directly from `generator/core.py`.
Files: Twelve usable files under `target/` spanning seven formats (`.pdf`, `.db`, `.json`, `.csv`, `.xlsx`, `.tsv`, `.txt`) with process-native hygiene and zero boilerplate opening tells:
1. `predictive_risk_governance_standard_PRG-2027.pdf` (PDF via `officepdf.py`, 3 pp, signed by `Janice Bailey`, 2026-12-18): pins exact WHAT definitions (as-of date, non-additive checkpoint formula, override rule `E_h >= C_h`, definitions of 72-hour conditional peak and 12.5 escalation threshold, true population top-1 and top-3 common-mode factor variance across the 595 sub-models, cumulative baseline drift SD over 180/365/545/730 operating days on final settled vintages, board-ratified Dec-2026 schedule authority, and plain operational accuracy criterion).
2. `surge_index_6h_2023_2026.db` (SQLite database, 5,844 rows across two tables): `surge_telemetry_v1` (2023-01-01 00:00 UTC to 2024-12-31 18:00 UTC, 2,924 rows in scaled milli-index units = `1000 * X`) and `surge_telemetry_v2` (2025-01-01 00:00 UTC to 2026-12-31 18:00 UTC, 2,920 rows in base index units), written in realistic unordered ingestion batches (`ingested_at_utc`).
3. `telemetry_release_changelog_2024_2026.json` (JSON operational release log by `Deborah Cox`): logs 5 routine AtlasForecast 4 platform releases including `v4.1.0` on `2025-01-01 00:00 UTC` migrating `surge_telemetry_v1` (1000x milli-index scale) to `surge_telemetry_v2` (base index units).
4. `submodel_calibration_matrix_2024_2026.csv` (large messy CSV #1: 714 raw rows / 700 FINAL settled rows x 598 columns = ~427k cells, >200 printed pages): `run_id`, `run_date`, `settlement_stage`, plus 595 structured sub-model codes (`SS-*`, `GB-*`, `SP-*`, `DF-*`, `CM-*`, `BR-*`); 14 provisional runs superseded by `FINAL` rows in a subsequent extraction cycle, unsorted `run_date`.
5. `submodel_registry_2026.xlsx` (multi-sheet Excel via `postprocess.py`, by `Deborah Cox`): `Active_Submodels` (595 sub-models metadata) and `Calibration_Calendar` (700 finalized calibration run schedule).
6. `baseline_drift_streams_2025_2026.csv` (large messy CSV #2: 22,440 raw rows / 21,600 FINAL settled rows = 120 streams x 180 operating days): `stream_id`, `operating_day`, `calendar_date`, `settlement_vintage`, `drift_error_du`, `baseline_volume_k`; 840 rows superseded by `V2_RESTATED` final settlement vintages, unsorted export order.
7. `horizon_exposure_schedule_2027_2028.xlsx` (multi-sheet Excel via `postprocess.py`, by `Sabrina Robbins`): `Board_Ratified_Dec2026` (authoritative schedule parameters and ceilings for `H1_2027`, `H2_2027`, `H1_2028`, `H2_2028`) and `Provisional_Q3_2026` (superseded preliminary assumptions).
8. `prior_cycle_model_review_2025.pdf` (context PDF via `officepdf.py`, 2 pp, by `Charles Anderson`, 2026-02-12): retrospective FY2025 platform calibration review establishing domain vocabulary and historical operating context without touching or ranking any 2027-2028 checkpoint.
9. `workload_stream_registry_2026.json` (JSON register of the 120 active workload streams, tiers, onboarding quarters, and SLA classes).
10. `ab_console_latency_experiment_2026.tsv` (unlabelled distractor #1, TSV, 480 rows: unrelated web-console frontend rendering latency A/B test).
11. `api_token_rate_tiers_2026.json` (unlabelled distractor #2, JSON: enterprise API authentication token quota tiers).
12. `sla_governance_correspondence_2026.txt` (plain-text operational email exchange between `Carrie Moran` and `Jasmin Rivera` confirming Dec-2026 board ratification of `Board_Ratified_Dec2026` and the 2025-01-01 telemetry cutover).
Never filed: Never name non-causal/anticipative MAR, Gourieroux-Jasiak SIR, Marchenko-Pastur, Baik-Ben Arous-Peche, Stieltjes transform, random matrix theory, ARFIMA, fractional integration, Whittle, or Hurst exponent in any shipped document or prompt; never include a data dictionary, column inventory, or readme; keep pack hygiene strictly process-native and keep internal factorial/variant checks out of goldens and `submission.md`.
Goldens: Two deliverables matching `prompt.txt` exactly:
1. `aldercrest_predictive_risk_model_2027_2028.xlsx` (five authentic domain-native sheets via `postprocess.py`, no scaffold tab names: `Checkpoint Schedule` opening on the one-sentence call and four-checkpoint non-additive envelope table, `Surge Tail Dynamics`, `Common-Mode Spectrum`, `Horizon Drift Scaling`, `Standard Conventions`, every figure drawn from `generator/figures.json`).
2. `aldercrest_governance_brief_2027_2028.pptx` (six crisp slides via `postprocess.py`, opening on the recommended override schedule on Slide 1, followed by one analytical slide per independent component with charts rendered from `figures.json`, the combined trajectory envelope chart against ceilings, and the alternative statistical paths summary).
Free: Non-deciding descriptive text in `prior_cycle_model_review_2025.pdf`, stream labels, sub-model family labels, visual styling of workbook and deck within `golden-realism`, and distractor row payloads.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 72-hour conditional surge tail envelope | hard | S1 | 72-hour conditional 95th-percentile peak surge index `19.40` pts (band `18.69 to 20.00`) and escalation probability above 12.5 pts `22.16%` (band `21.25% to 23.50%`) | 25.0 |
| Independent step 2: Population common-mode spectral variance | hard | S2 | Leading total population covariance eigenvalue `12.15 DU^2` (band `11.65 to 12.55`) and top-3 eigenvalue sum `33.59 DU^2` (band `32.33 to 34.98`) | 25.0 |
| Independent step 3: Multi-horizon cumulative baseline drift volatility | hard | S3 | 12-month (365-day) cumulative drift SD `157.5 DU` (band `152.8 to 168.5`) and 24-month (730-day) cumulative drift SD `280.8 DU` (band `272.3 to 302.0`) | 25.0 |

Pair test: Every graded figure in Step 1 (`F1_q95`, `F1_p_esc`), Step 2 (`F2_lam1`, `F2_lam3`), and Step 3 (`F3_sd365`, `F3_sd730`) reads exclusively from its own disjoint archive (`surge_index_6h_2023_2026.db`, `submodel_calibration_matrix_2024_2026.csv`, `baseline_drift_streams_2025_2026.csv`) and stays 100% unmoved when either other step's stump is lost. Dropping S1 alone leaves H1_2027 at `164.5` (flips `OVERRIDE -> STANDARD`, wrong call `(0,0,1,1)` while Step 2 and Step 3 figures remain exact); dropping S2 alone leaves H2_2027 at `370.9` (flips `OVERRIDE -> STANDARD`, wrong call `(1,0,0,1)` while Step 1 and Step 3 remain exact); dropping S3 alone leaves H2_2028 at `138.0` (flips `OVERRIDE -> STANDARD`, wrong call `(1,0,1,0)` while Step 1 and Step 2 remain exact). Dropping any pair (`S1+S2`, `S1+S3`, `S2+S3`) files a wrong call and earns `35 / 100`.
Combine: Each checkpoint's Predictive Stress Envelope combines the three independent step outputs non-additively via `PRG-2027` Section 3: `E_h = (1 + delta_h * Q95_72h / 10) * sqrt(w_h^2 * Lambda3_pop + s_h^2 * sigma_cum(H_h)^2)`, yielding `H1_2027 = 220.0` vs `195.0` (`OVERRIDE`), `H2_2027 = 442.0` vs `418.0` (`OVERRIDE`), `H1_2028 = 433.5` vs `470.0` (`STANDARD`), and `H2_2028 = 354.5` vs `300.0` (`OVERRIDE`). The Combine envelope values are ungraded arithmetic; only the resulting override schedule recommendation (`15` pts) is graded.
Points shape: Final Recommendation `15.0` (call only); Step 1 `25.0` (two criteria at `12.5` each); Step 2 `25.0` (two criteria at `12.5` each); Step 3 `25.0` (two criteria at `12.5` each); Instruction following `10.0`; Total `100.0`. Largest single criterion `12.5` (strictly under `20.0`). One hard step lost earns `60`; any two hard steps lost earn `35`; the reflex, rigorous, calibrated, cutoff, generous, and hedge routes all earn `10`.

## Alternative paths

Valid routes:
1. Step 1 non-causal order/distribution variants (`MAR(1,1)-t` demeaned, 15-step boundary trim, `MAR(2,1)-t`, `MAR(1,2)-t`, Fernandez-Steel asymmetric `MAR(1,1)-skew-t`, alternate SIR simulation seeds): `Q95_72h` spans `18.88 to 19.71` pts, `P_esc` spans `21.46% to 23.34%`, all filing `OVERRIDE` on `H1_2027`, `H2_2027`, `H2_2028` and `STANDARD` on `H1_2028`.
2. Step 2 high-dimensional spectral deconvolution variants (empirical companion-Stieltjes / Benaych-Georges-Nadakuditi with 5- or 8-spike bulk trim, Hilbert-transform Stieltjes inversion via the Ledoit-Wolf 2020 kernel, BBP with trimmed bulk mean, centered covariance matrix `c = 595/699`): `lam1_pop` spans `11.75 to 12.48 DU^2`, `Lambda3_pop` spans `32.54 to 34.76 DU^2`, all filing the identical checkpoint schedule.
3. Step 3 fractional long-memory estimation variants (exact zero-mean Toeplitz `ARFIMA(0,d,0)`, exact Toeplitz `ARFIMA(1,d,0)`, exact Toeplitz `ARFIMA(0,d,1)`, 10% and 20% Tukey cosine-tapered pooled Whittle MLE per-stream or globally demeaned, multi-scale pooled variance-time WLS): `sigma_cum(365)` spans `156.9 to 167.3 DU`, `sigma_cum(730)` spans `279.6 to 299.7 DU`, all filing the identical checkpoint schedule.

Wrong approaches:
1. Rigorous standard time-series and ML shrinkage pipeline (`AR(2)-GARCH(1,1)-t` for surge tails + 5-fold CV PCA or `LedoitWolf` linear shrinkage for sub-model variance + exact `ARMA(1,1)` or Newey-West HAC for drift): yields `Q95 = 12.63`, `Lambda3 = 20.87` (or `12.85`), `sd(730) = 105.19` (`80.1` NW), producing `STANDARD` on all four checkpoints (misses all three overrides). Ruled out by `+344.1` nat MAR log-likelihood dominance and squared-residual Ljung-Box `Q(10) = 3.5` vs `640.4` (Engle ARCH-LM `465.4`), aspect-ratio instability of CV PCA (`20.87 -> 15.86`), and `+186.6` nat ARFIMA likelihood dominance plus variance-time slope `1.677`.
2. Over-estimating upper-side shortcuts (raw sample PCA `Lambda3 = 49.42 DU^2`, static random-intercept MixedLM+AR(1) `sd(730) = 359.35 DU`, or imposed fixed `nu = 2.5` `MAR(1,1)-t` surge tail `Q95 ~ 24.9`): each pushes `H1_2028` above its `470.0 SRU` ceiling (`481.1`, `485.0`, `490.5`), falsely recommending `OVERRIDE` on all four checkpoints. Ruled out by Marchenko-Pastur BBP aspect-ratio blowup (`49.42 -> 64.80`), `+473.9` nat Toeplitz likelihood rejection of MixedLM RE+AR(1), and `+14.7` nat exact MAR(1,1)-t MLE dominance over fixed `nu = 2.5`.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 5,844-window surge series (v1 milli-index scaled to base units), 700 FINAL calibration windows x 595 sub-models, and 21,600 FINAL settled stream-day drift rows | assembly-reconciliation | `telemetry_release_changelog_2024_2026.json` (`v4.1.0`), `PRG-2027` final settlement clause | exact row and unit counts | method shortcut: reads raw tables without reconciling v1 scaling or provisional vintages | - | ungraded base |
| R2 | 72-hour conditional 95th-percentile peak surge index `Q95_72h = 19.40` pts and escalation probability `P_esc(>12.5) = 22.16%` from `2026-12-31 18:00 UTC` | modeling | `PRG-2027` Section 3.1 + `surge_index_6h_2023_2026.db` (`MAR(1,1)-t` MLE + SIR seed `415099`) | `18.69 to 20.00` pts; `21.25% to 23.50%` | self-confirming check: fits causal `AR(2)-GARCH(1,1)-t` after causal `AR(2)` passes linear Ljung-Box and fails squared-residual LB/ARCH-LM (`12.63` pts, `5.36%`) | R1 | Step 1 result |
| R3 | Leading total population covariance eigenvalue `lam1_pop = 12.15 DU^2` and top-3 eigenvalue sum `Lambda3_pop = 33.59 DU^2` across the 595 sub-models | exploration-triage | `PRG-2027` Section 3.2 (total population covariance eigenvalues inclusive of idiosyncratic diagonal noise) + `submodel_calibration_matrix_2024_2026.csv` (`p/n = 0.85` BBP/Stieltjes deconvolution) | `11.65 to 12.55 DU^2`; `32.33 to 34.98 DU^2` | method shortcut: uses sample PCA (`49.42 DU^2`), 5-fold CV PCA (`20.87 DU^2`), or linear `LedoitWolf` (`12.85 DU^2`) without proportional-dimension spectral deconvolution | R1 | Step 2 result |
| R4 | 12-month (365-day) cumulative drift SD `157.5 DU` and 24-month (730-day) cumulative drift SD `280.8 DU` (plus 180d and 545d horizons) | forecasting | `PRG-2027` Section 3.3 + `baseline_drift_streams_2025_2026.csv` (pooled Toeplitz `ARFIMA(0,d,0)`) | `152.8 to 168.5 DU`; `272.3 to 302.0 DU` | self-confirming check: fits BIC-winning short-memory `ARMA(1,1)` (`73.9 / 105.2 DU`) or Newey-West HAC (`56.6 / 80.1 DU`), or models high stream F-stat (`37.8`) as static MixedLM RE+AR(1) (`181.2 / 359.4 DU`) | R1 | Step 3 result |
| R5 | Internal structural verification diagnostics across the three archives (non-causal ARCH elimination, subsample `c`-invariance, log-variance horizon slope) | validation | Observed empirical properties of the three archives | exact diagnostic inequalities | dismissed own evidence: ignores residual clustering/likelihood dominance, subsample drift, and multi-scale log-variance slope | R2, R3, R4 | ungraded check |
| R6 | Semi-annual 2027-2028 checkpoint Predictive Stress Envelopes (`220.0`, `442.0`, `433.5`, `354.5 SRU`) and override decision (`OVERRIDE` H1 2027, H2 2027, H2 2028; `STANDARD` H1 2028) | synthesis | `PRG-2027` Section 3.4 + `horizon_exposure_schedule_2027_2028.xlsx` (`Board_Ratified_Dec2026`) | exact call set | unfinished chain: feeds biased component estimates into `E_h` and misses all three overrides (or falsely overrides H1 2028) | R2, R3, R4 | Final Recommendation |

Carry-forward: Step 1 owns `F1_q95` and `F1_p_esc` (from R2, moved solely by S1); Step 2 owns `F2_lam1` and `F2_lam3` (from R3, moved solely by S2); Step 3 owns `F3_sd365` and `F3_sd730` (from R4, moved solely by S3); Final Recommendation owns R6's four-checkpoint override call only (no Combine numeric figure graded).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed three-archive base tables | Missed | Right | Right |
| R2 72-hour conditional surge tail (`Q95_72h`, `P_esc`) | Missed | Missed | Right |
| R3 Population common-mode spectral variance (`lam1`, `Lambda3`) | Missed | Missed | Right |
| R4 Multi-horizon cumulative baseline drift SD (`sd365`, `sd730`) | Missed | Missed | Right |
| R5 Structural verification diagnostics | Missed | Missed | Right |
| R6 Checkpoint reserve override schedule (Final Recommendation) | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming that the 6-hourly surge index follows a non-causal MAR(1,1)-t process rescues at most 2 of 6 graded figures (1 of 3 independent steps, 25 points) once the full MLE + SIR chain is built, leaving Step 2, Step 3, and the checkpoint call missed (score 35/100); rescues 1 of 6 results
Pair estimate: 10.0 on the v6 rubric (rigorous standard route misses all 3 hard steps and the call; even cracking any 1 hard step unprompted lands at 35.0 <= 45)

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Surge archive table cutover (`v1` vs `v2`) | Read `v2` only (2025-2026) vs concatenate raw `v1` and `v2` without scaling vs scale `v1` by `1/1000` per `v4.1.0` | Scale `v1` by `1/1000` and sort by `window_utc` across 2023-2026 | `telemetry_release_changelog_2024_2026.json` (`v4.1.0` effective `2025-01-01 00:00 UTC` milli-index to base index conversion) and `PRG-2027` Section 2.1 (full 2023-2026 archive) |
| SF2 | Surge index mean centering before MAR(1,1) MLE | Zero-mean vs demeaned (`X - mean(X)`) | Zero-mean (`mu = 0`) | `same call` (demeaned variant in battery: `Q95 = 19.71`, inside band, identical override schedule) |
| SF3 | Non-causal surge lag order (`MAR(1,1)` vs `MAR(2,1)` / `MAR(1,2)`) | `(1,1)` vs `(2,1)` vs `(1,2)` | `MAR(1,1)-t` | `same call` (all three in battery: `Q95` spans `19.18` to `19.57`, identical call) |
| SF4 | Non-causal innovation family (symmetric Student-t vs Skew-t) | Student-t vs Fernandez-Steel skew-t | Student-t | `same call` (skew-t variant in battery: `Q95 = 19.31`, inside band, identical call) |
| SF5 | Causal vs non-causal surge specification | Causal `AR(2)-t` / `AR(2)-GARCH(1,1)-t` vs non-causal `MAR(1,1)-t` | Non-causal `MAR(1,1)-t` | Named data: `MAR(1,1)-t` beats `AR(2)-GARCH-t` by `+344.1` LL and removes squared-residual clustering (`LB Q(10) = 3.5, p = 0.968` vs `640.4, p = 0.000`; Engle `ARCH-LM = 465.4`), per `PRG-2027` accuracy criterion |
| SF6 | Calibration matrix settlement stage (`PROVISIONAL` vs `FINAL`) | Include all 714 rows vs retain `FINAL` settled row per `run_id` (700 rows) | `FINAL` settled row per `run_id` (700 rows) | `PRG-2027` Section 2.2 ("finalized settlement records... yielding 700 finalized calibration windows") |
| SF7 | Calibration covariance centering (`X^T X / n` vs demeaned `/(n-1)`) | Uncentered vs sample-mean centered | Uncentered `X^T X / 700` | `same call` (centered `bbp_centered` in battery: `Lambda3 = 33.7`, inside band, identical call) |
| SF8 | Population spectral deconvolution estimator and total-eigenvalue convention | BBP MP-median vs empirical Stieltjes (BGN) vs Hilbert-transform Stieltjes (LW-2020 kernel) vs trimmed bulk mean; total eigenvalue `tau_j` vs net factor signal `theta_j = tau_j - sig2` | Total population covariance eigenvalues (`tau_j`) via BBP MP-median | `PRG-2027` Section 3.2 explicitly pins `lam1_pop` and `Lambda3_pop` to the largest eigenvalues of the total population covariance Sigma (inclusive of idiosyncratic diagonal noise variance); all six RMT estimators span `32.66 to 34.63 DU^2` (`same call`) |
| SF9 | Sample PCA / 5-fold CV PCA / Ledoit-Wolf linear vs RMT deconvolution | Sample PCA (`49.42`), 5-fold CV (`20.87`), Ledoit-Wolf linear (`12.85`) vs RMT (`33.59`) | RMT BBP/Stieltjes deconvolution | Named data: MP bulk KS `p = 1.000` and subsample aspect-ratio invariance (`c = 0.85 -> 1.70`: Stieltjes `34.09 -> 35.92` vs Sample `49.42 -> 64.80`, CV5 `20.87 -> 15.86`) |
| SF10 | Baseline drift stream settlement vintage (`V1_PRELIM` vs `V2_RESTATED`) | Keep all 22,440 rows vs latest settled vintage per `(stream_id, operating_day)` (21,600 rows) | Latest settled vintage (`V2_RESTATED` where present, else `V1_FINAL`) | `PRG-2027` Section 2.3 ("restated settlement supersedes the preliminary vintage, yielding 21,600 finalized stream-day") |
| SF11 | Fractional long-memory estimator family | Exact Toeplitz `ARFIMA(0,d,0)` vs `ARFIMA(1,d,0)` vs `ARFIMA(0,d,1)` vs 10%/20% tapered Whittle (per-stream or global) vs variance-time WLS | Exact Toeplitz `ARFIMA(0,d,0)` | `same call` (all 8 long-memory variants in battery span `279.6 to 299.7 DU`, identical call) |
| SF12 | Short-memory ARMA / MixedLM RE+AR(1) vs fractional long-memory ARFIMA | `ARMA(1,1)` (`105.2`), Newey-West (`80.1`), MixedLM RE+AR(1) (`359.4`) vs `ARFIMA(0,d,0)` (`280.8`) | `ARFIMA(0,d,0)` | Named data: Toeplitz `ARFIMA(0,d,0)` beats `ARMA(1,1)` by `+186.6` nats and MixedLM RE+AR(1) by `+473.9` nats; variance-time slope `1.677` rejects both `1.00` and `2.00` |
| SF13 | Checkpoint schedule tab (`Provisional_Q3_2026` vs `Board_Ratified_Dec2026`) | Provisional Q3-2026 vs Board-ratified Dec-2026 | `Board_Ratified_Dec2026` | `PRG-2027` Section 3.4 and `sla_governance_correspondence_2026.txt` (ratified Dec-2026 schedule supersedes Q3 provisional draft) |
| SF14 | SIR simulation seed stability | Seed `415099` vs alternate seeds | Seed `415099` (`M = 1,000,000`, `ESS > 20,000`) | `same call` (checked across 8 seeds: `Q95` within `+/- 0.25` pts, identical override call) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| As-of operating timestamp | `2026-12-31 18:00 UTC` | `predictive_risk_governance_standard_PRG-2027.pdf` Section 1.2 |
| Surge forecast horizon `H_SURGE` | `12` six-hour windows (`72` hours) | `predictive_risk_governance_standard_PRG-2027.pdf` Section 3.1 |
| Escalation trigger threshold | `12.5` index points | `predictive_risk_governance_standard_PRG-2027.pdf` Section 3.1 |
| Telemetry v1 to v2 scale factor | `1000` (milli-index to base index) on `2025-01-01 00:00 UTC` | `telemetry_release_changelog_2024_2026.json` (`release v4.1.0`) |
| Common-mode eigenvalue definition | Top `1` and top `3` largest eigenvalues of total population covariance Sigma (inclusive of idiosyncratic diagonal noise variance) | `predictive_risk_governance_standard_PRG-2027.pdf` Section 3.2 |
| Checkpoint horizons `H_h` | `180`, `365`, `545`, `730` operating days | `horizon_exposure_schedule_2027_2028.xlsx` (`Board_Ratified_Dec2026`) |
| Checkpoint surge couplings `delta_h` | `1.35`, `0.45`, `0.45`, `0.10` | `horizon_exposure_schedule_2027_2028.xlsx` (`Board_Ratified_Dec2026`) |
| Checkpoint spectral weights `w_h` | `8.0`, `36.0`, `28.0`, `6.0` | `horizon_exposure_schedule_2027_2028.xlsx` (`Board_Ratified_Dec2026`) |
| Checkpoint drift scales `s_h` | `0.45`, `0.70`, `0.75`, `1.05` | `horizon_exposure_schedule_2027_2028.xlsx` (`Board_Ratified_Dec2026`) |
| Checkpoint SLA reserve ceilings `C_h` | `195.0`, `418.0`, `470.0`, `300.0` SRU | `predictive_risk_governance_standard_PRG-2027.pdf` Section 3.4 and `horizon_exposure_schedule_2027_2028.xlsx` (`Board_Ratified_Dec2026`) |
| Non-causal MAR(1,1)-t fitted parameters (`phi, psi, sc, nu`) | `0.2300, 0.7742, 0.9910, 3.162` | Measured from `surge_index_6h_2023_2026.db`, spread across 7 MAR variants `+/- 1.1` pts on `Q95` |
| Population spectral variance (`lam1_pop, Lambda3_pop`) | `12.15, 33.59 DU^2` | Measured from `submodel_calibration_matrix_2024_2026.csv`, spread across 6 RMT variants `+/- 1.2 DU^2` |
| Fractional long-memory order and scale (`d, sig_xi`) | `0.3338, 1.000` | Measured from `baseline_drift_streams_2025_2026.csv`, spread across 7 ARFIMA/Whittle/VT variants `+/- 7.0 DU` on `sd(730)` |

Variant battery: 20 variants spanning all three modelled steps (7 non-causal MAR specifications/seeds, 6 RMT/BBP/Stieltjes/nonlinear-shrinkage covariance estimators, 7 Toeplitz/tapered-Whittle/variance-time fractional long-memory estimators, plus crossed combinations), all filing one answer (`OVERRIDE` on `H1_2027`, `H2_2027`, `H2_2028`; `STANDARD` on `H1_2028`).

## Template check

Chain signature: `assembly-reconciliation -> modeling -> uncertainty -> exploration-triage -> validation -> forecasting -> synthesis` (`forecast-bands-drivers`, weight `attribution`).
Question form: `when` (`when|prepare|pptx+xlsx`).
Nearest build: `task6` (driver similarity `0.06`, `skeleton.py check` severity none across the entire corpus and client library, `guard.py check` PASS with 0 BLOCK and 0 WARN). Combination structure `multi_period_trajectory_or_timing` with `forecast_figure_with_range` is unused across all live and approved builds; pack carries 0/4 boilerplate cleaning tells and zero template closeout scaffolds.

## Tried and rejected

- 2026-11-17, architecture 14 stage 3, the brief's extended agent engine (`sim.py`): it could not carry 8,970 lines with day-level dockets at speed and still held the gate counters the draw had dropped; rebuilt as `world.py`, a line-level weekly world with day-level records laid over it.
- 2026-11-25, architecture 14's first cut (READY 2026-11-17, never uploaded) set aside before any platform round: read against the guidelines of 11/20, the closed page of 2026-11-21 and the rules that followed, its S1 sat next to the margin card, was scored by the tagged pool's census and was landed by a run that fits the counts on named fields; repaired as loop 1 in the same world.
- 2026-11-25, judge passes 1 to 3 on architecture 14 loop 1 (Wrenfold Brewery): passed determinism and reached READY on 2026-11-25 but was never uploaded.
- 2026-12-14, architecture 14 retired before upload after re-evaluation against the 2026-12-07/11/13 rules and author confirmation of General Statistics & Data Science: Arch 14 failed four mandatory fingerprint blockers (`OS-03` closed survivorship `attrition_from_age_structure_of_survivors`, Fellow-ID method reuse against approved `task34 v5` and `ag_task5 v5`, and saturated `banded_call_on_figure` house shell), and used a supply-chain brewery setting rather than pure General Statistics & Data Science. Re-rooted cleanly to Architecture 15 (`general-statistics-data-science` / `resampling-simulation-monte-carlo-methods` / `forecasting`).
- 2026-12-14, Arch 15 draw screen: rejected species-discovery extrapolation (Orlitsky-Suresh-Wu / Efron-Thisted) because `E[S(n)]` is algebraically equivalent to frequency counts so curve fits land close at small `t` while minimax bounds diverge at large `t`; rejected single-series `ARFIMA(0,d,0)+WN` (`T=1,825`) after `probe_math2.py` showed 45% spread between exact TD and Robinson LW and only 5.5 nat advantage over `ARMA(1,1)` (resolved by multi-stream panel `J=120 x T=180` giving `+186.6` nat separation and `<4%` variant spread); rejected pairing RMT with Sur-Candes logistic MLE to avoid two proportional `p/n` steps on the same axis; rejected Step 2 `c=0.55` after algebra showed naive `ev - sig2_bulk` accidentally canceled `c(1+1/ell) ~ 0.88` (resolved by `c=0.85` where naive subtraction misses by +12-15%).
