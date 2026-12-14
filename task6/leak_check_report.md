# leak check, task6

**Verdict: REVIEW.** 12 files read, 91 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: cold-chain, peak-automated, missed, core-sorting, standard, cross-hub, dispatch, historical, deploy, telemetry, pooled, archive, independent, gaussian, probabilities, unlabelled, training, conditional, invariant, covariate-gated, shared-volatility, pearson, poisson-binomial, unconditional, matched

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 3.1 appears: ...mposite Annual SLA Risk Equation and Release Gate 3.1 Multiplicative Annual Risk Index. For each module...
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 1.3 appears: ...t worksheet shall not be used for release gating. 1.3 Scope Exclusions. Commercial energy-clearing reco...
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 1.2 appears: ...ing remain in shadow mode pending re-engineering. 1.2 Archive Freeze and Parameter Precedence. Historic...
- **REVIEW** `maasvlakte_peak_lane_plan_2027.json`: golden figure -0.0085 appears: ....08876,"lanes":[{"lane_id":1,"k03":0.986404,"k04":-0.0085},{"lane_id":2,"k03":1.738381,"k04":0.498646},{"la...

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: 10 of 25 stump-paragraph terms appear (cold-chain, peak-automated, core-sorting, standard, dispatch, historical); read whether the document names the move
- **REVIEW** `vortex_engineering_handoff_memo_dec2026.docx`: 5 of 25 stump-paragraph terms appear (standard, dispatch, historical, telemetry, archive); read whether the document names the move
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

Audited in foreground from freshly unzipped `task6/target.zip` (MD5 `02373be34b737a7b8e92e17b57c9f70d`) alongside `task6/prompt.txt` (`5136622995954ad07a7c74d86fecf423`) across all 12 shipped files without consulting `DESIGN_NOTE.md`, `submission.md`, or `generator/`.

### Questions 1 to 6

1. **A method or step announced:** none. `MRGC_2027_Release_Governance_Standard.pdf` states strictly the contractual 2027 target quantities (`p_surge,m` expected fraction of realized 2027 Hub-Maasvlakte shift intervals strictly above `38.0` pts; `C_ctrl,m` expected 2027 disruption unit cost in EUR per surge event-block across the 2,000 planned slots per module; `q_esc,m` expected fraction of realized 2027 Hub-Maasvlakte 12-lane peak windows with at least 6 of 12 parallel lanes strictly exceeding `32.0` pts in absolute magnitude), firmware v1-to-v2 transducer gain normalization via `sensor_firmware_calibration_2024_2026.sqlite`, parameter precedence (`RATIFIED_2027` over superseded `PROVISIONAL_OCT2026`), commercial liaison exclusions, and the multiplicative annual SLA risk equation `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + alpha_casc * q_esc,m)` against the unrounded EUR `4.50` million/yr ceiling. Neither the PDF nor `vortex_engineering_handoff_memo_dec2026.docx` mentions invariant causal prediction, anti-causal proxies, latent regimes, prior shift, mixture models, EM, BBSE, covariate shift, IWERM, Bayes posterior adaptation, copulas, shared volatility, scale mixtures, tail dependence, Poisson-Binomial, ICC, or heteroskedasticity. Both Step 2 (`dispatch_telemetry_history_2024_2026.csv` and `maasvlakte_dispatch_plan_2027.csv`) and Step 3 (`peak_lane_archive_2024_2026.tsv` and `maasvlakte_peak_lane_plan_2027.json`) carry identical train-and-target feature schemas with zero train-only helper columns.
2. **Candidates already ranked:** none. `MRGC_2027_Parameters.xlsx` records only the three release modules (`Core-Sorting`, `Cold-Chain`, `Peak-Automated`), module codes, site zones, annualized block volumes (`168,000`, `295,000`, `182,000`), thresholds (`38.0`, `32.0`), lane counts (`12` parallel lanes, `>= 6` simultaneous breaches), cascade multiplier (`3.60`), and annual ceiling (`4.50`) on `RATIFIED_2027` (alongside the superseded `PROVISIONAL_OCT2026` draft). No shipped file ranks, scores, or signals any module's projected SLA risk or Deploy/Hold verdict.
3. **A helper-only artifact:** none. Every shipped file belongs authentically to Waalkade Datatechniek B.V.'s year-end release governance and engineering handoff (2-page governing standard PDF, Eindhoven engineering handoff memorandum DOCX, ratified parameter workbook XLSX, transducer firmware calibration SQLite register, five-hub historical shift telemetry CSV, 2027 Hub-Maasvlakte shift plan CSV, five-hub historical dispatch telemetry CSV, 2027 Hub-Maasvlakte dispatch plan CSV, five-hub 5-lane historical peak archive TSV, 2027 Hub-Maasvlakte 12-lane peak window JSON, Dutch wholesale electricity clearing XLSX, and Rotterdam 2026 quarterly container berth JSON). No readme, manifest, data dictionary, or analytical guide exists.
4. **An answer leak:** none. Zero golden surge probabilities, expected overload scores, dispatch unit costs, 12-lane peak escalation probabilities, composite EUR M/yr risk totals, or Deploy/Hold verdicts appear anywhere in `prompt.txt` or `target.zip` (verified by automated sweep across all 12 files and metadata: `0` hits).
5. **A filed sentence read literally:**
   - `MRGC_2027_Release_Governance_Standard.pdf` Section 2.1: "Before modeling, all historical sensor channels shall be expressed on the uniform firmware v2 engineering scale by dividing recorded readings by the applicable calibration ratio in sensor_firmware_calibration_2024_2026.sqlite." Literal effect: pins exact unit normalization of legacy `v1` records (`Hub-Alkmaar` and `Hub-Venlo`) onto the uniform `v2` scale before modeling, without prescribing any feature screening, invariance criterion, or tail estimator.
   - `MRGC_2027_Release_Governance_Standard.pdf` Sections 2.2-2.4: defines the target estimands (`C_ctrl,m` and `q_esc,m` on 12 parallel lanes, `>= 6 of 12` `|lane deviation| > 32.0`) and archive freeze with zero prose hints about any statistical mechanism or modeling technique.
   - `MRGC_2027_Release_Governance_Standard.pdf` Sections 3.1-3.2: fixes `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + alpha_casc * q_esc,m)` and unrounded comparison against EUR `4.50` million/yr (`< 4.50` Deploy; `>= 4.50` Hold).
6. **One thing:** none. Applying SQLite firmware gain calibration, reading `RATIFIED_2027`, and excluding the two commercial liaison enclosures completes archive hygiene but solves none of the three independent statistical-learning problems (multi-environment cross-hub conditional invariance under OOD shift, multi-hub latent-regime prior-shift adaptation on identical 8-feature dispatch telemetry, and covariate-gated shared-volatility 5-to-12-lane tail-copula scaling on zero-correlation parallel peak lanes).

### Realism and dates

none. All historical timestamps and document dates lie strictly on or before `2026-12-31` (`2024-01-01` through `2026-12-31` across CSV/TSV/XLSX/JSON archives; standard ratified `14 December 2026`; handoff memorandum dated `18 December 2026`); the 2027 Hub-Maasvlakte plan files hold integer `plan_year = 2027` and planned schedules with zero realized 2027 outcomes. Container audit passes with `0 FAIL, 0 WARN` across every Office/PDF file using distinct Dutch personas (`Niels Appelman`, `Timo Brumleve`, `Ceylin Wunderink`, `Norah Lonen`, `Nikki Blom`, `Aron Aschman`) and 12 distinct `Europe/Amsterdam` zip timestamps in `target.zip` (3 distinct timestamps in `golden.zip`). Both rendered pages of `MRGC_2027_Release_Governance_Standard.pdf` and all five rendered tabs of `waalkade_vortex_v4_release_audit.xlsx` were visually inspected via `pdftoppm` with zero clipping or visual defects.

### REVIEW verdicts

- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `1.2` (Sweep 3): **harmless** - coincidence with Section heading `1.2 Archive Freeze and Parameter Precedence` in the standard, not an analytical figure.
- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `3.1` (Sweep 3): **harmless** - coincidence with Section heading `3.1 Multiplicative Annual Risk Index` in the standard, not an analytical figure.
- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `1.3` (Sweep 3): **harmless** - coincidence with Section heading `1.3 Scope Exclusions` in the standard, not an analytical figure.
- `maasvlakte_peak_lane_plan_2027.json` golden figure `-0.0085` (Sweep 3): **harmless** - random standard-normal lane telemetry draw `"k04":-0.0085` inside one of 54,000 planned 2027 lane objects, completely unrelated to historical pairwise residual correlation.
- `MRGC_2027_Release_Governance_Standard.pdf` (Sweep 4, 10 of 25 terms: `cold-chain, peak-automated, core-sorting, standard, dispatch, historical`): **harmless** - ordinary module names and governance domain terms required to define the target quantities; zero statistical or method names appear.
- `vortex_engineering_handoff_memo_dec2026.docx` (Sweep 4, 5 of 25 terms: `standard, dispatch, historical, telemetry, archive`): **harmless** - ordinary engineering handoff vocabulary confirming archive freeze, parameter ratification, firmware retrofit, and 5-to-12 lane physical hardware layout; zero statistical method leaks.
- `prompt` (Sweep 4, sentence `'Deployment gating runs off a reproducible Python script trained on the 2024 to 2026 archives that outputs the 2027 Hub-Maasvlakte predictions in a CSV.'`): **harmless** - plain deliverable requirement specifying a reproducible Python script and CSV output; names zero statistical or modeling techniques.

### Final Verdict: CLEAN
