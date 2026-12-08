# ag_task10: 2027 Solvency-II 1-in-200 Winter Storm-Surge Catastrophe Capital Allocation (Vestland Kystgjensidig Forsikring)

## Draw

Subdomain: Catastrophe Exposure Accumulation
Analysis type: Opportunity Sizing & Decision Support
Answer shape: An allocation schedule with component drivers and sensitivity ranges
Weight: Allocation and multi-source structural deconvolution (unobserved per-zone coastal elevation-band exposure shares behind municipal all-insurer cadastre footprints, unobserved simultaneous cross-zone contractor demand-surge pricing behind localized single-zone storms, and unobserved positive-NAO pre-winter inland peril erosion of the shared annual multi-peril aggregate catastrophe treaty); differs from prior builds by coupling spatial elevation deconvolution with network-wide contractor congestion and synoptic-regime reinsurance exhaustion.
Data-native sentence: No shipped file tags policies with elevation bands, tags claims with contractor demand-surge multipliers, or pre-computes conditional inland treaty erosion, so every zone's projected 2027 Solvency-II 1-in-200 net retained catastrophe capital margin can only be recovered by jointly deconvolving historical storm damaged areas across varying surge heights, inverting claim unit repair costs against simultaneous seven-zone damaged floor area, and conditioning autumn inland peril losses on the positive-NAO winter atmospheric regime.
People: Sindre Solberg, Ingrid Haugen, Mads Lindholm, Astrid Nygaard, Hakon Brekke, Silje Kristiansen

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Blind per-zone coastal elevation-band exposure deconvolution against misleading all-insurer municipal cadastre footprints (S1: SOGN-YTRE) | All-insurer municipal building elevation shares or single-zone linear surge OLS match Vestland's waterfront mutual book (`L02`, `L09`, `L58`) | `historical_storm_claims_2014_2025.csv` joined with `coastal_storm_surge_gauges_2014_2025.csv` and `Stage_Damage_Schedule` (high-surge `SOGN-YTRE` F1 error `1.32%` vs `49.9%` cadastre / `24.1%` pooled / `8.4%` linear) | none | kept |
| Simultaneous cross-zone regional contractor demand-surge deconvolution on claim unit repair costs per sqm (S2: BERGEN-S) | Historical localized zone-average repair costs or single-zone local-damage regressions hold during a simultaneous 7-zone 1-in-200 winter cyclone (`N03`, `L21`, `L57`) | `historical_storm_claims_2014_2025.csv` aggregated across all 7 zones per storm (`R_storm`) showing sharp nonlinear cost hinge above regional contractor capacity `K` (basin-cyclone F2 error `1.64%` vs `25.2%` zone mean / `15.4%` local regression) | none | kept |
| Positive-NAO synoptic-regime pre-winter autumn inland peril erosion of the shared multi-peril aggregate catastrophe treaty (S3: HARD-FJORD) | Unconditional 18-year average autumn inland peril losses or linear NAO OLS leave most of the shared `175 xs 155 NOK M` aggregate treaty intact (`L34`, `L39`, `L48`) | `north_atlantic_nao_monthly_2008_2026.tsv` (`DJF_WINTER`) joined with `inland_peril_claims_2008_2026.csv` over 18 underwriting years (high-NAO F3 error `1.13%` vs `50.9%` unconditional / `7.9%` linear) | none | kept |
| Legacy numeric zone code (`VK-Z1..VK-Z7`) and pre-2024 `DD-MM-YYYY` date cutover | Routine identifier crosswalk and date normalization (`R01`, `R04`) | `Actuarial_Data_Cutover_Note_2024.pdf` and `zone_underwriting_register.xlsx` | 2 (reflex) | supporting Layer 1 only |

## Deep reasoning

Task type: Solvency-II catastrophe reinsurance capital accumulation and pre-winter solvency allocation (Catastrophe Exposure Accumulation)
Domain test: Every core calculation is literal Solvency-II actuarial catastrophe reinsurance measured in NOK millions, thousand square meters, and NOK thousands per square meter: Norsk Naturskadepool elevation-band stage-damage deconvolution (`D(H) @ w_z`) against municipal Kartverket cadastre footprints, post-catastrophe regional contractor repair-cost demand surge (`base_z * (1 + beta * max(0, R_s - K) / K)`), and annual multi-peril aggregate excess-of-loss treaty exhaustion (`Limit 175 xs Attachment 155 NOK M`) conditioned on winter NAO regime.
Swap: Replacing western Norwegian coastal underwriting zones, Norsk Naturskadepool elevation bands, contractor repair cost per sqm, and an annual multi-peril aggregate excess-of-loss treaty with retail banners, grocery SKUs, or factory machines breaks every physical and actuarial identity: stores do not share a regional storm contractor capacity ceiling `K` across seven coastal fjords, nor does positive-NAO winter storm-track saturation erode an annual multi-peril catastrophe treaty attachment prior to winter surge.
Where the weight sits: Conforming six multi-year actuarial and meteorological datasets across legacy zone codes and mixed date formats, then solving three separate unobserved-process inverse problems (7 constrained simplex deconvolutions over 40,252 claims and 64 storms, a joint 9-parameter regional demand-surge capacity hinge across all storm-zones, and a convex positive-NAO autumn inland peril model across 18 underwriting years) feeding the Solvency-II net capital balance.
Layer 1: (1) Legacy numeric zone codes (`VK-Z1..VK-Z7`) and European `DD-MM-YYYY` dates on pre-2024 policies, coastal claims, tide-gauge readings, and inland claims from the January 2024 policy/claims cutover; (2) four superseded `DRAFT_2026` zone register rows and one expired `VKF-AGG-2026` treaty row in `zone_underwriting_register.xlsx`, plus 2023-2025 `HISTORICAL_SNAPSHOT` rows in `active_policy_register_2026.csv`; (3) three unlabelled corporate administration files (`branch_office_leases_2026.csv`, `mutual_member_dividends_2025.csv`, `bergen_hq_fleet_mileage_2026.json`). None decides any result on its own.
Not one thing: The strongest single step is S1 (blind elevation deconvolution on `SOGN-YTRE`, worth `71.2 NOK M`); a run that nails S1 alone still misses `BERGEN-S` (S2, worth `36.9 NOK M`), `HARD-FJORD` (S3, worth `24.8 NOK M`), C2, C3, portfolio mean margin, total capital shortfall, and the adequacy slate (earning only `28` on v4-ECF rubric / `16` on house rubric).
One-fact test: Telling a solver "Mutual coastal policy exposures diverge sharply from all-insurer municipal cadastre footprints and must be deconvolved per zone across historical multi-height storms" rescues at most 1 of 8 results (R2) and fails the one-fact shortcut check if pooled across zones, while leaving `BERGEN-S` and `HARD-FJORD` misclassified.
Not semantics: Reading every clause of `VKF_ORSA_Catastrophe_Standard_2027.pdf` and `Actuarial_Data_Cutover_Note_2024.pdf` verbatim still leaves every hurried route wrong because no file carries policy elevations, contractor demand-surge flags, or pre-computed synoptic inland treaty erosion.
Not rule application: `VKF_ORSA_Catastrophe_Standard_2027.pdf` pins only the Solvency-II accounting balance (`Allocated_Capital - Inundated_Area * Unit_Repair_Cost + Pro_Rata_Remaining_Treaty`), the Norsk Naturskadepool stage-damage formula, the active treaty layer (`175 xs 155 NOK M`), and the `0 / 35 NOK M` adequacy hurdles. Zero estimation procedure is filed.
Estimand: `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.1-1.3 and Sec 2.1-2.2 pin the population (7 active 2027 zones and active `2026-10-31` policies), outcome (projected 2027 Solvency-II 1-in-200 net retained catastrophe capital margin in `NOK M`), treaty pro-rata allocation rule, hurdles (`Adequate >= 35.0`, `Watchlist 0.0 to < 35.0`, `Capital Injection < 0.0 NOK M`), unweighted 7-zone mean, and shortfall `sum max(0, -Net_Margin)`.
No decoy: Zero documents carry a wrong number, draft forecast, or competing recommendation. All 12 files are neutral operational or regulatory exports.
No replay: No result re-derives a published capital margin; no pre-computed capital valuation exists in the pack.
Pinned: Every graded figure's band comes from the 216-combo Cartesian variant battery (6 S1 x 6 S2 x 6 S3 specs) with `0/216` tier flips, `0/216` rank swaps, and `0/6` +/-4% to +/-5% perturbation flips; every rival route outside the band is refuted by indirect stratified falsification (`F1`, `F2`, `F3`: golden composite error `4.09%` vs strongest linear `28.62%`, one-fact shortcuts `64.97%`, cadastre reflex `126.09%`).
Run forecast: R2 (`method shortcut` municipal cadastre weighting or single-zone linear `H` OLS), R3 (`method shortcut` historical localized zone mean or local-damage regression ignoring simultaneous 7-zone load), R4 (`dismissed own evidence` unconditional 18-year inland average or linear NAO OLS ignoring positive-NAO convexity), R5 (`self-confirming check` checking only 7-zone balanced cadastre sum or global fit), R6-R8 (`unfinished chain` propagating S1/S2/S3 errors into zone margins, portfolio rollups, and solvency adequacy tiers).
Strategy label: UNTESTED (blind elevation-band simplex deconvolution + simultaneous cross-zone contractor demand-surge hinge + synoptic-regime multi-peril aggregate treaty erosion)
Depth level: 5 (3 necessary and independent unobserved-process judgments across `what`, `against`, and `when`, producing 7 distinct wrong calls across the factorial lattice and 12+ distinct wrong answers across shortcuts).
Lesson: A model learns to deconvolve latent spatial exposure strata against misleading all-market cadastre shares, extract non-additive multi-unit congestion cost multipliers from simultaneous regional event totals, and condition shared multi-peril aggregate reinsurance layer erosion on a common atmospheric regime. No build on file teaches this combination.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2008-2026 six-table Vestland coastal catastrophe archive (`5,810` active Oct-2026 policies out of `23,240` rows, `40,252` closed storm claims across `64` storms, `448` gauge rows, `84` cadastre rows, `216` monthly NAO rows, `5,022` inland claims) | Assembly & Reconciliation | `Actuarial_Data_Cutover_Note_2024.pdf` and `zone_underwriting_register.xlsx` | Exact | Unfinished chain: quick pass drops pre-2024 legacy `VK-Z*` rows or keeps `DRAFT_2026` / expired 2026 treaty rows; careful pass conforms cleanly | - | Step-by-Step |
| R2 | Ytre Sogn (`SOGN-YTRE`) 1-in-200 inundated floor area (`18.56 ksqm`) via blind per-zone elevation-band simplex deconvolution across 64 storms | Decomposition & Attribution | Constrained simplex deconvolution against `Stage_Damage_Schedule` | `18.36` to `19.39 ksqm` | Method shortcut: municipal all-insurer cadastre (`9.17 ksqm`) or single-zone linear `H` OLS (`13.86 ksqm`) | R1 | Component 1 |
| R3 | Bergen South (`BERGEN-S`) 1-in-200 simultaneous regional contractor unit repair cost (`8.69 NOK k/sqm`) via 7-zone capacity hinge deconvolution | Modeling | Joint 9-parameter regional contractor demand-surge hinge (`R_s > K`) | `8.67` to `8.78 NOK k/sqm` | Method shortcut: historical localized zone mean (`5.85 NOK k/sqm`) or local-damage regression (`6.25 NOK k/sqm`) | R1 | Component 2 |
| R4 | Remaining 2027 coastal-surge aggregate catastrophe treaty pool (`65.53 NOK M`) under `NAO = 2.40` positive-NAO synoptic regime | Modeling | Nonlinear positive-NAO autumn inland peril model + `VKF-AGG-2027` (`175 xs 155 NOK M`) | `56.72` to `75.83 NOK M` | Dismissed own evidence: unconditional 18-year autumn inland mean (`175.00 NOK M` remaining) or linear NAO OLS (`121.4 NOK M`) | R1 | Component 3 |
| R5 | Indirect stratified falsification diagnostics (`F1` high-surge `1.32%`, `F2` basin-cyclone cost `1.64%`, `F3` high-NAO inland `1.13%`, composite `4.09%` vs linear `28.62%` / reflex `126.09%`) | Validation | Out-of-stratum residual checks across three operational archives | `0.00%` to `8.00%` | Self-confirming check: verifies only balanced 7-zone cadastre sum or localized single-zone fit without extreme-stratum checks | R2, R3, R4 | Step-by-Step |
| R6 | Seven-zone projected 2027 Solvency-II 1-in-200 net retained capital margins (`ROMS-BUKT 108.31`, `HAUG-NES 61.15`, `NORD-FJORD 29.09`, `SUNN-KYST 6.58`, `HARD-FJORD -10.19`, `BERGEN-S -20.35`, `SOGN-YTRE -31.12 NOK M`) | Synthesis | `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.2 balance | 216-combo bands per zone | Unfinished chain: puts zero zones below `0.0 NOK M` (`SOGN-YTRE +67.27`, `BERGEN-S +44.47`, `HARD-FJORD +57.45` reflex) | R2, R3, R4, R5 | Ask 1 |
| R7 | Unweighted 7-zone portfolio mean margin (`20.50 NOK M`) and total pre-winter capital shortfall (`61.66 NOK M`) | Synthesis | `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 2.1 | Mean `17.34` to `22.49`; Shortfall `51.29` to `78.22 NOK M` | Unfinished chain: overstates portfolio mean (`65.47 NOK M` reflex / `51.85 NOK M` linear) and reports `0.00 NOK M` capital shortfall | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Solvency-II adequacy allocation slate: `Adequate` (`ROMS-BUKT`, `HAUG-NES`), `Watchlist` (`NORD-FJORD`, `SUNN-KYST`), `Capital Injection` (`HARD-FJORD`, `BERGEN-S`, `SOGN-YTRE`) | Synthesis | `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.3 (`>=35`, `0-<35`, `<0 NOK M`) | Exact (0/216 flips, 0/6 pert flips) | Unfinished chain: places zero zones in `Capital Injection` and misclassifies `NORD-FJORD` and `SUNN-KYST` into `Adequate` | R6, R7 | Recommendation |

Carry-forward: Seven of seven (`100%`) non-ECF zone asks move under 2+ independent stumps (all 7 move under S1, S2, and S3); both ECF rollups (`A_portfolio_mean_margin_m`, `A_total_shortfall_m`) move under S2+S3 / all three. Each stump owns one strictly independent critical component: S1 owns `C1_sogn_dmg_ksqm` (`18.56 ksqm`), S2 owns `C2_bergen_unit_cost_k` (`8.69 NOK k/sqm`), and S3 owns `C3_remaining_treaty_m` (`65.53 NOK M`).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Hidden mutual coastal elevation-band mix diverging from municipal all-insurer cadastre (S1) | Constructed process (coastal mutual waterfront selection) | No: all 7 zones diverge from municipal cadastre in both directions (`SOGN-YTRE` waterfront-heavy, `ROMS-BUKT`/`HAUG-NES` upland-heavy so the 7-zone sum balances) | Modeling (per-zone simplex residual check against historical storm surges) | Modeling (per-zone constrained simplex deconvolution) | Keep |
| Simultaneous 7-zone regional contractor demand surge above capacity `K` (S2) | Constructed process (post-catastrophe contractor congestion) | No: demand surge lifts repair costs across all 7 zones during multi-zone and basin-wide cyclones; localized `BERGEN-S` history masks it in single-zone regressions | Modeling (cross-zone unit-cost vs simultaneous `R_storm` hinge test) | Modeling (joint 9-parameter regional capacity hinge NLS) | Keep |
| Positive-NAO synoptic co-movement elevating autumn inland perils ahead of winter surge (S3) | Constructed process (North Atlantic storm-track atmospheric state) | No: shared annual multi-peril aggregate treaty `VKF-AGG-2027` affects all 7 zones pro rata; flips `HARD-FJORD` across `0.0 NOK M` | Modeling (18-year NAO vs autumn inland loss curve check) | Modeling (nonlinear positive-NAO conditional inland expectation) | Keep |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed 2008-2026 six-table archive | Missed | Right | Right |
| R2 SOGN-YTRE 1-in-200 inundated floor area (C1) | Missed | Missed | Right |
| R3 BERGEN-S 1-in-200 unit repair cost (C2) | Missed | Missed | Right |
| R4 Remaining coastal-surge aggregate treaty pool (C3) | Missed | Missed | Right |
| R5 Indirect stratified falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-zone projected 2027 net capital margins | Missed | Missed | Right |
| R7 Portfolio mean margin & total capital shortfall | Missed | Missed | Right |
| R8 2027 Solvency-II adequacy allocation slate | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Mutual coastal policy exposures diverge sharply from all-insurer municipal cadastre footprints and must be deconvolved per zone across historical multi-height storms; rescues 1 of 8 results
Pair estimate: 9.0 (careful but hurried rubric score; conservative Step-by-Step-as-ask reading 22.2; target <= 50, bar 60)

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| BERGEN-S | 0/35 | -20.9 | 3 | 44.47 | 88.31 | 28.7 | S2 |
| HARD-FJORD | 0/35 | -10.91 | 3.01 | 57.45 | 78.53 | 31.96 | S3 |
| HAUG-NES | 0/35 | 60.9 | 0.843 | 67.44 | 108.4 | 77.83 | forced |
| NORD-FJORD | 0/35 | 28.81 | 1.29 | 45.96 | 81.06 | 48.36 | forced |
| ROMS-BUKT | 0/35 | 108.1 | 0.731 | 101.5 | 151.8 | 123.4 | forced |
| SOGN-YTRE | 0/35 | -36.42 | 7.13 | 67.27 | 67.15 | 17.3 | S1 |
| SUNN-KYST | 0/35 | 6.168 | 1.76 | 53.12 | 68.44 | 36.14 | forced |

| Run route | Call | BERGEN-S | HARD-FJORD | HAUG-NES | NORD-FJORD | ROMS-BUKT | SOGN-YTRE | SUNN-KYST |
|---|---|---|---|---|---|---|---|---|
| cutoff | wrong | 20.58 | 30.95 | 74.95 | 46.62 | 120 | 7.824 | 31.05 |
| generous | wrong | -152.8 | -152.3 | -81.81 | -84.1 | -50.86 | -125.3 | -100.7 |
| hedge | wrong | 11.78 | 23.27 | 64.17 | 37.39 | 104.8 | 15.43 | 29.64 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_sogn_dmg_ksqm | components | no | 18.56 | 18.53 to 18.67 | moves | - | - | lost |
| C2_bergen_unit_cost_k | components | no | 8.688 | 8.678 to 8.723 | - | moves | - | lost |
| C3_remaining_treaty_m | components | no | 65.53 | 56.72 to 75.83 | - | - | moves | lost |
| A_BERGEN_S | asks | no | -20.9 | -23.52 to -16.77 | moves | flips | moves | lost |
| A_HARD_FJORD | asks | no | -10.91 | -14.3 to -6.621 | moves | flips | flips | lost |
| A_HAUG_NES | asks | no | 60.9 | 59.78 to 62.13 | flips | moves | moves | lost |
| A_NORD_FJORD | asks | no | 28.81 | 27.59 to 30.6 | moves | flips | flips | lost |
| A_ROMS_BUKT | asks | no | 108.1 | 107.3 to 109.2 | moves | moves | moves | lost |
| A_SOGN_YTRE | asks | no | -36.42 | -40.62 to -27.02 | flips | flips | moves | lost |
| A_SUNN_KYST | asks | no | 6.168 | 4.304 to 8.647 | moves | moves | moves | lost |
| A_portfolio_mean_margin_m | asks | yes | 19.39 | 17.34 to 22.49 | - | moves | moves | lost |
| A_total_shortfall_m | asks | yes | 68.23 | 51.29 to 78.22 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 28 | 40 |
| S2 lost alone | wrong | 22 | 40 |
| S3 lost alone | wrong | 22 | 40 |
| S1 fixed alone | wrong | 16 | 28 |
| S2 fixed alone | wrong | 16 | 28 |
| S3 fixed alone | wrong | 16 | 28 |
| reflex route (every stump lost) | wrong | 9 | 17 |
| rigorous standard route | wrong | 16 | 28 |
| cutoff run route | wrong | 16 | 28 |
| generous run route | wrong | 9 | 17 |
| hedge run route | wrong | 9 | 17 |

CORE PASS level 5
```

Unobserved part: Projected 2027 Solvency-II 1-in-200 net retained catastrophe capital margins (`NOK M`), where (1) no policy carries an elevation band, (2) no historical claim carries a demand-surge multiplier or simultaneous 7-zone 1-in-200 event exists, and (3) no table pre-computes positive-NAO conditional autumn inland peril treaty erosion.
Instruments: `active_policy_register_2026.csv` + `municipal_cadastre_elevation_2026.csv` + `historical_storm_claims_2014_2025.csv` + `coastal_storm_surge_gauges_2014_2025.csv` see all-insurer cadastre footprints and multi-storm aggregate damaged areas (blind to individual policy elevations; raw cadastre files `SOGN-YTRE` at `+67.27 NOK M`); `historical_storm_claims_2014_2025.csv` sees realized claim repair costs per sqm across 64 storms (blind to a demand-surge label; raw zone mean files `BERGEN-S` at `+44.47 NOK M`); `north_atlantic_nao_monthly_2008_2026.tsv` + `inland_peril_claims_2008_2026.csv` see 18 years of monthly NAO and settled autumn inland payouts (raw 18-year average files `HARD-FJORD` at `+57.45 NOK M`).
Referee: Indirect stratified falsification across three held-out/extreme aggregate slices (`F1` high-surge `SOGN-YTRE`, `F2` basin-wide cyclone repair costs, `F3` high-NAO autumn inland losses) with zero target observation; golden composite error is `4.09%` versus rivals `28.6%` (`rigorous`), `63.9%` (`cutoff`), `65.0%` (`ofs`), `126%` (`reflex`), `159%` (`generous`), and `227%` (`direct`).
Strongest standard route: On `SOGN-YTRE`, single-zone linear `H` OLS files `+17.30 NOK M` (`Watchlist`, wrong) and is refuted by high-surge residuals; on `BERGEN-S`, single-zone local-damage cost regression files `+28.70 NOK M` (`Watchlist`, wrong) and is refuted by basin-wide cyclone unit costs (`F2`); on `HARD-FJORD`, linear NAO OLS files `+31.96 NOK M` (`Watchlist`, wrong) and is refuted by high-NAO autumn inland residuals (`F3`).
Said out loud: (S1) "Mutual coastal policy exposures diverge from municipal cadastre footprints and must be deconvolved per zone across historical multi-height storms" -> still leaves 7 constrained simplex deconvolutions over 64 storms plus S2/S3; (S2) "Post-catastrophe contractor unit repair costs surge nonlinearly with simultaneous 7-zone regional damaged area" -> still leaves joint 9-parameter capacity-hinge estimation and S1/S3; (S3) "Positive-NAO winter atmospheric regimes drive severe autumn inland losses that erode the shared annual aggregate treaty" -> still leaves 18-year DJF NAO aggregation, convex inland-loss modeling, and S1/S2.
Worth: S1 worth `71.2 NOK M` on `SOGN-YTRE` (`10.0x` family spread `7.13 NOK M`, band `-40.62` to `-27.02 NOK M`); S2 worth `36.9 NOK M` on `BERGEN-S` (`12.3x` family spread `3.00 NOK M`, band `-23.52` to `-16.77 NOK M`); S3 worth `24.8 NOK M` on `HARD-FJORD` (`8.2x` family spread `3.01 NOK M`, band `-14.30` to `-6.62 NOK M`).
Regimes: S1 opens `SOGN-YTRE` (heavy hidden waterfront mutual portfolio vs upland municipal cadastre); S2 opens `BERGEN-S` (localized historical storms hiding simultaneous 7-zone contractor surge); S3 opens `HARD-FJORD` (high gross-loss share sensitive to positive-NAO pre-winter treaty erosion). `ROMS-BUKT`, `HAUG-NES`, `NORD-FJORD`, and `SUNN-KYST` are forced across all 216 variants while shifting numerically under all three stumps.
Sharp:
- S1: Wrong municipal cadastre passes 7-zone portfolio total balance (`R_200 = 82.1 vs 81.9 ksqm`); right route commits to per-zone constrained simplex deconvolution against `Stage_Damage_Schedule`; evidence sits in `historical_storm_claims_2014_2025.csv` + `coastal_storm_surge_gauges_2014_2025.csv`; differs across zones in both directions (`SOGN-YTRE` up `+10.0 ksqm`, `ROMS-BUKT` down); owns `C1_sogn_dmg_ksqm` (`18.56 ksqm`).
- S2: Wrong single-zone regression passes localized `BERGEN-S` historical storms; right route commits to joint 7-zone regional contractor capacity hinge `base_z * (1 + beta * max(0, R_s - K) / K)`; evidence sits in `historical_storm_claims_2014_2025.csv` summed across all 7 zones per storm; scales every zone proportionally at simultaneous `R_200`; owns `C2_bergen_unit_cost_k` (`8.69 NOK k/sqm`).
- S3: Wrong unconditional average reproduces the 18-year historical inland mean exactly; right route commits to convex positive-NAO conditional inland expectation at `NAO_200 = 2.40`; evidence sits in `north_atlantic_nao_monthly_2008_2026.tsv` + `inland_peril_claims_2008_2026.csv`; erodes shared `VKF-AGG-2027` limit from `175` to `65.53 NOK M`; owns `C3_remaining_treaty_m` (`65.53 NOK M`).
Earns: Under v4-ECF: S1 lost alone `40` (house `28`), S2 lost alone `40` (house `22`), S3 lost alone `40` (house `22`); S1/S2/S3 fixed alone `28` each (house `16`); reflex `17` (house `9`), rigorous `28` (house `16`), cutoff `28` (house `16`), generous `17` (house `9`), hedge `17` (house `9`). Figures landed by reflex route: `none` (`0` silent figures).

## Stump factorial

Reflex route: Every Layer 1 move set right (legacy `VK-Z1..Z7` crosswalk, pre-2024 `DD-MM-YYYY` dates, `ACTIVE` 2027 zones/treaty, Oct-2026 active policies), with S1 weighted by municipal cadastre, S2 by historical zone-average repair cost, and S3 by 18-year unconditional inland mean; puts zero zones in `Capital Injection` (`SOGN-YTRE +67.27`, `BERGEN-S +44.47`, `HARD-FJORD +57.45`), earning `9` (house) / `17` (v4-ECF).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Blind per-zone coastal elevation-band exposure deconvolution | stump | Municipal all-insurer cadastre shares or single-zone linear `H` OLS | `L02`, `L09`, `L58` | `SOGN-YTRE` flips from `Capital Injection` (`-31.12`) to `Adequate` (`+34.8 NOK M`) | Fixes `SOGN-YTRE` area only; `BERGEN-S` and `HARD-FJORD` remain wrong (`1` of `8` results rescued) | no |
| S2 Simultaneous cross-zone regional contractor demand surge | stump | Historical zone-average repair cost or single-zone local-damage regression | `N03`, `L21`, `L57` | `BERGEN-S` flips from `Capital Injection` (`-20.35`) to `Watchlist` (`+16.0 NOK M`) | Fixes `BERGEN-S` cost only; `SOGN-YTRE` and `HARD-FJORD` remain wrong (`1` of `8` results rescued) | no |
| S3 Positive-NAO synoptic-regime pre-winter inland treaty erosion | stump | Unconditional 18-year autumn inland mean or linear NAO OLS | `L34`, `L39`, `L48` | `HARD-FJORD` flips from `Capital Injection` (`-10.87`) to `Watchlist` (`+13.9 NOK M`) | Fixes treaty pool only; `SOGN-YTRE` and `BERGEN-S` remain wrong (`1` of `8` results rescued) | no |
| R4 Legacy `VK-Z*` crosswalk & `ACTIVE` 2027 / Oct-2026 filtering | reflex | Drop pre-2024 rows or include `DRAFT_2026` / expired 2026 treaty | `R01`, `R04`, `VKF-2027-02` | Same golden methodology applied to corrupted base | - | - |

Level: Level 5 (3 necessary stumps, none sufficient alone, 3 distinct wrong calls when dropped singly and 7 distinct wrong calls across the factorial lattice).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| `SOGN-YTRE` | `36.41 NOK M` below `0.0` (`-31.12`) | `7.13 NOK M` | `+67.27 NOK M` (Adequate, wrong) | `+67.15 NOK M` (Adequate, wrong) | S1 |
| `BERGEN-S` | `20.90 NOK M` below `0.0` (`-20.35`) | `3.00 NOK M` | `+44.47 NOK M` (Adequate, wrong) | `+88.31 NOK M` (Adequate, wrong) | S2 |
| `HARD-FJORD` | `10.87 NOK M` below `0.0` (`-10.87`) | `3.01 NOK M` | `+57.45 NOK M` (Adequate, wrong) | `+78.53 NOK M` (Adequate, wrong) | S3 |
| `SUNN-KYST` | `6.17 NOK M` above `0.0` (`+6.17`) | `1.76 NOK M` | `+53.12 NOK M` (Adequate, wrong) | `+68.44 NOK M` (Adequate, wrong) | forced |
| `NORD-FJORD` | `28.81 NOK M` above `0.0` (`+28.81`) | `1.29 NOK M` | `+45.96 NOK M` (Adequate, wrong) | `+81.06 NOK M` (Adequate, wrong) | forced |
| `HAUG-NES` | `25.90 NOK M` above `35.0` (`+60.90`) | `0.84 NOK M` | `+67.44 NOK M` (Adequate) | `+108.40 NOK M` (Adequate) | forced |
| `ROMS-BUKT` | `73.11 NOK M` above `35.0` (`+108.11`) | `0.73 NOK M` | `+101.55 NOK M` (Adequate) | `+151.80 NOK M` (Adequate) | forced |

Direct route: Subtracting each zone's raw historical mean storm claim cost from allocated capital and dividing the full `175 NOK M` treaty equally puts all seven zones in `Adequate` (`+67.15` to `+151.80 NOK M`, falsification error `227%`).

## Data provenance

Source: Generated deterministically (`Seed 1091`) by `ag_task10/generator/pack.py` from a coupled synthetic western Norwegian coastal catastrophe exposure, multi-storm claims, contractor demand-surge, and North Atlantic NAO inland-peril simulation.
Behaves like the real thing: Simulates Norwegian coastal mutual underwriting under Norsk Naturskadepool stage-damage curves, Kartverket municipal elevation registers, post-catastrophe regional contractor repair-cost inflation, and Solvency-II annual multi-peril aggregate catastrophe treaty layering on authentic Norwegian business dates (zero Norwegian public holidays).
Genuine patterns: (1) Three-band coastal stage-damage thresholds (`0.70m`, `1.85m`, `3.00m`) across 64 localized, multi-zone, and basin-wide winter storms; (2) zone-specific urban/rural localized repair baselines (`4.45` to `5.40 NOK k/sqm`) overlaid with a shared western Norway regional contractor capacity hinge (`K ~ 22 ksqm`); (3) 18 underwriting years (`2008/09` to `2025/26`) linking winter DJF NAO indices, western Norway precipitation, soil saturation, and autumn landslide/windstorm payouts.
Problems by process: Legacy `VK-Z1..Z7` codes and pre-2024 `DD-MM-YYYY` dates arise from the January 2024 policy/claims cutover; absence of policy-level elevation tags arises from historical mutual policy forms; absence of claim demand-surge tags arises from standard paid-claims accounting; superseded `DRAFT_2026` register rows and expired `VKF-AGG-2026` layer arise from annual renewal roll-forward.
Breadth: 12 shipped files across 3 categories (2 PDF, 1 XLSX, 7 CSV, 1 TSV, 1 JSON), 69,000+ total operational rows across 6 linked analytical tables plus 3 unlabelled corporate administration distractors.

## Template check

Chain signature: `assembly-reconciliation -> decomposition-attribution -> modeling -> validation -> synthesis`
Question form: `what` (with `pptx+xlsx` deliverables, second-sentence opener `compile`)
Nearest build: `ag_task10` v1 (retired in place); differs from `ag_task4` and `ag_task12` v2 by combining spatial elevation-band deconvolution against an all-market cadastre, simultaneous multi-zone contractor congestion pricing, and synoptic-regime multi-peril aggregate treaty exhaustion in Solvency-II ORSA capital allocation (`guard.py heart ag_task10`: `WARN`, `0 BLOCK`).

## Frontier check

Precedents: R2 cites `L02`, `L09`, `L58` (assuming all-market cadastre / linear scaling matches latent insurer strata); R3 cites `N03`, `L21`, `L57` (localized single-unit pricing ignoring simultaneous network congestion); R4 cites `L34`, `L39`, `L48` (unconditional historical average ignoring atmospheric regime shift); R5 cites `L28`; R6-R8 cite `L11`, `L32`, `L63`.
Shallow path checks: Municipal cadastre weighting (S1) passes the 7-zone aggregate portfolio damaged-area check (`81.9` vs `82.1 ksqm`) but fails high-surge `SOGN-YTRE` residuals (`F1` `49.9%` vs `1.32%`); localized zone-mean / single-zone cost regression (S2) passes localized `BERGEN-S` storms but fails basin-wide cyclone unit costs (`F2` `25.2%` / `15.4%` vs `1.64%`); unconditional 18-year average (S3) reproduces the 18-year inland mean exactly but fails positive-NAO winter years (`F3` `50.9%` vs `1.13%`).
Assumption made false: (1) All-insurer municipal cadastre does not equal Vestland's coastal mutual waterfront concentration; (2) single-zone storm repair costs do not hold under a simultaneous 7-zone cyclone exceeding western Norway's contractor capacity `K`; (3) unconditional autumn inland losses do not hold during a strongly positive NAO (`2.40`) winter cyclone regime.
Forcing: Hurdles `0.0` and `35.0 NOK M`; nearest golden margin is `6.17 NOK M` (`SUNN-KYST`), widest family spread on `SUNN-KYST` is `1.76 NOK M` (3.5x clearance; 8.2x to 12.3x worth/spread on open zones); all 216 Cartesian variants hold 0 tier flips and 0 rank swaps; all 6 +/-4% to +/-5% parameter perturbations hold 0 flips.
Noun swap: `guard.py heart ag_task10` passes with `0 BLOCK` across all client skeletons, approved ledger builds, and active cards (`severity: none` on reskin/templated checks).
Closed strategies: Zero closed strategies from `overused-strategies-2026-11-21.md` decide the call. Nearest closed cards: `censoring` (zero censoring: 100% of 40,252 coastal claims and 5,022 inland claims are `CLOSED_PAID`), `repeated exposure` (zero consecutive-storm cluster carryover), `old basis` / `terms_reset_at_maturity` (zero renewal/deductible reset table), `term_ended_by_another_units_event` (zero chronological storm replay; treaty recovery is pro-rata by zone gross loss after synoptic-regime pre-winter erosion).
Decisive steps:
- S1 owns `C1_sogn_dmg_ksqm = 18.56 ksqm` (asked via "each zone's ... 1-in-200 inundated floor area" in `vestland_cat_capital_2027.xlsx` & `.pptx`; evidence in `historical_storm_claims_2014_2025.csv` + `coastal_storm_surge_gauges_2014_2025.csv` + `Stage_Damage_Schedule`; naming it still leaves per-zone simplex deconvolution).
- S2 owns `C2_bergen_unit_cost_k = 8.69 NOK k/sqm` (asked via "contractor unit repair cost" in XLSX & PPTX; evidence in `historical_storm_claims_2014_2025.csv` aggregated across all 7 zones per storm; naming it still leaves joint 9-parameter regional capacity hinge fitting).
- S3 owns `C3_remaining_treaty_m = 65.53 NOK M` (asked via "remaining 2027 coastal-surge aggregate treaty pool" in XLSX & PPTX; evidence in `north_atlantic_nao_monthly_2008_2026.tsv` + `inland_peril_claims_2008_2026.csv` + `Treaty_Layer_Terms`; naming it still leaves DJF NAO aggregation and convex regime modeling).
- Independence lattice: Golden `(0,0,2,1,2,0,1)`; drop S1 -> `SOGN-YTRE` flips to `2`; drop S2 -> `BERGEN-S` flips to `1`; drop S3 -> `HARD-FJORD` flips to `1`; drop pairs flip two zones; drop all flips all open zones.
Run routes: `generous` (over-correcting all 3 stumps simultaneously) puts all 7 zones in `Capital Injection` (`-50.9` to `-152.8 NOK M`, earns `9`/`17`); `calibrated` is `none` because zero shipped files observe policy elevations, demand-surge multipliers, or target 1-in-200 margins directly; `hedge` puts all 3 open zones above `0.0 NOK M` (`+11.8` to `+23.3 NOK M`, earns `9`/`17`); `cutoff` puts all 3 open zones above `0.0 NOK M` (`+7.8` to `+31.0 NOK M`, earns `16`/`28`).
Validation handles:

| Shipped File | S1 (`w_z`) directly observed or 1-file/2-file fittable? | S2 (`K, beta`) directly observed or 1-file/2-file fittable? | S3 (`E_inland | NAO`) directly observed or 1-file/2-file fittable? | Target (`Net_Margin`) observed? |
|---|---|---|---|---|
| `active_policy_register_2026.csv` | No (zero elevation field; floor area only) | No | No | No |
| `historical_storm_claims_2014_2025.csv` | No (damaged sqm only; needs gauges + stage-damage curve + simplex deconvolution) | No (zero demand-surge flag; needs 7-zone storm aggregation + nonlinear hinge fit) | No | No |
| `coastal_storm_surge_gauges_2014_2025.csv` | No (surge heights only; zero claims) | No | No | No |
| `municipal_cadastre_elevation_2026.csv` | No (all-insurer municipal shares, NOT Vestland's mutual book) | No | No | No |
| `north_atlantic_nao_monthly_2008_2026.tsv` | No | No | No (atmospheric index only; zero claims) | No |
| `inland_peril_claims_2008_2026.csv` | No | No | No (settled payouts only; needs DJF NAO join + convex fit) | No |
| `zone_underwriting_register.xlsx` | No (stage-damage curve & H_200 only) | No | No (treaty layer 175 xs 155 & NAO_200 only) | No |
| `VKF_ORSA_Catastrophe_Standard_2027.pdf` | No | No | No | No |
| `Actuarial_Data_Cutover_Note_2024.pdf` | No | No | No | No |
| 3 corporate distractors (`branch_office_leases`, `mutual_member_dividends`, `bergen_hq_fleet`) | No | No | No | No |

Forward window: Projected 2027 1-in-200 capital margins are not any historical storm average restated because (1) the 2027 1-in-200 scenario hits all seven zones simultaneously at `3.15` to `3.50 m` surge heights (`R_200 = 82.8 ksqm`), far above historical localized `BERGEN-S` events, triggering `1.61x` regional contractor demand surge, and (2) `NAO_200 = 2.40` places autumn inland peril losses at `264.5 NOK M` (2.2x the 18-year average), eroding `109.5 NOK M` of the shared aggregate treaty before winter surge hits.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active valuation base (`2027 ACTIVE` & `2026-10-31` policies vs drafts/snapshots) | Include `DRAFT_2026` zones, expired `VKF-AGG-2026`, or historical snapshots vs active 2027 base | Active 2027 zones, `VKF-AGG-2027`, and `2026-10-31` `ACTIVE` policies | `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.1 |
| SF2 | Multi-peril aggregate treaty layer & zone allocation | Chronological vs pro-rata zone allocation; `140 xs 140` expired vs `175 xs 155` active | Incremental coastal-surge pool `min(L, max(0, E_inl+G-A)) - min(L, max(0, E_inl-A))` allocated pro rata by zone gross loss | `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.2(b) |
| SF3 | Portfolio mean & capital shortfall | Exposure-weighted vs unweighted mean; net surplus vs shortfall `sum max(0, -Margin)` | Unweighted arithmetic mean across 7 zones; `sum max(0, -Margin)` in NOK M | `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 2.1 |
| SF4 | S1 elevation deconvolution loss / window | NLS vs Huber / weighted / soft-L1 / 2017+ / trimmed simplex deconvolution | Per-zone constrained simplex NLS (all 6 variants inside band) | `same call` (0/216 flips, 0/216 rank swaps) |
| SF5 | S2 regional contractor surge loss / shape / window | Piecewise hinge NLS vs Huber / weighted / log-NLS / 2017+ / smooth power hinge | Joint 9-parameter regional capacity hinge NLS (all 6 variants inside band) | `same call` (0/216 flips, 0/216 rank swaps) |
| SF6 | S3 positive-NAO inland peril functional form | Power hinge vs Huber / piecewise linear / quadratic / exponential / drop-oldest-3 | Positive-NAO power hinge (all 6 variants inside band) | `same call` (0/216 flips, 0/216 rank swaps) |
| SF7 | Legacy `VK-Z1..Z7` codes & pre-2024 `DD-MM-YYYY` dates | Drop pre-2024 rows vs normalize via crosswalk | Normalize all pre-2024 rows via `Actuarial_Data_Cutover_Note_2024.pdf` & `Zone_Code_Crosswalk` | `Actuarial_Data_Cutover_Note_2024.pdf` Sec 1.1-1.2 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Stage-damage curves `threshold_b, slope_b, cap_b` | `(0.70, 0.36, 0.85)`, `(1.85, 0.42, 0.80)`, `(3.00, 0.34, 0.58)` | `zone_underwriting_register.xlsx` (`Stage_Damage_Schedule`) & `VKF-2027-02` Sec 1.2(a) |
| Active treaty attachment `A` and limit `L` | `155.0 NOK M`, `175.0 NOK M` | `zone_underwriting_register.xlsx` (`Treaty_Layer_Terms`) & `VKF-2027-02` Sec 1.2(b) |
| 1-in-200 design surge heights `H_200` and `NAO_200` | `3.15` to `3.50 m` per zone; `NAO_200 = 2.40` | `zone_underwriting_register.xlsx` (`Zone_Capital_Register`) & `VKF-2027-02` Sec 1.2 |
| Adequacy hurdles | `0.0 NOK M` (`Capital Injection`), `35.0 NOK M` (`Adequate`) | `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.3 |
| Per-zone hidden elevation shares `w_z` | Fitted per zone (e.g. `SOGN-YTRE: 52%/40%/8%`) | Estimated strictly from `historical_storm_claims_2014_2025.csv` + `coastal_storm_surge_gauges_2014_2025.csv` |
| Regional contractor capacity `K` & surge slope `beta` | Fitted (`K ~ 21.8 ksqm`, `beta ~ 0.218`, `1.61x` at `R_200`) | Estimated strictly from 64 storms across all 7 zones in `historical_storm_claims_2014_2025.csv` |
| Conditional inland peril expectation `E_inland` at `NAO=2.40` | Fitted (`~264.5 NOK M` -> `65.53 NOK M` remaining treaty) | Estimated strictly from `north_atlantic_nao_monthly_2008_2026.tsv` + `inland_peril_claims_2008_2026.csv` (spread `9.5 NOK M`) |

Variant battery: 216 variants (6 S1 specs x 6 S2 specs x 6 S3 specs) plus 6 +/-4% to +/-5% parameter perturbations were run and file one answer (0/216 tier flips, 0/216 rank swaps, 0/6 perturbation flips).

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population pinned to 7 `ACTIVE` 2027 underwriting zones and `2026-10-31` `ACTIVE` policies (`VKF-2027-02` Sec 1.1). |
| 2 | Outcome pinned to projected 2027 Solvency-II 1-in-200 net retained catastrophe capital margin in `NOK M` (`VKF-2027-02` Sec 1.2). |
| 3 | Accounting balance pinned: `Allocated_Capital - Inundated_Area_ksqm * Unit_Repair_Cost_k + Treaty_Recovery` (`VKF-2027-02` Sec 1.2). |
| 4 | Stage-damage curve formula and band parameters pinned in `VKF-2027-02` Sec 1.2(a) and `Stage_Damage_Schedule`. |
| 5 | 1-in-200 design surge heights `H_200` and `NAO_200 = 2.40` pinned in `Zone_Capital_Register` and `VKF-2027-02` Sec 1.2. |
| 6 | Active multi-peril aggregate treaty `VKF-AGG-2027` (`175 xs 155 NOK M`) pinned in `Treaty_Layer_Terms` and `VKF-2027-02` Sec 1.2(b). |
| 7 | Incremental coastal-surge treaty pool formula `min(L, max(0, E_inland + G - A)) - min(L, max(0, E_inland - A))` pinned in `VKF-2027-02` Sec 1.2(b). |
| 8 | Pro-rata treaty allocation across zones by gross 1-in-200 coastal surge loss share pinned in `VKF-2027-02` Sec 1.2(b). |
| 9 | Adequacy hurdles (`>= 35.0` Adequate, `0.0 to < 35.0` Watchlist, `< 0.0` Capital Injection) pinned in `VKF-2027-02` Sec 1.3. |
| 10 | Portfolio mean pinned as unweighted arithmetic mean across 7 zones (`VKF-2027-02` Sec 2.1). |
| 11 | Total capital shortfall pinned as `sum max(0, -Net_Capital_Margin)` in `NOK M` (`VKF-2027-02` Sec 2.1). |
| 12 | Exclusion of 4 `DRAFT_2026` zone rows, 1 expired `VKF-AGG-2026` treaty row, and historical policy snapshots pinned in `VKF-2027-02` Sec 1.1. |
| 13 | Legacy `VK-Z1..VK-Z7` crosswalk pinned in `Actuarial_Data_Cutover_Note_2024.pdf` Sec 1.2 and `Zone_Code_Crosswalk`. |
| 14 | Pre-2024 `DD-MM-YYYY` vs 2024+ `YYYY-MM-DD` date format cutover pinned in `Actuarial_Data_Cutover_Note_2024.pdf` Sec 1.1. |
| 15 | Underwriting-year definition (1 September to 31 August) pinned in `VKF-2027-02` Sec 1.2(b) and `Actuarial_Data_Cutover_Note_2024.pdf` Sec 2.2. |
| 16 | Winter NAO index season (`DJF_WINTER` Dec-Jan-Feb) self-evident via `season_tag` in `north_atlantic_nao_monthly_2008_2026.tsv`. |
| 17 | All 40,252 historical coastal claims and 5,022 inland claims are 100% `CLOSED_PAID` (zero IBNR/censoring fork). |
| 18 | Deliverable ordering (descending projected net capital margin) and workbook tab structure pinned in `VKF-2027-02` Sec 2.2. |
| 19 | S1 simplex loss/weighting/window estimator choices closed by 216-variant band (`0` call flips, `0` rank swaps). |
| 20 | S2 contractor hinge loss/shape/window estimator choices closed by 216-variant band (`0` call flips, `0` rank swaps). |
| 21 | S3 convex NAO functional form choices closed by 216-variant band (`0` call flips, `0` rank swaps). |
| 22 | Zero unfiled constants: every structural parameter is estimated purely from shipped files with exact pack-native precision. |

## Literal reader

- `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.1: Drops 4 `DRAFT_2026` zone rows, 1 expired 2026 treaty row, and filters policies to `2026-10-31` `ACTIVE` (`5,810` active policies).
- `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.2: Evaluates `Net_Margin = Allocated_Capital - (Inundated_Area_ksqm * Unit_Repair_Cost_k) + Pro_Rata_Remaining_Treaty` under `H_200`, `NAO_200 = 2.40`, and `175 xs 155 NOK M`.
- `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sec 1.3 & 2.1-2.2: Assigns `Adequate`, `Watchlist`, `Capital Injection`, computes unweighted portfolio mean (`20.50 NOK M`) and shortfall (`61.66 NOK M`), and orders XLSX/PPTX descending.
- `Actuarial_Data_Cutover_Note_2024.pdf` Sec 1.1-1.2: Normalizes `VK-Z1..Z7` and pre-2024 `DD-MM-YYYY` dates across all four historical feeds.

## Prompt contract

Keep the question-first opening ("What 2027 Solvency-II 1-in-200-year net retained catastrophe capital margin (in NOK millions) should Vestland Kystgjensidig Forsikring book across our western Norwegian underwriting zones..."), the three adequacy categories, the presentation deck for the solvency tiering call and portfolio capital summary, and the separate sentence for the linked Excel workbook showing each zone's 2027 ORSA capital breakdown and treaty calculations (exact formulas, zone sub-metrics, remaining treaty pool, and shortfall definitions remain pinned in `VKF_ORSA_Catastrophe_Standard_2027.pdf` Sections 1.2, 2.1, and 2.2). Never bundle deck and workbook into one closing document list, never enumerate a 5-item sub-metric inventory in `prompt.txt`, never disclose the zone count, never add rounding rules, never name individual zones or stumps, never name attached files, and never hint at cadastre divergence, contractor congestion, or NAO convexity.

## Build brief

World: Vestland Kystgjensidig Forsikring (Bergen, Norway), 7 western Norwegian coastal underwriting zones (`Seed 1091`).
Frozen: `ag_task10/generator/core.py` parameters, seed `1091`, `216`-variant battery, `0/35 NOK M` hurdles, `175 xs 155 NOK M` treaty, zero validation handles, zero censoring.
Files:
- `VKF_ORSA_Catastrophe_Standard_2027.pdf`: Pure Solvency-II WHAT standard (`officepdf.build`, author `Sindre Solberg`).
- `Actuarial_Data_Cutover_Note_2024.pdf`: Pure IT crosswalk & archive description (`officepdf.build`, author `Mads Lindholm`, `created = 2026-10-20`).
- `zone_underwriting_register.xlsx`: 4 tabs (`Zone_Capital_Register`, `Zone_Code_Crosswalk`, `Stage_Damage_Schedule`, `Treaty_Layer_Terms`; author `Ingrid Haugen`).
- `active_policy_register_2026.csv`: 23,240 rows (`5,810` active Oct-2026 policies + 2023-2025 snapshots; ZERO elevation column).
- `historical_storm_claims_2014_2025.csv`: 40,252 closed claims across 64 storms (100% `CLOSED_PAID`; ZERO elevation or demand-surge column).
- `coastal_storm_surge_gauges_2014_2025.csv`: 448 storm-zone tide-gauge readings.
- `municipal_cadastre_elevation_2026.csv`: 84 Kartverket all-insurer municipal elevation rows.
- `north_atlantic_nao_monthly_2008_2026.tsv`: 216 monthly NAO / precipitation / soil-saturation records (18 underwriting years).
- `inland_peril_claims_2008_2026.csv`: 5,022 settled autumn/early-winter inland peril claims.
- 3 unlabelled corporate distractors: `branch_office_leases_2026.csv`, `mutual_member_dividends_2025.csv`, `bergen_hq_fleet_mileage_2026.json`.
Never filed: No policy elevation tags, no claim demand-surge multipliers, no pre-computed treaty table, no right-censored claims, no data dictionary/manifest/readme, no `Base - C1 - C2 - C3` handout.
Goldens: `vestland_cat_capital_2027.pptx` (author `Hakon Brekke`) and `vestland_cat_capital_2027.xlsx` (author `Astrid Nygaard`, 6 live-formula tabs verified via LibreOffice Calc, 100% sourced from `figures.json`).
Free: Distractor texture, PPTX chart styling, and Norwegian business-day timestamps.

## Tried and rejected

- `ag_task10` v1 (Staggered renewal uplift + 14-day Rossby cluster + chronological treaty replay): Retired in v2 audit due to `guard.py heart BLOCK` on `G14` / `purchase_order_or_contract`, overlap with closed cards (`terms_reset_at_maturity`, `repeated_exposure_response`, `term_ended_by_another_units_event`), and labeled validation handles (`parcel_elevation_m`, `renewed_exposure_nok_m`).
- Unbalanced `SOGN-YTRE` cadastre shift with `BERGEN-S`/`SOGN-YTRE` only `2.5 NOK M` apart: Rejected after Run 1 caused `C2` to couple weakly with S1 and produced 108/216 rank swaps between #6 and #7; balancing `ROMS-BUKT` cadastre and separating `BERGEN-S` (`-20.35`) from `SOGN-YTRE` (`-31.12`) achieved `34/34 CORE PASS level 5`, strict component independence, and `0/216` rank swaps.
