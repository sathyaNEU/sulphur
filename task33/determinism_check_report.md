# Holistic Audit v6 (Determinism Mode, Pass 2): task33

In-house replay of the platform's Holistic Audit v6 (Determinism mode: Step 0, Part A, Part B, Gates A to E, construction tells, and independent-steps check), 2026-12-12.
Staged workspace: `/tmp/holistic-task33-determinism-0eym1l6t` (`input_files: 14`, `prompt_rewritten: false`).
Manifest MD5s:
- `prompt.txt`: `c6cfa559640695d5bf3723639d60ad85`
- `target.zip`: `9602ad45778711a849ad5c3ee089bfe3`
- `submission.md`: `5b5ac7c81760012818837d8196449707`

## Verdict and Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct` (all 21 subsystem estimates, all 7 combined totals, all 7 margins, all 7 statuses, and the 4-SUSPEND / 3-CERTIFY call reproduce cleanly from the 14 shipped input files; exact converged IRLS Gamma MLE on Step 2 sits 0.13% to 0.34% below the author's default-`ftol` L-BFGS-B Gamma GLM, well inside every +/-3% band with zero call flips)
- **figures_checked**: 21 subsystem expectations, 7 combined annual totals, 7 threshold margins vs 420.0 h/yr, 7 certification statuses, 3 closed-archive falsification diagnostics (`F1`, `F2`, `F3`) + composite normalized RMS, all 6 valid routes, all 11 hurried/shortcut rival figures, 96 core + 168 expanded Cartesian combinations, and 20 coded fork rows
- **mismatches**: 0 blocking mismatches (4 minor non-blocking precision/wording notes documented below; zero figures leave their admissible bands and zero calls flip)
- **decision_reproduces**: `yes` (4 observatories suspended: Atacama Crest, Pampa Salar, Elqui Ridge, Huasco Bench; 3 certified: Vallenar Basin, Taltal Bluff, Copiapo Mesa)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 call flips across all 96 core Cartesian variants, min clearance 47.26 h [47.23 h under exact IRLS]; 0 call flips across all 168 expanded variants including Enclosure-FE panel rivals and PCA-1/MAD, min clearance 39.54 h)
- **giveaways**: `none` (zero method hints, zero golden values, zero deliverable scripts or copies across all 14 input files)

---

## Step 0: Pre-flight

1. **Answer present**: PASS. The written answer provides a committed Final Recommendation, all 21 subsystem point estimates with admissible bands, all 7 combined totals, margins, and certification statuses sorted descending, a fully labeled Step-by-Step solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and a populated Alternatives box (6 valid routes and 2 tempting wrong approaches).
2. **Inputs belong to this task**: PASS. Every observatory name (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Pampa Salar, Taltal Bluff, Vallenar Basin), date window (2022 to 2026 historical archive, 2027/28 operating season), certification ceiling (420.0 h/yr), spectral alarm threshold (15.0 W/m^2), and all 14 filenames match `AURCC_Accreditation_Terms_FY26_27.pdf` (2 pages plus Table 1, verified via `pypdf` and `pdftotext -layout`) and `AURCC_Audit_Transmittal_Nov2026.docx` (verified directly via `word/document.xml`).

---

## Part A: Solution Correctness and Exact Reproducibility

### A.1 Data Conformance and `purge_operating_roster.csv` Integrity Audit

All 12 CSVs were independently loaded and conformed from `/tmp/holistic-task33-determinism-0eym1l6t/inputs/` using isolated Python (`python3 -I`):

- `pyranometer_check_events.csv`: 83,207 raw rows, 967 exact upload-retry duplicates on `check_id` (0 payload conflicts excluding `upload_batch_id`), 82,240 unique checks (0 nulls, dates 2022-01-01 to 2026-12-31, 0 Feb-29 dates, 1 `pyranometer_serial` per site, strictly increasing `daylight_hour_cum` inside `(0, hist_total_daylight_h)`).
- `enclosure_drift_quarterly.csv`: 5,111 raw rows, 71 exact duplicates on `record_id` (0 conflicts), 5,040 unique enclosure-quarters (252 enclosures x 20 quarters, 36 enclosures per observatory, 0 nulls, dates 2022-03-31 to 2026-12-31, 0 Feb-29 dates).
- `manifold_barometry_weekly.csv`: 66,185 raw rows, 665 exact duplicates on `reading_id` (0 conflicts), 65,520 unique weekly rows (252 enclosures x 260 Mondays, 0 nulls, 0 Feb-29 dates). Exactly 15,709 deduped `hPa` rows convert to `kPa` by dividing by 10. Deduped station mean barometric pressures span 61.6684 kPa (Atacama Crest) to 97.7665 kPa (Taltal Bluff), an elevation gradient of 36.0982 kPa (author: 36.10 kPa). All 252 enclosures maintain strictly constant gauge-pressure polarity `sgn(supply_kpa - baro_kpa)` across all 260 weeks (min `|dP|` = 0.6341 kPa, mean `|dP|` = 1.2499 kPa), splitting exactly 18 positive and 18 negative per observatory historically.
- `purge_operating_roster.csv` integrity verification:
  - **Row count & uniqueness**: Exactly 140 rows (20 per observatory), 140 unique `enclosure_id` values, 140 unique `(observatory, enclosure_id)` pairs, 0 duplicates, 0 nulls, 0 overflow, 100% `ACTIVE_2027_28`.
  - **Site-matching & key invariance**: `enclosure_id` maps 1-to-1 to `observatory` across `enclosure_drift_quarterly.csv`, `manifold_barometry_weekly.csv`, `instrument_mount_history.csv` (329 rows, 0 dupes, 77 replaced enclosures overall / 37 active), and `purge_operating_roster.csv`. Unmatched roster rows = 0 on `(observatory, enclosure_id)` and 0 on `enclosure_id` alone; site mismatches = 0; max `|mean_dp|` difference between composite-key and enclosure-key joins = `0.0` on both historical drift and the 2027/28 roster.
  - **Mount and housing-age alignment**: All 140 `active_mount_serial` entries match both Q4 2026 `enclosure_drift_quarterly.csv` and the open (`removed_date == ""`) row of `instrument_mount_history.csv`. All 140 `housing_age_2027_yr` values equal Q4 2026 `housing_age_yr + 0.25` within 3-decimal CSV rounding (`[0.249529, 0.250499]`).
  - **Shuffled polarity structure**: Roster polarity splits match the solution (Atacama Crest 14+/6-, Copiapo Mesa 2+/18-, Elqui Ridge 18+/2-, Huasco Bench 13+/7-, Pampa Salar 6+/14-, Taltal Bluff 7+/13-, Vallenar Basin 14+/6-). Polarity ordering along sorted `enclosure_id` is shuffled rather than block-sorted (4 to 8 sign transitions per site on the 20-enclosure roster; 15 to 21 transitions per site across the full 36 historical enclosures).
- `spectral_residuals_hourly.csv`: 77,443 raw rows, 793 exact duplicates on `telemetry_id` (0 conflicts), 76,650 unique hourly rows (7 observatories x 10,950 daylight hours, `hour_idx` 0..10949, 0 nulls, dates 2022-01-01 to 2026-12-31, 0 Feb-29 dates).
- `spectral_alert_events.csv`: 391 raw rows, 8 exact duplicates on `alert_row_id` (0 conflicts), 383 unique alert rows grouped into 322 unique episodes (261 single-alert, 61 two-alert; 0 episodes with conflicting `episode_duration_h`; 0 duplicate `(episode_id, observatory)` rows; 1 `alert_clear_utc` rolls past midnight onto 2024-02-29 from a 2024-02-28 onset, which does not affect `episode_duration_h` or `hour_idx`).
- `observatory_network_bulletin.csv`: All 7 rows match the deduped raw historical archives exactly (`hist_pyranometer_checks`, `hist_raw_fail_pct`, `hist_enclosure_quarters = 720`, `hist_mean_quarterly_drift_h`, `hist_logged_alert_rows`, `hist_logged_alert_h_per_yr`).
- Non-optical distractors (`geomagnetic_magnetometer_hourly.csv`: 5,277 raw / 5,208 unique, Dec 2026; `seismic_microtremor_survey.csv`: 425 raw / 420 unique, 2022 to 2026): Explicitly excluded by `AURCC-ACC-2627` Section 1.2. Zero post-2026-12-31 dates appear in any input file.

### A.2 Independent Derivation and Exact Comparison (All 21 Subsystem Figures and 7 Totals)

All three subsystems were independently derived from raw conformed data before comparing with the author's written answer:

| Observatory | Step 1 Judge (Palm MMPP) | Step 1 Author | Step 2 Judge (Exact IRLS) | Step 2 Judge (L-BFGS-B mdev) | Step 2 Author | Step 3 Judge (Med/MAD ho) | Step 3 Author | Total (IRLS / L-BFGS-B) | Total Author | Margin vs 420.0 | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Atacama Crest | 266.60 | 266.60 | 246.59 | 247.20 | 247.20 | 226.19 | 226.19 | 739.38 / 739.99 | 739.99 | +319.99 | SUSPEND |
| Pampa Salar | 303.76 | 303.76 | 101.24 | 101.46 | 101.46 | 122.82 | 122.82 | 527.82 / 528.04 | 528.04 | +108.04 | SUSPEND |
| Elqui Ridge | 135.18 | 135.18 | 265.03 | 265.83 | 265.83 | 116.89 | 116.89 | 517.10 / 517.90* | 517.91 | +97.91 | SUSPEND |
| Huasco Bench | 120.27 | 120.27 | 84.90 | 85.01 | 85.01 | 270.82 | 270.82 | 475.99 / 476.10 | 476.10 | +56.10 | SUSPEND |
| Vallenar Basin | 94.01 | 94.01 | 140.13 | 140.41 | 140.41 | 109.30 | 109.30 | 343.43 / 343.71 | 343.71 | -76.29 | CERTIFY |
| Taltal Bluff | 138.84 | 138.84 | 125.79 | 125.97 | 125.97 | 71.97 | 71.97 | 336.61 / 336.78 | 336.78 | -83.22 | CERTIFY |
| Copiapo Mesa | 118.40 | 118.40 | 114.74 | 115.13 | 115.13 | 98.39 | 98.39 | 331.54 / 331.93 | 331.93 | -88.07 | CERTIFY |

*Note on Elqui Ridge unrounded total*: `135.1805 + 265.834... + 116.8920 = 517.9065`, rounding to `517.91` per Section 6.2 ("one reconciled set of unrounded calculations").

**Explanation of the minor Step 2 numerical solver difference (non-blocking)**:
- Exact converged Gamma log-link MLE (IRLS, Newton-Raphson, or tight-tolerance BFGS; `max |grad| < 1e-13`) yields slopes `(ambient 0.0922, dust 0.5584, age 0.0918, abs_purge 0.0239, dir_purge 0.0520)` and predictions `246.59, 114.74, 265.03, 84.90, 101.24, 125.79, 140.13` (`-0.13%` to `-0.34%` below the author's point estimates).
- Default-tolerance `scipy.optimize.minimize(..., method="L-BFGS-B")` on mean Gamma deviance starting from OLS-on-log-`y` terminates at iteration 13 (`CONVERGENCE: RELATIVE REDUCTION OF F <= FACTR*EPSMCH`, `max |grad| = 4.46e-4`) and reproduces all 5 reported slopes (`0.0922, 0.5597, 0.0922, 0.0240, 0.0520`) and all 7 author point estimates (`247.20, 115.13, 265.83, 85.01, 101.46, 125.97, 140.41`) to `0.00 h`.
- Because exact IRLS/Newton/`statsmodels` Gamma MLE sits within `0.13%` to `0.34%` of the author's numbers (less than one-ninth of the `+/-3%` admissible band width on every site) and changes no certification status or ranking, both numerical implementations agree well inside all 7 Step 2 bands.

### A.3 Verification of Claimed Diagnostics, Shortcuts, and Valid Routes

- **Falsification diagnostic `F1` (Step 1)**:
  - Pampa Salar inter-check gaps: `2.4814 h` (OOT) vs `0.9511 h` (IN), log gap ratio `+0.9589` (author: `2.481`, `0.951`, `+0.959`), `pi_1 = 6.7204%`, `mu1/mu0 = 0.1250` (author: `6.720%`, `0.125`).
  - Vallenar Basin inter-check gaps: `2.2596 h` (OOT) vs `5.9584 h` (IN), log gap ratio `-0.9696` (author: `2.260`, `5.958`, `-0.970`), `pi_1 = 2.1761%`, `mu1/mu0 = 7.2881` (author: `2.176%`, `7.288`).
  - Observed `F1 = +1.9286` (author: `+1.929`); exact Palm-calculus MMPP prediction `F1 = +2.0124` (author: `+2.012`); non-informative rivals predict `0.000`.
- **Falsification diagnostic `F2` (Step 2)**:
  - Pooled signed OLS-log `t(purge)` (with `abs_purge` + climate + site intercepts) = `+0.3213` (author: `+0.32`); unsigned Gamma GLM `R^2` on `log(y)` = `0.6473` (author: `0.647`).
  - Closed-archive 2025 to 2026 stress-vs-relief contrast (`dir_purge >= 10` vs `<= -10`, `log(mean_stress / mean_relief)`): observed `+1.7226` (author: `+1.723`); golden predicted `+1.7276` IRLS / `+1.7279` L-BFGS-B (author: `+1.726`, difference `0.002`); unsigned `-0.049` and pooled signed `-0.049` (author states `0.000` theoretical zero contrast under no polarity interaction).
- **Falsification diagnostic `F3` (Step 3)**:
  - Quiet-period MAD (normal-consistent `1.4826 * MAD`, half-open mask `[t_min - 10, t_min + 22)`, `n = 1,110` quiet hours): Huasco Bench `0.8901 W/m^2` vs raw SD `14.9474 W/m^2` (author: `0.89`, `14.95`); Taltal Bluff `3.1621 W/m^2` vs raw SD `17.1611 W/m^2` (author: `3.16`, `17.16`).
  - Same-sign Huasco-Taltal dual alerts (`n = 26`): alert timestamp lead `-1.0385 h` (author: `-1.04 h`); own-norm onset lead `+3.8846 h` (author: `+3.88 h`).
  - Full-series de-synopted lag-3 CCF asymmetry: `corr(uH(t-3), uT(t)) = +0.4430`, `corr(uT(t-3), uH(t)) = +0.2138`, observed `F3 = +0.2293` (author: `+0.229`). Causal transfer gain over Huasco/Taltal episode windows `[-9, +20]` (`n = 3,005` hours): `g_hat = 0.8209` (author: `0.821`), golden predicted `F3 = +0.1903` (author: `+0.190`), alert/peak rival `-0.190`, direct `0.000`.
- **Composite closed-archive normalized RMS across `F1, F2, F3`**: Golden `0.1013` (author: `0.101`), Direct `1.0000` (`9.9x`), Rigorous/Reflex `1.3353` (`13.2x`). Exact match.
- **All Step-by-Step hurried/shortcut figures verified**:
  - Step 1: Raw check-fail share `40.35 / 600.69` (exact); Midpoint duration weighting `104.96 / 248.31` (exact on `[t_0, t_n]`); Conditional non-informative CTMC `81.59 / 267.03` (exact).
  - Step 2: Unsigned GLM `137.16 / 304.19` (author `137.13 / 304.26`); Pooled signed GLM `138.20 / 306.68` (author `138.20 / 306.66`); Raw supply > median `116.11 / 258.03` (author `116.13 / 258.21`).
  - Step 3: Peak-residual `64.48 / 252.78` (exact); Earliest-alert (peak tie-break) `67.81 / 249.68` (exact); Raw un-deduplicated alert sums `180.13 / 252.78` (exact); Blind smaller-peak `180.13 / 144.92` (exact).
- **All Combine single-step drops verified**:
  - Drop Step 1 (raw fail): Pampa Salar `264.63` (exact), Vallenar Basin `850.40` (exact), call `{Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Vallenar Basin}` (exact).
  - Drop Step 2 (unsigned GLM): Elqui Ridge `389.20` (exact), Copiapo Mesa `520.99` (author `521.05`), call `{Atacama Crest, Copiapo Mesa, Huasco Bench, Pampa Salar}` (exact).
  - Drop Step 3 (peak residual): Huasco Bench `269.76` (exact), Taltal Bluff `517.59` (exact), call `{Atacama Crest, Elqui Ridge, Pampa Salar, Taltal Bluff, Vallenar Basin}` (exact).
- **Internal consistency & minor wording notes**:
  - Figures match identically across Final Recommendation, Supplementary Answers, Step-by-Step, and Alternatives.
  - **Non-blocking note 1 (Combine item 3 spread definition)**: Combine item 3 writes `6.35x its 96-variant spread of 8.84 h` at Huasco Bench. In code, `8.84 h = 476.10 - 467.26` is the maximum one-sided deviation from the golden estimate (`max |variant - golden|`), whereas the full `max - min` range across all 96 variants is `15.32 h` (`[467.26, 482.58]` under L-BFGS-B; `15.23 h`, `[467.23, 482.47]` under exact IRLS), yielding `margin / full_range = 3.66x` (`3.67x` IRLS). Both `6.35x` and `3.66x` clear the 2.0x margin-to-spread criterion by a wide margin.
  - **Non-blocking note 2 (Step 3 half-open quiet mask)**: Literal closed `[-10, +22]` masking (`n = 916` quiet hours) gives Huasco MAD `0.90 W/m^2` and `266.66 h` (`75.85 h` at Taltal), whereas Python half-open `[-10, +22)` (`n = 1,110` quiet hours) reproduces the exact reported `0.89 W/m^2` and `270.82 h` (`71.97 h` at Taltal). Both sit well inside every Step 3 band and hold the call.
  - **Non-blocking note 3 (Step 1 seasonal MMPP & Step 3 trimmed SD convention)**: Across 10 standard Austral Summer/Winter month splits, seasonal MMPP yields Pampa Salar `299.65` to `306.80 h` and Vallenar Basin `93.50` to `95.41 h` (all inside bands; exact month/block split yielding `308.13 / 94.23` is unstated). On Step 3 valid route 5, normal-consistency-corrected trimmed SD (`sd / cf`) reproduces exact `262.08 / 75.85` and keeps all 7 sites inside bands; uncorrected 5% trimmed SD gives Elqui Ridge `107.30 h` (`1.18 h` below `[108.48, 120.40]`, identical call).

---

## Part B: Determinism

### B.1 Committed Answer and Deciding Steps

- **Committed answer**: Suspend 4 observatories (`Atacama Crest` 739.99 h, `Pampa Salar` 528.04 h, `Elqui Ridge` 517.91 h, `Huasco Bench` 476.10 h); certify 3 (`Vallenar Basin` 343.71 h, `Taltal Bluff` 336.78 h, `Copiapo Mesa` 331.93 h).
- **Three independent deciding steps**:
  1. Step 1 separates Pampa Salar (fault-suppressed check arrivals, `303.76 h`) from Vallenar Basin (fault-accelerated check arrivals, `94.01 h`).
  2. Step 2 separates positively pressurized Elqui Ridge (`265.83 h`, 18+/2- active under +25% purge shift) from negatively pressurized Copiapo Mesa (`115.13 h`, 2+/18- active under +25% purge shift) after subtracting local barometric pressure.
  3. Step 3 separates quiet upstream Huasco Bench (`270.82 h`, quiet MAD `0.89 W/m^2`) from noisy high-gain downstream Taltal Bluff (`71.97 h`, quiet MAD `3.16 W/m^2`) by attributing every logged episode (single- and dual-alert) strictly once to its physical origin via de-synopted own-norm onset timing.

### B.2 Alternatives Table and Full 20-Row Coded Fork List

Every row below was executed in Python (`python3 -I`) on the raw conformed workspace files:

| # | Choice Point / Alternative | Source | Computed Key Figures (h/yr) | Leaves Any Band? | Flips Call? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Step 1: Conditional 2-state MMPP MLE (no Palm init) | Box valid route 1 | Pampa 303.77, Vallenar 93.17 | No (0/7) | No | Admissible valid route |
| 2 | Step 1: Seasonal Austral Summer/Winter MMPP MLE (Oct-Mar / endpoint) | Box valid route 2 | Pampa 299.65-304.13, Vallenar 93.50-93.74 | No (0/7) | No | Admissible valid route |
| 3 | Step 1: Weakly regularized MAP MMPP (`l2 = 0.02`) | Box valid route 2 | Pampa 303.94, Vallenar 94.09 | No (0/7) | No | Admissible valid route |
| 4 | Step 1: Full-boundary `[0, t_1]` + `[t_n, T]` & Stationary-init MMPP | Choice point (boundary) | FullBnd: Pampa 303.79, Vallenar 94.11; Stat: 303.65, 94.25 | No (0/7) | No | Admissible valid route |
| 5 | Step 1: Raw check-fail share / Midpoint / Non-informative CTMC | Box wrong 1-2 / notes | Raw: Pampa 40.35, Val 600.69; Mid: 104.96, 248.31; CTMC: 81.59, 267.03 | Yes | Yes (Val SUSPEND, Pampa CERTIFY) | PINNED: Sec 3.1 ("true long-run fraction"), Sec 6.1 + `F1` (+1.929 obs vs 0.000 rivals); length-biased/informative observation error |
| 6 | Step 2: Exact converged IRLS / Newton Gamma GLM vs L-BFGS-B | Judge first reading | Elqui 265.03, Copiapo 114.74, Ata 246.59, Hua 84.90 | No (0/7) | No | Admissible (exact MLE within 0.13%-0.34% of author) |
| 7 | Step 2: Log-OLS with Duan smearing / Gaussian variance | Box valid route 3 | Duan: Elqui 265.20, Copiapo 114.85; Gauss: 265.21, 114.85 | No (0/7) | No | Admissible valid route |
| 8 | Step 2: Continuous normalized `dP * purge` Gamma GLM (5-yr & quarterly `dP`) | Box valid route 3 / choice pt | 5-yr: Elqui 265.51 (266.31 lb), Cop 115.02; Qtr: 264.93, 114.93 | No (0/7) | No | Admissible valid route |
| 9 | Step 2: Observatory-specific directional slopes / Separate GLM per obs | Box valid route 4 / choice pt | ObsSlope: Elqui 266.92 (266.33 IRLS), Cop 115.09; Sep: 266.30, 114.74 | No (0/7) | No | Admissible valid route |
| 10 | Step 2: **Enclosure-FE panel rival** (252 enclosure FE, Gamma & Log-OLS Duan) | Strongest rival (panel) | Gamma FE: Ata 247.34, Cop 117.20, Elq 267.54, Hua 84.55; Duan FE: Elq 267.69, Cop 117.18 | No (0/7) | No | Admissible strongest rival; clears all 7 bands with 0 flips |
| 11 | Step 2: Add `sgn(dP)` main effect / Poisson log-link GLM | Choice point (model family) | SgnMain: Elq 265.28, Cop 114.78; Pois: Elq 266.96, Cop 115.05 | No (0/7) | No | Admissible valid routes (Gaussian log-link misspecified for constant CV: Elq 275.72, 0 call flips) |
| 12 | Step 2: Key join (`(obs, enc)` vs `enc`), 20-active clim, active-mount-only, unit (`hPa`) | Choice points (keys/scope/units) | Key diff = 0.0; 20-act clim identical (0.00 h); ActiveMount: all 7 in band; `sgn(dP)` invariant to `hPa` | No (0/7) | No | All invariant or inside bands; Sec 2.2 pins `kPa`, dedup, mount continuity; Sec 4.2 pins `+0.25/yr` age & 5-yr clim |
| 13 | Step 2: Unsigned GLM / Pooled signed GLM / Raw supply > median | Box wrong 1-2 / notes | Unsig: Elq 137.16, Cop 304.19; Pool: 138.20, 306.68; RawSup: 116.11, 258.03 | Yes | Yes (Cop SUSPEND, Elq CERTIFY) | PINNED: Sec 6.1 + closed-archive `F2` (+1.723 obs vs 0.000/-0.049/-0.014 rivals); elevation confounding (36.10 kPa) |
| 14 | Step 3: Trimmed-mean/IQR `|z|>=3.0`, Huber/norm-TrimSD `|z|>=4.0`, `LOO-Med/MAD` `|z|>=3.5` | Box valid route 5 | All 3: Huasco 262.08, Taltal 75.85 (all 7 sites inside bands) | No (0/7) | No | Admissible valid routes |
| 15 | Step 3: CUSUM `(1.5, 5.5)` & alternative `[-10, +6]` onset window | Box valid route 6 | CUSUM: Hua 276.85, Tal 74.11; `[-10,+6]`: Hua 270.82, Tal 79.93 | No (0/7) | No | Admissible valid routes |
| 16 | Step 3: Quiet mask variants (closed `[-10, +22]`, unmasked MAD) & `|z|>=4.0` | Choice points (mask/threshold) | Closed: Hua 266.66, Tal 75.85; Unmasked: 266.24, 75.85; `z>=4.0`: 269.98, 75.85 | No (0/7) | No | Admissible valid routes |
| 17 | Step 3: Non-robust synoptic strippers (`PCA-1/MAD`, `Cross-obs Mean/MAD`) | Choice point (non-robust) | PCA1: Hua 254.80, Tal 75.85; Mean: Hua 257.92, Tal 75.85 | Minor band edge (Hua -3.59/-0.47 h) | No | Inferior non-robust strippers (fault spikes contaminate mean; 3.5x noise disparity distorts PC1); call still unchanged |
| 18 | Step 3: **Alerted-only / Keep-single-alert** (run onset only on dual-alert episodes) | Strongest wrong rival | Huasco 156.62, Taltal 166.84 (total Hua 361.90, Tal 431.65) | Yes | Yes (Tal SUSPEND, Hua CERTIFY) | PINNED: Sec 5.2 ("whether recorded at one observatory or across multiple observatories... physically originated") + single-alert Taltal windows show 30-31 episodes with 10.0-15.3 sigma Huasco departures leading by median 4.0 h (single-alert lag-3 CCF diff `+0.3285`) |
| 19 | Step 3: Peak residual / Earliest alert / Raw alert sums / Blind smaller-peak | Box wrong 1-2 / notes | Peak: Hua 64.48, Tal 252.78; Early: 67.81, 249.68; Raw: 180.13, 252.78; SmallPk: 180.13, 144.92 | Yes | Yes | PINNED: Sec 5.2 (no double-counting, physical origin), Sec 6.1 + `F3` (+0.229 obs, +0.190 gold vs -0.190/0.000 rivals) |
| 20 | Scope / Combine: Include distractors, omit `420.0` equality boundary, round early | Choice points (who counts / constants) | Distractors outside optical scope; nearest total to 420.0 is 476.10 (+56.10 h); rounding order max diff 0.01 h | No | No | PINNED: Sec 1.2 (exclude geomagnetic & seismic), Sec 2.1 (`>= 420.0` unweighted sum), Sec 6.2 (unrounded calculations) |

### B.3 Convention Check

Every deciding rule was checked both ways against the prompt and shipped documents:
- **Network perimeter & excluded geophysical files**: Stated (`AURCC-ACC-2627` Sections 1.1 and 1.2).
- **Unweighted sum, 420.0 h/yr ceiling, SUSPEND/CERTIFY rule**: Stated (`AURCC-ACC-2627` Section 2.1).
- **Archive conformance (dedup on natural IDs, mixed dates, `hPa -> kPa`, mount continuity)**: Stated (`AURCC-ACC-2627` Section 2.2 and `AURCC_Audit_Transmittal_Nov2026.docx`).
- **True long-run OOT daylight fraction x 2027/28 daylight hours**: Stated (Section 3.1) and forced by `F1 = +1.929` (Section 6.1).
- **Sum over Q1 to Q4 and 20 active enclosures, +0.25 yr/quarter housing age, 5-yr quarterly climatology**: Stated (Sections 4.1 and 4.2) and forced by `F2 = +1.723` and 36.10 kPa elevation gradient (Section 6.1).
- **Annual average 2022 to 2026 originated hours x 2027/28 duty ratio, every logged episode (single- or multi-alert) attributed strictly once to physical origin**: Stated (Sections 5.1 and 5.2) and forced by `F3 = +0.229` and single-alert lag-3 CCF `+0.3285` (Section 6.1).
- Zero unstated or contradicted deciding conventions exist.

### B.4 Prompt-Instruction Replay and Literal Population Check

1. *"How many AURCC solar radiometry observatories need Class-A certification suspended for the 2027/28 season, and which ones are they?"* -> Author answers literally: **4 observatories** (`Atacama Crest`, `Pampa Salar`, `Elqui Ridge`, `Huasco Bench`) suspended, **3** (`Vallenar Basin`, `Taltal Bluff`, `Copiapo Mesa`) certified. Exact match.
2. *"For each observatory, estimate expected 2027/28 annual out-of-tolerance hours by subsystem under the accreditation terms."* -> Author estimates all 7 observatories x 3 optical subsystems defined in `AURCC-ACC-2627` Sections 3 to 5, excluding geophysical series per Section 1.2. Exact match.
3. *"The accreditation registry requires a CSV of observatory totals and certification status, backed by an Excel workbook for metrology verification. The lead auditor needs a short PowerPoint deck laying out the suspension calls and site-level burden."* -> All three requested deliverables match Section 6.2 and are reconciled to one unrounded figure set.
4. **Literal population check**: Evaluating the literally named populations (all 7 AURCC observatories, 1,825 non-leap archive days 2022 to 2026, all 140 active enclosures in `purge_operating_roster.csv`, all 322 unique episodes in `spectral_alert_events.csv`) produces the exact golden figures and the identical 4-SUSPEND / 3-CERTIFY call.

### B.5 Full Cartesian Variant Sweep and Margin Analysis

Running the complete Cartesian product from raw conformed files in Python (`python3 -I`):

- **Core `4 x 4 x 6 = 96` Cartesian grid** (Step 1: Palm MMPP, Conditional MMPP, Seasonal MMPP, MAP MMPP; Step 2: Gamma GLM, Log-OLS Duan, Cont-dP Gamma, ObsSlope Gamma; Step 3: Med/MAD `[-9,+10]`, TrimMean/IQR, Huber/norm-TrimSD, `LOO-Med/MAD`, CUSUM, `[-10,+6]`):
  - **Call flips**: **0 / 96**
  - **Minimum clearance from 420.0 h/yr**: **47.26 h** (using author L-BFGS-B Step 2; **47.23 h** using exact IRLS Step 2) at Huasco Bench (`467.26 h` / `467.23 h`, attained at Palm MMPP + Cont-dP/Duan + TrimMean/IQR).
  - **Per-site ranges, full spreads (`max - min`), and margin-to-spread ratios (exact IRLS Step 2)**:
    - Atacama Crest: `[732.81, 747.05]`, spread `14.24 h`, margin `+319.38 h`, ratio `22.43x`
    - Pampa Salar: `[518.60, 531.84]`, spread `13.24 h`, margin `+107.82 h`, ratio `8.14x`
    - Elqui Ridge: `[507.51, 518.64]`, spread `11.12 h`, margin `+97.10 h`, ratio `8.73x`
    - Huasco Bench: `[467.23, 482.47]`, spread `15.23 h`, margin `+55.99 h`, ratio `3.67x` (author L-BFGS-B: `[467.26, 482.58]`, full spread `15.32 h`, ratio `3.66x`; downside deviation `8.84 h`, `6.35x`)
    - Vallenar Basin: `[342.60, 347.09]`, spread `4.49 h`, margin `-76.57 h`, ratio `17.06x`
    - Taltal Bluff: `[335.18, 344.73]`, spread `9.55 h`, margin `-83.39 h`, ratio `8.73x`
    - Copiapo Mesa: `[326.73, 331.90]`, spread `5.17 h`, margin `-88.46 h`, ratio `17.10x`
- **Expanded `4 x 6 x 7 = 168` Cartesian grid** (adding `Enclosure-FE Gamma GLM`, `Enclosure-FE Log-OLS Duan`, and `PCA-1/MAD`):
  - **Call flips**: **0 / 168**
  - **Minimum clearance from 420.0 h/yr**: **39.54 h** at Huasco Bench (`459.54 h`, spread `22.92 h`, margin-to-spread `2.44x`).
- Every margin clears the 2.0x spread bar comfortably on both the 96-variant core grid (`3.66x`) and the 168-variant expanded grid (`2.44x`).

### B.6 Reproducibility, Seeds, Anomalies, and Giveaways

- **Randomness & optimization stability**: None of the three core estimators uses random sampling, bootstrap, or stochastic splits. All three are deterministic optimization/algebraic procedures. Multi-start BFGS/Nelder-Mead optimization on Step 1 MMPP converged to the exact same global MLE across independent starting initializations (max diff `< 4.3e-5 h` whenever initialized away from degenerate zero-rate boundaries; one blind single random start in Seed 303 hit a degenerate `lam01 -> 0` local trap, confirming standard multi-start or rate-scaled initialization is appropriate). Step 2 IRLS / Newton-Raphson converges uniquely (`max |diff| = 1.15e-14`) to the strictly convex global Gamma MLE. Step 3 is purely deterministic algebra.
- **Data anomalies**: Every anomaly (upload-retry duplicates across 6 files, mixed ISO/DD-MM-YYYY dates, mixed `hPa`/`kPa` pressure units, optical mount serial changes) has an explicit policy in `AURCC-ACC-2627` Section 2.2 and `AURCC_Audit_Transmittal_Nov2026.docx`, with zero conflicting duplicate payloads and zero nulls.
- **Giveaways & vocabulary scan**: Full scan across PDF, DOCX XML, and all 12 CSVs returned zero hits for method names (`MMPP`, `Palm`, `CUSUM`, `Duan`, `MAD`, `synoptic`, `polarity`, `F1`, `F2`, `F3`, `fault-suppressed`, `fault-accelerated`) and zero real hits for golden figures (only incidental floating-point digit substrings inside raw telemetry logs). Every decision/action vocabulary term (`SUSPEND`, `CERTIFY`, `420.0`, `broadband pyranometer`, `ventilated pyrheliometer`, `spectral-tracker`, `spectral irradiance`) is explicitly grounded in `AURCC_Accreditation_Terms_FY26_27.pdf`.

---

## Gates A to E Summary (House Supplement)

- **Gate A (Correctness & grain)**: PASS. Every table's grain is honored (continuous check event process, enclosure-quarter drift panel, weekly manifold SCADA barometry, hourly daylight spectral telemetry, episode-level alert registry). All 21 subsystem estimates, 7 totals, margins, and statuses derive cleanly from the raw files with zero misattribution.
- **Gate B (All decisive facts present & vocabulary grounded)**: PASS. All thresholds, schedules, active enclosure rosters, conformance rules, and exclusion rules sit directly in the 14 shipped files (verified via XML and layout extraction). Zero external dependencies.
- **Gate C (Uniquely forced, margin robust)**: PASS. Zero call flips across 96 core and 168 expanded variants; minimum clearance 47.26 h (core) and 39.54 h (expanded); margin-to-spread >= 3.66x (core) and >= 2.44x (expanded).
- **Gate D (Analytical difficulty, not semantic ambiguity)**: PASS. All competing answers arise from analytical modeling omissions (ignoring informative check intensity, ignoring local barometry/gauge polarity, or using naive peak/alert attribution) ruled out empirically by `F1`, `F2`, `F3`, not from prompt ambiguity.
- **Gate E (Prompt unambiguous on decision, open on method)**: PASS. The prompt demands one committed suspension count, named observatories, subsystem expectations by site, and three specified deliverables; `AURCC-ACC-2627` Section 6.1 leaves estimation methods open subject to empirical consistency with the 2022 to 2026 archives.

---

## Construction Tells and Independent-Steps Check

- **Independent-steps pairwise test**: PASS. The three steps draw on completely disjoint instrument streams and input tables (`pyranometer_check_events` + `solar_observing_calendar`; `enclosure_drift_quarterly` + `manifold_barometry_weekly` + `purge_operating_roster` + `instrument_mount_history`; `spectral_residuals_hourly` + `spectral_alert_events` + `spectral_duty_schedule`). Missing any one step changes zero figures in the other two steps yet flips the certification call (Section A.3 single-step drops), and parametric `+/-20%` perturbations of each step's effect preserve the identical 4-SUSPEND / 3-CERTIFY call (min margins: Step 1 `9.38 h` / `67.46 h`, Step 2 `38.07 h` / `54.22 h`, Step 3 `14.83 h` / `82.50 h`). No single sentence makes all three modeling chains routine.
- **Construction tells check**: PASS.
  - Step 1 state-dependent check intensity occurs across all 7 observatories (not only the deciding pair: Atacama `+0.365`, Copiapo `-0.398`, Elqui `+0.363`, Huasco `+0.182`, Pampa `+0.959`, Taltal `+0.287`, Vallenar `-0.970`).
  - Step 2 gauge-pressure polarity spans all 252 enclosures across all 7 sites with shuffled `enclosure_id` polarity ordering (15 to 21 transitions across 36 enclosures; 4 to 8 transitions on the 20-enclosure active roster) and realistic weekly barometry scatter (`within-enc weekly sd = 0.140 kPa`).
  - Step 3 upstream-to-downstream lag-3 propagation appears across 4 observatory pairs (`Atacama -> Vallenar` `+0.0431`, `Copiapo -> Pampa` `+0.0782`, `Elqui -> Vallenar` `+0.0820`, `Huasco -> Taltal` `+0.2293`), not exclusively on Huasco-Taltal.

---

## Confirmation of Pass 1 Repairs and Non-Blocking Notes

All verified Pass 2 checks pass cleanly:
1. `purge_operating_roster.csv` integrity confirmed: 140 unique site-matched enclosures (20 per site), shuffled polarity sequences across all 7 sites, 0 duplicates, 0 overflow, 0.0 composite-key vs enclosure-key divergence, and Enclosure-FE panel rival (both Gamma and Log-OLS Duan) sits cleanly inside all 7 Step 2 admissible bands with 0 call flips.
2. Full Cartesian sweep including `LOO-Med/MAD` and `[-10, +6]` confirmed: 0/96 core flips (min clearance `47.26 h` L-BFGS-B / `47.23 h` exact IRLS) and 0/168 expanded flips (min clearance `39.54 h`).
3. All 21 subsystem figures, all 7 totals, all 7 margins, all 7 statuses, all 3 falsification diagnostics (`F1, F2, F3`), and all claimed shortcuts reproduce cleanly from the 14 raw files.

**Fix**: `none` (ready for platform run). Optional non-blocking polish if the author ever revisits the written answer blocks:
- In `Combine` item 3, clarify that `8.84 h` (`6.35x`) is Huasco Bench's maximum downside deviation from the golden across the 96 variants, whereas the full 96-variant `max - min` range is `15.32 h` (`3.66x`, or `15.23 h` / `3.67x` under exact IRLS).
- In Step 2, note that exact converged IRLS Gamma MLE gives `246.59, 114.74, 265.03, 84.90, 101.24, 125.79, 140.13` (`-0.13%` to `-0.34%` vs default-`ftol` L-BFGS-B), well inside every Step 2 band.
- In Step 3.2, note that the quiet mask is the half-open slice `[-10, +22)` (closed `[-10, +22]` also lands cleanly inside all 7 bands).
