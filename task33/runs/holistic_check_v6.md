# Holistic Audit v6 Report: task33 (Holistic Mode, Single-Response on Run 1)

## Audit Scope and Manifest
- **Task:** `task33` (Andean University Radiometry Consortium primary reference recalibration timing)
- **Mode:** `holistic` (single-response mode on `runs/run1.md`; Run 2 omitted per v6 No output rule; `run1_files/` contains 0 saved deliverable files)
- **Workspace:** `/tmp/holistic-task33-holistic-qpgv3ult`
- **Client text:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- **Input MD5s (`manifest.json`):**
  - `prompt.txt`: `cd726f47e78864dcbb7fd74745e5c863`
  - `target.zip`: `d259f6168654c72786ccd5f11b596fbd` (11 input files)
  - `submission.md`: `7ad98207774368a976fe86d3723a517f`
  - `runs/run1.md`: `4a6b189cdc97e7cb07d9bfb9473906b1` (19,454 chars, 0 files attached)

---

## Output Summary

- **verdict:** `failed`
- **score:** `2`
- **failed_checks:** `too easy: Run 1 substantive score 0.60 is at or above 0.50 (misses only Step 3 and the final recommendation while solving Step 1 and Step 2 completely; gate rests on one run, thin evidence; strict-without-files score is 0.10 solely because run1_files/ has 0 saved deliverable files, which will not hold on the platform where Run 1 produced all three deliverables)`

### summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.60 (substantive chat figures; 0.10 strict without files), Run 2 n/a, mean 0.60 (substantive; 0.10 strict), failed (0.50 or above on substantive basis; gate rests on one run, thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: failed

---

## Step 0: Pre-flight
- **Answer present:** Passed. Final recommendation (`2029-Q1` plus headline figures), supplementary answers (all 18 site-level subsystem values and bands), step-by-step solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and alternatives box (6 valid routes, 2 tempting wrong approaches) are all complete and concrete.
- **Inputs belong to this task:** Passed. All six Chilean observatories (`Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench`, `Pampa Salar`, `Taltal Bluff`), 2022-01-01 through 2026-12-31 archive dates (1,825 non-leap days excluding 2024-02-29), 2027-Q4 through 2030-Q2 campaign window, and all 11 filenames verified directly in `inputs/`.

---

## Part A: Solution Correctness (`figures_checked`)

Every deciding figure, supplementary figure, valid route, wrong approach, and Combine total was derived directly from `inputs/` via isolated Python scripts before comparing with `submission.md`. All figures reproduce cleanly within rounding (0.00 to 0.02):

- **Main recommendation:** Derived `2029-Q1 (q = 7)` | Author `2029-Q1 (q = 7)` | **agree**
- **Annualized QA cost at 2029-Q1 (`J(7)`):** Derived `CLP 2,587.40 M/yr` (mob `1,040.00`, bb `732.46`, spec `328.03`, disp `486.90` using `ddof=1`; `2,587.31` with `ddof=0`) | Author `CLP 2,587.38 M/yr` (mob `1,040.00`, bb `732.46`, spec `328.03`, disp `486.89`) | **agree** (0.02 difference from rounding/smoothing epsilon)
- **Runner-up costs (`J(6)` 2028-Q4 / `J(8)` 2029-Q2 / `J(2)` 2027-Q4 / `J(12)` 2030-Q2):** Derived `2,648.37 / 2,629.71 / 6,360.89 / 2,999.87 CLP M/yr` | Author `2,648.34 / 2,629.71 / 6,360.85 / 2,999.93 CLP M/yr` | **agree**
- **Step 1 Huasco Bench primary spectral hours:** Derived `306.18 h/yr` (raw `1,458 h`, duty `1.05`) | Author `306.18 h/yr` | **agree** (exact)
- **Step 1 Taltal Bluff primary spectral hours:** Derived `76.44 h/yr` (raw `394 h`, duty `0.97`) | Author `76.44 h/yr` | **agree** (exact)
- **Step 1 remaining four observatories (AC / CM / ER / PS):** Derived `225.98 / 161.11 / 161.36 / 108.68 h/yr` | Author `225.98 / 161.11 / 161.36 / 108.68 h/yr` | **agree** (exact)
- **Step 1 tier totals (`H_up` / `H_down` / Network):** Derived `854.64 / 185.11 / 1,039.75 h/yr` | Author `854.64 / 185.11 / 1,039.75 h/yr` | **agree** (exact)
- **Step 1 diagnostics (quiet 1.4826*MAD; HB->TB +3h vs -3h corr):** Derived `[0.90, 0.93, 0.85, 0.78, 3.40, 3.34] W/m^2`; `+0.4432 vs +0.2958 (asym +0.1474)` | Author `[0.90, 0.93, 0.85, 0.78, 3.40, 3.34]`; `0.4432 vs 0.2958 (+0.1474)` | **agree** (exact)
- **Step 2 Atacama Crest structural Q90 (78 W, X_amb = 0):** Derived `28.89 W/m^2` (sqrt-smoothed IVQR `eps=0.01`, `b = -0.1881`, `|t_Z| = 0.0474`) | Author `28.89 W/m^2` (`b = -0.1882`, `|t_Z| = 0.0474`) | **agree** (exact)
- **Step 2 Copiapo Mesa structural Q90 (18 W, X_amb = 0):** Derived `39.08 W/m^2` | Author `39.08 W/m^2` | **agree** (exact)
- **Step 2 remaining four observatories (ER / HB / PS / TB):** Derived `28.81 / 30.40 / 29.35 / 39.72 W/m^2` | Author `28.81 / 30.40 / 29.34 / 39.72 W/m^2` | **agree** (0.01 on PS)
- **Step 2 weighted squared drift (`sum w_s Q90_s^2`, `c_bb` cost):** Derived `971.16` (`CLP 1,281.94 M`; `971.09` from rounded Q90s) | Author `971.07` (`CLP 1,281.81 M`) | **agree** (0.01% rounding/smoothing difference)
- **Step 3 Atacama Crest Q6 cavity dispatches (2.55 h):** Derived `56.74` (`bK=0.2302, bL=1.5523, bKL=0.2386, gamma_wL=0.5327, ||m||_2=0.0089`, `ddof=1`) | Author `56.74` (`0.2302, 1.5523, 0.2386, 0.5328, ||m||_2=0.0089`) | **agree** (exact)
- **Step 3 Taltal Bluff Q6 cavity dispatches (0.68 h):** Derived `8.02` | Author `8.02` | **agree** (exact)
- **Step 3 remaining four observatories (CM / ER / HB / PS Q6):** Derived `5.55 / 45.03 / 28.21 / 46.49` | Author `5.55 / 45.03 / 28.21 / 46.49` | **agree** (exact)
- **Step 3 network totals (Q6 / Q7 / Q12):** Derived `190.04 / 259.20 / 502.83` | Author `190.04 / 259.21 / 502.88` | **agree**
- **Author shortcut & alternative claims checked:** Peak-alert (`69.93 / 387.61`, `H_up 284.82`, `H_down 732.83`, flips to `2029-Q2` alone and `2030-Q2` combined at `2,229.12`), earliest-alert (`69.93 / 384.12`, 13 ties), Cond QR (`45.11 / 20.54`, `|t_Z| = 35.03`, flips to `2029-Q2` alone), 2SLS (`36.52 / 26.99`, `F = 2566.0 / 7630.1`, `|t_Z| = 25.33`), Linear CF QR (`16.96 / 25.43`), Panel OLS (`b_L = -0.6336`, `R^2 = 0.5510`, `ac1 = 0.3377`, `1.36 / 49.87`, Net Q6 `93.56`, flips to `2029-Q3`), Poly-3+M (`R^2 = 0.8164`, `ac1 = -0.0041`, `0.00 / 18.19`), Lagged 2SLS (`F = 12981.3 / 8774.3`, `0.35 / 136.40`), Additive ACF (`26.95 / 20.52`, `||m||_2 = 0.2644`, `corr(w^2, L) = 0.3871`), Linear QD GMM (`lag-1+2`: `23.07 / 20.41`, combined with Early+2SLS gives `2029-Q4` at `2,196.83`), and all 6 box valid routes (`LOO med/MAD`, `LOO signed`, `Trimmed-mean/IQR`, `IVQR cubic D_hat`, `Smoothed GMM [Z, Z^2]`, `Z-quintile IVQR`, `Hinge spline + emp conv`, `Deg-4 Ridge + Gaussian`, `2-step GMM lag-2 + emp conv`, `Primary Poly-3 + emp conv`) all reproduced in code.
- **Internal consistency and completeness:** Every asked figure is present and consistent across Final Recommendation, Supplementary Questions, and Step-by-Step. Zero template closeout boilerplate (`F1/F2/F3`, `drop-one lattice`, `Cartesian method grid`, `0/N flips`) found in `submission.md`.

---

## Part B: Determinism

### Committed answer and deciding steps
- **Committed answer:** Schedule recalibration in `2029-Q1 (q = 7)` at `J(7) = CLP 2,587.38 M/yr`, supported by Step 1 (`HB 306.18`, `TB 76.44 h/yr`, `H_up 854.64`, `H_down 185.11`), Step 2 (`AC 28.89`, `CM 39.08 W/m^2`, `sum w Q90^2 = 971.07`), and Step 3 (`AC Q6 56.74`, `TB Q6 8.02`, `Net Q6 190.04`).
- **Deciding steps:** All three subsystems are individually necessary to anchor `2029-Q1` (replacing only Step 1 with peak alerts moves the call to `2029-Q2`, replacing only Step 2 with conditional 0.90 QR moves to `2029-Q2`, and replacing only Step 3 with Panel OLS or Run 1's `base2` proxy regression moves to `2029-Q3`).

### `alternatives_table` (17 computed rows across all 3 steps and choice points)

| # | Alternative | Source | Computed Figure & Call | Pin or Status | Convention Class |
|---|---|---|---|---|---|
| 1 | Step 1: LOO cross-station median + quiet MAD (unsigned) | box valid route | HB 303.24, TB 76.44 (H_up 854.38, H_down 185.11); **2029-Q1** (`J=2587.21`) | Reaches author's answer inside all Step 1 bands | n/a (valid) |
| 2 | Step 1: LOO cross-station median + quiet MAD (polarity-signed) / Run 1 lag-3 propagation | box valid route / run | HB 306.81, TB 76.44, AC 224.75, CM 165.03, ER 161.36, PS 105.24 (H_up 857.95, H_down 181.68); **2029-Q1** (`J=2588.36`) | Reaches author's answer inside all Step 1 bands; Run 1 matches to the exact integer hour across all 6 stations | n/a (valid) |
| 3 | Step 1: Trimmed-mean de-synopting + quiet IQR (`|Z|>=3.2`) | box valid route | HB 299.46, TB 76.44 (H_up 854.31, H_down 185.11); **2029-Q1** (`J=2587.19`) | Reaches author's answer inside all Step 1 bands | n/a (valid) |
| 4 | Step 1: Onset window `[-6, +7)` vs `[-12, +13)` / full-sample MAD | choice point | `[-6,+7)`: HB 303.24, TB 76.44; full MAD: HB 303.24, TB 76.44; `[-12,+13)`: HB 306.18, TB 90.40 (H_up 835.21); all **2029-Q1** | `[-6,+7)` & full MAD inside band; `[-12,+13)` bleeds into adjacent episodes (non-overlapping episode window required) and still picks `2029-Q1` | forced / valid |
| 5 | Step 1: Peak-alert or earliest-alert NDJSON attribution | box wrong approach / notes | Peak: HB 69.93, TB 387.61 (`2029-Q2` alone; `2030-Q2` combined); Earliest (13 ties): HB 69.93, TB 384.12 (`2029-Q2` alone; `2029-Q4` combined) | **PINNED:** `AURC_Recalibration_Governance_FY27.pdf` sec. 3.1 ("credited once to the single observatory where the primary optical-bench fault physically originated") + continuous-residual cross-correlation asymmetry (`HB->TB +3h = 0.4432` vs `-3h = 0.2958`, `+0.1474`) + 3.8x-4.3x downstream gain (`3.34-3.40` vs `0.78-0.93 W/m^2`) | stated & forced |
| 6 | Step 2: IVQR with cubic `D_hat`, Smoothed GMM `[Z, Z^2]`, Z-quintile IVQR, or Quadratic-D IVQR | box valid route / choice point | `D_hat`: AC 28.90, CM 39.04; GMM: 28.82, 38.61; Q5: 28.74, 39.43; Quad-D: 28.72, 38.73 (`|t_Z|=0.15`); all **2029-Q1** (`J=2579.16-2587.24`) | All reach author's answer inside all Step 2 bands | n/a (valid) |
| 7 | Step 2: Run 1 Heteroskedastic Tobit Control Function (sequential hinged/linear and simultaneous joint Tobit-drift MLE) | run / you (strongest rival) | Run 1 rep: AC 28.57, CM 38.19, ER 28.86, HB 29.74, PS 29.73, TB 38.27 (`wsq=948.99`); Repro HetTobit LinCF: AC 28.95, CM 38.96, TB 39.24 (`|t_Z|=0.47`); HingedCF: AC 28.78, CM 38.20, TB 38.59 (`|t_Z|=0.08`); Joint MLE: AC 29.01, CM 39.02, TB 39.11 (`|t_Z|=0.69`); all **2029-Q1** (`J=2570.65-2589.97`, margin `+41.98` to `+44.89`) | **VALID DEFENSIBLE VARIANT (NOT AN UNPINNED FORK):** Explicitly models observed 5 W / 88 W heater clipping (`108 / 93` checks) and true first-stage heteroskedasticity (`std(D|Z)` grows `7.1 -> 19.0 W`, +1,273 log-lik), satisfies quantile exclusion (`|t_Z| = 0.08-0.69`), preserves `2029-Q1` cleanly, and sits inside fair Step 2 bands (5/6 sites even inside unwidened +/-3% around IVQR, 6/6 inside `[37.55, 40.25]` / `[37.90, 40.92]`, still >10 W/m^2 away from every wrong estimator). Add to box valid routes. | n/a (valid) |
| 8 | Step 2: Conditional 0.90 quantile regression on `(obs, X_amb, D)` | box wrong approach / notes | AC 45.11, CM 20.54 (`wsq=1753.62`); **2029-Q2** alone (`J=3146.10`) | **PINNED:** Governance sec. 3.2 (interventional drift "when dome-heater power is fixed to ... d_s") + `scada_logger_audit_2022_2026.log` `2021-12-28` (separate-shelter battery banks + manual dew/frost overrides creating endogeneity) + quantile exclusion rejection `|t_Z| = 35.03` (vs `0.0474` IVQR) | stated & forced |
| 9 | Step 2: Textbook 2SLS mean IV + constant 90th-pct residual | box wrong approach / notes | AC 36.52, CM 26.99 (`wsq=1221.61`); `2029-Q1` alone (`J=2776.29`), `2029-Q4` combined | **PINNED:** Governance sec. 3.2 + quantile exclusion rejection `|t_Z| = 25.33` (violated homoskedasticity: `std(Y|Z)` falls `27.25 -> 20.53 W/m^2` and structural IVQR slopes flip from `+0.68` at tau=0.10 to `-0.19` at tau=0.90) | forced |
| 10 | Step 2: Linear control-function QR evaluated at `v_hat = 0` | notes | AC 16.96, CM 25.43 (`wsq=351.94`) | **PINNED:** Governance sec. 3.2 requires unconditional 90th-percentile drift marginalizing unobserved operating condition `U`, not fixed-`U` (`v=0`) conditional drift | stated |
| 11 | Step 3: Non-separable ACF variants (Hinge spline + emp conv; Deg-4 Ridge + Gauss; 2-step GMM lag-2 + emp conv; Primary + emp conv; ACF + `K^2, L^2`) | box valid route / choice point | AC Q6 `54.39-58.86`, TB Q6 `7.71-8.09`, Net Q6 `181.90-194.06`; all **2029-Q1** (`J=2563.12-2589.29`, margin `+40.51` to `+50.31`) | All reach author's answer inside Step 3 bands | n/a (valid) |
| 12 | Step 3: Subtracting `zero_offset_uv` on early-2022 mV rows | choice point | AC Q6 `56.74`, TB Q6 `8.05`, Net Q6 `190.14` (max shift `0.02` dispatches); **2029-Q1** | Negligible (`<= 0.02` dispatches); sec. 2.2 explicitly gives formula "dividing millivolts by the sensitivity" | stated |
| 13 | Step 3: Within-quarter `K_s(k)` interpolation (mid-quarter average, continuous 365-block ramp, start-of-quarter `K(k-1)`) under golden ACF | run (assumption note) / choice point | Mid-avg: AC Q6 `46.81`, Net `155.01` -> **2029-Q1** (`+33.44`); Ramp: AC Q6 `47.03`, Net `155.86` -> **2029-Q1** (`+33.39`); Start-of-qtr: AC Q6 `38.17`, Net `125.03` -> **2029-Q1** (`+24.28`) | **PINNED for Q6 level AND call invariant:** Governance sec. 3.3 evaluates `N_cav_s(k)` directly at each quarter's filed `K_s(k)` ("as cumulative optical-window exposure K_s(k) advances over cycle quarters k = 1, ..., 12"), which Run 1 itself adopted as "the most literal and computable reading". Even under interpolation, `2029-Q1` still wins by `+24.3` to `+33.4 CLP M/yr`. | stated |
| 14 | Step 3: Run 1 `base2` guard-heater residual proxy regression (`F_hat = M - E[M | K, L]`, `Y ~ quad(K, L) + gamma(L)*F_hat`) | run | Repro: `gamma_0 = 0.075556`, `gamma_1 = 0.032118` (Run 1: `0.075566`, `0.032117`), AC Q6 `2.30`, TB Q6 `16.45`, Net Q6 `37.50` (Run 1: `37.285`), Q9 `85.88` (Run 1: `85.054`); **2029-Q3** (`J=2120.30` alone, `2109.33` with Run 1 S1/S2) | **DECISIVELY PINNED / RULED OUT:** (1) `scada_logger_audit_2022_2026.log` `2021-12-29` & `2023-06-09` + governance sec. 3.3 & 5.1; (2) Standard econometric proxy-control residualization fallacy: regressing `M_t` on `(K_t, L_t)` forces `corr(F_hat_t, L_t) = 0.0000` by OLS construction, leaving historical shutter curtailment `E[w_t | K_t, L_t]` (`corr(w_acf, L) = -0.6769`) absorbed inside `f_r1(K, L)` and flipping `df_r1/dL` strongly negative (`-1.28` to `-2.25 W/m^2 per h` at high `L`), biasing high-duty sites down by `-2.84` to `-3.91 W/m^2`; (3) Archive Markov-innovation orthogonality catastrophically rejects Run 1's implied fouling `w_r1 = (Phi_hat - f_r1)/gamma(s)` at **`max |t| = 75.77`** (`t(L_{t-1}) = -75.77`, `t(M_{t-1}) = -30.37`, `||m_std||_2 = 0.3978`, `||m_raw||_2 = 7.6489`), and directly on `F_hat`: `corr(F_hat_{t-1}, L_t) = -0.2931` yet `corr(F_hat_t, L_t) = 0`, producing `corr(eta_F_t, L_{t-1}) = -0.3636` (`t = -76.11`), vs Non-separable ACF `max |t| = 1.00`, `||m_raw||_2 = 0.0089`. | stated & forced (standard practice) |
| 15 | Step 3: Panel OLS `(obs, K, L, K*L)` & Poly-3+M collider control | box wrong approach / notes | OLS: `b_L = -0.6336`, AC Q6 `1.36`, TB Q6 `49.87`, Net Q6 `93.56` -> **2029-Q3**; Poly-3+M: AC Q6 `0.00`, TB Q6 `18.19` | **PINNED:** `2021-12-29` & `2023-06-09` SCADA log + sec. 3.3 & 5.1 + OLS Markov norm `||m||_2 = 0.5760`, residual `ac1 = 0.3377`; Poly-3+M conditions on post-fouling collider `M` and strips stationary fouling variance | stated & forced |
| 16 | Step 3: Lagged-level 2SLS `(L_{t-1}, K_t*L_{t-1}, M_{t-1})` | notes | `b_L = -2.8265`, AC Q6 `0.35`, TB Q6 `136.40`, Net Q6 `256.90` | **PINNED:** `2023-06-09` SCADA log (persistent fouling `rho = 0.83-0.88` means lagged `L_{t-1}, M_{t-1}` remain directly correlated with current `w_t`, violating level-IV exclusion) | forced (standard practice) |
| 17 | Step 3: Linear QD dynamic-panel GMM & Additive ACF (`gamma_wL = 0`) | box wrong approach / notes | QD GMM: AC Q6 `23.07-31.42`, TB Q6 `20.25-20.41`; Additive ACF: AC Q6 `26.95`, TB Q6 `20.52`, Net Q6 `112.21` | **PINNED:** `2023-06-09` SCADA log ("under higher solar aperture heat load, window fouling magnifies cavity thermal error across all six Suprasil-300 units") + archive overidentification failure (`||m||_2 = 0.2644` vs `0.0089`) and dispersion correlation (`corr(w^2, L) = 0.3871` vs `0.0741`) | stated & forced |

- **Alternatives box status:** Filled (6 valid routes, 2 wrong approaches), all figures verified. Non-blocking must-fix: add Run 1's valid Heteroskedastic Tobit Control Function to Valid Routes (and slightly widen Copiapo Mesa / Taltal Bluff Step 2 bands) and add Run 1's wrong `base2` guard-heater residual proxy regression to Tempting Wrong Approaches.

### Convention check (Part B step 5)
Every deciding convention (unit cutovers, fixed `UTC-04:00` CLT-to-UTC join verified 12,000/12,000 1-to-1, latest pre-2022 calibration certificate revision, non-leap 1,825-day baseline excluding 2024-02-29, literal quarter-indexed `K_s(k)`, exact tie-breaking favoring earlier quarter, exclusion of barometric/precip and quartz-coupon ancillary files, and the three causal/physical estimands) is **stated** in `AURC_Recalibration_Governance_FY27.pdf` and `scada_logger_audit_2022_2026.log` or **forced** by archive telemetry checks. Zero unstated, contradicted, or unsourced deciding rules.

### `prompt_instructions`
- *"When between 2027-Q4 and 2030-Q2 should the Andean University Radiometry Consortium (AURC) run its next network-wide recalibration to minimize annualized QA cost across its six Chilean sites?"* -> Literal solver evaluates `J(q)` across `q = 2..12` (`2027-Q4` to `2030-Q2`) for all six sites using governance sec. 4 and recommends `2029-Q1`. Author's answer matches.
- *"AURC's budget system loads the quarterly cost curve as a CSV, and we also need a short slide deck on the timing trade-offs."* -> Literal solver delivers an 11-row CSV cost curve and a short briefing deck covering the timing trade-offs. Author's answer matches.
- *"Put the site-level subsystem figures behind that schedule in an Excel workbook before field crews get booked."* -> Literal solver reports all six sites' spectral fault hours, broadband Q90 drift, and cavity watchdog dispatches in an Excel workbook. Author's answer matches.

### `margin`
- **Deciding figure:** Annualized QA cost `J(2029-Q1) = CLP 2,587.38 M/yr` vs runner-up `J(2029-Q2) = CLP 2,629.71 M/yr` (margin `+42.33 CLP M/yr`, `+1.64%`) and `J(2028-Q4) = CLP 2,648.34 M/yr` (`+60.96 CLP M/yr`).
- **Range across all defensible variants:** Every single primary-convention valid route (10 box/choice-point variants + Run 1 Step 1 + Run 1 Step 2 HetTobit CF + Joint Tobit-Drift MLE + Quadratic-KL ACF) selects `2029-Q1` with `J(7)` in `[2,563.12, 2,589.97]` and margin over `2029-Q2` in `[+40.51, +50.31 CLP M/yr]`. Even under alternative within-quarter `K_s(k)` interpolations (`mid-quarter average`, `365-step ramp`, `start-of-quarter`), `2029-Q1` still wins by `+24.28` to `+33.44 CLP M/yr`, and every +/-20% single-component perturbation (+/-15% Q90) keeps `2029-Q1` optimal.
- **Status:** **clear**.

### `reproducibility`
- **no random step** (all estimation, optimization, and empirical convolution steps are deterministic).

### Data anomalies and giveaways
- **Data anomalies:** Leap-day outage `2024-02-29`, 2022-05-01 unit cutover (`4,320` spectral `mW_cm2`, `2,880` cavity `mV`), 2024-07-01 SQLite schema cutover (`5,991` legacy kW + `6,009` v2 W), fixed CLT `UTC-04:00` battery timestamps, and pre-2022 certificate revision lookup are all explicitly documented in governance sec. 2.2 and `scada_logger_audit_2022_2026.log`. Heater clipping (`5.0 W` / `88.0 W`, `0.90%` / `0.78%`) is physically organic and handled consistently by both IVQR and HetTobit CF. Zero nulls and zero duplicate primary keys.
- **Giveaways:** None found across all 11 input files.
- **Determinism verdict:** **pinned**.

---

## Part C & Part D: Step Map, Rubric, Grading, and Independent-Steps Test

### `result_map` (C0)
- **R1:** Duty-scaled annual primary spectral-tracker fault hours by originating observatory (`HB 306.18`, `TB 76.44`, AC/CM/ER/PS `225.98 / 161.11 / 161.36 / 108.68 h/yr`) | author label: `Independent step 1` | hard: **yes** (shortcuts peak/earliest alert fail and flip call to `2029-Q2`) | depends_on: `none` | share: **25%**
- **R2:** Planned-schedule (`X_amb = 0`) structural 90th-percentile clear-sky broadband pyranometer drift by observatory (`AC 28.89`, `CM 39.08`, ER/HB/PS/TB `28.81 / 30.40 / 29.34 / 39.72 W/m^2`) | author label: `Independent step 2` | hard: **yes** (shortcuts Cond QR, 2SLS, and fixed-U CF fail badly; Cond QR flips call to `2029-Q2`) | depends_on: `none` | share: **25%**
- **R3:** Expected Quarter-6 BSRN continuous-duty cavity-watchdog dispatches by observatory (`AC 56.74`, `TB 8.02`, CM/ER/HB/PS `5.55 / 45.03 / 28.21 / 46.49`) | author label: `Independent step 3` | hard: **yes** (shortcuts Panel OLS, Poly-3+M, lagged 2SLS, QD GMM, additive ACF, and Run 1's `base2` proxy all fail badly; OLS and `base2` flip call to `2029-Q3`) | depends_on: `none` | share: **25%**
- **Combine / REC:** Evaluates `J(q)` across `q = 2..12` from R1, R2, R3 to recommend `2029-Q1` | author label: `Combine` | share: **15%** (recommendation item only; no cross-step Combine figure graded)
- **IF:** 10 instruction-following items at 1 point each | share: **10%**

- **Pair tests:**
  - `R1 vs R2`: Completely separate datasets (`spectral_*` vs `pyranometer_dome_calibration.db` + `station_battery_reserve.tsv`) and analytical tasks; a solver can recover de-synopted spectral origin while applying naive conditional QR to broadband checks (or vice versa).
  - `R1 vs R3`: Separate datasets (`spectral_*` vs `cavity_thermal_balance_2022_2026.csv` + `cavity_calibration_certs.json`); Run 1 itself solved R1 completely while failing R3.
  - `R2 vs R3`: Separate datasets (`pyranometer_dome_calibration.db` vs `cavity_thermal_balance_2022_2026.csv`); Run 1 itself solved R2 completely (via HetTobit CF) while failing R3.
- **Independent steps count:** **3 independent steps, all 3 analytically hard**, feeding **1 main recommendation** (`2029-Q1`).
- **One-insight sentence:** *"Invert latent optical-window fouling dynamically via non-separable Markovian servo inversion rather than controlling for guard-heater residuals"* (accounts for 25% step weight plus flipping REC 15% = 40% total, leaving R1 and R2 at 50% untouched; no single sentence makes the rest of the task routine).

### `insight_type` (Part D step 3 / Banned-lesson check)
- **none** (none of the five banned insight types decides the task: no planted defect or decoy decides any step, governance PDF defines estimands and accounting rates rather than an algorithmic procedure or model-selection contest, no shallow hidden factor or construction tells exist in code, no data-semantics trick, and no historical replay).

### `fairness_table` (C1 Fairness Pass)

| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25, R2: 25, R3: 25 |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 IF items at 1 pt each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.00% |
| Linked bands agree by arithmetic | yes (no redundant sum/weighted-sum criteria) |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes (all remaining-4 items require at least 3 of 4) |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes (REC: either; R1/R2/R3 site figures: workbook; IF: either) |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

### `run_scores` (C2 & C3: Both Grading Bases Reported)
- **Usable runs:** 1 (`Run 1` only; `Run 2` omitted per v6 No output rule; **gate rests on one run, thin evidence**).
- **Instruction-following points assumed:** `10 / 10` (Items 11 to 20, 1 point each, assumed passed per v6 C2 rule 1).
- **Basis 1 (Substantive chat figures, platform-predictive):**
  - **Run 1 score:** **`0.60`** (`60 / 100`: passes Step 1 `25/25`, passes Step 2 `25/25`, fails Step 3 `0/25`, fails REC `0/15`, assumed IF `10/10`).
  - **Mean:** **`0.60`** -> **FAILED (`>= 0.50`, too easy)**!
  - **Why this governs the verdict:** Run 1's transcript states that it generated, formula-verified (all 1,480 workbook cells), and saved `AURC_Recalibration_Cycle_Cost_Curve_FY27-30.csv`, `AURC_Recalibration_Timing_Briefing_FY27-30.pptx`, and `AURC_Recalibration_Subsystem_Evidence_Workbook_FY27-30.xlsx` carrying those exact figures. On the real platform where Run 1's deliverable files are present, Run 1 will earn `0.60` (`>= 0.50`) and fail the difficulty gate. Even if Step 3 were raised to the 30-point hard cap, Run 1's substantive score would still be `0.55` (`>= 0.50`).
- **Basis 2 (Strict without files, literal local `run1_files/` = 0 files):**
  - **Run 1 score:** **`0.10`** (`10 / 100`: REC `0/15` wrong call `2029-Q3`; all workbook-located content Items 2 to 10 fail `0/75` because `run1_files/` contains 0 uploaded deliverable files; IF `10/10` assumed passed).
  - **Criteria graded from files:** Items 2 to 10 are workbook-located per the prompt ("Put the site-level subsystem figures behind that schedule in an Excel workbook"). Because `run1_files/` is empty, they fail strictly without files, making `0.10` an archive-upload artifact rather than genuine analytical failure on Steps 1 and 2.
- **Shape (substantive basis):** Weight neither run earned = `40` (Step 3 `25` + REC `15`); weight both (the 1 usable) run earned = `60` (Step 1 `25` + Step 2 `25` + IF `10`); highest run score = `0.60`. Notice that Run 1 failed only ONE independent step (Step 3) plus the recommendation, which is why the v6 `25/25/25/15/10` structure puts it at `0.60`.
- **Run 1 first-break label:** **`method_shortcut`** (noticed the deciding issue in Step 3: **yes**, explicitly wrote "removed historical shutter curtailment to assess planned open-load behavior" and "heat load scales fouling error", but used a flawed guard-heater residualization proxy `F_hat = M - E[M | K, L]` in `base2`, forcing `corr(F_hat, L) = 0` by construction and leaving historical curtailment bias inside `f(K, L)`, collapsing Q6 dispatches to `37.285` vs `190.04` and deferring the call to `2029-Q3`).

### `lost_points`
- **Run 1 on substantive chat figures (40 points lost -> score 0.60):**
  - Item 1 (15 pts, `REC`): Failed. Recommended `2029-Q3 (q = 9)` instead of `2029-Q1 (q = 7)` (chat response, Recommendation & Final answers).
  - Item 8 (9 pts, `R3`): Failed. Reconstructed `base2` Atacama Crest Q6 dispatches `2.30` (and chat network Q6 total `37.285`, Q9 `85.054` with Copiapo+Taltal 63.4%), far outside `[54.39, 58.86]` (chat response, Step-by-step Cavity dispatch).
  - Item 9 (8 pts, `R3`): Failed. Reconstructed `base2` Taltal Bluff Q6 dispatches `16.45` (and chat Copiapo+Taltal Q9 `53.929` vs golden `28.49`), far outside `[7.63, 8.26]` (chat response, Step-by-step Cavity dispatch).
  - Item 10 (8 pts, `R3`): Failed. All four remaining sites (`CM 13.42`, `ER 1.86`, `HB 1.21`, `PS 2.26`) fall far outside their Q6 bands (chat response, Step-by-step Cavity dispatch).
- **Additional points lost ONLY on strict-without-files basis (50 points lost due to missing workbook file -> score 0.10):**
  - Items 2, 3, 4 (25 pts, `R1`) and Items 5, 6, 7 (25 pts, `R2`): Substantively **PASSED** in chat (`HB 306.810`, `TB 76.436`, `AC 224.746`, `CM 165.032`, `ER 161.364`, `PS 105.242`; `AC 28.574`, `CM 38.188`, `ER 28.862`, `HB 29.737`, `PS 29.730`, `TB 38.266`), but failed strictly without files because `run1_files/` had 0 saved deliverable files.

---

## `must_fix`
1. **(blocking) Task is too easy on substantive grading (`0.60 >= 0.50`, single run):** Run 1 solved Independent step 1 completely (exact match to polarity-signed LOO median/MAD across all six sites) and solved Independent step 2 completely via a valid heteroskedastic Tobit control function passing the quantile exclusion test (`|t_Z| = 0.08-0.47`), missing only Step 3 and the recommendation. Because no fair v6 rubric can push Run 1 below `0.55` on the current three steps, either harden Step 1 and/or Step 2 (so a strong model cannot solve both cleanly) or add a fourth independent hard radiometric step feeding `J(q)` while preserving Step 3 (non-separable ACF cavity servo inversion, which stumped Run 1 cleanly), and re-verify on two full platform runs with deliverable files archived.
2. **(required, not blocking) Update the Alternatives Box and Step 2 bands in `submission.md`:** Add the heteroskedastic Tobit control-function family (sequential hinged/linear and simultaneous joint Tobit-drift MLE: Atacama Crest `28.57-29.01`, Copiapo Mesa `37.55-39.02`, Taltal Bluff `37.91-39.24 W/m^2`, all selecting `2029-Q1`) to Valid Routes, and widen the reported bands for Copiapo Mesa (`37.55` to `40.25`) and Taltal Bluff (`37.90` to `40.92 W/m^2`) accordingly. Also add guard-heater residual proxy regression (`base2`: Atacama Crest Q6 `2.30`, Taltal Bluff Q6 `16.45`, network Q6 `37.29`, selecting `2029-Q3`) to Tempting Wrong Approaches, citing the `2021-12-29` and `2023-06-09` SCADA log entries plus the predetermined Markov-innovation orthogonality rejection (`max |t| = 75.77`, `corr(eta_F_t, L_{t-1}) = -0.3636` vs `max |t| = 1.00` under non-separable ACF).
3. **(required, not blocking) Archive deliverable files alongside saved runs:** Save the run's actual `.csv`, `.pptx`, and `.xlsx` files into `runs/` (alongside a second independent run) so strict file-based grading aligns with substantive grading.

## `improve`
1. Note explicitly in `AURC_Recalibration_Governance_FY27.pdf` sec. 3.3 that `N_cav_s(k)` evaluates all 365 sunlit blocks of quarter `k` at that quarter's filed `K_s(k)` value (already the literal reading and already call-invariant under interpolation, but removing even minor Q6 level spread).

---

## `reasoning`
Step 0 and Part A passed cleanly: every deciding figure, supplementary site value, valid route, wrong approach, and Combine cost in `submission.md` reproduced from `inputs/` within 0.00 to 0.02, with zero giveaways and zero template boilerplate. Part B confirmed determinism is pinned: every answer-changing alternative, including Run 1's Step 3 `base2` guard-heater residual proxy regression, is decisively ruled out by governance sec. 3.1 to 3.3, `scada_logger_audit_2022_2026.log`, standard econometrics, and archive falsification tests (`max |t| = 75.77` on Markov-innovation orthogonality for `base2` vs `1.00` for non-separable ACF), while Run 1's Step 2 heteroskedastic Tobit control function is a valid variant that passes quantile exclusion (`|t_Z| = 0.08-0.47`) and preserves `2029-Q1` by `+44.4 CLP M/yr`. However, in Part C, Run 1 solved both Step 1 (`25/25`) and Step 2 (`25/25`) completely, missing only Step 3 (`0/25`) and the final recommendation (`0/15`), yielding a platform-predictive substantive score of `0.60` (`>= 0.50`, failed as too easy, resting on one run; the `0.10` strict-without-files score is purely an artifact of `run1_files/` having 0 archived files). Score is `2` (one failed check: too easy on substantive grading).

---

## `feedback`
Your task has strong radiometry grounding, clean archive tie-out across all three independent steps, a clear margin for 2029-Q1, and a Step 3 cavity servo-inversion problem that decisively stumped Run 1.

However, the task is too easy to clear the 0.50 difficulty bar on substantive grading. Although Run 1 missed Step 3 and recommended 2029-Q3, it solved Step 1 completely (matching your polarity-signed leave-one-out route to the exact hour across all six sites) and solved Step 2 via a valid heteroskedastic Tobit control function that passes the quantile exclusion check and preserves 2029-Q1. Because fair weights keep each step at 25 points and the recommendation at 15 points, Run 1 earns 0.60 (60 out of 100, resting on one run) on its reported figures, whereas the 0.10 strict score only reflects missing local deliverable files.

To fix this, keep Step 3 intact and either harden Step 1 or Step 2 or add a fourth independent hard step feeding J(q) so a strong run misses at least two hard steps. Also add the heteroskedastic Tobit control function (valid) and guard-heater residual proxy regression (wrong) to your alternatives box, widen Copiapo Mesa and Taltal Bluff's Step 2 bands slightly, and save the deliverable files with a second run.

For what we are looking for, see https://project-sulfur.learn.joinhandshake.com/nov-09-updates.

**How your task was graded**

*(Run 1 column shows substantive chat-figure grading matching what the platform scores when Run 1's produced workbook, CSV, and deck are present: `0.60`. On the strict-without-files basis with 0 files saved in `run1_files/`, workbook-located Items 2 to 10 fail for missing file, yielding `0.10`. Run 2 is `n/a` per single-response mode.)*

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends scheduling the next network-wide primary recalibration in 2029-Q1 and rejects 2027-Q4 to 2028-Q4 and 2029-Q2 to 2030-Q2. | 15 | Rec | Fail | n/a |
| 2 | Workbook reports Huasco Bench duty-scaled annual primary spectral fault exposure between 296.99 and 315.37 hours per year. | 9 | 1 | Pass | n/a |
| 3 | Workbook reports Taltal Bluff duty-scaled annual primary spectral fault exposure between 74.14 and 86.14 hours per year. | 8 | 1 | Pass | n/a |
| 4 | Workbook reports at least 3 of 4 remaining sites' spectral fault hours in band (AC 219.20-232.77, CM 156.27-165.95, ER 149.12-166.21, PS 105.24-111.94). | 8 | 1 | Pass | n/a |
| 5 | Workbook reports Atacama Crest planned-schedule (78 W, X_amb = 0) structural 90th-percentile broadband drift between 28.02 and 29.76 W/m^2. | 9 | 2 | Pass | n/a |
| 6 | Workbook reports Copiapo Mesa planned-schedule (18 W, X_amb = 0) structural 90th-percentile broadband drift between 37.55 and 40.25 W/m^2. | 8 | 2 | Pass | n/a |
| 7 | Workbook reports at least 3 of 4 remaining sites' planned-schedule broadband Q90 drift in band (ER 27.94-29.68, HB 29.48-31.32, PS 28.46-30.23, TB 37.90-40.92). | 8 | 2 | Pass | n/a |
| 8 | Workbook reports Atacama Crest expected Quarter-6 BSRN continuous-duty cavity dispatches between 54.39 and 58.86. | 9 | 3 | Fail | n/a |
| 9 | Workbook reports Taltal Bluff expected Quarter-6 BSRN continuous-duty cavity dispatches between 7.63 and 8.26. | 8 | 3 | Fail | n/a |
| 10 | Workbook reports at least 3 of 4 remaining sites' Quarter-6 cavity dispatches in band (CM 5.32-5.72, ER 43.68-47.02, HB 26.69-29.07, PS 45.09-47.89). | 8 | 3 | Fail | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.60 | n/a |

Stumped both runs: items 1, 8, 9, 10 (Rec, step 3; single usable run).
Both runs got right: items 2, 3, 4, 5, 6, 7 (steps 1, 2; single usable run).
Steps that no run missed (not doing stumping on Run 1): Step 1 (primary spectral fault attribution) and Step 2 (broadband pyranometer structural Q90 drift).

---

Routes: REDESIGN (harden Step 1 and/or Step 2, or add a fourth independent hard step while preserving Step 3; determinism is pinned, so FIX_DETERMINISM is not needed, and pure FIX_ASKS cannot push Run 1 below 0.55 under the 30% per-step cap; note also thin single-run evidence and missing local deliverable files in `runs/`).
