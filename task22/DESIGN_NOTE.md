# task22: how many half-megawatt 2027 baseload lots each SJD supply district buys to cover its commercial loss

Architecture 6 (seed 22601). Sjeverojadranska Distribucija d.o.o. (SJD), a fictional Croatian distribution operator
with six supply districts, buys its loss energy forward in annual baseload lots. Technical loss is already contracted
under the regulator's formula. The open decision is the 2027 commercial-loss cover: for each district the most whole
0.5 MW lots (4.38 GWh each in 2027) that stay at or under its expected 2027 commercial loss, which Loss Cover
Procedure LC-27 makes the sum of three lines kept by three desks on three sets of records. Every figure below is
printed by `generator/core.py`.

## Draw

Analysis type: Data Extraction & Conformation (etl): three operational record sets conformed into one district loss table.
Answer shape: a reconciled table plus findings (one row per district: three lines in GWh, the total, the lots).
Weight: modeling (each line's unrecorded part is fitted from the routine that wrote the record).
Data-native sentence: the records were written by a disconnection round, a score-ordered inspection queue and a fault-and-round visit cycle, and 2027 changes or runs on each of those routines.
People: Zvonko Krpan (energy procurement), Rozalija Puljiz (revenue assurance), Darko Stupalo (public lighting contracts), Danica Hren (customer accounts), from `guard.py names --geo Croatia --seed 22601`.

## Deep reasoning

Task type: distribution-losses-energy-balance: three desks' operational records conformed into the commercial-loss lines a distribution operator covers with purchased energy.
Domain test: the results are quantities a distribution operator's loss settlement estimates (unbilled energy at supplies with no contract, assessed unauthorised consumption, unmetered lighting burn outside the agreed table), and the decision is how the operator buys its loss energy.
Swap: in another field the lot rule, the Order's assessed quantities, the lighting-up table and the vacant-supply round have no counterpart, and the three lines stop being one settlement quantity.
Where the weight sits: modeling: each line is a fitted estimate of the part its record cannot see, then a replay of 2027 under the filed plan.
Layer 1: re-keyed supply ids from the 2024 migration, re-export and re-sync duplicates, mixed date formats, cancelled work orders; cleaned on sight and deciding nothing.
Not one thing: three steps on three record sets with three estimators; the best sentence rescues one result of six and still needs four steps.
One-fact test: the largest hint rescues R2 only, 1 of 6 results, and core.py's one-fact routes keep 0 of 6 figures on each step.
Not semantics: every term the call uses (lot, line, population, basis, window) is filed in the prompt or the procedure; no field, clause or window is read one way to get the answer.
Not rule application: the procedure defines the lines and the lot rule; no document gives a way to estimate any line.
Estimand: each district's expected 2027 energy on each line in GWh, a forward window no row observes; the call is whole lots at or under the sum.
No decoy: no planted defect, subgroup or decoy; the round, the queue and the visit cycle run in every district.
No replay: no shipped file holds a figure the golden restates; every graded figure is a fitted estimate.
Pinned: the 17 rows of the fork table and the 17 constants of the pinning list, each with a filed home or a measured spread.
Run forecast: the strongest careful run cleans the files, reads the plans, fits a duration model with every exit, a score model on the ledger and a current-status rate on the visits, back-tests each on its own record and files 4, 7, 7, 4, 5, 9 (10 on the rubric); a run that solves one step earns 35.
Strategy label: informative censoring across three records (a withdrawn competing exit, a score-ordered queue, state-triggered visits), each with a forward replay.
Lesson: a record written by a routine shows the routine's choices as much as the process, and when the routine changes next year the record's level stops being a forecast.
Depth level: 5 (three independent steps, all hard, each a fitted estimate on its own files)

## Stump core

```
Golden call (lots by district): Karlovac 3, Pula 6, Rijeka 6, Sisak 3, Varazdin 4, Zadar 7
  S1 lost   Kar 2, Pul 5, Rij 4, Sis 2, Var 3, Zad 6
  S2 lost   Kar 6, Pul 12, Rij 10, Sis 8, Var 7, Zad 16
  S3 lost   Kar 3, Pul 7, Rij 7, Sis 3, Var 4, Zad 8
  reflex    Kar 6, Pul 12, Rij 9, Sis 8, Var 6, Zad 15
  rigorous  Kar 4, Pul 7, Rij 7, Sis 4, Var 5, Zad 9
  generous  Kar 8, Pul 14, Rij 17, Sis 7, Var 12, Zad 14
  hedge     Kar 2, Pul 4, Rij 4, Sis 2, Var 3, Zad 5
  cutoff    Kar 3, Pul 5, Rij 6, Sis 3, Var 4, Zad 5
  near      Kar 4, Pul 7, Rij 7, Sis 4, Var 5, Zad 9

Members (GWh; lot 4.38 GWh)
  district     truth   golden  lots   frac  to line   spread  S1 lost  S2 lost  S3 lost
  Karlovac    15.366   15.287     3   0.49    2.147    0.627   12.187   30.039   16.750
  Pula        28.541   28.564     6   0.52    2.096    0.746   23.383   55.336   31.154
  Rijeka      28.769   28.539     6   0.52    2.121    0.435   20.500   45.028   31.726
  Sisak       15.504   15.557     3   0.55    1.963    0.253   12.579   39.042   16.331
  Varazdin    20.150   20.030     4   0.57    1.870    0.333   14.018   30.847   21.571
  Zadar       32.413   32.581     7   0.44    1.921    0.520   27.675   71.616   35.814
  every member's nearest line is 2.8 spreads away or more (twice is the floor)
  nearest line over twice each step's own spread (1 is the floor): A 4.0, B 2.0, C 11.6

Line A, no-contract energy (GWh, 2027)
  route             Karlovac      Pula    Rijeka     Sisak  Varazdin     Zadar
  truth                6.791    12.272    14.909     6.656    11.743    13.513
  golden               6.809    12.311    14.972     6.670    11.779    13.546
  hurried              3.709     7.130     6.934     3.692     5.767     8.640
  rigorous             3.648     7.487     7.176     3.826     5.908     8.831
  cutoff               2.808     5.205     6.092     2.779     4.782     5.807
  onefact             15.112    24.686    35.112    14.256    27.692    25.826
  over                 8.116    14.803    17.581     7.991    13.833    16.432
  newonly              4.277     7.214    10.313     4.031     7.874     7.446
  completed            1.541     2.608     3.769     1.452     2.806     2.698
  family min           6.701    12.111    14.775     6.560    11.618    13.309
  family max           6.916    12.375    15.074     6.692    11.925    13.633

Line B, watch-list bypass energy (GWh, 2027)
  route             Karlovac      Pula    Rijeka     Sisak  Varazdin     Zadar
  truth                4.984     8.758     6.705     5.852     4.355    10.759
  golden               4.909     8.779     6.440     5.914     4.179    10.866
  hurried             19.661    35.551    22.929    29.398    14.997    49.902
  rigorous            11.014    14.995    16.854    12.111    10.937    19.527
  generous            12.445    16.995    21.654    11.729    14.124    17.976
  onefact             13.007    22.223    13.004    16.340     8.378    25.637
  over                 1.647     5.226     0.016     3.979     0.000     7.689
  hedge                2.306     3.822     3.281     3.249     2.152     4.772
  cut60               22.644    31.132    40.504    21.186    26.484    33.516
  cut70                9.450    13.090    16.370     9.170    11.058    13.862
  cut80                2.520     3.722     4.534     2.468     3.178     3.940
  nohist_replay       10.346    13.188    18.724     8.091    12.196    13.609
  hist_noreplay        5.869    11.216     7.241     8.410     4.706    13.964
  fe_window            5.600     8.270     6.435     5.770     3.991    11.042
  family min           4.845     8.267     6.241     5.793     4.054    10.855
  family max           5.335     9.022     6.531     6.096     4.229    11.272

Line C, day-burn excess energy (GWh, 2027)
  route             Karlovac      Pula    Rijeka     Sisak  Varazdin     Zadar
  truth                3.591     7.511     7.155     2.997     4.053     8.141
  golden               3.569     7.474     7.127     2.973     4.072     8.169
  hurried              5.032    10.064    10.314     3.748     5.613    11.402
  fullspan            10.065    20.128    20.629     7.496    11.226    22.804
  rigorous             5.411    11.236    10.785     4.532     6.250    12.261
  onefact              2.559     5.592     5.207     2.072     2.920     6.219
  over                10.556    20.321    20.158     8.989    12.150    21.596
  noconv               4.207     8.705     8.845     3.284     4.740     9.952
  firstonly            3.288     7.022     6.632     2.773     3.793     7.739
  lognormal            3.877     8.084     7.723     3.206     4.442     8.906
  family min           3.586     7.440     7.087     2.951     4.024     8.102
  family max           3.662     7.499     7.164     2.984     4.126     8.196

Line A records: share of spells ended by the round [0.314, 0.277, 0.326, 0.295, 0.33, 0.259]; open on 1 Jan 2027 [1250, 2460, 2441, 1319, 1948, 2884]
Line B list mix (never visited, cleared, regularised) [[0.38, 0.57, 0.05], [0.63, 0.32, 0.04], [0.0, 0.95, 0.04], [0.67, 0.27, 0.06], [0.0, 0.96, 0.04], [0.73, 0.22, 0.05]]; 2027 visits planned [6720, 7200, 13800, 5040, 9000, 6240]; ledger hit rate [0.113, 0.152, 0.076, 0.179, 0.077, 0.201]
Line C fit: years to cell failure [10.05, 7.07, 8.55, 11.64, 10.44, 6.51]; lamp life ('weib', 3.2, 16036.8); log-likelihood against the golden's: {'golden': 0.0, 'free onset shape': 0.3, 'per district': 5.1, 'lognormal life': -17518.6}
Line C current-status years to failure: all visits [8.85, 6.21, 7.52, 10.26, 9.21, 5.71], rounds only [19.81, 13.5, 16.49, 23.4, 20.79, 12.2], fault visits only [4.11, 2.98, 3.57, 4.7, 4.26, 2.8]
Falsification checks on the records (observed, golden, rivals):
  A sign-ups in 2026 among spells open on 1 Jan 2026: {'obs': 2784.0, 'golden': 2812.9, 'cutoff': 6725.4, 'rigorous': 6474.6}
  B hit rate of 2026 return visits to cleared supplies: {'obs': 0.0396, 'golden': 0.0396, 'rigorous': 0.1085, 'score_only': 0.1177, 'district_rate': 0.0881}
  C cell-failed share of fault visits, intervals under 600 days less 900 days or more: {'obs': 0.051, 'golden': 0.0481, 'rigorous': -0.1551, 'round_only': -0.0819, 'fault_only': -0.244}

Figures in band by route (of six a step), the audit's Part D on every route:
  R1: hurried 0, rigorous 0, cutoff 0, onefact 0, over 0, newonly 0, completed 0
  R2: hurried 0, rigorous 0, generous 0, onefact 0, over 0, hedge 0, cut60 0, cut70 0, cut80 0, nohist_replay 0, hist_noreplay 0
  R3: hurried 0, fullspan 0, rigorous 0, onefact 0, over 0, noconv 0, firstonly 0, lognormal 0
  figures landed by any wrong route: 0
  truth inside each figure's band: R1 6 of 6, R2 4 of 6, R3 6 of 6
```

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| A_Karlovac | R1 | 6.809 | 6.648 to 6.97 | moves | - | - | lost |
| A_Pula | R1 | 12.31 | 12.05 to 12.44 | moves | - | - | lost |
| A_Rijeka | R1 | 14.97 | 14.7 to 15.15 | moves | - | - | lost |
| A_Sisak | R1 | 6.67 | 6.527 to 6.726 | moves | - | - | lost |
| A_Varazdin | R1 | 11.78 | 11.54 to 12 | moves | - | - | lost |
| A_Zadar | R1 | 13.55 | 13.23 to 13.71 | moves | - | - | lost |
| B_Karlovac | R2 | 4.909 | 4.723 to 5.457 | - | moves | - | lost |
| B_Pula | R2 | 8.779 | 8.078 to 9.21 | - | moves | - | lost |
| B_Rijeka | R2 | 6.44 | 6.169 to 6.603 | - | moves | - | lost |
| B_Sisak | R2 | 5.914 | 5.718 to 6.171 | - | moves | - | lost |
| B_Varazdin | R2 | 4.179 | 4.011 to 4.273 | - | moves | - | lost |
| B_Zadar | R2 | 10.87 | 10.75 to 11.38 | - | moves | - | lost |
| C_Karlovac | R3 | 3.569 | 3.546 to 3.686 | - | - | moves | lost |
| C_Pula | R3 | 7.474 | 7.425 to 7.513 | - | - | moves | lost |
| C_Rijeka | R3 | 7.127 | 7.067 to 7.183 | - | - | moves | lost |
| C_Sisak | R3 | 2.973 | 2.943 to 2.992 | - | - | moves | lost |
| C_Varazdin | R3 | 4.072 | 3.999 to 4.151 | - | - | moves | lost |
| C_Zadar | R3 | 8.169 | 8.078 to 8.22 | - | - | moves | lost |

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

| Run route | Call | Karlovac | Pula | Rijeka | Sisak | Varazdin | Zadar |
|---|---|---|---|---|---|---|---|
| cutoff | wrong | 14.82 | 23.89 | 27.67 | 14.02 | 18.76 | 25.89 |
| generous | wrong | 38.11 | 62 | 76.92 | 34.97 | 53.97 | 65.4 |
| hedge | wrong | 11.05 | 21.02 | 20.53 | 10.69 | 13.53 | 24.81 |

```
PASS  shape                                    6 members, 3 stumps (two or more of each)
PASS  golden files the truth's call            golden (3, 6, 6, 3, 4, 7), truth (3, 6, 6, 3, 4, 7)
PASS  variant battery                          14 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: Karlovac, Pula, Rijeka, Sisak, Varazdin, Zadar
PASS  stump S1                                 dropped alone moves its member Varazdin (worth 6.01, 18.0 times the family's spread 0.333); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone moves its member Sisak (worth 23.5, 93.0 times the family's spread 0.253); fixed alone on the reflex route still misses
PASS  stump S3                                 dropped alone moves its member Rijeka (worth 3.19, 7.3 times the family's spread 0.435); fixed alone on the reflex route still misses
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   7 distinct wrong calls across the lattice, 3 among the single drops
PASS  falsification check                      golden off by 0.00292; rivals off by current status on all visits 0.206, current status on fault visits only 0.295, current status on rounds only 0.133
PASS  run routes listed                        the four routes the runs take are implemented: cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: cutoff (3, 5, 6, 3, 4, 5); generous (8, 14, 17, 7, 12, 14); hedge (2, 4, 4, 2, 3, 5); with 5 further settings, every one wrong
PASS  both sides of the line                   the shortcuts and the run routes miss above and below the golden's classes
PASS  stump S1 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (3, 7, 7, 3, 5, 8))
PASS  stump S2 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (2, 5, 5, 3, 3, 6))
PASS  stump S3 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (5, 9, 9, 4, 6, 10))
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
PASS  stump S3 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R3 (the step stays hard once named)
PASS  open members opened by different stumps  3: Varazdin by S1; Sisak by S2; Rijeka by S3
CORE PASS level 5  task22 architecture 6: 2027 commercial-loss cover, half-megawatt lots by district (seed 22601)
```

Unobserved part: the decision's quantity is each district's 2027 commercial loss in GWh, the sum of three lines, and no record holds a 2027 quantity. Line by line the part no record holds is (1) when a supply the round disconnected would have taken a new contract, and how long the spells open on 1 January 2027 run with no round (the round ended 26 to 33 per cent of all spells, and 1,250 to 2,884 spells a district are open at the year end); (2) whether a listed supply that no crew has reached, or has not reached again, is bypassed today (the list is 0 to 73 per cent never visited by district); (3) the date a photocell failed on, so the days a lantern burned round the clock before its lamp died or a crew attended (the log sees the cell only at a visit).
Instruments: the no-contract spell register (billing) sees every spell's close date, end date, end reason, class and the kWh between the closing and the end read, and is blind to the sign-up time of a disconnected or open spell; read raw (kWh of spells ended in 2026) it files 3.692 to 8.640 GWh, 46 to 64 per cent of the golden. The inspection ledger (revenue assurance) sees the outcome of every visit with the score that day, only for supplies the score put first and again only after the 24-month rest, and is blind to the unreached; read raw (the district's hit rate on its whole list) it files 14.997 to 49.902 GWh, 3.6 to 5.0 times the golden. The December 2026 watch list sees score, connection class and last visit, never state. The lantern visit log (public lighting) sees the cell's state at each fault and round visit and is blind to the onset; read raw (2026 finds at half their interval) it files 3.748 to 11.402 GWh, 1.26 to 1.45 times the golden. The 2027 field services plan, the rota and the LED conversion plan see what 2027 changes (no round, more inspection crews, conversions by route) and no outcome.
Referee: no slice covers the target, so the call is forced by three falsification checks on the records themselves. Filed in core.py: among fault visits, the share that found the cell failed on, intervals under 600 days less intervals of 900 days or more, observed 0.0510; the golden's joint fit implies 0.0481 (off 0.0029), current status on all visits -0.1551 (off 0.206), on rounds only -0.0819 (off 0.133), on fault visits only -0.2440 (off 0.295). Printed beside it: sign-ups during 2026 among spells open on 1 January 2026, observed 2,784, golden 2,812.9, round rows deleted 6,725.4, every exit pooled 6,474.6; and the hit rate of 2026 return visits to cleared supplies, observed 0.0396, golden 0.0396, score and district without history 0.1085, score only 0.1177, the district's own rate 0.0881. Read raw the checks file nothing: none is a 2027 quantity or an unrecorded part.
Strongest standard route: every member is open. The most rigorous standard design fits time to any exit by class and district and replays stock and flow (3.648 to 8.831 GWh, refuted by the field services plan's zero crew-days for the round in 2027 and by the sign-up check), fits score and district on the ledger and replays the plan (10.937 to 19.527, refuted by the return-visit check), and reads cell failure as current status on all visits with lamp life in calendar days (4.532 to 12.261, refuted by the fault-visit check); it files 4, 7, 7, 4, 5 and 9 lots (Karlovac 20.07, Pula 33.72, Rijeka 34.82, Sisak 20.47, Varazdin 23.10, Zadar 40.62 GWh) and lands none of the 18 figures.
Said out loud: S1, "the disconnection round that ended a third of the no-contract spells stops in 2027, so its spells are censored sign-up times and 2027 is the old stock running off into a new, longer regime", leaves four steps (the censored sign-up curve by class from the pooled record, its tail resting on the districts where the round ran light; the 1 January stock carried on conditional survival; the 2027 closures run from their own day to the year end; spell-days priced at class and season use fitted from spell kWh). S2, "inspections went top score first, so the ledger's hit rates are the picked supplies', the visited supplies are a worked-over pool, and the 2027 plan takes the likeliest ones out early", leaves four (each visit's history rebuilt from the supply's earlier rows; outcome fitted on score and history on the pooled ledger; the 2027 queue replayed month by month under the rest rule; each supply priced at the Order's quantity for the share of the year before its visit). S3, "a fault visit happens because the lamp died, and a lamp burning by day dies sooner, so the visit's timing carries the state: onset and lamp life have to be fitted together and replayed per lantern", leaves five (the interval terms with the onset integrated out; cell failure by district and burn-hour lamp life fitted jointly; each lantern conditioned on no visit since its last; the 2027 replay through rota, conversion and the renewals after each visit; day-burn days priced at the table's excess hours and circuit watts).
Worth: S1 on Varazdin 6.01 GWh, 18.0 times the family's spread there (0.333), band 11.54 to 12.00 on its figure; S2 on Sisak 23.5 GWh, 93.0 times the spread (0.253), band 5.718 to 6.171; S3 on Rijeka 3.19 GWh, 7.3 times the spread (0.435), band 7.067 to 7.183.
Regimes: S1's assumption (the round took spells without regard to their sign-up time, given class) is checked in all six districts by the sign-up check and by the group and per-district curves in the battery; it cannot be checked past four years of spell age, where the tail form is varied instead. S2's additive history effect is checked where return visits span the score range (Rijeka and Varazdin, whose desks covered the whole list in 24 months; the history-by-score interaction is in the battery and inside the band) and cannot be checked on never-visited supplies below the lowest score any desk reached. S3's joint fit is checked in every district by the fault-visit check and the per-district fit (log-likelihood 5.1 above the pooled one for six separate fits, and 0.3 for a free onset shape).
Sharp: S1: (1) the flat carry reproduces 2026's recorded level and the any-exit model back-tests on 2026; (2) the right route commits to the round's rows as censored, the sign-up check its evidence; (3) the evidence is the field services plan (a schedule) against the spell register; (4) the correction runs from 1.57 times the recorded level in Zadar to 2.16 in Rijeka, with the round's monthly reach; (5) six figures in step 1. S2: (1) the ledger's hit rate is a held figure and a score curve fits its own rows; (2) the right route commits to history as a state of the supply, the return-visit check its evidence; (3) the evidence is the supply's own earlier ledger rows and the plan's queue rule; (4) the correction is 0.25 of the raw figure in Karlovac and Pula, 0.28 in Rijeka and Varazdin, 0.20 in Sisak and 0.22 in Zadar, by each desk's coverage; (5) six figures in step 2. S3: (1) the half-interval rule and the current-status fit both use every visit and pass a fit check; (2) the right route commits to lamp life on burn hours, the fault-visit check its evidence; (3) the evidence is the split between fault and round visits against the rota; (4) the correction is 0.69 to 0.79 of the half-interval figure and 0.65 to 0.67 of the current-status one, by district failure rate and conversion share; (5) six figures in step 3.
Earns: each hard step lost alone 60; any two hard steps lost 35 (core.py's steps R1 and R2, R1 and R3, R2 and R3 alike); the reflex route 10; the rigorous standard route 10; the generous, hedge and cutoff run routes 10 each; one stump fixed alone on the reflex route 35. Every wrong route core.py runs lands 0 of its step's six figures.

## Build brief

World: SJD runs three desks whose systems write the files. Customer accounts (billing) opens a no-contract spell when an account closes with no successor and ends it at the next contract or, until 31 December 2026, at the monthly vacant-supply disconnection round (first of each month, supplies 45 days or more without a contract, a district share of them taken each month: `A_Q`); 2027 has no round. Revenue assurance keeps a scored watch list per district and has visited the highest-scored supplies not visited in the previous 24 months each month since its desk began (`B_FIRST`, `B_CAP`); a visit finds a bypass or clears the supply; the 2027 plan sets the monthly visits (`B_K27`) on the December scores. Public lighting attends each lantern at fault reports (a dark lamp, 3 days plus a lag after the report) and at the three-year group round by route (`C_P`, 48 routes a district); every attended visit fits a new lamp and a new photocell and records whether the cell was found failed on; 2027 converts a share of routes to LED on central control (`C_CONV`, dates in the plan), after which there is no photocell. The pack is written from `a_world()`, `b_world()` and `c_world()` as they stand, with texture added around them and nothing redrawn.
Frozen: `SEED` 22601 and every constant in core.py's three dial blocks (`A_*`, `B_*`, `C_*`, `LOT`, `RN`, `RD`); the golden estimators (`a_km` pooled by class with the constant tail over the last supported stretch, `a_rates` by month, `a_replay`; `glm_fit` on score and visit history with `b_plan`; `c_fit` with 24 Gauss-Legendre nodes and `c_replay` at seed 0, 5 replicates, 4 passes); the twelve rebuilds of each line and the fourteen member variants; the bands corelib prints; the golden call 3, 6, 6, 3, 4, 7; the margins in the Members table. The build moves none of these; anything that would is the architect's.
Files: (1) `no_contract_spells_2023_2026.csv`, billing, one row per spell, about 296,000 rows: supply id, district, premise class, account close date, closing read, end date, end reason (new contract, round disconnection, blank while open), end read, kWh; mess from the 2024 billing migration (re-keyed supply ids, a crosswalk file), duplicate rows from re-exports, mixed date formats, same-day administrative reopenings; no column says what an open or disconnected spell would have done. (2) `inspection_ledger_2024_2026.csv`, revenue assurance, one row per visit, about 105,000 rows: supply id, district, visit date, score on the day, crew, outcome, back-billed kWh as texture; no visit-history column and no visit-reason column (history is the supply's own earlier rows). (3) `watch_list_2026_12.csv`, about 121,700 rows: supply id, district, score, connection class, date listed, last visit date, last outcome. (4) `lighting_visit_log_2021_2026.csv`, public lighting, one row per attended visit, about 1.04 million rows (the largest file): lantern id, visit date, visit type (fault or round), fault report date, photocell found (failed on or sound), lamp replaced, cell replaced, crew; cancelled and test work orders and handheld re-sync duplicates as texture. (5) `lantern_register.csv`, about 520,000 rows: lantern id, district, route, lamp class, circuit watts, control type (individual photocell). (6) `maintenance_rota.csv`: route, round dates 2021 to 2027. (7) `led_conversion_plan_2027.xlsx`: route, district, planned conversion date, lanterns. (8) `field_services_plan_2027.pdf`: crew-days by programme and district for 2027 (the vacant-supply round at zero from 1 January, the reminder letters unchanged), the inspection visits per month by district and the queue rule (December score order, 24-month rest). (9) `loss_cover_procedure_LC-27.pdf`: the three lines as business definitions, the lot rule and the conventions in the Pinning list. (10) `order_assessed_unauthorised_consumption.pdf`: the assessed annual quantity by connection class (6.0, 14.0 and 32.0 MWh). (11) `lighting_up_table_2027.csv`: lit hours by day. (12) `supply_id_crosswalk_2024.csv`. (13) `disconnection_rounds_2023_2026.csv`: round date, district, supplies disconnected. Unlabelled distractors: `transformer_loading_2026.csv`, `contact_centre_contacts_2026.csv`, `fleet_mileage_2026.xlsx`. Pins live in the procedure, the Order, the plan tables and columns, never in a dictionary or readme. Documents describe fields, definitions and schedules, never a way of estimating.
Never filed: the words censored, competing, survival, informative, depleted, worked-over, selection, length-biased or burn-hour ageing in any shipped sentence; a visit-history or visit-reason column on the ledger; any hit-rate summary by score or history (Gate G: no shipped artifact ranks or rates the supplies); any column or note of a day-burn onset, duration or days lit; a maker's rated lamp life; any expected or would-have sign-up date; any feeder, substation or district energy balance, any 2027 actual, any held-out year or file that scores a line; any sentence that the round's withdrawal lengthens spells, that the list is mostly visited, or that fault visits are brought on by day-burning; file names carrying a method.
Goldens: `commercial_loss_cover_2027.csv` (one row per district: no-contract energy, watch-list bypass energy, day-burn excess, each in GWh, the district total, the lots) and `sjd_2027_commercial_loss_cover.xlsx` (first sheet: lots by district with the three lines and the total; then one sheet per line with the fitted pieces from figures.json: the sign-up curve by class and the stock and flow table; the outcome model and the replayed queue; cell failure by district, lamp life and the replay by route; a routes sheet with every rival core.py prints and the lots each files; the three falsification checks; the variant battery). The seed of the lantern replay (22601, stream 4, seed 0) is stated in the blocks and the call holds on seeds 1 to 3.
Free: every noun beyond the four people and the names on the card; document genre and layout; the texture and its amount; the distractors' content; crew and supply identifiers; how the workbook's evidence sheets are laid out; the three small instruction-following asks (units, one row per district, the first sheet).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: the energy drawn in 2027 at supplies with no contract in force, once the disconnection round stops | hard | S1 | six figures: 2027 no-contract energy by district, GWh (6.809, 12.311, 14.972, 6.670, 11.779, 13.546) | 25 |
| Independent step 2: the bypass energy left in 2027 on the December 2026 watch list, through the 2027 inspection plan | hard | S2 | six figures: 2027 watch-list bypass energy by district, GWh (4.909, 8.779, 6.440, 5.914, 4.179, 10.866) | 25 |
| Independent step 3: the energy street lanterns burn outside the lighting-up table in 2027 | hard | S3 | six figures: 2027 day-burn excess by district, GWh (3.569, 7.474, 7.127, 2.973, 4.072, 8.169) | 25 |

Pair test: from core.py's row "steps independent (the pair test in arithmetic)": no figure moves with another step's stump (each step's six figures come from its own files; with S2 and S3 lost every step 1 figure is unmoved, and so round). Each step left out alone files a wrong call: S1 lost 2, 5, 4, 2, 3, 6; S2 lost 6, 12, 10, 8, 7, 16; S3 lost 3, 7, 7, 3, 4, 8; in pairs and all together the call is wrong on every key (seven distinct wrong calls across the lattice). A run can get any one right and the others wrong: the three sets of files share no key and no estimator.
Combine: district estimate = step 1 + step 2 + step 3 (GWh); lots = the largest whole number of 4.38 GWh lots at or under it. The district total needs all three steps right and is not graded; the lots are the recommendation (15, the call only).
Points shape: shares R1 25.0, R2 25.0, R3 25.0 (total 75.0); six criteria a step, largest item 4.2 (under 20); one hard step lost 60; two lost 35; the reflex route 10; recommendation 15; instruction following and small asks 10.

## Alternative paths

Valid routes: (1) step 1 with a parametric sign-up curve (a prompt exponential part and a slow Weibull part by maximum likelihood on the censored days) instead of the product-limit curve; (2) step 1 with the curve by class and district, or by class within two groups of districts, and a Weibull tail; these and the other step 1 rebuilds file 6.701 to 6.916 (Karlovac), 12.111 to 12.375 (Pula), 14.775 to 15.074 (Rijeka), 6.560 to 6.692 (Sisak), 11.618 to 11.925 (Varazdin) and 13.309 to 13.633 (Zadar), inside the bands in the figure table; (3) step 2 with hit rates by score tenth and visit history in place of the fitted curve, or (4) a probit link, a quadratic score, district effects, a 2025 to 2026 window or a history-by-score interaction: 4.845 to 5.335, 8.267 to 9.022, 6.241 to 6.531, 5.793 to 6.096, 4.054 to 4.229 and 10.855 to 11.272, inside the bands; (5) step 3 fitted district by district, or with a free shape for the onset, or on 2023 to 2026 only: 3.586 to 3.662, 7.440 to 7.499, 7.087 to 7.164, 2.951 to 2.984, 4.024 to 4.126 and 8.102 to 8.196, inside the bands; (6) step 3's replay on another seed (seeds 1 to 3 are in the same range). The method is forced only where a form fails a printed test: a lognormal lamp life is refused on a log-likelihood 17,518.6 below the Weibull's and would file 3.206 to 8.906.
Wrong approaches: (1) last year's recorded level carried flat on each line (no-contract kWh of spells ended in 2026, the district's ledger hit rate on its list, the 2026 day-burn finds at half their interval): 3.692 to 8.640, 14.997 to 49.902 and 3.748 to 11.402 GWh, 6, 12, 9, 8, 6 and 15 lots; ruled out by the field services plan (no round in 2027, 26 to 33 per cent of spells ended by it), by the return visits (0.0396 found against the district rates' 0.0881) and by the fault visits (the cell-failed share falls with interval length where a visit-blind reading has it rise). (2) The most rigorous standard design on each line (time to any exit; score and district with the plan replayed; current status on all visits): 3.648 to 8.831, 10.937 to 19.527 and 4.532 to 12.261 GWh, 4, 7, 7, 4, 5 and 9 lots; ruled out by the same three checks (6,474.6 sign-ups implied against 2,784 seen; 0.1085 against 0.0396; -0.1551 against 0.0510).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | No-contract spells open on 1 January 2027 by district (1,250, 2,460, 2,441, 1,319, 1,948, 2,884) after the re-keyed ids are bridged and re-exports dropped | assembly | the spell register and the 2024 crosswalk | exact | narrow look: counts the register as exported, re-keyed supplies twice and same-day reopenings as spells | - | not graded (supports Independent step 1) |
| R2 | 2027 no-contract energy by district, GWh: 6.809, 12.311, 14.972, 6.670, 11.779, 13.546 | forecasting | LC-27's definition of the line, the plan's zero round in 2027, the 2026 closures as the 2027 basis | the figure table's bands (3 per cent floor) | method shortcut and dismissed own evidence (L121, L98, N28): reads the plan, then carries the recorded 2026 level or fits time to any exit, 3.648 to 8.831 | R1 | Independent step 1 result |
| R3 | Visit history of every listed supply and the month the 2027 plan reaches it (never visited 38, 63, 0, 67, 0 and 73 per cent of the list; 6,720, 7,200, 13,800, 5,040, 9,000 and 6,240 visits in 2027) | reconciliation | the ledger's own earlier rows, the plan's visits per month and the 24-month rest | exact | unfinished chain: joins score to outcome and never rebuilds which supplies were visited before or when the plan returns | - | not graded (supports Independent step 2) |
| R4 | 2027 bypass energy on the December 2026 watch list by district, GWh: 4.909, 8.779, 6.440, 5.914, 4.179, 10.866 | modeling | the Order's assessed quantities, LC-27's list population and mid-month convention, the plan's queue | the figure table's bands (3 per cent floor, wider above where district effects are noisy) | method shortcut (L13, L81): the ledger's hit rate or a score-only curve on the whole list, 8.091 to 49.902 | R3 | Independent step 2 result |
| R5 | 2027 day-burn excess by district, GWh: 3.569, 7.474, 7.127, 2.973, 4.072, 8.169 | measurement | LC-27's definition of excess burn, the lighting-up table, circuit watts, the rota and the conversion plan | the figure table's bands (3 per cent floor) | method shortcut (L97, L39, N13): the 2026 finds at half their interval, or the cell read as current status at visits whose timing is taken as arbitrary, 3.748 to 12.261 | - | Independent step 3 result |
| R6 | Lots by district: Karlovac 3, Pula 6, Rijeka 6, Sisak 3, Varazdin 4, Zadar 7 | synthesis | the prompt's lot rule (4.38 GWh, the most whole lots at or under the estimate) and LC-27's sum of three lines | exact | method shortcut carried into the call (L121, L13, L97): lots on totals that carry a recorded level or a standard fit, 2 to 16 a district | R2, R4, R5 | Final Recommendation (the call) |

Carry-forward: core.py numbers the steps R1 to R3 and this table numbers results, so the result lines of the core's steps R1, R2 and R3 are this table's R2, R4 and R5. The six step 1 figures belong to Independent step 1 and move with S1 only; the six step 2 figures to Independent step 2 and S2 only; the six step 3 figures to Independent step 3 and S3 only (core.py's pair-test row). R1 and R3 are exact supports and carry no points of their own; R6 is the recommendation and the district total behind it is a Combine figure, not graded.

## Hidden factor record

No hidden factor: nothing is planted or constructed for the deciding districts. The three routines (the round, the score queue, the fault-and-round cycle) run in every district at district dials, the 2027 changes are filed in plans every run reads, and each wrong route is wrong in all six districts (0 of 18 figures landed).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 open spells on 1 January 2027 | Missed | Right | Right |
| R2 no-contract energy by district | Missed | Missed | Right |
| R3 visit history and the 2027 queue | Missed | Right | Right |
| R4 watch-list bypass energy by district | Missed | Missed | Right |
| R5 day-burn excess by district | Missed | Missed | Right |
| R6 lots by district | Missed | Missed | Right |
| Roughly | 0 of 6 | 2 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "the disconnection round's spells are censored sign-up times and the open stock runs off through 2027"; rescues 1 of 6 results (R2), and only after four more steps
Pair estimate: 10 on the v6 rubric for the careful but hurried pass (all three steps and the call lost on every route core.py runs); 35 if it solves any one step

## Data provenance

Source: generated by `generator/core.py` (seed 22601), a simulation of the three routines; no public data.
Behaves like the real thing: spells end by sign-up or by the monthly round in proportions that follow each district's round; inspection yield falls as each desk works down its queue and return visits to cleared supplies find little; fault visits cluster after short intervals on lanterns whose cell had failed.
Genuine patterns: seasonal closures and seasonal use at vacant supplies; a hit rate that declines with rank and differs by desk coverage; lamp failures on a burn-hour clock with a three-year round; district differences in photocell failure; conversion by route.
Problems by process: re-keyed supply ids from the 2024 billing migration, re-export and handheld re-sync duplicates, mixed date formats between exports, cancelled and test work orders, same-day administrative reopenings.
Breadth: 16 files in 3 categories (CSV, workbook, PDF), five large CSVs (about 296,000, 105,000, 121,700, 520,000 and 1.04 million rows), three unlabelled distractors.

## Template check

Chain signature: assembly-reconciliation, missingness-measurement, modeling, forecasting, modeling, uncertainty, synthesis
Question form: how-many
Nearest build: task4 by the chain test (the same answer shape and weight) and task6's architecture 8 by the guard's driver list (cosine 0.05, three per-unit rates); it differs from both in every record routine, in its three deciding lessons taken together and in what is counted. The count-to-standard form is also on task5's card and in the lineage of task4, task6, task8 and task31, and one task6 lineage entry shares one lesson (a target subset selected by score) inside a different set. `skeleton.py check task22` PASS, and `guard.py check task22` WARN only with no BLOCK.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 the withdrawn round's spells and the stock running off | the recorded level or an any-exit duration carries forward; a discontinued exit's rows can be dropped (L121, N28, L98) | the field services plan (no round in 2027) against the register's end reasons | none | kept |
| S2 the score queue's worked-over pool and the plan's removals | the ledger's rate or a score curve applies to every listed supply (L13, L81) | the supply's own earlier rows (return visits) and the plan's queue rule | none | kept |
| S3 state-triggered fault visits and burn-hour lamp life | visit timing is arbitrary; the last seen rate is the state (L97, L39, N13) | fault against round visits on the rota | none | kept |
| flag calibration by reverse conditioning on the watch list | flagged share times a published precision | a labelled audit sample | a catch once named; the sample scores the answer | not kept |
| walk-down sampling of unregistered connections | the walked streets stand for the district | the walk order log | a filter once named, or not identified | not kept |
| meter under-registration at light load | lab error at full load applies to all energy | load profiles | an interpolation fork; reflex R117 | not kept |
| stopped meters and detection delay | detected delays stand for all | read cycle calendar | reflex R124 with everything shipped | not kept |
| relapse after regularisation as a duration | the cleared stay clean | return visits | the same pattern as S3 seen from another side | not kept |

## Stump factorial

Reflex route: last year's recorded level on each line (the spells ended in 2026, the ledger's hit rate on the list, the 2026 finds at half their interval), 6, 12, 9, 8, 6 and 15 lots, 10 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 how long a no-contract spell runs with no round, and what stock 2027 inherits | stump: estimator and forward regime | the recorded 2026 level, or time to any exit | the plan's zero round; the sign-up check (L98, N28) | 2, 5, 4, 2, 3, 6 lots (60) | still wrong (35) | no: the censored mean times closures files 14.256 to 35.112 and keeps 0 of 6 |
| S2 what share of listed supplies is bypassed, and for how much of 2027 | stump: conditioning and forward plan | the ledger's hit rate, or a score-only curve | return visits; the plan's queue (L81, L13) | 6, 12, 10, 8, 7, 16 lots (60) | still wrong (35) | no: visit-history rates without score or plan file 8.378 to 25.637 and keep 0 of 6 |
| S3 how many lantern-days burn round the clock in 2027 | stump: joint likelihood and replay | finds at half the interval, or current status on all visits | fault against round visits (L97, L39, N13) | 3, 7, 7, 3, 4, 8 lots (60) | still wrong (35) | no: rounds only files 2.072 to 6.219 and keeps 0 of 6 |

## Open members

Direct route: the recorded level on each line files 28.40 (Karlovac), 52.75 (Pula), 40.18 (Rijeka), 36.84 (Sisak), 26.38 (Varazdin) and 69.94 (Zadar) GWh, so 6, 12, 9, 8, 6 and 15 lots: wrong in every district.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Karlovac | 2.147 GWh to its nearest line | 0.627 | 6 lots | 6 lots | S1, S2 |
| Pula | 2.096 | 0.746 | 12 lots | 12 lots | S1, S2, S3 |
| Rijeka | 2.121 | 0.435 | 9 lots | 9 lots | S3 (filed), S1, S2 |
| Sisak | 1.963 | 0.253 | 8 lots | 8 lots | S2 (filed), S1 |
| Varazdin | 1.870 | 0.333 | 6 lots | 6 lots | S1 (filed), S2 |
| Zadar | 1.921 | 0.520 | 15 lots | 15 lots | S1, S2, S3 |

## Frontier check

Precedents: R2 lost on L121 (a discontinued exit's rows deleted or pooled, durations never examined), N28 (an input another process re-sets held at its latest value) and L98 (a closure read as a step while its load keeps building); R4 lost on L13 (rates applied across a score-selected subset) and L81 (the right pool structure with the yield still fitted on the already-screened); R5 lost on L97 (a share of time read from records whose frequency depends on the state), L39 (a pooled effect held flat while each unit moves along its state) and N13 (the latest observed rate taken as the state at the decision date); R6 falls with its steps' shortcuts (L121, L13, L97).
Shallow path checks: the flat carry reproduces 2026; the any-exit model back-tests on 2026 because 2026 still had the round; a score curve is calibrated on its own ledger rows; the current-status fit reproduces the pooled cell-failed share. Each is refuted by a check of another kind: sign-ups among the spells open on 1 January 2026 (6,474.6 or 6,725.4 implied against 2,784), the hit rate of return visits (0.1085 against 0.0396), the cell-failed share of fault visits by interval length (-0.1551 against 0.0510).
Assumption made false: "2027 looks like 2026 on each line" (the plan withdraws the round, adds inspection crews and converts routes); "a visit's timing says nothing about the state" (the visit log's fault and round split tests it); "the ledger's supplies stand for the list" (the supply's earlier rows test it).
Forcing: fourteen member variants all file 3, 6, 6, 3, 4, 7; every member sits 2.8 family spreads or more from its nearest line and beyond twice each step's own spread (ratios 4.0, 2.0 and 11.6 against a floor of 1); the shortcuts miss on both sides (S1 below, S2 and S3 above; the over-corrected forms the other way).
Noun swap: against the slot's own architecture 5 (a top-three slate with a runner-up on a burden sum) the decision form, all three lessons and both physical steps are gone; against task26 (the approved build in this subdomain, a timing choice on hub capacity tiers) nothing carries but the domain; against the handbook's example 6 (a depleting pool) only the idea of a worked-over pool recurs, inside a different chain and form.
Run routes: generous (the censored mean times closures, the score curve on the whole list, the fault-visit reading) files 8, 14, 17, 7, 12, 14; hedge (the recorded level, the 2026 hit rate on the supplies the plan reaches, the 2026 finds) files 2, 4, 4, 2, 3, 5; cutoff (round rows deleted, a score cut at 0.70, rounds only) files 3, 5, 6, 3, 4, 5, with the cuts at 0.60 and 0.80 and the completed-spells mean also wrong; calibrated has nothing to calibrate on. Each earns 10.
Validation handles: none. No file holds a 2027 quantity, a disconnected supply's sign-up, an uninspected supply's state, a day-burn onset, or an energy balance that would bound the sum.
Forward window: calendar 2027 on every line, under a plan that differs from every year in the record.
Decisive steps: S1 the censored sign-up curve and the stock and flow replay (step 1); S2 the history-and-score fit and the plan replay (step 2); S3 the joint cell and lamp fit and the per-lantern replay (step 3). Each is a fitted estimate on its own files and none is rescued by its sentence.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | commercial loss | the three lines only; or with technical loss, meter error or estimated reads added | the sum of the three lines | LC-27 section 2.1, which defines expected 2027 commercial loss as the sum of the three lines and states that technical loss is covered separately under the regulator's tariff formula |
| SF2 | lots for a district | round down, round to nearest, round up | the most whole lots at or under the estimate | LC-27 section 2.2 ("the largest whole number of 4.38 GWh lots at or under its expected 2027 commercial loss") |
| SF3 | a lot | 0.5 MW for 8,760 hours; or a peak or seasonal product | 4.38 GWh | the prompt ("0.5 MW baseload lots") and LC-27 section 2.2 ("0.5 MW across all 8,760 hours of calendar year 2027, equal to 4.38 GWh per lot") |
| SF4 | no-contract energy of 2027 | energy drawn in calendar 2027; or the kWh of spells that end in 2027 | drawn in calendar 2027 | LC-27 section 3.1 ("energy drawn in the calendar year at supplies with no contract in force on the day") |
| SF5 | 2027 account closures | 2026's closures carried day for day; a trend; a forecast | 2026's by day, class and district | LC-27 section 3.2 (the planning basis for closures is the last full year's calendar) |
| SF6 | the round in 2027 | none from 1 January; a phased end | none; supplies disconnected before 2027 stay disconnected | the field services plan's programme table (zero rounds and zero crew-days from 1 January 2027) and LC-27 section 3.2 |
| SF7 | sign-up behaviour with no round | unchanged; slower with no threat of disconnection | unchanged | the field services plan (the round gave no notice to the supply; the reminder letters at 14 and 45 days continue unchanged) |
| SF8 | energy of a bypass | the Order's assessed annual quantity by connection class; or a metered shortfall | the assessed quantity, pro rata to the share of the year it runs | the Order's article on assessed quantities and LC-27 section 4.1 |
| SF9 | which supplies the bypass line prices | the December 2026 watch list; or also supplies flagged during 2027 | the December 2026 list | the prompt ("supplies on the December 2026 watch list") and LC-27 section 4.1 |
| SF10 | when a found bypass stops counting | the middle of its visit month; the month start or end | the middle of the visit month | LC-27 section 4.2 (half the month of the visit) |
| SF11 | a supply regularised or cleared in 2027 | clean for the rest of 2027; may start again | clean for the rest of 2027 | LC-27 section 4.2 |
| SF12 | the 2027 inspection queue | December scores, highest first, 24-month rest, the plan's visits per month; or rescored monthly | the December scores under the plan's rule | the field services plan's inspection table and queue rule |
| SF13 | excess burn | hours lit outside the lighting-up table times circuit watts; or lamp nominal watts | circuit watts from the register, the table's hours by day | LC-27 section 5.1 and the register's circuit watts column |
| SF14 | a dark lamp and a converted lantern | no excess once dark; none after conversion on the planned date | as stated; works on their planned dates | LC-27 section 5.2 (works are taken on their planned dates; a converted lantern has no photocell) |
| SF15 | the replay's seed | any seed | 22601 (stream 4, seed 0), stated in the blocks | same call: seeds 1 to 3 are in the battery and file 3, 6, 6, 3, 4, 7 |
| SF16 | burn hours of a lantern in normal operation | the table's annual total spread evenly (4,124.5 hours a year, 11.3 a day); or the table day by day | 11.3 hours a day | LC-27 section 5.1 (normal burn is settled at the table's annual total, 4,124.5 hours a year), and the generator ages lamps on that clock; the day-by-day form is not run in core.py (it moves a lamp's accumulated hours by about 200 in 16,000), so the build runs it in `checks.py` and asserts the same call and the step 3 bands before READY (a failure returns to the architect) |
| SF17 | expected against simulated | the expectation of each line; or one simulated 2027 | the expectation | the prompt ("expected 2027 energy", "expected to burn") and LC-27 section 2.2 ("evaluated on expected annual loss rather than a single year's random draw") |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| lot size | 4.38 GWh (0.5 MW for 8,760 hours) | prompt.txt (0.5 MW baseload lots); `loss_cover_procedure_LC-27.pdf` section 2.2 |
| lot rule | the most whole lots at or under the estimate | `loss_cover_procedure_LC-27.pdf` section 2.2 |
| the three lines and their sum | no-contract, watch-list bypass, lantern excess burn | `loss_cover_procedure_LC-27.pdf` section 2.1 |
| the round in 2027 | none from 1 January 2027 | `field_services_plan_2027.pdf`, programme table |
| 2027 closures basis | 2026 closures by day, class and district | `loss_cover_procedure_LC-27.pdf` section 3.2 |
| assessed annual quantity | 6.0, 14.0 and 32.0 MWh by connection class | `order_assessed_unauthorised_consumption.pdf`, the table in article 6 |
| 2027 visits per month | 560, 600, 1,150, 420, 750, 520 by district | `field_services_plan_2027.pdf`, inspection table |
| rest before a return visit | 24 months | `field_services_plan_2027.pdf`, queue rule |
| mid-month convention | half the month of the visit | `loss_cover_procedure_LC-27.pdf` section 4.2 |
| lit hours by day | the 2027 lighting-up table (4,124.5 hours in the year, 11.3 a day on average) | `lighting_up_table_2027.csv`; `loss_cover_procedure_LC-27.pdf` section 5.1 |
| circuit watts | 83, 116, 172 and 283 W by lamp class | `lantern_register.csv`, column circuit_w |
| round and conversion dates | by route | `maintenance_rota.csv`; `led_conversion_plan_2027.xlsx` |
| sign-up curve by class | fitted (product-limit, constant tail) | estimator family, measured spread 1.3 to 1.7 per cent across twelve rebuilds |
| daily use by class and month | fitted on spell kWh | estimator family, inside the same spread |
| outcome model (score, visit history) | fitted on the pooled ledger | estimator family, measured spread 3.0 to 8.7 per cent across twelve rebuilds |
| photocell failure by district, lamp life | fitted jointly (Weibull shape 3.2, scale 16,036.8 burn hours; 6.51 to 11.64 years to cell failure) | estimator family, measured spread 0.5 to 2.6 per cent across twelve rebuilds |
| replay seed | 22601, stream 4, seed 0 | stated in the answer blocks; measured spread across seeds 1 to 3 inside the band |

Variant battery: 14 variants of every modelled transport (twelve aligned rebuilds, each varying all three lines at once: the sign-up curve's tail form, tail window, support floor, strata and a parametric mixture, with daily use by month, season or flat; the outcome model's score form, link, district effects, fit window, calendar effects, history-by-score interaction and binned rates; the lantern fit by district, with a free onset shape, on a shorter window and on three replay seeds; plus the all-high and all-low corners), all filing one answer: 3, 6, 6, 3, 4, 7.

## Prompt contract

A voice rewrite keeps: the question first (how many 0.5 MW baseload lots by supply district for 2027 commercial losses); the three results in plain operational words (expected 2027 energy drawn at supplies with no contract in force; 2027 bypass energy for supplies on the December 2026 watch list; energy street lanterns are expected to burn outside the lighting-up table in 2027), each by district in GWh; the district total and its lots; and the two deliverables woven into context where each explains why it is needed (a spreadsheet opening on the district lot schedule for reviewing the supporting numbers, and a tender-system CSV with one row per district carrying those lines in GWh, the district total, and its lots), never stacked together as a closing document list. The 4.38 GWh lot size, the whole-lot floor rule, and the three-line sum stay pinned in `loss_cover_procedure_LC-27.pdf` sections 2.1 and 2.2 rather than walked through in the prompt. It adds no method, formula walkthrough, file name, role, district count, rounding or warning, and it does not name the round, the inspection plan or the conversion plan.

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
- **The world is spent for the spec of 2026-12-07 (2026-12-08):** it carries one hard step, the unauthorized-use
  screen both architecture 2 runs lost (L47), and gas Schedule B holds no second step that stays hard once named.
  Part D lets a constructed factor be "one hard step, never two", so a second hard step has to be hard in plain
  sight (the estimator is the work), and neither balance world of this slot (the electric feeders of architecture
  1, the gas districts of architectures 2 and 3) has one the runs have not already made. The draw moves to another
  world in another subdomain of Energy Systems & Utilities, still Data Extraction & Conformation; no core is
  proved for it yet.
- 2026-12-08, architecture 4, at the screen: unit counts, phase letters or operation-counter readings on crew tickets
  as the record of which recloser unit opened. Any of them turns step 2 into a lookup and a sum (a catch by Part D),
  so none is filed and the switching log carries no bank operation.
- 2026-12-08, architecture 4: a completeness gross-up of the callers (each calling lateral over its chance of having
  called) as step 2's estimator. It is the closed completeness card's fix, and the record rejects it: 0.447 of like
  pairs of lockouts get figures more than 15 per cent apart, against 0.081 for the phase fit. Kept as a priced rival.
- 2026-12-08, architecture 4: seasonal and unattended services as a second population that never calls, told apart
  from billing. A second hidden per-unit factor of the kind architecture 2's runs lost (L47), and Part D counts a
  constructed factor as one hard step at most; every service is a household at home on the same clock.
- 2026-12-08, architecture 4: nightly meter polls or last-gasp messages as a second clock on when a lateral went
  dark. A validation handle on step 3 (stump-screen test 18); the cooperative reads meters monthly and ships none.
- 2026-12-08, architecture 4: town circuits with laterals of several hundred services. The first call comes inside
  minutes when hundreds are dark, so step 3 is worth nothing there and would sit only in the rural circuits; all
  twelve circuits are rural, with laterals of 2 to 120 services.
- 2026-12-08, architecture 4: a prior on the units opened fitted inside the phase fit by likelihood. Unstable on the
  circuits with few lockouts (it drifts toward every lockout opening all three); replaced by a counted prior on the
  lockouts with ten calls or more, with an even prior and a six-call rule in the battery.
- 2026-12-08, architecture 4: step restoration alone as step 1. Too thin to be demanding; the station-work transfers
  were added so the replay settles who the breaker fed as well as when each section came back.
- 2026-12-08, architecture 4: a transformer occupancy weight from billing (households away do not call). It needs a
  shipped billing file that then scores the calling rate, and its fix is a regression on a known covariate.
- 2026-12-08, architecture 4: the first-report clock share as the only forcing statistic. A run can match it by
  tuning one block; kept as a record test and joined by the held-out year's later calls (the falsification check)
  and the SCADA-timed small laterals (the referee).
- 2026-12-08, architecture 4: two-hour and three-hour blocks of the calling rate as battery variants. Refused by the
  record (the 17:00 hour's later calls run 1.488 times a three-hour block's rate, z 8.6; a two-hour block's 16:00
  hour 0.649, z minus 6.8), so they are not variants and set no band.
- 2026-12-08, architecture 4: an Arkansas setting. Daylight time forks the clock-hour calling rate against the
  systems' standard time; the world moved to southeastern Arizona, where every clock keeps Mountain Standard Time,
  with the figures unchanged.
- 2026-12-08, architecture 4: a top-k decision form (the three worst circuits). The calibrated route would land it,
  since over-correcting every circuit keeps the order; the board's 300-minute line stays, which repeats architecture
  2's set-over-threshold form (the guard reads severity none on the lineage: lessons, mechanisms, detection, moves
  and file roles are new).
- 2026-12-08, architecture 4: tickets whose first call came after midnight on a declared major event day (23, 4 in
  the reporting year) left in the index. A fork on the exclusion; Policy 412 now excludes by the ticket's opened
  date and core.py leaves them out of the index and every fit (Turkey Creek 2 330.0 from 334.0, the list unchanged).
- 2026-12-08, architecture 4: every circuit's SAIDI asked for in the prompt. It needs steps 2 and 3 together
  (Combine work), so it is shown in the workbook and the Combine and no longer asked as a result.
- 2026-12-08, architecture 4: the hard steps priced on the reflex route, the one-step fixes and the four run routes
  alone. The audit was widened with the middle rivals a run reaches once each mechanism is named: customers out from
  call volume over a calling share read on the fuse outages (four ways), the wait at the calling rate of the hour the
  call came (four caps), and the forward mean wait by size. The last stands on the record and joined the battery
  (step 3's bands widened on six circuits, the list unchanged). The others are rejected by the record and land 1 to
  6 of their step's 12 figures, and they are not catches by the audit's rule; but five of them file the golden's
  four alone and 24 of 124 crude pairs do, earning 45. The list is softer than the figures, and that is recorded
  here and in the Stump core's `Earns:` line and never dialled away.
- **Architecture 4 (2026-12-08 to 2026-12-09, Dos Cabezas Electric Cooperative SAIDI reliability), spent on its first single-response platform run (`runs/arch4_run1_unfinished.md`):** Response 1 stopped before generating the required `.xlsx` and `.csv` deliverables (`No output` / unusable rollout), yet cracked Step 1 (breaker switching replay, 20/20 exact) and Step 2 (S1 recloser bank co-calling phase partition, 10/12 circuits inside band, exact 4-circuit list on independence check) unprompted, missing only Step 3 (S2 first-call waiting-time delay) for 57.5/100 (>= 50). Architecture 4 was marked `architecture_spent: true`, rolled into `cards/task22.json` lineage, and task22 was re-rooted to Architecture 5 (Level 5, three all-hard independent steps across disjoint physical subsystems) in a fresh Moravian district heating world.
- 2026-12-09, architecture 5 tuning: initial S3 detection-rate parameters placed `Kamenice` and `Brezova` within 1.5x band overlap on scalar `rigorous` scaling (`ae23e84 S3_max_in = 2`) and `v02_gamma_pm` underflowed `gammaincc` at fixed initial scale. Moment-matched initial guesses (`m_dt/8`, `log(m_dt)`), exact continuous-time vectorized renewal MC (`n_rep=1200`), right-censored F3 likelihood on `open_spells_2025`, and wider S3 ladder separation (`Skalka 18.0`, `Luhy 10.2`, `Kamenice 5.25`, `Brezova 2.15`, `Slatina 1.18`, `Dolina 0.62`, `Bystrice 0.30`, `Hradiste 0.10`) brought `core.py` to `CORE PASS level 5` and `AUDIT PASS` (`{'S1_max_in': 1, 'S2_max_in': 1, 'S3_max_in': 1}`, 0/2,366 Cartesian flips, 42s runtime).
- **Architecture 5 (2026-12-09 to 2026-12-10, Moravske Teplarenske Site Schedule DH-7 modernization slate), one hard step on its first single-response platform run (`runs/v5_run1.md`, `runs/v5_triage.md`):** the response awarded the golden's three loops and named Slatina runner-up over Kamenice. It made Step 1 (trunk loss carried to the long-run climate normal, Bystrice burden 2,599.42 against 2,524.59 and about 1,246 on the drought level) and Step 2 (the low-temperature return pinch, Dolina 7,956.40 MWh inside 7,262 to 7,993, repaired from a first draft that missed it), both checkable on the shipped held-out years, and lost only Step 3 (Slatina's 2027 valve bypass near 38,600 to 39,800 GJ against 20,300 to 25,038, flat across its three hydraulic variants). One hard step is level 3: REDESIGN at the author's word, Steps 1 and 2 recorded as reflexes R130 and R131, Step 3 the one kept lesson.

- Architecture 5's world (Moravske Teplarenske Site, Schedule DH-7 slate, seed 22501) abandoned on 2026-12-10 after its single-response run: response 1 fitted and back-tested both physical steps on shipped held-out years (R130, R131) and lost only the valve step, which moved only the runner-up (one hard step, about 60). A district heating world offers no two further steps that are not physics a held-out year can score, so the slot moves to an electricity operator's commercial-loss cover with a new decision form (count to standard).
- Re-using architecture 5's valve step (state-dependent visits and a conversion wave) as the kept scaffold with two new steps beside it: rejected, a landed scaffold is never re-pointed, and the step was not separable from the old world's code.
- A feeder or district energy balance shipped beside the three lines: rejected, it would bound the sum and score every line (a validation handle), and architectures 1 to 3 spent the balance worlds.
- Flag calibration on the watch list by reverse conditioning (a labelled audit sample and a published precision): rejected at the screen, a catch once named and the sample scores the answer.
- Walk-down sampling of unregistered connections with an adaptive route: rejected at the screen, a filter once the walk order is named, or not identified without it.
- Meter under-registration at light load carried through load profiles: rejected at the screen, an interpolation fork between test points and the errors-in-variables reflex (R117).
- Stopped meters with a detection delay by read cycle: rejected at the screen, the interval-censored detection likelihood is reflex R124 when the cycle calendar ships.
- Relapse after regularisation as a duration seen only at return visits: rejected, the same pattern as the lantern step seen from another side (two steps on one pattern are one step); visit history stays a state of the supply.
- A lot of 1 MW (8.76 GWh) for the lantern line's sake: rejected in core.py, the lantern line's hurried error (1.2 to 3.2 GWh) would not have moved any district across a line; the lot is the 0.5 MW the tender trades.
- A first-spell-only replay of the lanterns kept in the battery as a defensible form: refused, it leaves out the new day-burn spells after each 2027 visit and files 0.92 to 0.95 of the golden (a wrong approach, now a printed route).
- A lognormal lamp life in the battery: refused by the printed test (log-likelihood 17,518.6 below the Weibull's).
- A watch list whose desks never returned to mid-score supplies: redesigned in core.py (two desks cover their list in 24 months), because the visit-history effect at mid scores was otherwise read at a condition no row observes.
- **Architecture 6 (2026-12-11, Sjeverojadranska Distribucija 2027 commercial-loss cover, seed 22601), spent on its single-response platform run (`runs/v6_run1.md`, `runs/triage.md`, `runs/holistic_check_v6.md`):** Response 1 landed the exact 29-lot call (Karlovac 3, Pula 6, Rijeka 6, Sisak 3, Varazdin 4, Zadar 7) and nailed Step 1 (6/6 in band within 0.37% via censored discrete geometric+Weibull mixture and carry-in stock + closure replay, now reflex `R141`) and Step 2 (6/6 exact to 0.0002 GWh via pooled score-and-history logit and exact 24-month queue replay, now reflex `R142`), plus formulated and coded Step 3's core joint burn-hour MLE and 1,024-path per-lantern 2027 renewal replay (`R143`). It missed only Step 3 (0/6 in band: 4.52, 6.69, 7.59, 4.22, 5.22, 6.77 vs golden 3.63, 7.46, 7.13, 2.96, 4.06, 8.15 GWh) via closed-interval truncation omitting the 520,000 open right-censored spells plus nationwide photocell hazard pooling despite `LRT = 8,641.91` on 5 df (`L129`, `method_shortcut`), and the golden's 1.88 to 2.17 GWh lot cushions absorbed those Step 3 errors so all 6 lot counts survived. Triage verdict `REDESIGN` (1 of 3 hard steps missed, estimated 75.0/100; Holistic Audit v6 `failed`, score 2, mean 0.74, correctness passed, determinism pinned). Re-root to architecture 7 (`/build task22 from 2`).

## Pre-ship check

- **Mechanical leak sweep (`leak.py --asof 2027-01-12`):** `REVIEW` (0 LEAK). Every REVIEW line is ruled harmless:
  - Sweep 4 (`field_services_plan_2027.pdf`, `loss_cover_procedure_LC-27.pdf`): matched tokens (`visits`, `rijeka`, `varazdin`, `standard`, `routes`, `karlovac`, `spells`, `record`, `ledger`) are ordinary Croatian utility/district nouns naming operational schedules and record tables; zero method hints or never-filed analytical words appear in any document (`R4_zero_never_filed_terms` PASS).
  - Sweep 9 (`led_conversion_plan_2027.xlsx`, `lighting_up_table_2027.csv`, `maintenance_rota.csv`): forward calendar-2027 planned LED conversion dates, published 2027 sunrise/sunset lighting-up table, and scheduled 2027 to 2028 maintenance rota dates, all published before `as_of = 2027-01-12` and confirmed harmless by the isolated `leak-reader`.
- **Isolated `leak-reader` (Stage 4):** 0 method announcements, 0 candidate rankings, 0 helper-only artifacts, 0 answer leaks, every governing literal sentence produces the golden rule, no global single-fact shortcut; all three Sweep 9 files ruled harmless. Three minor data realism notes were polished in `pack.py` and `world.py` without changing any PDF, prompt sentence, or analytical distribution: zero-count disconnection rounds now carry `crew_days = 0`, Croatian public holidays are excluded from `inspection_ledger_2024_2026.csv` visit dates, and `fleet_mileage_2026.xlsx` varies `active_vehicles` by month with `Fleet Services` as creator.
- **`determinism-judge` Pass 1 (`determinism_check_report.md`):** Verdict `DETERMINISTIC`, Disposition `FIX_NOW` (answer blocks only; 0 unpinned forks, 0 of 1,728 Cartesian flips, Gates B to E PASS). Fixed in one generator pass without touching frozen `core.py`:
  1. Replaced the 5-replicate Monte Carlo Line 3 point estimate (`Karlovac 3.57 GWh`, a -3.48 SE tail draw) with exact deterministic daily renewal dynamic programming in `results.py` using the empirical fault-repair lag distribution from `lighting_visit_log_2021_2026.csv` (mean 8.39 days), moving Line 3 to `Karlovac 3.63, Pula 7.46, Rijeka 7.13, Sisak 2.96, Varazdin 4.06, Zadar 8.15 GWh` (Karlovac band recentered to `3.52 to 3.75 GWh`, Karlovac total `15.35 GWh`, 3 lots unchanged, every district centered inside its 12-variant family range and matching 100-replicate MC to 0.01 GWh). Updated SF16 day-by-day replay to the same deterministic DP and retained MC seeds 0 to 3 and shuffled ordering in the battery.
  2. Added the three self-rebuilding wording clarifications in `writeup.py`: Step 1 item 2 specifies any-exit by district and premise class and how 2026 competing monthly rounds are held fixed in the 2026 open-stock sign-up check; Step 3 item 3 explicitly states that all 1,036,924 closed intervals and 520,000 right-censored open spells enter the joint likelihood; Alternatives Box item 4 specifies intervals starting in 2023 to 2026.
- **`determinism-judge` Pass 2 (`determinism_check_report_pass2.md`):** Verdict `DETERMINISTIC`, `correctness: pass`, `0` mismatches across all 25 deciding headline figures and all 6 district totals, `decision_reproduces: yes` (29 lots), `determinism: pinned` (`0` flips across all 30 code-executed forks including full-history Line 2 two-wave GLMM/LCA and per-district logits), `giveaways: none`, `prompt` and `target/` require zero edits. Applied the answer-block-only `FIX_NOW` polish without moving any golden figure, `prompt.txt`, or `target.zip`: widened Line 2 bands (`Karlovac 4.72 to 5.56`, `Rijeka 6.16 to 7.30`, `Sisak 5.67 to 6.18`, `Varazdin 4.01 to 4.76 GWh`) to admit per-district separate logits and full-history two-wave random-intercept GLMM/LCA (verified in `results.py`, `0/2,016` extended Cartesian flips, worst margin `>= 1.03 GWh`), placed all three lines under `commercial_loss_cover_2027.csv` with `sjd_2027_commercial_loss_cover.xlsx` as supporting workbook in `Supplementary Questions`, and added the Step 1.3 (unweighted 12-month means) and Step 3.3 (closed-fault `8.39 d` vs all-fault `8.40 d` lag and day-by-day MLE) clarifications.
- **Anti-repeat and prompt gates:** `guard.py heart task22` returns WARN only (0 BLOCK), `guard.py surface task22` PASS, `voice-check.py task22` PASS, `audit_containers.py task22` PASS (0 FAIL, 0 WARN).
- **Prompt scanner trim (post-Pass-2):** Removed the middle formula walkthrough (4.38 GWh lot arithmetic, whole-lot floor rule, and "sum of three lines", all already pinned verbatim in `loss_cover_procedure_LC-27.pdf` sections 2.1 and 2.2) and split the two closing deliverable sentences so the review spreadsheet sits directly after the opening lots question and the tender-system CSV follows the three loss lines (`prompt.txt` trimmed from 852 to 615 chars, 103 words, longest sentence 28 words, 28/28 `voice-check.py` PASS in both draft and rewrite modes; zero changes to `target.zip`, `golden.zip`, `submission.md`, or `generator/core.py`).

