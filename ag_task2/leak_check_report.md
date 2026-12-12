# leak check, ag_task2

**Verdict: REVIEW.** 15 files read, 136 golden figures and 29 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: jutland, copenhagen, missed, sector, pooled, census, understated, marginals, dawid-skene, overstated, household, informal, screens, spread, golden, complete, voluntary, employer, sub-register-seeded, cross-product, variants, method, result, reflex, rigorous

## 3 answer figures in the pack (REVIEW 11)
- **REVIEW** `Official_Labour_Register_Methodology.pdf`: golden figure -5.0 appears: ...ance, a province with Net Gap (%) strictly below -5.0% is classified as Overstated, a province within [...
- **REVIEW** `Official_Labour_Register_Methodology.pdf`: golden figure 5.0 appears: ...nce, a province with Net Gap (%) strictly below -5.0% is classified as Overstated, a province within [...
- **REVIEW** `household_informal_diary_2025_2026.csv`: golden figure 0.004304 appears: ...STANDARD_STAFF,STANDARD_ONLY,2,49,URBAN,Q4,0.1593,0.004304 HHI-926964,Funen,2026,23/07/2026,NOT_SENT,INDEPEN...
- **REVIEW** `household_informal_diary_2025_2026.csv`: golden figure 0.000000 appears: ...STANDARD_STAFF,STANDARD_ONLY,3,55,URBAN,Q2,0.0000,0.000000 HHI-794735,East Jutland,2026,2026-06-03,SENT,INDE...
- **REVIEW** `household_informal_diary_2025_2026.csv`: golden figure 0.031748 appears: ...DARD_STAFF,STANDARD_ONLY,3,58,NON_URBAN,Q4,1.1747,0.031748 HHI-593456,South Jutland,2026,2026-01-16,NOT_SENT...
- **REVIEW** `household_informal_diary_2025_2026.csv`: golden figure 0.1010 appears: ...NT,STANDARD_STAFF,STANDARD_ONLY,1,45,NON_URBAN,Q4,0.1010,0.002731 HHI-210048,South Jutland,2026,13/09/2026...
- **REVIEW** `household_informal_diary_2025_2026.csv`: golden figure 0.5054 appears: ..._SENT,INDEPENDENT_UNI,STANDARD_ONLY,1,44,URBAN,Q2,0.5054,0.013660 HHI-440282,South Jutland,2025,2025-04-05...
- **REVIEW** `household_informal_diary_2025_2026.csv`: golden figure 0.0816 appears: ...6,SENT,STANDARD_STAFF,STANDARD_ONLY,2,33,URBAN,Q1,0.0816,0.002205 HHI-964130,Copenhagen City,2025,04/09/20...
- **REVIEW** `household_informal_diary_2025_2026.csv`: golden figure 0.4365 appears: ...,STANDARD_STAFF,DIARY_COMPLETED,4,38,NON_URBAN,Q3,0.4365,0.011798 HHI-482945,West Zealand,2026,2026-10-22,...
- **REVIEW** `household_informal_diary_2025_2026.csv`: golden figure 0.4615 appears: ...5,SENT,STANDARD_STAFF,STANDARD_ONLY,4,41,URBAN,Q2,0.4615,0.012472 HHI-851494,Copenhagen Suburbs,2025,2025-...
- **REVIEW** `voluntary_nonpayroll_subregister_2026.csv`: golden figure 0.004304 appears: ...9/2026,Copenhagen Suburbs,Construction Trades,60+,0.004304,0.000054 NPR-26-262477,2026,2026-06-28,Copenhagen...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `Official_Labour_Register_Methodology.pdf`: 10 of 25 stump-paragraph terms appear (jutland, copenhagen, sector, understated, overstated, household); read whether the document names the move
- **REVIEW** `Provincial_Field_Operations_Manual.pdf`: 10 of 25 stump-paragraph terms appear (jutland, sector, census, household, informal, screens); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 9)
- **REVIEW** `provincial_household_frame_2026.xlsx`: names 7 of 29 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `provincial_payroll_summary_2026.xlsx`: names 7 of 29 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `Official_Labour_Register_Methodology.pdf`: names 15 of 29 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `agency_validation_screens_2026.csv`: names 7 of 29 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `census_2021_nonpayroll_joint.csv`: names 7 of 29 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `danish_province_reference_2026.csv`: names 7 of 29 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `household_informal_diary_2025_2026.csv`: names 7 of 29 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `social_nonpayroll_age_marginals_2025_2026.csv`: names 7 of 29 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `tax_nonpayroll_sector_marginals_2025_2026.csv`: names 7 of 29 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `voluntary_nonpayroll_subregister_2025.csv`: names 7 of 29 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `voluntary_nonpayroll_subregister_2026.csv`: names 7 of 29 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No shipped file announces any statistical estimator or modeling move (no mention of latent-class/Hui-Walter/EM models, selection correction/Heckman/IV/control functions, or IPF/raking/post-stratification). The governing notices state only statutory scope, accounting definitions, target estimands, and record-ingestion hygiene:
   - `Official_Labour_Register_Methodology.pdf` (Sec. 1): `"This notice governs the statutory compilation of Denmark's official calendar-year 2026 annual-average active resident employment register across all eight statistical provinces (Copenhagen City, Copenhagen Suburbs, North Zealand, East Jutland, South Jutland, North Jutland, Funen, and West Zealand), closed as of 31 December 2026. All employment quantities are reported in thousands of active employed residents (full-time equivalent basis for informal self-employment, 37 hours per week). Superseded 2025 preliminary pilot schedules are excluded from active 2026 compilation."`
   - `Official_Labour_Register_Methodology.pdf` (Sec. 2): `"Official Active Employment (k) = Raw Payroll Jobs (k) - Phantom Payroll Overcoverage (k) + Informal Self-Employment Undercoverage (k) + Non-Payroll Core Workers (k)"` and `"Each province's percentage register discrepancy is defined as Net Gap (%) = 100 times (Official Active Employment minus Raw Payroll Jobs) divided by Raw Payroll Jobs. Under JILRO's statutory 5 percent accuracy tolerance, a province with Net Gap (%) strictly below -5.0% is classified as Overstated, a province within [-5.0%, +5.0%] inclusive is classified as Within Tolerance, and a province strictly above +5.0% is classified as Understated. For the national reconciliation bridge, the three coverage-error channels are ranked from largest to smallest by their absolute national magnitude in thousands."`
   - `Official_Labour_Register_Methodology.pdf` (Sec. 3): `"Provincial overcoverage equals raw payroll jobs multiplied by the true phantom share, aggregated across Small, Medium, and Large employer tiers using each province's statutory 2026 payroll tier shares."`; `"The provincial target is the full-disclosure resident population mean informal FTE per working-age household (the expected informal FTE across all resident households under complete confidential time-diary disclosure), multiplied by each province's 2026 working-age household frame in thousands."`; `"The provincial target covers the complete 2026 non-payroll resident population matching national tax-sector and social-security age totals, counting only primary-job core workers rather than incidental secondary filings."`
   - `Provincial_Field_Operations_Manual.pdf` (Sec. 1): `"Each unique spell, household interview, or establishment filing must be counted once by its primary identifier. Regional collection desks record audit and interview dates in both ISO (YYYY-MM-DD) and Danish day-first (DD/MM/YYYY) formats; both formats represent valid 2025-2026 records and must be parsed according to format before date filtering."`
   - `Official_Labour_Register_Methodology.pdf` (Sec. 1) also states a general scope boundary without naming any shipped distractor file or topic: `"Compilation is restricted to active labour-market register, household survey, and demographic frames covering working-age residents; general corporate facilities and non-labour municipal administration records sit outside statistical register scope."`

2. **Candidates already ranked (Gate G).** none. Both `provincial_payroll_summary_2026.xlsx` and `provincial_household_frame_2026.xlsx` list the eight provinces in fixed geographic order beside raw baseline counts (`raw_payroll_jobs_k` and `working_age_households_k`), with no derived channel estimates, net gaps, tolerance calls, or rankings.

3. **A helper-only artifact.** none. All 15 shipped files serve genuine organisational or reference functions within JILRO or Danish public administration (methodology notice, operations feed manual, facilities lease memo, baseline frames, administrative microdata/marginals, geographic directory `danish_province_reference_2026.csv`, and non-labour municipal/transport tables). There is no README, data dictionary, or analyst guide.

4. **An answer leak.** none. No provincial official employment total, coverage-channel total, net gap percentage, tolerance classification, or national bridge ranking appears in any shipped file.

5. **A filed sentence read literally.**
   - `Official_Labour_Register_Methodology.pdf` (Sec. 1): `"This notice governs the statutory compilation of Denmark's official calendar-year 2026 annual-average active resident employment register across all eight statistical provinces (Copenhagen City, Copenhagen Suburbs, North Zealand, East Jutland, South Jutland, North Jutland, Funen, and West Zealand), closed as of 31 December 2026. All employment quantities are reported in thousands of active employed residents (full-time equivalent basis for informal self-employment, 37 hours per week). Superseded 2025 preliminary pilot schedules are excluded from active 2026 compilation."` Literal result: fixes the population (active employed residents in the eight named provinces), compilation year (CY 2026, excluding `Preliminary_2025_Pilot`), units (thousands; 37-hour weekly FTE for informal work), and cutoff (31 December 2026).
   - `Official_Labour_Register_Methodology.pdf` (Sec. 2): `"Official Active Employment (k) = Raw Payroll Jobs (k) - Phantom Payroll Overcoverage (k) + Informal Self-Employment Undercoverage (k) + Non-Payroll Core Workers (k)"` and `"Each province's percentage register discrepancy is defined as Net Gap (%) = 100 times (Official Active Employment minus Raw Payroll Jobs) divided by Raw Payroll Jobs. Under JILRO's statutory 5 percent accuracy tolerance, a province with Net Gap (%) strictly below -5.0% is classified as Overstated, a province within [-5.0%, +5.0%] inclusive is classified as Within Tolerance, and a province strictly above +5.0% is classified as Understated. For the national reconciliation bridge, the three coverage-error channels are ranked from largest to smallest by their absolute national magnitude in thousands."` Literal result: fixes the exact reconciliation signs, the Raw Payroll Jobs denominator in Net Gap (%), the inclusive/strict boundary classification thresholds, and absolute national magnitude in thousands as the bridge ranking criterion.
   - `Official_Labour_Register_Methodology.pdf` (Sec. 3): `"Provincial overcoverage equals raw payroll jobs multiplied by the true phantom share, aggregated across Small, Medium, and Large employer tiers using each province's statutory 2026 payroll tier shares."`, `"The provincial target is the full-disclosure resident population mean informal FTE per working-age household (the expected informal FTE across all resident households under complete confidential time-diary disclosure), multiplied by each province's 2026 working-age household frame in thousands."`, and `"The provincial target covers the complete 2026 non-payroll resident population matching national tax-sector and social-security age totals, counting only primary-job core workers rather than incidental secondary filings."` Literal result: fixes the three channel estimands (tier-share-weighted true phantom share, full-disclosure resident household mean informal FTE scaled by the 2026 household frame, and 2026 primary-job core non-payroll headcount reconciled to complete tax-sector and social-security age totals) while leaving all estimation methods open.
   - `Provincial_Field_Operations_Manual.pdf` (Sec. 1): `"Each unique spell, household interview, or establishment filing must be counted once by its primary identifier. Regional collection desks record audit and interview dates in both ISO (YYYY-MM-DD) and Danish day-first (DD/MM/YYYY) formats; both formats represent valid 2025-2026 records and must be parsed according to format before date filtering."` Literal result: fixes exact deduplication on primary IDs (`spell_id`, `interview_id`, `filing_id`) and dual-format date parsing before year filtering.

6. **One thing, and realism.** There is no single file, sentence, column, or planted pattern that makes the task routine. Each part of the prompt turns on substantive statistical analysis rather than reading a single field or following a stated recipe:
   - Phantom Payroll Overcoverage requires inferring true latent phantom shares from three imperfect binary agency screens in `agency_validation_screens_2026.csv` with no physical-audit gold standard, then weighting across employer tiers.
   - Informal Self-Employment Undercoverage requires correcting for selective voluntary diary completion in `household_informal_diary_2025_2026.csv` using pre-contact randomized outreach assignments (`anonymity_letter`, `enumerator_type`) and household covariates to estimate the full-disclosure resident population mean.
   - Non-Payroll Core Workers requires combining 2021 joint census counts (`census_2021_nonpayroll_joint.csv`) with 2026 sector and age marginals (`tax_nonpayroll_sector_marginals_2025_2026.csv`, `social_nonpayroll_age_marginals_2025_2026.csv`) and adjusting voluntary establishment sub-register core shares (`voluntary_nonpayroll_subregister_2026.csv`, with 2025 prior-year context) for non-uniform participation across operational groups.
   - Provincial tolerance calls and the ranked national coverage bridge depend on integrating all three analytical estimates. Preprocessing (deduplication, date parsing, excluding the 2025 pilot sheet and three non-labour distractors) is routine hygiene and does not shortcut any analytical step. Several synthetic-data realism tells appear in the numbers (detailed below), none of which leaks an answer or shortcuts the analysis.

### Realism and dates

- **Dates and temporal consistency (no post-2026-12-31 anomalies):** All effective, document, cutoff, and observed record dates sit on or before 31 December 2026 (`Official_Labour_Register_Methodology.pdf`: 14 December 2026; `Provincial_Field_Operations_Manual.pdf`: 18 December 2026; `Aarhus_Office_Lease_Summary.pdf`: 22 December 2026, with approval 18 December 2026 and ordinary forward-looking references to a 31 December 2029 lease expiry and planned Q2 2027 energy retrofit; `provincial_household_frame_2026.xlsx`: `2026-12-31`; `danish_coastal_ferry_traffic_2026.csv`: `2026-01` through `2026-12`; sampled head/mid/tail rows of the four microdata CSVs all fall in 2025-2026 on or before 30 December 2026). Minor calendar quirk: some sampled administrative audit/filing/interview dates fall on Danish holidays and Sundays (for example, `2026-12-25` in `voluntary_nonpayroll_subregister_2026.csv` line 28, `2026-12-26` in `agency_validation_screens_2026.csv` line 15, and `2025-12-24` in `household_informal_diary_2025_2026.csv` line 48150).
- **Synthetic baseline symmetry (`provincial_payroll_summary_2026.xlsx`, `provincial_household_frame_2026.xlsx`, `danish_province_reference_2026.csv`):** All eight provinces share identical employer-tier shares (`0.30 / 0.35 / 0.35` in 2026; `0.32 / 0.34 / 0.34` in 2025), all 2026 payroll and household frame totals are exact multiples of 5k, and every 2025 pilot payroll figure is exactly `0.965x` the 2026 figure rounded to 1 decimal place. National raw payroll jobs (`1,150k`) are low relative to `1,720k` working-age households and `5,223.5k` residents (`~0.67` payroll jobs per working-age household). Also `danish_province_reference_2026.csv` covers 8 rather than Denmark's 11 NUTS-3 regions (internally consistent with JILRO's notice) and assigns Roskilde as the regional office for `DK022` (West Zealand).
- **Synthetic microdata artifacts (`household_informal_diary_2025_2026.csv`, `voluntary_nonpayroll_subregister_2025/2026.csv`, `census_2021_nonpayroll_joint.csv`, `tax_nonpayroll_sector_marginals_2025_2026.csv`):**
  - `household_informal_diary_2025_2026.csv` records `informal_weekly_hours` to 4 decimal places (down to `0.0013` hours, under 5 seconds/week, on line 24), piles up on exact province-specific `informal_fte_equiv` floors (`0.080000`, `0.078000`, `0.010000`, `0.009000`, `0.008000`), and exhibits a sharp bimodal gap within `DIARY_COMPLETED` rows.
  - `voluntary_nonpayroll_subregister_2026.csv` and `voluntary_nonpayroll_subregister_2025.csv` report establishment worker headcounts as continuous fractions down to thousandths of a worker (`primary_core_workers_k` as low as `0.000025`, or 0.025 workers) with visible 1% lower-ratio clipping (`primary_core_workers_k / reported_workers_k = 0.0100`).
  - `census_2021_nonpayroll_joint.csv` and `tax_nonpayroll_sector_marginals_2025_2026.csv` allocate roughly 25% of each province's non-payroll total to each of the four sectors and age bands, giving dense urban Copenhagen City (`179 sq km`) `10.038k` non-payroll `Agriculture & Maritime` workers in 2026 (more than Professional Contractors in Copenhagen City and more than East Jutland or Funen).
- **Distractor scope phrasing:** `Official_Labour_Register_Methodology.pdf` (Sec. 1) includes `"general corporate facilities and non-labour municipal administration records sit outside statistical register scope"`. While slightly unusual in a labour methodology notice, it does not name any distractor file or specific topic and does not affect analytical difficulty. None of the realism tells above constitutes a leak.

### REVIEW verdicts

- **Statutory tolerance numbers (`-5.0`, `5.0`) in `Official_Labour_Register_Methodology.pdf`**: `harmless` (JILRO's methodology notice must state the statutory 5 percent tolerance band and inclusive/strict boundary definitions referenced in the prompt so provincial classifications are well-defined).
- **Coincidental decimal values in individual rows of `household_informal_diary_2025_2026.csv` (`0.004304`, `0.000000`, `0.031748`, `0.0816`, `0.4615`, `0.1010`, `0.5054`, `0.4365`) and `voluntary_nonpayroll_subregister_2026.csv` (`0.004304`)**: `harmless` (unlabelled single-row microdata observations across 48,184 household interview rows, including routine `0.000000` zero-hour reports, and 16,274 establishment filing rows with continuous 6-decimal `reported_workers_k` around `0.001`-`0.010`; no aggregate or answer context).
- **Domain vocabulary overlap in `Official_Labour_Register_Methodology.pdf` and `Provincial_Field_Operations_Manual.pdf`**: `harmless` (both PDFs serve legitimate JILRO governance and operational feed-documentation purposes; neither names any statistical estimator, announces a modeling move, or names any shipped distractor file or topic).
- **Province lists beside raw baseline counts in `provincial_payroll_summary_2026.xlsx` and `provincial_household_frame_2026.xlsx`**: `harmless` (standard administrative baseline register tables ordered geographically with raw payroll counts, tier shares, and household frames; neither sorts, scores, ranks, or classifies provinces on the decision question).
- **Distractor neutrality and realism (`Aarhus_Office_Lease_Summary.pdf`, `municipal_district_heating_tariff_2026.xlsx`, `danish_coastal_ferry_traffic_2026.csv`)**: `harmless` (none self-excludes, none is enumerated by filename or topic in `Official_Labour_Register_Methodology.pdf`, none carries post-2026-12-31 observation or document dates, and all three read as plausible Danish corporate facilities, municipal utility, and coastal transport records).

Verdict: CLEAR
