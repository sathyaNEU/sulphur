# Holistic Audit v6 — Determinism Mode Report (`ag_task14` v10)

- **Task:** `ag_task14` v10 — IberRed Grid Storage and Balancing S.A. (`ES_MESETA_NORTE`, Schedule `IR-BAL-2028`)
- **Workspace Audited:** `/tmp/holistic-ag_task14-determinism-20c4z54n/` (isolated; 14 shipped inputs + `audit_prompt.md` + `manifest.json`)
- **Manifest MD5s:**
  - `prompt.txt`: `3efa0de43182645c269f94cae14b6ce3`
  - `target.zip`: `38830a9c5e976d362d14721e68051cb6`
  - `submission.md`: `066047aee90497cd346a65d0fce3546a`
- **Verdict:** **DETERMINISTIC** — **`VERDICT: PASS (DETERMINISTIC / APPROVE)`**
- **Disposition:** **APPROVE**

## Holistic Audit v6 Summary Lines
- `correctness`: **correct** (all deciding figures, intermediate diagnostics, valid routes, and wrong-approach calls independently reproduced from raw feeds via `python3 -I` in `work/`)
- `figures_checked`: **64** deciding, intermediate, conformation, valid-route, and combine figures across ETL + Steps 1, 2, 3 + Combine
- `mismatches`: **none** on deciding figures (all match to reported precision; 1e-4 rounding differences on combine totals and 0.015%–0.075% EM-step convention deltas on Step 2 `IV_hr`/`sigma_jump` are documented under Part A; two non-deciding wrong-approach reference figures—Step 1 `Rolling-24h` and Step 2 `Global 2-GMM`—vary slightly by variant definition without affecting any pin or call)
- `decision_reproduces`: **yes** (`FCR_50MW|VPP_30MW|MID`, EUR 13.3196 million/yr, continuous `R* = 49.524 MW`, runner-up `FCR_40MW` at +EUR 0.7942 million/yr)
- `determinism`: **pinned**
- `unpinned_forks`: **none** (every answer-changing rival across Steps 1, 2, 3, and Combine is ruled out by a verbatim Schedule `IR-BAL-2028` clause or data check; thin upper margin on Step 2 under lagged causal `p <= 15%` filters is flagged under **Improve / Margin Note**)
- `giveaways`: **none** (full-corpus scan across PDF, XLSX XML, SQLite, JSON, JSONL, CSV, and Python confirms zero occurrences of method names or decisive answer figures in any governing document or code)
- `must_fix`: **none**

---

## Step 0: Pre-Flight & Bundle Integrity — PASS

1. **Answer completeness:** All four written answer fields (`Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, `Alternative Answers / Paths`) are complete with concrete computed figures and explicit `Independent step 1/2/3` + `Combine` labels.
2. **Entity/file alignment:** All 14 input files align with IberRed Grid Storage and Balancing S.A., `ES_MESETA_NORTE`, `ES_MIBEL`, `REE_ES_PENINSULA`, Calendar 2027, and Schedule `IR-BAL-2028` (effective 2028-03-15, watermark seal `SEAL-IBERRED-MESETA-2028-03-10`). Four out-of-scope archives (`portugal_ren_imbalance_archive_2027.csv`, `ebro_sister_bess_benchmark_2027.csv`, `pyrenees_hydro_snowpack_2027.csv`, `madrid_municipal_grid_tariff_2028.xlsx`) are explicitly excluded in both `schedule_ir_bal_2028.pdf` Sec. 1.1 and `iberred_reserve_schedule_2028.xlsx` (`Hub_Scope_Register`).
3. **Vocabulary & Giveaway Sweep (Gate B / Part B.11):** Scanning all 14 files (including unzipped `.xlsx` XML, SQLite tables including all 144 `field_patrol_notes`, PDF text, and `iberred_telemetry_conformation_etl.py`) yields **zero** hits for `morley`, `zivot`, `uc-ur`, `kitagawa`, `hmm`, `svj`, `maddala`, `short-side`, `disequilibrium`, `correlated`, `orthogonal`, `kalman`, `beveridge`, `mancini`, or `bipower`. Every action token in `Final Recommendation` (`FCR_50MW`, `VPP_30MW`, `MID`, `IberRed`, `Meseta Norte`, `IR-BAL-2028`, `BESS`) appears verbatim in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx`.
4. **Conformation ETL Verification (`inputs/iberred_telemetry_conformation_etl.py` v2.4.0):** Executed into `/tmp/holistic-ag_task14-determinism-20c4z54n/work/staged/` (`--diagnostics`), passing **6/6** structural QA checks (`V01`–`V06`), `continuous_utc_spine = true`, `full_join_coverage = true`, exact match on every integer count:

| Stream | Raw | Conformed | Superseded Dup | Quarantined | Unit Conv. | DST Folds | Pruned | Statuses Retained | Match |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| `wind_scada_15min` | 37,460 | 35,040 | 1,921 | 499 | 5,590 | 4 | 0 | `VALID` (900s spine) | Exact |
| `mibel_imbalance_15min` | 37,561 | 35,040 | 1,988 | 533 | 6,151 | 5 | 0 | `SETTLED` (900s spine) | Exact |
| `ree_ace_10min` | 55,466 | 52,560 | 2,062 | 844 | 7,915 | 6 | 0 | `FINAL` (600s spine) | Exact |
| `dso_substation_dr` | 5,184 | 4,800 | 285 | 99 | 760 | 0 | 0 | `FINAL` (48 subs) | Exact |
| `vpp_oem_registry` | 604 | 480 | 28 | 48 | 70 | 0 | 48 | `ACTIVE` (480 units) | Exact |

---

## Part A: Independent Correctness Audit — PASS

All figures were independently derived in `python3 -I` from the conformed CSVs before comparison.

### A.1 Independent Step 1 (`c_opp`, `sigma_c`, `rho`, `MID`)

| Metric | Independently Derived | Author Value | Status |
|---|---:|---:|---|
| `beta_W` (EUR/MWh per MW) | `-0.320498` | `-0.320498` | Exact |
| `phi_1`, `phi_2` | `1.123627`, `-0.393109` | `1.123627`, `-0.393109` | Exact |
| `sigma_eta`, `sigma_eps` (EUR/MWh) | `0.304748`, `0.422132` | `0.304747`, `0.422132` | Exact (1e-6) |
| `rho = Corr(eta_t, eps_t)` | `-0.917340` | `-0.917340` | Exact |
| `sigma_c` (unconditional population, EUR/MWh) | `0.776607` (`0.776355` alt. MA init) | `0.776607` | Exact |
| `c_opp = 250 * sigma_c` (EUR k/MW-yr) | `194.1519` (`194.0886` alt. MA init) | `194.1518` | Exact |
| Opportunity Band | `MID` (`[155, 245)`) | `MID` | Exact |
| `logLik` / `BIC` (`k = 6`, `n = 35,037`) | `-984.4452` / `2031.68` | `-984.4452` / `2031.68` | Exact |
| `LB24 Q` / `p` | `16.24` / `0.8791` | `16.24` / `0.8791` | Exact |
| Diffuse Kalman `ll_kalman` | `-985.0886` | `-985.0882` | Exact (4e-4) |
| `bn_filt_sd` (`c_opp`) | `0.219117` (`54.78`) | `0.219027` (`54.76`) | Agree (0.04%) |
| `rts_point_sd` (`c_opp`) | `0.730789` (`182.70`) | `182.63` | Agree (0.04%) |
| `rts_post_rms` (`c_opp`) | `0.776465` (`194.12`) | `0.776240` (`194.06`) | Agree (0.03%) |
| `ADF(4)` `t`-stat on `y_t = P - beta_W * W` | `-2.7681` | `-2.77` | Exact |
| Spectral dip `min S_dy / S_dy(0)` | `0.1922` (model); `0.1825` (Bartlett) | `0.1921` | Exact |
| `ARIMAX(2,1,2) + MNZ` `c_opp` | `194.1519` (`194.0887` alt. MA init) | `194.1519` | Exact |

*Seed check:* Multi-start BFGS across 3 independent random seeds (`7, 99, 2027`) converges identically to 6 decimal places (`rho = -0.917350`, `c_opp = 194.088633` / `194.151850`).

### A.2 Independent Step 2 (`RV`, `IV`, `JV`, `sigma_jump`, Q4 PIT Calibration)

| Metric | Independently Derived | Author Value | Status |
|---|---:|---:|---|
| `RV_ann` (MW^2/yr) / `RV_hr` (MW^2/hr) | `44,492,291.26` / `5079.0287` | `44,492,291.26` / `5079.0287` | Exact |
| Kitagawa `K = 21` `p_jump` | `10.40%` | `10.40%` | Exact |
| `m_j`, `v_j`, `phi`, `tau` | `2.4498`, `0.2150`, `0.9245`, `0.2023` | `2.4496`, `0.2149`, `0.9244`, `0.2024` | Agree (<=1e-4) |
| `IV_ann` (MW^2/yr) / `IV_hr` (MW^2/hr) | `28,144,401` / `3212.83` (pre-E); `28,173,887` / `3216.20` (post-E) | `28,149,073.38` / `3213.3645` | Agree (0.017%) |
| `JV_ann` (MW^2/yr) / `JV_hr` (MW^2/hr) | `16,347,890` / `1866.20` (pre-E); `16,318,405` / `1862.83` (post-E) | `16,343,217.88` / `1865.6641` | Agree (0.029%) |
| `sigma_jump = sqrt(JV_ann / 18,500)` (MW) | `29.7266` (pre-E) / `29.6998` (post-E) | `29.7223` | Agree (0.015%) |
| Q4 PIT `var` / `kurt` / `JB p` / `P(|z|>3)` | `0.9799` / `-0.0448` / `0.5913` / `0.264%` | `0.9796` / `-0.0441` / `0.5998` / `0.260%` | Agree (PASS) |
| Converged `K = 21` (80 EM iters) | `p = 9.82%`, `sigma_jump = 29.3575 MW`, Q4 `JB p = 0.5862` | — | Stable PASS |

### A.3 Independent Step 3 (`beta_DR`, `R_vpp`, `feeder_bind_rate`, `VPP_30MW`)

| Metric | Independently Derived | Author Value | Status |
|---|---:|---:|---|
| Conformed events / active DERs / min `peak_shave_kw` | `4,800` / `480` / `14.2407 kW` | `4,800` / `480` / `14.2407 kW` | Exact |
| `beta_DR` (kW/kWh) | `0.305474` | `0.305474` | Exact |
| `R_vpp = 105.0 * beta_DR` (MW) | `32.0748` (`VPP_30MW`) | `32.0748` (`VPP_30MW`) | Exact |
| `feeder_bind_rate` | `0.651798` (65.18%) | `0.651798` (65.18%) | Exact |
| `sigma_vpp`, `sigma_grid` (kW) | `5.1793`, `5.4826` | `5.1793`, `5.4826` | Exact |
| `logLik` / `BIC` (`k = 8`, `n = 4,800`) | `-14379.4314` / `28826.67` | `-14379.4314` / `28826.67` | Exact |
| Crossing zone `|m_S - m_D| <= 3 kW` (`n = 1,055`) | mean `+0.0364 kW`, `t = +0.27` | `+0.0364 kW`, `t = +0.27` | Exact |

*Seed check:* Three randomized starting vectors (`Seed 1, 2, 3`) converge identically to `beta_DR = 0.305474`, `R_vpp = 32.0748 MW`, `ll = -14379.4314`.

### A.4 Combine Step (`C(R)` across `FCR_20MW..FCR_80MW`)

| Rank | Block | `R_bess` (MW) | Opp (M) | Cong (M) | Penalty (M) | Derived Total (M/yr) | Author Total (M/yr) | Diff vs #1 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | **`FCR_50MW`** | `17.9252` | `3.4802` | `0.9961` | `8.8434` | **`13.3196`** | **`13.3196`** | `+0.0000` |
| 2 | `FCR_40MW` | `7.9252` | `1.5387` | `0.1947` | `12.3804` | `14.1138` | `14.1138` | `+0.7942` |
| 3 | `FCR_60MW` | `27.9252` | `5.4217` | `2.4174` | `6.3168` | `14.1560` | `14.1560` | `+0.8364` |
| 4 | `FCR_70MW` | `37.9252` | `7.3632` | `4.4588` | `4.5121` | `16.3342` | `16.3342` | `+3.0146` |
| 5 | `FCR_30MW` | `0.0000` | `0.0000` | `0.0000` | `17.3321` | `17.3321` | `17.3321` | `+4.0125` |
| 6 | `FCR_80MW` | `47.9252` | `9.3048` | `7.1202` | `3.2230` | `19.6480` | `19.6480` | `+6.3284` |
| 7 | `FCR_20MW` | `0.0000` | `0.0000` | `0.0000` | `24.2643` | `24.2643` | `24.2643` | `+10.9447` |

- Continuous optimum: `R* = 49.5239 MW` (`R_bess = 17.4491 MW`), matching author's `49.524 MW` / `17.449 MW`.
- 1D `FCR_50MW` stability bounds: `c_opp in (110.51, 273.57) EUR k/MW-yr` (author: `110.52` to `273.57`), `sigma_jump in (25.42, 35.19) MW` (author: `25.42` to `35.19`), `R_vpp in (19.27, 45.56) MW`.

---

## Part B: Adversarial Determinism, Rivals & Non-Giveaway Audit — PASS (PINNED)

### B.1 Step 1 Adversarial Rival Battery (22 Specifications Run in Code)

| Specification | `k` | `BIC` (`Delta BIC`) | `LB24 Q` (`p`) | `c_opp` (EUR k/MW-yr) | Band / Call | Sec. 2.1 Gate |
|---|---:|---:|---:|---:|---|---|
| **Joint `UC-UR-X AR(2)` [Baseline]** | **6** | **2031.68 (`0.00`)** | **16.2 (`0.8791`)** | **194.15** | **`MID` / `FCR_50MW`** | **WINNER (Min BIC + White)** |
| `ARIMAX(2,1,2) + MNZ` | 6 | 2031.68 (`0.00`) | 16.2 (`0.8791`) | 194.15 | `MID` / `FCR_50MW` | Valid (exact bijection) |
| `2-step Diff-OLS + UC-UR` | 5 | — (fixed `beta_W`) | 16.0 (`0.8830`) | 194.07 | `MID` / `FCR_50MW` | Valid (holds call) |
| `Whittle Spectral UC-UR` | 6 | — (freq domain) | — | 194.17 | `MID` / `FCR_50MW` | Valid (holds call) |
| `Split-Half Pooled UC-UR` | 6 | — | — | 194.16 | `MID` / `FCR_50MW` | Valid (holds call) |
| `Diffuse Kalman RTS Post. RMS` | 6 | — | — | 194.12 | `MID` / `FCR_50MW` | Valid (holds call) |
| `RTS Smoothed Point SD` | 6 | — | — | 182.70 | `MID` / `FCR_50MW` | Shrunk mean, still `MID`/`FCR_50MW` |
| `UC-UR AR(2) + drift` | 7 | 2039.09 (`+10.07`) | 16.2 (`0.8792`) | 194.10 | `MID` / `FCR_50MW` | Worse BIC, holds call |
| `UC-UR AR(2) + Meas` | 7 | 2041.64 (`+9.96`) | 15.7 (`0.8972`) | 200.72 | `MID` / `FCR_50MW` | Worse BIC, holds call |
| `UC-UR AR(3)` | 7 | 2041.93 (`+10.25`) | 15.8 (`0.8947`) | 196.70 | `MID` / `FCR_50MW` | Worse BIC, holds call |
| `UC-UR ARMA(2,1)` | 7 | 2042.14 (`+10.46`) | 16.2 (`0.8791`) | 193.90 | `MID` / `FCR_50MW` | Worse BIC, holds call |
| `UC-UR AR(4)` | 8 | 2042.35 (`+10.67`) | 15.5 (`0.9059`) | 199.32 | `MID` / `FCR_50MW` | Worse BIC, holds call |
| `UC-UR + 1/2/3 Diurnal Harmonics` | 8–12 | 2041.8–2077.4 (`+10.2..+45.7`) | pass | 194.20–195.50 | `MID` / `FCR_50MW` | Worse BIC, holds call |
| `LLT + AR(2) UC-UR` | 7 | 2108.49 (`+76.82`) | 15.9 (`0.8904`) | 194.39 | `MID` / `FCR_50MW` | Worse BIC, holds call |
| `Harvey Trig UC-UR` | 7 | 2090.00 (`+58.32`) | 64.7 (`0.0000`) | 109.76 | `LOW` / `FCR_60MW` | **REJECTED** (BIC `+58.3` & LB24 fail) |
| `UC-0 AR(4)` | 7 | 2689.32 (`+657.6`) | 514.0 (`0.0000`) | 397.36 | `HIGH` / `FCR_40MW` | **REJECTED** (BIC & LB24 fail) |
| `ARMAX(1,1,1)` (`AR(1)` cycle) | 4 | 2957.24 (`+925.6`) | 835.7 (`0.0000`) | — | — | **REJECTED** (BIC & LB24 fail) |
| `UC-0 ARMA(2,1)` | 6 | 3010.45 (`+978.8`) | 668.7 (`0.0000`) | 488.12 | `HIGH` / `FCR_40MW` | **REJECTED** (BIC & LB24 fail) |
| `LLT + AR(2) UC-0` | 6 | 4533.82 (`+2502`) | 2159 (`0.0000`) | 431.98 | `HIGH` / `FCR_40MW` | **REJECTED** (BIC & LB24 fail) |
| `UC-0 AR(2)` (`cap=0.980` / `0.985` / `0.995`) | 5 | 5814 / 5721 / 5396 (`+3364..+3783`) | 3780 / 3357 (`0.0000`) | 353.85 / 412.47 / 730.92 | `HIGH` / `FCR_40MW` | **REJECTED** (BIC & LB24 fail) |
| `UC-0 AR(2)+Meas` | 6 | 5731.67 (`+3700`) | 3357 (`0.0000`) | 412.47 | `HIGH` / `FCR_40MW` | **REJECTED** (BIC & LB24 fail) |
| `Level-OLS + UC-UR` | 5 | 6210.05 (`+4181`) | 20.3 (`0.6807`) | 216.78 | `MID` / `FCR_50MW` | **REJECTED** (BIC `+4181`) |
| `Harvey Trig UC-0` | 5 | 12511.5 (`+10480`) | 8828 (`0.0000`) | 159.79 | `MID` / `FCR_50MW` | **REJECTED** (BIC & LB24 fail) |
| `BN filt SD` / `Diff15` / `HP(1600)` / `Hamilton` / `Roll24h` | — | non-likelihood / shrunk | — | 54.78 / 75.08 / 126.79 / 398.28 / 448.40 | Flips band/block | **REJECTED** (Sec. 2.1 population `sigma_c` & BIC rules) |

**Step 1 Finding:** **100% PINNED.** Joint `UC-UR-X AR(2)` is the unique global BIC minimizer passing `LB24 p >= 0.05`. Notably, `Harvey Trig UC-UR` (the only correlated competitor that would have left `MID` at `109.76`) fails *both* BIC (`+58.32`) and `LB24` (`Q = 64.7, p = 0.0000`). Sec. 2.1 contains zero method giveaways—default `statsmodels.UnobservedComponents` (`UC-0`) fails dramatically until the analyst discovers the spectral trough (`0.1921 < 1`) and allows `rho != 0`.

---

### B.2 Step 2 Adversarial Rival Battery (36+ Specifications Run in Code)

| Specification | `p_jump` | `sigma_jump` (MW) | Q4 `var` | Q4 `kurt` | Q4 `JB p` | Q4 `t3` | Sec. 2.2 Gate | Call |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **Kitagawa HMM-SVJ `K=21` (16/14 it)** | **10.40%** | **29.72** | **0.980** | **-0.045** | **0.591** | **0.264%** | **PASS** | **`FCR_50MW`** |
| Kitagawa HMM-SVJ `K=21` (80 it conv.) | 9.82% | 29.36 | 0.978 | -0.045 | 0.586 | 0.258% | **PASS** | `FCR_50MW` |
| Kitagawa HMM-SVJ `K=17` / `K=25` / `K=31` | 10.2–10.4% | 29.23 / 30.04 / 30.19 | 0.976–0.983 | -0.063..-0.026 | 0.366–0.794 | 0.235–0.271% | **PASS** | `FCR_50MW` |
| Kitagawa HMM-SVJ `B=3` (30m) / `B=12` (2h) | 10.2–10.6% | 28.26 / 30.75 | 0.974–0.984 | -0.055..-0.033 | 0.464–0.726 | 0.251–0.259% | **PASS** | `FCR_50MW` |
| Kitagawa HMM-SVJ Calendar Q4 (`>= Oct 1`) | 10.40% | 29.72 | 0.978 | -0.041 | 0.636 | 0.261% | **PASS** | `FCR_50MW` |
| Kitagawa HMM Merton-Scaled (`p <= 15%`) | 15.00% | 27.15 | 0.980 | +0.052 | 0.523 | 0.273% | **PASS** | `FCR_50MW` |
| Kitagawa HMM Merton-Scaled (uncapped) | 16.29% | 27.69 | 0.980 | +0.041 | 0.675 | 0.263% | FAIL (`p > 15%`) | `FCR_50MW` |
| LOO-Gauss SVJ-EM `bw=6, 12, 16, 24, 36` | 9.0–13.1% | 30.90–31.18 | 0.974–1.034 | -0.069..+0.096 | 0.074–0.787 | 0.236–0.269% | **PASS** | `FCR_50MW` |
| LOO-Gauss SVJ-EM `bw=24` octile | 9.93% | 31.75 | 0.988 | +0.045 | 0.425 | 0.270% | **PASS** | `FCR_50MW` |
| LOO-Gauss SVJ-EM `bw=48, 60, 72` | 7.7–8.0% | 30.95–31.39 | 0.950–0.964 | +0.140..+0.206 | 0.000–0.006 | 0.264–0.283% | FAIL (`JB`) | `FCR_50MW` |
| LOO-Boxcar SVJ-EM `hW=12..54` (`+/-2h..9h`) | 9.1–14.1% | 31.09–31.44 | 0.980–1.025 | -0.058..+0.076 | 0.163–0.815 | 0.246–0.266% | **PASS** | `FCR_50MW` |
| LOO-Boxcar SVJ-EM `hW=72, 90` (`+/-12h..15h`) | 8.4–8.6% | 31.19–31.38 | 0.964–0.971 | +0.118..+0.148 | 0.004–0.023 | 0.251–0.278% | FAIL (`JB`) | `FCR_50MW` |
| Hourly JF-GARCH(1,1)-Bimodal (MLE, uncap!) | 10.36% | 32.07 | 0.993 | +0.098 | 0.068 | 0.295% | **PASS** | `FCR_50MW` |
| Hourly JF-LogGARCH(1,1)-Bimodal (MLE, uncap!) | 10.31% | 32.85 | 0.991 | +0.101 | 0.058 | 0.278% | **PASS** | `FCR_50MW` |
| Hourly Raw GARCH(1,1)-Bimodal (`p <= 15%`) | 15.00% | 32.87 | 0.988 | +0.063 | 0.361 | 0.272% | **PASS** | `FCR_50MW` |
| Hourly Raw Log-GARCH(1,1)-Bimodal (`p <= 15%`) | 15.00% | 33.77 | 0.992 | +0.053 | 0.451 | 0.271% | **PASS** | `FCR_50MW` |
| Hourly Raw Log-GARCH(1,1)-Bimodal (uncap) | 30.57% | 36.44 | 0.995 | -0.005 | 0.933 | 0.249% | FAIL (`p > 15%`) | `FCR_60MW` |
| Causal 1-sided Box `3h..18h` (`p <= 15%`) | 15.00% | 33.78–35.17 | 1.027–1.058 | -0.028..+0.096 | 0.111–0.894 | 0.263–0.305% | **PASS** | `FCR_50MW` |
| Causal 1-sided Box `20h, 24h, 30h` (`p <= 15%`) | 15.00% | 35.38–36.13 | 1.028–1.029 | +0.112..+0.180 | 0.001–0.0496 | 0.308–0.316% | FAIL (`JB`) | `FCR_60MW` |
| JumpFilt LinEWMA (MLE `0.93`, RM `0.94, 0.97`, `p<=15%`) | 15.00% | 34.45–34.89 | 1.020–1.042 | -0.036..+0.055 | 0.459–0.815 | 0.259–0.272% | **PASS** | `FCR_50MW` |
| JumpFilt LogEWMA (MLE `0.96`, RM `0.94, 0.97`, `p<=15%`) | 15.00% | 33.08–34.99 | 1.026–1.029 | +0.032..+0.047 | 0.499–0.682 | 0.256–0.279% | **PASS** | `FCR_50MW` |
| *Adversarial stress:* Lin/LogEWMA uncalibrated `lam=0.978–0.980` + forced `p<=15%` | 15.00% (uncap 16.3–21.2%) | 35.30–36.15 | 1.015–1.039 | +0.040..+0.111 | 0.053–0.614 | 0.264–0.297% | *See note below* | `FCR_60MW` |
| Bipower / MedRV / MinRV / Tripower | 0% | 16.75 / 19.38 / 21.37 / 19.35 | 1.14–1.29 | +1.57..+1.93 | 0.0000 | 1.66–2.27% | **FAIL** (`var, kurt, JB`) | `FCR_40MW` |
| 25-tick MAD `4.0s` / Local-BV `3.0–4.0s` | 0.2–1.7% | 9.80–20.71 | 0.94–1.31 | +0.35..+1.12 | 0.0000 | 0.00–2.22% | **FAIL** (`kurt, JB`) | `FCR_30/40MW` |
| Static 3.5-SD (legacy v2.4) | 1.12% | 25.19 | 0.706 | +2.338 | 0.0000 | 0.686% | **FAIL** (`var, kurt, JB`) | `FCR_40MW` |
| Global 2-GMM (zero-mean) | 23.91% | 40.72 | 0.926 | +0.378 | 0.0000 | 0.280% | **FAIL** (`p, var, kurt, JB`) | `FCR_60MW` |
| Mancini LOO `bw=12 c=2.85` (`3.0–3.5`) | 0.9–2.9% | 23.59 (14.9–21.2) | 1.026 | +0.017 | 0.5320 | **0.000%** | **FAIL** (`t3 < 0.15%`) | `FCR_40MW` |
| Raw GARCH(1,1)-Merton (uncap / `p<=15%`) | 30.38% / 15.0% | 35.53 / 29.42 | 0.991 / 0.984 | -0.006 / +0.206 | 0.987 / 0.0001 | 0.251 / 0.366% | **FAIL** (`p>15%` / `kurt, JB`) | `FCR_60/50MW` |
| LOO-Gauss Merton `bw=16` (uncap / `p<=15%`) | 19.16% / 15.0% | 31.45 / 30.04 | 1.001 / 1.002 | +0.072 / +0.131 | 0.254 / 0.0145 | 0.292 / 0.312% | **FAIL** (`p>15%` / `JB`) | `FCR_50MW` |
| 10m GARCH(1,1)-Bimodal (`p<=15%`) / Hr GARCH FixedMW | 7.5% / 13.2% | 29.90 / 26.78 | 0.984 / 0.982 | +0.129 / +0.398 | 0.013 / 0.0000 | 0.299 / 0.471% | **FAIL** (`JB`) | `FCR_50MW` |

**Step 2 Finding (Critical Adversarial Assessment):** **PINNED (with Thin-Margin Improve Note).**
Every principled, Q1–Q3-calibrated model passing Schedule Sec. 2.2—all Kitagawa HMM-SVJ grids/blocks/converged runs (`28.26–30.75 MW`), HMM Merton-Scaled (`27.15 MW`), LOO Gaussian-kernel SVJ-EM (`30.90–31.75 MW`), LOO Boxcar SVJ-EM (`31.09–31.44 MW`), MLE Hourly Jump-Filtered GARCH & Log-GARCH (`32.07–32.85 MW`, naturally sparse at `p = 10.3%`), Hourly Raw GARCH/Log-GARCH-Bimodal (`32.87–33.77 MW`), Causal 1-sided Box `3h–18h` (`33.78–35.17 MW`), and Q1–Q3 MLE or textbook RiskMetrics (`0.94`, `0.97`) JumpFilt Lin/LogEWMA (`33.08–34.99 MW`)—stays inside `(25.42, 35.19) MW` and locks **`FCR_50MW`**.
- *Why the lone adversarial stress escape (`LinEWMA/LogEWMA` at `lam = 0.978–0.980` + forced `p <= 15%`) is NOT counted as an unpinned defensible rival:* Unconstrained, it fails `p <= 15%` (`16.3%–21.2%`); when calibrated on Q1–Q3 per Schedule Sec. 2.2 ("calibrated on Q1-Q3 2027"), MLE selects `lam = 0.93` (`LinEWMA`, `34.56 MW`) and `lam = 0.96` (`LogEWMA`, `34.22 MW`), both firmly `FCR_50MW`. Hard-coding `lam = 0.980` forfeits `452–1,147` log-likelihood points on Q1–Q3 (`544–674` on Q4 vs Kitagawa HMM-SVJ `-59,123.4`) and leaves `5`-sigma residual volatility clustering (`ac1(z^2) = +0.044 to +0.050` vs `-0.013` for LOO-Gauss), confirming it is a phase-lagged, misspecified smoothing choice rather than a defensible calibrated estimator.
- *Thin-Margin Note (Part B.7):* Because the passing family spread (`27.15–34.99 MW`, or `27.26–33.71 MW` for author-listed routes) is `6.45–7.84 MW` against the `9.77 MW` `FCR_50MW` window `(25.42, 35.19) MW`, the gap to the upper boundary is less than twice the inter-family spread. Flagged transparently under **Improve**.

---

### B.3 Step 3 Adversarial Rival Battery (25 Specifications Run in Code)

| Specification | `k` | `BIC` (`Delta BIC`) | `beta_DR` | `R_vpp` (MW) | Tier / Call | CZ `t`-stat | Sec. 2.3 Gate |
|---|---:|---:|---:|---:|---|---:|---|
| **Maddala-Nelson Indep. Normal [Baseline]** | **8** | **28826.67 (`0.00`)** | **0.305474** | **32.07** | **`VPP_30MW` / `FCR_50MW`** | **`+0.27`** | **WINNER (Min BIC + Unbiased)** |
| MN + `(B * SOC)` in `S` | 9 | 28833.57 (`+6.90`) | 0.310989 | 32.65 | `VPP_30MW` / `FCR_50MW` | `+0.15` | Worse BIC, holds call |
| MN Correlated BVN (`rho = +0.0805`) | 9 | 28834.57 (`+7.90`) | 0.297621 | 31.25 | `VPP_30MW` / `FCR_50MW` | `+0.03` | Valid (worse BIC, holds call) |
| MN + `chemistry` / `rated_inverter_kw` / `B^2` in `S` | 9 | 28834.8–28834.9 (`+8.1..+8.3`) | 0.2767–0.3049 | 29.05–32.01 | `VPP_30MW` / `FCR_50MW` | `+0.22` | Worse BIC, holds call |
| MN + `(LOAD * TEMP)` / `(volt, year)` in `D` | 9–10 | 28835.2–28841.5 (`+8.5..+14.8`) | 0.3053–0.3055 | 32.06–32.08 | `VPP_30MW` / `FCR_50MW` | `+0.10..+0.25` | Worse BIC, holds call |
| MN Heteroscedastic (`sS(B), sD(L)`) | 10 | 28842.10 (`+15.43`) | 0.306715 | 32.21 | `VPP_30MW` / `FCR_50MW` | — | Worse BIC, holds call |
| MN + Corridor / Feeder-Grp / 48 Substation FE | 11–55 | 28845.8–29150.4 (`+19.1..+323.7`) | 0.3046–0.3089 | 31.98–32.44 | `VPP_30MW` / `FCR_50MW` | `-0.22..+0.81` | Worse BIC, holds call |
| MN Truncated-Normal EM | 8 | 28826.7 | 0.305404* | 32.07 | `VPP_30MW` / `FCR_50MW` | `+0.27` | Valid (same MLE; `31.73` at 150 it) |
| MN Student-`t(15)` / Logistic | 8 | 28860.5 / 28923.3 (`+33.8 / +96.6`) | 0.3036 / 0.3003 | 31.88 / 31.54 | `VPP_30MW` / `FCR_50MW` | — | Valid (holds call) |
| 4-Corridor Stratified MN | 32 | 29014.47 (`+187.8`) | 0.308795 | 32.42 | `VPP_30MW` / `FCR_50MW` | — | Valid (holds call) |
| MN drop `SOC` / Energy-only `(B * SOC)` | 7 | 28992.4 / 29039.6 (`+165.7 / +212.9`) | 0.3168 / 0.3224 | 33.27 / 33.85 | `VPP_30MW` / `FCR_50MW` | `+0.80 / +2.29` | Worse BIC, holds call |
| Log-Normal Short-Side MN | 8 | 29006.50 (`+179.8`) | 0.4418 (AME) | 46.39 | `VPP_50MW` | — | **REJECTED** (BIC `+179.8`) |
| Clark-Expectation NLLS (`dSSE=1404.7, F=59.04`) | 8 | — | 0.290658 | 30.52 | `VPP_30MW` / `FCR_50MW` | `+0.29` | Valid NLLS (holds call) |
| Deterministic-Kink NLLS (`Vuong z = +5.49` BIC-adj) | 7 | 28946.00 (`+119.32`) | 0.214289 | 22.50 | `VPP_20MW` / `FCR_50MW` | **`-4.63`** | **REJECTED** (BIC & CZ bias) |
| 25-bin Heteroscedastic IRW-NLLS | — | — | 0.213870 | 22.46 | `VPP_20MW` / `FCR_50MW` | **`-4.58`** | **REJECTED** (CZ bias) |
| 2-Component MoE (logit gate) | 13 | 28949.98 (`+123.31`) | 0.208812 | 21.93 | `VPP_20MW` / `FCR_50MW` | — | **REJECTED** (BIC `+123.3`) |
| `Poly2` full pairwise interactions | 16 | 28972.87 (`+146.19`) | 0.1015–0.1579 | 10.65–16.58 | `VPP_10/20MW` | — | **REJECTED** (BIC `+146.2`) |
| SFA Normal-HalfNormal / Battese-Coelli | 5 / 8 | 29538.4 / 29205.7 (`+711.7 / +379.0`) | 0.1049 / 0.1045 | 11.02 / 10.98 | `VPP_10MW` | — | **REJECTED** (BIC) |
| Multiple OLS / Pooled OLS / QuantReg `0.75..0.95` / Low-Load `5–15%` slices | 3–6 | 29209–29653 (`+383..+826`) | 0.102–0.141 | 10.73–14.79 | `VPP_10MW` | — | **REJECTED** (BIC & attenuation) |

**Step 3 Finding:** **100% PINNED.** Maddala-Nelson Independent Normal is the unique global BIC minimizer across all 25 specifications (`BIC = 28826.67`, crossing-zone `t = +0.27`), and every valid short-side variant lands tightly in `VPP_30MW` (`29.05–33.85 MW`).

---

### B.4 Comprehensive 16-Row Semantic & Operational Fork Table (Run in Code)

| # | Fork Category | Alternative Operationalization | Computed Figure(s) | Call | Leaves Band / Flips? | Pin (Quoted / Data Proof) |
|---:|---|---|---|---|---|---|
| 1 | Who counts (scope) | Include 4 excluded archives (Portugal REN, Ebro, Pyrenees, Madrid) | Different hub/tariffs | Would corrupt | Flips if mixed | **PINNED:** Schedule Sec. 1.1 & `Hub_Scope_Register` R10 explicitly exclude all 4 archives. |
| 2 | Population & window (Q4 split) | Calendar Q4 (`>= 2027-10-01T00:00:00Z`, `n = 13,248`) vs exact 3/4 (`n = 13,140`) | `sigma_jump = 29.72 MW`, Q4 `JB p = 0.636`, `t3 = 0.261%` | `FCR_50MW|VPP_30MW|MID` | No / No | Identical full-year figure and PASS verdict. |
| 3 | Population & grain (Step 3 fleet) | Scale `beta_DR` by 2027 OEM sample sum (`33.447 MWh`) vs filed `105.0 MWh` | `R_vpp = 10.22 MW` (`VPP_10MW`) | `FCR_40MW|VPP_10MW|MID` | Yes / **Flips** | **PINNED:** Schedule Sec. 2.3 & `iberred_reserve_schedule_2028.xlsx` (`Contract_Parameters` R12) state `VPP_FLEET_MWH = 105.0 MWh` and `R_vpp = 105.0 * beta_DR`. |
| 4 | Comparison units (Step 1 `sigma_c`) | Conditional-mean BN filtered SD (`54.78`) or RTS point SD (`182.70`) vs unconditional `sqrt(Var(c(t)))` (`194.15`) | BN `54.78` (`LOW`); RTS pt `182.70` (`MID`) | BN -> `FCR_60MW`; RTS pt -> `FCR_50MW` | BN flips; RTS pt holds | **PINNED:** Schedule Sec. 2.1 defines `sigma_c = sqrt(Var(c(t)))` as "unconditional stationary population standard deviation of `c(t)`, distinct from variance-shrunk conditional-mean filtered estimates `E[c(t) | I_t]`." |
| 5 | Estimator family (Step 1) | Orthogonal `UC-0 AR(2)` / `AR(4)` / `ARMA(2,1)` / `LLT` / `Harvey Trig` | `c_opp = 353.85–730.92` (`HIGH`) | `FCR_40MW|VPP_30MW|HIGH` | Yes / **Flips** | **PINNED:** Schedule Sec. 2.1 requires min BIC + `LB24 p >= 0.05`. All `UC-0` models lose BIC by `+658..+10,480` and fail `LB24 (p = 0.0000)`. |
| 6 | Estimator neighbor (Step 1) | `UC-UR AR(3/4)` / `ARMA(2,1)` / `+Meas` / `+drift` / `+diurnal` / `LLT UC-UR` | `c_opp = 193.90–200.72` (`MID`) | `FCR_50MW|VPP_30MW|MID` | No / No | Worse BIC (`+9.96..+76.82`) and all stay in `MID` & `FCR_50MW`. |
| 7 | Fitted form & ceiling (Step 1) | Correlated `Harvey Trig UC-UR` (damped trigonometric cycle) | `c_opp = 109.76` (`LOW`) | `FCR_60MW|VPP_30MW|LOW` | Yes / **Flips** | **PINNED:** Loses BIC by `+58.32` (`2090.00` vs `2031.68`) AND fails `LB24 (Q = 64.7, p = 0.0000)`. |
| 8 | Estimator family (Step 2) | Multipower (`Bipower`, `MedRV`, `MinRV`, `Tripower`) or Hard-threshold (`MAD25`, `Local-BV`, `Mancini LOO 2.85`, `Static 3.5-SD`) | `sigma_jump = 9.80–25.19 MW` | `FCR_30MW` or `FCR_40MW` | Yes / **Flips** | **PINNED:** Schedule Sec. 2.2 Q4 calibration gate: multipower/MAD/BV/static fail `JB p = 0.0000`; Mancini LOO `2.85` fails `P(|z|>3) = 0.000% < 0.15%`. |
| 9 | Estimator neighbor (Step 2) | `HMM K=17/25/31`, `B=3/12`, `80 it`, `HMM Merton p<=15%`, `LOO-Gauss/Boxcar SVJ-EM`, `Hourly JF-GARCH/Log-GARCH`, `Hourly Raw GARCH/Log-GARCH p<=15%`, `CausalBox 3h–18h`, `MLE/RM EWMA p<=15%` | `sigma_jump = 27.15–35.17 MW` | `FCR_50MW|VPP_30MW|MID` | No / No | All pass Sec. 2.2 and lock `FCR_50MW` (see thin-margin note for lagged causal `p<=15%` models). |
| 10 | Weights / `IV_ann` definition (Step 2) | `sum(E[sigma_t^2 | Y])` (`29.72 MW`) vs `sum(exp(2 E[h|Y]))` (`31.41 MW`) vs `sum(wc * r^2)` (`32.72 MW`) on HMM-SVJ | `29.72` / `31.41` / `32.72 MW` | `FCR_50MW|VPP_30MW|MID` | No / No | Standard jump-diffusion `IV = sum E[sigma_t^2]`; all 3 stay strictly in `FCR_50MW`. |
| 11 | Demeaning & boundary (Step 2) | Demeaned `RV_ann = sum((r - rbar)^2)` (`44,491,503.70`) vs raw `sum(r^2)` (`44,492,291.26`) | `sigma_jump = 29.7216` vs `29.7223 MW` | `FCR_50MW|VPP_30MW|MID` | No / No | `-0.0007 MW` delta; Schedule Sec. 2.2 states "realized squared ACE variation". |
| 12 | Estimator family (Step 3) | `OLS`, `Poly2`, `QuantReg`, `SFA`, `2-MoE`, `Kink-NLLS`, `IRW-NLLS` | `R_vpp = 10.65–22.50 MW` (`VPP_10/20MW`) | Flips VPP tier (and block w/ S1) | Yes / **Flips** | **PINNED:** Schedule Sec. 2.3 min full-dist BIC (`+119..+826` worse) + crossing-zone unbiasedness (`Kink t = -4.63`, `IRW t = -4.58`). |
| 13 | Covariates & functional form (Step 3) | Add `B*SOC`, `rated_inverter_kw`, `chemistry`, `B^2`, `Corridor/Substation FE`, `Heteroscedastic`, or `Log-Normal MN` | Linear MN variants `29.05–33.85 MW` (`VPP_30MW`); Log-Normal `46.39 MW` | Linear holds; Log-Normal flips | Log-Normal flips | **PINNED:** All linear variants lose BIC (`+6.9..+323.7`) & stay `VPP_30MW`; Log-Normal loses BIC by `+179.83`. |
| 14 | Missing / censored / DST / anomalies | Drop vs quarantine tombstones, `AMENDED` dupes, mixed units, Oct 31 Madrid DST folds, `SUBSTATION_SUMMARY` roll-ups | Exact 35,040 / 52,560 / 4,800 / 480 spines | `FCR_50MW|VPP_30MW|MID` | No / No | **PINNED:** Schedule Sec. 1.2 + shipped `iberred_telemetry_conformation_etl.py` (`SEAL-IBERRED-MESETA-2028-03-10`). |
| 15 | Constants, units, rounding & order | Every constant (`250.0`, `18,500`, `105.0`, `6.20`, `4.00`, `400`, `8,760`, `155/245`, `[0,15)..`, tie-break) + 4-dec vs float64 rounding | Max `C(R)` delta `0.0001 M/yr` | `FCR_50MW|VPP_30MW|MID` | No / No | **PINNED:** Identical in `schedule_ir_bal_2028.pdf` table & `iberred_reserve_schedule_2028.xlsx` (`Contract_Parameters`). Zero external constants. |
| 16 | Joint valid-route corners | Worst-case 3-way corners across valid Step 1 (`194.06–200.91`), Step 2 (`27.26–34.99`), Step 3 (`31.25–32.42`) | `FCR_50MW` wins every corner (min margin `+0.0067 M` at `194.06 x 34.99 x 32.42`; `+0.199 M` across author's valid routes) | `FCR_50MW|VPP_30MW|MID` | No / No | Every valid combination locks `FCR_50MW|VPP_30MW|MID`. |

---

### B.5 Prompt-Instruction Replay, Overused-Strategy & Rule-Application Check

1. **Prompt-Instruction Replay (Part B.6):** Every sentence in `prompt.txt` ("lock in under its balancing schedule", "what drives the opportunity cost, contingency risk, and distributed storage yield", CSV schedule, linked workbook, upgraded Python pipeline) is obeyed literally by the author's solution. Zero divergence between literal reading and golden answer.
2. **Overused-Strategy Check (45 Closed Lessons):**
   - **Step 1 (`UC-UR-X` correlated trend-cycle):** Clean — NOT on the closed-lesson list. Genuine econometric state-space identification relaxing the default `rho = 0` orthogonality assumption when first-differenced spectra drop below `S_dy(0)`.
   - **Step 2 (Q4-calibrated stochastic-volatility ACE jump deconvolution):** Clean — NOT on the closed-lesson list. Genuine nonparametric-bias vs parametric-SVJ jump deconvolution under submerged `2.45*sigma_t` discrete trips; strictly out-of-sample Q4 evaluation prevents any in-sample overfitting trap.
   - **Step 3 (Maddala-Nelson short-side disequilibrium):** Clean — NOT the closed "values at a limit" (fixed-cap Tobit) lesson because `peak_shave_kw` is strictly positive (`min = 14.24 kW`), exhibits zero pile-up at any fixed cap (exceeding `rated_inverter_kw` in 2,316 rows), and arises from an unobserved stochastic minimum of two covariate-driven latent processes where even deterministic-kink NLLS fails crossing-zone unbiasedness (`t = -4.63`).
3. **Rule-Application & Surface-Read Check:** Clean. None of the three steps is a rule-application lookup—Schedule `IR-BAL-2028` pins business estimands and standard statistical acceptance gates (`BIC + LB24`, `Q4 Gaussian PIT + sparsity`, `full-distribution BIC + crossing-zone unbiasedness`) without naming or hinting at any estimation method. Legacy v2.4 staging views are transparently labeled "baseline exports only" (Sec. 1.2), and every step independently stumps strong textbook statistical replacements (`UC-0`, `Bipower`/`Mancini LOO`, `Poly2`/`SFA`/`Kink-NLLS`).

---

## Improve Notes (Non-Blocking) & Fix

- **Fix:** **none** (Verdict: **DETERMINISTIC**, Disposition: **APPROVE**).
- **Non-blocking `improve` notes (for author awareness):**
  1. *Step 2 upper margin note (Part B.7):* Passing Step 2 models span `27.15–33.77 MW` (up to `34.99 MW` for Q1–Q3-calibrated/RiskMetrics `p <= 15%` causal EWMA) inside the `(25.42, 35.19) MW` `FCR_50MW` window, making the upper margin thin (`1.48 MW` for `Hourly Log-GARCH`, `0.20–0.62 MW` for causal EWMA) relative to the inter-family spread, and an uncalibrated over-smoothed causal `Lin/LogEWMA` (`lam >= 0.978`) forced against the `p = 15%` cap can cross `35.19 MW` while passing the 5 Q4 moment/tail thresholds despite losing 500+ Q4 log-likelihood points and leaving 5-sigma `z^2` autocorrelation. No fix is required because uncalibrated over-smoothed `lam` violates Q1–Q3 calibration, but this is worth noting if any future revision tightens Sec. 2.2 with a Q4 predictive likelihood tie-break or `z^2` whiteness check.
  2. *Step 2 Q4 standardization note:* For Kitagawa HMM-SVJ, held-out Q4 standardization passes under exact 1-step Rosenblatt PIT (`JB p = 0.5913`) as stated in the Step-by-Step, whereas naive division `r_t / sqrt(E[sigma_t^2 | I_{t-1}])` fails JB (`kurt = +1.17`) due to state-mixture uncertainty. Point-estimate out-of-interval models (`LOO-Gauss SVJ-EM`, `Hourly Log-GARCH`, `Hourly JF-GARCH`) pass direct division cleanly and lock the same `FCR_50MW` call.
  3. *Minor non-deciding reference deltas in prose:* `UC-0 AR(2)` quotes `353.86` (matching AR root cap `0.980`; unconstrained `cap=0.995` gives `556.26–730.92`, same `HIGH -> FCR_40MW` rejection); `Global 2-GMM` zero-mean gives `40.72 MW` vs quoted `43.00 MW` (same `FCR_60MW` + `JB p = 0.0000` rejection); `Rolling-24h` trailing on `y_t` gives `448.40` vs quoted `507.84` (same `HIGH` + non-likelihood rejection). None affects any deciding figure, valid route, or pin.
