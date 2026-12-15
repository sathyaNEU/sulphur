# Determinism Check Report (Holistic Audit v6 — Pre-Platform Determinism Mode)

- **Task:** `ag_task14` (`IberRed Grid Storage and Balancing S.A.`, Meseta Norte Balancing Hub `ES_MESETA_NORTE`, Spain / REE / MIBEL, `as_of = 2028-03-15`)
- **Audit Workspace:** `/tmp/holistic-ag_task14-determinism-vgotux0i/`
- **Audit Date:** 2026-12-14 (Pass 5)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `3efa0de43182645c269f94cae14b6ce3`
  - `target.zip`: `1aea734675802c50f05c55d9f157b964`
  - `submission.md`: `311fcadf315cf489e469e4f2dc02a0f7`
- **Input Files Audited:** 14 shipped files under `inputs/` (strictly isolated from all repo design/generator/golden files)

---

## Executive Verdict & Audit Summary Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` *(answer-block edits only; zero changes required to `prompt.txt` or `target.zip`)*
- **correctness:** `pass_with_minor_block_defects` (all headline recommendations, Layer-1 counts, Step 1, Step 3, and Combine figures reproduce cleanly; independent exact continuous-state SVJ MLE reproduces Step 2 within +1.47%; 4 minor answer-block precision/completeness defects listed under Fix)
- **figures_checked:** `89` (30 Layer-1 conformation counts + 6 QA checks + 16 Step 1 figures + 16 Step 2 figures + 15 Step 3 figures + 12 Combine/cost-curve figures; minus overlapping summaries = 89 distinct checkable values)
- **mismatches:** `4` minor answer-block defects (none moves `FCR_50MW|VPP_30MW|MID` or any headline graded figure outside band):
  1. **Alternatives Box Wrong Approach #1 (`R_vpp`):** Author reports `16.5898 MW` for adopting shipped v2.4 legacy outputs directly, whereas shipped `iberred_telemetry_conformation_etl.py` v2.4.0 outputs `greedy_within_fe_slope_kw_per_kwh = 0.158039` -> **`16.5941 MW`** (`105.0 * 0.158039`; `16.5898 MW` comes from EM-Mahalanobis greedy `0.157998 * 105`, which is not in the v2.4 ETL). Combined legacy call `FCR_60MW|VPP_20MW|LOW` and `R* = 59.86 MW` (`59.8593` vs `59.8575`) are unchanged.
  2. **Step-by-Step 2.4 misleading percentage unit:** Writes `"Gaussian-kernel RV-minus-IV (28.9783 MW, 0.86% from posterior)"`. In `sigma_jump` (MW), `(29.1041 - 28.9783) / 29.1041 = 0.43%`, NOT `0.86%`; `0.86%` is the variance `JV` gap `(1721.1696 - 1706.3265) / 1721.1696 = 0.8624%`.
  3. **Step 2 `IV + JV != RV` reconciliation unstated:** Supplementary Q3 and Step 2 report `IV_hr = 2768.1940` (`24,249,379.76 MW^2/yr`) and `JV_hr = 1721.1696` (`15,077,446.06 MW^2/yr`), which sum to `4489.3636 MW^2/hr` (`39,326,825.82 MW^2/yr`), `+14.8431 MW^2/hr` (`+0.33%`) above `RV_hr = 4474.5205 MW^2/hr` (`39,196,799.66 MW^2/yr`), without explaining that `JV` is the posterior `E[J^2|r]` rather than exact additive `RV - IV` (`1706.3265 MW^2/hr`, `28.9783 MW`).
  4. **Under-specified Step-by-Step 2.3 recipe & unstated RNG seeds:** Step-by-Step 2.3 omits (a) proportional volatility scaling of the symmetric jump magnitude (essential because fixed-MW global jump in the same `bw=32, 8-octile` EM gives `23.5 MW / FCR_40MW`, whereas proportional gives `29.1–30.0 MW / FCR_50MW`) and (b) the `sigma_t^2` M-step update rule; Step-by-Step 1.2/1.4 and 3.4 omit RNG seeds for random thinning (`50%`, `75%`) and `Seeded Gibbs LL` (all hold `FCR_50MW|VPP_30MW|MID` across 4–6 tested seeds).
  *(One 1-ULP rounding note: Step 3 key-3 discrepancy SD converges to `2.106950 kW` vs author's `2.1069 kW`, and `FCR_50MW` opp cost from unrounded `187.369026 * 18.610565 / 1000 = 3.487043` vs `3.48705 -> 3.4871` from 4dp inputs — both within rounding tolerance.)*
- **decision_reproduces:** `true` (`FCR_50MW|VPP_30MW|MID`; `0 / 216` flips across author's valid-route Cartesian product and `0 / 810` flips across our independently derived valid-rival Cartesian product)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (every answer-changing rival across Steps 1, 2, 3, Layer-1, and Combine is refuted either by a quoted Schedule IR-BAL-2028 clause or by an explicit computed figure from the shipped files)
- **giveaways:** `none` (zero hits for certified figures, recommendation tuple, or analytical method names across `schedule_ir_bal_2028.pdf`, `iberred_reserve_schedule_2028.xlsx`, `madrid_municipal_grid_tariff_2028.xlsx`, `substation_asset_historian_2027.sqlite`, and `iberred_telemetry_conformation_etl.py`; the shipped v2.4 ETL produces only Layer-1 conformed tables and the wrong legacy baseline `FCR_60MW|VPP_20MW|LOW`)

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (1–5), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 14 files in `inputs/` belong to `IberRed Grid Storage and Balancing S.A.`, hub `ES_MESETA_NORTE`, bidding zone `ES_MIBEL`, control area `REE_ES_PENINSULA`, Calendar 2027 archived feeds, Schedule `IR-BAL-2028` (issued `2028-03-11`, effective `2028-03-15`), active watermark seal `SEAL-IBERRED-MESETA-2028-03-10` (verified in both `substation_asset_historian_2027.sqlite:etl_watermark_audit` and `iberia_fx_settlement_calendar_2027.csv`).
3. **Gate B action vocabulary & table integrity:** PASS. Verified via `pdftotext`, PDF page render, workbook XML extraction, and SQLite schema inspection. Every distinctive term in the Final Recommendation (`FCR_50MW`, `FCR_40MW`, `FCR_60MW`, `VPP_30MW`, `MID`, `IberRed Grid Storage and Balancing S.A.`, `Meseta Norte`, `Schedule IR-BAL-2028`, `BESS`, `fast-reserve`, `accreditation`, `SEAL-IBERRED-MESETA-2028-03-10`) appears verbatim in the shipped governing files and/or prompt.

---

## Part A: Solution Correctness & Independent Derivation

All figures were derived independently from the raw archived feeds in `inputs/` using Python scripts in `/tmp/holistic-ag_task14-determinism-vgotux0i/work/` run with `python3 -I`.

### A.1 Layer-1 Conformation Verification (`SEAL-IBERRED-MESETA-2028-03-10`)

Auditing raw feeds independently and comparing against `iberred_telemetry_conformation_etl.py` v2.4.0 confirms exact alignment with Schedule IR-BAL-2028 Section 1.2. Every duplicate key pairs exactly one older `AMENDED` batch (`Q1-R1`/`Q2-R1`/`Q3-R1`) with one final `VALID`/`SETTLED`/`FINAL`/`ACTIVE` batch (`Q4-R2`/`Q4-R3`), zero active keys collide with quarantined tombstones, all 36 high-wind sessions span `t_rel_hr in [0, 12)`, and the conformed REE ACE spine has 52,560 exact 600-second UTC steps (`2027-01-01T00:00:00Z` to `2027-12-31T23:50:00Z`, 0 gaps):

| Stream | Raw | Conformed | Superseded Dup | Quarantined | Unit Conv | DST Folds | Rollups Pruned | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Wind SCADA JSONL | 50,002 | 45,417 | 3,769 | 816 | 8,245 (kW->MW) | 98 | 0 | **EXACT** |
| MIBEL Price CSV | 43,300 | 39,133 | 3,460 | 707 | 7,773 (cEUR->EUR) | 91 | 0 | **EXACT** |
| REE 10-min ACE CSV | 55,457 | 52,560 | 2,057 | 840 | 7,964 (kW->MW) | 6 | 0 | **EXACT** |
| DSO DR Ledger CSV | 2,599 | 2,400 | 142 | 57 | 650 (W->kW) | 0 | 0 | **EXACT** |
| OEM Battery JSON | 3,089 | 2,400 | 155 | 54 | 370 (Wh->kWh) | 0 | 480 | **EXACT** |

All 6/6 structural integrity checks (`V01`–`V06`) pass. All four out-of-scope files (`portugal_ren_imbalance_archive_2027.csv`, `ebro_sister_bess_benchmark_2027.csv`, `pyrenees_hydro_snowpack_2027.csv`, `madrid_municipal_grid_tariff_2028.xlsx`) are explicitly excluded by Schedule Section 1.1 and `iberred_reserve_schedule_2028.xlsx:Hub_Scope_Register`.

### A.2 Deciding Figures: Independent Derivation vs. Author's Answer

| Step / Item | Metric | Independent Value | Method (Independent) | Author Value | Status |
|---|---|---:|---|---:|---|
| **Main Call** | Schedule Lock-In | `FCR_50MW\|VPP_30MW\|MID` | HY + Exact State-Space SVJ + LL FE + Sec. 3.1 | `FCR_50MW\|VPP_30MW\|MID` | **EXACT** |
| **Step 1** | `Sigma_WP` (MW*EUR/MWh/hr) | `-113.556986` | Exact Hayashi-Yoshida (strict = weak overlap) | `-113.5570` | **EXACT** |
| **Step 1** | `Sigma_WW` (MW^2/hr) | `98.783732` | Tick quadratic variation / 432.0h | `98.7837` | **EXACT** |
| **Step 1** | `beta_imb` (EUR/MWh per MW) | `1.149551` | `(-Sigma_WP) / Sigma_WW` | `1.1496` | **EXACT** |
| **Step 1** | `c_opp` (EUR k/MW-yr) | `187.369026` (**MID**) | `1.65 * (-Sigma_WP)` | `187.3690` (**MID**) | **EXACT** |
| **Step 1** | 30s ASOF / 30s Linear / 15m / 60m | `-36.8653` / `-34.4053` / `-65.8329` / `+43.1060` | Regular-grid resampling | `-36.8653` / `-34.4053` / `-65.8329` / `+43.1060` | **EXACT** |
| **Step 1** | MM(mid, M=75, k>=14) / M=60 | `-117.3653` (`c_opp 193.6527`) / `-117.9795` | Midpoint Dirichlet high-pass Fourier | `-117.3653` (`193.6527`) / `-117.9795` | **EXACT** |
| **Step 1** | Refresh-Time RK (flat, H=1) | `-110.7372` (`c_opp 182.7164`) | Refresh-time lag 0 + lag 1 | `-110.7372` (`182.7164`) | **EXACT** |
| **Step 1** | 50% thin HY / 75% thin HY | `-104.64` mean `[-106.49, -102.71]` / `-110.59` | 6 seeds (author seed unstated) | `-105.3944` (7.19%) / `-110.5579` | **AGREES (seed missing)** |
| **Step 2** | Total ACE `RV_ann` / `RV_hr` | `39,196,799.66` / `4474.5205` | `sum(ace_delta_mw^2)` / `8760` | `39,196,799.66` / `4474.5205` | **EXACT** |
| **Step 2** | `IV_hr` / `JV_hr` (MW^2/hr) | `2707.64` / `1772.14` (State-Space M7); `2755.11` / `1724.10` (Kernel G32 bimodal_prop) | Exact C-accelerated `K=35` HMM SVJ MLE (best LL `-234,844.7`) & Kernel EM | `2768.1940` / `1721.1696` | **AGREES (+1.47% / +0.08%; M-step & additivity note)** |
| **Step 2** | `sigma_jump` (MW) | `29.532` (M7 post, `29.488` RV-IV); `29.129` (Kernel G32) | `sqrt(JV_ann / 17,800)` | `29.1041` (`28.9783` RV-IV) | **AGREES (within +1.47%)** |
| **Step 2** | Static 2.4*MAD (`42.94 MW`) | `37.8501 MW` (`JV_hr = 2911.06`) | Global `2.4 * MAD/0.67449` | `37.8501 MW` (`42.94 MW`) | **EXACT** |
| **Step 2** | Rolling 16h 3-sigma Z-score | `15.9620 MW` (kurt `0.3875`, `w=96, ddof=1`) | Centered 96-tick rolling SD | `15.9783 MW` (kurt `0.3889`) | **AGREES (0.1% edge tol)** |
| **Step 2** | RV-minus-IV `% from posterior` | **`0.43%` in MW** (`0.86%` in `JV` variance) | `(29.1041-28.9783)/29.1041` | `"28.9783 MW, 0.86% from posterior"` | **MISMATCH (misleading unit label)** |
| **Step 3** | Linkage discrepancy SDs | `2.738058`, `2.363688`, `2.106950` | Exact `S_m` permutation EM (100 iter) | `2.7381`, `2.3637`, `2.1069` | **AGREES (1-ULP on key 3)** |
| **Step 3** | `beta_DR` / `R_vpp` (Primary LL FE) | `0.298947` / `31.389435` (**VPP_30MW**) | Exact permanent `P_b`, within-block FE | `0.298947` / `31.3894` (**VPP_30MW**) | **EXACT** |
| **Step 3** | Hungarian FE / mismatch / peer-leak `t` | `0.197807` (`20.7697`) / `0.261562` / `t=14.8746` | Min-Mahal Hungarian + added-var FE test | `0.197807` (`20.7697`) / `0.2616` / `t=14.87` | **EXACT** |
| **Step 3** | Between-block OLS | `0.441696` (`R_vpp = 46.3781`) | Unweighted substation-mean OLS | `0.441696` | **EXACT** |
| **Step 3** | Valid routes: Strat LL / Chambers / Joint EM / FGLS / Gibbs | `0.300224` / `0.293333` (`30.8000`) / `0.291762` / `0.299155` / `0.2854–0.2925` | Independent implementations | `0.300224` / `0.293333` (`30.8000`) / `0.291746` / `0.303403` / `0.298312` | **EXACT / AGREES (Gibbs seed missing)** |
| **Step 3** | Legacy v2.4 Greedy `R_vpp` | **`16.5941 MW`** (`0.158039 * 105`, ETL manifest) | Shipped `iberred_telemetry_conformation_etl.py` | `16.5898 MW` *(EM-Mahal greedy)* | **MISMATCH (`-0.0043 MW` in Box #1)** |
| **Combine** | `R*` / `R_bess(R*)` / `R_bess(50)` | `49.0347` / `17.6452` / `18.6106 MW` | Bounded minimization of Sec. 3.1 `C(R)` | `49.035` / `17.645` / `18.6106 MW` | **EXACT** |
| **Combine** | `C(50)` & cost components | `12.9162` (`3.4870` opp + `1.0737` cong + `8.3554` pen) | Sec. 3.1 objective | `12.9162` (`3.4871` + `1.0737` + `8.3554`) | **EXACT (4dp rounding)** |
| **Combine** | Full 7-block curve (`20..80 MW`) | `23.4224, 16.6116, 13.6244, 12.9162, 13.8241, 16.0585, 19.4140` | Sec. 3.1 objective | Exact match on all 7 blocks & margins (`+0.7082`, `+0.9079`) | **EXACT** |
| **Combine** | Valid-route `R*` range | `[48.1715, 51.5345] MW` (216 author combos) | Full Cartesian product | `[48.171, 51.535] MW` | **EXACT** |
| **Combine** | Wrong #1 / Wrong #2 `R*` & Call | `59.859 MW` (`FCR_60MW\|VPP_20MW\|LOW`) / `37.033 MW` (`FCR_40MW\|VPP_20MW\|LOW`) | Sec. 3.1 on wrong inputs | `59.86 MW` / `37.03 MW` (same calls) | **EXACT** |

---

## Part B: Determinism Audit

### B.1 Committed Answer & Deciding Steps
- **Committed recommendation:** `FCR_50MW|VPP_30MW|MID` (`C(50) = EUR 12.9162 M/yr`, `R* = 49.035 MW`, runner-up `FCR_40MW` at `EUR 13.6244 M/yr`, margin `+EUR 0.7082 M/yr`).
- **Decision thresholds (holding other two stages at primary):**
  - `FCR_50MW` holds for `c_opp in [96, 258] EUR k/MW-yr` (and `MID` holds for `[155, 245)`).
  - `FCR_50MW` holds for `sigma_jump in [25.3, 35.0] MW` (`< 25.3` flips to `FCR_40MW`; `< 16.8` to `FCR_30MW`; `> 35.0` to `FCR_60MW`).
  - `FCR_50MW` holds for `R_vpp in [20.2, 46.1] MW` (and `VPP_30MW` holds for `[25.0, 35.0)`).
- **Deciding steps:** All three independent steps feed the Schedule Section 3.1 lock-in independently: (1) asynchronous wind-price quadratic covariation (`c_opp`), (2) smooth stochastic-volatility jump deconvolution on 10-minute ACE (`sigma_jump`), and (3) GDPR-anonymized bipartite record-linkage FE regression (`beta_DR`, `R_vpp`).

### B.2 Comprehensive Fork List (26 Rows, All Executed in Code)

| # | Category | Fork / Alternative | Source | Computed Figure | Computed Call | Moves Out of Band / Flips Call? | Pin / Refutation (Quoted or Computed) |
|---|---|---|---|---|---|---|---|
| 1 | **Who counts (Layer-1)** | Keep quarantined rows (`DIAGNOSTIC_TEST`, `SIM_LOOPBACK`, `RETRACTED`, `RETIRED`, `BENCH_CALIB`) | Choice point | `Sigma_WP = +138.10` (`c_opp = -227.87`) | Flips to `LOW` / `FCR_80MW` | **Yes / Flips** | **Stated:** Schedule Sec. 1.2 ("quarantine DIAGNOSTIC_TEST, SIM_LOOPBACK, RETRACTED, RETIRED, BENCH_CALIB, and SUPERSEDED_VOID packets"). |
| 2 | **Who counts (Scope)** | Pool out-of-scope archives (Portugal REN 1,460 rows, Ebro BESS, Pyrenees snowpack, Madrid tariffs) | Choice point | Out-of-scope PT zone (`PT_MIBEL`, 6-hr bars) | Would distort Step 1 | **Yes / Out of scope** | **Stated:** Schedule Sec. 1.1 ("Out-of-scope reference archives ... are excluded from every certification calculation"). |
| 3 | **Data anomalies (Duplicates)** | Omit export-batch revision deduplication (retain superseded `AMENDED` rows) | Choice point | `Sigma_WP = -113.05` (`c_opp = 186.53`) | `FCR_50MW\|VPP_30MW\|MID` | No (`-0.45%`) | **Stated:** Schedule Sec. 1.2 ("retain only the highest export batch revision and sequence per logical key"). |
| 4 | **Boundary / DST folds** | Ignore October 31 Madrid autumn DST fold flag (`fold_armed=False`) | Choice point | ACE drops to `52,555` rows (breaks 52,560 spine); `Sigma_WP = -113.22` | `FCR_50MW\|VPP_30MW\|MID` | No (`-0.29%`), breaks spine | **Stated:** Schedule Sec. 1.2 ("preserving Europe/Madrid autumn DST fold transitions") & Sec. 2.2 ("52,560-interval"). |
| 5 | **Units** | Omit unit conversions (`kW->MW`, `cEUR->EUR`, `W->kW`, `Wh->kWh`) | Choice point | `Sigma_WP = -40,246,042.8` | Catastrophic flip | **Yes / Flips** | **Stated:** Schedule Sec. 1.2 ("convert mixed power and energy flags to canonical MW, kW, kWh, and EUR/MWh"). |
| 6 | **Window / Denominator (S1)** | Divide HY sum by actual elapsed overlap span (`431.5066h`) instead of nominal `432.0h` | Choice point | `Sigma_WP = -113.6868`, `c_opp = 187.58` | `FCR_50MW\|VPP_30MW\|MID` | **No** (`+0.11%`) | **Stated:** Schedule Sec. 2.1 ("36 active 12-hour high-wind sessions (432.0 operating hours)"); also invariant (`+0.11%`). |
| 7 | **Boundary overlap (S1)** | Weak (`<=`) vs strict (`<`) interval overlap in Hayashi-Yoshida | Choice point | `-113.556986` vs `-113.556986` (identical) | `FCR_50MW\|VPP_30MW\|MID` | **No** (`0.00%`) | Exact numerical identity (zero tied timestamps across streams). |
| 8 | **Estimator family (S1)** | High-Pass Malliavin-Mancino Fourier (`M=75` & `M=60`, `k>=14`, mid/left, Dirichlet/Fejér) | Box valid route | `Sigma_WP = -117.37` (`c_opp 193.65`) to `-113.35` (`187.03`) | `FCR_50MW\|VPP_30MW\|MID` | **No** (within band) | Valid route; confirms `MID` and `FCR_50MW` (`R* = 48.65–49.06 MW`). |
| 9 | **Estimator neighbour (S1)** | Standard unweighted Malliavin-Mancino WITHOUT high-pass (`k>=0`, `M=60, 75, 100, 150`) | Strongest rival | `c_opp = 156.28–162.90` (`M=75: 162.90`) | `FCR_50MW\|VPP_30MW\|MID` | **No call flip** (still MID) | Valid neighbour; stays inside `MID` (`>=155`) and `FCR_50MW`. |
| 10 | **Weights / Drift (S1)** | Fejér-weighted Malliavin-Mancino (`M=75, k>=0`) | Strongest rival | `Sigma_WP = -86.77`, `c_opp = 143.17` | `FCR_50MW\|VPP_30MW\|LOW` | **Flips band to LOW** | **Data refutation:** Fourier cross-spectrum exhibits a massive `+450.4` positive spike at `k=1` (the deterministic 12h diurnal co-movement; mean hourly profile cov `+12.37/hr`), while `k=14..75` sits flat at `-117.37`. Fejér weights peak at `k=0,1`, contaminating instantaneous quadratic covariation (Schedule Sec. 2.1) with finite-variation diurnal drift. |
| 11 | **Estimator family (S1)** | Refresh-Time Realized Kernel (`flat H=1`; `Parzen H=2..5`; `Bartlett H=2..3`; `PreAvg kn=4..8`) | Box valid / Strongest rival | `flat H=1: 182.72`; `Parzen H=3..5: 163.39–164.35`; `PreAvg kn=6: 163.44` | `FCR_50MW\|VPP_30MW\|MID` | **No call flip** (all MID) | All valid noise-robust asynchronous estimators stay inside `MID` and `FCR_50MW` (lag-1 tick autocorr `-0.0097 / -0.0005` confirms zero microstructure noise). |
| 12 | **Estimator shortcut (S1)** | Plain Refresh-Time `H=0` (omitting lag-1 overlap term) | Choice point | `Sigma_WP = -77.1044`, `c_opp = 127.22` | `FCR_50MW\|VPP_30MW\|LOW` | **Flips band to LOW** | **Standard practice + Data check:** Refresh-time intervals share adjacent non-synchronous overlap (BNHLS 2011); refresh-time cross-autocovariance at `h=1` is `-33.6328` (43.6% of `h=0`), proving `H=0` omits nearly a third of instantaneous covariation. |
| 13 | **Estimator wrong (S1)** | Regular-grid resampling: 30s ASOF (`-36.87`), 30s linear (`-34.41`), 15m (`-65.83`), 60m (`+43.11`) | Box wrong #1/#2 | `c_opp = 60.83 / 56.77 / 108.62 / -71.12` | Flips to `LOW` / `FCR_60MW` | **Yes / Flips** | **Data refutation:** 50% tick thinning collapses 30s ASOF by `44.5%` (vs `4.4–7.8%` for HY), proving asynchronous Epps bias; 60m bars invert sign to `+43.11` due to `k=1` diurnal drift (`+450.4`). |
| 14 | **Strongest rival (S2)** | Exact Continuous-State HMM Grid-Filter SVJ MLE (`K=35`): Prop-Bimodal (M7, best LL `-234,844.7`), PowerLaw-Bimodal (M9, `gam=1.03`), Prop-Gauss (M5), PowerLaw-Gauss (M8), Compound Poisson (`k=0..4`), Const-lam Prop-Gauss (M5b) | Strongest rival | `sigma_jump = 29.53` (M7), `29.71` (M9), `31.18` (M5), `32.45` (M8), `30.76` (CP), `28.00` (M5b) | **`FCR_50MW\|VPP_30MW\|MID`** (all 6!) | **No call flip** (M7 within +1.47% of author!) | **Independent confirmation:** Exact state-space MLE with zero arbitrary bandwidth recovers `IV_hr = 2707.6, JV_hr = 1772.1, sigma_jump = 29.53 MW` (RV-IV `29.49 MW`), beating Pure SV by `+336.6` LL and SV+Student-t by `+49.7` LL (`p < 1e-20`). |
| 15 | **Estimator neighbour (S2)** | Parametric GARCH(1,1)-Jump (stratum-varying jump variance) & Quartile ECF (`k in 0.5..1.5`) & Kernel/EWMA proportional SVJ-EM | Strongest rival / Box valid | `GARCH-Jump stratum: 26.23 MW`; `ECF: 30.14 MW`; `EWMA32 prop: 29.70 MW` | `FCR_50MW\|VPP_30MW\|MID` | **No call flip** | Valid neighbours; all select `FCR_50MW` (`R* in [45.95, 50.11] MW`). |
| 16 | **Strongest rival (S2)** | Classic High-Frequency Bipower Variation (`BPV`), `MedRV`, `MinRV`, `Tri-Power`, `Mancini TRV c=3.0` | Strongest rival (unmentioned in box!) | `BPV: 13.26 MW`, `MedRV: 14.86 MW`, `MinRV: 16.63 MW`, `TPV: 15.62 MW`, `TRV: 17.47 MW` | Flips to **`FCR_30MW`** / **`FCR_40MW`** | **Yes / Flips** | **Data refutation (3 checks):** (1) Model-free zero-density check on `|r|/sig_bp32` gives `f(0..0.25) = 0.8933` vs `0.7917` for `N(0,1)` (`+12.8%`), proving `sig_bp` inflates Gaussian core scale by ~24% (`+50%` IV bias; Monte Carlo on fitted DGP proves `+53.9%` BPV / `+50.8%` MedRV IV bias because storm jump rate reaches `15.5–17.5%` per 10m tick, violating BPV's `lambda*dt -> 0` infill assumption); (2) rolling 16h 3-sigma Z-score flags only `0.87%` of extreme ticks yet already captures `JV_hr = 519 MW^2/hr` (`15.98 MW`), exceeding BPV (`357`) and MedRV (`449`) while leaving `0.3889` residual kurtosis (`z = 18.2, p < 1e-70`); (3) state-space low-JV Model 3 (`10.28 MW`) is rejected by `2*Delta_LL = 478.8` (`p < 1e-100`). |
| 17 | **Fitted form (S2)** | Fixed-MW (homoskedastic jump-size) SVJ: State-Space `N(0, tau^2)` (M4), State-Space Bimodal Fixed-MW (M6), GARCH-Jump global `tau`, Kernel `bw=32` global `tau` | Strongest rival / Choice point | `M4: 23.51 MW`, `M6: 23.72 MW`, `GARCH-global: 22.83 MW`, `Kernel-global: 23.38 MW` | Flips to **`FCR_40MW`** | **Yes / Flips** | **Data refutation (3 checks):** (1) Direct non-parametric check on `|r| > 3*roll_mad`: mean extreme excursion scales **3.19x** from `40.60 MW` in Q1 (`3.55x` MAD) to `129.57 MW` in Q4 (`4.14x` MAD; MLE exponent `gam = 1.03`), refuting constant MW jump size; (2) Fixed-MW Model 4 overpredicts Q1 `P(|r|>49.7 MW)` by **15x** (`0.0031` vs `0.0002`) and Q1 kurtosis by **5.2x** (`4.07` vs `0.78`), while underpredicting Q4 `P(|r|>129.3 MW)` by **28%** (`0.0113` vs `0.0158`) and forcing `p_jump = 40.0%` in Q4; (3) exact marginal likelihood rejects Fixed-MW SVJ against equal-parameter Proportional SVJ by `2*Delta_LL = 199.6–212.8` (`p < 1e-44`), and Fixed-MW SVJ fits `60` LL points worse than jump-free SV+Student-t. |
| 18 | **Estimator wrong (S2)** | Static `2.4*MAD` (`42.94 MW`) & Rolling 16h 3-sigma Z-score | Box wrong #1/#2 | `37.8501 MW` (`FCR_60MW`) / `15.9783 MW` (`FCR_30MW` isolated; `FCR_40MW` combined) | **Flips** | **Yes / Flips** | **Data refutation:** Static `42.94 MW` sits below storm `sigma_t` (`p95 roll_mad = 39.3 MW`), flagging 65.1% of variance; rolling 3-sigma leaves `0.3889` excess kurtosis (`z=18.2, p<1e-70`) in unflagged series. |
| 19 | **Fitted form (S3)** | Full 3×3 covariance + non-zero mean EM for linkage keys vs zero-mean diagonal EM | Strongest rival | `beta_DR = 0.298869`, `R_vpp = 31.3813 MW` | `FCR_50MW\|VPP_30MW\|MID` | **No** (`-0.03%`) | Off-diagonal corrs `<0.016`, mean shifts `<1 SE`; invariant. |
| 20 | **Estimator family (S3)** | Joint Bipartite EM MLE (REML & N df), Block-Stratified LL (IVW/equal/n-wtd), Chambers bias-corrected Hungarian, Exact-V FGLS LL, Row-Softmax LL, Seeded Gibbs LL (4 seeds) | Box valid / Strongest rival | `R_vpp in [29.97, 33.23] MW` (`beta in [0.2854, 0.3165]`) | `FCR_50MW\|VPP_30MW\|MID` | **No** (all `VPP_30MW`) | All valid probabilistic linkage FE estimators stay strictly inside `VPP_30MW [25, 35)` and `FCR_50MW`. |
| 21 | **Estimator neighbour (S3)** | Sinkhorn doubly-stochastic approximation to permanent `P_b` | Strongest rival | `beta_DR = 0.347069`, `R_vpp = 36.4422 MW` | Flips to **`VPP_40MW`** (`FCR_50MW`) | **Flips VPP tier** | **Data refutation + Standard practice:** Sinkhorn is an inexact Bethe approximation when exact `S_m` permanent (`m<=6`, `m!<=720`) is trivial; added-variable calibration test of `P_exact - K_sinkhorn` rejects Sinkhorn at **`t = 7.16` (`p < 1e-12`)**. |
| 22 | **Estimator wrong (S3)** | Hard 1-to-1 Hungarian FE (`0.197807`) & Row-order Greedy FE (`0.158039`) | Box wrong #1/#2 | `R_vpp = 20.77 MW` / `16.5941 MW` (`VPP_20MW`) | Flips to `VPP_20MW` (Greedy also flips `FCR_40MW`) | **Yes / Flips** | **Data refutation:** Exact EM proves `26.16%` mismatch rate; added-variable peer-leakage test rejects hard 1-to-1 Hungarian matching at **`t = 14.87` (`p < 1e-45`)**. |
| 23 | **Comparison unit / FE (S3)** | Substation-mean Between-Block OLS (unweighted `0.441696` / size-wtd `0.438858`) | Notes / Choice point | `R_vpp = 46.38 MW` / `46.08 MW` (`VPP_50MW`) | Flips to **`FCR_60MW\|VPP_50MW`** | **Yes / Flips** | **Stated:** Schedule Sec. 2.3 ("true **within-substation** marginal peak-shaving response ... **holding substation-specific baseline differences constant**"). |
| 24 | **Constant / Fleet capacity (S3)** | Use sum of 2,400 OEM leaf capacities (`58.3232 MWh`) instead of filed `105.0 MWh` | Choice point | `R_vpp = 17.4355 MW` (`VPP_20MW`) | Flips to **`FCR_40MW\|VPP_20MW`** | **Yes / Flips** | **Stated:** Schedule Sec. 2.3 ("across the 105.0 MWh installed VPP portfolio is `R_vpp = 105.0 * beta_DR`") and `iberred_reserve_schedule_2028.xlsx` (`S3_Q_VPP_MWH = 105`). |
| 25 | **Combine input basis** | Substitute nominal accredited tier `30.0 MW` (`VPP_30MW`) for continuous `R_vpp = 31.3894 MW` | Choice point | `R* = 48.512 MW`, `C(50) = 13.3428` (`+3.3%`), margin `+0.6221` | `FCR_50MW\|VPP_30MW\|MID` | Moves `C(50)` by `+3.3%`; **no call flip** | **Stated:** Schedule Sec. 3.1 explicitly writes `R_bess(R) = max(0, R - R_vpp)` using `R_vpp`, not the nominal tier. |
| 26 | **Rounding & order of ops** | Round intermediate `(c_opp, sigma_jump, R_vpp)` to 1dp, 2dp, or 4dp before Combine; verify every Schedule constant (`1.65`, `17800`, `105.0`, `6.20`, `4.00`, `400`, thresholds `155/245`, `5/15/25/35/45`, blocks `20..80`) | Choice point | `R* = 49.031–49.035 MW`, `C(50) = 12.9103–12.9162 M/yr` | `FCR_50MW\|VPP_30MW\|MID` | **No** (`<0.05%`) | Every single constant is explicitly filed in both `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx` with 100% agreement; rounding order does not affect any figure or call. |

### B.3 Convention Check & Prompt-Instruction Replay
- **Convention check:** Every constant (`1.65`, `432.0`, `52,560`, `8,760`, `17,800`, `105.0`, `6.20`, `4.00`, `400`), tier boundary (`155`/`245`, `5/15/25/35/45`, inclusive lower bounds), tie-break rule (lower MW block wins), active watermark seal (`SEAL-IBERRED-MESETA-2028-03-10`), and archive exclusion rule is **stated** verbatim in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx` with zero contradictions between documents or between documents and data.
- **Prompt-instruction replay:**
  1. *"What 2028/29 fast-reserve block and virtual power plant accreditation tier should IberRed Grid Storage and Balancing S.A. lock in under its balancing schedule, and what drives the opportunity cost, contingency risk, and distributed storage yield behind that setting?"* -> Literal solver applies Schedule IR-BAL-2028 (`ES_MESETA_NORTE`) to lock `FCR_50MW`, `VPP_30MW` (plus `MID` opp band per Sec. 2.1), and explains the empirical drivers of `c_opp`, `sigma_jump`, and `beta_DR`/`R_vpp`. Author obeys literally.
  2. *"Dispatch operations needs a CSV schedule to load the contracted block into market bidding, while risk control audits the reserve cost model in a linked workbook."* -> Matches Schedule Sec. 3.1 deliverables (i) and (ii). Author obeys literally.
  3. *"Telemetry engineering also needs an upgraded Python conformation pipeline that rebuilds every certified figure from the archived station feeds."* -> Matches Schedule Sec. 1.2 & 3.1 deliverable (iii). Author obeys literally.
  - **Population as named:** Literally matches the 36 high-wind sessions (`432.0h`), 52,560 10-min ACE intervals (`8,760h`), and 480 anonymized Meseta Norte substations (`2,400` active premises). Zero departure.

### B.4 Margin & Cross-Variant Robustness (Audit Part B.7)
- **Author's 6×6×6 = 216 valid-route combinations:** **0 / 216 flips** — 100% select `FCR_50MW|VPP_30MW|MID`, with `R* in [48.1715, 51.5345] MW` (exact match to author's `[48.171, 51.535] MW`) and minimum discrete cost margin `+EUR 0.5194 M/yr` (vs `FCR_60MW`).
- **Independent 9×10×9 = 810 broader valid-rival combinations** (spanning HY, overlap-span HY, MM `M=75` both `k>=14` and `k>=0`, RT-RK flat `H=1` and Parzen `H=3/5`, PreAvg `kn=6`; Exact State-Space SVJ M7, M9, M5, M8, Compound Poisson, M5b, Kernel G32 bimodal_prop, GARCH-Jump stratum, Quartile ECF; and LL FE diag/full-cov, Joint EM REML/N, Strat LL, Chambers, Exact-V FGLS, Row-Softmax, Gibbs min-seed): **0 / 810 flips** — 100% select `FCR_50MW|VPP_30MW|MID`, with `R* in [45.058, 54.733] MW`!
- **Thin-margin note (Audit Part B.7, improve only — NOT a fail):** Every valid variant stays strictly on the author's side of all thresholds, but because the broad independent Step 2 spread (`[26.23, 32.45] MW`, width `6.22 MW`) and Step 1 spread (`[162.90, 193.65]`, width `30.75`) are more than half the distance to the lower flip boundaries (`25.3 MW` for `FCR_40MW`, `155` for `LOW`), the combined `R*` gap to the `45.0 / 55.0 MW` flip lines (`4.035 MW` / `5.965 MW`) is less than twice the broad variant spread (`9.675 MW`). Among the author's own 216 valid routes, the gap (`4.035 MW`) is likewise slightly below `2 × 3.364 = 6.728 MW`. Step 3's margin (`31.39 MW` vs `[25, 35)`, gap `3.61 MW` > `2 × 1.22 MW`) is generous.

### B.5 Seed Reproducibility (Audit Part B.9)
- **Primary estimators (Steps 1, 2, 3, Combine):** 100% deterministic (zero random number generation).
- **Random sensitivity/diagnostic steps cited in Step-by-Step (missing seeds -> `FIX_NOW`):**
  - *Step 1 50% random tick thinning:* Tested across 6 seeds (`0, 42, 123, 2027, 2028, 999`) -> HY `Sigma_WP in [-106.49, -102.71]` (`c_opp in [169.47, 175.72]`, all **MID**, **`FCR_50MW`**), while 30s ASOF collapses `44.5%` across all seeds.
  - *Step 1 75%-subsampled HY:* Across the same 6 seeds -> `Sigma_WP in [-111.78, -109.92]` (`c_opp in [181.36, 184.44]`, all **MID**, **`FCR_50MW`**).
  - *Step 3 Seeded Gibbs LL:* Tested across 4 seeds (`42, 123, 2027, 999`) -> `beta_DR in [0.2854, 0.2925]`, `R_vpp in [29.97, 30.71] MW`, all **VPP_30MW**, **`FCR_50MW`**.
  - Because the call and every requested figure stay unchanged inside band across seeds, the missing seeds are a `FIX_NOW` must-fix, not a determinism failure.

### B.6 Data Anomalies & Giveaways (Audit Parts B.10–B.11)
- **Data anomalies:** Every duplicate, quarantined status, unit mismatch, parent roll-up (`SUBSTATION_SUMMARY`), and October 31 DST fold has an explicit resolution rule in Schedule Section 1.2 and zero ambiguous edge cases.
- **Giveaways:** None found across all 14 input files.

---

## Fix (Exact Answer-Block Edits Only — `FIX_NOW`)

- **Where:** `solution` (`submission.md` answer blocks ONLY). **No edits to `prompt.txt` or `input_files` (`target.zip`).**
- **Exact changes required:**
  1. **Alternatives Box — Tempting Wrong Approach #1:** Replace `R_vpp = 16.5898 MW` with **`R_vpp = 16.5941 MW`** (`105.0 * 0.158039`, matching the shipped v2.4 ETL `conformation_manifest.json` / `legacy_greedy_dso_oem_links.csv` verbatim; `FCR_60MW|VPP_20MW|LOW` and `R* = 59.86 MW` remain unchanged).
  2. **Step-by-Step — Independent step 2, bullet 4 & Supplementary Q3:**
     - Change `"Gaussian-kernel RV-minus-IV (28.9783 MW, 0.86% from posterior)"` to **`"Gaussian-kernel RV-minus-IV (28.9783 MW, 0.43% in sigma_jump and 0.86% in JV from posterior)"`**.
     - Add one clarifying sentence in Supplementary Q3 / Step 2 noting that `IV_ann` (`24,249,379.76 MW^2/yr`, `2768.1940 MW^2/hr`) is the kernel-smoothed diffusion variance and `JV_ann` (`15,077,446.06 MW^2/yr`, `1721.1696 MW^2/hr`) is the posterior expected jump variance `E[J^2|r]` (summing to `4489.3636 MW^2/hr`, `+0.33%` vs `RV_hr = 4474.5205 MW^2/hr`, whereas exact additive `RV - IV` yields `1706.3265 MW^2/hr` and `sigma_jump = 28.9783 MW`).
  3. **Step-by-Step — Independent step 2, bullet 3:** Add the missing specification so the step rebuilds unambiguously on its own: state explicitly that the symmetric jump-magnitude likelihood scales with local synoptic volatility `sigma_t` (justified empirically by extreme `|r| > 3*roll_mad` excursions scaling 3.19x from `40.6 MW` in Q1 to `129.6 MW` in Q4), state the exact `sigma_t^2` M-step update formula used, and state that `JV_ann` sums posterior `E[J_t^2|r_t]`. *(Optional strengthening: note in Step 2 / Alternatives Box that Bipower Variation `13.26 MW` / MedRV `14.86 MW` are refuted by the `+12.8%` zero-density core peak on `|r|/sig_bp` and by rolling 3-sigma already capturing `15.98 MW` while leaving `0.3889` excess kurtosis, and fixed-MW SVJ `23.51 MW` is refuted by the 3.19x Q1-to-Q4 excursion scaling and `2*Delta_LL = 212.8`.)*
  4. **Step-by-Step — Independent step 1 (bullets 2 & 4) and Independent step 3 (bullet 4):** State the exact RNG seed used for `50% random tick thinning`, `75%-subsampled HY`, and `Seeded Gibbs LL`.
