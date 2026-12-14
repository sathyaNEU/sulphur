# leak check, task6

**Verdict: REVIEW.** 12 files read, 90 golden figures and 12 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: peak-automated, missed, core-sorting, cold-chain, throttle, stage-, escalation, standard, deploy, historical, direct, cross-hub, archive, conditional, structural, proximal, unobserved, residual, firmware, result, regional, overload, probabilities, telemetry, dispatch

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 1.3 appears: ...worksheet shall not be used for release gating. 1.3 Scope Exclusions. Commercial energy-clearing reco...
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 3.1 appears: ...mposite Annual SLA Risk Equation and Release Gate 3.1 Multiplicative Annual Risk Index. For each module...
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 1.2 appears: ...ceiling remain in shadow mode for re-engineering. 1.2 Archive Freeze and Parameter Precedence. Historic...

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: 16 of 25 stump-paragraph terms appear (peak-automated, core-sorting, cold-chain, throttle, escalation, standard); read whether the document names the move
- **REVIEW** `vortex_engineering_closeout_memo_dec2026.docx`: 9 of 25 stump-paragraph terms appear (throttle, standard, historical, direct, archive, firmware); read whether the document names the move
- **REVIEW** `prompt`: prompt sentence carries two or more stump terms: 'Deployment gating runs off a reproducible Python script trained on the 2024 to 2026 archives that outputs the 2027 Hub-Maasvlakte predictions in a CSV.'

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Audited in foreground from the freshly unzipped `task6/target.zip` (MD5 `10282f442614312123e1f475fa1be8be`) alongside `task6/prompt.txt` (`5136622995954ad07a7c74d86fecf423`) across all 12 shipped files without consulting `DESIGN_NOTE.md`, `submission.md`, or `generator/`.

### Questions 1 to 6

1. **A method or step announced:** none. `MRGC_2027_Release_Governance_Standard.pdf` states strictly the contractual 2027 target quantities (`p_surge,m` expected fraction of realized 2027 Hub-Maasvlakte shift intervals strictly above `38.0` pts; `C_ctrl,m` expected disruption unit cost in EUR per surge event-block realized under the fixed 2027 Hub-Maasvlakte throttle schedule; `q_esc,m` expected fraction of realized 2027 peak operating windows strictly exceeding `40.0` pts under the fixed 2027 priority bypass schedule), firmware v1-to-v2 transducer gain normalization via `sensor_firmware_calibration_2024_2026.sqlite`, physical hardware/facility facts (closed-loop VFD belt drive with no supervisor input into the motor servo; isolated manual oversize annex hall unconnected to automated bypass or feeder gate), parameter precedence (`RATIFIED_2027` over superseded `PROVISIONAL_OCT2026`), commercial liaison exclusions, and the multiplicative annual SLA risk equation `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + alpha_casc * q_esc,m)` against the unrounded EUR `4.50` million/yr ceiling. Neither the PDF nor `vortex_engineering_closeout_memo_dec2026.docx` mentions invariant causal prediction, anti-causal proxies, Pearl front-door adjustment, mediation, back-door blocking, Gauss-Hermite quadrature, proximal causal inference, negative controls, bridge functions, 2SLS, or unobserved confounders.
2. **Candidates already ranked:** none. `MRGC_2027_Parameters.xlsx` records only the three release modules (`Core-Sorting`, `Cold-Chain`, `Peak-Automated`), module codes, site zones, annualized block volumes (`160,000`, `195,000`, `172,000`), thresholds (`38.0`, `40.0`), cascade multiplier (`1.80`), and annual ceiling (`4.50`) on `RATIFIED_2027` (alongside the superseded `PROVISIONAL_OCT2026` draft). No shipped file ranks, scores, or signals any module's projected SLA risk or Deploy/Hold verdict.
3. **A helper-only artifact:** none. Every shipped file belongs authentically to Rijnveld Datatechniek B.V.'s year-end release governance and engineering handoff (2-page governing standard PDF, Eindhoven engineering handoff memorandum DOCX, ratified parameter workbook XLSX, transducer firmware calibration SQLite register, five-hub historical shift telemetry CSV, 2027 Hub-Maasvlakte shift plan CSV, historical dispatch throttle and belt-speed log CSV, 2027 fixed throttle schedule CSV, five-hub historical peak operations TSV, 2027 fixed peak bypass JSON, Dutch wholesale electricity clearing XLSX, and Rotterdam 2026 quarterly container berth JSON). No readme, manifest, data dictionary, or analytical guide exists.
4. **An answer leak:** none. Zero golden surge probabilities, expected overload scores, fixed-schedule throttle unit costs, peak escalation probabilities, expected peak severities, composite EUR M/yr risk totals, or Deploy/Hold verdicts appear anywhere in `prompt.txt` or `target.zip`.
5. **A filed sentence read literally:**
   - `MRGC_2027_Release_Governance_Standard.pdf` Section 2.1: "Before modeling, all historical sensor channels shall be expressed on the uniform firmware v2 engineering scale by dividing recorded readings by the applicable calibration ratio in sensor_firmware_calibration_2024_2026.sqlite." Literal effect: pins exact unit normalization of legacy `v1` records (`Hub-Alkmaar` and `Hub-Venlo`) onto the uniform `v2` scale before modeling, without prescribing any feature screening, invariance criterion, or tail estimator.
   - `MRGC_2027_Release_Governance_Standard.pdf` Sections 2.2-2.3: states physical hardware and facility architecture (PLC throttle dial acts strictly through the closed-loop VFD belt speed with no floor-supervisor input into the motor drive; 30-minute prior highway feeder queue meter has no direct physical effect on automated escalation given live wave and bypass; oversize manual annex hall has zero mechanical or control linkage to automated bypass or feeder gate). Literal effect: pins the real engineering causal structure of Rijnveld's facilities while leaving every statistical modeling and causal estimation choice completely open.
   - `MRGC_2027_Release_Governance_Standard.pdf` Sections 3.1-3.2: fixes `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + alpha_casc * q_esc,m)` and unrounded comparison against EUR `4.50` million/yr (`< 4.50` Deploy; `>= 4.50` Hold).
6. **One thing:** none. Applying SQLite firmware gain calibration, reading `RATIFIED_2027`, and excluding the two commercial liaison enclosures completes archive hygiene but solves none of the three independent statistical-learning and causal-inference problems (multi-environment cross-hub conditional invariance under OOD shift, interventional fixed-schedule throttle cost under unlogged dock shocks with train-only belt speed, and interventional fixed-bypass peak escalation risk under unlogged regional parcel waves with paired auxiliary site meters).

### Realism and dates

none. All historical timestamps and document dates lie strictly on or before `2026-12-31` (`2024-01-01` through `2026-12-31` across CSV/TSV/XLSX/JSON archives; standard ratified `14 December 2026`; close-out memorandum dated `18 December 2026`); the 2027 Hub-Maasvlakte plan files hold integer `plan_year = 2027` and planned schedules with zero realized 2027 outcomes. Container audit passes with `0 FAIL, 0 WARN` across every Office/PDF file using distinct Dutch personas (`Niels Appelman`, `Timo Brumleve`, `Ceylin Wunderink`, `Norah Lonen`, `Nikki Blom`) and distinct `Europe/Amsterdam` timestamps. Both pages of `MRGC_2027_Release_Governance_Standard.pdf` render cleanly with zero visual defects.

### REVIEW verdicts

- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `3.1` (Sweep 3): **harmless** -- coincidence with Section heading `3.1 Multiplicative Annual Risk Index` in the standard, not an analytical figure.
- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `1.2` (Sweep 3): **harmless** -- coincidence with Section heading `1.2 Archive Freeze and Parameter Precedence` in the standard, not an analytical figure.
- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `1.3` (Sweep 3): **harmless** -- coincidence with Section heading `1.3 Scope Exclusions` in the standard, not an analytical figure.
- `MRGC_2027_Release_Governance_Standard.pdf` (Sweep 4, 16 of 25 terms: `peak-automated, core-sorting, cold-chain, throttle, escalation, standard`): **harmless** -- ordinary module names and governance domain terms required to define the target quantities; zero statistical or causal method names appear.
- `vortex_engineering_closeout_memo_dec2026.docx` (Sweep 4, 9 of 25 terms: `throttle, standard, historical, direct, archive, firmware`): **harmless** -- ordinary engineering handoff vocabulary confirming archive freeze, parameter ratification, firmware retrofit, and physical facility layout; zero statistical method leaks.
- `prompt` (Sweep 4, sentence `'Deployment gating runs off a reproducible Python script trained on the 2024 to 2026 archives that outputs the 2027 Hub-Maasvlakte predictions in a CSV.'`): **harmless** -- plain deliverable requirement specifying a reproducible Python script and CSV output; names zero statistical or modeling techniques.

### Final Verdict: CLEAN
