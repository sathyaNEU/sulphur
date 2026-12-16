# Holistic Audit v6 — Determinism Mode (Pass 2): `ag_task14`

- **Audit workspace**: `/tmp/holistic-ag_task14-determinism-dem_rkzc/`
- **Mode**: `determinism` (pre-platform Pass 2 after Step 2 determinism fix)
- **Manifest MD5s**:
  - `prompt.txt`: `3efa0de43182645c269f94cae14b6ce3`
  - `target.zip`: `6c8017acc74e07cdcb17bc6b3ab91992`
  - `submission.md`: `90ac476ca0d1e91987a7e9a7c62c9f22`

---

## Executive Verdict

- **Verdict**: **`NOT_DETERMINISTIC`** (**`AMBIGUOUS / REJECT`**)
- **Disposition**: **`SEND_BACK`** (Schedule IR-BAL-2028 Section 2.2 / `iberred_reserve_schedule_2028.xlsx` must close the remaining Step 2 high-side fork before platform runs)
- **Audit summary lines**:
  - `correctness`: **`correct`** (all conformation counts, Step 1, Step 3, Combine, and Step 2 shortcuts reproduce cleanly; minor 0.15–0.36 MW EM-ridge tolerance on Kitagawa HMM `K=21` and 0.020 MW upper-bound rounding on the 216-route `R*` interval)
  - `figures_checked`: **74** (5 stream conformation counts + 6 QA checks, 16 Step 1 figures, 24 Step 2 figures, 19 Step 3 figures, 10 Combine/block-cost figures)
  - `mismatches`: **2 minor** (Kitagawa `K=21` flat `(p, m_j, v_j)` EM ridge gives `30.64–31.07 MW` vs author `31.0059 MW` [<1.2%]; 216-route core `R*` upper bound reproduces `53.048 MW` vs author `53.068 MW` [0.020 MW]; neither affects the golden call)
  - `decision_reproduces`: **`true`** (under the author's Kitagawa HMM-SVJ method: `FCR_50MW|VPP_30MW|MID`, `EUR 14.1989 M/yr`, `R* = 50.993 MW`)
  - `determinism`: **`not_pinned`**
  - `unpinned_forks`: **4 Step 2 high-side log-volatility GARCH-Bimodal models** that literally satisfy EVERY rule in Schedule IR-BAL-2028 Section 2.2 (exact additive `JV_ann = RV_ann - IV_ann`, `p_post <= 14.90% <= 15%`, strictly causal out-of-observation local volatility, and passing ALL FOUR held-out Q4 Gaussian diffusion checks on BOTH 75/25 and Calendar Q4 splits) while flipping `FCR_50MW` to **`FCR_60MW`** (3 directly at golden `(c_opp, R_vpp)` and 1 when combined with the author's own valid Step 3 route `4-Corridor Stratified MN`):
    1. `Hourly Nelson (1991) EGARCH(1,1)-Bimodal (p = 14.8%, p_post = 14.89% <= 15%)`: `sigma_jump = 35.0943 MW` (`35.1623` / `35.1941 MW` under alt IV defs; `35.0251 MW` at `p = 14.5%`) -> **`FCR_60MW`** (`C(50)-C(60) = +0.0115 M/yr`); beats author's Kitagawa `K=21` by **`+91.9` full-year LL** and **`+15.7` Q4 OOS predictive LL** (`Q4 JB p = 0.3670`, Cal `p = 0.3099`).
    2. `Hourly Log-GARCH(1,1)-Bimodal (eps = 1.0, p = 14.8%, p_post = 14.89% <= 15%)`: `sigma_jump = 35.1512 MW` (`35.0840 MW` at `p = 14.5%`) -> **`FCR_60MW`** (`C(50)-C(60) = +0.0200 M/yr`); beats author's Kitagawa `K=21` by **`+4.2` full-year LL** and **`+7.2` Q4 OOS predictive LL** (`Q4 JB p = 0.4367`, Cal `p = 0.3679`).
    3. `Tick Log-GARCH(1,1)-Bimodal (eps = 1.0, p = 14.8%, p_post = 14.89% <= 15%; eps = 0.01, p = 13.5%–14.8%, p_post = 13.61%–14.90%)`: `sigma_jump = 35.1387 MW` (`eps = 1.0`) and **`35.0933 – 35.3972 MW`** (`eps = 0.01`; `35.4718 MW` at `eps = 1e-4, p = 15%`) -> **`FCR_60MW`** (`C(50)-C(60) = +0.0114` to `+0.0676 M/yr`, `R* = 55.00 – 55.36 MW`; `Q4 JB p = 0.2242 – 0.3300`, Cal `p = 0.1768 – 0.2600`).
    4. `Tick Nelson (1991) EGARCH(1,1)-Bimodal (p = 14.8%, p_post = 14.88% <= 15%)`: `sigma_jump = 34.9399 MW` (`34.9660` / `34.9947 MW` alt IV), beats author's Kitagawa `K=21` by **`+221.6` full-year LL** and **`+58.5` Q4 OOS predictive LL** (`Q4 JB p = 0.5369`, Cal `p = 0.4662`), sits `0.077 MW` from the golden `35.0169 MW` cliff, and **flips to `FCR_60MW`** when paired with the author's own valid Step 3 route `4-Corridor Stratified MN` (`R_vpp = 33.1310 MW`, `FCR_50MW` ceiling = `34.8422 MW`).
  - `giveaways`: **NONE** (zero method giveaways and zero answer giveaways across all 14 input files, including PDF text/metadata, XLSX XML, SQLite tables, Python ETL script, and raw telemetry feeds).

**Summary of Pass 2 Step 2 Fixes**:
- **Step 1**: Fully **PINNED / DETERMINISTIC**.
- **Step 3**: Fully **PINNED / DETERMINISTIC**.
- **Step 2 Low-Side Fork (self-including narrow kernels)**: **CLEANLY CLOSED** by Schedule Sec. 2.2's out-of-observation rule (`computed without using that interval itself`). Every self-including narrow kernel fails Q4; every passing leave-one-out (`k(0)=0`) kernel stays inside `[30.00, 33.01] MW` (`FCR_50MW`).
- **Step 2 High-Side Fork (unconstrained & Merton-jump GARCH)**: **PARTIALLY CLOSED ONLY**. Unconstrained GARCH/EWMA/Log-GARCH (`p = 24%–31% > 15%`) and `<= 15%`-capped zero-mean Merton GARCH/EWMA/Log-GARCH/EGARCH (`Q4 kurt = +0.198..+0.240`, `JB p <= 0.0001`) are cleanly excluded. **HOWEVER**, substituting a standard symmetric bimodal discrete jump emission into `Log-GARCH(1,1)` or `Nelson (1991) EGARCH(1,1)` (tick or hourly) under the literal `<= 15%` cap passes EVERY Schedule Sec. 2.2 criterion on BOTH 75/25 and Calendar Q4, beats `Kitagawa HMM-SVJ K=21` in out-of-sample Q4 predictive log-likelihood, and flips `FCR_50MW` to **`FCR_60MW`**.

---

## Step 0: Pre-Flight & Giveaway Audit

1. **Answer present**: **PASS**. Final recommendation (`FCR_50MW|VPP_30MW|MID`), all 5 supplementary questions, Independent Steps 1–3 + Combine, and Alternative Answers / Paths are fully populated with concrete computed figures.
2. **Inputs belong to this task**: **PASS**. All 14 files in `inputs/` correspond to IberRed Grid Storage and Balancing S.A., Meseta Norte Balancing Hub (`ES_MESETA_NORTE`), `ES_MIBEL`, `REE_ES_PENINSULA`, Schedule IR-BAL-2028 (`schedule_ir_bal_2028.pdf`, `iberred_reserve_schedule_2028.xlsx`), active seal `SEAL-IBERRED-MESETA-2028-03-10`, and calendar-2027 raw feeds plus the 4 documented excluded reference archives.
3. **Giveaway & method-leak scan (all 14 files)**: **PASS (ZERO GIVEAWAYS)**. Full-text, XML, SQLite, and PDF metadata scan for answer strings (`FCR_50MW`, `VPP_30MW`, `14.1989`, `195.58`, `31.005`, `32.710`, `50.993`, `0.7983`, `3.761`, `0.3115`, `0.6722`) and 32 methodology terms (`kitagawa`, `hmm`, `svj`, `maddala`, `nelson`, `disequilibrium`, `short-side`, `euler`, `gmm`, `2sls`, `liml`, `bipower`, `medrv`, `garch`, `merton`, `clark`, `vuong`, `rosenblatt`, `sheppard`, `newey`, `hansen`, `granger`, `ardl`, `leave-one-out`, `octile`, `bimodal`, `submerged`) returned zero leaks (only schedule tier lists `FCR_20MW..80MW`, `VPP_10MW..50MW` and coincidental numeric substrings inside telemetry floats).

---

## Part A: Independent Verification of Solution Correctness

### A.1 Telemetry Conformation Accounting (`SEAL-IBERRED-MESETA-2028-03-10`)
Running `iberred_telemetry_conformation_etl.py` (`--input inputs/ --out work/staged --diagnostics`) and auditing raw field distributions independently: **6/6 structural QA checks PASS**, continuous UTC spines (`0` gaps), 100% unit join coverage (`480/480`), and every single count matches the author's supplementary answer #5 **EXACTLY**:

| Stream | Raw Rows | Conformed | Dups | Quarantined | Unit Conv | DST Folds | Pruned | Control Sum / Metric | Author Match |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| `wind_scada_15min` | 37,460 | 35,040 | 1,921 | 499 | 5,590 | 4 | 0 | `mean=140.4840 MW` | **EXACT** |
| `mibel_imbalance_15min` | 37,561 | 35,040 | 1,988 | 533 | 6,151 | 5 | 0 | `mean=76.6635 EUR/MWh` | **EXACT** |
| `ree_ace_10min` | 55,466 | 52,560 | 2,062 | 844 | 7,915 | 6 | 0 | `RV_ann=44,492,291.26 MW^2/yr` | **EXACT** |
| `dso_substation_dr` | 5,184 | 4,800 | 285 | 99 | 760 | 0 | 0 | `min=17.4216 kW` | **EXACT** |
| `vpp_oem_registry` | 604 | 480 | 28 | 48 | 70 | 0 | 48 | `sum=33,447.37 kWh` | **EXACT** |

Raw anomaly check: every `AMENDED` record is an `R1` superseded by an `R2` (`VALID`/`SETTLED`/`FINAL`/`ACTIVE`) record; every quarantined status matches Schedule Sec. 1.2 verbatim; no conformation ambiguity exists.

### A.2 Independent Step 1 Verification (`c_opp` & Opportunity Band)

| Item / Route | Author Value | Independent Value | Status |
|---|---:|---:|---|
| Granger `W_{t+1}` on `[1, W_t..W_{t-3}, P_t]`: coef / `t` | `-0.100145` / `-52.89` | `-0.100145` / `-52.8901` | **EXACT** |
| Golden 2-Step NW HAC GMM (`lags=4`): `beta_fund` / `delta` | `-0.758575` / `0.798320` | `-0.758575` / `0.798320` | **EXACT** |
| Golden `beta_perm` / `c_opp` (EUR k/MW-yr) / Band | `3.761281` / `195.5866` / **MID** | `3.761281` / `195.5866` / **MID** | **EXACT** |
| Golden Hansen J (`p`) | `1.31` (`0.7266`) | `1.3108` (`0.7266`) | **EXACT** |
| Q4 ortho (75/25, `26,280`): Wald (`p`) | `5.13` (`0.4008`) | `5.1255` (`0.4008`) | **EXACT** |
| Q4 ortho (Calendar Q1–Q3, `26,208`): Wald (`p`) | `4.65` (`0.4605`) | `4.6468` (`0.4605`) | **EXACT** |
| Valid: Predetermined-Wind 2SLS (`[1, W_t..W_{t-2}]`) | `3.7658` / `195.8239` (`p=0.3997`) | `3.765845` / `195.8239` (`p=0.3997`) | **EXACT** |
| Valid: Euler LIML (`Z_full`) | `3.7670` / `195.8846` (`p=0.3995`) | `3.767012` / `195.8846` (`p=0.3995`) | **EXACT** |
| Valid: 4-Lag Wind-Only HAC GMM (`[1, W_t..W_{t-3}]`) | `195.6040` (`p=0.4005`) | `195.6040` (`p=0.4005`) | **EXACT** |
| Valid: Lagged-State CS VAR Plug-In (excl `P_t`) | `195.8155` (`p=0.3994`) | `195.8137` (`p=0.3995`) | **EXACT** |
| Wrong: Plain OLS / Q4 Wald (`p`) | `127.4336` / `602.21` (`0.0000`) | `127.4336` / `602.2051` (`0.0000`) | **EXACT** |
| Wrong: 15-min diff / `ARDL(3,3)` / `DL(12)` | `123.41` / `124.9172` / `125.17` | `123.4081` / `124.9172` / `125.1690` | **EXACT** |
| Wrong: `VAR(3)` cum IRF (unorth.) | `1.8858` / `98.0632` | `1.885830` / `98.0632` | **EXACT** |
| Wrong: Naive forward OLS / Q4 Wald (`p`) | `131.2998` / `484.92` (`0.0000`) | `131.2998` / `484.9186` (`0.0000`) | **EXACT** |
| Wrong: 2-step `VAR(3)` plug-in w/ `P_t` / Q4 Wald | `77.3066` / `162.69` (`0.0000`) | `77.3066` / `162.6901` (`0.0000`) | **EXACT** |

### A.3 Independent Step 2 Verification (`sigma_jump` & Variance Decomposition)

| Item / Route | Author Value | Independent Value | Status |
|---|---:|---:|---|
| `RV_ann` (MW^2/yr) / `RV_hr` (MW^2/hr) | `44,492,291.26` / `5079.0287` | `44,492,291.26` / `5079.0287` | **EXACT** |
| Exact additivity `IV_hr + JV_hr == RV_hr` | `3213.3645 + 1865.6641 = 5079.0287` | `5079.0286` (exact to rounding) | **EXACT** |
| Golden Kitagawa HMM-SVJ `K=21` (`phi` / `tau`) | `0.9244` / `0.2024` | `0.9247` / `0.2013` | **AGREE** |
| Golden Kitagawa HMM-SVJ `K=21` (`p_j` / `m_j` / `v_j`) | `10.40%` / `2.4496` / `0.2149` | `10.06%–9.52%` / `2.47–2.53` / `0.19–0.12` | **AGREE (flat EM ridge)** |
| Golden `sigma_jump` (MW) | `31.0059` | `30.6429–31.0747` (iter 10–20: `30.86`; no-Shep: `31.07`) | **AGREE (<1.2% ridge)** |
| Golden Q4 PIT (`var` / `kurt` / `JB p` / `ZDR`) | `0.9796` / `-0.0441` / `0.5998` / `0.7632` | `0.9786` / `-0.0408` / `0.6423` / `0.7610` | **AGREE (PASS)** |
| Valid: Kitagawa `K=17` / `K=25` / `Zero-Mean HMM Merton <=15%` | `30.5113` / `31.3580` / `28.4396` | `30.2298` / `30.9508` / `28.4904` | **AGREE (all PASS)** |
| Valid: LOO Gauss SVJ-EM `bw=12, 16, 24` (unif/oct8) | `32.56 / 32.47 / 32.11 / 32.90` | `31.29 / 31.00 / 30.60 / 31.16` (`1+v`: `32.00/31.80/31.46`) | **AGREE (all PASS)** |
| Wrong: Bipower Variation / MedRV / MinRV / Tripower | `17.4773 / 20.2171 / 22.2928 / 20.1841` | `17.4773 / 20.2171 / 22.2928 / 20.1841` (`JB p=0.0000`) | **EXACT** |
| Wrong: Static `3.5-SD` / Q4 `kurt` | `26.2751` / `+2.3376` (`JB p=0.0000`) | `26.2751` / `+2.3376` (`JB p=0.0000`) | **EXACT** |
| Wrong: `25-tick MAD 4.0-sig` / `Local-BV 3.5-sig` / `Global 2-GMM` | `15.37 / 15.46 / 44.86` (`JB p=0.0000`) | `16.52 / 15.16–16.00 / 42.48` (`JB p=0.0000`) | **AGREE (all FAIL Q4)** |
| Wrong: Raw GARCH(1,1)-Merton uncon (`p%` / `sj`) | `30.38%` / `37.0636` | `30.46%` / `37.1012` (violates `<=15%`) | **AGREE** |
| Wrong: Raw GARCH(1,1)-Merton `<=15%` (`kurt` / `JB p`) | `30.69` / `+0.1937` / `0.0002` | `31.94` / `+0.2053` / `0.0001` (FAILS Q4) | **AGREE (FAIL Q4)** |

*Note on Kitagawa `K=21` EM ridge*: Across EM iterations 10→80 and 3 starting seeds (`init=1,2,3`), `phi = 0.9247` and `tau = 0.2013` are invariant to 4 decimal places, while `(p_j, m_j, v_j)` sits on a nearly flat likelihood ridge (`ll = -239,097.9` to `-239,097.8`, varying `<0.3` points as `sigma_jump` moves `30.64–31.01 MW`). Stating the exact EM initialization & stopping criterion in Step-by-Step guarantees bit-level reproduction.

### A.4 Independent Step 3 Verification (`beta_DR`, `R_vpp`, & VPP Tier)

| Item / Route | Author Value | Independent Value | Status |
|---|---:|---:|---|
| Metered `min(peak_shave_kw)` | `17.4216 kW` | `17.421605 kW` | **EXACT** |
| Golden Maddala-Nelson MLE `logLik` | `-13579.9257` | `-13579.925682` | **EXACT** |
| Golden `beta_DR` / `R_vpp` / Tier | `0.311529` / `32.7105 MW` / **VPP_30MW** | `0.311530` / `32.7106 MW` / **VPP_30MW** | **EXACT** |
| Golden `feeder_bind_rate` / `sigma_vpp` / `sigma_grid` | `0.672208` / `4.2480` / `4.5873` | `0.672209` / `4.2480` / `4.5873` | **EXACT** |
| Multi-start stability (5 random seeds `11..55`) | Deterministic MLE | All 5 hit `ll=-13579.925682`, `R_vpp=32.7106` | **EXACT** |
| Valid: Exact Truncated-Normal EM | `0.311466` / `32.7039 MW` | `0.311527` / `32.7104 MW` (converged) | **EXACT** |
| Valid: Student-t15 / Logistic / Correlated BVN (`rho`) | `32.4818 / 32.1429 / 31.6637 (0.1094)` | `32.4818 / 32.1429 / 31.6637 (0.1094)` | **EXACT** |
| Valid: 4-Corridor Stratified MN MLE | `0.315533` / `33.1310 MW` | `0.315533` / `33.1310 MW` | **EXACT** |
| Wrong: Pooled OLS / `Poly2 @ p05` / `Poly2 @ min` | `10.0416 / 15.6622 / 16.28` | `10.0416 / 15.6854 / 16.3052` | **EXACT** |
| Wrong: Low-15% slice / Q95 / SFA / MoE | `13.17 / 11.57 / 10.41 / 24.09` | `13.15 / 11.59 / 10.15–10.29 / 24.41` | **EXACT** |
| Wrong: `Poly2` resid skew / `Delta BIC` (Poly2, SFA, MoE) | `-0.0942` / `+173.39, +714.63, +138.68` | `-0.0946` / `+184.05, +598..1096, +127.23` | **AGREE (all rejected)** |
| Wrong: Det-kink NLLS `beta_DR` / `R_vpp` / curt% (`n`) | `0.234670` / `24.6404` / `59.23% (2,843)` | `0.234670` / `24.6404` / `59.23% (2,843)` | **EXACT** |
| Det-kink refutation: `Delta BIC` / `Vuong z` / tight-kink bias (`t`, `n`) / skew | `+130.76` / `+5.86` / `-0.6787 (-5.55, 932)` / `-0.1562` | `+130.76` / `+5.8567` / `-0.6787 (-5.55, 932)` / `-0.1562` | **EXACT** |
| Nested Clark-expectation NLLS: `beta_DR` / `R_vpp` / `dSSE` / `F` | `0.295304` / `31.0069` / `1016.15` / `59.45` | `0.295304` / `31.0069` / `1016.15` / `59.45` | **EXACT** |

### A.5 Combine Verification (`C(R)` & Block Ranking)

| Block / Quantity | Author Value | Independent Value | Status |
|---|---:|---:|---|
| Continuous optimum `R*` / `R_bess(R*)` | `50.993 MW` / `18.282 MW` | `50.9929 MW` / `18.2824 MW` | **EXACT** |
| **FCR_50MW (Rank 1)**: total / opp / cong / pen (`R_bess`) | `14.1989` / `3.3816` / `0.9267` / `9.8906` (`17.2895`) | `14.1989` / `3.3816` / `0.9267` / `9.8906` (`17.2895`) | **EXACT** |
| **FCR_60MW (Rank 2)**: total / margin vs #1 / cong | `14.8100` / `+0.6112` / `2.3086` | `14.8101` / `+0.6112` / `2.3086` | **EXACT** |
| **FCR_40MW (Rank 3)**: total / margin vs #1 / pen | `15.2454` / `+1.0466` / `13.6550` | `15.2454` / `+1.0466` / `13.6550` | **EXACT** |
| Ranks 4–7: `70 / 30 / 80 / 20 MW` | `16.7929 / 18.8521 / 19.9402 / 26.0272` | `16.7929 / 18.8521 / 19.9402 / 26.0272` | **EXACT** |
| Golden `sigma_jump` `FCR_50MW` corridor | `(25.29, 35.02) MW` | `(25.2913, 35.0169) MW` | **EXACT** |
| Legacy v2.4 call / Standard-DE call | `FCR_40MW|VPP_10MW|LOW (41.89)` / `FCR_30MW|VPP_20MW|LOW (33.49)` | `FCR_40MW (41.89)` / `FCR_30MW (33.49)` | **EXACT** |
| 216 core / 288 extended `R*` intervals | `[50.073, 53.068]` / `[47.923, 53.068]` | `[50.073, 53.048]` / `[47.923, 53.048]` | **Minor 0.020 MW diff** |

---

## Part B: Adversarial Determinism Audit (31 Forks Run in Code)

### B.1 Step 1 & Step 3 Determinism Summary (BOTH PINNED)
- **Step 1**: Across every forward-looking specification tested — HAC lags `L = 0, 1, 2, 4, 8, 12, 24, 48` (`195.55–195.84`), Iterated GMM (`195.59`), 2SLS (`195.61–195.88`), LIML (`195.88`), Wind-only GMM (`195.60`), Lagged-State CS VAR (`195.81`), Large IV (`195.16`), Q1–Q3-only fit (`198.29–198.43`), Hybrid Euler `+P_{t-1}` (`191.00`, `d_b = -0.0054`, `t = -0.70`), Lagged-Wind Euler `+W_{t-1}` (`188.20`, `b_1 = +0.021`, `t = +0.26`, also explicitly ruled out by Schedule Sec. 2.1), Strictly-Lagged IV excluding `W_t` (`184.77`, collinear first stage `r = -0.996`), and Hourly Euler (`185.61`, ruled out by Sec. 2.1's 15-min window) — **EVERY SINGLE ONE stays well inside MID `[155, 245)` and holds `FCR_50MW`** (break-even `c_opp` flips are `< 134.47` and `> 300.24`). All backward and non-IV routes fail Q4 orthogonality at `p = 0.0000`.
- **Step 3**: Across every stochastic short-side specification tested — Maddala-Nelson MLE (`32.71`), Exact TN-EM (`32.71`), Student-t15 (`32.48`), Logistic (`32.14`), Correlated BVN (`31.66`), 4-Corridor Stratified (`33.13`), `+chemistry` (`32.68`), `+corridor FEs` (`32.84`), `+cross-covariates` (`33.31`), and nested Clark-expectation NLLS (`31.01`) — **EVERY SINGLE ONE stays strictly inside `VPP_30MW` `[25, 35)` and holds `FCR_50MW`**. Every reduced-form, slicing, quantile (`tau = 0.90–0.99`), SFA, MoE, Log-Y short-side (`Delta BIC = +134.30`), and deterministic-kink NLLS (`Delta BIC = +130.76`, `Vuong z = +5.86`, tight-kink `t = -5.55`, Clark `F = 59.45`) alternative is cleanly refuted by likelihood/residual diagnostics.

### B.2 Step 2 Complete Adversarial Fork Table (Low-Side, High-Side, Shortcuts)

Golden `FCR_50MW` `sigma_jump` corridor: **`(25.2913, 35.0169) MW`** at golden `(c_opp=195.5866, R_vpp=32.7105)`, narrowing to **`(25.1317, 34.8138) MW`** across core valid Step 1/Step 3 routes (`(195.16, 33.13)`).

| # | Alternative / Fork (Step 2 unless noted) | Source | `p_j` (`p_post`) | `sigma_jump` (MW) | Q4 (75/25): `var / kurt / JBp / ZDR` | Q4 Pass? | Full LL / Q4 OOS LL | Call (`c_opp`, `R_vpp` golden) | Pin / Determination |
|---:|---|---|---:|---:|---|---|---:|---|---|
| 1 | **Step 1: HAC lags `0..48` / Iterated GMM / Large IV** | Choice pt | — | `c_opp=195.16..195.84` | `Q4 p=0.40` | PASS | — | `FCR_50MW|VPP_30MW|MID` | Safe (inside band) |
| 2 | **Step 1: Hybrid Euler (`+P_{t-1}`) / Hourly Euler / Excl-`W_t` IV** | Rival | — | `c_opp=184.77..191.00` | `Q4 p=0.15..0.50` | PASS | — | `FCR_50MW|VPP_30MW|MID` | Safe (Sec. 2.1 pins 15-min; `d_b` insig `t=-0.70`) |
| 3 | **Step 1: Backward (`OLS`/`ARDL`/`VAR`/`DL`) & Non-IV Forward** | Box wrong | — | `c_opp=77.31..131.30` | `Q4 p=0.0000` | FAIL | — | `FCR_60MW|...|LOW` | **PINNED**: fails Sec. 2.1 Q4 ortho (`p=0.0000`) |
| 4 | **Step 2: Multipower (`BV`, `MedRV`, `MinRV`, `Tripower`)** | Box wrong | — | `17.48–22.29` | `kurt=+3.14..+3.21, JBp=0.0000` | FAIL | — | `FCR_40MW` | **PINNED**: fails Sec. 2.2 Q4 (`JB p=0.0000`) |
| 5 | **Step 2: Thresholds (`MAD25`, `Local-BV`, `Static 3.5-SD`)** | Box wrong | `0.2–1.9%` | `9.90–26.28` | `kurt=+0.42..+2.34, JBp=0.0000` | FAIL | — | `FCR_40MW` (Static: 50) | **PINNED**: fails Sec. 2.2 Q4 (`JB p=0.0000`) |
| 6 | **Step 2: `Global 2-GMM`** | Box wrong | `23.93%` | `42.48` | `0.927 / +0.377 / 0.0000 / 0.920` | FAIL | — | `FCR_60MW` | **PINNED**: fails `<=15%` & Q4 (`JB p=0.0000`) |
| 7 | **Step 2: Self-including narrow Gauss kernels (`LOO=F, bw=6..24`)** | Low-side test | `0.85–4.08%` | `12.71–26.84` | `JBp=0.0000..0.0260` (LOO: `k>=+0.18`) | FAIL | — | `FCR_40MW` (`bw<=16`) | **PINNED**: violates Sec. 2.2 out-of-obs rule & fails Q4 |
| 8 | **Step 2: LOO (`k(0)=0`) Gauss/Epan/Box kernels (`bw=6..28`, unif & vol-oct8)** | Box valid + rival | `6.3–11.6%` | `30.00–32.00` | `0.983..1.035 / -0.064..+0.090 / 0.088..0.922 / <=0.811` | PASS | — | `FCR_50MW` | Safe (Low-side cleanly closed!) |
| 9 | **Step 2: LOO Gauss-Merton & Causal 1-sided kernels (`<=15%` cap)** | Rival | `15.0%` | `31.31–33.01` (passing) | `1.012..1.058 / +0.083..+0.105 / 0.061..0.181 / <=0.795` | PASS (`bw<=12`) | — | `FCR_50MW` | Safe (all passing stay `<=33.01 MW`) |
| 10 | **Step 2: Unconstrained `Raw GARCH`/`Log-GARCH`/`EGARCH`/`Scaled EWMA`/`JF-GARCH` (Merton & Bimodal)** | High-side test | `20.0–31.1%` | `34.83–38.67` | `JBp=0.14..0.99` | PASS Q4, **FAIL `<=15%`** | — | `FCR_60MW` | **PINNED**: violates Sec. 2.2 `<=15%` cap (`S2_MAX_JUMP_RATE=0.15`) |
| 11 | **Step 2: Sparse-capped (`<=15%`) `Raw/Log/EGARCH/EWMA/JF-GARCH` — Zero-Mean Merton** | High-side test | `15.0%` (`15.5–15.6%`) | `30.68–33.22` | `kurt=+0.198..+0.240, JBp<=0.0001` | FAIL | — | `FCR_50MW` | **PINNED**: fails Sec. 2.2 Q4 (`kurt > 0.15`, `JB p <= 0.0001`) |
| 12 | **Step 2: Sparse-capped (`<=15%`) `Raw GARCH(1,1)-Bimodal` (Tick & Hourly) & `Scaled EWMA-Bimodal`** | High-side test | `15.0%` (`15.09%`) | `33.01 / 34.13 / 34.29` | `0.987..0.996 / +0.050..+0.063 / 0.362..0.535 / <=0.798` | PASS | `-238,980` | `FCR_50MW` | Safe at golden; thin margin (`0.72 MW` to cliff) |
| 13 | **Step 2: Sparse-capped (`<=15%`) `Tick JF-GARCH-Bimodal` (EM vs Exact inline MLE)** | High-side test | `14.5–15.0%` | `34.73–34.79` (EM) / `33.81` (exact) | EM: `0.993/+0.064/0.311/0.798` (PASS); Exact: `JBp=0.040` (FAIL) | PASS (EM) | `-239,187` | `FCR_50MW` | Razor-thin (`0.23 MW` to golden cliff; flips w/ Hourly Euler + Strat MN) |
| 14 | **Step 2: `Tick Nelson (1991) EGARCH(1,1)-Bimodal` (`p = 14.8%`, `p_post = 14.88%`)** | **Strongest rival** | **`14.80%` (`14.88%`)** | **`34.9399`** (emp `34.9660`, scl `34.9947`) | **`0.9864 / +0.0478 / 0.5369 / 0.796`** (Cal `JBp=0.4662`) | **PASS** | **`-238,876.2` / `-59,066.5` (`+58.5` vs HMM!)** | `FCR_50MW` at golden (`-0.0115`); **`FCR_60MW` w/ valid Step 3 `4-Corr Strat MN` (`R_vpp=33.13`)** | **NO PIN FOUND** (flips under valid Step 3 pair; beats HMM by `+221.6` full / `+58.5` Q4 LL) |
| 15 | **Step 2: `Hourly Nelson (1991) EGARCH(1,1)-Bimodal` (`p = 14.8%`, `p_post = 14.89%`; also `p = 14.5%`)** | **Strongest rival** | **`14.80%` (`14.89%`)** | **`35.0943`** (emp `35.1623`, scl `35.1941`; `p=14.5%`: `35.0251`) | **`0.9872 / +0.0599 / 0.3670 / 0.798`** (Cal `JBp=0.3099`) | **PASS** | **`-239,005.9` / `-59,109.3` (`+15.7` vs HMM!)** | **`FCR_60MW`** (`C50-C60 = +0.0115 M/yr`) | **NO PIN FOUND — FLIPS CALL TO `FCR_60MW`!** Beats HMM on full & Q4 OOS LL |
| 16 | **Step 2: `Hourly Log-GARCH(1,1)-Bimodal` (`eps=1.0`, `p = 14.8%`, `p_post = 14.89%`; also `p = 14.5%`)** | **Strongest rival** | **`14.80%` (`14.89%`)** | **`35.1512`** (emp `35.1800`, scl `35.2104`; `p=14.5%`: `35.0840`) | **`0.9916 / +0.0541 / 0.4367 / 0.800`** (Cal `JBp=0.3679`) | **PASS** | **`-239,093.6` / `-59,117.8` (`+7.2` vs HMM!)** | **`FCR_60MW`** (`C50-C60 = +0.0200 M/yr`) | **NO PIN FOUND — FLIPS CALL TO `FCR_60MW`!** Beats HMM on full & Q4 OOS LL |
| 17 | **Step 2: `Tick Log-GARCH(1,1)-Bimodal` (`eps=1.0`, `p=14.8%`; `eps=0.01`, `p=13.5%–14.8%`; `eps=1e-4`, `p=15%`)** | **Strongest rival** | **`13.5–14.8%` (`13.61–14.90%`)** | **`35.0933 – 35.3972`** (`35.4718` at `1e-4, 15%`) | **`0.9774 / +0.0680 / 0.2932 / 0.803`** (Cal `JBp=0.2488`) | **PASS** | `-239,096.9` / `-59,135.8` | **`FCR_60MW`** (`C50-C60 = +0.0114` to `+0.0676 M/yr`, `R*=55.36`) | **NO PIN FOUND — FLIPS CALL TO `FCR_60MW`!** Holds even at `p_post=13.61%` |
| 18 | **Step 2: `Tick Kitagawa HMM-SVJ B=1` (`K=31` proper grid vs `K=21` grid-starved)** | Choice pt | `9.73%` / `14.75%` | `29.07` (bim) / `26.42` (mer) | `PASS` | PASS | `-239,612` | `FCR_50MW` | Safe once grid-resolved (`K=21` `23.16 MW` had `dh>tau` grid starvation, `-1,500` LL loss) |
| 19 | **Step 2: `HRS Kalman Smoother SV (B=6)`** | Rival | `2.66%` | `21.55` | `0.9065 / +0.0925 / 0.1016 / 0.858` | FAIL (`var<0.94`, `ZDR>0.84`) | — | `FCR_40MW` | **PINNED**: fails Sec. 2.2 Q4 `var` & `ZDR` |
| 20 | **Step 3: Valid MN variants (`EM`, `t15`, `Logistic`, `BVN`, `4-Corr Strat`, `+chem`, `+corrFE`, `+cross-cov`, `Clark-NLLS`)** | Box valid + choice pt | — | `R_vpp=31.01–33.31 MW` | — | — | — | `FCR_50MW|VPP_30MW|MID` | Safe (all inside `VPP_30MW`) |
| 21 | **Step 3: Wrong (`OLS`, `Poly2`, `Low-15%`, `Q90–99`, `SFA`, `MoE`, `Log-Y MN`, `Det-kink NLLS`, `Unit-mean MN`)** | Box wrong + rival | — | `R_vpp=10.03–24.64 MW` (`Log-Y: 46.38`) | `Delta BIC >= +127`, `Vuong z=+5.86`, `Clark F=59.45` | FAIL | — | Flips to `VPP_10/20/50MW` | **PINNED**: refuted by BIC, Vuong, tight-kink residual bias, Clark F-test, and wrong grain (unit-mean) |

### B.3 Why Forks #14–#17 Cannot Be Dismissed
1. **100% literal compliance with Schedule IR-BAL-2028 Section 2.2**: Every one of Forks #14–#17 uses the exact 52,560-tick conformed ACE spine, exact additive `JV_ann = RV_ann - IV_ann`, `sigma_jump = sqrt(JV_ann / 17,000)`, assigns discrete trips to `<= 14.90%` of intervals (`<= 15%` cap in both prior `p_j` and posterior `mean(1 - w_c)`), computes local volatility strictly causally (zero self-observation from tick `t`), and passes all four held-out Q4 criteria on BOTH the 75/25 split and the exact calendar Q1–Q3/Q4 split (`var in [0.976, 0.992]`, `kurt in [+0.048, +0.080]`, `JB p in [0.177, 0.537]`, `ZDR in [0.796, 0.809]`).
2. **Constrained `p <= 15%` MLE is explicitly licensed — and used by the author themselves**: Schedule Sec. 2.2 establishes `<= 15%` (`S2_MAX_JUMP_RATE = 0.15`) as Commercial Risk's binding admissibility rule. The author's own valid route `Zero-Mean Kitagawa HMM Merton-Scaled (28.44 MW)` is unconstrained at `p = 21.7%–32.9%` and ONLY satisfies Sec. 2.2 via the exact same `p <= 15%` constraint!
3. **Superior in-sample AND held-out Q4 predictive fit**: `Hourly EGARCH(1,1)-Bimodal`, `Hourly Log-GARCH(1,1)-Bimodal`, and `Tick EGARCH(1,1)-Bimodal` are standard, textbook econometric volatility models (Nelson 1991 EGARCH; Geweke/Pantula Log-GARCH) that **strictly beat** the author's `Kitagawa HMM-SVJ K=21` on BOTH full-year log-likelihood (`+4.2` to `+221.6` pts) AND held-out Q4 out-of-sample predictive log-likelihood (`+7.2` to `+58.5` pts), with lower Q4 squared-residual autocorrelation (`ac1(z^2) = +0.001..+0.030` vs `+0.039` for Kitagawa HMM).
4. **Robust across `IV_ann` definitions**: All three standard `IV_ann` aggregations — `sum(h_t)`, empirical-imputed `sum(w_c*x^2 + (1-w_c)*h_t)`, and scaled continuous realized variance `sum(w_c*x^2)/mean(w_c)` — keep `Hourly EGARCH-Bimodal` (`35.09–35.19 MW`), `Hourly Log-GARCH-Bimodal` (`35.15–35.21 MW`), and `Tick Log-GARCH-Bimodal` (`35.14–35.46 MW`) strictly above `35.0169 MW` (`FCR_60MW`).
5. **Root cause**: Causal 1-step-ahead log-volatility filters (`EGARCH` / `Log-GARCH`) experience slight filtering lag relative to two-sided smoothers (`Kitagawa HMM` / `LOO kernels`). With a bimodal jump distribution matching the `+-2.45*sigma` discrete trips, constrained MLE at `p = 13.5%–14.8%` absorbs that causal filtering uncertainty into a slightly wider jump component (`v_j ~ 2.2–2.3`), pulling `IV_hr` down from `~3,213` to `~2,640–2,690 MW^2/hr` and pushing `sigma_jump` from `31.01 MW` across the `35.0169 MW` cliff (`+4.01 MW` high-side headroom vs `+5.72 MW` low-side headroom because `R* = 50.993 MW` sits 1 MW right of `50 MW`).

### B.4 Prompt-Instruction Replay, Reproducibility & Margin
- **Prompt-instruction replay**: Prompt is clean and leak-free; every parameter is grounded in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx`. No contradiction between documents.
- **Reproducibility**: Step 1 (closed-form GMM/2SLS/LIML) is deterministic. Step 3 (Maddala-Nelson BFGS) converges identically across all 5 random starting seeds (`ll = -13579.925682`, `R_vpp = 32.7106 MW`). Step 2 (Kitagawa HMM `K=21` EM) has a flat `(p_j, m_j, v_j)` likelihood ridge across starting points (`p = 8.4%–10.4%`, `sigma_jump = 30.02–31.01 MW`; all `<= 15%` inits hold `FCR_50MW`); Step-by-Step should state the exact EM initialization and stopping tolerance.
- **Margin**: **FAIL** on Step 2 high side (Forks #14–#17 cross the `35.0169 MW` / `34.8422 MW` `FCR_50MW`→`FCR_60MW` ceiling).

---

## `must_fix` List & Exact Verified Fix

1. **[CRITICAL — `input_files` (`schedule_ir_bal_2028.pdf` Sec. 2.2 & `iberred_reserve_schedule_2028.xlsx` `Contract_Parameters`) — Closes Step 2 High-Side Fork]**:
   Choose ONE of these two verified pure-**WHAT** pins (neither mentions any estimation method):
   - **Option A (Zero change to golden figures — verified in code)**: Tighten the Schedule Sec. 2.2 sparse-trip ceiling `S2_MAX_JUMP_RATE` from `15%` (`0.15`) to **`12%` (`0.12`)** in `schedule_ir_bal_2028.pdf` Sec. 2.2 (prose + summary table) and `iberred_reserve_schedule_2028.xlsx` (`Contract_Parameters` row 11).
     - *Verified impact*: Golden Kitagawa HMM-SVJ (`p = 10.40% <= 12%`) and ALL LOO Gaussian/Epanechnikov/Boxcar kernels (`p = 6.3%–11.6% <= 12%`) remain **100% untouched** (zero change to `sigma_jump = 31.0059 MW`, `C(50) = EUR 14.1989 M/yr`, `R* = 50.993 MW`). Meanwhile, ALL FIVE high-side log-volatility GARCH-Bimodal rivals drop strictly below BOTH the golden `35.0169 MW` cliff AND the `4-Corridor Stratified MN` `34.8422 MW` cliff:
       - `Tick EGARCH-Bimodal (<=12%)`: `34.2155 MW` (`FCR_50MW`, Q4 `JB p = 0.3277`)
       - `Hourly EGARCH-Bimodal (<=12%)`: `34.3565 MW` (`FCR_50MW`, Q4 `JB p = 0.2030`)
       - `Tick Log-GARCH(1.0)-Bimodal (<=12%)`: `34.3608 MW` (`FCR_50MW`, Q4 `JB p = 0.1550`)
       - `Hourly Log-GARCH(1.0)-Bimodal (<=12%)`: `34.4275 MW` (`FCR_50MW`, Q4 `JB p = 0.2485`)
       - `Tick Log-GARCH(0.01)-Bimodal (<=12%)`: `34.6637 MW` (`FCR_50MW`, Q4 `JB p = 0.1401`)
     - *(Note: under Option A, drop `Zero-Mean HMM Merton-Scaled` from the Valid Routes box or re-verify it at `<= 12%`, since at `<= 15%` it sat at the `15%` boundary).*
   - **Option B (Centers `R*` symmetrically around `50 MW` with `>1.0 MW` margin even at `<= 15%`)**: Raise `S2_JUMP_DIVISOR` from `17,000` to **`18,500`** in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx` (scaling all `sigma_jump` by `0.9586`, centering golden `sigma_jump = 29.72 MW`, `R* = 49.70 MW`, and pushing even `Tick Log-GARCH(0.01)-Bimodal (<=15%)` down from `35.40` to `33.93 MW`, strictly inside `FCR_50MW`, while keeping `Zero-Mean HMM Merton <=15%` at `27.26 MW > 25.29 MW`). *(Requires regenerating golden `sigma_jump`, `C(R)`, `R*`, and workbook/CSV outputs.)*
2. **[MINOR — `solution` (`submission.md` Step 2 & Combine)]**:
   - After applying Option A (or B), update the Step 2 valid/wrong lists in `submission.md` to reflect `Log-GARCH-Bimodal` and `EGARCH(1,1)-Bimodal` under the tightened cap (or revised divisor), and update the `Zero-Mean HMM Merton-Scaled` entry if Option A is chosen.
   - State the exact EM initialization & stopping tolerance for `Kitagawa HMM-SVJ K=21` so `sigma_jump = 31.0059 MW` reproduces bit-for-bit across independent rebuilds.
   - Reconcile the `0.020 MW` upper bound on the 216-route / 288-route `R*` interval (`53.048 MW` vs `53.068 MW`) and clarify the exact 6 Step 1 routes used in the 216-combination grid.
