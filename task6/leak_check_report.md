# leak check, task6

**Verdict: REVIEW.** 12 files read, 94 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: calibrated, frontier, shortcut, missed, rigorous, golden, sentinel, commercial, conditional, day-level, reflex, generous, complete-case, one-fact, competing-risks, standard, cutoff, combined, day-hmm, target, discriminative, direct, binomial, duration-quartile, ignoring

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `CAA_BIO_2027_Reserve_Charter.pdf`: 4 of 25 stump-paragraph terms appear (sentinel, commercial, standard, direct); read whether the document names the move
- **REVIEW** `board_biosecurity_minutes_nov2026.docx`: 4 of 25 stump-paragraph terms appear (sentinel, commercial, standard, direct); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `CAA_BIO_2027_Reserve_Charter.pdf`: names 4 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No analytical estimation method is announced for any of the three biological-loss components (no mention of how to bridge sentinel qPCR to commercial three-channel screening, how to correct for partial/sequential visual bio-audits, or how to remove the expiring wellboat diversion exit). Only statutory scope, archive-conformance cleanup (`CAA_BIO_2027_Reserve_Charter.pdf` Section 1.2, echoed in `board_biosecurity_minutes_nov2026.docx` Item 3), forward 2027 mix-weighting strata (Sections 2.1 and 2.2), the composite burden/tier rule (Section 1.3), and a 2026 verification requirement (Section 3.1) are stated.
2. **Candidates already ranked.** none.
3. **A helper-only artifact.** none. All 12 files represent legitimate corporate, governance, operational, pathology, or monitoring records (including three unlabelled operational distractors). No README, data dictionary, or analyst-only helper file is present.
4. **An answer leak.** none. No prevalence rate, rejection rate, mortality probability, per-cage burden, tier assignment, or consortium reserve total appears in any document or workbook.
5. **A filed sentence read literally.** Charter Sections 1.1 to 1.3, 2.1 to 2.3, and Minutes Item 1 fix the seven-zone commercial scope (excluding the three sentinel stations), record conformance (crosswalk, primary-key deduplication, `TERMINAL_EXIT` filter, `APPROVED_2027` schedule), composite burden formula (`2.0 * Prevalence(%) + 1.0 * RejectionRate(/1,000) + 1.2 * MortalityProb(%)`), unrounded tier cuts (`< USD 75.00` USD 0.8M; `75.00 to < 125.00` USD 2.0M; `>= 125.00` USD 3.8M), consortium sum, 2027 mix-weighted estimands, and 31 December 2026 wellboat permit expiry.
6. **One thing.** none. Each of the three biological-loss components turns on distinct empirical statistical modeling rather than reading a field or following a stated formula.

### Realism and dates

Timeline and domain values are coherent for a mid-January 2027 Board submission following the 31 December 2026 archive closeout: Charter issued 19 November 2026 (effective 1 January 2027), committee minutes dated 26/27 November 2026, all 2024 to 2026 datasets closing on `2026-12-31`, clean `2024-04-01` ERP code transition, and plausible feed prices, FCRs, weather buoys, and wellboat charter day-rates. Zero impossible timestamps or template leftovers were found.

### REVIEW verdicts

- **REVIEW 1 (`CAA_BIO_2027_Reserve_Charter.pdf`, terms `sentinel, commercial, standard, direct`):** `harmless` (occur only in titles, tier labels, assay standard phrasing, and commercial-vs-sentinel scope distinction; none names any analytical move).
- **REVIEW 2 (`board_biosecurity_minutes_nov2026.docx`, terms `sentinel, commercial, standard, direct`):** `harmless` (occur only in chair title, ordinary description of commercial screenings, and sentinel research funding scope; no method named).
- **REVIEW 3 (`CAA_BIO_2027_Reserve_Charter.pdf`, zone codes beside numbers):** `harmless` (zone codes appear only once in Section 1.1 scope list; all thresholds in Section 1.3 are universal policy cuts with zero zone rankings).

**Overall verdict: `CLEAN`**
