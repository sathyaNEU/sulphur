# DESIGN_NOTE -- ag_task4 (v2): Moreton Bay Metropolitan Transport and Infrastructure Commission 2027 Corridor Capital Slate

## Intake

- **Assigned slot:** `ag_task4` (re-drawn from retired pre-1207 v1 Kattegat Metropolitan Mobility Agency Gothenburg build under the 2026-12-07 v6 independent-steps doctrine).
- **Domain / Subdomain / Objective:** `urban-regional-science` / `municipal-service-demand-resource-allocation` / `opportunity-sizing-decision`.
- **World:** **Moreton Bay Metropolitan Transport and Infrastructure Commission (MBMTIC)**, Brisbane / South East Queensland, Australia (currency: **AUD**, in AUD millions; as-of cutoff `2026-12-31`, operating evaluation year `2027`). Personas drawn via `guard.py names --geo Australia --seed 402`: `Lydia Davis`, `Richard Fleming`, `Kayla Dean`, `Tim Steele`, `Todd Holloway`, `Sabrina Wilson`.
- **Decision:** Which of the six `PROPOSED_2027` metropolitan corridor upgrade packages (`REDC-PEN`, `WYNN-PRT`, `SPRI-GRW`, `IPSW-COR`, `LOGA-HUB`, `CABA-INT`; excluding 2 superseded `DRAFT_2026` rows) make the **AUD 190.0 million** 2027 capital funding slate under the inclusive **AUD 17.00 million/year** net annualized economic value threshold (`Net = S1_Net_Corridor_Relief + S2_Net_Rebate_Value - S3_Drainage_Renewal_Cost`), ranked descending by net annualized economic value?
- **Deliverables:** Linked Excel capital appraisal model (`mbmtic_2027_capital_slate_model.xlsx`) and short board slide deck (`mbmtic_2027_capital_slate_deck.pptx`).

## Draw

- **Answer shape / Decision form:** Shape `01` (`ranked-list-cap` / `ranked_slate_under_cap`); `gate_g: binding_constraint`; `role_family: policy_adviser`; `stump_strategy: causal_design`; `shell: what | the | pptx+xlsx`.
- **Three zero-build open lessons on three distinct axes:**
  1. **Step 1 (`against` -> `displacement_netting`):** SUTVA-clean difference-in-differences of arterial transit-priority pilots against distant control links paired with nonlinear Bureau of Public Roads (BPR) volume-capacity congestion spillover onto paired adjacent residential rat-run feeders.
  2. **Step 2 (`who` -> `adverse_selection_into_option`):** Einav-Finkelstein / Local-IV Marginal Treatment Effect (MTE) estimation of voluntary commercial off-peak mobility rebate opt-in across six randomized municipal rebate tiers (`AUD 0` to `AUD 1,900/employee/year`), separating unobserved baseline car dependence from a steeply declining marginal treatment effect across take-up.
  3. **Step 3 (`when` -> `left_truncated_ages`):** Left-truncated (pre-2021 tri-council CMMS migration) and CCTV interval-censored (`(A_L, A_R]`) soil-stratified wear-out survival modeling for municipal subsurface stormwater culverts across `COASTAL_SULFATE`, `ALLUVIAL_CLAY`, and `INLAND_SANDSTONE` zones.

## Results chain

| ID | Result | Area | Graded as | Pinned | Band | Hurried | Independent evidence |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2023-2026 road traffic, 2024-2026 commercial rebate pilot, and 2021-2026 culvert CCTV/cadastral archives | assembly-reconciliation | Step-by-Step | Deduplicated IDs, ISO/AU dates, `SEQ-P1..P6` mapped, `PROPOSED_2027` only | Exact counts | unfinished chain: leaves raw duplicate replays or `DRAFT_2026` rows in tables | `capital_upgrade_proposals_2027.xlsx` and `precinct_code_crosswalk.csv` |
| R2 | Net 2027 corridor and adjacent local feeder travel-time relief (AUD M/yr) across all six precincts | causal-reasoning | Step 1 (Ask 1) | Net arterial relief minus adjacent feeder BPR delay at AUD 32/hr, 500 hrs/yr, 1.24 occ | `IPSW-COR` 6.27-7.79M; Total 100.1-104.6M | method shortcut: linear feeder spillover (`IPSW-COR` +13.53M) or narrow look arterial-only (+32.24M) | `corridor_link_travel_times_2023_2026.csv`, `road_network_adjacency_2026.csv`, `signal_priority_rollout_log_2023_2026.csv` |
| R3 | Net 2027 voluntary commercial mobility rebate economic value (AUD M/yr) across all six precincts | modeling | Step 2 (Ask 2) | AUD 24/causal peak trip avoided minus rebate paid across 2027 precinct base | `LOGA-HUB` -0.83 to 0.63M; Total 30.36-45.31M | method shortcut: covariate observational OLS/matching (`LOGA-HUB` +18.61M) or constant linear 2SLS (`WYNN-PRT` +4.95M) | `commercial_mobility_rebate_pilot_2024_2026.csv`, `precinct_rebate_schedule_2027.xlsx` |
| R4 | Expected 2027 subsurface stormwater culvert renewal cost (AUD M/yr) across all six precincts | missingness-measurement | Step 3 (Ask 3) | 1-yr conditional failure prob times replacement cost over active 31 Dec 2026 stock | `CABA-INT` 22.12-26.63M; Total 30.25-40.17M | dismissed own evidence: right-censored Weibull omitting 2021 left-truncation (`CABA-INT` 14.34M) or pooled soil (10.30M) | `subsurface_culvert_register_2026.csv`, `cadastral_construction_archive_1997_2026.csv`, `culvert_cctv_inspection_log_2021_2026.csv` |
| R5 | Native-unit out-of-time historical falsification diagnostics F1-F3 (composite error ratio) | validation | Step-by-Step | Held-out 2026 high-load feeder delay (F1), 2026 tier ITT drops (F2), 2025-26 soil-age rates (F3) | Golden 1.00x vs >=9.19x rivals | self-confirming check: evaluates pooled aggregate fit without auditing the high-load feeder cliff, randomized rebate-tier ITT curve, or aging coastal cohort hazard | Held-out 2026 links, 2026 rebate waves, 2025-2026 CCTV intervals |
| R6 | Ranked 2027 funded capital slate (`REDC-PEN`, `SPRI-GRW`, `WYNN-PRT`, AUD 186.0M <= AUD 190.0M; defer `IPSW-COR`, `LOGA-HUB`, `CABA-INT`) | synthesis | Recommendation | `Net = S1 + S2 - S3`, inclusive `>= AUD 17.00M/yr`, ranked descending inside `AUD 190.0M` cap | Exact funded set across 3,136 variants | unfinished chain: combines biased streams putting `LOGA-HUB`, `IPSW-COR`, `CABA-INT` above AUD 17M | `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 1.1 & Sec 2 |

Carry-forward: R2 (`step1_relief_m`, Step 1, 25 pts) moves only when S1 is dropped; R3 (`step2_rebate_m`, Step 2, 25 pts) moves only when S2 is dropped; R4 (`step3_renewal_m`, Step 3, 25 pts) moves only when S3 is dropped; R6 (`call_funded`, Recommendation, 15 pts) combines R2 + R3 - R4 and flips whenever any single stump (S1, S2, or S3) is dropped. No cross-step figure is double-graded.

## Effort test

| Result | Quick | Careful | Thorough | Precedent |
|---|---|---|---|---|
| R1 Conformed archives | Missed | Right | Right | R01, R06 |
| R2 Net corridor relief (AUD M/yr) | Missed | Missed | Right | L23, L118, L17 |
| R3 Net commercial rebate value (AUD M/yr) | Missed | Missed | Right | L13, L82, L14 |
| R4 Subsurface drainage renewal cost (AUD M/yr) | Missed | Missed | Right | L21, L39, L03 |
| R5 Historical falsification F1-F3 | Missed | Missed | Right | L28 |
| R6 2027 funded capital slate | Missed | Missed | Right | L11 |

Largest single hint: Naming rat-run displacement, unobserved rebate selection, or CMMS left-truncation rescues 1 of 6 results (+25 pts on its own step, leaving the other two hard steps and the slate missed).
Pair estimate: 10.0 on the v6 rubric for the rigorous standard careful run (strictly <= 35; 10 points instruction following only, 0/75 across the three independent hard steps and 0/15 on the Recommendation); any single hard step lost earns 60/100; any two hard steps lost earn 35/100 (strictly under 50).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task4` against `ag_task4/generator/effort.json` (generated by `ag_task4/generator/results.py`).

## Stump core

Unobserved part: (1) Nonlinear BPR congestion escalation on adjacent residential rat-run feeders when 2027 full-precinct transit priority pushes `IPSW-COR` feeder `V/C` from 0.78 to 1.11 (`displacement_netting`); (2) Unobserved parcel car-dependence `U` and steeply declining marginal treatment effect `Delta(U)` driving voluntary employer mobility rebate opt-in on high-rebate `LOGA-HUB` versus low-rebate `WYNN-PRT` (`adverse_selection_into_option`); (3) Pre-2021 tri-council CMMS left-truncation (`S(A_entry)`) and CCTV inspection intervals `(A_L, A_R]` across soil corrosion zones on aging coastal `CABA-INT` culverts (`left_truncated_ages`).
Instruments: (1) Staggered 2023-2026 arterial transit-priority rollouts measured against distant non-adjacent control links plus dense historical feeder `V/C` support spanning `0.35` to `1.18`; (2) Six randomized municipal trial rebate tiers (`AUD 0` to `AUD 1,900/emp/yr`) across 6,000 commercial parcels; (3) Cadastral true installation dates (`1997-2025`), 1 January 2021 CMMS merger truncation date, and 2021-2026 periodic CCTV inspection intervals.
Referee: Out-of-time native-unit falsification F1 (2026 high-load adjacent feeder delay `V/C >= 0.86`, `0.071` vs `0.282-0.729 min/km`), F2 (2026 randomized rebate-tier ITT drops, `2.02` vs `10.10-29.27 trips/emp`), and F3 (2025-2026 soil-by-age failure rates, `0.47` vs `4.26-15.21 pp`); composite error ratio `1.00x` golden versus `9.19x` rigorous and `13.3x` direct (`observes_target: False`).
Strongest standard route: Cleans all Layer 1 mess, then runs two-way FE linear feeder spillover (S1), covariate-adjusted observational OLS/matching on commercial parcels (S2), and soil-stratified right-censored Weibull survival with true install dates and CCTV intervals omitting left-truncation (S3) -> places `LOGA-HUB` (`+27.07M`), `IPSW-COR` (`+23.41M`), and `CABA-INT` (`+18.44M`) above `AUD 17.0M`, misallocating the slate and earning `10/100` v6.
Said out loud: (S1) Upgrading arterials diverts ~29% of traffic onto paired adjacent local feeders governed by convex BPR congestion, erasing `IPSW-COR`'s gain while sparing wide-capacity `REDC-PEN`; (S2) Voluntary employer rebate opt-in is confounded by unobserved baseline car dependence and a declining marginal treatment effect across take-up, making high-rebate `LOGA-HUB` negative net value while low-rebate `WYNN-PRT` stays strongly positive; (S3) Pre-2021 culverts entered the 2021 merged CMMS only if surviving to 2021 across distinct soil corrosion zones, so omitting left-truncation understates aging coastal `CABA-INT` renewal cost by 40%.
Worth: Dropping S1 shifts `IPSW-COR` by `+9.24M` (`9.2x` spread); dropping S2 shifts `LOGA-HUB` by `+18.80M` (`34.9x` spread); dropping S3 shifts `CABA-INT` by `+9.88M` (`6.0x` spread); all three single drops cross `AUD 17.00M/yr` and produce three distinct wrong slates.
Regimes: Two-sided on all three steps: under-correction flips `IPSW-COR`, `LOGA-HUB`, `CABA-INT` above `AUD 17M`; over-correction (flat uniform spillover discount, constant-effect linear 2SLS, uniform coastal hazard) drops `REDC-PEN`, `WYNN-PRT`, and `SPRI-GRW` below `AUD 17M`.
Sharp: `CORE PASS level 5` and `AUDIT PASS` in `ag_task4/generator/core.py` (Seed `4021`): `0/3,136` Cartesian flips across 44 blind variants, `min_margin = 3.760M`, `cart_min_margin = 1.942M`, `12/12` `ae23e84` guard PASS.
Earns: Golden `100`; any 1 hard step lost `60/60/60`; any 2 hard steps lost `35/35/35`; reflex `10`; rigorous `10`; cutoff `22`; generous `10`; hedge `22`.

## Build brief

World: Moreton Bay Metropolitan Transport and Infrastructure Commission (MBMTIC), Brisbane / South East Queensland, Australia (currency `AUD`, as-of `2026-12-31`, evaluation year `2027`, personas `Lydia Davis`, `Richard Fleming`, `Kayla Dean`, `Tim Steele`, `Todd Holloway`, `Sabrina Wilson`).
Frozen: Seed `4021` DGP parameters, six `PROPOSED_2027` packages (`REDC-PEN`, `SPRI-GRW`, `WYNN-PRT` funded totaling `AUD 186.0M <= 190.0M`; `IPSW-COR`, `LOGA-HUB`, `CABA-INT` deferred below `AUD 17.00M/yr`), all unit valuation parameters (`AUD 32/hr`, `500` peak hrs/yr, `1.24` feeder occupancy, `AUD 24/trip`), and the 44-variant blind analysis contract.
Files: 16 files under `ag_task4/target/` (`ag_task4/target.zip`): `MBMTIC_Capital_Appraisal_Standard_2027.pdf`, `MBMTIC_Engineering_Data_Operations_Manual_2026.pdf`, `corridor_link_travel_times_2023_2026.csv`, `road_network_adjacency_2026.csv`, `signal_priority_rollout_log_2023_2026.csv`, `commercial_mobility_rebate_pilot_2024_2026.csv`, `precinct_rebate_schedule_2027.xlsx`, `subsurface_culvert_register_2026.csv`, `cadastral_construction_archive_1997_2026.csv`, `culvert_cctv_inspection_log_2021_2026.csv`, `capital_upgrade_proposals_2027.xlsx`, `precinct_code_crosswalk.csv`, `historical_corridor_appraisal_summary_2024_2026.xlsx`, plus 3 unlabelled distractors (`brisbane_depot_solar_sustainability_2026.pdf`, `seq_ferry_terminal_ticketing_2026.csv`, `council_street_lighting_maintenance_2026.xlsx`).
Never filed: No 2027 realized travel times, 2027 rebate uptake, or 2027 culvert failures; no analytical methods, BPR/MTE/left-truncation equations, rankings, or launch calls in any PDF, spreadsheet, or metadata description.
Goldens: Linked Calc-verified Excel workbook `ag_task4/golden/mbmtic_2027_capital_slate_model.xlsx` (7 live-formula tabs + chart) and short board slide deck `ag_task4/golden/mbmtic_2027_capital_slate_deck.pptx` (clean OOXML via `normalize_ooxml`), packed in `ag_task4/golden.zip`, plus `ag_task4/submission.md`.
Free: Narrative prose, visual styling, chart layout, and exact cell coordinates (verified via `figures_check.py`, `checks.py`, and `verify.py`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Net 2027 corridor and adjacent local feeder travel-time relief (AUD M/yr) | hard | S1 | Per-precinct net corridor relief (AUD M/yr): `IPSW-COR 6.76M` (band 6.27 to 7.79), 6-precinct total `102.8M` (band 100.1 to 104.6); full 6-precinct schedule | 25.0 |
| Independent step 2: Net 2027 voluntary commercial mobility rebate value (AUD M/yr) | hard | S2 | Per-precinct net rebate value (AUD M/yr): `LOGA-HUB -0.21M` (band -0.83 to 0.63), 6-precinct total `36.74M` (band 30.36 to 45.31); full 6-precinct schedule | 25.0 |
| Independent step 3: Expected 2027 subsurface stormwater culvert renewal cost (AUD M/yr) | hard | S3 | Per-precinct expected 2027 renewal cost (AUD M/yr): `CABA-INT 24.22M` (band 22.12 to 26.63), 6-precinct total `37.14M` (band 30.25 to 40.17); full 6-precinct schedule | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Dropping any single hard step earns 60/100; dropping any two hard steps earns 35/100 (strictly under 50).
Combine: Computes `Net_Annualized_Value = S1_Relief + S2_Rebate - S3_Renewal`, selects packages clearing inclusive `AUD 17.00M/yr` ranked descending inside the `AUD 190.0M` capital cap (`REDC-PEN`, `SPRI-GRW`, `WYNN-PRT`, total `AUD 186.0M <= 190.0M`) for the 15-point Final Recommendation; combined net values sit in Combine and deliverables and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, any two lost earn 35, and the reflex route earns 10.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three independent steps land inside every band and fund the exact same three corridors (`REDC-PEN`, `SPRI-GRW`, `WYNN-PRT`) with >= 1.94M worst-case clearance across all 3,136 Cartesian combinations: (1) Natural cubic spline in `V/C` for Step 1 (`V_S1_cubic_spline`), (2) Huber-robust nonlinear BPR regression for Step 1 (`V_S1_bpr_huber`), (3) Heckman bivariate-normal selection Local IV for Step 2 (`V_S2_heckman_norm`), (4) Exponential-MTE profile-likelihood Local IV and nonparametric tier-ITT interpolation for Step 2 (`V_S2_liv_exp_mte`, `V_S2_binned_itt`), (5) Soil-stratified Gamma left-truncated interval-censored survival for Step 3 (`V_S3_gamma_strat_lt_ic`), and (6) Five-knot piecewise-constant left-truncated hazard for Step 3 (`V_S3_pw5_lt_ic`).
Wrong approaches: (1) Standard rigorous workflow using linear feeder spillover (S1), covariate-adjusted OLS/matching on observed commercial parcels (S2), and soil-stratified right-censored Weibull survival without 2021 CMMS left-truncation (S3) approves all six packages above AUD 17M (`LOGA-HUB 27.07M`, `IPSW-COR 23.41M`, `CABA-INT 18.44M`) and swaps the funded slate, ruled out by composite out-of-time falsification F1-F3 (`9.19x` vs `1.00x` golden); (2) Over-simplified corrections applying a flat uniform spillover haircut (S1), constant-effect linear 2SLS (S2), and pooled-soil or uniform-coastal survival (S3) falsely drop `REDC-PEN`, `WYNN-PRT`, and `SPRI-GRW`, ruled out by F1-F3 (`9.26x` to `10.5x`).

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, Australian slash dates, legacy `SEQ-P1..P6` codes, drops `DRAFT_2026` rows and distractors, then uses linear feeder spillover (S1), covariate-adjusted observational OLS/matching (S2), and soil-stratified right-censored Weibull survival without 2021 left-truncation (S3); places `LOGA-HUB`, `IPSW-COR`, and `CABA-INT` above AUD 17M and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 SUTVA-clean DiD + convex BPR adjacent-feeder spillover | stump | Arterial-only DiD, SUTVA-violating control group, linear feeder delay, or flat spillover discount | L23, L118, L17 | IPSW-COR flips above AUD 17M (+23.41M); 60/100 v6 | LOGA-HUB & CABA-INT still wrongly clear; 35/100 v6 | no |
| S2 Randomized rebate-tier Local-IV / MTE selection model | stump | Cross-section taker diff, covariate OLS/PSM/AIPW, or constant-effect linear 2SLS | L13, L82, L14 | LOGA-HUB flips above AUD 17M (+27.07M); 60/100 v6 | IPSW-COR & CABA-INT still wrongly clear; 35/100 v6 | no |
| S3 2021 CMMS left-truncated + CCTV interval-censored soil-stratified hazard | stump | CMMS entry-date age, right-censored Weibull omitting left-truncation, pooled soil, or uniform coastal | L21, L39, L03 | CABA-INT flips above AUD 17M (+18.44M); 60/100 v6 | IPSW-COR & LOGA-HUB still wrongly clear; 35/100 v6 | no |
| R1 Crosswalk, Australian slash dates, deduplication & draft filter | reflex | Uncleaned join | R01, R06 | Same call once cleaned | - | - |

Level: 5 (three strictly independent all-hard steps on distinct axes `against`, `who`, `when`, with 7 distinct wrong calls across the lattice, two-sided traps on all three steps, and 12/12 `ae23e84` checks passing).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| CABA-INT | -6.51 below 17.0M (Defer, 10.49M) | 1.66 | 18.44 (wrong: Clear) | 25.42 (wrong: Clear) | S3 |
| IPSW-COR | -5.78 below 17.0M (Defer, 11.22M) | 1.01 | 23.41 (wrong: Clear) | 39.83 (wrong: Clear) | S1 |
| LOGA-HUB | -5.49 below 17.0M (Defer, 11.51M) | 0.54 | 27.07 (wrong: Clear) | 30.55 (wrong: Clear) | S2 |
| REDC-PEN | +8.75 above 17.0M (Fund #1, 25.75M) | 1.03 | 23.83 (Clear) | 25.42 (Clear) | forced |
| SPRI-GRW | +5.71 above 17.0M (Fund #2, 22.71M) | 1.95 | 20.67 (Clear) | 17.51 (Clear) | forced |
| WYNN-PRT | +3.76 above 17.0M (Fund #3, 20.76M) | 1.84 | 19.52 (Clear) | 22.22 (Clear) | forced |

Direct route: Arterial-only DiD + unadjusted rebate taker difference + pooled CMMS-entry-date culvert survival puts all six precincts above AUD 17M (`IPSW 39.83M`, `LOGA 30.55M`, `CABA 25.42M` take the top-3 funded slots, 0/3 overlap with golden slate).

## Data provenance

Source: Generated deterministically in-house from `ag_task4/generator/core.py` and `pack.py` (Seed `4021`), simulating Moreton Bay Metropolitan Transport and Infrastructure Commission urban corridor traffic, commercial mobility rebate trials, and stormwater culvert CCTV inspections across Brisbane / South East Queensland.
Behaves like the real thing: Simulates 208 weeks of Queensland weekday peak link travel-time and vehicle counts across 144 arterial, paired adjacent feeder, and distant control links; 36,000 commercial parcel-wave mobility rebate observations across 6,000 properties and six randomized AUD 0-1,900 rebate tiers; and ~5,500 municipal stormwater culverts with pre-2021 tri-council CMMS left-truncation and ~19,000 periodic CCTV inspections across 2021-2026.
Genuine patterns: (1) Staggered transit-priority pilots diverting ~29% of arterial vehicles onto parallel local streets governed by convex BPR congestion (`alpha ~ 0.85, gamma ~ 4.10`); (2) Unobserved parcel car-dependence driving voluntary rebate opt-in alongside steeply declining marginal treatment effects across take-up; (3) Tri-council 1 January 2021 CMMS consolidation left-truncating pre-2021 culverts alongside soil-specific wear-out corrosion (`COASTAL_SULFATE`, `ALLUVIAL_CLAY`, `INLAND_SANDSTONE`) and periodic CCTV inspection intervals.
Problems by process: Pre-2025 legacy shire precinct codes (`SEQ-P1..SEQ-P6`), mixed ISO (`YYYY-MM-DD`) and Australian (`DD/MM/YYYY`) dates, exact duplicate batch-export replays (~420 across the three large CSV logs), and 2 superseded `DRAFT_2026` rows in planning workbooks.
License: Synthetic (in-house CC0).
Used as is: Synthetic urban transport and municipal infrastructure simulation; no external datasets altered.
Breadth: 13 usable operational files + 3 unlabelled municipal-operations distractors = 16 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including three large messy CSVs (`commercial_mobility_rebate_pilot_2024_2026.csv` > 36,000 rows, `corridor_link_travel_times_2023_2026.csv` > 29,952 rows, and `culvert_cctv_inspection_log_2021_2026.csv` > 18,000 rows).

## Template check

Chain signature: assembly-reconciliation -> causal-reasoning -> missingness-measurement -> modeling -> validation -> synthesis
Question form: what ("What 2027 corridor upgrade packages make the Moreton Bay Metropolitan Transport and Infrastructure Commission's AUD 190 million capital slate under the AUD 17 million net annualized economic value hurdle?")
Nearest build: `ag_task4 v1` (this slot, pre-1207 Gothenburg SEK bus-battery/substation/smart-card build retired without platform runs); differs completely in geography (Australia, Brisbane / SEQ, AUD), answer shape (`ranked-list-cap`), role family (`policy_adviser`), deliverable set (`pptx+xlsx`), decision form (`ranked_slate_under_cap`), and all three zero-build open lessons (`displacement_netting`, `adverse_selection_into_option`, `left_truncated_ages`).

## Frontier check

Precedents: S1 cites L23 (spatial displacement onto adjacent units omitted), L118 (linear elasticity held flat past capacity cliff), L17 (marginal vs average congestion cost); S2 cites L13 (selected voluntary subset priced on population/naive diffs), L82 (self-selected taker level carried across take-up curve), L14 (unobserved selection confounded with treatment); S3 cites L21 (fitted without left-truncation conditioning), L39 (pooled across heterogeneous soil classes), L03 (second archive holding true install dates ignored).
Shallow path checks: S1 linear feeder spillover fits moderate-V/C history plausibly yet fails F1 high-load 2026 adjacent feeders (`0.282 vs 0.071 min/km`); S2 covariate OLS/PSM balances observed covariates and fits random splits cleanly yet fails F2 2026 randomized rebate-tier ITT drops (`25.77 vs 2.02 trips/emp`); S3 stratified right-censored Weibull fits observed post-2021 intervals cleanly yet fails F3 2025-2026 soil-by-age failure rates (`4.26 vs 0.47 pp`).
Assumption made false: (1) arterial travel-time savings or linear rat-run spillover extrapolate to saturated local feeder networks; (2) covariate-adjusted observational regressions or constant-effect 2SLS capture voluntary rebate selection and declining MTE; (3) right-censored survival models without pre-2021 left-truncation conditioning price aging coastal infrastructure.
Forcing: All 3,136 blind Cartesian cross-specification combinations clear `REDC-PEN`, `SPRI-GRW`, and `WYNN-PRT` above AUD 17M (total capex AUD 186M <= 190M) and hold `IPSW-COR`, `LOGA-HUB`, and `CABA-INT` below AUD 17M (`0/3,136` flips, min golden margin `3.760M`, min Cartesian margin `1.942M`); composite F1-F3 rejects every rival by `9.19x` to `13.3x`.
Noun swap: Swapping Brisbane arterial corridors, paired residential rat-run feeders, BPR volume-capacity congestion, employer off-peak mobility rebates, and coastal-sulfate stormwater culverts into finance or pharmacology breaks every transport and civil engineering model.
Run routes: All frontier run routes implemented in `core.py` file wrong calls and earn 10-22/100 v6 (`cutoff 22`, `generous 10`, `hedge 22`, `reflex 10`, `rigorous 10`); `calibrated` has none (zero 2027 outcomes observed).
Validation handles: None; zero shipped files observe 2027 corridor travel times, 2027 rebate uptake, or 2027 culvert failures (`observes_target: False`).
Forward window: Every open precinct diverges sharply in 2027: `IPSW-COR` feeder V/C crosses 1.08 slashing net traffic relief to `+6.76M`; `LOGA-HUB` AUD 1,760 rebate reaches 87% take-up pushing net rebate value to `-0.21M`; `CABA-INT` aging coastal culverts drive `24.22M` expected 2027 renewal spend.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Viability threshold & capital envelope | Inclusive `>= AUD 17.00M/yr` ranked descending inside `AUD 190.0M` cap vs BCR/Net-per-Capex ranking | Inclusive `>= AUD 17.00M/yr` ranked descending by Net Value inside `AUD 190.0M` cap (`REDC`, `SPRI`, `WYNN` = `186M`) | Pinned in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 1.1; both Net Value and Net/Capex and knapsack yield identical top-3 set |
| SF2 | Net annualized economic value accounting identity | `S1 + S2 - S3` in AUD M/yr | `Net = S1_Net_Corridor_Relief + S2_Net_Rebate_Value - S3_Drainage_Renewal_Cost` | Pinned in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 2 |
| SF3 | Superseded `DRAFT_2026` rows in proposal & rebate workbooks | Include `DRAFT_2026` vs filter `status = PROPOSED_2027` | Filter `status = PROPOSED_2027` (6 precincts) | Pinned in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 1.1 |
| SF4 | Step 1 arterial + adjacent feeder spillover accounting basis | Person-hours saved on arterials minus extra peak person-hours incurred by all post-diversion vehicle occupants on paired adjacent local feeders at `AUD 32/hr` across `500` annual peak hours | Both arterial commuters (`comm_k_2027`) and all post-diversion adjacent feeder occupants (`v_post * 1.24`) valued at `AUD 32/hr * 500 hrs/yr` | Pinned in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 2.1 |
| SF5 | Step 1 nonlinear feeder congestion estimator | BPR NLS (`bpr_nls`, `bpr_huber`, `bpr_g4`, `bpr_g38`) vs polynomials (`poly3/4/5`) vs splines (`spline4/5/cubic`) vs exponential vs 2024-26/2025-26 | Two-way FE BPR nonlinear least squares (`V_S1_bpr_nls`) | `same call`: all 14 S1 variants sit inside band and file identical slate |
| SF6 | Step 2 commercial rebate net economic value accounting basis | `AUD 24.00` social value per causal peak car trip avoided minus municipal rebate paid to opting-in employees across 2027 precinct employment base | `sum_i emp_i * (24 * K(p_i) - p_i * R_k)` in AUD M/yr | Pinned in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 2.2 |
| SF7 | Step 2 selection / MTE estimator family | Local IV (`poly2/3`, `spline3/4`, `exp_mte`, probit/logit/quadp/weighted) vs Heckman bivariate normal vs nonparametric 6-tier ITT interpolation vs 2025-26/2026 | Probit Local-IV quadratic MTE (`V_S2_liv_poly2_probit`) | `same call`: all 16 S2 variants sit inside band and file identical slate |
| SF8 | Step 3 2027 drainage renewal cost basis | Expected 2027 conditional failure probability `P(T <= A+1 | T > A)` times `replacement_cost_aud` summed over active intact assets at `2026-12-31` using true cadastral install ages | Conditional 1-year survival drop over active surviving inventory at `2026-12-31` | Pinned in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 2.3 |
| SF9 | Step 3 left-truncated survival family | Weibull AFT/Strat/Weighted/Midpoint vs Gamma Strat/Weighted/2022-26 vs Piecewise-Constant Hazard (4/5/6 knots) | Soil-stratified common-shape Weibull AFT LT+IC (`V_S3_weib_aft_lt_ic`) | `same call`: all 14 S3 variants sit inside band and file identical slate |
| SF10 | Layer 1 duplicates, Australian slash dates & legacy `SEQ-P1..P6` codes | Deduplicate on primary ID, parse ISO & `DD/MM/YYYY`, map `precinct_code_crosswalk.csv` | Deduplicate, standardize dates, and map crosswalk | Pinned in `MBMTIC_Engineering_Data_Operations_Manual_2026.pdf` Sec 1.1-1.2 |
| SF11 | Municipal overhead distractors | Exclude depot solar sustainability, ferry terminal ticketing, and street-lighting maintenance | Excluded from corridor appraisal | Pinned in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 1.2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1/Filed: 6 `PROPOSED_2027` metropolitan upgrade packages, 144 road links (29,952 link-weeks), 6,000 commercial parcels (36,000 parcel-waves), ~5,500 municipal stormwater culverts (`MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 1.1). |
| 2. Unit of account | C4/Filed: Metropolitan corridor upgrade package appraised in AUD millions per year (`AUD M/yr`) against an `AUD 190.0M` capital envelope. |
| 3. Attribution window | C1: Historical archives close cleanly at `2026-12-31`; forward evaluation period is calendar year `2027` (`2027-01-01` to `2027-12-31`). |
| 4. As-of dating | Filed: Network volumes, commercial parcel schedules, and active culvert status as of `2026-12-31` (`MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 1.1). |
| 5. Version basis | C1/Filed: Retain `status = PROPOSED_2027` in `capital_upgrade_proposals_2027.xlsx` and `precinct_rebate_schedule_2027.xlsx`, dropping 2 superseded `DRAFT_2026` rows. |
| 6. Denominator | C4/Filed: Annualized economic flows in `AUD M/yr` (`500` annual weekday peak hours at `AUD 32.00/person-hr`; `AUD 24.00/peak car trip`; 1-year conditional 2027 asset failure expected cost). |
| 7. Weighting | C4/Filed: Step 1 link commuter/vehicle-weighted; Step 2 employee-weighted across 2027 precinct parcel base; Step 3 replacement-cost-weighted across surviving active culverts. |
| 8. Window length | C1/Converged: Full historical windows vs recent sub-windows (`2024-2026`/`2025-2026` S1, `2025-2026`/`2026` S2, `2022-2026` S3) all file identical slate (`same call`). |
| 9. Boundary inclusivity | C1: Inclusive `>= AUD 17.00M/yr` floor and inclusive `<= AUD 190.0M` cap; lowest funded (`WYNN-PRT +20.76M`) clears by `+3.76M` and highest deferred (`LOGA-HUB +11.51M`) sits `-5.49M` below. |
| 10. Rounding path | Filed: Compute full floating-point precision through `Combine`, round displayed figures only in tables; zero package within `3.7M` of threshold. |
| 11. Tie-break | C1/Non-binding: Ranked descending by Net Value; all 3 funded packages total `186.0M <= 190.0M` while all 3 deferred sit `>= 5.49M` below floor. |
| 12. Maturity and censoring | Filed/C2: S3 pre-2021 culverts are left-truncated at `2021-01-01` CMMS merger and failures are interval-censored between consecutive CCTV inspections `(A_L, A_R]`. |
| 13. Order of operations | C4/Filed: Estimate Step 1, Step 2, and Step 3 independently on disjoint archives, then combine (`Net = S1 + S2 - S3`). |
| 14. Row order | C1: Every estimator and aggregation is strictly permutation-invariant to CSV row order. |
| 15. Duplicate resolution | C1/Filed: Deduplicate exact export replays on primary key (`obs_id`, `record_id`, `inspection_id`). |
| 16. Identity normalisation | C4/Filed: Map pre-2025 legacy shire codes `SEQ-P1..SEQ-P6` via `precinct_code_crosswalk.csv`; join links via `road_network_adjacency_2026.csv` and culverts to true install dates via `cadastral_construction_archive_1997_2026.csv`. |
| 17. Netting against gross | C4/Filed: Step 1 nets adjacent feeder delay against arterial relief; Step 2 nets rebate payouts against social value of causal trips reduced; Combine subtracts Step 3 renewal cost. |
| 18. Dimensional units | C4/Filed: `AUD M/yr`, `minutes/km`, `vehicles/hr`, `trips/employee/yr`, `years`. |
| 19. Code and status semantics | Filed: `PROPOSED_2027` vs `DRAFT_2026`, `ARTERIAL`/`ADJACENT_FEEDER`/`DISTANT_ART`/`DISTANT_FEED`, `INTACT`/`FAILED_COLLAPSE_RISK` defined literally in the Manual. |
| 20. Integerisation | C1: Discrete binary package selection under `AUD 190.0M` cap (total `186.0M`). |
| 21. Clause scope | C1/Filed: Uniform policy parameters (`AUD 32/hr`, `500 hrs/yr`, `1.24` feeder occupancy, `AUD 24/trip`, `AUD 17.00M/yr` floor, `AUD 190.0M` cap) apply identically to all six `PROPOSED_2027` packages. |
| 22. Forward window contents | Filed: 2027 forecast link volumes, 2027 commercial employment & rebate schedules, and surviving 31 Dec 2026 culvert inventory shipped directly in the archive. |

## Literal reader

A literal reader who cleans all 13 operational files, maps legacy `SEQ-P1..SEQ-P6` codes, standardizes mixed ISO and Australian `DD/MM/YYYY` dates, drops the 2 `DRAFT_2026` rows and 3 distractors, and executes `MBMTIC_Capital_Appraisal_Standard_2027.pdf` word for word finds every accounting identity, unit, cap, and inclusive AUD 17.00M/yr floor pinned with zero ambiguity and zero method instructions. Carrying direct summaries or fitting linear spillover, covariate OLS/matching, and right-censored Weibull without left-truncation (`rigorous`) puts `LOGA-HUB`, `IPSW-COR`, and `CABA-INT` above AUD 17M (composite F1-F3 error `9.19x` to `13.3x`); only SUTVA-clean convex BPR displacement modeling, randomized-tier Local-IV MTE valuation, and left-truncated CCTV interval-censored soil-stratified survival pass all three out-of-time checks (`1.00x`) and fund `REDC-PEN`, `SPRI-GRW`, and `WYNN-PRT` across all 3,136 Cartesian cross-specification combinations.

## Prompt contract

One plain desk-spoken paragraph, 503 characters (78 words), 3 sentences, question-first (`what`), passing `voice-check.py` with 0 FAIL and 0 WARN, zero imperatives, zero stacked questions, and zero template signals. Do not drop: Moreton Bay Metropolitan Transport and Infrastructure Commission, the AUD 190 million capital slate and AUD 17 million net annualized economic value hurdle, the three separate annual components in AUD millions (`projected 2027 net corridor travel-time relief`, `voluntary commercial mobility rebate value`, `subsurface drainage renewal cost`), or the linked Excel model and short board slide deck by type. Never add: rounding instructions, statistical method names, file names, stakeholder titles, package counts, stacked questions, or warnings.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Capital envelope & viability hurdle | AUD 190.0M total capital cap; inclusive `>= AUD 17.00M/yr` net annualized economic value floor | Filed in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 1.1 |
| Unit economic valuation parameters | `AUD 32.00/person-hr` VOT, `500` annual weekday peak hours, `1.24` local feeder occupancy, `AUD 24.00` social value per peak car trip avoided | Filed in `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Sec 2.1-2.2 |
| 2027 package capex & schedules | 6 `PROPOSED_2027` packages (`REDC 62M`, `WYNN 64M`, `SPRI 60M`, `IPSW 61M`, `LOGA 63M`, `CABA 59M`) | Filed in `capital_upgrade_proposals_2027.xlsx` and `precinct_rebate_schedule_2027.xlsx` |
| Step 1 arterial relief & BPR spillover (`bpr_nls`) | Fitted blindly on 29,952 link-weeks (`IPSW 6.76M`, `REDC 21.01M`, 6-precinct total `102.8M`) | Estimated blindly (14-variant S1 spread <= 0.88M IPSW, <= 2.4M total) |
| Step 2 voluntary rebate MTE (`liv_poly2_probit`) | Fitted blindly on 36,000 parcel-waves (`LOGA -0.21M`, `WYNN 9.87M`, 6-precinct total `36.74M`) | Estimated blindly (16-variant S2 spread <= 0.87M LOGA, <= 3.1M WYNN) |
| Step 3 left-truncated culvert hazard (`weib_aft_lt_ic`) | Fitted blindly on ~5,500 culverts + CCTV inspections (`CABA 24.22M`, `SPRI 2.95M`, 6-precinct total `37.14M`) | Estimated blindly (14-variant S3 spread <= 1.6M CABA, <= 3.9M total) |

Variant battery: 44 step-level variants across every modelled transport (14 S1 BPR/polynomial/spline/exponential/sub-window estimators, 16 S2 Local-IV/Heckman/exponential-MTE/tier-ITT/sub-window estimators, 14 S3 Weibull/Gamma/Piecewise left-truncated interval-censored/midpoint/weighted/sub-window estimators; 3,136 full Cartesian combinations) run blindly, every combination filing the exact same funded slate (`REDC-PEN`, `SPRI-GRW`, `WYNN-PRT`; `0/3,136` flips, min golden margin `3.760M`, min Cartesian margin `1.942M`).

## Pre-ship check

- **Status:** `READY` (`2026-12-11`).
- **MD5s:** `prompt.txt` `29f2498bdc449a8f657963cedb5b289e`, `target.zip` `8dd044f59d7658f45830762557d3ee46`, `submission.md` `df1610d119c235042b9c51c06f7df0de`.
- **Stage 3 mechanical gates:** `make.py` PASS (735 assertions, 124 LibreOffice Calc-verified formulas, 0 errors, 6-slide PPTX deck verified, independent zero-shared-code `verify.py` PASS, byte-identical double rebuild across all 16 files); `gates.py ag_task4 --full` PASS (`0 FAIL`, `audit_containers.py` 0 FAIL / 0 WARN, `figures_check.py` 307/307 0 absent, `voice-check.py` 29/29 0 FAIL / 0 WARN, `effort.py` PASS level 5).
- **Stage 4 isolated audits:**
  - `leak-reader` (`7612850b0c209343dd2d69ced6ae4029`): `Verdict: CLEAR` (`FIX_NOW`: none; all 6 mechanical REVIEW items ruled `harmless`).
  - `determinism-judge-pre` (`557916ef1fd5ac5afd50d66565588151`): `Verdict: DETERMINISTIC` (all 27 deciding figures reproduced exactly from `inputs/`, `0/3,072` simultaneous cross-step Cartesian flips across all independent rivals, 0 unpinned call-flipping forks; 5 answer-block-only FIX_NOW band widenings and prose clarifiers applied in `results.py` and `writeup.py` with `prompt.txt` and `target.zip` byte-identical).

## Tried and rejected

- `ag_task4 v1` (Kattegat Metropolitan Mobility Agency Gothenburg SEK build from 2026-12-05 under pre-1207 schema; never run on platform): retired and replaced with v2 Moreton Bay Metropolitan Transport and Infrastructure Commission (Brisbane / South East Queensland, AUD) under the 2026-12-07 v6 independent-steps doctrine across three zero-build open lessons (`displacement_netting`, `adverse_selection_into_option`, `left_truncated_ages`).
