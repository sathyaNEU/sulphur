# leak check, ag_task7

**Verdict: REVIEW.** 13 files read, 113 golden figures and 44 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: step-down, occupancy, missed, pg-north, weekly, regional, kaml-riv, vern-val, bipartite, vict-gen, kelo-med, modality, shortcut, conservation, method, auditor, approved, clinical, bed-block, budgeted, anchored, inpatient, statements, transfers, variant

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `pcha_2027_benchmarking_circular.pdf`: carries 3 of 3 distinctive words of the committed call: 'three hospitals in Remediation Required (>= CAD 11,500)'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `pcha_2027_benchmarking_circular.pdf`: 14 of 25 stump-paragraph terms appear (step-down, occupancy, pg-north, weekly, regional, kaml-riv); read whether the document names the move
- **REVIEW** `regional_clinical_systems_note.pdf`: 9 of 25 stump-paragraph terms appear (step-down, occupancy, weekly, regional, approved, clinical); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 2)
- **REVIEW** `pcha_2027_benchmarking_circular.pdf`: names 9 of 44 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `pcha_2027_hospital_gl_and_capacity.xlsx`: names 10 of 44 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `hospital_code_crosswalk.csv`: names 10 of 44 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `regional_clinical_systems_note.pdf`: names 3 of 44 answer-set candidates; confirm it does not rank them on the decision question

## 8 column names (REVIEW 1)
- **REVIEW** `regional_diagnostic_hub_gl_2026.csv`: columns a generator names and an organisation does not: actual_hub_gl_cost

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'which' at 33% of 30 prompts (cap 30%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## Solver's-eye read

**Verdict:** `CLEAR` (Pass 2 isolated solver's-eye leak read across all 14 staged files; all 3 PDFs render cleanly with full text, zero method announcements, zero answer leaks, zero helper-only artifacts, zero Gate G ranking artifacts, zero dates after `2027-01-20`, clinically valid date ordering verified).

### Questions 1 to 6

1. **A method or step announced.** No analytical or statistical method (modality cost deconvolution/regression, nonlinear queueing/congestion curve, or auditor fixed-effects calibration) is announced. Scope, accounting definitions, evaluation points, and Layer 1 ERP-cutover conventions are stated in the governing circular and clinical systems memo:
   - `pcha_2027_benchmarking_circular.pdf` (Sec. 1.2): "each hospital's true 2027 risk-adjusted acute cost per episode equals the exact additive sum of four components (without rescaling diagnostic or transfer streams by CMI): (a) Baseline Direct Inpatient Cost per Reported CMI Unit, defined as total hospital direct inpatient cost divided by total hospital reported CMI units; plus (b) Shared Diagnostic Hub Cost per Acute Episode reconciling actual weekly regional hub general-ledger expenditure across ordered diagnostic modalities; plus (c) Attributed Inter-Hospital Transfer and ALC Wait Cost per Acute Episode evaluated directly at each hospital's budgeted 2027 steady-state step-down occupancy (proj_2027_stepdown_occ in Hospital_Budget_2027) and approved 2027 ambulance and ALC bed-day rates; plus (d) Case-Mix Cost Adjustment equal to total direct inpatient cost per reference-benchmarked CMI unit minus baseline direct inpatient cost per reported CMI unit, anchored to the Provincial Reference Consensus Panel standard at Victoria General Hospital and Kelowna Medical Centre (zero reference discrepancy)."
   - `pcha_2027_benchmarking_circular.pdf` (Sec. 2.1): "All valuations rely strictly on APPROVED 2027 schedule rows in pcha_2027_hospital_gl_and_capacity.xlsx rather than superseded fall planning drafts, with pre-April 2026 legacy facility codes resolved via hospital_code_crosswalk.csv, calendar dates normalized across clinical and financial extracts, and regional hub ledger amounts standardized into Canadian dollars (CAD)."
   - `pcha_2027_benchmarking_circular.pdf` (Sec. 2.2) & `prompt.txt`: requests "cross-specification sensitivity range across alternative empirical estimators" / "cross-specification sensitivity ranges" (deliverable specification; does not name any estimator).
   - `regional_clinical_systems_note.pdf` (Sec. 1-3): documents the legacy CAD 305 flat diagnostic chargeback vs. weekly hub GL statements, Q1 `CAD_K` / legacy-code / DD/MM/YYYY cutover before April 1, 2026, Northern Health's 2027 18-bed consolidation at `SD-NORTH-REG`, and the twelve travelling physician reviewers plus `PROV-REF-PANEL` at Victoria General and Kelowna Medical Centre (operational context only; no statistical procedure announced).
2. **Candidates already ranked (Gate G).** none. No shipped file ranks, scores, or tier-classifies the seven hospitals on risk-adjusted acute cost per episode.
3. **A helper-only artifact.** none. All 13 target files serve standard health-authority operational, financial, IT-cutover, governance, clinical-audit, or ancillary functions (including three unlabelled distractors: `hospital_parking_passes_2026.csv`, `cafeteria_food_service_2026.xlsx`, and `volunteer_auxiliary_report_2026.pdf`).
4. **An answer leak.** none. No hospital cost-per-episode figure, tier assignment, Remediation/Watchlist average, system total, modality unit cost, projected wait cost, or CMI adjustment appears in `prompt.txt` or `target/`. Policy tier cutoffs (`CAD 11,500`, `CAD 9,800`), the legacy flat chargeback (`CAD 305`), and the three requested breakout pairings in `prompt.txt` and Circular Sec. 2.2 do not reveal values, directions, or tier calls.
5. **A filed sentence read literally.**
   - `pcha_2027_benchmarking_circular.pdf` (Sec. 1.1 & 2.1): "covering the APPROVED 2027 acute inpatient volume schedule in pcha_2027_hospital_gl_and_capacity.xlsx" and "All valuations rely strictly on APPROVED 2027 schedule rows in pcha_2027_hospital_gl_and_capacity.xlsx rather than superseded fall planning drafts" -> fixes volumes, `proj_2027_stepdown_occ`, and 2027 rates (`640` CAD/ALC bed-day, `820` CAD/transport) strictly to the seven `APPROVED` rows, excluding the four `DRAFT_REV1` rows.
   - `pcha_2027_benchmarking_circular.pdf` (Sec. 1.2): "exact additive sum of four components (without rescaling diagnostic or transfer streams by CMI)" and "(a) Baseline Direct Inpatient Cost per Reported CMI Unit, defined as total hospital direct inpatient cost divided by total hospital reported CMI units" -> fixes total episode cost as `(a) + (b) + (c) + (d)` with `(a) = sum(direct_inpatient_cost_cad) / sum(coded_cmi)` (ratio of totals, not mean of episode ratios) and no CMI rescaling of `(b)` or `(c)`.
   - `pcha_2027_benchmarking_circular.pdf` (Sec. 1.2(c)): "evaluated directly at each hospital's budgeted 2027 steady-state step-down occupancy (proj_2027_stepdown_occ in Hospital_Budget_2027) and approved 2027 ambulance and ALC bed-day rates" -> fixes component `(c)` to the forward 2027 steady-state occupancy projection rather than 2026 realized historical ALC waits.
   - `pcha_2027_benchmarking_circular.pdf` (Sec. 1.2(d)): "Case-Mix Cost Adjustment equal to total direct inpatient cost per reference-benchmarked CMI unit minus baseline direct inpatient cost per reported CMI unit, anchored to the Provincial Reference Consensus Panel standard at Victoria General Hospital and Kelowna Medical Centre (zero reference discrepancy)." -> fixes `(d)` as the difference between direct cost per benchmarked CMI unit and direct cost per reported CMI unit. Note on literal parsing: because `PROV-REF-PANEL` reviews at `VICT-GEN` and `KELO-MED` in `travelling_auditor_chart_reviews_2026.tsv` show non-zero differences between `coded_cmi` and `auditor_reviewed_cmi`, `(zero reference discrepancy)` fixes the panel's own reviewer bias at zero rather than asserting zero coding discrepancy at those two hospitals.
   - `pcha_2027_benchmarking_circular.pdf` (Sec. 1.3 & 2.2): "using inclusive lower bounds" (`>= CAD 11,500` Remediation Required; `CAD 9,800` to under `CAD 11,500` Peer Watchlist; under `CAD 9,800` Benchmark Efficient) and "unweighted hospital averages for the Remediation Required and Peer Watchlist groups, full-system episode-weighted acute cost per episode across approved 2027 episodes, total 2027 risk-adjusted acute inpatient spend (CAD millions)" -> pins exact tier boundary inequalities, unweighted group means, episode-weighted system average, and total spend scaling.
6. **One thing, and realism.** No single file, sentence, column, or planted pattern makes the task routine. Each requested output turns on independent empirical modeling rather than a single-fact shortcut or rule lookup: (i) inferring heterogeneous modality unit costs from weekly hub GL statements and order mixes (settling Kamloops Riverside's diagnostic spend and all hospitals' component `(b)`), (ii) modeling nonlinear ALC wait response to daily step-down occupancy and projecting to 2027 occupancy targets (settling Prince George Northern's transfer/wait cost and component `(c)`), and (iii) separating hospital CMI coding drift from travelling-auditor strictness/leniency across the overlapping-pair audit graph anchored to `PROV-REF-PANEL` (settling Vernon Valley's case-mix cost adjustment and component `(d)`). Layer 1 cutover cleaning (legacy codes, mixed date formats, Q1 `CAD_K`, `APPROVED` vs. `DRAFT_REV1`) is documented hygiene and does not settle any empirical step on its own.

### Realism and dates

- **PDF integrity and timeline:** All 3 PDFs (`pcha_2027_benchmarking_circular.pdf` dated `2027-01-20`, `regional_clinical_systems_note.pdf` dated `2027-01-16`, `volunteer_auxiliary_report_2026.pdf` dated `2027-01-14`) render cleanly with complete text. Zero anachronistic dates appear after `2027-01-20` across all 14 staged files; inspected records preserve chronological consistency (`admission_date <= order_date <= discharge_date`, `admission_date <= transfer_request_date < discharge_date`, `alc_wait_days < LOS`, `discharge_date < audit_date <= 2027-01-15`). Both workbooks contain only visible sheets with raw values.
- **Minor synthetic-data realism tells (non-leak):**
  - **Thu/Fri/Sat-only admissions (`inpatient_episode_abstracts_2026.csv`):** Sampled admissions across all seven hospitals occur exclusively on Thursdays, Fridays, and Saturdays (days 0-2 of the 52 Thu-Wed weeks starting `2026-01-01`), with zero Sun-Wed admissions all year; `regional_diagnostic_hub_gl_2026.csv` runs 52 weeks through `2026-12-30`, leaving `2026-12-31` uncovered.
  - **Exact round-hundreds 2026 episode counts (`inpatient_episode_abstracts_2026.csv`):** Historical 2026 discharges are numbered contiguously by hospital and match the `APPROVED` 2027 budgeted round-hundreds `episodes_2027` integers exactly (`5200, 3800, 4800, 3400, 2900, 3100, 2800`; 26,000 total).
  - **Clipped lower floor & audit closeout clustering:** `interhospital_transfer_chains_2026.csv` exhibits a frequent hard lower bound at `alc_wait_days = 0.2000`; `travelling_auditor_chart_reviews_2026.tsv` clusters late-2026 audits on `2027-01-15` and orders rows in contiguous `(auditor_id, hospital_id)` blocks of exact round counts (`35`, `65`, `90`, `110`).
  - **Minor naming/wording quirks:** `pcha_2027_hospital_gl_and_capacity.xlsx` includes `_gl_` in its filename though its two tabs are `Hospital_Budget_2027` and `Stepdown_Daily_Occupancy_2026`; Circular Sec. 2.2's phrase "cross-specification sensitivity range across alternative empirical estimators" reads slightly technical for an executive circular.

### REVIEW verdicts

- none
