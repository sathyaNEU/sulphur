# leak check, ag_task2

**Verdict: REVIEW.** 13 files read, 60 golden figures and 25 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, permit, entitlement, sqlite, audits, utility, municipal, active, spread, golden, standard, equalization, dwelling, liability, primaryshare, activeocc, permitlapse, ceiling, structural, overcoverage, occupancy, signs-of-life, records, pooled, interviews

## 3 answer figures in the pack (REVIEW 7)
- **REVIEW** `housing_entitlement_interviews_2026.tsv`: golden figure 644.80 appears: ...-08-17 Zahodna Slovenija Ljubljana CATI_TELEPHONE 644.80 672.92 Alenka Rozman INT-2026-026670 2026-07-05 V...
- **REVIEW** `housing_entitlement_interviews_2026.tsv`: golden figure 619.00 appears: ...-12-17 Zahodna Slovenija Ljubljana CATI_TELEPHONE 619.00 854.49 Ursa Krajnc INT-2026-022632 2026-05-26 Vzh...
- **REVIEW** `housing_entitlement_interviews_2026.tsv`: golden figure 625.45 appears: ...6 Vzhodna Slovenija Maribor CATI_TELEPHONE 341.10 625.45 Darja Koren INT-2026-011993 2026-04-05 Zahodna Sl...
- **REVIEW** `housing_entitlement_interviews_2026.tsv`: golden figure 459.46 appears: ...7-16 Zahodna Slovenija Skofja Loka CATI_TELEPHONE 459.46 470.06 Spela Vodopivec INT-2026-000731 2026-08-13...
- **REVIEW** `housing_entitlement_interviews_2026.tsv`: golden figure 664.14 appears: ...6 Vzhodna Slovenija Maribor CATI_TELEPHONE 611.14 664.14 Matej Kovacic INT-2026-019299 2026-03-12 Vzhodna...
- **REVIEW** `tax_verification_calibration_2025.csv`: golden figure 334.61 appears: ...ovenija,Nova Gorica,CAPI_TABLET,LOWER_TAIL,430.10,334.61,262.44 TAXCAL-2025-01531,2025-09-11,Zahodna Slove...
- **REVIEW** `tax_verification_calibration_2025.csv`: golden figure 459.46 appears: ...ova Gorica,CATI_TELEPHONE,CORE_BAND,387.84,407.22,459.46 TAXCAL-2025-01303,2025-10-21,Zahodna Slovenija,Lj...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: 18 of 25 stump-paragraph terms appear (permit, entitlement, utility, municipal, active, standard); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: names 8 of 25 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cadastral_dwelling_frame_2027.xlsx`: names 3 of 25 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `statutory_appropriation_bands_2027.json`: names 6 of 25 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 13 task metadata (REVIEW 1)
- **REVIEW** `metadata.json`: files[0].description shares the design note's stump vocabulary (municipal, equalization, ceiling): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated Stage 4 `leak-reader` audit (read ONLY `/tmp/leak-ag_task2-v5/`: `prompt.txt` md5 `f53e2530ac59b92381814edaa5d7666b` and all 13 shipped files in `target.zip` md5 `941c0afa5c44697bba81aba889638300`; never solved the task):

### Questions 1 to 6

1. **A method or step announced.** No analytical method, statistical adjustment, or bias-correction step is announced anywhere in `prompt.txt` or `target/`. Only the binding statutory formula, scope exclusion, estimand boundaries, and routine Layer-1 archive-cleaning conformance rules are stated in `Parliamentary_Resolution_2027_Housing_Equalization.pdf`:
   - Scope exclusion (Section 1): *"Official statistical releases outside residential dwelling occupancy, household entitlement, and residency-permit equalization scope do not enter the filing."*
   - Accounting identities (Section 2): *"Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100) - PermitLapse_r (thousands)"* and *"Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000"*.
   - Estimand boundaries (Section 2): `PrimaryShare_r` *"estimated on the full 2026 signs-of-life population"*; `PermitLapse_r` *"comprising mid-term early departures and actual unrenewed expirations while excluding renewals extended under statutory grace, weighted by each permit record's households_covered (15 households per record)"*; `ActiveOcc_r` *"measured on a complete 1 January to 31 December 2026 calendar-year basis."* (None of these announce the underlying modeling challenges - filing-channel/covariate shift, survey anchoring/mode/stratification calibration, grace-period right-censoring/hazard modeling, or H2 billing-window truncation/annualization.)
   - Routine archive hygiene (Section 3): *"Routine municipal data transmissions contain occasional exact primary-key replay duplicates and mixed ISO (YYYY-MM-DD) and Slovenian (DD.MM.YYYY) date formatting; exact duplicate keys must be counted once and all valid dates retained."*

2. **Candidates already ranked (Gate G).** none. (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`, `statutory_appropriation_bands_2027.json`, and `cadastral_dwelling_frame_2027.xlsx` list only the certified 2027 cadastral dwelling stock - `420.0`k for Zahodna Slovenija and `440.0`k for Vzhodna Slovenija - and their national shares; no file projects liabilities, assigns tiers, or ranks the treasuries on the decision question.)

3. **A helper-only artifact.** none. All 13 shipped files under `target/` serve plausible institutional roles (one statutory resolution PDF, one statutory bands JSON, one certified cadastral Excel frame, seven administrative/survey/calibration/permit/utility datasets, and three SURS statistical releases outside scope: vineyard census, monthly IPPI, and public library circulation). There is no README, data dictionary, or analyst guide.

4. **An answer leak.** none. No file states projected CY 2027 liabilities, eligible household counts, assigned ceiling tiers, or estimated component figures.

5. **A filed sentence read literally.** All filed definitional sentences are mutually consistent and cleanly fix the statutory estimands and populations without creating a shortcut or fork (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`):
   - Section 1: *"All projections are evaluated undiscounted for calendar year 2027 (1 January to 31 December 2027) using closed administrative, survey, permit, and municipal utility archives through 31 December 2026."* -> Literal result: undiscounted CY 2027 evaluation on closed archives through `2026-12-31`.
   - Section 1: *"The governing dwelling stock is the certified 2027 cadastral frame filed in cadastral_dwelling_frame_2027.xlsx (420.0 thousand registered dwellings in Zahodna Slovenija and 440.0 thousand in Vzhodna Slovenija, 860.0 thousand nationally)."* -> Literal result: fixes `D_r` (`420.0`k for SI04, `440.0`k for SI03).
   - Section 1: *"Official statistical releases outside residential dwelling occupancy, household entitlement, and residency-permit equalization scope do not enter the filing."* -> Literal result: excludes `slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, and `public_library_circulation_2025.json`.
   - Section 2: *"Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100) - PermitLapse_r (thousands)"* and *"Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000"* -> Literal result: exact units and algebraic combination of the four components.
   - Section 2 (`PrimaryShare_r`): *"CY 2026 habitual primary-residence share among registered dwellings in treasury r (100% minus the CY 2026 non-resident dwelling share), estimated on the full 2026 signs-of-life population."* -> Literal result: evaluated over all deduplicated 2026 records in `e_uprava_signs_of_life_2026.csv` per treasury (not the 2024-2025 field audit sample).
   - Section 2 (`Entitlement_r`): *"Expected CY 2027 true annual statutory housing-support entitlement per eligible resident household in treasury r, expressed in EUR per household."* -> Literal result: true/tax-verified annual entitlement (not raw self-reported survey average), undiscounted and without external IPPI inflation.
   - Section 2 (`PermitLapse_r`): *"Expected CY 2027 temporary-residency permit overcoverage exiting the active 31 December 2026 permit register in treasury r, comprising mid-term early departures and actual unrenewed expirations while excluding renewals extended under statutory grace, weighted by each permit record's households_covered (15 households per record)."* -> Literal result: applies to permits `ACTIVE` on `2026-12-31`, includes both early departures and actual unrenewed expirations, excludes grace-period renewals, weights each permit by `15`, and scales to thousands of households.
   - Section 2 (`ActiveOcc_r`): *"Full-year CY 2026 utility-verified active dwelling occupancy share (100% minus the CY 2026 dwelling vacancy rate) among registered dwellings in treasury r, measured on a complete 1 January to 31 December 2026 calendar-year basis."* -> Literal result: full 365-day CY 2026 occupancy basis rather than raw truncated H2 billing totals.
   - Section 3: *"Each cohesion treasury is assigned independently to its binding 2027 parliamentary reserve ceiling tier under left-inclusive euro brackets ... Tier I (Standard Reserve) strictly below EUR 205.0 million; Tier II (Enhanced Reserve) EUR 205.0 million to below EUR 230.0 million; Tier III (Expanded Reserve) EUR 230.0 million to below EUR 255.0 million; and Tier IV (Emergency Reserve) EUR 255.0 million or above."* and *"exact duplicate keys must be counted once and all valid dates retained."* -> Literal result: independent left-inclusive tier assignment (`[0, 205)`, `[205, 230)`, `[230, 255)`, `[255, inf)`), exact primary-key deduplication, and retention of both ISO and `DD.MM.YYYY` date rows.

6. **One thing, and realism.** There is **no single "one thing"** (file, sentence, column, or planted quirk) that makes most of the prompt routine. Each of the four structural components turns on independent statistical/data analysis across separate archives rather than reading one code or following a stated recipe:
   - `PrimaryShare_r`: bridging labeled 2024-2025 field audits (`field_residency_audits_2024_2025.csv`) to unlabeled 2026 signs-of-life records (`e_uprava_signs_of_life_2026.csv`) across a substantial `filing_channel` (`MUNICIPAL_DESK` vs `EUPRAVA_DIGITAL`) and covariate shift.
   - `Entitlement_r`: reconciling 2026 CAPI/CATI survey interviews (`housing_entitlement_interviews_2026.tsv`) against 2025 stratified tax-verification calibration records (`tax_verification_calibration_2025.csv`) where `opening_prompt_eur`, `interview_mode`, and `sampling_stratum` all enter.
   - `PermitLapse_r`: modeling CY 2027 exits from the active `2026-12-31` cohort in `slovenia_permit_registry_2024_2026.sqlite` while handling historical early exits, unrenewed expirations, and statutory-grace renewals.
   - `ActiveOcc_r`: diagnosing uneven H2 billing-window cutoffs (`period_end_date` ending Oct-Nov 2026 in Zahodna Slovenija vs late Dec 2026 in Vzhodna Slovenija) in `municipal_utility_postings_2025_2026.csv` and calibrating unlabeled 2026 occupancy snapshots against labeled 2025 snapshots in `utility_occupancy_snapshots_2025_2026.csv`.
   - Only final assembly (formula + dwelling counts + tier lookup) and Layer-1 hygiene (dedup + mixed-date parsing) follow stated rules.

### Realism and dates

- **As-of date conformance (`2026-12-31`)**: Clean - no administrative record post-dating `2026-12-31` was observed across any file (`Parliamentary_Resolution_2027_Housing_Equalization.pdf` adopted `2026-12-14`; `cadastral_dwelling_frame_2027.xlsx` extract `2026-12-28`; `e_uprava_signs_of_life_2026.csv` through `2026-12-29`; `housing_entitlement_interviews_2026.tsv` Jan-Dec 2026; `utility_occupancy_snapshots_2025_2026.csv` `2025-12-31` / `2026-12-31`; `municipal_utility_postings_2025_2026.csv` through `2026-12-29`; `industrial_producer_price_index_2024_2026.xlsx` through `2026-12`; `public_library_circulation_2025.json` published `2026-11-18`). Future `nominal_expiry_date` values in 2027 inside `slovenia_permit_registry_2024_2026.sqlite` belong to `ACTIVE` multi-year permits and are expected.
- **Minor non-leaking realism tells** (none give away the answer or make the task routine):
  1. `slovenia_permit_registry_2024_2026.sqlite`: carries modeling-index columns `issue_month_idx` and `nominal_expiry_month_idx` anchored at Jan 2024 = 0; every inspected `issue_date` and `nominal_expiry_date` falls strictly on the 15th (`YYYY-MM-15`); `households_covered` is a fixed constant `15` on every record; and status codes `EXPIRED_OVERCOVERAGE` / `EARLY_UNREPORTED_EXIT` read like statistical-methodology labels.
  2. `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: adopted `14 December 2026`, yet Section 3 states in present tense *"No administrative records post-dating 31 December 2026 exist in the closed archive"*.
  3. `housing_entitlement_interviews_2026.tsv` and `tax_verification_calibration_2025.csv`: `opening_prompt_eur` is continuous to the cent rather than round-euro survey script prompts.
  4. `utility_occupancy_snapshots_2025_2026.csv` and `municipal_utility_postings_2025_2026.csv`: `utility_posted_index` occasionally takes negative values; `dwelling_id` embeds the snapshot year; and `billed_units` for both `WATER_SETTLEMENT` and `HEATING_LEVY` share a dimensionless ~1.0-3.2 numeric scale.
  5. `cadastral_dwelling_frame_2027.xlsx` / `statutory_appropriation_bands_2027.json`: minor geographic simplification (8 municipality clusters per treasury).

### REVIEW verdicts

- `housing_entitlement_interviews_2026.tsv` (5 numerical values `459.46`, `664.14`, `619.00`, `644.80`, `625.45` in individual survey rows): **harmless** - coincidental numeric collisions inside 28,085 individual respondent rows whose two continuous cent-precision euro columns (~56k cells) densely span EUR ~270-900; no summary row, note, or label distinguishes them.
- `tax_verification_calibration_2025.csv` (2 numerical values `459.46`, `334.61` in individual calibration rows): **harmless** - coincidental numeric collisions inside 5,021 individual audit rows whose three continuous cent-precision euro columns (~15k cells) densely span EUR ~66-900; no summary row or label distinguishes them.
- `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (17 of 25 design-note terms such as `vzhodna`, `zahodna`, `permit`, `entitlement`, `utility`, `slovenija`): **harmless** - ordinary domain terminology required to state the Slovenian statutory filing scope, accounting formula, component estimands, tier brackets, and deliverables; the document announces no analytical method, statistical adjustment, or hidden bias mechanism.
- `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (names candidate treasuries beside numbers): **harmless** - the only figures paired with `Zahodna Slovenija` and `Vzhodna Slovenija` are their certified 2027 cadastral dwelling counts (`420.0` thousand and `440.0` thousand) and NUTS-2 codes (`SI04`, `SI03`), which are statutory frame inputs and do not rank or score the treasuries on liability or ceiling tier.
- `cadastral_dwelling_frame_2027.xlsx` (names candidate treasuries beside numbers): **harmless** - lists only certified 2027 dwelling stock counts (`420`k and `440`k, broken down by 16 municipality clusters) and national stock shares (`48.84%` / `51.16%`) as of `2026-12-28`, with no liability projections, tier calls, or ranking on the decision question.

### Prompt refresh verification (2026-12-13)

Isolated `leak-reader` pass on `/tmp/leak-ag_task2-v5-p2/` (`prompt.txt` md5 `808078236b1fe5a7bb8f81ee5280d8e0`, `target.zip` unchanged `941c0afa5c44697bba81aba889638300`): confirmed zero method announcements, zero method hints, zero candidate ranking/giveaways, zero answer leaks, and zero literal-reading conflicts with `Parliamentary_Resolution_2027_Housing_Equalization.pdf`. Subsequent tightening to 393 chars (`prompt.txt` md5 `f1c01ea25f326a8a1c9d1f7e9f9b2bab`, removing the second-sentence restatement and archive phrasing) passes `voice-check.py` `29/29 PASS (0/9 signals)` and `leak.py --asof 2026-12-31` check #11 `prompt gate (clean)`.

Verdict: CLEAR
