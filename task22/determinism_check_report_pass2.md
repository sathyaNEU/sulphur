# Holistic Audit v6 Determinism Report (Pre-Platform Pass 2): task22 (Architecture 15)

Date: 2026-12-13
Mode: determinism (Step 0, Part A, Part B, plus Gates A to E house supplement)
Workspace manifest MD5s:
- `prompt.txt`: `b471648bc94a8587e011cc7b40ad193e`
- `target.zip`: `ddd38f045cbd4c229882723d63f1a3d3`
- `submission.md`: `42d89731a8047c881cb6cd5df6fd70a4`
- Input files audited: 12 files under isolated workspace `inputs/target/` (no `generator/`, `golden/`, `DESIGN_NOTE.md`, `figures.json`, `runs/`, or earlier report read)

## Summary Verdict and Audit Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block band and rebuildability edits in `submission.md` only; zero prompt edits and zero input-pack edits required)
- **correctness:** `correct` (every headline figure, SE, 95% CI, component estimate, diagnostic, and decision rule reproduces cleanly from the 12 shipped input files)
- **figures_checked:** 58 (all 9 primary headline/component figures and SEs, 3 combine intervals, 18 diagnostic statistics, 20 listed valid-route pairs, and 16 wrong/hurried-approach figures)
- **mismatches:** 0 material mismatches on headline figures, SEs, or decision; minor rebuildability/band items documented under Fix (textbook y-lags-only AB2/FOD-GMM on Inland Forest lands 30.9 MWh/yr below the stated band floor; 1-stage FWL PC(X) k=2 on Regional-Hub lands 0.004 above the stated band ceiling; Step-by-Step omits two exact implementation details needed to rebuild to 0.1 without deduction)
- **decision_reproduces:** `yes` (`HOLD_BASELINE`, `E_2028 = 1,794.3 MWh/yr`, 95% CI `[1,682.6, 1,913.4]` strictly inside `[1,450.0, 2,250.0]` MWh/yr)
- **determinism:** `pinned` (every answer-changing rival is refuted by quoted prompt/directive text and decisive data diagnostics; 1,080 of 1,080 cross-route consistent pairings certify `HOLD_BASELINE` with minimum cushions `+142.7` / `+235.2` MWh/yr under estimator-specific SEs)
- **unpinned_forks:** none that move the call; 2 minor band-only forks that preserve `HOLD_BASELINE` (`AB2(y-lags only)` Forest `2,048.8` vs band floor `2,079.7`, and `1-stage FWL PC(X) k=2` Regional-Hub `1.2933` vs band ceiling `1.289`)
- **giveaways:** `none` (zero golden figures, zero method/rank/estimator names in `prompt.txt` or any of the 12 shipped input files; all action-vocabulary terms present in `bto_2028_adequacy_standard.pdf` and `bto_2028_adequacy_plan.xlsx`)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions Answers, Step-by-Step Solution (labelled Independent step 1, Independent step 2, Independent step 3, Combine), and Alternative Answers / Paths are all populated with concrete computed values.
2. **Inputs belong to this task:** PASS. All 12 shipped files belong to Baltijos Tinklo Operavimas AB (BTO), Lithuania FY2028 grid reliability adequacy certification under Directive `BTO-REL-2028-09`:
   - `bto_2028_adequacy_standard.pdf` (Directive `BTO-REL-2028-09`, effective 1 June 2026, archive cutoff 15 June 2026)
   - `bto_2028_adequacy_plan.xlsx` (4 sheets: `01_2028_Load_Additions`, `02_2028_DER_Targets`, `03_Distribution_Reference`, `04_Statutory_Deadband`)
   - `gridpulse_migration_release_note.txt` (`CHG-2023-0701-GP4`, 1 July 2023 00:00 UTC cutover)
   - `bto_asset_registry.sqlite` (`feeders`: 2,400; `substations`: 160; `buses_110kv`: 96; `schema_cutover_log`: 2)
   - `feeder_annual_outages_2021_2025.csv` (12,000 rows), `county_winter_weather_2021_2025.tsv` (12,000 rows)
   - `substation_weekly_der_outages_2022_2025.csv` (30,720 rows), `der_inverter_reverse_flow_2022_2025.jsonl` (9,867 lines)
   - `grid_110kv_bus_contingency_2021_2025.csv` (24,000 rows), `grid_110kv_intertie_topology.xml` (190 tie-lines, 96 buses)
   - Out-of-scope distractors explicitly excluded by Directive Section 1: `nordbalt_hvdc_market_flows_2022_2025.json` (1,461 daily rows), `vilnius_kaunas_chp_district_heating_2022_2025.xlsx` (192 plant-months)

---

## Part A: Solution Correctness (Independent Derivation vs Author Blocks)

### A.1 ETL and Archive Conformation Verification

All three disjoint operational archives conform with zero unmatched IDs, zero duplicates, and zero missing values:
- **Step 1:** 12,000 feeder-year rows (2,400 feeders x 5 years, 1,200 `BALTIC_COASTAL` + 1,200 `INLAND_FOREST`); 4,800 pre-cutover 2021-2022 `DMS-Legacy` `kWh` rows divided by 1,000; 1-to-1 join to 12,000 rows of `county_winter_weather_2021_2025.tsv` with 0 county mismatches.
- **Step 2:** 30,720 weekly substation rows (11,520 pre-2023-07 `DMS-Legacy` `kWh` rows divided by 1,000), rolled up across 4 weekly periods per month (summing energy, averaging `weather_load_idx` per Directive Section 2) into 7,680 balanced substation-months (160 substations: 80 `INDUSTRIAL_RING`, 80 `REGIONAL_HUB` x 48 months). `der_inverter_reverse_flow_2022_2025.jsonl` has 9,867 lines (7,680 `rev_seq=1` + 2,187 `rev_seq=2`); selecting maximum `rev_seq` drops 2,187 superseded provisional records and leaves 7,680 `SETTLED` rows (identical to filtering `settlement_status == SETTLED` or latest `posted_utc`).
- **Step 3:** 190 undirected physical tie-lines in `grid_110kv_intertie_topology.xml` (0 self-loops, 0 parallel lines, 100% matched to 96 canonical buses), row-normalized symmetric admittance matrix `W` (`max_eig = 1.0`, `min_eig = -1.0`). 24,000 bus contingency snapshots (12,480 `DMS-Legacy` Europe/Vilnius rows converted to UTC + 11,520 `GridPulse v4` UTC rows -> 250 balanced 96-bus UTC snapshots). Scheduled 2028 bus load additions across 96 buses sum to `429.998 MW` (`430.0 MW` rounded).

### A.2 Primary Deciding Figures Comparison

| Item | Independent Code Value | Author Value | Status |
|---|---|---|---|
| Final Verdict | `HOLD_BASELINE` | `HOLD_BASELINE` | Exact match |
| Projected `E_2028` (MWh/yr) | `1,794.29` (SE `58.83`, RSE `3.28%`) | `1,794.3` (SE `58.8`, RSE `3.28%`) | Exact match |
| Log-Delta 95% CI (MWh/yr) | `[1,682.6, 1,913.4]` (`+232.6` / `+336.6`) | `[1,682.6, 1,913.4]` (`+232.6` / `+336.6`) | Exact match |
| Linear-Delta 95% CI (MWh/yr) | `[1,679.0, 1,909.6]` | `[1,679.0, 1,909.6]` | Exact match |
| 1.50x SE Log-Delta 95% CI | `[1,629.4, 1,975.9]` | `[1,629.4, 1,975.9]` | Exact match |
| Step 1 `phi` (Coast / Forest) | `0.6518` / `0.6012` | `0.652` / `0.601` | Exact match |
| Step 1 `C_coast` (MWh/yr) | `3,105.42` (SE `202.2`-`205.2`) | `3,105.4` (SE `204.8`) | Exact match |
| Step 1 `C_forest` (MWh/yr) | `2,285.13` (SE `158.1`-`160.8`) | `2,285.1` (SE `160.8`) | Exact match |
| Step 1 `F_carry` | `1.8984` (SE `0.0434`) | `1.8984` (SE `0.0434`) | Exact match |
| Step 2 local slopes (Ring / Hub) | `0.39291` / `0.27778` | `0.3929` / `0.2778` | Exact match |
| Step 2 `m_ring` | `1.3929` (SE `0.0221`) | `1.393` (SE `0.0221`) | Exact match |
| Step 2 `m_hub` | `1.2500` (SE `0.0195`) | `1.250` (SE `0.0195`) | Exact match |
| Step 2 `m_DER` | `1.3286` (SE `0.0150`) | `1.3286` (SE `0.0150`) | Exact match |
| Step 3 `rho`, `lambda`, `beta_L` | `0.6390` (SE `0.0066`), `0.5575` (SE `0.0099`), `0.5941` | `0.6390` (SE `0.0066`), `0.5575` (SE `0.0098`), `0.5941` | Exact match |
| Step 3 `M_net` | `2.7699` (SE `0.0506`) | `2.770` (SE `0.0506`) | Exact match |
| Step 3 `T_2028` (MWh/yr) | `711.39` (SE `14.67`; `255.4` dir + `455.9` spill) | `711.4` (SE `14.67`; `255.4` + `455.9`) | Exact match |

### A.3 Verification of Step-by-Step Sub-Claims, Hurried Figures, and Alternatives Box

1. **Step 1 sub-claims and routes:**
   - **Dynamic Within-FE OLS:** `phi = 0.3998 / 0.3395` (author `0.400 / 0.340`), `within-R^2 = 0.4410 / 0.4185` (`0.441 / 0.418`), `C = 1,429.3 / 962.1` (exact), calm 2022-2024 Coastal 2024 in-sample RMSE `1.534 vs 1.604` (author `1.536 vs 1.609`), strict 2021-2023-trained 2024 OOS Coastal RMSE `2.441 vs 2.387` (exact), lagged-weather differenced-residual orthogonality mean `|z| = 7.29` (exact; AB2 `|z| = 0.25`, exact).
   - **FD-OLS:** `342.1 / 113.5` (exact), `|z| = 14.68` (exact).
   - **Pooled OLS:** `6,095.9 / 4,854.0` (exact), `|z| = 8.58` (exact).
   - **`freezing_rain_hours` DL-OLS (T=2 2024-2025 TWFE with lags 0..3 + `w_icing` + `peak_gust`):** `0.0 / 259.3` (exact).
   - **Valid routes:** Canonical single-IV Anderson-Hsiao `3,323.2 / 2,109.7` (exact); Weather-augmented AH `3,209.6 / 2,173.6` (exact); Exogenous weather-lag Diff-IV (`w_{t-1}, w_{t-2}`) `3,082.6 / 2,229.0` (exact); Blundell-Bond 2-step System GMM `3,195.6 / 2,310.2` (author `3,232.8 / 2,324.0`, inside bands); Kiviet LSDVC `3,166.7 / 2,320.8` (author `3,285.2 / 2,319.7`, inside bands); FOD-GMM with weather block `3,229.0 / 2,269.2` (author `3,024.9 / 2,206.7`, inside bands); 2024-2025 weather-lag difference IRF `3,207.5 / 2,370.1` (author `3,349.1 / 2,356.3`, inside bands).
   - **Band-floor nuance (`FIX_NOW`):** Standard textbook y-lags-only Arellano-Bond 2-step Diff-GMM (`y_{t-2}, y_{t-3}` GMM IVs + `dw_t`, without block-diagonal lagged-weather IVs) yields `3,291.3 / 2,048.8` under `S_innov` (`3,269.5 / 2,081.0` under `S_raw`), and y-lags-only FOD-GMM yields `3,289.9 / 2,051.2`. Both preserve `HOLD_BASELINE` cleanly (`E_2028 = 1,786.3`), yet Forest `2,048.8` sits `30.9 MWh/yr` below the stated band floor `2,079.7`.

2. **Step 2 sub-claims and routes:**
   - **Two-way demeaned `X` singular values:** `123.5, 98.1, 12.3, 11.9` (exact).
   - **TWFE + County x Month FE:** `R^2_within = 0.667` (exact), `m = 2.641 / 2.367` (author `2.640 / 2.367`), residual SVs `228.0 / 27.1 / 23.7` (exact), `CD_abs = 449.4` (exact), `Pesaran scaled LM = 1,450.1` (author `1,449.9`), `IC_p2(0) = 2.099` (exact).
   - **Under-specified / wrong routes:** Rank-1 IFE `2.641 / 2.359` (`SV1 = 27.5`, `IC_p2 = 0.431`, exact); Rank-2 IFE `2.558 / 2.170` (`SV1 = 35.3`, `IC_p2 = 0.433`, exact); 1-PC X-purging `2.508 / 2.213` (exact); 1-shot 3-PC subtraction `2.516 / 2.260` (author `2.528 / 2.270`); Pesaran CCEP global `2.627 / 2.363` (exact; county CCEP `2.638 / 2.369`, class CCEP `2.626 / 2.364`).
   - **Valid routes:** Bai IFE `r=3` (`1.393 / 1.250`, `IC_p2 = -0.146`, `SV1 = 15.4`, `CD_abs = 94.4`, `LM = 6.94`, exact), `r=4` (`1.394 / 1.248`, `IC_p2 = -0.092`, exact), `r=5` (`1.395 / 1.246`, exact), `r=6` (`1.393 / 1.243`), exact global-demeaned `tw(X*I_c)` `r=3` (`1.402 / 1.242`), separate-class `N=80` IFE (`1.398 / 1.244`), Unit-FE-only IFE (`IC_p2` uniquely selects `r=4` -> `1.402 / 1.245`), County-demeaned `r=3` (`1.395 / 1.251`, exact), small-penalty debiased nuclear-norm (`lam = 8.5` top-3 subspace debiased -> `1.405 / 1.280`; iterative debiasing converges in 2 steps to `1.393 / 1.250`, exact), 2-stage FWL `PC(X) k=2` (`1.402 / 1.244` or `1.392 / 1.251`, author `1.407 / 1.247`), Huber `r=3` (`1.402 / 1.247`, author `1.401 / 1.247`), 2023-2025 sub-period `r=3` (`1.381 / 1.241`, exact).
   - **Band-ceiling nuance (`FIX_NOW`):** 1-stage FWL `PC(X) k=2` yields `1.367 / 1.281` under `tw(X*I_c)` (inside band) and `1.353 / 1.293` under `tw(X)*I_c` (`m_hub = 1.2933`, `0.004` above `1.289`; leaves `SV1 = 228.0` unremoved in residual error, preserving `HOLD_BASELINE` at `m_DER = 1.326`).

3. **Step 3 sub-claims and routes:**
   - **Non-spatial Bus-FE OLS:** `R^2_within = 0.504` (exact), `1.000 / 288.9` (exact), `RLM_lag = 3,610.3` (exact), `RLM_err = 539.2` (exact), `WX` spillover `|t| = 27.53` (`27.15` HC1, `20.65` snapshot-clustered; author `26.3`), 2-hop `W^2 X |z| = 5.13` (exact).
   - **Pure SEM-MLE:** `lambda = 0.922` (exact), `1.000 / 211.3` (exact).
   - **Plain Concentrated SAR-MLE (`lambda = 0`):** `rho = 0.8079` (exact), `M_net = 5.206` (exact), `T_2028 = 1,292.2` (exact), `corr(e, We) = 0.3536` (exact), `LM_err given SAR = 1,648.5` (exact; conditional `2,292.1`), `W^2 X |z| = 5.72` (exact).
   - **1-hop SDM-MLE:** `M_net = 6.053` (exact via `(beta_L + theta_L) / ((1 - rho) * beta_L)`), `T_2028 = 1,469.7` (exact).
   - **Spatial-Lag OLS:** `12.410 / 3,009.0` (exact), `W^2 X |z| = 8.04` (exact).
   - **Valid routes:** Lee-Yu SAC-MLE (`2.770 / 711.4`, exact), 2-way FE SAC-MLE (`2.750 / 706.2`, exact), exact Lee-Yu 2-way FE (`2.782 / 714.5`), GS2SLS 2-hop (`2.757 / 708.3`, exact), GS2SLS 3-hop (`2.753 / 707.4`, exact), GS2SLS-GLS (`2.771 / 711.7`, author `2.791 / 716.2`), 2-step Spatial GMM (`2.781 / 715.4`, author `2.754 / 707.9`), Spatial LIML (`2.755 / 707.8`, exact), 2-way FE GS2SLS/GLS/GMM/LIML (`2.777-2.793 / 712.9-718.6`). Every single valid Step 3 route sits strictly inside `[2.684, 2.856]` and `[689.3, 733.4]`.

---

## Part B: Determinism Stress-Test

### B.1 Committed Answer and Deciding Steps

- **Committed answer:** `HOLD_BASELINE` (`E_2028 = 1,794.3`, 95% CI `[1,682.6, 1,913.4]` vs statutory `[1,450.0, 2,250.0]` MWh/yr).
- **Three independent deciding steps:**
  1. Step 1 (Distribution carryover): separating true AR(1) post-storm persistence (`0.652 / 0.601` -> `3,105.4 / 2,285.1`) from Nickell-biased TWFE (`1,429.3 / 962.1`), FD-OLS (`342.1 / 113.5`), Pooled OLS (`6,095.9 / 4,854.0`), and decoupled `freezing_rain_hours` DL-OLS (`0.0 / 259.3`).
  2. Step 2 (Substation DER severity): isolating the local substation-specific DER slope (`1.393 / 1.250`) from shared cross-substation synoptic confounding captured by TWFE/County x Month FE (`2.641 / 2.367`), Pesaran CCEP (`2.627 / 2.363`), Rank-1/2 IFE (`2.641 / 2.359`, `2.558 / 2.170`), 1-PC X-purging (`2.508 / 2.213`), and 1-shot 3-PC (`2.516 / 2.260`).
  3. Step 3 (110 kV meshed transmission cascades): separating structural load-induced cascade coupling (`rho = 0.6390`, `M_net = 2.770`, `T_2028 = 711.4`) from shared corridor error autocorrelation (`lambda = 0.5575`), avoiding Non-spatial OLS (`1.000 / 288.9`), Pure SEM (`1.000 / 211.3`), Plain SAR-MLE (`5.206 / 1,292.2`), 1-hop SDM-MLE (`6.053 / 1,469.7`), and Spatial-Lag OLS (`12.410 / 3,009.0`).

### B.2 Comprehensive Fork List (24 Rows, All Run in Code)

| # | Category / Step | Fork / Rival Specification | Computed Figures | Leaves Band? | Call (`HOLD_BASELINE`?) | Pin / Refutation Status |
|---|---|---|---|---|---|---|
| 1 | Step 1: Estimator (wrong) | Dynamic TWFE OLS (2022-2025) | `1,429.3 / 962.1` -> `E=1,321.9` | Yes | Flips (`RELEASE_STANDBY`) | **Pinned (standard practice + data):** Nickell short-panel bias; lagged-weather orth `|z| = 7.29` (vs AB2 `0.25`); strict 2024 OOS RMSE `2.441 vs 2.387`. |
| 2 | Step 1: Estimator (wrong) | FD-OLS / Pooled OLS | `342.1 / 113.5` / `6,095.9 / 4,854.0` | Yes | Flips (`RELEASE` / `MANDATE`) | **Pinned (standard practice + data):** FD endogeneity `|z| = 14.68`; POLS unobserved heterogeneity `|z| = 8.58`. |
| 3 | Step 1: Proxy bypass (wrong) | `freezing_rain_hours` T=2 TWFE DL-OLS | `0.0 / 259.3` -> `E=986.0` | Yes | Flips (`RELEASE_STANDBY`) | **Pinned (Directive Sec 2 + data):** Directive pins "excess 2025 outage energy shock (in MWh above each feeder's 2022-2024 pre-storm outage baseline)"; 2025 CS `corr(excess_25, fr_25) = -0.031 / -0.013`; `b_fr` insignificant/negative under year FE. |
| 4 | Step 1: Estimator (valid, strong rival) | Textbook y-lags-only AB2 (`y_{t-2}, y_{t-3}` + `dw_t`) | `3,291.3 / 2,048.8` (`S_in`), `3,269.5 / 2,081.0` (`S_raw`) | Forest `-30.9` under `S_in` | **Holds** (`E=1,786.3`, `HOLD_BASELINE`) | **Band-only `FIX_NOW`:** Valid textbook AB2; widen Forest band floor `2,079.7 -> 2,040.0`. |
| 5 | Step 1: Estimator (valid) | BB2 System GMM / Kiviet LSDVC / FOD-GMM(+w) / AH / WxIV / w-IRF | Coast `3,082.6-3,384.7`, Forest `2,109.7-2,370.1` | No | **Holds** (`HOLD_BASELINE`) | Consistent dynamic-panel family; all land inside bands. |
| 6 | Step 1: Shock definition | Raw excess `S_raw` (`Y_25 - mean_22-24`) vs `S_2124` vs `S_pos` vs `S_innov` | `S_raw`: `3,085.1 / 2,323.2`; `S_2124`: `3,079.5 / 2,348.2`; `S_pos`: `3,105.7 / 2,340.2` | No | **Holds** (`HOLD_BASELINE`) | All four shock definitions sit well inside `[2,929.5, 3,433.0]` / `[2,079.7, 2,487.3]`. |
| 7 | Step 1: Sample window & controls | Calm 2021-2024 AB2 / County x Year FE / +`peak_gust`+`fr_hours` / AR(2) | Calm: `3,161.7 / 2,175.5`; CtyxYr: `3,089.7 / 2,303.1`; +gust+fr: `3,117.7 / 2,283.3`; AR(2) `t=-0.36 / +0.79` | No | **Holds** (`HOLD_BASELINE`) | Invariant to sample window, county-year FE, and extra weather controls; AR(2) rejected (`|t| < 0.8`). |
| 8 | Step 2: Estimator (wrong) | Additive TWFE / TWFE + County x Month FE | `2.635 / 2.362` and `2.641 / 2.367` -> `E=3,399` | Yes | Flips (`MANDATE_EXPANSION`) | **Pinned (Prompt + Directive Sec 2 + data):** Prompt & PDF pin "local substation-specific interconnections rather than system-wide export swings"; `X_tw` carries 2 massive shared factors (`SV = 123.5, 98.1`), residual `SV1 = 228.0`, `CD_abs = 449.4`, `LM = 1,450.1`, `IC_p2(0) = 2.099`. |
| 9 | Step 2: Estimator (wrong) | Pesaran CCEP (global / county / class / 2-class) & CCE-MG | Pooled `2.626-2.638 / 2.363-2.371`; MG `2.492-2.504 / 2.229-2.246` | Yes | Flips (`MANDATE_EXPANSION`) | **Pinned (Prompt + Directive Sec 2 + data):** Cross-sectional averages fail to span heterogeneous zero-mean interactive loadings, leaving synoptic confounding intact. |
| 10 | Step 2: Partial-rank / 1-shot (wrong) | Rank-1 IFE / Rank-2 IFE / 1-PC X-purge / 1-shot 3-PC | `r=1`: `2.641/2.359`; `r=2`: `2.558/2.170`; 1-PC: `2.508/2.213`; 1-shot: `2.516/2.260` | Yes | Flips (`MANDATE_EXPANSION`) | **Pinned (data diagnostics):** `r=1,2` leave residual `SV1 = 27.5 / 35.3` vs bulk edge `15.6`, `IC_p2 = 0.431 / 0.433` vs unique min `-0.146` at `r=3`; 1-shot does not minimize joint IFE objective (`SSE` huge). |
| 11 | Step 2: Missing control (wrong) | Bai IFE `r=3` omitting `weather_load_idx` | `2.600 / 2.343`, `IC_p2` picks `r=1` | Yes | Flips (`MANDATE_EXPANSION`) | **Pinned (Directive Sec 2 + data):** Directive Sec 2 explicitly mandates averaging `weather_load_idx` at monthly grain; `beta_w = 2.80` (`|t| > 150`), omitting inflates noise floor 4x (`SV2 = 59.5`). |
| 12 | Step 2: Factor rank ceiling (valid) | Over-specified Bai IFE `r = 4, 5, 6` | `r=4`: `1.394/1.248`; `r=5`: `1.395/1.246`; `r=6`: `1.393/1.243` | No | **Holds** (`HOLD_BASELINE`) | Robust above true rank 3; all strictly inside `[1.350, 1.436]` / `[1.211, 1.289]`. |
| 13 | Step 2: Demeaning / stratification (valid) | Global `tw(X*I_c)` / Class x Month FE / Separate-class `N=80` / Unit-FE-only (`IC_p2` picks `r=4`) / County-demeaned `r=3` | `1.402/1.242`; `1.393/1.249`; `1.398/1.244`; `1.402/1.245`; `1.395/1.251` | No | **Holds** (`HOLD_BASELINE`) | All five valid factor specifications sit squarely inside the bands. |
| 14 | Step 2: Alternative consistent (valid) | Small-penalty debiased NN (`lam=8.5`), iterative NN, 2-stage FWL `PC(X) k=2`, Huber `r=3`, 2023-2025 `r=3`, +`active_inverters` | `1.405/1.280`; `1.393/1.250`; `1.402/1.244`; `1.402/1.247`; `1.381/1.241`; `1.393/1.250` | No | **Holds** (`HOLD_BASELINE`) | Note: un-iterated large-penalty convex NN (`lam=22`, `1.862/1.687`) is unconverged (`Delta SSE = +668.6` vs Bai `r=3`), snapping to `1.393/1.250` in 2 debiasing steps. |
| 15 | Step 2: Strong rival (band-edge) | 1-stage FWL `PC(X) k=2` (`tw(X)*I_c` vs `tw(X*I_c)`) | `1.3528 / 1.2933` (`tw(X)*I_c`); `1.3665 / 1.2813` (`tw(X*I_c)`) | Hub `+0.004` under `tw(X)*I_c` | **Holds** (`m_DER=1.326`, `HOLD_BASELINE`) | **Band-only `FIX_NOW`:** Unbiased (though inefficient, leaves pure-Y `SV1=228`); widen Regional-Hub ceiling `1.289 -> 1.295`. |
| 16 | Step 3: Non-spatial / SEM (wrong) | Bus-FE OLS / Pure SEM-MLE | `1.000 / 288.9` and `1.000 / 211.3` (`lam=0.922`) | Yes | Flips (`RELEASE_STANDBY`) | **Pinned (Directive Sec 2 + data):** Anselin `RLM_lag = 3,610.3`, `RLM_err = 539.2`, reduced-form `WX |t| = 27.5`, 2-hop `W^2 X |z| = 5.13`. |
| 17 | Step 3: Single-channel SAR/SDM/OLS (wrong) | Plain SAR-MLE (`lam=0`) / 1-hop SDM-MLE / Spatial-Lag OLS | `5.206 / 1,292.2`; `6.053 / 1,469.7`; `12.410 / 3,009.0` | Yes | Flips (`MANDATE_EXPANSION`) | **Pinned (Directive Sec 2 + data):** Directive requires "isolating load-induced fault propagation across connected ties from shared corridor-wide operating disturbances"; Plain SAR leaves `corr(e, We) = 0.3536`, `LM_err | SAR = 1,648.5` (cond `2,292.1`), `W^2 X |z| = 5.72`; SDM omits `-rho*lam*W^2 Y`; Spatial-Lag OLS fails simultaneity (`W^2 X |z| = 8.04`). |
| 18 | Step 3: Missing control (wrong) | SAC-MLE omitting `storm_wind_idx` | `rho=0.709`, `lam=0.100`, `M=3.437`, `T=876.4` (`E=2,210.5`, `AUDIT_CEILING`) | Yes | Flips (`AUDIT_CEILING`) | **Pinned (standard practice + data):** `storm_wind_idx` is one of only 2 numeric covariates in the bus CSV with `t = 257.9` (`corr(Y,S) = 0.632`), explaining 73.6% of residual variance (`LR chi2 > 30,000`); omitting an observed exogenous covariate entering before `(I - rho W)^{-1}` misspecifies the SAC likelihood. |
| 19 | Step 3: Joint spatial MLE (valid) | Lee-Yu SAC-MLE / 2-way FE SAC-MLE / exact Lee-Yu 2-way FE | `2.770/711.4`; `2.750/706.2`; `2.782/714.5` | No | **Holds** (`HOLD_BASELINE`) | All inside `[2.684, 2.856]` / `[689.3, 733.4]`. |
| 20 | Step 3: Spatial IV/GMM/LIML (valid) | KP GS2SLS (2-hop, 3-hop, GLS, 2-way FE), 2-step Spatial GMM, Spatial LIML | `M`: `2.751-2.793`; `T`: `706.9-718.6` | No | **Holds** (`HOLD_BASELINE`) | All inside `[2.684, 2.856]` / `[689.3, 733.4]`. |
| 21 | Step 3: Topology & scalar vs vector | `1/reactance` `W` / binary `W` / exact `M_vec` (`2.785`) / scalar `T_430` (`707.6`) | `2.770/711.4`; `2.773/715.5`; `2.785/711.4`; `2.770/707.6` | No | **Holds** (`HOLD_BASELINE`) | All inside `[2.684, 2.856]` / `[689.3, 733.4]`. |
| 22 | Combine: CI formula & SE scaling | Linear-Delta vs Log-Delta vs 0.80x to 1.50x SE scaling | Lin `[1,679.0, 1,909.6]`; 1.50x Log `[1,629.4, 1,975.9]` | No | **Holds** (`HOLD_BASELINE`) | Strictly inside `[1,450.0, 2,250.0]` under all SE methods and 0.8x-1.5x scaling. |
| 23 | Scope / Distractors | Out-of-scope NordBalt HVDC & Vilnius/Kaunas CHP excluded | Excluded | No | **Holds** (`HOLD_BASELINE`) | **Pinned (Directive Sec 1):** Explicitly excludes bulk cross-border subsea exchanges and municipal thermal district heating. |
| 24 | Statutory constants | `E_dist_ref = 6,000.0`, `Y0 = 2.00`, weights `0.55 / 0.45`, shifts `2.00 / 1.80`, deadband `1,450-2,250` | Exact filed values | No | **Holds** (`HOLD_BASELINE`) | **Pinned (Directive Sec 1-2 + Plan XLSX):** Every constant is filed in `bto_2028_adequacy_plan.xlsx` and `bto_2028_adequacy_standard.pdf` ("held fixed as filed and never substituted"). |

### B.3 Prompt-Instruction Replay, Population as Named, Margin, Seeds, Anomalies, Giveaways

- **Prompt-instruction replay & population as named:** Every sentence of `prompt.txt` is followed literally:
  1. JSON filing for Ministry registry + CSV breakdown -> `bto_2028_adequacy_certification.json` and `bto_2028_reliability_components.csv`.
  2. One committed verdict against Lithuania's 1,450 to 2,250 MWh/yr statutory band -> `HOLD_BASELINE`, pricing all 2,400 operated 10 kV feeders, 160 operated 110/10 kV substations, and 96 operated 110 kV buses (excluding NordBalt HVDC and municipal CHP per Directive Section 1).
  3. "Planned 2028 substation DER additions are local substation-specific interconnections rather than system-wide export swings." -> Directly pins the local/idiosyncratic DER slope (`1.393 / 1.250`) alongside Directive Section 2 without leaking IFE, factor rank, PCA, or SVD.
  4. Workbook opening on verdict -> `bto_2028_adequacy_certification_model.xlsx` opening on `00 Adequacy Verdict`.
- **Margin robustness:** Across all **1,080** cross-route consistent pairings (`12 Step 1 x 9 Step 2 x 10 Step 3`), 100% certify `HOLD_BASELINE`. Minimum cushions with estimator-specific SEs are **`+142.7 MWh/yr`** above `1,450.0` (`LCB_95 = 1,592.7`) and **`+235.2 MWh/yr`** below `2,250.0` (`UCB_95 = 2,014.8`); under baseline SEs, **`+183.8` / `+268.1 MWh/yr`**. Not thin and never crosses either threshold.
- **Reproducibility / seeds:** All primary estimators (AB2 GMM, Bai IFE r=3, Joint SAC-MLE) are deterministic closed-form / convex or globally convergent optimizations. Testing Bai IFE `r=3` across 5 distinct random starts (`seed = 0, 7, 42, 123, 999`) converges to the identical global minimum (`b = 0.401574 / 0.268766` under `tw(XR), tw(XH)` and `0.39291 / 0.27778` under `tw(X)*I_c`, `SSE` identical to 1e-10).
- **Data anomalies:** All pre-cutover `kWh` units (4,800 feeder rows, 11,520 weekly substation rows), legacy asset codes, Europe/Vilnius timestamps (12,480 bus rows), and 2,187 superseded provisional JSONL postings (`rev_seq = 1`) have explicit, unambiguous resolution policies in `gridpulse_migration_release_note.txt` and `bto_asset_registry.sqlite`. Zero unhandled anomalies.
- **Giveaways and action vocabulary (Gate B & Part B.11):** Full text/XML/SQLite scan across all 12 files confirms ZERO leaks of golden answers, method names, factor ranks, or estimator names (the only substring match for `Bai` is Excel's default font `"Microsoft Yi Baiti"` inside `xl/theme/theme1.xml`). All action vocabulary terms (`HOLD_BASELINE`, `RELEASE_STANDBY`, `MANDATE_EXPANSION`, `AUDIT_FLOOR`, `AUDIT_CEILING`, `BTO-REL-2028-09`) appear directly in `bto_2028_adequacy_standard.pdf` and `bto_2028_adequacy_plan.xlsx`.
- **Gates A to E summary:** Gate A PASS (all figures reproduce; minor rebuildability clauses flagged under `FIX_NOW`); Gate B PASS (every constant, definition, and action term grounded in shipped files); Gate C PASS (decision uniquely forced across 1,080 valid pairings; 2 minor band widenings flagged under `FIX_NOW`); Gate D PASS (difficulty is purely econometric/analytical across 3 independent streams, zero semantic lottery); Gate E PASS (unambiguous call, units, basis, and deliverables; method left open).

---

## Fix (Exact Answer-Block Edits Only)

- **Where:** `solution` (`task22/submission.md`) ONLY. `prompt`: none. `input_files`: none.
- **Exact changes (`FIX_NOW`):**
  1. **Step 1 Inland Forest band floor (Supplementary Questions 1b + Step-by-Step Independent step 1 item 4):** Widen the Inland Forest band from `2,079.7 to 2,487.3` to `2,040.0 to 2,487.3` MWh/yr so canonical textbook y-lags-only Arellano-Bond 2-step Diff-GMM (`3,291.3 / 2,048.8` under `S_innov`) and y-lags-only FOD-GMM (`3,289.9 / 2,051.2`) sit cleanly inside the band (still `>1,075 MWh/yr` above Nickell-biased TWFE `962.1`), and add y-lags-only AB2 (`3,291.3 / 2,048.8`) to Valid routes item 1.
  2. **Step 2 Regional-Hub band ceiling (Supplementary Questions 2b + Step-by-Step Independent step 2 item 4):** Widen the Regional-Hub band from `1.211 to 1.289` to `1.211 to 1.295` so 1-stage FWL `PC(X) k=2` (`1.353 / 1.293` under `tw(X)*I_c`; `1.367 / 1.281` under `tw(X*I_c)`) sits cleanly inside the band (still `>0.87` below Rank-2 IFE `2.170`).
  3. **Step-by-Step rebuildability clauses (Rule 6):**
     - In Independent step 1 item 3, explicitly note that the primary AB2 instrument block includes strictly exogenous winter wind-icing lags `(w_t, w_{t-1}, w_{t-2})` alongside lagged `y` GMM instruments, and that the 2025 excess outage shock is extracted as the model-implied 2025 year-effect innovation above the 2022-2024 baseline (`6,882.3 / 5,810.0 MWh`; noting raw excess `6,837.2 / 5,906.8 MWh` yields `3,085.1 / 2,323.2 MWh/yr`, well inside both bands).
     - In Independent step 2 item 3, explicitly note that `der_export_index` is two-way demeaned before splitting by substation class (`tw(X)*I_c`, noting global-demeaned `tw(X*I_c)` gives `1.402 / 1.242` and separate-class `N=80` IFE gives `1.398 / 1.244`, all inside both bands); in Alternatives Valid routes item 2, note `lam = 8.5` top-3 subspace debiasing for the small-penalty nuclear-norm figure (`1.405 / 1.280`).
