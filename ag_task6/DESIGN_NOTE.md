# DESIGN_NOTE -- ag_task6 (v2): Trondelag Regional Enterprise Board 2027 Industrial Cluster Renewal Review

## Intake

- **Assigned slot:** `ag_task6` (re-drawn from retired pre-1207 v1 Straits Industrial Park Singapore district-cooling build under the 2026-12-07 v6 independent-steps doctrine).
- **Domain / Subdomain / Objective:** `economics-econometrics` / `causal-identification-did-iv-rd-synthetic-control` / `experiment-causal`.
- **World:** **Trondelag Regional Enterprise Board (TREB)**, Trondheim, Norway (currency: **NOK**, in NOK millions per year; as-of cutoff `2026-12-31`, operating evaluation year `2027`). Personas drawn via `guard.py names --geo Norway --seed 602`: `Anita Edvardsen`, `Sverre Mathisen`, `Synnove Hauge`, `Eli Strand`, `Hans Moen`, `Karoline Amundsen`.
- **Decision:** Should the Trondelag Regional Enterprise Board place each of its six `PROPOSED_2027` regional enterprise clusters (`TROND-MAR`, `ORDA-MET`, `STEI-AGR`, `VERD-FAB`, `STJO-LOG`, `NAMS-FOR`; excluding 2 superseded `DRAFT_2026` rows) under **Full Renewal** (`>= NOK 44.00M/yr`), **Transition Support** (`NOK 28.00M/yr` to `< NOK 44.00M/yr`), or **Sunset** (`< NOK 28.00M/yr`) on Total Projected 2027 Net Causal Regional Value-Added (`Total = S1_Grant_VA + S2_Stabilization_VA + S3_Voucher_Net_VA`)?
- **Deliverable:** Linked Excel workbook (`treb_2027_cluster_renewal_model.xlsx`).

## Draw

- **Answer shape / Decision form:** Shape `11` (`scenarios-flip` / `go_hold_stop_on_figure`); `gate_g: signal_vs_noise_or_hold`; `role_family: research_desk`; `stump_strategy: decomposition_attribution`; `shell: whether | full | xlsx`.
- **Three zero-build open lessons on three distinct axes:**
  1. **Step 1 (`who` -> `assignment_odds_by_group`):** Stratified-lottery SME modernization grants with tier-varying assignment probabilities (`0.20` `MICRO_LOCAL`, `0.50` `MID_DOMESTIC`, `0.80` `LARGE_EXPORTER`) and steeply declining treatment effects by firm size, projected onto shifting 2027 cluster firm-size compositions (defeating raw treated-minus-control, Angrist variance-weighted tier-FE OLS, and un-post-stratified pooled IPW ATE).
  2. **Step 2 (`when` -> `selection_on_peak_baseline`):** Distress stabilization credits triggered on a 2-quarter baseline revenue drop (`<= -0.10`), producing severe AR(1) Ashenfelter-dip regression-to-the-mean in before-after and standard TWFE DiD while true causal lifts vary sharply with firm capital intensity (identified via cutoff RD, pre-dip dynamic ANCOVA, or AR(1) counterfactual modeling interacted with capital intensity).
  3. **Step 3 (`against` -> `cannibalisation_with_pretrend`):** Staggered export-marketing and apprenticeship vouchers exhibiting cluster-specific pre-trends alongside within-catchment competitor business-stealing proportional to each cluster's local-market sales share (separating domestic-cannibalized `NAMS-FOR` from export-oriented `TROND-MAR`).

## Results chain

| ID | Result | Area | Graded as | Pinned | Band | Hurried | Depends | Independent evidence |
|---|---|---|---|---|---|---|---|---|
| R1 | Conformed 2023-2026 SME grant panel, 2024-2026 stabilization quarterly panel, and 2023-2026 export voucher establishment sales | assembly-reconciliation | Step-by-Step | Deduplicated IDs, ISO/NO dates, `TRD-C1..C6` mapped, `PROPOSED_2027` only | Exact counts | unfinished chain: leaves raw duplicate export replays or `DRAFT_2026` rows in tables | - | `cluster_renewal_proposals_2027.xlsx` and `cluster_code_crosswalk.csv` |
| R2 | Projected 2027 SME modernization grant causal value-added (NOK M/yr) across all six clusters | causal-reasoning | Step 1 (Ask 1) | Tier-specific causal grant lifts weighted to 2027 cluster eligible firm-size mix | `VERD-FAB` 2.82-4.16M; `STEI-AGR` 24.51-26.08M | method shortcut: Angrist tier-FE OLS (`VERD-FAB` 14.1M) or pooled IPW ATE (`STEI-AGR` 14.1M) | - | `sme_modernization_grant_panel_2023_2026.csv` and `cluster_firm_register_2027.xlsx` |
| R3 | Projected 2027 distress stabilization credit causal value-added (NOK M/yr) across all six clusters | modeling | Step 2 (Ask 2) | Annualized causal lift across each cluster's 2027 eligible firms by capital intensity | `STJO-LOG` -2.08 to 3.31M; `ORDA-MET` 20.09-28.63M | method shortcut: TWFE DiD across Ashenfelter dip (`STJO-LOG` 13.7M) or pooled RD (`ORDA-MET` 13.3M) | - | `stabilization_credit_quarterly_panel_2024_2026.csv` and `stabilization_eligibility_2027.xlsx` |
| R4 | Projected 2027 net catchment export-voucher value-added (NOK M/yr) across all six clusters | missingness-measurement | Step 3 (Ask 3) | Annualized gross recipient lift net of same-catchment competitor displacement | `NAMS-FOR` 3.52-5.75M; Total 60.19-85.55M | dismissed own evidence: recipient-only trend DiD omitting local cannibalization (`NAMS-FOR` 21.2M) or flat 78% haircut (`TROND-MAR` 5.1M) | - | `export_voucher_establishment_sales_2023_2026.csv` and `catchment_market_structure_2026.csv` |
| R5 | Native-unit historical falsification diagnostics F1-F3 (composite error ratio) | validation | Step-by-Step | 2026 tier grant lifts (F1), 2026-H1 cutoff RD lifts by capital intensity (F2), 2026 competitor cannibalization quartiles (F3) | Golden 1.00x vs >=8.33x rivals | self-confirming check: evaluates pooled aggregate fit without testing tier CATE divergence, cutoff-local capital slope, or local-share competitor drop | R2, R3, R4 | 2026 grant wave, 2026-H1 cutoff panel, 2026 non-recipient competitors |
| R6 | Three-tier 2027 cluster renewal classifications (`ORDA-MET`, `STEI-AGR`, `TROND-MAR` Full Renewal; `VERD-FAB` Transition; `STJO-LOG`, `NAMS-FOR` Sunset) | synthesis | Recommendation | `Total = S1 + S2 + S3` against inclusive `NOK 44.00M` and `NOK 28.00M` thresholds | Exact 3-tier classification across 2,940 variants | unfinished chain: combines biased streams flipping `VERD-FAB` to Full Renewal and `STJO-LOG`/`NAMS-FOR` out of Sunset | R2, R3, R4, R5 | `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.1 & Sec 2 |

Carry-forward: R2 (`step1_key_m`, Step 1, 25 pts) moves only when S1 is dropped; R3 (`step2_key_m`, Step 2, 25 pts) moves only when S2 is dropped; R4 (`step3_key_m`, Step 3, 25 pts) moves only when S3 is dropped; R6 (`call_summary`, Recommendation, 15 pts) combines R2 + R3 + R4 and flips whenever any single stump (S1, S2, or S3) is dropped. No cross-step figure is double-graded.

## Effort test

| Result | Quick | Careful | Thorough | Precedent |
|---|---|---|---|---|
| R1 Conformed archives | Missed | Right | Right | R01, R06 |
| R2 Stratified grant causal VA (NOK M/yr) | Missed | Missed | Right | L13, L14, L39 |
| R3 Stabilization credit causal VA (NOK M/yr) | Missed | Missed | Right | L11, L82, L17 |
| R4 Net catchment export-voucher VA (NOK M/yr) | Missed | Missed | Right | L23, L21, L03 |
| R5 Historical falsification F1-F3 | Missed | Missed | Right | L28 |
| R6 Three-tier 2027 cluster renewal calls | Missed | Missed | Right | L11 |

Largest single hint: Naming stratified-odds CATE post-stratification, Ashenfelter-dip cutoff RD, or local-share catchment cannibalization rescues 1 of 6 results (+25 pts on its own step, leaving the other two hard steps and the tier classifications missed).
Pair estimate: 10.0 on the v6 rubric for the rigorous standard careful run (strictly <= 35; 10 points instruction following only, 0/75 across the three independent hard steps and 0/15 on the Recommendation); any single hard step lost earns 60/100; any two hard steps lost earn 35/100 (strictly under 50).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task6` against `ag_task6/generator/effort.json` (generated by `ag_task6/generator/results.py`).

## Stump core

Unobserved part: (1) Heterogeneous firm-size tier grant CATEs masked behind 20%/50%/80% stratified lottery odds and shifting 2027 cluster mixes (`assignment_odds_by_group`); (2) AR(1) Ashenfelter-dip mean-reversion inside a 2-quarter revenue-drop eligibility window paired with capital-intensity-varying stabilization lifts (`selection_on_peak_baseline`); (3) Cluster-specific pre-trends paired with within-catchment competitor business-stealing proportional to local market share (`cannibalisation_with_pretrend`).
Instruments: (1) Stratified randomized grant lottery indicators across `MICRO_LOCAL`, `MID_DOMESTIC`, and `LARGE_EXPORTER` tiers; (2) Sharp eligibility cutoff `score <= -0.10` with 5 pre-program quarterly outcomes (`2024-Q1` through `2025-Q1`) and observed firm capital intensity; (3) Staggered 2025 voucher rollout paired with same-catchment non-recipient competitors and distant out-of-catchment control establishments across 48 monthly periods.
Referee: Native-unit out-of-time falsification F1 (2026 tier-specific grant lifts, `7.26` vs `85.8-411.0 kNOK`), F2 (2026-H1 cutoff RD lifts across capital-intensity quartiles, `4.50` vs `16.2-53.3 kNOK/qtr`), and F3 (2026 same-catchment competitor drops across local-share quartiles, `0.38` vs `3.65-7.06 kNOK/mo`); composite error ratio `1.00x` golden versus `11.93x` rigorous and `28.81x` direct (`observes_target: False`).
Strongest standard route: Cleans all Layer 1 mess, then fits Angrist variance-weighted tier-FE OLS (S1), standard TWFE DiD across pre/post stabilization quarters (S2), and unit-trend recipient-only DiD omitting same-catchment competitors (S3) -> promotes `VERD-FAB` (`70.28M`), `STJO-LOG` (`48.92M`), and `NAMS-FOR` (`51.06M`) all into `FULL_RENEWAL`, earning `10/100` v6.
Said out loud: (S1) Grant lottery odds rise with firm size while grant CATE falls with firm size, so pooled tier-FE OLS weights mid-sized firms by `p(1-p)` and misprices `LARGE`-heavy `VERD-FAB` and `MICRO`-heavy `STEI-AGR`; (S2) Stabilization credit eligibility on a 2-quarter revenue dip generates massive AR(1) regression-to-the-mean in before-after and TWFE DiD, inflating low-capital `STJO-LOG` while pooled RD underprices high-capital `ORDA-MET`; (S3) Export vouchers carry differential pre-trends and steal local sales from same-catchment competitors in proportion to local market share, erasing domestic `NAMS-FOR` while sparing export-oriented `TROND-MAR`.
Worth: Dropping S1 shifts `VERD-FAB` by `+10.3M` (`3.6x` spread); dropping S2 shifts `STJO-LOG` by `+12.1M` (`4.3x` spread); dropping S3 shifts `NAMS-FOR` by `+16.0M` (`6.5x` spread); every single drop flips its cluster's tier.
Regimes: Two-sided on all three steps: under-correction flips `VERD-FAB`, `STJO-LOG`, and `NAMS-FOR` upward; over-correction (uniform low grant lift, pure-RTM dismissal, flat 78% cannibalization haircut) drops `STEI-AGR`, `ORDA-MET`, and `TROND-MAR` out of `FULL_RENEWAL`.
Sharp: `CORE PASS level 5` and `AUDIT PASS` in `ag_task6/generator/core.py` (Seed `6021`): `0/2,940` Cartesian flips across 43 blind variants, `min_margin = 5.463M`, `cart_min_margin = 1.948M`, `12/12` `ae23e84` guard PASS.
Earns: Golden `100`; any 1 hard step lost `60/60/60`; any 2 hard steps lost `35/35/35`; reflex `10`; rigorous `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Trondelag Regional Enterprise Board (TREB), Trondheim, Norway (currency `NOK`, as-of `2026-12-31`, evaluation year `2027`, personas `Anita Edvardsen`, `Sverre Mathisen`, `Synnove Hauge`, `Eli Strand`, `Hans Moen`, `Karoline Amundsen`).
Frozen: Seed `6021` DGP parameters, six `PROPOSED_2027` clusters (`ORDA-MET`, `STEI-AGR`, `TROND-MAR` Full Renewal `>= 44.0M`; `VERD-FAB` Transition `28.0-<44.0M`; `STJO-LOG`, `NAMS-FOR` Sunset `< 28.0M`), and the 43-variant blind analysis contract.
Files: 15 files under `ag_task6/target/` (`ag_task6/target.zip`): `TREB_Regional_Renewal_Policy_2027.pdf`, `TREB_Program_Data_Operations_Guide_2026.pdf`, `cluster_renewal_proposals_2027.xlsx`, `cluster_code_crosswalk.csv`, `historical_cluster_program_summary_2024_2026.xlsx`, `sme_modernization_grant_panel_2023_2026.csv`, `cluster_firm_register_2027.xlsx`, `stabilization_credit_quarterly_panel_2024_2026.csv`, `stabilization_eligibility_2027.xlsx`, `export_voucher_establishment_sales_2023_2026.csv`, `catchment_market_structure_2026.csv`, `voucher_rollout_schedule_2025_2026.csv`, plus 3 unlabelled distractors (`trondheim_office_facilities_report_2026.pdf`, `nordic_trade_fair_travel_expenses_2026.csv`, `regional_broadband_tower_uptime_2026.xlsx`).
Never filed: No 2027 realized firm value-added, 2027 stabilization outcomes, or 2027 establishment sales; zero econometric method words, formulas, rankings, or tier calls in any input file or metadata description.
Goldens: Linked Calc-verified Excel workbook `ag_task6/golden/treb_2027_cluster_renewal_model.xlsx` (7 live-formula tabs + chart) packed in `ag_task6/golden.zip`, plus `ag_task6/submission.md`.
Free: Narrative prose, visual styling, chart layout, and exact cell coordinates (verified via `figures_check.py`, `checks.py`, and `verify.py`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2027 SME modernization grant causal value-added (NOK M/yr) | hard | S1 | Per-cluster grant VA (NOK M/yr): `VERD-FAB 3.78M` (band 2.82 to 4.16), `STEI-AGR 25.04M` (band 24.51 to 26.08); full 6-cluster schedule | 25.0 |
| Independent step 2: 2027 distress stabilization credit causal value-added (NOK M/yr) | hard | S2 | Per-cluster stabilization VA (NOK M/yr): `STJO-LOG 1.60M` (band -2.08 to 3.31), `ORDA-MET 23.62M` (band 20.09 to 28.63); full 6-cluster schedule | 25.0 |
| Independent step 3: 2027 net catchment export-voucher value-added (NOK M/yr) | hard | S3 | Per-cluster net voucher VA (NOK M/yr): `NAMS-FOR 5.19M` (band 3.52 to 5.75), 6-cluster total `78.39M` (band 60.19 to 85.55); full 6-cluster schedule | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Dropping any single hard step earns 60/100; dropping any two hard steps earns 35/100 (strictly under 50).
Combine: Sums `Total_Causal_VA = S1_Grant_VA + S2_Stabilization_VA + S3_Voucher_Net_VA` and classifies each cluster against inclusive `NOK 44.00M/yr` (Full Renewal) and `NOK 28.00M/yr` (Transition Support, else Sunset) for the 15-point Final Recommendation; totals sit in Combine and deliverables and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, any two lost earn 35, and the reflex route earns 10.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three independent steps land inside every band and file the exact same 3-tier classifications (`ORDA-MET`, `STEI-AGR`, `TROND-MAR` Full Renewal; `VERD-FAB` Transition; `STJO-LOG`, `NAMS-FOR` Sunset) with >= 1.95M worst-case margin across all 2,940 Cartesian combinations: (1) Stratified Doubly Robust AIPW for Step 1 (`V_S1_aipw`), (2) Stratified Hajek IPW and Huber regression for Step 1 (`V_S1_hajek_ipw`, `V_S1_huber`), (3) Pre-dip dynamic ANCOVA with cubic score controls for Step 2 (`V_S2_ancova_p3`), (4) Untreated-panel AR(1) dynamic counterfactual for Step 2 (`V_S2_dyn_cf_ar`), (5) Quadratic unit-trend joint DiD for Step 3 (`V_S3_trend2_joint`), and (6) Paired catchment-sum pre-detrended DiD for Step 3 (`V_S3_catchment_agg`).
Wrong approaches: (1) Standard rigorous workflow using Angrist tier-FE OLS (S1), TWFE DiD across the Ashenfelter-dip eligibility window (S2), and recipient-only trend DiD omitting same-catchment competitors (S3) places all six clusters in `FULL_RENEWAL` (`VERD-FAB 70.28M`, `STJO-LOG 48.92M`, `NAMS-FOR 51.06M`), ruled out by composite out-of-time falsification F1-F3 (`11.93x` vs `1.00x` golden); (2) Over-simplified corrections applying a uniform low grant lift (S1), near-zero pure-RTM dismissal (S2), and flat 78% cannibalization haircut (S3) drop `STEI-AGR`, `ORDA-MET`, and `TROND-MAR` below `NOK 44.0M`, ruled out by F1-F3 (`12.84x`).

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, European slash dates, legacy `TRD-C1..C6` codes, drops `DRAFT_2026` rows and distractors, then uses Angrist tier-FE OLS (S1), TWFE DiD across the revenue-dip window (S2), and recipient-only trend DiD without local catchment netting (S3); places all six clusters in `FULL_RENEWAL` and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Stratified-odds tier CATE post-stratified to 2027 cluster mix | stump | Raw treated-control diff, Angrist tier-FE OLS, or pooled IPW ATE | L13, L14, L39 | VERD-FAB flips Transition -> Full Renewal (+48.8M); 60/100 v6 | STJO-LOG & NAMS-FOR still wrongly clear; 35/100 v6 | no |
| S2 Ashenfelter-dip cutoff RD / pre-dip dynamic ANCOVA interacted with capital intensity | stump | Before-after bounce, TWFE DiD on dip window, or pooled cutoff RD | L11, L82, L17 | STJO-LOG flips Sunset -> Transition (+34.6M); 60/100 v6 | VERD-FAB & NAMS-FOR still wrongly clear; 35/100 v6 | no |
| S3 Unit-trend catchment DiD netting local-share competitor cannibalization | stump | Recipient-only TWFE DiD, recipient-only trend DiD, or flat haircut | L23, L21, L03 | NAMS-FOR flips Sunset -> Transition (+36.0M); 60/100 v6 | VERD-FAB & STJO-LOG still wrongly clear; 35/100 v6 | no |
| R1 Crosswalk, Norwegian slash dates, deduplication & draft filter | reflex | Uncleaned join | R01, R06 | Same call once cleaned | - | - |

Level: 5 (three strictly independent all-hard causal identification steps on distinct axes `who`, `when`, `against`, two-sided traps on all three steps, and 12/12 `ae23e84` PASS).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| NAMS-FOR | -8.03 below 28.0M (Sunset, 19.97M) | 2.46 | 51.06 (wrong: Full Renewal) | 126.3 (wrong: Full Renewal) | S3 |
| STJO-LOG | -5.46 below 28.0M (Sunset, 22.54M) | 2.78 | 48.92 (wrong: Full Renewal) | 115.4 (wrong: Full Renewal) | S2 |
| VERD-FAB | -5.49 below 44.0M / +10.51 above 28.0M (Transition, 38.51M) | 2.84 | 70.28 (wrong: Full Renewal) | 113.8 (wrong: Full Renewal) | S1 |
| ORDA-MET | +9.47 above 44.0M (Full Renewal, 53.47M) | 3.59 | 74.06 (Full Renewal) | 114.6 (Full Renewal) | forced |
| STEI-AGR | +8.09 above 44.0M (Full Renewal, 52.09M) | 2.40 | 62.33 (Full Renewal) | 113.4 (Full Renewal) | forced |
| TROND-MAR | +7.76 above 44.0M (Full Renewal, 51.76M) | 3.51 | 65.08 (Full Renewal) | 112.5 (Full Renewal) | forced |

Direct route: Raw treated-control grant diff + before-after stabilization bounce + recipient-only TWFE voucher DiD puts all six clusters above `NOK 112M` (all six wrongly `FULL_RENEWAL`).

## Data provenance

Source: Generated deterministically in-house from `ag_task6/generator/core.py` and `pack.py` (Seed `6021`), simulating Trondelag Regional Enterprise Board SME modernization grants, distress stabilization credits, and export-voucher establishment panels across Norway.
Behaves like the real thing: Simulates 24,000 SME firm-year modernization grant lottery records across 6,000 firms and 4 years; 50,000 quarterly firm operating value-added observations across 5,000 firms and 10 quarters around a distress dip cutoff; and 17,280 monthly establishment VAT turnover observations across 360 recipient, paired same-catchment non-recipient, and distant control establishments over 48 months.
Genuine patterns: (1) Stratified SME grant lottery assignment odds (20%/50%/80% across `MICRO_LOCAL`/`MID_DOMESTIC`/`LARGE_EXPORTER`) paired with declining firm-size CATE and shifting 2027 cluster firm mixes; (2) 2-quarter revenue-dip stabilization eligibility trigger (`score <= -0.10`) generating AR(1) mean-reversion alongside capital-intensity-dependent true causal lifts; (3) Staggered 2025 export-voucher rollouts with cluster pre-trends and within-catchment competitor business-stealing proportional to local market share.
Problems by process: Pre-2025 legacy county cluster codes (`TRD-C1..TRD-C6`), mixed ISO (`YYYY-MM-DD`) and European (`DD/MM/YYYY`) dates, exact duplicate batch-export replays (~440 across the three large CSV panels), and 2 superseded `DRAFT_2026` rows in planning workbooks.
License: Synthetic (in-house CC0).
Used as is: Synthetic regional enterprise econometrics simulation; no external datasets altered.
Breadth: 12 usable operational files + 3 unlabelled administrative distractors = 15 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including three large messy CSV panels (`stabilization_credit_quarterly_panel_2024_2026.csv` > 50,000 rows, `sme_modernization_grant_panel_2023_2026.csv` > 24,000 rows, `export_voucher_establishment_sales_2023_2026.csv` > 17,280 rows).

## Template check

Chain signature: assembly-reconciliation -> causal-reasoning -> modeling -> validation -> synthesis
Question form: whether ("Should the Trondelag Regional Enterprise Board renew, scale back, or sunset its 2027 industrial programs in each regional cluster?")
Nearest build: `ag_task6 v1` (retired pre-1207 Singapore SGD district-cooling build) and `ag_task11 v2` (marketing attribution); differs completely in geography (Norway / Trondelag, NOK), organization family (`cooperative_or_member_body`), role family (`research_desk`), deliverable (`xlsx` only), decision form (`go_hold_stop_on_figure` three-tier classification), and all three zero-build open causal lessons (`assignment_odds_by_group`, `selection_on_peak_baseline`, `cannibalisation_with_pretrend`).

## Frontier check

Precedents: S1 cites L13 (selected/reweighted subset priced on wrong weights), L14 (confounded assignment odds across groups), L39 (pooled heterogeneous strata); S2 cites L11 (naive baseline comparison misclassifies units), L82 (temporary dip carried as permanent lift), L17 (average vs heterogeneous marginal response); S3 cites L23 (business-stealing displacement onto local neighbors omitted), L21 (differential pre-trend absorbed into treatment), L03 (paired non-recipient competitor record ignored).
Shallow path checks: S1 tier-FE OLS balances within-tier covariates yet fails F1 2026 tier-specific grant lifts (`85.8 vs 7.26 kNOK`); S2 TWFE DiD fits panel FE cleanly yet fails F2 2026-H1 cutoff-local capital-intensity lifts (`26.9 vs 4.50 kNOK/qtr`); S3 recipient-only trend DiD removes pre-trends cleanly yet fails F3 2026 same-catchment competitor sales drops (`6.86 vs 0.38 kNOK/mo`).
Assumption made false: (1) tier-FE OLS or pooled IPW ATE transfer unchanged across shifting 2027 cluster firm-size mixes; (2) standard TWFE DiD recovers causal effects when eligibility selects on a transitory revenue dip; (3) recipient-only DiD measures net regional value-added when local competitors lose sales in domestic catchments.
Forcing: All 2,940 blind Cartesian combinations of 14 S1 x 15 S2 x 14 S3 estimators file identical three-tier classifications (`ORDA-MET`, `STEI-AGR`, `TROND-MAR` Full Renewal; `VERD-FAB` Transition; `STJO-LOG`, `NAMS-FOR` Sunset; `0/2,940` flips, min golden margin `5.463M`, min Cartesian margin `1.948M`); composite F1-F3 rejects every rival by `8.33x` to `28.81x`.
Noun swap: Swapping Norwegian SME modernization grant lotteries, AR(1) stabilization revenue-dip triggers, and local-catchment export-voucher cannibalization into clinical medicine or meteorology destroys every econometric identification structure.
Run routes: All frontier run routes implemented in `core.py` file wrong calls and earn `10/100` v6 (`cutoff 10`, `generous 10`, `hedge 10`, `reflex 10`, `rigorous 10`); `calibrated` has none (`observes_target: False`).
Validation handles: None; zero shipped files observe 2027 cluster outcomes (`observes_target: False`).
Forward window: Every open cluster diverges sharply in 2027: `VERD-FAB`'s 90% `LARGE_EXPORTER` 2027 schedule drops grant VA to `3.78M`; `STJO-LOG`'s low-capital 2027 logistics roster drops stabilization VA to `1.60M`; `NAMS-FOR`'s 90% local-market share drops net catchment voucher VA to `5.19M`.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Three-tier renewal thresholds | Inclusive `>= NOK 44.00M/yr` Full Renewal, `>= NOK 28.00M/yr` Transition Support, `< NOK 28.00M/yr` Sunset | Inclusive `44.00M` and `28.00M` lines on Total Net Causal Regional VA | Pinned in `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.1 |
| SF2 | Total Net Causal Regional Value-Added identity | `S1 + S2 + S3` in NOK M/yr | `Total = S1_Grant_VA + S2_Stabilization_VA + S3_Voucher_Net_VA` | Pinned in `TREB_Regional_Renewal_Policy_2027.pdf` Sec 2 |
| SF3 | Superseded `DRAFT_2026` rows in renewal & eligibility schedules | Include drafts vs filter `status = PROPOSED_2027` | Filter `status = PROPOSED_2027` (6 clusters) | Pinned in `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.1 |
| SF4 | Step 1 modernization grant CATE estimator | Lin interacted OLS vs Neyman vs OLS+cov vs Hajek IPW vs AIPW vs Huber vs Ridge vs EB vs sub-windows | Saturated Lin covariate-interacted tier CATE (`V_S1_lin_ols`) post-stratified to 2027 mix | `same call`: all 14 S1 variants sit inside band and file identical tiers |
| SF5 | Step 2 stabilization credit eligibility score & annualization | 4x quarterly causal lift integrated across 2027 eligible firms (`score = (mean(Y_Q3,Q4) - mean(Y_Q1,Q2))/1000 <= -0.10`) | 4x annualized quarterly lift summed across `stabilization_eligibility_2027.xlsx` | Pinned in `TREB_Regional_Renewal_Policy_2027.pdf` Sec 2.2 |
| SF6 | Step 2 Ashenfelter-dip causal estimator | Local linear/quad RD (tri/unif/epan, bw 0.10-0.24) vs pre-dip ANCOVA (p1/p2/p3/huber/w) vs AR(1) counterfactual vs 2025/2026 | Local-linear triangular RD (`bw=0.14`) with pre-dip controls interacted with capital intensity (`V_S2_rd_tri_14`) | `same call`: all 15 S2 variants sit inside band and file identical tiers |
| SF7 | Step 3 net regional catchment value-added basis | 12x monthly recipient lift minus paired same-catchment non-recipient sales displacement per 2027 subsidized establishment | Net regional catchment value-added (`gross_recipient - local_displacement`) times 12 times `planned_2027_vouchers` | Pinned in `TREB_Regional_Renewal_Policy_2027.pdf` Sec 2.3 |
| SF8 | Step 3 pre-trend & cannibalization estimator | Joint unit linear/quadratic trend DiD (OLS/Huber, +/- intercept) vs pre-detrended DiD vs catchment-sum DiD vs 2024-26 | Joint unit linear-trend DiD against distant controls (`V_S3_trend1_joint`) | `same call`: all 14 S3 variants sit inside band and file identical tiers |
| SF9 | Layer 1 duplicates, European slash dates & legacy `TRD-C1..C6` codes | Deduplicate on primary ID, parse ISO & `DD/MM/YYYY`, map `cluster_code_crosswalk.csv` | Deduplicate, standardize dates, and map crosswalk | Pinned in `TREB_Program_Data_Operations_Guide_2026.pdf` Sec 1.1-1.2 |
| SF10 | Administrative overhead distractors | Exclude Trondheim office facilities, trade fair travel expenses, and regional broadband tower logs | Excluded from cluster value-added | Pinned in `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1/Filed: 6 `PROPOSED_2027` regional clusters, 6,000 SME grant firms (24,000 firm-years), 5,000 stabilization panel firms (50,000 firm-quarters), 360 voucher establishments (17,280 establishment-months). |
| 2. Unit of account | C4/Filed: Regional enterprise cluster evaluated in annualized NOK millions per year (`NOK M/yr`). |
| 3. Attribution window | C1: Historical archives close cleanly at `2026-12-31`; forward evaluation year is calendar year `2027`. |
| 4. As-of dating | Filed: Firm registers, eligibility schedules, and catchment market shares as of `2026-12-31`. |
| 5. Version basis | C1/Filed: Retain `status = PROPOSED_2027` in planning workbooks, dropping superseded `DRAFT_2026` rows. |
| 6. Denominator | C4/Filed: Annualized regional value-added flows in `NOK M/yr` (1x annual grant lift; 4x quarterly stabilization lift; 12x monthly net catchment voucher lift). |
| 7. Weighting | C4/Filed: Step 1 weighted by 2027 cluster firm-size tier counts; Step 2 summed over 2027 eligible firms; Step 3 scaled by 2027 planned voucher establishments and cluster local-market share. |
| 8. Window length | C1/Converged: Full historical panels vs recent sub-windows (`2024-26`/`2025-26`/`2026` S1, `2025`/`2026` S2, `2024-26` S3) all file identical tiers (`same call`). |
| 9. Boundary inclusivity | C1: Inclusive `>= 44.00M` (Full Renewal) and `>= 28.00M` (Transition); minimum golden margin is `5.46M`. |
| 10. Rounding path | Filed: Full floating-point precision through Combine; zero cluster within `5.4M` of any line. |
| 11. Tie-break | C1/Non-binding: Independent per-cluster tier classification with no cap or tie-break. |
| 12. Maturity and censoring | Filed: Complete balanced quarterly and monthly panels through `2026-12-31` with zero right-censoring ambiguity. |
| 13. Order of operations | C4/Filed: Estimate Steps 1, 2, and 3 independently on disjoint archives, then sum (`S1 + S2 + S3`). |
| 14. Row order | C1: Every estimator and aggregation is strictly permutation-invariant to CSV row order. |
| 15. Duplicate resolution | C1/Filed: Deduplicate exact batch export replays on primary key (`grant_obs_id`, `panel_obs_id`, `sales_obs_id`). |
| 16. Identity normalisation | C4/Filed: Map pre-2025 legacy county codes `TRD-C1..TRD-C6` via `cluster_code_crosswalk.csv`. |
| 17. Netting against gross | C4/Filed: Step 3 explicitly nets same-catchment competitor displacement against recipient gross sales lift. |
| 18. Dimensional units | C4/Filed: `NOK M/yr`, `kNOK/yr`, `kNOK/qtr`, `kNOK/mo`, dimensionless share `[0, 1]`. |
| 19. Code and status semantics | Filed: `PROPOSED_2027`/`DRAFT_2026`, `MICRO_LOCAL`/`MID_DOMESTIC`/`LARGE_EXPORTER`, `RECIPIENT`/`SAME_CATCHMENT_NONRECIP`/`DISTANT_CONTROL`. |
| 20. Integerisation | C1: Discrete 3-tier classification (`FULL_RENEWAL`, `TRANSITION`, `SUNSET`). |
| 21. Clause scope | C1/Filed: Uniform thresholds (`NOK 44.00M/yr`, `NOK 28.00M/yr`) apply identically to all six `PROPOSED_2027` clusters. |
| 22. Forward window contents | Filed: 2027 cluster firm-size tier counts, 2027 stabilization eligible firm capital-intensity schedules, and 2027 voucher establishment counts shipped directly in the archive. |

## Literal reader

A literal reader who cleans all 12 operational files, maps legacy `TRD-C1..TRD-C6` codes, standardizes mixed ISO and European `DD/MM/YYYY` dates, drops `DRAFT_2026` rows and 3 distractors, and applies `TREB_Regional_Renewal_Policy_2027.pdf` word for word finds every accounting basis and threshold pinned with zero ambiguity and zero method instructions. Running tier-FE OLS, TWFE DiD across the stabilization revenue dip, and recipient-only trend DiD (`rigorous`) promotes all six clusters into `FULL_RENEWAL` (composite F1-F3 error `11.93x`); only post-stratified tier CATE estimation, cutoff-RD / pre-dip dynamic stabilization modeling interacted with capital intensity, and unit-trend catchment-netted DiD pass all three out-of-time checks (`1.00x`) and classify `ORDA-MET`, `STEI-AGR`, `TROND-MAR` as `FULL_RENEWAL`, `VERD-FAB` as `TRANSITION`, and `STJO-LOG`, `NAMS-FOR` as `SUNSET` across all 2,940 Cartesian combinations.

## Prompt contract

One plain desk-spoken paragraph, 455 characters (71 words), 3 sentences, question-first (`whether`), passing `voice-check.py` with 0 FAIL and 0 WARN, zero imperatives, zero stacked questions, and zero template signals. Do not drop: Trondelag Regional Enterprise Board, full renewal (`NOK 44 million`), transition support (`NOK 28 million`), sunset, the three separate annual components in NOK millions (`modernization grant lift`, `stabilization credit lift`, `net export voucher value-added`), or the Excel workbook deliverable by type. Never add: rounding instructions, statistical method names, file names, stakeholder titles, cluster counts, stacked questions, or warnings.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Renewal & transition thresholds | Inclusive `>= NOK 44.00M/yr` Full Renewal, `>= NOK 28.00M/yr` Transition, `< NOK 28.00M/yr` Sunset | Filed in `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.1 |
| Annualization factors | `1x` annual grant VA, `4x` quarterly stabilization VA, `12x` monthly net voucher VA | Filed in `TREB_Regional_Renewal_Policy_2027.pdf` Sec 2.1-2.3 |
| 2027 cluster schedules | 6 `PROPOSED_2027` clusters (`TROND-MAR`, `ORDA-MET`, `STEI-AGR`, `VERD-FAB`, `STJO-LOG`, `NAMS-FOR`) | Filed in `cluster_renewal_proposals_2027.xlsx`, `cluster_firm_register_2027.xlsx`, `stabilization_eligibility_2027.xlsx` |
| Step 1 stratified grant CATE (`lin_ols`) | Fitted blindly on 24,000 firm-years (`VERD-FAB 3.78M`, `STEI-AGR 25.04M`) | Estimated blindly (14-variant S1 spread <= 0.77M VERD, <= 0.90M STEI) |
| Step 2 stabilization RD/ANCOVA (`rd_tri_14`) | Fitted blindly on 50,000 firm-quarters (`STJO-LOG 1.60M`, `ORDA-MET 23.62M`) | Estimated blindly (15-variant S2 spread <= 2.9M STJO, <= 3.6M ORDA) |
| Step 3 catchment trend-DiD (`trend1_joint`) | Fitted blindly on 17,280 establishment-months (`NAMS-FOR 5.19M`, Total `78.39M`) | Estimated blindly (14-variant S3 spread <= 1.3M NAMS, <= 12.1M total) |

Variant battery: 43 step-level variants across every modelled transport (14 S1 stratified CATE/IPW/AIPW/Huber/sub-window estimators, 15 S2 local-RD/ANCOVA/AR(1)-counterfactual/sub-window estimators, 14 S3 unit-trend/catchment-sum/Huber/sub-window estimators; 2,940 full Cartesian combinations) run blindly, every combination filing identical three-tier classifications (`0/2,940` flips, min golden margin `5.463M`, min Cartesian margin `1.948M`).

## Pre-ship check

- **Stage 3 build (`make.py`):** Byte-identical double rebuild PASS across 15 files (`target.zip` MD5 `554ef74c6cfc054fe93a115e52962f3b`, `prompt.txt` MD5 `c100c35d25884e2cb4d263d1520d2d98`), workbook `treb_2027_cluster_renewal_model.xlsx` (7 live-formula Calc-verified tabs + chart), `checks.py` PASS (690 assertions, 102 Calc-verified formulas, 0 errors), `verify.py` PASS.
- **Stage 4 isolated audits (Pass 2):**
  - `leak-reader`: `Verdict: CLEAR` across all 15 files and 5 REVIEW items (all `harmless`); logged in `ag_task6/leak_check_report.md`.
  - `determinism-judge-pre` (Holistic Audit v6 Determinism Mode): `Verdict: DETERMINISTIC` (`correctness: passed`, `decision_reproduces: yes`, `determinism: pinned`, `0 / 20,026` simultaneous Cartesian flips across 98 tested single-step estimators, min worst-case Cartesian margin `+2.28` NOK M); answer-block-only `FIX_NOW` band widenings closed mechanically via `V_S2_diffdisc_pre01_10/14` and `V_S3_direct_catch_*` / `V_S3_direct_cs_predet` in `analysis.py` (`57` variants, `0 / 6,300` flips, `target.zip` and `prompt.txt` MD5s unchanged); logged in `ag_task6/determinism_check_report.md`.
- **Stage 5 gates (`gates.py ag_task6 --full`):** 15/15 gates PASS (`0 FAIL`, `audit_containers.py` `0 FAIL / 0 WARN`, `tells PASS`, `figures PASS`, `effort PASS`, `surface PASS`, `rebuild PASS`). Stage set to `READY`.

## Tried and rejected

- `ag_task6 v1` (Straits Industrial Park Authority Singapore SGD district-cooling build from 2026-12-05 under pre-1207 schema): retired and replaced with v2 Trondelag Regional Enterprise Board (Norway, NOK) under the 2026-12-07 v6 independent-steps doctrine across three zero-build open causal lessons (`assignment_odds_by_group`, `selection_on_peak_baseline`, `cannibalisation_with_pretrend`).
- `ag_task6 v2 Pass 1` (`5,000`-firm S2 panel at `-0.10` cutoff): upgraded to `10,000`-firm S2 panel (`100,180` rows) at `-0.07` cutoff with `f_alpha` SD=10 and `EXTERNAL_CONTROL` so canonical unadjusted sharp local-linear RD and non-parametric binned RD hold zero flips alongside covariate-adjusted RD and ANCOVA.
