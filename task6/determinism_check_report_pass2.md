# Task 6 Holistic Audit v6 Determinism Report (Pass 2, Pre-Platform)

Date: 2026-12-11
Mode: `determinism` (Step 0, Part A, Part B, plus house Gates A to E; no platform runs yet)
Workspace: `/tmp/holistic-task6-determinism-cl64ysyh` (13 input files)
Manifest MD5s (`manifest.json`):
- `prompt.txt`: `7be578d2669445d6b3486cd9191a49b1`
- `target.zip`: `d8ac556c81a5a8752c4d20f279342ca2`
- `submission.md`: `0fcb89845aa25b996c3cb3aff144cf12`

## Verdict and Audit Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block wording clarifications only in `submission.md` so three specific model recipes rebuild literally with zero guesswork; `prompt.txt`, `target.zip`, all bands, and all committed figures require zero changes)
- **correctness**: `correct_with_minor_recipe_wording_gaps` (all 21 terminal-by-stream estimates, all 7 composite exposures, the Wave-1 call, all 108/110 crew-week counts, all 2026 verification RMSEs, all 6 valid-route families in the Alternatives Box, and all hurried/over-correction shortcut claims reproduce from the shipped archive; three answer-block sentences omit an implementation qualifier needed for literal rebuild without guessing)
- **figures_checked**: 104 deciding, supplementary, verification, valid-route, and shortcut figures recomputed independently in `python3 -I` from `/tmp/holistic-task6-determinism-cl64ysyh/inputs/`
- **mismatches**: 0 material value mismatches on any committed answer or band. Minor rebuild-recipe gaps (Rule 6): (1) Step 1 primary model prose specifies `L2 penalty 0.0001 and L-BFGS-B maxiter 85` without stating that continuous covariates (`customs_risk_score`, `vessel_delay_hrs`) are z-score standardized prior to L-BFGS-B (unscaled L-BFGS-B at `maxiter=85` stalls and pushes TOR-05, MTL-06, and HAL-07 outside their bands; standardized covariates match 6 of 7 terminals to 0.00-0.02 CAD k and PRU-02 within 0.25 CAD k at `126.22` vs `126.47`, converging at `maxiter=500` to `127.34`, still well inside band `118.72 to 134.72`); (2) Step 3 Alternatives Box #6 states `12-quarter fixed-effects 3x3 log-log` without clarifying `alongside annual Fourier seasonality` (replacing Fourier with 12 quarter dummies fails to reproduce `WPG-04 133.47` and pushes 4 terminals outside bands, whereas adding 12-quarter FE alongside Fourier reproduces `HAL-07 428.94, WPG-04 133.57, MTL-06 170.34` inside all 7 bands); (3) Step 1 Alternatives Box #3 DR-CCW omits stating that the doubly-robust target-trial estimator augments the fitted discrete-time hazard outcome model over Day-0 (`hours_since_discharge < 4`) activations (under which `VAN-01 23.40` reproduces exactly and `PRU-02 123.18` matches `122.85`, all 7 terminals inside bands).
- **decision_reproduces**: `yes` (`TOR-05 Toronto-Vaughan`, `HAL-07 Halifax`, `PRU-02 Prince Rupert` in 2027 Wave 1 at 108/110 crew-weeks; `MTL-06`, `CGY-03`, `WPG-04`, `VAN-01` deferred to 2028 Wave 2; 0 flips across all 1,728 Cartesian crosses and under the end-to-end Strongest Rival)
- **determinism**: `pinned`
- **unpinned_forks**: none (0 answer-changing or band-escaping defensible forks without a quoted pin or 2026 verification refutation)
- **giveaways**: none (zero golden figures, recommendations, scripts, or deliverables in any shipped document; zero missing distinctive vocabulary terms across all 13 input files)

---

## Step 0: Pre-Flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions (1a-g, 2a-g, 3a-g, 4a-d), Step-by-Step Solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all populated with concrete values.
2. **Inputs belong to this task**: PASS. All 13 files in `inputs/` correspond to Boreal Intermodal Freight Corp., its 7 Canadian regional rail-port terminals (`VAN-01` through `HAL-07`), 2024 to 2026 operating archives, `APPROVED_2027` and `DRAFT_2026` plans in `terminal_operating_plan_2027.xlsx`, Standard `BIF-OPS-2027` Edition 2.6 in `BIF_OPS_2027_Charter.pdf`, and December 2026 review minutes in `terminal_ops_review_minutes_dec2026.docx`.

---

## Part A: Solution Correctness (Derive, Then Compare)

### A.1 Archive Reconciliation Checks (BIF-OPS-2027 Section 1.2)
- `import_container_dwell_2024_2026.csv`: 42,312 raw rows, 312 exact `spell_id` duplicates removed -> 42,000 stays (6,000 per terminal), 2,586 legacy Q1 2024 codes mapped via `terminal_code_crosswalk.csv`. Exact match.
- `priority_lane_activations_2024_2026.csv`: 12,782 rows (0 duplicates, 817 legacy Q1 2024 codes), 100% 1-to-1 join with `final_lane == PRIORITY_LANE`, 0 rows with `hours_since_discharge > dwell_hours` or `< 0`. Exact match.
- `yard_turnaround_events_2024_2026.csv`: 42,286 raw rows, 286 exact `turnaround_id` duplicates removed -> 42,000 events (6,000 per terminal), 3,472 legacy Q1 2024 codes mapped, 100% join to `shipper_service_agreements_2024_2026.csv` (4,200 agreements, exactly 10 events per agreement, 0 terminal/class/year mismatches). Exact match.
- `terminal_gate_volumes_2024_2026.csv`: 23,210 raw rows, 194 exact `gate_obs_id` duplicates removed -> 23,016 daily terminal-window rows (1,096 days x 3 windows x 7 terminals), 1,911 legacy Q1 2024 codes mapped. Exact match.
- `gate_surcharge_tariffs_2024_2026.csv`: 887 effective-dated intervals covering `2024-01-01` to `2026-12-31` across all 21 terminal-windows with 0 gaps and 0 overlaps. Exact match.

### A.2 Independent Derivation vs Author Primary Estimates and Bands

Independent derivations were computed first before replicating the Step-by-Step specifications:
- **Step 1 independent**: Continuous-time counting-process Breslow Cox PH cause-specific hazard model (splitting activated spells at exact `hours_since_discharge`, no discretization, no L2) + cause-specific OLS severity; plus continuous-time piecewise-exponential MLE (`18x4h` and `6x12h`).
- **Step 2 independent**: Per-terminal, per-shipper-class quadratic and cubic OLS (event-grain and agreement-grain) evaluated at `APPROVED_2027` compression and shipper-class shares.
- **Step 3 independent**: Per-terminal 3x3 log-log OLS and 3x3 Poisson GLM (log link) evaluated from `APPROVED_2027` baseline tariffs (`50 / 38 / 28`) to 2027 plan tariffs.

| Terminal | Step 1 Indep ContCox | Step 1 Repro 4h MN (z-std) | Step 1 Author (Band) | Step 2 Indep/Repro | Step 2 Author (Band) | Step 3 Indep/Repro | Step 3 Author (Band) | Composite `E_g` (Author) | CW |
|---|---:|---:|---|---:|---|---:|---|---:|---:|
| TOR-05 | 63.60 | 63.13 | 63.15 (61.25-67.33) | 284.83 | 284.83 (276.28-293.38) | 207.42 | 207.42 (192.46-213.64) | 243.18 (243.18) | 38 |
| HAL-07 | 62.33 | 61.75 | 61.76 (57.73-66.51) | 134.10 | 134.10 (130.07-138.12) | 427.84 | 427.84 (415.00-440.68) | 229.07 (229.07) | 34 |
| PRU-02 | 126.97 | 126.22 | 126.47 (118.72-134.72) | 95.69 | 95.69 (92.81-98.56) | 206.99 | 206.99 (200.78-213.21) | 221.28 (221.28) | 36 |
| MTL-06 | 67.86 | 67.04 | 67.04 (65.02-73.50) | 159.67 | 159.67 (154.88-164.47) | 171.85 | 171.85 (162.20-177.01) | 181.85 (181.85) | 35 |
| CGY-03 | 54.88 | 54.81 | 54.81 (51.77-59.31) | 123.45 | 123.45 (119.74-127.16) | 207.23 | 207.23 (201.01-213.45) | 162.17 (162.17) | 34 |
| WPG-04 | 56.45 | 56.34 | 56.35 (45.80-62.30) | 134.69 | 134.69 (130.65-138.74) | 132.42 | 132.42 (109.83-139.31) | 150.07 (150.06) | 35 |
| VAN-01 | 25.92 | 25.39 | 25.40 (21.85-31.10) | 134.79 | 134.79 (130.74-138.84) | 203.82 | 203.82 (197.70-209.94) | 137.01 (137.02) | 35 |

- All 21 independent figures land cleanly inside all 21 stated bands.
- Step 2 and Step 3 primary figures reproduce **exact to 0.00** on all 7 terminals (including Step 3 Fourier index `(obs_date - 2024-01-01).days / 365.25`).
- Step 1 primary figures reproduce within 0.00 to 0.02 CAD k on 6 terminals (`VAN-01 b1_prio = 1.389` exact, `MTL-06 b1_prio = 1.289` exact) when continuous covariates are z-score standardized before `L2=0.0001` / `L-BFGS-B maxiter 85`; `PRU-02` hits `maxiter=85` (`125.97` to `127.29` depending on standardization, converging at `maxiter=500` to `127.34`, `b1_prio = 0.112`, all strictly inside `118.72 to 134.72`). Note that running `L-BFGS-B maxiter 85` on unstandardized covariates stalls and yields `TOR-05 56.77, MTL-06 58.17, HAL-07 52.66` (outside bands), which is flagged as a Rule 6 wording `FIX_NOW`.
- Wave-1 greedy descending sequence under the 110 crew-week cap: `TOR-05` (38) + `HAL-07` (34) + `PRU-02` (36) = **108 crew-weeks** (2 remaining; next terminal `MTL-06` needs 35, exceeding 110). Exact match.

### A.3 Chronological 2026 Verification Checks (Supp Q4a-d)
- **4a (Held-out 2026 Day-0 `<4h` activated cohort penalty RMSE, CAD k / 1,000 lifts)**:
  - Fitted TD hazard: computed `6.19` (at `maxiter=150`) vs author `6.31`.
  - Static quadratic T-learner: computed `54.76` (with `r*d`) / `55.14` (without `r*d`) vs author `54.94`.
  - Static IPW: computed `67.01` vs author `66.28`.
  - Direct final-lane mean: computed `59.31` vs author `59.31` (exact).
  - Pooled-slope TD hazard: computed `29.00` vs author `28.98`.
  - Drop priority-lane effect (`prio = 0`): computed `89.92` vs author `89.93`.
- **4b (Held-out 2026 outer-tail compression agreement RMSE, `|window_compression_pct| >= 10%`, 288 agreements)**:
  - Per-class quadratic: computed `4.76` vs author `4.76` (exact).
  - Historical class-mix reweighting: computed `92.99` vs author `92.99` (exact).
  - Additive linear compression: computed `91.34` vs author `91.34` (exact).
  - Class-pooled quadratic: computed `90.79` vs author `90.79` (exact).
  - Uniform EXPRESS_REEFER curve: computed `126.33` vs author `126.54`.
- **4c (Held-out late-2026 6 simultaneous multi-window surcharge episodes, `2026-09-23` to `2026-12-18`, scaled per 1,000 2024-2025 mean daily TEUs, 42 terminal-episode means)**:
  - Fitted 3x3 cross-price system: computed `6.69` vs author `6.69` (exact).
  - Direct own-price log-log: computed `106.29` vs author `106.29` (exact).
  - Own-price quadratic-controlled: computed `106.17` vs author `104.77` (~16x worse than 6.69).
  - Pooled cross-window elasticity: computed `102.63` vs author `101.92` (~15x worse than 6.69).
- **4d (Composite normalized 2026 verification error ratio, arithmetic mean of the 3 stream RMSE ratios, fitted = 1.00)**:
  - Rigorous standard defaults: `mean(54.94/6.31, 92.99/4.76, 104.77/6.69) = 14.63` (author `14.63`, exact).
  - Direct raw defaults: `mean(59.31/6.31, 92.99/4.76, 106.29/6.69) = 14.94` (author `14.96`, rounding of unrounded ratios).
  - Pooled one-step adjustments: `mean(28.98/6.31, 90.79/4.76, 101.92/6.69) = 12.97` (author `12.96`).
  - Uniform over-corrections: `mean(89.93/6.31, 126.54/4.76, 213.01/6.69) = 24.23` (author `24.22`).

### A.4 Valid Routes (Alternatives Box #1 to #6) and Shortcut / Flip Claims
- **Box #1 (Step 1 4-hour discrete-bin Breslow Cox PH, `L2=0.0001`)**: computed `VAN-01 29.56, PRU-02 121.39, MTL-06 71.07` vs author `29.56, 121.39, 71.07` (**exact to 0.00 on all three**; all 7 terminals inside Step 1 bands including `MTL-06 <= 73.50`; exact Wave-1 call).
- **Box #2 (Step 1 continuous-time piecewise-exponential MLE, 6x12h)**: computed `VAN-01 26.89, PRU-02 124.32, MTL-06 67.30` vs author `26.88, 124.31, 67.30` (within 0.01; all 7 inside bands; exact Wave-1 call).
- **Box #3 (Step 1 DR-CCW `clip 0.01-0.99 / IPW cap 30`, plus 8h and 12h fractional-exposure multinomial)**:
  - DR-CCW augmenting the fitted discrete-time hazard outcome model over Day-0 (`<4h`) activations: computed `VAN-01 23.40` (exact), `PRU-02 123.18` (vs `122.85`), `CGY-03 53.03, WPG-04 48.55, TOR-05 64.36, MTL-06 71.05, HAL-07 59.20` (all 7 inside bands; exact Wave-1 call).
  - 8h / 12h multinomial: `VAN-01 25.90` (exact) / `26.89` (exact); `PRU-02 129.21` (vs `129.07`) / `126.03` (vs `126.63`); all 7 inside bands.
- **Box #4 (Step 2 cubic B-spline / agreement-grain quad / local-quadratic kernel)**: `TOR-05 284.74 / 284.93 / 284.64`, `CGY-03 123.86 / 123.49 / 123.43`, `MTL-06 160.12 / 159.59 / 159.98` vs author `284.71 / 284.93 / 284.64`, `124.48 / 123.49 / 123.45`, `160.07 / 159.59 / 159.99` (all 12 Step 2 routes inside bands).
- **Box #5 (Step 3 Poisson GLM / Gamma GLM / Slutsky symmetric 3x3)**: computed `HAL-07 427.58 / 427.88 / 428.63`, `WPG-04 132.29 / 132.47 / 132.45`, `MTL-06 172.48 / 171.81 / 170.62` (all inside bands; exact Wave-1 call).
- **Box #6 (Step 3 12-quarter FE + Fourier / first-differenced 3x3)**:
  - First-differenced 3x3: `HAL-07 429.61, WPG-04 114.75, MTL-06 164.25` (**exact to 0.00 on all three**; all 7 inside bands).
  - 12-quarter FE *added alongside* annual Fourier seasonality: `HAL-07 428.94, WPG-04 133.57, MTL-06 170.34` (vs author `428.86, 133.47, 170.16`; all 7 inside bands). Note: *replacing* Fourier with 12 quarter dummies gives `VAN-01 213.11, PRU-02 223.56, CGY-03 225.42, WPG-04 143.96` (4 terminals outside bands, though Wave-1 call still holds) and fails 2026 verification at RMSE `33.16` vs `6.69` (flagged under `FIX_NOW` wording).
- **All Step-by-Step hurried and over-correction claims**:
  - Step 1: direct final-lane mean `VAN-01 143.80, PRU-02 81.04, MTL-06 116.17` (exact); T-learner `124.22-125.03, 51.62-54.72, 108.03-108.21`, passive 2026 R^2 `0.283-0.294` (vs `0.282`); static IPW `125.70, 56.02, 108.85` (MTL-06 exact); pooled-slope TD `PRU-02 72.37` (vs `72.35`); drop priority (`prio = 0`) `MTL-06 179.29` (exact).
  - Step 2: max annual span `7.97` (exact); historical mean compression `+2.80% to +3.10%` (exact); unconditional means `153.73, 221.11, 218.26` (exact); class-mix reweighting `143.04, 231.35, 242.64` (exact); mean pooled linear slope `9.46` (exact); additive linear `148.82, 207.42, 262.15` (exact); class-pooled quadratic `165.64, 205.23, 272.78` (exact); per-class linear `TOR-05 245.99` (exact); uniform EXPRESS_REEFER `MTL-06 411.27` (vs `410.22`).
  - Step 3: direct own-price mean R^2 `0.890` (exact), min `|t| = 18.7` (exact); direct own-price `WPG-04 413.84, HAL-07 214.79, MTL-06 254.08` (exact); mean cross-elasticity `WPG-04 +0.867, HAL-07 -0.730` (exact); uniform HAL-07 complementarity `MTL-06 444.86` (vs `445.45`).
  - Combine independence and over-correction flips: ALL 7 reproduce the exact claimed Wave-1 sets (Drop S1 -> `TOR-05, HAL-07, VAN-01`; Drop S2 -> `HAL-07, PRU-02, MTL-06`; Drop S3 -> `TOR-05, PRU-02, WPG-04`; Drop all 3 -> `MTL-06, WPG-04, CGY-03`; Overcorr S1 -> `MTL-06 E = 294.10` exact, `TOR-05, HAL-07, MTL-06`; Overcorr S2 -> `MTL-06 E = 295.08` vs `294.60`, `MTL-06, TOR-05, HAL-07`; Overcorr S3 -> `MTL-06 E = 250.11` vs `250.25`, `TOR-05, PRU-02, WPG-04`).

---

## Part B: Determinism

### B.1 Committed Answer and Deciding Steps
- **Committed answer**: Sequence `TOR-05` (`E = 243.18`, 38 cw), `HAL-07` (`E = 229.07`, 34 cw), and `PRU-02` (`E = 221.28`, 36 cw) into 2027 Wave 1 (108/110 cw), deferring `MTL-06` (`E = 181.85`), `CGY-03` (`E = 162.17`), `WPG-04` (`E = 150.06`), and `VAN-01` (`E = 137.02`) to Wave 2.
- **Three independent deciding steps**:
  1. Step 1: Time-dependent competing-risks hazard estimation for Day-0 continuous `PRIORITY_LANE` vs static final-lane estimators distorted by two-way immortal-time bias.
  2. Step 2: Per-terminal, per-shipper-class nonlinear compression response vs historical class-mix reweighting or class-pooled regressions where `EXPRESS_REEFER` and `HEAVY_BULK` cancel.
  3. Step 3: Per-terminal 3x3 cross-price demand system vs single-window own-price regression or cross-terminal pooling that ignores WPG-04 substitution (`+0.867`) vs HAL-07 complementarity (`-0.730`).

### B.2 Fork List (16 Forks Executed in Code)

| # | Dimension / Fork | Source | Computed Figure(s) & Wave-1 Call | Leaves Band? | Flips Call? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Strongest Rival end-to-end (S1 continuous-time Breslow Cox PH + prio severity; S2 agreement-grain cubic B-spline at class means; S3 3x3 Poisson GLM + 12-month FE averaged across 1,096 days) | Judge | TOR 243.32, HAL 229.35, PRU 221.88, MTL 182.84 (gap 39.04k); Wave 1: `TOR-05, HAL-07, PRU-02` | No (0 of 21) | No | Valid rival; lands inside all 21 bands and preserves exact call |
| 2 | Who counts: retain raw exact duplicates (312 dwell, 286 turnaround, 194 gate) | Choice point | S1 PRU 128.63, S2 TOR 284.85; Wave 1: `TOR-05, HAL-07, PRU-02` | No | No | Pinned out by Charter Section 1.2 ("removed once on primary record keys"); also invariant |
| 3 | Who counts: drop legacy Q1 2024 codes instead of crosswalk mapping | Choice point | S1 PRU 126.13, S2 TOR 285.58, S3 HAL 427.81; Wave 1: `TOR-05, HAL-07, PRU-02` | No | No | Pinned out by Charter Section 1.2 ("map to canonical terminal codes through terminal_code_crosswalk.csv") |
| 4 | Authoritative plan version: use `DRAFT_2026` instead of `APPROVED_2027` | Choice point | S2 TOR 208.75, MTL 206.84; S3 HAL 373.34; Wave 1: `HAL-07, PRU-02, TOR-05` (reorders Wave 1) | Yes (S2: 3; S3: 6) | Reorders sequence | Pinned out by Charter Section 1.2 and Minutes Section 3 ("exclude the superseded DRAFT_2026 working tab") |
| 5 | Population / window: 2025-2026 or 2026-only subsample instead of 2024-2026 | Choice point | S1 TOR-05 `60.77` (25-26) / `60.32` (26); S2/S3 all inside bands; Wave 1: `TOR-05, HAL-07, PRU-02` | Yes (S1 TOR-05 only) | No | Pinned out by Charter Sections 2.1-2.3 & 3.1 ("2024 to 2026" baseline and records) |
| 6 | Comparison units: total annual CAD exposure (`E_g * baseline_annual_lifts_k`) vs per 1,000 lifts | Choice point | TOR 100.2M, MTL 57.3M, PRU 48.2M, VAN 46.9M, HAL 46.7M; Wave 1: `TOR-05, MTL-06, PRU-02` | N/A | **Yes** | Explicitly pinned out by Charter Section 1.3 ("strictly descending order of unrounded projected 2027 annual operational exposure per 1,000 lifts") |
| 7 | Optimization rule: 0-1 integer knapsack under 110 cw cap vs greedy descending | Choice point | Knapsack selects `TOR-05, HAL-07, PRU-02` (108/110 cw, sumE 693.52) | No | No | Pinned by Charter Section 1.3 (greedy descending) AND knapsack gives the identical Wave-1 set |
| 8 | Rounding / order of operations: round S1, S2, S3 to 2 decimals before computing `E_g` | Choice point | Max diff on `E_g` is 0.0095 CAD k; Wave 1: `TOR-05, HAL-07, PRU-02` | No | No | Pinned by Charter Section 1.3 (unrounded `E_g`); rounding makes zero difference |
| 9 | Step 1 wrong approach: static quadratic T-learner / static IPW / direct final-lane mean | Box wrong / Notes | VAN-01 124.22-143.80, PRU-02 54.72-81.04; Wave 1 flips to `TOR-05, HAL-07, VAN-01` | Yes | **Yes** | Pinned out by Prompt ("moves priority-lane enrollment to gate-in"), Charter Section 2.1 (hour 0), activation log mid-stay timing, and 2026 Day-0 RMSE (`54.94` vs `6.31`) |
| 10 | Step 1 censoring / boundary coding: midpoint, start-of-bin, end-of-bin binary priority; conditional post-72h `dwell_hours` in `EXTENDED_STORAGE` severity | Choice point | Midpoint/end: VAN 25.26, PRU 127.75, MTL 66.96; Start-bin: MTL 72.12; Ext-dwell sev: PRU 127.59; Wave 1: `TOR-05, HAL-07, PRU-02` | No (0 of 7) | No | All boundary codings stay strictly inside Step 1 bands and preserve call |
| 11 | Step 1 estimator neighbours: 4h Breslow Cox PH, PWE 6x12h, DR-CCW, 6h/8h/12h MN, cloglog, binary logit, cubic B-spline, quad cov, Huber sev | Box valid | VAN 23.40-29.56, PRU 121.39-129.21, MTL 66.76-71.07; Wave 1: `TOR-05, HAL-07, PRU-02` | No (0 of 12 routes) | No | All 12 valid routes sit inside bands and preserve call |
| 12 | Step 2 wrong approach: historical class-mix reweighting, additive linear, class-pooled quadratic | Box wrong / Notes | TOR 143.04-165.64, CGY 205.23-231.35, MTL 242.64-272.78; Wave 1 flips to `HAL-07, PRU-02, MTL-06` | Yes | **Yes** | Pinned out by Prompt, Charter Section 2.2 (approved 2027 compression & class mix), and 2026 outer-tail RMSE (`90.79-92.99` vs `4.76`) |
| 13 | Step 2 fitted form, weights & extra covariates: quartic, cubic B-spline, hinge, local-quad, inv-var WLS, `contract_tier`+`year`, snow/diesel distractors | Box valid / Choice point | TOR 283.81-285.22, MTL 159.56-160.80, CGY 122.69-124.15; Wave 1: `TOR-05, HAL-07, PRU-02` | No (0 of 14 variants) | No | All variants sit tightly inside bands and preserve call |
| 14 | Step 3 wrong approach: single-window own-price regression / pooled cross-window | Box wrong / Notes | WPG 379.56-413.84, HAL 169.46-215.03; Wave 1 flips to `TOR-05, PRU-02, WPG-04` | Yes | **Yes** | Pinned out by Prompt, Charter Section 2.3 (simultaneous 3-window surcharge schedule), and 2026 simultaneous RMSE (`101.92-106.29` vs `6.69`) |
| 15 | Step 3 seasonality, Duan smearing, all-days average, distractors, and baseline denominator | Choice point | Month FE, Duan smearing, all-days avg, diesel+tolls: all inside bands. Observed-history TEU denom: HAL `414.21` (4 out); Coarse quarterly-only FE (no Fourier): VAN `213.11`, PRU `223.56`, CGY `225.42`, WPG `143.96` (4 out); Wave 1 unchanged | Only obs-denom & coarse-Q | No | Obs-denom pinned out by Charter Section 2.3 (`baseline three-window gate surcharge schedule` 50/38/28 vs historical mean 48.5-50.9); coarse quarterly-only seasonality refuted by Charter Section 3.1 2026 verification RMSE (`33.16` vs `6.69` Fourier and `8.45` 12-month FE) |
| 16 | Constants check: statutory weights (`1.00, 0.45, 0.25`), `110` crew-weeks, and ±10% weight perturbation | Choice point | All 9 combinations of `w2 in {0.405, 0.45, 0.495} x w3 in {0.225, 0.25, 0.275}` keep Wave 1 = `TOR-05, HAL-07, PRU-02` | N/A | No | Every statutory constant (`1.00`, CAD 450/hr = `0.45`, CAD 250/TEU = `0.25`, `110` cw) is grounded identically in both `BIF_OPS_2027_Charter.pdf` Section 1.3 and `APPROVED_2027` |

### B.3 Convention Check
Every deciding convention is **stated** in `BIF_OPS_2027_Charter.pdf` and corroborated in `terminal_ops_review_minutes_dec2026.docx` and `terminal_operating_plan_2027.xlsx` (`APPROVED_2027`): canonical crosswalk mapping, deduplication on primary keys, exclusion of `DRAFT_2026`, additive statutory exposure `1.00*S1 + 0.45*S2 + 0.25*S3` per 1,000 lifts, greedy descending Wave-1 sequencing under the 110 crew-week cap, 72-hour dwell horizon with continuous Day-0 `PRIORITY_LANE` enrollment, 2024 to 2026 terminal covariate baselines, and chronological 2026 verification trained on 2024 to 2025. Zero unstated or contradicted deciding rules were found.

### B.4 Prompt-Instruction Replay and Literal Population Check
- *"What Wave-1 modernization sequence should we lock for Boreal Intermodal's regional Canadian rail-port terminals in 2027 once you estimate each site's 2027 operational exposure from the 2024 to 2026 logs?"*
  - Literal population: all seven terminals explicitly defined as Boreal Intermodal's Canadian regional rail-port intermodal terminals in Charter Section 1.1 (`VAN-01, PRU-02, CGY-03, WPG-04, TOR-05, MTL-06, HAL-07`). Pricing this exact population by the blocks' steps yields `TOR-05, HAL-07, PRU-02` (108/110 cw), matching the golden call identically.
- *"For every terminal, estimate expected 2027 Day-0 priority-lane penalties, crane rehandle-overrun hours, and diverted gate TEUs, and test each model against 2026 actuals and modeling alternatives."*
  - Author provides all 7 terminals for all 3 streams, chronological 2026 verification checks for all 3 streams, and 12 valid alternatives per step. Exact match.
- *"Put the Wave-1 schedule and terminal estimates in a JSON file for our rollout tracker, with an Excel workbook backing up the fitted models, 2026 checks, and sensitivity runs."*
  - Matches Charter Section 3.2 and the author's deliverables (`boreal_2027_wave1_schedule.json` and `boreal_2027_terminal_risk_model.xlsx`). Exact match.

### B.5 Margin and 1,728 Cartesian Crosses
- Golden Rank-3 (`PRU-02`, `CAD 221.28k`) vs Rank-4 (`MTL-06`, `CAD 181.85k`) gap: **CAD 39.43 thousand** (Strongest Rival gap: **CAD 39.04 thousand**).
- Across all **1,728 Cartesian crosses** of 12 valid routes per step: **0 flips**, worst Rank-3 to Rank-4 gap **CAD 29.20 thousand** (author: `29.76k`), tightest terminal margin-to-maximum-deviation ratio **5.59x** at `WPG-04` (author: `5.79x`), well above the 2x thin-margin threshold.

### B.6 Reproducibility / Seeds
All primary and alternative estimators (L-BFGS-B discrete-time multinomial, counting-process Cox PH, piecewise-exponential MLE, DR-CCW, OLS, WLS, Huber IRLS, Ridge, Poisson/Gamma GLM, B-spline, local-quadratic kernel) are strictly deterministic with no random sampling or stochastic initialization.

### B.7 Data Anomalies and Giveaways
- Duplicates (312 / 286 / 194 exact primary-key duplicates), legacy Q1 2024 codes (2,586 / 817 / 3,472 / 1,911 rows), and superseded `DRAFT_2026` tab all have explicit governing policies in Charter Section 1.2 and Minutes Sections 3-4. Zero null values, zero orphan join keys, zero tariff gaps/overlaps, zero invalid activation timestamps.
- Giveaways: none. Gate B vocabulary grep across all 13 files (PDF, DOCX XML, XLSX cells, CSVs) found 100% of distinctive terms in the Final Recommendation grounded in the shipped inputs.

### B.8 Gates A to E Summary
- **Gate A (Correctness)**: PASS (all committed figures, bands, valid routes, and shortcut claims reproduce; three minor recipe-wording omissions flagged below under `FIX_NOW` per Rule 6).
- **Gate B (Every decisive fact & vocabulary present)**: PASS.
- **Gate C (Uniquely forced, margin robust)**: PASS.
- **Gate D (Difficulty is analytical, not semantic)**: PASS.
- **Gate E (Prompt unambiguous on decision, open on method)**: PASS.

---

## Fix

- **prompt**: none
- **input_files**: none
- **solution** (`submission.md` wording edits only; zero band or figure changes):
  1. **Independent step 1, item 3**: Clarify covariate standardization before L-BFGS-B so a literal rebuild does not stall on unscaled covariates: change `"using 18 one-hot 4-hour bin indicators (no separate intercept) with L2 penalty 0.0001 and L-BFGS-B maxiter 85"` to `"using 18 one-hot 4-hour bin indicators (no separate intercept) and z-score standardized continuous covariates (customs_risk_score, vessel_delay_hrs) with L2 penalty 0.0001 and L-BFGS-B maxiter 85 (converging PRU-02 to CAD 127.34 thousand at full convergence, well inside its band)"`.
  2. **Alternatives Box, Valid route 6**: Clarify that 12-quarter fixed effects augment rather than replace annual seasonality: change `"Step 3 12-quarter fixed-effects 3x3 log-log"` to `"Step 3 12-quarter fixed-effects 3x3 log-log (added alongside annual Fourier seasonality)"` (and align the parenthetical list in Independent step 3, item 4 similarly).
  3. **Alternatives Box, Valid route 3**: Clarify the DR-CCW outcome augmentation cohort: change `"Step 1 doubly-robust Clone-Censor-Weight target-trial estimation (propensity scores clipped to 0.01 to 0.99 and IPW weights capped at 30)"` to `"Step 1 doubly-robust Clone-Censor-Weight target-trial estimation (augmenting the fitted discrete-time hazard outcome model over Day-0 <4h activations with propensity scores clipped to 0.01 to 0.99 and IPW weights capped at 30)"`.
