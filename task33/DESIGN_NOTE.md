# task33: where each strut workshop stands under the repair agreement, on workmanship returns the records never label

Status, 2026-12-07: DESIGN. The core is proved in `generator/core.py` (seed 14, `CORE PASS level 4  task33`, 65 seconds). Nothing is built. Every figure below was printed by that run.

## Draw

Subdomain: Reliability & life data analysis (Physical & Environmental Sciences)
Analysis type: Root-Cause Analysis
Answer shape: ranked causes with their contributions (each workshop's early returns split between its own work and two standing causes it does not own, with the band of the agreement on top)
Weight: attribution. The last three builds on the board put their weight on modeling a forecast (task30), allocation (task3) and measurement (task31); here the work is giving each early return to the cause that produced it when no record names the cause.
Data-native sentence: a strut is a rotable, so every early return sits on two histories at once, the serial's (which workshop touched it, which fitments came before) and the truck position's (what came off there before), and the refit rule ties the two together, so neither history can be read on its own.
Decision: Tarnup Ridge Iron reviews its strut repair agreement after the 2026 close. Each of four workshops is placed in one of the agreement's three bands on its workmanship returns per 100 jobs fitted since 1 January 2021: standard met (under 7), improvement plan (7 to under 16), step-in (16 and over). The same estimates say which 2026 warranty claims are withdrawn and how many positions each pit carries into the January 2027 shutdown with an excluded condition.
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
| The strut's own standing defect (a scored rod and barrel) arises at about one collapse in ten, stays on the serial through every reseal and goes at a full rebuild | a strut back from a workshop is as good as that workshop's work (L57, L58, L64) | the serial's own fitment history across workshops and workscopes, against the job cards | none | kept, S1, opens D |
| The truck side of a position (the mounting) is damaged at some changeouts and takes off whatever strut is fitted until it is put right; exchange units are the only units fitted after an early return | an early return belongs to the strut and its last workshop (L57, L08, L26, L63) | the position's history across serials, against the maintenance standard's refit rule | none | kept, S2, opens A |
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
Layer 1: duplicate and late-booked work orders (the CMMS allows a changeout to be booked from the workshop and from the pit); serial numbers keyed with and without the maker's prefix (two systems); hour meters replaced and reset (a truck's cumulative hours step down); job cards missing a workscope code (old paper cards); weeks without hours for parked trucks. None decides a result: every route cleans them the same way and the counts land on 12,091 fitments and 7,042 jobs fitted.
Not one thing: the strongest single piece is the truck-side defect with the refit rule. A run that nails it and nothing else files (0, 2, 1, 2): D in step-in at 33.9 and C on an improvement plan at 11.4, and still has D's rate, B's and C's rates, two claim counts and three pit counts to earn.
One-fact test: the most useful sentence is "a strut's early return can be the fault of the truck position it was fitted to, and exchange units are the only units fitted after an early return". It rescues R3 in full and part of R5, 2 of 8 results, and leaves the call wrong.
Not semantics: every field, unit and clause read correctly gives the plain competing-hazards fit, which files 28.4, 42.1, 21.2 and 35.0, all four in step-in. The agreement's exclusions are read correctly by every route; no record says which returns they cover.
Not rule application: the agreement, the maintenance standard and the planning standard define the measure, the bands, the window, the refit rule and the provision. Applying all of them leaves the split of each return between causes, which no filed procedure performs.
Estimand: filed in the service agreement (the workmanship return and its exclusions, jobs fitted, the term to date, the bands at 7 and 16, the 2,000 fitted-hour warranty window, a claim withdrawn where it is more likely than not that an excluded cause produced the return), the maintenance standard (workscopes, the refit rule, the rebuild interval, the re-gas rule) and the planning standard (the shutdown provision is the expected number of fitted positions carrying an excluded condition at the year end, each position counted at its chance). See the fork table.
No decoy: no memo, draft or report carries a wrong number. The 2026 claims register is the booked measure computed correctly (every changeout inside 2,000 fitted hours of a job is lodged against the workshop); it answers a shallower quantity and Ask 2 prices it on the golden's footing. No shipped file states a rate per workshop.
No replay: no result re-derives a published figure and no stated number is wrong.
Pinned: 41 rebuilds of the golden's conventions, 36 admitted and 5 refused by a printed test; every admitted rebuild files (0, 2, 0, 1) and no member comes within 18 per cent of a line. Every rival route is ruled out by the repeat-return check (R7).
Run forecast: R2 and R3, method shortcut (shared frailties, or a cut at the warranty window, where a state has to be followed); R4, unfinished chain (one history fitted and the other left); R5, method shortcut (a repeat rule in place of each claim's chance); R6, dismissed own evidence (the flagged units computed, then set aside as too few to matter, or a rule that flags hundreds); R7, self-confirming check (a hold-out of the same model on the same rows); R8, first story (all four over the line, so the agreement's measure "is confirmed").
Strategy label: UNTESTED: no platform round on file prices a state on the serviced item paired with a state on the place it is fitted (`references/sulfur-strategies.md` has no row for it).
Depth level: 4. Two independent judgments, each with its own fitted estimator and its own graded figure; three distinct wrong calls on the lattice ((0, 2, 1, 2), (2, 2, 1, 1), (2, 2, 2, 2)) and five more from the run routes ((0, 0, 0, 1), (0, 0, 0, 0), (0, 1, 0, 1), (1, 2, 1, 2), (0, 1, 1, 1)).
Lesson: a repaired unit's early failures have to be split between the repair, a condition the unit kept through the repair and a condition of the place it was fitted, and when the rule that picks the next unit depends on the last outcome, the split comes only from following both histories together. No accepted task teaches either lesson; our live builds that carry one of them (ag_task1, ag_task12; task13, task28, ag_task8) carry no second state on the place of fitment.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | The fitment histories on two keys: 12,091 fitments to 31 December 2026, 7,042 jobs fitted (A 2,199, B 2,060, C 1,887, D 896), each fitment with its hours and how it ended | assembly-reconciliation | the tracker, the job cards and the weekly hours | exact | narrow look: every route reaches it; nothing is lost here | - | Step-by-Step (the base, never a graded figure) |
| R2 | D's workmanship returns per 100 jobs fitted: 11.3 | modeling | the agreement's definition; the serial histories | 8.7 to 13.6 | method shortcut: a frailty per serial or a cut at the window in place of a state that a reseal keeps and a full rebuild clears; files 33.9 | R1 | Component 1 (S1's own figure) |
| R3 | A's workmanship returns per 100 jobs fitted: 2.3 | causal-reasoning | the agreement's definition; the position histories and the refit rule | 0.3 to 6.9 | first story: the exchange centre's units come back early, so its work is poor; files 27.0 | R1 | Component 2 (S2's own figure) |
| R4 | B's and C's workmanship returns per 100 jobs fitted: 24.2 and 1.7 | modeling | the same fit | 22.8 to 26.4; 0.7 to 4.5 | unfinished chain: one history fitted and the other left, 31.4 and 11.4 or 35.2 and 9.8 | R1, R2, R3 | Ask 1 |
| R5 | The 2026 warranty claims that fall under the exclusions, by workshop: A 53, B 113, C 84, D 35 | decomposition-attribution | the agreement's withdrawal clause; the claims register | 50.5 to 53.5; 81 to 129; 69.8 to 89.2; 30.2 to 40.8 | method shortcut: a repeat rule in place of each claim's chance, 53, 257, 80 and 50 | R1, R2, R3 | Ask 2 |
| R6 | Fitted positions expected to carry an excluded condition at 31 December 2026, by pit: north 36.1, middle 25.9, south 15.6 | uncertainty | the planning standard's provision | 31.8 to 38.6; 20.6 to 27.5; 13.9 to 19.5 | dismissed own evidence: the frailty flags give 0, 1 and 0 and are set aside; a repeat rule gives 216, 233 and 145 | R1, R2, R3 | Ask 3 |
| R7 | The repeat-return check: early returns expected from the past alone on fitments that follow a serial's early return through a reseal, and on fitments that follow a position's early return: 1,406 and 1,680 expected against 1,423 and 1,684 observed | validation | the rows themselves | miss 22; every rival 196 or more | self-confirming check: a hold-out of the same model, which passes | R1, R2, R3 | Step-by-Step (the closing check, why no other conclusion survives) |
| R8 | The banded call: A standard met, B step-in, C standard met, D improvement plan | synthesis | the bands at 7 and 16 | holds under 36 of 36 admitted rebuilds | first story: all four in step-in on the booked measure | R2, R3, R4 | Recommendation |

Carry-forward: S1 owns D's rate (Component 1) and S2 owns A's rate (Component 2); each falls with its own stump alone. B's rate, C's rate, C's claim count and the north and middle pit counts fall with either stump (5 of the 9 ask figures); D's claim count and the south pit count fall with S1 alone; A's and B's claim counts fall with S2 alone. No graded figure is silent on the reflex route.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| The strut's own standing defect | constructed by the simulated process | no: it arises at one unscheduled changeout in ten at every pit and follows the serial to whichever workshop and pit comes next | modelling (no column, no document entry; the agreement's exclusion names the category) | modelling: a state followed along the serial, fitted jointly | keep |
| The truck-side standing defect | constructed by the simulated process | no: every pit, at 2.3, 1.5 and 0.12 times the base chance, and every workshop's units meet it | modelling | modelling: a state followed along the position, fitted jointly with the refit rule's exposure | keep |
| The refit rule | an operating rule, stated plainly in the maintenance standard | no: every pit | reading the standard | none on its own: it is why a site average fails | keep |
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
Pair estimate: 47 (the dearest of the four run routes on the house rubric, the cut at the warranty window net of the base rate; the reflex route earns 9 and a run that loses one stump 31; the halfway average-share route earns 54, over the target and under the bar, see Earns)

## Stump core

`generator/core.py`, seed 14, exit 0, last line `CORE PASS level 4  task33`. 12,091 fitments, 7,042 jobs fitted, 57,648 fitment rows. Lines at 7 and 16. Call = the band of A, B, C, D (0 standard met, 1 improvement plan, 2 step-in).

| Route | opN | opM | opS | A | B | C | D | clmA | clmB | clmC | clmD | call |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| truth | 37.0 | 29.0 | 13.0 | 2.1 | 24.0 | 1.6 | 11.6 | 49.3 | 124.4 | 68.6 | 28.0 | (0, 2, 0, 1) |
| golden | 36.1 | 25.9 | 15.6 | 2.3 | 24.2 | 1.7 | 11.3 | 53 | 113 | 84 | 35 | (0, 2, 0, 1) |
| S1 lost | 24.9 | 15.0 | 1.3 | 1.4 | 31.4 | 11.4 | 33.9 | 53 | 66 | 28 | 0 | (0, 2, 1, 2) |
| S2 lost | 16.7 | 14.3 | 18.7 | 27.0 | 35.2 | 9.8 | 11.7 | 0 | 8 | 39 | 37 | (2, 2, 1, 1) |
| both lost (reflex, hedge) | 0 | 0 | 0 | 28.4 | 42.1 | 21.2 | 35.0 | 0 | 0 | 0 | 0 | (2, 2, 2, 2) |
| direct (booked) | 0 | 0 | 0 | 40.4 | 51.9 | 34.8 | 45.4 | 0 | 0 | 0 | 0 | (2, 2, 2, 2) |
| rigorous (shared frailties) | 0 | 1 | 0 | 25.8 | 39.7 | 18.4 | 32.2 | 1 | 2 | 0 | 0 | (2, 2, 2, 2) |
| generous | 302 | 307 | 264 | 0.1 | 2.6 | 1.3 | 3.2 | 53 | 275 | 95 | 61 | (0, 0, 0, 0) |
| cut-off, 2,000 hours net | 216 | 233 | 145 | 0.1 | 5.9 | 4.0 | 7.5 | 53 | 257 | 80 | 50 | (0, 0, 0, 1) |
| one-fact shortcut S1 | 41.7 | 23.5 | 2.0 | 2.8 | 27.1 | 8.5 | 21.4 | 53 | 73 | 5 | 0 | (0, 2, 1, 2) |
| one-fact shortcut S2 | 17.0 | 21.0 | 21.8 | 7.5 | 27.7 | 10.5 | 10.8 | 0 | 14 | 43 | 38 | (1, 2, 1, 1) |

Other settings of the run routes, every one a wrong call: hedge at 25, 50 and 75 per cent (2, 2, 2, 2), (1, 2, 1, 2), (1, 2, 1, 2); cut-off at 500 hours (2, 2, 2, 2), 500 net (1, 2, 1, 2), 1,000 (1, 2, 1, 2), 1,000 net (0, 1, 1, 1), 1,500 (0, 1, 1, 1), 1,500 net (0, 1, 0, 1), 2,000 gross (0, 1, 0, 1), the clean-looking slice (1, 2, 2, 2), the look-around rule at two and at three early returns (0, 0, 0, 0). Over-correcting either stump alone files (0, 1, 0, 0).

| Member | Line | Golden | Band | Family spread | Nearest to a line | Reflex | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|---|---|
| A | 7 / 16 | 2.3 | 0.3 to 6.9 | 3.5 | 18 per cent | 28.4 | 40.4 | 25.8 | S2 |
| B | 7 / 16 | 24.2 | 22.8 to 26.4 | 1.6 | 46 per cent | 42.1 | 51.9 | 39.7 | forced |
| C | 7 / 16 | 1.7 | 0.7 to 4.5 | 2.2 | 45 per cent | 21.2 | 34.8 | 18.4 | forced (either stump flips it) |
| D | 7 / 16 | 11.3 | 8.7 to 13.6 | 1.8 | 20 per cent | 35.0 | 45.4 | 32.2 | S1 |

| Figure | Block | Golden | Band | S1 lost | S2 lost | Reflex |
|---|---|---|---|---|---|---|
| A | component | 2.3 | 0.3 to 6.9 | - | flips | lost |
| D | component | 11.3 | 8.7 to 13.6 | flips | - | lost |
| B | ask | 24.2 | 22.8 to 26.4 | moves | moves | lost |
| C | ask | 1.7 | 0.7 to 4.5 | flips | flips | lost |
| opN | ask | 36.1 | 31.8 to 38.6 | moves | moves | lost |
| opM | ask | 25.9 | 20.6 to 27.5 | moves | moves | lost |
| opS | ask | 15.6 | 13.9 to 19.5 | moves | - | lost |
| clmA | ask | 53 | 50.5 to 53.5 | - | moves | lost |
| clmB | ask | 113 | 81 to 129 | - | moves | lost |
| clmC | ask | 84 | 69.8 to 89.2 | moves | moves | lost |
| clmD | ask | 35 | 30.2 to 40.8 | moves | - | lost |

| Route | Call | House rubric | v4 rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 31 | 34 |
| S2 lost alone | wrong | 31 | 34 |
| reflex route (every stump lost) | wrong | 9 | 7 |
| rigorous standard route | wrong | 9 | 7 |
| cut-off run route | wrong | 47 | 56 |
| generous run route | wrong | 31 | 34 |
| hedge run route | wrong | 9 | 7 |
| halfway: S1 by a flat state, S2 won | wrong (0, 2, 1, 2) | 43 | 44 |
| halfway: S1 by an average share, S2 won | wrong (0, 2, 0, 2) | 54 | 54 |
| halfway: S2 by a flat state, S1 won | wrong (2, 2, 1, 1) | 31 | 34 |
| halfway: S2 by an average share, S1 won | wrong (2, 2, 0, 1) | 54 | 54 |

Unobserved part: the decision's quantity is the number of early returns each workshop's own work caused. No record holds why an unscheduled changeout happened, whether a strut's rod and barrel are scored, or whether a position's mounting is damaged: both conditions are states, they come on and are put right only at changeouts, and the record shows only the order in which struts came off.
Instruments: the tracker sees every fitment and how it ended, and is blind to the cause (read raw as the booked measure it files 40.4, 51.9, 34.8, 45.4). The job cards see the workshop and the workscope and are blind to the rod's condition. The serial's history sees the strut's state only through repeats across fitments; the position's history sees the truck side only through repeats across serials; each is contaminated by the other (S1 lost files D 33.9, S2 lost files A 27.0). The claims register sees what was lodged, which is the booked measure.
Referee: none is shipped; no slice observes either state, so the calibrated route has nothing to stand on. The call is forced by a falsification check on the members' own rows: early returns expected from the past alone on fitments that follow a serial's early return through a reseal, and on fitments that follow a position's. Golden: expected 1,406 and 1,680 against 1,423 and 1,684 observed, miss 22. S1 lost: 1,251 and 1,708, miss 196. S2 lost: 1,509 and 1,481, miss 289. Plain fit: 1,311 and 1,506, miss 290. Rigorous: 1,395 and 1,400, miss 311. The check does not observe the target (it counts returns, not their causes).
Strongest standard route: proportional hazards (log link, piecewise exponential) with rod bands, workshop by job band, site and year, and gamma frailties shared by a position's fitments and by a serial's (empirical Bayes). It files A 25.8, B 39.7, C 18.4, D 32.2, all four in step-in, because a frailty is one level for the whole record and multiplies the other hazards, while the defects come and go at changeouts and add their own hazard. Refuted by the repeat-return check (miss 311) and by the link test (the fit carrying both forms beats the multiplying one at a likelihood ratio of 398.0 on 2 fitted values).
Said out loud: S1: "A strut can carry its own standing defect from one fitment to the next: a reseal leaves it in and a full rebuild takes it out, so early returns follow the serial whichever workshop touched it last." Four steps remain: a state that changes only at changeouts, its chances by workscope, the hazard it adds, and the joint fit with the position's state. S2: "The truck side of a position can carry a standing defect that takes off whatever strut is fitted there until it is put right, and the refit rule sends exchange units to the positions that have just lost one early." Four steps remain: the state along the position, its onset by pit and by how the last fitment ended, its repair chance, and the joint fit with the serial's state. The coded one-fact shortcut for each (drop the fitments the sentence points at and fit the rest) files (0, 2, 1, 2) and (1, 2, 1, 1).
Worth: S1 is worth 22.6 on D, 12.7 times the family's spread of 1.78 (band 8.7 to 13.6). S2 is worth 24.8 on A, 7.1 times the family's spread of 3.49 (band 0.3 to 6.9).
Regimes: second stump. S1's correction is checked on every workshop's units (each sends units through reseals and full rebuilds somewhere in the record) and opens D; S2's is checked at the north and middle pits, where the truck side is common, and opens A, whose exchange units are over-exposed at every pit.
Sharp: S1: its wrong route passes a hold-out of the plain fit and the frailty model's own likelihood test; its right route commits to a state that a reseal keeps and a full rebuild clears (one clearing chance for both is refused at 123.6 on 2 fitted values); the evidence sits in the job cards' workscope against the serial's order of fitments; the correction is large for D and B (reseals after breakdowns), near nothing for A (full rebuilds); its own figure is D's rate. S2: its wrong route passes a site effect and a by-site average share (which files A at 17.1, in step-in); its right route commits to a state on the position with onset by pit and exposure set by the refit rule; the evidence sits in the tracker's position sequences against the maintenance standard; the correction is 24.8 on A, 11 on B, 8 on C and under 1 on D; its own figure is A's rate.
Earns: a run that loses S1 alone earns 31 (v4 34), S2 alone 31 (34); the reflex route 9 (7), with no figure landed; the rigorous standard route 9 (7); each stump fixed alone 31. The cut-off route earns 47 (v4 56): it lands both components (A at 0.1, and D at 7.5, inside D's band stretched by half by 0.1), C, A's claims and C's claims, and loses the call, B, B's and D's claims and every pit count. The halfway routes are priced on final bands: the dearest earns 54 on both rubrics (one stump won in full, the other as a chance with no memory), over the target of 50 and under the bar of 60; it loses the stump's own component, the call and three ask figures (with S1 halfway: the north and middle pit counts and D's claims; with S2 halfway: B's rate and A's and B's claims). Stated plainly: A's band runs from 0.3 to 6.9, most of its class, so any route that takes A under its line earns Component 2.

Battery: 41 rebuilds beside the golden, 36 admitted, 5 refused. Admission is one of two verdicts by a printed test at 5 per cent: a rebuild that gives up terms is refused when the likelihood ratio of the golden over it is past the 5 per cent point (dispersion 0.87, so no deflation); the swapped link is refused when the fit carrying both forms beats it; the partial pooling by the Pearson chi-square of its own fit; rebuilds that add terms, move a grid or fit half the record are admitted, with the added terms' support printed. Refused: no overload term (69.8 on 1), one workmanship profile for every workshop (300.2 on 12; it would file 6.6, 12.9, 6.3, 9.5), one truck-side onset chance for the three pits (256.6 on 6), one strut clearing chance for a reseal and a full rebuild (123.6 on 2), a defect that multiplies the other hazards (398.0 on 2; it would file B at 19.3). Admitted: six grids (rod bands, job bands, job bands to 2,500 hours, exposure in calendar weeks at 120 hours), twelve freer terms one at a time, the twelfth carrying both links (none has support at 5 per cent), the partial pooling (Pearson 11.9 on 20, p 0.92), one profile over the job bands with a level per workshop (5.9 on 12, p 0.92), one base rate (0.7 on 2, p 0.70), each half of the record (2024 to 2026: 1.4, 25.8, 2.2, 10.8; 2021 to 2023: 2.8, 23.9, 2.8, 12.8), and thirteen crosses (the freest, every freer hazard term at once, every freer chain term at once, the freest on each of the six grids, the supported freer terms together, forward selection, every admitted pooling at once, the freest on the later half). Admitted ranges: A 1.4 to 5.8, B 23.4 to 25.8, C 1.3 to 3.9, D 9.5 to 12.8. No admitted rebuild leaves the call; the nearest approach of any member to a line is 18 per cent (A at 5.8 under the freest on job bands to 2,500 hours).

Seed sweep: on seeds 11 to 22 the golden files the truth's call, each stump lost alone moves it and all four halfway routes file a wrong call on 12 of 12. Every corelib row passes on 4 of 8 seeds run in full (13, 14, 16, 18). The rows that fail elsewhere: the coupled figure matrix on 11, 12 and 17 (B's or C's figure stays inside its band with one stump lost, so fewer than half the ask figures move under both); the battery on 12 and 17 (nearest approach 10 and 3 per cent, a variant off the call); the cut-off route at 53 on 15; the S2 one-fact shortcut landing the call on 11.

## Stump factorial

Reflex route: every file cleaned, every filed rule applied, the field's competing-hazards fit on fitment rows with site base rate, rod wear by hours since full rebuild, workmanship by workshop and hours since the job and the overload term, held out and bootstrapped. It files 28.4, 42.1, 21.2 and 35.0, all four in step-in, which misses the call. This route is the careful but hurried pass.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 the strut's own defect is a state on the serial that a reseal keeps and a full rebuild clears | stump | a frailty per serial, a cut at the window, or nothing | L57, L58, L64 | (0, 2, 1, 2): D 33.9, C 11.4 | (2, 2, 1, 1): A still 27.0; rescues R2 only | no: four steps, and the coded shortcut files (0, 2, 1, 2) |
| S2 the truck side is a state on the position, met unevenly because of the refit rule | stump | a site effect, a by-site share, or nothing | L57, L08, L26, L63 | (2, 2, 1, 1): A 27.0, C 9.8 | (0, 2, 1, 2): D still 33.9; rescues R3 and part of R5 | no: four steps, and the coded shortcut files (1, 2, 1, 1) |
| J3 rod wear runs on hours since full rebuild | reflex | - | the job cards' workscope column; every route carries it | same call | - | - |
| J4 overload adds a hazard | reflex | - | the weekly hours file; refused when dropped (69.8 on 1) | same call | - | - |
| J5 jobs fitted, not jobs done or fitments | reflex | - | the agreement's definition | same call | - | - |
| J6 duplicates, serial formats, meter resets | reflex | - | the hygiene battery | same call | - | - |

Level: 4. Two necessary stumps, neither sufficient, on three distinct wrong calls.

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| A, the exchange centre | 4.7 under the line of 7 | 3.5 | 28.4, step-in: wrong | 40.4, step-in: wrong | S2 |
| B, Redbank | 8.2 over the line of 16 | 1.6 | 42.1, step-in: right band, figure out by 18 | 51.9, step-in: right band | forced |
| C, the site workshop | 5.3 under the line of 7 | 2.2 | 21.2, step-in: wrong | 34.8, step-in: wrong | S1 and S2 together: either lost alone leaves it on an improvement plan (11.4 or 9.8), so corelib counts it as opened by neither alone |
| D, Kestrel | 4.3 over 7 and 4.7 under 16 | 1.8 | 35.0, step-in: wrong | 45.4, step-in: wrong | S1 |

Direct route: the pack's most direct evidence is the claims register and the tracker read as the agreement books them: every changeout inside 2,000 fitted hours of a job is the workshop's. `core.py`'s `direct` runs it and files 40.4, 51.9, 34.8 and 45.4. It lands wrong because most early returns at every workshop are the base rate, the two standing defects and wear.

## Data provenance

Source: generated by the generator from a simulated process (`generator/core.py`'s `simulate`, which the build's generator imports and never re-types).
Behaves like the real thing: a three-pit haul fleet of 600 trucks with two front struts each, weekly operating hours, struts as rotables moving between positions, stores and four workshops with turnaround times, a planned rebuild interval that the operator lengthened in 2024, reseals after breakdowns, an exchange programme with the maker against cores, and a contract change in mid-2024. Early-life failures after repair, wear-out by hours since overhaul, and repeat offenders on serials and on machines are the published behaviour of rotable fleets.
Genuine patterns: (1) wear-out: the hazard rises steeply past 6,000 hours since full rebuild; (2) early-life returns that decay over the first 1,500 hours after a job, at a different level for each workshop; (3) overloaded trucks lose struts sooner; (4) pits differ in base rate and in road condition; (5) the 2024 lengthening of the rebuild interval moves the mix of jobs from full rebuilds to reseals and raises purchases from the maker; (6) repeats along serials and along positions.
Problems by process: duplicate work orders (a changeout booked by the pit and by the workshop); serials keyed with and without the maker's prefix (two systems); hour meters replaced (cumulative hours step down); job cards with no workscope code (paper cards keyed later); late-booked changeouts (keyed after the week closes). None is planted and none decides a result.
Breadth: 600 trucks, 1,200 positions, about 2,600 serials, 12,091 fitments, about 187,000 truck-weeks. Deciding which histories to follow is the work.

## Template check

Chain signature: assembly-reconciliation, modeling, causal-reasoning, modeling, decomposition-attribution, uncertainty, validation, synthesis
Question form: what (what standing does each workshop have), then how many twice
Nearest build: by `skeleton.py check`, a live build with `per_unit_diagnosis` that shares `rival_process_by_state_dependence` and the moves `em_latent_fit` and `compute_on_joint_path`, at severity none; and task31 (the same decision form, none of the lessons). What differs: two states on two crossed keys, an assignment rule that ties them, a banded call for the service providers and not a diagnosis per unit. `precut.py` warns that task15 and task18 share the answer shape and the weight (ranked causes, attribution); neither carries a banded standing for service providers or two states on crossed keys, and `skeleton.py check` returns no severity against either.

## Frontier check

Precedents: R2: L57 (a threshold cut where a fitted model was needed), L58 (two tangled effects read one at a time), L64 (no per-unit history rebuilt across two systems). R3: L57, L08 (an attribute set by another unit), L26 (a plausible shallower story that passes its own segment checks), L63 (one decisive step fitted, the other left at today's level). R4: L63, L58. R5: L57. R6: L62 (the right figure computed and kept as a sensitivity), L57. R7: L28 (the estimator certified with checks that cannot see the problem). R8: L63.
Shallow path checks: the plain fit passes a hold-out by truck, a bootstrap and a year-by-year refit; the frailty model passes its own likelihood-ratio test against no frailty; the cut-off reproduces the claims register's count exactly before it nets. The check of another kind is the repeat-return check from the past alone (R7), which needs the job cards' workscope against the tracker's serial order, and the tracker's position order: the plain fit misses by 290 and the frailty model by 311 against the golden's 22.
Assumption made false: "a strut back from a workshop is as good as that workshop's work, wherever it is fitted". The world makes it false twice: a reseal leaves a scored rod in (the job cards and the serial's history test it), and the refit rule sends exchange units to the positions that have just lost a strut early (the maintenance standard states the rule; the tracker's position sequences test it).
Forcing: lines at 7 and 16. The admitted family: A 1.4 to 5.8, B 23.4 to 25.8, C 1.3 to 3.9, D 9.5 to 12.8, all on the golden's side, nearest approach 18 per cent (A at 5.8). The shortcuts across the line: S1 lost D 33.9, S2 lost A 27.0, reflex 28.4 to 42.1, generous 0.1 to 3.2, cut-off B 5.9. Fitted inputs moved by their spread: each half of the record alone, every freer term, the freest on every grid: the call holds under all 36.
Noun swap: the nearest task is the live `per_unit_diagnosis` build above; with its nouns swapped in, one lesson and two moves carry across; the decision form, the second lesson, the detection, the mechanisms and the answer pattern do not. Severity none. Against the client's library and the three approved sheets `skeleton.py check` returns no severity.
Closed strategies: the call turns on `inherited_attribute_from_other_unit` and `rival_process_by_state_dependence`; neither is closed or next to a closed card. Nearest cards: "assignment odds" (fix already used: weight or stratify by the odds of assignment) and "survivorship or selection" for S2; "competing risks" (fix: cause-specific hazards) and "repeated exposure" for S1. Beyond those fixes: S2 estimates an unrecorded state of the position, with onset by pit and by how the last fitment ended and a repair chance, because the exposure the rule creates depends on that state and not on any recorded covariate to weight by; S1 estimates an unrecorded state of the serial with clearing chances by workscope, where cause-specific hazards need the cause recorded and it is not. Closed lessons kept as supporting steps: competing risks (every route including the reflex route fits cause-specific hazards and files (2, 2, 2, 2)); the clock card (rod wear on hours since full rebuild, in every route). Neither alone moves the call.
Decisive steps: S1: the answer it owns is D's workmanship returns per 100 jobs fitted, 11.3 (band 8.7 to 13.6); the prompt asks "the workmanship return rates per 100 jobs fitted" for "each of our strut workshops", and it sits in the workbook's rate table; its evidence is in the job cards (`workscope`) against the tracker's serial sequences; once named, four steps remain. S2: the answer it owns is A's rate, 2.3 (band 0.3 to 6.9), asked by the same words and sitting in the same table; its evidence is in the tracker's position sequences against the maintenance standard's refit rule; once named, four steps remain. Independence: with S1 left out alone, D is 33.9 and the call (0, 2, 1, 2), A still 1.4; with S2 left out alone, A is 27.0 and the call (2, 2, 1, 1), D still 11.7; with both left out, A 28.4, D 35.0 and the call (2, 2, 2, 2).
Run routes: generous (every changeout inside the window on a serial or position that ever had another one inside the window is the defect's, net of the base rate): (0, 0, 0, 0), B and D wrong and under their lines, earns 31. Calibrated: none, because no shipped slice observes either state or the cause of any return, so there is nothing to calibrate on end to end. Hedge (the plain fit central, the correction carried as a sensitivity at 25, 50 and 75 per cent): (2, 2, 2, 2), A, C and D wrong and over their lines, earns 9. Cut-off (a fitment is the truck's when the fitment before at its position came off inside 2,000 hours, else the strut's when the serial's own last fitment did, net of the base rate): (0, 0, 0, 1), B wrong and under its line, earns 47; its ten other settings file six different wrong calls. The misses fall on both sides of both lines.
Validation handles: files against the two stumps' parameters (the strut's state and its chances; the position's state and its chances). Tracker: no and no (it holds the order of returns, which both states and workmanship produce). Job cards: no and no (workshop, workscope and dates; no finding on the rod). Weekly hours: no, no. Truck register: no, no. Major service log: no, no (dates only; no mounting work is itemised). Stores movements: no, no (issues, receipts and cores by serial; no condition). Claims register: no, no (the booked measure). Agreement, maintenance standard, planning standard: no, no (categories and rules, no rates). Price list, road and tyre logs: no, no. No pair of files gives a tally beside a total for either state. No referee is shipped.
Forward window: the stock at 31 December 2026 is not the record's mean restated. The record's own mean chance carried to the 1,163 fitted positions gives 326.5; the golden's year-end stock is 77.6 (36.1, 25.9 and 15.6 by pit), of which the struts' own chances sum to 40.0 and the truck side's to 39.5. It differs because each state is where its last changeouts left it: the 2024 change of the rebuild interval and the contract change moved who clears what.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | workmanship return | (a) a return caused by the workshop's own work; (b) every changeout inside the window, as booked: 40.4, 51.9, 34.8, 45.4, call (2, 2, 2, 2) | (a) | the agreement's definition: "a workmanship return is an unscheduled changeout caused by the workshop's own work on the job"; the prompt's word "workmanship" |
| SF2 | the exclusions | (a) a condition of the strut that the ordered workscope did not cover, and a condition of the truck at the position, each present when the strut was fitted; (b) wear and overload as well | (a) | the agreement's exclusions clause lists the two; wear, overload and the base rate are "causes arising in service" in a separate clause and are never a workshop's; same call either way for the rates |
| SF3 | per 100 jobs fitted | (a) the first fitment after a job, 7,042; (b) every job returned to stores; (c) every fitment | (a) | the agreement: "a job is fitted when the strut is next installed on a truck; a strut refitted with no job between is not a job fitted" |
| SF4 | the term | (a) jobs fitted from 1 January 2021 to 31 December 2026; (b) 2026 alone | (a) | the agreement: "assessed over the term to date"; the prompt: "its 2021 to 2026 work"; each half of the record files the same call (1.4, 25.8, 2.2, 10.8 and 2.8, 23.9, 2.8, 12.8) |
| SF5 | fitted hours | (a) the truck's operating hours while the strut was fitted; (b) calendar time at 120 hours a week: 2.3, 24.0, 1.6, 11.5 | (a) | the agreement: "fitted hours are the machine's operating hours"; same call |
| SF6 | the warranty window | 2,000 fitted hours from fitting | as filed | the agreement's clause; it bounds the claims (Ask 2), never the rate |
| SF7 | a claim falls under the exclusions | (a) more likely than not that an excluded cause produced the return; (b) the expected number (the chances summed) | (a) | the agreement: "a claim is withdrawn where it is more likely than not that the return arose from an excluded cause" |
| SF8 | positions we should expect to be carrying an excluded condition | (a) each fitted position counted at its chance of carrying either condition; (b) the positions over one half | (a) | the planning standard: "the provision is the expected number of fitted positions, each counted at its chance"; the prompt's "should expect" |
| SF9 | a full rebuild and a reseal | as coded on the job card | as filed | the maintenance standard's workscope definitions; cards with no code take the workscope the standard gives that workshop and removal type |
| SF10 | a breakdown and a planned changeout | the tracker's removal type | as filed | the tracker's column and the standard |
| SF11 | how a defect acts | (a) it adds its own hazard; (b) it multiplies the others: B 19.3 | (a) | named data: the fit carrying both forms beats (b) at 398.0 on 2 fitted values and adds nothing to (a) (0.0 on 2) |
| SF12 | pooling the workshops' profiles | (a) a profile per workshop; (b) one profile for all: 6.6, 12.9, 6.3, 9.5 | (a) | named data: refused at 300.2 on 12 fitted values |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| The bands | 7 and 16 workmanship returns per 100 jobs fitted | `strut_repair_services_agreement.pdf`, the performance schedule |
| The warranty window | 2,000 fitted hours | `strut_repair_services_agreement.pdf`, the warranty clause |
| The more-likely-than-not standard | one half | `strut_repair_services_agreement.pdf`, the withdrawal clause |
| The year-end date | 31 December 2026 | the prompt and `shutdown_planning_standard.pdf` |
| Rod band cuts | 6,000, 8,000, 10,000 and 12,000 hours since full rebuild | estimator family: two other grids in the battery, measured spread 0.3 at most on any member |
| Job band cuts | 150, 400, 800 and 1,500 hours since the job | estimator family: three other grids, measured spread 0.4 at most on any member |
| Hours a week (the calendar reading of exposure, one battery rebuild only) | 120 | the build measures the mean from `truck_hours_weekly.csv` and returns to the architect if it is not 120 |
| The EM stopping rule | log-likelihood moving under 0.001 for three passes | stated in the Step-by-Step; its spread is not measured at design, and the build measures the figures at 0.01 and at 0.0001 and returns to the architect if any member moves by 0.1 |
| Every hazard, chance and clearing rate | fitted | fitted from `strut_fitment_history.csv`, `strut_job_cards.csv` and `truck_hours_weekly.csv`; no dial of `PAR` is used by the golden, and the battery's measured spread sets each band |

Variant battery: 41 variants of the golden's conventions were run (six grids and exposure readings, twelve freer terms, the partial pooling, six poolings, the swapped link, each half of the record, thirteen crosses); the 36 admitted by a printed test file one call, (0, 2, 0, 1); the 5 others are refused by a printed likelihood ratio.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: the four workshops; jobs fitted from 1 January 2021 to 31 December 2026 (SF3, SF4) |
| 2 | Members not yet observed: struts still fitted at the year end count with the hours they have run |
| 3 | Outcome: a workmanship return as the agreement defines it (SF1) |
| 4 | Exclusions: the two listed conditions; causes arising in service are separate (SF2) |
| 5 | Window: the term to date for the rate; calendar 2026 and 2,000 fitted hours for the claims (SF6) |
| 6 | Unit: returns per 100 jobs fitted; counts of claims; expected positions |
| 7 | Comparison: the agreement's bands at 7 and 16; under 7, 7 to under 16, 16 and over |
| 8 | Tie rule: a figure on a line takes the higher band (the agreement's "from 7" and "from 16"); no member is within 18 per cent |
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

"Workmanship return rates per 100 jobs fitted" with the agreement's definition gives, for each workshop, the returns its own work caused over its jobs fitted since 2021: 2.3, 24.2, 1.7, 11.3. "Standard met, improvement plan or step-in" with the schedule's bands gives (0, 2, 0, 1). "How many of its 2026 warranty claims fall under the agreement's exclusions" with the withdrawal clause gives the claims whose chance of an excluded cause is over one half: 53, 113, 84, 35. "For each pit how many fitted positions we should expect to be carrying an excluded condition at 31 December 2026" with the planning standard gives 36.1, 25.9, 15.6. "The chance each is carrying one" is the CSV's column. No sentence read literally gives another figure.

## Prompt contract

A rewrite may not drop or change: "each of our strut workshops"; "2021 to 2026 work"; the three bands by name; "workmanship return rates per 100 jobs fitted"; "have to be estimated"; "2026 warranty claims"; "the agreement's exclusions"; "for each pit"; "fitted positions"; "should expect"; "31 December 2026"; the three deliverables by type and what each holds. It must never add: the number of workshops or pits; the words strut defect, truck side, mounting, rod, position history, serial history, repeat, rogue; any method; any file name; who is asking; a rounding.

## Build brief

World: Tarnup Ridge Iron, an iron ore operator in the Pilbara with three pits (Brolga north, Corella middle, Jabiru south), 200 haul trucks a pit, two front suspension struts a truck, 28 spare struts a pit at the start. Six recorded years, 2021 to 2026, in weeks. Systems: the CMMS (work orders, the component tracker), the workshops' job cards, the fleet management system (weekly operating hours and payload), stores (issues, receipts, cores), the contracts office (the agreement, the claims register), planning (the shutdown standard). Workshops: A, the Voss-Hadley exchange centre (full rebuilds); B, Redbank Cylinder Works (reseals for Corella throughout; full rebuilds for Corella and Jabiru from week 182); C, the Brolga site workshop (reseals); D, Kestrel Field Hydraulics (Jabiru's reseals). The process is `simulate` in `generator/core.py`: the build's generator imports it with seed 14 and writes every file from its arrays; no dial is typed again. The rules the organisation works by are stated plainly in its documents: the planned rebuild interval (8,000 hours since full rebuild until the end of 2023, 13,000 from 2024); a strut taken off by plan more than 1,500 hours short of the interval is checked, re-gassed and returned to the stores with no job; a reseal only ever follows a breakdown; the refit rule (after a strut comes off inside the 2,000-hour window the position is refitted from exchange stock, a unit fresh from a full rebuild or else a new one from the maker, never a resealed or used unit; every other changeout draws resealed and used serviceable units first, then whatever the stores hold); the exchange arrangement (a new strut from the maker comes against a core: the longest-held resealed or used strut in the stores goes back and leaves the fleet). On seed 14 the maker supplies about 1,300 new struts over the six years, about 350 a year from 2024, each against a core.
Frozen: `SEED = 14`; every entry of `PAR`; `LINES = [7.0, 16.0]`; `KPI_H = 2000`; the fleet sizes; the golden estimator (`fit` with its defaults), the figure definitions in `figures`, the battery and its admission tests, the routes, the bands (`band_of`), `ASKS` and `COMPONENT`. The golden figures and bands are the table in `## Stump core`. A gate that cannot pass inside these goes back to the architect.
Files: (1) the component tracker, `strut_fitment_history.csv`, one row per fitment (serial, truck, position, fitted and removed dates, removal type planned or breakdown, cumulative truck hours at each), about 12,100 rows with duplicates and late bookings; it must not carry a cause, a finding or a repeat flag. (2) the job cards, `strut_job_cards.csv`, one row per job (serial, workshop, workscope code, received and returned dates), about 8,000 rows, some with no workscope code; no finding on the rod or barrel and no condition grade. (3) weekly truck hours and payload, `truck_hours_weekly.csv`, about 187,000 rows (the 20,000-row file), with meter resets. (4) the truck register and (5) the serial register, with the two serial formats. (6) the major service log, dates and service type only; no itemised mounting or frame work. (7) stores movements: issues, receipts of new struts and cores returned, by serial and date; no condition. (8) the 2026 warranty claims register: one row per claim lodged (every changeout inside 2,000 fitted hours of a job, booked to the workshop), with no outcome. (9) the service agreement, `strut_repair_services_agreement.pdf` (exported by a word processor): the definition of a workmanship return, the exclusions clause, jobs fitted, the term, the bands, the window, the withdrawal clause at more likely than not, the mid-2024 schedule change. (10) the site maintenance standard, `site_maintenance_standard_struts.pdf`: the workscopes, the rebuild interval and its 2024 change, the re-gas rule, the refit rule, the exchange arrangement, the rule for uncoded cards. (11) the planning standard for the January shutdown, `shutdown_planning_standard.pdf`: the provision as the expected number, and the shutdown list's columns. (12) a CMMS extract as a SQLite database (work orders by truck), for the second file category. (13) and (14) two files that look relevant and are unused, unlabelled: the haul road condition and tyre log by pit and month, and the strut job price list by workshop and workscope. The two large CSVs are (3) and (1) or (2). Every pin's home is a column, a lookup table or one of the three governing documents; no data dictionary, field notes, readme or manifest.
Never filed: any column or note that says why a strut came off beyond planned or breakdown; any rod, barrel or mounting finding, measurement or repair (`fixrec` and the two state arrays never ship); the words rogue, repeat offender, bad actor, chronic, follows the truck, follows the strut; a rate, share or count of excluded returns; a ranking or a rate per workshop in any document or sheet; the refit rule described as a cause of anything; a sentence that says how to tell the causes apart; any file whose name states its role.
Goldens: the workbook (first sheet the call and the rate table for the four workshops with bands and a chart of the rates against the lines; a claims sheet by workshop; a pit sheet; a rebuilds sheet carrying the battery table, so `submission.md` does not); a few slides (the first states the call and what it rejects); the CSV of the fitted positions at 31 December 2026 in the planning standard's columns with each position's chance. `submission.md` at about 25 kB or under: the Step-by-Step states the admitted rebuilds by count and range and the refused ones family by family with the refusing figure, and points to the workbook sheet for the table. No in-house process word (stump, reflex, lattice, battery as our term, route) and no scientific notation in anything that ships. The Critical Components are two lines: D's rate 11.3 (band 8.7 to 13.6) and A's rate 2.3 (band 0.3 to 6.9), no method clause. The Supplementary Questions are three entries: B's and C's rates; the four claim counts; the three pit counts.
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
- Seeds 11, 12, 15 and 17 as the shipped seed: a corelib row fails on each (see Seed sweep).
