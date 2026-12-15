# leak check, task4

**Verdict: REVIEW.** 12 files read, 18 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, copula, logistic, signature, gaussian, student-t, sub-asymptotic, dependence, stress, invariance, rigorous, empirical, cohort, spread, statistical, telemetry, structural, counts, ledford-tawn, bic-winning, one-step, result, shortcut, golden, reflex

## 1 file names (REVIEW 2)
- **REVIEW** `governance_correspondence_dec2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data
- **REVIEW** `rase4_deployment_notes_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `governance_correspondence_dec2026.txt`: candidate 'Stichting Rijnwaard Statistiek' sits beside decision vocabulary: ...denominator before archive seal? Best regards, Finn Coolen Chair, Monitoring Governance Stichting Rijnwaard Statistiek, Utrecht ------------------------------------------------------------------------ From:...

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `MRS-2027_monitoring_rule_standard.pdf`: 11 of 25 stump-paragraph terms appear (logistic, signature, stress, empirical, cohort, spread); read whether the document names the move
- **REVIEW** `rase4_deployment_notes_2026.txt`: 3 of 25 stump-paragraph terms appear (signature, stress, telemetry); read whether the document names the move
- **REVIEW** `rase4_retrospective_review_2025.pdf`: 4 of 25 stump-paragraph terms appear (signature, stress, statistical, telemetry); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `MRS-2027_monitoring_rule_standard.pdf`: names 3 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `monitoring_dial_schedule_2027.xlsx`: 1 ISO dates after 2026-12-31, e.g. 2027-01-01

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 2)
- **REVIEW** `MRS-2027_monitoring_rule_standard.pdf`: names 6 column(s) of the data files verbatim (VEL_SIG_01, as_of_date, eval_id, extracted_utc, label_y, scoring_status): confirm it is the organisation's own record and not a note written for the analyst
- **REVIEW** `rase4_deployment_notes_2026.txt`: names 4 column(s) of the data files verbatim (eval_id, extracted_utc, scoring_status, stream_mode): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

*(Pass 2 isolated `leak-reader` on `target.zip` MD5 `d65bff1ec87afd6a4e75f0ccd4a3d45e` and `prompt.txt` MD5 `552f5a2f8d03b175d930b99f46e94266`, 2026-12-15)*

### Questions 1 to 6

1. **A method or step announced.** No statistical estimation method or algorithm (for high-dimensional logistic parameter recovery, unseen-signature extrapolation, or bivariate upper-tail dependence estimation) is announced in any file. Governing populations, windows, conformation rules, comparisons, and the aggregation formula are pinned as WHAT clauses in `MRS-2027_monitoring_rule_standard.pdf` (Sections 1.2-1.3, 2.1-2.3, 3.4, 4.1-4.2) and corroborated operationally in `governance_correspondence_dec2026.txt`, `rase4_deployment_notes_2026.txt`, and `dual_channel_stress_telemetry.sqlite:schema_audit_log`.
2. **Candidates already ranked.** none (`MRS-2027_monitoring_rule_standard.pdf` Section 4.1 and `monitoring_dial_schedule_2027.xlsx` list only symmetric band/dial threshold cutoffs; no file scores, ranks, or selects among the bands or dials on 2027 data).
3. **A helper-only artifact.** none (every file serves an organisational purpose: policy standard, threshold schedule, governance email thread, engineering release changelog, 2025 retrospective operations review, deployed feature catalog, three telemetry archives plus legacy crosswalk, and two unlabelled operational distractors covering SLA latency and participant fee tiers).
4. **An answer leak.** none (no calibrated parameter estimate, unseen-signature forecast, breach count, `I_sys` value, or winning band/dial appears in any shipped file).
5. **A filed sentence read literally.**
   - `MRS-2027_monitoring_rule_standard.pdf` Sections 2.1 and 3.1: fixes the deduplicated `SETTLED_LABELLED` population (latest `extracted_utc` per `eval_id`, excluding `PROVISIONAL_BENCH`), full 544-predictor logistic model specification, population estimands `beta_1` (`VEL_SIG_01`) and `gamma = sqrt(Var(X^T beta))`, and `Gate_Cls = beta_1 * gamma`, leaving the estimator open.
   - `MRS-2027_monitoring_rule_standard.pdf` Sections 2.2 and 3.2: fixes the `n = 30,000` `PRODUCTION`-only canonicalized population via `signature_crosswalk_2026.tsv`, defines strictly previously unseen counts `U(2.0)` and `U(3.0)` over `60,000` and `90,000` future events, and sets `Gate_Nov = U(3.0)`.
   - `MRS-2027_monitoring_rule_standard.pdf` Sections 2.3 and 3.3 (paired with `schema_audit_log` `CHG-2026-01`): divides `stress_2025_v1` `bp100` columns by `100.0` prior to pooling with `stress_2026_v2` (60,000 windows), and pins `eta` and `E_dual = Gate_Tail = 1,000,000 * P(U > 0.9998, V > 0.9998)`.
   - `MRS-2027_monitoring_rule_standard.pdf` Sections 1.3 and 4.1-4.2: fixes `Ratified_Dec2026` cutoffs, inclusive lower band intervals `[L1, L2)` / `[L2, inf)`, unrounded `I_sys`, and post-classification display rounding.
6. **One thing.** none (no single file, sentence, column, or planted pattern settles the prompt). Once conformed per stated governance rules, each of the three pillars (`beta_1` and `gamma` in `p = 544` logistic regression; `U(2.0)` and `U(3.0)` unseen-species extrapolation at `t = 2.0, 3.0`; upper-tail scaling `eta` and `E_dual` at `p* = 0.0002`) turns genuinely on statistical analysis.

### Realism and dates

- **Consistent:** All 2026 weekdays match the real calendar (`Fri, 18 Dec 2026`, `Mon, 21 Dec 2026` with Utrecht CET `+0100`; `19 March 2026`, `2026-05-14`, `2026-12-31`; Sunday `2026-01-18 06:00 UTC` cutover). Archive timestamps close cleanly on or before `2026-12-31 23:59 UTC`; 2025 quarterly batch/escalation sums reconcile exactly (`418,400` batches, `16,920` escalations); PDFs are clean with realistic non-unit ID increments and no template leftovers.
- **Minor non-leaking polish observations:** One shadow-mirror row appears 58m before the 02:30 UTC v4.2.2 changelog entry; a few `PROVISIONAL_BENCH` rows carry timestamps 1-2 hours after the 18:40 UTC v4.3.2 log entry; `RW-XXXXXX` codes are described as 8-character (8 alphanumeric characters, 9 with hyphen); sampled `feature_registry_2026.json` catalog dates for indices >380 sit in 2024-2025; 2025 retrospective review references `MRS-2027` code early. Zero leaks or blocking defects.

### REVIEW verdicts

1. **Sweep 1 (`governance_correspondence_dec2026.txt`):** `harmless` (authentic two-email governance thread confirming `Ratified_Dec2026`, `1,000,000` windows, and `2.0x`/`3.0x` staging volumes; does not describe schemas or methods).
2. **Sweep 1 (`rase4_deployment_notes_2026.txt`):** `harmless` (authentic engineering changelog `v4.1.0..v4.3.2` mixing unrelated platform operations with archive cutovers).
3. **Sweep 3 (`governance_correspondence_dec2026.txt`):** `harmless` (no band/dial candidate labels or estimated figures; decision wording refers strictly to schedule/volume governance parameters).
4. **Sweep 4 (`MRS-2027_monitoring_rule_standard.pdf`, `rase4_deployment_notes_2026.txt`, `rase4_retrospective_review_2025.pdf`, ruled by main thread per `leak-check` protocol):** `harmless` (flagged terms are generic domain nouns `logistic`, `signature`, `stress`, `empirical`, `cohort`, `spread`, `telemetry`, `statistical`; no estimation method, theorem, or move is named).
5. **Sweep 6 (`MRS-2027_monitoring_rule_standard.pdf`):** `harmless` (Section 4.1 displays symmetric band/dial policy thresholds without scoring or ranking candidates on 2027 data).
6. **Sweep 9 (`monitoring_dial_schedule_2027.xlsx`):** `harmless` (single post-2026 date is `rollout_effective_date = 2027-01-01`).
7. **Sweep 12 (`MRS-2027_monitoring_rule_standard.pdf`):** `harmless` (citing verbatim archive fields inside the binding standard is ordinary institutional specification practice).
8. **Sweep 12 (`rase4_deployment_notes_2026.txt`):** `harmless` (naming fields affected by code releases is standard engineering changelog traceability).
