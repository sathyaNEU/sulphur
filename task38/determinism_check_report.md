# Determinism Check Report: task38

In-house replay of the platform's Holistic Audit v6 in `determinism` mode (Step 0, Part A, Part B, plus house Gates A to E), 2026-12-10; `prompt.txt` `bbd8020d3502266102f2fa943a463108`, `target.zip` `a18cf24542b2268cedf7d6564ce2dfc8`, `submission.md` `44353e5ee9384413b69b4c92db5e286e`; workspace `/tmp/holistic-task38-determinism-fhyju3xu` (17 input files, audit text `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`).

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block edits only in `submission.md`: widen the 7 Channel 2 admissible bands to admit standard competing-risk rivals that keep the exact Top-3 call, and fix four minor wording/formula items in Combine, Step 3, and Alternatives; zero edits to `prompt.txt` or `target.zip`)
- **correctness**: `correct` on all 21 headline hub channel rates, all 7 combined totals, the Top-3 call, all conformed archive counts, all fitted parameters, F1/F2/F3, and every shortcut total; minor answer-block discrepancies documented under `mismatches`
- **figures_checked**: 68 deciding and claimed figures independently derived from the 17 shipped input files before comparison (21 hub channel rates, 7 combined totals, Top-3 slate, #3-#4 margin, 10 archive counts and native diagnostics, 12 fitted parameters, 6 Alternatives valid routes, 2 Tempting Wrong Approaches, 3 drop-one-step totals, 64-variant and 360-variant grids, and 3-seed stability checks)
- **mismatches**: 5 minor answer-block issues (none alter any of the 21 headline rates or the Top-3 call):
  1. **Channel 2 admissible bands too narrow for standard competing-risk rivals**: exact continuous-time Aalen-Johansen (`aj_exact`), daily Aalen-Johansen (`aj_daily`), unconditional 8-bin quantile piecewise-exponential (`pe8_uncond`), Gamma cause-specific MLE, Log-logistic cause-specific MLE, and integer business-day Weibull (`weib_intb`) all hold the exact Top-3 call (`ODE-FYN, AAR-OST, ESB-VST`, margins `7.09 to 9.88 bps`), yet land outside current Channel 2 bands on 1 to 5 hubs.
  2. **Combine #3 "maximum 64-variant spread (3.15 bps)"**: `3.15 bps` is the maximum absolute deviation from golden (`ROS-SJL` max `49.65` minus golden `46.50 = 3.15 bps`), not the full min-to-max hub spread across the 64 variants (`4.26 bps` on `AAR-OST`, `53.46 to 57.71 bps`, ratio `8.66 / 4.26 = 2.03x`).
  3. **Combine #3 undefined composite native falsification RMSE (`2.46 / 19.10 / 37.36 / 24.92 / 48.68`)**: while these five numbers obey the exact quadrature identity `sqrt(19.10^2 + 37.36^2 + 24.92^2 - 2*2.46^2) = 48.68`, no formula, unit, or weighting for aggregating F1, F2, and F3 is stated in the written blocks; an unweighted 21-point (7 hubs x 3 checks) percentage-point RMSE gives `5.73` (golden) vs `22.24` (Drop 1), `37.10` (Drop 2), `11.67` (Drop 3), and `44.06` (all three shortcuts).
  4. **Alternatives box #3 and #5 unstated sub-rules and Step 3 phrasing**: daily Nelson-Aalen (`AAR-OST 31.28, CPH-MTR 17.01, ODE-FYN 11.86`) reproduces only when truncating at `Y >= 5` and normalizing via `F_F / (F_F + F_C)`; 7-day-grid MMPP gives `ODE-FYN 31.34` (midpoint-binned 7-day intervals) or `31.46` (rounded with 1-day floor) vs claimed `31.39`; Step 3 contains internal phrasing `"seed 3801 verified across multiple worlds"` despite deterministic optimization.
  5. **Combine #3 shard `b5` shift precision**: omitting `clearing_drop_b5_20261218.csv` changes `ESB-VST` Ch1 from `34.7427` to `34.7280 bps`, a shift of `-0.0147 bps` (`0.01 bps` at 2-decimal display `34.74` vs `34.73`, but `0.015 bps` unrounded).
- **decision_reproduces**: `yes` (`ODE-FYN`, `AAR-OST`, `ESB-VST` scheduled for `MANDATORY_ONSITE_EXAM`; `ROS-SJL`, `KOL-SYD`, `CPH-MTR`, `AAL-NRD` left on `ROUTINE_MONITORING`)
- **determinism**: `pinned` for the Top-3 examination call (0/360 flips across all defensible combinations, minimum #3-#4 margin `3.87 bps`) and for all Channel 1 and Channel 3 supplementary rates; Channel 2 supplementary bands require answer-block widening (`FIX_NOW`) so every standard competing-risk rival lands inside band
- **unpinned_forks**: none affecting the Top-3 call; 6 defensible Channel 2 rivals exit current supplementary hub bands without changing the call (detailed in Part B below and settled by band expansion in `submission.md`)
- **giveaways**: `none` (0 method-name leaks across all 17 inputs for `MMPP`, `Weibull`, `Chapman`, `Nelson-Aalen`, `Lincoln-Petersen`, `capture-recapture`, `sleeper`, `noisy mule`; golden rates appear nowhere in PDF, XLSX, or `.py`; all distinctive recommendation terms appear verbatim in `KPR_AML_2027_supervisory_standard.pdf` and shipped CSVs)

---

## Step 0: Pre-flight

1. **Answer present**: Pass. Final recommendation, Answers to the supplementary questions (all 21 hub channel rates with bands), Step-by-step solution (labelled Independent step 1, Independent step 2, Independent step 3, Combine), and Alternatives box (6 valid routes and 2 tempting wrong approaches) all carry computed figures.
2. **Inputs belong to this task**: Pass. All 17 files under `inputs/` match Kattegat PayRail A/S, Finanstilsynet, standard `KPR-AML-2027`, the 7 Danish regional clearing hubs (`AAL-NRD`, `AAR-OST`, `CPH-MTR`, `ESB-VST`, `KOL-SYD`, `ODE-FYN`, `ROS-SJL`), legacy pre-2025 hub codes (`DK-NJL-01` through `DK-SJL-07`), the 2023-2026 archives through 31 December 2026, and the 2027 approved plan.

---

## Part A: Solution Correctness (Independent Derivation vs Author Answer)

All figures below were derived from scratch in isolated `python3 -I` scripts under `work/` using only the 17 shipped files before comparison against `submission.md`.

### 1. Archive Conformance and Counts

| Check | Derived Value | Author Claim | Match |
|---|---|---|---|
| `tm_structuring_alerts_2024_2026.csv` unique `episode_ref` confirmed + `b5` (+17 confirmed) | `16,228` (`16,211` + `17`) | `16,228` (+17 from `b5`) | Exact |
| `fiu_correspondent_inquiries_2024_2026.csv` unique `episode_ref` confirmed | `12,879` | `12,879` | Exact |
| Confirmed TM+FIU overlapping `episode_ref` (0 hub/date/disp/DKK conflicts) | `8,436` | `8,436` | Exact |
| 2024-2026 calendar days (`STATUTORY_CLOSE_FREEZE` vs normal) | `1,096` (`180` freeze, `916` normal) | `1,096` (`180` freeze, `916` normal) | Exact |
| 2027 `APPROVED_2027` schedule (`ops_schedule_2027`) | `90` freeze (6 x 15d), `275` normal | `90` freeze, `275` normal | Exact |
| Channel 1 system regime MLE `pA`, `pB` (normal / freeze) | `0.7153`, `0.5556` / `0.1447`, `0.1409` | `0.7153`, `0.5556` / `0.1447`, `0.1409` | Exact |
| ESB-VST daily TM alerts (normal vs freeze) and F1 overlap `m11/nA` | `2.1943` vs `2.4833`; `0.5198` pooled vs `0.1409` freeze | `2.194` vs `2.483`; `0.5198` vs `0.1409` | Exact |
| `app_dispute_cases_2023_2026.csv` unique `case_id` (matured through 2026-07-08, max 75.87 bdays) | `38,400` | `38,400` | Exact |
| Pilot clawback share (`AAR-OST`, `CPH-MTR`) and `AAR-OST` mean DKK balance | `65.20%`, `77.96%`; `0.1254` vs `0.1242` DKK M | `65.2%`, `78.0%`; `0.1254` vs `0.1242` DKK M | Exact |
| F2 late (>35d) minus early (<=15d) fraud share contrast (`AAR-OST` minus `CPH-MTR`) | `+1.4940` (`+0.6861` minus `-0.8079`) | `+1.4940` | Exact |
| Weibull cause-specific MLE (`AAR-OST` / `CPH-MTR`) | `2.641, 42.28, 0.827, 56.93` / `0.784, 92.86, 2.945, 32.53` | `2.641, 42.28, 0.827, 56.93` / `0.784, 92.86, 2.945, 32.53` | Exact |
| `pkyc_monitored_wallet_roster_2024_2026.csv` `ACTIVE_2024_2026` wallets; unique reviews | `31,500`; `181,612` (`0` reviews on `CLOSED_PRE_2024`) | `31,500`; `181,612` | Exact |
| F3 truncation-free 90-day next-review contrast (`KOL-SYD` minus `ODE-FYN`, `90/365` yr) | `+0.4962` (`+0.4968` on exact 90.00 calendar days) | `+0.4962` | Exact |
| MMPP MLE (`ODE-FYN` / `KOL-SYD`, 3.0-yr scale) | `1.214, 3.061, 2.950, 0.656 (pi1=0.2840)` / `nu0=1.163, nu1=4.809 (pi1=0.1004)` | Identical to 3-4 decimals | Exact |

### 2. Headline Hub Channel Rates and Combined Totals (All 7 Hubs)

| Hub | Ch1 Derived (bps) | Ch1 Author | Ch2 Derived (bps) | Ch2 Author | Ch3 Derived (bps) | Ch3 Author | Total Derived | Total Author | Rank / Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ODE-FYN | 14.1701 | 14.17 | 11.6769 | 11.68 | 31.4930 | 31.49 | 57.3400 | 57.34 | #1 MANDATORY_ONSITE_EXAM |
| AAR-OST | 15.1954 | 15.20 | 30.3368 | 30.34 | 10.6189 | 10.62 | 56.1512 | 56.15 | #2 MANDATORY_ONSITE_EXAM |
| ESB-VST | 34.7427 | 34.74 | 7.7971 | 7.80 | 12.6218 | 12.62 | 55.1616 | 55.16 | #3 MANDATORY_ONSITE_EXAM |
| ROS-SJL | 22.9583 | 22.96 | 13.7901 | 13.79 | 9.7528 | 9.75 | 46.5012 | 46.50 | #4 ROUTINE_MONITORING |
| KOL-SYD | 15.2206 | 15.22 | 14.5342 | 14.53 | 11.3599 | 11.36 | 41.1147 | 41.11 | #5 ROUTINE_MONITORING |
| CPH-MTR | 12.6055 | 12.61 | 15.7375 | 15.74 | 10.9370 | 10.94 | 39.2800 | 39.28 | #6 ROUTINE_MONITORING |
| AAL-NRD | 12.3429 | 12.34 | 8.6064 | 8.61 | 7.6447 | 7.64 | 28.5941 | 28.59 | #7 ROUTINE_MONITORING |

All 21 channel rates and all 7 unrounded combined totals agree across Final Recommendation, Supplementary Questions, and Step-by-Step to `0.00 bps`. Boundary margin `#3 ESB-VST (55.1616) - #4 ROS-SJL (46.5012) = 8.6604 bps` (author: `8.66 bps`).

### 3. Verification of Alternatives Box, Step-by-Step Shortcuts, and Combine Claims

| Claim in Written Answer | Independently Derived Value | Status |
|---|---|---|
| Valid Route #1: Hub-by-regime Chapman Ch1 (`ESB 35.21, AAR 14.20, ODE 13.05`) | `ESB 35.21, AAR 14.20, ODE 13.05`; Top-3 `{ODE, ESB, AAR}` | Exact match; inside bands |
| Valid Route #2: 2025-2026 sys-regime MLE Ch1 (`ESB 34.40, AAR 15.60, ODE 14.44`) | `ESB 34.40, AAR 15.60, ODE 14.44` (full-archive mean DKK; 25-26 mean gives `34.55, 15.56, 14.42`) | Exact match; inside bands |
| Valid Route #3: Daily Nelson-Aalen Ch2 (`AAR 31.28, CPH 17.01, ODE 11.86`) | `AAR 31.28, CPH 17.01, ODE 11.86` ONLY with `minY = 5` and `F_F / (F_F + F_C)`; exact untruncated AJ gives `29.44, 15.41, 12.04` | Reproduces with unstated `minY=5` rule (FIX_NOW) |
| Valid Route #4: 8-bin quantile PE Ch2 (`AAR 28.82, CPH 17.63, ODE 11.23`) and DKK-weighted (`AAR 30.82`) | `AAR 28.82, CPH 17.63, ODE 11.23` (conditioned on 120d resolution; unconditional gives `28.70, 17.62, 11.21`); DKK-weighted gives `30.82` | Exact match for cond PE and DKK-w; uncond PE exits 4 bands (FIX_NOW) |
| Valid Route #5: Conditional MMPP Ch3 (`ODE 31.50, KOL 11.33, ESB 12.68`) and 7-day grid (`ODE 31.39`) | Cond MMPP `31.50, 11.33, 12.68` (exact); 7-day midpoint-binned MMPP `31.34`, 1-day-floored round `31.46` (0.05-0.07 bps from `31.39`) | Cond exact; 7d minor discretization note |
| Valid Route #6: 2025-2026 MMPP Ch3 (`ODE 31.60, KOL 11.51, ESB 12.82`) and 64-variant min margin (`3.92 bps`) | `ODE 31.59, KOL 11.51, ESB 12.83`; 64-variant min `#3-#4` margin `3.92 bps` at `(hub_lp, pe8_cond, mmpp_cond)` (0/64 flips) | Exact match on min margin; 0.01 bps rounding on 25-26 Ch3 |
| Step 1 hurried: pooled Chapman (`ESB 20.26`), raw union (`ESB 16.27`), drop Step 1 (`ESB 40.68`, Top-3 `ODE, AAR, ROS`) | `20.26`, `16.27`, `40.68`, Top-3 `ODE-FYN, AAR-OST, ROS-SJL` | Exact match |
| Step 2 hurried: clawback deletion (`AAR 15.22, CPH 33.04`), raw (`AAR 5.30`), drop Step 2 (`AAR 41.04, CPH 56.58`, Top-3 `CPH, ROS, ODE`) | `15.22, 33.04`, `5.30`, `41.04, 56.58`, Top-3 `CPH-MTR, ROS-SJL, ODE-FYN` | Exact match |
| Step 3 hurried: non-inf CTMC (`ODE 10.44, KOL 27.98`), midpoint LOCF (`ODE 11.75, KOL 26.43`), raw (`ODE 8.97, KOL 35.78`), drop Step 3 (`ODE 36.29, KOL 57.74`, Top-3 `KOL, ROS, AAR`) | `10.44, 27.98` (cond CTMC), `11.75, 26.43` (inner midpoint LOCF), `8.97, 35.78`, `36.29, 57.74`, Top-3 `KOL-SYD, ROS-SJL, AAR-OST` | Exact match |
| Tempting Wrong Approach #1 (`CPH 62.51, KOL 58.70, ROS 58.13; ODE 29.86, AAR 32.64, ESB 32.24`) | `CPH 62.51, KOL 58.70, ROS 58.13; AAR 32.64, ESB 32.24, ODE 29.86` (pooled Chapman + clawback deletion + midpoint LOCF) | Exact 6/6 match |
| Tempting Wrong Approach #2 (`KOL 52.88, ROS 41.16, CPH 39.07; ESB 24.44, ODE 21.63, AAR 19.92`) | `KOL 52.88, ROS 41.16, CPH 39.07; ESB 24.44, ODE 21.63, AAR 19.92` | Exact 6/6 match |
| Combine #3: "maximum 64-variant spread (3.15 bps)" (`2.75x`) | Max deviation from golden = `3.15 bps` (`ROS-SJL` `49.65 - 46.50`); full min-to-max hub spread = `4.26 bps` (`AAR-OST` `53.46 to 57.71`, `2.03x`) | Wording mismatch (FIX_NOW) |
| Combine #3: "Composite native falsification RMSE 2.46 vs 19.10 / 37.36 / 24.92 / 48.68" | Quadrature identity holds (`sqrt(19.10^2+37.36^2+24.92^2-2*2.46^2)=48.68`), but aggregation formula unstated; unweighted 21-point pp RMSE is `5.73 vs 22.24 / 37.10 / 11.67 / 44.06` | Unstated formula (FIX_NOW) |
| Combine #3: "Omitting `b5` changes every hub by at most 0.01 bps" | Max unrounded shift is `-0.0147 bps` on `ESB-VST` (`34.7427 -> 34.7280`; `0.01 bps` at 2 decimals) | Minor wording precision (FIX_NOW) |

---

## Part B: Determinism Audit

### 1. Committed Answer and Deciding Steps

- **Committed call**: Schedule `ODE-FYN` (57.34 bps), `AAR-OST` (56.15 bps), and `ESB-VST` (55.16 bps) for Finanstilsynet's three mandatory 2027 onsite AML and payment-fraud examinations under `KPR-AML-2027`, leaving `ROS-SJL` (46.50), `KOL-SYD` (41.11), `CPH-MTR` (39.28), and `AAL-NRD` (28.59) on routine monitoring.
- **Three independent deciding steps**:
  - Step 1 (Channel 1): Regime-stratified dual-channel capture-recapture across `STATUTORY_CLOSE_FREEZE` vs normal days projected onto 2027's 90-day bi-monthly freeze schedule (decides `ESB-VST` vs `ROS-SJL`).
  - Step 2 (Channel 2): Post-sunset competing-risks hazard modeling treating `PILOT_BILATERAL_CLAWBACK` as right-censoring over the 120-business-day horizon (decides `AAR-OST` vs `CPH-MTR`).
  - Step 3 (Channel 3): Informative-sampling continuous-time 2-state MMPP modeling state-dependent review arrivals (decides `ODE-FYN` vs `KOL-SYD`).

### 2. Full Fork List (34 Rows Run in Code)

| # | Fork / Convention Varied | Source | Top-3 Call | Flip? | #3-#4 Margin (bps) | Graded Figures Out of Author Band | Pin / Ruling |
|---|---|---|---|---|---:|---|---|
| 00 | Golden baseline (sys-regime MLE + Weibull + MMPP) | Golden | ODE, AAR, ESB | No | 8.66 | 0 | Baseline |
| 01 | `DRAFT_2026` plan volumes/counts + 60d quarterly freeze | Choice point | ODE, AAR, ESB | No | 2.96 | 11 (e.g., ESB Ch1 28.94) | **Stated**: `KPR-AML-2027` Sec 2.2 ("marked APPROVED_2027... DRAFT_2026 rows are superseded") |
| 02 | Unmapped legacy pre-2025 hub codes (drops pre-2025 rows) | Choice point | ODE, AAR, ESB | No | 7.99 | 1 (CPH Ch2 14.40) | **Stated**: `KPR-AML-2027` Sec 1.4 ("corresponding one-to-one... in the hub code crosswalk") |
| 03 | No deduplication on primary keys (Ch1+Ch2 raw rows) | Choice point | ODE, AAR, ESB | No | 8.92 | 2 (AAL Ch1 12.72, AAR Ch1 15.69) | **Stated**: `KPR-AML-2027` Sec 1.5 ("enters the supervisory record once") |
| 04 | Omit optimization-day ETL shard `clearing_drop_b5_20261218.csv` | Choice point / notes | ODE, AAR, ESB | No | 8.65 | 0 (max shift -0.0147 bps) | Non-material; `s3_landing_audit_log_2026q4.csv` + `clearing_etl_ingest_pipeline.py` document 5-min dwell skip |
| 05 | Include out-of-scope drops `b7` (nostro) + `b8` (custody) | Choice point | ODE, AAR, ESB | No | 7.78 | 4 (AAL 14.61, AAR 15.84, KOL 15.93, ROS 25.98) | **Stated**: `KPR-AML-2027` Sec 1.3 (excludes `INTERNAL_TREASURY_NOSTRO`, `LEGACY_CUSTODY_SANDBOX`, card fees, ATM) |
| 06 | Ch1 all alerts (include `CLEARED_BENIGN_COMMERCIAL`) | Choice point | ESB, ROS, ODE | **YES** | 12.97 | 7 (all Ch1 70-124 bps) | **Stated**: `KPR-AML-2027` Sec 3.1 ("excluding cleared benign commercial alerts", `CONFIRMED_AML_STRUCTURING`) |
| 07 | Ch1 hub-by-regime Chapman | Box valid #1 | ODE, ESB, AAR | No | 7.14 | 0 | Valid route; all 7 Ch1 hubs inside band |
| 08 | Ch1 hub-by-regime Lincoln-Petersen | Choice point | ODE, ESB, AAR | No | 6.86 | 0 | Valid route; all 7 Ch1 hubs inside band |
| 09 | Ch1 2025-2026 system-regime MLE (full mean chain DKK) | Box valid #2 | ODE, AAR, ESB | No | 7.78 | 0 | Valid route; all 7 Ch1 hubs inside band |
| 10 | Ch1 2025-2026 system-regime MLE (2025-2026 mean DKK) | Choice point | ODE, AAR, ESB | No | 7.95 | 0 | Valid route; all 7 Ch1 hubs inside band |
| 11 | Ch1 regime-specific mean confirmed chain DKK | Choice point | ODE, AAR, ESB | No | 8.99 | 0 | Valid route; all 7 Ch1 hubs inside band |
| 12 | Ch1 Empirical-Bayes shrinkage capture-recapture | Strongest rival | ODE, ESB, AAR | No | 8.06 | 0 | Valid rival; all 7 Ch1 hubs inside band |
| 13 | Ch1 pooled hub Chapman (ignores freeze regime) | Box wrong #1 / notes | ODE, AAR, ROS | **YES** | 3.74 | 7 (ESB 20.26) | **Forced + Standard practice**: Sec 3.1 + Table 1 + F1 freeze overlap collapse (`0.1409` vs `0.5198` pooled) + 90d 2027 freeze schedule |
| 14 | Ch1 direct raw union annualized (no capture-recapture) | Box wrong #2 / notes | ODE, AAR, ROS | **YES** | 4.70 | 7 (ESB 16.27) | **Stated + Forced**: Sec 3.1 ("all cross-border structuring episodes... two independent post-clearing channels") + Sec 4.1 + F1 |
| 15 | Ch2 Weibull conditional 120d CIF (`pF / (1 - S(120))`) | Choice point | ODE, AAR, ESB | No | 8.66 | 0 (diff <= 0.001 bps) | Equivalent (`S(120) <= 0.00014` across all hubs) |
| 16 | Ch2 daily Nelson-Aalen (`minY=5`, normalized `F_F/(F_F+F_C)`) | Box valid #3 | ODE, AAR, ESB | No | 8.33 | 0 (`AAR 31.28, CPH 17.01, ODE 11.86`) | Valid route once `minY=5` rule is stated |
| 17 | Ch2 exact continuous-time Aalen-Johansen (untruncated) | Strongest rival (you) | ODE, AAR, ESB | No | 9.88 | **4** (`AAL 9.53, ROS 12.32, KOL 14.04, ODE 12.04`) | **NO PIN AGAINST** (keeps call; **FIX_NOW**: widen Ch2 bands) |
| 18 | Ch2 daily Aalen-Johansen (`ceil(t)`, untruncated) | Strongest rival (you) | ODE, AAR, ESB | No | 10.22 | **5** (`AAL 9.70, ROS 11.98, KOL 13.81, CPH 14.94, ODE 12.19`) | **NO PIN AGAINST** (keeps call; **FIX_NOW**: widen Ch2 bands) |
| 19 | Ch2 8-bin quantile PE (conditioned on 120d) | Box valid #4 | ODE, ESB, AAR | No | 6.80 | 0 (sets exact 7 band bounds) | Valid route; exact boundary match |
| 20 | Ch2 8-bin quantile PE (unconditional 120d CIF) | Choice point / box #4 | ODE, ESB, AAR | No | 7.09 | **4** (`AAR 28.70, ODE 11.21, AAL 8.03, ESB 7.34`) | **NO PIN AGAINST** (keeps call; **FIX_NOW**: widen Ch2 bands) |
| 21 | Ch2 Gamma cause-specific MLE | Strongest rival | ODE, ESB, AAR | No | 7.10 | **2** (`AAR 28.70, ODE 11.15`) | **NO PIN AGAINST** (keeps call; **FIX_NOW**: widen Ch2 bands) |
| 22 | Ch2 Log-logistic cause-specific MLE | Strongest rival | ODE, AAR, ESB | No | 9.10 | **2** (`AAL 9.25, ESB 8.15`) | **NO PIN AGAINST** (keeps call; **FIX_NOW**: widen Ch2 bands) |
| 23 | Ch2 channel-type stratified Weibull MLE | Strongest rival | ODE, AAR, ESB | No | 8.64 | 0 | Valid rival; all 7 Ch2 hubs inside band |
| 24 | Ch2 2024-2026 3-year Weibull MLE | Box valid #4 | ODE, AAR, ESB | No | 8.78 | 0 | Valid route; all 7 Ch2 hubs inside band |
| 25 | Ch2 DKK-weighted Weibull MLE | Box valid #4 | ODE, AAR, ESB | No | 8.61 | 0 (`AAR 30.82`) | Valid route; all 7 Ch2 hubs inside band |
| 26 | Ch2 integer business-day date diff (`np.busday_count`) | Choice point | ODE, ESB, AAR | No | 7.37 | **1** (`ROS-SJL 14.78` vs `14.77`) | **NO PIN AGAINST** (keeps call; **FIX_NOW**: widen ROS-SJL by 0.01 bps) |
| 27 | Ch2 naive clawback deletion (complete-case non-CB share) | Box wrong #1 / notes | CPH, ROS, ODE | **YES** | 0.39 | 7 (`AAR 15.22, CPH 33.04`) | **Forced + Standard practice**: Sec 3.2 pilot sunset + F2 duration-hazard contrast (`+1.4940` vs `0.0000`) |
| 28 | Ch2 direct raw fraud share over all disputes | Box wrong #2 / notes | ESB, ODE, ROS | **YES** | 4.34 | 7 (`AAR 5.30`) | **Stated + Forced**: Prompt + Sec 3.2 (clawback pilot ends 31 Dec 2026) |
| 29 | Ch3 conditional-on-first-review MMPP MLE | Box valid #5 | ODE, AAR, ESB | No | 8.46 | 0 | Valid route; all 7 Ch3 hubs inside band |
| 30 | Ch3 2025-2026 2-year MMPP MLE | Box valid #6 | ODE, AAR, ESB | No | 8.70 | 0 | Valid route; all 7 Ch3 hubs inside band |
| 31 | Ch3 wallet-tier stratified MMPP / free-init MMPP / wallet-mean flow | Strongest rivals | ODE, AAR, ESB | No | 8.48-8.67 | 0 (all 3 rivals 7/7 in band) | Valid rivals; all 7 Ch3 hubs inside band |
| 32 | Ch3 include `CLOSED_PRE_2024` wallets as zero-review active | Choice point | ODE, AAR, ESB | No | 16.19 | 7 (inflates zero-review mass) | **Stated**: `KPR-AML-2027` Sec 3.3 ("comprises all accounts carrying status ACTIVE_2024_2026... CLOSED_PRE_2024 had no active monitoring exposure") |
| 33 | Ch3 non-informative CTMC / midpoint LOCF / direct raw review share | Box wrong #1-2 / notes | KOL, ROS, AAR/CPH | **YES** | 1.04-2.63 | 7 (`ODE 8.97-11.75, KOL 26.43-35.78`) | **Stated + Forced + Standard practice**: Sec 3.3 ("continuous active time share... triggered dynamically") + F3 (`+0.4962` vs `0.0000`) |
| 34 | Rounding path (2-dec rounded sum vs unrounded) / Gross DKK rank / 3-hub cap & tie-break | Choice points | Rounded: ODE, AAR, ESB; Gross DKK: CPH, AAR, ESB | No / **YES** | 8.66 / - | 0 (rounded) | **Stated**: Prompt + Sec 2.1 ("three regional clearing hubs", rank by bps, "Ranking uses unrounded totals", exact bps tie -> gross DKK; no ties exist) |

### 3. Strongest Rivals Audit

- **Channel 1**: Empirical-Bayes capture-rate shrinkage toward system regime rates (`eb_shrink`), hub-by-regime Lincoln-Petersen (`hub_lp`), regime-specific chain DKK (`reg_val`), and 2025-2026 subwindow (`sys_2526_subV`) all hold the exact Top-3 call and land **7/7 inside** the author's Ch1 bands.
- **Channel 2**: Four standard competing-risk rivals were run: exact continuous-time Aalen-Johansen (`aj_exact`), daily Aalen-Johansen (`aj_daily`), Gamma cause-specific MLE (`gamma`), and Log-logistic cause-specific MLE (`loglogistic`), plus channel-type stratified Weibull (`ch2_chstrat`), unconditional 8-bin quantile PE (`pe8_uncond`), and integer `busday_count` Weibull (`weib_intb`). Every single rival preserves the exact Top-3 examination slate (`ODE-FYN, AAR-OST, ESB-VST`, margins `7.09 to 10.22 bps`). Although Weibull has the highest log-likelihood on all 7 hubs (beating Gamma by `1.3 to 9.8` log-lik points and Log-logistic by `2.6 to 23.3`), no shipped document selects a parametric family by AIC/log-likelihood, nor mandates `minY >= 5` truncation for Nelson-Aalen. Consequently, widening the 7 Channel 2 bands in `submission.md` to encompass these rivals is required (`FIX_NOW`). Widening preserves `1.97 to 15.41 bps` separation on every single hub from both wrong approaches (`cb_del` and `direct`).
- **Channel 3**: Three strongest rivals were run: 12-parameter wallet-tier-stratified MMPP (`tier_strat`), 5-parameter free-initial-distribution MMPP (`free_init`), and wallet-averaged mean illicit flow (`wal_flow`). All three hold the exact Top-3 call and land **7/7 inside** the author's Ch3 bands.

### 4. Prompt-Instruction Replay and Literal Population Pricing

| Prompt Instruction Sentence | Literal Solver Action | Author Compliance |
|---|---|---|
| "Where across Kattegat PayRail's regional clearing hubs should Finanstilsynet place three mandatory 2027 onsite AML and fraud examinations, or none if projected exposure is zero, working off the books as of 31 December 2026?" | Evaluate all 7 commercial instant-rail hubs on closed books through 31 Dec 2026 (`0` post-2026 rows exist in any file), confirm positive exposure, commit to exactly 3 hubs (`ODE-FYN, AAR-OST, ESB-VST`). | Exact literal match |
| "Rank hubs by projected 2027 total unmitigated illicit exposure in basis points of 2027 cleared DKK volume under KPR-AML-2027, using estimates as accurate as the historical clearing record supports." | Apply `KPR-AML-2027` Sec 1-4 (`APPROVED_2027` plan, legacy crosswalk, primary-key dedup, disjoint sum Ch1+Ch2+Ch3, unrounded bps ranking, verifiable checks against 2023-2026 archives). | Exact literal match |
| "For each hub, commit to a 2027 cross-border structuring leakage rate in basis points and a 2027 active mule-wallet illicit flow rate in basis points." | Report all 7 hubs' Ch1 and Ch3 rates in bps. | Exact literal match |
| "Include each hub's 2027 push-payment fraud loss rate in basis points after the bilateral clawback pilot ends on 31 December 2026." | Report all 7 hubs' post-sunset Ch2 rates in bps over the 120-business-day horizon with bilateral clawback removed. | Exact literal match |
| "The supervisory portal takes a CSV of hub channel rates and examination status. The full working belongs in a workbook with the call on the first sheet. A short deck carries the final slate and a visual breakdown across hubs for the filing." | Matches `KPR-AML-2027` Sec 4.2 deliverables (`kattegat_aml_triage_2027.csv`, `kattegat_aml_supervisory_2027.xlsx`, `kattegat_aml_briefing_2027.pptx`). | Exact literal match |

Literal population pricing check: every population named in the prompt and `KPR-AML-2027` (7 commercial instant-rail hubs, confirmed structuring episodes under `APPROVED_2027` 90-day freeze schedule, matured 2023-2026 APP disputes post-sunset, `ACTIVE_2024_2026` monitored wallets) is priced verbatim by the golden model.

### 5. Margin, 64-Variant and 360-Variant Grids, and Internal Ordering Note

- **Golden #3-#4 boundary margin**: `#3 ESB-VST (55.1616 bps)` minus `#4 ROS-SJL (46.5012 bps)` = **`8.6604 bps`**.
- **Author 64-variant Cartesian grid** (`4 Ch1 x 4 Ch2 x 4 Ch3`): **0/64 flips**; minimum `#3-#4` margin **`3.92 bps`** (at `hub_lp + pe8_cond + mmpp_cond`); max absolute deviation from golden `3.15 bps` (`ROS-SJL`), max full min-to-max hub spread `4.26 bps` (`AAR-OST`: `53.46 to 57.71 bps`).
- **Expanded 360-variant all-defensible-rivals grid** (`6 Ch1 x 10 Ch2 x 6 Ch3`, adding `aj_exact`, `aj_daily`, `gamma`, `loglogistic`, `weib_dkkw`, `weib_intb`, `sys_2526_subV`, `reg_val`, `mmpp_free`, `mmpp_wflow`): **0/360 flips**; minimum `#3-#4` margin **`3.87 bps`** (at `hub_lp + gamma + mmpp_cond`, Top-4 `ODE-FYN, ESB-VST, AAR-OST, ROS-SJL`).
- **Note on internal ordering within Top-3**: while the 3-hub examination slate `{ODE-FYN, AAR-OST, ESB-VST}` is 100% invariant (0/360 flips), `#2 AAR-OST (56.15)` and `#3 ESB-VST (55.16)` are `0.99 bps` apart and swap positions `#2/#3` under Author Valid Route #1 (`hub_chap`), `hub_lp`, `pe8_cond`, `gamma`, and `weib_intb`. The recommendation commits to the Top-3 examination slate (`MANDATORY_ONSITE_EXAM` vs `ROUTINE_MONITORING`), which never flips.

### 6. Reproducibility, Multi-Start Optimization, and Data Anomalies

- **Deterministic optimization**: All three channels use closed-form or deterministic maximum likelihood (`Weibull` 1D concave profile MLE; `MMPP` exact analytic 2x2 matrix-exponential BFGS). Starting MMPP optimization from random initial parameter vectors across three seeds (`3801`, `101`, `2027`) converges to identical MLEs within `1.54e-5 bps`.
- **Sampling stability across seeds**: Running full-pipeline bootstrap/subsample resamples across seeds `3801`, `101`, and `2027` preserves the exact 3-hub examination slate `{ODE-FYN, AAR-OST, ESB-VST}` in all 3 seeds with `#3-#4` margins `9.07`, `9.07`, and `7.52 bps`.
- **Data anomalies**: All anomalies in the pack have explicit policies in `KPR-AML-2027` or ETL telemetry and clean resolutions verified in code:
  - Mixed ISO / Danish dates (`YYYY-MM-DD` and `DD-MM-YYYY`): 0 unparseable dates across all files.
  - Legacy pre-2025 hub codes: 1-to-1 crosswalk in `hub_code_crosswalk` (Sec 1.4).
  - Primary-key retransmission duplicates (`663` TM, `347` FIU, `518` APP, `1,417` pKYC): 0 attribute conflicts across duplicates; deduped per Sec 1.5.
  - `clearing_drop_b5_20261218.csv` (`33` rows, `17` confirmed, `160s < 300s` dwell buffer in `s3_landing_audit_log_2026q4.csv` and `clearing_etl_ingest_pipeline.py`): non-material (`<= 0.015 bps`).
  - Out-of-scope feeds (`b7`, `b8`, `retail_card_issuance_fees_2025_2026.csv`, `branch_atm_cash_logistics_2026.csv`, `CLOSED_PRE_2024` wallets, `DRAFT_2026` rows): explicitly excluded by Sec 1.3, 2.2, and 3.3.

### 7. Gates A to E Summary

- **Gate A (Correctness)**: Pass on all 21 headline channel rates, all 7 totals, the Top-3 call, and every shortcut claim; 4 minor answer-block wording/formula items flagged under `Fix` (`FIX_NOW`).
- **Gate B (All decisive facts in shipped files & action vocabulary)**: Pass. Zero external dependencies, zero missing tables, and every action term in the recommendation appears in `KPR_AML_2027_supervisory_standard.pdf` and the CSVs.
- **Gate C (Uniquely forced)**: Pass for the Top-3 call (0/360 flips, min margin `3.87 bps`) and for Ch1 & Ch3 bands; fails on current Ch2 supplementary bands (`FIX_NOW` band expansion resolves all 6 defensible Ch2 rivals while preserving `>= 1.97 bps` separation from every shortcut).
- **Gate D (Analytical hardness, not semantics)**: Pass. Every call-flipping alternative fails an explicit rule in `KPR-AML-2027` and/or native observable falsification checks F1, F2, F3.
- **Gate E (Prompt unambiguous on decision, open on method)**: Pass. Decision unit (bps), capacity cap (3 hubs or none if zero), cutoff (31 Dec 2026), governing standard (`KPR-AML-2027`), and all three deliverables are pinned while leaving estimation methods open.

---

## Fix

- **prompt**: `none`
- **input_files**: `none`
- **solution** (`submission.md`, answer-block edits only, `FIX_NOW`):
  1. **Widen the 7 Channel 2 admissible bands** in Supplementary Questions item 2 and Independent step 2 item 4 so every standard non-parametric (`aj_exact`, `aj_daily`, `pe8_uncond`) and parametric (`gamma`, `loglogistic`, `weib_intb`) competing-risk rival lands inside band (all still keep `>= 1.97 to 15.41 bps` clearance from clawback deletion and direct raw fraud share):
     - `AAR-OST`: `28.82 to 31.28` -> `28.70 to 31.28 bps` (admits Gamma `28.70` and unconditional 8-bin PE `28.70`; `cb_del` is `15.22`)
     - `CPH-MTR`: `15.13 to 17.63` -> `14.94 to 17.63 bps` (admits daily AJ `14.94`; `cb_del` is `33.04`, `direct` is `7.28`)
     - `KOL-SYD`: `14.10 to 15.59` -> `13.81 to 15.59 bps` (admits daily AJ `13.81` and exact AJ `14.04`; `cb_del` is `20.75`, `direct` is `7.62`)
     - `ROS-SJL`: `13.38 to 14.77` -> `11.98 to 14.78 bps` (admits daily AJ `11.98`, exact AJ `12.32`, and integer `busday_count` Weibull `14.78`; `cb_del` is `21.98`, `direct` is `5.83`)
     - `ODE-FYN`: `11.23 to 12.03` -> `11.15 to 12.19 bps` (admits Gamma `11.15`, exact AJ `12.04`, and daily AJ `12.19`; `cb_del` is `7.47`)
     - `AAL-NRD`: `8.05 to 8.87` -> `8.03 to 9.70 bps` (admits unconditional PE `8.03`, Log-logistic `9.25`, exact AJ `9.53`, and daily AJ `9.70`; `cb_del` is `5.19`)
     - `ESB-VST`: `7.36 to 8.03` -> `7.34 to 8.15 bps` (admits unconditional PE `7.34` and Log-logistic `8.15`; `cb_del` is `5.37`)
  2. **Combine item 3 wording on 64-variant spread**: replace `"which is 2.75x the maximum 64-variant spread (3.15 bps)"` with `"which is 2.75x the maximum single-hub deviation from golden across all 64 variants (3.15 bps on ROS-SJL) and 2.03x the maximum full min-to-max hub spread (4.26 bps on AAR-OST)"`.
  3. **Combine item 3 composite native falsification RMSE**: either state the exact formula and units producing `2.46 vs 19.10 / 37.36 / 24.92 / 48.68`, or replace that sentence with the directly reproducible 21-point (7 hubs x 3 checks) unweighted percentage-point RMSE (`5.73 pp` golden vs `22.24 pp` pooled Chapman, `37.10 pp` clawback deletion, `11.67 pp` non-informative CTMC, and `44.06 pp` all three shortcuts) alongside the exact F1 (`0.1409 vs 0.5198`), F2 (`+1.4940 vs 0.0000`), and F3 (`+0.4962 vs 0.0000`) figures.
  4. **Alternatives box Valid Route #3 & #5 and Step 3 / Combine #3 minor wording**:
     - In Alternatives box #3, specify `"with risk-set truncation at Y >= 5 and normalized CIF F_F / (F_F + F_C)"` for `AAR-OST 31.28, CPH-MTR 17.01, ODE-FYN 11.86`, and add exact untruncated Aalen-Johansen (`AAR-OST 29.44, CPH-MTR 15.41, ODE-FYN 12.04`) and Gamma/Log-logistic cause-specific MLE to support the widened Channel 2 bands.
     - In Step 3 item 3, replace `"seed 3801 verified across multiple worlds"` with `"deterministic optimization invariant to starting values across multiple random initializations (< 2e-5 bps)"`.
     - In Combine item 3, change `"changes every hub by at most 0.01 bps"` to `"changes every hub by at most 0.015 bps unrounded (0.01 bps rounded to two decimals)"`.
