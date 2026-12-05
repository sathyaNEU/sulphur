# task30: what will drive short-time work in Velmark's manufacturing in 2027, and which industries reach the line

Architecture 2, drawn 2026-12-05 by the stump architect on the coordinator's re-root ruling (same lane, new world). Every figure below is printed by `task30/generator/core.py` (seed 30212), which ends on `corelib.run(spec)` and prints `CORE PASS level 4  task30 architecture 2`. Architecture 1 (the energy cost relief list) is spent and is carried in the card's lineage and in `## Tried and rejected`.

## Draw

Subdomain: economics-econometrics (the client's Economics and Econometrics: macro, labour, trade and fiscal reads), task type panel-data-estimation.
Analysis type: Root-Cause Analysis (root cause): the chain from a symptom the record does not yet show in most industries (a rise in short-time work in 2027) back to what produces it, with the rival accounts ruled out by a check on the establishments' own records.
Answer shape: ranked causes with their contributions, read as what the national 2027 figure is made of (establishments already claiming, the change in output, the others at held output), with seven industry rows under it and the industries named on top.
Weight: measurement. The work sits in two quantities no record holds (the hours standing in working-time accounts, the work standing in order books), each measured through its own fitted estimator on its own records.
Data-native sentence: the payroll return shows the hours an establishment worked only in the months its working-time account sat at a limit (overtime paid out, or hours claimed), and the production survey shows orders booked and output delivered but never the orders cancelled, so both the hours left in the accounts and the work left in the books have to be estimated before a claim can be dated.
People: Anna Linde, Christina Karlsson, Madelene Lundgren, Ann-Kristin Westerlund, Georg Persson, Rudolf Johansson (guard.py names, locale sv_SE, seed 30212).
Deliverables: a workbook (the industries named on its first sheet, the seven industry rows) and a short deck (what the national figure is made of, ranked, with the two step figures). No written document.
Decision: Velmark's Labour Agency reviews each December which industries its management group names for the coming year: every industry whose expected short-time hours in 2027 reach 3.0 per cent of its contract hours, with each establishment's order intake held at its July to December 2026 average. Named industries get the extended allowance period and their own line in the 2027 allowance budget. The call is forward facing.
Depth: level 4 by design. Two decisive, independent steps on two axes (when, what) open two members (pumps by the first, machine tools by the second); a third observation-process judgment off the closed page was sought across three worlds and not found, so the build stands at level 4 as the ruling allows.

Guard verdict on the registered card: WARN, 0 BLOCK (guard.py check, then register, then heart: HEART VERDICT WARN); skeleton severity none; nearest drivers task6 v2 (lineage) at 0.07, task12, task8 v7 (lineage) and task5 v1 (lineage) at 0.05. The check ran against the four ag_task cards. Each WARN answered:

- overuse.forum (executive_team in six builds): the Agency's management group is who names the industries; board, minister and committee forums are banned by the last three live builds, and the prompt names no forum.
- repeat.deliverables (pptx with xlsx, against ag_task3 and task29): the workbook carries the industry rows and the deck the ranked contributions; a CSV with a workbook is architecture 1's shell and a re-root may not keep it.
- repeat.question_form (which, against task29): the decision is a set over a line, so the form is which; the prompt opens on what drives the figure, and the shell (which, for, pptx with xlsx) differs from architecture 1's (which, an, csv with xlsx).
- skeleton.lesson_closed_support (open_follow_up_censoring): it sits on one supporting step, the bound that accounts still being drawn give on an establishment's hours share. The battery drops it twice (no bound; no bound and pooled by mean) and the call stands.
- skeleton.house_shell (set_over_threshold on five live builds): the regulations fix the form, a line on a share of contract hours; the answer on top of it is ranked causes.
- test.same_puzzle_older (task8 architecture 14, lineage), a NOTE: differentiated on the card; no cap, no open episode and no carried rate here.
- Lessons. stock_flow_accounting is the first lesson of ag_task1 (pushed 2026-12-04, one live build); the guard raises nothing on it and the two drivers sit at 0.05 or less. queue_or_capacity_replay is on no live build (one client depth task teaches it, never as the deciding lesson); it sits next to the projection card and the Frontier check answers that card for both stumps.

## Stump screen

Three worlds were screened on paper before any code, as the ruling asks, and one committed to.

World A, the productivity panel (the coordinator's). Process: a statistics office's structural survey holds each plant's output, headcount and paid hours; a plant's measured productivity falls when it hoards labour. Unobserved part: hours worked. Candidates: hours backed out of output (circular, because productivity is the unknown); capital services from investment vintages (task4 architecture 14's arrangement on another noun); growth accounting (the field's textbook chain, a reflex when the pack ships its inputs); entry and exit moving the aggregate (the composition card). No judgment survived that was not a closed card, a reflex or another build's arrangement. Rejected.

World B, exporters and channel stocks. Process: customs records shipments by firm and partner; distributors abroad hold stock; a firm's shipments fall after its partners' demand falls, once channel stock is worked off; firms that stop exporting to a partner sometimes return. Unobserved part: stock in the channel and who returns. Candidates: channel stock from shipments less partner sell-through (the partner side is seen only at product-group grain, so the anchor is weak and the split by firm is an apportionment by shares, the closed pro-rata family); returning exporters (R76, a returns model built unprompted); mirror-trade gaps (accounting joins). One candidate at most, with a soft anchor. Rejected.

World C, the short-time allowance (committed). Process: an establishment books orders, works them off at capacity while its order book lasts, and its hours follow output with a share that does not move; hours above or below contract go into a working-time account between the limits of its agreement class; above the upper limit they are paid out as overtime, and only at the lower limit may the establishment claim the allowance. Who records what: the Revenue Agency's payroll return records workforce, contract hours and overtime paid out; the Labour Agency's ledger records hours claimed; Statistics Velmark's monthly survey records orders booked and output delivered. What no record sees: hours worked (outside the months an account sat at a limit), the account balance, the order book, cancellations, capacity. The decision's quantity, 2027 short-time hours, is mostly from establishments that have not claimed yet, and when each starts depends on the two unrecorded levels. Two candidates survived on different axes with hard anchors (the limits are exact censoring points; orders and deliveries are both recorded), so this world was committed to and measured in core.py.

Nine candidate traps in the committed world, each through the twenty-two tests of `stump-screen.md`; the two strongest on different axes kept.

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| An establishment short of work claims nothing until its working-time account reaches the lower limit; the balance and the hours worked are unrecorded, and hours worked show only in months at a limit | "who claims today is who will claim", or a claim propensity pooled over establishments while each moves along its own account (N13, L39, L63) | the payroll return's overtime paid out and the ledger's claims, laid month by month against the survey's output, with the class limits from the agreement | none | kept as S1 (axis when) |
| An establishment keeps producing at capacity while its order book lasts; the book and the cancellations are unrecorded | "output stays where the last months left it" with the intake held, or output lagged on orders (N28, L65, L63) | the survey's orders booked against output delivered, cumulated per establishment, with the months output fell short of capacity | 12 in part (a book cumulated without cancellations is one step and lands the member; see the hand-back) | kept as S2 (axis what) |
| Accounts still being drawn bound an establishment's hours share from below, so the establishments that have already claimed are the fast drawers | "the fitted establishments stand for the rest" | the same limit-month record | 1 (closed card: censoring of open spells) | kept as a supporting step inside S1 (the battery drops it and the call stands) |
| Planned restructuring or conversion works slip against their filed dates | "as planned" | a record of past works | 2 (R65, R73, R88 forecast slippage unprompted) and 1 (a factor from checked cases) | no |
| Establishments that stop claiming come back | "a stop is final" | the ledger's own spells | 2 (R76) and 3 (a twelve-month benefit rule would be a filed rule replayed) | no |
| Entry of young establishments and spell-age effects on the claim rate | one rate for all | the register's founding years | 1 (transport to a new mix, composition) | no |
| Attrition of the workforce closing the hours gap | a fixed workforce | payroll heads by month | 1 (a projection that holds fixed what the change will move) | no |
| The pass-through of orders into hours as a distributed lag at industry level | one lag for all | the survey alone | 1 (the settled level) and 2 (the lag fit is a reflex, R50) | no |
| Survey weights set by the enterprise an establishment belongs to | unit weights | the register's enterprise link | 22 (one reweight, a catch) | no |

Every refinement on the hours side that was tried as a third stump nests inside S1's estimator (on-site slack, protected balances, leave taken, an eligibility threshold, within-industry dispersion, capacity held for planned use), so no sentence can name it apart from S1; they are lines in `## Tried and rejected`.

S1 on paper. Identity: an establishment's claim in a month is the hours it cannot employ less what its account can still absorb, so 2027 hours are the sum over months of the shortfall once the balance is at the lower limit. The factor questioned is when (the month each account reaches the limit). Hurried route: today's claimants keep claiming and the rest keep absorbing. Direct route: the last three months' claims carried. Rigorous standard route: a panel regression of claims on the shortfall of work and its run-up over 6, 12 and 24 months by agreement class, with output lagged on orders. Golden route: hours worked fitted on output per establishment from limit months, the account replayed from its last known state. Four run routes: generous (hours in proportion to output, books as booked), calibrated (a survival curve of time to first claim on the run-up per unit of account room), hedge (the hurried figure with the rest as a sensitivity), cut-off (a claim starts once the run-up passes a multiple of the account's room). Falsification check: 2026 hours by industry back-cast from records to December 2025.

S2 on paper. Identity: output is the smaller of capacity and the work in hand, and the work in hand is the book carried over less cancellations plus the month's orders. The factor questioned is what (output is not the intake and not its recent level; it is what the book still allows). Hurried route: output held at its July to December average. Direct and rigorous routes: output lagged on 0 to 12 months of orders. Golden route: the book cumulated from orders less deliveries less cancellations, the rate fitted on the months a book was empty, run forward at the held intake. The four run routes and the check are shared with S1, each stump taking its own setting in them.

## Deep reasoning

Task type: panel-data-estimation (an establishment panel with unit-level fits pooled within industry), serving root-cause analysis of a forward rise in short-time work.
Domain test: every result is a quantity labour and panel econometrics estimates: a labour-hoarding relation of hours to output fitted within establishment on a record that shows hours only at an account limit, a hidden balance run forward to the threshold that opens a claim, an order backlog with unrecorded cancellations fitted on a panel, and a decomposition of a forward aggregate into contributions.
Swap: put hospital wards and bed-days in the call sentence and working-time accounts between agreement limits, an allowance claimable only at the lower limit and order books worked down at capacity stop making sense; the nouns carry the estimators.
Where the weight sits: R2 and R3, two unrecorded levels measured for 840 establishments, one from 54,563 overtime rows and 759 claim rows laid against output, the other from 96 months of orders against deliveries.
Layer 1: establishment identifiers re-keyed between the ledger and payroll return (employer number and site) and the survey (survey unit number), with a crosswalk; claim decisions corrected after audit and payroll returns amended, both versions on file; overtime in hours or days by the unit column; heads against full-time equivalents; survey months imputed and flagged; two unlabelled distractor files. Cleaning decides nothing.
Not one thing: the stronger single piece is the accounts (S1); a run that makes it in full and holds output still files machine tools at 0.49 and names two industries of three, earning 26 on the house rubric; a run that makes the books and loses the accounts files pumps at 0.93 and machine tools at 0.71 and names auto parts alone, earning 19.
One-fact test: the most useful sentence is "output follows the order book, so cumulate orders less deliveries for every establishment"; it rescues 2 of 8 results at most (R3 with the cancellations fitted, and part of R6), and on the reflex route the call stays wrong because pumps turns on the accounts. The other sentence (a claim opens only at the account's lower limit) is filed in the regulations in plain words, and its one-step version files five industries and 58.1 hours for pumps' accounts against 108.5.
Clean-data test: on perfectly cleaned and linked files, with every document read correctly, a reasonable analysis (claims regressed on the shortfall of work with its run-up by agreement class, output lagged on orders, back-tested on 2026) files pumps at 1.31 and machine tools at 0.09 and names auto parts alone.
Effort in words: ten minutes carries the last three months' claims forward and names auto parts (0.5 of 8, the linked panel half done); an afternoon links every file, fits a regression or a survival curve of claims on the shortfall of work and back-tests it (1 of 8); two days fit each establishment's hours on its limit months, replay the accounts, build the books with their cancellations, run both forward and check the result on 2026 (8 of 8).
Not semantics: with every field, unit and clause read correctly the hurried route still files pumps at 0.93; no field holds a balance, a book or a cancellation to be read one way or another.
Not rule application: the regulations state when a claim may open and the terms of reference define the line, the order assumption and the contributions; no filed procedure dates a claim, fits hours worked or builds a book.
Estimand: filed in the review's terms of reference: population every establishment of the seven industries on the December 2026 register; outcome approved short-time hours in calendar 2027 as a share of contract hours (December 2026 workforce in full-time equivalents times 150 hours a month); condition each establishment's order intake at its July to December 2026 average; unit the industry; comparison the 3.0 per cent line.
No decoy: nothing shipped argues a wrong answer; there is no draft list, no prior review's method, no forecast from the Agency or the statistics office.
No replay: no result re-derives a published figure; the published series (orders, output) are inputs.
Pinned: every figure is banded by 20 variants that all file the golden call; the rivals outside the bands are ruled out by the back-cast on 2026 (the estimate off by 0.07 points, every rival by 0.50 or more) or by a filed sentence.
Run forecast: R2 method shortcut (the accounts taken as full, or hours in proportion to output); R3 first story (output held or lagged); R4 and R8 unfinished chain; R5 method shortcut (a regression or survival fit of first claims); R6 self-confirming check; R7 dismissed evidence (machine tools delivering a quarter more than it books, seen and set aside).
Strategy label: own (two unrecorded buffer levels, each estimated per unit: one from the months a bounded account sat at a limit, one from two recorded flows with a fitted unrecorded outflow, and each run forward to the month it empties).
Depth level: 4 on the client's scale: two independent decisive judgments (when each account reaches its limit; what output the books still allow), each with its own estimator on its own records and its own figure, and different shortcuts landing on different wrong answers (auto parts alone; auto parts and pumps; five industries; four with bearings; four with rail vehicles).
Lesson: a scheme that pays only once a private buffer is empty shows its own demand late, so the buffer has to be measured from the moments the record does see it (its limits), and an activity fed from a backlog has to be dated from the backlog and not from the flow that fills it.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | The establishment panel linked across the claims ledger, the payroll returns, the production survey and the two registers: 840 establishments in seven industries over 96 months | assembly-reconciliation | the crosswalk, the decision and filing versions, the unit column | exact counts | narrow look: links on the employer number alone and loses re-registered sites and corrected decisions; every careful run repairs it | - | Step-by-Step |
| R2 | The average balance standing in pumps' working-time accounts at the end of 2026: 108.5 hours per worker | missingness-measurement | the months each account stood at a limit (overtime paid out or hours claimed in two consecutive months) and the class limits | 104.5 to 112.5 | method shortcut: takes the accounts as full because almost no pumps establishment has claimed (206.6), or runs hours in proportion to output against the limits (58.1) | R1 | Component 1 |
| R3 | Machine tools' monthly output in 2027 against its July to December 2026 average: 81.6 per cent | forecasting | orders booked against output delivered month by month, and the months output fell short of capacity | 80.6 to 84.1 | first story: holds output where the last six months left it (100), lags it on orders (95.6), or drops it to the intake in January (79.0) | R1 | Component 2 |
| R4 | Each industry's 2027 short-time hours as a per cent of contract hours: auto parts 8.61, machine tools 6.79, pumps 4.71, drives 1.61, bearings 1.41, rail vehicles 0.51, packaging 0.47 | modeling | the regulations' claim rule, the class limits and the order assumption | the figure matrix (pumps 4.60 to 4.91, machine tools 5.82 to 7.17) | unfinished chain: one judgment made and the other left files pumps at 0.93, or machine tools at 0.49 | R2, R3 | Ask 1 |
| R5 | The part of each from establishments with no claim in July to December 2026: machine tools 6.12, pumps 3.49, auto parts 1.50, bearings 0.68, drives 0.57, rail vehicles 0.51, packaging 0.23 | decomposition-attribution | the ledger's July to December rows | the figure matrix | method shortcut: a regression or a survival fit of first claims on the shortfall of work files pumps' part at 0.76 or 0.71 and machine tools' at 0.05 or 0.10 | R2, R3 | Ask 1 |
| R6 | The check on the establishments' own records: 2026 hours by industry from records to December 2025 with 2026 orders as booked; the estimate is off by 0.07 points of contract hours | validation | the 2026 rows themselves | under 0.2 points | self-confirming check: the claims-based routes back-test on years with almost no accounts running out and pass; this check scores them at 0.50 to 0.79 points | R2, R3 | Step-by-Step |
| R7 | What the national figure is made of, ranked: establishments claiming in December 1.51 per cent of contract hours, the change in output 1.16, the others at held output 0.77 | decomposition-attribution | the terms of reference's contributions table | 1.46 to 1.56, 1.11 to 1.23, 0.72 to 0.82 | dismissed evidence: sees machine tools delivering more than it books and keeps output where it is, so the change in output is 0.00 and the others at held output 0.00 | R2, R3 | Ask 2 |
| R8 | The industries named: auto parts, machine tools and pumps; bearings, drives, rail vehicles and packaging stay under the line | synthesis | the 3.0 per cent line | exact set | unfinished chain: names auto parts alone | R4 | Final Recommendation |

Carry-forward: S1 owns the balance in pumps' accounts (Component 1) and S2 owns machine tools' 2027 output (Component 2); of the 17 ask figures 13 fall with either stump (the share and the new-claimant part of pumps, machine tools, rail vehicles, auto parts, packaging and drives, and the change in output), 4 with S1 alone (bearings' two figures, the December claimants and the others at held output); the recommendation falls with either. Counts and bases (840 establishments, 192,657 workers, 759 claim rows, the class counts) are reflex work and go to the Step-by-Step only.

R2 sits upstream of five later results and so does R3: each of R4, R5 and R7 needs both, R6 scores both on 2026, and none of them is reached from R2 alone (with R2 right and R3 lost, machine tools files 0.49, 13 ask figures move and the call is wrong).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Working-time accounts between agreement limits, drawn before any claim | constructed (simulated process; the rule is filed in the regulations and the limits in the agreement) | no: every establishment in all seven industries; it moves 17 graded figures | modelling (the balance is in no file; hours worked show only at a limit) | modelling (a per-establishment fit on censored months, then a replay) | keep (S1) |
| Order books worked down at capacity | constructed (simulated process) | no: every establishment; books that last from a few weeks to more than a year across the industries | modelling (orders against deliveries, cumulated) | modelling (a stock with a fitted unrecorded outflow, run forward) | keep (S2) |
| Cancellations of booked orders, in lumps, at 1.5 to 4.6 per cent of the book a month | constructed (simulated process) | no: every industry | modelling (a book cumulated without them never empties in months output fell short) | modelling (a rate fitted by industry on those months) | keep (inside S2) |
| A share of hours that does not move with output, different in every establishment | constructed (simulated, normal around 0.30) | no: every establishment | modelling (the slope of hours on output within establishment) | modelling (own fit, or own level with a pooled share and a bound) | keep (inside S1) |
| Sector-wide order booms before the downturn in machine tools and rail vehicles, a 2020 dip, a 2021 to 2022 boom and a 2023 dip everywhere | constructed (simulated order process) | no: every industry carries dips and booms; they decide nothing alone | modelling (they are what the books are built from) | modelling (part of the book estimator) | keep (texture and input) |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 the linked establishment panel | Partly | Right | Right |
| R2 the balance in pumps' accounts | Missed | Missed | Right |
| R3 machine tools' 2027 output | Missed | Missed | Right |
| R4 each industry's 2027 share | Missed | Missed | Right |
| R5 the part from new claimants | Missed | Missed | Right |
| R6 the check on 2026 | Missed | Missed | Right |
| R7 what the national figure is made of | Missed | Missed | Right |
| R8 the industries named | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: task30/generator/core.py (corelib's rubric table on the world's arrays) until the build writes generator/effort.json for .claude/skills/stumping/effort.py.
Largest single hint: "output follows the order book, so cumulate orders less deliveries for every establishment"; rescues 2 of 8 results (R3 once the cancellations are fitted, and part of R6); on the reflex route the score moves from 9 to 19 and the call stays wrong.
Pair estimate: 9 on the house rubric for the careful but hurried pass (the reflex route), 7 on the v4-ECF rubric; a run that loses one stump alone earns 19 or 26 (24 or 35 on v4-ECF). Two partial routes priced off the lattice land the call with the accounts made in full: books cumulated without cancellations (77 and 75) and an output cut dated April (60 and 74); both are in the hand-back as thin spots.

## Stump core

Unobserved part: each industry's approved short-time hours in calendar 2027. No record holds 2027; within the record, no file holds an account balance, the hours an establishment worked outside the months its account sat at a limit, an order book, a cancellation or a capacity. Of the golden's 2027 hours, 3.49 of pumps' 4.71 points and 6.12 of machine tools' 6.79 come from establishments with no claim in July to December 2026.
Instruments: the claims ledger sees hours claimed, so it sees an account only once it is empty (read raw, the last three months carried: pumps 1.03, machine tools 0.29, auto parts 6.99); the payroll return sees overtime paid out, so it sees an account only while it is full (read raw it says pumps' accounts are full, 206.6 hours per worker); the production survey sees orders booked and output delivered and never the book or the cancellations (read raw, output lagged on orders: machine tools at 95.6 per cent of its second-half output). Each part of the estimand goes to the instrument that sees it: hours worked to the limit months, the balance to the replay between them, output to the book.
Referee: no slice observes 2027, and the months a class C account ran out are 5 in the whole record, so the call is forced by a falsification check on the members' own records and not by a calibration set: 2026 hours by industry back-cast from records to December 2025 with 2026 orders as booked. The golden is off by 0.07 points of contract hours; the rivals by 0.50 (cut-off), 0.55 (calibrated), 0.64 (direct), 0.65 (rigorous), 0.68 (hedge) and 0.79 (generous). The check does not cover the target: in 2026 the accounts that ran out were classes A and B in auto parts.
Strongest standard route: output lagged on 0 to 12 months of orders by industry with establishment effects, and a panel regression of claims on the shortfall of work and its run-up over 6, 12 and 24 months by agreement class; it files pumps 1.31, machine tools 0.09 and names auto parts alone (9 on the house rubric, 7 on v4-ECF).
Said out loud: S1, "a claim opens only when the working-time account is at its lower limit, so date each establishment's account", leaves fitting hours worked on output from the limit months of each establishment, pooling the share for establishments with too few such months under the bound the open spells give, replaying 840 accounts between their limits and running them forward (four steps; its one-step version, hours in proportion to output, names five industries and files 58.1 hours against 108.5). S2, "output follows the order book, not the month's orders", leaves estimating capacity, cumulating orders less deliveries, fitting the cancellation rate on the months a book was empty and running the book forward at the held intake (four steps; its one-step version, the book as booked, lands the call with machine tools at 3.92 and misses the output figure at 91.8 against 81.6).
Worth: S1 is worth 3.78 on pumps, 25.3 times the family's spread of 0.150 (band 4.60 to 4.91); S2 is worth 6.30 on machine tools, 8.5 times the family's spread of 0.745 (band 5.82 to 7.17).
Regimes: S1's assumption (hours follow output along a line the limit months identify) is checked on every establishment that has stood at both limits (111 have claimed at some time, nearly all have paid out overtime) and on the 2026 back-cast; it cannot be checked on class C accounts running out, which the record holds for one establishment; it opens pumps (105 of 120 establishments in class C). S2 is a second stump: its estimator (the book) is checked wherever a book ran out before 2027 and cannot be checked on machine tools' books, which were full through 2026; it opens machine tools and does not move the balance in pumps' accounts.
Sharp: S1: (1) its wrong route passes its own back-test, because through 2025 almost no account ran out and the 2026 run-outs are auto parts' classes A and B, which a regression on the run-up fits; (2) the right route commits to a line of hours on output identified only at the limits, stated and stood behind with the 2026 back-cast as evidence; (3) the evidence is three records at establishment-month grain (overtime, claims, output) plus the agreement's limits, and no plot of one file shows a balance; (4) the correction is not a constant: it adds 3.78 points in pumps, 1.02 in bearings, 2.38 in auto parts and 0.31 in packaging; (5) it owns the balance in pumps' accounts and moves 17 graded figures. S2: (1) its wrong route reproduces what every recent month shows (machine tools at capacity, two establishments claiming) and a lag of output on orders fits the record; (2) the right route commits to a book nobody recorded, with a cancellation rate fitted on the months it was empty; (3) the evidence is orders against deliveries cumulated per establishment, never visible in either series alone; (4) the correction differs by industry: output falls to 81.6 per cent in machine tools and holds in rail vehicles, whose books outlast the year, so dropping output to the intake at once names rail vehicles (4.55); (5) it owns machine tools' 2027 output and moves 13 ask figures. Read together, the two sentences still leave both estimators to build.
Earns: a run that loses only S1 earns 19 on the house rubric and 24 on v4-ECF; only S2, 26 and 35; the reflex route 9 and 7, landing no figure and no sentence; the rigorous standard route 9 and 7; the run routes 9 to 22 and 7 to 18. S1 fixed alone on the reflex route earns 26, S2 fixed alone 19.

The core, as core.py prints it:

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| auto_parts | 3 | 8.613 | 0.095 | 6.23 | 6.989 | 6.889 | forced |
| bearings | 3 | 1.405 | 0.0445 | 0.3899 | 0.5094 | 0.5255 | forced |
| drives | 3 | 1.611 | 0.0112 | 0.3113 | 0.5116 | 0.3662 | forced |
| machine_tools | 3 | 6.79 | 0.745 | 0.1469 | 0.2939 | 0.0882 | S2 |
| packaging | 3 | 0.4666 | 0.0601 | 0.1619 | 0.2084 | 0.1505 | forced |
| pumps | 3 | 4.708 | 0.15 | 0.9253 | 1.033 | 1.306 | S1 |
| rail_vehicles | 3 | 0.5144 | 1.15 | 0 | 0 | 0.004817 | forced |

corelib marks five members forced: no single stump moves their call. Machine tools' share falls with either stump (0.71 with S1 lost, 0.49 with S2 lost); its own figure, the 2027 output, falls with S2 alone.

| Run route | Call | auto_parts | bearings | drives | machine_tools | packaging | pumps | rail_vehicles |
|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 7.656 | 1.058 | 0.6348 | 0.2245 | 0.1626 | 1.48 | 0 |
| cutoff | wrong | 7.754 | 3.72 | 1.34 | 0.7076 | 0.3858 | 0.9978 | 0 |
| generous | wrong | 14.21 | 5.34 | 3.185 | 6.839 | 1.151 | 13.49 | 0.4669 |
| hedge | wrong | 6.23 | 0.3899 | 0.3113 | 0.1469 | 0.1619 | 0.9253 | 0 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| c_bal_pumps | components | no | 108.5 | 104.5 to 112.5 | moves | - | lost |
| c_out_machine_tools | components | no | 81.6 | 80.6 to 84.13 | - | moves | lost |
| pumps | asks | no | 4.708 | 4.598 to 4.909 | flips | moves | lost |
| new_pumps | asks | no | 3.485 | 3.378 to 3.672 | moves | moves | lost |
| bearings | asks | no | 1.405 | 1.394 to 1.461 | moves | - | lost |
| new_bearings | asks | no | 0.6777 | 0.6277 to 0.7298 | moves | - | lost |
| machine_tools | asks | no | 6.79 | 5.819 to 7.174 | flips | flips | lost |
| new_machine_tools | asks | no | 6.117 | 5.146 to 6.502 | moves | moves | lost |
| rail_vehicles | asks | no | 0.5144 | 0.2255 to 1.947 | moves | moves | lost |
| new_rail_vehicles | asks | no | 0.5144 | 0.2255 to 1.947 | moves | moves | lost |
| auto_parts | asks | no | 8.613 | 8.571 to 8.735 | moves | moves | lost |
| new_auto_parts | asks | no | 1.502 | 1.452 to 1.552 | moves | moves | lost |
| packaging | asks | no | 0.4666 | 0.3902 to 0.4883 | moves | moves | lost |
| new_packaging | asks | no | 0.2318 | 0.1566 to 0.2818 | moves | moves | lost |
| drives | asks | no | 1.611 | 1.601 to 1.627 | moves | moves | lost |
| new_drives | asks | no | 0.5691 | 0.5191 to 0.6191 | moves | moves | lost |
| cz_claiming | asks | no | 1.513 | 1.463 to 1.563 | moves | - | lost |
| cz_accounts | asks | no | 0.7715 | 0.7215 to 0.8215 | moves | - | lost |
| cz_books | asks | no | 1.163 | 1.113 to 1.228 | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 19 | 24 |
| S2 lost alone | wrong | 26 | 35 |
| reflex route (every stump lost) | wrong | 9 | 7 |
| rigorous standard route | wrong | 9 | 7 |
| calibrated run route | wrong | 9 | 10 |
| cutoff run route | wrong | 16 | 15 |
| generous run route | wrong | 22 | 18 |
| hedge run route | wrong | 9 | 7 |

Likeliest recorded run route per stump, every reflex in precedents.json granted to the careful pass, with its miss on the member the stump opens in battery spreads:

| Stump | Likeliest route | Files on its member | Miss in battery spreads |
|---|---|---|---|
| S1 (pumps, spread 0.150) | a panel regression of claims on the shortfall of work and its run-up by agreement class (L39, with the lag fit R50 granted), or a survival curve of time to first claim | 1.31, or 1.48 | 22.7 or 21.6 under the golden; 11.3 or 10.1 under the line |
| S2 (machine tools, spread 0.745), the book not conceived | output held at its July to December average (N28, L65), or lagged on orders | 0.49, or 0.09 | 8.5 or 9.0 under the golden; 3.4 or 3.9 under the line |
| S2, the book conceived and rolled forward from the two recorded flows (R82 and R75 granted), cancellations left out | the book as booked | 3.92 | 3.8 under the golden, and 1.2 over the line: the member lands, the output figure (91.8), machine tools' two row figures, rail vehicles' two and the change in output are lost |

Partial routes core.py prices beside corelib's (one stump handled by a half measure or a cut rule while the other is right, or both by half measures), house and v4-ECF:

- lag output with the golden accounts: call wrong, house 19, v4-ECF 29; lands c_bal_pumps, cz_claiming, cz_accounts
- books without cancellations: call right, house 77, v4-ECF 75; lands c_bal_pumps, pumps, new_pumps, bearings, new_bearings, rail_vehicles, new_rail_vehicles, auto_parts, new_auto_parts, packaging, new_packaging, drives, new_drives, cz_claiming, cz_accounts
- the golden accounts, output held at December: call wrong, house 32, v4-ECF 45; lands c_bal_pumps, pumps, rail_vehicles, new_rail_vehicles, packaging, new_packaging, new_drives, cz_claiming, cz_accounts
- the golden accounts, output held at the last quarter: call wrong, house 52, v4-ECF 56; lands c_bal_pumps, pumps, new_pumps, bearings, new_bearings, rail_vehicles, new_rail_vehicles, auto_parts, new_auto_parts, packaging, new_packaging, cz_claiming, cz_accounts
- one hours line per industry: call right, house 44, v4-ECF 46; lands c_out_machine_tools, rail_vehicles, new_rail_vehicles, auto_parts
- one hours line per industry, output held: call wrong, house 16, v4-ECF 12; lands auto_parts, new_auto_parts
- one hours line per industry, books without cancellations: call wrong, house 16, v4-ECF 15; lands rail_vehicles, new_rail_vehicles, auto_parts
- hours in proportion to output, output held: call wrong, house 16, v4-ECF 12; lands rail_vehicles, new_rail_vehicles
- one account per industry and class: call wrong, house 26, v4-ECF 29; lands c_out_machine_tools, rail_vehicles, new_rail_vehicles
- the golden accounts, output by the intake threshold: call wrong, house 52, v4-ECF 56; lands c_bal_pumps, pumps, new_pumps, bearings, new_bearings, auto_parts, new_auto_parts, packaging, new_packaging, drives, new_drives, cz_claiming, cz_accounts
- the golden accounts, output by the intake threshold from April: call right, house 60, v4-ECF 74; lands c_bal_pumps, c_out_machine_tools, bearings, new_bearings, rail_vehicles, new_rail_vehicles, packaging, cz_claiming, cz_accounts
- the golden accounts, output by the intake threshold from July: call wrong, house 32, v4-ECF 40; lands c_bal_pumps, bearings, new_bearings, rail_vehicles, new_rail_vehicles, cz_claiming, cz_accounts
- the golden accounts, output by the intake threshold from October: call wrong, house 26, v4-ECF 35; lands c_bal_pumps, bearings, new_bearings, cz_claiming, cz_accounts
- the golden books, claims by the slack threshold at 1.0: call wrong, house 26, v4-ECF 35; lands c_out_machine_tools, auto_parts, packaging, new_packaging, cz_claiming
- the golden books, claims by the slack threshold at 1.5: call wrong, house 26, v4-ECF 32; lands c_out_machine_tools, packaging, new_packaging, cz_claiming
- the golden books, claims by the slack threshold at 2.5: call wrong, house 19, v4-ECF 29; lands c_out_machine_tools, bearings, cz_claiming
- the golden books, claims by the survival calibration: call right, house 44, v4-ECF 46; lands c_out_machine_tools, auto_parts, packaging, new_packaging
- the golden books with the panel regression of claims: call wrong, house 26, v4-ECF 29; lands c_out_machine_tools, packaging, new_packaging
- the golden books with the pooled panel regression: call wrong, house 39, v4-ECF 45; lands c_out_machine_tools, machine_tools, new_machine_tools, rail_vehicles, new_rail_vehicles, packaging, new_packaging, new_drives, cz_accounts
- run route setting, cutoff: call wrong, house 16, v4-ECF 15; lands packaging, new_packaging, cz_claiming
- run route setting, cutoff:span 1.0: call wrong, house 16, v4-ECF 18; lands auto_parts, packaging, new_packaging, cz_claiming
- run route setting, cutoff:span 2.5: call wrong, house 9, v4-ECF 12; lands bearings, cz_claiming
- run route setting, cutoff:from April: call wrong, house 26, v4-ECF 32; lands c_out_machine_tools, packaging, new_packaging, cz_claiming
- run route setting, generous:lag output: call wrong, house 9, v4-ECF 7; lands nothing
- run route setting, calibrated:panel pooled over industries: call wrong, house 9, v4-ECF 10; lands cz_accounts

The worst of them at the frozen seed is the book as booked with the accounts made in full: the call lands, 77 and 75. An output cut that drops establishments booking under nine tenths of their output to the intake lands the call when dated April (60 and 74) and files a wrong call when dated January (rail vehicles named), July or October (machine tools missed). One hours line per industry with the golden books lands the call at 44 and 46.

Last line: `CORE PASS level 4  task30 architecture 2`

## Stump factorial

Reflex route: every file cleaned and linked, versions resolved, the regulations and the agreement read; then 2027 claims projected from the claims record itself (today's claimants keep claiming and claim further lost hours in proportion, the rest keep absorbing) with output held at its July to December average. It names auto parts alone, with pumps at 0.93 and machine tools at 0.15.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 the hours standing in each working-time account, from hours worked fitted on output in the months the account stood at a limit, replayed to the month it reaches the lower limit | stump | carries today's claiming pattern forward, or pools a claim propensity over establishments (a regression on the run-up, a survival curve) | N13, L39, L63 | auto parts alone: pumps falls to 0.93 and machine tools to 0.71; 17 graded figures move | pumps returns at 4.03 but machine tools stays at 0.49, two industries of three named; R2 rescued, 26 on the house rubric | no: the coded one-step version (hours in proportion to output, run against the limits) names five industries and files 58.1 hours against 108.5 |
| S2 the work standing in each order book, from orders less deliveries less fitted cancellations, run forward to the month output falls to the intake | stump | holds output at its recent level with the intake held, or lags it on orders | N28, L65, L63 | auto parts and pumps: machine tools falls to 0.49; 13 ask figures move | machine tools stays at 0.71 and pumps at 0.93 because nothing dates the accounts, auto parts alone; R3 rescued, 19 on the house rubric | no for its figures: the coded one-step version (the book as booked) files output at 91.8 per cent against 81.6 and machine tools at 3.92 against 6.79; yes for the member, which lands at 1.2 spreads over the line |
| J3 identifiers, decision and filing versions, units and imputed months reconciled | reflex | done by every run | R01, R02 | same call | - | - |
| J4 a lagged or trailing fit of claims or output on orders | reflex | fitted by a careful run and back-tested | R50, R49 | same call (it is the rigorous route's own tool and files auto parts alone) | - | - |
| J5 a stock rolled forward once both of its flows are recorded and it has been named | reflex | done by a run that has conceived the stock | R82, R75 | same call for the accounts (their flows are not recorded); for the books it is the partial route priced above | - | - |

Level: 4. Two necessary stumps, none sufficient, on two axes (when, what); two distinct wrong calls among the single drops and four more among the run routes and the far sides (five industries; auto parts with bearings; four with bearings; four with rail vehicles).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| pumps | 4.71, 1.71 over the line | 0.150 | 0.93, wrong: left off | 1.03, wrong: left off | S1 |
| machine tools | 6.79, 3.79 over | 0.745 | 0.15, wrong: left off | 0.29, wrong: left off | S2 (0.49 with S2 lost; its share also falls with S1 lost, 0.71) |
| auto parts | 8.61, 5.61 over | 0.095 | 6.23, right side | 6.99, right side | forced |
| bearings | 1.41, 1.59 under | 0.0445 | 0.39, right side | 0.51, right side | forced (named by the generous and cut-off routes, 5.34 and 3.72) |
| drives | 1.61, 1.39 under | 0.0112 | 0.31, right side | 0.51, right side | forced (named by the generous route, 3.19) |
| rail vehicles | 0.51, 2.49 under | 1.15 | 0.00, right side | 0.00, right side | forced (named when output drops to the intake at once, 4.55) |
| packaging | 0.47, 2.53 under | 0.0601 | 0.16, right side | 0.19, right side | forced |

Direct route: for each industry the pack's most direct evidence is the claims ledger itself, the last three months' approved hours carried through 2027 as a share of contract hours; it files auto parts 6.99, pumps 1.03, bearings 0.51, drives 0.51, machine tools 0.29, packaging 0.19 and rail vehicles 0.00, and names auto parts alone.

## Data provenance

Source: generated by the generator from a simulated process (dataset-generation section 2); core.py's `build(seed)` and `simulate` are the process and the build writes every file from their arrays.
Behaves like the real thing: establishments book orders with their own level, a 2020 dip, a 2021 to 2022 boom, a 2023 dip, serially correlated noise and, in machine tools and rail vehicles, a sector-wide boom before a downturn that starts in each establishment's own month; output is the smaller of capacity and the work in hand; booked orders are cancelled in lumps; hours follow output with an establishment's own fixed share and noise; the account takes the difference to contract hours between its class limits, overflows into paid overtime and underflows into claims. No effect is placed only where it decides a result.
Genuine patterns: (1) overtime paid out in most establishment-months of the boom years and almost none once orders fall (2) claims clustered in auto parts' 2026 downturn, starting earlier in class A than in class B (3) deliveries above orders for months on end in machine tools and rail vehicles after their booms (4) a long right tail of establishment size and dispersed output per worker.
Problems by process: identifiers re-keyed at re-registration and site mergers (the ledger and the payroll return key on employer number and site, the survey on its unit number); claim decisions corrected after audit and payroll returns amended (both versions on file); overtime in days in some payroll systems; heads in the payroll return against full-time equivalents in the survey; late survey months imputed by the statistics office and flagged.
Breadth: 840 establishments and 192,657 workers in seven industries over 96 months; 80,640 payroll rows and 80,640 survey rows before versions; 54,563 establishment-months with overtime paid out and 759 with a claim; three agreement classes (301, 336 and 203 establishments).

## Template check

Chain signature: assembly-reconciliation, missingness-measurement, forecasting, modeling, decomposition-attribution, validation, decomposition-attribution, synthesis
Question form: which (what will drive short-time work, and which industries it takes to the line), with a committed figure asked for every industry
Nearest build: task6 v2 (lineage) at driver similarity 0.07 (how far each area's stock has fallen, seen through collection records), then task12, task8 v7 (lineage) and task5 v1 (lineage) at 0.05; task18 shares the answer shape (ranked causes), with its weight on investigation and a different chain. No build on file dates a threshold event from a bounded private buffer seen only at its limits, or builds a backlog with a fitted unrecorded outflow.

## Frontier check

Precedents: R2, R4, R5 and R7 (S1) rest on N13, L39 and L63 (the latest observed rate taken as the state at the decision date; one pooled effect held flat while each unit moves along the state it depends on; one step fitted and the other input left at today's level); R3, R4 and R7 (S2) rest on N28, L65 and L63 (inputs another process re-sets held at their latest values; a flat level held for the forward year after the driver was noted).
Shallow path checks: the claims-based routes pass their own back-test on 2025 and reproduce auto parts' 2026 rise; the lag of output on orders fits the record because machine tools' books never ran out inside it. The check of another kind is the 2026 back-cast by industry from records to December 2025: the estimate is off by 0.07 points and the shallow paths by 0.50 to 0.79.
Assumption made false: "establishments not claiming today will not claim" and "output stays where the held intake leaves it today"; the world makes the first false because a claim opens only when an account is empty and 105 of 120 pumps establishments are drawing deep class C accounts, and the second because machine tools delivers a quarter more than it books and its books run out during 2027. Both are testable from another file: overtime and claims against output, and orders against deliveries.
Forcing: the line is 3.0 per cent; the golden family (20 variants) keeps pumps at 4.65 or more, machine tools at 6.04 and auto parts at 8.60, and keeps bearings at 1.45 or less, drives 1.62, rail vehicles 1.66 and packaging 0.47 (nearest 1.34 under the line; nearest over it pumps at 1.65). On the other side the shortcuts cross the line both ways: left off (pumps 0.93 to 1.48, machine tools 0.09 to 0.71) and added (bearings 3.72 to 5.34, drives 3.19, rail vehicles 4.55).
Noun swap: nearest by driver is task6 v2 (lineage, 0.07), a stock seen through collection records; swap its nouns in and there is no bounded account whose limits censor the record and no claim that opens at a floor. ag_task1 carries stock_flow_accounting first on a volatility forecast; the two drivers sit at 0.05 or less and share no mechanism slug.
Closed strategies: both stumps sit next to "the projection holds fixed something the change will move" (fix already used: carry the knock-on through period by period). S1 estimates, beyond that fix, the state the carry-through needs and no file holds: hours worked identified only in the months an account sat at a limit, fitted per establishment, pooled under a bound for the rest, and replayed; a carry-through from today's level cannot be run without it. S2 estimates the book from two recorded flows and an outflow nobody records; the carry-through alone (the book as booked) files the output figure 10 points off, and it is next to the card more closely than S1 (stated in the hand-back). Neither is a gross-up by a recording share, a factor from checked cases, a restated basis, a margin on a curve, a without-it baseline or a held-out score. The one closed lesson on the card (censoring of open spells) is a supporting step whose omission leaves the call standing.
Decisive steps: S1 owns "pumps' working-time accounts hold 108.5 hours per worker at the end of 2026" (prompt: "the average balance of pumps' working-time accounts at the end of 2026, in hours per worker"; evidence: overtime paid out in the payroll returns, hours claimed in the ledger, output in the survey, limits in the agreement). S2 owns "machine tools' monthly output in 2027 is 81.6 per cent of its July to December 2026 average" (prompt: "machine tools' monthly output in 2027 as a percent of its July to December 2026 average"; evidence: orders booked and output delivered in the survey). Left out alone: without S1 the balance is 206.6, pumps 0.93 and the call auto parts alone; without S2 the output figure is 100, machine tools 0.49 and the call auto parts and pumps. Left out together: 206.6 and 100, pumps 0.93, machine tools 0.15, auto parts alone.
Run routes: generous (hours in proportion to output and the books as booked, every correction at full strength) names auto parts, bearings, drives, machine tools and pumps; calibrated (a survival curve of time to first claim on the run-up per unit of account room, the still-absorbing kept as censored, output lagged on orders) names auto parts alone with pumps at 1.48; hedge (the reflex figure central, the rest as a sensitivity) names auto parts alone; cut-off (a claim starts once the run-up passes one and a half times the account's room) names auto parts and bearings. Five further settings (the room multiple at 1.0 and 2.5, the cut from April, the generous route with lagged output, the calibration pooled over industries) each file a wrong call.
Validation handles: the claims ledger alone gives S1 no handle (759 claim rows, 5 of them in class C); with the payroll return and the survey the 2026 back-cast scores a method on classes A and B and says nothing on class C running out. The survey alone gives S2 no handle on machine tools (no book of its ran out after its boom); the months output fell short elsewhere identify the cancellation rate. No file holds a balance, a book or 2027.
Forward window: calendar 2027 is not the record's own mean or last level restated: 3.49 of pumps' 4.71 points and 6.12 of machine tools' 6.79 come from establishments with no claim in the last six months of the record, and machine tools' output falls to 81.6 per cent of a level it held through December.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | short-time hours | hours as first claimed; hours as finally approved | as finally approved (the corrected decision where there is one) | a filed sentence in the terms of reference |
| SF2 | contract hours | full-time equivalents times 150 hours a month; heads times 150; hours paid | full-time equivalents times 150 | a filed sentence in the terms of reference and the agreement's working-time annex |
| SF3 | the workforce for 2027 | the December 2026 workforce; the 2026 average | December 2026 | a filed sentence in the terms of reference |
| SF4 | reaching the line | 3.0 per cent or more; over 3.0 | 3.0 per cent or more | a filed sentence in the terms of reference and the prompt; no member is within 1.3 of the line |
| SF5 | order intake held | each establishment's own average of July to December 2026; the industry's average; the December level | each establishment's own six-month average | a filed sentence in the terms of reference and the prompt |
| SF6 | no claim in those six months | no approved hours in any month from July to December 2026; none in December | none in any of the six months | the prompt's own words |
| SF7 | claiming in December | approved hours in December 2026; a claim filed in December for an earlier month | approved hours for December 2026 | a filed sentence in the terms of reference (hours belong to the month not worked) |
| SF8 | the contributions | December claimants at held output, then the others at held output, then the difference to expected hours; another order | the terms of reference's order | a filed sentence in the terms of reference (the contributions table) |
| SF9 | output stayed at its July to December level | each establishment's own average monthly output of the six months; its December output | its own six-month average | a filed sentence in the terms of reference |
| SF10 | the average balance per worker | total hours standing over total workforce; the mean of establishment balances | total over total | a filed sentence in the terms of reference (an industry figure per worker is total over total) |
| SF11 | the sign of a balance | hours credited less hours drawn, negative when drawn; hours above the lower limit | credited less drawn | a filed sentence in the agreement's working-time annex |
| SF12 | output | at constant prices as the survey holds it, summed over establishments; deflated again; an index of unweighted establishment ratios | the survey's constant-price values, summed | a filed sentence in the data dictionary and the terms of reference |
| SF13 | expected hours | the expectation, with no month-to-month noise drawn; one simulated year | the expectation | a filed sentence in the terms of reference ("expected") |
| SF14 | an industry | the establishment register's industry code; the survey's activity code | the register's code | a filed sentence in the terms of reference; the two agree for every establishment |
| SF15 | a month at an account limit | overtime paid out, or hours claimed, in this and the previous month; in three consecutive months | two consecutive months | same call, asserted in checks.py on every graded figure (battery) |
| SF16 | an establishment's own hours line | from 2 or more months at each limit; from 3; from 5 | 2 or more | same call (battery) |
| SF17 | the share for establishments without their own line | the median of class A's own fits in the industry, bounded by the open spell; the mean; size-weighted; classes A and B; every class; no bound | the bounded median of class A | same call (battery, six variants) |
| SF18 | capacity | the highest monthly output on record; the 99th percentile; the 98th | the highest | same call (battery) |
| SF19 | a book taken as empty | output under 98.5 per cent of capacity; under 97.5; under 99 | 98.5 | same call (battery) |
| SF20 | the cancellation rate | fitted by industry; one rate for all; by the median establishment's fit | by industry | same call (battery) |
| SF21 | an account's state before its first month at a limit | half its upper limit in January 2019; empty of credit; full; set only at the last limit month | half, reset at every limit month | same call (battery, three variants) |
| SF22 | agreement class over time | the register's class for the whole period; a class that changes | one class | named data: the agreements register holds one class and one accession date before 2019 for every establishment |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| The line | 3.0 per cent of contract hours, reached or passed | review_terms_of_reference_2027 (.pdf), the naming section |
| The contract month | 150 hours per full-time equivalent | engineering_industries_agreement_working_time (.docx), section on working time |
| The account limits by agreement class | A 40 hours drawn to 60 credited; B 80 to 120; C 160 to 240, per worker | engineering_industries_agreement_working_time (.docx), the limits table |
| When a claim may open, and what happens above the upper limit | only for months the accounts stand at the lower limit; hours above the upper limit are paid out as overtime in the month | short_time_allowance_regulations (.pdf) and the agreement's working-time annex |
| Each establishment's agreement class | one of A, B, C | agreements_register.csv |
| The order assumption | each establishment's order intake at its July to December 2026 average | review_terms_of_reference_2027 (.pdf) and the prompt |
| The 2027 workforce | December 2026 full-time equivalents | review_terms_of_reference_2027 (.pdf) |
| The contributions table | December claimants at held output; the others at held output; the difference to expected hours | review_terms_of_reference_2027 (.pdf) |
| Months at a limit | two consecutive months of overtime paid out, or of hours claimed | estimator family, measured spread (three months in the battery) |
| Own hours line | 2 or more months at each limit | estimator family, measured spread (3 and 5 in the battery) |
| The pooled share and its bound | the median of class A's own fits in the industry, bounded by the open spell | estimator family, measured spread (mean, size-weighted, classes A and B, every class, no bound) |
| Capacity | the highest monthly output on record | estimator family, measured spread (99th and 98th percentile) |
| A book taken as empty | output under 98.5 per cent of capacity | estimator family, measured spread (97.5 and 99) |
| The cancellation rates | fitted by industry: 3.25 per cent of the book a month in five industries, 5.25 in machine tools, 1.5 in rail vehicles | estimator family, measured spread (one rate for all, the median establishment's fit) |
| The account's state before its first limit month | half its upper limit, reset at every limit month | estimator family, measured spread (empty, full, last limit month only) |

Variant battery: 20 variants (three months at a limit; own fit from 3 or from 5 months of each kind; the industry share pooled by mean or by size; capacity at the 99th or the 98th percentile; a book empty under 97.5 or under 99 per cent; one cancellation rate for all; the rate by the median establishment's loss; the industry share from classes A and B or from every class; no bound from the accounts not yet empty; no bound and pooled by mean; accounts starting empty of credit or full; the state set at the last limit month only; three months with the 99th percentile; pooled by mean with one rate), every one run in core.py; all 20 file one answer, auto parts, machine tools and pumps.

## Closure table

| Axis | Closure |
|---|---|
| 1 population | C2: every establishment of the seven industries on the December 2026 register, filed in the terms of reference |
| 2 unit of account | C2: the establishment, summed to the industry; hours per worker times workforce |
| 3 attribution window | C2: calendar 2027; hours belong to the month not worked (filed) |
| 4 as-of dating | C2: records through December 2026; the order assumption fixes the forward intake (filed) |
| 5 version basis | C2: the corrected claim decision and the amended payroll return, by the data dictionary's filed rule |
| 6 denominator | C2: December 2026 full-time equivalents times 150 hours times 12; all seven industries for the national figure (filed) |
| 7 weighting | C2: hours and workforce summed, so every share is workforce-weighted; output summed at constant prices (filed) |
| 8 window length | C1: the record from January 2019; the account's starting state and the limit-month conventions file the same call (battery) |
| 9 boundary inclusivity | C2: 3.0 per cent or more is named (filed); no member within 1.3 of the line |
| 10 rounding path | C3: figures are stated in the answer blocks at the precision their bands carry; no rounding decides a member |
| 11 tie-break | C4: no tie; the nearest member is 1.34 from the line against a widest family move toward it of 1.15 |
| 12 maturity and censoring | C2: accounts still being drawn at December 2026 are run forward under the held intake; no claim is assumed to have a maximum duration inside 2027 (filed: the allowance period exceeds twelve months) |
| 13 order of operations | C2: hours are projected establishment by establishment and then summed; the contributions are taken in the filed order |
| 14 row order | C4: no result depends on row order |
| 15 duplicate resolution | C2: one decision per establishment-month after versions; one payroll row and one survey row per establishment-month |
| 16 identity normalisation | C2: the crosswalk maps survey unit numbers to employer number and site, with mergers chained by predecessor |
| 17 netting against gross | C2: short-time hours are gross approved hours; overtime paid out in another month is not netted against them (filed) |
| 18 dimensional units | C2: hours per worker and per month; overtime days converted at the agreement's 7.5 hours; output in thousand EUR at constant prices |
| 19 code and status semantics | C2: decision version, filing version, unit and imputation flags are defined in the data dictionary |
| 20 integerisation | C3: no integer step decides anything; workers enter as full-time equivalents |
| 21 clause scope | C2: the review covers the seven manufacturing industries the terms of reference list |
| 22 forward window contents | C2: 2027 holds the held intake, the December workforce and no new agreement; nothing after December 2026 is observed |

## Literal reader

The prompt: an industry is named when its short-time hours in 2027 are 3 percent of contract hours or more, with every establishment's order intake held at its July to December 2026 average; for every industry the 2027 short-time hours as a percent of contract hours and the part of them from establishments with no claim in those six months; the national figure split into establishments claiming in December, the others if output stayed at its July to December level, and the change in output, ranked, in percent of contract hours; the average balance of pumps' working-time accounts at the end of 2026 in hours per worker; machine tools' monthly output in 2027 as a percent of its July to December 2026 average. Read word for word with the terms of reference's definitions, each of these is one of core.py's graded figures: the seven shares and seven new-claimant parts (Ask 1), the three contributions (Ask 2), and the two step figures (Components 1 and 2). Nothing in the prompt or the documents names how hours worked, a balance, a book or a cancellation rate is to be obtained, and nothing points away from them: the regulations say plainly that a claim opens only at the account's lower limit.

## Prompt contract

A voice rewrite must keep: the question first (what will drive short-time work in 2027 and which industries it takes to the line); 3 percent of contract hours or more; that every establishment's order intake is held at its July to December 2026 average; for every industry the 2027 short-time hours as a percent of contract hours and the part from establishments with no claim in those six months; the national figure split three ways and ranked, in percent of contract hours, with the three parts worded as establishments claiming in December, the others if output stayed at its July to December level, and the change in output; the average balance of pumps' working-time accounts at the end of 2026 in hours per worker; machine tools' monthly output in 2027 as a percent of its July to December 2026 average; a spreadsheet and a few slides. It must not add: a method, the words order book, backlog, cancellation, capacity or hours worked, a file name, a role, a count of industries or establishments, a rounding instruction, or any sentence on what the records do not hold.

## Build brief

World: Velmark (an invented Nordic republic in the euro area, Swedish-style names; the six people above staff the Labour Agency's analysis unit and its management group). The Velmark Labour Agency pays a short-time allowance for hours an establishment cannot employ its workers. Under the Short-Time Allowance Regulations an establishment may claim only for months in which the working-time accounts of its workers stand at the lower limit of its agreement class; under the Engineering Industries Agreement hours above the 150-hour contract month are credited to the account up to the class's upper limit and paid out as overtime beyond it, and hours below it are drawn from the account down to the lower limit. Each December the Agency's review names for the coming year every industry whose expected short-time hours reach 3.0 per cent of contract hours, with each establishment's order intake held at its average of the last six months. Seven manufacturing industries (pumps, bearings, machine tools, rail vehicles, auto parts, packaging machinery, electric drives), 120 establishments each, 192,657 workers, January 2019 to December 2026. The records are the Agency's claims ledger, the Revenue Agency's monthly payroll returns and Statistics Velmark's monthly production survey; the review is dated December 2026 and nothing in the pack is dated later.
Frozen: everything in core.py: SEED 30212, C 150, LINE 3.0, T0 96, H 12, the CLASSES limits, the PAR table (class mix, share hit, onset month, depth, order boom, the output at which hours equal contract hours, cancellation rate, by industry), the process in `build` and `simulate` (order paths with their dips, booms and serially correlated noise; lumpy cancellations; hours noise of 1.2 per cent; the fixed share of hours normal around 0.30; workforce lognormal with median 200; output value per worker lognormal with spread 0.2), the golden's conventions in `r_golden`, `flowfit`, `books`, `balance` and `project`, the 20 variants, the figure definitions in `figures` and their bands. The generator is written around core.py and imports its arrays; no dial, noise level, class limit or convention is moved, and anything that would move a figure in `## Stump core` goes back to the architect.
Files: (1) short_time_allowance_regulations (.pdf): the allowance's rules in plain words and nothing else: who may claim, that a claim may be made only for months the working-time accounts stand at the lower limit of the agreement class, that hours belong to the month not worked, the allowance period (longer than twelve months), corrections after audit. (2) engineering_industries_agreement_working_time (.docx): the contract month of 150 hours, the three agreement classes with their account limits, the balance defined as hours credited less hours drawn per worker, pay-out of hours above the upper limit as overtime in the month, an overtime day counted as 7.5 hours. (3) review_terms_of_reference_2027 (.pdf): business definitions only: the seven industries; the line (3.0 per cent or more); short-time hours as finally approved; contract hours (December 2026 full-time equivalents times 150 times 12 for 2027); the order assumption (each establishment's order intake at its July to December 2026 average); expected hours; the contributions table (December claimants at each establishment's own average July to December output, the other establishments at that output, the difference to expected hours); an industry figure per worker as total over total; output as the survey's constant-price values summed. (4) claims_ledger.csv: one row per decision: employer number, site, month not worked, hours approved, workers covered, decision version and date; 759 establishment-months before corrections. (5) payroll_returns_monthly.csv (large, 80,640 establishment-months plus amended filings): employer number, site, month, heads, full-time equivalents, contract hours, overtime paid out with its unit, filing version. It holds no hours worked and no account balance. (6) production_survey_monthly.csv (large, 80,640 unit-months): survey unit number, month, orders booked and output delivered in thousand EUR at constant prices, full-time equivalents, an imputation flag. It holds no order book, no backlog, no cancellations, no capacity and no utilisation. (7) agreements_register.csv: employer number, site, agreement class, accession date (all before 2019). (8) establishment_register.csv: employer number, site, industry code, county, founding year, enterprise number. (9) survey_unit_crosswalk.csv: survey unit number to employer number and site with validity dates and predecessors. (10) data_dictionary.xlsx: every field of every file, the version rules, units and flags, and that survey values are at constant prices; fields only, never process. (11) and (12) two unlabelled distractors that look relevant and are unused: registered unemployment by county and month, and vacancy notifications by industry and month; a third is welcome (apprenticeship grants by establishment). Workforce may drift slowly around core.py's value as long as the December 2026 full-time equivalents equal core.py's `N`; every per-worker series is core.py's.
Never filed: an account balance at any date or grain; hours actually worked at any grain (establishment, industry, a labour force survey series); an order book, backlog, unfilled orders, months of work in hand or lead time; a cancellation count or rate; capacity, utilisation or a "normal" output; a fixed or overhead share of labour; a forecast, a draft list, a prior review's figures or method, or any sentence on how long accounts or books last, on output following orders with a lag, or on which establishments are close to claiming. The documents describe fields and business definitions, never an estimation step. No file name or sheet names a trap.
Goldens: velmark_short_time_review_2027.xlsx (first sheet: the industries named, with each industry's 2027 share against the line; a sheet of the seven industry rows with the share and the part from establishments with no claim in July to December 2026; a sheet with the three contributions ranked, the balance in pumps' accounts and machine tools' 2027 output; the 2026 back-cast by industry as the check) and velmark_short_time_review_2027.pptx (a few slides: the named industries, the ranked contributions as one chart, the two step figures, the check). Every figure is core.py's `figures` on the cut pack, one set of numbers in both files. The answer blocks state the two components as figures with their bands (108.5 hours per worker, 104.5 to 112.5; 81.6 per cent, 80.6 to 84.1), Ask 1 as the fourteen industry figures, Ask 2 as the three contributions; counts and bases go to the Step-by-Step only.
Free: file names beyond the two deliverables and the genres of the three documents; the people's roles; establishment names, counties, employer-number formats; the distractors' content; the amount of version and unit mess (it must stay neutral: `checks.py` asserts every graded figure is unchanged when the mess is resolved by the dictionary's rules); headcount drift; charts and layout of the goldens.

## Tried and rejected

- Worlds rejected on paper before this one: a corporate tax cash shortfall, an outlet price pipeline, mirror-trade gaps, a vacancy register, informality, movers between regions, recall of laid-off workers, employer-employee job flows, short-time work entitlement, a price observatory's margins, local business tax multipliers, chain-linked contributions, wage-agreement resets; each decided on a closed card or on a mechanism of the world.
- An all-manufacturing 2027 price as S1's component: the half blend lands it, errors cancelling across industries.
- The over-controlled fit (own exports as the demand control) as a third stump: a closed card (a co-occurring change) and a reflex.
- The joint demand fit with openness as a deciding step: two closed cards; kept as the supporting result R2.
- An asymmetric response as a third stump: one residual plot shows it, a mechanism of the world.
- Deflated turnover, an endogenous margin with a contract-timing instrument, production-network propagation and firm exit as stumps: an unpinned deflator, the field's textbook chain, no record a real office ships, and the survivorship card.
- Dairy near the line: it made a texture member turn on the family's spread.
- Plastics as a spring-2027 roll-up and as a glass clone: a second member opened by the same stump adds no level.
- Glass renewing at mid-year: the mid-year reading of a 2026 jump then landed glass.
- A threshold rule (the rest reset in January) landed the call until chemicals was re-placed.
- Card weight attribution: refused by the guard's ban on the last two builds' weight.
- A floor on the industry-row bands: it let one-stump routes land rows they miss.
- Firms under 50 employees drawn output first with employment clipped at 49: a pile at the survey threshold, absurd output per head and cost shares over 100 per cent; redrawn employment first with a bounded cost share.
- Base-year traits held as latent arrays: a golden constant no file would hold; every 2024 quantity is now what the 2024 rows give.
- A truncated lognormal cost share: a cliff at the cap; replaced by a logit-normal share.
- The two prices (glass and paper) as one component sentence, then as two of three components: the partial-adjustment route priced 52 and 49 on the house rubric and "small firms left out" 53 on v4-ECF; one component per judgment and every industry's price on its row replaced them.
- The surveyed firms' overall 2027 loss as a graded figure: the half blend lands within 0.02 of it.
- Firm and year effects with no industry-by-year effects as a battery variant: it widened the bands until foundries fell silent under S1 (coupled 10 of 23); it is ruled out by named data instead (joint F of 13.6 and 95.7).
- A third decisive step for level 5: none found in this world off the closed page that is an observation-process judgment; the build stands at level 4.
- The two-stump core as drawn (S1 the contract replay opening glass, S2 the firms under 50 employees opening ceramics, level 4): sent back, because S2's lesson (frame_population_mismatch) is already taught by two tasks on file and cannot be one of only two deciding steps.
- S1 opening glass through "the 2026 price held": dead once the lag reflex (R50) is granted to the careful pass. A trailing average of the dated offers fitted to each firm lands glass on the right side (5.39 against 5.13, 1.5 spreads over); the member it misses is paper (3.80, 6.0 spreads under), the run still earns 46 on the house rubric and 49 on v4-ECF, and the same fit by industry with the surveyed rate carried to the small firms lands the golden's call outright (paper 4.33, ceramics 3.83, chemicals 3.96: two lost steps cancelling), which is the row core.py now fails on. The three other settings with both steps lost file wrong calls by a hair (by firm with the surveyed rate carried: ceramics 3.98, paper 4.20, chemicals 4.32; by firm with the surveyed response on the tariff: paper 4.00; by industry with it: paper 4.11), so the dial is not robust to this reflex. What a repair needs, on paper and unmeasured: S1's member an industry whose contracts were signed before the spike and expire inside 2027 (the direct reading, the held price and the lag fit all file no rise for it), paper's firms under 50 employees cut to a few per cent of its output so a carried rate cannot lift it back over the line, and the industry rows of chemicals, plastics and dairy carrying long terms so the lag fit misses their figures too.
- A conversion programme whose planned in-service dates slip (scheduled_completion_slippage, N03 and N22): only "as planned" misses; once slippage is named a mean delay by work type lands the call, because the saving moves a member by a few per cent of its loss.
- Idled lines or stopped firms coming back at their own rate (stopped_units_return, N33): the effect is in points of output, but any return rate read off the past record (a flat share, a mean delay) lands the call; only the two face readings (back as notified, gone) miss, so one sentence makes it routine, and its fitted form is the censoring and used-up-easy-cases cards.
- The fixed charge in the bill making the recorded price move with volume: the bias is 6 to 15 per cent of the response at this world's output noise, and its remedy needs S1's contract path as the instrument.
- A third population with no price record priced from suppliers' contract vintages (stock_flow_accounting): the same idea as S1 on another record, so one sentence names both.
- Small firms' tariff membership replayed from the switching record, group-level tariff eligibility, own generation behind the meter, exports through trading houses: each remedy is a join or a take-up model (a closed card), or lands on S2's own figure.
- The exposure built from Sundria's product imports against the firm's own realised exports as the control (exposure_seen_only_in_linked_record): the shift-share build is the field's first move when the pack ships both customs files, no run is on record losing it, and the call stands either way.
- The tariff account's shortfall recovered by a surcharge in 2027: a stated rule replayed month by month, a reflex.
- The response's form as a filed sentence in the scheme rules: it filed the supporting result's method; the records close it instead (the bill form's bend, t of 4.3).
- Architecture 1 as a whole (the energy cost relief list): the lag-fit reflex lands paper through two lost steps cancelling, and no fresh third step was found; re-rooted in the same lane with a new world on the coordinator's ruling of 2026-12-04.
- The productivity panel as the new world: hours worked cannot be backed out of output when productivity is the unknown, capital services from vintages is task4 architecture 14's arrangement, growth accounting is the field's textbook chain and entry and exit is the composition card.
- Exporters and channel stocks as the new world: the partner side is seen only at product-group grain, so the firm split is a pro-rata apportionment, and returning exporters are a reflex (R76).
- Municipal reserves as the new world: every candidate was an accounting join.
- Slipping conversion schedules as the second stump in the committed world: slippage is forecast unprompted (R65, R73, R88) and its fix is a factor from checked cases.
- Returning claimants as the second stump: a returns model is built unprompted (R76), and a twelve-month benefit rule would be a filed rule replayed.
- A third stump on the hours side (on-site slack, protected balances, leave, an eligibility threshold, within-industry dispersion, capacity held for planned use): each nests inside S1's estimator, so one sentence names both.
- Entry-driven claim rates, attrition closing the hours gap, an industry distributed lag, survey weights by the parent enterprise: the transport card, the projection card, the settled-level card with a reflex, and a one-step reweight.
- Pumps on class B accounts: a panel regression of claims on the run-up landed it (3.47 of 5.62, then 5.95 of 5.98), because class B run-outs are in the record; pumps now draws class C accounts, which the record holds running out for one establishment.
- The hurried accounts as "every establishment short of work claims": it named bearings and rail vehicles and left pumps named; replaced by today's claiming carried forward.
- The months of work in machine tools' books as S2's component: asking for it names the book in the prompt; replaced by machine tools' 2027 output, which a hurried analyst answers with 100 and learns nothing.
- Machine tools' cancellations raised to 6.5 per cent of the book a month so that the book as booked would miss the member: the shortcut's figure rose (4.42) and rail vehicles fell silent under the reflex route.
- A stronger machine tools boom with an earlier onset for the same purpose: output held at December landed the call and rail vehicles fell silent.
- Machine tools placed at 3.86 (onset July 2026): every priced partial route then filed a wrong call (the book as booked 1.58, 52 and 56), but the family's low end stood at 3.16, 0.16 over the line; kept as the repair option in the hand-back and not as the core.
- Deterministic cancellations and hours noise of half a per cent: the golden recovered the book to two decimals, a near-noiseless fit; replaced by cancellations in lumps and noise of 1.2 per cent.
- Output held at the last quarter as S2's lost route: the one-stump price rose to 46 and 50 and the figure matrix decoupled (7 of 17); the half-year hold, the review's own window, is the lost route and the quarter and December holds are priced as partial routes.
