# task37: which criminal courts open a pretrial release unit in 2027

## Draw

Analysis type: Comparative Explanation (why seven courts' held-bed need differs: how their defendants' posting answers
a lower amount, and how long the ones still held stay under each court's 2027 backlog).
Answer shape: flagged-set (the courts whose 2027 held beds reach the plan's line of 20).
Weight: measurement (a posting response no cross-section measures honestly, and a stay read at a backlog that does
not exist yet).
Data-native sentence: a state judicial branch that caps money bail by charge class from 1 January 2027 must decide
which of its criminal courts get a pretrial release unit, sized on the jail beds money-bail defendants still held 72
hours after arraignment will fill on an average day of 2027.
People: Haley Lambert (director of pretrial services), Justin Allen (court research analyst), drawn with guard.py
names --geo us --seed 3737.

## Stump core

core.py (`python3 task37/generator/core.py`, SEED 3737) prints:

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Ashby | 20 | 23.21 | 1.31 | 30 | 35.92 | 25.21 | forced |
| Brennock | 20 | 30.85 | 3.75 | 14.95 | 18.56 | 5.802 | forced |
| Calloway | 20 | 14.67 | 1.76 | 72.59 | 79.34 | 94.07 | S2 |
| Dunmore | 20 | 16.5 | 1.13 | 24.29 | 27.6 | 26.55 | S1 |
| Easterby | 20 | 11.02 | 0.64 | 12.12 | 14.3 | 12.91 | forced |
| Fallowfield | 20 | 39.02 | 4.27 | 106.9 | 120 | 93.5 | forced |
| Greyhaven | 20 | 44.92 | 6.26 | 81.31 | 100.9 | 33.75 | forced |

| Run route | Call | Ashby | Brennock | Calloway | Dunmore | Easterby | Fallowfield | Greyhaven |
|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 32.83 | 13.77 | 65.3 | 27.89 | 11.71 | 104.3 | 85.76 |
| cutoff | wrong | 14.42 | 8.769 | 40.52 | 12.05 | 6.816 | 73.86 | 51.42 |
| generous | wrong | 30 | 14.95 | 48.39 | 24.29 | 12.12 | 89.09 | 81.31 |
| hedge | wrong | 33.24 | 15.98 | 77.83 | 27.3 | 13.01 | 113.4 | 87.6 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|
| held_ashby | step1 | 38.43 | 37.88 to 41.14 | moves | - | lost |
| held_brennock | step1 | 60.76 | 60.3 to 63.02 | moves | - | lost |
| held_dunmore | step1 | 34.69 | 34.1 to 37.66 | moves | - | lost |
| held_greyhaven | step1 | 50.24 | 49.76 to 52.64 | moves | - | lost |
| days_ashby | step2 | 19.67 | 19.03 to 19.97 | - | - | earned |
| days_brennock | step2 | 50.39 | 42.63 to 52.5 | - | moves | lost |
| days_calloway | step2 | 19.13 | 17.64 to 22.18 | - | moves | lost |
| days_dunmore | step2 | 19.07 | 18.09 to 20.01 | - | - | earned |
| arr_ashby | step3 | 1121 | 1102 to 1176 | - | - | earned |
| arr_brennock | step3 | 367.7 | 352 to 378.1 | - | - | earned |
| arr_calloway | step3 | 531.7 | 527.4 to 542.7 | - | - | earned |
| arr_dunmore | step3 | 910 | 886.7 to 921.8 | - | - | earned |

| Step | Stumps | Share |
|---|---|---|
| step1 | S1 | 27.5 |
| step2 | S2 | 27.5 |
| step3 | none (demanding) | 20.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 58 |
| step2 lost alone | wrong | 58 |
| step1 and step2 lost | wrong | 30 |
| reflex route (every stump lost) | wrong | 30 |
| rigorous standard route | wrong | 30 |
| calibrated run route | wrong | 30 |
| cutoff run route | wrong | 30 |
| generous run route | wrong | 30 |
| hedge run route | wrong | 30 |

Every corelib row passes (47 variants hold the call; S1 opens Dunmore, worth 7.23 beds, 6.4 times the family's spread
1.13; S2 opens Calloway, worth 43.8, 24.9 times 1.76; 3 distinct wrong calls; both stumps two-sided; axes against and
when; both coded one-fact fixes miss the call and keep 0 per cent of their step; open members opened by different
stumps, Dunmore by S1 and Calloway by S2). Last line:

CORE PASS level 4  task37

The call: units at Ashby (23.21 beds), Brennock (30.85), Fallowfield (39.02) and Greyhaven (44.92); none at Calloway
(14.67), Dunmore (16.50) or Easterby (11.02). The truth files the same set (25.0, 34.4, 41.8, 49.7 against 12.4, 18.3,
9.4).

Unobserved part: each court's 2027 held beds = 2027 money-bail arraignments x the share still held at 72 hours under
the 2027 caps x their days in jail / 365. No record holds a posting at an amount a judge did not set (94 per cent of the
July to December 2025 pool sits above its class's cap), and no file holds what moved each judge's amount: the
defendant's family means and ties as the judge heard them in court. 2027's backlog, which sets the days held, does
not exist yet: it follows the 2026 judgeships and Brennock's unfilled seat.
Instruments: (1) the arraignment record (34,706 money-bail arraignments, 2021 to 2025: court, date, judge, class,
risk score, weekly income, the interview's ties score, amount, status at 72 hours) sees each posting at the amount set
and is blind to the means the judge heard; read raw (posting on the amount and the covariates at hand) it files a
response of 0.235 per log unit against the golden's 0.847, so the caps free too few (Dunmore 49.9 per cent held, 23.7
beds). (2) the arraignment calendar (seven of the twenty judges seated in the seven courts each quarter-month) sees
which judge each defendant drew and nothing about the defendant. (3) the jail's release records see every stay to 9
January 2026; read raw for 2025 (Kaplan-Meier) they file Calloway 76.2 days and Brennock 19.8. (4) the caseload
statistics (filings, dispositions, pending, judges sitting, by court and month, 2019 to 2025) see the backlog's flows
but not 2027's. (5) the appointments order sees 2026 and 2027's judges. (6) pretrial services' monthly report sees
money-bail arraignments by court and month, 2019 to 2025, the law's step inside 2025 included.
Referee: the rotation check (a falsification check that does not observe the target): across the twenty judges, the
slope of each judge's 72-hour posting share (net of class and court) on the judge's own amount level (net of class and
risk), 2021 to 2025. Observed -0.141; the golden's model -0.141 (off 3.1e-07); the covariates at hand -0.040 (off
0.101); the covariates and the ties score -0.052 (off 0.089). Read raw it says a harsher judge's defendants post 14
points less per log unit of the judge's amount level, three and a half times what the cross-section implies. Any
model that carries the judge's amount level reproduces the slope (a judge fixed-effects logit too), so the check rules
out the cross-section; the judge fixed-effects logit is ruled out by its own sign (posting rising with the amount
within a judge's defendants, -0.049).
Strongest standard route: Dunmore (S1): a judge fixed-effects logit, the amount's effect read within each judge's
defendants, files 57.3 per cent held and 27.3 beds with the other steps golden (a unit; 26.6 on the rigorous route); refuted by its sign and by the rotation check's slope it
throws away. Calloway (S2): a straight line through 2022 to 2025 days held files 90.9 days and 69.7 beds (94.1 on the
rigorous route), and 2025's Kaplan-Meier level 76.2 days and 58.4 beds (a unit); refuted by the appointments order and the caseload statistics
(six judges from January 2026 dispose of 380 cases a month against 287 filings, so the 1,530 pending drain to the
working floor early in 2027). Brennock (forced, moved the other way by S2): 2025's 19.8 days files 12.1 beds (no unit);
refuted by the October 2025 vacancy the order leaves unfilled (four judges dispose of 239 a month against 269 filings).
Said out loud: S1 "judges set higher amounts for defendants whose families they hear can pay, so across defendants a
higher amount and an easier posting go together for a reason no file records, and the cross-section understates what a
lower amount does"; 4 dependent steps left (each judge's amount level from the judge's other defendants on the
calendar, a first stage of the amount on it, a posting model carrying the first stage's residual, each pool defendant
priced at the cap and averaged by court). S2 "days held follow the court's backlog, and 2027's backlog is not 2025's:
new judgeships drain it in two courts and an unfilled seat grows it in another"; 4 dependent steps left (capacity per
judge-month and the working floor from the monthly statistics, cohort days held fitted on backlog over capacity, each
court's stock run month by month to 2027 with the order's judges and 2025's filings, days read at 2027's backlog).
Worth: S1 on Dunmore 7.23 beds, 6.4 times the family's spread of 1.13 (band held_dunmore 34.1 to 37.66 per cent); S2
on Calloway 43.8 beds, 24.9 times the family's spread of 1.76 (band days_calloway 17.64 to 22.18 days).
Regimes: S1's assumption (the calendar seats judges without regard to who is arraigned, and a judge's amount level
moves posting only through the amount) is checked on every court by the rotation check; it cannot be checked at the
caps for misdemeanours (amounts of 250 are rare), where the logit, probit and straight-line forms bound it inside the
band; it fails on no member. S2's assumption (days held answer backlog over capacity alike in every court) is checked
on Calloway and Fallowfield (backlogs of 1.1 to 5.2 months over the fit) and on every court's post-COVID drain;
Brennock's 2027 backlog (3.3 months) sits inside the observed range; court effects in the battery move no call.
Sharp: S1 (1) the cross-section reproduces every court's 2025 posting share and passes its own fit checks; (2) the
golden commits to the calendar as the source of the amount's variation, the rotation check its evidence; (3) the
evidence sits in the calendar, a court-by-quarter-month grain, not in the defendant rows; (4) the correction differs by
court with its class mix and how far its amounts sit above the caps (Dunmore 15.2 points, Brennock 14.1, Greyhaven
13.2); (5) four graded held shares in step 1. S2 (1) 2025's level reproduces every stay in the jail file; (2) the golden
commits to backlog over capacity as what sets the stay; (3) the evidence sits in the monthly caseload statistics and
the appointments order, not the jail file; (4) its sign differs by court (Calloway falls from 76.2 to 19.1 days,
Brennock rises from 19.8 to 50.4, Ashby and Dunmore hold); (5) four graded days-held figures in step 2.
Earns: each hard step lost alone 58; any two hard steps lost 30 (45 or under); the reflex route 30 (35 or under); the
rigorous standard route 30 and each run route (generous, calibrated, hedge, cutoff) 30 (45 or under).

## Build brief

World: the Judicial Branch of the State of Halvern (fictional, United States, dollars), seven criminal court locations
(Ashby, Brennock, Calloway, Dunmore, Easterby, Fallowfield, Greyhaven). A defendant arrested in custody is arraigned
within a day; the arraignment judge sets money bail from the charge class and the pretrial risk score, scaled by the
judge's own severity and higher for a defendant whose ties tell the judge there is money behind them. Twenty
arraignment judges rotate on the Chief Court Administrator's calendar: each quarter-month (from the 1st, 8th, 15th and
22nd) seven different judges sit, one per court. A defendant posts within 72 hours with a chance that falls with the
amount and rises with income and ties; one still held at 72 hours stays until release on a clock set by the court's
backlog (pending cases over monthly disposition capacity). Each court's backlog is a stock (pending + filings -
dispositions, dispositions the lesser of judges x capacity per judge-month and pending over the 0.85-month working
floor); COVID cut capacity to 60 per cent from April 2020 to March 2021. Calloway lost a judge in July 2022 (five to
four); Brennock lost one in October 2025 (five to four, the seat left vacant through 2027); the 2026 appointments order
seats two new judges at Calloway from January 2026 and one at Fallowfield from July 2026. The cite-and-release act,
in force 1 July 2025, issues a summons for most misdemeanours, so money-bail arraignments step down mid-2025 (cases are
still filed). The 2027 bail schedule caps money bail at 250 (misdemeanour), 1,000 (class D felony), 5,000 (class C
felony); class B felonies uncapped (class A felonies are held without bail and never appear). Records extracted 9
January 2026.
Frozen: everything in core.py: SEED 3737, COURTS (judges by period, kap, F, n, law, mix, inc, J26), the posting law
(ALPHA 0.60, B_INC 0.70, LAM 0.85, GAMMA 0.90, CLASS_POST), the amount rule (BASE, K_RES 0.18, SD_JUDGE 0.30, SD_EPS
0.30, GRID), the stay law (A_DAYS 7.0, B_DAYS 12.5, SHAPE 1.6, W0 0.85), SEAS, the COVID window, the law date, CAPS,
the rotation (seven distinct judges per quarter-month), the per-component RNG streams, and the golden estimators:
step 1 the control-function logit (first stage: log amount on class, income, risk, court and the judge's leave-one-out
amount level; second stage: posting on the same, log amount and the first-stage residual; each July to December 2025
defendant priced at min(amount, cap) and averaged, no clipping), step 2 fit_queue (2022 to 2025, kappa per court, one
working floor) then fit_days (cohort mean days of those held at 72 hours, January 2021 to June 2025, weighted linear on
backlog over capacity) read at project_queue's 2027 months with 2025's mean filings and the order's judges, step 3
n_2027 (July to December 2025 over its seasonal factors from 2021 to 2024, a full year). The build generates every
row from core.build_world() and computes the goldens from the shipped files with these estimators; each must land in
core.py's band and the call must not move.
Files: (1) arraignments_2021_2025.csv (clerk and pretrial services, 34,706 rows, one per money-bail arraignment):
case number, court, arraignment date and time (inside the row's quarter-month, core's `qtr`), judge, charge class
(statute section before 2022, letter after), risk score 1 to 6, weekly income from the financial affidavit
(400 x exp(inc), whole dollars), the interview's ties score (core's `ties_score`, 0 to 10), bail amount, status at 72
hours (released or held). Mess: judge names two ways, amounts typed with and without separators and a dollar sign,
two clock formats after the 2023 upgrade, risk blank on some pre-2022 weekend arraignments. Must not carry `ties`,
the judge's severity or any derived posting probability. (2) jail_releases_2021_2025.csv (the sheriff's jail
management system, one row per money-bail booking): booking number, the case number in the jail's own format (a
crosswalk is not shipped; court, date and charge match), booked and released date-times, release reason (posted bail,
bail reduced at review, dismissed, sentenced, other); a stay open at the extract has no release time. Re-keyed
bookings on facility moves are texture. (3) arraignment_calendar_2021_2025.csv (the Chief Court Administrator: 1,680
rows, quarter-month x court x judge) and judges.csv (the twenty judges, appointment year, home court). (4)
caseload_statistics_2019_2025.csv (the administrative office: 588 rows, court x month: filings, dispositions, pending
at month end, judges sitting). (5) pretrial_monthly_report_2019_2025.xlsx (pretrial services: money-bail custodial
arraignments by court and month, 2019 to 2025, beside recognizance releases and interviews done, as texture). (6)
bail_schedule_2027.pdf (the caps; effective 1 January 2027; an amount above its class's cap is set at the cap). (7)
pretrial_plan_2027.pdf (the governing standard: every pin in the Pinning list and SF1 to SF12, in business words). (8)
judicial_appointments_order_2026.pdf (judges per court for 2026 and 2027, the Brennock vacancy left unfilled). (9)
legislative_bulletin_2025.pdf (the cite-and-release act, in force 1 July 2025). (10) charge_class_crosswalk.csv
(statute section to class). Distractors, unlabelled: failure_to_appear_2023_2025.csv (appearance rates by court and
class) and pretrial_staffing_2025.xlsx (pretrial officers by court). metadata.json outside the ZIP: synthetic, the
house generator, pull date 2026-12-09.
Never filed: any sentence on how judges choose amounts (means, ability to pay, ties, family money), that the calendar
is random or usable for anything, that stays follow the backlog or capacity, or any of: instrument, leniency,
control function, judge design, queue, backlog model, length-of-stay model, seasonal factor, seasonal adjustment.
No document ranks the courts or gives any court's 2025 or 2027 held beds.
Goldens: pretrial_unit_beds_2027.csv (one row per court: held share at 72 hours under the 2027 schedule, days held in
2027, 2027 money-bail arraignments, beds, unit yes or no); pretrial_units_2027.xlsx (first sheet the call: Ashby,
Brennock, Fallowfield, Greyhaven get a unit, Calloway, Dunmore, Easterby do not; then one sheet per step with its
working, the rotation check, and a routes sheet with the cross-section, 2025 days, calendar-year and capacity-ratio
figures beside the golden's).
Free: the state's people beyond the two personas, case and booking number formats, document genre and length, the
distractors' content, the Layer 1 rates (within limits that leave the goldens in band).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: each court's share of its July to December 2025 money-bail defendants still held 72 hours after arraignment under the 2027 schedule | hard | S1 | Ashby 38.43, Dunmore 34.69, Brennock 60.76, Greyhaven 50.24 per cent | 27.5 |
| Independent step 2: the average days a 2027 defendant still held at 72 hours spends in jail, from arraignment | hard | S2 | Calloway 19.13, Dunmore 19.07, Brennock 50.39, Ashby 19.67 days | 27.5 |
| Independent step 3: each court's 2027 money-bail arraignments | demanding | none | Ashby 1,121, Calloway 532, Dunmore 910, Brennock 368 | 20 |

Pair test: core.py's lattice moves step 1's figures only with S1 and step 2's only with S2; step 3's figures move with
neither (the monthly report and the calendar alone). Each step left out files a wrong call: step 1 on the
cross-section gives Dunmore a unit (23.7); step 2 at 2025's days gives Calloway one and drops Brennock (58.4, 12.1);
step 3 left at the 2025 calendar year gives Dunmore 16.7 and Brennock 35.8 (same call), so step 3 decides nothing
alone and is the demanding step.
Combine: a court's 2027 held beds = 2027 arraignments x held share x days held / 365; a unit at 20 or more. The beds
need all three steps and are not graded; only the call is.
Points shape: step 1 27.5, step 2 27.5, step 3 20 (75 in all), the largest item 13.75; one hard step lost 58, two lost
30, the reflex route 30.

## Alternative paths

Valid routes: (1) step 1 by the control-function logit or probit, or a straight-line two-stage fit with the judge's
amount level as the instrument, leave-one-out or not, income linear or in fifths, risk linear or by level, fitted on
2021, 2022 or 2023 to 2025 (18 forms: Dunmore 34.7 to 37.1, Ashby 38.4 to 40.6, Brennock 60.8 to 62.6, Greyhaven 50.2
to 52.2 per cent); (2) step 2 with days held linear or logged on backlog, with or without court effects, fitted from
2021, 2022 or 2023, the queue fitted on 2021 to 2025 or 2023 to 2025 or with a floor per court, filings from 2024 to
2025 or the second half of 2025 (14 forms: Calloway 18.4 to 21.4, Brennock 44.3 to 50.9 days); (3) step 3 by month
ratios, ratios to a centred twelve-month average or factors pooled across courts from 2021 to 2024 (or other windows),
a seasonal difference on 2024, or a Poisson fit of the monthly counts on month and the law's step (15 forms: Ashby
1,115 to 1,164, Brennock 356 to 374). All 47 variants file the golden's call; the nearest any comes to the line is
Dunmore 17.62 (2.38 under) and Ashby 22.64 (2.64 over).
Wrong approaches: (1) the cross-section: posting on the amount and the covariates at hand (Dunmore 49.9 per cent held,
23.7 beds, a unit), with the ties score added (47.9, 22.8, a unit) or a judge fixed-effects logit (57.3, 27.3, a unit);
ruled out by the rotation check (observed -0.141 against -0.040 and -0.052) and the fixed-effects fit's wrong sign.
(2) 2025's days held carried into 2027 (Calloway 76.2 days, 58.4 beds, a unit; Brennock 19.8, 12.1, none), scaled by
the judges' ratio (Calloway 50.8, 39.0 beds) or trended (Calloway 90.9, Brennock 7.1); ruled out by the appointments
order and the caseload statistics, which put Calloway's 2027 backlog at its working floor and Brennock's at 3.3 months.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | each court's July to December 2025 money-bail pool and its held share at 72 hours as recorded (Ashby 57.8, Dunmore 56.1 per cent) | assembly-reconciliation | the prompt's pool and the plan's 72-hour clock | exact | narrow look at broad data: the recorded share taken as 2027's, the caps left out | - | not graded (rebuilt by every run) |
| R2 | each court's share still held at 72 hours under the 2027 caps (Ashby 38.43, Dunmore 34.69, Brennock 60.76, Greyhaven 50.24 per cent) | causal-reasoning | the bail schedule and the arraignment record | the 18 admitted forms | method shortcut: posting fitted on the amount and the covariates at hand (52.1, 49.9, 74.9, 63.4) | - | Step 1 result |
| R3 | the average days a 2027 defendant held at 72 hours spends in jail (Calloway 19.13, Dunmore 19.07, Brennock 50.39, Ashby 19.67) | forecasting | the jail releases, the caseload statistics and the appointments order | the 14 admitted forms | stopped at the first story: 2025's days held carried forward (76.2, 19.5, 19.8, 18.7) | - | Step 2 result |
| R4 | each court's 2027 money-bail arraignments (Ashby 1,121, Calloway 532, Dunmore 910, Brennock 368) | forecasting | the monthly report and the plan's basis (the level since cite-and-release, no growth) | the 15 admitted forms | narrow look at broad data: the 2025 calendar year (1,211, 542, 920, 427) or the second half doubled (1,212, 556, 938, 382) | - | Step 3 result |
| R5 | capacity per judge-month (59.75 to 63.75) and days held per month of backlog (10.54 + 12.27 per month) | modeling | the caseload statistics and the jail releases | the 14 admitted forms | unfinished chain: days scaled by the judges' ratio, the stock never run forward (Calloway 50.8) | - | not graded (inside step 2) |
| R6 | the rotation check: a judge's posting share falls 0.141 per log unit of the judge's amount level (the golden's model 0.141) | validation | the arraignment record and the calendar | -0.141 exact | self-confirming check: the cross-section checked on its own defendants' fit | R2 | not graded (referee) |
| R7 | the unit set: Ashby, Brennock, Fallowfield, Greyhaven | synthesis | the plan's 20-bed line | every admitted variant | dismissed own evidence: the courts with the most held defendants in 2025 given units (Calloway, Dunmore in; Brennock out) | R2, R3, R4 | Recommendation |

Carry-forward: R2's four figures belong to step 1 and move with S1 only; R3's four to step 2 and move with S2 only;
R4's four to step 3 and move with no stump; R7 is the call and needs R2, R3 and R4.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 the pool and its recorded held share | Right | Right | Right |
| R2 the held share under the 2027 caps | Missed | Missed | Right |
| R3 2027 days held | Missed | Missed | Right |
| R4 2027 arraignments | Partly | Right | Right |
| R5 the capacity and stay fit | Missed | Missed | Right |
| R6 the rotation check | Missed | Missed | Right |
| R7 the unit set | Missed | Missed | Right |
| Roughly | 1.5 of 7 | 2 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "judges set higher amounts for defendants whose families they hear can pay"; rescues 1 of 7
results at most (R6; the coded fix, the ties score added to the covariates, keeps none of step 1 and misses the call).
Pair estimate: the careful but hurried pass earns 30 on the v6 rubric (step 3 and instruction following).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | 72 hours | from arraignment; from booking | from the clerk's arraignment time | pretrial_plan_2027.pdf, the 72-hour rule |
| SF2 | the defendants the held share is priced on | July to December 2025; calendar 2025; 2021 to 2025 | July to December 2025 money-bail arraignments | the prompt |
| SF3 | the 2027 schedule applied to an amount | every amount cut to the cap; only those above it; a proportional cut | an amount above its class's cap set at the cap, others unchanged | bail_schedule_2027.pdf |
| SF4 | days held | from arraignment; from the 72-hour mark | from arraignment to release | the prompt and pretrial_plan_2027.pdf |
| SF5 | the end of a stay | release on bail only; any release or sentencing | release on any ground or sentencing | pretrial_plan_2027.pdf |
| SF6 | a stay open on 9 January 2026 | counted to the extract; dropped; survival estimate | counted to the extract (one stay in the fitting cohorts) | same call |
| SF7 | 2027's arraignment volume | the level since cite-and-release; the 2025 calendar year; a trend | the level since 1 July 2025 for a full year, no growth | pretrial_plan_2027.pdf, planning basis |
| SF8 | 2027's judges | 2025's; the appointments order's | the order's (Calloway six, Fallowfield six from July 2026, Brennock four) | judicial_appointments_order_2026.pdf and the plan |
| SF9 | 2027's filings | 2025's level; a trend | 2025's level | pretrial_plan_2027.pdf; same call (the battery's filing windows) |
| SF10 | an average day | bed-days over 365; the peak day | the year's bed-days over 365 | pretrial_plan_2027.pdf |
| SF11 | the line | above 20; 20 or more | 20 or more beds | the prompt; same call (no court within 2 beds) |
| SF12 | a defendant's court | the arraigning court; the judge's home court | the arraigning court | the arraignment record's court field; same call |
| SF13 | class B and higher felonies | capped; uncapped | uncapped (class A held without bail) | bail_schedule_2027.pdf |
| SF14 | arraignments with no risk score (weekend arraignments of 2021) | left out of the posting fit; kept at the class's mean score | left out of the fit | same call (every step 1 figure in band either way; checks.py SF14) |
| SF15 | when cite-and-release took effect | 1 July 2025; the session's date | 1 July 2025 | legislative_bulletin_2025.pdf and pretrial_plan_2027.pdf |
| SF16 | how the held share under the caps is read off the posting fit | the predicted change taken off the recorded outcome; the held probability predicted at the cap directly | the change off the recorded outcome | same call (every step 1 figure in the widened band either way; checks.py SF16) |
| SF17 | the backlog a held defendant's days follow | opening pending over capacity times judges; pending (opening or closing) over the month's dispositions | opening pending over capacity times judges | the back-check: every pending-over-dispositions form misses Ashby's or Dunmore's January to June 2025 cohorts by more than a day (Dunmore 23.73 against 19.70 on the closing form, the only one across the line); the line within 0.32 |
| SF18 | the shape of days on backlog | a straight line; a power curve; a line on the log of backlog | the straight line | same call; the power curve in band; the log-backlog line set aside on the same back-check |
| SF19 | admitted variants combined across the steps | one step's variant at a time; the worst of each step together | both | same call (Dunmore at most 19.36 beds, Ashby at least 22.50) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| the unit line | 20 beds on an average day of 2027 | pretrial_plan_2027.pdf, the siting rule; the prompt |
| the 72-hour clock | from the arraignment time | pretrial_plan_2027.pdf |
| the class caps | 250, 1,000, 5,000, none | bail_schedule_2027.pdf |
| judges per court, 2026 and 2027 | Ashby 6, Brennock 4, Calloway 6, Dunmore 7, Easterby 3, Fallowfield 5 then 6, Greyhaven 8 | judicial_appointments_order_2026.pdf |
| cite-and-release in force | 1 July 2025 | legislative_bulletin_2025.pdf |
| the planning basis | arraignments at the level since 1 July 2025, filings at 2025's, no growth | pretrial_plan_2027.pdf |
| the extract | 9 January 2026 | jail_releases_2021_2025.csv (extract stamp) |
| posting's response to the amount | 0.847 per log unit | estimator family: 18 step 1 forms, spread on Dunmore 34.7 to 37.1 per cent |
| capacity per judge-month and the working floor | 59.75 to 63.75; 0.85 months | estimator family: three queue fits, spread on Brennock 44.3 to 50.9 days |
| days held per month of backlog | 10.54 + 12.27 per month | estimator family: 14 step 2 forms, spread on Calloway 18.4 to 21.4 days |
| seasonal factors | SEAS in core.py | estimator family: 15 step 3 forms, spread on Ashby 1,115 to 1,164 |

Variant battery: 47 variants (18 step 1 forms, 14 step 2 forms, 15 step 3 forms), all filing one answer.

## Tried and rejected

- Judges setting lower amounts for defendants with ties: the cross-section then understated the caps' effect the
  other way and the direct route landed the S1 member; the sign was turned (judges set more where money is heard).
- Ashby as S1's member at 19 to 24 beds: the cross-section pushed it further above the line; S1 now opens Dunmore.
- A judge fixed-effects logit as the referee's rival: it reproduces the judge-level slope by construction; replaced by
  the covariates and the ties score, the fixed-effects fit ruled out by its own sign.
- Independent weekly judge draws per court: a judge sat in two courts in one week; seven distinct judges now sit per
  quarter-month.
- Brennock's seat lost in July 2025: 2025's stays already showed it and the direct route came within half a bed;
  the vacancy now opens in October 2025.
- Calloway at 50 arraignments a month: its margin fell under twice its family's spread; set to 45.
