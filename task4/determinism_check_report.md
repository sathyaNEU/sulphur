# Holistic Audit v6 — Determinism Mode Report (`task4`)

- **Task:** `task4` (Alouette Geospatial AI Inc. — FY2027 GeoFormer-v5 Production Rollout Qualification)
- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, Gates A–E, Determinism Rules 1–10; no difficulty pricing)
- **Staged Workspace:** `/tmp/holistic-task4-determinism-gssseh14`
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `a8f1d13b6d6b9b9a7a8e483865964bc3`
  - `target.zip`: `e74a2e594e5b80acf18a323ab070a855`
  - `submission.md`: `7674168b7561b8ba409ba7ade047c7e4`

---

## Verdict & Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` *(solution-only rebuildability & completeness edits in `submission.md` under Rule 6; zero changes to `prompt.txt` or `target.zip`)*

### Audit Summary Lines

- `correctness`: `correct` (all deciding point estimates, combination forecasts, upper bounds, margins, deployment calls, and diagnostic/wrong-approach checks reproduce from the shipped files; minor 4th-decimal rebuildability ambiguities in `submission.md` prose noted under Rule 6)
- `figures_checked`: `78` (4 deployment calls, 4 FY2027 point forecasts, 4 `U_90` upper bounds, 4 SLA margins, 4 `e_base` + 4 Step 1 JK SEs, 4 `rho_pipe` + 4 Step 2 IF SEs, 4 `phi_scale` + 4 v4 true anchor errors + 4 Step 3 bootstrap SEs, 14 data/cleaning counts, 22 diagnostic/wrong-approach/valid-route figures)
- `mismatches`: `2 minor implementation-detail deltas` — (1) Step 3 bootstrap `SE_log_phi` reproduces within `0.001–0.002` (`0.0182, 0.0626, 0.0092, 0.0475` vs author `0.0169, 0.0615, 0.0106, 0.0499`, shifting Coastal-Delta `U_90` from `6.18%` to `6.17%`) because `submission.md` states the seed formula `20271294 + 31 * vertical_index` without specifying RNG draw order/vertical index order; (2) Step 2 kitchen-sink wrong-approach AIPW reproduces within `0.0002–0.002` (`1.2990–1.3005`, `1.2741–1.2760`, `1.0734–1.0740` vs author `1.2988, 1.2765, 1.0731`) depending on propensity clip (`0.02–0.05`). Zero decision or graded-band mismatches.
- `decision_reproduces`: `yes` (`DEPLOY Laurentian-Flood, Coastal-Delta; HOLD Prairie-Wheat, Boreal-Timber`)
- `determinism`: `pinned` (0 unpinned call-flipping forks across 18 code-tested forks, strongest rivals, and 3 bootstrap seeds; note thin-but-clean margin on `Laurentian-Flood` and `Coastal-Delta` and 3 Rule 6 rebuildability clarifications needed in `submission.md`)
- `unpinned_forks`: `none (call-flipping)`; `2 non-call-flipping band/calibration notes` — (a) Step 3 linear observation map using CSV `observed_tagger_error` (`obs_bm`) instead of paired QA-panel `mean(H != M)` (`obs_pan`) shifts unbanded `Laurentian-Flood phi_scale` from `0.6379` to `0.5802` (`-9.0%`, `U_90 = 5.18%` vs `6.20%`, still **DEPLOY**) and `Coastal-Delta phi_scale` from `0.6790` to `0.6993` (`+3.0%`, `U_90 = 6.37%` vs `6.85%`, still **DEPLOY**), while Boreal-Timber (`0.9051`) stays inside its band (`0.8614–0.9469`); (b) Step 1 Binomial MLE adding 15 MGRS tile fixed effects (`tileFE + logM`) moves Prairie-Wheat `e_base` to `0.1171` (band `0.0994–0.1155`) and Boreal-Timber to `0.1170` (band `0.1046–0.1166`), though LR tests reject adding 15 tile FEs on Prairie (`2*dLL = 19.4`, 15 df, `p = 0.20`), Laurentian (`p = 0.50`), and Boreal (`p = 0.08`) due to high collinearity with `p_ov` (`R^2 = 0.72–0.75`), and all four calls stay identical (`8.68% H, 5.50% D, 9.22% H, 6.06% D`).
- `giveaways`: `none` (0 golden figures, 0 method names, and 0 answer-revealing scripts or deliverables in any of the 14 input files)

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions, Step-by-Step (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box are all populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 14 shipped files under `inputs/` match Alouette Geospatial AI Inc., Release Standard `ALOUETTE-REL-2027-01`, the four Canadian verticals (`Prairie-Wheat`, `Laurentian-Flood`, `Boreal-Timber`, `Coastal-Delta`), the 2024-04 through 2026-11 historical window, and FY2027 `GeoFormer-v5` vs `GeoFormer-v4` qualification.

---

## Part A: Solution Correctness (Derived Independently First, Then Compared)

### 1. Completeness & Exact Reconciliation Table

All figures were derived from `inputs/` via isolated `python3 -I` scripts in `work/` before comparison with `submission.md`. Every deciding component and headline figure reproduces:

| Quantity | Vertical | Independent Derivation | Author Value | Status / Notes |
|---|---|---:|---:|---|
| Raw swath rows / dup removed / `ABORTED_CLOUD` / committed / parcel hits | All | `34,663 / 1,142 / 940 / 32,581 / 65,600` | `34,663 / 1,142 / 940 / 32,581 / 65,600` | Exact match (drifted MGRS = `2,146`; legacy muni: `504` cad, `3,327` swath, `11,761` eval) |
| Cadastral strata / eval parcels / seg errors | All | `2,304 / 220,419 / 18,567` | `2,304 / 220,419 / 18,567` | Exact match (0 unmatched strata after MGRS & amalgamation fixes) |
| Step 1 `e_base` (Binom occupancy MLE) | Prairie-Wheat | `0.107233` (`0.1072`) | `0.1072` (band `0.0994–0.1155`) | Exact match |
| Step 1 `e_base` | Boreal-Timber | `0.111345` (`0.1113`) | `0.1113` (band `0.1046–0.1166`) | Exact match |
| Step 1 `e_base` | Coastal-Delta | `0.117269` (`0.1173`) | `0.1173` (band `0.1080–0.1264`) | Exact match |
| Step 1 `e_base` | Laurentian-Flood | `0.120366` (`0.1204`) | `0.1204` | Exact match |
| Step 1 `SE_log_e` (16-tile LOO JK, fixed pop) | PW / LF / BT / CD | `0.0244 / 0.0300 / 0.0326 / 0.0263` | `0.0244 / 0.0300 / 0.0326 / 0.0263` | Exact match *(Note: subset-pop JK gives `0.0535–0.0713`; Rule 6 fix)* |
| Shadow raw / dup removed / L1B / cal sweeps / paired / FPGA windows | All | `48,522 / 1,412 / 49,547 / 2,437 / 47,110 / 1,080` | `48,522 / 1,412 / 49,547 / 2,437 / 47,110 / 1,080` | Exact match (`telemetry_write_utc - downlink_utc` = `14.02–47.97 min`, 0 outside window) |
| Step 2 `rho_pipe` (Pre-fusion L1B log-AIPW) | Laurentian-Flood | `0.678963` (`0.6790`) | `0.6790` (band `0.6543–0.7260`) | Exact match (`SE_log = 0.0094` exact; linear-OLS AIPW = `0.6807`) |
| Step 2 `rho_pipe` | Coastal-Delta | `0.721695` (`0.7217`) | `0.7217` (band `0.6915–0.7685`) | Exact match (`SE_log = 0.0093` exact) |
| Step 2 `rho_pipe` | Boreal-Timber | `0.833421` (`0.8334`) | `0.8334` (band `0.8037–0.8598`) | Exact match (`SE_log = 0.0048` exact) |
| Step 2 `rho_pipe` | Prairie-Wheat | `0.855691` (`0.8557`) | `0.8557` | Exact match (`SE_log = 0.0045` exact) |
| Step 2 collider diagnostics (`R^2(logY)` LF; partial `r(T, raw_snr \| tel)` LF/CD) | LF / CD | `0.9022 vs 0.4032`; `-0.4657 / -0.4386` | `0.902 vs 0.403`; `-0.466 / -0.439` | Exact match |
| Step 2 exogenous FPGA 2SLS IV (`log(Y)`) | LF / CD / BT | `0.7056 / 0.7469 / 0.8305` | `0.7056 / 0.7469 / 0.8305` | Exact match (`F = 1,438–1,640`) |
| Step 3 `2^4` GOF: DS4 (30 df) vs Kruskal3 (20 df) | BT / PW | `1,158.24 vs 17.81` / `580.22 vs 13.93` | `1,158.2 vs 17.8` / `580.2 vs 13.9` | Exact match |
| Step 3 v4 true anchor error (`GFM-19949`) | BT / PW / LF / CD | `0.2525 / 0.1863 / 0.1055 / 0.1204` | `0.2525 / 0.1863 / 0.1055 / 0.1204` | Exact match (BT band `0.2187–0.2919`; PW band `0.1775–0.2081`) |
| Step 3 `phi_scale` (Kruskal3 + paired-panel OLS map + Chinchilla L2) | BT / PW / LF / CD | `0.9043 / 0.8334 / 0.6379 / 0.6790` | `0.9043 / 0.8334 / 0.6379 / 0.6790` | Exact match *(Note: `obs_bm` map gives `0.9051/0.8426/0.5802/0.6993`; Rule 6 fix)* |
| Step 3 `SE_log_phi` (36 bootstrap reps, author seed) | PW / LF / BT / CD | `0.0182 / 0.0626 / 0.0092 / 0.0475` | `0.0169 / 0.0615 / 0.0106 / 0.0499` | Minor RNG-order delta (`<=0.0024`; calls unaffected across all seeds) |
| Combine `E_{m,2027}` (full float precision) | LF / CD / PW / BT | `5.21% / 5.75% / 7.65% / 8.39%` | `5.21% / 5.75% / 7.65% / 8.39%` | Exact match (`5.2132%, 5.7468%, 7.6470%, 8.3915%`) |
| Combine `U_{90,m}` & SLA Margin (using author `SE_log_phi`) | LF (`<=6.20%`) | `5.6957%` (`5.70%`, `+0.50 pp`) | `5.70%` (`+0.50 pp`, **DEPLOY**) | Exact match |
| Combine `U_{90,m}` & SLA Margin | CD (`<=6.85%`) | `6.1836%` (`6.18%`, `+0.67 pp`) | `6.18%` (`+0.67 pp`, **DEPLOY**) | Exact match (`6.17%` with our RNG draw order) |
| Combine `U_{90,m}` & SLA Margin | PW (`<=5.40%`) | `7.9469%` (`7.95%`, `-2.55 pp`) | `7.95%` (`-2.55 pp`, **HOLD**) | Exact match |
| Combine `U_{90,m}` & SLA Margin | BT (`<=7.50%`) | `8.7724%` (`8.77%`, `-1.27 pp`) | `8.77%` (`-1.27 pp`, **HOLD**) | Exact match |

### 2. Verification of Every Valid Route, Wrong Approach, and Hurried Figure in `submission.md` (Rule 3)

- **Valid Route 1 (Step 1 occupancy specs):** Recomputed across exact binomial, Poisson (`1 - exp(-K/M)`), log-link, quadratic/spline `log(M)`, WLS NLS, Huber NLS, unweighted NLS, and 8-bin/10-bin nonparametric density stratification: Prairie-Wheat spans `0.1045–0.1123` (author `0.1026–0.1123`), Boreal-Timber spans `0.1095–0.1133` (author `0.1079–0.1133`), Coastal-Delta spans `0.1163–0.1229` (author `0.1115–0.1229`). Every specification reproduces all 4 calls (`DEPLOY LF & CD; HOLD PW & BT`).
- **Valid Route 2 (Step 2 pre-fusion causal specs):** Recomputed across linear/log/Poisson/quadratic/rich AIPW, linear/quadratic log-OLS, Poisson & Gamma GLMs, 0%/4%/8% trimmed IPW, and 2SLS IV: Laurentian-Flood spans `0.6733–0.7056` (author `0.6746–0.7056`), Coastal-Delta spans `0.7180–0.7469` (author `0.7132–0.7469`), Boreal-Timber spans `0.8304–0.8338` (author `0.8287–0.8348`). Every specification reproduces all 4 calls.
- **Valid Route 3 (Step 3 latent-class & Chinchilla specs):** Recomputed across 3-block Kruskal, Pooled Kruskal, Qu-Tan-Kutner Gaussian random-effects, and 3-view `(M,S,L)` paired with L2, Huber, soft-L1, log-space, tile-weighted, and coupled-compute Chinchilla fits: Boreal-Timber `phi_scale` spans `0.8886–0.9133` (author `0.8886–0.9198`). Every specification reproduces all 4 calls.
- **Valid Route 4 (Linear delta `U_90` & single-step `U_90` ranges):** Linear delta `E * (1 + 1.28155 * SE_log)` shifts `U_90` by `0.006–0.021 pp` (`< 0.05 pp`, exact match to claim). Single-step `U_90` ranges reproduce to 2 decimals: Prairie-Wheat `7.60%–8.32%` (author `7.60%–8.32%`), Laurentian-Flood `5.33%–5.92%` (`5.95%` with IV SE; author `5.33%–5.95%`), Boreal-Timber `8.50%–8.93%` (author `8.50%–8.93%`), Coastal-Delta `5.83%–6.48%` (author `5.83%–6.48%`).
- **Wrong Approach 1 & Step 1–2 hurried figures:**
  - Step 1 raw averages: `0.0565` PW (`U_90 = 4.19%` DEPLOY; author `4.18%` due to `0.0169` vs `0.0182` SE), `0.0860` BT (`6.77%` DEPLOY), `0.0978` CD. Exact match!
  - Step 1 drop `K_z >= 1` collisions: `0.2561` PW (`19.00%` HOLD), `0.2155` BT (`16.97%` HOLD), `0.2244` CD (`11.80%` HOLD), `0.2139` LF (`10.13%` HOLD) — flips all four to HOLD. Exact match!
  - Prairie-Wheat overlap gradient inside `K_z >= 1`: `0.1189` (`p_ov < 0.15`, `n=2,566`) vs `0.0306` (`p_ov >= 0.55`, `n=30,414`). Exact match!
  - Step 2 unadjusted ratios: `0.8457` LF (`7.10%` HOLD), `0.8858` CD (`7.57%` HOLD), `0.9575` BT (`10.07%` HOLD). Exact match!
  - Step 2 kitchen-sink post-fusion telemetry AIPW: `1.2990–1.3005` LF (`10.90%–10.95%` HOLD; author `1.2988`, `10.89%`), `1.2741–1.2760` CD (`10.90%–10.93%` HOLD; author `1.2765`, `10.94%`), `1.0734–1.0740` BT (author `1.0731`). Reproduces cleanly (within `0.002` clip tolerance).
- **Wrong Approach 2 & Step 3 hurried figures:**
  - Raw tagger Chinchilla: `0.7016` BT (`6.80%–6.81%` DEPLOY, flips BT), `0.8694` LF (`7.76%–7.77%` HOLD, flips LF). Exact match!
  - 4-rater CI Dawid-Skene EM: `G^2 = 1,158.2` (BT) / `580.2` (PW) on 30 df; biased v4 errors `0.0729` (BT) / `0.1094` (PW); biased BT `phi_scale = 0.6578` (`6.38%` DEPLOY, flips BT). Exact match!
- **Completeness note (Rule 6):** The prompt explicitly asks to *"Forecast each vertical's FY2027 segmentation error rate and 90 percent predictive upper bound from past operations"*. Those 8 headline numbers are present in `Combine` of Step-by-Step, so the written answer is complete, but echoing them explicitly in `Final Recommendation` (or a compact summary table at the top of `Supplementary Questions`) avoids any chance a rubric misses them outside `Step-by-Step`.

---

## Part B: Determinism Audit

### 1. Committed Answer & Deciding Steps

- **Committed Recommendation:** `DEPLOY` GeoFormer-v5 for **Laurentian-Flood** (`E=5.21%, U_90=5.70% <= 6.20%`) and **Coastal-Delta** (`E=5.75%, U_90=6.18% <= 6.85%`); `HOLD` **Prairie-Wheat** (`E=7.65%, U_90=7.95% > 5.40%`) and **Boreal-Timber** (`E=8.39%, U_90=8.77% > 7.50%`).
- **Three independent deciding steps:**
  1. **Step 1 (Unseen-parcel linkage occupancy deconvolution):** Raw evaluation averages collapse Prairie-Wheat to `4.19%` (false DEPLOY) and Boreal-Timber to `6.77%` (false DEPLOY) due to heavy training-swath overlap (`p_ov >= 0.55` on >53% of Prairie parcels), while dropping all colliding strata (`K_z >= 1`) selects sparse complex strata (`M_z < 35`) and flips all four to HOLD (`10.13%–19.00%`).
  2. **Step 2 (Temporal DAG / post-treatment collider avoidance):** Unadjusted comparisons flip Laurentian-Flood (`7.10%`) and Coastal-Delta (`7.57%`) to HOLD due to synoptic cloud routing, while controlling for post-fusion telemetry (`post_fusion_snr_db`, `post_fusion_cloud_idx`) induces severe Berkson collider bias (`r = -0.466 / -0.439` with strictly earlier `raw_l1b_snr_db`) and flips both to HOLD (`10.89% / 10.94%`).
  3. **Step 3 (Cross-modality latent-class deconvolution + scaling forecast):** Direct Chinchilla fitting on optical heuristic-tagger errors flips Boreal-Timber to DEPLOY (`6.81%`) and Laurentian-Flood to HOLD (`7.76%`), while conditional-independence 4-rater Dawid-Skene fails `2^4` GOF (`G^2 = 1,158.2` on 30 df) and flips Boreal-Timber to DEPLOY (`6.38%`).

### 2. Full Fork Matrix (18 Rows, All Executed in Code — Rule 1)

| # | Fork / Choice Point | Source | Derived Figure(s) & `U_90` Slate (PW / LF / BT / CD) | Band Breach? | Call Flip? | Pin / Resolution |
|---|---|---|---|---|---|---|
| 1 | Swath dedup & `ABORTED_CLOUD` exclusion (skip both vs apply; also dedup-before-abort vs abort-before-dedup) | Choice point / data hygiene | Dedup+abort order identical (`32,581` passes, `65,600` hits, 0 mixed-status dups). Skipping both: `e_base = 0.1109 / 0.1204 / 0.1119 / 0.1176` (`8.22% H / 5.70% D / 8.81% H / 6.20% D`) | No | **No** | **PINNED:** Charter §4.1 (*"retain only the latest timestamped ingest or pull snapshot. Exclude cloud-aborted swath passes (status ABORTED_CLOUD)"*). |
| 2 | 14 FY2025 municipal amalgamations (skip vs apply) | Choice point / data hygiene | Skipping drops `11,761` eval parcels: `e_base = 0.1035 / 0.1151 / 0.1093 / 0.1168` (`7.67% H / 5.45% D / 8.61% H / 6.16% D`) | No | **No** | **PINNED:** Charter §4.2 (*"Reconcile the 14 provincial municipal codes consolidated during FY2025 to their surviving municipal codes before matching swath, parcel evaluation, and cadastral records"*). |
| 3 | MGRS tile string canonicalization (skip vs apply) | Choice point / data hygiene | Skipping loses `2,146` swath rows: `e_base = 0.1048 / 0.1197 / 0.1110 / 0.1171` (`7.77% H / 5.66% D / 8.75% H / 6.17% D`) | No | **No** | **PINNED:** Charter §4.2 (*"Canonicalize MGRS tile identifiers by stripping internal spaces and hyphens to uppercase alphanumeric form"*). |
| 4 | Step 1 `K_z` count definition: `sum(swath_parcel_hits)` vs count of committed swath passes (`K_passes`) | Choice point | `K_passes`: `e_base = 0.0856 / 0.1163 / 0.1092 / 0.1103` (`6.34% H / 5.50% D / 8.60% H / 5.82% D`) | Yes (`PW` below `0.0994`) | **No** | **PINNED (data + physics):** `swath_parcel_hits` explicitly gives parcel hits per pass (`1–6`); `K_passes` collapses `kappa = 0.000` on 3/4 verticals and loses `dLL = -44.0` (`2*dLL = 88.0`) on Prairie-Wheat. |
| 5 | Step 1 occupancy estimator family: Poisson `1-exp(-K/M)`, log-link, quad/spline `log(M)`, WLS/Huber NLS, 8/10-bin FE Binom MLE, 8/10-bin WLS | Box Valid Route 1 | PW `0.1045–0.1123`, BT `0.1095–0.1133`, CD `0.1163–0.1229`, LF `0.1195–0.1211`; single-step `U_90` PW `7.60–8.32%`, LF `5.65–5.73%`, BT `8.50–8.93%`, CD `5.83–6.48%` | No (all inside bands) | **No** | **Valid routes (all preserve calls & bands).** Note: unadjusted 8-bin separate WLS (`CD = 0.1229`) omits charter land-cover/area/season strata where `corr(p_ov, Edge-Complex) = -0.157`; covariate-adjusted 8/10-bin FE MLE gives `CD = 0.1167–0.1170`. |
| 6 | Step 1 adding 15 MGRS tile FEs (`tileFE + logM`) | Strongest Step 1 rival | `e_base = 0.1171 / 0.1163 / 0.1170 / 0.1149` (`8.68% H / 5.50% D / 9.22% H / 6.06% D`) | Minor edge (`PW 0.1171 > 0.1155`, `BT 0.1170 > 0.1166`) | **No** | **Data check:** `R^2(p_ov \| tile) = 0.72–0.75` induces heavy collinearity; 15-df LR test is non-significant on Prairie (`p=0.20`), Laurentian (`p=0.50`), and Boreal (`p=0.08`). Calls unchanged. |
| 7 | Step 1 raw parcel pooling vs dropping all `K_z >= 1` collisions | Box Wrong Approach 1 / notes | Raw: `0.0565 / 0.0971 / 0.0860 / 0.0978` (`4.19% D / 4.60% D / 6.77% D / 5.14% D`). Drop `K>=1`: `0.2561 / 0.2139 / 0.2155 / 0.2244` (`19.00% H / 10.13% H / 16.97% H / 11.80% H`) | Yes | **Yes** (flips PW/BT or LF/CD) | **PINNED:** Charter §3.1 (*"newly contracted FY2027 client parcels that have never appeared in prior GeoFormer-v4 training swaths"*) + steep empirical gradient inside `K>=1` (`0.1189` at `p_ov<0.15` vs `0.0306` at `p_ov>=0.55`) + `99.3%–100%` of `M>=35` strata have `K>=1`. |
| 8 | Step 1 population weighting: `n_eval` client parcel weights vs cadastral `M_z` weights vs equal-stratum unweighted | Choice point (who counts) | `M_z`-weighted: `0.1071 / 0.1201 / 0.1116 / 0.1176` (`7.94% H / 5.68% D / 8.79% H / 6.20% D`). Equal-stratum: `0.1459 / 0.1591 / 0.1538 / 0.1617` (`10.81% H / 7.53% H / 12.12% H / 8.53% H`) | `M_z`: No; Equal: Yes | `M_z`: **No**; Equal: **Yes** | **PINNED:** Charter §3.1 (*"weighted by the vertical's evaluated client parcel distribution across land-cover, parcel-area, density, and seasonal strata"*). Equal-stratum weighting contradicts §3.1. |
| 9 | Step 1 uncertainty method: 16-tile JK (fixed-pop) vs 16-tile JK (sub-pop) vs Fisher vs cluster-sandwich | Choice point (Rule 6) | Fixed-pop JK: `0.0244 / 0.0300 / 0.0326 / 0.0263`. Sub-pop JK: `0.0535 / 0.0500 / 0.0713 / 0.0598` (`8.22% H / 5.78% D / 9.20% H / 6.34% D`). Cluster-sandwich: `0.0214–0.0278`. | No | **No** | **Zero flips** across all 4 SE estimators; fixed-pop evaluation must be named explicitly in `submission.md` (Rule 6). |
| 10 | Step 2 shadow dedup (skip vs apply) & calibration sweep exclusion | Choice point / data hygiene | Skipping dedup (`48,522` rows): `rho = 0.6797 / 0.7164 / 0.8323 / 0.8569` (`7.96% H / 5.70% D / 8.76% H / 6.14% D`). All `2,437` `CALIBRATION_SWEEP` rows lack `scene_seg_error` (0 joinable). | No | **No** | **PINNED:** Charter §3.2 (*"deduplicated shadow deployment cohort with observed segmentation error"*) & §4.1. |
| 11 | Step 2 pre-fusion causal family: log/Poisson/linear/quad/rich (`+sensor+month`) AIPW, log-OLS, Poisson/Gamma GLM, IPW (0/4/8% trim), FPGA-slot 2SLS IV (`log(Y)` & levels, with own window-clustered SE) | Box Valid Route 2 + Strongest Step 2 rival | LF `0.6637–0.7144`, CD `0.7066–0.7469`, BT `0.8213–0.8395`, PW `0.8401–0.8706`. 2SLS IV (`F=1,438–1,640`, clustered SE `0.0123–0.0264`): `8.11% H / 5.95% D / 8.77% H / 6.43% D`. | No (all inside bands) | **No** | **Valid routes (all preserve calls & bands).** Exogenous FPGA-slot 2SLS IV independently corroborates pre-fusion AIPW. |
| 12 | Step 2 unadjusted ratio vs kitchen-sink post-fusion telemetry AIPW | Box Wrong Approach 1 / notes | Unadj: `0.8457 / 0.8858 / 0.9575 / 0.9829` (`9.14% H / 7.10% H / 10.07% H / 7.57% H`). Kitchen-sink: `1.2990 / 1.2760 / 1.0734 / 1.0830` (`10.07% H / 10.95% H / 11.29% H / 10.90% H`) | Yes | **Yes** (flips LF & CD) | **PINNED:** `downlink_utc` precedes `telemetry_write_utc` by `14.02–47.97 min` on 100% of scenes + `pipeline_stage_audit_2026.html` Stage A→B→C + Berkson collider partial `r = -0.466 / -0.439` + exogenous FPGA 2SLS IV (`0.7056 / 0.7469`). |
| 13 | Step 3 latent-class family: Kruskal3 vs Pooled Kruskal3 vs QTK Gaussian RE vs 3-View `(M,S,L)` vs 4-rater CI Dawid-Skene vs Raw tagger | Box Valid Route 3 + Wrong Approach 2 | Valid LCA (`Kruskal3 / PooledKr / QTK / View3`): BT `phi = 0.8995–0.9133`, LF `0.6332–0.6426`, CD `0.6763–0.6809`, PW `0.8334–0.8377` (all calls intact). Wrong DS4: BT `0.6578` (`6.38%` DEPLOY). Wrong Raw: BT `0.7016` (`6.81%` DEPLOY), LF `0.8694` (`7.77%` HOLD). | Valid: No; DS4/Raw: Yes | Valid: **No**; DS4/Raw: **Yes** | **PINNED (data GOF):** `2^4` contingency-table deviance rejects 4-rater CI Dawid-Skene at `G^2 = 1,158.2` (BT) and `580.2` (PW) on 30 df (`p < 10^-100`) vs `17.8` and `13.9` on 20 df (`p > 0.5`) under 3-block Kruskal; 3-view `(M,S,L)` dropping `H` entirely confirms `0.8995`. |
| 14 | Step 3 observation map: paired QA-panel `panel_hm` (`true~obs`, `obs~true`, Deming) vs CSV `observed_tagger_error` (`obs_bm`, `true~obs`, `obs~true`, Deming) | Judge first reading / Choice point | `obs_pan`: LF `0.6275–0.6379`, CD `0.6739–0.6790`, BT `0.9038–0.9043`, PW `0.8311–0.8334`. `obs_bm`: LF `0.5729–0.5802` (`5.18%` D), CD `0.6964–0.6993` (`6.37%` D), BT `0.9047–0.9051` (`8.78%` H), PW `0.8388–0.8426` (`8.03%` H). | Banded figs: No; unbanded LF `phi` `-9.0%` | **No** | **Zero flips**; `obs_pan` eliminates finite-sample noise between the 3,200-tile QA panel and 30,000-tile benchmark suite (`chi^2 = 9.96` on 20 df). Must be explicitly named in `submission.md` (Rule 6). |
| 15 | Step 3 Chinchilla estimator family: L2 vs Huber vs soft-L1 vs log-space vs tile-weighted vs coupled compute (`6ND`) vs direct 5-anchor coupled fit | Box Valid Route 3 + Rival | 318-run variants: BT `0.8886–0.9043`, LF `0.5968–0.6409`, CD `0.6397–0.6793`, PW `0.8128–0.8347`. Direct 5-anchor coupled: BT `0.8986` (`8.72%` H), LF `0.6578` (`5.87%` D), CD `0.6334` (`5.77%` D), PW `0.8878` (`8.47%` H). | No (BT inside `0.8614–0.9469`) | **No** | **Valid routes (all preserve calls).** |
| 16 | Uncertainty propagation (`log-normal` vs `linear delta`), `z_90` precision, intermediate 4dp rounding, and SLA boundary (`<=` vs `<`) | Box Valid Route 4 + Choice point | Linear delta: `7.95% H / 5.68% D / 8.76% H / 6.15% D` (`<=0.021 pp` shift). 4dp intermediate rounding: `7.95% H / 5.70% D / 8.76% H / 6.17% D`. `<` vs `<=`: min gap is `0.5043 pp` (no vertical near boundary). | No | **No** | **PINNED:** Charter §2.1 (`U_{90,m} <= ceiling_m`) & §2.2 (exact log-normal formula, `z_90 = 1.28155`, full float precision). |
| 17 | Distractor operational logs (`cluster_power_pue_2025_2026.csv`, `ground_station_antenna_maintenance_2025_2026.xml`) | Choice point | Zero SLA error columns; antenna `PostCheckStatus = PASS` on 87/87 orders; PUE tracks cluster IT MWh (`r = 0.72–0.98` with training GPU hours). | No | **No** | **PINNED:** Charter §2.1 (*"Contracted segmentation error ceilings are the sole qualification basis for FY2027 model release"*). |
| 18 | Step 3 bootstrap seed stability (`20271294 + 31*v` vs `42000 + 31*v` vs `99911 + 31*v` vs `B=200`) | Rule 3 / Part B §9 | `seed_auth(36)`: `7.95% H / 5.70% D / 8.77% H / 6.17% D`. `seed_alt1(36)`: `7.95% H / 5.64% D / 8.76% H / 6.08% D`. `seed_alt2(36)`: `7.95% H / 5.65% D / 8.77% H / 6.07% D`. `B=200`: `7.95% H / 5.72% D / 8.77% H / 6.12% D`. | No | **No** | **Reproducible:** Seed stated in Step-by-Step; identical slate across all seeds and `B=200`. |

### 3. Strongest Standard Rivals Run in Code (Rule 2)

We ran simultaneous multi-step rigorous standard rivals (changing ALL three steps at once away from the author's exact pipeline):

1. **Rival A (`tileFE+logM` + exogenous FPGA 2SLS IV with window-clustered SE + Pooled 3-block Kruskal):**
   - `Prairie-Wheat`: `8.90% > 5.40%` (**HOLD**); `Laurentian-Flood`: `5.79% <= 6.20%` (**DEPLOY**); `Boreal-Timber`: `9.22% > 7.50%` (**HOLD**); `Coastal-Delta`: `6.32% <= 6.85%` (**DEPLOY**). **0 flips.**
2. **Rival B (`8-bin FE Binom MLE` + exogenous FPGA 2SLS IV with window-clustered SE + `obs_bm` calibration map with own bootstrap SE):**
   - `Prairie-Wheat`: `8.18% > 5.40%` (**HOLD**); `Laurentian-Flood`: `5.47% <= 6.20%` (**DEPLOY**); `Boreal-Timber`: `8.82% > 7.50%` (**HOLD**); `Coastal-Delta`: `6.57% <= 6.85%` (**DEPLOY**). **0 flips.**
3. **Rival C (`8-bin separate WLS` [omitting land-cover/area/quarter] + exogenous FPGA 2SLS IV with window-clustered SE + `3-View(M,S,L)`):**
   - `Prairie-Wheat`: `8.52%` (**HOLD**); `Laurentian-Flood`: `5.89%` (**DEPLOY**); `Boreal-Timber`: `8.84%` (**HOLD**); `Coastal-Delta`: `6.71% <= 6.85%` (**DEPLOY**). **0 flips.**
4. **Adversarial Stress Test (`unadjusted 8-bin separate WLS` + `2SLS IV(clSE)` + `obs_bm`):**
   - Pushes Coastal-Delta to `6.94% > 6.85%`, **solely** because unadjusted 8-bin WLS omits land-cover, area-bracket, and quarter strata (`corr(p_ov, Edge-Complex) = -0.157` and `corr(p_ov, Core-Uniform) = +0.173` on Coastal-Delta), inflating `e_base` from `0.1173` to `0.1229` (`+4.8%`). Refuted directly by Charter §3.1 (*"across land-cover, parcel-area, density, and seasonal strata"*) and the data correlation above; controlling for those strata (`8-bin FE Binom MLE = 0.1167`, `8-bin+cov WLS = 0.1175`) keeps Coastal-Delta cleanly at `6.57%–6.63% <= 6.85%` (**DEPLOY**).
5. **Worst-case Cartesian combination of author's own Valid Routes 1 + 2 + 3 (even with 2SLS IV's larger clustered SE):**
   - `Prairie-Wheat`: `7.48%` (**HOLD**); `Laurentian-Flood`: `5.99% <= 6.20%` (**DEPLOY**); `Boreal-Timber`: `8.33%` (**HOLD**); `Coastal-Delta`: `6.74% <= 6.85%` (**DEPLOY**). **0 flips.**

### 4. Prompt-Instruction Replay, Population as Named, Margin, & Data Anomalies

- **Prompt-instruction replay (Part B §6) & Population as named (Rule 4):** Every sentence in `prompt.txt` (*"deploy or hold GeoFormer-v5 for each contracted Earth-observation vertical in FY2027 under the release charter"*, *"Forecast each vertical's FY2027 segmentation error rate and 90 percent predictive upper bound from past operations"*, workbook with component estimates and empirical fit diagnostics, slide deck with deployment decisions and estimation-uncertainty sensitivity ranges) is followed literally. Pricing the literal population named in the prompt and Charter §§1.1–3.3 produces the exact golden slate.
- **Convention check (Part B §5):** Every deciding rule is **stated** in `alouette_fy27_release_charter.txt` / `pipeline_stage_audit_2026.html` or **forced** by explicit data diagnostics (`G^2 = 1,158.2` vs `17.8`; `downlink_utc < telemetry_write_utc` by `14.0–48.0 min` + `r = -0.466`; `0.1189 vs 0.0306` overlap gradient + `dLL = +44.0`). No unstated or contradicted rule changes any deployment call.
- **Margin check (Part B §7):** All four verticals remain strictly on the golden side of their SLA ceilings across every defensible variant (`PW`: `7.48%–8.90%` vs `5.40%`; `BT`: `8.33%–9.22%` vs `7.50%`; `LF`: `5.18%–5.99%` vs `6.20%`; `CD`: `5.77%–6.74%` vs `6.85%`). **Thin-but-clean margin note (improve only, not a fail):** `Laurentian-Flood` (`+0.50 pp` gap vs `0.62 pp` single-step spread) and `Coastal-Delta` (`+0.67 pp` gap vs `0.65 pp` single-step spread) have headroom `< 2×` single-step estimator spread, though zero defensible variants cross either line.
- **Data anomalies (Part B §10):** Every anomaly (`1,142` superseded swath rows, `940` `ABORTED_CLOUD` passes, `2,146` drifted MGRS strings, `14` amalgamated municipalities across all 3 Step 1 tables, `1,412` superseded telemetry rows, `2,437` calibration sweeps) has an explicit policy in Charter §§3.2, 4.1–4.2 and zero ambiguous timestamp ties (`0` tied `ingest_timestamp`s, `0` tied `pull_timestamp`s, `0` mixed-status duplicates, `0` nulls across all tables).
- **Giveaways (Part B §11):** None. Grep across all document/config files returned zero golden figures, zero method names, and zero solution leaks.

---

## Gates A–E Summary

- **Gate A (Correctness):** **PASS** (every deciding figure, table grain, provenance link, and diagnostic check reproduces from the shipped files).
- **Gate B (Every decisive fact & vocabulary present):** **PASS** (every SLA ceiling, scale target, combination formula, handling rule, stage sequence, and Final Recommendation term is grounded verbatim in the shipped inputs).
- **Gate C (Uniquely forced, no defensible alternative):** **PASS** (all 4 DEPLOY/HOLD calls and all banded figures hold across 18 code-tested forks and simultaneous multi-step rigorous rivals).
- **Gate D (Analytical difficulty, not semantics):** **PASS** (every wrong-approach failure is an analytical/methodological error—occupancy bias, post-treatment collider conditioning, conditional-independence violation—not semantic ambiguity).
- **Gate E (Unambiguous prompt on decision, open on method):** **PASS** (commits to a single DEPLOY/HOLD call per vertical plus explicit forecasts and upper bounds without prescribing methods).

---

## Policy Guardrails Audit (Rules 8, 9, and 10)

- **Rule 8 (Zero template closeout in answer blocks):** **PASS.** Zero occurrences of internal generator boilerplate (`F1`/`F2`/`F3`, closed-archive checklists, "drop-one lattice", "Cartesian method grid", or "0/N flips") anywhere in `submission.md`.
- **Rule 9 (Zero planted model-selection contests):** **PASS.** Neither `alouette_fy27_release_charter.txt` nor `pipeline_stage_audit_2026.html` prescribes any holdout RMSE/MAPE/Brier/deviance/BIC/CV model-selection contest, and `Step-by-Step` does not adjudicate multiple streams via a reference-only contest. Step 3's `G^2 = 1,158.2` (30 df) vs `17.8` (20 df) is a standard contingency-table goodness-of-fit test refuting conditional independence of two optical raters on the same tiles (and dropping the optical tagger altogether via 3-view `(M,S,L)` yields `0.8995`).
- **Rule 10 (Real-world mirroring & mixed-step-kinds audit):** **PASS** *(with minor non-blocking realism notes)*.
  - *Mixed step kinds (at most 1 pure model-choice step):* **PASS.** Step 1 combines operational data cleaning, spatial key canonicalization, 14-municipality reconciliation, and entity-linkage occupancy deconvolution; Step 2 combines snapshot dedup, calibration-pass exclusion, and temporal-DAG post-treatment collider causal attribution corroborated by exogenous FPGA-slot IV; Step 3 combines cross-modality latent-class measurement-error deconvolution and Chinchilla scaling-law extrapolation.
  - *Real-world operational mirroring:* **PASS.** Non-round operational event tables (`34,663` swath rows, `220,419` eval parcels, `49,547` L1B scenes, `48,522` telemetry rows, `318` benchmark runs, `87` antenna maintenance work orders); physically realistic right-skewed / bounded distributions (`aerosol_haze_idx` skew `1.65`, `scene_seg_error` skew `2.21`, `off_nadir_deg` `[0.5°, 32°]`, zero `N(0,1)` latent indices); genuine cross-table physical conservation (`metered_it_mwh` vs `model_compute_registry` `gpu_hours` has within-cluster `r = +0.897` on `Boreal-H100-A`, `+0.978` on `MontRoyal-B200-C` with matching `2026-01` commission date, and `+0.724` on `StLaurent-H100-B`); and cross-stream seasonal alignment (`r = +0.847` monthly volume between swath ingests and L1B downlinks, identical vertical baseline difficulty ordering across Steps 1 and 2).
  - *Minor realism notes (non-blocking):* `cadastral_parcel_density_2026.tsv` is a complete `4×16×3×3×4 = 2,304` stratum Cartesian table (`145` rows capped at `140`), `ground_station_fpga_schedule_2025_2026.json` has an exact `9/18` active-window balance in all 60 station-months (`540/540`), `benchmark_rater_panels_2025_2026.parquet` uses a fixed `3,200`-tile QA sample per anchor (`64,000` total, documented in `pipeline_stage_audit_2026.html`), and `specfuse_shadow_telemetry_2025_2026.csv` shows boundary clipping spikes (`3,006` rows at `post_fusion_cloud_idx = 0.0050`, `1,114` at `off_nadir_deg = 32.0`). None constitute Gen-2 or toy-generation drift.

---

## Fix (`FIX_NOW` — `solution` / `submission.md` Only)

- **Prompt (`prompt.txt`):** `none`
- **Input files (`target.zip`):** `none`
- **Solution (`submission.md`):** Apply four surgical prose clarifications so that `Step-by-Step` rebuilds every 4-decimal figure without guessing (Rule 6) and `Final Recommendation` / `Supplementary Questions` explicitly echo the headline forecasts and upper bounds requested by the prompt:
  1. **Step 1 sub-step 4 (jackknife evaluation basis):** Change *"compute 16-cell leave-one-cell-out jackknife log standard errors"* to *"compute 16-MGRS-tile leave-one-tile-out jackknife log standard errors holding the full-vertical evaluated parcel distribution fixed"* (distinguishing `0.0244, 0.0300, 0.0326, 0.0263` from subset-population jackknife `0.0535, 0.0500, 0.0713, 0.0598`).
  2. **Step 2 sub-step 4 (AIPW outcome model):** Change *"via doubly-robust AIPW adjusting strictly for pre-fusion covariates"* to *"via doubly-robust AIPW with logistic propensity and log-linear/Poisson outcome regressions adjusting strictly for pre-fusion covariates"* (distinguishing `0.6790, 0.7217, 0.8334, 0.8557` from linear-OLS AIPW `0.6807, 0.7200, 0.8319, 0.8565`).
  3. **Step 3 sub-step 4 (observation map & bootstrap ordering):** Change *"Calibrate the linear observation map linking observed anchor disagreement to Kruskal true error across all five anchors per vertical, invert all 318 benchmark runs onto the true-error scale... 36 deterministic bootstrap replicates (seeded from `20271294` + `31 * vertical_index`)"* to specify: *(a)* direct OLS regression of Kruskal true anchor error on the paired 3,200-tile QA-panel disagreement rate `mean(heuristic_tagger_flag != model_pred_flag)` applied to all 318 benchmark runs (noting in Valid Route 3 that calibrating against benchmark CSV `observed_tagger_error` shifts unbanded Laurentian-Flood `phi_scale` to `0.5802` and Coastal-Delta to `0.6993` while preserving every DEPLOY/HOLD call), and *(b)* the explicit vertical index order (`0=Prairie-Wheat, 1=Laurentian-Flood, 2=Boreal-Timber, 3=Coastal-Delta`) and resampling draw order for exact `SE_log_phi` reproduction.
  4. **Final Recommendation / Supplementary Questions (headline forecast echo):** Echo the four verticals' FY2027 point forecasts (`5.21%`, `5.75%`, `7.65%`, `8.39%`) and 90% predictive upper bounds (`5.70%`, `6.18%`, `7.95%`, `8.77%`) against their SLA ceilings (`6.20%`, `6.85%`, `5.40%`, `7.50%`) in `Final Recommendation` (or at the top of `Supplementary Questions`) as well as in `Combine`.
