# Determinism Audit Report — `ag_task14` (Pass 2, Holistic Audit v6 — Determinism Mode)

**Verdict:** DETERMINISTIC  
**Disposition:** APPROVE

## Audit Metadata & Workspace Manifest
- **Audit mode:** `determinism` (Pre-platform Holistic Audit v6 — Step 0, Part A, Part B; supplemented by Gates A–E)
- **Workspace:** `/tmp/holistic-ag_task14-determinism-9wdppz17`
- **Client text:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- **Manifest MD5 checksums:**
  - `prompt.txt`: `e9a46b8fb8f4ad4c195670b56ddb7da8`
  - `target.zip`: `cbc5cf61f7df8214e9b9150e7887e2a9`
  - `submission.md`: `eedd5417aaaf539c9749ee8d016d2be9`
- **Answer fields audited:** `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths` (`left_out_of_the_audit: []`, 13 input files)
- **Isolation:** Strict workspace-only audit (`audit_prompt.md`, `manifest.json`, `inputs/*`, and `guidelines/determinism_judge_system_prompt.md` Gates A–E); no build artifacts, generator scripts, golden zip, or Pass 1 report accessed. All derivations executed in `work/` under `python3 -I`.

---

## Audit Summary Lines
- **correctness:** `correct`
- **figures_checked:** 52 (all headline ratios, stage estimates, sub-drivers, diagnostic test statistics, ETL control totals, 6 valid routes, and 2 tempting wrong approaches independently derived from raw inputs)
- **mismatches:** `none` (every deciding figure, stage parameter, diagnostic statistic, and control total reproduces to reported precision; `G2_Firm_Capture_Yield` is `1.4646` from 4-dp display product `2.0447 * 0.7163 = 1.464619` vs `1.464668` unrounded, a `0.00007` 4th-decimal rounding boundary; Stage 3 empirical-transition NFXP yields `0.7148` with `0.01` Dirichlet smoothing and `0.7162` unsmoothed vs `0.7150` cited, all centered inside `[0.6913, 0.7414]`)
- **decision_reproduces:** `yes` (`COMMIT_REDUCED`, 200 MW firm block; `ACR_2029 = 1.0812` inside `[1.00, 1.15)`)
- **determinism:** `pinned`
- **unpinned_forks:** `none`
- **giveaways:** `none` (zero decisive figures, calls, or method names appear in governing documents, workbooks, SQLite notes, or `nordfjord_legacy_scada_etl.py`; all recommendation vocabulary is grounded in `term_sheet_nk_psh_2029.pdf` and `nordfjord_winter2029_contract_schedule.xlsx`)
- **template_closeout_wording:** `none` (zero template/closeout placeholders or boilerplate phrases in any answer block)

---

## Step 0: Pre-Flight
- **Answer present:** PASS. All four answer blocks (`Final recommendation`, 5 numbered `Answers to the supplementary questions`, `Step-by-step solution` labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`, and `Alternatives` with 6 valid routes and 2 tempting wrong approaches) contain concrete computed figures with zero template closeout wording.
- **Inputs belong to this task:** PASS. All 13 input files belong to Nordfjord Kraftsamband AS / Storevatn Pumped-Storage Station (NO5) / Winter 2028/29.

---

## Part A: Independent Derivation vs. Author's Answer (Gates A & B)

### 1. Conformation Control Totals & Raw Audit (`nordfjord_legacy_scada_etl.py` v4.1.2)
Independent execution of `nordfjord_legacy_scada_etl.py` plus raw file verification of JSONL/JSON/CSV/SQLite records confirms **6/6 structural checks PASS** and exact agreement on every control total:
- **Station daily (`conformed_station_daily.csv`):** 1,080 operating days (`915` active pumping days with `e_pump_mwh > 0`, `165` zero-pumping idle days with `e_pump_mwh == 0`; the 15 missing calendar days in 2025–2027 are June 11–15 each year, genuinely absent from raw `scada_tunnel_dispatch_envelopes_2025_2027.jsonl`); total pumping = `1,350,139.5215` MWh (author: `1,350,139.52`), total net output = `1,422,666.9989` MWh (author: `1,422,667.00`); `max |net_output - (e_gen + delta_storage)| = 4.55e-13`; smooth continuity across the `2026-07-01` `NK-SCADA-2025` to `NK-SCADA-2026B` cutover.
- **Statnett NO5 hourly (`conformed_statnett_hourly.csv`):** 26,280 hours (24 hours/day across all 1,095 calendar days), 0 NaNs.
- **Nord Pool NO5 reserve auctions (`conformed_reserve_auctions.csv`):** 14,400 `ACTIVE` `D+14_FINAL` `BIDDER_LOT` rows across 3,600 tenders (`1,200` auctions each for `N = 3, 4, 5`; 0 mismatched lot counts).
- **NO5 off-peak pumping prices (`conformed_offpeak_prices.csv`):** 26,280 hours; 7,200 flagged `is_winter_offpeak = 1` hours (Nov–Mar), conformed mean `P_pump_offpeak = 184.2987` NOK/MWh (author: `184.30`).
- **Turbine monthly panel (`conformed_turbine_panel.csv`):** 8,400 unit-months (24 reversible Francis units × 350 months; 12 `LOW_HEAD`, 12 `HIGH_HEAD`), 939 historical overhauls (550 `HIGH_HEAD`, 389 `LOW_HEAD`).
- **DST fold events:** 30 Europe/Oslo autumn clock fold timestamps aligned (`clock_stats.oslo_dst_fold_events = 30`).
- **Out-of-scope archives:** `vestland_salmon_bypass_flow_2027.csv`, `sogn_snowpack_lidar_transects_2027.csv`, and `vestland_grid_tariff_connection_fees_2028.xlsx` are 2027-only regional hydrology or regional distribution tariff tables explicitly outside Term Sheet NK-PSH-2029 Section 1.2 scope.

### 2. Deciding Figures Comparison Table

| Stage / Item | Deciding Quantity | Derived Value | Author Value | Stated Band (±3.5%) | Status |
|---|---|---:|---:|---|---|
| **Main Call** | Winter 2028/29 Commitment Band | **COMMIT_REDUCED (200 MW)** | **COMMIT_REDUCED (200 MW)** | `[1.00, 1.15)` | **AGREE** |
| **Combine** | `ACR_2029` | `1.08123` (`1.0812`) | `1.0812` | `[1.00, 1.15)` | **AGREE** |
| **Combine** | `G1_Energy_Spread_Cov` | `1.50941` (`1.5094`) | `1.5094` | `[1.35, 1.66)` | **AGREE** |
| **Combine** | `G2_Firm_Capture_Yield` | `1.46467` (4-dp prod `1.46462`) | `1.4646` | `[1.30, 1.58)` | **AGREE** |
| **Stage 1** | `eta_rt` (2SLS, active days) | `0.738210` | `0.7382` | `0.7124–0.7640` | **AGREE** |
| **Stage 1** | `E_nat` (at 420.0 m head, MWh/day) | `399.007` | `399.0` | `385.0–413.0` | **AGREE** |
| **Stage 1** | Gross pumping for 250.0 GWh (GWh) | `338.657` | `338.7` | `326.8–350.5` | **AGREE** |
| **Stage 1 Diag** | Weather OLS `eta_rt` / `R²` | `0.88001` / `0.93471` | `0.8800` / `0.9347` | — | **AGREE** |
| **Stage 1 Diag** | 5-fold CV RMSE (mod-5): OLS vs 2SLS | `152.96` vs `171.35` MWh | `153.0` vs `171.4` | — | **AGREE** |
| **Stage 1 Diag** | DWH `t` / First-stage `F` / Sargan `p` | `71.53` / `947.00` / `0.9504` | `71.53` / `947.0` / `0.9504` | — | **AGREE** |
| **Stage 1 Diag** | Idle-day aggregate HVDC exclusion `p` | `0.8148` (`n=165`, bivariate) | `0.8148` | — | **AGREE** |
| **Stage 2** | `E[C_(1:5)]` (NOK/MWh) | `376.833` | `376.83` | `363.6–390.0` | **AGREE** |
| **Stage 2** | Median peaker marginal cost (NOK/MWh) | `557.992` | `558.0` | `538.5–577.5` | **AGREE** |
| **Stage 2** | `P_pump_offpeak` (7,200 hrs, NOK/MWh) | `184.299` | `184.30` | exact mean | **AGREE** |
| **Stage 2** | `M_capture` | `2.04469` | `2.0447` | `1.9731–2.1162` | **AGREE** |
| **Stage 2 Diag** | Winning bid means: `N=3` vs `N=5` | `575.46` vs `477.40` | `575.46` vs `477.40` | — | **AGREE** |
| **Stage 2 Diag** | Raw bids KS (`N=3` vs `N=5`) | `D=0.1755`, `p=5.60e-61` | `D=0.1755`, `p=5.60e-61` | — | **AGREE** |
| **Stage 2 Diag** | GPV `[0.08, 0.88]` pseudo-cost KS | `D=0.0267`, `p=0.1501` | `D=0.0267`, `p=0.1501` | — | **AGREE** |
| **Stage 3** | `A_firm` (W29 Bellman steady state) | `0.716329` | `0.7163` | `0.6913–0.7414` | **AGREE** |
| **Stage 3** | Optimal monthly overhaul rate | `0.364682` | `0.3647` | `0.3519–0.3774` | **AGREE** |
| **Stage 3** | Steady-state mean wear state | `2.9735` | `2.974` | `2.869–3.078` | **AGREE** |
| **Stage 3** | Planned overhaul dt / Forced outage | `0.27716` / `0.00651` | `0.2772` / `0.0065` | — | **AGREE** |
| **Stage 3 Diag** | Panel Markov continuity `x(t+1)==next_x(t)` | `8,376 / 8,376` (`0` mismatches) | implicit panel | exact | **PASS** |
| **Stage 3 Diag** | Mean `dx` (`d=0`): `LOW_HEAD` / `HIGH_HEAD` | `0.5594` / `1.1214` | `0.5594` / `1.1214` | — | **AGREE** |
| **Stage 3 Diag** | Overhaul rate at `x in {6..10}`: LH vs HH | `0.4298` vs `0.2771` | `0.4298` vs `0.2771` | — | **AGREE** |
| **Stage 3 Diag** | Dynamic (`beta=0.96`) vs Myopic `2*DeltaLL` | `277.343` (`p < 1e-60`) | `277.34` | — | **AGREE** |
| **Stage 3 Diag** | Structural MLE `theta_1` / `RC` | `0.32683` / `10.82226` | `0.3268` / `10.8223` | — | **AGREE** |
| **Wrong 1** | OLS + `N=5` PAB + Fixed HH logit | `0.8800*2.5904*0.8488 = 1.9349` | `1.9349` (`COMMIT_FULL`) | — | **AGREE** |
| **Wrong 2** | Myopic (`beta=0`) logit scaled `5.4x` | `A_firm=0.5258`, `ACR=0.7936` | `0.5258`, `0.7936` (`DECLINE`) | — | **AGREE** |

### 3. Gate B Verification (Shipped-File Grounding & Vocabulary)
Every constant, formula, horizon, threshold, reset timing, baseline normalization, and decision term is explicitly present in `term_sheet_nk_psh_2029.pdf` and `nordfjord_winter2029_contract_schedule.xlsx`:
- Reference head `420.0 m`, target block `250.0 GWh`, active pumping days `E_pump,t > 0`, `Y_t = E_gen,t + Delta_Storage,t` (Sec 2.1; `Station_Parameters`).
- Uniform Marginal Clearing against `N = 5` competing thermal/peaker rivals, inframarginal clearing price `E[C_(1:5)]`, `P_pump_offpeak` mean across 7,200 `is_winter_offpeak = 1` hours (Sec 2.2; `Market_Assumptions`).
- Wear grid `x in {0..19}`, `beta = 0.96`, planned overhaul downtime `0.76` unit-month, forced outage `0.004 + 0.003*x` (empirically verified in SQLite: `d=0` OLS `0.004012 + 0.003004*x`, `d=1` identically `0.000000`), start-of-month reset `x_{t+1} = 0 + dx`, baseline `x = 0` normalized to zero incremental wear-penalty disutility, `lambda_hist = 1.0`, `lambda_W29 = 5.4` applied to incremental wear `x > 0`, W29 wear transition `(0.10, 0.35, 0.35, 0.20)` (Sec 2.3; `Overhaul_Schedule`).
- Multiplicative ratios `ACR_2029`, `G1_Energy_Spread_Cov`, `G2_Firm_Capture_Yield`, inclusive lower-bound hurdles (`1.15` / `1.00`, `1.66` / `1.35`, `1.58` / `1.30`), and exact action vocabulary `COMMIT_FULL` (320 MW), `COMMIT_REDUCED` (200 MW), `DECLINE_MERCHANT` (0 MW) (Sec 3.1; `Underwriting_Hurdles`).

---

## Part B: Determinism, Fork Battery (26 Rows), Margin & Reproducibility (Gates C–E)

### 1. Deciding Steps & Population-as-Named Check
- **Deciding steps:** (1) Isolating mechanical hydraulic efficiency `eta_rt` from unmeasured alpine inflow via HVDC-interconnector IV; (2) Inverting historical Pay-As-Bid bids to recover bidder-count-invariant peaker marginal costs under Winter 2028/29 Uniform Marginal Clearing (`E[C_(1:5)]`); (3) Estimating forward-looking Rust DDC overhaul parameters across `LOW_HEAD`/`HIGH_HEAD` cascades and solving the Winter 2028/29 Bellman equilibrium under escalated wear and `5.4x` penalty.
- **Population as named:** Prompt literally names Nordfjord Kraftsamband AS's Winter 2028/29 firm peak-shaving commitment band under its bilateral arbitrage coverage hurdles; Term Sheet Sec 1.1–1.2 defines Storevatn's five operational streams and excludes the three out-of-scope regional archives. Pricing the literally named population by the blocks' steps yields `ACR_2029 = 1.0812` (`COMMIT_REDUCED`), identical to the golden.

### 2. Full Fork Battery (26 Rows, All Computed in Code)

*(In the table below, `ACR_2029` evaluates the fork against baseline values for the other two stages unless a combined multi-stage rival is tested.)*

| # | Fork / Alternative | Source | Computed Figure | Leaves Band? | Resulting `ACR_2029` & Call | Pin / Ruling & Class |
|---|---|---|---|---|---|---|
| 1 | **S1 IV-1/2/3:** LIML / Fuller-1 / 2-Step HC GMM (3 HVDC cables) | Box valid 1 | `eta_rt = 0.7382 / 0.7384 / 0.7376` | No (`[0.7124, 0.7640]`) | `1.0803–1.0815` (**COMMIT_REDUCED**) | Valid route (reproduces author exactly) |
| 2 | **S1 IV-4/5/6:** 2SRI + `head²` / No-weather 2SLS (head+month) / Intercept-only 2SLS | Box valid 2 | `eta_rt = 0.7382 / 0.7375 / 0.7394` | No | `1.0802–1.0830` (**COMMIT_REDUCED**) | Valid route (reproduces author exactly) |
| 3 | **S1 Population:** Full sample (`n=1,080`, incl. 165 idle days) 2SLS vs Active (`n=915`) | Choice point | `eta_rt = 0.7435` (`E_nat = 394.4`) | No (`[0.7124, 0.7640]`, `[385, 413]`) | `1.0889` (**COMMIT_REDUCED**) | **Stated pin:** Sec 2.1 pins active pumping days (`E_pump,t > 0`); harmless even unpinned |
| 4 | **S1 Controls:** Adding extra Statnett covariates (`air_deg_c`, `wind`, `load`, or all 7 non-HVDC cols) | Choice point | `eta_rt = 0.7355–0.7385` | No | `1.0773–1.0816` (**COMMIT_REDUCED**) | Defensible neighbor; well inside band |
| 5 | **S1 Instruments & Era:** Single-cable IV (NSL/Skagerrak/NorNed), summed IV, or pre/post `2026-07-01` split | Choice point | `eta_rt = 0.7305–0.7434` | No | `1.0699–1.0889` (**COMMIT_REDUCED**) | Defensible robustness check; all inside band |
| 6 | **S1 Unit/Aggregation:** Daily SUM vs daily MEAN of hourly Statnett telemetry | Choice point | `eta_rt = 0.738210` (identical) | No | `1.0812` (**COMMIT_REDUCED**) | Exact linear scale invariance |
| 7 | **S1 Strongest Non-Structural Rival:** Weather-controlled OLS / Cubic-polynomial GAM (no IV) | Box wrong 1 / Rival | `eta_rt = 0.8800` (OLS) / `0.8768` (GAM) | **Yes** | `1.2889` / `1.2842` (**COMMIT_FULL**) | **Data pin (forced):** DWH `t = 71.53`, 1st-stage `F = 947.0`, Sargan `p = 0.9504`, idle-day HVDC exclusion `p = 0.8148` refute conditional exogeneity; omitted-variable bias error |
| 8 | **S1 Wrong Y:** Regressing `e_gen_mwh` only (omitting `delta_storage_mwh`) | Choice point | `2SLS = 0.5598`, `OLS = 0.6703` | **Yes** | `0.8199` (**DECLINE**) | **Stated pin:** Sec 2.1 defines `Y_t = E_gen,t + Delta_Storage,t` |
| 9 | **S2 GPV-1/2/3/4:** Silverman log-KDE / Scott 1.0x / Epanechnikov log-KDE / Bid-count-weighted (`3:4:5`, Scott 1.0x & `0.75*Scott`) | Box valid 3 | `M_capture = 2.0267 / 2.0300 / 2.0354–2.0379 / 2.0381–2.0516` | No (`[1.9731, 2.1162]`) | `1.0717–1.0849` (**COMMIT_REDUCED**) | Valid routes; all match author within rounding and sit inside band |
| 10 | **S2 GPV-5/6:** Parametric LogNormal & Gamma fits to inverted interior GPV quantiles (`[0.05, 0.90]` / `[0.08, 0.88]`) | Box valid 4 | `M_capture = 2.0702–2.0749` (LN) / `2.0296–2.0305` (Gamma) | No | `1.0732–1.0972` (**COMMIT_REDUCED**) | Valid routes; LogNormal RMSE `3.07`, Gamma RMSE `5.48` NOK/MWh |
| 11 | **S2 Rival (Winning-Bid-Only GPV):** Inverting winning bids `B_(1:N)` only (pooled across `N=3,4,5`) | Choice point / Rival | `E[C_(1:5)] = 378.35`, `M = 2.0529` | No | `1.0856` (**COMMIT_REDUCED**) | Independent order-statistic GPV confirms baseline |
| 12 | **S2 Space & Boundary Kernel:** Reflection-corrected level-space KDE (`0.75*Scott` / `1.0*Scott`) vs raw level-space KDE | Choice point | Reflection: `M = 2.0960 / 2.0990`; Raw level: `1.9804–2.0062` (renorm), `1.9554` (`1.0*Scott` clamp) | No (except biased raw `1.0*Scott` clamp `-0.018`) | `1.0340–1.1099` (**COMMIT_REDUCED**) | Raw level-space KDE leaks mass below `min(bids)=402.92`; boundary-corrected reflection KDE lands inside band; even biased clamp stays **COMMIT_REDUCED** |
| 13 | **S2 GPV Trim & Tail Quadrature:** `[0.001, 0.99]`, `[0.004, 0.96]` (renorm/clamp/lin-extrap), `[0.01, 0.95]`, `[0.02, 0.95]` & `[0.05, 0.95]` (clamped vs naive renorm) | Choice point | Proper tail/trim (`u_min<=0.01` or clamped): `M = 2.0145–2.1080`; Naive renorm dropping `u<0.02`/`0.05`: `2.1328` / `2.2423` | No (proper); **Yes** (naive renorm `u>=0.02/0.05`) | Proper: `1.0652–1.1146` (**COMMIT_REDUCED**); Naive `0.05` renorm: `1.1857` (**COMMIT_FULL**) | **Standard math pin:** `P(U_(1:5) < 0.05) = 1 - 0.95^5 = 22.6%` (`9.6%` for `0.02`); dropping left tail & renormalizing computes truncated `E[C_(1:5) | U_(1:5)>=u_min]`, not `E[C_(1:5)]` |
| 14 | **S2 Parametric Misspecification:** 2-param Weibull fit to inverted cost quantiles | Choice point | `E[C_(1:5)] = 355.09`, `M = 1.9267` | **Yes** | `1.0188` (**COMMIT_REDUCED**) | **Data pin:** Quantile RMSE `20.29` NOK/MWh (6.6× worse than LogNormal `3.07`, max err `60.68`); call still **COMMIT_REDUCED** |
| 15 | **S2 Strongest Non-Structural Rival:** Empirical `N=5` Pay-As-Bid winning bid mean (`477.40`) | Box wrong 1 / Rival | `M_capture = 2.5904` | **Yes** | `1.3698` (**COMMIT_FULL**) | **Stated + Data pin:** Sec 2.2 pins Uniform Marginal Clearing `E[C_(1:5)]`; KS `p = 5.60e-61` collapsing to `p = 0.1501` under GPV proves Pay-As-Bid shading |
| 16 | **S2 Denominator:** All-year hourly mean (`201.23`) or winter median (`184.73`) vs winter off-peak mean (`184.30`) | Choice point | All-year: `M = 1.8726`; Winter med: `2.0399` | **Yes** (all-year) / No (med) | `0.9902` (**DECLINE**) / `1.0787` (**COMMIT_REDUCED**) | **Stated pin:** Sec 2.2 explicitly defines `P_pump_offpeak` as mean across 7,200 `is_winter_offpeak = 1` hours |
| 17 | **S3 DDC-1/2/3:** Logit NFXP (`d=0` vs `all d` transitions) / Gaussian Probit DDC / Hotz-Miller CCP (lin/flex/emp) | Box valid 5 | `A_firm = 0.7163 / 0.7163 / 0.7168 / 0.7164–0.7169` | No (`[0.6913, 0.7414]`) | `1.0811–1.0821` (**COMMIT_REDUCED**) | Valid routes; tight 0.0006 spread across structural families (Probit scale-invariant) |
| 18 | **S3 DDC-4/5/6:** Empirical-transition NFXP / Chamberlain inv-var & count MD / `beta = 0.95` & `0.97` sensitivity | Box valid 6 | `A_firm = 0.7148–0.7162 / 0.7160–0.7164 / 0.7136–0.7191` | No | `1.0771–1.0854` (**COMMIT_REDUCED**) | Valid routes; `beta = 0.96` also explicitly stated in Sec 2.3 |
| 19 | **S3 Structural Neighbors:** Single-cascade NFXP (`LOW_HEAD` / `HIGH_HEAD` only), Quadratic wear disutility, Free-`beta` MLE (`beta_hat = 0.9794`) | Choice point | `A_firm = 0.7138 / 0.7181 / 0.7117 / 0.7217` | No | `1.0742–1.0893` (**COMMIT_REDUCED**) | All inside band; quadratic wear term `theta_2 = -0.0023` insignificant (`LR = 0.73, p = 0.392`) |
| 20 | **S3 Reset Timing:** End-of-month reset (`x_{t+1} = 0`) vs Start-of-month reset (`x_{t+1} = 0 + dx`) | Choice point | `A_firm = 0.7676` (both) / `0.7534` (W29 CF only) | **Yes** | `1.1586` (**COMMIT_FULL**) / `1.1372` | **Triple pin (Stated + Data):** Sec 2.3 & `Overhaul_Schedule` R9 state `x_{t+1} = 0 + dx`; data shows `d=1` `next_wear_state_x in {0,1,2}` (8,376/8,376 continuity) and EOM loses `6.35` LL (`2*DeltaLL = 12.71`) |
| 21 | **S3 Baseline `x=0` Scaling:** Scaling full `0.004 + 0.003*x` by `lambda_W29 = 5.4` vs incremental wear `x > 0` only | Choice point | `A_firm = 0.6873` (`OH = 0.4040`) | **Yes** (`-0.0040` below `0.6913`) | `1.0373` (**COMMIT_REDUCED**) | **Double stated pin:** Sec 2.3 ("zero incremental wear-penalty disutility" at `x=0`) & `Overhaul_Schedule` R8 ("Applies to incremental wear `x > 0`"); call still **COMMIT_REDUCED** |
| 22 | **S3 Strongest Non-Structural Rival A:** Fixed `HIGH_HEAD` (or pooled) logistic overhaul policy on W29 wear (no re-optimization) | Box wrong 1 / Rival | `A_firm = 0.8488` (HH) / `0.8390` (pool) | **Yes** | `1.2812` / `1.2664` (**COMMIT_FULL**) | **Stated + Data pin:** Sec 2.3 requires optimal forward-looking policy under W29 duty; slow-vs-fast identical-wear divergence (`0.4298` vs `0.2771`, `2*DeltaLL = 277.34`) refutes static policy |
| 23 | **S3 Strongest Non-Structural Rival B:** Myopic (`beta = 0`) logit scaled by `lambda_W29 = 5.4` | Box wrong 2 / Rival | `A_firm = 0.5258` (pool) / `0.5376` (HH) | **Yes** | `0.7936` / `0.8114` (**DECLINE_MERCHANT**) | **Stated + Data pin:** Sec 2.3 pins forward-looking optimization at `beta = 0.96`; dynamic vs myopic LR `2*DeltaLL = 277.34` (`p < 1e-60`) refutes `beta = 0` |
| 24 | **S3 Naive Historical Rival:** Unadjusted historical fleet / `HIGH_HEAD` availability | Rival | `A_firm = 0.9021` / `0.8858` | **Yes** | `1.3616` / `1.3371` (**COMMIT_FULL**) | **Stated pin:** Ignores W29 `+1.65` wear transition and `5.4x` penalty (Sec 2.3) |
| 25 | **Combined Naive Rival:** OLS (`0.8800`) × `N=5` PAB (`2.5904`) × Fixed HH logit (`0.8488`) | Box wrong 1 | `ACR_2029 = 1.9349` | **Yes** | `1.9349` (**COMMIT_FULL**) | Ruled out by all three stage pins above |
| 26 | **Multi-Seed Reproducibility:** 5-fold CV, GPV MC + auction bootstrap, Stage 3 Markov simulation at seeds `{42, 101, 2029}` | Reproducibility check | CV OLS `152.34–152.49` vs 2SLS `171.32–171.69`; GPV MC `M = 2.0225–2.0227` (Boot `SE = 0.005`); S3 MC `A_firm = 0.7160–0.7162` | No | `1.069–1.081` (**COMMIT_REDUCED** at all seeds) | Core estimator is 100% deterministic (zero RNG); stochastic checks invariant across seeds |

### 3. Convention Check, Prompt-Instruction Replay, Margin, & Anomalies
- **Convention check (Part B.5):** Every deciding convention (`E_pump > 0`, `Y_t = E_gen + Delta_Storage`, `420.0 m` head, `N = 5` inframarginal `E[C_(1:5)]`, 7,200 winter off-peak hours, `beta = 0.96`, `0.76` overhaul downtime, `0.004 + 0.003*x` forced outage, start-of-month reset `x_{t+1} = 0 + dx`, baseline `x = 0` zero incremental penalty, `lambda_W29 = 5.4` for `x > 0`, `(0.10, 0.35, 0.35, 0.20)` wear distribution, `ACR_2029` binding thresholds `1.00`/`1.15`) is **stated** in `term_sheet_nk_psh_2029.pdf` and `nordfjord_winter2029_contract_schedule.xlsx` (and corroborated by data identities). Zero unstated or contradicted rules.
- **Prompt-instruction replay (Part B.6):**
  1. *"Which Winter 2028/29 firm peak-shaving commitment band should Nordfjord Kraftsamband AS certify under its bilateral arbitrage coverage hurdles, and what drives each stage of the coverage ratio?"* — Author commits to `COMMIT_REDUCED` (200 MW) under `ACR_2029 = 1.0812`, `G1 = 1.5094`, `G2 = 1.4646`, and quantifies every stage driver per Sec 2.1–2.3. Exact literal compliance.
  2. *"Trading operations needs a JSON settlement file to lock the binding block into dispatch. Risk finance audits the underwriting gates in a formula-driven workbook, and engineering needs a Python script that reproduces the numbers from source records."* — Author's written answer aligns with all three artifacts named in Sec 3.2. Zero departure.
- **Margin robustness (Part B.7 & Gate C):**
  - Committed `ACR_2029 = 1.0812` sits `0.0688` below `1.15` (`COMMIT_FULL`) and `0.0812` above `1.00` (`DECLINE_MERCHANT`).
  - Across the 6 valid routes (`[1.0666, 1.0958]`, spread `0.0292`), the nearer gap to `1.15` (`0.0688`) is **`2.36×` the variant spread** (`> 2×`), and the gap to `1.00` (`0.0812`) is **`2.78×` the spread**.
  - Across the broader independent defensible-variant sweep (active-day IV `[0.7355, 0.7394]` × valid GPV `[1.9961, 2.0990]` × pinned-`beta` DDC `[0.7117, 0.7181]`), worst-case combined `ACR_2029` spans `[1.0449, 1.1145]` — zero variants cross either `1.00` or `1.15` (non-blocking note: extreme cross-stage sweep spread `0.0696` exceeds half the `0.0688` upper gap, though every individual stage and every valid route has comfortable clearance).
  - Joint sampling standard error across the three independent stages (`SE_eta = 0.01179`, `SE_M = 0.0055`, Delta-method `SE_A = 0.00178`) is `SE(ACR_2029) = 0.0177`, giving a 95% CI of **`[1.0465, 1.1160]`** — **`3.88 SEs`** below `1.15` and **`4.59 SEs`** above `1.00`. Margin is decisively outside modeling noise.
- **Data anomalies (Part B.10):** All Layer-1 anomalies (parent `STATION_COLLECTOR`/`AREA_AGGREGATE`/`CASCADE_GROUP` roll-ups, `2026-07-01` cumulative-to-interval SCADA protocol cutover, kW/MW unit drift, EUR/NOK FX conversion, `D+1_PROVISIONAL`/retracted settlement runs, 30 Europe/Oslo DST autumn clock folds, amended/retracted governor frames, and 15 annual June 11–15 outage days) have explicit governing rules in Term Sheet Sec 1.2 and are cleanly resolved by `nordfjord_legacy_scada_etl.py` v4.1.2 (6/6 PASS).
- **Reproducibility (Part B.9):** Core estimators (2SLS, GPV quadrature, Rust NFXP Bellman MLE + eigenvector stationary distribution) are completely deterministic (no RNG). Multi-seed checks (`42, 101, 2029`) on CV, bootstrap, and Markov simulation hold every figure inside its band and preserve `COMMIT_REDUCED`.

---

## Fix
- **Where:** `none`
- **Action:** No changes required to `prompt.txt`, `target.zip`, or `submission.md`. Ready for platform runs.
