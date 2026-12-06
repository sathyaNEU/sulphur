# task3: Harrowmere Regional Transit Commission, where fare inspection pays for itself in 2027

## Tags

**Domain:** Other, Urban & Regional Science (Municipal service-demand & resource allocation).
**Analytical objective:** Opportunity Sizing & Decision Support.

## Final Recommendation

Fund the fare inspection program in 2027 on Ashby, Brook, Garrow and Holt, where 60 per cent of the fare revenue lost to riders without a valid fare covers the corridor's cost (525.0, 443.4, 254.8, 231.7 CAD thousand lost); do not fund Calder, Dunmore, Elm and Fenner. This rejects funding Ashby and Brook alone, which is what the counter record and the check log give when read as they stand (Garrow 130.8 and Holt 101.8 against lines of 204.8 and 217.5), because the counters miss boardings at busy doors and the check log records fewer riders without a fare while officers are visibly at work.

## Supplementary Questions

### corridor_lost_fares_2027.csv

One row per corridor in alphabetical order: its routes, boardings carried in 2026 (thousand), the share of its riders without a valid fare when no inspector is about (per cent), the fare revenue (CAD thousand) it will lose in 2027, its line under the funding rule (CAD thousand) and whether it clears it.

1. The fare revenue each corridor will lose in 2027 to riders without a valid fare, in CAD thousand, and whether it clears the corridor's line:
   a. Ashby: 525.0 (band 505.6 to 548.1), clears its line.
   b. Brook: 443.4 (band 428.1 to 458.9), clears its line.
   c. Garrow: 254.8 (band 232.3 to 265.4), clears its line.
   d. Holt: 231.7 (band 219.9 to 244.5), clears its line.
   e. Dunmore: 181.9 (band 175.3 to 188.3), short of its line.
   f. Calder: 168.5 (band 161.7 to 187.2), short of its line.
   g. Elm: 149.6 (band 138.7 to 154.8), short of its line.
   h. Fenner: 117.8 (band 113.5 to 123.6), short of its line.

### inspection_program_2027.xlsx

First sheet: the call, then each corridor's boardings, share without a valid fare, lost revenue with its band, recoverable revenue, cost and line, with a chart of lost revenue against the line; then one sheet per stage by corridor and time band (boardings recorded and restored with the fitted miss by sensor type; the share recorded and with no inspector about with the fitted recording conditions; 2027 boardings, unpaid boardings and lost revenue), a sheet of every other reading with the set it funds and the records' own checks, and a sheet of every rebuild of the two fits with its test.

## Critical Components

1. Holt carried **1,982 thousand boardings** in 2026 (band **1,918 to 2,029 thousand**).
2. **11.12 per cent** of Garrow's riders travel without a valid fare when no inspector is about (band **10.34 to 11.42 per cent**).

## Step-by-Step

1. Conformed the records. `apc_stop_counts_2026.csv` holds 117,574 stop rows; 683 are runs out of service (`in_service` N, zero passages, not revenue service under PCS-2 section 1.2) and 272 are a second upload of a month's summaries for one route and band (a second `load_id` on the same key), which leaves 113,462 stop rows in 5,651 trip groups by route, direction, time band, sensor type and month. Routes were mapped through `route_register.csv` (6 routes renumbered at the 3 May 2026 service change, both numbers posted in May), stops through `stop_register.csv`, sensor types read in either case and doors per type from `fleet_sensor_register.csv`. `inspection_checks_2024_2026.csv` holds 226,409 checks in 6,518 sweeps; 5,295 check rows in 140 sweeps were keyed from paper (stop order as B or B+n, whole minutes); 2,644,605 riders checked, 145,717 without a valid fare (5.51 per cent across the network as recorded).
2. The records read as they stand: Holt's counters record 1,620 thousand boardings in 2026 and Garrow's checks record 6.53 per cent of riders without a valid fare. Recorded boardings times the share recorded by corridor and band, carried to 2027, give Ashby 279.4, Brook 203.8, Garrow 130.8 and Holt 101.8 CAD thousand, so only Ashby and Brook clear their lines. That is the reading this analysis rejects.
3. Boardings carried in 2026. Passages out fall below passages in on 57.1 per cent of the 5,651 trip groups, and for every sensor type only in aggregate, by 6.9 per cent of passages in on type A, 4.6 on B, 3.4 on C and 1.7 on D. Two checks the counter rows make of themselves read any way of restoring them. The closing gap: over the trip groups, the sum of the absolute difference between passages in and passages out after the corrections and before the two sides are set equal, per 100 corrected passages (in plus out). The type disagreement: for each older sensor type (A, B, C) and each time band, over the route, direction and month groups in which both that type and type D ran, the type's restored boardings per trip summed over type D's; the largest distance of the twelve ratios from 1, per 100. As recorded they read 7.42 and 20.7, type A at 0.870, 0.849, 0.793, 0.958 of type D by band (AM peak, midday, PM peak, evening). Scaling each trip group to the mean of its two sides closes every trip but files Holt at 1,573 thousand (7.42 and 20.0; type A 0.800, 0.827, 0.815, 0.953 of D); the larger side files 1,746 (7.42 and 13.4; 0.875, 0.896, 0.866, 0.980); the specification's flat 2 per cent reads 7.42 and 20.7, a flat tenth on busy doors 5.53 and 20.3, sensor types scaled to type D 5.66 and 9.7.
   The load on a door: for each route, direction, time band and sensor type, a stop's passages in plus passages out over the year, over the year's trips and over the doors of that sensor type in the fleet register (502 such groups). The miss: a piecewise-linear curve of that load with knots at 2, 4, 7, 11, 16 and 24 passages per door, zero below 2 and flat above 24, one curve for the way in and one for the way out for each of the four sensor types (40 coefficients); true passages are recorded passages times one plus the curve. The fit: for each sensor type, weighted least squares over its groups on the condition that corrected passages in equal corrected passages out over the group's stops, weights one over the root of the group's recorded passages. The closing: each of the 5,651 trip groups (route, direction, band, sensor type, month) is closed on the mean of its two corrected sides, and boardings are the closed way in, summed by corridor and band. The fitted miss, per cent of true passages at loads of 4, 7, 11, 16 and 24 per door, way in: type A 4.2, 11.6, 30.6, 35.9, 35.7; type B 0.7, 8.3, 19.0, 25.1, 25.5; type C 2.4, 7.9, 19.1, 25.1, 25.5; type D 1.3, 5.3, 12.2, 18.1, 17.7; way out: type A 5.3, 16.2, 40.5, 45.0, 44.5; type B 2.0, 10.3, 25.1, 31.7, 32.1; type C 2.9, 9.8, 24.8, 32.3, 31.3; type D 1.4, 6.8, 15.8, 23.3, 18.5. The closing gap falls to 0.62 and the type disagreement to 1.4 (type A 0.998, 0.993, 1.009, 1.014 of D); 10.8 to 18.3 per cent of each corridor's boardings are restored, and Holt carried **1,982 thousand** (recorded 1,620).
   Every rebuild of the curve meets one test: a closing gap within 1.25 times the fitted curve's, a type disagreement of 5.0 at most, and no more than 1.0 per cent missed at one passage per door (PCS-2 annex A's single-file test). 35 of 67 rebuilds pass (other knot sets with a first knot from 1 to 3, other weights, the month's load, the load over all sensor types, month groups, each half year, a light ridge, the miss as a share, no closing or the larger corrected side, curves leaned together by up to 7 per cent), and across the 34 besides the fitted curve Holt runs 1,936 to 2,010 thousand. A curve allowed to start at 0 or 0.5 leaves 1.96 to 10.95 per cent missed at one passage per door. Against the rival forms, closing gap then type disagreement: a straight line above 0 to 3 leaves 1.92 to 2.01 and 6.7 to 10.3; powers of the load (0.8, 0.65, a square root, 0.25) 1.33 to 1.72 and 5.9 to 20.4; a log above 1 to 5 1.25 to 1.76 and 5.2 to 21.8; one curve for all sensor types 1.76 and 17.5; one curve for both sides 2.64 and 14.5. Every refusal:

   | Refused rebuild of the curve | Closing gap | Ratio to the fitted curve's | Type disagreement | Missed at one passage per door (%) | Refused on |
   |---|---|---|---|---|---|
   | load each side's own | 0.82 | 1.33 | 7.8 | 0.00 | closing gap, type disagreement |
   | curves leaned to 0.90 | 0.87 | 1.41 | 2.3 | 0.00 | closing gap |
   | curves leaned to 1.10 | 0.87 | 1.40 | 2.6 | 0.00 | closing gap |
   | sensor types pooled | 1.76 | 2.83 | 17.5 | 0.00 | closing gap, type disagreement |
   | in and out pooled | 2.64 | 4.26 | 14.5 | 0.00 | closing gap, type disagreement |
   | knots 0.5,1,2,4,7,11,16,24 | 0.62 | 0.99 | 2.4 | 5.86 | missed at one passage per door |
   | knots 0,1,2,4,7,11,16,24 | 0.61 | 0.99 | 6.6 | 10.95 | type disagreement, missed at one passage per door |
   | knots 0,2,4,7,11,16,24 | 0.62 | 1.00 | 1.6 | 1.96 | missed at one passage per door |
   | quadratic above 2 | 0.93 | 1.50 | 8.4 | 0.00 | closing gap, type disagreement |
   | cubic above 2 | 0.79 | 1.27 | 9.2 | 0.00 | closing gap, type disagreement |
   | cubic above 1 | 0.85 | 1.37 | 10.9 | 0.00 | closing gap, type disagreement |
   | quartic above 0 | 0.68 | 1.10 | 3.5 | 2.88 | missed at one passage per door |
   | linear above 0 | 1.94 | 3.13 | 6.7 | 4.02 | closing gap, type disagreement, missed at one passage per door |
   | linear above 1 | 1.92 | 3.09 | 8.2 | 0.00 | closing gap, type disagreement |
   | linear above 2 | 1.95 | 3.14 | 9.5 | 0.00 | closing gap, type disagreement |
   | linear above 3 | 2.01 | 3.24 | 10.3 | 0.00 | closing gap, type disagreement |
   | power 0.8 above 1 | 1.72 | 2.77 | 6.0 | 0.00 | closing gap, type disagreement |
   | power 0.65 above 1 | 1.62 | 2.61 | 10.2 | 0.00 | closing gap, type disagreement |
   | square root above 1 | 1.68 | 2.70 | 17.1 | 0.00 | closing gap, type disagreement |
   | square root above 3 | 1.40 | 2.26 | 9.7 | 0.00 | closing gap, type disagreement |
   | power 0.25 above 3 | 1.60 | 2.58 | 20.4 | 0.00 | closing gap, type disagreement |
   | power 0.25 above 5 | 1.33 | 2.14 | 5.9 | 0.00 | closing gap, type disagreement |
   | log above 1 | 1.76 | 2.84 | 21.8 | 0.00 | closing gap, type disagreement |
   | log above 2 | 1.34 | 2.16 | 12.4 | 0.00 | closing gap, type disagreement |
   | log above 3 | 1.25 | 2.02 | 7.2 | 0.00 | closing gap, type disagreement |
   | log above 4 | 1.28 | 2.07 | 5.2 | 0.00 | closing gap, type disagreement |
   | log above 5 | 1.39 | 2.24 | 6.2 | 0.00 | closing gap, type disagreement |
   | linear above 1, as a share, by month | 2.74 | 4.41 | 14.8 | 0.00 | closing gap, type disagreement |
   | square root above 1, as a share, by month | 1.94 | 3.13 | 7.9 | 0.00 | closing gap, type disagreement |
   | log above 1, as a share, by month | 1.61 | 2.60 | 9.5 | 0.00 | closing gap, type disagreement |
   | log above 3, as a share, by month | 1.60 | 2.58 | 9.5 | 0.00 | closing gap, type disagreement |
   | log above 5, as a share, by month | 1.99 | 3.21 | 11.4 | 0.00 | closing gap, type disagreement |

4. The share without a valid fare when no inspector is about (RP-1 section 2.3). Fewer riders are recorded without a fare under a uniformed team, at each further stop the officers ride on a vehicle and as a sweep goes on, and the three travel together and with the corridor: of 226,409 checks, the 32,656 by plain-clothes pairs start no earlier than 60 minutes into a sweep, so no check sits at the condition the policy defines. The recorded share is riders without a valid fare over riders checked on all checks of the corridor and band (the smallest such cell holds 3,821 riders checked, so no cell is pooled); weighted across bands by the restored 2026 boardings, Garrow's is 6.53 per cent. The fit: riders without a valid fare as a Poisson count with riders checked as exposure and a log link, on a level for each corridor and time band (32), team dress, stop order after the team boards (a straight line), dress by stop order, and hours into the sweep (a straight line): 36 terms on the 226,409 check rows of 2024 to 2026. Read at the conditions observed, its fitted counts equal the recorded counts in every corridor and band, so it returns the recorded 6.53; read at plain clothes, the first stop and hour zero for each corridor and band and weighted across bands by the restored 2026 boardings, it gives Garrow **11.12 per cent**. The recorded shares sit 30.5 to 46.2 per cent below the fitted by corridor (the fitted 43.8 to 85.7 per cent above the recorded).
   Every rebuild of the fit meets one test: a rebuild that fits worse is refused when chi-square rejects its scaled deviance at 5 per cent, the scale being the fit's Pearson statistic over its residual degrees of freedom (0.972); one that fits no worse is kept. 17 of 30 rebuilds pass (stop order by step, dress by hours, hours squared or bending at 1, 2 and 4, each effect free by corridor or by band, the four effects leaned together by up to 2 per cent, the first five hours only): Garrow runs 10.52 to 11.23, and the freest moves Calder up 7.7 per cent at the most, to 181.5 against its line of 189.0. Every refusal (terms against the fit, scaled deviance against the fit):

   | Refused rebuild of the fit | Terms | Scaled deviance | p | Garrow share (%) |
   |---|---|---|---|---|
   | corridor and band as separate effects | -21 | +209.6 | 4.6e-33 | 11.04 |
   | separate effects, evening by corridor | -14 | +163.1 | 1.7e-27 | 11.05 |
   | no dress by stop order term | -1 | +100.2 | 1.4e-23 | 11.53 |
   | hours capped at 3 | +0 | +591.7 | 1.1e-130 | 11.49 |
   | hours capped at 5 | +0 | +31.3 | 2.2e-08 | 11.21 |
   | separate effects, stop order by step | -18 | +207.8 | 2.8e-34 | 11.04 |
   | condition effects leaned to 0.95 | -1 | +20.7 | 5.5e-06 | 10.84 |
   | condition effects leaned to 0.97 | -1 | +7.4 | 0.0064 | 10.95 |
   | condition effects leaned to 1.03 | -1 | +7.4 | 0.0065 | 11.29 |
   | condition effects leaned to 1.05 | -1 | +20.5 | 5.9e-06 | 11.41 |
   | logit link | +0 | +8.4 | 0.0038 | 11.01 |
   | logit link, stop order by step | +3 | +5.5 | 0.019 | 11.02 |
   | logit link, dress by hours | +1 | +8.3 | 0.004 | 10.98 |

   The shortcuts fail the check log's own check, the condition profile: the sum of the absolute difference between recorded and fitted riders without a valid fare over the 32 cells of team dress by stop order (0, 1, 2, 3 or more) by hours into the sweep (under 1, 1 to under 2, 2 to under 4, 4 or more), per 100 recorded. The joint fit leaves 0.68 and the recorded share 18.45. Each corridor's own cleanest checks (plain clothes, the first stop, under two hours) give Garrow 8.96 and leave 43.90; their network factor laid on every corridor leaves 40.33. First-stop checks only give 7.32 and leave 21.46; plain clothes only 7.33 and 23.31; one condition at a time leaves 12.94 (stop order), 16.70 (dress) and 16.22 (hours). The fit's network-wide factor, restored boardings times the fitted share over restored boardings times the recorded share summed over corridors and bands (1.698), laid flat on each corridor's recorded share reads Garrow at 11.09 but files Calder at 198.9 over its line of 189.0 and Holt at 211.8 under its 217.5, and leaves 69.76.
5. Lost revenue in 2027 and the lines (RP-1 sections 2.4 and 3). Each corridor's 2026 boardings by band on the service plan's factor (0.973 to 1.048), times the share by band, times Finance's 2026 average fare per paid boarding (CAD 1.68 to 2.04), summed over bands: Ashby 525.0; Brook 443.4; Calder 168.5; Dunmore 181.9; Elm 149.6; Fenner 117.8; Garrow 254.8; Holt 231.7. Each line is the corridor's cost, CAD 45.0 thousand for the team and 1.9 a stop for 36 to 45 stops, over 0.60: Ashby 198.5; Brook 195.3; Calder 189.0; Dunmore 204.8; Elm 198.5; Fenner 211.2; Garrow 204.8; Holt 217.5.
6. Crossed every passing rebuild of the curve (35) with every passing rebuild of the condition fit (17): 594 pairs beside the fits above. Every pair funds Ashby, Brook, Garrow and Holt; the nearest are Holt at 224.0 against 217.5 and Calder at 183.0 against 189.0. Moving each condition effect by two standard errors clustered by sweep, and the miss by two route-jackknife standard errors, alone and together, holds the set (Holt no lower than 227.1).

No other conclusion survives. The two decisive steps stand apart, and each moves the set on its own:

| Steps done | Holt boardings 2026 (thousand) | Garrow share (%) | Garrow lost 2027 | Holt lost 2027 | Corridors funded |
|---|---|---|---|---|---|
| Both | 1,982 | 11.12 | 254.8 | 231.7 | Ashby, Brook, Garrow and Holt |
| Share only (boardings as recorded) | 1,620 | 11.09 | 222.0 | 188.4 | Ashby, Brook and Garrow |
| Boardings only (share as recorded) | 1,982 | 6.53 | 149.7 | 124.7 | Ashby and Brook |
| Neither | 1,620 | 6.53 | 130.8 | 101.8 | Ashby and Brook |

Readings that take each step another way land on other sets: the larger side of each trip with the fit's network-wide factor funds Ashby, Brook and Garrow (Garrow 228.4, Calder 182.8) and drops Holt (187.0); the cleanest checks' factor with sensor types scaled to type D leaves Garrow at 198.2 and Holt at 139.8; first-stop checks with busy doors raised a tenth leave them at 153.9 and 125.4; trips balanced to the mean with the joint fit read at each corridor's average conditions leaves them at 126.1 and 94.5.
