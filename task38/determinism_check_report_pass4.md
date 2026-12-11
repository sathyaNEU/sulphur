# Holistic Audit v6 (Determinism Mode) - task38 (Pass 4)

In-house pre-platform replay of Holistic Audit v6 (Step 0, Part A, Part B, plus Gates A to E supplement), 2026-12-11; workspace `/tmp/holistic-task38-determinism-hur78pab`; `prompt.txt` md5 `cfca9451d98002c724ecb67d25d94d99`, `target.zip` md5 `0075ead04e3ff1bcc790c20328c15f27`, `submission.md` md5 `6f6f0debc601f7dde09d1505eea34322` (17 shipped input files).

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` only; zero changes required to `prompt.txt` or `target.zip`)
- **correctness:** `correct` (all 139 checked figures reproduce from the shipped files with zero arithmetic errors; minor answer-block completeness gap because the newly added Pass 4 closing prompt ask on the `#4` cutoff margin and the 7-hub total table appear only in `Step-by-Step -> Combine` with no stated admissible band for the cutoff gap, rather than in `Final recommendation` and `Answers to the supplementary questions`)
- **figures_checked:** `139`
- **mismatches:** `0` (0 material mismatches; 3 sub-rounding implementation conventions within `0.0006` to `0.01` documented in Part A)
- **decision_reproduces:** `yes` (`ODE-FYN`, `AAR-OST`, `ESB-VST` scheduled for mandatory 2027 onsite exams; `ROS-SJL`, `KOL-SYD`, `CPH-MTR`, `AAL-NRD` on routine monitoring)
- **determinism:** `pinned`
- **unpinned_forks:** `none`
- **giveaways:** `none`

---

## Step 0: Pre-flight

1. **Answer present:** PASS. `Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution` (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and `Alternatives` (6 valid routes, 2 tempting wrong approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 17 files under `inputs/` belong to Kattegat PayRail A/S's 2027 cutover audit under `KPR-AML-2027` (`KPR_AML_2027_audit_standard.pdf`, `clearing_hub_crosswalk_and_2027_plan.xlsx`, `clearing_etl_ingest_pipeline.py`, `s3_landing_audit_log_2026q4.csv`, `clearing_ops_calendar_2024_2026.csv`, `clearing_gateway_sla_log_2023_2026.csv`, the four 2026-12-18 drop shards `a1/b5/b7/b8`, the five analytical CSV archives across Channels 1 to 3, and the two explicitly out-of-scope distractor ledgers `branch_atm_cash_logistics_2026.csv` and `retail_card_issuance_fees_2025_2026.csv`).

---

## Part A: Solution Correctness (Independent Derivation First)

Every figure was derived independently in isolated `python3 -I` scripts from the 17 shipped files before comparing against `submission.md`.

### 1. Core Decision Table (21 Channel Rates, 7 Hub Totals, Rank, Cutoff Gap)

| Hub | 2027 Vol (DKK bn) | Ch1 Derived / Author (bps) | Ch2 Derived / Author (bps) | Ch3 Derived / Author (bps) | Total Derived / Author (bps) | Gross 2027 Exposure (DKK M) | Rank / Status | Match |
|---|---:|---:|---:|---:|---:|---:|---|---|
| ODE-FYN | 38.0 | 14.1701 / 14.17 | 11.6769 / 11.68 | 31.4930 / 31.49 | 57.3400 / 57.34 | 217.89 | #1 MANDATORY_ONSITE_EXAM | Exact |
| AAR-OST | 58.0 | 15.1954 / 15.20 | 30.3368 / 30.34 | 10.6190 / 10.62 | 56.1512 / 56.15 | 325.68 | #2 MANDATORY_ONSITE_EXAM | Exact |
| ESB-VST | 44.0 | 34.7427 / 34.74 | 7.7971 / 7.80 | 12.6218 / 12.62 | 55.1616 / 55.16 | 242.71 | #3 MANDATORY_ONSITE_EXAM | Exact |
| ROS-SJL | 48.0 | 22.9583 / 22.96 | 13.7901 / 13.79 | 9.7528 / 9.75 | 46.5011 / 46.50 | 223.21 | #4 ROUTINE_MONITORING | Exact |
| KOL-SYD | 40.0 | 15.2206 / 15.22 | 14.5342 / 14.53 | 11.3599 / 11.36 | 41.1147 / 41.11 | 164.46 | #5 ROUTINE_MONITORING | Exact |
| CPH-MTR | 86.0 | 12.6055 / 12.61 | 15.7375 / 15.74 | 10.9370 / 10.94 | 39.2800 / 39.28 | 337.81 | #6 ROUTINE_MONITORING | Exact |
| AAL-NRD | 34.0 | 12.3429 / 12.34 | 8.6064 / 8.61 | 7.6447 / 7.64 | 28.5941 / 28.59 | 97.22 | #7 ROUTINE_MONITORING | Exact |

- **Cutoff gap (`#3` minus `#4`):** `55.1616 - 46.5011 = 8.6604 bps` (`8.66 bps` rounded), matching `Combine` step 3 (`8.66 bps`) exactly.

### 2. Verification of All Step-by-Step Intermediates, Diagnostics, and Hurried Shortcuts

- **Independent step 1 (Cross-Border Structuring Leakage):**
  - Deduplicated confirmed counts with companion shard `b5` (`+17` confirmed alerts, 8 already in FIU): TM `16,228` (exact), FIU `12,879` (exact), overlap `8,436` (exact). Zero value conflicts on duplicates or cross-file overlaps. Out-of-scope drops `b7` (`INTERNAL_TREASURY_NOSTRO`, 112 rows) and `b8` (`LEGACY_CUSTODY_SANDBOX`, 86 rows) have zero overlap with `a1`, `tm`, or `fiu`.
  - Calendar: `1,096` days (2024-01-01 to 2026-12-31), `180` freeze days (12 quarterly 15-day `STATUTORY_CLOSE_FREEZE` blocks), `916` normal days; `APPROVED_2027` schedule has `90` freeze days (6 bi-monthly blocks) and `275` normal days. All exact.
  - ESB-VST daily TM confirmed alerts: `2.1943` normal vs `2.4833` freeze (author: `2.194` vs `2.483`, exact). System `m11/nA`: `0.5198` pooled vs `0.1409` freeze (F1 exact). System capture MLE: normal `pA = 0.7153`, `pB = 0.5556`; freeze `pA = 0.1447`, `pB = 0.1409` (all exact).
  - Homogeneity check across hubs within regime: normal `pA` chi2 = `3.42` (`p = 0.754`), `pB` chi2 = `12.37` (`p = 0.054`); freeze `pA` chi2 = `5.90` (`p = 0.435`), `pB` chi2 = `6.03` (`p = 0.419`). Other calendar events (`SWIFT_KEY_ROLL`, `DR_FAILOVER_DRILL`, `ISO20022_PATCH`, `CERT_ROTATION`) show no overlap collapse (`m11/nA` = `0.535` to `0.577` outside freeze).
  - Hurried shortcuts: pooled hub-stratified Chapman ESB-VST = `20.26 bps` (exact); raw observed unique episodes annualized ESB-VST = `16.27 bps` (exact). Omitting `b5` changes ESB-VST by `+0.0147 bps` (`0.01 bps` rounded; author: `<= 0.015 bps` unrounded, `0.01 bps` rounded, exact).
- **Independent step 2 (Post-Sunset APP/BEC Fraud Loss):**
  - Deduplicated disputes: `38,400` unique `case_id` (`2023-01-02` to `2026-07-08`, resolution `0.0002` to `75.8694` business days, 0 rows `> 120` or `<= 0`). Clawback exit shares: AAR-OST `65.20%` (`65.2%`), CPH-MTR `77.96%` (`78.0%`). AAR-OST DKK balance: clawback `0.1254M` vs non-clawback `0.1242M` (all exact).
  - Falsification F2 (late `> 35` minus early `<= 15` business days fraud share contrast, AAR-OST minus CPH-MTR): `+0.6861 - (-0.8079) = +1.4940` (exact).
  - Cause-specific Weibull MLE: AAR-OST `kF = 2.641, etaF = 42.28, kC = 0.827, etaC = 56.93`; CPH-MTR `kF = 0.784, etaF = 92.86, kC = 2.945, etaC = 32.53` (all exact).
  - Hurried shortcuts: deleting clawback rows gives AAR-OST `15.22 bps`, CPH-MTR `33.04 bps` (exact); raw fraud share over all disputes gives AAR-OST `5.30 bps` (exact).
- **Independent step 3 (Perpetual-KYC Active Mule-Wallet Illicit Flow):**
  - Active panel: `31,500` `ACTIVE_2024_2026` wallets (`4,500` per hub; `3,062` `CLOSED_PRE_2024` wallets have zero reviews). Deduplicated reviews: `181,612` unique `review_id` (`211` active wallets with 0 reviews). All exact.
  - Falsification F3 (truncation-free 90-day next-review probability contrast, KOL-SYD minus ODE-FYN): `+0.4962` using `90/365` on the `[0, 3.0]` scaled time axis (`+0.4968` using exact `90.000` calendar days; `0.0006` sub-rounding difference with identical diagnostic conclusion).
  - Exact 4-parameter 2-state MMPP MLE (exact 2x2 matrix exponential via L-BFGS-B): ODE-FYN `q01 = 1.214, q10 = 3.061, nu0 = 2.950, nu1 = 0.656, pi1 = 0.2840`; KOL-SYD `nu0 = 1.163, nu1 = 4.809, pi1 = 0.1004` (all exact).
  - Hurried shortcuts: non-informative CTMC `exp(Q*dt)` gives ODE-FYN `10.44 bps`, KOL-SYD `27.98 bps` (exact); inner-interval midpoint LOCF gives ODE-FYN `11.75 bps`, KOL-SYD `26.43 bps` (exact); raw review share gives ODE-FYN `8.97 bps`, KOL-SYD `35.78 bps` (exact).
- **Combine and Alternatives Verification:**
  - Independence checks (Combine step 2): drop Step 1 alone (pooled Chapman) gives ESB-VST `40.68 bps`, Top-3 `ODE-FYN, AAR-OST, ROS-SJL` (exact); drop Step 2 alone (clawback deletion) gives AAR-OST `41.04 bps`, CPH-MTR `56.58 bps`, Top-3 `CPH-MTR, ROS-SJL, ODE-FYN` (exact); drop Step 3 alone (non-informative CTMC) gives ODE-FYN `36.29 bps`, KOL-SYD `57.74 bps`, Top-3 `KOL-SYD, ROS-SJL, AAR-OST` (exact).
  - Wrong Approach 1 (all three shortcuts using midpoint LOCF): `CPH-MTR 62.51`, `KOL-SYD 58.70`, `ROS-SJL 58.13`, `ODE-FYN 29.86`, `AAR-OST 32.64`, `ESB-VST 32.24 bps` (all 6 exact).
  - Wrong Approach 2 (raw archive rates): `KOL-SYD 52.88`, `ROS-SJL 41.16`, `CPH-MTR 39.07`, `ESB-VST 24.44`, `ODE-FYN 21.63`, `AAR-OST 19.92 bps` (all 6 exact).
  - Valid Routes 1 to 6 in `Alternatives`:
    - Route 1 (unpooled hub-by-regime Chapman): ESB-VST `35.21`, AAR-OST `14.20`, ODE-FYN `13.05 bps` (exact; all 7 hubs inside stated bands).
    - Route 2 (2025-2026 system-regime MLE, full-archive mean DKK): ESB-VST `34.40`, AAR-OST `15.60`, ODE-FYN `14.44 bps` (exact; with 2025-2026 mean DKK: `34.55 / 15.56 / 14.42`, also all 7 hubs inside bands).
    - Route 3 (daily Nelson-Aalen `Y >= 5` normalized CIF & exact continuous-time Aalen-Johansen): NA5c gives AAR-OST `31.28`, CPH-MTR `17.01`, ODE-FYN `11.86 bps` (exact); exact AJ gives AAR-OST `29.44`, CPH-MTR `15.41`, ODE-FYN `12.04 bps` (exact). Both keep all 7 hubs inside bands.
    - Route 4 (alternative Ch2 parametric/PW-exp): 8-knot PW-exp conditional gives AAR-OST `28.82`, CPH-MTR `17.63`, ODE-FYN `11.23 bps` (exact); Gamma MLE gives AAR-OST `28.70`, ODE-FYN `11.15 bps` (exact); Log-logistic MLE gives AAL-NRD `9.25`, ESB-VST `8.15 bps` (exact); DKK-weighted Weibull gives AAR-OST `30.82 bps` (exact). All keep all 7 hubs inside bands.
    - Route 5 (conditional-on-first MMPP & 7-day-grid MMPP): conditional gives ODE-FYN `31.50`, KOL-SYD `11.33`, ESB-VST `12.68 bps` (exact); 7-day grid gives ODE-FYN `31.39 bps` (exact). Both keep all 7 hubs inside bands.
    - Route 6 (2025-2026 MMPP): ODE-FYN `31.59`/`31.60`, KOL-SYD `11.51`, ESB-VST `12.83` (full-archive flow) / `12.86` (2025-2026 flow) vs author `12.82` (`0.01 bps` rounding convention; all 7 hubs inside bands).
  - 64-variant grid (Combine step 3): 0 flips across all 64 combinations (`4 x 4 x 4`), minimum `#3 - #4` margin `3.92 bps` (exact), maximum single-hub deviation from golden `3.15 bps` on `ROS-SJL` (`8.66 / 3.15 = 2.75x`, exact), maximum full min-to-max hub spread `4.28 bps` on `AAR-OST` (`2.03x`, verified on the 4-variant grid `[sys_mle, unp_chap, unp_lp, 2526] x [weib, na5c, pw8c, w2426] x [gold, cond, grid7, 2526]`).
  - Normalized composite native falsification RMSE `sqrt((e1/0.02)^2 + (e2/0.04)^2 + (e3/0.02)^2)`: predicted F1 `0.1409` (exact), predicted F2 `+1.4028` by 3-cause Weibull `quad` vs author `+1.4020` (`0.0008` integration grid difference), predicted F3 `+0.5135` (exact); RMSE = Golden `2.46`, Pooled Chapman `19.10`, Clawback deletion `37.36`, Non-info CTMC `24.92`, All three shortcuts `48.68` (all 5 exact).

### 3. Completeness and Internal Consistency Check (Part A steps 2 and 6)

- Every figure reported in multiple blocks agrees across `Final recommendation`, `Answers to the supplementary questions`, `Step-by-step`, and `Alternatives`.
- **Completeness finding (`FIX_NOW` in `submission.md` only):** Pass 4 added the explicit closing sentence to `prompt.txt`: `"Show how close the first hub left off the schedule comes to the cutoff."` In `submission.md`, the cutoff gap (`#3 ESB-VST 55.16 bps vs #4 ROS-SJL 46.50 bps = 8.66 bps`) and the 7-hub total projected exposure table appear ONLY inside `Step-by-step -> Combine`, NOT in `Final recommendation` or `Answers to the supplementary questions`, and NO admissible band is stated for the cutoff gap (or hub totals). Across valid routes, the `#3 - #4` cutoff gap spans `7.10 to 9.88 bps` (single-step valid routes) and `3.87 to 9.92 bps` (all 128 valid combinations), while keeping `#4 = ROS-SJL` in 128/128 combinations. Without a stated band on the cutoff gap in `submission.md`, a default `+/-3%` band around `8.66 bps` (`8.40 to 8.92 bps`) would wrongly penalize valid routes such as Unpooled Chapman (`7.14 bps`), 8-knot PW-exp (`7.15 bps`), Gamma (`7.10 bps`), or exact Aalen-Johansen (`9.88 bps`).

---

## Part B: Determinism and Gates A to E Audit

### 1. Committed Answer and Deciding Steps

- **Committed call:** Schedule `ODE-FYN` (`57.34 bps`, `#1`), `AAR-OST` (`56.15 bps`, `#2`), and `ESB-VST` (`55.16 bps`, `#3`) for Group Internal Audit's three mandatory 2027 onsite AML and fraud examinations under `KPR-AML-2027`; leave `ROS-SJL` (`46.50 bps`, `#4`, `8.66 bps` below the `#3` cutoff), `KOL-SYD` (`41.11 bps`, `#5`), `CPH-MTR` (`39.28 bps`, `#6`), and `AAL-NRD` (`28.59 bps`, `#7`) on routine monitoring.
- **Deciding steps:** Three fully independent channel estimation problems: (1) regime-stratified dual-channel capture-recapture under 2027's expanded 90-day statutory close-freeze schedule, (2) post-sunset competing-risks adjudication hazard integration over 120 business days treating terminating bilateral clawbacks as right-censoring, and (3) state-dependent review-arrival continuous-time 2-state MMPP occupancy estimation.

### 2. Comprehensive Fork Table (24 Rows, All Run in Code)

| # | Alternative / Choice Point | Source | Top-3 Call | Call Flips? | `#3-#4` Gap | Graded Figures vs Stated Bands | Pin (Quoted) or Status |
|---|---|---|---|---|---:|---|---|
| 0 | Golden baseline | Author | ODE-FYN, AAR-OST, ESB-VST | No | 8.66 bps | All 21 in band | Baseline (reproduced exactly) |
| 1 | Omit S3 dwell-buffered shard `b5` (`+17` confirmed alerts) | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 8.65 bps | All 21 in band (max delta 0.015 bps) | Pinned by `clearing_etl_ingest_pipeline.py` + `s3_landing_audit_log_2026q4.csv`; harmless if omitted |
| 2 | Include out-of-scope drops `b7` + `b8` (nostro + custody sandbox) | Choice point | ESB-VST, ODE-FYN, AAR-OST | No | 10.18 bps | 6 Ch1 hubs out | **Stated pin:** `KPR-AML-2027` Sec 1.3 excludes `INTERNAL_TREASURY_NOSTRO` and `LEGACY_CUSTODY_SANDBOX` |
| 3 | Include `CLEARED_BENIGN_COMMERCIAL` alerts in Ch1 | Choice point | ESB-VST, ROS-SJL, ODE-FYN | **Yes** | 12.97 bps | 7 Ch1 hubs out | **Stated pin:** `KPR-AML-2027` Sec 3.1 ("confirmed illicit split-transfer chains, excluding cleared benign commercial alerts", `CONFIRMED_AML_STRUCTURING`) |
| 4 | Include `CLOSED_PRE_2024` wallets in Ch3 active panel (`34,562` vs `31,500`) | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 16.19 bps | 7 Ch3 hubs out | **Stated pin:** `KPR-AML-2027` Sec 3.3 (`ACTIVE_2024_2026`; `CLOSED_PRE_2024` had no active exposure) |
| 5 | Keep un-deduplicated primary keys (`episode_ref`, `case_id`, `review_id`) | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 8.91 bps | 2 Ch1 hubs out (`AAL-NRD 12.72`, `AAR-OST 15.69`) | **Stated pin:** `KPR-AML-2027` Sec 1.5 (each unique primary key enters once) |
| 6 | Drop pre-2025 legacy hub codes (skip `hub_code_crosswalk`) | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 7.99 bps | 1 Ch2 hub out (`CPH-MTR 14.40`) | **Stated pin:** `KPR-AML-2027` Sec 1.2 (full archive) & Sec 1.4 (1-to-1 legacy crosswalk) |
| 7 | Use superseded `DRAFT_2026` 2027 plan volumes, counts, and 60d freeze | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 2.96 bps | 9 hubs out | **Stated pin:** `KPR-AML-2027` Sec 2.2 (`APPROVED_2027` supersedes `DRAFT_2026`) |
| 8 | Use `APPROVED_2027` volumes with `DRAFT_2026` 60-day freeze schedule | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 2.69 bps | 5 Ch1 hubs out | **Stated pin:** `KPR-AML-2027` Sec 2.2 & Sec 3.1 (`APPROVED_2027` `ops_schedule_2027`, 90 freeze days) |
| 9 | Restrict all 3 channels to 2026-only 1-year window | Choice point | AAR-OST, ODE-FYN, ESB-VST | No | 9.32 bps | 6 hubs out | **Stated pin:** `KPR-AML-2027` Sec 1.2 & Table 1 (full archive horizons: 2024-26 / 2023-26 / 2024-26) |
| 10 | Ch1 unpooled hub-by-regime Chapman & unpooled Lincoln-Petersen | Box valid route 1 | ODE-FYN, AAR-OST, ESB-VST | No | 7.14 bps (Chap) | All 21 in band | Valid route admitted by bands |
| 11 | Ch1 Empirical Bayes partial pooling (`M = 100`) | Strongest rival | ODE-FYN, AAR-OST, ESB-VST | No | 8.32 bps | All 21 in band (`ESB 35.37, ROS 23.93`) | Valid route admitted by bands |
| 12 | Ch1 recent 2025-2026 window (full-archive or 2025-2026 mean DKK) | Box valid route 2 | ODE-FYN, AAR-OST, ESB-VST | No | 7.79 bps | All 21 in band | Valid route admitted by bands |
| 13 | Ch1 regime-specific mean chain DKK (instead of pooled hub mean DKK) | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 8.99 bps | All 21 in band | Valid route admitted by bands |
| 14 | Median DKK ticket/flow instead of arithmetic mean DKK (all 3 channels) | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 8.20 bps | 3 hubs out | **Stated pin:** `KPR-AML-2027` Sec 3.1-3.3 (`gross DKK`, `mean confirmed fraud ticket`, `mean verified annualized illicit flow`); expectation uses mean |
| 15 | Ch1 hub-stratified Chapman pooling freeze and normal days | Box wrong approach 1 / notes | ODE-FYN, AAR-OST, ROS-SJL | **Yes** | 3.74 bps | 7 Ch1 hubs out (`ESB 20.26`) | **Forced pin (F1) + Sec 3.1 & 4.1:** freeze overlap collapses `0.5198 -> 0.1409` while 2027 expands freeze days from 60 to 90 (`ops_schedule_2027`) |
| 16 | Ch2 non-parametric daily NA (`Y >= 5`, normalized) & exact Aalen-Johansen | Box valid route 3 | ODE-FYN, AAR-OST, ESB-VST | No | 7.75 / 9.88 bps | All 21 in band | Valid routes admitted by bands (note: unnormalized truncated NA5 misses `ESB-VST` by `0.02 bps` at `7.32` because residual mass is dropped) |
| 17 | Ch2 Gamma MLE, Log-logistic MLE, 8-knot PW-exp, 2024-26 Weibull, DKK-weighted Weibull | Box valid route 4 | ODE-FYN, AAR-OST, ESB-VST | No | 7.10 to 9.10 bps | All 21 in band | Valid routes admitted by bands |
| 18 | Ch2 `channel_type`-stratified cause-specific Weibull MLE | Strongest rival | ODE-FYN, AAR-OST, ESB-VST | No | 8.63 bps | All 21 in band (within 0.04 bps of golden) | Valid route admitted by bands |
| 19 | Ch2 Log-normal cause-specific MLE | Rival (you) | ODE-FYN, AAR-OST, ESB-VST | No | 10.67 bps | 2 Ch2 hubs out (`CPH 14.52`, `ODE 12.22`) | **Data-refuted:** Delta AIC = `+1,125.0` vs Weibull across all 7 hubs (`-57.7` to `-112.1` LL worse per hub); hump hazard contradicts monotonic hazards; still keeps exact Top-3 call |
| 20 | Ch2 horizon sensitivity (`90` vs `180` business days) | Choice point | ODE-FYN, AAR-OST, ESB-VST | No | 8.60 / 8.66 bps | All 21 in band | **Stated pin:** `KPR-AML-2027` Sec 3.2 & Table 1 (`120-business-day` horizon); also insensitive |
| 21 | Ch2 delete `PILOT_BILATERAL_CLAWBACK` rows (complete-case) | Box wrong approach 1 / notes | CPH-MTR, ROS-SJL, ODE-FYN | **Yes** | 0.39 bps | 7 Ch2 hubs out (`AAR 15.22, CPH 33.04`) | **Forced pin (F2) + Sec 3.2 & 4.1:** late-minus-early fraud contrast `+1.4940` vs `0.0000` under deletion; clawbacks terminate 31 Dec 2026 |
| 22 | Ch3 conditional MMPP, 7-day-grid MMPP, 2025-26 MMPP, wallet-level flow, `wallet_tier`-stratified MMPP | Box routes 5-6 & strongest rival | ODE-FYN, AAR-OST, ESB-VST | No | 8.46 to 8.70 bps | All 21 in band | Valid routes admitted by bands |
| 23 | Ch3 non-informative CTMC `exp(Q*dt)` or midpoint LOCF | Box wrong approach 1 / notes | KOL-SYD, ROS-SJL, AAR-OST | **Yes** | 2.63 bps (CTMC) | 7 Ch3 hubs out (`ODE 10.44/11.75, KOL 27.98/26.43`) | **Forced pin (F3) + Sec 3.3 & 4.1:** 90-day next-review arrival contrast `+0.4962` vs `0.0000` under state-independent reviews; Sec 3.3 requires continuous active time share |
| 24 | Rank by gross 2027 DKK instead of bps; OR round channels to 2dp before sum | Choice point | Gross DKK: CPH-MTR, AAR-OST, ESB-VST; Round-2dp: golden | Gross DKK: **Yes**; Round-2dp: No | 19.51M DKK / 8.66 bps | All 21 in band | **Stated pin:** `prompt.txt` ("in basis points of 2027 cleared DKK volume") & `KPR-AML-2027` Sec 2.1 (descending unrounded bps; gross DKK tie-break only) |

Also verified: Wrong Approach 2 (direct raw archive rates across all 3 channels) files `KOL-SYD (52.88), ROS-SJL (41.16), CPH-MTR (39.07)` and is ruled out by `KPR-AML-2027` Sections 3.1, 3.2, 3.3, 4.1 plus F1, F2, and F3.

### 3. Convention Check (Part B Step 5)

Every deciding rule was searched both ways across `prompt.txt` and all 17 inputs; zero unstated or contradicted deciding rules were found:
- **7-hub commercial perimeter & distractor exclusion:** `stated` (`KPR-AML-2027` Sec 1.3).
- **1-to-1 legacy hub crosswalk & primary-key deduplication:** `stated` (`KPR-AML-2027` Sec 1.4, Sec 1.5; `hub_code_crosswalk`).
- **`APPROVED_2027` supersession of `DRAFT_2026`:** `stated` (`KPR-AML-2027` Sec 2.2; `clearing_hub_crosswalk_and_2027_plan.xlsx`).
- **3-hub cap, descending unrounded bps ranking, gross-DKK tie-break, disjoint sum `Ch1+Ch2+Ch3`:** `stated` (`prompt.txt`; `KPR-AML-2027` Sec 2.1).
- **Channel 1 regime-stratified capture-recapture under 2027 90-day freeze schedule:** `stated` estimand (`KPR-AML-2027` Sec 3.1, Sec 4.1) + `forced` by data identity F1 (`0.5198` pooled vs `0.1409` freeze overlap collapse).
- **Channel 2 post-sunset competing-risks over 120 business days:** `stated` estimand (`KPR-AML-2027` Sec 3.2, Table 1, Sec 4.1: permanent clawback sunset 31 Dec 2026) + `forced` by data identity F2 (`+1.4940` duration-dependent fraud contrast).
- **Channel 3 continuous-time active `ILLICIT_MULE` occupancy with state-dependent arrivals:** `stated` estimand (`KPR-AML-2027` Sec 3.3, Sec 4.1: continuous active time share over `ACTIVE_2024_2026`) + `forced` by data identity F3 (`+0.4962` 90-day arrival contrast).

### 4. Prompt-Instruction Replay & Gate E on Pass 4 `prompt.txt`

1. **"Where across Kattegat PayRail's regional clearing hubs should Internal Audit place three mandatory 2027 onsite AML and fraud examinations, or none if projected exposure is zero, from clearing archives closed 31 December 2026?"**
   - Literal solver: identifies the 7 commercial instant-rail regional hubs in `KPR-AML-2027` Sec 1.3, uses archives closed 31 Dec 2026 inclusive (Sec 1.2), applies the 3-hub capacity cap (or none if all zero, Sec 2.1), and commits to `ODE-FYN`, `AAR-OST`, `ESB-VST`.
   - Dropping `"Rank hubs..."` from `prompt.txt` creates **zero ambiguity**: sentence 2 binds `under KPR-AML-2027`, and `KPR_AML_2027_audit_standard.pdf` Sec 2.1 explicitly pins descending unrounded bps ranking with gross-DKK tie-break, while Sec 4.2(a) explicitly pins `rank` in the triage CSV.
2. **"Because the audit portal only loads a CSV, estimate each hub's projected 2027 unmitigated illicit exposure in basis points of 2027 cleared DKK volume, broken down by risk channel under KPR-AML-2027."**
   - Literal solver: binds all definitions, perimeters, horizons (`120-business-day`), post-sunset clawback removal (31 Dec 2026), `APPROVED_2027` supersession, Section 4.1 precision standard, and Section 4.2 CSV layout directly from `KPR_AML_2027_audit_standard.pdf` with zero unpinned forks and zero method-leakage.
3. **"Support the figures with a workbook for audit verification and a short deck for the 1 January 2027 cutover review."**
   - Literal solver: produces the coordinated audit verification workbook (`KPR-AML-2027` Sec 4.2(b)) and cutover review deck (Sec 4.2(c)). Exact match to `submission.md`.
4. **"Show how close the first hub left off the schedule comes to the cutoff."**
   - Literal solver: computes the gap between the cutoff (`#3 ESB-VST`, `55.16 bps`) and the first hub left off the 3-hub schedule (`#4 ROS-SJL`, `46.50 bps`) in the stated ranking unit (`bps`), obtaining `8.66 bps` (`8.6604` unrounded; `ROS-SJL` is `8.66 bps` or `15.7%` below the cutoff).
   - Literal reading is unambiguous (the prompt and Sec 2.1 fix the ranking metric in bps and fixed 3-hub capacity). Author's answer computes `8.66 bps` in `Combine` step 3 (`55.16 - 46.50`), so there is zero departure in the math, but `submission.md` must surface this figure and its valid-route band in `Final recommendation` and `Answers to the supplementary questions` (see Fix below).

### 5. Literal Population Check, Margin, Reproducibility, Anomalies, and Giveaways

- **Literal population check:** Pricing the exact population literally named by `prompt.txt` and `KPR-AML-2027` (all 7 commercial instant-rail hubs, full closed archive through 31 Dec 2026 inclusive, confirmed structuring episodes including dwell-skipped `b5`, matured 2023-2026 disputes, `ACTIVE_2024_2026` 31,500-wallet panel, `APPROVED_2027` volumes/counts/schedule) reproduces the exact golden call `ODE-FYN, AAR-OST, ESB-VST` and every golden figure to 0.00 bps.
- **Margin:** Golden `#3 - #4` margin = `8.66 bps` (`ESB-VST 55.16` vs `ROS-SJL 46.50`). Across all 64 core Cartesian variants (`3.92 to 9.92 bps`) and all 128 valid-route combinations (`4 Ch1 x 8 Ch2 x 4 Ch3`, `3.87 to 9.92 bps`), **0 combinations flip the Top-3 call** and `#4` is `ROS-SJL` in 128/128 combinations. Margin is wide and clean (`2.75x` max single-hub deviation, `2.03x` max 64-grid hub spread).
- **Reproducibility / seeds:** Channel 1 (closed-form MLE) and Channel 2 (strictly concave 1D profile Weibull MLE + deterministic quadrature) have zero randomness. Channel 3 4-parameter MMPP L-BFGS-B optimization was tested across 5 distinct random initializations per hub (35 runs total): all 35 converged (`success = True`) to the identical global MLE (`max |delta pi1| = 5.31e-7`, 0.00 bps variation). No stochastic step exists.
- **Data anomalies & Giveaways / Gate B vocabulary:** All duplicates (`663` TM, `347` FIU, `518` APP, `1,417` pKYC review rows) are exact retransmissions with zero attribute conflicts. Full-pack grep across all 17 files confirms zero giveaways, zero method vocabulary leaks (`MMPP`, `Weibull`, `Chapman`, `Aalen-Johansen`, `Nelson-Aalen`, `falsification` = 0 hits), and 100% grounding of every operational term in `Final recommendation` (`KPR-AML-2027`, all 7 hub codes, `MANDATORY_ONSITE_EXAM`, `ROUTINE_MONITORING`, `PILOT_BILATERAL_CLAWBACK`, `STATUTORY_CLOSE_FREEZE`, `CONFIRMED_AML_STRUCTURING`, `ILLICIT_MULE`, `ACTIVE_2024_2026`).

---

## Fix

- **Where:** `solution` (`task38/submission.md` only). `prompt`: `none`. `input_files`: `none`.
- **Exact change in `task38/submission.md`:**
  1. In `Final recommendation`, add one sentence stating the three scheduled hubs' total projected 2027 exposure and the exact cutoff gap for the first hub left off the schedule: `"Total projected 2027 unmitigated illicit exposure ranks ODE-FYN #1 (57.34 bps), AAR-OST #2 (56.15 bps), and ESB-VST #3 (55.16 bps), placing the first hub left off the schedule (#4 ROS-SJL at 46.50 bps) 8.66 bps below the three-hub examination cutoff (admissible valid-route band 3.87 to 9.92 bps; 7.10 to 9.88 bps across single-step valid routes)."`
  2. In `Answers to the supplementary questions` under `kattegat_aml_triage_2027.csv`, add item `4.` listing all seven hubs' total projected 2027 unmitigated illicit exposure (bps), rank, examination status, and the explicit cutoff margin (`#3 ESB-VST 55.16 bps minus #4 ROS-SJL 46.50 bps = 8.66 bps`, admissible valid-route band `3.87 to 9.92 bps`, with `#4 = ROS-SJL` invariant across all 128 valid-route combinations; seven-hub total bands across valid routes: `ODE-FYN 55.59 to 58.07`, `AAR-OST 53.33 to 57.71`, `ESB-VST 54.36 to 56.50`, `ROS-SJL 45.03 to 49.65`, `KOL-SYD 40.21 to 42.36`, `CPH-MTR 38.34 to 41.98`, `AAL-NRD 27.11 to 29.66 bps`).
  3. (Optional hygiene polish in `Alternatives` Valid Route 4): note that Log-normal cause-specific MLE (`CPH-MTR 14.52`, `ODE-FYN 12.22 bps`) is ruled out by log-likelihood/AIC (`Delta AIC = +1,125` worse than Weibull across all 7 hubs because its hump-shaped hazard contradicts both monotonic hazard shapes) while still preserving the exact Top-3 call `ODE-FYN, AAR-OST, ESB-VST`.
