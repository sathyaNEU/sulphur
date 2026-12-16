# Holistic Audit v6 — Determinism Mode Report (`ag_task14`, v9 Pass 1)

## Verdict & Disposition

- **Verdict:** **NOT_DETERMINISTIC** (`AMBIGUOUS / REJECT`)
- **Disposition:** **SEND_BACK** (input schedule `schedule_ir_bal_2028.pdf` — and/or Schedule Sec. 3.1 parameters — must close two unpinned Step 2 forks that pass every filed acceptance criterion and flip the committed reserve block in opposite directions, plus two minor answer-block consistency repairs in `submission.md`).

### Audit Summary Lines
- **Workspace:** `/tmp/holistic-ag_task14-determinism-1og89e0k` (14 input files; isolated audit — read only staged workspace and `inputs/`).
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `3efa0de43182645c269f94cae14b6ce3`
  - `target.zip`: `0a163fee06ddf6160e30aa29f884d5bd`
  - `submission.md`: `af86e7c1bad47862c5b217ddf3a270be`
- **correctness:** `pass_with_minor_notes` (every headline decision figure, conformation count, Step 1, Step 3, and Combine figure reproduces accurately; 2 minor Step 2/Combine internal-consistency discrepancies documented below, none of which flip the golden calculation itself).
- **figures_checked:** `84` (conformation counts, Step 1 golden/valid/wrong + Q4 Wald tests, Step 2 golden/valid/wrong/unlisted rivals + Q4 PIT/calibration metrics, Step 3 golden/valid/wrong + BIC/Vuong/F/t diagnostics, Combine 7-block curve + thresholds).
- **mismatches:** `2` minor non-decision mismatches:
  1. **Combine `R*` valid-route lower bound (stale v8 range):** `audit_prompt.md` Combine (line 135) states *"Substituting any valid alternative estimator across the three stages keeps `R*` within `[49.909, 53.653]` MW"*. That `49.909 MW` lower bound matches `Octile bw=24 (30.3510)` + `LIML (195.8846)` + `BVN (31.6637)`, omitting the newly added valid route `Unif-p bw=16 (26.0823 MW)`, which lowers `R*` to **`45.377 MW`** (`45.779 MW` holding Steps 1 & 3 at golden).
  2. **Step 2 variance additivity (`IV_ann + JV_ann != RV_ann`):** The answer blocks report `IV_ann = 29,169,074.39 MW^2/yr` (`3329.8030 MW^2/hr`) and `JV_ann = 19,023,320.71 MW^2/yr` (`2171.6120 MW^2/hr`), summing to `48,192,395.10 MW^2/yr` (`5501.4150 MW^2/hr`) — exceeding `RV_ann = 46,880,926.88 MW^2/yr` (`5351.7040 MW^2/hr`) by `+1,311,468.22 MW^2/yr` (`+2.80%`) because posterior expectations `E[sigma_t^2|Y]` and `E[J_t^2|Y]` are reported separately rather than enforcing `IV_ann + JV_ann = RV_ann` (which gives `RV - IV -> 30.5320 MW`, listed in valid routes). Also, `Unif-p bw=24` (`27.0725 MW`) passes converged full-EM Q4 at `JB p = 0.0686` (Calendar Q1-Q3 `p = 0.0563`) rather than failing at `p = 0.0466` as stated, and exact EM convergence of Kitagawa `K=21` from default initialization settles near `32.09 - 32.14 MW` vs `31.63 MW` from a lower `(p=0.05, m=1.8)` start (exact plug-in of the author's stated parameters reproduces `31.6826 MW` / `IV_hr = 3328.88` / `RV-IV = 30.5390 MW`).
- **decision_reproduces:** `true` (under the author's methods: `c_opp = 195.5866`, `sigma_jump = 31.6422`, `R_vpp = 32.7105` -> `FCR_50MW|VPP_30MW|MID`, `C(50) = EUR 14.7345M/yr`, `R* = 51.635 MW`, margin `EUR 0.5127M/yr` vs `FCR_60MW`).
- **determinism:** `not_pinned` (Step 1 is **pinned**, Step 3 is **pinned**, **Step 2 is NOT pinned** — `FCR_50MW` survives only for `sigma_jump in (25.2913, 35.0169) MW`, and defensible Step 2 models that **pass all four Schedule Sec. 2.2 held-out Q4 Gaussian diffusion criteria** on both 75/25 and Calendar Q1-Q3 splits cross **both** boundaries of `FCR_50MW`).
- **unpinned_forks:** `2` decisive unpinned forks in Step 2 (both flip the committed main recommendation `FCR_50MW|VPP_30MW|MID`):
  1. **High-Side Fork — Standard 10-Minute GARCH(1,1)-Jump / Log-GARCH-Jump / Causal EWMA-SVJ (flips `FCR_50MW -> FCR_60MW`):**
     - **Raw GARCH(1,1) + Merton Zero-Mean Gaussian Jump (Direct MLE, 10-min, 5 params):** `sigma_jump = 37.8930 MW` (`RV - IV = 37.7802 MW`) -> **`FCR_60MW|VPP_30MW|MID`** (`R* = 57.601 MW`, `C(60) = EUR 20.0916M < C(50) = EUR 20.5124M`, saving `EUR 0.4208M/yr`). Strictly causal 1-step-ahead Q4 calibration **PASSES all four Schedule Sec. 2.2 criteria** on both 75/25 (`var = 1.0032`, `kurt = -0.0325`, `JB p = 0.8432`, `ZDR = 0.7701`) and Calendar Q1-Q3 (`var = 1.0012`, `kurt = -0.0284`, `JB p = 0.8766`, `ZDR = 0.7726`). Crucially, it **beats the author's golden `K=21` Kitagawa HMM-SVJ on BOTH full-year log-likelihood (`-240,674.11` vs `-240,885.86`, `+211.75` pts with fewer parameters) AND held-out Q4 out-of-sample log-likelihood (`-59,494.37` vs `-59,566.31`, `+71.94` pts)**!
     - **Tick-Level Jump-Filtered GARCH(1,1)-SVJ (10-min EM, Bimodal with modest `p = 0.166, m = 2.30, v = 0.83`):** `sigma_jump = 35.451 MW` (`RV - IV = 35.539 MW`) -> **`FCR_60MW|VPP_30MW|MID`** (`R* = 55.339 MW`, `C(60) = 18.0864M < C(50) = 18.1510M`). Strictly causal Q4 **PASSES all four criteria** on 75/25 (`var = 1.0047`, `kurt = -0.0149`, `JB p = 0.8320`, `ZDR = 0.7820`) and Calendar Q1-Q3 (`JB p = 0.8333`).
     - **Tick-Level Jump-Filtered GARCH(1,1)-SVJ (Merton):** `sigma_jump = 37.168 MW` (`RV - IV = 37.361 MW`) -> **`FCR_60MW|VPP_30MW|MID`**; Q4 `JB p = 0.8428` (75/25) / `0.7616` (Cal) -> **PASS**.
     - **Log-GARCH(1,1)-Jump (Direct MLE, 10-min):** `sigma_jump = 38.297 MW` (`RV - IV = 38.428 MW`) -> **`FCR_60MW|VPP_30MW|MID`**; Q4 `var = 0.9901, kurt = -0.0076, JB p = 0.9647, ZDR = 0.7833` -> **PASS**.
     - **Causal RiskMetrics EWMA-SVJ (`lam = 0.94..0.98`, Bimodal or Merton):** `sigma_jump = 39.211 - 40.656 MW` -> **`FCR_60MW|VPP_30MW|MID`**; Q4 `JB p = 0.3517 - 0.9796` -> **PASS**.
  2. **Low-Side Fork — Uniform-`p` Two-Sided Gaussian-Kernel SVJ-EM at `bw = 12..14` ticks (flips `FCR_50MW -> FCR_40MW`):**
     - Using the **exact same** self-included (`LOO=False`) two-sided Gaussian-kernel SVJ-EM estimator and Q4 smoothing protocol that the author lists as a Valid Route at `bw = 16` (`26.0823 MW`, Q4 `JB p = 0.1813`):
       - **`bw = 12` (2-hour Gaussian kernel):** `sigma_jump = 23.587 MW` (`RV - IV = 22.918 MW`) -> **`FCR_40MW|VPP_30MW|MID`** (`R* = 42.946 MW`, `C(40) = 8.5131M < C(50) = 8.8388M`), while **PASSING all four Schedule Sec. 2.2 Q4 criteria** on 75/25 (`var = 0.9707`, `kurt = +0.0910`, `JB p = 0.1053`, `ZDR = 0.8120`) and Calendar Q1-Q3 (`JB p = 0.0826`).
       - **`bw = 13`:** `sigma_jump = 24.415 MW` -> **`FCR_40MW|VPP_30MW|MID`**; Q4 `var = 0.9711, kurt = +0.0826, JB p = 0.1596, ZDR = 0.8125` -> **PASS**.
       - **`bw = 14`:** `sigma_jump = 25.033 MW` -> **`FCR_40MW|VPP_30MW|MID`**; Q4 `var = 0.9712, kurt = +0.0781, JB p = 0.1976, ZDR = 0.8108` (Cal `p = 0.1654`) -> **PASS**.
       - (Notably, enforcing honest leave-one-out `k(0)=0` Q4 evaluation kills ALL `LOO=False` kernels at `JB p <= 0.0012` and pulls all LOO-fitted kernels `bw = 10..24` cleanly into `[30.34, 33.88] MW` / `FCR_50MW`, proving this low-side leak is directly caused by Schedule Sec. 2.2 failing to require out-of-observation Q4 standardization.)
- **giveaways:** `none` (full-text scan across all 14 input files — PDF, both XLSXs, SQLite, ETL Python, JSON, JSONL, and all CSVs — confirmed **zero** statistical method-name leaks: zero hits for `Euler`, `GMM`, `2SLS`, `LIML`, `Campbell-Shiller`, `Granger`, `Hansen`, `Newey-West`, `HAC`, `HMM`, `Kitagawa`, `SVJ`, `SVJ-EM`, `bandwidth`, `octile`, `Rosenblatt`, `PIT`, `Bipower`, `MedRV`, `MinRV`, `Tripower`, `Sheppard`, `MAD109`, `Maddala-Nelson`, `short-side`, `disequilibrium`, `Clark`, `Vuong`, `Jensen`, `SFA`, `MoE`, `NLLS`, `BFGS`, or golden outputs).

---

## Step 0: Pre-Flight Verification

1. **Answer present:** **PASS.** Final Recommendation, Supplementary Questions 1–5, Step-by-Step Solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (`Valid routes`, `Tempting wrong approaches`) are all complete with computed values.
2. **Inputs belong to this task:** **PASS.** All 14 staged files in `inputs/` correspond to IberRed Grid Storage and Balancing S.A., Meseta Norte Balancing Hub (`ES_MESETA_NORTE`), Spain `ES_MIBEL` / `REE_ES_PENINSULA`, Schedule IR-BAL-2028, calendar-2027 operational feeds, and watermark seal `SEAL-IBERRED-MESETA-2028-03-10`. Every distinctive term in `FINAL_RECOMMENDATION` (`FCR_50MW`, `VPP_30MW`, `MID`, `IberRed Grid Storage and Balancing S.A.`, `Meseta Norte`, `Schedule IR-BAL-2028`, `Section 3.1`, `BESS`, `EUR`, `MW`) appears verbatim in `inputs/schedule_ir_bal_2028.pdf` and `inputs/iberred_reserve_schedule_2028.xlsx` (Gate B vocabulary check passes).

---

## Part A: Independent Solution Correctness Audit

### A.0 Conformation Pipeline (`inputs/iberred_telemetry_conformation_etl.py`)
Running the shipped v2.4.0 pipeline directly on `inputs/` verifies every single conformation count and legacy baseline to the exact integer/decimal:

| Feed | Raw | Conformed | Superseded Dup | Quarantined | Unit Conv. | DST Folds | Rollups Pruned | Match |
|---|---:|---:|---:|---:|---:|---:|---:|:---:|
| `wind_scada_15min` | 37,460 | 35,040 | 1,921 | 499 | 5,590 | 4 | 0 | EXACT |
| `mibel_imbalance_15min` | 37,561 | 35,040 | 1,988 | 533 | 6,151 | 5 | 0 | EXACT |
| `ree_ace_10min` | 55,466 | 52,560 | 2,062 | 844 | 7,915 | 6 | 0 | EXACT |
| `dso_substation_dr` | 5,184 | 4,800 | 285 | 99 | 760 | 0 | 0 | EXACT |
| `vpp_oem_registry` | 604 | 480 | 28 | 48 | 70 | 0 | 48 | EXACT |

- Watermark seal: `SEAL-IBERRED-MESETA-2028-03-10` (`sealed=True`), `6/6` structural checks (`V01..V06`) PASS, zero non-900s/non-600s gaps (`continuous_utc_spine=True`), zero nulls across all 5 conformed CSVs.
- Legacy v2.4 staging outputs: Wind OLS `-2.450647`, 15-min diff `-2.373233`, Static 3-SD thresh `89.60 MW` (`950` flagged, `1716.10 MW^2/hr`), Pooled VPP OLS `0.095634 kW/kWh` (`4,800` events, `480` units). Four out-of-scope archives excluded per Schedule Sec. 1.1.

### A.1 Independent Step 1 — Forward-Looking Euler Opportunity Cost (`c_opp`)
All figures independently recomputed from conformed 35,040-interval 15-minute `wind_mw` and `price_eur_mwh`:

| Metric / Route | Author | Independently Computed | Q4 75/25 Wald (`p`) | Q4 Cal Q1-Q3 (`p`) | Verdict |
|---|---:|---:|---:|---:|:---:|
| Granger `W_{t+1}` on `P_t` (ctrl `W_t..W_{t-3}`) | `-0.100145` (`t=-52.89`) | `-0.100145` (`t=-52.89`) | — | — | EXACT |
| **Golden 2-Step HAC GMM (`L=4`)** | `b=-0.758575`, `d=0.798320`, `bp=3.761281`, `c=195.5866` (`J=1.31, p=0.7266`) | `b=-0.758575`, `d=0.798320`, `bp=3.761281`, `c=195.5866` (`J=1.31, p=0.7268`) | `5.14` (`0.3990`; auth `5.13, 0.4008`) | `4.64` (`0.4617`) | **EXACT / PASS** |
| Predetermined-Wind 2SLS (`W_t..W_{t-2}` / main `Z`) | `3.7658` / `195.8239` (`p=0.3997`) | `3.7658` / `195.8221` (main `Z`: `195.7639`) | `5.15` (`0.3983`) | `4.65` (`0.4607`) | **MATCH / PASS** |
| Euler LIML | `3.7670` / `195.8846` (`p=0.3995`) | `3.7670` / `195.8846` | `5.15` (`0.3977`) | `4.65` (`0.4601`) | **EXACT / PASS** |
| Lagged-State Campbell-Shiller VAR | `195.8155` (`p=0.3994`) | `195.8137` | `5.15` (`0.3977`) | `4.65` (`0.4601`) | **MATCH / PASS** |
| 4-Lag Wind-Only HAC GMM | `195.6040` (`p=0.4005`) | `195.6038` | `5.17` (`0.3960`) | `4.66` (`0.4583`) | **MATCH / PASS** |
| Split-Half GMM (H1 / H2) | — | `194.4266` / `196.2189` | — | — | Both `MID` |
| Static OLS (`P_t ~ W_t`) | `127.4336` (`W=602.21, p=0.0000`) | `127.4336` | `602.21` (`0.0000`) | `607.73` (`0.0000`) | **EXACT / FAIL** |
| 15-min First Diff | `123.41` | `123.4081` | — | — | **EXACT / FAIL** |
| `ARDL(3,3)` LR | `2.4023` / `124.9172` | `2.4023` / `124.9172` | — | — | **EXACT / FAIL** |
| `VAR(3)` lag-only P-eq LR (IRF) | `1.8858` / `98.0632` | `1.8858` / `98.0632` | — | — | **EXACT / FAIL** |
| `DL(12)` sum | `2.4071` / `125.17` | `2.4071` / `125.1690` | — | — | **EXACT / FAIL** |
| Naive Forward OLS (`P_t ~ W_t + P_{t+1}`) | `131.2998` (`W=484.92, p=0.0000`) | `131.2998` | `484.93` (`0.0000`) | `489.15` (`0.0000`) | **EXACT / FAIL** |
| 2-Step `VAR(3)` Plug-In (with `P_t`) | `77.3066` (`W=162.69, p=0.0000`) | `77.3066` | `162.68` (`0.0000`) | `163.03` (`0.0000`) | **EXACT / FAIL** |

### A.2 Independent Step 2 — Contingency Jump Risk Scale (`sigma_jump`)
Total realized squared ACE variation over 52,560 ticks reproduces exactly: `RV_ann = 46,880,926.88 MW^2/yr` (`5351.7040 MW^2/hr`).

| Model | Author `sigma_jump` (MW) | Computed `sigma_jump` (`RV-IV`) | Q4 75/25 (`var / kurt / JB p / ZDR`) | Q4 Pass? | FCR Call |
|---|---:|---:|---:|:---:|:---:|
| **Golden Kitagawa HMM-SVJ `K=21` (author params plug-in)** | `31.6422` (`30.5320`) | `31.6826` (`30.5390`) | auth `0.9846 / -0.0750 / 0.2545 / 0.7611` | **PASS** | `FCR_50MW` |
| **Kitagawa HMM-SVJ `K=21` (independent EM, default / low / hi init)** | `31.6422` | `32.0872` / `31.6278` / `33.5844` | `0.9791 / -0.0923 / 0.1268 / 0.7583` (Cal `0.1526`) | **PASS** | `FCR_50MW` |
| Kitagawa HMM-SVJ `K=17` / `K=25` | `31.4870` / `31.7444` | `31.9789` / `32.0855` (`shep=none`: `32.15/32.17`) | `K=25`: `0.9819 / -0.0781 / 0.2293 / 0.7622` | **PASS** | `FCR_50MW` |
| Kernel SVJ-EM Octile `bw=24` (`LOO=False`) | `30.3510` (`p=0.1301`) | `30.1252` (`29.8903`) | `0.9680 / +0.0917 / 0.1169 / 0.8118` | **PASS** | `FCR_50MW` |
| MAD-109 SVJ-EM | `33.4993` (`p=0.9433`) | `32.8794` (full-EM) / `30.5397` (NW) | `1.0037 / -0.0089 / 0.9462 / 0.7730` | **PASS** | `FCR_50MW` |
| Kernel SVJ-EM Unif-`p` `bw=16` (`LOO=False`) | `26.0823` (`p=0.1813`) | `25.8679` (`25.4240`) | `0.9708 / +0.0765 / 0.2165 / 0.8090` | **PASS** | `FCR_50MW` |
| Kernel SVJ-EM Unif-`p` `bw=24` (`LOO=False`) | `27.1708` (`p=0.0466` FAIL) | `27.0725` (`26.9501`) | `0.9666 / +0.1021 / 0.0686 / 0.8162` (Cal `0.0563`) | **PASS** (note) | `FCR_50MW` |
| Bipower Variation (BV) | `15.5936` (`p=0.0000`) | `15.5936` | `1.0731 / +1.1429 / 0.0000 / 0.8825` | **FAIL** | `FCR_40MW` |
| MedRV | `18.1371` (`p=0.0000`) | `18.1371` | `1.1435 / +1.2023 / 0.0000 / 0.8594` | **FAIL** | `FCR_40MW` |
| MinRV | `20.1919` (`p=0.0000`) | `20.1919` | `1.1882 / +1.2865 / 0.0000 / 0.8457` | **FAIL** | `FCR_40MW` |
| Tripower Variation (TPV) | `18.2670` (`p=0.0000`) | `18.2669` | `1.1147 / +1.1790 / 0.0000 / 0.8648` | **FAIL** | `FCR_40MW` |
| 25-tick MAD `4.0-sigma` | `12.6490` (`k=+0.9351, p=0`) | `12.6490` | `1.2582 / +0.9329 / 0.0000 / 0.7650` | **FAIL** | `FCR_30MW` |
| Local-BV `3.0 / 3.5 / 4.0-sigma` | `11.0750` (3.5s, `p=0`) | `17.71 / 12.05 / 6.85` (`win=109`) | `k=+0.33..+0.92 / 0.0000 / ZDR=0.88-0.89` | **FAIL** | `FCR_30/40MW` |
| Static `3.0-SD` (v2.4 legacy) | `28.1285` (`k=+1.6064, p=0`) | `28.1285` (`950` flagged) | `0.6486 / +1.6064 / 0.0000 / 1.3263` | **FAIL** | `FCR_50MW` |
| Global 2-GMM | `43.7970` (`k=+0.3122, p=0`) | `43.6274` (`exc=41.3201`) | `0.9257 / +0.3558 / 0.0000 / 0.9260` | **FAIL** | `FCR_60MW` |

*Minor Part A internal consistency note:* `IV_ann (29,169,074.39) + JV_ann (19,023,320.71) = 48,192,395.10 != RV_ann (46,880,926.88)` (`+2.80%` over-sum; `IV_hr + JV_hr = 5501.4150 != 5351.7040`). This arises because posterior model expectations `E[sigma_t^2|Y]` and `E[J_t^2|Y]` are summed rather than taking `RV - IV = 17,711,852.49` (`30.5320 MW`).

### A.3 Independent Step 3 — Maddala-Nelson Short-Side VPP Yield (`beta_DR`, `R_vpp`)
Reproduces to 6–8 significant digits across every golden, valid, and wrong figure:

| Model / Diagnostic | Author | Independently Computed | Tier | Match |
|---|---:|---:|:---:|:---:|
| Min observed `peak_shave_kw` | `17.4216 kW` | `17.421605 kW` | — | **EXACT** |
| **Golden Maddala-Nelson Normal MLE** | `beta=0.311529`, `R_vpp=32.7105`, `bind=0.672208`, `LL=-13579.9257`, `ss=4.2480`, `sd=4.5873` | `beta=0.311530`, `R_vpp=32.7106`, `bind=0.672208`, `LL=-13579.9257`, `ss=4.2479`, `sd=4.5873` | `VPP_30MW` | **EXACT** |
| Exact Truncated-Normal Short-Side EM | `0.311466` / `32.7039 MW` | `0.311527` / `32.7104 MW` (500 iters) | `VPP_30MW` | **EXACT** |
| Student-t15 Short-Side MLE | `0.309351` / `32.4818 MW` | `0.309350` / `32.4818 MW` | `VPP_30MW` | **EXACT** |
| Logistic Short-Side MLE | `0.306123` / `32.1429 MW` | `0.306123` / `32.1429 MW` | `VPP_30MW` | **EXACT** |
| Correlated BVN Short-Side MLE | `0.301559` (`rho=0.1094`) / `31.6637 MW` | `0.301559` (`rho=0.1094`) / `31.6637 MW` | `VPP_30MW` | **EXACT** |
| 4-Corridor Stratified MN MLE | `0.315533` / `33.1310 MW` | `0.315533` / `33.1310 MW` | `VPP_30MW` | **EXACT** |
| Legacy Pooled Univariate OLS | `0.095634` / `10.0416 MW` | `0.095634` / `10.0416 MW` | `VPP_10MW` | **EXACT** |
| `Poly2 @ p05` / `min` | `15.6622` / `16.28`, `skew=-0.0942`, `dBIC=+173.39` | `15.6854` / `16.3052`, `skew=-0.0946`, `dBIC=+184.05` (15-col) | `VPP_20MW` | **MATCH** |
| Top-15% low-load / Quantile 95% | `13.17` / `11.57 MW` | `13.1472` / `11.5878 MW` | `VPP_10MW` | **MATCH** |
| Standard SFA / Ordinary 2-MoE | `10.41` (`dBIC=+714.63`) / `24.09` (`+138.68`) | `10.29` (`+1096`) / `16.22` (`+643`) | `VPP_10/20MW` | **MATCH (rejected)** |
| **Deterministic-Kink NLLS** | `0.234670`, `24.6404 MW`, `59.23% (2843/4800)`, `dBIC=+130.76`, `Vuong=+5.86`, tight-kink `-0.6787 (t=-5.55, n=932, skew=-0.1562)` | `0.234670`, `24.6404 MW`, `59.23% (2843/4800)`, `dBIC=+130.76`, `Vuong=+5.86`, `|gap|<=2 kW: -0.6733 (t=-5.51, n=934, skew=-0.1581, Levene F=20.00)` | `VPP_20MW` | **EXACT** |
| **Nested Clark-Expectation NLLS** | `F=59.45`, `dSSE=1016.15`, `beta=0.295304`, `R_vpp=31.0069 MW` | `F=59.45`, `dSSE=1016.15`, `beta=0.295304`, `R_vpp=31.0069 MW` | `VPP_30MW` | **EXACT** |

### A.4 Combine (Schedule IR-BAL-2028 Section 3.1)
Using golden inputs (`c_opp = 195.5866`, `sigma_jump = 31.6422`, `R_vpp = 32.7105`), all 7 discrete blocks match to 4 decimals:
- `FCR_20MW`: `26.9081M` | `FCR_30MW`: `19.6170M` (auth `19.6169M`, 1e-4 rounding) | `FCR_40MW`: `15.8919M` (`+1.1574M`) | **`FCR_50MW` (Selected)**: **`14.7345M`** (`R_bess = 17.2895 MW`, opp `3.3816M`, cong `0.9267M`, pen `10.4263M`) | `FCR_60MW` (Runner-Up): `15.2472M` (`+0.5127M`) | `FCR_70MW`: `17.1454M` (auth `17.1453M`) | `FCR_80MW`: `20.2216M`.
- Continuous optimum: `R* = 51.635 MW` (`R_bess* = 18.924 MW`).
- Exact `FCR_50MW` survival bounds (holding the other two at golden):
  - **`sigma_jump in (25.2913, 35.0169) MW`** (matches author's stated `25.29 MW` floor and `35.02 MW` ceiling!)
  - **`c_opp in (150.5160, 318.2565) EUR k/MW-yr`** (MID band is `[155, 245)`).
- **Internal Consistency Discrepancy:** Line 135 claims *"Substituting any valid alternative estimator across the three stages keeps `R*` within `[49.909, 53.653]` MW"*. That range excludes the author's own newly listed valid route `Unif-p bw=16` (`26.0823 MW`), under which `R*` drops to **`45.377 MW`** (`45.779 MW` holding Steps 1 & 3 at golden).

---

## Part B: Determinism, Fork Battery & Strongest Rivals

### B.1 Committed Answer & Deciding Steps
- **Committed answer:** `FCR_50MW|VPP_30MW|MID` (`C(50) = EUR 14.7345M/yr`, `c_opp = 195.5866`, `sigma_jump = 31.6422`, `R_vpp = 32.7105`).
- **Deciding steps:** Three independent steps feed `C(R)`:
  - **Step 1 (`c_opp`):** Cleanly **PINNED** by Schedule Sec. 2.1's forward-expectation definition + held-out Q4 orthogonality gate (`joint p >= 0.05`) + explicit exclusion of lagged-wind ramping surcharges. Every backward/non-IV route fails Q4 at `p = 0.0000`; every passing route (including unlisted rivals like Hybrid Euler `+P_{t-1}` `191.00`, Euler `+W_{t-1}` `190.66`, Hourly Aggregated Euler `185.61`, and HAC lag sensitivity `L=0..24` `195.55..195.84`) stays inside `MID` and locks `FCR_50MW`.
  - **Step 3 (`R_vpp`):** Cleanly **PINNED** by Schedule Sec. 2.3's structural definition prior to 2027 local feeder curtailment + direct residual diagnostics on deterministic-kink NLLS (tight-kink Jensen bias `t = -5.51`, nested Clark-expectation `F = 59.45` restoring `31.01 MW` `VPP_30MW`, plus `+130.76` BIC / `+5.86` Vuong dominance). Unlisted covariate rivals (`+chemistry` `32.68 MW`, `+rated_inverter_kw` `29.71 MW` direct / `32.72 MW` total, `+corridor FE` `32.74 MW`) all stay inside `VPP_30MW` with worse BIC.
  - **Step 2 (`sigma_jump`):** **NOT PINNED.** Schedule Sec. 2.2's held-out Q4 Gaussian diffusion gate (`JB p >= 0.05`, `|kurt| <= 0.15`, `var in [0.94, 1.06]`, `ZDR <= 0.840`) successfully eliminates all multipower, hard-threshold, static 3-SD, Mancini iterated-truncation, and global 2-GMM shortcuts (`JB p = 0.0000 - 0.0384`). **However, it fails to pin `FCR_50MW` on BOTH sides** because canonical 10-minute observation-driven GARCH/Log-GARCH/EWMA jump models pass Q4 with `JB p = 0.35 - 0.98` (and beat HMM-SVJ on full-year and Q4 out-of-sample log-likelihood!) while flipping the decision to **`FCR_60MW`**, AND narrower two-sided Gaussian-kernel SVJ-EM bandwidths (`bw = 12..14`, identical to the author's own `bw = 16` valid route) pass Q4 with `JB p = 0.105 - 0.198` while flipping the decision to **`FCR_40MW`**!

### B.2 Comprehensive Fork Table (18 Rows — All Run in Code)

| # | Choice Point / Rival | Source | Computed Figure | Q4 / Data Gate | Committed Call | Leaves Band / Flips Call? | Pin Status |
|---:|---|---|---:|---:|:---:|:---:|---|
| 1 | **Raw GARCH(1,1) + Merton Gaussian Jump (Direct MLE, 10-min, 5 params)** | **Strongest Unlisted Rival** | `sj = 37.8930 MW` (`RV-IV = 37.7802`), `LL_all = -240,674.1`, `LL_Q4 = -59,494.4` (+71.9 OOS pts over HMM!) | 75/25 `v=1.0032, k=-0.0325, JBp=0.8432, ZDR=0.7701` (Cal `p=0.8766`) -> **PASS** | **`FCR_60MW\|VPP_30MW\|MID`** (`R*=57.60`) | **YES — FLIPS TO 60 MW** | **NO PIN FOUND** (canonical econometric model, strictly causal, higher OOS LL & JB p than golden) |
| 2 | **Tick-Level Jump-Filtered GARCH(1,1)-SVJ (10-min EM, Bimodal `p=0.166, m=2.30`)** | **Strongest Unlisted Rival** | `sj = 35.451 MW` (`RV-IV = 35.539`), `LL = -240,943.5` | 75/25 `v=1.0047, k=-0.0149, JBp=0.8320, ZDR=0.7820` (Cal `p=0.8333`) -> **PASS** | **`FCR_60MW\|VPP_30MW\|MID`** (`R*=55.34`) | **YES — FLIPS TO 60 MW** | **NO PIN FOUND** (strictly causal, sparse `p=16.6%`, passes all 4 Q4 checks) |
| 3 | **Tick-Level Jump-Filtered GARCH(1,1)-SVJ (Merton) / Log-GARCH-Jump (10-min)** | **Strongest Unlisted Rival** | `sj = 37.168 MW` / `38.297 MW` (`RV-IV = 37.36 / 38.43`) | Q4 `JBp = 0.8428` / `0.9647` -> **PASS** | **`FCR_60MW\|VPP_30MW\|MID`** | **YES — FLIPS TO 60 MW** | **NO PIN FOUND** |
| 4 | **Causal RiskMetrics EWMA-SVJ (`lam = 0.94..0.98`, Bimodal & Merton)** | **Unlisted Choice Point** | `sj = 39.211 - 40.656 MW` (`RV-IV = 39.09 - 40.46`) | Q4 `JBp = 0.3517 - 0.9796` (Cal `0.37 - 0.97`) -> **PASS** | **`FCR_60MW\|VPP_30MW\|MID`** | **YES — FLIPS TO 60 MW** | **NO PIN FOUND** (though high `p=0.35-0.45` could be screened if sparsity were pinned) |
| 5 | **Uniform-`p` Gaussian-Kernel SVJ-EM `bw = 12` / `14` (`LOO=False`, same protocol as author's `bw=16`)** | **Choice Point (Author Valid-Route Neighbour)** | `bw=12: 23.587 MW` (`RV-IV=22.92`); `bw=14: 25.033 MW` (`RV-IV=24.49`) | `bw=12`: `v=0.9707, k=+0.0910, JBp=0.1053, ZDR=0.8120` (Cal `0.0826`); `bw=14`: `JBp=0.1976` -> **PASS** | **`FCR_40MW\|VPP_30MW\|MID`** (`R*=42.95 / 44.61`) | **YES — FLIPS TO 40 MW** | **NO PIN FOUND** (Sec. 2.2 lacks out-of-observation / LOO requirement on Q4) |
| 6 | **HMM-SVJ Merton Zero-Mean Scaled Gaussian Jump (`K=21`, `B=6`)** | Unlisted Choice Point (Jump Family) | `sj = 29.3804 MW` (`RV-IV = 27.9058 MW`) | 75/25 `v=0.9725, k=+0.0035, JBp=0.9276, ZDR=0.7835` (Cal `0.9228`) -> **PASS** | `FCR_50MW\|VPP_30MW\|MID` (`R*=49.32`) | No flip (widens valid Step 2 band) | Valid route (note: absent from author's box) |
| 7 | **HMM-SVJ Merton Constant-Variance Jump (`K=21`, `B=6`)** | Unlisted Choice Point | `sj = 1.9128 MW` | 75/25 `v=0.9332, k=+0.3162, JBp=0.0000, ZDR=0.8608` -> **FAIL** | `FCR_30MW` | Flips, but **PINNED** | Ruled out by Schedule Sec. 2.2 Q4 gate (`JB p = 0.0000`, `var`, `kurt`, `ZDR` all fail) |
| 8 | **Mancini Iterated Truncated Volatility (`c = 2.0, 2.5, 3.0, 3.5`)** | Unlisted Choice Point | `36.02 / 28.10 / 18.76 / 12.06 MW` | `c=2.0..3.5`: `JBp = 0.0000, 0.0000, 0.0384, 0.0000` -> **ALL FAIL** | Flips at `c=2.0, 3.0, 3.5` | **PINNED** | Ruled out by Schedule Sec. 2.2 Q4 gate (all 4 fail `JB p < 0.05` and `ZDR > 0.840`) |
| 9 | **Multipower / Threshold / Static / Global 2-GMM shortcuts (`BV, MedRV, MinRV, TPV, MAD25-4s, Local-BV, 3-SD, 2-GMM`)** | Box Wrong Approaches | `6.85 - 20.19 MW` (`3-SD: 28.13`, `2-GMM: 43.63`) | ALL fail Q4 at `JB p = 0.0000` (`kurt = +0.33..+1.61`) -> **ALL FAIL** | `FCR_30/40/60MW` | **PINNED** | Ruled out by Schedule Sec. 2.2 Q4 gate (`JB p = 0.0000`) |
| 10 | **Step 2 Calendar Q1-Q3 (`39,312/13,248`) vs 75/25 (`39,420/13,140`) window** | Choice Point (Window Boundary) | HMM `K=21`: `JBp = 0.1526` vs `0.1268`; GARCH-Merton: `0.8766` vs `0.8432`; `bw=12`: `0.0826` vs `0.1053` | Identical PASS/FAIL across every tested model | No change | No flip | Safe boundary invariance |
| 11 | **Step 2 `IV + JV` vs `RV - IV` & Filtered `alpha` vs Smoothed `gamma` (HMM `K=21`)** | Choice Point (Aggregation/Units) | `RV-IV`: `30.5320 MW` (ours `31.03`); Filtered `alpha`: `32.1110 MW` (`RV-IV=31.35`) | PASS | `FCR_50MW\|VPP_30MW\|MID` | No flip | Valid variant (note `IV+JV != RV` internal consistency) |
| 12 | **Step 2 `freq_dev_mhz` / `corridor_wind_mw` covariates in `ree_ace_10min`** | Choice Point (Missing/Unused Fields) | `freq = -0.340*ace + eps` (`R^2=0.589`); identical slope on jumps (`-0.343`) vs core (`-0.338`); `corr(ace^2, wind) = -0.002` | Pure noisy linear copy of ACE; zero incremental jump separation | No change | No flip | Verified inert by data check |
| 13 | **Step 1 Hybrid Euler (`+P_{t-1}`) & Euler (`+W_{t-1}`) & Hourly Aggregated Euler** | Unlisted Choice Points (Estimator Family / Aggregation) | Hybrid: `c_opp = 191.00` (Q4 `p=0.4242`); `+W_{t-1}`: `190.66`; Hourly: `185.61` | Hybrid PASS (`gamma=-0.005`); `+W_{t-1}` barred by Sec. 2.1 | `FCR_50MW\|VPP_30MW\|MID` | No flip (all `MID`) | Safe; `+W_{t-1}` also pinned by Sec. 2.1 |
| 14 | **Step 1 HAC Lags (`L = 0, 1, 2, 4, 8, 12, 24`) & Calendar Q1-Q3 (`26,208`) vs 75/25 (`26,280`)** | Choice Point (Weights & Window) | `c_opp` spans `[195.55, 195.84]`; Q4 `p = 0.4617` (Cal) vs `0.3990` (75/25) | PASS on all splits; all wrong routes `p = 0.0000` | `FCR_50MW\|VPP_30MW\|MID` | No flip | Completely invariant |
| 15 | **Step 1 Backward/Non-IV Routes (`OLS, Diff15, ARDL(3,3), VAR(3) IRF, DL(12), Fwd OLS, VAR3+P_t`)** | Box Wrong Approaches | `c_opp = 77.31 - 131.30` (`LOW`) | Granger `t = -52.89`; Q4 Wald `162.7 - 602.2`, `p = 0.0000` -> **ALL FAIL** | `FCR_60MW\|VPP_30MW\|LOW` | **PINNED** | Ruled out by Schedule Sec. 2.1 Q4 orthogonality gate + Granger anticipation |
| 16 | **Step 3 Deterministic-Kink NLLS (`Y = min(Xs, Xd) + eps`)** | Box Wrong Approach / Strong Rival | `beta_DR = 0.234670`, `R_vpp = 24.6404 MW` (`VPP_20MW`) | Tight-kink bias `-0.673 kW (t=-5.51)`, nested Clark `F=59.45` (restores `31.01 MW`), `dBIC=+130.76`, `Vuong=+5.86` | `FCR_50MW\|VPP_20MW\|MID` | **PINNED** | Refuted on its own residuals by standard nested functional-form F-test & Jensen bias |
| 17 | **Step 3 Covariate Additions (`+chemistry`, `+rated_inverter_kw`, `+corridor FE`)** | Unlisted Choice Points (Specification) | `+chem`: `32.68 MW` (`dBIC=+8.3`); `+inv_kw`: `29.71 MW` direct / `32.72` total (`dBIC=+8.1`); `+corr FE`: `32.74 MW` (`dBIC=+18.4`) | All worse BIC; `peak_shave > rated_inverter_kw` in 2,387/4,800 rows (not a hard cap) | `FCR_50MW\|VPP_30MW\|MID` | No flip (all `VPP_30MW`) | Completely robust |
| 18 | **Step 3 Fleet Scaling (`105.0 MWh` filed vs `33.447 MWh` sum of 480 OEM units)** | Choice Point (Population / Constant) | `105.0 * beta_DR = 32.7105 MW` vs `33.447 * beta_DR = 10.42 MW` | Schedule Sec. 2.3 & `iberred_reserve_schedule_2028.xlsx` explicitly state equation `R_vpp = 105.0 * beta_DR` | `VPP_30MW` | **PINNED** | Explicitly pinned by formula & constant table (`S3_Q_VPP_MWH = 105.0`) in both governing docs |

### B.3 Prompt-Instruction Replay, Population-as-Named, Margin & Reproducibility
- **Prompt-instruction replay:** Every sentence in `prompt.txt` is followed literally. In `schedule_ir_bal_2028.pdf`, two literal-wording nuances were tested: (i) "Q1-Q3 2027" vs "Q4 2027" (calendar `26,208 / 39,312` vs 75/25 `26,280 / 39,420`) — zero effect on any pass/fail verdict; (ii) Sec. 2.2 "separate total realized squared ACE variation into `IV_ann` and `JV_ann`" — author reports posterior `E[sigma_t^2|Y]` and `E[J_t^2|Y]` summing to `102.8%` of `RV_ann` rather than `RV - IV` (both keep `FCR_50MW`).
- **Population as named:** Pricing the literally named calendar-2027 conformed populations (`35,040` 15-min ticks, `52,560` 10-min ACE ticks, `4,800` DSO activations joined to `480` DER units across `48` substations, scaled by filed `105.0 MWh`) matches the golden.
- **Margin check (Part B step 7 — FAIL):** The `FCR_50MW` window for `sigma_jump` is `(25.2913, 35.0169) MW`. Golden `31.6422 MW` sits only `3.37 MW` below the `35.02 MW` ceiling. Defensible Q4-passing Step 2 estimators span **`[23.59, 40.66] MW`** (`[29.38, 38.30] MW` even restricting strictly to causal parametric MLE models!), **straddling BOTH the `25.29 MW` floor (`FCR_40MW`) and the `35.02 MW` ceiling (`FCR_60MW`)**. Under Holistic Audit v6 Part B step 7, any defensible variant crossing the threshold fails determinism (`not_pinned`).
- **Reproducibility / Initialization stability:** Steps 1, 2, and 3 use deterministic estimation (no random seeds required). Widely separated initializations for Step 2 Kitagawa HMM-SVJ `K=21` (`phi = 0.70/0.92/0.97`, `p = 0.05/0.12/0.25`, `m = 1.8/2.4/3.0`) converge to `sigma_jump = 31.63 - 33.58 MW` (all `FCR_50MW`), and widely separated initializations for Step 3 Maddala-Nelson MLE (`beta = 0.10` vs `0.60`, `sd = 10` vs `2`) converge to the exact identical global optimum `beta_DR = 0.311530, LL = -13579.9257`.
- **Data anomalies & giveaways:** All Layer-1 anomalies (revisions, tombstones, mixed units, DST autumn folds, parent rollups) are cleanly governed by Schedule Sec. 1.2 and `iberred_telemetry_conformation_etl.py`. Zero giveaways across all 14 input files.

---

## Fix Prescription (`SEND_BACK`)

- **Where:** `input_files` (`schedule_ir_bal_2028.pdf` Section 2.2 and/or Section 3.1 + matching constants in `iberred_reserve_schedule_2028.xlsx`) AND `solution` (`submission.md` minor cleanup). **Do NOT add method names** (keep method-open!).
- **Exact changes required (WHAT pins / margin calibration):**
  1. **Close Low-Side Step 2 Fork (`Unif-p bw = 12..14 -> FCR_40MW`) in `schedule_ir_bal_2028.pdf` Sec. 2.2:** Add one WHAT-pin clause requiring that held-out Q4 standardization evaluate each interval `t` against an **out-of-observation local volatility** (strictly causal prior-history or leave-one-out excluding interval `t` itself from its own local volatility estimate). *Verified effect in code:* every self-including `LOO=False` kernel fails (`JB p <= 0.0012`), while every honest LOO kernel (`bw = 10..24`) shifts tightly into `[30.34, 33.88] MW` (`FCR_50MW`, `JB p = 0.29 - 0.95`).
  2. **Close High-Side Step 2 Fork (`GARCH(1,1)-Jump` `35.45 - 37.89 MW`, `Log-GARCH-Jump` `38.30 MW`, `Causal EWMA-SVJ` `39.21 - 40.66 MW -> FCR_60MW`) in `schedule_ir_bal_2028.pdf` Sec. 2.2 / Sec. 3.1:** Combine two clean, method-neutral pins (verify jointly in code before re-auditing):
     - **(a) Sparsity & retrospective-separation WHAT pin in Sec. 2.2:** State that discrete contingency trips represent a **sparse tail regime** (e.g., implied annual trip incidence `<= 15%` of 10-minute intervals — verified in code to pull even `Raw GARCH(1,1)-Jump` down from `37.89 MW` to `33.78 MW` inside `FCR_50MW`!) AND that full-year `IV_ann` and `JV_ann` must come from a **full-year retrospective (two-sided) variance separation** reconciling total realized variation (`IV_ann + JV_ann = RV_ann`, while Q4 acceptance remains out-of-observation) — which also eliminates lagging 1-sided filter inflation in `Tick GARCH-Bimodal (35.45 MW)` and resolves the `+2.80%` `IV + JV != RV` accounting discrepancy.
     - **(b) Optional / reinforcing margin buffer in Sec. 3.1 (if keeping 1-sided filters eligible):** Slightly widen the upper `FCR_50MW` ceiling (e.g., modestly increasing `KAPPA_CONG` or adjusting `P_PEN` / `S2_JUMP_DIVISOR` jointly so `R*` centers near `50.0 MW` rather than `51.6 MW`), verifying that Step 1 backward routes still flip `FCR_50MW -> FCR_60MW` and Step 2 multipower routes still flip `FCR_50MW -> FCR_40MW`.
  3. **Answer-block consistency cleanup in `submission.md` (`must_fix`):**
     - Update Combine's `R*` range (`[49.909, 53.653]` MW currently omits `Unif-p bw=16`, which yields `45.377 MW`; once the LOO pin removes `LOO=False` kernels, replace `LOO=False` kernel routes in the Valid Routes box with LOO-clean kernel routes `[30.34, 33.88] MW` and `HMM Merton-Scaled (29.38 MW)`).
     - Reconcile `IV_ann + JV_ann` vs `RV_ann` explicitly in Step 2 and note that calendar Q1-Q3 (`26,208 / 39,312`) and 75/25 (`26,280 / 39,420`) splits yield identical acceptance results.
