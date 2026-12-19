# task22: does the post-trip reconditioning clause of MS-TX-07 stand for 2027/28, and where do the seven replacement units go (Waitaki-Canterbury Grid Lines)

Rebuild on the client's review of 2026-12-19 (portal 18327116, Duplicate failed on the setting and the recipe). The
solving path was cleared by the send-back review (design mode) on 2026-12-19 with one condition carried into the
core: step 1's graded figures are the process truth, and the method has to land inside that band at a few dozen
trips a year. Every figure below is printed by `generator/core.py` (seed 22340, naming draw 6; about two and a half
minutes). The old architecture's `generator/` files other than `core.py` are residue for the build to replace.

## Draw

Analysis type: ETL (the client's Data Wrangling and Pipeline Build): three systems that describe the same bays under
  three keys are brought to one bay record before anything is decided.
Answer shape: ranked-list-cap (the seven units placed at named bays, with the finding on the clause).
Weight: investigation (the deciding facts are found, linked and counted across the company's own systems; one
  quantity is modelled).
Data-native sentence: a bay that trips on winding temperature is one physical unit to the maintenance system, a point
  name that has meant other units at other times to SCADA, and a string of breaker operations and feeder tickets to
  the control room, so whether its repeat trips come from the weeks it waits for the oil rig or from the unit itself,
  whether it is loaded within its rating, and how much supply its trips cost are each held by a different system
  under a different key.
People: one staff roster from `guard.py names` (New Zealand), used in every work order, ticket and notice: Shaun
  Weston, Angela Procter, Levi Miller, Mila Fowler, Neil Fenton, Sarah Caldwell, Sandra Blake, Aaron Horn, Jacob Guy,
  Cheryl Parker.
Written document: kept beside the workbook because the standard's review clause calls for a review record filed
  against the controlled document; no meeting decides it, so the prompt names no forum.

Candidates sketched on the same records (the lesson allocation from the coordinating thread fixed which insufficient
analysis each step may defeat):

| Candidate | Steps and kinds | Decision form | Verdict |
|---|---|---|---|
| A | estimate (repeat trips: waiting state against the bay itself), link (which load history belongs to which unit across reissued and renumbered point names, for peak against rating), count (supply each trip cost under the filed interruption definition) | the yearly review of the standard's post-trip clause (stands or not for 2027/28) plus the seven bays that get the units | kept: three kinds, one modelled step, every step on its own system, the call in the decision's own unit |
| B | estimate (as A), compare (two reconditioning methods by later trip rate), decide (install order under supplier delivery slots) | bay list plus a method choice | killed: the method comparison is which bays were given which treatment and a before-and-after around each job (another draw in flight owns that lesson); no linkage step |
| C | link (as A), count (as A), decide (crew calendar packing under delivery slots), with the recurrence split only reported | install calendar | killed: drops the work the review says must decide (state against fragility), and a calendar packed to a stated norm is a procedure, so one hard step short |
| D (before the allocation) | link through settlement revision cycles and transfer-inflated peaks | as A | killed 2026-12-19: late revisions, vintages and a record that could not see part of a period belong to another draw in flight |

Profile: `each` (each hard step's short route alone moves the call). Level: core.py prints 5 (three hard steps of
three kinds); the card claims 4, because a level-continuity match is a valid second route on step 2 (see `## Little
room`).

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| bay_217 | 0 | 1.308 | 3.43 | -5.03 | -5.03 | -0.5108 | S3 |
| clause | 0 | -45.57 | 13.8 | -1.538e+04 | -1.538e+04 | -33.95 | S1 |
| list | 0 | 0.5 | 0 | -1.5 | -1.5 | -1.5 | S2 |

| Run route | Call | bay_217 | clause | list |
|---|---|---|---|---|
| cutoff | wrong | 0.02929 | -1.559e+04 | -0.5 |
| generous | wrong | 6.784 | -15.99 | -0.5 |
| hedge | wrong | -5.03 | -1.538e+04 | -1.5 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_share_of_waiting_trips_owed_to_the_wait | 1 | 0.5749 | 0.5181 to 0.598 | moves | - | - | lost |
| F2_trips_the_clause_prevents | 1 | 12.93 | 10.42 to 13.72 | moves | - | - | lost |
| F3_peak_over_rating_bay_199 | 2 | 0.8927 | 0.8927 to 0.8927 | - | moves | - | lost |
| F4_peak_over_rating_bay_167 | 2 | 0.9933 | 0.9933 to 0.9933 | - | moves | - | lost |
| F5_supply_lost_per_trip | 3 | 7.459 | 7.318 to 7.489 | - | - | moves | lost |
| F6_supply_lost_per_shutdown | 3 | 4.919 | 4.827 to 4.938 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| 1 lost alone | wrong | 58 |
| 2 lost alone | wrong | 59 |
| 3 lost alone | wrong | 63 |
| 1 and 2 lost | wrong | 32 |
| 1 and 3 lost | wrong | 36 |
| 2 and 3 lost | wrong | 37 |
| S1 fixed alone | wrong | 37 |
| S2 fixed alone | wrong | 36 |
| S3 fixed alone | wrong | 32 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 36 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task22 Waitaki-Canterbury Grid Lines: the post-trip reconditioning clause for 2027/28 and the seven replacement units
```

The members: `clause` is the review margin in MWh (the supply the clause prevents less the supply its shutdowns
interrupt; positive stands); `list` is how many of the golden's seven bays a route lists, less 6.5; `bay_217` is that
bay's expected MWh over the list's cut. The world: 175 zone substations and 273 bays; 349 thermal trips on the record
(46.0 a year), 155 of them while a bay awaited the rig; 219 reconditioning jobs started (28.9 a year). The call, golden
and process truth alike: the clause does not stand (golden: prevents 96.4 MWh, its shutdowns interrupt 142.0 MWh,
margin -45.6; truth: 98.9 against 143.9, margin -45.0) and the units go to bays 164, 175, 198, 199, 201, 210 and 217.

The gate the review set on step 1, as core.py asserts it: the process truth is the share of waiting-window trips that
do not happen when the world is re-run with oil degradation off (0.5871, equal to the trip-by-trip counterfactual) and
the trips the clause prevents over 147 forward replicates (13.259, standard error 0.546). The method's figures on the
records are 0.5749 and 12.929 (probit, normal bay effect); the dynamic random-effects logit gives 0.5847 and 12.331.
core.py fails unless the truth sits inside both bands built from the fourteen rebuilds (share 0.5181 to 0.5980,
prevented 10.421 to 13.723), the golden is within 0.03 and a tenth of the truth (it is within 0.012 and 2.5 per cent),
every rebuild is within 0.06 and a fifth (the worst is 0.056 and 17.3 per cent, the rebuild with summer terms), none
of the pooled, all-owed and no-effect readings has a share within 0.15 of the truth, and the record holds 25 to 60
trips a year (46.0). The figure is not
redefined to the method anywhere.

Unobserved part: the decision's quantity is supply lost over the 2027/28 summer, fleet wide with and without the clause and bay by bay; three parts of it sit in no record: how many of the trips taken while a bay waited would have happened anyway (what makes one bay trip more than another is in no file), which unit a load line belonged to on a given day (the feed carries the control system's point and never the equipment number, and no table lists a point's holders over time), and which feeders were off and for how long at each trip (the ticket holds one administrative duration for the site).
Instruments: the work orders see every thermal trip and every day a bay waited, by equipment number, and are blind to why a bay trips (read raw: 155 of 349 trips fall in waiting windows and a pooled model owes 0.8404 of them to the wait); the load feed sees a daily peak by point and is blind to who held the point (read raw through today's name: bay 199 at 1.2252 of its rating and bay 167 at 6.0095); the sequence of events sees each breaker operate to the second by point and holds no equipment number; the outage tickets see the load at the event and when the ticket was closed and are blind to supply coming back in stages (read raw: 42.752 MWh a trip and 567.874 MWh a shutdown).
Referee: the falsification check is the trips per bay in a summer among bays that tripped the summer before and were restored before this one (154 bay-summers; it does not cover the 2027/28 window): the records give 1.039, the golden implies 1.070 (off by 0.031), the pooled model 0.685 (off by 0.354) and the pooled model with unit attributes 0.733 (off by 0.306); read raw it is a repeat rate and files nothing about the clause.
Strongest standard route: a pooled trip model with every recorded attribute, the crosswalk join kept only after each station's last dated change, and the ticket's load until the last feeder is back; it files a margin of -33.95 MWh on `clause` (the right side, helped by an overstated shutdown figure), -1.5 on `list` (bays 167, 198, 217 and 238 wrongly in or out) and -0.5108 on `bay_217`; the repeat-rate check refutes its trip model (0.733 against 1.039), the incomer breaker events that tie a point to a unit before the last change refute the cut history, and feeder breakers closing minutes apart in the sequence of events refute the last-feeder count.
Said out loud: S1, bays differ permanently in how easily they trip, and the bays that trip most supply most of the weeks spent waiting for the rig, so a trip rate pooled over bays hands their own fragility to the wait (still left: build the waiting state from work order dates, put the weather in at the day the trips happen on, carry a bay effect, handle bays already waiting when the archive opens, then project both arms through the rig's queue); S2, the load feed is keyed by control-system point, and a point has belonged to different units at different times, so today's name joined to the register gives some units another unit's history (still left: date each station's changes from the work orders and notices, tie each stretch's points to units by events both systems saw, leave out stretches with no event, rebuild the summer peaks); S3, the outage ticket stays open until the unit is back and signed off, while supply comes back feeder by feeder, often within the minute, so the ticket's load times its duration is not the supply lost (still left: pair each trip and shutdown with its feeder breaker events, time each feeder's own loss, apply the one-minute line feeder by feeder, do the same for planned shutdowns).
Worth: S1 is worth 80 MWh on `clause` against a family spread of 13.8 (5.8 times), with bands of 0.5181 to 0.598 on the share and 10.42 to 13.72 on the prevented trips; S2 is worth one list place on `list` against a family spread of 0 (the twelve rebuilds of the event link agree on every candidate's peak), with its two figures exact and graded on the 3 per cent floor; S3 is worth 14.9 MWh on `bay_217` against a family spread of 3.43 (4.4 times), with bands of 7.318 to 7.489 and 4.827 to 4.938.
Regimes: the trip model's assumption (a bay effect that is constant over the record and a waiting effect common to bays) is checked on the 154 bay-summers of the repeat-rate check and across the four-support-point and summer-term rebuilds, cannot be checked on the 2027/28 summer itself, and loosens most where the completion rate of the queue is taken flat (prevented trips fall to 11.6 and 11.1, inside the band); the event link is checked wherever a stretch has an event both systems saw, cannot be checked on the 28 stretches it leaves out (none moves a candidate's class), and the count is checked against the process's own minutes (7.459 and 4.919); `second stump` for the members the first does not reach.
Sharp: S1, the pooled model is attractive because it is the field's first fit and reproduces the raw contrast, the right route commits to a constant bay effect with the repeat-rate check as its evidence, the evidence sits in the work orders at the bay-day grain, the correction differs by bay (expected trips a summer from 0.46 to 4.4 across candidates), and it owns F1 and F2; S2, the exact-key join is attractive because every live name attaches, the right route commits to events both systems saw, the evidence sits in the sequence of events and work orders at the minute, the correction lands on some bays and not others (one candidate ruled out in error, one let in when history is cut), and it owns F3 and F4; S3, the outage system's own energy figure is attractive because the system computed it, the right route commits to the filed one-minute definition feeder by feeder, the evidence sits in the feeder breaker events, the correction runs from nothing at a quick changeover to hours at a site with no tie, and it owns F5 and F6.
Earns: on the v6 rubric one hard step lost alone earns 58, 59 or 63 (steps 1, 2, 3); any two lost earn 32 (1 and 2), 36 (1 and 3) or 37 (2 and 3); the reflex route earns 10; the rigorous standard route 10; the run routes 36 (generous), 10 (hedge) and 10 (cut-off), with no calibrated route because no file observes a trip that would not have happened, a unit's own load history or a feeder's interrupted minutes.

## Little room

What did not hold or holds narrowly, printed by core.py and handed to the build as it is.

- The link does not survive a match on value and time. With steps 1 and 3 done the careful way, following each load
  line across each dated change by its level lands the list and both of step 2's figures at 15 of its 16 settings
  (tolerance 0.05, 0.1, 0.2 or none; 7 or 21 days; fleet-adjusted or not; it fails only at 0.05, 7 days, adjusted).
  Step 2 is hard against the exact-key join and against cutting history at the last dated change, and the continuity
  match is a valid second route, priced as the generous run route (36).
- Step 1's method is a recorded reflex once a panel exists: the run on the old pack fitted a dynamic random-effects
  logit unprompted on a ready-made panel (R232). Here the panel, the waiting state and the bay record have to be built
  from work orders first. A run that does so and repeats that fit lands step 1 and then needs steps 2 and 3 lost to
  stay under the bar (37).
- A within-bay comparison (bay dummies) files 0.4994 and 14.688: it keeps F1 on the widened zone, loses F2, files the
  right verdict (margin -32.4) and misses the call only by listing bay 238 (4.66 MWh) over bay 164 (4.25). The
  over-corrected reading (no waiting effect) also files the right verdict and misses on the same pair (6.12 over
  5.98).
- Step 3's one-step fix (the ticket's load until the last feeder is back) files 11.369 and 9.871, outside both bands,
  but lands the whole call.
- The reflex route files the right verdict by accident (the outage system's shutdown figure is so large that no
  prevented supply outweighs it); it misses the call on the list.
- The nearest deciding bay to the capacity line is bay 188 at 0.9815 of rating (1.18 per cent from the line); the
  history-cut figure for bay 167 is 3.65 per cent off the golden, just past the 3 per cent floor.
- The world was chosen. Over 24 seeds the method's share runs 0.014 below the truth on average with a spread of 0.063,
  and its prevented trips at 0.90 of the truth with a spread of 0.13; 5 of the 24 worlds sit within 0.04 and a tenth.
  Seed 22340 is one of them; the gate above holds in this world and is not a property of every world.

## Solving path

Reviewer paragraph: A lines company has a maintenance standard that takes every 33/11 kV bay out for oil reconditioning after it trips on winding temperature, and seven replacement transformers on order. The standard is up for its yearly review, and the solver has to say whether the post-trip clause stays in force for 2027/28 and which seven bays get the new units. Three different jobs feed that, all on the one company's records for the same bays. First, the trip and work order history has to be read for how much of the repeat tripping happens because a bay is left waiting for the oil rig and how much because some bays simply trip more whatever is done to them; the clause can only remove the first, and only the second is a reason to replace. This is the only place a model is needed. Second, each unit's load history has to be put back together before its summer peak can be set against its rating, because the load feed is keyed by SCADA point numbers, and those were released at each year's migration batch and reissued to other bays, and the two points of a rebuilt switchboard changed places on the rebuild date, so one name means different units at different times. The 2024 cutover crosswalk only translates old names to new and is no help with that; the unclear stretches are settled from events both systems saw. Third, the supply each trip actually cost has to be rebuilt trip by trip from breaker events and tickets under the company's filed interruption definition, because a loss of under a minute is not an interruption and supply comes back feeder by feeder. The outage system's own figure is the load at the trip times the ticket's duration, and site type does not settle it either, since changeovers fail or run slow and backfeed takes anything from minutes to hours. The call is whether the clause stands and a list of seven bays, read off the bay records. There is no budget, no dollars, no ratio and no choice between programs.

| Step | Work kind | Its own records | Insufficient analysis and its figure | Named method needed |
|---|---|---|---|---|
| Independent step 1 | estimate | maintenance work orders for the power transformers, keyed by equipment number (trip investigations with the event time, reconditioning jobs raised, started and completed), the transformer table of the asset register, daily station weather | the trip rate while a bay waits for the rig set against the rate at other times, pooled over all bays, or a pooled logit on the recorded attributes: 0.8404 of waiting-window trips read as caused by the wait (0.8137 with unit age and site type) where the process's own re-run gives 0.5871, and 23.66 trips prevented a summer where the process gives 13.26, so the review files the clause as standing (margin +34.4 MWh against -45.6) | one: a bay-day trip model with a bay random effect, the weather and the waiting state, and the bays already waiting when the archive opens carried (a dynamic random-effects model with initial conditions), because bays differ permanently in ways no record holds, the work orders date a waiting state, and the archive opens mid-history |
| Independent step 2 | link | the bay load feed (`bay_load_settlement_revisions.jsonl`, keyed by SCADA point), the SCADA sequence-of-events export (same point names), the asset register's transformer table (equipment number and today's point name), the dated rebuild and RTU migration work orders and the commissioning notices | the exact-key join of load lines to equipment number on point name, old numbers first translated through the cutover crosswalk as routine: every live name attaches, so it looks complete, yet a number reissued at a later migration batch brings its earlier holder's load with it and the two bays of a rebuilt board carry each other's history from before the rebuild date; bay 199 reads 1.2252 of its rating where its own history gives 0.8927 and bay 167 reads 6.0095 where its own gives 0.9933, one candidate lands in the wrong class and the list takes bay 238 for bay 199 | none |
| Independent step 3 | count | outage management tickets (by site and feeder), the incomer, feeder and bus-tie breaker events in the sequence-of-events export, the filed interruption recording definitions | the headline: the outage system's own energy figure, the load at the trip times the ticket's open-to-close time, 42.752 MWh a trip and 567.874 MWh a reconditioning shutdown, where rebuilding each event feeder by feeder under the filed definition gives 7.459 and 4.919; and the second short cut, reading the loss off site type (nothing at changeover sites), 4.657 a trip with 0.602 of trips sustained where the records give 0.860; either way the seven units go to the wrong bays (157 and 205 for 199 and 217 on the headline) | none |

Work kinds: link, count, estimate (three distinct, one estimate).

Insufficient analysis defeated: step 1, the pooled repeat-trip rate over bays that differ. Bays that trip often spend the most weeks waiting for the rig, so a pooled rate hands their own fragility to the wait.
Insufficient analysis defeated: step 2, the exact-key join of load history to the asset register on point name. A name released and reissued after a gap, or renumbered at a dated rebuild, means different units at different times, so the join looks complete while it gives some bays another unit's load and leaves others with summers missing.
Insufficient analysis defeated: step 3, the headline outage energy against the filed interruption definition. A loss of under a minute is not an interruption and supply returns feeder by feeder, so the load at the trip times the ticket's duration overstates what a trip cost, and site type does not settle it because changeovers fail and backfeed speed varies.

Data origin: generated locally, nothing downloaded, as one simulation of the company's operation from 1 April 2019 to 31 October 2026 (as-of 2026-11-27, pulls dated November 2026, no record, stamp or sign-off after that day; the review is for the works year from 1 April 2027). Modelled on what a New Zealand lines company actually holds: the Electricity Authority's reconciled grid exit point volumes with their revision cycles, the Commerce Commission's information disclosure wording for interruptions (one minute, planned and unplanned classes), NIWA daily station observations in degrees and metres per second, a SCADA sequence-of-events export, outage management tickets and an asset management system's register and work orders. Calibrated to real magnitudes: 273 bays on 175 zone substations (counts that come out of the build-out), units of 2.5 to 20 MVA, Canterbury and North Otago summer maxima with nor'wester days, a winding temperature trip setting of 125 degrees, 46 thermal trips a year. The process writes the records: station weather drives irrigation and town load; each unit's winding temperature follows from load and ambient through the loading-guide rise; past the trip setting the control room sheds load in time or the relay trips; a trip leaves the oil degraded until the one rig reconditions the bay; units and sites differ permanently in physical traits no record holds; the rig works a queue with leave and overhauls; each year's RTU migration batch releases point numbers that later batches reissue, and a rebuilt board's two points change places on its date; after a trip the bus-tie changeover works, runs slow or fails, and backfeed is switched remotely or by a crew driving out, each leaving breaker events and tickets. Trips, waits, tickets, loads and names all come out of that one run, and one staff roster signs every work order, ticket and notice.
Generated from my formula: no. No trip, wait, load or ticket column is written from a logit, a probit, a hazard ratio or any expression the modelled step fits; a trip is a threshold event of a simulated winding temperature with failed load relief, and the bays' permanent differences are physical traits of each unit and site (cooling condition, enclosure, relay pocket calibration), not an effect written into a trip equation. Step 1's graded figures are the process truth (the share of waiting-window trips that vanish when the same world is re-run with oil degradation off, 0.5871, and the trips the clause prevents in the forward replicates, 13.259), and core.py fails unless the method's figures on the records land inside that band at 46 trips a year across its fourteen rebuilds. The link and count steps have no formula to recover at all: their answers are which unit a load line belongs to and which minutes of lost supply the filed definition counts.
Contest on fit: no. No shipped file, workbook tab or answer block compares model forms on fit, and the old pack's test statistic for the starting state is not carried over. The one modelled step takes its form from how the process works (bays that differ permanently, a waiting state the work orders date, an archive that opens mid-history), and the pooled reading is ruled out by the records alone: among bays that tripped one summer and were restored before the next, the records show 1.039 trips a bay where the pooled model implies 0.685.
Closed recipes: C1 clear, because the steps are a linkage, a count and one modelled step on one company's systems for the same bays, and the call is a finding on one clause with a bay list, with no tier, gate or filed expression to plug results into. C2 clear, because there are no coded units on additive channels against a line and no cleaning opening or three-part close-out. C3 clear, because nothing sets up a model race and no fit comparison is shipped. C4 clear, because the old feeder simultaneity step and the two-stage switching step are gone and the recurrence step that stays is the one the review asked to keep, now feeding a maintenance standard's review and not a benefit-cost figure. C5 clear, because the governing texts are a maintenance standard with its own review clause and a definitions extract, with no charter and no brief that states the decision; the cutover crosswalk is translation only and the load feed's unit follows the feed's own format revision, stated on each line, not the cutover date; no file is declared out of scope anywhere; every record and stamp is on or before 2026-11-27 under one staff roster; point names, grid exit point codes and station numbers follow their real schemes; readings are in degrees and megawatts; counts are odd and come from the process; and nothing shipped carries a label of ours; all five clear.
Setting: the saturated setting is a distribution utility splitting or choosing reliability programs by benefit per dollar; this draw is the yearly review of one maintenance standard's post-trip clause and the placing of seven units already bought, on supply lost in megawatt hours, with no budget, no dollars, no ratio, no figure per crew day and no choice between programs, and it is the question the review itself proposed for this data; clear.
Send-back reviewer: CLEAR on 2026-12-19 (design mode, siblings, re-review); its change 1 (step 1's graded figures are the process truth and the method must land inside that band) is asserted in core.py, and its change 2 (not in one batch with task13, not on one day with task23 or ag_task2) is recorded in `pipeline.json` for the author.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: how much of the repeat tripping the post-trip clause can remove (estimate) | hard | S1 | the share of waiting-window trips owed to the wait (0.5749); the thermal trips the clause prevents across the fleet in summer 2027/28 (12.93); each bay's expected summer trips with reconditioning done on time (trips per summer) | 27 |
| Independent step 2: which load history belongs to which unit, and so which bays are capacity matters (link) | hard | S2 | each candidate bay's highest settled summer peak as a share of its MW rating (graded on bay 199 at 0.8927 and bay 167 at 0.9933); the nine candidates at or above 97 per cent in a recorded summer, which are capacity matters and not eligible for a like-for-like unit | 26 |
| Independent step 3: how much supply each thermal trip and each reconditioning shutdown cost under the filed definition (count) | hard | S3 | supply lost per thermal trip across the fleet (7.459 MWh) and at each candidate bay; supply lost per reconditioning shutdown (4.919 MWh); the share of thermal trips that were interruptions (0.860) | 22 |

S1: the waiting state and the bay's own fragility both show up as repeat trips, and the bays with the most trips supply
most of the waiting days. S2: no key links a load line to a unit across the record; a point is whatever bay held it
that day, and numbers were reissued at later migration batches and swapped at rebuilds. S3: what a trip cost in
supply is not in any one field; the ticket holds an administrative duration and the load at the trip, and whether and
when each feeder came back is in the breaker events.

What each takes once the issue is said out loud. S1: a bay-level term is not enough on its own, because hot spells
put trips at many bays into the same days, so the weather has to be in the model at the grain the trips happen on,
the waiting state has to be built from work order dates and not from a lagged trip flag, the bays already waiting
when the archive opens have to be handled, and the two arms have to be projected through the rig's queue; a level
for every bay in place of a distribution over bays files 0.4994 and 14.688 and still misses the list. No fit
statistic decides between forms; the records do. S2: cutting each unit's history at its station's last dated change
looks safe and files 0.8556 and 0.9570, a wrong class on one candidate and a wrong list (167 for 199), because the
summer that decides sits before the change. The stretches before it are settled by events both systems saw (a
service outage, a trip or a job start the work orders give by equipment number and the event export gives by point
at the same minute); following a line by its level across the change also works at most settings (see `## Little
room`). The cutover crosswalk translates names and settles none of this. S3: ticket times are operator-entered and
close hours after supply is back, so the loss cannot be read off a ticket, and it cannot be read off the site either:
a changeover site loses real supply when the tie fails or runs slow or the sister units cannot carry the section, and
a single-unit site loses little when remote backfeed is quick. Taking the ticket's load until the last feeder is back
files 11.369 and 9.871. Each event's feeders and restoration stages have to be rebuilt from breaker events, wind-fault
tickets raised on the same afternoon have to be told apart from the trip's own, and planned shutdowns have to be
rebuilt on the same basis.

Pair test: from core.py's figure matrix, no figure moves with another step's stump (F1 and F2 move only with S1, F3 and F4 only with S2, F5 and F6 only with S3). Step 1 reads only equipment-numbered work orders and weather, step 2 only load lines, point events and the register, step 3 only tickets and breaker events by site and feeder. Each step left out alone: S1 lost files the clause as standing (margin +34.4) with bays 217 and 238 wrong; S2 lost keeps the verdict and takes bay 238 for bay 199; S3 lost keeps the verdict (margin -15,839.9) and gets bays 157, 199, 205 and 217 wrong. In pairs: S1 and S2 lost files it as standing with 199 and 238 wrong; S1 and S3 lost gets 205, 210, 217 and 238 wrong; S2 and S3 lost gets 157, 199, 205 and 217 wrong. A realistic run gets any one wrong with the other two right: the recorded run on the old pack conformed every id it was handed and fitted the recurrence model correctly while missing two other steps.
Combine: two findings, both in megawatt hours of supply over the 2027/28 summer, as the standard's own clauses put them. The post-trip clause stands if the supply its reconditioning prevents (step 1's prevented trips at step 3's fleet supply lost per trip, 96.4 MWh) is more than the supply its own shutdowns interrupt (the record's 28.9 jobs a year at step 3's supply lost per shutdown, 142.0 MWh); it does not. The seven units go to the seven candidates (five or more thermal trips on the record) that are not capacity matters (step 2) and are expected to lose the most supply (step 1's bay rate with reconditioning on time at the bay's own supply lost per trip from step 3). Neither total is graded, since each needs two or three steps right; only the call is.
Points shape: recommendation 15; step 1 at 27, step 2 at 26, step 3 at 22 (75 in all); instruction following 10. Each step's share is split over its two figures, the largest item 13.5. One hard step lost earns 58, 59 or 63; steps 1 and 2 lost with the call earn 32, steps 1 and 3 earn 36, steps 2 and 3 earn 37; the reflex route (pooled rate, exact-key join, headline energy) earns 10.

## Build brief

World: Waitaki-Canterbury Grid Lines Ltd (WCGL), a lines company across mid and south Canterbury and North Otago: 175 zone substations in five districts (Mid Canterbury, South Canterbury, Mackenzie, North Otago, Waitaki Valley), 273 33/11 kV transformer bays of 2.5 to 20 MVA, one transformer crew with one oil-processing rig, and maintenance standard MS-TX-07 in force since before the record opens. The systems and their keys: the asset management system (register and work orders, by equipment number), SCADA (bare CG2 point numbers to 31 March 2024, CanterGrid station-coded names from 1 April 2024, with a complete one-to-one crosswalk that only translates), the outage management system (tickets by site and feeder), the bay load feed with revision cycles, NIWA station observations, the Electricity Authority's reconciled volumes by grid exit point. `generator/core.py` is the one simulation and the build wraps it without changing a draw: daily district weather with nor'wester days; bay load from the customer class (irrigation that follows the season and a dry spell, towns that peak in winter); winding hot-spot temperature from load and ambient by the loading-guide rise, less wind cooling, plus each unit's permanent traits (fouling, enclosure, relay pocket, age) that no file records; a relay at 125 degrees and a control room that sheds load in time or fails to, failing more often on days when many bays in the district alarm at once; a trip that leaves the oil degraded (6 kelvin of extra rise) until the rig reconditions the bay; the rig's first-come queue, four to eight working days a job, its Christmas stand-down and four overhauls; a yearly RTU migration batch from 2019 to 2023 that gives 13 to 17 sites fresh point numbers and returns the released numbers to the pool for a later batch; about two dozen board rebuilds at two-unit sites where the two incomer points change places on the rebuild date; the cutover of 1 April 2024; a yearly service outage for every unit; and, after each trip, a bus-tie changeover that closes in seconds, is closed by hand in minutes or needs a crew, feeders that wait for the unit where the sister units cannot carry the section, and at single-unit sites a remote tie, a tie a crew drives to or none. Records run 1 April 2019 to 31 October 2026, the as-of day is 2026-11-27 and nothing is stamped later; the review is for the works year 1 April 2027 to 31 March 2028, judged over its summer (1 November 2027 to 31 March 2028); the seven units are delivered after that summer.
Frozen: seed 22340 and naming draw 6; `P` as coded (unit loading spread 0.14, planners' transfer limit 0.80 to 0.90, fouling, load noise 0.03, day-to-day temperature spread 12, oil degradation 6, shed-failure terms 0.16, 0.012, 0.012, calibration target 270, trip setting 125, job length 4 to 8 working days); the calendar (archive from 1 April 2019, records to 31 October 2026, cutover 1 April 2024, suspension from 1 April 2027, count window 1 November 2027 to 31 March 2028, summer 1 November to 31 March, 147 forward replicates on the seven recorded summers); seven units, a candidate at five or more thermal trips, the capacity line at 97 per cent of the register's MW rating in any recorded summer with 30 or more reported days; the golden methods (probit bay-day model with a normal bay effect, twenty quadrature nodes, squared temperature, the monthly completion rate; the event link on service, trip and job events taking the first in each stretch; the count feeder by feeder at one minute with times to the second and the unit's load on the day); the fourteen rebuilds of the trip model, the twelve of the event link, the fourteen of the count and the sixteen settings of the continuity match; every figure, band, share (27, 26, 22) and route price printed above. The build moves none of them; if the cut pack gives a different figure, it comes back to the architect.
Files: fifteen files in the formats the systems export; each system keeps one date format of its own, row counts and per-bay line counts come out of the process (points silent around a migration, RTU-down months, cancelled orders) and are never padded or trimmed to a round figure; nothing below is a data dictionary or says which files matter.
- `wcgl_eam_assets.sqlite`: the register extract of an enterprise asset management system. Tables for zone substations, power transformers (equipment number, site, today's cubicle label, MVA, the MW rating at the planning power factor, maker, year, today's CanterGrid point name), feeders with their tie type, the cutover crosswalk (the CG2 number each point held on 31 March 2024 against its CanterGrid name, complete and one-to-one), and unrelated asset tables (protection relays, switchgear, a pole sample). It carries no earlier point numbers, no point history and none of the permanent traits.
- `eam_work_orders_power_transformers.csv`: several thousand work orders by equipment number: trip investigations with the event time to the minute and the relay flag, reconditioning jobs with raised, started and completed dates, the yearly service outages with their isolation minute, RTU migration and board rebuild milestones by site with their dates, other routine orders, late-entered and cancelled ones.
- `bay_load_settlement_revisions.jsonl`: the bay load feed by SCADA point, one line per point, month and revision cycle with the month's daily maximum demand and energy (over 20,000 lines; modelled on the Electricity Authority's reconciliation revision cycles). The unit is kilowatts until the feed's own format revision and megawatts after, stated on each line and not tied to the cutover; later cycles restate a few early values; days a point did not report are null. It never carries an equipment number.
- `scada_sequence_of_events.csv`: breaker, relay and changeover events by point to the second (well over 100,000 rows): incomer, feeder and bus-tie operations, winding temperature alarms and trips, point names as they stood on the day, duplicate rows from dual channels, gaps in communications outages.
- `oms_interruption_tickets.csv`: every planned and unplanned job on the network (over 20,000 rows) by site and feeder, with operator-entered open and close times, the load at the event, the cause code and the system's own energy figure (load times open time). It holds no per-feeder restoration time and no flag for a sustained loss.
- `niwa_daily_station_obs.tsv`: daily maximum and minimum temperature, wind run and rain for the five districts' stations (modelled on NIWA daily observations), with missing days.
- `ea_reconciled_gxp_offtake.csv`: monthly reconciled volumes by grid exit point and revision cycle (modelled on the Electricity Authority's reconciled offtake data); it closes site totals and decides nothing.
- `MS-TX-07_post_trip_reconditioning.pdf`: the maintenance standard, a controlled engineering document of 12 to 16 pages: scope (winding temperature trips of 33/11 kV units), the post-trip clause, crew procedure, the replacement clause and the yearly review clause. It pins every definition the call rests on (see `## Pinning list`) and says nothing about how a figure is to be estimated.
- `interruption_recording_definitions.pdf`: the extract of the company's disclosure practice (modelled on the Commerce Commission's information disclosure definitions): an interruption is a loss of supply to a feeder of one minute or longer, restoration in stages is recorded feeder by feeder, supply lost is each feeder's load at the event for the time it was without supply, planned and unplanned alike.
- `supplier_order_acknowledgement.pdf`: seven units by rating class and a delivery window after 31 March 2028.
- `control_room_commissioning_notices.txt`: the notices issued when a migrated RTU or a rebuilt board was livened, some describing the new numbering in words and some not.
- `scada_cutover_notice_fy2024.txt`: the cutover notice as issued.
- Found only by reading, and bearing on nothing here: `gxp_spot_prices_2024_2026.json`, `south_island_hydro_storage_2020_2026.xlsx` and `vegetation_cut_cycle_register.csv`. No document mentions them or rules them in or out.

Never filed: a linked bay table or any list of which unit held which point when; an equipment number in the load feed, the event export or a ticket; a sentence that point numbers were reissued or swapped beyond what a commissioning notice says of its own site; a list of fragile bays, a rate ratio, a trip model, a fit comparison of model forms or the words pooled, random effect or bay effect in any document; a per-feeder restoration time, a sustained flag or a supply-lost figure under the definition on a ticket; a per-trip or per-bay supply summary; a dollar figure, a figure per crew day, a budget or a ranking of bays; a statement of which files matter or which are out of scope; any label of ours, any version number, and any date after 2026-11-27.
Goldens: `wcgl_ms_tx_07_review_2027_28.xlsx`, the review workbook, with the finding on its first sheet (the clause does not stand for 2027/28: 96.4 MWh prevented against 142.0 MWh interrupted; units to bays 164, 175, 198, 199, 201, 210 and 217), then the bay sheet (21 candidates with trips, highest settled summer peak over rating, capacity class, expected summer trips, supply lost per trip, expected supply lost), the link sheet (each candidate's point history by stretch with the event that ties it), the count sheet (each trip and shutdown feeder by feeder), the trip model sheet (0.5749 and 12.93 with the fourteen rebuilds) and a routes sheet with the short routes' figures; and `wcgl_ms_tx_07_review_paper_2027_28.docx`, a three to four page review record with the finding on its first page. Both carry one set of numbers from `figures.json`, an analyst from the roster and a date on or before the as-of day.
Free: the nouns beyond the people (station, feeder and district names, makers, relay types), equipment numbers and grid exit point codes on their real schemes, the texture of each file within what its process leaves, the unrelated register tables, the three unlabelled files' contents, the layout and wording of the standard and the definitions extract so long as every pin in `## Pinning list` is filed in them and nothing in Never filed is.

## Alternative paths

Valid routes: the trip model under any of its fourteen rebuilds files a share of 0.5314 to 0.5847 and 10.97 to 13.17 trips prevented (logit, normal bay effect: 0.5847 and 12.331; four support points: 0.5837 and 13.172), all inside the bands with the same verdict and list; the event link under its twelve rebuilds (which work orders count, the first event, most events or all events) files 0.8927 and 0.9933 every time; following each load line across each dated change by its level files 0.8927 and 0.9933 (or 0.957 at one setting) and lands the list at 15 of 16 settings, so it is a valid second route on step 2; the count under its fourteen rebuilds (times rounded from half a second to ten seconds, the load taken from the feed, the ticket or the half hour before) files 7.347 to 7.461 and 4.845 to 4.919.
Wrong approaches: the pooled trip model (0.8404 and 23.66 trips; with age and site type 0.8137 and 22.08) files the clause as standing with a margin of +34.4 MWh, and is ruled out by the records' own repeat rate (1.039 trips a bay among bays restored before a summer that tripped the summer before, where it implies 0.685); the exact-key join through the crosswalk puts bay 199 at 1.2252 of its rating and bay 167 at 6.0095 and takes bay 238 for bay 199, and is ruled out by the incomer breaker events at the minutes of each unit's own service outages, which name a different point before the station's dated change; the outage system's own energy figure (42.752 MWh a trip and 567.874 a shutdown) is ruled out by the definitions extract's line that supply lost is assessed feeder by feeder for the time each feeder was without supply, and by feeder breakers closing within the minute at changeover sites.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | each candidate bay's highest settled summer peak as a share of its MW rating, graded on bay 199 (0.8927) and bay 167 (0.9933) | assembly-reconciliation | the capacity clause of MS-TX-07 (settled peak, MW rating, any recorded summer) and the load feed, event export and work orders | exact under the twelve rebuilds of the link, graded on a 3 per cent floor | unfinished chain: joins on today's point name through the crosswalk, sees every name attach and stops, filing 1.2252 and 6.0095 | - | Independent step 2 result |
| R2 | supply lost per thermal trip under the filed definition (7.459 MWh) | missingness-measurement | the definitions extract (one minute, feeder by feeder) and the feeder breaker events | 7.318 to 7.489 | first story: takes the outage system's own figure, 42.752 MWh | - | Independent step 3 result |
| R3 | supply lost per reconditioning shutdown under the filed definition (4.919 MWh) | missingness-measurement | the definitions extract (planned shutdowns on the same basis) and the feeder breaker events | 4.827 to 4.938 | first story: takes the ticket's load for the days the job ticket was open, 567.874 MWh | - | Independent step 3 result |
| R4 | thermal trips the clause prevents across the fleet in summer 2027/28 (12.93) | modeling | the review clause of MS-TX-07 (window, suspension date, recorded summers equally likely, no load growth) and the work orders and weather | 10.42 to 13.72 | method shortcut: fits one pooled model over bays that differ and files 23.66 | - | Independent step 1 result |
| R5 | the share of waiting-window thermal trips owed to the wait (0.5749) | causal-reasoning | the work orders (the waiting state by date) and the weather | 0.5181 to 0.598 | dismissed own evidence: sees the same bays trip again long after reconditioning and still credits the wait with 0.8404 | - | Independent step 1 result |
| R6 | the finding: the clause does not stand for 2027/28 and the units go to bays 164, 175, 198, 199, 201, 210 and 217 | synthesis | the review and replacement clauses of MS-TX-07 | exact | unfinished chain: files the clause as standing and a list with two to four wrong bays | R1, R2, R4 | Final recommendation |

Carry-forward: F1 (R5) and F2 (R4) belong to step 1 and move only with S1; F3 and F4 (R1) belong to step 2 and move only with S2; F5 (R2) and F6 (R3) belong to step 3 and move only with S3; the finding (R6) is graded as the recommendation alone and no figure that needs two steps is graded.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 peak over rating | Missed | Right | Right |
| R2 supply lost per trip | Missed | Missed | Right |
| R3 supply lost per shutdown | Missed | Missed | Right |
| R4 trips prevented | Missed | Missed | Right |
| R5 share owed to the wait | Missed | Missed | Right |
| R6 the finding | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (written by the build on the cut pack; the columns above are core.py's reflex route, its generous run route and its golden)
Largest single hint: bays differ permanently in how easily they trip, so the wait's effect has to be read with a bay effect in the model; followed through in full it rescues 2 of 6 results (R4 and R5) and the finding is still missed on steps 2 and 3
Pair estimate: 37 on the v6 rubric for the strongest careful pass on paper (step 1 right, steps 2 and 3 lost with the call); the generous run route earns 36, the other two-step losses 32 and 36, the reflex route 10

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | thermal trip | winding temperature trips only; every transformer trip (overcurrent, gas relay, wind faults) | winding temperature trips | the scope clause of MS-TX-07: the post-trip clause follows a trip on winding temperature |
| SF2 | summer | 1 November to 31 March; December to February; the calendar year | 1 November to 31 March | the review clause of MS-TX-07 |
| SF3 | without the clause | no reconditioning job started from 1 April 2027; the clause never having existed; bays already waiting restored first | no job started from 1 April 2027 | the review clause of MS-TX-07 |
| SF4 | the coming summer's weather and load | each summer on record equally likely with no load growth; a normal year; the last summer; a growth allowance | each recorded summer equally likely, no load growth | the review clause of MS-TX-07 |
| SF5 | the fleet the review is run on | the units in service at the review date; the fleet after the seven replacements | the units in service at the review date | the review clause of MS-TX-07 and the delivery window in the order acknowledgement (after 31 March 2028) |
| SF6 | reconditioning jobs expected in the year | the record's yearly average since 1 April 2019 (28.9); the last year's count; a modelled count | the record's yearly average | the review clause of MS-TX-07 |
| SF7 | candidate for a unit | five or more thermal trips on the record since 1 April 2019; trips in the last three years; any repeat trip | five or more since 1 April 2019 | the replacement clause of MS-TX-07 |
| SF8 | capacity matter | settled summer peak at or above 97 per cent of the register's MW rating in any recorded summer; against MVA nameplate; in two or more summers | 97 per cent of the MW rating in any recorded summer | the replacement clause of MS-TX-07 |
| SF9 | settled peak and a recorded summer | the highest daily maximum on the latest revision cycle, in a summer with 30 or more reported days; any revision; summers with a handful of days | latest revision, 30 or more reported days | the replacement clause of MS-TX-07 and the revision cycle stated on each line of the feed |
| SF10 | the basis the units are placed on | expected supply lost with reconditioning done on time, whatever the review finds; expected supply lost with the clause suspended | with reconditioning done on time | the replacement clause of MS-TX-07 |
| SF11 | supply lost per trip for a bay | the bay's own mean over its recorded thermal trips; the fleet mean | the bay's own mean for the list, the fleet mean for the review | the replacement and review clauses of MS-TX-07 |
| SF12 | interruption | a loss of supply to a feeder of one minute or longer; any loss; three minutes | one minute or longer, feeder by feeder | the definitions extract |
| SF13 | supply lost | each feeder's load at the event for the time it was without supply; the site's load for the time the ticket was open | feeder by feeder | the definitions extract |
| SF14 | load at the event and event times | the unit's load on the day from the feed, the ticket's entered load or the half hour before; times to the second or rounded to ten seconds | the feed's load on the day, times to the second | `same call` (the fourteen rebuilds of the count file 7.347 to 7.461 and 4.845 to 4.919 and the same verdict and list) |
| SF15 | the form of the trip model | probit, logit or complementary log-log; a normal bay effect or four support points; temperature and calendar terms; a monthly or flat completion rate | probit, normal bay effect, monthly completion rate | `same call` (the fourteen rebuilds file the same verdict and list; nothing filed names a form) |
| SF16 | which events tie a point to a unit | service outages, trips and job starts, taking the first, most or all in a stretch | all three kinds, the first in the stretch | `same call` (the twelve rebuilds file the same peak for every candidate) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| replacement units on order and their delivery window | 7, delivered after 31 March 2028 | supplier_order_acknowledgement.pdf |
| candidate for a unit | 5 or more thermal trips since 1 April 2019 | MS-TX-07_post_trip_reconditioning.pdf, replacement clause |
| capacity line | 97 per cent of the register's MW rating in any recorded summer of 30 or more reported days | MS-TX-07_post_trip_reconditioning.pdf, replacement clause (the rating itself is the register's MW rating column) |
| basis for placing the units | expected supply lost over the coming summer with reconditioning done on time, at the bay's own supply lost per thermal trip | MS-TX-07_post_trip_reconditioning.pdf, replacement clause |
| the review test | supply prevented (trips prevented at the fleet's supply lost per thermal trip) against supply interrupted (jobs expected at supply lost per shutdown) | MS-TX-07_post_trip_reconditioning.pdf, review clause |
| review window and suspension date | 1 November 2027 to 31 March 2028; no job started from 1 April 2027 | MS-TX-07_post_trip_reconditioning.pdf, review clause |
| the coming summer | each summer on record equally likely, no load growth, the fleet in service at the review date | MS-TX-07_post_trip_reconditioning.pdf, review clause |
| reconditioning jobs expected in the year | the yearly average started since 1 April 2019 (28.9) | MS-TX-07_post_trip_reconditioning.pdf, review clause, counted from eam_work_orders_power_transformers.csv |
| interruption threshold and basis | one minute or longer, feeder by feeder, planned and unplanned alike | interruption_recording_definitions.pdf |
| the trip model's coefficients, bay-effect scale and completion rate | fitted on the records | the estimator family and its measured spread: 0.5314 to 0.5847 on the share and 10.97 to 13.17 on the prevented trips |
| station change dates | each site's migration and rebuild dates | eam_work_orders_power_transformers.csv milestones and control_room_commissioning_notices.txt |

Variant battery: 14 variants of the modelled step (link function, bay-effect distribution, weather and calendar terms, completion rate), each run with one of the 12 rebuilds of the event link and one of the 14 rebuilds of the count, every variant filing the same call (the clause does not stand; bays 164, 175, 198, 199, 201, 210, 217)

No constant of the world's thermal process (the trip setting, the oil degradation, the shed-failure terms, the
permanent traits) enters any golden figure.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 the wait against the bay itself | one trip rate serves every bay once the recorded attributes are in (L09, L33, N35) | the work orders: the same bays trip again summers after a reconditioning | none; narrow on the within-bay fix and on a run repeating R232 | kept |
| S2 which unit a load line belongs to | a join where every key attaches is complete (N07, L112, N09) | incomer breaker events at the minutes of each unit's own outages | the value-and-time match (15 of 16 settings land it) | kept, as hard against the exact-key join and the cut history only |
| S3 what a trip cost in supply | the system's own figure is the quantity (N30, L97, L70) | feeder breaker events closing minutes apart, and the definitions extract | the one-step fix lands the call, not the figures | kept |
| a trip counted several times across tickets | one ticket is one event | - | belongs to another draw in flight | dropped |
| the crosswalk frozen at the 2024 cutover | the crosswalk is current | - | routine across our packs | dropped |

## Tried and rejected

- Architectures 1 to 17 (2026-11-12 to 2026-12-14): full lineage preserved on `.claude/skills/fingerprint/cards/task22.json` and `task22/runs/arch1..arch17*`.
- Architecture 18 (2026-12-14, Waitaki-Canterbury Grid Lines Ltd, seed 22181): tested on first single-response platform run (`runs/arch18_run1.md`). Step 1 (`simultaneous_non_gaussian_cumulant_identification`) won decisively live (`L158`: Response 1 ran textbook TWFE PanelOLS, fell into -75% reverse-feedback bias at `13.62 / 8.81 MWh/yr` and `BCR 0.449 DEFER` vs golden `49.02 / 40.25` and `BCR 1.785 BASE`, missing Step 1 and the portfolio recommendation). However, Response 1 cracked Arch 18 Step 2 unprompted via per-asset `T=96` dynamic ARDL(1,0) Mean Group (`R227`, `38.77/34.77`, BCR `1.471`) and cracked Arch 18 Step 3 unprompted via multi-quantile `tau=0.1/0.5/0.9` + IRLS linear location-scale eventwise counterfactual Q0.90 (`R228`, `13.56/12.56`, BCR `1.831`), landing at `60/100` above the `< 50` bar. Replaced by Architecture 19 keeping live-proven undefeated Step 1 (`L158`) and installing two brand-new virgin mechanisms on Steps 2 and 3.
- Architecture 19 intake & paper-screen kills: (a) Bipartite Two-Way FE Limited-Mobility Bias (AKM / AGSU / KSS / BLM) initially considered for Step 2 was killed immediately at intake when `skeleton.py` flagged a hard `BLOCK skeleton.inflight_collision` because `twoway_fe_limited_mobility_bias` is currently active in `RUNS` on `ag_task2 v8` (zero Fellow-ID / RUNS collision rule); (b) Ackerberg-Caves-Frazer (2015) proxy-variable control function killed on Part-B observational equivalence (without a prose exclusion axiom, endogenous proxy world and direct-covariate world share identical `P(Y, L, M, W)`); (c) Goldsmith-Pinkham-Hull-Kolesar (2024) multi-treatment contamination bias killed by adversarial filter test (subsetting `D1` vs `D0` recovers constant `tau_1` trivially); (d) Park-Gupta (2012) Gaussian copula endogeneity killed on Part-B observational equivalence (nonlinear exogenous `E[Y|X]` matches exact `P(Y, X)`).
- Architecture 19 platform Holistic Audit v6 determinism repair (`SF11`, 2026-12-15, `runs/arch19_platform_holistic_v6.md`): Platform Holistic Audit v6 passed correctness and confirmed W2 and W3 are well built and pinned (Response 1 missed W3 on backlog confounding, scoring `0.35 < 0.50` once W1 is pinned), but returned `Decision not robust: W1 estimator` because no input file operationally documented reverse curtailment of transfer load during unplanned outages (leaving zero-feedback TWFE and cubic exogenous OLS open and the positive root unsupported). Repaired cleanly without moving any golden figure, band, BCR, allocation call, `prompt.txt`, or `wcgl_amp_fy2029_capital_standard.pdf` by adding `feeder_control_switching_log_2021_2026.csv` (using dedicated RNG `seed + 1901` driven strictly by realized monthly `Y`, never `eps_y`, so all 12 existing files remain byte-identical and all IV/add-back/control/subsample backdoors fail cleanly) and updating `submission.md` Step-by-Step and Tempting wrong approaches to cite the operational refutation.
- Architecture 19 (returned 2026-12-19, portal 18327116, Duplicate failed): the path was three steps each on its own archive, each won by a named estimator, feeding benefit-cost ratios for a NZD 32M reliability capital budget split. The setting is in the client's dataset five times and the path is closed recipe C1. Spent whole: the budget split, the benefit-cost tiers, the feeder simultaneity step as a decider, the two-stage switching step, the 6,000-bay round world, the FY2028/29 dating and the capital standard PDF. Kept on the review's word: the Waitaki-Canterbury world, the 1 April 2024 cutover and `CG2` ids, the load feed, and the question of state dependence against bay fragility.
- Draw of 2026-12-19, candidate D (link step through settlement revision cycles and peaks inflated by transfers): dropped before any code when the coordinating thread allocated lessons across the three rebuilds in flight; late revisions, vintages and a record that could not see part of a period belong to another draw, and a before-and-after, a rerating or a break in a gauge to a third. The link step is now bay identity with no stable key, and the revision cycles are conformed as texture only.
- Draw of 2026-12-19, candidates B and C: B's method comparison is treatment by indication and a before-and-after; C demotes the recurrence split the review says must decide. Neither reached code.
- Draw of 2026-12-19, fleet size: the review quotes the old world's 6,000 bays; no New Zealand lines company has a tenth of that, and round counts are one of the reviewer's generator signs, so the fleet is rebuilt at a realistic 250 to 300 bays with the count left to the build-out process.
- Draw of 2026-12-19, first path, send-back review REVISE item 1: the decision framed as two uses of the crew's year judged on a scored figure, with a two-page options brief filing the test and a crew resource plan beside it. Dropped: two options scored on one figure per crew year is the saturated question with the denominator hidden, and the brief did a charter's job. The question is now the yearly review of MS-TX-07's post-trip clause and the placing of the seven units, the test pinned in the standard's own review clause in megawatt hours, with no brief, no crew plan and no ratio anywhere.
- Draw of 2026-12-19, first path, REVISE item 3: step 2's short route missing on the crosswalk frozen at the 2024 cutover, a second recode at a 2025 naming alignment, and kilowatts to megawatts on the cutover date. Dropped: a legacy crosswalk at a cutover is routine across our packs. The crosswalk is now complete and translation only, the 2025 recode is gone, the unit follows the load feed's own format revision, and the deciding misses are names reissued after a gap and bays renumbered at dated rebuilds.
- Draw of 2026-12-19, first path, REVISE item 4 and the batch ruling: step 3 defeating a trip counted several times, with its figure split by site kind. Dropped: counting each event once belongs to another draw in flight, and a split by site kind made the step a lookup once the definition was read. The step now rebuilds each trip's sustained loss from breaker events, with changeovers that fail, run slow or find the tie out and backfeed of varying speed, and site type settles nothing.
- Core of 2026-12-19, "the step's figure is redefined" fallback: deleted on the review's change 1. Step 1's graded figures are the process truth and core.py fails if the method does not land in that band; nothing is redefined to the method.
- Core of 2026-12-19, a bay-week panel and a logit as the primary form: the trips happen on single hot days, so the panel is bay-days in the warm season; the probit with a normal bay effect is the form a threshold on a temperature with a roughly normal day-to-day spread leads to and is the golden (12.93 trips prevented against the process's 13.26), with the logit (12.33) one of the fourteen rebuilds inside the band.
- Core of 2026-12-19, a verdict of "stands": with the review test tuned so the clause stood, the rigorous standard route landed the clause member and step 1's worth fell on a list member only (corelib rows failed). The world's planned shutdowns now interrupt feeders with no tie for 160 to 420 minutes at each end (a mobile generator rigged and struck), a length chosen so the clause falls short with room (96.4 MWh against 142.0), and the verdict is that the clause does not stand, which the pooled model reverses.
- Core of 2026-12-19, load growth in the forward window and a single design summer: dropped for a filed sentence (each recorded summer equally likely, no load growth), since either would be a constant only the generator knows.
- Core of 2026-12-19, capacity line at 90 per cent of rating in three summers: two deciding bays sat within 0.3 per cent of the line. Replaced by 97 per cent in any recorded summer with seven units at naming draw 6, where the nearest deciding bay is 1.18 per cent from the line. Four units and a candidate floor of four or six trips were tried and left the list's last place too close.
- Core of 2026-12-19, a weak value-and-time match as the proof that the link needs events: a continuity match built the way a strong run builds it (the level in the first days after each change) resolves every candidate at 15 of 16 settings. Kept honest: it is priced as a valid route and step 2 is claimed hard only against the exact-key join and the cut history.
- Core of 2026-12-19, load moved between units at a rebuild to defeat the continuity match: rejected, because it would write a dated break into the load that step 1 also reads (the steps would stop being independent) and a dated break in a series belongs to another draw in flight.
