# Holistic Audit v6 — Determinism Mode Report (`ag_task14`)

- **Verdict:** `NOT_DETERMINISTIC`
- **Disposition:** `SEND_BACK`
- **Audit mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B + Gates A–E; no model runs yet, difficulty not priced)
- **Workspace:** `/tmp/holistic-ag_task14-determinism-c209l_82`
- **Client spec:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `e9a46b8fb8f4ad4c195670b56ddb7da8`
  - `target.zip`: `6cd3cadd0b8330d2f676cd6f5dda24d1`
  - `submission.md`: `9a8f25547a0c5fa000554b1c8e3f6115`
- **Answer fields audited:** `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths` (`left_out_of_the_audit`: none; zero template closeout wording detected).

---

## Audit Summary Lines

- **correctness:** `PARTIAL_FAIL` (Stage 1, Stage 2, Stage 3 baseline Rust MLE, Combine ratios, and all 5 ETL conformation control totals reproduce to reported precision; however, the shipped turbine panel `governor_event_streams_2025_2027.jsonl` / `turbine_outage_historian_2025_2027.sqlite` has a critical data-generation defect freezing `wear_state_x` per unit across all 350 months with zero rows at `x >= 6`, causing Step-by-Step Independent step 3 bullet 2 to report an empty-cell `0.0000 vs 0.0000` comparison at `x in {6..10}` that contradicts its own claimed divergence; minor label slip in Stage 1 reporting homoskedastic Sargan `p = 0.9504` as Hansen J).
- **figures_checked:** 39 deciding, supporting, control-total, and alternatives-box figures independently derived and verified in code from the 13 shipped input files.
- **mismatches:**
  1. **Step-by-Step Independent step 3 bullet 2 (`LOW_HEAD` vs `HIGH_HEAD` overhaul rates at `x in {6..10}`: `0.0000 vs 0.0000`):** Empty-set artifact — there are **0 observations** with `wear_state_x >= 6` in the entire 8,400-row conformed turbine panel (`max(wear_state_x) = 5`), because every unit is frozen at a single constant `wear_state_x` across all 350 months (`P(x_{i,t+1} == x_{i,t}) = 1.0000`, `P(x_{i,t+1} == next_wear_state_x_{i,t}) = 0.3688`).
  2. **Stage 1 overidentification test label:** Reported `Hansen J p = 0.9504` is the homoskedastic **Sargan** p-value (`0.950439`); heteroskedasticity-robust Hansen J gives `p = 0.9354` (2-step GMM) / `p = 0.9312` (2SLS). Same conclusion, minor label error.
  3. **Stage 1 idle-day exclusion test (`p = 0.8148`):** Reproduces only for bivariate regression of `net_output_mwh` on total summed HVDC derate (`F = 0.0551, p = 0.8148`); joint 3-cable F-test with weather + calendar-month controls on the 165 idle days yields `F = 2.7709, p = 0.0437` (`p = 0.1322` without month dummies; `p = 0.1982` without controls).
  4. **Stage 2 GPV point estimate (`376.83` / `M_capture = 2.0447`):** Our independent log-space `0.75 * Scott` Gaussian KDE yields `378.11` (`M = 2.0516`) on normalized `[0.005, 0.995]` quantile quadrature and `372.74` (`M = 2.0225`) via observation-level pooled quantiles (`-1.1%` to `+0.3%`, well within the author's `[363.6, 390.0]` / `[1.9731, 2.1162]` band); observation-level KS invariance on `[0.10, 0.90]` reproduces `D = 0.0267, p = 0.1501` exactly.
- **decision_reproduces:** `CONDITIONAL` — reproduces `COMMIT_REDUCED` (`ACR_2029 = 1.0798`) **only** when adopting Rust start-of-month stochastic post-overhaul wear accrual (`d = 1 => x_{t+1} = 0 + dx`) and zero-intercept linear wear disutility (`u0(x) = -lambda * theta_1 * x`) in Stage 3; **flips to `COMMIT_FULL` (`ACR_2029 = 1.1531 >= 1.15`)** when obeying Term Sheet NK-PSH-2029 Section 2.3 literally (`d = 1 => x_{t+1} = 0` for the next operating month).
- **determinism:** `not_pinned`
- **unpinned_forks:**
  1. **Stage 3 post-overhaul reset timing — DIRECT CONTRADICTION between Term Sheet NK-PSH-2029 Section 2.3 and the data/solution (CALL FLIPS):**
     - *Term Sheet Sec 2.3 literal wording:* `"Performing a scheduled monthly preventive overhaul resets wear to x = 0 for the next operating month and incurs 0.76 unit-month planned downtime. Deferring overhaul incurs expected forced outage fraction 0.004 + 0.003 * x and advances wear stochastically under the cascade's monthly wear transition law."`
     - *Shipped data (`conformed_turbine_panel.csv`, `d = 1`):* 123 of 223 overhaul rows (`55.2%`) violate `next_wear_state_x == 0`: `LOW_HEAD` (`n = 157`) has `next_wear_state_x` counts `[84, 60, 13]` (`chi2 = 1.417, p = 0.4923` vs `0 + dx`); `HIGH_HEAD` (`n = 66`) has `[16, 27, 23]` (`chi2 = 0.729, p = 0.6945` vs `0 + dx`).
     - *Impact when obeying Term Sheet Sec 2.3 literally (`v1 = -RC + beta * EV[0]`, `T[i,0] += p_i`):*
       - Deterministic reset in both estimation and Winter 2028/29: `theta_1 = 0.3569`, `RC = 13.2000`, `OH_rate = 0.3043`, `mean_x = 1.818`, **`A_firm = 0.7640`** (OUTSIDE golden band `[0.6903, 0.7404]`), **`ACR_2029 = 1.1531 >= 1.15` -> `COMMIT_FULL` (320 MW) [CALL FLIPS]**.
       - Hybrid (stochastic reset in estimation -> `theta_1 = 0.3197, RC = 10.5336`, deterministic reset in Winter 2028/29): `OH_rate = 0.3193`, `mean_x = 1.707`, **`A_firm = 0.7528`** (OUTSIDE `[0.6903, 0.7404]`), `ACR_2029 = 1.1363` (`COMMIT_REDUCED` at baseline GPV, **`ACR_2029 = 1.1513 -> COMMIT_FULL` [CALL FLIPS]** when paired with valid route LogNormal GPV `M_capture = 2.0716`).
  2. **Stage 3 operating wear-outage flow-utility intercept scaling (`u0(x) = -lambda * alpha * (0.004 + 0.003 * x)` vs `u0(x) = -lambda * theta_1 * x`) — NO PIN FOUND (LEAVES STAGE 3 BANDS):**
     - *Term Sheet Sec 2.3:* `"Deferring overhaul incurs expected forced outage fraction 0.004 + 0.003 * x ... balancing overhaul cost against cumulative expected wear-outage exposure ... contractual liquidated-damages exposure scales operating wear-outage cost by lambda_W29 = 5.4."` In SQLite `monthly_condition_panel`, `forced_unavail_frac` equals `0.004 + 0.003 * x` when `d = 0` and `0.0` when `d = 1`.
     - *Observational equivalence in historical data (`lambda = 1.0`):* Both `u0(x) = -lambda * theta_1 * x` (`theta_1 = 0.3197, RC = 10.5336`) and `u0(x) = -lambda * alpha * (0.004 + 0.003 * x)` (`alpha = 106.5656`, `0.003 * alpha = 0.3197`, `RC = 10.9599`) achieve the **exact same log-likelihood (`LL = -731.1804`)** and identical historical choice probabilities — no data check can distinguish them.
     - *Impact under Winter 2028/29 (`lambda_W29 = 5.4`):* Scaling the `0.004` baseline forced-outage cost yields `OH_rate = 0.4056` (OUTSIDE `[0.3532, 0.3788]`), `mean_x = 2.763` (OUTSIDE `[2.865, 3.072]`), **`A_firm = 0.6860` (OUTSIDE `[0.6903, 0.7404]`)**, `ACR_2029 = 1.0354` (`COMMIT_REDUCED`).
  3. **Stage 3 frozen-panel transition anomaly (`x_{i,t+1} - x_{i,t} == 0` on 100% of consecutive unit-months) — DATA ANOMALY BREAKING PANEL TRANSITION ESTIMATION:**
     - Every turbine unit (`24/24`) stays at a single constant `wear_state_x in {0..5}` across all 350 months (`P(x_{i,t+1} == x_{i,t}) = 1.0000`, `P(x_{i,t+1} == next_wear_state_x_{i,t}) = 0.3688`).
     - An analyst computing transitions from consecutive panel months `dx = wear_state_x(t+1) - wear_state_x(t)` on `d = 0` rows (standard panel Markov estimation in Rust 1987) obtains `dx = 0` on **8,154 of 8,154 pairs (`100.0%`)**, collapsing `P_LH = P_HH = I` and making structural Bellman identification impossible. Furthermore, 15 of 20 states (`x = 6..19`, plus `x = 1` for `HIGH_HEAD` and `x = 2` for `LOW_HEAD`) have zero observations, making unconstrained nonparametric CCP / empirical-transition estimation undefined without ad-hoc smoothing/fallback.
- **giveaways:** `NONE` — full-text scan across all 13 input files (including PDF, both Excel workbooks, SQLite tables and 144 cavern notes, JSON/JSONL, CSVs, and all 1,486 lines of `nordfjord_legacy_scada_etl.py`) confirms zero leaked analytical results, zero method names (`GPV`, `Guerre`, `Rust`, `Bellman`, `2SLS`, `Durbin`, `Hausman`, `Hansen` all return 0 real hits; `"Rust"` hits are substrings of `"crust_density"` and `"Thrust bearing"`), and `nordfjord_legacy_scada_etl.py` performs only operational ETL conformation plus control totals (`offpeak_winter_mean_nok_mwh = 184.2987` is a raw conformed data mean, not a stage result).

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, all 5 supplementary answers, labeled Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives (`6 Valid routes` + `2 Tempting wrong approaches`) contain concrete computed values with zero template closeout wording.
2. **Inputs belong to this task:** PASS. All 13 input files match Nordfjord Kraftsamband AS, Storevatn PSH (NO5), Term Sheet NK-PSH-2029, Winter 2028/29 hurdles, and the 2025–2027 historical archive.

---

## Part A: Independent Derivation & Solution Correctness (Gates A & B)

### Conformation Control Totals (`nordfjord_legacy_scada_etl.py` v4.1.2 & Independent Raw Check)
Running `nordfjord_legacy_scada_etl.py` (`python3 -I`) passed `6/6` structural checks (`V01`–`V06`) and matched every control total in Supplementary Answer 5:
- `conformed_station_daily.csv`: `1,080` operating days (`915` active pumping days, `165` idle days; 15 annual June 11–15 maintenance outage dates absent from raw SCADA JSONL), `1,350,139.5215 MWh` total pumping, `1,422,666.9989 MWh` total net output.
- `conformed_statnett_hourly.csv`: `26,280` hours (`1,095` dates, zero NAs, kW converted to MW on 5,092 rows).
- `conformed_reserve_auctions.csv`: `14,400` `ACTIVE` `D+14_FINAL` `BIDDER_LOT` rows (`3,600` unique tenders: 1,200 each for `N = 3, 4, 5`; 5,206 EUR rows translated via daily ECB FX).
- `conformed_offpeak_prices.csv`: `26,280` hours (`7,200` rows with `is_winter_offpeak == 1`, mean `184.2987 NOK/MWh`; 12,467 EUR rows translated). *Minor data hygiene note:* March 31 of 2025, 2026, and 2027 carries `is_winter_offpeak = 0` (`450` flagged days vs `453` calendar Nov 1–Mar 31 days); including March 31 off-peak hours (`n = 7,248`) gives `184.1270 NOK/MWh` (`-0.09%`, negligible impact).
- `conformed_turbine_panel.csv`: `8,400` unit-months across 24 units (`4,200 LOW_HEAD`, `4,200 HIGH_HEAD`; `223` overhaul events: `157 LOW_HEAD`, `66 HIGH_HEAD`; `30` Europe/Oslo DST fold events across streams).
- Out-of-scope distractors verified: `vestland_salmon_bypass_flow_2027.csv`, `sogn_snowpack_lidar_transects_2027.csv`, and `vestland_grid_tariff_connection_fees_2028.xlsx` are explicitly excluded by Term Sheet NK-PSH-2029 Section 1.2.

### Deciding Figures Comparison Table

| Item | Independent Derivation | Author's Value | Band | Outcome |
|---|---|---|---|---|
| **Stage 1: `eta_rt` (2SLS active days)** | `0.738210` (SE `0.0118`, `F = 947.00`, DWH `t = 71.53`) | `0.7382` | `[0.7124, 0.7640]` | **Agree** |
| **Stage 1: `E_nat` (active, 420m head)** | `399.0071 MWh/day` | `399.0 MWh/day` | `[385.0, 413.0]` | **Agree** |
| **Stage 1: Gross pumping (`250 / eta_rt`)** | `338.6569 GWh` | `338.7 GWh` | `[326.8, 350.5]` | **Agree** |
| **Stage 1: Weather-controlled OLS** | `0.880011` (`R^2 = 0.9347`, 5-fold mod-5 CV RMSE `152.96` vs `171.35`) | `0.8800` (`R^2 = 0.9347`, `153.0` vs `171.4`) | — | **Agree** |
| **Stage 1: Overid & idle exclusion** | Sargan `p = 0.9504` (Hansen J `p = 0.9354`); idle sum-HVDC `p = 0.8148` (3-cable w/ controls `p = 0.0437`) | Hansen J `p = 0.9504`; idle `p = 0.8148` | — | **Minor label/spec note** |
| **Stage 2: `P_pump_offpeak` (`n = 7,200`)** | `184.2987 NOK/MWh` | `184.30 NOK/MWh` | — | **Agree** |
| **Stage 2: Raw bid shift (`N=3` vs `N=5`)** | Win means `575.46` vs `477.40`; KS `D = 0.1755`, `p = 5.60e-61` | `575.46` vs `477.40`; `D = 0.1755`, `p = 5.60e-61` | — | **Agree** |
| **Stage 2: GPV `E[C_(1:5)]` (`0.75*Scott`)** | `378.11` (grid `[0.005,0.995]` norm) / `372.74` (obs pooled) | `376.83 NOK/MWh` | `[363.6, 390.0]` | **Agree (within band)** |
| **Stage 2: Median rival marginal cost** | `557.98 NOK/MWh` (grid) / `557.60` (obs) | `558.0 NOK/MWh` | `[538.5, 577.5]` | **Agree** |
| **Stage 2: `M_capture`** | `2.0516` (grid) / `2.0225` (obs); at `376.83`: `2.0447` | `2.0447` | `[1.9731, 2.1162]` | **Agree (within band)** |
| **Stage 2: GPV cost-invariance KS** | Trim `[0.10, 0.90]`: `D = 0.0267, p = 0.1501` (untrimmed `p = 0.1529`) | `D = 0.0267, p = 0.1501` | — | **Agree** |
| **Stage 3: Empirical `E[dx]` (`d = 0`)** | `LOW_HEAD = 0.5496`, `HIGH_HEAD = 1.1292` (using `next_x - x`) | `0.5496` / `1.1292` | — | **Agree (via `next_x - x`; fails via `x_{t+1}-x_t=0`)** |
| **Stage 3: `LOW_HEAD` vs `HIGH_HEAD` at `x in {6..10}`** | **0 observations (`0/0`)** (`max(wear_state_x) = 5`!) | `(0.0000 vs 0.0000)` | — | **Author / Data Error** |
| **Stage 3: Rust NFXP (`stoch-reset`, `beta=0.96`)** | `theta_1 = 0.3197`, `RC = 10.5336`, `2*dLL = 93.0807` | `0.3197`, `10.5336`, `93.08` | — | **Agree (stoch-reset)** |
| **Stage 3: W29 `A_firm` (`stoch-reset`)** | `OH = 0.3660`, `mean_x = 2.9685`, `planned = 0.2781`, `forced = 0.0065`, `A_firm = 0.7154` | `0.3660`, `2.969`, `0.2781`, `0.0065`, `0.7154` | `[0.6903, 0.7404]` | **Agree (stoch-reset); CONTRADICTED by Term Sheet Sec 2.3 det-reset (`0.7640`)** |
| **Combine: `G1`, `G2`, `ACR_2029`** | `G1 = 1.5094`, `G2 = 1.4627`, `ACR_2029 = 1.0798` -> `COMMIT_REDUCED` | `1.5094`, `1.4627`, `1.0798` -> `COMMIT_REDUCED` | `[1.00, 1.15)` | **Conditional on stoch-reset; det-reset gives `ACR = 1.1531` -> `COMMIT_FULL`** |

### Gate B Vocabulary Check
All action and metric identifiers (`COMMIT_FULL`, `COMMIT_REDUCED`, `DECLINE_MERCHANT`, `ACR_2029`, `G1_Energy_Spread_Cov`, `G2_Firm_Capture_Yield`, `eta_rt`, `M_capture`, `A_firm`, `E_nat`, `E[C_(1:5)]`, `P_pump_offpeak`, `200 MW`, `320 MW`, `0 MW`) appear verbatim in `term_sheet_nk_psh_2029.pdf` and `nordfjord_winter2029_contract_schedule.xlsx`. However, **Gate B fails** on the *Answer contradicts the package* prong because Term Sheet Section 2.3 states `"resets wear to x = 0 for the next operating month"`, which contradicts both `conformed_turbine_panel.csv` (`d = 1` produces `next_wear_state_x ~ 0 + dx`) and the author's Bellman/Markov equations.

---

## Part B: Determinism & Full 40-Row Fork Battery (Gates C, D & E)

Every fork below was executed in Python (`python3 -I`) from the shipped files (`work/full_fork_battery.py` and `work/stage3_variants.py`). Bands checked: `eta_rt in [0.7124, 0.7640]`, `M_capture in [1.9731, 2.1162]`, `A_firm in [0.6903, 0.7404]`. Thresholds: `COMMIT_FULL >= 1.15`, `COMMIT_REDUCED in [1.00, 1.15)`, `DECLINE_MERCHANT < 1.00`.

| # | Fork / Alternative | Source | `eta_rt` | `M_capture` | `A_firm` | Stage Band | `G1` | `G2` | `ACR_2029` | Call | Pin / Status |
|---:|---|---|---:|---:|---:|:---:|---:|---:|---:|---|---|
| 1 | Baseline (2SLS active + 0.75*Scott GPV + Logit NFXP stoch-reset) | Author | 0.7382 | 2.0447 | 0.7154 | IN | 1.5094 | 1.4627 | 1.0798 | `COMMIT_REDUCED` | Baseline |
| 2 | S1: Full sample 1,080 days (incl. 165 idle) 2SLS | Choice pt | 0.7435 | 2.0447 | 0.7154 | IN | 1.5201 | 1.4627 | 1.0875 | `COMMIT_REDUCED` | Sec 2.1 pins `E_pump > 0`; harmless (IN) |
| 3 | S1: LIML on active days | Box valid | 0.7382 | 2.0447 | 0.7154 | IN | 1.5094 | 1.4627 | 1.0798 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 4 | S1: Fuller-1 modified LIML on active days | Box valid | 0.7384 | 2.0447 | 0.7154 | IN | 1.5098 | 1.4627 | 1.0801 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 5 | S1: 2-Step HC0 GMM on active days | Box valid | 0.7376 | 2.0447 | 0.7154 | IN | 1.5082 | 1.4627 | 1.0789 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 6 | S1: Control function (2SRI + `head_dev_m^2`) | Box valid | 0.7384 | 2.0447 | 0.7154 | IN | 1.5098 | 1.4627 | 1.0801 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 7 | S1: No-weather 2SLS (head + calendar month only) | Box valid | 0.7375 | 2.0447 | 0.7154 | IN | 1.5080 | 1.4627 | 1.0788 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 8 | S1: Extra Statnett grid controls (load/wind/temp/flow) 2SLS | Choice pt | 0.7362 | 2.0447 | 0.7154 | IN | 1.5053 | 1.4627 | 1.0769 | `COMMIT_REDUCED` | Harmless (IN, agrees) |
| 9 | S1: Single HVDC IV (North Sea Link only) | Choice pt | 0.7390 | 2.0447 | 0.7154 | IN | 1.5110 | 1.4627 | 1.0809 | `COMMIT_REDUCED` | Harmless (IN; Skagerrak `0.7417`, NorNed `0.7305` all IN) |
| 10 | S2: Silverman Gaussian log-KDE (obs-level) | Box valid | 0.7382 | 2.0425 | 0.7154 | IN | 1.5078 | 1.4611 | 1.0786 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 11 | S2: Epanechnikov log-KDE (obs-level) | Box valid | 0.7382 | 2.0287 | 0.7154 | IN | 1.4976 | 1.4513 | 1.0713 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 12 | S2: Bid-count-weighted log-KDE (`0.75*Scott`) | Box valid | 0.7382 | 2.0584 | 0.7154 | IN | 1.5195 | 1.4725 | 1.0870 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 13 | S2: Linear-space Gaussian KDE (`0.75*Scott`) | Choice pt | 0.7382 | 2.0130 | 0.7154 | IN | 1.4860 | 1.4401 | 1.0631 | `COMMIT_REDUCED` | Harmless (IN; `1.0*Scott` linear fails KS at `p=0.019`) |
| 14 | S2: `N = 5` auctions only GPV (`0.75*Scott`) | Choice pt | 0.7382 | 2.0860 | 0.7154 | IN | 1.5399 | 1.4923 | 1.1016 | `COMMIT_REDUCED` | Harmless (IN, agrees) |
| 15 | S2: Parametric LogNormal GPV (quantile RMSE `3.20`) | Box valid | 0.7382 | 2.0716 | 0.7154 | IN | 1.5293 | 1.4820 | 1.0940 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 16 | S2: Parametric Gamma GPV (quantile RMSE `5.51`) | Box valid | 0.7382 | 2.0215 | 0.7154 | IN | 1.4923 | 1.4461 | 1.0675 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 17 | S2: Parametric Weibull GPV (quantile RMSE `20.52`) | Choice pt | 0.7382 | 1.9054 | 0.7154 | **OUT** | 1.4066 | 1.3631 | 1.0063 | `COMMIT_REDUCED` | Ruled out by 6.4x worse quantile fit vs LogNormal; call holds |
| 18 | S2: Calendar Nov 1–Mar 31 off-peak incl. Mar 31 (`n=7,248`) | Choice pt | 0.7382 | 2.0466 | 0.7154 | IN | 1.5108 | 1.4641 | 1.0808 | `COMMIT_REDUCED` | Harmless (`-0.09%` on `P_pump`, IN) |
| 19 | S2: Constant sample-mean FX (`11.5255`) vs daily ECB FX | Choice pt | 0.7382 | 2.0435 | 0.7154 | IN | 1.5085 | 1.4619 | 1.0792 | `COMMIT_REDUCED` | Sec 1.2 pins daily ECB FX; harmless (IN) |
| 20 | S2: All winter hours incl. peak (`n=10,872`, `227.34`) | Choice pt | 0.7382 | 1.6576 | 0.7154 | **OUT** | 1.2237 | 1.1858 | 0.8754 | `DECLINE_MERCHANT` | Ruled out by Sec 2.2 ("winter off-peak") & `is_winter_offpeak` |
| 21 | S2: Unconverted EUR/NOK off-peak (`108.52`, ETL error) | Choice pt | 0.7382 | 3.4724 | 0.7154 | **OUT** | 2.5634 | 2.4841 | 1.8338 | `COMMIT_FULL` | Ruled out by Sec 1.2 & ETL FX translation |
| 22 | S3: Gaussian Probit Bellman NFXP (stoch-reset) | Box valid | 0.7382 | 2.0447 | 0.7223 | IN | 1.5094 | 1.4769 | 1.0902 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 23 | S3: Hotz-Miller CCP 1-step NPL (stoch-reset, logit smoothed) | Box valid | 0.7382 | 2.0447 | 0.7174 | IN | 1.5094 | 1.4668 | 1.0828 | `COMMIT_REDUCED` | Valid route (IN; note needs parametric smoothing on empty `x>=6`) |
| 24 | S3: State-by-state empirical `P` (with cascade fallback) | Box valid | 0.7382 | 2.0447 | 0.7157 | IN | 1.5094 | 1.4634 | 1.0803 | `COMMIT_REDUCED` | Valid route (IN; note requires fallback on 15 empty states) |
| 25 | S3: Minimum-Distance Bellman (`chi2` weights) | Box valid | 0.7382 | 2.0447 | 0.7168 | IN | 1.5094 | 1.4656 | 1.0819 | `COMMIT_REDUCED` | Valid route (IN, agrees) |
| 26 | S3: Quadratic wear cost (`theta_1*x + theta_2*x^2`) | Choice pt | 0.7382 | 2.0447 | 0.7138 | IN | 1.5094 | 1.4595 | 1.0774 | `COMMIT_REDUCED` | Harmless (`LR = 0.022`, IN) |
| 27 | S3: Discount factor `beta = 0.95` sensitivity | Box valid | 0.7382 | 2.0447 | 0.7115 | IN | 1.5094 | 1.4547 | 1.0739 | `COMMIT_REDUCED` | Valid sensitivity (Sec 2.3 pins `0.96`; IN) |
| 28 | S3: Discount factor `beta = 0.98` sensitivity | Choice pt | 0.7382 | 2.0447 | 0.7233 | IN | 1.5094 | 1.4788 | 1.0917 | `COMMIT_REDUCED` | Sec 2.3 pins `0.96`; harmless (IN) |
| 29 | S3: `A_firm` without `(1 - p(x))` on forced outage | Choice pt | 0.7382 | 2.0447 | 0.7090 | IN | 1.5094 | 1.4496 | 1.0701 | `COMMIT_REDUCED` | SQLite `forced=0` on `d=1` pins `(1-p(x))`; harmless (IN) |
| **30** | **S3: LITERAL Term Sheet Sec 2.3 det-reset (`d=1 => x_{t+1}=0`, est & W29)** | **You / Choice pt** | **0.7382** | **2.0447** | **0.7640** | **OUT** | **1.5094** | **1.5621** | **1.1531** | **`COMMIT_FULL`** | **CONTRADICTED / NO PIN FOUND — CALL FLIPS!** |
| **31** | **S3: HYBRID data-est + literal Term Sheet Sec 2.3 W29 det-reset** | **You / Choice pt** | **0.7382** | **2.0447** | **0.7528** | **OUT** | **1.5094** | **1.5393** | **1.1363** | `COMMIT_REDUCED` | **CONTRADICTED / NO PIN FOUND — `A_firm` OUT** |
| **32** | **S2+S3: HYBRID det-reset W29 + LogNormal GPV** | **You / Choice pt** | **0.7382** | **2.0716** | **0.7528** | **OUT** | **1.5293** | **1.5596** | **1.1513** | **`COMMIT_FULL`** | **CONTRADICTED / NO PIN FOUND — CALL FLIPS!** |
| **33** | **S3: LITERAL Term Sheet Sec 2.3 outage-cost `u0 = -lam*alpha*(.004+.003x)`** | **You / Choice pt** | **0.7382** | **2.0447** | **0.6860** | **OUT** | **1.5094** | **1.4026** | **1.0354** | `COMMIT_REDUCED` | **NO PIN FOUND — same historical `LL=-731.18`, `A_firm`/`OH`/`mean_x` OUT** |
| **34** | **S3: LITERAL det-reset + outage-cost `u0`** | **You / Choice pt** | **0.7382** | **2.0447** | **0.7481** | **OUT** | **1.5094** | **1.5296** | **1.1292** | `COMMIT_REDUCED` | **CONTRADICTED / NO PIN FOUND — `A_firm` OUT** |
| 35 | Rounding: 2-dp intermediate (`0.74 * 2.04 * 0.72`) | Choice pt | 0.7400 | 2.0400 | 0.7200 | — | 1.5096 | 1.4688 | 1.0869 | `COMMIT_REDUCED` | Sec 1.1 forbids intermediate rounding; harmless |
| 36 | Strongest non-structural rival (all 3 naive): OLS + N=5 PAB + Fixed-HH Markov | Box wrong | 0.8800 | 2.5904 | 0.8216 | **OUT** | 2.2796 | 2.1283 | 1.8729 | `COMMIT_FULL` | Refuted by DWH `t=71.53`, KS `p=5.6e-61`, `2*dLL=93.08`, Sec 2.2–2.3 |
| 37 | Rival (Stage 1 naive only): Weather-controlled OLS | Box wrong | 0.8800 | 2.0447 | 0.7154 | **OUT** | 1.7993 | 1.4627 | 1.2872 | `COMMIT_FULL` | Refuted by DWH `t=71.53` & HVDC `F=947.0`, Sargan `p=0.9504` |
| 38 | Rival (Stage 2 naive only): Empirical `N = 5` Pay-As-Bid mean (`477.40`) | Box wrong | 0.7382 | 2.5904 | 0.7154 | **OUT** | 1.9122 | 1.8531 | 1.3680 | `COMMIT_FULL` | Refuted by Sec 2.2 (`E[C_(1:5)]`) & raw KS `p=5.6e-61` vs GPV `p=0.150` |
| 39 | Rival (Stage 3 naive only): Fixed-HH logistic Markov policy | Box wrong | 0.7382 | 2.0447 | 0.8216 | **OUT** | 1.5094 | 1.6799 | 1.2401 | `COMMIT_FULL` | Refuted by Sec 2.3 (`lambda_W29 = 5.4`, optimal dynamic re-opt) & `2*dLL=93.08` |
| 40 | Rival (Stage 3 myopic): Static `beta = 0` scaled by `5.4x` | Box wrong | 0.7382 | 2.0447 | 0.4809 | **OUT** | 1.5094 | 0.9833 | 0.7259 | `DECLINE_MERCHANT` | Refuted by `2*dLL = 93.08` & Sec 2.3 (`beta = 0.96`) |

*Additional Stage 3 panel-sequence check (not tabulated above):* Computing transitions via consecutive panel rows `dx_t = wear_state_x(t+1) - wear_state_x(t)` on `d = 0` (`n = 8,154`) yields `P(dx == 0) = 1.0000` (`P_LH = P_HH = I`), making structural Bellman estimation undefined.

### Convention Check, Prompt-Instruction Replay, Margin & Reproducibility
- **Convention check (Part B step 5):** Two Stage 3 deciding rules fail:
  1. *Post-overhaul reset timing:* **CONTRADICTED** — Term Sheet Sec 2.3 literally says `"resets wear to x = 0 for the next operating month"`, contradicting both the shipped data (`next_wear_state_x ~ 0 + dx`, `p = 0.49` / `0.69`) and the author's solution.
  2. *Operating wear-outage flow utility intercept:* **UNSTATED** — Term Sheet Sec 2.3 ties operating wear-outage cost to forced outage exposure (`0.004 + 0.003 * x`), leaving `u0(x) = -lambda * theta_1 * x` vs `u0(x) = -lambda * alpha * (0.004 + 0.003 * x)` unpinned despite identical historical likelihood (`LL = -731.1804`).
- **Prompt-instruction replay (Part B step 6):** Prompt literal instructions (`bilateral arbitrage coverage hurdles`, `JSON settlement file`, `formula-driven workbook`, `Python script`) match the Term Sheet; the breakdown occurs inside Term Sheet NK-PSH-2029 Section 2.3 itself (`resets wear to x = 0 for the next operating month`), where literal compliance flips the call to `COMMIT_FULL` (`ACR_2029 = 1.1531`).
- **Margin (Part B step 7):** Across the author's 6 valid routes (conditional on stochastic reset and zero-intercept utility), `ACR_2029` spans `1.0634 to 1.1043` (safe margin of `0.0457` below `1.15` and `0.0634` above `1.00`). However, including the unpinned/contradicted literal Term Sheet Section 2.3 deterministic-reset variant (`ACR_2029 = 1.1531`) **crosses the `1.15` threshold** -> **FAIL**.
- **Reproducibility (Part B step 9):** Core Stage 1 (2SLS), Stage 2 (GPV KDE + quadrature), and Stage 3 (Bellman fixed point + eigenvector stationary distribution) are completely deterministic. Monte Carlo verification of Stage 2 order-statistic sampling and Stage 3 Markov chain simulation (`200,000` draws) across seeds `42`, `123`, and `999` produces `ACR_2029 = 1.0670`, `1.0683`, and `1.0668` — all holding `COMMIT_REDUCED`.

---

## Fix (Exact Required Changes — `SEND_BACK`)

1. **`input_files` (`governor_event_streams_2025_2027.jsonl` & `turbine_outage_historian_2025_2027.sqlite`) — CRITICAL DATA REPAIR:**
   - Repair the Stage 3 panel simulation in the data generator so that each turbine unit actually evolves along its Markov wear trajectory (`wear_state_x(t+1) == next_wear_state_x(t)` across consecutive months `month_idx = 0..349`) instead of remaining frozen at a single constant `wear_state_x in {0..5}` per unit. Verify after regeneration that:
     - `P(wear_state_x(t+1) == next_wear_state_x(t)) == 1.0000` across all consecutive unit-months,
     - `wear_state_x` populates high wear states including `x in {6..10}` for both `LOW_HEAD` and `HIGH_HEAD` cascades, and
     - `forced_unavail_frac` in SQLite `monthly_condition_panel` tracks the true dynamic `wear_state_x` (`0.004 + 0.003 * x` when `d = 0`, `0.0` when `d = 1`).
   - *(Optional minor hygiene in `nordpool_no5_offpeak_pumping_prices_2025_2027.csv`)*: either flag March 31 off-peak hours consistently with Nov 1–Mar 31 (`7,248` hours) or explicitly state in Term Sheet Sec 2.2 that `P_pump_offpeak` is averaged over rows flagged `is_winter_offpeak = 1`.
2. **`input_files` (`term_sheet_nk_psh_2029.pdf` Section 2.3 & `nordfjord_winter2029_contract_schedule.xlsx` `Overhaul_Schedule`) — WHAT PINS (NO METHOD LEAK):**
   - **Pin post-overhaul reset timing to match the data:** Replace `"Performing a scheduled monthly preventive overhaul resets wear to x = 0 for the next operating month and incurs 0.76 unit-month planned downtime."` with:
     > `"Performing a scheduled monthly preventive overhaul resets wear to x = 0 at the start of the operating month (after which monthly wear advances stochastically from 0 under the regime's wear transition law, x_{t+1} = 0 + dx) and incurs 0.76 unit-month planned downtime."`
     *(Alternatively, if deterministic `x_{t+1} = 0` is intended, regenerate the historical turbine panel with `next_wear_state_x = 0` on `d = 1` AND recalibrate `lambda_W29` / hurdles so `ACR_2029` stays centered inside `COMMIT_REDUCED`.)*
   - **Pin the wear-outage cost scaling basis:** Add one sentence to Section 2.3 stating explicitly:
     > `"In the monthly scheduling objective, baseline x = 0 operating exposure is normalized to zero, so per-month incremental wear-outage cost is strictly proportional to cavitation wear state x (scaled by lambda_W29 = 5.4 in Winter 2028/29; i.e., zero incremental wear penalty at x = 0)."`
     *(Alternatively, if scaling the full `0.004 + 0.003 * x` outage schedule is intended, state that explicitly and recompute the Stage 3 golden figures and bands.)*
3. **`solution` (`submission.md` & golden deliverables) — REBUILD AFTER PACK REPAIR:**
   - Re-run Stage 3 estimation and counterfactuals on the repaired Markov turbine panel and update `A_firm`, `OH_rate`, `mean_x`, `G2`, `ACR_2029`, bands, and the `x in {6..10}` cross-cascade comparison in Step-by-Step (removing the empty-cell `0.0000 vs 0.0000` printout).
   - In Step-by-Step Independent step 1: correct `"Hansen J p = 0.9504"` to `"Sargan overidentification p = 0.9504 (robust Hansen J p = 0.9354)"` and clarify `"direct exclusion on aggregate HVDC derate across the 165 zero-pumping idle days (p = 0.8148)"`.
   - In Step-by-Step Independent step 2: note the `[0.10, 0.90]` interior trim used for the GPV KS invariance check (`D = 0.0267, p = 0.1501`) and the quantile integration grid for exact reproducibility of `376.83 NOK/MWh`.
   - Re-run `holistic.py ag_task14 --mode determinism` once after repairing the pack and regenerating `submission.md`.
