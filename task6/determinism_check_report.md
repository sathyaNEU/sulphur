# Determinism Check Report - task6 (Holistic Audit v6, Determinism Mode)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B, plus Gates A to E), 2026-12-11; `prompt.txt` `f1cda054d8b464189249eec2d25c9728`, `target.zip` `4430360074d59a198f3104004d605740`, `submission.md` `ce57de99b23371d6decb389301ed6c6b`.

> **Isolation note:** Audited strictly from the `holistic.py` isolated workspace (`/tmp/holistic-task6-determinism-7o02txoi`) containing `prompt.txt`, the 13 shipped input files under `inputs/`, and the four written answer fields (`final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths`). Per the determinism-judge isolation contract, `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, and `golden/` deliverables were not read; golden CSV/XLSX/PPTX tie-back and LibreOffice live-formula verification remain with the build thread.

---

## Executive Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` only; zero changes required to `prompt.txt` or `target/`)
- **correctness:** `mostly_correct` (all archive cleaning counts, all 21 component rates, all 7 composite losses, all 21 bands, all 6 valid-route boxes, and the main recommendation reproduce to `0.00`; however, 1 factually false prose statement in Step 2.4, 1 mathematically invalid 2026 Arm-H verification pin for Step 1 mean-only anchoring in Supp Q4a / Alternatives Box #2, and several minor hurried-figure / wording mismatches require answer-block repair)
- **figures_checked:** 118 (7 cleaning/conformance counts, 21 primary component rates + 21 bands, 7 composite losses + 3 gaps, 9 primary model parameters `gamma_g`/`sigma_d`/`rho_g`, 18 valid-route figures, 24 shortcut/wrong-approach figures, 14 held-out 2026 verification RMSEs & composite ratios, 6 single-step drop/repair calls, 4 Cartesian margin stats)
- **mismatches:** 3 grouped `FIX_NOW` answer-block defects (details below):
  1. **Step 2.4 factual error on historical cycle support:** claims "every approved 2027 cadence sits strictly inside its network's historical reset-cycle support", which is false for `TRG-05` (approved `64` vs historical max `50` operating days, support `[18, 50]`) and `NPE-07` (approved `72` vs historical max `60` operating days, support `[18, 60]`).
  2. **Step 1 mean-only anchoring 2026 Arm-H pin (`10.50 pp`):** a coherent location-only anchoring model (`mu_a = (1-gamma)*mu + gamma*log(A_a)`, `sigma_a = sigma_arm`) predicts 2026 Arm H identically to joint decompression (`1.53 pp`, not `10.50 pp`). Our reproduction gets `10.25 pp` only by artificially double-compressing `sigma_arm` by `(1 - gamma)` again in the Arm-H forward pass (`AKL-01` mean-only also reproduces as `122.14`, not `122.00`). The true pin ruling out mean-only anchoring is individual anchoring coherence (Herriges-Shogren `C_obs = (1-gamma)*C + gamma*log(A)`) plus the nonparametric fixed-point identity at `A = 100` (`Probit@100` gives `AKL-01 = 301.58`, all 7 networks inside bands).
  3. **Minor hurried-figure and segmentation-rule mismatches:** (a) Step 2.3 omits stating the initial/final cycle rule needed to reproduce `733 / 1190 / 938` cycles (exclude initial left-truncated pre-first-reset segment, include final right-censored open segment if length `>= 15`); (b) Step 2.2 unshrunk OLS (`TRG-05 254.00, NPE-07 195.74`) reproduces at `min_len = 12`, whereas at `min_len = 15` it gives `250.41 / 192.85`; (c) Step 1.3 uniform over-correction `gamma = 0.66` (`NPE-07 384.18`, total `590.59`, composite RMSE ratio `8.92x`) does not match fixed-`gamma` MLE (`411.57`, total `617.98`, composite ratio `9.96x`; `384.22` only arises from inverting unweighted arm-mean `mu_bar` without refitting MLE); (d) minor shortcut 2026 RMSE discrepancies: Step 1 Arm-FE (`31.28` vs our `30.63 pp` unweighted / `30.74 pp` weighted avg of L&M), Step 2 TWFE (`3.120` vs `3.042 mV`), Per-rig REML (`1.898` vs `1.636 mV`, WLG-02 `45.76` vs `45.14`), Raw peer-demeaned (`1.708` vs `1.723 mV` all days / `1.758 mV` non-initial), Unshrunk OLS (`1.182` vs `1.186` at `min_len=12` / `1.189` at `min_len=15`); (e) Combine's `"tightest network margin-to-maximum-Cartesian-deviation ratio is 3.06 times (AKL-01)"` does not reproduce against the 340 screen/rank boundaries (`NPE-07` is tightest at `32.59 / 17.81 = 1.83x`, `AKL-01` is `86.90 / 25.16 = 3.45x`), and `"exact Top-3"` should be phrased as the Priority Intervention Top-3 set `{AKL-01, WLG-02, HLZ-04}` because internal `#1/#2` order swaps in 508/1,728 extreme Cartesian crosses while the Top-3 set and `#4` runner-up `NPE-07` have `0/1,728` flips.
- **decision_reproduces:** `yes` (`Top-3 Priority Intervention (2027) = {AKL-01, WLG-02, HLZ-04}`, `Next-in-Line Runner-Up (#4) = NPE-07`, `Routine Monitoring = {TRG-05, DUD-06, CHC-03}`)
- **determinism:** `pinned` (0/1,728 call flips across all valid Cartesian crosses and 0 call flips across every protocol-compliant rival, including Frank Copula MNAR, model-free `Probit@100`, Student-t(5), Log-Weibull, 2026-only, support-capped Step 2, Heckit variants, and Brownian Random Walk; every call-flipping alternative has a solid quoted prompt/policy pin, data check, or standard-practice refutation)
- **unpinned_forks:** `none` (every fork that flips the call or leaves a graded band has an explicit quoted pin, data refutation, or standard-practice pin; note that Alternatives Box #2 must replace its flawed `10.50 pp` Arm-H pin with the valid Herriges-Shogren / `A = 100` fixed-point pin)
- **giveaways:** `none` (zero golden values, zero method/estimator terms, zero recommendations in `prompt.txt`, `TPI_RM_2027_Reliability_Measurement_Basis.pdf`, `board_reliability_review_minutes_dec2026.docx`, or Excel/CSV inputs; zero em/en dashes across all text files and answer blocks)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Answers (Q1 to Q4), Step-by-Step Solution (Independent steps 1, 2, 3 + Combine), and Alternatives Box (6 valid-route items, 2 tempting wrong-approach items) are complete with numeric results.
2. **Inputs belong to this task:** PASS. All 13 files in `inputs/` belong to Tasman Precision Instruments Ltd. (New Zealand, NZD, Standard `TPI-RM-2027` Edition 3.1, 7 networks `AKL-01` through `NPE-07`, closed 31 December 2026). Full XML/table extraction of the PDF (`pdftotext -layout` + `pypdf`), DOCX (`word/document.xml` paragraphs + tables), and both XLSX workbooks (`openpyxl` formulas + values) confirmed zero dropped tables and zero hidden comments/sheets.

---

## Part A: Solution Correctness

### A.1 Archive Cleaning & Conformance (Independent Derivation vs Author)

| Input File | Raw Rows | Exact Key Dups Removed | Clean Rows | Legacy Q1 2024 Codes Mapped | Other Checks | Author Match |
|---|---:|---:|---:|---:|---|---|
| `field_severity_brackets_2024_2026.csv` | 42,347 | 347 (`assessment_id`, full-row) | 42,000 | 3,408 (3,433 raw) | 6,000/net; 14,000/yr | EXACT |
| `field_assessment_dispatch_2024_2026.csv` | 42,000 | 0 | 42,000 | 3,408 | 12,000 South Island `DD/MM/YYYY` (`CHC-03`, `DUD-06`); 0 nulls; 0 net/yr mismatches | EXACT |
| `daily_rig_telemetry_2024_2026.csv` | 232,084 | 1,084 (`telemetry_id` = `rig_id+obs_date`, full-row) | 231,000 | 18,788 (18,875 raw) | 308 rigs (44/net) x 750 op-days (250/yr) | EXACT |
| `calibration_reset_log_2024_2026.csv` | 5,156 | 0 | 5,156 | 435 | 100% of `reset_date` in `obs_date` | EXACT |
| `commissioning_verification_2024_2026.csv` | 84,518 | 518 (`module_id`, full-row) | 84,000 | 6,806 (6,850 raw) | 45,877 / 84,000 = `54.62%` unreturned | EXACT |
| `outreach_contact_attempts_2024_2026.csv` | 84,000 | 0 | 84,000 | 6,806 | 0 net/yr mismatches; `outreach_tier` 1-to-1 with `scheduled_retry_rounds` | EXACT |
| `network_calibration_plan_2027.xlsx` | 7 rows/sheet | - | 7 | - | `APPROVED_2027` cadences `[62,88,72,72,64,66,72]`; `DRAFT_2026` `[56,52,66,64,48,60,54]` excluded | EXACT |

Distractor files (`depot_fleet_fuel_and_lease_ledger_2024_2026.xlsx`, `nz_industrial_power_tariffs_2024_2026.csv`, `spare_sensor_freight_log_2024_2026.csv`) verified clean (84 quarterly rows, 252 monthly rows, 252 monthly rows) with no overlap into the pinned Section 2.1 loss formula.

### A.2 Primary Component Rates, Bands, and Composite Losses (`L_g = 1.00*R1 + 0.70*R2 + 0.65*R3`)

| Rank | Network | R1 (Ours / Author) | R1 Band | R2 (Ours / Author) | R2 Band | R3 (Ours / Author) | R3 Band | Unrounded `L_g` (Ours / Author) | 2027 Designation |
|---:|---|---:|---|---:|---|---:|---|---:|---|
| 1 | AKL-01 Auckland | 303.02 / 303.02 | [290.59, 312.12] | 63.45 / 63.45 | [51.95, 69.97] | 172.39 / 172.39 | [157.52, 177.56] | **459.49 / 459.49** | Priority Intervention (2027) |
| 2 | WLG-02 Wellington | 118.56 / 118.56 | [108.52, 122.12] | 301.59 / 301.59 | [292.54, 311.04] | 182.59 / 182.59 | [169.26, 197.05] | **448.36 / 448.36** | Priority Intervention (2027) |
| 3 | HLZ-04 Hamilton | 120.98 / 120.98 | [111.45, 124.62] | 126.62 / 126.62 | [117.90, 131.10] | 345.63 / 345.63 | [335.25, 358.34] | **434.27 / 434.27** | Priority Intervention (2027) |
| 4 | NPE-07 Napier | 166.18 / 166.18 | [150.99, 171.17] | 121.15 / 121.15 | [116.07, 134.43] | 187.08 / 187.08 | [181.47, 192.70] | **372.59 / 372.59** | Next-in-Line Runner-Up |
| 5 | TRG-05 Tauranga | 116.32 / 116.32 | [107.45, 119.81] | 56.21 / 56.21 | [28.61, 58.20] | 239.85 / 239.85 | [232.65, 247.05] | **311.57 / 311.57** | Routine Monitoring |
| 6 | DUD-06 Dunedin | 119.48 / 119.48 | [111.07, 124.75] | 64.97 / 64.97 | [57.58, 72.97] | 215.31 / 215.31 | [208.85, 223.69] | **304.91 / 304.91** | Routine Monitoring |
| 7 | CHC-03 Christchurch | 25.08 / 25.08 | [11.21, 26.54] | 111.68 / 111.68 | [108.33, 121.82] | 299.92 / 299.92 | [290.13, 308.92] | **298.21 / 298.21** | Routine Monitoring |

- **Key parameters verified to 0.0000:** Step 1 `gamma_g`: AKL-01 `0.5571`, CHC-03 `0.5982`, NPE-07 `0.3284`; Step 2 cycle counts (non-initial, `len >= 15`): WLG-02 `733`, TRG-05 `1190`, NPE-07 `938`; Step 2 `sigma_d`: WLG-02 `0.0933`, TRG-05 `0.0515`, NPE-07 `0.0621`, TRG-05 pooled `sig_eps = 3.385 mV`; Step 3 `rho_g`: HLZ-04 `-0.7216`, DUD-06 `+0.6790`, NPE-07 `+0.2632`.
- **Combine gaps verified to 0.00:** Rank 3 (`HLZ-04`) minus Rank 4 (`NPE-07`) = `61.68k`; Rank 4 (`NPE-07`) minus `340.0k` screen = `32.59k`; Rank 4 minus Rank 5 (`TRG-05`) = `61.02k`. Using 2dp rounded components gives `CHC-03 = 298.20` (confirming author followed Sections 1.3 & 3.4 unrounded rule to obtain `298.21`).
- **Band audit:** Every one of the 21 bands spans at least `+/- 3.0%` around the primary estimate and contains all 12 valid variants per step.

### A.3 Valid Routes, Wrong Approaches, Hurried Figures & Verification RMSEs Audit

| Claimed Figure / Check | Author Value | Independent Recomputation | Status |
|---|---:|---:|---|
| Valid Route 1: Step 1 Student-t(12) / Log-Logistic (AKL, CHC, NPE) | 297.00/291.33; 20.08/18.38; 156.99/151.86 | 297.00/291.33; 20.08/18.38; 156.99/151.86 | EXACT (all inside bands) |
| Valid Route 2: Step 1 Min-Chi2 / 2-Step Inv (AKL, CHC, NPE) | 302.93/303.43; 25.84/11.91; 166.34/166.20 | 302.92/303.43; 25.84/11.92; 166.33/166.20 | EXACT (within 0.01; inside bands) |
| Valid Route 3: Step 2 REML / PM EB (WLG, TRG, NPE) | 306.76/307.26; 56.85/55.69; 125.07/129.01 | 306.99/307.26; 57.10/55.69; 125.27/129.01 | MATCH (PM exact; REML within 0.25; inside bands) |
| Valid Route 4: Step 2 MoM / 5-day Jump (WLG, TRG, NPE) | 302.59/297.90; 29.96/30.68; 116.90/120.04 | 302.58/297.92; 28.61/32.00; 116.58/120.96 | MATCH (close; all inside bands) |
| Valid Route 5: Step 3 Logistic / Probit MNAR linZ (HLZ, DUD, NPE) | 357.48/355.13; 223.17/220.73; 192.11/191.76 | 357.48/355.13; 223.17/220.73; 192.11/191.76 | EXACT (all inside bands) |
| Valid Route 6: Step 3 Flex BVP / Het 2-Step Heckit (HLZ, DUD, NPE) | 348.00/352.80; 215.72/212.70; 186.77/187.08 | 348.08/352.80; 215.65/212.70; 186.63/187.08 | EXACT (within 0.14; inside bands) |
| Step 1 Calendar-day scaled R2 (WLG, TRG, NPE) | 299.24, 56.35, 120.54 | 299.24, 56.35, 120.54 | EXACT (empirical `cal/op` ratio) |
| Step 1 shortcuts: Pooled MLE / Raw / Arm-FE (AKL, CHC, NPE) | 196.66/232.67/32.32; 127.31/201.50/0.00; 112.49/117.67 | 196.66/232.67/32.32; 127.31/201.50/0.00; 112.49/117.67 | EXACT |
| Step 1 Pooled national `gamma` (AKL, CHC) | `0.4308`; 229.69, 42.80 | `0.4308`; 229.69, 42.80 | EXACT |
| Step 1 Mean-only no SD decomp (AKL, NPE) | 122.00, 74.45 | 122.14, 74.45 | MINOR DIFF (+0.14 on AKL) |
| Step 1 Uniform over-corr `gamma=0.66` NPE-07 (total loss) | 384.18 (590.59) | Fixed-gamma MLE: **411.57** (617.98); unweighted `mu_bar` inversion: 384.22 | **MISMATCH (FIX_NOW #3c)** |
| Step 2 shortcuts: max `|corr|`, TWFE max slope, Raw peer dev | `<= 0.0190`, `<= 0.0106`, WLG 122.03 / TRG 243.91 | `0.0190`, `0.0104`, WLG 122.03 / TRG 243.91 | EXACT |
| Step 2 Per-rig REML WLG-02 / Unshrunk OLS (TRG, NPE) | 45.76 / 254.00, 195.74 | 45.14 / `min_len=12`: 254.00, 195.74 (`min_len=15`: 250.41, 192.85) | **FIX_NOW #3b** (state `min_len=12` or align) |
| Step 2 Uniform over-corr WLG `sig_d` NPE-07 (total loss) | 237.29 (453.89) | 237.22 (`mu_d=0`) / 237.63 (net `mu_d`) | EXACT (within 0.34) |
| Step 2.4 historical cycle support claim | "every approved 2027 cadence sits strictly inside its network's historical reset-cycle support" | **FALSE for TRG-05 (64 vs `[18,50]`) & NPE-07 (72 vs `[18,60]`)** | **FACTUAL ERROR (FIX_NOW #1)** |
| Step 3 shortcuts: national `corr(Y,Z|R=1)`, CC, AIPW(X), AIPW(X,Z) | `-0.0568`; HLZ 225.44/182.70/156.05; DUD 380.45/341.48/387.68; NPE AIPW 245.66 | `-0.0568`; HLZ 225.44/182.70/156.05; DUD 380.45/341.48/387.68; NPE 245.66 | EXACT |
| Step 3 Pooled national `rho` / Uniform `rho=-0.78` | `+0.0851` (HLZ 175.25, DUD 320.02) / NPE 494.92 (572.69) | Network-FE BVP `+0.0849` (175.26, 320.07) / NPE 494.92 (572.69) | EXACT |
| Supp Q4a 2026 Arm-H RMSE: Joint / Pooled / Raw / Arm-FE / Mean-only | 1.53 / 28.27 / 28.25 / 31.28 / **10.50** pp | 1.53 / 28.27 / 28.25 / 30.63 / **1.53** pp (consistent) or 10.25 pp (double-compressed) | **INVALID PIN (FIX_NOW #2)** & **#3d** |
| Supp Q4b 2026 Reset-Jump RMSE: DL EB / Raw / TWFE / PerRig / Unshrunk | 0.648 / 1.708 / 3.120 / 1.898 / 1.182 mV | 0.648 / 1.723 / 3.042 / 1.636 / 1.186 (`min12`) mV | DL exact; minor shortcut diffs (**FIX_NOW #3d**) |
| Supp Q4c 2026 T4-T1 Shift RMSE: Per-net BVP / CC & MAR / Pooled-rho | 2.47 / 16.58 / 13.96 pp | 2.47 / 16.58 / 13.97 pp | EXACT |
| Supp Q4d Composite error ratio: Default / Raw / ArmFE+PerRig+AIPW / One-fact / Over-corr | 9.29 / 9.29 / 10.05 / 4.79 / 8.92x | 9.29 / 9.29 / 10.05 (from author RMSEs) / 4.79 (depends on invalid 10.50) / 9.96x (fixed-gamma MLE) | **FIX_NOW #2 & #3c** |
| Single-step independence drops & one-fact partial repair calls | 7 exact Top-3 + RU flips claimed | All 7 calls reproduced identically | EXACT |

---

## Part B: Determinism & Adversarial Fork Stress-Test

### B.1 Committed Answer & Deciding Steps
- **Committed recommendation:** Prioritize `{AKL-01 Auckland, WLG-02 Wellington, HLZ-04 Hamilton}` for 2027 reliability intervention (`L_g = 459.49, 448.36, 434.27 >= 340.0k`), designate `NPE-07 Napier` as #4 Next-in-Line Runner-Up (`372.59k >= 340.0k`), and keep `{TRG-05 Tauranga, DUD-06 Dunedin, CHC-03 Christchurch}` on Routine Monitoring (`311.57, 304.91, 298.21 < 340.0k`).
- **Three independent deciding steps:** (1) Decompressing randomized opening-reference anchoring in interval-censored repair severity (decides `AKL-01` vs `CHC-03`); (2) Separating random per-cycle calibration drift dispersion from daily noise across `APPROVED_2027` cadences (decides `WLG-02` vs `TRG-05`); (3) Modeling opposite-signed network-specific MNAR non-response via exogenous outreach retry tiers (decides `HLZ-04` vs `DUD-06`). Dropping any single step to its naive default flips the Top-3 slate.

### B.2 Adversarial Fork List (20 Rows Run in Code)

| # | Fork / Alternative | Source | Figures (Key Networks) & Resulting Call | Leaves Band? | Call Flips? | Pin / Resolution |
|---:|---|---|---|---|---|---|
| 1 | **Population as named: Total fleet loss** (`L_g * active_rigs_2027 / 100`) vs per-100-active-rigs | Choice point / Rule 4 | `AKL 909.8, WLG 735.3, CHC 638.2, HLZ 634.0` -> Top 3 `{AKL, WLG, CHC}`, RU `HLZ` | Yes (unit) | **Yes** | **PINNED (Prompt & TPI-RM-2027 Sec 1.3, 2.1):** Prompt explicitly asks "exceed NZD 340 thousand **per 100 active rigs**"; Sec 1.3 & 2.1 explicitly pin per-100-active-rigs basis. |
| 2 | **Unweighted sum** `R1 + R2 + R3` or adding **3 distractor ledgers** (fleet fuel/lease, freight, tariffs) | Choice point | Unweighted: `{WLG, HLZ, AKL}`, RU `NPE`; +Fleet/Freight: `{AKL, WLG, HLZ}`, RU `NPE` | Yes | No (Top 3 set holds) | **PINNED (TPI-RM-2027 Sec 2.1 & 3.4):** Explicit additive formula `L_g = 1.00*R1_g + 0.70*R2_g + 0.65*R3_g`. |
| 3 | **Skip dedup or drop legacy Q1 2024 codes** | Anomaly / choice point | Step 1 no-dedup: `AKL 303.35, NPE 165.68`; drop legacy: `AKL 303.48, NPE 163.94`; identical call | No | No | **PINNED (TPI-RM-2027 Sec 1.2 & Board Minutes Sec 4):** Explicit dedup on primary keys and crosswalk mapping via `network_code_crosswalk.csv`. |
| 4 | **Use `DRAFT_2026` cadences** instead of `APPROVED_2027` | Version choice point | `WLG R2 141.54` (`L 336.33`), `NPE R2 59.39` (`L 329.36`) -> Top 2 `{AKL, HLZ}`, RU `NONE` | Yes | **Yes** | **PINNED (TPI-RM-2027 Sec 1.2 & Board Minutes Sec 3):** Explicitly mandates `APPROVED_2027` and excludes superseded `DRAFT_2026`. |
| 5 | **Step 1: Pooled MLE / Direct Raw / Arm-FE** | Box wrong approach #1 | Pooled: `AKL 196.66, CHC 127.31` -> Top 3 `{WLG, HLZ, CHC}`, RU `AKL`; Arm-FE: `AKL 32.32` | Yes | **Yes** | **PINNED (TPI-RM-2027 Sec 3.1 & 4.1 + Data):** Randomized form shifts `>100k` share `0% -> 67.2%` (`AKL`); 2026 Arm-H RMSE `28.25-30.63 pp` vs `1.53 pp`. |
| 6 | **Step 1: Dollar-space additive anchoring** `Y_obs = (1-g)*Y + g*A` | Strongest rival (model family) | `AKL 165.60, WLG 71.87, HLZ 72.90, NPE 101.88` -> Top 2 `{WLG, HLZ}`, RU `NONE` | Yes | **Yes** | **PINNED (Data + TPI-RM-2027 Sec 4.1):** Refuted by data likelihood (`deltaNLL = +3,351` worse across 7 nets) AND 2026 Arm-H RMSE (`15.72 pp` vs `1.53 pp`). |
| 7 | **Step 1: Mean-only anchoring (no SD decompression)** | Box wrong approach #2 | `AKL 122.14, NPE 74.45` -> Top 2 `{WLG, HLZ}`, RU `NONE` | Yes | **Yes** | **PINNED (Standard practice + Data fixed-point identity; FIX_NOW on box wording):** Violates Herriges-Shogren individual anchoring coherence (`C_obs=(1-g)C+g*log(A) => sigma_a=(1-g)sigma`) AND directly contradicts observed `A=100` interpolation (`Probit@100 = 301.58` between `A=52` [2.5%] and `A=155` [67.2%]). *Note: author's claimed `10.50 pp` Arm-H RMSE is invalid and must be replaced via FIX_NOW.* |
| 8 | **Step 1: Pooled national `gamma` (0.4308)** | Notes wrong approach | `AKL 229.69, CHC 42.80, NPE 232.13` -> `NPE 438.54 > HLZ 482.85` (flips AKL/NPE) | Yes | **Yes** | **PINNED (TPI-RM-2027 Sec 3.1 + Data):** Per-network `gamma_g` varies massively (`0.328` to `0.598`); Sec 3.1 specifies "each network's underlying repair-severity distribution". |
| 9 | **Step 1: Model-free Binary Probit@100 / Heavy-tail Student-t(5) / Log-Weibull** | Strongest nonparametric & parametric rivals | Probit@100: `301.58, 120.99, 17.16, 123.16, 116.46, 117.37, 165.15` (all 7 in band); t(5): `287.64..148.42`; Weibull: `348.30..189.66` (NLL `+1,731` worse, Arm-H `4.64 pp`); ALL give `{AKL, WLG, HLZ}` + RU `NPE` | Probit@100: No; t(5)/Weibull: minor | **No** | Valid nonparametric fixed-point (`Probit@100`) lands inside all 7 bands! Weibull refuted by NLL & Arm-H (`4.64 vs 1.53 pp`) and still preserves call. |
| 10 | **Step 1: 12 Valid anchoring variants** (LogNormal, t12, t20, Log-Logistic, Chi2, WLS, 2-step, Outer, 5-br, 24-25, 25-26) + Asset-class stratified | Box valid routes 1-2 + choice point | All 7 networks inside Step 1 bands; Asset-class stratified within `0.14` of primary; identical call | No | **No** | Admitted by bands (`0` call flips). |
| 11 | **Step 2: Raw peer dev / TWFE / Per-rig REML / Unshrunk per-cycle OLS** | Box wrong approaches #1-#2 | Raw: `WLG 122.03, TRG 243.91` -> `{AKL, TRG, HLZ}`; Unshrunk: `TRG 250.41-254.00` -> `{AKL, WLG, TRG}` | Yes | **Yes** | **PINNED (TPI-RM-2027 Sec 3.2 & 4.1 + Data):** Sec 3.2 pins cumulative drift across `cadence_operating_days_2027`; 2026 reset-day jump RMSE `1.18-3.04 mV` vs `0.648 mV`. |
| 12 | **Step 2: Brownian Random Walk** (`Var(D(tau)) = sig_rw^2 * tau`) | Strongest stochastic-process rival | `AKL 120.72, WLG 342.12, HLZ 194.07, NPE 93.35, TRG 4.95` -> Top 3 `{AKL, HLZ, WLG}`, RU `NPE` | Yes | **No** (Top 3 set & RU hold) | **PINNED (Data variance-growth diagnostic):** In WLG-02, `(Var(r_t-r_0) - Var1)/tau` rises 15x from `0.044` (`tau=5`) to `0.662` (`tau=70`), while `sqrt(Var-Var1)/tau` is constant at `0.092-0.094`, proving linear-slope drift rather than Brownian walk. |
| 13 | **Step 2: Cycle boundary & integration forks** (include initial partial cycles, complete cycles only, discrete day sum `0..C-1`, zero-mean drift, air/shift covariate-adjusted, calendar-day scaled) | Choice points (censoring, unit, rounding, covariates) | All 6 forks yield `WLG 298.0-301.98`, `TRG 54.46-57.49`, `NPE 118.57-121.15`; ALL 7 networks strictly inside Step 2 bands; identical call | No | **No** | Admitted by bands (`0` call flips). |
| 14 | **Step 2: Support-capped `TRG=50, NPE=60`** (refusing to extrapolate past own-net max historical cycle) | Choice point (discovered from Step 2.4 error) | `TRG R2` drops, `NPE L = 343.38 > 340.0` -> Top 3 `{AKL, WLG, HLZ}`, RU `NPE` | Yes (NPE/TRG) | **No** | **PINNED (TPI-RM-2027 Sec 3.2):** Explicitly requires evaluating across `cadence_operating_days_2027` from `APPROVED_2027`, and call still holds even if capped. |
| 15 | **Step 2: 12 Valid variance-component variants** (DL EB, REML, PM EB, Unweighted EB, MoM, 5-day jump, min 12/18, 25-26) | Box valid routes 3-4 | All 7 networks inside Step 2 bands (note: 2024-25 subsample alone puts AKL/CHC/TRG slightly outside bands but preserves call); identical call | No (all 12 in band) | **No** | Admitted by bands (`0` call flips). |
| 16 | **Step 3: Complete-case / MAR AIPW(X) / MAR AIPW(X,Z)** | Box wrong approach #1 | AIPW(X,Z): `HLZ 156.05, DUD 387.68` -> Top 3 `{AKL, DUD, WLG}`, RU `NPE` | Yes | **Yes** | **PINNED (TPI-RM-2027 Sec 3.3 & 4.1 + Data):** Monotonic opposite-signed tier slopes (`HLZ 149.6->281.9`, `DUD 612.6->261.1`); 2026 T4-T1 shift RMSE `16.58 pp` vs `2.47 pp`. |
| 17 | **Step 3: Pooled national shared-rho BVP** | Box wrong approach #2 | `rho = +0.0849`; `HLZ 175.26, DUD 320.07` -> Top 3 `{AKL, WLG, NPE}`, RU `DUD` | Yes | **Yes** | **PINNED (Data + TPI-RM-2027 Sec 4.1):** Opposite-signed network `rho_g` (`HLZ -0.722` vs `DUD +0.679`); 2026 T4-T1 shift RMSE `13.97 pp` vs `2.47 pp`. |
| 18 | **Step 3: Frank Copula MNAR** (strongest non-Gaussian copula rival) + **Module-family BVP** + **Empirical z-score X** | Strongest rivals / standardization choice point | Frank: `AKL 165.44, WLG 181.41, CHC 300.42, HLZ 342.49, TRG 241.21, DUD 215.41, NPE 190.47` (ALL 7 INSIDE BANDS!); ModFam within `0.10`; EmpZ exact to 4dp; identical call | No | **No** | Admitted by bands (`0` call flips). |
| 19 | **Step 3: Homoskedastic 2-step Probit Heckit / Heckit LPM OLS / Nonparametric linear extrapolation** | Standard econometric rivals | Homo-Heckit `DUD 189.71`; LPM `HLZ 325.76, DUD 176.11`; Extrap `HLZ 331.29, DUD 125.64`; ALL THREE keep Top 3 `{AKL, WLG, HLZ}` & RU `NPE` (gap >= `+53.0k`) | Yes (DUD/HLZ) | **No** | Known inconsistent approximations for binary outcome under strong `|rho| ~ 0.7` (violate heteroskedastic variance `1 - rho^2*delta` or `[0,1]` bounds/nonlinearity); still preserve exact call. |
| 20 | **Time window: 2026-only across all 3 streams** + **Unrounded vs 2dp rounded Combine** | Window & rounding choice points | 2026-only: `WLG 450.7, AKL 448.1, HLZ 428.6, NPE 375.7, TRG 312.7` -> Top 3 set `{AKL, WLG, HLZ}`, RU `NPE`; rounded Combine: `CHC 298.20 vs 298.21` | Minor on 2026-only | **No** (Top 3 set & RU hold) | **PINNED (TPI-RM-2027 Sec 3.1, 4.1 & 1.3/3.4):** Sec 3.1/4.1 mandate 2024 to 2026 archives; Sec 1.3/3.4 mandate unrounded evaluation; even 2026-only preserves Top-3 set and RU. |

### B.3 Margin, Cartesian Robustness, Prompt-Instruction Replay, Reproducibility, Anomalies & Gates A-E

- **Cartesian robustness & margin (Part B.7):** Across all **1,728** Cartesian crosses (`12 x 12 x 12`, including Frank Copula MNAR), there are **0 / 1,728 flips** of the Top-3 Priority Intervention set `{AKL-01, WLG-02, HLZ-04}`, `#4` Next-in-Line Runner-Up `NPE-07`, or Routine Monitoring set `{TRG-05, DUD-06, CHC-03}`:
  - Worst Rank-3 to Rank-4 gap: **NZD 49.91k** (golden `61.68k`; author 12x12x12 `51.11k`).
  - Worst Rank-4 to Rank-5 gap: **NZD 49.72k** (golden `61.02k`; author `48.36k`).
  - Minimum `NPE-07` margin above `340.0k`: **+NZD 14.78k** (golden `+32.59k`).
  - Maximum Routine Monitoring network relative to `340.0k`: **-NZD 20.30k** (never nears `340.0k`).
  - **Margin note:** `NPE-07`'s gap to the 340 screen (`32.59k`) is `1.83x` its max Cartesian deviation (`17.81k`, slightly under `2x`  -  noted as clean, non-crossing, never closer than `+14.78k`). Also, internal `#1/#2` rank between `AKL-01 (459.49)` and `WLG-02 (448.36)` can swap across extreme multi-step crosses (508/1,728), so the committed call is the Top-3 Priority Intervention set `{AKL-01, WLG-02, HLZ-04}` plus `#4` runner-up `NPE-07` (as stated in Prompt & Section 1.3).
- **Prompt-instruction replay (Part B.6):** Every sentence of `prompt.txt` is obeyed literally by the author's solution (per-100-active-rigs NZD 340k screen, Top 3 + runner-up, closed 31 December 2026 archives, 2027 component rates per 1,000 exposures under `TPI-RM-2027`, CSV + Excel + slide deck deliverables, record-level traceability). Zero prompt-to-solution departures.
- **Reproducibility / seeds (Part B.9):** All primary and rival estimators use deterministic BFGS (analytic gradients), closed-form OLS/DL-EB, and deterministic Gauss-Legendre quadrature. Verified 4-decimal-place invariance across quadrature orders (`12, 16, 32`) and diverse starting vectors (`alt0`, `alt1`). No random seed required.
- **Data anomalies (Part B.10):** Exact duplicates (`347 / 1,084 / 518`), Q1 2024 legacy depot codes (`3,408 / 18,788 / 6,806`), South Island `DD/MM/YYYY` dispatch dates (`12,000`), and superseded `DRAFT_2026` worksheet all have explicit policies in `TPI-RM-2027` Section 1.2 and `board_reliability_review_minutes_dec2026.docx` Sections 3-4. Zero unmapped codes, zero missing keys, zero post-2026 dates.
- **Giveaways & Hygiene (Part B.11):** Zero giveaways, zero method/estimator terms in inputs or prompt, zero em/en dashes across all input documents, prompt, and answer blocks.
- **Gates A-E summary:**
  - **Gate A (Correctness):** PASS on main call, all 21 component rates, all 7 composite losses, all 21 bands, and all 6 valid-route boxes; **3 `FIX_NOW` defects** in Step-by-Step prose / Supp Q4 / Alternatives Box #2 (detailed below).
  - **Gate B (Every decisive fact in files & action vocabulary):** PASS. Every entity, weight, cadence, threshold, and triage designation appears verbatim in `TPI-RM-2027`, Board Minutes, and `network_calibration_plan_2027.xlsx`.
  - **Gate C (Uniquely forced, margin robustness):** PASS. `0/1,728` call flips across valid methods; every call-flipping rival is pinned.
  - **Gate D (Analytical difficulty, not semantics):** PASS. No semantic lottery or planted objective conflict.
  - **Gate E (Unambiguous prompt on decision, not method):** PASS. Prompt pins the decision, unit basis, standard, and deliverables without leaking methods.

---

## Fix (Exact `FIX_NOW` Edits)

- **prompt:** `none`
- **input_files:** `none`
- **solution (`submission.md` answer blocks only):**
  1. **Step-by-Step, Independent step 2, bullet 4:** Replace `"(every approved 2027 cadence sits strictly inside its network's historical reset-cycle support: e.g., WLG-02 88 days inside [18, 96])"` with accurate support bounds: five of seven networks sit strictly inside their own network's historical reset-cycle support (`AKL-01` 62 in `[23, 96]`, `WLG-02` 88 in `[18, 96]`, `CHC-03` 72 in `[26, 102]`, `HLZ-04` 72 in `[23, 101]`, `DUD-06` 66 in `[22, 97]`), while `TRG-05` (64 vs `[18, 50]`) and `NPE-07` (72 vs `[18, 60]`) extend modestly past their own historical reset cadence within the fleet-wide support `[18, 102]` (and capping them at 50 and 60 still leaves `NPE-07` at NZD 343.38k above 340.0k with zero call change).
  2. **Alternatives Box (Tempting wrong approach #2), Supp Q4a / Q4d, and Step 1 bullet 2:** Remove the mathematically invalid claim that omitting Step 1 variance decompression ("mean-only anchoring") fails held-out 2026 Arm-H validation at `10.50 vs 1.53 pp` (a consistent location-only model predicts Arm H identically at `1.53 pp`; `10.25 pp` only occurs if one double-compresses `sigma_arm` in prediction). Pin it instead on: (a) Herriges-Shogren individual anchoring coherence (`C_obs = (1 - gamma)*C + gamma*log(A)` mathematically requires `sigma_a = (1 - gamma)*sigma`), and (b) the nonparametric fixed-point identity `P(Y_obs > 100 | A = 100) = P(Y_true > 100)` inside the observed anchor range `[52, 155]` (`Probit@100` gives `AKL-01 = 301.58`, refuting mean-only `122.14`). In Supp Q4a/Q4d, replace the `10.50 pp` Step 1 partial-repair benchmark with an unambiguous 2026 Arm-H failure (e.g., pooled national `gamma` or dollar-space additive anchoring at `15.72 pp`) or explicitly label the double-compressed forward check at its exact recomputed value (`10.25 pp`), updating `122.00` -> `122.14` and Supp Q4d's one-fact composite ratio accordingly.
  3. **Step-by-Step / Supp Q4 / Combine minor reproducibility tightening:**
     - **Step 2 bullet 3:** Explicitly add the cycle-truncation rule required to reproduce `733 / 1190 / 938` cycles: exclude each rig's initial left-truncated pre-first-reset segment and retain final right-censored open cycles of length `>= 15` operating days.
     - **Step 2 bullet 2:** Clarify that unshrunk per-cycle OLS `TRG-05 254.00, NPE-07 195.74` uses `min_len = 12` (or update to `250.41, 192.85` at `min_len = 15` to match primary segmentation).
     - **Step 1 bullet 3 & Combine & Supp Q4d:** Either state the exact unweighted `mu_bar`-inversion formula used for `gamma = 0.66` (`NPE-07 384.18`, total `590.59`, composite `8.92x`) or align with fixed-`gamma = 0.66` MLE (`NPE-07 411.57`, total `617.98`, composite `9.96x`).
     - **Supp Q4a / Q4b & Step 1.2 / 2.2:** Reconcile or specify exact definitions for the minor shortcut 2026 RMSE diffs (`Arm-FE` `31.28` vs `30.63 pp`; Step 2 `Raw` `1.708` vs `1.723 mV`, `TWFE` `3.120` vs `3.042 mV`, `Per-rig REML` `1.898` vs `1.636 mV` & `WLG-02 45.76` vs `45.14`, `Unshrunk` `1.182` vs `1.186/1.189 mV`).
     - **Combine & Alternatives Box:** Clarify the definition of `"tightest network margin-to-maximum-Cartesian-deviation ratio is 3.06 times (AKL-01)"` (against screen/rank boundaries across 1,728 crosses, `NPE-07` is `32.59 / 17.81 = 1.83x` and `AKL-01` is `86.90 / 25.16 = 3.45x`), and write `"Top-3 Priority Intervention set {AKL-01, WLG-02, HLZ-04} and runner-up NPE-07"` rather than `"exact Top-3"` to avoid implying strict `#1/#2` rank invariance across extreme multi-step variant crosses.
