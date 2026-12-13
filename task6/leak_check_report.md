# leak check, task6

**Verdict: REVIEW.** 11 files read, 209 golden figures and 7 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, standard, result, corundum-ref-, individual, golden, alumina-dense, cross-regime, invariance, observes, target, clumps, metrology, instruction, following, per-formulation, candidates, variant, spread, zirconia-core, silicon-nitride, reflex, rigorous, zero-free-parameter, volterra

## 1 file names (REVIEW 1)
- **REVIEW** `iso_17025_lab_accreditation_schedule.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `VKF_TQ_2027_Qualification_Standard.pdf`: golden figure 3.1 appears: ...Survival Formula, Decision Rule, and Deliverables 3.1 Composite Series-System Survival Identity. Each c...
- **REVIEW** `VKF_TQ_2027_Qualification_Standard.pdf`: carries 25 of 30 distinctive words of the committed call: "Three of Vasteras Keramik och Fiber AB's five candidate 2027 ceramic insulator formulations clear the 70.0% type-qualifi"

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `VKF_TQ_2027_Qualification_Standard.pdf`: 7 of 25 stump-paragraph terms appear (standard, corundum-ref-, individual, alumina-dense, metrology, zirconia-core); read whether the document names the move
- **REVIEW** `materials_qualification_circular_dec2026.docx`: 3 of 25 stump-paragraph terms appear (standard, corundum-ref-, metrology); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Audited in foreground from a fresh unzip of `target.zip` (`5b92fe8b7ab91040fdd05b27ff2784b7`) alongside `prompt.txt` (`e9978c20614837ce8445d5a4f842d1de`) across all 11 shipped files without consulting `DESIGN_NOTE.md`, `submission.md`, or `generator/`.

### Questions 1 to 6

1. **A method or step announced:** none. `VKF_TQ_2027_Qualification_Standard.pdf` defines only the statutory physical quantities (`p_pore,g` true 3D spherical internal pore diameter `> 60.0 um` from `35.0 um` thin sections; `p_early,g` single individual ceramic bushing failure `<= 400.0 h` from `m = 4` parallel steady-state racks; `nu_seam,g` individual micro-delaminations `> 45.0 mm` per metre from `12.0 m` line-scan strips where overlapping defects merge into contiguous dark bands), the multiplicative series-system survival formula `R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-0.095 * nu_seam,g)` against the unrounded `0.700` (`70.0%`) floor, hardware unit normalization (`um_per_pixel` and `unit_to_hours_divisor`), and Section 3.3 cross-regime calibration consistency on `Corundum-Ref-2025`. Neither the PDF nor `materials_qualification_circular_dec2026.docx` mentions Bach, Wicksell, Saltykov, Volterra, Abel, Cox, Smith, Palm, Matheron, Hall, Boolean models, vacancy covariance, or Richardson-Lucy EM.
2. **Candidates already ranked:** none. `qualification_spec_2027.json` lists only the five candidate formulation names (`Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`, `Mullite-Fiber`, `Spinel-Matrix`), `Corundum-Ref-2025`, and the statutory thresholds under `PROVISIONAL_DRAFT_2026-09-14` (superseded) and `RATIFIED_2026-12-15` (governing). No file scores, ranks, or flags any formulation.
3. **A helper-only artifact:** none. Every file is an authentic Swedish ceramic-qualification laboratory record (two-page standard PDF, QA lab close-out circular DOCX, specification JSON, metrology SQLite database, petrography CSV, busbar endurance CSV, optical seam scan TSV, extrusion strip log CSV, Nord Pool SE3 kiln tariff XLSX, incoming raw oxide powder purity certificates JSON, and SWEDAC ISO/IEC 17025 audit calendar TXT). No data dictionary, readme, manifest, or helper note exists.
4. **An answer leak:** none. Zero golden percentages, survival probabilities, delamination rates, or qualification counts/statuses appear in any file.
5. **A filed sentence read literally:**
   - `VKF_TQ_2027_Qualification_Standard.pdf` Section 1.3: "Raw micrograph pore spans (apparent_diameter_px) in thin_section_microscopy_2026.csv shall be converted to microns (um) by multiplying by each objective's calibrated um_per_pixel factor in the microscope_objectives table of metrology_register.sqlite. Raw busbar controller readings (elapsed_reading) in busbar_rack_trip_log_2026.csv shall be placed on a common hour basis by dividing by unit_to_hours_divisor in rack_controllers of metrology_register.sqlite (1.0 for ABB-PLC-V2 logging hours; 60.0 for ABB-PLC-V3 logging minutes)." Literal effect: pins exact instrument unit scaling before statistical analysis without giving away any inverse operator or result.
   - `VKF_TQ_2027_Qualification_Standard.pdf` Section 3.1-3.2: "R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-0.095 * nu_seam,g) ... a formulation qualifies if and only if R_sys,g >= 0.700 and fails if R_sys,g < 0.700." Literal effect: fixes the contractual combination rule and unrounded threshold cleanly while leaving all three distributional estimation problems open.
6. **One thing:** none. Conforming microscope magnifications, PLC time units, and the ratified JSON revision cleans the raw records but solves none of the three independent statistical inverse problems (2D finite-slab silhouette unfolding, unlabelled 4-unit steady-state superposed renewal deconvolution, and 1D coalescing-clump vacancy covariance inversion).

### Realism and dates

none. All dates across SQLite, CSV, TSV, JSON, XLSX, DOCX, PDF, and TXT fall strictly on or before `2026-12-31` (max data dates: `2026-11-27` microscopy, `2026-12-05` extrusion strips, `2026-12-18` powder certs, `2026-12-09` SWEDAC schedule; zero dates > `2026-12-31`). Container audit passes with `0 FAIL, 0 WARN` (three distinct document authors: Karl Andersson on PDF, Arne Larsson on DOCX, Rune Johansson on XLSX; distinct timestamps across all 11 files). Both PDF pages render cleanly with zero clipping.

### REVIEW verdicts

- `iso_17025_lab_accreditation_schedule.txt` (Sweep 1): **harmless** -- authentic SWEDAC ISO/IEC 17025 annual instrument audit calendar (`SWEDAC-LAB-4819`, prepared by Arne Larsson); contains no dataset description or analytical guidance and is excluded from the survival score by VKF-TQ-2027 Section 1.2.
- `VKF_TQ_2027_Qualification_Standard.pdf` golden figure `3.1` (Sweep 3): **harmless** -- coincidence between Section heading `3.1 Composite Series-System Survival Identity` and a 1-decimal number in `submission.md` (not a golden figure).
- `VKF_TQ_2027_Qualification_Standard.pdf` 25 of 30 call words (Sweep 3): **harmless** -- shared proper nouns and statutory terms (`Vasteras Keramik och Fiber AB`, `70.0%`, `type-qualification survival floor`, and the five candidate names); the PDF states zero qualification outcomes, counts, or survival scores.
- `VKF_TQ_2027_Qualification_Standard.pdf` (Sweep 4, 7 terms: `standard, corundum-ref-, individual, alumina-dense, metrology, zirconia-core`): **harmless** -- ordinary proper nouns and domain definitions; never names or hints at any statistical estimator or inverse method.
- `materials_qualification_circular_dec2026.docx` (Sweep 4, 3 terms: `standard, corundum-ref-, metrology`): **harmless** -- ordinary internal QA circular language summarizing hardware cutovers and the `Corundum-Ref-2025` calibration campaigns; zero method or answer leaks.

### Final Verdict: CLEAN
