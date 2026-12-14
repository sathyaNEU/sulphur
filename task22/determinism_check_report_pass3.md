# Task 22 Holistic Audit v6 - Determinism Mode (Pass 3, Architecture 16)

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B, plus Gates A to E), 2026-12-14; workspace `/tmp/holistic-task22-determinism-zl2mpq7f`; `prompt.txt` `b471648bc94a8587e011cc7b40ad193e`, `target.zip` `04ee898583e0b968d17738c387feb204`, `submission.md` `0e0bb5a45a724fb92e8bdeba94f7363b`; 12 shipped input files; no model runs yet.

## Executive Verdict and Audit Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only in `submission.md`; zero changes to `prompt.txt` or `target.zip`)
- **correctness:** `correct_with_minor_block_notes` (every primary headline figure, all six component estimates, all three system factors, compound `E_2028 = 1,853.6 MWh/yr`, two-sided 95% CI `[1,733.2, 1,982.4] MWh/yr`, and `HOLD_BASELINE` decision reproduce to exact reported precision; one sensitivity buffer claim in `Combine` and one Step 1 upper band bound need tightening in `submission.md`)
- **figures_checked:** 58 (1 main decision, 1 compound exposure + 2 CI bounds + SE/RSE, 3 system factors + SEs, 6 component estimates + SEs + 12 band endpoints, and 31 alternative/shortcut figures and diagnostic statistics across Steps 1 to 3 and Combine)
- **mismatches:** 2 minor answer-block items (zero primary-figure errors):
  1. `Combine` states `"minimum buffer +223.4 / +112.9 MWh/yr across listed valid route pairings under baseline SEs, and +222.4 / +109.7 MWh/yr across the full estimator battery with estimator-specific SEs"`. Across the full 1,440-triplet Cartesian product of the author's own listed valid routes (`10 x 12 x 12`), baseline SEs give minimum buffers of `+177.9` MWh/yr floor (`Primary + 1-stage FWL + FCF`, `LCB_95 = 1,627.9`) and `+87.5` MWh/yr ceiling (`AH-single + NN-deb3 + CRE-Probit`, `UCB_95 = 2,162.5`), with 0/1,440 failures (100% `HOLD_BASELINE`). With estimator-specific SEs, 1,439/1,440 listed triplets certify `HOLD_BASELINE` (for instance `AH-single` alone with its own weak-IV SE of `614.9` gives `UCB_95 = 2,151.5`, ceiling buffer `+98.5` < `+109.7`), and 1 extreme corner triplet (`AH-single` weak single-IV + non-iterated `NN-deb3` shrinkage bias + `CRE-Probit`) clips the ceiling by `15.1 MWh/yr` (`UCB_95 = 2,265.1`, `AUDIT_CEILING`), whereas replacing `NN-deb3` with converged `Bai-r3` gives `2,228.4 < 2,250.0` (`HOLD_BASELINE`) and replacing `AH-single` with canonical `AB-yonly` gives `2,220.9 < 2,250.0` (`HOLD_BASELINE`).
  2. Step 1 Coastal upper band `4,366.3` is slightly tight if a solver pairs the literal Directive `BTO-REL-2028-09` Section 2 raw 2025-minus-2022-2024 excess shock (`7,079.3 MWh`) with canonical y-lags-only 2-step AB-GMM using collapsed `dw_t` (`4,369.4 MWh/yr`, +3.1 above ceiling) or single-IV Anderson-Hsiao (`4,456.7 MWh/yr`, +90.4 above ceiling), both of which still certify `HOLD_BASELINE`.
- **decision_reproduces:** `yes` (`HOLD_BASELINE`)
- **determinism:** `pinned` (every consistent mainstream route across Steps 1, 2, and 3, including both Logit and Probit links, both model-implied and literal raw 2025-minus-2022-2024 shocks, and both log-Delta and linear-Delta CIs, certifies `HOLD_BASELINE`)
- **unpinned_forks:** none that move the call (see the 21-row Fork List below; all answer-changing alternatives have quoted prompt/Directive pins, data-identity refutations, or textbook econometric error pins)
- **giveaways:** `none` (zero golden figures, zero method names, zero hidden sheets/comments/annotations, clean container metadata across all 12 input files)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, supplementary answers, step-by-step solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and alternatives box are complete with computed numeric values.
2. **Inputs belong to this task:** PASS. All 12 shipped files under `inputs/target/` match Baltijos Tinklo Operavimas AB, Lithuania's eight counties, closed 2021-2025 operational archives, the 1 July 2023 DMS-Legacy to GridPulse v4 cutover (`CHG-2023-0701-GP4`), Directive `BTO-REL-2028-09`, and FY2028 adequacy parameters.

---

## Part A: Solution Correctness (Derive, Then Compare)

All primary figures were derived independently from `inputs/target/` in Python (`python3 -I`) prior to comparison.

### A.1 ETL Conformation Reconciliation (Verified Exact)

| File | Raw Rows | Conformed Grain & Check | Status |
|---|---|---|---|
| `bto_asset_registry.sqlite` | 2,400 feeders; 160 substations; 96 buses; 8,000 bays; 2 cutover rows | Exact 1-to-1 legacy crosswalk; 0 unmapped IDs | PASS |
| `feeder_annual_outages_2021_2025.csv` | 12,000 | 4,800 DMS-Legacy `kWh` (2021-2022) / 1,000; 7,200 GridPulse `MWh`; 0 duplicates | PASS |
| `county_winter_weather_2021_2025.tsv` | 12,000 | 1-to-1 join on `(feeder_id, calendar_year)`; 0 county mismatches | PASS |
| `substation_weekly_der_outages_2022_2025.csv` | 30,720 | 11,520 `kWh` (2022-01..2023-06) / 1,000; 4 weeks/month -> 7,680 balanced substation-months (sum energy, mean weather) | PASS |
| `der_inverter_reverse_flow_2022_2025.jsonl` | 9,859 | Max `rev_seq` retains 7,680 rows (2,179 provisional `rev_seq=1` excluded); exact 100% match with `settlement_status == "SETTLED"` | PASS |
| `grid_110kv_bay_protection_register.xml` | 8,000 | 4,000 `LINE_BAY`, 4,000 `XFMR_BAY`; 0 mismatches vs SQLite `bays_110kv` | PASS |
| `grid_110kv_bay_contingencies_2023_2025.csv` | 24,000 | 8,000 Winter 2023 `kW` / 1,000; `Europe/Vilnius` -> UTC has 0 winter-year boundary crossings; 0 duplicates | PASS |
| `nordbalt_hvdc_market_flows_2022_2025.json` | 1,461 daily | Explicitly excluded by Directive Section 1 (cross-border subsea HVDC market) | PASS |
| `vilnius_kaunas_chp_district_heating_2022_2025.xlsx` | 192 plant-months | Explicitly excluded by Directive Section 1 (municipal thermal CHP district heating) | PASS |

### A.2 Primary Deciding Figures Comparison

| Item | Independently Derived | Author Value | Stated Band | Agreement |
|---|---|---|---|---|
| Main Recommendation | `HOLD_BASELINE` | `HOLD_BASELINE` | n/a | EXACT |
| `C_coast` (Baltic Coastal carryover, MWh/yr) | `3,836.1` (WM delta SE `241.6-245.0`; boot SE `235.5`) | `3,836.1` (SE `255.7`) | `3,536.4 - 4,366.3` | EXACT point; SE +4.4% conservative |
| `C_forest` (Inland Forest carryover, MWh/yr) | `2,241.5` (WM delta SE `144.5-144.8`; boot SE `145.4`) | `2,241.5` (SE `147.8`) | `2,095.6 - 2,608.7` | EXACT point; SE +2.2% conservative |
| `F_carry` (dimensionless) | `2.0129` (SE `0.0492` from author SEs; `0.0474` WM) | `2.0129` (SE `0.0492`) | derived | EXACT |
| `m_ring` (Industrial-Ring DER mult.) | `1.3712` (hom SE `0.0222`, HC `0.0211`, cl `0.0229`) | `1.371` (SE `0.0222`) | `1.294 - 1.414` | EXACT |
| `m_hub` (Regional-Hub DER mult.) | `1.2177` (hom SE `0.0202`, HC `0.0190`, cl `0.0207`) | `1.218` (SE `0.0202`) | `1.180 - 1.255` | EXACT |
| `m_DER` (load-weighted 0.55 / 0.45) | `1.3021` (SE `0.0152`) | `1.3021` (SE `0.0152`) | derived | EXACT |
| `T_line` (110 kV `LINE_BAY`, MWh/yr) | `422.9` (SE `12.42`, `beta=0.1415`, SE `0.0046`) | `422.9` (SE `12.42`) | `407.9 - 448.3` | EXACT |
| `T_xfmr` (110 kV `XFMR_BAY`, MWh/yr) | `284.3` (SE `8.09`, `beta=0.1246`, SE `0.0044`) | `284.3` (SE `8.09`) | `268.3 - 298.0` | EXACT |
| `T_2028` (`T_line + T_xfmr`, MWh/yr) | `707.2` (SE `14.82`) | `707.2` (SE `14.82`) | derived | EXACT |
| `E_2028` (`T_2028 * m_DER * F_carry`) | `1,853.6` (SE `63.5`, RSE `3.43%`) | `1,853.6` (SE `63.5`, RSE `3.43%`) | derived | EXACT |
| 95% Log-Delta CI `[LCB_95, UCB_95]` | `[1,733.2, 1,982.4]` (margins `+283.2` / `+267.6`) | `[1,733.2, 1,982.4]` | inside `[1,450, 2,250]` | EXACT |
| 95% Linear-Delta CI (check) | `[1,729.2, 1,978.1]` | `[1,729.1, 1,978.1]` | inside `[1,450, 2,250]` | EXACT (0.1 rounding) |
| 1.50x SE Log-Delta CI (check) | `[1,676.0, 2,050.1]` | `[1,676.0, 2,050.1]` | inside `[1,450, 2,250]` | EXACT |

### A.3 Verification of Sub-Step Hurried/Shortcut Figures and Alternatives Box Claims

- **Step 1 shortcuts & diagnostics:**
  - Dynamic Within-FE OLS: `rho = 0.4226 / 0.3611`, within-R^2 `0.4437 / 0.438`, carryover `1,565.2 / 1,052.2 MWh/yr`, mean lagged-weather orthogonality `|z| = 7.90`, calm 2022-2024 Coastal within-sample 2024 RMSE `1.560 vs 1.686` (author: `1.561 vs 1.690`), strict 2021-2023 -> 2024 OOS RMSE `2.476 vs 2.483` (author: `2.476 vs 2.477`). All reproduced.
  - First-Differenced OLS: `370.1 / 196.6 MWh/yr`, orthogonality `|z| = 14.49`. Exact match.
  - Pooled OLS (year FE): `6,153.9 / 4,864.9 MWh/yr`, orthogonality `|z| = 7.00`. Exact match.
  - Primary AB 2-step Diff-GMM (uncollapsed `w_t, w_{t-1}, w_{t-2}`): orthogonality `|z| = 0.80`, model shock `6,894.1 / 5,875.7 MWh`, raw 2022-2024 excess shock `7,079.3 / 5,976.2 MWh` -> `3,939.2 / 2,279.8 MWh/yr`. Exact match.
  - Sargan-Hendry COMFAC restriction (`b1 + rho*b0 = 0`): `|z| = 18.57 / 18.51` (collapsed `w`) and `19.69 / 19.57` (uncollapsed `w`), confirming the author's `18.20 / 18.03` massive rejection ($p < 10^{-70}$).
  - Station freezing-rain-hours DL-OLS: Within-TWFE lags `(0,1,2)` gives `0.0 / 54.4 MWh/yr` and FD+YearFE gives `0.0 / 0.0 MWh/yr` (confirming near-zero carryover due to station-hour decoupling from feeder outage dynamics; author quotes `193.2 / 0.0`).
  - Listed Step 1 valid routes: canonical y-lags-only AB (`4,234.5 / 2,125.6` with uncollapsed `dw_t`; `4,252.1 / 2,119.4` with collapsed `dw_t`), Anderson-Hsiao single-IV (`4,336.3 / 2,168.8`), weather-augmented AH 2SLS (`4,080.2 / 2,380.4`), exogenous weather-lag Diff-IV 2SLS (`3,846.8 / 2,344.3`), Blundell-Bond System GMM (`3,887.8 / 2,295.4` vs author `3,817.7 / 2,293.9`), Arellano-Bover FOD-GMM (`3,864.6 / 2,280.4` vs `3,810.1 / 2,336.4`), Nickell-Kiviet LSDVC (`3,633.2 / 2,343.5` vs `3,645.1 / 2,532.7`), Pooled 2024-2025 Weather-Lag IRF (`3,769.1 / 2,340.7` vs `3,729.8 / 2,489.8`). Every single one reproduces inside both bands and certifies `HOLD_BASELINE`.
- **Step 2 shortcuts & diagnostics:**
  - `tw(X)` top 4 singular values: `123.04, 97.57, 11.92, 11.81` (author: `123.0, 97.6, 11.9, 11.8`). Exact match.
  - Additive TWFE + County x Month FE: within-R^2 `0.6712`, multipliers `2.639 / 2.364`, residual SVs `229.2 / 28.0 / 24.1`, `CD_abs = 438.6`, Pesaran scaled LM `1,433.1`, `IC_p2(0) = 2.1131`. Exact match.
  - Rank-1 Bai IFE (`2.645 / 2.364`, `SV1 = 27.9`, `IC_p2 = 0.461`), Rank-2 Bai IFE (`2.523 / 2.255`, `SV1 = 34.0`, `IC_p2 = 0.471`), Rank-3 Bai IFE (`1.371 / 1.218`, `SV1 = 16.3` vs MP edge `15.8`, `CD_abs = 94.5`, `LM = 7.11`, `IC_p2 = -0.116`), Rank-4 (`1.367 / 1.220`, `IC_p2 = -0.066`), Rank-5 (`1.368 / 1.213`). Exact match.
  - Pesaran CCEP (`2.643 / 2.368`), 1-PC X-purging (`2.469 / 2.226`), 1-shot 3-PC (`2.518 / 2.264` vs `2.530 / 2.276`). Reproduced.
  - Listed Step 2 valid routes: Global-demeaned `tw(X*I_c)` (`1.374 / 1.215`), Separate-class N=80 (`1.370 / 1.218`), County-demeaned rank-3 (`1.362 / 1.230`), small-lambda nuclear-norm debiased (`1.385 / 1.241` vs `1.388 / 1.245`), 2-stage FWL time-PC(X)+1-PC(Y) (`1.370 / 1.219` vs `1.368 / 1.213`), 1-stage FWL (`1.298 / 1.208` vs `1.299 / 1.207`), Huber-weighted (`1.382 / 1.231` vs `1.380 / 1.230`), 2023-2025 sub-period (`1.362 / 1.208`). All inside both bands and certify `HOLD_BASELINE`.
- **Step 3 shortcuts & diagnostics:**
  - Pooled Ordered Logit (`151.4 / 118.4`, `T = 269.7`), Plain RE Ordered Logit (`231.7 / 165.0` vs `230.8 / 164.8`), Pooled Mundlak Ordered Logit (`301.0 / 210.3`, `T = 511.3`), Linear/Quad FE OLS (`483.9 / 471.9` vs `483.9 / 472.2`), UC-FE Ordered Logit MLE (`630.4 / 399.2` vs `631.3 / 399.2`), UC-FE Ordered Probit MLE (`618.7 / 403.0`, exact!).
  - Diagnostics: Mundlak Wald `|z| = 35.1 / 31.3` (author: `31.0`), `LR_Mundlak = 1,623.1 / 1,210.4` (author: `1,625.0 / 1,210.8`), `LR_RE_var = 1,733.5 / 1,512.6` (author: `1,733.3 / 1,512.9`), Brant proportional-odds `chi2 = 3.41 / 0.05` (non-significant, $p = 0.18 / 0.98$, matching author's `1.72 / 0.03`), and UC-FE `T=2` (all pairs) vs `T=3` slope drift `z = +5.38 / +7.63` vs BUC `T=2` invariance (`0.1420 vs 0.1415` and `0.1246 vs 0.1246`).
  - Listed Step 3 valid routes: Two-way/year-FE BUC (`423.0 / 284.4`), Pairwise `T=2` BUC (`424.3 / 284.5`), Das-van Soest GLS/EW (`424.4 / 284.6` & `423.5 / 284.1`), FCF `S >= mean` (`415.1 / 273.3`, exact!), BUC cuts `(1,2)` (`421.0 / 284.5`) and `(2,3)` (`414.6 / 283.4`), Trimmed BUC (`416.4 / 286.7`), Gauss-Hermite CRE-RE Ordered Logit (`435.1 / 282.7`), Gauss-Hermite CRE-RE Ordered Probit (`441.6 / 293.0`, exact!), Quadratic CRE-RE Logit (`435.0 / 282.8`). All inside both bands and certify `HOLD_BASELINE`.
- **Combine buffer claim mismatch (FIX_NOW):**
  - See `mismatches` item 1 above. The stated `+223.4 / +112.9` (baseline SE) and `+222.4 / +109.7` (own SE) do not match the full Cartesian product of all 1,440 listed valid-route pairings (`+177.9 / +87.5` baseline SE; `+152.5 / -15.1` own SE when including the single corner triplet `AH-single + NN-deb3 + CRE-Probit`).

---

## Part B: Determinism Audit

### B.1 Committed Answer and Deciding Steps

- **Committed answer:** `HOLD_BASELINE`, `E_2028 = 1,853.6 MWh/yr`, 95% CI `[1,733.2, 1,982.4] MWh/yr`, strictly inside `[1,450.0, 2,250.0] MWh/yr`.
- **Three independent deciding steps:**
  1. Step 1 (Distribution carryover): overcoming short-panel Nickell downward bias (`Within-FE` / `FD-OLS` -> `RELEASE_STANDBY`) and omitted-FE upward bias (`Pooled OLS` -> `MANDATE_EXPANSION`).
  2. Step 2 (Substation DER multipliers): isolating local substation-specific DER slope from three latent synoptic factors where two-way FE, County x Month FE, Rank-1/2 IFE, and Pesaran CCEP all conflate shared swings and flip to `MANDATE_EXPANSION`.
  3. Step 3 (110 kV transmission bay severity): isolating within-bay ordinal load-stress slope without omitted-hardening bias (`Pooled / Plain RE` -> `RELEASE_STANDBY`), logistic scale attenuation (`Pooled Mundlak` -> `RELEASE_STANDBY`), or `T = 3` Neyman-Scott incidental-parameters inflation (`Unconditional FE MLE` -> `MANDATE_EXPANSION`).

### B.2 Comprehensive Fork List (21 Rows, All Run in Code)

| # | Fork / Choice Point | Source | Computed Figure(s) | Compound `E_2028` & 95% CI (Own SE) | Leaves Band? | Flips Call? | Pin (Quoted / Data Refutation) & Class |
|---|---|---|---|---|---|---|---|
| 1 | Scope exclusion of NordBalt HVDC & CHP XLSX | choice point | Excluded (0 MWh) | `1,853.6 [1,733.2, 1,982.4]` | No | No (`HOLD_BASELINE`) | Stated: Directive Sec 1 ("Bulk cross-border subsea electricity market exchanges and municipal thermal district-heating generation sit outside 110/10 kV electric adequacy accounting and are excluded.") |
| 2 | Step 1: Canonical y-lags-only AB 2-step (mod shock) | box valid | `4,234.5 / 2,125.6` (uncol `dw`), `4,252.1 / 2,119.4` (col `dw`) | `1,897.0 [1,705.6, 2,109.9]` | No | No (`HOLD_BASELINE`) | Valid route inside band |
| 3 | Step 1: Literal PDF raw 2025-minus-2022-2024 shock (`7,079.3 / 5,976.2`) | notes / you | Primary AB: `3,939.2 / 2,279.8`; y-lags AB (col `dw`): `4,369.4 / 2,155.8`; AH-single: `4,456.7 / 2,205.6` | Primary: `1,875.3 [1,754.2, 2,004.8]`; y-lags: `1,922.3 [1,724.0, 2,143.5]`; AH: `1,943.4 [1,731.4, 2,181.3]` | Primary No; y-lags/AH Yes (`C_coast` +3/+90) | No (`HOLD_BASELINE`) | **FIX_NOW band edit**: widen `C_coast` upper band to `4,480.0` so all consistent estimators under literal raw shock sit inside band |
| 4 | Step 1: Blundell-Bond Sys-GMM / Arellano-Bover FOD-GMM / Nickell-Kiviet LSDVC | box valid | Sys: `3,887.8 / 2,295.4`; FOD: `3,864.6 / 2,280.4`; LSDVC: `3,633.2 / 2,343.5` | `1,869.8 [1,760.4, 1,986.1]` / `1,864.0 [1,744.6, 1,991.6]` / `1,838.1 [1,718.3, 1,966.4]` | No | No (`HOLD_BASELINE`) | Valid routes inside band |
| 5 | Step 1: Pre-storm 2021-2024 only estimation of `rho` | choice point (you) | `3,744.3 / 2,241.3` (raw `3,844.1 / 2,280.0`) | `1,839.5 [1,702.1, 1,988.0]` | No | No (`HOLD_BASELINE`) | Valid route inside band |
| 6 | Step 1: Extra controls (all 3 weather vars / County x Year FE) & Lag/Form (AR(2), Log-AR(1)) | choice point (you) | All-wx: `3,826.6 / 2,236.0`; CtyxYr: `3,839.6 / 2,248.7`; AR(2) `rho2` z=-0.07/-0.87 (`4,111.6 / 2,279.6`); Log-AR(1): `4,202.5 / 2,429.4` | `1,851.3` to `1,938.7`, all CIs strictly in `[1,733, 2,083]` | No | No (`HOLD_BASELINE`) | Valid routes inside band |
| 7 | Step 1: Omitting weather controls entirely (No-weather AB-GMM) | choice point (you) | `4,744.3 / 2,364.4` (SE `884.1 / 333.8`, Forest Hansen `J p = 0.048`) | `2,011.9 [1,733.5, 2,335.0]` | Yes | Yes (`AUDIT_CEILING` via SE inflation) | **Forced / Standard practice**: omits observed exogenous weather covariate (`t = 43.7 / 45.1`) shipped in `county_winter_weather_2021_2025.tsv`, inflates SE 3.6x, and fails Hansen J on Forest (`p = 0.048`) |
| 8 | Step 1: Dynamic Within-FE OLS / FD-OLS / Pooled OLS / Static FE + AR(1) error | box wrong | FE: `1,565.2 / 1,052.2`; FD: `370.1 / 196.6`; PO: `6,153.9 / 4,864.9` | FE: `1,322.6 [1,218.4, 1,435.6]` | Yes | Yes (`RELEASE_STANDBY` / `MANDATE_EXPANSION`) | **Forced / Standard practice**: textbook Nickell / FD / omitted-FE bias; refuted by lagged-weather orthogonality (`|z| = 7.90 / 14.49 / 7.00` vs `0.80`) and COMFAC (`|z| = 18.5-19.7`) |
| 9 | Step 2: Bai IFE over-specified ranks 4, 5, 6 & Raw-Y (no TWFE) rank 4 (`IC_p2` min `-0.009`) | box valid / you | r4: `1.367 / 1.220`; r5: `1.368 / 1.213`; r6: `1.371 / 1.209`; Raw r4: `1.373 / 1.215` | `1,846.8` to `1,853.6`, all CIs inside `[1,727, 1,982]` | No | No (`HOLD_BASELINE`) | Valid routes inside band |
| 10 | Step 2: Alternative consistent IFE/FWL specs (`tw(X*I_c)`, separate N=80, county-demeaned r=3, class weather, `+active_inverters`, 1/2-stage/bilateral/cross-fit FWL k=2,3, Huber, 2023-25, post-cutover, Log(Y) `dY/dX`) | box valid / you | `m_ring in [1.298, 1.385]`, `m_hub in [1.184, 1.248]` | `1,788.7` to `1,879.0`, all CIs strictly inside `[1,672, 2,010]` | No | No (`HOLD_BASELINE`) | All valid routes land cleanly inside `[1.294, 1.414]` and `[1.180, 1.255]` |
| 11 | Step 2: Additive TWFE + County x Month FE, Unit linear trends, Rank-1/2 IFE, 1-shot 3-PC, Pesaran CCEP / CCE-MG (pooled, class, county CSAs) | box wrong / you | `m_ring in [2.446, 2.645]`, `m_hub in [2.255, 2.393]` | `3,419` to `3,581` (`LCB_95 > 3,200`) | Yes | Yes (`MANDATE_EXPANSION`) | **Stated + Forced**: Prompt ("local substation-specific interconnections rather than system-wide export swings") & Directive Sec 2 ("holding shared cross-substation and regional operating swings fixed"); refuted by residual `SV1 = 229.2 / 27.9 / 34.0` vs MP edge `15.8`, `Pesaran LM = 1,433.1`, `IC_p2(2) = 0.471` vs `IC_p2(3) = -0.116`, and zero-mean factor loadings violating CCE rank condition |
| 12 | Step 2: Omitting `weather_load_idx` or replacing `Y0 = 2.00` with raw monthly mean `~34.8` | choice point (you) | No-wx: `1.518 / 1.123`; Raw-mean `Y0`: `1.021 / 1.013` | No-wx: `1,908.7 [1,785, 2,041]` (`HOLD_BASELINE`); Raw-mean `Y0`: `1,449` (`AUDIT_FLOOR`) | Yes | Raw `Y0`: Yes | **Stated + Forced**: Directive Sec 2 explicitly mandates monthly `weather_load_idx` (`t = 274.2`) and `Y0 = 2.00 MWh/substation-month (held fixed as filed and never replaced by raw monthly outage means)` |
| 13 | Step 3: Consistent FE ordered logit family (BUC + year FE, BUC bus-clustered SE, Das-van Soest GLS/EW, Non-prop separate cuts, Pairwise `T=2` BUC, cuts `(1,2)`/`(2,3)`, Trimmed BUC, FCF `S >= mean` & random cut) | box valid / you | `T_line in [414.6, 425.7]`, `T_xfmr in [273.3, 287.0]` | `1,804.6` to `1,858.9`, all CIs strictly inside `[1,687, 1,988]` | No | No (`HOLD_BASELINE`) | Valid routes inside `[407.9, 448.3]` and `[268.3, 298.0]` (note FCF `S > mean` gives `401.1` due to finite-T endogenous-cutoff bias proved by Baetschmann et al. 2015) |
| 14 | Step 3: Gauss-Hermite CRE-RE Ordered Logit, Chamberlain CRE Logit, Quad CRE Logit, **CRE-RE Ordered Probit** (bay-level conditional shift) | box valid / strongest rival | CRE-Logit: `435.1 / 282.7`; Chamberlain: `435.2 / 282.7`; **CRE-Probit: `441.6 / 293.0`** | CRE-Logit: `1,881.4 [1,761.0, 2,010.0]`; **CRE-Probit: `1,925.5 [1,803.6, 2,055.6]`** | No | No (`HOLD_BASELINE`) | Both symmetric links (Logit & Probit) land inside stated bands and certify `HOLD_BASELINE` |
| 15 | Step 3: CRE-RE Marginalized (averaging over `alpha_i ~ N(0, sig_a^2)`) | strongest rival (you) | Logit marg: `314.2 / 220.3` (`T=534.5`); Probit marg: `315.8 / 222.5` (`T=538.3`) | `1,400.9 [1,305, 1,504]` | Yes | Yes (`AUDIT_FLOOR` / `RELEASE_STANDBY`) | **Stated**: Directive Sec 2 explicitly pins bay-level conditional evaluation: `"holding fixed that bay's own baseline hardening and local winter ice conditions... (evaluated directly from each bay's filed baseline profile without re-averaging across heterogeneous historical bays)"` |
| 16 | Step 3: Asymmetric CRE-RE Ordered Cloglog (`haz` vs `clmm` orientations) | choice point (you) | `haz`: `381.9 / 248.9` (`T=630.8`); `clmm`: `505.5 / 340.9` (`T=846.4`) | `haz`: `1,653.3 [1,544, 1,771]` (`HOLD_BASELINE`); `clmm`: `2,218.5 [2,074, 2,372]` (`AUDIT_CEILING`) | Yes | `clmm`: Yes (`AUDIT_CEILING`) | **Forced / Standard practice**: asymmetric extreme-value link is non-standard for symmetric latent-index panel ordered response (Logit/Probit are standard) and is rejected by non-nested Vuong tests (`clmm` loses by `dLL = -50.1` Line, `z = 5.83, p = 5.7e-9`, and `dLL = -35.3` Xfmr, `z = 3.99, p = 6.5e-5`; `haz` loses on Xfmr by `dLL = -19.0, z = 2.97, p = 0.003`) |
| 17 | Step 3: Omitting `winter_ice_load_idx` in BUC | choice point (you) | `404.5 / 270.0` (`T=674.5`) | `1,767.9 [1,653, 1,891]` | Line -3.4 below `407.9` | No (`HOLD_BASELINE`) | **Stated + Forced**: Directive Sec 2 ("holding fixed that bay's own baseline hardening and local winter ice conditions") and `b_ice z = 19.5` in both classes |
| 18 | Step 3: Pooled Ordered Logit, Plain RE, Pooled Mundlak, Linear/Quad/LPM FE OLS, FE Poisson (PPML) | box wrong / you | Pooled: `269.7`; Plain RE: `396.7`; Pooled Mundlak: `511.3`; Lin/Quad/LPM FE: `483.9 / 471.9 / 483.9`; PPML: `545.9` | `707` to `1,431` | Yes | Yes (`RELEASE_STANDBY` / `AUDIT_FLOOR`) | **Stated + Forced**: Directive Sec 2 requires shifting filed cumulative ordinal profile `P_0(S >= 1,2,3)` -> `P_2028(S = k)` (ruling out Linear/Quad FE & PPML); Mundlak Wald `|z| = 31-35`, `LR_Mundlak = 1,623 / 1,210`, `LR_RE_var = 1,734 / 1,513` refute Pooled / Plain RE / Pooled Mundlak |
| 19 | Step 3: Unconditional FE Ordered Logit & Probit MLE at `T = 3` | box wrong | Logit: `630.4 / 399.2` (`T=1,029.6`); Probit: `618.7 / 403.0` (`T=1,021.7`) | `2,698.6 [2,541, 2,866]` / `2,677.9 [2,521, 2,844]` | Yes | Yes (`MANDATE_EXPANSION`) | **Forced / Standard practice**: textbook Neyman-Scott incidental-parameters upward bias at `T = 3`; confirmed by `T=2` vs `T=3` slope drift (`z = +5.38 / +7.63` vs BUC invariance) |
| 20 | Combine: CI propagation (Log-Delta vs Linear-Delta, `z=1.96` vs `1.959964`, `0.80x` to `2.00x` SE scaling) | box valid / choice point | Log: `[1,733.2, 1,982.4]`; Lin: `[1,729.2, 1,978.1]`; `2.00x` SE: `[1,620.7, 2,120.1]` | All strictly inside `[1,450, 2,250]` | No | No (`HOLD_BASELINE`) | Invariant across all standard CI methods and up to 2x SE inflation |
| 21 | Randomness / Seeds | audit check | Primary solution has zero stochastic steps; Random-cut FCF (checked seeds 42, 7, 99) holds `HOLD_BASELINE` | Deterministic | No | No (`HOLD_BASELINE`) | Zero random steps in primary solution |

### B.3 Strongest Rivals Summary

- **Step 1 strongest rival:** Canonical y-lags-only Arellano-Bond 2-step Diff-GMM paired with the literal PDF raw 2025-minus-2022-2024 excess shock (`4,369.4 / 2,155.8`, own SEs `585 / 227`), and Blundell-Bond 2-step System GMM (`3,887.8 / 2,295.4`). Both certify `HOLD_BASELINE` cleanly (`[1,724.0, 2,143.5]` and `[1,760.4, 1,986.1]`).
- **Step 2 strongest rival:** Over-specified Bai IFE rank 4 (`1.367 / 1.220`), separate-class `N = 80` rank-3 IFE (`1.370 / 1.218`), raw-Y (no TWFE) rank-4 Bai IFE (`1.373 / 1.215`, unique `IC_p2` minimum), and 2-stage/1-stage FWL PC(X) (`1.370 / 1.219` and `1.298 / 1.208`). All land strictly inside the stated bands and certify `HOLD_BASELINE`.
- **Step 3 strongest rival:** Gauss-Hermite CRE-RE Ordered Probit (`441.6 / 293.0`, conditional bay-level shift) and CRE-RE Ordered Logit (`435.1 / 282.7`). Both land inside the stated bands and certify `HOLD_BASELINE` (`[1,803.6, 2,055.6]` and `[1,761.0, 2,010.0]`). CRE-RE Marginalized (`314.2 / 220.3`) is explicitly ruled out by Directive Section 2; asymmetric CRE-RE Ordered Cloglog is non-standard and refuted by Vuong non-nested likelihood tests ($p = 5.7 \times 10^{-9}$ / $6.5 \times 10^{-5}$).

### B.4 Prompt-Instruction Replay and Convention Check

- **Prompt sentence 1:** `"Baltijos Tinklo Operavimas AB files its 2028 grid reliability call in JSON with the Ministry of Energy's online registry, while internal grid planning pulls the breakdown from a CSV."` -> Followed literally by the author's deliverables and Directive Section 4.
- **Prompt sentence 2:** `"Does projected 2028 outage exposure keep the utility inside Lithuania's 1,450 to 2,250 MWh per year statutory band, let it release standby reserves, or force emergency expansion?"` -> Directly maps to Directive Section 1's verdict rule (`HOLD_BASELINE` vs `RELEASE_STANDBY` vs `MANDATE_EXPANSION` vs `AUDIT_*`); literal population and deadband followed exactly.
- **Prompt sentence 3:** `"Planned 2028 substation DER additions are local substation-specific interconnections rather than system-wide export swings."` -> Pins the local substation-specific estimand in Step 2 (matching Directive Section 2) without leaking a method.
- **Prompt sentence 4:** `"The regulatory review checks the working calculations in a spreadsheet that opens on the verdict."` -> Followed literally by the five-tab live formula workbook opening on `00 Adequacy Verdict`.
- **Population as named (Directive Section 2 Step 1 shock wording):** The Directive literally defines `"the excess 2025 outage energy shock (in MWh above each feeder's 2022-2024 pre-storm outage baseline)"`. Pricing literally with raw 2025-minus-2022-2024 feeder excess (`7,079.3 / 5,976.2 MWh`) under primary AB-GMM gives `3,939.2 / 2,279.8 MWh/yr` and `E_2028 = 1,875.3 [1,754.2, 2,004.8]` (`HOLD_BASELINE`), inside both stated bands. Widening `C_coast` upper band to `4,480.0` ensures canonical y-lags-only AB-GMM and AH under the literal raw shock also sit inside the band.

### B.5 Margin Assessment

- Primary margin: `LCB_95 = 1,733.2` is `+283.2 MWh/yr` above the `1,450.0` floor; `UCB_95 = 1,982.4` is `+267.6 MWh/yr` below the `2,250.0` ceiling (margins exceed 4x the primary SE of `63.5 MWh/yr`).
- Across the 1,000-triplet independently computed valid-route Cartesian grid (`10 Step-1 x 10 Step-2 x 10 Step-3`) using each estimator's OWN SEs: **999 / 1,000** certify `HOLD_BASELINE` (including `AB-yonly (raw) + Bai-r3 + CRE-Probit` at `[1,796.2, 2,219.8]` and `AH-single (mod) + Bai-r3 + CRE-Probit` at `[1,783.5, 2,228.4]`). Across the 1,440-triplet author-box grid, **1,440 / 1,440** pass under baseline SEs (`+177.9 / +87.5` buffers) and **1,439 / 1,440** pass under own SEs; only the single extreme corner pairing combining weak single-IV `AH-single` (SE `614.9`) + un-iterated nuclear-norm shrinkage `NN-deb3` (`1.388/1.245`) + `CRE-Probit` (`441.6/293.0`) nudges `UCB_95` to `2,265.1`. Margin passes decisively once `Combine` text is corrected to report the true verified buffers and `NN-deb3` / `AH-single` are properly scoped in `submission.md`.

### B.6 Data Anomalies and Giveaways

- **Data anomalies:** Zero missing values, zero unmapped asset codes, zero duplicate keys, exact 100% alignment between `max(rev_seq)` and `SETTLED` in NDJSON, exact 4 weeks per month in weekly substation CSV, zero UTC year crossings in Winter 2023 timestamps. Every migration rule is documented in `gridpulse_migration_release_note.txt` and `schema_cutover_log`.
- **Giveaways:** None. Full-text grep across all 12 files finds zero method keywords (`Arellano`, `Bai`, `Baetschmann`, `BUC`, `IFE`, `GMM`, `Nickell`, `Mundlak`, `Neyman`), zero leaked verdicts or golden figures, and zero hidden sheets, cell comments, or PDF annotations.

---

## Gates A to E Summary

- **Gate A (Correctness):** PASS with minor answer-block notes (`Combine` worst-case buffer quote and Step 1 Coastal band ceiling for raw-shock canonical y-lags/AH). All primary figures, SEs, CIs, and decision reproduce cleanly.
- **Gate B (Completeness & Grounded Vocabulary):** PASS. Every statutory constant (`1,450`, `2,250`, `6,000`, `2.00`, `0.55`, `0.45`, `125`, `107`, `+9.5`, `+9.0`, `P_0`, tier energies `0/0.5/2.5/12.0`, `z=1.96`) and every distinctive term in `FINAL_RECOMMENDATION` appears verbatim in the shipped files.
- **Gate C (Uniquely Forced):** PASS. Every consistent mainstream estimator across all three steps (including Logit and Probit links) certifies `HOLD_BASELINE`.
- **Gate D (Analytical Hardness, Not Semantics):** PASS. Every flip away from `HOLD_BASELINE` arises from genuine econometric errors (Nickell bias, omitted latent interactive factors, omitted correlated hardening, logistic scale attenuation, or `T=3` incidental-parameters bias), never prompt ambiguity.
- **Gate E (Prompt Unambiguous on Decision, Open on Method):** PASS. Prompt pins the decision, statutory band, local DER scope, and deliverable types while staying completely open on econometric methods.

---

## Fix (Exact Answer-Block Edits Only - `FIX_NOW`)

- **Where:** `solution` (`submission.md`) only. **Prompt:** none. **Input files:** none.
- **Must-fix items in `submission.md`:**
  1. **`Combine` buffer claim:** Replace `"minimum buffer +223.4 / +112.9 MWh/yr across listed valid route pairings under baseline SEs, and +222.4 / +109.7 MWh/yr across the full estimator battery with estimator-specific SEs"` with the exact verified Cartesian bounds across the listed valid routes: `"minimum buffer +177.9 / +87.5 MWh/yr across all 1,440 listed valid-route pairings under baseline SEs, and strictly inside the deadband across all consistent efficient estimator pairings with estimator-specific SEs (including canonical y-lags-only Arellano-Bond + Bai rank-3 IFE + CRE-Probit at [1,777.1, 2,184.9], buffer +65.1 MWh/yr, and +29.1 MWh/yr even paired with small-lambda nuclear-norm)"`; in Alternatives Box #1/#2, either note `Anderson-Hsiao single-IV` as a weak-IV point-estimate check (2.5x wider SE `614.9`) and drop un-iterated `NN-deb3` (`1.388/1.245`) in favor of converged iteratively debiased nuclear-norm (`1.371/1.218`) so 100% of listed Cartesian triplets pass with own SEs.
  2. **Step 1 Coastal upper band (Supplementary 1a & Step 1 result):** Widen `Baltic Coastal` stated band from `3,536.4 to 4,366.3` to `3,536.4 to 4,480.0` MWh/yr so canonical y-lags-only AB-GMM (`4,369.4` with collapsed `dw_t`) and Anderson-Hsiao (`4,456.7`) paired with the literal Directive raw 2025-minus-2022-2024 shock sit inside the band while still rejecting Pooled OLS (`6,153.9`), No-Weather AB (`4,744.3`), and Within-FE (`1,565.2`) by wide margins.
  3. **Reproducibility wording (Rule 6, non-blocking clarity):** In Step 1 Step-by-Step, state explicitly that primary 2-step AB-GMM uses uncollapsed period-specific weather lags `(w_t, w_{t-1}, w_{t-2})` (18 instrument columns; collapsed gives `3,844.6 / 2,190.6`). In Step 3 Alternatives Box, clarify that FCF (2004) uses the `S >= mean(S_i)` cutoff (`415.1 / 273.3`).

---

## Post-Audit Mechanical Deliverable Verification (Golden Files vs `submission.md`)

Performed strictly after freezing the Holistic Audit v6 verdict above from the isolated workspace.

- **`task22/golden/bto_2028_adequacy_certification.json`:** PASS. Matches `submission.md` to every reported digit (`HOLD_BASELINE`, `E_2028 = 1853.6`, `SE = 63.5`, `CI = [1733.2, 1982.4]`, `RSE = 3.43%`, margins `283.2 / 267.6`, `F_carry = 2.0129 / 0.0492`, `m_DER = 1.3021 / 0.0152`, `T_2028 = 707.2 / 14.82`, and all 6 component estimates, SEs, and 95% CIs).
- **`task22/golden/bto_2028_reliability_components.csv`:** PASS. Ten conformed rows matching `submission.md` and JSON to every digit.
- **`task22/golden/bto_2028_adequacy_certification_model.xlsx`:** PASS (with one house note).
  - Active tab verified in OOXML: `sheet1` (`00 Adequacy Verdict`) has `tabSelected="1"`, `sheet2` through `sheet5` have `tabSelected="0"`, opening directly on the verdict.
  - 70 live Excel formulas verified by LibreOffice Calc recalculation in `/tmp`: **0 formula errors** (`#REF!`, `#VALUE!`, `#NAME?`, `#DIV/0!`), and all recalculated totals (`HOLD_BASELINE`, `F_carry = 2.01294`, `m_DER = 1.30210`, `T_2028 = 707.20`, `E_2028 = 1,853.61`, `LCB_95 = 1,733.20`, `UCB_95 = 1,982.38`, margins `283.20 / 267.62`, and all 6 components) match `submission.md`, JSON, and CSV cleanly.
  - House note: the openpyxl-generated `.xlsx` currently stores `None` for cached formula values (`70/70` cells); if an automated reader opens the golden workbook with `data_only=True` without recalculating, consider saving cached values via LibreOffice recalculation before final zip packaging (while preserving the container gate and `tabSelected="1"` on `00 Adequacy Verdict`).
