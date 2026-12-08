# task33: which two districts take the 2027-28 lantern retrofit, on availability the monitoring never logs

Status, 2026-12-08: DESIGN, architecture 2. The core is proved in `generator/core.py` (seed 12, `CORE PASS level 4  task33`, about 70 seconds). Nothing is built. Every figure below was printed by that run or by `core.py --sweep`.

## Draw

Subdomain: Reliability & life data analysis (Physical & Environmental Sciences)
Analysis type: Data Quality, Monitoring & Alerting
Answer shape: a ranked list under a cap (the nine districts ranked by expected unavailability against their IALA category targets over 2027-28, each with its band, the top two named)
Weight: modeling. The last three builds on the board put their weight on measurement (task30) and a hard-to-measure quantity (task3, task31); here the work is two fitted models of what the monitoring cannot see, each carried to a year no record covers. The guard's WARN (`overuse.weight`, modeling as on task32) is answered here: task32 models a forecast from its own history, and nothing in its chain recovers a quantity the record withholds.
Data-native sentence: the authority's availability return is assembled from two monitoring systems that each mis-see a different part of darkness, so the figure on every district is short in two different ways that no single record can correct: an unmonitored light is known dark only from the night a passer-by reports it or a round finds it, and a monitored lantern logs LIT whatever its intensity.
Decision: the Corran Harbour Authority retrofits two of its nine navigation districts in 2027-28 with new monitored lanterns sized for the station's winters. The retrofit goes to the two districts furthest short of their availability targets over the year from 1 October 2027, on the IALA availability standard's measure (unavailable hours of darkness over hours of darkness, against the category target: 0.2 per cent for Category 1, 1.0 for Category 2, 3.0 for Category 3).
Members: Harbour Entrance and Main Channel (Category 1, pilotage districts); East Passage (Category 2); Inner Basin, Marina Approach, North Arm, Kelp Bay, Outer Banks and Southern Reach (Category 3).
Decision form: `ranked_list_under_cap`, off `set_over_threshold` and `banded_call_on_figure` as the brief asked.
Deliverables: a workbook and a few slides. The slides are for the retrofit decision; no CSV is asked, so the CSV-with-workbook set the guard flagged is not used, and no written document is asked for. The guard's WARN `repeat.deliverables` (a workbook with slides, as task30) is answered here: it is the house set for a board decision and nothing else in the shell repeats task30.
Forward call: the year from 1 October 2027 is not yet in the record.
People: Lisa Ramirez, Sherry Reid, Kevin Parker (from `guard.py names`).
Guard: `guard.py check` on the registered card returns WARN and no BLOCK. `overuse.weight` and `repeat.deliverables`: answered above. `overuse.forum` (executive team): the retrofit is a capital decision the authority's executive takes, and the forum decides nothing in the analysis. `repeat.question_form` (where, as task3): task3 asks where in a different decision form, with different lessons and files. `skeleton.house_lesson` on `device_setting_replay` (ag_task6, ag_task9): those builds are another lane's, neither is accepted, and neither recovers an unrecorded setting from a device's own physics beside a report race.

## Stump screen

Seven candidates went through the twenty-two tests. Two are kept as stumps on different axes (S1 on when, S2 on what); none of the others reached a third stump, so the build is level 4.

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| An unmonitored light is dark from the night it fails, not from its report or find; the chance a passer-by reports it rides on the night's traffic, which the ferry's withdrawal cut, and the next round's date | the logged outage, report to repair, is the light's dark time, and a passed round certifies the light lit until the report (N20, N11, L04, L43) | the inspection rounds (found lit or dark) against the nightly AIS counts by class, at the grain of the night | none | kept, S1, opens North Arm |
| A solar lantern below its battery-save setting runs at 40 per cent of its intensity and logs LIT; each crew set its own pair and nothing records it | a LIT night is an available night, and every lantern runs the maker's setting (N46, L04, L56, L63, L57) | the overnight drop between dusk and dawn volts against the lamp's draw at the capacity the full nights give, at the grain of the lantern night | none | kept, S2, opens East Passage |
| Next year's battery-save hours depend on next year's weather, not the record's eight winters | the record's own level carried forward (L63) | the station's solar record from 1965 | 1 (a projection on today's level is next to a closed card), 13 (no member of its own) | kept as a supporting step inside S2; the battery refuses the record's level by a printed test |
| Capacity fades a few per cent a year, so the same weather costs more battery-save each year | the lantern is as good as new | the full-intensity nights' drops by age | 2 (one plot of drops by age), 13 | kept as a supporting term |
| Repair waits differ by district and lengthen in winter | one wait for the fleet | the fault reports' repair dates | 2, 9 (worth under three times the spread), 13 | rejected; the battery carries waits from the last three years |
| Buoys dragged off station count as unavailable | a lit buoy is an available buoy | the mooring log | 3 (needs a filed position tolerance), 5 (no second record of position) | rejected; the mooring log ships unused |
| Pilot passages report far more often than general traffic | every passage reports alike | the AIS class split | 2 (the class column is read on sight), 9 | kept as a term of S1 (two report chances); a pooled chance is refused by its test |

## Deep reasoning

Task type: `reliability-life-data` (Reliability analysis: life-data analysis, failure modeling), serving Data Quality, Monitoring & Alerting: the availability a monitoring system reports for a fleet of aids to navigation is wrong in two different ways for two different kinds of light, and the forward availability has to be estimated from life data and device telemetry the record does not read correctly.
Domain test: the results are reliability quantities of a repairable fleet: an outage rate by structure with a winter excess, a time to detection that is a race between a passer-by's report and the next inspection, a time to repair, and a degraded state (battery-save) whose occupancy follows a charge balance driven by capacity fade, panel yield and the weather. The field's analyst estimates unavailability as rate times time to detect and restore, and a solar lantern's autonomy from its energy balance over the long weather record.
Swap: put pumps, hospital beds or bank branches in the call sentence and it stops making sense, because nothing else is dark until a stranger passing at night notices it, with the chance of noticing set by the night's shipping, and no other device logs its normal status while running at 40 per cent of its output on a battery threshold nobody recorded.
Where the weight sits: the two component figures and the nine district figures that need both. The work is long because each unmonitored outage's dark spell has to be rebuilt between known-good points from the inspection rounds and the nightly traffic, and each low lantern's battery-save pair has to be recovered from hundreds of overnight drops at its own fitted capacity and then replayed over the long weather record from its last state.
Layer 1: fault reports keyed twice (the VTS desk and the depot both open one for a mariner's report); inspection rounds entered a day or two after the visit; AIS counts missing on nights the shore receiver was down; telemetry rows missing when the GSM link dropped, and dusk and dawn volts swapped on a firmware batch; aid identifiers with and without the district prefix; the solar record with gaps filled by the station's own flags. None decides a result: every route cleans them the same way.
Not one thing: the strongest single piece is the battery-save reading of LIT. A run that nails it and nothing else files Harbour Entrance and Main Channel and still has North Arm's dark hours, the call and every one of the nine district figures to earn.
One-fact test: the most useful single sentence is "the Swanwick depot's lanterns switch to battery-save at a higher voltage than the maker's"; it rescues C2 and the S2 part of every district once a run fits each lantern's pair (2 of 7 results), and the call stays wrong while the outages are dated from the report: S1 lost alone files Harbour Entrance and Main Channel. For S1 the sentence is "an unmonitored light is dark from the night it fails, and the chance of a report rides on the night's traffic"; it rescues R2 and R3 once the run fits the race (2 of 7), and S2 lost alone files Main Channel and North Arm.
Not semantics: every field, unit and clause read correctly gives the logged record, which dates each unmonitored outage from its report or find and counts every LIT night as available; it files Harbour Entrance and Main Channel. The standard's definition of unavailability is read correctly by every route; no record says when a light went dark or which LIT nights ran at 40 per cent.
Not rule application: the availability standard, the lantern datasheet and the inspection plan define the measure, the targets, the year, the battery-save intensity and range and next year's rounds. Applying all of them leaves the dark spell before each report and the setting each lantern runs on, which no filed procedure performs.
Estimand: filed in the availability standard (an aid is unavailable on any hour of darkness it does not show its charted character at its nominal range; expected unavailability over the year from 1 October 2027 against the category target; the lantern autonomy assessed over the full solar record of the station) and in the prompt (the year, the two quantities by name, the ranking). See the fork table.
No decoy: no memo, draft or report carries a wrong number. The monthly availability return the authority files is the logged record computed correctly by its own stated method (outage hours from report to repair, LIT as available); it answers a shallower quantity, and the ask for every district's figure prices it on the golden's footing.
No replay: no result re-derives a published figure and no stated number is wrong.
Pinned: every result by the data or a filed convention; the 1,536 admitted rebuilds (128 S1 conventions crossed with 12 S2) file one call, East Passage and North Arm, and the nearest approach of any of them to the line is 0.218 percentage points; each band is the family's range with a quarter of its width each side
Run forecast: R2, method shortcut (the outage dated from the report or the find, or a fixed share of the interval back, in place of the joint fit of the outage rate and the report chance on the traffic); R3, unfinished chain (the report chance fitted and then held at the record's average traffic, or one chance per district); R4 and R5, dismissed own evidence (the battery-save draw seen in the overnight drops and set aside because the status reads LIT, or the maker's setting taken for every lantern); R6, unfinished chain (one stump fitted and the other left, so a different wrong pair of districts); R7, self-confirming check (the record's own availability reproduced); R8, first story (Harbour Entrance and Main Channel on the logged record).
Strategy label: UNTESTED: no platform round on file prices a device that logs its normal status while degraded on an unrecorded setting, recovered from its own physics (`references/sulfur-strategies.md` has no row for it).
Depth level: 4. Two independent judgments (when an unmonitored light went dark; what LIT means on a low lantern), each with its own fitted estimator on its own records; the shortcuts land on eight (Harbour Entrance with Main Channel; Main Channel with North Arm; Harbour Entrance with Inner Basin; Kelp Bay with North Arm; Inner Basin with North Arm; Harbour Entrance with North Arm; Harbour Entrance with East Passage; Main Channel with East Passage) different wrong pairs.
Lesson: availability that a monitoring system reports can be wrong in two different ways at once, a failure nobody has seen yet and a degraded state the device itself reports as normal, and each needs its own estimator from a second record at another grain before the fleet can be ranked; no accepted task teaches either lesson and no build on file pairs them.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | the spells between known-good points of every unmonitored light: the fault reports from both desks, the inspection rounds and the repairs on one key, 2,563 outages | assembly and reconciliation | the data (one outage per aid and spell) | exact | narrow look at broad data, where a route keeps one desk's copy of the reports or leaves out the rounds; Right here, since every route assembles both desks and the rounds the same way | - | Step-by-Step only |
| R2 | the outage rate by structure with its winter excess and the report chance per general and per pilot passage, fitted together on those spells against the nightly traffic | missingness and measurement | the data; SF9, SF10 | the battery's range | method shortcut: the outage dated from the report or the find, or a fixed share of the interval back (N20, L04) | R1 | through C1 and the asks |
| R3 | North Arm's unmonitored dark hours in 2027-28, and every district's, on last season's traffic and the 2027-28 inspection plan | forecasting | SF6, SF7, SF8 | C1 52,326 hours (band 47,310 to 57,460) | unfinished chain: the report chance held at the record's mean traffic, or one chance per district (N11, L43) | R2 | Component 1; Ask 1 |
| R4 | each low lantern's battery-save and restore pair, recovered from its overnight drops at its own fitted capacity | missingness and measurement | the data; SF13 | the battery's range | dismissed own evidence: the status reads LIT, so the drop is set aside; or the maker's pair for every lantern (N46, L56, L57) | the telemetry | through C2 and the asks |
| R5 | East Passage's monitored unavailable hours in 2027-28, and every district's: battery-save hours replayed over the 62 climate seasons from each lantern's last state, with fade, plus lamp faults | modeling | SF1, SF6, SF12, SF14 | C2 2,927 hours (band 2,623 to 3,293) | unfinished chain: the record's own battery-save level carried forward (L63) | R4 | Component 2; Ask 1 |
| R6 | the falsification check: each depot's mean drop ratio on the slice of nights from 12.30 to 12.44 V since a dawn under 12.20 V, observed against each pair's prediction | validation | the data | the printed spreads | self-confirming check: the record's own logged availability reproduced (L28) | R4 | Step-by-Step only |
| R7 | the nine districts against their targets, ranked, the top two named | synthesis | SF4, SF5 | each district's band | first story: the logged return's Harbour Entrance and Main Channel (L63) | R3, R5 | Recommendation; Ask 1 |

Carry-forward: C1 falls with S1 alone and C2 with S2 alone. Every district's figure carries both parts: S1 lost alone moves all nine outside their bands (Harbour Entrance and Main Channel least, since their pilots report within a night or two), S2 lost alone moves eight (North Arm's two low lanterns barely reach a setting), so eight of the nine sit downstream of both stumps and none of neither.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| The dark spell before an unmonitored light is reported or found | constructed by the simulated process (an outage, a report chance per passage in sight, the inspection rounds) | no: every unmonitored light in every district, longest where traffic is thin and rounds are seasonal | modelling (the fault report carries the report or find date only; the rounds and the nightly traffic carry the rest) | modelling: the outage rate and the report chance fitted jointly on the spells between known-good points, carried to next year's traffic and rounds | keep |
| The ferry's withdrawal in May 2024 | an operating change, plain in the AIS counts | no: three districts' traffic falls and two others' grows by the leisure trend | one plot of the nightly counts | routine once the report chance rides on traffic; it is why a constant chance per district fails | texture with a job to do |
| Battery-save logged as LIT | constructed by the simulated process (the controller's threshold, the charge balance) | no: every monitored lantern that ran low, in every district | modelling (the status column reads LIT; the overnight drop carries the draw) | modelling: each low lantern's pair recovered from its drops at its own fitted capacity, then the year replayed over the solar record | keep |
| Each crew's own battery-save setting | constructed (no register of settings) | no: every crew, the factory pair kept by some | modelling (the fitted pairs cluster by crew) | part of the battery-save fit | keep |
| Capacity fade and panel yield | constructed by the simulated process | no: every lantern | modelling on the full-intensity nights | routine once the drops are read as charge | texture with a job to do |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 the spells between known-good points | Missed | Right | Right |
| R2 the outage rate and the report chance | Missed | Missed | Right |
| R3 North Arm's unmonitored dark hours, and every district's | Missed | Missed | Right |
| R4 each low lantern's pair | Missed | Missed | Right |
| R5 East Passage's monitored unavailable hours, and every district's | Missed | Missed | Right |
| R6 the falsification check | Missed | Missed | Right |
| R7 the ranking and the call | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (the build writes effort.json; at design the columns are core.py's lattice: the quick pass is the authority's monthly return read raw, the careful but hurried pass is the reflex route)
Largest single hint: "the Swanwick depot's lanterns switch to battery-save at a higher voltage than the maker's"; it rescues R4 and R5 (C2 and the S2 part of every district) once a run fits each lantern's pair, 2 of 7 results, and leaves the call wrong while the outages are dated from the report (S1 lost alone files Harbour Entrance and Main Channel and earns 31)
Pair estimate: at design, the strongest priced route earns 48 (every halfway route), S1 lost alone 31, S2 lost alone 25, the reflex route 9 (house rubric); effort.py computes the pair on the cut pack

## Stump core

`generator/core.py`, seed 12, exit 0, last line `CORE PASS level 4  task33`. 836 aids in nine districts (586 unmonitored lights, 250 monitored lanterns, 63 of them low enough to reach a battery-save setting in the record), 2,563 unmonitored outages in the record, 730,500 lantern nights. Figures are percentage points of expected unavailability over 2027-28 above (+) or below (-) the district's category target; C1 is North Arm's unmonitored dark hours and C2 East Passage's monitored unavailable hours. The call is the top two.

What core.py printed on seed 12 (the battery's admission tests, then each route's figures; the K rows, the core table and every corelib row follow):

```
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
  S2  full nights cut at 12.75 and 12.40 V                           stat 0.54  admitted
  S2  capacity falling in a straight line                            stat 4.01  refused
  S2  the record's own level of battery-save hours carried forward   stat 14.13  refused
  S2  yield from days that could not have passed 12.65 V             stat 0.86  admitted
  S2  battery-save pair on a 0.02 V grid                             stat 22.25  refused


Figures (percentage points over target; C1 and C2 in hours)
              Harbour Main Ch Inner B East Pa Marina  North A Kelp Ba Outer B Souther      C1     C2  house v4  call
truth            0.95    1.08    0.53    1.43   -0.35    3.92   -0.01   -0.25    0.35   54156   2949    100 100  East Passage, North Arm
golden           0.91    1.05    0.77    1.36   -0.38    3.71   -0.04   -0.21    0.36   52326   2927    100 100  East Passage, North Arm
S1               0.73    0.85   -0.28    0.48   -2.09   -2.43   -1.79   -0.70   -1.45    3964   2927     31  34  Harbour Entrance, Main Channel
S2               0.43    0.58   -1.64    0.21   -0.92    3.68   -0.75   -1.85   -0.73   52326    525     25  29  Main Channel, North Arm
S1+S2            0.25    0.38   -2.70   -0.67   -2.63   -2.45   -2.50   -2.35   -2.54    3964    525      9   7  Harbour Entrance, Main Channel
rigorous         0.86    0.56    0.22   -0.26   -0.67   -1.93   -1.78   -0.94   -1.22    7936   1381     21  17  Harbour Entrance, Main Channel
generous         5.74    4.79    5.86    6.92    6.14   15.19   19.34    4.55    3.55  142083   4635      9   7  North Arm, Kelp Bay
calibrated       0.91    0.56    0.79   -0.27    0.15   -0.70   -1.56   -0.91    0.24   17682   1355     27  22  Harbour Entrance, Inner Basin
hedge            0.25    0.38   -2.70   -0.67   -2.63   -2.45   -2.50   -2.35   -2.54    3964    525      9   7  Harbour Entrance, Main Channel
cutoff           1.20    0.38    1.45   -0.67    0.92   -1.39   -1.50   -1.44   -1.20   12333    525      9   7  Harbour Entrance, Inner Basin
k5               0.68    0.61   -0.40    0.56   -0.17    0.30   -1.44   -0.43   -0.31   25637   1349     27  22  Harbour Entrance, Main Channel
one_fact_S1      2.83    2.60    1.60    3.52    1.78    6.62    9.34    1.77    0.94   75332   2927     19  24  North Arm, Kelp Bay
one_fact_S2      0.89    0.77    0.74    0.62   -0.38    3.70   -0.04   -0.89   -0.10   52326   1381     48  49  Harbour Entrance, North Arm
S2 pair, rec.    0.57    0.78   -0.55    0.61   -0.66    3.68   -0.34   -0.61    0.07   52326   1349     43  44  Main Channel, North Arm
S1 prevalence    0.94    0.85    0.87    0.48    0.16   -0.69   -1.53   -0.20    0.72   17682   2927     48  49  Harbour Entrance, Inner Basin
hw S2 maker      0.89    0.77    0.74    0.62   -0.38    3.70   -0.04   -0.89   -0.10   52326   1381     48  49  Harbour Entrance, North Arm
hw S2 pooled     0.88    0.76    0.68    0.61   -0.39    3.70   -0.06   -0.92   -0.11   52326   1355     48  49  Harbour Entrance, North Arm
hw S1 half way   2.83    2.60    1.60    3.52    1.78    6.62    9.34    1.77    0.94   75332   2927     19  24  North Arm, Kelp Bay
hw S1 prev       0.94    0.85    0.87    0.48    0.16   -0.69   -1.53   -0.20    0.72   17682   2927     48  49  Harbour Entrance, Inner Basin
hw S1 constant   1.03    0.88    0.92    1.32    0.11    0.32   -1.14   -0.03   -0.02   25637   2927     48  49  Harbour Entrance, East Passage
hw S1 rec mean   0.88    1.02    0.62    1.29   -0.76   -0.16   -0.87   -0.09   -0.24   21880   2927     48  49  Main Channel, East Passage
family lo        0.81    0.94    0.60    1.20   -0.52    3.28   -0.22   -0.31    0.21
family hi        1.02    1.21    1.03    1.57   -0.24    4.16    0.16   -0.09    0.55
C1 family 48999 to 55770; C2 family 2734 to 3181; 1536 variants
```

The K rows:

```
PASS  K1 control groups read neither component North Arm's monitored lights against its unmonitored (the same outages, seen the night they fail) read C1 as 1451 h (earned 44795 to 60032); East Passage's lanterns that never ran low against those that did (the same telemetry) read C2 as 0 h (earned 2470 to 3476)
PASS  K2 each stump misses on both sides       C1 3964 lost (from the report or find), 142083 over (from the last known good), earned 44795 to 60032; C2 525 lost (LIT as lit), 4635 over (the top of the range), earned 2470 to 3476
PASS  K3 rules of thumb miss each component    C1 at the report or the find 3964, half way 75332, the last known good 142083, finds half way, reports as logged 7936, finds from the last known good, reports as logged 12333; C2 at the maker's setting 1381, the top of the range 4635, dawn volts under 12.00 525, dawn volts under 12.10 525, dawn volts under 12.30 1962, the middle of the range 2206; every setting misses; no hedge strength earns both components
PASS  K4 no single strength files the call     S1 placed a share f of the interval back: 19 settings, 0 file the call; both corrections at a fraction h: 9 settings, 0 file the call; one pair for every lantern: 45 settings, 0 file the call
PASS  K5 the best simple estimator             a constant report chance per district and the record's battery-save level carried forward files Harbour Entrance, Main Channel and earns 27 (house) and 22 (v4)
PASS  K6 every truth inside its band           all 11 graded figures; the S1 fit from two starts lands C1 52326 and 52326; a restart from the optimum moves the fit's log-likelihood by 5.4e-09
PASS  K7 members                               9 districts
PASS  K8 S1 identified by                      the inspections that found a light dark or lit, against the traffic logged each night it could have been reported, give the report chance per passage; every two-group comparison logs both groups from the report, so the nights before it are missing on both sides
PASS  K8 S2 identified by                      each lantern's overnight drop falls to the battery-save draw below its setting and recovers past its restore, given the capacity fitted on its full nights; both depots log LIT either way, so no comparison of logged hours sees the setting
PASS  K halfway routes priced                  S1 won, S2 at the maker's setting: wrong call, 48 house, 49 v4; S1 won, S2 as one fitted pair for the fleet: wrong call, 48 house, 49 v4; S2 won, S1 dated half way: wrong call, 19 house, 24 v4; S2 won, S1 by prevalence over incidence: wrong call, 48 house, 49 v4; S2 won, S1 as a constant report chance per district: wrong call, 48 house, 49 v4; S2 won, S1 on the record's mean traffic: wrong call, 48 house, 49 v4; each stump's one-step fix (half way, the maker's setting): wrong call, 15 house, 12 v4; both corrections at half strength: wrong call, 25 house, 29 v4
```

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| East Passage | top-k | 1.365 | 0.2 | -0.6706 | -0.6706 | -0.259 | S2 |
| Harbour Entrance | top-k | 0.9145 | 0.108 | 0.2537 | 0.2537 | 0.8564 | forced |
| Inner Basin | top-k | 0.7721 | 0.255 | -2.699 | -2.699 | 0.2194 | forced |
| Kelp Bay | top-k | -0.03838 | 0.202 | -2.495 | -2.495 | -1.78 | forced |
| Main Channel | top-k | 1.052 | 0.155 | 0.3781 | 0.3781 | 0.5606 | forced |
| Marina Approach | top-k | -0.3789 | 0.144 | -2.634 | -2.634 | -0.6693 | forced |
| North Arm | top-k | 3.706 | 0.459 | -2.453 | -2.453 | -1.932 | S1 |
| Outer Banks | top-k | -0.2066 | 0.12 | -2.347 | -2.347 | -0.937 | forced |
| Southern Reach | top-k | 0.3625 | 0.192 | -2.542 | -2.542 | -1.218 | forced |

| Run route | Call | East Passage | Harbour Entrance | Inner Basin | Kelp Bay | Main Channel | Marina Approach | North Arm | Outer Banks | Southern Reach |
|---|---|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | -0.2712 | 0.9113 | 0.786 | -1.556 | 0.5567 | 0.145 | -0.6958 | -0.912 | 0.2441 |
| cutoff | wrong | -0.6706 | 1.198 | 1.452 | -1.503 | 0.3781 | 0.9162 | -1.392 | -1.44 | -1.198 |
| generous | wrong | 6.918 | 5.736 | 5.862 | 19.34 | 4.794 | 6.144 | 15.19 | 4.553 | 3.551 |
| hedge | wrong | -0.6706 | 0.2537 | -2.699 | -2.495 | 0.3781 | -2.634 | -2.453 | -2.347 | -2.542 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| C1 North Arm unmonitored dark hours | components | no | 5.233e+04 | 4.731e+04 to 5.746e+04 | moves | - | lost |
| C2 East Passage monitored unavailable hours | components | no | 2927 | 2623 to 3293 | - | moves | lost |
| Harbour Entrance | asks | no | 0.9145 | 0.7534 to 1.076 | flips | moves | lost |
| Main Channel | asks | no | 1.052 | 0.8779 to 1.274 | flips | flips | lost |
| Inner Basin | asks | no | 0.7721 | 0.4904 to 1.134 | moves | moves | lost |
| East Passage | asks | no | 1.365 | 1.107 to 1.657 | flips | flips | lost |
| Marina Approach | asks | no | -0.3789 | -0.5868 to -0.165 | moves | moves | lost |
| North Arm | asks | no | 3.706 | 3.055 to 4.386 | flips | - | lost |
| Kelp Bay | asks | no | -0.03838 | -0.3173 to 0.2603 | moves | moves | lost |
| Outer Banks | asks | no | -0.2066 | -0.3693 to -0.03034 | moves | moves | lost |
| Southern Reach | asks | no | 0.3625 | 0.1254 to 0.6405 | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 31 | 34 |
| S2 lost alone | wrong | 25 | 29 |
| reflex route (every stump lost) | wrong | 9 | 7 |
| rigorous standard route | wrong | 21 | 17 |
| calibrated run route | wrong | 27 | 22 |
| cutoff run route | wrong | 9 | 7 |
| generous run route | wrong | 9 | 7 |
| hedge run route | wrong | 9 | 7 |

corelib's rows (all PASS; last line `CORE PASS level 4  task33`):

```
PASS  shape                                    9 members, 2 stumps (two or more of each)
PASS  golden files the truth's call            golden ('East Passage', 'North Arm'), truth ('East Passage', 'North Arm')
PASS  variant battery                          1536 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: East Passage, Harbour Entrance, Main Channel, North Arm
PASS  stump S1                                 dropped alone moves its member North Arm (worth 6.13, 13.4 times the family's spread 0.459); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone moves its member East Passage (worth 1.16, 5.8 times the family's spread 0.2); fixed alone on the reflex route still misses
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   2 distinct wrong calls across the lattice, 2 among the single drops
PASS  falsification check                      golden off by 0.0115; rivals off by no battery-save 0.168, one pair for every lantern at the fleet's median fitted pair 0.168, the maker's setting 0.168, the top of the range 0.167
PASS  run routes listed                        the four routes the runs take are implemented: calibrated, cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: calibrated ('Harbour Entrance', 'Inner Basin'); cutoff ('Harbour Entrance', 'Inner Basin'); generous ('Kelp Bay', 'North Arm'); hedge ('Harbour Entrance', 'Main Channel'); with 88 further settings, every one wrong
PASS  stump S1 two-sided                       lost alone and over-corrected alone both file a wrong call (over: ('Kelp Bay', 'North Arm'))
PASS  stump S2 two-sided                       lost alone and over-corrected alone both file a wrong call (over: ('Inner Basin', 'North Arm'))
PASS  stumps on different axes                 axes: what, when
PASS  graded figures listed                    2 critical components (two to five) and 9 ask figures (two or more)
PASS  every graded figure banded by the battery each figure's band holds its twelve or more variants
PASS  one stump lost, the run stays under the bar a run that loses only S1 earns 31, S2 earns 25 (50 or under each; the review reads its strongest run)
PASS  the reflex route on the rubric           every stump lost earns 9 (30 or under; 9 of it is instruction-following); figures it still lands: none
PASS  one stump fixed alone earns more, a third at most S1 fixed alone earns 25; S2 fixed alone earns 31
PASS  critical components independent          each falls with one stump alone: C1 North Arm unmonitored dark hours with S1, C2 East Passage monitored unavailable hours with S2
PASS  the rigorous standard route on the rubric it earns 21 (50 or under)
PASS  the calibrated route on the rubric       it earns 27 (50 or under; the review reads the strongest run)
PASS  the cutoff route on the rubric           it earns 9 (50 or under; the review reads the strongest run)
PASS  the generous route on the rubric         it earns 9 (50 or under; the review reads the strongest run)
PASS  the hedge route on the rubric            it earns 9 (50 or under; the review reads the strongest run)
PASS  v4-ECF one stump lost <= 50              split 1-check + worst-case ECF: S1=34, S2=29 (50 or under each)
PASS  v4-ECF reflex route <= 25                every stump lost earns 7 (<= 25); un-stumped/silent figures: none
PASS  coupled figure matrix (>=50% multi-stump asks) 6 of 9 non-ECF ask figures (67%) move under 2+ independent stumps: Inner Basin, East Passage, Marina Approach, Kelp Bay, Outer Banks, Southern Reach
PASS  stump S1 coded one-fact catch check      1-step post-hint shortcut misses the call and misses component C1 North Arm unmonitored dark hours (genuine modeling required)
PASS  stump S2 coded one-fact catch check      1-step post-hint shortcut misses the call and misses component C2 East Passage monitored unavailable hours (genuine modeling required)
PASS  open members opened by different stumps  2: North Arm by S1; East Passage by S2
CORE PASS level 4  task33
```

Seeds (`core.py --sweep`, 11 to 18): every row on seeds 11, 12 and 16; every corelib row and every K row but `K halfway routes priced` on 13, 14 and 17; seed 15 also puts Marina Approach's truth outside its band (K6) and seed 18 lets K5's best simple estimator earn 60 (K3, K5). Where the halfway row fails, one S1 halfway route (by prevalence over incidence, or a constant report chance per district) lands a sixth district figure and earns 54 to 60. The nearest approach of the admitted family to the line runs 0.073 (seed 15) to 0.428 (seed 18), 0.218 on seed 12. Printed:

```
seed 11  level 4  nearest battery approach 0.278  K5 44, S1 31, S1+S2 9, S2 25, calibrated 33, halfway max 48, maker's setting 48  (71 s)
seed 12  level 4  nearest battery approach 0.218  K5 27, S1 31, S1+S2 9, S2 25, calibrated 27, halfway max 48, maker's setting 48  (69 s)
seed 13  level 4  nearest battery approach 0.275  K5 33, S1 31, S1+S2 9, S2 25, calibrated 27, halfway max 54, maker's setting 48  (73 s)  failing: K halfway routes priced
seed 14  level 4  nearest battery approach 0.361  K5 27, S1 31, S1+S2 9, S2 25, calibrated 38, halfway max 54, maker's setting 48  (89 s)  failing: K halfway routes priced
seed 15  level 4  nearest battery approach 0.073  K5 33, S1 31, S1+S2 9, S2 25, calibrated 38, halfway max 60, maker's setting 48  (70 s)  failing: K6 every truth inside its band; K halfway routes priced
seed 16  level 4  nearest battery approach 0.300  K5 33, S1 31, S1+S2 9, S2 25, calibrated 27, halfway max 48, maker's setting 48  (68 s)
seed 17  level 4  nearest battery approach 0.234  K5 38, S1 31, S1+S2 9, S2 25, calibrated 27, halfway max 54, maker's setting 48  (71 s)  failing: K halfway routes priced
seed 18  level 4  nearest battery approach 0.428  K5 60, S1 31, S1+S2 9, S2 25, calibrated 33, halfway max 60, maker's setting 48  (72 s)  failing: K3 rules of thumb miss each component; K5 the best simple estimator; K halfway routes priced
SWEEP 3 of 8 seeds pass
```

Unobserved part: each district's unavailable hours of darkness in 2027-28. No record holds two parts of it: the nights an unmonitored light is dark before a mariner, a pilot or a round notices it (the fault report carries the report or find, never the night it went dark), and the nights a monitored lantern runs in battery-save at 40 per cent (its status reads LIT, and no register holds the setting it switches at). Both reach a year no record covers.
Instruments: the fault reports see each unmonitored outage from its report or find to its repair (blind before the report; read raw they file 3,964 hours for North Arm). The inspection rounds see each unmonitored light lit or dark on the visit night (blind between visits). The AIS counts see the traffic that could report a dark light, night by night and by class (blind to whether anyone did). The telemetry sees each lantern's dusk and dawn volts and LIT or FAULT (blind to intensity; read raw it files 525 hours for East Passage, the logged faults only). The solar record sees 62 years of daily exposure (blind to the lanterns). The datasheet gives the draw at full and at 40 per cent, the factory pair and the adjustable range (blind to any lantern's own pair).
Referee: none is shipped. No slice of the files observes when an outage began or which LIT nights were dimmed, so the calibrated route has nothing to calibrate on end to end; the falsification slice (each depot's mean overnight drop over its full-intensity drop on nights whose dusk volts sit between 12.30 and 12.44 V since a dawn under 12.20 V) is the check: the golden's pairs miss the slice's observed drop ratios by 0.0115, and every rival by 0.167 to 0.168 (no battery-save, one pair for every lantern at the fleet's median fitted pair, the maker's setting, the top of the range).
Strongest standard route: North Arm: a survival model of the time from the last known-good point to the report or find, with the find as interval-censored, fitted by district and carried forward at the record's rates (the rigorous route): North Arm at -1.93 percentage points (C1 7,936 hours), refuted by the AIS counts (the report chance per passage is one figure across districts once traffic is in the model, and North Arm's traffic in the last three seasons is under half the record's earlier level). East Passage: the telemetry's FAULT nights plus every night whose dawn volts fall under the maker's battery-save setting (the rigorous route's S2): East Passage at -0.26 (C2 1,381 hours), refuted by the falsification slice (the maker's pair misses the slice's observed drop ratios by 0.168, the golden's pairs by 0.0115).
Said out loud: S1: "an unmonitored light is dark from the night it fails, not from the night it is reported or found"; still left: the spells between known-good points assembled, the outage rate and the report chance fitted jointly on the traffic, the projection on last season's traffic and the plan, the district totals. S2: "a monitored lantern logs LIT while it runs in battery-save at 40 per cent of its rated intensity"; still left: capacity by age on the full nights, each lantern's pair from its drops, the replay over 62 seasons from its last state, the faults added.
Worth: S1 on North Arm: 6.13 percentage points, 13.4 times the family's spread of 0.459. S2 on East Passage: 1.16 percentage points, 5.8 times the family's spread of 0.200.
Regimes: S1's correction (the report chance per passage, one across districts) is checked on the six districts whose traffic did not step (Harbour Entrance, Main Channel, Inner Basin and East Passage, and the two with leisure growth, whose traffic moves smoothly), cannot be checked against any record of onset anywhere, and matters most where traffic fell (North Arm, Kelp Bay, Southern Reach); the basis is the AIS counts. S2's correction is checked on the lanterns whose dawn volts reach the setting band in the record (the low lanterns of eight districts), cannot be checked on the lanterns that never ran low, and fails at the maker's pair on the South depot's lanterns; the basis is each lantern's drops.
Sharp: S1: (1) the reflex route passes the monthly return's own figures and a year-by-year hold-out; (2) the right route commits to a report chance per passage and to last season's traffic for next year; (3) the evidence is in the inspection rounds and the AIS counts, not the fault reports; (4) the correction is small where pilots report within a night or two and large where the ferry went; (5) its own figure is C1. S2: (1) the reflex route reproduces the LIT share exactly; (2) the right route commits to a pair per lantern and to a replay from each lantern's last state over the full climate record; (3) the evidence is in the overnight volts at the fitted capacity, not the status; (4) the correction is nil on lanterns that never run low and large on the South depot's low lanterns; (5) its own figure is C2.
Earns: golden 100 (house rubric) and 100 (v4-ECF); S1 lost alone 31 and 34, filing Harbour Entrance and Main Channel; S2 lost alone 25 and 29, filing Main Channel and North Arm; the reflex route 9 and 7; the rigorous standard route 21 and 17; the run routes: calibrated 27 and 22, cut-off 9 and 7, generous 9 and 7, hedge 9 and 7; S1 fixed alone on the reflex route 25, S2 fixed alone 31; K5's best simple estimator 27 and 22; the halfway routes: S1 won with S2 at the maker's setting 48 and 49, S1 won with one fitted pair for the fleet 48 and 49, S2 won with S1 dated half way 19 and 24, by prevalence over incidence 48 and 49, as a constant report chance per district 48 and 49, on the record's mean traffic 48 and 49, each stump's one-step fix 15 and 12, both corrections at half strength 25 and 29. Every one files a wrong call.

## Stump factorial

Reflex route: the fault reports deduplicated across the two desks, the rounds and repairs keyed to the register, the telemetry's swapped batch restored, the faults logged by the telemetry counted dark, the targets and hours of darkness from the standard and the almanac, next year's rounds from the plan, the climate over the full solar record; every unmonitored outage dated from its report or find and every LIT night counted lit. It files Harbour Entrance and Main Channel and misses the call; this route is the careful but hurried pass.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| J1 when an unmonitored light went dark (S1) | stump | dated from the report or the find, or a share of the interval back, or a constant report chance per district | N20, N11, L04, L43, L39 | Harbour Entrance and Main Channel | Main Channel and North Arm (25) | no: a joint fit of the outage rate and the report chance on the traffic, then the projection |
| J2 what LIT means on a low lantern (S2) | stump | LIT counted lit, or the maker's pair for every lantern | N46, L04, L56, L57, L63 | Main Channel and North Arm | Harbour Entrance and Main Channel (31) | no: capacity by age, a pair per lantern from its drops, the replay over 62 seasons |
| J3 duplicates across the two desks | reflex | dropped | R01 | same call | - | - |
| J4 the swapped dusk and dawn batch | reflex | restored | R01 | same call | - | - |
| J5 the forward climate over the full solar record | reflex | the standard's rule | filed in the standard | same call | - | - |
| J6 next year's rounds from the plan | reflex | the plan | filed | same call | - | - |
| J7 lamp and controller faults on monitored lanterns | reflex | counted from the telemetry fault log | filed | same call | - | - |

Level: 4. Two necessary stumps, neither sufficient: each dropped alone files a different wrong pair (Harbour Entrance with Main Channel; Main Channel with North Arm), and each fixed alone on the reflex route files the other's.

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| North Arm | +2.65 (over Main Channel) | 0.459 | -2.45 | -2.45 | J1 (S1) |
| East Passage | +0.31 (over Main Channel) | 0.200 | -0.67 | -0.67 | J2 (S2) |
| Main Channel | -0.31 (under East Passage) | 0.155 | 0.38 | 0.38 | forced (third on the golden; first on the reflex route) |
| Harbour Entrance | -0.45 (under East Passage) | 0.108 | 0.25 | 0.25 | forced (fourth on the golden; second on the reflex route) |

Direct route: the authority's monthly availability return read at face value (the fault log's report-to-repair hours and the telemetry's status), which is the reflex route's own figure for every district; it files Harbour Entrance and Main Channel, whose Category 1 targets of 0.2 per cent make every logged hour count five to fifteen times as much as elsewhere, and leaves North Arm and East Passage under target.

## Data provenance

Source: generated by the generator from a simulated process (the weather, the lights, the traffic, the crews, the inspection rounds, the telemetry), seeded; no public data is used as is except where the build chooses a public solar record of the right latitude, recorded in `metadata.json` with its license.
Behaves like the real thing: outages of beacon and buoy lights at rates of the order the IALA guidance on availability quotes, with a winter excess; a mariner's report as a race between passages in sight and the next round; a solar lantern's charge balance with a datasheet's draw, a low-voltage disconnect, a battery-save threshold with hysteresis, capacity fading a few per cent a year and panel yield following the daily solar exposure at 42.1 S.
Genuine patterns: (1) the winter excess in outages and the winter trough in solar yield, so both stumps bite in the same months; (2) the ferry's step down in May 2024 in three districts and the leisure growth in two others, with a strong summer swing in the marinas; (3) capacity fade with lantern age and the battery-change cycle; (4) pilot passages in the two pilotage districts, which report far more often than general traffic; (5) repair waits that lengthen in the remote districts.
Problems by process: duplicated fault reports (two desks open one each), late-entered rounds, AIS gaps on receiver outages, telemetry gaps on GSM drop-outs and a firmware batch that swapped dusk and dawn volts, two identifier formats, solar record gaps.
License: not applicable (generated); a public solar record, if the build uses one, carries its own license in `metadata.json`.
Used as is: not applicable.
Breadth: nine districts, 836 aids, 2,922 nights of traffic per district, about 730,000 lantern nights of telemetry, sixty-two years of daily solar exposure; deciding which records answer which part of unavailability is the work.

## Template check

Chain signature: assembly-reconciliation, missingness-measurement, forecasting, missingness-measurement, modeling, validation, synthesis
Question form: where (which two districts take the retrofit), with how much for each district and the two quantities by name
Nearest build: `skeleton.py check` puts task7 architecture 11 (spent) and ag_task9 v1 nearest, at severity none; neither shares a deciding lesson's resolving move, a file role or the answer pattern. On chain and shape, precut puts task13 and task16 nearest (both rank candidates under a cap): task13 ranks repeat fault locations by their true place and cause under a crew-day allowance, and task16 ranks matching rules by errors no confirming record sees in full; here a report race and a device's own status each hide a different part of availability, each is recovered by its own fitted model and carried to a forward year, and the weight sits on modeling, not on measurement (task13) or a hard-to-measure quantity (task16).

## Frontier check

Precedents: R2: N20 (a quantity between two reads spread as if it ran evenly, here the dark spell dated from the report), N11 (a passed inspection taken to certify the light lit until the next record), L04 (the caveat flagged and the recorded outcome kept). R3: L43 (declined to estimate what the record no longer carries), L39 (an effect held at one pooled average while each district moves along the traffic it depends on). R4: N46 (a response priced at face value beside the run's own fitted evidence), L56 (a recording effect seen and kept as a sensitivity), L57 (a threshold cut on the volts in place of the fitted replay), N35 (weakly identified per-lantern settings pooled and kept). R5: L63 (one decisive step fitted, the other input left at today's level). R6: L28 (the estimator certified with checks that cannot see the problem). R7: L63, L09.
Shallow path checks: the reflex route reproduces the authority's monthly availability return to the hour (it is that return's own method), passes a year-by-year comparison of logged outage hours and a hold-out by district, and its LIT share matches the telemetry's status column exactly. The checks of another kind: for S1, the inspections that found a light dark against the spells the report race leaves open, which needs the inspection rounds at the grain of the visit against the AIS counts at the grain of the night; for S2, the falsification slice (each depot's mean overnight drop over its full-intensity drop on nights whose dusk volts sit between 12.30 and 12.44 V since a dawn under 12.20 V), which needs the telemetry at the grain of the lantern night against the capacity fitted on the full nights: the golden's pairs miss the slice's observed drop ratios by 0.0115, and every rival by 0.167 to 0.168 (no battery-save, one pair for every lantern at the fleet's median fitted pair, the maker's setting, the top of the range).
Assumption made false: "a light is lit until someone logs it dark, and a lantern that logs LIT is showing its charted light". The world makes it false twice: an unmonitored light goes dark on its own night and stays dark until a passage in sight reports it or a round finds it, and the chance of a report falls with the traffic, which the ferry's withdrawal cut by more than half in three districts (the AIS counts and the inspection rounds test it); a lantern below its depot's unrecorded battery-save setting runs at 40 per cent and still logs LIT (the overnight drops at the fitted capacity test it).
Forcing: the call is the top two of nine. The admitted family's nearest approach to the line is 0.218 percentage points (the lowest of East Passage and North Arm against the highest of the other seven under any admitted rebuild). The shortcuts across it: S1 lost files Harbour Entrance and Main Channel, S2 lost Main Channel and North Arm, the reflex route Harbour Entrance and Main Channel, the rigorous route Harbour Entrance and Main Channel, the calibrated route Harbour Entrance and Inner Basin, the cut-off Harbour Entrance and Inner Basin, K5's best simple estimator Harbour Entrance and Main Channel. Fitted inputs moved by their spread (each rate at either end of its 90 per cent interval, each district's forecast at either end of its own, each half of the record, the freer and pooled terms, the windows): the call holds under all 1,536.
Noun swap: the nearest task by `skeleton.py check` is task7 architecture 11 (spent) and then ag_task9 v1; with their nouns swapped in, no deciding lesson, move or file role carries across beyond the generic ranked form. Severity none. Against the client's library and the three approved sheets `skeleton.py check` returns no severity.
Closed strategies: the call turns on `device_setting_replay` (S2) and `detection_rate_changes_outcome` (S1); neither is closed (`skeleton.py closed` prints "the call turns on device_setting_replay (open); closed supporting steps none"). Nearest cards: "a source that reads high or low, calibrated on checked cases" and "instrument change" for S2; "reporting lag", "dependent capture" and "groups recorded less completely, grossed up by completeness" for S1. Beyond those fixes: S1 estimates when each outage began, which no record holds, from a report race whose chance rides on the night's traffic, jointly with the outage rate, and carries it to traffic the record has seen for three seasons only; no completeness share or lag distribution is shipped or checkable, and grossing the logged hours up by any share leaves the per-district traffic dependence out. S2 estimates each lantern's unrecorded battery-save and restore pair from its own physics (the overnight drop at its fitted capacity) and replays the forward year over 62 climate seasons from its last state; no checked lantern calibrates a factor, the status column never changes, and the setting differs by depot with no register. Closed lessons kept as supporting steps: none deciding; the forward climate over the full record (next to "a projection that holds fixed what the change will move") is filed in the standard and is a reflex.
Decisive steps: S1: the answer it owns is North Arm's unmonitored dark hours in 2027-28, 52,326 hours (band 47,310 to 57,460); the prompt asks for "the hours North Arm's unmonitored lights will be dark", in the spreadsheet; its evidence sits in the inspection rounds (found lit or dark), the fault reports (source, logged date) and the AIS counts (by night and class); once named, four steps remain (the spells assembled, the joint fit, the projection on last season's traffic and the plan, the district totals). S2: the answer it owns is East Passage's monitored unavailable hours, 2,927 hours (band 2,623 to 3,293); the prompt asks for "the hours East Passage's monitored lanterns will count as unavailable", in the spreadsheet; its evidence sits in the telemetry's dusk and dawn volts against the datasheet's draw and the register's battery size; once named, four steps remain (capacity by age on the full nights, each lantern's pair from its drops, the replay over 62 seasons, the faults added). Independence: S1 left out alone files Harbour Entrance and Main Channel (North Arm -2.43, C1 3,964 hours, C2 2,927 kept) and earns 31; S2 left out alone files Main Channel and North Arm (East Passage 0.21, C2 525 hours, C1 52,326 kept) and earns 25; both left out file Harbour Entrance and Main Channel (C1 3,964, C2 525) and earn 9.
Run routes: generous (every outage from the last known-good point, the top of the datasheet's range for every lantern): Kelp Bay and North Arm, C1 142,083 and C2 4,635 hours, earning 9. Calibrated (the dark share at inspection visits over the outage rate as the nights an outage stays dark, and one fitted pair for the fleet): Harbour Entrance and Inner Basin, C1 17,682 and C2 1,355 hours, earning 27. Hedge (the logged record central, the corrections carried as sensitivities): Harbour Entrance and Main Channel, C1 3,964 and C2 525 hours, earning 9. Cut-off (every night whose dawn volts fall under a threshold counted in battery-save all night, and outages dated from the report): Harbour Entrance and Inner Basin, C1 12,333 and C2 525 hours, earning 9. The misses fall on both sides of the line: the generous route and each stump over-corrected alone land over (S1 over files Kelp Bay and North Arm, S2 over Inner Basin and North Arm; C1 142,083 and C2 4,635 hours against bands of 47,310 to 57,460 and 2,623 to 3,293), and the hedge, cut-off, calibrated, rigorous and reflex routes under (C1 3,964 to 17,682 hours; C2 525 to 1,381).
Validation handles: files against the two stumps' parameters (when each outage began and the report chance per passage; each lantern's battery-save pair). Fault reports: no and no (report or find date only). Inspection rounds: no and no (found lit or dark on the visit night; the spell's start stays open). AIS counts: no and no (traffic, not reports). Telemetry: no and no for the target (status LIT throughout; the volts identify the pair only through the fitted capacity and the datasheet's draw, which is the golden's own estimator, not a check against a known pair). Telemetry fault log: no, no. Solar record: no, no. Register: no, no (battery and panel, no setting). Standard, datasheet, plan: no, no (definitions, the factory pair and the range; no lantern's own setting). Monthly returns: no, no (the logged measure). No pair of files gives a tally beside a total for either parameter, and no shipped slice observes either: no referee is shipped, and the falsification slice is the check.
Forward window: the forward year's figure is not the record's own rate restated. The record's own logged availability carried forward (the logged return's method on 2019-27) gives Harbour Entrance 0.25 and Main Channel 0.38 over target, North Arm 2.45 and East Passage 0.67 under, C1 3,964 and C2 525 hours (the reflex route's own figures); the golden's forward figure differs because North Arm, Kelp Bay and Southern Reach have run on the lower traffic for three seasons of eight, so the record's mean report chance overstates next year's, and because each lantern starts the year from its own last state and the year's weather is drawn from 62 seasons, not the eight in the record.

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
| SF9 | the winter excess | (a) one seasonal term in the outage rate, peaking at midwinter; (b) none; (c) peaking 15 nights either side | (a) | (b) refused by its likelihood ratio (printed); (c) admitted, same call |
| SF10 | one report chance or two | (a) one for pilot passages and one for other traffic; (b) one pooled | (a) | (b) refused by its likelihood ratio (printed) |
| SF11 | repair waits and the on-the-spot share | (a) the whole record's; (b) the last three years' | (a) | (b) admitted when its own test finds no change; same call |
| SF12 | capacity fade | (a) exponential in age; (b) a straight line | (a) | (b) admitted when its likelihood ratio allows it; same call |
| SF13 | each lantern's own pair or one pair for the fleet | (a) each low lantern's own pair; (b) one pair for every lantern | (a) | the falsification slice: (b) reproduces neither the depots' observed drop ratios (printed) nor the slice's spread; the datasheet's adjustable range admits any pair in it |
| SF14 | the lanterns' state on 1 October 2027 | the last recorded dusk and dawn volts and status of each lantern | as filed | the telemetry's last night |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| The category targets | 0.2, 1.0 and 3.0 per cent unavailable; each district's category | `aton_availability_standard.pdf`, the targets and the table of districts |
| The hours of darkness | sunset to sunrise, night by night | `harbour_almanac_2019-2028.csv`; the definition in `aton_availability_standard.pdf` |
| The year | 1 October 2027 to 30 September 2028 | the prompt; `aton_availability_standard.pdf`, the measurement year |
| The forward weather | the station's 62 seasons from 1965-66 | `solar_exposure_daily.csv`; the autonomy rule in `aton_availability_standard.pdf` |
| Battery-save intensity | 40 per cent of rated | `halcyon_sl40_datasheet.pdf` |
| Lamp, controller and AIS draw; the rest-volts curve; the low-voltage disconnect | as stated | `halcyon_sl40_datasheet.pdf` |
| The factory pair and the adjustable range, with the restore at least 0.10 V above the setting | 11.85 and 12.15 V; 11.80 to 12.30 and 11.90 to 12.80 V | `halcyon_sl40_datasheet.pdf` |
| Battery capacity and panel size by lantern | as registered | `aids_register.csv` |
| Next year's rounds | by district and month | `inspection_plan_2027-28.xlsx` |
| Next year's traffic | last season's nights | `ais_passages_nightly.csv`; estimator family: the 6, 24, 36 and 96-month windows run in the battery and refused by their own tests (stat 15.14, 3.10, 4.20 and 21.95, printed) |
| Repair waits and the on-the-spot share | the record's, by district | `fault_reports.csv` and `inspection_rounds.csv`; the last three years' waits and share admitted to the battery (stat 1.59 and 0.01), inside each band's spread |
| Capacity by age | fitted on the full-intensity nights | `lantern_telemetry.sqlite` and the rated amp-hours in `aids_register.csv`; the straight-line form run in the battery and refused by its test (stat 4.01), and the fit's own interval inside each band's spread |
| The S2 slice cuts (dusk 12.70 V, dawn 12.32 V for the full nights; the fit's step 0.01 V and ceiling 12.72 V) | as in `s2_fit` | estimator family: the cuts at 12.75 and 12.40 V and the yield from days that could not have passed 12.65 V admitted (stat 0.54 and 0.86), a 0.02 V grid refused (stat 22.25), inside each band's spread |
| Every rate and chance of S1 | fitted | fitted from `fault_reports.csv`, `inspection_rounds.csv` and `ais_passages_nightly.csv`; no dial of `LAM`, `AMP`, `RG`, `RP` or `PFIX` is used by the golden, and the battery's measured spread sets each band |

Variant battery: 1,536 variants of the golden's conventions were run (S1: 128, crossing the fitted inputs at either end of their intervals, each district's forecast at either end of its own, the freer Category 3 factor, each half of the record, the winter excess shifted 15 nights either way, the traffic windows, the waits and the on-the-spot share from the last three years; S2: 12, crossing the slice cuts, the fit's step and ceiling, the capacity form and each district's battery-save hours at either end of its interval); every admitted variant files one call, East Passage and North Arm, and the refused ones are refused by a printed test.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: the nine districts and every aid on the register at 30 September 2027, monitored or not (SF4) |
| 2 | Members not yet observed: outages that begin in the forward year, and battery-save that the forward year's weather brings, from each lantern's state on its last recorded night (SF14) |
| 3 | Outcome: an hour of darkness an aid does not show its charted character at its nominal range (SF1) |
| 4 | Darkness: sunset to sunrise at the harbour, night by night, from the almanac table (SF2) |
| 5 | Window: 1 October 2027 to 30 September 2028 (SF3) |
| 6 | Unit: percentage points of unavailability above or below the category target; hours for the two named quantities |
| 7 | Comparison: each district's IALA category target (SF5) |
| 8 | Tie rule: districts ranked on the figure; no pair of districts within 0.218 percentage points of each other at the line under any admitted rebuild |
| 9 | Expected: over outages, reports and weather; the solar record from 1965 for the weather (SF6) |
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
| 20 | Estimator family: 1,536 admitted rebuilds file one call; each band is their range with a quarter of the width each side |
| 21 | Deliverable schemas: free in layout; the workbook's first sheet carries the ranking and the call, the first slide the call |
| 22 | Precision: stated in the answer blocks with each band; never in the prompt |

## Literal reader

"The two districts furthest short of their availability targets in the year from 1 October 2027", with the standard's definition of unavailability (any hour of darkness an aid does not show its charted character at its nominal range), its district measure and its category targets, gives each district's expected unavailable aid-hours of darkness over its aid-hours of darkness, less its target, and the top two: East Passage and North Arm. "Its expected unavailability over that year in percentage points above or below its category target" gives the nine figures of Ask 1. "The hours North Arm's unmonitored lights will be dark" gives the expected dark hours of the district's unmonitored lights over the year, summed: 52,326 hours. "The hours East Passage's monitored lanterns will count as unavailable" gives the expected hours of darkness its monitored lanterns spend in battery-save or out with a fault, summed: 2,927 hours. No sentence read literally gives another figure.

## Prompt contract

A rewrite may not drop or change: "lantern retrofit"; "covers two districts"; "furthest short of their availability targets"; "the year from 1 October 2027"; "records run to the end of September 2027"; "has to be estimated"; "for every district"; "expected unavailability"; "percentage points above or below its category target"; "the hours North Arm's unmonitored lights will be dark"; "the hours East Passage's monitored lanterns will count as unavailable"; "a spreadsheet with the districts ranked"; "a few slides". It must never add: the number of aids or lanterns; the words battery-save, dimmed, 40 per cent, report, mariner, inspection, traffic, ferry, depot, setting, onset, undetected, hidden; any method; any file name; who is asking; a rounding.

## Build brief

World: the Corran Harbour Authority (invented), a harbour authority at 42.1 S in Tasmania, keeps 836 aids to navigation in nine districts (the district table `D` in `generator/core.py`: category, unmonitored lights, buoy share, the low lanterns' panel-to-draw ratios, the other monitored lanterns, the depot, nightly passages and their change, the summer leisure swing, pilot passages, the inspection interval, the repair waits). 586 lights on beacons and buoys have no monitoring: an outage is known when a mariner reports it to the VTS desk, a pilot reports it, or an inspection round finds it, and it is repaired after a wait (on the spot for about seven finds in ten). 250 solar lanterns of one model, the Halcyon SL-40, carry telemetry: each night the controller logs dusk and dawn battery volts and a status, LIT whenever the lamp is energised, FAULT on a lamp or controller fault; below its battery-save setting the lantern drops to 40 per cent intensity and still logs LIT, and it returns to full intensity once the battery passes its restore setting. Two depots set the lanterns: Ketch Point depot (Harbour Entrance, Inner Basin, Marina Approach, North Arm, Kelp Bay) keeps the maker's pair, Swanwick depot (Main Channel, East Passage, Outer Banks, Southern Reach) raised it, and neither records a setting. The ferry to North Arm, Kelp Bay and Southern Reach was withdrawn in May 2024; leisure traffic in Marina Approach and Outer Banks grows each year. The 2027-28 inspection plan keeps each district's rounds. The process is simulated night by night from 1 October 1965 (the solar record) and from 1 October 2019 (everything else) to 30 September 2027; the year to estimate runs from 1 October 2027. The build's generator imports `world` from `generator/core.py` with the frozen seed and writes every file from its arrays; no dial is typed again.
Frozen: `SEED = 12`; the district table `D`, `LAM`, `AMP`, `RG`, `RP`, `PFIX`, `STEP_YR`, `DEPOT`, `FACT`, `RANGE`, `HYST`, `A_AIS`, `DIM`, `V0`, `VS`, `VLVD`, `SIG_V`, `FADE` and every other module constant; the golden estimators (`s1_fit` with `s1_forward`, `s2_fit` with `s2_seasons`, `monout`), the figure definitions in `short`, the battery and its admission tests, every route and its family, the falsification slice, the bands, the K rows. The golden figures and bands are the tables in `## Stump core`. A gate that cannot pass inside these goes back to the architect.
Files: (1) the aids register, `aids_register.csv`, one row per aid (aid, name, district, IALA category, structure beacon or buoy, monitored or not, lantern model, panel watts, battery amp-hours, commissioning date, last battery change); no battery-save setting and no depot. (2) the fault reports, `fault_reports.csv`, one row per outage of an unmonitored light reported or found (aid, date and time logged, source VTS mariner report, pilot report or inspection find, repair date), 2,563 outages (2,296 reported, 267 found at a round), with the second desk's copies of some; the 10 to 20 page file. (3) the inspection rounds, `inspection_rounds.csv`, one row per aid per visit (date, aid, found lit or dark, repaired on the spot or logged), entered a day or two late. (4) the AIS passage counts, `ais_passages_nightly.csv`, one row per district per night per class (general, pilot), 2,922 nights by nine districts (the 20,000-row file), with receiver gaps. (5) the lantern telemetry, `lantern_telemetry.sqlite`, one row per lantern per night (dusk volts, dawn volts, status), about 730,000 rows, with GSM gaps and the firmware batch that swapped dusk and dawn. (6) the telemetry fault log, `lantern_faults.csv` (lamp and controller faults with start and end). (7) the daily solar exposure, `solar_exposure_daily.csv`, the station's record from 1 October 1965, with flagged gaps. (8) the harbour almanac, `harbour_almanac_2019-2028.csv`, sunset and sunrise for every date from 1 October 2019 to 30 September 2028 (the hours of darkness, `dark_hours` in `core.py`). (9) the availability standard, `aton_availability_standard.pdf` (exported by a word processor): the IALA categories and targets (0.2, 1.0 and 3.0 per cent unavailable), the table of districts and categories, the definition (an aid is unavailable on any hour of darkness it does not show its charted character at its nominal range; the hours of darkness are sunset to sunrise), the district measure (unavailable aid-hours over aid-hours of darkness), the measurement year, and the rule that a solar light's autonomy is assessed over the station's full solar record. (10) the lantern datasheet, `halcyon_sl40_datasheet.pdf`: the nominal range at full intensity, battery-save at 40 per cent intensity, the factory pair 11.85 and 12.15 V, the adjustable range 11.80 to 12.30 V and 11.90 to 12.80 V with the restore at least 0.10 V above, the lamp, controller and AIS draw, the low-voltage disconnect, the rest-volts curve, the status logic (LIT while the lamp is energised). (11) the 2027-28 inspection plan, `inspection_plan_2027-28.xlsx`, rounds by district and month, with no notes. (12) the monthly availability return the authority files, `availability_returns_2019-2027.xlsx` (the logged record by its own stated method). (13) and (14) two files that look relevant and are unused, unlabelled: the buoy mooring and chain inspection log, and the lamp and spares stock list. Every pin's home is a column, a lookup table or one of the governing documents; no data dictionary, field notes, readme or manifest.
Never filed: any battery-save setting of any lantern or depot, or a sentence that a depot set its own; a dimmed, battery-save or 40 per cent flag in the telemetry; any onset date or estimated dark start for an outage; any sentence linking the chance of a report to traffic, or saying how long lights stay dark before a report; the words hidden, undetected, latent, dimmed hours, true availability; a ranking of districts on anything but the logged return; any file whose name states its role.
Goldens: the workbook (first sheet the call and the nine districts ranked by expected unavailability against target with bands and a chart; a sheet for each component with its band; a sheet carrying the battery table, so `submission.md` does not); a few slides (the first states the call and what it rejects: the logged return's Harbour Entrance and Main Channel). `submission.md` at about 25 kB or under. The Critical Components are two lines: North Arm's unmonitored dark hours 52,326 hours (band 47,310 to 57,460) and East Passage's monitored unavailable hours 2,927 hours (band 2,623 to 3,293), no method clause. The Supplementary Questions are one entry: the nine districts' figures against target with their bands.
Free: every noun beyond the people and the names above, the Layer 1 texture within the kinds listed, the two unused files' content, the documents' layout and genre, sheet and slide design.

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
