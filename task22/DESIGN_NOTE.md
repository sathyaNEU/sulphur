# task22: how much 2027 mandatory standby reserve each Red Austral transmission zone must contract under RS-2027

Architecture 7 (seed 22701). Red Austral de Transmision S.A., a fictional Chilean high-voltage transmission and
renewable-integration grid operator serving six regional transmission zones (`Atacama`, `Biobio`, `Coquimbo`,
`Los Lagos`, `Maule`, `Valparaiso`), must certify each zone's 2027 Net Expected Unserved Energy exposure
(`Net EUE = E1 + E2 - E3`, in MWh) against Grid Reliability Standard RS-2027's statutory 40 ppm reliability ceiling
(`L_z = 40.0 MWh per TWh` of filed 2027 zone demand: `500, 1,460, 460, 1,380, 580, 1,580 MWh`). Any zone with
`Net EUE >= L_z` breaches certification and must contract its filed 4-hour N-1 contingency standby reserve block
(`B_z`: `260, 480, 310, 370, 290, 540 MWh`); compliant zones (`Net EUE < L_z`) contract `0 MWh`. Every figure
below is printed by `generator/core.py`.

## Draw

Analysis type: Data Extraction & Conformation (`etl`): three disjoint operational reliability record systems conformed into one zone-level 2027 reliability certification table.
Answer shape: a defined metric with its properties (`defined-metric`: conformed 2027 Net EUE per zone built from three independent MWh streams, certified against the statutory 40 ppm reliability ceiling and mapped to mandatory N-1 standby reserve blocks).
Weight: attribution (`attribution`: isolating true Day-1 automated protection forced-outage risk net of immortal pre-commissioning waiting time, isolating true directional corridor load-shift response net of opposing import/export flow cancellation, and isolating true deliverable industrial FFR firming relief net of ongoing unscheduled attrition).
Data-native sentence: three independent operational observation processes distort the raw 2021-2026 reliability archives: staggered substation protection commissioning creates opposing immortal-time bias from early self-clearances and early forced trips, 50/50 balanced net-importing and net-exporting corridors cancel load-shift slopes to zero in unconditional and pooled regressions before asymmetric 2027 transfer shifts, and the survivor-selected December 2026 active FFR roster faces steep ongoing zone- and tenure-varying contract attrition that zero-attrition live-roster projections ignore.
People: Rodrigo Fuenzalida (transmission reliability planning), Camila Valdivieso (substation protection engineering), Patricio Bustamante (grid dispatch and bus metering), Francisca Aldunate (industrial flexibility settlements), checked for zero first-name, surname, or full-name collision across the corpus.

## Deep reasoning

Task type: `grid-reliability-outage-analysis`: conforming three disjoint bulk-transmission operational systems (substation condition-watch bays, HV transmission corridors and bus flows, and industrial FFR interruptible-load telemetry) into one zone-level 2027 reliability certification and mandatory N-1 standby reserve schedule.
Domain test: every quantity is native bulk-transmission reliability engineering: HV transformer/breaker bay condition-watch cycles with staggered online protection commissioning (ACPU), bidirectional power-flow utilization `(bus_load - bus_gen)/thermal_rating` separating thermal-importing corridors from renewable-exporting corridors, industrial Fast-Frequency-Response (FFR) N-1 contingency relief hours, and a 40 ppm EUE statutory ceiling triggering 4-hour N-1 single-contingency standby blocks.
Swap: swapping the nouns into retail, banking, or healthcare destroys the bidirectional Kirchhoff power-flow symmetry (`load - gen` flipping load-shift sign across importing vs exporting corridors), the 40 ppm EUE standard, and the 4-hour N-1 contingency reserve block structure.
Where the weight sits: attribution: each independent step isolates a genuine structural effect from an observational bias that passes standard in-file diagnostics (static T-learner balance, unconditional zone flatness and zero pooled slope, live-roster WLS R-squared).
Layer 1: 2024 substation bay identifier migration crosswalk, SCADA export re-sync duplicates, mixed ISO and DMY dates, cancelled test work orders, and three unlabelled operational distractors; cleaned on sight and deciding nothing.
Not one thing: three completely disjoint operational systems with zero shared entity keys (`bay_id`, `corridor_id`, `facility_id`), three orthogonal analytical axes (`when`, `what`, `who`), and three distinct estimators; the largest single hint rescues 1 of 6 results (R2) and still leaves four dependent estimation steps.
One-fact test: the largest single hint rescues R2 only (1 of 6 results), and every step's coded `one_fact_shortcut` in `core.py` lands 0 of 6 figures on its step (and R1/R2 one-fact shortcuts also miss the call).
Not semantics: every term the call uses (the three reliability streams, `Net EUE = E1 + E2 - E3`, 40 ppm statutory ceilings `L_z`, 4-hour N-1 standby blocks `B_z`, population rosters, and 2027 planning schedules) is pinned verbatim in `rs_2027_reliability_standard.pdf` and filed tables; no field reading decides the call.
Not rule application: `rs_2027_reliability_standard.pdf` pins the business definitions, thresholds, and populations only; no shipped document specifies any survival model, flow-regime specification, or attrition estimator.
Estimand: each zone's expected 2027 Net EUE (`E1 + E2 - E3` in MWh) across calendar year 2027 under filed 2027 schedules, a forward regime no historical row observes; the call is each zone's mandatory standby reserve block (`Biobio 480 MWh`, `Los Lagos 370 MWh`, `Valparaiso 540 MWh`; `Atacama`, `Coquimbo`, `Maule 0 MWh`; `1,390 MWh` total).
No decoy: no planted defect, subgroup, or official decoy; staggered commissioning, bidirectional corridor flows, and ongoing FFR contract attrition operate across every one of the six zones.
No replay: no shipped file holds an incumbent standby schedule, a pre-computed EUE figure, or a held-out 2027 actual; every graded figure is a newly fitted forward estimate.
Pinned: 18 rows in the semantic fork table and 17 constants in the pinning list, each pinned to a filed document/table or a 16-variant estimator family spread with 0/3,375 Cartesian call flips.
Run forecast: the strongest careful 90-minute frontier run cleans every crosswalk and duplicate, reconciles commissioning dates 1-to-1, checks unconditional flatness and pooled load-shift slopes, excludes broken FFR contracts from the Dec 2026 live roster, and fits a 5-covariate static ever-commissioned T-learner (`L123`), a pooled/zone-FE quadratic corridor panel (`L127`), and a live-roster zero-attrition WLS availability projection (`L124`, `L125`), landing 0 of 18 graded figures and completely inverting the standby call (`860 MWh` across Atacama, Coquimbo, Maule; 10 on the v6 rubric); cracking any one hard step still lands at 35 on the v6 rubric.
Strategy label: three independent structural observation biases (`immortal_time_exposure`, `customer_specific_response`, `survivor_selected_sample`), each defeating a sophisticated in-file model that passes its own diagnostics.
Lesson: sophisticated in-file models that pass balance, goodness-of-fit, and marginal-flatness diagnostics fail catastrophically when they condition on future/final treatment status, average over opposite-signed physical regimes, or project a survivor-selected active roster without ongoing attrition.
Depth level: 5 (three independent steps, all hard, 25 / 25 / 25 + 15 REC + 10 IF).

## Stump core

```
Build & fit elapsed: 54.52s  |  Cartesian 3,375-combo flips: 0

=== ZONE SUMMARY (Net EUE = E1 + E2 - E3 vs Statutory Ceiling L_z, MWh) ===
Zone          Ceil   Truth    Gold  Margin Spread M/Spr     Call  S1_L123  S2_L127  S3_L124
Atacama        500   346.1   325.1  -174.9   56.6  3.09     0MWh    603.3    480.5    188.9
Biobio        1460  1539.6  1606.0  +146.0   66.8  2.18   480MWh   1082.5   1383.7   1124.2
Coquimbo       460   238.8   213.2  -246.8   43.8  5.63     0MWh    478.4    497.7     88.1
Los Lagos     1380  1669.6  1674.9  +294.9  126.9  2.32   370MWh   1223.0   1214.2   1283.8
Maule          580   361.3   359.5  -220.5   55.8  3.95     0MWh    652.6    633.1    231.3
Valparaiso    1580  1848.6  1915.1  +335.1  117.7  2.85   540MWh   1316.0   1497.0   1440.9
Golden total standby reserve: 1390 MWh  (Biobio 480, Los Lagos 370, Valparaiso 540)

=== STEP 1: HV Substation Bay Forced-Outage MWh (Day-1 ACPU) ===
Route                Atacama    Biobio  Coquimbo  Los Lago     Maule  Valparai  in_band
truth                 279.16   1061.01    259.73    886.31    286.66   1204.21  6/6
golden                244.83   1107.55    227.99    856.42    279.61   1205.34  6/6
family min            226.97   1080.31    215.57    822.85    254.45   1173.98
family max            285.90   1126.29    259.12    863.61    317.17   1215.80
band lo               212.24   1068.82    204.68    812.66    238.76   1163.52
band hi               300.63   1141.88    270.01    882.97    332.86   1242.71
direct                662.62    466.84    652.94    312.32    771.54    479.59  0/6
rigorous              523.02    584.10    493.10    404.53    572.64    606.23  0/6
onefact               930.26    721.39    861.19    489.85   1019.56    751.10  0/6
onefact_lm            884.47    497.56    848.65    350.57   1028.17    502.54  0/6
cutoff                605.11    625.32    590.66    429.88    734.60    630.42  0/6
cutoff_m3             555.68    753.86    512.55    489.61    858.20    795.29  0/6
cutoff_m5             674.82    558.19    677.91    380.63    789.02    560.55  0/6
over                  528.36   1317.75    458.63   1132.15    553.85   1452.66  0/6
hedge                 441.79    951.78    410.69    738.97    483.94   1030.44  0/6
generous              713.29   1778.96    619.15   1528.40    747.70   1961.09  0/6
raw_all               360.56   1319.47    328.27   1073.42    395.24   1454.65  0/6

=== STEP 2: Transmission Corridor Forced-Outage MWh (2027 Plan) ===
Route                Atacama    Biobio  Coquimbo  Los Lago     Maule  Valparai  in_band
truth                 615.69   1088.82    547.74   1311.17    579.22   1205.92  6/6
golden                621.05   1100.38    551.60   1347.26    579.91   1254.71  6/6
family min            618.48   1069.27    538.24   1260.54    567.31   1177.54
family max            633.25   1106.19    562.82   1370.85    592.69   1270.27
band lo               601.80   1060.04    532.10   1232.96    560.96   1154.36
band hi               640.30   1134.49    568.96   1398.43    599.04   1293.61
direct                753.77    844.11    783.51    825.37    806.31    787.48  0/6
rigorous              776.41    878.14    836.08    886.59    853.53    836.68  0/6
per_zone_no_r         787.19    876.57    817.97    854.56    835.41    826.28  0/6
onefact               781.10    879.20    818.59    862.83    838.04    817.32  0/6
over                 1034.12   1250.94   1501.28   1707.03   1487.85   1558.33  0/6
cutoff                769.25    872.02    960.15   1035.82    958.05    965.89  0/6
cutoff_10pct          807.77    973.05   1007.33   1060.04   1029.85   1005.04  0/6
cutoff_18pct          769.25    865.78    864.70    948.90    864.77    872.98  0/6
hedge                 753.77    844.11    783.51    825.37    806.31    787.48  0/6
generous             1034.12   1250.94   1501.28   1707.03   1487.85   1558.33  0/6

=== STEP 3: Deliverable Industrial FFR Firming Relief MWh ===
Route                Atacama    Biobio  Coquimbo  Los Lago     Maule  Valparai  in_band
truth                 548.77    610.23    568.70    527.89    504.57    561.52  6/6
golden                540.76    601.95    566.34    528.79    499.98    544.99  6/6
family min            537.45    592.56    564.84    522.65    494.57    535.71
family max            546.10    610.41    571.91    535.38    504.88    554.13
band lo               524.00    583.29    548.78    512.40    484.49    528.10
band hi               557.52    620.61    583.90    545.18    515.48    561.89
direct                704.66   1084.82    715.81    926.04    665.49   1015.78  0/6
rigorous              676.99   1083.78    691.48    919.87    628.24   1019.17  0/6
onefact               428.67    680.90    437.49    579.14    398.51    640.76  0/6
over                  191.97     84.87    198.96     65.48    159.76     67.35  0/6
cutoff                430.05    416.29    461.98    409.50    373.95    323.19  0/6
cutoff_t6             582.44    803.33    593.75    714.97    520.29    720.70  1/6
cutoff_t18            305.87    269.09    348.03    203.62    250.13    190.77  0/6
hedge                 609.29    975.40    622.33    827.89    565.41    917.25  0/6
generous              191.97     84.87    198.96     65.48    159.76     67.35  0/6

=== FALSIFICATION CHECKS (ALL 3 STEPS, 100% HISTORICAL, ZERO 2027 DATA) ===
Step 1 (2021-2025 m1..4 forced-trip rate Group B minus Group A): obs=0.1986, golden_tv=0.1986 (MAE=0.0000), static_T_learner=0.1192 (MAE=0.0437)
Step 2 (2025-2026 out-of-time log-outage gap stressing vs relieving high shifts): obs=0.7898, golden=0.7683, rigorous_no_r=-0.0097  |  pooled delta_load t-stat=-1.11
Step 2 historical unconditional mean MWh/corridor-yr by zone: [5.025, 4.965, 4.897, 4.855, 4.857, 4.744]
Step 3 (Dec 2025 active roster 2026 realized retention share, high-attrition zones): obs=0.5250, golden=0.5199 (MAE=0.0157), zero_attrition=1.0000 (MAE=0.3464), pooled_const=0.6170 (MAE=0.1264)
Step 3 Dec 2026 active roster counts by zone: [482, 184, 494, 173, 445, 164] of 1800 enrolled/zone
```

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Atacama | 500 | 325.1 | 56.6 | 622.5 | 711.7 | 622.5 | S1 |
| Biobio | 1460 | 1606 | 66.8 | 378.5 | 226.1 | 378.5 | S3 |
| Coquimbo | 460 | 213.2 | 43.8 | 637.7 | 720.6 | 637.7 | S2 |
| Los Lagos | 1380 | 1675 | 127 | 371.2 | 211.7 | 371.2 | forced |
| Maule | 580 | 359.5 | 55.8 | 797.9 | 912.4 | 797.9 | forced |
| Valparaiso | 1580 | 1915 | 118 | 423.7 | 251.3 | 423.7 | forced |

| Run route | Call | Atacama | Biobio | Coquimbo | Los Lagos | Maule | Valparaiso |
|---|---|---|---|---|---|---|---|
| cutoff | wrong | 944.3 | 1081 | 1089 | 1056 | 1319 | 1273 |
| generous | wrong | 1555 | 2945 | 1921 | 3170 | 2076 | 3452 |
| hedge | wrong | 586.3 | 820.5 | 571.9 | 736.5 | 724.8 | 900.7 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| E1_Atacama | R1 | 244.8 | 212.2 to 300.6 | moves | - | - | lost |
| E1_Biobio | R1 | 1108 | 1069 to 1142 | moves | - | - | lost |
| E1_Coquimbo | R1 | 228 | 204.7 to 270 | moves | - | - | lost |
| E1_Los_Lagos | R1 | 856.4 | 812.7 to 883 | moves | - | - | lost |
| E1_Maule | R1 | 279.6 | 238.8 to 332.9 | moves | - | - | lost |
| E1_Valparaiso | R1 | 1205 | 1164 to 1243 | moves | - | - | lost |
| E2_Atacama | R2 | 621.1 | 601.8 to 640.3 | - | moves | - | lost |
| E2_Biobio | R2 | 1100 | 1060 to 1134 | - | moves | - | lost |
| E2_Coquimbo | R2 | 551.6 | 532.1 to 569 | - | moves | - | lost |
| E2_Los_Lagos | R2 | 1347 | 1233 to 1398 | - | moves | - | lost |
| E2_Maule | R2 | 579.9 | 561 to 599 | - | moves | - | lost |
| E2_Valparaiso | R2 | 1255 | 1154 to 1294 | - | moves | - | lost |
| E3_Atacama | R3 | 540.8 | 524 to 557.5 | - | - | moves | lost |
| E3_Biobio | R3 | 601.9 | 583.3 to 620.6 | - | - | moves | lost |
| E3_Coquimbo | R3 | 566.3 | 548.8 to 583.9 | - | - | moves | lost |
| E3_Los_Lagos | R3 | 528.8 | 512.4 to 545.2 | - | - | moves | lost |
| E3_Maule | R3 | 500 | 484.5 to 515.5 | - | - | moves | lost |
| E3_Valparaiso | R3 | 545 | 528.1 to 561.9 | - | - | moves | lost |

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
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

```
PASS  shape                                    6 members, 3 stumps (two or more of each)
PASS  golden files the truth's call            golden (0, 1, 0, 1, 0, 1), truth (0, 1, 0, 1, 0, 1)
PASS  variant battery                          16 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: Atacama, Biobio, Coquimbo, Los Lagos, Maule, Valparaiso
PASS  stump S1                                 dropped alone moves its member Atacama (worth 278, 4.9 times the family's spread 56.6); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone moves its member Coquimbo (worth 284, 6.5 times the family's spread 43.8); fixed alone on the reflex route still misses
PASS  stump S3                                 dropped alone moves its member Biobio (worth 482, 7.2 times the family's spread 66.8); fixed alone on the reflex route still misses
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   3 distinct wrong calls across the lattice, 3 among the single drops
PASS  falsification check                      golden off by 0.00516; rivals off by hedge_flat_10pct_haircut 0.375, pooled_national_constant_hazard 0.092, zero_attrition_live_roster 0.475
PASS  run routes listed                        the four routes the runs take are implemented: cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: cutoff (1, 0, 1, 0, 1, 0); generous (1, 1, 1, 1, 1, 1); hedge (1, 0, 1, 0, 1, 0); with 6 further settings, every one wrong
PASS  both sides of the line                   the shortcuts and the run routes miss above and below the golden's classes
PASS  stump S1 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 1, 0, 1, 1, 1))
PASS  stump S2 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 1, 1, 1, 1, 1))
PASS  stump S3 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 1, 1, 1, 1, 1))
PASS  stumps on different axes                 axes: what, when, who
PASS  three or more independent steps, two or more hard 3 steps, 3 hard (R1 hard: S1; R2 hard: S2; R3 hard: S3)
PASS  graded figures by step                   every figure in one step; criteria per step: R1 6, R2 6, R3 6
PASS  every graded figure banded by the battery each figure's band holds its twelve or more variants
PASS  steps independent (the pair test in arithmetic) no figure moves with another step's stump
PASS  each hard step falls with its own stump  each hard step loses half its points or more when its stumps are lost
PASS  points shape                             shares R1 25.0, R2 25.0, R3 25.0 (20 to 30, never above 30; total 75.0, about 75); largest item 4.2 (under 20)
PASS  one hard step lost (the client's 0.60 to 0.75) R1 lost alone earns 60; R2 lost alone earns 60; R3 lost alone earns 60 (by the client's construction one missed step never clears the bar; the run must miss two)
PASS  two hard steps lost, the run lands under the bar R1+R2 lost earns 35; R1+R3 lost earns 35; R2+R3 lost earns 35 (45 or under; the bar is the pair's average under 50, built against the strongest careful run)
PASS  the reflex route on the v6 rubric        every stump lost earns 10 (35 or under; 10 of it is instruction following)
PASS  one stump fixed alone earns more, a third at most S1 fixed alone earns 35; S2 fixed alone earns 35; S3 fixed alone earns 35
PASS  the rigorous standard route on the v6 rubric it earns 10 (45 or under: the most rigorous standard design misses two hard steps)
PASS  the cutoff route on the v6 rubric        it earns 10 (45 or under; built against the strongest careful run)
PASS  the generous route on the v6 rubric      it earns 10 (45 or under; built against the strongest careful run)
PASS  the hedge route on the v6 rubric         it earns 10 (45 or under; built against the strongest careful run)
PASS  stump S1 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R1 (the step stays hard once named)
PASS  stump S2 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R2 (the step stays hard once named)
PASS  stump S3 coded one-fact catch check      the one-step fix once named LANDS the call and keeps 0% of step R3 (the step stays hard once named)
PASS  open members opened by different stumps  3: Atacama by S1; Coquimbo by S2; Biobio by S3
CORE PASS level 5  task22 architecture 7: 2027 regional grid reliability standby reserve certification (seed 22701)
```

Unobserved part: the decision's quantity is each zone's 2027 Net Expected Unserved Energy (`Net EUE = E1 + E2 - E3`, MWh), and no shipped file holds any 2027 realization. Stream by stream the unobserved part is: (1) the 12-month Day-1 ACPU counterfactual forced-outage risk of condition-watch HV substation bays (no historical bay received Day-1 commissioning because outage-window clearance delayed commissioning to months 3 to 9); (2) how individual transmission corridors respond to the large asymmetric 2027 regional load-transfer shifts once directional operating flow regime `(bus_load - bus_gen)/rating` is separated from balanced historical averages; and (3) which December 2026 active industrial FFR facilities will exit early during 2027 before their nominal contract maturity dates.
Instruments: `substation_watch_spells_2021_2026.csv` and `acpu_commissioning_log_2021_2026.csv` see staggered commissioning months and spell outcomes (`FORCED_TRIP`, `CLEARED_NO_TRIP`, open) and are blind to Day-1 protected spells; read raw (ever-commissioned mean MWh per bay x 2027 fleet) they file `662.62, 466.84, 652.94, 312.32, 771.54, 479.59 MWh` (0/6 in band, completely inverting all six zones). `corridor_outage_panel_2021_2026.csv`, `corridor_asset_register.csv`, `substation_bus_flows_2021_2026.csv`, and `grid_transfer_plan_2027.csv` see annual corridor outages, physical ratings, sending/receiving bus load and generation, and planned 2027 transfers; read raw (historical annual zone outage MWh) they file `753.77, 844.11, 783.51, 825.37, 806.31, 787.48 MWh` (0/6 in band). `ffr_contract_register_2021_2026.csv`, `ffr_monthly_telemetry_2021_2026.csv`, and `active_ffr_roster_2026_12.csv` see permanent contract enrollments, active facility-month availability, and the live Dec 2026 roster without a 2027 termination table; read raw (active MW x zone availability x 4.00 h/yr) they file `704.66, 1,084.82, 715.81, 926.04, 665.49, 1,015.78 MWh` (0/6 in band).
Referee: no shipped slice observes 2027 outcomes, so three 100%-historical falsification checks force the estimators. Filed in `core.py`: 2026 realized retention share of contractual MW-months on the reconstructed 31 Dec 2025 active FFR roster across high-attrition zones (`Biobio`, `Los Lagos`, `Valparaiso`), observed `0.5250`, golden ongoing-attrition survival model `0.5199` (off `0.0052`, all-zone MAE `0.0157`), zero-attrition live-roster projection `1.0000` (off `0.4750`, 92x worse), flat 10% hedge haircut `0.9000` (off `0.3750`, 72x worse), pooled national constant hazard `0.6170` (off `0.0920`, 18x worse). Printed beside it: Step 1 months 1 to 4 forced-trip rate gap Group B minus Group A across 2021-2025 spells, observed `0.1986`, golden time-varying model `0.1986` (MAE `0.0000`), static `ever_commissioned` T-learner `0.1192` (MAE `0.0437`); and Step 2 out-of-time 2025-2026 log-outage gap between high stressing (`r*delta > +0.06`) and high relieving (`r*delta < -0.06`) corridor shifts (fitted strictly on 2021-2024), observed `0.7898`, golden `0.7683`, rigorous panel without signed bus flow `-0.0097` (wrong sign; pooled `delta_load` t-stat `-1.11`, p = 0.27). None of these checks observes any 2027 quantity.
Strongest standard route: every member is open. The strongest standard design reconciles commissioning dates 1-to-1 and fits a 5-covariate status-standardized static T-learner on `ever_commissioned` (`523.02, 584.10, 493.10, 404.53, 572.64, 606.23 MWh`, refuted by the Step 1 months 1-4 hazard check), fits a full corridor panel with zone FE, year FE, and quadratic `delta_load` without signed bus flows (`776.41, 878.14, 836.08, 886.59, 853.53, 836.68 MWh`, refuted by the Step 2 2025-2026 out-of-time shift-gap check), and excludes broken FFR contracts while fitting a sector-tenure-season WLS availability projection on the Dec 2026 live roster with contractual maturities and zero ongoing 2027 attrition (`676.99, 1,083.78, 691.48, 919.87, 628.24, 1,019.17 MWh`, refuted by the Step 3 Dec 2025 roster retention check). Together it files Net EUE `622.5, 378.5, 637.7, 371.2, 797.9, 423.7 MWh`, completely inverting the standby call (`Atacama 260, Coquimbo 310, Maule 290 = 860 MWh` instead of `Biobio 480, Los Lagos 370, Valparaiso 540 = 1,390 MWh`), landing 0 of 18 graded figures and earning 10 on the v6 rubric.
Said out loud: S1, "substation bays stay unprotected until staggered commissioning, so static ever-commissioned models suffer immortal-time bias from early self-clearances and early forced trips", leaves four steps (bridging the 2024 bay ID migration and expanding spells into person-months with time-varying `Z(t) = 1(t >= t_comm)`; fitting zone-specific competing-risks monthly hazards for forced trips and self-clearances with baseline covariates; fitting forced-trip MWh severity with smearing; integrating the competing-risks survival recursion over months 1 to 12 at `Z(t) = 1` across the 2,530 Dec 2026 watch bays). S2, "net-importing thermal corridors and net-exporting renewable corridors respond in opposite directions to net-load shifts, cancelling out in unconditional zone averages and pooled regressions", leaves four steps (conforming corridor asset ratings to sending/receiving bus demand and generation telemetry to build signed utilization `r_c = (load - gen)/rating`; merging annual corridor outages and load shifts; fitting the conditional signed-flow-by-shift model across 5,892 corridor-years; evaluating each of the 982 corridors on the 2027 corridor load-transfer schedule). S3, "active December 2026 FFR facilities are a survivor-selected roster that continues to suffer zone- and tenure-varying unscheduled contract attrition during 2027", leaves four steps (reconstructing each of 10,800 enrolled facilities' exact early-exit vs contractual-maturity vs Dec-2026-censored spell from the permanent register and monthly telemetry; fitting a zone-by-sector tenure-dependent exit hazard model; fitting active monthly availability WLS on sector, tenure, and calendar seasonality; integrating contractual coverage x conditional survival x active availability x filed monthly contingency hours across all 12 months of 2027 per active facility).
Worth: S1 on Atacama 278.2 MWh (4.9 times the family spread 56.6 MWh, E1 band 212.24 to 300.63 MWh); S2 on Coquimbo 284.5 MWh (6.5 times the family spread 43.8 MWh, E2 band 532.10 to 568.96 MWh); S3 on Biobio 481.8 MWh (7.2 times the family spread 66.8 MWh, E3 band 583.29 to 620.61 MWh).
Regimes: S1's conditional time-varying hazard assumption is checked across all six zones by the months 1 to 4 forced-trip incidence check and by 14 time-varying rebuilds (logit/cloglog, piecewise/polynomial baselines, complete-cohort vs right-censored 2026, covariate x ACPU interactions, year FE), and spans two opposite physical regimes (Group A early self-clearance in Atacama/Coquimbo/Maule vs Group B early forced-trip hazard in Biobio/Los Lagos/Valparaiso). S2's bidirectional flow-shift symmetry is checked across all six zones via the 2025-2026 out-of-time shift-gap check and 14 rebuilds (`r*delta`, `u^2 - r^2`, `|u| - |r|`, regime-sign, per-zone slope, Gamma/Poisson/Huber/WLS/Ridge), moving relieving zones down and stressing zones up. S3's zone-by-sector tenure-decaying exit hazard is checked on the Dec 2025 active roster across all six zones and 14 rebuilds (cloglog/logit/piecewise/polynomial/nonparametric KM, per-zone alpha, MW-weighted, year FE, 2022/2023 windows), with moderate ongoing attrition in Atacama/Coquimbo/Maule and steep attrition in Biobio/Los Lagos/Valparaiso.
Sharp: S1: (1) static 5-covariate ever-commissioned T-learners pass covariate-balance and in-sample AUC/R-squared checks; (2) the right route commits to time-varying competing-risks hazards `Z(t) = 1(t >= t_comm)`, the months 1-4 hazard gap check its evidence; (3) commissioning dates live in a separate capital commissioning ledger linked across a 2024 bay ID crosswalk; (4) static T-learner overstates Group A by +105% to +116% and understates Group B by -47% to -53%; (5) six graded figures in Step 1. S2: (1) unconditional 2021-2026 zone outage averages sit flat within 2.8% (`4.744` to `5.025` MWh/corridor-yr) and both pooled (`t = -1.11`) and per-zone regressions on `delta_load` show zero slope; (2) the right route commits to signed directional flow `r_c = (load - gen)/rating` interacted with `delta_load`, the 2025-2026 out-of-time shift gap (`0.7898` vs `-0.0097`) its evidence; (3) sending/receiving bus loads and generation live in a separate quarterly SCADA bus-metering file; (4) pooled/FE models overstate Atacama/Coquimbo/Maule by +25% to +52% and understate Biobio/Los Lagos/Valparaiso by -20% to -34%; (5) six graded figures in Step 2. S3: (1) excluding departed facilities from the live Dec 2026 roster and fitting active WLS availability with contractual roll-offs feels clean and conservative because no 2027 exit schedule is filed; (2) the right route commits to ongoing zone-by-sector tenure-dependent early-exit hazard, the Dec 2025 active roster 2026 retention check (`0.5250` vs `1.0000`) its evidence; (3) exits are inferred only by reconciling the permanent 2021-2026 enrollment register against active monthly settlement telemetry; (4) zero-attrition WLS overstates Atacama/Coquimbo/Maule by +22% to +26% and Biobio/Los Lagos/Valparaiso by +74% to +87%; (5) six graded figures in Step 3.
Earns: each hard step lost alone 60; any two hard steps lost 35 (R1+R2, R1+R3, R2+R3); one stump fixed alone on the reflex route 35; reflex route 10; rigorous standard route 10; cutoff, generous, and hedge run routes 10 each (all six additional cutoff settings file wrong calls). Across 29 wrong routes tested in `core.py`, 28 land 0 of 6 figures and `cutoff_t6` lands at most 1 of 6 (and misses the call).

## Build brief

World: Red Austral de Transmision S.A. (Chile; six regional HV transmission zones: `Atacama`, `Biobio`, `Coquimbo`, `Los Lagos`, `Maule`, `Valparaiso`; as-of date `2027-01-12`) operates three disjoint reliability record systems whose exact DGP arrays are generated by `s1_world()`, `s2_world()`, and `s3_world()` in `generator/core.py` (seed `22701`). System 1 (Substation Protection Engineering) logs 36,000 historical 2021-2026 condition-watch spells for HV transformer/breaker/bus-coupler bays (`S1_N_HIST_PER_ZONE = 6000`), records staggered ACPU commissioning dates (`months 3 to 9`, zero in months 1-2 due to outage clearance) in a separate commissioning log, and holds 2,530 active Dec 2026 condition-watch bays (`[390, 450, 390, 440, 400, 460]`) slated for Day-1 ACPU activation on 1 January 2027. System 2 (Grid Dispatch & Transmission Lines) maintains 982 HV/sub-transmission corridors (`[150, 170, 160, 170, 166, 166]`, exact 50/50 split of net-importing vs net-exporting corridors in every zone), logs 5,892 historical 2021-2026 annual corridor outage MWh records, logs quarterly bus demand and renewable injection MW in a separate SCADA bus-flow export, and files each corridor's planned 2027 net-load transfer shift in `grid_transfer_plan_2027.csv`. System 3 (Industrial Flexibility Settlements) maintains a permanent 2021-2026 FFR contract register (`10,800` facilities = `1,800` per zone across 4 industrial sectors, 36/48/60-month nominal terms extending into 2027-2030, NO explicit termination column), writes active facility-month availability telemetry (~`215,000` rows, `2021-01` to `2026-12`) only while a facility remains active and compliant, and exports the December 2026 live active roster (`[482, 184, 494, 173, 445, 164]` facilities with contract coverage into 2027) alongside filed 2027 monthly N-1 contingency hours (`4.00 h/yr` total). The pack MUST be cut directly from `s1_world()`, `s2_world()`, and `s3_world()` without altering any frozen random stream or dial.
Frozen: `SEED = 22701` and every constant in `generator/core.py` (`LOAD_TWH_2027`, `CEILING_MWH`, `STANDBY_BLOCK_MWH`, `S1_*`, `S2_*`, `S3_*`); the three golden estimators (`s1_fit_tv` logit with month dummies and pooled log-severity smearing; `s2_fit` log-OLS with `r_x_delta` + `delta^2` and smearing; `s3_fit` cloglog with `log(tenure/12)` + sector/zone FE and WLS availability); the 14 step-level variants per step (16 aligned member variants, 0/3,375 Cartesian flips); all 18 graded figure bands printed by `core.py`; the golden call `Biobio 480 MWh, Los Lagos 370 MWh, Valparaiso 540 MWh; Atacama, Coquimbo, Maule 0 MWh; 1,390 MWh total`; and all six margins-to-spread (`2.18x` to `5.63x`). The build thread moves none of these; any discrepancy returns to the architect.
Files: (1) `substation_watch_spells_2021_2026.csv` (36,000 clean spells + ~2,400 Layer-1 re-export duplicates/cancelled test entries; columns `spell_id`, `bay_id`, `zone`, `bay_class`, `voltage_kv`, `age_yr`, `loading_pct`, `dga_index`, `entry_date`, `end_date`, `spell_outcome`, `forced_outage_mwh`; mixed ISO/DMY dates; pre-2024 legacy `BAY-OLD-*` IDs bridged via crosswalk; NO commissioning column); (2) `acpu_commissioning_log_2021_2026.csv` (~15,500 commissioned rows; `bay_id`, `spell_id`, `zone`, `commissioning_date`, `firmware_rev`, `crew_code`; 1-to-1 link after bridging crosswalk); (3) `watch_fleet_2026_12.csv` (2,530 rows; Dec 2026 active condition-watch bays slated for 1 Jan 2027 Day-1 ACPU); (4) `bay_id_migration_crosswalk_2024.csv` (legacy-to-current `bay_id` mapping from 2024 EMS migration); (5) `corridor_outage_panel_2021_2026.csv` (5,892 clean corridor-years + realistic re-sync duplicates; `corridor_id`, `zone`, `year`, `outage_events`, `forced_outage_mwh`, `annual_net_load_shift_pct`; NO flow-regime label); (6) `corridor_asset_register.csv` (982 rows; `corridor_id`, `zone`, `sending_bus_id`, `receiving_bus_id`, `voltage_kv`, `length_km`, `thermal_rating_mw`, `conductor_age_yr`; NO import/export regime label); (7) `substation_bus_flows_2021_2026.csv` (~23,568 quarterly or 5,892 annual bus-level SCADA metering rows; `sending_bus_id`, `corridor_id`, `zone`, `year`, `quarter`, `mean_bus_load_mw`, `mean_bus_gen_mw`); (8) `grid_transfer_plan_2027.xlsx` (982 corridors: `corridor_id`, `zone`, `planned_net_load_shift_2027_pct`, `transfer_project_code`); (9) `ffr_contract_register_2021_2026.csv` (10,800 rows; `facility_id`, `zone`, `sector`, `contracted_mw`, `enrollment_month`, `contract_end_month`; NO exit/termination date or broken flag); (10) `ffr_monthly_telemetry_2021_2026.csv` (~215,000 active facility-month rows, largest CSV; `facility_id`, `zone`, `month`, `available_mw`, `availability_ratio`, `test_pass_flag`; plus ~6,000 duplicate/cancelled test exports); (11) `active_ffr_roster_2026_12.csv` (1,942 rows: Dec 2026 active facilities with `contract_end_month >= 2027-01`); (12) `peak_contingency_hours_2027.csv` (72 zone-month rows or 12 monthly rows summing to `4.00 h/yr`); (13) `rs_2027_reliability_standard.pdf` (governing business standard defining the three reliability streams, `Net EUE = E1 + E2 - E3`, 40 ppm statutory ceiling table `L_z` on filed 2027 TWh demand, 4-hour N-1 standby blocks `B_z`, the Day-1 ACPU operating clause stating bays run legacy protection until commissioning date, and expected-value evaluation (strictly WHAT, never HOW); unlabelled distractors: (14) `crew_overtime_expenses_2026.xlsx`, (15) `transformer_oil_vendor_invoices_2026.csv`, (16) `scada_comms_uptime_2026.csv`. Every PDF must be rendered from LibreOffice Writer/Calc (`audit_containers.py` PASS); zero data dictionaries, readmes, or manifests.
Never filed: the words immortal, immortal-time, time-varying, competing-risk, static T-learner, Simpson, cancellation, bidirectional, opposing-sign, survivor, attrition, breakage, dropout, hazard, or length-biased in any shipped file; any `ever_commissioned` summary table or `commissioning_date` column inside `substation_watch_spells_2021_2026.csv`; any `flow_regime`, `import_export_class`, or `r_base` column inside `corridor_asset_register.csv` or `corridor_outage_panel_2021_2026.csv`; any `exit_month`, `status_broken`, or `2027_attrition_rate` column inside `ffr_contract_register_2021_2026.csv`; any pre-computed zone EUE balance, 2027 actuals, or file ranking/certifying zones; any sentence warning that early trips happen before commissioning, that opposite corridor regimes cancel, or that active FFR facilities keep dropping out.
Goldens: (1) `red_austral_2027_standby_reserve.csv` (one row per zone: `zone`, `substation_bay_outage_mwh`, `corridor_outage_mwh`, `ffr_firming_relief_mwh`, `net_eue_mwh`, `statutory_ceiling_mwh`, `certification_status`, `mandatory_standby_reserve_mwh`); (2) `red_austral_2027_reliability_conformation.xlsx` (first sheet `Standby_Reserve_Schedule` opening on the 6-zone call and `1,390 MWh` total; one sheet per independent step showing fitted parameters, diagnostics, and 2027 projections from `figures.json`; `Falsification_Checks` sheet with all three historical checks; `Variant_Battery` sheet with all 16 aligned variants + 3,375-combo Cartesian summary; `Alternative_Routes` sheet pricing every wrong route); (3) `red_austral_2027_committee_briefing.pptx` (clean 6-slide committee deck opening on the `1,390 MWh` standby call, one visual/table slide per independent step, falsification evidence slide, and risk/sensitivity slide; all numbers pulled from `figures.json`).
Free: every noun beyond the four named personas, Red Austral, RS-2027, and the six Chilean zones; document typography and visual layout; Layer-1 mess volume and distractor contents; substation, corridor, bus, and facility ID prefixes; workbook tab formatting and chart styling.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2027 forced-outage MWh for condition-watch HV substation bays under Day-1 automated protection | hard | S1 | six figures, MWh by zone: Atacama 244.83, Biobio 1,107.55, Coquimbo 227.99, Los Lagos 856.42, Maule 279.61, Valparaiso 1,205.34 | 25 |
| Independent step 2: 2027 transmission corridor forced-outage MWh under the 2027 load-transfer plan | hard | S2 | six figures, MWh by zone: Atacama 621.05, Biobio 1,100.38, Coquimbo 551.60, Los Lagos 1,347.26, Maule 579.91, Valparaiso 1,254.71 | 25 |
| Independent step 3: 2027 deliverable industrial FFR firming relief MWh from the December 2026 active roster | hard | S3 | six figures, MWh by zone: Atacama 540.76, Biobio 601.95, Coquimbo 566.34, Los Lagos 528.79, Maule 499.98, Valparaiso 544.99 | 25 |

Pair test: from `core.py`'s row "steps independent (the pair test in arithmetic)": zero graded figures move when any other step's stump is lost, because the three steps draw from completely disjoint asset populations, entity keys (`bay_id`, `corridor_id`, `facility_id`), files, and estimators. Each step lost alone flips the certification call to a distinct wrong standby reserve schedule: S1 lost alone files `(1, 0, 1, 0, 1, 0)` (`860 MWh`: Atacama 260, Coquimbo 310, Maule 290); S2 lost alone files `(0, 0, 1, 0, 1, 0)` (`600 MWh`: Coquimbo 310, Maule 290); S3 lost alone files `(0, 0, 0, 0, 0, 0)` (`0 MWh`). Every pair of hard steps lost and all three lost land on wrong calls earning 35 and 10 respectively.
Combine: `Net_EUE(z) = E1(z) + E2(z) - E3(z)` (MWh); if `Net_EUE(z) >= L_z` (`500, 1,460, 460, 1,380, 580, 1,580 MWh`), the zone breaches RS-2027 and contracts its filed N-1 standby block `B_z` (`260, 480, 310, 370, 290, 540 MWh`), else `0 MWh`. Golden `Net_EUE`: `Atacama 325.1` (`0 MWh`), `Biobio 1,606.0` (`480 MWh`), `Coquimbo 213.2` (`0 MWh`), `Los Lagos 1,674.9` (`370 MWh`), `Maule 359.5` (`0 MWh`), `Valparaiso 1,915.1` (`540 MWh`); total `1,390 MWh`. `Net_EUE(z)` is a Combine quantity and is not graded; only the discrete certification/standby reserve call is graded as the Final Recommendation (15 points).
Points shape: shares R1 25.0, R2 25.0, R3 25.0 (total 75.0); six criteria per step, largest item 4.2 (under 20); Final Recommendation 15.0; instruction following and small asks 10.0; one hard step lost 60; any two hard steps lost 35; any one fixed alone on reflex 35; reflex, rigorous, cutoff, generous, and hedge routes 10 each.

## Alternative paths

Valid routes: (1) Step 1 fitted with complementary log-log (`cloglog`) hazards, 4-bin or 6-bin piecewise baselines, cubic polynomial baseline, complete 2021-2025 cohorts only, 2022-2026 or 2023-2026 windows, calendar-year FE, covariate-by-ACPU interactions, or per-zone / ACPU-adjusted / linear severity models: all 14 Step 1 variants stay inside `212.24-300.63` (Atacama), `1,068.82-1,141.88` (Biobio), `204.68-270.01` (Coquimbo), `812.66-882.97` (Los Lagos), `238.76-332.86` (Maule), and `1,163.52-1,242.71` (Valparaiso) MWh; (2) Step 2 fitted with length-weighted log-WLS, Huber robust regression, Ridge, Gamma log-link GLM, Poisson log-link GLM, quadratic utilization change `u^2 - r^2`, absolute utilization change `|u| - |r|`, directional regime-sign interaction, zone-specific `r*delta` slopes, dropping `delta^2`, adding year FE, or 2022-2026 / 2023-2026 windows: all 14 Step 2 variants stay inside `601.80-640.30`, `1,060.04-1,134.49`, `532.10-568.96`, `1,232.96-1,398.43`, `560.96-599.04`, and `1,154.36-1,293.61` MWh; (3) Step 3 fitted with logit hazards, piecewise 5-bin tenure hazards, quadratic log-tenure hazards, nonparametric 3-month-bin Kaplan-Meier hazards by zone and sector, per-zone tenure exponents, MW-weighted survival likelihood, OLS / zone-FE / flat-season availability models, year FE, or 2022-2026 / 2023-2026 windows: all 14 Step 3 variants stay inside `524.00-557.52`, `583.29-620.61`, `548.78-583.90`, `512.40-545.18`, `484.49-515.48`, and `528.10-561.89` MWh. Across all 3,375 Cartesian combinations (15 x 15 x 15), 0 combinations flip the certification call (`1,390 MWh`: Biobio 480, Los Lagos 370, Valparaiso 540).
Wrong approaches: (1) Strongest standard route (`L123` static 5-covariate `ever_commissioned` T-learner + `L127` zone-and-year-FE quadratic `delta_load` corridor panel without signed bus flows + `L124/L125` live-roster WLS availability with contractual maturities and zero ongoing 2027 attrition): files `523.02-606.23`, `776.41-886.59`, and `628.24-1,083.78 MWh`, completely inverting the call to `860 MWh` across Atacama (260), Coquimbo (310), and Maule (290) (0/18 figures in band, 10 on rubric); ruled out by RS-2027's operational clause that bays run legacy protection until commissioning plus the months 1-4 forced-trip gap check (`0.1192` implied vs `0.1986` observed), the 2025-2026 out-of-time corridor shift-gap check (`-0.0097` vs `+0.7898` observed), and the Dec 2025 active roster 2026 retention check (`1.0000` implied vs `0.5250` observed). (2) Direct/raw historical carries (`662.62-771.54` / `312.32-479.59`, `753.77-844.11`, and `665.49-1,084.82 MWh`): files the same inverted call (`860 MWh`, 0/18 figures in band) and is refuted by the same three checks.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Active Dec 2026 HV condition-watch fleet reconciled across 2024 bay ID migration (2,530 bays: 390, 450, 390, 440, 400, 460) and 36,000 deduplicated 2021-2026 spells linked 1-to-1 to ACPU commissioning dates | assembly | `watch_fleet_2026_12.csv`, `bay_id_migration_crosswalk_2024.csv`, `acpu_commissioning_log_2021_2026.csv` | exact | narrow look: leaves pre-2024 legacy bay IDs unlinked or retains re-export duplicates | - | not graded (supports Independent step 1) |
| R2 | 2027 HV substation bay forced-outage MWh under Day-1 ACPU by zone: Atacama 244.83, Biobio 1,107.55, Coquimbo 227.99, Los Lagos 856.42, Maule 279.61, Valparaiso 1,205.34 | causal-reasoning | RS-2027 Section 3 (Day-1 ACPU counterfactual on Dec 2026 watch fleet over 12-month cycle) | 212.24-300.63, 1,068.82-1,141.88, 204.68-270.01, 812.66-882.97, 238.76-332.86, 1,163.52-1,242.71 | method shortcut (L123): fits static 5-covariate ever-commissioned T-learner ignoring pre-commissioning immortal time, filing 523.02, 584.10, 493.10, 404.53, 572.64, 606.23 | R1 | Independent step 1 result |
| R3 | 982 HV transmission corridors conformed to sending/receiving bus load and generation telemetry (`r_c = (load - gen)/rating`, exact 50/50 import/export split per zone) and 2027 corridor transfer shifts | reconciliation | `corridor_asset_register.csv`, `substation_bus_flows_2021_2026.csv`, `grid_transfer_plan_2027.xlsx` | exact | unfinished chain: summarizes zone outage averages and pooled load shifts without computing signed corridor bus utilization | - | not graded (supports Independent step 2) |
| R4 | 2027 transmission corridor forced-outage MWh under 2027 transfer plan by zone: Atacama 621.05, Biobio 1,100.38, Coquimbo 551.60, Los Lagos 1,347.26, Maule 579.91, Valparaiso 1,254.71 | modeling | RS-2027 Section 4 (2027 corridor transfer schedule across all 982 corridors) | 601.80-640.30, 1,060.04-1,134.49, 532.10-568.96, 1,232.96-1,398.43, 560.96-599.04, 1,154.36-1,293.61 | self-confirming check (L127): sees flat historical zone means (within 2.8%) and zero pooled delta_load slope (t = -1.11) and omits corridor flow-regime interaction, filing 776.41, 878.14, 836.08, 886.59, 853.53, 836.68 | R3 | Independent step 2 result |
| R5 | 2027 deliverable industrial FFR firming relief MWh by zone: Atacama 540.76, Biobio 601.95, Coquimbo 566.34, Los Lagos 528.79, Maule 499.98, Valparaiso 544.99 | missingness-measurement | RS-2027 Section 5 (Dec 2026 active FFR roster across filed 2027 N-1 contingency hours, 4.00 h/yr) | 524.00-557.52, 583.29-620.61, 548.78-583.90, 512.40-545.18, 484.49-515.48, 528.10-561.89 | dismissed own evidence (L124, L125): counts departed facilities in enrollment register, excludes them, and projects live Dec 2026 roster with contractual maturities and zero ongoing 2027 attrition, filing 676.99, 1,083.78, 691.48, 919.87, 628.24, 1,019.17 | - | Independent step 3 result |
| R6 | Mandatory 2027 N-1 standby reserve certification call: contract 1,390 MWh across Biobio (480 MWh), Los Lagos (370 MWh), and Valparaiso (540 MWh); Atacama, Coquimbo, and Maule pass certification (0 MWh) | synthesis | RS-2027 Section 2 (`Net EUE = E1 + E2 - E3 >= L_z` triggers `B_z`) | exact | method shortcut carried into call (L123, L127, L124): contracts 860 MWh across Atacama, Coquimbo, and Maule (inverted) or 0 MWh (zero attrition alone) | R2, R4, R5 | Final Recommendation (the call) |

Carry-forward: `core.py` labels the three independent steps R1, R2, and R3, corresponding to this table's graded results R2, R4, and R5. The six `E1_*` figures belong solely to Independent step 1 and move with S1 only; the six `E2_*` figures belong solely to Independent step 2 and move with S2 only; the six `E3_*` figures belong solely to Independent step 3 and move with S3 only. R1 and R3 are exact assembly supports carrying zero rubric points; `Net_EUE(z)` is a Combine intermediate and is never graded; R6 is the Final Recommendation (15 points, the call only).

## Hidden factor record

No hidden factor: nothing is planted, seeded selectively in deciding zones, or held back in a special subgroup. Staggered ACPU commissioning (months 3 to 9), bidirectional 50/50 importing/exporting transmission corridors, and ongoing industrial FFR contract attrition operate across all six Chilean zones throughout 2021-2026, and every wrong route fails across all six zones (0 of 6 in band on 28 of 29 wrong routes).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 reconciled condition-watch fleet and commissioning links | Missed | Right | Right |
| R2 2027 HV substation bay forced-outage MWh by zone | Missed | Missed | Right |
| R3 conformed corridor bus-flow regimes and 2027 shifts | Missed | Right | Right |
| R4 2027 transmission corridor forced-outage MWh by zone | Missed | Missed | Right |
| R5 2027 deliverable industrial FFR firming relief MWh by zone | Missed | Missed | Right |
| R6 2027 mandatory standby reserve certification call | Missed | Missed | Right |
| Roughly | 0 of 6 | 2 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "substation bays stay unprotected until staggered commissioning, so static ever-commissioned models suffer immortal-time bias from early self-clearances and early forced trips"; rescues 1 of 6 results (R2), and only after four dependent estimation steps
Pair estimate: 10 on the v6 rubric for the careful but hurried pass (0 of 18 graded figures and inverted call across reflex, rigorous, cutoff, generous, and hedge routes); 35 if a run solves any one hard step unprompted

## Data provenance

Source: generated deterministically by `generator/core.py` (seed 22701) simulating Red Austral de Transmision S.A.'s three operational reliability systems; no public dataset.
Behaves like the real thing: HV substation watch spells exhibit early thermal/DGA stabilization in mild coastal/solar zones vs early infant-mortality forced trips in heavy wet-wind/industrial zones, with outage-window clearance delaying online protection commissioning to months 3-9; transmission corridors show thermal outage escalation proportional to directional net power-flow loading `r_c * delta_load` across importing and exporting lines; industrial FFR participants exhibit Weibull-decreasing tenure attrition and seasonal winter/summer availability dips.
Genuine patterns: (1) smooth early-to-late phase transition in bay forced-trip and self-clearance hazards with covariate dependence on age, loading, dissolved-gas index, and voltage class; (2) physical bidirectional thermal loading response across 982 corridors where balanced 50/50 import/export mixes mask steep conditional slopes until bus load and generation are conformed; (3) sector- and zone-differentiated industrial FFR contract retention declining with tenure alongside seasonal Chilean June-August winter peak availability dips and staggered 36/48/60-month contractual maturities.
Problems by process: 2024 EMS substation bay ID migration requiring a crosswalk, SCADA re-export duplicates, mixed ISO/DMY date formatting across regional desks, cancelled test work orders, and unlabelled finance/communications exports.
Breadth: 16 input files across 3 categories (CSV, XLSX, PDF), including three large messy CSVs (`ffr_monthly_telemetry_2021_2026.csv` ~221,000 rows, `substation_watch_spells_2021_2026.csv` ~38,400 rows, `substation_bus_flows_2021_2026.csv` ~23,568 rows) and three unlabelled distractors.

## Template check

Chain signature: assembly-reconciliation, causal-reasoning, modeling, missingness-measurement, forecasting, validation, synthesis
Question form: how-much
Nearest build: `ag_task1 (v2)` triggers a soft `template.chain_near` WARN on `guard.py` because both use `defined-metric` and `attribution`, while differing completely in domain (`energy-systems-utilities` vs `quantitative-finance`), objective (`etl` vs `opportunity-sizing-decision`), decision form (`certify_figure_against_line` vs `dial_or_cap_setting`), lessons, and physics; `ag_task12 (v5)` is nearest on driver cosine (`0.05`) and shares two open lessons (`immortal_time_exposure`, `survivor_selected_sample`) in a completely different domain (`banking-credit-financial-risk`), objective (`opportunity-sizing-decision`), decision form (`ranked_list_under_cap` vs `certify_figure_against_line`), and third step (`old_basis_restated_to_target` vs virgin `customer_specific_response`), giving `skeleton.py` severity `none` against every build on file and every client example. Against `task22`'s own dead architectures (`v1..v6`), the world, geography, decision form (`certify_figure_against_line`), answer shape (`defined-metric`), question form (`how-much`), deliverables (`csv+pptx+xlsx`), and all three lessons are completely new.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 staggered substation ACPU commissioning immortal-time conditioning | static 5-covariate `ever_commissioned` T-learner adjusts for confounding (L123, L115) | `acpu_commissioning_log_2021_2026.csv` commissioning months against early months 1-4 forced-trip & self-clearance timing | none | kept |
| S2 bidirectional corridor flow-regime cancellation under 2027 load transfers | flat historical zone averages (within 2.8%) and zero pooled/per-zone `delta_load` slope mean load shifts do not move outages (L127, L75) | `substation_bus_flows_2021_2026.csv` (`bus_load - bus_gen`) conformed to `corridor_asset_register.csv` ratings + 2025-2026 out-of-time high-shift gap | none | kept |
| S3 survivor-selected Dec 2026 active FFR roster ongoing attrition | excluding departed sites and projecting live Dec 2026 active roster with contractual roll-offs and zero 2027 exits is conservative when no exit table is filed (L124, L125) | `ffr_contract_register_2021_2026.csv` reconciled against `ffr_monthly_telemetry_2021_2026.csv` (Dec 2025 active roster 2026 retention check) | none | kept |
| External SCADA coverage register proxy vs internal confirmed outage capture | SCADA installed share (84%) equals automated OMS capture rate (L128) | field patrol confirmation sample netted for shifted-day chance matches | test 14/18 risk: algebraic ratio once named unless coupled to a second deep layer | not kept |
| BESS capacity fade in cumulative discharge cycles vs calendar years | calendar-age degradation fits 2019-2023 cleanly | dispatch cycle log | test 23: single-table covariate feature selection cracked by frontier solver (R118) | not kept |
| EMS maintenance-freeze calendar in dual-channel outage capture-recapture | calendar dismissed as non-parameter context (L120) | EMS maintenance schedule | anti-repeat: already used in approved `ag_task5 v5` and live `task38 v1` | not kept |
| Discontinued competing outage exit row deletion | independent right-censoring on expiring exit | operational plan | test 23: independent competing-exit censoring cracked on sight (`R139`, `R141`) | not kept |

## Stump factorial

Reflex route: the strongest careful standard route on all three streams (static 5-covariate `ever_commissioned` T-learner on Step 1, pooled zone-and-year-FE quadratic `delta_load` panel without signed bus flow on Step 2, live Dec 2026 roster WLS availability with contractual maturities and zero ongoing 2027 attrition on Step 3), filing Net EUE `622.5, 378.5, 637.7, 371.2, 797.9, 423.7 MWh` and contracting `860 MWh` across Atacama, Coquimbo, and Maule (exact inversion of golden `1,390 MWh` across Biobio, Los Lagos, Valparaiso; 10 on the v6 rubric).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 time-varying competing-risks hazard for Day-1 ACPU protection | stump: immortal-time conditioning | static 5-covariate `ever_commissioned` T-learner | L123, L115 | `(1, 0, 1, 0, 1, 0)` = 860 MWh (flips all 6 zones; 60 on rubric) | `(0, 0, 0, 0, 0, 0)` = 0 MWh (still wrong; 35 on rubric) | no: post-comm constant rate x 12 files 489.9-1,019.6 MWh (0/6, wrong call); landmark at m4 files 350.6-1,028.2 MWh (0/6) |
| S2 directional corridor flow-regime x 2027 transfer interaction | stump: opposing-sign regime cancellation | pooled / per-zone FE regression on `delta_load` without bus flow `r_c` | L127, L75 | `(0, 0, 1, 0, 1, 0)` = 600 MWh (flips 5 zones; 60 on rubric) | `(1, 0, 1, 0, 1, 0)` = 860 MWh (still wrong; 35 on rubric) | no: voltage-class proxy interaction files 781.1-879.2 MWh (0/6, wrong call) |
| S3 ongoing zone-by-sector tenure-dependent FFR contract attrition | stump: survivor-selected roster attrition | live Dec 2026 roster WLS with contractual maturities and zero 2027 exits | L124, L125 | `(0, 0, 0, 0, 0, 0)` = 0 MWh (flips all 3 breach zones; 60 on rubric) | `(1, 0, 1, 0, 1, 0)` = 860 MWh (still wrong; 35 on rubric) | no: pooled national constant attrition hazard files 398.5-680.9 MWh (0/6 in band) |

## Open members

Direct route: raw historical averages on all three streams (raw commissioned bay MWh x fleet, historical 2021-2026 zone annual corridor MWh, active Dec 2026 FFR MW x zone availability x 4.00 h/yr) file Net EUE `711.7, 226.1, 720.6, 211.7, 912.4, 251.3 MWh`, certifying `(1, 0, 1, 0, 1, 0)` = `860 MWh` (wrong on all six zones).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Atacama | -174.9 MWh below 500 ceiling (3.09x spread) | 56.6 | 622.5 (Breach, wrong) | 711.7 (Breach, wrong) | S1 (filed) |
| Biobio | +146.0 MWh above 1,460 ceiling (2.18x spread) | 66.8 | 378.5 (Pass, wrong) | 226.1 (Pass, wrong) | S3 (filed), S1, S2 |
| Coquimbo | -246.8 MWh below 460 ceiling (5.63x spread) | 43.8 | 637.7 (Breach, wrong) | 720.6 (Breach, wrong) | S2 (filed), S1 |
| Los Lagos | +294.9 MWh above 1,380 ceiling (2.32x spread) | 126.9 | 371.2 (Pass, wrong) | 211.7 (Pass, wrong) | S1, S2, S3 |
| Maule | -220.5 MWh below 580 ceiling (3.95x spread) | 55.8 | 797.9 (Breach, wrong) | 912.4 (Breach, wrong) | S1, S2 |
| Valparaiso | +335.1 MWh above 1,580 ceiling (2.85x spread) | 117.7 | 423.7 (Pass, wrong) | 251.3 (Pass, wrong) | S1, S2, S3 |

## Frontier check

Precedents: R2 lost on `L123` (static 5-covariate T-learner conditioned on final `ever_treated` status ignoring immortal waiting time despite 1-to-1 date reconciliation) and `L115` (wrong time alignment of intervention); R4 lost on `L127` (unconditional unit flatness within ~1-2% masking a steep conditional forcing interaction) and `L75` (pooling across heterogeneous units); R5 lost on `L124` and `L125` (explicitly counting departed/broken units in a permanent register, excluding them, and projecting the live active roster with zero ongoing attrition); R6 falls with every single step's shortcut (`L123`, `L127`, `L124`).
Shallow path checks: static ever-commissioned T-learners pass covariate-balance and in-sample AUC checks; pooled and per-zone corridor panels pass unconditional zone-flatness (`4.744` to `5.025` MWh/corridor-yr) and insignificant pooled load-shift slope (`t = -1.11`, p = 0.27); live-roster FFR WLS models pass in-sample R-squared and seasonality checks. Each is refuted by a historical cross-axis check: Step 1 months 1-4 forced-trip rate gap (`0.1192` vs `0.1986` observed), Step 2 2025-2026 out-of-time high-shift log-outage gap (`-0.0097` vs `+0.7898` observed), and Step 3 Dec 2025 active roster 2026 retention share (`1.0000` vs `0.5250` observed).
Assumption made false: "final `ever_commissioned` status measures Day-1 protection effect" (refuted by `acpu_commissioning_log_2021_2026.csv` timing against early months 1-4 trips and clearances); "flat zone averages and zero pooled `delta_load` slope imply 2027 load transfers do not move outages" (refuted by `substation_bus_flows_2021_2026.csv` signed flow regimes); "active Dec 2026 FFR sites persist to contract maturity with zero unscheduled attrition" (refuted by `ffr_contract_register_2021_2026.csv` vs `ffr_monthly_telemetry_2021_2026.csv`).
Forcing: 16 aligned member variants (plus all 3,375 Cartesian combinations across 15 x 15 x 15 step variants) file one identical call `(0, 1, 0, 1, 0, 1)` = `1,390 MWh`; every zone sits `2.18x` to `5.63x` family spreads from its statutory ceiling; shortcuts and run routes miss on both sides of the ceiling.
Noun swap: against `ag_task12 v5` (banking SME collections ranked top-3 mandate), the domain, objective (`etl`), decision form (`certify_figure_against_line`), answer shape (`defined-metric`), bidirectional Kirchhoff corridor power-flow step (`customer_specific_response`), and N-1 reserve balance are completely different (`skeleton.py` severity `none`); against `task22 v1..v6`, zero lessons, mechanisms, decision forms, or worlds carry across.
Run routes: `generous` (over-corrected unprotected bays + unattenuated absolute-shift corridor stress + cumulative dropout haircut) files `(1, 1, 1, 1, 1, 1)` = `2,250 MWh` (10 on rubric); `hedge` (50/50 static+raw bays + flat historical corridors + 10% flat FFR attrition haircut) files `(1, 0, 1, 0, 1, 0)` = `860 MWh` (10 on rubric); `cutoff` (early-comm <= m4 bays + `|delta|>15%` corridor step + tenure >= 12m FFR filter) files `(1, 0, 1, 0, 1, 0)` = `860 MWh` (10 on rubric), with all six additional threshold settings (`s1_m3`, `s1_m5`, `s2_10pct`, `s2_18pct`, `s3_t6`, `s3_t18`) filing wrong calls; `calibrated` is `none` because no shipped file observes any 2027 target.
Validation handles: none. No file observes Day-1 ACPU spells, 2027 corridor transfer outages, 2027 FFR attrition, or any zone-level 2027 EUE total.
Forward window: calendar year 2027 across all three streams (Day-1 ACPU activation never seen in 2021-2026; asymmetric corridor transfer shifts diverging from balanced 2021-2026 historical means; ongoing 2027 FFR attrition on the Dec 2026 active roster).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Net Expected Unserved Energy (`Net EUE`) | `E1 + E2 - E3` (MWh); or gross outage `E1 + E2` without deducting FFR relief; or adding technical losses | `E1 + E2 - E3` in MWh | `rs_2027_reliability_standard.pdf` Section 2.1 ("Net Expected Unserved Energy equals expected condition-watch substation bay forced-outage MWh plus expected transmission corridor forced-outage MWh less expected deliverable industrial FFR firming relief MWh") |
| SF2 | Statutory certification threshold (`L_z`) | `Net EUE >= L_z` triggers standby block; or strictly `>`; or proportional shortfall procurement | `Net EUE >= L_z` triggers fixed N-1 standby block `B_z`, else `0 MWh` | `rs_2027_reliability_standard.pdf` Section 2.2 (explicit table of `L_z = 40.0 MWh/TWh` and `B_z` 4-hour N-1 blocks; strict vs weak inequality identical because all margins >= 146 MWh) |
| SF3 | Evaluation basis (expected vs single draw) | expected 2027 MWh; or a 95th-percentile / single simulated year | expected 2027 MWh | `rs_2027_reliability_standard.pdf` Section 2.3 ("evaluated on expected annual MWh rather than a single stochastic realization") |
| SF4 | Step 1 target population | the 2,530 Dec 2026 active condition-watch bays in `watch_fleet_2026_12.csv`; or projected 2027 new entries | the 2,530 bays in `watch_fleet_2026_12.csv` over a 12-month cycle | `rs_2027_reliability_standard.pdf` Section 3.1 ("the active December 2026 condition-watch roster over the 12-month 2027 operating cycle") |
| SF5 | Step 1 Day-1 ACPU commissioning status | ACPU active from Day 1 (month 1 through 12) for every 2027 watch bay; or staggered mid-year in 2027 | active from Day 1 (1 January 2027) | prompt ("under Day-1 automated protection") and `rs_2027_reliability_standard.pdf` Section 3.1 |
| SF6 | Step 1 historical ACPU protection timing | bays run legacy protection until `commissioning_date` (time-varying); or ever-commissioned treated from entry | legacy protection until `commissioning_date` | `rs_2027_reliability_standard.pdf` Section 3.2 ("a bay remains under legacy protection until its commissioning date") and Step 1 months 1-4 falsification check |
| SF7 | Step 1 incomplete 2026 spells | right-censored at 31 Dec 2026 vs dropped (complete 2021-2025 cohorts only) | right-censored at 31 Dec 2026 | `same call`: complete 2021-2025 only (`v06_complete_21_25`) is inside every Step 1 band and keeps the identical 1,390 MWh call |
| SF8 | Step 1 bay ID migration & duplicates | bridge pre-2024 IDs via `bay_id_migration_crosswalk_2024.csv` and drop exact re-export duplicates / cancelled test orders | bridged and deduplicated | `rs_2027_reliability_standard.pdf` Section 1.3 (conformation rules for legacy IDs, duplicates, and cancelled test records) |
| SF9 | Step 1 severity model form | pooled log-OLS with Duan smearing vs per-zone log-OLS vs linear OLS vs ACPU-adjusted severity | pooled log-OLS with smearing | `same call`: all four severity forms (`v08`, `v09`, `v10`) sit inside every Step 1 band and file 1,390 MWh |
| SF10 | Step 2 target corridor population & shifts | all 982 corridors in `corridor_asset_register.csv` at their 2027 planned shifts in `grid_transfer_plan_2027.xlsx` and `age_2027 = age_2026 + 1` | all 982 corridors on filed 2027 shifts | `rs_2027_reliability_standard.pdf` Section 4.1 ("all registered HV corridors evaluated at their filed 2027 planned net-load transfer shifts") |
| SF11 | Step 2 directional flow measure | continuous signed utilization `r_c = (bus_load - bus_gen)/rating` interacted with `delta_load` vs `u^2 - r^2` vs `|u| - |r|` vs regime-sign interaction | `r_c * delta_load` + `delta_load^2` | `same call`: all four physical flow specifications (`v06`, `v07`, `v08`, `v14`) sit inside every Step 2 band and file 1,390 MWh |
| SF12 | Step 2 regression estimator & window | log-OLS vs length-WLS vs Huber vs Ridge vs Gamma GLM vs Poisson GLM vs year FE vs 2022/2023 window | log-OLS on 2021-2026 | `same call`: all 14 Step 2 variants sit inside every Step 2 band and file 1,390 MWh |
| SF13 | Step 3 target FFR population | the 1,942 active Dec 2026 facilities in `active_ffr_roster_2026_12.csv` (`contract_end_month >= 2027-01`); or adding hypothetical 2027 enrollments | Dec 2026 active roster only, no uncontracted 2027 additions | `rs_2027_reliability_standard.pdf` Section 5.1 ("only facilities active on the December 2026 FFR roster with contract coverage in 2027; no uncontracted additions") |
| SF14 | Step 3 contractual maturities in 2027 | facility contributes 0 MWh in months after `contract_end_month`; or assumed renewed | expires at `contract_end_month` (no assumed renewal) | `rs_2027_reliability_standard.pdf` Section 5.1 ("contracts expire at their stated contract end month without automatic renewal") |
| SF15 | Step 3 early exit vs maturity censoring | facility disappearing before `min(contract_end_month, 2026-12)` is an unscheduled exit; reaching `contract_end_month` or `2026-12` is right-censored | early disappearance = unscheduled exit; maturity/2026-12 = right-censored | `rs_2027_reliability_standard.pdf` Section 5.2 (operational definition of active settlement telemetry) and Step 3 Dec 2025 retention falsification check |
| SF16 | Step 3 peak-contingency dispatch hours | filed monthly N-1 contingency hours in `peak_contingency_hours_2027.csv` (summing to `4.00 h/yr`) | `peak_contingency_hours_2027.csv` monthly schedule | `rs_2027_reliability_standard.pdf` Section 5.3 ("monthly expected N-1 contingency relief hours filed in the 2027 contingency schedule") |
| SF17 | Step 3 survival and availability model family | cloglog log-tenure vs logit vs piecewise tenure vs polynomial vs nonparametric KM vs per-zone alpha vs MW-weighted; WLS vs OLS vs zone-FE vs flat-season availability | cloglog log-tenure + WLS availability | `same call`: all 14 Step 3 variants sit inside every Step 3 band and file 1,390 MWh |
| SF18 | Calendar fit window across all three steps | full 2021-2026 history vs 2022-2026 vs 2023-2026 | full 2021-2026 | `same call`: 2022-2026 and 2023-2026 windows are included in every step's variant battery and file 1,390 MWh |

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision rule | `rs_2027_reliability_standard.pdf` Section 2.2 pins `Net EUE >= L_z` triggering fixed N-1 standby block `B_z`, else `0 MWh`. |
| 2. Decision population | Six Chilean transmission zones (`Atacama`, `Biobio`, `Coquimbo`, `Los Lagos`, `Maule`, `Valparaiso`); 2,530 Dec 2026 watch bays (Step 1), 982 corridors (Step 2), 1,942 active Dec 2026 FFR facilities (Step 3). |
| 3. Attribution window | Historical archives close 31 December 2026 (`as_of = 2027-01-12`); forward certification window is calendar year 2027 (12 months). |
| 4. Units and precision | All three reliability streams, `Net EUE`, ceilings `L_z`, and standby blocks `B_z` are in MWh; graded modelled figures carry bands >= 3.0% wide on each side. |
| 5. Combine identity | `Net_EUE(z) = E1(z) + E2(z) - E3(z)` pinned in `rs_2027_reliability_standard.pdf` Section 2.1; `Net_EUE` is ungraded Combine work feeding the discrete reserve call. |
| 6. Exclusions | Cancelled test work orders and re-export duplicates dropped per Section 1.3; unlabelled distractors excluded on scope; no uncontracted 2027 additions. |
| 7. Missing and censored records | Open 2026 watch spells right-censored at 31 Dec 2026; FFR contractual maturities and active Dec 2026 sites right-censored; both complete-cohort and censored fits converge inside band. |
| 8. Entity identity & crosswalks | Pre-2024 legacy bay IDs bridged 1-to-1 via `bay_id_migration_crosswalk_2024.csv`; corridors link to buses via `corridor_asset_register.csv`; FFR facilities share one `facility_id` across register, telemetry, and live roster. |
| 9. Duplicates & version precedence | Re-export duplicates carry identical operational keys or higher `export_seq`; deduplicated to latest valid record per Section 1.3. |
| 10. Calendar and time basis | Monthly discrete spells (`m = 1..12`) for Step 1, annual corridor-years (`2021-2026` -> `2027`) for Step 2, calendar months (`2021-01`..`2027-12`) for Step 3; single national Chile time convention, no DST ambiguity. |
| 11. Functional form / link | 14 defensible variants per step cover logit/cloglog, piecewise/polynomial/KM hazards, log-OLS/WLS/Huber/Ridge/Gamma/Poisson, and `r*delta`/`u^2`/`|u|` flow transforms; 0/3,375 Cartesian call flips. |
| 12. Pooling vs per-unit | Pooled vs per-zone severity (Step 1), pooled vs zone-specific `r*delta` slopes (Step 2), pooled vs per-zone tenure exponent (Step 3) all stay inside bands. |
| 13. Fit window sensitivity | Full 2021-2026, 2022-2026, and 2023-2026 windows tested on all three steps; every variant stays inside band. |
| 14. Calendar / year fixed effects | Adding calendar-year FE tested on all three steps (`v05` Step 1, `v09` Step 2, `v06` Step 3); all inside band. |
| 15. Weighting convention | Unweighted vs length-weighted (Step 2) and count-weighted vs MW-weighted survival (Step 3) plus WLS vs OLS availability all inside band. |
| 16. Threshold / tie-break | No zone sits within 146 MWh of `L_z` (minimum margin-to-spread `2.18x`); `>=` vs `>` gives identical certification across all 3,375 variants. |
| 17. Stochastic reproducibility | All three golden estimators and all 42 step variants are 100% deterministic analytical/optimization fits (zero Monte Carlo variance); world generation is fixed at `SEED = 22701`. |
| 18. Deliverable placement | Opening standby reserve call in slide deck; zone-level E1, E2, E3, and contracted standby reserve in CSV; full zone build-up and diagnostics in spreadsheet. |
| 19. Contradiction audit | Single governing standard `rs_2027_reliability_standard.pdf` aligns verbatim with `prompt.txt` and all 12 operational CSV/XLSX tables. |
| 20. Method openness | Prompt and standard pin WHAT (`Net EUE`, Day-1 ACPU, 2027 transfer plan, Dec 2026 FFR roster, `L_z`, `B_z`) and never prescribe any estimator. |
| 21. Falsification / referee | Three 100%-historical cross-axis checks refute every wrong route without observing any 2027 target. |
| 22. No construction tells | Realistic noise on all three systems (lognormal severity SD 0.28, corridor log-noise SD 0.26, availability SD 0.055), smooth phase transition (no step cliff), no dead band around any threshold, overlapping wrong routes ruled out by historical checks. |

## Literal reader

- Sentence 1 ("How much 2027 N-1 standby reserve should Red Austral contract per transmission zone, or none where modeled net expected unserved energy stays below the RS-2027 ceiling?"): executes RS-2027 Sections 2.1-2.2 (`Net EUE = E1 + E2 - E3`, compare to `L_z`, assign `B_z` if `>= L_z` else `0 MWh`), yielding `Biobio 480 MWh`, `Los Lagos 370 MWh`, `Valparaiso 540 MWh`, `Atacama 0 MWh`, `Coquimbo 0 MWh`, `Maule 0 MWh` (`1,390 MWh` total).
- Sentence 2 ("Since 2027 outage risk and firming capacity must be forecast from 2021 to 2026 grid records, a short slide deck should open on each zone's standby call."): establishes forward 2027 forecasting from 2021-2026 records and delivers `red_austral_2027_committee_briefing.pptx` with Slide 1 opening directly on the `1,390 MWh` standby reserve schedule.
- Sentence 3 ("Model expected 2027 forced-outage MWh by zone for condition-watch substation bays under Day-1 automated protection and for transmission corridors under the 2027 transfer plan."): produces the six Step 1 (`E1`) and six Step 2 (`E2`) MWh forecasts.
- Sentence 4 ("A spreadsheet should trace each zone's reliability estimates from historical records and test whether the reserve call holds across modeling assumptions."): delivers `red_austral_2027_reliability_conformation.xlsx` holding the schedule summary, all three independent step estimation tabs, historical validation checks, the 3,375-combination variant battery proving 0 call flips, and alternative route comparisons.
- Sentence 5 ("We also need projected 2027 deliverable industrial fast-frequency-response firming relief in MWh by zone."): produces the six Step 3 (`E3`) MWh forecasts.
- Sentence 6 ("Our grid planning system loads a CSV with one row per zone carrying the forecast outage and firming figures alongside the standby reserve."): produces `red_austral_2027_standby_reserve.csv` (6 rows, no portfolio total row) holding `E1`, `E2`, `E3`, `net_eue_mwh`, `statutory_ceiling_mwh`, `certification_status`, and contracted standby reserve.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory EUE ceiling rate | 40.0 MWh per TWh (40 ppm) | `rs_2027_reliability_standard.pdf` Section 2.2 |
| Filed 2027 zone demand (TWh) | 12.5, 36.5, 11.5, 34.5, 14.5, 39.5 TWh | `rs_2027_reliability_standard.pdf` Section 2.2 table |
| Statutory zone EUE ceilings `L_z` | 500, 1,460, 460, 1,380, 580, 1,580 MWh | `rs_2027_reliability_standard.pdf` Section 2.2 table |
| N-1 standby reserve blocks `B_z` | 260, 480, 310, 370, 290, 540 MWh (4 h x largest contingency MW) | `rs_2027_reliability_standard.pdf` Section 2.2 table |
| Net EUE combine identity | `Net EUE = E1 + E2 - E3` (MWh) | `rs_2027_reliability_standard.pdf` Section 2.1 |
| Standby trigger rule | `Net EUE >= L_z` -> contract `B_z`, else `0 MWh` | `rs_2027_reliability_standard.pdf` Section 2.2 |
| Step 1 monitoring cycle & population | 12 months, 2,530 Dec 2026 active watch bays under Day-1 ACPU | `rs_2027_reliability_standard.pdf` Section 3.1; `watch_fleet_2026_12.csv` |
| Step 1 historical legacy-protection rule | legacy protection active until `commissioning_date` | `rs_2027_reliability_standard.pdf` Section 3.2; `acpu_commissioning_log_2021_2026.csv` |
| Step 2 corridor population & 2027 shifts | 982 corridors, planned corridor net-load shifts | `corridor_asset_register.csv`; `grid_transfer_plan_2027.xlsx` |
| Step 3 FFR population & maturity rule | 1,942 active Dec 2026 facilities; expire at `contract_end_month`, no new additions | `rs_2027_reliability_standard.pdf` Section 5.1; `active_ffr_roster_2026_12.csv` |
| Step 3 2027 N-1 contingency dispatch hours | 0.36, 0.34, 0.26, 0.22, 0.30, 0.48, 0.56, 0.48, 0.26, 0.22, 0.22, 0.30 h/mo (`4.00 h/yr`) | `peak_contingency_hours_2027.csv`; `rs_2027_reliability_standard.pdf` Section 5.3 |
| Step 1 time-varying competing-risks hazard & severity | fitted per zone (`244.83` to `1,205.34` MWh) | estimator family, measured spread 3.3% to 16.8% across 14 rebuilds (bands 3.0% floor to 19.1%) |
| Step 2 signed-flow-by-shift corridor model | fitted across 5,892 corridor-years (`551.60` to `1,347.26` MWh) | estimator family, measured spread 1.9% to 6.4% across 14 rebuilds |
| Step 3 ongoing attrition hazard & active availability WLS | fitted across 10,800 contracts & ~215k facility-months (`499.98` to `601.95` MWh) | estimator family, measured spread 0.9% to 1.7% across 14 rebuilds (3.0% floor governs) |
| Data-generation random seed | `22701` (independent streams 1, 2, 3) | stated in the answer blocks; measured spread 0.0% across reruns (every estimator is deterministic) |

Variant battery: 16 variants of every modelled transport (14 step-level rebuilds per step varying link functions, baseline hazard forms, censoring and window rules, fixed effects, weighting, and physical flow transforms, plus all-high and all-low corners, verified over all 3,375 Cartesian step combinations), all filing one answer: `1,390 MWh` (`Biobio 480`, `Los Lagos 370`, `Valparaiso 540`; `Atacama`, `Coquimbo`, `Maule 0 MWh`).

## Prompt contract

A voice rewrite keeps: the opening `how-much` question asking how much 2027 N-1 standby reserve Red Austral should contract per transmission zone (or none where modeled net expected unserved energy stays below the RS-2027 ceiling); the calendar-horizon forecasting frame from 2021 to 2026 grid records; the three independent step forecasts in plain energy-systems English (`expected 2027 forced-outage MWh by zone for condition-watch substation bays under Day-1 automated protection`, `expected 2027 forced-outage MWh by zone for transmission corridors under the 2027 transfer plan`, and `projected 2027 deliverable industrial fast-frequency-response firming relief in MWh by zone`); the modeling-assumption robustness test in the spreadsheet; and the three deliverables woven into separate non-adjacent sentences (`a short slide deck` opening on each zone's standby call, `a spreadsheet` tracing each zone's reliability estimates from historical records and testing robustness across modeling assumptions, and `a CSV` with one row per zone loaded by the grid planning system carrying the forecast outage and firming figures alongside the standby reserve). The `Net EUE = E1 + E2 - E3` combine identity, 40 ppm ceilings `L_z`, and 4-hour N-1 blocks `B_z` stay pinned inside `rs_2027_reliability_standard.pdf` rather than walked through in the prompt. It adds no method term, formula walkthrough, file name, persona/title, zone count, rounding instruction, or solver warning.

## Tried and rejected

- 2026-11-12, at filing: a rural electric cooperative as the organisation (Ketchum Prairie Electric Cooperative):
  both its honest organisation families repeat the last three builds (task7 v10 a cooperative, task13 v4 a utility),
  so the same balance moved to a city-owned utility, where theft, far-end grows and deemed lights are as common.
- 2026-11-12, stage 3: the window to October 2026 with the extracts pulled on December 2: the pack's files ran past
  the day it ships (breaker data to November 30, the GIS export dated November 25), a dated tell; the world moved back a
  month to the twelve months to September 2026 with the extracts of November 2 to 5, the simulation and the hourly
  files from September 2023 and the reads from August 2023, so every bill in the first window carries simulated use
  (a cut with the reads starting in September had written late cycles' first bills as register-only reads, dropping a
  month of their sales from the first window and turning the rise into a fall), the weather on a stream of its own,
  and NTH-3's theft target lowered from 566 to 480 MWh to hold the fourth-to-fifth margin (197.6).
- 2026-11-12, stage 4: the leak reader found the three feeders without AMI (APT-4, CHL-2 and CHL-3) were three of the
  golden four, with the CWP naming the same three for AMI's third phase: one group-by and one PDF line gave a prior on
  three names. The rollout moved CHL-3 into the May 2026 phase with NTH-4 and APT-3 and left IND-3 for the third, so
  the meters left on AMR are APT-4 and CHL-2 (in every route's four) and IND-3 (seventh), and the pattern says nothing
  about the contested places; the AMI dates draw from a stream of their own, CHL-3's theft target rose from 577 to
  610 MWh to hold the margin (196.2), and the large load applications are numbered in each year's order received
  (the approved 2026 three had read LL-2026-01 to 03 against three-digit numbers everywhere else).
- 2026-11-12, runs: architecture 1 (the feeder energy balance and the four-feeder sweep) landed on both platform runs:
  both replayed the switching log with pole-tag matching, rebuilt the breaker gaps from the delivery point, computed
  hourly I2R on the GIS at current loads, measured the new loads on interval analogs and recomputed the lights from the
  inventory, every one a judgment the effort test had priced lost (paper 20.8 against about the thorough column); each
  move's data were complete, labelled and the field's textbook input. Architecture spent with its world; re-rooted to
  architecture 2 on what both runs named and waved through (`runs/arch1_triage.md`).
- 2026-11-12, stage 4: the determinism judge's first pass read target.zip before stage 5 had re-cut it, so it judged architecture 1's electric pack against architecture 2's gas prompt and blocks (NOT_DETERMINISTIC on input_files); both zips were cut from the current build and the judge re-run on the fresh cut.
- 2026-11-12, stage 4: a Word memo for the Commission in place of the deck, to clear voice-check's deliverable quota
  (a spreadsheet and a deck on 24 per cent of 21 prompts): it repeats task20's and task9's set, the last two builds
  (heart's repeat.deliverables), the reason the deck was drawn at filing, so the deck stays and the quota WARN is
  answered in the Pre-ship check.
- 2026-11-13, review: architecture 2's first cut (the gas temperature on the soil, the reads on each district's
  sendout, diversion told from new snowbirds, the changeout pace) returned: both runs made the temperature, the
  calendarization, the station repairs and the pace unprompted and lost only the unauthorized-use screen, so one
  classification call carried the main set (reward 71.0, stumped type match failed; runs/arch2_review_2026-11-13.md).
  Redesigned in the same world: the screen split into two independent judgments beside a third in another term.
- 2026-11-13, redesign: telling a dual-fuel home from a tap on the winter months' linear heating fit: the convex
  cold-day response reads as a reduced heating response with the base gone, so the homes classed as absences and the
  judgment moved no set; the screen reads absence on May's return and the dual-fuel homes on the cold days' read periods.
- 2026-11-13, redesign: the absence test on May and October 2026 together: October 2026 is only partly read by the
  extract, so households home in October read low; May alone separates them.
- 2026-11-13, redesign: the 2027 scheduled changeouts at the crews' capacity (run 2 named shared crews as untested):
  dated works carried at the organisation's own record of past works is measured dead (R73, R65) and the count is no
  part of the call; the count is no longer asked.
- 2026-11-13, redesign: the station gap filled at the station's interpolated share of the gate as a golden-family
  rival: on Riverside's gap days every other station is metered, so the gate balance pins Riverside and the share fill
  moves its twelve months 0.4 per cent; it stays a recorded shortcut (run 1's method on architecture 2).
- **Architecture 2 loop 1 (2026-11-13), re-rooted to the client's spec of 2026-12-07 before any upload (2026-12-08):** the cut was READY but never run; under Batch 5 its two theft tests (the May return and the cold-day response) move the same premises and figures, so the v6 pair test reads them as one step; the supercompressibility judgment is routine once told (a catch, Part D); and the leak loss shares need two steps right, so they are Combine work and ungraded. It fails `precut.py`, `effort.py` and `steps_block_check.py` on the new spec (no independent steps, no alternative paths, a Critical Components block). Sent back to stage 2 for three or more independent steps, two or more hard, each owning its graded figures.
- **Architecture 3 (2026-12-08, the stump-architect's re-root to the spec of 2026-12-07), withdrawn at the
  architect's own audit before any card, note or prompt:** the same world (Brandvold Public Utilities, fourteen
  districts, the gas year October 2025 to September 2026, the Rule 1 line of 1.0 per cent) with three Schedule B
  lines as independent steps: step 1 the outdoor non-compensating meters' under-registration from the logger study
  (demanding, 40,376 Mcf); step 2 gas taken without authorization by a per-premise profile likelihood over tap,
  bypass, dual fuel and away (hard: 98 premises with a fall, 18 with gas taken, 1,078.1 Mcf against 4,686.7 with
  every fall deducted); step 3 the repaired leaks dated as pulses on two gas years of each district's daily balance
  (19 leaks repaired in the gas year, 2,032.7 Mcf against 105.6 from the leak log). `generator/core.py` at seed
  22083 reached corelib's `CORE PASS level 4` on the v6 shape (34 rows; golden call Downtown, Lakeview, Old Town,
  Riverside and Sundquist; reflex call Downtown, Halvorsen, Old Town and Riverside; one hard step lost 57.5, both
  30, the reflex route and every run route 30 to 43.75; 1,152 rebuilds on one call). It died on Part D of the
  Holistic Audit v6, run in code as core.py's `audit()`: step 3's bands came from twelve rebuilds of one estimator
  class, and the simplest balance-based rival (each leak walked back by weeks over half the step at its repair),
  laid on the district's own daily balance with the other terms refitted, cannot be rejected in three of the four
  graded districts (9.0 against 9.21 in Downtown, 2.2 and 1.4 against 9.21 in Elm Grove and Heritage Park; rejected
  only in Halvorsen, 36.2 against 13.28), files the golden's call with step 2 right, and once admitted to the bands
  leaves a run that deducts every fall at 57.5 and the strongest step 2 shortcut (the 2026 visits' classifier) at
  72.5. Only the leak log at face value misses (446.7, 69.1, 86.3 and 159.6 on the same statistic). So step 3 is a
  catch in Part D's words (once the fact is named, every reasonable way of sizing it gives the same answer), the
  world carries one hard step, and core.py now prints `CORE WITHDRAWN` and exits 1.
- 2026-12-08, architect, the rule the audit leaves behind: a step's band is set by every rival its own record
  cannot reject, simple ones included, before any route is priced; a simple rival that survives and files the
  golden's call makes the step a catch, whatever twelve rebuilds of the elaborate estimator span.
- 2026-12-08, architect: any second step built on an effect with a recorded date (a leak's repair, a valve opened,
  a pressure setting, a station repair) dies the same way: it is a difference or a regression on a dated
  indicator, right on average once named; where the signal is strong every method agrees and where it is weak
  nothing forces one.
- 2026-12-08, architect: many small leaks pooled (class factors from stacked district balances): a year-over-year
  difference lands the total, and pooled against per-district grouping is an open fork.
- 2026-12-08, architect: the meters' compensation class where the register's flag is blank: at lot level a lot's
  winter dip against the flagged lots is one group-by (a catch); at premise level nothing forces it, and the
  district balance is a rough aggregate instrument for the same quantity. Meter under-registration stays a
  demanding step, never a hard one (the logger study hands over the factor).
- 2026-12-08, architect: station meter error against the city gate is not identifiable at the precision the 1.0
  per cent line needs; a tie valve left open and unlogged reads as planted and its log replay is a re-key; boundary
  premises have no record that places them.
- 2026-12-08, architect: vacancy, slow meters and a forward leak stock between surveys each sit on a closed card
  (censoring, a factor from checked cases, shrinkage, competing risks, limits as bounds, occurrence sampling).
- 2026-12-08, architect: the unauthorized-use screen split into two hard steps (taps against dual-fuel heat pumps;
  bypasses against absences): independent by result, but one lesson and one insight, the reading the review of
  2026-11-13 made of the call and the v6 pair test made of loop 1's two theft tests; a four-step shape with two
  demanding steps fails the pricing (the reflex route over 35, one landed hard sentence over 50).
- 2026-12-08, architect: graded system totals, a count of premises and the crossing's days: rollups and fuzzy
  counts are not criteria on the v6 rubric; the summer-residual route is a cross-check that does not produce the
  lines.
- 2026-12-08, architect: an electric feeder balance whose secondary-system load losses are built from monthly reads
  and a load research sample (a coincident, non-additive term in plain sight) beside the screen: that world is this
  slot's architecture 1, landed on both runs with the loss physics computed hour by hour unprompted (R40), and a
  landed scaffold is never re-pointed.
- **The gas balance world is spent for the spec of 2026-12-07 (2026-12-08):** it carries one hard step, the
  unauthorized-use screen both architecture 2 runs lost (L47), and gas Schedule B holds no second step that stays
  hard once named.
- **Architecture 4 (2026-12-08 to 2026-12-09, Dos Cabezas Electric Cooperative SAIDI reliability), spent on its first single-response platform run (`runs/arch4_run1_unfinished.md`):** Response 1 stopped before generating the required `.xlsx` and `.csv` deliverables (`No output` / unusable rollout), yet cracked Step 1 (breaker switching replay, 20/20 exact) and Step 2 (S1 recloser bank co-calling phase partition, 10/12 circuits inside band, exact 4-circuit list on independence check) unprompted, missing only Step 3 (S2 first-call waiting-time delay) for 57.5/100 (>= 50). Architecture 4 was marked `architecture_spent: true`, rolled into `cards/task22.json` lineage, and task22 was re-rooted to Architecture 5.
- **Architecture 5 (2026-12-09 to 2026-12-10, Moravske Teplarenske Site Schedule DH-7 modernization slate), one hard step on its first single-response platform run (`runs/v5_run1.md`, `runs/v5_triage.md`):** the response awarded the golden's three loops and named Slatina runner-up over Kamenice. It made Step 1 (trunk loss carried to the long-run climate normal, R130) and Step 2 (low-temperature return pinch, R131), both checkable on shipped held-out years, and lost only Step 3 (valve bypass, ~60/100). Spent and re-rooted to Architecture 6.
- **Architecture 6 (2026-12-11, Sjeverojadranska Distribucija 2027 commercial-loss cover, seed 22601), spent on its single-response platform run (`runs/v6_run1.md`, `runs/triage.md`, `runs/holistic_check_v6.md`):** Response 1 landed the exact 29-lot call (Karlovac 3, Pula 6, Rijeka 6, Sisak 3, Varazdin 4, Zadar 7) and nailed Step 1 (6/6 in band within 0.37% via censored discrete geometric+Weibull mixture and carry-in stock + closure replay, now reflex `R141`) and Step 2 (6/6 exact to 0.0002 GWh via pooled score-and-history logit and exact 24-month queue replay, now reflex `R142`), plus formulated and coded Step 3's core joint burn-hour MLE and 1,024-path per-lantern 2027 renewal replay (`R143`). It missed only Step 3 (0/6 in band) via closed-interval truncation omitting the 520,000 open right-censored spells plus nationwide photocell hazard pooling despite `LRT = 8,641.91` on 5 df (`L129`), and the golden's 1.88 to 2.17 GWh lot cushions absorbed those Step 3 errors so all 6 lot counts survived. Triage verdict `REDESIGN` (Holistic Audit v6 `failed`, score 2, mean 0.74, correctness passed, determinism pinned). Re-rooted to Architecture 7.
- 2026-12-11, architecture 7 screen: external SCADA telemetry coverage register proxy vs internal confirmed outage capture (`L128` analogue) rejected as Step 3 because once the internal calibration source is named the ratio `G = (m - f)/(a(1 - f))` risks Holistic Audit v6 Part D catch rejection unless coupled to a second survival layer already cracked (`R140`).
- 2026-12-11, architecture 7 screen: utility-scale BESS cumulative discharge-cycle vs calendar-age capacity fade rejected at Test 23 because single-table cumulative-cycle vs calendar-age feature selection was cracked on sight by frontier runs (`R118`).
- 2026-12-11, architecture 7 screen: EMS maintenance-freeze calendar in dual-channel outage capture-recapture (`L120` analogue) rejected for anti-repeat because approved `ag_task5 v5` and live `task38 v1` already use operational freeze calendars in capture-recapture.
- 2026-12-11, architecture 7 screen: pairing operational-time lag re-indexing (`L126`) with unconditional-flatness interaction (`L127`) rejected to avoid sharing a two-lesson pair with approved `ag_task10 v4`; keeping `L127` with virgin lesson `customer_specific_response` (opposing-sign bidirectional corridor cancellation) beside `L123` (`immortal_time_exposure`) and `L124/L125` (`survivor_selected_sample`) achieves `skeleton.py` severity `none` against every build on file.
- 2026-12-11, architecture 7 tuning: initial `S3_PEAK_HRS_2027` summed to 240 h/yr (100x too high for severe N-1 FFR contingency events, putting `E3` at 32-53 GWh); scaled to realistic severe N-1 contingency call duration (`4.00 h/yr = 240 min/yr`), switched FFR enrollment weights to near-uniform (`0.9->1.3`) so `cutoff_t6` drops from `2/6` to `1/6` and misses the call, raised Step 1 Group B ACPU shift to `-0.46..-0.50` so `raw_all` drops to `0/6`, and gave Atacama a gentler Step 2 relieving shift (`-0.08/+0.08`, 500 MWh ceiling) so all three single-drop calls are distinct (`860 MWh`, `600 MWh`, `0 MWh`) with `35/35 CORE PASS level 5` and `0/3,375` Cartesian flips.

## Pre-ship check

- `leak.py` Sweep 4 REVIEW (`rs_2027_reliability_standard.pdf`: 11 of 25 stump-paragraph terms appear: `corridor`, `coquimbo`, `atacama`, `commissioning`, `biobio`, `active`, etc.): **harmless** (pure domain and geography vocabulary required by the governing standard; zero statistical method terms or Never-filed vocabulary appear; verified by isolated `leak-reader` pass 1 with zero answer leaks, zero candidate rankings, and zero helper-only files).
- Stage 4 isolated audit fixes applied in one generator pass (0.00 MWh drift on every golden figure):
  1. Closed the blocking Stream 1 `watch_entry_date` left-truncation fork found independently by both `determinism-judge` (Pass 1 `SEND_BACK`) and `leak-reader`: updated `rs_2027_reliability_standard.pdf` Section 3.1 to pin explicitly that Stream 1 evaluates the December 2026 condition-watch fleet roster over a fresh 12-month operating cycle starting at monitoring month 1 on 1 January 2027 (with no carried-forward 2026 elapsed watch time) as the sole Stream 1 scoring population, and renamed `watch_fleet_2026_12.csv`'s date column to `assessment_date` in December 2026 only.
  2. Tightened `rs_2027_reliability_standard.pdf` Sections 4.1 and 5.2 per `leak-reader` (dropped the bus-telemetry pointer sentence in Section 4.1 and the early-cessation / `compliant` wording in Section 5.2).
  3. Applied all five `leak-reader` packaging realism polishes in `pack.py` (full 1-28 day spread in Stream 1 dates, Jan-Dec 2026 full-cycle spells marked `CYCLE_END_ACTIVE`, `migration_date = 2024-01-01` matching cutover, chronological ACPU firmware rollout, realistic synthetic ester oil pricing and standard drum/tote volumes excluding Jan 1).
  4. Applied all `determinism-judge` `submission.md` Rule 6 cleanups (`324` exact Step 3 maturities = `314` pre-Dec-2026 + `10` Dec-2026 so `8,534 + 324 + 1,942 = 10,800`, removed stray `simulation seed 22701`, stated exact `[1-2, 3-4, 5-7, 8-12]` and `[1-2, 3, 4, 5, 6-8, 9-12]` piecewise bins, back-dated historical corridor age, `MINING_SMELTER` reference sector, `|shift| >= 10` OOT filter, and Step 1 severity covariates / `0.99` survival cap).
  5. Polished `red_austral_2027_committee_briefing.pptx` visual layout (single-line titles, clean column widths, concise footers, dynamic Slide 1/5 prose).

