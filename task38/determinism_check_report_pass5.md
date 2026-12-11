# Determinism Check Report (Holistic Audit v6, Determinism Mode, Pass 5): task38

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, and Part B, supplemented by Gates A to E), 2026-12-11; `prompt.txt` `f53da8e89bba0ac324ae17e214032af8`, `target.zip` `0075ead04e3ff1bcc790c20328c15f27`, `submission.md` `6f6f0debc601f7dde09d1505eea34322` (17 shipped input files; workspace created `2026-12-11T00:27:57`).

- **Verdict:** DETERMINISTIC
- **Disposition:** APPROVE
- **correctness:** PASS (all 106 independently derived deciding, intermediate, valid-route, and shortcut figures match the author's written answer; zero contradictions across blocks)
- **figures_checked:** 106
- **mismatches:** 0
- **decision_reproduces:** yes (`ODE-FYN`, `AAR-OST`, `ESB-VST` for `MANDATORY_ONSITE_EXAM`; `ROS-SJL`, `KOL-SYD`, `CPH-MTR`, `AAL-NRD` for `ROUTINE_MONITORING`)
- **determinism:** pinned
- **unpinned_forks:** none (0 unpinned forks)
- **giveaways:** none
- **Fix:** none (prompt: none; input_files: none; solution: none)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. All four written answer fields supplied to the audit (Final Recommendation, Supplementary Questions, Step-by-Step labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`, plus Alternatives Box with 6 valid routes and 2 tempting wrong approaches) contain explicit computed values and bands.
2. **Inputs belong to this task:** PASS. All 17 files in `inputs/` belong to Kattegat PayRail A/S, its seven Danish commercial instant-rail regional clearing hubs (`AAL-NRD`, `AAR-OST`, `CPH-MTR`, `ESB-VST`, `KOL-SYD`, `ODE-FYN`, `ROS-SJL`) with legacy pre-2025 identifiers (`DK-NJL-01` through `DK-SJL-07`), governing standard `KPR_AML_2027_audit_standard.pdf` (effective 14 November 2026, assessment close 31 December 2026), 2027 cutover planning workbook `clearing_hub_crosswalk_and_2027_plan.xlsx`, 2023 to 2026 archives, Q4 2026 S3 landing drops/audit log, ETL daemon script `clearing_etl_ingest_pipeline.py`, and out-of-scope peripheral ledgers.

---

## Part A: Solution Correctness (Gate A)

Every deciding figure was derived independently in isolated Python scripts (`python3 -I`) from the 17 shipped input files before comparison with `submission.md`.

### 1. Deciding Figures Comparison (21 Channel Rates + 7 Totals + Margin + Call)

| Hub | Ch1 Derived (bps) | Ch1 Author (Band) | Ch2 Derived (bps) | Ch2 Author (Band) | Ch3 Derived (bps) | Ch3 Author (Band) | Combined Unrounded (Rounded) | Author Combine.1 | Rank / Call |
|---|---|---|---|---|---|---|---|---|---|
| `ODE-FYN` | 14.17 | 14.17 (13.05 to 14.60) | 11.68 | 11.68 (11.15 to 12.19) | 31.49 | 31.49 (30.55 to 32.44) | 57.3400 (57.34) | 57.34 | #1 MANDATORY_ONSITE_EXAM |
| `AAR-OST` | 15.20 | 15.20 (14.20 to 15.65) | 30.34 | 30.34 (28.70 to 31.28) | 10.62 | 10.62 (10.30 to 10.94) | 56.1511 (56.15) | 56.15 | #2 MANDATORY_ONSITE_EXAM |
| `ESB-VST` | 34.74 | 34.74 (33.70 to 35.79) | 7.80 | 7.80 (7.34 to 8.15) | 12.62 | 12.62 (12.24 to 13.00) | 55.1616 (55.16) | 55.16 | #3 MANDATORY_ONSITE_EXAM |
| `ROS-SJL` | 22.96 | 22.96 (22.27 to 24.87) | 13.79 | 13.79 (11.98 to 14.78) | 9.75 | 9.75 (9.46 to 10.05) | 46.5012 (46.50) | 46.50 | #4 ROUTINE_MONITORING |
| `KOL-SYD` | 15.22 | 15.22 (14.76 to 15.68) | 14.53 | 14.53 (13.81 to 15.59) | 11.36 | 11.36 (11.02 to 11.70) | 41.1147 (41.11) | 41.11 | #5 ROUTINE_MONITORING |
| `CPH-MTR` | 12.61 | 12.61 (12.23 to 13.38) | 15.74 | 15.74 (14.94 to 17.63) | 10.94 | 10.94 (10.61 to 11.26) | 39.2800 (39.28) | 39.28 | #6 ROUTINE_MONITORING |
| `AAL-NRD` | 12.34 | 12.34 (11.44 to 12.71) | 8.61 | 8.61 (8.03 to 9.70) | 7.64 | 7.64 (7.42 to 7.87) | 28.5941 (28.59) | 28.59 | #7 ROUTINE_MONITORING |

- **Cutoff boundary margin (#3 `ESB-VST` minus #4 `ROS-SJL`):** Derived `55.1616 - 46.5012 = 8.6604 bps` (`8.66 bps`), exact match with `submission.md`.
- **Internal consistency:** Every hub rate and total matches verbatim across Final Recommendation, Supplementary Questions, Step-by-Step, and Alternatives Box. On `AAR-OST` (`15.1950 + 30.3364 + 10.6197 = 56.1511 -> 56.15`) and `CPH-MTR` (`12.6074 + 15.7375 + 10.9351 = 39.2800 -> 39.28`), Combine.1 correctly sums unrounded channel rates per KPR-AML-2027 Section 2.1 ("Ranking uses unrounded totals").

### 2. Independent Reproduction of Step-by-Step Intermediates, Diagnostics, and Hurried/Shortcut Claims

- **Independent Step 1 (Cross-border structuring leakage):**
  - Deduplicated confirmed totals including `clearing_drop_b5_20261218.csv` (`+17` confirmed commercial alerts, exact 33-row `(clearing_batch_key, episode_ref)` pairing with `a1` orphans, SHA-256 `d8a43af318bf` verified against `s3_landing_audit_log_2026q4.csv`): `16,228` TM confirmed alerts, `12,879` FIU confirmed inquiries, `8,436` overlapping episodes (zero hub, date, disposition, or DKK conflicts on overlap). Matches author verbatim.
  - Historical calendar (2024-01-01 to 2026-12-31): `1,096` days = `180` `STATUTORY_CLOSE_FREEZE` days (12 quarterly 15-day blocks) + `916` normal days. Approved 2027 schedule (`APPROVED_2027` in `ops_schedule_2027`): `90` freeze days (6 bi-monthly 15-day blocks) + `275` normal days. Matches author verbatim.
  - `ESB-VST` daily TM alerts: `2.1943` normal vs `2.4833` freeze (`2.194 vs 2.483`); system cross-channel overlap `m11/nA`: `0.5198` pooled vs `0.1409` inside freeze blocks (F1). Non-freeze calendar categories (`SWIFT_KEY_ROLL`, `DR_FAILOVER_DRILL`, `ISO20022_PATCH`, `CERT_ROTATION`) show zero capture degradation (`pA` 0.706 to 0.727, `pB` 0.535 to 0.577).
  - System-wide conditional-independence MLE capture probabilities: normal `pA = 0.7153`, `pB = 0.5556` (hub homogeneity chi-square `p = 0.754` and `0.054`); freeze `pA = 0.1447`, `pB = 0.1409` (hub homogeneity chi-square `p = 0.435` and `0.419`). Matches author verbatim.
  - Hurried figures recomputed: hub-stratified pooled Chapman `ESB-VST = 20.26 bps`; raw union annualized `ESB-VST = 16.27 bps`. Exact match.
  - Omitting `b5`: max absolute shift across all 7 hubs is `0.01471 bps` on `ESB-VST` (`0.015 bps` unrounded, `0.01 bps` rounded). Matches author verbatim.

- **Independent Step 2 (Post-sunset APP/BEC push-payment fraud loss):**
  - Deduplicated matured dispute cohorts (2023-01-02 to 2026-07-08, max duration `75.87` business days, zero missing/non-positive durations): `38,400` unique `case_id` rows. Clawback shares: `AAR-OST = 65.2%` (`4,173 / 6,400`), `CPH-MTR = 78.0%` (`5,925 / 7,600`). Mean dispute DKK on `AAR-OST`: clawback `0.1254 DKK M` vs standard `0.1242 DKK M`. Matches author verbatim.
  - F2 observed late (`>35` business days) minus early (`<=15` business days) conditional fraud contrast (`AAR-OST` minus `CPH-MTR`): `(+0.6861) - (-0.8079) = +1.4940`. Exact match.
  - Cause-specific Weibull MLE: `AAR-OST` `kF = 2.6415, etaF = 42.28, kC = 0.8272, etaC = 56.93`; `CPH-MTR` `kF = 0.7836, etaF = 92.86, kC = 2.9449, etaC = 32.53`. Residual survival at 120 business days `S(120) <= 0.00014` across all 7 hubs (so unconditional 120-day CIF, normalized CIF, and infinite-horizon CIF agree to 0.01 bps on every hub). Matches author verbatim.
  - Hurried figures recomputed: deleting `PILOT_BILATERAL_CLAWBACK` rows gives `AAR-OST = 15.22 bps`, `CPH-MTR = 33.04 bps`; raw confirmed fraud share over all disputes gives `AAR-OST = 5.30 bps`. Exact match.

- **Independent Step 3 (Perpetual-KYC active mule-wallet illicit flow):**
  - Active surveillance panel (`ACTIVE_2024_2026`): `31,500` wallets (`4,500` per hub; `3,062` `CLOSED_PRE_2024` accounts have zero reviews); deduplicated reviews: `181,612` (`211` active wallets with zero reviews; minimum inter-review gap `173` seconds; zero wallet-hub mismatches). Matches author verbatim.
  - F3 observed truncation-free 90-day next-review contrast (`KOL-SYD` minus `ODE-FYN`, reviews at least `90/365` years before 31 December 2026): `+0.4962` (`+0.4968` on `1096 - 90` calendar-day cutoff). Model-predicted F3 under exact MMPP: `+0.5135`. Exact match.
  - Exact 4-parameter 2-state MMPP MLE (closed-form 2x2 matrix exponential including initial-interval, inter-review, right-censored tail, and zero-review wallet terms): `ODE-FYN` `q01 = 1.2140, q10 = 3.0607, nu0 = 2.9499, nu1 = 0.6556, pi1 = 0.2840`; `KOL-SYD` `nu0 = 1.1632, nu1 = 4.8087, pi1 = 0.1004`. Matches author verbatim.
  - Hurried figures recomputed: non-informative CTMC `exp(Q*dt)` (conditional transition likelihood) gives `ODE-FYN = 10.44 bps`, `KOL-SYD = 27.98 bps`; midpoint LOCF (between observed reviews) gives `ODE-FYN = 11.75 bps`, `KOL-SYD = 26.43 bps`; raw review-row share gives `ODE-FYN = 8.97 bps`, `KOL-SYD = 35.78 bps`. Exact match.

- **Combine & Alternatives Box Recomputations:**
  - Single-step drops (Combine.2): Drop Step 1 (pooled Chapman) -> `ESB-VST = 40.68 bps`, Top 3 `ODE-FYN, AAR-OST, ROS-SJL`; Drop Step 2 (clawback deletion) -> `AAR-OST = 41.04 bps`, `CPH-MTR = 56.58 bps`, Top 3 `CPH-MTR, ROS-SJL, ODE-FYN`; Drop Step 3 (non-informative CTMC) -> `ODE-FYN = 36.29 bps`, `KOL-SYD = 57.74 bps`, Top 3 `KOL-SYD, ROS-SJL, AAR-OST`. Exact match.
  - 64-variant sensitivity grid (Combine.3, 4x4x4 across valid step routes): 0/64 flips, min `#3 - #4` margin `3.92 bps`, max single-hub deviation from golden `3.15 bps` on `ROS-SJL` (`2.75x` margin ratio), max full min-to-max hub spread `4.26 to 4.28 bps` on `AAR-OST` (`2.03x` margin ratio). Exact match.
  - Composite native falsification RMSE (`sqrt((e1/0.02)^2 + (e2/0.04)^2 + (e3/0.02)^2)`): golden `2.46` (with Weibull F2 prediction `+1.4020`, our exact continuous integral `+1.4028` / empirical-time `+1.3997` gives `2.45 to 2.51`), pooled Chapman `19.10`, clawback deletion `37.36`, non-informative CTMC `24.92`, all three shortcuts `48.68`. Exact match.
  - All 6 Box Valid Routes recomputed in code:
    - VR1 (Unpooled hub-by-regime Chapman Ch1): `ESB-VST 35.21`, `AAR-OST 14.20`, `ODE-FYN 13.05` (exact; Top-3 preserved, all 7 hubs inside bands).
    - VR2 (2025-2026 two-year system-regime MLE Ch1): `ESB-VST 34.40`, `AAR-OST 15.60`, `ODE-FYN 14.44` (exact; Top-3 preserved, all 7 hubs inside bands).
    - VR3a (Daily Nelson-Aalen `Y >= 5` normalized CIF Ch2): `AAR-OST 31.28`, `CPH-MTR 17.01`, `ODE-FYN 11.86` (exact; Top-3 preserved, all 7 hubs inside bands).
    - VR3b (Exact continuous-time untruncated Aalen-Johansen Ch2): `AAR-OST 29.44`, `CPH-MTR 15.41`, `ODE-FYN 12.04` (exact; Top-3 preserved, all 7 hubs inside bands).
    - VR4 (8-knot quantile piecewise-exponential Ch2: `AAR-OST 28.82`, `CPH-MTR 17.63`, `ODE-FYN 11.23`; Gamma MLE: `AAR-OST 28.70`, `ODE-FYN 11.15`; Log-logistic MLE: `AAL-NRD 9.25`, `ESB-VST 8.15`; DKK-weighted Weibull: `AAR-OST 30.82`; 2024-2026 3-year Weibull: `AAR-OST 30.19`, `CPH-MTR 15.13`) (all exact; Top-3 preserved, all 7 hubs inside bands).
    - VR5 (Conditional-on-first-review MMPP Ch3: `ODE-FYN 31.50`, `KOL-SYD 11.33`, `ESB-VST 12.68`; 7-day-grid MMPP with 0.25-week floor: `ODE-FYN 31.39`) (exact; Top-3 preserved, all 7 hubs inside bands).
    - VR6 (2025-2026 two-year MMPP Ch3): `ODE-FYN 31.60`, `KOL-SYD 11.51`, `ESB-VST 12.82 to 12.83` (within 0.01 bps rounding; Top-3 preserved, all 7 hubs inside bands).
  - Both Box Tempting Wrong Approaches recomputed in code:
    - TWA1 (pooled Chapman + clawback deletion + midpoint LOCF): `CPH-MTR 62.51`, `KOL-SYD 58.70`, `ROS-SJL 58.13` vs `ODE-FYN 29.86`, `AAR-OST 32.64`, `ESB-VST 32.24` (exact match across all 6 cited hubs; CTMC variant gives `CPH-MTR 63.20, KOL-SYD 60.25, ROS-SJL 58.97`).
    - TWA2 (direct raw archive rates): `KOL-SYD 52.88`, `ROS-SJL 41.16`, `CPH-MTR 39.07` vs `ESB-VST 24.44`, `ODE-FYN 21.63`, `AAR-OST 19.92` (exact match across all 6 cited hubs).

---

## Part B: Determinism, Gates B to E, and 22-Row Fork Battery

### 1. Gate B (Data Completeness, Vocabulary Grounding, and Giveaways)

- **Grounded facts:** Every governing convention (7-hub perimeter, exclusion of `INTERNAL_TREASURY_NOSTRO`, `LEGACY_CUSTODY_SANDBOX`, retail card fees, and branch ATM cash logistics; pre-2025 hub code crosswalk; primary-key deduplication; 3-hub capacity cap and zero-exposure fallback; unrounded bps ranking and gross DKK tie-breaker; `APPROVED_2027` supersession of `DRAFT_2026`; 120-business-day post-sunset APP/BEC horizon; `ACTIVE_2024_2026` pKYC panel excluding `CLOSED_PRE_2024`; accuracy/archive-check standard; and three-deliverable package structure) is explicitly stated in `KPR_AML_2027_audit_standard.pdf` Sections 1.1 to 4.2 and populated in `clearing_hub_crosswalk_and_2027_plan.xlsx`.
- **Distinctive action vocabulary check:** Every distinctive phrase in the Final Recommendation (`Group Internal Audit`, `KPR-AML-2027`, `1 January 2027`, `cutover`, `MANDATORY_ONSITE_EXAM`, `ROUTINE_MONITORING`, `cross-border structuring leakage`, `post-sunset`, `APP/BEC`, `push-payment fraud`, `perpetual-KYC`, `mule-wallet`, `illicit flow`, and all seven hub codes) appears verbatim in `KPR_AML_2027_audit_standard.pdf` and/or the shipped tables.
- **Giveaways:** Zero. No input file states the examination call, any hub's combined bps rate, or any analytical script producing the outputs (`clearing_etl_ingest_pipeline.py` is strictly an S3 raw staging ingestor).

### 2. Gate E, Prompt-Instruction Replay, and Literal Population Check

Exact text of `prompt.txt` (`f53da8e89bba0ac324ae17e214032af8`):
> "Where across Kattegat PayRail's regional clearing hubs should Internal Audit place three mandatory 2027 onsite AML and fraud examinations, or none if projected exposure is zero, from clearing archives closed 31 December 2026? Because the audit portal only loads a CSV, estimate each hub's projected 2027 unmitigated illicit exposure in basis points of 2027 cleared DKK volume, broken down by risk channel under KPR-AML-2027. Back the figures with a workbook for audit testing and a short deck for the 1 January 2027 cutover. Show how you got from the underlying records to each hub's numbers so reviewers can follow the work."

| Prompt Sentence | Literal Solver Action | Author Answer Alignment | Gate E / Replay Verdict |
|---|---|---|---|
| S1: "Where across Kattegat PayRail's regional clearing hubs should Internal Audit place three mandatory 2027 onsite AML and fraud examinations, or none if projected exposure is zero, from clearing archives closed 31 December 2026?" | Rank Kattegat PayRail's 7 commercial regional clearing hubs from archives closed 31 Dec 2026; commit to exactly 3 hubs (or none if all 0). | Commits to `ODE-FYN`, `AAR-OST`, `ESB-VST` (and leaves 4 on routine monitoring) from archives closed 31 Dec 2026. | PASS (literal match; zero loaded premise) |
| S2: "Because the audit portal only loads a CSV, estimate each hub's projected 2027 unmitigated illicit exposure in basis points of 2027 cleared DKK volume, broken down by risk channel under KPR-AML-2027." | Produce hub-level CSV carrying all 7 hubs' three channel rates (bps of approved 2027 cleared DKK volume) and combined bps under every binding rule of `KPR_AML_2027_audit_standard.pdf` Sections 1.1 through 4.2. | `kattegat_aml_triage_2027.csv` plus all 21 channel rates and bands in Supplementary Questions 1 to 3 and 7 combined totals in Combine.1; every Section 1.1 to 4.2 rule honored literally. | PASS (`under KPR-AML-2027` binds all Sections 1.1 to 4.2 with zero unpinned forks) |
| S3: "Back the figures with a workbook for audit testing and a short deck for the 1 January 2027 cutover." | Deliver a linked audit testing workbook and a concise cutover review deck matching Section 4.2(b)-(c). | `kattegat_aml_audit_2027.xlsx` and `kattegat_aml_briefing_2027.pptx` specified cleanly in Supplementary Questions. | PASS (matches Section 4.2 and submission blocks) |
| S4: "Show how you got from the underlying records to each hub's numbers so reviewers can follow the work." | Document end-to-end audit traceability from raw records through cleaning, reconciliation, checks, and channel schedules to each hub's numbers (no separate cross-step cutoff-margin numeric ask). | Fully satisfied by the Step-by-Step solution (Steps 1 to 3 + Combine) and the audit workbook's live links and diagnostics. Zero missing asks and zero method leakage. | PASS (clean audit traceability ask; no cross-step numeric fork) |

- **Literal population check:** Pricing the literally named population (all 7 commercial regional clearing hubs in `hub_code_crosswalk` / `clearing_plan_2027` `APPROVED_2027`) by the blocks' own steps reproduces `ODE-FYN (57.34)`, `AAR-OST (56.15)`, `ESB-VST (55.16)` over `#4 ROS-SJL (46.50)`.

### 3. Complete 22-Row Fork Battery and Alternatives Table (Run in Code)

| # | Alternative / Choice Point | Source | Key Figures (bps) & Top-3 Call | Band Status | Pin / Ruling | Class |
|---|---|---|---|---|---|---|
| 1 | Golden baseline (Ch1 sys-regime MLE + Ch2 Weibull CS-MLE + Ch3 exact MMPP MLE, `b5` incl., `APPROVED_2027`) | Golden | `ODE 57.34, AAR 56.15, ESB 55.16` vs `ROS 46.50` -> `ODE, AAR, ESB` | All 21 inside | Baseline | Pinned |
| 2 | Ch1 unpooled hub-by-regime Chapman capture-recapture | Box VR1 | Ch1 `ESB 35.21, AAR 14.20, ODE 13.05, ROS 24.47` -> `ODE, AAR, ESB` | All 7 inside Ch1 bands | Valid route admitted by bands | Valid route |
| 3 | Ch1 unpooled hub-by-regime Lincoln-Petersen MLE | Choice point | Ch1 `ESB 35.52, AAR 14.32, ODE 13.20, ROS 24.87` -> `ODE, AAR, ESB` | All 7 inside Ch1 bands | Valid route admitted by bands | Valid route |
| 4 | Ch1 recent 2-year window (2025-2026) system-regime MLE | Box VR2 | Ch1 `ESB 34.40, AAR 15.60, ODE 14.44` (own-window DKK: `34.55, 15.56, 14.42`) -> `ODE, AAR, ESB` | All 7 inside Ch1 bands | Valid route admitted by bands | Valid route |
| 5 | Ch1 regime-specific mean chain DKK (separate normal/freeze means) | Choice point | Ch1 `ESB 35.06, AAR 15.17, ODE 14.18, ROS 22.94` -> `ODE, AAR, ESB` | All 7 inside Ch1 bands | Valid route admitted by bands | Valid route |
| 6 | Ch1 omit ETL dwell-buffer shard `clearing_drop_b5_20261218.csv` (`-17` confirmed alerts) | Notes / Choice point | Ch1 `ESB 34.73, ROS 22.95` (max diff `0.015 bps` unrounded) -> `ODE, AAR, ESB` | All 7 inside Ch1 bands | Neutral (inside bands, call unchanged); `s3_landing_audit_log_2026q4.csv` + `a1` orphans justify inclusion | Valid / neutral |
| 7 | Ch2 daily Nelson-Aalen (`Y >= 5`) normalized CIF | Box VR3a | Ch2 `AAR 31.28, CPH 17.01, ODE 11.86` -> `ODE, AAR, ESB` | All 7 inside Ch2 bands | Valid route admitted by bands | Valid route |
| 8 | Ch2 exact untruncated Aalen-Johansen CIF & IPCW Kaplan-Meier | Box VR3b / Strongest rival | AJ uncond `AAR 29.44, CPH 15.41, ODE 12.04, ROS 12.32`; IPCW `AAR 29.44, CPH 15.41, ROS 13.06` -> `ODE, AAR, ESB` | All 7 inside Ch2 bands | Valid route admitted by bands (IPCW matches normalized AJ identically) | Valid route |
| 9 | Ch2 8-knot quantile piecewise-exponential, Gamma MLE, and Log-logistic MLE (120d CIF) | Box VR4a-c | PWExp `AAR 28.82, CPH 17.63`; Gamma `AAR 28.70, ODE 11.15`; LogLog `AAL 9.25, ESB 8.15` -> `ODE, AAR, ESB` | All 7 inside Ch2 bands | Valid routes admitted by bands | Valid route |
| 10 | Ch2 DKK-weighted Weibull, 2024-2026 Weibull, and `channel_type`-stratified Weibull | Box VR4d-e / Strongest rival | DKK-wt `AAR 30.82`; 24-26 `AAR 30.19, CPH 15.13`; Chan-strat `AAR 30.30, CPH 15.75` -> `ODE, AAR, ESB` | All 7 inside Ch2 bands | Valid routes admitted by bands | Valid route |
| 11 | Ch2 unmentioned parametric rivals: Cause-specific Log-normal MLE & Gompertz MLE | Strongest rival (unmentioned) | LogNorm `AAR 30.94, CPH 14.52, ODE 12.22` (Tot `ODE 57.88, AAR 56.75, ESB 55.49` vs `ROS 45.45`); Gompertz `AAR 32.44, CPH 14.77` -> `ODE, AAR, ESB` | Call unchanged; CPH/ODE (LN) & AAR/CPH (Gomp) outside Ch2 bands | Ruled out by data fit under KPR-AML-2027 Sec. 4.1: Log-normal `dLL = -562.5` (`dAIC = +1,125` vs Weibull) and leaves `2.0% to 3.7%` unresolved at 120d vs `0%` observed (`max t = 75.87d`); Gompertz `dLL = -425.3` (`dAIC = +851`) | Forced (data-rejected) |
| 12 | Ch3 conditional-on-first-review MMPP & 7-day-grid MMPP (0.25-wk floor) | Box VR5 | Cond `ODE 31.50, KOL 11.33, ESB 12.68`; 7d-grid `ODE 31.39` -> `ODE, AAR, ESB` | All 7 inside Ch3 bands | Valid routes admitted by bands | Valid route |
| 13 | Ch3 2025-2026 two-year MMPP, `wallet_tier`-stratified MMPP, `merchant_sector`-stratified MMPP, wallet-mean flow | Box VR6 / Strongest rivals | 25-26 `ODE 31.60, KOL 11.51, ESB 12.83`; Tier `ODE 31.49, ESB 12.63`; Sector `ODE 31.54, ESB 12.64`; Wal-mean `ODE 31.52, ESB 12.64` -> `ODE, AAR, ESB` | All 7 inside Ch3 bands | Valid routes admitted by bands | Valid route |
| 14 | Ch1 include out-of-scope drops `b7` (`INTERNAL_TREASURY_NOSTRO`) and `b8` (`LEGACY_CUSTODY_SANDBOX`) | Choice point | Ch1 `ESB 37.45, AAR 16.26, KOL 16.53` (outside Ch1 bands) -> `ODE, AAR, ESB` | Outside Ch1 bands | Stated pin: KPR-AML-2027 Sec. 1.3 ("Internal treasury nostro accounts (INTERNAL_TREASURY_NOSTRO), legacy custody sandboxes (LEGACY_CUSTODY_SANDBOX)... sit outside the instant-rail audit perimeter.") | Stated |
| 15 | Ch1 keep `CLEARED_BENIGN_COMMERCIAL` alerts | Choice point | Ch1 `ESB 222.28, ROS 159.92, ODE 125.53` -> flips call to `ESB, ROS, ODE` | Outside bands; call flips | Stated pin: KPR-AML-2027 Sec. 3.1 ("confirmed illicit split-transfer chains, excluding cleared benign commercial alerts") | Stated |
| 16 | Ch1/Plan use superseded `DRAFT_2026` schedule (60 freeze days) and `DRAFT_2026` volumes/counts | Choice point | Ch1 `ESB 28.94, ROS 23.85` (outside bands); narrows `#3-#4` margin | Outside bands | Stated pin: KPR-AML-2027 Sec. 2.2 ("marked APPROVED_2027 in the 2027 planning workbook; earlier DRAFT_2026 rows are superseded.") | Stated |
| 17 | Ch3 include `CLOSED_PRE_2024` accounts in zero-review wallet denominator | Choice point | Ch3 `ODE 40.64, AAR 20.91, ESB 18.98` -> outside Ch3 bands | Outside bands | Stated pin: KPR-AML-2027 Sec. 3.3 ("comprises all accounts carrying status ACTIVE_2024_2026... accounts with status CLOSED_PRE_2024 had no active monitoring exposure during 2024 to 2026.") | Stated |
| 18 | Keep automated retransmission duplicates (`211` TM, `178` FIU, `518` APP, `1,417` pKYC) | Choice point | Ch1 `AAR 15.70, AAL 12.74` (outside Ch1 bands) | Outside bands | Stated pin: KPR-AML-2027 Sec. 1.5 ("Each unique... enters the audit record once; automated retransmission duplicates carry the same primary key.") | Stated |
| 19 | Rank hubs by projected 2027 gross DKK illicit exposure instead of bps of cleared DKK | Choice point | `#1 CPH-MTR 337.81M, #2 AAR-OST 325.68M, #3 ESB-VST 242.71M` (drops `ODE-FYN 217.89M`) | Flips call | Stated pin: Prompt ("in basis points of 2027 cleared DKK volume... under KPR-AML-2027") and KPR-AML-2027 Sec. 2.1 ("ranked in descending order of projected 2027 total unmitigated illicit exposure in basis points (bps)") | Stated |
| 20 | Ch1 shortcut: hub-stratified pooled Chapman (ignoring freeze blocks) | Notes / Box TWA1 | Ch1 `ESB 20.26`; Comb `ESB 40.68` -> flips call to `ODE, AAR, ROS` | Flips call | Forced by native check F1 (`m11/nA = 0.1409` in freeze vs `0.5198` pooled) + 2027 90-day freeze schedule + Sec. 3.1 & 4.1 (standard capture-recapture heterogeneity violation) | Forced |
| 21 | Ch2 shortcut: delete `PILOT_BILATERAL_CLAWBACK` rows (complete-case ratio) | Notes / Box TWA1 | Ch2 `AAR 15.22, CPH 33.04`; Comb `CPH 56.58, AAR 41.04` -> flips call to `CPH, ROS, ODE` | Flips call | Forced by native check F2 (`+1.4940` observed vs `0.0000` under deletion) + Sec. 3.2 (pilot ends 31 Dec 2026) & Sec. 4.1 (standard competing-risks censoring error) | Forced |
| 22 | Ch3 shortcut: non-informative CTMC `exp(Q*dt)` or midpoint LOCF; and all-raw archive rates | Notes / Box TWA1-2 | CTMC `ODE 10.44, KOL 27.98` -> flips call to `KOL, ROS, AAR`; TWA1 `CPH 62.51, KOL 58.70, ROS 58.13`; TWA2 `KOL 52.88, ROS 41.16, CPH 39.07` | Flips call | Forced by native check F3 (`+0.4962` observed vs `0.0000` under state-independent arrivals) + Sec. 3.3 ("continuous active time share") & Sec. 4.1 (informative observation-process bias) | Forced |

### 4. Margin, Reproducibility (Seeds), and Data Anomalies

- **Margin robustness:** Golden `#3 ESB-VST (55.16 bps)` leads `#4 ROS-SJL (46.50 bps)` by **`8.66 bps`**, which is `2.75x` the maximum single-hub deviation across all 64 valid Cartesian combinations (`3.15 bps` on `ROS-SJL`) and `2.03x` the maximum full min-to-max hub spread (`4.28 bps` on `AAR-OST`), with a minimum `#3 - #4` margin of `3.92 bps` and `0 / 64` flips. Even under data-rejected parametric families (Log-normal, Gompertz), the Top-3 margin remains `9.88 to 10.04 bps`. Margin is wide and clean.
- **Reproducibility / Seeds:** All three channel estimators are deterministic maximum-likelihood fits (closed-form Ch1 MLE; 1D unimodal bounded profile MLE for Ch2 Weibull; 4-parameter exact matrix-exponential BFGS MLE for Ch3 MMPP). Rerunning Ch3 MMPP from three distinct random starting initializations (`seed = 0, 101, 202`) yields a maximum occupancy difference across all 7 hubs of `2.37e-8` (`< 1e-6 bps`) and an invariant Top-3 call. No stochastic step lacks a seed.
- **Data anomalies policy check:**
  - Retransmission duplicates (`211` TM confirmed, `178` FIU confirmed, `518` APP, `1,417` pKYC, all zero-conflict identical copies): explicitly pinned by KPR-AML-2027 Section 1.5.
  - Pre-2025 legacy hub codes (`DK-NJL-01`..`DK-SJL-07`): explicitly pinned by Section 1.4 and `hub_code_crosswalk`.
  - Mixed ISO (`YYYY-MM-DD`) and Danish (`DD-MM-YYYY`) date strings: unambiguous disjoint patterns matching `clearing_etl_ingest_pipeline.py`.
  - `DRAFT_2026` vs `APPROVED_2027` planning rows: explicitly pinned by Section 2.2.
  - Out-of-scope files/feeds (`b7`, `b8`, `branch_atm_cash_logistics_2026.csv`, `retail_card_issuance_fees_2025_2026.csv`, `CLOSED_PRE_2024` wallets): explicitly pinned by Sections 1.3 and 3.3.
  - `clearing_drop_b5_20261218.csv` (`SKIPPED_DWELL_BUFFER` at `160s < 300s` on 2026-12-18, permanently missed on 2026-12-19 due to `getETLLastDate()` watermark advance): exact 33-row key match to `a1` orphans and SHA-256 verified; inclusion vs omission shifts every hub by at most `0.015 bps` unrounded (`0.01 bps` rounded), completely neutral to all bands and the call.
- **Blocks rebuild on their own:** PASS. Every figure, parameter, diagnostic, band, and sensitivity statistic in `submission.md` reproduces directly from the shipped files and documented definitions without guesswork.
