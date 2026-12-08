# task3: Harrowmere Regional Transit Commission, where fare inspection pays for itself in 2027

## Tags

**Domain:** Other, Urban & Regional Science (Municipal service-demand & resource allocation).
**Analytical objective:** Opportunity Sizing & Decision Support.

## Final Recommendation

Fund next year's fare inspection program on Ashby, Brook, Calder and Garrow, and not on Dunmore, Elm, Fenner or Holt. This rejects funding Brook and Calder alone, which is what the counter record and the check log give when read as they stand: the door counters miss passages when a door is busy and the check log records fewer riders without a fare once a team is about, so Ashby and Garrow clear their lines only once both are put right.

## Supplementary Questions

### corridor_lost_fares_2027.csv

One row per corridor in alphabetical order: its routes, boardings carried in 2026 (thousand), the share of its riders who travel without a valid fare when they see no inspector about (per cent), the 2027 boardings factor, the fare revenue it will lose in 2027 (CAD thousand), its line under the funding rule (CAD thousand) and whether it is funded.

1. The boardings each corridor carried in 2026, in thousand:
   a. Ashby: 1,585 (band 1,538 to 1,633).
   b. Brook: 1,294 (band 1,255 to 1,333).
   c. Calder: 1,093 (band 1,060 to 1,126).
   d. Dunmore: 1,466 (band 1,422 to 1,510).
   e. Elm: 1,175 (band 1,140 to 1,217).
   f. Fenner: 1,798 (band 1,744 to 1,852).
   g. Garrow: 1,250 (band 1,212 to 1,287).
   h. Holt: 1,967 (band 1,908 to 2,026).
2. The share of each corridor's riders who travel without a valid fare when they see no inspector about, in per cent:
   a. Ashby: 8.05 (band 7.78 to 8.29).
   b. Brook: 21.03 (band 20.40 to 21.80).
   c. Calder: 21.83 (band 21.17 to 22.49).
   d. Dunmore: 5.96 (band 5.73 to 6.15).
   e. Elm: 7.11 (band 6.84 to 7.33).
   f. Fenner: 3.24 (band 3.10 to 3.39).
   g. Garrow: 11.16 (band 10.82 to 11.50).
   h. Holt: 5.15 (band 4.99 to 5.31).
3. The factor by which the 2027 service plan changes each corridor's boardings:
   a. Ashby: 1.047.
   b. Brook: 1.048.
   c. Calder: 0.973.
   d. Dunmore: 0.993.
   e. Elm: 1.025.
   f. Fenner: 1.033.
   g. Garrow: 0.981.
   h. Holt: 1.004.

### inspection_program_2027.xlsx

First sheet the call and the eight corridors with the three figures, lost revenue, cost, line and whether funded; then one sheet per step (boardings recorded and restored by corridor and time band; the share recorded and with no inspector about by corridor and time band; each route's 2026 weekday hours from the timetable, each change in hours with its months, and the corridor's change and factor), lost revenue against the line by corridor with a chart, every other reading against the records' own checks, and every rebuild with its test and verdict.

## Step-by-Step

### Independent step 1: Boardings each corridor carried in 2026

1. Conformed `apc_stop_counts_2026.csv`: of 91,914 stop rows, 683 are runs out of service and 234 a second upload of a month's summaries, leaving 90,997; the renumbered routes' rows under both numbers merged by stop through `route_register.csv` leave 88,384 in 4,360 trip groups (route, direction, band, sensor type, month), with doors per vehicle from `fleet_sensor_register.csv`.
2. Read as recorded, passages in give Ashby 1,340 thousand boardings, but passages out fall below passages in on 57.7 per cent of trip groups and by 6.8, 4.5, 3.2 and 2.1 per cent on sensor types A to D: the counters miss passages, and miss more at busy doors and on the way out. The closing gap as recorded is 6.28 per 100 passages.
3. Fitted the miss as a curve of the load on a door: passages in and out per door per trip at the stop (passages in plus out at the stop over the year, over the year's trips, over the doors of the sensor type, by route, direction, band and sensor type), piecewise-linear on knots 2, 4, 7, 11, 16, 24, one curve per sensor type and side, zero below the first knot, so corrected passages in equal corrected passages out in every year group, rows scaled by one over the root of recorded passages; each trip group then closed on the mean of its two corrected sides. Two statistics check it. The closing gap: over the trip groups, the corrected passages in less the corrected passages out, in absolute value, summed, per 100 corrected passages in plus out, before the two sides are set equal; it falls to 0.50. The type disagreement: for each older sensor type and band, over the route, direction and month groups in which it and type D both ran, its corrected boardings per trip summed over type D's, the largest of the twelve ratios' distances from 1, per 100; it is 3.0.
4. Ran 70 rebuilds of the fit (its weights and groups, the load's grain, the knots and the curve's family, the closing step and a leaning) and admitted 36 by one test (closing gap within 1.25 times the base fit's, type disagreement at most 5.0 per 100, no curve more than 1.0 per cent off zero at one passage per door, the counting standard's annex A); Ashby's boardings span 1,566 to 1,603 thousand across them. Each band is that span plus a quarter of its width each side, widened to 3 per cent of the figure where narrower. The load read as each side's own passages per door is refused: the older types' corrected boardings per trip sit 6.9 per 100 off type D's against 3.0 on passages in and out, and it would put 6 of 8 corridors under their bands (Ashby 1,517 thousand) with the same call.
5. Result: boardings carried in 2026, thousand: Ashby 1,585 (band 1,538 to 1,633); Brook 1,294 (band 1,255 to 1,333); Calder 1,093 (band 1,060 to 1,126); Dunmore 1,466 (band 1,422 to 1,510); Elm 1,175 (band 1,140 to 1,217); Fenner 1,798 (band 1,744 to 1,852); Garrow 1,250 (band 1,212 to 1,287); Holt 1,967 (band 1,908 to 2,026).

### Independent step 2: The share of riders without a valid fare when they see no inspector about

1. Conformed `inspection_checks_2024_2026.csv`: 234,007 check rows over three years, 2,855,430 riders checked and 192,692 without a valid fare; 4,493 rows in 140 sweeps were keyed from paper with whole minutes. As recorded, Garrow's share is 6.69 per cent, by corridor and band weighted by the passages in its counters recorded.
2. RP-1 section 2.3 reads the share when "no inspection is under way on the vehicle and none has been seen on the corridor that day", and section 2.2 starts a sweep "when the first officers board a vehicle on the corridor that day", so the condition is the sweep's first minute. No row is taken there: the earliest plain-clothes check sits 30 minutes into its sweep, and at the boarding stop one to two hours in plain clothes record 9.10 per cent without a fare against 7.40 for uniformed teams; later stops and later hours record less.
3. Fitted riders without a valid fare as a Poisson count on riders checked (log link) with a level per corridor and band and four network effects (team dress, stops ridden, dress by stops ridden, hours into the sweep as a straight line), and read it at plain clothes, the boarding stop, the sweep's first minute. The condition profile checks it: recorded less fitted riders without a valid fare, in absolute value, summed over the 32 cells of team dress by stops ridden (0, 1, 2, 3 or more) by hours into the sweep (under 1, 1 to under 2, 2 to under 4, 4 or more), per 100 recorded: 0.65 for the fit against 19.09 for the recorded share. Read at a uniformed team (8.67 per cent on Garrow), at hour one (9.75), or taken from the earliest plain-clothes checks themselves (9.19, officers already on the corridor), it is not the policy's condition. The hours curve is the same in either dress on the rows: dress by hours takes 0.0 off the scaled deviance (p 0.85), a quadratic for each dress 0.9 off on 3 terms (p 0.83), and the 8 forms of curve and dress the rows keep put Ashby at 7.97 to 8.10 with every corridor inside its band. Whole-hour categories read the first hour's average, while officers are on the corridor (Ashby 7.49, Garrow 10.43, 8 of 8 below their bands); with minute 0 its own category the family lands every corridor inside its band (Ashby 8.00, Garrow 11.14). The rows refuse both (scaled deviance up 367.5 and 266.9), reported beside the reading, not as the reason.
4. Ran 82 rebuilds of the fit (the condition terms, their splits by corridor, band and dress, the hours' form, the link and the rows fitted), sorted by the likelihood ratio on the check rows at 5 per cent (deviance scaled by 0.966): 6 admitted, 27 banded, 49 refused (sheet 6). A corridor's share is the share of its riders, and RP-1 section 2.4 sums each band's boardings times its rate, so the four bands are weighted by riders, the passages the counters recorded, never by the riders the officers checked (that would give Ashby 8.79 and Garrow 11.46, 4 of 8 out of band, the same call). Each band is the kept rebuilds' span plus a quarter of its width each side, widened to 3 per cent of the figure where narrower.
5. Result: the share without a valid fare when they see no inspector about, per cent: Ashby 8.05 (band 7.78 to 8.29); Brook 21.03 (band 20.40 to 21.80); Calder 21.83 (band 21.17 to 22.49); Dunmore 5.96 (band 5.73 to 6.15); Elm 7.11 (band 6.84 to 7.33); Fenner 3.24 (band 3.10 to 3.39); Garrow 11.16 (band 10.82 to 11.50); Holt 5.15 (band 4.99 to 5.31).

### Independent step 3: The 2027 boardings factor

1. Summed the scheduled running time, departs to arrives, of the 814 weekday trips in `weekday_timetable_2026.csv` by route and direction: each corridor route runs 28.8 to 50.1 weekday service hours (sheet 3); by corridor, Ashby 75.67; Brook 72.95; Calder 69.00; Dunmore 66.47; Elm 90.75; Fenner 90.70; Garrow 68.53; Holt 92.35.
2. Turned each of the 16 changes on the plan's Timetable changes sheet into weekday service hours, as its Planning basis sheet defines them: a trip added or withdrawn each way at its band's running time on its route in each direction, minutes on every trip times the route's weekday trips: route 7 +4.60; route 17 +5.15; route 29 -2.50; route 30 -1.80; route 32 +3.73; route 34 +2.00; route 40 +3.95; route 42 -3.17; route 64 -2.20; route 66 -1.07; route 109 -5.83; route 111 +5.40; route 113 +3.30; route 134 -2.13; route 145 -5.83; route 147 +4.25.
3. Counted each change for the twelfths of 2027 from the first of the month it takes effect (12, 9, 8, 7 or 4) and took a corridor's two routes together, its change over its 2026 hours: Ashby +8.62; Brook +8.90; Calder -9.61; Dunmore -4.68; Elm +3.21; Fenner +5.18; Garrow -7.66; Holt -2.00 per cent.
4. The factor is (1 + 1.2 per cent) x (1 + 0.40 x that change), stated to three decimals as the plan states its factors.
5. Result: the 2027 boardings factor: Ashby 1.047; Brook 1.048; Calder 0.973; Dunmore 0.993; Elm 1.025; Fenner 1.033; Garrow 0.981; Holt 1.004.

### Combine

1. Lost fare revenue in 2027 (RP-1 section 2.4): band by band, step 1's boardings times step 2's band share, times step 3's factor and the corridor's 2026 average fare per paid boarding from `cost_schedule_2027.xlsx`. The line is the program's cost (CAD 45.0 thousand plus 1.9 thousand per stop) over 0.60 (RP-1 section 3).
2. Lost revenue against the line, CAD thousand: Ashby 225.0 against 204.8; Brook 555.3 against 204.8; Calder 437.0 against 189.0; Dunmore 177.7 against 195.3; Elm 157.9 against 211.2; Fenner 111.6 against 198.5; Garrow 245.5 against 198.5; Holt 195.2 against 217.5.
3. Each step left out: step 1 (boardings as recorded) funds Brook, Calder and Garrow (wrong); step 2 (the share as recorded) Brook and Calder (wrong); step 3 (every change counted for the whole year) Ashby, Brook, Calder and Garrow (the call); steps 1 and 2 Brook and Calder (wrong); steps 1 and 3 Brook, Calder and Garrow (wrong); steps 2 and 3 Brook and Calder (wrong); all three Brook and Calder (wrong).
4. The battery crosses the 36 admitted counter fits with the 33 kept share fits (admitted and banded): 1,188 pairs, the base pair one of them, so 1,187 variants beside it, and every one funds Ashby, Brook, Calder and Garrow. Neither family draws anything at random, so every rebuild reruns to the same figures. The nearest corridor to its line is Dunmore, 9.0 per cent under it; across the battery the least room is Ashby at 216.7 against 204.8 (5.8 per cent over) and Dunmore at 180.5 against 195.3 (7.6 per cent under). Read as recorded, only Brook and Calder clear, so no other set survives the records' own checks.

## Alternative Answers / Paths

Valid routes:
1. Step 1 with the miss written as a share of true passages: Ashby 1,586 thousand, 8 of 8 inside step 1's bands, same call.
2. Step 1 with the miss as a share and the load taken in each month's own trips: Ashby 1,586 thousand, 8 of 8 inside step 1's bands, same call.
3. Step 1 with each trip group closed on its larger corrected side: Ashby 1,594 thousand, 8 of 8 inside step 1's bands, same call.
4. Step 2 with the four condition effects scaled together by 1.01, or fitted on the first five hours of each sweep: Garrow 11.22 or 11.14 per cent, 8 each of 8 inside step 2's bands, same call.
5. Step 2 with the hours curve free by dress, a quadratic in the hours for each dress or a line bending at 1, 2 and 4 hours with its bends free by dress, each read at the sweep's first minute: Ashby 8.10 or 8.07 per cent, 8 each of 8 inside step 2's bands, same call.
6. Step 2 with the time bands weighted by step 1's corrected boardings: Garrow 11.18 per cent, 8 of 8 inside, same call.

Step 2's hours taken as log(1 + h) gives Ashby 8.71 and Garrow 12.16 per cent, but on the same check rows its scaled deviance is up 461.1 on the straight line's and it misses the condition profile by 2.89 against 0.65, so the rows refuse it; hours as their square root (up 637.4) and hour categories (up 264.4 to 367.5) are refused the same way.

Step 3 is forced by the Planning basis sheet's definitions. Weighting each month of 2027 by its weekdays gives the same eight factors (Ashby 1.047, Garrow 0.981). Counting every change for the whole year (Ashby 1.059, Garrow 0.959, 8 of 8 off) or weekday trips in place of weekday service hours (Ashby 1.023, Garrow 1.003, 8 of 8 off) breaks those definitions (a change holds from the first of its month; service hours are running time); both still fund Ashby, Brook, Calder and Garrow.
Step 3's factors are exact at three decimals under the Planning basis. Growth added to the service change rather than compounded with it, or an added or withdrawn trip at its route's average running time in place of its band's, moves factors by 0.001 to 0.003; that lies outside it, though both still fund Ashby, Brook, Calder and Garrow.

Tempting wrong approaches:
1. The textbook route, each trip balanced to the mean of its passages in and out and a log-linear regression of the no-fare count read at each corridor's own conditions: Ashby 1,308 thousand and Garrow 6.55 per cent, funding Brook and Calder only. Ruled out by the records: the balance leaves a closing gap of 6.28 against 0.50 and the older types 21.5 off type D against 3.0, and a share left at observed conditions misses the condition profile by 19.09 against 0.65.
2. One network factor laid on every corridor's recorded share, with step 1 right: over every corridor and time band, the corrected boardings times the fit's share with no inspector about, summed, over the corrected boardings times the recorded share, summed (1.680). It puts Garrow at 11.23 per cent but 2 of 8 shares inside their bands, and funds Ashby, Brook, Calder, Garrow and Holt (Holt 219.5 against 217.5). The call moves with the factor's size: sized on the riders checked (1.732) it funds Ashby, Brook, Calder, Garrow and Holt (Holt 226.3 against 217.5); from 1.657 to 1.664 it funds Ashby, Brook, Calder and Garrow. Ruled out by the check rows: the conditions lower the record by 33.0 (Holt) to 44.9 (Ashby) per cent by corridor, so no single factor holds, and one factor misses the condition profile by 68.01 against 0.65.
