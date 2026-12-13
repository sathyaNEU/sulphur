# Holistic Audit v6 (Determinism Mode) — `ag_task13`

- **Workspace**: `/tmp/holistic-ag_task13-determinism-wdijpl25`
- **Audit Mode**: `determinism` (pre-platform pass: Step 0, Part A, Part B, plus Gates A–E; difficulty/Part C/Part D not priced)
- **Manifest MD5s**:
  - `prompt.txt`: `8562b580b406fcc0800d862bb20541ea`
  - `target.zip`: `54cb0e14dfe681dc93c07c39a1456a7c`
  - `submission.md`: `8a4f8551bdc5a63f9a1880cc0a8ad726`

## Summary Verdict & Disposition

- **Verdict**: **DETERMINISTIC (SOLUTION_WRONG)**
  - The 6-district compliance recommendation (**Certify**: Norddal, Stryn, Volda; **Statutory Reserve Hold**: Aurland, Gloppen, Sunnylven) is **uniquely forced** by the prompt and shipped files (`0` call flips across 36 single-step forks and across all defensible joint Step 1 × Step 2 × Step 3 combinations). Every headline E1, E2, E3, and combined total figure reproduces to `0.0–0.1 MWh` from the raw inputs.
  - However, the solution blocks contain repairable defects (`SOLUTION_WRONG`): the stated Step 3 (`E3`) bands exclude strictly more rigorous, lower-bias/lower-RMSE rivals (DF-corrected support ratio, additive orthogonal variance decomposition, and exact empirical convolution — all of which keep the identical certification call and sit 565–1,400 MWh above every wrong approach); Step 1 and Step 3 prose omit minor rebuild rules; Combine items 2–3 and Alternatives Box Tempting Wrong Approach 2 contain internal consistency mismatches; and `inputs/nordfjord_tariff_protocol_nk2028.pdf` Page 2 renders Schedule A's table header row in invisible white text (`#FFFFFF`) on a white background with no `"Schedule A"` title.
- **Disposition**: **SEND_BACK** *(narrow pre-platform repair: 1 PDF visual rendering fix in `target/` for the invisible white-on-white Schedule A header row on Page 2 of `nordfjord_tariff_protocol_nk2028.pdf`, plus `FIX_NOW` answer-block edits in `submission.md`; zero changes needed to `prompt.txt`, data values, ceilings, or golden recommendation. If the PDF visual header defect is waived because `pdftotext` extracts the invisible text, the determinism/answer-block repairs alone are `FIX_NOW`.)*

## Audit Lines

- **correctness**: `minor_errors` (all 18 headline figures E1/E2/E3, 6 combined totals, and 6 compliance calls reproduce exactly from the raw inputs; 4 supporting-claim/band defects found in Part A step 6: Step 3 bands too narrow for unbiased rivals, TWA2 `0.7840` error & totals mismatch its stated OU component, Combine item 2 undercounts flipped districts in prose, Combine item 3 overstates worst-case margin as `120.7 MWh` on Volda vs actual `+34.5 MWh` on Aurland)
- **figures_checked**: 48 (6 E1 + 6 E2 + 6 E3 + 6 E_total + 6 margins + 6 compliance calls + 6 valid routes + 2 tempting wrong approaches + 4 cross-check/hurried diagnostics F1/F2/F3/omissions)
- **mismatches**:
  1. **Alternatives Box, Tempting Wrong Approach 2**: Claims combined error `0.7840` (`41x` worse) and district totals `Aurland 4479.4, Gloppen 4083.3, Norddal 4950.1, Stryn 4834.2, Sunnylven 3234.2, Volda 3621.5 MWh` for `Fourier-6 + CS OLS (no meter FE, no 2028 reset) + continuous-time OU`. In code, `0.7840 = (0.5937 + 0.1319 + 1.6265)/3` uses **pooled-kappa's** F3 error (`1.6265`), whereas OU's actual F3 error is `0.6168` (mean error `0.4475`, `23x` worse). Recomputed totals for `F6+dow + CS_dm(no-reset) + OU` are `Aurland 4278.4, Gloppen 3533.9, Norddal 4874.6, Stryn 4794.9, Sunnylven 2979.7, Volda 3542.8 MWh` (still inverting all 6 districts).
  2. **Combine item 2 prose**: States *"omitting Step 1 flips Aurland and Norddal (certifying Aurland, Stryn); omitting Step 2 flips Gloppen and Stryn (certifying Aurland, Gloppen, Norddal, Volda); omitting Step 3 flips Sunnylven and Volda (certifying Aurland, Gloppen, Sunnylven)"*. The parenthetical certified sets are exact, but the named flipped districts are incomplete: omitting Step 1 flips **Aurland, Norddal, and Volda** (Volda rises to `3025.7 > 2940.0`, HOLD); omitting Step 2 flips **Aurland, Gloppen, and Stryn** (Aurland drops to `5731.5 <= 5840.0`, CERTIFY); omitting Step 3 flips **all six districts**.
  3. **Combine item 3 worst-case margin claim**: Claims *"thinnest worst-case margin 120.7 MWh on Volda"*. When strictly more rigorous Step 3 rivals (`DF-corrected kappa`, `Empirical convolution`, `Additive orthogonal variance decomposition`) are included, the call still never flips, but the thinnest margin is on **Aurland**: `+43.5 MWh` single-step (`DF_corr_ratio_mu`), `+34.5 MWh` joint worst-case (`VR1 + DistTWFE + DF_corr_ratio_mu`).
  4. **Step 3 (`E3`) stated bands in Supplementary Questions & Step-by-Step**: Author's naive `kappa = SD(r15)/SD(r60)` has a proven `+1.95%` upward degrees-of-freedom bias (`MC mean 2.7688 vs true 2.7160` on Sunnylven) from subtracting 72 campaign means and 23 hour-of-day means from `r60`. Strictly more rigorous, lower-RMSE estimators (`DF_corr_ratio_mu`, `Additive_ortho_DF`, `Additive_ortho_Raw`, `EmpConvolve_mu`) land `35–120 MWh` below the author's lower bounds on Aurland, Gloppen, and Sunnylven while keeping the exact same call.
  5. **Minor diagnostics rounding/definition**: Step 1 ISO-week 2021–2025 F1 is `0.6262` (author `0.6277`); Step 2 TWFE F2 is `0.0026` by-class / `0.0184` by-district (author `0.0363`); Combine sums `Gloppen 5042.8` and `Sunnylven 4940.9` come from unrounded components (`5042.83` and `4940.88`) vs 1-dp displayed sums (`5042.9` and `4940.8`).
- **decision_reproduces**: `true` (all 6 compliance verdicts and all 18 headline figures E1/E2/E3 reproduce cleanly)
- **determinism**: `pinned` *(for the committed compliance recommendation and under fair bands; the author's current E3 bands in `submission.md` must be widened as a `FIX_NOW` block edit so defensible Step 3 rivals are not penalized)*
- **unpinned_forks**: `none` for the compliance recommendation (`0` call flips). **Band-escaping defensible Step 3 rivals** (all keeping the exact golden call `CERTIFY: Norddal, Stryn, Volda; HOLD: Aurland, Gloppen, Sunnylven`, and all cleanly accommodated by widening E3 bands in `submission.md` while keeping 565–1,400 MWh separation from every wrong method):
  - `F3.4_DFcorr_Ratio_mu` (unbiased ANOVA df `71*23` for `r60`, `71*96` for `intra`; 41% lower RMSE than author): Aurland `1697.7` (band `1752.4–1877.4`), Gloppen `1258.8` (band `1293.3–1419.8`), Sunnylven `1944.2` (band `2016.4–2151.5`), Norddal `82.1`, Stryn `106.0`, Volda `171.2` — **Call: same** (Aurland margin `+43.5 MWh`).
  - `F3.3_EmpConvolve_mu` (non-parametric convolution $X_{60,\text{hourly}} + (\text{PQ}_{15} - \text{PQ}_{60})$; beats author on F3: `0.0098` vs `0.0147`): Aurland `1712.5`, Gloppen `1238.5`, Sunnylven `1896.9`, Norddal `77.5`, Stryn `108.7`, Volda `185.6` — **Call: same** (Aurland margin `+58.3 MWh`). With DF-adjusted intra (`EmpConv_DF`): Aurland `1748.4`, Gloppen `1267.6`, Sunnylven `1940.5`, Norddal `79.0`, Stryn `111.1`, Volda `186.5` — **Call: same**.
  - `F3.1_AdditiveOrtho_DF` ($\sigma_{15}^2 = \text{Var}(X_{60,\text{hourly}}) + \widehat{\text{Var}}_{\text{unbiased}}(\text{PQ}_{15}-\text{PQ}_{60})$; 65% lower RMSE than author): Aurland `1787.0`, Gloppen `1255.9`, Sunnylven `1963.1`, Norddal `82.9`, Stryn `113.8`, Volda `170.9` — **Call: same** (Aurland margin `+132.8 MWh`). Unadjusted (`F3.2_AdditiveOrtho_Raw`, identical F3 `0.0147`): Aurland `1750.5`, Gloppen `1227.2`, Sunnylven `1919.7` — **Call: same** (Aurland margin `+96.3 MWh`).
  - `F3.6_Window2026_Both` (2026-only for hourly imbalance & PQ): Aurland `1914.8`, Gloppen `1439.0`, Sunnylven `2130.1`, Norddal `89.5`, Stryn `121.4`, Volda `185.4` — **Call: same** (Volda margin `+137.0 MWh`).
  - `F3.7_HourOfDay_Heterosk` (24 hour-of-day `mu_h, sd_h, kappa_h`): Aurland `1893.5`, Gloppen `1452.8`, Sunnylven `2167.4`, Norddal `88.1`, Stryn `114.0`, Volda `171.4` — **Call: same**. Additive HOD DF (`Add_HOD_DF`): Aurland `1792.5`, Gloppen `1260.6`, Sunnylven `1967.3` — **Call: same**.
- **giveaways**: `none` (0 hits of golden 2028 figures or compliance verdicts in any PDF, XLSX, JSON, or PY file; `nordfjord_elhub_staging_etl.py` performs raw ingestion, unit/date normalization, watermark dedup, and descriptive historical health summaries only — no 2028 modeling or threshold evaluation)

---

## Step 0: Pre-flight

- **Answer present**: PASS. Final recommendation, supplementary answers, step-by-step, and alternatives box are complete with numerical values.
- **Inputs belong to this task**: PASS. All 14 shipped files match Nordfjord Kraftsamvirke BA, Protocol NK-2028-B4, the 6 balancing districts (`Aurland`, `Gloppen`, `Norddal`, `Stryn`, `Sunnylven`, `Volda`), and the 2028 Elhub transition.

---

## Part A: Solution Correctness (Derive, Then Compare)

### Independent Ingestion Verification
Independent raw CSV cleaning matches `nordfjord_elhub_staging_etl.py` (`warnings=0`, `parse_error_rows=0`, `quarantined_rows=0`, `alignment_fanout_slots=0`, `polarity_clamped_rows=0`):
- Same-revision nightly SFTP replays have `max_diff == 0.0` across all 4,635 feeder, 2,800 meter, 8,434 hourly-imbalance, and 380 maritime multi-row groups.
- Formal `R1` amendments always carry strictly higher `batch_epoch` and `pull_timestamp` than `R0`.
- All 6 inactive meters (`active_2028 = N`) have `0` rows in `ci_meter_monthly_reconciliation_2023_2026.csv` and `ct_calibration_field_register_2023_2026.csv`.
- Clean staged counts: `13,146` district-days (`2,191` × 6 districts, 3 feeders/district), `2,196` contracted 2028 maritime days (`366` × 6), `20,160` balanced meter-months (`420` active meters × 48 months), `663` completed calibration visits, `105,120` hourly imbalance rows (`17,520` × 6), `124,416` 5-minute PQ rows (`72` complete 288-slot campaigns × 6).

### Headline Comparison Table (MWh, 2028)

| District | E1 Independent (`doy/ylen` / `doy/365.25`) | E1 Author | E2 Independent | E2 Author | E3 Independent (`Add_DF` / `Ratio`) | E3 Author | Total (Author) | Ceiling C | Margin (`Tot-C`) | Call |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Aurland | 3531.3 / 3533.3 | 3533.3 | 652.5 | 652.5 | 1787.0 / 1806.6 | 1806.6 | 5992.4 | 5840.0 | +152.4 | **RESERVE_HOLD** |
| Gloppen | 2434.7 / 2436.1 | 2436.1 | 1258.2 | 1258.2 | 1255.9 / 1348.6 | 1348.6 | 5042.8 | 4780.0 | +262.8 | **RESERVE_HOLD** |
| Norddal | 3246.8 / 3248.5 | 3248.5 | 609.2 | 609.2 | 82.9 / 86.7 | 86.7 | 3944.4 | 4120.0 | -175.6 | **CERTIFY** |
| Stryn | 2114.3 / 2115.5 | 2115.5 | 574.0 | 574.0 | 113.8 / 112.8 | 112.8 | 2802.3 | 3180.0 | -377.7 | **CERTIFY** |
| Sunnylven | 2283.8 / 2284.9 | 2284.9 | 577.2 | 577.2 | 1963.1 / 2078.7 | 2078.7 | 4940.9 | 3950.0 | +990.9 | **RESERVE_HOLD** |
| Volda | 2083.7 / 2084.8 | 2084.8 | 532.8 | 532.8 | 170.9 / 173.6 | 173.6 | 2791.3 | 2940.0 | -148.7 | **CERTIFY** |

- **Step 1**: First-principles derivation with `2*pi*(doy-1)/year_len` gave `3531.3–2083.7` (within 0.06% of author, inside bands); `2*pi*doy/365.25` reproduces all 6 author figures to `0.0 MWh` and `F1 = 0.0066`.
- **Step 2**: Independent TWFE (`EV_FAST_HUB 0.003202, AQUA_INVERTER 0.002006, COMMERCIAL_HV 0.000782 /mo`) with 2027 moratorium + 2028 reset replay reproduces all 6 author figures to `0.05 MWh`.
- **Step 3**: Multiplicative ratio scaling (`kappa = 2.3464, 2.3549, 1.2526, 1.3289, 2.7755, 1.0674`) with Gaussian integral at `mu = hourly_mean_mw` reproduces all 6 author figures to `0.0 MWh` and `F3 = 0.0147`. Independent additive orthogonal variance decomposition (`Add_DF`) and empirical convolution (`EmpConvolve_mu`) differ on Gloppen/Sunnylven/Aurland because they avoid the `+1.95%` DF bias in naive `kappa`; outcome is **both defensible** (carried into Part B).

### Verification of Author's Alternatives Box & Step-by-Step Sub-Steps
- **Valid Route 1** (S1 2022–2026, 6 Fourier harmonics, Huber quadratic): `Aur 3526.3, Glo 2436.1, Nor 3248.5, Str 2116.3, Sun 2277.1, Vol 2080.4` — **EXACT**, inside band, same call.
- **Valid Route 2** (S1 2021–2026, unconstrained intercept): `Aur 3533.6, Nor 3248.4` — **EXACT**, inside band, same call.
- **Valid Route 3** (S2 first-differences net of district-month means): `Aur 659.2, Glo 1269.9, Nor 616.2, Str 578.5, Sun 585.3, Vol 539.3` — **EXACT**, inside band, same call.
- **Valid Route 4** (S2 throughput-weighted WLS TWFE, 2024–2026): `Glo 1256.7, Str 573.6` — **EXACT**, inside band, same call.
- **Valid Route 5** (S3 Fourier-4 PQ diurnal + empirical rescaled hourly): `Aur 1805.6, Glo 1327.7, Sun 2095.9, Vol 194.0` — **EXACT**, inside band, same call.
- **Valid Route 6** (S3 campaign-mean + slot-median detrended PQ + variance-matched Student-t `df=40`): `Sun 2096.8, Vol 192.8` — **EXACT**, inside band, same call.
- **Tempting Wrong Approach 1 (Reflex)**: ISO-week (`3280.0, 2291.9, 3759.0, 2377.2, 2151.1, 2319.3`) + 2026 flat meter (`391.6, 726.4, 703.9, 1596.6, 387.5, 620.1`) + i.i.d. `sqrt(4)` (`965.1, 660.1, 1088.7, 1018.6, 493.2, 2451.7`) = `4636.7, 3678.4, 5551.6, 4992.3, 3031.8, 5391.0` — **EXACT**; certifies Aurland, Gloppen, Sunnylven (inverts all 6); pin holds (`F1=0.6262/0.6277, F2=1.0000, F3=1.9447`, mean `1.1908` vs `0.0192`, Protocol Section 5.1).
- **Tempting Wrong Approach 2**: **PARTIAL MISMATCH** (see `mismatches` #1 above). Individual hurried sub-steps reproduce cleanly (`F6+dow`: `Aur 3366.6, Nor 3635.0, F1=0.5937`; CS OLS with district-month FE: `0.00293, 0.00176, 0.00057`, `Glo 1121.4` with reset; AR1/OU `r = ac1^0.25`: `Sun 2.7, Vol 159.5`; mean-pooled `kappa=1.8543`: `Sun 323.5, Vol 1943.2, F3=1.6265`), and the pin holds decisively (`F3(OU) = 0.6168`, mean `0.4475` vs `0.0192`), but the combined totals and `0.7840` error in TWA2 must be corrected.

---

## Part B: Determinism, Fork Battery (36 Forks), and Gates A–E

### 1. Fork List (36 Rows Run in Code)

| # | Axis | Fork / Rival | Key Figures (MWh: Aur / Glo / Nor / Str / Sun / Vol) | Leaves Stated Band? | Flips Call? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | S1 Strongest Rival A (grain) | Feeder-level 2-stage quadratic (18 feeders separately) | 3533.4 / 2436.1 / 3250.7 / 2116.6 / 2285.0 / 2085.8 | No | No (min +147.8) | Defensible, inside band |
| 2 | S1 Strongest Rival B (family) | Direct nonlinear loss model (dow/season × tonnes + tonnes²) | 3529.4 / 2439.3 / 3258.2 / 2115.7 / 2288.7 / 2095.1 | No | No (min +138.5) | Defensible, inside band |
| 3 | S1 Window | Train 2023–2026 | 3530.2 / 2433.0 / 3247.8 / 2120.7 / 2277.1 / 2076.5 | No | No (min +149.3) | Defensible, inside band |
| 4 | S1 Window | Train 2024–2026 | 3527.9 / 2433.4 / 3239.7 / 2119.7 / 2273.6 / 2068.8 | No | No (min +147.0) | Defensible, inside band |
| 5 | S1 Fitted form | Cubic resistive loss (`L, L², L³`) | 3533.8 / 2434.3 / 3248.7 / 2112.9 / 2285.2 / 2084.4 | No | No (min +149.2) | Defensible, inside band |
| 6 | S1 Fitted form | Power-law loss (`a * L^p`, log-OLS) | 3465.2 / 2397.1 / 3263.5 / 2131.3 / 2244.8 / 2099.0 | No | No (min +84.3) | Refuted: 1.9× RMSE, 8.3× peak-day error, non-physical ($I^2R$) |
| 7 | S1 Fitted form | Unconstrained no-load intercept (`c0 + bL + aL²`, VR2) | 3533.6 / 2434.8 / 3248.4 / 2113.0 / 2285.7 / 2084.7 | No | No (min +148.9) | Defensible, inside band |
| 8 | S1 Order of ops | Omit Jensen variance term (`alpha * sigma²`) | 3530.8 / 2433.8 / 3246.1 / 2113.3 / 2282.8 / 2082.8 | No | No (min +149.9) | Inside band |
| 9 | S1 Trend | Add linear time trend to load equation | 3508.7 / 2426.1 / 3246.5 / 2137.2 / 2260.5 / 2060.0 | No | No (min +127.8) | Insignificant HAC `t_NW` (-1.91 to +1.79 on 5/6 districts); inside band |
| 10 | S1 Calendar | Month dummies + month×weekend instead of Fourier | 3533.3 / 2435.6 / 3248.9 / 2115.4 / 2284.9 / 2084.8 | No | No (min +148.8) | Defensible, inside band |
| 11 | S1 Calendar | Single weekend dummy (collapse Mon–Fri) | 3512.2 / 2423.5 / 3247.1 / 2114.9 / 2274.0 / 2084.2 | No | No (min +131.3) | Refuted: Friday drop `-10.3 MWh`, `t = -23.7 to -28.7`; inside band |
| 12 | S1 Estimator | Cochrane–Orcutt AR(1) GLS on daily load (`rho≈0.52`) | 3531.7 / 2434.9 / 3248.6 / 2115.4 / 2284.8 / 2085.2 | No | No (min +148.4) | Defensible, inside band |
| 13 | S1 Calendar phase | Exact leap-aware `2*pi*(doy-1)/year_len` | 3531.3 / 2434.7 / 3246.8 / 2114.3 / 2283.8 / 2083.7 | No | No (min +148.7) | Defensible, inside band |
| 14 | S2 Strongest Rival (pooling) | District-specific TWFE (`gamma_{d,c}` separate per district) | 650.5 / 1264.7 / 607.4 / 569.5 / 581.6 / 532.7 | No | No (min +148.9) | Defensible, inside band |
| 15 | S2 Estimator | Meter FE only (omit district-month FE) | 642.2 / 1240.7 / 598.6 / 567.2 / 564.9 / 522.6 | No | No (min +142.1) | Refuted: district-month FE $F(282,19455)=75.45, p\approx 0$ |
| 16 | S2 Weights | Throughput-weighted WLS TWFE (2023–2026) | 652.8 / 1258.2 / 609.2 / 574.1 / 577.3 / 533.1 | No | No (min +148.5) | Defensible, inside band |
| 17 | S2 Form / Weights | Direct MWh level regression (`billed²`-weighted) | 653.0 / 1258.3 / 609.3 / 574.2 / 577.5 / 533.4 | No | No (min +148.2) | Defensible, inside band |
| 18 | S2 Denominator | `disc / subbus_alloc` TWFE with exact gross-up `gτ/(1-gτ)*billed` | 655.4 / 1252.9 / 616.2 / 578.7 / 576.2 / 534.5 | No | No (min +147.1) | Defensible, inside band |
| 19 | S2 Denominator | `disc / subbus_alloc` direct (`gτ * subbus_seas`, un-grossed) | 629.9 / 1212.1 / 590.9 / 559.9 / 559.8 / 518.6 | **Yes** (Aur, Glo, Sun) | No (min +129.8) | Pinned by math: ignores $d/(1+d)$ curvature (`quad=-7.2e-6` vs `-8e-7` on `disc/billed`) |
| 20 | S2 Throughput | 2026-only monthly `billed_mwh` for 2028 projection | 653.7 / 1255.6 / 609.2 / 574.3 / 577.0 / 532.6 | No | No (min +149.0) | Defensible, inside band |
| 21 | S2 Throughput | Flat meter annual mean (ignore 1.38× seasonality) | 647.6 / 1262.8 / 589.5 / 545.7 / 577.1 / 519.1 | **Yes** (Nor, Str) | No (min +147.5) | Refuted by 1.38× winter/summer seasonality (`25.45` Jan vs `18.43` Jul) |
| 22 | S2 Boundary/Leap | Adjust Feb 2028 throughput by `29/28.25` for leap day | 654.6 / 1261.0 / 611.5 / 576.2 / 579.1 / 534.7 | No | No (min +146.9) | Defensible, inside band |
| 23 | S2 Boundary/Clock | Continuous fractional `tau = (obs_15 - cal_date)/30.4375` | 653.8 / 1264.5 / 610.8 / 575.6 / 578.1 / 534.5 | No | No (min +147.1) | Defensible, inside band |
| 24 | S2 Boundary/Clock | Reset `tau=0` in month *after* calibration (`m_cal + 1`) | 671.7 / 1221.7 / 662.6 / 750.5 / 605.1 / 581.9 | **Yes** (4 dist) | No (min +99.7) | Refuted by data: EV drop occurs at `m_cal` (`-0.0774`), not `m_cal+1` (`+0.0030`) |
| 25 | S2 Population/FE | Include estimated meter FEs in 2028 forecast | 643.1 / 1241.7 / 599.2 / 578.0 / 563.3 / 533.9 | No | No (min +143.0) | Ruled out by Protocol 3.2 (sub-bus offsets are not net loss); inside band |
| 26 | S2 Window | TWFE restricted to 2025–2026 | 652.6 / 1258.6 / 609.4 / 574.1 / 577.3 / 532.7 | No | No (min +148.9) | Defensible, inside band |
| 27 | **S3 Strongest Rival A** | **Additive orthogonal variance (`Var(X_60_hi) + Var_df(PQ_15 - PQ_60)`)** | **1787.0 / 1255.9 / 82.9 / 113.8 / 1963.1 / 170.9** | **Yes** (Glo, Sun) | **No** (min +132.8) | **MORE RIGOROUS (65% lower RMSE); widen E3 band (`FIX_NOW`)** |
| 28 | **S3 Strongest Rival A2** | **Additive orthogonal raw (`Var(X_60_hi) + Var(PQ_15 - PQ_60)`)** | **1750.5 / 1227.2 / 81.4 / 111.4 / 1919.7 / 170.0** | **Yes** (Aur, Glo, Sun) | **No** (min +96.3) | **Defensible (`F3=0.0147`, camp-mean invariant); widen E3 band** |
| 29 | **S3 Strongest Rival B** | **Exact empirical convolution (`X_60_hi + (PQ_15 - PQ_60)`)** | **1712.5 / 1238.5 / 77.5 / 108.7 / 1896.9 / 185.6** | **Yes** (Aur, Glo, Sun) | **No** (min +58.3) | **MORE RIGOROUS (non-parametric, beats author `F3=0.0098 vs 0.0147`); widen E3 band** |
| 30 | **S3 Strongest Rival C** | **ANOVA DF-corrected `kappa_df` (`71*23` & `71*96` df) × `sd_hi`** | **1697.7 / 1258.8 / 82.1 / 106.0 / 1944.2 / 171.2** | **Yes** (Aur, Glo, Sun) | **No** (min +43.5) | **MORE RIGOROUS (removes +1.95% DF bias, 41% lower RMSE); widen E3 band** |
| 31 | **S3 Strongest Rival C2** | **Fourier-4 PQ diurnal + DF-corrected `kappa_df`** | **1703.2 / 1261.5 / 81.9 / 106.4 / 1954.8 / 171.1** | **Yes** (Aur, Glo, Sun) | **No** (min +49.0) | **Defensible; widen E3 band** |
| 32 | S3 Mean convention | Zero-mean (`mu = 0`) with author's `kappa` | 1770.8 / 1296.1 / 84.0 / 103.3 / 1993.7 / 157.8 | **Yes** (Sun, Vol) | No (min +116.6) | Weakened by data: `mu_hi > 0` in 12/12 dist-yrs (`p=0.00024`, pooled `t_NW>6`) & Protocol 3.3 |
| 33 | S3 Window | 2026-only for both hourly imbalance & PQ | 1914.8 / 1439.0 / 89.5 / 121.4 / 2130.1 / 185.4 | **Yes** (Aur, Glo) | No (min +137.0) | Defensible; widen upper E3 band |
| 34 | S3 Heteroskedasticity | Hour-of-day specific `(mu_h, sd_h, kappa_h)` (and `Add_HOD_DF`) | 1893.5 / 1452.8 / 88.1 / 114.0 / 2167.4 / 171.4 | **Yes** (Aur, Glo, Sun) | No (min +151.0) | Defensible; widen E3 band (`Add_HOD_DF`: 1792.5/1260.6/1967.3) |
| 35 | S3 Tail family | MLE-fitted Student-t on PQ 15-min + Empirical rescaled hourly | 1817.0 / 1350.9 / 87.9 / 121.4 / 2080.9 / 175.0 | No | No (min +147.4) | Defensible, inside band (`EmpRescaled`: 1786.9/1314.4/74.6/95.9/2068.5/193.8) |
| 36 | S3 Single-archive / Invalid | Direct PQ empirical `mu=0` (ignores `hourly_imbalance` archive) | 1632.6 / 1120.6 / 68.2 / 93.6 / 1788.2 / 128.4 | **Yes** (4 dist) | **Yes** (Aur: 5818.4) | **PINNED OUT**: drops entire 17,520-hr settlement archive (Protocol 5.1 forbids single-archive summaries) & drops `+0.039 MW` mean; adding `mu_hi` restores HOLD (`5851.4`) |

### 2. Why Step 3 Strongest Rivals Beat Naive `kappa` (Monte Carlo Proof)
In `substation_pq_5min_samples_2025_2026.csv`, subtracting 72 campaign means and 288 diurnal slot means removes `95 / 1728 = 5.5%` of residual degrees of freedom from the 60-minute block averages (`r60`, shrinking `sd60_naive` by `-2.75%`), while removing only `1/72 = 1.4%` from the orthogonal intra-hour deviations (`intra = r15 - r60`, invariant to campaign means). Monte Carlo validation (100 replicates at Sunnylven parameters `true_sd60 = 1.7080, true_sd_intra = 4.3130, true_kappa = 2.7160`):
- `kappa_naive` (author): mean `2.7688` (**`+1.95%` upward bias**), `sd15` RMSE `0.1134 MW`
- `kappa_df` (`71*23` & `71*96` df): mean `2.7188` (`+0.10%` bias), `sd15` RMSE `0.0673 MW` (**41% lower RMSE**)
- `Additive_ortho_DF` (`sqrt(sd_hi² + var_intra_df)`): `sd15` RMSE `0.0391 MW` (**65% lower RMSE**; valid because DF-corrected `sd_pq60` matches `sd_hi` to within 0.3%–1.7% on all 6 districts!)
- `EmpConvolve_mu`: achieves **`F3 = 0.0098`** (beating author's `0.0147`) with zero distributional assumption.

### 3. Joint Margin & Thin-Margin Note (Part B Step 7)
Across ALL defensible (unrefuted) variants in Steps 1, 2, and 3 combined simultaneously:
- **Aurland** (`C = 5840.0`, HOLD): defensible range **`[5874.5, 6104.0]`** (`VR1 3526.3 + DistTWFE 650.5 + DFcorr_Ratio_mu 1697.7 = 5874.5`; even adding the insignificant load trend `3508.7` gives `5856.9 > 5840.0`). **0 flips**, worst-case margin **`+34.5 MWh`** (thin-margin note under `improve`: author margin `152.4 < 2 × spread 229.5`).
- **Gloppen** (`C = 4780.0`, HOLD): defensible range **`[4913.6, 5156.7]`**. **0 flips**, worst-case margin **`+133.6 MWh`** (thin-margin note: `262.8 < 2 × spread 243.1`).
- **Norddal** (`C = 4120.0`, CERTIFY): `[3903.8, 3969.2]`, worst-case margin `+150.8 MWh`.
- **Stryn** (`C = 3180.0`, CERTIFY): `[2754.5, 2837.3]`, worst-case margin `+342.7 MWh`.
- **Sunnylven** (`C = 3950.0`, HOLD): `[4706.6, 5037.7]`, worst-case margin `+756.6 MWh`.
- **Volda** (`C = 2940.0`, CERTIFY): `[2736.8, 2827.5]`, worst-case margin `+112.5 MWh`.

### 4. Other Required Checks
- **Literal population as named**: Prompt asks *"Which supply districts can Nordfjord Kraftsamvirke certify as compliant for the 2028 Elhub transition, and which must go on statutory reserve hold?"*. Protocol Sections 1 & 2.2 pin all 6 districts, 18 active feeders, and 420 active 2028 meters (6 inactive meters have 0 historical rows). Pricing the literal population reproduces the exact golden call.
- **Prompt-instruction replay**: All 3 prompt sentences are followed literally by the golden solution; no departure changes a solver's call or figures. Note: exact filenames, CSV status tokens (`CERTIFY`/`RESERVE_HOLD` have 0 hits in inputs; Protocol uses `Compliant` / `Statutory Reserve Hold`), and `Margin` sign convention (`Total - Ceiling` vs `Ceiling - Total`) are unpinned in the prompt/Protocol and must be accepted flexibly.
- **Reproducibility / Seeds**: Author's entire pipeline is closed-form / deterministic (0 stochastic steps). Verified a 200,000-draw Monte Carlo Step 3 variant across seeds `42`, `2028`, and `99991`: identical call on all 3 seeds (`Aurland 1838.9/1820.8/1799.0`, `Sunnylven 2084.6/2096.6/2053.9`).
- **Constants check**: Every statutory constant (`366` days, `35,136` quarter-hours, `0.25` hr, 2027 zero-calibration moratorium, Schedule A `C` and `B`, 3 feeders and 70 active meters per district) is explicitly filed in `nordfjord_tariff_protocol_nk2028.pdf` and `elhub_zone_registry.json`.
- **Blocks rebuild on their own (Rule 6)**: Two unstated modeling details had to be inferred to match the author's exact 0.1 MWh point estimates: (a) Step 3 integrates a **Gaussian** distribution with mean equal to each district's observed 2025–2026 hourly mean imbalance `mu_hi` (rather than zero mean) and unadjusted `ddof=1` PQ SDs; (b) Step 1 uses `2*pi*doy/365.25` and `weekend * {sin, cos}(2*pi*doy/365.25)` for weekend-by-season interactions.
- **PDF Visual Defect (Gate B)**: In `inputs/nordfjord_tariff_protocol_nk2028.pdf` Page 2, the Schedule A table header row (`Balancing District | Primary Substation | Statutory Exposure Ceiling C (MWh/yr) | 15-Min Imbalance Tolerance Band B (MW)`) is rendered in **pure white text (`color=0xffffff`) on a white background** with `0` fill rectangles and no `"Schedule A"` heading above the table. Although `pdftotext`/`fitz` extract the text layer, any visual reader or multimodal PDF viewer sees a blank gap above the numeric rows.

---

## Fix (Exact Required Changes)

1. **`input_files` (`inputs/nordfjord_tariff_protocol_nk2028.pdf`, Page 2) — triggers `SEND_BACK`**:
   - Add a `"Schedule A — Statutory 2028 Exposure Ceilings and 15-Minute Tolerance Bands"` heading above the table on Page 2, and restore visible styling for the table header row (either a dark background fill behind the white text or dark `#111111` header text on light shading) so the column headers (`Balancing District`, `Primary Substation`, `Statutory Exposure Ceiling C (MWh/yr)`, `15-Min Imbalance Tolerance Band B (MW)`) are visible visually as well as in text extraction. Zero numbers or data change.
2. **`solution` (`submission.md`) — `FIX_NOW` answer-block edits**:
   - **Widen Step 3 (`E3`) bands** in `Supplementary Questions` item 3 and `Step-by-Step` Independent step 3.5 to admit the unbiased DF-corrected, additive-orthogonal, empirical-convolution, 2026-window, and hour-of-day heteroskedastic rivals (while preserving 565–1,400 MWh separation from every wrong method):
     - Aurland: `1695.0 to 1915.0 MWh` (was `1752.4 to 1877.4`)
     - Gloppen: `1225.0 to 1455.0 MWh` (was `1293.3 to 1419.8`)
     - Norddal: `67.5 to 110.4 MWh` (unchanged)
     - Stryn: `86.8 to 141.5 MWh` (unchanged)
     - Sunnylven: `1895.0 to 2170.0 MWh` (was `2016.4 to 2151.5`)
     - Volda: `165.0 to 200.5 MWh` (was `168.3 to 200.5`)
   - **Add missing rebuild sentences** in `Step-by-Step`:
     - Independent step 1.3: specify annual phase `2*pi*doy/365.25` and `weekend * {sin, cos}(2*pi*doy/365.25)` for weekend-by-season interactions.
     - Independent step 3.4: specify *"Integrate `0.25 * 35,136 * E[max(0, X_15 - B)]` under `X_15 ~ Normal(mu_hi, (kappa * sd_hi)^2)` using each district's observed 2025–2026 hourly mean imbalance `mu_hi` and unadjusted `ddof=1` PQ sample SDs."*
   - **Fix `Alternatives` box**:
     - Add valid routes for additive orthogonal variance decomposition (`Aurland 1787.0, Gloppen 1255.9, Sunnylven 1963.1`), exact empirical convolution (`Aurland 1712.5, Gloppen 1238.5, Sunnylven 1896.9`, `F3 = 0.0098`), and ANOVA DF-corrected `kappa_df` (`Aurland 1697.7, Gloppen 1258.8, Sunnylven 1944.2`).
     - Correct Tempting Wrong Approach 2: either replace OU with pooled `kappa = 1.854` to match `0.7840`, or keep OU and report its true recomputed totals (`Aurland 4278.4, Gloppen 3533.9, Norddal 4874.6, Stryn 4794.9, Sunnylven 2979.7, Volda 3542.8 MWh`) and true closed-archive error `0.4475` (`23x` worse than `0.0192`, with `F3(OU) = 0.6168`).
   - **Fix `Combine` items 2–3**:
     - Item 2: state *"omitting Step 1 flips Aurland, Norddal, and Volda (certifying Aurland, Stryn); omitting Step 2 flips Aurland, Gloppen, and Stryn (certifying Aurland, Gloppen, Norddal, Volda); omitting Step 3 flips all six districts (certifying Aurland, Gloppen, Sunnylven)."*
     - Item 3: update the worst-case margin claim to reflect `+34.5 MWh` on Aurland (`+43.5 MWh` single-step) across the expanded defensible battery including DF-corrected/additive/empirical-convolution Step 3 rivals.
   - **Gate B / E rubric-alignment note in `Supplementary Questions`**: note that Protocol wording (`Compliant` / `Statutory Reserve Hold`) is equivalent to `CERTIFY` / `RESERVE_HOLD` and that either `Margin` sign convention (`Total - Ceiling` or `Ceiling - Total`) is acceptable when clearly labelled.
3. **`prompt` (`prompt.txt`)**: **None** (no change required).
