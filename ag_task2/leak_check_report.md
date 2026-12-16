# leak check, ag_task2

**Verdict: REVIEW.** 13 files read, 112 golden figures and 21 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: municipal, missed, entitlement, occupancy, variance, plug-in, audits, sqlite, physical, bipartite, assortative, leverage, liability, primaryshare, activeocc, component, correlation, leave-out, spread, treasuries, dwelling, utility, signs-of-life, digital, discriminative

## 3 answer figures in the pack (REVIEW 5)
- **REVIEW** `linked_household_employer_panel_2025_2026.tsv`: golden figure 48140 appears: ...sto HH-SI03-011910 EMP-SI03-0349 PUBLIC_HEALTH_OQ 48140.95 PNL-2026-0048048 2026 21.12.2026 Vzhodna Slove...
- **REVIEW** `linked_household_employer_panel_2025_2026.tsv`: golden figure 64120 appears: ...e HH-SI04-008830 EMP-SI04-0197 WHOLESALE_RETAIL_G 64120.33 PNL-2025-0057825 2025 2025-12-08 Vzhodna Slove...
- **REVIEW** `linked_household_employer_panel_2025_2026.tsv`: golden figure 36000 appears: ...HH-SI04-003844 EMP-SI04-1202 TRANSPORT_STORAGE_H 36000.02 PNL-2025-0019229 2025 2025-12-03 Zahodna Slove...
- **REVIEW** `linked_household_employer_panel_2025_2026.tsv`: golden figure 64000 appears: ...e HH-SI04-015238 EMP-SI04-1308 WHOLESALE_RETAIL_G 64000.04 PNL-2026-0001928 2026 2026-12-28 Zahodna Slove...
- **REVIEW** `linked_household_employer_panel_2025_2026.tsv`: golden figure 16000 appears: ...aribor HH-SI03-002508 EMP-SI03-0061 HOSPITALITY_I 16000.20 PNL-2025-0008605 2025 2025-11-21 Zahodna Slove...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: 12 of 25 stump-paragraph terms appear (municipal, entitlement, occupancy, variance, physical, liability); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: names 7 of 21 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cadastral_dwelling_frame_2027.xlsx`: names 3 of 21 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `statutory_appropriation_bands_2027.json`: names 6 of 21 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated Stage 4 Pass 2 `leak-reader` (`9df1de30929a8500cf054c3f13a65710`, read ONLY `/tmp/leak-ag_task2-v8-p2/`: `prompt.txt` md5 `f1c01ea25f326a8a1c9d1f7e9f9b2bab` and all 12 shipped files in `target.zip` SHA256 `87e9b3fe76df6c0d`; never solved the task):

*(Pass 2 re-check on updated `Parliamentary_Resolution_2027_Housing_Equalization.pdf` and `statutory_appropriation_bands_2027.json`; `prompt.txt` and the other 10 files are unchanged from Pass 1.)*

### Questions 1 to 6

1. **A method or step announced.** No statistical, econometric, or machine-learning estimator, model family, identification strategy, bias correction, or occupancy cutoff is announced in `prompt.txt` or `target/`. As in Pass 1, `Parliamentary_Resolution_2027_Housing_Equalization.pdf` and `statutory_appropriation_bands_2027.json` state the statutory scope, populations, windows, independent regional compilation, and conceptual estimand definitions, now with an explicit scale and location-normalization clause for `Entitlement_r`:
   - `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, Section 1: *"All projections are evaluated undiscounted for calendar year 2027 (1 January to 31 December 2027) using the closed year-end 2026 statistical and municipal registers through 31 December 2026."*
   - `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, Section 2: *"PrimaryShare_r (%): CY 2026 habitual primary-residence share among registered dwellings in treasury r (100% minus the CY 2026 non-resident dwelling share), evaluated across the full 2026 signs-of-life population."*
   - `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, Section 2 (updated in Pass 2): *"Under this resolution, a resident household qualifies for an annual grant of EUR 1,800 if its employer-standardized permanent annual equivalized income is strictly below EUR 35,000, and EUR 0 otherwise. Employer-standardized permanent income is defined on a geometric-mean (log-earnings) scale as the household's permanent portable earnings capacity evaluated at the employment-weighted regional geometric-average employer pay level (zero employment-weighted mean log employer pay differential across all household-year observations in treasury r, excluding employer-specific pay premia and single-year transitory fluctuations without arithmetic variance-smearing adjustment)."*
   - `statutory_appropriation_bands_2027.json`, `household_entitlement_rule` (added in Pass 2): `"income_normalization": "employment_weighted_geometric_mean_employer_pay_zero_log_mean_no_variance_smearing"`
   - `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, Section 2: *"ActiveOcc_r (%): CY 2026 active residential occupancy share among registered dwellings in treasury r, representing the proportion of registered dwellings actively occupied during CY 2026 rather than vacant or standing idle, evaluated from the CY 2026 municipal water, district heating, and electricity metering archives."*
   - `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, Section 3: *"All component estimates and regional ceiling-tier assignments are compiled independently for each cohesion treasury on the closed year-end 2026 record set."*
   - Assessment of the Pass 2 addition: Specifying the log-earnings scale, zero employment-weighted mean log employer pay differential, and absence of arithmetic variance-smearing pins three estimand normalization conventions (multiplicative/geometric scale, location anchor across household-year observations, and geometric-mean vs. Jensen/Duan arithmetic back-transformation) that would otherwise be mathematically ambiguous. It does **not** announce any estimation procedure, econometric model, mover/connected-set identification move, or finite-sample/noise bias correction (no mention of two-way fixed effects, AKM, job switchers, assortative sorting, limited-mobility bias, leave-one-out/KSS correction, shrinkage, or variance deconvolution).

2. **Candidates already ranked (Gate G).** none. Neither `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, `statutory_appropriation_bands_2027.json`, `cadastral_dwelling_frame_2027.xlsx`, nor any other shipped file ranks, scores, or assigns `Zahodna Slovenija` or `Vzhodna Slovenija` to any reserve tier (`Tier I`-`Tier IV`) or compares them on liability, primary share, active occupancy, or entitlement.

3. **A helper-only artifact.** none. All 12 files serve organizational purposes (parliamentary resolution PDF, statutory bands JSON, certified cadastral stock XLSX, administrative signs-of-life extract, 2024-2025 field residency audits, linked household-employer panel, utility meter SQLite registry and 2026 consumption CSV, plus three unlabelled SURS distractors). No README, codebook, data dictionary, or analyst memo is present.

4. **An answer leak.** none. No file states or previews any regional component estimate, eligible household count, liability figure, sensitivity range, or reserve tier assignment.

5. **A filed sentence read literally.** Five filed passages in `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (mirrored in `statutory_appropriation_bands_2027.json`) literally fix the statutory formula, populations, income normalization, and tier brackets:
   - Section 2: *"`Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)`"* and *"`Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000`"* - literal result: multiplies certified `D_r` (`420.0`k Zahodna, `440.0`k Vzhodna) by separate regional percentages `PrimaryShare_r / 100` and `ActiveOcc_r / 100`, then by `Entitlement_r / 1000` to obtain undiscounted EUR millions.
   - Section 2: *"evaluated across the full 2026 signs-of-life population"* - literal result: pins `PrimaryShare_r` to the full CY 2026 signs-of-life population per treasury (`e_uprava_signs_of_life_2026.csv`), not the 2024-2025 field audit sample.
   - Section 2 (updated in Pass 2; mirrored in `statutory_appropriation_bands_2027.json` `"household_entitlement_rule"`): *"Under this resolution, a resident household qualifies for an annual grant of EUR 1,800 if its employer-standardized permanent annual equivalized income is strictly below EUR 35,000, and EUR 0 otherwise. Employer-standardized permanent income is defined on a geometric-mean (log-earnings) scale as the household's permanent portable earnings capacity evaluated at the employment-weighted regional geometric-average employer pay level (zero employment-weighted mean log employer pay differential across all household-year observations in treasury r, excluding employer-specific pay premia and single-year transitory fluctuations without arithmetic variance-smearing adjustment)."* - literal result: pins `Entitlement_r` to EUR 1,800 times the regional household share whose log permanent portable earnings capacity (anchored so the employment-weighted mean log employer pay differential across all household-year observations in treasury `r` equals zero, excluding employer premia and single-year transitory shocks, and compared directly on the geometric-mean scale without adding a `0.5 * sigma^2` / Duan arithmetic smearing adjustment) satisfies `exp(log_permanent_income) < 35000` (equivalently `log_permanent_income < ln(35000)`).
   - Section 2: *"proportion of registered dwellings actively occupied during CY 2026 rather than vacant or standing idle, evaluated from the CY 2026 municipal water, district heating, and electricity metering archives."* - literal result: pins `ActiveOcc_r` to the CY 2026 actively occupied dwelling share per treasury inferred from the three utility archives.
   - Section 3 (mirrored in `statutory_appropriation_bands_2027.json` `"boundary_convention": "left_inclusive"`): *"Tier I (Standard Reserve) strictly below EUR 110.0 million (cap EUR 110.0 million); Tier II (Enhanced Reserve) EUR 110.0 million to below EUR 185.0 million (cap EUR 185.0 million); Tier III (Expanded Reserve) EUR 185.0 million to below EUR 295.0 million (cap EUR 295.0 million); and Tier IV (Emergency Reserve) EUR 295.0 million or above (cap EUR 370.0 million)."* - literal result: assigns each treasury independently under left-inclusive brackets `[0, 110)`, `[110, 185)`, `[185, 295)`, `[295, inf)`.

6. **One thing, and realism.**
   - **One thing:** none. Even with the Pass 2 location-normalization wording, no single file, field, flag, or sentence settles any component or makes the task routine.
   - **What each part turns on:**
     - `PrimaryShare_r`: Distribution-shift statistical inference bridging labeled 2024-2025 field audits to unlabeled 2026 signs-of-life records (unchanged).
     - `Entitlement_r`: Panel econometrics - separating permanent portable log earnings capacity from employer pay differentials and single-year transitory shocks in a two-year matched panel, and accurately estimating the nonlinear threshold share below `ln(35000)` without plug-in/noise or limited-mobility bias. The Pass 2 normalization pins *which* geometric-mean anchor defines the legal threshold, not *how* to identify or unbiasedly estimate the permanent-income distribution.
     - `ActiveOcc_r`: Unsupervised latent-occupancy modeling across three unlabeled utility consumption streams (unchanged).
     - Reserve tiers & deliverables: Statutory formula aggregation, sensitivity ranges, and synchronized workbook/JSON construction. `prompt.txt` remains clean and leak-free.

### Realism and dates

- **Cutoff compliance (<= 2026-12-31):** Pass across all 12 files (unchanged). Both modified files remain dated `2026-12-14` / `2026-12-31`, and the PDF still renders cleanly on a single page with no layout overflow.
- **Pass 2 phrasing realism note (non-leaking):** The added technical normalization wording in the resolution PDF and JSON pins estimand normalization cleanly without revealing any estimator, bias correction, or answer.

### REVIEW verdicts

- **1. `linked_household_employer_panel_2025_2026.tsv` (figure `16000` in `...HOSPITALITY_I 16000.20...`):** `harmless` - unchanged from Pass 1; ordinary individual household income micro-record (`PNL-2026-0037016`), coincidental numeric collision.
- **2. `linked_household_employer_panel_2025_2026.tsv` (figure `48140` in `...PUBLIC_HEALTH_OQ 48140.95...`):** `harmless` - unchanged from Pass 1; ordinary individual household income micro-record (`PNL-2025-0055819`), coincidental numeric collision.
- **3. `linked_household_employer_panel_2025_2026.tsv` (figure `36000` in `...TRANSPORT_STORAGE_H 36000.02...`):** `harmless` - unchanged from Pass 1; ordinary individual household income micro-record (`PNL-2025-0007687`), coincidental numeric collision.
- **4. `linked_household_employer_panel_2025_2026.tsv` (figure `64120` in `...WHOLESALE_RETAIL_G 64120.33...`):** `harmless` - unchanged from Pass 1; ordinary individual household income micro-record (`PNL-2025-0017659`), coincidental numeric collision.
- **5. `linked_household_employer_panel_2025_2026.tsv` (figure `64000` in `...WHOLESALE_RETAIL_G 64000.04...`):** `harmless` - unchanged from Pass 1; ordinary individual household income micro-record (`PNL-2026-0030476`), coincidental numeric collision.
- **6. `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (10 of 25 stump-paragraph terms: 9 Pass 1 statutory/domain terms plus `"variance"` inside `"without arithmetic variance-smearing adjustment"`):** `harmless` - the nine Pass 1 terms remain ordinary domain vocabulary and statutory formula identifiers, and the newly matched term `"variance"` appears solely inside the negative scale-convention phrase `"without arithmetic variance-smearing adjustment"` (paired with `"income_normalization"` in `statutory_appropriation_bands_2027.json`). Full text read confirms the added normalization language pins only the legal estimand's scale and anchor and names no statistical or econometric method, estimator, model family, mover/connected-set procedure, or bias/noise correction move.
- **7. `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (7 of 21 answer-set candidates beside numbers):** `harmless` - unchanged from Pass 1; states only certified 2027 dwelling stocks (`420.0`k, `440.0`k, `860.0`k) and statutory tier euro brackets/caps without ranking, scoring, or assigning either treasury to a tier.
- **8. `cadastral_dwelling_frame_2027.xlsx` (3 of 21 answer-set candidates beside numbers):** `harmless` - unchanged from Pass 1; certified CY 2027 cadastral dwelling stock rollup only, with no decision-question ranking or score.

Verdict: CLEAR

---

### Pass 3 Re-check (Post-SF10 Determinism Repair, 2026-12-16)

Isolated Pass 3 `leak-reader` (`6c90eb40ef69bdc737485064b83c32ee`, read ONLY isolated scratch copy `prompt.txt` md5 `f1c01ea25f326a8a1c9d1f7e9f9b2bab` and all 13 shipped files in `target.zip` SHA256 `e8e2efc463ab8715`; never solved the task):

#### Questions 1 to 6

1. **A method or step announced.** No file announces a statistical estimator, model, or analytical procedure (no mention of covariate/label shift, channel stratification, two-way fixed effects/AKM, limited-mobility/KSS bias correction, variance-components deconvolution, shrinkage, mixture/latent-class/ICA modeling, or numeric consumption cutoffs). `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (Sections 1-3) and `statutory_appropriation_bands_2027.json` state only statutory scope, window (`CY 2027` evaluated from archives closed `2026-12-31`), binding multiplicative identity, geometric-mean employer-standardized permanent income scale/anchor, and the business meaning of active vs vacant/idle occupancy (*"Because municipal water risers, frost-protection district-heating circulation, and building standby electrical loads continue to register positive annual consumption in unoccupied premises, positive metered usage does not establish active occupancy; active occupancy is evaluated across the full CY 2026 municipal water, district heating, and electricity metering archives consistent with the CY 2026 municipal housing-inspectorate field occupancy verification records."*). `municipal_occupancy_inspections_2026.json` records release metadata describing its purposive 6-block verification design with no estimator hints.
2. **Candidates already ranked.** none. `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, `statutory_appropriation_bands_2027.json`, and `cadastral_dwelling_frame_2027.xlsx` list `Zahodna Slovenija` and `Vzhodna Slovenija` only beside certified cadastral dwelling denominators (`420.0k` and `440.0k`).
3. **A helper-only artifact.** none as a standalone file. All 13 files serve legitimate organizational purposes (parliamentary resolution PDF, statutory schedule JSON, cadastral frame XLSX, 2026 signs-of-life CSV, 2024-2025 residency audit CSVs, 2025-2026 linked household-employer TSV, 2026 utility meters CSV + SQLite registry, 2026 municipal housing-inspectorate block-aggregated verification JSON, and three unlabelled SURS statistical distractors).
4. **An answer leak.** none.
5. **A filed sentence read literally.** All five governing statutory sentences in `Parliamentary_Resolution_2027_Housing_Equalization.pdf` Sections 2-3 (mirrored in `statutory_appropriation_bands_2027.json`) literally fix the multiplicative identity, `PrimaryShare_r` 2026 signs-of-life target population, `Entitlement_r` geometric-mean employer-standardized permanent-income scale/anchor (`< EUR 35,000`, EUR 1,800 grant, no arithmetic variance smearing), `ActiveOcc_r` business meaning across the full CY 2026 three-utility metering archive (positive base load does not imply active occupancy, reconciled with municipal field verification blocks), and left-inclusive reserve ceiling brackets.
6. **One thing.** none. Every substantive part of the ask turns on genuine statistical analysis across disjoint multi-format archives rather than reading a single field, code, or stated cutoff (`PrimaryShare_r`: channel/label-shift inference; `Entitlement_r`: 2-year linked household-employer panel permanent-income distribution inference; `ActiveOcc_r`: 3-utility unlabeled metering inference reconciled with 6 purposive block-aggregated field counts without individual dwelling labels or cutoffs).

#### Realism and dates

- **Cutoff compliance (`<= 2026-12-31`):** Pass across all 13 shipped files (no post-cutoff dates; `municipal_occupancy_inspections_2026.json` issued `2026-12-27`, inspection dates `2026-11-12` to `2026-12-17`; Resolution PDF adopted `2026-12-14`, compilation notice `2026-12-31`).

#### REVIEW verdicts (all 8 mechanical REVIEW lines ruled harmless)

- **Sweep 3 (5 rows in `linked_household_employer_panel_2025_2026.tsv`: `PNL-2026-0001928`, `PNL-2025-0008605`, `PNL-2026-0048048`, `PNL-2025-0057825`, `PNL-2025-0019229`):** `harmless` - ordinary shuffled individual household income micro-records with coincidental numeric overlap.
- **Sweep 4 (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`, 11 domain/statutory terms):** `harmless` - main-thread + isolated read confirms all matched terms (`municipal`, `entitlement`, `occupancy`, `variance`, `liability`, `primaryshare`, `physical`, etc.) are ordinary statutory estimand and scope vocabulary; zero statistical methods, bias corrections, or numeric consumption cutoffs are named.
- **Sweep 6 (`Parliamentary_Resolution_2027_Housing_Equalization.pdf` & `cadastral_dwelling_frame_2027.xlsx`):** `harmless` - state only certified dwelling denominators (`420.0k` / `440.0k` / `860.0k`) and general euro brackets without scoring or ranking either cohesion treasury.

Verdict: CLEAR

---

### Pass 4 Re-check (Post-Step-3 Hardening v8c, 2026-12-16)

Isolated Pass 4 `leak-reader` (`15e352e7723e47e4f6c40ea1c4e1951a`, read ONLY isolated scratch copy `prompt.txt` md5 `f1c01ea25f326a8a1c9d1f7e9f9b2bab` and all 13 shipped files in `target.zip` SHA256 `459807c41bdbb330527a1a985f795b215c453ec28de4f12cc2dc1eb3cbe3c271`, md5 `54e2a973054e5e0ddb7c0d4a6775153d`; 11 of 13 files bit-for-bit identical to Pass 3, only `municipal_utility_meters_2026.csv` and `municipal_occupancy_inspections_2026.json` updated; never solved the task):

#### Questions 1 to 6 & Realism

1. **A method or step announced:** none. Neither `prompt.txt` nor any of the 13 shipped files names an estimator, unmixing algorithm, econometric bias correction, or numeric consumption cutoff.
2. **Candidates already ranked:** none.
3. **A helper-only artifact:** none. Both updated Step 3 files (`municipal_utility_meters_2026.csv` and `municipal_occupancy_inspections_2026.json`) are domain-native statistical/inspectorate archives with realistic distributions, units, GDPR block aggregation, and clean `<= 2026-12-31` dates.
4. **An answer leak:** none.
5. **A filed sentence read literally:** unchanged from Pass 3 (`Parliamentary_Resolution_2027_Housing_Equalization.pdf` and `statutory_appropriation_bands_2027.json` are bit-for-bit identical to Pass 3).
6. **One thing:** none. Every component requires genuine statistical inference across disjoint archives.

#### REVIEW verdicts (all 8 mechanical REVIEW lines ruled harmless)

- **Sweep 3 (5 rows in `linked_household_employer_panel_2025_2026.tsv`):** `harmless` - unchanged from Pass 3; ordinary shuffled household income micro-records with coincidental numeric overlap.
- **Sweep 4 (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`, 12 domain/statutory terms):** `harmless` - unchanged file from Pass 3; pure statutory estimand/scope vocabulary with zero method or cutoff announcements.
- **Sweep 6 (`Parliamentary_Resolution_2027_Housing_Equalization.pdf` & `cadastral_dwelling_frame_2027.xlsx`):** `harmless` - unchanged files from Pass 3; certified dwelling stock denominators and statutory euro brackets only, no candidate ranking.

Verdict: CLEAR

