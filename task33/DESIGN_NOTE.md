# task33: which two districts take the 2027-28 lantern retrofit, on availability the monitoring never logs

Status, 2026-12-08: DESIGN, architecture 2, brought to the client's spec of 2026-12-07 (one recommendation fed by three independent steps, two of them hard). The core is proved in `generator/core.py` (seed 12, `CORE PASS level 4  task33`, about 80 seconds). Nothing is built. Every figure below was printed by that run or by `core.py --sweep`.

## Draw

Subdomain: Reliability & life data analysis (Physical & Environmental Sciences)
Analysis type: Data Quality, Monitoring & Alerting
Answer shape: a ranked list under a cap (the two districts furthest short of their IALA category targets over 2027-28 take the retrofit), fed by three independent steps whose figures are asked district by district; the district figure that combines them is the workbook's ranking and is not graded
Weight: modeling. The last three builds on the board put their weight on measurement (task30) and a hard-to-measure quantity (task3, task31); here the work is three fitted models, two of what the monitoring cannot see and one of how often the lights fail, each carried to a year no record covers. The guard's WARN (`overuse.weight`, modeling as on task32) is answered here: task32 models a forecast from its own history, and nothing in its chain recovers a quantity the record withholds.
Data-native sentence: the authority's availability return is assembled from two monitoring systems that each mis-see a different part of darkness, so the figure on every district is short in two different ways that no single record can correct: an unmonitored light is known dark only from the night a passer-by reports it or a round finds it, and a monitored lantern logs LIT whatever its intensity; and how many outages next year brings depends on each light's structure, which the works plan changes in one district.
Decision: the Corran Harbour Authority retrofits two of its nine navigation districts in 2027-28 with new monitored lanterns sized for the station's winters. The retrofit goes to the two districts furthest short of their availability targets over the year from 1 October 2027, on the IALA availability standard's measure (unavailable hours of darkness over hours of darkness, against the category target: 0.2 per cent for Category 1, 1.0 for Category 2, 3.0 for Category 3).
Members: Harbour Entrance and Main Channel (Category 1, pilotage districts); East Passage (Category 2); Inner Basin, Marina Approach, North Arm, Kelp Bay, Outer Banks and Southern Reach (Category 3).
Decision form: `ranked_list_under_cap`, off `set_over_threshold` and `banded_call_on_figure` as the brief asked.
Independent steps: step 1 (hard, S1) how long an unmonitored outage leaves its light dark; step 2 (hard, S2) the hours a monitored lantern is unavailable; step 3 (demanding, no stump) how often the unmonitored lights fail, by structure, with the works plan. Each step's result is asked for district by district in the decision's words, so the prompt never singles out the two answer districts.
Deliverables: a workbook and a few slides. The slides are for the retrofit decision; no CSV is asked, and no written document. The guard's WARN `repeat.deliverables` (a workbook with slides, as task30) is answered here: it is the house set for a board decision and nothing else in the shell repeats task30.
Forward call: the year from 1 October 2027 is not yet in the record.
People: Lisa Ramirez, Sherry Reid, Kevin Parker (from `guard.py names`).
Guard: `guard.py check` on the re-registered card returns WARN and no BLOCK. `overuse.weight` and `repeat.deliverables`: answered above. `overuse.forum` (executive team): the retrofit is a capital decision the authority's executive takes, and the forum decides nothing in the analysis. `repeat.question_form` (where, as task3): task3 asks where in a different decision form, with different lessons and files. `skeleton.house_lesson` on `device_setting_replay` (ag_task6, ag_task9): those builds are another lane's, neither is accepted, and neither recovers an unrecorded setting from a device's own physics beside a report race.

## Stump screen

Seven candidates went through the twenty-two tests. Two are kept as stumps on different axes (S1 on when, S2 on what); none of the others reached a third stump, so the build is level 4. Under the spec of 2026-12-07 the third independent step is a demanding one with no stump: the outage rate by structure carried to 2027-28 with the works plan, which every careful run makes and which still flips the call when it is skipped.

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| An unmonitored light is dark from the night it fails, not from its report or find; the chance a passer-by reports it rides on the night's traffic, which the ferry's withdrawal cut, and the next round's date | the logged outage, report to repair, is the light's dark time, and a passed round certifies the light lit until the report (N20, N11, L04, L43) | the inspection rounds (found lit or dark) against the nightly AIS counts by class, at the grain of the night | none | kept, S1, step 1, opens North Arm |
| A solar lantern below its battery-save setting runs at 40 per cent of its intensity and logs LIT; each crew set its own pair and nothing records it | a LIT night is an available night, and every lantern runs the maker's setting (N46, L04, L56, L63, L57) | the overnight drop between dusk and dawn volts against the lamp's draw at the capacity the full nights give, at the grain of the lantern night | none | kept, S2, step 2, opens East Passage |
| Next year's battery-save hours depend on next year's weather, not the record's eight winters | the record's own level carried forward (L63) | the station's solar record from 1965 | 1 (a projection on today's level is next to a closed card), 13 (no member of its own) | kept as a supporting step inside S2; the battery refuses the record's level by a printed test |
| Capacity fades a few per cent a year, so the same weather costs more battery-save each year | the lantern is as good as new | the full-intensity nights' drops by age | 2 (one plot of drops by age), 13 | kept as a supporting term inside step 2 |
| Repair waits differ by district and lengthen in winter | one wait for the fleet | the fault reports' repair dates | 2, 9 (worth under three times the spread), 13 | rejected; the battery carries waits from the last three years |
| Buoys dragged off station count as unavailable | a lit buoy is an available buoy | the mooring log | 3 (needs a filed position tolerance), 5 (no second record of position) | rejected; the mooring log ships unused |
| Pilot passages report far more often than general traffic | every passage reports alike | the AIS class split | 2 (the class column is read on sight), 9 | kept as a term of S1 (two report chances); a pooled chance is refused by its test |

## Deep reasoning

Task type: `reliability-life-data` (Reliability analysis: life-data analysis, failure modeling), serving Data Quality, Monitoring & Alerting: the availability a monitoring system reports for a fleet of aids to navigation is wrong in two different ways for two different kinds of light, and the forward availability has to be estimated from life data and device telemetry the record does not read correctly.
Domain test: the results are reliability quantities of a repairable fleet: an outage rate per lit year by structure with a winter excess, a time to detection that is a race between a passer-by's report and the next inspection, a time to repair, and a degraded state (battery-save) whose occupancy follows a charge balance driven by capacity fade, panel yield and the weather. The field's analyst estimates unavailability as rate times time to detect and restore, and a solar lantern's autonomy from its energy balance over the long weather record.
Swap: put pumps, hospital beds or bank branches in the call sentence and it stops making sense, because nothing else is dark until a stranger passing at night notices it, with the chance of noticing set by the night's shipping, and no other device logs its normal status while running at 40 per cent of its output on a battery threshold nobody recorded.
Where the weight sits: steps 1 and 2. The work is long because each unmonitored outage's dark spell has to be rebuilt between known-good points from the inspection rounds and the nightly traffic, and each low lantern's battery-save pair has to be recovered from hundreds of overnight drops at its own fitted capacity and then replayed over the long weather record from its last state. Step 3 is a fitted rate on lit exposure carried through the works plan: shorter, and still the step that flips the call when a run reads last year's logged outages instead.
Layer 1: fault reports keyed twice (the VTS desk and the depot both open one for a mariner's report); inspection rounds entered a day or two after the visit; AIS counts missing on nights the shore receiver was down; telemetry rows missing when the GSM link dropped, and dusk and dawn volts swapped on a firmware batch; aid identifiers with and without the district prefix; the solar record with gaps filled by the station's own flags. None decides a result: every route cleans them the same way.
Not one thing: the strongest single piece is the battery-save reading of LIT. A run that nails it and nothing else lands step 2 and step 3, files Main Channel and North Arm when it also dates outages from the report (step 1 lost alone), and earns 58 on the v6 rubric; it still has step 1's two figures and the call to earn.
One-fact test: the most useful single sentence is "the Swanwick depot's lanterns switch to battery-save at a higher voltage than the maker's"; it rescues R4 and R5 (step 2) once a run fits each lantern's pair, 2 of 8 results, and the call stays wrong while the outages are dated from the report: step 1 lost alone files Harbour Entrance and Main Channel. For S1 the sentence is "an unmonitored light is dark from the night it fails, and the chance of a report rides on the night's traffic"; it rescues R2 and R3 (step 1) once the run fits the race (2 of 8), and step 2 lost alone files Main Channel and North Arm.
Not semantics: every field, unit and clause read correctly gives the logged record, which dates each unmonitored outage from its report or find and counts every LIT night as available; it files Harbour Entrance and Main Channel. The standard's definition of unavailability is read correctly by every route; no record says when a light went dark or which LIT nights ran at 40 per cent.
Not rule application: the availability standard, the lantern datasheet, the inspection plan and the works programme define the measure, the targets, the year, the battery-save intensity and range, next year's rounds and the 18 buoys piled as beacons. Applying all of them leaves the dark spell before each report, the setting each lantern runs on and the rate each structure fails at, which no filed procedure performs.
Estimand: filed in the availability standard (an aid is unavailable on any hour of darkness it does not show its charted character at its nominal range; expected unavailability over the year from 1 October 2027 against the category target; the lantern autonomy assessed over the full solar record of the station) and in the prompt (the year, the year just ended from October 2026 to September 2027, each step's figures by district in the decision's words, the outage rate per lit year authority-wide). See the fork table.
No decoy: no memo, draft or report carries a wrong number. The monthly availability return the authority files is the logged record computed correctly by its own stated method (outage hours from report to repair, LIT as available); it answers a shallower quantity, and the asks for each step's figures by district, the year just ended included, price it on the golden's footing.
No replay: no result re-derives a published figure and no stated number is wrong.
Pinned: every result by the data or a filed convention; the 1,541 admitted rebuilds (128 S1 conventions crossed with 12 S2, and the step-3 counts) file one call, East Passage and North Arm, and the nearest approach of any of them to the line is 0.239 percentage points; each step figure's band is its family's range with a quarter of its width each side, district by district.
Run forecast: R2 and R3 (step 1), method shortcut (the outage dated from the report or the find, or a fixed share of the interval back, in place of the joint fit of the outage rate and the report chance on the traffic) and unfinished chain (the report chance fitted and then held at the record's average traffic, or one chance per district); R4 and R5 (step 2), dismissed own evidence (the battery-save draw seen in the overnight drops and set aside because the status reads LIT, or the maker's setting taken for every lantern); R6, self-confirming check (the record's own availability reproduced); R7 (step 3), method shortcut where a run reads last year's logged outages per district; R8, first story (Harbour Entrance and Main Channel on the logged record).
Strategy label: UNTESTED: no platform round on file prices a device that logs its normal status while degraded on an unrecorded setting, recovered from its own physics (`references/sulfur-strategies.md` has no row for it).
Depth level: 4. Three independent steps, two hard (when an unmonitored light went dark; what LIT means on a low lantern), each with its own fitted estimator on its own records, and one demanding (the outage rate by structure with the works plan); the shortcuts land on eight different wrong pairs (Harbour Entrance with Main Channel; Main Channel with North Arm; Harbour Entrance with Inner Basin; Kelp Bay with North Arm; Inner Basin with North Arm; Harbour Entrance with North Arm; Harbour Entrance with East Passage; Main Channel with East Passage).
Lesson: availability that a monitoring system reports can be wrong in two different ways at once, a failure nobody has seen yet and a degraded state the device itself reports as normal, and each needs its own estimator from a second record at another grain before the fleet can be ranked; no accepted task teaches either lesson and no build on file pairs them.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | the spells between known-good points of every unmonitored light: the fault reports from both desks, the inspection rounds and the repairs on one key, 2,563 outages | assembly and reconciliation | the data (one outage per aid and spell) | exact | narrow look at broad data, where a route keeps one desk's copy of the reports or leaves out the rounds; Right here, since every route assembles both desks and the rounds the same way | - | Step-by-Step only (Independent step 1) |
| R2 | the report chance per general and per pilot passage, fitted with the outage rate by structure and its winter excess on those spells against the nightly traffic | missingness and measurement | the data; SF9, SF10 | the battery's range | method shortcut: the outage dated from the report or the find, or a fixed share of the interval back (N20, L04) | R1 | through Step 1's figures |
| R3 | step 1's result, by district: the average hours an unmonitored outage beginning in 2027-28 leaves its light dark (North Arm 586.0, band 541.0 to 631.2) on last season's traffic and the 2027-28 inspection plan, and the hours the unmonitored lights were dark from October 2026 to September 2027, spells still unseen at the record's end included (North Arm 48,179, band 44,508 to 51,951) | forecasting | SF6, SF7, SF8, SF15, SF19 | each district's band in `## Stump core` | unfinished chain: the report chance held at the record's mean traffic, or one chance per district (N11, L43) | R2 | Step 1 result; Ask 2 (step 1) |
| R4 | each low lantern's battery-save and restore pair, recovered from its overnight drops at its own fitted capacity | missingness and measurement | the data; SF13 | the battery's range | dismissed own evidence: the status reads LIT, so the drop is set aside; or the maker's pair for every lantern (N46, L56, L57) | the telemetry | through Step 2's figures |
| R5 | step 2's result, by district: the monitored lanterns' unavailable hours in 2027-28, battery-save hours replayed over the 62 climate seasons from each lantern's last state with fade, plus lamp faults and disconnects (East Passage 3,081, band 2,842 to 3,389), and from October 2026 to September 2027, the pairs replayed on the recorded dusk volts (East Passage 2,324, band 2,110 to 2,493) | modeling | SF1, SF6, SF12, SF14, SF15 | each district's band in `## Stump core` | unfinished chain: the record's own battery-save level carried forward (L63) | R4 | Step 2 result; Ask 3 (step 2) |
| R6 | the falsification check: each depot's mean drop ratio on the slice of nights from 12.30 to 12.44 V since a dawn under 12.20 V, observed against each pair's prediction | validation | the data | the printed spreads | self-confirming check: the record's own logged availability reproduced (L28) | R4 | Step-by-Step only (Independent step 2) |
| R7 | step 3's result: the authority-wide outage rate per lit year of a beacon (0.456, band 0.417 to 0.497) and a buoy (0.646, band 0.582 to 0.690), and by district the expected outages on unmonitored lights in 2027-28 with the works plan's 18 Outer Banks buoys piled as beacons from 1 December 2027 (Outer Banks 20.2, band 19.1 to 21.1) | forecasting | SF16, SF17, SF18 | each district's band in `## Stump core` | method shortcut: last year's logged outages per district (4 of nine districts inside their bands) or the record's logged outages a year (6 of nine); a careful run fits the rate by structure on lit exposure and applies the plan, so Right in the careful column | R1; independent: the fault log's outages by structure on lit light-nights and the works programme | Step 3 result; Ask 1 (step 3) |
| R8 | the nine districts against their targets (the Combine, not graded), ranked, the top two named | synthesis | SF4, SF5 | each district's family range | first story: the logged return's Harbour Entrance and Main Channel (L63) | R3, R5, R7 | Recommendation |

Carry-forward: step 1's two figures move with S1 alone, step 2's with S2 alone, and step 3's with no stump (core.py's pair test: every figure of one step is earned with the other step's stump lost). No figure is graded across steps: the district figure needs all three steps and is the Combine, never asked for; only the call is graded on it.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| The dark spell before an unmonitored light is reported or found | constructed by the simulated process (an outage, a report chance per passage in sight, the inspection rounds) | no: every unmonitored light in every district, longest where traffic is thin and rounds are seasonal | modelling (the fault report carries the report or find date only; the rounds and the nightly traffic carry the rest) | modelling: the outage rate and the report chance fitted jointly on the spells between known-good points, carried to next year's traffic and rounds | keep (step 1) |
| The ferry's withdrawal in May 2024 | an operating change, plain in the AIS counts | no: three districts' traffic falls and two others' grows by the leisure trend | one plot of the nightly counts | modelling once the report chance rides on traffic; it is why a constant chance per district fails | texture with a job to do |
| Battery-save logged as LIT | constructed by the simulated process (the controller's threshold, the charge balance) | no: every monitored lantern that ran low, in every district | modelling (the status column reads LIT; the overnight drop carries the draw) | modelling: each low lantern's pair recovered from its drops at its own fitted capacity, then the year replayed over the solar record | keep (step 2) |
| Each crew's own battery-save setting | constructed (no register of settings) | no: every crew, the factory pair kept by some | modelling (the fitted pairs cluster by crew) | part of the battery-save fit | keep (step 2) |
| Capacity fade and panel yield | constructed by the simulated process | no: every lantern | modelling on the full-intensity nights | modelling: each lantern's capacity by age fitted on its own full-intensity nights (an exponential fade, the straight line refused by its test) and its yield on its charging days; inputs to step 2's replay, never the call alone | supporting terms inside step 2 |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 the spells between known-good points | Missed | Right | Right |
| R2 the report chance with the outage rate | Missed | Missed | Right |
| R3 step 1's figures by district | Missed | Missed | Right |
| R4 each low lantern's pair | Missed | Missed | Right |
| R5 step 2's figures by district | Missed | Missed | Right |
| R6 the falsification check | Missed | Missed | Right |
| R7 step 3's rates and counts | Partly | Right | Right |
| R8 the ranking and the call | Missed | Missed | Right |
| Roughly | 0.5 of 8 | 2 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (the build writes effort.json; at design the columns are core.py's lattice: the quick pass is the authority's monthly return read raw with last year's logged outages, the careful but hurried pass is the reflex route)
Largest single hint: "the Swanwick depot's lanterns switch to battery-save at a higher voltage than the maker's"; it rescues R4 and R5 (step 2) once a run fits each lantern's pair, 2 of 8 results, and leaves the call wrong while the outages are dated from the report (step 1 lost alone files Harbour Entrance and Main Channel and earns 58)
Pair estimate: 30 on the v6 rubric at design (the careful but hurried pass, which is the reflex route: steps 1 and 2 lost, step 3 and instruction following earned); the rigorous standard route and the four run routes 30 each, K5's best simple estimator 44, a run that wins one hard step alone 58 (the client's one-step-lost band); effort.py computes the pair on the cut pack

## Stump core

`generator/core.py`, seed 12, exit 0, last line `CORE PASS level 4  task33`, about 80 seconds under `corelib` v6. What core.py printed on seed 12 (the world, the battery's admissions, each step's figures by district with their bands, every route's landed counts and v6 score, the alternative paths, the steps left out alone and in pairs, the K rows and every corelib row):

```
World: 836 aids, 586 unmonitored lights and 250 monitored lanterns (68 with a panel-to-draw ratio under 1.5, 63 with a battery-save night in the record); 2563 unmonitored outages in the record (2296 reported, 267 found at a round), 1249 lantern faults; 730500 lantern nights; works plan: 18 of Outer Banks's unmonitored buoys piled as beacons from 2027-12-01
Battery: 128 S1 conventions crossed with 12 S2 conventions; step families: mdt 128, win 32, mon 12, monw 12, cnt 37, rates 36
Battery admissions (a rebuild is admitted unless its own test refuses it)
  S1  outage rate with a Category 3 factor (freer)                   stat 0.01  admitted
  S1  one report chance for pilots and other traffic (pooled)        stat 59.65  refused
  S1  no winter excess (pooled)                                      stat 421.04  refused
  S1  winter excess peaking 15 nights earlier                        stat 21.42  refused
  S1  winter excess peaking 15 nights later                          stat 32.64  refused
  S1  fit on 2021-10 to 2027-09 only                                 stat 0.66  admitted
  S1  fit on 2019-10 to 2025-09 only                                 stat 0.65  admitted
  S1  each fitted rate at either end of its 90 per cent interval     stat 2.92  admitted
  S1  traffic from the last 24 months                                stat 3.10  refused
  S1  traffic from the last 36 months                                stat 4.20  refused
  S1  traffic from the last 96 months                                stat 21.95  refused
  S1  traffic from the last 6 months                                 stat 15.14  refused
  S1  repair waits from the last 3 years                             stat 1.59  admitted
  S1  repaired-on-the-spot share from the last 3 years               stat 0.01  admitted
  S2  climate seasons other than the station's full record                      refused
  S2  each district's battery-save hours at either end of its 90 per stat 2.71  admitted
  S2  full nights cut at 12.75 and 12.40 V                           stat 0.66  admitted
  S2  capacity falling in a straight line                            stat 4.04  refused
  S2  the record's own level of battery-save hours carried forward   stat 13.85  refused
  S2  yield from days that could not have passed 12.65 V             stat 0.90  admitted
  S2  battery-save pair on a 0.02 V grid                             stat 31.17  refused

Step figures by district: golden [band] truth
  R1 hours dark per unmonitored outage beginning in 2027-28
    Harbour Entrance       63.3  [      53.3       74.2]  earned       48.2 to       79.6  truth       59.2
    Main Channel           69.2  [      57.4       82.3]  earned       51.5 to       88.9  truth       60.8
    Inner Basin           180.9  [     166.8      194.7]  earned      159.8 to      201.6  truth      164.7
    East Passage          316.6  [     285.2      349.0]  earned      269.6 to      365.2  truth      319.5
    Marina Approach       193.5  [     180.5      206.3]  earned      173.9 to      212.7  truth      191.7
    North Arm             586.0  [     541.0      631.2]  earned      518.5 to      653.8  truth      590.3
    Kelp Bay              188.6  [     171.7      206.3]  earned      163.3 to      215.1  truth      184.6
    Outer Banks           125.0  [     117.8      133.1]  earned      114.2 to      137.1  truth      122.0
    Southern Reach        275.8  [     259.1      294.6]  earned      250.7 to      304.0  truth      263.7
  R1 hours the unmonitored lights were dark, October 2026 to September 2027
    Harbour Entrance      811.2  [     673.9      962.2]  earned      605.3 to     1037.7  truth      762.7
    Main Channel          886.4  [     740.6     1046.4]  earned      667.7 to     1126.4  truth      804.6
    Inner Basin          1763.1  [    1643.0     1885.6]  earned     1583.0 to     1946.9  truth     1767.7
    East Passage         1012.6  [     906.7     1123.6]  earned      853.8 to     1179.2  truth      968.6
    Marina Approach     14476.8  [   13582.8    15386.1]  earned    13135.8 to    15840.8  truth    14190.8
    North Arm           48179.3  [   44508.4    51950.9]  earned    42673.0 to    53836.8  truth    47210.2
    Kelp Bay            12104.4  [   11074.9    13182.4]  earned    10560.2 to    13721.4  truth    11408.7
    Outer Banks          2251.1  [    2138.3     2368.5]  earned     2081.9 to     2427.2  truth     2184.0
    Southern Reach       7991.9  [    7602.0     8377.6]  earned     7407.1 to     8570.4  truth     7608.9
  R2 hours the monitored lanterns are unavailable in 2027-28
    Harbour Entrance     1217.4  [    1022.7     1367.7]  earned      925.3 to     1442.8  truth     1278.0
    Main Channel         1461.8  [    1245.5     1698.6]  earned     1137.3 to     1817.0  truth     1610.4
    Inner Basin          3924.8  [    3665.1     4286.2]  earned     3535.3 to     4466.9  truth     3747.2
    East Passage         3081.4  [    2842.2     3388.6]  earned     2722.6 to     3542.2  truth     3169.7
    Marina Approach      4939.3  [    4667.5     5307.2]  earned     4531.6 to     5491.1  truth     4915.7
    North Arm             540.3  [     276.7      869.2]  earned      145.0 to     1033.6  truth      453.2
    Kelp Bay             4254.5  [    4011.2     4568.6]  earned     3889.5 to     4725.7  truth     4361.1
    Outer Banks          5812.4  [    5544.2     6093.7]  earned     5410.1 to     6234.4  truth     5781.4
    Southern Reach       5422.5  [    5134.7     5823.0]  earned     4990.9 to     6023.2  truth     5635.3
  R2 hours the monitored lanterns were unavailable, October 2026 to September 2027
    Harbour Entrance     1058.1  [     973.5     1135.9]  earned      931.3 to     1174.9  truth     1062.9
    Main Channel         1156.9  [    1136.5     1211.8]  earned     1122.2 to     1239.3  truth     1111.3
    Inner Basin          3355.6  [    3235.2     3443.7]  earned     3175.0 to     3487.8  truth     3481.9
    East Passage         2324.2  [    2109.6     2492.9]  earned     2002.3 to     2577.2  truth     2214.3
    Marina Approach      4220.1  [    3995.5     4438.4]  earned     3883.2 to     4547.5  truth     4220.7
    North Arm             354.4  [     335.5      358.2]  earned      326.1 to      365.0  truth      339.3
    Kelp Bay             4311.1  [    4187.6     4420.9]  earned     4125.9 to     4475.7  truth     4199.8
    Outer Banks          5442.8  [    5333.6     5521.7]  earned     5279.0 to     5606.0  truth     5442.3
    Southern Reach       5091.0  [    4952.7     5486.9]  earned     4883.5 to     5684.8  truth     5077.6
  R3 outages on unmonitored lights in 2027-28
    Harbour Entrance       11.8  [      11.0       12.4]  earned       10.6 to       12.7  truth       12.2
    Main Channel           12.0  [      11.1       12.6]  earned       10.7 to       13.0  truth       12.5
    Inner Basin            10.3  [       9.6       10.9]  earned        9.3 to       11.2  truth       10.4
    East Passage            6.3  [       5.7        6.7]  earned        5.4 to        6.9  truth        6.6
    Marina Approach        82.9  [      77.7       86.8]  earned       75.1 to       88.7  truth       85.7
    North Arm              89.3  [      80.1       93.8]  earned       75.5 to       96.0  truth       91.7
    Kelp Bay               66.8  [      62.7       69.6]  earned       60.6 to       71.0  truth       68.6
    Outer Banks            20.2  [      19.1       21.1]  earned       18.5 to       21.5  truth       20.8
    Southern Reach         33.4  [      31.0       35.2]  earned       29.8 to       36.0  truth       34.7
  R3 outages per lit year, fixed beacon 0.456 [0.417 0.497] truth 0.450
  R3 outages per lit year, floating buoy 0.646 [0.582 0.690] truth 0.680
  the works plan moves Outer Banks' 2027-28 outages from 23.3 to 20.2

District figures (the Combine, percentage points over target; not graded), what each route lands of each step figure (districts of 9), its v6 score and its call
                      Harbou Main C Inner  East P Marina North  Kelp B Outer  Southe   R1a R1b R2a R2b R3n  rates  v6  ent  call
truth                   0.96   1.17   0.50   1.54  -0.35   3.93  -0.02  -0.33   0.41     9   9   9   8   9    yes 100   98  East Passage, North Arm
golden                  0.93   1.12   0.71   1.44  -0.40   3.71  -0.05  -0.33   0.38     9   9   9   9   9    yes 100  100  East Passage, North Arm
S1                      0.75   0.92  -0.32   0.56  -2.10  -2.39  -1.79  -0.77  -1.39     0   0   9   9   9    yes  58   58  Harbour Entrance, Main Channel
S2                      0.43   0.58  -1.64   0.21  -0.92   3.68  -0.74  -1.98  -0.73     9   9   1   1   9    yes  58   61  Main Channel, North Arm
S1+S2                   0.25   0.38  -2.67  -0.67  -2.63  -2.41  -2.49  -2.42  -2.50     0   0   1   1   9    yes  30   33  Harbour Entrance, Main Channel
rigorous                0.87   0.60   0.30  -0.20  -0.64  -1.84  -1.80  -1.10  -1.08     2   0   5   1   9    yes  30   42  Harbour Entrance, Main Channel
generous                5.94   5.05   6.75   7.54   6.39  16.76  19.62   3.86   4.43     0   0   0   0   9    yes  30   30  North Arm, Kelp Bay
calibrated              0.90   0.59   0.98  -0.22   0.30  -0.49  -1.58  -1.06   0.42     2   1   5   3   9    yes  30   47  Harbour Entrance, Inner Basin
hedge                   0.25   0.38  -2.67  -0.67  -2.63  -2.41  -2.49  -2.42  -2.50     0   0   1   1   9    yes  30   33  Harbour Entrance, Main Channel
cutoff                  1.11   0.38   1.59  -0.67   0.96  -1.26  -1.55  -1.63  -0.94     1   1   2   1   9    yes  30   38  Harbour Entrance, Inner Basin
k5                      0.63   0.60  -0.56   0.51  -0.19   0.30  -1.48  -0.63  -0.31     1   1   1   9   9    yes  44   48  Harbour Entrance, Main Channel
one_fact_S1             2.83   2.69   1.92   3.80   1.86   7.44   9.47   1.31   1.34     0   1   9   9   9    yes  58   59  North Arm, Kelp Bay
one_fact_S2             0.91   0.80   0.70   0.67  -0.39   3.70  -0.06  -1.04  -0.10     9   9   5   1   9    yes  58   67  Harbour Entrance, North Arm
over_S1                 4.83   4.41   4.10   6.56   5.72  16.62  18.90   3.29   3.98     0   0   9   9   9    yes  58   58  North Arm, Kelp Bay
over_S2                 2.05   1.76   3.36   2.43   0.28   3.85   0.67   0.24   0.83     9   9   0   0   9    yes  58   58  Inner Basin, North Arm
hw S1 won, S2 at the m  0.91   0.80   0.70   0.67  -0.39   3.70  -0.06  -1.04  -0.10     9   9   5   1   9    yes  58   67  Harbour Entrance, North Arm
hw S1 won, S2 as one f  0.89   0.79   0.64   0.65  -0.41   3.70  -0.08  -1.07  -0.12     9   9   5   3   9    yes  58   70  Harbour Entrance, North Arm
hw S2 won, S1 dated ha  2.83   2.69   1.92   3.80   1.86   7.44   9.47   1.31   1.34     0   1   9   9   9    yes  58   59  North Arm, Kelp Bay
hw S2 won, S1 by preva  0.95   0.92   1.05   0.56   0.32  -0.48  -1.55  -0.32   0.92     2   1   9   9   9    yes  58   62  Harbour Entrance, Inner Basin
hw S2 won, S1 as a con  1.05   0.95   0.86   1.39   0.10   0.32  -1.15  -0.17  -0.00     1   1   9   9   9    yes  58   61  Harbour Entrance, East Passage
hw S2 won, S1 on the r  0.90   1.09   0.56   1.36  -0.78  -0.16  -0.89  -0.22  -0.23     3   9   9   9   9    yes  71   76  Main Channel, East Passage
hw S1 won, S2 pair rig  0.52   0.77  -0.71   0.56  -0.68   3.68  -0.38  -0.78   0.08     9   9   1   9   9    yes  71   73  Main Channel, North Arm

Alternative paths: valid routes (variants of the battery, inside every band) and wrong approaches, by district
                                                                         Harbour  Main Cha Inner Ba East Pas Marina A North Ar Kelp Bay Outer Ba Southern  in band
  mdt   the joint fit on 2021-10 to 2027-09 only, traffic 12 months          61.8     67.4    177.2    308.0    189.9    573.4    184.0    123.1    271.3  9
  mdt   the golden's joint fit, traffic 12 months, waits from 3 years        62.9     68.7    180.3    316.2    193.1    585.3    188.6    125.6    277.8  9
  win   the joint fit on 2021-10 to 2027-09 only                            789.7    864.9   1731.0    982.2  14230.6  47116.2  11827.0   2220.5   7883.0  9
  win   a Category 3 factor on the outage rate                              811.3    886.5   1763.0   1013.6  14475.7  48167.5  12103.5   2251.1   7991.3  9
  mon   cut (12.75, 12.4), exp, yield ceiling 12.72, step 0.01, fitted     1218.0   1474.1   4040.6   3097.4   5014.1    546.5   4299.1   5837.2   5440.3  9
  mon   cut (12.7, 12.32), exp, yield ceiling 12.65, step 0.01, fitted     1166.8   1406.7   3910.3   3081.2   4969.1    523.3   4277.1   5800.6   5516.9  9
  monw  cut (12.75, 12.4), exp, yield ceiling 12.72, step 0.01, fitted p   1058.1   1157.0   3361.3   2353.4   4220.2    354.4   4311.5   5442.8   5091.0  9
  monw  cut (12.7, 12.32), exp, yield ceiling 12.65, step 0.01, fitted p   1058.1   1156.9   3355.6   2324.2   4220.1    354.4   4311.1   5442.8   5091.0  9
  cnt   simple, lit nights, whole record                                     11.3     11.5      9.9      6.0     79.6     85.7     64.2     19.5     32.1  9
  cnt   the count on the nights a light is lit                               11.7     11.9     10.1      6.0     80.8     82.4     65.2     19.9     32.1  9
  cnt   the joint fit on 2021-10 to 2027-09 only                             11.7     11.9     10.3      6.2     82.5     89.0     66.6     20.2     33.1  9
  rates simple, lit nights, whole record                                 beacon 0.438, buoy 0.620
  rates the joint fit on 2021-10 to 2027-09 only                         beacon 0.461, buoy 0.638
  mdt   wrong: the monthly return read raw                                   36.6     39.8     24.7     27.2     27.9     48.2     39.6     56.8     47.1  0
  win   wrong: the monthly return read raw                                  479.9    515.7    255.1     74.3   2441.6   3628.0   2542.5   1140.8   1469.6  0
  mon   wrong: the monthly return read raw                                  350.6    528.0    268.5    524.8    698.4    345.6    293.1    664.2    608.2  1
  monw  wrong: the monthly return read raw                                  361.2    519.1    666.0    587.2   1152.5    339.3    786.9    628.2    561.3  1
  mdt   wrong: a survival model of time to report, by district               57.3     39.8    120.7     27.2    169.2     96.4     40.2    115.6    149.1  2
  win   wrong: a survival model of time to report, by district             1070.6    515.7    473.4     74.3   6667.1   6694.4   2542.5   1140.8   5133.8  0
  mon   wrong: the maker's setting on every lantern                        1179.0    903.5   3905.6   1487.8   4950.4    504.6   4203.6   3594.9   3332.1  5
  monw  wrong: the maker's setting on every lantern                         914.8    519.1   3555.1    587.2   4552.3    339.3   4566.0    628.2    561.3  1
  cnt   wrong: last year's logged outages                                    14.0     13.0     10.0      3.0     71.0     82.0     65.0     18.0     32.0  4
  cnt   wrong: the record's logged outages a year                            11.9     11.9      8.6      5.9     81.0     82.3     66.0     24.2     29.2  6
  cnt   wrong: the fitted rates with no works plan                           11.8     12.0     10.3      6.3     82.9     89.3     66.8     23.3     33.4  8

Steps left out alone and in pairs (step 1: outages dated from the report or the find; step 2: LIT counted lit; step 3: last year's logged outages in place of the expected count), the district figures and the call
step 1 left out           0.75   0.92  -0.32   0.56  -2.10  -2.39  -1.79  -0.77  -1.39   0 0 9 9 9   58  Harbour Entrance, Main Channel
step 2 left out           0.43   0.58  -1.64   0.21  -0.92   3.68  -0.74  -1.98  -0.73   9 9 1 1 9   58  Main Channel, North Arm
step 3 left out           1.01   1.16   0.68   0.94  -0.68   3.16  -0.11  -0.42   0.29   9 9 9 9 4   65  Main Channel, North Arm
steps 1 and 2 left out    0.25   0.38  -2.67  -0.67  -2.63  -2.41  -2.49  -2.42  -2.50   0 0 1 1 9   30  Harbour Entrance, Main Channel
steps 1 and 3 left out    0.80   0.94  -0.33   0.52  -2.14  -2.43  -1.81  -0.81  -1.40   0 0 9 9 4   38  Harbour Entrance, Main Channel
steps 2 and 3 left out    0.51   0.62  -1.67  -0.29  -1.21   3.14  -0.80  -2.07  -0.82   9 9 1 1 4   38  Main Channel, North Arm
all three left out        0.30   0.40  -2.67  -0.71  -2.67  -2.46  -2.50  -2.46  -2.51   0 0 1 1 4   10  Harbour Entrance, Main Channel
family lo               0.81   0.99   0.53   1.29  -0.53   3.19  -0.23  -0.42   0.23
family hi               1.04   1.28   0.96   1.62  -0.24   4.17   0.15  -0.22   0.58
1541 variants; the call's nearest approach under the family 0.239 points

PASS  K1 control groups read neither stump's quantity North Arm's monitored lights against its unmonitored (the same outages, seen the night they fail) read its unmonitored dark hours in 2027-28 as 1451 h (earned 44795 to 60032); East Passage's lanterns that never ran low against those that did read its monitored unavailable hours as 0 h (earned 2723 to 3542)
PASS  K2 each stump misses on both sides           S1 lost lands R1 on 0 and 0 districts, below; over-corrected (from the last known good) on 0 and 0, above; North Arm 4302 and 154173 h against 44795 to 60032. S2 lost lands R2 on 1 and 1, below; at the top of the range on 0 and 0, above; East Passage 525 and 5134 h against 2723 to 3542
PASS  K3 rules of thumb miss each stump's quantity North Arm at the report or the find 4302, half way 81742, the last known good 154173, finds half way, reports as logged 8612, finds from the last known good, reports as logged 13383; East Passage at the maker's setting 1488, the top of the range 5134, dawn volts under 12.00 525, dawn volts under 12.10 525, dawn volts under 12.30 1848, the middle of the range 2371; every setting misses; no hedge strength lands both
PASS  K4 no single strength files the call         S1 placed a share f of the interval back, S2 right: 19 settings, 0 file the call; both corrections at a fraction h: 9 settings, 0 file the call; one pair for every lantern, S1 right: 45 settings, 0 file the call
PASS  K5 the best simple estimator                 a constant report chance per district and the record's battery-save level carried forward files Harbour Entrance, Main Channel and earns 44 on the v6 rubric
PASS  K6 every truth inside its band               the world's own figures earn every item (seven or more of nine districts inside each band, the rates inside theirs); R1 mdt: Inner Basin outside its band, 8 of 9 inside; R2 monw: Main Channel, Inner Basin outside its band, 7 of 9 inside; the S1 fit from two starts lands North Arm's dark hours 52326 and 52326; a restart from the optimum moves the fit's log-likelihood by 5.4e-09; the year just ended is graded on the posterior at the world's own rates (the hours realized: 690 757 668 1490 13261 41721 13127 1921 7572)
PASS  K7 members                                   9 districts
PASS  K8 S1 identified by                          the inspections that found a light dark or lit, against the traffic logged each night it could have been reported, give the report chance per passage; every two-group comparison logs both groups from the report, so the nights before it are missing on both sides
PASS  K8 S2 identified by                          each lantern's overnight drop falls to the battery-save draw below its setting and recovers past its restore, given the capacity fitted on its full nights; both depots log LIT either way, so no comparison of logged hours sees the setting
PASS  K halfway routes miss the call               S1 won, S2 at the maker's setting: wrong call, 58; S1 won, S2 as one fitted pair for the fleet: wrong call, 58; S2 won, S1 dated half way: wrong call, 58; S2 won, S1 by prevalence over incidence: wrong call, 58; S2 won, S1 as a constant report chance per district: wrong call, 58; S2 won, S1 on the record's mean traffic: wrong call, 71; S1 won, S2 pair right and the record's level carried forward: wrong call, 71; one_fact_S1: wrong call, 58; one_fact_S2: wrong call, 58; hedge:50 per cent of the full correction: wrong call, 30

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| East Passage | top-k | 1.439 | 0.182 | -0.6654 | -0.6654 | -0.2023 | S2 |
| Harbour Entrance | top-k | 0.9342 | 0.127 | 0.2517 | 0.2517 | 0.8706 | forced |
| Inner Basin | top-k | 0.7093 | 0.246 | -2.665 | -2.665 | 0.3 | forced |
| Kelp Bay | top-k | -0.0513 | 0.203 | -2.486 | -2.486 | -1.795 | forced |
| Main Channel | top-k | 1.123 | 0.159 | 0.3804 | 0.3804 | 0.5971 | forced |
| Marina Approach | top-k | -0.3952 | 0.151 | -2.626 | -2.626 | -0.6443 | forced |
| North Arm | top-k | 3.705 | 0.516 | -2.411 | -2.411 | -1.844 | S1 |
| Outer Banks | top-k | -0.3252 | 0.109 | -2.418 | -2.418 | -1.097 | forced |
| Southern Reach | top-k | 0.3779 | 0.199 | -2.497 | -2.497 | -1.081 | forced |

| Run route | Call | East Passage | Harbour Entrance | Inner Basin | Kelp Bay | Main Channel | Marina Approach | North Arm | Outer Banks | Southern Reach |
|---|---|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | -0.2205 | 0.9026 | 0.9794 | -1.576 | 0.5905 | 0.3029 | -0.4856 | -1.064 | 0.4173 |
| cutoff | wrong | -0.6654 | 1.106 | 1.587 | -1.545 | 0.3804 | 0.9566 | -1.259 | -1.625 | -0.9425 |
| generous | wrong | 7.543 | 5.942 | 6.745 | 19.62 | 5.046 | 6.395 | 16.76 | 3.857 | 4.43 |
| hedge | wrong | -0.6654 | 0.2517 | -2.665 | -2.486 | 0.3804 | -2.626 | -2.411 | -2.418 | -2.497 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|
| R1 hours dark per unmonitored outage beginning in 2027-28 | R1 | 9 | 7.333 to 9 | moves | - | lost |
| R1 hours the unmonitored lights were dark, October 2026 to September 2027 | R1 | 9 | 7.333 to 9 | moves | - | lost |
| R2 hours the monitored lanterns are unavailable in 2027-28 | R2 | 9 | 7.333 to 9 | - | moves | lost |
| R2 hours the monitored lanterns were unavailable, October 2026 to September 2027 | R2 | 9 | 7.333 to 9 | - | moves | lost |
| R3 outages on unmonitored lights in 2027-28 | R3 | 9 | 7.333 to 9 | - | - | earned |
| R3 outages per lit year, fixed beacon | R3 | 0.4557 | 0.4165 to 0.4965 | - | - | earned |
| R3 outages per lit year, floating buoy | R3 | 0.6462 | 0.5823 to 0.6899 | - | - | earned |

| Step | Stumps | Share |
|---|---|---|
| R1 | S1 | 27.5 |
| R2 | S2 | 27.5 |
| R3 | none (demanding) | 20.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | wrong | 58 |
| R2 lost alone | wrong | 58 |
| R1 and R2 lost | wrong | 30 |
| reflex route (every stump lost) | wrong | 30 |
| rigorous standard route | wrong | 30 |
| calibrated run route | wrong | 30 |
| cutoff run route | wrong | 30 |
| generous run route | wrong | 30 |
| hedge run route | wrong | 30 |

PASS  shape                                    9 members, 2 stumps (two or more of each)
PASS  golden files the truth's call            golden ('East Passage', 'North Arm'), truth ('East Passage', 'North Arm')
PASS  variant battery                          1541 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: East Passage, Harbour Entrance, Main Channel, North Arm
PASS  stump S1                                 dropped alone moves its member North Arm (worth 6.09, 11.8 times the family's spread 0.516); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone moves its member East Passage (worth 1.23, 6.7 times the family's spread 0.182); fixed alone on the reflex route still misses
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   2 distinct wrong calls across the lattice, 2 among the single drops
PASS  falsification check                      golden off by 0.0151; rivals off by no battery-save 0.182, one pair for every lantern at the fleet's median fitted pair 0.182, the maker's setting 0.182, the top of the range 0.181
PASS  run routes listed                        the four routes the runs take are implemented: calibrated, cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: calibrated ('Harbour Entrance', 'Inner Basin'); cutoff ('Harbour Entrance', 'Inner Basin'); generous ('Kelp Bay', 'North Arm'); hedge ('Harbour Entrance', 'Main Channel'); with 88 further settings, every one wrong
PASS  stump S1 two-sided                       lost alone and over-corrected alone both file a wrong call (over: ('Kelp Bay', 'North Arm'))
PASS  stump S2 two-sided                       lost alone and over-corrected alone both file a wrong call (over: ('Inner Basin', 'North Arm'))
PASS  stumps on different axes                 axes: what, when
PASS  three or more independent steps, two or more hard 3 steps, 2 hard (R1 hard: S1; R2 hard: S2; R3 demanding: no stump)
PASS  graded figures by step                   every figure in one step; criteria per step: R1 2, R2 2, R3 2
PASS  every graded figure banded by the battery each figure's band holds its twelve or more variants
PASS  steps independent (the pair test in arithmetic) no figure moves with another step's stump
PASS  each hard step falls with its own stump  each hard step loses half its points or more when its stumps are lost
PASS  points shape                             shares R1 27.5, R2 27.5, R3 20.0 (20 to 30, never above 30; total 75.0, about 75); largest item 13.8 (under 20)
PASS  one hard step lost (the client's 0.60 to 0.75) R1 lost alone earns 58; R2 lost alone earns 58 (by the client's construction one missed step never clears the bar; the run must miss two)
PASS  two hard steps lost, the run lands under the bar R1+R2 lost earns 30 (45 or under; the bar is under 50 and the review reads the strongest run)
PASS  the reflex route on the v6 rubric        every stump lost earns 30 (35 or under; 10 of it is instruction following)
PASS  one stump fixed alone earns more, a third at most S1 fixed alone earns 58; S2 fixed alone earns 58
PASS  the rigorous standard route on the v6 rubric it earns 30 (45 or under: the most rigorous standard design misses two hard steps)
PASS  the calibrated route on the v6 rubric    it earns 30 (45 or under; the review reads the strongest run)
PASS  the cutoff route on the v6 rubric        it earns 30 (45 or under; the review reads the strongest run)
PASS  the generous route on the v6 rubric      it earns 30 (45 or under; the review reads the strongest run)
PASS  the hedge route on the v6 rubric         it earns 30 (45 or under; the review reads the strongest run)
PASS  stump S1 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R1 (the step stays hard once named)
PASS  stump S2 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R2 (the step stays hard once named)
PASS  open members opened by different stumps  2: North Arm by S1; East Passage by S2
CORE PASS level 4  task33
```

`python3 core.py --sweep`, run once as a report (seeds 11 to 18; the call is the only row that would block, and it holds on all eight):

```
seed 11  level 4  call East Passage, North Arm (truth same)  nearest approach 0.291  S1+S2 30, rigorous 30, generous 30, calibrated 30, hedge 30, cutoff 30, k5 44  (90 s)  failing: K halfway routes miss the call
seed 12  level 4  call East Passage, North Arm (truth same)  nearest approach 0.239  S1+S2 30, rigorous 30, generous 30, calibrated 30, hedge 30, cutoff 30, k5 44  (86 s)
seed 13  level 4  call East Passage, North Arm (truth same)  nearest approach 0.200  S1+S2 30, rigorous 30, generous 30, calibrated 30, hedge 30, cutoff 30, k5 44  (91 s)  failing: K6 every truth inside its band; K halfway routes miss the call
seed 14  level 4  call East Passage, North Arm (truth same)  nearest approach 0.330  S1+S2 30, rigorous 30, generous 30, calibrated 30, hedge 30, cutoff 30, k5 44  (122 s)  failing: K halfway routes miss the call
seed 15  level 4  call East Passage, North Arm (truth same)  nearest approach 0.061  S1+S2 30, rigorous 30, generous 30, calibrated 30, hedge 30, cutoff 30, k5 44  (87 s)  failing: K6 every truth inside its band
seed 16  level 4  call East Passage, North Arm (truth same)  nearest approach 0.293  S1+S2 30, rigorous 30, generous 30, calibrated 30, hedge 30, cutoff 30, k5 44  (84 s)  failing: K6 every truth inside its band; K halfway routes miss the call
seed 17  level 4  call East Passage, North Arm (truth same)  nearest approach 0.264  S1+S2 30, rigorous 30, generous 30, calibrated 30, hedge 30, cutoff 30, k5 44  (91 s)
seed 18  level 4  call East Passage, North Arm (truth same)  nearest approach 0.313  S1+S2 30, rigorous 30, generous 30, calibrated 30, hedge 30, cutoff 30, k5 58  (103 s)  failing: K3 rules of thumb miss each stump's quantity; K5 the best simple estimator; K halfway routes miss the call
SWEEP 2 of 8 seeds pass every row; calls: East Passage, North Arm on 8
```

Unobserved part: each district's unavailable hours of darkness in 2027-28. No record holds two parts of it: the nights an unmonitored light is dark before a mariner, a pilot or a round notices it (the fault report carries the report or find, never the night it went dark), and the nights a monitored lantern runs in battery-save at 40 per cent (its status reads LIT, and no register holds the setting it switches at). Both reach a year no record covers, and so does the third part, how many outages next year brings once 18 of Outer Banks' buoys are piled as beacons.
Instruments: the fault reports see each unmonitored outage from its report or find to its repair (blind before the report; read raw they file 48.2 hours a outage and 3,628 hours dark in the year just ended for North Arm, against 586.0 and 48,179). The inspection rounds see each unmonitored light lit or dark on the visit night (blind between visits). The AIS counts see the traffic that could report a dark light, night by night and by class (blind to whether anyone did). The telemetry sees each lantern's dusk and dawn volts and LIT or FAULT (blind to intensity; read raw it files 524.8 hours for East Passage's monitored lanterns in 2027-28 and 587.2 in the year just ended, the logged faults and disconnects only). The solar record sees 62 years of daily exposure (blind to the lanterns). The datasheet gives the draw at full and at 40 per cent, the factory pair and the adjustable range (blind to any lantern's own pair). The works programme names the 18 buoys and the date (blind to the rate either structure fails at).
Referee: none is shipped. No slice of the files observes when an outage began or which LIT nights were dimmed, so the calibrated route has nothing to calibrate on end to end; the falsification slice (each depot's mean overnight drop over its full-intensity drop on nights whose dusk volts sit between 12.30 and 12.44 V since a dawn under 12.20 V) is the check: the golden's pairs miss the slice's observed drop ratios by 0.0151, and every rival by 0.181 to 0.182 (no battery-save, one pair for every lantern at the fleet's median fitted pair, the maker's setting, the top of the range).
Strongest standard route: step 1: a survival model of the time from the last known-good point to the report or find, with the find as interval-censored, fitted by district and carried forward at the record's rates (the rigorous route): North Arm 96.4 hours a outage (band 541.0 to 631.2) and 6,694 hours dark in the year just ended (band 44,508 to 51,951), two and none of nine districts inside, refuted by the AIS counts (the report chance per passage is one figure across districts once traffic is in the model, and North Arm's traffic in the last three seasons is under half the record's earlier level). Step 2: the telemetry's FAULT nights plus every night whose dawn volts fall under the maker's battery-save setting (the rigorous route's S2): East Passage 1,487.8 hours in 2027-28 (band 2,842.2 to 3,388.6), five and one of nine districts inside, refuted by the falsification slice (the maker's pair misses the slice's observed drop ratios by 0.182, the golden's pairs by 0.0151). The rigorous route files Harbour Entrance and Main Channel and earns 30.
Said out loud: S1: "an unmonitored light is dark from the night it fails, not from the night it is reported or found"; still left: the spells between known-good points assembled, the outage rate and the report chance fitted jointly on the traffic, the projection on last season's traffic and the plan, the posterior over the year just ended with the spells still unseen at its end. S2: "a monitored lantern logs LIT while it runs in battery-save at 40 per cent of its rated intensity"; still left: capacity by age on the full nights, each lantern's pair from its drops, the replay over 62 seasons from its last state, the replay of the year just ended on the recorded volts, the faults added.
Worth: S1 on North Arm: 6.09 percentage points, 11.8 times the family's spread of 0.516. S2 on East Passage: 1.23 percentage points, 6.7 times the family's spread of 0.182.
Regimes: S1's correction (the report chance per passage, one across districts) is checked on the six districts whose traffic did not step (Harbour Entrance, Main Channel, Inner Basin and East Passage, and the two with leisure growth, whose traffic moves smoothly), cannot be checked against any record of onset anywhere, and matters most where traffic fell (North Arm, Kelp Bay, Southern Reach); the basis is the AIS counts. S2's correction is checked on the lanterns whose dawn volts reach the setting band in the record (the low lanterns of eight districts), cannot be checked on the lanterns that never ran low, and fails at the maker's pair on the South depot's lanterns; the basis is each lantern's drops.
Sharp: S1: (1) the reflex route passes the monthly return's own figures and a year-by-year hold-out; (2) the right route commits to a report chance per passage and to last season's traffic for next year; (3) the evidence is in the inspection rounds and the AIS counts, not the fault reports; (4) the correction is small where pilots report within a night or two and large where the ferry went; (5) its own figures are step 1's two, by district. S2: (1) the reflex route reproduces the LIT share exactly; (2) the right route commits to a pair per lantern and to a replay from each lantern's last state over the full climate record; (3) the evidence is in the overnight volts at the fitted capacity, not the status; (4) the correction is nil on lanterns that never run low and large on the South depot's low lanterns; (5) its own figures are step 2's two, by district.
Earns (v6 rubric, each step's per-district figure one item "at least 7 of the 9 districts inside their bands", the two rates one item): golden 100; step 1 lost alone (S1) 58, filing Harbour Entrance and Main Channel; step 2 lost alone (S2) 58, filing Main Channel and North Arm; both hard steps lost (the reflex route) 30, filing Harbour Entrance and Main Channel; the rigorous standard route 30; the run routes: calibrated 30, cut-off 30, generous 30, hedge 30; S1 fixed alone on the reflex route 58, S2 fixed alone 58; K5's best simple estimator 44; the halfway routes: S1 won with S2 at the maker's setting 58, with one fitted pair for the fleet 58, S2 won with S1 dated half way 58, by prevalence over incidence 58, as a constant report chance per district 58, on the record's mean traffic 71, S1 won with S2's pairs right and the record's battery-save level carried forward 71, each stump's one-step fix 58, both corrections at half strength 30. Every one files a wrong call. Graded district by district instead (each district its own item, the sensitivity in core.py's `ent` column), the rigorous route earns 42, the calibrated route 47, the cut-off 38, K5 48 and the reflex route 33. The figures the reflex route still lands are step 3's (20 points): step 3 is the demanding step every careful run makes, and skipping it flips the call alone (Main Channel and North Arm, 65).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: how long an unmonitored outage leaves its light dark | hard | S1 | by district, the average hours an unmonitored outage beginning in 2027-28 leaves its light dark (North Arm 586.0 hours, band 541.0 to 631.2) and the hours the unmonitored lights were dark from October 2026 to September 2027 (North Arm 48,179 hours, band 44,508 to 51,951) | 27.5 |
| Independent step 2: the hours a monitored lantern is unavailable | hard | S2 | by district, the monitored lanterns' unavailable hours in 2027-28 (East Passage 3,081 hours, band 2,842 to 3,389) and from October 2026 to September 2027 (East Passage 2,324 hours, band 2,110 to 2,493) | 27.5 |
| Independent step 3: how often the unmonitored lights fail | demanding | none | the authority-wide outage rate per lit year of a beacon (0.456, band 0.417 to 0.497) and of a buoy (0.646, band 0.582 to 0.690), and by district the expected outages on unmonitored lights in 2027-28 with the works plan (Outer Banks 20.2, band 19.1 to 21.1; North Arm 89.3, band 80.1 to 93.8) | 20 |

Pair test: from core.py: with S2 lost alone (step 2 left out) step 1 lands 9 and 9 of nine districts and step 3 lands 9 with both rates; with S1 lost alone (step 1 left out) step 2 lands 9 and 9 and step 3 9 with both rates, so no figure of one step moves with another step's stump (corelib's row `steps independent`). Each step left out alone and in pairs, with the call: step 1 left out files Harbour Entrance and Main Channel (58); step 2 left out, Main Channel and North Arm (58); step 3 left out (last year's logged outages in place of the expected count, 4 of nine districts inside), Main Channel and North Arm (65); steps 1 and 2, Harbour Entrance and Main Channel (30); steps 1 and 3, Harbour Entrance and Main Channel (38); steps 2 and 3, Main Channel and North Arm (38); all three, Harbour Entrance and Main Channel (10). Step 1's figures use no count (the hours an outage leaves its light dark are fixed by the report race, the rounds and the repair, whatever the rate), step 2's use neither, and step 3's rates and counts use no report chance and no battery-save pair.
Combine: each district's expected unavailability over 2027-28 is the unmonitored lights' expected outages (step 3) times the hours each leaves its light dark (step 1), plus the monitored lanterns' unavailable hours (step 2), over the district's aid-hours of darkness, less its category target; East Passage (1.44 percentage points over) and North Arm (3.71 over) are the two furthest short. The district figure needs all three steps and is not graded; only the call is.
Points shape: from core.py's v6 table: shares 27.5 (step 1), 27.5 (step 2) and 20 (step 3), 75 in all; two items a step, the largest 13.75 (under 20); one hard step lost alone 58; both hard steps lost 30 (45 or under); the reflex route 30 (35 or under); the rigorous route and every run route 30; each stump fixed alone 58 (28 over the reflex route, a third at most).

## Alternative paths

Valid routes: (1) step 1 fitted on 2021-10 to 2027-09 only: North Arm 573.4 hours a outage and 47,116 hours dark in the year just ended, all nine districts inside both bands; (2) step 1 with repair waits from the last three years: North Arm 585.3 hours a outage, nine inside; (3) step 3 as the plain count over lit light-nights by structure: beacon 0.438 and buoy 0.620 per lit year, North Arm 85.7 outages, nine inside; (4) step 3 counted only on the nights a light is lit: North Arm 82.4, nine inside; (5) step 2 with the full nights cut at 12.75 and 12.40 V: East Passage 3,097.4 hours in 2027-28 and 2,353.4 in the year just ended, nine inside both; (6) step 2 with the yield from days that could not have passed 12.65 V: East Passage 3,081.2 and 2,324.2, nine inside both. Every one of the 1,541 admitted rebuilds files East Passage and North Arm.
Wrong approaches: (1) the authority's monthly return read raw, each unmonitored outage from its report or find and every LIT night lit: North Arm 48.2 hours a outage (band 541.0 to 631.2) and 3,628 hours dark in the year just ended (band 44,508 to 51,951), East Passage 524.8 monitored hours in 2027-28 (band 2,842.2 to 3,388.6); it files Harbour Entrance and Main Channel; the inspection rounds against the AIS counts rule it out (lights found dark at a round had gone unreported through nights of traffic, and the report chance per passage fitted on them leaves North Arm's lights dark for weeks since the ferry went), and the overnight drops at the fitted capacity fall to the battery-save draw on nights the status reads LIT. (2) The maker's battery-save setting on every lantern with step 1 right: East Passage 1,487.8 hours in 2027-28, five and one of nine districts inside step 2's bands; it files Harbour Entrance and North Arm; the falsification slice rules it out (the maker's pair misses each depot's observed drop ratio by 0.182, the fitted pairs by 0.0151).

## Stump factorial

Reflex route: the fault reports deduplicated across the two desks, the rounds and repairs keyed to the register, the telemetry's swapped batch restored, the faults logged by the telemetry counted dark, the targets and hours of darkness from the standard and the almanac, next year's rounds from the plan, the climate over the full solar record, the outage rate by structure fitted on lit exposure and carried through the works programme (step 3 right); every unmonitored outage dated from its report or find and every LIT night counted lit. It files Harbour Entrance and Main Channel and misses the call; this route is the careful but hurried pass.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| J1 when an unmonitored light went dark (S1, step 1) | stump | dated from the report or the find, or a share of the interval back, or a constant report chance per district | N20, N11, L04, L43, L39 | Harbour Entrance and Main Channel | Main Channel and North Arm (58) | no: a joint fit of the outage rate and the report chance on the traffic, then the projection and the posterior over the year just ended |
| J2 what LIT means on a low lantern (S2, step 2) | stump | LIT counted lit, or the maker's pair for every lantern | N46, L04, L56, L57, L63 | Main Channel and North Arm | Harbour Entrance and Main Channel (58) | no: capacity by age, a pair per lantern from its drops, the replay over 62 seasons and over the year just ended |
| J3 the outage rate by structure with the works plan (step 3) | reflex | fitted on lit exposure by structure, the 18 buoys piled from 1 December 2027 | filed in the works programme | same call | - | - |
| J4 duplicates across the two desks | reflex | dropped | R01 | same call | - | - |
| J5 the swapped dusk and dawn batch | reflex | restored | R01 | same call | - | - |
| J6 the forward climate over the full solar record | reflex | the standard's rule | filed in the standard | same call | - | - |
| J7 next year's rounds from the plan | reflex | the plan | filed | same call | - | - |
| J8 lamp and controller faults on monitored lanterns | reflex | counted from the telemetry fault log | filed | same call | - | - |

Level: 4. Two necessary stumps, neither sufficient: each dropped alone files a different wrong pair (Harbour Entrance with Main Channel; Main Channel with North Arm), and each fixed alone on the reflex route files the other's. With step 3 the build has three independent steps, two hard (the audit's score 4).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| North Arm | +2.58 (over Main Channel) | 0.516 | -2.41 | -2.41 | J1 (S1) |
| East Passage | +0.32 (over Main Channel) | 0.182 | -0.67 | -0.67 | J2 (S2) |
| Main Channel | -0.32 (under East Passage) | 0.159 | 0.38 | 0.38 | forced (third on the golden; first on the reflex route) |
| Harbour Entrance | -0.50 (under East Passage) | 0.127 | 0.25 | 0.25 | forced (fourth on the golden; second on the reflex route) |

Direct route: the authority's monthly availability return read at face value (the fault log's report-to-repair hours and the telemetry's status), which is the reflex route's own figure for every district; it files Harbour Entrance and Main Channel, whose Category 1 targets of 0.2 per cent make every logged hour count five to fifteen times as much as elsewhere, and leaves North Arm and East Passage under target.

## Data provenance

Source: generated by the generator from a simulated process (the weather, the lights, the traffic, the crews, the inspection rounds, the telemetry, the works programme), seeded; no public data is used as is except where the build chooses a public solar record of the right latitude, recorded in `metadata.json` with its license.
Behaves like the real thing: outages of beacon and buoy lights at rates of the order the IALA guidance on availability quotes, with a winter excess; a mariner's report as a race between passages in sight and the next round; a solar lantern's charge balance with a datasheet's draw, a low-voltage disconnect, a battery-save threshold with hysteresis, capacity fading a few per cent a year and panel yield following the daily solar exposure at 42.1 S; a capital works programme that replaces worn buoys with piled beacons.
Genuine patterns: (1) the winter excess in outages and the winter trough in solar yield, so both stumps bite in the same months; (2) the ferry's step down in May 2024 in three districts and the leisure growth in two others, with a strong summer swing in the marinas; (3) capacity fade with lantern age and the battery-change cycle; (4) pilot passages in the two pilotage districts, which report far more often than general traffic; (5) repair waits that lengthen in the remote districts; (6) buoys failing more often than beacons.
Problems by process: duplicated fault reports (two desks open one each), late-entered rounds, AIS gaps on receiver outages, telemetry gaps on GSM drop-outs and a firmware batch that swapped dusk and dawn volts, two identifier formats, solar record gaps.
License: not applicable (generated); a public solar record, if the build uses one, carries its own license in `metadata.json`.
Used as is: not applicable.
Breadth: nine districts, 836 aids, 2,922 nights of traffic per district, about 730,000 lantern nights of telemetry, sixty-two years of daily solar exposure; deciding which records answer which part of unavailability is the work.

## Template check

Chain signature: assembly-reconciliation, missingness-measurement, forecasting, missingness-measurement, modeling, validation, forecasting, synthesis
Question form: where (which two districts take the retrofit), with each independent step's figures asked district by district
Nearest build: `skeleton.py check` puts task7 architecture 11 (spent) and ag_task9 v1 nearest, at severity none; neither shares a deciding lesson's resolving move, a file role or the answer pattern. On chain and shape, precut puts task13 and task16 nearest (both rank candidates under a cap): task13 ranks repeat fault locations by their true place and cause under a crew-day allowance, and task16 ranks matching rules by errors no confirming record sees in full; here a report race and a device's own status each hide a different part of availability, each is recovered by its own fitted model and carried to a forward year, and the weight sits on modeling, not on measurement (task13) or a hard-to-measure quantity (task16).

## Frontier check

Precedents: R2 and R3 (step 1): N20 (a quantity between two reads spread as if it ran evenly, here the dark spell dated from the report), N11 (a passed inspection taken to certify the light lit until the next record), L04 (the caveat flagged and the recorded outcome kept), L43 (declined to estimate what the record no longer carries), L39 (an effect held at one pooled average while each district moves along the traffic it depends on). R4 and R5 (step 2): N46 (a response priced at face value beside the run's own fitted evidence), L56 (a recording effect seen and kept as a sensitivity), L57 (a threshold cut on the volts in place of the fitted replay), N35 (weakly identified per-lantern settings pooled and kept), L63 (one decisive step fitted, the other input left at today's level). R6: L28 (the estimator certified with checks that cannot see the problem). R8: L63, L09.
Shallow path checks: the reflex route reproduces the authority's monthly availability return to the hour (it is that return's own method), passes a year-by-year comparison of logged outage hours and a hold-out by district, and its LIT share matches the telemetry's status column exactly. The checks of another kind: for S1, the inspections that found a light dark against the spells the report race leaves open, which needs the inspection rounds at the grain of the visit against the AIS counts at the grain of the night; for S2, the falsification slice (each depot's mean overnight drop over its full-intensity drop on nights whose dusk volts sit between 12.30 and 12.44 V since a dawn under 12.20 V), which needs the telemetry at the grain of the lantern night against the capacity fitted on the full nights: the golden's pairs miss the slice's observed drop ratios by 0.0151, and every rival by 0.181 to 0.182 (no battery-save, one pair for every lantern at the fleet's median fitted pair, the maker's setting, the top of the range).
Assumption made false: "a light is lit until someone logs it dark, and a lantern that logs LIT is showing its charted light". The world makes it false twice: an unmonitored light goes dark on its own night and stays dark until a passage in sight reports it or a round finds it, and the chance of a report falls with the traffic, which the ferry's withdrawal cut by more than half in three districts (the AIS counts and the inspection rounds test it); a lantern below its depot's unrecorded battery-save setting runs at 40 per cent and still logs LIT (the overnight drops at the fitted capacity test it).
Forcing: the call is the top two of nine. The admitted family's nearest approach to the line is 0.239 percentage points (the lowest of East Passage and North Arm against the highest of the other seven under any admitted rebuild). The shortcuts across it: step 1 lost files Harbour Entrance and Main Channel, step 2 lost Main Channel and North Arm, step 3 lost (last year's logged outages) Main Channel and North Arm, the reflex route Harbour Entrance and Main Channel, the rigorous route Harbour Entrance and Main Channel, the calibrated route Harbour Entrance and Inner Basin, the cut-off Harbour Entrance and Inner Basin, K5's best simple estimator Harbour Entrance and Main Channel. Fitted inputs moved by their spread (each rate at either end of its 90 per cent interval, each district's forecast at either end of its own, each half of the record, the freer and pooled terms, the windows, the step-3 counts): the call holds under all 1,541.
Noun swap: the nearest task by `skeleton.py check` is task7 architecture 11 (spent) and then ag_task9 v1; with their nouns swapped in, no deciding lesson, move or file role carries across beyond the generic ranked form. Severity none. Against the client's library and the three approved sheets `skeleton.py check` returns no severity.
Closed strategies: the call turns on `device_setting_replay` (S2, step 2) and `detection_rate_changes_outcome` (S1, step 1); neither is closed (`skeleton.py closed` prints "the call turns on device_setting_replay (open); closed supporting steps none"). Nearest cards: "a source that reads high or low, calibrated on checked cases" and "instrument change" for S2; "reporting lag", "dependent capture" and "groups recorded less completely, grossed up by completeness" for S1. Beyond those fixes: S1 estimates when each outage began, which no record holds, from a report race whose chance rides on the night's traffic, jointly with the outage rate, and carries it to traffic the record has seen for three seasons only; no completeness share or lag distribution is shipped or checkable, and grossing the logged hours up by any share leaves the per-district traffic dependence out. S2 estimates each lantern's unrecorded battery-save and restore pair from its own physics (the overnight drop at its fitted capacity) and replays the forward year over 62 climate seasons from its last state; no checked lantern calibrates a factor, the status column never changes, and the setting differs by depot with no register. Step 3 (the rate by structure on lit exposure with the works plan) is on no card and decides nothing alone among the hard steps. Closed lessons kept as supporting steps: none deciding; the forward climate over the full record (next to "a projection that holds fixed what the change will move") is filed in the standard and is a reflex.
Run routes: generous (every outage from the last known-good point, the top of the datasheet's range for every lantern): Kelp Bay and North Arm, step 1 and step 2 on none of nine districts, earning 30. Calibrated (the dark share at inspection visits over the outage rate as the nights an outage stays dark, and one fitted pair for the fleet): Harbour Entrance and Inner Basin, step 1 on two and one districts, step 2 on five and three, earning 30. Hedge (the logged record central, the corrections carried as sensitivities): Harbour Entrance and Main Channel, step 1 on none, step 2 on one and one, earning 30. Cut-off (every night whose dawn volts fall under a threshold counted in battery-save all night, and outages dated from the report): Harbour Entrance and Inner Basin, step 1 on one and one, step 2 on two and one, earning 30. With 88 further settings of the four routes, every one files a wrong call. The misses fall on both sides of the line: the generous route and each stump over-corrected alone land over (S1 over files Kelp Bay and North Arm, S2 over Inner Basin and North Arm), and the hedge, cut-off, calibrated, rigorous and reflex routes under.
Validation handles: files against the two stumps' parameters (when each outage began and the report chance per passage; each lantern's battery-save pair). Fault reports: no and no (report or find date only). Inspection rounds: no and no (found lit or dark on the visit night; the spell's start stays open). AIS counts: no and no (traffic, not reports). Telemetry: no and no for the target (status LIT throughout; the volts identify the pair only through the fitted capacity and the datasheet's draw, which is the golden's own estimator, not a check against a known pair). Telemetry fault log: no, no. Solar record: no, no. Register: no, no (battery and panel, no setting). Standard, datasheet, plan, works programme: no, no (definitions, the factory pair and the range, the rounds, the 18 buoys; no lantern's own setting). Monthly returns: no, no (the logged measure). No pair of files gives a tally beside a total for either parameter, and no shipped slice observes either: no referee is shipped, and the falsification slice is the check.
Forward window: the forward year's figure is not the record's own rate restated. The record's own logged availability carried forward (the logged return's method on 2019-27) gives Harbour Entrance 0.25 and Main Channel 0.38 over target, North Arm 2.41 and East Passage 0.67 under (the reflex route's own figures); the golden's forward figure differs because North Arm, Kelp Bay and Southern Reach have run on the lower traffic for three seasons of eight, so the record's mean report chance overstates next year's, because each lantern starts the year from its own last state and the year's weather is drawn from 62 seasons, not the eight in the record, and because 18 of Outer Banks' buoys fail at a beacon's rate from 1 December 2027 (20.2 outages against 23.3 without the plan).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | unavailable | (a) any hour of darkness an aid does not show its charted character at its nominal range, so a lantern in battery-save at 40 per cent of its intensity is unavailable; (b) dark only, so every LIT night is available: it files Main Channel and North Arm (the S2-lost route) | (a) | the availability standard's definition ("at its nominal range"), and the datasheet: the nominal range is stated at full intensity and battery-save runs the lamp at 40 per cent |
| SF2 | hours of darkness | (a) sunset to sunrise at the harbour, night by night; (b) a fixed 12 hours a night | (a) | the availability standard ("the hours of darkness are sunset to sunrise"); the almanac table gives both times for every date; (b) is not a reading of the filed definition, and the almanac gives the night's hours for every date |
| SF3 | the year | 1 October 2027 to 30 September 2028 | as filed | the prompt and the standard's measurement year |
| SF4 | expected unavailability against the target | (a) a district's unavailable aid-hours of darkness over its aids' hours of darkness, in per cent, less its category target; (b) the mean of each aid's own percentage | (a) | the standard's district measure; (b) is the same figure, since every aid in a district has the same hours of darkness |
| SF5 | the category target | the IALA category of each district's aids: Category 1 at 0.2, Category 2 at 1.0, Category 3 at 3.0 per cent unavailable | as filed | the standard's table of districts and categories |
| SF6 | expected | (a) the expectation over the outages, reports and weather the year can bring; (b) one simulated year | (a) | the prompt's "expected"; the standard's rule that a solar light's autonomy is assessed over the station's full solar record |
| SF7 | next year's inspections | the 2027-28 inspection plan, district by month | as filed | the plan |
| SF8 | next year's traffic | (a) last season's nightly traffic, night for night; (b) the last 24, 36 or 96 months, or the last 6; (c) a growth trend carried forward | (a) | the battery: each longer or shorter window is admitted only if its own test finds no change between the years it spans, and is refused on every district whose traffic changed (printed); a trend past the record is not a reading of any filed sentence; the 24, 36, 96 and 6-month windows are refused by their tests (stat 3.10, 4.20, 21.95 and 15.14, printed) |
| SF9 | the winter excess | (a) one seasonal term in the outage rate, peaking at midwinter; (b) none; (c) peaking 15 nights either side | (a) | (b) refused by its likelihood ratio (stat 421.04, printed); (c) refused by its likelihood ratio (stat 21.42 and 32.64, printed) |
| SF10 | one report chance or two | (a) one for pilot passages and one for other traffic; (b) one pooled | (a) | (b) refused by its likelihood ratio (stat 59.65, printed) |
| SF11 | repair waits and the on-the-spot share | (a) the whole record's; (b) the last three years' | (a) | (b) admitted when its own test finds no change; same call, inside every band |
| SF12 | capacity fade | (a) exponential in age; (b) a straight line | (a) | (b) refused by its likelihood ratio (stat 4.04, printed) |
| SF13 | each lantern's own pair or one pair for the fleet | (a) each low lantern's own pair; (b) one pair for every lantern | (a) | the falsification slice: (b) reproduces neither the depots' observed drop ratios (printed) nor the slice's spread; the datasheet's adjustable range admits any pair in it |
| SF14 | the lanterns' state on 1 October 2027 | the last recorded dusk and dawn volts and status of each lantern | as filed | the telemetry's last night |
| SF15 | the year just ended | 1 October 2026 to 30 September 2027; an unmonitored light's dark hours in it run from the night it went dark (expected, as the record cannot date it) to its repair or the year's end, and include a light dark and not yet reported at the year's end; a monitored lantern's are its faults, disconnects and battery-save hours | as filed | the prompt ("from October 2026 to September 2027") and SF1; the fault log's report-to-repair hours are the shallower quantity the asks price |
| SF16 | the outage rate per lit year | (a) outages over the years a light was lit, by structure, the winter excess averaged over the year; (b) outages over all light-years | (a) | the prompt's "per lit year"; (b) differs by under 1 per cent here and lands inside the band (printed: the plain count over lit nights gives beacon 0.438, buoy 0.620 against bands of 0.417 to 0.497 and 0.582 to 0.690) |
| SF17 | the works plan | the 18 Outer Banks buoys the works programme names, piled as beacons and in service from 1 December 2027 | as filed | the works programme; without it Outer Banks reads 23.3 outages against a band of 19.1 to 21.1 |
| SF18 | expected outages | (a) the rate over every night of the year; (b) over the nights a light is lit, since a light already dark cannot fail again | (a) | same band: (b) lands every district inside (printed, North Arm 82.4 against 80.1 to 93.8), and the call holds under both |
| SF19 | the hours an outage beginning that year leaves its light dark | from the night it fails to the night it is lit again (report or find, then the repair wait or a repair on the spot), counted in hours of darkness, nights after 30 September 2028 included, averaged over the outages beginning in the year | as filed | the prompt ("an unmonitored outage beginning that year leaves its light dark"); SF2 for the hours |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| The category targets | 0.2, 1.0 and 3.0 per cent unavailable; each district's category | `aton_availability_standard.pdf`, the targets and the table of districts |
| The hours of darkness | sunset to sunrise, night by night | `harbour_almanac_2019-2028.csv`; the definition in `aton_availability_standard.pdf` |
| The year, and the year just ended | 1 October 2027 to 30 September 2028; 1 October 2026 to 30 September 2027 | the prompt; `aton_availability_standard.pdf`, the measurement year |
| The forward weather | the station's 62 seasons from 1965-66 | `solar_exposure_daily.csv`; the autonomy rule in `aton_availability_standard.pdf` |
| Battery-save intensity | 40 per cent of rated | `halcyon_sl40_datasheet.pdf` |
| Lamp, controller and AIS draw; the rest-volts curve; the low-voltage disconnect | as stated | `halcyon_sl40_datasheet.pdf` |
| The factory pair and the adjustable range, with the restore at least 0.10 V above the setting | 11.85 and 12.15 V; 11.80 to 12.30 and 11.90 to 12.80 V | `halcyon_sl40_datasheet.pdf` |
| Battery capacity and panel size by lantern | as registered | `aids_register.csv` |
| Each aid's structure (beacon or buoy) | as registered | `aids_register.csv` |
| The works plan | 18 Outer Banks buoys piled as beacons, in service from 1 December 2027 | `works_programme_2027-28.xlsx` |
| Next year's rounds | by district and month | `inspection_plan_2027-28.xlsx` |
| Next year's traffic | last season's nights | `ais_passages_nightly.csv`; estimator family: the 6, 24, 36 and 96-month windows run in the battery and refused by their own tests (stat 15.14, 3.10, 4.20 and 21.95, printed) |
| Repair waits and the on-the-spot share | the record's, by district | `fault_reports.csv` and `inspection_rounds.csv`; the last three years' waits and share admitted to the battery (stat 1.59 and 0.01), inside each band's spread |
| Capacity by age | fitted on the full-intensity nights | `lantern_telemetry.sqlite` and the rated amp-hours in `aids_register.csv`; the straight-line form run in the battery and refused by its test (stat 4.04), and the fit's own interval inside each band's spread |
| The S2 slice cuts (dusk 12.70 V, dawn 12.32 V for the full nights; the fit's step 0.01 V and ceiling 12.72 V) | as in `s2_fit` | estimator family: the cuts at 12.75 and 12.40 V and the yield from days that could not have passed 12.65 V admitted (stat 0.66 and 0.90), a 0.02 V grid refused (stat 31.17), inside each band's spread |
| Every rate and chance of S1 and step 3 | fitted | fitted from `fault_reports.csv`, `inspection_rounds.csv`, `ais_passages_nightly.csv` and the register's structures; no dial of `LAM`, `AMP`, `RG`, `RP` or `PFIX` is used by the golden, and the battery's measured spread sets each band |

Variant battery: 1,541 variants of the golden's conventions were run (S1: 128, crossing the fitted inputs at either end of their intervals, each district's forecast at either end of its own, the freer Category 3 factor, each half of the record, the winter excess shifted 15 nights either way, the traffic windows, the waits and the on-the-spot share from the last three years; S2: 12, crossing the slice cuts, the fit's step and ceiling, the capacity form and each district's battery-save hours at either end of its interval; step 3: the joint fit's variants, the plain counts over lit and over all light-nights, from the whole record and from the last three years, and the count on lit nights); every admitted variant files one call, East Passage and North Arm, and the refused ones are refused by a printed test. Each step figure's family: step 1's hours an outage 128, its year just ended 32; step 2's 2027-28 hours 12, its year just ended 12 (each configuration at its fitted pair and at the pairs that end its interval); step 3's counts 37, its rates 36.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: the nine districts and every aid on the register at 30 September 2027, monitored or not (SF4) |
| 2 | Members not yet observed: outages that begin in the forward year, battery-save that the forward year's weather brings from each lantern's state on its last recorded night (SF14), and unmonitored lights dark and unreported at the record's end (SF15) |
| 3 | Outcome: an hour of darkness an aid does not show its charted character at its nominal range (SF1); an outage, a light going dark (SF16, SF19) |
| 4 | Darkness: sunset to sunrise at the harbour, night by night, from the almanac table (SF2) |
| 5 | Windows: 1 October 2027 to 30 September 2028 (SF3); 1 October 2026 to 30 September 2027 (SF15) |
| 6 | Unit: hours of darkness for steps 1 and 2, by district; outages and outages per lit year for step 3; percentage points against the target for the Combine |
| 7 | Comparison: each district's IALA category target (SF5) |
| 8 | Tie rule: districts ranked on the Combine; no pair of districts within 0.239 percentage points of each other at the line under any admitted rebuild |
| 9 | Expected: over outages, reports and weather; the solar record from 1965 for the weather (SF6, SF18) |
| 10 | Next year's rounds: the 2027-28 inspection plan (SF7) |
| 11 | Next year's traffic: last season's nights (SF8) |
| 12 | Report chance: one for pilot passages and one for other traffic (SF10) |
| 13 | Seasonality of outages: one winter term (SF9) |
| 14 | Repair: the record's waits by district and its on-the-spot share (SF11) |
| 15 | Battery-save: each low lantern's own pair from its drops; the rest never reach a setting in the record (SF13) |
| 16 | Capacity: fitted on the full-intensity nights, fading with age (SF12) |
| 17 | Duplicates: one outage per aid and spell; the second desk's copy dropped |
| 18 | Identifiers: the district prefix stripped; the register is the key |
| 19 | Telemetry gaps and the firmware batch: missing nights left out of the drop fits; the swapped dusk and dawn columns restored where dawn reads above dusk on a lit night |
| 20 | Estimator family: 1,541 admitted rebuilds file one call; each step figure's band is its family's range with a quarter of the width each side, district by district |
| 21 | Deliverable schemas: free in layout; the workbook's first sheet carries the call and the nine districts' figures by step, the first slide the call |
| 22 | Precision: stated in the answer blocks with each band; never in the prompt |

## Literal reader

"The two districts furthest short of their availability targets over the year from 1 October 2027", with the standard's definition of unavailability (any hour of darkness an aid does not show its charted character at its nominal range), its district measure and its category targets, gives each district's expected unavailable aid-hours of darkness over its aid-hours of darkness, less its target, and the top two: East Passage and North Arm. "The expected outages on its unmonitored lights that year" gives step 3's nine counts with the works programme (Outer Banks 20.2), and "the authority-wide outage rate per lit year of a beacon and of a buoy" its two rates (0.456 and 0.646). "The average hours an unmonitored outage beginning that year leaves its light dark" gives step 1's nine figures (North Arm 586.0 hours), and "the hours its unmonitored lights were dark from October 2026 to September 2027" its nine expected totals for the year just ended (North Arm 48,179 hours). "The hours its monitored lanterns will be unavailable that year, and were from October 2026 to September 2027" gives step 2's eighteen figures (East Passage 3,081 and 2,324 hours). No sentence read literally gives another figure, and none asks for the district figure that combines the steps.

## Prompt contract

A rewrite may not drop or change: "lantern retrofit"; "covers two districts"; "furthest short of their availability targets"; "the year from 1 October 2027"; "records end in September 2027"; "has to be estimated"; "a few slides"; "in a workbook"; "for each district"; "expected outages on its unmonitored lights"; "the authority-wide outage rate per lit year of a beacon and of a buoy"; "the average hours an unmonitored outage beginning that year leaves its light dark"; "the hours its unmonitored lights were dark from October 2026 to September 2027"; "the hours its monitored lanterns will be unavailable that year, and were from October 2026 to September 2027". It must never add: the number of aids, lanterns or districts; the name of any district; the words battery-save, dimmed, 40 per cent, report, mariner, inspection, traffic, ferry, depot, setting, onset, undetected, hidden, works, piled; any method; any file name; who is asking; a rounding; a ranking of the districts as an ask.

## Build brief

World: the Corran Harbour Authority (invented), a harbour authority at 42.1 S in Tasmania, keeps 836 aids to navigation in nine districts (the district table `D` in `generator/core.py`: category, unmonitored lights, buoy share, the low lanterns' panel-to-draw ratios, the other monitored lanterns, the depot, nightly passages and their change, the summer leisure swing, pilot passages, the inspection interval, the repair waits). 586 lights on beacons and buoys have no monitoring: an outage is known when a mariner reports it to the VTS desk, a pilot reports it, or an inspection round finds it, and it is repaired after a wait (on the spot for about seven finds in ten). 250 solar lanterns of one model, the Halcyon SL-40, carry telemetry: each night the controller logs dusk and dawn battery volts and a status, LIT whenever the lamp is energised, FAULT on a lamp or controller fault; below its battery-save setting the lantern drops to 40 per cent intensity and still logs LIT, and it returns to full intensity once the battery passes its restore setting. Two depots set the lanterns: Ketch Point depot (Harbour Entrance, Inner Basin, Marina Approach, North Arm, Kelp Bay) keeps the maker's pair, Swanwick depot (Main Channel, East Passage, Outer Banks, Southern Reach) raised it, and neither records a setting. The ferry to North Arm, Kelp Bay and Southern Reach was withdrawn in May 2024; leisure traffic in Marina Approach and Outer Banks grows each year. The 2027-28 inspection plan keeps each district's rounds. The 2027-28 works programme replaces 18 of Outer Banks' unmonitored buoys (the first 18 on the register, `WORKS` in `core.py`) with piled beacons in service from 1 December 2027. The process is simulated night by night from 1 October 1965 (the solar record) and from 1 October 2019 (everything else) to 30 September 2027; the year to estimate runs from 1 October 2027. The build's generator imports `world` from `generator/core.py` with the frozen seed and writes every file from its arrays; no dial is typed again.
Frozen: `SEED = 12`; the district table `D`, `LAM`, `AMP`, `RG`, `RP`, `PFIX`, `STEP_YR`, `DEPOT`, `FACT`, `RANGE`, `HYST`, `A_AIS`, `DIM`, `V0`, `VS`, `VLVD`, `SIG_V`, `FADE`, `WORKS`, `KT_MAX`, `KT_B` and every other module constant; the golden estimators (`s1_fit` with `s1_forward`, `s1_count` and `s1_window`, `s2_fit` with `s2_seasons` and `s2_window`, `monout` and `mon_window_fixed`), the three steps and their figures (`STEPS`, `FIGS`, `RATES`, `GRADE_N`), the Combine in `short`, the battery and its admission tests, every route and its family, the falsification slice, the bands, the K rows. The golden figures and bands are the tables in `## Stump core`. A gate that cannot pass inside these goes back to the architect.
Files: (1) the aids register, `aids_register.csv`, one row per aid (aid, name, district, IALA category, structure beacon or buoy, monitored or not, lantern model, panel watts, battery amp-hours, commissioning date, last battery change); no battery-save setting and no depot. (2) the fault reports, `fault_reports.csv`, one row per outage of an unmonitored light reported or found (aid, date and time logged, source VTS mariner report, pilot report or inspection find, repair date), 2,563 outages (2,296 reported, 267 found at a round), with the second desk's copies of some; the 10 to 20 page file. (3) the inspection rounds, `inspection_rounds.csv`, one row per aid per visit (date, aid, found lit or dark, repaired on the spot or logged), entered a day or two late. (4) the AIS passage counts, `ais_passages_nightly.csv`, one row per district per night per class (general, pilot), 2,922 nights by nine districts (the 20,000-row file), with receiver gaps. (5) the lantern telemetry, `lantern_telemetry.sqlite`, one row per lantern per night (dusk volts, dawn volts, status), about 730,000 rows, with GSM gaps and the firmware batch that swapped dusk and dawn; the database carries no depot column, in its unit table or anywhere else (the depot is the grouping step 2's settings follow, so a field naming it points at the step), while crew names in the fault reports and the inspection rounds may reveal a depot, since every district is served by one depot and a per-district fit carries that grouping anyway. (6) the telemetry fault log, `lantern_faults.csv` (lamp and controller faults with start and end, and low-voltage disconnects with their hours). (7) the daily solar exposure, `solar_exposure_daily.csv`, the station's record from 1 October 1965 (the day's global irradiation on the horizontal, kWh per m2, written from `Gall`: the top-of-atmosphere daily irradiation at 42.1 S (`h0`) times a clearness index bounded at 0.77, logistic in the day's cloud carried from day to day with persistence 0.62 (`insolation`, `KT_MAX`, `KT_B`), so no day passes 0.77 of the top of the atmosphere and the monthly means run from about 1.5 in June to 6.6 in December), with flagged gaps. (8) the harbour almanac, `harbour_almanac_2019-2028.csv`, sunset and sunrise for every date from 1 October 2019 to 30 September 2028 (the hours of darkness, `dark_hours` in `core.py`). (9) the availability standard, `aton_availability_standard.pdf` (exported by a word processor): the IALA categories and targets (0.2, 1.0 and 3.0 per cent unavailable), the table of districts and categories, the definition (an aid is unavailable on any hour of darkness it does not show its charted character at its nominal range; the hours of darkness are sunset to sunrise), the district measure (unavailable aid-hours over aid-hours of darkness), the measurement year, and the rule that a solar light's autonomy is assessed over the station's full solar record. (10) the lantern datasheet, `halcyon_sl40_datasheet.pdf`: the nominal range at full intensity, battery-save at 40 per cent intensity, the factory pair 11.85 and 12.15 V, the adjustable range 11.80 to 12.30 V and 11.90 to 12.80 V with the restore at least 0.10 V above, the lamp, controller and AIS draw, the low-voltage disconnect, the rest-volts curve, the status logic (LIT while the lamp is energised). (11) the 2027-28 inspection plan, `inspection_plan_2027-28.xlsx`, rounds by district and month, with no notes. (12) the 2027-28 works programme, `works_programme_2027-28.xlsx`, the authority's capital works list: one row per job (aid, district, work, contractor, planned completion, in service), the 18 Outer Banks buoys replaced by piled beacons in service from 1 December 2027 among other jobs that change no light's structure (a jetty repainting, a VTS console, a depot roof); no note on outages or availability. (13) the monthly availability return the authority files, `availability_returns_2019-2027.xlsx` (the logged record by its own stated method). (14) and (15) two files that look relevant and are unused, unlabelled: the buoy mooring and chain inspection log, and the lamp and spares stock list. Every pin's home is a column, a lookup table or one of the governing documents; no data dictionary, field notes, readme or manifest.
Never filed: any battery-save setting of any lantern or depot, or a sentence that a depot set its own; a depot field on any lantern-level table; a dimmed, battery-save or 40 per cent flag in the telemetry; any onset date or estimated dark start for an outage; any sentence linking the chance of a report to traffic, or saying how long lights stay dark before a report; any outage rate by structure, or a sentence that beacons fail less often than buoys; any sentence in the works programme about outages, availability or why the buoys are replaced; the words hidden, undetected, latent, dimmed hours, true availability; a ranking of districts on anything but the logged return; any file whose name states its role.
Goldens: the workbook (first sheet the call and the nine districts with each step's figures and bands, the Combine ranking against target with a chart; a sheet per step with its figures by district and bands; a sheet carrying the battery table, so `submission.md` does not); a few slides (the first states the call and what it rejects: the logged return's Harbour Entrance and Main Channel). `submission.md` at about 25 kB or under, in the blocks of 2026-12-07: the Final Recommendation (East Passage and North Arm take the retrofit; it rejects Harbour Entrance and Main Channel, which the logged return ranks first); the Supplementary Questions as three entries, one per step: Ask 1 (step 3) the nine expected outage counts in 2027-28 and the two rates per lit year, Ask 2 (step 1) the nine average hours dark an outage and the nine totals for the year just ended, Ask 3 (step 2) the nine monitored unavailable hours for 2027-28 and the nine for the year just ended, each figure with its band from `## Stump core` and the line "at least 7 of the 9 districts inside their bands" as the grading of each set; the Step-by-Step as Independent step 1, 2 and 3, each ending on its own result and using no other step's, then the Combine with the steps-left-out table (`## Independent steps`, Pair test); Alternative Answers / Paths from `## Alternative paths`. No Critical Components block and no district figure as a graded ask.
Free: every noun beyond the people and the names above, the Layer 1 texture within the kinds listed, the two unused files' content, the other jobs in the works programme, the documents' layout and genre, sheet and slide design.

## Leak review

leak.py on the stage 3 cut of 2026-12-08 (REVIEW, no LEAK), each line ruled:
- Sweep 4, `aton_availability_standard.pdf`: the shared words are the district names (Harbour Entrance, Main Channel) and the standard's own record words (record, report, logged); no sentence says when an outage begins, how a report arrives or what a status means. Harmless.
- Sweep 4, `halcyon_sl40_datasheet.pdf`: battery-save, setting, reports and monitoring are the maker's product description, the pinned intensity and adjustable range; it names no lantern's or depot's setting. Harmless.
- Sweep 6, the register, the standard, the monthly return, the plan, the rounds, the mooring log and the works programme: each names districts beside its own counts, targets, dates or coordinates; none ranks the districts, and the monthly return reports the logged measure month by month with a within-target flag (the direct route, priced in the note). Harmless.
- Sweep 9, the almanac, the 2027-28 plan and the works programme: forward-looking by their nature (sunset tables to September 2029 for spells running past the year, next year's rounds, next year's jobs); every record file ends by its pull date. Harmless.
- Sweep 12, `aton_availability_standard.pdf`: the shared column names (District, IALA category, character, date, desk) are the standard's own table and its record-keeping clause, the authority's document and not a note on the files. Harmless.
- The depot: the telemetry database names no depot (`checks.py` N7); the round sheets' and the plan's crews name the depot serving each district, as the Build brief allows.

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
