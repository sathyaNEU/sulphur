# Pre-Platform Holistic Audit v6 (Determinism Mode) - task6

Date: 2026-12-11
Workspace: `/tmp/holistic-task6-determinism-1ix4ssda`
Manifest MD5s:
- `prompt.txt`: `b249ca444831c05668b54524d62cffd6`
- `target.zip`: `8fe61bcc26fccfabceec15622dbc2fa4`
- `submission.md`: `ab551bccb4273b2d8fece517d576065c`
Client standard: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (Step 0, Part A, Part B, plus Gates A to E of `guidelines/determinism_judge_system_prompt.md`).

---

## Executive Verdict and Audit Lines

- **Verdict**: `DETERMINISTIC` (the USD 15.2M consortium allocation and exact seven-zone tier vector are uniquely forced across all 1,728 valid Cartesian modeling combinations and all expanded independent rivals, with 0 tier flips; answer-block-only fixes are required in `submission.md`).
- **Disposition**: `FIX_NOW` (answer-block edits only in `submission.md`; zero changes to `prompt.txt` or `inputs/`).
- **correctness**: `minor_errors` (all 7 Step 1 prevalences, all 7 Step 2 rejection rates, all 7 Step 3 mortality probabilities under the last-20 tail-closure rule, all 7 per-cage burdens, all 7 statutory tiers/allocations, the USD 15.2M total, and all 10 single-step/pairwise/combined wrong-approach totals reproduce cleanly; however, `Combine` misidentifies `MEL-05` at USD 15.67 as the thinnest golden margin when four zones have thinner margins led by `CHA-04` at USD 12.23, `Step-by-Step` Step 3 omits the last-20 non-diverted tail-closure rule needed to reproduce `28.96% / 39.41% / 16.55%`, `Step-by-Step` Step 1 cites an unpinned raw optical threshold shortcut of `32.52%`, `Step-by-Step` Step 2 and `Alternatives Box` do not specify the joint `(N_insp,d, R_d)` formulation of the day-level Binomial HMM, `Supplementary Q4a` overstates the 2024 to 2025 training split for sentinel parameters, and 4 valid rivals nudge 0.01 to 0.80 units past stated band edges without ever flipping a tier).
- **figures_checked**: 68 deciding, supporting, verification, valid-route, and wrong-approach figures independently derived and compared in code from `inputs/` (see tables in Part A and Fork List).
- **mismatches**: 6 answer-block defects (none call-flipping):
  1. `Combine` claims "The thinnest golden margin is MEL-05 at USD 15.67"; exact golden arithmetic gives `CHA-04` USD 12.23 (`137.23 - 125.00`), `ANC-02` USD 12.58 (`87.58 - 75.00`), `CAL-01` USD 12.84 (`75.00 - 62.16`), and `QUE-03` USD 15.26 (`90.26 - 75.00`) all thinner than `MEL-05` USD 15.67 (`125.00 - 109.33`). In our 1,728 Cartesian grid, the worst margin is USD 7.95 on `CHA-04` (or USD 7.46 on `CAL-01` if a Step 3 variant hits the band top `29.97%`).
  2. `Step-by-Step` Step 3 item 3 writes only `sum S_noW(t^-) h_LOSS(t)`, which reproduces `CAL-01 26.83%`, `CHA-04 33.93%`, `MEL-05 38.48%`, and `AYS-07 30.85%` (where residual tail survival `S_noW(t_max) = 0`), but yields `ANC-02 28.88%` (vs `28.96%`), `QUE-03 38.49%` (vs `39.41%`), and `CIS-06 15.95%` (vs `16.55%`) unless residual `S_noW(t_max)` (`0.582%`, `1.179%`, `1.249%`) is closed using the loss share of the last 20 non-diverted event times (`28.960%`, `39.410%`, `16.547%`). Both pure AJ and closed AJ sit well inside every Step 3 band.
  3. `Step-by-Step` Step 1 item 2 states "raw optical thresholding files CAL-01 at 32.52%" without naming the cutoff; 25+ standard optical thresholds (`z1 > 0` = `75.07%`, `z1 > 1.0` = `45.91%`, `z1 > sent_q80` = `32.37%`, `pooled_int p >= pi_ref` = `32.78%`) do not reproduce `32.52%` verbatim (which requires an arbitrary cutoff near `z1 > 1.371`).
  4. `Step-by-Step` Step 2 item 2 and `Alternatives Box` wrong approach #2 describe the day-level shortcut as a "two-state Binomial HMM"; only the **joint `(N_insp,d, R_d)`** daily Binomial HMM (modeling `N_insp,d ~ Bin(26, q_s)` alongside `R_d | N_insp,d ~ Bin(N_insp,d, p_{s,strain})`) collapses to `ANC-02 31.03, MEL-05 12.06, AYS-07 25.21, CHA-04 10.21` (flipping `CHA-04` to USD 123.49 Enhanced). A conditional-only `R_d | N_insp,d` daily Binomial HMM yields `ANC-02 44.88, MEL-05 31.90, AYS-07 44.67, CHA-04 24.67` and preserves the USD 15.2M call.
  5. `Supplementary Q4` header claims all checks are "fitted on 2024 to 2025 data and scored strictly on 2026 observable records", whereas Q4a's `LOSO RMSE 2.61% vs 14.00%` and `2026 E[z_1 | zone, regime] RMSE 0.0373 vs 0.1025 vs 0.9331` fit sentinel reference parameters on the full 2024 to 2026 sentinel archive (`sent_all`); restricting sentinel training strictly to 2024 to 2025 gives `LOSO 3.19% vs 13.95%` and `2026 E[z_1] RMSE 0.0386 vs 0.1042 vs 0.9330` (same overwhelming conclusion). Also, `Step-by-Step` Step 3 item 1 lists "excluded 2,761 interim MONITORING_HOLD status updates and remapped 3,786 Q1 2024 legacy zone codes", where `3,786` is the pre-filter legacy count across all 44,761 rows (`3,527` legacy rows remain among the 42,000 terminal exits).
  6. Band-edge tightness / unspecified threshold in `Alternatives Box`: hard BBSE lands inside Step 1 bands only at threshold `p >= 0.25` (with `CIS-06 = 7.94%` vs band top `7.93%`), whereas default `p >= 0.50` (`ANC-02 5.08%`, `CHA-04 40.17%`, `AYS-07 37.78%`) and `p >= pi_ref` (`CAL-01 3.66%`, `MEL-05 14.97%`) step outside Step 1 bands; exact BFGS MLE of `Seq_MAR_HMM` gives `MEL-05 = 33.92` vs band top `33.89`; `LogLogistic_MLE` gives `CIS-06 = 20.36%` vs band top `20.35%`; and standard parametric `LogNormal_MLE` gives `QUE-03 = 41.55%`, `CHA-04 = 32.69%`, `AYS-07 = 36.53%` vs Step 3 bands. Zero of these flip any zone tier.
- **decision_reproduces**: `yes` (USD 15.2 million total; Standard: `CAL-01`, `CIS-06`; Enhanced: `ANC-02`, `QUE-03`, `MEL-05`; Intensive: `CHA-04`, `AYS-07`).
- **determinism**: `pinned` (every answer-changing convention and wrong-approach fork has an explicit quoted charter/minutes pin or a decisive standard-practice + 2026 verification data check mandated by Charter Section 3.1).
- **unpinned_forks**: `none` (0 unpinned forks that move the recommendation; band-edge adjustments for valid non-flipping rivals are handled via `FIX_NOW` in `submission.md`).
- **giveaways**: `none` (0 hits for golden figures or estimator names across PDF, DOCX, XLSX, and CSVs; no hidden Excel sheets, comments, formulas, or stray DOCX XML annotations; distractor files `feed_conversion_and_pellet_prices_2024_2026.csv`, `fjord_surface_weather_buoys_2024_2026.csv`, and `wellboat_charter_tariff_schedule_2024_2026.xlsx` show near-zero within-zone correlations `|r| <= 0.027` with all outcomes).

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final recommendation, supplementary answers (both deliverable schemas, all 21 component estimates + bands, all 2026 verification checks), Step-by-Step (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid-route entries + 2 tempting wrong approaches) are all populated with concrete values.
2. **Inputs belong to this task**: PASS. All 12 files in `inputs/` belong to Consorcio Acuicola Austral S.A. (`CAA-BIO-2027`), covering the 7 commercial Chilean fjord zones (`CAL-01` to `AYS-07`), 3 Valdivia sentinel stations (`SENT-NOR`, `SENT-CEN`, `SENT-SUR`), 2024 to 2026 archives, and 2027 deployment schedules.

---

## Part A: Solution Correctness (Gates A and B)

### 1. Archive Conformance and Grain Audit (Gate A)
Every file's grain and record conformance rule in `CAA_BIO_2027_Reserve_Charter.pdf` Section 1.2 and `board_biosecurity_minutes_nov2026.docx` Item 3 was verified directly in code:
- `sentinel_pcr_reference_2024_2026.csv`: 10,800 unique specimens (3,600 per station; 0 duplicates; 0 legacy codes). Observed qPCR+ rates: `SENT-NOR` 6.78% (244/3,600), `SENT-CEN` 19.42% (699/3,600), `SENT-SUR` 33.89% (1,220/3,600), pooled 20.03% (2,163/10,800). Exact match.
- `cage_bioscreening_2024_2026.csv`: 147,522 raw rows; 522 exact duplicate rows (all identical on `screening_id`) removed -> 147,000 clean rows (21,000 per zone). Legacy Q1 2024 codes (`2024-01-01` to `2024-03-31`) appear on 12,253 deduplicated rows (12,299 raw). Exact match.
- `harvest_batch_roster_2024_2026.csv`: 200,110 raw rows; 638 exact duplicates on `batch_id` removed -> 199,472 clean rows (28,496 per zone = 1,096 days x 26 batches/day, `lot_seq` strictly contiguous `1..28,496` and monotonic with `production_date`). Legacy Q1 2024 codes appear on 16,562 deduplicated rows. Exact match.
- `visual_bioaudit_log_2024_2026.csv`: 20,610 raw rows; 87 exact duplicates on `audit_id` removed -> 20,523 inspections (all 20,523 `batch_id`s match roster with 0 zone mismatches). `audit_date - production_date` equals 0 days for 17,243 rows and +1 day for 3,280 rows (`15.982%` logged next day). Exact match.
- `stress_episode_ledger_2024_2026.csv`: 44,761 raw rows (0 exact duplicates); 42,000 `TERMINAL_EXIT` rows (6,000 per zone; unique `episode_id`) and 2,761 `MONITORING_HOLD` rows (`IN_PROGRESS`, every one also having a `TERMINAL_EXIT` record, 0 unmatched holds). Legacy Q1 2024 codes appear on 3,786 rows across all 44,761 records and 3,527 rows among the 42,000 terminal exits. Minor prose-order wording note in Step 3 item 1.
- `deployment_plan_2027.xlsx`: Two visible sheets (`APPROVED_2027` and `DRAFT_2026`, 7 commercial zones each, no hidden sheets/comments/formulas). Charter Section 1.2 and Minutes Item 3 explicitly mandate `APPROVED_2027` and exclude `DRAFT_2026`.

### 2. Independent Derivation vs Author Figures

#### Headline Zone Estimates, Composite Burdens, Tiers, and Allocations

| Zone | S1 Derived (%) | S1 Author (%) | S2 Derived (/1k) | S2 Author (/1k) | S3 Pure AJ (%) | S3 Closed AJ-L20 (%) | S3 Author (%) | Burden Derived (Closed) | Burden Author | Tier / Alloc |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| CAL-01 | 4.47 | 4.47 | 21.03 | 21.03 | 26.83 | 26.83 | 26.83 | 62.17 | 62.16 | Standard / $0.8M |
| ANC-02 | 5.82 | 5.82 | 41.20 | 41.20 | 28.88 | 28.96 | 28.96 | 87.59 | 87.58 | Enhanced / $2.0M |
| QUE-03 | 15.88 | 15.88 | 11.22 | 11.22 | 38.49 | 39.41 | 39.41 | 90.27 | 90.26 | Enhanced / $2.0M |
| CHA-04 | 36.28 | 36.28 | 23.95 | 23.95 | 33.93 | 33.93 | 33.93 | 137.21 | 137.23 | Intensive / $3.8M |
| MEL-05 | 16.09 | 16.09 | 30.97 | 30.97 | 38.48 | 38.48 | 38.48 | 109.33 | 109.33 | Enhanced / $2.0M |
| CIS-06 | 6.99 | 6.98 | 16.91 | 16.91 | 15.95 | 16.55 | 16.55 | 50.74 | 50.73 | Standard / $0.8M |
| AYS-07 | 35.80 | 35.81 | 44.58 | 44.58 | 30.85 | 30.85 | 30.85 | 153.21 | 153.22 | Intensive / $3.8M |
| **Total** | | | | | | | | | | **USD 15.2M** |

Notes:
- Step 1: Per-regime logistic SLD-EM (`l2 = 0.1` reproduces all 7 zones within 0.01%; `l2 = 0.0` gives `36.27 / 6.99 / 35.80`). Conditional label-shift invariance `P(Z | D, C)` holds cleanly across sentinel stations (16 of 18 station-invariance ANOVA p-values >= 0.15; `E[Z | D, C]` shifts ~1.1 SD across hydrographic regimes `C`, confirming conditioning on `C` is essential).
- Step 2: Reconstructing pre-lot consecutive clean inspected batches (`streak_clean`, capped and initialized at 6) shows an immediate 9.6x step change in inspection probability (`0.8263` at `streak_clean = 0`, ~`0.82` across `streak_clean = 0..5`, dropping sharply to `0.0857` at `streak_clean >= 6`, with inspected reject rate dropping from `258.06/1,000` at `streak_clean = 0` to `23.59/1,000` at `streak_clean >= 6`). Inspection probability is invariant across `stock_strain` and `year` given `streak_clean`. Hajek IPW reproduces all 7 zones to `0.00`.
- Step 3: Baseline covariate balance between diverted and non-diverted episodes passes all 21 zone-level KS (`biomass_tonnes`, `water_depth_m`) and chi-square (`status_year`) tests with `min p = 0.1551` (exact match to author's `0.155`; `cage_class` also non-significant across all 7 zones, `min p = 0.0586`). Fitted Weibull shapes confirm severe opposite non-proportionality: Late-Loss `QUE-03` (`k_REC = 0.76, k_LOSS = 2.85`, exact) and `CAL-01 / CIS-06 / AYS-07` (`k_REC < 0.85, k_LOSS > 2.25`) vs Early-Loss `MEL-05` (`k_REC = 2.66, k_LOSS = 0.78`, exact) and `ANC-02 / CHA-04` (`k_REC > 2.48, k_LOSS < 0.82`). Pure 0.1-day Aalen-Johansen matches the 4 zero-tail zones exactly and sits inside every band on the 3 non-zero-tail zones (`ANC-02 28.88%`, `QUE-03 38.49%`, `CIS-06 15.95%`); closing `S_noW(t_max)` with the last-20 non-diverted event-time loss share reproduces all 7 golden values to `0.00%` (`FIX_NOW` to state this rule explicitly in Step 3 item 3).

#### Verification Checks, Single-Step Drops, Pairwise Drops, and Wrong-Approach Claims

| Claimed Metric / Scenario | Derived Value | Author Value | Status |
|---|---|---|---|
| Step 1 5-fold sentinel CV AUC / ECE | AUC `0.7827-0.7833`, ECE `0.0026-0.0045` (seeds 0, 42, 2027) | AUC `0.782`, ECE `0.0043` | Match (state CV seed) |
| Step 1 LOSO RMSE (full 2024-26 sentinel) | SLD `2.62%` vs Disc `14.00%` (strict 24-25 -> 26: `3.19%` vs `13.95%`) | `2.61%` vs `14.00%` | Match on `sent_all` (`FIX_NOW` clarify Q4a scope) |
| Step 1 2026 commercial `E[z1\|z,c]` RMSE | `sent_all`: `0.0373` / `0.1024` / `0.9330` (strict 24-25: `0.0386` / `0.1042` / `0.9330`) | `0.0373` / `0.1025` / `0.9331` | Match on `sent_all` (`FIX_NOW` clarify Q4a scope) |
| Step 1 Discriminative `P_ref(D\|Z,C)` | CAL-01 `17.79%`, CHA-04 `22.09%` (`pooled_int l2=1`) | `17.79%`, `22.09%` | Exact match |
| Step 1 Unconditional SLD-EM | CAL-01 `19.80%`, CHA-04 `18.33%` | `19.81%`, `18.32%` | Match (0.01%) |
| Step 1 Sensitivity-only gross-up (`p>=0.5`) | CAL-01 `19.42%` (`pooled_int`) | `19.42%` | Exact match |
| Step 1 Raw optical thresholding | None of 25+ standard cutoffs gives `32.52%` (`sent_q80`: `32.37%`, `p>=pi`: `32.78%`) | `32.52%` | **Unreproduced shortcut** (`FIX_NOW`) |
| Step 2 2026 calm-start reject-day jump | `0.0733` (`106/1447`) -> `0.8114` (`568/700`), `11.08x` (129 days in 2026) | `0.0733` -> `0.8114`, `11.08x` | Exact match |
| Step 2 2026 clean-streak RMSE | `P(insp)`+`P(rej)` MAR `0.1443`, `P(insp)` GLM `0.6613`, DayHMM `0.4242` | `0.1441` / `0.6772` / `0.4263` | Match |
| Step 2 Raw inspected / Strain GLM / One-step IPW / Fwd-gap | ANC-02 `118.65` / `107.10` (`AYS 85.78`) / `82.73` (`AYS 68.82`) / `16.90` | `118.65` / `107.10` (`85.78`) / `82.73` (`68.82`) / `16.90` | Exact match |
| Step 2 Day-weighted `E[R_d/N_d]` (strain-wt) | ANC-02 `29.00` | `29.00` | Exact match |
| Step 2 Joint `(N_d, R_d)` Day Binomial HMM | ANC-02 `31.03`, MEL-05 `12.06`, AYS-07 `25.21`, CHA-04 `10.21` | `31.03`, `12.06`, `25.21`, CHA-04 USD `123.49` | Exact match (`FIX_NOW` specify joint `(N_d, R_d)`) |
| Step 2 Conditional `R_d\|N_d` Day Binomial HMM | ANC-02 `44.88`, MEL-05 `31.90`, AYS-07 `44.67`, CHA-04 `24.67` | (Not distinguished from joint HMM) | Does NOT collapse (`FIX_NOW` wording) |
| Step 3 CC deletion / Raw LOSS/all / Manski | QUE-03 `17.67%` / `8.72%`; MEL-05 `59.04%` / `81.43%` | `17.67%` / `8.72%`; `59.04%` / `81.43%` | Exact match |
| Step 3 Coarse two-bin median split | Stratified CC at median: QUE-03 `21.92%` (`med_nondiv_lt`), MEL-05 `57.31%` (`zone_med_lt`) | `21.92%`, `57.55%` | Match (0.24% rounding on cut tie) |
| Step 3 2026 duration-quartile RMSE | Weibull `2.99%` / CC `23.69%` / 2-bin `10.11%` (AJ-raw `3.27%`) | `2.94%` / `23.69%` / `9.73%` | Match |
| Composite normalized error ratio | Mean of 3 RMSE ratios: Standard `(2.748+4.700+8.058)/3 = 5.17`, Frontier `(2.748+2.958+8.058)/3 = 4.59` | `1.00` vs `4.59` vs `5.17` | Exact match |
| Drop S1 (Disc) alone | CAL-01 `$88.80` (Enh), CHA-04 `$108.85` (Enh), Total `$14.6M` | `$88.81`, `$108.84`, `$14.6M` | Exact match |
| Drop S2 (Strain GLM) alone | ANC-02 `$153.49` (Int), Total `$17.0M` | `$153.48`, `$17.0M` | Exact match |
| Drop S2 (Joint Day HMM) alone | CHA-04 `$123.47` (Enh), Total `$13.4M` | `$123.49`, `$13.4M` | Exact match |
| Drop S3 (CC Deletion) alone | QUE-03 `$64.18` (Std), MEL-05 `$134.01` (Int), Total `$15.8M` | `$64.18`, `$134.01`, `$15.8M` | Exact match |
| Pairwise drops (S1+S2 / S1+S3 / S2+S3) | `$16.4M` / `$17.0M` / `$17.6M` | `$16.4M` / `$17.0M` / `$17.6M` | Exact match |
| Rigorous Standard (All 3 wrong) | CAL-01 `$83.69`, ANC-02 `$194.16`, MEL-05 `$148.07`, QUE-03 `$71.47`, `$18.8M` | `$83.69`, `$194.16`, `$148.08`, `$71.47`, `$18.8M` | Exact match |
| Frontier Combined Trap (D+JointDHMM+CC) | QUE-03 `$63.37`, CHA-04 `$111.30`, AYS-07 `$91.17`, `$10.4M` | `$63.38`, `$111.30`, `$91.17`, `$10.4M` | Exact match |
| Thinnest golden margin in `Combine` | **`CHA-04` USD 12.23** (`ANC-02 12.58`, `CAL-01 12.84`, `QUE-03 15.26`, `MEL-05 15.67`) | `MEL-05` USD 15.67 | **Factual error** (`FIX_NOW`) |

### 3. Gate B Vocabulary and Fact Grounding
Every decisive rule, threshold, weight, date, and schedule is explicitly present in `CAA_BIO_2027_Reserve_Charter.pdf` and `board_biosecurity_minutes_nov2026.docx`. Grepping every distinctive term in `Final Recommendation` (`2027 statutory biosecurity reserve funding`, `Consorcio Acuicola Austral S.A.`, `CAA-BIO-2027`, `Standard Tier`, `Enhanced Tier`, `Intensive Tier`, `subclinical qPCR-positive pathogen prevalence`, `visual bio-audit rejection`, `stock-strain mix`, `post-closure acute-stress mortality`) confirms 100% lexical grounding in the shipped charter and minutes.

---

## Part B: Determinism (Gates C, D, and E)

### 1. Committed Answer and Deciding Steps
- **Committed answer**: Appropriate USD 15.2 million across the 7 commercial zones (`CAL-01` and `CIS-06` Standard at USD 0.8M each; `ANC-02`, `QUE-03`, and `MEL-05` Enhanced at USD 2.0M each; `CHA-04` and `AYS-07` Intensive at USD 3.8M each).
- **Deciding steps**: Three strictly independent estimation steps built on disjoint operational archives:
  1. Step 1: Deconvolving commercial pathogen prevalence under conditional label shift `P(Z | D, C)` instead of covariate-shift discriminative transfer `P_ref(D | Z, C)` or unconditional label shift `P(Z | D)`.
  2. Step 2: Adjusting for sequential adaptive inspection intensification (`streak_clean = 0..5` at ~82% vs `streak_clean >= 6` at ~8.6%) at lot-sequence grain instead of naive inspected strain GLM or endogenous joint `(N_d, R_d)` day-level aggregation.
  3. Step 3: Treating expired `EMERGENCY_WELLBOAT_DIVERSION` spells as independent right-censoring under non-proportional cause-specific hazards instead of complete-case deletion, raw `LOSS/all`, Manski bounds, or coarse 2-bin splitting.

### 2. Alternatives Table (Box Valid Routes, Box Wrong Approaches, Author Notes, Strongest Rivals)

| Alternative | Source | Figure & Call (from code) | Pin (Quoted / Data Check / Standard Practice) | Class |
|---|---|---|---|---|
| Step 1: 11 valid conditional label-shift variants (`SLD_quad`, `SLD_ridge`, `SLD_recent`, `BBSE_soft`, `BBSE_hard p>=0.25`, `BBSE_gls 4/8/12`, `MVN_MLE`, `KDE_MLE`, `Moment_Match`) | Box valid routes #1, #2 | CAL-01 `3.76-5.19%`, QUE-03 `14.99-17.11%`, CHA-04 `35.33-37.15%`; all USD 15.2M (0 flips) | Valid routes (all preserve call; `BBSE_hard_025` CIS-06 `7.94%` vs `7.93%` band -> `FIX_NOW`) | Valid |
| Step 1 extra rival: `BBSE_hard` at `p>=0.50` or `p>=pi_ref`, `SLD_pooled_add` | Judge / choice point | `p>=0.50`: CHA-04 `40.17%`, ANC-02 `5.08%`, AYS-07 `37.78%`; `p>=pi`: CAL-01 `3.66%`; all USD 15.2M (0 flips) | Preserves call (0 flips); `p>=0.50` is high-variance at 20% base prevalence (low TPR), note threshold in Box (`FIX_NOW`) | Valid / band note |
| Step 1 wrong: Calibrated discriminative `P_ref(D\|Z,C)` | Box wrong #1, #2 | CAL-01 `17.79%`, CHA-04 `22.09%`; drops S1 -> USD 14.6M (flips CAL-01, CHA-04) | Standard practice (covariate-shift transfer invalid under prior shift across sites) + Charter Sec 3.1 2026 check: LOSO RMSE `14.00%` vs `2.62%`, 2026 `E[z1\|z,c]` RMSE `0.1024` vs `0.0373` | Forced (data check + standard practice) |
| Step 1 wrong: Unconditional SLD-EM ignoring hydrography | Notes (Step 1) | CAL-01 `19.80%`, CHA-04 `18.33%`; flips CAL-01, MEL-05, CHA-04, AYS-07 | Standard practice (sensor means shift ~1.1 SD across salinity regimes) + Charter Sec 3.1 check: 2026 `E[z1\|z,c]` RMSE `0.9330` vs `0.0373` | Forced (data check + standard practice) |
| Step 2: 11 valid sequential-MAR variants (`HT_IPW`, `Pooled_IPW`, `Streak 7/8`, `Recent 25-26`, `PostStrat`, `StrainCell_IPW`, `YearStrat_IPW`, `Logit_IPW`, `AIPW`, `Seq_MAR_HMM`) | Box valid routes #3, #4 | ANC-02 `41.19-44.67`, MEL-05 `29.32-33.92`, AYS-07 `43.93-48.74`; all USD 15.2M (0 flips) | Valid routes (`Seq_MAR_HMM` MEL-05 `33.92` vs `33.89` band -> `FIX_NOW`) | Valid |
| Step 2 extra rival: Conditional `R_d\|N_d` Day Binomial HMM (strain emissions) | Judge / strongest rival | CAL-01 `19.93`, ANC-02 `44.88`, CHA-04 `24.67`, MEL-05 `31.90`, AYS-07 `44.67`; USD 15.2M (0 flips) | Preserves call (0 flips); ANC-02 `44.88` sits 0.20 above band `44.68` (`FIX_NOW` clarify joint HMM vs R-only HMM) | Valid / band note |
| Step 2 wrong: Strain-stratified GLM on inspected batches | Box wrong #1 | ANC-02 `107.10`, AYS-07 `85.78`; drops S2 -> USD 17.0M (flips ANC-02 to Intensive) | Standard practice (outcome-dependent sampling bias) + Charter Sec 3.1 check: 2026 `P(insp)` RMSE `0.6613` vs `0.0868`, 11.08x post-reject jump | Forced (data check + standard practice) |
| Step 2 wrong: Joint `(N_d, R_d)` production-day Binomial HMM & day-weighted `E[R_d/N_d]` | Box wrong #2 | Joint HMM: ANC-02 `31.03`, CHA-04 `10.21`, MEL-05 `12.06`, AYS-07 `25.21`; drops S2 -> USD 13.4M (flips CHA-04 to Enhanced) | Standard practice (conditioning on endogenous post-reject inspection counts violates daily exchangeability) + Charter Sec 3.1 check: 11.08x within-day jump (`0.0733` -> `0.8114`) refutes exchangeability (`1.00x`), 2026 RMSE `0.4242` vs `0.0868` | Forced (data check + standard practice) |
| Step 3: 11 valid non-proportional survival variants (`Daily_PL`, `Daily_Exp`, `PW 3d/5d/7d/12q`, `AJ_recent`, `Weibull_MLE`, `LogLogistic_MLE`, `Weibull_AFT`, `Spline_Poisson`) + `AJ_pure` (no tail closure) | Box valid route #5 + Judge | QUE-03 `37.49-40.82%`, CAL-01 `26.39-28.88%`, MEL-05 `37.98-39.81%`; all USD 15.2M (0 flips) | Valid routes (`LogLogistic` CIS-06 `20.36%` vs `20.35%` band -> `FIX_NOW`) | Valid |
| Step 3 extra rival: Parametric `LogNormal_MLE` | Judge / strongest rival | CAL-01 `29.51%`, QUE-03 `41.55%`, CHA-04 `32.69%`, AYS-07 `36.53%`; USD 15.2M (0 flips, min margin USD 9.61) | Preserves call (0 flips); widens 3 Step 3 band edges (`FIX_NOW` optional band widening) | Valid / band note |
| Step 3 wrong: Complete-case deletion of wellboat diversions | Box wrong #1, #2 | QUE-03 `17.67%`, MEL-05 `59.04%`; drops S3 -> USD 15.8M (flips QUE-03 Std, MEL-05 Int) | Standard practice (deleting right-censored spells invalid under non-proportional hazards: QUE-03 `k_R=0.76, k_L=2.85`, MEL-05 `k_R=2.66, k_L=0.78`) + Charter Sec 3.1 2026 check: quartile RMSE `23.69%` vs `2.99%` | Forced (data check + standard practice) |
| Step 3 wrong: Raw `LOSS/all`, Manski upper bound, coarse 2-bin median split | Notes (Step 3) | Raw QUE-03 `8.72%`; Manski MEL-05 `81.43%`; 2-bin QUE-03 `21.92%`, MEL-05 `57.31%`; all flip tiers | Charter Sec 2.3 ("ending in MORTALITY_LOSS rather than RECOVERED" post-closure, not treating diversions as 0% or 100% mortality) + 2026 quartile RMSE `10.11%` vs `2.99%` | Stated + Forced |

### 3. Comprehensive Fork List (18 Rows, All Run in Code)

| # | Fork / Convention Tested | Derived Call & Total | Tier Flips | Min Margin (Zone) | Graded Figures Out of Band | Pin (Quoted Charter / Minutes / Data Check) |
|---|---|---|---|---|---|---|
| 1 | Omit statutory 0.10 alerts/cage exposure factor (`w3 = 12.0`) | USD 26.6M | 5 flips (all 7 Intensive) | $104.45 (CIS-06) | 0 component; 7 burdens | **Stated**: Charter Sec 1.3 ("USD 1,200 per acute-stress mortality loss multiplied by the statutory 0.10 alert episodes per stocked cage, equal to 1.2 times...") + `deployment_plan_2027.xlsx` col `statutory_alert_exposure_per_cage = 0.1` |
| 2 | Equal indemnity weights (`1.0 / 1.0 / 1.0`) | USD 10.4M | 3 flips (QUE-03 Std; CHA-04, AYS-07 Enh) | $0.98 (ANC-02) | 0 component; 7 burdens | **Stated**: Charter Sec 1.3 table (`2.0 x prevalence (%)`, `1.0 x rate (/1,000 batches)`, `1.2 x mortality prob. (%)`) |
| 3 | Rounded (integer or 2-dp USD) vs unrounded tier cuts (`75.00`, `125.00`) | USD 15.2M | **0 flips** | $12.21 (CHA-04) | 0 | **Stated**: Charter Sec 1.3 ("unrounded per-cage burden basis: Standard Tier strictly below USD 75.00... Enhanced Tier from USD 75.00 up to strictly below USD 125.00... Intensive Tier at USD 125.00 or higher"). Invariant regardless. |
| 4 | `DRAFT_2026` worksheet instead of `APPROVED_2027` (`deployment_plan_2027.xlsx`) | USD 15.2M | **0 flips** | $9.95 (CHA-04) | S1:1 (CHA-04 `34.98`), S2:1 (AYS-07 `42.77`) | **Stated**: Charter Sec 1.2 ("use the approved APPROVED_2027 worksheet... and exclude the superseded DRAFT_2026 working sheet") + Minutes Item 3 |
| 5 | Historical 2024 to 2026 empirical regime/strain weights instead of 2027 plan | USD 15.2M | **0 flips** | $11.32 (CHA-04) | 0 | **Stated**: Charter Sec 2.1 & 2.2 ("weighted by each zone's approved 2027 hydrographic mooring regime mix" / "approved 2027 stock-strain mix"). Invariant on call and bands. |
| 6 | Retain exact duplicate ingestion rows (522 bio, 638 roster, 87 audit) | USD 15.2M | **0 flips** | $12.14 (CHA-04) | 0 | **Stated**: Charter Sec 1.2 ("Exact duplicate ingestion records... are removed once on primary record keys"). Invariant regardless. |
| 7 | Drop Q1 2024 legacy zone codes instead of mapping via `zone_code_crosswalk.csv` | USD 15.2M | **0 flips** | $11.51 (ANC-02) | S2:1 (1 zone slightly shifted) | **Stated**: Charter Sec 1.2 ("Legacy Q1 2024 zone identifiers... map to canonical zone codes through the master zone code crosswalk") + Minutes Item 3 |
| 8 | Include 3 sentinel stations in commercial reserve appropriation (10 vs 7 sites) | N/A (not in deployment plan) | Excluded by scope | N/A | N/A | **Stated**: Charter Sec 1.1 ("three Valdivia Reference Pathology Institute sentinel monitoring stations... excluded from commercial reserve allocation") + Minutes Item 2 |
| 9 | Include 2,761 interim `MONITORING_HOLD` rows in Step 3 | USD 15.2M | **0 flips** | $11.18 (CHA-04) | 0 | **Stated**: Charter Sec 1.2 ("counted once at terminal resolution (`record_status = TERMINAL_EXIT`, excluding interim `MONITORING_HOLD` status updates)") + data check (100% of holds double-count a terminal episode) |
| 10 | Restrict Step 3 to `onset_date >= 2024-01-01` (drop 713 episodes started late 2023) | USD 15.2M | **0 flips** | $12.26 (ANC-02) | 0 | **Stated + Invariant**: Charter Sec 1.2 counts episodes "at terminal resolution" (`status_date` is strictly `2024-01-01` to `2026-12-31` for all 42,000 rows); restricting `onset_year >= 2024` keeps every zone in band and USD 15.2M. |
| 11 | Step 1 transport family: Discriminative `P_ref(D\|Z,C)` vs Unconditional SLD-EM vs Conditional SLD-EM | Disc: USD 14.6M; Uncond: flips 4 zones | Disc: 2 flips; Uncond: 4 flips | N/A | All 7 S1 OOS | **Forced**: Standard practice + Charter Sec 3.1 2026 verification (`E[z1]` RMSE `0.0373` vs `0.1024` Disc vs `0.9330` Uncond; LOSO `2.62%` vs `14.00%`) |
| 12 | Step 1 estimator family (12 box valid routes + `BBSE_hard p>=0.50`, `BBSE_hard p>=pi_ref`, `SLD_pooled_add`) | USD 15.2M (all 15) | **0 flips** | $10.75 (CHA-04) | 0 on 11/12 box; `BBSE_hard_025` CIS-06 `7.94` vs `7.93`; `p>=0.50` 3 OOS; `p>=pi` 2 OOS | **Valid family**: All 15 preserve exact USD 15.2M call; specify `p>=0.25` threshold for hard BBSE in Box (`FIX_NOW`) |
| 13 | Step 2 sampling grain: Strain GLM vs Joint `(N_d,R_d)` Day HMM vs Conditional `R_d\|N_d` Day HMM vs `audit_date` sort vs Lot-level MAR | GLM: USD 17.0M; Joint HMM: USD 13.4M; R-only HMM & `audit_date`: USD 15.2M | GLM: 1 flip; Joint HMM: 1 flip; R-only & `audit_date`: **0 flips** | R-only $12.93; `audit_date` $12.36 | GLM/Joint HMM: all OOS; `audit_date`: 4 OOS; R-only: 1 OOS (ANC-02 `44.88` vs `44.68`) | **Forced**: Charter Sec 2.2 ("recorded sequentially in the harvest batch roster... by batch identifier") + Charter Sec 3.1 check (11.08x within-day jump, 2026 RMSE `0.0868` vs `0.6613` GLM vs `0.4242` Joint HMM) |
| 14 | Step 2 estimator family (12 box valid sequential-MAR estimators incl. `Seq_MAR_HMM`) | USD 15.2M (all 12) | **0 flips** | $11.55 (ANC-02) | `Seq_MAR_HMM` MEL-05 `33.92` vs `33.89` (0.03 OOS) | **Valid family**: All 12 preserve exact USD 15.2M call; widen MEL-05 upper band to `33.95` (`FIX_NOW`) |
| 15 | Step 3 diversion treatment: Complete-case deletion vs Raw `LOSS/all` vs Manski upper vs Coarse 2-bin vs Non-proportional cause-specific | CC: USD 15.8M (2 flips); Manski/Raw/2-bin: multiple flips | 2+ flips | N/A | All OOS | **Forced**: Charter Sec 2.3 + standard competing-risk survival theory (Weibull `k_R=0.76, k_L=2.85` on QUE-03 vs `k_R=2.66, k_L=0.78` on MEL-05) + Charter Sec 3.1 2026 check (RMSE `2.99%` vs `23.69%` CC vs `10.11%` 2-bin) |
| 16 | Step 3 estimator family & tail closure (12 box valid routes + Pure AJ no-tail + `LogNormal_MLE`) | USD 15.2M (all 14) | **0 flips** | $9.61 (CAL-01, `LogNormal`) | Pure AJ: 0 OOS; `LogLogistic` CIS-06 `20.36` vs `20.35`; `LogNormal` 3 OOS | **Valid family**: All 14 preserve exact USD 15.2M call; state L20 tail-closure rule and widen `CIS-06` (and optionally `LogNormal`) bands (`FIX_NOW`) |
| 17 | Analysis window: Recent 2025 to 2026 (all 3 steps simultaneously) & 2026-only (all 3 steps simultaneously) | 2025-26: USD 15.2M; 2026-only: USD 15.2M | **0 flips** | 25-26: $11.21 (CHA-04); 2026: $8.87 (MEL-05) | 25-26: 0 OOS; 2026-only: S1:2, S2:3, S3:2 | **Stated + Invariant**: Minutes Item 4 ("Final 2024 to 2026 year-end extracts"); 2025 to 2026 stays inside every single band and 2026-only still keeps USD 15.2M with 0 flips |
| 18 | Random seeds / optimization starts (5-fold CV seeds `0, 42, 2027`; `Seq_MAR_HMM` starts `init0, init1, init2`) | USD 15.2M (all seeds) | **0 flips** | $12.13 (CHA-04) | `Seq_MAR_HMM` identical across all 3 starts to `0.00` | Primary pipeline (per-regime SLD-EM, Hajek IPW, 0.1-day AJ) is 100% deterministic; 5-fold CV diagnostic AUC/ECE invariant (`0.7827-0.7833`); state CV seed (`FIX_NOW`) |

### 4. Prompt-Instruction Replay and Population as Named
- Sentence 1 (*"How much 2027 statutory biosecurity reserve funding does Consorcio Acuicola Austral need across its Chilean fjord production zones, and which reserve tier applies to each zone under CAA-BIO-2027?"*): Literally invokes Charter CAA-BIO-2027 Section 1.1 (7 commercial zones, excluding 3 sentinel research stations), Section 1.2 (record conformance), Section 1.3 (`2.0 * S1_% + 1.0 * S2_/1k + 1.2 * S3_%`, unrounded USD 75/125 cuts, USD 0.8M / 2.0M / 3.8M allocations). Pricing the literally named population yields USD 15.2M and the exact golden tier vector. PASS.
- Sentence 2 (*"Report every zone's expected 2027 subclinical pathogen prevalence, visual bio-audit rejection rate, reserve burden per stocked cage, and statutory tier allocation in a CSV summary."*): Aligned with Charter Section 3.2(i) (which also specifies including post-closure acute-stress mortality probability in the CSV summary) and the author's CSV answer block. PASS.
- Sentence 3 (*"A supporting Excel workbook should house the projected post-closure acute-stress mortality probability per alert episode, the 2026 verification checks, and the zone tier sensitivity across reasonable modeling choices."*): Aligned with Charter Section 3.2(ii) and the author's workbook answer block. PASS.

### 5. Margin Analysis (1,728 Cartesian Grid and Golden Margins)
Across all `12 x 12 x 12 = 1,728` Cartesian combinations of the author's valid estimators:
- **Tier flips**: `0 / 1,728`.
- **Per-zone Cartesian burden ranges and minimum margins**:
  - `CAL-01` (Standard, `< $75`): `[$58.88, $66.24]` (spread `$7.35`), min Cartesian margin **`$8.76`** (`$7.46` if Step 3 hits band top `29.97%`), golden margin `$12.84` (`3.30x` 1-at-a-time spread `$3.88`).
  - `ANC-02` (Enhanced, `$75-$125`): `[$84.30, $94.06]` (spread `$9.76`), min Cartesian margin **`$9.30`**, golden margin `$12.58` (`2.32x` 1-at-a-time spread `$5.44`).
  - `QUE-03` (Enhanced, `$75-$125`): `[$86.12, $98.14]` (spread `$12.03`), min Cartesian margin **`$11.12`**, golden margin `$15.26` (`2.83x` 1-at-a-time spread `$5.39`).
  - `CHA-04` (Intensive, `>= $125`): `[$132.95, $139.83]` (spread `$6.88`), min Cartesian margin **`$7.95`** (via `BBSE_gls12`, `Recent_25_26`, `PW_12q`), golden margin **`$12.23`** (thinnest golden margin; `3.37x` 1-at-a-time spread `$3.62`).
  - `MEL-05` (Enhanced, `$75-$125`): `[$105.44, $114.83]` (spread `$9.39`), min Cartesian margin **`$10.17`**, golden margin `$15.67` (`3.34x` 1-at-a-time spread `$4.69`).
  - `CIS-06` (Standard, `< $75`): `[$46.74, $57.23]` (spread `$10.49`), min Cartesian margin **`$17.77`**, golden margin `$24.27` (`3.86x` 1-at-a-time spread `$6.29`).
  - `AYS-07` (Intensive, `>= $125`): `[$150.64, $164.31]` (spread `$13.67`), min Cartesian margin **`$25.64`**, golden margin `$28.22` (`3.96x` 1-at-a-time spread `$7.12`).
- Every zone's golden margin exceeds `2.3x` its 1-at-a-time valid-estimator spread (`min = 2.32x` on `ANC-02`), and every single one of the 1,728 Cartesian crosses stays at least `$7.95` (or `$7.46` at band top) away from any tier cut. Margin gate: **PASS** (with `FIX_NOW` to correct the erroneous `MEL-05` thinnest-margin claim in `Combine`).

---

## Fix (Exact Required Answer-Block Edits)

- **prompt**: `none` (clean, leak-free, unambiguous).
- **input_files**: `none` (clean, zero giveaways, every convention pinned in Charter and Minutes).
- **solution (`submission.md` only - `FIX_NOW`)**:
  1. **`Combine` margin sentence**: Replace *"The thinnest golden margin is MEL-05 at USD 15.67 (3.23x its 48-variant family spread), and the worst Cartesian margin across all 1,728 crosses is USD 7.46 on CAL-01"* with accurate golden margins: state that the thinnest golden margin is **`CHA-04` at USD 12.23** (`137.23 - 125.00`, followed by `ANC-02` at USD 12.58, `CAL-01` at USD 12.84, `QUE-03` at USD 15.26, and `MEL-05` at USD 15.67), and align the reported worst Cartesian margin (`USD 7.95` on `CHA-04` or `USD 7.46` on `CAL-01` with the exact 12th Step 3 variant named).
  2. **`Step-by-Step` Step 3 item 3 (tail-closure sentence)**: Add one explicit sentence stating that on zones whose longest terminal record ends in `EMERGENCY_WELLBOAT_DIVERSION` (`ANC-02`, `QUE-03`, `CIS-06`, leaving residual survival `S_noW(t_max)` of `0.58%`, `1.18%`, and `1.25%`), residual tail survival is closed using the empirical `MORTALITY_LOSS` share over the last 20 non-diverted event times (noting that leaving `S_noW(t_max)` unclosed gives `28.88%`, `38.49%`, and `15.95%`, all inside the stated Step 3 bands and keeping USD 15.2M).
  3. **`Step-by-Step` Step 1 item 2 (hurried shortcut & CV seed)**: Either state the exact optical cutoff that produces `32.52%` on `CAL-01` or replace `(raw optical thresholding files CAL-01 at 32.52%)` with an explicitly defined, directly reproducible threshold (e.g., `z1 > 1.0` files `CAL-01` at `45.91%`, or `z1 > sentinel 80th percentile` files `CAL-01` at `32.37%`). Also state the 5-fold sentinel CV split seed used for `AUC 0.782, ECE 0.0043`.
  4. **`Step-by-Step` Step 2 item 2 and `Alternatives Box` wrong approach #2 (Day-level HMM wording)**: Qualify "two-state Binomial HMM" as a **joint `(N_insp,d, R_d)` production-day two-state Binomial HMM** (jointly modeling daily inspection counts `N_insp,d` and rejections `R_d` under daily exchangeability), distinguishing it from a conditional-only `R_d | N_insp,d` daily Binomial HMM (`ANC-02 44.88, MEL-05 31.90, AYS-07 44.67, CHA-04 24.67`, which does not collapse).
  5. **`Supplementary Q4a` & `Step-by-Step` Step 3 item 1 (prose precision)**: Clarify in Q4a that sentinel reference parameters for `LOSO RMSE 2.61% vs 14.00%` and `2026 E[z_1 | zone, regime] RMSE 0.0373 vs 0.1025 vs 0.9331` use the full 2024 to 2026 sentinel archive while commercial cell prevalences are fitted on 2024 to 2025 (or report strict 2024 to 2025 sentinel figures: LOSO `3.19% vs 13.95%` and 2026 `E[z_1]` `0.0386 vs 0.1042 vs 0.9330`). In Step 3 item 1, clarify `remapped 3,786 Q1 2024 legacy zone codes across the ledger (3,527 among the 42,000 terminal exits) and excluded 2,761 interim MONITORING_HOLD updates`.
  6. **`Alternatives Box` & `Supplementary Questions` band edges**: Specify threshold `p >= 0.25` for hard BBSE in valid route #1, and widen the tightest band edges by 0.01 to 0.80 units to enclose all reproduced valid variants cleanly (`Step 1 CIS-06` upper `7.93% -> 7.95%`; `Step 2 MEL-05` upper `33.89 -> 33.95` and optionally `ANC-02` upper `44.68 -> 44.90`; `Step 3 CIS-06` upper `20.35% -> 20.40%`, and optionally cover `LogNormal_MLE` on `QUE-03 41.55%`, `CHA-04 32.69%`, `AYS-07 36.53%`).
