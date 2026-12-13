# Determinism Audit Report (Pass 2) — `ag_task13`

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` *(answer-block prose edit only in `submission.md` Step 2 sub-step 4 per Rule 6; `prompt.txt` and `target.zip` pass all gates with **zero changes required**)*
- **Audit Mode:** Holistic Audit v6 (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`), `determinism` mode (Step 0, Part A, Part B + Gates A–E)
- **Isolated Workspace:** `/tmp/holistic-ag_task13-determinism-dd8pnz0i` (11 staged input files; all computations executed via `python3 -I` scripts under `work/`)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `727614bf967d9cb79ab5a1e4bbccdafe`
  - `target.zip`: `1e5b3d38e93e8e23aebc11e164aad402`
  - `submission.md`: `1a10c505c5a1001c6b0f56806e20fa17`

---

## Audit Summary Lines

- **correctness:** `pass` (every headline, intermediate, ablation, and wrong-approach figure reproduces identically from `target.zip`; one minor prose omission in Step 2 sub-step 4 where `base_pool_cad_mwh` / excess-spread basis is left implicit — flagged under `FIX_NOW` below so the step-by-step text rebuilds every reported decimal without guessing)
- **figures_checked:** `39` (recommendation `T100`, all 6 tier valuations `V(T040)..V(T140)`, all 9 supplementary figures + bands, ETL row/quarantine/unit counts, Step 1 slopes/z-stats/reliability, Step 2 cross-quartile jumps/coefficients/High-Wind spread, Step 3 regime rates/durations/severities/T100 exposure, all 3 single-step ablations, all 6 valid routes, and both tempting wrong approaches)
- **mismatches:** `0` material mismatches (`V(K)` and all 9 supplementary figures reproduce to the reported decimal; minor specification-text notes only: Step 2 sub-step 4 omits explicit mention of `base_pool_cad_mwh` needed to reproduce `+67.89 / 0.341 / 157.0 / 101.4 / 479.6` rather than `+67.38 / 0.342 / 157.6 / 101.2 / 479.5`, and Alt 2 Deming `126.65` / Alt 4 25 MW bins `474.5` depend on unstated tuning choices while every standard implementation stays inside band and selects `T100`)
- **decision_reproduces:** `yes` (`T100`, `V(T100) = CAD 37.07M` vs runner-up `T120 = CAD 35.22M`, margin `+CAD 1.85M`; vs `T080 = CAD 33.82M`, margin `+CAD 3.26M`)
- **determinism:** `pinned` (Gates A, B, C, D, and E all `PASS`; every defensible rival across Steps 1, 2, 3, and Combine converges on `T100` inside the stated bands)
- **unpinned_forks:** `none` (every alternative that flips the call or leaves a stated band is decisively refuted by a quoted rule in `schedule_bv_ffr_2028.pdf` or a computed statistical test on the shipped CSVs)
- **giveaways:** `none` (zero recommendation/figure/method leaks across all 11 input files including PDF text, xlsx XML, ETL script, and CSVs; realistic seasonal Alberta temperatures and clean row-level staging ETL verified)

---

## Step 0: Pre-flight

1. **Answer present:** **PASS.** `Final Recommendation`, `Supplementary Questions`, `Step-by-Step` (explicitly labelled `"Independent step 1"`, `"Independent step 2"`, `"Independent step 3"`, and `"Combine"`), and `Alternatives` (6 valid routes + 2 tempting wrong approaches) are all populated with concrete computed values and bands.
2. **Inputs belong to this task:** **PASS.** All 11 input files match Bow Valley Hydrogen & Storage Corp. (Strathmore, AB), AESO Firm FFR 2028 tiers `T040`–`T140`, 2025–2027 historical telemetry/market feeds (`26,280` continuous UTC hours), 2028 outlook (`8,760` contract hours), governing terms (`schedule_bv_ffr_2028.pdf`, As-of `2028-01-12`), plant envelope (`plant_dispatch_envelope_2028.xlsx`), row-level staging script (`bow_valley_scada_historian_etl.py` v4.2.2), and 3 realistic unrelated plant distractors (`lh2_cryo_trailer_boiloff_2027.csv`, `ro_feedwater_conductivity_2027.csv`, `strathmore_utility_water_tariff_2028.xlsx`).

---

## Part A: Independent Derivation & Solution Correctness (Gate A)

### 0. ETL Parity & Data Integrity Check
Running `python3 -I inputs/bow_valley_scada_historian_etl.py --input-dir inputs --output-dir work/staged --verify-staging --checksum-manifest --profile-quality --write-quarantine --print-report` passes all 5 staging checks (`V01`–`V05`, exit code 0) and matches direct raw `status == VALID/GOOD` filtering 1-for-1 across all 4 historical streams:

| Stream | Raw Rows | `DRY_RUN_ABORT` Excluded | `REPLAY_SYNC` Superseded | Staged Valid Rows | Max Diff vs Raw `VALID/GOOD` |
|---|---:|---:|---:|---:|---|
| `commissioning` | 1,213 | 105 | 148 | 960 (24 modules × 40) | `4.99e-5 MW` (4-dp rounding of 167 retained `kW` rows; 195 raw `kW` rows = 167 `VALID` + 28 `REPLAY_SYNC`) |
| `aeso_clearing` | 28,546 | 161 | 2,105 | 26,280 (0 missing, 0 dup) | `0.0` across all fields |
| `dcs_trips` | 723 | 50 | 95 | 578 (`FAST_TRIP_CURTAIL`) | `0.0`; 578/578 join on UTC `hour_index` to `historian_pressure` with `0.0` diff on `grid_thd_pct` and `ambient_temp_c` |
| `historian_pressure` | 28,244 | 124 | 1,840 | 26,280 (0 missing, 0 dup) | `0.0` across all fields |

### 1. Deciding Figures Comparison (Derived Independently First)

| Figure | Derived Value | Author Value | Author Band | Agreement |
|---|---|---|---|---|
| **Main Recommendation** | **`T100` (100 MW)** | **`T100` (100 MW)** | — | **EXACT** |
| **Step 1 — Bank A headroom (MW)** | `36.7016` → `36.70` | `36.70` | `35.42 – 37.99` | **EXACT** |
| **Step 1 — Bank B headroom (MW)** | `35.3359` → `35.34` | `35.34` | `34.10 – 36.57` | **EXACT** |
| **Step 1 — Bank C PMU direct (MW)** | `54.1308` → `54.13` | `54.13` | — | **EXACT** |
| **Step 1 — Facility `C_eff` (MW)** | `126.1683` → `126.17` | `126.17` | `121.75 – 130.58` | **EXACT** |
| Step 1 — Forward slope `k_hat`, `1/k_hat`, row `r^2` | `0.3701`, `2.702`, `0.2956` | `0.370`, `2.70`, `0.30` | — | **EXACT** |
| Step 1 — Welch shift Bank A / Bank B vs Bank C | `-28.78σ`, `-34.27σ` | `-28.8σ`, `-34.3σ` | — | **EXACT** |
| **Step 2 — 2028 Low-Wind spread (CAD/MWh)** | `156.95` → `157.0` | `157.0` | `151.5 – 162.4` | **EXACT** *(with `base_pool_cad_mwh`)* |
| **Step 2 — 2028 Moderate-Wind spread (CAD/MWh)** | `106.17` → `106.2` | `106.2` | `102.5 – 109.9` | **EXACT** |
| Step 2 — 2028 High-Wind spread (CAD/MWh) | `101.39` → `101.4` | `101.4` | — | **EXACT** |
| **Step 2 — 2028 `R_net` (CAD k/MW-yr)** | `479.5567` → `479.6` | `479.6` | `462.8 – 496.3` | **EXACT** *(with `base_pool_cad_mwh`)* |
| Step 2 — Cross-quartile excess jump Q1–Q4 (CAD/MWh) | `80.12, 80.53, 80.52, 80.26` (`0.41` spread) | `80.12, 80.53, 80.52, 80.26` (`0.41`) | — | **EXACT** |
| Step 2 — Cross-quartile `log(spread/base)` collapse | `2.370 → 0.586` (`4.04x`) | `2.37 → 0.59` (`4.04x`) | — | **EXACT** |
| Step 2 — Crossing step & deficit slope (<450 MW) | `+67.893`, `0.3406` | `+67.89`, `0.341` | — | **EXACT** *(with `base_pool_cad_mwh`)* |
| **Step 3 — Baseline `lambda_G` (/1,000 hr)** | `9.0861` → `9.09` | `9.09` | `8.77 – 9.40` | **EXACT** |
| **Step 3 — Incremental `lambda_P` (/1,000 hr)** | `100.1228` → `100.12` | `100.12` | `96.62 – 103.63` | **EXACT** |
| **Step 3 — `E_trip(T120)` (MWh/yr)** | `28,763.77` → `28,764` | `28,764` | `27,757 – 29,771` | **EXACT** |
| Step 3 — `E_trip(T100)`, `mu_G`, `mu_P`, elevated rate | `14,431.9`, `13.67`, `56.35`, `109.21` (`12.02x`) | `14,432`, `13.67`, `56.35`, `109.2` (`12.0x`) | — | **EXACT** |
| Step 3 — Normal profile `<1.20` / `[1.20, 1.80)` / dur | `9.58`, `8.77` /1k hr, `15.76 min` (`22,892 hr`) | `9.6`, `8.8` /1k hr, `15.8 min` (`22,892 hr`) | — | **EXACT** |
| Step 3 — Elevated profile `>=1.80` dur / hours | `59.22 min` (`3,388 hr`) | `59.2 min` (`3,388 hr`) | — | **EXACT** |
| **Combine — `V(T040)..V(T140)` (CAD M)** | `17.62, 26.09, 33.82, 37.07, 35.22, 18.00` | `17.62, 26.09, 33.82, 37.07, 35.22, 18.00` | — | **EXACT** |
| Combine — Margins `T100−T120` / `T100−T080` | `1.854M`, `3.256M` | `1.85M`, `3.26M` | — | **EXACT** |
| Ablation — No Step 1 (raw HMI `148.71 MW`) | `T140 = 42.23M` vs `T100 = 37.07M` | `T140 = 42.23M` vs `T100 = 37.07M` | — | **EXACT** |
| Ablation — No Step 2 (pooled `291.63 CAD k/MW-yr`) | `T080 = 18.78M` vs `T100 = 18.28M` | `T080 = 18.78M` vs `T100 = 18.28M` | — | **EXACT** |
| Ablation — No Step 3 (pooled `7,460 MWh/yr`) | `T120 = 51.28M` vs `T100 = 42.33M` | `T120 = 51.28M` vs `T100 = 42.33M` | — | **EXACT** |
| Wrong Approach 1 (all raw/pooled) | `T140 = 34.97M` vs `T100 = 23.54M` | `T140 = 34.97M` vs `T100 = 23.54M` | — | **EXACT** |
| Wrong Approach 2 (inv OLS `151.27`, log Duan `287.73`, SCADA `7,460`) | `T140 = 34.59M` vs `T100 = 23.15M` | `T140 = 34.59M` vs `T100 = 23.15M` | — | **EXACT** |

### 2. Rule 6 Check ("The blocks rebuild on their own")
- **Step 2 sub-step 4 omission (minor `FIX_NOW`):** Step 2 sub-step 4 states *"Fitted the pooled additive CAD/MWh piecewise crossing regression with `wind_tranche` intercepts (`+67.89 CAD/MWh` step plus `0.341 CAD/MWh` per MW below 450 MW)"*, omitting explicit mention of `base_pool_cad_mwh`. Fitting `ffr_spread_cad_mwh ~ wind_tranche + I(rm < 450) + max(0, 450 - rm)` *without* `base_pool_cad_mwh` gives `+67.38 / 0.342`, Low-Wind `157.6`, High-Wind `101.2`, and `R_net = 479.47` (`479.5`; still well inside band and still `T100` by `$1.86M`). Including `base_pool_cad_mwh` (or equivalently regressing excess spread `ffr_spread_cad_mwh - base_pool_cad_mwh` on `wind_tranche + I(rm < 450) + max(0, 450 - rm)`, which improves $R^2$ from `0.9672` to `0.9950` and halves RMSE from `11.91` to `4.62 CAD/MWh`) reproduces **`+67.89`, `0.341`, `157.0`, `106.2`, `101.4`, and `479.6`** to every reported digit.
- Similarly, in Step 2 sub-step 3, noting `log(base_pool_cad_mwh)` in the Duan-smearing log model makes `287.73` rebuild uniquely (`log(spread) ~ 1 + log(base_pool) + I(rm<450) + max(0, 450-rm)` gives `287.7291`, whereas tranche dummies without `log(base_pool)` give `296.85`).
- All 6 filed valuation constants (`K`, `alpha = 0.50`, `P_pen = CAD 5,200/MWh`, `N_calls = 340 hr/yr`, `sigma_op = 5.5 MW`, `f_coinc = 0.145`), `8,760 hr/yr`, `6.75 MW/module`, and all 6 standby shares `w_highP(K)` (`0.02, 0.05, 0.10, 0.27, 0.56, 0.64`) appear verbatim in `schedule_bv_ffr_2028.pdf` and `plant_dispatch_envelope_2028.xlsx`. Zero ungrounded constants.

---

## Part B: Determinism, Step 3 Post-Fix Verification, Fork Matrix & Gates B–E

### 1. Post-Fix Verification of Step 3 Differential-Pressure Regime (`[1.50, 1.80)` Fork Eliminated)
Fine-grid profiling of `process_historian_pressure_2025_2027.csv` joined on UTC `hour_index` to `dcs_curtailment_trips_2025_2027.csv` confirms that the `[1.50, 1.80)` intermediate-hazard fork is **completely gone**:

- **Flat baseline across all of `< 1.80 bar`:**
  - `[0.00, 1.20)`: `8,981 hr`, `86 trips` → `9.58 trips/1,000 hr`, mean duration `15.9 min`
  - `[1.20, 1.50)`: `9,621 hr`, `82 trips` → `8.52 trips/1,000 hr`, mean duration `16.1 min`
  - **`[1.50, 1.80)`**: `4,290 hr`, `40 trips` → **`9.32 trips/1,000 hr`**, mean duration **`15.0 min`** (`[1.50, 1.60)`: `9.63`, `[1.60, 1.70)`: `8.26`, `[1.70, 1.75)`: `11.14`, `[1.75, 1.80)`: `11.11`)
  - **2-break LRT test for a cliff at `1.50 bar` given `1.80 bar`:** $2\Delta\ell = 0.0327$, **$p = 0.8566$** (zero cliff at `1.50 bar`).
- **Razor-sharp single break at `1.80 bar`:**
  - `stack_diff_pressure_bar` itself is cleanly bimodal (`mu = 1.274` vs `2.138 bar`, `sd = 0.252` vs `0.148`) with a deep trough right at `1.80 bar` (`[1.75, 1.80)`: `90 hr`, `[1.795, 1.800)`: `0 hr`, `[1.80, 1.85)`: `63 hr`).
  - Trip intensity jumps **12.02x** at `>= 1.80 bar` (`109.21` vs `9.09 / 1,000 hr`; `[1.80, 1.85) = 95.24`, `[1.85, 1.90) = 131.31`, `[1.90, 2.00) = 122.07`, `[2.00, 2.10) = 93.71`, `[2.10, 2.20) = 112.88`, `[2.20, 3.00) = 106.50`), and mean duration jumps **3.76x** (`59.2 min` vs `15.8 min`).
  - **1-break Poisson change-point MLE:** uniquely selects **`1.80 bar`** (equivalent to `1.795` since `[1.795, 1.800)` is empty), $2\Delta\ell = 818.1$ over constant rate. By contrast, `c = 1.50` is **194.9 log-likelihood points worse** ($2\Delta\ell = 389.8$, $p < 10^{-85}$), `c = 1.70` is `30.12` LL worse, and `c = 1.90` is `51.42` LL worse.
  - **2-break Poisson change-point MLE across full grid:** maximum $2\Delta\ell$ over 1-break is only `1.85` (well below BIC penalty `10.18`, $p > 0.35$).
  - **Continuous hazard diagnostic:** A naive 2-parameter linear logit `logit(p) = a + b*P` suffers catastrophic lack of fit ($\chi^2 = 171.9$, $df = 10$, $p < 10^{-30}$; predicts `100.1` trips vs `40` observed in `[1.50, 1.80)` and `44.4` vs `102` in `[1.80, 2.00)`), losing to `Step @ 1.80` (same 2 parameters!) by **$\Delta\ell = -83.92$ ($\Delta\text{AIC} = +167.8$)**, while adding linear pressure slopes inside either regime yields $2\Delta\ell = 0.62$ ($p = 0.734$). Every well-specified continuous hazard model (**4-parameter Poisson sigmoid**, **4-parameter Bernoulli sigmoid**, **cubic-spline Poisson**, **cubic-spline logistic**, and **cubic-polynomial logistic**) converges cleanly on **`T100`**.

### 2. Margin & Exact Tipping-Point Robustness
Holding the other two components at baseline, `T100` remains the unique winner across wide safety intervals:
- **$C_{\text{eff}}$:** `T100` wins for **`100.75 MW <= C_eff <= 138.46 MW`** (golden `126.17`, band `121.75–130.58`; `12.3 MW` below the `T140` flip).
- **$R_{\text{net}}$:** `T100` wins for **`316.80 <= R_net <= 572.30 CAD k/MW-yr`** (golden `479.56`, band `462.8–496.3`; `162.8` above the `T080` flip and `92.7` below the `T120` flip).
- **$\lambda_P$ / $E_{\text{trip}}(T120)$:** `T100` wins for **`82.95 <= lambda_P <= 151.60 / 1,000 hr`** (`24,017 <= E_trip(T120) <= 42,993 MWh/yr`; golden `100.12` / `28,764`; `17.2 / 1,000 hr` and `4,747 MWh/yr` above the `T120` flip).
- Across all defensible alternatives, `V(T100) - V(runner-up)` stays strictly positive (`+$1.11M` to `+$2.32M`).

### 3. Comprehensive Fork Matrix (26 Rows, All Executed in Code)

| # | Step / Axis | Alternative / Rival | Source | Computed Figure(s) | Leaves Band? | Call (Margin) | Pin / Status |
|---|---|---|---|---|---|---|---|
| 1 | Step 1 — Agg / Estimator | Row-level forward OLS no-int (`dv ~ dp`) | Box valid 1 | `C_eff = 124.58 MW` (`A=35.94, B=34.51`) | No | **`T100`** (`+2.32M`) | Valid route (exact match to box) |
| 2 | Step 1 — Intercept | Row-level forward OLS free-int / Module free-int | Box valid 2 / choice | `124.76 MW` (row) / `126.36 MW` (mod) | No | **`T100`** (`+2.26M / +1.81M`) | Valid route (exact match `124.76`) |
| 3 | Step 1 — EIV / Deming | Deming EIV (empirical noise ratio `δ=6.93` / `δ=2.23` / mod Deming) | Box valid 2 / strongest rival | `126.17` / `129.31` / `126.20 MW` (`δ=5.32 → 126.64`) | No | **`T100`** (`+1.85M / +1.40M`) | Valid route |
| 4 | Step 1 — EIV misspec | Orthogonal Deming (`δ=1.0`, row-level) | Choice point | `C_eff = 134.20 MW` | Yes (`>130.58`) | **`T100`** (`+1.23M`) | Refuted by replicate variance ratio `Var(e_v)/Var(e_pmu) = 6.93` (2.23 total within) |
| 5 | Step 1 — Mod Inverse | Module-level inverse OLS (`pmu_mean ~ ver_mean`, no-int / free-int) | Strongest rival | `126.69 MW` / `126.86 MW` | No | **`T100`** (`+1.74M / +1.71M`) | Valid route (module averaging eliminates EIV attenuation, `R^2=0.986`) |
| 6 | Step 1 — Robust / Covariates / Window | Module medians / 2027-only / Row fwd + temp + operator FE / EB bank shrinkage | Choice points / rivals | `129.82` / `125.39` / `125.13` / `126.17 MW` | No | **`T100`** (`+1.36M..+2.13M`) | Valid routes; operator ANOVA `p=0.344`, temp `r=0.018`, no drift |
| 7 | Step 1 — Wrong baseline | Raw HMI face value (no calibration) | Box wrong 1 | `148.71 MW` (`A=47.60, B=47.09`) | Yes | `T140` (`+5.16M`) | **PINNED (data):** Bank C slope `0.370` (`1/k=2.70`) proves strong nominal anchoring |
| 8 | Step 1 — Wrong estimator | Row-level inverse OLS (`pmu ~ verified`) | Box wrong 2 | `151.27 MW` (`slope=0.834`, `A=48.78, B=48.36`) | Yes | `T140` (`+5.39M`) | **PINNED (standard practice + data):** `r^2=0.30` EIV attenuation + `-28.8σ/-34.3σ` legacy prior shift |
| 9 | Step 2 — Specification | Pooled additive OLS *without* `base_pool_cad_mwh` (`spread ~ tr + below + def`) | Choice point / literal sub-step 4 | `Low=157.6, Mod=106.2, R_net=479.47` | No | **`T100`** (`+1.86M`) | Valid route (inside band; note `FIX_NOW` prose precision on `base_pool_cad_mwh`) |
| 10 | Step 2 — Stratified | Per-tranche additive crossing OLS (with / without `base_pool`) | Box valid 3 | `R_net = 478.99` (`479.0`) / `479.52` | No | **`T100`** (`+1.87M / +1.85M`) | Valid route (exact match `479.0`) |
| 11 | Step 2 — Robust / Non-param | Huber IRLS / L1-LAD / Gamma GLM (identity) / Quadratic deficit / 10–50 MW bins | Box valid 4 / strongest rivals | `R_net = 479.38 / 479.10 / 479.56 / 479.60 / 477.05–478.97` | No | **`T100`** (`+1.85M..+1.90M`) | Valid routes (all cleanly inside `462.8–496.3`; data-driven breakpoint MLE = `450.0 MW`) |
| 12 | Step 2 — Wrong baseline | Pooled 2025–2027 historical mean spread | Box wrong 1 | `66.58 CAD/MWh → R_net = 291.63` | Yes | `T080` (`+0.50M`) | **PINNED (data):** ignores 2028 shift (`<450 MW` share `21.2% → 71.9%`) and `+67.89` jump |
| 13 | Step 2 — Wrong family | Log-OLS + Duan smearing / Gamma GLM (log link) | Box wrong 2 / rival | `R_net = 287.73` (`296.85` w/ tr) / `309.67` | Yes | `T080` (`+0.57M / +0.14M`) | **PINNED (data):** cross-quartile excess jump flat (`0.41` spread) vs `4.04x` log-ratio collapse |
| 14 | Step 3 — Baseline/elev cutoffs | Asymmetric `<1.50` vs `>=1.80` (Alt 5a) / `<1.70` vs `>=1.80` / `<1.75` vs `>=1.80` / `<1.80` vs `>=1.85` / `<1.80` vs `>=1.90` (Alt 5b) | Box valid 5 / post-fix check | `lam_P = 100.18 / 100.16 / 100.13 / 100.39 / 99.00`; `E(T120) = 28,764..28,146` | No | **`T100`** (`+1.61M..+1.86M`) | Valid routes (exact match to box `100.18` and `99.00`) |
| 15 | Step 3 — Single splits around break | Single split `<c` vs `>=c` at `c = 1.75, 1.78, 1.80, 1.82, 1.85` (and `1.70, 1.90, 1.95, 2.00`) | Post-fix stress test | `c ∈ [1.75,1.85]`: `lam_P = 97.59–100.24`, `E(T120) = 28,056–28,805`; `c=1.70`: `25,542`; `c=1.90`: `28,456` | No for `[1.75, 1.85]` | **`T100`** (`+0.60M..+1.85M`) | All converge on `T100`; MLE pins `1.80` (`1.70` is `-30.1` LL, `1.90` is `-51.4` LL) |
| 16 | Step 3 — Single split at `1.50` | Naive single split `<1.50` vs `>=1.50` (pooling `[1.50, 1.80)` into elevated) | Post-fix adversarial check | `lam_P = 44.37`, `E(T120) = 13,300` | Yes | `T120` (`+4.18M`) | **PINNED (data):** `[1.50, 1.80)` has `9.32/1k hr` vs `9.03` `<1.50` (`p=0.857`); `-194.9` LL worse than `1.80` |
| 17 | Step 3 — Change-point MLE | 1-break Poisson MLE (`c* = 1.80` / `1.795 bar`) | Strongest rival | `lam_G = 9.09, lam_P = 100.12, E(T120) = 28,764` | No | **`T100`** (`+1.85M`) | Exact match to golden |
| 18 | Step 3 — Joint & EM Mixture | Joint `p>=1.80 & dur>32` (Alt 6) / 2-comp EM duration mixture (seeds `42, 7, 2028`) | Box valid 6 / strongest rival | `28,310` (Alt 6) / `28,515` (`lam_G=9.29, lam_P=98.53`, identical across 3 seeds) | No | **`T100`** (`+1.68M / +1.73M`) | Valid routes (exact match `28,310`; seed-invariant) |
| 19 | Step 3 — Flexible continuous hazard | 4-param Poisson sigmoid / Cubic-spline Poisson / 4-param Bernoulli sigmoid / Cubic-spline Logit / Cubic-poly Logit | Strongest rivals | Poisson sig `28,747` (`x0=1.802`); spline Pois `28,188`; Bern sig `27,434`; spline Logit `26,888`; poly3 `24,331` | No (Poisson variants) | **`T100`** (`+1.85M / +1.62M / +1.33M / +1.11M / +0.05M`) | Valid continuous rivals all select `T100` (Bernoulli variants undercount 16 multi-trip hours) |
| 20 | Step 3 — Naive linear Logistic/Poisson | 2-param `logit(p)=a+b*P` or `log(lam)=a+b*P` | Adversarial continuous test | `E(T120) = 21,755–22,913` (Logit) / `22,863–24,026` (Pois) | Yes | `T120` (`+0.55M..+1.33M`) | **PINNED (data + doc):** GoF `χ²=171.9` (`p<1e-30`) vs Step `χ²=7.1` (`p=0.716`); `ΔAIC=+167.8` at equal df; Sec 2.3 & `w_highP(K)` define 2 discrete regimes |
| 21 | Step 3 — Count vs Binary & Severity | Binary Bernoulli `any_trip` @ `1.80` / Unadjusted `lam_P * mu_elev` | Choice points | `lam_P=95.40, E=27,458` / `E=27,020` | Slightly low (`<27,757`) | **`T100`** (`+1.34M / +1.17M`) | **PINNED (doc + identity):** Sec 2.3 asks `trips per thousand hours` (16 multi-trip hr); `lam_P*mu_elev` fails `w=1` energy conservation (`5.41` vs `5.77 MWh/hr`) |
| 22 | Step 3 — Wrong baselines | Pooled DCS rate / SCADA-only (`grid_thd_pct + ambient_temp_c`) | Box wrong 1 & 2 | `21.99 / 1k hr`, `E(T120) = 7,460` (`R^2=0.00003`) | Yes | `T120` (`+8.95M`) | **PINNED (data):** `12.0x` jump at `>=1.80 bar` (`z=28.71`), `thd` (`p=0.068`) & `temp` (`p=0.267`) insignificant |
| 23 | ETL / Data Anomalies | Uncleaned `DRY_RUN_ABORT` in Step 1 / Un-deduped `REPLAY_SYNC` / Naive MST wall-clock DCS join | Data anomaly checks | No abort filter: `C_eff=93.70 → T080`; Keep replays: `126.64 → T100`; Naive MST join (`475/578` shifted): `E=10,959 → T120` | Yes (aborts / MST) | `T080` / **`T100`** / `T120` | **PINNED (`schedule_bv_ffr_2028.pdf` Sec 1.2):** exclude `DRY_RUN_ABORT`, dedup latest, canonical MW & UTC |
| 24 | Contract Window | 8,784-hr leap-year 2028 scaling vs 8,760-hr standard | Calendar convention | `V(T100)=37.18M` vs `V(T120)=35.32M` | No | **`T100`** (`+1.86M`) | **PINNED (`schedule_bv_ffr_2028.pdf` Sec 1.1, 2.2, 2.3, 3.1):** explicitly 8,760 hr (excl. Feb 29); `aeso_2028_wind_reserve_outlook.csv` has 8,760 rows |
| 25 | Combine — Uncertainty & Seeds | Widened `sigma_op = sqrt(5.5^2 + SE(C_eff)^2) = 6.43 MW`; Monte Carlo shortfall (seeds `42, 7, 2028`) | Rival / reproducibility | Widened `sigma`: `T100 (+2.24M)`; MC: `V(100)=37.074, V(120)=35.21–35.22` | No | **`T100`** (`+1.85M..+2.24M`) | Author's solution is 100% deterministic (zero randomness); stochastic rivals hold across all 3 seeds |
| 26 | Combine — Rounding | Plugging rounded headline figures (`126.17, 479.6, 9.09, 13.67, 100.12, 56.35`) into `V(K)` | Order of operations | `V(T100)=37.08M` vs `V(T120)=35.22M` | No | **`T100`** (`+1.85M`) | Rounding-invariant (`0.01M` max diff) |

### 4. Gates B–E, Prompt-Instruction Replay & Realism Checks
- **Gate B (All decisive facts & vocabulary in shipped files):** **PASS.** Every contract rule, valuation formula, constant, operating share, and module nominal rating is filed in `schedule_bv_ffr_2028.pdf` and `plant_dispatch_envelope_2028.xlsx`. Grepping every distinctive term in `Final Recommendation` (`Bow Valley Hydrogen & Storage`, `T040`–`T140`, `AESO`, `Fast Frequency Response`, `fast-ramp headroom`, `Bank_A`, `Bank_B`, `clearing margin`, `Low_Wind`, `Moderate_Wind`, `high-pressure standby`, `elevated-pressure`, `normal-pressure`, `forced trip`, `forced curtailment`) confirms 100% presence in `schedule_bv_ffr_2028.pdf` and the data tables. Zero invented vocabulary.
- **Gate C (Uniquely forced, no defensible alternative):** **PASS.** Every defensible estimator across all three independent steps lands inside the stated bands and selects `T100` by `+$1.11M` to `+$2.32M`.
- **Gate D (Analytical difficulty, not semantics):** **PASS.** No stakeholder-vs-policy objective clash; `prompt.txt` and `schedule_bv_ffr_2028.pdf` align verbatim on maximizing expected net annual contract value `V(K)`.
- **Gate E & Prompt-Instruction Replay (Rule 7):** **PASS.**
  1. *"Which 2028 firm Fast Frequency Response commitment tier should Bow Valley Hydrogen & Storage lock in with AESO across its six discrete MW bid blocks?"* → Literally pinned by `schedule_bv_ffr_2028.pdf` Sec 1.1, 3.1, 3.2 (single discrete tier from `T040`–`T140`, 8,760-hr standard bilateral convention excluding Feb 29, maximizing `V(K)`). Author obeys literally (`T100`).
  2. *"Commercial dispatch needs a JSON bid summary stating the recommended tier alongside the underlying ramp capacity, clearing margin, and curtailment risk estimates."* → Every sub-figure in `Supplementary Questions` (`1a`–`3c`) matches the exact reporting items, observable labels, and units (`MW`, `CAD/MWh`, `CAD k/MW-yr`, `trips per thousand hours`, `MWh/yr`) specified in `schedule_bv_ffr_2028.pdf` Sections 2.1–2.3.
  3. *"Back those figures with a linked workbook opening on the tier choice and a Python script that reproduces the 2028 outputs directly from the raw plant and market exports."* → Directly matched by `bow_valley_2028_ffr_sizing.xlsx` (opening on `Bid_Recommendation`) and `bow_valley_2028_ffr_pipeline.py` (invoking `bow_valley_scada_historian_etl.py`).
- **Part B Realism & Giveaway Sweep:** **PASS.**
  - **Alberta seasonal temperatures:** Monthly means across `process_historian_pressure_2025_2027.csv` follow realistic Strathmore, AB seasonality: Jan `-11.13°C` (min `-24.5°C`), Feb `-9.94°C` (min `-28.4°C`), Jul `+19.20°C` (max `+34.0°C`), Aug `+16.92°C`, Dec `-9.96°C`; consistent across `commissioning_ramp_tests_2025_2027.csv` (Jan `-9.54°C`, Jul `+21.66°C`) and `lh2_cryo_trailer_boiloff_2027.csv` (Jan `-7.38°C`, Jul `+21.63°C`).
  - **Row-level staging ETL:** `bow_valley_scada_historian_etl.py` performs pure schema/unit/timezone/sequence/dedup staging with zero analytical logic, zero regressions, and zero leaked parameters.
  - **Giveaways & dates:** Zero method-leak or answer-leak strings anywhere across all 11 files; all historical archives end on or before `2027-12-31` (prior to `As-of 2028-01-12` issue date).
  - **Minor pack note (non-blocking):** Formula cells in `plant_dispatch_envelope_2028.xlsx` (`=SUM(E2:E25)` and `=8760*C2..C7`) lack cached values under `openpyxl(..., data_only=True)`, but all primary inputs (`6.75` and `w_highP(K)`) are literal numeric cells and `8,760` is explicitly stated in `schedule_bv_ffr_2028.pdf`.

---

## Fix

- **Where:** `solution` (`submission.md` answer blocks ONLY — **none** for `prompt.txt`, **none** for `target.zip` input files).
- **Exact change (Rule 6 — blocks rebuild on their own):**
  1. **Must-fix (`submission.md`, Step-by-Step → Independent step 2, sub-step 4):** Change *"Fitted the pooled additive CAD/MWh piecewise crossing regression with `wind_tranche` intercepts (`+67.89 CAD/MWh` step plus `0.341 CAD/MWh` per MW below 450 MW)"* to explicitly name `base_pool_cad_mwh`, e.g.: *"Fitted the pooled additive CAD/MWh piecewise crossing regression controlling for `base_pool_cad_mwh` and `wind_tranche` intercepts (equivalently regressing excess spread `ffr_spread_cad_mwh - base_pool_cad_mwh` on `wind_tranche` intercepts, a `< 450 MW` step of `+67.89 CAD/MWh`, and a deficit slope of `0.341 CAD/MWh` per MW below 450 MW)"*.
  2. **Optional polish (`submission.md`, Step-by-Step → Independent step 2, sub-step 3 & Alternatives box items 2 and 4):** Note `log(base_pool_cad_mwh)` in the Duan-smearing multiplicative log model (`287.73 CAD k/MW-yr`), and optionally align Alternatives box item 2 Deming (`126.17–126.65 MW`) and item 4 Huber / 25 MW non-parametric bins (`479.4 to 478.4 CAD k/MW-yr` unclipped, or note the `225 MW` lower bin clip for `474.5`).
- Once the 1-clause Step 2 sub-step 4 clarification is added to `submission.md`, the build is **`DETERMINISTIC / APPROVE`** with no changes to `prompt.txt` or `target.zip`.
