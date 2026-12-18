# Holistic Audit v6 — Determinism Mode Report (Pass 2): `task4`

**Audit Workspace:** `/tmp/holistic-task4-determinism-6fgbwxp7`
**Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, Gates A–E, and Rules 8–10)
**Client Audit Spec:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
**Manifest MD5s (`manifest.json`):**
- `prompt.txt`: `9d4cdcec607d784b0a6c0f6090f63d3f`
- `target.zip`: `2217515396f11bc6484e26dcc40df9b6`
- `submission.md`: `4619daa6bf17a59aac063fdd5247bbdb`
- Input files: 13 files under `inputs/target/` (`prompt_rewritten: false`)

---

## Executive Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (solution-block wording/figure/band fixes in `submission.md` only; **zero** edits required to `prompt.txt` or `inputs/target/`)
- **correctness:** `mostly_correct_minor_answer_block_errors` (all 110 site-table cells, the award decision, all 25+ ETL/diagnostic control figures, and every wrong-approach pin reproduce independently; 3 non-decision-flipping internal/band defects found strictly inside `submission.md` Alternatives Box #4, Step 2 tariff-growth band / Box #2 "YoY" wording, and Slide 2 minimum-lead phrasing)
- **figures_checked:** `162` (11 sites × 10 numeric slate columns = 110; 26 ETL/conservation/circularity/closure/YTD diagnostics; 14 Alternatives Box valid-route spans & leads; 12 Alternatives Box wrong-approach & single-step flip figures)
- **mismatches:** `3` (non-decision-flipping; see Part A §3 below):
  1. **Alternatives Box #4 (factual runner-up error under Gross Avoided Spend):** claims ranking by gross FY2027 avoided outsourcing spend has Kyoto-Sakyo (`JPY 973.94M`) leading **"#2 Kobe-Chuo (`JPY 899.18M`) by `JPY 74.76 million` (minimum gross lead `JPY 60.10 million` across tested valid specifications)"**. In the author's own table, **#2 on gross avoided spend is Osaka-Kita (`JPY 909.30M`)**, not Kobe-Chuo (`#3`, `JPY 899.18M`), so the baseline gross lead over #2 is **`JPY 64.64 million`** (`973.94 - 909.30`), falling to **`JPY 49.92 million`** one-at-a-time (`Even_months` vs Osaka-Kita), **`JPY 52.82 million`** (`Regional_fits` vs Osaka-Kita), and **`JPY 33.63 million`** across 1,320 Cartesian combinations of listed valid routes (still 0 flips).
  2. **Step 2 Kyoto-Sakyo tariff growth band (`5.72% to 7.66%`) & Alternatives Box #2 `"YoY"` ambiguity:** the lower edge `5.72%` sits exactly on `WTPD` and excludes two defensible constant-quality estimators — **Unweighted TPD (`5.62%`, `u = JPY 7,976`, PY lead `+29.50`)** and **RYGEKS 19m movement splice (`5.17%`, `u = JPY 7,936`, PY lead `+25.34`)** — even though both preserve the call and stay inside Kyoto-Sakyo's net-spread band (`JPY 7,770 to 8,251`). Additionally, Box #2 lists `"GEKS-Fisher (... YoY ...)"` without pinning **20-pair full-ledger mean YoY (`6.05%` geom / `6.22%` arith -> `u = 8,013–8,029`, in band)** against single-pair last-12m YoY (`I[2026-11]/I[2025-11] - 1 = 13.38%`, `u = 8,663`, which hits a `2025-11` promo dip and exits the band while still awarding Kyoto-Sakyo by `+59.10` PY).
  3. **Slide 2 minimum Priority Yield lead wording (`23.56 points`):** does not clarify single-step vs multi-step combinations; one-at-a-time over our listed valid routes yields min PY lead `24.83` (`Even_months` vs Osaka-Kita) / `25.50` (`Regional_fits`), while across all 1,320 Cartesian combinations of listed valid routes the min PY lead is `18.07` points (and `21.71` under adversarial `Lab FE` Step 3), still robustly positive with 0 flips. *(Sub-ULP rounding note: 3 capacities differ by `0.55–0.64` specimens `<= 0.0011%` due to MLE optimizer tolerance, shifting Kyoto-Sakyo PY `407.5052` vs `407.50`, Kobe-Chuo Avoided `899.1852` vs `899.18`, Wakayama PY `178.0054` vs `178.00` — pure numerical tolerance, not an error.)*
- **decision_reproduces:** `yes` (**Kyoto-Sakyo**, `AWARDED`, Priority Yield `407.50` / `407.51`, Avoided Spend `JPY 973.94M`, Capex `JPY 239.0M`)
- **determinism:** `pinned` (0/50+ single-step defensible forks flip; 0/1,320 Cartesian combinations flip under Priority Yield or Gross Avoided Spend; every answer-flipping rival is pinned by a quoted Charter clause or a hard empirical/axiomatic data refutation)
- **unpinned_forks:** `none` (0 answer-changing unpinned forks; Step 2 `r_i` lower band tightness on Unweighted TPD / RYGEKS movement splice is a rubric-band calibration `FIX_NOW`, not a decision flip)
- **giveaways:** `none` (full scan across all 13 files: zero recommendation leaks, zero final figures, zero deliverable copies, zero generator scripts; all dates `<= 2026-12-04` as-of date)
- **Rules 8 / 9 / 10:** `PASS` / `PASS` / `PASS` (zero template closeout boilerplate; zero planted model-selection contests; genuine unified real-world operational mirroring with exact 576-district-month conservation, strong cross-table coupling, and mixed step kinds with at most one pure model-choice step)

---

## Step 0: Pre-flight

1. **Answer present:** **PASS.** All four written fields (`Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution` with required labels `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`, and `Alternatives the author considered and ruled out`) are populated with concrete computed figures.
2. **Inputs belong to this task:** **PASS.** All 13 files under `inputs/target/` match the Kansai Molecular Diagnostics and Biobank Consortium (KMDN) FY2027 capital planning universe: 11 member laboratories across 6 Kansai prefectures, 18 municipal districts, 32 completed calendar months (`2024-04` through `2026-11`), as-of date `2026-12-04`, 24 molecular assays, 4 external reference-lab vendors, and 2 unlabelled facilities/cryobank distractors (`cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv`, `biosafety_cabinet_certifications_fy25_fy26.xml`). Every file timestamp/date is `<= 2026-12-02` (within `2026-12-04` cut-off).

---

## Part A: Independent Derivation & Solution Correctness

All scripts were run via `python3 -I` in `/tmp/holistic-task4-determinism-6fgbwxp7/work/` directly from `inputs/target/` prior to comparison.

### 1. Independent Derivation vs. Author's 11-Site Slate (`kansai_fy2027_lab_slate.csv`)

| Rank | Laboratory | Pref. | Capex | Derived D | Author D | Derived C | Author C | Derived Ov | Author Ov | Derived u | Author u | Derived Av (M) | Author Av | Derived PY | Author PY | Derived T1 | Author T1 | Derived r% | Author r% | Match |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | **Kyoto-Sakyo** | Kyoto | 239.0 | 200,073.43 | 200,073 | 78,487.33 | 78,487 | 121,586.10 | 121,586 | 8,010.27 | 8,010 | 973.937 | 973.94 | 407.505 | 407.50 | 0.6235 | 0.6235 | 6.01% | 6.01% | Agree (0.005 PY tol) |
| 2 | Kobe-Chuo | Hyogo | 238.0 | 217,768.29 | 217,768 | 134,140.92 | 134,141 | 83,627.37 | 83,627 | 10,752.28 | 10,752 | 899.185 | 899.18 | 377.809 | 377.81 | 0.6273 | 0.6273 | 5.87% | 5.87% | Agree (0.005 Av tol) |
| 3 | Osaka-Kita | Osaka | 241.5 | 335,955.93 | 335,956 | 208,896.42 | 208,897 | 127,059.51 | 127,059 | 7,156.46 | 7,156 | 909.297 | 909.30 | 376.520 | 376.52 | 0.6563 | 0.6563 | 5.23% | 5.23% | Agree (0.58 C tol) |
| 4 | Nara-Kashihara | Nara | 221.5 | 135,498.91 | 135,499 | 30,686.96 | 30,687 | 104,811.95 | 104,812 | 7,756.89 | 7,757 | 813.015 | 813.01 | 367.050 | 367.05 | 0.2982 | 0.2982 | 5.03% | 5.03% | Exact |
| 5 | Toyonaka | Osaka | 224.0 | 143,229.89 | 143,230 | 49,055.45 | 49,056 | 94,174.44 | 94,174 | 7,097.69 | 7,098 | 668.421 | 668.42 | 298.402 | 298.40 | 0.0929 | 0.0929 | 5.20% | 5.20% | Agree (0.55 C tol) |
| 6 | Sakai-Minami | Osaka | 234.0 | 201,239.55 | 201,240 | 123,241.62 | 123,242 | 77,997.93 | 77,998 | 8,768.41 | 8,768 | 683.918 | 683.92 | 292.272 | 292.27 | 0.1607 | 0.1607 | 5.34% | 5.34% | Exact |
| 7 | Otsu-Shiga | Shiga | 219.5 | 79,149.49 | 79,149 | 26,056.47 | 26,056 | 53,093.03 | 53,093 | 10,990.90 | 10,991 | 583.540 | 583.54 | 265.850 | 265.85 | 0.0816 | 0.0816 | 5.18% | 5.18% | Exact |
| 8 | Wakayama | Wakayama | 216.0 | 105,727.69 | 105,728 | 47,927.12 | 47,927 | 57,800.57 | 57,800 | 6,652.04 | 6,652 | 384.492 | 384.49 | 178.005 | 178.00 | 0.3108 | 0.3108 | 5.09% | 5.09% | Agree (0.57 Ov tol) |
| 9 | Himeji | Hyogo | 226.0 | 80,219.37 | 80,219 | 54,918.02 | 54,918 | 25,301.34 | 25,301 | 5,696.27 | 5,696 | 144.123 | 144.12 | 63.771 | 63.77 | 0.1914 | 0.1914 | 5.16% | 5.16% | Exact |
| 10 | Nishinomiya | Hyogo | 231.5 | 90,114.08 | 90,114 | 75,474.36 | 75,475 | 14,639.72 | 14,640 | 6,522.73 | 6,523 | 95.491 | 95.49 | 41.249 | 41.25 | 0.1527 | 0.1527 | 5.30% | 5.30% | Agree (0.64 C tol) |
| 11 | Amagasaki | Hyogo | 222.5 | 80,807.36 | 80,807 | 106,300.91 | 106,301 | 0.00 | 0 | 5,757.21 | 5,757 | 0.000 | 0.00 | 0.000 | 0.00 | 0.0925 | 0.0925 | 5.28% | 5.28% | Exact |

*Precision check:* Every `D` and `u` matches to the exact integer (`max |diff| <= 0.49`). Every `C` matches within `<= 0.64` specimens (`<= 0.0011%`), attributable to L-BFGS-B/BFGS solver stopping tolerance on the 139,479-row group-testing MLE (`Se = 0.897751`, `Sp = 0.917946`, `NLL = 16,102.8515`, `max|grad| = 1.9e-11`).

### 2. Independent Verification of ETL, Diagnostic, and Box Control Figures

| Control / Diagnostic Figure | Derived Value | Author Value | Status |
|---|---:|---:|---|
| Intake raw rows / NFKC full-width rows / settled batches / settled specimens | 40,592 / 2,541 (2,462 settled) / 39,521 / 3,524,448 | 40,592 / 2,541 / 39,521 / 3,524,448 | Exact |
| Courier raw rows / settled trips / transferred specimens / 5 relay hubs | 14,422 / 14,065 / 422,922 / Kobe-Chuo, Nara-Kashihara, Nishinomiya, Otsu-Shiga, Sakai-Minami | Identical | Exact |
| Referrals rows / surviving clinics / mergers / `UNASSIGNED_LEGACY` recovered / specimens | 10,977 / 334 (from 352) / 18 / 289 / 3,524,448 | Identical | Exact |
| District-month conservation (`576` district-months, `N_org` vs referrals) | Max abs discrepancy `0.0` (exact) | Zero discrepancy across 576 district-months | Exact |
| Step 1 volume-weighted WAPE: ecological `Pi_d` vs proportional T12 | `0.8967%` (`0.90%`) vs `3.9917%` (`3.99%`) | `0.90%` vs `3.99%` | Exact |
| Invoice total lines / `REBATE_CREDIT` lines / 24 SKUs (14 core, 6 entering, 4 disc.) | 29,599 / 7,502 / 24 (14 / 6 / 4) | Identical | Exact |
| Realized FY2026 YTD net marginal spread (Kyoto-Sakyo / Kobe-Chuo) | `JPY 7,482.65` / `JPY 10,059.90` | `JPY 7,482.7` / `JPY 10,059.9` | Exact |
| 24-month core circularity (`2024-04` to `2026-04`), Kyoto-Sakyo: GEKS / CF / CT | `0.22%` / `44.88%` / `51.12%` | `0.22%` / `44.88%` / `51.12%` | Exact |
| 24-month core circularity, 11-lab mean: GEKS / CF / CT | `0.0301%` (`0.03%`) / `4.3840%` (`4.38%`) / `4.9569%` (`4.96%`) | `0.03%` / `4.38%` / `4.96%` | Exact |
| Screening parquet rows / pools / Joint MLE `Se` & `Sp` | 139,479 / 33,309 / `Se = 0.8978`, `Sp = 0.9179` | 139,479 / 33,309 / `0.8978`, `0.9179` | Exact |
| Low-risk pool-size 8 closure (`mean_acuity < 0.25`, `urgent = 0`, `n = 1,005`) | Obs `0.1761`, Imp MLE `0.1488` (err `0.0274`), Perf MLE `0.2195`, Pool-avg cloglog `0.3160` | `0.1761` / `0.1488` (`0.0274`) / `0.2195` / `0.3160` | Exact |
| Box Wrong #1b (GEKS gross without rebates alone) | Kobe-Chuo PY `498.97` > Kyoto-Sakyo `495.11` | Kobe-Chuo `498.97` ahead of Kyoto-Sakyo | Exact |
| Box Wrong #1 (Prop T12 + Chained Tornqvist gross endpoint + Pool-avg cloglog) | Kyoto-Sakyo PY `265.81`, Sakai-Minami `643.27` (#1) | Kyoto `265.81–307.95`, Sakai `643.27–674.77` | Exact |
| Box Wrong #2b (Raw gross unit-value 31m endpoint shift alone) | Kobe-Chuo PY `763.86` > Kyoto-Sakyo `692.39` | Kobe-Chuo `763.86` ahead of Kyoto-Sakyo | Exact |
| Box Wrong #2 (Raw unnetted YoY + raw gross UV + FIFO) | Sakai-Minami `789.06` (#1), Kobe-Chuo `679.66` (with `T12*(T12/P12)^(14/12)`) | Sakai-Minami `790.43`, Kobe-Chuo `672.43` | Agree (YoY horizon variant) |

### 3. Internal Consistency & Author Errors Found (All Non-Decision-Flipping, `FIX_NOW`)

1. **Author Error in Alternatives Box #4 (`submission.md`):**
   - Author states: *"Ranking eligible sites under the JPY 250.0 million ceiling by total gross FY2027 avoided outsourcing spend instead of Priority Yield: Kyoto-Sakyo (JPY 973.94 million) still leads **#2 Kobe-Chuo (JPY 899.18 million) by JPY 74.76 million** (minimum gross lead JPY 60.10 million across tested valid specifications)."*
   - **Data / Author's Own Table:** Under gross avoided outsourcing spend, **#1 is Kyoto-Sakyo (`JPY 973.94M`)**, **#2 is Osaka-Kita (`JPY 909.30M`)**, and **#3 is Kobe-Chuo (`JPY 899.18M`)**. The baseline gross lead over #2 (Osaka-Kita) is **`JPY 64.64 million`**, NOT `JPY 74.76 million`. Furthermore, across one-at-a-time valid specifications, the gross lead over #2 Osaka-Kita drops to **`JPY 49.92 million`** (Step 1 `Even_months`) and **`JPY 52.82 million`** (Step 3 `Regional_fits`), and across all 1,320 Cartesian combinations drops to **`JPY 33.63 million`** (`Even_months + PerSKU_YTD_spend + Regional_fits`). Note: Slide 1 and Combine explicitly compare Kyoto-Sakyo against Priority Yield runner-up Kobe-Chuo (`JPY 74.76M`), which is arithmetically true; only Alternatives Box #4 mislabels Kobe-Chuo as `#2` under gross avoided spend.
2. **Step 2 Tariff Growth Band Lower Edge (`5.72% to 7.66%`) & Alternatives Box #2 `"YoY"` Ambiguity:**
   - Two defensible constant-quality pricing estimators — **Unweighted Time-Product Dummy (`TPD`: Kyoto `r = 5.62%`, `u = JPY 7,976`, PY lead `+29.50`)** and **RYGEKS 19-month movement splice (`r = 5.17%`, `u = JPY 7,936`, PY lead `+25.34`)** — keep Kyoto-Sakyo's net spread comfortably inside its `±3%` band (`JPY 7,770–8,251`) and retain Kyoto-Sakyo as #1 by >25 PY points, yet dip below the `5.72%` lower bound (`WTPD = 5.72%`).
   - Box #2 cites `"GEKS-Fisher (... YoY ...)"` without clarifying that `YoY` means the **full-ledger 20-pair mean YoY (`6.05%` geom / `6.22%` arith, in band)** rather than the single-pair last-12m ratio `I[2026-11]/I[2025-11] - 1 = 13.38%` (`u = JPY 8,663`, which hits a `2025-11` promo dip and exits the band while still selecting Kyoto-Sakyo by `+59.10` PY).
3. **Slide 2 Minimum Priority Yield Lead (`23.56 points`):**
   - Clarify `"across single-step tested alternative specifications"` (or report the joint Cartesian minimum `18.07` points across all 1,320 combinations of listed valid routes, and `21.71` under adversarial `Lab FE` Step 3), so the slide claim cannot be read as a multi-step lower bound.

---

## Part B: Determinism Audit

### 1. Comprehensive Fork List (28 Rows Run in Code)

| # | Step / Domain | Fork / Alternative Specification | Source | Key Graded Figure(s) | Winner & PY Margin (`dPY`) | Leaves Band? | Call Flips? | Pin (Quoted Charter / Data Refutation) |
|---:|---|---|---|---|---|---|---|---|
| 1 | Combine | **Baseline** (L2 Eco QP + GEKS-Fisher OLS + Imp. Logit MLE, Priority Yield) | Author | Kyoto `407.51`, Av `973.94M` | **Kyoto-Sakyo** (`+29.70` vs Kobe) | No | No | Baseline |
| 2 | Combine | Rank by **Gross Avoided Spend** instead of Priority Yield | Box valid #4 | Kyoto `973.94M` vs Osaka `909.30M` | **Kyoto-Sakyo** (`+64.64M` Av) | No | No | Charter §2.3–2.4 pins PY; agrees on winner |
| 3 | Combine | Rank by **Overflow Volume** alone (`max(0, D - C)`) | Choice point | Osaka `127,060` vs Kyoto `121,586` | Osaka-Kita (`+5,473` spec) | N/A | **Yes** | **PINNED (Stated):** Charter §2.3–2.4 pins Priority Yield (`100 * Avoided Spend / K_i`) |
| 4 | Combine | Round `D`, `C`, `u` to integers before computing Overflow / Avoided / PY | Choice point | Kyoto PY `407.49`, Av `973.90M` | **Kyoto-Sakyo** (`+29.69` vs Kobe) | No | No | Order-of-ops invariant |
| 5 | Combine | Include distractor **LN2 cryobank spend** (deducted from Av OR added to Capex) | Choice point | Deducted `403.44`; Capex `391.58` | **Kyoto-Sakyo** (`+30.16` both) | No | No | **PINNED (Stated):** Charter §2.2 ("sole capital cost basis") & §3.2(a) (reagent cost only); doesn't flip anyway |
| 6 | Combine | Exclude labs with `RECERTIFIED_POST_FILTER_SWAP` in **BSC XML** distractor | Choice point | Only Kobe/Otsu/Sakai left (`377.81`) | Kobe-Chuo (`+85.54` vs Sakai) | N/A | **Yes** | **PINNED (Stated + Data):** 0 `FAIL` records in XML (`RECERTIFIED_POST_FILTER_SWAP` = recertified compliant); Charter §1.5 & §2.4 make all 11 labs eligible |
| 7 | Step 1 | Ecological routing: **WLS (`1/V` and `1/N`)**, **Huber**, **L1**, **Poisson/EM** | Box valid #1 | Osk `335,958–336,206`; Toy `143,207–143,474`; T1 `0.6549–0.6563` | **Kyoto-Sakyo** (`+26.53` to `+29.95`) | No | No | All valid routes inside bands |
| 8 | Step 1 | Ecological routing: **Ridge QP** (`lam = 1e-3, 1e-2, 0.05, 0.10`), **Quarterly**, **Odd/Even months**, **Trailing 24m** | Box valid #1 | Osk `325,328–336,182`; Toy `142,987–149,053` | **Kyoto-Sakyo** (`+24.83` to `+44.28`) | No (for `lam<=0.095`) | No | All valid routes inside bands |
| 9 | Step 1 | Ecological routing: **Trailing 12m** (`2025-12`–`2026-11`), **separate NNLS**, **clipped OLS** | You / choice | NNLS/OLS identical to L2; T12 Osk `338,982`, T1 `0.6792` | **Kyoto-Sakyo** (`+23.98` to `+29.70`) | T12 T1 `+0.003` over `0.6760` | No | **PINNED (Stated):** Charter §3.1(b) pins 32-month panel (`2024-04` to `2026-11`) |
| 10 | Step 1 | ETL omissions: omit **NFKC full-width alignment** (2,462 settled rows) OR omit **18 clinic mergers** (289 `UNASSIGNED_LEGACY` rows) | Choice point | No-NFKC Kyoto `198,213`; No-mergers `201,085` | **Kyoto-Sakyo** (`+21.53` / `+39.27`) | No (breaks conservation!) | No | **PINNED (Stated + Data):** Charter §4.2–4.3 & exact 576-district-month conservation (`3,524,448`) |
| 11 | Step 1 | ETL omission: omit **multi-hop courier transfer netting** | Choice point | Kyoto `184,165`, Toy `173,118`, Osk `282,861` | Toyonaka/Kobe tie (`393.10`) | **Yes** | **Yes** | **PINNED (Stated + Data):** Charter §3.1(a) mandates crediting `origin_lab` & subtracting `receiving_lab`; only netted intakes conserve `3,524,448` across 576 district-months |
| 12 | Step 1 | **Strongest Step 1 Rival:** Proportional district allocation (T12 or 32m shares after netting) | Box wrong #1 | Osk `290,797` / `284,660`; Toy `169,680` / `173,324` | Toyonaka (`382.21` / `393.76`) | **Yes** | **Yes** | **PINNED (Data + Charter):** Leaves `3.99%` (T12) / `3.63%` (32m) conservation WAPE vs `0.90%` under ecological `Pi_d`; Charter §3.1(b)-(c) pins tier-specific commitments & baseline tier shares |
| 13 | Step 1 | **Rival:** Raw unnetted YoY specimen intake extrapolation (`12m` or `16m`) | Box wrong #2 | Kyoto `125,465–128,333`; Toy `177,828–179,045` | Toyonaka (`408.03–411.89`) | **Yes** | **Yes** | **PINNED (Stated):** Charter §3.1(a)-(b) requires allocating the 54 FY2027 prefectural commitments after transfer netting |
| 14 | Step 2 | Multilateral & SKU constant-quality indices: **GEKS-Fisher** (OLS / arith / endpoint / 20-pair mean YoY / Last24), **CCDI-Tornqvist**, **GEKS-Walsh**, **WTPD**, **Geary-Khamis**, **RYGEKS** (13m/19m/25m window & mean splices), **Per-SKU** (YTD spend/spec, 32m spend), **Core-14 GEKS/Direct Fisher** | Box valid #2 + choice | Kyoto `u = 7,985–8,156`, `r = 5.72%–7.66%`; Kobe `u = 10,697–10,896` | **Kyoto-Sakyo** (`+26.05` to `+34.55`) | No | No | All 17 variants agree cleanly inside bands |
| 15 | Step 2 | **Unweighted TPD** & **RYGEKS 19m/13m movement splice** | You / choice | Kyoto `u = 7,976 / 7,936 / 7,866` (IN BAND); `r = 5.62% / 5.17% / 4.37%` | **Kyoto-Sakyo** (`+29.50` / `+25.34` / `+21.07`) | **`r` below `5.72%`** (spread IN BAND) | No | Valid constant-quality methods -> `FIX_NOW` widen `r` lower band to `5.15%` |
| 16 | Step 2 | Single-pair **Last-12m YoY** (`I[2026-11]/I[2025-11] - 1`) on GEKS-Fisher | Choice / Box #2 reading | Kyoto `r = 13.38%`, `u = 8,663`; Kobe `u = 10,860` | **Kyoto-Sakyo** (`+59.10` vs Kobe) | **Yes** (Kyoto `r`, `u`) | No | **PINNED (Stated):** Charter §3.2(c) pins *"full 32-month historical billing ledger (2024-04 through 2026-11)"*; `FIX_NOW` clarify `"20-pair mean YoY"` in Box #2 |
| 17 | Step 2 | Spread compounding forks: **reagent cost held constant** (`P*g - C`), **reagent at own GEKS growth** (`P*g_P - C*g_C`), **12-month horizon** | You / adversarial | Kyoto `u = 8,193` / `8,119` / `7,933`; Kobe `10,945` / `10,869` / `10,651` | **Kyoto-Sakyo** (`+32.18` / `+31.10` / `+29.32`) | No | No | All inside bands; Charter §3.2(c) explicitly pins compounding net spread forward 14 months |
| 18 | Step 2 | **Strongest Step 2 Rival A:** Omit **`REBATE_CREDIT` memos** (gross-only GEKS-Fisher) | Box wrong #1b | Kyoto `r = 9.65%`, `u = 9,732`; Kobe `r = 11.55%`, `u = 14,201` | **Kobe-Chuo** (`498.97` vs `495.11`) | **Yes** | **Yes** | **PINNED (Stated):** Charter §3.2(a)–(b) explicitly mandate effective net tariff inclusive of retrospective vendor rebate credit memos |
| 19 | Step 2 | **Strongest Step 2 Rival B:** Monthly **chained bilateral Fisher / Tornqvist** (net of rebates OR gross) | Box wrong #1 | Net CF: Kyoto `r = -24.28%`, `u = 5,410`; CT: `-29.37%`, `4,987` | **Kobe-Chuo** (`374.39` net / `494.46` gross) | **Yes** | **Yes** | **PINNED (Data Axiom + Standard Practice):** Fails 24-month core circularity by `44.88%–51.12%` on Kyoto-Sakyo (vs `0.22%` GEKS) due to promo bouncing (`corr(dlogP, dlogQ) = -0.847`), fabricating `-24%` deflation while every SKU rises `+5%`–`+6%/yr` |
| 20 | Step 2 | **Rival:** Raw **unit-value shifts** across all 24 SKUs (net OR gross, log-OLS OR 31m endpoint) | Box wrong #2 | Net UV `r = 50.48%` / `60.90%`; Gross endpoint Kobe PY `763.86` | **Kobe-Chuo** (`615.66` net / `763.86–813.11` gross) | **Yes** | **Yes** | **PINNED (Stated + Standard Practice):** Charter §3.2(c) requires *"constant-quality"* tariff growth; raw unit value conflates NGS panel entry & legacy exit with inflation |
| 21 | Step 3 | Imperfect-assay group-testing MLE links & evaluators: **Probit**, **Cloglog**, **raw vs std age**, **10/20/40 strata**, **exact Hwang DP**, **Odd/Even pools**, **3 random 50/50 seeds**, **Regional fits** | Box valid #3 + seeds | Sakai `117,245–130,571`; Toy `47,146–51,303`; `Sp 0.9053–0.9292` (raw=std to `7e-9`, Hwang DP=pointwise to `0.2` spec) | **Kyoto-Sakyo** (`+25.50` to `+30.53`) | No | No | Every single valid route & seed inside bands |
| 22 | Step 3 | Adversarial model/window forks: **Lab Fixed Effects MLE** (`LRT = 14.19`, `10 df`, `p = 0.16`), **T12 case-mix**, **FY26 YTD case-mix**, **`max_k = 8`**, **`k=1` retested** | You / adversarial | Lab FE: Sakai `124,987`, Toy `49,400`, `Sp 0.9177`; T12/YTD/k8 Sakai `118,145–122,692`, Toy `47,635–49,299` | **Kyoto-Sakyo** (`+21.71` to `+31.26`) | No | No | All 5 adversarial forks stay inside every Step 3 band and award Kyoto-Sakyo |
| 23 | Step 3 | Adversarial clinical boundary fork: **disallow high-risk `k=12` false-negative pooling** (force `k=1` for `p > 0.3066`, `p > 0.25`, or `p > 0.20`) | You / deep math check | At `p > 0.3066`: Kyoto `77,577`, Sakai `122,597`, Toy `48,790` | **Kyoto-Sakyo** (`+25.50` / `+23.90` / `+21.12`) | No | No | Even preventing the `1/12 + Se < 1` high-risk pooling boundary keeps all Step 3 figures inside band and keeps Kyoto-Sakyo #1 by `+21–26` PY |
| 24 | Step 3 | **Strongest Step 3 Rival A:** **Perfect-assay (`Se = Sp = 1`) individual Logit MLE** | Step-by-Step + choice | Sakai `104,350`, Toy `42,647`, `Sp = 1.0` | **Kyoto-Sakyo** (`+19.05` vs Kobe) | **Yes** (Sakai, Toy, `Sp`) | No | **PINNED (Stated + Data):** Charter §3.3(c) pins *"observed physical screening assay behavior"*; LRT rejects `Se=Sp=1` by `2*dNLL = 1,573.4` (`p < 1e-300`); low-risk size-8 pools predict `0.2195` vs `0.1761` obs (`0.1488` imp) |
| 25 | Step 3 | **Strongest Step 3 Rival B:** **Pool-average cloglog GLM (`Se = Sp = 1`)** | Box wrong #1 | Sakai `89,675`, Toy `37,479`, `Sp = 1.0` | **Kyoto-Sakyo** (`+6.71` vs Kobe) | **Yes** (Sakai, Toy, `Sp`) | No | **PINNED (Stated + Data):** Low-risk size-8 pool closure fails badly (`0.3160` predicted vs `0.1761` observed, `n = 1,005`); violates Charter §3.3(c) |
| 26 | Step 3 | **Rival:** **Homogeneous Dorfman pooling** (perfect OR imperfect) | Box wrong #1 | Perf: Sakai `91,236`, Toy `37,930`; Imp: `93,770` / `38,320` | **Osaka-Kita** (`461.12` / `485.42`) | **Yes** | **Yes** | **PINNED (Stated):** Charter §3.3(c) explicitly requires allocating pool sizes `1..12` *"using these pre-test accession attributes"* |
| 27 | Step 3 | **Rival:** **Historical FIFO throughput** | Box wrong #2 | Sakai `85,695`, Toy `35,416` | **Kobe-Chuo** (`485.71`) | **Yes** | **Yes** | **PINNED (Stated):** Charter §3.3(b)–(c) mandates FY2027 risk-ordered two-stage Dorfman up to `max_k = 12` |
| 28 | Combined | **Full 1,320-cell Cartesian Grid** (`12 S1 × 11 S2 × 10 S3` valid specs) & **Combined Box Wrong #1 / #2** | Box + Cartesian | Valid 1,320: `0` PY flips, `0` Av flips; Wrong #1/#2 -> Sakai-Minami (`643.27` / `789.06`) | **Kyoto-Sakyo** (min `dPY = +18.07`, min `dAv = +33.63M`) | No (valid) / Yes (wrong) | No (valid) / Yes (wrong) | All valid routes converge unconditionally on Kyoto-Sakyo |

### 2. Convention Check, Prompt-Instruction Replay, Margin, Seeds, Anomalies, and Giveaways

- **Convention Check:** Every deciding rule is either **Stated** verbatim in `kmdn_fy2027_capital_charter.txt` (`§2.1–2.4`, `§3.1–3.3`, `§4.1–4.3`) or **Forced** by an exact data identity / axiomatic check (576-district-month zero-discrepancy specimen conservation, 4.4× WAPE reduction for shared-district specialization, 24-month core circularity test rejecting `-24%` chained drift, `LRT = 1,573.4` + low-risk size-8 closure rejecting `Se = Sp = 1`). Zero unstated or contradicted deciding conventions.
- **Prompt-Instruction Replay:**
  1. *"Where across the Kansai Molecular Diagnostics and Biobank Consortium member laboratories should the FY2027 flagship automated molecular-assay core installation be sited under the JPY 250.0 million capital ceiling?"* -> Literal solver evaluates all 11 KMDN labs (all `<= JPY 250.0M`, max `241.5M`), applies Charter Priority Yield, and awards **Kyoto-Sakyo**. Matches author literally.
  2. *"Procurement needs a CSV ranking every member site with its FY2027 forecast components and award decision under the consortium capital charter."* -> Literal solver builds `kansai_fy2027_lab_slate.csv` per Charter §5.1. Matches author literally.
  3. *"Selection commits one full-quote facility award for FY2027, backed by a short slide deck opening on the selected host laboratory and the figures behind the ranking."* -> Literal solver commits one award (`JPY 239.0M` turnkey) and builds `kansai_fy2027_capital_brief.pptx` per Charter §5.2. Matches author literally.
  - **Population as named:** Literally pricing all 11 KMDN member laboratories under the JPY 250.0M ceiling reproduces **Kyoto-Sakyo** (`407.50` / `407.51`).
- **Margin Robustness:** Baseline Priority Yield lead is **`+29.70` points** (`407.51` vs Kobe-Chuo `377.81`); across all 1,320 Cartesian combinations of listed valid Step 1 × Step 2 × Step 3 routes, Kyoto-Sakyo wins **1,320 / 1,320** with minimum Priority Yield lead **`+18.07` points** and minimum Gross Avoided Spend lead **`+JPY 33.63 million`**. Margin is wide, not thin.
- **Reproducibility & Seeds:** None of the baseline steps (convex QP, deterministic GEKS-Fisher, smooth concave-like MLE) use randomness. Verified Step 3 MLE convergence from 3 distinct random starting seeds (`42`, `123`, `999`): all converge to the identical optimum (`Se = 0.897751`, `Sp = 0.917946`, `NLL = 16,102.8515`, `max|dbeta| <= 3.7e-7`). Verified 3 random 50/50 pool-split seeds (`7`, `2027`, `8888`): all 3 retain **Kyoto-Sakyo** (`+27.09` to `+28.66` PY) and keep every Step 3 graded figure inside band.
- **Data Anomalies:** Every anomaly in the shipped pack is explicitly governed by Charter §4 & `consortium_ops_correspondence_2026.html`: 2,541 full-width Japanese Roman prefecture prefixes in intakes (`§4.2`), 1,071 restated `batch_id` pulls & 357 restated `transfer_id` pulls (`§4.1`, zero `pull_date` ties), 289 pre-merger `UNASSIGNED_LEGACY` clinic rows linked 100% cleanly via 18 mergers in `prefectural_clinic_mergers_fy25.tsv` (`§4.3`), and 7,502 `REBATE_CREDIT` adjustment memos (`§3.2(a)`, zero unmatched credits, zero `billed_specimens` on credit lines).
- **Giveaways:** **NONE.** Full regex/needle scan of all text/structured files confirms zero final figures, zero recommendation leaks, zero deliverable copies, zero method-name hints (`GEKS`, `Tornqvist`, `Vansteelandt`, `ecological`, `simplex`, `circularity`, `WAPE`, `cloglog` all return 0 hits across all governing documents).

---

## Gates A–E & Rules 8, 9, 10 Summary

- **Gate A (Correctness):** **PASS with `FIX_NOW` wording/figure cleanup** — core slate and decision reproduce cleanly; Alternatives Box #4 misidentifies `#2` under gross avoided spend (`Kobe-Chuo` instead of `Osaka-Kita`), Step 2 `r` lower band is slightly tight, and Slide 2 should label its minimum PY lead as single-step.
- **Gate B (Complete Grounded Inputs & Vocabulary):** **PASS** — 100% of decisive facts and Final Recommendation vocabulary (`Kyoto-Sakyo`, `KMDN-CAP-2027-01`, `250.0`, `239.0`, `turnkey`, `Kobe-Chuo`, `238.0`, `Priority Yield`, `avoided`, `outsourcing`) appear in shipped files.
- **Gate C (Uniquely Forced):** **PASS** — 0/1,320 valid combinations flip; every rival is solidly pinned.
- **Gate D (Analytical Difficulty, Not Semantics):** **PASS** — no semantic fork or planted requester objective.
- **Gate E (Unambiguous Prompt, Open Method):** **PASS** — single committed call and clear deliverables with zero method leakage.
- **Rule 8 (Zero Template Closeout Boilerplate):** **PASS** — mechanical scan and full reading of all 4 answer blocks confirm zero `F1`/`F2`/`F3` checklists, zero `"drop-one lattice"`, zero `"Cartesian method grid"`, zero `"0/N flips"`, and zero generator jargon.
- **Rule 9 (RED FLAG — Zero Planted Model-Selection Contests):** **PASS** — zero mentions of holdout RMSE, MAPE, Brier, deviance, BIC, AIC, CV, or model-selection contests in `kmdn_fy2027_capital_charter.txt`, `consortium_ops_correspondence_2026.html`, `consortium_equipment_quotes_fy27.json`, or Step-by-Step. Every diagnostic is a domain-native empirical closure/axiom check (district-month specimen conservation, index circularity, low-risk pool positivity closure).
- **Rule 10 (Real-World Mirroring & Mixed-Step-Kinds Audit):** **PASS** —
  - *No toy arrays or Gen-2 drift:* non-round realistic table counts (`40,592` intake rows, `14,422` courier legs, `10,977` clinic-months, `29,599` JSONL lines, `139,479` specimens across `33,309` variable-size pools); domain-realistic clinical distributions (`patient_age_years` 18–92 skew `-0.24`, `ward_acuity_score` 0.01–0.99, right-skewed `regional_ili_index` 0.02–7.28 skew `+1.48`, binary `urgent_triage_flag` 32.9%); zero `N(0,1)` latent indices; no policy PDF; no ratified tier table.
  - *Unified operational coupling:* exact 576-district-month specimen conservation (`3,524,448` received = referred); monthly referral volume correlates `r = +0.9490` with monthly external billing volume; monthly `regional_ili_index` correlates `r = +0.8521` with Stage-1 pool positivity; external oncology/transplant SKU share correlates `r = +0.6206` with screening `ward_acuity_score` and `r = +0.6104` with `patient_age_years`.
  - *Mixed step kinds (`<= 1` pure model-choice step):* Step 1 is multi-table ETL/cleaning/linkage + ecological catchment attribution; Step 2 is multi-line rebate settlement accounting + catalog-churn/index-number transitivity; Step 3 is the single statistical estimation/modeling step (imperfect-assay group-testing MLE + Dorfman optimization).
  - *Non-blocking realism observation:* In Step 2, deep promotional price-quantity bouncing (`>10%` single-month discount dips, `corr(dlogP, dlogQ) = -0.847`, `44.88%` chained Fisher drift) is heavily concentrated on `Kyoto-Sakyo` (while `Kobe-Chuo` and `Osaka-Kita` exhibit milder `1.20%–1.67%` drift and the remaining 8 labs `0.01%–0.12%`). Because Step 2's rebate netting (`-4.8%` to `-13.6%` across all 11 labs) and catalog churn (`+50%` to `+70%` unit-value inflation across all 11 labs) operate consortium-wide — and Steps 1 and 3 operate across all 18 districts / 11 labs — this does not trigger a Rule 10 `SEND_BACK`, and is logged strictly as an observational note.

---

## Fix (`FIX_NOW` — Solution Only)

- **Prompt (`prompt.txt`):** `none`
- **Input files (`target/`):** `none`
- **Solution (`submission.md` — and sync Slide 2 wording in the golden PPTX if it echoes the minimum lead sentence):**
  1. **Alternatives Box, Valid Route #4 (`submission.md`):** Replace:
     > `4. Ranking eligible sites under the JPY 250.0 million ceiling by total gross FY2027 avoided outsourcing spend instead of Priority Yield: Kyoto-Sakyo (JPY 973.94 million) still leads #2 Kobe-Chuo (JPY 899.18 million) by JPY 74.76 million (minimum gross lead JPY 60.10 million across tested valid specifications).`
     with:
     > `4. Ranking eligible sites under the JPY 250.0 million ceiling by total gross FY2027 avoided outsourcing spend instead of Priority Yield: Kyoto-Sakyo (JPY 973.94 million) still leads #2 Osaka-Kita (JPY 909.30 million) by JPY 64.64 million and #3 Kobe-Chuo (JPY 899.18 million) by JPY 74.76 million (minimum gross lead JPY 49.92 million across single-step tested valid specifications and JPY 33.63 million across joint multi-step combinations).`
  2. **Step-by-Step, Independent step 2 Result & Alternatives Box, Valid Route #2 (`submission.md`):**
     - Widen Kyoto-Sakyo's constant-quality annualized commercial tariff growth rate band from `(band 5.72% to 7.66%)` to `(band 5.15% to 7.66%)` so unweighted Time-Product Dummy (`5.62%`) and RYGEKS 19-month movement splice (`5.17%`) sit inside band alongside their already in-band net spreads.
     - In Alternatives Box Valid Route #2, change `GEKS-Fisher (32-month log-OLS, endpoint, YoY, or trailing 24-month log-OLS)` to `GEKS-Fisher (32-month log-OLS, endpoint, 20-pair full-ledger mean YoY, or trailing 24-month log-OLS)` so `"YoY"` cannot be misread as the single-pair `2026-11 / 2025-11` ratio (`13.38%`).
  3. **Supplementary Questions, Slide 2 summary (`submission.md`, and PPTX Slide 2 if applicable):** Clarify `(minimum Priority Yield lead 23.56 points across tested alternative specifications)` to specify `(minimum Priority Yield lead 24.83 points across single-step listed valid specifications and 18.07 points across joint multi-step combinations)`.
