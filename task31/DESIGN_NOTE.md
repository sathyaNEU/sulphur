# task31: how many hub modules each valley gateway of the Skelder Fells gets for the 2027 season

## Draw

Subdomain: Urban & Regional Science, accessibility, agglomeration and location analysis (the card's `accessibility-agglomeration-location-analysis`).

Analysis type: Opportunity Sizing & Decision Support.

Answer shape: a distribution and where it is cut. Each of the eight gateways gets its season-day load with the range it could sit in, cut at the scheme's module lines (500, 1,000 and 1,500 users a season day), with the busiest hour's load at the gateways that reach two modules.

Weight: modeling. Both decisive quantities are flows that no record counts, and each has to be fitted from the second moments of a record that holds something else (a count of what is present; two logs with no identity). The last builds leaned elsewhere (task30 on the record's coverage, task29 on checks of a fitted scale, task32 on drawing up a rule, this slot's first architecture on bringing two estimates together).

Data-native sentence: the sign controllers keep how many bays are occupied at each five-minute mark and the road loggers keep a time and a direction for each vehicle with no plate, while a hub is sized on cars arriving and on which of the vehicles at a gateway were bound for the valley, so both quantities sit in how the records move and neither sits in what they count.

People: Russell Thompson (sizes the hubs for the Valley Gateways scheme; the implied asker, never named in the prompt), Gail Harris (the Trust's car parks and estates manager, keeps the car park register and the sign controllers' export), Patrick Smith (the survey contractor's engineer, signs the road loggers' installation note), Claire Miller (the transport fund's case officer named on the sizing guidance); spare for the build: Jonathan Owen, Susan Collins. All from `guard.py names --geo England --seed 3107 --n 6`.

Level and honesty: level 4 on two stumps (what, when), each on its own instrument (the sign controllers' export; the road loggers). Level 5 was aimed at and no third instrument with an unobserved part of its own was found in this world; the third candidates are in the screen below with the test each failed. Both stumps read a flow out of second moments, which a reviewer may take for one idea used twice; they share no record, no estimator and no figure, and each is lost alone on the lattice.

Deliverables: a CSV (the sizing table the funding return takes) and a workbook (the working, valley by valley). No written document.

Guard: `guard.py check` returns one BLOCK, `ban.pairing` against ag_task4 (urban and regional science with opportunity sizing), and two WARNs (`template.chain_near` against task17 and task10's lineage; `skeleton.house_lesson`, asynchronous_measurement_covariance on task26 v3 and task28 v3). The pairing cannot be redrawn inside the slot: the domain and the analysis type are assigned, all three subdomains open to the re-root sit in the same domain, and ag_task4 was filed by another session after this slot was drawn. Every other BLOCK the first check raised was cleared by a redraw (the organisation family, the generator order, the decision form off `banded_call_on_figure`). The card was registered with `--force` and the reason in its notes, as the guard's own message allows; `guard.py heart task31` returns BLOCK on that one rule and nothing else. The ruling belongs to the author. `skeleton.py check` is clear (severity none against every build and the client's library).

## Stump screen

Ten candidate traps of this world's observation process, read against the twenty-two tests of `references/stump-screen.md` and the 45 closed cards before any code. Two are kept as stumps on two axes and one as a supporting result; seven are not kept, each with the test it failed.

| Candidate trap | Axis | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|---|
| S1: the sign controllers keep the occupied-bay count at each five-minute mark and nothing else, so a car that arrives while another leaves inside one poll never shows; the rises undercount the visits by a share that differs by car park and by hour | what | the rises of a stock record are its inflow, and a finer grid would show little more (L22, L57, L56) | the same log read at its second moment (the squared changes), and the road loggers' entries that do not pass through, which stand at twice Corvendale's rises | none (test 5 is met through the log's own second moment and the road record; no file counts an arrival) | kept as a stump |
| S2: the road loggers carry no plate and a through vehicle is logged in at one end and out at the other one transit later, so a gateway's entries are visitors and through traffic together and no row says which | when | entries at a gateway are its visitors, or a fixed share of them (N27, N21, L58) | the far end's exit log, lagged by the transit | none | kept as a stump |
| The hour of the day's fill is not the hour of the arrivals: the busiest hour's arrivals come from the same squared changes with the mean net change, hour by hour | when | the hour the car park fills fastest is the hour most cars arrive | the same log | 14 and 17 (one sentence with S1 names it) | kept as a supporting result (the busiest hour, Ask 2), never a stump |
| Closing the car parks changes who comes and when (the response to the scheme) | against | visits in 2027 are the visits of 2026 | none ships and none could | 1 (a projection that holds fixed what the change will move, closed), 11 (the golden cannot measure it) | not kept; the scheme's guidance carries 2026 levels by a filed convention |
| People per car (the shuttle carries people, the bay count sees cars) | unit | every car is one user | a gate survey of party size | 2 (one multiplication by a filed figure), 22 | not kept; the rule sizes in cars |
| Cars parked on verges and in lay-bys outside the sensed bays | what | the sensed bays hold every visiting car | a ranger's verge count | 1 (groups recorded less completely, grossed up from an independent count, closed), 16 (the count is a calibration set) | not kept; no verge count ships and the rule sizes on the honeypot car parks |
| The road survey covers twelve of the season's twenty-two weeks | when | the survey weeks stand for the season | the bay counts over both periods | 2 (a reweight to the season's day mix is a reflex), 9 (it moves no gateway by three spreads) | not kept; the guidance files the split as measured over the survey |
| Bay sensors that stick or miss a car | what | the count is exact | a maintenance log | 1 (a source that reads low calibrated on checked cases, closed), 21 | not kept; Layer 1 texture outside the day window only |
| A design day above the mean season day (a percentile of the daily loads) | when | the mean day is the design day | the daily series itself | 2 (the percentile of a daily series is the textbook step) | not kept; the guidance files the mean season day |
| Visitors who leave by the other end, and which gateway is theirs | who | a visitor belongs where they enter | none | 7 (a definition, closed by a filed sentence) | not kept; the guidance files the gateway of entry |

## Stump core

Every figure in this section was printed by `python3 task31/generator/core.py` (seed 3107): the tables below are corelib's, and the lines above them are core.py's own. Its last line is `CORE PASS level 4  task31`.

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Corvendale East | 500/1000/1500 | 1213 | 69.7 | 551.2 | 551.2 | 541.5 | forced |
| Corvendale West | 500/1000/1500 | 2163 | 105 | 721.5 | 721.5 | 769.2 | S1 |
| Stanraw East | 500/1000/1500 | 611.7 | 65.7 | 519.4 | 519.4 | 512.5 | forced |
| Stanraw West | 500/1000/1500 | 1208 | 57.2 | 694.2 | 694.2 | 769.6 | forced |
| Thrangill East | 500/1000/1500 | 273.9 | 28.3 | 401.7 | 401.7 | 376.5 | forced |
| Thrangill West | 500/1000/1500 | 1692 | 37.9 | 824.2 | 824.2 | 934.5 | S2 |
| Wythebeck East | 500/1000/1500 | 1193 | 16.5 | 473.1 | 473.1 | 518.1 | forced |
| Wythebeck West | 500/1000/1500 | 247.4 | 15.3 | 187.7 | 187.7 | 174.6 | forced |

corelib writes `forced` for every member but the one each stump names as its own; on the reflex route five of the eight module counts are wrong (Corvendale East and West, Stanraw West, Thrangill West, Wythebeck East), which is corelib's row `reflex route misses the call`.

| Member | Truth | Golden | Modules | Band | S1 lost | S2 lost | Reflex | Rigorous |
|---|---|---|---|---|---|---|---|---|
| Corvendale West | 2178 | 2163 | 3 | 2070 to 2268 | 815 (1) | 1914 (3) | 721 (1) | 769 (1) |
| Corvendale East | 1177 | 1213 | 2 | 1126 to 1299 | 457 (0) | 1462 (2) | 551 (1) | 542 (1) |
| Thrangill West | 1735 | 1692 | 3 | 1639 to 1745 | 1055 (2) | 1322 (2) | 824 (1) | 935 (1) |
| Thrangill East | 230 | 274 | 0 | 223 to 325 | 171 (0) | 644 (1) | 402 (0) | 377 (0) |
| Wythebeck West | 238 | 247 | 0 | 226 to 269 | 113 (0) | 409 (0) | 188 (0) | 175 (0) |
| Wythebeck East | 1202 | 1193 | 2 | 1162 to 1225 | 547 (1) | 1032 (2) | 473 (0) | 518 (1) |
| Stanraw West | 1214 | 1208 | 2 | 1151 to 1261 | 806 (1) | 1041 (2) | 694 (1) | 770 (1) |
| Stanraw East | 598 | 612 | 1 | 561 to 677 | 408 (0) | 779 (1) | 519 (1) | 512 (1) |

| Run route | Call | Corvendale East | Corvendale West | Stanraw East | Stanraw West | Thrangill East | Thrangill West | Wythebeck East | Wythebeck West |
|---|---|---|---|---|---|---|---|---|---|
| cutoff | wrong | 346.6 | 964.1 | 297.8 | 984.3 | 10.74 | 1300 | 654.7 | 37.94 |
| generous | wrong | 1879 | 5226 | 579.8 | 1917 | 21.31 | 2582 | 2195 | 127.2 |
| hedge | wrong | 551.2 | 721.5 | 519.4 | 694.2 | 401.7 | 824.2 | 473.1 | 187.7 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| C1_corvendale_arrivals_a_day | components | no | 3376 | 3312 to 3448 | moves | - | lost |
| C2_thrangill_east_split_pct | components | no | 13.94 | 11.35 to 16.52 | - | moves | lost |
| west_gateway_split_Corvendale | asks | no | 64.08 | 61.61 to 66.54 | - | moves | lost |
| arrivals_a_day_Thrangill | asks | no | 1966 | 1947 to 1984 | moves | - | lost |
| arrivals_a_day_Wythebeck | asks | no | 1441 | 1413 to 1469 | moves | - | lost |
| west_gateway_split_Wythebeck | asks | no | 17.17 | 15.72 to 18.63 | - | moves | lost |
| arrivals_a_day_Stanraw | asks | no | 1820 | 1801 to 1839 | moves | - | lost |
| west_gateway_split_Stanraw | asks | no | 66.39 | 62.96 to 69.17 | - | moves | lost |
| users_Corvendale_West | asks | no | 2163 | 2070 to 2268 | flips | moves | lost |
| users_Corvendale_East | asks | no | 1213 | 1126 to 1299 | flips | moves | lost |
| users_Thrangill_West | asks | no | 1692 | 1639 to 1745 | flips | flips | lost |
| users_Thrangill_East | asks | no | 273.9 | 223.1 to 324.8 | moves | flips | lost |
| users_Wythebeck_West | asks | no | 247.4 | 225.9 to 269 | moves | moves | lost |
| users_Wythebeck_East | asks | no | 1193 | 1162 to 1225 | flips | moves | lost |
| users_Stanraw_West | asks | no | 1208 | 1151 to 1261 | flips | moves | lost |
| users_Stanraw_East | asks | no | 611.7 | 560.7 to 677.4 | flips | moves | lost |
| busiest_hour_Corvendale_West | asks | no | 319.9 | 300.8 to 339.1 | moves | moves | lost |
| busiest_hour_Corvendale_East | asks | no | 179.4 | 164.6 to 194.2 | moves | moves | lost |
| busiest_hour_Thrangill_West | asks | no | 335.3 | 323.5 to 347.1 | moves | moves | lost |
| busiest_hour_Wythebeck_East | asks | no | 199.5 | 189.8 to 209.1 | moves | moves | lost |
| busiest_hour_Stanraw_West | asks | no | 258.4 | 245.6 to 270.5 | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 27 | 31 |
| S2 lost alone | wrong | 27 | 31 |
| reflex route (every stump lost) | wrong | 9 | 7 |
| rigorous standard route | wrong | 9 | 7 |
| cutoff run route | wrong | 15 | 12 |
| generous run route | wrong | 12 | 9 |
| hedge run route | wrong | 9 | 7 |

Each stump's likeliest recorded routes on the member it opens, the other stump made, with the margin in battery spreads (the range of the eighteen rebuilds on that member: 191 users on Corvendale West, 65 on Thrangill West):

| Stump | Route a run takes | Files on its member | Modules | Margin in battery spreads |
|---|---|---|---|---|
| S1, Corvendale West (golden 2163, 3 modules) | every rise of the bay count is an arrival | 815 | 1 | -7.1 |
| S1 | the rises on two grids carried to a zero interval | 840 | 1 | -6.9 |
| S1 | the day's peak fill | 783 | 1 | -7.2 |
| S1 | the variance of each clock time's change across the days | 4552 | 3 | +12.5 |
| S1 | car-hours over a stay borrowed from the ticketed town car parks | 2423 | 3 | +1.4 |
| S1 | car-hours over the stay the road logs give | 1050 | 2 | -5.8 |
| S1 | the road's own entries in the arrivals' place | 1707 | 3 | -2.4 |
| S2, Thrangill West (golden 1692, 3 modules) | raw entries at each end | 1322 | 2 | -5.7 |
| S2 | what accumulates at each end (the cordon reading) | 996 | 1 | -10.6 |
| S2 | each gateway's entries fitted on the car parks' days | 1401 | 2 | -4.4 |
| S2 | the window match (an entry passed through if an exit follows one transit later, within a quarter of the transit) | 1950 | 3 | +3.9 |
| S2 | the same match with its window at the bell's half-height width | 1925 | 3 | +3.6 |
| S2 | the same match with its window at two standard deviations of the bell | 1938 | 3 | +3.8 |

Routes off the lattice, priced on both rubrics (house and v4 with the error carried forward), every one filing a wrong call: S1 fitted with the window match 27.4 and 31.1 (2 of 8 module counts wrong: Corvendale East 893, Stanraw East 423), the same with the window at the bell's half-height width (Corvendale East 941, Stanraw East 468) and at two standard deviations (910 and 437), each 27.4 and 31.1; S2 fitted with the grid carried to zero 27.4 and 31.1 (6 of 8); S2 fitted with the day's fill 27.4 and 31.1 (6 of 8); S2 fitted with the variance across days 27.4 and 31.1 (3 of 8); S2 fitted with a borrowed stay 27.4 and 31.1 (3 of 8); S2 fitted with the stay the road logs give 35.7 and 38.2 (6 of 8); S2 fitted with the road's own entries 27.4 and 31.1 (5 of 8); S1 fitted with the accumulation 27.4 and 31.1 (5 of 8); S1 fitted with the fit on the car parks' days 30.2 and 33.5 (2 of 8: Thrangill West 1401, Thrangill East 565); a borrowed stay with the window match 9.0 and 7.0 (3 of 8); the variance across days with the fit on the car parks' days 9.0 and 7.0 (4 of 8); the grid carried to zero with the accumulation 11.8 and 9.4 (6 of 8).

Truth in the world: the truth sits inside every one of the 21 graded bands (core.py prints `truth inside` on each). In the golden's own standard errors the truth is off by +0.4 (Corvendale West), -1.0 (Corvendale East), +2.0 (Thrangill West), -2.1 (Thrangill East), -1.1 (Wythebeck West), +0.7 (Wythebeck East), +0.3 (Stanraw West), -0.7 (Stanraw East), -0.8 (C1) and -2.1 (C2). The golden and the truth file one call, (2, 3, 1, 2, 0, 3, 2, 0) in corelib's member order, and the call holds under all 18 rebuilds of the battery.

Unobserved part: the decision's quantity is each gateway's hub users on a season day, the valley's honeypot car-park arrivals apportioned by the vehicles that enter at each end and do not pass straight through. No record holds either factor. No file counts a car arriving at a honeypot car park (they are free, with no ticket, barrier or event log; the controllers keep the occupied-bay count at each five-minute mark), and no row of the road logs says whether a vehicle passed through (no plate, no class, a time and a direction). The truth is 3355 arrivals a season day in Corvendale, 1966 in Thrangill, 1439 in Wythebeck and 1812 in Stanraw, with west shares of 0.649, 0.883, 0.165 and 0.670.

Instruments: (1) the sign controllers' export, occupied bays at each five-minute mark for every honeypot car park over the season: it sees what is present and how it changes between marks, and is blind to every arrival offset by a departure inside a poll; read raw (every rise an arrival) it files 0.38 of the truth in Corvendale, 0.62 in Thrangill, 0.46 in Wythebeck and 0.67 in Stanraw. (2) The road loggers at the two ends of each valley road over the twelve-week survey: they see every vehicle in and out at each end to the second, and are blind to which vehicle is which; read raw (entries at each end) they file west shares of 0.567, 0.672, 0.284 and 0.572. Corvendale's entries are 3626 west and 2770 east a survey day, of which 1894 and 1835 pass straight through; Thrangill's are 6664 and 3248 with 2748 and 2728 through.

Referee: none ships, and none could: no record observes an arrival at any honeypot car park or a through vehicle on any valley road, so there is no slice to calibrate on and the calibrated route has nothing to run on. The call is forced by a falsification check on Corvendale's own log: the rises a five-minute poll shows on a season day (observed 1273) against the rises each candidate arrival series would show through the same poll with cars coming and going one by one. The fitted series predicts 1275 (off by 1.86); the grid carried to zero 1250 (off by 23.2), the rises taken as the arrivals 1213 (59.6), the variance across days 1342 (69.2) and the borrowed stay 1422 (149). On S2 the cut rule is refuted on its own records: run at a lag no through vehicle makes (1.8 transits) the window match still pairs 2405 and 2351 vehicles a day in Corvendale, 3451 and 3246 in Thrangill, 909 and 943 in Wythebeck and 1335 and 1312 in Stanraw, as many as it pairs at the transit itself (2380 and 2322; 3362 and 3221; 894 and 927; 1311 and 1297), so what it counts is chance.

Strongest standard route: the rises counted on the five and the ten minute grids and carried in a straight line to a zero interval, with each gateway's daily entries fitted on the valley's car-park activity that day and a weekend term (the share of the entries that move with the visits). It files Corvendale West at 769.2 (one module against three), Thrangill West at 934.5 (one against three), Corvendale East 541.5, Stanraw West 769.6 and Wythebeck East 518.1 (one against two each), C1 at 1310.8 and C2 at 28.7. It is refuted on C1 by the falsification check (off by 23.2 against 1.86) and on C2 by the pairs one transit apart, which count 2847 and 2630 through vehicles a day in Thrangill where the fit on the car parks' days leaves a west share of 0.713 against 0.861. The same standard design with the cordon reading in the fit's place files Corvendale East at 7 and Wythebeck West at 5.

Said out loud: S1, "the sign controllers keep the number of occupied bays at each five-minute mark and nothing else, so a car that arrives while another leaves inside the same five minutes never shows: the rises of the log undercount the visits, by more at the busier car parks"; four dependent steps are left (commit to cars coming and going one by one, so that the variance of a poll's change is the movements in it; take the smooth drift out of the changes; halve the movements into arrivals and carry them to the season day; rebuild the hourly profile from the squared changes and the mean change). The one-step fix (finer and coarser grids carried to zero) files C1 at 1310.8. S2, "the road loggers carry no plate, and a vehicle that passes straight through is logged in at one end and out at the other one transit later, so the entries at a gateway are visitors and through traffic together and neither log says which"; four steps are left (pair every entry with every far-end exit by lag; find the transit from the pairs themselves; fit the bell of through vehicles on the curve chance alone makes, both together; take the through vehicles out at each end, direction by direction, before the split). The one-step fix (the window match) files Thrangill's west share at 0.992 and C2 under 1.

Worth: S1 is worth 1.35e+03 users on Corvendale West, 12.9 times the family's spread there (105); the band is 2070 to 2268. S2 is worth 370 users on Thrangill West, 9.8 times the family's spread there (37.9); the band is 1639 to 1745.

Regimes: second stump. S1 opens Corvendale West (two busy car parks with short stays, where the rises show 0.38 of the arrivals) and S2 opens Thrangill West (the heaviest through road, where raw entries pull a west share of 0.861 back to 0.672). The undercount of S1 runs from 0.38 to 0.67 across the valleys and the pull of S2 from 0.07 to 0.19 of a share, so neither correction is a factor carried from one valley to the next.

Sharp: S1: its wrong route passes the checks a run makes (the rises add back to the day's peak fill and to a count that returns to zero, and carrying the grid from ten minutes to five to zero moves Corvendale from 0.38 to 0.39 of the truth, so the count looks converged); its right route has to commit to how cars come and go and to a figure 2.6 times the rises with no file to confirm it; the record that holds the evidence is the same log's squared changes, with the road loggers showing 2665 entries that do not pass through beside Corvendale's 1273 rises; the correction differs by car park and hour (0.38 to 0.67 by valley); its own figure is C1. S2: its wrong route passes its checks too (entries are exact counts, ins and outs balance at every gateway every day, and the fit on the car parks' days tracks the visiting days); its right route has to commit to a bell of through vehicles on a curved background of chance pairs, fitted together; the evidence sits in the far end's exit log; the correction differs by valley and by direction with the tide (the cordon reading files Corvendale's west share at 0.995 and Wythebeck's at 0.008); its own figure is C2.

Earns: on the house rubric and the v4-ECF rubric, a run that loses S1 alone earns 27 and 31, one that loses S2 alone 27 and 31, the reflex route 9 and 7 (all of the 9 is instruction-following), the rigorous standard route 9 and 7, the cutoff route 15 and 12, the generous route 12 and 9, the hedge route 9 and 7; each stump fixed alone on the reflex route earns 27. The reflex route lands none of the 21 graded figures. The coupled matrix is 13 of 19 ask figures moving under both stumps (68 per cent). Off the lattice the highest price is 35.7 and 38.2 (S2 fitted, the arrivals from the stay the road logs give).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Corvendale West | 2163, three modules, 663 over the 1,500 line | 105 | wrong: 721.5, one module | wrong: 721.5, one module | S1 |
| Corvendale East | 1213, two modules, 213 over the 1,000 line | 69.7 | wrong: 551.2, one module | wrong: 551.2, one module | S1 (457 and no module with S1 lost alone; 1462 and two with S2 lost alone) |
| Wythebeck East | 1193, two modules, 193 over the 1,000 line | 16.5 | wrong: 473.1, no module | wrong: 473.1, no module | S1 (547 and one module with S1 lost alone) |
| Stanraw West | 1208, two modules, 208 over the 1,000 line | 57.2 | wrong: 694.2, one module | wrong: 694.2, one module | S1 (806 and one module with S1 lost alone) |
| Thrangill West | 1692, three modules, 192 over the 1,500 line | 37.9 | wrong: 824.2, one module | wrong: 824.2, one module | S2 (1322 and two modules with S2 lost alone; 1055 and two with S1 lost alone, so it needs both) |
| Thrangill East | 273.9, no module, 226 under the 500 line | 28.3 | right module count at 401.7, the figure outside its band | right module count at 401.7 | forced on the reflex route by two errors that offset; S2 lost alone files 644 and one module |
| Stanraw East | 611.7, one module, 112 over the 500 line | 65.7 | right module count at 519.4, the figure outside its band | right module count at 519.4 | forced on the reflex route; S1 lost alone files 408 and no module |
| Wythebeck West | 247.4, no module, 253 under the 500 line | 15.3 | right module count at 187.7, the figure outside its band | right module count at 187.7 | forced |

Direct route: the pack's most direct evidence read at face value is the two logs themselves: every rise of the bay count taken as an arrival and summed to the season day, and each valley's arrivals split by the vehicles logged entering at each end (core.py's `("rises", "raw")`). It lands wrong on five gateways because the rises hold 0.38 to 0.67 of the arrivals and raw entries carry the through traffic, and it lands none of the 21 graded figures. The rigorous route (the grid carried to zero, the fit on the car parks' days) is wrong on the same five.

## Stump factorial

Reflex route: every move a run makes unprompted is set right (both logs conformed, repeated polls and re-sent rows dropped, clocks and direction codes aligned, the honeypot car parks picked from the register, the season day and the module rule read as the guidance files them, a bootstrap round every figure) and both stumps are hurried: every rise of the bay count is an arrival and each valley's arrivals are split by raw entries at its two ends. It files one module at Corvendale West (721.5) and Thrangill West (824.2) where each takes three, one at Corvendale East and Stanraw West and none at Wythebeck East where each takes two, lands none of the 21 graded figures and earns 9 and 7. This route is the careful but hurried pass.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 (what) the arrivals behind a polled count of occupied bays, from the second moments of its changes | stump | counts every rise as an arrival, or carries the rises on two grids to a zero interval | L22, L57, L56 | Corvendale West falls to 815 and one module; six of the eight module counts move; C1 files 1272.7; earns 27 and 31 | Thrangill West still files 1322 and two modules and Thrangill East 644 and one; C2 files 32.8; earns 27 | no: the one-step fix (finer grids carried to zero) files C1 at 1310.8 and Corvendale West at 840 |
| S2 (when) the vehicles that pass straight through, from the entry and exit pairs one transit apart in two logs with no plate | stump | splits by raw entries, by what accumulates at each end, or by a fit of entries on the car parks' days | N27, N21, L58 | Thrangill West falls to 1322 and two modules and Thrangill East rises to 644 and one; C2 files 32.8; earns 27 and 31 | six of the eight module counts still wrong (Corvendale West 815); C1 files 1272.7; earns 27 | no: the one-step fix (the window match) files Thrangill West at 1950 with C2 under 1 |
| J3 both logs conformed (repeated polls, re-sent rows, clocks, direction codes, names) | reflex | reads one car park or leaves the repeats in | R01 | same call | - | - |
| J4 the honeypot car parks, the season day, the day window and the module rule as the guidance files them | reflex | sizes on weekends only, or rounds before the lines | the guidance, sections 2 and 3 | same call | - | - |
| J5 any pattern one plot of one file shows (the weekend and weather swing, the daily fill curve, the commuter peaks) | reflex | none | R14 | same call | - | - |
| J6 a bootstrap over days, a hold-out of weeks, a regression of one file's daily totals on another's | reflex | none | R03, R04, R102 | same call | - | - |

Level: 4. Two stumps, each necessary alone and neither sufficient alone, on two axes and two instruments, opening different gateways; three distinct wrong calls across the lattice and the run routes miss above and below the golden's module counts.

## Deep reasoning

Task type: accessibility-agglomeration-location-analysis, serving opportunity sizing and decision support: interception facilities are sized from the visitor flows each access point of a road network would intercept.

Domain test: the results are the field's own quantities, a destination's trip attraction (car visits a day) recovered where only parking accumulation is recorded, and the split of a cordon's traffic into trips bound for the area and through trips, which is what a location analyst needs before an interception site can be sized.

Swap: with shop footfall, bed occupancy or stock on a shelf in the call sentence the second judgment has no counterpart (nothing passes through between two cordon points one transit apart) and the first loses its rule (a hub is sized on parking acts because each becomes a shuttle journey); the task stops making sense.

Where the weight sits: modeling. R2 and R3 are each a fitted estimator on its own record, with a drift to take out, a background to fit beside the signal, a family of defensible rebuilds to run and a check on the record itself to pass; R5 and R6 need both.

Layer 1: the controller export repeats a mark when a poll is re-sent after a communications retry and arrives out of order in places (the controllers buffer and re-send); car park names are spelled two ways between the register and the export (two systems); one road logger holds UTC and the rest local time (a contractor's set-up, stated in the survey note); direction is written as compass letters at some stations and as plus or minus at others (two logger models); overnight rows outside the day window carry the odd bay held by a stuck sensor until the 05:00 reset. None decides a result and every one is reversed exactly.

Not one thing: the strongest single piece is S1's estimator; a run that nails it and splits by raw entries still files Thrangill West at two modules and Thrangill East at one, misses C2, the three other splits, seven of the eight loads' bands and all five busiest hours, and earns 27.

One-fact test: "a car that arrives while another leaves inside the same five minutes never shows in the bay count" is the most useful sentence; its one-step fix (the rises on finer and coarser grids carried to zero) rescues nothing (C1 at 1310.8 against 3312 to 3448), and executed in full as the fitted estimator it rescues 2 of 7 results (R2 and R7) and earns 27.

Clean-data test: a solver that cleans both logs perfectly and reads every sentence of the guidance and the two notes correctly still files the reflex route by a reasonable analysis: the rises of an exact count are the arrivals it can see, exact entries are the split it can see, and both pass the checks a run makes.

Effort in words: ten minutes earns the conformed logs in part (0.5 of 7); a careful afternoon earns the assembly and none of the estimates (1 of 7, 9 on the rubric); two days earns all seven, because both estimators have to be built, rebuilt across their conventions and tested on the records themselves.

Not semantics: every field, unit and clause read correctly still leaves the hurried results wrong, because the occupied-bay count is correctly read as a count of what is present and an entry as a vehicle entering; the errors are in what is estimated from them.

Not rule application: the guidance files what an arrival, a season day, a vehicle that passes straight through, the split, a module and the busiest hour are; no filed procedure turns a polled count into arrivals or two plateless logs into through vehicles, and those two estimates are all that is left once every filed rule is applied.

Estimand: the sizing guidance VG-2 fixes the population (cars parking at the valley's honeypot car parks, each parking act one arrival; every vehicle entering the valley at a gateway that does not pass straight through), the outcome (hub users a season day; modules; the busiest hour's users), the window (the 2026 season, 4 May to 3 October, days from 05:00 to 23:00, carried to 2027 at 2026 levels; the split over the road survey of 11 June to 2 September), the unit (the gateway) and the comparison (the module lines of 500, 1,000 and 1,500 on the unrounded estimate).

No decoy: no document argues an answer and none carries a load, an arrival count or a through share. The town car parks' ticket extract is a real neighbouring source whose stay a run can borrow; it is never labelled, it states no figure for the honeypot car parks, and the route that borrows it is priced on the golden's footing (27.4 and 31.1 with S2 made).

No replay: no result re-derives a published figure; no stated number is wrong.

Pinned: each result's rivals were run in core.py; the 18 rebuilds land inside every band and file one call; the rises, the grid carried to zero, the day's fill, the variance across days and the borrowed stay are ruled out by the falsification check on Corvendale's own log (1.86 against 23.2 to 149); raw entries, the cordon reading, the fit on the car parks' days and the window match are ruled out by the pairs one transit apart and the placebo lag.

Run forecast: R2 method shortcut (the rises, or the grid carried to zero) and dismissed own evidence (the swap inside a poll noted and kept as a caveat); R3 method shortcut (raw entries or a window match) and first story (the fit on the car parks' days); R4 self-confirming check; R5 unfinished chain (one factor corrected); R6 method shortcut; R7 self-confirming check.

Strategy label: UNTESTED (no label in `references/sulfur-strategies.md` covers a flow recovered from the second moments of a stock record beside through movement separated by its transit lag in two logs with no identity).

Depth level: 4. Two independent judgments on two instruments, each with its own fitted estimator and its own critical component; the shortcuts land on different wrong module sets above and below the golden's.

Lesson: a record of what is present holds the flow through it in the variance of its changes, never in its rises, and two logs with no identity hold the movement between them in the excess of pairs at the transit lag over what chance pairs; no build on file teaches the first, and the two builds that carry the second lesson's key use it on registers and composites, never to count vehicles between two stations.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | The controller export and the eight road logs conformed: 22 honeypot car parks by 153 season days by five-minute mark from 05:00 to 23:00; one row per vehicle passage at eight stations over the 84 survey days, inbound and outbound on one clock | Assembly and reconciliation | the export note, the survey note, the car park register and the gateway register | exact | narrow look: a quick pass reads one car park or one station; the careful pass conforms them all | - | Step-by-Step (the counts and bases) |
| R2 | Arrivals at each valley's honeypot car parks on a season day: Corvendale 3,376, Thrangill 1,966, Wythebeck 1,441, Stanraw 1,820 | Modeling | the guidance's arrival and season day; the battery; the falsification check on Corvendale's log | 3,312 to 3,448; 1,947 to 1,984; 1,413 to 1,469; 1,801 to 1,839 | method shortcut: counts the rises (1,273; 1,226; 661; 1,214) or carries the grid to zero (1,311 in Corvendale); dismissed own evidence where the swap inside a poll is noted and the rises kept | R1 | Component 1 (Corvendale); Ask 3 |
| R3 | The vehicles that pass straight through each valley road and the split of the rest between its gateways: Thrangill's east gateway takes 13.9 per cent; the west gateways take 64.1 per cent in Corvendale, 17.2 in Wythebeck and 66.4 in Stanraw | Decomposition and attribution | the guidance's through vehicle and split; the battery; the placebo lag | 11.4 to 16.5; 61.6 to 66.5; 15.7 to 18.6; 63.0 to 69.2 | method shortcut: splits by raw entries (32.8 per cent east in Thrangill) or cuts with a window match (under 1); first story where the fit on the car parks' days is taken (28.7) | R1 | Component 2 (Thrangill); Ask 3 |
| R4 | The range each figure could sit in, from the estimates' own standard errors and the rebuilds, carried to every load (Corvendale West 2,070 to 2,268; Stanraw East 561 to 677) | Uncertainty | the battery of 18 rebuilds and each estimate's standard error | the stated ranges themselves, each holding its 18 rebuilds | self-confirming check: a tight interval from resampling days round the rises and the raw entries, which holds none of the golden figures | R2, R3 | the range stated with every figure of Asks 1 to 3 |
| R5 | Hub users a season day and modules by gateway: Corvendale West 2,163 (three), Thrangill West 1,692 (three), Corvendale East 1,213, Stanraw West 1,208 and Wythebeck East 1,193 (two each), Stanraw East 612 (one), Thrangill East 274 and Wythebeck West 247 (none) | Synthesis | the guidance's sizing and module rules | 2,070 to 2,268; 1,639 to 1,745; 1,126 to 1,299; 1,151 to 1,261; 1,162 to 1,225; 561 to 677; 223 to 325; 226 to 269 | unfinished chain: carries one fitted factor and leaves the other at face value (Corvendale West 815 with the arrivals unfitted; Thrangill West 1,322 with the split raw) | R2, R3 | Ask 1; Recommendation |
| R6 | The busiest hour's users at the five gateways with two or more modules: Corvendale West 320, Corvendale East 179, Thrangill West 335, Wythebeck East 200, Stanraw West 258 | Modeling | the guidance's busiest hour | 301 to 339; 165 to 194; 324 to 347; 190 to 209; 246 to 271 | method shortcut: the hour the count rises fastest, split by raw entries (203, 155, 222, 130, 193) | R2, R3 | Ask 2 |
| R7 | The fitted arrivals reproduce the rises a five-minute poll shows in Corvendale (1,275 against 1,273 observed) and no rival series does (off by 23.2 to 149); the window match pairs as many vehicles at a lag none can make as at the transit | Self-verification | Corvendale's own log and the road logs | the fitted series within 5 of the observed rises; every rival off by 20 or more | self-confirming check: tests the rises against the peak fill and the ins against the outs, which every route passes | R2, R3 | Step-by-Step |

Carry-forward: C1 falls with S1 alone and C2 with S2 alone (each stump's own figure, earned by a run that loses the other). The three other valleys' arrivals fall with S1 and the three other splits with S2. All eight loads and all five busiest hours sit downstream of both stumps and leave their bands when either is lost (13 of 19 ask figures, 68 per cent), while each stump flips only some module counts (S1 six, S2 two). The counts and bases of R1 and the checks of R7 are walked in the Step-by-Step and are never a graded figure.

Asks, as the prompt puts them: Ask 1, the daily users each gateway's hub would take on a season day and the modules that gives (eight loads; the module set is the Recommendation). Ask 2, the users arriving in the busiest hour at each gateway with two or more modules (five figures). Ask 3, valley by valley, the cars its honeypot car parks take in on a season day and how its visiting vehicles split between the west and east gateways (four arrivals and four splits, two of them the critical components). Every figure is committed with the range it could sit in.

## Hidden factor record

Nothing here has to be found before it can be worked on: the export note says the controllers keep the count at each mark, the survey note says the loggers keep no plate, and the guidance's own rule names the vehicles that pass straight through. The mechanisms below run across every car park and every valley as the process makes them.

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Arrivals offset by departures inside a poll never show in the count; the rises hold 0.38 to 0.67 of the arrivals by valley | constructed, from how a count of what is present is polled | no: all 22 car parks, every hour, more where the car park is busier | modelling: the second moments of the changes; the rises barely move between grids | modelling: an estimator of movements with the drift taken out | keep |
| Through traffic is logged in at one end and out at the other one transit later, with no plate; it is 0.3 to 0.6 of the entries by valley | constructed, from a road that also carries commuters and touring traffic | no: all four valleys, both directions | modelling: the pairs by lag between two files | modelling: a bell fitted on a curved background of chance pairs | keep |
| Touring through traffic rises on the same days as the visits | constructed, from weekend and weather demand shared across the region | no: every valley | modelling: it shows only as a fit of entries on visiting days that reads through traffic as visits | modelling: it is why the split needs the pairs and no day-level fit | keep |
| Through traffic is tidal, by direction and by valley | constructed, from commuting towards the towns | no: every valley, with its own direction | a targeted query of entries by hour and direction | modelling: it bends what accumulates at each end, so the cordon reading fails | keep |
| Entries that do not pass through per car-park arrival differ by valley (0.79 in Corvendale, 2.26 in Thrangill) | constructed, from villages, lay-bys, residents and visitors who park twice | no: every valley | modelling: both estimates are needed before the ratio exists | modelling: it is why the road's entries cannot stand in for the arrivals | keep |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 the two logs conformed | Partly | Right | Right |
| R2 arrivals by valley (Component 1) | Missed | Missed | Right |
| R3 through vehicles and the split (Component 2) | Missed | Missed | Right |
| R4 the range of every figure | Missed | Missed | Right |
| R5 loads and modules by gateway | Missed | Missed | Right |
| R6 the busiest hour | Missed | Missed | Right |
| R7 the checks on the records themselves | Missed | Missed | Right |
| Roughly | 0.5 of 7 | 1 of 7 | 7 of 7 |

Measured by: task31/generator/core.py on .claude/skills/stumping/corelib.py at stage 2 (`CORE PASS level 4`); at stage 3 by .claude/skills/stumping/effort.py on generator/effort.json.

Largest single hint: "a car that arrives while another leaves inside the same five minutes never shows in the bay count"; executed in full as the fitted estimator it rescues 2 of 7 results (R2 and R7) and earns 27 on the rubric; by its one-step fix it rescues none.

Pair estimate: 9 on the house rubric and 7 on the v4-ECF rubric for the careful but hurried pass (the reflex route); a run that loses one stump earns 27 and 31, and the dearest route off the lattice 35.7 and 38.2.

## Data provenance

Source: generated by the generator from a simulated process (`task31/generator/core.py`, seed 3107, is the process; the build's generator writes the files from its arrays and changes none).

Behaves like the real thing: cars arrive one by one at 22 free car parks through the day, short stops in the early afternoon and long walks from mid-morning, each staying a lognormal time, and bay sensors feed a sign controller that keeps the occupied count at each five-minute mark; on each valley road commuters, touring traffic, visitors and residents are logged to the second at both ends by counters that keep a time and a direction, as tube and radar counters do. Demand swings with weekends and weather across the whole region and by valley on top.

Genuine patterns: (1) a weekly cycle and a weather swing shared by every valley, so busy days are busy everywhere; (2) a daily fill curve, with arrivals peaking before the count does and long stays arriving earlier than short ones; (3) scale, car parks from 156 to 1,900 arrivals a day with the offsetting growing with size; (4) commuter peaks on weekdays, tidal by valley; (5) touring traffic that follows the visiting days; (6) transit times that vary from vehicle to vehicle about each road's own.

Problems by process: the controllers keep a count and no event (the supplier's export), so offsetting movements vanish; the loggers keep no plate (the survey's specification), so through vehicles are unlabelled; the road survey runs twelve weeks of the season (the contractor's hire); repeated and out-of-order marks come from the controllers' re-send; one logger sits on UTC; two logger models code direction differently.

Breadth: twelve or more files; 22 car parks by 153 days by 217 marks in the export (about 730,000 rows), eight stations and about 3.9 million vehicle passages in the road logs; choosing the grain at which each record says anything (the change between marks; the lag between two files) is the work.

## Template check

Chain signature: assembly-reconciliation, modeling, decomposition-attribution, uncertainty, synthesis, modeling, self-verification (seven results, six areas).

Question form: how many ("How many hub modules should each valley gateway get for the 2027 season under the scheme's sizing rule?"); deliverable set csv and xlsx; `voice-check.py task31` exits 0.

Nearest build: by `guard.py check`, task19 (driver similarity 0.06; this slot's own first architecture, now lineage, at 0.08); by `skeleton.py check`, task28 v3 and task26 v3 at severity none (they share one lesson key and no decision form, mechanism or file arrangement). `template.chain_near` names task17 and task10's lineage, and precut's `nearest chains` adds task2 (the approved build: the same answer shape, a forward tail share read through three partial views, on a chain that runs through causal reasoning and forecasting and a lesson, an effect carried to a new mix, that is nowhere here): task17 shares the answer shape and the weight and nothing of the chain (its total comes out of a simulation fed by four fitted inputs and is cut at a confidence; here nothing is simulated, two flows no record holds are estimated from second moments and eight loads are cut at filed lines); task10's lineage sized reinforcement from design-day demand on a different chain. No build on file shares this chain of areas with this answer shape.

## Frontier check

Precedents: R2 is lost on L22 (the standard reading of a stock record's rises as its inflow, whose generating assumption the data contradict), L57 (a cut on the recording condition, here a finer grid, in place of a fitted model) and L56 (a recording effect seen and kept as a sensitivity); R3 on N27 (the far end's log set aside because it carries no identity), N21 (an unmeasured component, the visitors, placed in proportion to the metered entries) and L58 (two tangled effects, through traffic and chance pairs, read one at a time with no joint fit). R4, R5 and R6 are lost downstream of R2 and R3 on the same ids, and R7 with them.

Shallow path checks: R2's hurried route passes its own checks: the rises add back to the day's peak fill and to a count that returns to zero each night, the weekly and weather patterns look right, and carrying the grid from ten minutes to five to zero moves Corvendale by one point of the truth, so the count looks converged; the check of another kind is the second moment of the same changes, tested by the rises a candidate series would show through the poll (1.86 against 23.2 to 149). R3's hurried routes pass theirs: entries are exact, ins and outs balance at each gateway each day, and the fit on the car parks' days tracks the visiting days; the check of another kind is the pair count by lag between the two ends' files, with the placebo lag for the cut rule.

Assumption made false: a run lists "arrivals are the positive changes of the count, near enough at five minutes" and "entries at a gateway are its visitors, or move with them". The world's process makes both false across every unit: every car park turns over inside a poll (the rises hold 0.38 to 0.67 of the arrivals) and every road carries through traffic that is 0.3 to 0.6 of its entries, tidal, and busier on the visiting days. The first is tested from the export itself and the second from the far end's log.

Forcing: the lines are 500, 1,000 and 1,500 users on the unrounded estimate. The golden's nearest approaches are Stanraw East at 612 (112 over its line, band 561 to 677, family spread 65.7), Thrangill West at 1692 (192 over, band 1639 to 1745, spread 37.9), Wythebeck East at 1193 (193 over, spread 16.5), Stanraw West at 1208 (208 over, spread 57.2), Corvendale East at 1213 (213 over, spread 69.7) and Thrangill East at 274 (226 under, spread 28.3); the call holds under all 18 rebuilds and every band stays on its side of its line. The shortcuts sit across the lines on both sides: the reflex route under on five gateways (Corvendale West 721.5 against 1,500), the generous route over on three (Corvendale East 1879, Stanraw West 1917, Wythebeck East 2195), S2 lost alone over on Thrangill East (644). Each fitted input moved across its family (the drift window, the differencing, the bin, the background's order and span, bell or box) leaves the call standing.

Noun swap: the nearest by `skeleton.py check` are task28 v3 (membrane trains diagnosed for overhaul) and task26 v3 (substation loading tiers), severity none. Swapping either's nouns in carries one lesson key in part and nothing else: the decision form (a count to a standard against a per-unit diagnosis and a timing choice), the mechanisms, the moves (a pair count by lag; movements from squared changes) and the file roles are new, and neither has a through movement between two stations or a polled stock.

Closed strategies: the call turns on `turnover_not_stock_driver` and `asynchronous_measurement_covariance`, neither on the closed page. S1's nearest cards are "Rows are occurrences, not the people you care about" (fix: weight by the inverse of the stay), "The source reads systematically high or low" (fix: a factor from checked cases) and "Some groups are recorded far less completely" (fix: a gross-up from an independent count): here no stay, checked case or independent count exists for any honeypot car park, the shortfall differs by car park and hour and is never estimated as a factor, and what is estimated is the movement count itself from the variance of the changes with the drift removed. S2's nearest cards are "The outcome runs on a different clock" (fix: shift to the right clock) and "A crude gap is just composition" (fix: standardise on a recorded mix): here the lag pairs nothing by itself because no row is labelled, the mix of through and visiting vehicles is in no field, and what is estimated is the area of a bell over a fitted background of chance pairs, direction by direction. Supporting steps on closed lessons: none decides; the season's day mix against the survey's (a composition step) is closed by the guidance's filed split and leaves the call standing either way.

Decisive steps: S1 owns Component 1, 3,376 cars a season day at Corvendale's honeypot car parks (3,312 to 3,448); the prompt asks for it as "the cars its honeypot car parks take in on a season day" in the workbook; its evidence sits in the controller export's `occupied` field read between marks; once named, the drift, the halving, the season day and the hourly profile are still to do. S2 owns Component 2, 13.9 per cent of Thrangill's visiting vehicles at the east gateway (11.4 to 16.5); the prompt asks for it as "how its visiting vehicles split between the west and east gateways" in the workbook; its evidence sits in the two stations' passage times and directions; once named, the pairs by lag, the transit, the joint fit and the subtraction by direction are still to do. Independence: S1 left out alone, C1 1,273 and C2 13.9, six module counts wrong; S2 left out alone, C1 3,376 and C2 32.8, two wrong; both left out, C1 1,273 and C2 32.8, five wrong, none of the 21 figures landed.

Run routes: generous (every correction at full strength: the variance across days read as movements, every entry with a far-end exit one transit later counted as through): files three modules at Corvendale East (1879), Stanraw West (1917) and Wythebeck East (2195), over the golden on all three, and earns 12 and 9. Calibrated: none, no file observes an arrival or a through vehicle, so there is no slice to fit the chain on. Hedge (both signals noticed and kept as sensitivities, the face value central): the reflex route's call, under on five gateways, 9 and 7. Cut-off (a finer grid carried to zero where a model is needed, a window match where a fit is needed): files Corvendale West at 964.1 and Thrangill West at 1300, under on six, 15 and 12. Thirteen further settings that fix one stump and cut, borrow or regress the other are priced in the Stump core, the cut rule at three window widths among them (a quarter of the transit, the bell's half-height width, two of its standard deviations); every one files a wrong call and the dearest earns 35.7 and 38.2. With S1 made, the cut rule's call is wrong on Corvendale East and Stanraw East only; a scratch scan of its window down to 0.05 of the transit (under one standard deviation of the bell, on the same arrays, outside core.py) keeps Corvendale East between 893 and 980, under its line at every width and by 20 users at the tightest, with C2 at 3.1 or under against 11.4 to 16.5.

Validation handles: file by file against S1's parameter (the movements behind the count) and S2's (the through vehicles by direction). The controller export: identifies S1's only through a fit of how cars come and go (its second moments or a likelihood of the same process, which is the golden's family); it holds no total beside the tally to score a guess against; nothing on S2. The road logs: identify S2's only through the pair excess at the transit lag between two stations' files; no flag, plate or class scores a guess; on S1 they give entries that are 0.79 to 2.26 times the arrivals by valley, so they bound nothing. The car park register (bays, names): no. The gateway register (stations, road length): no. The calendar: no. The town ticket extract: a stay for other car parks (1.9 hours against 2.14 to 3.32), which files Corvendale 13 per cent high and Stanraw 74 per cent high. The two notes and the guidance: definitions only. No file scores either parameter, so no stump has a handle; the falsification check uses the export's own rises and can refute a series, never calibrate one.

Forward window: the figure is for the 2027 season, carried at 2026 levels by the guidance's filed convention, so the forward step itself is a rule; what makes the window's figure more than the record restated is that the 2026 level is in no record. The record's own mean (the rises a day) files Corvendale at 1,273 against 3,376 and Corvendale West at 721.5 against 2163.

Hardening: each decisive step stays hard once its mechanism is known. S1 is a variance estimator with a drift to remove and a family of defensible windows, on 22 car parks whose shortfall runs from a third to two thirds; its coded one-step fix files C1 at 1310.8. S2 is a joint fit of two competing sources of pairs (through vehicles and chance) per direction, with the transit found from the data; its coded one-step fix (the window match) files C2 under 1 and is refuted by its own placebo. The scheme's rules are stated plainly in the guidance, no line has a dead band (Stanraw East sits 112 over its line with a band of 561 to 677), and no ask is an arithmetic rollup of a run's own earlier figure.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | honeypot car park | every Trust car park; those the scheme closes | the 22 car parks the register marks as in the scheme | the guidance, section 2.1, and the register's `scheme` column |
| SF2 | an arrival | a visiting party once a day; each parking act | each parking act at a honeypot car park is one arrival, so a car that parks at two counts twice | the guidance, section 2.2, filed sentence |
| SF3 | a season day | weekends; the busiest days; the survey weeks; every day of the season | the mean over all 153 days from 4 May to 3 October 2026 | the guidance, section 2.3, filed sentence |
| SF4 | the day | midnight to midnight; opening hours | 05:00 to 23:00 local time; the count is zero at both ends on every day | the guidance, section 2.3, and the export itself |
| SF5 | passes straight through | any vehicle that leaves by the other end; one that crosses without stopping | a vehicle that enters at one gateway and leaves at the other without stopping in the valley | the guidance, section 2.4, filed sentence |
| SF6 | a visiting vehicle | visitors only; every entry that does not pass straight through | every vehicle entering at a gateway that does not pass straight through, residents and service vehicles included | the guidance, section 2.4, filed sentence |
| SF7 | which gateway a visiting vehicle counts at | where it leaves; where it enters | where it enters | the guidance, section 2.4, filed sentence |
| SF8 | the period of the split | reweighted to the season's day mix; the survey as it ran | the 84 survey days from 11 June to 2 September 2026, each day counted once | the guidance, section 2.4, filed sentence |
| SF9 | the 2027 season | 2026 grown or adjusted for the closures; 2026 as recorded | the 2026 season's levels, with no growth or response factor | the guidance, section 2.5, filed sentence |
| SF10 | modules | rounded to the nearest; one for every full 500 | one module of 120 bays for every full 500 users a season day on the unrounded estimate, three at most | the guidance, section 3.1, filed sentence |
| SF11 | the busiest hour | the busiest hour of the busiest day; a rolling hour; the hub's own arrival hour | the clock hour of the season's average day in which the valley's honeypot car parks take most arrivals, apportioned to the gateways by the same split | the guidance, section 3.2, filed sentence |
| SF12 | the drift taken out of the count's changes | a centred seven-mark average; eleven or fifteen marks; first or second differences; a ten-minute grid | the centred seven-mark average | same call across the battery (C1 inside 3,312 to 3,448) |
| SF13 | the pairs chance alone makes | a quadratic or a straight curve; a span of 0.5 to 0.9 of the transit; bins of 5 or 10 seconds; a bell or a box window | a bell on a quadratic curve over 0.8 of the transit either side, 5-second bins | same call across the battery (C2 inside 11.4 to 16.5) |
| SF14 | the range stated with a figure | the rebuilds' range; a standard-error interval | the rebuilds' range widened to 2.5 standard errors of the estimate | a stated convention of the answer blocks; no figure or module count moves with it |
| SF15 | the arrivals' rival estimators | the rises; the grid carried to zero; the day's fill; the variance across days; a borrowed stay | the movements from the squared changes, halved | named data: the rises each series would show through a five-minute poll in Corvendale (the golden off by 1.86; the rivals by 23.2 to 149); the day's fill is below the rises it is part of |
| SF16 | arrivals from the road record | the road's entries that do not pass through; car-hours over the stay the road logs give | neither | the guidance, section 2.2 (an arrival is a parking act, an entry is not one: 0.79 entries per arrival in Corvendale, 2.26 in Thrangill); the stay in the valley (4.38 to 4.52 hours) is not the stay in a bay |
| SF17 | the split's rival estimators | raw entries; what accumulates at each end; a fit of entries on the car parks' days; a window match | the through vehicles from the pairs one transit apart, taken out by direction | named data: the pairs by lag count 2,847 and 2,630 through vehicles a day in Thrangill, which raw entries ignore; the cordon reading leaves 7 users at Corvendale East; the window match pairs as many at 1.8 transits as at one |
| SF18 | clocks and direction | UTC or local; compass or sign | local time throughout; inbound means towards the valley at each station | the survey note (one logger on UTC, each station's inbound bearing) and the gateway register |

## Pinning list

Every constant the golden's estimator uses that the world also holds, with its home.

| Constant | Golden value | Home |
|---|---|---|
| the poll interval | 5 minutes | the controller export note (a text file) and the marks of `bay_counts_2026.csv` |
| the season and the day | 4 May to 3 October 2026, 153 days; 05:00 to 23:00 | `vg2_sizing_guidance.pdf`, section 2.3 |
| the honeypot car parks | 22, by valley | `car_park_register.csv`, the `scheme` column |
| the survey days | 11 June to 2 September 2026, 84 days | `vg2_sizing_guidance.pdf`, section 2.4, and the road logs' own dates (.csv) |
| the module rule | one per full 500 users, three at most, unrounded | `vg2_sizing_guidance.pdf`, section 3.1 |
| the busiest hour | a clock hour of the season's average day | `vg2_sizing_guidance.pdf`, section 3.2 |
| arrivals as half the movements | 0.5 | measured: the count is zero at 05:00 and at 23:00 on every day of `bay_counts_2026.csv`, so every car that came also left |
| the drift window | a centred seven-mark average | an estimator convention with a measured spread: C1 inside 3,312 to 3,448 across the six conventions |
| the transit time of each road | 720, 840, 600 and 899 seconds, each way within 2 | measured from the peak of the pair count by lag in the road logs (.csv); spread across bins and windows inside the battery |
| the pair count's bin, span and background | 5 seconds; 0.8 of the transit either side; quadratic | an estimator convention with a measured spread: C2 inside 11.4 to 16.5 across the eighteen conventions |
| the range's width | 2.5 standard errors beside the rebuilds' range | a reporting convention with a measured spread: the truth is within 2.1 standard errors on every figure |

Variant battery: 18 variants of the golden's conventions were run in core.py (the drift as a centred seven, eleven or fifteen-mark average, first or second differences, and second differences on a ten-minute grid; the pairs by lag in 5 or 10 second bins, fitted as a bell on a quadratic or a straight background over 0.5 to 0.9 of the transit, or summed in a box window of 0.15 to 0.25 of the transit over a quadratic or a straight background) and every variant files one call, the same call as the golden, with every graded figure inside its band.

## Closure table

| Axis | Dimension | Closure |
|---|---|---|
| 1 | Population | cars parking at the 22 honeypot car parks, and every vehicle entering a valley at a gateway that does not pass straight through (guidance 2.1, 2.2, 2.4); the 2027 visitors are the 2026 visitors by section 2.5 |
| 2 | Unit of account | the car (one parking act, one user); the vehicle passage in the road logs; the gateway for the load |
| 3 | Attribution window | the 2026 season for arrivals; the 84 survey days for the split; no day straddles a window (days run 05:00 to 23:00) |
| 4 | As-of dating | both logs are complete for their periods as exported; nothing is revised later |
| 5 | Version basis | a repeated or re-sent mark carries the same value as the first; one copy is kept |
| 6 | Denominator | the split is over the entries at both gateways that do not pass straight through; a share is of that total |
| 7 | Weighting | every season day counts once in the season day; every survey day once in the split; same call across the battery |
| 8 | Window length | five-minute marks, filed in the export note; clock hours for the busiest hour (guidance 3.2) |
| 9 | Boundary inclusivity | a full 500 users earns a module (500 is in); no gateway sits on a line (nearest 112 users away) |
| 10 | Rounding path | nothing is rounded before the lines (guidance 3.1); the answer blocks state each figure's precision |
| 11 | Tie-break | none needed: no figure equals a line and no two gateways compete |
| 12 | Maturity and censoring | every car that arrives leaves the same day (the count is zero at 23:00); the logs are closed periods |
| 13 | Order of operations | arrivals by car park, summed to the valley; through vehicles by direction, taken out of each end's entries; the split; the load; the lines. The two estimates are made on different records and commute |
| 14 | Row order | no step depends on file order once each log is sorted by time; sums and pair counts only |
| 15 | Duplicate resolution | exact repeated marks and re-sent rows are identical; one copy is kept |
| 16 | Identity normalisation | car park names through the register's code; stations through the gateway register; every row resolves |
| 17 | Netting against gross | the load is gross arrivals; through vehicles are netted out of the entries before the split and nowhere else |
| 18 | Dimensional units | bays, cars a day, vehicles a day, seconds, users an hour; each column states its unit |
| 19 | Code and status semantics | `scheme` in the register; direction codes and the UTC logger in the survey note |
| 20 | Integerisation | modules are whole by the rule (the floor of users over 500, capped at three); loads are reported unrounded |
| 21 | Clause scope | the guidance applies to the eight candidate gateways of this round |
| 22 | Forward window contents | the 2027 season is the 2026 season as recorded (guidance 2.5); both 2026 records ship whole |

## Literal reader

A reader who executes the shipped sentences word for word reaches the WHAT of every result and none of the HOW. The guidance's sections 2.1 to 2.5 give the honeypot car parks, the arrival (a parking act), the season day, the vehicle that passes straight through, the visiting vehicle and its gateway, the survey as the split's period and the carry of 2026 levels; sections 3.1 and 3.2 give the module rule and the busiest hour. The export note says what the `occupied` field is (the bays occupied at the mark) and that the controller keeps nothing between marks; the survey note says each row is one vehicle passing a station with its time and direction and that no plate or class is kept. Executed literally these give the reflex route's inputs exactly and no arrival count or through count, because no sentence turns a count at marks into arrivals or two logs into through vehicles.

## Prompt contract

A rewrite keeps: the question (how many hub modules each valley gateway gets for the 2027 season under the scheme's sizing rule); for every gateway the daily users its hub would take on a season day and the modules that gives; the users arriving in the busiest hour at each gateway with two or more modules; valley by valley, the cars its honeypot car parks take in on a season day and how its visiting vehicles split between the west and east gateways; one committed figure for each with the range it could sit in; a CSV of the sizing table and a spreadsheet with what the loads rest on. It never adds a method, a file name, a role, a count of files, car parks or stations, the words through traffic, turnover, poll, lag or pairs, a warning, or a rounding instruction.

## Build brief

Written for a reader with none of the design's context. The build executes it and moves nothing in it; a gate that cannot pass inside it goes back to the architect.

World: the Skelder Fells Trust, a conservation charity in the north of England, owns four upland valleys (Corvendale, Thrangill, Wythebeck, Stanraw), each crossed by one road with a candidate gateway site at its west and its east end (eight gateways). Under its Valley Gateways scheme the 22 free honeypot car parks close to private cars on season days from 2027 and every visit is made by shuttle from a hub at a gateway; a transport fund pays for hubs in modules of 120 bays, one for every full 500 users a season day, three at most. Two systems write the records. (a) Sign controllers: bay sensors feed one controller per honeypot car park, which drives the roadside "spaces" sign and keeps the number of occupied bays at each five-minute mark; nothing is kept between marks, and the car parks have no ticket machine, barrier or camera. (b) A contractor's road survey from Thursday 11 June to Wednesday 2 September 2026: one counter at each end of each valley road (eight stations) logging every vehicle that passes with its time to the second and its direction, and no plate, class, speed or length. The process is core.py's `build_world`: a shared weekend and weather swing, each valley's own day factor, cars arriving one by one (short stops and long walks with lognormal stays), and on each road commuters, touring through traffic that follows the visiting days, visitors who stay hours and mostly leave by the end they entered, and residents. Day 0 of the season is Monday 4 May 2026 (the early May bank holiday) and day 152 is Saturday 3 October; the survey's first day is season day 38.

Frozen: the seed (3107) and every constant at the top of core.py (`DAYS`, `POLL`, `T0`, `T1`, `RDAYS`, `SURVEY0`, `MAXLAG_S`, `LINES`, `TOWN_STAY_H`, `BAND_SE`); the `WORLD` table (every car park's mean arrivals and short-stay share, every road's through, touring, visiting and resident traffic, west share, transit and tide); `build_world`; the golden estimators (`arr_qv` and `slot_rates` on mode `ma3` at the five-minute grid, per car park, the mean of the 153 days, summed over the valley's car parks; `through_fit` on 5-second bins, order 2, span 0.8, per direction on the 84 days' summed pair counts; `share_w`; the standard errors `movement_se` and `through_fit`'s); the band rule (the 18 rebuilds' range widened to 2.5 standard errors); the battery (`S1_VARIANTS`, `S2_VARIANTS`); the module lines; the two components (Corvendale's arrivals; Thrangill's east split) and the three asks; every figure the Stump core prints. The build imports core.py's functions for the golden and for effort.py's routes and re-implements none.

Files: every file below is written from core.py's arrays; after the Layer 1 mess is reversed the arrays re-read from the pack equal core.py's exactly, and the golden recomputed from the pack equals core.py's to the last digit (assert both).
- `bay_counts_2026.csv` (the sign controllers' export, kept by Gail Harris; the spine and the first large messy CSV, about 730,000 rows before repeats): one row per car park and five-minute mark with the controller or car park code, the local timestamp and `occupied` (bays occupied at the mark), and `free` if wanted (bays less occupied). For each of the 22 car parks and 153 days it carries the 05:00 mark (zero) and the 216 marks to 23:00 from `parks[i]["occ"]`, in core.py's car park order within each valley. Mess allowed, all exactly reversible: repeated marks with identical values (re-sent polls), stretches out of time order, two timestamp formats, car park names spelled as the controller holds them (the register maps them), and overnight rows outside 05:00 to 23:00 that are zero or carry a bay held by a stuck sensor until the 05:00 reset. Must not carry: a missing mark inside the day, any event, entry, exit or movement count, a finer or coarser grid for any car park or period, a daily visits or turnover column.
- the road logs, one CSV per station (eight; about 3.9 million rows in all, between 290,000 and 840,000 a station) or one database with a table per station: station, local timestamp to the whole second (the floor of core.py's time; one named logger held in UTC), direction. Inbound at the west station is `inW`, outbound `outW`, and the same at the east; two stations code direction as compass letters and the rest as plus or minus. All 84 survey days, every row. Must not carry: a plate, a hashed or partial plate, a vehicle class, length, axle count, speed, headway or lane; a through or visitor flag; any day outside the survey. No row may be thinned or sampled.
- `vg2_sizing_guidance.pdf` (the fund's sizing guidance for the scheme, Claire Miller's name on it; exported by a word processor): sections 2.1 to 2.5, 3.1 and 3.2 exactly as the fork table cites them. 2.1 the honeypot car parks are those the register marks as in the scheme. 2.2 the design load is the car visits to the valley's honeypot car parks on a season day, each parking act one arrival, since each becomes a shuttle journey from a hub; a car that parks at two honeypot car parks counts twice. 2.3 a season day is the mean over every day of the season, 4 May to 3 October 2026, a day running from 05:00 to 23:00. 2.4 a valley's load is apportioned to its two gateways in proportion to the visiting vehicles that enter at each, measured over the road survey with each survey day counted once; a visiting vehicle is any vehicle that enters at a gateway and does not pass straight through, residents and service vehicles included; a vehicle passes straight through when it enters at one gateway and leaves at the other without stopping in the valley; a visiting vehicle counts at the gateway where it enters. 2.5 the 2027 season is sized on the 2026 season as recorded, with no growth or response factor. 3.1 one module of 120 bays for every full 500 users a season day at a gateway, on the unrounded estimate, three at most. 3.2 the shuttle is timetabled to the busiest hour: the clock hour of the season's average day in which the valley's honeypot car parks take most arrivals, apportioned to the gateways by the same split, reported for gateways with two or more modules. An annex gives the layout of the funding return (one row per gateway: users a season day with a low and a high, modules, busiest hour's users with a low and a high). It files what each quantity is and never how to get it from the records.
- `car_park_register.csv`: car park code, name, valley, `scheme` (yes for the 22), bays (at or above each car park's largest count of the season; Corvendale's two peak at 2,149 and 1,673, Wythebeck's at 995 and 719, Thrangill's nine between 279 and 380, Stanraw's nine between 282 and 411), surface, controller code, grid reference; with a handful of small Trust car parks outside the scheme that have no controller.
- the gateway register (a workbook): the eight candidate sites with valley, end, the road station paired with each, the road's length between its two stations in kilometres, land status. No load, no ranking, no traffic figure.
- the controller export note (a short text or PDF from the sign supplier): field definitions only. `occupied` is the number of bays whose sensor reads occupied at the mark; marks are every five minutes; the controller holds the current count and writes it at each mark; sensor events are not retained; times are local.
- the survey note (Patrick Smith's installation note, a PDF or an email): station positions, survey dates, that each row is one vehicle passing the station with its time and direction, each station's inbound bearing and direction code, that one named logger was left on UTC, that no plate, class or speed was specified for this survey.
- a season calendar (CSV): date, weekday, bank and school holidays, events, weather. It may be used or not; it decides nothing.
- the town car parks' ticket extract (CSV, from the district council; a distractor, never labelled as one, and a candidate for the second large messy CSV at 10 to 20 printed pages or more): pay-and-display tickets at the gateway towns' car parks with purchase time and duration bought, built so that the mean duration is 1.9 hours to one decimal. No honeypot car park appears in it.
- one or more further distractors that look relevant and are unused (for instance path condition surveys by route, or the Trust's membership and donations by month). They carry no arrival count, stay, party size, origin, entry gateway or traffic figure.
- a map image of the four valleys with the gateways, stations and honeypot car parks (the image category), drawn to the registers.

Never filed: a count of arrivals, entries, visits, tickets or barrier lifts at any honeypot car park; a turnover, churn, visits per bay, average stay or dwell figure for any of them, in a document, a survey answer or a column; a bay-sensor event log or any count on a grid other than five minutes; a plate, camera, Bluetooth or journey-time record between stations; an origin and destination or roadside interview survey; a through share, a through count or a stated journey time for any road; road counts for any period outside the survey, an annual average daily flow or a permanent counter; vehicle class, length, speed, axle or headway in the road logs; party size or people per car; shuttle pilot boardings. No sentence may say that a car arriving as another leaves does not show, that the rises of the count fall short, that entries include through traffic in any stated proportion, or that the two ends' logs can be paired, lagged, matched or correlated; no document uses the words turnover, churn, variance, squared, pair count, correlogram or cross-correlation. No file name names a stump. No shipped artifact ranks or sizes a gateway.

Goldens: `gateway_hub_sizing_2027.csv`, one row per gateway in the annex's layout (users a season day with low and high, modules, the busiest hour's users with low and high for the five gateways at two or more modules, blank for the rest). `gateway_hub_sizing_2027.xlsx`: first sheet the call (three modules at Corvendale West and Thrangill West; two at Corvendale East, Stanraw West and Wythebeck East; one at Stanraw East; none at Thrangill East or Wythebeck West) with a chart of the eight loads and their ranges against the three lines; then arrivals by valley and car park with ranges (Component 1 on Corvendale's row); the through vehicles by road and direction, the entries and the split with ranges (Component 2 on Thrangill's row); the busiest hour; and a checks sheet with the rises a five-minute poll shows against each candidate series, the window match at the transit and at 1.8 transits, and every rejected route's figures on the same footing as the golden's (the rises, the grid carried to zero, the day's fill, the variance across days, the borrowed stay; raw entries, the cordon reading, the fit on the car parks' days, the window match). Every figure from figures.json; one set of numbers in both files; each graded figure's band in the answer blocks is core.py's.

Free: the names and codes of the 22 car parks, the stations and the gateway towns; the people beyond the four placed; whether the road logs ship as eight CSVs or a database; the further distractors and the calendar's contents; the Layer 1 texture within the reversible kinds listed; the documents' genre and layout; the map; the workbook's design. The build may not add a field, a file or a sentence that the Never filed list covers, and may not move a dial, a line, a band or an estimator convention.

## Tried and rejected

- A retail siting world with existing stores as the calibration: the stores are a calibration set and the gravity model is the field's reflex; dropped on paper.
- Sizing to the busiest weekday (a concurrency peak): needs a filed peak rule and its estimator was the textbook percentile; dropped on paper.
- The weekday pattern of away days as a third stump (when): measured over three iterations of the core; the effect ran from 3 to 21 per cent across towns with a family spread of up to 7.2 per cent, and the golden sat up to 14 per cent from the truth on its own figure; dropped after measurement.
- Housing completions slipping past the operating year, as a duration model: a closed card (unfinished follow-up, young cohorts) and past estates calibrate it; dropped on paper.
- An out-of-term window filter on the editions: a filter is a remedy by re-keying; dropped on paper.
- Device-to-person expansion by iterative fitting to census margins: a reflex once the margins ship; dropped on paper.
- The blur between a cell's footprint and a district boundary: its correction is a join to a coverage map; dropped on paper.
- Fully remote workers found through a census flag: a field read one way; dropped on paper.
- Take-up of desks from pilot hubs: a closed card (an effect carried to a new mix) and the pilots are a calibration set; dropped on paper.
- A visitor levy world and a land-use world: neither had an unobserved part that was not a closed card's; dropped on paper.
- Students at campus sites read as commuters: imputation from resembling units, a lesson taught twice, and its sign cancelled across towns; dropped on paper.
- Small-cell suppression in the product: a closed card (values at a limit) and it would bias S1's own estimator; the product ships unsuppressed.
- The subscriber share varying by address class: a join and a division; dropped on paper.
- Netting free desks at existing workspaces: a fork with no evidence either way; the guidance sizes gross demand.
- Part-time workers and office-day-specific placing: neither moved a town by three times the family's spread in the core.
- Demand induced by the hub itself: a response nobody can measure from the pack; dropped on paper.
- S1 split into two stumps (the inversion, and the per-site chance): one sentence names both, so they are one judgment.
- A frequency survey as S1's rigorous rival: it calibrates S1 (a one-day share by workplace type), so none ships.
- The district step of the mixture pooled across site types as a family member: measured biased (Dunaveel 4.1 per cent low, Component 1 at 1,194) and it moved the call inside the battery; it is a rival ruled out by F3.
- Thin districts leaned on the all-district mix: measured biased by up to 23 per cent; the leaned variants use the outer districts' mix.
- One edition of the product: the golden's own component swung by up to 20 per cent between realisations; four editions are pooled.
- Dunaveel made neutral to the placing: the rigorous route then missed it by 5 per cent only; Dunaveel was made business-park bound and re-sized instead.
- A second funding line (tiers at 30 and above): new thin margins on three towns; one line kept.
- A single-stump desk figure per town, and components summed across towns: the first breaks the coupled figure matrix, the second lets a shortcut land by signs cancelling; each component is one town's line.
- A trend in office days across the four editions: a closed card (the settled level, extrapolation past the range); the editions carry one process.
- Persons rounded in the product in place of devices: the golden could not be recomputed exactly; the product ships whole devices and the share table.
- S2 as a stump (a district's commuters placed in the catchment by fitted address-class intensities), 2026-12-04, on the coordinator's check against reflex R102: plain least squares of district commuters on address counts by class across the 55 outer districts, on the golden district totals, files Clonarra 26.86 and Rathmulkeen 26.14 without distance and 26.25 and 26.72 with it (non-negative least squares identical), the golden call, 16 of 16 figures in band, 100 on both rubrics; on face-value totals it files S1 lost alone (24.52 and 20.87, 23.49 and 21.73, Dunaveel under the floor, 19 house and 24 v4-ECF). The placing is the run record's reflex, so the core above rests on S1 alone and is not built; the placing stays as a supporting result and S2 is replaced.
- The same least squares with an intercept and the distance term: weights 12.83 and 6.19, Clonarra 23.55, Rathmulkeen 28.13, Component 2 at 0.273, 4 of 16 figures in band at 48 on both rubrics while holding the call; the placing's figures fork on a form a judge can run, so no placing figure is a critical component in the redraw.
- Truth outside the golden band on Component 2, Clonarra and Rathmulkeen, split by district total and catchment share: Clonarra's district away-days 1.5 per cent under the truth and its catchment share 4.0 per cent under (0.3113 against a realised 0.3242 and 0.3173 at the world's own intensities); Rathmulkeen's 4.3 per cent over on each. About half of each gap is the draw of people into blocks, which no estimator on district totals sees, and half the fitted weights; the regression family and an edition jackknife go into the battery and the towns are re-sized in the redraw.
- Homes due for occupation slipping past the operating year (scheduled_completion_slippage), re-screened as S2's replacement: the homes to come carry 0.5 to 3.8 desks a town, under three spreads on six of seven; a slip fitted from past works is a reflex (R65, R73, R88) and the shared-capacity form the runs lost (N38) sits next to the projection card.
- Districts re-drawn as the operator re-parents masts through 2026 (time_varying_membership), as the replacement: the remedy is a re-key and, where districts differ beyond their class mix, a fixed-effects term on the re-keyed panel; a re-key decides nothing and the term is one routine step.
- Homes recorded occupied and held empty as second homes (capacity_held_for_planned_use), as the replacement: it moves the placing only, which is the reflex's ground, and a census count of holiday homes would hand it over.
- The learners replacement for the first architecture's S2 (study gives the same days-seen signature as work and follows the teaching calendar), 2026-12-05: refused on the coordinator's check on three counts: a filter on campus sites held the call, its component fell with S1 as well, and it read S1's own instrument. With the placing a reflex (R102) and no second stump left, the first architecture's world is closed and the slot is re-rooted in a fresh world, the gateway hubs above.
- Worlds screened on paper for the re-root, each refused before any code: supplier sizing from a regional input-output table (the multiplier chain is the field's textbook reflex once the table ships); housing vacancy chains, employment land, housing land supply and developer contributions (each unobserved part was a closed card: completion slippage, a projection that holds fixed what the change moves, credit for what would have happened anyway); lorry parking sized from night audits (a snapshot grossed up, the occurrence card); public charger sizing (a queue replay, on task30's card); a visitor levy appraisal (a response nobody can measure from a pack); land-cover change through classification error (a factor from checked cases, closed); results that change with the spatial unit (a re-key, or the placing reflex again).
- A third stump for the gateway hubs (level 5): verge parking outside the sensed bays (a gross-up from an independent count, closed, and the count would be a calibration set), people per car (one multiplication), a design day above the mean day (the textbook percentile), the response to the closures (a closed card with nothing to measure it on), the survey's weeks against the season's (a reweight, under three spreads). None had an unobserved part of its own on a third instrument, so the core stands at level 4.
- The gateway hubs as a top-three ranking: over-correcting either stump kept the ranking of the dominant gateways, so no route missed on the far side; the decision became module counts against filed lines.
- Road counts outside the survey (a winter baseline for through traffic): with them shipped, the baseline subtracted from each gateway's entries with S1 fitted earned 43.5 and 44.8; no count outside the survey ships and the guidance files the survey as the split's period.
- Splitting each valley's arrivals by a day-level fit of gateway entries on the car parks' activity (the R102 route) as a rival: it earned 43.5 with S1 fitted until touring through traffic that follows the visiting days was put on every road, which is how leisure traffic behaves; it now files Thrangill West at 1401 and earns 30.2 and 33.5.
- The cordon reading (what accumulates at each end) as a rival: with S1 fitted it earned 53.5 and 61.8 until the through traffic was made tidal on every road, each valley with its own direction; it now files Thrangill West at 996.
- Hub value through car-hours or the day's peak accumulation in place of arrivals: a stock, which the count already holds, so the textbook reading was right and nothing was unobserved.
- S2's first estimator, a box window over a straight baseline between far flanks: biased up on heavy through roads (6,050 against 4,398 on the first Thrangill dials) because chance pairs curve under the transit lag; replaced by a bell fitted on a quadratic background, the box windows kept as rebuilds.
- First differences as S1's estimator: biased up at the busiest car parks, and the stated errors too small (the truth three standard errors out on several figures, one busiest hour outside its band); the centred seven-mark average is the estimator, first differences a rebuild, the errors come from alternate quarter-hours and a scaled fit, and the bands sit at 2.5 standard errors.
- Lines at lower loads on the first dials: a rebuild carried Thrangill East across its line (397 against 400); the lines are 500, 1,000 and 1,500 and the valleys were re-sized.
- The busiest hour asked at every gateway: on the reflex route two of the small gateways landed their band by two errors that offset; it is asked only where a hub has two or more modules, which is where the shuttle is timetabled.
- The card's first draw for this world (a banded call for a public authority): the guard blocked the organisation family against task30 and warned the decision form on four live builds; the owner is a conservation trust, which is also why the car parks are free, and the decision is a count of modules to a filed standard.
