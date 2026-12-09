# task37: which criminal courts open a pretrial release unit in 2027

## Tags

**Domain:** Criminology & Justice (sentencing and bail disparity analysis).
**Task type:** which courts get a pretrial release unit under a filed siting rule. **Analysis type:** Comparative Explanation.

## Final Recommendation

Open pretrial release units at Ashby, Brennock, Fallowfield and Greyhaven in 2027, and none at Calloway, Dunmore and Easterby. Reading what the caps do from posting across defendants and carrying the days in jail of 2025 into 2027 would give Calloway and Dunmore a unit and leave Brennock out, but judges set higher amounts where they hear there is money behind a defendant, so the cross-section understates how many more post at the capped amounts, and a held defendant's days follow the court's backlog, which the 2026 judgeships drain at Calloway and Brennock's vacant seat grows. Under the caps 34.77 per cent of Dunmore's money-bail defendants are still held at 72 hours, and a 2027 defendant held past 72 hours spends 19.12 days in jail at Calloway and 50.40 at Brennock.

## Supplementary Questions

### pretrial_unit_beds_2027.csv
One row per court: the share still held at 72 hours under the 2027 schedule, the days in jail of a 2027 defendant held at 72 hours, 2027 money-bail arraignments, the held beds on an average day and the unit flag.

1. Share of each court's July to December 2025 money-bail defendants who would still be held 72 hours after arraignment under the 2027 bail schedule, per cent:
   a. Ashby 38.50 per cent (band 37.35 to 41.94).
   b. Dunmore 34.77 per cent (band 33.66 to 40.28).
   c. Brennock 60.81 per cent (band 52.00 to 65.48).
   d. Greyhaven 50.32 per cent (band 48.81 to 53.88).
2. Average days in jail, counted from arraignment, of a 2027 money-bail defendant still held at 72 hours:
   a. Calloway 19.12 days (band 17.64 to 22.18).
   b. Dunmore 19.07 days (band 18.09 to 20.01).
   c. Brennock 50.40 days (band 42.63 to 52.52).
   d. Ashby 19.66 days (band 19.03 to 20.25).
3. Money-bail arraignments in 2027:
   a. Ashby 1,121 arraignments (band 1,087 to 1,176).
   b. Calloway 532 arraignments (band 516 to 548).
   c. Dunmore 910 arraignments (band 883 to 937).
   d. Brennock 368 arraignments (band 352 to 379).

### pretrial_units_2027.xlsx
Opens on the courts that get a unit and those that do not, with each court's held beds; then the held share, the days in jail, the 2027 arraignments, the rotation check, the routes set aside and the definitions.

## Step-by-Step

**Independent step 1: each court's share of its July to December 2025 money-bail defendants still held 72 hours after arraignment under the 2027 schedule**
1. From `arraignments_2021_2025.csv` (34,706 money-bail arraignments, 2021 to 2025), charges before 2022 classed through `charge_class_crosswalk.csv`, the judge's two name forms matched to `judges.csv`, both clock formats and the typed amounts read: the July to December 2025 pool is 3,135 defendants (Ashby 606, Dunmore 469, Brennock 191, Greyhaven 831), of whom 86.63 per cent have an amount above their class's 2027 cap (`bail_schedule_2027.pdf` 2.2; class B uncapped, 2.3). As recorded, Ashby holds 57.76 and Dunmore 56.08 per cent of them at 72 hours.
2. The quick read fits posting within 72 hours on the log amount, class, income, risk and court across defendants and reprices each defendant at the cap: Ashby 52.13, Dunmore 49.91, Brennock 74.94 and Greyhaven 63.45 per cent still held (a response of 0.235 per log unit of the amount). The calendar refutes it: across the twenty judges of `arraignment_calendar_2021_2025.csv`, who sit in each court a quarter-month at a time, a judge's posting share net of class and court falls 0.140 per log unit of the judge's own amount level (the rows with a risk score), where the cross-section predicts 0.040 (0.052 with the interview's ties score added). Within each judge's defendants posting rises with the amount (-0.048), so a fixed effect per judge reads the wrong sign.
3. Took the amount's effect from the judge each defendant drew: each judge's amount level from the judge's other defendants (log amount net of class, risk and court), a first stage of the log amount on it and the covariates, and a logit of posting on the log amount, the covariates and the first stage's residual, 2021 to 2025 (the 706 weekend arraignments of 2021 with no risk score left out): 0.844 per log unit. Each pool defendant's amount was set at the cap where above it and the predicted change in posting taken off the recorded outcome. Check: the model puts the judges' slope at 0.140 against 0.140 observed.
4. Result: share still held at 72 hours under the 2027 schedule, Ashby 38.50 per cent (band 37.35 to 41.94), Dunmore 34.77 per cent (band 33.66 to 40.28), Brennock 60.81 per cent (band 52.00 to 65.48) and Greyhaven 50.32 per cent (band 48.81 to 53.88); at the other courts Calloway 52.74, Easterby 55.20, Fallowfield 56.52 per cent.

**Independent step 2: the average days a 2027 defendant still held at 72 hours spends in jail, from arraignment**
1. From `jail_releases_2021_2025.csv` (bookings with the case reference put in the clerk's form; the 218 transfers between facilities read as one stay), each defendant held at 72 hours runs from the clerk's arraignment time to release on any ground or a sentence (`pretrial_plan_2027.pdf` 4.3); the 247 stays still open on January 9, 2026 count to the extract. Mean days of each court-month's held defendants, January 2021 to June 2025: 378 cohorts.
2. The quick read carries 2025's level into 2027 (the Kaplan-Meier mean to 365 days of 2025's held stays, the open ones censored at the extract): Calloway 74.95, Dunmore 19.62, Brennock 19.81 and Ashby 18.86 days; scaled by the judges' ratio Calloway is 49.97. `caseload_statistics_2019_2025.csv` and `judicial_appointments_order_2026.pdf` refute it: Calloway ended 2025 with 1,530 cases pending, 6.05 months of its disposition capacity, and sits six judges from January 2026 (379.5 dispositions a month against 287.2 filings); Brennock's vacant seat leaves four judges (239.0 a month against 268.9 filings).
3. Fitted each court's disposition capacity per judge-month and one working floor shared by the seven courts on the monthly dispositions of 2022 to 2025, by least squares over a grid of a quarter case and a hundredth of a month (dispositions the lesser of capacity times the judges sitting and the month's opening pending over the floor): 59.75 to 63.75 a judge-month and a floor of 0.85 months (Easterby seldom reaches its capacity, which a finer grid puts at 57.04). A cohort's backlog is its month's opening pending (the prior month's closing count) over capacity times the judges sitting; with each cohort weighted by its held defendants, days rise 10.54 plus 12.27 a month of backlog.
4. Check on the last cohorts the line reads, January to June 2025, at Ashby and Dunmore, whose benches and backlog 2027 repeats (0.76 and 0.72 months then, 0.74 and 0.70 in 2027): the line gives 19.82 and 19.38 days against 19.51 and 19.70 recorded, and every fitted form among the valid routes stays within a day of both; a line on the log of the backlog gives 18.27 and 17.01, and pending over the month's dispositions 20.86 to 23.13 and 21.13 to 23.73, so neither measure is used. Ran each court's pending stock month by month from December 2025 with its 2025 filings and the judges `judicial_appointments_order_2026.pdf` assigns (`pretrial_plan_2027.pdf` 5.2), and read the line at 2027's mean backlog: Calloway 0.70 months, Brennock 3.25.
5. Result: average days in jail of a 2027 defendant held at 72 hours, Calloway 19.12 days (band 17.64 to 22.18), Dunmore 19.07 days (band 18.09 to 20.01), Brennock 50.40 days (band 42.63 to 52.52) and Ashby 19.66 days (band 19.03 to 20.25); at the other courts Easterby 19.18, Fallowfield 23.57, Greyhaven 20.44 days.

**Independent step 3: each court's 2027 money-bail arraignments**
1. `pretrial_monthly_report_2019_2025.xlsx` (one sheet a year) gives money-bail custodial arraignments by court and month from 2019; its 2021 to 2025 counts match the arraignment record. The cite-and-release act took effect on July 1, 2025 (`legislative_bulletin_2025.pdf`), so only July to December 2025 shows the level the plan sets (`pretrial_plan_2027.pdf` 5.1): Ashby 606, Calloway 278, Dunmore 469, Brennock 191.
2. The quick read takes the 2025 calendar year (Ashby 1,211, Calloway 542, Dunmore 920, Brennock 427), half of it before the act; doubling July to December gives 1,212, 556, 938 and 382, but arrests run high in summer: at these four courts July to December carries more than half the year's arraignments in every year from 2019 to 2024 (the lowest, Brennock's 2022, 50.32 per cent).
3. Each court's monthly pattern from 2021 to 2024 (each year's months over the year's mean, averaged); the July to December 2025 count over its months' share, carried to twelve months with no growth.
4. Result: 2027 money-bail arraignments, Ashby 1,121 (band 1,087 to 1,176), Calloway 532 (band 516 to 548), Dunmore 910 (band 883 to 937) and Brennock 368 (band 352 to 379); at the other courts Easterby 380, Fallowfield 1,070, Greyhaven 1,597.

**Combine**
1. A court's held beds on an average day of 2027 are its 2027 money-bail arraignments times the share still held at 72 hours times their days in jail, over 365 (`pretrial_plan_2027.pdf` 4.3 and 4.4): Ashby 23.25, Brennock 30.88, Calloway 14.69, Dunmore 16.53, Easterby 11.03, Fallowfield 39.06, Greyhaven 44.99. A unit at 20 beds or more (3.1): Ashby, Brennock, Fallowfield and Greyhaven.
2. Each step left out: the cross-section's held shares put Dunmore at 23.72 beds (a unit); the days in jail of 2025 put Calloway at 57.58 (a unit) and Brennock at 12.14 (none); the 2025 calendar year's arraignments move no court across the line (Dunmore 16.71, Brennock 35.86). Both hard steps left out give units to Ashby, Calloway, Dunmore, Fallowfield and Greyhaven.
3. All 55 variants run (the valid routes below) give the same units, and so does the worst combination of them across the three steps: Dunmore at most 19.36 beds, Ashby at least 22.50. The thinnest margin is Ashby, 3.25 beds from the line; the nearest a single variant comes is Ashby at 22.68 beds above it and Dunmore at 18.63 below it. The one route found across it reads the backlog as closing pending over the month's dispositions, which puts Dunmore at 20.14 beds; the back-check rules it out (wrong approach 2).

## Alternative Answers / Paths

Valid routes:
1. Step 1 by a probit or a straight-line two-stage fit in place of the logit, the judge's level with or without the defendant's own case, income in fifths or risk by level, or any of the three fits from 2022 or 2023: Dunmore 34.77 to 37.80, Ashby 38.50 to 41.25, Brennock 60.81 to 63.24, Greyhaven 50.32 to 52.78 per cent; same units.
2. Step 1 with the rows that have no risk score kept at their class's mean score: Dunmore 34.68, Ashby 38.41 per cent; same units.
3. Step 1 read straight at the cap, each defendant's held probability predicted there in place of the change taken off the recorded outcome: Dunmore 39.18, Ashby 40.05, Brennock 54.25, Greyhaven 53.17 per cent (the fit's own held share at the recorded amounts runs off the record, Dunmore 60.49 against 56.08, Brennock 73.54 against 80.10); same units.
4. Step 2 with a power curve in place of the line (the log of days past three on the log of the backlog), court effects, cohorts from 2022 or 2023, capacity fitted from July 2021 or 2023, a working floor per court or a finer grid, filings at their 2024 to 2025 or late-2025 level, or the stays still open at the extract left out: Calloway 18.39 to 21.42, Brennock 44.28 to 50.87, Ashby 19.18 to 19.81, Dunmore 18.41 to 19.69 days; same units.
5. Step 3 with month shares pooled across courts, ratios to a centred twelve-month average, other base years, 2024 scaled by the second halves' ratio, or a Poisson fit on month and the act's step: Ashby 1,115 to 1,164, Brennock 356 to 374; same units.

Tempting wrong approaches:
1. Posting fitted across defendants on the amount and the covariates at hand, with or without the ties score, or within each judge's defendants: Dunmore 49.91, 47.95 or 57.32 per cent held, 23.72 beds, a unit. Ruled out by the rotation check (judges' slope 0.140 observed, 0.040 and 0.052 predicted) and by the within-judge fit's wrong sign.
2. Step 2 with the days in jail of 2025 carried into 2027, scaled by the judges' ratio or trended: Calloway 74.95 days and 57.58 beds, a unit; Brennock 19.81 days and 12.14 beds, none. Ruled out by the appointments order and the caseload statistics, which put Calloway's 2027 backlog at 0.70 months of capacity against 6.05 in December 2025 and Brennock's at 3.25. Reading the backlog instead as closing pending over the month's dispositions gives Dunmore 23.24 days and 20.14 beds, a unit: ruled out by Dunmore's own record, since below the working floor a court disposes of its pending over the floor, so the ratio sits at 0.85 at every such court whatever its stock, and the fit puts Dunmore's January to June 2025 cohorts at 23.73 days against 19.70 recorded (the line on months of capacity, 19.38).
