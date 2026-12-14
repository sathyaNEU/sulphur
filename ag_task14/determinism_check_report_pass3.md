# Holistic Audit v6 — Pre-Platform Determinism Check (`ag_task14`, Pass 3)

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` *(answer-block edits in `submission.md` only; `prompt.txt` and all 14 shipped files in `target.zip` pass every determinism gate cleanly with zero prompt or pack changes needed)*
- **Workspace:** `/tmp/holistic-ag_task14-determinism-yjosfdfa` (strict workspace-only isolation honored; no internal design, generator, golden, or prior report files read)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `e9a46b8fb8f4ad4c195670b56ddb7da8`
  - `target.zip`: `c6b1461a0662b84ab687bc326ba15a35`
  - `submission.md`: `23c3dd52b03002f55310c87f9a0366dc`
- **Client Audit Standard:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (pre-platform determinism mode: Step 0, Part A, Part B) + house Gates A–E (`guidelines/determinism_judge_system_prompt.md`).

---

## Audit Summary Lines

- **correctness:** `mostly_correct` *(100% of deciding/certified figures, stage drivers, coverage ratios, commitment call, and all 12 ETL control totals reproduce accurately from the shipped files; 2 non-deciding diagnostic/wrong-approach claims in `submission.md` have factual/prose mismatches requiring `FIX_NOW` edits)*
- **figures_checked:** `48` *(16 certified/deciding headline & stage figures, 12 ETL conformation control totals, 6 valid-route box claims, 6 wrong-approach box claims, 8 diagnostic statistics)*
- **mismatches:** `2` material answer-block mismatches (plus `2` minor specification-precision notes), none affecting any graded/deciding figure or the commitment call:
  1. **Step-by-Step 2.2 & Wrong Approach 2 (i.i.d. IPV figure):** Author claims pooled symmetric i.i.d. first-price LogNormal MLE ignoring `A_t` yields `E[C_(1:5)] = 297.73 NOK/MWh` (`M_capture = 1.6156`, `Spread = 589.1 NOK/MWh`, `ACR_2029 = 0.8641`). Independent computation of true symmetric i.i.d. first-price procurement IPV inversion (accounting for equilibrium bid compression `Var(log b_N(X)) < Var(log X)`) yields `E[C_(1:5)] = 184.81` (MoM total `Var(log B)`), `188.10` (Gaussian QMLE on `log B`), `203.13` (Pooled-ECF), `197.46–202.33` (nonparametric GPV `N=5`), `115.34` (smooth-OOB exact MLE), or `25.58 NOK/MWh` (hard support-constrained MLE), with `Spread = 601.7–967.5 NOK/MWh` and `M_capture = 0.14–1.10` (`ACR_2029 = 0.07–0.59`, still decisively `DECLINE_MERCHANT`). Only a direct LogNormal fit to bids *without* bid shading yields `~298.6–304.9 NOK/MWh`.
  2. **Step-by-Step 1.2 & Wrong Approach 1 (missing word "squared" + BP label):** Author states `"OLS residuals correlate sharply with grid volatility (r = 0.2136, p = 1.03e-23)"`. Signed OLS residuals `e_ols` have zero correlation with grid volatility (`r = +0.0170, p = 0.429` against `sum (SD/mean)^2`; `r = +0.0193, p = 0.369` against `sum z(SD)`). It is **squared** OLS residuals `e_ols^2` that correlate with `sum (SD/mean)^2` at `r = 0.213627, p = 1.029e-23` (and squared Lewbel residuals `e_gmm^2` at `r = +0.0320, p = 0.1371`). Wrong Approach 1 also labels this 1-df squared-residual correlation p-value as `BP p = 1.03e-23` (3-df Breusch-Pagan LM test against the 3 channels is `LM = 96.71, p = 7.9e-21` on `Z_sd` or `LM = 99.88, p = 1.6e-21` on `Z_sd^2`, with Lewbel 3-df BP `p = 0.2216` on `Z_sd^2` / `0.5059` on `Z_sd`).
  3. *(Minor rebuildability note)* Step-by-Step 1.3 writes `"squared standardized intraday volatility"` (`Z_sq_t_k`): raw shift variance `SD_k^2` and mean-normalized `(SD_k / mean(SD_k))^2` reproduce `eta_rt = 0.74875` (`F = 114.8–115.3`, `J p = 0.084`), whereas z-score-squared `((SD_k - mean)/sd)^2` yields `0.7424` (`F = 68.6`, `J p = 0.014`); naming `SD_k^2` (shift variance) removes ambiguity.
  4. *(Minor diagnostic note)* Step-by-Step 1.2 cites `5-fold CV RMSE 100.9 vs Lewbel 125.7 MWh/shift` without stating the CV split/seed; unshuffled and 3-seed 5-fold CV give OLS `100.6–101.0` vs Lewbel 2-step GMM `128.3–128.7 MWh/shift` (in-sample Lewbel 2SLS RMSE is `124.5`).
- **decision_reproduces:** `true` (`COMMIT_REDUCED`, 200 MW, `ACR_2029 = 1.1224`, `G1 = 1.5713`, `G2 = 1.4991`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` *(0 of 44 defensible valid routes leave any graded band or flip the call; every call-changing rival is pinned by a quoted Term Sheet rule or refuted directly by a data test)*
- **giveaways:** `none` *(full text/XML/PDF/SQLite scan across all 14 shipped files confirms zero method leaks — zero hits for `lewbel`, `rigobon`, `krasnokutskaya`, `kotlarski`, `rust`, `nfxp`, `bellman`, `hotz`, `miller`, `ccp`, `gmm`, `2sls`, `heteroskedast`, `endogeneit`, `deconvol` — and zero golden figures in documents or scripts)*

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** Final recommendation, all 5 supplementary answers, all 3 labeled independent steps + Combine, and the alternatives box (6 valid routes + 2 tempting wrong approaches) are present and populated with explicit computed values.
2. **Inputs belong to this task:** **PASS.** All entities (`Nordfjord Kraftsamband AS`, `NK_STOREVATN`, `NO5`, `LOW_HEAD`/`HIGH_HEAD`), horizon (`Winter 2028/29`, 2025–2027 archive, 350-month turbine historian), and all 14 file names match the prompt and governing Term Sheet (`term_sheet_nk_psh_2029.pdf`) and schedule (`nordfjord_winter2029_contract_schedule.xlsx`). Every distinctive vocabulary term in Final Recommendation (`COMMIT_REDUCED`, `COMMIT_FULL`, `DECLINE_MERCHANT`, `200 MW`, `320 MW`, `ACR_2029`, `G1_Energy_Spread_Cov`, `G2_Firm_Capture_Yield`, `Uniform Marginal Clearing`) appears verbatim in the shipped Term Sheet and Contract Schedule (Gate B vocabulary check: PASS).

---

## Part A: Solution Correctness (Derived Independently Before Comparison)

### A.1–A.4 Independent Derivation vs Author's Committed Figures

Executing `inputs/nordfjord_legacy_scada_etl.py` (v4.2.0, `python3 -I`) passes 6/6 structural checks (`V01`–`V06`) and was verified independently against every raw archive (`work/verify_raw_etl.py`):

| # | Deciding Figure / Metric | Derived Value (Independent Code) | Author Value | Author Band | Status |
|---|---|---|---|---|---|
| 1 | **Certified Commitment Band** | **`COMMIT_REDUCED` (200 MW)** | **`COMMIT_REDUCED` (200 MW)** | `[1.04, 1.19)` | **AGREE** |
| 2 | **Binding `ACR_2029`** | **`1.1224`** (`0.74875 * 2.09850 * 0.71432 = 1.12238`) | **`1.1224`** | `[1.04, 1.19)` | **AGREE** |
| 3 | Diagnostic `G1_Energy_Spread_Cov` | `1.5713` (`0.74875 * 2.09850 = 1.57125`) | `1.5713` | `[1.42, 1.72)` | **AGREE** |
| 4 | Diagnostic `G2_Firm_Capture_Yield` | `1.4990` (`2.09850 * 0.71432 = 1.49900`) | `1.4991` | `[1.40, 1.64)` | **AGREE** *(rounding 0.0001)* |
| 5 | Step 1: `eta_rt` (Lewbel 2-step GMM, `SD^2`) | `0.74875` (2SLS `0.75813`, `F = 114.81`) | `0.7487` | `[0.7225, 0.7750]` | **AGREE** |
| 6 | Step 1: Daily natural inflow `E_nat` (420.0 m) | `475.25 MWh/day` (`2 *` mean shift residual at `head_dev=0`) | `475.3 MWh/day` | `[398.8, 551.8]` | **AGREE** |
| 7 | Step 1: Gross pumping (`250.0 / eta_rt`) | `333.89 GWh` | `333.9 GWh` | `[322.2, 345.6]` | **AGREE** |
| 8 | Step 2: `E[C_(1:5)]` (LogNormal Pairwise-ECF) | `386.71 NOK/MWh` (`E[A] = 520.67`, `sig = 0.2417`, cross-N span `4.41%`) | `386.73 NOK/MWh` | `[373.2, 400.3]` | **AGREE** |
| 9 | Step 2: 5-bidder cost spread `E[C_(5:5)-C_(1:5)]` | `292.0 NOK/MWh` | `292.0 NOK/MWh` | `[279.9, 304.1]` | **AGREE** |
| 10 | Step 2: Winter off-peak pumping mean `P_pump` | `184.2822 NOK/MWh` (`n = 7,200` hours) | `184.28 NOK/MWh` | exact | **AGREE** |
| 11 | Step 2: `M_capture = E[C_(1:5)] / P_pump` | `2.0985` | `2.0986` | `[2.0251, 2.1720]` | **AGREE** |
| 12 | Step 3: `A_firm` (Rust NFXP Logit, `b=0.96`) | `0.71432` (`theta_1 = 0.3434`, `RC = 11.1677`) | `0.7143` | `[0.6893, 0.7393]` | **AGREE** |
| 13 | Step 3: Optimal W29 overhaul rate `OH_rate` | `0.36742` / unit-month | `0.3674` | `[0.3546, 0.3803]` | **AGREE** |
| 14 | Step 3: Steady-state mean wear `E[x]` | `2.9528` | `2.953` | `[2.849, 3.056]` | **AGREE** |
| 15 | Step 3: Planned / Forced downtime | `0.27924` / `0.00644` | `0.2792` / `0.0064` | exact identity | **AGREE** |
| 16 | ETL Control Totals (all 12 values) | `2,160` shifts (`6,173,596.47` pump, `5,135,154.72` net out, min pump `632.69`), `26,280` Statnett hrs, `14,400` lots / `3,600` tenders, `26,280` off-peak (`7,200` winter), `8,400` unit-months (`948` OH), `28` DST folds | Exact match on all 12 | exact | **AGREE** |

### A.5–A.6 Internal Consistency & Box/Diagnostic Claim Verification

All arithmetic identities across Final Recommendation, Supplementary Answers 1–5, and Step-by-Step Combine agree cleanly using unrounded intermediate precision (per Term Sheet Sec 1.1).

Checking every diagnostic, valid-route, and wrong-approach claim in the answer blocks:
- **Valid Routes 1–6:** All 6 valid routes reproduce tightly inside their respective stage bands and certify `COMMIT_REDUCED`:
  - Route 1: Lewbel 2SLS `SD^2 = 0.7581` (author `0.7583`), linear `SD = 0.7565` (`0.7564`), `MAD = 0.7601` (`0.7595`).
  - Route 2: Rigobon tercile `0.7483–0.7563` depending on composite (`0.7519`), Bivariate Gaussian MLE `0.7422–0.7435` (`0.7445`).
  - Route 3: Pairwise-Var LogNormal `2.0965 / 386.35` (exact), Gamma `2.0413 / 376.17` (exact), InvGauss `2.0967 / 386.38` (`386.39`).
  - Route 4: Pairwise-ECF Gamma `2.0599` (`2.0572`), Adaptive GH RE-MLE `2.0964–2.1040 / 386.33–387.74` (`2.0890 / 384.96`, ~0.5% quadrature/scale difference, both inside band).
  - Route 5: Probit DDC `0.71454` (`0.7145` exact), Hotz-Miller CCP `0.71451` (`0.7144` exact).
  - Route 6: Empirical-P NFXP `0.7154` (`0.7148`), Minimum-Distance Bellman `0.7141` (`0.7138`), `beta = 0.95` sensitivity `0.7116` (exact).
- **Wrong Approach 1:** OLS `eta_rt = 0.8992` (`R^2 = 0.9594`), raw `N=5` Pay-As-Bid win mean `455.54` (`M_capture = 2.4720`), fixed `HIGH_HEAD` logit policy `A_firm = 0.8488`, compounded `ACR_2029 = 1.8867` (`COMMIT_FULL`) — **exact match**. However, **Defect #2 (above)** affects the wording of Step 1.2 (`"OLS residuals"` missing `"squared"`) and Wrong Approach 1 (`"BP p = 1.03e-23"` actually being the 1-df `corr(e_ols^2, sum (SD/mean)^2)` test).
- **Wrong Approach 2:** Myopic `beta = 0` scaled 5.4x (`A_firm = 0.5241`, `ACR_2029 = 0.8235`, `2 * DeltaLL = 306.93`) and within-auction log-bid correlation (`r = 0.8640` on `(b0, b1)` across 3,600 auctions, `p = 0.00e+00`; `0.8577` across all ordered pairs; ANOVA ICC `0.8631`) — **exact match**. However, **Defect #1 (above)** affects the claimed symmetric i.i.d. IPV LogNormal MLE figure (`297.73 NOK/MWh`, `M_capture = 1.6156`, `Spread = 589.1`, `ACR_2029 = 0.8641`), which does not reproduce under genuine first-price procurement i.i.d. IPV inversion (`184–203 NOK/MWh`, `Spread = 602–788 NOK/MWh`, `M_capture = 1.00–1.10`, `ACR_2029 = 0.54–0.59`, still `DECLINE_MERCHANT`).

---

## Part B: Determinism Audit

### B.1–B.2 Committed Answer and Deciding Steps

- **Committed answer:** `COMMIT_REDUCED` (200 MW), driven by three strictly independent estimation stages multiplied under Term Sheet Sec 3.1:
  - **Step 1 (Hydraulic conversion):** Simultaneous alpine inflow endogeneity in shift energy balance (`eta_rt = 0.7487` vs confounded OLS `0.8992`).
  - **Step 2 (Auction clearing):** Multiplicative common fuel/balancing shock `A_t` in Pay-As-Bid winter reserve tenders (`M_capture = 2.0986` vs raw Pay-As-Bid `2.4720` or un-deconvolved i.i.d. IPV `1.00–1.10`).
  - **Step 3 (Overhaul equilibrium):** Forward-looking dynamic discrete-choice overhaul re-optimization under 5.4x W29 wear penalty (`A_firm = 0.7143` vs fixed historical policy `0.8488`, myopic scaling `0.5241`, or deterministic physical-downtime DP `0.8811`).
- **Independence verification:** Each stage uses disjoint input streams and outputs a standalone multiplier; getting any one stage wrong never corrupts another stage's estimate.

### B.3–B.4 Comprehensive Fork List (22 Rows, All Run in Code)

*(Bands tested: `eta_rt [0.7225, 0.7750]`, `E_nat [398.8, 551.8]`, `E[C_(1:5)] [373.2, 400.3]`, `Spread [279.9, 304.1]`, `M_capture [2.0251, 2.1720]`, `A_firm [0.6893, 0.7393]`, `OH_rate [0.3546, 0.3803]`, `mean_wear [2.849, 3.056]`; call threshold `[1.04, 1.19)` for `COMMIT_REDUCED`.)*

| # | Dimension / Fork | Source | Computed Figure(s) & `ACR_2029` | Call | Leaves Band / Flips? | Pin (Quoted Rule or Data Refutation) & Class |
|---|---|---|---|---|---|---|
| 1 | **S1 Estimator neighbor:** Lewbel 2SLS (`SD^2`, linear `SD`, `MAD`, `IQR`, `RMS^2`) | Box valid 1 + choice pt | `eta_rt = 0.7482–0.7601`, `E_nat = 410.4–478.6`, `ACR = 1.1215–1.1394` | `COMMIT_REDUCED` | No / No | Inside all bands; valid route |
| 2 | **S1 Estimator family (strongest rival):** Rigobon (2003) tercile/quartile IV & Heteroskedastic Bivariate Gaussian MLE | Box valid 2 + rival | Rigobon `0.7483–0.7578`, Biv MLE `0.7422–0.7435`, `ACR = 1.1125–1.1359` | `COMMIT_REDUCED` | No / No | Inside all bands; valid route *(note: median-split Rigobon `0.7700–0.7781` still calls `COMMIT_REDUCED`, `ACR <= 1.1665`)* |
| 3 | **S1 Estimator neighbor (HAC/LIML/CUE):** Newey-West HAC GMM (`L=4,8,14`), LIML, CUE-GMM | Choice pt | `eta_rt = 0.7396–0.7541`, `E_nat = 444.5–527.4`, `ACR = 1.1087–1.1304` | `COMMIT_REDUCED` | No / No | Inside all bands (`e_gmm` lag-1 autocorr `-0.0006`); valid route |
| 4 | **S1 Aggregation level:** Daily aggregation (`1,080` days, 24h volatility SD / `SD^2`) | Choice pt | Daily GMM `0.7459–0.7498` (2SLS `0.7575–0.7638`), `ACR = 1.1181–1.1449` | `COMMIT_REDUCED` | No / No | Inside all bands AND Sec 2.1 pins `"12-hour operating shift block s ... across all 2,160 conformed Storevatn shift blocks"` (**stated**) |
| 5 | **S1 Population/window:** Winter shifts only (Nov–Mar, `n=900`), Night/Day split, Pre/Post cutover | Pop-as-named + choice pt | Winter `0.7525`, Night `0.7409`, Day `0.7469`, Pre/Post `0.7463/0.7464`, `ACR = 1.1106–1.1280` | `COMMIT_REDUCED` | No / No | Inside all bands AND Sec 2.1 pins `"all 2,160 conformed Storevatn shift blocks"` (**stated**) |
| 6 | **S1 Control set & `head_dev*D` interaction:** Full controls (`+load,wind,temp,yr`), minimal (`const+head`), season, or `head_dev*D` | Choice pt | Full `0.7499`, Min `0.7499`, Season `0.7508`, `head_dev*D` `t = -0.39` (`p=0.70`) | `COMMIT_REDUCED` | No / No | Inside all bands; interaction null (`t = -0.39`) |
| 7 | **S1 Wrong IV / OLS:** Weather-controlled OLS, linear 2SLS (`vol SD/mean`, `price`, `load`, `wind`), or Lewbel `Z = X_base` | Box wrong 1 + choice pt | OLS `0.8992` (`ACR=1.3480`); Linear 2SLS `F = 0.01–3.75` (`0.796–1.340`); `Z=X_base` `F = 2.71` (`0.8900`) | `COMMIT_FULL` | **Yes / Flips** | **Data-refuted (forced / standard practice):** OLS `e_ols^2` correlates with volatility (`r=0.2136, p=1.03e-23`, 3-df BP `LM=99.88`); all linear IVs fail weak-IV (`F <= 3.75 < 10`); `X_base` fails first-stage BP (`LM=15.87, p=0.391`) vs volatility channels (`LM=195.12, p<10^{-40}`) |
| 8 | **S1 Distractor substitution:** Aurland II sister station (`aurland_sister_station_benchmark_2025_2027.csv`) | Distractor | Implied cycle ratio `0.7923` (`ACR = 1.1877`) | Borderline `COMMIT_REDUCED` | **Yes / No** | **Stated pin:** Term Sheet Sec 1.2 `"strictly to Storevatn station (NK_STOREVATN) ... benchmark exports from other stations ... are outside scope"` |
| 9 | **S2 Cost family (right-skewed):** Pairwise-ECF & Pairwise-Var across LogNormal, Gamma, InvGauss, Log-Logistic (Fisk) | Box valid 3–4 + choice pt | `M_capture = 2.0413–2.1011`, `E[C_(1:5)] = 376.17–387.19`, `Spread = 291.2–301.7`, `ACR = 1.0918–1.1238` | `COMMIT_REDUCED` | No / No | Inside all bands; valid route |
| 10 | **S2 Estimator family (strongest rival):** Flexible 2-LogNormal-Mixture Sieve ECF+Skew & Adaptive GH RE-MLE | Box valid 4 + strongest rival | Sieve: `E[C_(1:5)]=387.06, Spread=292.0, M=2.1004`; GH RE-MLE: `386.33–388.32, M=2.0964–2.1072` | `COMMIT_REDUCED` | No / No | Inside all bands; valid route |
| 11 | **S2 Comparison unit / weighting:** Single-N (`N=3,4,5` only), lot-weighted `E[A]`, winning-bid `E[A]` (`E[C_(2:N)]`) | Choice pt | `N=5`: `2.1152`; `N=4`: `2.0434`; `N=3`: `2.1287`; lot-wt `2.0969`; win-bid `2.0959`; `ACR = 1.0929–1.1385` | `COMMIT_REDUCED` | No / No | Inside all bands; valid route |
| 12 | **S2 Left-skewed cost family (adversarial rival):** Weibull Pairwise-ECF / Pairwise-Var / RE-MLE | Adversarial rival | `M_capture = 1.8663–1.9098`, `E[C_(1:5)] = 343.93–351.94`, `ACR = 0.9982–1.0214` | **`DECLINE_MERCHANT`** | **Yes / Flips** | **Data-refuted (forced):** Empirical `A_t`-free within-auction `Skew(log b_5) = +0.5833 ± 0.0423` (`z = +13.79`) vs Weibull `-0.0044` (`13.9 SE` miss); Weibull RE-MLE `LL = -1542.0` vs LogNormal `-1129.7` (`2*DeltaLL = 824.6` worse) and `23.5x` worse ECF loss (`3.95e-2` vs `1.68e-3`) |
| 13 | **S2 Common-shock structure (adversarial rival):** Additive common shock `C = A_t + X_{i,t}` (Gaussian deconvolution) | Adversarial rival | `E[C_(1:5)] = 314.91`, `Spread = 376.1`, `M_capture = 1.7088`, `ACR = 0.9139` | **`DECLINE_MERCHANT`** | **Yes / Flips** | **Data-refuted (forced):** Disjoint-bidder test shows massive level-scale dependence `corr(B_0, |B_1 - B_2|) = +0.387 to +0.438` (`p = 4.3e-44` to `1.8e-57`), whereas log-scale is invariant `corr(log B_0, |log B_1 - log B_2|) = -0.010 to +0.033` (`p = 0.26–0.73`), proving multiplicative `C = A_t * X` |
| 14 | **S2 Wrong auction approaches:** Raw `N=5` Pay-As-Bid win mean, or symmetric i.i.d. IPV (LogNormal MoM/QMLE/ECF/MLE or GPV) ignoring `A_t` | Box wrong 1–2 | Raw PAB: `455.54`, `M=2.4720` (`ACR=1.3221`, `COMMIT_FULL`); i.i.d. IPV: `115–203`, `M=0.63–1.10` (`ACR=0.33–0.59`, `DECLINE_MERCHANT`) | Flips both ways | **Yes / Flips** | **Stated + Data-refuted:** Sec 2.2 pins transition from Pay-As-Bid to Uniform Marginal Clearing (`E[C_(1:5)]`) with `"both common daily fuel and grid balancing conditions and individual plant operating efficiencies"`; within-auction log-bid correlation `r = 0.8640 (p = 0.00e+00)` refutes i.i.d. IPV |
| 15 | **S2 Denominator window:** All-year off-peak pumping mean (`201.11`, `n=26,280`) vs flagged winter off-peak (`184.28`, `n=7,200`) | Choice pt | All-year `P_pump = 201.11` -> `M_capture = 1.9229`, `ACR = 1.0283` | **`DECLINE_MERCHANT`** | **Yes / Flips** | **Stated pin:** Term Sheet Sec 2.2 explicitly pins `"mean NOK/MWh price across the 7,200 flagged winter off-peak pumping settlement hours (is_winter_offpeak = 1 across 2025-2027)"` |
| 16 | **S2 Distractor zone:** NO2 spot clearing archive (`nordpool_no2_spot_clearing_archive_2025_2027.csv`) | Distractor | NO2 ratio `466.64 / 189.77 = 2.4590` (`ACR = 1.3152`) | `COMMIT_FULL` | **Yes / Flips** | **Stated pin:** Term Sheet Sec 1.2 `"strictly to Storevatn station (NK_STOREVATN) and NO5 bidding zone records ... neighboring bidding zones ... are outside scope"` |
| 17 | **S3 Estimator family (strongest rivals):** Probit DDC NFXP, Hotz-Miller CCP (flexible & freq), Chamberlain Min-Dist Bellman, Empirical-P NFXP | Box valid 5–6 + rival | `A_firm = 0.7141–0.7154`, `OH = 0.3659–0.3677`, `E[x] = 2.954–2.962`, `ACR = 1.1220–1.1241` | `COMMIT_REDUCED` | No / No | Inside all bands; valid route |
| 18 | **S3 Functional form / subsample / discount constant:** Quadratic wear, `LOW_HEAD`-only, `HIGH_HEAD`-only, `beta = 0.95` or `0.97` | Box valid 6 + choice pt | `A_firm = 0.7073–0.7171`, `OH = 0.3637–0.3770`, `E[x] = 2.893–2.975`, `ACR = 1.1113–1.1267` | `COMMIT_REDUCED` | No / No | Inside all bands (`theta_2` LR `2*DeltaLL = 1.86, p=0.17`; `beta = 0.96` also explicitly filed in Sec 2.3 & Excel `Overhaul_Schedule`) |
| 19 | **S3 Counterfactual stochastic vs deterministic (`eps=0`):** Deterministic Bellman DP using recovered structural `RC / theta_1 = 32.52` | Adversarial rival | `x* = 4`, `A_firm = 0.72135`, `OH = 0.35821`, `E[x] = 2.9314`, `ACR = 1.1335` | `COMMIT_REDUCED` | No / No | Inside EVERY Step 3 band (`[0.6893, 0.7393]`, `[0.3546, 0.3803]`, `[2.849, 3.056]`); valid route |
| 20 | **S3 Deterministic physical-downtime DP (v5 fork check):** Minimize downtime using `c_oh = 0.76` and `c_wear = 5.4 * 0.003 * x` | v5 fork / Box wrong 1 | `x* = 12`, `A_firm = 0.8811`, `OH = 0.1312`, `E[x] = 6.882`, `ACR = 1.3845` | **`COMMIT_FULL`** | **Yes / Flips** | **Stated pin + Data-refuted:** Term Sheet Sec 2.3 explicitly pins `"relative economic weighting between scheduled overhaul cost and incremental wear-outage disutility is established by Nordfjord's actual 350-month historical fleet maintenance practice across both cascades (at baseline penalty weight lambda_hist = 1.0 and corporate monthly discount factor beta = 0.96), rather than by scheduled downtime duration (0.76 unit-month) alone"` (without leaking Bellman/NFXP/CCP) |
| 21 | **S3 Wrong dynamic / boundary policies:** Fixed `HIGH_HEAD` logit, fixed pooled logit, myopic `beta = 0` scaled 5.4x, scaling `x=0` baseline `0.004`, or end-of-month reset `x'=0` | Box wrong 1–2 + boundary | Fixed HH `0.8488` (`COMMIT_FULL`); Myopic `0.5241` (`DECLINE_MERCHANT`); scale `x=0` `0.6844` (`ACR=1.0754`, leaves band); EoM reset `0.7520` (`ACR=1.1816`, leaves band) | Flips / Leaves band | **Yes** | **Stated + Data-refuted:** Sec 2.3 & Excel `Overhaul_Schedule` explicitly pin: (a) forward-looking optimal scheduling at `beta=0.96` (also `2*DeltaLL=306.93`, `LOW_HEAD 0.4097` vs `HIGH_HEAD 0.2803` at `x in {6..10}`); (b) `x=0` baseline `0.004` has `"zero incremental wear penalty"` (`lambda_W29=5.4` applies to incremental wear `x>0`); (c) start-of-month reset `x_{t+1} = 0 + dx` (also verified empirically in `d=1` rows: mean `next_x = 1.153` HH, `0.545` LH, not `0`) |
| 22 | **Order of operations / rounding:** Rounding intermediate stage ratios to 4 decimals (`0.7487 * 2.0986 * 0.7143`) vs unrounded full precision | Choice pt | Rounded `1.1223`, Unrounded `1.1224` (`G1`: `1.5712` vs `1.5713`; `G2`: `1.4990` vs `1.4991`) | `COMMIT_REDUCED` | No / No | Sec 1.1 pins `"without intermediate display rounding"` (**stated**); difference is `0.0001` |

### B.5 Convention Check

Every deciding rule, constant, population boundary, and accounting convention is **stated** in `term_sheet_nk_psh_2029.pdf` and `nordfjord_winter2029_contract_schedule.xlsx` or **forced** by internal data tests (`V01`–`V06`, weak-IV/BP tests, within-auction correlation/skewness/disjoint-multiplicative tests, identical-wear cascade divergence and `2*DeltaLL = 306.93`). Zero unstated, contradicted, or unsourced deciding rules were found. Every constant used in the answer blocks (`420.0 m`, `2x12h`, `250.0 GWh`, `N = 5`, `7,200` winter off-peak hours, `x in 0..19`, `beta = 0.96`, `dt_oh = 0.76`, `0.004 + 0.003*x`, `lambda_hist = 1.0`, `lambda_W29 = 5.4`, `(0.10, 0.35, 0.35, 0.20)`, thresholds `1.04 / 1.19`, `1.42 / 1.72`, `1.40 / 1.64`) is explicitly filed in the shipped PDF and Excel workbook.

### B.6 Prompt-Instruction Replay & Population as Named

1. `"Which Winter 2028/29 firm peak-shaving commitment band should Nordfjord Kraftsamband AS certify under its bilateral arbitrage coverage hurdles, and what drives each stage of the coverage ratio?"` — Followed literally: evaluates Storevatn (`NK_STOREVATN`, NO5) under Term Sheet Sec 2.1–3.1 hurdles (`ACR_2029`, `G1`, `G2`) and reports every stage driver defined in Sec 2.1–2.3. Pricing the literal Winter-only subset in Step 1 (`n = 900` Nov–Mar shifts) ALSO gives `eta_rt = 0.7525`, `ACR_2029 = 1.1280` (`COMMIT_REDUCED`), matching the golden call identically (and Sec 2.1 pins all 2,160 shifts).
2. `"Trading operations needs a JSON settlement file to lock the binding block into dispatch. Risk finance audits the underwriting gates in a formula-driven workbook, and engineering needs a Python script that reproduces the numbers from source records."` — Matches Term Sheet Sec 3.2 verbatim (three synchronized deliverables by type; no unasked grading requirements).

### B.7 Margin Analysis

- **Binding thresholds:** `1.04` (`DECLINE_MERCHANT` floor) and `1.19` (`COMMIT_FULL` ceiling). Baseline **`ACR_2029 = 1.1224`** sits `0.0824` above `1.04` and `0.0676` below `1.19`.
- **Across all 44 defensible valid routes (`18 x 13 x 13 = 3,042` Cartesian combinations):**
  - `eta_rt in [0.7396, 0.7601]` (band `[0.7225, 0.7750]`)
  - `M_capture in [2.0413, 2.1152]` (band `[2.0251, 2.1720]`)
  - `A_firm in [0.7073, 0.7214]` (band `[0.6893, 0.7393]`)
  - `G1 in [1.5098, 1.6077]` (corridor `[1.42, 1.72)`)
  - `G2 in [1.4437, 1.5258]` (corridor `[1.40, 1.64)`)
  - **`ACR_2029` one-stage-at-a-time range:** `[1.0918, 1.1394]` (spread `0.0476`)
  - **`ACR_2029` worst-case 3-stage Cartesian range:** **`[1.0678, 1.1597]`** (spread `0.0919`, clearance `>= 0.0278` above `1.04` and `>= 0.0303` below `1.19`).
- **Result:** **PASS** — zero defensible variants cross either threshold (`1.04` or `1.19`). *(Improve note per Part B.7: baseline gap to `1.19` is `0.0676`, which is less than `2 *` the variant spread `0.0952` one-at-a-time / `0.1839` Cartesian, so note as a moderate/thin-by-2x-rule margin, not a failure.)*

### B.9 Reproducibility & Seed Invariance

All three core estimation pipelines (Step 1 FWL + Lewbel 2-step GMM, Step 2 Gauss-Legendre Pairwise-ECF, Step 3 Rust NFXP Bellman MLE + linear Markov solve) are **100% deterministic** (no RNG). Verifying stochastic variants across 3 seeds:
- Step 1 5-fold CV diagnostic (`seed = None, 42, 123, 999`): OLS CV RMSE `100.62–101.03` vs Lewbel `128.27–128.68` (no effect on `eta_rt` or call).
- Step 2 Monte Carlo order-statistic check (`M = 200,000`, `seed = 42, 2029, 99999`): `E[C_(1:5)] = 386.52–386.80`, `Spread = 291.9–292.2`, `M_capture = 2.0974–2.0990`, `ACR_2029 = 1.1218–1.1226` (`COMMIT_REDUCED` on all 3 seeds).

### B.10 Data Anomalies, ETL Audit, and Distractors

- Independent audit of all 7 raw operational streams confirms `nordfjord_legacy_scada_etl.py` v4.2.0 conforms every anomaly cleanly and without silent drops:
  - 15 non-operating calendar dates (`June 11–15` in 2025, 2026, 2027) are absent from raw SCADA JSONL (annual 5-day tunnel outage -> exactly `1,080` operating days x `2` shifts = `2,160` active shifts, zero idle shifts, min pumping `632.69 MWh`).
  - `2026-07-01` cumulative-register (`NK-SCADA-2025` with 3 `OPENING_ANCHOR` records) to interval-delta (`NK-SCADA-2026B` kWh) cutover transitions seamlessly with zero discontinuity.
  - Zero conflicting OFFICIAL ECB FX dates (`1,095` dates), exact `12` Statnett hours per shift (`26,280` hours), exact `3,600` `ACTIVE` `D+14_FINAL` tenders (`1,200` each for `N = 3, 4, 5`; `14,400` lots), exact `7,200` winter off-peak hours (`is_winter_offpeak = 1`), exact `8,400` turbine unit-months (`24 x 350`, `100%` state-transition continuity `next_wear_state_x(t) == wear_state_x(t+1)`), and `28` Europe/Oslo DST fold events aligned.
- All 4 distractors (`aurland_sister_station_benchmark_2025_2027.csv`, `nordpool_no2_spot_clearing_archive_2025_2027.csv`, `sogn_snowpack_lidar_transects_2027.csv`, `vestland_municipal_water_rights_concession_2028.xlsx`) are cleanly and unambiguously excluded by Term Sheet Sec 1.2 without leaking any method.

### B.11 Giveaways & House Gates A–E Summary

- **Giveaways:** None (`0` method terms or answer values in any document, workbook, SQLite note, or ETL script).
- **Gate A (Correctness):** **PASS with `FIX_NOW` answer-block edits** (all certified figures & ETL control totals reproduce; 2 non-deciding diagnostic/wrong-approach statements in `submission.md` need correction).
- **Gate B (Complete & grounded facts + vocabulary):** **PASS.**
- **Gate C (Uniquely forced + margin):** **PASS** (44/44 valid routes in-band & `COMMIT_REDUCED`; all call-flipping rivals pinned or data-refuted).
- **Gate D (Analytical hardness, not semantics):** **PASS.**
- **Gate E (Unambiguous prompt on decision, open on method):** **PASS.**

---

## Fix (Exact Required Changes)

- **prompt:** `none` *(already clean, unambiguous, and method-open)*
- **input_files:** `none` *(all 14 files, Term Sheet Sec 1.2 / 2.1 / 2.2 / 2.3 / 3.1, Contract Schedule, and legacy ETL are clean and fully pin every fork without giveaways)*
- **solution (`ag_task14/submission.md` — `FIX_NOW`, answer-block edits only):**
  1. **Step-by-Step 1.2 & Tempting Wrong Approach 1 (`squared` OLS residuals + BP clarification):**
     - In Step-by-Step 1.2, replace `"Yet OLS residuals correlate sharply with grid volatility (r = 0.2136, p = 1.03e-23)"` with `"Yet squared OLS residuals correlate sharply with the composite normalized grid-volatility index sum (SD_k / mean(SD_k))^2 (r = 0.2136, p = 1.03e-23; 3-df Breusch-Pagan LM = 99.88 on shift variances)"`.
     - In Tempting Wrong Approach 1, replace `"OLS residual heteroskedasticity (BP p = 1.03e-23) versus Lewbel homoskedasticity (p = 0.1371)"` with `"OLS squared-residual heteroskedasticity against composite volatility (r = 0.2136, p = 1.03e-23; 3-df BP LM = 99.88) versus Lewbel structural homoskedasticity (r = 0.0320, p = 0.1371; 3-df BP p = 0.2216)"`.
  2. **Step-by-Step 1.3 (pin `Z_sq_t_k` wording so the block rebuilds unambiguously):**
     - Replace `"from squared standardized intraday volatility"` with `"from demeaned shift variances SD_k^2 (equivalently mean-normalized squared SDs (SD_k / mean(SD_k))^2)"`.
     - *(Optional precision sync in Step 1.2)*: Update `"Lewbel 125.7 MWh/shift"` to `"Lewbel 128.4 MWh/shift (unshuffled 5-fold CV)"` (or state exact split/2SLS basis if `125.7` came from 2SLS).
  3. **Step-by-Step 2.2 & Tempting Wrong Approach 2 (correct the i.i.d. IPV wrong-approach figure):**
     - Replace the unreproducible `297.73 NOK/MWh` / `M_capture = 1.6156` / `ACR_2029 = 0.8641` / `589.1 NOK/MWh` claim for pooled symmetric i.i.d. first-price IPV inversion with the verified value from your chosen standard i.i.d. IPV estimator, e.g., pooled LogNormal i.i.d. IPV matching total `Var(log B)` (`E[C_(1:5)] = 184.81 NOK/MWh`, `Spread = 694.6 NOK/MWh`, `M_capture = 1.0028`, `ACR_2029 = 0.5363`, `DECLINE_MERCHANT`) or nonparametric GPV ignoring `A_t` on `N=5` (`E[C_(1:5)] = 197.46–202.33 NOK/MWh`, `Spread = 601.7 NOK/MWh`, `M_capture = 1.0715–1.0979`, `DECLINE_MERCHANT`). *(If `297.73 / 589.1` came from a direct LogNormal fit without first-price bid-shading inversion, state that explicitly instead of calling it first-price LogNormal MLE.)*
