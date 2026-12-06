# task3: where the 2027 fare inspection program pays for itself (Harrowmere Regional Transit Commission)

**State on 2026-12-06: the draw is fixed and has been ruled on once.** Architecture 3 of the slot. After the stage 4
judge's findings the battery was rebuilt as the cross of the admitted rebuilds over both steps and every band
re-derived from it; the world, the data files, the ten golden figures and the call did not move (`## Build brief`,
Addendum 1 to 11). `generator/core.py` prints `CORE PASS level 4` on the shipped seed 3301 and on 12 of the 16 seeds
3302 to 3317; the four that fail are named under `Forcing:` with the check each fails. The card shows no BLOCK (its
weight and forcing event were refiled on the guard's re-check, `Weight:` and Addendum 11); this note passes
`precut.py`; `prompt.txt` passes `voice-check.py`. The two earlier draws of the slot (an election forecast, then a
population estimate and four rounds of pin tests) never reached a core; their record is `## Tried and rejected`.

## Draw

Subdomain: Urban & Regional Science (`urban-regional-science`), municipal service demand and resource allocation (`municipal-service-demand-resource-allocation`)
Analysis type: Opportunity Sizing & Decision Support
Answer shape: a flagged set with the evidence and the false-alarm rate (`flagged-set`): the corridors where the program pays, each with its lost fare revenue against its own line and the stages from boardings to lost revenue behind it; the false alarms are the corridors an over-correction would fund
Weight: an estimate of a quantity that is hard to measure (`hard-to-measure`). Lost fare revenue with no inspector about is held by no record: the count is short by a miss that depends on the load on a door, and the rate is lowered by the act of recording it, so each factor is an estimate from an instrument that misreads its own quantity. The card first filed the neighbouring instrument label; on the re-check of 2026-12-06 the guard blocked it against task30 architecture 3 (registered 86 seconds earlier by a concurrent draw: a forecast of engineer hours whose inputs are latent classes and a time cost at two grains), and of the two labels that describe this work the one not just used is filed. The guard warns that ag_task3 and task6 architecture 7 share the answer shape and this weight; `## Template check` says what differs.
Data-native sentence: every boarding is counted by a door sensor that loses passages when a door is crowded, and every rider without a fare is recorded by a team whose own presence (its dress, the stops it has already ridden on the vehicle, the hours the sweep has run) lowers what it records, so neither factor of lost revenue is held by the record that names it.
People: Javier Robinson (revenue protection lead, the asker, never named in the prompt), Timothy Garza (inspection operations supervisor), Preston Austin (analyst, passenger counting), Jessica Warren (finance, fare product sales and the cost schedule). Drawn with `guard.py names --geo Canada --seed 3301`.
Decision: fund the 2027 inspection program on a corridor when 60 per cent of the fare revenue the corridor loses in 2027 to riders without a valid fare covers the program's yearly cost there (a team at CAD 45.0 thousand plus CAD 1.9 thousand per stop). Eight corridors of two routes each: Ashby, Brook, Calder, Dunmore, Elm, Fenner, Garrow, Holt.
Deliverables: a CSV of the corridor figures and a workbook of the stages. No written document.

## Observation process

Who records what. (1) Door counters: an infrared sensor over each door of each of 160 buses counts passages in and out at every stop of every trip; four sensor types of different ages sit on vehicles with two, three or four doors. A sensor loses passages when several people use a door together, more on the way out (people leave in a bunch) than on the way in (people board in a file past the driver), and the older types lose more. Nothing counts riders by hand; the commission runs proof of payment, most riders hold passes and nobody taps, so no ledger of validations exists by corridor. (2) The check log: an inspection sweep works one corridor for some hours. A uniformed team opens it; on a share of sweeps a plain-clothes pair is sent out to join once it has run for an hour or more. A team boards a vehicle and checks riders stop after stop until it gets off. One row is one team's check at one stop of one vehicle: riders checked, riders with no valid fare. Riders who see a uniform, riders who board after the team is already on the vehicle, and riders on a corridor where word of the sweep has spread all pay or leave more often, so the row holds fewer riders without a fare than would have been there. Heavier corridors get longer sweeps, more stops per ride and fewer covert pairs.

What each record cannot see. The counters cannot see their own misses: both sides of a trip are short, the alightings by more. The check log cannot see the rider who would have ridden without a fare had no inspector been about: the condition the decision needs (no uniform seen, first stop, a sweep not yet begun) is one no row holds, because plain-clothes pairs only ever join a sweep already running.

The decision's quantity and its unobserved part. Lost fare revenue in 2027 is boardings times the share riding without a fare when nobody inspects times the average fare. No record holds true boardings, and no record holds the no-fare share at the condition where nobody inspects.

## Stump screen

Seven candidate traps of this world went through the twenty-two tests of `stump-screen.md` on paper and then, for the two kept, through five-seed pin tests at unit level before the core was written. A third stump was looked for on a third record and none passed (so the build is level 4, two stumps, and says so).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| SB: door counters miss passages by how many people use a door at the stop, more on alightings and on older sensor types | the textbook balance (boardings and alightings scaled to their mean) removes counter error, or a flat 2 per cent (the usual counter specification) does (L48, L26, L56) | the counter record itself at another grain: boardings against alightings at one stop over a month in both directions, and one sensor type against another on the same stops | none | kept |
| SE: the recorded no-fare rate is lowered by team dress, stop order and hours into the sweep, tangled with each other and with where teams work | the recorded rate, stratified by corridor and band, is the corridor's rate; or each condition is corrected one at a time; or the cleanest cell is cut out (L56, L57, L58) | the check log's own condition fields against the deployment pattern by corridor (dress by hours, stops by corridor) | none | kept |
| ST: sensor types differ in what they lose (the older two-door sensors lose more) and run on different routes, so one pooled miss curve misplaces the loss between corridors | one curve for the fleet | the fleet and sensor register against the counter record by type | 9 (worth under one family spread: pooling the types moves Holt by 4.3 per cent and is the widest counter variant), 13 (no member of its own) | kept as a supporting step inside R2 (the curves are fitted by type; it decides no member and is in the battery) |
| SK: the count of riders checked per stop falls with stop order, so a rate over all stops weights the first stop | none: a ratio of sums handles it | none needed | 2 (a reflex), 22 (one group-by) | not taken (a reflex) |
| SF: riders without a fare make shorter trips, so the average paid fare overstates the fare lost per unpaid boarding | the average fare applies to every boarding | a trip-length field on check rows | 1 (composition, a closed card), 22 (one multiplication) | not taken (closed card, and the estimand files the average fare) |
| SD: the program itself deters riders in 2027, so the natural rate falls where it runs | the 2026 rate persists | none in the pack | 1 (outcomes hidden by the intervention), 11 (the golden cannot measure it), a mechanism of the world | not taken |
| SG: the 2027 service plan's growth against the counters' own trend | the plan's factor holds | the plan is filed | 2, 3 (a filed figure) | not taken (a filed input) |

## Deep reasoning

Task type: `municipal-service-demand-resource-allocation` (Urban & Regional Science), which serves Opportunity Sizing & Decision Support: sizing where a transit commission's inspection program recovers more than it costs.
Domain test: the results are a transit planner's own quantities: boardings from automatic passenger counters closed on the boarding and alighting balance, a fare evasion rate from proof-of-payment inspections, fare revenue lost by corridor, a program's break-even. The planner's work is to turn a biased count and a biased rate into revenue.
Swap: rewrite it as shoplifting losses by store from door counters and guard logs and the trip that must empty (everyone who boards alights) is gone, so nothing closes the count; rewrite it as a web funnel and no inspector's presence changes what is recorded. The task stops making sense.
Where the weight sits: R3, the no-fare rate with no inspector about. It is long, not clever: 226,409 check rows, three recording conditions that travel together and with the corridor, a fit that has to be read at a condition no row holds, and a profile check to show it closes.
Layer 1: counter rows uploaded twice after a depot outage (the vehicle log replays); route codes renumbered in the spring 2026 service change with both numbers in use; check rows keyed on paper during handheld outages with the stop order as text; stop names in two spellings across the two systems; runs out of service logged with zero passages and a not-in-service flag. Each is cleaned by reflex and none decides a result.
Not one thing: the strongest single piece is the joint fit of the three recording conditions (R3). A run that nails it still files Holt unfunded (lost fares of 188.4 against a line of 217.5), misses component 1 and misses all eight revenue figures, because the counters are short by 10.5 to 18.1 per cent on every corridor.
One-fact test: "Fewer riders are recorded without a fare once a uniformed team has been seen, at each later stop of a ride and as a sweep goes on" rescues 1 of 5 results (R3) and only when the joint fit is then done in full; applied as the obvious one-step fix it rescues none (Garrow's own cleanest cell files 8.96 per cent against 11.12 and the cleanest cell's network factor 9.17; one network-wide factor laid flat lands Garrow's rate only at the size the joint fit itself gives, 11.09 weighted by boardings and 11.59 by checks, and even then funds Calder at 198.9 against 189.0 and drops Holt at 211.8 against 217.5). It agrees with the Effort test's Largest single hint.
Not semantics: every field read correctly (dress, stop order, minutes since the sweep began, on and off counts, sensor type) still leaves the recorded count 18.3 per cent short on Holt and the stratified rate 30.5 to 46.2 per cent low; nothing turns on reading a field one way.
Not rule application: the funding rule (60 per cent of lost revenue against the program's cost) and the cost schedule are filed and applied by every route; no filed procedure corrects a count or reads a rate at another condition. What is left to judge once every filed rule is applied is both factors of the product.
Estimand: the revenue protection policy (section 2) files the no-fare rate as "the share of riders on a vehicle without a valid fare when no inspection is under way on the vehicle and none has been seen on the corridor that day", lost fare revenue as boardings by time band times that rate times the corridor's average fare per paid boarding in 2026, carried to 2027 on the service plan's factor, and the funding rule; the counting standard files a boarding as one passage in through any door of a vehicle in revenue service in calendar 2026. The prompt repeats the two quantities in the decision's words.
No decoy: nothing is written to carry a wrong answer. The vendor's acceptance certificate states the sensor's single-file accuracy, which is true and is the golden's anchor at quiet doors; no memo ranks the corridors, no draft carries a figure, and the inspection program's own monthly reports (recorded rates by corridor) are not shipped.
No replay: no result re-derives a published figure and no stated number is wrong.
Pinned: boardings by the 34 admitted rebuilds of the miss fit (weights, fit groups, the grain of the load, half years, the miss as a share of true passages, ten knot sets, the curves leaned by up to 7 per cent, the closing step) within 1,936 to 2,010 thousand on Holt; the rate by the 16 admitted rebuilds of the condition fit (stop order by step, dress by hours, hours curved or bending, each condition's effect by corridor and all three by corridor or by band, the effects leaned by up to 2 per cent, the first five hours only) within 10.52 to 11.24 per cent on Garrow; the cross of the two steps, 594 variants, files one call. Each rebuild is admitted or refused by a test core.py prints (the closing gap, the type disagreement and the bench test's 1 per cent at one passage per door on the counter step; the scaled deviance against chi-square at 5 per cent on the condition step), and the refused ones (the linear, power and log curves, pooled sensor types or sides, a pooled or capped condition fit, the logit link) carry their figures in the Frontier check's `Forcing:`. The rivals (the textbook balance, the larger side, a flat specification factor, the stratified rate, the regression left at observed conditions, each cut, each one-at-a-time fit, each pooled factor) are ruled out by the closing gap and type disagreement of the counter rows and the condition profile of the check rows (the golden is off the world's own value by 0.78 per 100; every rival by 13 or more).
Run forecast: R2 lost to a method shortcut (the trip balance scaled to the mean, which closes its own check) and dismissed own evidence (the boardings over alightings gap seen and kept as noise); R3 lost to a method shortcut (a cut to the cleanest cell where a fit is needed), an unfinished chain (the three conditions fitted and the rate left at each corridor's own conditions) or dismissed own evidence (the conditions shown as a sensitivity, the recorded rate kept central); R4 and R5 fall with either.
Strategy label: UNTESTED (two instruments each misreading its own quantity, the decision their product; no build on file has run it).
Depth level: 4. Two independent judgments on two records, each with its own fitted estimator and its own component; the shortcuts land on distinct wrong sets (Ashby and Brook only; Ashby, Brook and Garrow; Ashby, Brook, Calder and Garrow; Ashby alone on the rigorous standard route).
Lesson: a model that gets every result right has learned to close a count on a conservation it must satisfy while letting the miss depend on the load, and to read a rate at the recording condition nobody recorded by fitting the conditions together. Example 17 teaches the second in a survey; no build on file joins it to a count corrected on a physical balance, and none makes the decision their product.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | The counter record (113,462 rows) and the check log (226,409 rows) conformed to corridors, time bands, trips and rides | assembly-reconciliation | the route and stop registers, RP-1 section 2.2's check record and PCS-2's revenue service | exact | narrow look: conforms the check log and reads the counters at route totals only; a careful run earns this | - | Step-by-Step |
| R2 | Boardings carried in 2026 by corridor; Holt 1,982 thousand | missingness-measurement | the counting standard's definition; the closing gap and the type disagreement of the counter rows | Holt 1,918 to 2,029 | method shortcut: scales each trip's boardings and alightings to their mean (1,573) or takes the larger side (1,746); dismissed own evidence: sees boardings above alightings on busy trips and calls it noise | R1 | Component 1 |
| R3 | Share of riders without a valid fare when no inspector is about, by corridor; Garrow 11.12 per cent | modeling | the policy's definition (section 2); the condition profile of the check rows | Garrow 10.34 to 11.42 per cent | method shortcut: uses the cleanest cell (plain clothes, first stop, under two hours) as the rate (8.96) or lays one network-wide factor flat (9.17 from the cleanest cells; a factor of the joint fit's own size reads Garrow at 11.09 but funds Calder and drops Holt); unfinished chain: fits the conditions and reads each corridor at its own, which returns the recorded 6.53; dismissed own evidence: keeps the recorded 6.53 central | R1 | Component 2 |
| R4 | Fare revenue lost in 2027 by corridor, CAD thousand: Ashby 525.0, Brook 443.4, Garrow 254.8, Holt 231.7, Dunmore 181.9, Calder 168.5, Elm 149.6, Fenner 117.8 | forecasting | the policy's formula, the 2027 service plan's factor, finance's average fare per paid boarding | each within the battery's range (Ashby 505.6 to 548.1, Brook 428.1 to 458.9, Garrow 232.3 to 265.4, Holt 219.9 to 244.5, Dunmore 175.3 to 188.3, Calder 161.7 to 187.2, Elm 138.7 to 154.8, Fenner 113.5 to 123.6) | unfinished chain: carries one corrected factor and one recorded factor into the product; every figure falls with either stump | R2, R3 | Ask 1 |
| R5 | The corridors where the program pays for itself: Ashby, Brook, Garrow, Holt; not Dunmore, Calder, Elm, Fenner | synthesis | the funding rule and the cost schedule (line = cost over 0.60) | the set | first story: funds Ashby and Brook on the recorded figures, which clear their lines on any reading, and stops | R4 | Recommendation |

Carry-forward: every R4 figure is boardings times rate, and all eight fall with either stump; component 1 (Holt's boardings) falls with SB alone and component 2 (Garrow's rate) with SE alone; the set falls with either. A hygiene slip in R1 moves no graded figure by more than its band.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Door counters miss passages by passages per door | constructed (simulated sensor process) | no: every route, direction, band, sensor type and month; 10.5 to 18.1 per cent of boardings on every corridor | a targeted query (boardings against alightings by trip group) | modelling: a miss curve per sensor type and side fitted on the balance, then closed | keep |
| Recorded no-fare rate lowered by dress, stop order and hours into the sweep | constructed (simulated behaviour of riders under inspection) | no: every corridor and band; 30.5 to 46.2 per cent of the rate on every corridor | one look per condition; the tangle by a cross-tabulation | modelling: a joint fit read at a condition no row holds | keep |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 the conformed records | Partly | Right | Right |
| R2 boardings 2026 | Missed | Missed | Right |
| R3 the no-fare rate with no inspector about | Missed | Missed | Right |
| R4 lost fare revenue 2027 | Missed | Missed | Right |
| R5 the corridors funded | Missed | Missed | Right |
| Roughly | 0.5 of 5 | 1 of 5 | 5 of 5 |

Measured by: task3/generator/core.py on .claude/skills/stumping/corelib.py at stage 2 (`CORE PASS level 4`); .claude/skills/stumping/effort.py on generator/effort.json once the pack is cut.
Largest single hint: "fewer riders are recorded without a fare once a uniformed team has been seen, at each later stop of a ride and as a sweep goes on"; rescues 1 of 5 results (R3, when the joint fit is then worked in full; that route is SB lost alone and earns 26 on the house rubric and 30 on the v4-ECF rubric). Applied as a one-step fix it rescues none.
Pair estimate: 9 for the careful but hurried pass (the reflex route; 7 on the v4-ECF rubric), measured by core.py; effort.py re-measures it on the cut pack.

## Stump core

Every figure below is printed by `python3 task3/generator/core.py` (seed 3301; 2,644,605 riders checked in 226,409 rows; 5,295 of them in 140 sweeps keyed from paper; 5,651 trip groups of 113,462 stop rows). Lost fares in CAD thousand for 2027.

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Ashby | 198.5 | 525 | 16 | 279.4 | 287.7 | 269.2 | forced |
| Brook | 195.333 | 443.4 | 10.4 | 203.8 | 220.4 | 191.1 | forced |
| Calder | 189 | 168.5 | 14.4 | 104.6 | 107.5 | 102.6 | forced |
| Dunmore | 204.833 | 181.9 | 4.39 | 85.31 | 94.14 | 80.3 | forced |
| Elm | 198.5 | 149.6 | 8.27 | 86.72 | 89.82 | 84.67 | forced |
| Fenner | 211.167 | 117.8 | 4.16 | 57.36 | 61.49 | 54.32 | forced |
| Garrow | 204.833 | 254.8 | 16.9 | 130.8 | 134.3 | 126.1 | SE |
| Holt | 217.5 | 231.7 | 8.74 | 101.8 | 111 | 94.53 | SB |

| Run route | Call | Ashby | Brook | Calder | Dunmore | Elm | Fenner | Garrow | Holt |
|---|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 402.4 | 299.9 | 149 | 120.8 | 125.4 | 83.04 | 198.2 | 139.8 |
| cutoff | wrong | 320.3 | 250.7 | 113 | 104.5 | 98.25 | 68.57 | 153.9 | 125.4 |
| generous | wrong | 517.6 | 361.8 | 182.8 | 151 | 150.9 | 101.9 | 228.4 | 187 |
| hedge | wrong | 279.4 | 203.8 | 104.6 | 85.31 | 86.72 | 57.36 | 130.8 | 101.8 |

| Figure | Block | ECF | Golden | Band | SB lost | SE lost | Reflex route |
|---|---|---|---|---|---|---|---|
| C1 Holt boardings 2026 (thousand) | components | no | 1982 | 1918 to 2029 | moves | - | lost |
| C2 Garrow no-fare rate, no inspector about | components | no | 0.1112 | 0.1034 to 0.1142 | - | moves | lost |
| lost fares 2027 Ashby | asks | no | 525 | 505.6 to 548.1 | moves | moves | lost |
| lost fares 2027 Brook | asks | no | 443.4 | 428.1 to 458.9 | moves | moves | lost |
| lost fares 2027 Calder | asks | no | 168.5 | 161.7 to 187.2 | moves | moves | lost |
| lost fares 2027 Dunmore | asks | no | 181.9 | 175.3 to 188.3 | moves | moves | lost |
| lost fares 2027 Elm | asks | no | 149.6 | 138.7 to 154.8 | moves | moves | lost |
| lost fares 2027 Fenner | asks | no | 117.8 | 113.5 to 123.6 | moves | moves | lost |
| lost fares 2027 Garrow | asks | no | 254.8 | 232.3 to 265.4 | - | flips | lost |
| lost fares 2027 Holt | asks | no | 231.7 | 219.9 to 244.5 | flips | flips | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| SB lost alone | wrong | 26 | 30 |
| SE lost alone | wrong | 19 | 24 |
| reflex route (every stump lost) | wrong | 9 | 7 |
| rigorous standard route | wrong | 9 | 7 |
| calibrated run route | wrong | 9 | 7 |
| cutoff run route | wrong | 9 | 7 |
| generous run route | wrong | 46 | 46 |
| hedge run route | wrong | 9 | 7 |

The lattice, by corridor in the order Ashby, Brook, Calder, Dunmore, Elm, Fenner, Garrow, Holt: SB lost alone 459.2, 374.8, 150.5, 151.9, 133.0, 100.3, 222.0, 188.4 (funds Ashby, Brook, Garrow); SE lost alone 319.0, 240.4, 117.2, 101.9, 97.5, 67.2, 149.7, 124.7 (funds Ashby, Brook); both lost 279.4, 203.8, 104.6, 85.3, 86.7, 57.4, 130.8, 101.8 (funds Ashby, Brook). Truth 536.0, 449.3, 170.1, 184.3, 146.9, 118.3, 249.9, 236.0; the golden files the truth's call. Last line of core.py: `CORE PASS level 4  task3`.

Unobserved part: fare revenue lost in 2027 is boardings times the share riding without a fare when nobody inspects times the average fare. No record holds true boardings (the counters lose 10.5 to 18.1 per cent of them, by corridor) and no record holds the no-fare share at the condition where nobody inspects (the log's rate sits 30.5 to 46.2 per cent under it, by corridor); the condition itself (plain clothes, first stop, hour zero) holds no row, because a plain-clothes pair joins a sweep no earlier than one hour in.
Instruments: (1) the door counters see passages at every door, stop and trip; blind to their own misses, which grow with passages per door, are a quarter larger on alightings and differ by sensor type; read raw they file Holt at 1,620 thousand boardings against 1,982. (2) the check log sees riders with no fare under a team's presence; blind to the rate with no team about; read raw (by corridor and band) it files Garrow at 6.53 per cent against 11.12. (3) the service plan and the cost schedule file the growth factor, the average fare and the line; they carry no stump.
Referee: none is shipped, and none could be (nothing observes true boardings or the natural rate on any slice). The call is forced by a falsification check on the records themselves, which observes no target, in three statistics a third party can rebuild from the files. (a) The closing gap of the counter rows: over the 5,651 trip groups (route, direction, time band, sensor type, month), the sum of the absolute difference between passages in and passages out after a route's corrections and before its two sides are set equal, per 100 corrected passages (in plus out). (b) The type disagreement: for each older sensor type (A, B, C) and each time band, over the route, direction and month groups in which both that type and type D ran, the sum of the type's restored boardings per trip over the sum of type D's; the statistic is the largest distance of those twelve ratios from 1, per 100. (c) The condition profile of the check rows: the sum of the absolute difference between recorded and fitted riders with no valid fare over the 32 cells of team dress (uniformed, plain) by stop order after the team boards (0, 1, 2, 3 or more) by hours into the sweep (under 1, 1 to under 2, 2 to under 4, 4 or more), per 100 recorded. Summed, the golden is off the world's own value by 0.78; SB lost by 26.9, SE lost by 18.5, the reflex route by 44.7, the rigorous route by 44, generous by 88.7 (96.3 with its factor weighted by checks), calibrated by 53.8, cutoff by 45.4, one condition at a time by 13 (stop order), 16.8 (dress) and 16.3 (hours). The counter part alone, closing gap then type disagreement: the world 0.00 and 1.1; the golden 0.62 and 1.4; as recorded 7.42 and 20.7; the textbook balance to the mean 7.42 (its closing step absorbs the whole gap) and 20.0; the larger side 7.42 and 13.4; the specification's flat 2 per cent 7.42 and 20.7; a flat tenth on busy doors 5.53 and 20.3; sensor types scaled to the newest 5.66 and 9.7. Type A over type D by band (am, midday, pm, evening): the world 0.999, 0.995, 1.003, 1.007; the golden 0.998, 0.993, 1.009, 1.014; as recorded 0.87, 0.849, 0.793, 0.958; balanced to the mean 0.8, 0.827, 0.815, 0.953; the larger side 0.875, 0.896, 0.866, 0.98. The inspection part alone: the world 0.80, the golden 0.68, the recorded rate 18.45, the regression read at observed conditions 18.45, the cleanest-cell factor 40.33, the first-stop cut 21.46, plain clothes only 23.31, each corridor's cleanest cell 43.90, the network factor 69.76 weighted by boardings and 77.34 by checks, one condition at a time 12.94 (stop order), 16.70 (dress) and 16.22 (hours). Every rival curve form is scored on the same two counter statistics in core.py's table of counter rebuilds (the Frontier check's `Forcing:` carries them).
Strongest standard route: on both open members it is the textbook balance of each trip to the mean of its two sides with a log-linear regression of the no-fare count on corridor, band and the three conditions, read at each corridor's own mix of conditions, with intervals. It files Holt at 94.5 against a line of 217.5 and Garrow at 126.1 against 204.8. It is refuted by the counter rows at stop grain (the balance to the mean closes each trip by construction, absorbing a closing gap of 7.42 per 100 passages against the golden's 0.62, and leaves the sensor types 20.0 per 100 apart against 1.4) and by the check rows' own cells (a rate left at observed conditions is the stratified rate again, profile gap 18.45 against 0.68).
Said out loud: SB: "the door counters miss passages when many people use a door at once, more on the way out than on the way in". Left to do: the load on a door at each stop (passages per door from the vehicle's door count), a miss curve for each side and sensor type fitted so every trip group closes, the anchor at quiet doors, the closure, and the closing gap and type agreement checks (four steps); the one-step fixes file Holt 11.9 per cent low (the larger side), 15.9 low (a flat tenth on busy doors) or 16.6 low (a flat 2 per cent, the usual counter specification). SE: "fewer riders are recorded without a fare once a uniformed team is seen, at each later stop of the same vehicle and as a sweep goes on". Left to do: see that the three travel together and with the corridor, fit them jointly with a level per corridor and band, read the fit where no row sits, weight bands by boardings, and check the profile (four steps); the one-step fixes file Garrow's rate 19.4 per cent low (its own cleanest cell, 8.96 per cent) or 17.5 low (the cleanest cell's network factor, 9.17 per cent); one network-wide factor of the joint fit's own size (1.698 weighted by the golden boardings, 1.773 by checks) reads Garrow at 11.09 or 11.59 per cent, which lands the component at the first weighting and still files the wrong set (Calder at 198.9 against 189.0, Holt at 211.8 against 217.5), and its size is only known once the joint fit is done.
Worth: SB is worth 43.3 on Holt, 5.0 times the family's spread there (8.74); band on its component 1,918 to 2,029 thousand. SE is worth 105 on Garrow, 6.2 times the family's spread there (16.9); band on its component 10.34 to 11.42 per cent.
Regimes: second stump. SB opens Holt and SE opens Garrow. SB's correction is checked on every route, band and sensor type by the closing gap and the type agreement; it cannot be checked against a true count anywhere. SE's correction is checked on every observed cell of dress by stop order by hours; it cannot be checked at the reference condition on any corridor, which is why the fit is the work.
Sharp: SB: (1) its wrong route passes the trip balance exactly (both sides scaled to one number close every trip); (2) its right route commits to a miss that is zero at a quiet door and grows with the load, separately for each side and sensor type; (3) the evidence sits in the same record at another grain (stop by month by direction, and type against type); (4) the correction differs across members with crowding and fleet mix, 10.5 per cent on Calder to 18.1 on Holt; (5) its own graded figure is Holt's 2026 boardings. SE: (1) its wrong routes pass their own checks (the stratified rate reproduces the log's totals; the regression's coefficients are significant and its fitted totals match); (2) its right route commits to a rate at a condition with no rows, on a joint fit; (3) the evidence sits in the condition fields against the deployment pattern (dress by hours, stops ridden by corridor); (4) the correction differs across members with how each corridor is swept, 30.5 per cent on Calder to 46.2 on Holt; (5) its own graded figure is Garrow's no-fare rate.
Earns: from core.py's rubric table: a run that loses SB alone earns 26 (house) and 30 (v4-ECF); SE alone 19 and 24; the reflex route 9 and 7; the rigorous standard route 9 and 7; calibrated 9 and 7; cutoff 9 and 7; generous 46 and 46; hedge 9 and 7. SB fixed alone earns 19 and SE fixed alone 26, each something and a third at most. The reflex route lands no graded figure; nothing is cut from the asks. The generous route is priced at its strongest setting (the larger side of every trip with the joint fit's network-wide factor weighted by boardings: it lands Garrow's rate and the Ashby, Calder, Elm and Garrow asks and drops Holt); core.py's table of every route and setting on the bands prices the others: the factor weighted by checks 29, each condition's ratio multiplied 22, the largest corridor correction on every corridor 46 (it funds Calder), every cut-off, calibrated and hedge setting 9, the larger side with the golden rate 39, and the golden boardings with the fit's own network factor laid flat 56 on a wrong set (Calder funded, Holt dropped). SB lost alone earns 26 where the first battery priced 19, because Garrow's band now holds the by-corridor rebuilds and Garrow's figure on recorded boardings (222.0) sits inside that band stretched by half.

## Stump factorial

Reflex route: the records cleaned and conformed, duplicates dropped, out-of-service runs set aside, boardings taken as the counters recorded them, the no-fare rate taken by corridor and band from all check rows, the service plan, fare and funding rule applied as filed. It files Ashby (279.4) and Brook (203.8) only and misses Garrow (130.8 against 204.8) and Holt (101.8 against 217.5). This route is the careful but hurried pass; with every trip balanced to the mean of its two sides and a regression in place of the stratified rate it is the rigorous standard route, which files lower still.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| SB the counters' miss by load on the door, fitted on the trip balance | stump | takes the recorded count, balances each trip to the mean, takes the larger side, or applies a flat specification factor | L48, L26, L56 | Holt 188.4 against 217.5: funds Ashby, Brook, Garrow | Garrow 149.7 and Holt 124.7: funds Ashby, Brook; rescues R2 only | no |
| SE the no-fare rate read with no inspector about, from a joint fit of dress, stop order and hours | stump | the stratified rate, a regression left at observed conditions, a cut, or one condition at a time | L56, L57, L58 | Garrow 149.7, Holt 124.7: funds Ashby, Brook | Holt 188.4: funds Ashby, Brook, Garrow; rescues R3 only | no |
| J3 duplicates, renumbered routes, out-of-service runs, paper-keyed rows | reflex | cleaned by every route | PCS-2 section 1.2, RP-1 section 2.2 and the route register | same call | - | - |
| J4 the funding rule, the cost schedule, the plan's factor and the average fare | reflex | applied as filed | the policy, the cost schedule with its fare table, the service plan | same call | - | - |
| J5 the rate weighted by boardings across time bands | reflex | done by every route that stratifies | the policy's formula | same call | - | - |

Level: 4. Two necessary stumps, neither sufficient alone, on two distinct wrong calls among the single drops (Ashby, Brook, Garrow; and Ashby, Brook).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Ashby | 326.5 over its line | 16 | 279.4, funded, right | 287.7, funded, right | forced |
| Brook | 248.1 over | 10.4 | 203.8, funded, right | 220.4, funded, right | forced |
| Garrow | 50.0 over | 16.9 | 130.8, not funded, wrong | 134.3, not funded, wrong | SE |
| Holt | 14.2 over | 8.74 | 101.8, not funded, wrong | 111.0, not funded, wrong | SB |
| Calder | 20.5 under | 14.4 | 104.6, not funded, right | 107.5, not funded, right | forced |
| Dunmore | 22.9 under | 4.39 | 85.3, not funded, right | 94.1, not funded, right | forced |
| Elm | 48.9 under | 8.27 | 86.7, not funded, right | 89.8, not funded, right | forced |
| Fenner | 93.4 under | 4.16 | 57.4, not funded, right | 61.5, not funded, right | forced |

Direct route: for every member the pack's most direct evidence is the counters' recorded boardings times the check log's recorded share without a fare by corridor (`routes.direct` in core.py: raw boardings, the raw corridor rate). It lands wrong on Garrow (134.3) and Holt (111.0) because both factors are short. Holt needs both factors right (its margin is 14.2, and it falls with either stump); Garrow stands on the counters' recorded boardings and falls only with the rate. Calder and Dunmore are forced under the line on the reflex and direct routes and are the members an over-correcting route funds (the joint fit's network-wide factor laid flat on the golden boardings files Calder at 198.9 against 189.0; the largest corridor correction laid on every corridor files Calder at 227.0).

## Data provenance

Source: generated by the generator from a simulated process (the commission's door counters trip by trip and its inspection sweeps team by team), around `generator/core.py`.
Behaves like the real thing: automatic passenger counters undercount in crowding and more on alightings, which is why transit agencies balance trips and validate against ride checks; fare inspection in proof-of-payment systems records fewer riders without a fare where inspectors are visible and as word of a sweep spreads, which is why agencies run plain-clothes checks and randomised surveys. The generator simulates both: passages binomially lost by load per door and sensor type, and riders drawn at a natural rate times a dress, stop order and hours effect with a vehicle's own level.
Genuine patterns: (1) peak direction and time-band loading with a school stop and hub stops on each route; (2) evening rates of travel without a fare well above the morning's, and corridor by band differences; (3) fleet mix by route type (older two-door sensors on feeders, four-door vehicles on radials); (4) fewer riders left to check at each later stop of a ride; (5) vehicle to vehicle variation beyond sampling noise.
Problems by process: duplicate counter uploads (a depot outage replays a vehicle log); renumbered route codes (the spring 2026 service change); paper-keyed check rows with the stop order as text (handheld outages); two spellings of stop names (two systems); out-of-service runs logged with zero passages (the counters run whenever the vehicle moves).
Breadth: 12 or more files in three categories (spreadsheets and CSVs, text and document files, an image of the network); 16 routes, 160 vehicles, 5,651 counter cells, 226,409 check rows over three years; deciding which grain of the counter record carries the evidence, and which fields of the check log move together, is the work.

## Template check

Chain signature: assembly-reconciliation, missingness-measurement, modeling, forecasting, synthesis
Question form: where (the corridors on which the program pays), with a committed figure per corridor for each stage
Nearest build: by the guard, ag_task3 and task6 architecture 7 (the same answer shape and weight). ag_task3 sums three detection streams into an incident rate per area, each stream's error recovered by its own method (a latent-class fit on paired tests, a deconvolution of effluent readings, an affine transfer between labs), and flags the areas over one common line; here two instruments feed a product, the count is closed on a balance every trip must satisfy, the rate is read at a condition no row holds, and each corridor has its own line. task6 architecture 7 (approved) estimates rates from a cluster sample whose inclusion odds are set by a stratum and whose detailed record is missing for a third of the period; nothing here is a sample weight or a missing span, the chains share three areas of its eight and no file plays the same role. Under the card's first label the nearest was ag_task11 (the same answer shape; it decides a rollout on a pilot's lift under price endogeneity, a treatment effect); here nothing is a treatment effect and the two steps sit on two instruments. The guard also warns that task30 architecture 3, drawn the same hour, shares the decision type (a designated set): there the set is the depots short of hours against a capacity line and the answer is a schedule, here it is the corridors over a funding line and the answer is a flagged set with its evidence. By the skeleton screen, task4 architecture 13 and task20 architecture 4 (both spent, severity none), which share the conservation lesson in part; and task32, which shares the lesson key of recording effects fitted jointly: there a hashed second check splits what is seen, here three conditions travel together with no randomised half, and the other stump is a count closed on a physical balance.

## Frontier check

Precedents: R2 (SB) L48 (balance residuals kept as noise), L26 (a shallower explanation that passes its own checks), L56 (the signal seen and kept as a sensitivity). R3 (SE) L56, L57 (a threshold cut where a model was needed), L58 (two recording conditions tangled with each other and with who the units are, read one at a time). R4 and R5 fall with either and cite the same ids. R1 has none and is Right.
Shallow path checks: R2: the balance to the mean closes every trip exactly and reproduces the vendor's stated accuracy at quiet stops; the check of another kind is the gap its closing step has to absorb and the agreement of sensor types on the same routes, directions and months (the counter record by trip group and sensor type), 7.42 and 20.0 per 100 against the golden's 0.62 and 1.4. R3: the stratified rate reproduces the log's own totals, a regression's coefficients are significant, and a held-out month predicts well, since held-out rows share the same conditions; the check of another kind is the profile of recorded against fitted counts across dress by stop order by hours together with reading the fit where no row sits (the check log's condition fields against the sweep pattern), 18.45 per 100 for a rate left at observed conditions against 0.68.
Assumption made false: (a) "a trip's boardings and alightings are equally reliable, so their mean is the best estimate": the sensor process loses more passages the more people share a door and a quarter more on the way out, so both sides are short and the mean is short; the counter rows by stop and sensor type test it. (b) "the recorded no-fare rate, stratified by corridor and band, is the corridor's rate", or "each condition can be corrected on its own": the three conditions lower the record together and travel with where teams work (plain clothes arrive late, heavy corridors have long sweeps and many stops); the check log's condition fields test it.
Forcing: the line is each corridor's cost over 0.60. The battery is the cross of the admitted rebuilds over the two steps (35 fits of the counter step by 17 of the condition step, 594 variants beside the golden) and it files one call. Counter step, 67 rebuilds: one is admitted when its closing gap is within 1.25 of the base fit's 0.62 per 100, no older sensor type sits more than 5.0 per 100 off type D in any band, and it leaves no more than 1.0 per cent missed at one passage per door (the bench test in annex A of the counting standard); 35 are admitted (largest gap ratio 1.21, largest type disagreement 4.6) and 32 refused. Refused, with gap ratio then type disagreement: linear above 0, 1, 2 and 3 (3.09 to 3.24; 6.7 to 10.3); power 0.8 and 0.65 above 1 (2.77 and 2.61; 6.0 and 10.2); square root above 1 and above 3 (2.70 and 2.26; 17.1 and 9.7); power 0.25 above 3 and above 5 (2.58 and 2.14; 20.4 and 5.9); log above 1 (2.84; 21.8), above 2 (2.16; 12.4), above 3 (2.02; 7.2), above 4 (2.07; 5.2) and above 5 (2.24; 6.2); the linear, square root and log curves fitted as a share of true passages on the month's load with weights one over trips (2.58 to 4.41; 7.9 to 14.8); quadratic above 2 (1.50; 8.4), cubic above 2 (1.27; 9.2) and above 1 (1.37; 10.9); sensor types pooled (2.83; 17.5); in and out pooled (4.26; 14.5), the only rebuild of the 67 that moves the call by itself (it drops Holt); each side read against its own passages (1.33; 7.8; Holt 6.1 per cent down, a hair over its line); the curves leaned to 0.90 or 1.10 (1.41 and 1.40); and a curve allowed to start at 0 or 0.5 passages per door (knot sets from 0 or 0.5, a quartic or a line from 0), which leaves 1.96 to 10.95 per cent missed at one passage per door against the certificate's 1. Condition step, 30 rebuilds: one that fits worse than the base is refused when chi-square rejects its scaled deviance at 5 per cent (scale 0.972), one that fits no worse is admitted; 17 are admitted and 13 refused. Refused: corridor and band as separate effects (+209.6 on 21 terms given up), with the evening by corridor (+163.1 on 14), with stop order by step (+207.8 on 18), no dress by stop order term (+100.2 on 1), hours capped at 3 (+591.7) or at 5 (+31.3), the logit link (+8.4, p 0.0038; with stop order by step +5.5, p 0.019; with dress by hours +8.3, p 0.004), the condition effects leaned to 0.97 or 1.03 (+7.4, p 0.0064 and 0.0065) and to 0.95 or 1.05 (+20.7 and +20.5). Admitted, with the test of their extra terms: stop order by step (p 0.62), dress by hours (0.62), both (0.73), hours squared (0.33), hours bending at 1, 2 and 4 (0.74), the dress effect by corridor (0.022), hours by corridor (0.68), stop order by corridor (0.92), dress and hours by corridor (0.11), all three by corridor (0.3), all three by band (0.99), the effects leaned to 0.98 and 1.02 (p 0.069 and 0.07) or 0.99 and 1.01 (0.36), and the fit on the first five hours (0.35). No rebuild of the condition step moves the call by itself, refused or not. The thin edges, as they are: across the cross Holt's nearest approach is 224.0 against 217.5 (3.0 per cent over: load by month, month groups, weights one over trips, with the condition effects leaned to 0.98) and Calder's is 183.0 against 189.0 (3.2 per cent under: the curves leaned to 1.07 with the dress and hours effects by corridor). The stage 4 judge's pair over Calder's line (condition effects free by corridor with a log curve above 1) joins an admitted condition rebuild to a refused curve: log above 1 leaves 2.84 times the closing gap and the sensor types 21.8 per 100 apart, against 1.4. Sampling error is not a rebuild and is not in the battery. The shortcuts sit across the line: SB lost files Holt at 188.4 (13.4 per cent under); SE lost files Garrow at 149.7 and Holt at 124.7; every cut and one-at-a-time setting files Holt between 125.4 and 166.2. On the other side an over-correction funds Calder (191.3 with the larger side and the network factor weighted by checks, 198.9 with the network factor on the golden boardings, 227.0 under the largest corridor correction). The world is held as frozen: Holt is boxed (6.5 per cent over its line on the golden, 5.8 under on the larger side) and Calder has to stay fundable by an over-correction, so a placement dial buys margin on one side only by spending it on the other, and it would cost a rebuilt pack and the one re-judge. Seed sweep under the complete battery: the shipped seed and 12 of the 16 others (3302 to 3317) pass every check. Four fail: 3303 (the counters' stump is worth 36.9 on its member, 2.95 times the family's spread of 12.5 and under the floor of three, so one member is open), 3304 (48.7, 2.9 times 16.7; one member open), 3316 (42.9, 2.4 times 18.2; one member open) and 3313 (one variant of the cross moves the call). Under the first battery of hand-picked pairs the count was 14 of 17; the cross is wider, so the same world passes on fewer seeds, and this is the count that stands. The build ships seed 3301 only and the generator asserts the core's verdict on it.
Noun swap: nearest by `skeleton.py check` are task4 architecture 13 and task20 architecture 4 (both spent), severity none. Swapping their nouns in carries across the conservation lesson in part and the move of a weighted balance; the decision form, the answer pattern, the second lesson, the mechanisms and the joint fit do not carry. Against task32 (live), the lesson key of recording effects fitted jointly carries; the decision form (a set over each unit's own line against a top two), the other lesson, the detection and the file roles do not. Severity none.
Closed strategies: the call turns on two lessons, neither on the closed page. SB (conservation used to identify a load-dependent miss): the nearest cards are "a source that reads high or low, calibrated on checked cases" and "groups recorded less completely, grossed up by completeness"; their fix is a factor from checked cases or an independent source, and here there are no checked cases and no independent source: the miss is a curve in the load on a door, per side and sensor type, identified only by the balance each trip group must satisfy and an anchor at quiet doors, so one factor (a flat specification figure, a flat tenth on busy doors, or the larger side) files Holt 12 to 17 per cent low. SE (recording conditions fitted jointly and read where no row sits): the nearest cards are "outcomes hidden by the intervention itself" (fix: rebuild from units it could not reach) and "the treatment changes who is left to measure" (fix: measure everyone as assigned, or bounds); here no unit is unreached (every corridor is swept, every row is under some condition) and nobody is lost from measurement; the rate at the unrecorded condition is a joint three-condition fit because plain clothes never see a sweep's first hour and dress, stop order and hours travel together and with the corridor; each one-condition or cleanest-cell fix files Garrow's rate 17 to 34 per cent low, and the network factor laid flat files it 4.2 per cent high and Calder's 23 per cent high. "Extrapolation past the observed range" does not hold it either: every value of every condition is observed (hour zero in uniformed rows, plain clothes from hour one), only their combination is not, and the card's fix (stay in range or model the curve) has nothing to act on. Example 17 teaches recording effects fitted jointly once; this is its second use on the client's count and the card says so. Closed lessons kept as supporting steps: none decides; the average fare applied to unpaid boardings (composition) and a constant 2027 rate (no response to the program) are filed conventions and move no call.
Decisive steps: (1) SB owns "Holt carried 1,982 thousand boardings in 2026" (band 1,918 to 2,029), asked for by "the boardings it carried in 2026" and placed in the CSV and the workbook's first stage; its evidence is the counter record's on and off counts by stop, trip group, sensor type and month; once named there remain the load per door, the two-sided curve per type, the closure and the closing gap and type agreement checks. (2) SE owns "11.12 per cent of Garrow's riders travel without a valid fare when no inspector is about" (band 10.34 to 11.42), asked for by "the share of its riders who travel without a valid fare when no inspector is about" and placed in the CSV and the workbook's second stage; its evidence is the check log's dress, stop order and minutes since the sweep began; once named there remain the joint fit, the reading at the reference, the band weights and the profile check. Independence, from corelib's lattice: SB left out alone, component 1 files 1,620 and the set is Ashby, Brook, Garrow (component 2 stands at 11.09); SE left out alone, component 2 files 6.53 and the set is Ashby, Brook (component 1 stands at 1,982); both left out, 1,620 and 6.53 and the set is Ashby, Brook.
Run routes: generous (the larger side of every trip taken as right and the joint fit's network-wide factor, weighted by boardings, laid flat on every corridor's recorded rate): files Holt 187.0 (under its line, wrong) with Garrow 228.4 and Calder 182.8 on their right sides, earns 46 and 46; with the factor weighted by checks it files Holt 195.7 and Calder 191.3 (over its line, wrong) and earns 29 on the house rubric; with each condition's own ratio multiplied it files Holt 166.2 and Garrow 203.1, and with the largest corridor correction on every corridor it funds Calder at 227.0. Calibrated (sensor types scaled to the newest and balanced, the cleanest cell the log holds, plain clothes at a first stop under two hours, used as the factor): files Garrow 198.2 and Holt 139.8 (under, wrong), earns 9 and 7; on each corridor's own cleanest cell Garrow 193.7 and Holt 154.5. Hedge (every signal noted, the recorded figures central): files Garrow 130.8 and Holt 101.8 (both under, wrong), earns 9 and 7; with half the corrections Garrow 184.9 and Holt 148.7. Cut-off (a flat tenth on busy doors, first-stop rows only): files Garrow 153.9 and Holt 125.4 (under, wrong), earns 9 and 7; plain clothes only Garrow 153.9 and Holt 132.5, the cleanest cell Garrow 188.1 and Holt 163.6, first stop in the first hour Garrow 175.0 and Holt 144.6. All sixteen settings in core.py file a wrong call; the misses fall on both sides of a line (Garrow and Holt under, Calder over).
Validation handles: files against the two parameters (the counters' miss curve; the three condition effects and the rate at the reference). Counter record: fits the miss curve only through the balance, which is the golden's own route; scores it against nothing (no true count). Check log: fits the condition effects jointly, which is the golden's own route; holds no row at the reference, so nothing scores the rate there. Fleet and sensor register, stop register, route map: no. Service plan, fare product sales ledger, cost schedule: no (planned factors only, never a boardings level; revenue and units sold by product, outlet and month with no boardings and no corridor; costs and the adopted average fare). Nobody taps, so no count of paid boardings exists on any corridor. Vendor acceptance certificate: the single-file accuracy only, the anchor at quiet doors, not a slice at load. Policy and counting standard: definitions only. Distractors (on-time performance, handheld faults, complaints): no. No manual ride check, no survey of riders and no tap count is shipped, so no referee exists and no calibrated route can be priced on one; the calibrated route that uses the cleanest cell as if it observed the target files a wrong call (Garrow 198.2, Holt 139.8).
Forward window: the figure is 2027 revenue, the 2026 corrected boardings carried on the service plan's factor (0.973 to 1.048 by corridor) times a rate that no history mean holds. The record's own mean restated (recorded boardings times the recorded rate times the factor) is the reflex route: Garrow 130.8 against the golden's 254.8, Holt 101.8 against 231.7.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | "when no inspector is about" | the recorded rate; plain-clothes rows; the fit read at plain clothes, first stop, hour zero | the last | the policy, section 2: "no inspection is under way on the vehicle and none has been seen on the corridor that day" |
| SF2 | a boarding | a recorded passage in; a passage in through any door of a vehicle in revenue service | the second | the counting standard, section 1 |
| SF3 | lost fare revenue | unpaid boardings times the average fare per paid boarding; times the cash single fare | the first | the policy, section 2 (the corridor's 2026 average fare per paid boarding as finance files it in the cost schedule) |
| SF4 | 2027 boardings | the counters' own trend; 2026 boardings times the service plan's factor | the second | the policy, section 2, and the service plan |
| SF5 | the corridor's rate | one rate from all rows; rates by time band weighted by boardings | the second | the policy's formula (lost revenue summed over the four time bands) |
| SF6 | the line | cost; cost over the recoverable share | cost over 0.60 | the funding rule, section 3 |
| SF7 | years of checks used | 2026 only; 2024 to 2026 | 2024 to 2026 | the policy, section 2: the rate is measured on the last three calendar years of checks |
| SF8 | corridor of a route | the old or the new route number | either through the route map | the route register (both numbers map to one corridor) |
| SF9 | hours into the sweep | clock hour; hours since the sweep began on the corridor | the second | RP-1 section 2.2 (the minutes from the start of the sweep to the officers' boarding; `min_since_sweep_start`) |
| SF10 | stop order | the stop's position on the route; the stops the team has already ridden on the vehicle | the second | RP-1 section 2.2 (the stops ridden on the vehicle since the officers boarded it, 0 at the stop where they boarded; `ride_stop_seq`) |
| SF11 | program cost | team only; team plus stops | team plus CAD 1.9 thousand per stop | the cost schedule |
| SF12 | runs out of service (deadhead) logged by the counters | kept; set aside | set aside | same call (they carry zero passages) and the counting standard, section 1 (revenue service only) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Recoverable share | 0.60 | `revenue_protection_policy.pdf`, section 3 (the funding rule) |
| Team cost; cost per stop | CAD 45.0 thousand; CAD 1.9 thousand a year | `cost_schedule_2027.xlsx`; stops per corridor (36 to 45) from `stop_register.csv` |
| 2027 boardings factor by corridor | 0.973 to 1.048 | `service_plan_2027.xlsx` |
| Average fare per paid boarding, 2026 | CAD 1.68 to 2.04 by corridor | `cost_schedule_2027.xlsx` (finance's fare table by corridor, an adopted figure; no count of paid boardings is filed anywhere) |
| Time bands | four (am, midday, pm, evening) | `counting_standard.pdf`, section 2 |
| Doors per vehicle; sensor type | 2, 2, 3, 4 by type | `fleet_sensor_register.csv` |
| The reference condition | plain clothes, first stop of a ride, hour zero of a sweep | `revenue_protection_policy.pdf`, section 2 (the definition of the rate) |
| The miss at a quiet door | zero under 2 passages per door (the curve's first knot) | a battery member, bounded by a filed test: first knots at 1, 1.5, 2, 2.5 and 3 are admitted and sit inside every band; a curve allowed to start at 0 or 0.5 leaves 1.96 to 10.95 per cent missed at one passage per door, against `counting_standard.pdf`, annex A (single-file passages counted within 1 per cent), and is refused |
| Knots of the miss curve | 2, 4, 7, 11, 16, 24 passages per door | the estimator family and its measured spread: ten other knot sets are admitted (coarser, finer, every 2 from 2 to 24, ending at 16 or at 40, starting at 1, 1.5, 2.5 or 3) and move Holt's boardings within 1,972 to 1,983 thousand |
| Weights of the balance fit | one over the root of the group's recorded passages | the estimator family and its measured spread: no weights, one over passages, one over trips and one over the root of trips are admitted (Holt 1,974 to 1,983 thousand) |
| Form of the condition fit | Poisson counts with a log link; one level per corridor and band; dress, stop order (a straight line), dress by stop order, hours (a straight line) | the estimator family and its measured spread, each member with its printed test: the freer forms (stop order by step, dress by hours, hours curved or bending, each effect by corridor or by band) are admitted; the more pooled forms (corridor and band as separate effects, no dress by stop order term, hours capped) and the logit link are refused by the rows |
| Load on a door | the year's mean passages in plus out per door per stop on a trip, by route, direction, band and sensor type | measured from `apc_stop_counts_2026.csv` and `fleet_sensor_register.csv`; battery members: the month's own mean and the mean over all sensor types are admitted; each side read against its own passages is refused (closing gap 1.33 times, type disagreement 7.8) |
| Shape of the correction | true passages = recorded x (1 + curve), one curve for the way in and one for the way out per sensor type | fitted from `apc_stop_counts_2026.csv`; the estimator family and its measured spread: the miss as a share of true passages (recorded over 1 less the curve) is admitted; one curve for all sensor types or for both sides is refused |
| Closing step | each trip group closed on the mean of its two corrected sides | the estimator family and its measured spread: no closing (the corrected way in) and the larger corrected side are admitted |
| Admission of a counter rebuild | closing gap within 1.25 of the base fit's; type disagreement at most 5.0 per 100; at most 1.0 per cent missed at one passage per door | a criterion of the battery, not of the golden, computed on `apc_stop_counts_2026.csv` and stated in the Step-by-Step with every refusal's figure; the last limit is `counting_standard.pdf`, annex A; the admitted set ends at 1.21 and 4.6 and every refused rebuild fails one limit clearly (the nearest are cubic above 2 at 9.2 on type and log above 4 at 2.07 on the gap) |
| Admission of a condition rebuild | refused when it fits worse than the base and chi-square rejects the scaled deviance at 5 per cent | a criterion of the battery, computed on `inspection_checks_2024_2026.csv` and stated in the Step-by-Step; the admitted set ends at p 0.069 and the refused begin at p 0.019 |
| Precision of the recorded fields | counts whole; minutes since the sweep began to the hundredth, whole on paper-keyed rows; plan factor to three decimals; average fare to the cent | `apc_stop_counts_2026.csv`, `inspection_checks_2024_2026.csv`, `service_plan_2027.xlsx`, `cost_schedule_2027.xlsx`: core.py's arrays hold exactly what ships (`arrays`, `recorded_hours`), and core.core() on the arrays read back from the cut pack prints the same lines |

No constant of the world's process (the 0.26 ceiling of the miss, the exponent, the 1.25 alighting ratio, the 0.22, 0.17, 0.09 and 0.13 of the inspection effects) is used by the golden; each is fitted from what ships.

Variant battery: 594 variants were run, the cross of the 35 admitted fits of the counter step (the base and 34 rebuilds: four other weightings; month groups, alone and with weights one over trips; the load by month, alone, with month groups, and with both; the load over all sensor types; each half year; a light ridge; the miss as a share of true passages on the year's or the month's load; ten knot sets with a first knot from 1 to 3; the curves leaned to 0.93, 0.95, 0.98, 1.02, 1.05 and 1.07; boardings from the corrected way in with no closing, or closed on the larger corrected side) with the 17 admitted fits of the condition step (the base and 16 rebuilds: stop order by step, dress by hours, both, hours squared, hours bending at 1, 2 and 4, each condition's effect by corridor, dress and hours by corridor, all three by corridor, all three by band, the effects leaned to 0.98, 0.99, 1.01 and 1.02, the first five hours only), less the golden itself, and they file one answer: Ashby, Brook, Garrow, Holt. Another 32 counter rebuilds and 13 condition rebuilds were tried and refused by core.py's printed tests (the `Forcing:` line lists each with its figure); of the 45 refused, one moves the call by itself (in and out pooled).

## Closure table

| Axis | Dimension | Closure |
|---|---|---|
| 1 | Population | every boarding on the sixteen routes of the eight corridors in revenue service, calendar 2026, carried to 2027; every rider on those vehicles for the rate |
| 2 | Unit of account | the boarding (one passage in); the rider checked; a corridor is two routes through the route register |
| 3 | Attribution window | a check row belongs to the corridor and time band of the vehicle at the stop of the check |
| 4 | As-of dating | the counter record is calendar 2026 as exported; the check log is 2024 to 2026 as exported; nothing is revised later |
| 5 | Version basis | a re-uploaded vehicle log duplicates rows with the same trip key and upload flag; the first upload is the record |
| 6 | Denominator | the rate is riders with no valid fare over riders checked; lost revenue is per corridor per year |
| 7 | Weighting | bands are weighted by 2026 boardings (the policy's formula); corridors are never averaged |
| 8 | Window length | calendar 2027 for revenue; calendar 2026 for boardings; 2024 to 2026 for the rate |
| 9 | Boundary inclusivity | a time band holds its lower edge; a check at exactly an hour mark counts in the later hour |
| 10 | Rounding path | nothing is rounded before the comparison with the line; figures are stated to one decimal of CAD thousand, boardings to the thousand, the rate to two decimals of a per cent |
| 11 | Tie-break | none needed: the nearest corridor to its line is Holt, 14.2 over on the golden |
| 12 | Maturity and censoring | none: a check is complete when keyed; counters upload nightly |
| 13 | Order of operations | boardings by band, the rate by band, the product summed over bands, then the plan's factor and the fare; the order of the last two changes nothing |
| 14 | Row order | no step depends on file order |
| 15 | Duplicate resolution | duplicate counter uploads share the trip key and are one trip; no check row is duplicated |
| 16 | Identity normalisation | route numbers through the route register (old and new); stop names through the stop register's code |
| 17 | Netting against gross | lost revenue is gross of what the program recovers; the recoverable share enters only through the line |
| 18 | Dimensional units | boardings in thousand, rates as shares, fares in CAD, revenue and cost in CAD thousand a year, hours since the sweep began |
| 19 | Code and status semantics | `team_dress` U or P; `ride_stop_seq` from 0; `in_service` Y or N; `sensor_type` A to D (D the newest), in either case |
| 20 | Integerisation | none: no figure is a whole count |
| 21 | Clause scope | the funding rule applies corridor by corridor; no network cap and no minimum number of corridors |
| 22 | Forward window contents | 2027 boardings are 2026 boardings times the plan's factor; the rate and the average fare stay at their measured values; costs as in the 2027 cost schedule |

## Literal reader

The prompt's sentences executed word for word: "the boardings it carried in 2026" is the counting standard's boarding summed over the corridor's routes for 2026, which the counter record holds only after its misses are restored (the standard defines a boarding as a passage, not a recorded passage); "the share of its riders who travel without a valid fare when no inspector is about" is the policy's section 2 rate, a share at a named condition; "the fare revenue it will lose to them in 2027 in CAD thousand" is the policy's formula on the service plan's factor; "whether that clears the corridor's line under the funding rule" is revenue times 0.60 against the cost schedule. Executed literally these give the golden's figures and its set. No shipped sentence names a step: the policy defines the rate and the formula, the counting standard defines a boarding and the time bands, the policy's section 2.2 defines the check record's fields, the certificate states a tested accuracy.

## Prompt contract

A voice rewrite must keep: the question (where the program pays for itself in 2027); the four quantities per corridor in these meanings (boardings carried in 2026; the share of riders without a valid fare when no inspector is about; fare revenue lost in 2027 in CAD thousand; whether it clears the corridor's line under the funding rule); the demand for one committed figure each; which corridors to fund and which not; a CSV of the corridor figures and a workbook of the stages. It must never add: a method, a comparison or an adjustment (no "correct the counts", "allow for inspector presence", "model", "balance"), a warning about either record, the name of a file, who is asking, a rounding instruction, or the number of corridors.

## Build brief

World: the Harrowmere Regional Transit Commission (invented, Canada, CAD), sixteen bus routes on eight corridors of two routes each (Ashby, Brook, Calder, Dunmore, Elm, Fenner, Garrow, Holt) under proof of payment: most riders hold passes, nobody taps on boarding, and fare inspection teams are the only check. Systems: the passenger counting system (door sensors on 160 buses, nightly upload), the inspection handhelds (the check log), the scheduling system (the 2027 service plan), the fare product sales ledger (revenue and units sold by product, outlet and month), finance (the 2027 cost schedule with the average fare per paid boarding it adopts by corridor). The board funds the 2027 program corridor by corridor. The generator is built around `generator/core.py`: it calls `build(3301)` and writes the files from the arrays core.py makes (`W["cells"]` for the counter record, `D` for the check log, `growth`, `fare`, `stops`, `cost`), adding dates, identifiers and Layer 1 texture that move no graded figure outside its band; `verify.py` re-derives every figure of `## Stump core` from `target/`.
Frozen: everything in core.py. The seed 3301 (the core passes on it and on 12 of the 16 other seeds 3302 to 3317 under the complete battery; the seed is not to be changed, and a build on any other seed goes back to the architect). Counters: 16 routes of 16 to 24 stops, 160 vehicles, four sensor types (two doors at severity 1.35, two doors at 1.0, three doors at 1.0, four doors at 0.7, the newest), the miss 0.26 x clip((x - 3)/15, 0, 1)^1.15 in passages per door, alightings missed 1.25 times as often, false counts 0.004 per passage, 7,000 trips a year per route and direction over four bands, twelve months. Inspections: dress effect 0.22 (corridor sd 0.008), stop order 0.17 a stop in uniform and 0.09 in plain clothes, 0.13 an hour into the sweep, a vehicle's own level with sd 0.20, band effects -0.28, 0, 0.10, 0.45, corridor by band sd 0.04; a uniformed team from hour zero, a plain-clothes pair joining between 1.0 and 2.5 hours on a share of sweeps (0.75 less 0.35 times how heavily the corridor is swept), never earlier; sweep length, stops ridden and riders checked as coded; three years of sweeps (scale 9). Decision: recoverable share 0.60, team CAD 45.0 thousand, CAD 1.9 thousand per stop, the plan factors and average fares as drawn. Member placement (truth over line), by the world's own ranks: Holt 1.085 (the corridor whose counters are shortest), Garrow 1.22 (the middle corridor of the rest by how heavily it is swept), Dunmore 0.90 (the next shortest counters), Calder 0.90 (the least swept of the rest), Ashby 2.7, Brook 2.3, Elm 0.74, Fenner 0.56; the members are placed by how much travel without a fare each corridor has, never by moving a line. The golden estimators (`fit_miss` base with `corrected(..., "golden")`; `model(D, "base")`), the battery (`REB_B`, `REB_E`, their admission tests and the cross of the admitted rebuilds), every route in `e_routes`, `corrected` and `run`, the falsification statistics, the bands and the ten graded figures, all as the addendum at the end of this brief restates them. A change to any of these goes back to the architect.
Files: (1) the door counter record, `apc_stop_counts_2026.csv`, one row per route, direction, time band, sensor type, month and stop with trips, passages in and passages out (113,462 rows before texture; the 20,000-row file); must carry sensor type, month, direction and stop so the closing gap and the type agreement can be computed; must not carry true boardings, a corrected count, a load factor field named as a miss, or any manual count. (2) the check log, `inspection_checks_2024_2026.csv`, one row per team, vehicle and stop (226,409 rows): date, corridor route, time band, team id, `team_dress`, vehicle, `ride_stop_seq`, `min_since_sweep_start`, riders checked, riders with no valid fare; must not carry the world's expected count (column 7 of `D`), a "clean" or "reference" flag, or any plain-clothes row before one hour. (3) `fleet_sensor_register.csv` (vehicle, doors, sensor type, install year). (4) `stop_register.csv` (route, stop code, both spellings) and (5) `route_register.csv` (old and new numbers, corridor). (6) `service_plan_2027.xlsx` (the 2027 boardings factor by corridor and the timetable changes behind it; the factor only, never a boardings level). (7) `fare_ledger_2026.csv` (fare product sales: revenue and units sold by month, sales outlet and product; the long CSV of ten printed pages or more); it must not carry paid boardings, validations, tap counts or any split by corridor or route, since a count of paid boardings beside the counters would hand over the rate. (8) `cost_schedule_2027.xlsx` (team cost, cost per stop, and finance's average fare per paid boarding by corridor for 2026, core.py's `fare`). (9) `revenue_protection_policy.pdf` (section 2 the rate's definition, the three-year log and the lost revenue formula; section 3 the funding rule with 0.60). (10) `counting_standard.pdf` (section 1 what a boarding is; annex A the vendor's acceptance certificate, single-file passages within 1 per cent). (11) no dictionary file ships (a file that describes the data is a leak by the house sweep): the field definitions are filed in the policy's section 2.2 and the counting standard's sections 1 and 2. (12) a network diagram, an image. Distractors, unlabelled and unused: on-time performance by route and month; an inspection handheld fault log; a customer complaints extract. Texture: duplicate uploads, renumbered routes, paper-keyed rows, two spellings, out-of-service runs with zero passages.
Never filed: no sentence that the counters undercount in crowds, at busy doors or on alightings; no "undercount", "miss rate", "correction factor", "calibration" or "ride check" anywhere; no sentence that riders pay or leave when they see a team, that later stops or later hours record fewer, or that plain clothes see more; no "deterrence", "visibility effect", "displacement", "natural rate", "reference condition" or "clean" label; no column, sheet or file name that names either effect; no monthly inspection report with recorded rates by corridor ranked; no manual counts, rider survey, tap counts or paid boardings; no overall accuracy figure for the counters beyond the single-file test; no boardings level in the service plan; no note saying why plain-clothes pairs go out late. The policy defines the rate at "no inspection under way on the vehicle and none seen on the corridor that day" and says nothing about how to obtain it. Documents describe fields and definitions, never process.
Goldens: `corridor_lost_fares_2027.csv` (one row per corridor: boardings 2026 in thousand, the no-fare rate with no inspector about, lost fare revenue 2027 in CAD thousand, the line, funded yes or no) and `inspection_program_2027.xlsx` (first sheet the call and the set; then the stages by corridor and time band: recorded and estimated boardings, recorded and estimated rate, 2027 boardings, lost revenue, recoverable revenue against cost; a rivals sheet with every route of core.py and the falsification statistics; a chart of lost revenue against the line by corridor). Figures from `generator/figures.json`, which carries exactly core.py's ten graded figures with their bands plus the recommendation. Answer blocks: the Final Recommendation names the four corridors (Ashby, Brook, Garrow, Holt) and rejects funding by the recorded figures (Ashby and Brook only); Supplementary Question 1 is lost fare revenue in 2027 for the eight corridors; Critical Components are Holt's 2026 boardings (1,982 thousand, 1,918 to 2,029) and Garrow's no-fare rate with no inspector about (11.12 per cent, 10.34 to 11.42); counts, bases, cleaned-row totals and the recorded figures go to the Step-by-Step only.
Free: file names beyond the two deliverables, dates and identifiers, the team roster, document genre and wording inside the limits above, the image, the distractors' content, Layer 1 volumes (each kept small enough that no graded figure leaves its band; `checks.py` asserts it), the workbook's layout and chart.
Addendum (the architect's ruling of 2026-12-06 on the stage 4 judge's findings; where it disagrees with a line above, it stands):
Addendum 1, what moved: the world did not. Seed 3301, every array, every data file under target/, the ten golden figures and the call are as cut. One sentence of one document changes for the guard (Addendum 11: section 3.3 of the policy), so `target.zip` is re-cut with `revenue_protection_policy.pdf` as the only file whose content differs; no figure, definition or data row behind any result moves with it. What moved is core.py's battery (now the cross of the admitted rebuilds over both steps, each admitted or refused by a printed test), the ten bands, the falsification statistics, the generous route's main setting and its price, and core.py's arrays (now at the precision that ships). So the build re-runs `results.py`, the goldens, `submission.md`, `figures.json`, `effort.json` and the gates on the same data; the one re-judge reads the final cut (the answer blocks are what changed for it; the policy's sentence carries no figure and no definition), and the leak reader reads the policy again.
Addendum 2, core.py's interface: `core.arrays(seed)` returns the world's records (`W`, `D` with hours as the check log holds them, `Dw` with hours as drawn, `sweep` the sweep of every check row, `paper` the rows keyed from paper, the filed tables, `dep`, `p0`, the roles); `core.estimates(G)` fills `ref`, `Bt`, `Brt`, `BT` (one entry per counter rebuild: name, fit, boardings, closing gap, its ratio to the base's, type disagreement, the 3 by 4 type table, the miss at one passage per door, admitted), `F0`, `BF` (the admitted rebuilds' boardings, base first) and `rawerr`; `core.build(seed)` is `estimates(arrays(seed))`. `results.pack_G` hands the pack's arrays to `core.estimates` in place of its own list of calls (cells with the world's `b` and `a`, `D` with its eighth column, the filed tables, `dep`, `p0`, the roles, and `sweep` and `paper` in the same row order so the header prints 5,295 rows in 140 sweeps). `core.cond_table(D)` returns the condition rebuilds with their tests. New names: `REB_B`, `REB_E`, `counter_table`, `cond_table`, `counter_stats` (closing gap, type table, type disagreement, boardings for any counter route), `sides`, `loads`, `miss_at`, `gform`, `sweep_days`, `recorded_hours`, `chi2_sf`, `deviance`, `funded`. Gone: `FAM_B`, `FAM_E`, `symmetry`, `type_spread`; `intensity` is kept as a call to `loads`. `world.py` and `pack.py` read `G["Dw"]` wherever they read `G["D"]` today (the replay assertion in `world.sweeps()`, the minutes `pack.check_rows` writes, anything else built from the drawn hours), so every file under target/ but the policy's PDF (Addendum 11) stays byte-identical to the committed `target.zip`'s, which a file-by-file comparison confirms; the estimators and `results.py` read the pack through `reader.py` as now. `world.check_record()` keeps its own draws, which `core.sweep_days` repeats draw for draw (stream 93000 plus the seed: the 19 outage days, the two rosters, then one day per sweep in the order of sweep number). `results.CORE_MD5` takes the md5 in pipeline.json's `core` block. Checked on the cut pack: core.core() on the arrays `reader.py` reads back prints the same lines as on the world's arrays, so no printed digit differs any more (the cleanest cell 8.96, its profile 40.33).
Addendum 3, precision of the recorded fields (what core.py's arrays hold and the pack ships): counter record: trips, passages in and passages out are whole counts, one row per route, direction, time band, sensor type, month and stop; doors whole, from the fleet register. Check log: riders checked and riders with no valid fare whole; stop order whole; minutes since the sweep began to the hundredth of a minute on handheld rows and in whole minutes on the 5,295 rows of the 140 sweeps keyed from paper on the 19 outage days. Filed tables: the 2027 plan factor to three decimals, the average fare to the cent, the team cost and the cost per stop to CAD 0.1 thousand, the recoverable share 0.60.
Addendum 4, bands (the ten graded figures keep their `figures.json` keys and goldens; each band is the battery's range and a quarter of its width on each side, as corelib prints it): Holt boardings 2026, 1,982 thousand, 1,918 to 2,029 (was 1,869 to 2,035); Garrow no-fare rate, 11.12 per cent, 10.34 to 11.42 (was 10.35 to 11.38); lost fares 2027 in CAD thousand: Ashby 525.0, 505.6 to 548.1 (was 495.3 to 543.4); Brook 443.4, 428.1 to 458.9 (421.0 to 451.6); Calder 168.5, 161.7 to 187.2 (160.8 to 185.6); Dunmore 181.9, 175.3 to 188.3 (176.8 to 186.1); Elm 149.6, 138.7 to 154.8 (140.7 to 152.8); Fenner 117.8, 113.5 to 123.6 (111.5 to 122.4); Garrow 254.8, 232.3 to 265.4 (237.2 to 260.8); Holt 231.7, 219.9 to 244.5 (218.0 to 240.9). `results.NOTE` and its band assertion follow these; the battery behind them is 594 variants, one call.
Addendum 5, how Step 3 states the curve (the judge could not rebuild Holt's 1,982 without it). The load on a door: for each route, direction, time band and sensor type, passages in plus passages out at the stop summed over the year, over the trips of the year, over the doors of that sensor type (the fleet register); 502 such groups. The miss: a piecewise-linear curve of that load with knots at 2, 4, 7, 11, 16 and 24 passages per door (zero below 2, flat above 24), one curve for the way in and one for the way out for each of the four sensor types (five coefficients each, 40 in all); true passages = recorded x (1 + curve). The fit: for each sensor type, weighted least squares over its groups on the condition that corrected passages in equal corrected passages out over the group's stops, weights one over the root of the group's recorded passages. The closing: each of the 5,651 trip groups (route, direction, band, sensor type, month) is closed on the mean of its two corrected sides, and boardings are the closed way in, summed by corridor and band. The fitted miss, per cent of true passages at loads 4, 7, 11, 16 and 24, way in then way out: type A 4.2, 11.6, 30.6, 35.9, 35.7 and 5.3, 16.2, 40.5, 45.0, 44.5; type B 0.7, 8.3, 19.0, 25.1, 25.5 and 2.0, 10.3, 25.1, 31.7, 32.1; type C 2.4, 7.9, 19.1, 25.1, 25.5 and 2.9, 9.8, 24.8, 32.3, 31.3; type D 1.3, 5.3, 12.2, 18.1, 17.7 and 1.4, 6.8, 15.8, 23.3, 18.5. Where each constant comes from: the knots, the weights, the grain of the load and the closing step are battery members (ten other knot sets, four other weightings, the month's load, the load over all types, no closing or the larger corrected side all sit inside the bands; Holt 1,936 to 2,010 across the 34 admitted rebuilds); the zero below 2 is a battery member bounded by the filed bench test (a first knot from 1 to 3 is admitted; a curve allowed to start at 0 or 0.5 leaves 1.96 to 10.95 per cent missed at one passage per door against annex A's 1 per cent); the coefficients are fitted. How it was chosen against the rival forms: on the two counter statistics of Addendum 7, the piecewise-linear curve leaves a closing gap of 0.62 per 100 and a type disagreement of 1.4; a straight line above 0 to 3 leaves 1.92 to 2.01 and 6.7 to 10.3; powers of the load (0.8, 0.65, a square root, 0.25) 1.33 to 1.72 and 5.9 to 20.4; a log above 1 to 5 1.25 to 1.76 and 5.2 to 21.8; one curve for all sensor types 1.76 and 17.5; one curve for both sides 2.64 and 14.5. Step 3 states the admission rule (closing gap within 1.25 of the fitted curve's, type disagreement at most 5.0, at most 1.0 per cent missed at one passage per door) and the refusals with these figures, from core.py's table of counter rebuilds.
Addendum 6, how Step 4 states the condition fit: riders with no valid fare as a Poisson count with riders checked as exposure and a log link; a level for each corridor and time band (32), team dress, stop order after the team boards (a straight line), dress by stop order, and hours into the sweep (a straight line): 36 terms on the 226,409 check rows of 2024 to 2026; the rate is read at plain clothes, the first stop and hour zero for each corridor and band and weighted across bands by the restored 2026 boardings. Step 4 states the admission rule (a rebuild that fits worse is refused when chi-square rejects its scaled deviance at 5 per cent, the scale being the base fit's Pearson statistic over its residual degrees of freedom, 0.972) and the refusals with their figures from core.py's table of condition rebuilds: corridor and band as separate effects +209.6 on 21 terms; no dress by stop order term +100.2 on 1 (Garrow 11.53); hours capped at 3, +591.7 (Garrow 11.49); hours capped at 5, +31.3; the logit link +8.4 (p 0.0038; Garrow 11.01). The freer rebuilds are admitted and inside the bands (each effect by corridor moves Garrow to 10.52 at the least and Calder up by 7.7 per cent at the most, to 181.5 against 189.0).
Addendum 7, the falsification statistics and their definitions (they replace the stop symmetry and the type spread everywhere: the blocks, the workbook's rivals sheet, `results.steps`, `effort.json`). Closing gap: over the 5,651 trip groups, the sum of the absolute difference between passages in and passages out after a route's corrections and before its two sides are set equal, per 100 corrected passages (in plus out). Type disagreement: for each older sensor type (A, B, C) and each time band, over the route, direction and month groups in which both that type and type D ran, the sum of the type's restored boardings per trip over the sum of type D's; the largest distance of the twelve ratios from 1, per 100. Condition profile: the sum of the absolute difference between recorded and fitted riders with no valid fare over the 32 cells of team dress by stop order (0, 1, 2, 3 or more) by hours into the sweep (under 1, 1 to under 2, 2 to under 4, 4 or more), per 100 recorded. Values, closing gap then type disagreement: the golden 0.62 and 1.4; as recorded 7.42 and 20.7; balanced to the mean 7.42 and 20.0; the larger side 7.42 and 13.4; the specification's flat 2 per cent 7.42 and 20.7; a flat tenth on busy doors 5.53 and 20.3; sensor types scaled to type D 5.66 and 9.7. Type A over type D by band (am, midday, pm, evening): the golden 0.998, 0.993, 1.009, 1.014; as recorded 0.870, 0.849, 0.793, 0.958; balanced to the mean 0.800, 0.827, 0.815, 0.953; the larger side 0.875, 0.896, 0.866, 0.980. Condition profile: the golden 0.68; the recorded rate 18.45; the cleanest-cell factor 40.33; each corridor's cleanest cell 43.90; the first-stop cut 21.46; plain clothes only 23.31; the network factor 69.76; one condition at a time 12.94 (stop order), 16.70 (dress), 16.22 (hours). The world's own values (0.00, 1.1 and 0.80) stay in core.py and the note and never ship.
Addendum 8, quoted figures redefined or dropped. Dropped: the regression read at each corridor's own conditions as 6.40 (the joint fit's fitted counts equal the recorded counts in every corridor and band, so read at observed conditions it returns the recorded 6.53; say that, and quote no 6.40); the stop symmetry and type spread figures 16.26, 12.37 and 5.41. Redefined: the network factor is the sum over corridors and bands of restored boardings x fitted rate over the sum of restored boardings x recorded rate, 1.698; laid flat on each corridor's recorded rate it reads Garrow at 11.09 per cent (it replaces 11.59, which weighted the factor by checks, 1.773) and files Calder at 198.9 against 189.0 and Holt at 211.8 against 217.5 (they replace 207.8). Kept, with its construction: the recorded rate is riders with no valid fare over riders checked on all check rows of the corridor and band (the smallest such cell holds 3,821 riders checked, so no cell is pooled); Garrow's recorded share is the sum over bands of restored boardings x that rate over restored boardings, 6.53 per cent; boardings only, share as recorded, is the sum over bands of restored 2026 boardings x that rate x the plan factor x the average fare, 149.7 on Garrow and 124.7 on Holt. The judge's 147.7 and 6.54 came from its own guess at the curve and reproduce once Step 3 states it. The cleanest cell reads 8.96.
Addendum 9, three sentences corrected in the Step-by-Step: (Step 3) passages out fall below passages in on 57.1 per cent of the 5,651 trip groups, and for every sensor type only in aggregate, by 6.9 per cent of passages in on type A, 4.6 on B, 3.4 on C and 1.7 on D, never in every trip group; (Step 4) the recorded shares sit 30.5 to 46.2 per cent below the fitted by corridor (the fitted 43.8 to 85.7 per cent above the recorded), never the fitted 30.5 to 46.2 above; (Step 1) 5,295 check rows in 140 sweeps were keyed from paper, never 5,295 sweeps or rides.
Addendum 10, routes and prices on the new bands (core.py's rubric table and its table of every route and setting): SB lost alone 26 and 30 (house, v4-ECF), SE lost alone 19 and 24, the reflex, rigorous, calibrated, cutoff and hedge routes 9 and 7, the generous route 46 and 46 at its strongest setting (the larger side with the network factor weighted by boardings: Holt 187.0, Garrow 228.4, Calder 182.8); `effort.json` follows core.py. The prompt, the card's skeleton, the file plan, the `Never filed` list and the deliverables are unchanged; nothing in Addendum 1 to 10 is filed in the pack.
Addendum 11, the card and one sentence of the policy (the guard's re-check of 2026-12-06): `guard.py check` and `guard.py heart` blocked task3's card on `ban.weight` and `ban.forcing_event` against task30 architecture 3, whose card was registered 86 seconds before task3's by a concurrent draw and reached this tree after the build's stage 3 gates had read heart as WARN. The card now files the weight as `hard-to-measure` (`Weight:` in `## Draw`; no file changes with it) and the forcing event as `vote_or_meeting`: the call is forced by the Board's vote at a scheduled meeting, which is how the prompt already frames it (the board follows each corridor from boardings to lost revenue). The pack has to say the same, so the build rewrites section 3.3 of RP-1 in `docs.py`, which today reads that the Manager, Revenue Protection, brings the corridor figures to the Board with the annual budget: it is to read that the Manager, Revenue Protection, brings the corridor figures to the Board meeting at which the Board votes on the corridors the program will run on in the coming year, the meeting dated by the build inside the pack's own setting (after the last pull date the pack carries), with no budget, appropriation or allocation round named there or anywhere else in the pack or the prompt. Nothing else in the policy moves: sections 1, 2, 3.1 and 3.2 (the definitions, the formula, the funding rule and its 60 per cent) stay word for word, and the sentence carries no figure, no definition and nothing on the `Never filed` list. After the rebuild the build refreshes the heart line of `## Pre-ship check` (the WARNs are now `template.chain_near` against ag_task3 and task6 architecture 7, answered under `## Template check`, `repeat.decision`, `repeat.deliverables` and the two skeleton house WARNs) and runs `guard.py heart task3` and `guard.py surface task3` to no BLOCK. If the author would rather keep the budget sentence, the card's `forcing_event` goes back to `budget_or_appropriation`, the pack is not touched, and the BLOCK is the author's to rule on; nothing in Addendum 1 to 10 depends on it.

## Leak rulings

`leak.py task3 --asof 2027-01-15` on the cut pack (through `gates.py task3 --full`, 2026-12-06): REVIEW, no LEAK; `audit_containers.py` PASS with 0 FAIL and 0 WARN. The mechanical REVIEW lines:
- `revenue_protection_policy.pdf`: 12 of 25 stump-paragraph terms appear (recorded, factor, garrow, vehicle, service, decision). **Harmless:** each is the policy's own word in a filed definition (the corridor list in 1.2, the check record in 2.2, the rate in 2.3, the plan's "boardings factor" in 2.4, the funding rule in 3.1); it says nothing on how a team's presence moves what is recorded, when plain-clothes pairs go out or how the rate is obtained, and `checks.py` sweeps it for every Never-filed word and process sentence (no hit).
- `counting_standard.pdf`: 11 of 25 terms appear (recorded, vehicle, conditions, sensor, condition, service). **Harmless:** a boarding, revenue service, the bands, the sensor types and annex A's test "conditions" (single file, stationary bus); no sentence on loads, busy doors, alightings or accuracy in service, and the only accuracy figure is the single-file test (`checks.py`).
- `handheld_fault_log_2024_2026.csv` column `device` (a generator's name): **fixed**, renamed `asset_tag`.

## Pre-ship check

Stage 3, second pass (2026-12-06), the build hand on core.py md5 69370018a56edf9d325f3f3db240bad5 (Addendum 1 to 11): `make.py` builds target/, runs core.estimates() and core.core() on the pack's arrays read back through `reader.py` (cells with the world's true passages beside them, the check rows with their eighth column, sweeps and paper rows in core.py's order) and corelib (`CORE PASS level 4  task3`), writes figures.json, effort.json, golden/, submission.md, metadata.json and both zips; two builds byte-identical. core.core() on the pack prints the same output as on the world's arrays, byte for byte (md5 d7ed443cb673aad87cacd327c434a3ee, the `core` block's), so no printed digit differs (the cleanest cell 8.96, its profile 40.33). `world.py` and `pack.py` read `G["Dw"]`; every file under target/ but `revenue_protection_policy.pdf` (section 3.3, Addendum 11) is byte-identical to the stage 3 cut. Every graded figure on the pack equals the note's at its stated precision and every band rounds to Addendum 4's (`results.py` asserts both, and the 594 variants' one call). `checks.py` 157 assertions (the bands against the `core` block, the falsification statistics and their definitions, the three corrected sentences, every refused rebuild tabled, no dropped figure in submission.md or the goldens, section 3.3 and no budget round named); `verify.py` re-derives every graded figure, the call, the closing gap, type disagreement and condition profile, the fitted miss table, the network factor and the recorded-against-fitted ranges from target/ with its own fits; effort.py measures 9.0 careful, 19 with one stump lost; core.py's own prices are carried in effort.json `core_prices` (SB lost 26 and 30, SE lost 19 and 24, generous 46 and 46, the rest 9 and 7).
Forcing re-measured on the pack (effort.json `forcing`): each condition effect at plus and minus two sweep-clustered standard errors with the levels refitted, the miss curve at plus and minus two route-jackknife standard errors (each refit on copies of the cells, read at the full record's loads), and both at their Holt-lowering and Holt-raising ends together: 12 perturbations, every one files Ashby, Brook, Garrow, Holt (Holt no lower than 227.1, Garrow no lower than 250.3, Calder no higher than 171.6).
Departure from the Build brief: file 11, `data_dictionary.docx`, is not shipped. leak.py fails a file named for a dictionary and dataset-generation section 3 bars any file that describes the data; its field definitions are filed in the governing documents instead (RP-1 section 2.2: the sweep, the check record, stops ridden from 0, minutes from the sweep's start to boarding; PCS-2 sections 1 and 2: the boarding, revenue service, the time bands), and the fork table's SF9 and SF10, the pinning list's time bands and R1's pin now name those homes. The pack ships 14 files.
Effort R4 cites L63 (unfinished chain) beside L56 and L57, since the note's hurried class for R4 is unfinished chain; R5 cites L26.
WARN answers:
- precut, depth level on paper 4: two necessary stumps by design (`## Stump factorial`); a third is the architect's call. precut's nearest chain (task6): answered under `## Template check`.
- effort, the reflex route with the Step-by-Step priced as asks 35.5: the conservative reading; R1 is reflex work graded nowhere, and the row the gate reads is 9.0.
- leak REVIEW (policy and counting standard vocabulary): ruled under `## Leak rulings`; the reworded section 3.3 adds no stump term.
- heart (`guard.py heart task3`, 2026-12-06, no BLOCK): `template.chain_near` against task6 (v7) and ag_task3, answered under `## Template check`; `repeat.decision` (designation_set, against task30 v3) and `repeat.deliverables` (csv and xlsx, against ag_task12), the prompt contract's set of corridors and the house deliverables; `skeleton.house_lesson` (conservation used to identify a miss, on six live builds) and `skeleton.house_shell` (a set over a threshold, on six), the architect's draw, answered under `Closed strategies:` and `Noun swap:` and carried to READY as review risks. `guard.py surface task3`: no BLOCK.

## Tried and rejected

- Recall drift with one global contamination rate and parties as members: a one-parameter sweep or a half blend
  lands every party at once (replaced by a chance per party left, two arms and an arm factor).
- Election-night partial counts and early or postal return files: reporting lag, completion and displacement
  cards.
- Selective release of sponsored polls: a filter or a house-effect adjustment, one step.
- Stale state polls plus the national trend: the textbook state-space chain, a reflex.
- Turnout from stated likelihood calibrated on the last election's official total: the calibration card.
- The undeclared resolved from a recontact panel, a leaner probe or a secret-ballot pilot: a checked sample, the
  calibration card, and a rate transfer from it files the call.
- The diaspora vote no poll covers: frame mismatch, taught twice, and its 2026 swing is not pinned.
- Runoff transfer rates by ecological regression: textbook, aggregation bias not identified.
- Pooled postal votes apportioned to small areas after a redistribution: the pro-rata and the like-in-person
  shortcuts bracket the truth, the remedy reads as the old-basis card, and pool apportionment by a fitted mixture
  is a reflex (R102).
- Electorate turnover by seat from roll transactions: the old-basis or composition card.
- S2 with the leaning itself as its component: a path figure with no reading on the hurried route.
- The falsification gaps as multiples of the world's own gap: unstable where the world's own gap is near the
  sampling floor (replaced by distances in sampling standard deviations).
- A weighted root-mean-square movement statistic for the check: dominated by thin cells.
- Swings left free at election week in the inversion: the family's spread tripled.
- LNK placed at 6.7, and a higher arm factor or a larger 2022 LIB result: margins bought by moving a member and not
  by the process.
- Quarterly undeclared releases by the houses, and a common swing across groups: each handed S2 a coarser estimator
  that filed the call.
- Seed 3120 as the shipped seed, and four regression windows in place of seven: a seed and a thinner family chosen
  for the verdict.
- S2 as built (odds of naming no party as a group level times a party multiple, fitted from block-to-block
  movement): the regression on the study's own tables files LNK 4.67 to 4.90 against 6.32 and no shipped record
  rules between the forms.
- A level split of the movement check as the form's referee: the noise-free signal (about 12 against 3 to 7 on
  the statistic) sits inside the sampled statistic's noise (14 to 22).
- The houses' agreement after correction as the form's referee: 0.143 to 0.148 points for every account, because
  each group's undeclared factor is matched in the inversion.
- Wider reticence levers between arms or houses: a two-point contrast then recovers 55 to 75 per cent of the
  correction and files the call, and a curved fit more.
- A share-scale world for the undeclared: the reflex regression lands, so nothing is left to stump.
- The form closed by a general clause of the desk's methods standard: a response the rows do not force, filed into
  a rule (the route task25's first cut died on), and the clause names the model.
- A past national result (a mid-term European election) as the form's referee: per-party poll-to-result ratios
  from it land LNK and threaten S1's member as well.
- An enthusiasm response by party named today, fitted from the drift of group sizes: shares the arm factor's
  identification with S1; and with a contact-wave gradient as its lever it is an extrapolation no record tests.
- Winner over-recall or forgetting of small parties as a second process in the recall table: identified only
  through cell-level arm ratios, so nested in S1.
- The destination pattern of misreport, each house's own misreport scale, and the re-solved inversion in the
  campaign weeks as second stumps: each needs S1's model, so its figure falls with S1 too.
- Over-reported 2022 participation with its own wording arm and the official margin of electors with no 2022 vote:
  one equation short (the group's own response is unknown), and the effect on any member is under half a point.
- Electors with no 2022 vote raised to their official share: a gross-up from an independent source, the
  completeness card.
- Houses publishing a carried-over "projection" with an undisclosed weight, inverted for a late surge: with fast
  episodes inside the study's window the lag is read off one plot and the weight calibrated on them; without any,
  the fast movement sits only in the deciding weeks. Published plus lag times last change is also the one-step
  fix once the lag is known, and rolling pools with a filed window are a rule.
- A house that does not weight on recall, or weights on a later election's recall: dropping it lands the call, and
  the second is S1 a second time.
- Regional entry (a direct mandate in a stronghold), seat conversion and coalition majorities: algebra on the
  stumped shares, or a swing form no record pins.
- Mortality-adjusted weighting targets from official age tables: the old-basis card and a two-table chain.
- An interval rule (call a party in only if its interval clears the line): nested in S1, and the clustered-interval
  and overdispersion cards.
- The election world as a whole (architecture 1): one proved stump (S1) and no second that is identified, not
  nested and on its own record; the core printed CORE FAIL on the shipped seed and on eight of eight others, so
  the slot was re-rooted.
- Redraw (architecture 2), the Political Science & Public Policy paper window, forty-five minutes, each idea
  counted as unknowns against the equations its records would give before any code:
  initiative petition validity from a signature sample with duplicates (one stump, a one-multiplication fix, and
  the state codes file the formula); ceasefire or protest monitoring with uneven observer exposure (the detection
  function is a fitted form no record pins); election forensics on precinct returns (the planted-defect family,
  and its checks are the checked-cases and spillover cards); notional results after a boundary review (pooled
  special votes give one stump and the regression reflex lands it); benefit issuance and renewal worlds (a
  re-key, censoring or checked cases); sanctions read through mirror trade (the closure-diversion card); campaign
  spending apportioned across races (rule application, and unpinned); polling-place queues (one equation short
  for arrivals, and the replay is the held-fixed-intermediate card); residual votes by equipment (a behavioural
  split no record separates).
- A referendum quorum on an inflated roll: the denominator is the certified roll, and the resident turnout the
  numerator needs is read off past votes only once the roll's stale entries at those dates are known, so it is
  one stump (the register's state at two dates).
- A population-estimation world for a band review (sociology and demography; 240 municipalities, residents at
  1 January 2028 against band thresholds; a register, verification rounds on each municipality's own irregular
  cycle that remove about 62 per cent of departed foreign citizens, the 2021 census, mirror emigration by
  citizenship group). Its first stump lives and is parked, not rejected: S_A, the departed still on the register
  at the register date, rebuilt as the census gap plus the municipality's own factor times the mirror outflow of
  the citizenships it holds, less logged removals, the factor and the hit rate fitted from the municipality's own
  round-to-round accounts. Prototype, nine seeds, error as per cent of register over all 240 units: the account
  0.31 to 0.40; the census ratio carried 1.20 to 1.66; a regression on group shares and years since the round
  plus the unit's own census residual 1.01 to 1.49; a pooled fit on mirror exposure times the unit's own ratio
  0.68 to 1.19; the balance with the unit factor at 1 1.21 to 1.56; own gap over own exposure with rounds taken
  to clear the register 2.11 to 3.32; face value 2.9 to 3.7. Held-back removals at the 2022 to 2026 rounds, mean
  absolute miss as per cent of register: 0.14 to 0.16 for the true stocks, 0.19 to 0.25 for the account fitted on
  the records before each round, and as multiples of the account's distance from the floor 3.9 to 9.0 for the
  census ratio carried, 5.5 to 12.2 for the one-step fix, 2.4 to 5.8 for the regression with own residual and
  2.2 to 3.7 for the pooled exposure fit with own ratio. The world is dropped because nothing else in it is an
  independent stump (the lines below), and S_A's mechanism sits next to ag_task2's card (a register that keeps
  silent exits, a partial verification).
- S_B in that world, persons moving into new dwellings in the window from the building-control stage record
  against the housing programme's dates (five seeds, unexplained share of the window's move-ins): the programme
  as filed 0.41 to 0.47, shifted by the mean delay 1.08 to 1.38, realisation ratios 0.42 to 0.51, delay by time
  since the plan date 0.28 to 0.35, but deterministic stage medians 0.08 to 0.12 against the stage-conditional
  simulation's 0.07 to 0.09 and a one-line stage filter 0.15 to 0.16: a run that opens the milestone log earns it.
- S_B with no stage record (completion by time since the plan date from past sites): the estimator itself sits
  at 0.28 to 0.35 and the programme as filed at 0.41 to 0.47, no separation.
- S_F, persons per new dwelling by type with the occupancy ramp (0.17 to 0.20 when lost): a group-by, and next to
  the young-cohorts card.
- An inspection or connection queue capping completions: the replay is the held-fixed-intermediate card's own
  fix (queue_or_capacity_replay). Site or developer pace carried from its own record: one multiplication, and
  the pooling is the shrinkage card.
- Net persons per new dwelling by following vacancy chains: the displacement card, and a regression of register
  change on completions lands the pooled figure.
- Earlier leavers returning as a forward inflow: a distributed-lag regression of returns on departures lands it,
  and following the departure cohorts is example 16's saturated lesson.
- Unregistered residents as a mirror-image stock found at rounds: they register themselves within a year or two,
  so the stock follows recent arrivals and a round is a checked sample (the checked-cases card). Irregular
  residents cleared at national amnesties: three events, with take-up and exits confounded.
- Residents struck off in error and not yet reinstated: a lag completion.
- Internal movers still registered at home: an age cross-tab shows them and an enrolment register counts them.
- Emigrated nationals who keep an administrative trace, counted by register and census alike and sized from
  mirror stocks: nationally an identity, by municipality a gross-up of late declarations by a share from an
  independent source (the completeness card) or a completion of departure cohorts (saturated).
- Two purge regimes inside every municipality (rounds for foreign citizens, a no-trace rule for nationals): the
  second is a lag window plus a completeness gross-up, two cards stacked.
- The same own-cycle rebuild on a second register (dwellings, electors, patients) for a ratio: one sentence names
  both stumps.
- The hit rate as a stump of its own beside the accrual: with the census anchor the account lands whether or not
  rounds are taken to clear the register (0.41 to 0.56 against 0.31 to 0.40, the unit factor moving 4 to 6 per
  cent), so the hit rate opens nothing, and it reads off the municipalities verified just before the census
  (checked cases). The balance and the accrual are one chain: the accrual has no route without the balance.
- What the census gap holds (recent leavers still counted, imputed addresses), an allocation base net of those
  already gone, joint registry districts, boundary changes, the latest years' group flows read back from recent
  rounds: each needs S_A's account, so its figure falls with S_A.
- A transit association world for a contribution review (urban and regional science; eight municipalities,
  sixteen routes, classes set on passenger movements per resident for the next period; the two-part form, a
  ratio held by two record systems with one account each). Its counters side lives and is parked, not rejected:
  S_B, boardings and alightings from door counters whose miss rises with passages per door (to about a fifth at
  the busiest doors, alightings missed a quarter more than boardings, by vehicle type), exported as cells of
  route, direction, time band, vehicle type, month and stop, with no manual count anywhere. The account: one
  correction curve per vehicle type for boardings and one for alightings, piecewise linear in passages per door,
  fitted by weighted least squares so that corrected boardings equal corrected alightings on every route,
  direction, band and type, with no loss at quiet doors. Five seeds. In share form (boardings by municipality,
  error as per cent of the share, rms over the eight): the account 0.05 to 0.10; raw counts and closing on
  boardings 6.6 to 10.0; closing on alightings 2.4 to 4.9; on the mean 4.7 to 6.9; on the larger side 5.3 to
  8.1; a factor by vehicle type from the other types' balance 3.5 to 7.2; busy doors raised by a flat tenth 2.2
  to 4.1; the supplier's stated accuracy as one factor 6.6 to 10.0; stop totals over a month taken as the larger
  or the mean of the two sides 7.8 to 11.2; a regression on the balance with one side taken as right 2.2 to 8.0;
  the quiet bands' profile carried into the peaks 10.5 to 20.0. In level form (mean load through the busiest
  section on the 32 peak route-directions, error in per cent, rms): the account 0.3 to 0.5; each route just listed
  7.8 to 19.3. Only the account's own class built coarser comes near, as it should (one ramp from 3 to 14
  passages: 0.26 to 0.43 on shares and 0.5 to 0.7 on loads; one line from 0 to 24: 0.43 to 1.12 and 3.3 to 3.7;
  the vehicle types pooled: 0.52 to 1.09 and 1.3 to 2.7). Thirteen rebuilds of the account's conventions span
  0.06 to 0.65 on the shares without the pooled types and 0.96 to 1.90 with them. Little room in share form:
  with the pooled types admitted to the family, the flat tenth and closing on alightings sit inside the
  stretched band on the least moved municipality (0.3 to 1.2), so S_B is kept for a level decision (loads, a
  frequency, a crowding standard), where every reflex is about 15 times the account's error or more.
- The register side of that world, S_A again (residents at the reference date by the stock-flow account), is
  dropped at unit level: over 240 units and five seeds the account's error is 0.31 to 0.40 per cent of the
  register (rms), the stretched band's half-width 0.32 to 0.41, and the best reflex (one pooled fit on mirror
  exposure times the unit's own census ratio) sits inside that band on 49 to 59 per cent of units, 2.0 to 3.6
  times the account's error where three is the floor. The effect is 1 to 5 per cent of the register and the
  census gap is a calibration set for it. Grouped into eight counties of 30 units it does no better: that
  reflex is 0.21 to 0.33 per cent of register against the account's 0.08 to 0.12 in level, and 0.11 to 0.19
  against 0.08 to 0.11 on the counties' shares.
- Second sides for the counters, each dead on paper (the unknowns against the equations the records give, and
  the card the remedy would be). Inside the transit association: expansion from equipped to unequipped trips
  (strata land it, and vehicles assigned by load are the assignment-odds card); a dwell-time proxy for boardings
  (calibrated on the counts it would correct, and friction and miss are one unknown short without the balance);
  sensor soiling between services (dated by the counter's own metric, a fresh-after-service filter lands it,
  effect 2 to 9 per cent); trips the supplier's balance screen rejected (a tail past the observed range, or the
  dwell proxy again); direction misread at the doors (cancels over a day); winter coats, children and doorway
  phantoms (blind to the balance, so unidentified, or a cross-technology calibration); structural zeros at first
  and last stops (the placebo-baseline card); expansion by headway accumulation (the exposure-clock card);
  school specials through the pass register (a factor from checked cases); a load-weigh signal on every vehicle
  (a calibration handle that would end S_B itself); manual ride checks that share the crowding error (the same
  balance on a second record, one quantity, no second figure); the common scale the balance cannot see (a
  gross-up from an independent source); layover boardings booked to the arriving trip (a re-key to the vehicle
  block); loads, passenger-kilometres and through-running (functionals of the counters' own account, and an
  origin-destination split is one equation short); transfers at hubs; the peak hour inside a time band (taps
  give a profile only for those who tap, and the rest is unidentified); passes that are never tapped (a
  residual that only restates S_B); fare evasion (inspections are selected); fare capping; ticket-sales rail
  and boarding-only operators (trip factors from surveys); revenue or deficit by route (pro-rata rules); pupil
  transport; fleet attrition; punctuality and running times; vehicle-kilometres from position pings (the
  timetable's route length is the truth, a handle); fuel or cost by route (adding-up least squares, a reflex);
  other denominators (catchments, jobs, service hours: exact or a join).
- Level forms of the same counters with a second factor: fleet for a through-routed network as cycle time
  times required frequency (the 95th percentile of chained segments lands by a variance-components route or a
  calibration on existing whole routes, the effect is 4 to 8 per cent, and persistence across the join is an
  unforced assumption; spare ratio, capacity bases and layover rules are joins, rules or a restated basis);
  the share of trips over capacity from headway irregularity (the exposure-clock card, and one scaling once
  named); a frequency pilot read by counters and taps (its figure falls with S_B, and the response is a
  mechanism of the world); demand turned away at full vehicles (censoring); the opening date of an extension
  (stage medians from a milestone log land it, as measured in the population world); contract repricing at
  maturity (one multiplication); growth drivers (closure diversion, displacement, young cohorts, the settled
  level).
- Sums with a second per-head part: social-pass reimbursement by linkage on a coarse key (a chance correction
  by key cell is close to one formula, the coarse key reads contrived, and task16's linkage came back at 78 as
  mechanical); mystery-shopper quality scores (a two-way regression, a reflex); services where arrivals are
  door-counted and service time is inferred from transaction gaps (saturated sites show the service time
  directly, a calibrated slice).
- Fresh two-part worlds, dead on paper at the partner, at a named chain or at weak separation: geostatistical
  remediation (the support and smoothing effect on a share above a threshold is a strong single stump on both
  sides of a line with no partner on a second record: depth to refusal is censoring, bulk density is checked
  cases, composites and a second analyser are the same lesson, declustering is a reflex); radon or food-lot
  tail shares under measurement noise (next to attenuation and overdispersion); weigh-in-motion axle loads (the
  steer axle is a calibration on checked cases, noise through the fourth power is next to attenuation, the
  count side is the counters again and next to task31); two tests with no gold standard (a named method, no
  partner, a house lesson on four builds); phantom inventory (threshold against mixture, weak separation);
  high-frequency volatility and asynchronous correlation (sparse sampling lands); care cascades and death
  registration completeness (named chains on literature constants); immunisation coverage (the denominator is
  the completeness card); room utilisation (nested in the counters); micro-stops in equipment effectiveness
  (one histogram); counter wraps on network devices (reads as data semantics, packets times mean size lands
  within 5 to 10 per cent); milk tanker balances and rework loops in a factory (adding-up least squares, a
  reflex); mirror trade and migration matrices (two-way fixed effects, S_A's family); an attraction's peak
  occupancy as arrivals times length of stay (the stay comes from the same door curves, the mean from the
  queueing identity, and session or parking samples are late entry and occurrence sampling); a venue's scans
  against its gates (one quantity); border entries and exits (no closure without the stock, and passports are a
  join); district heat, gas and water balances (the energy side is one equation short of the loss it seeks,
  customer meters are bench-tested cases, night flow is a named method, calendarised reads move a year by 2 to 4
  per cent that nets out); road counters at junctions (the same balance, with delay, emissions and axle loads
  as partners on closed or named ground); tourism levies (stays under a size threshold are a completeness
  gross-up); inspected states between visits (visit timing follows the last result, a selection card); an
  approval quorum as resident turnout times the roll's live share times the yes share (turnout is the
  calibration card and swamps the roll, as the quorum line above found).
- What this round leaves for a later draw: S_B as the first stump of a level decision; the support and
  smoothing effect as a first stump in a spatial world; and the rule that a second stump has to be found before
  either is drawn, on a record whose quantity is not a functional of the first account, with an internal
  identity of its own (a balance, a symmetry, an as-of date) and no slice that observes its target.
- Two more second sides, uncertain on paper and not prototyped (each needs a pin test before it is believed):
  a quantity accumulated between irregular reads and wanted for a short window, its common time profile fitted
  from the overlapping intervals of many units (the runs spread it evenly on task22, N20), which holds only where
  no other record shows the profile (a zone inflow log does), where weather does not carry it (a degree-day fit
  lands heating) and where the reads are long against the window (quarterly reads move a winter quarter by 3 to 4
  per cent, half-yearly by about 13); and a fleet's battery capacity as charge moved over the swing in state of
  charge, the current integrator closed between full-charge resets (S_B's own form, with effects of 1 to 3 per
  cent where the counters have 20) against rest voltages that have not settled (next to the card on a shape
  learned from units that reached the range, and a field whose textbook chain a run executes; a pack's own
  early-life estimate taken as the base cancels a constant sensor error, so the current side bites only where
  the duty changed). Neither was paired with the counters: resource use per visitor collapses to the metered
  quantity itself, and no decision of the transit association divides by a quantity read at irregular intervals.
- Round five, prototypes before paper kills (five seeds each, at unit level, every reflex family coded; scripts kept
  in the scratch folder only). Paper kills first, on identification and never on effect size: the transit pair of
  the counters with a support stump on the share of trips over a crowding limit (the trip-to-trip spread read from
  how monthly cell means scatter with the number of trips: the term is the spread squared over about 120 trips, 2.4
  against a month-to-month variance of 9 to 25, and the number of trips barely varies, so nothing identifies it;
  read from trip-level taps it is one group-by, a catch, and the overdispersion card's own fix; read from the
  counters it is compressed about 18 per cent by the counters' own miss, so its figure falls with S_B); a deadband
  or report-by-exception log (interpolate in place of hold, one step); a meter on the common force main (a
  regression of the main's flow on run states lands, R102); tank pump-outs times visitors (collapses to the latched
  quantity); a road agency's axle-load factor through the fourth power (once named, the noise variance from the two
  sensor arrays and one division land it, a catch); a mosquito district's vector index (the pooled-test inversion
  with heterogeneity is the shrinkage card); a retail conversion or a toll leakage rate (transactions are exact, one
  stump); a packing line's counters with two inspection systems and no reference (the two do not combine in one
  quantity, and the paired results are contrived on unserialised units).
- The pump-station latch log (P1: unmetered sewage pump stations on shared force mains, start and stop events only,
  the band volume from the register; inflow from fill times, the delivered rate from drawdown times, the rate
  falling when other stations pump into the same main, storms run with no cycles), 28 stations a seed on five mains,
  five seeds and two more on a wetter dial: the account (rate fitted on the station's own cycles against the others'
  nameplate-weighted run state, integrated along the state path of every run with no bracket of fills) is 0.4 to 0.9
  per cent rms on the peak-week volume, 0.9 to 1.2 on the peak day and 0.10 to 0.62 on the year. On the peak week
  nameplate times run hours is 16.4 to 22.0, the station's median cycle rate 5.1 to 8.1, the cycle identity with the
  median rate on unbracketed runs 2.9 to 6.1, a wet-cycle filter 2.0 to 4.4, the nearest six cycles 1.7 to 4.4. Dead
  as a catch: once the mechanism is named, the one-step filter to the busiest decile of the state lands at 1.1 to
  2.8 and to the top one per cent at 0.8 to 1.9 (2.2 to 4.1 on the peak day), one to three times the account,
  because a storm's onset is cycled at nearly the full state. On the year every route but nameplate is at 2.0 per
  cent rms or under, so only a peak quantity has room. Everything else a pump-station world records is a functional
  of the same log (nested), and a plant or master meter upstream hands the rates to a regression.
- The time-paced composite sample (S_C: equal hourly aliquots, the load wanted as concentration times flow, hourly
  flows metered, dilution by infiltration and storm inflow), 24 connections a seed: the reflex families are 3.2 to
  5.3 per cent rms on the annual load (composite times the day's volume 3.4 to 4.5, a flow-weighted mean 3.2 to 3.8,
  a rating curve 3.2 to 4.3, dry days only 4.3 to 5.3, their half-way hedge 3.8 to 4.8), mean concentration times
  annual volume 1.8 to 3.5 by cancellation, and only the harmonic-mean shortcut is far (12.4 to 13.2). The mass-
  balance account (the composite regressed on the mean reciprocal hourly flow to split the sanitary volume from the
  clean water) is unidentified: 24 to 35 per cent rms, family span 96 to 117 per cent, because mean flow times mean
  reciprocal flow is nearly constant. Dead on both counts: an effect under 5 per cent and no forced estimator.
- The quantity accumulated between irregular reads (U2: turnout totalisers read by route every 21 to 38 days with
  skipped reads, one month's volume wanted, five crops with their own season shapes, lumpy irrigation sets), 240
  farms in eight divisions a seed: pro rata by days is 9 to 63 per cent rms at division level and the district's
  daily diversion profile 7 to 49, so the stump has room, but the account (crop profiles fitted from the overlapping
  intervals, each interval spread by its farm's fitted profile) is 5.1 to 15.9 with a family span of 8.7 to 14.7 at
  the median and up to 75, because reads synchronised by route leave few distinct intervals per crop; literature-
  style crop curves a week out are 4.2 to 10.4 and beat it. Dead: no precise account, and a filed or textbook
  profile lands as well.
- The support effect on a share above a limit (S_sup: point samples of a lognormal field with 25 to 45 per cent
  short-scale variance, the share of each zone's area over the limit wanted at 40 metre block support), eight zones
  a seed: the share of samples over the limit is 6.9 to 11.3 points rms and declustered 6.6 to 11.0, so the effect
  is there, but the field's standard map (ordinary kriging to blocks, then counting) is 2.3 to 5.8 at 160 samples a
  zone against the account's 2.8 to 5.8 (variogram, block variance, lognormal change of support), with inverse
  distance at 2.8 to 4.5. At 50 samples a zone the account is 4.4 to 9.1 against kriging 6.3 to 11.1 and inverse
  distance 4.1 to 9.6; at 400 it is 2.9 to 4.0 against kriging 1.7 to 5.1. Dead as a stump at every dial: the
  realised share of a finite zone is best read by the conditioning the standard map already does, so the rigorous
  standard route lands as well as the account.
- More second sides for the counters, ruled on after the prototypes and each dead for a reason that is not an effect
  size: a quality bonus on inspection scores from inspectors of different severity, linked through the routes two of
  them share (the opponent's standard design, one two-way model of route and inspector, is the account itself, so
  the rigorous route lands; ordinal and drift variants only widen the band); 2027 pass revenue with lapsed holders
  coming back (a run named the assumption and waved it through, N33, but the remedy, a return curve by time since
  lapse from the older lapse cohorts applied to the recent ones, is the young-cohorts card); delay attributed to
  where it was added and carried along vehicle blocks (a subtraction and a re-key); a signal-priority setting
  replayed on the position record (rule replay, a reflex, R48); transfers at a hub from the lagged pairing of one
  route's alightings with another's boardings (both counts carry the miss, so its figure falls with S_B, and the
  move is task31's); the trip-level share over a standard simulated from fitted headways (the exposure-clock card,
  as before); a bulk water authority's peak-hold demand registers beside its logged bulk meters (logged meters make
  the peak exact, and peak-hold alone leaves the coincident hour unidentified); stations pumping in series, fuel
  wetstock reconciliation and weights recorded at both ends of a shipment (the first nested in the latch log, the
  second task22's own driver with tanks, the third a two-way model).
- What round five leaves: of the five candidates pin-tested in this draw (the register side S_A, the counters S_B,
  the latch log P1, the composite S_C, the irregular reads U2) and the support effect, only S_B holds at unit level,
  and no second stump on a second record has been found for it in any world tried. The form that survives a pin test
  is narrow: no truth side anywhere (an identity is the only anchor), an effect of 7 to 20 per cent that differs by
  unit, no clean subsample at the target state for a filter, and a low-dimensional account fed by a great deal of
  data.
- S_T, axle-classifier truck counts that fail in stop-and-go traffic, closed on conservation between adjacent
  stations (round five, five seeds at station level): raw error 9.4 to 22.2 per cent, the conservation account 6.0 to
  15.2 per cent off (rms 8.7 to 12.7, family span 2.9 to 9.2) because adjacent stations share the congestion state and
  ramp flows are confounded with recurrent congestion, while the standard quality-control imputation lands at 1.9 to
  5.2 (rms 3.3 to 3.9), share times volume at rms 6.4 to 10.2 and the profile transport at 3.2 to 7.1. The standard
  route beats the account: dead.
- S_W, weigh-in-motion random error inflating the fourth-power damage sum, each site's error variance taken from
  trucks weighed at the corridor's other sites (round five, five seeds, four sites): raw rms 17.7 to 38.2, quality
  controlled 12.5 to 24.0, load spectra 12.9 to 24.4, certificate class 7.1 to 15.2, calibration runs 3.7 to 10.6, the
  whole pair variance 11.5 to 16.2 on the over side, half the pair variance 5.4 to 10.9; the variance account at rms
  2.0 to 5.2 with a family span of 3.4 to 15.7 and the product-moment account at 2.6 to 5.7 with a span of 5.4 to
  11.3. The correction multiplies any variance error by eight, load changes between sites tangle with it, it sits
  next to the noisy-variable card, and it has no count-side partner: dead.
- Ruled out on identification or on the standard route before a prototype (round five): a fare-evasion residual of
  boardings less paid validations (no paid-side stump with an identity, and with validations shipped the residual is
  one subtraction); heaped self-reports at a threshold (the binned fit's own goodness of fit is a handle and the
  coarsest-bin fit is the account); mirror flows linked by a two-way model (the field's reflex); ungated rail origins
  (ungated to ungated is unidentified); a twin of S_B on a second counter (one sentence names both); a cash vault
  deconvolution and a mobile-ticket allocation (a reflex, or unidentified); an on-time share biased by polling (a
  subtraction).
- The ruling that a regression-type stump dies because the joint fit is the standard design (rounds two to four,
  made on paper): withdrawn. The recorded losses L56 to L58 are exactly a run that sees the conditions and keeps them
  as a sensitivity, cuts at a threshold or reads them one at a time, so S_E (the recorded no-fare rate lowered by
  dress, stop order and hours) was prototyped and held: five seeds at corridor level, the joint account at rms 1.4 to
  4.3 per cent against 8 to 43 for every reflex family.
- The inspection world with plain-clothes teams working from a sweep's first hour (the first core of SB with SE):
  CORE PASS on seed 3301 and on three of eight others. The plain-clothes, first-stop, first-hour cell observes the
  reference condition directly, so the cut to it and the own-clean-cell route are unbiased and land the call or the
  component by noise (seeds 3302, 3304, 3307, 3309). A cell that observes the target is a catch waiting for a seed:
  dead as built.
- Fewer plain-clothes rows, or covert sorties confined to the quiet corridors, to starve that cell: the dress effect
  is then weakly identified, the battery's spread on the counters' member rises to 12 to 16 against a worth of 32 to
  34 (1.8 to 3.0 times), and one of nine seeds passes. Dead.
- Plain-clothes pairs joining sweeps late at the same volume of checks (about 600 thousand): no clean cell, but the
  dress by hours variant then moves every corridor by 3.4 to 8.5 per cent and a variant crosses a line on five of
  nine seeds (two pass). Kept in form and rebuilt: pairs join from one hour, three years of checks (2.6 million), a
  level per corridor and band in the fit, hours log-linear with no cap, the least swept corridor as SE's member and
  the heaviest counted as SB's, which passes on 18 of 18 seeds.
- The battery of 24 variants lacked each condition's effect fitted corridor by corridor (the template's pooled
  against per group). Added as four variants (dress, hours, stop order, dress with hours), 28 in all: they move the
  lightly swept corridors most (7.7 per cent on Calder on the shipped seed) and a near member placed at 0.92 crossed
  its line on seed 3302 (5.7 per cent). Both near members now sit at 0.90.
- The miss ceiling at 0.20 with the least swept corridor as SE's member and Fenner as SB's: the larger side of each
  trip, the one-step fix once SB is named, filed the counters' member 0.4 per cent over its line on the shipped seed,
  so the catch check held on the component alone and that route would have earned about 50; SE fixed alone earned
  32 against a ceiling of 33.3. Rejected: the ceiling went to 0.26, which leaves the larger side 11.9 per cent short
  on the counters' member.
- The ceiling at 0.26 with the least swept corridor still SE's member: the cleanest cell's network factor read 2.6
  per cent under the golden on that corridor, inside the component's band (lightly swept corridors resemble the
  cleanest cell), a catch on the component. Rejected: SE's member is now the middle corridor of the rest by sweep
  intensity (Garrow, placed at 1.22), where the cleanest cell's factor reads 17.5 per cent low and the network
  factor 4.2 per cent high.
- The counters' member placed at 1.075 over its line: with the sensor types pooled the family left it 1.1 per cent
  over. Moved to 1.085 (2.0 per cent over under that variant, 6.5 per cent on the golden).
- Final sweep of the configuration on file (ceiling 0.26, members at 1.085 and 1.22, near members at 0.90, 28
  variants): CORE PASS level 4 on seed 3301 and on 14 of seeds 3302 to 3318. Seed 3308 fails one check (the generous
  route earns 52: the network factor lands the inspection member's rate); 3316 fails two (the counters' member worth
  2.9 times a family spread of 14.7; one open member); 3317 fails three (a variant moves the call; worth 2.7 times;
  one open member). Kept, with the seed frozen at 3301 and the three seeds named in the note's Forcing line.
- The first battery, 28 variants picked by hand (12 of the counter fit and 16 of the condition fit, each beside the
  other step's base): the stage 4 judge ran the rebuilds it lacked (linear, power and log curves; the by-corridor
  condition fit joined to a log curve) and found Dunmore's lower edge short of its log curves and one pair over
  Calder's line. Replaced by the cross of the admitted rebuilds (35 by 17, 594 variants), each rebuild admitted or
  refused by a test core.py prints.
- Stop symmetry plus type spread as the counters' falsification statistic: the judge could not rebuild 5.41, 16.26
  or 12.37 from the blocks' words. Replaced by the closing gap and the type disagreement, both defined on the trip
  groups.
- Dunmore's lower edge widened by hand to 173.0 to take the judge's log curves: a band set by hand is not the
  battery's. Every log curve is refused by the printed test (2.02 to 2.84 times the closing gap, type disagreement
  5.2 to 21.8 per 100 against 1.4), and the edge moves to 175.3 from the admitted cross.
- Admission of a condition rebuild at 1 per cent or 0.1 per cent, to keep the logit link in the battery: the
  conventional 5 per cent refuses it (p 0.0038) and its figures sit inside the bands anyway.
- A paired test of the closing gap group by group as the counter step's admission: with 5,651 groups it rejects
  another weighting that moves Holt by 0.4 per cent; kept as stated limits (1.25 on the gap, 5.0 on type, annex A's
  1 per cent at a quiet door), every refused rebuild failing one of them clearly.
- A placement dial moved to open Holt's and Calder's margins (3.0 and 3.2 per cent across the cross): Holt is boxed
  between the golden (6.5 per cent over its line) and the larger-side shortcut (5.8 under), and Calder has to stay
  fundable by an over-correction; the move would rebuild the pack and spend the one re-judge. World held frozen.
- Stop order by step without a level at the third stop (the first battery's variant): not a superset of the
  straight line, and it fitted worse (scaled deviance +43.1). Replaced by a step function that nests the line.
- The network factor weighted by checks (1.773) as the generous route's only setting: the judge's weighting by
  boardings (1.698) lands Garrow's rate. The stronger setting is now the main generous route (46 on both rubrics);
  the other is kept as a setting (29).
- The card's first weight and forcing event (the instrument label and the annual budget round): blocked on the
  guard's re-check of 2026-12-06 against task30 architecture 3, registered 86 seconds earlier by a concurrent draw
  and unseen by either draw's own check. Refiled as a hard-to-measure quantity and the Board's vote at a scheduled
  meeting, with section 3.3 of the policy reworded by the build (Build brief, Addendum 11).
