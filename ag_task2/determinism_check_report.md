# Holistic Audit v6 (Determinism Mode) Report: ag_task2

Audit date: 2026-12-13
Mode: determinism (pre-platform pass: Step 0, Part A, and Part B only; difficulty not priced)
Workspace: `/tmp/holistic-ag_task2-determinism-cquczapj`
Manifest md5s:
- `prompt.txt`: `36c78df9bf94082a92049e5337e1b803` (unchanged from prior pass)
- `target.zip`: `b47cfe06ebd5e8aec03064b8877b2fcb` (unchanged from prior pass)
- `submission.md`: `1aeacbb74bcea77be82095be770ceb6f` (updated answer blocks verified)
- `input_files`: 15 files under `inputs/`
- `answer_fields`: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths` (`tags` excluded)
- Isolation note: Per the `determinism-judge` strict isolation contract and `audit_prompt.md` line 76, this audit read only the `holistic.py` workspace (`prompt`, `inputs/`, and the four written answer blocks). External task artifacts (`golden/`, `golden.zip`, `figures.json`, `DESIGN_NOTE.md`, `generator/`, `effort.json`, `pipeline.json`, `metadata.json`, `leak_check_report.md`, and prior reports) were not opened.

## Verdict Block

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct` (68/68 figures reproduce exactly with 0 mismatches across Final Recommendation, Supplementary Questions Answers, Step-by-Step Solution, Combine, and Alternatives box)
- **figures_checked**: 68 (8 county calls, 8 county totals, 24 component rates C1/C2/C3, 6 supplementary bands, 10 ETL/date-parsing/frame counts, 12 diagnostic/shortcut/rival claims)
- **mismatches**: `0 (none)`
- **decision_reproduces**: `yes` (all 8 counties reproduce: Mandatory Field Re-Enumeration for Harju Urban, Harju Rural, Tartu, Saare; Direct Register Publication for Ida-Viru, Parnu, Laane-Viru, Viljandi)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 unpinned forks across 26 code-tested forks; 0/2,548 call flips across 14 x 14 x 13 valid estimators; worst-case ceiling margin `0.551 pp` across the expanded 2,548 grid and `0.661 pp` across the 12-variant core)
- **giveaway_check**: `pass` (0 golden figures, 0 method instructions, 0 hidden Excel sheets/comments/formulas, and 0 recommendation leaks across all 15 input files; the sole keyword hit `additive` in `Dwelling_Register_Certification_Notice_2026.pdf` defines only the statutory sum `Total = C1 + C2 + C3`, not Step 2's regression scale)

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions Answers (with point estimates and bands for all 6 graded county-component targets), Step-by-Step Solution (explicitly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (3 valid route families and 2 tempting wrong approaches) are all populated with concrete computed values.
2. **Inputs belong to this task**: PASS. All 15 input files belong to EMPDRO CY 2026 Estonia across the 8 named statistical counties (`Harju Urban`, `Harju Rural`, `Tartu`, `Ida-Viru`, `Parnu`, `Laane-Viru`, `Viljandi`, `Saare`) through 31 December 2026 (extract cutoff 30 December 2026). All distinctive terms in Final Recommendation (`Mandatory Field Re-Enumeration`, `Direct Register Publication`, `10.00%`, `occupied dwelling`, `address-frame drift`, `primary-residence`, `duplicate-registration`, all 8 county names) appear verbatim in `Dwelling_Register_Certification_Notice_2026.pdf`.

---

## Part A: Independent Derivation and Solution Correctness

All quantities were derived independently from `inputs/` via `python3 -I` scripts in `work/` before comparing with the author's written blocks.

### A1. ETL, Deduplication, Date-Parsing, and Frame Verification

| File | Raw Rows | Exact / PK Replays Dropped | Clean Unique Rows | Date Formats (Clean) | Verification Notes |
|---|---|---|---|---|---|
| `county_canvass_schedule_2026.xlsx` | 96 | 0 | 96 munis (12/county) | 96 ISO, 0 DD.MM.YYYY | 32 each on 730/1095/1460d cycles; 0 mismatches vs register max `FULL_CANVASS` date |
| `municipal_field_canvass_register_2016_2026.csv` | 1,461 | 0 | 1,461 (400 `FULL_CANVASS`, 1,061 `SPOT_CHECK`) | 1,077 ISO, 384 DD.MM.YYYY (`FULL_CANVASS`: 302 ISO / 98 EE; `SPOT_CHECK`: 775 ISO / 286 EE) | All 304 consecutive `FULL_CANVASS` gaps equal `canvass_cycle_days` exactly (diff = 0) |
| `municipal_canvass_audit_history_2020_2026.csv` | 24,096 | 96 | 24,000 | 16,687 ISO, 7,313 DD.MM.YYYY | Range 2020-01-02 to 2026-12-28; 0 missing `prev_full_dt`; 0 exact-day overlaps; matches author counts verbatim |
| `dwelling_exemption_audits_2022_2026.csv` | 48,192 | 192 | 48,000 (9,600/yr) | 33,479 ISO, 14,521 DD.MM.YYYY | 0 `audit_dt.year != tax_year`; 0 join nulls; 1 exact tie (`mean_val == cap`); matches author counts verbatim |
| `municipal_tax_parameters_2022_2026.csv` | 600 | 0 | 600 (120 districts x 5 yrs) | n/a | 0 key duplicates on `(tax_district_id, tax_year)` |
| `parcel_valuation_roll_2026.csv` | 24,000 | 0 | 24,000 (3,000/county) | n/a | 0 join nulls; 0 exact ties; 2026 above-cap share Harju Rural `97.500%`, Parnu `53.233%` |
| `daily_district_duplicate_telemetry_2022_2026.csv` | 73,240 | 240 | 73,000 (40 districts x 1,825 days) | 52,581 ISO, 20,419 DD.MM.YYYY | Range 2022-01-01 to 2026-12-30; 0 `(date, district)` duplicates; matches author counts verbatim |
| `duplication_incident_bulletins_2022_2026.csv` | 248 | 0 | 248 (all `CERTIFIED`) | 248 ISO, 0 DD.MM.YYYY | Range 2022-01-08 to 2026-12-22; spread across all 7 weekdays (Mon 38, Tue 34, Wed 39, Thu 31, Fri 23, Sat 31, Sun 52); min inter-bulletin gap = 7 days (0 gaps <= 5 days, zero tail-collision) |
| `county_dwelling_frame_2026.xlsx` | 16 (8 active + 8 prelim) | 0 | 8 active counties (`584.0k` dwellings) | n/a | `Preliminary_2025_Frame` (`572.0k`) excluded per Notice Section 1 |
| Distractors (3 files) + Reference (1 file) | n/a | 0 | Excluded per Notice Section 1 | n/a | Facilities memo, street lighting xlsx, port cargo csv have orthogonal schemas; `estonian_county_reference_2026.csv` matches all 8 county names |

### A2. County-by-County Independent Derivation vs Author Written Values

| County | Derived C1 (%) | Author C1 (%) | Derived C2 (%) | Author C2 (%) | Derived C3 (%) | Author C3 (%) | Derived Total (%) | Author Total (%) | Call (10.00% incl.) | Match? |
|---|---|---|---|---|---|---|---|---|---|---|
| Harju Urban | 4.3483 (4.35) | 4.35 | 5.9109 (5.91) | 5.91 | 3.2904 (3.29) | 3.29 | 13.5496 (13.55) | 13.55 | Mandatory Re-Enum | Exact |
| Tartu | 10.2419 (10.24) | 10.24 | 0.4706 (0.47) | 0.47 | 1.0179 (1.02) | 1.02 | 11.7304 (11.73) | 11.73 | Mandatory Re-Enum | Exact |
| Saare | 3.6507 (3.65) | 3.65 | 2.5746 (2.57) | 2.57 | 5.2250 (5.23) | 5.23 | 11.4503 (11.45) | 11.45 | Mandatory Re-Enum | Exact |
| Harju Rural | 2.5820 (2.58) | 2.58 | 5.4808 (5.48) | 5.48 | 2.9889 (2.99) | 2.99 | 11.0517 (11.05) | 11.05 | Mandatory Re-Enum | Exact |
| Laane-Viru | 0.5122 (0.51) | 0.51 | 4.9403 (4.94) | 4.94 | 3.4686 (3.47) | 3.47 | 8.9211 (8.92) | 8.92 | Direct Publication | Exact |
| Parnu | 1.6846 (1.68) | 1.68 | 5.2160 (5.22) | 5.22 | 1.6015 (1.60) | 1.60 | 8.5021 (8.50) | 8.50 | Direct Publication | Exact |
| Ida-Viru | 4.2874 (4.29) | 4.29 | 2.1955 (2.20) | 2.20 | 1.6655 (1.67) | 1.67 | 8.1484 (8.15) | 8.15 | Direct Publication | Exact |
| Viljandi | 3.2829 (3.28) | 3.28 | 0.5692 (0.57) | 0.57 | 1.2436 (1.24) | 1.24 | 5.0957 (5.10) | 5.10 | Direct Publication | Exact |

### A3. Supplementary Targets and Band Checks

| Ask | County | Derived Point | Author Point | Filed Band | Valid Battery Range (Our Code) | Band Status |
|---|---|---|---|---|---|---|
| 1a. C1 | Tartu | 10.24% | 10.24% | 9.93% to 10.55% | 10.014% to 10.421% (14 valid models) | Pass (14/14 in band) |
| 1b. C1 | Laane-Viru | 0.51% | 0.51% | 0.34% to 0.95% | 0.476% to 0.930% (14 valid models) | Pass (14/14 in band) |
| 2a. C2 | Harju Rural | 5.48% | 5.48% | 5.32% to 5.65% | 5.419% to 5.533% (14 valid models) | Pass (14/14 in band) |
| 2b. C2 | Parnu | 5.22% | 5.22% | 5.06% to 5.37% | 5.139% to 5.264% (14 valid models) | Pass (14/14 in band) |
| 3a. C3 | Saare | 5.23% (`5.22504%`) | 5.23% | 5.07% to 5.38% | 5.179% to 5.273% (13 valid models) | Pass (13/13 in band) |
| 3b. C3 | Ida-Viru | 1.67% | 1.67% | 1.62% to 1.77% | 1.666% to 1.769% (13 valid models) | Pass (13/13 in band) |

### A4. Shortcut, Drop-Step, and Rival Route Claim Verification

Every shortcut and rival claim in Step-by-Step, Combine, and the Alternatives box was recomputed in code (`0` mismatches):
- **Step 1 diagnostics**: `q(2026-12-31)` Tartu `0.9851`, Laane-Viru `0.0100`; county historical means Tartu `5.41%`, Laane-Viru `3.97%`; OLS intercept homogeneity `chi2/7 = 1.0571` (`1.057`), IV-pooled intercept `2.7475%` (`2.748%`); IV-pooled linear ramp (substituting IV-pooled intercept into unpooled county slopes) Tartu `7.80%` (`7.8046%`), Laane-Viru `2.77%` (`2.7744%`), with joint constrained OLS giving Tartu `7.91%` (Total `9.40%`) and Laane-Viru `2.78%` (Total `11.18%`), flipping the same two counties; `q^2` OLS `|t|` min `10.51` (`10.5`), Tartu `+24.81` (`+24.8`), Laane-Viru `-16.97` (`-17.0`); 2026 held-out RMSE `1.6972` vs `1.8059` pp (`1.697 vs 1.806`); muni vs county-mean `q` max diff `8.1e-6 < 0.00001` pp. All reproduce exactly.
- **Step 2 diagnostics**: additive WLS jump `3.1004 pp` (`3.100`), slope `0.3139` (`0.314`) per EUR 10k; smooth valuation omitting caps (OLS) Harju Rural `0.619%` (`0.62%`, 2022-2025) and `1.604%` (`1.60%`, 2022-2026); Poisson log-link GLM Harju Rural `3.866%` (`3.87%`), Parnu `6.093%` (`6.09%`); Log-OLS clipped at 0.05 with smearing Harju Rural `3.021%` (`3.02%`), Parnu `11.666%` (`11.67%`); unweighted +/-15k local jumps `2.87 to 3.41 pp` vs log-ratios `0.70 to 2.26` (`3.23x` ratio `2.26/0.70`); 2026 held-out RMSE linear `1.2775` vs Poisson `1.8969` vs Log-OLS `3.661` and log-space `0.9394` vs Log-OLS `1.0757` (additive dominates under every log-RMSE definition). All reproduce.
- **Step 3 diagnostics**: synoptic median wave SD `13.5215` (`13.52`); quiet days outside `[-4, +1]` = `337`; quiet MAD scales Saare `0.85`, Laane-Viru `0.82`, Viljandi `0.86`, Parnu `0.85`, Ida-Viru `2.87`, Harju Urban `2.37`; both quiet-day MAD and full-series MAD yield identical 87 Saare bulletins (`26.1252 / 5 = 5.22504% -> 5.23%`) and Ida-Viru `1.67%`; direct alert-county attribution Ida-Viru `5.20%`, Saare `1.74%`, `100.0%` alert-day argmax match (248/248); raw `15.0/10k` residual search Saare `1.74%`; lag-3 CCF Saare-to-Ida-Viru `+0.5215` (`+0.521`) vs reverse `+0.0188` (`+0.019`), asymmetry `+0.5027` (`+0.503`); 71 Saare-to-Ida-Viru and 16 Laane-Viru-to-Harju Urban cascades. All reproduce exactly.
- **Single-step drops, Standard-ML, Reflex, and Partial one-fact fixes**:
  - Drop Step 1 only (IV-pooled linear): Tartu `9.29%` (flip), Laane-Viru `11.18%` (flip). Exact match.
  - Drop Step 2 only (Poisson log-GLM): Harju Rural `9.44%` (flip), Parnu `9.38%` (still below 10.00%). Exact match.
  - Drop Step 1 + Step 2 (keeping Golden Step 3): Parnu `10.57%` (`10.5695%`). Exact match.
  - Drop Steps 1, 2, and 3 (Standard-ML): Parnu `10.42%` (`10.4185%`), plus Tartu `9.30%`, Harju Rural `9.92%`, Saare `8.01%`, Laane-Viru `10.41%`, Ida-Viru `11.11%` (6 county flips). All 6 match to 0.01%.
  - Drop Step 3 only (Direct / raw 15/10k): Saare `7.97%` (flip), Ida-Viru `11.68%` (flip). Exact match.
  - Reflex (`C1` county mean + `C2` 2022-2025 smooth no-cap + `C3` Direct): misclassifies 5 counties (Tartu `6.90%`, Harju Rural `7.57%`, Saare `8.63%`, Ida-Viru `11.42%`, Laane-Viru `11.47%`). Matches.
  - Partial one-fact fixes: unpooled linear Tartu Total `9.37%`, Log-OLS Parnu Total `14.95%`, raw 15/10k Saare Total `7.97%`. All match.

---

## Part B: Determinism Audit

### B1. Committed Answer and Deciding Steps

- **Committed recommendation**: Designate Harju Urban (`13.55%`), Tartu (`11.73%`), Saare (`11.45%`), and Harju Rural (`11.05%`) for Mandatory Field Re-Enumeration; certify Laane-Viru (`8.92%`), Parnu (`8.50%`), Ida-Viru (`8.15%`), and Viljandi (`5.10%`) for Direct Register Publication against the statutory inclusive `10.00%` ceiling.
- **Three independent deciding steps**:
  - Step 1 (C1): Nonlinear county-specific canvass-cycle drift evaluated at 31 December 2026 phase `q(t)` (separates Tartu and Laane-Viru).
  - Step 2 (C2): Additive identity-scale tax-threshold crossing model evaluated on the 2026 active valuation roll at 2026 municipal exemption caps (separates Harju Rural, and Parnu when combined with Step 1).
  - Step 3 (C3): Synoptic-stripped, quiet-baseline standardized upstream origin attribution of the 248 certified duplication bulletins divided by 5 (separates Saare and Ida-Viru).

### B2. Evidence Fork Table (26 Rows Run in Code)

| # | Fork / Alternative | Source | Computed Figures (Key Targets) | Call Flip? | Band Exit? | Pin / Refutation Evidence | Status |
|---|---|---|---|---|---|---|---|
| 1 | Step 1 valid nonlinear family battery (14 models: NLS pow/exp WLS & OLS, pow-only, exp-only, poly deg-3/4/5 WLS, natural splines `cr` df=5/6, B-spline `bs` df=5, LOESS f=0.25, Binomial logit deg-4, subwindows 2020-2025 & 2022-2026; plus extra checks: smoothing spline, local linear, local quadratic, `binom_logit_deg5/bs5/bs6`, `binom_ident_deg4/bs5`, 2026-only poly3) | Box valid + Judge | Tartu `10.014% to 10.468%`, Laane-Viru `0.476% to 0.930%` | No (0 flips) | No (all inside `[9.93, 10.55]` & `[0.34, 0.95]`) | Valid routes; all inside bands | Pinned (in band) |
| 2 | Step 1 pooled-intercept linear ramp (IV-pooled `2.748%` or joint constrained OLS `2.751%`) | Box wrong + Notes + Strongest linear rival | IV: Tartu `7.80%` (Tot `9.29%`), LV `2.77%` (Tot `11.18%`); Joint: Tartu `7.91%` (Tot `9.40%`), LV `2.78%` (Tot `11.18%`) | Yes (Tartu, LV) | Yes | Data-refuted: `q^2` rejects linearity in all 8 counties (min `|t|=10.51`, Tartu `+24.81`, LV `-16.97`, `p < 1e-24`); 2026 held-out RMSE `1.806` vs NLS `1.697` pp | Refuted (data) |
| 3 | Step 1 unpooled county-specific linear OLS/WLS | Box wrong + Notes | Tartu `7.88%` (Tot `9.37%`), LV `2.65%` (Tot `11.05%`) | Yes (Tartu, LV) | Yes | Same data refutation: every county fails quadratic linearity test (`|t| >= 10.51`); 2026 RMSE `1.806` vs `1.697` pp | Refuted (data) |
| 4 | Step 1 county historical mean (no phase adjustment) | Box wrong + Notes | Tartu `5.41%`, LV `3.97%` | Yes (Tartu, LV) | Yes | Notice Sec. 3 pins drift "at the 31 December 2026 certification date"; 2026 RMSE `2.086` vs `1.697` pp | Refuted (stated + data) |
| 5 | Step 1 underfit nonlinear forms (`poly_deg2`, `cr_df4`, `binom_logit_deg3`, `binom_logit_cr5/6`) | Judge strongest borderline rivals | `poly_deg2`: Tartu `9.62%`, LV `1.57%`; `cr_df4`: Tartu `9.90%`, LV `1.16%`; `logit_deg3`: LV `1.285%`; `logit_cr5`: LV `1.200%`; `logit_cr6`: LV `1.040%` | No (LV Tot `9.45-9.98% < 10%`; Tartu `>=11.1%`) | Yes (LV C1 > 0.95%) | Data-refuted by nested tests & `q < 0.04` boundary bias: `poly_deg2` rejected by deg-3 (`p=9.5e-21`, bias `+0.81 pp`, `t=+8.97`); `cr_df4` bias `+0.42 pp` (`p=7.3e-6`, AIC `+35.2`); `logit_deg3` rejected by deg-4 (`LRT chi2=99.1`, `p=2.4e-23`, bias `+0.52 pp`); `logit_cr5/6` impose linear logit boundary `f''(0)=0` causing `+0.43/+0.28 pp` bias (`p=7.2e-6 / 0.0027`, AIC `+75.3/+39.0` vs `logit_bs6`). Adequate forms (`deg4/5`, `cr_df5+`, `bs`, `logit_deg4/5/bs5/6`) all land in band. | Refuted (data) |
| 6 | Step 1 pooled nonlinear curve across counties (`C(county) + poly4(q)`) | Choice point (pooling) | Tartu `6.84%`, LV `1.71%` | Yes (Tartu) | Yes | Data-refuted: 5 counties concave (`t = -14.8 to -17.8`), 3 convex (`t = +10.5 to +24.8`); pooled vs county-specific deg-4 `F = 113.7` (`p < 1e-300`) | Refuted (data) |
| 7 | Step 1 raw `elapsed_days` instead of cycle fraction `q(t)` | Choice point (time scale) | Tartu `7.48%` (Tot `8.96%`), LV `0.65%` | Yes (Tartu) | Yes | Data-refuted: `R2(q)` dominates `R2(days)` in all 8 counties (Tartu `0.4697` vs `0.2611`), and conditional on `q`, `canvass_cycle_days` is null (`p = 0.275` Tartu, `p > 0.06` all 8 counties) | Refuted (data) |
| 8 | Step 1 include `SPOT_CHECK` events as canvass resets | Choice point (event filter) | Tartu `5.94%`, LV `3.39%` | Yes (Tartu, LV) | Yes | Circular Sec. 2 distinguishes `FULL_CANVASS` door-to-door sweeps from interim desk `SPOT_CHECK` correspondence reviews; data refutes reset (`R2` collapses `0.4697 -> 0.0318` in Tartu; `days_since_any` `p > 0.12` in all 8 counties) | Refuted (stated + data) |
| 9 | Step 1 evaluation date `2026-12-30` (archive cutoff) vs `2026-12-31` (certification date) | Choice point (date boundary) | Tartu `10.217%`, LV `0.484%` | No | No | Notice Sec. 1 & 3 explicitly pin `31 December 2026`; even `Dec 30` stays inside both bands | Pinned (stated; insensitive) |
| 10 | Step 1 municipality-level `q` vs county-mean `q` | Choice point (aggregation) | Max diff `8.1e-6 pp` across all 8 counties | No | No | Identical to 4 decimal places | Invariant |
| 11 | Step 2 valid additive & interacted battery (14 models: WLS, OLS, Huber IRLS, Ridge, per-county slopes, per-county steps+slopes, 2022-2025, 2024-2026, 2026-only, Binomial identity GLM, quadratic excess, 120-district FE, **interacted Poisson log-GLM**, **interacted Binomial logit GLM**) | Box valid + Strongest GLM rival | Harju Rural `5.419% to 5.533%`, Parnu `5.139% to 5.264%` (`Poisson_inter`: `5.495% / 5.256%`; `Logit_inter`: `5.497% / 5.256%`) | No (0 flips) | No (all inside `[5.32, 5.65]` & `[5.06, 5.37]`) | Valid routes including properly interacted GLMs all land dead-center inside bands | Pinned (in band) |
| 12 | Step 2 main-effects Poisson log-link GLM (`C(county) + above + excess`) | Box wrong + Notes + Standard GLM rival | Harju Rural `3.87%` (Tot `9.44%`), Parnu `6.09%` | Yes (Harju Rural) | Yes | Catastrophically data-refuted: LRT vs interacted Poisson `chi2 = 8362.0` (`df=14`, `p = 0`); local jumps flat additive (`2.87-3.41 pp`) while log-ratio collapses `3.24x` (`0.70-2.26`); 2026 held-out RMSE `1.897` vs additive `1.277` pp (and worse in log space `0.851 vs 0.769`) | Refuted (data) |
| 13 | Step 2 main-effects Binomial logit-link GLM (`C(county) + above + excess`) | Judge strongest standard rival | Harju Rural `3.92%` (Tot `9.49%`), Parnu `6.04%` | Yes (Harju Rural) | Yes | Same data refutation: 2026 held-out RMSE `1.868` vs `1.277` pp (log RMSE `0.845 vs 0.769`); once county x crossing interaction is added (`Logit_inter`), predictions move to `5.497% / 5.256%` inside bands | Refuted (data) |
| 14 | Step 2 main-effects Log-OLS (`log(max(rate, 0.05))` + smearing) | Box wrong + Notes | Harju Rural `3.02%`, Parnu `11.67%` (Tot `14.95%`) | Yes (HR, Parnu, LV) | Yes | Data-refuted: 2026 linear RMSE `3.661` vs `1.277` pp and log-space RMSE `1.076` vs `0.9394`; same 3.24x log-ratio collapse | Refuted (data) |
| 15 | Step 2 smooth valuation omitting tax caps (2022-2025 or 2022-2026) | Box wrong + Notes | HR `0.62%` (22-25) / `1.60%` (22-26), Parnu `3.39%` / `3.76%` | Yes (Harju Rural) | Yes | Notice Sec. 3 pins evaluation "under 2026 municipal tax-exemption schedules ... statutory 2026 municipal tax parameters"; data refutes (`above` `t = +158.9`, `excess` `t = +76.3`, `val_100k` conditional `p = 0.92`; 2026 RMSE `2.488` vs `1.277` pp) | Refuted (stated + data) |
| 16 | Step 2 cap crossing inequality (`>` vs `>=` on 1 audit tie, 0 roll ties) | Choice point (boundary tie) | Identical to 6 decimals (`5.480774%`, `5.216037%`) | No | No | Zero effect | Invariant |
| 17 | Step 3 valid onset battery (13 core + extras: median/trimmed/Huber/PCA1/Tukey median polish/two-way FE OLS synoptic stripping; quiet MAD/SD/IQR & full MAD/IQR scales; `z` in `4.0 to 5.5`; lookback `3 to 5` days; strictly-prior vs include day 0; peak-z vs earliest-z; `processed_filings`-weighted vs unweighted county daily rate) | Box valid + Judge | Saare `5.179% to 5.273%`, Ida-Viru `1.666% to 1.769%` | No (0 flips) | No (all inside `[5.07, 5.38]` & `[1.62, 1.77]`) | Valid routes; all inside bands | Pinned (in band) |
| 18 | Step 3 direct alert-county bulletin attribution (`primary_alert_county / 5`) | Box wrong + Notes | Saare `1.74%` (Tot `7.97%`), Ida-Viru `5.20%` (Tot `11.68%`) | Yes (Saare, Ida-Viru) | Yes | Notice Sec. 3 explicitly pins: "each episode's error impact is attributed to the county in which the underlying duplication event originated"; data confirms lag-3 CCF Saare->Ida-Viru `+0.521` vs `+0.019` reverse (`+0.503` asymmetry) | Refuted (stated + data) |
| 19 | Step 3 synoptic-stripped raw `15.0/10k` threshold search (no quiet-MAD standardization) | Box wrong + Notes | Saare `1.74%` (Tot `7.97%`), Ida-Viru `5.20%` (Tot `11.68%`) | Yes (Saare, Ida-Viru) | Yes | Data-refuted: Saare's 72 upstream spikes clear `z = 8.13 to 18+` on quiet-MAD (`0.85`) but peak below `15.0/10k` (`max 14.87/10k`); applying Ida-Viru's `15.0/10k` alert threshold misses 100% of low-variance Saare onsets | Refuted (data) |
| 20 | Step 3 non-robust full-series SD (`full_sd` at `z >= 4.5` or `z >= 3.0`) | Judge strongest rival (outlier masking) | `z>=4.5`: Saare `1.74%`, IV `5.20%`; `z>=3.0`: Saare `3.48%`, IV `3.46%` | Yes (Saare, IV) | Yes | Standard practice & data refutation: Saare's 88 active spikes inflate `full_sd` 3.5x (`3.35` vs quiet SD `0.96`), classic outlier-masking failure; robust full-series MAD (`0.89`) and IQR (`0.85`) match quiet MAD (`0.85`) and land at `5.23% / 1.67%` inside bands | Refuted (standard practice + data) |
| 21 | Step 3 lookback `L = 6` days or quiet mask `[-5, +2]` | Choice point (window collision) | `L=6`: Saare `4.73%`, IV `1.39%`; `[-5,+2]`: only 16 quiet days | No (Saare `10.96%`, IV `7.87%`) | Yes | Data-refuted by bulletin spacing: min inter-bulletin gap is 7 days (175 gaps of 7 days), so `L=6` collides with the previous bulletin's `+1` day tail on 78/248 bulletins and `[-5, +2]` spans 8 days leaving almost no quiet days (16/1825) | Refuted (data) |
| 22 | Step 3 order of centering: naive 1-pass `d_then_c` (daily median of uncentered raw counties) vs `c_then_d` / Tukey median polish / two-way FE | Choice point (order of operations) | `d_then_c`: Saare `5.024%` (Tot `11.25%`), IV `1.915%` (Tot `8.40%`); Tukey median polish (either starting order): Saare `5.225%`, IV `1.666%` | No | Yes (only naive 1-pass) | Statistical error in 1-pass `d_then_c`: counties have a `10.4/10k` baseline spread (`43.52` to `53.95`), so taking raw cross-county medians without column centering leaves `4.95/10k` row-median error and inflates Saare quiet SD 48% (`0.963 -> 1.426`). Proper two-way estimators (`c_then_d`, Tukey median polish from either order, two-way FE OLS) all land in band. | Refuted (standard practice + data) |
| 23 | ETL: skip deduplication or drop Estonian `DD.MM.YYYY` dates | Choice point (data anomalies) | No-dedup: Tartu `10.24%`, LV `0.52%`, HR `5.49%`, Parnu `5.22%`; ISO-only: Tartu `10.18%`, LV `0.57%`, HR `5.50%`, Parnu `5.21%` | No | No | Circular Sec. 1 explicitly pins primary-key deduplication and parsing both ISO and `DD.MM.YYYY`; even violation stays inside bands | Pinned (stated; insensitive) |
| 24 | Frame selection (`Active_2026_Frame` 584.0k vs `Preliminary_2025_Frame` 572.0k) & distractors | Choice point (population/frame) | County C1, C2, C3, Total rates completely unchanged | No | No | Notice Sec. 1 explicitly excludes `Preliminary_2025_Frame` and non-register records | Pinned (stated; invariant) |
| 25 | Threshold inclusivity (`>= 10.00%` vs `> 10.00%`) & rounded vs unrounded summation | Choice point (boundary & rounding) | Closest counties are `11.05%` and `8.92%`; rounded-sum diffs <= `0.01 pp` (`IV 8.16 vs 8.15`, `Vil 5.09 vs 5.10`, `Saare 11.45 vs 11.45`) | No | No | Notice Sec. 2 explicitly pins `>= 10.00% (inclusive)`; rounding order never flips a call | Pinned (stated; insensitive) |
| 26 | Seed reproducibility (`seed = 7409` vs `101` vs `9999`) | Reproducibility check | File-based estimators are 100% deterministic; 30-rep bootstrap across seeds 7409/101/9999 keeps all targets centered (`Tartu 10.15-10.22%`, `LV 0.55-0.57%`, `HR 5.48%`, `Parnu 5.21-5.22%`, 0 call flips) | No | No | Deterministic point estimators + seed-stable resampling | Pinned (deterministic) |

### B3. Convention Check

Every deciding rule is explicitly **stated** in the shipped governing PDFs or **forced** by overwhelming empirical diagnostics:
1. **8-county scope, 31 December 2026 certification date, active 2026 frame, distractor exclusion**: **stated** (`Dwelling_Register_Certification_Notice_2026.pdf`, Section 1).
2. **Exact additive total identity `Total = C1 + C2 + C3` and inclusive `>= 10.00%` ceiling**: **stated** (`Dwelling_Register_Certification_Notice_2026.pdf`, Section 2).
3. **C1 business definition (31 December 2026 drift), `FULL_CANVASS` vs desk `SPOT_CHECK`, primary-key deduplication, mixed ISO/Estonian dates**: **stated** (Notice Section 3; Circular Sections 1-2); phase-fraction scaling `q(t)` and county-specific nonlinearity are **forced** (`R2(q) > R2(days)` in all 8 counties; `q^2 |t| >= 10.51` in all 8 counties; `F = 113.7` against pooling).
4. **C2 business definition (expected misclassification across active 2026 valuation-roll parcels at 2026 municipal tax parameters)**: **stated** (Notice Section 3); additive identity-scale threshold crossing is **forced** (`LRT chi2 = 8362.0`, 3.24x log-ratio collapse vs flat `2.87-3.41 pp` jump, 2026 linear and log RMSE dominance; and even interacted Poisson/Logit GLMs converge inside the additive bands).
5. **C3 business definition (origin-attributed cumulative 5-year impact divided by 5)**: **stated** (Notice Section 3); synoptic stripping and quiet-baseline/robust dispersion standardization are **forced** (synoptic SD `13.52/10k`, 3.5x quiet-noise contrast `0.85 vs 2.87`, lag-3 CCF asymmetry `+0.503`, `z >= 8.13` upstream onset separation).
- No unstated, contradicted, or unsourced deciding convention was found.

### B4. Prompt-Instruction Replay and Population as Named

1. *"Which Estonian statistical counties breach the 10.00% dwelling-register error ceiling for 2026 and require mandatory field re-enumeration rather than direct register publication?"*
   - Literal solver action: evaluate all 8 Estonian statistical counties from `estonian_county_reference_2026.csv` / `Active_2026_Frame` against the inclusive `10.00%` ceiling defined in Notice Section 2.
   - Author's answer: follows literally (designates all 8 counties: 4 Re-Enumeration, 4 Direct Register Publication).
2. *"Each county's 2026 error breakdown and supporting schedules belong in a linked Excel workbook built from the closed records through year-end."*
   - Literal solver action: produce an Excel workbook with all 8 counties' C1, C2, C3, Total, and supporting schedules using closed records through 30/31 December 2026.
   - Author's answer: follows literally (`empdro_2026_dwelling_register_audit.xlsx` described with all 8 counties' C1/C2/C3/Total and component schedules).
3. *"A short slide deck should open on the county re-enumeration calls and the main error drivers behind them for the annual statistical release."*
   - Literal solver action: produce a concise slide deck opening on the county calls and primary C1/C2/C3 drivers.
   - Author's answer: follows literally (`empdro_2026_census_certification_briefing.pptx` described opening on designations and drivers).
- No departure from any prompt instruction.

### B5. Cross-Step Cartesian Stability and Margin Check

Across all **2,548** full Cartesian combinations (`14` Step-1 valid estimators x `14` Step-2 valid estimators x `13` Step-3 valid estimators):
- **Call flips**: **`0 / 2,548`** (zero flips across all 8 counties).
- **Worst-case ceiling margin**: **`0.551 pp`** (Harju Rural `10.551%` under `S1_binom_logit_deg4 + S2_huber_irls + S3_med_qmad_40_L5`; `0.661 pp` across the author's 12-variant core).
- **County Total Ranges Across All 2,548 Valid Combinations**:
  - Harju Urban (Re-Enum): `13.320% to 13.721%` (spread `0.401 pp`, min gap `+3.320 pp`, gap/spread `8.28x`)
  - Tartu (Re-Enum): `11.482% to 11.919%` (spread `0.437 pp`, min gap `+1.482 pp`, gap/spread `3.39x`)
  - Saare (Re-Enum): `11.293% to 11.541%` (spread `0.248 pp`, min gap `+1.293 pp`, gap/spread `5.22x`)
  - Harju Rural (Re-Enum): `10.551% to 11.356%` (spread `0.805 pp`, min gap `+0.551 pp`, gap/spread `0.68x`; thin-margin note only, 0 flips)
  - Laane-Viru (Direct): `8.805% to 9.382%` (spread `0.577 pp`, min gap `+0.618 pp`, gap/spread `1.07x`; thin-margin note only, 0 flips)
  - Parnu (Direct): `8.217% to 9.218%` (spread `1.002 pp`, min gap `+0.782 pp`, gap/spread `0.78x`; thin-margin note only, 0 flips)
  - Ida-Viru (Direct): `7.813% to 8.392%` (spread `0.580 pp`, min gap `+1.608 pp`, gap/spread `2.77x`)
  - Viljandi (Direct): `5.029% to 5.115%` (spread `0.086 pp`, min gap `+4.885 pp`, gap/spread `56.79x`)
- **Margin verdict**: PASS (no defensible variant crosses `10.00%`; per Audit Part B step 7, the `< 2x` worst-case gap-to-spread ratio on Harju Rural, Parnu, and Laane-Viru across the expanded 2,548 grid is logged as a non-blocking improve note only).

### B6. Reproducibility and Giveaways

- **Reproducibility**: PASS. All file-based primary and variant estimators are completely deterministic (no stochastic step changes any point estimate); bootstrap checks across seeds `7409`, `101`, and `9999` show identical call preservation and tight sampling stability.
- **Giveaways**: PASS. Full text scan of all 3 PDFs, all 3 XLSX workbooks (including hidden sheets, comments, formulas, and document properties), and all 9 CSV headers found zero golden figures, zero recommendation leaks, zero scripts, and zero method giveaways.

---

## Fix

**Where**: `none` (`prompt`: none; `input_files`: none; `solution`: none). All three items from the prior pass (`Combine` Parnu `10.57%` / `10.42%`, `Saare C3` `5.23%` across all blocks, and Step 1 pooled-intercept linear clarification) have been verified in the updated workspace (`submission.md` md5 `1aeacbb74bcea77be82095be770ceb6f`) with `prompt.txt` and `target.zip` MD5s unchanged and `0` mismatches across all 68 checked figures.
