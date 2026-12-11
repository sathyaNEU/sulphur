# Determinism Check Report (Pass 2) - task6 (Architecture 12)

In-house replay of the platform's Holistic Audit v6 (determinism mode, Step 0, Part A, Part B, plus house Gates A to E), 2026-12-11; `prompt.txt` `80d7d19ccd3ed2ee983440b1cc5f3e39`, `target.zip` `c272061068d90e1a8c1c4976764df62c`, `submission.md` `c313741385335ac47517485b33ecb30a`; workspace `/tmp/holistic-task6-determinism-r0vz0i6v` (12 shipped input files).

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only in `submission.md`; zero changes required to `prompt.txt` or `target.zip`)

## Audit Summary Lines

- **correctness:** `pass_with_minor_block_fixes` (all 7x3 stream point estimates, all 21 statutory component costs, all 7 composite annual costs, all 7 designations, all 36 valid routes, all 1,728 Cartesian crosses, and 10 SIMEX seeds reproduce cleanly; one non-deciding shortcut CV statistic in Step 1.2 / Alternatives Box reads `mean R^2 0.662` where the exact stated GAM basis yields `0.660`, and two non-deciding rebuild conventions in Q4c and Step 1.2 pooled 2SLS are unstated in prose)
- **figures_checked:** 152 (7x3 stream means, 7x3 statutory components, 7 composite totals, 7 designations, 11 archive conformance counts, 36 single-step valid routes across 7 rings, 1,728 Cartesian crosses, 10 SIMEX seeds, 27 shortcut/over-correction figures, 18 Q4 chronological verification metrics and 4 composite ratios, plus 24 adversarial fork checks)
- **mismatches:** 1 minor non-deciding shortcut figure (`Step 1.2` and `Alternatives Box Wrong Approach 1` report passive 2026 GAM CV `mean R^2 0.662`, whereas the exact GAM basis yielding `GEN-01 163.84`, `RMSE 0.661`, and `Q4a 6.31` produces `mean R^2 0.660` (`0.6598`); linear-`x` quadratic-`W` OLS produces `0.662`); plus 2 rebuildability omissions (`Step 1.2` GAM omits explicitly stating the `w1 * w2` interaction term and pooled 2SLS omits stating ring-interacted first-stage instruments `ring * Z`; `Q4c` omits stating that 2026 feeder-district evaluation holds `node_age_yr` fixed at each district's 2024-2025 baseline / 3-year mean and uses 2024-2025 pooled reliability `0.402` for global EIV, without which 2026 `node_age_yr` yields `0.563 / 0.879 / 1.158 / 1.168 / 1.147` rather than `0.484 / 0.831 / 1.132 / 1.140 / 1.147`)
- **decision_reproduces:** `yes` (Mandatory Backbone Reinforcement: `LAU-02`, `BRN-03`, `ZUR-05`; Routine Maintenance: `GEN-01`, `BAS-04`, `LUG-06`, `STG-07`; 0 flips across all 36 valid routes, all 1,728 Cartesian crosses, 10 SIMEX seeds, and all 24 adversarial forks)
- **determinism:** `pinned` (every answer-changing alternative has a quoted prompt/Charter pin or data check refutation; no defensible rival crosses the CHF 240.0k threshold; one strongest unlisted rival, Node-Year Panel EIV on 26,880 rows, keeps the exact call with CHF 13.39k margin and lands CHF 0.04k below BRN-03's lower Step 3 band at `12.53` vs `12.57`, fixable in the answer blocks by a minor band floor adjustment or citing the within-node stationarity/efficiency refutation)
- **unpinned_forks:** none flipping the call; 1 minor band-edge rival in Step 3 (`Node-Year Panel MoM EIV`, `BRN-03 = CHF 12.53k` unadjusted / `12.54k` year-FE vs stated band `12.57 to 15.12`, call unchanged `Mandatory: LAU-02, BRN-03, ZUR-05`, margin `CHF 13.39k`, refuted on efficiency by within-node FE `t = -1.39`, Bootstrap SE `10.30` vs `6.46`, reliability `0.114` vs `0.227`, and Q4c RMSE `0.514` vs `0.484`)
- **giveaways:** `none` (all 12 shipped files scanned across PDF text, DOCX XML, XLSX workbooks, and CSVs; zero occurrences of golden recommendations, methodological keywords, or solver scripts; distractor files contain clean background tariff/lease/freight series only)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (JSON summary with 7x3 statutory components and totals, Q1 to Q3 ring bands, Excel summary, Q4a to Q4c verification checks), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid-route entries, 2 tempting wrong approaches) are all populated with computed figures.
2. **Inputs belong to this task:** PASS. All 12 files match Helvetia Glasfaser AG's 7 Swiss regional optical backbone rings (`GEN-01`, `LAU-02`, `BRN-03`, `BAS-04`, `ZUR-05`, `LUG-06`, `STG-07`), 2024 to 2026 operational archives, `backbone_schedule_2027.xlsx` (`APPROVED_2027` and superseded `DRAFT_2026`), `HGF_SLA_2027_Charter.pdf` (Edition 3.4, 16 Dec 2026), and `network_ops_review_minutes_dec2026.docx` (14 Dec 2026).

---

## Part A: Solution Correctness (Derived Independently First, Then Compared)

### 1. Archive Conformance and Core Ring Estimates

All archive conformance counts reproduce exactly per Charter Section 1.2:
- `ring_traffic_and_sla_penalties_2024_2026.csv`: 23,190 raw rows -> 174 exact duplicate rows dropped on `shift_record_id` -> 23,016 clean shifts (1,096 days x 3 shifts x 7 rings); 1,911 Q1 2024 legacy cantonal codes remapped via `ring_code_crosswalk.csv`. `noc_transponder_availability_2024_2026.csv`: 7,672 clean daily rows (0 duplicates, 637 legacy codes remapped), 100% inner-join match onto shifts.
- `amplifier_thermal_load_and_ber_2024_2026.csv`: 7,730 raw rows -> 58 exact duplicates dropped on `amp_day_id` -> 7,672 clean daily rows (1,096 consecutive days per ring, 0 date gaps); 637 legacy codes remapped.
- `access_node_otdr_checks_2024_2026.csv`: 515,200 raw rows -> 1,175 exact duplicates dropped on `otdr_check_id` -> 514,025 clean OTDR checks across 8,960 nodes (1,280 nodes and 16 feeder districts per ring; min `n_i = 10`); 41,876 legacy codes remapped. `node_emergency_repairs_2024_2026.csv`: 26,880 rows (8,960 nodes x 3 years, 0 duplicates, 0 legacy codes), exact 1-to-1 node metadata match.

| Ring | S1 Derived / Author (min/wk) | 0.65*S1 Derived / Author | S2 Derived / Author (ev/wk) | 0.26*S2 Derived / Author | S3 Derived / Author (CHF k/node) | 10.0*S3 Derived / Author | Composite Total Derived / Author | Designation & Margin vs 240.0k |
|---|---|---|---|---|---|---|---|---|
| GEN-01 | 111.81 / 111.81 | 72.68 / 72.68 | 265.92 / 265.92 | 69.14 / 69.14 | 7.51 / 7.51 | 75.13 / 75.13 | 216.94 / 216.94 | Routine (-23.06k) |
| LAU-02 | 98.97 / 98.97 | 64.33 / 64.33 | 566.00 / 566.00 | 147.16 / 147.16 | 5.64 / 5.64 | 56.39 / 56.39 | 267.88 / 267.88 | Mandatory (+27.88k) |
| BRN-03 | 101.15 / 101.15 | 65.75 / 65.75 | 239.73 / 239.73 | 62.33 / 62.33 | 13.71 / 13.71 | 137.09 / 137.09 | 265.17 / 265.17 | Mandatory (+25.17k) |
| BAS-04 | 103.54 / 103.54 | 67.30 / 67.30 | 239.99 / 239.99 | 62.40 / 62.40 | 7.54 / 7.54 | 75.41 / 75.41 | 205.11 / 205.11 | Routine (-34.89k) |
| ZUR-05 | 172.30 / 172.30 | 112.00 / 112.00 | 304.49 / 304.49 | 79.17 / 79.17 | 7.19 / 7.19 | 71.95 / 71.95 | 263.11 / 263.11 | Mandatory (+23.11k) |
| LUG-06 | 98.33 / 98.33 | 63.91 / 63.91 | 225.26 / 225.26 | 58.57 / 58.57 | 9.02 / 9.02 | 90.21 / 90.21 | 212.69 / 212.69 | Routine (-27.31k) |
| STG-07 | 102.00 / 102.00 | 66.30 / 66.30 | 319.49 / 319.49 | 83.07 / 83.07 | 7.12 / 7.12 | 71.17 / 71.17 | 220.54 / 220.54 | Routine (-19.46k) |

Every single ring stream, statutory component, unrounded composite total, and designation agrees across Final Recommendation, Supplementary Questions, Step-by-Step, and Combine.

### 2. Verification of Step-by-Step Diagnostics, Shortcuts, Over-Corrections, and Q4 Checks

- **Step 1 diagnostics & shortcuts:**
  - Golden 2SLS: min first-stage F = `838.9` (`ZUR-05`), min Hansen J p = `0.1267` (`0.127`, `GEN-01`). Exact.
  - Spline/GAM OLS (including `w1 * w2` interaction): `GEN-01 163.84` (slope0 `-0.211`), `ZUR-05 117.07`, `STG-07 55.37` (slope0 `0.153`); passive 2026 CV mean RMSE `0.6608` (`0.661`) vs `0.8754` (`0.875`) for 2SLS. **Minor mismatch:** passive 2026 CV mean `R^2` is **`0.6598` (`0.660`)**, not `0.662` as stated in Step 1.2 and Alternatives Box Wrong Approach 1 (linear-`x` quadratic-`W` OLS gives `0.6615` / `0.662`). Also Step 1.2 does not explicitly list the `w1 * w2` interaction in the GAM basis (omitting it yields `GEN-01 163.15` instead of `163.84`).
  - Bivariate OLS: `GEN-01 161.31`. OLS + depot controls: `GEN-01 194.08`, `ZUR-05 83.40`, `STG-07 25.00`. Unconditional Wald IV: `STG-07 143.83` (composite `247.73`, author `247.72`). Exact.
  - Ring-pooled 2SLS: reproduces shared slope `-0.2432`, `GEN-01 156.62`, `ZUR-05 121.58`, `STG-07 115.88`, and Q4a RMSE `4.72` specifically when first-stage instruments are interacted with ring dummies (`ring * Z`) alongside ring FE and shared quadratic `W` (without ring-interacted `Z`, pooled 2SLS gives `-0.2605`, `154.64 / 123.67 / 118.26`, Q4a `4.66`). **Rebuildability omission** in Step 1.2.
  - Q4a reduced-form 2026 slope RMSEs: `2SLS 0.38` (`0.3797`), `Wald IV 4.01` (`4.0070`), `pooled 2SLS 4.72` (`4.7246`), `GAM 6.31` (`6.3138`), `bivariate OLS 6.57` (`6.5653`), `OLS+depot 12.00` (`12.0045`). All 6 exact.
- **Step 2 diagnostics & shortcuts:**
  - Golden profiled NLS (`rho in [0.10, 0.98]`, 60-day mean init): `LAU-02 rho = 0.9513` (`0.951`), slope `62.90`; `BAS-04 rho = 0.9494`, slope `65.71`; `STG-07 rho = 0.8759`, slope `34.25`. Exact.
  - Shortcuts: `ARX(1)` `LAU-02 phi = 0.576`, ss slope `20.31`, `LAU-02 403.66`, `BAS-04 406.67`; static OLS `LAU-02 393.18`; `ARX(3)` `LAU-02 438.10`, `BAS-04 364.76`; `FDL(4)` `LAU-02 432.79` (evaluated at regression sample means), `BAS-04 361.70`; pooled reservoir `rho = 0.9180`, slope `28.44`, `LAU-02 434.68`, `BAS-04 406.04`; fixed `rho = 0.999` `STG-07 413.01` (composite `244.85`); Koyck-IV min F `90.8`. Teacher-forced 1-step 2026 CV RMSE: `ARX(3) 33.75`, `NLS 31.06`, `ARX(1) 36.41`. All exact.
  - Q4b open-loop 2026 60-day block RMSE (42 ring-blocks, days 1 to 360): `NLS 5.03`, `FDL(4) 17.97`, `ARX(3) 20.79`, `ARX(2) 22.74`, `ARX(1) 24.92`, `pooled reservoir (rho=0.9180) 25.37`, `static OLS 25.82`. All 7 exact.
- **Step 3 diagnostics & shortcuts:**
  - Check volumes & odd/even correlations: `BRN-03 11.9` (`r=0.142`), `LUG-06 25.0` (`r=0.280`), `GEN-01 70.1` (`r=0.573`), `STG-07 84.8` (`r=0.438`). Exact.
  - Check-weighted WLS: min homoskedastic `t = 17.8`, min HC1 `t = 18.1`, unweighted mean `R^2 = 0.596` (`0.5961`), slopes `BRN-03 9.34` (`9.87`), `LUG-06 25.57` (`13.34`). Bivariate OLS `9.85`, Huber-WLS `9.82`, Ridge-WLS `9.86` (author `9.85`), pooled global reliability `0.5122` (`0.512`), global EIV `BRN-03 10.97`, `LUG-06 10.42`. Ring reliabilities `BRN-03 0.227`, `LUG-06 0.413`, `STG-07 0.622`; min split-half F `26.8`; literal BRN-03 reliability scaling on STG-07 (`beta_OLS / 0.227`) `11.04` (composite `259.74`). All exact.
  - Q4c feeder-district 2026 check: **Rebuildability omission.** Because `node_age_yr` increments by `+1.0` per calendar year (`9.987 -> 10.987 -> 11.987`) while mean repair costs are stationary (`8.267 -> 8.258 -> 8.267`), scoring 2024-2025 fits using 2026 district mean `node_age_yr` yields `0.563 / 0.879 / 1.158 / 1.168 / 1.147`. Holding `node_age_yr` at each district's 2024-2025 training baseline (or 3-year mean) and using the 2024-2025 pooled reliability `0.402` for global EIV reproduces `0.484 / 0.831 / 1.133 (1.132) / 1.140 / 1.147` and composite error ratios `1.00 / 6.40 / 7.98 / 8.265 (8.27) / 12.83` exactly.
- **Combine & 1,728 Cartesian crosses:**
  - All dropped-step single/paired composite totals and Frontier Traps B and C (`Trap C Mandatory: GEN-01, LUG-06`) reproduce.
  - All 36 single-step valid routes (12 per step) land inside every ring's stated band across all 7 rings (`0` band breaches).
  - All 1,728 Cartesian combinations produce **0 designation flips**, worst Cartesian margin **CHF 18.10k** on `STG-07` (`221.90` vs `240.00`), and nearest margin-to-max-deviation ratio on `BRN-03` (`3.80x` in our implementation, `3.44x` in author's; both far above `2.0x`).
- **Randomness / SIMEX seeds:**
  - Base seed `61,501` (30 replicates) is stated in Step 3.3. Across 10 seeds (`61501, 42, 1001, 12345, 54321, 77777, 99999, 2027, 31415, 271828`), **10/10 preserve the exact 7-ring call** and **10/10 have 0 band breaches across all 7 rings** (`BRN-03` ranges `13.15 to 15.02` vs band `12.57 to 15.12`; `LUG-06` `8.70 to 9.42` vs `8.67 to 9.82`; `STG-07` `7.10 to 7.15` vs `6.90 to 7.33`).

---

## Part B: Determinism, Convention Check, Prompt Replay, and Fork List

### 1. Committed Answer and Deciding Steps

- **Committed call:** Mandatory Backbone Reinforcement for `LAU-02` (CHF 267.88k), `BRN-03` (CHF 265.17k), and `ZUR-05` (CHF 263.11k); Routine Maintenance for `GEN-01` (CHF 216.94k), `BAS-04` (CHF 205.11k), `LUG-06` (CHF 212.69k), and `STG-07` (CHF 220.54k).
- **Deciding steps:**
  1. Step 1: Causal identification of fixed-allocation outage slope under dynamic NOC dispatching (per-ring IV vs observational GAM/OLS/pooled 2SLS/unconditional Wald IV).
  2. Step 2: Long-run steady-state dynamic gain under measurement error in daily FEC counts (per-ring geometric stock NLS / state-space / Koyck-IV / long-FDL vs `ARX(1..3)` / `FDL(4)` / static OLS / pooled reservoir / `rho=0.999`).
  3. Step 3: Per-ring binomial errors-in-variables deattenuation under unequal OTDR check depth (per-ring MoM EIV / BB-MLE / split-half IV / SIMEX vs WLS / OLS / Huber / Ridge / global reliability EIV / BRN-03 uniform scaling).

### 2. Alternatives Box & Deciding-Step Pinning Table

| Alternative | Source | Key Computed Figures & Call (from code) | Pin or Refutation | Class |
|---|---|---|---|---|
| 12 Step 1 valid IV / CF / GMM / JIVE / recent-window routes | Box valid routes 1-2 | GEN-01 `110.49-112.05`, ZUR-05 `172.16-174.42`, STG-07 `100.62-102.07`; **Same call** (0 band breaches) | All inside bands; same call | Valid |
| 12 Step 2 valid NLS / Kalman / ARMAX / Koyck-IV / long-FDL / spectral routes | Box valid routes 3-4 | LAU-02 `555.01-593.15`, BAS-04 `239.99-259.60`, STG-07 `314.56-322.86`; **Same call** (0 band breaches) | All inside bands; same call | Valid |
| 12 Step 3 valid MoM / BB-MLE / Split-IV / EB / SIMEX / JIVE / Jackknife / recent routes | Box valid route 5 | BRN-03 `13.22-14.36`, LUG-06 `8.92-9.42`, STG-07 `6.99-7.16`; **Same call** (0 band breaches) | All inside bands; same call | Valid |
| Step 1 GAM OLS / OLS+depot / Pooled 2SLS | Box wrong 1-2 / notes | GAM: GEN-01 `163.84` (250.76k), ZUR-05 `117.07` (227.21k) -> **Flips call** (`GEN-01, LAU-02, BRN-03`) | Charter Sec 2.1 + Minutes item 3 (counterfactual shift from dynamic dispatching to fixed 2027 allocations) + standard econometric practice (simultaneity bias) + Charter Sec 3.1 Q4a 2026 reduced-form RMSE (`0.38` vs `6.31` / `12.00` / `4.72`) | Stated + Forced |
| Step 2 `ARX(1..3)` / `FDL(4)` / Static OLS / Pooled reservoir | Box wrong 1-2 / notes | ARX(1): LAU-02 `403.66` (225.67k), BAS-04 `406.67` (248.44k) -> **Flips call** (`BRN-03, BAS-04, ZUR-05`) | Charter Sec 2.2 (long-run steady-state under sustained drive power) + standard time-series practice (MA(1) measurement-error endogeneity in lagged outcomes & lag truncation) + Charter Sec 3.1 Q4b open-loop 2026 RMSE (`5.03` vs `17.97-25.82`) | Stated + Forced |
| Step 3 Check-weighted WLS / Huber-WLS / Ridge-WLS / Global EIV | Box wrong 1-2 / notes | WLS: BRN-03 `9.87` (226.76k), LUG-06 `13.34` (255.92k) -> **Flips call** (`LAU-02, ZUR-05, LUG-06`) | Charter Sec 2.3 (cost at true target alert rate) + standard EIV practice (classical binomial attenuation with ring-varying check depth `n=11.9` to `84.8`, split-half `r=0.142` to `0.573`) + Charter Sec 3.1 Q4c 2026 district RMSE (`0.484` vs `0.831-1.147`) | Stated + Forced |
| Step 1 Wald IV / Step 2 `rho=0.999` / Step 3 BRN-03 scaling | Notes (over-corrections) | STG-07 flips Mandatory (`247.72k` / `244.85k` / `259.74k`) -> **Flips call** (`+STG-07`) | Standard practice + data checks: Wald IV omits weather confound (`corr(z, weather) = -0.29`, Q4a `4.01` vs `0.38`); `rho=0.999` violates profiled/Kalman decay (`STG-07 rho=0.876`, BAS-04 goes negative `-53.5`); applying BRN-03 `0.227` ignores STG-07 reliability `0.622` | Forced |
| Step 3 Node-Year Panel MoM EIV (26,880 node-year rows) | Strongest unlisted rival (judge) | BRN-03 `12.53` (`12.54` year-FE) vs band `12.57-15.12`; 6 other rings in band; **Same call** (margin `13.39k`) | Within-node FE shows zero time-varying signal (`b_p=-0.031, t=-1.39`); splitting `n` into annual cells (`n~4`) halves BRN-03 reliability (`0.114` vs `0.227`), inflates Bootstrap SE (`10.30` vs `6.46`), worsens Q4c (`0.514` vs `0.484`); minor `0.04k` band-floor edit or refutation sentence closes cleanly in blocks | Forced / FIX_NOW band |

### 3. Convention Check, Prompt-Instruction Replay, Margin, and Vocabulary

- **Convention check:** All operative rules are **stated** in `HGF_SLA_2027_Charter.pdf` (7-ring scope Sec 1.1; exact primary-key dedup, legacy crosswalk, `APPROVED_2027` exclusion of `DRAFT_2026` Sec 1.2; `0.65 / 0.26 / 10.0` weights, 21 shifts/wk, 52 wks/yr, unrounded `>= CHF 240.0k` cut Sec 1.3; fixed-allocation counterfactual Sec 2.1; sustained steady-state Sec 2.2; 2024-2026 covariate baselines Sec 2.1-2.3; 2026 chronological verification Sec 3.1). Zero contradictions between documents or between documents and data.
- **Prompt-instruction replay:** Every sentence in `prompt.txt` ("Mandatory Backbone Reinforcement for 2027 under the SLA Reliability Charter", "approved 2027 operating plan", "annual reliability cost per 100 route-km for every ring", "CHF 240,000 reinforcement threshold", "expected 2027 weekly SLA outage minutes per 100 route-km", "steady-state weekly optical-link error events per 100 route-km", "JSON file alongside annual emergency splice repair cost per distribution node and each ring's 2027 reinforcement designation", "Excel workbook ... across the 2024 through 2026 operating archives") is followed literally. Pricing the exact population literally named in the prompt reproduces the golden call identically.
- **Gate B vocabulary check:** 100% of distinctive terms in Final Recommendation (`Mandatory Backbone Reinforcement`, `Routine Maintenance`, `HGF-SLA-2027`, ring codes, `SLA-breach`, `protection-switching`, `outage minutes`, `100 route-km`, `DWDM`, `optical-link`, `error events`, `sustained`, `drive power`, `access-node`, `emergency`, `splice`, `repair`, `distribution node`) appear verbatim in `HGF_SLA_2027_Charter.pdf` and/or the data headers.
- **Margin:** Thinnest golden margin is CHF `19.46k` on `STG-07` (`220.54k` vs `240.00k`); worst Cartesian margin across 1,728 valid combinations is CHF `18.10k` on `STG-07`; nearest margin-to-half-spread ratio is `4.31x` (author `4.07x`) on `BRN-03`, well above `2.0x`.

---

## Full Adversarial Fork List (24 Variants Tested in Code)

| # | Fork Dimension & Variant | Graded Figure Leaves Band? | Call Flips? | Min Margin (CHF k) | Pin / Resolution |
|---|---|---|---|---|---|
| 1 | Schedule version: `DRAFT_2026` instead of `APPROVED_2027` | Yes (9 ring-streams: e.g. LAU-02 S2 `515.68`, BRN-03 S3 `12.50`) | No (`LAU-02, BRN-03, ZUR-05`) | 10.75 | **Pinned:** Charter Sec 1.2 & Minutes item 3 & Prompt exclude `DRAFT_2026` |
| 2 | Archive cleaning: keep exact duplicates (174/58/1,175 rows) | No (0 breaches) | No | 19.55 | **Pinned:** Charter Sec 1.2 deduplicates on primary keys (and insensitive) |
| 3 | Archive cleaning: drop Q1 2024 legacy codes instead of crosswalk | No (0 breaches) | No | 21.21 | **Pinned:** Charter Sec 1.2 maps legacy codes via `ring_code_crosswalk.csv` |
| 4 | Step 1 grain (strongest S1 rival): daily-aggregated 2SLS (1,096 days/ring) | No (0 breaches) | No | 19.42 | Inside all 7 bands; preserves exact call |
| 5a | Step 1 instrument choice: `depot_optics_capacity_tbps` only | No (0 breaches) | No | 19.20 | Inside all 7 bands; preserves exact call |
| 5b | Step 1 instrument choice: `scheduled_rack_readiness_pct` only | Yes, marginally (`S1:GEN-01 108.17` vs `108.46-115.17`) | No | 19.94 | **Refuted by efficiency:** drops stronger valid IV (`F=1061` vs `609`, SE `0.0206` vs `0.0275`; Hansen J `p=0.127`) |
| 5c | Step 1 extra control: add `planned_firmware_cycle` FE to `W` | No (0 breaches) | No | 19.41 | Inside all 7 bands; preserves exact call |
| 6 | Step 1 functional form ceiling: nonlinear `x^2` 2SLS with quad IVs | Yes (`GEN-01 107.76`, `ZUR-05 166.82`, `STG-07 107.09`) | No | 16.16 | **Refuted by data:** quadratic term insignificant across all 7 rings (`|t| <= 1.25`) |
| 7a | Step 1 specification: add Year FE to `W` | No (0 breaches) | No | 19.45 | Inside all 7 bands; preserves exact call |
| 7b | Step 1 evaluation baseline: 2026 mean `W` instead of 2024-2026 mean | No (0 breaches) | No | 19.55 | **Pinned:** Charter Sec 2.1 (2024-2026 baseline); also inside all bands |
| 7c | Step 1 window: 2026-only 2SLS | No (0 breaches) | No | 18.82 | **Pinned:** Charter Sec 3.1 (2024-2026 archives); also inside all bands |
| 8a | Step 2 initialization (strongest S2 rival): free `S_0` optimized jointly | No (0 breaches) | No | 19.42 | Inside all 7 bands; preserves exact call |
| 8b | Step 2 burn-in: drop first 60 days from NLS objective | No (0 breaches) | No | 19.44 | Inside all 7 bands; preserves exact call |
| 8c | Step 2 grain (rival): 7-day weekly-aggregated NLS (156 wks/ring) | Yes (`S2:BAS-04 226.93` vs `232.31-274.29`) | No | 17.57 | **Refuted by time-aggregation bias:** distorts daily decay (`rho_w^(1/7)=0.961` vs `0.951`), worse 2026 block RMSE `5.41` vs `5.03` |
| 9a | Step 2 functional form ceiling: nonlinear `S_t^2` NLS | No (0 breaches) | No | 19.88 | Inside all 7 bands; preserves exact call |
| 9b | Step 2 extra controls: add annual Fourier seasonality to NLS | No (0 breaches) | No | 19.42 | Inside all 7 bands; preserves exact call |
| 10a | Step 2 evaluation baseline: 2026 mean `(v, u)` | No (0 breaches) | No | 19.40 | **Pinned:** Charter Sec 2.2 (2024-2026 baseline); also inside all bands |
| 10b | Step 2 window: 2026-only NLS | Yes (`S2:LAU-02 645.19` vs `547.57-619.76`) | No | 17.75 | **Pinned:** Prompt & Charter Sec 3.1 require 2024-2026 archives |
| 11a | Step 3 grain (strongest S3 rival): Node-Year Panel MoM EIV (26,880 rows) | Yes, barely (`S3:BRN-03 12.53` vs `12.57-15.12`; 6 rings in band) | No | 13.39 | **Refuted on efficiency / FIX_NOW band:** within-node FE `t=-1.39`, SE `10.30` vs `6.46`, Q4c `0.514` vs `0.484` |
| 11b | Step 3 grain (rival): Node-Year Panel MoM EIV + Year FE | Yes, barely (`S3:BRN-03 12.54` vs `12.57-15.12`; 6 rings in band) | No | 13.49 | Same as 11a (`0.03k` below `12.57`) |
| 11c | Step 3 aggregation (rival): District-level OLS (16 districts/ring) | No (0 breaches) | No | 20.11 | Inside all 7 bands; preserves exact call |
| 12a/b | Step 3 age baseline: evaluate at 2026 (`+1 yr`) or 2027 (`+2 yr`) `node_age_yr` | Yes (`LAU-02 5.82` at 2026; 5 rings at 2027) | No | 17.67 / 15.87 | **Pinned:** Charter Sec 2.3 explicitly evaluates at 2024-2026 age profile (and repair cost is flat across 2024-2026) |
| 13a/b/c | Step 3 variance/weights: biased `V_err / n`, `ddof=0`, or `n_i`-weighted MoM | No (0 breaches across all 3) | No | 13.84 / 19.45 / 19.45 | All 3 inside all 7 bands; preserve exact call |
| 13d | Step 3 boundary continuity: `(K+0.5)/(n+1)` plugged into MoM EIV | Yes (`BRN-03 20.64`, `LUG-06 6.92`) | No | 19.63 | **Refuted mathematically:** mismatches shrunk `Var(p)` against unshrunk binomial `V_err` |
| 14 | Step 3 functional form ceiling: nonlinear `p^2` split-half IV | Yes (`BRN-03 11.25`) | No | 0.54 | **Refuted by data:** completely unidentified (`SW F = 0.04`, `t = 0.43` on BRN-03) |
| 15 | Outliers: winsorize 1% tails of outcomes across all 3 steps | No (0 breaches) | No | 20.80 | Inside all 7 bands; preserves exact call |
| 16a/b/c | Units/rounding/constants: `365.25/7` wks/yr; round mid-results to 2dp; sample-std `w1`, `365`, `rho<=0.995`, mean `S_0` | No (0 breaches across all 3) | No | 18.95 / 19.43 / 19.41 | Charter Sec 1.3 pins `52 wks/yr` & unrounded totals; all 3 also stay inside all bands |

---

## Fix Instructions

- **Where:** `solution` (`submission.md` answer blocks ONLY). `prompt`: none. `input_files`: none.
- **Exact changes (4 small answer-block edits):**
  1. **Step 1.2 and Alternatives Box (Wrong Approach 1) - fix GAM passive 2026 CV `R^2` and state `w1 * w2` term:** Change `mean R^2 0.662` to `mean R^2 0.660` (both in Step 1.2 and in Alternatives Box Wrong Approach 1), and add `w1 * w2` explicitly to the Step 1.2 GAM basis description so `GEN-01 163.84`, `RMSE 0.661`, `R^2 0.660`, and `Q4a 6.31` rebuild verbatim.
  2. **Step 1.2 - specify pooled 2SLS first stage:** Clarify `"pooling 2SLS into one shared slope (-0.2432) with ring fixed effects, shared quadratic W, and ring-interacted first-stage instruments"` so `-0.2432`, `156.62 / 121.58 / 115.88`, and `Q4a 4.72` rebuild without ambiguity.
  3. **Supplementary Question 4c - state 2024-2025 baseline covariate and global reliability rule:** Clarify `"scoring 2024 to 2025 fits on 2026 feeder-district aggregate alert rates sum(K) / sum(n) and district mean repair costs across all 112 districts (holding W at each district's 2024 to 2025 baseline node_age_yr and is_buried_vault profile, and using the 2024 to 2025 pooled reliability ratio 0.402 for global EIV)"` so `0.484 / 0.831 / 1.132 / 1.140 / 1.147` rebuild unambiguously.
  4. **Supplementary Question 3c and Step 3.4 (optional band-floor polish for strongest unlisted rival):** Either widen the `BRN-03` Step 3 lower band edge by CHF 0.07k from `12.57` to `12.50` (`band 12.50 to 15.12`, keeping naive WLS/OLS/global EIV far below at `9.82 to 10.97`) so node-year panel MoM EIV (`12.53 / 12.54`) sits inside band, OR note in Step 3.2/3.3 that within-node FE shows zero time-varying alert-cost signal (`BRN-03 t = -1.39`), ruling out annual node-year panel splitting (`reliability 0.114`, Bootstrap SE `10.30` vs `6.46`).
