# Holistic Audit v6 — Determinism Mode Report (Pass 2): `ag_task13`

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` *(answer-block edits only; `prompt.txt` and `target.zip` / input files are clean and require zero changes)*
- **Workspace**: `/tmp/holistic-ag_task13-determinism-680zzqle` (`holistic.py ag_task13 --mode determinism`, client text `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`)
- **Manifest MD5s**:
  - `prompt.txt`: `8562b580b406fcc0800d862bb20541ea`
  - `target.zip`: `ca5f401950e3de90b61a80e2afb718ce`
  - `submission.md`: `f286639926604abac85f0d37316a1b5d`

## Audit Summary Lines
- **correctness**: `correct`
- **figures_checked**: `66` (6 certification calls, 18 stream exposures E1/E2/E3, 6 combined totals, 6 ceiling margins, 3 TWFE drift gammas, 6 PQ support ratios `kappa`, 6 valid-route benchmarks, 2 tempting wrong approaches, F1/F2/F3 cross-check diagnostics, 4 single-step drop checks, and Combine worst-case margin claims)
- **mismatches**: `0` *(every headline figure, total, margin, valid route, wrong approach, and cross-check agrees within reported rounding; minor note that F1 ISO-week 2021–2025 yields `0.6273`–`0.6295` vs `0.6277` depending solely on week-53 fallback)*
- **decision_reproduces**: `yes` — Certify **Norddal, Stryn, Volda** (`Compliant`); place **Aurland, Gloppen, Sunnylven** on **Statutory Reserve Hold**
- **determinism**: `pinned` *(all 1,440 joint Cartesian combinations across defensible Step 1 × Step 2 × Step 3 rivals yield zero certification flips; two minor answer-block E3 lower-bound band tightenings are flagged under `FIX_NOW` so every cross-route defensible Step 3 rival sits inside the published band)*
- **unpinned_forks**: `none` for the certification call (`0` flips across all defensible single-step and joint specifications). Two narrow E3 lower-bound band escapes on defensible cross-route Step 3 combinations:
  1. `emp_rescaled_kdf` (Valid Route 6 ANOVA DF-corrected `kappa_df` applied to Valid Route 3 empirical rescaled hourly residuals): Aurland E3 = `1677.7` MWh vs stated band `[1695.0, 1915.0]` (`-17.3` MWh below lower bound; call unchanged: Aurland `5863.5 > 5840.0`, `RESERVE_HOLD`, `+23.5` MWh single-step / `+14.5` MWh joint worst-case; similarly `F4_df_emp_rescaled` gives `1686.5` MWh). Still `712.6` MWh above the nearest wrong approach (`965.1` MWh i.i.d. `sqrt(4)`).
  2. `direct_pq_emp_df` (DF-corrected direct empirical PQ 15-min excess shifted by `mu_hi`): Gloppen E3 = `1220.9` MWh vs stated band `[1225.0, 1455.0]` (`-4.1` MWh below lower bound; call unchanged: Gloppen `4915.1 > 4780.0`, `RESERVE_HOLD`, `+135.1` MWh single-step / `+129.4` MWh joint worst-case). Still `560.8` MWh above the nearest wrong approach (`660.1` MWh i.i.d. `sqrt(4)`).
- **giveaways**: `none` (all 14 input files inspected; `nordfjord_elhub_staging_etl.py` performs operational ingestion/dedup/historical health summaries only and contains zero forward 2028 projections, thresholds, or verdicts)

---

## Step 0: Pre-flight
1. **Answer present**: PASS. Final Recommendation, Supplementary Questions Answers (CSV figures + bands, workbook structure, Python script), Step-by-Step Solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all populated with concrete values.
2. **Inputs belong to this task**: PASS. All 14 input files match Nordfjord Kraftsamvirke BA (`50X-NK-VESTLAND-9`), the 6 regional districts (`Aurland`, `Gloppen`, `Norddal`, `Stryn`, `Sunnylven`, `Volda`), Protocol `NK-2028-B4`, and all file names cited in the solution (plus 3 realistic non-decisional distractors: `nordfjord_2026_capacity_review.xlsx`, `cooperative_member_dividend_ledger_2023_2026.xlsx`, `substation_snow_clearing_invoices_2024_2026.csv`).

---

## Part A & Gates A–B: Independent Derivation, Correctness, Grain & Visual PDF Inspection

### 1. Independent Derivation vs. Author's Committed Figures
Running `inputs/nordfjord_elhub_staging_etl.py` (`warnings=0`) and independently auditing raw CSV deduplication confirms zero conflicting `R0` replays (`multi_r0_diff = 0` across all 4 operational streams), unique `R1` amendments superseding `R0`, exact exclusion of `CANCELLED_TEST` rows, and exact alignment of the `420` active 2028 meters (`active_2028='Y'`) across all 3 meter files (`6` inactive meters with `active_2028='N'` have no reconciliation or calibration records).

Independently deriving all three streams from Protocol NK-2028-B4 definitions before comparing with the author reproduces every committed figure to the exact reported decimal place:

| District | E1 Derived / Author (MWh) | E2 Derived / Author (MWh) | E3 Derived / Author (MWh) | Total Exact / Author (MWh) | Ceiling C (MWh) | Margin Exact / Author | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| **Aurland** | `3533.28` / `3533.3` | `652.55` (`652.5485`) / `652.5` | `1806.57` / `1806.6` | `5992.40` / `5992.4` | `5840.0` | `+152.40` / `+152.4` | **RESERVE_HOLD** |
| **Gloppen** | `2436.05` / `2436.1` | `1258.17` / `1258.2` | `1348.60` / `1348.6` | `5042.82` / `5042.8` | `4780.0` | `+262.82` / `+262.8` | **RESERVE_HOLD** |
| **Norddal** | `3248.51` / `3248.5` | `609.19` / `609.2` | `86.69` / `86.7` | `3944.39` / `3944.4` | `4120.0` | `-175.61` / `-175.6` | **CERTIFY** |
| **Stryn** | `2115.46` / `2115.5` | `574.00` / `574.0` | `112.79` / `112.8` | `2802.26` / `2802.3` | `3180.0` | `-377.74` / `-377.7` | **CERTIFY** |
| **Sunnylven** | `2284.93` / `2284.9` | `577.22` / `577.2` | `2078.72` / `2078.7` | `4940.87` / `4940.9` | `3950.0` | `+990.87` / `+990.9` | **RESERVE_HOLD** |
| **Volda** | `2084.82` / `2084.8` | `532.84` / `532.8` | `173.63` / `173.6` | `2791.29` / `2791.3` | `2940.0` | `-148.71` / `-148.7` | **CERTIFY** |

### 2. Verification of Intermediate Parameters, Cross-Checks, Valid Routes, Wrong Approaches & Combine Claims
- **Step 2 TWFE gammas**: Derived `EV_FAST_HUB = 0.003202`, `AQUA_INVERTER = 0.002006`, `COMMERCIAL_HV = 0.000782` vs author `0.00320`, `0.00201`, `0.00078` (exact match).
- **Step 3 PQ `kappa` (`ddof=1`)**: Derived `Aurland 2.3464 (2.346)`, `Gloppen 2.3549 (2.355)`, `Norddal 1.2526 (1.253)`, `Stryn 1.3289 (1.329)`, `Sunnylven 2.7755 (2.775499 -> 2.775)`, `Volda 1.0674 (1.067)` (exact match).
- **All 6 Alternatives Box Valid Routes reproduced in code**:
  - VR1 (2022–2026, Fourier-6, Huber quadratic): `Aur 3526.3, Glo 2436.1, Nor 3248.5, Str 2116.3, Sun 2277.1, Vol 2080.4` (6/6 exact; OLS with intercept 2021–2026: `Aur 3533.6, Nor 3248.4`, exact).
  - VR2 (FD net of district-month means): `Aur 659.2, Glo 1269.9, Nor 616.2, Str 578.5, Sun 585.3, Vol 539.3` (6/6 exact; WLS TWFE 2024–2026: `Glo 1256.7, Str 573.6`, exact).
  - VR3 (Fourier-4 PQ detrend + empirical rescaled hourly residuals): `Aur 1805.6, Glo 1327.7, Sun 2095.9, Vol 194.0` (exact; campaign-mean + slot-median detrend + unit-variance-scaled Student-t df=40: `Sun 2096.8, Vol 192.8`, exact).
  - VR4 (Additive orthogonal `Var(X_60) + SS_intra/(71*96)`): `Aur 1787.0, Glo 1255.9, Nor 82.9, Str 113.8, Sun 1963.1, Vol 170.9` (6/6 exact).
  - VR5 (Exact non-parametric empirical convolution `X_60 + (PQ_15 - PQ_60)`): `Aur 1712.5, Glo 1238.5, Nor 77.5, Str 108.7, Sun 1896.9, Vol 185.6`, `F3 = 0.0098` (6/6 exact + F3 exact).
  - VR6 (ANOVA DF-corrected `71*23` & `71*96` support ratio): `Aur 1697.7, Glo 1258.8, Nor 82.1, Str 106.0, Sun 1944.2, Vol 171.2` (6/6 exact).
- **All Hurried Sub-Step Figures & Tempting Wrong Approaches reproduced in code**:
  - Step 1 ISO-week `(wk, dow)` 2024–2026: `Aur 3280.0, Glo 2291.9, Nor 3759.0, Str 2377.2, Sun 2151.1, Vol 2319.3` (6/6 exact). Fourier-6 + DOW raw losses: `Aur 3366.6, Nor 3635.0` (exact). F1 held-out 2026 pulse-day MRE: deconvolved `0.0066` (exact), Fourier-6 `0.5937` (exact), ISO-week `0.6273`–`0.6295` on 2021–2025 vs `0.6277` (agrees).
  - Step 2 2026 flat discrepancy: `Glo 726.4, Str 1596.6` (exact). Cross-sectional OLS without meter FE: gammas `0.00293, 0.00176, 0.00057`, `Gloppen 1121.4` (exact). F2 dm-adjusted calibration-reset drop MRE: TWFE `0.0363`, cross-sectional OLS `0.1319`, flat `1.0000` (all exact).
  - Step 3 empirical hourly grain: `Sun 1.2, Vol 129.6` (exact); i.i.d. `sqrt(4)`: `Sun 493.2, Vol 2451.7` (exact); OU AR(1) `phi=rho1^(1/4)`: `Sun 2.7, Vol 159.5` (exact); pooled mean PQ `kappa=1.8543`: `Sun 323.5, Vol 1943.2` (exact). F3 PQ 15-min `1.5*sd(b60)` tail MRE: hourly `0.7106`, i.i.d. `1.9447`, OU `0.6168`, pooled `1.6265`, district PQ `0.0147`, empirical convolution `0.0098` (all exact).
  - Wrong Approach 1 (reflex): `Aur 4636.7, Glo 3678.4, Nor 5551.6, Str 4992.3, Sun 3031.8, Vol 5391.0` (6/6 exact; certifies Aurland, Gloppen, Sunnylven; mean F1–F3 error `1.1908` vs `0.0192`, exact).
  - Wrong Approach 2 (Fourier-6 + CS OLS no 2028 reset + OU): `Aur 4278.3, Glo 3533.9, Nor 4874.7, Str 4794.9, Sun 2979.7, Vol 3542.8` (6/6 exact within 0.1 MWh; certifies Aurland, Gloppen, Sunnylven; mean F1–F3 error `0.4474` vs `0.0192`, exact).
- **Combine Claims verified**:
  - Single-step drops: omitting Step 1 flips Aurland/Norddal/Volda (`cert = [Aurland, Stryn]`); omitting Step 2 flips Aurland/Gloppen/Stryn (`cert = [Aurland, Gloppen, Norddal, Volda]`); omitting Step 3 or all three inverts all 6 districts (`cert = [Aurland, Gloppen, Sunnylven]`) — all exact.
  - Expanded sensitivity claim: Aurland single-step DF-corrected margin `3533.28 + 652.55 + 1697.69 - 5840.0 = +43.52` (`+43.5` MWh, exact); joint worst-case using `VR1 (3526.3) + dist-spec TWFE (650.5) + VR6 DF-corrected (1697.7) = 5874.5` (`+34.5` MWh, exact).
- **Gate A Grain & Attribution**: Every CSV grain matches its stated operational semantics (feeder-day 18×2,191, district-day 6×2,191, meter-month balanced 420×48, calibration event log 663 rows, district-hour 6×17,520, PQ 5-min 6×72×288). Zero entity misattributions; zero cross-block inconsistencies.

### 3. Gate B: Visual PDF Inspection & Vocabulary Check
- **Visual inspection of `inputs/nordfjord_tariff_protocol_nk2028.pdf`** (`pdftoppm -png -r 150`, both pages visually inspected):
  - **Page 1**: Title, header metadata (`Effective Date: 12 May 2027 | Reference: NK-2028-B4`), Sections 1, 2 (2.1–2.3), 3 (3.0–3.3), and 4 (4.1) render cleanly with zero clipping or overlap.
  - **Page 2**: Heading `Schedule A: Statutory 2028 Exposure Ceilings and 15-Minute Tolerance Bands` and all four table column headers (`Balancing District`, `Primary Substation`, `Statutory Exposure Ceiling C (MWh/yr)`, `15-Min Imbalance Tolerance Band B (MW)`) plus all 6 district rows and Section 5 (5.1–5.2) render crisply and legibly with clean column spacing and horizontal header divider; `pypdf` text extraction matches visual content identically.
- **Grounded facts**: All Schedule A ceilings `C`, tolerance bands `B`, target leap-year window (`366` days, `35,136` quarter-hours), active population rule (§2.2), ingestion/revision rules (§2.3), additive identity (§3.0), 2027 calibration moratorium & zero-sum sub-bus baseline (§3.2), one-sided overshoot formula (§3.3), compliance rule `Total <= Ceiling` (§4.1), and historical out-of-sample cross-check standard (§5.1) are explicitly filed in Protocol NK-2028-B4.
- **Gate B vocabulary grep**: Every distinctive term in `FINAL_RECOMMENDATION` (`Norddal`, `Stryn`, `Volda`, `Aurland`, `Gloppen`, `Sunnylven`, `Nordfjord Kraftsamvirke`, `Elhub`, `15-minute`, `compliant`, `statutory reserve hold`, `technical line losses`, `revenue-meter`, `harmonic drift`, `imbalance overshoot`, `MWh`) matches verbatim in the shipped input files.

---

## Part B & Gates C–E: Determinism, Full Fork Battery & Strongest Rivals

### 1. Fork List & Alternatives Table (22 Distinct Forks Run in Code)
Every row below was executed in isolated `python3 -I` scripts under `work/`. Bands tested against Supplementary Answers (`E1 ±3%`, `E2 ±3%`, `E3` stated asymmetric bands).

| # | Category / Fork | Source | Key Computed Figures (MWh) | Leaves Band? | Call Flips? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | **Ingestion**: Raw CSV bypass vs `nordfjord_elhub_staging_etl.py` | Choice point | Identical to 0.0001 MWh (Aurland E2 `652.5485`) | No | No | Exact identity (`multi_r0_diff=0`, `R1` unique); pinned by Protocol §2.3 |
| 2 | **Population**: Include 6 `active_2028='N'` meters | Choice point | 0 billing/cal rows exist for the 6 inactive meters | No | No | **Stated**: Protocol §2.2 ("Inactive or retired accounts are excluded") |
| 3 | **Target window**: 365-day standard year (`35,040` q-hrs) vs 2028 leap year (`35,136`) | Choice point | E3 `-0.27%` (Aur `1801.6`, Sun `2073.0`, Vol `173.2`) | No | No | **Stated**: Protocol §2.1 ("exact 366 calendar days and 35,136 quarter-hour intervals") |
| 4 | **Comparison unit**: Two-sided `|X_15| > B` vs one-sided `max(0, X_15 - B)` | Choice point | E3 doubles (`Aur 3542.1, Sun 3990.3, Vol 316.8`) | Yes (6/6) | No (Vol margin `-5.5`) | **Stated**: Protocol §3.3 ("expected positive excess max(0, quarter-hourly net imbalance in MW minus B)") |
| 5 | **Step 1 Strongest Rival**: Feeder-level load + quadratic loss (18 feeders summed) | You (rival) | `Aur 3533.1, Glo 2437.4, Nor 3251.0, Str 2116.5, Sun 2285.9, Vol 2085.9` | No | No | Valid route; within `0.1%` of district-level |
| 6 | **Step 1 Estimator & Window**: 2022–2026, F6, Huber (VR1) / 2023–26 / 2024–26 / with-intercept / month-dummies / cubic / no-Jensen / reduced-form | Box VR1 & choice points | Aur `3526.3–3533.8`, Nor `3239.7–3258.6`, Vol `2068.8–2095.4` | No (all 0 outs) | No | All valid routes land well inside E1 ±3% bands |
| 7 | **Step 1 Linear Year Trend**: Add secular trend `yr` to 2021–2026 load model | Choice point | `Aur 3508.7, Glo 2425.7, Nor 3245.7, Str 2137.4, Sun 2259.4, Vol 2060.5` | No | No | Inside E1 bands; Newey-West `|t| <= 1.99` on 5/6 districts (`2022–26` Aurland slope `-0.011`, flat) |
| 8 | **Step 1 Wrong Approaches**: ISO-week 2024–26 template / Fourier-6+DOW raw losses | Box wrong 1–2 / notes | ISO: `Aur 3280.0, Nor 3759.0`; F6: `Aur 3366.6, Nor 3635.0` | Yes | **Yes** (flips Aur, Nor, Vol) | **Stated + Forced**: Protocol §5.1; F1 error `0.6277` / `0.5937` vs `0.0066` (90x worse) |
| 9 | **Step 2 Strongest Rival**: District-specific TWFE drift rates `gamma_{d,c}` | You (rival) | `Aur 650.5, Glo 1258.5, Nor 607.4, Str 569.5, Sun 579.3, Vol 534.0` | No | No | Valid route; all 6 comfortably inside E2 ±3% bands |
| 10 | **Step 2 Estimator & FE**: FD net of dm (VR2a) / WLS TWFE 24–26 (VR2b) / global YM FE / direct MWh level TWFE / 2024–26 & 2025–26 windows / meter-FE only | Box VR2 & choice points | Aur `642.2–659.2`, Glo `1240.7–1269.9`, Str `569.5–578.5` | No (all 0 outs) | No | All valid routes inside E2 bands (note meter-FE only rejected at `F(282,19455)=75.45` yet still inside) |
| 11 | **Step 2 `tau` Boundary & Reset Convention**: Half-month (`0.5`) / exact-day mid-month vs next-month reset (`t+1`) | Choice point | Half-mo & exact-day: ALL inside E2 bands, 0 flips; Next-month: `Glo 984.8` | Next-mo: Yes (6/6) | Next-mo: **Yes** (Glo) | **Forced + Protocol §5.1**: Within-R² collapses `0.8918 -> 0.5959` (RMSE doubles `0.0061 -> 0.0117`) under next-month reset |
| 12 | **Step 2 Billed Basis & Sub-Bus Baseline**: 2026-only / 2025–26 seasonal / `as_left_error_pct` vs flat annual mean / keeping meter FE | Choice point | 26-only, 25–26, as_left: ALL inside; flat annual: `Nor 589.5, Str 545.7`; keep FE: `Sun 556.8` | Flat & FE: Yes | No | **Stated**: Protocol §3.2 excludes sub-bus fixed residuals; winter billed MWh is 38% above summer (`25.45` vs `18.43`), refuting flat annual mean |
| 13 | **Step 2 Wrong Approaches**: 2026 trailing flat / Cross-sectional OLS (no meter FE, no 2028 reset) | Box wrong 1–2 / notes | Flat: `Glo 726.4, Str 1596.6`; CS no-reset: `Str 2471.2` | Yes | **Yes** (flips Aur, Glo, Str) | **Stated + Forced**: Protocol §3.2 (2027 moratorium + 2028 schedule) & §5.1; F2 error `1.0000` / `0.1319` vs `0.0363` |
| 14 | **Step 3 ANOVA DF-Corrected `kappa_df`** (`71*23` & `71*96` df) | Box VR6 / You | `Aur 1697.7, Glo 1258.8, Nor 82.1, Str 106.0, Sun 1944.2, Vol 171.2` | No | No (Aur `+43.5`) | Valid route; all 6 inside E3 bands; `F3 = 0.0192` |
| 15 | **Step 3 Additive Orthogonal Decomposition** (`Var(X_60) + Var_unbiased(PQ_15 - PQ_60)` & `ddof=1` variant) | Box VR4 / You | Unbiased: `Aur 1787.0, Glo 1255.9, Sun 1963.1, Vol 170.9`; `ddof=1`: `Aur 1750.9, Glo 1226.4` | No | No (Aur `+132.9` / `+96.7`) | Valid route; invariant to campaign level; all 6 inside E3 bands; `F3 = 0.0204` |
| 16 | **Step 3 Strongest Non-Parametric Rival**: Exact empirical convolution `X_60 + (PQ_15 - PQ_60)` (raw VR5, DF `sqrt(72/71)`, hour-of-day matched) | Box VR5 / You | Raw: `Aur 1712.5, Glo 1238.5, Sun 1896.9, Vol 185.6`; DF: `Aur 1748.4, Glo 1267.6`; HR-matched: `Aur 1712.4, Sun 1896.3` | No | No (Aur `+58.2` to `+94.3`) | Valid route; best PQ tail cross-check `F3 = 0.0098`; all 6 inside E3 bands |
| 17 | **Step 3 Cross-Route Rival**: ANOVA DF `kappa_df` + empirical rescaled hourly residuals (`emp_rescaled_kdf` & `F4_df_emp_rescaled`) | You (VR6 × VR3) | `Aur 1677.7` (`F4`: `1686.5`), `Glo 1226.1, Nor 70.7, Str 89.5, Sun 1932.3, Vol 191.1` | **Yes (Aurland `-17.3` below `1695.0`)** | No (Aur `+23.5` single, `+14.5` joint) | **Defensible cross-route combination** — widens Aurland E3 band lower bound to `1670.0` (`FIX_NOW`; still `712.6` MWh above wrong routes) |
| 18 | **Step 3 Direct PQ 15-min DF-Corrected** (`direct_pq_norm_df` & `direct_pq_emp_df`) | You (rival) | Norm-DF: all 6 inside; Emp-DF: `Aur 1731.3, Glo 1220.9, Nor 82.9, Str 115.8, Sun 1937.8, Vol 168.8` | **Emp-DF: Yes (Gloppen `-4.1` below `1225.0`)** | No (Glo `+135.1` single, `+129.4` joint) | **Defensible** — widens Gloppen E3 band lower bound to `1215.0` (`FIX_NOW`; still `560.8` MWh above wrong routes) |
| 19 | **Step 3 Detrending, Tail Family & Heteroskedasticity**: VR3a (F4+emp), VR3b (med+t40), HOD/MOY heteroskedastic (`k_g` & `k_df`), Student-t MLE (`k_g` & `k_df`), 2026-only hourly (`k_g`) | Box VR3 & choice points | VR3a: `Aur 1805.6, Sun 2095.9, Vol 194.0`; VR3b: `Sun 2096.8, Vol 192.8`; HOD-DF: `Aur 1698.8`; 2026hr: `Aur 1854.3` | No (all 0 outs) | No | All valid routes land inside E3 bands |
| 20 | **Step 3 Stationary 5-Min Variogram & No-Campaign-Demean PQ** | You (stress rivals) | Variogram: `Aur 911.5, Sun 834.7, Vol 318.6`; No-camp-demean: `Aur 54.6, Sun 23.1` | Yes | **Yes** | **Forced + Protocol §5.1**: Data are non-stationary across 15-min boundaries (`corr_within_15m=+0.51`, `corr_across=-0.15..-0.23`, `q0-q1=-0.47`); F3 = `0.2845` (19x worse) and `0.6234` (42x worse) vs `0.0147` |
| 21 | **Step 3 Wrong Approaches**: Hourly grain / i.i.d. `sqrt(4)` / OU AR(1) / Pooled `kappa=1.854` | Box wrong 1–2 / notes | Hourly: `Sun 1.2, Vol 129.6`; i.i.d.: `Sun 493.2, Vol 2451.7`; OU: `Sun 2.7, Vol 159.5`; Pooled: `Sun 323.5, Vol 1943.2` | Yes (6/6) | **Yes** (flips all 6) | **Stated + Forced**: Protocol §5.1; F3 = `0.7106`, `1.9447`, `0.6168`, `1.6265` vs `0.0147` (42x–132x worse) |
| 22 | **Rounding, Order of Operations & Constants**: Intermediate rounding (`kappa` 3dp, `E1`/`E2`/`E3` 1dp before sum), `365` vs `365.25` vs `366`, Step 1 `sigma^2` `ddof=p` vs `ddof=1` | Choice point | Max total drift `<= 1.1` MWh (`kappa` 3dp Aur `1805.5`); `ddof=1` shifts Gloppen/Stryn E1 by `-0.017` MWh (`2436.0`/`2115.4` vs `2436.1`/`2115.5`) | No | No | Zero ungrounded constants; note `ddof=p` explicitly in Step 1 sub-step 4 (`FIX_NOW` rebuild polish) |

*(Note: Dropping the newest year 2026 to fit Step 3 exclusively on stale 2025 data under DF-correction gives Aurland `1651.9`, `-2.2` MWh below ceiling, which is not a defensible choice for a 2028 forecast when 2026 is present; 2026-only recency specs hold the exact golden call across every variant.)*

### 2. Joint Worst-Case Margin & Spread Check (Part B Step 7)
Across all **1,440 joint Cartesian combinations** (`9` defensible Step 1 × `10` defensible Step 2 × `16` defensible Step 3 specifications):
- **Zero call flips (`0 / 1,440`)**.
- District-by-district total exposure range, ceiling `C`, worst-case safety margin, and Part B Step 7 thin-margin flag (`gap < 2 * spread`):
  - **Aurland (`RESERVE_HOLD`)**: Golden `5992.4` vs `5840.0` (`+152.4`), joint range `[5854.5, 6047.3]` (`spread = 192.8`), **worst-case margin `+14.5` MWh** (`22_26_F6_huber + dist_spec_twfe + emp_rescaled_kdf`). *Thin-margin note (`152.4 < 2 × 192.8`): note only, every defensible combination stays strictly above `5840.0`.*
  - **Gloppen (`RESERVE_HOLD`)**: Golden `5042.8` vs `4780.0` (`+262.8`), joint range `[4909.4, 5085.0]` (`spread = 175.6`), **worst-case margin `+129.4` MWh**. *Thin-margin note (`262.8 < 2 × 175.6`): note only.*
  - **Norddal (`CERTIFY`)**: Golden `3944.4` vs `4120.0` (`-175.6`), joint range `[3917.8, 3970.4]` (`spread = 52.6`), **worst-case margin `+149.6` MWh** (not thin).
  - **Stryn (`CERTIFY`)**: Golden `2802.3` vs `3180.0` (`-377.7`), joint range `[2771.8, 2830.9]` (`spread = 59.1`), **worst-case margin `+349.1` MWh** (not thin).
  - **Sunnylven (`RESERVE_HOLD`)**: Golden `4940.9` vs `3950.0` (`+990.9`), joint range `[4745.7, 5014.7]` (`spread = 268.9`), **worst-case margin `+795.7` MWh** (not thin).
  - **Volda (`CERTIFY`)**: Golden `2791.3` vs `2940.0` (`-148.7`), joint range `[2769.3, 2819.1]` (`spread = 49.8`), **worst-case margin `+120.9` MWh** (not thin).

### 3. Convention Check, Prompt-Instruction Replay, Literal Population, Reproducibility, Anomalies & Rebuild Check
- **Convention Check (Part B Step 5)**: Every deciding rule is either **stated** in Protocol NK-2028-B4 (`§2.1` 366 days / 35,136 q-hrs, `§2.2` active roster, `§2.3` revision precedence & test exclusion, `§3.0` additive identity, `§3.2` 2027 moratorium & zero-sum sub-bus baseline, `§3.3` one-sided overshoot, `§4.1` `Total <= C`, `§5.1` historical out-of-sample cross-check standard) or **forced** by data identities (`F1`, `F2`, `F3`, within-R² reset timing). Zero unstated or contradicted deciding rules.
- **Prompt-Instruction Replay & Literal Population (Part B Step 6 & Rule 4)**: Every prompt ask (6 Nordfjord Kraftsamvirke supply districts' 2028 Elhub compliance status, district CSV with annual exposure breakdown, spreadsheet opening on verdict and drivers, clean Python script reproducing 2028 figures from raw exports) is followed literally. Pricing the literally named population by the blocks' steps yields the exact golden call.
- **Reproducibility & Seeds (Part B Step 9)**: The golden pipeline is 100% deterministic closed-form arithmetic (OLS, exact two-way demeaning TWFE, analytical Normal overshoot) with no stochastic step. Testing Monte Carlo simulation of empirical convolution (500,000 draws) across 3 seeds (`42`, `1337`, `20280101`) holds the exact certification call and stays inside all bands (Aurland `1706.0–1715.3`, Gloppen `1221.8–1252.8`, Sunnylven `1884.9–1896.1`).
- **Data Anomalies (Part B Step 10)**: Mixed date formats, mixed kWh/MWh and kW/MW units, `CANCELLED_TEST` rows, repeated `R0` SFTP replays (`multi_r0_diff = 0`), `R1` revisions, and `6` inactive meters (`active_2028='N'`) all have explicit policies in Protocol §2.2–§2.3 and clean deterministic handling in `nordfjord_elhub_staging_etl.py`.
- **Rebuild Completeness (Rule 6)**: The Step-by-Step blocks rebuild every single figure independently with one tiny precision note: in Independent Step 1 sub-step 4, specifying unbiased OLS residual variance (`ddof = p`) for `sigma^2` ensures Gloppen (`2436.05 -> 2436.1`) and Stryn (`2115.46 -> 2115.5`) rebuild to exact 0.1 MWh without guessing `ddof=1` (`2436.04`/`2115.45`).

---

## Fix
- **Where**: `solution` (answer blocks in `submission.md` only). `prompt`: **none**. `input_files`: **none**.
- **Exact changes**:
  1. **Band widening (Supplementary Answers & Step-by-Step Step 3)**:
     - Widen **Aurland E3 band** from `1695.0 to 1915.0 MWh` to **`1670.0 to 1915.0 MWh`** so combining Valid Route 6 (ANOVA DF-corrected `kappa_df`) with Valid Route 3 (empirical rescaled hourly residuals, `1677.7` MWh, and Fourier-4 variant `1686.5` MWh) lands cleanly inside the graded band while remaining `>700` MWh above every wrong approach (`<= 965.1` MWh).
     - Widen **Gloppen E3 band** from `1225.0 to 1455.0 MWh` to **`1215.0 to 1455.0 MWh`** so DF-corrected direct empirical PQ 15-min excess (`1220.9` MWh) lands cleanly inside the graded band while remaining `>550` MWh above every wrong approach (`<= 660.1` MWh).
  2. **Rebuild exactness note (Step-by-Step Step 1 sub-step 4)**:
     - Change `"including the daily weather load variance Jensen term alpha*sigma^2"` to `"including the daily weather load variance Jensen term alpha*sigma^2 (using unbiased OLS residual variance RSS / (n - p))"` so Gloppen (`2436.1`) and Stryn (`2115.5`) reproduce identically to 0.1 MWh on independent rebuild.
  3. *(Optional polish in Combine item 3)*: Note that stacking DF-corrected `kappa_df` with empirical rescaled hourly residuals yields a joint worst-case margin of `+14.5` MWh on Aurland (still strictly `RESERVE_HOLD`, zero flips).
