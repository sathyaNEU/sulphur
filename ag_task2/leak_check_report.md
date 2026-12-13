# leak check, ag_task2

**Verdict: REVIEW.** 12 files read, 69 golden figures and 19 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: municipal, missed, entitlement, audits, sqlite, extrapolation, gaussian, liability, primaryshare, activeocc, occupancy, utility, blocks, readings, variance, spread, treasuries, active, dwelling, independent, signs-of-life, digital, strictly, marginal, normal

## 3 answer figures in the pack (REVIEW 10)
- **REVIEW** `e_uprava_signs_of_life_2026.csv`: golden figure -0.4059 appears: ...-08,Zahodna Slovenija,Skofja Loka,EUPRAVA_DIGITAL,-0.4059,1.4952,-0.3083 SOL-2026-0091162,DW-SI-0091162,202...
- **REVIEW** `e_uprava_signs_of_life_2026.csv`: golden figure -0.0324 appears: ...10.12.2026,Vzhodna Slovenija,Celje,MUNICIPAL_DESK,-0.0324,0.0210,0.0029 SOL-2026-0087740,DW-SI-0087740,2026...
- **REVIEW** `e_uprava_signs_of_life_2026.csv`: golden figure 0.0027 appears: ...-17,Vzhodna Slovenija,Krsko,MUNICIPAL_DESK,0.4869,0.0027,-0.3895 SOL-2026-0091106,DW-SI-0091106,27.12.2026...
- **REVIEW** `field_residency_audits_2024.csv`: golden figure -0.4059 appears: ...3-02,Zahodna Slovenija,Nova Gorica,MUNICIPAL_DESK,-0.4059,-0.0832,1.0121,YES AUD-2024-013340,2024,2024-10-1...
- **REVIEW** `field_residency_audits_2024.csv`: golden figure 0.0027 appears: ...dna Slovenija,Kamnik,MUNICIPAL_DESK,0.1165,0.5525,0.0027,YES AUD-2024-000699,2024,2024-06-05,Zahodna Slove...
- **REVIEW** `field_residency_audits_2025.csv`: golden figure -0.4059 appears: ...-13,Zahodna Slovenija,Kranj,MUNICIPAL_DESK,0.9839,-0.4059,0.2712,YES AUD-2025-012140,2025,2025-02-22,Vzhodn...
- **REVIEW** `field_residency_audits_2025.csv`: golden figure -0.0324 appears: ...-06-13,Zahodna Slovenija,Ljubljana,MUNICIPAL_DESK,-0.0324,2.2839,0.8220,YES AUD-2025-019170,2025,14.07.2025...
- **REVIEW** `field_residency_audits_2025.csv`: golden figure 0.0027 appears: ...5,Vzhodna Slovenija,Velenje,MUNICIPAL_DESK,1.8439,0.0027,-0.3409,YES AUD-2025-000231,2025,2025-04-11,Zahod...
- **REVIEW** `household_income_survey_blocks_2026.tsv`: golden figure 36000 appears: ...-13 Vzhodna Slovenija Maribor TOWNHOUSE_CLUSTER 4 36000.06 BLK-2026-002117 2026-11-04 Zahodna Slovenija P...
- **REVIEW** `municipal_utility_meters_2026.csv`: golden figure 0.99811 appears: ....34057 MRD-2026-0084754,MTR-WTR-028252,2026-12-26,0.99811 MRD-2026-0030249,MTR-ELC-010083,2026-12-05,0.7863...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: 12 of 25 stump-paragraph terms appear (municipal, entitlement, liability, primaryshare, activeocc, occupancy); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: names 7 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cadastral_dwelling_frame_2027.xlsx`: names 3 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `statutory_appropriation_bands_2027.json`: names 6 of 19 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated Stage 4 `leak-reader` Pass 2 (`a452fdb606bfd12685c64499e4121c2f`, read ONLY `/tmp/leak-ag_task2-v6-pass2/`: `prompt.txt` md5 `f1c01ea25f326a8a1c9d1f7e9f9b2bab` and all 12 shipped files in `target.zip` SHA256 `38e18dbe39fba075`; never solved the task):

### Questions 1 to 6

1. **A method or step announced.** No statistical estimation method, adjustment, model, deconvolution, clustering/mixture procedure, shift correction, or data-cleaning rule is announced anywhere in the bundle. Only the binding statutory scope, window, grouping, population/unit definitions, and fiscal aggregation identity are filed in `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (and mirrored for brackets/entitlement parameters in `statutory_appropriation_bands_2027.json`):
   - Window & discounting (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`, Sec. 1): `"All projections are evaluated undiscounted for calendar year 2027 (1 January to 31 December 2027) using the closed year-end 2026 statistical and municipal registers through 31 December 2026."`
   - Statutory identity & component populations/units (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`, Sec. 2):
     - `"- Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)"`
     - `"- Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000"`
     - `"- PrimaryShare_r (%): CY 2026 habitual primary-residence share among registered dwellings in treasury r (100% minus the CY 2026 non-resident dwelling share), evaluated across the full 2026 signs-of-life population."`
     - `"- Entitlement_r (EUR/household): Expected CY 2027 annual statutory housing-support entitlement per individual resident household in treasury r. Under this resolution, an individual resident household qualifies for an annual grant of EUR 1,650 if its annual equivalized net income is strictly below EUR 35,000, and EUR 0 otherwise."`
     - `"- ActiveOcc_r (%): CY 2026 active residential occupancy share among registered dwellings in treasury r, representing the proportion of registered dwellings actively occupied during CY 2026 rather than vacant or standing idle, evaluated from the CY 2026 municipal water, district heating, and electricity metering archives."`
   - Grouping & left-inclusive tier brackets (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`, Sec. 3; mirrored in `statutory_appropriation_bands_2027.json` via `"boundary_convention": "left_inclusive"` and `"eligibility_unit": "individual_resident_household"`): `"All component estimates and regional ceiling-tier assignments are compiled independently for each cohesion treasury on the closed year-end 2026 record set."`

2. **Candidates already ranked (Gate G).** none.

3. **A helper-only artifact.** none. (All 12 shipped files have plausible official SURS / municipal / parliamentary roles; `statutory_appropriation_bands_2027.json` is a machine-readable statutory parameter table cited directly in Section 3 of `Parliamentary_Resolution_2027_Housing_Equalization.pdf` for parliamentary budget entry and contains no schema explanations, methodology hints, or analyst instructions.)

4. **An answer leak.** none.

5. **A filed sentence read literally.** Five sentences in `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (mirrored in `statutory_appropriation_bands_2027.json`) literally fix the estimand formulas, populations, units, and tier boundaries without leaking methods or results:
   - `"The governing dwelling stock is the certified 2027 cadastral frame recorded in cadastral_dwelling_frame_2027.xlsx (420.0 thousand registered dwellings in Zahodna Slovenija and 440.0 thousand in Vzhodna Slovenija, 860.0 thousand nationally)."` - Literal result: fixes D_Zahodna = 420.0k and D_Vzhodna = 440.0k.
   - `"- Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)"` and `"- Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000"` - Literal result: fixes the exact multiplicative composition from the three regional structural quantities.
   - `"- PrimaryShare_r (%): CY 2026 habitual primary-residence share among registered dwellings in treasury r (100% minus the CY 2026 non-resident dwelling share), evaluated across the full 2026 signs-of-life population."` - Literal result: targets the full CY 2026 signs-of-life population (`e_uprava_signs_of_life_2026.csv`), not the 2024/2025 field audit sample.
   - `"- Entitlement_r (EUR/household): Expected CY 2027 annual statutory housing-support entitlement per individual resident household in treasury r. Under this resolution, an individual resident household qualifies for an annual grant of EUR 1,650 if its annual equivalized net income is strictly below EUR 35,000, and EUR 0 otherwise."` - Literal result: fixes strict `< EUR 35,000` eligibility on the individual-household income distribution (`1650 * P(Y_individual < 35000)`), not block-mean thresholding.
   - `"Each cohesion treasury is assigned independently to its binding 2027 parliamentary reserve ceiling tier under left-inclusive euro brackets (filed identically in statutory_appropriation_bands_2027.json): Tier I (Standard Reserve) strictly below EUR 205.0 million (cap EUR 205.0 million); Tier II (Enhanced Reserve) EUR 205.0 million to below EUR 235.0 million (cap EUR 235.0 million); Tier III (Expanded Reserve) EUR 235.0 million to below EUR 265.0 million (cap EUR 265.0 million); and Tier IV (Emergency Reserve) EUR 265.0 million or above (cap EUR 305.0 million)."` - Literal result: fixes independent per-treasury assignment on `[0, 205)`, `[205, 235)`, `[235, 265)`, `[265, inf)` EUR millions. (No sentence fixes a specific sensitivity-range formula.)

6. **One thing, and realism.** There is **no single "one thing"** (no file, sentence, column, or planted trick) that makes most of the prompt routine. The three components live in separate datasets and each turns on genuine statistical analysis rather than a single-fact lookup, code, unit, or stated procedure:
   - `PrimaryShare_r` turns on supervised transfer / shift analysis from labeled 2024-2025 field audits (`field_residency_audits_2024.csv`, `field_residency_audits_2025.csv`) to the unlabeled 2026 signs-of-life register (`e_uprava_signs_of_life_2026.csv`), where filing-channel mix (`EUPRAVA_DIGITAL` vs. `MUNICIPAL_DESK`) shifts markedly.
   - `Entitlement_r` turns on block-to-individual distributional/variance analysis from varying-size block means (`household_income_survey_blocks_2026.tsv`, `households_in_block` in `{4, 6, 8, 12, 16, 24, 36, 48}`) to evaluate the individual-household `< EUR 35,000` threshold.
   - `ActiveOcc_r` turns on unsupervised multi-meter occupancy modeling across three continuous utility indices (`municipal_meter_registry_2026.sqlite` + `municipal_utility_meters_2026.csv`) with no ground-truth occupancy label.
   - Distractors (`industrial_producer_price_index_2024_2026.xlsx`, `public_library_circulation_2025.json`, `slovenia_vineyard_census_2025.csv`) are unlabelled and never called out. Realism tells noted below do not leak any method or answer.

### Realism and dates

- **Chronology / cutoff (`2026-12-31`):** Clean. Every timestamp across PDF metadata (`2026-12-31`), XLSX properties (`2026-12-28`, `2026-12-22`), JSON dates (`2026-12-31`, `2026-11-18`), and all CSV/TSV date bounds (max `2026-12-30`) is on or before `31 December 2026`. No future dates, no hidden sheets/comments, and no LLM/Python generator signatures (`LibreOffice 24.2` / `Writer`, human creators `Mojca Kolar`, `Borut Zupan`, `Tomaz Oblak`).
- **Realism notes (non-leaking):**
  - `slovenia_vineyard_census_2025.csv` (unused distractor): `registered_growers` and `cultivated_hectares` were simulated independently of `holding_size_band`; harmless to the analytical core.
  - `municipal_meter_registry_2026.sqlite`: regional network operators serve neighboring municipalities and all 36,000 sampled dwellings carry meters across all three systems.
  - `municipal_utility_meters_2026.csv`: occasional negative continuous values on district-heating standardized indices (`MTR-HTG`).
  - `cadastral_dwelling_frame_2027.xlsx`: `Postojna` is grouped into `SI044` / `Zahodna Slovenija` consistently across all shipped files.

### REVIEW verdicts

- **Line 1 (`e_uprava_signs_of_life_2026.csv`: `-0.4059` in individual numeric column):** `harmless` - coincidental draw among ~301k anonymous 4-decimal continuous index values across 100,320 signs-of-life records; unlabeled and indistinguishable from noise.
- **Line 2 (`e_uprava_signs_of_life_2026.csv`: `-0.0324` in individual numeric column):** `harmless` - coincidental draw near zero among ~301k anonymous 4-decimal continuous index values.
- **Line 3 (`e_uprava_signs_of_life_2026.csv`: `0.0027` in individual numeric column):** `harmless` - coincidental draw near zero among ~301k anonymous 4-decimal continuous index values.
- **Line 4 (`field_residency_audits_2024.csv`: `-0.4059` in individual numeric column):** `harmless` - coincidental draw among ~72k anonymous 4-decimal continuous index values across 24,070 historical audit records.
- **Line 5 (`field_residency_audits_2024.csv`: `0.0027` in individual numeric column):** `harmless` - coincidental draw near zero among ~72k anonymous 4-decimal continuous index values.
- **Line 6 (`field_residency_audits_2025.csv`: `-0.4059` in individual numeric column):** `harmless` - coincidental draw among ~72k anonymous 4-decimal continuous index values across 24,070 historical audit records.
- **Line 7 (`field_residency_audits_2025.csv`: `-0.0324` in individual numeric column):** `harmless` - coincidental draw near zero among ~72k anonymous 4-decimal continuous index values.
- **Line 8 (`field_residency_audits_2025.csv`: `0.0027` in individual numeric column):** `harmless` - coincidental draw near zero among ~72k anonymous 4-decimal continuous index values.
- **Line 9 (`household_income_survey_blocks_2026.tsv`: `36000` appears as `36000.06` in block mean column):** `harmless` - coincidental single-block mean falling naturally in the middle of the 24,080-row block-income distribution (~27,000-43,000 EUR).
- **Line 10 (`municipal_utility_meters_2026.csv`: `0.99811` in individual numeric column):** `harmless` - coincidental occurrence in an anonymous 5-decimal meter reading among 108,360 continuous utility rows.
- **Line 11 (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`: 10 of 25 stump-paragraph terms appear):** `harmless` - matched tokens (`municipal`, `entitlement`, `liability`, `primaryshare`, `activeocc`, `occupancy`, etc.) are standard statutory domain vocabulary and formula variable names needed to state the governing resolution; zero statistical-method or stump-mechanism vocabulary appears.
- **Line 12 (`Parliamentary_Resolution_2027_Housing_Equalization.pdf`: names 7 of 19 answer-set candidates beside numbers):** `harmless` - lists the two NUTS-2 cohesion treasuries beside their certified input dwelling stocks (`420.0k`, `440.0k`) and defines the four generic reserve tiers (`Tier I`-`Tier IV`) beside their euro bracket cutoffs (`205.0`, `235.0`, `265.0`, `305.0`); never assigns tiers or estimates liabilities/components.
- **Line 13 (`cadastral_dwelling_frame_2027.xlsx`: names 3 of 19 answer-set candidates beside numbers):** `harmless` - certified baseline 2027 cadastral dwelling stock table (`420k`, `440k`, `860k` for Zahodna Slovenija, Vzhodna Slovenija, and Slovenia total); contains only statutory input counts, no answers or rankings.

Verdict: CLEAR
