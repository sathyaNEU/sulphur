# Determinism Check Report: task38 (Holistic Audit v6 Replay, Determinism Mode)

In-house pre-platform replay of Holistic Audit v6 (Step 0, Part A, Part B, plus Gates A to E), 2026-12-12.
Manifest MD5s (`holistic.py --mode determinism`): `prompt.txt` `6036c4a8e0686f6e095da10f6d88f164`, `target.zip` `eccf3d29d56be25d4f48f0d8014a3867`, `submission.md` `6933a2cb85bb200ed5ac166b5acd3d00`.
Inputs verified: 12 shipped files (isolated workspace only).

## Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block edits only in `submission.md`; zero changes required to `prompt.txt` or `target.zip`)
- **correctness**: `correct` on the committed recommendation and every deciding layer figure, total, headroom, and archive diagnostic; minor defects limited to 3 secondary wrong-approach claims in the Alternatives box and 4 precision/completeness wording items in the written blocks.
- **figures_checked**: 12 deciding layer figures (4 rules x 3 layers), 4 unrounded totals, 4 ceiling headrooms, 12 rail-level intermediate parameters, 6 archive diagnostic statistics (F1, F2, F3 observed and predicted) plus composite error, 6 valid-route families (and all 64 Cartesian combinations), 6 +/-20% layer-forcing perturbations, 3 bootstrap seeds (B = 100 each plus L1 wallet bootstrap), and 14 wrong-approach / shortcut figures.
- **mismatches**:
  1. Zero mismatches on any deciding layer figure, unrounded total, headroom, or the Rule B call.
  2. Alternatives box Tempting Wrong Approach 2: `"unweighted x regression drops Keep Current to 42.79 AUD M calling Keep Current"` does not reproduce under unweighted OLS of `y` or `y/V` on `x` (unweighted OLS of `y` on `[1, x]` has negative slopes on all four rails and yields Keep Current `65.54` clipped / `84.05` unclipped; unweighted rate OLS `y/V ~ 1 + x` yields Keep Current `56.80` calling Rule B); `42.79 AUD M` (`42.7946`) is actually produced by the strict `x > 0` cutoff (`L3 KC = 13.517` + golden `L1 15.024` + `L2 14.254`).
  3. Alternatives box Tempting Wrong Approach 2: `"strict cutoffs rev >= 4, tau <= 4, and x > 0 put Rule A at 39.41 AUD M calling Rule A"` and `"generous blanket over-corrections push Rule B to 76.82 AUD M calling Rule C"` omit operational definitions and did not reproduce (`rev >= 4` + `tau <= 4` variants + `x > 0` gave Rule A `32.12` to `34.73`, or `44.50` with raw audit mean; no formula is stated for blanket over-corrections).
  4. Step 3 wording: `(-0.3108, -0.3202, -0.0143, -0.0072)` is described as `"raw account-level correlation corr(x, y)"`, but those exact numbers are the **account-quarter-level** correlations (`n = 18,000` per rail); account-level correlations (`n = 1,500` per rail) are `(-0.7090, -0.7226, -0.3766, -0.3481)`.
  5. Step 3 wording: `"trend-adjusted intake tags"` (`10.79 / 20.30 AUD M`) reproduces exactly as the **2-year FY2025/26 to FY2026/27 average intake tags scaled by the FY2027/28 growth multiplier** (`10.791 / 20.301`), whereas linear annual/quarterly trend extrapolation of intake tags gives `9.84 / 18.26` or `9.39 / 17.46 AUD M`.
  6. Minor completeness / rebuild-on-their-own omissions: (a) the four headline total outflows (`57.11, 59.67, 45.71, 22.44 AUD M`) and headrooms (`-7.11, -9.67, +4.29, +27.56 AUD M`) appear only in `Combine`, not in `Final recommendation` or `Supplementary questions`; (b) Step 2 does not state right-closed binning (`pd.cut(..., right=True, include_lowest=True)`) on `(tau - 1)/(L_e - 1)` (left-closed binning gives `19.49` vs `19.68`, still inside band) and calls `-106.1 / +12.5` `"volume-adjusted"` when it adjusts for both `settled_volume_aud` and `billing_disputes_aud` (`-106.11 / +12.52` vs volume-only `-106.54 / +12.64`); (c) Valid Route 2 7-day rounded grid MMPP MLE gives Rule A `23.44 to 23.51` and Rule B `16.28 to 16.29` under standard 7-day rounding (vs stated `23.39 / 16.28`, all inside band); (d) Combine's bootstrap note (`SE = 0.296 AUD M` on Rule B) resamples endpoints (Layer 2) and accounts (Layer 3) while holding Layer 1 at its MLE without stating that Layer 1 is held fixed (including Layer 1 wallet resampling yields combined `SE = 0.559 AUD M`, still `7.7 SE` below `50.00`).
- **decision_reproduces**: `yes` (`Rule B`, `45.71 AUD M`, `+4.29 AUD M` headroom below the binding `AUD 50.00 million` ceiling).
- **determinism**: `pinned` on the decision call (`Rule B` is uniquely forced across every defensible method and all 24 tested forks). One graded-figure-only band issue was identified on Layer 3 Rule B (within-account / two-way account+quarter FE WLS), settleable inside `submission.md`.
- **unpinned_forks**:
  - Call-flipping unpinned forks: `none`.
  - Graded-figure-only rival outside stated +/-3% band: **Layer 3 Within-Account FE WLS (`within_acc_fe_wls`) and Account+Quarter TWFE WLS (`twfe_acc_qtr_wls`)** yield Layer 3 Keep Current `27.38 to 27.40` (in band `26.99 to 28.67`), Rule A `22.23` (in band `21.88 to 23.25`), **Rule B `10.14 to 10.15 AUD M` (`0.09 to 0.10 AUD M` above upper band `10.05`)**, and Rule C `5.70` (in band `5.51 to 5.86`), with total Rule B `46.10 AUD M` (keeps **Rule B** cleanly by `3.90 AUD M`). Settle in `submission.md` by widening the Layer 3 Rule B band to `9.46 to 10.20 AUD M` (or citing the zero within-account residual intraclass correlation `rho in [-0.0018, -0.00001]` and Hausman joint test `chi2_4 = 4.21, p = 0.38` confirming pooled efficiency).
- **giveaways**: `none` (zero occurrences of the recommendation, method labels, or headline totals in PDF, XLSX, JSON, or CSV metadata/text; numeric regex hits inside CSVs were random decimal substrings in transaction dollar amounts).

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions (with exact values and bands for all 4 options across all 3 layers), Step-by-Step (Independent steps 1, 2, 3, and Combine), and Alternatives (6 valid routes and 2 tempting wrong approaches) are all populated with computed values.
2. **Inputs belong to this task**: PASS. Every entity (`CoralPay Instant Clearing Pty Ltd`, `ABN 49 618 402 917`, Minute `CP-RC-FY28-04`, rails `payid_p2p`, `qr_merchant`, `outbound_remit`, `gig_payout`, options `Keep Current`, `Rule A`, `Rule B`, `Rule C`), dates (`1 July 2024 to 30 June 2027`, forecast FY2027/28 as of `30 June 2027`), and all 12 input files match the prompt and written answer.
3. **Vocabulary / Gate B check**: Every distinctive term in Final Recommendation (`Rule B`, `CP-RC-FY28-04`, `Keep Current`, `Rule A`, `Rule C`, `emergency platform throttle`, `persistent mule-wallet illicit outflows`, `compromised-endpoint scam outflows`, `disputed instant-transfer ATO and APP scam outflows`) appears verbatim in `coralpay_risk_committee_minute_fy28.pdf` and `npp_rule_catalogue_fy28.json`. All 3 XLSX sheets, 2 PDF pages (including the Section 2.2 disruption table), JSON rules, and 9 CSV schemas were verified directly.

---

## Part A: Solution Correctness (Gates A and B)

### 1. Independent Derivation vs Author Values (All Deciding Figures)

All figures were derived directly from the 12 shipped input files in isolated Python scripts (`python3 -I`) following Board Risk Committee Minute `CP-RC-FY28-04` Sections 1 to 4, `coralpay_npp_operating_forecast_fy28.xlsx`, and `npp_rule_catalogue_fy28.json`, then compared against the author's written blocks.

| Metric (FY2027/28, AUD M) | Keep Current (Derived / Author) | Rule A (Derived / Author) | Rule B (Derived / Author) | Rule C (Derived / Author) | Agreement |
|---|---|---|---|---|---|
| Layer 1: Persistent mule-wallet outflows | `15.0241` -> `15.02` / `15.02` | `23.4738` -> `23.47` / `23.47` | `16.2748` -> `16.27` / `16.27` | `7.9041` -> `7.90` / `7.90` | Exact match |
| Layer 2: Compromised-endpoint scam outflows | `14.2535` -> `14.25` / `14.25` | `13.6252` -> `13.63` / `13.63` | `19.6842` -> `19.68` / `19.68` | `8.8463` -> `8.85` / `8.85` | Exact match |
| Layer 3: Disputed ATO & APP scam outflows | `27.8288` -> `27.83` / `27.83` | `22.5663` -> `22.57` / `22.57` | `9.7540` -> `9.75` / `9.75` | `5.6851` -> `5.69` / `5.69` | Exact match |
| **Total unmitigated outflows (unrounded sum)** | `57.1064` -> **`57.11`** / `57.11` | `59.6652` -> **`59.67`** / `59.67` | `45.7131` -> **`45.71`** / `45.71` | `22.4354` -> **`22.44`** / `22.44` | Exact match |
| Headroom vs AUD 50.00M ceiling | `-7.11` / `-7.11` (Breaches) | `-9.67` / `-9.67` (Breaches) | **`+4.29`** / `+4.29` (Qualifies) | `+27.56` / `+27.56` (Qualifies) | Exact match |
| Disruption order (alerts/yr) | 1 (`18,400`) | 2 (`24,800`) | **3 (`33,500`) - ADOPTED** | 4 (`46,200`) | Exact match |

### 2. Step-by-Step Intermediate Figures, Diagnostics, and Grain Check

- **Layer 1 (`wallet_pkyc_registry_fy25_fy27.csv`, `pkyc_wallet_reviews_fy25_fy27.csv`)**:
  - Active cohort: `20,000` active wallets (`5,000`/rail), `1,814` `CLOSED_PRE_FY25` excluded (zero reviews belong to closed wallets). Reviews: `110,138` raw minus `1,306` exact batch duplicates = `108,832` unique `review_id` (`68,535` ISO-8601, `40,297` AU `DD/MM/YYYY`, zero `NaT`, span `2024-07-01 00:51:19` to `2027-06-30 23:25:11`); `202` active wallets have zero reviews (`payid_p2p` 80, `qr_merchant` 96, `outbound_remit` 14, `gig_payout` 12).
  - Diagnostic F1 (truncation-free 90-day next-review probability, `t <= 1,005` days): `qr_merchant` `0.5598` mule vs `0.2498` standard; `outbound_remit` `0.2641` mule vs `0.4779` standard; contrast `(0.5598 - 0.2498) - (0.2641 - 0.4779) = 0.5238` (exact match). Verified that `PERIODIC_SWEEP` exhibits the exact same state-dependent arrival contrast and mule rate as all other `trigger_channel` values, so no unbiased review channel exists.
  - Exact 4-parameter 2-state MMPP MLE reproduces `pi1` and `nu1/nu0` to 2 decimals: `payid_p2p` `9.81%` (`2.92`), `qr_merchant` `9.54%` (`4.62`), `outbound_remit` `30.04%` (`0.21`), `gig_payout` `25.66%` (`0.26`), predicted 90-day contrast `0.5320` (exact match). Observed zero-review counts and mean review counts match homogeneous MMPP predictions (`80 vs 87.3`, `96 vs 100.2`, `14 vs 13.0`, `12 vs 15.7`), ruling out wallet frailty.
- **Layer 2 (`endpoint_security_audits_fy25_fy27.csv`, `endpoint_weekly_claims_fy25_fy27.csv`)**:
  - Audits: `11,278` raw minus `156` exact duplicates = `11,122` unique `audit_id`. Weekly ledgers: `100,938` raw minus `1,098` exact duplicates = `99,840` unique `claim_week_id` (`640` endpoints x `156` weeks balanced panel). Every endpoint (`640/640`) has a strictly constant inter-audit cycle length `L_e in {5, 6, 7, 12, 13, 14, 20, 21, 22, 23}`.
  - Diagnostic F2: Pooled audit minus non-audit `total_unauth_claims_aud` is `-135.4` (`payid_p2p`) and `-13.5` (`qr_merchant`); volume+billing-adjusted OLS is `-106.11` and `+12.52` (author says `"volume-adjusted"` `-106.1 / +12.5`; volume-only is `-106.54 / +12.64`). Calendar-week-demeaned immediate post-audit drop `U_(e,t+1) - U_(e,t)` averages `-2663.5 AUD/wk` (`payid_p2p -2589.7`, `qr_merchant -2737.4`) while `settled_volume_aud` (`+305.5 / +683.1`) and `billing_disputes_aud` (`+2.4 / +3.0`) stay flat (all exact matches).
  - Exact TWFE with 10 right-closed equal-width bins (`pd.cut` on `u = (tau - 1)/(L_e - 1)`, `right=True, include_lowest=True`) reproduces all four rail rates (`1551.0, 1606.2, 1027.4, 929.3 AUD/wk`), audit peaks (`3025.7, 3175.5, 1499.6, 1352.5`), `delta_bar` (`-1474.7, -1569.3, -472.3, -423.3`), and predicted post-audit drop `-2664.5 AUD/wk` to `0.1 AUD/wk`.
- **Layer 3 (`npp_disputed_transfers_fy25_fy27.csv`, `account_auth_posture_fy25_fy27.csv`)**:
  - Disputes: `35,622` raw minus `457` exact duplicates = `35,165` unique `claim_id` (zero mismatches between `claim_date` and `quarter_id`). Posture: `72,720` raw minus `720` exact duplicates = `72,000` unique `posture_id` (`6,000` accounts x `12` quarters balanced panel).
  - Diagnostic F3: Reported ATO share is `83.66%` to `86.41%`; account-quarter `corr(x, y)` is `-0.3108, -0.3202, -0.0143, -0.0072` (exact values, though mislabeled `"account-level"` in Step 3); zero-SMS (`x = 0.0000`) vs high-SMS (`x > 0.5`) turnover-normalized reported-ATO claim rate is `25.94 vs 32.92 bps` (`payid_p2p`) and `27.56 vs 34.39 bps` (`qr_merchant`), mean ratio `0.7947` (exact match).
  - Additive-intensity Poisson MLE reproduces `lam_scam / beta_ato` (`31.25/10.18, 32.97/9.11, 6.50/56.53, 6.65/51.62 bps`), FY28 baselines (`1.01/11.63, 0.91/12.21, 5.24/2.26, 4.39/2.06 AUD M`), and predicted zero-SMS persistence ratio `0.7972` (exact match).
- **Combine & Archive Composite Error**:
  - Unrounded totals match to 2 decimals (`57.11, 59.67, 45.71, 22.44`). Note that `Final recommendation` and `Supplementary questions` list the 12 layer figures but omit the 4 totals and headrooms (stated only in `Combine`).
  - Composite diagnostic error reproduces cleanly (`0.334` -> `0.33` vs `20.95`, `19.03`, `19.87`, `34.58`).

### 3. Verification of Every Valid Route and Wrong-Approach Claim in the Blocks

- **Valid Routes 1 to 6 (all run in code; all 6 reach Rule B inside every band)**:
  1. Conditional-on-first-review MMPP MLE (L1): `KC 15.16, A 23.68, B 16.42, C 7.98` (exact match to author).
  2. 7-day rounded grid MMPP MLE (`A 23.44 to 23.51, B 16.28 to 16.29` depending on `dt` clamping, vs stated `23.39 / 16.28`, all inside band) and 2-year FY26-FY27 MMPP MLE (`A 23.45, B 16.48`, exact match).
  3. Quadratic cycle-progress TWFE (L2): `KC 14.23, A 13.60, B 19.62, C 8.82` (exact match).
  4. Audit-remainder benign TWFE (`B 19.66`, exact match), 2-year FY26-FY27 TWFE (`B 19.68`, exact match), post-first-audit-only TWFE (`B 19.55`, exact match).
  5. Turnover-weighted rate WLS (`KC 27.75, B 9.67`, exact match), 10-bin exposure-decile WLS (`KC 27.76, B 9.70`, within `0.03` of stated `27.77 / 9.67` due to tie-breaking at `x = 0`), 2-year FY26-FY27 Poisson MLE (`KC 28.10, B 9.96`, exact match).
  6. 64 Cartesian combinations: `64/64` adopt Rule B (Rule B range `45.50 to 46.12`, spread `0.624 AUD M`; max spread across all four rules `0.653 to 0.660 AUD M`, matching stated `0.649` closely).
- **Step-by-Step Shortcuts & Combine Independence Claims (all reproduced)**:
  - S1 Voronoi (`A 11.91, B 21.55` -> total `A 48.11, B 50.99`, Rule A); S1 CTMC (`A 11.06, B 23.83`); S1 raw (`A 10.70, B 28.69`); S1 LOCF with backward-fill (`qr 21.73%, ob 11.72%`).
  - S2 audit-OLS (`B 37.37, KC 22.64` -> total `B 63.40, KC 65.50, A 68.16`, Rule C); S2 raw audit event mean (`B 37.33, KC 22.58`); S2 audit-ratio (`B 39.05`).
  - S3 2-year recent intake baseline (`KC 10.79, B 20.30` -> total `KC 40.07, B 56.26`, Keep Current); S3 raw intake (`KC 10.67, B 20.22`).
  - Pair/all-three drops: `S1+S2 -> Rule C` (`B 68.68`), `S1+S3 -> Keep Current` (`42.15`), `S2+S3 -> Keep Current` (`48.46`), combined reflex (`KC 50.54, A 43.48, B 79.22 -> Rule A`), rigorous CTMC+ratio+intake (`A 47.25, B 83.17 -> Rule A`), face-value (`A 42.11, B 86.24 -> Rule A`), inv-gap (`A 48.29 -> Rule A`), pooled non-audit minus audit diff (`ev_peak + full_diff`: `B 67.72 -> Rule C`).
- **Unreproducible / Mislabeled Claims in Tempting Wrong Approach 2 (FIX_NOW)**:
  - `"unweighted x regression drops Keep Current to 42.79 AUD M"`: actually `42.7946` is the `x > 0` cutoff, not an unweighted regression on `x`.
  - `"strict cutoffs rev >= 4, tau <= 4, and x > 0 put Rule A at 39.41 AUD M"` and `"generous blanket over-corrections push Rule B to 76.82 AUD M"`: neither operationalization is stated and neither number reproduced (`tau <= 4` tests yielded `32.12 to 34.73`, or `44.50` with raw audit mean).

---

## Part B: Determinism (Gates C, D, and E)

### 1. Committed Answer and Deciding Steps

Committed recommendation: **Adopt Rule B** (`45.71 AUD M` projected FY2027/28 annual unmitigated illicit outflows, `+4.29 AUD M` below the `AUD 50.00 million` ceiling, lowest disruption among qualifying rules at rank 3 / `33,500` alerts vs Rule C at rank 4 / `46,200` alerts; Keep Current breaches at `57.11 AUD M` and Rule A breaches at `59.67 AUD M`). Three independent analytical steps separate Rule B from Keep Current, Rule A, and Rule C: (1) correcting state-dependent review arrival bias in pKYC wallet reviews, (2) correcting pre-remediation peak bias and cadence confounding in endpoint audits, and (3) correcting claimant intake mislabeling via authentication-exposure decomposition on disputed transfers.

### 2. Code-Verified Fork and Rival Table (24 Forks)

Every row below was executed in code against the shipped inputs. Total outflows combine each tested fork with the golden figures for the other two layers unless noted as combined.

| # | Layer / Scope | Fork / Rival Method | Source | Layer / Total Figures (AUD M) | Call | Band Breach? | Call Flips? | Pin / Status |
|---|---|---|---|---|---|---|---|---|
| 1 | L1 | Conditional-on-first-review MMPP MLE | Box Valid 1 | L1: KC 15.16, A 23.68, B 16.42, C 7.98; Tot B 45.86 | Rule B | No | No | Valid route (inside all bands) |
| 2 | L1 | Non-stationary initial-state 5-param MMPP MLE | Strongest rival (you) | L1: KC 15.02, A 23.48, B 16.26, C 7.90; Tot B 45.70 | Rule B | No | No | Valid route; LRT `2*dNLL in [0.46, 1.24]`, `p > 0.26` |
| 3 | L1 | Discrete-time 2-state weekly HMM (156 bins, forward MLE) | Strongest distinct family (you) | L1: KC 15.04, A 23.43, B 16.30, C 7.90; Tot B 45.74 | Rule B | No | No | Valid route (distinct model family, inside all bands) |
| 4 | L1 | 7-day rounded grid MMPP MLE & 2-yr FY26-FY27 MMPP MLE | Box Valid 2 / window | 7d: A 23.44-23.51, B 16.28-16.29; 2yr: A 23.45, B 16.48 | Rule B | No | No | Valid route (inside all bands) |
| 5 | L1 | Stratified MMPP by `kyc_tier` & `365.25` days/yr scaling | Choice point | Strat: KC 15.03, A 23.48, B 16.29; 365.25d: identical | Rule B | No | No | Valid route (inside all bands) |
| 6 | L1 | Severity: wallet-level mean vs review median (`verified_annual_illicit_aud`) | Choice point | Wallet mean: B 16.28; Median: KC 14.64, A 22.85, B 15.87, C 7.70 | Rule B | No | No | Wallet mean valid; median ruled out by Sec. 3.1 ("mean") yet still inside band |
| 7 | L1 | Non-parametric short-horizon hazard IPW (`h -> 0` extrap.) | Distinct family (you) | L1: KC 16.18, A 26.23, B 17.33, C 8.64; Tot B 46.76 | Rule B | Yes (L1) | No | Refuted by finite-sample bias/noise (~20 events in 5d bin on outbound_remit + fast `q10=4.08/yr` switching); still calls Rule B |
| 8 | L1 | 1-year FY27-only MMPP MLE (window drop) | Choice point | L1: KC 15.82, A 24.84, B 17.11, C 8.34; Tot B 46.55 | Rule B | Yes (L1) | No | Pinned by Sec. 1.2 & 3.1 ("FY2024/25 through FY2026/27"); mule rates flat across FY25-FY27; still calls Rule B |
| 9 | L1 | Include `1,814` `CLOSED_PRE_FY25` wallets in active cohort | Population fork | L1: KC 16.68, A 29.31, B 17.40, C 9.19; Tot B 46.83 | Rule B | Yes (L1) | No | Pinned by Sec. 3.1 ("accounts closed prior to 1 July 2024 fall outside the active panel"); still calls Rule B |
| 10 | L1 | Voronoi half-intervals / non-informative CTMC / raw review shares | Box Wrong 1 / notes | Vor: Tot A 48.11, B 50.99; CTMC: L1 A 11.06, B 23.83; Raw: A 10.70, B 28.69 | Rule A | Yes | Yes | Pinned by Sec. 2.3, 3.1, 4.1 + data check F1 (`0.5238` observed vs `0.0000` implied; standard practice against informative visiting bias) |
| 11 | L2 | Fully saturated `(L_e, tau)` TWFE (zero bin/functional-form assumption) | Strongest rival (you) | L2: KC 14.34, A 13.69, B 19.65, C 8.86; Tot B 45.68 | Rule B | No | No | Valid route (nonparametric benchmark, inside all bands) |
| 12 | L2 | Audit-remainder benign TWFE & direct endpoint subtraction (`U - B_aud`) | Box Valid 4 / you | Rem TWFE: KC 14.33, B 19.66; Direct EP: KC 14.30, B 19.67 | Rule B | No | No | Valid route (no cycle model at all, inside all bands) |
| 13 | L2 | Quadratic, cubic, multiplicative (`ep_peak`-scaled), controls TWFE | Box Valid 3 / you | Quad B 19.62; Cubic B 19.61; Mult B 19.69; Controls B 19.49 | Rule B | No | No | Valid routes (all inside bands) |
| 14 | L2 | 10-bin left-closed, `qcut`, 2-yr FY26-FY27, 1-yr FY27, post-first-audit, `52.14` wks | Box Valid 4 / choice pts | Left B 19.49; qcut 19.57; 2yr 19.68; 1yr 19.68; PF 19.55; 52.14wk 19.74 | Rule B | No | No | Valid routes (all inside bands; `52 weeks` also pinned by Sec. 3.2) |
| 15 | L2 | 10-bin TWFE using `tau / L_e` instead of `(tau - 1)/(L_e - 1)` | Choice point | L2: KC 13.76, A 13.15, B 19.01, C 8.54; Tot B 45.04 | Rule B | Yes (L2) | No | Refuted by data diagnostics: mixes `tau=1` reset of `L_e=5` (`0.20`) with rebounded `tau=4..5` of `L_e=22`, worsens RMSE by `+4 AUD/wk` and overshoots F2 (`-2810.5` vs `-2663.5`); still calls Rule B |
| 16 | L2 | Audit-trained OLS / raw audit peak means / audit-ratio / pooled diff | Box Wrong 1-2 / notes | OLS: Tot B 63.40 (Rule C); Raw: L2 B 37.33; Ratio: L2 B 39.05; Pooled: Tot B 67.72 | Rule C | Yes | Yes | Pinned by Sec. 2.3, 3.2, 4.1 + data check F2 (`-2663.5 AUD/wk` post-audit drop vs `0.0` implied; flat volume/billing disputes) |
| 17 | L3 | Rate WLS (`w = V`), 10-bin decile WLS, `w = V^2`, unweighted rate OLS | Box Valid 5 / choice pts | WLS B 9.67; Dec 9.70; `V^2` 9.82; Unw rate 9.75 | Rule B | No | No | Valid routes (all inside bands) |
| 18 | L3 | Non-parametric exact `x = 0` anchor & separate `y_ato` Poisson + `y_app` | Strongest rival (you) | Zero-SMS: KC 27.92, A 22.63, B 9.71, C 5.68; Sep ATO: KC 27.77, B 9.82 | Rule B | No | No | Valid routes (zero linearity assumption, inside all bands) |
| 19 | L3 | Quadratic in `x` WLS, controls WLS (auth latency/MFA/devices/qtr FE), 2-yr Poisson | Box Valid 5 / choice pts | Quad B 9.86; Controls B 9.73; 2yr B 9.96 | Rule B | No | No | Valid routes (all inside bands) |
| 20 | L3 | **Within-account FE WLS & Account+Quarter TWFE WLS** | **Strongest panel rival (you)** | **L3: KC 27.38-27.40, A 22.23, B 10.14-10.15, C 5.70; Tot B 46.10** | **Rule B** | **Yes (L3 Rule B by +0.09-0.10)** | **No** | **Graded-figure-only band issue: standard panel FE keeps Rule B (`46.10 < 50.00`) and lands `0.09-0.10 AUD M` above narrow +/-3% band `10.05` (data shows zero ICC `rho approx 0`, Hausman `p = 0.38`). FIX_NOW: widen L3 Rule B band to `9.46 to 10.20 AUD M` (or state ICC/Hausman pin).** |
| 21 | L3 | Log-link Poisson GLM `E[y] = V * exp(b0 + b1 * x)` | Distinct model family | L3: KC 29.30, A 23.71, B 11.23, C 5.72; Tot B 47.19 | Rule B | Yes (L3) | No | Strongly refuted by data: additive hazard fits by `dNLL > 600,000` better on cross-border rails; log-link predicts `9.80 / 9.35 bps` at `x = 0` vs observed `6.34 / 6.89 bps`; still calls Rule B |
| 22 | L3 | Claim-count Poisson MLE x pooled rail mean claim size | Choice point | L3: KC 27.05, A 21.97, B 10.54, C 5.71; Tot B 46.50 | Rule B | Yes (L3 B) | No | Refuted by data: retail mean claim size at `x = 0` (`3,251 / 3,242 AUD`) is 12% higher than at `x > 0.5` (`2,897 / 2,911 AUD`); still calls Rule B |
| 23 | L3 | Raw intake tags / 2-yr recent intake tags / `x > 0` cutoff | Box Wrong 1-2 / notes | Raw: L3 KC 10.67, B 20.22; 2yr: Tot KC 40.07, B 56.26; `x>0`: Tot KC 42.79 | Keep Current | Yes | Yes | Pinned by Sec. 2.3, 3.3, 4.1 + data check F3 (`0.7947` zero-SMS reported-ATO persistence vs `0.0000` implied) |
| 24 | Combine | Rounding before sum vs unrounded sum; distractors (fee rebates `2.81` / gross fees `24.59` / sweeps `187.84`, office occupancy) | Choice point / exclusions | Rounded layer sum: KC 57.10, A 59.67, B 45.70, C 22.44 | Rule B | No | No | Unrounded sum pinned by Sec. 2.1; distractors explicitly excluded by Sec. 1.3 |

### 3. Convention Check (Part B Step 5)

- **Closed panel exclusion of `CLOSED_PRE_FY25` wallets**: **stated** (Minute `CP-RC-FY28-04` Section 3.1: `"accounts closed prior to 1 July 2024 fall outside the active panel"`).
- **Deduplication by unique record identifier & mixed AU/ISO dates**: **stated** (Section 1.4: `"each operational record is counted once per unique record identifier"`; zero conflicting payloads).
- **Additive total from unrounded layers, strictly `< AUD 50.00 million`, disruption order 1 to 4**: **stated** (Sections 2.1 and 2.2; JSON `safeguarding_ceiling_aud_m: 50.0`, `disruption_rank`).
- **52 weeks/year and equal-weighted endpoints on Layer 2**: **stated** (Section 3.2: `"52 weeks per financial year, equal-weighted across all active commercial endpoints on that rail"`).
- **Exclusion of corporate occupancy and wholesale scheme fee rebates/sweeps**: **stated** (Section 1.3).
- **Empirical estimation validated by archive diagnostics (state-dependent arrival, post-audit drop, zero-SMS persistence)**: **stated** (Sections 2.3 and 4.1) and **forced** by observable archive identities F1 (`0.5238`), F2 (`-2663.5 AUD/wk`), and F3 (`0.7947`).
- **Pooled vs within-account FE on Layer 3**: no prompt or minute sentence forbids within-account FE; the data show zero within-account residual intraclass correlation (`rho in [-0.0018, -0.00001]`, Hausman `p = 0.38`), and both pooled and within-account FE produce the identical **Rule B** decision (`45.71` vs `46.10 AUD M`). Widening the Layer 3 Rule B band from `9.46 to 10.05` to `9.46 to 10.20 AUD M` closes this single graded-figure gap.

### 4. Prompt-Instruction Replay and Population as Named (Part B Step 6 and Rule 4)

1. `"Which FY2027/28 NPP monitoring rule keeps CoralPay's projected annual illicit outflows below AUD 50 million with the lowest customer friction?"` -> Literal solver evaluates `Keep Current`, `Rule A`, `Rule B`, `Rule C` (and emergency throttle) against strictly `< 50.00 AUD M` in ascending disruption rank (1 to 4 per Minute Sections 2.1-2.2 and JSON). Author follows literally -> **Rule B**.
2. `"Estimate each option's FY2027/28 outflow breakdown from the closed records through June 2027 in a CSV table."` -> Literal solver uses the closed FY2024/25-FY2026/27 records through 30 June 2027 per Minute Sections 1.2-1.4 and 3.1-3.3 to estimate all 3 layers plus total and headroom for all 4 options. Author follows literally.
3. `"Prepare a concise slide deck opening on your recommended rule and explaining why it clears the safeguarding limit ahead of the alternatives."` -> Author specifies a 7-slide deck opening on Rule B. Matches literally.
4. **Population literally named**: `"CoralPay's projected annual illicit outflows"` from `"closed records through June 2027"` matches CP-RC-FY28-04's exact active perimeter. Even under an unfiltered wallet registry including `1,814` pre-FY25 closed accounts, the call remains **Rule B** (`46.83 < 50.00 AUD M`).

### 5. Margin and Robustness (Part B Step 7)

- **Deciding figure vs threshold**: Rule B `45.71 AUD M` vs `AUD 50.00 million` ceiling (`+4.29 AUD M` clearance); Keep Current `57.11 AUD M` (`+7.11` over); Rule A `59.67 AUD M` (`+9.67` over); Rule C `22.44 AUD M` (higher disruption, rank 4 vs rank 3).
- **Range across defensible variants**:
  - Author's 64 Cartesian combinations: Rule B spans `[45.50, 46.12]`, spread `0.624 AUD M` (clearance `4.29` is `6.9x` spread; max spread across any rule `0.660 AUD M`).
  - Expanded defensible battery (adding weekly HMM, free-init MMPP, saturated `(L_e, tau)` TWFE, direct benign subtraction, multiplicative TWFE, zero-SMS anchor, controls WLS, and within-account / account+quarter TWFE): Rule B spans `[45.32, 46.46]`, spread `1.14 AUD M` (clearance `> 3.7x` spread; zero variants approach `50.00`).
  - `+/-20%` single-layer forcing perturbations: `6/6` adopt Rule B (`41.78 to 49.65 AUD M`, exact match to author).

### 6. Reproducibility Across Seeds (Part B Step 9)

- Author states fixed seed `BOOTSTRAP_SEED = 380301` (`B = 100` cluster-bootstrap replicates over active endpoints and clearing accounts sorted by ID per rail).
- Rerun at **3 seeds** (`380301`, `12345`, `99999`, `B = 100` each):
  - `seed = 380301`: `100/100` call **Rule B** (`B` range `[45.07, 46.43]`, L2+L3 `SE`: `B = 0.284 to 0.301`, `KC = 0.502 to 0.546`, `A = 0.405 to 0.438`, consistent with author `0.296, 0.528, 0.423`).
  - `seed = 12345`: `100/100` call **Rule B** (`B` range `[44.95, 46.32]`, `SE B = 0.265`).
  - `seed = 99999`: `100/100` call **Rule B** (`B` range `[45.22, 46.39]`, `SE B = 0.236`).
- Independent Layer 1 wallet-cluster bootstrap (`B = 40`): L1 `SE B = 0.475 AUD M`, giving combined all-3-layer `SE B = 0.559 AUD M` (Rule B remains `7.7` combined SEs below `50.00 AUD M`). Decision is 100% seed-invariant.

### 7. Data Anomalies and Giveaways (Part B Steps 10 and 11)

- **Data anomalies**: All duplicates (`1,306` pKYC reviews, `156` endpoint audits, `1,098` weekly ledgers, `457` disputed transfers, `720` posture rows) are exact row copies (`0` conflicting IDs) resolved by Minute Section 1.4. All mixed `DD/MM/YYYY` and `YYYY-MM-DD` timestamps parse cleanly with zero `NaT` and zero mismatches against `week_idx` or `quarter_id`. Zero orphan join keys; zero `verified_compromised_scam_aud > total_unauth_claims_aud`.
- **Giveaways**: None across all 12 files (text, tables, formulas, and metadata checked).

---

## Fix

- **Where**: `solution` (`submission.md` answer blocks only). `prompt`: none. `input_files`: none.
- **Exact changes in `submission.md`**:
  1. **Layer 3 Rule B admissible band (Supplementary Questions item 3c and Step 3 result)**: widen from `9.46 to 10.05 AUD M` to `9.46 to 10.20 AUD M` (and add within-account / account+quarter TWFE WLS at `KC 27.38 to 27.40, B 10.14 to 10.15 AUD M`, Total Rule B `46.10 AUD M`, to Valid Route 5), or explicitly cite the zero within-account residual intraclass correlation (`rho in [-0.0018, -0.00001]`) and Hausman test (`chi2_4 = 4.21, p = 0.38`) showing pooled estimation dominates. Widening the band to `9.46 to 10.20 AUD M` is the cleanest fix and remains well clear of wrong intake-tag figures (`20.22 to 20.30 AUD M`).
  2. **Alternatives box Tempting Wrong Approach 2**: replace the three unreproducible/mislabeled sub-claims (`"unweighted x regression drops Keep Current to 42.79 AUD M"`, `"strict cutoffs rev >= 4, tau <= 4, and x > 0 put Rule A at 39.41 AUD M"`, `"generous blanket over-corrections push Rule B to 76.82 AUD M"`) with exact reproducible claims, e.g., `"strict x > 0 cutoff drops Keep Current to 42.79 AUD M calling Keep Current; positive-loss-only unweighted rate OLS drops Keep Current to 43.09 AUD M calling Keep Current; strict cutoffs rev >= 4 + 4-week post-audit zero cutoff (1 <= tau <= 4) + x > 0 put Rule A at 34.62 AUD M calling Rule A"`.
  3. **Step 3 wording fixes**:
     - Change `"raw account-level correlation corr(x, y)"` to `"raw account-quarter-level correlation corr(x, y)"` for `(-0.3108, -0.3202, -0.0143, -0.0072)` (or report the account-level values `-0.7090, -0.7226, -0.3766, -0.3481`).
     - Change `"trend-adjusted intake tags"` (`10.79 / 20.30 AUD M`) to `"2-year FY2025/26 to FY2026/27 recent intake-tag average scaled by FY2027/28 growth"` (matching `10.791 / 20.301 AUD M` exactly).
  4. **Final Recommendation & Supplementary Questions completeness**: include the four headline unrounded total outflows (`Keep Current 57.11, Rule A 59.67, Rule B 45.71, Rule C 22.44 AUD M`) and headrooms (`-7.11, -9.67, +4.29, +27.56 AUD M`) directly in `Final recommendation` and `Supplementary questions`, not only in `Combine`.
  5. **Minor Step-by-Step / Valid Route exactness polish**:
     - Step 2: state right-closed 10 equal-width bins (`right=True, include_lowest=True` on `[0, 1]`) for `(tau - 1)/(L_e - 1)` and clarify `"volume- and billing-dispute-adjusted"` for `-106.1 / +12.5 AUD/wk`.
     - Valid Route 2: state the exact 7-day rounding rule or report `Rule A 23.44 / Rule B 16.28 AUD M` (nearest 7-day grid with `1/365` minimum gap).
     - Combine: note explicitly that `SE = 0.296 AUD M` reflects Layer 2 endpoint + Layer 3 account cluster resampling holding Layer 1 at its MLE (adding Layer 1 wallet resampling yields combined `SE = 0.559 AUD M`, `7.7 SE` below `50.00`).
