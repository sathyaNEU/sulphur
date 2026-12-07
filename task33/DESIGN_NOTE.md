# task33: where each strut workshop stands under the repair agreement, on workmanship returns the records never label

Status, 2026-12-07: DESIGN, after one hardening round on the core. The core is proved in `generator/core.py` (seed 14, `CORE PASS level 4  task33`, about 70 seconds). Nothing is built. Every figure below was printed by that run or by `core.py --sweep`.

## Draw

Subdomain: Reliability & life data analysis (Physical & Environmental Sciences)
Analysis type: Root-Cause Analysis
Answer shape: ranked causes with their contributions (each workshop's early returns split between its own work and two standing causes it does not own, with the band of the agreement on top)
Weight: attribution. The last three builds on the board put their weight on modeling a forecast (task30), allocation (task3) and measurement (task31); here the work is giving each early return to the cause that produced it when no record names the cause.
Data-native sentence: a strut is a rotable, so every early return sits on two histories at once, the serial's (which workshop touched it, which fitments came before) and the truck position's (what came off there before), and the refit rule ties the two together, so neither history can be read on its own.
Decision: Tarnup Ridge Iron reviews its strut repair agreement after the 2026 close. Each of four workshops is placed in one of the agreement's three bands on its workmanship returns per 100 jobs fitted since 1 January 2021: standard met (under 11), improvement plan (11 to under 32), step-in (32 and over). The same estimates say which 2026 warranty claims are withdrawn and how many positions each pit carries into the January 2027 shutdown with an excluded condition.
Members: A, the Voss-Hadley exchange centre (the maker's, full rebuilds); B, Redbank Cylinder Works (reseals for the middle pit, and full rebuilds for the middle and south pits from week 182); C, the Brolga site workshop (the north pit's own, reseals); D, Kestrel Field Hydraulics (the south pit's contractor, reseals).
Decision form: `banded_call_on_figure`. The agreement is itself banded, so the form is the decision's own; `set_over_threshold` (six live builds) was avoided, and the guard's WARN that the banded form is on five live builds is answered here: no other form states this call.
Deliverables: a workbook, a few slides and a CSV. The slides are for the agreement review meeting; the CSV is the list planning loads into the shutdown system. The set of a CSV with a workbook alone, which the guard flagged, is not used, and no written document is asked for.
Retrospective call, with its reason: the agreement measures each workshop over the term to date, so the banded figure is about jobs already fitted. The forward quantity is the stock each pit carries into 2027 (Ask 3).
People: Denise Macdonald, Wesley Burch, Regina Lopez (from `guard.py names --geo AU --seed 33`).
Guard: `guard.py check` on the registered card returns WARN and no BLOCK. `repeat.gate_g` (decomposition and attribution, as task31): the mechanism is honestly attribution and is kept. `skeleton.house_lesson` on both deciding lessons (two and three live builds): neither is on an accepted task, and neither build pairs a state on the serviced item with a state on the place it is fitted. `skeleton.house_shell`: answered above.

## Stump screen

Seven candidates went through the twenty-two tests. Two are kept as stumps on different axes; none of the others reached a third stump, so the build is level 4.

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| The strut's own standing defect (a scored rod and barrel) arises at about one unscheduled changeout in eight, stays on the serial through every reseal and goes at a full rebuild | a strut back from a workshop is as good as that workshop's work (L57, L58, L64) | the serial's own fitment history across workshops and workscopes, against the job cards | none | kept, S1, opens D |
| The truck side of a position (the mounting) is damaged at some changeouts and takes off whatever strut is fitted until it is put right; exchange units and new struts are the only units fitted after an early return | an early return belongs to the strut and its last workshop (L57, L08, L26, L63) | the position's history across serials, against the maintenance standard's refit rule | none | kept, S2, opens A |
| Rod wear runs on hours since the last full rebuild, and a reseal does not reset it | hours since the last job is the strut's age | job cards with the workscope | 1 (the clock card), 2 (a reflex once the workscope column is read) | kept as a supporting hazard term in every route, not a stump |
| Overloaded trucks take struts off sooner | the trucks are worked alike | the weekly hours and payload file | 2 (one covariate, modelled on sight), 13 (no member of its own) | kept as a supporting term (the overload term), not a stump |
| A reseal on a worn rod fails sooner than a reseal on a fresh one | workmanship is one figure per workshop | job cards against hours since full rebuild | 2, 9 (worth under three times the spread), 13 | rejected |
| Struts taken off early by plan are re-gassed and refitted with no job | every fitment follows a job | the tracker against the job cards | 3 (a filed rule), 4 | filed as the WHAT of "jobs fitted" |
| Rod wear as a fifth member with its own line | wear is the maker's design, not a cause to rank | the wear bands | 9, 13 | rejected |

## Deep reasoning

Task type: `reliability-life-data` (Reliability analysis: life-data analysis, accelerated testing, failure modeling), serving Root-Cause Analysis: the root cause of early-life failures on a repairable rotable from fleet life data, with competing failure causes and imperfect repair.
Domain test: the results are life-data quantities: a hazard by hours since the job (workmanship), a hazard by hours since full rebuild (rod wear), a base rate by site, and two standing defects that persist across fitments. The field's analyst fits recurrent failures with competing causes and asks how good each repair leaves the unit.
Swap: put clinics, patients and re-admissions in the call sentence and it stops making sense, because a patient is not taken out of one bed, resealed by another clinic and put into a different bed whose own condition survives the change; the two crossed histories that identify the two defects exist only for a rotable.
Where the weight sits: the two component figures (R2, R3) and the three results that need both. The work is long because every return has four candidate causes and the two standing ones are states that change at changeouts, so they are followed fitment by fitment along two sequences that meet at every fitment.
Layer 1: duplicate and late-booked work orders (the CMMS allows a changeout to be booked from the workshop and from the pit); serial numbers keyed with and without the maker's prefix (two systems); hour meters replaced and reset (a truck's cumulative hours step down); job cards missing a workscope code (old paper cards); weeks without hours for parked trucks. None decides a result: every route cleans them the same way and the counts land on 13,085 fitments and 8,427 jobs fitted.
Not one thing: the strongest single piece is the truck-side defect with the refit rule. A run that nails it and nothing else files (1, 2, 1, 2): D in step-in at 58.3, B in step-in at 34.1 and C on an improvement plan at 22.4, and still has D's rate, B's and C's rates, three claim counts and three pit counts to earn.
One-fact test: the most useful sentence is "a strut's early return can be the fault of the truck position it was fitted to, and exchange units are the only units fitted after an early return". It rescues R3 in full and part of R5, 2 of 8 results, and leaves the call wrong.
Not semantics: every field, unit and clause read correctly gives the plain competing-hazards fit, which files 58.8, 50.3, 34.0 and 59.3, all four in step-in. The agreement's exclusions are read correctly by every route; no record says which returns they cover.
Not rule application: the agreement, the maintenance standard and the planning standard define the measure, the bands, the window, the refit rule and the provision. Applying all of them leaves the split of each return between causes, which no filed procedure performs.
Estimand: filed in the service agreement (the workmanship return and its two exclusions, jobs fitted, the term to date, the bands at 11 and 32, the 2,000 fitted-hour warranty window, a claim withdrawn where it is more likely than not that an excluded cause produced the return), the maintenance standard (workscopes, the refit rule, the rebuild interval, the re-gas rule) and the planning standard (the shutdown provision is the expected number of fitted positions carrying an excluded condition at the year end, each position counted at its chance). See the fork table.
No decoy: no memo, draft or report carries a wrong number. The 2026 claims register is the booked measure computed correctly (every changeout inside 2,000 fitted hours of a job is lodged against the workshop); it answers a shallower quantity and Ask 2 prices it on the golden's footing. No shipped file states a rate per workshop.
No replay: no result re-derives a published figure and no stated number is wrong.
Pinned: 41 rebuilds of the golden's conventions, 36 admitted and 5 refused by a printed test; every admitted rebuild files (1, 1, 0, 1) and no member comes within 21 per cent of a line. Every rival route is ruled out by the repeat-return check (R7).
Run forecast: R2 and R3, method shortcut (shared frailties, a lagged-outcome regression, a comparison with new struts or a cut at the warranty window, where a state has to be followed); R4, unfinished chain (one history fitted and the other left); R5, method shortcut (a repeat rule in place of each claim's chance); R6, dismissed own evidence (the flagged units computed, then set aside as too few to matter, or a rule that flags hundreds); R7, self-confirming check (a hold-out of the same model on the same rows); R8, first story (all four over the upper line, so the agreement's measure "is confirmed", or all four under the lower line once every repeat is excluded).
Strategy label: UNTESTED: no platform round on file prices a state on the serviced item paired with a state on the place it is fitted (`references/sulfur-strategies.md` has no row for it).
Depth level: 4. Two independent judgments, each with its own fitted estimator and its own graded figure; three distinct wrong calls on the lattice ((1, 2, 1, 2), (2, 2, 0, 1), (2, 2, 2, 2)) and eleven more from the run routes and the shortcuts ((2, 2, 1, 2), (0, 0, 0, 0), (1, 1, 0, 2), (0, 1, 0, 1), (1, 0, 0, 0), (1, 1, 1, 2), (1, 1, 1, 1), (0, 0, 0, 1), (0, 2, 1, 2), (2, 1, 1, 2), (1, 1, 0, 0)), on both sides of both lines.
Lesson: a repaired unit's early failures have to be split between the repair, a condition the unit kept through the repair and a condition of the place it was fitted, and when the rule that picks the next unit depends on the last outcome, the split comes only from following both histories together. No accepted task teaches either lesson; our live builds that carry one of them (ag_task1, ag_task12; task13, task28, ag_task8) carry no second state on the place of fitment.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | The fitment histories on two keys: 13,085 fitments to 31 December 2026, 8,427 jobs fitted (A 2,605, B 2,669, C 2,349, D 804), each fitment with its hours and how it ended | assembly-reconciliation | the tracker, the job cards and the weekly hours | exact | narrow look: every route reaches it; nothing is lost here | - | Step-by-Step (the base, never a graded figure) |
| R2 | D's workmanship returns per 100 jobs fitted: 22.5 | modeling | the agreement's definition; the serial histories | 19.6 to 24.7 | method shortcut: a frailty per serial, a lagged outcome or a cut at the window in place of a state that a reseal keeps and a full rebuild clears; files 58.3 with the state left out, 8.7 to 11.6 on a cut at 1,500 or 2,000 hours | R1 | Component 1 (S1's own figure) |
| R3 | A's workmanship returns per 100 jobs fitted: 24.8 | causal-reasoning | the agreement's definition; the position histories and the refit rule | 19.2 to 26.7 | first story, on either side: the exchange centre's units come back early, so its work is the worst (55.7), or every one of its jobs follows an early return at the position, so none of it is its own (0.0 to 6.3 on every cut) | R1 | Component 2 (S2's own figure) |
| R4 | B's and C's workmanship returns per 100 jobs fitted: 20.1 and 1.3 | modeling | the same fit | 18.0 to 21.7; 0.0 to 3.2 | unfinished chain: one history fitted and the other left, 34.1 and 22.4 or 35.9 and 8.5 | R1, R2, R3 | Ask 1 |
| R5 | The 2026 warranty claims that fall under the exclusions, by workshop: A 85, B 237, C 132, D 66 | decomposition-attribution | the agreement's withdrawal clause; the claims register | 80.8 to 106.2; 228 to 258; 129.2 to 133.8; 62.5 to 77.5 | method shortcut: a repeat rule in place of each claim's chance, 128, 355, 132 and 82 | R1, R2, R3 | Ask 2 |
| R6 | Fitted positions expected to carry an excluded condition at 31 December 2026, by pit: north 13.8, middle 8.3, south 5.4 | uncertainty | the planning standard's provision | 13.3 to 15.3; 7.1 to 9.1; 4.7 to 6.6 | dismissed own evidence: the frailty flags give 0, 1 and 1 and are set aside; a repeat rule gives 306, 319 and 232 | R1, R2, R3 | Ask 3 |
| R7 | The repeat-return check: early returns expected from the past alone on fitments that follow two early returns in a row of the same serial, the second through a reseal, and on fitments that follow two in a row at the same position: 1,084 and 1,720 expected against 1,072 and 1,736 observed | validation | the rows themselves | miss 28; every rival 453 or more | self-confirming check: a hold-out of the same model, which passes | R1, R2, R3 | Step-by-Step (the closing check, why no other conclusion survives) |
| R8 | The banded call: A improvement plan, B improvement plan, C standard met, D improvement plan; no workshop in step-in | synthesis | the bands at 11 and 32 | holds under 36 of 36 admitted rebuilds | first story: all four in step-in on the booked measure, or all four meeting the standard on a cut at the window | R2, R3, R4 | Recommendation |

Carry-forward: S1 owns D's rate (Component 1) and S2 owns A's rate (Component 2); each falls with its own stump alone. B's rate, C's rate, the north pit count and B's and C's claim counts fall with either stump (5 of the 9 ask figures); the middle and south pit counts and D's claim count fall with S1 alone; A's claim count falls with S2 alone. No graded figure is silent on the reflex route.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| The strut's own standing defect | constructed by the simulated process | no: it arises at about one unscheduled changeout in eight at every pit and follows the serial to whichever workshop and pit comes next | modelling (no column, no document entry; the agreement's exclusion names the category) | modelling: a state followed along the serial, fitted jointly | keep |
| The truck-side standing defect | constructed by the simulated process | no: every pit, at 2.3, 1.5 and 0.12 times the base chance, and every workshop's units meet it | modelling | modelling: a state followed along the position, fitted jointly with the refit rule's exposure | keep |
| The refit rule | an operating rule, stated plainly in the maintenance standard | no: every pit | reading the standard | none on its own: it is why a site average, a lagged outcome and a comparison with new struts all fail | keep |
| The 2024 rebuild interval and the mid-2024 contract change | operating changes, stated in the standard and the agreement | no | reading | routine | texture |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 fitment histories | Partly | Right | Right |
| R2 D's rate | Missed | Missed | Right |
| R3 A's rate | Missed | Missed | Right |
| R4 B's and C's rates | Missed | Missed | Right |
| R5 claims under the exclusions | Missed | Missed | Right |
| R6 positions by pit | Missed | Missed | Right |
| R7 repeat-return check | Missed | Missed | Right |
| R8 the banded call | Missed | Missed | Right |
| Roughly | 0.5 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (the build writes effort.json; at design the columns are core.py's lattice: the quick pass is the booked measure, the careful but hurried pass is the reflex route)
Largest single hint: "a strut's early return can be the fault of the truck position it was fitted to, and exchange units are the only units fitted after an early return"; rescues 2 of 8 results (R3 in full, part of R5)
Pair estimate: 43 (the dearest setting of the four run routes on the house rubric, the comparison with new struts with the cut-off's net figure for the workshops it cannot reach; the reflex route earns 9, a run that loses one stump 37 at most, and the dearest halfway route 48, see Earns)

## Stump core

`generator/core.py`, seed 14, exit 0, last line `CORE PASS level 4  task33`. 13,085 fitments, 8,427 jobs fitted, 56,775 fitment rows. Lines at 11 and 32. Call = the band of A, B, C, D (0 standard met, 1 improvement plan, 2 step-in).

| Route | opN | opM | opS | A | B | C | D | clmA | clmB | clmC | clmD | call |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| truth | 14.0 | 11.0 | 4.0 | 21.6 | 23.1 | 2.6 | 22.3 | 67.3 | 213.2 | 112.9 | 58.0 | (1, 1, 0, 1) |
| golden | 13.8 | 8.3 | 5.4 | 24.8 | 20.1 | 1.3 | 22.5 | 85 | 237 | 132 | 66 | (1, 1, 0, 1) |
| S1 lost | 6.3 | 3.1 | 0.3 | 24.6 | 34.1 | 22.4 | 58.3 | 84 | 136 | 22 | 0 | (1, 2, 1, 2) |
| S2 lost | 9.8 | 6.9 | 4.8 | 55.7 | 35.9 | 8.5 | 23.3 | 0 | 46 | 106 | 66 | (2, 2, 0, 1) |
| both lost (reflex, hedge) | 0 | 0 | 0 | 58.8 | 50.3 | 34.0 | 59.3 | 0 | 0 | 0 | 0 | (2, 2, 2, 2) |
| direct (booked) | 0 | 0 | 0 | 62.9 | 56.1 | 40.1 | 63.8 | 0 | 0 | 0 | 0 | (2, 2, 2, 2) |
| rigorous (shared frailties) | 0 | 1 | 1 | 56.7 | 48.7 | 31.4 | 57.2 | 2 | 6 | 3 | 1 | (2, 2, 1, 2) |
| generous | 354 | 349 | 329 | 0.0 | 2.2 | 1.4 | 4.2 | 128 | 378 | 139 | 93 | (0, 0, 0, 0) |
| cut-off, 2,000 hours net | 306 | 319 | 232 | 0.0 | 4.7 | 3.2 | 8.7 | 128 | 355 | 132 | 82 | (0, 0, 0, 0) |
| one-fact shortcut S1 | 33.2 | 20.1 | 1.7 | 25.9 | 24.9 | 10.6 | 37.2 | 84 | 142 | 6 | 0 | (1, 1, 0, 2) |
| one-fact shortcut S2 | 14.1 | 17.0 | 14.2 | 0.0 | 25.1 | 9.0 | 20.7 | 0 | 66 | 105 | 75 | (0, 1, 0, 1) |
| S1 over-corrected alone | 13.8 | 8.3 | 5.4 | 24.8 | 7.3 | 0.0 | 0.0 | 85 | 237 | 132 | 66 | (1, 0, 0, 0) |
| S2 over-corrected alone | 13.8 | 8.3 | 5.4 | 0.0 | 9.1 | 1.0 | 10.2 | 85 | 237 | 132 | 66 | (0, 0, 0, 0) |

Hedge settings (the plain fit central, the cut-off's correction carried at a share), every one a wrong call: 25 per cent 44.1, 39.1, 26.6, 47.0, (2, 2, 1, 2); 50 per cent 29.4, 27.8, 19.1, 34.8, (1, 1, 1, 2); 75 per cent 14.7, 16.5, 11.7, 22.5, (1, 1, 1, 1).

| Member | Line | Golden | Admitted range | Band | Family spread | Nearest to a line | Reflex | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 11 / 32 | 24.8 | 20.4 to 25.4 | 19.2 to 26.7 | 4.4 | 21 per cent | 58.8 | 62.9 | 56.7 | S2 |
| B | 11 / 32 | 20.1 | 18.6 to 21.1 | 18.0 to 21.7 | 1.4 | 34 per cent | 50.3 | 56.1 | 48.7 | forced (either stump lost alone puts it in step-in) |
| C | 11 / 32 | 1.3 | 0.5 to 2.6 | 0.0 to 3.2 | 1.3 | 76 per cent | 34.0 | 40.1 | 31.4 | forced (S1 lost alone puts it on an improvement plan) |
| D | 11 / 32 | 22.5 | 20.5 to 23.8 | 19.6 to 24.7 | 2.1 | 26 per cent | 59.3 | 63.8 | 57.2 | S1 |

| Figure | Block | Golden | Band | S1 lost | S2 lost | Reflex |
|---|---|---|---|---|---|---|
| A | component | 24.8 | 19.2 to 26.7 | - | flips | lost |
| D | component | 22.5 | 19.6 to 24.7 | flips | - | lost |
| B | ask | 20.1 | 18.0 to 21.7 | flips | flips | lost |
| C | ask | 1.3 | 0.0 to 3.2 | flips | moves | lost |
| opN | ask | 13.8 | 13.3 to 15.3 | moves | moves | lost |
| opM | ask | 8.3 | 7.1 to 9.1 | moves | - | lost |
| opS | ask | 5.4 | 4.7 to 6.6 | moves | - | lost |
| clmA | ask | 85 | 80.8 to 106.2 | - | moves | lost |
| clmB | ask | 237 | 228 to 258 | moves | moves | lost |
| clmC | ask | 132 | 129.2 to 133.8 | moves | moves | lost |
| clmD | ask | 66 | 62.5 to 77.5 | moves | - | lost |

| Route | Call | House rubric | v4 rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 25 | 29 |
| S2 lost alone | wrong | 37 | 39 |
| reflex route (every stump lost) | wrong | 9 | 7 |
| rigorous standard route | wrong | 9 | 7 |
| cut-off run route (2,000 hours net) | wrong | 27 | 22 |
| generous run route | wrong | 15 | 12 |
| hedge run route | wrong | 9 | 7 |
| halfway: S1 by a flat state, S2 won | wrong (1, 1, 1, 2) | 25 | 29 |
| halfway: S1 by an average share, S2 won | wrong (1, 1, 0, 2) | 48 | 49 |
| halfway: S2 by a flat state, S1 won | wrong (2, 2, 0, 1) | 37 | 39 |
| halfway: S2 by an average share, S1 won | wrong (2, 1, 0, 1) | 48 | 49 |

Cut-off family, every setting priced (the pit counts and claim counts of the lagged fits and of the comparison with new struts are the cut-off's at 2,000 hours):

| Setting | A | B | C | D | Call | House | v4 | Components earned | Asks earned |
|---|---|---|---|---|---|---|---|---|---|
| 500 hours | 6.3 | 12.0 | 9.6 | 20.4 | (0, 1, 0, 1) | 31 | 34 | D | clmA, clmD |
| 500 net | 5.4 | 10.4 | 7.7 | 17.8 | (0, 0, 0, 1) | 21 | 17 | none | clmA, clmD |
| 1,000 hours | 2.4 | 7.7 | 5.7 | 13.4 | (0, 0, 0, 1) | 15 | 12 | none | clmD |
| 1,000 net | 2.0 | 6.7 | 4.3 | 11.4 | (0, 0, 0, 1) | 15 | 12 | none | clmD |
| 1,500 hours | 0.8 | 6.4 | 4.8 | 11.6 | (0, 0, 0, 1) | 21 | 17 | none | clmC, clmD |
| 1,500 net | 0.7 | 5.6 | 3.6 | 9.9 | (0, 0, 0, 0) | 27 | 22 | none | C, clmC, clmD |
| 2,000 hours | 0.0 | 5.3 | 4.3 | 10.2 | (0, 0, 0, 0) | 21 | 17 | none | clmC, clmD |
| 2,000 net (the main setting) | 0.0 | 4.7 | 3.2 | 8.7 | (0, 0, 0, 0) | 27 | 22 | none | C, clmC, clmD |
| the clean-looking slice | 0.0 | 44.6 | 23.3 | 40.1 | (0, 2, 1, 2) | 21 | 17 | none | clmC, clmD |
| look-around, two early returns | -1.5 | -2.0 | -4.4 | 0.7 | (0, 0, 0, 0) | 9 | 7 | none | none |
| look-around, three early returns | 4.0 | 5.8 | -0.2 | 10.3 | (0, 0, 0, 0) | 21 | 17 | none | C, clmD |
| lagged fit, both lags at zero | 31.8 | 28.3 | 14.3 | 49.9 | (1, 1, 1, 2) | 21 | 17 | none | clmC, clmD |
| lagged fit, booked less the lag part | 32.9 | 29.5 | 15.1 | 50.0 | (2, 1, 1, 2) | 21 | 17 | none | clmC, clmD |
| against the new strut | 22.6 | 17.5 | 4.3 | 10.2 | (1, 1, 0, 0) | 37 | 39 | A | B, clmC, clmD |
| against the new strut, net | 22.6 | 17.5 | 3.2 | 8.7 | (1, 1, 0, 0) | 43 | 44 | A | B, C, clmC, clmD |

No setting earns both components. The dearest earns 43 on the house rubric and 44 on v4 (the comparison with new struts, net); the dearest of the cut settings proper and the lagged fits earns 31 and 34 (the cut at 500 hours, the one setting that lands D).

Two-sided rows (each component's own member, its class with a line on each side, the range inside which a figure is earned, and its figure on each route that has to miss):

| Component | Golden | Class | Earned range | Own stump lost alone | Own stump over-corrected alone | Generous | Cut 1,500 | Cut 1,500 net | Cut 2,000 | Cut 2,000 net | Nearest miss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D (S1) | 22.5 | improvement plan, 11 below and 32 above | 18.2 to 25.8 | 58.3, above | 0.0, below | 4.2, below | 11.6, below | 9.9, below | 10.2, below | 8.7, below | 6.6 points |
| A (S2) | 24.8 | improvement plan, 11 below and 32 above | 16.4 to 27.6 | 55.7, above | 0.0, below | 0.0, below | 0.8, below | 0.7, below | 0.0, below | 0.0, below | 15.5 points |

Unobserved part: the decision's quantity is the number of early returns each workshop's own work caused. No record holds why an unscheduled changeout happened, whether a strut's rod and barrel are scored, or whether a position's mounting is damaged: both conditions are states, they come on and are put right only at changeouts, and the record shows only the order in which struts came off.
Instruments: the tracker sees every fitment and how it ended, and is blind to the cause (read raw as the booked measure it files 62.9, 56.1, 40.1, 63.8). The job cards see the workshop and the workscope and are blind to the rod's condition. The serial's history sees the strut's state only through repeats across fitments; the position's history sees the truck side only through repeats across serials; each is contaminated by the other (S1 lost files D 58.3, S2 lost files A 55.7). The claims register sees what was lodged, which is the booked measure.
Referee: none is shipped; no slice observes either state, so the calibrated route has nothing to stand on. The call is forced by a falsification check on the members' own rows: early returns expected from the past alone on fitments that follow two early returns in a row of the same serial, the second through a reseal, and on fitments that follow two in a row at the same position. Golden: expected 1,084 and 1,720 against 1,072 and 1,736 observed, miss 28. S1 lost: 587 and 1,697, miss 524. S2 lost: 1,062 and 1,293, miss 453. Plain fit: 622 and 1,341, miss 845. Rigorous: 742 and 1,424, miss 642. The check does not observe the target (it counts returns, not their causes). It is second order because exchange units and new struts sit only on positions that have just lost a strut early, so a first-order repeat count is matched by a plain fit with a workshop term.
Strongest standard route: proportional hazards (log link, piecewise exponential) with rod bands, workshop by job band, site and year, and gamma frailties shared by a position's fitments and by a serial's (empirical Bayes). It files A 56.7, B 48.7, C 31.4, D 57.2, three in step-in and C on an improvement plan, because a frailty is one level for the whole record and multiplies the other hazards, while the defects come and go at changeouts and add their own hazard. Refuted by the repeat-return check (miss 642) and by the link test (the fit carrying both forms beats the multiplying one at a likelihood ratio of 1,242.9 on 2 fitted values).
Said out loud: S1: "A strut can carry its own standing defect from one fitment to the next: a reseal leaves it in and a full rebuild takes it out, so early returns follow the serial whichever workshop touched it last." Four steps remain: a state that changes only at changeouts, its chances by workscope, the hazard it adds, and the joint fit with the position's state. S2: "The truck side of a position can carry a standing defect that takes off whatever strut is fitted there until it is put right, and the refit rule sends exchange units to the positions that have just lost one early." Four steps remain: the state along the position, its onset by pit and by how the last fitment ended, its repair chance, and the joint fit with the serial's state.
One-fact shortcuts: each is the one-step fix once the sentence is given (drop the fitments the sentence points at and fit the rest, the other stump as the golden has it; a workshop left with under 30 jobs keeps the cut-off's figure at 2,000). S1's keeps A 2,605, B 1,253, C 301 and D 182 jobs, files (1, 1, 0, 2) and reads D at 37.2 against the earned range 18.2 to 25.8: it misses the call and its component. S2's keeps A 1, B 1,662, C 2,326 and D 777 jobs, files (0, 1, 0, 1) and reads A at 0.0 against 16.4 to 27.6: it misses the call and its component, because every one of A's jobs but one follows an early return at the position.
Worth: S1 is worth 35.7 on D, 17.3 times the family's spread of 2.07 (band 19.6 to 24.7). S2 is worth 30.9 on A, 7.1 times the family's spread of 4.37 (band 19.2 to 26.7).
Regimes: second stump. S1's correction is checked on every workshop's units (each sends units through reseals and full rebuilds somewhere in the record) and opens D; S2's is checked at the north and middle pits, where the truck side is common, and opens A, whose exchange units are over-exposed at every pit.
Sharp: S1: its wrong route passes a hold-out of the plain fit and the frailty model's own likelihood test; its right route commits to a state that a reseal keeps and a full rebuild clears (one clearing chance for both is refused at 52.6 on 2 fitted values); the evidence sits in the job cards' workscope against the serial's order of fitments; the correction is 35.7 on D, 21.1 on C and 14.0 on B (reseals after breakdowns) and nothing on A (full rebuilds); its own figure is D's rate. S2: its wrong route passes a site effect and a by-site average share (which files A at 44.4, in step-in); its right route commits to a state on the position with onset by pit and exposure set by the refit rule; the evidence sits in the tracker's position sequences against the maintenance standard; the correction is 30.9 on A, 15.8 on B, 7.2 on C and under 1 on D; its own figure is A's rate.
Two-sided: both components now sit in the middle band with a line each side, and a route can miss either way. D is over-read at 58.3 with its stump lost and under-read at 0.0 to 11.6 by the over-correction, the generous route and every cut at 1,500 and 2,000 hours; the nearest miss to its earned range is 6.6 points (the cut at 1,500 hours gross, 11.6 against 18.2). A is over-read at 55.7 with its stump lost and under-read at 0.0 to 0.8 by the over-correction, the generous route and every cut; the nearest miss is 15.5 points. The cut at 500 hours gross reads D at 20.4, inside its range, and A at 6.3; no setting lands both.
Lagged fits: the logistic regression of an early return on the job the fitment follows (none, a new strut, A, B, C, D), site, rod band at fitting and two lagged outcomes (the serial's last fitment an early return; the position's last fitment one) runs on 11,869 fitments and gives the lags coefficients of 0.44 and 0.48 on the log odds (average marginal effects 9.5 and 10.3 points). Read with both lags at zero it files 31.8, 28.3, 14.3, 49.9, (1, 1, 1, 2); read as the booked rate less the part the lags explain it files 32.9, 29.5, 15.1, 50.0, (2, 1, 1, 2). Each earns 21 on the house rubric and 17 on v4 and neither component: a lag is one step of memory, and both states outlast it.
Against the new strut: a workshop's early-return rate on the fitments that follow an early return at the position, less the new strut's on such fitments at the same pit (1,957 new-strut fitments follow an early return and 13 follow anything else, so the comparison has no other side). It reads A's 2,604 jobs and 1,007 of B's and none of C's or D's, which keep the cut-off's figure at 2,000 hours, gross or net. It files (1, 1, 0, 0) both ways, reads A at 22.6, inside A's earned range, and D at 10.2 or 8.7, and earns 37 and 39 gross, 43 and 44 net. It is the one-step comparison a run can make for S2 once it sees where exchange units go; it lands A's component on this seed and leaves S1 untouched.
Earns: a run that loses S1 alone earns 25 (v4 29), S2 alone 37 (39); the reflex route 9 (7), with no figure landed; the rigorous standard route 9 (7); S1 fixed alone 37 and S2 fixed alone 25. The four run routes earn 27 (cut-off at 2,000 net), 15 (generous) and 9 (hedge); no file supports a calibrated one. Over every setting the dearest is 43 and 44. The halfway routes (one stump won in full, the other halfway) earn 25 to 48 on the house rubric and 29 to 49 on v4: the dearest is one stump as a chance with no memory, which loses the stump's own component, the call and four ask figures (48 on the house rubric and 49 on v4, against the target of 50).

Battery: 41 rebuilds beside the golden, 36 admitted, 5 refused. Admission is one of two verdicts by a printed test at 5 per cent: a rebuild that gives up terms is refused when the likelihood ratio of the golden over it is past the 5 per cent point (dispersion 0.92, so no deflation); the swapped link is refused when the fit carrying both forms beats it; the partial pooling by the Pearson chi-square of its own fit; rebuilds that add terms, move a grid or fit half the record are admitted, with the added terms' support printed. Refused: no overload term (79.3 on 1), one workmanship profile for every workshop (293.7 on 12; it would file 16.1, 16.1, 10.8, 18.2), one truck-side onset chance for the three pits (313.2 on 6; it would file A at 31.6), one strut clearing chance for a reseal and a full rebuild (52.6 on 2), a defect that multiplies the other hazards (1,242.9 on 2; it would file A at 46.8). Admitted: six grids (rod bands, job bands, job bands to 2,500 hours, exposure in calendar weeks at 120 hours), twelve freer terms one at a time, the twelfth carrying both links (none has support at 5 per cent; the nearest is rod wear free by site at p 0.08), the partial pooling (Pearson 12.6 on 20, p 0.89), one profile over the job bands with a level per workshop (9.0 on 12, p 0.71), one base rate (0.5 on 2, p 0.79), each half of the record (2024 to 2026: 23.7, 20.6, 1.8, 22.7; 2021 to 2023: 25.4, 18.6, 0.7, 22.2), and thirteen crosses (the freest, every freer hazard term at once, every freer chain term at once, the freest on each of the six grids, the supported freer terms together, forward selection, every admitted pooling at once, the freest on the later half, which files 20.4, 20.7, 0.9, 22.6). Admitted ranges: A 20.4 to 25.4, B 18.6 to 21.1, C 0.5 to 2.6, D 20.5 to 23.8. No admitted rebuild leaves the call; the nearest approach of any member to a line is 21 per cent (A at 25.4 under the earlier half, against the line of 32).

Seed sweep: `core.py --sweep` runs the whole core, corelib included, on seeds 11 to 18. The golden files the truth's call on 8 of 8, and the battery row (no admitted rebuild off the call, nearest approach 8 per cent or more) holds on 8 of 8. Every corelib row passes on 5 of 8 (11, 12, 14, 16, 17), one short of the six asked for. Seeds 13 and 15 fail one row: the comparison with new struts with the cut-off's gross figure files the golden's call, because the cut at 2,000 hours reads D at 11.2 and 11.6, over the line of 11 (it earns 45 and 39 on the house rubric and no component). Seed 18 fails two: S1 fixed alone earns 43, and 4 of the 9 ask figures move under both stumps. The printed flags beyond corelib's rows: D's two-sided row holds on 6 of 8 (nearest miss 1.3, 7.2, 6.6, 2.5, 1.3 and 6.3 points) and fails on 12 and 17, where D's band is wide and a cut at 1,500 or 2,000 hours sits inside its range; A's holds on 8 of 8 (11.5 to 18.9 points); the gross comparison with new struts lands both components on seed 12 (47 on the house rubric, 56 on v4); the dearest halfway route earns 49, 60, 38, 49, 60, 39, 54 and 60 (over the target of 50 on 12, 15, 17 and 18); S1's one-fact shortcut reads D at 31.0 on seed 17, under the line of 32, so it files the golden's call there while missing its component (it reads 33.2 to 39.8 on the other seven, 37.2 on seed 14). The golden runs about 2 points under the truth on A, B and D across the seeds (seed 14 is the exception on A and D).

## Stump factorial

Reflex route: every file cleaned, every filed rule applied, the field's competing-hazards fit on fitment rows with site base rate, rod wear by hours since full rebuild, workmanship by workshop and hours since the job and the overload term, held out and bootstrapped. It files 58.8, 50.3, 34.0 and 59.3, all four in step-in, which misses the call. This route is the careful but hurried pass.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 the strut's own defect is a state on the serial that a reseal keeps and a full rebuild clears | stump | a frailty per serial, a lagged outcome, a cut at the window, or nothing | L57, L58, L64 | (1, 2, 1, 2): D 58.3, B 34.1, C 22.4 | (2, 2, 0, 1): A still 55.7; rescues R2 only | no: four steps, and the coded shortcut files (1, 1, 0, 2) with D at 37.2 |
| S2 the truck side is a state on the position, met unevenly because of the refit rule | stump | a site effect, a by-site share, a lagged outcome, a comparison with new struts, or nothing | L57, L08, L26, L63 | (2, 2, 0, 1): A 55.7, B 35.9 | (1, 2, 1, 2): D still 58.3; rescues R3 and part of R5 | no: four steps, and the coded shortcut files (0, 1, 0, 1) with A at 0.0 |
| J3 rod wear runs on hours since full rebuild | reflex | - | the job cards' workscope column; every route carries it | same call | - | - |
| J4 overload adds a hazard | reflex | - | the weekly hours file; refused when dropped (79.3 on 1) | same call | - | - |
| J5 jobs fitted, not jobs done or fitments | reflex | - | the agreement's definition | same call | - | - |
| J6 duplicates, serial formats, meter resets | reflex | - | the hygiene battery | same call | - | - |

Level: 4. Two necessary stumps, neither sufficient, on three distinct wrong calls.

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| A, the exchange centre | 13.8 over the line of 11 and 7.2 under the line of 32 | 4.4 | 58.8, step-in: wrong | 62.9, step-in: wrong | S2 |
| B, Redbank | 9.1 over 11 and 11.9 under 32 | 1.4 | 50.3, step-in: wrong | 56.1, step-in: wrong | S1 and S2: either lost alone leaves it in step-in (34.1 or 35.9), so corelib counts it as opened by neither alone |
| C, the site workshop | 9.7 under the line of 11 | 1.3 | 34.0, step-in: wrong | 40.1, step-in: wrong | S1 lost alone puts it on an improvement plan at 22.4; S2 lost alone leaves it under the line at 8.5; corelib counts D as S1's member and C as forced |
| D, Kestrel | 11.5 over 11 and 9.5 under 32 | 2.1 | 59.3, step-in: wrong | 63.8, step-in: wrong | S1 |

Direct route: the pack's most direct evidence is the claims register and the tracker read as the agreement books them: every changeout inside 2,000 fitted hours of a job is the workshop's. `core.py`'s `direct` runs it and files 62.9, 56.1, 40.1 and 63.8. It lands wrong because most early returns at every workshop are the base rate, the two standing defects and wear.

## Data provenance

Source: generated by the generator from a simulated process (`generator/core.py`'s `simulate`, which the build's generator imports and never re-types).
Behaves like the real thing: a three-pit haul fleet of 600 trucks with two front struts each, weekly operating hours, struts as rotables moving between positions, stores and four workshops with turnaround times, a planned rebuild interval that the operator lengthened in 2024, reseals after breakdowns, an exchange programme with the maker against cores, and a contract change in mid-2024. Early-life failures after repair, wear-out by hours since overhaul, and repeat offenders on serials and on machines are the published behaviour of rotable fleets.
Genuine patterns: (1) wear-out: the hazard rises steeply past 6,000 hours since full rebuild; (2) early-life returns that decay over the first 1,500 hours after a job, at a different level for each workshop; (3) overloaded trucks lose struts sooner; (4) pits differ in base rate and in road condition; (5) the 2024 lengthening of the rebuild interval moves the mix of jobs from full rebuilds to reseals; (6) repeats along serials and along positions.
Problems by process: duplicate work orders (a changeout booked by the pit and by the workshop); serials keyed with and without the maker's prefix (two systems); hour meters replaced (cumulative hours step down); job cards with no workscope code (paper cards keyed later); late-booked changeouts (keyed after the week closes). None is planted and none decides a result.
Breadth: 600 trucks, 1,200 positions, 3,254 serials, 13,085 fitments, about 187,000 truck-weeks. Deciding which histories to follow is the work.

## Template check

Chain signature: assembly-reconciliation, modeling, causal-reasoning, modeling, decomposition-attribution, uncertainty, validation, synthesis
Question form: what (what standing does each workshop have), then how many twice
Nearest build: by `skeleton.py check`, a live build with `per_unit_diagnosis` that shares `rival_process_by_state_dependence` and the moves `em_latent_fit` and `compute_on_joint_path`, at severity none; and task31 (the same decision form, none of the lessons). What differs: two states on two crossed keys, an assignment rule that ties them, a banded call for the service providers and not a diagnosis per unit. `precut.py` warns that task15 and task18 share the answer shape and the weight (ranked causes, attribution); neither carries a banded standing for service providers or two states on crossed keys, and `skeleton.py check` returns no severity against either.

## Frontier check

Precedents: R2: L57 (a threshold cut where a fitted model was needed), L58 (two tangled effects read one at a time), L64 (no per-unit history rebuilt across two systems). R3: L57, L08 (an attribute set by another unit), L26 (a plausible shallower story that passes its own segment checks), L63 (one decisive step fitted, the other left at today's level). R4: L63, L58. R5: L57. R6: L62 (the right figure computed and kept as a sensitivity), L57. R7: L28 (the estimator certified with checks that cannot see the problem). R8: L63.
Shallow path checks: the plain fit passes a hold-out by truck, a bootstrap and a year-by-year refit; the frailty model passes its own likelihood-ratio test against no frailty; the lagged-outcome regression returns two significant lags; the cut-off reproduces the claims register's count exactly before it nets. The check of another kind is the repeat-return check from the past alone on two early returns in a row (R7), which needs the job cards' workscope against the tracker's serial order, and the tracker's position order: the plain fit misses by 845 and the frailty model by 642 against the golden's 28.
Assumption made false: "a strut back from a workshop is as good as that workshop's work, wherever it is fitted". The world makes it false twice: a reseal leaves a scored rod in (the job cards and the serial's history test it), and the refit rule sends exchange units to the positions that have just lost a strut early (the maintenance standard states the rule; the tracker's position sequences test it).
Forcing: lines at 11 and 32. The admitted family: A 20.4 to 25.4, B 18.6 to 21.1, C 0.5 to 2.6, D 20.5 to 23.8, all on the golden's side, nearest approach 21 per cent (A at 25.4 against 32). The shortcuts across the upper line: S1 lost D 58.3, S2 lost A 55.7, reflex 34.0 to 59.3, the lagged fits D 49.9 and 50.0. The shortcuts across the lower line: generous 0.0 to 4.2, every cut at 1,000 hours or more A 0.0 to 2.4 and B 4.7 to 7.7, the over-corrections 0.0. Fitted inputs moved by their spread: each half of the record alone, every freer term, the freest on every grid: the call holds under all 36.
Noun swap: the nearest task is the live `per_unit_diagnosis` build above; with its nouns swapped in, one lesson and two moves carry across; the decision form, the second lesson, the detection, the mechanisms and the answer pattern do not. Severity none. Against the client's library and the three approved sheets `skeleton.py check` returns no severity.
Closed strategies: the call turns on `inherited_attribute_from_other_unit` and `rival_process_by_state_dependence`; neither is closed or next to a closed card. Nearest cards: "assignment odds" (fix already used: weight or stratify by the odds of assignment) and "survivorship or selection" for S2; "competing risks" (fix: cause-specific hazards) and "repeated exposure" for S1. Beyond those fixes: S2 estimates an unrecorded state of the position, with onset by pit and by how the last fitment ended and a repair chance, because the exposure the rule creates depends on that state and not on any recorded covariate to weight by (the stratified comparison a run can make, against new struts fitted after an early return, files a wrong call); S1 estimates an unrecorded state of the serial with clearing chances by workscope, where cause-specific hazards need the cause recorded and it is not. Closed lessons kept as supporting steps: competing risks (every route including the reflex route fits cause-specific hazards and files (2, 2, 2, 2)); the clock card (rod wear on hours since full rebuild, in every route). Neither alone moves the call.
Decisive steps: S1: the answer it owns is D's workmanship returns per 100 jobs fitted, 22.5 (band 19.6 to 24.7); the prompt asks "the workmanship return rates per 100 jobs fitted" for "each of our strut workshops", and it sits in the workbook's rate table; its evidence is in the job cards (`workscope`) against the tracker's serial sequences; once named, four steps remain. S2: the answer it owns is A's rate, 24.8 (band 19.2 to 26.7), asked by the same words and sitting in the same table; its evidence is in the tracker's position sequences against the maintenance standard's refit rule; once named, four steps remain. Independence: with S1 left out alone, D is 58.3 and the call (1, 2, 1, 2), A still 24.6; with S2 left out alone, A is 55.7 and the call (2, 2, 0, 1), D still 23.3; with both left out, A 58.8, D 59.3 and the call (2, 2, 2, 2).
Run routes: generous (every changeout inside the window on a serial or position that ever had another one inside the window is the defect's, net of the base rate): (0, 0, 0, 0), A, B and D wrong and under the lower line, earns 15. Calibrated: none, because no shipped slice observes either state or the cause of any return, so there is nothing to calibrate on end to end. Hedge (the plain fit central, the correction carried as a sensitivity at 25, 50 and 75 per cent): (2, 2, 2, 2), every member wrong and over the upper line, earns 9; its three shares file (2, 2, 1, 2), (1, 1, 1, 2) and (1, 1, 1, 1). Cut-off (a fitment is the truck's when the fitment before at its position came off inside 2,000 hours, else the strut's when the serial's own last fitment did, net of the base rate): (0, 0, 0, 0), A, B and D wrong and under the lower line, earns 27; its fourteen other settings (the cuts at 500 to 2,000 hours gross and net, the clean-looking slice, the look-around rule, the two lagged fits, the comparison with new struts gross and net) file seven different wrong calls and earn 43 at most. The misses fall on both sides of both lines.
Validation handles: files against the two stumps' parameters (the strut's state and its chances; the position's state and its chances). Tracker: no and no (it holds the order of returns, which both states and workmanship produce). Job cards: no and no (workshop, workscope and dates; no finding on the rod). Weekly hours: no, no. Truck register: no, no. Major service log: no, no (dates only; no mounting work is itemised). Stores movements: no, no (issues, receipts and cores by serial; no condition). Claims register: no, no (the booked measure). Agreement, maintenance standard, planning standard: no, no (categories and rules, no rates). Price list, road and tyre logs: no, no. No pair of files gives a tally beside a total for either state. No referee is shipped.
Forward window: the stock at 31 December 2026 is not the record's mean restated. The record's own mean chance carried to the 1,166 fitted positions gives 338.3; the golden's year-end stock is 27.5 (13.8, 8.3 and 5.4 by pit), of which the struts' own chances sum to 19.3 and the truck side's to 9.6. It differs because each state is where its last changeouts left it, and a defect of either kind takes a strut off within a few hundred hours, so few are still standing at any one date.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | workmanship return | (a) a return caused by the workshop's own work; (b) every changeout inside the window, as booked: 62.9, 56.1, 40.1, 63.8, call (2, 2, 2, 2) | (a) | the agreement's definition: "a workmanship return is an unscheduled changeout caused by the workshop's own work on the job"; the prompt's word "workmanship" |
| SF2 | the exclusions | (a) a condition of the strut that the ordered workscope did not cover, and a condition of the truck at the position, each present when the strut was fitted; (b) wear and overload as well | (a) | the agreement's exclusions clause lists the two; wear, overload and the base rate are "causes arising in service" in a separate clause and are never a workshop's; same call either way for the rates |
| SF3 | per 100 jobs fitted | (a) the first fitment after a job, 8,427; (b) every job returned to stores; (c) every fitment | (a) | the agreement: "a job is fitted when the strut is next installed on a truck; a strut refitted with no job between is not a job fitted" |
| SF4 | the term | (a) jobs fitted from 1 January 2021 to 31 December 2026; (b) 2026 alone | (a) | the agreement: "assessed over the term to date"; the prompt: "its 2021 to 2026 work"; each half of the record files the same call (23.7, 20.6, 1.8, 22.7 and 25.4, 18.6, 0.7, 22.2) |
| SF5 | fitted hours | (a) the truck's operating hours while the strut was fitted; (b) calendar time at 120 hours a week: 24.6, 20.2, 1.4, 22.7 | (a) | the agreement: "fitted hours are the machine's operating hours"; same call |
| SF6 | the warranty window | 2,000 fitted hours from fitting | as filed | the agreement's clause; it bounds the claims (Ask 2), never the rate |
| SF7 | a claim falls under the exclusions | (a) more likely than not that an excluded cause produced the return; (b) the expected number (the chances summed) | (a) | the agreement: "a claim is withdrawn where it is more likely than not that the return arose from an excluded cause" |
| SF8 | positions we should expect to be carrying an excluded condition | (a) each fitted position counted at its chance of carrying either condition; (b) the positions over one half | (a) | the planning standard: "the provision is the expected number of fitted positions, each counted at its chance"; the prompt's "should expect" |
| SF9 | a full rebuild and a reseal | as coded on the job card | as filed | the maintenance standard's workscope definitions; cards with no code take the workscope the standard gives that workshop and removal type |
| SF10 | a breakdown and a planned changeout | the tracker's removal type | as filed | the tracker's column and the standard |
| SF11 | how a defect acts | (a) it adds its own hazard; (b) it multiplies the others: A 46.8 | (a) | named data: the fit carrying both forms beats (b) at 1,242.9 on 2 fitted values and adds nothing to (a) (2.6 on 2, p 0.27) |
| SF12 | pooling the workshops' profiles | (a) a profile per workshop; (b) one profile for all: 16.1, 16.1, 10.8, 18.2 | (a) | named data: refused at 293.7 on 12 fitted values |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| The bands | 11 and 32 workmanship returns per 100 jobs fitted | `strut_repair_services_agreement.pdf`, the performance schedule |
| The warranty window | 2,000 fitted hours | `strut_repair_services_agreement.pdf`, the warranty clause |
| The more-likely-than-not standard | one half | `strut_repair_services_agreement.pdf`, the withdrawal clause |
| The year-end date | 31 December 2026 | the prompt and `shutdown_planning_standard.pdf` |
| Rod band cuts | 6,000, 8,000, 10,000 and 12,000 hours since full rebuild | estimator family: two other grids in the battery, measured spread 0.1 at most on any member |
| Job band cuts | 150, 400, 800 and 1,500 hours since the job | estimator family: three other grids, measured spread 1.4 at most on any member |
| Hours a week (the calendar reading of exposure, one battery rebuild only) | 120 | the build measures the mean from `truck_hours_weekly.csv` and returns to the architect if it is not 120 |
| The EM stopping rule | log-likelihood moving under 0.001 for three passes | stated in the Step-by-Step; its spread is not measured at design, and the build measures the figures at 0.01 and at 0.0001 and returns to the architect if any member moves by 0.1 |
| Every hazard, chance and clearing rate | fitted | fitted from `strut_fitment_history.csv`, `strut_job_cards.csv` and `truck_hours_weekly.csv`; no dial of `PAR` is used by the golden, and the battery's measured spread sets each band |

Variant battery: 41 variants of the golden's conventions were run (six grids and exposure readings, twelve freer terms, the partial pooling, six poolings, the swapped link, each half of the record, thirteen crosses); the 36 admitted by a printed test file one call, (1, 1, 0, 1); the 5 others are refused by a printed likelihood ratio.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: the four workshops; jobs fitted from 1 January 2021 to 31 December 2026 (SF3, SF4) |
| 2 | Members not yet observed: struts still fitted at the year end count with the hours they have run |
| 3 | Outcome: a workmanship return as the agreement defines it (SF1) |
| 4 | Exclusions: the two listed conditions; causes arising in service are separate (SF2) |
| 5 | Window: the term to date for the rate; calendar 2026 and 2,000 fitted hours for the claims (SF6) |
| 6 | Unit: returns per 100 jobs fitted; counts of claims; expected positions |
| 7 | Comparison: the agreement's bands at 11 and 32; under 11, 11 to under 32, 32 and over |
| 8 | Tie rule: a figure on a line takes the higher band (the agreement's "from 11" and "from 32"); no member is within 21 per cent |
| 9 | Clock: fitted hours are the truck's operating hours (SF5) |
| 10 | Wear clock: hours since the last full rebuild, from the job cards |
| 11 | Workscope: as coded; uncoded cards by the standard's rule (SF9) |
| 12 | Removal type: the tracker's column (SF10) |
| 13 | Duplicates: one changeout per position and date; the later-keyed copy dropped |
| 14 | Serial identity: the maker's prefix stripped; the serial register is the key |
| 15 | Meter resets: cumulative hours rebuilt from the weekly file |
| 16 | The claim test: more likely than not (SF7) |
| 17 | The provision: the expected number, each position at its chance (SF8) |
| 18 | The link: additive, forced by named data (SF11) |
| 19 | Pooling: a profile per workshop, forced by named data (SF12); onset by pit and clearing by workscope forced the same way |
| 20 | Estimator family: 36 admitted rebuilds file one call; the bands are their range with a quarter of the width each side |
| 21 | Deliverable schemas: the planning standard's shutdown list columns for the CSV; the workbook and slides are free in layout |
| 22 | Precision: stated in the answer blocks with each band; never in the prompt |

## Literal reader

"Workmanship return rates per 100 jobs fitted" with the agreement's definition gives, for each workshop, the returns its own work caused over its jobs fitted since 2021: 24.8, 20.1, 1.3, 22.5. "Standard met, improvement plan or step-in" with the schedule's bands gives (1, 1, 0, 1). "How many of its 2026 warranty claims fall under the agreement's exclusions" with the withdrawal clause gives the claims whose chance of an excluded cause is over one half: 85, 237, 132, 66. "For each pit how many fitted positions we should expect to be carrying an excluded condition at 31 December 2026" with the planning standard gives 13.8, 8.3, 5.4. "The chance each is carrying one" is the CSV's column. No sentence read literally gives another figure.

## Prompt contract

A rewrite may not drop or change: "each of our strut workshops"; "2021 to 2026 work"; the three bands by name; "workmanship return rates per 100 jobs fitted"; "have to be estimated"; "2026 warranty claims"; "the agreement's exclusions"; "for each pit"; "fitted positions"; "should expect"; "31 December 2026"; the three deliverables by type and what each holds. It must never add: the number of workshops or pits; the words strut defect, truck side, mounting, rod, position history, serial history, repeat, rogue; any method; any file name; who is asking; a rounding.

## Build brief

World: Tarnup Ridge Iron, an iron ore operator in the Pilbara with three pits (Brolga north, Corella middle, Jabiru south), 200 haul trucks a pit, two front suspension struts a truck, 28 spare struts a pit at the start. Six recorded years, 2021 to 2026, in weeks. Systems: the CMMS (work orders, the component tracker), the workshops' job cards, the fleet management system (weekly operating hours and payload), stores (issues, receipts, cores), the contracts office (the agreement, the claims register), planning (the shutdown standard). Workshops: A, the Voss-Hadley exchange centre (full rebuilds); B, Redbank Cylinder Works (reseals for Corella throughout; full rebuilds for Corella and Jabiru from week 182); C, the Brolga site workshop (reseals); D, Kestrel Field Hydraulics (Jabiru's reseals). The process is `simulate` in `generator/core.py`: the build's generator imports it with seed 14 and writes every file from its arrays; no dial is typed again. The rules the organisation works by are stated plainly in its documents: the planned rebuild interval (8,000 hours since full rebuild until the end of 2023, 9,000 from 2024); a strut taken off by plan more than 1,500 hours short of the interval is checked, re-gassed and returned to the stores with no job; a reseal only ever follows a breakdown, and only on a strut under the rebuild interval; the refit rule (after a strut comes off inside the 2,000-hour window the position is refitted from exchange stock, a unit fresh from a full rebuild or else a new one from the maker, never a resealed or used unit; every other changeout draws resealed and used serviceable units first, then whatever the stores hold); the exchange arrangement (a new strut from the maker comes against a core: the longest-held resealed or used strut in the stores goes back and leaves the fleet). On seed 14 the maker supplies 1,970 new struts over the six years, 280 to 440 a year, and 2,245 cores go back; all but 13 of the new struts' first fitments follow an early return at the position. The agreement states both exclusions (a condition of the strut the ordered workscope did not cover; a condition of the truck at the position) and says nothing on how either is told from a workshop's own work.
Frozen: `SEED = 14`; every entry of `PAR`; `LINES = [11.0, 32.0]`; `KPI_H = 2000`; the fleet sizes; the golden estimator (`fit` with its defaults), the figure definitions in `figures`, the battery and its admission tests, the routes with every setting of the cut-off family, the two lagged fits and the comparison with new struts (`MIN_KEPT = 30`, `ROD_AT_FIT`), the second-order repeat check, the bands (`band_of`), `ASKS` and `COMPONENT`. The golden figures and bands are the tables in `## Stump core`. A gate that cannot pass inside these goes back to the architect.
Files: (1) the component tracker, `strut_fitment_history.csv`, one row per fitment (serial, truck, position, fitted and removed dates, removal type planned or breakdown, cumulative truck hours at each), about 13,100 rows with duplicates and late bookings; it must not carry a cause, a finding or a repeat flag. (2) the job cards, `strut_job_cards.csv`, one row per job (serial, workshop, workscope code, received and returned dates), about 12,100 rows (`simulate`'s `jobs`; 8,427 of them are fitted in the record), some with no workscope code; no finding on the rod or barrel and no condition grade. (3) weekly truck hours and payload, `truck_hours_weekly.csv`, about 187,000 rows (the 20,000-row file), with meter resets. (4) the truck register and (5) the serial register, with the two serial formats. (6) the major service log, dates and service type only; no itemised mounting or frame work. (7) stores movements: issues, receipts of new struts and cores returned, by serial and date; no condition. (8) the 2026 warranty claims register: one row per claim lodged (every changeout inside 2,000 fitted hours of a job, booked to the workshop), with no outcome. (9) the service agreement, `strut_repair_services_agreement.pdf` (exported by a word processor): the definition of a workmanship return, the exclusions clause with both exclusions, jobs fitted, the term, the bands (standard met under 11, improvement plan from 11, step-in from 32), the window, the withdrawal clause at more likely than not, the mid-2024 schedule change. (10) the site maintenance standard, `site_maintenance_standard_struts.pdf`: the workscopes, the rebuild interval and its 2024 change, the re-gas rule, the refit rule, the exchange arrangement, the rule for uncoded cards. (11) the planning standard for the January shutdown, `shutdown_planning_standard.pdf`: the provision as the expected number, and the shutdown list's columns. (12) a CMMS extract as a SQLite database (work orders by truck), for the second file category. (13) and (14) two files that look relevant and are unused, unlabelled: the haul road condition and tyre log by pit and month, and the strut job price list by workshop and workscope. The two large CSVs are (3) and (1) or (2). Every pin's home is a column, a lookup table or one of the three governing documents; no data dictionary, field notes, readme or manifest.
Never filed: any column or note that says why a strut came off beyond planned or breakdown; any rod, barrel or mounting finding, measurement or repair (`fixrec` and the two state arrays never ship); the words rogue, repeat offender, bad actor, chronic, follows the truck, follows the strut; a rate, share or count of excluded returns; a ranking or a rate per workshop in any document or sheet; the refit rule described as a cause of anything; a sentence that says how to tell the causes apart, how far back to look, or what to compare a workshop's units with; any file whose name states its role.
Goldens: the workbook (first sheet the call and the rate table for the four workshops with bands and a chart of the rates against the lines; a claims sheet by workshop; a pit sheet; a rebuilds sheet carrying the battery table, so `submission.md` does not); a few slides (the first states the call and what it rejects: the booked measure's four step-ins and the cut at the window's four clean sheets); the CSV of the fitted positions at 31 December 2026 in the planning standard's columns with each position's chance. `submission.md` at about 25 kB or under: the Step-by-Step states the admitted rebuilds by count and range and the refused ones family by family with the refusing figure, and points to the workbook sheet for the table. No in-house process word (stump, reflex, lattice, battery as our term, route) and no scientific notation in anything that ships. The Critical Components are two lines: D's rate 22.5 (band 19.6 to 24.7) and A's rate 24.8 (band 19.2 to 26.7), no method clause. The Supplementary Questions are three entries: B's and C's rates (20.1, band 18.0 to 21.7; 1.3, band 0.0 to 3.2); the four claim counts (85, 237, 132, 66); the three pit counts (13.8, 8.3, 5.4).
Free: every noun beyond the people and the names above, the Layer 1 texture within the kinds listed, the two unused files' content, the documents' layout and genre, sheet and slide design, turnaround details the tracker implies, and the CSV's column names inside the planning standard.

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
