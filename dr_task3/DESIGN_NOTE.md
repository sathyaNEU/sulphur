# dr_task3: Reserve Exhaustion Horizon Forecast for Hanbit Quartz and Silicon-Carbide Materials Corp. (Arch 6 / v6)

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`, subdomain `bayesian-modeling-posterior-inference` under General Statistics & Data Science).
Answer shape: A timeline (`timeline`; first semi-annual review window breaching the 1,190-crucible reserve continuity floor across `2028-H1`, `2028-H2`, `2029-H1`, `2029-H2`, or `After 2029`).
Weight: Allocation (`allocation`; closing exact 2022-2027 physical conservation plus cyclic multilateral swap clearing, integrating bimodal empirical and Bayesian-bootstrap order-statistic renewal survival curves, and solving joint multi-commodity cleanroom qualification network flow with binding ISO-4 shuttles under the 1,190-crucible reserve continuity floor).
Data-native sentence: Hanbit Quartz and Silicon-Carbide Materials Corp. must place its capital melter expansion order ahead of the first six-month review window (`2028-H1` through `2029-H2`) in which projected unencumbered 300mm-class UHP quartz crucible reserves fall to or below its 1,190-crucible operational continuity floor.
People: Seojun Kwon (Fab Supply & Materials Director), Jiyeon Hwang (Cleanroom Inventory Control Lead), Minho Bae (Crystal-Pulling Process Reliability Lead), Soyeon Ahn (Melter Logistics & Depot Operations Lead).

## Stump core

```text
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| 2028-H1 | 1190 | 1338 | 13.1 | 1750 | 2542 | 1576 | forced |
| 2028-H2 | 1190 | 1128 | 26.6 | 1763 | 3077 | 1584 | S1 |
| 2029-H1 | 1190 | 875.3 | 42.9 | 1746 | 3635 | 1563 | S2 |
| 2029-H2 | 1190 | 871.1 | 52.3 | 1900 | 4221 | 1713 | S3 |

| Run route | Call | 2028-H1 | 2028-H2 | 2029-H1 | 2029-H2 |
|---|---|---|---|---|---|
| calibrated | wrong | 1810 | 1915 | 2007 | 2212 |
| cutoff | wrong | 1354 | 1698 | 2047 | 2459 |
| generous | wrong | 192.5 | -377.3 | -1014 | -1380 |
| hedge | wrong | 2542 | 3077 | 3635 | 4221 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_opening_reserve_s0 | R1 | 1576 | 1529 to 1623 | moves | - | - | lost |
| S1_pool_realized_inflow | R1 | 770.1 | 747 to 793.2 | moves | - | - | lost |
| S2_demand_2028h2 | R2 | 743.7 | 721.3 to 766 | - | moves | - | lost |
| S2_demand_2029h1 | R2 | 810 | 785.7 to 834.3 | - | moves | - | lost |
| S3_supply_2028h2 | R3 | 533.6 | 517.6 to 549.6 | - | - | moves | lost |
| S3_supply_2029h1 | R3 | 557.3 | 540.6 to 574 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| R1 | S1 | 25.0 |
| R2 | S2 | 25.0 |
| R3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | wrong | 60 |
| R2 lost alone | wrong | 60 |
| R3 lost alone | wrong | 60 |
| R1 and R2 lost | wrong | 35 |
| R1 and R3 lost | wrong | 35 |
| R2 and R3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  dr_task3
```

Unobserved part: Projected semi-annual unencumbered 300mm-class strategic reserve Reserve(h) = S_0 + sum_{tau <= h} R_eff(tau) - sum_{tau <= h} D(tau) across 2028-H1 through 2029-H2 depends on three unobserved quantities: (1) true net recoverable crucible deliveries to HQSM after multi-hop cyclic contagion from non-adjacent Daegu Kiln's Q4 2027 outage clears through HQSM's solvent-looking direct counterparties; (2) forward crucible consumption under scheduled 2028-2029 k=3 and k=4 continuous-recharge multi-chamber furnace migrations where all k loaded crucibles scrap upon the first chamber abort; and (3) true maximum deliverable qualified replenishment across shared grade-weighted depot cleanroom etch bays and binding ISO-4/ISO-5 cleanroom shuttles.
Instruments: Step 1 uses physical_movement_ledger.csv (exact 6-year 2022-2027 physical conservation 1,014 + 2,909 - 2,829 = 1,094 floor crucibles), fab_bailment_balances.csv (117 customer-owned bailment units, leaving 977 own floor), depot_erp_snapshots.csv (raw unadjusted book snapshot 2,106), pool_swap_obligations.csv (organic non-round bilateral obligations across HQSM + 6 Korean partner hubs W1..W6 with realistic 3.07x-3.15x buffer leverage), and pool_warehouse_audits.csv (physical stocks showing W3 Daegu Kiln outage). Step 2 uses puller_consumption_log.csv (every completed 2022-2027 k=1 and k=2 pull run across HQSM's 17 lines, totaling the exact 2,829 crucibles reconciled in Step 1; raw flat rate predicts 202.8 in 2028-H2) and fab_process_roadmap.xlsx. Step 3 uses melter_supply_allocations.xlsx (raw contracted total 708 to 794 units/half-year), depot_etch_certifications.csv (depot-line-matched grade eligibility, shared slot limits 800 to 936, slot weights 1.85/1.35/1.05/0.85), and inter_depot_shuttle_permits.tsv (binding ISO-4 EUV and ISO-5 NAND/Logic shuttles lifting supply by +29.1 to +31.6 units/half-year).
Referee: Closed-history (2022-2027) k=2 twin-chamber 40-hour survival probability S_{M_2}(40h) predicted strictly from k=1 single-chamber lifetimes ([S_1(40h)]^2) versus actual observed k=2 runs inside puller_consumption_log.csv (observes_target=False): observed = 0.4383; golden nonparametric ECDF = 0.4418 (error 0.0035), whereas memoryless Exponential k^2 gives 0.5544 (error 0.1161, 33.2x worse), linear k-scaling gives 0.6641 (error 0.2258, 64.5x worse), and single-Weibull gives 0.7619 (error 0.3236, 92.5x worse).
Strongest standard route: Combines single-pass acyclic W3 swap cascade without cyclic Eisenberg-Noe clearing (Step 1: S_0 = 1,647.3, inflow 841.3), textbook single-Weibull order-statistic renewal fit smoothing over the bimodal early bubble-spall cliff (Step 2: D(2028-H2) = 625.4, D(2029-H1) = 679.2), and joint multi-commodity LP ignoring grade etch-bay slot weights (Step 3: R_eff(2028-H2) = 634.0, R_eff(2029-H1) = 658.0); files Reserve = (1575.8, 1584.4, 1563.2, 1713.4) -> After 2029 (10/100), refuted directly by pool clearing balance conservation, k=2 40h survival falsification, and etch-bay slot feasibility checks.
Said out loud: S1: Reconcile exact 2022-2027 physical floor conservation stripping customer bailment and solve the pro-rata multilateral clearing fixed point around the cyclic pool swap network (4 dependent steps left: exact depot receipt-minus-consumption reconciliation, co-mingled fab bailment deduction, full pool graph assembly across W1..W6, and cyclic Eisenberg-Noe fixed-point convergence). S2: Integrate the full empirical bimodal crucible survival curve to the k-th power for coupled k-chamber continuous-recharge series-abort renewal demand rather than using single-Weibull or linear extrapolation (4 dependent steps left: grade-level completed k=1 survival estimation, k=2 empirical survival verification, order-statistic integral E[min(T_1..T_k)] = integral S_g(t)^k dt for k=1..4, and line-by-line scheduled pull-hour aggregation). S3: Optimize joint multi-commodity replenishment across all four 300mm finish tiers simultaneously subject to shared grade-weighted depot cleanroom etch-bay slots and binding ISO-4/ISO-5 shuttle limits (4 dependent steps left: certified melter-depot-grade routing incidence, shared grade-weighted etch-bay capacity matrix, binding ISO-4/ISO-5 shuttle flow conservation, and joint multi-commodity LP solution).
Worth: S1 worth 241.9 on 2028-H2 = 9.1x family spread 26.6 (S_0 band 1528.8 to 1623.4); S2 worth 315.5 on 2029-H1 = 7.4x family spread 42.9 (2028-H2 demand band 721.3 to 766.0); S3 worth 417.4 on 2029-H2 = 8.0x family spread 52.3 (2028-H2 supply band 517.6 to 549.6).
Regimes: Step 1 exact physical conservation is verified on HQSM's 5 depots across 72 months and multilateral pro-rata clearing solves uniquely across all 7 pool entities (non-W3 leverage 3.07x-3.15x); Step 2 survival integration is verified on observed k=2 twin-chamber runs and projects onto 2028-2029 k=3,4 migrations; Step 3 multi-commodity network optimization is verified by exact primal-dual optimality, depot-line-aligned zero-phantom caps, balanced grade delivery mix, and binding ISO-4/ISO-5 shuttle lift (+29.1 to +31.6 units/half-year).
Sharp: (1) S1 has zero MLE/regression and still fails under direct-counterparty solvency checks or single-pass acyclic cascade (0/26 accidental golden calls); (2) S2 (the SOLE statistical model) still fails under linear k-scaling, 2-point extrapolation, or single-Weibull order statistics; (3) S3 has zero MLE/regression and still fails under headline sums, decoupled per-grade max-flows, unweighted bay LPs, or no-shuttle nearest-hub greedy allocation; (4) all three single drops produce 3 distinct wrong calls ((1,1,0,0), (1,1,1,1), (1,1,0,1)), while all three over-corrections flip to (0,0,0,0) = 2028-H1; (5) 20 crossed variants (including 8 distinct non-planted Step 2 families) hold 2028-H2 cleanly and 5/5 truth seeds hold 2028-H2.
Earns: Golden 100; R1 lost alone 60, R2 lost alone 60, R3 lost alone 60; any two hard steps lost (R1+R2, R1+R3, R2+R3) 35 each (<= 45 bar, < 40 house target); any single stump fixed alone on reflex 35 (+25 <= 33.3 max single-hint lift); reflex route 10; rigorous standard route 10; calibrated 10, cutoff 10, generous 10, hedge 10.

## Build brief

World: Hanbit Quartz and Silicon-Carbide Materials Corp. (HQSM; Suwon HQ, South Korea; KRW; data cut-off 2027-12-31) operates 5 asymmetric regional fab-supply depots (D1_Hwaseong, D2_Icheon, D3_Pyeongtaek, D4_Cheongju, D5_Gumi) serving 17 semiconductor crystal-pulling lines across 4 physically fungible 32-inch (300mm-bore) UHP quartz crucible finish tiers (300mm-EUV, 300mm-NAND, 300mm-Logic, 300mm-Power). ONE genuinely coupled, physically conserving simulator (`generate_operational_universe(seed=202993)`) generates the entire 72-month operational database (2022-01 to 2027-12) asserting exact 0-error integer conservation `1,014 + 2,909 - 2,829 = 1,094` (seed-varying organic ending floor, `977` own + `117` bailment) across the exact same depots, lines, and grades, with organic continuous operations and realistic 5-6% optional comment gaps.
Frozen: Seed 202993; reserve continuity floor 1,190.0 crucibles; golden breach period 2028-H2 with Reserve = (1338.0, 1128.0, 875.3, 871.1); graded figures S1_opening_reserve_s0 = 1576.1 [1528.8, 1623.4], S1_pool_realized_inflow = 770.1 [747.0, 793.2], S2_demand_2028h2 = 743.7 [721.3, 766.0], S2_demand_2029h1 = 810.0 [785.7, 834.3], S3_supply_2028h2 = 533.6 [517.6, 549.6], S3_supply_2029h1 = 557.3 [540.6, 574.0]; Step 1 conservation 1,014 + 2,909 - 2,829 = 1,094 floor, 117 bailment, 977 own floor, 7-entity organic non-round swap matrix L (non-W3 hub leverage 3.07x-3.15x) and audited partner stocks pool_e; Step 2 17-line roadmap and bimodal grade_life_params; Step 3 4-melter allocations (708-794), 5-depot etch slots (800-936), slot weights [1.85, 1.35, 1.05, 0.85], 8 binding shuttle corridors (+29.1 to +31.6 lift, 36.0-39.2 ISO-4 EUV flow), and depot-line-aligned intake caps (zero phantom grades).
Files: Ship 13 operational records across 5 categories under target/ (`operational_records_only`, no regulatory policy PDF): (1) hqsm_depot_operations_spec.docx (internal operations handbook pinning the 1,190.0-crucible reserve continuity floor, 2028-H1 through 2029-H2 evaluation windows, 300mm-class UHP quartz blank fungibility across finish tiers, Reserve(h) = S_0 + cum_Supply - cum_Demand accounting balance, pro-rata pool clearing settlement terms, coupled k-chamber hot-zone full-charge scrap physics, and cleanroom qualification/ISO-4 shuttle operating rules; zero methodology names); (2) physical_movement_ledger.csv (serialized 2022-01..2027-12 melter receipts, zero-sum inter-depot shuttles, and puller consumptions across all 5 depots closing 1,014 + 2,909 - 2,829 = 1,094 exactly, with 6% blank optional carrier notes); (3) depot_erp_snapshots.csv (2027-12-31 ERP book snapshot totaling 2,106 units across 5 depots); (4) fab_bailment_balances.csv (117 customer-owned bailment crucibles stored physically in Hwaseong, Icheon, and Pyeongtaek); (5) pool_swap_obligations.csv (organic non-round year-end bilateral crucible obligations across HQSM and 6 Korean industry partner hubs W1_Yongin..W6_Osong); (6) pool_warehouse_audits.csv (2027-12-31 physical floor audits across all 7 pool entities documenting W3_Daegu_Kiln Q4 outage stock and realistic 3.07x-3.15x hub buffer ratios); (7) puller_consumption_log.csv (every completed 2022-2027 k=1 and k=2 crystal-puller run across all 17 lines with run duration in hours and crucibles consumed, summing to the exact 2,829 crucibles deducted in physical_movement_ledger.csv, with 5% blank optional operator notes); (8) fab_process_roadmap.xlsx (scheduled 2028-H1..2029-H2 active pull hours and k-chamber CCz configuration per line); (9) melter_supply_allocations.xlsx (contracted semi-annual 300mm crucible deliveries by melter and finish tier across 4 melters and 4 half-years); (10) depot_etch_certifications.csv (5-depot line-matched grade certification eligibility, shared semi-annual cleanroom etch-bay slot limits, grade slot weights 1.85/1.35/1.05/0.85, and depot-line-aligned fab intake ceilings); (11) inter_depot_shuttle_permits.tsv (8 permitted cleanroom shuttle lanes, shared van capacities, and ISO-4 EUV class flags); (12-13) two unlabelled semiconductor plant distractors: cleanroom_gowning_audits.csv and wafer_box_barcode_scans.ndjson.
Never filed: Never ship pre-solved Eisenberg-Noe clearing vectors or realized pool inflows; never ship bimodal mode labels (early-spall vs late-wearout flags) inside puller_consumption_log.csv; never ship pre-solved LP routing flows or shadow prices; never name Eisenberg-Noe, fixed point, order statistics, Bayesian bootstrap, max-flow, min-cut, or linear programming in any shipped document or column; never ship a README, manifest, or data dictionary.
Goldens: Two domain-native executive deliverables matching prompt.txt (deliverable set csv+html): (1) hanbit_2028_2029_reserve_forecast.csv (clean operational table of opening reserve S_0, semi-annual crucible consumption D(h), deliverable qualified supply R_eff(h), net reserve drawdown, ending strategic reserve Reserve(h), 1,190.0 continuity floor, headroom/deficit, and floor-breach flag across 2028-H1..2029-H2); (2) hanbit_crucible_reserve_dashboard.html (self-contained interactive HTML operations dashboard opening with the 2028-H2 first-breach determination banner beside interactive SVG/Canvas visualizations of the reserve depletion trajectory against the 1,190.0 floor, opening stock and pool clearing waterfall, multi-chamber crucible demand forecast, and depot etch-bay/ISO-4 shuttle replenishment allocation).
Free: Build stage may assign realistic Korean lot codes, carrier van IDs, shift operator codes, subtle header formatting variations across ERP/MES exports, and clean visual styling for the HTML dashboard.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Reconcile unencumbered 2027-12-31 opening crucible reserve S_0 via 2022-2027 physical conservation and cyclic multilateral swap-ring clearing | hard | S1 | 770.1 realized pool inflow crucibles and 1576.1 unencumbered opening reserve crucibles | 25.0 |
| Independent step 2: Forecast forward 2028-2029 crucible consumption D(h) under multi-chamber continuous-recharge migration via bimodal order-statistic renewal integration | hard | S2 | 743.7 crucibles consumed in 2028-H2 and 810.0 crucibles consumed in 2029-H1 | 25.0 |
| Independent step 3: Determine maximum deliverable qualified replenishment R_eff(h) via joint multi-commodity cleanroom etch-bay and binding ISO-4 shuttle network optimization | hard | S3 | 533.6 deliverable crucibles in 2028-H2 and 557.3 deliverable crucibles in 2029-H1 | 25.0 |

Pair test: Verified in core.py (`steps independent (the pair test in arithmetic)` PASS): R1 figures (770.1, 1576.1) stay strictly unmoved when S2 or S3 is lost; R2 figures (743.7, 810.0) stay strictly unmoved when S1 or S3 is lost; R3 figures (533.6, 557.3) stay strictly unmoved when S1 or S2 is lost. Dropping S1 alone yields Reserve = (1579.9, 1369.9, 1117.2, 1113.0) -> (1, 1, 0, 0) = 2029-H1 (60/100); dropping S2 alone yields (1404.5, 1312.7, 1190.8, 1240.7) -> (1, 1, 1, 1) = After 2029 (60/100); dropping S3 alone yields (1442.1, 1336.4, 1188.4, 1288.5) -> (1, 1, 0, 1) = 2029-H1 (60/100); dropping any pair (S1+S2, S1+S3, S2+S3) yields (1, 1, 1, 1) = After 2029 (35/100 each).
Combine: Ungraded physically conserving cumulative stock-flow reserve balance Reserve(h) = S_0 + sum_{tau <= h} R_eff(tau) - sum_{tau <= h} D(tau) checked against the 1,190.0-crucible continuity floor across 2028-H1..2029-H2; Combine figures are never graded and govern only the 15-point first-breach period recommendation (2028-H2).
Points shape: Shares R1 = 25.0, R2 = 25.0, R3 = 25.0 (total 75.0 + 15.0 Recommendation + 10.0 Instruction Following = 100.0); largest single graded criterion = 12.5 (< 20); one hard step lost earns 60; any two hard steps lost earn 35 (<= 45 bar, < 40 house target); reflex route earns 10.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Realized multilateral pool clearing inflow (770.1 crucibles) and unencumbered opening reserve S_0 on 2027-12-31 (1576.1 crucibles) from exact 2022-2027 physical conservation and cyclic swap clearing | assembly-reconciliation | hqsm_depot_operations_spec.docx pro-rata clearing terms and bailment exclusion; exact 0-error 2022-2027 physical movement ledger conservation | 747.0 to 793.2 (inflow); 1528.8 to 1623.4 (S_0) | self-confirming check: verifies direct counterparties W1 and W5 look 100% solvent on paper (1012.0 gross inflow, S_0 = 1818.0) or stops after a single-pass acyclic cascade without cyclic clearing (841.3 inflow, S_0 = 1647.3) | - | Step 1 result |
| R2 | Projected semi-annual crucible consumption in 2028-H2 (743.7 crucibles) and 2029-H1 (810.0 crucibles) under scheduled k=3,4 continuous-recharge puller migration | modeling | fab_process_roadmap.xlsx pull hours and k configurations plus puller_consumption_log.csv completed lifetimes; verified on historical k=2 40h survival (0.4418 vs 0.4383 observed) | 721.3 to 766.0 (2028-H2); 785.7 to 834.3 (2029-H1) | method shortcut: fits method-of-moments single-Weibull order-statistic scaling (625.4 and 679.2), 2-point k=1/k=2 linear extrapolation (529.7 and 565.7), or linear k-scaling (293.7 and 313.5), smoothing over the bimodal early bubble-spall cliff | - | Step 2 result |
| R3 | Maximum deliverable qualified crucible replenishment in 2028-H2 (533.6 crucibles) and 2029-H1 (557.3 crucibles) across shared cleanroom etch bays and binding ISO-4 shuttles | validation | melter_supply_allocations.xlsx, depot_etch_certifications.csv, and inter_depot_shuttle_permits.tsv exact physical capacities and grade slot weights | 517.6 to 549.6 (2028-H2); 540.6 to 574.0 (2029-H1) | narrow look: sums decoupled per-grade max-flows double-counting shared bays and shuttles (638.0 and 662.0) or ignores grade slot weights 1.85/1.35/1.05/0.85 in unweighted shared-bay LP (634.0 and 658.0) | - | Step 3 result |
| R4 | First semi-annual review period breaching the 1,190.0-crucible reserve continuity floor (2028-H2; ending reserves 1338.0, 1128.0, 875.3, 871.1) | forecasting | hqsm_depot_operations_spec.docx 1,190.0 continuity floor and cumulative stock-flow reserve balance Reserve(h) = S_0 + sum R_eff - sum D | exact period: 2028-H2 (20 crossed variants and 0/26 accidental golden crossings) | unfinished chain: compounds upward stock/supply and downward demand shortcuts to Reserve >= 1745 across all four periods, falsely recommending After 2029 | R1, R2, R3 | Final Recommendation |

Carry-forward: S1_pool_realized_inflow and S1_opening_reserve_s0 belong strictly to Independent step 1 (R1) and move only with S1; S2_demand_2028h2 and S2_demand_2029h1 belong strictly to Independent step 2 (R2) and move only with S2; S3_supply_2028h2 and S3_supply_2029h1 belong strictly to Independent step 3 (R3) and move only with S3; R4 combines R1, R2, and R3 only for the 15-point first-breach call.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Reconciled opening reserve & pool clearing (S_0, inflow) | Missed | Missed | Right |
| R2 Bimodal order-statistic renewal consumption (2028-H2, 2029-H1) | Missed | Right | Right |
| R3 Joint multi-commodity deliverable supply (2028-H2, 2029-H1) | Missed | Missed | Right |
| R4 First reserve-floor breach period call (2028-H2) | Missed | Missed | Right |
| Roughly | 0 of 4 | 1 of 4 | 4 of 4 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Integrate the empirical bimodal crucible survival curve to the k-th power for coupled k-chamber continuous-recharge series-abort renewal demand; rescues 1 of 4 results (Step 2 alone, lifting reflex from 10 to 35 on the v6 rubric, +25 <= 33.3 ceiling, while still missing the breach call).
Pair estimate: 35 on the v6 rubric (a careful run solving one hard step and missing two hard steps plus the crossing call earns 25 + 10 IF = 35, strictly under the 45 bar and < 40 house target; reflex earns 10 and rigorous standard earns 10).

## Alternative paths

Valid routes: Across 20 crossed methodological variants all filing 2028-H2: (1) Step 1 exact Picard clearing iteration, Gauss-Seidel async clearing, Eisenberg-Noe Lemma 4 finite-step Fictitious Default active-set linear solve, LP clearing maximization, and whole-crucible integer pro-rata clearing (S_0 = 1576.1 to 1576.6, inflow = 770.1 to 770.6); (2) Step 2 eight distinct non-planted statistical estimators: nonparametric ECDF step integral, Rubin Bayesian bootstrap (Dirichlet posterior weights), direct order-statistic Monte Carlo resampling, bimodal-preserving adaptive log-KDE, uniform 5-hour actuarial piecewise-hazard life table, 2-component Log-Normal mixture EM, 2-component Gamma mixture EM, and composite k=1 + k=2 nonparametric survival (2028-H2 demand 735.7 to 758.4; Reserve(2028-H2) 1101.4 to 1140.2, 49.8-88.6 crucibles below 1,190.0); (3) Step 3 exact primal Simplex LP, dual shadow-price certificate, shuttle-minimizing LP tie-breaks (1e-4, 5e-4), and integer-rounded MILP allocation (2028-H2 supply 533.0 to 533.6).
Wrong approaches: (1) Rigorous standard route: single-pass acyclic W3 cascade without cyclic clearing (S_0 = 1647.3, inflow 841.3), single-Weibull order-statistic renewal fit smoothing over the bimodal early bubble-spall cliff (2028-H2 demand 625.4, k=2 40h survival 0.7619 vs 0.4383 observed), and unweighted shared-bay LP ignoring 1.85/1.35/1.05/0.85 slot weights (2028-H2 supply 634.0) -> files Reserve = (1575.8, 1584.4, 1563.2, 1713.4) and wrong call After 2029, ruled out by pool clearing conservation, observed k=2 40h survival, and physical etch-bay slot limits; (2) Reflex route: gross bilateral netting assuming direct counterparties deliver 100% (1818.0), single-Weibull demand (625.4), and decoupled per-grade max-flows double-counting shared bays (638.0) -> files After 2029; (3) Over-corrected / generous route: 100% swap write-off (806.0), memoryless Exponential k^2 demand (943.4 in 2028-H1), or nearest-hub no-shuttle greedy allocation (329.9 in 2028-H1) -> crashes 2028-H1 below 1,190.0 and files wrong premature call 2028-H1.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Customer bailment crucibles on HQSM depot floors | Count all 1,094 physical floor units vs exclude 117 customer-owned bailment units | Exclude 117 customer-owned bailment units (977 own floor) | hqsm_depot_operations_spec.docx defines unencumbered strategic reserve as HQSM-owned 300mm blanks excluding fab bailment |
| SF2 | Pool swap settlement priority upon participant shortage | FIFO / bilateral seniority vs strictly pro-rata across outbound swap obligations | Strictly pro-rata delivery across outbound obligations (unique Eisenberg-Noe fixed point) | hqsm_depot_operations_spec.docx pins strictly pro-rata physical delivery on pool shortages |
| SF3 | Multi-chamber continuous-recharge failure scrap rule | Replace only the single failed crucible vs scrap all k loaded crucibles in the hot-zone | Scrap all k loaded crucibles upon first chamber abort (hot-zone thermal cooldown devitrifies all k) | hqsm_depot_operations_spec.docx states the full-charge hot-zone scrap rule verbatim |
| SF4 | Inter-depot shuttle routing & EUV ISO-4 eligibility | Allow unrestricted inter-depot transfer vs enforce shared van limits and ISO-4 EUV class rule | Enforce shared van capacities and ISO-4 EUV shuttle restriction (+29.1 to +31.6 shuttle lift, 36.0-39.2 ISO-4 EUV flow) | inter_depot_shuttle_permits.tsv and hqsm_depot_operations_spec.docx pin shuttle caps and ISO-4 flags |
| SF5 | Reserve continuity floor crossing boundary | Strict inequality (< 1,190.0) vs reaching or falling below (<= 1,190.0) | First half-year <= 1,190.0 (2028-H1 = 1338.0, margin +148.0; 2028-H2 = 1128.0, margin -62.0) | Same call under both readings across all 20 variants |
| SF6 | Integer vs continuous LP replenishment & clearing counts | Fractional LP/clearing values vs whole-crucible integer rounding | Continuous exact solution (1576.1, 533.6); integer rounding shifts Reserve by <= 1.0 unit | Same call and inside all bands under both continuous and integer-rounded readings |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Operational reserve continuity floor | 1,190.0 crucibles | hqsm_depot_operations_spec.docx (Section 1, capital expansion trigger) |
| Forward evaluation review windows | 2028-H1, 2028-H2, 2029-H1, 2029-H2 | hqsm_depot_operations_spec.docx and fab_process_roadmap.xlsx |
| 2022-2027 physical depot conservation closure | 1,014 open + 2,909 receipts - 2,829 consumed = 1,094 floor (0 error) | physical_movement_ledger.csv + puller_consumption_log.csv (exact integer identity) |
| Co-mingled customer fab bailment | 117 crucibles (977 HQSM own physical stock) | fab_bailment_balances.csv |
| Bilateral swap obligations & partner floor audits | 7 entities (HQSM + W1..W6, non-W3 leverage 3.07x-3.15x), 770.1 realized vs 1,012.0 gross HQSM inflow | pool_swap_obligations.csv + pool_warehouse_audits.csv (5 clearing solvers spread 770.1 to 770.6) |
| Scheduled 2028-2029 pull hours & k-chamber configs | 17 lines migrating k=1,2 -> k=3,4 across 4 fungible 300mm finish tiers | fab_process_roadmap.xlsx |
| Bimodal single-chamber survival & k=2 validation | S_{M_2}(40h) observed 0.4383 vs predicted 0.4418 | puller_consumption_log.csv (8 non-planted statistical families spread 735.7 to 758.4 in 2028-H2) |
| Contracted melter allocations | 4 melters x 4 fungible 300mm tiers (headline 708, 738, 766, 794) | melter_supply_allocations.xlsx |
| Depot grade certifications, etch-bay slot weights & intake caps | 5 depots, 800-936 slots, weights [1.85, 1.35, 1.05, 0.85], zero-phantom caps | depot_etch_certifications.csv (5 exact LP variants spread 533.0 to 533.6 in 2028-H2) |
| Cleanroom shuttle capacities & ISO-4 EUV class limits | 8 corridors (2 ISO-4 EUV; +29.1 to +31.6 shuttle lift, 36.0-39.2 EUV flow) | inter_depot_shuttle_permits.tsv and hqsm_depot_operations_spec.docx (Section 4) |

Variant battery: 20 variants of every modelled transport (5 exact Step 1 clearing solvers, 8 genuinely distinct non-planted Step 2 nonparametric/Bayesian-bootstrap/KDE/hazard/mixture estimators, 5 exact Step 3 LP/MILP tie-break solvers, plus 4 simultaneous cross-step combinations), all filing one answer (2028-H2) across all 20 variants with 0/26 accidental golden crossings.

## Deep reasoning

Task type: Bayesian Modeling & Posterior Inference (`bayesian-modeling-posterior-inference`) serving Forecasting & Predictive Modeling (`forecasting`) under General Statistics & Data Science.
Domain test: Core mathematical statistics and quantitative operations research govern every step: fixed-point cyclic clearing conservation (Step 1, 0 MLE), nonparametric ECDF and Rubin Bayesian-bootstrap order-statistic minimum-lifetime renewal integration verified on bimodal empirical survival curves (Step 2, SOLE statistical model), and primal-dual multi-commodity capacitated network optimization with binding ISO-4 shuttles (Step 3, 0 MLE).
Swap: Swapping 300mm UHP quartz crucibles for biopharma bioreactor liners or aerospace turbine blades changes every noun without altering the three underlying mathematical reasoning structures (cyclic clearing fixed point, bimodal series order-statistic renewal integration, and multi-commodity shared-resource network flow).
Where the weight sits: Evenly split across three independent 25-point steps of genuinely different kinds (`reconciliation_or_entity_linkage` [0 MLE], `model_or_estimator_choice` [SOLE statistical model], `decision_or_tradeoff_analysis` [0 MLE]) feeding one 15-point stock-flow reserve breach call.
Layer 1: Organic operational imperfections mirror real Korean semiconductor fab logistics: 6% blank optional carrier notes in physical_movement_ledger.csv, ERP book snapshots combining bailment and un-netted swap claims, 5% blank optional operator notes in puller_consumption_log.csv, and 2 unlabelled plant admin distractors (cleanroom_gowning_audits.csv and wafer_box_barcode_scans.ndjson).
Not one thing: Dropping S1 alone flips to (1,1,0,0) = 2029-H1 (60/100); dropping S2 alone flips to (1,1,1,1) = After 2029 (60/100); dropping S3 alone flips to (1,1,0,1) = 2029-H1 (60/100); fixing any single stump on reflex earns only 35/100 and still misses 2028-H2.
One-fact test: Coded directly in core.py (`one_fact_shortcut` PASS on all three steps, 0/26 accidental golden crossings!): telling a solver about W3's outage leaves single-pass acyclic propagation strictly missing the breach call (`1199.2 > 1190.0` in `2028-H2`); telling a solver about series-system min(T_1..T_k) leaves single-Weibull order-statistic scaling broken (0% of R2 & misses call); telling a solver about shared depot bays leaves unweighted bay LP broken (0% of R3 & misses call).
Not semantics: Every business rule (1,190 floor, 300mm blank fungibility, bailment exclusion, pro-rata pool clearing, full-charge hot-zone scrap, grade slot weights, ISO-4 shuttle limits) is filed verbatim in hqsm_depot_operations_spec.docx; an analyst obeying every literal rule still misses all three steps via standard shortcuts.
Not rule application: Zero deterministic flag filters, zero queue simulators, and zero closed-form physics inversions resolve any step; Step 1 requires cyclic fixed-point clearing, Step 2 requires bimodal nonparametric/Bayesian survival integration, and Step 3 requires joint multi-commodity LP.
Estimand: First semi-annual review period (2028-H1 through 2029-H2) in which projected unencumbered 300mm-class UHP quartz crucible reserve Reserve(h) = S_0 + sum_{tau <= h} R_eff(tau) - sum_{tau <= h} D(tau) falls to or below 1,190.0 units.
No decoy: Zero planted staff memos arguing for a wrong answer, zero fabricated defects, and zero withheld rules.
No replay: Zero historical totals reproduce 2028-2029 because W3's Q4 2027 kiln outage resets opening stock S_0, lines migrate to k=3,4 continuous-recharge trains across 2028-2029, and rising EUV allocations bind shared depot etch bays and ISO-4 shuttles.
Pinned: Every business WHAT rule is filed plainly inside operational records (`operational_records_only`, zero regulatory policy PDF); the analytical HOW is completely open.
Run forecast: Frontier agentic runs (200-900 resources) are expected to crack at most one step and score 10 to 35 on Response 1 (strictly under the 40 house target and 50 bar), missing the 2028-H2 breach period by reporting After 2029 or 2028-H1.
Strategy label: Three genuinely distinct analytical kinds (`reconciliation_or_entity_linkage` [0 MLE], `model_or_estimator_choice` [MAX 1], `decision_or_tradeoff_analysis` [0 MLE]), ZERO closed strategies (`OS-01..OS-55`), ZERO closed Fellow-ID concept families (`BP-01..BP-20`), ZERO planted model-selection contests.
Lesson: `multilateral_cyclic_commodity_swap_clearing_reconciliation`, `bimodal_series_order_statistic_renewal_consumption`, and `multicommodity_shared_etchbay_and_shuttle_network_flow` (all three brand-new virgin open keys in `skeleton_vocab.json`, 0 prior uses).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: 2022-2027 physical movement conservation + Eisenberg-Noe cyclic multilateral swap-ring clearing | Direct counterparties W1 and W5 look 100% solvent on paper, or a single-pass acyclic cascade captures W3's shortfall (L08, L28) | pool_warehouse_audits.csv + pool_swap_obligations.csv cyclic ledger balance (W1<->W4<->W5<->W6 shortfall cascades from 1,012 gross to 770.1 realized) | None | kept |
| S2: Nonparametric / Bayesian-bootstrap bimodal order-statistic series-abort renewal integration | Historical flat rates, linear k-scaling, 2-point extrapolation, or single-Weibull order statistics forecast k=3,4 consumption (L08, L09) | Observed k=2 twin-chamber 40h survival S_{M_2}(40h) inside puller_consumption_log.csv (0.4383 observed vs 0.4418 golden vs 0.7619 single-Weibull) | None | kept |
| S3: Joint multi-commodity capacitated cleanroom etch-bay and binding ISO-4 shuttle network LP | Headline contracted supply, decoupled per-grade max-flows, or unweighted shared-bay LPs give deliverable replenishment (L08, N25) | Joint slot balance across depot_etch_certifications.csv (1.85/1.35/1.05/0.85 slots) and binding inter_depot_shuttle_permits.tsv (+29.1 to +31.6 shuttle lift, exact LP 533.6 vs 634.0-638.0) | None | kept |
| Rejected S4: Deterministic hourly fab crucible oven FIFO queue simulation | Steady-state average oven throughput ignores shift batching | Exact hourly oven event logs allow 15-line scratch FIFO simulation | Test 14 & R307 scratch queue simulator replay | dropped |

## Open members

Direct route: `2028-H1` = 2542.3, `2028-H2` = 3077.4, `2029-H1` = 3634.8, `2029-H2` = 4221.3 -> `(1, 1, 1, 1)` (`After 2029`, wrong on all 3 open members).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| 2028-H1 | +148.0 (1338.0 vs 1190.0) | 13.1 | 1750.5 | 2542.3 | forced (flipped by sides.over S1/S2/S3 & generous) |
| 2028-H2 | -62.0 (1128.0 vs 1190.0) | 26.6 | 1763.1 | 3077.4 | S1 |
| 2029-H1 | -314.7 (875.3 vs 1190.0) | 42.9 | 1745.8 | 3634.8 | S2 |
| 2029-H2 | -318.9 (871.1 vs 1190.0) | 52.3 | 1900.0 | 4221.3 | S3 |

## Hidden factor record

No hidden factor: Every operational structure (exact 72-month 2022-2027 depot movement conservation and the 7-entity industry swap ring, completed k=1 and k=2 bimodal crucible lifetimes across all 17 lines and 4 fungible 300mm finish tiers, and the 4-melter / 5-depot / 8-shuttle cleanroom qualification network) spans the entire Hanbit Quartz and SiC network homogeneously rather than sitting only in deciding units; zero hidden factors or planted defects exist.

## Data provenance

Source: Generated via ONE genuinely coupled, physically conserving process-mirroring simulator (`generate_operational_universe(seed=202993)`) calibrated to South Korean 300mm semiconductor Czochralski quartz crucible operations across 5 asymmetric depots and 17 crystal-pulling lines over 72 continuous months (2022-01 to 2027-12).
Behaves like the real thing: Exact seed-varying integer stock conservation `Opening_2022 (1,014) + Melter_Receipts (2,909) - Puller_Consumed (2,829) = Floor_2027 (1,094)` with zero cross-table contradiction, physically fungible 300mm crucible shells across 4 etch-finish tiers, realistic 3.07x-3.15x hub swap leverage with non-round contracts, bimodal quartz crucible failure physics (early bubble-spall mode plus late devitrification wear-out), and binding port-to-inland ISO-4 EUV and ISO-5 NAND/Logic cleanroom shuttles.
Genuine patterns: (1) Exact physical stock conservation across 5 asymmetric South Korean depots linked to 17 pulling lines with zero phantom depot-grade intake caps; (2) cyclic bilateral pool swap interdependence where every direct HQSM counterparty appears 100% solvent on paper yet non-adjacent Daegu Kiln outage cascades pro-rata around the cycle; (3) bimodal quartz crucible lifetime plateau between 30h and 145h accelerating multi-chamber series-abort consumption; (4) coupled multi-commodity cleanroom etch-bay slot competition where Pyeongtaek and Cheongju surplus bays feed Hwaseong and Icheon via binding ISO-4/ISO-5 shuttles (+29.1 to +31.6 units/half-year).
Problems by process: ERP book snapshots mix physical stock with un-netted swap claims and co-mingled customer bailment; historical puller runs span organic k=1 and k=2 configurations without latent failure-mode labels; optional carrier and operator comment fields carry 5-6% realistic missingness; two unrelated plant admin logs sit unlabelled alongside core operational files.
Breadth: 5 asymmetric Korean depots, 17 crystal-pulling lines, 4 fungible 300mm finish tiers, 7 industry pool warehouses, 4 quartz melters, 8 cleanroom shuttle corridors (2 ISO-4 EUV), 72 continuous historical months (2022-2027), 2,829 serialized historical crucibles consumed with exact 0-error conservation.

## Template check

Chain signature: `assembly-reconciliation -> modeling -> validation -> forecasting -> self-verification` paired with virgin `timeline` answer shape, `when` question form, `operational_records_only` doc frame, `stopping_time_crossing_horizon` stock-flow balance, and `csv+html` deliverables.
Question form: `when` (1 prior build ever; fresh opener `Hanbit`, distinct from `dr_task3` lineage `what`, `how-much`, `how-many`).
Nearest build: `ag_task15` v3 and `task6` v22 (max TF-IDF driver similarity 0.03 across all 59 cards); `skeleton.py check` reports `severity none` against every card and client library entry.

## Frontier check

Precedents: R1 loses to `L08`, `L28` (direct-counterparty solvency shortcut & acyclic truncation); R2 loses to `L08`, `L09` (single-Weibull / linear / 2-point extrapolation); R3 loses to `L08`, `N25` (decoupled per-grade max-flow & unweighted shared-bay cap).
Shallow path checks: Step 1 direct-counterparty check confirms 100% paper solvency for both W1_Yongin and W5_Anseong yet violates pro-rata clearing balance on W3/W4/W1/W5; Step 2 2-point linear extrapolation matches historical k=1 and k=2 means to 0.00% yet misses k=2 40h survival (0.6641 vs 0.4383) and single-Weibull misses k=2 40h survival (0.7619 vs 0.4383); Step 3 aggregate bay/shuttle sums and decoupled per-grade max-flows appear slack while violating joint grade-weighted depot slot limits and ISO-4 shuttle limits.
Assumption made false: (1) That direct-counterparty paper solvency or single-pass acyclic propagation recovers net pool deliveries in a cyclic swap network (refuted by pool_swap_obligations.csv + pool_warehouse_audits.csv); (2) that single-Weibull or linear/2-point extrapolation governs multi-chamber series-abort renewal consumption on bimodal quartz lifetimes (refuted by observed k=2 survival in puller_consumption_log.csv); (3) that per-grade max-flows, unweighted bay capacities, or shuttle-free local allocation govern multi-grade cleanroom replenishment (refuted by depot_etch_certifications.csv + inter_depot_shuttle_permits.tsv).
Forcing: Golden Reserve = (1338.0, 1128.0, 875.3, 871.1) stays +148.0 above 1,190.0 in 2028-H1 and breaches by -62.0 in 2028-H2; all 20 crossed variants hold (1, 0, 0, 0) with 49.8-88.6 crucible margin below 1,190.0 in 2028-H2; all single drops, pair drops, reflex, direct, rigorous, and run routes miss on both sides of 1,190.0 with 3 distinct single-drop wrong calls and 0/26 accidental golden crossings.
Noun swap: Swapping Hanbit quartz crucibles into any task on file leaves 0 shared decision_form, 0 shared combination_structure, 0 shared lessons, 0 shared mechanisms, and 0 shared moves (`skeleton.py`: severity none; stock-flow balance vs Exposure*Rate*Severity).
Run routes: All four run routes implemented on real arrays in `core.py`: `generous` (100% swap write-off + Exponential k^2 + no-shuttle nearest-hub greedy -> (0,0,0,0) = 2028-H1, earns 10/100), `calibrated` (gross bilateral netting + 2-point linear demand + unweighted bay LP -> (1,1,1,1) = After 2029, earns 10/100), `hedge` (raw ERP book + flat historical rate + headline melter sums -> (1,1,1,1) = After 2029, earns 10/100), `cutoff` (unadjusted physical floor + linear k-scaling + decoupled per-grade max-flow, plus `cutoff:three_hop_s1` and `cutoff:headline_sup` -> all (1,1,1,1) = After 2029, earn 10/100).
Validation handles: None; no shipped file observes 2028-2029 reserves, no file pre-computes Eisenberg-Noe clearing flows, no file labels early-spall vs wear-out modes, and no file pre-computes joint LP routing flows.
Forward window: Ending usable reserve declines from 1,576.1 (2027-12-31) to 1,338.0 (2028-H1) and breaches the 1,190.0 continuity floor in 2028-H2 (1,128.0) because W3's Q4 2027 outage lowers opening stock by 241.9 units while 2028-2029 k=3,4 continuous-recharge puller migrations push consumption (744-810/half-year) past the joint multi-commodity cleanroom qualification ceiling (508-581/half-year).

## Stump factorial

Reflex route: Hurried S1 (gross bilateral netting, S_0 = 1818.0) + Hurried S2 (single-Weibull order-statistic fit, D(2028-H2) = 625.4) + Hurried S3 (decoupled per-grade max-flow, R_eff(2028-H2) = 638.0) -> Reserve = (1750.5, 1763.1, 1745.8, 1900.0) -> After 2029 (10/100 on v6 rubric).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 (2022-2027 physical conservation + Eisenberg-Noe cyclic multilateral swap clearing) | stump | Gross bilateral netting checking direct counterparties only | L08, L28 | Reserve(2028-H2) lifts 1128.0 -> 1369.9; call flips 2028-H2 -> (1,1,0,0) = 2029-H1 (60/100) | Reserve = (1508.6, 1521.2, 1503.9, 1658.2) -> After 2029 (35/100; still misses) | No: single-pass acyclic cascade from W3 without cyclic clearing gives 841.3 inflow and S_0 = 1647.3, lifting 2028-H2 to 1199.2 > 1190.0 (misses call; 0/26 accidental golden) |
| S2 (nonparametric / Bayesian-bootstrap bimodal order-statistic renewal integration) | stump | Single-Weibull order-statistic fit (or linear k / 2-point extrapolation) | L08, L09 | Reserve(2029-H1) lifts 875.3 -> 1190.8; call flips 2028-H2 -> (1,1,1,1) = After 2029 (60/100) | Reserve = (1684.0, 1578.3, 1430.3, 1530.4) -> After 2029 (35/100; still misses) | No: applying Weibull min(T_1..T_k) once told series-abort scaling yields 625.4 in 2028-H2 (0% of Step 2 kept & misses call) |
| S3 (joint multi-commodity grade-weighted cleanroom etch-bay & binding ISO-4 shuttle LP) | stump | Decoupled per-grade max-flow summing shared bays across grades | L08, N25 | Reserve(2029-H2) lifts 871.1 -> 1288.5; call flips 2028-H2 -> (1,1,0,1) = 2029-H1 (60/100) | Reserve = (1646.4, 1554.6, 1432.7, 1482.6) -> After 2029 (35/100; still misses) | No: solving a joint shared-bay LP without 1.85/1.35/1.05/0.85 slot weights yields 634.0 in 2028-H2 (0% of Step 3 kept & misses call) |

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision & call rule | First half-year (2028-H1..2029-H2) with ending Reserve(h) <= 1,190.0 crucibles; filed in hqsm_depot_operations_spec.docx. |
| 2. Population & scope | HQSM-owned unencumbered 32-inch (300mm-bore) UHP quartz crucibles across 5 Korean depots, excluding 117 customer bailment units. |
| 3. Time window & cut-off | 72-month historical ledger 2022-01-01 through 2027-12-31; forward evaluation across 2028-H1..2029-H2. |
| 4. Grain & aggregation unit | Serialized physical 300mm crucibles (units) summed semi-annually per depot, line, and fungible finish tier. |
| 5. Combine identity | Physically conserving stock-flow reserve balance Reserve(h) = S_0 + sum_{tau<=h} R_eff(tau) - sum_{tau<=h} D(tau). |
| 6. Pool clearing rule | Strictly pro-rata delivery across outbound obligations on participant shortages; unique Eisenberg-Noe fixed point (hub leverage 3.07x-3.15x). |
| 7. Step 1 solver choice | Picard, Gauss-Seidel, Fictitious Default active-set linear solve, LP clearing, and integer pro-rata agree within 0.5 units. |
| 8. Multi-chamber scrap rule | First chamber failure in a k-chamber CCz train scraps all k loaded crucibles; filed in hqsm_depot_operations_spec.docx. |
| 9. Step 2 estimator choice | Nonparametric ECDF, Rubin Bayesian bootstrap, MC resample, log-KDE, 5h life-table hazard, 2-comp Log-Normal/Gamma EM, and composite k=1+k=2 all hold bands. |
| 10. Step 2 censoring | 100% of logged 2022-2027 pull runs are completed cycles; zero right-censoring drives Step 2. |
| 11. Step 2 independence check | Historical k=2 twin-chamber survival validates independent series-abort S_{M_2}(40h) = [S_1(40h)]^2 directly. |
| 12. Step 3 bay weights | Grade cleanroom etch-bay slot weights [1.85, 1.35, 1.05, 0.85] pinned explicitly in depot_etch_certifications.csv. |
| 13. Step 3 shuttle eligibility | Shared van limits and ISO-4 EUV class restrictions pinned in inter_depot_shuttle_permits.tsv (binding +29.1 to +31.6 shuttle lift, 36.0-39.2 ISO-4 EUV flow). |
| 14. Step 3 intake ceilings | Depot-line-aligned fab intake ceilings (0 for every absent depot-grade pair) pinned in depot_etch_certifications.csv. |
| 15. Step 3 optimizer choice | Exact primal Simplex, dual shadow-price certificate, shuttle-penalized tie-breaks, and integer MILP agree within 0.6 units. |
| 16. Threshold boundary | 2028-H1 (+148.0) and 2028-H2 (-62.0) sit cleanly away from 1,190.0; strict < vs <= yields identical call. |
| 17. Cross-table conservation | Opening 1,014 + Melter Receipts 2,909 - Puller Consumed 2,829 == Floor 1,094 asserted to exact 0 error (seed-varying organic ending floor). |
| 18. Optional metadata gaps | 5-6% blank carrier/operator comments are non-deciding Layer-1 texture; dropping or keeping changes nothing. |
| 19. Distractor exclusion | cleanroom_gowning_audits.csv and wafer_box_barcode_scans.ndjson have zero linkage to reserve balance. |
| 20. Currency & units | Physical 300mm-class UHP quartz crucibles (KRW referenced only for capital expansion context). |
| 21. Single-drop distinctiveness | S1, S2, and S3 dropped alone produce 3 distinct wrong calls ((1,1,0,0), (1,1,1,1), (1,1,0,1)) + (0,0,0,0) on over-correction; 0/26 accidental golden crossings. |
| 22. Multi-seed truth stability | 5 independent seeds (202993, 202961, 202986, 203028, 203030) hold identical (1, 0, 0, 0) -> 2028-H2 call on both truth and golden; locked primary seed 202993 keeps all 12 k=1, pooled k=1+k=2, and hybrid Step 2 estimators 49.8-88.6 crucibles below 1,190.0 in 2028-H2. |

## Literal reader

A literal reader executes every pinned operational rule word for word: closes exact 2022-2027 physical movement conservation across HQSM's 5 depots (`1,094`), deducts the `117` customer bailment crucibles (`977` own stock), settles the year-end industry crucible swap pool strictly pro-rata across all 7 participants (`770.1` realized inflow, `S_0 = 1,576.1`); projects forward 2028-2029 consumption from completed 2022-2027 puller lifetimes under the full-charge k-chamber scrap rule (`746.0, 743.7, 810.0, 584.9`); maximizes deliverable qualified replenishment across melters, grade-weighted cleanroom etch bays, binding ISO-4/ISO-5 shuttles, and depot-line-aligned fab intake ceilings (`507.9, 533.6, 557.3, 580.7`); and evaluates Reserve(h) against the `1,190.0`-crucible floor across `2028-H1..2029-H2`, filing `2028-H2`.

## Prompt contract

A voice rewrite must keep: (1) the opening `when` question on first dropping to or below the 1,190-crucible reserve continuity floor across 2028 through 2029; (2) the three independent asks (opening reserve reconciliation, semi-annual consumption forecasts, deliverable replenishment totals) plus ending reserve trajectory; (3) deliverables by type (`CSV file` and `dashboard`, `csv+html`); and must never add method names, hints, data counts, file names from target/, or persona intros.

## Tried and rejected

- Arch 1 (v1, Alderbrook ML Inference Lab, 2026-12-17): MAR(1,1) + MBAR + BCTS-MLLS dial-setting; Response 1 scored 60/100 (Step 1 MAR held undefeated 0/25, while Step 2 MBAR cracked [R31] and Step 3 BCTS-MLLS cracked [R32]).
- Arch 2 (v2, Alderbrook, 2026-12-18): MAR(1,1) + CP-FFT + MANOVA MLLS; Response 1 scored 60/100 (Step 1 MAR held 2-for-2, while Step 2 CP-FFT cracked [R36] and Step 3 MANOVA bypassed via 8D GMM EM [R37]).
- Arch 3 (v3, Alderbrook, 2026-12-18): MAR(1,1) + 64D pHd/SAVE CVS + decoupled 8D MANOVA MLLS; killed at DUPLICATE_BLOCK for carrying Gen-2 policy-PDF + 3-of-3 estimator-trick streams and disjoint generators.
- Arch 4 (v4, Redrock Accredited Testing & Metrology Cooperative, 2026-12-18): Signed-graph PO-box clustering + ISO 2859-1 Beta-Binomial OC streak + Fork-Join queue replay; Response 1 scored 60/100 (Step 2 ISO 2859-1 held 0/25, while Step 1 cracked via PO-box/abbreviation filter [R306] and Step 3 cracked via scratch queue simulator [R307]).
- Arch 5 (v5, Nordkyst Subsea Networks AS, Norway, 2026-12-19): Killed at Stage 2 design `duplicate-auditor` (`DUPLICATE_BLOCK`): single function hid 3 disjoint synthetic streams with a 10.7x cross-table conservation gap, retained `Exposure * Rate * Severity` multiplicative ceiling (`task6 v22`), ran Nelder-Mead MLEs in two steps, and relied on closed strategies `OS-50`/`OS-10`/`OS-32`/`OS-02`/`OS-17`/`OS-15`; retired completely prior to Stage 3 build.
- Arch 6 candidate rejected in screening (hourly oven FIFO discrete-event queue simulation): killed on paper because documented hourly oven queue rules let a frontier solver code a scratch FIFO simulator directly (R307).

## Leak review ruling
- `leak.py` sweep 4 REVIEW on `hqsm_depot_operations_spec.docx` (`clearing, crucibles, shared, physical, shuttle, bailment`): harmless; these are HQSM's own domain nouns and operational WHAT definitions (zero method names, zero ERP-trap hints, zero failure-mode hints after Stage 4 pass-1 cleanup; HQSM row removed from `pool_warehouse_audits.csv` and pre-reconciled audit columns removed from `depot_erp_snapshots.csv`).

