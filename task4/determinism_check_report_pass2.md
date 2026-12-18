# Holistic Audit v6 — Pass 2 Determinism Report (`task4`)

- **Task**: `task4` — Alouette Geospatial AI Inc. FY2027 GeoFormer-v5 Production Rollout Qualification
- **Mode**: `determinism` (pre-platform pass; Step 0, Part A, Part B, Gates A–E, Policy Rules 1–10)
- **Workspace**: `/tmp/holistic-task4-determinism-wenu6a2w` (14 input files)
- **Manifest MD5s**:
  - `prompt.txt`: `a8f1d13b6d6b9b9a7a8e483865964bc3`
  - `target.zip`: `598f005d7887163095a860be3310c636`
  - `submission.md`: `aada16a63ccb896112d071b6a1a9c23b`

---

## Verdict & Audit Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` *(solution-block wording/rebuildability cleanup in `submission.md` only; zero changes to `prompt.txt` or `target.zip`)*
- **correctness**: `correct` *(all 4 deployment decisions, all 4 `E_2027` point forecasts, all 4 `U_90` upper bounds, all 12 component point estimates, all 4 v4 true anchor errors, all Step 1/2 SEs, and all operational cleaning counts and diagnostics reproduce to 4 decimal places / 0.01 pp; 3 minor wording/rebuildability defects in `submission.md` Alternatives #4 and Step 3 step 4)*
- **figures_checked**: `62` *(every deciding figure, component estimate, component SE, cleaning count, diagnostic statistic, valid-route bound, and wrong-approach flip figure across Final Recommendation, Supplementary Answers, Step-by-Step, Combine, and Alternatives)*
- **mismatches**: `0` on deciding figures/calls; `3` minor solution-block precision/rebuildability items:
  1. `submission.md` Alternatives #4 claims the identical rollout slate holds "across every full-sample estimator combination", yet stacking the author's own three extreme upper valid-route endpoints for Coastal-Delta (`8-bin` uncontrolled OLS `0.1229` from Alternatives #1 + `2SLS FPGA-IV` `0.7469` from Alternatives #2 + `obs_bm` `0.6993` from Alternatives #3) yields `U_90 = 6.91%` (with IV & `obs_bm` own SEs; `6.91%` Golden SE, `6.94%` IV SE) > `6.85%` (HOLD). Because `8-bin` OLS (`0.1229`) omits the three charter-named covariates (`landcover_class`, `area_bracket`, `quarter_label`) that are confounded with `p_ov` on Coastal-Delta (`Core-Uniform` `p_ov = 0.1925`, `err = 0.0688` vs `Edge-Complex` `p_ov = 0.1532`, `err = 0.1678`), including those strata reduces 8-bin stratification to `0.1153` (OLS) / `0.1167` (MLE), under which **0/252** simultaneous multi-step combinations flip (`Coastal-Delta max U_90 = 6.75% <= 6.85%`).
  2. `submission.md` Alternatives #4 lists Laurentian-Flood's single-step `U_90` sensitivity range as `5.33% to 6.01%`, which reflects `Coupled-Compute` (`0.5968` -> `5.33%`) but omits `obs_bm` (`0.5802`, explicitly cited in Alternatives #3), which gives `5.18%` (Golden SE) / `5.23%` (own bootstrap SE), still solidly DEPLOY (`<= 6.20%`).
  3. `submission.md` Step 3 item 4 specifies the exact bootstrap seed (`20271294 + 31 * vertical_index`) and draw order for `SE_log_phi` (`0.0169`, `0.0615`, `0.0106`, `0.0499`), but omits the 16-cell tuple ordering passed to `rng.multinomial` and the exact algebraic spectral-moment formula; independent implementations of "three-block spectral moments" from the prose alone produce `0.0153 / 0.0663 / 0.0114 / 0.0456` (3-view binary moments) or `0.0173 / 0.0665 / 0.0108 / 0.0431` (4×2×2 tensor SVD), shifting `U_90` by `±0.03 pp` (`LF 5.73%`, `CD 6.15%`) with zero effect on any call or band. Similarly, Step 2 item 3 omits the 1% propensity trim used to obtain kitchen-sink AIPW `1.2988` (`1.3040` untrimmed at `1e-4` clip; both flip LF to HOLD at `> 10.9%`).
- **decision_reproduces**: `yes` (`DEPLOY` Laurentian-Flood & Coastal-Delta; `HOLD` Prairie-Wheat & Boreal-Timber)
- **determinism**: `pinned`
- **unpinned_forks**: `none` *(0 defensible forks change any deployment call or push any graded figure outside its stated band)*
- **giveaways**: `none`

---

## Step 0: Pre-flight

- **Answer present**: PASS. Final Recommendation, Supplementary Questions, Step-by-Step (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives are complete with concrete computed figures.
- **Inputs belong to this task**: PASS. All 14 files under `inputs/` match Alouette Geospatial AI Inc., Release Standard `ALOUETTE-REL-2027-01` (`as_of_date = 2026-12-08`), the four Canadian verticals (`Prairie-Wheat`, `Laurentian-Flood`, `Boreal-Timber`, `Coastal-Delta`), and the exact row counts and schemas referenced.
- **Timestamp causality & as-of hygiene**: PASS. Every timestamp across all 14 files is `<= 2026-12-08`:
  - `v4_swath_ingest_ledger_2024_2026.csv`: `pass_date` `2024-04-01..2026-11-30`, `ingest_timestamp` `2024-04-02..2026-12-02`, `0` rows with `ingest_timestamp < pass_date`, `0` legacy municipal codes with `pass_date >= effective_date`, `0` timestamp ties per `swath_key`.
  - `l1b_raw_downlink_radiometry_2025_2026.tsv` + `specfuse_shadow_telemetry_2025_2026.csv` + `ground_station_fpga_schedule_2025_2026.json`: `0` rows with `downlink_utc` outside `[window_start_utc, window_end_utc]`, `0` station/sensor mismatches, `0` `calendar_month` mismatches, `telemetry_write_utc - downlink_utc` strictly in `[14.0167, 47.9667]` minutes (`0` negative), `pull_timestamp - telemetry_write_utc` strictly positive (`>= 15.2` min raw; `481.1..1678.9` min deduped), `0` timestamp ties per `scene_id`.
  - `model_compute_registry_2024_2026.jsonl`: `completed_date` `2024-04-03..2026-10-26`, 5 QA anchor checkpoints (`GFM-16662`, `GFM-17162`, `GFM-16164`, `GFM-17595`, `GFM-15054`) matching `benchmark_rater_panels_2025_2026.parquet` exactly.

---

## Part A: Solution Correctness (Independent Derivation vs Author)

### Deciding Figures Comparison (Derived from Shipped Files Before Comparing)

| Vertical | Component / Metric | Independently Derived | Author Value | Stated Band | Match |
|---|---|---:|---:|---|---|
| **Prairie-Wheat** | `e_base` (Binomial occ. MLE) | `0.107233` (`0.1072`) | `0.1072` | `0.0994–0.1155` | Exact |
| Prairie-Wheat | `SE_log_e` (16-tile fixed-pop JK) | `0.024390` (`0.0244`) | `0.0244` | — | Exact |
| Prairie-Wheat | `rho_pipe` (Pre-fusion Pois-AIPW) | `0.855685` (`0.8557`) | `0.8557` | — | Exact |
| Prairie-Wheat | `SE_log_rho` (IF log-SE) | `0.004499` (`0.0045`) | `0.0045` | — | Exact |
| Prairie-Wheat | `v4 true error` (3-block Kruskal MLE) | `0.186334` (`0.1863`) | `0.1863` | `0.1775–0.2081` | Exact |
| Prairie-Wheat | `phi_scale` (Kruskal+QA+Chinchilla) | `0.833392` (`0.8334`) | `0.8334` | — | Exact |
| Prairie-Wheat | `SE_log_phi` (Kruskal-EM B=150 / spec B=36) | `0.0172` / `0.0153–0.0173` | `0.0169` | — | Close (note 3) |
| **Prairie-Wheat** | **`E_2027` / `U_90` vs `5.40%` ceiling** | **`7.6470%` / `7.9469%` (HOLD)** | **`7.65%` / `7.95%` (HOLD)** | — | **Exact** |
| **Laurentian-Flood** | `e_base` (Binomial occ. MLE) | `0.120366` (`0.1204`) | `0.1204` | — | Exact |
| Laurentian-Flood | `SE_log_e` (16-tile fixed-pop JK) | `0.030006` (`0.0300`) | `0.0300` | — | Exact |
| Laurentian-Flood | `rho_pipe` (Pre-fusion Pois-AIPW) | `0.679019` (`0.6790`) | `0.6790` | `0.6543–0.7260` | Exact |
| Laurentian-Flood | `SE_log_rho` (IF log-SE) | `0.009421` (`0.0094`) | `0.0094` | — | Exact |
| Laurentian-Flood | `v4 true error` (3-block Kruskal MLE) | `0.105472` (`0.1055`) | `0.1055` | — | Exact |
| Laurentian-Flood | `phi_scale` (Kruskal+QA+Chinchilla) | `0.637896` (`0.6379`) | `0.6379` | — | Exact |
| Laurentian-Flood | `SE_log_phi` (Kruskal-EM B=150 / spec B=36) | `0.0612` / `0.0663–0.0665` | `0.0615` | — | Close (note 3) |
| **Laurentian-Flood** | **`E_2027` / `U_90` vs `6.20%` ceiling** | **`5.2136%` / `5.6961%` (DEPLOY)** | **`5.21%` / `5.70%` (DEPLOY)** | — | **Exact** |
| **Boreal-Timber** | `e_base` (Binomial occ. MLE) | `0.111345` (`0.1113`) | `0.1113` | `0.1046–0.1166` | Exact |
| Boreal-Timber | `SE_log_e` (16-tile fixed-pop JK) | `0.032621` (`0.0326`) | `0.0326` | — | Exact |
| Boreal-Timber | `rho_pipe` (Pre-fusion Pois-AIPW) | `0.833411` (`0.8334`) | `0.8334` | `0.8037–0.8598` | Exact |
| Boreal-Timber | `SE_log_rho` (IF log-SE) | `0.004802` (`0.0048`) | `0.0048` | — | Exact |
| Boreal-Timber | `v4 true error` (3-block Kruskal MLE) | `0.252505` (`0.2525`) | `0.2525` | `0.2187–0.2919` | Exact |
| Boreal-Timber | `phi_scale` (Kruskal+QA+Chinchilla) | `0.904291` (`0.9043`) | `0.9043` | `0.8614–0.9469` | Exact |
| Boreal-Timber | `SE_log_phi` (Kruskal-EM B=150 / spec B=36) | `0.0103` / `0.0108–0.0114` | `0.0106` | — | Close (note 3) |
| **Boreal-Timber** | **`E_2027` / `U_90` vs `7.50%` ceiling** | **`8.3915%` / `8.7723%` (HOLD)** | **`8.39%` / `8.77%` (HOLD)** | — | **Exact** |
| **Coastal-Delta** | `e_base` (Binomial occ. MLE) | `0.117269` (`0.1173`) | `0.1173` | `0.1080–0.1264` | Exact |
| Coastal-Delta | `SE_log_e` (16-tile fixed-pop JK) | `0.026258` (`0.0263`) | `0.0263` | — | Exact |
| Coastal-Delta | `rho_pipe` (Pre-fusion Pois-AIPW) | `0.721719` (`0.7217`) | `0.7217` | `0.6915–0.7685` | Exact |
| Coastal-Delta | `SE_log_rho` (IF log-SE) | `0.009336` (`0.0093`) | `0.0093` | — | Exact |
| Coastal-Delta | `v4 true error` (3-block Kruskal MLE) | `0.120377` (`0.1204`) | `0.1204` | — | Exact |
| Coastal-Delta | `phi_scale` (Kruskal+QA+Chinchilla) | `0.679035` (`0.6790`) | `0.6790` | — | Exact |
| Coastal-Delta | `SE_log_phi` (Kruskal-EM B=150 / spec B=36) | `0.0445` / `0.0431–0.0456` | `0.0499` | — | Close (note 3) |
| **Coastal-Delta** | **`E_2027` / `U_90` vs `6.85%` ceiling** | **`5.7470%` / `6.1838%` (DEPLOY)** | **`5.75%` / `6.18%` (DEPLOY)** | — | **Exact** |

*(Note: The numerical coincidences `BT rho_pipe = 0.8334` & `PW phi_scale = 0.8334`, `LF rho_pipe = 0.6790` & `CD phi_scale = 0.6790`, and `LF e_base = 0.1204` & `CD v4 true error = 0.1204` were independently verified from separate raw files as genuine numerical coincidences, not transcription errors.)*

### Internal Consistency & Diagnostic Verification (Part A Step 6)
- **Step 1 counts & diagnostics**: `34,663` raw rows, `2,145` drifted MGRS strings, `1,142` superseded rows removed, `940` `ABORTED_CLOUD` passes excluded, `32,581` committed passes, `65,600` parcel hits, `2,304` cadastral strata (`100%` matched), `220,419` evaluated parcels (`18,567` errors); raw averages `0.0565 / 0.0860 / 0.0978`, `K=0` deletion `0.2561 / 0.2155 / 0.2244`, PW overlap gradient `0.1189` (`p_ov < 0.15`) vs `0.0306` (`p_ov >= 0.55`) — **all exact**.
- **Step 2 counts & diagnostics**: `48,522` raw shadow rows, `1,412` superseded pulls, `49,547` L1B rows (`2,437` `CALIBRATION_SWEEP` excluded), `47,110` paired production scenes, `1,106` FPGA windows; `R^2(log Y)` on LF `0.9022` (kitchen-sink) vs `0.4032` (pre-fusion); partial `corr(A, raw_l1b_snr_db | shadow_telemetry)` `-0.4657` LF, `-0.4386` CD; unadjusted `0.8457 / 0.8858 / 0.9575`; kitchen-sink AIPW at 1% trim `1.2988 / 1.2763 / 1.0734` (author `1.2988 / 1.2765 / 1.0731`); 2SLS IV `0.7056 / 0.7469 / 0.8305` (first-stage `F = 1,438–1,640`, within-station covariate balance `|r| <= 0.014`, Hausman test `p = 0.12–0.79` confirming no unmeasured pre-fusion confounding) — **all exact**.
- **Step 3 counts & diagnostics**: `1,272` benchmark rows (`318` runs × 4 verticals), `64,000` tile reviews (`4 × 5 × 3,200`); 4-rater CI Dawid-Skene `G^2 = 1,158.2` BT / `580.2` PW (30 df), v4 errors `0.0729` BT / `0.1094` PW, BT `phi_scale = 0.6578`; raw tagger Chinchilla `0.7016` BT / `0.8694` LF; 3-block Kruskal MLE `G^2 = 17.8` BT / `13.9` PW (20 df); `obs_bm` sensitivity `0.5802` LF / `0.6993` CD; 5-anchor linear map `R^2 = 0.986–0.996` — **all exact**.
- **Distractors**: `cluster_power_pue_2025_2026.csv` (`corr = +0.0068` with benchmark error) and `ground_station_antenna_maintenance_2025_2026.xml` (`mean err 0.1325` on maint days vs `0.1337` non-maint days) are cleanly orthogonal to SLA error and excluded per Charter Section 2.1.
- **Wrong-approach flip figures**: Raw PW `4.18%` DEPLOY; `K=0` all 4 HOLD (`10.12%–18.98%`); kitchen-sink LF `10.90%` (author `10.89%`) & CD `10.94%` HOLD; raw tagger BT `6.81%` DEPLOY & LF `7.76%` HOLD; 4-rater CI DS BT `6.38%` DEPLOY — **all verified within 0.01 pp**.

---

## Part B: Determinism, Fork Battery (29 Rows), Strongest Rivals & Reproducibility

### Deciding Steps
Three genuinely independent analytical steps drive the four-vertical rollout slate:
1. **Step 1 (Linkage / occupancy deconvolution)**: separating unseen-parcel error from memorization overlap (`p_ov`) across cadastral strata without dropping dense `K_z >= 1` strata.
2. **Step 2 (Pre-fusion causal attribution)**: excluding Stage C post-treatment colliders (`post_fusion_snr_db`, `post_fusion_cloud_idx`) while adjusting for Stage A pre-fusion confounders (`raw_l1b_cloud_frac`, `raw_l1b_snr_db`, etc.), corroborated by exogenous FPGA-slot IV.
3. **Step 3 (Cross-modality latent-class deconvolution & scaling extrapolation)**: modeling correlated optical `(heuristic_tagger, model_pred)` errors against independent `sar_reviewer` and `lidar_thermal` modalities before fitting the 5-parameter Chinchilla scaling law.

### Fork List (29 Rows, All Executed in Code)

*(Columns show resulting `U_90` and call `D=DEPLOY / H=HOLD` against ceilings `LF 6.20%`, `CD 6.85%`, `PW 5.40%`, `BT 7.50%`, plus whether any graded component figure leaves its stated band and whether any call flips.)*

| # | Fork / Alternative | Source | Key Figure(s) | `U_90` Slate (`LF / CD / PW / BT`) | Band Left? | Call Flip? | Pin / Status |
|---|---|---|---|---|---|---|---|
| F01 | Baseline (Golden) | Author | Exact table above | `5.70(D) / 6.18(D) / 7.95(H) / 8.77(H)` | No | No | Reference |
| F02 | Step 1: Poisson occupancy `1 - exp(-K/M)` | Box valid #1 | `e`: PW `0.1069`, BT `0.1113`, CD `0.1173` | `5.70(D) / 6.19(D) / 7.92(H) / 8.77(H)` | No | No | Valid route |
| F03 | Step 1: Log-link + quadratic `log(M_z)` | Box valid #1 | `e`: PW `0.1071`, BT `0.1115`, CD `0.1170` | `5.69(D) / 6.17(D) / 7.94(H) / 8.78(H)` | No | No | Valid route |
| F04 | Step 1: Binomial-Normal Random-Tile GLMM | Strong rival | `e`: PW `0.1076`, BT `0.1122`, CD `0.1169` | `5.70(D) / 6.16(D) / 7.97(H) / 8.84(H)` | No | No | Valid route (within `0.0009` of golden) |
| F05 | Step 1: 8-bin `M_z` + landcover/area/qtr MLE | Box valid #1 | `e`: PW `0.1070`, BT `0.1119`, CD `0.1167` | `5.73(D) / 6.15(D) / 7.93(H) / 8.82(H)` | No | No | Valid route |
| F06 | Step 1: 8-bin uncontrolled OLS (omits LC/A/Q) | Box valid #1 | `e`: PW `0.1123`, BT `0.1129`, CD `0.1229` | `5.68(D) / 6.48(D) / 8.32(H) / 8.89(H)` | No | No | Single-step safe; omits Charter §3.1 strata (OVB on CD: `0.1229` vs `0.1153` w/ controls) |
| F07 | Step 1: 15-df unpenalized Tile Fixed Effects | Choice point | `e`: PW `0.1171`, BT `0.1170`, CD `0.1149` | `5.50(D) / 6.06(D) / 8.68(H) / 9.22(H)` | PW/BT slightly | No | Pinned by data: `R^2(tile->p_ov)=0.72–0.75`, LR test `p=0.195` PW / `0.495` LF; proper GLMM (F04) stays inside all bands |
| F08 | Step 1: Cadastral `M_z`-weighted (vs `n_eval`) | Choice point | `e`: PW `0.1071`, BT `0.1116`, CD `0.1176` | `5.68(D) / 6.20(D) / 7.94(H) / 8.79(H)` | No | No | Charter §3.1 pins `n_eval`; virtually identical |
| F09 | Step 1: Equal-stratum unweighted mean | Choice point | `e`: PW `0.1459`, LF `0.1591`, CD `0.1617` | `7.53(H) / 8.53(H) / 10.81(H) / 12.12(H)` | Yes | **LF, CD** | Pinned by Charter §3.1 ("weighted by the vertical's evaluated client parcel distribution") |
| F10 | Step 1: Cumulative `K_z(pass_date <= eval_date)` | Choice point | `e`: PW `0.0904`, BT `0.1040`, CD `0.1101` | `5.26(D) / 5.81(D) / 6.70(H) / 8.19(H)` | PW/BT | No | Pinned by data: flat 2025 vs 2026 error (`0.0559` vs `0.0571` PW) + full archive beats cum `K_z` by `2*dLL = +330` across all 4 verticals |
| F11 | Step 1: Skip ledger cleaning (dups/aborted/MGRS/muni) | Anomaly fork | `e`: PW `0.1045`, BT `0.1096`, CD `0.1169` | `5.64(D) / 6.16(D) / 7.74(H) / 8.63(H)` | No | No | Pinned by Charter §4.1–4.2; even uncleaned preserves call |
| F12 | Step 1: Drop-population 16-tile JK SE | Choice point | `SE_log_e`: `0.0500 / 0.0598 / 0.0535 / 0.0713` | `5.78(D) / 6.35(D) / 8.22(H) / 9.21(H)` | No | No | Charter §3.1 fixes vertical parcel distribution (Fisher `0.0173–0.0215` & tile-sandwich `0.0214–0.0278` match fixed-pop JK `0.0244–0.0326`) |
| F13 | Step 2: Pre-fusion AIPW + `sensor_id` + `month` | Choice point | `rho`: LF `0.6786`, CD `0.7221`, BT `0.8342` | `5.69(D) / 6.19(D) / 7.96(H) / 8.78(H)` | No | No | Valid route |
| F14 | Step 2: 2SLS FPGA-IV (`log Y`) w/ own HC1 SE | Box valid #2 | `rho`: LF `0.7056` (`SE 0.0260`), CD `0.7469` (`0.0236`) | `5.95(D) / 6.43(D) / 8.11(H) / 8.77(H)` | No | No | Valid route (window-clustered SE identical to 3dp) |
| F15 | Step 2: Control-function Poisson FPGA-IV (own SE) | Strong rival | `rho`: LF `0.7191`, CD `0.7356`, BT `0.8315` | `6.06(D) / 6.33(D) / 8.12(H) / 8.78(H)` | No | No | Valid route |
| F16 | Step 3: Qu-Tan-Kutner Gaussian RE + L2 | Box valid #3 | `phi`: BT `0.9218` (`v4 0.2762`), PW `v4 0.1863` | `5.70(D) / 6.17(D) / 7.95(H) / 8.94(H)` | No | No | Valid route |
| F17 | Step 3: 3-view `(M, S, L)` marginal MLE + L2 | Box valid #3 | `phi`: BT `0.8995` (`v4 0.2528`), PW `v4 0.1896` | `5.65(D) / 6.16(D) / 7.98(H) / 8.73(H)` | No | No | Valid route |
| F18 | Step 3: Kruskal + `obs_bm` map (own boot SE) | Box valid #3 | `phi`: LF `0.5802` (`SE 0.0691`), CD `0.6993` (`0.0460`) | `5.23(D) / 6.34(D) / 8.05(H) / 8.79(H)` | No | No | Valid route |
| F19 | Step 3: Coupled-compute Chinchilla `(N*D)^(-g)` | Box valid #3 | `phi`: BT `0.8886`, LF `0.5968`, CD `0.6397` | `5.33(D) / 5.83(D) / 7.75(H) / 8.62(H)` | No | No | Valid route |
| F20 | Combine: Linear delta-method `U_90` & 4dp rounding | Box valid #4 | Shifts `U_90 <= 0.02 pp` | `5.68(D) / 6.17(D) / 7.94(H) / 8.76(H)` | No | No | Valid route (Charter §2.2 pins `exp` & full float) |
| F21 | **Strongest simultaneous rival A**: GLMM + 2SLS IV (own SE) + `obs_bm` (own SE) | Multi-step rival | Combined all 3 steps | `5.46(D) / 6.58(D) / 8.24(H) / 8.85(H)` | No | No | **0/252 flips** across all strictly defensible combos |
| F22 | **Strongest simultaneous rival B**: 8-bin pure MLE + 2SLS IV (own SE) + `obs_bm` (own SE) | Multi-step rival | Combined all 3 steps | `5.44(D) / 6.72(D) / 8.46(H) / 8.94(H)` | No | No | **0/252 flips** (`CD max U_90 = 6.75%` w/ Golden `SE_phi`) |
| F23 | Extreme box corner: Uncontrolled 8-bin OLS (`0.1229`) + 2SLS IV (`0.7469`, own SE) + `obs_bm` (`0.6993`, own SE) | Box #1×#2×#3 | `CD E=6.42%, U_90=6.91%` (`6.94%` Golden `SE_phi`) | `5.45(D) / 6.91(H) / 8.60(H) / 8.90(H)` | No | **CD** | Pinned by F06 OVB + Charter §3.1 (omits LC/A/Q); triggers `FIX_NOW` wording fix in Alternatives #1 & #4 |
| F24 | Wrong: Raw evaluated parcel error | Box wrong #1 | `e`: PW `0.0565`, BT `0.0860`, CD `0.0978` | `4.60(D) / 5.16(D) / 4.18(D) / 6.78(D)` | Yes | **PW, BT** | Pinned: Charter §3.1 (unseen parcels) + intra-`K>=1` gradient `0.1189` vs `0.0306` |
| F25 | Wrong: Drop all `K_z >= 1` strata | Box wrong #1 | `e`: PW `0.2561`, BT `0.2155`, CD `0.2244` | `10.12(H) / 11.83(H) / 18.98(H) / 16.98(H)` | Yes | **LF, CD** | Pinned: `P(K>=1 | M>=35) = 99.4–100%` destroys dense strata support |
| F26 | Wrong: Unadjusted SpecFuse-v2 ratio | Notes (Step 2) | `rho`: LF `0.8457`, CD `0.8858`, BT `0.9575` | `7.09(H) / 7.59(H) / 9.13(H) / 10.08(H)` | Yes | **LF, CD** | Pinned: Charter §3.2 (causal effect) + synoptic cloud confounding + FPGA IV `0.7056` |
| F27 | Wrong: Kitchen-sink post-fusion AIPW | Box wrong #1 | `rho`: LF `1.2988`, CD `1.2763`, BT `1.0734` | `10.90(H) / 10.94(H) / 10.06(H) / 11.30(H)` | Yes | **LF, CD** | Pinned: Bulletin §2 + timestamps (`14–48 min` post-downlink) + Berkson `r = -0.466` + IV `0.7056` |
| F28 | Wrong: Direct raw tagger Chinchilla NLS | Box wrong #2 | `phi`: BT `0.7016`, LF `0.8694` | `7.76(H) / 7.08(H) / 7.49(H) / 6.81(D)` | Yes | **LF, CD, BT** | Pinned: Charter §3.3 (true error) + QA panels showing severe correlated optical tagger bias |
| F29 | Wrong: 4-rater CI Dawid-Skene EM | Box wrong #2 | `phi`: BT `0.6578` (`v4 0.0729`), PW `v4 0.1094` | `5.43(D) / 5.74(D) / 6.56(H) / 6.38(D)` | Yes | **BT** | Pinned: `2^4` GOF collapse `G^2 = 1,158.2` BT / `580.2` PW (30 df) vs `17.8` / `13.9` (20 df) Kruskal |

### Additional Part B Checks
- **Population as named (Rule 4)**: Charter §3.1 defines `e_base` weighted by evaluated client parcels (`n_eval`), §3.2 defines `rho_pipe` on the deduplicated shadow cohort with observed error (`47,110` scenes), and §3.3 defines `phi_scale` at `12.0B/96.0B` vs `1.8B/16.0B`. Pricing each literally yields the exact golden call.
- **Prompt-instruction replay (Part B.6)**: Every prompt directive ("deploy or hold GeoFormer-v5 for each contracted Earth-observation vertical in FY2027 under the release charter", "Forecast each vertical's FY2027 segmentation error rate and 90 percent predictive upper bound from past operations", "component estimates and empirical fit diagnostics in a spreadsheet", "short slide deck opening on the deployment decisions and estimation-uncertainty sensitivity ranges") is followed literally.
- **Margin (Part B.7)**: Golden headrooms are `+0.50 pp` (LF `5.70%` vs `6.20%`), `+0.67 pp` (CD `6.18%` vs `6.85%`), `-2.55 pp` (PW `7.95%` vs `5.40%`), and `-1.27 pp` (BT `8.77%` vs `7.50%`). Across all 252 strictly defensible simultaneous multi-step combinations (with each estimator's own SE), `0/252` flip (`LF max 6.09% <= 6.20%`, `CD max 6.75% <= 6.85%`, `PW min 7.69% > 5.40%`, `BT min 8.45% > 7.50%`).
- **Seed reproducibility (Part B.9 & Rule 3)**: Seed is stated (`default_rng(20271294 + 31 * v_idx)`). Rerun at two alternate seeds both at `B = 36` spectral (`1010101`, `9876543`) and `B = 150` full Kruskal-EM (`42`, `99991`):
  - `B = 36` spectral: Seed `20271294` -> `LF 5.73%(D), CD 6.15%(D), PW 7.94%(H), BT 8.78%(H)`; Seed `1010101` -> `LF 5.65%(D), CD 6.19%(D), PW 7.94%(H), BT 8.77%(H)`; Seed `9876543` -> `LF 5.77%(D), CD 6.20%(D), PW 7.95%(H), BT 8.77%(H)`.
  - `B = 150` Kruskal-EM: `SE_log_phi` spans `PW 0.0154–0.0176`, `LF 0.0612–0.0654`, `BT 0.0095–0.0103`, `CD 0.0352–0.0445`; identical calls across all seeds.

---

## Gates A–E & Policy Rules 8–10

- **Gate A (Correctness & grain)**: PASS. Every row grain (stratum-level swath hits, parcel-level evaluations, scene-level L1B/shadow telemetry, tile-level 4-rater QA panels, run-level benchmarks) is honored accurately; all 4 verticals' figures and diagnostics reproduce.
- **Gate B (All decisive facts present & vocabulary grounded)**: PASS. All SLA ceilings, scale targets, formula constants (`z_90 = 1.28155`), cleaning rules, and timestamps are in the 14 shipped files. Vocabulary sweep confirms every distinctive term in Final Recommendation (`Alouette`, `GeoFormer-v5`, `GeoFormer-v4`, all 4 verticals, `ALOUETTE-REL-2027-01`, `SpecFuse-v2`, `Level-1B`, `unseen-parcel`, `radiometry`, `DEPLOY`, `HOLD`) appears in the shipped inputs.
- **Gate C (Uniquely forced & margin-robust)**: PASS. Zero defensible alternatives flip any vertical (`0/252` simultaneous strictly defensible routes).
- **Gate D (Analytical hardness, not semantics)**: PASS. Every wrong approach fails on genuine empirical/statistical analysis (occupancy deconvolution, post-treatment collider bias, correlated-rater latent-class misspecification), never prompt semantics.
- **Gate E (Unambiguous prompt on goal, open on method)**: PASS. Prompt pins the decision, charter basis, target outputs, and deliverables without naming or leaking any estimation method.
- **Rule 8 (Zero template closeout in answer blocks)**: PASS. Regex scan of `submission.md` finds zero internal generator boilerplate (`F1/F2/F3`, "drop-one lattice", "Cartesian method grid", "0/N flips", closed-archive checklists).
- **Rule 9 (Zero planted model-selection contests)**: PASS. Neither `alouette_fy27_release_charter.txt` nor `pipeline_stage_audit_2026.html` nor any other input prescribes a holdout RMSE/MAPE/Brier/deviance/BIC/CV contest; Step 3's `G^2` goodness-of-fit test on the `2^4` panel tests the conditional-independence identifying assumption of Dawid-Skene directly on the observed contingency tables.
- **Rule 10 (Real-world mirroring & mixed-step-kinds audit)**: PASS. Covariates follow realistic skewed operational distributions (`aerosol_haze_idx` skew `+1.64`, `scene_seg_error` skew `+2.21`, `off_nadir_deg` skew `+0.75`, `raw_l1b_cloud_frac` `[0.01, 0.97]`), cross-table station/sensor/date/municipality/MGRS identities reconcile cleanly with domain-native mess (14 FY2025 municipal amalgamations, pre-Q1 2025 MGRS spacing/hyphen drift, restated pull snapshots, `ABORTED_CLOUD` passes, unscheduled L1B calibration sweeps), and the three independent steps mix genuinely distinct step kinds (Step 1: ETL/cleaning + probabilistic entity-linkage deconvolution; Step 2: timestamped causal attribution + exogenous FPGA IV; Step 3: cross-modality latent-class measurement error + scaling-law forecasting).

---

## Fix

- **Where**: `solution` (`submission.md` only). `prompt`: none. `input_files`: none.
- **Exact changes**:
  1. **Alternatives #1 & #4 (`submission.md`)**: In Alternatives #1, clarify that the 8-bin/10-bin nonparametric density stratification routes control for land-cover, parcel-area, and quarter per Release Standard Section 3.1 (giving Coastal-Delta `0.1115 to 0.1195` rather than the uncontrolled `0.1229` OLS intercept that omits those three confounded strata), OR narrow Alternatives #4's wording from "across every full-sample estimator combination" to "across every full-sample estimator combination controlling for all four charter strata (0/252 flips; max Coastal-Delta `U_90 = 6.75% <= 6.85%`)".
  2. **Alternatives #4 (`submission.md`)**: Update Laurentian-Flood's parenthetical single-step `U_90` sensitivity range from `5.33% to 6.01%` to `5.18% to 6.01%` (or note explicitly that `5.33% to 6.01%` uses paired QA-panel calibration and `obs_bm` extends the lower end to `5.18%` / `5.23%`, still DEPLOY).
  3. **Step 3 item 4 (`submission.md`)**: Either state the exact 16-cell tuple ordering passed to `rng.multinomial` and the algebraic 3-block spectral-moment estimator formula used for exact 4dp reproduction of `SE_log_phi` (`0.0169, 0.0615, 0.0106, 0.0499`), or note that alternate spectral/EM implementations and seeds produce `SE_log_phi` within `±0.005` (`±0.03 pp` on `U_90`, zero impact on any call or band). Optionally note the 1% propensity trim on Step 2's kitchen-sink diagnostic (`1.2988` trimmed vs `1.3040` untrimmed).
