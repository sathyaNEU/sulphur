# Determinism Check Report — `task4` (Holistic Audit v6, Determinism Mode)

- **Verdict:** `NOT_DETERMINISTIC`
- **Disposition:** `SEND_BACK`
- **Workspace:** `/tmp/holistic-task4-determinism-lq6nxuki` (13 input files; `prompt_rewritten: false`)
- **Audit Template:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` + Gates A–E (`guidelines/determinism_judge_system_prompt.md`) + Determinism Mode Rules 1–10
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `9d4cdcec607d784b0a6c0f6090f63d3f`
  - `target.zip`: `ccf71af1d350248eb17cac4aad194de2`
  - `submission.md`: `ebcdca388d53a728668e43faf3230d56`

---

## Audit Summary Lines (Holistic Audit v6)

- **`correctness`:** `fail` (core 11-lab Priority Yield ranking and flagship host call reproduce accurately, **but** `submission.md` contains four concrete factual/attribution errors: (1) Step 2.3 and Slide 4 misattribute the 11-lab consortium mean 24-month circularity gaps `0.06% / 17.89% / 17.84%` to Kyoto-Sakyo alone, where Kyoto-Sakyo's actual core-SKU gaps are `0.31% / 88.00% / 88.20%` and all-SKU gaps are `2.39% / 86.33% / 86.56%`; (2) Step 3.3, Slide 5, and the Alternatives Box state a literal low-risk pool-size 8 filter `(mean ward_acuity_score < 0.25, zero urgent triage flags)` whose computed figures are `0.1829 / 0.1762 / 0.2230 / 0.3298` rather than the claimed `0.1482 / 0.1403 / 0.1779 / 0.2957`; (3) Step 1.3 labels volume-weighted `WAPE` `2.21%` vs T12-proportional `WAPE` `6.56%` as `"MAPE"`—actual unweighted MAPE is `2.62%` vs `6.12%`—and describes 1-hop disjoint transfers as `"multi-hop"`; (4) Alternatives Box claims fail on two listed valid routes: Step 1 `First 16m` split flips `#1` to Kobe-Chuo `418.08` vs Kyoto-Sakyo `415.51`, and Step 3 `10 risk strata` at stratum-mean `p` gives Sakai-Minami `90,101` outside the `91,599–99,195` band.)
- **`figures_checked`:** `118` (all 11 labs × 7 numeric CSV columns = 77 table figures + 11 hygiene/count checks + 16 Step 1/2/3 diagnostic & headline figures + 14 Alternatives Box valid-route bounds and wrong-approach figures; all derived independently in `python3 -I` scripts in `work/` before comparison).
- **`mismatches`:** `11`
  1. Step 2.3 / Slide 4: Kyoto-Sakyo 24m circularity gap under GEKS-Fisher — author `0.06%` vs computed Kyoto-Sakyo `0.31%` (core) / `2.39%` (all); `0.06%` (`0.0618%`) is the **11-lab mean (core)**.
  2. Step 2.3 / Slide 4: Kyoto-Sakyo 24m circularity gap under monthly chained Fisher — author `17.89%` vs computed Kyoto-Sakyo `88.00%` (core) / `86.33%` (all); `17.89%` (`17.8925%`) is the **11-lab mean (core)**.
  3. Step 2.3 / Slide 4: Kyoto-Sakyo 24m circularity gap under monthly chained Tornqvist — author `17.84%` vs computed Kyoto-Sakyo `88.20%` (core) / `86.56%` (all); `17.84%` (`17.8411%`) is the **11-lab mean (core)**.
  4. Step 3.3 / Slide 5 / Box: Low-risk `k=8` observed Stage-1 positivity under stated filter `(mean ward_acuity_score < 0.25, zero urgent flags)` — author `0.1482` vs computed `0.1829` (`n = 1,416`).
  5. Step 3.3 / Slide 5: Low-risk `k=8` imperfect-assay MLE predicted positivity under stated filter — author `0.1403` vs computed `0.1762`.
  6. Step 3.3 / Slide 5: Low-risk `k=8` perfect-assay MLE predicted positivity under stated filter — author `0.1779` vs computed `0.2230`.
  7. Step 3.3 / Slide 5 / Box: Low-risk `k=8` pool-average cloglog GLM predicted positivity under stated filter — author `0.2957` vs computed `0.3298`.
  8. Step 1.3 / Slide 3 / Box: Ecological vs proportional conservation `"MAPE"` — author `2.21%` vs `6.56%` (actually volume-weighted `WAPE` `2.2117%` vs T12-proportional `WAPE` `6.5646%`; unweighted MAPE is `2.62%` vs `6.12%`).
  9. Alternatives Box Valid Route #1: `"sub-sample month splits ... all 12 coupled variants select Kyoto-Sakyo (416.08 to 425.29)"` — `First 16m` split (`2024-04..2025-07`) yields Kobe-Chuo `418.08` > Kyoto-Sakyo `415.51` (FLIP).
  10. Alternatives Box Valid Route #3: `"10/20/40 risk strata ... Sakai-Minami capacity spans 91,658 to 99,195"` — `10 risk strata` evaluated at stratum-mean `p` yields `90,101` (below both `91,658` and the Step 3 band floor `91,599`).
  11. Alternatives Box Wrong Approach #2a: `"Unnetted YoY + Raw UV + FIFO yields 645.83 for Otsu-Shiga and 527.01 for Kobe-Chuo"` — computed `717.44`–`757.33` for Otsu-Shiga and `549.22`–`755.05` for Kobe-Chuo (same flip to Otsu-Shiga; note RawUV-alone endpoint Kobe-Chuo `566.42` reproduces exactly).
  *(Minor note: Step 3 exact converged BFGS capacities match the author's integer table within 0–2 specimens, e.g., Sakai-Minami `94,434.3` vs `94,432`, which shrinks to `94,432.4` when evaluated at 4-dp rounded `Se=0.9054, Sp=0.9154`; counted as rounding agreement.)*
- **`decision_reproduces`:** `true` (independent derivation selects **Kyoto-Sakyo** #1 with Priority Yield `418.32`, Avoided Spend `JPY 999.80M`, leading runner-up **Kobe-Chuo** `383.23` / `JPY 912.08M` by `35.09` PY points and `JPY 87.72M`).
- **`determinism`:** `not_pinned` (while the top site call **Kyoto-Sakyo** survives every defensible method, **per-result determinism fails** on Step 2's explicitly requested CSV figures—`FY2027 Net Spread`, `constant-quality annualized tariff growth rate`, `Avoided Spend`, and `Priority Yield`—because Charter §3.2(c) omits any historical measurement window across a sharply non-linear/U-dipped index series, causing standard defensible estimators to miss the author's stated bands by `+5%` to `+15%` on spreads/yields and `>2x` on inflation rates).
- **`unpinned_forks`:**
  1. **Step 2 inflation measurement window (`NO PIN FOUND` in Charter §3.2(c)):** Because entering NGS assays (`KMD-MPX-01..06`, launching `2024-08..2025-04`) inflate at `24%–35%/yr` vs `2.2%/yr` for core assays, the 32-month GEKS-Fisher index dips in `2024-04..2024-12` (`1.0000 -> 0.9672` at Kyoto-Sakyo; `1.0000 -> 0.9036` at Kobe-Chuo) before accelerating sharply (`12%–20%/yr`). Measuring GEKS-Fisher growth over **last 24 months** gives Kyoto-Sakyo `r = 10.81%/yr`, `u = JPY 8,937` (band `8,279–8,791`), Kobe-Chuo `u = JPY 16,961` (band `15,240–16,234`), `PY_Kyo = 438.05` (call: Kyoto-Sakyo); **post-entry 20 months (`2025-04..2026-11`)** gives `u_Kyo = JPY 9,047–9,319`, `u_Kob = JPY 17,125–17,875`, `PY_Kyo = 443.42–456.75` (call: Kyoto-Sakyo); **trailing 12 months (`2025-12..2026-11`)** gives `r_Kyo = 13.89%–16.6%`, `u_Kyo = JPY 9,228–9,470`, `u_Kob = JPY 17,242–18,010`, `PY_Kyo = 452.27–464.18` (call: Kyoto-Sakyo).
  2. **Step 2 RYGEKS splice convention (`NO PIN FOUND`, listed as valid route in Box #2):** `RYGEKS-19 (window splice)` yields Kobe-Chuo `u = JPY 16,509` and `RYGEKS-19 (mean splice)` yields `JPY 16,422` (both outside author band `15,240–16,234`; `RYGEKS-13 window/mean` gives Kyoto-Sakyo `JPY 8,911 / 8,901` and Kobe-Chuo `JPY 16,790 / 16,766`, both outside bands; call: Kyoto-Sakyo).
  3. **Step 2 per-SKU constant-quality inflation weighted by FY2026 YTD shares (`NO PIN FOUND`):** Directly avoids both chain drift and the GEKS entry U-dip. YTD spend-weighted per-SKU log-OLS gives `u_Kyo = JPY 9,589`, `u_Kob = JPY 18,146`, `PY_Kyo = 469.97`; YTD specimen-weighted gives `u_Kyo = JPY 8,834`, `u_Kob = JPY 17,090`, `PY_Kyo = 432.99` (both outside author Step 2 bands; call: Kyoto-Sakyo).
- **`giveaways`:** `none` (swept all 13 input files: no file states Kyoto-Sakyo as the winner, embeds golden figures `418.32 / 999.80 / 199,540 / 82,397 / 8,535 / 0.9154`, names estimator tricks `GEKS / Vansteelandt / ecological`, or ships solution scripts/deliverables).
- **Mandatory 2026-12-17 Policy Audits (Rules 8, 9, 10):**
  - **Rule 8 (Template closeout):** `FIX_NOW` wording defect — `submission.md` cites unspecified `"12 coupled estimator variants and 9 input stress perturbations"` six times without defining them.
  - **Rule 9 (Zero planted model-selection contests):** `PASS` — neither governing document prescribes holdout RMSE/MAPE/Brier/BIC/CV.
  - **Rule 10 (Real-world mirroring & mixed-step-kinds):** **`SEND_BACK`** — textbook retired Gen-2 architecture (`kmdn_fy2027_capital_charter.txt` single Priority Yield formula + 3 disjoint simulated estimator-trick streams + literally a 3-row ratified tier multiplier table `fy2027_tier_contract_schedule.csv` + ≥2 pure model/estimator-choice steps) with glaring toy-generation tells (monthly `intakes` vs `screened` correlation `-0.1186`; exact 4-month synthetic price-quantity sawtooth; implausible `24%–35%/yr` NGS inflation in Japan; 4 copy-pasted identical lab covariate archetypes to 3 decimal places; standardized `patient_age_z` latent index; prefecture-mismatched random clinic names).

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** `Final Recommendation`, `Supplementary Questions` (full 11-lab table and 6-slide briefing summary), `Step-by-Step Solution` (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternative Answers / Paths` (4 valid routes, 2 tempting wrong approaches) are all populated with concrete values.
2. **Inputs belong to this task:** **PASS.** All 11 Kansai laboratories, 18 municipal districts, 6 prefectures, 24 assay SKUs, 32 months (`2024-04` to `2026-11`), capital ceiling (`JPY 250.0M`), tier multipliers (`1.62 / 1.06 / 0.91`), `max_dorfman_pool_size = 12`, and as-of date (`2026-12-04`) match across `prompt.txt`, `kmdn_fy2027_capital_charter.txt`, and all data files.

---

## Part A: Solution Correctness

### A.1–A.2 Deciding Figures & Completeness
All asked outputs in `prompt.txt` and Charter §5 (`kansai_fy2027_lab_slate.csv` 11-lab ranking + forecast components + award status; `kansai_fy2027_capital_brief.pptx` headline metrics and diagnostic evidence; main site award) have concrete values in the written answer. Note: Charter §5.1 asks for `"supporting site-level forecast diagnostics"`, and the supplementary table summarizes all 11 sites' core columns while reporting site-level Tertiary Oncology share only for Osaka-Kita (`0.6478`) and annualized tariff growth only for Kyoto-Sakyo (`6.52%/yr`) in prose.

### A.3–A.5 Independent Derivation vs. Author Values

All figures below were derived from `inputs/target/` using isolated `python3 -I` scripts in `work/` before adopting any Step-by-Step detail.

#### Core 11-Laboratory Slate (`kansai_fy2027_lab_slate.csv`)

| Rank | Laboratory | Capex (JPY M) | Derived `D_2027` | Author `D_2027` | Derived `C_2027` (exact BFGS / 4dp Se,Sp) | Author `C_2027` | Derived `u_2027` | Author `u_2027` | Derived Avoided (JPY M) | Author Avoided | Derived PY | Author PY | Status |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | Kyoto-Sakyo | 239.0 | 199,539.7 | 199,540 | 82,397.2 / 82,396.2 | 82,397 | 8,534.86 | 8,535 | 999.80 | 999.80 | 418.32 | 418.32 | Agree |
| 2 | Kobe-Chuo | 238.0 | 203,785.5 | 203,786 | 145,735.1 / 145,733.3 | 145,735 | 15,711.84 | 15,712 | 912.08 | 912.08 | 383.23 | 383.23 | Agree |
| 3 | Osaka-Kita | 241.5 | 329,009.9 | 329,010 | 231,743.7 / 231,740.8 | 231,743 | 8,962.04 | 8,962 | 871.70 | 871.71 | 360.95 | 360.96 | Agree |
| 4 | Sakai-Minami | 234.0 | 195,333.9 | 195,334 | 94,434.3 / 94,432.4 | 94,432 | 8,105.32 | 8,105 | 817.82 | 817.84 | 349.50 | 349.51 | Agree* |
| 5 | Nara-Kashihara | 221.5 | 161,136.5 | 161,137 | 29,670.8 / 29,670.5 | 29,671 | 5,728.00 | 5,728 | 753.04 | 753.04 | 339.97 | 339.97 | Agree |
| 6 | Otsu-Shiga | 219.5 | 80,981.2 | 80,981 | 21,842.3 / 21,841.9 | 21,842 | 12,516.27 | 12,516 | 740.20 | 740.20 | 337.22 | 337.22 | Agree |
| 7 | Wakayama | 216.0 | 125,876.1 | 125,876 | 35,095.1 / 35,094.5 | 35,094 | 6,724.40 | 6,724 | 610.45 | 610.45 | 282.61 | 282.62 | Agree |
| 8 | Toyonaka | 224.0 | 117,294.9 | 117,295 | 36,611.3 / 36,610.6 | 36,610 | 6,972.57 | 6,973 | 562.57 | 562.58 | 251.15 | 251.15 | Agree |
| 9 | Nishinomiya | 231.5 | 95,963.6 | 95,964 | 59,662.9 / 59,661.7 | 59,662 | 7,086.59 | 7,087 | 257.25 | 257.26 | 111.12 | 111.13 | Agree |
| 10 | Himeji | 226.0 | 86,469.5 | 86,469 | 46,576.6 / 46,575.8 | 46,576 | 5,951.20 | 5,951 | 237.41 | 237.42 | 105.05 | 105.05 | Agree |
| 11 | Amagasaki | 222.5 | 92,350.1 | 92,350 | 87,067.8 / 87,066.1 | 87,066 | 9,702.02 | 9,702 | 51.25 | 51.27 | 23.03 | 23.04 | Agree |

*\*Max capacity diff is 2.3 specimens (`0.002%`) on Sakai-Minami (`94,434.3` exact BFGS vs `94,432.4` at 4-dp rounded `Se/Sp` vs `94,432` author); well inside numerical/rounding tolerance.*

#### Step-by-Step Supporting & Diagnostic Figures Comparison

| Figure / Claim | Derived Value | Author Value | Outcome |
|---|---:|---:|---|
| Raw intake rows / settled batches / settled specimens | 37,544 / 36,469 / 3,331,172 | 37,544 / 36,469 / 3,331,172 | Agree |
| Raw full-width prefecture rows (settled) | 2,349 (2,273) | 2,349 | Agree |
| Raw transfer rows / settled trips / transferred specimens | 12,154 / 11,818 / 289,633 | 12,154 / 11,818 / 289,633 | Agree |
| Referral rows / specimens / mergers / surviving clinics | 11,552 / 3,331,172 / 18 / 352 | 11,552 / 3,331,172 / 18 / 352 | Agree |
| Exact catchment conservation across 576 district-months | 576/576 exact (`max diff = 0`) | Identical (`3,331,172`) | Agree |
| Osaka-Kita baseline Tertiary Oncology share | `0.647794` (`0.6478`) | `0.6478` | Agree |
| Step 1 district-month conservation error (ecological vs prop) | Unweighted MAPE: `2.62%` vs `6.12%`; Volume-weighted **WAPE**: `2.21%` vs `6.56%` (T12 prop) / `5.82%` (32m prop) | `"MAPE"` `2.21%` vs `6.56%` | **Author error (metric mislabeling: WAPE called MAPE)** |
| Step 1.2 `"multi-hop"` courier transfers | `origin_lab` (6) ∩ `receiving_lab` (5) = `∅` (all 1-hop) | `"multi-hop"` | **Author error (factual misdescription)** |
| Invoice lines / FY2026 YTD spread (Kyoto / Kobe) | 22,205 / JPY 7,928.63 / JPY 13,959.91 | 22,205 / JPY 7,928.6 / JPY 13,959.9 | Agree |
| Kyoto-Sakyo GEKS-Fisher annualized growth rate | `6.52%/yr` (`6.519%`) | `6.52%/yr` | Agree |
| **Step 2.3 / Slide 4: Kyoto-Sakyo 24m circularity gap (GEKS / ChF / ChT)** | **Kyoto-Sakyo core: `0.31% / 88.00% / 88.20%` (all SKUs: `2.39% / 86.33% / 86.56%`)**; **11-lab mean core: `0.06% / 17.89% / 17.84%`** | **`0.06% / 17.89% / 17.84%` attributed to Kyoto-Sakyo** | **Author error (entity misattribution — Gate A fail)** |
| Screening rows / pools / `Se` / `Sp` | 142,323 / 32,209 / `0.905388` / `0.915406` | 142,323 / 32,209 / `0.9054` / `0.9154` | Agree |
| **Step 3.3 / Slide 5: Low-risk `k=8` closure `(mean_acuity < 0.25, urgent == 0)`** (`n = 1,416`) | **Obs `0.1829`, Imp MLE `0.1762`, Perf MLE `0.2230`, Pool-avg cloglog `0.3298`** | **Obs `0.1482`, Imp MLE `0.1403`, Perf MLE `0.1779`, Pool-avg cloglog `0.2957`** | **Author error (unreproducible under stated filter — Gate A fail)** |

### A.6 Internal Consistency & Box Verification
- Table arithmetic is internally consistent when computed from unrounded floats (`D - C` rounds by ±1 specimen on Toyonaka and Himeji).
- **Alternatives Box verification failures:**
  - **Valid Route #1** claims `"sub-sample month splits ... all 12 coupled variants select Kyoto-Sakyo (416.08 to 425.29)"`. Odd/even splits (`417.00 / 420.01`) and trailing windows (`Last 16m: 424.40`, `Last 24m: 419.51`, `T12: 425.26`) hold Kyoto-Sakyo, **but `First 16m` (`2024-04..2025-07`) flips `#1` to Kobe-Chuo (`418.08` vs Kyoto-Sakyo `415.51`)**.
  - **Valid Route #3** claims `"10/20/40 risk strata ... Sakai-Minami capacity spans 91,658 to 99,195"`. `10 risk strata` at stratum-mean `p` yields `90,101` (outside the stated band `91,599–99,195`), though exact within-stratum averaging yields `93,240`.
  - **Wrong Approach #2a** (`Unnetted YoY + Raw UV + FIFO`) reproduces the flip to **Otsu-Shiga** but yields `717.44`–`757.33` rather than `645.83`; **Raw UV alone** (`tariff_endpoint`) reproduces Kobe-Chuo `566.42` exactly.
  - `"12 coupled estimator variants and 9 input stress perturbations"` are cited without specifying which 12 couplings or 9 stress tests were run, violating Part A.6 reproducibility.

---

## Part B: Determinism

### B.1–B.2 Committed Answer & Deciding Steps
- **Committed answer:** Award FY2027 flagship core to **Kyoto-Sakyo** (`Capex JPY 239.0M`, `D = 199,540`, `C = 82,397`, `Overflow = 117,143`, `u = JPY 8,535`, `Avoided Spend = JPY 999.80M`, `Priority Yield = 418.32`).
- **Deciding steps:** (1) Transfer netting + ecological district-tier deconvolution (`D_{i,2027}`); (2) Drift-free multilateral constant-quality tariff inflation (`u_{i,2027}`); (3) Imperfect-assay individual group-testing MLE + risk-ordered Dorfman capacity (`C_{i,2027}`).

### B.3–B.4 Comprehensive Fork List & Strongest Rivals (24 Rows, Run in Code)

| # | Fork / Alternative Specification | Source | Key Figure(s) (Code) | Band Left? | Winner & PY | Call Flips? | Pin (Quoted) or `NO PIN FOUND` |
|---:|---|---|---|---|---|---|---|
| 1 | Rank by Gross Avoided Spend (not PY) | Box valid #4 | Kyo `JPY 999.80M` vs Kob `912.08M` | No | Kyoto-Sakyo (`999.80M`) | No | Charter §2.3–2.4 pins PY; gross agrees |
| 2 | Intermediate integer rounding (`D, C, u`) | Choice point | Kyo PY `418.33`, av `999.82M` | No | Kyoto-Sakyo (`418.33`) | No | Rounding invariance (`+0.01`) |
| 3 | Step 1 base window: FY2025 / 32m ann / YTD ann | Choice point | OSK `297,405` / `279,854` / `332,791` | Yes (OSK) | Kyoto-Sakyo (`358.3 / 320.5 / 424.5`) | No | **Pinned:** Charter §3.1(a) `"2025-12 through 2026-11"` |
| 4 | Step 1 unnetted intakes (no courier transfers) | Choice point | OSK `255,024`; Kob `525.66` | Yes | **Kobe-Chuo (`525.66`)** | **FLIP** | **Pinned:** Charter §3.1(b) transfer netting |
| 5 | Step 1 raw pulls (no latest `pull_date` dedup) / earliest pull | Choice point | OSK `329,261` / `328,767` | No | Kyoto-Sakyo (`421.49 / 418.04`) | No | **Pinned:** Charter §4.1 latest extraction date |
| 6 | Step 1 clinic mergers unmapped / full-width unnormalized | Choice point | Exact `0.000` change on all 11 labs | No | Kyoto-Sakyo (`418.32`) | No | **No-op** mathematically; Charter §4.2–4.3 |
| 7 | Step 1 rescale `Pi_d` tier shares to `actual_t12` | Choice point | Kyo `198,873`, OSK `329,370` | No (`-0.3%`) | Kyoto-Sakyo (`415.94`) | No | Harmless (inside ±3% band) |
| 8 | Step 1 ecological valid family: WLS / Huber / L1 / Poisson-EM / Ridge / Qtr / Odd / Even / Last16 / T12 | Box valid #1 | OSK `327,748–329,386`; Toy `116,052–118,213` | No | Kyoto-Sakyo (`416.34–425.26`) | No | All inside bands; call holds |
| 9 | Step 1 `First 16m` sub-sample (`2024-04..2025-07`) | Box valid #1 test | Kyo `198,752`, Kob `209,066` | No | **Kobe-Chuo (`418.08`)** | **FLIP** | Discards entire T12 baseline window (not defensible primary), but refutes Box #1 blanket claim |
| 10 | **Step 1 Strongest Rival: Proportional district allocation (32m / T12)** | Box wrong #1 | OSK `273,014 / 288,303`; Toy `148,244 / 140,211` | Yes | **Otsu-Shiga (`439.96 / 411.20`)** | **FLIP** | **Pinned by data check:** district conservation WAPE triples (`5.82%–6.56%` vs `2.21%`; MAPE `6.12%` vs `2.62%`) |
| 11 | **Step 1 Rival: Raw unnetted YoY extrapolation** | Box wrong #2 | OSK `204,736` | Yes | **Otsu-Shiga (`459.91`)** | **FLIP** | **Pinned:** Charter §3.1(b)+(c) |
| 12 | Step 2 gross tariff (no reagent subtraction) / unweighted YTD spread | Choice point | Kyo `u=10,947` / `u=10,178` | Yes | Kyoto-Sakyo (`536.58`) / **Nara (`521.96`)** | No / **FLIP** | **Pinned:** Charter §3.2(a) net spread & §3.2(b) specimen-weighted |
| 13 | Step 2 compounding horizon: `0m` / `12m` / `15m` | Choice point | Kyo `u=7,929` / `8,445` / `8,580` | Yes (`0m`) | Kyoto-Sakyo (`388.6 / 413.9 / 420.5`) | No | **Pinned:** Charter §3.2(c) `"14 months (14/12 years)"` |
| 14 | Step 2 multilateral valid family: CCDI / GEKS-Walsh / WTPD / GK / RYGEKS-19(mov) / RYGEKS-25(mov) / Endpoint / YoY | Box valid #2 | Kyo `u=8,465–8,630`; Kob `u=15,711–16,234` | No | Kyoto-Sakyo (`414.91–422.99`) | No | All inside bands; call holds |
| 15 | **Step 2 Core SKUs only GEKS-Fisher** | Choice point | Kyo `r=2.19%`, `u=8,132` | **Yes** | Kyoto-Sakyo (`398.57`) | No | **Pinned:** Charter §3.2(c) `"full active molecular assay catalog (entering, continuous, and retiring assays)"` |
| 16 | **Step 2 Growth Window: Last 24m / Post-Entry 20m / T12 GEKS-Fisher** | **You / Choice point** | Kyo `r=10.81%–16.6%`, `u=8,937–9,470`; Kob `u=16,961–18,010`; PY `438.05–464.18` | **YES (+5% to +15%)** | Kyoto-Sakyo (`438.05–464.18`) | No | **`NO PIN FOUND`** — Charter §3.2(c) omits measurement window across U-dipped/accelerating index |
| 17 | **Step 2 RYGEKS Window / Mean Splice (W=19, W=13)** | **Box valid #2** | RY19-win/mean: Kob `u=16,509 / 16,422`; RY13-win/mean: Kyo `8,911 / 8,901`, Kob `16,790 / 16,766` | **YES** | Kyoto-Sakyo (`428.5–436.8`) | No | **`NO PIN FOUND`** — standard RYGEKS splice conventions push Kob/Kyo outside stated bands |
| 18 | **Step 2 Strongest Rival: Per-SKU log-OLS weighted by FY2026 YTD spend / specimens** | **Strongest rival** | Spend-w: Kyo `u=9,589`, Kob `18,146` (PY `469.97`); Spec-w: Kyo `8,834`, Kob `17,090` (PY `432.99`) | **YES (+4% to +15%)** | Kyoto-Sakyo (`432.99–469.97`) | No | **`NO PIN FOUND`** — drift-free, avoids GEKS 2024 entry U-dip, respects Charter §3.2(c) |
| 19 | **Step 2 Strongest Rivals: Monthly Chained Fisher / Tornqvist / Raw Unit-Value** | Box wrong #1 & #2 | ChF/T: Kyo `u=2,618 / 2,594`; RawUV: Kob `u=24,468` (PY `566.4–596.8`) | Yes | **Sakai-Minami (`355.7`)** / **Kobe-Chuo (`566.4–596.8`)** | **FLIP** | **Pinned:** Circularity drift `86–88%` (Kyo) / `17.8–17.9%` (mean) rules out chained bilateral; Charter §3.2(c) `"constant-quality"` rules out RawUV |
| 20 | Step 3 valid links & pooling: Probit / Cloglog / Hwang DP / 20 & 40 strata / Odd & Even / Lab FE / Regional / T12 case-mix | Box valid #3 & choice point | SM `91,895–99,195`; Toy `35,632–38,432`; Sp `0.9038–0.9245` | No | Kyoto-Sakyo (`415.13–420.57`) | No | All inside bands; Lab FE `LR(10)=9.31 (p=0.50)` & Dilution `LR(6)=3.74 (p=0.71)` support pooled constant `(Se, Sp)` |
| 21 | Step 3 `10 risk strata` (stratum-mean `p` vs exact-k) | Box valid #3 | SM `90,101` (mean-p) / `93,240` (exact-k) | Yes (mean-p) | Kyoto-Sakyo (`418.57`) | No | Exact-k sits inside band; mean-p coarsening slightly understates SM capacity |
| 22 | Step 3 `max_k = 8` / `max_k = 16` / `k=1` retest bug | Choice point | SM `89,572` / `96,298` / `94,434` | Yes (`k=8`) | Kyoto-Sakyo (`419.23 / 416.86 / 418.32`) | No | **Pinned:** Charter §3.3(b) & quotes JSON `max_dorfman_pool_size = 12` |
| 23 | **Step 3 Strongest Rivals: Perfect-Assay MLE / Pool-Avg Cloglog GLM / Homogeneous Dorfman / Historical FIFO** | Box wrong #1 & #2 | Perf: SM `83,840`; PAvg: SM `69,188`; Hom: SM `50,135`; FIFO: SM `55,074` | Yes | Kyoto (`418.1` perf) / **Sakai-Minami (`436.95 / 502.94 / 485.83`)** | **FLIP** (PAvg, Hom, FIFO) | **Pinned:** `LR = 1,039.03` (`p < 1e-200`) & `k=8` closure refute `Se=Sp=1` & pool-avg GLM; Charter §3.3(c) pins risk-ordered Dorfman up to `k=12` |
| 24 | Distractors (`biosafety_cabinet_certifications.xml`, `cryobank_liquid_nitrogen_deliveries.csv`) | Choice point | 251/251 BSC `PASS`; LN2 JPY 13.6–15.4M flat | No | Kyoto-Sakyo (`418.32`) | No | **Pinned:** Charter §2.2 turnkey quotes sole capital basis; 100% BSC compliance |

### B.5 Convention Check
- **Stated rules (pinned):** T12 baseline window (`§3.1(a)`), courier transfer netting (`§3.1(b)`), FY2027 tier multipliers (`§3.1(c)`), net spread & specimen-weighted FY2026 YTD base (`§3.2(a)-(b)`), 14-month compounding horizon (`§3.2(c)`), constant-quality full-catalog inflation (`§3.2(c)`), Dorfman max pool size `12` and pre-test covariate risk allocation (`§3.3(b)-(c)`), latest `pull_date` dedup (`§4.1`), Priority Yield formula & JPY 250M cap & tie-break (`§2.1–2.4`).
- **Forced rules (data checks):** Ecological routing over proportional allocation (`2.21%` vs `5.82%–6.56%` WAPE); transitive multilateral index over monthly chained bilateral indices (`86%–88%` circularity collapse at Kyoto-Sakyo); imperfect-assay individual MLE over `Se=Sp=1` / pool-average cloglog (`LR = 1,039.03`, `k=8` positivity closure).
- **Unstated rules (`not_pinned`):** Step 2's historical window for measuring constant-quality annualized tariff growth rate `r_i` (32m vs T24 vs post-entry 20m vs T12), RYGEKS splice rule, and GEKS vs YTD-weighted per-SKU inflation. Because `KMD-MPX-01..06` enter mid-series (`2024-08..2025-04`) with `24%–35%/yr` inflation vs `2.2%/yr` for core assays, GEKS-Fisher exhibits a `2024` U-dip (`1.0000 -> 0.9036` at Kobe-Chuo) followed by `12%–20%/yr` inflation; leaving the growth window unstated causes competent analysts to miss every Step 2 numeric band by `+5%` to `+15%` (and `>2x` on `r_i`).

### B.6 Prompt-Instruction Replay & Population as Named
- Prompt sentence 1: *"Where across the Kansai Molecular Diagnostics and Biobank Consortium member laboratories should the FY2027 flagship automated molecular-assay core installation be sited under the JPY 250.0 million capital ceiling?"* — Literal population: all 11 KMDN member labs (all have `K_i <= 250.0M`, max `241.5M`). Matches golden (`Kyoto-Sakyo`).
- Prompt sentence 2: *"Procurement needs a CSV ranking every member site with its FY2027 forecast components and award decision under the consortium capital charter."* — Literal reading follows Charter §2–5. Departure: Charter §3.2(c) leaves Step 2's growth-rate estimation window unspecified, preventing deterministic grading of the CSV's `FY2027 Net Spread`, `Avoided Spend`, `Priority Yield`, and `tariff growth rate` columns.
- Prompt sentence 3: *"Selection commits one full-quote facility award for FY2027, backed by a short slide deck opening on the selected host laboratory and the figures behind the ranking."* — Matches golden structure.

### B.7 Margin
- **Baseline lead:** Kyoto-Sakyo (`418.32`) leads runner-up Kobe-Chuo (`383.23`) by **`35.09` Priority Yield points** (`+9.16%`) and **`JPY 87.72M`** gross avoided spend (`999.80M` vs `912.08M`).
- **Range across all defensible variants (including unpinned Step 2 windows/splices/per-SKU):** Kyoto-Sakyo stays #1 across every defensible variant (minimum lead across Box valid routes: `22.0` PY points; minimum lead across all defensible Step 2 acceleration/splice variants: `8.41` PY points under `RYGEKS-13 movement splice`, `406.55` vs `398.14`). Only the non-defensible `First 16m` Step 1 split (discarding the entire T12 window) crosses the line (`Kobe-Chuo 418.08` vs `Kyoto-Sakyo 415.51`).

### B.9 Reproducibility / Seeds
All three steps use deterministic optimization (convex SLSQP QP in Step 1, closed-form GEKS-Fisher + OLS in Step 2, deterministic BFGS/L-BFGS-B MLE in Step 3). Verified Step 3 from 3 widely separated initializations: all converge to identical `nll = 16,340.8310`, `Se = 0.905388`, `Sp = 0.915406`. No randomness or seed dependence exists.

### B.10 Data Anomalies
- Duplicate `batch_id` (`1,075` batches) and `transfer_id` (`336` trips) with preliminary/final `pull_date` — resolved by Charter §4.1 (`0` exact `(key, pull_date)` ties).
- Full-width prefecture codes (`2,349` raw / `2,273` settled rows) — resolved by Charter §4.2 (and mathematically irrelevant to `(lab_name, district_id, month)` joins).
- 18 FY2025 clinic mergers — resolved by Charter §4.3 (`0` district or tier mismatches; mathematically invariant at `(district_id, month, tier)` grain).
- No missing values (`0` nulls across all 7 tabular/JSONL/parquet files), no negative organic intakes, no out-of-window invoices.

### B.11 Giveaways
**None.** Swept all text, HTML, JSON, XML, CSV, and TSV files in `inputs/target/`: zero leaks of golden winner, golden figures, estimator names, or solution scripts.

### Gates A–E Summary
- **Gate A (Correctness):** **FAIL** — 2 factual/attribution mismatches in `submission.md` (Step 2.3/Slide 4 consortium-mean circularity attributed to Kyoto-Sakyo; Step 3.3/Slide 5 low-risk `k=8` closure figures unreproducible under stated filter), plus WAPE/MAPE mislabeling, `"multi-hop"` misdescription, and 2 inaccurate Box claims.
- **Gate B (All decisive facts in shipped files):** **PASS** (all inputs, quotes, multipliers, charter rules, and data exist in `inputs/target/`; vocabulary grounded).
- **Gate C (Uniquely forced, per-result determinism):** **FAIL** — flagship call `Kyoto-Sakyo` is uniquely forced, **but** Step 2 requested CSV figures (`u_{i,2027}`, `r_i`, `Avoided Spend`, `Priority Yield`) fail per-result determinism under the unpinned growth-rate window / RYGEKS splice / YTD-weighted per-SKU forks.
- **Gate D (Analytical hardness, not semantics):** **PARTIAL FAIL** — main call is analytical, but Step 2 numeric grading turns on an unpinned window choice over a U-dipped index.
- **Gate E (Prompt unambiguous on decision & asks):** **PASS** on main call; **FAIL** on pinning Step 2's growth-rate window for the requested CSV figures.

---

## Mandatory 2026-12-17 Policy Audits (Rules 8, 9, and 10)

### Rule 8 — Zero Template Closeout in Answer Blocks (`FIX_NOW`)
No `F1/F2/F3`, `"drop-one lattice"`, `"Cartesian method grid"`, or `"0/N flips"` boilerplate appears. However, `submission.md` repeats unspecified harness-style counts (`"all 12 coupled estimator variants and 9 input stress perturbations"`, 6 occurrences) without naming the variants or perturbations. Replace with plain domain sensitivity statements tied to explicitly named checks.

### Rule 9 — Zero Planted Model-Selection Contests (`PASS`)
Neither `kmdn_fy2027_capital_charter.txt` nor `consortium_ops_correspondence_2026.html` prescribes holdout RMSE/MAPE/Brier/deviance/BIC/CV model races, and the Step-by-Step relies on empirical closure/transitivity checks rather than a reference-only holdout contest.

### Rule 10 — Real-World Mirroring & Mixed-Step-Kinds Audit (`SEND_BACK`)
**FAIL — Immediate `SEND_BACK`.** Code inspection of `inputs/target/` confirms that `task4` reproduces the retired Gen-2 recipe and exhibits multiple unmistakable synthetic toy-generation tells:

1. **Exact Retired Gen-2 Recipe (`policy charter + 3 disjoint simulated estimator-trick streams + ratified tier table`):**
   - `kmdn_fy2027_capital_charter.txt` defines a single algebraic scoring formula (`Priority Yield = 100 * max(0, D - C) * u / (1e6 * K)`) combining three separately simulated estimator-trick streams (`D`, `u`, `C`).
   - Ships a literal **3-row ratified tier multiplier table** (`fy2027_tier_contract_schedule.csv`: `1.62 / 1.06 / 0.91`).
2. **Disjoint Simulated Streams (Zero Operational Cross-Table Conservation):**
   - Monthly specimen totals across `lab_specimen_intakes` (`79k–129k/mo`) and `analyzer_screening_batches` (`4,448 ± 217/mo` flat) have **negative correlation `r = -0.1186`** (`-0.0947` with invoices).
   - `external_reference_invoices` (`251,109` specimens) does not reconcile with `max(0, intakes - capacity)` (e.g., Amagasaki has virtually zero overflow yet outsources `10.4%` of intakes; Osaka-Kita has `97k/yr` overflow yet outsources only `5.4%`).
   - `annual_reaction_wells_fy27` varies `15.2x` across labs (`175,000` Osaka-Kita vs `11,500` Otsu-Shiga), while historical pools in `analyzer_screening_batches` vary only `1.37x` (`3,554` vs `2,603`).
3. **>1 Pure Model/Estimator-Choice Step (Actually 2–3 Estimator-Trick Streams):**
   - **Step 2** (GEKS-Fisher vs chained Fisher/Tornqvist) and **Step 3** (Vansteelandt-Xie imperfect-assay group-testing MLE + risk-ordered Dorfman) are **two pure `model_or_estimator_choice` steps** with zero cleaning, linkage, or definition judgment.
   - Even in **Step 1**, two of the four advertised hygiene tasks (full-width prefecture normalization and 18 clinic mergers) are mathematical no-ops (`0.000` impact on `D_{i,2027}`), leaving courier netting plus a third estimator trick (simplex-constrained ecological QP).
4. **Blatant Toy-Generation Tells in the Shipped Data:**
   - **Identical copy-pasted lab covariate archetypes in Stream 3:** 4 labs (`Kobe-Chuo`, `Kyoto-Sakyo`, `Nara-Kashihara`, `Osaka-Kita`) share identical moments to 3 decimal places (`patient_age_z` mean `0.649–0.651`, std `0.238–0.242`; `ward_acuity_score` mean `0.533–0.536`, std `0.161–0.162`; `urgent` `0.275–0.280`); 3 labs (`Amagasaki`, `Nishinomiya`, `Toyonaka`) share `-0.103 to -0.118`, std `0.842–0.865`, acuity `0.267–0.271`; 2 labs (`Himeji`, `Wakayama`) share `0.119–0.122`, std `0.247–0.253`, acuity `0.350–0.351`.
   - **Standardized latent index (`patient_age_z`):** Z-scored synthetic variable instead of real clinical patient age in years.
   - **Mechanical 4-month price-quantity sawtooth + implausible Japan tariff inflation in Stream 2:** Exact 4-month repeating cycle (e.g., Kyoto-Sakyo `KMD-CORE-01` plunges `-33%` every 4th month while `Q` surges `15x`: `28/110/7/8`, `28/108/8/9`, `39/120/8/11`, `34/134/8`), paired with `24%–35%/yr` tariff inflation on entering NGS assays in Japan (which induces the artificial GEKS 2024 U-dip).
   - **Geographically scrambled random clinic names:** `"Ikoma Regional Acute Care #5"` in `WKY-Tanabe-Kainan` (Wakayama), `"Fushimi Regional Acute Care #5"` in `WKY-Wakayama-North`, `"Wakayama Surgical Specialists #3"` in `KYO-Fushimi-Uji`, `"Rokko Medical Center #9"` in `NAR-Kashihara-Nara` — random concatenation ignoring Japanese geography.
   - **Flat uniform distractors:** `251/251` BSC rows `PASS`; cryobank LN2 spend is flat `JPY 13.6–15.4M` per lab regardless of facility scale (Otsu-Shiga consumes more LN2 than 3× larger Osaka-Kita).

---

## Fix

- **Where:** `input_files`, `prompt`, and `solution` (**full redesign required — `SEND_BACK`**).
- **Primary Structural Redesign (Rule 10):** Retire the Gen-2 architecture (`kmdn_fy2027_capital_charter.txt` Priority Yield + `fy2027_tier_contract_schedule.csv` ratified tier table + 3 disjoint simulated estimator-trick streams). Rebuild `task4` around **either real public data or a single unified operational system** with genuine cross-table conservation (intakes, in-house testing, capacity overflow, and outsourced reference invoices reconciled at the same specimen/accession grain), realistic empirical distributions (real ages, geographically faithful entities, non-periodic pricing, non-cloned facility profiles), and **mixed `skeleton.step_kinds`** with **at most ONE** `model_or_estimator_choice` step alongside genuine cleaning/linkage/definition and attribution/operations judgment.
- **Specific Determinism & Correctness Fixes (applicable if any components are retained or carried into the redesign):**
  1. **`input_files` (`kmdn_fy2027_capital_charter.txt` §3.2(c)):** Explicitly pin the historical measurement window for annualized constant-quality tariff growth (and remove the artificial 24%–35%/yr entering-SKU vs 2.2%/yr core-SKU divergence that creates the GEKS 2024 U-dip), or widen/re-anchor Step 2's bands so all defensible multilateral/SKU-level constant-quality methods land inside them.
  2. **`solution` (`submission.md`):**
     - Fix Step 2.3 and Slide 4 entity attribution: report the actual Kyoto-Sakyo 24-month circularity gaps (`0.31% / 88.00% / 88.20%` core; `2.39% / 86.33% / 86.56%` all) OR explicitly label `0.06% / 17.89% / 17.84%` as the 11-laboratory consortium mean across continuous core assays.
     - Fix Step 3.3, Slide 5, and Alternatives Box low-risk `k=8` closure: report the actual figures for `(mean ward_acuity_score < 0.25, zero urgent triage flags)` (`0.1829` observed, `0.1762` imperfect MLE, `0.2230` perfect MLE, `0.3298` pool-average cloglog GLM) or state the exact filter used.
     - Fix Step 1.3 and Slide 3 wording: change `"MAPE"` to `"volume-weighted WAPE"` (noting T12 vs 32m proportional) and remove `"multi-hop"` where transfers are 1-hop (`origin ∩ receiving = ∅`).
     - Fix Alternatives Box: drop the overbroad `"sub-sample month splits"` claim (replace with `"odd/even and trailing-window splits"`), specify exact-k within-stratum evaluation for `10 risk strata` (or widen Sakai-Minami band to include `90,101`), correct Wrong Approach #2a figures, and remove undefined `"12 coupled estimator variants and 9 input stress perturbations"` boilerplate (Rule 8).
