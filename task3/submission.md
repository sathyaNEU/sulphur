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
   a. Ashby: 525.0 (band 495.3 to 543.4), clears its line.
   b. Brook: 443.4 (band 421.0 to 451.6), clears its line.
   c. Garrow: 254.8 (band 237.2 to 260.8), clears its line.
   d. Holt: 231.7 (band 218.0 to 240.9), clears its line.
   e. Dunmore: 181.9 (band 176.8 to 186.1), short of its line.
   f. Calder: 168.5 (band 160.8 to 185.6), short of its line.
   g. Elm: 149.6 (band 140.7 to 152.8), short of its line.
   h. Fenner: 117.8 (band 111.5 to 122.4), short of its line.

### inspection_program_2027.xlsx

First sheet: the call, then each corridor's boardings, share without a valid fare, lost revenue with its band, recoverable revenue, cost and line, with a chart of lost revenue against the line; then one sheet per stage by corridor and time band (boardings recorded and restored with the fitted miss by sensor type; the share recorded and with no inspector about with the fitted recording conditions; 2027 boardings, unpaid boardings and lost revenue) and a sheet of every other reading with the set it funds and the records' own checks.

## Critical Components

1. Holt carried **1,982 thousand boardings** in 2026 (band **1,869 to 2,035 thousand**).
2. **11.12 per cent** of Garrow's riders travel without a valid fare when no inspector is about (band **10.35 to 11.38 per cent**).

## Step-by-Step

1. Conformed the records. `apc_stop_counts_2026.csv` holds 117,574 stop rows; 683 are runs out of service (`in_service` N, zero passages, not revenue service under PCS-2 section 1.2) and 272 are a second upload of a month's summaries for one route and band (a second `load_id` on the same key), which leaves 113,462 stop rows in 5,651 trip groups by route, direction, time band, sensor type and month. Routes were mapped through `route_register.csv` (6 routes renumbered at the 3 May 2026 service change, both numbers posted in May), stops through `stop_register.csv`, sensor types read in either case and doors per type from `fleet_sensor_register.csv`. `inspection_checks_2024_2026.csv` holds 226,409 checks in 6,518 sweeps, 5,295 of them keyed from paper (stop order as B or B+n, whole minutes); 2,644,605 riders checked, 145,717 without a valid fare (5.51 per cent across the network as recorded).
2. The records read as they stand: Holt's counters record 1,620 thousand boardings in 2026 and Garrow's checks record 6.53 per cent of riders without a valid fare. Recorded boardings times the share recorded by corridor and band, carried to 2027, give Ashby 279.4, Brook 203.8, Garrow 130.8 and Holt 101.8 CAD thousand, so only Ashby and Brook clear their lines. That is the reading this analysis rejects.
3. Boardings carried in 2026. In every trip group the counters record fewer passages out than in, and more so where many riders use each door. Scaling each trip group to the mean of its two sides closes it but files Holt at 1,573 thousand, and taking the larger side files 1,746; neither passes the record's own test at stop grain (at each stop over a month, boardings and alightings in both directions match, and sensor types serving the same stops agree): the gap is 16.26 and 12.37 per 100 passages. Fitting the miss as a curve in passages per door for each side and sensor type, zero at single-file loads (PCS-2 annex A), with every trip group closed, brings the gap to 5.41 and restores 10.8 to 18.3 per cent of each corridor's boardings: Holt carried **1,982 thousand** (recorded 1,620).
4. The share without a valid fare when no inspector is about (RP-1 section 2.3). Fewer riders are recorded without a fare under a uniformed team, at each further stop the officers ride on a vehicle and as a sweep goes on, and the three travel together and with the corridor: of 226,409 checks, the 32,656 by plain-clothes pairs start no earlier than 60 minutes into a sweep, so no check sits at the condition the policy defines. A log-link fit of riders without a valid fare on a level per corridor and time band plus team dress, stops ridden, dress by stops ridden and hours since the sweep began, read at plain clothes, the boarding stop and the start of the sweep and weighted across bands by 2026 boardings, gives Garrow **11.12 per cent** (recorded 6.53); shares run 30.5 to 46.2 per cent above the recorded by corridor. The shortcuts miss: the cleanest checks in the log (plain clothes, boarding stop, under two hours) give 8.96, a regression left at each corridor's own conditions 6.40, first-stop checks only 7.32, and the fit's network-wide factor laid on every corridor 11.59, which also lifts Calder to 207.8 over its line of 189.0. Recorded against fitted no-fare counts across dress, stops ridden and hours differ by 0.68 per 100 for the joint fit, against 18.45 for the recorded share, 40.33 for the cleanest checks' factor and 77.34 for the network factor.
5. Lost revenue in 2027 and the lines (RP-1 sections 2.4 and 3). Each corridor's 2026 boardings by band on the service plan's factor (0.973 to 1.048), times the share by band, times Finance's 2026 average fare per paid boarding (CAD 1.68 to 2.04), summed over bands: Ashby 525.0; Brook 443.4; Calder 168.5; Dunmore 181.9; Elm 149.6; Fenner 117.8; Garrow 254.8; Holt 231.7. Each line is the corridor's cost, CAD 45.0 thousand for the team and 1.9 a stop for 36 to 45 stops, over 0.60: Ashby 198.5; Brook 195.3; Calder 189.0; Dunmore 204.8; Elm 198.5; Fenner 211.2; Garrow 204.8; Holt 217.5.
6. Rebuilt both estimates 28 ways (the miss with sensor types pooled, by month, on other weights, knots, half years and loads, or a light ridge; the condition fit with corridor and band apart, a logit link, stop order as categories, dress by hours, capped or curved hours, short sweeps only, or each condition free by corridor). Every rebuild funds Ashby, Brook, Garrow and Holt; the nearest are Holt at 221.8 against 217.5 and Calder at 181.5 against 189.0. Moving each condition effect by two standard errors clustered by sweep, and the miss by two route-jackknife standard errors, alone and together, holds the set (Holt no lower than 227.1).

No other conclusion survives. The two decisive steps stand apart, and each moves the set on its own:

| Steps done | Holt boardings 2026 (thousand) | Garrow share (%) | Garrow lost 2027 | Holt lost 2027 | Corridors funded |
|---|---|---|---|---|---|
| Both | 1,982 | 11.12 | 254.8 | 231.7 | Ashby, Brook, Garrow and Holt |
| Share only (boardings as recorded) | 1,620 | 11.09 | 222.0 | 188.4 | Ashby, Brook and Garrow |
| Boardings only (share as recorded) | 1,982 | 6.53 | 149.7 | 124.7 | Ashby and Brook |
| Neither | 1,620 | 6.53 | 130.8 | 101.8 | Ashby and Brook |

Readings that take each step another way land on other sets: the larger side of each trip with the network factor funds Calder (191.3) and drops Holt (195.7); the cleanest checks' factor with sensor types scaled to the newest leaves Garrow at 198.2 and Holt at 139.8; first-stop checks with busy doors raised a tenth leave them at 153.9 and 125.4; trips balanced to the mean with a regression at observed conditions leaves them at 126.1 and 94.5.
