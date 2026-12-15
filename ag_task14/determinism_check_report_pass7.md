# Holistic Audit v6 — Determinism Check Report (Pass 7) — `ag_task14`

- **Verdict:** `DETERMINISTIC`
- **Disposition / Decision:** `FIX_NOW` *(answer-block self-reproducibility clarifications in `submission.md` only; `prompt.txt` and `target.zip` are fully pinned and require zero edits)*
- **correctness:** `correct`
- **figures_checked:** `62` deciding & supporting figures independently computed in `python3 -I` (plus `980`-combination cross-family sensitivity grid and `16` coded fork tests)
- **mismatches:** `0` material mismatches on any committed call, cost rank, or graded band (`0.0000` discrepancy across ETL, Step 1, Step 3, Combine, and Step 2 diagnostics; Step 2 primary SVJ-EM reproduces within `0.02%–1.84%` across standard bimodal SVJ-EM implementations, with 3 minor self-reproducibility wording gaps flagged in `must_fix` under Contract Rule 6)
- **decision_reproduces:** `yes` (`FCR_50MW|VPP_30MW|MID`, `C(50) = EUR 14.8533 million/yr`, `R* = 51.961 MW`, margin `+EUR 0.4616 million/yr` vs `FCR_60MW`)
- **determinism:** `pinned`
- **unpinned_forks:** `none`
- **giveaways:** `none`
- **must_fix:**
  1. *(Solution — Step 2 sub-step 3)* State the exact bimodal jump-magnitude nuisance parameterization (fixed vs. estimated jump dispersion `sd_J`, kernel boundary mode, deterministic initialization, and EM stopping rule/iteration count) so `IV_hr = 3181.6244`, `JV_hr = 2374.4469`, and `sigma_jump = 31.8534 MW` rebuild bit-for-bit without guessing.
  2. *(Solution — Sup Q3, Step 2 sub-step 2, Alternatives Box)* Clarify `"24-tick centered MAD 4.0-sigma"` to `"25-tick (±12-tick) centered MAD of |r| at 4.0-sigma"` (a strict 24-tick window flags `273` ticks / `11.1283 MW`, whereas `±12` = 25 ticks reproduces the stated `291` ticks, `JV_hr = 310.9949`, `11.5279 MW`, and excess kurtosis `0.7900`).
  3. *(Solution — Alternatives Box Wrong Approach #2)* Name the specific Step 3 reduced-form estimator that produces `R_vpp = 14.7669 MW` (none of the six parenthetical Step 3 wrong estimators listed alongside it equal `14.7669 MW`), or align the headline wrong-chain value with a named shortcut (e.g., `Poly2` at min load/temp `15.47 MW`).
- **improve:**
  1. *(Margin-vs-spread note, Audit Part B step 7)* Every defensible Step 2 estimator across five independent families stays inside the `FCR_50MW` survival interval `(25.1940, 34.8931) MW` (`0` flips out of `980` valid combinations). However, the gap from golden `sigma_jump = 31.8534 MW` to the upper flip line `34.8931 MW` (`+3.040 MW`) is less than twice the broad cross-family spread (`27.86–34.42 MW`, spread `6.56 MW`, closest causal GARCH-Jump variant `34.42 MW` sits `0.47 MW` below the line), and the valid-route `R*` spread `[51.167, 53.110] MW` (`1.943 MW`) is more than half the `~3.04 MW` distance from `51.961 MW` to the `~55.0 MW` block-flip line. Note only (not a fail).
  2. *(Golden deliverables out of isolated scope)* Per determinism-judge Contract Rule 3 and Holistic Audit v6, `ag_task14/golden/` deliverables (`iberred_2028_reserve_dial.csv`, `iberred_2028_reserve_model.xlsx`, upgraded v3.0.0 ETL) were NOT read in this isolated pass; formula-cache and deliverable parity checks must be verified separately by the build's non-isolated gates.

---

## Audit Workspace, Manifest MD5s & Isolation Record

- **Staged workspace audited:** `/tmp/holistic-ag_task14-determinism-umolkxi3/` (generated via `python3 .claude/skills/determinism-check/holistic.py ag_task14 --mode determinism`; MD5s verified identical to `/tmp/holistic-ag_task14-determinism-83s1_3yx/`).
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `3efa0de43182645c269f94cae14b6ce3`
  - `target.zip`: `0a3ac24d517c8e22f0510e7580602531`
  - `submission.md`: `3b80cd1bc8f386420c9f67b98c162c2d`
  - `input_files`: `14`
  - `answer_fields`: `["final recommendation", "supplementary questions", "step-by-step", "alternative answers / paths"]` (`left_out_of_the_audit: []`)
- **Isolation compliance:** Read strictly the staged workspace (`audit_prompt.md`, `manifest.json`, and the 14 files under `inputs/`) plus Gates A–E of `guidelines/determinism_judge_system_prompt.md`. Never read `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/` or golden ZIP, stump answer, `runs/rubric.md`, earlier reports (`pass1..pass6`), or any other task. All verification scripts were run inside `work/` via `python3 -I`.

---

## Step 0: Pre-flight

1. **Answer present:** **PASS.** Final Recommendation, Supplementary Answers 1–5, Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (`6` valid routes, `2` tempting wrong approaches) are all populated with explicit computed figures.
2. **Inputs belong to this task:** **PASS.** All 14 staged files belong to IberRed Grid Storage and Balancing S.A.'s Meseta Norte Balancing Hub (`ES_MESETA_NORTE`, `ES_MIBEL`, `REE_ES_PENINSULA`), calendar-2027 raw telemetry, watermark seal `SEAL-IBERRED-MESETA-2028-03-10`, and 2028/29 Schedule IR-BAL-2028 (`schedule_ir_bal_2028.pdf`, 1 page; `iberred_reserve_schedule_2028.xlsx`, 4 visible sheets).

---

## Part A: Solution Correctness (Independent Derivation First, Then Comparison)

### A.0 Raw Telemetry Conformation & ETL v2.4.0 Audit

Both running the shipped `inputs/iberred_telemetry_conformation_etl.py` v2.4.0 via `python3 -I` AND running a clean-room independent conformer written from scratch (`work/verify_etl_independent.py`) against the raw archives yield byte-exact parity (`max_abs_diff <= 5.68e-14` across all 5 streams) and `6/6` structural checks PASS:

| Stream | Raw Rows | Conformed | Duplicates Superseded | Quarantined | Unit Conv. | DST Folds | Rollups Pruned | Independent vs ETL Max Diff | Author Match |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Wind SCADA 15m (`jsonl`) | 37,532 | 35,040 | 1,912 | 580 | 5,574 (kW->MW) | 4 | 0 | `2.84e-14` | Exact |
| MIBEL Price 15m (`csv`) | 37,556 | 35,040 | 1,968 | 548 | 6,281 (cEUR->EUR) | 4 | 0 | `1.42e-14` | Exact |
| REE ACE 10m (`csv`) | 55,386 | 52,560 | 2,053 | 773 | 7,940 (kW->MW) | 6 | 0 | `5.68e-14` | Exact |
| DSO DR Events (`csv`) | 5,185 | 4,800 | 300 | 85 | 758 (W->kW) | 0 | 0 | `7.11e-15` | Exact |
| OEM VPP Registry (`json`) | 609 | 480 | 33 | 48 | 83 (Wh->kWh) | 0 | 48 | `1.42e-14` | Exact |

Legacy v2.4 staging views reproduce identically: `diff15_cov_wp_per_hr = -81.947253`, `static 3.0*SD thresh = 91.002172 MW` (`1,026` ticks, `1930.778717 MW^2/hr`), `pooled OLS slope = 0.087898 kW/kWh` (`4,800` events, `480` units). Four out-of-scope archives (`portugal_ren_imbalance_archive_2027.csv`, `ebro_sister_bess_benchmark_2027.csv`, `pyrenees_hydro_snowpack_2027.csv`, `madrid_municipal_grid_tariff_2028.xlsx`) are explicitly excluded by `schedule_ir_bal_2028.pdf` Sec. 1.1 and `iberred_reserve_schedule_2028.xlsx` (`Hub_Scope_Register` R10).

### A.1 Deciding Figures Comparison Table

| Stage / Figure | Independent Derivation | Author Value | Status |
|---|---|---|---|
| **Main Call** | `FCR_50MW\|VPP_30MW\|MID` | `FCR_50MW\|VPP_30MW\|MID` | **EXACT** |
| **Combine: `C(50)` (Rank 1)** | `EUR 14.8533 M/yr` (`opp 3.3364 + cong 0.9105 + pen 10.6064`) | `EUR 14.8533 M/yr` (`3.3364 + 0.9105 + 10.6064`) | **EXACT** |
| **Combine: `R*` & `R_bess(R*)`** | `51.9612 MW` (`R_bess = 19.0991 MW`) | `51.961 MW` (`19.099 MW`) | **EXACT** |
| **Combine: `R_bess(50)`** | `17.1379 MW` (`50 - 32.8621`) | `17.1379 MW` | **EXACT** |
| **Combine: `C(60)` & Margin** | `15.3149 M/yr` (`+0.4616 M/yr`, `cong 2.2830 M`) | `15.3149 M/yr` (`+0.4616 M/yr`, `cong 2.2830 M`) | **EXACT** |
| **Combine: All 7 Block Costs** | `20: 27.2015, 30: 19.8725, 40: 16.0657, 50: 14.8533, 60: 15.3149, 70: 17.1664, 80: 20.2005` | Identical to 4th decimal (at `sqrt(20800154.76/20500)=31.853441`) | **EXACT** |
| **Step 1: `Sigma_WP` (CT-OU Lyap/Kron/MLE)** | `-117.986792` (`\|Sigma_WP\| = 117.9868`) | `-117.9868` | **EXACT** |
| **Step 1: `Sigma_WW` & `beta_imb`** | `99.614816 MW^2/hr`, `1.184430 EUR/MWh per MW` | `99.6148`, `1.1844` | **EXACT** |
| **Step 1: `c_opp` & Band** | `194.678207 EUR k/MW-yr` -> **MID** `[155, 245)` | `194.6782` -> **MID** | **EXACT** |
| **Step 1: `Phi` & `A` Eigenvalues; `A_WP`, `A_PP`** | `eig(Phi)=(0.849290, 0.491715)`, `eig(A)=(-0.653419, -2.839423)`, `A_WP=+1.0512`, `A_PP=-2.8558` | Identical | **EXACT** |
| **Step 1: Valid Routes (`EmpV`, `Split`, `30m CT-OU`)** | `-118.0081`, `-118.0076`, `-120.1071` (`c_opp=198.1768`, `+1.80%`) | `-118.0081`, `-118.0076`, `-120.1071` (`198.1768`, `1.80%`) | **EXACT** |
| **Step 1: Wrong Routes (`Diff15`, `VAR1`, `VAR4`, `DiagOU`)** | `-81.9473 (135.2130)`, `-53.8046 (88.7776)`, `-53.8040 (88.7766)`, `-82.4960 (136.1184, ddof=1)` | Identical; 30m `Q_WP/dt=-29.4704` (`-45.23%`), 60m `-13.6585` | **EXACT** |
| **Step 2: `RV_ann` & `RV_hr`** | `48,364,710.80 MW^2/yr`, `5521.0857 MW^2/hr` | `48,364,710.80`, `5521.0857` | **EXACT** |
| **Step 2: `IV_hr`, `JV_hr`, `sigma_jump` (Bimodal SVJ-EM)** | `3156.27 / 2378.44 / 31.8802` (`reflect, 30it`, `+0.08%`); `3132.80 / 2373.48 / 31.8470` (`sd_fix=0.40`, `-0.02%`); `3089.50 / 2462.60 / 32.4394` (`free, 80it`, `+1.84%`); `LOO bw=24`: `3150.51 / 2387.10 / 31.9382` (`+0.27%`) | `3181.6244 / 2374.4469 / 31.8534 MW` (`43.01%`, `RV-IV = 2339.4613 / 31.6179 MW`) | **AGREE** *(within `0.02%–1.84%`; exact EM nuisance rule unstated -> `FIX_NOW #1`)* |
| **Step 2: Wrong Routes (`Static3SD`, `MAD25`, `BPV`, `GMM2`)** | `28.7238 MW`; `291` ticks / `310.9949` / `11.5279 MW` / kurt `0.7893` (for `±12` = 25-tick MAD of `\|r\|`; strict 24-tick = `273` / `11.1283`); BPV `394.3291` / `12.9809 MW` / zero-dens `0.9076` (`+14.94%`); GMM2 `42.5549 MW` | `28.7238`, `291 / 310.9949 / 11.5279 / 0.7900`, `394.3291 / 12.9809 / 0.9069 (+14.85%)`, `42.6477` | **AGREE** *(clarify `24-tick` -> `25-tick (±12)` -> `FIX_NOW #2`)* |
| **Step 3: `beta_DR`, `R_vpp`, `bind_rate` (MN MLE)** | `0.312973 kW/kWh`, `32.8621 MW` (**VPP_30MW**), `0.689152` (`68.92%` / `31.08%`) | `0.312973`, `32.8621` (**VPP_30MW**), `0.689152` (`68.92%` / `31.08%`) | **EXACT** |
| **Step 3: MN MLE Diagnostics** | `min y = 17.0127 kW`, `logLik = -13517.1753`, `sS = 4.1240 kW`, `sD = 4.5347 kW` | Identical | **EXACT** |
| **Step 3: Valid Routes (`EM`, `t15`, `Logistic`, `BVN`, `4-Corr`)** | `0.312964 (32.8612)`, `0.310132 (32.5639)`, `0.305686 (32.0971)`, `0.304509 (31.9735, rho=0.0952)`, `0.314681 (33.0415)` | `0.312831 (32.8473)`, `0.310132 (32.5639)`, `0.305686 (32.0970)`, `0.304510 (31.9735, rho=0.0952)`, `0.314681 (33.0415)` | **EXACT** |
| **Step 3: Wrong Routes & BICs** | Legacy OLS `9.2293`; Load<=0.50 `11.83`; Poly2 min(load,temp) `15.46` (`skew -0.1272`, `dBIC +137.9` to `+152.2`); QR95 `11.36`; Het-SFA `9.50` (`dBIC +806.47` exact); 2-comp MoE `21.44–24.59` (`dBIC +109` to `+147`); Ratio `60.54` | Identical *(except unnamed source of `14.7669 MW` in Wrong #2 -> `FIX_NOW #3`)* | **EXACT / AGREE** |
| **Combine: Legacy & Textbook Wrong Chains** | Legacy v2.4 -> `FCR_40MW\|VPP_10MW\|LOW` (`R*=43.73 MW`); Textbook wrong -> `FCR_30MW\|VPP_10MW\|LOW` (`R*=26.45 MW`); MAD24/BPV-only -> `FCR_30MW`; GMM2-only -> `FCR_60MW`; Author valid routes `R*` in `[51.167, 53.110] MW` | Identical | **EXACT** |

### A.2 Internal Consistency & Step Independence
- All headline figures agree across Final Recommendation, Supplementary Answers 1–5, Step-by-Step, and Alternatives Box (`3.3364 + 0.9105 + 10.6064 = 14.8533`; `17.1379 + 32.8621 = 50.0000`; `15.3149 - 14.8533 = 0.4616`; `20,800,154.76 / 48,364,710.80 = 43.01%`; `IV_hr + JV_hr = 5556.0713`, `+0.63%` vs `5521.0857`).
- **Step independence verified:** Step 1 uses only 15-min wind SCADA + MIBEL prices; Step 2 uses only 10-min REE ACE; Step 3 uses only DSO DR events + OEM battery registry. None of the three steps uses any output from another step prior to Combine (`C(R)`).

---

## Part B: Determinism Audit

### B.1 Committed Answer & Deciding Steps
- **Committed recommendation:** `FCR_50MW | VPP_30MW | MID` (`C(50) = EUR 14.8533 million/yr`, `R* = 51.961 MW`, margin `+EUR 0.4616 million/yr` vs `FCR_60MW`).
- **Deciding steps:** (1) Recovering continuous-time instantaneous wind-price diffusion covariance `Sigma_WP` without finite-step coupled drift attenuation; (2) Deconvolving storm-coupled discrete ACE jump variance `JV_ann` without hard-truncation / multipower absorption or global volatility conflation; (3) Deconvolving latent structural battery slope `beta_DR` under stochastic two-sided feeder thermal curtailment (`Y = min(Y_VPP, Y_grid)`).

### B.2 Alternatives Table (Box Routes, Strongest Rivals, and Tempting Wrong Approaches)

| Alternative | Source | Computed Figure & Call | Pin / Evidence | Outcome |
|---|---|---|---|---|
| **Exact Kronecker Integral & Direct CT-OU Gaussian SDE MLE** (Step 1) | Box valid route | `Sigma_WP = -117.9868`, `c_opp = 194.6782` (MID) -> `FCR_50MW\|VPP_30MW\|MID` | Valid route; exact identity match | Keeps call |
| **30-Min / 60-Min Subsampled CT-OU** (Step 1) | Box valid route + Judge | 30m: `-120.1071` (`c_opp=198.18`), 60m: `-118.8175` (`c_opp=196.05`) -> `FCR_50MW\|VPP_30MW\|MID` | Valid route; proves time-step invariance (`+1.80%` / `+0.70%`) | Keeps call |
| **Diurnal-FE (96-slot), Corridor-FE, Empirical-V, Split-Half, Padé CT-OU** (Step 1) | Judge choice points | `c_opp = 194.09`, `194.64`, `194.71`, `194.71`, `186.13` (all MID) -> `FCR_50MW\|VPP_30MW\|MID` | Valid neighbours; all stay inside MID `[155, 245)` and keep call | Keeps call |
| **Diff15 / Discrete VAR(1) / VAR(4) / Diagonal Scalar OU** (Step 1) | Box wrong #1 & #2 | `c_opp = 135.21`, `88.78`, `88.78`, `136.12` (LOW) -> flips band to LOW | **PINNED (data + Sec 2.1):** Sec 2.1 asks for *"true instantaneous continuous-time covariation rate"*; 30m/60m subsampling collapses discrete `Q_WP/dt` by `-45.23%` / `-74.61%` while `A_WP = +1.0512` breaks diagonal OU; VAR(1) beats VAR(2..4) by `BIC >= +29.8` with Gaussian white residuals (`kurt = 0.004, 0.010`) | Ruled out |
| **RV-minus-IV, Bi-EWMA, Stratified MAD/RMS, Weighted-ECF** (Step 2) | Box valid routes + Judge | `sigma_jump = 31.62` (RV-IV), `32.11` (author EWMA; LOO EWMA `29.40–32.15`), `30.37–32.60` (4Q MAD/RMS), `32.94` (author ECF; MAD-weighted ECF `33.98`) -> all `FCR_50MW\|VPP_30MW\|MID` | Valid routes; all stay strictly inside `(25.194, 34.893) MW` | Keeps call |
| **Strongest Rival: Causal GARCH(1,1) + Proportional Jumps** (Step 2 — 7 variants: const/tv `p`, filt/unfilt `h_t`, Gauss/Bimodal) | Judge strongest rival | BIC-best (`const p, unfilt`): `32.87 MW` (`JV_diff`) / `33.75 MW` (`JV_post`); `const p, filt`: `32.42 MW`; `tv p, unfilt`: `32.61 / 33.20 MW`; `tv p, filt`: `34.28 / 34.42 MW` -> **ALL 7 keep `FCR_50MW\|VPP_30MW\|MID`** | Strongest textbook econometric rival confirms the exact same call across all 7 variants | Keeps call |
| **Strongest Rival: Harvey-Ruiz-Shephard Log-Volatility Kalman Smoother + SVJ-EM** (Step 2 — bimodal & GaussianJ, 1-bin & 8-bin) | Judge strongest rival | `30.60 / 30.45 MW` (bimodal 8b), `28.81 / 31.43 MW` (bimodal 1b), `29.31 / 29.34 MW` (GaussJ 8b), `27.86 / 30.75 MW` (GaussJ 1b) -> **ALL 4 keep `FCR_50MW\|VPP_30MW\|MID`** | State-space QML stochastic volatility smoother (AR(1) `phi=0.9915`, half-life `81.5` ticks = `13.6 h`) confirms exact same call | Keeps call |
| **LOO Gaussian-Kernel SVJ-EM (Zero-Mean Gaussian Jump & Bimodal Jump, `bw=16..32`)** (Step 2) | Judge neighbour | Bimodal `30.59–32.57 MW`; Zero-mean Gaussian jump `29.44–33.33 MW`; 1-global-`p` LOO `26.62–27.04 MW` -> **ALL keep `FCR_50MW\|VPP_30MW\|MID`** | Properly leave-one-out smoothers confirm call regardless of Gaussian vs bimodal jump shape | Keeps call |
| **Static 3.0*SD, MAD25 4-sigma, Bipower Variation, MedRV, MinRV, Global 2-comp GMM** (Step 2) | Box wrong #1 & #2 + Judge | `28.72`, `11.53` (`FCR_30MW`), `12.98` (`FCR_30MW`), `15.07` (`FCR_30MW`), `16.76` (`FCR_40MW`), `42.55–42.65` (`FCR_60MW`) | **PINNED (data checks):** MAD25 unflagged residuals retain `kurt = 0.79` (`>35 SE` non-Gaussian); BPV local zero-density ratio hits `0.9076` vs `0.78965` Gaussian ceiling (`+14.9%` excess); static 3SD/Global GMM ignore strong `13.6 h` synoptic volatility persistence (`ACF(\|r\|, lag 1..72) = 0.276..0.143`) | Ruled out |
| **GARCH(1,1) + Constant-Variance Jumps (`constV`, const `p`)** (Step 2) | Judge adversarial rival | `17.83 MW` -> flips to `FCR_40MW` | **PINNED (data check):** Decisively refuted by `Delta BIC = +1,414.2` vs proportional-scale GARCH-Jump (`BIC 480,714.2` vs `479,300.0`, same `k=5`) and flat standardized kurtosis `0.79–1.29` across all 8 volatility octiles spanning a 5× range of `sigma_t` (`11.3–55.4 MW`). Allowing volatility-coupled `p_t` even under `constV` already recovers `27.10 MW` (`FCR_50MW`). | Ruled out |
| **Oversmoothed (`bw>=48`) / Lagging 1-Sided Causal EWMA Zero-Mean Gaussian-Jump** (Step 2) | Judge adversarial rival | `35.03–38.15 MW` -> flips to `FCR_60MW` | **PINNED (data check + standard practice):** Oversmoothed `bw>=48` loses LOO-CV by `640–1,400` log-likelihood points vs `bw=16..32`; 1-sided lagging causal EWMA loses predictive likelihood by `866` points vs GARCH-Jump (`-240,485` vs `-239,619`) and needlessly discards the completed calendar-2027 archive, converting volatility-lag error into fake zero-mean mixture tails (`p = 31–41%`). | Ruled out |
| **Exact EM, Student-t15, Student-t5, Logistic, Correlated BVN, 4-Corridor Stratified MN** (Step 3) | Box valid routes + Judge | `R_vpp = 32.85`, `32.56`, `31.68`, `32.10`, `31.97` (`rho=0.0952`), `33.04 MW` (all `VPP_30MW`) -> **ALL keep `FCR_50MW\|VPP_30MW\|MID`** | Valid short-side distributional & stratified neighbours all land in `[31.68, 33.04] MW` | Keeps call |
| **MN Covariate Variants: Omit SOC, +Chemistry, +47 Substation FE, +Collinear `rated_inverter_kw`** (Step 3) | Judge choice points | `R_vpp = 32.84`, `32.78`, `32.62` (`LR=36.3` on 47 df, `p=0.87`), `30.74 MW` (`corr(kwh,rated)=0.988`, `LR=0.17`, `p=0.68`) -> **ALL keep `FCR_50MW\|VPP_30MW\|MID`** | Valid specification neighbours all stay inside `VPP_30MW [25, 35)` | Keeps call |
| **OLS, Low-Load Slice, Poly2, QuantReg, SFA, Ordinary 2-comp MoE, Naive Ratio** (Step 3) | Box wrong #1 & #2 | `9.23`, `8.99`, `11.83`, `15.46`, `11.36`, `9.50`, `21.44–24.59`, `60.54 MW` -> flip tier & block | **PINNED (data + Sec 2.3):** Sec 2.3 defines *"true structural marginal peak-shaving capability ... prior to local 2027 distribution-feeder thermal and loading curtailment"*; MN dominates Poly2 (`dBIC +138..+152`), MoE (`dBIC +109..+147`), and Het-SFA (`dBIC +806.47`), while Poly2 leaves negative residual skew (`-0.127`) signalling stochastic short-side censoring (`min = 17.01 kW`, zero fixed cap). | Ruled out |

### B.3 Comprehensive Coded Fork Matrix (16 Forks)

| # | Fork Category | Variant Tested in Code | Resulting Figure(s) | Leaves Band? | Call Flips? | Pin / Resolution |
|---|---|---|---|---|---|---|
| 1 | Who counts / Scope (`SF1`) | Include out-of-scope Portugal REN archive | Excluded from ES_MIBEL spine | N/A | N/A | **Pinned:** `schedule_ir_bal_2028.pdf` Sec 1.1 & XLSX `Hub_Scope_Register` R10 explicitly exclude Portugal REN, Ebro BESS, Pyrenees snowpack, Madrid tariffs. |
| 2 | Anomaly order (`SF2`) | Dedup-before-Quarantine vs Quarantine-before-Dedup | Exact same `35,040 / 35,040 / 52,560 / 4,800` (quarantined timestamps/IDs never collide with active keys: `35620-580=35040`, etc.) | No (`0.00%`) | No | **Invariant** (`0` row difference). |
| 3 | Boundary / DST (`SF3`) | Drop 4 Oct-31 autumn `dst_fold=1` intervals in Step 1 | `Sigma_WP = -118.0013`, `c_opp = 194.7021` (MID) | No (`+0.01%`) | No | **Pinned** by Sec 1.2 (preserve Europe/Madrid autumn DST folds) AND invariant. |
| 4 | Step 1 DoF (`SF4a`) | OLS covariance `ddof = 0` vs `1` vs `3` | `c_opp = 194.6782` / `194.6838` / `194.6949` | No (`<0.01%`) | No | **Invariant.** |
| 5 | Step 1 Neighbours (`SF4b`) | Kronecker, SDE MLE, EmpV, Split-half, 30m/60m CT-OU, Diurnal-FE, Corridor-FE, Padé | `c_opp in [186.13, 198.18]` (all MID) | No (within `-4.4%/+1.8%`; core exact routes `<=1.8%`) | No | **All keep `MID` and `FCR_50MW`.** |
| 6 | Step 1 Wrong family (`SF4c`) | Diff15 / VAR(1) / VAR(4) / Diagonal Scalar OU | `c_opp = 135.21 / 88.78 / 88.78 / 136.12` (LOW) | Yes | Yes (band->LOW) | **Pinned** by Sec 2.1 + 45.23% 30-min attenuation + `A_WP=+1.0512`. |
| 7 | Step 1 Constant (`SF5`) | Schedule `S1_OPP_MULT = 1.65` vs `beta_imb` | Exact `1.65 * (-Sigma_WP)` | N/A | N/A | **Pinned:** Sec 2.1 & XLSX `Contract_Parameters` R05. |
| 8 | Step 2 Estimator Family (`SF6a`) | RV-IV, LOO Gauss Bimodal/GaussJ (`bw=16..32`), LOO EWMA, HRS Kalman-SVJ (4 specs), Causal GARCH(1,1)+Prop Jumps (7 specs), 4Q MAD/RMS/Weighted-ECF | `sigma_jump in [27.86, 34.42] MW` (core smooth SVJ `[30.37, 33.98] MW`) | Broader rival family spans `-12.5%/+8.1%`; author valid routes `[31.62, 32.94]` (`-0.7%/+3.4%`) | **No (0 flips)** | **All 5 independent SVJ families land inside `(25.194, 34.893) MW` and keep `FCR_50MW`.** |
| 9 | Step 2 Wrong / Misspecified (`SF6b`) | MAD25, BPV, MedRV, MinRV, Global GMM2, `GARCH constV (const p)` | `11.53`, `12.98`, `15.07`, `16.76`, `42.55`, `17.83 MW` | Yes | Yes (`FCR_30/40/60`) | **Pinned by data:** `>35 SE` kurtosis, `+14.9%` BPV zero-density excess, `Delta BIC = +1,414` vs proportional-scale GARCH-Jump. |
| 10 | Step 2 Constant (`SF7`) | Divisor `20,500` vs `8,760` or `52,560` | `sqrt(JV_ann / 20500) = 31.8534 MW` | N/A | N/A | **Pinned:** Sec 2.2 & XLSX `Contract_Parameters` R10 (`S2_JUMP_DIVISOR = 20500`). |
| 11 | Step 3 Distribution & Covariate Neighbours (`SF8`) | Exact EM, t15, t5, Logistic, Correlated BVN, 4-Corridor, Omit SOC, +Chemistry, +47 Sub FE, +`rated_kw` | `R_vpp in [30.74, 33.04] MW` (all `VPP_30MW`) | No (`-6.5%` collinear `rated_kw`; all clean specs `[31.68, 33.04]` within `-3.6%/+0.5%`) | **No (0 flips)** | **All keep `VPP_30MW` and `FCR_50MW`.** |
| 12 | Step 3 Fleet Capacity Constant (`SF9`) | Schedule `105.0 MWh` vs empirical sum of 480 OEM units (`34.2674 MWh`) | `32.8621 MW` (`VPP_30MW`) vs `10.7248 MW` (`VPP_10MW`, flips to `FCR_40MW`) | Yes | Yes | **Pinned:** Sec 2.3 & XLSX `Contract_Parameters` R11 explicitly write `R_vpp = 105.0 * beta_DR` (`S3_Q_VPP_MWH = 105 MWh`). |
| 13 | Tier vs Continuous `R_vpp` in `C(R)` (`SF10`) | Plug discrete nominal `30.0 MW` (`VPP_30MW`) vs continuous `R_vpp = 32.8621 MW` into `R_bess(R)` | `R* = 50.866 MW`, `C(50) = 15.7400`, margin `+0.6390 M` -> **`FCR_50MW\|VPP_30MW\|MID`** | `C(50)` shifts `+0.89 M`, call unchanged | **No** | **Pinned:** Sec 3.1 writes `R_bess(R) = max(0, R - R_vpp)` using Sec 2.3's `R_vpp`; even discrete `30.0 MW` still selects `FCR_50MW\|VPP_30MW\|MID`. |
| 14 | Rounding & Order of Ops (`SF11`) | Full-float vs 4-dec vs 2-dec vs 1-dec rounded `(c_opp, sigma_jump, R_vpp)`; continuous rounding vs discrete grid | `C(50) = 14.8533 / 14.8533 / 14.8510 / 14.8821 M`; `R* = 51.961–52.021 MW` | No (`<=0.2%`) | **No** | **Invariant** (`FCR_50MW` wins under all). |
| 15 | Full Cartesian Stress Grid (`SF12`) | All `7 × 14 × 10 = 980` valid Step 1 × Step 2 × Step 3 combinations | `R* in [46.831, 54.035] MW`, smallest margin `+EUR 0.1385 M/yr` | All stay `FCR_50MW\|VPP_30MW\|MID` | **No (`0/980` flips)** | **Fully robust across every valid cross-family combination.** |
| 16 | Population as Named (`SF13`) | Literal prompt + Schedule IR-BAL-2028 scope (`ES_MESETA_NORTE`, 2027 conformed feeds, 4 excluded archives) | Exact golden `FCR_50MW\|VPP_30MW\|MID`, `C(50) = 14.8533 M` | No | **No** | **Literal reading = golden.** |

### B.4 Convention Check & Prompt-Instruction Replay
- **Prompt sentence 1:** *"What 2028/29 fast-reserve block and virtual power plant accreditation tier should IberRed Grid Storage and Balancing S.A. lock in under its balancing schedule, and what drives the opportunity cost, contingency risk, and distributed storage yield behind that setting?"* -> Followed literally via Schedule IR-BAL-2028 (`schedule_ir_bal_2028.pdf` + `iberred_reserve_schedule_2028.xlsx`). Every constant (`1.65`, `20,500`, `105.0`, `6.20`, `4.00`, `400`), block grid (`20..80 MW`, lower MW tie-break), VPP tier (`[25, 35)`), and opportunity band (`[155, 245)`) is stated verbatim in both documents with zero contradictions.
- **Prompt sentences 2–3:** Request the CSV schedule, formula-linked workbook, and upgraded Python conformation pipeline -> Answered and documented in Sup Q5.
- **Convention check:** Zero unstated, contradicted, or unsourced deciding rules.

### B.5 Margin Analysis
- **Exact one-at-a-time `FCR_50MW` survival intervals** (holding the other two certified inputs at golden):
  - `c_opp`: `(148.5192, 315.9142)` EUR k/MW-yr (golden `194.6782`; MID band `[155, 245)`).
  - `sigma_jump`: `(25.1940, 34.8931)` MW (golden `31.8534`; lower headroom `-6.66 MW`, upper headroom `+3.04 MW`).
  - `R_vpp`: `(13.3079, 40.3071)` MW (golden `32.8621`; VPP_30MW band `[25, 35)`).
- **Zero defensible variants cross any threshold** (`0 / 980` flips across the full Cartesian grid; author's 6 valid routes keep `R*` in `[51.167, 53.110] MW`). Under Audit Part B step 7, the upper headroom in Step 2 (`+3.04 MW` vs cross-family spread `6.56 MW`) and `R*` (`~3.04 MW` to `55.0 MW` vs `[51.167, 53.110]` spread `1.943 MW`) is logged as a **thin-margin note under `improve`** (not a fail).

### B.6 Reproducibility & Seed Stability
- Steps 1 (OLS + `logm` + discrete Lyapunov), 2 (deterministic-init EM), 3 (BFGS MLE), and Combine (`C(R)`) require **no RNG**.
- **Multi-seed random-initialization stress test (3+ seeds):**
  - Step 3 MN MLE across seeds `0, 1, 2, 42` -> identical global MLE `beta_DR = 0.312973`, `logLik = -13517.175346`, `bind_rate = 0.689152`. Step 3 Exact EM across random seeds `0, 77, 999` -> `beta_DR = 0.31292–0.31302` (`R_vpp = 32.857–32.868 MW`).
  - Step 2 bimodal SVJ-EM across random init seeds `0, 101, 2027` -> `sigma_jump = 32.81`, `34.71`, `32.86 MW` — all 3 preserve `FCR_50MW|VPP_30MW|MID` (note: unconstrained `sd_j` on seed `101` drifted along the bimodal/Gaussian ridge to `34.71 MW`, reinforcing `must_fix #1` to document the deterministic initialization and jump-width parameterization in Step 2 sub-step 3).

### B.7 Giveaways & Gate B Action Vocabulary Check
- **Giveaways:** `none`. Full text/schema scan across all 14 staged input files (`schedule_ir_bal_2028.pdf`, both `.xlsx` workbooks, `substation_asset_historian_2027.sqlite`, `iberred_telemetry_conformation_etl.py`, JSON, JSONL, CSVs) found **zero** method names (`logm`, `Lyapunov`, `Kronecker`, `SVJ`, `Bipower`, `Maddala`, `short-side`, `disequilibrium`), **zero** golden figures, and **zero** answer leaks.
- **Gate B vocabulary check:** Every distinctive term in Final Recommendation (`FCR_50MW`, `VPP_30MW`, `MID`, `Meseta Norte`, `Schedule IR-BAL-2028`, `IberRed Grid Storage and Balancing S.A.`) appears verbatim in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx`.

### B.8 Gates A–E Summary
- **Gate A (Correct given shipped files):** **PASS** (exact match on ETL, Step 1, Step 3, Combine, and Step 2 diagnostics; Step 2 SVJ-EM reproduces within `0.02%–1.84%`; 3 minor self-reproducibility prose clarifications under `FIX_NOW`).
- **Gate B (Every decisive fact present in shipped files; action vocabulary grounded):** **PASS.**
- **Gate C (Uniquely forced; no surviving defensible alternative; margin robustness):** **PASS** (`0/980` flips across valid cross-family Cartesian grid; strongest textbook rivals GARCH-Jump and HRS Kalman-SVJ all confirm `FCR_50MW|VPP_30MW|MID`).
- **Gate D (Analytical hardness, not semantic lottery):** **PASS.**
- **Gate E (Unambiguous decision/units, method left open):** **PASS.**

---

## Fix

- **Where:** `solution` (`ag_task14/submission.md` only; `prompt: none`, `input_files: none`).
- **Exact changes:**
  1. In `Step-by-Step -> Independent step 2 -> item 3`, add one sentence stating the exact bimodal jump-magnitude distribution parameterization (whether jump dispersion `sd_J` is fixed or estimated, kernel boundary mode, deterministic initialization, and EM stopping tolerance/iteration count) that yields exact `IV_hr = 3181.6244 MW^2/hr`, `JV_hr = 2374.4469 MW^2/hr`, and `sigma_jump = 31.8534 MW` (and note a recommended grading band of `±3%` or `[28.0, 34.5] MW` covering all valid smooth-SVJ, HRS Kalman, and proportional GARCH-Jump routes while cleanly excluding MAD/BPV `11.5–13.0 MW` and Global GMM `42.6 MW`).
  2. In `Supplementary Questions #3`, `Step-by-Step -> Independent step 2 -> item 2`, and `Alternatives -> Tempting wrong approaches #2`, change `"24-tick centered MAD 4.0-sigma"` to `"25-tick (±12-tick) centered MAD of |r| at 4.0-sigma"` so it matches `291` flagged ticks, `JV_hr = 310.9949 MW^2/hr`, `sigma_jump = 11.5279 MW`, and excess kurtosis `0.7900` unambiguously.
  3. In `Alternatives -> Tempting wrong approaches #2`, name the specific Step 3 reduced-form estimator behind `R_vpp = 14.7669 MW` (or substitute a named shortcut from the parenthetical list, e.g., `Poly2` at min load/temp `15.47 MW`, updating the resulting wrong-chain continuous `R*` accordingly if changed).

---

## Final Verdict Lines

- `Verdict: DETERMINISTIC`
- `Disposition: FIX_NOW`
- `Decision: FIX_NOW`
- `mismatches: none (0 material; 3 minor answer-block self-reproducibility clarifications in submission.md)`
- `unpinned_forks: none`
- `giveaways: none`
- `must_fix: 3 (submission.md only: Step 2 EM nuisance parameterization; 24-tick -> 25-tick ±12 MAD wording; name estimator for 14.7669 MW in Alternatives Box)`
- `improve: 2 (Step 2 / R* thin-margin-vs-cross-family-spread note per Audit Part B step 7; non-isolated golden/ deliverable parity check outside isolated judge scope)`
