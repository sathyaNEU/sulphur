# DESIGN_NOTE -- ag_task8 (v2): DRPDN Denmark 2027 Chronic Therapy Non-Persistence Intervention Triage

## Intake

- **Assigned slot:** `ag_task8` (re-drawn from retired pre-1207 v1 Chesapeake Maryland specialty pharmacy build under the 2026-12-07 v6 independent-steps doctrine).
- **Domain / Subdomain / Objective:** `pharmacology-pharmacoepidemiology-safety` / `medication-adherence-persistence` / `descriptive-distribution`.
- **World:** **Danish Regional Pharmacovigilance and Dispensing Network (DRPDN)**, Denmark (rate per 1,000 chronic patient-years; as-of cutoff `2026-12-31`, operating evaluation window `2027`). Personas drawn via `guard.py names --geo Denmark --seed 808`: `Herdis Andreasen`, `Klara Poulsen`, `Valdemar Eriksen`, `Simon Steffensen`, `Merete Holm`, `Ofelia Mathiesen`, `Grethe Olesen`, `Alf Simonsen`.
- **Decision:** Which regional pharmacy networks in DRPDN need **Mandatory Adherence Intervention** (`INTERVENTION_REQUIRED`, inclusive `>= 160.0` expected chronic therapy discontinuations per 1,000 patient-years) versus **Standard Monitoring** (`STANDARD_MONITORING`, `< 160.0`) across the six `ACTIVE_2027` Danish regions (`KOBE-HOV`, `AARH-MID`, `ODEN-SYD`, `AALB-NOR`, `ROSK-SJA`, `ESBJ-VES`; excluding superseded `DRAFT_2026` rows) on the Combined 2027 Non-Persistence Rate (`Total = F1_Cycle_Adverse + F2_Outreach_Routine + F3_Formulary_Conversion`)?
- **Deliverables:** Linked Excel workbook (`drpdn_2027_nonpersistence_model.xlsx`), region-level CSV intervention register (`drpdn_2027_regional_interventions.csv`), and short slide deck (`drpdn_2027_safety_board_deck.pptx`).

## Draw

- **Answer shape / Decision form:** Shape `14` (`cuts-of-a-distribution` / `designation_set`); `gate_g: forecasting`; `role_family: compliance_or_audit`; `stump_strategy: time_semantics`; `shell: which | intervention | csv+pptx+xlsx`.
- **Three zero-build open lessons on three distinct axes:**
  1. **Step 1 (`against` -> `repeated_exposure_response`):** Adverse therapy discontinuation follows a nonlinear cumulative buildup curve across consecutive titrated refill cycles (`k = 1..6`: flat around `19-26` per 1,000 py through cycles 1-4, then jumping steeply to `124` at cycle 5 and `196` at cycle 6). Projecting linearly in cycle number or from raw historical regional averages misprices middle-cycle `ROSK-SJA` (`63.78` vs `34.78`, pushing `ROSK-SJA` above `160`) and under-prices late-cycle aging `KOBE-HOV` (`118.25` linear / `22.91` raw vs `139.63`).
  2. **Step 2 (`who` -> `fixed_count_effect_rescaled`):** Clinical pharmacist outreach desks resolve a fixed absolute count of impending lapses per team-year (`theta = 140` lapses/team-year), NOT a constant percentage of panel enrollment. When `ODEN-SYD`'s enrolled panel expands from `~4.0k` to `10.5k` patients in 2027 on `1` fixed outreach team, proportional rate carry-forward and team-count-only Poisson GLMs overstate outreach protection (`52.86` vs `91.19`) and wrongly clear `ODEN-SYD` below `160` (`132.2` vs `171.9`).
  3. **Step 3 (`when` -> `staggered_conversion_at_renewal`):** Formulary migration from branded once-weekly pens (`LEGACY`) to generic multi-dose pens (`BIOSIMILAR`) takes effect strictly on each patient's annual prescription renewal anniversary month. `ESBJ-VES`'s `2026-07-01` policy start exposed only `~25%` of H2-2026 patient-days to `BIOSIMILAR` versus `~87.5%` in 2027, so annualizing 2026 or H2-2026 post-policy run-rates understates `ESBJ-VES` (`46.22` vs `78.10`, dropping it below `160`), while instant-policy step assumptions over-predict `AALB-NOR`'s April-2027 rollout (`85.84` vs `42.80`).

## Results chain

| ID | Result | Area | Graded as | Pinned | Band | Hurried | Depends | Independent evidence |
|---|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 refill-cycle, monthly outreach-lapsing, and formulary-conversion archives | assembly-reconciliation | Step-by-Step | Deduplicated primary IDs, ISO/EU dates, `DK-R1..R6` mapped, `ACTIVE_2027` only | Exact counts | unfinished chain: retains duplicate export replays or `DRAFT_2026` rows | - | `regional_pharmacy_roster_2027.xlsx` and `region_code_crosswalk.csv` |
| R2 | Multi-cycle adverse discontinuation rate `F1` (per 1,000 patient-years) across all six regions | modeling | Step 1 (Ask 1) | Cycle-specific adverse discontinuation rate weighted by approved 2027 regional cohort cycle mix | `ROSK-SJA` 30.69-37.80; `KOBE-HOV` 133.53-149.18 | method shortcut: linear-in-cycle GLM (`ROSK-SJA` 63.78, `KOBE-HOV` 118.25) or raw regional average (`KOBE-HOV` 22.91) | - | `titration_cycle_adverse_events_2024_2026.csv` and `cohort_cycle_mix_plan_2027.xlsx` |
| R3 | Outreach-adjusted routine lapsing rate `F2` (per 1,000 patient-years) across all six regions | causal-reasoning | Step 2 (Ask 2) | Regional baseline routine lapsing net of fixed-capacity pharmacist outreach resolved lapses divided by 2027 enrolled panel | `ODEN-SYD` 86.37-94.99; `AALB-NOR` 50.59-57.66 | method shortcut: proportional Poisson rate GLM in team count (`ODEN-SYD` 52.86, `AALB-NOR` 87.89) or raw 2026 rate (`45.65`) | - | `monthly_outreach_lapsing_panel_2024_2026.csv` and `outreach_staffing_plan_2027.xlsx` |
| R4 | Renewal-cohort formulary conversion discontinuation rate `F3` (per 1,000 patient-years) across all six regions | modeling | Step 3 (Ask 3) | Expected 2027 discontinuation rate integrating branded vs biosimilar rates over exact monthly renewal-anniversary conversion shares | `ESBJ-VES` 66.97-83.16; `AALB-NOR` 37.26-45.60 | dismissed own evidence: H2-2026 post-policy run-rate (`ESBJ-VES` 46.22) or raw 2026 rate (`36.79`) ignoring renewal-anniversary cohorts | - | `formulary_renewal_discontinuations_2024_2026.csv` and `formulary_transition_schedule_2027.xlsx` |
| R5 | Native-unit historical falsification diagnostics F1-F3 (composite error ratio) | validation | Step-by-Step | 2026 held-out cycle-level RMSE (F1), 2026 held-out regional lapsing RMSE under organic enrollment shifts (F2), H2-2026 renewal-half RMSE (F3) | Golden 1.00x vs >=3.30x rivals | self-confirming check: evaluates pooled aggregate fit without testing held-out cycle bins, enrollment-shifted regions, or H1/H2 renewal cohorts | R2, R3, R4 | Held-out 2026 cycle cells, 2026 enrollment-shifted panel, H2-2026 renewal cohorts |
| R6 | 2027 Mandatory Adherence Intervention designations (`AARH-MID`, `KOBE-HOV`, `ESBJ-VES`, `ODEN-SYD` Intervention; `ROSK-SJA`, `AALB-NOR` Standard) | synthesis | Recommendation | `Total = F1 + F2 + F3 >= 160.0` (inclusive) | Exact designation set across 2,744 variants | unfinished chain: combines linear/proportional/unweighted streams flagging `ROSK-SJA` and clearing `ODEN-SYD` (and `ESBJ-VES`) | R2, R3, R4, R5 | `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 1.1 & Sec 2 |

Carry-forward: R2 (`step1_key_rate`, Step 1, 25 pts) moves only when S1 is dropped; R3 (`step2_key_rate`, Step 2, 25 pts) moves only when S2 is dropped; R4 (`step3_key_rate`, Step 3, 25 pts) moves only when S3 is dropped; R6 (`call_summary`, Recommendation, 15 pts) combines R2 + R3 + R4 and flips whenever any single stump (S1, S2, or S3) is dropped. No cross-step figure is double-graded.

## Effort test

| Result | Quick | Careful | Thorough | Precedent |
|---|---|---|---|---|
| R1 Conformed archives | Missed | Right | Right | R01, R06 |
| R2 Multi-cycle adverse discontinuation rate F1 | Missed | Missed | Right | L21, L11, L25 |
| R3 Outreach-adjusted routine lapsing rate F2 | Missed | Missed | Right | L14, L06, L17 |
| R4 Renewal-cohort formulary conversion rate F3 | Missed | Missed | Right | L07, L23, L39 |
| R5 Historical falsification F1-F3 | Missed | Missed | Right | L28 |
| R6 Regional intervention classifications | Missed | Missed | Right | L11 |

Largest single hint: Naming the nonlinear cycle 5-6 toxicity jump, fixed-count per-team outreach dilution, or renewal-anniversary staggered conversion exposure rescues 1 of 6 results (+25 pts on its own step, leaving the other two hard steps and the regional intervention set missed).
Pair estimate: 10.0 on the v6 rubric for the rigorous standard careful run (strictly <= 35; 10 points instruction following only, 0/75 across the three independent hard steps and 0/15 on the Recommendation); any single hard step lost earns 60/100; any two hard steps lost earn 35/100 (strictly under 50).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task8` against `ag_task8/generator/effort.json` (generated by `ag_task8/generator/results.py`).

## Stump core

Unobserved part: (1) Nonlinear repeated-cycle toxicity threshold at refill cycles 5-6 masked in newly onboarded `KOBE-HOV` and flat middle-cycle `ROSK-SJA` (`repeated_exposure_response`); (2) Fixed per-team absolute outreach resolution capacity (`140` lapses/team-year) masked beneath historical rate ratios before `ODEN-SYD`'s 2027 enrollment surge (`fixed_count_effect_rescaled`); (3) True steady-state biosimilar conversion hazard masked by partial H2-2026 renewal-anniversary exposure (`25%` of H2-2026 patient-days in `ESBJ-VES` vs `87.5%` in 2027, `staggered_conversion_at_renewal`).
Instruments: (1) 36,000 patient-cycle records across 6 regions and cycles `k = 1..6` paired with 2027 cohort cycle mixes; (2) 216 monthly region-team-enrollment records across 2024-2026 featuring organic enrollment swings and team changes paired with 2027 panel/team plans; (3) 432 monthly region x renewal-cohort discontinuation records across 2024-2026 spanning pre- and post-policy rollouts paired with 2027 policy transition dates.
Referee: Native-unit out-of-time falsification F1 (2026 held-out cycle-level RMSE `7.81` vs `33.33` linear-in-cycle / `69.91` raw / `65.81` binary), F2 (2026 held-out regional lapsing RMSE under enrollment shifts `4.09` vs `13.48` proportional GLM / `14.91` flat team), and F3 (H2-2026 renewal-cohort half-year RMSE `7.87` vs `19.65` H2-2026 post-policy / `28.50` raw); composite error ratio `1.00x` golden versus `3.36x` rigorous, `5.01x` direct, `5.22x` ofs, and `7.94x` over (`observes_target: False`).
Strongest standard route: Cleans all Layer 1 mess, then fits linear-in-cycle Poisson GLM (S1), proportional team-count Poisson rate GLM (S2), and H2-2026 post-policy regional run-rates (S3) -> wrongly flags `ROSK-SJA` (`189.3`) while wrongly clearing `ODEN-SYD` (`132.2`), earning `10/100` v6.
Said out loud: (S1) Consecutive titrated refill cycles 1-4 stay near `20` per 1,000 py before jumping to `124` and `196` at cycles 5-6, so linear-in-cycle models over-predict middle-cycle `ROSK-SJA` and under-predict aging `KOBE-HOV`; (S2) Pharmacist outreach desks resolve a fixed absolute count per team-year rather than a constant percentage of panel enrollment, so doubling `ODEN-SYD`'s panel dilutes protection per 1,000 patients; (S3) Biosimilar pen conversion takes effect on each patient's annual renewal anniversary month, so `ESBJ-VES`'s July-2026 rollout only exposed `25%` of H2-2026 patient-days versus `87.5%` in 2027.
Worth: Dropping S1 moves `ROSK-SJA` by `+29.0` (`3.8x` spread); dropping S2 moves `ODEN-SYD` by `-38.3` (`9.0x` spread); dropping S3 moves `ESBJ-VES` by `-31.9` (`3.8x` spread); every single drop flips its region's intervention classification.
Regimes: Two-sided on all three steps: under-correction flips `ROSK-SJA` (S1), `ODEN-SYD` (S2), and `ESBJ-VES` (S3); over-correction (assigning peak cycle-6 hazard to all cycles >= 3 on S1, stripping all outreach credit on S2, assuming instant 100% policy-date conversion on S3) flips `ROSK-SJA`/`AALB-NOR` (S1, S2) and `AALB-NOR` (S3).
Sharp: `CORE PASS level 5` and `AUDIT PASS` in `ag_task8/generator/core.py` (Seed `8021`): `0/2,744` Cartesian flips across 42 blind variants, `min_margin = 11.94`, `cart_min_margin = 4.95`, `12/12` `ae23e84` guard PASS.
Earns: Golden `100`; any 1 hard step lost `60/60/60`; any 2 hard steps lost `35/35/35`; reflex `10`; rigorous `10`; cutoff `10`; generous `10`; hedge `35`.

## Build brief

World: Danish Regional Pharmacovigilance and Dispensing Network (DRPDN), Denmark (rates per 1,000 chronic patient-years, as-of `2026-12-31`, evaluation window `2027`, personas `Herdis Andreasen`, `Klara Poulsen`, `Valdemar Eriksen`, `Simon Steffensen`, `Merete Holm`, `Ofelia Mathiesen`, `Grethe Olesen`, `Alf Simonsen`).
Frozen: Seed `8021` DGP parameters, six `ACTIVE_2027` Danish regions (`AARH-MID`, `KOBE-HOV`, `ESBJ-VES`, `ODEN-SYD` `INTERVENTION_REQUIRED >= 160.0`; `ROSK-SJA`, `AALB-NOR` `STANDARD_MONITORING < 160.0`), and the 42-variant blind analysis contract.
Files: 15 files under `ag_task8/target/` (`ag_task8/target.zip`): `DRPDN_Adherence_Intervention_Standard_2027.pdf`, `DRPDN_Dispensing_Registry_Manual_2026.pdf`, `regional_pharmacy_roster_2027.xlsx`, `region_code_crosswalk.csv`, `annual_persistence_bulletin_2024_2026.xlsx`, `titration_cycle_adverse_events_2024_2026.csv`, `cohort_cycle_mix_plan_2027.xlsx`, `monthly_outreach_lapsing_panel_2024_2026.csv`, `outreach_staffing_plan_2027.xlsx`, `formulary_renewal_discontinuations_2024_2026.csv`, `formulary_transition_schedule_2027.xlsx`, `clinical_outreach_activity_log_2026.csv`, plus 3 unlabelled non-clinical distractors (`drpdn_depot_courier_audit_2026.pdf`, `pharmacy_packaging_supplies_2026.csv`, `warehouse_hvac_energy_2026.xlsx`).
Never filed: No realized 2027 discontinuation outcomes; zero statistical method names, formulas, rankings, or intervention classifications in any input file or metadata description.
Goldens: Linked Calc-verified Excel workbook `ag_task8/golden/drpdn_2027_nonpersistence_model.xlsx` (7 live-formula tabs + chart), CSV register `ag_task8/golden/drpdn_2027_regional_interventions.csv`, and 6-slide executive briefing `ag_task8/golden/drpdn_2027_safety_board_deck.pptx` packed in `ag_task8/golden.zip`, plus `ag_task8/submission.md`.
Free: Narrative prose, visual layout, chart formatting, and exact cell coordinates (verified via `figures_check.py`, `checks.py`, and `verify.py`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Multi-cycle adverse discontinuation rate F1 (per 1,000 py) | hard | S1 | Per-region 2027 cycle-weighted adverse rates (`ROSK-SJA 34.78`, band 30.69 to 37.80; `KOBE-HOV 139.63`, band 133.53 to 149.18); full 6-region schedule | 25.0 |
| Independent step 2: Outreach-adjusted routine lapsing rate F2 (per 1,000 py) | hard | S2 | Per-region 2027 fixed-capacity outreach-adjusted routine lapsing rates (`ODEN-SYD 91.19`, band 86.37 to 94.99; `AALB-NOR 53.88`, band 50.59 to 57.66); full 6-region schedule | 25.0 |
| Independent step 3: Renewal-cohort formulary conversion discontinuation rate F3 (per 1,000 py) | hard | S3 | Per-region 2027 renewal-anniversary integrated formulary conversion rates (`ESBJ-VES 78.10`, band 66.97 to 83.16; `AALB-NOR 42.80`, band 37.26 to 45.60); full 6-region schedule | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Dropping any single hard step earns 60/100; dropping any two hard steps earns 35/100 (strictly under 50).
Combine: Sums `Total_NonPersistence = F1 + F2 + F3` and classifies each region against the inclusive `160.0` discontinuations per 1,000 patient-years threshold for the 15-point Final Recommendation; combined totals sit in Combine and deliverables and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, any two lost earn 35, and the reflex route earns 10.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three independent steps land inside every band and file identical 2027 intervention designations (`AARH-MID`, `KOBE-HOV`, `ESBJ-VES`, `ODEN-SYD` Intervention; `ROSK-SJA`, `AALB-NOR` Standard) with >= 4.95 worst-case margin across all 2,744 Cartesian combinations: (1) Additive region + cycle-factor Poisson GLM and piecewise-linear hinge spline (knot at cycle 4) for Step 1, (2) Cubic polynomial cycle response and empirical-Bayes cycle shrinkage for Step 1, (3) Additive fixed-count outreach Poisson MLE and Huber-robust fixed-count WLS for Step 2, (4) Seasonally adjusted and 2025-2026 sub-window fixed-count outreach models for Step 2, (5) Exact monthly renewal-anniversary Poisson GLM and additive region + biosimilar-share WLS for Step 3, and (6) Negative-binomial/Huber renewal-exposure regression and calendar-weighted post-2025 conversion models for Step 3.
Wrong approaches: (1) Standard rigorous workflow fitting linear-in-cycle Poisson GLM (S1), proportional team-count Poisson rate GLM (S2), and H2-2026 post-policy regional run-rates (S3) wrongly flags `ROSK-SJA` (`189.3`) while wrongly clearing `ODEN-SYD` (`132.2`), ruled out by composite falsification F1-F3 (`3.36x` vs `1.00x` golden); (2) Over-simplified corrections applying peak cycle-6 hazard across cycles >= 3 (S1), zero outreach credit (S2), and instant policy-date conversion (S3) wrongly flag `ROSK-SJA` and `AALB-NOR`, ruled out by F1-F3 (`7.94x`).

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, European slash dates, legacy `DK-R1..R6` codes, drops `DRAFT_2026` rows and distractors, then runs linear-in-cycle Poisson GLM (S1), proportional team-count rate GLM (S2), and H2-2026 post-policy regional run-rates (S3); wrongly flags `ROSK-SJA` while clearing `ODEN-SYD`, earning 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Nonlinear cumulative refill-cycle toxicity response (cycles 1-6) | stump | Raw regional average, binary high-cycle split, or linear-in-cycle GLM | L21, L11, L25 | ROSK-SJA flips Standard -> Intervention (+29.0); 60/100 v6 | ODEN-SYD & ESBJ-VES still misclassified; 35/100 v6 | no |
| S2 Fixed-count clinical pharmacist outreach load-dilution (theta / enr_k) | stump | Raw 2026 rate, flat team count, or proportional Poisson rate GLM | L14, L06, L17 | ODEN-SYD flips Intervention -> Standard (-38.3); 60/100 v6 | ROSK-SJA & ESBJ-VES still misclassified; 35/100 v6 | no |
| S3 Renewal-anniversary staggered biosimilar conversion exposure | stump | Raw 2026 rate, H2-2026 post-policy run-rate, or instant step policy | L07, L23, L39 | ESBJ-VES flips Intervention -> Standard (-31.9); 60/100 v6 | ROSK-SJA & ODEN-SYD still misclassified; 35/100 v6 | no |
| R1 Crosswalk, EU slash dates, deduplication & draft filter | reflex | Uncleaned join | R01, R06 | Same call once cleaned | - | - |

Level: 5 (three strictly independent all-hard pharmacoepidemiology steps on distinct axes `against`, `who`, `when`, two-sided traps on all three steps, and 12/12 `ae23e84` PASS).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ROSK-SJA | -13.76 below 160 (Standard, 146.24) | 7.58 | 189.3 (wrong: Intervention) | 196.4 (wrong: Intervention) | S1 |
| ODEN-SYD | +11.94 above 160 (Intervention, 171.94) | 4.26 | 132.2 (wrong: Standard) | 124.9 (wrong: Standard) | S2 |
| ESBJ-VES | +24.65 above 160 (Intervention, 184.65) | 8.43 | 161.6 (S3 drop 152.8 wrong: Standard) | 149.7 (wrong: Standard) | S3 |
| KOBE-HOV | +36.39 above 160 (Intervention, 196.39) | 10.43 | 181.3 (Intervention; direct 95.5 wrong) | 95.5 (wrong: Standard) | S1 |
| AARH-MID | +87.96 above 160 (Intervention, 247.96) | 12.75 | 241.6 (Intervention) | 221.2 (Intervention) | forced |
| AALB-NOR | -25.79 below 160 (Standard, 134.21) | 7.51 | 154.7 (Standard; S2/S3 over wrong) | 167.1 (wrong: Intervention) | forced |

Direct route: Raw 2024-2026 regional adverse means + raw 2026 lapsing rates + raw 2026 formulary rates wrongly clears `KOBE-HOV` (`95.5`), `ODEN-SYD` (`124.9`), and `ESBJ-VES` (`149.7`) while wrongly flagging `ROSK-SJA` (`196.4`) and `AALB-NOR` (`167.1`).

## Data provenance

Source: Generated deterministically in-house from `ag_task8/generator/core.py` and `pack.py` (Seed `8021`), simulating Danish regional pharmacovigilance cycle-level adverse event registries, monthly clinical pharmacist outreach panels, and patient-level renewal-anniversary biosimilar formulary transition logs.
Behaves like the real thing: Simulates 36,000 patient-cycle records across 6 Danish regions and cycles 1-6; 216 monthly region-outreach panel rows across 2024-2026 with organic enrollment and staffing changes plus 520 weekly 2026 outreach team case-closure rows; and 36,000 patient-level renewal-anniversary formulary discontinuation records across 2024-2026.
Genuine patterns: (1) Flat tolerance across titrated cycles 1-4 followed by steep cumulative toxicity jump at cycles 5-6 (`repeated_exposure_response`); (2) Fixed per-team clinical pharmacist outreach resolution capacity (`140` lapses/team-year) diluted inversely by 2027 enrolled panel size (`fixed_count_effect_rescaled`); (3) Annual prescription renewal-anniversary staggered conversion from branded to biosimilar pens (`staggered_conversion_at_renewal`).
Problems by process: Pre-2025 legacy regional dispensing codes (`DK-R1..DK-R6`), mixed ISO (`YYYY-MM-DD`) and European (`DD/MM/YYYY`) dates, exact duplicate warehouse export replays across the operational CSVs, and superseded `DRAFT_2026` rows in 2027 planning workbooks.
License: Synthetic (in-house CC0).
Used as is: Synthetic Danish pharmacoepidemiology persistence simulation; no external datasets altered.
Breadth: 12 usable operational files + 3 unlabelled administrative distractors = 15 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large messy CSVs (`titration_cycle_adverse_events_2024_2026.csv` > 36,100 rows and `formulary_renewal_discontinuations_2024_2026.csv` > 36,100 rows).

## Template check

Chain signature: assembly-reconciliation -> modeling -> causal-reasoning -> validation -> synthesis
Question form: which ("Which regional pharmacy networks in the Danish Regional Pharmacovigilance and Dispensing Network need mandatory adherence intervention in 2027?")
Nearest build: `ag_task8 v1` (retired pre-1207 Chesapeake Maryland US build); differs completely in geography (Denmark, DKK), organization family (`public_agency_or_regulator`), question form (`which`), skeleton (`designation_set`), and all three zero-build open lessons (`repeated_exposure_response`, `fixed_count_effect_rescaled`, `staggered_conversion_at_renewal`).

## Frontier check

Precedents: S1 cites L21 (nonlinear dose/cycle response fit linearly), L11 (naive regional baseline), L25 (coarse threshold binning); S2 cites L14 (fixed absolute capacity rescaled proportionally), L06 (denominator shift ignored), L17 (interaction of fixed resource with growing cohort); S3 cites L07 (partial calendar exposure annualized without cohort timing), L23 (staggered rollout mis-attributed to instant policy date), L39 (pooled post-policy rate without renewal-anniversary integration).
Shallow path checks: S1 linear-in-cycle Poisson GLM fits smooth cycle trend yet fails F1 2026 cycle-level RMSE (`33.33` vs `7.81`); S2 proportional team-count Poisson rate GLM fits 2024-2025 well yet fails F2 2026 enrollment-shifted RMSE (`13.48` vs `4.09`); S3 H2-2026 post-policy regional rate captures policy timing superficially yet fails F3 H2-2026 renewal-half RMSE (`19.65` vs `7.87`).
Assumption made false: (1) adverse discontinuation rises linearly with refill cycle number; (2) clinical pharmacist outreach reduces lapsing by a constant percentage of enrollment regardless of panel expansion; (3) post-policy calendar averages reflect full steady-state biosimilar exposure despite annual renewal-anniversary conversion.
Forcing: All 2,744 blind Cartesian combinations of 14 S1 x 14 S2 x 14 S3 estimators file identical regional intervention classifications (`0/2,744` flips, min golden margin `11.94`, min Cartesian margin `4.95`); composite F1-F3 rejects every rival by `3.36x` to `7.94x`.
Noun swap: Swapping Danish consecutive refill-cycle titration toxicity, fixed clinical pharmacist outreach capacity per team, and annual prescription renewal-anniversary biosimilar conversion into finance or manufacturing destroys every pharmacoepidemiology identification structure.
Run routes: All frontier run routes implemented in `core.py` file wrong calls and earn `<= 35/100` v6 (`cutoff 10`, `generous 10`, `hedge 35`, `reflex 10`, `rigorous 10`); `calibrated` has none (`observes_target: False`).
Validation handles: None; zero shipped files observe 2027 discontinuation outcomes (`observes_target: False`).
Forward window: Every open region separates cleanly in 2027: `ROSK-SJA` drops from `189.3` to `146.24` once nonlinear cycle 5-6 toxicity is estimated; `ODEN-SYD` rises from `132.2` to `171.94` once fixed-team outreach capacity is divided by 2027 enrollment; `ESBJ-VES` rises from `152.8` (S3 dropped) to `184.65` once renewal-anniversary biosimilar exposure (`87.5%` in 2027 vs `25%` in H2-2026) is integrated.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Mandatory Adherence Intervention threshold | Inclusive `>= 160.0` discontinuations per 1,000 patient-years vs strict `> 160.0` | Inclusive `>= 160.0` per 1,000 py | Pinned in `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 1.1 (`min_margin = 11.94`) |
| SF2 | Combined Non-Persistence Rate identity | `F1 + F2 + F3` per 1,000 patient-years | Exact additive sum `Total = F1 + F2 + F3` | Pinned in `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 2 |
| SF3 | Superseded `DRAFT_2026` rows in rosters and 2027 plans | Include drafts vs filter `status = ACTIVE_2027` | Filter `status = ACTIVE_2027` (6 regions) | Pinned in `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 1.1 |
| SF4 | Step 1 nonlinear refill-cycle response estimator | Cycle-factor Poisson/OLS/Huber/NB, hinge spline (knot at 4), cubic/quartic polynomial, EB shrinkage, cell-mean, sub-windows | Exact non-parametric cycle-factor + region additive rate (`V_S1_cycle_fe_rate`) | `same call`: all 14 S1 variants sit inside band and file identical classifications |
| SF5 | Step 2 fixed-count outreach capacity estimator | WLS/OLS/Poisson-MLE/Huber/LAD/ridge on `teams / enrolled_k`, seasonally adjusted, sub-windows | Exposure-weighted WLS on `teams / enrolled_k` (`V_S2_wls_fixed_cnt`) | `same call`: all 14 S2 variants sit inside band and file identical classifications |
| SF6 | Step 3 renewal-anniversary conversion exposure estimator | Exact monthly renewal-share WLS/OLS/Poisson-MLE/Huber/NB/LAD, cohort-stratified, multiplicative-ratio, sub-windows | Exposure-weighted WLS on exact renewal-anniversary biosimilar share (`V_S3_wls_renewal`) | `same call`: all 14 S3 variants sit inside band and file identical classifications |
| SF7 | Layer 1 duplicates, EU slash dates & legacy `DK-R1..R6` codes | Deduplicate on primary ID, parse ISO & `DD/MM/YYYY`, map `region_code_crosswalk.csv` | Deduplicate, standardize dates, and map crosswalk | Pinned in `DRPDN_Dispensing_Registry_Manual_2026.pdf` Sec 1.1-1.2 |
| SF8 | Non-clinical support distractors | Exclude courier fleet audit, packaging supplies, and warehouse HVAC energy | Excluded from clinical non-persistence rate | Pinned in `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 1.2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1/Filed: 6 `ACTIVE_2027` Danish regional pharmacy networks, 36,000 patient-cycle records, 216 monthly outreach-panel rows, 432 monthly renewal-cohort formulary rows. |
| 2. Unit of account | C4/Filed: Regional pharmacy network evaluated in expected chronic therapy discontinuations per 1,000 patient-years. |
| 3. Attribution window | C1: Historical archives close cleanly at `2026-12-31`; forward triage window is calendar year `2027`. |
| 4. As-of dating | Filed: Regional rosters, 2027 cohort cycle mixes, outreach staffing plans, and formulary transition schedules as of `2026-12-31`. |
| 5. Version basis | C1/Filed: Retain `status = ACTIVE_2027`, dropping superseded `DRAFT_2026` rows. |
| 6. Denominator | C4/Filed: Per 1,000 chronic patient-years (1,000 enrolled patients = 1,000 patient-years over 12 months). |
| 7. Weighting | C4/Filed: Cohort-mix shares (`sum = 1.0`) for F1; 2027 enrolled panel denominator for F2; exact monthly renewal-anniversary shares integrated across 12 months of 2027 for F3. |
| 8. Window length | C1/Converged: Full 2024-2026 panels vs 2025-2026 and 2026 sub-windows all file identical classifications (`same call`). |
| 9. Boundary inclusivity | C1: Inclusive `>= 160.0` (`INTERVENTION_REQUIRED`); minimum golden margin is `11.94`. |
| 10. Rounding path | Filed: Full floating-point precision through Combine; zero region within `11.9` of the `160.0` line. |
| 11. Tie-break | C1/Non-binding: Independent per-region binary classification with no cap or tie-break. |
| 12. Maturity and censoring | Filed: Complete historical registries through `2026-12-31`; renewal-cohort exposure schedules deterministic by anniversary month. |
| 13. Order of operations | C4/Filed: Estimate Steps 1, 2, and 3 independently on disjoint archives, then sum (`F1 + F2 + F3`). |
| 14. Row order | C1: Every estimator and aggregation is strictly permutation-invariant to CSV row order. |
| 15. Duplicate resolution | C1/Filed: Deduplicate exact export replays on primary observation ID. |
| 16. Identity normalisation | C4/Filed: Map pre-2025 legacy regional codes `DK-R1..DK-R6` via `region_code_crosswalk.csv`. |
| 17. Netting against gross | C4/Filed: Step 2 nets fixed-capacity outreach-resolved lapses (`theta * teams / enrolled_k`) from gross regional routine lapsing. |
| 18. Dimensional units | C4/Filed: Discontinuations per 1,000 patient-years, cycle proportions summing to 1.0, teams per thousand enrolled patients, anniversary biosimilar exposure fraction `[0, 1]`. |
| 19. Code and status semantics | Filed: `ACTIVE_2027`/`DRAFT_2026`, `INTERVENTION_REQUIRED`/`STANDARD_MONITORING`, `LEGACY`/`BIOSIMILAR`, `H1_RENEWAL`/`H2_RENEWAL`. |
| 20. Integerisation | C1: Discrete binary classification (`INTERVENTION_REQUIRED`, `STANDARD_MONITORING`). |
| 21. Clause scope | C1/Filed: Uniform `160.0` threshold applies identically to all six `ACTIVE_2027` regions. |
| 22. Forward window contents | Filed: 2027 cohort cycle mixes, 2027 panel/team staffing plans, and 2027 formulary transition dates shipped directly in the archive. |

## Literal reader

A literal reader who cleans all 12 operational files, maps legacy `DK-R1..DK-R6` codes, standardizes mixed ISO and European `DD/MM/YYYY` dates, drops `DRAFT_2026` rows and 3 distractors, and applies `DRPDN_Adherence_Intervention_Standard_2027.pdf` word for word finds every accounting basis and threshold pinned with zero ambiguity and zero method instructions. Running linear-in-cycle adverse models, proportional team-count rate GLMs, and H2-2026 post-policy run-rates (`rigorous`) wrongly flags `ROSK-SJA` (`189.3`) while wrongly clearing `ODEN-SYD` (`132.2`, composite F1-F3 error `3.36x`); only nonlinear cycle-specific modeling, fixed-count per-team outreach load-dilution modeling, and renewal-anniversary exposure integration pass all three falsification checks (`1.00x`) and flag `AARH-MID`, `KOBE-HOV`, `ESBJ-VES`, and `ODEN-SYD` across all 2,744 Cartesian combinations.

## Prompt contract

One plain desk-spoken paragraph, ~495 characters (~70 words), 3 sentences, question-first (`which`), passing `voice-check.py` with 0 FAIL and 0 WARN, zero imperatives, zero stacked questions, and zero template signals. Do not drop: Danish Regional Pharmacovigilance and Dispensing Network, mandatory adherence intervention (`160` expected chronic therapy discontinuations per 1,000 patient-years), the three separate components (`multi-cycle adverse discontinuation`, `routine lapsing`, `formulary conversion discontinuation`), or the linked Excel workbook, region-level CSV intervention register, and short slide deck deliverables by type. Never add: rounding instructions, statistical method names, file names, stakeholder titles, region counts, stacked questions, or warnings.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Mandatory Intervention threshold | Inclusive `>= 160.0` discontinuations per 1,000 patient-years | Filed in `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 1.1 |
| Additive non-persistence identity | `Total = F1 + F2 + F3` per 1,000 patient-years | Filed in `DRPDN_Adherence_Intervention_Standard_2027.pdf` Sec 2 |
| 2027 active regions & plans | 6 `ACTIVE_2027` regions (`KOBE-HOV`, `AARH-MID`, `ODEN-SYD`, `AALB-NOR`, `ROSK-SJA`, `ESBJ-VES`) | Filed in `regional_pharmacy_roster_2027.xlsx`, `cohort_cycle_mix_plan_2027.xlsx`, `outreach_staffing_plan_2027.xlsx`, `formulary_transition_schedule_2027.xlsx` |
| Step 1 nonlinear cycle response (`cycle_fe_rate`) | Fitted blindly on 36,000 patient-cycles (`ROSK-SJA 34.78`, `KOBE-HOV 139.63`) | Estimated blindly (14-variant S1 spread <= 4.11 ROSK, <= 10.43 KOBE) |
| Step 2 fixed-count outreach model (`wls_fixed_cnt`) | Fitted blindly on 216 monthly panel rows (`ODEN-SYD 91.19`, `AALB-NOR 53.88`) | Estimated blindly (14-variant S2 spread <= 5.62 ODEN, <= 4.06 AALB) |
| Step 3 renewal-cohort conversion model (`wls_renewal`) | Fitted blindly on 432 monthly cohort rows (`ESBJ-VES 78.10`, `AALB-NOR 42.80`) | Estimated blindly (14-variant S3 spread <= 10.79 ESBJ, <= 5.34 AALB) |

Variant battery: 42 variants across every modelled transport (14 S1 non-parametric/spline/polynomial/EB/NB/sub-window cycle estimators, 14 S2 WLS/OLS/Poisson/Huber/LAD/ridge/seasonal/sub-window fixed-count outreach estimators, 14 S3 exact-monthly/cohort/Poisson/Huber/NB/LAD/ratio/sub-window renewal-exposure estimators; 2,744 full Cartesian combinations) run blindly, every combination filing the same call (`0/2,744` flips, min golden margin `11.94`, min Cartesian margin `4.95`).

## Pre-ship check

- **Stage 3-4 gates (`gates.py ag_task8 --full`):** PASS (15/15 gates, 0 FAIL, 2 WARN; `checks.py` 558 assertions + 161 Calc-verified Excel formulas with 0 null cached values; `verify.py` zero-shared-code independent match; `figures_check.py` 325/325 matched; `steps_block_check.py` PASS; `audit_containers.py` 0 FAIL / 0 WARN; byte-identical rebuild PASS).
- **Isolated `leak-reader` (`7666f70b`):** `Verdict: CLEAR` (7/7 REVIEW lines harmless; `prompt.txt` MD5 `4fe73c9dea462a60c64715e67a48e297` and `target.zip` MD5 `7650d24667972ecdc33db4b097944ba4` unchanged through Pass 2).
- **Isolated `determinism-judge-pre` (`5d4a364e` Pass 2):** `Verdict: DETERMINISTIC` / `Disposition: APPROVE` (`correctness: passed`, `decision_reproduces: yes`, `determinism: pinned` across 0/3,136 Cartesian combinations and 0/1,056 adversarial blind combinations, `unpinned_forks: none`, `giveaway_check: pass`, `161/161` Calc-cached formulas verified with `0` null/err/diff).
- **Status:** `READY` (`2026-12-11`).

## Tried and rejected

- `ag_task8 v1` (Chesapeake Specialty Pharmacy Network Maryland US build from 2026-12-05 under pre-1207 schema): retired and replaced with v2 DRPDN Denmark under the 2026-12-07 v6 independent-steps doctrine across three zero-build open lessons (`repeated_exposure_response`, `fixed_count_effect_rescaled`, `staggered_conversion_at_renewal`).
