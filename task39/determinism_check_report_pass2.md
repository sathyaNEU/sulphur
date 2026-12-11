# Determinism Check Report (Pass 2): task39

In-house replay of the platform's Holistic Audit v6 (determinism mode, pre-platform pass), 2026-12-11.
Isolated workspace: `/tmp/holistic-task39-determinism-3hcs_f2i` (15 input files; `prompt_rewritten: false`).
Manifest md5s:
- `prompt.txt`: `94a36b5b50d3881878446e7fe6f0438f`
- `target.zip`: `1c26e181417373048c1ed3ec29711a81`
- `submission.md`: `603707d719524dc82bca0247667115fc`

---

## Executive Verdict and Audit Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block band edits in `submission.md` only; zero changes to `prompt.txt` or `target.zip`)
- **correctness**: `correct`
- **figures_checked**: 68 (21 regional channel outflows, 7 unrounded regional totals, 7 regional tranche counts, 1 bank-wide tranche/EUR funding call, 14 diagnostic and F1/F2/F3 archive checks, 18 valid-route and wrong-approach figures/calls across Step-by-Step and Alternatives)
- **mismatches**: 0 on the 21 golden regional channel outflows, 7 regional totals, 7 regional tranche counts, and bank-wide 8-tranche (EUR 200M) funding call; 1 minor internal band-coverage mismatch on Alternatives valid route #3 (Channel 2 rate-intercept full conditional state-space WITH sinusoidal January payroll continuation falls 0.02 to 0.13 EUR M below stated lower bounds on 3 books under direct index continuation and 0.01 to 0.88 EUR M above stated upper bounds on 3 books under calendar-aligned Dec-31-shifted continuation, while preserving the exact 8-tranche / EUR 200M call); 1 minor figure-only rival band-edge gap on Channel 3 linear OLS gross rates + log-recency logit hazard (0.04 to 0.13 EUR M below stated lower bounds on 3 books while preserving the exact 8-tranche / EUR 200M call).
- **decision_reproduces**: `yes` (exact 8 standby EUR 25M HQLA tranches / EUR 200M total: `[EHV-BRAB:2, ARN-GELD:1, GRO-NOOR:2, UTR-MIDD:1, MST-LIMB:1, RTM-RIJN:1, ZWO-OVER:0]`)
- **determinism**: `pinned` (decision call is 100% invariant across all 2,772 multi-family Cartesian combinations, all 6 +/-20% scenario forcing perturbations, and 60/60 multi-seed bootstrap resamples; the 2 minor figure-only band-edge gaps are settled in `submission.md` under `FIX_NOW` without changing the prompt or input pack)
- **unpinned_forks**: `none` on the committed recommendation or any regional tranche count (0 decision-flipping forks); 2 minor figure-only band-edge items (`Ch2 full_rate + sinusoidal January payroll` and `Ch3 linear OLS gross rates`) closed via narrow answer-block band widenings in `FIX_NOW`.
- **giveaways**: `none`

### Gates A to E Summary

| Gate | Status | Basis |
|---|---|---|
| Gate A (Correctness, grain, attribution) | **PASS** | All 21 golden channel figures, 7 unrounded regional totals, 7 regional tranche counts, and bank-wide 8-tranche (EUR 200M) call reproduce to 0.00 EUR M from shipped files at proper grain; every independence test and shortcut call reproduces. Minor band-edge claim on Alternatives route #3 flagged as `FIX_NOW` #1. |
| Gate B (Every decisive fact present, vocab grounded) | **PASS** | Every rule, threshold, reserve, cap, crosswalk, stress horizon, and archive conformance policy is explicit in `ALCO_LCR_2027_liquidity_stress_standard.pdf` and `alco_liquidity_policy_2027.xlsx`. 100% of distinctive recommendation terms appear in shipped files; zero external dependencies. |
| Gate C (Uniquely forced, operationalization, margin) | **PASS (decision); FIX_NOW (2 narrow bands)** | 2,772 / 2,772 (100.0%) multi-family Cartesian combinations (14 Ch1 x 18 Ch2 x 11 Ch3), sector-level Ch2, Dec-24 headroom Ch2, 6/6 +/-20% forcing perturbations, and 60/60 3-seed bootstraps yield the exact 8-tranche regional vector. Two figure-only band-edge gaps on Ch2 and Ch3 are settled cleanly in `submission.md` while keeping 1.2 to 20.1 EUR M separation from every wrong approach. |
| Gate D (Analytical hardness, not semantics) | **PASS** | No conflicting objective between prompt and policy PDF; every tempting wrong approach fails on measurable archive dynamics verified by out-of-time checks F1, F2, and F3 under ALCO-LCR-2027 Section 4.1. |
| Gate E (Unambiguous prompt on decision, open on method) | **PASS** | Single committed call required with non-leading phrasing ("if any"); perimeter, horizon, units (EUR millions), and deliverables (.xlsx, .pptx) pinned by prompt plus ALCO-LCR-2027; modeling method left open. |

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final recommendation, Supplementary Questions (all 21 regional channel figures with admissible bands plus workbook and briefing descriptions), Step-by-Step solution (explicitly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (6 valid routes and 2 tempting wrong approaches) are all populated with computed numerical values.
2. **Inputs belong to this task**: PASS. All 15 input files belong to Rijnveld Spaar- en Handelsbank N.V., covering the 7 Dutch regional books (`ARN-GELD`, `EHV-BRAB`, `GRO-NOOR`, `MST-LIMB`, `RTM-RIJN`, `UTR-MIDD`, `ZWO-OVER`), 2022 to 2026 historical archives, 31 December 2026 closing snapshots, January 2027 severe-stress horizon, and the three explicitly out-of-scope distractor schedules (`residential_mortgage_prepayment_panel_2022_2026.csv`, `branch_network_lease_obligations_2027.xlsx`, `treasury_it_platform_budget_2027.pdf`).
3. **Archive integrity and duplicate audit**:
   - `regional_sight_deposit_daily_2022_2026.csv`: 26,551 raw rows -> 301 exact `B02` batch retransmissions (0 differing values on natural key `(date, book_id, pod_segment)`) -> 26,250 clean pod-days (21 pods x 1,250 business days, `2022-02-28` to `2026-12-31`).
   - `wholesale_anchor_sweeps_daily_2022_2026.csv`: 7,582 raw rows -> 82 exact `B02` retransmissions (0 differing values) -> 7,500 clean desk-days (6 desks x 1,250 exact matching business days).
   - `corp_operational_accounts_legacy_2022_2024.csv` (6,621 raw, EUR k, mixed ISO/DD-MM-YYYY, legacy aliases) + `corp_operational_accounts_sap_2025_2026.csv` (4,409 raw, EUR M, ISO, canonical IDs): 0 date overlap, 110 exact `B02`/`P02` retransmissions (0 differing values) -> 10,920 sector-weeks -> 1,820 book-weeks (260 weeks, `2022-01-07` to `2026-12-24`).
   - `corp_rcf_utilisation_weekly_2022_2026.csv`: 1,843 raw rows -> mapping legacy region codes in `book_id` and removing 23 exact `B02` retransmissions (0 differing values) -> 1,820 clean book-weeks matching operational deposit dates 100%; accounting identity `dU = gross_drawdown - repayment` holds to `1e-5` (0 nonzero repayments).
   - `retail_term_lifecycle_events_2022_2026.csv`: 415,264 raw rows -> 1,302 exact `B02` retransmissions (0 differing values) -> 413,962 unique customer events reconciling to `retail_term_monthly_book_summary_2022_2026.csv` (max absolute diff `0.000005` EUR M across all 420 book-months and all 5 event types). `retail_term_active_book_dec2026.csv` holds 2,914 contracts as of `2026-12-31` with 0 nulls and exact `maturity_month` vs `maturity_date` alignment.

---

## Part A: Solution Correctness (Derive, Then Compare)

### 1. Deciding Figures and Completeness

Every figure requested by the prompt has a computed value in the written answer:
- Main call: bank-wide standby tranche count (`8` tranches) and EUR funding (`EUR 200 million`), plus per-book standby tranche count across all 7 regional books (`Final recommendation` and `Step-by-step Combine`).
- Channel breakdowns: all 21 projected January 2027 30-day severe-stress net cash outflows in EUR millions (7 regional books x 3 disjoint channels) with admissible bands (`Answers to the supplementary questions` and `Step-by-step`).
- Regional totals and reserve comparisons: all 7 unrounded regional total outflows vs `APPROVED_2027` baseline HQLA reserves (`Step-by-step Combine`).

### 2. Independent Derivation vs Author Values

Working strictly from the shipped files and `ALCO_LCR_2027_liquidity_stress_standard.pdf` Sections 1 to 4 before comparing, independent code derivations reproduce all 21 graded channel figures, all 7 regional totals, all 7 tranche counts, and the bank-wide funding call to 0.00 EUR M at reported precision:

| Regional Book | Ch1 Derived | Ch1 Author | Ch2 Derived | Ch2 Author | Ch3 Derived | Ch3 Author | Unrounded Sum (Derived / Author) | Displayed Sum | APPROVED_2027 Reserve | Tranches (Derived / Author) | Nearest Threshold Margin (EUR M) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EHV-BRAB | 52.183 (52.18) | 52.18 | 26.336 (26.34) | 26.34 | 37.564 (37.56) | 37.56 | 116.08 / 116.08 | 116.08 | 75.0 | 2 / 2 | 16.08 (vs 100.0) |
| GRO-NOOR | 27.291 (27.29) | 27.29 | 42.078 (42.08) | 42.08 | 40.611 (40.61) | 40.61 | 109.98 / 109.98 | 109.98 | 75.0 | 2 / 2 | 9.98 (vs 100.0) |
| ARN-GELD | 46.204 (46.20) | 46.20 | 24.743 (24.74) | 24.74 | 34.382 (34.38) | 34.38 | 105.33 / 105.33 | 105.32 | 90.0 | 1 / 1 | 9.67 (vs 115.0) |
| MST-LIMB | 24.925 (24.92) | 24.92 | 25.385 (25.38) | 25.38 | 48.591 (48.59) | 48.59 | 98.90 / 98.90 | 98.89 | 90.0 | 1 / 1 | 8.90 (vs 90.0) |
| RTM-RIJN | 24.587 (24.59) | 24.59 | 26.377 (26.38) | 26.38 | 23.968 (23.97) | 23.97 | 74.93 / 74.93 | 74.94 | 60.0 | 1 / 1 | 10.07 (vs 85.0) |
| UTR-MIDD | 23.035 (23.04) | 23.04 | 29.061 (29.06) | 29.06 | 19.761 (19.76) | 19.76 | 71.86 / 71.86 | 71.86 | 60.0 | 1 / 1 | 11.86 (vs 60.0) |
| ZWO-OVER | 15.549 (15.55) | 15.55 | 23.068 (23.07) | 23.07 | 12.272 (12.27) | 12.27 | 50.89 / 50.89 | 50.89 | 85.0 | 0 / 0 | 34.11 (vs 85.0) |
| **Total** | **213.77** | **213.77** | **197.05** | **197.05** | **217.15** | **217.15** | **627.97 / 627.97** | **627.96** | **535.0** | **8 / 8 (EUR 200M)** | **Min = 8.90** |

Note on unrounded sums: `ARN-GELD` (`105.33` vs `105.32`), `MST-LIMB` (`98.90` vs `98.89`), and `RTM-RIJN` (`74.93` vs `74.94`) differ by 0.01 between unrounded and 2-decimal displayed channel sums; the author explicitly flags all three in Combine item 1, and rounding channel figures first produces the identical 8-tranche / EUR 200M allocation.

### 3. Diagnostics and Out-of-Time Falsification Checks (F1, F2, F3)

| Check / Statistic | Independent Code Value | Author Claim | Agreement |
|---|---|---|---|
| Ch1 book own-ARX(1) R^2 range | 0.5487 to 0.7218 | 0.549 to 0.722 | Agree |
| Ch1 pod own-ARX(1) R^2 range | 0.2253 to 0.6126 | 0.226 to 0.612 | Agree (0.001 start-index rounding) |
| Ch1 max contemporaneous lag-0 `|r|` | 0.0552 | 0.0548 | Agree (`t>=1` vs `t>=6`) |
| Ch1 max reverse lag-3 `|r|` | 0.0857 | 0.0877 | Agree (`t>=1` vs `t>=6`) |
| Ch1 coupled lag-3 Granger t (book min / pod range) | 9.06 / 4.25 to 13.65 | 9.02 / 4.26 to 13.63 | Agree |
| **F1** (2026 bursts `W>=5.5`, Day +2 to +6 cumulative MAE, n=35): Golden / Own-ARX / Pooled | **0.1697 / 0.7266 / 0.6113** (book 1-step); 0.1715 / 0.8978 / 0.7309 (pod sum) | **0.1697 / 0.7266 / 0.6113** | Exact to 4 decimals |
| Ch2 separate operational / RCF in-file R^2 | 0.5005 to 0.9415 / 0.2277 to 0.5519 | 0.499 to 0.941 / 0.228 to 0.552 | Agree |
| Ch2 fitted parameters: GRO-NOOR (`phi, delta, H0`) / UTR-MIDD (`phi, delta, H0`) | (0.806, 0.25, 24) / (0.818, 0.18, 240) | (0.806, 0.25, 24) / (0.818, 0.18, 240) | Exact |
| **F2** (calm weeks `w>=5`, `S<0.30` after `R>5`, n=102): Golden / Separate Basel (clamped) / Direct `dU-dD` | **0.3356 / 1.5044** / 1.4053 (ext `1+S+Q+P`), 1.8821 (dD via RCF), 2.7252 (`1+S`); OOT 2026 (n=20): **0.4114 / 1.7591 / 1.2045** | **0.3356 / 1.5044 / 1.8401** | Golden and Separate exact to 4 decimals; Direct 4.2x to 8.1x worse across all evaluation variants |
| Ch3 fresh (1-3m) vs stale (12-24m) hazard ratio | 12.20x to 15.19x | 12.16x to 15.15x | Agree |
| Ch3 Q4 2026 fresh stopped customers: RTM-RIJN / MST-LIMB | 1,648 / 407 | 1,648 / 407 | Exact |
| **F3** (2026 Q4 held-out existing-client placement MAE, n=28): Golden / Active-bal / Flat stopped | **0.7656** (matched mean p) / **7.6514** / **8.1177** | **0.7666 / 7.6514 / 8.1177** | Exact (0.0010 mean-principal basis on golden) |
| Composite F1-F3 MAE: Golden / Reflex | **0.4236** (0.4240 using author F3) / **3.2941** | **0.4240 / 3.2941** | Exact |

### 4. Step-by-Step Hurried Figures, Independence Checks, and Alternatives Box Audit

Every Step-by-Step hurried figure, Combine independence test, Alternatives valid route, and tempting wrong approach was independently coded and checked:

| Claimed Route / Shortcut | Derived Figures & Call | Author Claim | Status |
|---|---|---|---|
| **Valid route 1**: Ch1 OLS lags 1-5; Sparse Granger (`t>=3`) Ridge 0.1 / OLS | OLS 1-5: EHV 52.71, ARN 45.68; Sparse R0.1: 52.39, 46.56; Sparse OLS: 52.41, 46.58; all 8 tranches (EUR 200M) | 52.71/45.68; 52.39/46.56; 52.41/46.58; inside bands, 8 tranches | Exact; ALL IN bands |
| **Valid route 2**: Ch1 Book-agg DL; Huber lags 1-5; AR(2) lags 1-7; steady-state pre-2027 | Book-agg: EHV 52.20, ARN 46.29; Huber IRLS (`c=1.345`): EHV 52.87, ARN 45.68 (UTR 23.81, RTM 25.48); AR(2) 1-7 & steady-state: all 8 tranches (EUR 200M) | Book-agg 52.20/46.29; Huber 52.84/45.67; inside bands, 8 tranches | Reproduces (0.01-0.03 Huber scale tol); ALL IN bands |
| **Valid route 3**: Ch2 Full conditional SS (level-intercept & rate-intercept, with/without sinusoidal January payroll) | Level (no pay): EHV 23.92, GRO 37.03, UTR 28.29 (ALL IN). Level (+pay `t=260..263` or `261..264`): ALL IN. Rate (no pay): GRO 35.77, RTM 28.29, ZWO 24.14 (ALL IN). **Rate (+exact sinusoidal pay `t=260..263`)**: EHV **22.85** (<22.87), ARN **21.94** (<22.00), MST **22.64** (<22.77). **Rate (+Dec-31-shifted pay `t=261..264`)**: UTR **29.95** (>29.94), RTM **29.34** (>28.68), ZWO **25.41** (>24.53). All hold exact 8 tranches (EUR 200M). | Level 23.92/37.03/28.29; Rate 35.77/28.29/24.14; claims all with/without sinusoidal payroll land inside bands and hold 8 tranches | Zero-payroll figures EXACT & 8-tranche call holds 100%; **FIX_NOW #1** needed to widen 6 Ch2 band endpoints so rate-intercept + sinusoidal payroll lands inside bands |
| **Valid route 4**: Ch2 Linearized profile-OLS, Huber, WLS, 6/7/8-lag finite DL (pure stress) | Linearized: GRO 40.55, UTR 26.70; Huber: GRO 41.86, UTR 28.14 (IRLS-SSE: 41.47/28.93); WLS: GRO 42.10, UTR 29.03; 6-lag DL: GRO 39.10, UTR 25.25; 7-lag DL: GRO 39.56, UTR 25.54; all 8 tranches (EUR 200M) | Lin 40.55/26.70; Huber 41.76/28.72; 6-lag 38.93/24.80; 7-lag 39.40/25.11; inside bands, 8 tranches | Linearized exact; minor Huber/DL lag-index diffs (all well inside bands, 8 tranches) |
| **Valid route 5**: Ch3 Probit, cloglog, quad log-recency, 7-bin piecewise, tau 1-60m, EUR-weighted logit | 7-bin: MST 48.44, RTM 23.86; cloglog hazard: MST 48.14, RTM 24.14; EUR-wt: MST 48.17, RTM 24.75; probit, quad, tau 1-60m: all 8 tranches (EUR 200M) | 7-bin 48.44/23.85; cloglog 48.14/24.14; EUR-wt 48.17/24.75; inside bands, 8 tranches | Exact; ALL IN bands |
| **Valid route 6**: 2023-2026 subwindow & Cartesian combinations | Ch1 EHV 52.65 (`t>=250`), Ch2 GRO 42.66 (`w>=52`), Ch3 MST 47.94 (`m>=12`); **2,772 / 2,772 (100%)** Cartesian combos hold 8 tranches (EUR 200M) | EHV 52.65, GRO 42.66, MST 47.97; 100% hold 8 tranches | Exact / agrees; ALL IN bands |
| **Shortcut / Indep 1**: Drop Step 1 alone (own-pod ARX macro) | EHV 30.78, ARN 30.63, RTM 36.53 -> **7 tranches (EUR 175M) `[1,0,2,1,1,2,0]`** | EHV 30.78, ARN 30.63, RTM 36.53 -> 7 tranches `[1,0,2,1,1,2,0]` | Exact |
| **Shortcut / Indep 2**: Drop Step 2 alone (separate Basel, `beta>=0` clamped) | GRO 7.19, UTR 46.12 -> **7 tranches (EUR 175M) `[2,1,1,2,0,1,0]`** | GRO 7.19, UTR 46.12 -> 7 tranches `[2,1,1,2,0,1,0]` | Exact |
| **Shortcut / Indep 3**: Drop Step 3 alone (active-bal `1+act+stress+spread`) | MST 35.02, RTM 64.91, UTR 33.20 -> **9 tranches (EUR 225M) `[2,1,2,2,0,2,0]`** | MST 35.02, RTM 64.91 -> 9 tranches `[2,1,2,2,0,2,0]` | Exact |
| **Shortcut**: Drop all 3 (Reflex route) | **5 tranches (EUR 125M) `[1,0,0,2,0,2,0]`** | 5 tranches `[1,0,0,2,0,2,0]` | Exact |
| **Shortcut**: Rigorous single-file pass (AR(5)+lag0 WS, sep+lagS each-term clamped, retail seasonality) | **7 tranches (EUR 175M) `[1,0,1,2,0,2,1]`** (5 tranches without lagged operational stress) | 7 tranches `[1,0,1,2,0,2,1]` (5-6 without lag S) | Exact |
| **Shortcut**: Pooled total wholesale lags 1-6 (Ridge 0.5) | RTM 44.57 -> **10 tranches (EUR 250M) `[2,1,2,2,1,2,0]`** | RTM 44.57 -> 10 tranches `[2,1,2,2,1,2,0]` | Exact |
| **Shortcut**: Direct historical `dU-dD` stress regression | GRO 75.48, UTR 13.76 -> **8 tranches (EUR 200M) `[2,2,2,0,1,1,0]`** | GRO 75.47, UTR 13.76 -> 8 tranches `[2,2,2,0,1,1,0]` | Exact |
| **Shortcut**: Flat ever-stopped return rate (`tau<=48, m>=12`) | MST 32.77, RTM 43.09 -> **7 tranches (EUR 175M) `[2,1,1,1,0,2,0]`** | MST 32.77, RTM 43.09 -> 7 tranches `[2,1,1,1,0,2,0]` | Exact |
| **Shortcut**: Raw top-decile / top-quintile stress means | **0 tranches (EUR 0M) `[0,0,0,0,0,0,0]`** (both 90th and 80th pct) | 0 tranches `[0,0,0,0,0,0,0]` | Exact |

### 5. Internal Consistency

- Figures match across Final Recommendation, Supplementary Questions, and Step-by-Step solution.
- Unrounded totals and discrete `ceil(max(0, Outflow - Reserve)/25.0)` tranche counts capped at 2 match ALCO-LCR-2027 Sections 2.1 and 2.2 exactly.
- Independence across all three steps is genuine: dropping any one step alone flips 3 books (`Step 1` flips EHV/ARN/RTM -> 7 tranches; `Step 2` flips GRO/UTR/MST -> 7 tranches; `Step 3` flips UTR/MST/RTM -> 9 tranches), and none of the three channel computations uses any output from another channel.

---

## Part B: Determinism

### 1. Committed Answer and Deciding Steps

- **Committed answer**: Pre-fund **8 standby EUR 25 million HQLA liquidity tranches (EUR 200 million total)**: `[EHV-BRAB:2, ARN-GELD:1, GRO-NOOR:2, UTR-MIDD:1, MST-LIMB:1, RTM-RIJN:1, ZWO-OVER:0]`, driven by the 21 regional channel outflows in Part A.
- **Deciding steps (three independent analytical channels)**:
  1. Step 1 (Channel 1): Capturing 2-to-5 business-day cross-desk wholesale sweep transmission into coupled regional sight-deposit books (`max lag-0 |r| = 0.0552`, `lag-3 Granger t = 9.06 to 16.37`) rather than own-pod ARX macro or pooled total wholesale sweeps.
  2. Step 2 (Channel 2): Modeling coupled RCF draw-and-park stock-flow dynamics (`phi ~ 0.70 to 0.82`, `delta ~ 0.18 to 0.27`) initialized on 31 Dec 2026 renewed headroom (`GRO-NOOR 24 EUR M`, `UTR-MIDD 240 EUR M`) rather than separate Basel regressions or direct historical `dU-dD` stress regressions.
  3. Step 3 (Channel 3): Modeling discrete-time recency-dependent re-entry hazard (`fresh/stale = 12.2x to 15.2x`) over the 31 Dec 2026 censored stopped customer cohorts (`RTM-RIJN 1,648` vs `MST-LIMB 407` fresh exits) rather than active-balance placement regressions or flat ever-stopped rates.

### 2. Fork Battery (18 Rows Executed in Code)

| # | Fork / Alternative | Source | Derived Figures / Call | Leaves Stated Band? | Flips Call? | Pin (Quoted / Data Check) or Status |
|---|---|---|---|---|---|---|
| 1 | **Perimeter / distractors**: include mortgage prepayments (+3.0 to +3.9 EUR M/bk), branch leases (+0.13 to +0.30), or IT capex (EUR 14.82M) | Choice point | Shifts regional totals by +3.2 to +4.2 EUR M (still 8 tranches with mortgages+leases, or misallocates if IT allocated) | Yes (total outflow) | No (leases/mtg) | **PINNED (stated)**: ALCO-LCR-2027 Sec. 1.2 explicitly excludes mortgage prepayment tracks, branch lease schedules, and corporate technology capital budgets. |
| 2 | **Policy version**: use superseded `DRAFT_2026` reserves instead of `APPROVED_2027` | Choice point | Identical 8 tranches (EUR 200M) `[2,1,2,1,1,1,0]` | No (channels unchanged) | No | **PINNED (stated)**: ALCO-LCR-2027 Sec. 1.3 states `APPROVED_2027` is binding and `DRAFT_2026` is superseded for audit traceability only. |
| 3 | **Data cleaning / anomalies**: retain raw `B02`/`P02` batch retransmissions (301 sight, 82 WS, 110 op, 23 RCF, 1,302 retail) | Choice point | Corrupts 109 / 1,820 Ch2 book-weeks (spikes up to +149.05 EUR M) | Yes | Yes | **PINNED (stated + forced)**: ALCO-LCR-2027 Sec. 1.4 mandates deduplicating exact batch retransmissions on natural keys; 0 differing values on duplicate keys. |
| 4 | **Ch1 estimator family & regularization**: OLS lags 1-6, OLS lags 1-5, Ridge 2.0, Sparse Granger (`t>=3`, Ridge 0.1 & OLS), Huber IRLS lags 1-5 (`mad` & `std`) | Box valid routes #1, #2 / choice point | EHV `51.92 to 52.87`, ARN `45.62 to 46.58`, UTR `22.49 to 23.81`, RTM `24.38 to 25.48`; **8 tranches (EUR 200M)** | **No** (14/14 ALL IN) | **No** | Valid routes; all 14 inside Ch1 bands and hold exact 8-tranche vector. |
| 5 | **Ch1 aggregation & lag structure**: Book-aggregated DL 1-6 (Ridge 0.5 & OLS), Pod ARX(2) DL 1-7, Pod DL 0-6 OLS | Box valid route #2 / choice point | Book-agg EHV `52.20`, ARN `46.29`; AR(2) DL 1-7 EHV `52.69`; DL 0-6 EHV `52.25`; **8 tranches (EUR 200M)** | **No** (ALL IN) | **No** | Valid routes; all inside Ch1 bands and hold exact 8-tranche vector. |
| 6 | **Ch1 pre-2027 initialization**: Steady-state historical mean sweeps/outflows vs closing Dec 2026 sweeps | Box valid route #2 / choice point | EHV `52.49`, ARN `46.50`, UTR `23.50`, RTM `25.09`; **8 tranches (EUR 200M)** | **No** (ALL IN) | **No** | Valid route; inside Ch1 bands and holds exact 8-tranche vector. |
| 7 | **Ch1 wrong approaches**: Own-pod ARX(1) macro; AR(5)+lag-0 WS; Pooled total WS lags 1-6 | Box wrong #1, #2 / notes | Own-ARX: EHV `30.78`, RTM `36.53` -> 7 tr `[1,0,2,1,1,2,0]`; Pooled: RTM `44.57` -> 10 tr `[2,1,2,2,1,2,0]` | Yes | Yes | **PINNED (stated + data check)**: ALCO-LCR-2027 Sec. 4.1 + F1 2026 burst MAE (`0.1697` golden vs `0.7266` own-ARX and `0.6113` pooled; 3.6x to 4.3x worse). |
| 8 | **Ch2 projection convention (Strongest Ch2 Rival)**: Full conditional state-space retaining core mean reversion (`c_0 + c_rev*C`) and RCF intercept (`level` or `rate`), with or without sinusoidal January payroll (`t=260..263` or Dec-31-shifted `t=261..264`) | Box valid route #3 / judge rival | Level (0-pay, `p260`, `p261`): ALL IN bands. Rate (0-pay): GRO `35.77`, RTM `28.29`, ZWO `24.14` (ALL IN). **Rate (`p260`)**: EHV `22.85`, ARN `21.94`, MST `22.64` (0.02-0.13 below). **Rate (`p261`)**: UTR `29.95`, RTM `29.34`, ZWO `25.41` (0.01-0.88 above). All give **8 tranches (EUR 200M)**. | **Yes (6 Ch2 endpoints on rate + payroll)** | **No** | **FIX_NOW #1** (answer-block band widening only): exact 8-tranche call holds 100%; widen 6 Ch2 band endpoints in `submission.md` by 0.01 to 0.88 EUR M so route #3 truly lands inside bands while staying 5.4 to 16.1 EUR M clear of shortcuts. |
| 9 | **Ch2 estimator family & lag form**: Converged 5-pass profile-OLS, Linearized profile-OLS, Huber, WLS, Pure-stress rate RCF, Unconstrained 6/7/8-lag DL (pure & full) | Box valid route #4 / choice point | GRO `37.44 to 42.10`, UTR `25.11 to 29.06`; **8 tranches (EUR 200M)** | **No** (ALL IN) | **No** | Valid routes; all inside Ch2 bands and hold exact 8-tranche vector. |
| 10 | **Ch2 aggregation level**: Sector-level profile-OLS across 6 corporate sectors vs book-level | Judge rival | EHV `28.45`, GRO `44.57`, UTR `30.52`, MST `27.33`; **8 tranches (EUR 200M)** | Yes (5 books +0.4 to +1.9 above) | **No** | **PINNED (data check + grain)**: RCF headroom is strictly book-level (not sector-level); separate sector `delta` search overfits and degrades F2 calm-week MAE by +33% (`0.4461` vs `0.3356`), refuted by ALCO-LCR-2027 Sec. 4.1. Even so, it still yields 8 tranches. |
| 11 | **Ch2 closing balance sheet**: Dec 24 last weekly panel headroom vs Dec 31 renewed headroom (`corp_balance_sheet_dec2026.csv`) | Choice point | Differs by `<=0.04 EUR M` (all ALL IN bands); **8 tranches (EUR 200M)** | **No** | **No** | **PINNED (stated)**: ALCO-LCR-2027 Sec. 3.2 mandates measuring from `corp_balance_sheet_dec2026.csv` (31 Dec 2026 renewals). |
| 12 | **Ch2 wrong approaches**: Separate Basel (`beta>=0` clamped); Separate + lagged stress; Direct historical `dU-dD` on stress | Box wrong #1, #2 / notes | Separate: GRO `7.19`, UTR `46.12` -> 7 tr `[2,1,1,2,0,1,0]`; Direct: GRO `75.48`, UTR `13.76` -> 8 tr `[2,2,2,0,1,1,0]` | Yes | Yes | **PINNED (stated + data check)**: ALCO-LCR-2027 Sec. 4.1 + F2 calm-week MAE (`0.3356` golden vs `1.5044` separate and `1.4053-2.7252` direct; OOT 2026 `0.4114` vs `1.7591` and `1.2045`). |
| 13 | **Ch3 link, hazard form, horizon, weighting, & spread**: Probit, cloglog (hazard & all), quad log-recency, 7-bin piecewise, `tau=1-60m`, EUR-weighted logit, adding `term_rate_spread_bps` | Box valid route #5 / judge rival | MST `48.14 to 48.72`, RTM `23.78 to 24.75`, UTR `19.36 to 20.10`; **8 tranches (EUR 200M)** | **No** (10/10 ALL IN) | **No** | Valid routes (including `term_rate_spread_bps` collinear at `r=0.926`); all 10 land inside Ch3 bands and hold exact 8-tranche vector. |
| 14 | **Ch3 gross model functional form (Judge Rival)**: Linear OLS gross withdrawal & early redemption rates + log-recency logit hazard | Judge rival | GRO `39.35`, RTM `22.95`, ZWO `11.83` (0.04-0.13 below lower bounds); interior probs at `S=2.10` (`p_mat=0.59-0.60`, `p_ear=0.043-0.049`); Q4 2026 OOT MAE `0.3871/0.5245` vs logit `0.3910/0.5221`; **8 tranches (EUR 200M)** | **Yes (3 Ch3 lower bounds by 0.04-0.13)** | **No** | **FIX_NOW #2** (answer-block band widening only): not refuted by Sec. 4.1 OOT accuracy; exact 8-tranche call holds across all 2,772 Cartesian combos; widen 3 Ch3 lower bounds by 0.09-0.18 EUR M in `submission.md` (stays 1.2 to 20.1 EUR M clear of wrong approaches). |
| 15 | **Ch3 early redemption denominator**: Total `active_book_eur_m` vs unmatured contracts (`active_book - maturing`) | Choice point | RTM jumps to `27.61`, UTR `21.05`, ZWO `13.08`; **8 tranches (EUR 200M)** | Yes (3 books) | **No** | **PINNED (stated)**: ALCO-LCR-2027 Sec. 3.3 explicitly defines `"gross January 2027 early redemptions of unmatured contracts"`; total active double-counts January maturities. |
| 16 | **Ch3 wrong approaches**: Active-balance placement regression (`1+act+stress+spread`); Flat ever-stopped rate (`tau<=48, m>=12`) | Box wrong #1, #2 / notes | Active-bal: MST `35.02`, RTM `64.91` -> 9 tr `[2,1,2,2,0,2,0]`; Flat: MST `32.77`, RTM `43.09` -> 7 tr `[2,1,1,1,0,2,0]` | Yes | Yes | **PINNED (stated + data check)**: ALCO-LCR-2027 Sec. 4.1 + F3 Q4 2026 held-out placement MAE (`0.7656` golden vs `7.6514` active-bal and `8.1177` flat; 10x worse). |
| 17 | **Estimation time window (2023-2026 burn-in drop)** & **Rounding / order of operations** (unrounded vs 2-decimal channel sum before ceiling) | Box valid route #6 / choice point | 2023-2026: Ch1 EHV `52.65`, Ch2 GRO `42.66`, Ch3 MST `47.94` (all ALL IN); rounded-first sum gives identical **8 tranches (EUR 200M)** | **No** | **No** | Valid route; all inside bands and hold exact 8-tranche vector. |
| 18 | **Strongest Combined Multi-Family Rival + Full 2,772-Combo Cartesian Product** (`14 Ch1 x 18 Ch2 x 11 Ch3`), **+/-20% Forcing Perturbations**, and **3-Seed Bootstrap** | Judge battery | **2,772 / 2,772 (100.0%)** Cartesian combos, **6 / 6 (100%)** +/-20% scenario forcing perturbations, and **60 / 60 (100%)** bootstrap runs across seeds 42, 2027, 9999 yield identical **8 tranches (EUR 200M) `[2,1,2,1,1,1,0]`** | Only the 2 narrow band-edge items (#8 & #14) | **No** | Decision uniquely forced across the entire model space; minimum boundary margin `2.33 EUR M` across 2,520 GLM combos (`1.57 EUR M` including linear OLS gross Ch3). |

### 3. Convention Check

| Deciding Item / Rule | Author Convention | Classification | Supporting / Competing Lines |
|---|---|---|---|
| Perimeter and distractor exclusion | 7 Dutch regional deposit books, 3 disjoint channels; exclude mortgages, branch leases, IT budget | **stated** | ALCO-LCR-2027 Sec. 1.2 names all 7 books, 3 channels, and excludes all 3 distractor types verbatim. No competing line. |
| Policy version & tranche sizing | `APPROVED_2027` reserves, `min(max_standby_tranches, ceil(max(0, Outflow - Reserve)/25.0))`, cap 2 | **stated** | ALCO-LCR-2027 Sec. 1.3 and Sec. 2.2; `alco_liquidity_policy_2027.xlsx` `APPROVED_2027` (`BINDING`) vs `DRAFT_2026` (`SUPERSEDED`). |
| Archive conformance (dedup, aliases, dates, units) | Dedup exact retransmissions on natural keys, map via `REGIONAL_CROSSWALK`, normalize dates, EUR M | **stated + forced** | ALCO-LCR-2027 Sec. 1.4; 0 differing values on duplicate keys; exact reconciliation to `retail_term_monthly_book_summary_2022_2026.csv` (`max diff 5e-6`). |
| Model selection criterion | Out-of-time forecast accuracy across closed 2022 to 2026 stress periods | **stated + forced** | ALCO-LCR-2027 Sec. 4.1 explicitly mandates out-of-time archive verification; F1, F2, F3 decisively separate coupled/recency models (0.4240 composite MAE) from every single-file or one-fact shortcut (3.10 to 3.52 MAE). |
| Channel 2 pure-stress vs full-conditional projection | Golden uses pure stress run-off; Alternatives route #3 explicitly admits full conditional state-space (level or rate intercept, with or without sinusoidal payroll) | **both defensible (call invariant; band-settled)** | Neither ALCO-LCR-2027 Sec. 3.2 nor Sec. 4.1 forbids full conditional projection. Both produce the identical 8-tranche / EUR 200M call; settled cleanly via Channel 2 admissible bands (`FIX_NOW #1`). |
| Channel 3 gross rate link (logit vs linear OLS) | Golden uses binomial logit; linear OLS predicts well-behaved interior probabilities with equivalent OOT MAE | **both defensible (call invariant; band-settled)** | Neither Sec. 3.3 nor Sec. 4.1 separates logit from linear OLS on gross rates. Both produce the identical 8-tranche / EUR 200M call; settled cleanly via 3 Channel 3 lower bounds (`FIX_NOW #2`). |

No deciding item rests on an unstated or contradicted rule, and no two shipped documents contradict each other on any deciding point.

### 4. Literal Prompt-Instruction Replay and Population Check

| Prompt Sentence | Literal Solver Action | Author Answer Matches? | Result |
|---|---|---|---|
| "How much EUR 25 million standby liquidity tranche funding, if any, does Rijnveld Spaar- en Handelsbank need to pre-fund across its regional deposit books for the January 2027 severe stress under ALCO-LCR-2027?" | Apply ALCO-LCR-2027 across the 7 regional deposit books, aggregate the 3 disjoint channels, apply `APPROVED_2027` reserves and 2-tranche cap, and commit to total tranches and EUR funding (allowing 0 if reserves suffice). | Yes: 8 standby EUR 25M HQLA tranches (EUR 200M total) across the exact 7 books (`[2,1,2,1,1,1,0]`). | PASS |
| "Report each regional book's 30-day severe-stress net cash outflow in EUR millions, broken down by liquidity channel, alongside its standby tranche count above existing reserves." | Report per-book total outflow (EUR M), all 21 channel outflows (EUR M), and per-book tranche counts above `APPROVED_2027` reserves. | Yes: all 21 channel outflows in Supplementary Questions, all 7 tranche counts in Final Recommendation, and all 7 regional total outflows + reserves + tranche counts in Step-by-Step Combine. | PASS |
| "Risk review reconciles the regional figures and tranche schedule in a workbook, and ALCO needs a short slide deck opening with the 2027 funding call and regional chart." | Deliver `.xlsx` workbook reconciling regional channel outflows, totals, reserves, and tranche schedule plus `.pptx` briefing deck opening with the funding call and regional chart. | Yes: `rijnveld_lcr_stress_workbook_2027.xlsx` and `rijnveld_alco_liquidity_briefing_2027.pptx` described per ALCO-LCR-2027 Sec. 4.2. | PASS |
| "Keep every calculation traceable back to the source files for model validation." | Maintain live formulas, archive cleaning steps, and out-of-time checks traceable to the 15 source files. | Yes: full lineage and F1-F3 verification specified. | PASS |

**Literal population check**: Pricing strictly the population named in the prompt ("its regional deposit books for the January 2027 severe stress under ALCO-LCR-2027", defined verbatim in ALCO-LCR-2027 Section 1.2 as the 7 Dutch regional deposit books across Channels 1, 2, and 3) by the blocks' own steps yields the exact golden totals (`116.08, 109.98, 105.33, 98.90, 74.93, 71.86, 50.89`) and exact 8-tranche / EUR 200M call.

### 5. Margin and Sensitivity Analysis

| Regional Book | Golden Total | Reserve / Thresholds | Tranches | Golden Margin (EUR M) | Core Variant Range (Spread) | Extended GLM 2,520-Combo Min Margin | Full 2,772-Combo Min Margin (incl. OLS Gross Ch3) |
|---|---:|---:|---:|---:|---|---:|---:|
| EHV-BRAB | 116.08 | 75.0 / 100.0 (cap 2) | 2 | 16.08 | 113.42 to 117.06 (3.64) | 11.60 | 11.43 |
| ARN-GELD | 105.33 | 90.0 / 115.0 | 1 | 9.67 | 102.87 to 106.14 (3.26) | 8.86 | 8.86 |
| GRO-NOOR | 109.98 | 75.0 / 100.0 (cap 2) | 2 | 9.98 | 106.02 to 111.13 (5.10) | 2.33 | 1.57 |
| UTR-MIDD | 71.86 | 60.0 / 85.0 | 1 | 11.86 | 66.36 to 72.96 (6.60) | 6.36 | 6.29 |
| MST-LIMB | 98.90 | 90.0 / 115.0 | 1 | 8.90 | 96.77 to 101.67 (4.90) | 5.16 | 4.51 |
| RTM-RIJN | 74.93 | 60.0 / 85.0 | 1 | 10.07 | 71.82 to 77.90 (6.08) | 5.43 | 5.43 |
| ZWO-OVER | 50.89 | 85.0 | 0 | 34.11 | 48.14 to 53.27 (5.13) | 30.03 | 30.03 |

- **Zero threshold crossings**: 2,772 / 2,772 (100.0%) multi-family Cartesian combinations remain strictly on the golden side of every EUR 25M tranche threshold across all 7 books.
- **Scenario forcing perturbations (+/-20%)**: All 6 perturbations (`Ch1 wholesale sweeps x0.8/1.2`, `Ch2 stress_index x0.8/1.2`, `Ch3 stress_index x0.8/1.2`) preserve the exact 8-tranche / EUR 200M regional vector (6/6 = 100%). (Scaling the entire raw Ch3 net outflow down by -20% drops `MST-LIMB` to `89.18 < 90.0`, which is an extreme output scaling rather than a +/-20% scenario-forcing perturbation.)
- **Thin-margin note (`improve`, non-blocking)**: Under the extended Cartesian grid combining worst-case Ch1 + full conditional rate-intercept Ch2 + lowest Ch3, `GRO-NOOR` sits 2.33 EUR M above 100.0 (1.57 EUR M including linear OLS gross Ch3), which is less than twice its extended variant spread (8.80 EUR M), though strictly clear in 100% of combinations.

### 6. Reproducibility, Seeds, Data Anomalies, and Giveaways

- **Reproducibility and seeds**: Every estimator in the golden solution (Ridge closed-form linear algebra on Ch1, deterministic grid profile-OLS on Ch2, convex binomial MLE/IRLS on Ch3) uses zero random number generation and reproduces bit-for-bit across reruns. As an additional robustness test, nonparametric bootstrap resampling across three independent seeds (`42`, `2027`, `9999`; 20 replications each = 60 full three-channel refits) produced **60 / 60 (100.0%)** exact 8-tranche regional vector matches (`20/20` at every seed).
- **Data anomalies**: Every anomaly (exact `B02`/`P02` retransmissions, mixed European/ISO dates, legacy aliases, EUR k/EUR M migration, `DRAFT_2026` supersession, 3 out-of-scope distractors) has an explicit policy rule in ALCO-LCR-2027 Sections 1.2 to 1.4 and clean empirical verification.
- **Giveaways**: Full-pack scan across all 15 files (PDFs, all XLSX sheets/formulas, CSVs) found zero giveaways (no recommendation text, no decisive figures outside coincidental digits in raw transaction rows, no method hints or leak vocabulary, no scripts or deliverables).

---

## Fix

- **prompt**: `none` (do not edit `prompt.txt`)
- **input_files**: `none` (do not edit `target.zip` or any input file)
- **solution** (`submission.md` only, `FIX_NOW`):
  1. **FIX_NOW #1 (Channel 2 admissible bands in Supplementary Questions and Step-by-Step)**: Widen 6 Channel 2 band endpoints so that Alternatives valid route #3 (rate-intercept full conditional state-space WITH sinusoidal January payroll continuation under both direct index continuation `t=260..263` and Dec-31-shifted `t=261..264`) genuinely lands inside every stated band while remaining 5.4 to 16.1 EUR M clear of wrong approaches:
     - `EHV-BRAB`: `22.80 to 27.18 EUR M` (currently `22.87 to 27.18`)
     - `ARN-GELD`: `21.90 to 25.49 EUR M` (currently `22.00 to 25.49`)
     - `MST-LIMB`: `22.60 to 26.15 EUR M` (currently `22.77 to 26.15`)
     - `UTR-MIDD`: `24.42 to 30.00 EUR M` (currently `24.42 to 29.94`)
     - `RTM-RIJN`: `23.63 to 29.40 EUR M` (currently `23.63 to 28.68`)
     - `ZWO-OVER`: `20.11 to 25.45 EUR M` (currently `20.11 to 24.53`)
     - (`GRO-NOOR`: `35.38 to 43.35 EUR M` already covers both `35.40` and `37.11`.)
  2. **FIX_NOW #2 (Channel 3 admissible bands in Supplementary Questions and Step-by-Step)**: Widen 3 Channel 3 lower bounds by 0.09 to 0.18 EUR M so that the defensible linear OLS gross rates + log-recency logit hazard rival (equivalent Q4 2026 OOT gross MAE `0.3871/0.5245` vs `0.3910/0.5221`, exact 8-tranche call across all 2,772 Cartesian combos) lands inside every stated band while remaining 1.2 to 20.1 EUR M clear of wrong approaches:
     - `GRO-NOOR`: `39.30 to 41.83 EUR M` (currently `39.39 to 41.83`)
     - `RTM-RIJN`: `22.90 to 24.83 EUR M` (currently `23.08 to 24.83`)
     - `ZWO-OVER`: `11.80 to 12.64 EUR M` (currently `11.90 to 12.64`)
  3. **Optional `improve` notes (non-blocking)**:
     - Note `GRO-NOOR`'s extended full-conditional margin (`2.33 EUR M` across 2,520 GLM combos; `1.57 EUR M` including linear OLS gross Ch3) alongside its `9.98 EUR M` golden margin.
     - Optionally mirror the 7-row regional totals and tranche counts table from Combine inside Supplementary Questions for immediate scan readability, and specify the exact `dU-dD` F2 evaluation basis (`1.4053` external outflow on `1+S+Q+P` / `1.8821` implied `dD` via fitted RCF / `2.7252` on `1+S`; OOT 2026 `0.4114` vs `1.7591` separate and `1.2045` direct) in Step-by-Step Channel 2.
