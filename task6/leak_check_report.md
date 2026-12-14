# leak check, task6

**Verdict: REVIEW.** 12 files read, 78 golden figures and 13 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: standard, missed, features, core-sorting, throttle, cold-chain, deterministic, nonlinear, historical, peak-automated, cross-hub, residual, conditional, trajectories, transitions, rollout, reflex, rigorous, decoupled, environment, filing, misses, invariance, firmware, result

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 1.2 appears: ...ceiling remain in shadow mode for re-engineering. 1.2 Archive Freeze and Parameter Precedence. Historic...
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 1.3 appears: ...worksheet shall not be used for release gating. 1.3 Scope Exclusions. Commercial energy-clearing reco...
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: golden figure 3.1 appears: ...mposite Annual SLA Risk Equation and Release Gate 3.1 Multiplicative Annual Risk Index. For each module...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `MRGC_2027_Release_Governance_Standard.pdf`: 8 of 25 stump-paragraph terms appear (standard, core-sorting, throttle, cold-chain, historical, peak-automated); read whether the document names the move
- **REVIEW** `vortex_engineering_closeout_memo_dec2026.docx`: 7 of 25 stump-paragraph terms appear (standard, core-sorting, throttle, cold-chain, historical, peak-automated); read whether the document names the move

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

Audited in foreground from the shipped `target/` pack (`target.zip` MD5 `c4141cfe15f3ba0603a36164cab8f55e`) alongside `prompt.txt` (`5136622995954ad07a7c74d86fecf423`) across all 12 shipped files without consulting `DESIGN_NOTE.md`, `submission.md`, or `generator/`.

### Questions 1 to 6

1. **A method or step announced:** none. `MRGC_2027_Release_Governance_Standard.pdf` specifies only the contractual 2027 target quantities (`p_surge,m` expected fraction of realized 2027 Hub-Maasvlakte shift intervals strictly above `38.0` pts; `C_ctrl,m` expected disruption unit cost in EUR per surge event-block realized under the planned 2027 Hub-Maasvlakte throttle schedule; `q_esc,m` expected fraction of 2027 peak operating episodes whose hour-30 queue backlog strictly exceeds `40.0` pts), legacy firmware v1-to-v2 engineering scale normalization via `sensor_firmware_calibration_2024_2026.sqlite`, parameter precedence (`RATIFIED_2027` over superseded `PROVISIONAL_OCT2026`), commercial liaison exclusions, and the multiplicative composite annual risk rule `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + alpha_casc * q_esc,m)` against the unrounded EUR `4.50` million/yr ceiling. Neither the PDF nor `vortex_engineering_closeout_memo_dec2026.docx` mentions invariant causal prediction, anti-causal channels, regularization-induced confounding, post-double-selection, Robinson DML, cross-fitting, bistability, Kramers escape, Chapman-Kolmogorov quadrature, or Monte Carlo rollout.
2. **Candidates already ranked:** none. `MRGC_2027_Parameters.xlsx` lists only the three release modules (`Core-Sorting`, `Cold-Chain`, `Peak-Automated`), module codes, site zones, annualized block volumes (`190,000`, `215,000`, `220,000`), thresholds (`38.0`, `40.0`), cascade multiplier (`1.80`), and annual risk ceiling (`4.50`) on `RATIFIED_2027` (plus the superseded `PROVISIONAL_OCT2026` tab). No shipped file scores, ranks, or signals any module's projected risk or Deploy/Hold status.
3. **A helper-only artifact:** none. Every file serves Rijnveld Datatechniek B.V.'s own release-governance and engineering handoff workflow (2-page governing standard PDF, Eindhoven telemetry close-out memorandum DOCX, ratified parameter workbook XLSX, transducer firmware calibration SQLite register, five-hub historical shift telemetry CSV, Hub-Maasvlakte 2027 shift plan CSV, 2024-2026 dispatch throttle log CSV, Hub-Maasvlakte 2027 throttle schedule CSV, historical hourly queue trajectory TSV, Hub-Maasvlakte 2027 peak schedules JSON, Dutch day-ahead wholesale power XLSX, and Rotterdam 2026 quarterly berth throughput JSON). No readme, manifest, data dictionary, or analytical helper note exists.
4. **An answer leak:** none. Zero golden surge probabilities, expected overload scores, throttle unit costs, queue escape probabilities, hour-30 backlogs, composite EUR M/yr risk totals, or Deploy/Hold verdicts appear anywhere in the prompt or shipped pack.
5. **A filed sentence read literally:**
   - `MRGC_2027_Release_Governance_Standard.pdf` Section 2.1: "Before modeling, all historical sensor channels shall be expressed on the uniform firmware v2 engineering scale by dividing recorded readings by the applicable calibration ratio in sensor_firmware_calibration_2024_2026.sqlite." Literal effect: pins exact unit normalization of legacy `v1` records (`Hub-Alkmaar` and `Hub-Venlo`) onto the firmware `v2` scale before modeling, without prescribing any feature-screening, causal-invariance, or tail-probability estimator.
   - `MRGC_2027_Release_Governance_Standard.pdf` Sections 3.1-3.2: "`R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + alpha_casc * q_esc,m)` ... Comparison against the annual risk ceiling of EUR 4.50 million/yr shall be performed on unrounded R_m: a module with R_m < 4.50 receives status Deploy ... a module with R_m >= 4.50 receives status Hold". Literal effect: fixes the contractual combination rule and unrounded EUR 4.50M gate while leaving all three statistical-learning estimation problems open.
6. **One thing:** none. Applying the SQLite firmware calibration ratios, reading `RATIFIED_2027`, and excluding the two commercial liaison files completes archive hygiene but resolves none of the three independent statistical-learning tasks (cross-hub conditional invariance under OOD shift, high-dimensional nonlinear orthogonal policy evaluation under decoupled throttle schedules, and stochastic 30-hour transition-density propagation over a nonlinear state space).

### Realism and dates

none. All historical timestamps and document dates fall strictly on or before `2026-12-31` (`2024-01-01` through `2026-12-31` across CSV/TSV/XLSX/JSON logs; standard ratified `14 December 2026`; close-out memorandum dated `18 December 2026`); the 2027 Hub-Maasvlakte plan files store integer `plan_year = 2027` and planned schedules with zero realized 2027 outcomes. Container audit passes with `0 FAIL, 0 WARN` across all shipped Office/PDF containers with distinct Dutch authors (`Niels Appelman`, `Timo Brumleve`, `Ceylin Wunderink`, `Norah Lonen`) and distinct `Europe/Amsterdam` timestamps. Both pages of `MRGC_2027_Release_Governance_Standard.pdf` render cleanly with zero visual defects.

### REVIEW verdicts

- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `1.3` (Sweep 3): **harmless** -- coincidence with Section heading `1.3 Scope Exclusions` in the standard, not an analytical figure.
- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `3.1` (Sweep 3): **harmless** -- coincidence with Section heading `3.1 Multiplicative Annual Risk Index` in the standard, not an analytical figure.
- `MRGC_2027_Release_Governance_Standard.pdf` golden figure `1.2` (Sweep 3): **harmless** -- coincidence with Section heading `1.2 Archive Freeze and Parameter Precedence` in the standard, not an analytical figure.
- `MRGC_2027_Release_Governance_Standard.pdf` (Sweep 4, 8 terms: `standard, core-sorting, throttle, cold-chain, historical, peak-automated`): **harmless** -- ordinary proper module names and domain vocabulary required to state the governance scope; never names or hints at any statistical or ML estimator.
- `vortex_engineering_closeout_memo_dec2026.docx` (Sweep 4, 7 terms: `standard, core-sorting, throttle, cold-chain, historical, peak-automated`): **harmless** -- ordinary internal close-out memorandum language confirming archive handoff, `RATIFIED_2027` ratification, and legacy v1-to-v2 transducer retrofit; zero method or answer leaks.

### Final Verdict: CLEAN
