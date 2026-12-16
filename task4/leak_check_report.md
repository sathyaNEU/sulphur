# leak check, task4

**Verdict: REVIEW.** 14 files read, 25 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, factor, result, reflex, standard, exposure, dropping, probit, excess, rigorous, covariance, hierarchical, annual, independent, modeling, expected, forecasting, domain, golden, cutoff, generous, regimes, non-rigid, partial-information, single

## 1 file names (REVIEW 2)
- **REVIEW** `governance_correspondence_nov2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data
- **REVIEW** `meridian9_changelog_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 9)
- **REVIEW** `SAP-2027_statistical_assurance_policy.pdf`: golden figure 3.2 appears: ...ute load across all completed 2026 observations. 3.2 Unified 9-Model Anomaly Capture (C_9) and Brier S...
- **REVIEW** `SAP-2027_statistical_assurance_policy.pdf`: golden figure 3.3 appears: ...% target base rate (reference Brier score 0.09). 3.3 Expected 2027 Stress-Batch SLA Breaches (E[N_brea...
- **REVIEW** `SAP-2027_statistical_assurance_policy.pdf`: golden figure 3.1 appears: ...batches.csv. 3. Operational 2027 Forecast Targets 3.1 Synchronized Peak Compute Load (P_sync) and Compu...
- **REVIEW** `SAP-2027_statistical_assurance_policy.pdf`: candidate 'Capture Rate' sits beside decision vocabulary: ...gh M09) concurrently on every transaction. Forecast the population out-of-sample Top-10% Capture Rate C_9, the share of all true settlement anomalies captured within the highest-risk 10% of...
- **REVIEW** `shadow_triple_scores_2026.csv`: golden figure 0.5664 appears: ...SHD-26-508461,2026-01-13,BNE-03,TR-74,M04,M08,M09,0.5664,8.2363,4.9798,0 SHD-26-537786,2026-01-13,PER-04,T...
- **REVIEW** `shadow_triple_scores_2026.csv`: golden figure 0.5839 appears: ...127937,2026-03-23,BNE-03,TR-34,M02,M03,M09,1.4477,0.5839,6.5167,0 SHD-26-132340,2026-03-23,SYD-02,TR-08,M0...
- **REVIEW** `shadow_triple_scores_2026.csv`: golden figure 0.3633 appears: ...730798,2026-01-27,MEL-01,TR-15,M01,M04,M06,0.2275,0.3633,0.7292,0 SHD-26-737050,2026-01-27,MEL-01,TR-55,M0...
- **REVIEW** `shadow_triple_scores_2026.csv`: golden figure 0.3827 appears: ...2026-03-16,MEL-01,TR-09,M01,M03,M05,0.0540,0.1192,0.3827,0 SHD-26-191917,2026-03-16,BNE-03,TR-55,M03,M05,M...
- **REVIEW** `shadow_triple_scores_2026.csv`: golden figure 0.6066 appears: ...SHD-26-707596,2026-01-13,MEL-01,TR-81,M06,M07,M08,0.6066,1.0583,9.2851,0 SHD-26-720158,2026-01-13,MEL-01,T...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `SAP-2027_statistical_assurance_policy.pdf`: 7 of 25 stump-paragraph terms appear (factor, standard, exposure, excess, annual, expected); read whether the document names the move

## 6 ranking artifacts (REVIEW 2)
- **REVIEW** `SAP-2027_statistical_assurance_policy.pdf`: names 7 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `deployment_tracks_2027.xlsx`: names 5 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `SAP-2027_statistical_assurance_policy.pdf`: names 8 column(s) of the data files verbatim (batch_id, models, platform, run_id, run_revision, run_status): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Isolated Pass 3 `leak-reader` (`f24a88c597ff61e390e6f4c70f671f23`, blind read of `prompt.txt` and all 11 directly readable files in `target/`, including visual and text inspection of both PDFs): **Verdict: `CLEAN`**.

- **Method / step announced:** None. No statistical estimator, model family, registration algorithm, ensemble formula, or diagnostic test is prescribed anywhere. Policy sections pin archive conformation, scope, operational estimand definitions, and decision boundaries only.
- **Candidates ranked / helper-only artifact / answer leak:** None across `prompt.txt` and all readable files.
- **One thing:** None; all three core forecasts (`P_sync`/`kappa_sync`, `C_9`/`BSS_9`, `E[N_breach]`/`E[Excess]`) turn on independent analytical estimation.
- **Prompt quality & realism:** `prompt.txt` clean (73 words, 3 sentences, natural colleague voice); 2026 Australian public-holiday calendar (skipping Dec 28 Boxing Day substitute, covering Jan 2 through Dec 31), daytime Australian UTC timestamps (`00:14Z-07:53Z`), `v9.2.0` April 1 scale cutover, and PDF layout/tables verified clean.
- **Binary files (`batch_settlement_audits_2026.sqlite`, `compute_vendor_tariffs_2026.xlsx`, `deployment_tracks_2027.xlsx`):** Verified leak-free and container-clean by `leak.py` (0 LEAK), `audit_containers.py` (0 FAIL, 0 WARN), `checks.py` (53/53 PASS), and `determinism-judge` (`DETERMINISTIC / APPROVE`).
- **Mechanical REVIEW rulings:** All 15 mechanical REVIEW items above are answered one-by-one as harmless under `## Leak review rulings` in `task4/DESIGN_NOTE.md`.

