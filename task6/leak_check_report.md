# leak check, task6

**Verdict: REVIEW.** 11 files read, 42 golden figures and 7 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: active, missed, deconvolution, closure, golden, background, discriminative, archive, gaussian, marginal, variants, rigorous, thermal, records, covariate-adjusted, leaves, variance, observable, observed, renewal, result, specification, reflex, calibrated, cutoff

## 1 file names (REVIEW 1)
- **REVIEW** `antwerp_port_cryogenic_tariff_bulletin.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `SP_Covenant_2027_Specification.pdf`: 6 of 25 stump-paragraph terms appear (active, archive, thermal, records, observable, specification); read whether the document names the move
- **REVIEW** `engineering_operations_circular_dec2026.docx`: 4 of 25 stump-paragraph terms appear (active, archive, thermal, records); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Audited in foreground from a fresh unzip of `target.zip` (`efd1fce97c62b3319f7a619cdd83f8aa`) alongside `prompt.txt` (`03b9a8596dce4865dd342659b9647688`) across all 11 shipped files without consulting `DESIGN_NOTE.md`, `submission.md`, or `generator/`.

### Questions 1 to 6

1. **A method or step announced:** none. `SP_Covenant_2027_Specification.pdf` defines only the contractual quantities (`p_vuln,q > 68.0 MPa`, `lambda_q(T_PM,q)` steady-state annualized unplanned seal failures per skid-year averaged equally across 2,500 active skids, `p_surge,q > 27.0 K` net incremental process thermal rise above concurrent ambient circulation drift), the exposure identity `E_q = 280.0 x lambda_q(T_PM,q) x p_vuln,q x p_surge,q`, hardware scaling (`FW-3.2`, `GEN-1`), outage exclusion (`active_load_mw` blank or zero), and Section 3.2 empirical consistency with observable archives. Neither the PDF nor `engineering_operations_circular_dec2026.docx` mentions any estimation technique, distribution family, deconvolution, frailty, prior shift, or skewness cancellation.
2. **Candidates already ranked:** none. `covenant_2027_schedule.json` lists only the four 2027 quarters with their campaign codes, alloy grades, thermal regimes, and ratified preventive replacement intervals (`720`, `480`, `165`, `110` days). No file scores, ranks, or flags any quarter.
3. **A helper-only artifact:** none. Every file is an authentic organizational record (technical covenant specification, engineering operations circular, metrology/asset SQLite database, pre-campaign inspection CSV, 5-year seal lifecycle CSV, idle circulation TSV, active thermal CSV, ratified schedule JSON, supplier alloy certificates JSON, statutory licensing XLSX, and Antwerp industrial LN2 tariff bulletin TXT). No data dictionary, readme, manifest, or crosswalk exists.
4. **An answer leak:** none. Zero golden percentages, failure rates, exposures, or breaching-quarter determinations appear in any file.
5. **A filed sentence read literally:**
   - `SP_Covenant_2027_Specification.pdf` Section 1.3: "Inline eddy-current indices recorded under firmware FW-3.2 from 2026-07-01 onward are stored in tenth-unit resolution (ten times the bench MPa-equivalent index) and are placed on the common bench scale before evaluation; legacy GEN-1 thermal logger exports carry a +273.15 base offset in active_delta_t_raw that is removed to express net Kelvin rise. Covenant thermal exposure applies to active production operating hours only; scheduled maintenance-outage records where active_load_mw is blank or zero are outside the active operating population." Literal effect: pins exact hardware-unit conformance and active-hour scope (standard operational data hygiene; does not hand over any analytical estimate).
   - `SP_Covenant_2027_Specification.pdf` Section 3.1: "E_q = 280.0 x lambda_q(T_PM,q) x p_vuln,q x p_surge,q (EUR millions annualized) ... Any quarter with unrounded E_q >= 2.40 EUR million breaches the covenant ceiling and requires external standby cover". Literal effect: pins the contractual exposure identity and exact threshold without prescribing how any of the three unobserved distributional quantities is estimated.
6. **One thing:** none. Conforming `FW-3.2`, `GEN-1`, and blank/zero-load outages cleans the archive but settles none of the three independent statistical estimation problems: each of the three risk drivers requires its own substantive distributional analysis (latent target exceedance under paired dual-sensor lab calibration, recurrent-spell renewal under unobserved unit heterogeneity, and separating an incremental process surge distribution from concurrent ambient background).

### Realism and dates

none. All timestamps across SQLite, CSV, TSV, JSON, XLSX, DOCX, PDF, and TXT fall strictly on or before `2026-12-31` (archive freeze). Per-quarter inspection/thermal counts and per-site skid counts are naturally irregular (`Antwerp 742, Ghent 681, Leuven 563, Mechelen 514`), skid IDs use non-constant gaps, PDF renders cleanly on exactly 2 pages with zero clipping, and container audit passes with `0 FAIL, 0 WARN`.

### REVIEW verdicts

- `antwerp_port_cryogenic_tariff_bulletin.txt`: **harmless** -- authentic Antwerp chemical cluster monthly bulk liquid-nitrogen spot and pipeline surcharge reference note (`ACC-LN2-2026-12`, 2026-12-22); contains zero metadata or description of the benchmark files and is excluded from exposure arithmetic by SP-COV-2027 Section 1.2.
- `SP_Covenant_2027_Specification.pdf` (6 generic terms: `active, archive, thermal, records, observable, specification`): **harmless** -- ordinary operational and specification vocabulary ("active high-pressure thermal-process skids", "engineering archives", "observable archive records"); never names or hints at any statistical estimator, model family, or analytical step.
- `engineering_operations_circular_dec2026.docx` (4 generic terms: `active, archive, thermal, records`): **harmless** -- ordinary internal memo language summarizing archive freeze and firmware cutover history across all four Belgian sites; contains zero analytical hints or answer figures.

### Final Verdict: CLEAN
