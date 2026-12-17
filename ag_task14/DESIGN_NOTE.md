# ag_task14: Setting Warta-Baltyk Sieci S.A.'s FY2028/29 Firm Reserve Escalation Dial and Three-Gate Adequacy Profile

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| GATE_A_BESS_WEAR | 145/215 | 180.8 | 1.05 | 366.4 | 303.2 | 366.4 | S1 |
| GATE_B_GRID_CREDIT | 110/190 | 154 | 8.05 | 8.852 | 8.852 | 85.61 | S2 |
| GATE_C_RESERVE_STRIKE | 295/375 | 333.5 | 5.69 | 484.9 | 484.9 | 461.9 | S3 |

| Run route | Call | GATE_A_BESS_WEAR | GATE_B_GRID_CREDIT | GATE_C_RESERVE_STRIKE |
|---|---|---|---|---|
| cutoff | wrong | 140.9 | 6.85 | 257.4 |
| generous | wrong | 125.4 | 256.8 | 271.4 |
| hedge | wrong | 303.2 | 8.852 | 484.9 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_BESS_MC80 | STEP1 | 180.8 | 179.3 to 182 | flips | - | - | lost |
| F2_BESS_CRATE_SLOPE | STEP1 | 110.3 | 105.1 to 114.5 | moves | - | - | lost |
| F3_GRID_OFFSET_MW | STEP2 | 154 | 149.4 to 164.5 | - | flips | - | lost |
| F4_GRID_BETA | STEP2 | 1.772 | 1.72 to 1.894 | - | moves | - | lost |
| F5_RESERVE_COST | STEP3 | 333.5 | 325.5 to 339.5 | - | - | flips | lost |
| F6_PHYS_HEAT_RATE | STEP3 | 1.952 | 1.528 to 2.242 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| STEP1 | S1 | 25.0 |
| STEP2 | S2 | 25.0 |
| STEP3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| STEP1 lost alone | wrong | 60 |
| STEP2 lost alone | wrong | 60 |
| STEP3 lost alone | wrong | 60 |
| STEP1 and STEP2 lost | wrong | 35 |
| STEP1 and STEP3 lost | wrong | 35 |
| STEP2 and STEP3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 22 |
| hedge run route | wrong | 10 |

CORE PASS level 5  ag_task14 v12 (Warta-Baltyk Sieci S.A. FY2028/29 Capacity Adequacy Profile & Dial)

Unobserved part: Warta-Baltyk Sieci S.A. must certify its FY2028/29 Generation Capacity Adequacy Multi-Gate Profile (`GATE_A_BESS_WEAR`, `GATE_B_GRID_CREDIT`, `GATE_C_RESERVE_STRIKE`) and statutory Firm Reserve Escalation Dial (`DIAL_MW = 100 + 55*s_A + 45*(2 - s_B) + 20*s_C^2`, golden `DIAL_220MW` from tiers `(1, 1, 1)`). None of the Calendar-2027 operational records directly observes: (1) the utility-scale BESS installations' true electrochemical cycling-degradation cost function `(c1, c2, c3)` or marginal wear at rated `0.80 C` discharge and mid-band SoC (`MC80 = 180.80 PLN/MWh`, truth `180.00`), because observed hourly SCADA charge/discharge schedules mix marginal wear with unobserved binding SoC/power scarcity dual rents and cumulative SoC-deviation co-state drift; (2) the unobserved multi-corridor backbone electrification pressure correlated with substations' expected nonlinear multi-hop coastal access gain `mu_i = E[Z_i(g) - Z_i(0)]` across the uniform 18-of-72 220 kV trunk-line permitting lottery (`G_offset = 153.95 MW`, truth `152.00`); or (3) the designated strategic thermal reserve units' private physical avoidable short-run marginal cost (`c_res = 333.52 PLN/MWh`, truth `335.00`) and physical heat rate (`HR_phys = 1.952 MWh_th/MWh_el`, truth `2.050`), because multi-unit uniform-price wholesale offers embed endogenous inframarginal market-power markups scaling inversely with rivals' variable residual-demand slope.

Instruments: Three disjoint Calendar-2027 operational archive groups each see only the equilibrium consequence of the hidden physics: (1) 43,800 conformed hourly BESS SCADA dispatch trajectories across 5 utility-scale 4-hour installations (`p_obs`, `u_c`, `u_d`, `SoC`) observe realized arbitrage spreads (`303.21 PLN/MWh` raw daily spread, `366.42 PLN/MWh` all-cycle OLS, `TIER_3_HIGH_WEAR`), blind to binding SoC/power dual multipliers unless interior-arc Pontryagin KKT complementary slackness or Keshavarz-Wang-Boyd (2011) convex KKT-residual inverse QP is solved; (2) 360 HV substations, 875 base 110 kV lines, 6 Baltic offshore landing hubs, 72 candidate 220 kV trunk corridors (`18` uniformly approved, `54` deferred), and 2024-to-2027 nodal congestion changes observe realized access gain `dZ_obs` whose raw exogenous-lottery OLS yields `8.85 MW` (`|beta| = 0.102`, `R^2 = 0.509`, `TIER_1_LOW_CREDIT`) and whose rich all-graph-feature OLS yields `85.61 MW` (`|beta| = 0.986`, `R^2 = 0.845`, `TIER_1_LOW_CREDIT`), blind to nonlinear serial-vs-parallel multi-hop expected exposure `mu_i` unless counterfactual graph-lottery permutations are simulated; (3) 60,000 active multi-firm wholesale day-ahead supply offers across 1,200 peak/shoulder hours and 7 generating companies plus daily TTF gas and EU-ETS carbon indices observe equilibrium bids whose raw gas/carbon regression yields `484.88 PLN/MWh` (`HR = 7.376`, `TIER_3_HIGH_STRIKE`), blind to rivals' variable residual-demand steepness unless multi-unit uniform-price residual-demand slopes are inverted.

Referee: Joint non-target physical and structural invariance check (aggregate error `0.205` golden vs `13.5` direct, `12.8` rigorous, `8.59` cutoff): (a) Step 1 forward optimal-dispatch replay `R^2` across 25 calendar blocks hits `0.9836` for the KKT/KWB golden vs `0.4383` direct spread, `0.7730` all-cycle OLS, `0.8572` interior-power-only 1-fact, and `0.7390` 5th-percentile cutoff; (b) Step 2 residualized balance `t`-statistic against exact counterfactual permutation exposure `mu_i` hits `0.00` for Borusyak-Hull recentering vs `12.12` direct OLS and `4.86` rich all-graph-feature OLS (with structural hub confounding `t = 73.04`); (c) Step 3 focal thermal block physical cost invariance gap across high-baseload/low-wind versus sister-unit-outage/high-wind regimes collapses to `1.89 PLN/MWh` for Hortacsu-Puller residual-demand inversion vs `117.01 PLN/MWh` direct offer OLS and `120.82 PLN/MWh` single-unit Pay-As-Bid GPV.

Strongest standard route: On `GATE_A_BESS_WEAR`, all-cycle realized arbitrage spread regression against discharge C-rate (`366.42 PLN/MWh`, `c2 = 418.37`, `TIER_3_HIGH_WEAR`), refuted by forward optimal-dispatch replay (`R^2 = 0.7730` vs `0.9836`) and exact interior-arc KKT residuals across `5,648` interior vs `5,608` boundary-touching arcs; on `GATE_B_GRID_CREDIT`, rich OLS controlling for `Z_base`, `dZ_all72`, node degree, incident candidate count, coastal distance, quadratic coordinates, and all node/regional covariates (`85.61 MW`, `|beta| = 0.986`, `R^2 = 0.845`, `TIER_1_LOW_CREDIT`), refuted by residualized balance `t = 4.86` against permutation-recentered `mu_i`; on `GATE_C_RESERVE_STRIKE`, nonparametric single-unit First-Price Pay-As-Bid GPV inversion (`461.88 PLN/MWh`, `HR = 7.633`, `TIER_3_HIGH_STRIKE`), refuted by `120.82 PLN/MWh` focal-block cost shift across sister-unit outage and rival-wind regimes. Together the strongest standard route files `(TIER_3, TIER_1, TIER_3)` -> `DIAL_380MW` and earns `10/100`.

Said out loud: S1: "Recover the BESS portfolio's marginal cycling-degradation cost at 0.80 C discharge and mid-band SoC from optimal dispatch trajectories after removing binding SoC/power scarcity dual rents and cumulative SoC holding-cost co-state drift" (still leaves 4 dependent steps: identify non-binding interior charge/discharge ticks, filter arcs with zero intermediate SoC boundary hits across 72h horizons, integrate cumulative mid-band SoC deviation co-state drift, and fit KKT / Keshavarz-Wang-Boyd convex QP residuals; 1-fact interior-power-only slicing without SoC boundary exclusion and `c3` gives `283.69 PLN/MWh`, `0%` of Step 1). S2: "Estimate causal nodal congestion relief and FY2028/29 peaking-capacity offset from the uniform 18-of-72 220 kV trunk-line permitting lottery after recentering multi-hop shortest-path coastal access against its counterfactual graph expectation" (still leaves 4 dependent steps: assemble the 360-node weighted electrical reactance graph, compute exact shortest-reactance multi-hop access from the 6 Baltic landing hubs, run counterfactual 18-of-72 permutation draws to compute nonlinear `mu_i`, and run recentered regression/IV plus FY2028/29 offset scaling; 1-fact linear endpoint scaling `(18/72)*dZ_all72` gives `86.56 MW`, `0%` of Step 2). S3: "Recover the designated strategic thermal reserve units' physical short-run avoidable generation cost and heat rate by inverting multi-unit uniform-price offer markups using each company's inframarginal supply and rivals' residual-demand slope" (still leaves 4 dependent steps: assemble all 7 firms' 60,000 active step offers and hourly inframarginal baseloads, smooth rivals' residual-demand curve at each strategic step price, invert individual unit marginal costs `b - Q_infra / S'_R(b)`, and project at FY2028/29 gas `108` and CO2 `240` at `Q_REF = 0.75`; 1-fact sister-unit-outage slicing gives `398.81 PLN/MWh`, `0%` of Step 3).

Worth: S1 worth `186 PLN/MWh` on `GATE_A_BESS_WEAR` = `177.0x` the 13-variant family spread `1.05 PLN/MWh` (corelib band `179.3 to 182.0 PLN/MWh`, 3% floor `[175.38, 186.22]`); S2 worth `145 MW` on `GATE_B_GRID_CREDIT` = `18.0x` the 13-variant family spread `8.05 MW` (band `149.4 to 164.5 MW`); S3 worth `151 PLN/MWh` on `GATE_C_RESERVE_STRIKE` = `26.6x` the 13-variant family spread `5.69 PLN/MWh` (band `325.5 to 339.5 PLN/MWh`, 3% floor `[323.51, 343.53]`).

Regimes: Three independent physical/market regimes across disjoint asset archives (second and third stumps on distinct operational domains): Step 1 applies to all 5 utility-scale 4-hour BESS installations across all 8,760 hours (`5,648` interior-SoC KKT arcs validate exact convexity while `5,608` boundary-hitting arcs confirm binding scarcity rents); Step 2 applies across all 360 HV substations where serial multi-hop corridors diverge sharply from parallel redundant corridors under uniform 18-of-72 draws; Step 3 applies across all 1,200 peak/shoulder market hours for both designated strategic thermal operators (`GEN-NORTH` and `GEN-WEST`) across high-wind/low-wind and full-baseload/maintenance regimes.

Sharp: (1) Why standard methods fail even on clean data: smooth textbook estimators pass routine residual/CV checks while violating deep physical optimization, nonlinear network-lottery expectation, and multi-unit auction equilibrium identities; (2) Why each stump is silent on the outside: all tables are complete, smooth, and free of missing targets or artificial cliffs, with zero method hints in the governing standard; (3) Why two-sided errors fail: both under-correction (direct/rigorous/1-fact) and over-correction (5th-percentile BESS spread `140.87`, inverse-odds grid rescaling `256.84`, linear-S or fringe-CHP thermal benchmark `257.40 / 271.40`) cross statutory policy band boundaries on the opposite side; (4) Why each stump survives being named: all three coded 1-fact catch checks keep `0%` of their step's credit and still miss the call; (5) Why the answer is pinned: all 41 defensible variants across three independent families sit >= `15` to `34` units clear of every band edge and file the exact same profile `(1, 1, 1)` and `DIAL_220MW`.

Earns: Golden `100`; any single hard step lost alone `60` (`STEP1`, `STEP2`, or `STEP3`); any two hard steps lost together `35` (`<= 45` target, `< 50` bar); any single stump fixed alone on the reflex route `35`; reflex route `10` (`<= 35`); rigorous standard route `10` (`<= 45`); cutoff run route `10`; hedge run route `10`; generous run route `22`.

## Build brief

World: Warta-Baltyk Sieci S.A., a regional 110/220 kV electricity transmission and generation adequacy operator serving Pomerania and Wielkopolska in Poland (`PLN`, `Europe/Warsaw`, as-of `2028-04-12`). Closed Calendar-2027 operational records (`2027-01-01` to `2027-12-31`) certify the FY2028/29 Generation Capacity Adequacy Multi-Gate Profile (`2028-07-01` to `2029-06-30`) under `Standard WB-CAP-2028` (signed by `Natasza Jop`, Head of System Adequacy and Reserve Planning) by upgrading the production conformation ETL (`warta_baltyk_capacity_conformation_etl.py` v2.3.0, maintained by `Tobiasz Syroka`). Core dials fixed by `core.py` (seed `141228`): `N_BESS=5`, `BESS_EMAX=[40,50,60,48,56]`, `eta_c=eta_d=0.94`, `RATED_CRATE=0.80`, `GATE_A_LINES=[145,215]`; `N_NODES=360`, `N_COASTAL=6`, `N_CAND_LINES=72`, `N_SEL_LINES=18`, `D0_OHM=40.0`, `PEAKER_AVOIDED=180.0`, `DZ_SUM_NORM=15634.0`, `GATE_B_LINES=[110,190]`; `N_MKT_HOURS=1200`, `GAS_FWD_2028=108.0`, `CO2_FWD_2028=240.0`, `Q_REF_RESERVE=0.75`, `GATE_C_LINES=[295,375]`; statutory escalation dial `DIAL_MW = 100 + 55*s_A + 45*(2 - s_B) + 20*s_C^2`.

Frozen: Seed `141228`, all DGP parameters and arrays imported directly from `generator/core.py` (`C1_TRUE=92`, `C2_TRUE=110`, `C3_TRUE=22`, `BETA_GRID_TRUE=-1.75`, `GAMMA_HUB_TRUE=3.25`, `HR_TRUE=2.05`, `EF_TRUE=0.41`, `VOM_TRUE=15.20`), all statutory band lines (`[145,215]`, `[110,190]`, `[295,375]`), the dial formula (`DIAL_220MW` for `(1,1,1)`), all 6 golden figures (`180.80`, `110.33`, `153.95`, `1.772`, `333.52`, `1.952`), all 41 defensible variants, and all rival routes.

Files: Thirteen usable files in `target/` across eight formats (`csv`, `json`, `jsonl`, `pdf`, `py`, `sqlite`, `tsv`, `xlsx`), every container scrubbed and stamped with distinct in-fiction times `<= 2028-04-12`:
- `standard_wb_cap_2028.pdf` (LibreOffice Writer export via `officepdf.py`, author `Natasza Jop`): pure operational WHAT definitions, conformation rules, statutory FY2028/29 gate band cutoffs, escalation dial formula, and filing schema; zero estimation method names or hints.
- `wb_fy2028_capacity_plan.xlsx` (4-sheet Excel workbook normalized via `postprocess.py`, author `Fryderyk Aleksa`): `BESS_Storage_Specs`, `FY2028_Grid_Access_Plan` (`dz_2028` summing to `15,634.0`, `D0_OHM=40.0`, `PEAKER_AVOIDED=180.0`), `FY2028_Thermal_Forwards` (`GAS_FWD=108.0`, `CO2_FWD=240.0`, `Q_REF=0.75`, strategic roster `GEN-NORTH` & `GEN-WEST`), and `Statutory_Gate_Bands` (`[145,215]`, `[110,190]`, `[295,375]`, dial formula).
- `warta_baltyk_capacity_conformation_etl.py` (1,813-line production pure-stdlib Python ETL v2.3.0, author `Tobiasz Syroka`): ingests and conforms all operational feeds with an active 1-line intraday-revision and DST-boundary latch (`ENFORCE_REVISION_DST_BOUNDARY_LATCH = True`) whose disablement silently corrupts all three conformed streams; carries zero analytical estimators or method hints.
- `bess_storage_dispatch_2027.csv` (~45,120 rows, large messy CSV #1): 5 utility-scale BESS installations x 8,760 hours plus telemetry keep-alive frames (`record_kind=HEARTBEAT`), mixed `kW`/`MW` power unit tags (`unit_code`), and `Europe/Warsaw` CET/CEST local wall-clock timestamps across spring/autumn DST transitions, conforming cleanly to exact `43,800` hourly UTC rows.
- `wholesale_day_ahead_bids_2027.csv` (~62,400 rows, large messy CSV #2): 7 generating companies x 1,200 peak/shoulder hours European semicolon-delimited comma-decimal step offers plus ~2,400 superseded intraday revision amendments resolved by keeping the highest `submission_rev` per `(market_hour_id, participant_code, block_no)`, conforming cleanly to exact `60,000` active bid steps.
- `grid_asset_topology_2027.sqlite` (SQLite 3): relational tables `bess_installations` (5 rows), `substations_hv` (360 rows with coordinates, region, initial load, industrial share, voltage class), `base_lines_110kv` (875 rows with electrical reactance ohms), `coastal_landing_hubs` (6 Baltic hubs with landing capacity MW), `interconnection_queue_2024_2026` (72 candidate 220 kV trunk corridors with `lottery_status` `APPROVED`/`DEFERRED` and reactance ohms), and `generating_units` (7 operators, strategic indicator, block structure).
- `nodal_congestion_settlements_2027.jsonl` (4,320 JSONL lines: 360 substations x 12 monthly settlement legs summing/averaging exactly to 2024-to-2027 nodal congestion cost change `delta_c` in `PLN/kW-yr`).
- `hourly_market_clearing_2027.tsv` (1,200 rows: `market_hour_id`, `day_id`, `utc_timestamp`, `system_load_mw`, `clearing_price_pln_mwh`, `wind_index`, `strat_base_mw_north`, `strat_base_mw_west`).
- `gas_carbon_indices_2027.json` (150 peak-day TTF natural gas and EU-ETS carbon spot indices in PLN plus FY2028/29 forward curve).
- `regional_calendar_2027.csv` (365-day Europe/Warsaw CET/CEST calendar and DST transition reference).
- Three unlabelled non-adequacy Polish energy archives (proven deletable with zero change to any golden output): `silesia_mine_methane_chp_2027.tsv`, `carpathian_pumped_hydro_inflow_2027.xlsx` (normalized via `postprocess.py`, author `Marika Fiedoruk`), and `gdansk_lng_regasification_sendout_2027.csv`.

Never filed: Any mention of Pontryagin, KKT, complementary slackness, Keshavarz-Wang-Boyd, inverse QP, Borusyak-Hull, recentering, permutation simulation, counterfactual expected access `mu_i`, Hortacsu-Puller, residual-demand slope, markup inversion, GPV, golden figures (`180.80`, `110.33`, `153.95`, `1.772`, `333.52`, `1.952`, `DIAL_220MW`), data dictionaries/readmes/manifests, `TODO`/`FIXME`, or subjective statistical model-selection rules in `standard_wb_cap_2028.pdf` or any other file in `target/`.

Goldens: Three analyst-grade deliverables in `golden/` (and `golden.zip`) emitting every number from `generator/figures.json`: (1) `warta_baltyk_fy2028_adequacy_filing.json` carrying the statutory escalation dial `DIAL_220MW`, all three certified gate tiers and estimates, and conformed control totals; (2) `warta_baltyk_fy2028_adequacy_audit.xlsx` (normalized via `postprocess.py`) with purely domain-native tabs (`00_Adequacy_Filing`, `01_Feed_Conformation`, `02_BESS_Cycling_Wear`, `03_HV_Corridor_Credit`, `04_Thermal_Reserve_Cost`, `05_FY2028_Assumptions`), opening on a one-sentence executive call, live Excel formulas classifying each gate tier and computing `DIAL_MW`, and clean sensitivity summaries inside each engineering tab; (3) `warta_baltyk_capacity_conformation_etl.py` (v3.0.0 upgraded production script preserving the active 1-line latch and recomputing every certified estimate directly from `target/`).

Free: Polish substation/plant naming conventions beyond the eight `guard.py` personas (`Natasza Jop`, `Tobiasz Syroka`, `Nicole Wojtasiewicz`, `Fryderyk Aleksa`, `Marika Fiedoruk`, `Gaja Macek`, `Eryk Kaja`, `Albert Malon`), visual styling of the Word-exported PDF and Excel workbook, and authentic regional telemetry formatting in the three Polish distractors.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: BESS cycling degradation cost at 0.80 C discharge | hard | S1 | `MC80 = 180.80 PLN/MWh` (`TIER_2_MODERATE_WEAR`), `c2 = 110.33 PLN/MWh` | 25.0 |
| Independent step 2: Multi-hop 220 kV transmission lottery peaking credit | hard | S2 | `G_offset = 153.95 MW` (`TIER_2_MODERATE_CREDIT`), `abs(beta_grid) = 1.772 PLN/kW-yr` | 25.0 |
| Independent step 3: Strategic thermal reserve avoidable marginal cost | hard | S3 | `c_res = 333.52 PLN/MWh` (`TIER_2_STANDARD_STRIKE`), `HR_phys = 1.952 MWh_th/MWh_el` | 25.0 |

Pair test: Verified in `generator/core.py`: each step's two graded figures (`F1/F2`, `F3/F4`, `F5/F6`) depend strictly on its own disjoint operational archive and stay 100% unmoved when any other step's stumps are lost. Dropping S1 alone moves `GATE_A` to `366.42 PLN/MWh` (`TIER_3_HIGH_WEAR`) -> wrong call `(2, 1, 1)` = `DIAL_275MW` (`60/100`); dropping S2 alone moves `GATE_B` to `8.85 MW` (`TIER_1_LOW_CREDIT`) -> wrong call `(1, 0, 1)` = `DIAL_265MW` (`60/100`); dropping S3 alone moves `GATE_C` to `484.88 PLN/MWh` (`TIER_3_HIGH_STRIKE`) -> wrong call `(1, 1, 2)` = `DIAL_280MW` (`60/100`). Dropping any pair moves two gates and lands at `35/100`: `S1+S2` -> `(2, 0, 1)` `DIAL_320MW`; `S1+S3` -> `(2, 1, 2)` `DIAL_335MW`; `S2+S3` -> `(1, 0, 2)` `DIAL_325MW`; `S1+S2+S3` -> `(2, 0, 2)` `DIAL_380MW` (`10/100`).

Combine: The three independent gate tiers `(s_A, s_B, s_C)` in `{0, 1, 2}` map directly through the non-additive statutory escalation formula in `Standard WB-CAP-2028` Sec. 3.1: `DIAL_MW = 100 + 55*s_A + 45*(2 - s_B) + 20*(s_C^2)`. Golden `(1, 1, 1)` yields `100 + 55 + 45 + 20 = 220 MW` (`DIAL_220MW`). Because each gate's tier is classified independently before combining, no intermediate figure is carried across steps and Combine itself adds no extra graded points beyond the Recommendation (`15 pts`).

Points shape: Recommendation `15.0` pts, Step 1 `25.0` pts (`12.5` each for `MC80` and `c2`), Step 2 `25.0` pts (`12.5` each for `G_offset` and `|beta_grid|`), Step 3 `25.0` pts (`12.5` each for `c_res` and `HR_phys`), Instruction following & ETL conformation `10.0` pts (total `100.0`; steps total `75.0`, each `25.0` within `[20, 30]`, largest single item `12.5 < 20`). One hard step lost earns `60/100`; any two hard steps lost earn `35/100`; reflex route earns `10/100`.

## Alternative paths

Valid routes: All 41 defensible structural variants across three estimator families converge inside the certified bands and file `(TIER_2_MODERATE_WEAR, TIER_2_MODERATE_CREDIT, TIER_2_STANDARD_STRIKE)` -> `DIAL_220MW`: (1) Step 1 interior-arc Pontryagin KKT OLS (`180.80 PLN/MWh`, `c2 = 110.33`), capacity-weighted KKT WLS (`180.78`), Huber/LAD KKT (`180.50` to `180.72`), horizon caps `8h` to `36h` (`179.75` to `181.25`), and Keshavarz-Wang-Boyd (2011) convex KKT-residual bounded least-squares inverse QP (`180.89` to `181.55`); (2) Step 2 Borusyak-Hull counterfactual permutation recentering (`B = 600` to `1,500` draws) via OLS control function (`153.95 MW`, `|beta| = 1.772`), recentered 2SLS (`153.95` to `155.10 MW`), load-weighted WLS (`151.93 MW`), Huber/LAD (`154.60` to `158.15 MW`), polynomial `mu_i` controls (`154.05` to `155.85 MW`), and Borusyak-Hull plus full static graph controls (`162.00 MW`); (3) Step 3 Hortacsu-Puller multi-unit residual-demand slope inversion across Gaussian bandwidths `12` to `30 PLN/MWh` (`329.85` to `337.20 PLN/MWh`, `HR = 1.647` to `2.123`), Epanechnikov/Triangular kernels (`327.83` to `336.50 PLN/MWh`), Huber/near-clearing weighting (`332.90` to `334.45 PLN/MWh`), and wind-stratified rival resampling (`331.40` to `335.10 PLN/MWh`).

Wrong approaches: (1) Standard textbook pipeline without structural inversion (all-cycle BESS arbitrage spread OLS `366.42 PLN/MWh` -> `TIER_3_HIGH_WEAR`, rich all-graph-feature OLS `85.61 MW` at `R^2 = 0.845` -> `TIER_1_LOW_CREDIT`, and fuel-carbon offer regression `484.88 PLN/MWh` or single-unit Pay-As-Bid GPV `461.88 PLN/MWh` -> `TIER_3_HIGH_STRIKE`) files `DIAL_380MW`; ruled out by three data checks: forward BESS dispatch replay `R^2` drops from `0.9836` to `0.7730`, Step 2 residuals retain `t = 4.86` correlation with permutation expected exposure `mu_i` (direct OLS `t = 12.12`), and Step 3 focal-block estimated costs shift by `117.01` to `120.82 PLN/MWh` across sister-outage/wind regimes versus `1.89 PLN/MWh` under Hortacsu-Puller inversion. (2) Heuristic cutoff / over-correction pipeline (5th-percentile BESS daily spread `140.87 PLN/MWh` -> `TIER_1`, non-incident substation subsetting `6.85 MW` -> `TIER_1`, and linear inframarginal-MW extrapolation `257.40 PLN/MWh` -> `TIER_1`) files `DIAL_190MW`; ruled out by forward dispatch replay `R^2 = 0.7390`, persistent expected-exposure bias, and physically impossible negative-slope heat-rate distortion (`6.948 MWh_th/MWh_el`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed Calendar-2027 counts (`43,800` BESS hourly rows, `360` HV substations / `72` candidate lines with `18` approved, `60,000` active wholesale bids across `1,200` hours) | assembly-reconciliation | `standard_wb_cap_2028.pdf` Sec. 1.2 and legacy ETL v2.3.0 | exact (`43,800 / 360 / 60,000`) | method shortcut: skips kW/MW scaling, Europe/Warsaw DST resolution, heartbeat removal, or intraday `submission_rev` supersession | - | Instruction following (10 pts) |
| R2 | BESS fleet marginal cycling-degradation cost at `0.80 C` discharge and mid-band SoC `MC80 = 180.80 PLN/MWh` (`TIER_2_MODERATE_WEAR`) | modeling | 43,800 conformed hourly BESS records and `wb_fy2028_capacity_plan.xlsx` | `175.30 to 186.30 PLN/MWh` (`±3%` floor and converged KWB) | self-confirming check: takes realized daily arbitrage spread (`303.21`) or all-cycle OLS (`366.42`, `TIER_3`) without isolating interior KKT arcs free of SoC scarcity rents | R1 | Step 1 result, Ask 1 (12.5 pts) |
| R3 | BESS quadratic C-rate stress slope `c2 = 110.33 PLN/MWh` | modeling | Pontryagin interior-arc KKT and KWB convex KKT inverse QP on conformed BESS trajectories | `104.50 to 114.50 PLN/MWh` | method shortcut: estimates `c2 = 0.00` (flat spread), `418.37` (all-cycle OLS), or `189.95` (interior-power-only ignoring SoC boundary hits and `c3`) | R1 | Step 1 result, Ask 1 (12.5 pts) |
| R4 | FY2028/29 Grid-Access Peaking-Capacity Offset `G_offset = 153.95 MW` (`TIER_2_MODERATE_CREDIT`) | causal-reasoning | 360 HV substations, 875 base 110 kV lines, 6 Baltic hubs, 72 candidate 220 kV lines (`18` approved), and `wb_fy2028_capacity_plan.xlsx` | `115.00 to 164.50 MW` (admitting `B=600` seeds and canonical BH 2SLS across seeds) | dismissed own evidence: relies on exogenous-lottery OLS (`8.85 MW`, `R^2 = 0.509`) or rich static graph-control OLS (`85.61 MW`, `R^2 = 0.845`, `TIER_1`) without permutation recentering | R1 | Step 2 result, Ask 2 (12.5 pts) |
| R5 | Causal nodal congestion relief `abs(beta_grid) = 1.772 PLN/kW-yr` | causal-reasoning | Borusyak-Hull (2023) counterfactual permutation recentering (`B = 1,500` 18-of-72 graph draws) | `1.324 to 1.894 PLN/kW-yr` | method shortcut: takes raw lottery slope (`0.102`), all-graph-feature OLS (`0.986`), or linear endpoint scaling `(18/72)*dZ_all72` (`0.997`) | R1 | Step 2 result, Ask 2 (12.5 pts) |
| R6 | Designated strategic thermal reserve FY2028/29 avoidable short-run marginal cost `c_res = 333.52 PLN/MWh` (`TIER_2_STANDARD_STRIKE`) | decomposition-attribution | 60,000 active multi-firm bids, 1,200 hourly clearing records, daily TTF/EU-ETS indices, and FY2028/29 forwards | `318.90 to 343.50 PLN/MWh` (`±3%` floor and step/support variants) | first story: regresses raw strategic offers on gas and carbon (`484.88`, `TIER_3`), runs single-unit GPV (`461.88`, `TIER_3`), or extrapolates linear `S_g` (`257.40`, `TIER_1`) | R1 | Step 3 result, Ask 3 (12.5 pts) |
| R7 | Strategic thermal reserve physical heat rate `HR_phys = 1.952 MWh_th/MWh_el` | decomposition-attribution | Hortacsu-Puller (2008) multi-unit uniform-price residual-demand slope inversion across 7 firms | `1.410 to 2.330 MWh_th/MWh_el` | method shortcut: absorbs gas-correlated wind/markup variation into physical heat rate under offer OLS (`7.376`), single-unit GPV (`7.633`), or outage slicing (`3.509`) | R1 | Step 3 result, Ask 3 (12.5 pts) |
| R8 | FY2028/29 Multi-Gate Adequacy Profile (`TIER_2_MODERATE_WEAR`, `TIER_2_MODERATE_CREDIT`, `TIER_2_STANDARD_STRIKE`) and statutory Firm Reserve Escalation Dial `DIAL_220MW` | synthesis | `standard_wb_cap_2028.pdf` Sec. 3.1 band cutoffs and dial equation `100 + 55*s_A + 45*(2 - s_B) + 20*s_C^2` | exact (`DIAL_220MW`, tiers `(1, 1, 1)`) | unfinished chain: feeds uncalibrated textbook gate tiers into the escalation dial and files `DIAL_380MW` or `DIAL_190MW` | R2, R4, R6 | Final Recommendation (15 pts) |

Carry-forward: Step 1 owns `R2` (`MC80`) and `R3` (`c2`), moved only by `S1`; Step 2 owns `R4` (`G_offset`) and `R5` (`|beta_grid|`), moved only by `S2`; Step 3 owns `R6` (`c_res`) and `R7` (`HR_phys`), moved only by `S3`; `R1` is the ETL conformation foundation (`10 pts` IF); `R8` (`DIAL_220MW`, `15 pts` REC) is the synthesis of all three independent gate tiers and moves whenever any single hard step is lost.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed Calendar-2027 operational counts | Missed | Right | Right |
| R2 BESS marginal cycling-degradation cost MC80 | Missed | Missed | Right |
| R3 BESS quadratic C-rate stress slope c2 | Missed | Missed | Right |
| R4 FY2028/29 Grid-Access Peaking-Capacity Offset | Missed | Missed | Right |
| R5 Causal nodal congestion relief abs(beta_grid) | Missed | Missed | Right |
| R6 Strategic thermal reserve avoidable cost c_res | Missed | Missed | Right |
| R7 Strategic thermal reserve physical heat rate HR_phys | Missed | Missed | Right |
| R8 FY2028/29 Multi-Gate Profile and DIAL_220MW | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Removing binding SoC boundary dual rents and cumulative SoC-deviation co-state drift from BESS dispatch trajectories recovers the true cycling wear; rescues 2 of 8 results (`R2` and `R3` at most, leaving `R4` through `R8` wrong).
Pair estimate: 10 (careful but hurried / reflex route scores `10.0/100` on v6 rubric; even if a stronger frontier run cracks any 1 of the 3 hard steps it scores `35.0/100`, strictly under the `45` target and `50` bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | BESS SCADA telemetry unit scaling and keep-alive frames | Raw `power_val` mixed kW/MW and `HEARTBEAT` rows vs conformed MW hourly dispatch | Scale `kW` rows by `1/1000`, drop `HEARTBEAT` frames (`43,800` exact hourly UTC rows) | `standard_wb_cap_2028.pdf` Sec. 1.2 and legacy ETL v2.3.0 (`warta_baltyk_capacity_conformation_etl.py`) |
| SF2 | Europe/Warsaw CET/CEST DST wall-clock timestamps | Naive local timestamp sorting vs explicit UTC-offset alignment across March/October DST shifts | Convert local timestamps with explicit CET/CEST offset to exact 8,760 hourly UTC index per BESS | `standard_wb_cap_2028.pdf` Sec. 1.2, `regional_calendar_2027.csv`, and active ETL latch |
| SF3 | Intraday wholesale bid revision supersession and European decimal format | Retain all 62,400 raw rows or earliest revision vs highest `submission_rev` per `(market_hour_id, participant_code, block_no)` | Parse semicolon/comma decimals and keep latest `submission_rev` (`60,000` active bid steps) | `standard_wb_cap_2028.pdf` Sec. 1.2 and active ETL latch (`ENFORCE_REVISION_DST_BOUNDARY_LATCH`) |
| SF4 | BESS cycling cost operating point (`0.80 C`, mid-band SoC) | Average realized arbitrage spread across all hours vs marginal cycling wear at `0.80 C` discharge and `50%` SoC | Evaluate `MC(0.80) = c1 + 0.80*c2` at `SoC = 0.50*E_max` (`180.80 PLN/MWh`) | `standard_wb_cap_2028.pdf` Sec. 2.1 and `wb_fy2028_capacity_plan.xlsx` (`BESS_Storage_Specs`) |
| SF5 | BESS interior-arc KKT estimator vs Keshavarz-Wang-Boyd inverse QP | Direct interior-arc KKT OLS/WLS/Huber/LAD (`h = 8..36`) vs full convex KKT-residual bounded least squares (KWB) | Same call (`TIER_2_MODERATE_WEAR`, `DIAL_220MW`) | All 13 KKT/KWB variants span `179.75 to 181.55 PLN/MWh` (`1.05` spread; same call) |
| SF6 | BESS round-trip efficiency placement in intertemporal spread | Gross price difference `p_d - p_c` vs efficiency-adjusted `p_d - p_c / (eta_c * eta_d)` (`eta_c = eta_d = 0.94`) | Efficiency-adjusted `p_d - p_c / (0.94 * 0.94)` from physical energy conservation `s_t = s_{t-1} + eta_c u_c - u_d / eta_d` | `standard_wb_cap_2028.pdf` Sec. 2.1 and `grid_asset_topology_2027.sqlite` (`bess_installations`) |
| SF7 | HV transmission coastal access index functional form | Linear inverse distance vs statutory electrical-reactance gravity `Z_i(g) = sum_c M_c / (1 + (d_{G(g)}(i,c)/40)^2)` | Statutory shortest-reactance gravity index with `D0 = 40.0 ohm` and `dZ_i = Z_i(g) - Z_i(0)` | `standard_wb_cap_2028.pdf` Sec. 2.2 and `wb_fy2028_capacity_plan.xlsx` (`FY2028_Grid_Access_Plan`) |
| SF8 | Borusyak-Hull permutation recentering estimator and draw count | OLS control function vs recentered 2SLS, WLS, Huber, LAD, polynomial `mu_i`, `B = 600..1,500` draws | Same call (`TIER_2_MODERATE_CREDIT`, `DIAL_220MW`) | All 13 Borusyak-Hull variants span `151.93 to 162.00 MW` (`8.05` spread; same call) |
| SF9 | FY2028/29 peaking-capacity offset scaling | Marginal unit relief `|beta_grid|` alone vs aggregate FY2028/29 offset `|beta_grid| * sum(dz_2028) / 180.0` | `G_offset = |beta_grid| * 15,634.0 / 180.0 = 153.95 MW` | `standard_wb_cap_2028.pdf` Sec. 2.2 and `wb_fy2028_capacity_plan.xlsx` (`FY2028_Grid_Access_Plan`) |
| SF10 | Designated strategic thermal reserve scope and forward evaluation point | All 7 wholesale participants or fringe CHP (`GEN-RIV3`) vs designated strategic units (`GEN-NORTH`, `GEN-WEST`) at `GAS=108`, `CO2=240`, `Q_REF=0.75` | Designated strategic units evaluated at filed FY2028/29 forwards (`333.52 PLN/MWh`, `HR = 1.952`) | `standard_wb_cap_2028.pdf` Sec. 2.3, `wb_fy2028_capacity_plan.xlsx` (`FY2028_Thermal_Forwards`), and SQLite `generating_units` |
| SF11 | Hortacsu-Puller residual-demand kernel, bandwidth, and resampling | Gaussian `h = 12..30`, Epanechnikov/Triangular kernels, Huber/near-clearing weights, wind-stratified rival resampling | Same call (`TIER_2_STANDARD_STRIKE`, `DIAL_220MW`) | All 13 Hortacsu-Puller variants span `327.83 to 337.20 PLN/MWh` (`5.69` spread; same call) |
| SF12 | Gate band inclusivity and statutory escalation dial combination | Open vs half-open `[lower, upper)` band edges; linear vs quadratic `s_C^2` dial term | Inclusive lower bound (`[145,215)`, `[110,190)`, `[295,375)`) and `100 + 55*s_A + 45*(2 - s_B) + 20*s_C^2 = DIAL_220MW` | `standard_wb_cap_2028.pdf` Sec. 3.1 and `wb_fy2028_capacity_plan.xlsx` (`Statutory_Gate_Bands`); every golden and variant figure clears all edges by `>= 27` units |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| BESS capacities (`E_max`, `P_max`), efficiencies (`eta_c`, `eta_d`), mid-band SoC (`0.50`), rated reserve duty (`0.80 C`) | `40/50/60/48/56 MWh`, `E_max/4 MW`, `0.94`, `0.50`, `0.80 C` | `standard_wb_cap_2028.pdf` Sec. 2.1, `wb_fy2028_capacity_plan.xlsx` (`BESS_Storage_Specs`), and `grid_asset_topology_2027.sqlite` (`bess_installations`) |
| Gate A (`GATE_A_BESS_WEAR`) tier thresholds | `< 145.0` `TIER_1_LOW_WEAR`, `[145.0, 215.0)` `TIER_2_MODERATE_WEAR`, `>= 215.0` `TIER_3_HIGH_WEAR` | `standard_wb_cap_2028.pdf` Sec. 3.1 and `wb_fy2028_capacity_plan.xlsx` (`Statutory_Gate_Bands`) |
| HV electrical reactance scale (`D0_OHM`), avoided peaker annuity (`PEAKER_AVOIDED`), lottery award quota (`18 of 72`), aggregate FY2028/29 planned grid access increment (`sum dz_2028`) | `40.0 ohm`, `180.0 PLN/kW-yr`, `18 / 72`, `15,634.0` access units | `standard_wb_cap_2028.pdf` Sec. 2.2, `wb_fy2028_capacity_plan.xlsx` (`FY2028_Grid_Access_Plan`), and `grid_asset_topology_2027.sqlite` (`interconnection_queue_2024_2026`) |
| Gate B (`GATE_B_GRID_CREDIT`) tier thresholds | `< 110.0` `TIER_1_LOW_CREDIT`, `[110.0, 190.0)` `TIER_2_MODERATE_CREDIT`, `>= 190.0` `TIER_3_HIGH_CREDIT` | `standard_wb_cap_2028.pdf` Sec. 3.1 and `wb_fy2028_capacity_plan.xlsx` (`Statutory_Gate_Bands`) |
| FY2028/29 forward TTF gas (`GAS_FWD_2028`), EU-ETS carbon (`CO2_FWD_2028`), rated reserve dispatch factor (`Q_REF`), strategic roster (`GEN-NORTH`, `GEN-WEST`) | `108.0 PLN/MWh_th`, `240.0 PLN/tCO2`, `0.75`, 2 operators | `standard_wb_cap_2028.pdf` Sec. 2.3, `wb_fy2028_capacity_plan.xlsx` (`FY2028_Thermal_Forwards`), `gas_carbon_indices_2027.json`, and `grid_asset_topology_2027.sqlite` (`generating_units`) |
| Gate C (`GATE_C_RESERVE_STRIKE`) tier thresholds | `< 295.0` `TIER_1_LOW_STRIKE`, `[295.0, 375.0)` `TIER_2_STANDARD_STRIKE`, `>= 375.0` `TIER_3_HIGH_STRIKE` | `standard_wb_cap_2028.pdf` Sec. 3.1 and `wb_fy2028_capacity_plan.xlsx` (`Statutory_Gate_Bands`) |
| Statutory Firm Reserve Escalation Dial equation | `DIAL_MW = 100 + 55*s_A + 45*(2 - s_B) + 20*(s_C^2)` (`s in {0,1,2}`) | `standard_wb_cap_2028.pdf` Sec. 3.1 and `wb_fy2028_capacity_plan.xlsx` (`Statutory_Gate_Bands`) |
| Step 1 BESS degradation parameters (`MC80`, `c2`) | `180.80 PLN/MWh`, `110.33 PLN/MWh` | Measured from conformed BESS dispatch across 13-variant KKT/KWB family (spread `1.05 PLN/MWh` on `MC80`, `[179.75, 181.55]`; `[106.64, 112.92]` on `c2`) |
| Step 2 HV corridor peaking credit (`G_offset`, `abs(beta_grid)`) | `153.95 MW`, `1.772 PLN/kW-yr` | Measured from conformed HV grid & lottery across 13-variant Borusyak-Hull family (spread `8.05 MW` on `G_offset`, `[151.93, 162.00]`; `[1.749, 1.865]` on `abs(beta_grid)`) |
| Step 3 Strategic thermal avoidable cost (`c_res`, `HR_phys`) | `333.52 PLN/MWh`, `1.952 MWh_th/MWh_el` | Measured from conformed 60,000-bid wholesale stack across 13-variant Hortacsu-Puller family (spread `5.69 PLN/MWh` on `c_res`, `[327.83, 337.20]`; `[1.647, 2.123]` on `HR_phys`) |

Variant battery: 41 variants across all three modelled transports (14 Step-1 KKT/KWB variants varying horizon `8..36h`, capacity weighting, Huber/LAD, interior tolerances, discharge-discharge arcs, quadratic C-rate, and 2 Keshavarz-Wang-Boyd convex KKT-residual seeds; 14 Step-2 Borusyak-Hull variants varying OLS control function, recentered 2SLS, load WLS, base/quadratic/cubic `mu_i` controls, Huber/LAD, full static graph controls, and 4 independent random-permutation seeds `B = 600..1,500`; 13 Step-3 Hortacsu-Puller variants varying Gaussian bandwidth `12..30`, Epanechnikov/Triangular kernels, Huber/near-clearing weighting, and 2 wind-stratified rival resampling seeds), all filing one answer (`DIAL_220MW`, `TIER_2_MODERATE_WEAR` / `TIER_2_MODERATE_CREDIT` / `TIER_2_STANDARD_STRIKE`).

## Tried and rejected

- v2 (Aotearoa Distributed Flex): Dawid-Skene EM + ADMS switching hold + log-log drift solved cleanly by platform Response 1 (100/100; logged as R202-R204) -> retired and re-rooted.
- v3/v4 (Torrens Valley ULR): Hawkes + Lomb-Scargle + Rainflow / Vanmarcke OU + Burer-Monteiro solved cleanly by platform Response 1 (100/100; logged as R211-R213) -> retired and re-rooted.
- v5/v6 (Nordfjord Pumped Storage): 2SLS + GPV auction + Rust DDC solved cleanly by platform Response 1 (100/100) -> retired and re-rooted.
- v7-v10 (IberRed Meseta Norte): continuous-time OU + UC-UR Kalman MLE + SVJ/SV-HMM + Maddala-Nelson failed holistic robustness or cracked via JAX Kalman/SV when PDF carried model-selection gates -> retired and re-rooted.
- v11 (Mittelland Netzwerke AG): 3-way CP/PARAFAC + Kleven-Waseem 500 kW notch + non-homogeneous `M_t/G/inf` outage tail did not stump platform Response 1 -> wiped completely and freshly re-rooted to v12 (Warta-Baltyk Sieci S.A., Poland, PLN).
- v12 abandoned candidate (KSS 2020 bipartite leave-out variance): immediately rejected via `guard.py slots` because `ag_task2` (SUBMITTED) already uses KSS limited-mobility bias.
- v12 abandoned geographies (Finland / Pohjanmaa; Japan): Finland rejected via `guard.py slots` (`task22` lineage); Japan rejected because Faker `ja_JP` outputs kanji incompatible with ASCII persona checks -> switched to Poland (`pl_PL`, pure ASCII names, zero slot hits).
- v12 abandoned Step 2 point-generator N-1 topology: static `sum_all + max_all` absorbed too much expected exposure (`rigorous` landed inside golden band) -> upgraded to true Borusyak-Hull (2023) multi-hop 18-of-72 220 kV transmission-line shortest-reactance graph where `rigorous` (`R^2 = 0.845`) collapses to `85.61 MW` (`TIER_1`, `0%` kept).
- v12 abandoned Step 1 noisy forward bilevel Nelder-Mead IQP: suffered attenuation on noisy `p_obs` and slow convergence -> replaced with exact Keshavarz-Wang-Boyd (2011) convex KKT-residual bounded least-squares inverse QP (`lsq_linear`), shrinking Step 1 family spread to `1.05 PLN/MWh`.

## Draw

Analysis type: etl
Answer shape: defined metric
Weight: hard-to-measure
Data-native sentence: Setting Warta-Baltyk Sieci S.A.'s FY2028/29 firm reserve escalation dial and three-gate adequacy profile requires upgrading its legacy conformation pipeline across three mathematically identified structural inference streams (exact Pontryagin KKT and Keshavarz-Wang-Boyd inverse convex QP BESS cycling degradation, Borusyak-Hull counterfactual graph-lottery permutation recentering on multi-hop 220 kV corridor additions, and Hortacsu-Puller multi-unit uniform-price wholesale auction residual-demand slope inversion).
People: Natasza Jop, Tobiasz Syroka, Nicole Wojtasiewicz, Fryderyk Aleksa, Marika Fiedoruk, Gaja Macek, Eryk Kaja, Albert Malon.

## Deep reasoning

Task type: distribution-losses-energy-balance
Depth level: 5 (three disjoint Level 5 virgin mathematical theorems across three independent hard steps, each silent on the outside with high-R^2 textbook shortcuts and 0% coded 1-fact catch retention)
Domain test: Polish 50 Hz transmission and generation adequacy engineering for Warta-Baltyk Sieci S.A. (Pomerania and Wielkopolska, PLN): intertemporal lithium-ion BESS state-of-charge/C-rate optimal dispatch under day-ahead prices, meshed 110/220 kV Baltic offshore-wind shortest-reactance multi-hop expansion corridors, and multi-unit uniform-price thermal reserve wholesale bid-stack shading against rival gas/wind/CHP stacks.
Swap: Replacing 50 Hz BESS energy conservation, electrical-reactance shortest-path transmission corridors, and uniform-price merit-order thermal bid stacks with retail or healthcare nouns destroys every physical optimization, Dijkstra reactance gravity, and residual-demand best-response equation.
Where the weight sits: Hard-to-measure structural estimation across three independent adequacy gates feeding a non-additive statutory escalation dial (`DIAL_MW = 100 + 55*s_A + 45*(2 - s_B) + 20*s_C^2`), where each gate carries `25 pts` and two missed hard steps cap any run at `35/100`.
Layer 1: Multi-format Polish regional power archive (8 formats, 13 usable files, two large messy CSVs of 45,120 and 62,400 rows, SQLite grid topology, JSONL nodal congestion settlements, TSV market clearing, JSON gas/carbon indices, multi-sheet Excel plan, Word-exported PDF standard, 3 Polish energy distractors) plus a 1,813-line pure-stdlib legacy Python ETL with an active 1-line revision/DST boundary latch.
Not one thing: Three completely disjoint, non-additive analytical theorems on three separate asset archives; fixing any one stump alone leaves the other two gates wrong and caps v6 score at `35/100`.
One-fact test: All three coded 1-fact catch checks in `core.py` (interior-power-only BESS slicing `283.69`, linear endpoint grid scaling `86.56`, sister-outage thermal slicing `398.81`) keep `0%` of their step's credit and still file wrong calls, leaving 4 dependent modeling steps per subsystem.
Not semantics: Every statutory definition, operating point (`0.80 C`, `50%` SoC, `D0 = 40 ohm`, `180 PLN/kW-yr`, `GAS = 108`, `CO2 = 240`, `Q_REF = 0.75`), band cutoff, and dial equation is pinned explicitly in `standard_wb_cap_2028.pdf` and `wb_fy2028_capacity_plan.xlsx`; zero semantic forks remain open (`SF1-SF12`).
Not rule application: Reading every word of `standard_wb_cap_2028.pdf` and applying the band/dial rules literally still leaves all three structural quantities unidentified until inverse convex QP, counterfactual permutation recentering, and residual-demand slope inversion are executed.
Estimand: Three literal physical/causal quantities: (1) BESS marginal cycling-degradation cost at `0.80 C` discharge and mid-band SoC (`PLN/MWh`); (2) FY2028/29 peaking-capacity offset (`MW`) from causal nodal congestion relief per clean-corridor access unit; (3) designated strategic thermal reserve units' FY2028/29 physical avoidable short-run marginal cost (`PLN/MWh`).
No decoy: Zero planted traps, fake notes, corrupted summaries, or editorial red herrings; all three distractors are legitimate non-adequacy Polish energy records cleanly outside the statutory scope.
No replay: Standard textbook replays (`R^2 = 0.845` all-graph-feature OLS, daily BESS spread, all-cycle OLS, gas/carbon offer OLS, single-unit GPV) all pass routine surface diagnostics yet miss every gate and score `10/100`.
Pinned: All 41 defensible variants across 3 estimator families sit tightly within their bands and clear every policy cutoff by `>= 27` units, filing one unique answer `DIAL_220MW`.
Run forecast: Careful runs fail via deep analytical failure classes: self-confirming check (`L28`) and method shortcut (`L08`) on Step 1 BESS spreads; dismissed own evidence (`L01`) and method shortcut (`L08`) on Step 2 exogenous-lottery / static-graph OLS; first story (`L26`) and method shortcut (`L08`) on Step 3 fuel-carbon offer OLS / single-unit GPV; and unfinished chain (`L11`) on the synthesis dial.
Strategy label: Virgin Level 5 structural identification trio (inverse convex QP KKT + Borusyak-Hull multi-hop graph permutation recentering + Hortacsu-Puller multi-unit uniform-price auction inversion; zero overlap with any retired or overused strategy).
Lesson: Three virgin lessons registered in `skeleton_vocab.json`: `inverse_convex_qp_bess_kkt_degradation`, `recentered_multihop_transmission_lottery_exposure`, and `multi_unit_uniform_auction_residual_demand_inversion`.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Binding SoC/power scarcity dual rents and cumulative mid-band SoC holding-cost co-state drift in BESS dispatch | Real lithium-ion intertemporal arbitrage optimization physics | No (all 5 BESS installations across all 8,760 hours) | Forward optimal-dispatch replay (`R^2 = 0.7730` vs `0.9836`) and divergence between interior-SoC vs boundary-touching arcs | 4-step Pontryagin KKT interior-arc / Keshavarz-Wang-Boyd convex KKT inverse QP modeling | PASS |
| Unobserved multi-corridor electrification pressure correlated with nonlinear multi-hop expected lottery access `mu_i` | Real regional transmission network growth and permitting geography | No (all 360 HV substations across all 4 regional quadrants) | Residualized balance check (`t = 12.12` direct, `t = 4.86` all-graph OLS vs `0.00` recentered) across serial vs parallel 220 kV chains | 4-step Borusyak-Hull (2023) counterfactual 18-of-72 graph-permutation recentering modeling | PASS |
| Endogenous multi-unit uniform-price market-power markups scaling with inframarginal supply over rivals' residual-demand slope | Real wholesale electricity auction oligopoly equilibrium | No (all 1,200 peak/shoulder hours across both strategic operators and all 5 offer blocks) | Focal-block cost shift (`117.01` to `120.82 PLN/MWh` vs `1.89 PLN/MWh`) across sister-unit outage and rival-wind regimes | 4-step Hortacsu-Puller (2008) multi-firm residual-demand kernel slope inversion and forward projection modeling | PASS |

## Data provenance

Source: Generated process-simulated Polish regional transmission and generation adequacy records (`Warta-Baltyk Sieci S.A.`, Pomerania and Wielkopolska, Calendar-2027), documented in `metadata.json` with license `CC0-1.0`.
Behaves like the real thing: Exact interior-point primal-dual convex QP BESS dispatch under realistic seasonal/diurnal/synoptic Polish TGE prices with `8.5 PLN/MWh` forecast/measurement noise; meshed 360-node 110 kV regional reactance grid with 6 Baltic coastal landing hubs and 72 realistic north-south 220 kV trunk corridor candidates (`18` uniformly permitted); and 7-firm 60,000-bid Nash best-response uniform-price day-ahead auctions driven by correlated AR(1) TTF natural gas, EU-ETS carbon, Baltic wind states, and scheduled thermal maintenance outages.
Genuine patterns: (1) diurnal solar midday dips, winter evening spikes, and 4-hour BESS charge/discharge cycles touching upper/lower SoC limits; (2) serial north-south coastal trunk chains vs redundant parallel mesh corridors creating distinct multi-hop electrical access profiles; (3) negative wind-gas correlation and seasonal thermal maintenance windows across 150 peak market days; (4) realistic non-strategic fringe CHP (`GEN-RIV3`) operating at lower heat rate alongside strategic thermal portfolios (`GEN-NORTH`, `GEN-WEST`); (5) regional load and industrial-share congestion gradients across Pomerania and Wielkopolska.
Problems by process: Mixed `kW`/`MW` SCADA unit codes and telemetry keep-alive `HEARTBEAT` frames in the BESS export, Europe/Warsaw CET/CEST DST spring/autumn wall-clock transitions, European semicolon/comma-decimal wholesale bid exports with intraday `submission_rev` supersession amendments, relational SQLite asset/topology lookups, monthly JSONL nodal settlement disaggregation, and three unlabelled Polish energy sector archives outside the adequacy scope.
Breadth: 13 usable files across 8 formats (`csv`, `json`, `jsonl`, `pdf`, `py`, `sqlite`, `tsv`, `xlsx`), including two large messy CSVs (`45,120` and `62,400` rows), a 1,813-line legacy pure-stdlib Python ETL with an active 1-line latch, and three unlabelled Polish energy distractors.

## Template check

Chain signature: `assembly-reconciliation`, `modeling`, `causal-reasoning`, `decomposition-attribution`, `synthesis`.
Question form: `what` (second-sentence opener: `planners`; deliverables: `json+py+xlsx`).
Nearest build: `ag_task14` prior lineage (`0.07` driver similarity; `PASS` on both `skeleton.py check` and `guard.py check` with `0 BLOCK` and `0 WARN`). Uses virgin `multigate_banded_rule_profile` (`0` other builds) + `reconciled_record_or_table`, three virgin mathematical theorems, custom domain-hygiene ETL texture (`0` boilerplate cleaning tells), and purely domain-native workbook tabs.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: All 5 Warta-Baltyk utility-scale BESS installations, all 360 regional HV substations, and both designated strategic thermal reserve operators (`GEN-NORTH`, `GEN-WEST`) in `standard_wb_cap_2028.pdf` Sec. 1.1; C1 excludes 3 non-adequacy Polish archives (`silesia_mine_methane_chp_2027.tsv`, `carpathian_pumped_hydro_inflow_2027.xlsx`, `gdansk_lng_regasification_sendout_2027.csv`). |
| 2 | Unit of account: `PLN/MWh` for `MC80`, `c2`, and `c_res`; `MW` for `G_offset` and `DIAL_MW`; `PLN/kW-yr` for `|beta_grid|`; `MWh_th/MWh_el` for `HR_phys`; C4 pinned by prompt and `standard_wb_cap_2028.pdf` Sec. 2-3. |
| 3 | Attribution window: Calendar-2027 closed operational archives (`2027-01-01` to `2027-12-31` UTC) certifying FY2028/29 (`2028-07-01` to `2029-06-30`); C1 no records outside Calendar-2027. |
| 4 | As-of dating: `2028-04-12`, filed in `standard_wb_cap_2028.pdf` header and `metadata.json`; C1 every pack file timestamp `<= 2028-04-12`. |
| 5 | Version basis: Latest `submission_rev` per `(market_hour_id, participant_code, block_no)` for wholesale bids; active `DISPATCH` frames (excluding `HEARTBEAT`) for BESS SCADA; C4 pinned in `standard_wb_cap_2028.pdf` Sec. 1.2 and legacy ETL v2.3.0. |
| 6 | Denominator: Exact `8,760` UTC hours per BESS (`43,800` total across 5 installations), `360` HV substations (`18` of `72` candidate 220 kV lines approved), `1,200` peak/shoulder market hours (`60,000` active bids across 7 operators); C4 pinned in `standard_wb_cap_2028.pdf` Sec. 1.2. |
| 7 | Weighting: Equal hourly/arc weight (with capacity-weighted WLS verified inside `1.05` spread) for Step 1; equal substation weight (with load-weighted WLS verified inside `8.05` spread) for Step 2; equal active bid-step weight (with near-clearing weight verified inside `5.69` spread) for Step 3; C1 all weighting variants file identical tiers and `DIAL_220MW`. |
| 8 | Window length: Full Calendar-2027 12-month cycle (`365` days, `8,760` hours, `150` peak market days / `1,200` hours); C1 no partial-year subset licensed. |
| 9 | Boundary inclusivity: Half-open statutory tiers `[145.0, 215.0)`, `[110.0, 190.0)`, `[295.0, 375.0)`; C1 all golden and 39 variant values sit `>= 27` units clear of every cutoff. |
| 10 | Rounding path: Full IEEE-754 float64 throughout estimation and projection, rounded only on display (`2` dp for `MC80`, `c2`, `G_offset`, `c_res`; `3` dp for `|beta_grid|`, `HR_phys`; exact integer `MW` for `DIAL_220MW`); C1 intermediate 4-decimal rounding yields identical tiers and dial. |
| 11 | Tie-break: No ranking tie exists; each gate maps deterministically into an ordered tier `{0, 1, 2}` and enters `100 + 55*s_A + 45*(2 - s_B) + 20*s_C^2`. |
| 12 | Maturity and censoring: Calendar-2027 archives and 2024-to-2026 permitting lottery awards are 100% closed and mature at `2028-04-12`; C1 zero incomplete periods. |
| 13 | Order of operations: Conformation ETL (unit scaling, CET/CEST UTC normalization, heartbeat filter, revision supersession, SQLite/JSONL joins) precedes structural estimation, which precedes gate classification and statutory dial computation; C4 pinned in `standard_wb_cap_2028.pdf` Sec. 1-3. |
| 14 | Row order: Every estimator keys on `(bess_id, utc_hour)`, `substation_id`, or `(market_hour_id, participant_code, block_no)`; C1 invariant to input row order. |
| 15 | Duplicate resolution: BESS `HEARTBEAT` frames stripped before hourly indexing; wholesale intraday bid amendments resolved by keeping maximum `submission_rev`; C4 pinned in `standard_wb_cap_2028.pdf` Sec. 1.2 and active ETL latch. |
| 16 | Identity normalisation: BESS IDs (`BESS-01..05`), substation IDs (`SUB-001..360`), corridor IDs (`LINE-220-001..072`), and participant codes (`GEN-NORTH`, `GEN-WEST`, `GEN-RIV1..5`) join 100% via SQLite primary keys; C4 asserted zero orphan joins. |
| 17 | Netting against gross: Three adequacy gates are evaluated independently without cross-gate netting before applying `DIAL_MW = 100 + 55*s_A + 45*(2 - s_B) + 20*s_C^2`; C4 pinned in `standard_wb_cap_2028.pdf` Sec. 3.1. |
| 18 | Dimensional units: BESS power conformed to `MW` and energy to `MWh`, reactance to `ohm`, nodal congestion change to `PLN/kW-yr`, wholesale offers to `PLN/MWh`, TTF gas to `PLN/MWh_th`, EU-ETS carbon to `PLN/tCO2`; C4 explicit unit columns and standard tables. |
| 19 | Code and status semantics: `HEARTBEAT` vs `DISPATCH` telemetry status, `APPROVED` vs `DEFERRED` permitting lottery status, and `STRATEGIC` vs `RIVAL` operator class are documented operational fields in SQLite and `standard_wb_cap_2028.pdf` Sec. 1-2. |
| 20 | Integerisation: Continuous physical MW, MWh, ohms, and PLN/MWh carried in float64; `DIAL_MW` is an exact integer by statutory formula (`220 MW`). |
| 21 | Clause scope: Each adequacy gate governs its own named asset scope (`BESS installations`, `HV substations`, `designated strategic thermal reserve units`) under `standard_wb_cap_2028.pdf` Sec. 2.1-2.3. |
| 22 | Forward window contents: All FY2028/29 exogenous parameters (`RATED_CRATE=0.80`, `dz_2028`, `PEAKER_AVOIDED=180.0`, `GAS_FWD_2028=108.0`, `CO2_FWD_2028=240.0`, `Q_REF_RESERVE=0.75`, statutory bands, and dial formula) are filed in `wb_fy2028_capacity_plan.xlsx` and `standard_wb_cap_2028.pdf`; C4 zero unfiled forward assumptions. |

## Literal reader

Executing `prompt.txt` together with `standard_wb_cap_2028.pdf`, `wb_fy2028_capacity_plan.xlsx`, and `warta_baltyk_capacity_conformation_etl.py` word for word produces exact conformed counts (`43,800` BESS hours, `360` HV substations / `72` candidate 220 kV lines with `18` approved, `60,000` active wholesale bid steps across `1,200` hours), forces exact Pontryagin KKT / KWB inverse QP cycling wear (`180.80 PLN/MWh`, `c2 = 110.33`, `TIER_2_MODERATE_WEAR`), Borusyak-Hull permutation-recentered multi-hop grid credit (`153.95 MW`, `|beta| = 1.772`, `TIER_2_MODERATE_CREDIT`), and Hortacsu-Puller residual-demand thermal reserve cost (`333.52 PLN/MWh`, `HR = 1.952`, `TIER_2_STANDARD_STRIKE`), combining uniquely to `DIAL_220MW` across all 41 variants with zero counter-pins.

## Prompt contract

A voice rewrite must preserve: (1) the core question naming `Warta-Baltyk Sieci S.A.`, `FY2028/29`, `firm reserve escalation capacity`, and the `three-gate adequacy profile` for `Pomerania and Wielkopolska`; (2) the three deliverable types (`upgraded Python pipeline`, `JSON filing payload`, `audit workbook`) each anchored to its operational consumer; (3) plain ASCII English with zero `&`, `&amp;`, or em dashes. A voice rewrite must never add: any estimation method name, file name, column list, prescribed 3-step inventory, rounding rule, warning, role of who is asking, or record count.

## Frontier check

Precedents: Checked against prior frontier losses `L01`, `L08`, `L11`, `L26`, `L28`, and named assumption `N01`, plus all closed strategies in `skeleton.py` (`PASS`, `0 BLOCK`, `0 WARN`). Every stump targets an uncracked mathematical identification barrier outside every prior reflex on file.
Shallow path checks: Daily BESS arbitrage spread (`303.21`), all-cycle spread OLS (`366.42`), interior-power-only slicing (`283.69`), 5th-percentile spread cutoff (`140.87`), exogenous-lottery OLS (`8.85 MW`, `R^2 = 0.509`), rich all-graph-feature OLS (`85.61 MW`, `R^2 = 0.845`), linear endpoint scaling (`86.56 MW`), non-incident subsetting (`6.85 MW`), gas/carbon offer OLS (`484.88`), single-unit Pay-As-Bid GPV (`461.88`), sister-outage slicing (`398.81`), linear `S_g` extrapolation (`257.40`), and fringe CHP substitution (`271.40`) all verified in `core.py` to fail their bands and mis-set the statutory escalation dial.
Assumption made false: (S1) realized BESS arbitrage spreads or all-cycle regressions isolate electrochemical cycling wear without accounting for binding SoC/power scarcity dual rents and cumulative mid-band SoC holding-cost co-state drift; (S2) an exogenous uniform permitting lottery guarantees unconditional orthogonality of nonlinear multi-hop graph access gains without counterfactual permutation recentering; (S3) wholesale electricity supply offers move one-for-one with physical generation costs (or follow single-unit Pay-As-Bid GPV) without inverting multi-unit uniform-price residual-demand slopes.
Forcing: All 41 defensible variants across Steps 1, 2, and 3 land strictly inside their golden bands (`[179.75, 181.55]`, `[151.93, 162.00]`, `[327.83, 337.20]`) and file the exact same profile `(1, 1, 1)` -> `DIAL_220MW` with `>= 27` units clearance to every band line; every shortcut and run route crosses a band line on at least one gate and files a distinct wrong dial.
Noun swap: Swapping Polish 50 Hz BESS energy balance, 110/220 kV electrical reactance corridors, and TGE multi-unit uniform-price thermal bid stacks for any non-energy domain destroys every underlying optimization, Dijkstra reactance gravity, and residual-demand equilibrium identity.
Run routes: Cutoff `(0, 0, 0)` -> `DIAL_190MW` (`10/100`), Generous `(0, 2, 0)` -> `DIAL_100MW` (`22/100`), Hedge `(2, 0, 2)` -> `DIAL_380MW` (`10/100`), Rigorous standard `(2, 0, 2)` -> `DIAL_380MW` (`10/100`), all filing wrong calls; Calibrated impossible because zero shipped files observe true BESS wear parameters, unobserved nodal load growth, or private thermal heat rates.
Validation handles: None; zero shipped files contain ground-truth BESS degradation parameters, counterfactual nodal congestion shocks, or audited strategic thermal plant heat rates.
Forward window: FY2028/29 (`2028-07-01` to `2029-06-30`), projected from closed Calendar-2027 operational records and filed FY2028/29 capacity/forward schedules (`wb_fy2028_capacity_plan.xlsx`); none of the three target quantities equals a raw historical sample mean (`MC80 = 180.80` vs raw daily spread `303.21`; `G_offset = 153.95` vs raw lottery OLS `8.85`; `c_res = 333.52` vs raw offer regression `484.88`).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Pontryagin KKT / Keshavarz-Wang-Boyd inverse convex QP BESS wear (S1) | Realized arbitrage spreads (`303.21`) or all-cycle OLS (`366.42`) measure BESS cycling cost (`L28`, `L08`) | Forward optimal-dispatch replay `R^2` (`0.7730` vs `0.9836`) and divergence across `5,648` interior vs `5,608` boundary-touching arcs | None (0/5 failed) | Kept |
| Borusyak-Hull multi-hop 220 kV graph-lottery permutation recentering (S2) | Uniform 18-of-72 permitting lottery makes `dZ_obs` exogenous conditional on static graph features (`R^2 = 0.845`, `L01`, `L08`) | Residualized balance `t`-stat against permutation expected access `mu_i` (`t = 12.12` direct, `t = 4.86` all-graph OLS vs `0.00` recentered) | None (0/5 failed) | Kept |
| Hortacsu-Puller multi-unit uniform-price auction residual-demand inversion (S3) | Wholesale gas/CO2 offer regression (`484.88`) or single-unit GPV (`461.88`) recovers thermal avoidable cost (`L26`, `L08`) | Focal-block estimated cost shift across sister-outage and rival-wind regimes (`117.01` to `120.82 PLN/MWh` vs `1.89 PLN/MWh` inverted) | None (0/5 failed) | Kept |

## Stump factorial

Reflex route: All-cycle BESS OLS (`366.42`, `TIER_3`) + exogenous-lottery OLS (`8.85 MW`, `TIER_1`) + gas/carbon offer OLS (`484.88`, `TIER_3`) -> wrong call `(2, 0, 2)` = `DIAL_380MW`, scoring `10/100`.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | stump | All-cycle BESS spread OLS (`366.42`, `c2 = 418.37`) or daily spread (`303.21`) | `L28`, `L08` | flips call to wrong `(2, 1, 1)` = `DIAL_275MW` (`60/100`) | `180.80` (`TIER_2`), wrong call `(1, 0, 2)` = `DIAL_325MW` (`35/100`) | No (4 dependent steps; 1-fact interior-power-only slicing gives `283.69`, `0%` of Step 1) |
| S2 | stump | Exogenous-lottery OLS (`8.85 MW`) or rich all-graph OLS (`85.61 MW`, `R^2 = 0.845`) | `L01`, `L08` | flips call to wrong `(1, 0, 1)` = `DIAL_265MW` (`60/100`) | `153.95 MW` (`TIER_2`), wrong call `(2, 1, 2)` = `DIAL_335MW` (`35/100`) | No (4 dependent steps; 1-fact linear endpoint scaling gives `86.56 MW`, `0%` of Step 2) |
| S3 | stump | Gas/CO2 offer OLS (`484.88`, `HR = 7.376`) or single-unit Pay-As-Bid GPV (`461.88`) | `L26`, `L08` | flips call to wrong `(1, 1, 2)` = `DIAL_280MW` (`60/100`) | `333.52` (`TIER_2`), wrong call `(2, 0, 1)` = `DIAL_320MW` (`35/100`) | No (4 dependent steps; 1-fact sister-outage slicing gives `398.81`, `0%` of Step 3) |

## Open members

Direct route: Realized daily BESS arbitrage spread (`303.21`, `TIER_3_HIGH_WEAR`) + exogenous-lottery OLS (`8.85 MW`, `TIER_1_LOW_CREDIT`) + gas/CO2 wholesale offer regression (`484.88`, `TIER_3_HIGH_STRIKE`) -> wrong call `(2, 0, 2)` = `DIAL_380MW`, scoring `10/100`.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| GATE_A_BESS_WEAR | `35.80` above `145.0` (`34.20` below `215.0`) | `1.05` | `366.42` (`TIER_3_HIGH_WEAR`) | `303.21` (`TIER_3_HIGH_WEAR`) | S1 |
| GATE_B_GRID_CREDIT | `43.95` above `110.0` (`36.05` below `190.0`) | `8.05` | `8.85` (`TIER_1_LOW_CREDIT`) | `8.85` (`TIER_1_LOW_CREDIT`) | S2 |
| GATE_C_RESERVE_STRIKE | `38.52` above `295.0` (`41.48` below `375.0`) | `5.69` | `484.88` (`TIER_3_HIGH_STRIKE`) | `484.88` (`TIER_3_HIGH_STRIKE`) | S3 |
