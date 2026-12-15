# leak check, task4

**Verdict: REVIEW.** 12 files read, 24 golden figures and 1 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, causal, sample, calibration, streams, lambda, leaves, graded, sub-models, matrix, arch-lm, subsample, toeplitz, mixedlm, section, result, reflex, stream, submodel, non-causal, invariance, pooled, likelihood, short-memory, static

## 1 file names (REVIEW 1)
- **REVIEW** `sla_governance_correspondence_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `predictive_risk_governance_standard_PRG-2027.pdf`: golden figure 3.2 appears: ...calation trigger threshold of 12.5 index points. 3.2 Population Common-Mode Factor Variance (lam1_pop...
- **REVIEW** `prior_cycle_model_review_2025.pdf`: golden figure 3.2 appears: ...scheduled ahead of high-exposure review periods. 3.2 Ensemble Scale and Sub-Model Diversity By year-en...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `predictive_risk_governance_standard_PRG-2027.pdf`: 9 of 25 stump-paragraph terms appear (sample, calibration, streams, lambda, sub-models, section); read whether the document names the move
- **REVIEW** `prior_cycle_model_review_2025.pdf`: 5 of 25 stump-paragraph terms appear (calibration, streams, sub-models, section, stream); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No file names a specific statistical model, estimator, or debiasing/extrapolation formula, while `predictive_risk_governance_standard_PRG-2027.pdf` states general model-selection governance criteria, component independence, archive-conforming/settlement rules, and the checkpoint envelope combination formula (with the v4.1.0 scaling factor in `telemetry_release_changelog_2024_2026.json` and schedule/v4.1.0 confirmation in `sla_governance_correspondence_2026.txt`):
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§1.3): `"Where alternative statistical estimators can be formulated for an unobserved forward risk quantity, governance approval requires the estimator whose structural assumptions are corroborated by the empirical diagnostics, likelihood comparisons, and out-of-regime consistency properties of the underlying operating archive. Specifications whose diagnostic residuals or sub-sample invariance properties contradict the observed data are rejected in favour of empirically consistent specifications."`
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§2.1–2.3): `"Short-horizon surge assessments span the complete four-year operating archive from January 1, 2023 00:00 UTC through December 31, 2026 18:00 UTC (5,844 consecutive six-hour operating windows). Prior telemetry tables archived under legacy milli-index scaling are conformed to base index points in accordance with the platform engineering release changelog (release v4.1.0 effective January 1, 2025 00:00 UTC) and ordered chronologically by operating window."`; `"Provisional extraction records emitted prior to overnight verification are superseded by finalized settlement records bearing the same calibration run identifier, yielding 700 finalized calibration windows for valuation."`; `"For any stream and operating day carrying a restated settlement vintage following upstream feed reconciliation, the restated settlement supersedes the preliminary vintage, yielding 21,600 finalized stream-day baseline forecast error observations measured in Deviation Units (DU)."`
   - `telemetry_release_changelog_2024_2026.json` (`v4.1.0`, `unit_conversion_impact`): `"Readings archived in surge_telemetry_v1 (through 2024-12-31T18:00:00Z) are stored at 1000x base scale (milli-index units); divide v1 values by 1000.0 to conform with surge_telemetry_v2 base index points."`
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§3.4 & §4.1): `"E_h = (1 + delta_h * (Q95_72h / 10)) * sqrt((w_h^2) * Lambda3_pop + (s_h * sigma_cum(H_h))^2)"`; `"the three component valuations (72-hour conditional surge tail, 595-sub-model population common-mode variance, and multi-horizon cumulative baseline drift volatility) are estimated independently from their respective operational archives and assembled only at the final checkpoint envelope evaluation stage. Any stochastic simulation step employed for predictive tail quantiles discloses its reproducible simulation settings and demonstrates stability across independent simulation draws."`
   - `sla_governance_correspondence_2026.txt` (lines 8 & 28): `"The ratified December sheet supersedes the Q3 draft for all four semi-annual SLA review checkpoints"`; `"The release changelog lists the exact cutover timestamp and conversion factor."`
2. **Candidates already ranked.** none (no file scores, evaluates `E_h` for, or classifies `H1_2027`, `H2_2027`, `H1_2028`, or `H2_2028` as `OVERRIDE`/`STANDARD`).
3. **A helper-only artifact.** none (every file in `target/` serves an organisational governance, operational archive, engineering changelog, internal coordination, or product/UI logging purpose).
4. **An answer leak.** none (`prior_cycle_model_review_2025.pdf` Table 1 reports only historical FY2025 unconditional descriptive realizations — window counts, mean, single-window 95th percentile, peak, MAD, RMSE, single-day drift dispersion — and explicitly places forward ceilings and overrides outside scope).
5. **A filed sentence read literally.**
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§1.2): `"All forward predictive risk components for the 2027-2028 governance cycle are evaluated as of December 31, 2026 18:00 UTC. Every quantitative assessment draws on the complete historical telemetry and finalized settlement archives available through that operating timestamp."` -> Literal result: fixes the conditioning timestamp (`2026-12-31T18:00:00Z`) and full historical archive coverage.
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§2.1–2.3) + `telemetry_release_changelog_2024_2026.json` (`v4.1.0`): fixes exact clean populations — 5,844 chronologically ordered 6-hour windows (`v1 / 1000.0` union `v2`), 700 `FINAL` calibration runs × 595 active sub-models (dropping 14 `PROVISIONAL` rows), and 21,600 settled stream-days (`V1_FINAL` and `V2_RESTATED`, dropping superseded `V1_PRELIM` rows) across 120 streams × 180 operating days.
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§3.1): `"Conditional on the platform surge state realized at December 31, 2026 18:00 UTC, Q95_72h is defined as the 95th percentile of the maximum six-hourly surge index attained over the subsequent 12 consecutive six-hour windows (72 hours), expressed in base index points. The conditional escalation probability P_esc is defined as the percentage probability that this 72-hour maximum surge index strictly exceeds the platform escalation trigger threshold of 12.5 index points."` -> Literal result: pins the 12-window forward maximum estimand, strict `> 12.5` threshold, and percentage-point scale.
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§3.2): `"For the 595-by-595 population error covariance Sigma of daily sub-model calibration deviations, lam1_pop is defined as the largest eigenvalue of the total population covariance Sigma (that is, total population error variance along the leading common-mode principal axis, inclusive of the idiosyncratic diagonal noise variance along that axis, in DU^2). Lambda3_pop is defined as the sum of the top 3 largest eigenvalues of the total population covariance Sigma (in DU^2)."` -> Literal result: pins `lam1_pop` and `Lambda3_pop` unambiguously as the leading eigenvalue and sum of the top 3 eigenvalues of the *total* population covariance matrix $\Sigma$ (inclusive of idiosyncratic diagonal noise variance along those axes), not raw sample eigenvalues and not noise-subtracted loadings.
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§3.3): `"For any checkpoint evaluation horizon of H consecutive operating days (180, 365, 545, or 730 operating days), sigma_cum(H) is defined as the standard deviation (in Deviation Units, DU) of the cumulative sum of daily baseline forecast errors over H consecutive operating days for a representative active workload stream."` -> Literal result: fixes horizons (`180`, `365`, `545`, `730` operating days) and the single-representative-stream cumulative-sum SD.
   - `predictive_risk_governance_standard_PRG-2027.pdf` (§3.4 & §4.2): `"Authoritative schedule parameters and reserve ceilings are governed solely by the December 16, 2026 board-ratified schedule (Board_Ratified_Dec2026), which supersedes the September 2026 provisional planning draft."`; `"A checkpoint requires an SLA Reserve Override (OVERRIDE) whenever its evaluated Predictive Stress Envelope satisfies E_h >= C_h"`; `"Envelope evaluations are computed from unrounded component estimates before comparing E_h against C_h."` -> Literal result: fixes the ratified parameter sheet, exact non-additive formula, unrounded intermediate evaluation, and inclusive `>=` override classification rule.
6. **One thing.** none — there is no single file, sentence, column, or planted pattern that makes the core asks routine. Reading `PRG-2027`, the changelog, and the correspondence settles data preparation and the envelope formula, while all three predictive risk components remain genuinely analytical:
   - **Data preparation & schedule selection:** turns on reading stated authority rules, unit scaling (`v1 / 1000.0`), and status/vintage flags (`FINAL`, `V2_RESTATED`, `Board_Ratified_Dec2026`).
   - **72-hour conditional surge peak (`Q95_72h`) and escalation probability (`P_esc`):** turns on empirical time-series diagnosis and conditional multi-step maximum tail modeling over the 5,844-window surge archive (no model family or estimator stated).
   - **Population common-mode variance (`lam1_pop`, `Lambda3_pop`):** turns on high-dimensional covariance/spectral inference across `p = 595` sub-models and `n = 700` runs ($p/n = 0.85$), where naive sample eigenvalues are structurally biased (no debiasing estimator stated).
   - **12-month (365-day) and 24-month (730-day) cumulative baseline drift volatility (plus 180- and 545-day horizons):** turns on longitudinal serial-dependence / multi-horizon variance-scaling analysis to extrapolate beyond the 180-day observed length of every stream (no scaling law or estimator stated).
   - **Checkpoint stress envelopes (`E_h`) and override recommendations (`OVERRIDE`/`STANDARD`):** assembling `E_h` and checking `E_h >= C_h` follows a stated procedure (`PRG-2027` §3.4 & §4.2), but the resulting envelopes and override classifications depend directly on the three upstream analytical estimates above.

### Realism and dates

none — all dates, metadata timestamps, calendars, and cross-file references are internally consistent and on or before the December 31, 2026 18:00 UTC valuation window (`horizon_exposure_schedule_2027_2028.xlsx` modified `2026-12-16 17:42` on the QRC ratification day; `submodel_registry_2026.xlsx` modified `2026-12-31 15:20` after the final overnight `Calibration_Calendar` stamp `2026-12-31T06:09:42Z`, with all 595 `commission_date`s in 2021–2023 prior to the 2024-01-04 first run and Canadian Christmas/Boxing Day/New Year's holidays respected; `workload_stream_registry_2026.json` `as_of_utc` `2026-12-31T16:48:21Z` after the latest stream end date `2026-12-30`; `surge_telemetry_v2` final window `2026-12-31T18:00:00Z` ingested `18:03:54Z`; `v3.9.2` changelog matches `REAL` milli-index storage; `ab_console_latency_experiment_2026.tsv` uses 2026-appropriate browser versions `Chromium-146`/`Edge-146`/`Firefox-148`/`Safari-19` with chronologically ordered `experiment_id`s; `prior_cycle_model_review_2025.pdf`'s 234 FY2025 runs match `Calibration_Calendar` rows `R238`–`R471`).

### REVIEW verdicts

- **`sla_governance_correspondence_2026.txt` — `harmless`.** Internal three-email operational thread (Thu Dec 17 – Mon Dec 21, 2026) between Platform Reliability Engineering and Governance Operations coordinating QRC schedule ratification, PRG-2027 publication, confirmation with Deborah Cox on pre-2025 v4.1.0 milli-index archive immutability, and timing of the Dec 31 18:00 UTC extract cut. Leaks no estimation method, model family, or answer.
- **`predictive_risk_governance_standard_PRG-2027.pdf` — `harmless`.** Organisation's formal Quantitative Risk Governance Standard (`PRG-2027-REV1`, effective Dec 18, 2026) defining archive authority, estimands, envelope formula, ratified ceilings, override threshold, and reporting precision. Names no statistical estimation method or model family. Section heading numbers such as `3.2` (in sequence `1.1`–`1.3`, `2.1`–`2.3`, `3.1`–`3.4`, `4.1`–`4.3`) are standard structural section numbers, not data or answer leaks.
- **`prior_cycle_model_review_2025.pdf` — `harmless`.** Quantitative Methodology Group's historical FY2025 retrospective operating review (`QMG-REV-2025-04`, issued Feb 12, 2026) documenting realized FY2025 descriptive metrics and production sub-model family inventory (`StateSpace-Kalman`, `GradientBoost-Quantile`, `Spline-Additive`, `Dynamic-Factor`, `Copula-Margin`, `Bayesian-Regime`). Names no estimation method for the prompt's quantities and explicitly excludes forward ceilings/overrides. Section heading numbers such as `3.2` (in sequence `3.1`, `3.2`, `3.3`) are standard structural section numbers, not data or answer leaks.
