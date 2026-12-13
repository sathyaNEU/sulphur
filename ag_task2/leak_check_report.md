# leak check, ag_task2

**Verdict: REVIEW.** 12 files read, 77 golden figures and 21 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: municipal, missed, gaussian, entitlement, deconvolution, utility, audits, sqlite, n-fold, physical, cumulant, liability, primaryshare, activeocc, non-gaussian, strictly, three-view, spread, treasuries, dwelling, signs-of-life, digital, discriminative, random-effects, readings

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `e_uprava_signs_of_life_2026.csv`: golden figure -0.6775 appears: ...,Vzhodna Slovenija,Slovenj Gradec,EUPRAVA_DIGITAL,-0.6775,-0.8432,-1.0457 SOL-2026-0095165,DW-SI-0095165,20...
- **REVIEW** `household_income_survey_blocks_2026.tsv`: golden figure 36000 appears: ...2-22 Zahodna Slovenija Ljubljana DUPLEX_TRIPLEX 3 36000.62 BLK-2026-022995 2026-12-17 Vzhodna Slovenija K...
- **REVIEW** `household_income_survey_blocks_2026.tsv`: golden figure 25080 appears: ...26-11-14 Zahodna Slovenija Kranj DUPLEX_TRIPLEX 2 25080.96 BLK-2026-001446 2026-11-21 Zahodna Slovenija K...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: 9 of 25 stump-paragraph terms appear (municipal, entitlement, liability, primaryshare, activeocc, strictly); read whether the document names the move

## 6 ranking artifacts (REVIEW 3, INFO 1)
- **REVIEW** `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: names 7 of 21 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cadastral_dwelling_frame_2027.xlsx`: names 3 of 21 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `municipal_meter_registry_2026.sqlite`: names 3 of 21 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `statutory_appropriation_bands_2027.json`: names 6 of 21 answer-set candidates; confirm it does not rank them on the decision question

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

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated Stage 4 Pass 2 `leak-reader` (`b04a0e6503b7961b53a3c892849df856`, read ONLY `/tmp/leak-ag_task2-v7-p2/`: `prompt.txt` md5 `f1c01ea25f326a8a1c9d1f7e9f9b2bab` and all 12 shipped files in `target.zip` SHA256 `f9f29cb042a0bf30`; never solved the task):

### Questions 1 to 6

1. **A method or step announced.** No analytical method, statistical estimator, adjustment, or hidden-distortion correction is announced anywhere in `prompt.txt` or `target/`. The only operational instructions filed are statutory scope, window, grouping, population, and legal-formula definitions in `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (mirrored as parameters in `statutory_appropriation_bands_2027.json`), which define *what* is being estimated without stating *how* to estimate any component:
   - Window & grouping (Section 1): `"This resolution governs the CY 2027 statutory municipal housing equalization appropriation filing for Slovenia's two Eurostat NUTS-2 cohesion treasuries: Zahodna Slovenija (SI04) and Vzhodna Slovenija (SI03). All projections are evaluated undiscounted for calendar year 2027 (1 January to 31 December 2027) using the closed year-end 2026 statistical and municipal registers through 31 December 2026."`
   - Statutory identity (Section 2): `"- Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)"` and `"- Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000"`.
   - Component populations & benefit rule (Section 2): `PrimaryShare_r` is `"evaluated across the full 2026 signs-of-life population"`; `Entitlement_r` is `"Expected CY 2027 annual statutory housing-support entitlement per individual resident household in treasury r. Under this resolution, an individual resident household qualifies for an annual grant of EUR 1,800 if its annual equivalized net income is strictly below EUR 35,000, and EUR 0 otherwise"`; `ActiveOcc_r` is `"evaluated from the CY 2026 municipal water, district heating, and electricity metering archives"`.
   - Independent regional assignment (Section 3): `"Each cohesion treasury is assigned independently to its binding 2027 parliamentary reserve ceiling tier under left-inclusive euro brackets (filed identically in statutory_appropriation_bands_2027.json)..."`
   - None of the files mention channel/covariate shift, quantification/reweighting, ecological aggregation/block deconvolution, or latent-class/mixture occupancy modeling.

2. **Candidates already ranked (Gate G).** none.

3. **A helper-only artifact.** none. Every shipped file has a clear real-world Slovenian public-sector or SURS statistical purpose (statutory resolution PDF, budget-system JSON band schedule, REN cadastral workbook, 2024-2025 field audit CSVs, 2026 eUprava signs-of-life CSV, 2026 block-aggregated income TSV, 2026 utility meter CSV and SQLite registry, plus three unlabelled SURS distractors: vineyard census CSV, monthly IPPI XLSX, and public library circulation JSON). No README, data dictionary, or analyst memo is present.

4. **An answer leak.** none. No computed component rates, eligible household totals, liabilities, sensitivity bounds, or assigned reserve tiers appear anywhere in the prompt or data pack.

5. **A filed sentence read literally.** Six statutory sentences in `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (mirrored in `statutory_appropriation_bands_2027.json`) literally pin the estimands, formulas, and populations without prescribing statistical estimators:
   - Section 1: `"All projections are evaluated undiscounted for calendar year 2027 (1 January to 31 December 2027) using the closed year-end 2026 statistical and municipal registers through 31 December 2026. The governing dwelling stock is the certified 2027 cadastral frame recorded in cadastral_dwelling_frame_2027.xlsx (420.0 thousand registered dwellings in Zahodna Slovenija and 440.0 thousand in Vzhodna Slovenija, 860.0 thousand nationally)."` -> Fixes undiscounted CY 2027 evaluation, 31 December 2026 cutoff, `D_Zahodna = 420.0k`, and `D_Vzhodna = 440.0k`.
   - Section 2: `"- Eligible_Households_r (thousands) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)"` and `"- Liability_r (EUR millions) = Eligible_Households_r (thousands) * Entitlement_r (EUR per household) / 1000"` -> Fixes the exact multiplicative aggregation formula for regional eligible households and EUR-million liability.
   - Section 2: `"- PrimaryShare_r (%): CY 2026 habitual primary-residence share among registered dwellings in treasury r (100% minus the CY 2026 non-resident dwelling share), evaluated across the full 2026 signs-of-life population."` -> Fixes the target population as the CY 2026 signs-of-life register (`e_uprava_signs_of_life_2026.csv`) per treasury rather than historical 2024-2025 audit sample proportions.
   - Section 2 (and `statutory_appropriation_bands_2027.json` `"eligibility_unit": "individual_resident_household"`): `"- Entitlement_r (EUR/household): Expected CY 2027 annual statutory housing-support entitlement per individual resident household in treasury r. Under this resolution, an individual resident household qualifies for an annual grant of EUR 1,800 if its annual equivalized net income is strictly below EUR 35,000, and EUR 0 otherwise."` -> Fixes the estimand to `1800 * P(income_individual < 35000)` at the individual-household level (strict inequality), not the block-mean level.
   - Section 2: `"- ActiveOcc_r (%): CY 2026 active residential occupancy share among registered dwellings in treasury r, representing the proportion of registered dwellings actively occupied during CY 2026 rather than vacant or standing idle, evaluated from the CY 2026 municipal water, district heating, and electricity metering archives."` -> Fixes the occupancy estimand to the active (non-vacant/non-idle) share inferred from the 2026 three-utility meter archives (`municipal_utility_meters_2026.csv` joined to `municipal_meter_registry_2026.sqlite`).
   - Section 3: `"Each cohesion treasury is assigned independently to its binding 2027 parliamentary reserve ceiling tier under left-inclusive euro brackets (filed identically in statutory_appropriation_bands_2027.json): Tier I (Standard Reserve) strictly below EUR 195.0 million (cap EUR 195.0 million); Tier II (Enhanced Reserve) EUR 195.0 million to below EUR 238.0 million (cap EUR 238.0 million); Tier III (Expanded Reserve) EUR 238.0 million to below EUR 290.0 million (cap EUR 290.0 million); and Tier IV (Emergency Reserve) EUR 290.0 million or above (cap EUR 335.0 million)."` -> Fixes the exact left-inclusive mapping from each region's `Liability_r` to Tier I-IV independently.

6. **One thing, and realism.** There is **no single file, sentence, column, or planted pattern** that makes most of the prompt routine. The filing rests on three independent analytical inference problems across distinct datasets: (a) inferring CY 2026 primary-residence share from unlabeled 2026 signs-of-life records (`e_uprava_signs_of_life_2026.csv`) using labeled 2024-2025 audits (`field_residency_audits_2024.csv`, `field_residency_audits_2025.csv`) under visibly shifting channel composition (`MUNICIPAL_DESK` vs `EUPRAVA_DIGITAL`) and feature distributions; (b) recovering individual-household eligibility below EUR 35,000 from block-averaged incomes across varying block sizes `n_b in {2, 3, 4, 6, 8, 12, 16, 24, 36, 48}` and five building strata (`DUPLEX_TRIPLEX` to `HIGH_RISE_TOWER`) in `household_income_survey_blocks_2026.tsv`; and (c) separating active from idle/vacant dwellings across unlabeled three-utility meter readings (`municipal_utility_meters_2026.csv` + `municipal_meter_registry_2026.sqlite`) after standard deduplication, date parsing, and relational joining. Each part turns on substantive statistical modeling rather than catching a planted code, unit, flag, or stated procedure.

### Realism and dates

- **Cutoff compliance:** All observed dates across all 12 files fall on or before the 31 December 2026 compilation cutoff (PDF adopted `2026-12-14`, compilation notice `2026-12-31`; cadastral extract `2026-12-28`; IPPI published `2026-12-22` through `2026-11`; library survey published `2026-11-18`; vineyard census `2025`; audits in CY `2024` and CY `2025`; 2026 extracts/releases/readings in Nov-Dec `2026` through `2026-12-30`).
- **Domain & physical realism:** National dwelling stock (`860k`), NUTS-2/NUTS-3 codes (`SI03`/`SI04` and Slovenian NUTS-3 codes), real Slovenian utility operators (`VOKA Snaga`, `Mariborski Vodovod`, `Rizanski Vodovod Koper`, `Vodovod Celje`, `Energetika Ljubljana`), annual water/heating/electricity usage magnitudes, building-stratum-to-block-size mappings, wine regions/cultivars/yields, IPPI series, and library figures are all realistic. CSV/TSV exports are shuffled (no artificial sorting), no hidden Excel sheets exist, and no template leftovers appear.
- **Minor non-leaking anomalies noted:**
  - `Parliamentary_Resolution_2027_Housing_Equalization.pdf` metadata `/CreationDate` reads `"D:20261231143000Z'"` with a stray trailing apostrophe after `Z` (minor PDF date-string formatting quirk).
  - Some sampled `release_date` entries in `household_income_survey_blocks_2026.tsv` fall on Slovenian public holidays (`2026-12-25`, `2026-12-26`); automated `extract_date`/`reading_date` timestamps on Dec 25-26 and weekend/holiday residency audits also appear.
  - `field_residency_audits_2024.csv` and `field_residency_audits_2025.csv` have identical total row counts (`24,070` data rows each, i.e., `24,000` base + `70` extra/duplicate rows in both years), a faint synthetic regularity.

### REVIEW verdicts

- **`e_uprava_signs_of_life_2026.csv` (`-0.6775` in one row `...,Vzhodna Slovenija,Slovenj Gradec,EUPRAVA_DIGITAL,-0.6775,-0.8432,-1.0457`)**: `harmless` - Routine single continuous 4-decimal z-score observation (`postal_receipt_index`) among 100,320 rows x 3 continuous index columns (~300,960 draws); indistinguishable from random background values and reveals nothing.
- **`household_income_survey_blocks_2026.tsv` (`25080` appearing as block mean `25080.96`)**: `harmless` - Routine single continuous euro block-mean income draw out of 25,080 survey blocks spanning roughly EUR 9,900-52,000; unflagged and indistinguishable from surrounding survey observations.
- **`household_income_survey_blocks_2026.tsv` (`36000` appearing as block mean `36000.62`)**: `harmless` - Observed at line 63 (`BLK-2026-006304`, Ljubljana, `DUPLEX_TRIPLEX`, 3 households, `36000.62` EUR); sits squarely in the densest part of the 25,080-block income distribution and conveys no answer information.
- **`Parliamentary_Resolution_2027_Housing_Equalization.pdf` (statutory terms `municipal`, `entitlement`, `liability`, `primaryshare`, `activeocc`, `strictly`)**: `harmless` - All six terms appear solely as official legal definitions, formula identifiers, and strict-inequality statutory thresholds (`strictly below EUR 35,000`, `strictly below EUR 195.0 million`). Confirmed via both text dump and direct PDF visual review that the PDF names no statistical method, estimator, adjustment, or hidden distortion.
- **`Parliamentary_Resolution_2027_Housing_Equalization.pdf` (naming `Zahodna Slovenija`, `Vzhodna Slovenija`, and Tier I-IV brackets)**: `harmless` - Section 1 states the certified cadastral dwelling counts for both NUTS-2 treasuries (`420.0k` and `440.0k`) and Section 3 separately defines the four generic left-inclusive reserve brackets (`195.0 / 238.0 / 290.0 / 335.0` EUR M) with independent regional assignment; it neither ranks the regions nor assigns either to a tier.
- **`cadastral_dwelling_frame_2027.xlsx` (naming `Zahodna Slovenija`, `Vzhodna Slovenija` beside certified dwelling counts)**: `harmless` - Both visible sheets (`NUTS2_Treasury_Summary`, `Municipal_Cadastral_Stock`) contain only certified CY 2027 dwelling counts and national stock share formulas (`=SUMIF`, `=SUM`, `=D5/$D$7`); no reserve tiers, liabilities, scores, or rankings appear.
- **`municipal_meter_registry_2026.sqlite` (naming `Zahodna Slovenija`, `Vzhodna Slovenija` in `dwellings` table)**: `harmless` - The `dwellings` table stores only geographic lookup keys (`dwelling_id`, `treasury`, `municipality`, `cadastral_zone`) linking the 108,000 meters in `meters` and 12 `utility_operators` to each treasury; no occupancy labels, liabilities, scores, rankings, or tier assignments exist.

Verdict: CLEAR
