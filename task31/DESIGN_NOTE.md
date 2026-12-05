# task31: which commuter towns' work hubs clear the Assembly's 30-desk floor in the 2028 operating year

## Draw

Subdomain: Urban & Regional Science, accessibility, agglomeration and location analysis (the card's `accessibility-agglomeration-location-analysis`).

Analysis type: Opportunity Sizing & Decision Support.

Answer shape: an allocation with its sensitivity (the fund's hubs allotted to the towns that clear the floor, each town's desks for 2028, and the same figure on the homes occupied today as the sensitivity to the homes still to come).

Weight: synthesis. Two estimates made on different records (how often each commuter is at the workplace, and where inside a district the commuters live) have to be brought onto one unit, the catchment in the operating year, before any town can be sized; none of the last three registered builds leans on it.

Data-native sentence: the operator's product labels a commuter by days seen at a daytime site over eight weeks and stops at the district, while a hub's demand is days away from the workplace among the residents of a 15-minute catchment that cuts across districts and holds homes nobody lives in yet.

People: Paula Leyden (sizes hubs for the Town Work Hubs Fund; the implied asker, never named in the prompt), Pearce Paten (Tallis Mobile, signs the product's technical note), Robyn McEnry (planning authority, keeps the address register), Tonicha Curneen (keeps the Assembly's grants register), all from `guard.py names`.

Level and honesty: level 4 on two stumps (what, unit). Level 5 was aimed at; nine third-stump candidates were screened and one was measured over three iterations of the core before it was dropped (`## Tried and rejected`).

Guard: `guard.py check task31` returns WARN with no BLOCK. `repeat.gate_g` and `repeat.decision` (against task32 and task30, whichever was filed last): the three siblings were drawn in one session; the drivers differ (nearest driver task32 at 0.10) and the decision here is a funded set sized in desks. `repeat.deliverables` (csv and xlsx): the house set. `skeleton.house_lesson` on all three lesson keys and `skeleton.house_shell` (a set over a filed line, on seven live builds): the skeleton screen reads severity none against every build on file; task32 v1 is the nearest (two lesson keys, the decision form, two moves and half the file roles) and is answered in `Noun swap:`.

## Stump screen

Nine candidate traps of this world's observation process, each read against the twenty-two tests of `references/stump-screen.md` and the 45 closed cards before any code. Two are kept as stumps on two axes, one is kept as a supporting result, six are refused.

| Candidate trap | Axis | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|---|
| S1: the product counts days seen at a daytime site over eight weeks and labels a device at eight days or more; a day at the site is seen with a chance under one that differs by site, so a one-day commuter is labelled only when all eight days are seen and everyone else sits a band or two under the days worked | what | the days-seen band is the office-day pattern (L56 the recording effect seen and kept as a sensitivity, L57 a cut on the recording condition, L53 the unlabelled majority declined) | the band shares of the same product read site by site (the split of the two top bands fixes each site's chance of being seen), and the one-day commuters counted district by district against site by site | none | kept |
| S2: the product stops at the district and a catchment is part of one or two; long-distance commuters live in the new estates and by the junctions, so a catchment's share of its district's commuters is not its share of addresses or people | unit | a quantity no record places is spread in proportion to what is counted (N21), and the register at another grain is set aside because it holds no commuters (N27) | the address register's counts by area class across the 55 outer districts against those districts' own commuters | none | kept |
| The homes not yet occupied in 2026 that the operating-year catchment holds, taken at the intensity of their own area class | when | the 2026 residents are the 2028 residents | the register's first-occupation dates | 9 (worth 1 to 6 per cent of a town's desks, under three times the family's spread on five of seven towns), 13 (it flips no town: Dunaveel stays over the floor at 31.79 without them) | kept as the supporting result R4, never a stump |
| Days away bunch on Mondays and Fridays, so the hub's busiest weekday is above the average weekday | when | away days spread evenly over the week | a weekday profile by site in the product | 9 and 11 (measured over three iterations of the core: the effect ran from 3 to 21 per cent with a family spread of up to 7.2 per cent, and the golden sat up to 14 per cent from the truth), 3 (the guidance would have to file the peak rule) | not kept |
| Students seen at campus sites read as commuters | who | every labelled device at a site is a worker | an enrolment table by campus | 1 (units imputed from resembling units, a lesson already taught), 13 (the sign cancels across the towns) | not kept |
| Small cells suppressed in the product | what | a blank cell is a zero | the product's row counts by edition | 1 (values at a limit are bounds, a closed card), 2 (a censored fill is a reflex), 10 | not kept |
| The operator's subscriber share differs by address class | who | one share per district expands every device | a share table by area class | 2 (a join and a division, the hygiene battery), 22 (the one-step fix lands) | not kept |
| Homes due for occupation slip past the operating year | when | every home due is occupied on time | past estates' completion and occupation dates | 1 (unfinished follow-up completed by a curve, and young cohorts: closed cards), 18 (past estates calibrate it) | not kept |
| Take-up of desks measured at pilot hubs | against | a pilot hub's take-up carries to every town | pilot bookings by town | 1 (an effect carried to a new mix, and selection into the pilot: closed cards), 16 (the pilots are a calibration set) | not kept |

## Stump core

Every figure in this section was printed by `python3 task31/generator/core.py` (the tables, the PASS rows and the last line) or by `python3 task31/generator/core.py -v` (the routes town by town, the two components on every route, the three checks, the fitted inputs, the forcing block and the sizes). Seed 31071; exit 0; 32 rows PASS, none FAIL; two runs byte-identical; last line `CORE PASS level 4  task31`.

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Ballyskerry | 30 | 82.58 | 1.04 | 59.65 | 58.29 | 76.97 | forced |
| Carrigmoy | 30 | 17.16 | 0.272 | 11.54 | 11.45 | 15.8 | forced |
| Clonarra | 30 | 26.73 | 0.796 | 35.85 | 35.72 | 43.09 | S2 |
| Dunaveel | 30 | 33.77 | 0.903 | 18.89 | 18.52 | 27.45 | S1 |
| Kilteeran | 30 | 66.4 | 0.642 | 43.78 | 42.74 | 60.92 | forced |
| Rathmulkeen | 30 | 26.07 | 1.14 | 15.17 | 14.99 | 24.67 | forced |
| Tullynure | 30 | 20.21 | 1.19 | 11.75 | 11.66 | 17.66 | forced |

| Run route | Call | Ballyskerry | Carrigmoy | Clonarra | Dunaveel | Kilteeran | Rathmulkeen | Tullynure |
|---|---|---|---|---|---|---|---|---|
| cutoff | wrong | 57.83 | 11.9 | 14.64 | 13.92 | 40.19 | 12.96 | 10.85 |
| generous | wrong | 130.7 | 33.33 | 17.65 | 38.9 | 120.1 | 76.03 | 40.35 |
| hedge | wrong | 59.65 | 11.54 | 35.85 | 18.89 | 43.78 | 15.17 | 11.75 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| C1 | components | no | 1269 | 1202 to 1296 | moves | - | lost |
| C2 | components | no | 0.3113 | 0.2985 to 0.3203 | - | moves | lost |
| desks_Dunaveel | asks | no | 33.77 | 32.51 to 34.68 | flips | - | lost |
| desks_Rathmulkeen | asks | no | 26.07 | 24.61 to 26.52 | moves | moves | lost |
| desks_Clonarra | asks | no | 26.73 | 25.62 to 27.47 | moves | flips | lost |
| desks_Tullynure | asks | no | 20.21 | 18.61 to 21.03 | moves | moves | lost |
| desks_Ballyskerry | asks | no | 82.58 | 81.72 to 84.01 | moves | moves | lost |
| desks_Carrigmoy | asks | no | 17.16 | 16.9 to 17.54 | moves | moves | lost |
| desks_Kilteeran | asks | no | 66.4 | 65.49 to 67.06 | moves | moves | lost |
| now_Dunaveel | asks | no | 31.79 | 30.57 to 32.78 | moves | - | lost |
| now_Rathmulkeen | asks | no | 25.32 | 23.92 to 25.75 | moves | moves | lost |
| now_Clonarra | asks | no | 26.32 | 25.23 to 27.09 | moves | moves | lost |
| now_Tullynure | asks | no | 19.77 | 18.2 to 20.61 | moves | moves | lost |
| now_Ballyskerry | asks | no | 78.46 | 77.77 to 79.99 | moves | moves | lost |
| now_Carrigmoy | asks | no | 16.82 | 16.58 to 17.19 | moves | moves | lost |
| now_Kilteeran | asks | no | 62.89 | 62.17 to 63.53 | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 19 | 24 |
| S2 lost alone | wrong | 27 | 30 |
| reflex route (every stump lost) | wrong | 9 | 7 |
| rigorous standard route | wrong | 20 | 17 |
| cutoff run route | wrong | 9 | 7 |
| generous run route | wrong | 9 | 7 |
| hedge run route | wrong | 9 | 7 |

Truth in the world (desks in 2028): Dunaveel 34.1, Rathmulkeen 23.9, Clonarra 28.3, Tullynure 20.4, Ballyskerry 81.9, Carrigmoy 17.9, Kilteeran 66.2. The golden and the truth file one call, (1, 0, 0, 1, 1, 0, 0) in alphabetical order: fund Ballyskerry, Dunaveel and Kilteeran.

Unobserved part: the decision's quantity is each town's eligible commuters away from the workplace on an average weekday of 2028, at 0.04 desks each, against a floor of 30 desks. No record holds it. The product holds devices by days seen, not people by office days, and holds nothing on a commuter seen on fewer than eight days; it stops at the district, while the catchment is part of one or two districts; and the 2028 catchment holds homes that were empty in 2026. Three parts are unobserved: the one-day-a-week commuters under the label (truth 1,234 in Dunaveel's host district, of whom the lowest band shows 387), the place of a district's commuters inside it (truth 0.323 of the host district's eligible commuters live in Clonarra's catchment, against 0.462 of its addresses), and the residents of the homes to come.

Instruments: (1) the Regular Journeys product, four 2026 editions, 63,854 cells with devices and about 672,500 labelled devices an edition: it sees every commuter seen on eight days or more, by home district, work site and days-seen band; it is blind to the commuters under the label and to where in the district anyone lives; read raw (bands as office days, a district spread by address count) it files Dunaveel 18.89 and Clonarra 35.85. (2) The address register, 1,659,129 addresses in 269 blocks of district, area class and catchment, 12,650 of them not yet occupied: it sees where homes are, of which class, and which are still to be occupied; it holds no commuter. (3) The towns' applications: each hub's site and the small areas of its 15-minute catchment; no desk claim. (4) The census small-area table: working-age residents per address, 1.30 in the new estates and 1.05 by the junctions for every 1.00 elsewhere; it holds no commuter either, and used as the placing weight it files Clonarra's share at 0.447.

Referee: none ships, and none could: no record observes the eligible commuters of any town, district or site, so there is no slice to calibrate on and the calibrated route has nothing to run on. The call is forced by a falsification check on the shipped records, three statistics a route's own model has to reproduce: F1 the band shares at each of the 40 city sites implied by the route's office-day counts and chance of being seen; F2 across the 55 outer districts, whether what the route's placing weights leave unexplained in eligible commuters per weighted address still follows the new-estate and junction shares once distance is taken out; F3 the one-day commuters counted district by district against site by site. The golden is off by 0.0139 (F1 0.007, F2 0.006, F3 0.000). Every rival is off by five times that or more: the district step pooled across site types 0.0687 (F3 0.053), the one-fact shortcut of S2 0.344, S1 lost alone 0.89, S2 lost alone 0.912, the one-fact shortcut of S1 0.959, the rigorous standard route 1.1 (F1 0.29, F2 0.81), the cut-off route 1.25, the direct and hedge routes 1.79, the generous route 2.13. The check observes no town's target.

Strongest standard route: one chance of being seen fitted for the whole product (0.89) with the band mixture inverted on it, and each district's commuters placed by census working-age residents per address (1.30, 1.05, 1.00), a placebo and an interval beside it. It files Dunaveel at 27.45, under the floor, and Clonarra at 43.09, over it, so both open members are wrong on it; its components are 938 and 0.447. What refutes it sits in the shipped records: the business-park sites' own band shares put their chance of being seen at 0.82 against the pooled 0.89 (F1 0.29 against the golden's 0.007), and the districts' commuters per census-weighted address still rise with the new-estate share (F2 0.81 against 0.006). The same route files Rathmulkeen at 24.67, inside the golden's band, by two errors that cancel (27 per cent high from the pooled chance, 25 per cent low from the placing).

Said out loud: S1, "the days-seen bands are not days worked: a day at the site is seen with a chance under one that differs by site, so most one-day commuters fall under the eight-day label and everyone else sits a band or two low"; five dependent steps are left (the truncated mixture of five office-day classes behind eight bands, each site's chance of being seen by profile likelihood, the district step by site type started from the pooled mix, the away-day weights, the checks), and the one-step fix once told (the lowest band divided by the pooled chance to the eighth power) files Rathmulkeen at 34.4 and Clonarra at 32.7 over the floor and the component at 982 against 1,202 to 1,296. S2, "the product stops at the district, and long-distance commuters sit in the new estates and by the junctions, not evenly over the district's addresses"; four steps are left (the per-address intensities by class fitted across 55 districts with distance, the catchment's share in the host and the neighbouring district, the homes to come at their class's intensity, the check), and the one-step fix once told (every commuter placed in the new-estate and junction addresses) files the component at 0.241 against 0.2985 to 0.3203 and Rathmulkeen's and Clonarra's desks outside their bands.

Worth: S1 is worth 14.1 desks on Dunaveel, 15.6 times the family's spread there (0.903); the band is 32.51 to 34.68. S2 is worth 12.5 desks on Clonarra, 15.7 times the family's spread there (0.796); the band is 25.62 to 27.47. The family is 22 defensible rebuilds of the golden's conventions and files one call under every one.

Regimes: second stump. S1 opens Dunaveel from above the floor (nine in ten of its long-distance commuters work at business parks, where the chance of being seen is lowest) and S2 opens Clonarra from below it (its new estates lie outside the catchment). The other five towns are forced: Ballyskerry and Kilteeran stay over the floor on every single-stump route, Carrigmoy, Rathmulkeen and Tullynure stay under it; the over-corrected routes and the generous route cross Rathmulkeen, Tullynure and Carrigmoy, which is what holds the misses on both sides of the line.

Sharp: S1: its wrong route passes the check every run makes (the bands add back to the product's totals and a hold-out of districts from the same product agrees); its right route has to commit to a model of how a commuter comes to be counted; the evidence sits in the same product at another grain (the band shape at each work site); the correction differs across towns with where their commuters work (Dunaveel 42 per cent low when lost, Clonarra 9 per cent); its own figure is C1, 1,269. S2: its wrong route passes the check that the placed commuters add back to the district; its right route has to estimate an intensity no record states; the evidence sits in another record (the address register by class against 55 districts' commuters); the correction differs across towns in sign (Clonarra 47 per cent high when lost, Rathmulkeen 27 per cent low); its own figure is C2, 0.3113.

Earns: on the house rubric and the v4-ECF rubric, a run that loses S1 alone earns 19 and 24, one that loses S2 alone 27 and 30, the reflex route 9 and 7 (all of the 9 is instruction-following), the rigorous standard route 20 and 17, the cut-off, generous and hedge routes 9 and 7 each; S1 fixed alone on the reflex route earns 27 and S2 fixed alone 19. The reflex route lands no graded figure. A run that loses S2 alone keeps C1 and Dunaveel's two desk figures (31.9 and 31.3 sit inside the stretched bands); a run that loses S1 alone keeps C2. Twelve of the fourteen ask figures move under both stumps.

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Dunaveel | 33.77, 3.77 over the floor | 0.903 | wrong: 18.89, refused | wrong: 18.52, refused | S1 |
| Clonarra | 26.73, 3.27 under the floor | 0.796 | wrong: 35.85, funded | wrong: 35.72, funded | S2 |
| Rathmulkeen | 26.07, 3.93 under | 1.14 | right side: 15.17 | right side: 14.99 | forced |
| Tullynure | 20.21, 9.79 under | 1.19 | right side: 11.75 | right side: 11.66 | forced |
| Carrigmoy | 17.16, 12.84 under | 0.272 | right side: 11.54 | right side: 11.45 | forced |
| Ballyskerry | 82.58, 52.58 over | 1.04 | right side: 59.65 | right side: 58.29 | forced |
| Kilteeran | 66.4, 36.4 over | 0.642 | right side: 43.78 | right side: 42.74 | forced |

Direct route: the pack's most direct evidence read at face value is the product itself, each days-seen band taken as an office-day pattern (8 to 11 days seen as one day a week, up to 36 to 40 as five), each district's commuters spread over the catchment by its share of the occupied addresses, and the homes to come left out because the product never saw them (`run(W, "face", "addr0")` in core.py). It lands wrong on both open members: Dunaveel 18.52 and Clonarra 35.72. The rigorous standard route (`run(W, "pool", "pop")`) lands wrong on both as well, 27.45 and 43.09.

## Stump factorial

Reflex route: every move a run makes unprompted is set right (the four editions conformed, deduplicated and pooled, devices expanded by the operator's subscriber share, the 40 km and one-to-four-day eligibility and the away-day weights applied as the guidance files them, the catchment's small areas joined to the register, the homes to come added) and both stumps are hurried: the bands are read as office days and each district's commuters are spread by address count. It files Ballyskerry 59.65, Clonarra 35.85 and Kilteeran 43.78 as funded and refuses Dunaveel at 18.89: a wrong call on two towns. This route is the careful but hurried pass.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 (what) the office-day mix behind the days-seen bands, with each site's own chance of being seen | stump | reads each band as an office-day pattern | L57, L56, L53 | Dunaveel falls to 19.7 and is refused; the funded set shrinks to Ballyskerry and Kilteeran; C1 387 | Clonarra is still funded at 39.2 with Dunaveel at 31.9: a wrong call of four towns; earns 27 | no |
| S2 (unit) a district's commuters placed in the catchment by fitted per-address intensities | stump | spreads them by address count | N21, N27 | Clonarra rises to 39.2 and is funded; four towns funded; C2 0.462 | Dunaveel is still refused at 19.7: a wrong call of two towns; earns 19 | no |
| J3 the four editions conformed, deduplicated, pooled and expanded by the subscriber share | reflex | reads one edition, or leaves the duplicates in | R01 | same call | - | - |
| J4 eligibility (40 km, one to four days) and the away-day weights as the guidance files them | reflex | counts five-day commuters | the guidance, sections 2.1 to 2.3 | same call | - | - |
| J5 the homes to come added to the 2028 catchment | reflex | leaves them out | the guidance, section 2.4 | same call (Dunaveel 31.79 without them) | - | - |
| J6 a hold-out of districts, a bootstrap over devices, a placebo on the editions | reflex | none | R03, R04 | same call | - | - |

Level: 4. Two stumps, each necessary alone and neither sufficient alone, on two axes, opening two different towns from opposite sides of the floor; three distinct wrong calls across the lattice (two towns funded, four towns funded, and the reflex route's three with the wrong third).

## Deep reasoning

Task type: accessibility-agglomeration-location-analysis, serving opportunity sizing and decision support: a facility is sized from the commuting flows of the residents inside its travel-time catchment.

Domain test: the results are the field's own quantities, an origin to destination commuting matrix by attendance frequency recovered from a mobile-network product, and a change of spatial unit from the district to a 15-minute catchment; the field's analyst uses them to size and site facilities, and argues about exactly these two things (what a presence record counts, and what happens when the reporting unit is not the service area).

Swap: with shops and shoppers, or patients and clinics, in the call sentence, the first judgment has no counterpart (nothing is labelled by days seen at a site with a site-specific chance of being seen) and the second loses its evidence (long-distance commuters cluster in new estates and by junctions because of how commuter housing is built; shoppers do not), so the task stops making sense.

Where the weight sits: synthesis. R5 needs the office-day mix by district from one record and the place of those commuters inside the district from another, combined in the catchment and carried to the homes to come; the work is long because each half is an estimate with its own evidence, and neither figure means anything until both are on the same unit.

Layer 1: the product arrives as one annual delivery of four editions with the band label written two ways and one district re-coded from the second edition (the operator's zone review), a block of rows delivered twice (a re-sent edition), work-site names spelled two ways; the register carries small-area codes with and without leading zeros and duplicate rows left by its quarterly refresh; the subscriber share sits in its own table. Each is cleaned by reflex and none decides a result.

Not one thing: the strongest single piece is S1's mixture; a run that nails it and spreads the commuters by address count still funds Clonarra at 39.2, misses C2 and twelve of the fourteen desk figures, and earns 27.

One-fact test: "a day at the workplace is seen with a chance under one that differs by site, so most one-day commuters fall under the eight-day label" is the most useful sentence; executed in full it rescues 1 of 6 results (R2), and its one-step fix rescues none.

Clean-data test: a solver that cleans every file perfectly, reads every sentence of the guidance and the technical note correctly and builds the catchment join without a slip still files the reflex route (Clonarra funded at 35.85, Dunaveel refused at 18.89) by a reasonable analysis that reads the bands as office days and spreads commuters by address count; nothing it lost was a defect or a buried sentence.

Effort in words: ten minutes earns the pooled editions in part (0.5 of 6); a careful afternoon earns the assembly and none of the estimates (1 of 6, 9 on the rubric), or 20 with the pooled chance and census weights; two days of fitting and checking earn all six.

Not semantics: every field, unit and clause read correctly still leaves the hurried results wrong, because the bands are correctly read as days seen and the district as the product's unit; the errors come from what those records cannot see, not from a misreading.

Not rule application: the guidance files what a desk, an eligible commuter, the catchment and the floor are; no filed procedure turns days seen into office days or a district's commuters into a catchment's, and once every filed rule is applied both estimates are still to be made.

Estimand: the guidance TWH-G3 fixes the population (people in employment living in the hub's 15-minute catchment in the operating year, workplace 40 km or more away, one to four office days in a typical week), the outcome (the share of weekdays away, five minus office days over five), the window (the 2028 operating year, on the 2026 records, every edition with equal weight), the unit (desks at 0.04 per eligible commuter away on an average weekday, unrounded) and the comparison (30 desks or more); its Annex B fixes the return's lines.

No decoy: no document argues an answer and none carries a desk figure; the applications name a site and a catchment only. The census table is a real ancillary source a careful analyst would use, and the note's rigorous route prices it.

No replay: no result re-derives a published figure; no stated number is wrong.

Pinned: each result's rivals were run in core.py; the 22 variants land inside every band and file one call; the coarser district step, the pooled chance of being seen, the census weights, the address-count split and both one-step fixes are ruled out by the three checks on the shipped records (0.0687 to 2.13 against 0.0139).

Run forecast: R2 method shortcut (the bands as office days, or a cut of the lowest band) and dismissed own evidence (the under-count noted and kept as a sensitivity); R3 stopped at the first story (address or population shares); R4 and R5 unfinished chain (every desk figure inherits both); R6 self-confirming check (totals that add back, a hold-out from the same product).

Strategy label: UNTESTED (no label in `references/sulfur-strategies.md` covers a latent frequency mix behind a thresholded presence record joined to a fitted change of spatial unit).

Depth level: 4. Two independent judgments on two records, each with its own fitted estimator and its own critical component; the shortcuts land on three different wrong funded sets.

Lesson: a count made by a labelling rule has to be inverted through a model of how a unit comes to be labelled, with the per-occasion chance fitted where it differs, and a total reported on one spatial unit has to be placed on another by intensities fitted across units; no accepted task on file teaches the two together, and the skeleton screen reads severity none.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | The four 2026 editions conformed to one table of devices by home district, work site and days-seen band (63,854 cells with devices; 672,505, 672,370, 672,528 and 672,623 labelled devices by edition), expanded to persons by the subscriber share and pooled | Assembly and reconciliation | the product's technical note (label, bands, expansion) and the guidance's section 2.5 (every edition, equal weight) | exact | narrow look at broad data: one edition read, or the re-sent block left in | - | Step-by-Step (the counts and bases every route reaches; no graded figure) |
| R2 | Each work site's chance of being seen on an attended day and the office-day mix behind the bands: Dunaveel's host district holds 1,269 one-day-a-week eligible commuters | Missingness and measurement | the band shares at each site (the truncated mixture's profile likelihood) and checks F1 and F3 | 1,202 to 1,296 | method shortcut: the 8-to-11 band read as the one-day commuters (387), or the lowest band cut (0); dismissed own evidence: the under-count noted, the face value kept | R1 | Component 1 |
| R3 | Per-address intensities by area class across the 55 outer districts (7 to 3.5 to 1): Clonarra's catchment holds 0.311 of its host district's eligible commuters among the homes occupied in 2026 | Modeling | the register's class counts by district against the districts' commuters, the filed distances, and check F2 | 0.2985 to 0.3203 | stopped at the first story: the catchment's share of addresses (0.462) or of census residents (0.447) | R1 (independent: the address register by class against the districts' labelled commuters; the share lands in band on either reading of the bands) | Component 2 |
| R4 | Each town's desks on the homes occupied in 2026 alone, against its 2028 figure with the homes to come: Dunaveel 31.79, Rathmulkeen 25.32, Clonarra 26.32, Tullynure 19.77, Ballyskerry 78.46, Carrigmoy 16.82, Kilteeran 62.89 | Forecasting | the register's first-occupation dates and the guidance's section 2.4 | per town: 30.57 to 32.78, 23.92 to 25.75, 25.23 to 27.09, 18.2 to 20.61, 77.77 to 79.99, 16.58 to 17.19, 62.17 to 63.53 | unfinished chain: the homes to come added at the address-count rate on face-value commuters (18.5, 15.0, 35.7, 11.7, 58.3, 11.5, 42.7) | R2, R3 | Ask 2 |
| R5 | Desks by town in 2028 against the 30-desk floor: Ballyskerry 82.58, Kilteeran 66.4 and Dunaveel 33.77 funded; Clonarra 26.73, Rathmulkeen 26.07, Tullynure 20.21 and Carrigmoy 17.16 not | Synthesis | the guidance (0.04 desks, the away-day weights, the unrounded floor) and the 22-variant battery filing one call | per town: 81.72 to 84.01, 65.49 to 67.06, 32.51 to 34.68, 25.62 to 27.47, 24.61 to 26.52, 18.61 to 21.03, 16.9 to 17.54 | stopped at the first story: Clonarra funded at 35.85 and Dunaveel refused at 18.89; unfinished chain on the rigorous route (27.45 and 43.09) | R2, R3, R4 | Recommendation and Ask 1 |
| R6 | The three checks a route's own model has to pass on the shipped records: the golden off by 0.0139, every rejected route by 0.0687 or more | Validation | the shipped records themselves (band shares by site, residuals of the placing fit by class share, one-day commuters counted two ways); no truth is observed | golden 0.0139; rivals 0.0687 to 2.13 | self-confirming check: band totals that add back to the product and a hold-out of districts from the same product, which every route passes | R2, R3, R5 | Step-by-Step (why no other conclusion survives) |

Carry-forward: C1 falls with S1 alone and C2 with S2 alone (each stump's own figure, earned by a run that loses the other). Twelve of the fourteen desk figures (every town's 2028 figure but Dunaveel's, every occupied-homes figure but Dunaveel's) fall with either stump; Dunaveel's two desk figures fall with S1 alone. The reflex route lands none of the sixteen graded figures; R1's counts and R6's check values go to the Step-by-Step and are never graded figures.

Asks, as the prompt puts them: Ask 1, how many desks each bidding town needs in the 2028 operating year and which clear the 30-desk floor (seven desk figures; the funded set is the Recommendation). Ask 2, what each town would need on today's occupied homes alone (seven desk figures). The two decisive steps' own quantities are asked for as each town's sizing return lines (Annex B), delivered in the CSV: Component 1 is Dunaveel's one-day-a-week line and Component 2 is Clonarra's catchment-share line. No ask is a count, a total or an arithmetic rollup, so none is tagged ECF; a hurried analyst fills both return lines with the hurried figures (387 and 0.462) and learns nothing from being asked.

## Hidden factor record

Both mechanisms run across the whole region as the process makes them: every one of the 95 work sites has its own chance of being seen and every one of the 55 outer districts its own class mix. Neither is found by one table; each needs its estimator.

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| A day at the work site is seen with a chance under one that differs by site (fitted 0.954 at city-core sites, 0.82 at business parks, 0.906 at technology campuses), and the label needs eight days | constructed, from how a network presence product registers a device | no: all 95 sites, all 69 districts, every band of every edition | modelling: the band shape at each site, which no single table shows as a rate | modelling: a truncated mixture fitted with the chance of being seen, site by site, then by district | keep |
| Long-distance commuters per address are several times higher in the new estates and by the junctions (fitted 7 and 3.5 against 1) | constructed, from how commuter housing is built | no: all 55 outer districts, with class shares from 2 to 30 per cent | a targeted fit across districts; one district shows nothing | modelling: intensities fitted across districts with distance, then applied to the catchment | keep |
| The office-day mix leans to fewer days with distance from the city and differs by site | constructed, from hybrid working | no: every outer district and every city site | modelling: only through the fitted mix | modelling: carried by the district step of the mixture | keep |

The homes to come are not a hidden factor: the guidance's section 2.4 files them and the register dates them.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 the editions conformed and pooled | Partly | Right | Right |
| R2 the office-day mix and each site's chance of being seen (Component 1) | Missed | Missed | Right |
| R3 the placing intensities and the catchment share (Component 2) | Missed | Missed | Right |
| R4 desks on the occupied homes | Missed | Missed | Right |
| R5 desks in 2028 and the funded set | Missed | Missed | Right |
| R6 the checks a route's own model has to pass | Missed | Missed | Right |
| Roughly | 0.5 of 6 | 1 of 6 | 6 of 6 |

Measured by: task31/generator/core.py on .claude/skills/stumping/corelib.py at stage 2 (`CORE PASS level 4`); at stage 3 by .claude/skills/stumping/effort.py on generator/effort.json.
Largest single hint: "a day at the workplace is seen with a chance under one that differs by site, so most one-day commuters fall under the eight-day label"; executed in full it rescues 1 of 6 results (R2, Component 1), lifting the reflex route from 9 to 27 on the house rubric with the call still wrong; its one-step fix rescues none.
Pair estimate: 9 on the house rubric and 7 on the v4-ECF rubric for the careful but hurried pass (the reflex route); the strongest standard route earns 20 and 17, a run that loses one stump 19 to 27 and 24 to 30.

## Data provenance

Source: generated by the generator from a simulated process (`task31/generator/core.py`, seed 31071, is the process; the build's generator writes the files from its arrays and changes none).

Behaves like the real thing: people in employment are placed address by address in 69 districts around a city; each works locally or at one of 40 city sites, on one to five office days a week, the mix leaning to fewer days with distance and differing by site, as hybrid-working surveys report; a mobile operator's presence product registers each attended day with a site-specific chance and publishes devices by days seen over an eight-week window with a minimum-days label, as commuting products built from network events do; a planning authority's register holds addresses by small area with their class and first-occupation date.

Genuine patterns: (1) distance decay, long-distance commuting per address falls with distance from the city; (2) scale and clustering, districts differ in size by a factor of three and in commuting intensity by a district effect beyond class and distance; (3) site effects, the 95 work sites differ in size, office-day mix and chance of being seen; (4) growth, new-estate addresses not yet occupied in every outer district; (5) edition-to-edition sampling noise in the product, four independent eight-week windows.

Problems by process: the label hides the commuters seen on fewer than eight days (the operator's product rule); the product stops at the district (the operator's privacy grain); the register refresh leaves duplicate rows and the zone review re-codes a district between editions (the systems' own maintenance); the homes to come have no residents to observe (the calendar).

Breadth: twelve or more files; 69 districts, 95 work sites, 8 bands and 4 editions in the product (63,854 cells), several thousand small areas in the register; deciding which grain of the product carries the evidence (the site, not the district or the town) is part of the work.

## Template check

Chain signature: assembly-reconciliation, missingness-measurement, modeling, forecasting, synthesis, validation (six results, six areas).

Question form: how many ("How many work-hub desks does each bidding town need in the 2028 operating year, and which of them clear the Assembly's 30-desk floor?"); deliverable set csv and xlsx; `voice-check.py task31` exits 0 with every row PASS.

Nearest build: by `guard.py check`, task32 (driver similarity 0.10); by `skeleton.py check`, task32 v1 at severity none. No build on file shares this chain of areas with this answer shape; task26 shares the weight and has another shape and chain.

## Frontier check

Precedents: R2 is lost on L57 (a threshold cut on the recording condition in place of a fitted model), L56 (a recording effect seen in the run's own table and kept as a sensitivity) and L53 (the unlabelled majority seen and not estimated); R3 on N21 (a quantity no record places spread in proportion to what is counted) and N27 (a second record at another grain set aside because it lacks the unit's identity); R4 and R5 inherit both; R6 on L56. R1 is Right in the careful column.

Shallow path checks: R2's hurried route passes its own checks: the bands add back to every edition's total, the four editions agree with each other, and a hold-out of districts predicts the others' band shares. The check of another kind is the band shape site by site against what an office-day mix with one chance of being seen can produce (F1: 0.87 for the face value, 0.29 for one pooled chance, 0.007 for the golden), which needs the product at the work-site grain. R3's hurried route passes the check that the placed commuters add back to each district and that address counts match the register. The check of another kind is across districts: commuters per weighted address against the class shares (F2: 0.92 for address counts, 0.81 for census residents, 0.006 for the golden), which needs the register by class beside the product by district. R5's rigorous route reproduces Rathmulkeen's figure inside the band (24.67) by two cancelling errors, so agreement on one town confirms nothing.

Assumption made false: a run lists "days seen approximate days attended" and "commuters are spread like addresses (or residents) within a district". The world's process makes both false across every unit: the network registers an attended day with a chance of 0.82 to 0.954 by site type, which with a label at eight days in eight weeks hides most one-day commuters; and commuter housing is built as estates and by junctions, at 7 and 3.5 times the per-address intensity of other addresses. The first is tested by the product's own band shares by site, the second by the register's class counts across 55 districts.

Forcing: the line is 30 desks on the unrounded estimate. The golden family's nearest approaches are Clonarra 26.73 plus 0.796 (2.47 under), Rathmulkeen 26.07 plus 1.14 (2.79 under) and Dunaveel 33.77 less 0.903 (2.87 over). The shortcuts sit across the line: Dunaveel 18.89 on the reflex route, 18.52 direct, 27.45 rigorous and 13.92 on the cut-off; Clonarra 35.85, 35.72 and 43.09. Each fitted input moved by its spread holds the call: the chance of being seen moved by 0.012 either way gives Dunaveel 32.7 to 34.6 and Clonarra 26.2 to 27.1; the new-estate weight moved by 20 per cent gives Clonarra 25.6 to 28.0 and Rathmulkeen 24.8 to 27.2; the junction weight moved by 20 per cent gives Dunaveel 33.6 to 34.0. All six perturbations file (1, 0, 0, 1, 1, 0, 0).

Noun swap: the nearest by `skeleton.py check` is task32 v1 (theft norms for police posts, a set over a filed line), severity none. Swapping its nouns in carries the decision form (a set over a filed line), two lesson keys (a latent structure estimated, a pool apportioned by a varying mix), two moves and half the file roles; it does not carry the mechanisms (a days-seen label with a site-specific chance of being seen; address-class intensities and a change of spatial unit), the third lesson (a labelling algorithm inverted), the answer's figures (desks per town at two dates) or the detection by a band shape. Against the client's library the screen reads severity none on every task.

Closed strategies: the call turns on a latent office-day mix behind a thresholded days-seen record (`latent_structure_estimation`, open; `record_algorithm_inversion`, open) and on a district total placed by fitted class intensities (`unlabelled_pool_apportioned_by_varying_mix`, open); `skeleton.py closed task31` reads 0 of 3 lessons closed. S1's nearest card is "some groups are recorded far less completely than others" (the fix already used: each group's completeness estimated from an independent source and grossed up). What S1 estimates beyond it: no independent source ships, so nothing hands over a completeness share; the chance of being seen is fitted jointly with a five-class latent mix from the shape of eight bands, site by site, under truncation at the label; and the correction is not a gross-up of a count, because the same chance moves every labelled commuter between bands and the estimand weights each class by its days away. The coded gross-up (the lowest band over the pooled chance to the eighth power) files a wrong call and a component of 982. Its second neighbour, "values at a measurement limit are bounds", does not apply: devices under the label are absent from the record, not flagged at a limit. S2's nearest cards are "a crude gap is just composition" (the fix: standardise to one composition) and the margin card's proportional scaling. What S2 estimates beyond them: no record gives a rate by class to standardise with; the per-address intensities are fitted across 55 districts with distance, on district totals that are themselves S1's output, and then applied to a part of a district. One supporting step is near a closed card (young cohorts: the homes to come take the intensity of established homes of their class); the route that leaves it out files the same call (Dunaveel 31.79, Ballyskerry 78.46, Kilteeran 62.89 funded, the other four under 30).

Decisive steps: S1 owns Component 1, 1,269 one-day-a-week eligible commuters in Dunaveel's host district (1,202 to 1,296); the prompt asks for it as "each town's sizing return lines" (the return's line of that name in the guidance's Annex B, in the CSV); its evidence sits in the product's `days_seen_band` by `work_site`; once named, the mixture, the site-level chance, the district step, the weights and the checks are still to do. S2 owns Component 2, 0.311 of the host district's eligible commuters among occupied homes in Clonarra's catchment (0.2985 to 0.3203); asked for by the same return (its catchment-share line, in the CSV); its evidence sits in the register's `area_class` by small area against the districts' commuters; once named, the fit across districts, the catchment's shares and the homes to come are still to do. Independence, from the lattice: both made, 1,269 and 0.311, fund Ballyskerry, Dunaveel, Kilteeran; S1 left out alone, 387 and 0.309, Dunaveel refused at 19.7; S2 left out alone, 1,269 and 0.462, Clonarra funded at 39.2; both left out, 387 and 0.462, Clonarra funded at 35.85 and Dunaveel refused at 18.89.

Run routes: generous (the weakest site type's chance of being seen applied to every site, every commuter placed in the new estates): funds Carrigmoy at 33.33, Rathmulkeen at 76.03 and Tullynure at 40.35, all over the line, call (1, 1, 0, 1, 1, 1, 1); earns 9 and 7. Calibrated: none, because no shipped record observes the eligible commuters of any town, district or site. Hedge (both signals noticed and kept as sensitivities, the face value central): funds Clonarra at 35.85 (over) and refuses Dunaveel at 18.89 (under), call (1, 0, 1, 0, 1, 0, 0); earns 9 and 7. Cut-off (the lowest band set aside as too thin to read, commuters placed only in new-estate and junction addresses): refuses Dunaveel at 13.92 (under), call (1, 0, 0, 0, 1, 0, 0); earns 9 and 7. The misses fall on both sides of the floor.

Validation handles: file by file against S1's parameters (each site's chance of being seen, the office-day mix) and S2's (the per-address intensities). The product: fits S1's parameters from its own band shapes and scores them against nothing; holds nothing below the district for S2. The subscriber share table: neither. The work-site table (type, district): neither; it groups sites. The address register: nothing for S1; with the product's district totals it is where S2's intensities are fitted, and nothing scores them. The catchment lists and applications: neither (no desk or commuter claim). The district reference and distance table: neither. The census small-area table: residents and households only, no economic status and no workplace, so it scores neither and cannot give the commuters under the label by subtraction. The guidance and the technical note: definitions only, no rate. The two distractors: neither. No file observes a town's target; no referee ships, so no calibrated route exists to price.

Forward window: the figure is for the 2028 operating year, and the 2026 record's own level is not it: the register holds 12,650 addresses region-wide that nobody lived in during 2026, 303 of them in Dunaveel's catchment, 622 in Ballyskerry's and 621 in Kilteeran's, all in new estates, which carry seven times the per-address intensity of other addresses. The route that reads the record's own level files Dunaveel 31.79, Ballyskerry 78.46 and Kilteeran 62.89 against the golden's 33.77, 82.58 and 66.4; the face-value record files 18.52, 58.29 and 42.74.

Hardening: each decisive step stays hard once its mechanism is known. S1 is a joint fit of two competing explanations of a thin lowest band (few one-day commuters, or a low chance of being seen), identified only by the shape of all eight bands, with heterogeneity at the site and thin district cells that need the pooled mix as a start; its coded one-step fix misses the call and the component (982). S2 is a mix projection fitted across 55 clustered districts on totals that are themselves estimates; its coded one-step fix lands the call and misses the component (0.241) and two towns' desks. The organisation's rules (the eligible commuter, the away share, the homes that count, the floor, the return's lines) are stated plainly in the guidance; no rule is left unstated and no town, pair or band was removed from around a cutoff. The cut pack has to pass `construction_tells.py`.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | eligible commuter | with or without five-day commuters; with or without people who never attend | lives in the catchment in the operating year, workplace 40 km or more away, one to four office days in a typical week | the guidance, section 2.1, filed sentence |
| SF2 | office days in a typical week | days seen divided by eight; the whole-number weekly pattern | the whole number of weekdays (one to five) a person attends the workplace in a typical week | the guidance, section 2.2, filed sentence; the technical note defines days seen as days observed, not days attended |
| SF3 | away from the workplace on an average weekday | the busiest weekday; the average weekday | five minus office days, over five | the guidance, section 2.3, filed sentence |
| SF4 | desks and the floor | rounded up before the comparison; unrounded | 0.04 desks per eligible commuter away; 30 or more on the unrounded estimate is funded | the guidance, sections 3.1 and 3.2, filed sentences |
| SF5 | the operating-year catchment | the small areas listed in the application, occupied homes only; with the homes due for first occupation before the operating year | occupied addresses plus addresses the register marks as due before 2028, in the listed small areas whatever their district | the guidance, section 2.4, filed sentence |
| SF6 | the records year | the latest edition; the four editions | every 2026 edition with equal weight | the guidance, section 2.5, filed sentence |
| SF7 | persons from devices | devices as counted; devices over the subscriber share | devices over the home district's subscriber share | the technical note's expansion paragraph; same call either way (every route uses it) |
| SF8 | the chance of being seen | one per site; one per site type; half-way between | one per site | same call under the per-type and half-way variants of the battery; one chance for the whole product is ruled out by F1 (0.29 against 0.007) |
| SF9 | the district step of the mixture | by site type; pooled across site types; thin districts leaned on the outer districts' mix | by site type | same call under the leaned variants of the battery; pooled across site types is ruled out by F3 (0.053 against 0.000; index 0.0687 against 0.0139) |
| SF10 | the placing fit's conventions | weighted log, Poisson or unweighted log loss; no, a linear or a quadratic distance term; a grid step of 0.1, 0.25 or 0.5; the seven host districts in or out; fitted on eligible or on all long-distance commuters | weighted log loss, linear distance, step 0.25, hosts in, eligible commuters | same call under every placing variant of the battery and the nine combinations |
| SF11 | the placing weight | address counts; census working-age residents; fitted class intensities | fitted class intensities | F2 rules out address counts (0.92) and census residents (0.81) against 0.006 |
| SF12 | districts in the placing fit | all 69; the 55 at 40 km or more from the city's sites | the 55 | the guidance, section 2.1: a district within 40 km holds no eligible commuter, so it says nothing on eligible commuters per address |
| SF13 | the homes to come | left out; at the address-count rate; at their own class's intensity | at the new-estate intensity, the class the register gives them | the guidance, section 2.4 (they are in); the register's `area_class`; the address-count rate is ruled out with SF11 |
| SF14 | a catchment that crosses a district boundary | the host district only; each district's part | each listed small area takes its own district's commuters by the same weights | the guidance, section 2.4, filed sentence |
| SF15 | the return's one-day line | the catchment; the host district; occupied homes or all | one-day-a-week eligible commuters living in the host district in the records year | the guidance, Annex B, line definition |
| SF16 | the return's catchment-share line | of addresses; of eligible commuters; with or without the homes to come | the catchment's small areas inside the host district as a share of that district's eligible commuters, among homes occupied in the records year | the guidance, Annex B, line definition |
| SF17 | the label and the bands | eight days in any eight weeks; the edition's own window | seen at the same site on 8 or more of the edition's 40 weekdays; bands 8 to 11, 12 to 15, up to 36 to 40 | the technical note, filed definitions |
| SF18 | 40 km | straight line; road distance | the filed road distance from the home district to the work site | the guidance, section 2.1, names the filed road distance table; no other distance ships |

## Pinning list

Every constant the golden's estimator uses that the world also holds, with its home.

| Constant | Golden value | Home |
|---|---|---|
| desks per eligible commuter away on an average weekday | 0.04 | `twh_g3_sizing_guidance.pdf`, section 3.1 |
| the funding floor | 30 desks, unrounded | `twh_g3_sizing_guidance.pdf`, section 3.2 |
| eligibility (workplace distance, office days) | 40 km or more; one to four | `twh_g3_sizing_guidance.pdf`, section 2.1 |
| the away share of a commuter with k office days | (5 - k) / 5 | `twh_g3_sizing_guidance.pdf`, section 2.3 |
| the operating year and the homes that count | 2028; occupied plus due before 2028 | `twh_g3_sizing_guidance.pdf`, section 2.4, and `corran_address_register_2026.csv` |
| the editions used and their weight | four, equal | `twh_g3_sizing_guidance.pdf`, section 2.5 |
| the label, the window and the bands | 8 days of 40 weekdays; eight bands | `tallis_regular_journeys_technical_note.pdf` |
| the subscriber share by home district | three decimals, 69 districts | `tallis_subscriber_share_2026.csv` |
| each district's road distance from the city | one decimal, 69 districts | `district_reference.csv` |
| each site's chance of being seen | fitted: 0.954, 0.82 and 0.906 on average by site type | measured from `tallis_regular_journeys_2026.csv`; spread across the per-site, per-type and half-way rules: Component 1 at 1,269 to 1,280 |
| the per-address intensities by class | fitted: 7, 3.5, 1 | measured from `corran_address_register_2026.csv` and the product; spread across the placing variants: Component 2 at 0.302 to 0.317 |
| the search grids (the chance of being seen from 0.70 to 0.985 by 0.0025; the weights from 1 to 14 and 0.5 to 8 by 0.25) | as stated | an estimator convention with a measured spread: steps of 0.1 and 0.5 move Component 2 between 0.311 and 0.312 and no call |
| the mean subscriber share used to weight the likelihood in devices | the mean of the filed shares | measured from `tallis_subscriber_share_2026.csv` |

Variant battery: 22 variants of the golden's conventions were run in core.py (the chance of being seen per site, per type and half-way; 60 or 300 iterations; thin districts leaned on the outer districts' mix at two strengths; three losses, three distance terms, three grid steps, hosts in or out and two fitting populations for the placing; nine combinations) and every variant files one call, with every graded figure's band holding all of them.

## Closure table

| Axis | Dimension | Closure |
|---|---|---|
| 1 | Population | eligible commuters as the guidance's section 2.1 files them, including the residents of homes not yet occupied (section 2.4); the unobserved members are stated in the guidance |
| 2 | Unit of account | the person in employment; devices become persons by the filed subscriber share; desks are per town |
| 3 | Attribution window | the 2026 records year, four editions of eight weeks each, used with equal weight (section 2.5); no edition straddles the year |
| 4 | As-of dating | the register as extracted at the end of 2026; an address is occupied or due as the extract states |
| 5 | Version basis | the re-sent block of the product is the same counts delivered twice; the later delivery is kept and carries the same values |
| 6 | Denominator | the catchment share is over the host district's eligible commuters among occupied homes (Annex B); the subscriber share is over the district's residents as the operator files it |
| 7 | Weighting | editions equal; classes by fitted intensity; same call across the battery's weightings |
| 8 | Window length | eight weeks, 40 weekdays, filed in the technical note; nothing else is measured over a window |
| 9 | Boundary inclusivity | 8 days or more is labelled; 40 km or more is eligible; 30 desks or more is funded; no town, pair or band sits on an edge (nearest town 2.47 desks from the floor across the family) |
| 10 | Rounding path | nothing is rounded before the comparison with the floor (section 3.2); the answer blocks state each figure's precision |
| 11 | Tie-break | none needed: no two towns compete and no figure equals the floor |
| 12 | Maturity and censoring | the label truncates at eight days and the estimator models it; the homes to come are in by section 2.4 |
| 13 | Order of operations | persons from devices, the mix by district, eligible commuters, the catchment share, the homes to come, desks; the two estimates commute up to the district totals the placing is fitted on, and both orders were run in the battery (placing fitted on eligible or on all long-distance commuters) |
| 14 | Row order | no step depends on file order; sums and likelihoods only |
| 15 | Duplicate resolution | exact duplicate rows in the product and the register carry identical values; one copy is kept |
| 16 | Identity normalisation | district, site and small-area codes through the district reference and the operator's zone crosswalk; every code resolves |
| 17 | Netting against gross | desks are gross demand; the guidance nets nothing (no existing workspace is deducted) |
| 18 | Dimensional units | devices, persons, addresses, desks, kilometres; each column states its unit |
| 19 | Code and status semantics | `area_class` and the occupation status are defined in the planning authority's classification note; `site_type` in the work-site table |
| 20 | Integerisation | none: desks are compared and reported unrounded; whether to commission whole desks is outside the task |
| 21 | Clause scope | the guidance applies to this round's seven applications; Annex B applies to the return |
| 22 | Forward window contents | the 2028 catchment is the listed small areas with the register's occupied and due addresses; the register ships |

## Literal reader

A reader who executes the shipped sentences word for word reaches the WHAT of every result and none of the HOW. The guidance's sections 2.1 to 2.5 give the eligible commuter, the office days, the away share, the 2028 catchment with its homes to come and the four editions; sections 3.1 and 3.2 give 0.04 desks and the unrounded 30-desk floor; Annex B gives the return's seven lines. The technical note gives the label, the window, the bands and the expansion by subscriber share. Executed literally with the bands taken as office days and commuters spread by address count, those sentences produce the reflex route (Clonarra 35.85, Dunaveel 18.89), which is consistent with every sentence and wrong; no sentence says how days seen become office days or how a district's commuters are placed.

## Prompt contract

A rewrite keeps: the question (desks each bidding town needs in the 2028 operating year, and which clear the Assembly's 30-desk floor); that demand is estimated from the 2026 records; the spreadsheet with the funding call and a desks-by-town chart first, each town's need on today's occupied homes alone, and town-level backup; the town-level CSV of each town's sizing return lines for the grants register. It never adds: the number of towns, a method, a model, a correction or a comparison, any word on how the operator's product counts or what it misses, any word on where commuters live, a file name, a rounding rule, a role or a name.

## Build brief

World: Lough Corran Regional Assembly runs the Town Work Hubs Fund. Seven commuter towns around the city of Corranmore (Dunaveel, Rathmulkeen, Clonarra, Tullynure, Ballyskerry, Carrigmoy, Kilteeran) have applied for a hub to open in the 2028 operating year; the round is decided in 2027 on the 2026 records. The guidance (TWH-G3) sizes a hub at 0.04 desks per eligible commuter away from the workplace on an average weekday and funds 30 desks or more. `generator/core.py` is the world: `build_world()` returns every array the files are written from (69 districts of which 55 are outer, 95 work sites of which 40 are in the city as 14 city-core, 14 business-park and 12 technology-campus sites and 55 are town sites, 269 address blocks, the product's device counts `dev_ed[edition, district, site, band]`, the subscriber shares `s_share`, the filed distances `Df`). The build's generator imports it, writes the files from those arrays and never re-draws or re-scales anything.

Frozen: the seed (31071) and every constant at the top of core.py; the `HOSTS` table; the golden estimator (`run(W)`: `s1` with the per-site chance of being seen, 300 iterations, the district step by site type; `s2_fit` with the weighted log loss, the linear distance term, step 0.25, the hosts in, fitted on eligible commuters; `omega`); the 22 variants; the routes (`face`, `addr`, `addr0`, `pool`, `pop`, `over`, `newonly`, `cut`, `onefact`); the three checks in `falsify`; every figure, band and rubric price in `## Stump core`. The build's `effort.py` inputs come from the same functions run on arrays re-read from the cut pack, and they must reproduce core.py's printed figures to the printed rounding. Anything that would move one goes back to the architect.

Files: every file below is written from core.py's arrays; after the Layer 1 mess is cleaned the arrays re-read from the pack equal core.py's exactly (assert it).
- `tallis_regular_journeys_2026.csv` (Tallis Mobile's annual delivery of the four 2026 editions of its Regular Journeys product; the spine, 63,854 cells with devices before the duplicated block): edition, home district (the operator's zone code), work site, days-seen band, devices (whole numbers, from `dev_ed`; only cells with devices are listed). Mess its process leaves: the band label written two ways across editions, one district re-coded from the second edition (the crosswalk is in the district reference), work-site names spelled two ways, one block of rows delivered twice with identical values. It must not carry: any cell below the label, a total device base, a column of signal or coverage quality, suppressed or rounded counts.
- `tallis_subscriber_share_2026.csv`: home district, subscriber share to three decimals (`s_share`), 69 rows.
- `tallis_regular_journeys_technical_note.pdf` (signed by Pearce Paten): field definitions only. Days seen is the number of the edition's 40 weekdays on which the device was observed at the work site in working hours; a device is listed when it was observed at the same site on 8 or more of them; the eight bands; each edition's eight-week window (four windows inside 2026, none over a public-holiday fortnight); persons are devices over the home district's subscriber share; counts are released unsuppressed under the Assembly's agreement.
- `tallis_work_sites.csv`: work site, name, site type (city core, business park, technology campus, town centre), district; 95 rows.
- `corran_address_register_2026.csv` (the planning authority's register, kept by Robyn McEnry; the second large messy CSV, several thousand rows): one row per small area with its district, `area_class` (new estate, junction, other), addresses occupied at the end of 2026 and addresses due for first occupation before 2028. The build splits each of core.py's 269 blocks into small areas of one class and one catchment status; the sums by district, class, catchment town and occupied or due equal the block arrays (`bz`, `bc`, `ba`, `bm`, `bo`) exactly. Due addresses sit in new-estate small areas only. Mess: codes with and without leading zeros, duplicate rows from the quarterly refresh.
- a short classification note from the planning authority defining `area_class` and the occupation status (fields only, no word on who lives where).
- `district_reference.csv`: district, name, the operator's zone codes (both, for the re-coded district), road distance from Corranmore to one decimal (`Df`); and a home-district to work-site road distance table for every pair with devices, in which each outer district is 40 km or more from every city site, each inner district is under 40 km from every city site, each town site lies in its own district, and pairs approach the cutoff from both sides as the geography gives them. Only road distance ships.
- the seven applications (one workbook or seven short forms): the town, the hub's site, the host district and the small areas of its 15-minute catchment (`bm`; three catchments take a slice of a neighbouring district). No desk figure, no commuter count, no claim about demand.
- `twh_g3_sizing_guidance.pdf`: sections 2.1 to 2.5, 3.1, 3.2 and Annex B exactly as the fork table and the pinning list cite them. Annex B defines the sizing return, one line per town: town, host district, one-day-a-week eligible commuters of the host district (records year), catchment share of the host district's eligible commuters among homes occupied in the records year, desks in the operating year, desks on occupied homes alone, funded (yes or no). It states what each line is and never how to estimate it.
- a census small-area table: working-age residents and households by small area, built so that residents per occupied address pooled over the outer districts stand at 1.30 (new estate), 1.05 (junction) and 1.00 (other) to two decimals (the rigorous route's weights are measured from it; assert it). No economic status, no workplace, no travel-to-work field.
- two or more distractors that look relevant and are never used or labelled (for instance bus and rail boardings by stop and month, and commercial vacancy and rents by town). They carry no commuter count, no office-day pattern, no coverage quality and no rate by area class.

Never filed: a numeric chance of being seen, detection, capture or coverage rate for any site, site type or the network; a sentence that the chance differs by site or site type; any statement of how far the bands sit below days attended, or that one-day commuters are mostly unlabelled; any count of devices or people below the label, any total device base, any count of people in employment by district or small area (it would give the commuters under the label by subtraction); a frequency survey, travel diary, employer attendance or badge data; census place-of-work or commuting flows at any grain; any commuting figure below the district; pilot-hub bookings or take-up; a commuting rate or share by area class in any document; a desk or demand claim in an application; the words mixture, truncated, binomial, deconvolution, dasymetric, intensity or weights by class in any shipped file; a file, sheet or column name that names either problem (undercount, hidden, detection, placing).

Goldens: `work_hub_sizing_2028.xlsx`, first sheet the funding call (fund Ballyskerry, Dunaveel and Kilteeran; not Clonarra, Rathmulkeen, Tullynure or Carrigmoy) with the desks-by-town chart against the floor; then desks by town in 2028 and on occupied homes alone (the fourteen ask figures); the town-level backup (each town's host and neighbouring district commuters by office days, catchment shares, homes to come); the fitted chance of being seen by site and the fitted class intensities; the three checks with every rejected route's values; the routes sheet (reflex, direct, rigorous, each stump lost alone, both one-step fixes). `hub_sizing_return_2028.csv`, one row per town with Annex B's seven lines (the other six towns' one-day and share lines come from the same `s1` and `omega` calls as the two components). The answer blocks state exactly the sixteen figures of core.py's `figures`: Component 1 (1,269; 1,202 to 1,296), Component 2 (0.311; 0.2985 to 0.3203), Ask 1 (the seven 2028 desk figures with the funded set) and Ask 2 (the seven occupied-homes figures), each with its band from `## Stump core`. No other figure of the return, no count, no total and no check value is stated outside the Step-by-Step.

Free: the districts', sites' and small areas' names and codes; how many small areas each block is split into; the distractors; the Layer 1 texture within the kinds listed; the documents' genre and layout; the workbook's design; people beyond the four named, from `guard.py names`.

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
