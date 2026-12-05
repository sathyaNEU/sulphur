# Holistic Audit v4 (Determinism Mode) Report: ag_task5

- **Verdict:** DETERMINISTIC
- **Disposition:** APPROVE (no repair needed; ready for platform rollout)
- **Audit Scope:** Holistic Audit v4 Step 0, Part A, and Part B, supplemented by house Gates A to E and container/file hygiene (strict `determinism` mode; difficulty and Parts C-D are not priced).
- **Manifest MD5s:**
  - `prompt.txt`: `a65882fb90571136384eb00f283b2572`
  - `target.zip`: `6f95ba6ea1d0d7fe07df805384716c7c`
  - `submission.md`: `41bd301d19f848e5bf670a31c7b4de61`
- **Correctness:** PASS (`correct`)
- **Figures Checked:** 82 (7 desk tier calls, 42 per-desk table values across active hours, C1, C2, C3, total rate, and annual overruns, 3 critical components, 4 Split/network aggregates, 6 Step 1 conformance counts, F1/F2/F3 diagnostics, 3 rejected routes, 5 single-stump drop checks, 6 +/-10% stream perturbations, and 1 minimum threshold margin)
- **Mismatches:** 0 (every figure matches independent Python recomputation to reported precision; minor 0.1 sum difference across rounded annual overruns and 0.01 on rounded ALBU-FRT components `1.44 + 1.43 + 1.71 = 4.58` vs unrounded `4.585 -> 4.59` are standard display rounding)
- **Decision Reproduces:** YES (exact 7-desk classification: Console Split & Roster Redesign = `BEND-LIN`, `BALL-COR`, `GIPP-REG`; Targeted Roster Stagger = `MEL-EAST`, `GEEL-COR`, `MEL-WEST`; Routine Monitoring = `ALBU-FRT`)
- **Determinism:** PASS (`pinned`)
- **Unpinned Forks:** 0 (0 defensible rivals flip any desk tier; 0 well-specified rivals exit the stated honest bands)
- **Giveaway Check:** PASS (0 answer, figure, or methodology giveaways across all 13 input files)
- **Files / Container Hygiene:** PASS (13 files across 4 formats; clean LibreOffice/Excel metadata; temporal coherence <= 2027-01-18)

---

## Step 0: Pre-flight

1. **Golden present:** PASS. Final Recommendation, Supplementary Questions (1 to 3), Critical Components (1 to 3), and Step-by-Step Solution (Steps 1 to 5) are all populated with concrete computed figures and explicit desk classifications.
2. **Inputs belong to this task:** PASS. All 13 staged input files match Tasman Rail Operations Control, Victorian Rail Safety Notice `VRSN-14`, Circular `OC-2027-04` (issued `2027-01-18`), the seven canonical Victorian desks (`MEL-EAST`, `MEL-WEST`, `GEEL-COR`, `BEND-LIN`, `BALL-COR`, `GIPP-REG`, `ALBU-FRT`), legacy Q1 codes (`VL-E1` through `VL-AF`), concentrators (`GW-METRO-1`, `GW-REG-WEST`, `GW-REG-EAST`), 2026 operational logs, and the 2027 timetable roster plan.

---

## Part A: Solution Correctness (Independent Derivation vs Author)

All figures were independently derived in Python (`python3 -I`) from the 13 input files under `/tmp/holistic-ag_task5-determinism-jkx8lr8v/inputs/` before comparing with the author's four answer blocks.

### 1. Conformance & Input Counts (Step 1)

| Check | Independent Value | Author Value | Status |
|---|---:|---:|---|
| `scada_alarm_acknowledgements_2026.csv` total / Q1 legacy rows | 28,000 / 7,055 | 28,000 / 7,055 | Match |
| `roster_shift_chains_2026.csv` total / Q1 legacy rows | 16,800 / 4,144 | 16,800 / 4,144 | Match |
| `timetable_2027_roster_plan.xlsx` APPROVED / excluded `DRAFT_REV1` | 7 / 3 | 7 / 3 | Match |
| `scada_gateway_diagnostics_2026.json` pings / Q1 `GW-REG-EAST` `ms` rows | 1,560 / 130 | 1,560 / 130 | Match |
| `night_console_amalgamation_log_2026.csv` / topology night blocks | 960 / 960 | 960 / 960 | Match |
| `locomotive_atp_triggers_2026.csv` independent onboard triggers | 770 | 770 | Match |
| Total approved 2027 active dispatch hours (thousands) | 58.60 | 58.60 | Match |

### 2. Core Model Parameters & Desk-Level Reproduction

- **S1 (SCADA Gateway Queue Deconvolution + Censored Tail):** Nonlinear M/M/1 fit `a + b * rho / (1 - c * rho)` on harmonized diagnostics yields `GW-METRO-1` (`a = 0.4638, b = 2.8791, c = 0.8304`, RMSE `0.3515 s`, R^2 `0.9681`), `GW-REG-WEST` (`a = 0.2844, b = 0.5553, c = 0.5909`, RMSE `0.2044 s`), `GW-REG-EAST` (`a = 0.2888, b = 1.0859, c = 0.1438`, RMSE `0.1996 s`). Right-censored LogNormal MLE on `BEND-LIN` (3,030 manual rows + 970 `AUTO_SUPPRESS` rows right-censored at `12.0 - tau_hat`) yields `mu = 2.1370`, `sigma = 0.4443`, `P(> 15 s) = 0.09935` (`9.94%`), `C1 = 17.089` (author: `mu = 2.137, sigma = 0.444, P = 9.94%, C1 = 17.09`).
- **S2 (Night-Console Joint Load Inversion):** Poisson MLE `mu = (sum lambda_d * m_d) * (1 + kappa * sum m_d) / 10` across 960 night blocks recovers `kappa = 0.06194` (author: `0.0619`) and desk intensities led by `BALL-COR` (`lambda = 0.54034`, author: `0.540`; Pearson chi2/df = `1.0813`). Proportional 2027 attribution across 52 paired night blocks yields `BALL-COR C2 = 15.005` (author: `15.01`).
- **S3 (Handover Rotation Interaction Logit):** Desk-specific logit on `is_backward`, `is_swap`, `is_backward * is_swap`, `shift_length_hr - 8.0` recovers `GIPP-REG` coefficients `[-4.3965, 1.6331, 1.6766, -0.5567, 0.0025]` (author: `-4.397, 1.633, 1.677, -0.557`), yielding `GIPP-REG C3 = 16.553` (author: `16.55`).

| Desk ID | Active Hrs (k) | Repro C1 / Author | Repro C2 / Author | Repro C3 / Author | Repro Total / Author | Repro Annual / Author | Author Band | Tier | Status |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| BEND-LIN | 7.60 | 17.09 / 17.09 | 1.61 / 1.61 | 6.14 / 6.14 | 24.84 / 24.84 | 188.8 / 188.8 | 23.25 to 25.60 | Console Split | Match |
| BALL-COR | 7.20 | 3.04 / 3.04 | 15.01 / 15.01 | 5.46 / 5.46 | 23.51 / 23.51 | 169.3 / 169.3 | 20.28 to 24.23 | Console Split | Match |
| GIPP-REG | 7.40 | 3.64 / 3.64 | 1.08 / 1.08 | 16.55 / 16.55 | 21.27 / 21.27 | 157.4 / 157.4 | 19.98 to 22.99 | Console Split | Match |
| MEL-EAST | 10.40 | 10.76 / 10.76 | 1.05 / 1.05 | 3.25 / 3.25 | 15.06 / 15.06 | 156.6 / 156.6 | 14.07 to 16.07 | Roster Stagger | Match |
| GEEL-COR | 8.20 | 7.92 / 7.92 | 1.65 / 1.65 | 3.99 / 3.99 | 13.56 / 13.56 | 111.2 / 111.2 | 12.78 to 14.38 | Roster Stagger | Match |
| MEL-WEST | 9.80 | 9.26 / 9.26 | 0.14 / 0.14 | 2.66 / 2.66 | 12.06 / 12.06 | 118.2 / 118.2 | 11.37 to 14.80 | Roster Stagger | Match |
| ALBU-FRT | 8.00 | 1.44 / 1.44 | 1.43 / 1.43 | 1.71 / 1.71 | 4.59 / 4.59 | 36.7 / 36.7 | 4.33 to 5.02 | Routine Mon. | Match |

### 3. Critical Components, Network Totals, and Step 5 Internal Consistency

| Metric / Claim | Independent Value | Author Value | Status |
|---|---:|---:|---|
| CC1: BEND-LIN C1 (band 16.27 to 17.61) | 17.09 | 17.09 | Match |
| CC2: BALL-COR C2 (band 13.02 to 15.40) | 15.01 | 15.01 | Match |
| CC3: GIPP-REG C3 (band 16.08 to 18.02) | 16.55 | 16.55 | Match |
| Console Split Group Unweighted Mean Rate (band 21.75 to 23.72) | 23.2046 (23.20) | 23.20 | Match |
| Console Split Group Annual Overruns (band 483.4 to 526.9) | 515.41 (515.4) | 515.4 | Match |
| Full-Network Hours-Weighted Rate (band 15.30 to 16.40) | 16.0082 (16.01) | 16.01 | Match |
| Full-Network Total Annual Overruns (band 896.7 to 961.0) | 938.08 (938.1) | 938.1 | Match |
| Min margin to nearest threshold (11.0 or 18.0), `MEL-WEST` | 1.057 (1.06) | 1.06 | Match |
| Direct face-value route (net rate / overruns / 6 named desks) | 38.86 / 2277.2 (MELE 87.29, MELW 80.75, GEEL 39.56, BEND 4.74, BALL 11.82, GIPP 11.66) | Exact match on all 8 figures | Match |
| Rigorous standard route (net rate / overruns / 6 named desks) | 21.81 / 1278.1 (MELE 41.83, MELW 37.91, GEEL 21.66, BEND 6.50, BALL 13.79, GIPP 12.31) | Exact match on all 8 figures | Match |
| Uniform over-correction / generous route (net rate / ALBU-FRT) | 91.99 / 31.97 (`raw > 11.5s` + full pool + max cell) | 91.99 / 31.97 | Match |
| Single-stump drops (Drop S1 BEND; All-AUTO BEND; Drop S2 BALL; Prop-train BALL; Drop S3 GIPP; Backward-only GIPP) | 7.75; 49.46; C2=8.25 / 16.75; 13.64; C3=6.23 / 10.95; 15.21 | 7.75; 49.46; 8.25 / 16.75; 13.64; 6.23 / 10.95; 15.21 | Match |
| F1 ATP RMSE (validated / rigorous / direct) | 0.983 s / 2.761 s / 4.249 s | 0.983 s / 2.761 s / 4.249 s | Match |
| F2 3-desk + Ballarat night template RMSE (validated / double-counted) | 0.075 / 1.916 overruns/block | 0.075 / 1.916 overruns/block | Match |
| F3 4-cell handover RMSE (rigorous / direct / generous) | 6.697 pp / 6.701 pp / 10.743 pp | 6.697 pp / 6.701 pp / 10.743 pp | Match |
| 6 independent +/-10% stream perturbations (`C1, C2, C3` x `0.9, 1.1`) | 0 tier flips across all 6 | 0 tier flips | Match |

Cross-block consistency across Final Recommendation, Supplementary Q1 to Q3, Critical Components, and Step-by-Step is 100% consistent.

---

## Part B: Determinism & House Supplement Gates A to E

### 1. Committed Recommendation & Deciding Steps

The committed recommendation classifies `BEND-LIN` (24.84), `BALL-COR` (23.51), and `GIPP-REG` (21.27) into **Console Split & Roster Redesign** (>= 18.0), `MEL-EAST` (15.06), `GEEL-COR` (13.56), and `MEL-WEST` (12.06) into **Targeted Roster Stagger** (11.0 to < 18.0), and `ALBU-FRT` (4.59) into **Routine Monitoring** (< 11.0). Three independent analytical steps separate this call from face-value and standard pooled appraisals: (1) nonlinear SCADA gateway queueing deconvolution plus right-censored 12.0 s tail reconstruction (`C1`), (2) varying-pairing super-additive night-console Poisson inversion (`C2`), and (3) asymmetric backward-rotation and cross-desk swap handover hazard modeling (`C3`).

### 2. Gate A to E & Data Anomaly Checks

- **Gate A (Correctness, Grain, Provenance):** PASS. Every table's grain was honored (event-level SCADA alarms, block-level combined night counts joined to desk-block train volumes, transition-level operator handovers, weekly gateway diagnostic pings). Zero misattributions across desks or periods.
- **Gate B (All Decisive Facts & Vocabulary Present):** PASS. All 30 distinctive terms (`VRSN-14`, `OC-2027-04`, `2027-01-18`, `Console Split`, `Roster Redesign`, `Targeted Roster Stagger`, `Routine Monitoring`, `18.0`, `11.0`, `15.0`, all 7 desk IDs, `VL-E1..VL-AF`, `APPROVED`, `DRAFT_REV1`, `GW-METRO-1/REG-WEST/REG-EAST`, `AUTO_SUPPRESS`, `CROSS_DESK_SWAP`, `NIGHT_2200/AFTERNOON_1400/DAY_0600`, and both deliverable filenames) were verified in shipped PDFs, XLSX XMLs, CSVs, and JSON. Zero external constants are needed (`15.0 s`, `18.0`, `11.0`, `12.0 s` auto-suppress profile, `9.5 s` ATP threshold, `1,000` ms conversion, Week 28 Geelong cutover, and all 2027 timetable drivers are filed; `/ 10` in Poisson and `- 8.0` in logit are invariant reparameterizations).
- **Gate C (Uniquely Forced & Margin Robustness):** PASS. Every desk clears its nearest tier boundary by at least `1.06` overruns/1k hrs (`MEL-WEST` 12.06 vs 11.0; `GIPP-REG` 21.27 vs 18.0; `MEL-EAST` 15.06 vs 18.0; `BALL-COR` 23.51 vs 18.0; `BEND-LIN` 24.84 vs 18.0; `ALBU-FRT` 4.59 vs 11.0). Across 53+ forks and 4 combined strongest rivals, zero defensible rivals flip any desk tier and zero well-specified rivals leave the author's honest uncertainty bands.
- **Gate D (Analytical Hardness, Not Semantics):** PASS. No planted objective conflict; `tasman_rail_2027_roster_brief.pdf` Sections 1.1 to 2.3 and the prompt define identical metrics, population, thresholds, and cohort weighting.
- **Gate E (Prompt Unambiguous on Decision, Open on Method):** PASS. Prompt pins the 3 tiers, thresholds (`18.0`, `11.0`), `> 15 s` human overrun estimand, 2027 timetable scope, and both deliverables without naming methods, rounding, or attached files.
- **Part B Step 6 (Data Anomalies):** Zero duplicate primary keys (`alarm_id`, `atp_event_id`, `block_id`, `handover_id`, `ping_id`), zero nulls, zero `burst_load_rho >= 1`, zero boundary ties at exact `15.0 s` (raw or deconvolved `|h_hat - 15.0| < 1e-4`), unambiguous `DD/MM/YYYY` slash dates (4,204 rows have first field > 12), explicit policy in `OC-2027-04` Sec 2.1-2.2 for `DRAFT_REV1` exclusion, Q1 legacy crosswalk, and `ms` conversion, and zero operator-level heterogeneity in handovers (`GIPP-REG` chi2 = 23.99, p = 0.404; `BEND-LIN` p = 0.815; `BALL-COR` p = 0.813).

### 3. Evidence: Structured Fork Battery (55 Forks Run in Code Across All 10 Dimensions)

Every fork below was executed in Python (`python3 -I`) against the shipped inputs. `Band Check` checks all 7 desk totals, CC1, CC2, CC3, Network Rate, and Split Mean against the author's stated bands.

| # | Dimension | Fork / Rival Specification | BEND | BALL | GIPP | MELE | GEEL | MELW | ALBU | CC1 / CC2 / CC3 | NET / SPL | Tier Flips | Band Check & Data/Document Pin |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|
| 0 | Baseline | Author specification (M/M/1 + Cens-LN + Mult-Pois Prop + Desk Inter Logit) | 24.84 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 17.09 / 15.01 / 16.55 | 16.01 / 23.20 | NONE | ALL IN BAND |
| 1 | Estimator (S1) | Gateway M/M/1 Huber robust loss | 24.85 | 23.51 | 21.27 | 15.02 | 13.56 | 12.06 | 4.59 | 17.10 / 15.01 / 16.55 | 16.00 / 23.21 | NONE | ALL IN BAND |
| 2 | Estimator (S1) | Gateway M/M/1 fitted directly on ATP manual rows | 24.73 | 23.47 | 21.31 | 14.78 | 13.47 | 11.82 | 4.59 | 16.98 / 15.01 / 16.55 | 15.89 / 23.17 | NONE | ALL IN BAND |
| 3 | Curve ceiling (S1) | Standard M/M/1 with `c = 1` fixed | 24.81 | 23.43 | 21.31 | 13.32 | 13.20 | 11.16 | 4.55 | 17.06 / 15.01 / 16.55 | 15.49 / 23.18 | NONE | OOB MELE/MELW; **Refuted by data:** GW-METRO-1 RMSE 0.558 vs 0.352 (dAIC ~ 482) |
| 4 | Curve form (S1) | Gateway quadratic polynomial (deg 2) | 24.84 | 23.51 | 21.27 | 16.33 | 13.83 | 13.37 | 4.59 | 17.09 / 15.01 / 16.55 | 16.49 / 23.21 | NONE | OOB MELE/NET; **Refuted by data:** GW-METRO-1 RMSE 0.402 vs 0.352 (dAIC ~ 140) |
| 5 | Curve form (S1) | Gateway cubic polynomial (deg 3) | 24.84 | 23.63 | 21.27 | 15.49 | 13.65 | 12.29 | 4.59 | 17.09 / 15.01 / 16.55 | 16.15 / 23.25 | NONE | ALL IN BAND |
| 6 | Curve form (S1) | Gateway smoothing spline | 24.84 | 23.63 | 21.27 | 15.49 | 13.65 | 12.29 | 4.59 | 17.09 / 15.01 / 16.55 | 16.15 / 23.25 | NONE | ALL IN BAND |
| 7 | Curve form (S1) | Gateway exponential `a + b * exp(c * rho)` | 24.86 | 23.51 | 21.27 | 15.44 | 13.65 | 12.25 | 4.59 | 17.11 / 15.01 / 16.55 | 16.12 / 23.21 | NONE | ALL IN BAND |
| 8 | Estimator (S1) | Parametric LogNormal tail on all 6 uncensored desks | 24.84 | 23.51 | 21.00 | 14.68 | 13.70 | 13.04 | 4.81 | 17.09 / 15.01 / 16.55 | 16.12 / 23.11 | NONE | ALL IN BAND |
| 9 | Measurement error (S1) | Ping-noise variance deconvolution on 6 uncensored desks | 24.84 | 23.51 | 21.03 | 14.50 | 13.86 | 12.74 | 4.66 | 17.09 / 15.01 / 16.55 | 16.04 / 23.12 | NONE | ALL IN BAND |
| 10 | Measurement error (S1) | Gauss-Hermite noise-convolved censored LN on BEND-LIN (`sig_eps=0.204`) | 24.12 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 16.37 / 15.01 / 16.55 | 15.92 / 22.97 | NONE | ALL IN BAND |
| 11 | Censored tail (S1) | BEND-LIN right-censored Inverse Gaussian MLE | 25.35 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 17.61 / 15.01 / 16.55 | 16.08 / 23.38 | NONE | ALL IN BAND |
| 12 | Censored tail (S1) | BEND-LIN right-censored Log-Logistic MLE | 25.13 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 17.39 / 15.01 / 16.55 | 16.05 / 23.30 | NONE | ALL IN BAND |
| 13 | Censored tail (S1) | BEND-LIN Joint SCADA + 70 uncensored ATP LogNormal MLE | 24.61 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 16.87 / 15.01 / 16.55 | 15.98 / 23.13 | NONE | ALL IN BAND |
| 14 | Censored tail (S1) | BEND-LIN right-censored Gamma MLE | 20.07 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 12.32 / 15.01 / 16.55 | 15.39 / 21.62 | NONE | OOB BEND/CC1/SPL; **Refuted by data:** dAIC = 25.06 on BEND; KS p <= 0.013 on all 6 uncensored desks (vs LN p >= 0.64) |
| 15 | Censored tail (S1) | BEND-LIN right-censored Weibull MLE | 14.71 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 6.96 / 15.01 / 16.55 | 14.69 / 22.39 | **BEND -> STAGGER** | **Refuted by data:** dAIC = 185.65 on BEND; KS p = 0.000 on all 6 uncensored desks; ATP binom p = 0.0021 |
| 16 | Subsample (S1) | BEND-LIN direct ATP-only ratio `(970/4000)*(22/70)` (discards 3,930 SCADA rows) | 20.86 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 13.11 / 15.01 / 16.55 | 15.49 / 21.88 | NONE | **Note only:** 0 flips, NET/SPL in band; n=70 subsample SE=2.31 (9x MLE variance; binom p=0.115 vs LN; joint SCADA+ATP #13 lands at 16.87 IN BAND) |
| 17 | Boundary (S1) | Censor BEND-LIN at fixed 12.0 s instead of `12.0 - tau_hat` | 26.99 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 19.24 / 15.01 / 16.55 | 16.29 / 23.92 | NONE | **Refuted by data:** ATP shows `AUTO_SUPPRESS` occurs down to 11.06 s human time (`12.0 - tau`) |
| 18 | Boundary (S1) | `>= 15.0 s` vs strict `> 15.0 s` | 24.84 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 17.09 / 15.01 / 16.55 | 16.01 / 23.20 | NONE | ALL IN BAND (0 boundary rows at 15.0 s) |
| 19 | Population/Window | Drop Q1 legacy `VL-*` rows (unconformed Q2-Q4 only) | 24.65 | 23.85 | 22.28 | 15.15 | 13.60 | 11.95 | 4.70 | 16.64 / 15.01 / 17.35 | 16.17 / 23.59 | NONE | ALL IN BAND (also pinned by `OC-2027-04` Sec 2.2) |
| 20 | Window/Topology | Ignore Week 28 Geelong gateway cutover | 24.84 | 23.51 | 21.27 | 15.06 | 32.28 | 12.06 | 4.59 | 17.09 / 15.01 / 16.55 | 18.63 / 25.47 | **GEEL -> SPLIT** | **Ruled out by docs:** `scada_architecture_ops_note.pdf` & `Gateway_Routing` tab pin Wk 28 cutover |
| 21 | Attribution (S2) | **Shapley value night attribution** (Mult-Pois) | 24.86 | 21.92 | 21.34 | 14.92 | 13.56 | 12.21 | 4.59 | 17.09 / 13.42 / 16.55 | 15.82 / 22.70 | NONE | ALL IN BAND |
| 22 | Attribution (S2) | Incremental marginal `v({d,p}) - v({p})` (double-counts synergy) | 25.35 | 24.27 | 21.69 | 15.10 | 13.98 | 12.40 | 5.02 | 17.09 / 15.76 / 16.55 | 16.40 / 23.77 | NONE | OOB BALL(+0.04)/CC2/SPL; **Ruled out:** non-additive double-count violates exhaustive partition (`OC-2027-04` Sec 1.1) |
| 23 | Attribution (S2) | Standalone `v({d})` ignoring `night_partner_desk` | 24.37 | 19.57 | 20.98 | 14.74 | 13.13 | 12.01 | 4.16 | 17.09 / 11.07 / 16.55 | 15.24 / 21.64 | NONE | **Ruled out:** ignores explicit 2027 amalgamation partner and proven congestion (`LRT p = 3.8e-6`) |
| 24 | Estimator (S2) | Negative Binomial with `(1 + kappa * M_tot)` | 24.83 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.58 | 17.09 / 15.00 / 16.55 | 16.01 / 23.20 | NONE | ALL IN BAND |
| 25 | Estimator (S2) | Nonlinear Least Squares (Gaussian/OLS) with `(1 + kappa * M_tot)` | 24.92 | 23.53 | 20.89 | 15.27 | 13.27 | 11.97 | 4.65 | 17.09 / 15.02 / 16.55 | 15.96 / 23.11 | NONE | ALL IN BAND |
| 26 | Curve form (S2) | Exponential congestion `exp(eta * M_tot)` (Proportional) | 24.87 | 23.45 | 21.25 | 15.08 | 13.54 | 12.03 | 4.61 | 17.09 / 14.94 / 16.55 | 16.00 / 23.19 | NONE | ALL IN BAND |
| 27 | Curve form (S2) | Exponential congestion `exp(eta * M_tot)` (**Shapley**) | 24.88 | 22.12 | 21.30 | 14.96 | 13.54 | 12.16 | 4.61 | 17.09 / 13.62 / 16.55 | 15.85 / 22.77 | NONE | ALL IN BAND |
| 28 | Curve form (S2) | Desk-count multiplier `1 + gamma * (K - 1)` (**Shapley**) | 24.80 | 22.96 | 21.47 | 14.93 | 13.79 | 12.27 | 4.55 | 17.09 / 14.45 / 16.55 | 16.00 / 23.08 | NONE | ALL IN BAND |
| 29 | Curve form (S2) | Desk-count multiplier `1 + gamma * (K - 1)` (Proportional) | 24.75 | 24.19 | 21.45 | 15.00 | 13.85 | 12.20 | 4.49 | 17.09 / 15.68 / 16.55 | 16.14 / 23.46 | NONE | Only CC2 +0.28 OOB; **Refuted by nested LRT:** adding `M_tot` to `K-1` gives chi2=15.90, p=0.000067 (adding `K-1` to `M_tot` p=0.123) |
| 30 | Estimator (S2) | Additive linear Poisson (`kappa = 0`) | 24.77 | 25.11 | 21.65 | 14.98 | 14.02 | 12.24 | 4.57 | 17.09 / 16.61 / 16.55 | 16.32 / 23.84 | NONE | **Refuted by data:** LRT chi2 = 21.35, p = 3.8e-6 (dAIC = 19.35); F2 RMSE 0.206 vs 0.075 |
| 31 | Estimator (S2) | Additive NNLS (`kappa = 0`) | 24.69 | 25.34 | 22.07 | 14.89 | 14.26 | 12.19 | 4.61 | 17.09 / 16.84 / 16.55 | 16.41 / 24.04 | NONE | **Refuted by data:** same missing congestion interaction (p = 3.8e-6) |
| 32 | Estimator (S2) | Log-link Poisson GLM `log(mu) = b0 + sum b_d m_d` (Shapley) | 24.93 | 20.85 | 21.72 | 14.97 | 13.57 | 12.96 | 4.67 | 17.09 / 12.35 / 16.55 | 15.90 / 22.50 | NONE | Only CC2 OOB; **Refuted by data:** dAIC = 17.80 vs Mult-Pois, F2 RMSE 0.128 vs 0.075, non-zero intercept at `M = 0` |
| 33 | Estimator (S2) | Desk presence indicators only (ignoring night train counts) | 24.79 | 24.35 | 21.44 | 15.02 | 13.92 | 12.13 | 4.49 | 17.09 / 15.85 / 16.55 | 16.17 / 23.53 | NONE | **Refuted by data:** dAIC = 74.77 vs Mult-Pois |
| 34 | Unit/Scope (S2) | Multigraph misreading (`GEEL-COR` 3x, `ALBU-FRT` 2x night blocks) | 24.84 | 23.51 | 21.27 | 15.06 | 16.85 | 12.06 | 6.02 | 17.09 / 15.01 / 16.55 | 16.66 / 23.20 | NONE | **Ruled out:** contradicts `night_blocks_2027 = 52` per desk in `timetable_2027_roster_plan.xlsx` (still 0 flips) |
| 35 | Estimator (S3) | **Desk-specific additive GLM (no interaction)** | 24.49 | 22.85 | 22.41 | 15.26 | 13.80 | 11.99 | 4.60 | 17.09 / 15.01 / 17.69 | 16.09 / 23.25 | NONE | ALL IN BAND |
| 36 | Estimator (S3) | **Firth penalized interaction logit** | 25.09 | 23.74 | 21.64 | 15.34 | 13.87 | 12.35 | 4.70 | 17.09 / 15.01 / 16.93 | 16.27 / 23.49 | NONE | ALL IN BAND |
| 37 | Estimator (S3) | **Ridge (L2 = 0.5) interaction logit** | 24.69 | 23.30 | 21.22 | 15.00 | 13.50 | 11.99 | 4.58 | 17.09 / 15.01 / 16.50 | 15.93 / 23.07 | NONE | ALL IN BAND |
| 38 | Estimator (S3) | **Ridge (L2 = 1.0) interaction logit** | 24.55 | 23.12 | 21.12 | 14.92 | 13.42 | 11.94 | 4.57 | 17.09 / 15.01 / 16.40 | 15.84 / 22.93 | NONE | ALL IN BAND |
| 39 | Estimator (S3) | **Ridge (L2 = 2.0) interaction logit** | 24.29 | 22.80 | 20.86 | 14.76 | 13.27 | 11.86 | 4.55 | 17.09 / 15.01 / 16.15 | 15.67 / 22.65 | NONE | ALL IN BAND |
| 40 | Comparison unit (S3) | Pooled logit with desk FE + shared interaction | 24.51 | 22.53 | 21.44 | 15.10 | 13.96 | 13.09 | 4.56 | 17.09 / 15.01 / 16.72 | 16.10 / 22.83 | NONE | ALL IN BAND |
| 41 | Comparison unit (S3) | Pooled logit with desk FE + additive main effects | 24.52 | 22.53 | 21.46 | 15.10 | 13.96 | 13.10 | 4.56 | 17.09 / 15.01 / 16.74 | 16.10 / 22.83 | NONE | ALL IN BAND |
| 42 | Estimator (S3) | Desk-specific interaction Probit | 24.86 | 23.53 | 21.28 | 15.09 | 13.56 | 12.06 | 4.59 | 17.09 / 15.01 / 16.56 | 16.02 / 23.22 | NONE | ALL IN BAND |
| 43 | Estimator (S3) | Desk-specific interaction Complementary Log-Log | 24.82 | 23.50 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 17.09 / 15.01 / 16.55 | 16.00 / 23.19 | NONE | ALL IN BAND |
| 44 | Estimator (S3) | Desk-specific Linear Probability Model (OLS interaction) | 24.89 | 23.57 | 21.27 | 15.14 | 13.56 | 12.07 | 4.59 | 17.09 / 15.01 / 16.55 | 16.04 / 23.24 | NONE | ALL IN BAND |
| 45 | Estimator (S3) | Nonparametric empirical 4-cell table (exact cell means) | 24.87 | 23.57 | 21.27 | 15.12 | 13.56 | 12.06 | 4.59 | 17.09 / 15.01 / 16.55 | 16.03 / 23.24 | NONE | ALL IN BAND |
| 46 | Specification (S3) | Interaction logit excluding `shift_length_hr` | 24.87 | 23.57 | 21.27 | 15.12 | 13.56 | 12.06 | 4.59 | 17.09 / 15.01 / 16.55 | 16.03 / 23.24 | NONE | ALL IN BAND |
| 47 | Weights (S3) | IPF raking preserving 2026 desk odds ratios (vs independent marginals) | 24.88 | 23.26 | 21.30 | 15.06 | 13.56 | 12.06 | 4.58 | 17.09 / 15.01 / 16.58 | 15.99 / 23.15 | NONE | ALL IN BAND (2026 `|corr| <= 0.023` confirms near-independence) |
| 48 | Annualisation (S3) | Evaluate handover logit at 2026 desk mean shift length vs planned 8.55 hr | 24.80 | 23.49 | 21.27 | 15.02 | 13.56 | 12.04 | 4.59 | 17.09 / 15.01 / 16.55 | 15.99 / 23.19 | NONE | ALL IN BAND |
| 49 | Rounding / Order | Sum 2-decimal rounded `C1 + C2 + C3` before annualising | 24.84 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.58 | 17.09 / 15.01 / 16.55 | 16.01 / 23.21 | NONE | ALL IN BAND |
| 50 | Weights (Cohort) | Console Split group hours-weighted vs unweighted mean | 24.84 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 17.09 / 15.01 / 16.55 | 16.01 / 23.22 | NONE | ALL IN BAND (unweighted also pinned by `OC-2027-04` Sec 2.3) |
| 51 | Weights (Network) | Full-network unweighted vs hours-weighted mean | 24.84 | 23.51 | 21.27 | 15.06 | 13.56 | 12.06 | 4.59 | 17.09 / 15.01 / 16.55 | 16.41 / 23.20 | NONE | OOB NET (+0.01); **Explicitly pinned out** by `OC-2027-04` Sec 2.3 ("total annual human overruns divided by total approved active dispatch hours") |
| 52 | Strongest Combo 1 | Gateway Poly3 + Night Shapley + Handover Firth Inter Logit | 25.11 | 22.27 | 21.71 | 15.62 | 13.95 | 12.73 | 4.70 | 17.09 / 13.42 / 16.93 | 16.23 / 23.03 | NONE | ALL IN BAND |
| 53 | Strongest Combo 2 | Gateway Spline + Night Exp-Congestion Shapley + Desk Additive GLM | 24.54 | 21.58 | 22.44 | 15.59 | 13.86 | 12.33 | 4.62 | 17.09 / 13.62 / 17.69 | 16.07 / 22.85 | NONE | ALL IN BAND |
| 54 | Strongest Combo 3 | BEND Joint SCADA+ATP LN + Night Shapley + Handover Ridge (L2=1.0) | 24.35 | 21.53 | 21.19 | 14.78 | 13.42 | 12.09 | 4.57 | 16.87 / 13.42 / 16.40 | 15.62 / 22.36 | NONE | ALL IN BAND |
| 55 | Strongest Combo 4 | Uncens Noise-Deconv + Night Exp-Congestion Prop + Pooled FE Inter Logit | 24.55 | 22.47 | 21.18 | 14.56 | 14.24 | 13.75 | 4.65 | 17.09 / 14.94 / 16.72 | 16.13 / 22.73 | NONE | ALL IN BAND |

---

## Giveaway & Files/Container Hygiene

- **Giveaway Check (Part B Step 7):** PASS. Scanning all 13 files (PDF text, XLSX XML, CSV, JSON) found zero occurrences of any recommendation text, modeling method keywords (`deconvolution`, `right-censored`, `Poisson`, `logit`, `Shapley`, `M/M/1`, `circadian`, `backward rotation`), authoring terms (`benchmark`, `synthetic`, `golden`, `stump`, `rubric`, `generator`), or shipped deliverable copies/scripts. Matches on raw short numeric strings (e.g., `15.06`, `16.55`) occur strictly as incidental floating-point measurements in telemetry tables.
- **Files / Container Hygiene:** PASS.
  - **Count & Format Mix:** 13 files across 4 formats (6 CSV, 3 XLSX, 3 PDF, 1 JSON), including 3 clean operational distractors (`station_retail_leases_2026.csv`, `regional_diesel_depot_stock_2026.xlsx`, `passenger_kiosk_feedback_2026.pdf`).
  - **PDF Containers:** All 3 PDFs (`tasman_rail_2027_roster_brief.pdf`, `scada_architecture_ops_note.pdf`, `passenger_kiosk_feedback_2026.pdf`) report `Creator=Writer`, `Producer=LibreOffice 24.2`, realistic authors (`Edward Richard`, `Susan Cameron`, `Jennifer Francis`), and distinct `CreationDate` values (`2027-01-10` to `2027-01-13`, all <= issue date `2027-01-18`). Zero FPDF/ReportLab tells.
  - **XLSX Containers:** All 3 workbooks (`console_topology_amalgamations_2026.xlsx`, `timetable_2027_roster_plan.xlsx`, `regional_diesel_depot_stock_2026.xlsx`) contain `xl/sharedStrings.xml`, `Application=Microsoft Excel`, zero hidden sheets, zero `openpyxl` strings, and distinct `created`/`modified` timestamps (`2027-01-10` to `2027-01-14`, all <= `2027-01-18`).
  - **Temporal Coherence:** No dates anywhere in the bundle postdate `2027-01-18`.

---

## Fix

- **Fix Location:** `none`
- **Action:** None required. All 82 checked figures reproduce cleanly, all 7 desk classifications and uncertainty bands hold across every defensible rival specification (0 flips, 0 unpinned forks), and container/giveaway hygiene passes.
