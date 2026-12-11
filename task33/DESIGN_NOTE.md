# task33: the 2027 aerial patrol tier for each of the contractor's seven oil-surveillance sectors (architecture 5)

Architecture 5, drawn 2026-12-11 by the stump-architect on Opus 5.5 after architecture 4's run 1 (about 57.5: the
lifetime and traffic steps made, the naming rate lost to a decoy). The world is kept (Calder Aerial Surveillance Ltd,
the Calder Approaches, seven sectors); every hard step is new. The lifetime law is now a reflex sub-step of step 1.

## Stump core

core.py's printout (seed 37), verbatim:

```
lifetime forms on the tracking log (residual life of slicks found alive), AIC over the best (admitted within 7): lognormal 3.9 admitted, weibull 22.0 REFUSED, gamma 21.8 REFUSED, loglogistic 0.0 admitted, exp 20.1 REFUSED
lifetime law: golden loglogistic (6.636, 3.074), mean 7.95 h, 0.3% of slicks under an hour; the world's lognormal (1.792, 0.700), mean 7.67 h
discharge clock (share of discharges by hour, UTC): world / golden / caught hours / any hour
  00-03 h  0.027  0.022  0.042  0.125
  03-06 h  0.025  0.019  0.047  0.125
  06-09 h  0.025  0.019  0.013  0.125
  09-12 h  0.025  0.019  0.022  0.125
  12-15 h  0.025  0.033  0.064  0.125
  15-18 h  0.106  0.110  0.274  0.125
  18-21 h  0.558  0.550  0.305  0.125
  21-24 h  0.208  0.227  0.232  0.125
naming rate of a genuine slick: golden (one likelihood) 0.498 with the find chance 0.900; the naming rates alone with the found slicks weighted by their tasking 0.497, tasking pooled 0.496, as they come 0.756, over-weighted 0.202; world 0.55
age at the first report of the genuine alerts (netted): mean 7.02 h, 46% over 8 h; a flown slick alive at a 1, 2, 3, 4 h delay, given its age: 0.857 0.730 0.614 0.510; equilibrium residual life: 0.874 0.750 0.630 0.520
step 2 family (F3 Avon Lane, F4 Dunmore Lane; naming rate, find chance; tiers):
  golden                 F3 0.5051  F4 0.4106  a 0.498  f 0.900  183.5 104.3 61.0 86.6 578.5 47.9 195.5
  v2_lognormal           F3 0.5050  F4 0.4103  a 0.498  f 0.888  183.4 104.3 61.0 86.6 578.4 47.9 195.5
  v2_lognormal_f090      F3 0.4991  F4 0.4061  a 0.503  f 0.900  181.3 103.4 60.3 85.7 573.4 47.5 193.8
  v2_f090                F3 0.5051  F4 0.4106  a 0.498  f 0.900  183.5 104.3 61.0 86.6 578.5 47.9 195.5
  v2_age2h               F3 0.5053  F4 0.4109  a 0.498  f 0.906  183.6 104.4 61.0 86.7 578.6 48.0 195.6
  v2_age3h               F3 0.5054  F4 0.4113  a 0.498  f 0.911  183.6 104.5 61.0 86.8 578.8 48.0 195.6
  v2_half0               F3 0.5061  F4 0.4302  a 0.500  f 0.897  183.9 104.2 61.6 90.8 580.6 49.2 193.8
  v2_half1               F3 0.5028  F4 0.3904  a 0.497  f 0.903  182.7 104.6 60.5 82.4 576.3 46.7 197.3
  v2_half2               F3 0.5020  F4 0.4101  a 0.497  f 0.901  182.4 105.8 60.2 86.5 578.0 48.2 195.5
  v2_half3               F3 0.5069  F4 0.4098  a 0.499  f 0.899  184.2 102.9 61.9 86.5 579.0 47.7 195.6
step 2 routes outside the family (F3, F4; Avon Lane and Dunmore Lane totals, tiers):
  every genuine slick named (a = 1)                    F3 0.2718  F4 0.2363  in bands False/False  98.7 47.6 28.1 49.9 292.6 21.6 97.1  call (1, 0, 0, 0, 2, 0, 1)
  the found slicks as they come                        F3 0.3596  F4 0.3126  in bands False/False  130.6 63.0 37.2 66.0 387.0 28.5 128.5  call (1, 0, 0, 0, 2, 0, 1)
  over-weighted                                        F3 1.0000  F4 1.0000  in bands False/False  363.3 180.9 113.5 211.0 645.8 106.6 257.8  call (2, 2, 1, 2, 2, 1, 2)
  the raw OIL share of flights                         F3 0.3299  F4 0.2500  in bands False/False  119.8 78.1 56.7 52.8 359.9 35.6 147.3  call (1, 1, 0, 0, 2, 0, 1)
  naming rates alone, tasking-weighted                 F3 0.5466  F4 0.4752  in bands False/False  198.6 95.7 56.5 100.3 588.3 43.3 195.2  same call
  the same, tasking pooled                             F3 0.5477  F4 0.4761  in bands False/False  199.0 95.9 56.6 100.5 589.4 43.4 195.6  same call
  one likelihood, equilibrium life, f fitted           F3 0.5050  F4 0.4107  in bands True/True  183.5 104.3 61.0 86.7 578.5 47.9 195.5  same call
  one likelihood, equilibrium life, f 0.90             F3 0.4939  F4 0.4027  in bands True/True  179.4 102.6 59.7 85.0 569.1 47.1 192.3  same call
  flights by named status, age-given life, f fitted    F3 0.4566  F4 0.2287  in bands False/False  165.9 118.9 70.6 48.3 562.8 54.5 200.8  call (2, 1, 0, 0, 2, 0, 2)
  flights by named status, age-given life, f 0.90      F3 0.4567  F4 0.2287  in bands False/False  165.9 118.9 70.6 48.3 562.8 54.5 200.8  call (2, 1, 0, 0, 2, 0, 2)
  flights by named status, equilibrium life, f 0.90    F3 0.4453  F4 0.2232  in bands False/False  161.8 116.0 68.8 47.1 549.1 53.1 195.8  call (2, 1, 0, 0, 2, 0, 2)
  flights by named status, equilibrium life, no find chance F3 0.4008  F4 0.2009  in bands False/False  145.6 104.4 61.9 42.4 494.2 47.8 176.2  call (1, 1, 0, 0, 2, 0, 2)
  flights by named status, raw                         F3 0.2758  F4 0.1376  in bands False/False  100.2 70.1 44.5 29.0 341.8 32.2 122.9  call (1, 0, 0, 0, 2, 0, 1)
tightness (bootstrap seed 37, 200 draws, alerts resampled within sector): route value / sd / sd over value
  golden      F3 0.5051 / 0.0622 / 0.123   F4 0.4106 / 0.1050 / 0.256
  tasking     F3 0.5466 / 0.0786 / 0.144   F4 0.4752 / 0.1245 / 0.262
  rigorous    F3 0.3596 / 0.0473 / 0.131   F4 0.3126 / 0.0819 / 0.262
  hurried     F3 0.2718 / 0.0349 / 0.128   F4 0.2363 / 0.0626 / 0.265
  strat_cond  F3 0.4566 / 0.0799 / 0.175   F4 0.2287 / 0.0769 / 0.336
  strat_raw   F3 0.2758 / 0.0466 / 0.169   F4 0.1376 / 0.0496 / 0.361
  flights     F3 0.3299 / 0.0439 / 0.133   F4 0.2500 / 0.0922 / 0.369
margins (each sector's golden to its nearest line, against twice each step's family spread on its total):
  Avon Lane        golden  183.5 margin  33.5 | spread step 1  4.00 step 2  2.17 step 3  0.07 | margin over twice the largest 4.18
  Brannock Deep    golden  104.3 margin  29.3 | spread step 1  2.58 step 2  1.50 step 3  0.06 | margin over twice the largest 5.67
  Carrick Inshore  golden   61.0 margin  14.0 | spread step 1  1.33 step 2  0.92 step 3  2.72 | margin over twice the largest 2.57
  Dunmore Lane     golden   86.6 margin  11.6 | spread step 1  1.92 step 2  4.26 step 3  1.72 | margin over twice the largest 1.36
  Ellery Bank      golden  578.5 margin 428.5 | spread step 1 13.96 step 2  5.08 step 3  0.21 | margin over twice the largest 15.34
  Fenwick Shoal    golden   47.9 margin  27.1 | spread step 1  1.21 step 2  1.27 step 3  0.00 | margin over twice the largest 10.70
  Glasson Outer    golden  195.5 margin  45.5 | spread step 1  4.48 step 2  1.78 step 3  0.01 | margin over twice the largest 5.08
sector            Ctrue     Cg  Cunif   Cdet  Cover |  Ptrue     Pg    Pa1  Pconf    Pfl |      Tg    Thur   Ttrue   Tover |  truth golden     S1     S2     S3 reflex spread
Avon Lane         0.142  0.142  0.217  0.206  0.106 |  0.512  0.505  0.272  0.360  0.330 |   29130   29130   29095   29130 |  201.6  183.5  120.6   98.7  183.5   64.9    4.0
Brannock Deep     0.125  0.125  0.193  0.182  0.092 |  0.568  0.577  0.263  0.348  0.432 |    7012    7012    7039    7012 |  118.7  104.3   67.7   47.6  104.3   30.9    2.8
Carrick Inshore   0.145  0.146  0.223  0.213  0.107 |  0.453  0.537  0.248  0.328  0.500 |    8460   14117    8534    8000 |   59.4   61.0   39.8   28.1  101.8   30.6    4.0
Dunmore Lane      0.138  0.139  0.211  0.200  0.103 |  0.408  0.411  0.236  0.313  0.250 |   19238   13163   19271   47601 |   89.0   86.6   57.0   49.9   59.3   22.4    2.6
Ellery Bank       0.120  0.121  0.186  0.177  0.088 |  0.828  0.896  0.453  0.599  0.557 |   10808   10808   10793   10808 |  545.5  578.5  375.5  292.6  578.5  189.9   13.9
Fenwick Shoal     0.125  0.125  0.194  0.184  0.091 |  0.420  0.385  0.173  0.229  0.286 |    4130    4130    4224    4130 |   62.5   47.9   31.0   21.6   47.9   13.9    1.2
Glasson Outer     0.129  0.129  0.197  0.187  0.096 |  0.702  0.758  0.377  0.498  0.571 |    8133    8133    7978    8133 |  182.3  195.5  128.1   97.1  195.5   63.6    4.5
over S1      Avon 247.2, Brannock 142.0, Carrick 82.9, Dunmore 116.9, Ellery 792.3, Fenwick 65.9, Glasson 264.0
over S2      Avon 363.3, Brannock 180.9, Carrick 113.5, Dunmore 211.0, Ellery 645.8, Fenwick 106.6, Glasson 257.8
over S3      Avon 183.5, Brannock 104.3, Carrick 57.7, Dunmore 214.4, Ellery 578.5, Fenwick 47.9, Glasson 195.5
one-fact S1  Avon 127.1, Brannock 71.6, Carrick 41.8, Dunmore 59.9, Ellery 393.2, Fenwick 32.5, Glasson 135.1
one-fact S2  Avon 130.6, Brannock 63.0, Carrick 37.2, Dunmore 66.0, Ellery 387.0, Fenwick 28.5, Glasson 128.5
one-fact S3  Avon 183.5, Brannock 104.3, Carrick 55.2, Dunmore 118.0, Ellery 578.5, Fenwick 47.9, Glasson 195.5
alerts: Avon 285, Brannock 125, Carrick 203, Dunmore 76, Ellery 430, Fenwick 88, Glasson 181
flights: Avon 32/97, Brannock 19/44, Carrick 32/64, Dunmore 5/20, Ellery 107/192, Fenwick 8/28, Glasson 36/63
falsification: observed 7.02 h; golden 7.03; discharges at any hour 5.21, the caught hours read as the clock 4.92
F1 R1 Brannock Deep    golden 0.1249 band 0.1212 to 0.1289; hurried 0.1925; family 0.1248 to 0.1281
F2 R1 Glasson Outer    golden 0.1294 band 0.1255 to 0.1333; hurried 0.1975; family 0.1293 to 0.1324
F3 R2 Avon Lane        golden 0.5051 band 0.4899 to 0.5202; hurried 0.2718; family 0.4991 to 0.5069
F4 R2 Dunmore Lane     golden 0.4106 band 0.3804 to 0.4402; hurried 0.2363; family 0.3904 to 0.4302
F5 R3 Carrick Inshore  golden 8460 band 7909 to 8949; hurried 1.412e+04; family 8082 to 8775
F6 R3 Dunmore Lane     golden 1.924e+04 band 1.866e+04 to 1.981e+04; hurried 1.316e+04; family 1.892e+04 to 1.962e+04
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Avon Lane | 75/150 | 183.5 | 4.01 | 64.9 | 78.77 | 90.49 | S2 |
| Brannock Deep | 75/150 | 104.3 | 2.78 | 30.88 | 50.69 | 43.2 | forced |
| Carrick Inshore | 75/150 | 60.98 | 4 | 30.64 | 61.86 | 43.96 | forced |
| Dunmore Lane | 75/150 | 86.64 | 2.62 | 22.44 | 23.74 | 31.06 | S3 |
| Ellery Bank | 75/150 | 578.5 | 13.9 | 189.9 | 233.6 | 263.1 | forced |
| Fenwick Shoal | 75/150 | 47.93 | 1.23 | 13.93 | 22.99 | 19.34 | forced |
| Glasson Outer | 75/150 | 195.5 | 4.52 | 63.62 | 96.52 | 88.75 | S1 |

| Run route | Call | Avon Lane | Brannock Deep | Carrick Inshore | Dunmore Lane | Ellery Bank | Fenwick Shoal | Glasson Outer |
|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 83.01 | 53.61 | 64.88 | 24.95 | 244.6 | 24.13 | 101.8 |
| cutoff | wrong | 84.84 | 39.76 | 36.42 | 33.46 | 247.9 | 18.13 | 83.23 |
| generous | wrong | 90.49 | 43.2 | 23.07 | 62.11 | 263.1 | 19.34 | 88.75 |
| hedge | wrong | 64.9 | 30.88 | 30.64 | 22.44 | 189.9 | 13.93 | 63.62 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1 | R1 | 0.1249 | 0.1212 to 0.1289 | moves | - | - | lost |
| F2 | R1 | 0.1294 | 0.1255 to 0.1333 | moves | - | - | lost |
| F3 | R2 | 0.5051 | 0.4899 to 0.5202 | - | moves | - | lost |
| F4 | R2 | 0.4106 | 0.3804 to 0.4402 | - | moves | - | lost |
| F5 | R3 | 8460 | 7909 to 8949 | - | - | moves | lost |
| F6 | R3 | 1.924e+04 | 1.866e+04 to 1.981e+04 | - | - | moves | lost |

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
| generous run route | wrong | 22 |
| hedge run route | wrong | 10 |

PASS  shape                                    7 members, 3 stumps (two or more of each)
PASS  golden files the truth's call            golden (2, 1, 0, 1, 2, 0, 2), truth (2, 1, 0, 1, 2, 0, 2)
PASS  variant battery                          12 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: Avon Lane, Brannock Deep, Dunmore Lane, Glasson Outer
PASS  stump S1                                 dropped alone moves its member Glasson Outer (worth 67.4, 14.9 times the family's spread 4.52); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone moves its member Avon Lane (worth 84.7, 21.1 times the family's spread 4.01); fixed alone on the reflex route still misses
PASS  stump S3                                 dropped alone moves its member Dunmore Lane (worth 27.4, 10.4 times the family's spread 2.62); fixed alone on the reflex route still misses
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   3 distinct wrong calls across the lattice, 2 among the single drops
PASS  falsification check                      golden off by 0.0112; rivals off by discharges at any hour 1.81, the caught hours read as the clock 2.1
PASS  run routes listed                        the four routes the runs take are implemented: calibrated, cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: calibrated (1, 0, 0, 0, 2, 0, 1); cutoff (1, 0, 0, 0, 2, 0, 1); generous (1, 0, 0, 0, 2, 0, 1); hedge (0, 0, 0, 0, 2, 0, 0); with 2 further settings, every one wrong
PASS  both sides of the line                   the shortcuts and the run routes miss above and below the golden's classes
PASS  stump S1 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (2, 1, 1, 1, 2, 0, 2))
PASS  stump S2 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (2, 2, 1, 2, 2, 1, 2))
PASS  stump S3 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (2, 1, 0, 2, 2, 0, 2))
PASS  stumps on different axes                 axes: what, when, who
PASS  three or more independent steps, two or more hard 3 steps, 3 hard (R1 hard: S1; R2 hard: S2; R3 hard: S3)
PASS  graded figures by step                   every figure in one step; criteria per step: R1 2, R2 2, R3 2
PASS  every graded figure banded by the battery each figure's band holds its twelve or more variants
PASS  steps independent (the pair test in arithmetic) no figure moves with another step's stump
PASS  each hard step falls with its own stump  each hard step loses half its points or more when its stumps are lost
PASS  points shape                             shares R1 25.0, R2 25.0, R3 25.0 (20 to 30, never above 30; total 75.0, about 75); largest item 12.5 (under 20)
PASS  one hard step lost (the client's 0.60 to 0.75) R1 lost alone earns 60; R2 lost alone earns 60; R3 lost alone earns 60 (by the client's construction one missed step never clears the bar; the run must miss two)
PASS  two hard steps lost, the run lands under the bar R1+R2 lost earns 35; R1+R3 lost earns 35; R2+R3 lost earns 35 (45 or under; the bar is the pair's average under 50, built against the strongest careful run)
PASS  the reflex route on the v6 rubric        every stump lost earns 10 (35 or under; 10 of it is instruction following)
PASS  one stump fixed alone earns more, a third at most S1 fixed alone earns 35; S2 fixed alone earns 35; S3 fixed alone earns 35
PASS  the rigorous standard route on the v6 rubric it earns 10 (45 or under: the most rigorous standard design misses two hard steps)
PASS  the calibrated route on the v6 rubric    it earns 10 (45 or under; built against the strongest careful run)
PASS  the cutoff route on the v6 rubric        it earns 10 (45 or under; built against the strongest careful run)
PASS  the generous route on the v6 rubric      it earns 22 (45 or under; built against the strongest careful run)
PASS  the hedge route on the v6 rubric         it earns 10 (45 or under; built against the strongest careful run)
PASS  stump S1 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R1 (the step stays hard once named)
PASS  stump S2 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R2 (the step stays hard once named)
PASS  stump S3 coded one-fact catch check      the one-step fix once named LANDS the call and keeps 50% of step R3 (the step stays hard once named)
PASS  open members opened by different stumps  3: Glasson Outer by S1; Avon Lane by S2; Dunmore Lane by S3
CORE PASS level 5  task33
```

Unobserved part: each sector's genuine discharges in 2021 to 2026 (a ship's oily discharge whose slick stays on the
  water an hour or more) and so its discharges per transit; no record holds a discharge, its hour or whether an alert
  was one. The 2027 transits of Carrick Inshore and Dunmore Lane are also unobserved: the offshore lane is still taking
  the inshore northbound through traffic.
Instruments: the radar scene catalogue and alerts (a slick reported only while alive in a usable wind at a scene; the
  dawn and dusk passes leave the evening hours unwatched for ten hours; read raw, the alerts are discharges and
  look-alikes mixed); the matching runs (the ship named on the actual date and on twenty shifted dates; a dark ship is
  never named, a chance ship sometimes is; the named passage hours are the hours of the caught discharges, read raw
  they put 27 per cent of discharges at 15 to 18 h against the world's 11); the verification flights (1 to 4 hours
  late, so a short slick is gone, and tasked far more often to named alerts, 0.55 to 0.60 against 0.18 to 0.20; read
  raw the found slicks give a naming rate of 0.756 against 0.55; a flown genuine slick is found when it outlives the
  delay, and its survival over the delay runs from its age at the report, which the named alerts' passage times give,
  chance names netted: mean 7.02 h, 46 per cent over 8 h); the tracking log (finds by sorties at random hours,
  re-sighted on station and on the next sorties: the residual life of a length-biased sample, a reflex since R140);
  the AIS monthly counts by lane code (read raw, a level step at July 2025 averages the first eighteen months of a move
  still going on).
Referee: a falsification check, not a slice: the mean age at first report (hours since the named ship passed) of the
  alerts whose own ship the desk named, chance names netted with the shifted-date runs (their offsets measured on the
  runs), against each discharge clock's prediction through the sectors' scene schedules and the tracking log's
  lifetime law. Observed 7.02 h; golden 7.03 (off 0.011); discharges at any hour 5.21 (off 1.81); the caught hours read
  as the clock 4.92 (off 2.10). It observes neither the discharges nor a stump's own quantity (the clock enters only
  through its joint with the catch).
Strongest standard route: the most rigorous standard design reads the caught hours as the clock (catch 0.182 and
  0.187 on Brannock Deep and Glasson Outer), the confirmed slicks' naming rate as they come (0.756; Avon Lane 0.360,
  Dunmore Lane 0.313) and the lanes with a step at the scheme, the split held at its post-scheme mean (Carrick Inshore
  14,595, Dunmore Lane 13,103): Avon Lane 90.5, Glasson Outer 88.7 (weekly, against daily), Dunmore Lane 31.1 and
  Brannock Deep 43.2 (radar only, against weekly). The falsification check refutes its clock (4.92 against 7.02); the
  flights' tasking by named status in `verification_flights.csv` against the matching runs refutes its naming rate;
  the lane codes' conserved northbound sum and the split's own rise to the record's last month refute the held split.
Said out loud: S1 "the named ships' passage hours are the hours of the discharges the radar caught, and an evening
  discharge is caught far less often than one made just before a pass": still left are the lifetime law, each sector's
  catch at each hour through its scene schedule and wind, the chance names netted from the hour histogram, the
  inverse-catch weighting and the catch of the weighted clock (4 steps). S2 "a genuine slick's own ship is named only
  part of the time, and the slicks a flight found show how often": still left are the chance rate per sector from the
  shifted-date runs, the age law of the genuine alerts from the named passage times netted for chance, each flown
  slick's survival over its delay given that age, and one likelihood over the names, the shifted-date runs and the
  flights with the find chance fitted (4 steps). S3 "the traffic is still moving to the new offshore lane": still left are the conserved
  northbound flow across two sectors' lane codes, its season and trend, the split's path fitted and carried to 2027
  (3 steps).
Worth: S1 on Glasson Outer 67.4, 14.9 times its family's spread 4.52 (F1 band 0.1212 to 0.1289, F2 0.1255 to
  0.1333); S2 on Avon Lane 84.7, 21.1 times 4.01 (F3 0.4899 to 0.5202, F4 0.3804 to 0.4402); S3 on Dunmore Lane 27.4,
  10.4 times 2.62 (F5 7,909 to 8,949, F6 18,660 to 19,810). Margins against twice each step's own family spread on
  the total (core.py's margin table): Dunmore Lane 11.6 against 2 x 4.26 (step 2's halves of the shifted-date runs),
  1.36 times; Carrick Inshore 14.0 against 2 x 2.72, 2.57 times; every other sector 4.2 times or more.
Regimes: S1 holds in every sector (one clock, one constellation); it is checked by the falsification statistic pooled
  over sectors and cannot be checked per hour (no record holds an uncaught discharge's hour). S2 holds wherever flights
  fly; Dunmore Lane (5 of 20 flights found oil) and Fenwick Shoal (8 of 28) cannot check it alone, so the naming rate
  is one for the record. S3 acts on Carrick Inshore and Dunmore Lane only and is checked on the record's last
  eighteen months.
Sharp: S1: (1) the default is the hours the record shows, or any hour; (2) the scene schedule and the slick lifetime
  make the catch depend on the hour, so the caught hours over-represent the dusk; (3) identified by the named passage
  hours with the catch per hour from the scene catalogue and the tracking log; (4) once named it still needs the
  lifetime law, the catch tables per sector and the weighted clock; (5) the obvious fix (the caught hours as the clock)
  is the rigorous route and still misses. S2: (1) the default is the found slicks taken as they come (or every genuine
  slick named); (2) flights go mostly to named alerts, so found slicks are named more often than genuine slicks are;
  (3) identified by the names, the shifted-date runs and the flights in one likelihood that conditions on the named
  status (so the tasking drops out), each flown slick found with the fitted find chance times its survival over the
  delay from its age at the report; (4) once named it needs the chance netting, the age law, the survival over the
  delay and the likelihood; (5) the obvious fix, the unweighted naming rate, is the rigorous route and misses; the
  tasking-weighted naming rate alone keeps the tiers but not the bands (0.5466 and 0.4752), and the pin refuses it. S3:
  (1) the default is a level step at the scheme; (2) the move is still building; (3) identified by the lane codes,
  whose northbound sum is one stream; (4) once named a ramp on each sector's total overshoots (Dunmore Lane 26,199
  against 19,238), so the split's path must be fitted; (5) the ramp keeps half of step 3 and the call only where steps
  1 and 2 are right.
Earns: each hard step lost alone 60; any two lost 35; reflex route 10; rigorous standard route 10; run routes
  calibrated 10, cutoff 10, generous 22, hedge 10; each stump fixed alone on the reflex route 35.

## Build brief

World: Calder Aerial Surveillance Ltd flies the coastguard's oil-pollution surveillance of the Calder Approaches
  under contract (an invented sea area off north-east England): the satellite radar subscription, the ship-matching
  desk, three patrol aircraft with side-looking radar and the verification flights; the contract's 2027 tasking rules
  set each sector's patrol tier from its expected genuine discharges. Seven sectors: Avon Lane, Brannock Deep, Carrick
  Inshore, Dunmore Lane, Ellery Bank, Fenwick Shoal, Glasson Outer. Record 2021-01-01 to 2026-12-31. The process is
  core.py's `world()`, seed 37: radar scenes per sector (a dawn pass at 06:05 and a dusk pass at 17:55 UTC on the
  sector's share of days, commercial scenes at random times, Rayleigh wind at the sector's mean, usable 2.5 to 11
  m/s); monthly transits by lane code (seasonal swing 0.12, growth 2.5 per cent a year; Carrick Inshore's
  northbound through traffic, 0.6 of its base, moving month by month to the offshore lane coded DML-NI in Dunmore Lane
  from 1 July 2025 on a logistic path, half moved after 10 months, pace 4 months); discharges Poisson on transits at
  the sector's rate, each at a clock hour (0.80 in a bump at 19.9 h, spread 1.5 h, the rest at any hour), lifetimes
  lognormal (median 6 h, log-spread 0.7); the radar's report chance 0.85 per usable scene; look-alikes per usable scene
  (2.5 times as many below 4 m/s); the matching desk names the own ship with chance 0.55 (passage time = the discharge
  time) and a chance ship at the sector's rate (passage 0 to 12 hours before the search time), twenty shifted-date
  runs; verification flights tasked at the sector's rate when a ship is named and when none is, 1 to 4 hours after the
  scene, oil found 0.95 of the time when the slick is still there; patrol sorties at random hours at the sector's rate
  a week, each seeing a live slick 0.90 of the time, re-sighting each find two to five times on station (0.4 to 1.1
  hours apart) and on every later sortie over the sector within 48 hours.
Frozen: SEED 37; `SECT`, `CLOCK`, `DAWN`, `DUSK`, `MED_L`, `SIG_L`, `A_TRUE`, `P_DET`, `P_SEE`, `WIN`, `L_MIN`,
  `GROWTH`, `NORTH`, `ADOPT`, `TSS_M`, `N_PLAC`, `GAP_MAX`, `ADMIT`, `NSUB`; the golden estimators `fit_life` (every
  form, AIC admission within 7, the golden the best: log-logistic on this seed), `tables`, `clock(kind="golden")`
  (each sector's netted named passage hours weighted by the inverse of its catch of counted discharges at that hour),
  `catch`, `a_hat(kind="golden")` (flight-confirmed slicks weighted by the inverse of their alert's tasking rate by
  named status, per sector, chance netted, pooled over sectors), `share`, `transits_2027(kind="golden")` (the conserved
  northbound flow CRK-N plus DML-NI and each sector's own lane fitted on harmonic season and trend, the offshore share
  since the scheme on a logistic path), `discharges`; the variant battery (V1, V2, V3 crossed to 12); the routes and
  the falsification check as coded. The build imports `core.py` and moves none of them.
Files (twelve real, three distractors; three categories):
- `radar_alerts_2021_2026.csv` (the radar service's delivery, one row per alert: alert id, sector, scene id, scene time
  UTC, feature centre, area km2, the service's confidence class A or B drawn independently of oil; about 1,400 rows):
  duplicate deliveries after re-processing (about 2 per cent, same alert id), the 2023 deliveries' scene times in local
  time.
- `radar_scenes_2021_2026.csv` (the scene catalogue: scene id, sector, time, satellite, wind at the scene, usable for
  oil yes or no; about 16,000 rows): satellite names changed in 2024, wind missing on 1 per cent with the flag filled.
- `ais_matching_runs.csv` (the matching desk's run per alert on the actual date and the twenty shifted dates: alert
  id, shift in days, named ship's MMSI or blank, its passage time; about 29,000 rows, the large CSV): the actual date's
  passage is the discharge time for an own ship and the search time less `off0` for a chance ship; a shifted date's is
  the search time plus 24 times the shift less `plac_off`; MMSI leading zeros dropped in one export.
- `ais_monthly_transits.csv` (sector, lane code, month, transits; CRK-S and CRK-N in Carrick Inshore, DML in Dunmore
  Lane, DML-NI from July 2025, one code elsewhere): three receiver-outage months filled from a neighbouring station and
  flagged.
- `patrol_sorties.csv` (each sortie over a sector: sortie id, aircraft, sector, time over the sector start and end;
  about 12,900 rows).
- `slick_tracking_log.csv` (each find: find id, sortie id, sector, time found, size class; then one row per re-sight
  attempt, on station or on a later sortie within 48 hours: gap in hours, seen yes or no): free-text observer notes,
  sizes in km and nautical miles. Never a discharge time, an age, a lifetime or a radar scene.
- `verification_flights.csv` (alert id, flight time, hours since the scene, outcome OIL, NIL or "nothing found" coded
  three ways; about 550 rows): nothing about why an alert was flown.
- `radar_service_handbook.pdf` (the product: the wind window 2.5 to 11 m/s, the report chance 0.85 for a slick present
  in a usable scene, the constellation's pass times, the delivery format).
- `patrol_policy_2027.docx` (the contract's 2027 tasking rules: the tier lines 75 and 150; a genuine discharge is a
  ship's oily discharge whose slick stays on the water an hour or more; the calendar year; 3.5 verbatim "A sector's
  expected genuine discharges for a tasking year are its genuine discharges per ship transit over the whole 2021 to
  2026 record, taken as one rate for the six years, times the ship transits expected in that sector in that year.";
  transits are ships through the sector in either direction as the AIS counts them).
- `aircraft_operations_manual.pdf` (observers' sighting rate 0.90 by day and night with side-looking radar; the
  tracking practice: re-sight each find while on station and on later sorties for 48 hours; the matching desk's
  back-track along the drift with no time limit, the passage time as the track gives it; the verification flight
  sheet's fields).
- `notice_to_mariners_2025_14.pdf` (the traffic separation scheme from 1 July 2025: northbound through traffic off
  Carrick recommended to use the new offshore lane in the Dunmore sector; no traffic figure, no pace).
- `sector_register.xlsx` (sector codes, names in two spellings, areas, lane codes, base airfield distance).
- Distractors: `aircraft_maintenance_log.csv`, `wave_buoy_hourly.csv`, `airfield_fuel_uplifts.csv`.
Never filed: discharge clock, discharge hour, night discharge, catch by hour, inverse weighting, Horvitz, residual
  life, length bias, equilibrium law, tasking rule, tasking rate, why a flight was sent, naming rate, chance rate,
  placebo, dark ship, adoption, S-curve, logistic, still moving, conserved flow, any lifetime figure, any catch, any
  genuine share, any sector's discharges or tier, any transit forecast; no sentence anywhere that discharges happen at
  any hour or at night; no file ranks the sectors or scores a sector's discharges; no register of fishing or other
  vessels that could offer a naming rate.
Goldens: `patrol_tiers_2027_by_sector.csv` (sector, expected genuine discharges 2027, tier, the share of its
  2021 to 2026 genuine discharges the radar reported, the share of its alerts that were genuine discharges, its 2027
  transits) and `patrol_tiers_2027.xlsx` (sheet 1 the tiers and figures; then the lifetime fit and its AIC table, the
  catch per hour by sector, the netted passage-hour histogram and the weighted clock, the falsification check, the
  chance rates, the tasking rates and the weighted naming rate, the lane fits and the split path, the variant battery
  and the routes, all from `figures.json`).
Generator changes from architecture 4: the clock in `births`; the dawn and dusk pass times and the commercial rate;
  patrol sorties at random hours at twice the old rate, the tracking log's looks on station and on later sorties only;
  flights tasked by named status; lane codes CRK-S, CRK-N, DML, DML-NI on the logistic move; the fishing licence
  register and the manual's sentence on discharge hours removed; the 12-hour figure gone everywhere.
Delta of 2026-12-11 (step 2 re-identified; the build applies it, nothing else moves):
- World and pack: none. SEED 37, every constant, every file and every row as built at 729991d; F1, F2, F5, F6 and
  step 1's and step 3's routes are unchanged to the last digit.
- Step 2's golden: `joint_share(W, surv_delay(gform, laws[gform], netted_ages(W)))` (core.py): one likelihood over
  every alert's named status, each sector's shifted-date runs and every flight's outcome, a flown genuine slick found
  with a fitted find chance times its survival over the delay given its age at the report (the age law: the named
  alerts' report time less passage time, hourly bins to 48 h, the shifted-date runs' offsets netted). On the world:
  Avon Lane 0.5051, Dunmore Lane 0.4106, naming rate 0.498, find chance 0.900. `a_hat(kind="golden")` and `share` stay
  in core.py as the "tasking" route (0.5466, 0.4752), refused by the pin.
- V2 is now the likelihood's rebuilds (9): the lognormal law with the find chance fitted and at the manual's 0.90, the
  log-logistic at 0.90, the age law on 2 and 3-hour bins, the four halves of the shifted-date runs. F3 band 0.4899 to
  0.5202, F4 0.3804 to 0.4402.
- results.py: `joint_fit` on `surv_eq` and `strat_share` are replaced by core's `joint_share`, `surv_delay`,
  `netted_ages`, `strat_share`; `step2_routes` lists core's printed routes; the bootstrap is core's `BOOT` (seed 37,
  200 draws, alerts resampled within each sector, the tracking log held) with core's `B["TIGHT"]`.
- prompt.txt's pin sentence now reads "Where the record supports more than one estimate, take the one that uses every
  part of it that bears on the figure." (voice-check PASS, 972 characters); checks.py's SF15 asserts it.
- Goldens: the workbook's step 2 sheets become the age law, the survival over the delay at 1 to 4 h, the likelihood's
  shares, naming rate and find chance, and the routes table; the CSV's genuine shares from `R2["golden"]`;
  submission.md's step 2 sub-steps and Alternative Answers from core's printout.
- Frozen adds `joint_share`, `surv_delay`, `netted_ages`, `strat_share`, `AGE_E`, `BOOT`, `ALERT_COLS`.
- effort.json (results.py's `effort`): the sub-steps R1 and R3 carry no `step` and are graded as Step-by-Step, so each
  step's 25 rides on its result (R2, R4, R5); as written at 729991d a lost step keeps its sub-step's 12.5 and
  effort.py prices R1+R2 lost at 60 (precut's one FAIL, the same before this delta).
Free: texture, the distractors' content, the documents' genre and length (2 to 4 pages each), people (Peter Blake,
  Kate Reid, Graham Thomas, drawn from `guard.py names`), aircraft names, the confidence class rates.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: the share of each sector's 2021 to 2026 genuine discharges the radar reported | hard | S1 | Brannock Deep 0.1249; Glasson Outer 0.1294 | 25 |
| Independent step 2: the share of each sector's 2021 to 2026 radar alerts that were genuine discharges | hard | S2 | Avon Lane 0.5051; Dunmore Lane 0.4106 | 25 |
| Independent step 3: each sector's 2027 vessel transits | hard | S3 | Carrick Inshore 8,460; Dunmore Lane 19,240 | 25 |

Pair test: from core.py's lattice, each step's figures are unmoved by every other step's stump lost (F1 and F2 0.1249
  and 0.1294 with S2 or S3 lost; F3 and F4 0.5051 and 0.4106 with S1 or S3 lost; F5 and F6 8,460 and 19,238 with S1
  or S2 lost). Step 1 rests on the scene catalogue, the matching runs' passage hours and the tracking log; step 2 on
  the matching runs' names and passage times and the verification flights; step 3 on the AIS lane counts. Each left out alone: S1 lost
  files Avon Lane 120.6, Glasson Outer 128.1 weekly and Brannock Deep 67.7, Dunmore Lane 57.0 radar only; S2 lost the
  same four lower still (98.7, 97.1, 47.6, 49.9); S3 lost Dunmore Lane 59.3 radar only and Carrick Inshore 101.8
  weekly. In pairs: S1 and S2 lost leave Ellery Bank alone on a daily patrol and every other sector radar only; S1 and
  S3 lost file Avon Lane and Glasson Outer weekly, the rest but Ellery Bank radar only; S2 and S3 lost the same.
Combine: each sector's 2027 genuine discharges = its 2021 to 2026 alerts times its genuine share (step 2) over its
  catch of counted discharges (step 1, with the counted share of caught slicks), per recorded transit, times its 2027
  transits (step 3), against 75 and 150. The Combine figure needs every step right and is never graded.
Points shape: shares 25, 25, 25 (total 75); largest item 12.5; one hard step lost 60; any two lost 35; reflex route
  10; rigorous standard route 10; run routes 10 to 22.

## Alternative paths

Valid routes: (1) the golden: the tracking log's best form by AIC (log-logistic), the netted named passage hours
  weighted by the inverse catch at each hour, one likelihood over the names, the shifted-date runs and the flights
  (each flown slick's survival over its delay from its age at the report, the find chance fitted), the logistic split
  on the conserved flow; (2) the lognormal law (AIC 3.9 over the best, admitted) on 1, 2 or 3-hour clock bins: F1 and F2
  inside 0.1248 to 0.1281 and 0.1293 to 0.1324, same tiers; (3) the clock netted with half the shifted-date runs: same
  tiers; (4) the likelihood with the lognormal law, the find chance at the manual's 0.90, the age law on 2 or 3-hour
  bins and the four halves of the shifted-date runs: F3 0.4991 to 0.5069, F4 0.3904 to 0.4302, same tiers; the
  equilibrium residual life in place of the age-given survival lands inside the bands (0.5050 and 0.4107 with the find
  chance fitted, 0.4939 and 0.4027 at 0.90), same tiers: over a 1 to 4 hour delay the two survivals differ by 2 to 3
  per cent here (0.857 against 0.874 at 1 h, 0.510 against 0.520 at 4 h); (5) the split on a Gompertz or
  complementary log-log path, harmonic or monthly-dummy season: F5 8,082 to 8,775, F6 18,920 to 19,620, same tiers.
  The battery crosses these to twelve rebuilds, every one filing the golden's tiers.
Wrong approaches: (a) the named passage hours read as the hours ships discharge (or discharges at any hour): catch
  0.182 and 0.187 (0.193 and 0.198), Avon Lane and Glasson Outer weekly, Brannock Deep and Dunmore Lane radar only;
  ruled out by the falsification check (predicted mean age at first report 4.92 or 5.21 h against 7.02 observed, the
  golden 7.03). (b) The naming rate from the flight-confirmed slicks taken as they come (0.756): Avon Lane's share
  0.360, Dunmore Lane's 0.313, the same four sectors a tier low; ruled out by the flights' own tasking (0.55 to 0.60 of
  named alerts flown against 0.18 to 0.20 of unnamed ones in `verification_flights.csv` joined to the matching runs),
  which makes the confirmed slicks a sample selected on the naming. Every genuine slick named: 0.2718 and 0.2363, the
  same four a tier low; the raw OIL share of flights: 0.3299 and 0.2500, Avon Lane and Glasson Outer weekly, Dunmore
  Lane radar only. (b2) The tasking-weighted naming rate alone (0.497): 0.5466 and 0.4752, the golden's tiers but
  outside both bands; refused by the prompt's pin, as it leaves the flights' finds and failures and the ages unused.
  (b3) The flights by named status, each stratum's OIL share over its find chance: 0.4566 and 0.2287 with the age-given
  survival (0.4453 and 0.2232 on the equilibrium life at 0.90, 0.2758 and 0.1376 raw), Dunmore Lane radar only on 5
  finds in 20 flights; refused by the pin, as it leaves the shifted-date runs and the names of the unflown alerts
  unused. (c) Each sector's transits with monthly dummies, a
  trend and a step at July 2025: Carrick Inshore 14,117 and Dunmore Lane 13,163, Dunmore Lane radar only and Carrick
  Inshore weekly; ruled out by the lane codes (CRK-N plus DML-NI carries one stream, and the offshore share is still
  rising in the record's last month) and by policy 3.5's year being 2027, not the record's average.
  Measured on the cut pack at the build (results.py, `checks.py` J1 to J3): (d) other clocks for step 1, discharges
  uniform over 18:00 to 06:00 UTC (F1 0.1940, F2 0.1993), the alerts' scene hours (F1 0.1786, F2 0.1830), each moving the same four sectors; (e) today's
  level of the split carried through 2027, the last month's offshore share 0.869 (F5 9,576, F6 18,122) and the last quarter's 0.831
  (F5 10,041, F6 17,657), the tiers kept but both figures outside their bands, and the last twelve months as 2027 (F5 12,526, F6 14,655), Carrick
  Inshore weekly and Dunmore Lane radar only.
  Stage 4 (the determinism judge's FIX_NOW, measured on the cut pack by results.py's judge_forks, `checks.py` W1 to W3,
  SF23 to SF28, M4): (6) the Weibull, gamma and exponential laws, which fit the tracking log far worse (AIC 20.1 to
  22.0 behind), give F1 0.1305 to 0.1335 and F2 0.1347 to 0.1378, the same tiers (Dunmore Lane 80.5 to 82.2): valid routes now, the bands
  widened to F1 0.1214 to 0.1345 and F2 0.1258 to 0.1390 to admit them, every shortcut still outside. (f) One clock per
  sector, each on its own names over its own catch: F1 0.1196, F2 0.1333, Dunmore Lane's catch 0.1651 and 72.7 discharges, radar
  only; ruled out by the prompt's selection sentence (the pooled clock uses every sector's names) and by Dunmore
  Lane's own clock resting on 18.0 truly named alerts (judge: 0.1629 and 73.4, Monte Carlo homogeneity p 0.23). (g) One
  naming rate per sector in the same likelihood: Avon Lane 0.4706, Dunmore Lane 0.2370 (rate 1.000 on 20 flights, at the bound),
  Dunmore Lane 49.9 discharges, radar only; ruled out by the selection sentence and the data (seven rates against one,
  likelihood ratio 6.69 on 6 df, p 0.35; the manual's one matching tool on every alert, C5.1); the judge's figures agree
  (0.4706, 0.2370, 6.69, p 0.35). (h) The clock on bins wider than the passes allow: 4 h F1 0.1639, F2 0.1689, predicted age
  5.68 h (fails the age check; Avon Lane and Glasson Outer weekly, Dunmore Lane radar only); 6 h F1 0.1411, F2 0.1458, predicted
  age 6.88 h, the same tiers but outside both bands, refuted by the unbinned clock (0.1256 and 0.1301) and by the catch inside a
  6-hour bin (Brannock Deep 0.193 to 0.321 within 12 to 18 h) (judge: 0.1640 and 0.1684 at 5.62 h; 0.1410 and 0.1452 at
  6.79 h). (i) DML-NI's share held at its December 2026 level (0.869): F5 9,576, F6 18,122, the same tiers, both outside
  their bands (judge 9,563 and 18,066); ruled out because the share is still rising in the record's last month.
  Dunmore Lane over every admitted form crossed (792 combinations, the five lifetime laws and V1's bins and halves, V2
  with the equilibrium life, V3): 75.3 to 92.5, 80.8 to 92.4 with half the shifted-date runs, weekly throughout but thin
  (judge: 81.3 to 89.1 over 567 and 82.7 to 91.1; its lowest combination here is the gamma law with half the runs).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | the tracking log's lifetime law (log-logistic 6.636, 3.074 by AIC; lognormal admitted at 3.9) and each sector's scene schedule and usable wind | modeling | the tracking log, the manual's sighting rate, the handbook's wind window and report chance | the admitted forms (mean life 7.5 to 8.0 h) | method shortcut: none on this sub-step (a reflex, R140); the careful pass fits it right | - | Step 1 sub-step |
| R2 | the share of Brannock Deep's (0.1249) and Glasson Outer's (0.1294) 2021 to 2026 genuine discharges the radar reported | missingness-measurement | R1, the matching runs' passage hours, the scene catalogue, the policy's counted discharge | 0.1214 to 0.1345; 0.1258 to 0.1390 (every lifetime law the log fits) | method shortcut: the named passage hours read as the discharge clock (0.182; 0.187) | R1 | Independent step 1 result |
| R3 | each sector's chance-name rate from the twenty shifted-date runs and the age law of the genuine alerts at their first report (mean 7.02 h, chance names netted) | decomposition-attribution | the matching runs | the half-run and bin-width rebuilds | method shortcut: the equilibrium residual life for a flown slick's survival (inside the bands here, a same-call variant) | - | Step 2 sub-step |
| R4 | the share of Avon Lane's (0.5051) and Dunmore Lane's (0.4106) 2021 to 2026 alerts that were genuine discharges | validation | R3, the verification flights' outcomes and delays, the tracking log's lifetime law, the prompt's pin | 0.4899 to 0.5202; 0.3804 to 0.4402 | dismissed own evidence: the flights' tasking by named status set aside, the naming rate from the confirmed slicks as they come (0.756), so 0.360 and 0.313 | R3 | Independent step 2 result |
| R5 | the 2027 transits of Carrick Inshore (8,460) and Dunmore Lane (19,240) | forecasting | the lane counts, the notice's scheme date, the policy's transit definition | 7,909 to 8,949; 18,660 to 19,810 | method shortcut: monthly dummies, trend and a level step at the scheme (14,117; 13,163) | - | Independent step 3 result |
| R6 | each sector's 2027 tier: Avon Lane, Ellery Bank and Glasson Outer daily, Brannock Deep and Dunmore Lane weekly, Carrick Inshore and Fenwick Shoal radar only | synthesis | the lines 75 and 150, policy 3.5, R2, R4, R5 | the battery's twelve rebuilds, one call | method shortcut: the three steps' field defaults (any-hour clock, every genuine slick named or the found slicks as they come, a level step at the scheme) file Ellery Bank daily and every other sector radar only | R2, R4, R5 | Recommendation |

Carry-forward: F1 and F2 belong to step 1 and move with S1 only; F3 and F4 to step 2 and move with S2 only; F5 and F6
  to step 3 and move with S3 only (core.py's figure matrix).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 lifetime law and scene schedules | Missed | Right | Right |
| R2 step 1 figures | Missed | Missed | Right |
| R3 chance-name rates | Missed | Right | Right |
| R4 step 2 figures | Missed | Missed | Right |
| R5 step 3 transits | Missed | Missed | Right |
| R6 tiers | Missed | Missed | Right |
| Roughly | 0 of 6 | 2 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (written at the build)
Largest single hint: "ships discharge mostly in the evening after the dusk pass, so the radar catches those discharges
  least"; rescues 1 of 6 results (R2), and only for a run that then weights each caught hour by the inverse of its
  catch; S1 fixed alone on the reflex route earns 35.
Pair estimate: 10 on the v6 rubric (the careful but hurried pass loses all three steps and the call); a run that
  makes one step earns 35, two steps 60.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | a genuine discharge | any slick; a ship's oily discharge; one whose slick stays an hour or more | a ship's oily discharge whose slick stays on the water an hour or more | the prompt and `patrol_policy_2027.docx` |
| SF2 | the year | calendar 2027; the next twelve months | calendar 2027 | the prompt and the policy |
| SF3 | the tier at a line | 75 or 150 in the lower or upper tier | under 75 radar only, 75 to 150 weekly, above 150 daily | the prompt |
| SF4 | transits | ships through a sector either direction; port calls | ships through the sector either direction as the AIS lane counts give them, the moved northbound traffic in Dunmore Lane | `patrol_policy_2027.docx` and `ais_monthly_transits.csv` |
| SF5 | the basis of a year's expectation | one rate per transit over 2021 to 2026; a recent rate; a trend in the rate | one rate per transit over the six years times the year's transits | `patrol_policy_2027.docx` 3.5 |
| SF6 | the window of steps 1 and 2 | 2021 to 2026; since the scheme | 2021 to 2026 | the prompt |
| SF7 | the radar's usable wind and report chance | 2.5 to 11 m/s and 0.85; any wind and 1 | 2.5 to 11 m/s, 0.85 | `radar_service_handbook.pdf` |
| SF8 | the aircraft's sighting rate; a verification flight's find chance | 0.90; 1; the find chance fitted | 0.90 for the tracking log; the find chance fitted in step 2's likelihood (0.900) | `aircraft_operations_manual.pdf`; same call (V2 at 0.90); 1 refused by the likelihood |
| SF9 | the lifetime law | log-logistic, lognormal (admitted); Weibull, gamma, exponential (AIC 20 to 22 over the best) | the best by AIC | same call (V1; Weibull, gamma and exponential inside the widened F1 and F2 bands, same call, `checks.py` W1); a flown slick's survival over the delay from its age at the report or on the equilibrium residual life: same call, inside F3's and F4's bands (0.5050 and 0.4107 fitted, 0.4939 and 0.4027 at 0.90) |
| SF10 | the clock's bins | 1, 2 or 3 hours | 15-minute points pooled to 1 hour | same call (V1) |
| SF11 | the shifted-date runs used; the age law's bins | all twenty or any half; 1, 2 or 3-hour bins | all twenty; 1-hour bins | same call (V1, V2) |
| SF12 | the tasking rates | per sector; pooled; conditioned out | conditioned out (the likelihood conditions on the named status) | the pin (SF15); the tasking-weighted routes keep the tiers (0.5466 and 0.5477 on F3) |
| SF13 | the naming rate | one for the record; one per sector | one for the record, fitted in the likelihood (0.498) | the prompt's selection sentence and the data: one rate per sector moves Dunmore Lane to radar only on a rate at the bound from 20 flights, and seven rates do not beat one (p 0.35); see SF27 |
| SF14 | the 2027 transit model | harmonic or dummy season; logistic, Gompertz or complementary log-log split | harmonic season and trend, logistic split | same call (V3) |
| SF15 | which estimate where several are valid | any of the battery's rebuilds; the naming rates alone; the flights alone; a shortcut | the one that uses every part of the record that bears on the figure: the likelihood over names, shifted-date runs and flights | the prompt; the old "most tightly" left the measure open (bootstrap sd puts every genuine slick named tightest on F3, 0.0349, and the raw flights on F4, 0.0496; sd over the value puts the golden tightest on both, 0.123 and 0.256) |
| SF16 | duplicate deliveries and local-time scenes | kept; removed and converted | removed and converted to UTC | same call (hygiene, every run) |
| SF17 | the discharges counted | those whose ship is named; every genuine discharge | every genuine discharge, its ship named or not | `patrol_policy_2027.docx`, the definitions (a ship's oily discharge whether or not the ship is identified) |
| SF18 | a flight's outcome | OIL, NIL and nothing found in three spellings | OIL confirmed, the rest not | same call (hygiene, every run) |
| SF19 | an alert's named status | the actual date's run; any shifted run; a later re-run | the actual date's run (shift 0) | `ais_matching_runs.csv`'s shift column; same call |
| SF20 | the discharge clock where the record shows no discharge hour | uniform over the dark hours (18:00 to 06:00 UTC); the caught hours; the alerts' scene hours; any hour; the caught hours weighted by the inverse catch | the inverse-catch clock | the falsification check (observed 7.02 h, golden 7.03); on the pack every other clock lands outside F1's and F2's bands and moves four sectors: dark hours F1 0.1940, F2 0.1993, caught hours F1 0.1822, F2 0.1874, scene hours F1 0.1786, F2 0.1830, any hour F1 0.1925, F2 0.1975 (`checks.py` SF20) |
| SF21 | today's level of the lane split carried into 2027 | the offshore share in the record's last month or last quarter; the last twelve months as 2027; the split's path fitted | the split's path fitted | on the pack none lands inside F5's or F6's band: last month (share 0.869) F5 9,576, F6 18,122, same call; last quarter (share 0.831) F5 10,041, F6 17,657, same call (Carrick Inshore 72.2); seasonal naive F5 12,526, F6 14,655, Carrick Inshore weekly and Dunmore Lane radar only (`checks.py` SF21) |
| SF22 | the scheme and the new lane | a move on 1 July 2025; a recommended route with no pace | a recommendation from 1 July 2025, the lane coded DML-NI | `notice_to_mariners_2025_14.pdf` 1.1 and 4.1 |
| SF23 | which estimate the contract reports | the one the record supports most tightly; the one that uses every part of the record | the one that uses every part of the record that bears on the figure | policy 3.7 now states the prompt's selection sentence word for word (`checks.py` SF23) |
| SF24 | "most tightly" as a measure | bootstrap sd; sd over the value | none | the phrase appears in no shipped file, golden or block (`checks.py` SF24); the blocks carry no bootstrap sd |
| SF25 | the clock's bins wider than 3 h | 4 h; 6 h from 00:00 | 1 h | 4 h fails the age check (5.68 h against 7.02) and moves three sectors; 6 h keeps the tiers but lands outside both bands, refuted by the unbinned clock (0.1256, 0.1301) and the catch inside the bin (`checks.py` SF25) |
| SF26 | one clock or one per sector | pooled over sectors; each sector's own | pooled | the prompt's selection sentence; Dunmore Lane's own clock rests on 18.0 truly named alerts and moves it to radar only (72.7) (`checks.py` SF26) |
| SF27 | one naming rate or one per sector | one; seven | one | the prompt's selection sentence; Dunmore Lane's own rate sits at 1.000 on 20 flights, LR 6.69 on 6 df, p 0.35; the manual's one matching tool (`checks.py` SF27) |
| SF28 | the offshore share held at the record's end | December 2026's 0.869 carried; the path fitted | the path fitted | the share still rises in the last month; F5 9,576 and F6 18,122 both outside their bands, same call (`checks.py` SF28) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| the tier lines | 75 and 150 | the prompt and `patrol_policy_2027.docx`, the tier table |
| the counted discharge | a slick on the water an hour or more | the prompt and `patrol_policy_2027.docx`, the definitions |
| the basis of a year's expectation | one rate per transit over 2021 to 2026 times the year's transits | `patrol_policy_2027.docx` 3.5 |
| the radar's usable wind | 2.5 to 11 m/s | `radar_service_handbook.pdf` and `radar_scenes_2021_2026.csv`'s usable flag |
| the radar's report chance | 0.85 | `radar_service_handbook.pdf`, the detection section |
| the aircraft's sighting rate | 0.90 | `aircraft_operations_manual.pdf`, observer procedures |
| the scheme date | 1 July 2025 | `notice_to_mariners_2025_14.pdf` |
| the lifetime law | log-logistic (6.636, 3.074) | `slick_tracking_log.csv`'s fitted forms, spread over all five laws inside F1's and F2's bands (0.1214 to 0.1345, 0.1258 to 0.1390): Weibull, gamma and exponential at F1 0.1305 to 0.1335 |
| the discharge clock | 0.55 of discharges at 18 to 21 h | estimated: the netted named passage hours weighted by the inverse catch, spread over V1 inside F1's and F2's bands |
| the naming rate of a genuine slick | 0.498 | estimated in the likelihood, spread 0.497 to 0.503 over V2 inside F3's and F4's bands |
| a verification flight's find chance | 0.900 | estimated in the likelihood, spread 0.888 to 0.911 over V2 (the manual's 0.90 among them) inside F3's and F4's bands |
| the age law at the first report | mean 7.02 h, 46 per cent over 8 h | estimated: the named alerts' report time less passage time, the shifted-date runs' offsets netted, spread over V2's bins and halves inside F3's and F4's bands |
| the 2027 split of the northbound flow | logistic path on the record since July 2025 | estimated: V3 spread 18,920 to 19,620 on F6 |

Variant battery: 12 variants of every modelled transport (the admitted lifetime forms on 1, 2 and 3-hour clock bins,
  the clock on half the shifted-date runs, tasking rates pooled, the naming rate on four halves of the runs, the split
  on three curve forms and two season forms), crossed to twelve rebuilds, all filing one answer. V2 is the step 2 likelihood's nine rebuilds (two admitted laws,
  the find chance fitted or 0.90, the age law's bins and the four halves of the shifted-date runs).

## Leak check

The mechanical sweep (leak.py --asof 2027-01-12) gives REVIEW, no LEAK; the leak reader found no leak. Each REVIEW line:
- Sweep 3, `radar_alerts_2021_2026.csv` (0.3849, 0.1428, 0.1208, 0.1253): harmless; each is a feature centre's
  longitude in row data, matching an ungraded sector's figure now that the blocks list all seven sectors (Fenwick
  Shoal's genuine share, Avon Lane's, Ellery Bank's and Fenwick Shoal's reported shares); no graded figure appears.
  The stage 3 sweep's other two lines (the manual's Bonn code bound 200, the longitude 0.1005) left with the bootstrap
  draws and sds the blocks no longer state.
- Sweep 4, `aircraft_operations_manual.pdf` (report, flights, passage, member): harmless; the manual's own procedure
  words (pollution reports, verification flights, the matching tool's passage time, a crew member), naming no move.
- Sweep 4, `notice_to_mariners_2025_14.pdf` (dunmore, carrick, report, traffic): harmless; the notice's own subject,
  the July 2025 scheme and its reporting points, with no traffic figure and no pace.
- Sweep 4, `patrol_policy_2027.docx` (report, flights, passage, traffic): harmless; the contract's reporting duties,
  verification flights, a transit as a ship's passage, and the scheme in the issue table.
- Sweep 6, `patrol_sorties.csv`: harmless; patrol effort rows per sector, not a ranking on expected discharges.
- Sweep 6, `slick_tracking_log.csv`: harmless; tracking looks per find, with no tier and no genuine flag.

## Tried and rejected

- A call that names the k worst workshops: died because a top-k has no line to hold a margin against and the direct route got the order right.
- An aviation rotables setting (line-replaceable units across airframes): died on realism of the refit rule and on a published reliability method that covers it.
- A per-fitment mixture estimator with no state carried between fitments: biased on D and C; replaced by two chains fitted by forward-backward.
- The wear clock (hours since full rebuild, not since the job) as a stump: a closed card and a reflex once the workscope column is read; kept as a hazard term.
- A worn-rod reseal term and the overload term as stumps: mechanisms the rows carry, modelled on sight; one is dropped, one is a supporting term.
- Rod wear as a graded member with its own line: worth under three times the family's spread.
- A break-even line for each remedy: unpinned without filed costs, and filing them made the call a rule.
- Defects arising in service and not at changeouts: the states were not identified from the order of returns.
- The struts and positions to act on as 2027 flows, and as the two stumps' components: the prompt had to name both mechanisms to ask for them.
- A half fit on alternate quarters, and half fits on a sub-record: biased by cutting the chains; replaced by weights on the estimating equations with the states tracked over the whole record.
- A shipped write-up of mounting repairs: a validation handle for S2.
- Truck-side defects with no refit rule: a by-site average share landed the call, so S2 was a catch; the refit rule, stated in the standard, makes exposure follow the state.
- Pearson cell tests for nested poolings: admitted poolings that are false in the world; replaced by likelihood-ratio tests.
- A fixed pseudo-hours shrinkage: a constant only core.py knew; replaced by a method-of-moments pull.
- The pull list as a count over one half (7 to 20 struts) and the truck-side count as separate asks: two single-stump figures whose asking sentences named the mechanisms; replaced by one count per pit of positions carrying either condition.
- Defect sums by workshop as asks: replaced by claim counts on the agreement's more-likely-than-not test.
- Lines at 5 and 12, 5 and 13, 6 and 13, 7 and 14, and A's dial at 0.040: a member inside 8 per cent of a line under the freest rebuild on some seed.
- The exchange refit falling back to resealed units before a purchase: the repeat-return check no longer separated the frailty model from the golden (164 against 64 on seed 11).
- New struts bought with no core returned: about 1,900 idle units piled up in the stores over six years; replaced by the exchange arrangement against cores.
- One year-end figure for the fleet: the cut-off route priced 52 to 59 on seven of eight seeds; split by pit.
- Seeds 11, 12, 15 and 17 as the shipped seed of the first cut: a corelib row failed on each.
- The first cut's classes (lines at 7 and 16, A at 2.3 under the lower line, B at 24.2 over the upper, D at 11.3 between): A's band ran from 0.3 to 6.9, most of its class, so every route that took A under its line earned its component, and the cut at the warranty window landed both components (47 on the house rubric, 56 on v4). Replaced by A, B and D in the middle band, a line each side.
- A truck-side defect that takes a strut off slowly: the cut-off family crossed A's earned range at some setting between 500 and 2,000 hours; with a mean of 150 hours A reads under 7 at every setting.
- A strut defect that takes a strut off slowly, with a larger onset chance: one stump as a chance with no memory landed D and earned 94; and the first-order repeat check was matched by the plain fit (57.5 against 51.5), because exchange units and new struts sit only on positions that just lost one. The defect now fails a strut in about 300 hours on average and the check counts two early returns in a row.
- B as a very bad workshop (about 40 per 100, in step-in): the strut defect's chances free by workshop were supported at 5 per cent and moved B to 34.6, the freest rebuilds to 21 to 26. B sits near 20, and no workshop is in step-in.
- A rule that a strut is resealed only after it ran 2,000, 3,000 or 4,000 hours: D's golden moved by 4 either way from seed to seed and by 4 to 6 with S2 lost, so the components were no longer independent.
- A higher early-failure rate for new struts (0.08 and 0.15), to break the comparison with new struts: C's figure collapsed with S2 lost and D's fit drifted (14.5 against a truth of 21.3).
- The rebuild interval lengthened to 13,000 hours in 2024: enough reseals followed long fitments that the cut at 1,500 and 2,000 hours read D inside its earned range; 9,000.
- Lines at 7 and 34: the comparison with new struts filed the golden's call. Lines at 16.5 and 30: a member inside 8 per cent of a line under an admitted rebuild on 5 of 8 seeds. Lines at 13 and 32, 12.5 and 32 and 12 and 32: the hedge at 75 per cent filed the golden's call (C at 11.7 to 12.3 under the line). At 11 and 32 the hedge reads C 0.7 over the lower line and the cut at 2,000 hours reads D 0.8 under it.
- C at 5 and at 7 per 100, to lift the hedge's C clear of the lower line: the hedge moved by 0.6; at 7 the dearest halfway route earned 61 and D's golden fell to 18.2 against a truth of 22.5.
- The comparison with new struts taken on each side of the position's history: 13 new struts follow anything but an early return, so it is the same figure.
- A, B and D at about 27.5 per 100 with lines at 18 and 38, to put the cut at 2,000 hours and the hedge well clear of the lower line: on four seeds the dearest halfway route earned 56 to 66, D's golden fell 5 to 6 under the truth on two, S1's one-step fix filed the golden's call on three and an admitted rebuild came within 1 per cent of a line on seed 14.
- Seeds 13, 15 and 18 as the shipped seed: a corelib row fails on each (see Seed sweep).
- Architecture 1, the strut workshops' workmanship returns (a standing defect on the serial and one on the truck position, fitted together; a banded call at 11 and 32 returns per 100 jobs), spent at design after two cuts and never built: the first cut's band for A covered most of its class, so every route that took A under its line earned its component; the second held every corelib row on 5 of 8 seeds only, the halfway average-share routes earned 60 on three seeds and the lower line sat between two shortcuts' figures on the shipped seed.
- Architecture 2's first worlds at about half the present fleet (v4 to v21, about 300 aids): the bands, set by the fit's own uncertainty, were wide enough that the best simple estimator (a constant report chance per district with the record's battery-save level) earned over 50 on some seeds; the counts were doubled to 624 aids.
- A falsification slice on the South depot's lanterns alone (29 nights on seed 12): too few nights to separate the golden pair from one pair for the fleet; replaced by both depots' drop ratios on the slice from 12.30 to 12.44 V since a dawn under 12.20 V.
- The North depot at 11.85 and 11.95 V, and at 11.95 and 12.30 V: the first is a restore inside 0.10 V of the setting, which the datasheet's controller refuses; the second landed C2 under the maker's pair on two seeds.
- A seeded variant of the outage rate (vO1): C1's truth fell outside its band on seed 11.
- A degradation term in the panel yield (PDEG) and a traffic-dependent repair wait (TRV): each widened the bands more than it moved any shortcut.
- A traffic note in the 2027-28 inspection plan: it said out loud that the report chance follows traffic; dropped.
- An S1 check of the inspections' finds against the fitted report race: 16 finds against 11.6 under the golden and 10.3 under the reflex dating, so it separated nothing.
- Battery-save settings drawn without the controller's range (some lanterns at 12.36 or 11.71 V): a lantern the datasheet says cannot be set there; the draws are clipped to the adjustable range.
- A restore at 12.75 V for the South depot (12.25 and 12.75): a battery at rest seldom passes 12.70, so those lanterns never left battery-save and C2's truth ran to 12,340 hours.
- The South depot's pair raised (12.25 and 12.60, 12.30 and 12.60): the top of the adjustable range no longer overshot C2, and dawn volts under 12.30 V landed it.
- A traffic step in Inner Basin (vG1, vG4, vG5): Inner Basin rose into the top two and broke the call.
- One pair per district in place of one per depot (vP1, vP2): every district's S2 spread grew, the bands widened and the maker's pair and the pooled pair earned 54 to 60.
- Heavier traffic steps with no other change (vS1 to vS4, vT2), and the forward year's rounds made seasonal (vF): the constant report chance per district and the prevalence route still earned 54 to 66 on some seeds, and the seasonal rounds widened the bands so the S2 halfway routes rose to 54 to 60.
- The ferry withdrawn later, in 2025 (vM3): the constant report chance fell to 43 to 54, but C1's truth fell outside its band on seed 12 and the pooled pair earned 60 on seed 14.
- The bands narrowed by leaving the interval ends uncrossed with the conventions: 10 to 20 per cent narrower only, since the ends carry the width.
- Every count of the fleet doubled (vN2, 1,248 aids): the S1 halfway routes fell to 43 to 54, but the core ran 140 seconds, C2's truth fell outside its band on seed 12 and the call's nearest approach fell to 0.03 points on two seeds.
- The unmonitored lights doubled in the five districts whose traffic moved (vN3): the S1 halfway routes fell to 43 to 54, but the maker's pair and the pooled pair rose to 54 to 60, because the extra unmonitored lights thinned the South depot's lanterns' share in Southern Reach and Outer Banks.
- The unmonitored lights doubled in North Arm, Kelp Bay and Marina Approach only (vN4): the S2 halfway routes held at 48, but the constant report chance per district earned 54 on three seeds, landing Marina Approach, where traffic is heavy enough that a report comes within a few nights at any level.
- Outer Banks' traffic thinned to 2.5 passages a night as well as Marina Approach's (vN6): Outer Banks' band widened with its share of S1 and the constant report chance per district rose to 54 to 60.
- East Passage on the withdrawn ferry's route (vN7): its unmonitored lights carried it into the top two with LIT counted lit, so S2 no longer opened it.
- Southern Reach and Outer Banks doubled whole on top of that (vN8): the prevalence route fell to 48, but the Swanwick depot's low lanterns became the majority, so one fitted pair for the fleet snapped to its pair and earned 70 on seed 14, and Marina Approach's truth fell outside its band on seed 15.
- Outer Banks on the withdrawn ferry's route as well (vN9), and Marina Approach's summer swing damped on top (vN10): the constant report chance per district fell to 48 on two of three seeds, but the prevalence route held at 54, and one fitted pair for the fleet rose to 60 to 70 on seed 14 because the Swanwick depot's low lanterns became the majority again.
- The ferry withdrawn in May 2025 on the present fleet (vN12) and on the vN11 fleet (vN13): one season of the new traffic left the projection short (the golden's C1 45,946 hours against a truth of 53,110 on seed 13), the constant report chance per district and the prevalence route rose to 60, and Marina Approach's truth fell outside its band on seed 15.
- Leisure growth in Inner Basin's traffic (vN14): the constant report chance per district or the prevalence route still earned 54 to 60 on each of seeds 13, 15 and 17, and Marina Approach's truth fell outside its band on seed 15.
- Architecture 2 as it stood on 2026-12-07 (two critical components and a district ask whose figures moved with both stumps): failed the spec of 2026-12-07, because a figure graded across two steps is follow-through credit and the district Combine was itself graded; the same world was brought to three independent steps, each owning its own figures, the Combine ungraded.
- A third hard step from the world as it stood (the repair waits lengthening in winter, buoys dragged off station, the firmware batch's swapped columns, the receiver gaps in the traffic file): none reached a stump; each was either earned on sight, worth under three times its family's spread, or a hygiene move, so step 3 is the demanding works-plan count and the build is level 4.
- The north depot's pair moved to 12.00 and 12.30 V to give S2 a second open member: Inner Basin rose to 1.43 over East Passage and one pooled pair for the fleet snapped to the north depot's, so S2 opened nothing; the maker's pair kept.
- Step 1's year just ended graded on the realised dark hours: too noisy to band (Inner Basin's realised hours sat 164 per cent above its expectation on one seed), so it is graded on the expected hours at the fitted rates, including the spells unseen at the record's end.
- The per-district figures graded one criterion per district: priced the calibrated route at 45 and the rigorous at 44, at the edge of the gate, because a lost stump leaves most districts inside; each step's set is graded as at least 7 of its 9 districts inside their bands.
- Step 1 as S1 (each unmonitored outage dated from the report or the find, the report race fitted on the logged traffic): died on the duplicate guard on 2026-12-08, `ban.strategy` informative_censoring against ag_task12 v3, the live card registered immediately before task33; a relabel was refused, so the stump goes, not the label.
- Lens fouling between inspection rounds as step 1's replacement (each round reads the lantern before cleaning it, so the record holds every lens at its dirtiest and the hours below the nominal range are rebuilt from the fouling path between cleanings): prototyped on seed 12 and died; a saturating path fitted on each district's own readings landed every district on the golden (North Arm 517,394 hours against 517,394, Kelp Bay 263,904 against 263,904), so the most rigorous standard route earns it and naming the readings' timing leaves only routine work (a catch), and it shares with step 2 the reading that a light below its nominal range is unavailable.
- Primary-pack exhaustion, buoys dragged off station (tracked through the AIS-fitted buoys), self-clearing autonomy spells on unmonitored solar lights, the depots' spare-lantern pool and slippage on the works programme, each judged on paper as step 1's replacement: the first three are dated from a report or a find again (S1 under another name); the spare pool needs step 3's outage count (fails the pair test) and slippage sits in Outer Banks alone.
- The solar record as the station's seasonal mean times a lognormal day factor: died at the build on 2026-12-08, because it passed the top-of-atmosphere irradiation at 42.1 S in every month (the 99th percentile above it in all twelve, December up to 20.65 kWh per m2 against 12.34), which a solar-literate reader takes for a generated file or cleans, moving step 2; replaced by the top-of-atmosphere irradiation times a clearness index bounded at 0.77 with the same seasonal means and day-to-day persistence.
- The determinism judge's pass 1 (2026-12-08, DETERMINISTIC with SOLUTION_WRONG, FIX_NOW), repaired in the core: step 1's bands left out the general-traffic report chance fitted within each district (likelihood ratio 3.54 on 8 df, never refused), now admitted to the battery and the bands; step 2 counted a FAULT night's battery-save hours on top of the fault's logged hours (Inner Basin 43.2 and Marina Approach 28.7 hours over in the year just ended), now counted once, in 2027-28 by each lantern's expected fault share and in the truth night by night; the judge's replay without the save hours before a disconnect (9 to 14 per cent low in Inner Basin, Marina Approach and Kelp Bay) is refused by MS-04 3.1; its Main Channel of 1,026 is the log-drop capacity, refused by its residuals, not the pair (the LIT-only pair moves two lanterns and is admitted); the median-ratio yield admitted, one yield per watt and the outcome-selected yield refused by their printed tests; a hindcast of 2026-27 used as a pin, dropped (the golden's own charge model misses it by 8 to 17 per cent in five districts). The nearest approach fell from 0.239 to 0.140 points.
- Step 1 as a hard step on the report race (the interval-censored outage fit with a per-passage report chance by class on the nightly AIS): run 1 made it at full strength, 9 of 9 districts in band on both figures (R124), so the call fell on step 2 alone.
- Step 1 deepened by each light's own sighting share (2026-12-10, after run 1; the unit axis: the nightly passages are counted per district, a light off the track sees few of them, and only a per-light frailty on the report chance with each light's posterior carried forward recovers it): prototyped on seed 12 and died on the call. With 30 per cent of lights off the track (sighting share 0.015 to 0.05, the rest 0.7 to 1.0) the joint race of R124 errs both ways on the Combine (truth less R124: Kelp Bay +1.07, Harbour Entrance +0.17, Outer Banks +0.17; North Arm -0.98, East Passage -0.56, Southern Reach -0.35, Inner Basin -0.24 points), but the truth's top two and R124's are the same (North Arm and Kelp Bay, Kelp Bay 2.61 against East Passage 2.58 under R124), and S2 lost leaves Kelp Bay at 2.99, so neither stump opens a member. With the share set by district (East Passage half off the track) R124 reads East Passage 1.72 against a truth of 3.02, but one report chance per district (likelihood ratio 52.9 on 8 df, a stratification a careful run fits) reads 3.47 and files the truth's call, and S2 lost leaves East Passage second at 1.80.
- The ferry as a regular reporter (2026-12-10; a report chance per general passage that fell when the ferry went in May 2024): on paper only. It lowers only the three ferry districts under R124, so its member is Kelp Bay or Southern Reach entering the second slot (+1.48 and +1.06 points needed, their unmonitored hours 1.7 and 1.5 times R124's), the slot S2 already opens; once named its remedy is the fit window cut at the withdrawal, a filter, so a catch.
- Step 3 made hard (2026-12-10): a wear-out hazard on battery or lantern age from the register's dates is the runs' reflex (R116, R118, R121, R123); the works programme's 18 buoys chosen on their own outages (regression to the mean, L13 and L14) moves Outer Banks alone by 0.46 points at most, a district 1.8 points from the line, and sits only in the works district.
- Any second hard step under the top-two call (2026-12-10): North Arm stands at +3.71 points, 6.64 of its 6.71 per cent unmonitored hours that R124 lands (run 1: +3.87), so only the second slot is contested; S2 lost can only lower East Passage, and a stump whose shortcut also lowers the slot's holder opens East Passage again (corelib's row `open members opened by different stumps` needs two). A second member opens only where a stump's shortcut raises a rival over East Passage: Main Channel's unmonitored hours 1.67 times the golden's (+0.32 points), Harbour Entrance's 2.2 times, Inner Basin's 1.6 times; the largest overstatement on a rival in the prototypes is Inner Basin +0.34 and Southern Reach +0.36 points. Architecture 2 holds one hard step the runs miss (S2), so the call falls on one step.
- Step 3's district counts banded on the count family alone (2026-12-08 to 12-10): run 1's rates sat inside their bands (beacon 0.4818, buoy 0.6781) and 4 of its 9 district counts outside (Marina Approach 87.2 against 77.7 to 86.8); the counts' bands now hold the counts at the corners of the rates' bands and are graded on eight of nine, so run 1's counts land 9 of 9 and the fault log's yearly count 7 of 9 misses.
- Architecture 2, the Corran Harbour lantern retrofit (unmonitored outages dated by a joint interval-censored fit with a per-passage report chance; battery-save logged LIT), spent 2026-12-10 at the author's word: platform run 1 made step 1 (now reflex R124) and missed only step 2, so the call fell on one hard step, and the redesign pass found no second hard step under the top-two call; re-rooted to architecture 3.
- Architecture 3 candidates screened on paper (2026-12-10): airport noise monitors (a recording-algorithm inversion; the event-detection rule once read is executed), low-cost particulate sensors (the humidity growth curve is a reflex fit), nitrogen dioxide diffusion tubes under local air-quality management (the bias-adjustment chain is filed in the field's guidance, so the whole chain is one reflex), river nutrient loads, groundwater triggers, a radar rain relation, a seismic traffic light and bathing-water classification: each either a filed textbook chain or a single correction.
- A coastal step on skew surge against non-tidal residual (2026-12-10): a definitional fork; pinning the term hands the method over and leaving it open is a second defensible answer.
- The river step as record extension by MOVE.1 alone (2026-12-10): one factor from the both-observed cases, a catch once named; kept only with the tributary floods the upstream gauge never sees, at their own rate and size.
- The first architecture 3 core (2026-12-10): a channel deepened in yearly steps to 11.0 m with a 2027 plan to 11.6 m read past the record, the office's constants from 2006 to 2024: the depth relation's form (linear, log, quadratic) moved Carran by 1.0 alert, S1 alone flipped Brackley Quay (8.52 to 5.27) and the generous route filed the golden's call (every miss below the line). Replaced by a dredge to 11.5 m in 2023, silting since and the 2027 maintenance dredge back inside the record's range, and Dunlin Bay inside the dredged reach so the design depth lifts it over the line.
- The field checks three times a year from installation (2026-12-10): a per-gauge constant loss fitted to all checks landed the 2027 count (Carran 5.66 against 5.71), so S3 was a catch; the checks now start with the 2022 contract and the checks' average loss held for the record over-reads (Carran 6.81).
- Field checks from 2025 only (2026-12-10): the wear's form (straight against compounding) moved Carran and Elmsford by 0.5 alerts with nothing in two years of checks to choose; five years from 2022 refuse the compounding form by misfit (7.1 and 11.3 times).
- Brackley Quay's direct and calibrated routes landing the call (2026-12-10): with six town years from 2021 and a mild dry spell the town gauge's own count (4.50) exceeded the golden; the gauges now start in 2019 in a drier spell (rate x0.62) and Glenarrow's bucket was renewed in 2020, so the calibrated loss (0.00195) under-corrects the old gauges.
- The tips shipped as whole tips counted by the minute (2026-12-10, the first cut): the per-minute inversion is convex, so a whole 0.2 mm tip inverted as a one-minute burst over-corrects (Glenarrow's referee 2065.9 against 2053.8 on the world's own storms, the golden beaten by the hour-total route on the pack); the loggers now ship tip times and the minutes are rebuilt by spreading each tip over the interval since the previous one (2053.0).
- A compounding wear fitted free as a battery member (2026-12-10): it fits the checks only by putting a new bucket's loss at 2.6 to 2.8 times the manual's figure (13 standard errors), and it widened F5's band to 6.17 (and F6's to 5.39 on the pack) so the hour-total route landed inside; refused by printed test, F5's band is 5.55 to 5.90 and F6's 4.59 to 4.93.
- The coastal golden on the world's exact high-water pattern (2026-12-11, finding 1): no shipped file holds it; a
  solver's own harmonic fit put Brackley Quay and Carran at 4.95 and 4.99 against floors of 5.01 and 5.09. Fitted from
  the record with the office's predictions for 2027, the tables printed to 0.1 m moved Dunlin Bay 13 per cent by
  rounding alone, and every fit sat 0.0014 low in spring-neap ratio (the mean surge absorbed into the amplitude) and
  3 per cent low in 2027 (the M2 nodal factor on the diurnal term the world left unmodulated): the battery's spread
  reached 0.88 at Brackley Quay and 0.67 at Carran and the pairs room failed. Fixed in the world (the centimetre, the
  mean surge in the MSL, the nodal factor on the whole pattern), spreads 0.555 and 0.326.
- Believable bucket losses under profile pairs (2026-12-11, finding 2): new-bucket loss 0.0003 per mm/h and wear 0.000045
  to 0.00008 a year (24 mm per 100 tips at 150 mm/h at worst) left S3's worth at 0.51 (Carran) on the present storms;
  convective bursts (median peak 85 to 115 mm/h, e-folding 2.5 to 9 minutes) raised it to 0.81 and 0.82 while the
  empirical-tail form moved Carran 0.61, so the pairs room, the generous route (held loss inside F5, 60) and the
  rigorous and direct routes at Carran (8.33, 8.05) and Elmsford (8.13, 8.13) failed; with twice the storms 1.2 to 1.4,
  and more uniform storms broke the exponential tail (golden 8.08 against the record's 4.40). Profile each (S1 on
  Carran, S2 and S3 on Elmsford) left S3 2.8 times Elmsford's spread and its over side filing the golden's call.
- Step 3 re-drawn on fixed clock-hour totals carried to the policy's sliding 60 minutes (2026-12-11, the author's
  rebuild of step 3): prototyped with frontal rain and embedded coastal bursts, hourly totals at the towns and minute
  data at Glenarrow. The towns' heavy-storm ratio of the 60-minute to the clock-hour maximum came out 1.10 to 1.14,
  the textbook constant is 1.13 and Glenarrow's calibrated ratio 1.07 to 1.11, so the textbook landed Carran within
  1 per cent (5.53 against 5.50) and the calibrated ratio within 6 per cent (5.22). A gap needs 25 to 50 mm/h bursts
  carrying the alert storms, with thresholds near 15 mm at five storms a year, beyond the west of Scotland's climate.
  Any minute-resolution record (the towns' own tips summed to clock hours, or a second site) is the overlap a run
  calibrates on sight.
- Wind-driven undercatch at exposed town gauges (2026-12-11, screened on paper): the only believable mechanism of
  the needed size (10 to 20 per cent of frontal rain in gales). Its correction is a catch ratio on wind, fitted on
  sight from any pit-gauge pairs (the obvious covariate) or executed from a published transfer function, so it is a
  reflex either way.
- Informative gauge outages (2026-12-11, screened on paper): rain lost while a gauge is down in the storms that
  matter. This is R124's class (interval-censored outages with a report chance), modelled on sight once the outage
  log ships.
- What the frozen steps leave to step 3 (2026-12-11, arithmetic): under profile pairs only Brackley Quay carries both
  S1 and S2, so a second open member must be Carran (S1 with S3) or Elmsford (S2 with S3).
  - Carran's frozen coastal count (5.55, S1 lost 3.19) needs a surface-water count of 4.81 plus twice the family's
    spread there (0.33), at least 5.46 a year, and S3's shortcut under 4.81.
  - The binding term is the rigorous route. Carran is then open, so the rigorous route must land it under the line.
    The frozen rigorous tide count is 3.96, so the rigorous surface-water count must be under 4.04: at least 26 per
    cent below the golden, whatever the threshold.
  - A 60-minute threshold that five or six storms a year reach in the west of Scotland gives a count elasticity to
    depth of about 2.5 to 3. So the field's best standard correction must be about 10 per cent low in depth at alert
    intensities. No believable gauge error survives a standard correction by that much: clock-hour transfer 2 to
    6 per cent, wind undercatch a few per cent after a catch curve, bucket losses under 2 per cent at 10 mm/h.
  - Elmsford alone does not answer the S1 and S3 pair (no coastal count). Dunlin Bay's tide shortcut barely moves it
    (5.48 to 5.42), so no over side serves either.
  - Profile each fails S2's over side (Brackley Quay and Elmsford are both on the list) and leaves 0.06 of room on
    Brackley Quay.
  - Level 4 (step 3 light) opens Brackley Quay alone.
- Level 4 with S1 and S2 frozen and a demanding S3 (2026-12-11, the author's ruling).
  - The world: storms of frontal rain with embedded showers at believable rates (wettest-hour annual medians 8.8 to
    13.4 mm, thresholds 8.3 to 11.6 mm in 60 minutes, 0.7 to 3.9 alert storms a year). The tip loss is 0.00055 to
    0.00066 per mm/h, inside the published range, and tip times are logged 2007 to 2026. The golden counts the tips'
    wettest 60 minutes; the step's short route, the loggers' hourly summary, lands 27 to 40 per cent low, outside the
    band. The referee holds: Glenarrow's weighing gauge, golden off 1.2 against the hourly summary 51, the tips binned
    by the minute 19.2, and the hourly summary times 1.13 29.1.
  - Profile pairs fails for structural reasons. Each hard step lost alone must keep the call, so fixing either stump on
    the reflex route lands it (72 against 30, over a third). The lattice holds one wrong call, and only Brackley Quay
    opens (the one town with both a coastal and a river count). The generous route earns 58, because S2's
    over-correction stays in R2's band (4.357 and 6.333) and S3 is earned. With Carran and Elmsford off the list, the
    cutoff routes file the golden's call.
  - Profile each (Carran's surface water 3.80, Elmsford's 2.63) clears every row but two, both from frozen S2.
    - S2 two-sided: S2 moves only Brackley Quay and Elmsford, both on the list, so its over-correction files the golden's
      call.
    - The generous route earns 58: R2 27.5, R3 20 and instructions 10.

- Architecture 3 (Lorne Firth Council's 2027 frequent-alert list: the tide read at the re-dredged channel's depth, the
  young river gauges extended by MOVE.1 with their unseen tributary floods, each tipping bucket's tip loss along its
  wear) spent 2026-12-11 at the author's word after the build reached stage 3: the third hard step held only with a
  bucket loss no hydrometrist would accept (half the rain at 150 mm/h); believable losses, clock-hour transfers and
  west-of-Scotland storms could not carry a hard step, and level 4 on the coastal and river steps alone failed corelib
  under both profiles (the river step's over side only lifted towns already on the list, so the generous route earned
  58). Lessons kept: the golden never reads a pattern only the generator knows (the tide shape), the bands hold a
  solver's own fitted forms, every dial is believable to a specialist.
- Architecture 4 screen, killed on paper: a gamma dose-rate early-warning network's alert tiers (radon washout, snow
  attenuation, counting noise): the dose record observes the outcome directly, so the hardness rested on forward
  changes, and the wind-sector washout is modelled on sight; an air-quality analyser network's calibration-visit tiers
  (drift caught by neighbour cross-checks, a discontinued cross-check, a contractor calendar): one strong step, the
  others reflex hygiene, and the nouns swap to any sensor network; a dam's hydrostatic-season-time monitoring (an
  operating-rule change confounding the reservoir and time terms, drain clogging): specialist realism at risk and the
  maintenance-log steps reflex.
- Architecture 4 first core (slick lifetime median 6.4 h, log-spread 1.05, every discharge counted): the re-sightings
  read as lifetimes moved the radar's catch by only 13 per cent (the lifetime reading's wider spread cancels most of
  the length bias at that log-spread), and the residual-life law left the lifetime's short end unidentified (the
  Weibull, lognormal and Erlang forms gave mean lives of 3.7 to 7.5 h on the same log), so the battery could not hold a
  call. Mended by counting discharges whose slick is visible an hour or more (the policy's definition; the forms then
  agree on the catch within 2.5 per cent), a log-spread of 1.3 at a 4-hour median (0.5 h to 34 h between the 5th and
  95th percentiles), and the patrol's return leg in the tracking log.
- Architecture 4, the busy lane with a chance-ship rate of 0.30 and a genuine share near 0.2: the genuine share's
  sampling error over six years (about 20 per cent) put the golden on the wrong side of the line from the world's;
  the busy lanes now carry chance rates of 0.14 to 0.16 and genuine shares near 0.43.
- Architecture 4's goldens for F1 and F2 from 3,000 fixed lifetime draws and random births (2026-12-11, the build's
  gates): the exact share under the golden's own law was 0.252 against a draw figure of 0.265 and a band floor of 0.248,
  so a solver's exact route sat at the band's edge. Replaced by exact integration (the law's tail ratio; the report
  curve integrated between the breakpoints where a window scene enters or leaves, births weighted by each month's
  recorded transits); F1 0.2512 and F2 0.2054 equal the build's verifier (0.2512, 0.2053), F2's band holds a solver's
  own quadrature (plus or minus 7 per cent).
- A 12-hour upwind matching window as a pin (2026-12-11): the world's own-ship passages run up to 119 hours before the
  alert (153 of 657 beyond 12), so a filed cap contradicts the shipped passage times; the back-track has no limit and
  the chance ships' offsets are measured from the shifted-date runs.
- The coastguard agency as the organisation and measurement as the weight (2026-12-11, `guard.py heart` BLOCKs
  `ban.org_family` against ag_task4 v2 and `ban.weight` against ag_task2 v2): redrawn as the contractor that flies
  the surveillance under contract (professional services) with the weight on the hard-to-measure discharges; the core
  does not move.
- Architecture 4's battery on lognormal and Weibull only (2026-12-11, the determinism judge): the log-logistic, gamma,
  two-exponential mixture and generalised gamma sit within 2 of the best log-likelihood and moved F1 to 0.219 to 0.279
  and F2 down to 0.185 against bands of 0.233 to 0.268 and 0.191 to 0.220; all six forms on three windows are now in
  the battery. The mixture on the log cut at 24 hours has no maximum (its likelihood runs flat along a slow component
  the cut cannot see) and is held at a 1,000-hour tail; a 3,000-hour tail made the fit's coordinate search unstable.
- Route 6's growth at the world's own yearly 2.5 per cent (2026-12-11): a constant only core.py knew; the fitted trend.
- The matching run named as the tightest estimate under 3.6 (2026-12-11): the joint fit of runs and flights is tighter; it is now a valid route inside F3's and F4's bands, same tiers.
- Architecture 4 as built (2026-12-11): Response 1 made step 1 by reflex (the residual-life inversion and the scene replay, R140) and step 3, and missed only step 2 (the naming rate from the fishing register, L128); one hard step lost is level 3 in practice. Redesigned for three hard steps.
- Architecture 4 (2026-12-11), spent after run 1: the run made the residual-life inversion with the scene replay (now
  R140) and the traffic step, missed only the naming rate (taken from the fishing register decoy, L128); the call fell
  on one hard step. Redrawn as architecture 5 with three new hard steps and no decoy.
- A joint clock and lifetime fit on daytime patrols (2026-12-11): the equilibrium law fitted to day-only finds put the
  median at 8.5 to 12 h against 4 h and the catch at 0.27 to 0.30 against 0.16 to 0.18, a lifetime-inversion twist the
  brief refused; patrols fly at random hours instead.
- The tracking log checked at the radar scenes (2026-12-11): the scene gaps depend on the find's hour while the young
  slicks are found in the evening, so the pooled equilibrium likelihood was misspecified (the world's lognormal refused
  at AIC 7.6 with three times the finds); the log keeps only the aircraft's own looks, at gaps that do not depend on
  the hour.
- A lifetime log-spread of 1.3 and 0.85 under the hour-weighted clock (2026-12-11): the admitted forms moved the catch
  by 7 to 13 per cent (the night catch reads the lifetime's tail), more than a third of S1's worth; a log-spread of 0.7
  at a 6-hour median with twice the sorties lets AIC refuse Weibull, gamma and exponential (20 to 22) and the two
  admitted forms agree within 3 per cent.
- Oil-on-water hours as the estimand (2026-12-11): stable across forms under a uniform clock but not under the
  hour-weighted one (5 to 9 per cent), and an odd quantity to ask for; kept the policy's counted discharges.
- The split's straight-line trend as S3's over side (2026-12-11): capped at one it barely moved Dunmore Lane; the over
  side is the new lane's own growth carried forward.
- Carrick Inshore as S3's open member (2026-12-11): the direct route (the hurried transits over-counting Carrick
  against the hurried catch and the flights' share under-counting it) filed its tier right; S3 opens Dunmore Lane.
- A drift-transfer step between sectors (2026-12-11): slicks drift too little in their life to cross sectors.
- A receiver change in the AIS counts as a measurement-basis break (2026-12-11): a one-fact catch once the flag is read.
- An analog-event ramp for the scheme (2026-12-11): the ramp on each sector's total is the runs' reflex (R134) and
  overshoots; the split on the conserved flow is the method.
- Step 2's golden as the tasking-weighted naming rate alone (architecture 5 as drawn): a sound estimator the prompt's "most tightly" could not hold, as the one likelihood is tighter by sd and by sd over the value (F3 0.062 against 0.079) and lands 8 and 16 per cent away (0.5051 and 0.4106 against 0.5466 and 0.4752); replaced by the likelihood, the pin reworded to the record's every part.
- Data volume where step 2 is thin as the fix: the names and the flights measure a sector's share independently (Dunmore Lane's sd over the value 0.26 and 0.34), so no realistic volume brings the naming-only and flight-only routes inside 3 per cent of each other; killed on paper.
- The equilibrium residual life as a step 2 shortcut: the age-given survival over a 1 to 4 hour delay is within 2 to 3 per cent of it in this world and the fitted find chance absorbs the rest; it lands inside the bands and is a same-call variant (SF20).
