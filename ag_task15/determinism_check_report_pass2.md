# Determinism Audit Report (Pass 2) — `ag_task15`

In-house replay of the platform's Holistic Audit v6 (`determinism` mode, Step 0 + Part A + Part B + Gates A–E), 2026-12-17; `prompt.txt` `9ad0d1e063c022578550d7015c5b842f`, `target.zip` `081810718d11a0b45439c70604659ddd`, `submission.md` `caee72049997b6f351f39c880f27171b`; workspace `/tmp/holistic-ag_task15-determinism-d331f3nn` (14 input files).

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct`
- **figures_checked**: `94`
- **mismatches**: `0` (exact agreement across all 94 checked headline, band, diagnostic, shortcut, valid-route, and wrong-approach figures; unrounded Step 1 REML ARR is USD 12,933,541.78 under tight Nelder-Mead tolerance vs USD 12,933,543 reported — a USD 1.22 / 0.000009% solver-tolerance difference that rounds identically to USD 12,933.5 thousand and produces identical integer dollars for all five tiers in Combine)
- **decision_reproduces**: `yes` (`Tier_C (Core Pulse)`)
- **determinism**: `pinned`
- **unpinned_forks**: `0` (none — every defensible alternative across all 35 code-verified rows selects `Tier_C` and lands inside every stated band; every variant that flips the call or exits a band is ruled out by a quoted clause in `cairndesk_fy27_retention_operating_plan.pdf` or a direct empirical/audit-log check)
- **giveaways**: `none`

---

## Step 0: Pre-flight

1. **Answer present**: PASS. `Final recommendation`, `Answers to the supplementary questions` (covering both requested deliverables: `cairndesk_fy2027_retention_model.xlsx` and `cairndesk_fy2027_tier_evaluation.csv`), `Step-by-step solution` (explicitly labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and `Alternatives the author considered and ruled out` (6 valid routes + 2 tempting wrong approaches) are all present with exact computed values.
2. **Inputs belong to this task**: PASS. All 14 files in `inputs/` belong coherently to CairnDesk Inc.'s FY2027 proactive retention operating plan (`Policy CD-OPS-2027-04`, Austin, Texas, effective 31 Dec 2026). Every named workbook sheet, SQLite table, column, key format (`CD-XXXXX`, `ws_XXXXX`/`WS-XXXXX`, `pg_XXXXX`/`PG-XXXXX`), tier name, and date range matches verbatim. Three unlabelled operational/distractor files (`feature_flag_rollouts_2026.json`, `marketing_web_funnel_2026.tsv`, `nps_quarterly_verbatims_2026.csv`) and the explicitly excluded post-triage file (`telemetry_post_triage_cleaned.csv`) were inspected in full and contain zero contradictions, hidden rules, or giveaways.

---

## Part A: Solution Correctness (Gate A)

Every deciding figure was derived independently from `inputs/` via `python3 -I` scripts in `work/` before comparing with the author's blocks.

### 1. Deciding & Requested Figures Verification

| Item | Independent Code Value | Author Written Value | Stated Band | Match |
|---|---|---|---|---|
| **Main recommendation** | `Tier_C (Core Pulse)` | `Tier_C (Core Pulse)` | — | Exact |
| **Step 1a: Vulnerable workspaces** | `139.7990` (`139.80`) | `139.80` | `134.0 to 141.8` | Exact |
| **Step 1b: Vulnerable FY2027 ARR** | `USD 12,933.54k` (`USD 12,933,542`) | `USD 12,933.5k` (`USD 12,933,543`) | `USD 12,370.0k to 13,340.0k` | Exact (`$1.22` tol) |
| **Step 1c: Vulnerable Mid-Market ws** | `85.3323` (`85.33`) | `85.33` | `77.01 to 87.12` | Exact |
| **Step 2a: Overall Save-Desk lift** | `+9.4272 pp` (`+9.43 pp`) | `+9.43 pp` | `8.94 to 10.52 pp` | Exact |
| **Step 2b: Mid-Market Save-Desk lift** | `+9.2292 pp` (`+9.23 pp`) | `+9.23 pp` | `8.12 to 11.59 pp` | Exact |
| **Step 2c: Enterprise Save-Desk lift** | `+9.3787 pp` (`+9.38 pp`) | `+9.38 pp` | `6.40 to 13.00 pp` | Exact |
| **Step 3a: Tier_D capture (`tau=2.75`)** | `84/150 = 56.00%` | `56.00%` | `54.30% to 57.70%` | Exact |
| **Step 3b: Tier_A capture (`tau=2.45`)** | `100/150 = 66.67%` | `66.67%` | `64.70% to 68.70%` | Exact |
| **Step 3c: Tier_B capture (`tau=2.25`)** | `110/150 = 73.33%` | `73.33%` | `71.10% to 75.50%` | Exact |
| **Step 3d: Tier_C capture (`tau=1.95`)** | `134/150 = 89.33%` | `89.33%` | `89.00% to 90.20%` | Exact |
| **Step 3e: Tier_E capture (`tau=1.60`)** | `146/150 = 97.33%` | `97.33%` | `97.00% to 98.00%` | Exact |
| **Combine: Tier_A gross / net** | `USD 406,426 / 251,426` (`406.4k / 251.4k`) | `USD 406,426 / 251,426` | — | Exact |
| **Combine: Tier_B gross / net** | `USD 572,247 / 257,247` (`572.2k / 257.2k`) | `USD 572,247 / 257,247` | — | Exact |
| **Combine: Tier_C gross / net** | `USD 849,592 / 394,592` (`849.6k / 394.6k`) | `USD 849,592 / 394,592` | — | Exact |
| **Combine: Tier_D gross / net** | `USD 641,827 / 126,827` (`641.8k / 126.8k`) | `USD 641,827 / 126,827` | — | Exact |
| **Combine: Tier_E gross / net** | `USD 1,163,028 / 268,028` (`1,163.0k / 268.0k`) | `USD 1,163,028 / 268,028` | — | Exact |
| **Tier_C runner-up lead (vs Tier_E)** | `USD 126,565` (`USD 126.6k`) | `USD 126.6k` | — | Exact |

### 2. Step-by-Step Diagnostics, Hurried Shortcuts, and Alternatives Box Verification

Every intermediate diagnostic, hurried shortcut, valid route, and tempting wrong approach claimed in the blocks was recomputed in code:

- **Step 1 diagnostics & shortcuts**:
  - Book counts & ARR: 900 workspaces (560 Mid-Market, 340 Enterprise), total ARR `USD 82,769.16 thousand`; 4,733 weekly rows (`v2_ratio`: 2,347; `v3_pct`: 2,386), 2–18 observed weeks per workspace. Exact.
  - REML parameters: `mu_MM = 62.66%` (`62.6582%`), `mu_Ent = 62.70%` (`62.7010%`), latent SD `7.55` (`7.5488`, var `56.9845 -> 56.98`), within-workspace SD `14.95` (`14.9499`, var `223.4985 -> 223.50`). Exact.
  - Raw workspace averages `< 55.0%`: `211.0` ws (`127.0` MM), `USD 20,009.5k` (`$20,009,480`), cross-workspace variance ratio `2.0326 -> 2.033` (ddof=0). Exact.
  - REML BLUP point thresholding `< 55.0%`: `77.0` ws (`42.0` MM), `USD 7,921.1k` (`$7,921,110`), BLUP variance ratio `0.5272 -> 0.527`; posterior predictive variance ratio `0.9987 -> 0.999`. Exact.
- **Step 2 diagnostics & shortcuts**:
  - Archive counts: 58,563 tickets across 720 business days (`2024-01-02` to `2026-10-05`), 1-to-1 join to `workspace_renewals` & `account_crm_snapshots`; 420 overflow days (40,755 tickets) vs 300 non-overflow days (17,808 tickets, 9,118 `MANUAL_DEFER_HEALTHY`). Zero FIFO capacity violations (`arrival_seq <= capacity` matches non-overflow disposition 100%). Exact.
  - All-720-day Day-FE+X OLS dropping `UNREACHABLE_ADMIN`: `+11.2921 -> +11.29 pp` (`+12.17 pp` MM, `+9.97 pp` Ent), `exec_sponsor_score` SMD `0.4509` (divided by full-sample SD). Exact.
  - Overflow-420-day Day-FE+X OLS dropping `UNREACHABLE_ADMIN`: `+24.8913 -> +24.89 pp` (`+26.47 pp` MM, `+22.36 pp` Ent), `exec_sponsor_score` SMD `0.4428` (divided by overflow-sample SD). Exact.
  - Overflow-420-day full queue retained: `exec_sponsor_score` SMD `|-0.0060| = 0.0060`; reduced-form ITT `+5.6842 -> +5.68 pp` (`+5.12 pp` MM, `+6.37 pp` Ent); first-stage `0.6029 -> 0.603`; day-clustered 95% CI `+8.20 to +10.65 pp`, HC0 95% CI `+8.13 to +10.73 pp`. Exact.
- **Step 3 diagnostics & shortcuts**:
  - Data alignment: 64,800 daily rows across 360 accounts × 180 business days (`2026-04-17` to `2026-12-24`), 20 warm-up days + 160 monitoring days per account, 150 dated 11-business-day severe churn spirals (all starting at index ≥ 48, well after warm-up). Exact.
  - Static logged z-score re-thresholding: `57,597/57,600 = 99.9948% -> 99.99%` historical alert match at incumbent dial 1.85; predicted capture `Tier_D 91.33%, Tier_A 92.00%, Tier_B 92.00%, Tier_C 92.00%, Tier_E 97.33%`. Exact.
  - Unflagged OLS EWMA recovery: `alpha_m = 0.240005 -> 0.2400`, `alpha_v = 0.279992 -> 0.2800` (pre-update `(x_t - m_t)^2`), SD floor `2.00`. Exact replay with `warmup_ddof=1` reproduces **57,600 / 57,600 (100.000%)** historical alerts at incumbent dial 1.85 (`max|m err| = 0.0050`, `max|sd err| = 0.0050`, pure 2-decimal log display rounding). Flagged-day mean transition RMSE: `0.0000` frozen vs `2.8433` (`2.843251`) unexcluded. Exact.
  - Mean-only update (fixed historical SD): `Tier_D 67.33%, Tier_A 78.00%, Tier_B 84.00%`. Post-triage cleaned telemetry: `Tier_D 3.33%, Tier_A 6.00%` (and fails 9,212 / 57,600 historical alerts). Exact.
- **Combine shortcuts, break-evens, and sensitivity**:
  - Tier_C break-even lift corridor: `+6.3817 pp` vs Tier_A to `+13.2339 pp` vs Tier_E (`+6.38 to +13.23 pp`). Exact.
  - Single-step min margin across author's valid routes: `USD 99.05k -> USD 99.0k`. Simultaneous multi-step min margin: `USD 92.57k -> USD 92.6k` (at Separate-variance REML `$13,179.1k` × Local-rand `<= 8` `+10.2549 pp` × exact capture). Exact.
  - Individual shortcut flips: BLUP alone -> `Tier_A USD 93.9k vs Tier_C USD 65.3k`; unscaled ITT alone -> `Tier_A USD 90.1k vs Tier_C USD 57.3k`; raw avg alone -> `Tier_E USD 904.3k vs Tier_C USD 859.4k`; cleaned-overflow OLS alone -> `Tier_E USD 2,175.8k vs Tier_C USD 1,788.2k`; static z-score alone -> `Tier_D USD 531.8k vs Tier_C USD 420.0k`. Exact.
- **Alternatives Box (all 6 valid routes + both tempting wrong approaches)**:
  - Valid 1: Full ML (`$12,904.3k, 139.47, 85.12`) and pooled-mean REML (`$12,928.0k, 139.59, 85.07`). Exact.
  - Valid 2: Unweighted MoM (`$13,034.9k, 140.51, 85.43`) and calendar-week-demeaned REML with `df_w - 51` (`$12,528.2k, 135.32, 82.41`). Exact.
  - Valid 3: Parameter-marginalized HB (`$12,905.5k, 139.50, 85.16` vs author `$12,904.9k, 139.49, 85.14`, identical within 0.005% quadrature grid) and separate-segment variance REML (`$13,179.1k, 136.88, 78.70`). Exact.
  - Valid 4: Day-FE no-X (`+9.31, +9.57, +9.07`), Mantel-Haenszel (`+9.31, +9.57, +9.07`), ARR-weighted Day-FE+X (`+9.79, +9.56, +9.72`), heavy overflow `>= 34` (`+9.32, +9.24, +8.98`). Exact.
  - Valid 5: Local-rand `|seq-cap| <= 20, 16, 12, 8` (`+9.72, +9.64, +9.79, +10.25`) & symmetric `<= 12` (`+9.92`); Continuity-Based Local-Linear Fuzzy RDD (`c = cap + 0.5`) FullOV Day-FE+X unif (`+9.91`), tri (`+9.75`), FullOV Pool+X tri (`+9.65`), `bw = 25, 20, 16` tri (`+10.05, +9.48, +9.20`). Exact.
  - Valid 6: Median-ratio/trimmed-OLS/H1/H2 (`56.00%, 66.67%, 73.33%, 89.33%, 97.33%`) and 2-decimal rounded state replay (`round_m_v_each_step`: `56.00%, 67.33%, 73.33%, 90.00%, 97.33%`). Exact.
  - Tempting Wrong #1 (BLUP + overflow drop-unreachable OLS + static): `Tier_D USD 1,177.7k vs Tier_C USD 959.9k vs Tier_E USD 985.7k`. Exact.
  - Tempting Wrong #2 (raw avg + all-720 drop-unreachable OLS + static): `Tier_D USD 1,424.9k vs Tier_C USD 1,166.4k`. Exact.
- **Internal consistency**: Every figure agrees verbatim across Final Recommendation, Supplementary Answers, Step-by-Step, Combine, and Alternatives Box; all arithmetic, numerators/denominators, and step-to-recommendation derivations hold exactly.

---

## Part B: Determinism (Gates B–E)

### 1. Committed Answer & Deciding Steps
- **Committed recommendation**: `Tier_C (Core Pulse)` (expected net surplus `USD 394,592` vs runner-up `Tier_E` `USD 268,028`, lead `USD 126.6k`).
- **Three independent deciding steps**:
  1. **Step 1 (Renewal utilization tail exposure)**: Empirical Bayes / hierarchical posterior tail integration below 55.0% (`USD 12,933.5k`) vs raw averages (`USD 20,009.5k`, flips to Tier_E) or BLUP point thresholding (`USD 7,921.1k`, flips to Tier_A).
  2. **Step 2 (Causal Save-Desk 12-month renewal lift)**: Full-queue overflow-day Day-FE 2SLS Wald-Bloom retaining `UNREACHABLE_ADMIN` (`+9.43 pp`) vs dropping `UNREACHABLE_ADMIN` (`+24.89 pp`, flips to Tier_E) or unscaled ITT (`+5.68 pp`, flips to Tier_A).
  3. **Step 3 (Counterfactual alert capture replay)**: Joint recursive EWMA mean + variance replay with flagged-day baseline freeze on raw intake telemetry (`Tier_D 56.00%`, `Tier_C 89.33%`) vs static logged z-score re-thresholding (`Tier_D 91.33%`, flips to Tier_D).

### 2. Comprehensive Fork Battery / Alternatives Table (35 Code-Verified Rows)

| # | Step | Alternative / Fork | Source | Computed Figure(s) | In Step Band(s)? | Call (Margin vs RU) | Pin / Ruling & Class |
|---|---|---|---|---|---|---|---|
| 1 | S1 | Segment-stratified REML + posterior tail (Primary) | Author / You | `139.80` ws, `$12,933.5k`, `85.33` MM | Yes (all 3) | `Tier_C` (`+$126.6k`) | Primary baseline |
| 2 | S1 | Full Maximum Likelihood (ML) + posterior tail | Box valid #1 | `139.47` ws, `$12,904.3k`, `85.12` MM | Yes (all 3) | `Tier_C` (`+$127.3k`) | Admitted by band |
| 3 | S1 | Pooled-mean REML + posterior tail | Box valid #1 | `139.59` ws, `$12,928.0k`, `85.07` MM | Yes (all 3) | `Tier_C` (`+$126.7k`) | Admitted by band |
| 4 | S1 | Unweighted MoM (exact & simple) / Weighted ANOVA MoM | Box valid #2 / Choice | `140.50–141.41` ws, `$13,034.3k–$13,046.6k`, `85.43–86.66` MM | Yes (all 3) | `Tier_C` (`+$123.8k–$124.1k`) | Admitted by band |
| 5 | S1 | Calendar-week-demeaned REML (`df_w - 51` & obs-mean) | Box valid #2 / Choice | `135.32–136.47` ws, `$12,528.2k–$12,635.0k`, `82.41–83.12` MM | Yes (all 3) | `Tier_C` (`+$133.8k–$136.4k`) | Admitted by band |
| 6 | S1 | Joint Week-FE REML (`sum g_t=0` & obs-weighted ctr) | Choice point | `137.75–141.64` ws, `$12,745.7k–$13,099.0k`, `84.07–86.48` MM | Yes (all 3) | `Tier_C` (`+$122.6k–$131.1k`) | Admitted by band |
| 7 | S1 | Hierarchical Bayes 2D grid (3 priors) + Gibbs (seeds 42, 101, 2027) | Box valid #3 / Choice | `139.50–140.38` ws, `$12,905.5k–$12,986.3k`, `85.16–85.62` MM | Yes (all 3) | `Tier_C` (`+$125.3k–$127.2k`) | Admitted by band; seed-invariant |
| 8 | S1 | Separate-segment variance REML | Box valid #3 | `136.88` ws, `$13,179.1k`, `78.70` MM | Yes (all 3) | `Tier_C` (`+$120.6k`) | Admitted by band |
| 9 | S1 | Covariate-adj REML (size / size+region / size+n_i / v3_pct FE) | Choice point | `137.87–140.26` ws, `$12,691.0k–$12,945.4k`, `84.31–85.60` MM | Yes (all 3) | `Tier_C` (`+$126.3k–$132.4k`) | Admitted by band |
| 10 | S1 | Tobit Censored LMM (accounting for `2.0%` & `99.5%` clamping) | Choice point | `140.37` ws, `$12,962.6k`, `85.90` MM | Yes (all 3) | `Tier_C` (`+$125.9k`) | Admitted by band |
| 11 | S1 | Smooth flexible priors: Student-t & Skew-Normal MLE | Choice point | `139.43` ws, `$12,900.3k`, `85.09` MM (both collapse to Normal: `df->inf, a=0`) | Yes (all 3) | `Tier_C` (`+$127.4k`) | Admitted by band |
| 12 | S1 | Over-parameterized 17-cov REML (incl. 11 renewal_month dummies) | Choice point | `142.18` ws (+0.38 over band), `$13,187.0k` (IN), `86.38` MM (IN) | Tot +0.38 out; ARR/MM in | `Tier_C` (`+$120.4k`) | **Forced** data check: joint Wald `chi2=14.64, df=17, p=0.6217` (pure noise overfitting); call unchanged |
| 13 | S1 | GaussMix K=2 & Efron g-model (`deg=4`) | Choice point | `146.50–147.88` ws, `$13,554.2k–$13,674.6k`, `89.40–90.31` MM | Outside band | `Tier_C` (`+$108.6k–$111.5k`) | **Forced** data check: marginal LL gain `+0.32` (LRT `p=0.89`), worse AIC (`+3.38 to +5.36`) & BIC (`+12.99 to +19.77`) than Normal; Student-t & Skew-Normal collapse to Normal; call unchanged |
| 14 | S1 | Logit-Normal hierarchical LMM (`median < 55%` / `E[Y\|eta] < 55%`) | Choice point | `135.05 / 153.69` ws, `$12,182.8k / $13,864.0k`, `85.23 / 96.88` MM | Outside ARR band | `Tier_C` (`+$104.0k–$144.8k`) | **Forced** data check: exact data-level ML log-lik (with Jacobian) `1355.19` vs Normal `1921.99` (`delta LL = -566.80`, `AIC +1133.59`); logit within-ws residuals severely skewed (`+1.00`, kurt `+4.03`, Shapiro `p=8.8e-37` due to 58 values at `99.5%`); call unchanged |
| 15 | S1 | Unregularized Discrete NPMLE (Kiefer-Wolfowitz, pooled / seg) | Choice point | `88.62 / 113.63` ws, `$8,311.1k / $9,040.2k`, `53.66 / 84.19` MM | Outside band | Pooled flips to `Tier_A` (`-$12.9k`); seg stays `Tier_C` | **Forced** standard practice + data check: classic finite-sample atomic clustering places 4 spikes (~48, 58, 67, 75.5) with zero mass in `(49, 56)`, destroying continuous tail CDF (Efron 2016 *Biometrika*); worse AIC (`+6.60`) and BIC (`+30.62`) than Normal |
| 16 | S1 | Raw workspace averages `< 55.0%` (or BLUP thresholding `< 55.0%`) | Box wrong #1/#2 / Notes | Raw: `211.0` ws, `$20,009.5k` / BLUP: `77.0` ws, `$7,921.1k` | Outside band | Raw -> `Tier_E`; BLUP -> `Tier_A` | **Forced** standard practice + data check: raw variance ratio `2.033` (sampling over-dispersion); BLUP variance ratio `0.527` (shrinkage under-dispersion) vs posterior `0.999`; zero-fill (`900` ws) & unscaled v2 (`597` ws) explicitly barred by Policy Sec. 2 |
| 17 | S2 | Overflow-420d Day-FE+X 2SLS (`logARR` / `linARR` / `noARR`, Primary) | Author / You | `+9.43` (`+9.4272 / .4275 / .4266`) pp, MM `+9.23`, Ent `+9.38` | Yes (all 3) | `Tier_C` (`+$126.6k`) | Primary baseline; invariant to ARR transform |
| 18 | S2 | Day-FE no-X 2SLS & Mantel-Haenszel day-stratified Wald | Box valid #4 | `+9.31` pp, MM `+9.57`, Ent `+9.07` | Yes (all 3) | `Tier_C` (`+$130.4k`) | Admitted by band (algebraically identical) |
| 19 | S2 | Pooled Wald no-X & Pooled 2SLS+X (overflow 420 days) | Choice point | `+9.33–+9.46` pp, MM `+9.40–+9.74`, Ent `+8.93–+9.52` | Yes (all 3) | `Tier_C` (`+$125.5k–$129.8k`) | Admitted by band |
| 20 | S2 | ARR-weighted Day-FE 2SLS (`+X` & `noX`) | Box valid #4 / Choice | `+9.50–+9.79` pp, MM `+9.56–+9.73`, Ent `+9.47–+9.72` | Yes (all 3) | `Tier_C` (`+$114.4k–$124.1k`) | Admitted by band |
| 21 | S2 | IPW-IV & AIPW-IV (day propensity `e_d = n_{1d}/n_d`) | Choice point | `+9.32–+9.44` pp, MM `+9.21–+9.52`, Ent `+9.22–+9.58` | Yes (all 3) | `Tier_C` (`+$126.0k–$130.0k`) | Admitted by band |
| 22 | S2 | Heavy-overflow cutoff (`>= 34` days: 249d; `>= 40` days: 129d) | Box valid #4 / Choice | `+9.32` pp, MM `+9.24–+9.82`, Ent `+8.10–+8.98` | Yes (all 3) | `Tier_C` (`+$130.0k–$130.2k`) | Admitted by band |
| 23 | S2 | Local-randomization Day-FE+X (`\|seq-cap\| <= 20, 16, 12, 8, 6` & sym) | Box valid #5 / Choice | `+9.34–+10.25` pp (MM `+8.70–+9.75`, Ent `+10.17–+10.77`) | Yes (all 3) | `Tier_C` (`+$99.0k–$129.6k`) | Admitted by band |
| 24 | S2 | Continuity Local-Linear Fuzzy RDD (FullOV unif/tri, Pool+X tri, IK `bw=31`, `bw=25, 20, 16` tri) | Box valid #5 / Choice | `+9.20–+10.32` pp (MM `+9.14–+11.00`, Ent `+8.65–+10.82`) | Yes (all 3) | `Tier_C` (`+$96.8k–$134.1k`) | Admitted by band (`h_IK = 30.9`) |
| 25 | S2 | Local-Linear Fuzzy RDD ultra-narrow `bw=12` tri (`c=cap+0.5` / `c=cap`) | Choice point | `+8.23 / +8.52` pp (SE `2.75 pp`, 95% CI `[2.85, 13.61]`) | Below `8.94` | `Tier_C` (`+$156.9k–$166.4k`) | **Forced** standard practice + Policy Sec. 3: `bw=12` is 2.6× narrower than MSE-optimal `h_IK = 30.9`, quadrupling SE to estimate running-variable slopes confirmed zero (`t=1.05, -1.21` on Y; `t=0.11, -0.04` on D) and ruled flat by Policy Sec. 3 ("arrival order independent of account health"); call unchanged |
| 26 | S2 | Date cuts: 2024 / 2025 / 2026 / `<=2026-08-01` | Choice point | 2024 `+9.97`, 2025 `+10.05`, 2026 `+7.77` (`SE=1.23`), `<=Aug26` `+9.41` | 2026 subsample below `8.94`; others in | `Tier_C` (`+$105.8k–$181.5k`) | **Stated** Policy Sec. 3 ("across the historical operating archive from January 2024 through October 2026"); zero censoring (`renewal_recorded_date` lag 62–85d in all 3 years); call unchanged even on 2026 alone |
| 27 | S2 | All-720d Pooled 2SLS without Day-FE | Choice point | `+8.25` pp (no-X `+8.20` pp) | Below `8.94` | `Tier_C` (`+$165.8k`) | **Forced** data check: pools 300 non-overflow days (`P(Z=1)=1.0`, selective `MANUAL_DEFER_HEALTHY` cutting `D` to `0.2954` & `Y` to `0.5329`) with overflow days (`P(Z=1)=0.6341`), violating unconditional instrument ignorability; Day-FE on all 720d gives `+9.42 pp` (in band); call unchanged |
| 28 | S2 | Drop `UNREACHABLE_ADMIN` OLS (OV-420d / All-720d) or Unscaled ITT | Box wrong #1/#2 / Notes | OV-dropU `+24.89`, All-dropU `+11.29`, ITT `+5.68` pp | Outside band | DropU -> `Tier_E` (`Tier_D` w/ static); ITT -> `Tier_A` | **Forced** data check + **Stated** Policy Sec. 3: dropping `UNREACHABLE_ADMIN` breaks pre-cutoff `exec_sponsor_score` balance (SMD `0.4428` / `0.4509` vs `0.0060`); Policy Sec. 3 prices per completed live contact (`CONTACTED_RESCUE_COMPLETE`), ruling out unscaled ITT |
| 29 | S3 | Exact EWMA replay (OLS / median / trimmed / H1 / H2 / `ddof=0` & `ddof=1`) | Author / Box valid #6 | `D 56.00%, A 66.67%, B 73.33%, C 89.33%, E 97.33%` | Yes (all 5) | `Tier_C` (`+$126.6k`) | Exact 57,600/57,600 audit match at dial 1.85 (`ddof=1`) |
| 30 | S3 | 2-decimal rounded state replay (`round_m_v` / `round_m_sd` / `z-only`) | Box valid #6 / Choice | `D 56.00%, A 66.67–67.33%, B 72.67–73.33%, C 89.33–90.00%, E 97.33%` | Yes (all 5) | `Tier_C` (`+$126.6k–$132.9k`) | Admitted by every tier's band |
| 31 | S3 | Spiral window endpoints (`excl_collapse` / `+1d after` / `excl_onset`) | Choice point | `excl_col` & `+1d`: exact match; `excl_onset`: `D 54.00%, A 64.67%, B 71.33%, C 89.33%, E 97.33%` | `excl_onset` D/A just below band | `Tier_C` (`+$126.6k`) | **Stated** Policy Sec. 4 ("within its dated 11-business-day spiral window (from onset date through collapse date inclusive)") |
| 32 | S3 | ARR-weighted severe churn capture | Choice point | `D 56.75%, A 66.35%, B 72.82%, C 91.33%, E 97.88%` | Tier_C above `90.20%` | `Tier_C` (`+$139.6k`) | **Stated** Policy Sec. 1 & 4 ("share of documented severe churn spirals captured"; "A documented severe churn spiral... is counted as captured"); call unchanged (margin widens) |
| 33 | S3 | Static z-score / Unfrozen / Mean-only / Post-mean-var / Post-triage cleaned | Box wrong #1/#2 / Notes | Static `D 91.33%`; Unfrozen `C 72.00%`; Mean-only `D 67.33%`; Post-mean `C 99.33%`; Cleaned `D 3.33%` | Outside bands | Static -> `Tier_D`; Cleaned -> `Tier_A` | **Forced** audit-log check + **Stated** Policy Sec. 4: audit log shows exact `0.0000` flagged-day freeze (vs `2.8433` unfrozen; 6,030/57,600 alert errors), pre-update `alpha_v=0.2800` (`RMSE 0.036` vs `4.756` post-mean, 12,028/57,600 errors), and Policy Sec. 4 explicitly bars post-triage cleaned telemetry (9,212/57,600 errors) |
| 34 | Comb | Rounded-display intermediates (`$12,933.5k, 9.43%, 2-dec cap`) | Choice point | Tier_C net `$394.8k` vs Tier_E `$268.3k` | Within `$0.2k` | `Tier_C` (`+$126.5k`) | Invariant to intermediate rounding |
| 35 | Comb | Segment-specific lift valuation (`MM ARR * L_mm + Ent ARR * L_en`) | Choice point | Tier_C net `$385.7k` vs Tier_E `$255.8k` | — | `Tier_C` (`+$129.9k`) | **Stated** Policy Sec. 1 ("overall incremental 12-month renewal probability"); call unchanged even if substituted |

### 3. Convention Check
No deciding figure rests on an unstated or contradicted convention:
- Population & vulnerability floor (`< 55.0%`, zero account exclusions, no zero-filling of unmonitored weeks, `v2_ratio * 100` scaling): **Stated** (Policy Section 2).
- Intervention unit (`CONTACTED_RESCUE_COMPLETE`), FIFO arrival independence, and historical archive window (`Jan 2024 – Oct 2026`): **Stated** (Policy Section 3); retaining `UNREACHABLE_ADMIN` and isolating overflow days: **Forced** by pre-cutoff balance (`SMD 0.0060` vs `0.4428 / 0.4509`).
- Alert capture definition (unweighted spiral share, 11-business-day inclusive window, raw production intake feed): **Stated** (Policy Section 1 & 4); `alpha_m = 0.2400`, `alpha_v = 0.2800`, `sd_floor = 2.00`, `warmup_ddof = 1`, pre-update variance, and flagged-day freeze: **Forced** by 100.000% (57,600/57,600) exact reconciliation against `alert_engine_audit_2026.ndjson`.
- Valuation formula, overall lift usage, zero discounting/multipliers, and lower-cost tie-break rule: **Stated** (Policy Section 1).

### 4. Prompt-Instruction Replay
1. *"What proactive retention operating tier should CairnDesk commit to for FY2027 to maximize expected net retained ARR after package costs?"* — Literal solver applies Policy Section 1 valuation across Tier_A..Tier_E and commits to the single maximizing tier (`Tier_C`). Author obeys literally.
2. *"Finance needs a spreadsheet opening on the recommended tier alongside the vulnerable FY2027 renewal book, the renewal lift per completed Save Desk contact, and each tier's severe churn capture rate."* — Literal solver outputs `cairndesk_fy2027_retention_model.xlsx` opening on `Tier_C` with the 3 exposure figures (Policy Section 2), 3 lift figures (Policy Section 3), and 5 tier capture rates (Policy Section 4). Author obeys literally.
3. *"RevOps will also import a CSV comparing expected FY2027 retained ARR and net surplus across every tier."* — Literal solver outputs a 5-row CSV (`cairndesk_fy2027_tier_evaluation.csv`) comparing gross retained ARR and net surplus across Tier_A..Tier_E. Author obeys literally.

Zero prompt-instruction departures; literal population matches author's population 1-to-1.

### 5. Margin & Uncertainty Robustness
- **Primary runner-up margin**: `Tier_C` (`USD 394,592`) leads runner-up `Tier_E` (`USD 268,028`) by **`USD 126,565` (`USD 126.6k`)**.
- **Single-step sensitivity (author valid routes)**: minimum runner-up margin **`USD 99.0k`** (0 flips).
- **Simultaneous multi-step sensitivity (author valid routes)**: minimum runner-up margin **`USD 92.6k`** (0 flips; margin range `~USD 92.6k–145k`, gap `USD 126.6k > 2 × spread`, not thin).
- **Wide stress test (simultaneously crossing even refuted/extreme Step 1/2/3 specs — Logit-Normal `$12.18M–$13.86M`, GaussMix `$13.55M`, `bw=12` RDD `8.23%`, `bw=25` unif `10.98%`, ARR-weighted capture)**: **0 flips**, worst-case margin still **`USD 48.7k`**.
- **95% CI coverage vs break-even corridor**: Primary Save-Desk lift 95% CI (`+8.20 to +10.65 pp` day-clustered; `+8.13 to +10.73 pp` HC0) sits strictly inside `Tier_C`'s break-even corridor (`+6.38 to +13.23 pp`) with >1.75 pp safety margin on the lower side and >2.50 pp on the upper side.

### 6. Reproducibility, Data Anomalies, Giveaways, Vocabulary & Rule 8
- **Reproducibility / Seeds**: All three primary estimators (REML, Day-FE+X 2SLS, deterministic EWMA replay) are completely deterministic with zero random seed dependence. The optional Hierarchical Bayes Gibbs alternative reproduces inside all Step 1 bands and preserves `Tier_C` identically across three independent seeds (`42`: `139.72, $12,926.1k`; `101`: `140.03, $12,965.0k`; `2027`: `140.38, $12,986.3k`).
- **Data anomalies**: Zero duplicates, zero missing join keys (`900/900` renewal book, `58,563/58,563` Save-Desk/SQLite, `64,800/64,800` telemetry/audit), zero boundary ties (`0` workspaces at exactly `55.0%`), zero post-setting dates (all historical extracts ≤ `2026-12-30`; only scheduled FY2027 renewal months lie in 2027), zero 2026 renewal censoring (`renewal_recorded_date` lag 62–85 days identically across 2024–2026). The 58 weekly metering values clamped at `99.5%` (and 1 at `2.0%`) shift Step 1 by only `+0.57` workspaces under exact Tobit censored LMM (`140.37, $12,962.6k`, strictly in band).
- **Giveaways**: None across all 14 shipped files (zero method keywords, zero golden recommendation text, zero scripts or deliverable copies).
- **Gate B vocabulary grounding**: Every distinctive term in `Final recommendation` (`Tier_C`, `Core Pulse`, `Tier_A`..`Tier_E` names, `Save-Desk`, `PulseGuard`, `Mid-Market`, `Enterprise`, `FY2027`, `55.0%`, `CairnDesk`) appears verbatim in `cairndesk_fy27_retention_operating_plan.pdf` and `fy2027_package_tiers_and_arr_book.xlsx`.
- **Rule 8 (Zero template closeout)**: PASS. `submission.md` contains zero generator boilerplate (`F1`/`F2`/`F3` closed-archive checklists, `"drop-one lattice"`, `"Cartesian method grid"`, or `"0/N flips"`); all robustness statements are written in plain domain language.

---

## Fix

- **Where**: `none`
- **Change**: None required. Prompt, input pack, and written answer blocks are correct, internally consistent, and fully deterministic.
