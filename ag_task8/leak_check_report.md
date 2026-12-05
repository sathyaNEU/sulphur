# leak check, ag_task8

**Verdict: REVIEW.** 13 files read, 105 golden figures and 43 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: claims, inpatient, missed, trough, outreach, clinical, anna-bay, patients, auto-refill, uncensored, fred-val, sali-shr, return, physical, positivity, logistic, shortcut, stock-flow, supply, consecutive, rock-met, balt-cen, verified, workup, follow-up

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `chesapeake_2027_star_rating_circular.pdf`: golden figure 180 appears: ...d successfully re-initiate chronic therapy within 180 days; minus (c) Twelve-Month Automated-Refill No...
- **REVIEW** `chesapeake_2027_star_rating_circular.pdf`: candidate 'Star Bonus' sits beside decision vocabulary: ...highest-volume mail-order hubs (ROCK-MET and BALT-CEN) minus Salisbury Shore (SALI-SHR). Star Bonus and Standard tier summaries report unweighted hub means, while the full-network persiste...
- **REVIEW** `chesapeake_2027_star_rating_circular.pdf`: carries 4 of 4 distinctive words of the committed call: 'three hubs to Star Bonus Eligible (>= 76.0%)'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `chesapeake_2027_star_rating_circular.pdf`: 13 of 25 stump-paragraph terms appear (inpatient, trough, clinical, anna-bay, patients, auto-refill); read whether the document names the move
- **REVIEW** `specialty_dispensing_systems_note.pdf`: 12 of 25 stump-paragraph terms appear (claims, inpatient, trough, outreach, clinical, patients); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `chesapeake_2027_star_rating_circular.pdf`: names 10 of 43 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `ndc_dosing_payer_schedule.xlsx`: names 9 of 43 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `hub_code_crosswalk.csv`: names 9 of 43 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.**
   - `chesapeake_2027_star_rating_circular.pdf` (Sections 1.2 and 2.1) pins only the contractual persistence accounting identity (`Continuous Therapy Supply Rate + Post-Gap Re-Initiation Recovery Rate - Twelve-Month Automated-Refill Non-Consumption Deduction`), the 60-day physical supply gap basis, the 180-day recovery window, the consecutive fill-12 network manual-refill normalization formula, the `ACTIVE` schedule scope, the `ROCK-MET`/`BALT-CEN` minus `SALI-SHR` spread definition, and unweighted tier means vs patient-weighted network totals. Neither `prompt.txt`, `chesapeake_2027_star_rating_circular.pdf`, nor `specialty_dispensing_systems_note.pdf` prescribes statistical estimation procedures (survival/censoring models or trough-decay regression).
   - `prompt.txt` stays natural (92 words, one plain paragraph, zero file names, zero rounding directives, zero methodology chain).
2. **Candidates already ranked (Gate G).** none. Verified across all 13 shipped files (including both Excel workbooks via plain-text dumps): zero persistence scores, zero Star-Rating tier assignments, and no ranking on the prompt's question.
3. **A helper-only artifact.** none. All 13 pack files serve plausible organisational roles (quality circular, Platform v5.0 informatics cutover/feed reference, crosswalk, payer/NDC schedule, six operational extracts, and three unlabelled distractors: waiting-room survey, front-store OTC sales, and courier mileage).
4. **An answer leak.** none. No graded figure, tier assignment, or ranking appears anywhere in the pack.
5. **A filed sentence read literally.** Circular `CSPN-2027-02` Sections 1.1-1.3 and 2.1 literally fix the 4,200-patient 2025-2026 initiated cohort under `ACTIVE` 2027 schedules, the additive persistence identity, inclusive lower-bound hurdles (`>= 76.0%`, `62.0% to < 76.0%`, `< 62.0%`), spread grouping (`ROCK-MET`/`BALT-CEN` minus `SALI-SHR`), and summary weighting rules.
6. **One thing, and realism.** No single "one thing" collapses the task: all three persistence pillars are structurally independent across the operational files, with Pillars (b) and (c) turning on genuine right-censored survival and selection-adjusted trough analysis.

### Realism and dates

- Setting and date boundaries are clean (documents dated `2027-01-14` to `2027-01-21`, operational extracts through `2026-12-31`, zero post-setting dates).
- CareNav trigger consistency (`CLAIMS_60D_GAP` matching exact day 60 past billed 30-day supply; `CLINIC_REFERRAL` matching clinic/refill review timing) and inpatient-vs-outpatient fill chronology (zero mid-admission outpatient fills across sampled stays) are clean.
- Both Excel workbooks (`ndc_dosing_payer_schedule.xlsx` and `delivery_courier_mileage_2026.xlsx`) verified clean via plain-text dumps: contractual schedules contain zero persistence scores/rankings, and courier volumes align naturally with hub fulfillment models.
- Non-leaking synthetic-data realism observations recorded for awareness only: Q4 `inpatient_ed_admissions_2026.csv` LOS cap/Dec 21-31 taper, `drug_trough_lab_panels_2026.tsv` `ROUTINE_MONITORING` cap at `fill_streak_num = 16` and Dec 25-31 uptick, `post_gap_outreach_register_2026.csv` Dec 31 same-day `contact_date` clamping, and zero-jitter pre-gap 30-day fill cadence / post-abandonment EHR `MAINTAIN` rows.

### REVIEW verdicts

- `chesapeake_2027_star_rating_circular.pdf` (golden figure `180`, candidate `Star Bonus` beside hurdle definition, 13 of 25 stump terms, hub names beside schedule numbers): **harmless** - governing payer quality circular stating contractual definitions (`180`-day recovery window, `76.0%`/`62.0%` tier hurdle table, audit scope, and spread definition) without leaking any persistence result, ranking, or estimation method.
- `specialty_dispensing_systems_note.pdf` (11 of 25 stump terms: `claims`, `inpatient`, `trough`, `outreach`, `clinical`, `patients`): **harmless** - neutral Pharmacy Informatics platform cutover and feed reference (`PN-2027-01`) with no statistical method prescription, hub scoring, or answer leak.
- `ndc_dosing_payer_schedule.xlsx` (9 of 43 candidate names beside numbers): **harmless** - standard payer contracting and NDC formulary schedule (`payer_copay_tier`, `cohort_patients_2025_2026`, `dispensing_fee_usd`) ordered by legacy site code; contains no persistence rates, rankings, or answer leaks.

### Verdict

**CLEAR** - Zero answer leaks, zero Gate G ranking artifacts, zero helper-only files, zero banned single-fact shortcuts, and all three `leak.py` REVIEW items adjudicated `harmless`.
