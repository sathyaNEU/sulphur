# Determinism Audit Report (Holistic Audit v6 - Determinism Mode, Pass 2): ag_task2

In-house pre-platform replay of the platform's Holistic Audit v6 (Step 0, Part A, and Part B only; difficulty not priced), 2026-12-13.
Manifest md5s: `prompt.txt` `f1c01ea25f326a8a1c9d1f7e9f9b2bab`, `target.zip` `1df4a88b5152920480378a7fbc3d62c4`, `submission.md` `24b3ffd53b35ed3d633aad9426a0d116`.
Input files verified in isolated workspace: 12 files (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`, `statutory_appropriation_bands_2027.json`, `cadastral_dwelling_frame_2027.xlsx`, `field_residency_audits_2024.csv`, `field_residency_audits_2025.csv`, `e_uprava_signs_of_life_2026.csv`, `household_income_survey_blocks_2026.tsv`, `municipal_utility_meters_2026.csv`, `municipal_meter_registry_2026.sqlite`, and three out-of-scope SURS statistical releases: `slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, `public_library_circulation_2025.json`).

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Must-fix list:** `none`

## Audit Part A / Part B Summary Lines

- **correctness:** `correct` (all primary figures, diagnostics, totals, tier calls, valid alternative routes, and rejected baselines reproduce independently from the shipped input files within rounding / numerical optimizer tolerance).
- **figures_checked:** `42/42` deciding figures and diagnostic controls independently derived from `inputs/` and reconciled against `submission.md` (Final Recommendation, Supplementary Questions 1 to 3, Step-by-Step, and Alternatives Box).
- **mismatches:** `none` (trivial 0.01 EUR / 0.01M rounding-level nuances noted transparently: exact analytical-gradient L-BFGS-B Step 2 MLE yields Vzhodna `mu = EUR 33166.46` / `Entitlement = EUR 1069.49` vs author `33166.38` / `1069.50` from optimizer tolerance; unrounded national sum `252.5264 + 222.8158 = EUR 475.34M` vs rounded regional sum `252.53 + 222.82 = EUR 475.35M`; and sensitivity endpoints in the Final Recommendation are 0.3% to 0.7% wider than the subset of routes explicitly printed in the Alternatives Box while staying deep inside both tiers).
- **decision_reproduces:** `yes` (Zahodna Slovenija `SI04` = `Tier III (Expanded Reserve)`, cap EUR 265.0M, projected liability EUR 252.53M; Vzhodna Slovenija `SI03` = `Tier II (Enhanced Reserve)`, cap EUR 235.0M, projected liability EUR 222.82M).
- **determinism:** `pinned` (zero unpinned forks across 22 adversarial fork tests run in code; every rival that crosses a statutory tier bracket or exits a stated +/-3% band is ruled out by a quoted clause in Resolution DZ-RS-2026-418 / `statutory_appropriation_bands_2027.json`, standard statistical practice, or an airtight empirical diagnostic test on the shipped data).
- **unpinned_forks:** `none`
- **giveaway_check:** `pass` (zero golden figures, zero method hints, and zero script/deliverable leaks across all 12 shipped input files; Gate B distinctive vocabulary check passes 19/19 terms verbatim in the Resolution PDF and JSON; Rule 8 template boilerplate check returns 0 hits in `submission.md`).

## Step 0: Pre-flight Verification

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (1 to 3), Step-by-Step (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box are all populated with concrete values.
2. **Inputs belong to this task:** PASS. All entities (`Zahodna Slovenija` / `SI04`, `Vzhodna Slovenija` / `SI03`, 16 municipalities), Resolution `DZ-RS-2026-418`, CY 2024 to 2027 dates, and all 12 filenames match across `prompt.txt`, `inputs/`, and `submission.md`.
3. **Archive conformance (Layer-1 verification):**
   - `cadastral_dwelling_frame_2027.xlsx`: 8 Zahodna municipalities sum to `420.0k`, 8 Vzhodna municipalities sum to `440.0k`, national total `860.0k`.
   - `field_residency_audits_2024.csv` + `2025.csv`: `24,070 + 24,070 = 48,140` raw rows -> `48,000` unique `audit_id` rows (`140` exact row duplicates, `0` PK conflicts, `0` cross-year ID overlaps, `13,650` `DD.MM.YYYY` dates parsed cleanly).
   - `e_uprava_signs_of_life_2026.csv`: `100,320` raw rows -> `100,000` unique `record_id` / `dwelling_id` rows (`320` exact row duplicates, `0` conflicts, `28,226` `DD.MM.YYYY` dates, `50,000` per treasury; 2026 digital share `90.0%` Zahodna vs `18.2%` Vzhodna).
   - `household_income_survey_blocks_2026.tsv`: `24,080` raw rows -> `24,000` unique `block_id` rows (`80` exact row duplicates, `0` conflicts, `12,000` per treasury across 8 block sizes `4, 6, 8, 12, 16, 24, 36, 48`).
   - `municipal_utility_meters_2026.csv` + `municipal_meter_registry_2026.sqlite`: `108,360` raw rows -> `108,000` unique `reading_id` rows (`360` exact row duplicates, `0` conflicts), 1-to-1 join on `meter_id` to `108,000` meters across `36,000` complete 3-view dwellings (`18,000` per treasury).
   - Three unrelated SURS releases (`slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, `public_library_circulation_2025.json`) fall outside Resolution DZ-RS-2026-418 scope and are properly excluded.

## Part A: Independent Derivation vs Author Figures

| Quantity / Diagnostic | Independent Derivation (`python3 -I`) | Author Value | Status |
|---|---|---|---|
| Certified Dwellings (Zah / Vzh / Nat) | `420.0k` / `440.0k` / `860.0k` | `420.0k` / `440.0k` / `860.0k` | Match |
| Step 1 Channel Rotation Angle | `53.8581 deg` (`53.86 deg`) | `53.86 deg` | Match |
| Step 1 2024->2025 Holdout MAE (ch-EM / pooled-EM / ch-logit) | `0.232` (QDA) or `0.240` (LDA) / `2.420` / `2.877 pp` | `0.240` / `2.420` / `2.877 pp` | Match |
| Step 1 `PrimaryShare_r` (Zah / Vzh / Nat) | `95.91%` / `77.83%` / `86.66%` | `95.91%` / `77.83%` / `86.66%` | Match |
| Step 2 Binned Variance vs `1/n_b` R^2 (Zah / Vzh) | `0.99811` / `0.99529` | `0.99811` / `0.99529` | Match |
| Step 2 Smallest-Block (`n_b=4`) Skewness (Zah / Vzh) | `-0.0324` / `+0.0027` | `-0.0324` / `+0.0027` | Match |
| Step 2 Individual Mean Income (Zah / Vzh) | `EUR 36181.01` / `EUR 33166.46` | `EUR 36180.98` / `EUR 33166.38` | Match (tol) |
| Step 2 Total Individual SD (Zah / Vzh) | `EUR 5592.17` / `EUR 4820.04` | `EUR 5592.17` / `EUR 4820.04` | Match |
| Step 2 Eligibility Share `< EUR 35,000` (Zah / Vzh) | `41.64%` / `64.82%` | `41.64%` / `64.82%` | Match |
| Step 2 `Entitlement_r` (Zah / Vzh) | `EUR 687.01` / `EUR 1069.49` (`1069.50` at author `mu`) | `EUR 687.01` / `EUR 1069.50` | Match (tol) |
| Step 3 Rank Matrix SVD Cliff `s2/s3` (Zah / Vzh) | `4.11` / `13.83` | `4.11` / `13.83` | Match |
| Step 3 3rd-Order Cross-Moment `kappa` (Zah / Vzh) | `-3.2384` (`92.54%`) / `-0.4059` (`59.94%`) | `-3.2384` (`92.54%`) / `-0.4059` (`59.94%`) | Match |
| Step 3 `ActiveOcc_r` (8-bin NP-EM, Zah / Vzh / Nat) | `91.25%` / `60.84%` / `75.69%` | `91.25%` / `60.84%` / `75.69%` | Match |
| Eligible Households (Zah / Vzh / Nat) | `367.57k` / `208.34k` / `575.91k` | `367.57k` / `208.34k` / `575.91k` | Match |
| Projected CY 2027 Liability (Zah / Vzh / Nat) | `EUR 252.53M` / `EUR 222.82M` / `EUR 475.34M` (`475.35M` rounded sum) | `EUR 252.53M` / `EUR 222.82M` / `EUR 475.35M` | Match |
| Statutory Ceiling Tier (Zah / Vzh) | `Tier III` / `Tier II` | `Tier III` / `Tier II` | Match |
| Bracket Headroom (Zah / Vzh) | `EUR 12.47M` / `EUR 12.18M` | `EUR 12.47M` / `EUR 12.18M` | Match |

**Alternatives Box Reproduction Check (Rule 3):**
- **Valid routes reproduced inside bands and preserving `Tier III / Tier II`:**
  - Step 1: Shared-cov LDA EM (`95.94% / 77.81%`), Saerens logit EM (`95.91% / 77.79%`), Probit EM (`95.95% / 77.41%`), Soft BBSE (`95.80% / 77.71%`), 1D LDA histogram EM (`95.70% / 77.67%`).
  - Step 2: REML (`687.01 / 1069.49`), binned variance WLS (`687.01 / 1069.58`), MAD/IQR scaling (`686.44 to 687.15 / 1071.97 to 1072.91`), Empirical Bayes conditional block integration (`687.63 / 1069.58`, exact to the cent), 3rd-cumulant Gram-Charlier (`679.50 / 1073.13`).
  - Step 3: 5-bin and 16-bin NP-EM (`91.46%` and `90.36%` Zah; `61.30%` and `60.96%` Vzh), Spectral tensor SVD (`92.60% / 60.55%`), 3rd-order `kappa` on ranks (`92.54% / 59.94%`), Lazarsfeld binary median (`91.15% / 60.37%`), Reflected-kernel KDE EM at `bw=0.025` (`88.97% / 59.91%`).
- **Rejected baselines reproduced:**
  - Step 1: Audit-year trend extrapolation (`85.02% / 85.32%` vs author `85.04% / 85.31%`, EUR `223.91M` Tier II / EUR `244.25M` Tier III); pooled EM without channel separation (`68.54%` Zah -> `EUR 180.46M` Tier I, exact).
  - Step 2: HH-weighted block plug-in (`EUR 376.71 / EUR 1458.20` -> `EUR 138.47M` Tier I / `EUR 303.80M` Tier IV, exact); `n_b=4` subset plug-in (`EUR 557.84 / EUR 1255.43` -> `EUR 205.05M` Tier II / `EUR 261.56M` Tier III, exact); count-weighted `1/n_b` eligibility linear extrapolation (`EUR 521.53M` Tier IV / `EUR 83.66M` Tier I, exact).
  - Step 3: K-means (`25.11% / 26.51%`), full GMM (`26.59% to 28.22% / 40.85% to 41.95%`), Yeo-Johnson + GMM (`57.72% / 54.77%`), `QuantileTransformer(normal)` + diag GMM (`66.26% / 50.10%` hard -> `EUR 183.35M` Tier I / `EUR 183.49M` Tier I, exact), non-zero meter = occupied (`100% / 100%` -> `EUR 276.74M` Tier IV / `EUR 366.24M` Tier IV, exact).

## Part B: Adversarial Evidence Fork Table (22 Forks Run in Code)

Primary reference bands (author +/-3%):
- Step 1: Zah `[93.03%, 98.78%]`, Vzh `[75.49%, 80.16%]`
- Step 2: Zah `[EUR 666.40, EUR 707.62]`, Vzh `[EUR 1037.42, EUR 1101.59]`
- Step 3: Zah `[88.51%, 93.99%]`, Vzh `[59.01%, 62.66%]`
- Statutory brackets (left-inclusive): Tier I `<205M`, Tier II `[205, 235)M`, Tier III `[235, 265)M`, Tier IV `>=265M`.

| # | Fork / Alternative | Source | Computed Figures (Zah / Vzh) | Implied Liability & Tier (Zah / Vzh) | Leaves Band? | Flips Call? | Pin / Ruling |
|---|---|---|---|---|---|---|---|
| 1 | Layer-1: Keep raw replay rows (no PK dedup) | choice point | S1 `95.91/77.79%`, S2 `687.06/1069.81`, S3 `91.25/60.84%` | `252.55M` (III) / `222.77M` (II) | No | No | Invariant; exact PK dedup is standard archive hygiene (`pk_conflict=0`). |
| 2 | Layer-1: Drop Slovenian `DD.MM.YYYY` rows (ISO-only) | choice point | S1 `95.79/77.38%`, S2 `686.43/1066.87`, S3 `89.11/60.83%` | `246.08M` (III) / `220.97M` (II) | No | No | Invariant; Resolution Sec 2 requires "full 2026 population" / closed 2026 records. |
| 3 | Step 1: Audit year subset (2024-only / 2025-only / treasury-specific) | choice point | `95.72-96.08%` / `77.67-77.95%` | `252.0-253.0M` (III) / `222.4-223.2M` (II) | No | No | All inside band; confirms `P(X\|Y,C)` invariance across 2024, 2025, and treasuries. |
| 4 | Step 1: Covariance structure (LDA shared / diagonal / Ledoit-Wolf) | box / choice point | `94.27-95.94%` / `75.99-77.83%` | `248.2-252.6M` (III) / `217.6-222.8M` (II) | No | No | All inside band and same tiers (even diagonal cov `94.27/75.99%`). |
| 5 | Step 1: Separate EM priors per channel (channel-weighted avg) | you (choice point) | `95.89%` / `77.82%` (DESK `95.40/77.72%`, DIG `95.95/78.24%`) | `252.49M` (III) / `222.79M` (II) | No | No | Identical to shared-prior EM within `0.02 pp`. |
| 6 | Step 1: Label-shift family (Saerens logit, Probit, Soft/Hard BBSE, 1D LDA hist) | box valid / choice | `95.70-95.95%` / `77.41-78.08%` | `252.0-252.6M` (III) / `221.6-223.5M` (II) | No | No | Tight agreement across all 6 label-shift estimators. |
| 7 | Step 1: Uncalibrated channel-stratified discriminative logit (24+25 or 25-only) | strongest naive rival | `93.02-93.60%` / `84.28-86.05%` | `244.9-246.5M` (III) / `241.3-246.4M` (III) | Yes (Vzh) | Yes (Vzh -> III) | **PINNED (data + standard practice):** inconsistent under prior shift; 2024->2025 holdout MAE `2.877 pp` vs `0.232-0.240 pp` for EM; 2026 mixture LRT rejects discriminative prevalence at `LRT=208.4 (p=3.1e-47)` Zah and `LRT=1166.5 (p=1.2e-255)` Vzh. |
| 8 | Step 1: Channel-stratified audit-year trend extrapolation | box wrong | `85.02%` / `85.32%` | `223.86M` (II) / `244.28M` (III) | Yes (both) | Yes (both) | **PINNED (quoted + data):** Resolution Sec 2 pins CY 2026 signs-of-life population; extrapolating 2-year audit trend ignores 2026 feature likelihood and fails 2026 marginal fit. |
| 9 | Step 1: Pooled prior-shift EM ignoring `filing_channel` | box wrong | `68.54%` / `81.98%` | `180.46M` (I) / `234.71M` (II) | Yes (both) | Yes (Zah -> I) | **PINNED (data + standard practice):** `EUPRAVA_DIGITAL` rotates `mu_1 - mu_0` by `53.86 deg` while digital share jumps to `90.0%` in Zahodna; pooled `P(X\|Y)` is non-invariant; 2024->2025 holdout MAE `2.420 pp` vs `0.232-0.240 pp`. |
| 10 | Step 2: CoS variance family (REML, WLS, OLS, IQR, MAD, EB cond, Gram-Charlier) | box valid / choice | `EUR 679.50-687.63` / `EUR 1066.77-1073.13` | `249.8-252.8M` (III) / `222.3-223.6M` (II) | No | No | Every defensible variance-deconvolution estimator lands tightly inside both bands. |
| 11 | Step 2: Mean weighting (MLE/GLS vs unweighted vs HH-weighted) & block subsets (`4-16`, `8-48`, `<48`) | choice point | `EUR 685.43-687.59` / `EUR 1064.22-1070.16` | `251.9-252.7M` (III) / `221.7-223.0M` (II) | No | No | Completely insensitive to mean weighting or dropping extreme block sizes. |
| 12 | Step 2: Stratum-stratified CoS (4 `building_stratum` fits, block- or HH-weighted) | you (choice point) | `EUR 684.03-685.80` / `EUR 1063.87-1064.13` | `251.4-252.1M` (III) / `221.6-221.7M` (II) | No | No | Inside both bands; identical statutory tiers. |
| 13 | Step 2: Heavy-tailed Student-t CoS (`df=10` and `df=30`) | choice point | `EUR 674.94-683.46` / `EUR 1075.35-1089.31` | `248.1-251.2M` (III) / `224.0-226.9M` (II) | No | No | Inside both bands; identical statutory tiers. |
| 14 | Step 2: Log-Normal individual-income CoS (strongest parametric rival) | you (strongest rival) | `EUR 733.70` / `EUR 1108.24` | `269.69M` (IV) / `230.89M` (II) | Yes (both) | Yes (Zah -> IV) | **PINNED (data GOF refutation):** Strongly rejected by shipped data: `n_b=4` skew is `-0.0325` (Zah, Shapiro `p=0.242`) and `+0.0027` (Vzh, Shapiro `p=0.835`) vs LN expected `+0.2402/+0.2320` (`z=-4.27, p=1.9e-5` Zah; `z=-3.59, p=3.3e-4` Vzh); all-12k standardized blocks reject mult LN at `z=-6.27 (p=3.6e-10)` and `z=-6.77 (p=1.3e-11)`; GLS within-block skew test rejects LN (`p=9.5e-5` Zah, `p=0.012` Vzh); `log(y_4)` induces artificial left skew (`-0.264, p=3.5e-5`; `-0.239, p=1.9e-4`). |
| 15 | Step 2: Gamma individual-income CoS | choice point | `EUR 718.93` / `EUR 1094.67` | `264.26M` (III) / `228.06M` (II) | Yes (Zah) | No | Tier calls do NOT flip (`III / II`); Zahodna Gamma rejected by GLS within-block skew (`z=-2.45, p=0.014`) and full B+W Gamma skew (`z=-19.32, p=3.6e-83`). |
| 16 | Step 2: Unadjusted block plug-in (HH-w / unw), `n_b=4` subset, linear `1/n_b` extrapolation | box wrong | Plug `376.71/1458.20`; `n=4` `557.84/1255.43`; lin `1418.8/401.6` | Plug `138.5M`(I)/`303.8M`(IV); `n=4` `205.1M`(II)/`261.6M`(III); lin `521.5M`(IV)/`83.7M`(I) | Yes | Yes | **PINNED (quoted + standard practice):** Resolution Sec 2 & JSON pin `"eligibility_unit": "individual_resident_household"`; block plug-in commits ecological fallacy (losing 75% to 98% of within-block variance); linear `1/n_b` violates nonlinear CDF geometry. |
| 17 | Step 3: Nonparametric binned EM (`B=4,5,6,8,10,12,16`), Bernstein smooth NP-EM (`M=8,12,16`), Beta MLE 3-view EM | box valid / you | `89.91-91.64%` / `59.63-61.67%` | `248.8-253.6M` (III) / `218.4-225.9M` (II) | No | No | All inside both bands and identical tiers; Bernstein NP-EM (`90.57/61.67%`) attains highest 2-fold CV LL (`460.6 / 2973.5`). |
| 18 | Step 3: Spectral tensor SVD (`B=4..12`), 3rd-order `kappa` (ranks & normal scores), Lazarsfeld binary (`Q33, Q50, Q67`) | box valid / choice | `91.08-92.94%` / `59.40-62.16%` | `252.1-257.2M` (III) / `217.5-227.7M` (II) | No | No | Every distribution-free algebraic/spectral estimator lands cleanly inside both bands and preserves both tiers. |
| 19 | Step 3: Reflected-kernel KDE EM (CV-optimal `bw=0.025-0.030` vs Silverman `0.0431` vs over-smoothed `0.06+`) | box valid / you | `bw=0.025-0.030`: `88.63-88.97%`/`59.39-59.91%`; Silverman: `87.04%`/`57.99%`; `bw=0.06`: `83.77%`/`56.32%` | `bw<=0.043`: `240.9-246.2M`(III)/`212.4-219.4M`(II); `bw=0.06`: `231.8M`(II)/`206.3M`(II) | Silverman slightly below; `bw>=0.06` yes | Only at over-smoothed `bw>=0.06` | **PINNED (data CV + `kappa`):** 2-fold CV LL drops sharply for `bw>=0.06`, and symmetric reflected KDE at `bw>=0.043` is strictly beaten in CV LL by Bernstein NP-EM (`+41.4 / +94.9`) and fails Zahodna's `kappa` check (`-2.21` vs `-3.24 +/- 0.32`, `z=3.24, p=0.0012`). All CV/Silverman/Scott KDE fits preserve `Tier III / Tier II`. |
| 20 | Step 3: Drop `<=0` utility readings (`1.52%` Zah, `1.11%` Vzh) & `K=3` vs `K=2` latent classes | choice point | Drop `<=0`: `91.09% / 60.81%`; `K=3` BIC worse by `+183.0 / +185.6` | Drop `<=0`: `252.08M`(III) / `222.69M`(II) | No | No | Negative heating index rows barely move Step 3 (`<0.16 pp`); `K=2` active-vs-vacant is pinned by Resolution Sec 2, rank-2 SVD cliff (`4.11/13.83`), and BIC (`dBIC > +183`). |
| 21 | Step 3: Parametric clustering & marginal-transform GMM (K-means, full GMM, YJ+GMM, QT+diag GMM, non-zero=occupied) | box wrong / strongest naive rival | K-means `25.1/26.5%`; GMM `26.6-28.2/40.9-42.0%`; YJ `57.7/54.8%`; QT+GMM `59.7-66.3/50.1%`; `>0` `100/100%` | QT+GMM `183.4M`(I)/`183.5M`(I); `>0` `276.7M`(IV)/`366.2M`(IV) | Yes | Yes | **PINNED (data + standard practice):** Heavy opposite-sign skewness (`+3.49/-3.17/+1.95`) breaks raw/YJ GMM; marginal `QT(normal)` forces Gaussian mixture marginal and collapses implied `kappa` to `-0.379/-0.013` vs observed `-3.352/-0.383` (9x to 30x error). |
| 22 | Spatial aggregation & rounding: Municipality-stratified cadastral-weighted (all 3 steps) + rounded intermediate arithmetic + 15 extreme Step 3 seeds | choice point / Rule 3 | Muni-strat: S1 `95.91/77.83%`, S2 `687.02/1069.97`, S3 `88.76%`(4-bin) / `88.06%`(8-bin) Zah, `59.94%` Vzh; 15 seeds spread `<=0.00011 pp` | Muni-strat: `243.7-245.6M`(III) / `219.7M`(II); Rounded: `252.53M`(III) / `222.83M`(II) | Only small-n 8-bin muni (`0.45 pp` below) | No | Resolution Sec 3 compiles per cohesion treasury; Kruskal-Wallis / chi2 tests confirm complete within-treasury municipality homogeneity (`p = 0.093 to 0.962`); 4-bin muni-strat stays inside band; 15 seeds show global EM uniqueness. |

## Additional Part B Checks

1. **Prompt-Instruction Replay (Part B.6):** Both sentences of `prompt.txt` and all four sections of `Parliamentary_Resolution_2027_Housing_Equalization.pdf` are obeyed literally by the author's solution. Every formula, unit (thousands of dwellings/households, EUR/household, undiscounted CY 2027 EUR millions), left-inclusive bracket rule, and deliverable filename matches verbatim.
2. **Margin Analysis (Part B.7):**
   - Zahodna Slovenija: point liability `EUR 252.53M` inside `[235.0, 265.0)M` (headroom `EUR 12.47M`); author sensitivity envelope `EUR 244.49M to 257.75M` (min headroom `EUR 7.25M`); full defensible variant envelope across all consistent estimators including Silverman KDE and municipality stratification `EUR 240.87M to 257.75M` (0 flips, min headroom `EUR 5.87M`).
   - Vzhodna Slovenija: point liability `EUR 222.82M` inside `[205.0, 235.0)M` (headroom `EUR 12.18M`); author sensitivity envelope `EUR 216.51M to 226.10M` (min headroom `EUR 8.90M`); full defensible variant envelope `EUR 212.38M to 226.10M` (0 flips, min headroom `EUR 7.38M`).
   - Non-blocking margin note: every defensible variant clears its bracket boundaries cleanly with zero flips, though Zahodna's nearest-boundary headroom (`12.47M`) is slightly under twice the full sensitivity spread (`13.26M`).
3. **Reproducibility / Seeds (Part B.9):** Steps 1 and 2 are deterministic optimization problems; Step 3 (`NP-EM`, 8 bins) converges to the exact same fixed point across 15 diverse random Beta/Uniform/skewed initializations (max spread `0.000109 pp` in Zahodna, `0.000000 pp` in Vzhodna).
4. **Gates A to E Summary:**
   - Gate A (Correctness): PASS.
   - Gate B (Complete & Grounded Inputs, Distinctive Vocabulary 19/19): PASS.
   - Gate C (Uniquely Forced, Margin Robustness): PASS.
   - Gate D (Analytical Difficulty, No Semantic Lottery): PASS.
   - Gate E (Unambiguous Goal, Method Open): PASS.

## Fix

- **Where:** `none`
- **Exact change:** None required. No prompt, input-file, or answer-block changes are needed prior to platform runs.
