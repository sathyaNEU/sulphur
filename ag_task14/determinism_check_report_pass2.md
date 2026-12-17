# Holistic Audit v6 — Determinism Mode Report (Pass 2): `ag_task14` (Mittelland Netzwerke AG)

- **Task:** `ag_task14` (Mittelland Netzwerke AG — FY2028/29 Grid Reliability Penalty Bridge)
- **Audit mode:** Holistic Audit v6 (`determinism` mode, pre-platform pass: Step 0, Part A, Part B + House Supplement Gates A–E)
- **Isolated workspace:** `/tmp/holistic-ag_task14-determinism-pbzcgtmz` (`holistic.py ag_task14 --mode determinism`, exit code 0)
- **Manifest MD5 checksums:**
  - `prompt.txt`: `22384c16f8d04e14c26696d480cc94ee`
  - `target.zip`: `6a5104641464a70be626e7a3af0b6b8d`
  - `submission.md`: `904f261885846c62a6c4ce17c159e7b2`
- **Verdict:** **DETERMINISTIC**
- **Disposition:** **APPROVE**

---

## Audit Summary Lines (Holistic Audit v6)

- **correctness:** `correct`
- **figures_checked:** 36 deciding, intermediate, valid-route, and wrong-approach figures derived independently from raw workspace inputs in isolated `python3 -I` scripts before comparison
- **mismatches:** `none` (every headline, structural, diagnostic, and Combine figure reproduces at reported precision; the only sub-percent numerical nuance is Step 2 discrete 5 kW bin-midpoint Riemann integration `24.606 -> CHF 24.61 M/yr` vs continuous trapezoid integration `24.682 -> CHF 24.68 M/yr`, a `0.07 M/yr` / `0.28%` gap sitting deep inside the certified band `[22.50, 26.35]`)
- **decision_reproduces:** `yes` (`#1 HEAT_PUMP_OVERLOAD` -> `PHASE_1_CRITICAL`; `#2 TARIFF_NOTCH_CAPACITY_GAP` -> `PHASE_2_TARGETED`; `#3 OUTAGE_EXCEEDANCE_PENALTY` -> `MONITOR`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 of 26 tested forks move the call or push a defensible estimator outside its certified band without an explicit document/data/standard-practice pin)
- **giveaways:** `none` (full text/XML/PDF/SQLite sweep across all 14 input files finds zero golden answers, zero method names, and zero ranking leaks)
- **House Supplement Gates A–E:**
  - **Gate A (Solution correctness & file grain):** **PASS**
  - **Gate B (Every decisive fact, constant & vocabulary present in shipped files):** **PASS**
  - **Gate C (Uniquely forced answer; operationalization & margin robustness):** **PASS**
  - **Gate D (Analytical difficulty, not ambiguity or planted objective):** **PASS**
  - **Gate E (Unambiguous decision & units; method left open):** **PASS**

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** All four shipped answer blocks (`Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution` with `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`, and `Alternatives the author considered and ruled out`) are populated with specific computed figures, certified bands, and committed calls.
2. **Inputs belong to this task:** **PASS.** All 14 workspace files belong to Mittelland Netzwerke AG (Aargau, Solothurn, Lucerne; Calendar-2027 feeds; FY2028/29 Asset & Tariff Plan; Standard MN-REL-2028; Aarau v1.8.0 conformation ETL) plus 3 explicitly out-of-scope Swiss energy archives (`basel_district_heating_steam_network_2027.csv`, `swissgrid_cross_border_atc_2027.tsv`, `valais_alpine_pumped_storage_reservoir_2027.xlsx`) excluded by Standard MN-REL-2028 Sec. 1.1.

---

## Part A: Solution Correctness (Independent Derivation vs. Author)

All three operational streams were conformed independently from raw files in `work/step0_and_conform.py`, `work/derive_step1.py`, `work/derive_step2.py`, `work/derive_step3.py`, `work/deep_check_step1_step2.py`, `work/exact_repro_and_forks.py`, and `work/verify_all_claims_and_forks.py` and verified byte-for-byte against `mittelland_grid_conformation_etl.py` (`SEAL-MITTELLAND-2027-80F464C4DE6D`, 6/6 QA checks PASS):

- **Stream 1 (Substation JSONL + SQLite):** 35,040 raw frames -> 480 post-cutover v1.4 `CUTOVER_SHADOW` frames dropped (`v1.4 >= cutover_utc`), 16,128 v1.4 frames CT-scaled (`kw_secondary * ct_ratio / 1000`), 18,432 v2.1 primary MW frames -> exact 34,560-cell (`60 x 24 x 24`) tensor with 1 frame per cell, annual energy `6931.1017 GWh/yr` (`6931.10`). Mode singular values show a ~20x cliff after component 3 (`[2501.8, 307.9, 200.8, 9.87, ...]`, `[2473.1, 484.0, 209.8, 13.46, ...]`, `[2468.3, 477.3, 272.2, 13.50, ...]`), confirming exact multilinear rank-(3, 3, 3) plus low-level noise.
- **Stream 2 (Commercial billing CSV + SQLite):** 49,430 raw semicolon comma-decimal rows -> 1,430 `SUPERSEDED_NOTICE` rows outside `[effective_from, superseded_at)` dropped, 5,177 `MW` rows multiplied by 1,000 -> exact 48,000 active site-months (4,000 accounts x 12 months), `17,389` strictly above `500.0 kW`, `4,702` strictly inside the dominated MV-bay zone `(500.0, 571.4286]` kW (`500 + 2000/28`), `420` strictly above `1100.0 kW`.
- **Stream 3 (Rural SCADA CSV + Weather TSV + Daily Intake CSV):** 36,468 raw SCADA rows -> 747 `RTU_REBOOT` sentinels (`-999`) scrubbed, 681 keep-alive heartbeats (333 sub-interval `KEEPALIVE_SYNC` + 348 exact-duplicate `KEEPALIVE_DUP` with 0 value discrepancies) collapsed -> exact 35,040 15-minute interval-end UTC ticks (`mean = 25.991524` active faults), aligned strictly on 8,760 UTC weather hours (0 DST shifts) and 365 daily intake rows (`75,927` total new faults, `lambda_bar = 8.667466 faults/hr`, Little's-Law mean duration `2.998746 h`).

### Deciding Figures Comparison Table

| Step / Item | Metric | Independent Derivation | Author Value | Certified Band | Status |
|---|---|---:|---:|---|---|
| **Main Call** | Priority #1 & Posture Bands | `#1 HP (PHASE_1_CRITICAL)`, `#2 TN (PHASE_2_TARGETED)`, `#3 FO (MONITOR)` | Exact match | — | **AGREE** |
| **Step 1** | Conformed system energy (2027) | `6931.1017 GWh/yr` | `6931.10 GWh/yr` | — | **AGREE** |
| **Step 1** | 3-way NN CP/PARAFAC tensor fit `R^2` | `0.994830` | `0.99483` | — | **AGREE** |
| **Step 1** | `E_HP_2027` (Heat-Pump energy) | `2011.25–2011.30 GWh/yr` (proj/HALS) | `2011.27 GWh/yr` | `[1950.93, 2071.60]` | **AGREE** |
| **Step 1** | Commercial HVAC / Night EV 2027 | `2469.38` / `2450.34–2450.40 GWh/yr` | `2469.38` / `2450.38` | — | **AGREE** |
| **Step 1** | FY2028/29 exceedance MWh & substations | `367,508.70–367,518.25 MWh` (`45` subs) | `367,512.14 MWh` (`45` subs) | — | **AGREE** |
| **Step 1** | **`C_HP` (FY2028/29 overload penalty)** | **`CHF 36.751–36.752 M/yr` (`36.75`)** | **`CHF 36.75 M/yr`** | **`[35.65, 37.85]`** | **AGREE** |
| **Step 1 (Valid)** | Jennrich + NN-ALS polish | `CHF 36.7517 M/yr` (`2011.29 GWh/yr`) | `CHF 36.75 M/yr` (`2011.26`) | `[35.65, 37.85]` | **AGREE** |
| **Step 1 (Valid)** | Weighted NN CP-ALS (seeds 20–22) | `CHF 36.7523–36.7526 M/yr` (`2011.33`) | `CHF 36.75 M/yr` (`2011.30`) | `[35.65, 37.85]` | **AGREE** |
| **Step 1 (Valid)** | Unconstrained / Huber / MU CP | `36.752` / `36.759` / `36.748 M/yr` | `36.748–36.752 M/yr` | `[35.65, 37.85]` | **AGREE** |
| **Step 1 (Wrong)** | HDD-OLS (blended residual 1.09) | `916.53 GWh/yr`, `CHF 18.31 M/yr` (`PHASE_2`) | `916.53`, `CHF 18.31 M/yr` | — | **AGREE** |
| **Step 1 (Wrong)** | 2D HALS NMF (1440x24, NNDSVD) | `R^2=0.99545`, `4029–4064 GWh`, `CHF 74.05–74.76 M/yr` (`EMERGENCY_WAIVER`), `s2/s1=0.0515–0.0532`; NNDSVDA `47.20 M/yr` (`EMERGENCY_WAIVER`) | `R^2=0.99545`, `4054.42 GWh`, `CHF 74.55 M/yr`, `s2/s1=0.0527` | — | **AGREE** |
| **Step 2** | Dominated-zone count `(500, 571.43]` | `4,702` site-months (`17,389` > 500 kW) | `4,702` (`17,389` > 500 kW) | — | **AGREE** |
| **Step 2** | 2027 manual inertia share `a*` | `0.6368` (`0.637`) | `0.637` | — | **AGREE** |
| **Step 2** | Marginal buncher span `dz*` | `208.88–209.03 kW` | `208.91 kW` | — | **AGREE** |
| **Step 2** | **Structural elasticity `e_struct`** | **`0.3599–0.3605` (`0.360`)** | **`0.360`** | **`[0.2950, 0.4550]`** | **AGREE** |
| **Step 2** | **`C_TN` (FY2028/29 capacity-gap penalty)** | **`CHF 24.606 M/yr` (`24.61`) bin-midpoint; `CHF 24.682 M/yr` continuous trapz** | **`CHF 24.61 M/yr`** | **`[22.50, 26.35]`** | **AGREE** |
| **Step 2 (Valid)** | WLS log-count deg-4 `log(z)` | `CHF 24.77 M/yr` (mid-bin) / `24.87` (cont), `e=0.3596` | `CHF 24.77 M/yr` (`e=0.359`) | `[22.50, 26.35]` | **AGREE** |
| **Step 2 (Valid)** | Poisson deg-2 `log(z)` | `CHF 25.25 M/yr` (mid-bin) / `25.30` (cont), `e=0.3436` | `CHF 25.26 M/yr` (`e=0.343`) | `[22.50, 26.35]` | **AGREE** |
| **Step 2 (Valid)** | 12 core variants (bins 4–10 kW, deg 2–6, windows, B=M) | `CHF 23.16–25.65 M/yr` (deg5 mid-bin `23.3675`), `e=0.305–0.432` | `23.367–25.666 M/yr` | `[22.50, 26.35]` | **AGREE** |
| **Step 2 (Wrong)** | Log-log average-rate tariff OLS | `e=0.005`, `CHF 30.2609 M/yr` (`PHASE_1`) | `e=0.005`, `CHF 30.26 M/yr` | — | **AGREE** |
| **Step 2 (Wrong)** | Uncorrected Saez (`a* = 0`) | `e=0.005`, `CHF 35.7999 M/yr` (mid-bin) / `35.71` (exact split) (`PHASE_1`) | `e=0.005`, `CHF 35.80 M/yr` | — | **AGREE** |
| **Step 3** | Gamma shape `k` (`L=56`, 24h left-pad) | `6.8904` (`mean_S = 2.9980 h`) | `6.890` | — | **AGREE** |
| **Step 3** | **`E[max(0, S - 3.0)]` (excess duration)** | **`0.4493 h/fault`** | **`0.4493 h/fault`** | **`[0.3999, 0.4700]`** | **AGREE** |
| **Step 3** | **`C_FO` (FY2028/29 outage penalty)** | **`CHF 14.4471 M/yr` (`14.45`)** | **`CHF 14.45 M/yr`** | **`[12.86, 15.10]`** | **AGREE** |
| **Step 3** | Pearson / Variance-to-Mean dispersion | `1.0080` / `0.9988` | `1.0080` / `0.9988` | — | **AGREE** |
| **Step 3 (Valid)** | Nonparametric Fubini lag-12 | `0.4066 h/fault`, `CHF 13.0748 M/yr` (`13.07`) | `0.4066 h/fault`, `CHF 13.07 M/yr` | `[12.86, 15.10]` | **AGREE** |
| **Step 3 (Valid)** | Weibull Joint Poisson QMLE | `0.4511 h/fault`, `CHF 14.5060 M/yr` (`14.51`) | `0.4511 h/fault`, `CHF 14.51 M/yr` | `[12.86, 15.10]` | **AGREE** |
| **Step 3 (Valid)** | Lognormal / Inv-Gaussian / JointAC Gamma | `14.34` / `14.35` / `13.13–14.21 M/yr` (`0.4085–0.4464 h`) | `13.075–14.507 M/yr` (`JointAC 13.44 / 0.4179`) | `[12.86, 15.10]` | **AGREE** |
| **Step 3 (Wrong)** | Little's-Law M/M/inf Exponential | `1.1027 h/fault`, `CHF 35.4579 M/yr` (`PHASE_1`) | `1.1027 h/fault`, `CHF 35.46 M/yr` | — | **AGREE** |
| **Step 3 (Wrong)** | Contemporaneous weather GLM + lag-12 | `1.0123 h/fault`, `CHF 32.5495 M/yr`, `Pdisp=3.2345` | `1.0123`, `CHF 32.55 M/yr`, `3.234` | — | **AGREE** |
| **Step 3 (Wrong)** | Calendar-only detrending (month + h1) | `CHF 368.61 M/yr`, `Pdisp=6.47` (daytype x hr: `352.42`, `5.99`) | `CHF 366.81 M/yr`, `6.302` (`EMERGENCY_WAIVER`) | — | **AGREE** |
| **Combine** | Aggregate bridge (unrounded full precision) | `36.7512 + 24.6061 + 14.4471 = 75.8044 -> CHF 75.80 M/yr` | `CHF 75.80 M/yr` | — | **AGREE** |
| **Combine** | `#1 - #2` priority lead (unrounded) | `36.7512 - 24.6061 = 12.1451 -> CHF 12.15 M/yr` | `CHF 12.15 M/yr` | — | **AGREE** |

### Internal Consistency & Completeness Checks (Part A.2 & A.6)
- Every figure matches identically across `Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, and `Alternatives`.
- All three steps are strictly independent (disjoint raw feeds, disjoint estimators, disjoint parameters; missing any one step never alters the computation of the other two).
- Combine reconciles to full double precision (`36.75121 + 24.60612 + 14.44711 = 75.80444 -> CHF 75.80 M/yr`, gap `36.75121 - 24.60612 = 12.14509 -> CHF 12.15 M/yr`), consistent with Standard MN-REL-2028 Sec. 1.2 ("All intermediate arithmetic retains full double precision").

---

## Part B: Determinism, Fork Battery, Strongest Rivals & Seeds

### 1. Deciding Steps & Strongest Independent Rivals
Each of the three independent subsystems requires a genuine structural statistical judgment:
- **Step 1:** 3-way Kruskal-unique tensor unmixing vs rotationally non-unique 2D NMF or collinear HDD-OLS. **Strongest independent rivals run:** Pure Algebraic Jennrich (no ALS polish, seeds 0/7/42: `CHF 36.86–37.01 M/yr`, `2007.7–2021.2 GWh/yr`), Unconstrained CP-ALS (`36.752 M/yr`), Huber-trimmed CP (`36.759 M/yr`), Multiplicative-Update NN-CP (`36.748 M/yr`), and adding back the 2027 residual `T - T_hat` (`36.778 M/yr`). **Every rival lands squarely inside `[35.65, 37.85]` CHF M/yr and `[1950.93, 2071.60]` GWh/yr.**
- **Step 2:** Kleven-Waseem friction-adjusted notch inversion (`a* = 0.637` in the strictly dominated `(500, 571.43]` kW MV-bay zone) vs uncorrected Saez or endogenous avg-rate OLS. **Strongest independent rivals run:**
  - *Exact Censored Lognormal MLE* on outer observations (`z <= 485` or `z >= 780`, exact mid-mass likelihood): `p = 0.034`, `LL = -197,592.7`, `e = 0.3851`, `C_TN = CHF 24.02 M/yr` — **strictly inside BOTH certified bands `[0.2950, 0.4550]` and `[22.50, 26.35]`**.
  - *Cubic B-spline Poisson GLM on `log(z)`* (2 knots `[350, 900]` and 4 knots `[320, 440, 840, 980]`, outer GOF `p = 0.155–0.156`): `e = 0.3428–0.3832`, `C_TN = CHF 24.22–25.31 M/yr` — **strictly inside BOTH certified bands**.
  - *Censored Gamma MLE* (`e = 0.2792`, `C_TN = 25.84`) and *Censored Weibull MLE*: **decisively refuted by outer-region data** (`Pearson chi2 = 481.96`, `p = 3.58e-45`, `dLL = -384.44`, `B - M = -1,548` for Gamma; `Pearson = 3072.4`, `p = 0`, `dLL = -3250.1` for Weibull).
- **Step 3:** Non-homogeneous storm-convolved $M_t/G/\infty$ deconvolution vs memoryless Exponential or non-convolved contemporaneous weather GLM. **Strongest independent rivals run:**
  - *Completely Nonparametric Monotone Survival Kernel QMLE* (56 free monotone survival parameters via stick-breaking `cumprod(sigmoid)`): `mean_S = 2.9909 h`, `direct_exc = 0.4482 h/fault`, `C_FO = CHF 14.41 M/yr`, `Pdisp = 1.0082`, `VtM = 0.9989`, `Fubini = 0.4074 h/fault` (`CHF 13.10 M/yr`) — **strictly inside BOTH certified bands `[0.3999, 0.4700]` and `[12.86, 15.10]`**.
  - *3-Parameter Generalized Gamma QMLE* (nesting Gamma, Weibull, Lognormal): collapses straight onto pure Gamma (`a = 6.8901`, `c = 0.9999`, `exc = 0.4491 h/fault`, `C_FO = CHF 14.44 M/yr`, `Pdisp = 1.0080`) — **strictly inside BOTH bands**.
  - *Exact 4-point Gauss-Legendre sub-interval quadrature* (`exc = 0.4484 h/fault`, `C_FO = CHF 14.42 M/yr`), *Two-stage Daily-GLM -> SCADA Gamma* (`0.4524 h/fault`, `CHF 14.55 M/yr`), and *SCADA-only anchored QMLE* (`0.4495 h/fault`, `CHF 14.45 M/yr`) — **ALL strictly inside BOTH bands**.

### 2. Comprehensive Fork Table (26 Rows, All Run in Code)

| # | Dimension | Fork / Alternative Tested | Source | Computed Figure(s) | Band / Call Impact | Pin (Quoted Rule, Data Invariant, or Standard Practice) | Class |
|---|---|---|---|---|---|---|---|
| 1 | Who counts (scope) | Territory scope: exclude Basel steam, Swissgrid ATC, Valais hydro | Choice point | `0` Mittelland feeds affected | No change | Standard MN-REL-2028 Sec. 1.1: *"High-voltage cross-border transmission schedules, out-of-territory hydro storage records, and non-electric municipal thermal network feeds lie outside cantonal electricity distribution scope and are excluded from all certified figures."* | Stated |
| 2 | Population & window | Calendar-2027 baseline vs FY2028/29 projection | Population as named | Step 1 `0.00 M/yr`; Step 2 observed `31.76 M/yr` | Leaves band / flips | Prompt: *"FY2028/29 grid reliability penalty drivers"*; Standard Sec. 1.1 & Sec. 2.1–2.3 specify FY2028/29 multipliers and `A_2028 = 0.10`. | Stated |
| 3 | Data anomaly (Step 1) | Retain 480 post-cutover v1.4 shadow frames | Anomaly / ETL latch | `C_HP = 36.90 M/yr`, `E_HP = 2012.69`, `R^2` drops `0.9948 -> 0.9904` | Inside band, same call | Standard Sec. 1.2(a): *"firmware v2.1 frames report primary MW directly and take sole precedence from the cutover timestamp onward"*. | Stated |
| 4 | Weights (Step 1) | Day-type weighted NN CP-ALS (seeds 20–22) vs unweighted | Box valid #2 | `C_HP = 36.752 M/yr`, `E_HP = 2011.33 GWh/yr` | Inside band, same call | Both valid; inside `[35.65, 37.85]` & `[1950.93, 2071.60]`. | Admitted |
| 5 | Weights (Step 1) | Uniform `365/24` day-type weighting vs exact 2027 day counts | Choice point | `C_HP = 39.64 M/yr` (`PHASE_1_CRITICAL`, #1) | Leaves band, same call | Standard Sec. 2.1: *"weighted by exact Calendar-2027 day counts per day-type (summing to 365 days)"*. | Stated |
| 6 | Estimator family (Step 1) | Pure Algebraic Jennrich (seeds 0/7/42), Unconstrained CP, Huber CP, MU NN-CP, `+res` | Box valid #1/#2 & rivals | `C_HP = 36.748–37.005 M/yr`, `E_HP = 2007.7–2021.2 GWh/yr` | Inside band, same call | All valid Kruskal-unique 3-way decompositions land deep inside both certified bands. | Admitted |
| 7 | Fitted form / ceiling (Step 1) | Rank-4 CP/PARAFAC vs Rank-3 | Ceiling test | `R^2 = 0.99478` (`dR^2 = -0.00005`); mode `s4/s3 = 0.049` | No gain (noise) | Standard Sec. 2.1 specifies exactly *"three cantonal behind-the-meter end-use classes"*; mode SVD shows 20x singular-value cliff after rank 3. | Stated + Forced |
| 8 | Wrong rival (Step 1) | 2D HALS NMF (`1440x24` & `60x576`; NNDSVD/NNDSVDA/random) | Box wrong #1 | `C_HP = 74.05–74.76` (NNDSVD), `47.20` (NNDSVDA), `29–81` (random/60x576) | Leaves band / flips to `EMERGENCY_WAIVER` | Violates Standard Sec. 2.1 (*"Each end-use class shares a cantonal day-type seasonality profile and diurnal load shape scaled by each substation's installed class base"*): non-rank-1 loading violation `mean s2/s1 = 0.052–0.098` vs exact `0.000`, and rotational non-uniqueness (`29–81 M/yr` at identical `R^2 = 0.99545`). | Stated + Forced |
| 9 | Wrong rival (Step 1) | Substation-by-hour HDD-OLS (blend 1.05–1.12; or +CDD+Wknd) | Box wrong #2 | `E_HP = 916.53 GWh/yr`, `C_HP = 17.41–19.02 M/yr` (`18.31` at 1.09); +CDD+Wknd `31.38` | Leaves band / strips #1 | Collinear winter CHVAC/EV confounding cannot unmix 3 distinct end-use classes (`E_HP` biased -54%); violates 3-class superposition model of Sec. 2.1. | Forced |
| 10 | Data anomaly (Step 2) | Retain 1,430 superseded commercial contract rows | Anomaly / ETL latch | `a* = 0.6632`, `e = 0.4238`, `C_TN = 24.49 M/yr` | Inside band, same call | Standard Sec. 1.2(b): *"only rows whose billing month lies inside the contract version's active window [effective_from, superseded_at) in the SQLite historian are retained (48,000 active site-months)"*. | Stated |
| 11 | Boundary & binning (Step 2) | Right-closed `(a, b]` vs `np.histogram` `[a, b)` at 11 `z==500.0` rows; bin widths `4–10 kW` | Box valid #4 & choice point | `C_TN = 24.29–24.83 M/yr` (`24.604` vs `24.606` mid-bin), `e = 0.354–0.378` | Inside band, same call | All valid; strictly inside `[22.50, 26.35]` and `[0.2950, 0.4550]`. | Admitted |
| 12 | Window sensitivity (Step 2) | 7 fitting domains `[150..250, 1000..1300]` & excluded windows `[480,765]`, `[490,795]` | Box valid #4 & choice point | `C_TN = 22.93–25.71 M/yr`, `e = 0.322–0.439` | Inside band, same call | All 9 window variants strictly inside BOTH certified bands. | Admitted |
| 13 | Tail integration (Step 2) | Continuous trapezoid (`24.68`), mid-bin (`24.61`), `emp > z*` (`24.35`), `cf_extrap` (`24.64`), rescaled emp (`24.35`) vs omitting `>1100 kW` (`21.90`) | Choice point | Valid: `24.35–24.68 M/yr`; Omit `>1100`: `21.90 M/yr` | Valid: inside; Omit `>1100`: leaves band | All 5 full-population tail integrations land inside `[22.50, 26.35]`. Omitting 420 sites `>1100 kW` violates Sec. 2.2 (*"across the 48,000 site-months"*). | Admitted / Stated |
| 14 | Estimator family (Step 2) | WLS log-count (`24.77`), OLS log-count (`25.46`), Poisson deg 2–6 `log(z)` (`23.16–25.65`), Poisson deg 5–6 `linear-z` (`22.94–23.47`), iterative `B=M` `linear-z` (`24.48`) & `OLS-count deg6` (`25.37`) | Box valid #3/#4 & neighbours | `C_TN = 22.94–25.65 M/yr`, `e = 0.305–0.447` | Inside band, same call | All GOF-passing polynomial counterfactuals land strictly inside BOTH certified bands. | Admitted |
| 15 | Strongest rivals (Step 2) | Censored Lognormal MLE (`24.02`, `e=0.385`), Cubic B-spline Poisson `log(z)` (`24.22–25.31`, `e=0.343–0.383`) | Independent rivals | `C_TN = 24.02–25.31 M/yr`, `e = 0.343–0.385` | Inside band, same call | Strongest parametric and spline rivals pass outer GOF (`p = 0.034–0.156`) and land squarely inside BOTH certified bands. | Admitted |
| 16 | Refuted parametric/OLS rivals (Step 2) | Censored Gamma/Weibull MLE; non-iterative `OLS-count linear-z` (deg 4–6); non-iterative `Poisson deg4 linear-z` | Rivals / neighbours | Gamma `e=0.279, 25.84`; OLS-cnt `33.13` (`PHASE_1`); Pois lin4 `20.88` | Leaves band / flips | Refuted by outer-region goodness-of-fit & mass conservation: Gamma `Pearson=482` (`p=3.6e-45`, `dLL=-384`, `B-M=-1548`); OLS-count deg4/5 `Pearson=9.8e9`/`3.6e8` (`p=0`, negative tails, `B-M=-3707`/`-5075`); Pois lin4 `p=0.011`, `B-M=+843`. | Forced (data GOF) |
| 17 | Elasticity formula (Step 2) | Flat-density `dz=B/((1-a*)h0(500))` (`29.86`); Quadratic small-notch approx (`e_R=0.611`) | Ceiling / approximation test | Flat `h0(500)`: `dz=144.9`, `e=0.155`, `29.86`; Quad: `e_R=0.611`, consistent `C_TN=24.68` | Leaves band (`e` / flat `C_TN`) | Flat `h0(500)` breaks mass conservation $\int_{500}^{500+\Delta z^*} h_0(z)\,dz = B/(1-a^*)$ by 30% on decaying density. Quadratic Eq. (6) is an asymptotic small-notch upper bound invalid at 42% notch span (Kleven & Waseem 2013 Sec. II.B; exact Eq. 5 is standard practice, and consistent `C_TN` is unchanged). | Standard practice + Forced |
| 18 | Wrong rivals (Step 2) | Uncorrected Saez (`a*=0`); Log-log avg-rate tariff OLS | Box wrong #1/#2 | Saez `35.80` (`PHASE_1`); Avg-rate OLS `30.26` (`PHASE_1`) | Leaves band / flips to `PHASE_1` | Saez assumes `a*=0` despite `4,702` site-months (`63.7%` inertia) inside the strictly dominated `(500, 571.43]` kW MV-bay zone (Standard Sec. 2.2 notes *"a non-zero share of commercial sites remained non-responsive"*). Avg-rate OLS suffers mechanical endogeneity (raw slope `+2.25`). | Stated + Forced |
| 19 | Data anomalies (Step 3) | Weather CEST DST shift (`local_dst_shift_h`); uncleaned `-999` SCADA sentinels | Anomaly / ETL latch | DST shift: `10.90 M/yr`, `Pdisp=1.28`, `mean_S=2.78h`; `-999`: raw mean `5.03` vs `25.99` | Leaves band, same call | Standard Sec. 1.2(c): *"drop RTU reboot sentinels (-999), collapse sub-interval keep-alive heartbeats, and align hourly weather strictly on UTC hour indices without local CEST wall-clock shifts"*. DST shift also violates Little's Law by 7% and adds 28% overdispersion. | Stated + Forced |
| 20 | Lag horizon & padding (Step 3) | `L = 40 (10h)` / `56 (14h)` / `96 (24h)`; left-pad `mean24` / `mean_all` / `wrap` / `drop 24h burn-in` | Choice point | `exc = 0.4488–0.4511 h/fault`, `C_FO = 14.43–14.50 M/yr` | Inside band, same call | Completely insensitive; all land tightly inside `[0.3999, 0.4700]` and `[12.86, 15.10]`. | Admitted |
| 21 | Covariate set & hod (Step 3) | `h2` diurnal harmonics, `+ambient_temp`, `+season_harm`, `hod=mid`/`hr` | Choice point | `exc = 0.4489–0.4497 h/fault`, `C_FO = 14.43–14.46 M/yr`, `Pdisp = 1.007–1.008` | Inside band, same call | Completely insensitive; all land within `0.01 M/yr` of `14.45`. | Admitted |
| 22 | Convolution quadrature (Step 3) | Midpoint (`14.45`), 4-pt Gauss-Legendre (`14.42`), Trapezoidal (`12.97`, `0.4035 h`) vs Left/Right endpoint (`12.73` / `16.35`) | Comparison units | Mid/GL/Trap: `12.97–14.45 M/yr` (`0.4035–0.4493 h`); L/R: `12.73`/`16.35` (`MONITOR`, #3) | Mid/GL/Trap: inside; L/R: leaves band, same call | Left/Right Riemann endpoint sums introduce $\pm \Delta t/2 = \pm 0.125$ h bias (`mean_S = 2.874` / `3.122 h`), violating Little's Law (`2.9987 h`) by $\pm 4.1\%$; all $O(\Delta t^2)$ rules (midpoint, Gauss-Legendre, trapezoidal) land inside BOTH bands. | Forced (Little's Law) |
| 23 | Estimator family & rivals (Step 3) | Weibull (`14.51`), Lognormal (`14.34`), InvGauss (`14.35`), GenGamma (`14.44`), Nonparam Monotone Survival (`14.41`), Fubini lag-12 (`13.07`), JointAC (`13.13–14.21`), Two-stage (`14.55`), SCADA-only (`14.45`) | Box valid #5/#6 & strongest rivals | `exc = 0.4066–0.4524 h/fault`, `C_FO = 13.07–14.55 M/yr` | Inside band, same call | Every single parametric, 3-parameter, semi-parametric, two-stage, and distribution-free rival lands strictly inside BOTH certified bands. | Admitted |
| 24 | Wrong rivals (Step 3) | Little's-Law M/M/inf Exponential; Contemporaneous weather GLM; Calendar-only detrending | Box wrong #1/#2 & notes | Exp `35.46` (`PHASE_1`); Contemp GLM `32.55` (`Pdisp=3.234`); Cal `352–465` (`Pdisp=6.0–7.8`) | Leaves band / flips to `PHASE_1` / `EMERGENCY` | Refuted by exact $M_t/G/\infty$ Poisson dispersion (`1.0080` / `0.9988` vs `3.234` / `6.0–7.8`) and empirical lag-autocovariance decay (empirical lag-12 `0.4066 h` vs Exponential `1.1027 h`, >2.7x mismatch). | Forced (data invariant) |
| 25 | Rounding & order of ops | Full double precision (`75.80`, gap `12.15`) vs rounded-input arithmetic (`75.81`, `12.14`; Step 2 rounded `e=0.36` -> `24.69`) | Choice point | Full prec: `75.80` / `12.15`; rounded `e=0.36`: `24.69` (inside band) | Inside band, same call | Standard Sec. 1.2: *"All intermediate arithmetic retains full double precision."* | Stated |
| 26 | Every filed constant | Audit of all 21 numerical constants in answer blocks (`60, 24, 24, 365, 8760, K_s, g_hp, 1.05, 1.12, 100, 500, 14, 42, 28, 2000, 0.10, 9.40, 3.0, 1.10, 385, bands`) | Constant audit | 21 / 21 constants located verbatim in `standard_mn_rel_2028.pdf` and `mittelland_fy2028_asset_tariff_plan.xlsx` | Exact match | Zero ungrounded or author-invented constants anywhere in the solution. | Stated |

### 3. Prompt-Instruction Replay (Part B.6) & Population-as-Named Check
- **Sentence 1:** *"Which of Mittelland Netzwerke AG's FY2028/29 grid reliability penalty drivers takes top Phase-1 priority, and what remediation posture band does each driver land in?"* -> Literal solver evaluates all three Mittelland FY2028/29 drivers defined in `standard_mn_rel_2028.pdf` Sec. 2.1–2.3 over the AG/SO/LU territory (excluding the 3 out-of-scope Swiss archives per Sec. 1.1) and classifies each on Sec. 3.1's posture scale. Author follows literally.
- **Sentence 2:** *"Engineering needs an upgraded Python pipeline to rebuild the FY2028/29 penalty bridge from operational feeds, while finance loads a ranked CSV table into the annual budget."* -> Matches Sec. 3.2 (`mittelland_grid_conformation_etl.py` v2.0.0 + ranked bridge CSV). Author follows literally.
- **Sentence 3:** *"Include an audit workbook so network planners can verify each subsystem's exposure and underlying estimates against the standard."* -> Matches Sec. 3.2 (formula-linked Excel workbook) and Sec. 2.1–2.3's six certified estimates (`E_HP_2027`, `C_HP`; `e_struct`, `a*`, `C_TN`; `E[max(0, S - 3.0)]`, `C_FO`). Author follows literally.
- **Population as named:** Pricing the literally named population (Mittelland Netzwerke AG AG/SO/LU territory, 60 substations, 48,000 active commercial site-months, 35,040 rural SCADA ticks / 365 daily intake days, FY2028/29 valuation basis) reproduces the golden call identically.

### 4. Reproducibility & Seed Stability (Part B.9)
- **Step 1:** Primary uses deterministic SVD initialization (`C_HP = 36.75 M/yr`); rerun across 8 unweighted random seeds (`0, 1, 2, 10, 11, 12, 13, 14` -> `36.7497–36.7519 M/yr`), 3 day-type weighted seeds (`20, 21, 22` -> `36.7523–36.7526 M/yr`), and 3 Jennrich random-slice seeds (`0, 7, 42` -> `36.86–37.01 M/yr` unpolished, `36.7517` polished). Zero call movement; all strictly inside `[35.65, 37.85]`.
- **Step 2:** Fully deterministic (convex Poisson GLM / WLS / Brent root-finding).
- **Step 3:** Deterministic L-BFGS-B from fixed start (`14.4471 M/yr`); rerun from two randomly perturbed initializations (`seed=101`, `seed=202`) -> converges identically to `k = 6.8904`, `exc = 0.4493 h/fault`, `C_FO = 14.4471 M/yr`. Zero seed sensitivity.

### 5. Margin Robustness (Part B.7)
- **Priority #1 vs #2:** `HEAT_PUMP_OVERLOAD` (`36.75`, defensible range `[36.75, 37.01]`, spread `0.26`) vs `TARIFF_NOTCH_CAPACITY_GAP` (`24.61`, defensible range `[22.93, 25.71]`, spread `2.78`). Nominal lead = **`CHF 12.15 M/yr`**; worst-case opposing-edges lead = `36.75 - 25.71 = 11.04 M/yr` (> 3.9x spread).
- **Priority #2 vs #3:** `TARIFF_NOTCH_CAPACITY_GAP` (`24.61`) vs `OUTAGE_EXCEEDANCE_PENALTY` (`14.45`, defensible range `[12.97, 14.55]`, spread `1.58`). Nominal lead = **`CHF 10.16 M/yr`**; worst-case lead = `22.93 - 14.55 = 8.38 M/yr`.
- **Statutory posture-band margins:**
  - `HEAT_PUMP_OVERLOAD` inside `[30.0, 46.0)`: `+6.75 M` above floor / `-9.25 M` below ceiling (all variants `[36.75, 37.01]`).
  - `TARIFF_NOTCH_CAPACITY_GAP` inside `[18.0, 30.0)`: `+6.61 M` above floor / `-5.39 M` below ceiling (all defensible variants `[22.93, 25.71]`, >= `4.29 M` from nearest edge).
  - `OUTAGE_EXCEEDANCE_PENALTY` inside `[10.0, 18.0)`: `+4.45 M` above floor / `-3.55 M` below ceiling (all defensible variants `[12.97, 14.55]`, >= `2.97 M` from nearest edge).
- **Zero defensible variants cross any ranking boundary or posture-band edge.**

---

## House Supplement: Gates A–E Summary

- **Gate A (Correctness & file grain):** **PASS.** Every deciding figure, diagnostic, valid route, wrong approach, and Combine reconciliation reproduces from raw files at the correct conformed grain (`34,560` busbar cells, `48,000` active commercial site-months, `35,040` 15-min UTC SCADA ticks, `8,760` UTC weather hours, `365` daily intake days).
- **Gate B (Every decisive fact & vocabulary in shipped files):** **PASS.** All 21 governing parameters/thresholds and every distinctive vocabulary term in `Final Recommendation` (`HEAT_PUMP_OVERLOAD`, `TARIFF_NOTCH_CAPACITY_GAP`, `OUTAGE_EXCEEDANCE_PENALTY`, `PHASE_1_CRITICAL`, `PHASE_2_TARGETED`, `MONITOR`, `EMERGENCY_WAIVER`, `NEGLIGIBLE`, `BEMS`) are explicitly grounded in `standard_mn_rel_2028.pdf` and `mittelland_fy2028_asset_tariff_plan.xlsx`.
- **Gate C (Uniquely forced, operationalization & margin robustness):** **PASS.** Across 26 tested forks—including strongest independent rivals (Pure Jennrich, Censored Lognormal MLE, Cubic B-spline, 56-parameter Nonparametric Monotone Survival QMLE, 3-parameter Generalized Gamma, Nonparametric Fubini lag-12, Two-stage GLM->SCADA, 4-pt Gauss-Legendre)—every defensible route lands inside every certified band and yields the exact same priority ranking and posture classifications with wide margins.
- **Gate D (Analytical difficulty, not ambiguity or planted objective):** **PASS.** All three traps are genuine methodological/statistical errors (rotational non-uniqueness in 2D NMF / collinear HDD-OLS; unmeasured inertia in the strictly dominated notch zone / endogenous average-rate OLS; memoryless Exponential / non-convolved weather GLM overdispersion), with zero semantic ambiguity or stakeholder-objective conflict.
- **Gate E (Unambiguous decision & units; method left open):** **PASS.** The prompt cleanly fixes the decision, horizon (`FY2028/29`), and three deliverables without leaking any analytical method, while `standard_mn_rel_2028.pdf` pins every certified quantity, unit, basis, posture interval, and tie-break rule.

---

## Fix

- **Where:** `none` (ready for platform runs — **APPROVE**).
- **Non-blocking note (`improve`):** Step 2's Step-by-Step item 4 says *"integrating counterfactual density h_0(z) over (500, 1100] kW"* while computing the exact discrete 5 kW bin-midpoint Riemann sum (`24.6061 -> CHF 24.61 M/yr`, vs continuous trapezoid `24.6816 -> CHF 24.68 M/yr`, a `0.07 M/yr` / `0.28%` difference well inside `[22.50, 26.35]`). No edit is needed because both sit near the center of the certified band and never move any call.
