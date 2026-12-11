# DESIGN_NOTE -- ag_task7 (v2): HMHQC Switzerland 2027 Surgical Episode Cost Remediation Benchmark

## Intake

- **Assigned slot:** `ag_task7` (re-drawn from retired pre-1207 v1 Pacific Cascade Health Authority Canada build under the 2026-12-07 v6 independent-steps doctrine).
- **Domain / Subdomain / Objective:** `healthcare-delivery-health-economics` / `provider-quality-risk-adjustment` / `comparative-explanation`.
- **World:** **Helvetic Mutual Hospital Quality Consortium (HMHQC)**, Zurich & Bern, Switzerland (`CHF` per surgical episode; as-of cutoff `2026-12-31`, operating evaluation window `2027 Contracting Cycle`). Personas drawn via `guard.py names --geo Switzerland --seed 707`: `Reto Schurch`, `Giuseppina Isler`, `Angela Wehrli`, `Rahel Mayer`, `Lynn Ackermann`, `Jacqueline Ritter`, `Hanna Stauffer`, `Imer Bauer`.
- **Decision:** How much does each of the six `ACTIVE_2027` Swiss cantonal hospital networks (`ZURI-KSP`, `BERN-INS`, `BASE-UNI`, `GENV-HUG`, `VAUD-CHU`, `TICI-EOC`; excluding superseded `DRAFT_2026` rows) cost per comparable surgical episode against the consortium's inclusive **CHF 30,500** benchmark (`REMEDIATION_REQUIRED >= 30,500` vs `BENCHMARK_COMPLIANT < 30,500`) across the exact additive sum `Total = C1_Staging_Hub_Complication + C2_Reference_Acuity_Surgical + C3_Surgical_Originated_Overrun`?
- **Deliverable:** Linked Excel workbook (`hmhqc_2027_surgical_cost_benchmark.xlsx`).

## Draw

- **Answer shape / Decision form:** Shape `03` (`bridge` / `structural_verdict`); `gate_g: confirm_surface_read`; `role_family: finance_controller`; `stump_strategy: uncertainty_hold`; `shell: how-much | how | xlsx`.
- **Three zero-build open lessons on three distinct axes:**
  1. **Step 1 (`who` -> `inherited_attribute_from_other_unit`):** Bundled post-operative complication costs inherit from the patient's upstream pre-operative `staging_hub` rather than the receiving step-down `discharge_hospital`, while skewed procedure-class mixes (`CARDIAC_VALVE`, `ORTHO_REVISION`, `VASCULAR_GRAFT`) confound raw staging-hub averages (`ZURI-KSP` offloads high-cost cardiac/vascular transfers to `TICI-EOC` and `VAUD-CHU` while keeping high-share `ORTHO_REVISION` cases locally, dropping naive discharge-hospital averages to `4,389` vs true `7,241`, opening `ZURI-KSP`).
  2. **Step 2 (`against` -> `errors_in_covariate`):** Pre-operative clinical acuity scores carry channel-specific classical screening noise (`PRIMARY_CARE_REFERRAL` reliability ~`0.20` vs `HOSPITAL_PREADMIT` reliability ~`0.47`), attenuating naive OLS and hospital-season FE-OLS risk-adjustment slopes by roughly two-thirds (`688` vs `2,546` CHF/acuity unit) and pushing high-acuity tertiary network `GENV-HUG` above `30,500` (`7,173` vs true `4,546`, opening `GENV-HUG`) unless de-attenuated via 2,200 paired pre-operative workups.
  3. **Step 3 (`when` -> `dated_cause_by_own_metric`):** Multi-ward length-of-stay overrun cascades begin in the originating ward three days before discharge signoff (`t-3`) across three units with starkly different baseline scales and standard deviations (`SURGICAL_THEATRE` SD `2.2`, `PHARMACY_DISPENSING` SD `11.0`, `REHAB_DISCHARGE` SD `18.0`); final-signoff attribution, same-day peak deviations, and raw unstandardized onset deviations blame downstream wards while hiding `BASE-UNI` surgical-theatre bottlenecks (`2,290` vs true `6,584`, opening `BASE-UNI`).

## Results chain

| ID | Result | Area | Graded as | Pinned | Band | Hurried | Depends | Independent evidence |
|---|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 bundled complication, surgical acuity, paired workup, and daily ward telemetry archives | assembly-reconciliation | Step-by-Step | Deduplicated primary IDs, ISO/CH dates, `CH-H1..H6` mapped, `ACTIVE_2027` only | Exact counts | unfinished chain: retains duplicate export replays or `DRAFT_2026` rows | - | `hospital_network_roster_2027.xlsx` and `hospital_code_crosswalk.csv` |
| R2 | Originating-hub procedure-standardized bundled complication cost `C1` (CHF/episode) across all six networks | decomposition-attribution | Step 1 (Ask 1) | Equal-weight (`1/3`, `1/3`, `1/3`) procedure-standardized complication cost by `staging_hub` | `ZURI-KSP` 6,911-7,371; `TICI-EOC` 3,077-3,447 | method shortcut: discharge-hospital average (`ZURI-KSP` 4,389) or unstandardized staging-hub mean (`5,877`) | - | `bundled_complication_ledger_2025_2026.csv` and `procedure_reference_weights_2027.xlsx` |
| R3 | Acuity-standardized baseline surgical cost `C2` at Reference Acuity `X* = 0` (CHF/episode) across all six networks | missingness-measurement | Step 2 (Ask 2) | Hospital intercept at `X* = 0` after de-attenuating channel-specific pre-op acuity screening noise | `GENV-HUG` 4,377-4,890; `VAUD-CHU` 4,499-5,043 | method shortcut: hospital-season FE-OLS (`GENV-HUG` 7,173) or hospital-preadmit-only OLS (`6,490`) ignoring paired workups | - | `surgical_acuity_cost_panel_2024_2026.csv` and `paired_acuity_workups_2025_2026.csv` |
| R4 | Surgical-originated bottleneck overrun cost `C3` (CHF/episode) across all six networks | missingness-measurement | Step 3 (Ask 3) | Total surgical-theatre-originated overrun CHF dated by earliest own-norm departure divided by standardized episode denominator (`120`) | `BASE-UNI` 6,302-6,788; `TICI-EOC` 2,874-3,280 | method shortcut: final-signoff ward (`BASE-UNI` 2,489), same-day peak z-score (`2,290`), or raw unstandardized deviation (`0`) | - | `daily_ward_telemetry_2024_2026.csv`, `ward_overrun_incidents_2024_2026.csv`, and `hospital_network_roster_2027.xlsx` |
| R5 | Native-unit historical falsification diagnostics F1-F3 (composite error ratio) | validation | Step-by-Step | 2026 external-transfer complication RMSE (F1), paired-workup acuity quartile RMSE (F2), held-out 2026 cascade onset precursor z-score gap (F3) | Golden 1.00x vs >=15.0x rivals | self-confirming check: evaluates pooled discharge totals without testing external transfer inheritance, paired-workup quartiles, or `t-3` cascade onset precursors | R2, R3, R4 | 2026 external transfers, 2,200 paired workups, 2026 ward telemetry cascades |
| R6 | 2027 Remediation verdicts (`ZURI-KSP`, `BERN-INS`, `BASE-UNI` `REMEDIATION_REQUIRED`; `GENV-HUG`, `VAUD-CHU`, `TICI-EOC` `BENCHMARK_COMPLIANT`) | synthesis | Recommendation | `Total = C1 + C2 + C3 >= 30,500` CHF/episode (inclusive) | Exact verdict set across 2,940 variants | unfinished chain: combines unadjusted streams clearing `ZURI-KSP` and `BASE-UNI` while flagging `GENV-HUG` | R2, R3, R4, R5 | `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 1.1 & Sec 2 |

Carry-forward: R2 (`step1_key_chf`, Step 1, 25 pts) moves only when S1 is dropped; R3 (`step2_key_chf`, Step 2, 25 pts) moves only when S2 is dropped; R4 (`step3_key_chf`, Step 3, 25 pts) moves only when S3 is dropped; R6 (`call_summary`, Recommendation, 15 pts) combines R2 + R3 + R4 and flips whenever any single stump (S1, S2, or S3) is dropped. No cross-step figure is double-graded.

## Effort test

| Result | Quick | Careful | Thorough | Precedent |
|---|---|---|---|---|
| R1 Conformed archives | Missed | Right | Right | R01, R06 |
| R2 Originating-hub complication cost C1 | Missed | Missed | Right | L03, L11, L23 |
| R3 De-attenuated reference-acuity cost C2 | Missed | Missed | Right | L13, L14, L39 |
| R4 Earliest own-norm overrun cost C3 | Missed | Missed | Right | L21, L17, L82 |
| R5 Historical falsification F1-F3 | Missed | Missed | Right | L28 |
| R6 2027 Remediation verdicts | Missed | Missed | Right | L11 |

Largest single hint: Naming upstream staging-hub procedure standardization, paired-workup acuity EIV de-attenuation, or earliest own-norm cascade onset dating rescues 1 of 6 results (+25 pts on its own step, leaving the other two hard steps and the remediation verdict set missed).
Pair estimate: 10.0 on the v6 rubric for the rigorous standard careful run (strictly <= 35; 10 points instruction following only, 0/75 across the three independent hard steps and 0/15 on the Recommendation); any single hard step lost earns 60/100; any two hard steps lost earn 35/100 (strictly under 50).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task7` against `ag_task7/generator/effort.json` (generated by `ag_task7/generator/results.py`).

## Stump core

Unobserved part: (1) Upstream pre-operative staging-hub complication intensity masked beneath cantonal step-down transfers and procedure-class mix confounding (`inherited_attribute_from_other_unit`); (2) Noise-free true patient pre-op acuity `X*` masked beneath classical channel-specific screening error across primary-care (`rel ~ 0.20`) and hospital pre-admission (`rel ~ 0.47`) intakes (`errors_in_covariate`); (3) True multi-ward overrun cascade originator masked beneath downstream discharge signoff tickets, same-day downstream peaks, and disparate ward telemetry baseline scales (`dated_cause_by_own_metric`).
Instruments: (1) Cross-hospital external step-down transfer episodes recording both `staging_hub` and `discharge_hospital` across 18,000 settled episodes; (2) 2,200 paired dual-assessment pre-op workups `(W1, W2, Y)` across both intake channels; (3) 19,710 daily ward-level telemetry observations across three units over 1,095 days exhibiting clean `t-3` onset precursors prior to `t` discharge overruns.
Referee: Native-unit out-of-sample falsification F1 (held-out 2026 external transfer cell RMSE CHF `95.23` vs `1,631.91` discharge-std / `2,509.20` raw discharge), F2 (independent paired-workup acuity quartile RMSE CHF `95.28` vs `769.29` FE-OLS / `561.91` preadmit-only OLS), and F3 (2026 cascade onset precursor diagnostics, golden `1.00x` vs `>20x` rivals); composite error ratio `1.00x` golden versus `>30x` rivals (`observes_target: False`).
Strongest standard route: Cleans all Layer 1 mess, then computes procedure-standardized discharge-hospital complication averages (S1), fits hospital-and-season FE-OLS on observed pre-op acuity scores (S2), and attributes ward overruns by same-day peak standardized telemetry deviation (S3) -> wrongly clears `ZURI-KSP` (`13,980`) and `BASE-UNI` (`12,000`) while wrongly flagging `GENV-HUG` (`16,890`) and `TICI-EOC` (`15,040`), earning `10/100` v6.
Said out loud: (S1) `ZURI-KSP` offloads high-cost cardiac and vascular step-down discharges to `TICI-EOC` and `VAUD-CHU` while keeping a high share of lower-cost ortho revisions locally, so discharge-hospital and unstandardized staging-hub means hide `ZURI-KSP`'s true complication cost; (S2) Pre-op clinical acuity scores carry channel-specific classical screening noise that attenuates OLS and FE-OLS risk-adjustment slopes by ~73%, leaving high-acuity `GENV-HUG` penalized above CHF `30,500` unless de-attenuated via dual-assessment workups; (S3) Overrun cascades originate three days before discharge signoff in units with starkly different baseline scales, so discharge signoff tickets, same-day peaks, and raw-unit deviations blame downstream wards while hiding `BASE-UNI` surgical-theatre bottlenecks.
Worth: Dropping S1 moves `ZURI-KSP` by `-2,852` CHF (`13.6x` spread); dropping S2 moves `GENV-HUG` by `+2,627` CHF (`11.7x` spread); dropping S3 moves `BASE-UNI` by `-4,294` CHF (`26.6x` spread); every single drop flips its hospital network's compliance verdict.
Regimes: Two-sided on all three steps: under-correction flips `ZURI-KSP` (S1), `GENV-HUG` (S2), and `BASE-UNI` (S3); over-correction (local-retention-scaled staging cost on S1, hospital-preadmit slope divided by pooled reliability on S2, any-day surgical spike attribution on S3) flips `ZURI-KSP` (S1), `VAUD-CHU` (S2), and `GENV-HUG`/`VAUD-CHU`/`TICI-EOC` (S3).
Sharp: `CORE PASS level 5` and `AUDIT PASS` in `ag_task7/generator/core.py` (Seed `7021`): `0/2,940` Cartesian flips across 43 blind variants (`14 x 14 x 15`), `min_margin = CHF 1,649.7`, `cart_min_margin = CHF 1,476.0`, `12/12` `ae23e84` guard PASS.
Earns: Golden `100`; any 1 hard step lost `60/60/60`; any 2 hard steps lost `35/35/35`; reflex `10`; rigorous `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Helvetic Mutual Hospital Quality Consortium (HMHQC), Switzerland (`CHF` per surgical episode, as-of `2026-12-31`, evaluation cycle `2027 Contracting Cycle`, personas `Reto Schurch`, `Giuseppina Isler`, `Angela Wehrli`, `Rahel Mayer`, `Lynn Ackermann`, `Jacqueline Ritter`, `Hanna Stauffer`, `Imer Bauer`).
Frozen: Seed `7021` DGP parameters, six `ACTIVE_2027` cantonal hospital networks (`ZURI-KSP`, `BERN-INS`, `BASE-UNI` `REMEDIATION_REQUIRED >= 30,500`; `GENV-HUG`, `VAUD-CHU`, `TICI-EOC` `BENCHMARK_COMPLIANT < 30,500`), and the 43-variant blind analysis contract.
Files: 15 files under `ag_task7/target/` (`ag_task7/target.zip`): `HMHQC_Quality_Cost_Standard_2027.pdf`, `HMHQC_Clinical_Operations_Manual_2026.pdf`, `hospital_network_roster_2027.xlsx`, `hospital_code_crosswalk.csv`, `consortium_cost_bulletin_2024_2026.xlsx`, `procedure_reference_weights_2027.xlsx`, `bundled_complication_ledger_2025_2026.csv`, `surgical_acuity_cost_panel_2024_2026.csv`, `paired_acuity_workups_2025_2026.csv`, `daily_ward_telemetry_2024_2026.csv`, `ward_overrun_incidents_2024_2026.csv`, `transfer_agreements_register_2026.csv`, plus 3 unlabelled administrative distractors (`hmhqc_campus_parking_review_2026.pdf`, `hospital_laundry_linen_log_2026.csv`, `canteen_refrigeration_checks_2026.xlsx`).
Never filed: No realized 2027 hospital episode costs, no cascade ground-truth labels, and zero statistical method names, formulas, rankings, or remediation verdicts in any input file or metadata description.
Goldens: Linked Calc-verified Excel workbook `ag_task7/golden/hmhqc_2027_surgical_cost_benchmark.xlsx` (8 live-formula tabs + chart) packed in `ag_task7/golden.zip`, plus `ag_task7/submission.md`.
Free: Narrative prose, visual layout, chart formatting, and exact cell coordinates (verified via `figures_check.py`, `checks.py`, and `verify.py`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Originating-hub standardized bundled complication cost C1 (CHF/episode) | hard | S1 | Per-network originating-hub complication costs (`ZURI-KSP 7,241`, band 6,911 to 7,371; `TICI-EOC 3,220`, band 3,077 to 3,447); full 6-network schedule | 25.0 |
| Independent step 2: Acuity-standardized baseline surgical cost C2 at Reference Acuity X*=0 (CHF/episode) | hard | S2 | Per-network de-attenuated surgical baselines (`GENV-HUG 4,546`, band 4,377 to 4,890; `VAUD-CHU 4,868`, band 4,499 to 5,043); full 6-network schedule | 25.0 |
| Independent step 3: Surgical-originated bottleneck overrun cost C3 (CHF/episode) | hard | S3 | Per-network earliest own-norm surgical overrun costs (`BASE-UNI 6,584`, band 6,302 to 6,788; `TICI-EOC 3,159`, band 2,874 to 3,280); full 6-network schedule | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Dropping any single hard step earns 60/100; dropping any two hard steps earns 35/100 (strictly under 50).
Combine: Sums `Total_Episode_Cost = C1 + C2 + C3` and classifies each cantonal hospital network against the inclusive CHF `30,500`/episode benchmark for the 15-point Final Recommendation; combined totals sit in Combine and deliverables and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, any two lost earn 35, and the reflex route earns 10.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three independent steps land inside every band and file the exact same remediation verdicts (`ZURI-KSP`, `BERN-INS`, `BASE-UNI` `REMEDIATION_REQUIRED`; `GENV-HUG`, `VAUD-CHU`, `TICI-EOC` `BENCHMARK_COMPLIANT`) with >= CHF `1,476` worst-case margin across all 2,940 Cartesian combinations: (1) Hub-by-procedure additive OLS / Huber / ridge / IPW standardization (`V_S1_ols_hub_proc`, `V_S1_ipw_proc_std`) for Step 1, (2) Empirical-Bayes shrunk and trimmed hub-procedure cell estimators (`V_S1_cell_std_eb25`, `V_S1_cell_std_trim5`) for Step 1, (3) Symmetric paired-workup IV (`V_S2_iv_sym`) and channel-specific method-of-moments EIV (`V_S2_mom_ch`) for Step 2, (4) SIMEX extrapolation (`V_S2_simex_inv`) and Deming orthogonal regression (`V_S2_deming`) for Step 2, (5) Day-of-week adjusted MAD (`V_S3_mad_dow_z25`) and trimmed-SD own-norm onset detection (`V_S3_trim82_z25`) for Step 3, and (6) Rolling 90/120-day MAD (`V_S3_roll90_z25`) and IQR / log-MAD onset detection (`V_S3_iqr_z25_lb4`, `V_S3_logmad_z25`) for Step 3.
Wrong approaches: (1) Standard rigorous workflow using procedure-standardized discharge-hospital means (S1), hospital-season FE-OLS on observed pre-op acuity (S2), and same-day peak standardized telemetry attribution (S3) wrongly clears `ZURI-KSP` (`13,980`) and `BASE-UNI` (`12,000`) while wrongly flagging `GENV-HUG` (`16,890`) and `TICI-EOC` (`15,040`), ruled out by composite falsification F1-F3 (`>30x` vs `1.00x` golden); (2) Over-simplified corrections scaling staging cost by local retention share (S1), dividing pre-admission slope by pooled reliability (S2), and attributing any-day surgical telemetry spikes regardless of onset order (S3) wrongly flip `ZURI-KSP`, `VAUD-CHU`, `GENV-HUG`, and `TICI-EOC`, ruled out by F1-F3.

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, Swiss slash dates, legacy `CH-H1..H6` codes, drops `DRAFT_2026` rows and distractors, then uses procedure-standardized discharge-hospital complication means (S1), hospital-season FE-OLS on observed pre-op acuity (S2), and same-day peak ward telemetry attribution (S3); wrongly clears `ZURI-KSP` and `BASE-UNI` while flagging `GENV-HUG` and `TICI-EOC`, earning 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Originating staging-hub procedure-standardized complication attribution | stump | Discharge-hospital raw/standardized mean or unstandardized staging-hub mean | L03, L11, L23 | ZURI-KSP flips Remediation -> Compliant (-2,852 CHF); 60/100 v6 | GENV-HUG & BASE-UNI still misclassified; 35/100 v6 | no |
| S2 Paired-workup channel-specific pre-op acuity EIV de-attenuation | stump | Unadjusted mean, hospital-season FE-OLS, or pre-admit-only OLS | L13, L14, L39 | GENV-HUG flips Compliant -> Remediation (+2,627 CHF); 60/100 v6 | ZURI-KSP & BASE-UNI still misclassified; 35/100 v6 | no |
| S3 Earliest own-norm multi-ward cascade onset dating | stump | Final discharge signoff ward, same-day peak z-score, or raw unstandardized deviation | L21, L17, L82 | BASE-UNI flips Remediation -> Compliant (-4,294 CHF); 60/100 v6 | ZURI-KSP & GENV-HUG still misclassified; 35/100 v6 | no |
| R1 Crosswalk, Swiss slash dates, deduplication & draft filter | reflex | Uncleaned join | R01, R06 | Same call once cleaned | - | - |

Level: 5 (three strictly independent all-hard health-economics steps on distinct axes `who`, `against`, `when`, two-sided traps on all three steps, and 12/12 `ae23e84` PASS).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ZURI-KSP | +2,028 above 30,500 (Remediation, 16,528) | 210 | 13,980 (wrong: Compliant) | 13,360 (wrong: Compliant) | S1 |
| GENV-HUG | -2,229 below 30,500 (Compliant, 12,271) | 224 | 16,890 (wrong: Remediation) | 16,860 (wrong: Remediation) | S2 |
| BASE-UNI | +1,650 above 30,500 (Remediation, 16,150) | 162 | 12,000 (wrong: Compliant) | 12,250 (wrong: Compliant) | S3 |
| BERN-INS | +1,781 above 30,500 (Remediation, 16,281) | 156 | 15,460 (Remediation) | 17,450 (Remediation) | forced |
| VAUD-CHU | -2,368 below 30,500 (Compliant, 12,132) | 249 | 12,540 (Compliant) | 11,210 (Compliant) | forced |
| TICI-EOC | -3,383 below 30,500 (Compliant, 11,117) | 165 | 15,040 (wrong: Remediation) | 15,420 (wrong: Remediation) | forced |

Direct route: Raw discharge-hospital complication means + unadjusted surgical cost means + discharge-signoff ward overruns wrongly clears `ZURI-KSP` (`13,360`) and `BASE-UNI` (`12,250`) while flagging `GENV-HUG` (`16,860`) and `TICI-EOC` (`15,420`).

## Data provenance

Source: Generated deterministically in-house from `ag_task7/generator/core.py` and `pack.py` (Seed `7021`), simulating HMHQC Switzerland cantonal hospital bundled complication settlements, surgical pre-operative acuity panels with paired dual-assessment workups, and daily multi-ward operational telemetry linked to length-of-stay overrun tickets.
Behaves like the real thing: Simulates 18,000 settled bundled surgical complication episodes across 2025-2026 with inter-cantonal step-down transfers; 18,000 surgical acuity cases plus 2,200 paired pre-op workups across 2024-2026; and 19,710 daily ward telemetry readings across 654 multi-ward length-of-stay overrun incidents over 1,095 days.
Genuine patterns: (1) Cross-canton step-down transfers where `ZURI-KSP` stages high-cost cardiac/vascular patients discharged at `TICI-EOC` and `VAUD-CHU`; (2) Channel-specific classical screening noise in pre-op acuity (`PRIMARY_CARE_REFERRAL` rel ~`0.20`, `HOSPITAL_PREADMIT` rel ~`0.47`) recoverable from paired workups; (3) Multi-ward overrun cascades beginning three days before discharge signoff in units with distinct baseline scales and variances.
Problems by process: Pre-2025 legacy cantonal registry codes (`CH-H1..CH-H6`), mixed ISO (`YYYY-MM-DD`) and Swiss (`DD/MM/YYYY`) dates, exact duplicate batch export replays (~626 across four operational CSV logs), and superseded `DRAFT_2026` rows in planning workbooks.
License: Synthetic (in-house CC0).
Used as is: Synthetic Swiss cantonal hospital quality benchmarking simulation; no external datasets altered.
Breadth: 12 usable operational files + 3 unlabelled administrative distractors = 15 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including three large messy CSV logs (`bundled_complication_ledger_2025_2026.csv` 18,200 rows, `surgical_acuity_cost_panel_2024_2026.csv` 18,180 rows, `daily_ward_telemetry_2024_2026.csv` 19,900 rows).

## Template check

Chain signature: assembly-reconciliation -> decomposition-attribution -> missingness-measurement -> validation -> synthesis
Question form: how-much ("How much does each active cantonal network cost per surgical episode against the consortium's CHF 30,500 benchmark on the 2024 to 2026 records?")
Nearest build: `ag_task7 v1` (retired pre-1207 British Columbia Canada CAD build); differs completely in geography (Switzerland, CHF), organization family (`nonprofit_or_charity`), skeleton (`certify_figure_against_line`), and all three zero-build open health-economics lessons (`inherited_attribute_from_other_unit`, `errors_in_covariate`, `dated_cause_by_own_metric`).

## Frontier check

Precedents: S1 cites L03 (attribute inherited from upstream staging hub), L11 (naive discharge grouping flips network call), L23 (procedure-mix confounding masks raw hub average); S2 cites L13 (channel-specific measurement-error attenuation in clinical covariate), L14 (wrong reliability weighting across intake channels), L39 (paired assessment calibration ignored); S3 cites L21 (multi-day cascade lead-lag onset precedes ticket signoff), L17 (heterogeneous unit scales break raw deviation cutoffs), L82 (same-day peak blames downstream unit).
Shallow path checks: S1 procedure-standardized discharge averages fit local discharge groups cleanly yet fail F1 2026 external-transfer complication prediction (`1,631.9` vs `95.2` CHF); S2 hospital-season FE-OLS controls hospital and seasonality cleanly yet fails F2 paired-workup acuity quartiles (`769.3` vs `95.3` CHF); S3 same-day peak standardized deviations normalize unit scales cleanly yet miss `t-3` onset precursors completely (`F3 > 20x`).
Assumption made false: (1) bundled complication cost belongs to the receiving step-down discharge hospital rather than the upstream staging hub; (2) observed pre-op clinical acuity scores measure true patient risk without classical channel-specific screening error; (3) the ward closing an overrun ticket or peaking on discharge day is the ward where the cascade began.
Forcing: All 2,940 blind Cartesian combinations of 14 S1 x 14 S2 x 15 S3 estimators file identical 2027 remediation verdicts (`ZURI-KSP`, `BERN-INS`, `BASE-UNI` `REMEDIATION_REQUIRED`; `GENV-HUG`, `VAUD-CHU`, `TICI-EOC` `BENCHMARK_COMPLIANT`; `0/2,940` flips, min golden margin CHF `1,649.7`, min Cartesian margin CHF `1,476.0`); composite F1-F3 rejects every rival cleanly.
Noun swap: Swapping Swiss cantonal surgical staging-hub transfers, pre-operative acuity screening channels, and surgical-theatre-to-pharmacy-to-rehab ward cascades into finance or retail destroys every clinical attribution structure.
Run routes: All frontier run routes implemented in `core.py` file wrong calls and earn `10/100` v6 (`cutoff 10`, `generous 10`, `hedge 10`, `reflex 10`, `rigorous 10`); `calibrated` has none (`observes_target: False`).
Validation handles: None; zero shipped files observe 2027 episode costs or cascade origin labels (`observes_target: False`).
Forward window: Every open hospital network separates cleanly against CHF `30,500`: `ZURI-KSP` climbs from `13,980` to `16,528` once complications follow staging hub with procedure standardization; `GENV-HUG` drops from `16,890` to `12,271` once acuity screening noise is de-attenuated; `BASE-UNI` climbs from `12,000` to `16,150` once overrun cascades are dated to earliest own-norm ward departure.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Remediation benchmark threshold | Inclusive `>= 30,500` CHF/episode vs strict `> 30,500` | Inclusive `>= 30,500` CHF/episode | Pinned in `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 1.1 (`min_margin = CHF 1,650`) |
| SF2 | Comparable episode cost identity | Exact additive sum `Total = C1 + C2 + C3` (CHF/episode) | Exact additive sum `C1 + C2 + C3` | Pinned in `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 2 |
| SF3 | Superseded `DRAFT_2026` rows in network roster and weights | Include drafts vs filter `status = ACTIVE_2027` | Filter `status = ACTIVE_2027` (6 networks) | Pinned in `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 1.1 |
| SF4 | Step 1 originating-hub complication attribution & standardization | Staging-hub cell mean/trimmed/median/EB/lognorm vs additive hub+proc OLS/Huber/ridge/IPW vs 2025/2026 sub-windows | Equal-weight (`1/3`, `1/3`, `1/3`) procedure-standardized `staging_hub` mean (`V_S1_cell_std_mean`) | `same call`: all 14 S1 variants sit inside band and file identical verdicts |
| SF5 | Step 2 reference-acuity surgical baseline estimand | Acuity-standardized baseline surgical cost evaluated at Reference Acuity `X* = 0` | Hospital intercept at `X* = 0` after de-attenuating pre-op acuity slope | Pinned in `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 2.2 |
| SF6 | Step 2 paired-workup EIV de-attenuation estimator | Channel regression calibration vs channel/pooled MoM vs symmetric/directional IV vs SIMEX vs Deming vs Huber vs sub-windows | Channel-specific regression calibration (`V_S2_regcal_ch`) | `same call`: all 14 S2 variants sit inside band and file identical verdicts |
| SF7 | Step 3 surgical-originated overrun cost basis | Sum of surgical-theatre-originated ward overrun CHF divided by consortium episode denominator (`120`) | Earliest own-norm departure across 3 wards attributed to `SURGICAL_THEATRE`, divided by `120` | Pinned in `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 2.3 |
| SF8 | Step 3 own-norm cascade onset detector | MAD (`z=2.2..3.0`, `lb=3..5`), DOW-adjusted MAD, trimmed-SD, IQR, rolling 90/120-day MAD, log-MAD, winsorized z | Global per-(hospital, unit) MAD (`z >= 2.5`, lookback 4 days, `V_S3_mad_z25_lb4`) | `same call`: all 15 S3 variants sit inside band and file identical verdicts |
| SF9 | Layer 1 duplicates, Swiss slash dates & legacy `CH-H1..H6` codes | Deduplicate on primary ID, parse ISO & `DD/MM/YYYY`, map `hospital_code_crosswalk.csv` | Deduplicate, standardize dates, and map crosswalk | Pinned in `HMHQC_Clinical_Operations_Manual_2026.pdf` Sec 1.1-1.2 |
| SF10 | Non-clinical administrative support files | Exclude campus parking review, laundry linen log, and canteen refrigeration checks | Excluded from surgical cost benchmark | Pinned in `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 1.2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1/Filed: 6 `ACTIVE_2027` Swiss cantonal hospital networks, 18,000 settled bundled complication episodes, 18,000 surgical acuity episodes + 2,200 paired workups, 19,710 daily ward telemetry rows across 654 overrun incidents. |
| 2. Unit of account | C4/Filed: Cantonal hospital network evaluated in CHF per comparable surgical episode. |
| 3. Attribution window | C1: Historical archives close cleanly at `2026-12-31`; forward contracting benchmark applies to `2027`. |
| 4. As-of dating | Filed: Network rosters, procedure reference weights, and transfer registers as of `2026-12-31`. |
| 5. Version basis | C1/Filed: Retain `status = ACTIVE_2027`, dropping superseded `DRAFT_2026` rows. |
| 6. Denominator | C4/Filed: Per episode (`1/3` equal procedure weight for C1; per-case acuity-adjusted baseline at `X*=0` for C2; standardized overrun episode denominator `120` per network in `hospital_network_roster_2027.xlsx` for C3). |
| 7. Weighting | C4/Filed: Equal `1/3` weights across `CARDIAC_VALVE`, `ORTHO_REVISION`, `VASCULAR_GRAFT` (filed in `procedure_reference_weights_2027.xlsx`); case-level regression for C2; exact CHF sum over surgical-originated overrun incidents divided by denominator for C3. |
| 8. Window length | C1/Converged: Full historical panels vs sub-windows (`2025`/`2026` S1, `2025-26`/`2026` S2) and rolling/global baselines (S3) all file identical verdicts (`same call`). |
| 9. Boundary inclusivity | C1: Inclusive `>= 30,500` CHF (`REMEDIATION_REQUIRED`); minimum golden margin is CHF `1,650`. |
| 10. Rounding path | Filed: Full floating-point precision through Combine; zero network within CHF `1,475` of `30,500`. |
| 11. Tie-break | C1/Non-binding: Independent per-network binary compliance verdict with no cap or tie-break. |
| 12. Maturity and censoring | Filed: All bundled complication episodes are `SETTLED` through `2026-12-31`; zero open claims or censoring. |
| 13. Order of operations | C4/Filed: Estimate Steps 1, 2, and 3 independently on disjoint archives, then sum (`C1 + C2 + C3`). |
| 14. Row order | C1: Every estimator and aggregation is strictly permutation-invariant to CSV row order. |
| 15. Duplicate resolution | C1/Filed: Deduplicate exact batch export replays on primary key (`episode_id`, `case_id`, `workup_pair_id`, `telemetry_id`, `incident_id`). |
| 16. Identity normalisation | C4/Filed: Map pre-2025 legacy cantonal registry codes `CH-H1..CH-H6` via `hospital_code_crosswalk.csv`. |
| 17. Netting against gross | C4/Filed: Step 2 adjusts observed surgical cost by `beta * W` to reference acuity `X* = 0`; Step 1 attributes complications to originating `staging_hub`. |
| 18. Dimensional units | C4/Filed: Swiss francs (`CHF`) per surgical episode, standardized clinical acuity score units, and ward operational load index units. |
| 19. Code and status semantics | Filed: `ACTIVE_2027`/`DRAFT_2026`, `CARDIAC_VALVE`/`ORTHO_REVISION`/`VASCULAR_GRAFT`, `PRIMARY_CARE_REFERRAL`/`HOSPITAL_PREADMIT`, `SURGICAL_THEATRE`/`PHARMACY_DISPENSING`/`REHAB_DISCHARGE`. |
| 20. Integerisation | C1: Discrete binary compliance verdict (`REMEDIATION_REQUIRED`, `BENCHMARK_COMPLIANT`). |
| 21. Clause scope | C1/Filed: Uniform CHF `30,500` threshold applies identically to all six `ACTIVE_2027` cantonal hospital networks. |
| 22. Forward window contents | Filed: Active hospital roster, procedure reference weights (`1/3`, `1/3`, `1/3`), reference acuity (`0.0`), and standardized overrun denominator (`120`) shipped directly in the archive. |

## Literal reader

A literal reader who cleans all 12 operational files, maps legacy `CH-H1..CH-H6` codes, standardizes mixed ISO and Swiss `DD/MM/YYYY` dates, drops `DRAFT_2026` rows and 3 administrative distractors, and applies `HMHQC_Quality_Cost_Standard_2027.pdf` word for word finds every accounting basis, denominator, and threshold pinned with zero ambiguity and zero method instructions. Running discharge-hospital averages, hospital-season FE-OLS on observed acuity, and same-day peak ward attribution (`rigorous`) wrongly clears `ZURI-KSP` (`13,980`) and `BASE-UNI` (`12,000`) while flagging `GENV-HUG` (`16,890`) and `TICI-EOC` (`15,040`); only staging-hub procedure standardization, paired-workup acuity EIV de-attenuation, and earliest own-norm cascade onset dating pass all three falsification checks (`1.00x`) and flag `ZURI-KSP`, `BERN-INS`, and `BASE-UNI` across all 2,940 Cartesian combinations.

## Prompt contract

One plain desk-spoken paragraph, 514 characters (79 words), 3 sentences, stakes-first (`how-much`), passing `voice-check.py` with 0 FAIL and 0 WARN, zero method words, zero stacked questions, and zero template signals. Do not drop: Helvetic Mutual Hospital Quality Consortium, 2027 contracting freeze cost remediation decision, CHF 30,500 benchmark, 2024 to 2026 records, the compliance verdicts, total episode costs, and three statutory cost components, or the linked Excel workbook deliverable by type. Never add: rounding instructions, statistical method names (such as "standardized"), file names, stakeholder titles, network counts, stacked questions, or warnings.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Remediation benchmark threshold | Inclusive `>= 30,500` CHF/episode | Filed in `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 1.1 |
| Additive episode cost identity | `Total = C1 + C2 + C3` (CHF/episode) | Filed in `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 2 |
| Reference procedure weights & overrun denominator | Equal `1/3` per procedure class; reference acuity `0.0`; denominator `120` | Filed in `procedure_reference_weights_2027.xlsx` and `hospital_network_roster_2027.xlsx` |
| Step 1 originating-hub complication cost (`cell_std_mean`) | Fitted blindly on 18,000 settled episodes (`ZURI-KSP 7,241`, `TICI-EOC 3,220`) | Estimated blindly (14-variant S1 spread <= 130 CHF ZURI, <= 125 CHF TICI) |
| Step 2 acuity-adjusted surgical baseline (`regcal_ch`) | Fitted blindly on 18,000 cases + 2,200 paired workups (`GENV-HUG 4,546`, `VAUD-CHU 4,868`) | Estimated blindly (14-variant S2 spread <= 225 CHF GENV, <= 250 CHF VAUD) |
| Step 3 earliest own-norm overrun cost (`mad_z25_lb4`) | Fitted blindly on 19,710 telemetry rows + 654 incidents (`BASE-UNI 6,584`, `TICI-EOC 3,159`) | Estimated blindly (15-variant S3 spread <= 165 CHF BASE, <= 165 CHF TICI) |

Variant battery: 43 variants across every modelled transport (14 S1 staging-hub cell/trimmed/median/EB/lognorm/OLS/ridge/Huber/IPW/sub-window estimators, 14 S2 channel-regcal/MoM/IV/SIMEX/Deming/Huber/sub-window estimators, 15 S3 MAD/DOW-MAD/trimmed-SD/IQR/rolling-MAD/log-MAD/winsorized onset estimators; 2,940 full Cartesian combinations) run blindly in `analysis.py`; every single variant and Cartesian combination files the same call (`0/2,940` flips, min golden margin CHF `1,649.7`, min Cartesian margin CHF `1,476.0`).

## Pre-ship check

- **Stage 3-4 gates (`gates.py ag_task7 --full`):** PASS (15/15 gates, 0 FAIL, 2 WARN; `checks.py` + `verify.py` zero-shared-code match; `figures_check.py` PASS; `steps_block_check.py` PASS; `audit_containers.py` 0 FAIL / 0 WARN; byte-identical rebuild PASS; positive Swiss DRG cost scale against inclusive CHF 30,500 line).
- **Isolated `leak-reader` Pass 2 (`378434b1`):** `Verdict: CLEAR` (8/8 REVIEW lines harmless; `prompt.txt` MD5 `48b53b3fb41c856e831b74a382221bb0`, `target.zip` MD5 `85b828749e8d31611ea7d652f450d35c`).
- **Isolated `determinism-judge-pre` Pass 2 (`1ff65b4b`):** `Verdict: DETERMINISTIC` / `Disposition: APPROVE` (`correctness: passed`, `decision_reproduces: yes`, `determinism: pinned` across 0/2,940 workbook Cartesian combinations and 0/3,234 adversarial blind combinations, `unpinned_forks: none`, `giveaway_check: pass`, `Blocking Fixes: none`).
- **Status:** `READY` (`2026-12-11`).

## Tried and rejected

- `ag_task7 v1` (Pacific Cascade Health Authority British Columbia CAD build from 2026-12-05 under pre-1207 schema): retired and replaced with v2 HMHQC Switzerland under the 2026-12-07 v6 independent-steps doctrine across three zero-build open health-economics lessons (`inherited_attribute_from_other_unit`, `errors_in_covariate`, `dated_cause_by_own_metric`).
