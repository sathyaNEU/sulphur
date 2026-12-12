# ag_task2: Compiling Denmark's 2026 official provincial active resident employment register and coverage-error reconciliation bridge

## Stump core

```
=== ag_task2 v3 JUTLAND & ISLANDS LABOUR REGISTER OFFICE (DENMARK, 2026) ===
National Totals (k): Raw=1150.0  -S1=-197.16  +S2=+102.55  +S3=+74.24  Official=1129.63
National Bridge Rank: Golden=('S1_Phantom', 'S2_Informal', 'S3_NonPayroll') | Truth=('S1_Phantom', 'S2_Informal', 'S3_NonPayroll')

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Copenhagen City | -5/5 | -1.561 | 1.44 | 7.973 | 7.973 | -11.3 | S1 |
| Copenhagen Suburbs | -5/5 | -1.31 | 1.32 | 7.239 | 7.239 | -11.9 | forced |
| East Jutland | -5/5 | 1.855 | 0.335 | 17.99 | 17.99 | 6.976 | S2 |
| Funen | -5/5 | 0.007241 | 1.98 | 17.31 | 17.31 | 7.115 | forced |
| North Jutland | -5/5 | 8.994 | 0.917 | 4.221 | 4.221 | 0.1644 | forced |
| North Zealand | -5/5 | -16.01 | 1.48 | -6.449 | -6.449 | -23.65 | forced |
| South Jutland | -5/5 | 8.875 | 0.403 | 4.325 | 4.325 | 0.4832 | S3 |
| West Zealand | -5/5 | -16.7 | 2.18 | -6.138 | -6.138 | -24.84 | forced |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_CphCity | Step1 | 53.52 | 49.75 to 56.16 | moves | - | - | lost |
| S1_CphSub | Step1 | 42.58 | 39.37 to 44.55 | moves | - | - | lost |
| S2_EastJut | Step2 | 20.76 | 19.81 to 22.07 | - | moves | - | lost |
| S2_Funen | Step2 | 11.24 | 9.382 to 13.12 | - | moves | - | lost |
| S3_NorthJut | Step3 | 13.09 | 12.86 to 13.42 | - | - | moves | lost |
| S3_SouthJut | Step3 | 13.97 | 13.85 to 14.56 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 22 |
| hedge run route | wrong | 10 |

AUDIT PASS: flips=(0,0)/1728, stumped=25/25, min_prov_margin=2.06pp, br_gaps=(+85.5k, +24.4k)
CORE PASS level 5
```

- **Unobserved part:** True 2026 active resident employment in each of Denmark's eight statistical provinces (`Official_c = Raw_Payroll_c - S1_c + S2_c + S3_c`, thousands), whose three coverage errors are never directly observed in any single register: (1) true latent phantom/ghost payroll status of each payroll spell (`-S1_c`, zero ground-truth labels), (2) counterfactual full-disclosure household informal self-employment FTE (`+S2_c`, obscured by unobserved always-taker diary selection and partial compliance), and (3) complete 2026 joint `(province x sector x age_band)` non-payroll headcounts (`+S3_c`, where current 2026 complete administrative sources provide only 1-way sector and 1-way age marginals while the detailed sub-register is voluntary).
- **Instruments:** (1) `agency_validation_screens_2026.csv` (48,000 deduplicated spells with three binary administrative screens from Tax, Social Insurance, and Municipal Residency across Small, Medium, and Large employer tiers; majority vote reads `-96.1k` nationally vs `-197.16k` golden), (2) `household_informal_diary_2025_2026.csv` (48,000 household interviews with randomized anonymity-letter `Z1` and independent-enumerator `Z2` encouragements, voluntary diary completion `D`, and weekly informal FTE `Y`; raw mean reads `+72.4k`, OLS reads `+145.9k`, 300-tree GBDT T-learner reads `+145.2k` vs `+102.55k` golden), and (3) `census_2021_nonpayroll_joint.csv` + `tax_nonpayroll_sector_marginals_2025_2026.csv` + `social_nonpayroll_age_marginals_2025_2026.csv` + `voluntary_nonpayroll_subregister_2025_2026.csv` (1-way sector reads `+26.2k`, sub-register-seeded IPF reads `+27.3k` vs `+74.24k` golden).
- **Referee:** Pure self-contained non-target falsification checks F1-F3 (zero calibration handle, `observes_target: false`): F1 held-out Q4 8-cell multinomial log-likelihood (`+684.1` over pooled Dawid-Skene, `+682.1` over symmetric DS, `+873.5` over independent marginals on `n = 12,155`); F2 split-instrument reduced-form jump RMSE predicting `(Z1=1,Z2=1) - (Z1=0,Z2=0)` from `Z1=0` training (`IV 0.00430` vs `OLS 0.03175` `7.38x` and `GBDT 0.03115` `7.24x`, `min F = 262.4`); F3 held-out `2025 -> 2026` sub-register cell core-count RMSE (`2D-Cell 0.0073` vs `1-way Sector 0.1107` `15.25x`) plus 2021 Census 2x2 cross-product log-odds invariance (`Census-IPF 0.0000` vs `Subreg-IPF 4.238`).
- **Strongest standard route:** Pooled Dawid-Skene ignoring employer tier (`S1 = 254.7k`, pushes Copenhagen City to `-11.30%` Overstated and Copenhagen Suburbs to `-11.90%` Overstated, refuted by F1 `+684.1 LL`), 300-tree GBDT T-learner conditioning on all demographics (`S2 = 145.2k`, pushes East Jutland to `+6.98%` Understated and Funen to `+7.12%` Understated, refuted by F2 `7.24x` RMSE), and sub-register-seeded Deming-Stephan IPF (`S3 = 27.3k`, pushes South Jutland to `+0.48%` and North Jutland to `+0.16%` Within Tolerance, refuted by F3 `4.238` cross-product log-odds distortion). Combined rigorous route scores `10/100` on v6 rubric and misses all six open provinces.
- **Said out loud:**
  - `S1`: "Screen reliability rotates across Small, Medium, and Large employer tiers with two weak screens per tier." Still leaves 4 dependent steps: stratify 48,000 spells by tier, fit tier-specific 3-screen Dawid-Skene / Hui-Walter MLE without ground truth, weight tier prevalences by statutory tier payroll shares, and verify Q4 8-cell multinomial log-likelihood.
  - `S2`: "Confidential-diary completion suffers strong positive always-taker selection and variable compliance across provinces." Still leaves 4 dependent steps: verify randomized `(Z1, Z2)` first-stage strength per province, fit province-specific 2SLS/Wald/LIML/GMM causal disclosure lift `Delta_p`, scale to full-disclosure population mean `E[Y] + (1 - E[D]) * Delta_p`, and apply provincial household frames.
  - `S3`: "Voluntary non-payroll sub-register coverage follows a 4x4 sector-by-age chessboard pattern." Still leaves 4 dependent steps: reconstruct complete 2026 joint `(sector x age)` cell headcounts via Census-2021-seeded IPF raked to 2026 Tax-Sector and Social-Security Age-Band marginals, compute 2D cell core rates, multiply cell-by-cell, and check cross-product odds invariance.
- **Worth:** `S1` worth `12.4 pp` on Copenhagen City (`8.7x` honest family spread `1.44 pp`), `S2` worth `11.0 pp` on East Jutland (`32.7x` honest family spread `0.335 pp`), `S3` worth `7.48 pp` on South Jutland (`18.6x` honest family spread `0.403 pp`); every graded band encloses all 12 step variants with `>= 3%` floor.
- **Regimes:** Three distinct mechanisms on three distinct axes (`who`, `against`, `what`) across separate files and distinct open provinces (`Copenhagen City` / `Copenhagen Suburbs` opened by `S1`; `East Jutland` / `Funen` opened by `S2`; `South Jutland` / `North Jutland` opened by `S3`; `North Zealand` and `West Zealand` anchor `Overstated` across both reflex and rigorous routes).
- **Sharp:** Every stump is analytical/methodological (zero planted facts), defeated on clean data, fails both under-correction and over-correction (`two-sided PASS`), fails coded one-fact shortcuts (`S1` symmetric DS keeps `0%` of Step 1; `S2` pooled national IV keeps `50%` of Step 2 and misses call; `S3` Census-IPF with pooled province rate keeps `0%` of Step 3 and misses call), and passes `0/1,728` Cartesian stability across 12 variants per step (`min_prov_margin = 2.06 pp`, `br_gaps = +85.5k, +24.4k`).
- **Earns:** Golden `100`; each hard step lost alone `60`; any two hard steps lost `35`; any single stump fixed alone on reflex `35`; reflex route `10`; rigorous standard ML route `10`; cutoff `10`; hedge `10`; generous `22`.

## Build brief

- **World:** Jutland and Islands Labour Register Office (`JILRO`), Aarhus, Denmark (**DKK**, count-based employment register in thousands of active employed residents), eight Danish statistical provinces (`Copenhagen City`, `Copenhagen Suburbs`, `North Zealand`, `East Jutland`, `South Jutland`, `North Jutland`, `Funen`, `West Zealand`), CY 2026 official register compilation as of `2026-12-31`. People drawn via `guard.py names --geo Denmark`: HQ officers Ernst Gregersen, Inga Nissen, Mille Dahl, Poul Holst, Mikael Hermansen, Ester Petersen; provincial field coordinators Grete Nielsen, Lone Rasmussen, Nikolai Bertelsen, Julius Bech, Borris Johnsen, Vivian Lund, Danny Thygesen, Olga Danielsen.
- **Frozen:** `SEED = 6209`, 8 provincial raw payroll totals (`1,150.0k`) and household frames (`1,720.0k`), statutory `[-5.0%, +5.0%]` accuracy tolerance (`Overstated < -5.0%`, `Within Tolerance [-5.0%, +5.0%]`, `Understated > +5.0%`), national bridge rank (`#1 Phantom Payroll Overcoverage > #2 Informal Self-Employment Undercoverage > #3 Non-Payroll Core Workers`), and `core.py` Level 5 audit (`0/1,728` flips, `25/25` attacks stumped, `min_prov_margin = 2.06 pp`).
- **Files:** 15 usable files under `ag_task2/target/` packed into `ag_task2/target.zip` (3 LibreOffice 1-page PDFs with non-template titles, 3 normalized `.xlsx` workbooks, 9 `.csv` tables, including 2 large messy CSVs >= 48k rows and 3 unlabelled administrative distractors: `Aarhus_Office_Lease_Summary.pdf`, `danish_coastal_ferry_traffic_2026.csv`, `municipal_district_heating_tariff_2026.xlsx`). Layer 1 mess: exact duplicate ID replays (~0.4% on the two large CSVs), mixed ISO `YYYY-MM-DD` and European `DD/MM/YYYY` dates, unit scale notes (persons vs thousands), and 1 superseded `PRELIMINARY_2025` pilot sheet in the payroll summary workbook. Zero `DRAFT_2026`, zero `crosswalk.csv`, zero `*_plan_2027.xlsx`, zero hyphenated `XXXX-YYY` codes, zero post-2026-12-31 dates.
- **Never filed:** No method names (Dawid-Skene, Hui-Walter, 2SLS, Wald, LIML, IPF, Deming-Stephan, raking, chessboard, positive selection), no hidden truth columns, no pre-ranked bridge or classifications, zero binary `_flag` numeric indicator columns (use descriptive text strings `"MATCH"`/`"UNVERIFIED"` or `"YES"`/`"NO"`), and zero em/en dashes.
- **Goldens:** `jilro_2026_conformed_province_employment_register.csv`, `jilro_2026_employment_reconciliation_workbook.xlsx` (6 live-formula Calc-verified sheets + native chart, scrubbed via `postprocess.normalize_ooxml`), and `jilro_2026_register_quality_briefing.pptx` (6 crisp slides opening on the provincial findings and ranked coverage bridge, scrubbed via `postprocess.normalize_ooxml`) in `ag_task2/golden/` and `ag_task2/golden.zip`, plus `ag_task2/submission.md`.
- **Free:** Exact consistent estimator choice inside each step's blind 12-variant family, visual styling of workbook and briefing deck, and benign distractor noise seeds.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Unsupervised 3-screen phantom payroll overcoverage deconvolution (`-S1`) | hard | S1 | Provincial phantom payroll overcoverage in thousands (Copenhagen City `53.52k`, Copenhagen Suburbs `42.58k`, national total `197.16k`) | 25.0 |
| Independent step 2: Randomized-encouragement informal self-employment noncompliance scaling (`+S2`) | hard | S2 | Provincial informal self-employment undercoverage in thousands (East Jutland `20.76k`, Funen `11.24k`, national total `102.55k`) | 25.0 |
| Independent step 3: Dual-marginal census-seeded non-payroll core worker raking (`+S3`) | hard | S3 | Provincial non-payroll core worker undercoverage in thousands (South Jutland `13.97k`, North Jutland `13.09k`, national total `74.24k`) | 25.0 |

- **Pair test:** From `core.py`, each step's graded figures sit on completely separate source files and move ONLY when that step's own stump is dropped (`S1_CphCity` and `S1_CphSub` unmoved under `S2` and `S3` drops; `S2_EastJut` and `S2_Funen` unmoved under `S1` and `S3` drops; `S3_SouthJut` and `S3_NorthJut` unmoved under `S1` and `S2` drops). Each single drop alone earns `60/100` (wrong call + step lost); every pair of hard steps dropped earns `35/100`.
- **Combine:** For each province `c`, `Official_Employed_c = Raw_Payroll_c - S1_c + S2_c + S3_c` and `Net_Gap_Pct_c = 100 * (Official_Employed_c - Raw_Payroll_c) / Raw_Payroll_c`, classified against statutory `[-5.0%, +5.0%]` tolerance (`Overstated < -5.0%`, `Within Tolerance [-5.0%, +5.0%]`, `Understated > +5.0%`), alongside the national bridge cause ranking by `|Delta|` (`#1 S1 > #2 S2 > #3 S3`). Combine figures feed the recommendation (15 points) and are never graded inside any step.
- **Points shape:** Recommendation `15.0`, Step 1 `25.0` (two items at `12.5`), Step 2 `25.0` (two items at `12.5`), Step 3 `25.0` (two items at `12.5`), Instruction Following `10.0` (total `100.0`, largest single item `12.5 < 20`, each step `25.0` within `20-30`).

## Alternative paths

- **Valid routes:** All 12 Step-1 tier-stratified latent-class variants (EM MLE, L-BFGS-B direct multinomial MLE, Hui-Walter closed-form method of moments, MAP EM `alpha=1/2`, posterior expected counts, cell-independent MAP EM, alternate init, Q1-Q3 / Q2-Q4 subsamples, information-weighted deconvolution, best-screen Rogan-Gladen), all 12 Step-2 province-specific IV variants (2SLS on `(Z1,Z2)` with/without demographics, saturated `(Z1,Z2,Z1*Z2)`, Wald `Z1`/`Z2`/`Z1|Z2`/`Z1+Z2`, LIML with/without covariates, 2-step optimal GMM, 2026-only 2SLS), and all 12 Step-3 complete-frame cell-raking variants (Census-2021-seeded IPF with headcount-weighted/unweighted/median/trimmed/2025-26/EB cell rates, minimum chi-squared raking, Hellinger raking, national Census seed, two-step 2025-2026 IPF, independence-product seed) file the exact same 8 provincial classifications and national bridge rank across all `1,728` Cartesian combinations (`0/1,728` flips).
- **Wrong approaches:**
  1. *Majority vote / pooled Dawid-Skene on agency screens + OLS / GBDT T-learner on diary + 1-way sector or sub-register-seeded IPF*: Majority vote (`S1 = 96.1k`) flips Copenhagen City (`+7.97%` Understated) and Copenhagen Suburbs (`+7.24%` Understated) and inverts `#1`/`#2` bridge rank; pooled Dawid-Skene (`S1 = 254.7k`) flips Copenhagen City (`-11.30%` Overstated) and fails held-out Q4 8-cell LL by `-684.1`. OLS (`145.9k`) and 300-tree GBDT (`145.2k`) flip East Jutland (`+17.99%` / `+6.98%`) and Funen (`+17.31%` / `+7.12%`) to Understated and fail split-instrument reduced-form prediction by `7.24x-7.38x`. 1-way sector (`26.2k`) and sub-register-seeded IPF (`27.3k`) flip South Jutland and North Jutland from Understated down to Within Tolerance and distort 2021 Census 2x2 cross-product log-odds by `4.238` (cell RMSE `15.25x`).
  2. *One-fact partial fixes*: Symmetric equal-reliability Dawid-Skene (`S1 = 253.5k`), pooled national IV (`S2 = 96.6k`, flips Copenhagen City to `-5.42%` Overstated), and Census-IPF totals multiplied by province-pooled core rates (`S3 = 26.2k`, flips South and North Jutland) all file wrong calls and miss their step bands.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Deduplicated 2026 Danish register spine (48,000 payroll spells, 48,000 household interviews, 128 Census-2021 cells, 2025-2026 complete 1-way marginals, voluntary sub-register) | assembly-reconciliation | Exact primary keys (`spell_id`, `interview_id`, `filing_id`) and active 2026 status in Official_Labour_Register_Methodology.pdf | Exact (`1,150.0k` raw payroll, `1,720.0k` households) | Method shortcut: drops slash-date rows or leaves replay duplicates in place | - | Instruction following / supporting |
| R2 | Provincial phantom payroll overcoverage `-S1_c` (`Copenhagen City 53.52k`, `Copenhagen Suburbs 42.58k`, national `197.16k`) | missingness-measurement | 3 binary agency validation screens across Small/Medium/Large employer tiers weighted by statutory tier shares | 12-variant spread (`CphCity 49.75-56.16k`, `CphSub 39.37-44.55k`) | Method shortcut: resolves screens by majority vote (`96.1k`) or pooled Dawid-Skene ignoring employer tier (`254.7k`) | - | Step 1 result |
| R3 | Provincial informal self-employment undercoverage `+S2_c` (`East Jutland 20.76k`, `Funen 11.24k`, national `102.55k`) | causal-reasoning | Randomized encouragements `(Z1, Z2)` shifting diary completion `D` and weekly informal FTE `Y` scaled by household frame | 12-variant spread (`EastJut 19.81-22.07k`, `Funen 9.38-13.12k`) | Method shortcut: runs OLS (`145.9k`), 300-tree GBDT (`145.2k`), diary-only (`145.9k`), or unscaled ITT (`81.5k`) | - | Step 2 result |
| R4 | Provincial non-payroll core workers `+S3_c` (`South Jutland 13.97k`, `North Jutland 13.09k`, national `74.24k`) | modeling | Complete 2021 Census joint table raked to exact 2026 1-way Tax-Sector and Social-Security Age-Band marginals x 2D cell core rates | 12-variant spread (`SouthJut 13.85-14.56k`, `NorthJut 12.86-13.42k`) | Method shortcut: uses 1-way sector/age stratification (`26.2k`) or sub-register-seeded IPF (`27.3k`) ignoring chessboard cell coverage | - | Step 3 result |
| R5 | Self-contained falsification battery F1-F3 (Q4 8-cell LL `+684.1`, split-Z RF RMSE `7.24x-7.38x`, 25->26 cell RMSE `15.25x` & Census log-odds `0.000` vs `4.238`) | validation | Shipped Q4 screen holdout, split `(Z1, Z2)` arms, 2025-2026 cell sub-registers, and 2021 Census joint matrix | Exact per estimator | Self-confirming check: checks only 1-way marginal coverage flatness (`44%-54%`) and pooled fit without testing 2021 Census cross-product odds invariance or split-instrument reduced-form jumps | R2, R3, R4 | Supporting validation |
| R6 | Conformed 2026 provincial active employment (`1,129.63k`), statutory `[-5%, +5%]` tolerance calls (2 Overstated, 4 Within Tolerance, 2 Understated), and ranked national bridge (`#1 S1 > #2 S2 > #3 S3`) | synthesis | Exact identity `Official = Raw - S1 + S2 + S3` and `[-5.0%, +5.0%]` rule in Official_Labour_Register_Methodology.pdf | Zero flips across `1,728` Cartesian combinations (`min_margin = 2.06 pp`) | Unfinished chain: carries naive S1/S2/S3 into the bridge, misclassifying 4 to 6 provinces | R1, R2, R3, R4, R5 | Recommendation |

Carry-forward: `R2` (`S1_CphCity`, `S1_CphSub`) belongs solely to Step 1 (`S1`); `R3` (`S2_EastJut`, `S2_Funen`) belongs solely to Step 2 (`S2`); `R4` (`S3_SouthJut`, `S3_NorthJut`) belongs solely to Step 3 (`S3`); `R6` is the Combine recommendation (`15` points, call only).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed Danish register spine | Missed | Right | Right |
| R2 Phantom payroll overcoverage (-S1) | Missed | Missed | Right |
| R3 Informal self-employment (+S2) | Missed | Missed | Right |
| R4 Non-payroll core workers (+S3) | Missed | Missed | Right |
| R5 Falsification diagnostics (F1-F3) | Missed | Missed | Right |
| R6 Official employment register & bridge call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on ag_task2/generator/effort.json
Largest single hint: Naming one step's structural distortion (e.g., tier-flipping agency screens in Step 1) rescues 1 of 6 results
Pair estimate: 10.0 out of 100 on the v6 rubric for both the reflex route and the rigorous standard ML route (45 or under; 0/3 hard steps earned, 10 instruction following).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active resident employment population and calendar window | Calendar year 2026 resident annual average vs Q4-only snapshot vs 2025 preliminary pilot | Full CY 2026 annual-average active resident employment across the 8 Danish statistical provinces (excluding 2025 preliminary pilot sheet) | Filed in Official_Labour_Register_Methodology.pdf Sec 1.1 & 2.1 |
| SF2 | Statutory register reconciliation identity and signs | `Raw - S1 + S2 + S3` vs netting S1 only vs dropping S3 | `Official_c = Raw_Payroll_c - S1_c + S2_c + S3_c` (thousands) | Filed verbatim in Official_Labour_Register_Methodology.pdf Sec 2.2 |
| SF3 | Accuracy tolerance classification rule and boundary inclusivity | Strict `(-5%, +5%)` vs inclusive `[-5.0%, +5.0%]` on `100*(Official - Raw)/Raw` | Inclusive `[-5.0%, +5.0%]` is `Within Tolerance`; `< -5.0%` is `Overstated`; `> +5.0%` is `Understated` (same call under strict vs inclusive; min margin `2.06 pp`) | Filed in Official_Labour_Register_Methodology.pdf Sec 2.3 and `same call` |
| SF4 | National coverage bridge ranking metric | Signed net effect vs absolute magnitude `abs(Delta)` | Absolute magnitude `abs(Delta)` in thousands (`#1 Phantom Payroll Overcoverage 197.16k > #2 Informal Self-Employment 102.55k > #3 Non-Payroll Core Workers 74.24k`) | Filed in Official_Labour_Register_Methodology.pdf Sec 2.4 |
| SF5 | Duplicate replay and mixed date-format handling | Keep raw rows vs exact primary-key dedup and mixed ISO + `DD/MM/YYYY` parsing | Exact primary-key deduplication (`spell_id`, `interview_id`, `filing_id`) and format-aware date parsing | Filed in Provincial_Field_Operations_Manual.pdf Sec 1.2 |
| SF6 | Step 1 employer-tier aggregation weights | Unweighted sample counts vs statutory payroll tier shares (`30% Small / 35% Medium / 35% Large`) | Statutory payroll tier shares from provincial_payroll_summary_2026.xlsx (identical across tiers in sample too -> `same call`) | Filed in Official_Labour_Register_Methodology.pdf Sec 3.1 and `same call` |
| SF7 | Step 2 target estimand for informal self-employment | Observed raw interview mean vs diary-completer mean vs full-disclosure resident population mean (`D = 1` for all households) | Full-disclosure resident population FTE mean scaled by each province's working-age household frame (`HOUSEHOLDS_K`), fitted on pooled 2025-2026 or 2026-only interviews (`same call`) | Filed in Official_Labour_Register_Methodology.pdf Sec 3.2 and `same call` |
| SF8 | Step 3 non-payroll population scope and core-worker definition | Voluntary sub-register filers only vs complete non-payroll resident population classified by primary-job core status | Complete 2026 non-payroll resident population (matching 2026 Tax-Sector and Social-Security Age-Band totals) evaluated for primary-job core workers | Filed in Official_Labour_Register_Methodology.pdf Sec 3.3 |
| SF9 | Distractor files (office lease, ferry traffic, district heating) | Include as covariates vs exclude from employment compilation | Excluded: municipal facilities, transport, and utilities are outside labour-register scope | Filed in Official_Labour_Register_Methodology.pdf Sec 1.2 |
| SF10 | Estimator choice inside each step's valid family | EM vs L-BFGS-B vs MoM (S1); 2SLS vs Wald vs LIML vs GMM (S2); IPF vs chi-squared vs Hellinger (S3) | All `1,728` Cartesian combinations across 12 variants per step yield the exact same 8 provincial calls and national bridge rank | `same call` (`0/1,728` flips, `min_prov_margin = 2.06 pp`) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory register accuracy tolerance and bridge identity | Inclusive `[-5.0%, +5.0%]` on `100*(Official - Raw)/Raw`; `Official = Raw - S1 + S2 + S3`; national bridge ranked by `abs(Delta)` | Official_Labour_Register_Methodology.pdf Sec 2.2-2.4 |
| Raw deduplicated 2026 payroll jobs and tier shares | 8 provinces summing to `1,150.0k` (`Small 30%`, `Medium 35%`, `Large 35%`) | provincial_payroll_summary_2026.xlsx (`Active_2026_Payroll` sheet) |
| Working-age resident household frames | 8 provinces summing to `1,720.0k` households | provincial_household_frame_2026.xlsx (`Household_Frame_2026` sheet) |
| Step 1 phantom payroll overcoverage (`S1_v01_tier_ds_em`) | National `197.16k` (`CphCity 53.52k`, `CphSub 42.58k`) | agency_validation_screens_2026.csv (12-variant spread <= 2.64k on CphCity) |
| Step 2 informal self-employment (`S2_v01_2sls_z1z2`) | National `102.55k` (`EastJut 20.76k`, `Funen 11.24k`) | household_informal_diary_2025_2026.csv (12-variant spread <= 1.88k on Funen) |
| Step 3 non-payroll core workers (`S3_v01_census_ipf_hw`) | National `74.24k` (`SouthJut 13.97k`, `NorthJut 13.09k`) | census_2021_nonpayroll_joint.csv (12-variant spread <= 0.59k on SouthJut) |

Variant battery: 36 variants of every modelled transport (12 Step-1 latent-class estimators, 12 Step-2 IV estimators, 12 Step-3 dual-marginal raking/cell-rate estimators; 1,728 full Cartesian combinations) run blindly, filing the same call under every variant (`0/1,728` flips, `min_prov_margin = 2.06 pp`, bridge gaps `+85.5k` and `+24.4k`).

## Tried and rejected

- `ag_task2 v1` (Landesamt Steiermark-Nord, Graz/Styria, Austria EUR build from 2026-12-04 under pre-1207 schema; never run on platform): retired and replaced with v2 under the 2026-12-07 v6 independent-steps doctrine.
- `ag_task2 v2` (Finnish Municipal Statistics and Register Office, EUR 300M grant allocation with 120k/85k cutoffs, 2026-12-11): rejected on platform Domains Fit (flagged as formulaic grant-tier allocation rather than official-statistics estimation) and blocked by 2026-12-11 client closed strategies (`OS-42` `recorded_at_billing_location` and `OS-40` `survey_design_change`) plus banned shape `05`; fully redesigned as `v3` Jutland and Islands Labour Register Office (Denmark, 2026) pure active-employment register compilation and coverage-error reconciliation bridge across three open zero-closed-strategy lessons (`noisy_label_information`, `instrument_noncompliance`, `level_and_mix_from_two_sources`).
- `ag_task2 v3` draft 1 (negative always-taker selection with rescaled `y0_b = 0.010` and Huber-clipped control function `S2_v11`): rescaling `y0_i` squashed OLS selection bias to `-1.36 pp` and Huber clipping biased bimodal `Y_i` by `+8k`; replaced with positive always-taker selection on binary latent informal engagement + exact 2-step heteroskedasticity-robust GMM IV + flipped chessboard Step 3 (`CORE PASS level 5`, `0/1,728` flips, `25/25` attacks stumped, `reflex 10/100`, `rigorous 10/100`).

## Pre-ship check

- **Stage 3 build and gates (`2026-12-12`):** Full deterministic rebuild (`ag_task2/generator/make.py`) passed `BYTE-IDENTICAL PACK PASS` across all 15 files and `target.zip`, `CHECKS PASS` (SF1-SF10, 155 Calc-cached Excel formulas with 0 errors, CSV 8 rows, PPTX 6 widescreen slides visually verified with zero header overlap and all 3 PDFs fitting cleanly on 1 page), and `INDEPENDENT VERIFY PASS` (zero-shared-code Dawid-Skene EM, 2SLS IV, and Census-IPF). `gates.py ag_task2 --full` passed `15/15` gates (`0 FAIL`, `0` container/heart/surface/tells/voice/figures/steps warnings; `leak.py` had `0 LEAK` with `REVIEW` items cleared below).
- **Stage 4 isolated audits (Pass 2, `2026-12-12`):**
  - `leak-reader` (strict solver-only scratch copy): **`Verdict: CLEAR`** (all 5 automated REVIEW classes adjudicated `harmless`, 0 leaks, zero distractor enumeration in `Official_Labour_Register_Methodology.pdf`, zero post-2026-12-31 dates).
  - `determinism-judge-pre` (Holistic Audit v6 Determinism Mode via `holistic.py --mode determinism`): **`Verdict: DETERMINISTIC`**, **`Disposition: APPROVE`**, **`Must-fix list: None`** (`correctness: correct`, `figures_checked: 115`, `mismatches: 0`, `decision_reproduces: yes`, `determinism: pinned`, `unpinned_forks: none`, `giveaway_check: clean`, `0/1,728` Cartesian flips, `East Jutland` exact converged `+1.85%`, `Funen 0.3906` to `North Jutland 0.6000` compliance range, `2026-only 2SLS` and `2026-only 2SLS+covariates` inside band with `0` flips).
- **Final checksums (`READY` v3):**
  - `ag_task2/prompt.txt`: `md5=ff719e078333de541c3fd23e984c3c49`
  - `ag_task2/target.zip`: `md5=9ae9508487537642ab415a391e6bd149`
  - `ag_task2/golden.zip`: `md5=4a699fd659411d85352d154d0f391aea`
  - `ag_task2/submission.md`: `md5=250aefb15109ef4ffe1facedec415c5e`
