# Determinism Audit Report — `ag_task15` (Holistic Audit v6, `determinism` mode)

In-house pre-platform replay of Holistic Audit v6 (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`, Step 0, Part A, and Part B, supplemented by Gates A–E of `guidelines/determinism_judge_system_prompt.md`), run `2026-12-17T02:12:30` from isolated workspace `/tmp/holistic-ag_task15-determinism-arkptx6f`.

- **Manifest MD5s**:
  - `prompt.txt`: `9ad0d1e063c022578550d7015c5b842f`
  - `target.zip`: `22d6ea868a227bab6c028161129c48c2`
  - `submission.md`: `b703c2e2e09e20d3c6e411dc4d6576a5`
  - Input files audited: `14` under `inputs/`; answer fields audited: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths`.

---

## Summary Verdict & Audit Lines

- **Verdict**: `NOT_DETERMINISTIC`
- **Disposition**: `SEND_BACK`
- **correctness**: `correct` (every primary figure, Combine valuation, shortcut figure, and wrong-approach claim reproduces from the shipped files; minor answer-block band/completeness gaps noted under Fix)
- **figures_checked**: `48` (12 primary deciding figures across Steps 1–3, 15 Combine tier gross/cost/net & margin figures, 13 Step-by-Step shortcut/diagnostic figures, and 8 Alternatives-box valid/wrong-approach figures)
- **mismatches**: `0` primary arithmetic errors; `5` minor answer-block / band consistency items:
  1. Supplementary Answers 3d (`Tier_C: 89.33%`) and 3e (`Tier_E: 97.33%`) omit bands, yet Alternative #6 lists `2-decimal rounded state replay` (which yields `Tier_C = 90.00%`, 135/150) and `equal-alpha EWMA (0.24, 0.24)` (which yields `Tier_C = 88.67%`, 133/150, and `Tier_E = 98.00%`, 147/150) while claiming `"lands inside every Step 3 band"`.
  2. Supplementary Answers under `cairndesk_fy2027_tier_evaluation.csv` describe only column headers without printing the five tiers' gross retained ARR and net surplus values (those values appear only in `Combine`), and report USD thousands while Policy CD-OPS-2027-04 Sections 1–2 and `fy2027_package_tiers_and_arr_book.xlsx` denominate ARR and costs in USD.
  3. Step 2 band edges slightly clip two defensible global variants that still select `Tier_C`: `ARR-weighted Day-FE+X 2SLS` (`+5.99 pp` overall, `0.02 pp` below the `6.01 pp` lower bound) and `Pooled 2SLS+X` (`+6.90 pp` Enterprise, `0.10 pp` above the `6.80 pp` upper bound).
  4. Minor sub-specification provenance gaps in the Alternatives box: Alt 2 `calendar-week-demeaned REML` (`$12,528.2k / 135.32 / 82.41` vs `$12,534.9k / 135.39 / 82.45` with fixed primary `sig2` or `$12,635.0k / 136.47 / 83.12` with updated `ssw` or `$13,099.0k / 141.64 / 86.48` joint 51-week-FE REML); Alt 4 `Mantel-Haenszel Enterprise +5.85 pp` requires excluding days with `< 2` reached/unreached Enterprise tickets (standard all-valid-day MH gives `+5.90 pp`); Alt 5 `heavy-overflow +7.17 pp` does not name its threshold (`overflow >= 16` tickets, `298` days).
  5. Combine and Alt 6 cite `"minimum margin USD 36.7 thousand across all 22 defensible specification combinations"` — `$36.6k–$36.7k` is the one-at-a-time minimum (primary Step 1 & Step 3 + heavy-overflow Step 2 `+7.17 pp`), whereas the full simultaneous Cartesian product across the author's listed valid routes reaches a minimum margin of `$21.0k` (`Separate-seg REML + Heavy-overflow +7.17 + Equal-alpha 0.24`, still `Tier_C`, `0/126` flips).
- **decision_reproduces**: `yes` under global capacity-cutoff Day-FE 2SLS (`Tier_C`, `$266.1k` vs `Tier_E $205.5k`, margin `$60.6k`); **`no`** under the strongest causal-inference rival (Continuity-Based Fuzzy RDD on `arrival_seq - daily_ticket_capacity` and narrow local-randomization bandwidths -> **`Tier_A`**).
- **determinism**: `not_pinned`
- **unpinned_forks**:
  1. **Step 2 Continuity-Based Local Linear Fuzzy RDD (`arrival_seq - daily_ticket_capacity`) — FLIPS CALL TO `Tier_A` (NO PIN FOUND)**:
     - Full-overflow Day-FE + X interacted linear Fuzzy RDD, uniform kernel (`N = 17,883`): `LATE = +4.41 pp` (centered at `0.5`, `SE = 2.08 pp, p = 0.034`) / `+4.33 pp` (centered at `0`) -> **`Tier_A`** (`$85.1k` vs `Tier_C $82.4k`, `+$2.7k`; at `+4.33 pp`: `$81.5k` vs `$75.0k`, `+$6.5k`).
     - Full-overflow Day-FE + X interacted linear Fuzzy RDD, triangular kernel (`N = 17,883`): `LATE = +4.02 pp` (`SE = 2.15 pp`) -> **`Tier_A`** (`$68.3k` vs `Tier_C $47.3k`, `+$21.0k`).
     - Full-overflow Day-FE + X common linear Fuzzy RDD, triangular kernel (`N = 17,883`): `LATE = +4.26 pp` (`SE = 2.06 pp, p = 0.039`) -> **`Tier_A`** (`$78.7k` vs `Tier_C $68.9k`, `+$9.7k`).
     - Standard pooled Fuzzy RDD + X (`rdrobust`-style, `N = 17,883`): uniform `+4.09 pp` (`SE = 2.09 pp`) -> **`Tier_A`** (`+$17.7k`); triangular `+3.82 pp` (`SE = 2.17 pp`) -> **`Tier_A`** (`+$30.4k`).
     - Local-linear Fuzzy RDD (`bw = 25, 20, 16, 12, 10`, Day-FE + X or pooled, uniform or triangular): `+1.71 pp` to `+4.75 pp` -> **`Tier_A`** in 23 of 24 pooled specifications and 11 of 12 Day-FE+X interacted/triangular specifications (e.g., `bw = 20` Day-FE+X triangular `+3.23 pp` -> **`Tier_A`** by `+$53.2k`).
  2. **Step 2 Narrow Local-Randomization Cutoff Bandwidths (no linear slope, Day-FE + X) — FLIPS CALL TO `Tier_A` (NO PIN FOUND)**:
     - Symmetric `|dist - 0.5| <= 12` (`N = 8,160`): `+4.41 pp` (`SE = 1.53 pp`) -> **`Tier_A`** (`+$2.7k`).
     - Symmetric `|dist - 0.5| <= 8` (`N = 5,440`): `+4.22 pp` (`SE = 1.87 pp`) -> **`Tier_A`** (`+$11.6k`).
     - `|arrival_seq - cap| <= 6` (`N = 4,420`): `+3.29 pp` (`SE = 2.05 pp`) -> **`Tier_A`** (`+$52.1k`); `<= 5` (`N = 3,740`): `+3.30 pp` -> **`Tier_A`** (`+$52.0k`).
     - Even `|arrival_seq - cap| <= 15` (`+5.74 pp`, `N = 10,520`), `<= 14` (`+5.28 pp`), `<= 12` (`+4.81 pp`), `<= 10` (`+5.26 pp`) exit the Step 2 band `[6.01, 7.40]` (while keeping `Tier_C`).
  3. **Gate C Sampling-Uncertainty Corridor Overlap**: Holding Step 1 (`$12,933.54k`) and Step 3 fixed, `Tier_C` beats `Tier_A` iff `LATE > +4.467 pp` and beats `Tier_E` iff `LATE < +8.271 pp`. The primary Day-FE + X 2SLS 95% confidence interval is `[+4.31 pp, +8.59 pp]` (HC0, `SE = 1.09 pp`) / `[+4.45 pp, +8.45 pp]` (day-clustered across 340 days, `SE = 1.02 pp`), straddling **both** deciding thresholds (`1.94` cluster SEs above `Tier_A` and `1.79` cluster SEs below `Tier_E`).
- **giveaways**: `none` (all 14 files scanned, including PDF text/tables, XLSX sheets/comments, SQLite, distractors; zero golden figures, method names, or recommendations leaked; every distinctive term in Final Recommendation appears in the shipped documents).
- **Template closeout boilerplate check (Rule 8)**: `PASS` — zero `F1`/`F2`/`F3` closed-archive checklists, `"drop-one lattice"`, `"Cartesian method grid"`, or `"0/N flips"` in `submission.md`.

---

## Step 0: Pre-Flight

1. **Answer present**: `PASS`. Final Recommendation, Supplementary Questions, Step-by-Step (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives are all populated with computed figures. (Minor note: `cairndesk_fy2027_tier_evaluation.csv` figures are stated in `Combine` rather than repeated under Supplementary Questions.)
2. **Inputs belong to this task**: `PASS`. All entities (`CairnDesk Inc.`, `Policy CD-OPS-2027-04`, `Tier_A`–`Tier_E`, `FY2027`, `Save-Desk`, `PulseGuard`), schemas, dates (`2024-01-25`–`2026-12-30`), and 14 filenames match the prompt and answer blocks exactly. Three unlabelled distractors (`feature_flag_rollouts_2026.json`, `marketing_web_funnel_2026.tsv`, `nps_quarterly_verbatims_2026.csv`) contain zero leaks or contradictions.

---

## Part A: Independent Derivation & Solution Correctness (Gates A & B)

All figures below were derived in isolated Python (`python3 -I`) directly from `inputs/` before comparing to the author's blocks.

### Primary Deciding Figures Reconciliation

| Step / Item | Independently Derived | Author's Value | Band (Author) | Status |
|---|---|---|---|---|
| **Step 1**: Total renewal book ARR (900 ws: 560 MM, 340 ENT) | `$82,769.16k` | `USD 82,769.16 thousand` | Exact | Agree |
| **Step 1**: Seg REML parameters (`mu_MM`, `mu_ENT`, `tau`, `sigma`) | `62.66%`, `62.70%`, `7.55 pp` (`56.98`), `14.95 pp` (`223.50`) | `62.66%`, `62.70%`, `7.55 pp` (`56.98`), `14.95 pp` (`223.50`) | — | Agree |
| **1a**: Expected total vulnerable workspaces (`< 55.0%`) | `139.80` (`139.7990`) | `139.80` | `134.0–141.8` | Agree |
| **1b**: Expected vulnerable FY2027 renewal ARR | `$12,933.54k` (`$12,933,540`) | `USD 12,933.5 thousand` | `$12,370.0k–$13,340.0k` | Agree |
| **1c**: Expected vulnerable Mid-Market workspaces | `85.33` (`85.3323`) | `85.33` | `77.01–87.12` | Agree |
| **2a**: Overall Save-Desk 12m renewal lift (Day-FE+X 2SLS, 340 ovf d) | `+6.45 pp` (`+6.4483`, ITT `+4.07`, FS `0.631`) | `+6.45 pp` | `6.01–7.40 pp` | Agree (unpinned vs RDD) |
| **2b**: Mid-Market Save-Desk lift | `+6.54 pp` (`+6.5380`, ITT `+3.81`/`+3.82`) | `+6.54 pp` | `5.88–8.13 pp` | Agree |
| **2c**: Enterprise Save-Desk lift | `+6.17 pp` (`+6.1707`, ITT `+4.36`) | `+6.17 pp` | `4.82–6.80 pp` | Agree |
| **Step 3**: Recovered EWMA parameters (`alpha_m`, `alpha_v`, floor) | `0.240005`, `0.279992`, `2.00` (100.00% audit replay, `0/57,600` mism) | `0.2400`, `0.2800`, `2.00` | — | Agree |
| **3a**: Tier_D (dial `2.75`) spiral capture | `56.00%` (`84/150`) | `56.00%` | `53.50%–56.50%` | Agree |
| **3b**: Tier_A (dial `2.45`) spiral capture | `66.67%` (`100/150`) | `66.67%` | `66.50%–67.50%` | Agree |
| **3c**: Tier_B (dial `2.25`) spiral capture | `73.33%` (`110/150`) | `73.33%` | `72.50%–73.50%` | Agree |
| **3d**: Tier_C (dial `1.95`) spiral capture | `89.33%` (`134/150`) | `89.33%` (`134 of 150`) | *Missing band* | Agree (band gap) |
| **3e**: Tier_E (dial `1.60`) spiral capture | `97.33%` (`146/150`) | `97.33%` (`146 of 150`) | *Missing band* | Agree (band gap) |
| **Combine**: Tier_A Gross / Cost / Net (`$k`) | `278.00 / 105.0 / 173.00` | `278.0 / 105.0 / 173.0` | — | Agree |
| **Combine**: Tier_B Gross / Cost / Net (`$k`) | `391.42 / 215.0 / 176.42` | `391.4 / 215.0 / 176.4` | — | Agree |
| **Combine**: Tier_C Gross / Cost / Net (`$k`) | `581.12 / 315.0 / 266.12` | `581.1 / 315.0 / 266.1` | — | Agree |
| **Combine**: Tier_D Gross / Cost / Net (`$k`) | `439.01 / 355.0 / 84.01` | `439.0 / 355.0 / 84.0` | — | Agree |
| **Combine**: Tier_E Gross / Cost / Net (`$k`) | `795.51 / 590.0 / 205.51` | `795.5 / 590.0 / 205.5` | — | Agree |
| **Main Call**: Winning tier & runner-up margin | `Tier_C` over `Tier_E` by `$60.61k` | `Tier_C` over `Tier_E` by `$60.6k` | — | Agree (under primary) |

### Verification of Every Step-by-Step Hurried Figure, Valid Route, and Wrong Approach (Rule 3)

- **Step 1 hurried figures**:
  - Raw workspace averages `< 55.0%`: `211.0` ws (`127.0` MM), `$20,009.48k` ARR, variance ratio `2.033` (ddof=0) -> **Exact match** (`211.0`, `127.0`, `$20,009.5k`, `2.033`). Alone in Combine -> `Tier_E $640.7k` (**Exact match**).
  - REML BLUP point thresholding `< 55.0%`: `77.0` ws (`42.0` MM), `$7,921.11k` ARR, variance ratio `0.527` (ddof=0) vs `0.999` posterior predictive -> **Exact match** (`77.0`, `42.0`, `$7,921.1k`, `0.527`, `0.999`). Alone in Combine -> `Tier_A $65.3k` vs `Tier_C $40.9k` (**Exact match**).
- **Step 2 hurried figures**:
  - All 700d Day-FE + X OLS (using `log_arr + is_ent`, dropping `UNREACHABLE_ADMIN`): `+7.89 pp` (`+9.16` MM, `+6.33` ENT), `exec_sponsor_score` SMD (full-archive SD) = `0.4082` -> **Exact match**.
  - Overflow 340d Day-FE + X OLS (dropping `UNREACHABLE_ADMIN`): `+18.44 pp` (`+19.99` MM, `+16.28` ENT), `exec_sponsor_score` SMD = `0.4109` vs `0.0039` full queue -> **Exact match**. Alone in Combine -> `Tier_E $1,685.0k` (**Exact match**).
- **Step 3 hurried figures**:
  - Static re-thresholding logged z-scores: `99.9948%` (`99.99%`, `3` rounding-edge mismatches out of `57,600`) at incumbent `1.85`; counterfactual captures `Tier_D 91.33%, Tier_A 92.00%, Tier_B 92.00%, Tier_C 92.00%, Tier_E 97.33%` -> **Exact match**. Alone in Combine -> `Tier_D $361.0k` vs `Tier_C $283.5k` (**Exact match**).
  - Flagged-day mean transition RMSE: `0.0000` (`max|dM| = 0.0000`) vs `2.8433` if updated unexcluded -> **Exact match**.
  - Mean-only recursive update (fixed logged SD): `Tier_D 67.33%, Tier_A 78.00%, Tier_B 84.00%` -> **Exact match**.
  - Post-triage cleaned telemetry replay: `Tier_D 3.33%, Tier_A 6.00%` (historical audit alert agreement collapses to `84.03%`, `9,196` mismatches) -> **Exact match**.
- **Alternatives Box Valid Routes (1–6)**:
  - **Alt 1**: Full ML (`$12,904.28k`, `139.47` ws, `85.12` MM) & Pooled REML (`$12,927.96k`, `139.59` ws, `85.07` MM) -> **Exact match**, inside bands, `Tier_C`.
  - **Alt 2**: Unweighted MoM (`$13,034.94k`, `140.51` ws, `85.43` MM) -> **Exact match** (note: classic ANOVA/DL weighted MoM gives `$12,861.6k–$12,877.6k`, also inside band); Calendar-week-demeaned REML gives `$12,534.9k` (`135.39` ws, `82.45` MM) with fixed `sig2_reml` or `$12,635.0k` (`136.47` ws, `83.12` MM) with updated `ssw` (vs author `$12,528.2k / 135.32 / 82.41`, `0.05%` diff; all inside bands, `Tier_C`).
  - **Alt 3**: Parameter-marginalized HB (`$12,905.5k`, `139.50` ws, `85.16` MM under Jeffreys prior; `$12,931.0k` flat-SD; 3 MCMC importance-sampling seeds `42/101/2027` give `$12,894k–$12,910k`, zero seed sensitivity) & Separate-seg REML (`$13,179.13k`, `136.88` ws, `78.69` vs `78.70` MM) -> **Match**, inside bands, `Tier_C`.
  - **Alt 4**: Day-FE 2SLS no-X (`+6.27 / +6.45 / +5.90 pp`) -> **Exact match**; Mantel-Haenszel (`+6.27 / +6.45 / +5.90 pp` all valid days; `+5.85 pp` ENT when skipping days with `< 2` reached/unreached Enterprise rows) -> **Match**, inside bands, `Tier_C`.
  - **Alt 5**: Local bandwidth `|seq - cap| <= 20` (`+6.47 pp`) & `<= 16` (`+6.24 pp`) -> **Exact match**; Heavy-overflow days (`overflow >= 16`, `298` days -> `+7.17 pp`) -> **Exact match** (threshold unstated in box), inside band, `Tier_C`.
  - **Alt 6**: Median-ratio (`0.240000, 0.279990`) & Trimmed-OLS (`0.239998, 0.279988`) -> exact `56.00%, 66.67%, 73.33%, 89.33%, 97.33%`; 2-decimal rounded replay -> `56.00%, 67.33%, 73.33%, 90.00%, 97.33%` (**`Tier_C = 90.00%` differs from exact `89.33%` where no band is stated!**); Equal-alpha `(0.24, 0.24)` -> `54.00%, 66.67%, 72.67%, 88.67%, 98.00%` (**`Tier_C = 88.67%` and `Tier_E = 98.00%` differ from point values with no bands!**). All select `Tier_C`.
- **Alternatives Box Wrong Approaches (1–2)**:
  - **Wrong Approach 1** (BLUP + Ovf OLS drop UNR + Static z-score): `Tier_D $899.0k` vs `Tier_C $733.2k` -> **Exact match**; all three empirical refutation checks (`0.527` variance collapse, `0.4109` vs `0.0039` SMD, `0.0000` vs `2.8433` flagged RMSE) verified.
  - **Wrong Approach 2** (Raw avg + All-700d OLS drop UNR + Static z-score): `Tier_D $1,000.2k` vs `Tier_C $817.8k` -> **Exact match**; all three empirical refutation checks (`2.033` variance over-dispersion, `0.4082` SMD, flagged freeze) verified.

### Gate B Check (Grounded Facts & Distinctive Vocabulary)

- Every rule, formula, floor (`55.0%`), intervention unit (`CONTACTED_RESCUE_COMPLETE`), warm-up (`20` business days), incumbent dial (`1.85`), spiral window (`11` business days, onset through collapse inclusive), live intake telemetry requirement, tie-break rule (lower annual operating cost), and commercial tier schedule (`Tier_A`–`Tier_E`) is explicitly verified in `cairndesk_fy27_retention_operating_plan.pdf` (both pages extracted visually and programmatically, zero dropped tables) and `fy2027_package_tiers_and_arr_book.xlsx` (zero hidden sheets or comments).
- Distinctive vocabulary scan of Final Recommendation against shipped files: `Tier_C` (3 hits), `Core Pulse` (2), `Tier_A`–`Tier_E` names (2–3 each), `Save-Desk` (7), `PulseGuard` (5), `55.0%` (3), `severe churn` (3), `spiral` (43) — **100% grounded**.

---

## Part B: Determinism Audit & 28-Row Fork Battery (Gates C, D, E)

### 1. Fork List & Strongest Rivals (28 Rows Run in Code)

| # | Step | Fork / Rival Specification | Source | Graded Figures (from Code) | Leaves Band? | Call (Margin) | Pin / Refutation |
|---|---|---|---|---|---|---|---|
| 1 | S1 | Renewal population & zero exclusions (`N = 900`, all `2027-01..2027-12`) | Choice point | `139.80` ws, `$12,933.5k`, `85.33` MM | No | `Tier_C` (`$60.6k`) | **Stated**: Policy Sec 2 (`"zero account exclusions"`). |
| 2 | S1 | Floor `< 55.0%` vs `<= 55.0%` | Choice point | Identical (`0` ws at `55.00%`; continuous CDF) | No | `Tier_C` (`$60.6k`) | **Stated**: Policy Sec 2 (`"strictly below 55.0%"`). |
| 3 | S1 | Zero-filling unmonitored pre-rollout weeks (52 wks) | Choice point | `900.0` ws, `$82,769.2k` | Yes | `Tier_E` | **Stated**: Policy Sec 2 (`"unmonitored weeks rather than zero-usage weeks"`). |
| 4 | S1 | Full ML / Pooled REML / Pooled ML + posterior tail | Box Alt 1 | `$12,904.3k` / `$12,928.0k` / `$12,913.6k` | No | `Tier_C` (`$60.7k–$61.1k`) | Valid route (inside band). |
| 5 | S1 | Unweighted MoM / DL MoM / ANOVA MoM + posterior tail | Box Alt 2 | `$13,034.9k` / `$12,877.6k` / `$12,861.6k` | No | `Tier_C` (`$58.9k–$61.5k`) | Valid route (inside band). |
| 6 | S1 | Calendar-week-demeaned REML / Joint 51-week-FE REML | Box Alt 2 / You | `$12,635.0k` (`136.47`) / `$13,099.0k` (`141.64`) | No | `Tier_C` (`$57.9k–$65.6k`) | Valid route (inside band); `v3` jump vanishes (`t = -0.13`) once seasonal `sin/cos` is included. |
| 7 | S1 | Hierarchical Bayes (Jeffreys / flat-SD / flat-var) & Separate-seg REML | Box Alt 3 | `$12,905.5k`–`$12,956.3k`; Sep `$13,179.1k` | No | `Tier_C` (`$56.5k–$61.1k`) | Valid route (inside band; 3 MC seeds identical). |
| 8 | S1 | Covariate-adjusted REML (region, log ARR, log seats, `n_i`) | Choice point | `138.60` ws, `$12,760.9k`, `84.77` MM | No | `Tier_C` (`$63.5k`) | Valid route (inside band). |
| 9 | S1 | **Strong Rival**: Smooth flexible priors (2-comp GMM / Student-t / Efron g-model deg 4) | Strong rival | GMM `$12,977.2k`; t `$12,610.1k` (`df=3.7e5`); Efron `$13,172.4k` (`142.3` ws) | Only Efron WS `+0.5` | `Tier_C` (`$56.7k–$66.0k`) | Confirms Gaussian latent distribution (`Student-t df -> inf`; `logL` diff `< 0.8`). |
| 10 | S1 | **Strong Rival**: Logit-Normal REML (`theta < logit(0.55)` / `E[Y] < 55`) | Strong rival | `$12,182.8k` / `$13,864.0k` | Yes (ARR) | `Tier_C` (`$73.1k` / `$45.2k`) | **Refuted by data**: exact marginal `logL` on `y`-scale is `-566.80` worse than Normal-Normal (`AIC > 1,130` worse; residuals Gaussian `skew=-0.088, kurt=-0.100`). Call unchanged. |
| 11 | S1 | **Strong Rival**: Discrete Kiefer-Wolfowitz NPMLE (5000 EM iters) | Strong rival | `89.41` ws, `$8,385.4k`, `54.15` MM | Yes | `Tier_A` (`$13.5k`) | **Refuted by data / standard practice**: discrete-atom step-function artifact placing point masses at `48.0` and `58.0` straddling `55.0` (`+1.77 logL` for 7+ params -> BIC `> 28` points worse than Normal-Normal); smooth flexible priors (#9) all give `$12.6M–$13.2M` (`Tier_C`). |
| 12 | S1 | Exposure weighting: ARR-weighted ML (shared `tau`) / Louis Constrained Bayes | Choice point | ARR-wt `$13,512.8k` (`148.2` ws); Louis CB `$13,856.4k` (`142.0` ws) | Yes | `Tier_C` (`$51.0k` / `$45.3k`) | Refuted by standard practice (ARR-wt distorts shared `tau` across segments, `var_pp/tau2=0.964`; thresholding CB is suboptimal vs exact posterior expectation `E[I(theta<55)|y]`). Call unchanged. |
| 13 | S2 | Save-Desk day inclusion: All 700d Day-FE+X **2SLS** (retain `UNREACHABLE_ADMIN`) vs 340 ovf days | Choice point | `+6.46 pp` (`+6.55` MM, `+6.19` ENT) | No | `Tier_C` (`$60.4k`) | Identical to primary (`0.01 pp` diff; non-overflow days have zero `Z` variation). |
| 14 | S2 | Cutoff definition: `arrival_seq <= cap` vs `attempt_timestamp_utc != ""` vs `disp != SHIFT_OVERFLOW` | Choice point | `0` mismatches across all `28,793` rows | No | `Tier_C` (`$60.6k`) | **Forced** (100% identity in `savedesk_queue_attempts_2025_2026.csv` & shift calendar). |
| 15 | S2 | Unreachable handling: drop `UNREACHABLE_ADMIN` (OLS) / as-treated OLS keeping `UNREACHABLE_ADMIN` | Box Wrong 1–2 | `+18.44 pp` / `+24.42 pp` | Yes | `Tier_E` | **Refuted by data**: breaks pre-cutoff `exec_sponsor_score` balance (`SMD = 0.4109` / `1.3352` vs `-0.0039` full queue in `billing_renewal_outcomes.db`). |
| 16 | S2 | Date-cut wording: `renewal_recorded_date <= 2026-09-30` (`N=16,433`) vs `queue_date <= 2026-09-30` | Choice point | `+6.34 pp` (`+6.75` MM, `+5.58` ENT) | No | `Tier_C` (`$64.2k`) | Inside every Step 2 band; call unchanged. |
| 17 | S2 | Global IV variants: Day-FE no-X / MH / Pooled Wald / Pooled 2SLS+X / Hajek IPW-IV / Logit AIPW-IV | Box Alt 4 / Strong rival | `+6.27` / `+6.27` / `+6.35` / `+6.65` (ENT `+6.90`) / `+6.24` / `+6.37 pp` | Only Pooled+X ENT (`+0.10`) | `Tier_C` (`$54.0k–$67.4k`) | All global/semiparametric IV designs tightly cluster at `+6.24–+6.65 pp` and select `Tier_C`. |
| 18 | S2 | ARR-weighted Day-FE+X 2SLS | Choice point | `+5.99 pp` (`+7.22` MM, `+5.29` ENT) | Overall `-0.02 pp` | `Tier_C` (`$71.6k`) | Zero ARR heterogeneity (`D * log_arr` `t = +0.098, p = 0.92`); call unchanged; slight lower-band clip. |
| 19 | S2 | **Strong Rival**: One-Sided Bivariate Probit MLE (no Day-FE) | Strong rival | `LATE = +8.64 pp` (`ATE = +9.07 pp`) | Yes | `Tier_E` (`$12.3k`) | **Refuted by data**: parametric joint normality violates observed nonparametric reduced-form ITT (`+5.28 pp` predicted vs `+3.99 pp` observed in `billing_renewal_outcomes.db`, `+1.70 SE` discrepancy; Z=1-only fit yields `+44.75 pp` purely from normality); nonparametric Logit AIPW-IV gives `+6.37 pp` (`Tier_C`). |
| 20 | S2 | **STRONGEST RIVAL — Continuity-Based Fuzzy RDD (Full Overflow, `N = 17,883`, Day-FE + X, linear `arrival_seq - cap`)** | **Strong rival / Choice point** | Interacted unif `+4.41 pp` (`+4.33` at `0`); Interacted tri `+4.02 pp`; Common tri `+4.26 pp`; Pooled+X unif `+4.09 pp` / tri `+3.82 pp` | **YES** | **FLIPS TO `Tier_A`** (`+$2.7k` to `+$30.4k`) | **NO PIN FOUND** — see analysis below. |
| 21 | S2 | **STRONGEST RIVAL — Local-Linear Fuzzy RDD (`bw = 25, 20, 16, 12, 10`, Day-FE+X or Pooled, unif/tri)** | **Strong rival / Choice point** | `+1.71 pp` to `+4.75 pp` (e.g., `bw=20` FE+X tri `+3.23 pp`, `bw=16` FE+X tri `+3.51 pp`) | **YES** | **FLIPS TO `Tier_A`** (`+$45k–$56k`, 34/36 specs) | **NO PIN FOUND** — see analysis below. |
| 22 | S2 | **Narrow Local-Randomization Bandwidths (no slope, Day-FE+X)**: `|seq-cap| <= 15, 12, 10, 6, 5`; sym `|dist-0.5| <= 12, 8` | **Box Alt 5 extension** | `<=15`: `+5.74`; `<=12`: `+4.81` (sym `+4.41`); `<=8` sym: `+4.22`; `<=6`: `+3.29`; `<=5`: `+3.30 pp` | **YES** | **FLIPS TO `Tier_A`** at sym `<=12`, `<=8`, `<=6`, `<=5` (`+$2.7k–$52.1k`) | **NO PIN FOUND** — author's own Alt 5 stopped at `bw <= 16` (`+6.24 pp`); tighter valid windows exit band and flip call. |
| 23 | S3 | Warm-up init (`ddof1` vs `ddof0` vs `audit_day19` vs `ewma_day0`) & EWMA recovery (OLS / med-ratio / trim-OLS) & `<` vs `<=` & SD floor `2.00` vs `0.01` | Box Alt 6 / Choice point | All 8 give exact `56.00 / 66.67 / 73.33 / 89.33 / 97.33%` | No | `Tier_C` (`$60.6k`) | **Forced** (`ddof1`/`audit_day19` achieve `100.0000%`, `0/57,600` audit mismatches at `1.85`). |
| 24 | S3 | 2-decimal rounded state replay & Equal-alpha EWMA `(0.24, 0.24)` / `(0.26, 0.26)` | Box Alt 6 | Round2: `Tier_A 67.33%, Tier_C 90.00%`; Eq(0.24): `Tier_D 54.00%, Tier_B 72.67%, Tier_C 88.67%, Tier_E 98.00%` | **Yes (3d/3e lack bands)** | `Tier_C` (`$47.6k–$65.0k`) | Call invariant; **FIX_NOW** to add bands on 3d/3e (or note equal-alpha has `892` audit mismatches vs `0`). |
| 25 | S3 | Raw intake vs `telemetry_post_triage_cleaned.csv` & Unfrozen EWMA & Mean-only & Static z-score | Box Wrong / Choice point | Cleaned `3.33%` Tier_D (`84.03%` hist agree); Unfrozen `48.67%` (`89.55%`); Mean-only `67.33%`; Static `91.33%` | Yes | Flips (`Tier_D` on static) | **Stated & Forced**: Policy Sec 4 pins live intake; `alert_engine_audit_2026.ndjson` proves exact `0.0000` flagged-day freeze and `0` mismatches for full `(0.24, 0.28)` replay. |
| 26 | S3 | 11-day spiral window endpoints (`[onset, collapse]` vs `[onset, collapse)` vs `(onset, collapse]`) & ARR-weighted capture | Choice point | Excl end: identical; Excl start: `54.0 / 64.67 / 71.33 / 89.33 / 97.33%`; ARR-wt: `55.62 / 64.86 / 70.85 / 89.74 / 97.60%` | Yes (excl start / ARR-wt) | `Tier_C` (`$60.6k–$61.1k`) | **Stated**: Policy Sec 1 & Sec 4 pin `"onset date through collapse date inclusive"` and `"share of documented severe churn spirals"`. Call invariant. |
| 27 | Comb | Segment-specific lift valuation (`MM_ARR * lift_MM + ENT_ARR * lift_ENT`) | Choice point | Effective lift `+6.29 pp` (vs overall `+6.45 pp`) | No | `Tier_C` (`$65.7k`) | **Stated**: Policy Sec 1 explicitly specifies `"overall incremental 12-month renewal probability"`. Call invariant. |
| 28 | Comb | Rounding path (unrounded floats vs rounded displayed inputs) & tie-break | Choice point | Unrounded `Tier_C $266.12k` vs `Tier_E $205.51k`; rounded inputs `$266.26k` vs `$205.70k` (`$0.14k` diff, no tie) | No | `Tier_C` (`$60.6k`) | Invariant; tie-break explicitly stated in Policy Sec 1. |

### 2. Why Step 2 Fuzzy RDD & Narrow Bandwidths Fail Determinism (`not_pinned`)

1. **Textbook Standard Rival Permitted by Prompt & Policy**: `savedesk_queue_attempts_2025_2026.csv` provides sequential daily tickets (`arrival_seq = 1..67`) with `attempt_timestamp_utc` advancing chronologically across each shift (`14:11Z` to `21:30Z`) and a sharp eligibility cutoff at `daily_ticket_capacity` (`24..40`) in `cs_pod_shift_calendar_2025_2026.csv`. Neither `prompt.txt` nor `cairndesk_fy27_retention_operating_plan.pdf` states that arrival order within a day is randomly shuffled or mandates global zero-slope IV over continuity-based local linear Fuzzy RDD. In modern causal inference, **local linear Fuzzy RDD** (controlling for `arrival_seq - capacity` and `(arrival_seq - capacity) * Z`, with uniform or triangular kernel) is the canonical, more conservative estimator for a queue cutoff because it does not require assuming zero unobserved drift across the workday.
2. **Data Do Not Refute Fuzzy RDD**: On the 340 overflow days (`N = 17,883`), pre-cutoff covariates show no linear drift along `arrival_seq` (`joint F(6, 17537) = 0.9291, p = 0.4725`), and outcome slopes on `arrival_seq - capacity` are statistically insignificant (`common F = 0.5717, p = 0.4496`; `interacted F(2, 17535) = 0.8881, p = 0.4114`, reached slope `-0.007 pp/slot, t = -0.15`, unreached slope `-0.112 pp/slot, SE = 0.088, t = -1.27`). However, failing to reject zero slope (`p = 0.41`) does **not** refute Fuzzy RDD — it merely leaves a `-0.112 pp/slot` finite-sample negative tilt in the unreached tail (`Y` = `55.8%` in `[1, 5]`, `55.2%` in `[6, 20]`, `52.8%` in `[21, 30]`). Under Holistic Audit v6 Part B step 4, *"An approach that is more rigorous or more standard in the field than the author's, that the prompt permits and the data do not rule out, and that changes the recommendation means the answer is not forced."*
3. **Flip Across Virtually Every Fuzzy RDD & Tight Bandwidth Variant + CI Overlap**: Because `Tier_C` beats `Tier_A` only for `LATE > +4.467 pp` (and beats `Tier_E` only for `LATE < +8.271 pp`), even the author's own primary 95% CI (`[+4.31, +8.59]` HC0; `[+4.45, +8.45]` day-clustered) straddles **both** decision thresholds. Adding linear running-variable controls — even on all `17,883` overflow rows with Day-FE + all 6 covariates — pulls `LATE` to `+4.41 pp` (`+4.33 pp` centered at `0`, `p = 0.034`, uniform) and `+4.02 pp` (triangular), **flipping the recommendation to `Tier_A`**. Local-linear Fuzzy RDD at `bw = 25, 20, 16, 12, 10` (`+1.71` to `+3.77 pp` across triangular specs) and zero-slope local-randomization RD at symmetric `|dist - 0.5| <= 12` (`+4.41 pp`, `N = 8,160`) or `|seq - cap| <= 6` (`+3.29 pp`, `N = 4,420`) likewise flip the main call to **`Tier_A`**. A rigorous analyst solving all three traps correctly and applying textbook Fuzzy RDD would commit to `Tier_A` and be marked wrong on Step 2 and the Final Recommendation.

### 3. Convention Check, Prompt-Instruction Replay, Population as Named, Margin, Seeds & Anomalies

- **Convention check (Part B step 5)**:
  - Step 1 (all 900 active accounts, `< 55.0%` latent rate, no zero-filling, `v2 * 100`): **stated** (Policy Sec 2).
  - Step 2 (retain `UNREACHABLE_ADMIN`, 340 overflow days): **forced** by balance (`SMD -0.0039` vs `0.4109` / `0.4082`); **HOWEVER**, excluding linear running-variable controls (global IV vs Fuzzy RDD) and restricting local bandwidths to `>= 16` is **unstated** and **not forced** -> `not_pinned`.
  - Step 3 (live intake feed, 20-day warm-up, `11`-day inclusive spiral window, exact EWMA freeze): **stated** (Policy Sec 4) and **forced** (`0/57,600` historical mismatches at `1.85`).
  - Combine (valuation identity, overall lift, exact-tie lower cost): **stated** (Policy Sec 1).
- **Prompt-instruction replay & Population as Named (Rule 4 & Part B step 6)**:
  - Prompt sentence 1: *"What proactive retention operating tier should CairnDesk commit to for FY2027 to maximize expected net retained ARR after package costs?"* — Literal reading prices all `900` active FY2027 renewal accounts (`renewal_month_fy27` in `2027-01..2027-12`, zero exclusions) using Policy Section 1's net economic value formula; matches the author's population (`Tier_C` under primary global 2SLS).
  - Prompt sentence 2: *"Finance needs a spreadsheet opening on the recommended tier alongside the vulnerable FY2027 renewal book, the renewal lift per completed Save Desk contact, and each tier's severe churn capture rate."* — Matches Policy Sections 2–4 and the author's workbook scope (noting minor band omissions on 3d/3e).
  - Prompt sentence 3: *"RevOps will also import a CSV comparing expected FY2027 retained ARR and net surplus across every tier."* — Matches `Combine` (recommend repeating the 5-row figures in Supplementary Answers and clarifying USD vs USD thousands).
- **Margin (Part B step 7)**: **FAIL**. Primary margin is `$60.6k` (`Tier_C $266.1k` vs `Tier_E $205.5k`), and across the author's own 126-combination Cartesian product of global routes the minimum margin is `$21.0k` (`0` flips), **but** defensible Step 2 Fuzzy RDD and narrow-bandwidth variants cross the `+4.47 pp` threshold and reverse the ranking to `Tier_A` by `$2.7k–$55.5k`, while the primary 95% CI (`[+4.31, +8.59]` HC0 / `[+4.45, +8.45]` clustered) spans both break-even lines (`+4.47 pp` and `+8.27 pp`).
- **Reproducibility / Seeds (Part B step 9)**: **PASS**. Every primary estimator (REML, 2SLS, EWMA replay, valuation) is purely deterministic with zero random draws; Monte Carlo Hierarchical Bayes checked across 3 seeds (`42, 101, 2027`) reproduces `$12,894k–$12,910k` and `Tier_C` identically.
- **Data anomalies (Part B step 10)**: Zero duplicate keys, zero missing join records, zero out-of-range values, zero boundary ties at `55.0%`, zero cutoff-indicator mismatches across all `28,793` queue tickets, exact `11`-business-day spans on all `150` incidents, and exact UTC timestamp alignment across all `64,800` telemetry/audit rows.

---

## Fix (Required Changes for Resubmission)

1. **Where: `input_files` (BLOCKING — causes `SEND_BACK`)**
   - **Step 2 Save-Desk pack (`savedesk_queue_attempts_2025_2026.csv`, `billing_renewal_outcomes.db`, `cs_pod_shift_calendar_2025_2026.csv`) and/or tier schedule (`fy2027_package_tiers_and_arr_book.xlsx`, `cairndesk_fy27_retention_operating_plan.pdf` Section 5)**:
     - Eliminate the Step 2 Fuzzy RDD / narrow-bandwidth decision flip so that **every** defensible causal estimator on the overflow cutoff — global Day-FE+X 2SLS, Day-FE no-X, MH, pooled Wald, Logit AIPW-IV, **full-overflow and local-linear Fuzzy RDD (`bw = 16, 20, 25`, uniform & triangular, Day-FE+X and pooled)**, and local-randomization 2SLS (`bw = 8..20`) — yields `LATE` comfortably inside the `Tier_C`-winning break-even corridor (and inside the Step 2 band), with the primary 95% CI sitting strictly inside the `Tier_C` corridor rather than straddling both `Tier_A` and `Tier_E`. This can be achieved by regenerating the Save-Desk overflow dataset with higher statistical precision (more overflow days/tickets or tighter covariate `R^2` and a draw free of the `-1.27` SE negative tail tilt) and/or widening the `Tier_A`–`Tier_C`–`Tier_E` break-even corridor in the tier cost schedule while preserving all three shortcut flips (`BLUP -> Tier_A`, `raw / drop-UNR OLS -> Tier_E`, `static z-score -> Tier_D`).
     - In `cairndesk_fy27_retention_operating_plan.pdf` Section 3, add one plain operational sentence describing the queue arrival process (WHAT happens operationally, never naming a statistical method): e.g., noting that tickets enter the daily Save-Desk queue in arrival order independent of account health and pods process queued tickets strictly in arrival sequence until daily shift capacity expires. (Do not rely on prose alone — verify in code that Fuzzy RDD also lands cleanly on `Tier_C`!)
2. **Where: `solution` (`submission.md` — apply alongside the pack rebuild)**
   - **Step 3 bands**: Add explicit bands to Supplementary Answers 3d (`Tier_C`, e.g., `88.50% to 90.50%`) and 3e (`Tier_E`, e.g., `97.00% to 98.50%`) — or remove equal-alpha EWMA from Valid Routes (citing its `892` historical audit mismatches vs `0`) and add `89.00% to 90.20%` on 3d to cover 2-decimal rounded replay (`90.00%`).
   - **Step 2 bands**: Widen the Step 2 bands after the pack fix so they contain full-overflow Fuzzy RDD, ARR-weighted 2SLS, and Pooled 2SLS+X (Enterprise) while still cleanly excluding ITT (`~+4.1 pp`) and biased OLS (`~+7.9 pp` / `+18.4 pp`).
   - **Completeness & units**: Print the five-row `cairndesk_fy2027_tier_evaluation.csv` figures (gross retained ARR, operating cost, net economic surplus, recommendation flag) directly under `cairndesk_fy2027_tier_evaluation.csv` in Supplementary Questions (stating USD thousands alongside exact USD or matching Policy USD units).
   - **Alternatives box precision**: State the exact threshold for heavy-overflow (`overflow >= 16` tickets), clarify `Mantel-Haenszel` (`+5.90 pp` all valid days vs `+5.85 pp` with `>= 2` tickets/arm), verify the exact `calendar-week-demeaned REML` figure on the rebuilt pack, and report the true simultaneous worst-case margin alongside one-at-a-time sensitivity (without referencing internal combination counts).
3. **Where: `prompt`**: `none` (the prompt itself is crisp, leak-free, pins the decision and deliverables, and requires no edit).
