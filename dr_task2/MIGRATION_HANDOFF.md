# Task dr_task2 Migration and Architecture 7 Handoff Instructions

**Created:** 2026-12-18 (migrated from `sathyaNEU/deep-reasoning-tasks/task2` into `sathyaNEU/sulphur/dr_task2` after Stage 6 `RUNS` triage and Holistic Audit v6 of Architecture 6)
**Slot:** `dr_task2` (formerly `deep-reasoning-tasks/task2`)
**Assigned Domain:** `physical-environmental-sciences` (subdomain: `environmental-monitoring-exceedance`)
**Assigned Analysis Type:** `anomaly-detection`
**Current Status:** `PAUSED` (Arch 6 `RUNS` triaged -> routed to **`REDESIGN` (Architecture 7)**)
**Goal:** Re-root `dr_task2` to **Architecture 7** in `sulphur` under all 2026-12-17 client policies and execute the entire pipeline end-to-end (`Stage 0 -> Stage 5 READY`) so Platform Run 1 scores **strictly below 50** (house target `<= 35`, aiming 3/3 hard stumps and at least 2/3, missing the governing call for genuine analytical reasons) while passing **Holistic Audit v6 (`Verdict: DETERMINISTIC`, zero observational equivalence)**, **`template_check.py` (`0 BLOCK`)**, and **isolated `leak-reader` (`Overall: CLEAN`)**.

> **How to trigger in a new session:**
> Tell the agent: *"Read `dr_task2/MIGRATION_HANDOFF.md` and `CLAUDE.md`, then execute the full Architecture 7 redesign and build pipeline for `dr_task2` from Stage 0 to Stage 5 READY."*

---

## 0. Mandatory Sulphur 2026-12-17 Guardrails (Supersedes Earlier Pre-Migration Notes Where Stricter)

This task was migrated into `sulphur`, which enforces the binding 2026-12-17 client rulings (`CLAUDE.md`, `guidelines/client/anti-templating-audit-2026-12-17.md`, and `guidelines/client/planted-model-races-2026-12-17.md`). Architecture 7 **MUST** obey all three rules (mechanically enforced as hard `BLOCK` by `skeleton.py`, `template_check.py`, and `construction_tells.py`):

1. **Zero Gen-2 3-Stream Estimator Factory Template:** Do NOT build a policy PDF with numbered target sections + three disjoint archives each hiding a built-in econometric/statistical estimator trick + cloned Layer-1 wrapper + ratified tier/cap table.
2. **Mixed Analytical Step Kinds (`skeleton.step_kinds`, AT MOST ONE `model_or_estimator_choice`):** Architecture 7 MUST declare `skeleton.step_kinds` with `>= 3` entries covering `>= 2` distinct kinds (3 distinct kinds strongly preferred) from `definition_or_measurement_judgment`, `reconciliation_or_entity_linkage`, `attribution_or_causal_analysis`, `model_or_estimator_choice` (**max 1**), and `decision_or_tradeoff_analysis`.
3. **Zero Planted Model-Selection Contests + Real Public Data or Real-World-Mirroring Operational Generation:** Do NOT write a holdout RMSE/MAPE/Brier, BIC, CV, or likelihood-ratio / diagnostic-test contest into any governing document or design note to make an author-planted formula win. Either use real public data OR mirror a unified real-world operational system (calibrated empirical distributions, cross-table conservation, organic entity lifecycles, domain-native mess; never disjoint `simulate_world1/2/3` toys). Note: the pre-migration Section 2 Rule B examples (`Delta LL >> 100` / Chow / Sargan-Hansen contest framing) were written before the 2026-12-17 planted-model-races notice; keep **zero observational equivalence** and **empirical identifiability**, but achieve it through authentic domain structure and mixed step kinds rather than a planted statistical model race.

---

## 1. Where dr_task2 Stands Right Now (Complete History of Arch 1 to Arch 6)

Every prior architecture of `dr_task2` (`v1` to `v6`, migrated from `deep-reasoning-tasks/task2`) is retired and **MUST NOT** be copied, reskinned, or reused (same worlds, skeletons, lessons, mechanisms, or prompt shells are permanently spent):

| Arch | World / Decision | Platform Run 1 Outcome | Fatal Crack / Lesson Learned (Sulphur Reflex IDs) |
|---|---|---|---|
| **v1** | Geothermal fields (NZ), `per_unit_diagnosis`, flag set | Landed golden call (33m); cracked Steps 2 & 3 | `R273` (`dr R15`: linear 6-param 3D tensor OLS), `R274` (`dr R16`: 1-to-1 `steam_fraction_quartz` oracle join) |
| **v2** | Skjoldafjord hypoxia (NO), `timing_or_schedule_choice`, `2027-Q3..Q4` | Landed golden call (~75/100, 399 resources); cracked Steps 1 & 2 | `R275` (`dr R20`: tide-gauge FFT harmonic OLS), `R276` (`dr R21`: linear S/T box-exchange verified on TA), one-sided threshold absorbed Step 3 miss |
| **v3** | Pampa Austral CO2 storage (CL/AR), `banded_call_on_figure`, Tier 2 Hold | Landed golden call (~37.5-50/100, 58m) despite missing Steps 1 & 2 | Wide middle Amber bucket absorbed 10-19% errors; `R277` (`dr R22`: drifting BP residuals triggered 1D PDE), `R278` (`dr R23`: pre-binned cospectra 4-number lookup), `R279` (`dr R24`: flexible ADE stayed in Amber) |
| **v4** | Swiss alpine dams (CH), `ranked_list_under_cap`, top-2 of 5 | **100/100** (all 15 figures in band, exact top-2) | `R280`-`R282` (`dr R28`-`R30`): low-noise (~2%) textbook continuum-physics PDE/Hankel alarms (20x-17,000x chi2) acted as a white-noise oracle; agent ran `pip install empymod` + 20-start differential evolution |
| **v5** | Yukon karst corridor (CA), `rank_n_name_one`, top-1 of 5 | **100/100** (1h, 176 resources, all 15 in band) | `R283`-`R285` (`dr R33`-`R35`): textbook mathematical-physics phrasing (`spherical-equivalent`, `at any instant`, `p=120 > F=64`), magnitude-revealing per-step baselines (`P_u0=50%`), and single-purpose orphan clue files triggered immediate Wicksell, Kolmogorov OU PDE, and Wishart trace identities |
| **v6** | Murray-Murrumbidgee Basin (AU), `dial_or_cap_setting`, 5-facility discrete caps (`30/20/40/20/30%`) | **OFF_CALL (`0% Cap` all 5, `0/15` REC)!** Score **`60/100`** equal-weight (`0.57` intended pinned / `0.72` provisional), 17m, 172 resources | **BREAKTHROUGH:** Step 2 (`Proximal Double Negative-Control Bridge`, `F_0_i`) completely destroyed Run 1 (`0/25`, `-76%` to `-84%`) and flipped the call! **TWO GAPS TO FIX:** (1) Steps 1 and 3 cracked via new reflexes **`R286`** (`dr R38`) and **`R287`** (`dr R39`); (2) Holistic Audit v6 flagged **linear-Gaussian observational equivalence** (`not_pinned`) on just-identified Step 2 (`OLS_WZ` tied Proximal SEM on the 4x4 covariance to `5.68e-14`) + Section 1 silica scope ambiguity. |

### Exact Spent Skeletons and Prompt Shells (NEVER Repeat)

- **Spent Worlds / Geographies:** New Zealand geothermal, Norwegian fjord, Patagonian storage basin, Swiss Alpine dams, Yukon karst corridor, Murray-Murrumbidgee Basin (Australia). Choose a completely fresh geography, currency, authority, facilities, and personas for Architecture 7 (and screen against all 57 cards in `sulphur`).
- **Spent `decision_form` / `combination_structure` combinations on `dr_task2`:**
  - `v1`: `per_unit_diagnosis` / `multiplicative_or_ratio_composition`
  - `v2`: `timing_or_schedule_choice` / `multi_period_trajectory_or_timing`
  - `v3`: `banded_call_on_figure` / `counterfactual_or_program_verdict`
  - `v4`: `ranked_list_under_cap` / `constrained_allocation_or_schedule`
  - `v5`: `rank_n_name_one` / `multiplicative_or_ratio_composition`
  - `v6`: `dial_or_cap_setting` / `constrained_allocation_or_schedule`
- **Spent Lessons (permanently closed for `dr_task2`):**
  - `v6` lessons to move into `lineage` before drawing `v7`: `anticausal_effect_feature_contamination_icp`, `proximal_double_negative_control_bridge`, `time_varying_collider_confounder_gformula`
- **Spent Prompt Shells (`lineage_shells`):**
  - `v1`..`v6`: `which/dispatch`, `when/we`, `whether/regulatory`, `where/prepare`, `which/issue`, `what/the` (`what/compile` before final prompt tighten).
- **Migration status (completed 2026-12-18):**
  1. `.claude/skills/fingerprint/cards/dr_task2.json` is migrated with full `v1`-`v6` lineage and validated (`guard.py validate`, `skeleton.py validate`).
  2. All 18 `dr_task2` `v1`-`v6` `lessons` and 18 `moves` are merged into `.claude/skills/fingerprint/skeleton_vocab.json`.
  3. All 15 `dr_task2` reflexes from `deep-reasoning-tasks` (`R15, R16, R20-R24, R28-R30, R33-R35, R38-R39`) are migrated into `.claude/skills/stumping/references/precedents.json` as **`R273`-`R287`** (`R286` = `dr R38`, `R287` = `dr R39`).

---

## 2. Core Scientific Discovery from Arch 6 Run 1 + Holistic Audit v6

Read `dr_task2/runs/arch6_run1.md`, `dr_task2/runs/triage.md`, and `dr_task2/runs/holistic_check_v6.md` in full before drawing Architecture 7. Three critical rules emerged:

### Rule A: Why Arch 6 Step 2 Stumped Run 1 While Steps 1 & 3 Cracked
- **What CRACKS in 17 minutes (`R01`-`R287` in `sulphur`):**
  1. Any trap solvable by **semantic column screening** (`R286` / `dr R38` - dropping columns whose names sound post-treatment/downstream).
  2. Any trap where **all confounding variables are observed** in a clean longitudinal table (`R287` / `dr R39` - explicit `stage_week 1..4` -> forward linear parametric g-computation matches backward ICE to 6 dp).
  3. Any **named textbook continuum-physics / stochastic-geometry equation** (`R273`-`R285` - PDEs, Hankel filters, stereology, OU first passage, Wishart traces, FFT compound Poisson, Gaussian mixture EM).
- **What ACTUALLY STUMPS frontier solvers (`0 / 25` + `0 / 15` call):**
  - Genuine multi-layered analytical judgment across **mixed step kinds** (`definition_or_measurement_judgment`, `reconciliation_or_entity_linkage`, `attribution_or_causal_analysis`, at most one `model_or_estimator_choice`, `decision_or_tradeoff_analysis`) on a unified real-world-mirroring operational system (or real public environmental archive), where:
    - Plausible hurried definitions, linkages, denominators, attributions, or default models produce clean-looking intermediate checks while missing the empirically required estimand by large margins, AND
    - There are **zero per-step reference baselines** (like `P_u0 = 50%`), **zero textbook physics buzzwords**, **zero single-purpose orphan clue files**, and **zero planted model-selection contests**.

### Rule B: Mathematical Uniqueness / ZERO Observational Equivalence (Blocking Holistic Audit v6 Requirement!)
Holistic Audit v6 failed Arch 6 Step 2 (`determinism: not_pinned`) because a **just-identified, strictly linear-Gaussian, homoskedastic, single-regime** 4-variable Proximal SEM (`(Y, A, W, Z | X)`) has the **exact same 10-parameter 4x4 covariance matrix (`5.68e-14`) and Gaussian log-likelihood** as saturated Direct OLS (`Y ~ A + X + W + Z`).

**MANDATORY PROOF IN `dr_task2/generator/core.py` FOR ARCHITECTURE 7:**
Every single hard step in Architecture 7 MUST satisfy **strict empirical identifiability (ZERO observational equivalence)** WITHOUT relying on a planted model-selection race or holdout contest:
1. **Non-tautological domain/structural identifiability:** Never rely on just-identified 2SLS residual orthogonality (`t(e, Z) = 0`) or observationally equivalent linear-Gaussian SEMs. Every step must be uniquely pinned by the operational record, physical/accounting conservation, cross-source linkage, boundary definitions, or structurally over-identified domain evidence (and never by a governing-document RMSE/CV/BIC/LL model contest).
2. **Operational scope and boundaries stated cleanly in the governing PDF (plain physical WHAT, zero method hints):** State physical measurement locations, institutional coverage, and operational roles plainly in the facility/monitoring register or governing order without naming any statistical estimator, proxy term, or contest metric.

### Rule C: Explicit Section 1 Archive Scope + Zero Surface/Realism Tells
- **Section 1 Scope Guard (from Arch 6 Run 1):** In the governing PDF's Section 1 scope sentence, explicitly name the **domain category of every required monitoring archive** so a solver cannot misclassify a required file as an administrative distractor, while still excluding non-industrial distractors via a general non-naming scope clause.
- **Zero Realism/Leak Tells (all verified CLEAN on Arch 6 Pass 3 - preserve every one!):**
  - Symmetric mean-zero jitter across ALL covariates on QA-flagged rows (never positive-only noise on a subset of predictors).
  - Exact shared regional market/weather series for facilities in the same region at identical UTC timestamps.
  - Authentic hemisphere seasonality, leap days, exact DST transition rules, strictly positive physical assays, ISO-week lab batch IDs, non-periodic jittered event intervals, realistic non-sequential firmware revisions, hardware-only JSON configs (zero crib-sheet keys).
- **Prompt Naturalness (0 of 9 signals):**
  - One short plain ASCII paragraph (`350-480` chars, `3` crisp sentences, question first).
  - Zero free-standing order/document ID anchor in Sentence 1 (let the sole governing PDF in `target/` carry the exact order ID).
  - Zero repeated schedule phrasing; tie each deliverable directly to its operational consumer/purpose with at most 1 deliverable noun in the last sentence and zero stacked imperatives.
  - Zero `&`, HTML entities, em/en dashes, or non-ASCII characters.

---

## 3. Exact Autonomous Execution Checklist (Stage 0 -> Stage 5 READY)

When executing Architecture 7 in `sulphur` (note `.agents/skills` symlinks to `.claude/skills`), execute strictly in order:

### Stage 0: Setup & Negative Screens
1. Read `CLAUDE.md`, `guidelines/client/anti-templating-audit-2026-12-17.md`, and `guidelines/client/planted-model-races-2026-12-17.md`.
2. Archive `dr_task2` Arch 6 (`v6`) into `.claude/skills/fingerprint/cards/dr_task2.json` `lineage` (with `fate`, full `v6` skeleton, and `v6` shell `"what"/"the"/"csv+pptx+xlsx"` in `lineage_shells`), and verify `guard.py validate`.
3. Run all mandatory negative screens FIRST:
   - `python3 .claude/skills/fingerprint/skeleton.py closed` (confirm all 55 OS-55 closed strategies and blocked settings)
   - `python3 .claude/skills/fingerprint/guard.py recent`
   - `python3 .claude/skills/fingerprint/guard.py coverage`
   - `python3 .claude/skills/fingerprint/guard.py mechanisms`
   - `python3 .claude/skills/fingerprint/guard.py slots`
   - Read `.claude/skills/stumping/references/precedents.json` (especially `R250`-`R287` and `R01`-`R287` reflexes as a negative blocklist only; NEVER read other tasks' `DESIGN_NOTE.md`, `core.py`, `submission.md`, `runs/`, or `L###` winners).

### Stage 1: Draw & Prove Level 5 Core (`DRAWN`)
1. Brainstorm **3 virgin Architecture 7 candidates** in `physical-environmental-sciences` / `anomaly-detection` (`environmental-monitoring-exceedance`) with a brand-new geography, authority, facility network, non-additive `combination_structure`, **mixed `skeleton.step_kinds` (`>= 2` distinct kinds, max 1 `model_or_estimator_choice`)**, real public data OR unified real-world-mirroring operational generation, and **three genuinely independent ALL-HARD steps** (`25 / 25 / 25 + 15 REC + 10 IF = 100`) that:
   - Have **ZERO overlap** with `R01`-`R287`, OS-55, Gen-2 3-stream factory recipe, planted model-selection races, or `dr_task2` `v1`-`v6`.
   - Have **ZERO textbook-physics keyword triggers**, **ZERO per-step magnitude-revealing baselines**, and **ZERO single-purpose orphan clue files**.
   - Break **every standard ML / OLS / GAM / HistGBT / RF / linear g-computation / naive 2SLS route** (`<= 10/100` reflex & rigorous ML; `<= 35/100` even if any 1 of 3 hard steps cracks!).
   - Have **EXPLICIT MATHEMATICAL PROOF OF ZERO OBSERVATIONAL EQUIVALENCE** inside `dr_task2/generator/core.py` without using any planted model-selection contest.
2. Implement `dr_task2/generator/core.py` on `corelib.py` and verify:
   - `CORE PASS level 5`
   - **`5 / 5` cross-seed invariance PASS**
   - **`0` schedule/call flips across the FULL extended 3-step Cartesian grid (`>= 800` combinations including defensible rivals across 3 seeds)** - check this AT STAGE 1 so you never discover a joint corner flip in Stage 4!
   - Full `2^3` counterfactual verification proving zero cross-step error cancellations and zero low-exposure free partial credit.
3. Screen names (`guard.py names`), check card (`guard.py check`, `skeleton.py check` -> `severity none`, `step_kinds` compliant), and register Architecture 7 in `.claude/skills/fingerprint/cards/dr_task2.json`.
4. Update `dr_task2/pipeline.json` (`status: "DRAWN"`, `stage: 1-2`, `architecture: 7`, clearing `runs.files = []` while keeping full `runs.history`).

### Stage 2: Design (`DESIGN_NOTE.md` + `prompt.txt`)
1. Write `dr_task2/DESIGN_NOTE.md` with all required sections (`Stump core`, `Build brief`, `Independent steps`, `Alternative paths`, `Results chain`, `Effort test`, `Semantic fork table`, `Pinning list`, `Tried and rejected`, `Draw`, `Deep reasoning`).
2. Write natural, leak-free `dr_task2/prompt.txt` (`350-480` chars, `0` of 9 signals, no order-code anchor, operational purpose for each deliverable).
3. Verify ALL Stage 2 gates exit `0`:
   - `python3 dr_task2/generator/core.py`
   - `python3 .claude/skills/fingerprint/template_check.py dr_task2` (`0 BLOCK, 0 WARN`)
   - `python3 .claude/skills/guide-to-prompt/references/voice-check.py dr_task2`
   - `python3 .claude/skills/stumping/precut.py dr_task2` (`0 FAIL`)
4. Commit `DRAWN (dr_task2): Arch 7 ...` and push.

### Stage 3: Build (`build.py`, `checks.py`, `verify.py`, Goldens, `submission.md`)
1. Implement `dr_task2/generator/build.py` generating `12+` realistic multi-format files across `4+` categories (`2` large messy CSVs `>= 20,000` rows, domain-native 3rd formats `SQLite`/`XLSX`/`TSV`/`NDJSON`/`JSON`/`XML`, balanced 2-page governing PDF via `officepdf.build`, `2+` unlabelled non-industrial distractors, zero em/en dashes, zero negative assays, symmetric QA jitter, explicit Section 1 category scope for every required companion archive, unified real-world-mirroring operational generation or real public data).
2. Build golden deliverables (`CSV` + formatted `XLSX` via `postprocess.normalize_ooxml(..., excel=True)` with live formulas and native Excel charts + optional `PPTX`/`DOCX` as domain-appropriate), deterministic ZIPs via `postprocess.own_mtimes` + `postprocess.zip_folder`, `metadata.json` (outside ZIP), `generator/figures.json` (with every cited constant/hyperparameter stored in `reference_constants` and outward-rounded `>= +/-3.00%` honest bands), `generator/effort.json`, and `submission.md`.
3. Implement `dr_task2/generator/checks.py` and standalone zero-import `dr_task2/generator/verify.py`.
4. Run full Stage 3 gates (always prefix heavy Python runs with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`):
   - `python3 -u dr_task2/generator/build.py`
   - `python3 -u .claude/skills/build-pipeline/gates.py dr_task2 --full` (all gates PASS, `0 FAIL`, including 2 byte-identical rebuilds!)
   - `python3 -u .claude/skills/reduce-house-fixes/scripts/audit_containers.py dr_task2` (`0 FAIL, 0 WARN`)
   - `python3 -u .claude/skills/fingerprint/guard.py validate` & `skeleton.py check .claude/skills/fingerprint/cards/dr_task2.json`

### Stage 4: Isolated Parallel Audits (`leak-reader` + `determinism-judge`)
1. Stage fresh scratch copy `/tmp/leak_audit_dr_task2_arch7/` (`prompt.txt`, all `target/` files, plain-text `_inspect/` extracts including QA covariate symmetry & regional price/grain checks).
2. Run `python3 -u .claude/skills/determinism-check/holistic.py dr_task2 --mode determinism`.
3. Define (if needed) and invoke `leak-reader` (`enable_write_tools: false`) and `determinism-judge` (`enable_write_tools: true`) in parallel (`Model: inherit`, `Workspace: inherit`):
   - `leak-reader` MUST return **`Overall: CLEAN`** (0 leaks, all mechanical `REVIEW` lines ruled `harmless`).
   - `determinism-judge` MUST return **`Verdict: DETERMINISTIC`**, **`Disposition: APPROVE`**, **`0` unpinned forks**, explicit verification of **ZERO observational equivalence**, **`0` flips across the full extended 3-step Cartesian grid (`>= 800` combos, 3 seeds)**, Gates A-E PASS, Rules 1-8 PASS.
4. Fix any findings in one clean generator pass, rebuild, re-verify `gates.py --full` & `audit_containers.py`, and re-judge once ONLY if graded outputs or pack moved.

### Stage 5: Finalize `READY`, Clean Up, Commit, and Push
1. Ensure `dr_task2/leak_check_report.md` has a single clean `## Solver's-eye read` ending in `**Overall:** CLEAN`.
2. Ensure zero em/en dashes across all authored files in `dr_task2/` (including `determinism_check_report*.md`), and remove `/tmp/leak_audit_*` and `/tmp/holistic-*` scratch dirs.
3. Update `dr_task2/pipeline.json` to `status: "READY"`, `stage: 5`, `architecture: 7`, recording all gate verdicts and final MD5s (`prompt.txt`, `target.zip`, golden ZIP, `submission.md`).
4. Remove retired Arch 6 golden files via `git rm -f`, stage all Arch 7 files explicitly by name (with `git add -f` on `target.zip`, golden ZIP, and `dr_task2/golden/`), commit `READY (dr_task2): Arch 7 ...`, run `git pull --rebase origin main`, and `git push origin main`.
5. Present the final `prompt.txt`, upload ZIP paths + MD5s, and gate summary to the author for Platform Run 1 upload.
