# task6: how many heating engineers each of Brynmor County Borough Council's lettings areas needs in 2027, when gas heating work comes in-house

Architecture 8 (re-root of 2026-12-09 to the spec of 2026-12-07). Every figure below is printed by
`python3 task6/generator/core.py --detail` on seed 60801; nothing is typed that core.py did not print.

## Draw

Analysis type: Descriptive & Distribution Analysis (general statistics and data science: three rates no record states
at the condition the decision needs, each estimated from an incomplete or distorted record)
Answer shape: allocation (engineers by area, each step's own figures by area beside it)
Weight: modeling
Data-native sentence: a register that starts in 2016, a lease schedule that lists only the boilers still in service, a
check record whose defect rate depends on how the visit was made, and a call-out log whose youngest units have not yet
lived their three years.
People: Lorraine Evans, Dennis Cole, Rosie Birch (from `guard.py names`, on the card)

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Bryn Heulog | 1480/2960/4440/5920/7400/8880/10360 | 2733 | 49.6 | 2229 | 2354 | 3222 | forced |
| Cwm Tawel | 1480/2960/4440/5920/7400/8880/10360 | 2374 | 38.3 | 1674 | 2257 | 2464 | forced |
| Glan-y-Don | 1480/2960/4440/5920/7400/8880/10360 | 3312 | 57.5 | 2499 | 2449 | 2957 | S1 |
| Maes Derw | 1480/2960/4440/5920/7400/8880/10360 | 2797 | 25.8 | 3527 | 3110 | 3651 | S3 |
| Pen-y-Bryn | 1480/2960/4440/5920/7400/8880/10360 | 3260 | 85 | 3004 | 3093 | 4071 | S2 |
| Tan-y-Coed | 1480/2960/4440/5920/7400/8880/10360 | 4160 | 65.2 | 4016 | 4067 | 5452 | forced |

| Run route | Call | Bryn Heulog | Cwm Tawel | Glan-y-Don | Maes Derw | Pen-y-Bryn | Tan-y-Coed |
|---|---|---|---|---|---|---|---|
| calibrated | wrong | 3343 | 2566 | 3432 | 5202 | 4066 | 5221 |
| cutoff | wrong | 2099 | 1833 | 2996 | 2167 | 2471 | 3153 |
| generous | wrong | 3886 | 3352 | 5004 | 4125 | 4546 | 5843 |
| hedge | wrong | 2177 | 2197 | 2371 | 2802 | 3105 | 3957 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| handed_over_BrynHeulog | 1 | 25.58 | 24.54 to 25.98 | moves | - | - | lost |
| handed_over_CwmTawel | 1 | 21.61 | 20.61 to 21.95 | moves | - | - | lost |
| handed_over_GlanyDon | 1 | 103.8 | 99.84 to 105.6 | moves | - | - | lost |
| handed_over_MaesDerw | 1 | 41.61 | 39.77 to 42.44 | moves | - | - | lost |
| handed_over_PenyBryn | 1 | 18.81 | 18.06 to 19.08 | moves | - | - | lost |
| handed_over_TanyCoed | 1 | 22.8 | 21.85 to 23.3 | moves | - | - | lost |
| repairs_BrynHeulog | 2 | 974.9 | 951.6 to 1009 | - | moves | - | lost |
| repairs_CwmTawel | 2 | 777.6 | 761.5 to 803.8 | - | moves | - | lost |
| repairs_GlanyDon | 2 | 665.5 | 651.8 to 688.3 | - | moves | - | lost |
| repairs_MaesDerw | 2 | 452.3 | 443.1 to 467.2 | - | moves | - | lost |
| repairs_PenyBryn | 2 | 959.6 | 930.2 to 994.2 | - | moves | - | lost |
| repairs_TanyCoed | 2 | 1247 | 1203 to 1293 | - | moves | - | lost |
| callouts_BrynHeulog | 3 | 170.2 | 168.8 to 172.2 | - | - | moves | lost |
| callouts_CwmTawel | 3 | 206.6 | 204.9 to 208.7 | - | - | moves | lost |
| callouts_GlanyDon | 3 | 211.3 | 208.5 to 216.6 | - | - | moves | lost |
| callouts_MaesDerw | 3 | 523.9 | 516.5 to 537.8 | - | - | moves | lost |
| callouts_PenyBryn | 3 | 430.9 | 402.7 to 440.7 | - | - | moves | lost |
| callouts_TanyCoed | 3 | 538.7 | 531.3 to 557.1 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| 1 lost alone | wrong | 60 |
| 2 lost alone | wrong | 60 |
| 3 lost alone | wrong | 60 |
| 1 and 2 lost | wrong | 35 |
| 1 and 3 lost | wrong | 35 |
| 2 and 3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

PASS  setting grid (no setting lands two)      72 settings over the three steps; the most figures of one step one setting lands: 1 (lists of 8 or fewer, step 2: Maes Derw)
PASS  strong-run grid, each form alone         20 wrong forms; landing the call alone: S1 proportional, S1 cutoff, S3 pooled, S3 cutoff (one-step fixes: they miss their step's band)
PASS  strong-run grid, two steps lost          133 pairs of two steps lost, 0 land the call; all three lost: 6 of 294 land it by offsetting errors (earning 25)
CORE PASS level 5  task6 architecture 8 (seed 60801)
```

The golden call: fifteen heating engineers, Bryn Heulog 2, Cwm Tawel 2, Glan-y-Don 3, Maes Derw 2, Pen-y-Bryn 3,
Tan-y-Coed 3 (engineer-hours 2,733, 2,374, 3,312, 2,797, 3,260, 4,160 over 1,480, rounded up; the world's truth 2,717,
2,319, 3,347, 2,801, 3,272, 4,138 files the same). Nearest approach to a line: 163 hours at Maes Derw (6.3 times its
family spread of 25.8); every member's margin is 3.5 times its spread or more (Pen-y-Bryn 300 against 85).

Unobserved part: the 2027 jobs of a service that does not yet exist. No record holds a returning lease boiler's
failure (the lessor kept its own removals; the schedule lists only the boilers still in service), a check made
in-house on a list of nine in four of the six areas (four have only ever been checked by the contractor, on lists of
eight to fourteen), or a 2027 call-out (the youngest heat pumps have lived one to four quarters of their three years).
Instruments: (1) the boiler register sees every council-owned boiler in service at its 1 January 2016 go-live or
fitted since, with its removal year (35,105 rows, 7,555 removals, 282,236 boiler-years at risk), blind to the lease's
boilers and to every boiler that failed before 2016 (10,106 not on file); read raw by age it prices a returning boiler
at Glan-y-Don's 60.1 replacements against the golden's 103.8. (2) The heat lease schedule sees the 7,800 boilers that
come back (fitted 2009 to 2013), blind to the lease's own failures. (3) The homes' yearly gas use sees every home's
use, lease and owned alike, blind to any boiler. (4) The safety-check record sees 177,242 checks on 17,409
engineer-days 2022 to 2026 with the defects each recorded, blind to the list length (rebuilt from engineer and date)
and to an in-house check on a list of nine outside Glan-y-Don and Maes Derw; read raw it files Pen-y-Bryn's 2027
repairs at 640.7 against 959.6. (5) The heat-pump commissioning register and the call-out log see every unit and
every call-out to 31 December 2026, blind to 2027; read raw (last year's count) Maes Derw at 740 against 523.9.
Referee: a falsification check on step 2's own record. Inside the two areas with both kinds of check, the adjusted
defect rate on lists of twelve or more over the adjusted rate on lists of nine or fewer is 1.0 when an adjustment has
taken out the length of the day and who checked: the golden's joint fit files 1.028 (off by 0.0283); the recorded rate
0.55 (off 0.45), the rigorous fit of area and who checked 0.883 (off 0.117), each effect read on its own table and both
applied 1.25 (off 0.25). Steps 1 and 3 carry their own printed checks (the register's removals by fifth of gas use:
chi-square 2.1 for the golden against 1,741.4 for the age table, 339.7 for failures in proportion to use, 537.6 for
age times use as the clock; first-year call-outs per unit by commissioning year 2019 0.386, 2020 0.371, 2021 0.405,
2022 0.579, 2023 0.687, 2024 0.730, 2025 0.741, 2026 0.723). No file observes the target or a stump's quantity.
Strongest standard route: on Glan-y-Don (open by S1) the register's failure rate by age with a level for each area,
read at each returning boiler's 2027 age: 73.3 replacements (2,885 hours with the other steps golden; the whole
rigorous route 2,957), two engineers; the gas-use file refutes it
(the returning homes burn 1.34 times the fleet's level against 1.16 for the area's own boilers, and the register's
removals by fifth of use reject an age-only table at chi-square 1,741.4). On Pen-y-Bryn (open by S2) one fit of area
and who checked, the list never built: 1,163.2 repairs, the rigorous route files 4,071 hours and three engineers there
but four at Tan-y-Coed (5,452) and Bryn Heulog three (3,222); the flatness check refutes it (0.883). On Maes Derw (open
by S3) the call-out series' own line over twelve quarters: 884.8 call-outs, 3,651 hours, three engineers; the
commissioning register refutes it (Maes Derw's installs run 817 in 2026 against 316 in 2019 and stop at December 2026).
Said out loud: S1 "a boiler fails sooner the more gas its home burns, and the boilers coming back from the heat lease
sit in the homes that burn most" (left: the boiler-years at risk from the later of fitting and go-live, the use joined
from another file, a hazard fitted in age and use jointly with its exponent estimated, read at each returning boiler's
own 2027 age and use); S2 "a check records fewer defects on a long day's list and when a contractor does it, and from
2027 every check is in-house on a list of nine" (left: the day's list rebuilt from engineer and date, one joint fit of
area, who checked and list length, read at in-house and nine, times the homes); S3 "a call-out comes from a heat pump
commissioned up to three years before, and no more are commissioned after December 2026" (left: the call-outs tied to
units and quarters since commissioning, the lag profile from cohorts followed three years, each cohort completed at
equal age, the cells falling in 2027 summed). Four dependent steps are left after each sentence.
Worth: S1 on Glan-y-Don 611 hours, 10.6 times its family spread of 57.5 (band on its replacements 99.84 to 105.6); S2
on Pen-y-Bryn 638 hours, 7.5 times 85 (band on its repairs 930.2 to 994.2); S3 on Maes Derw 1,270 hours, 49.1 times
25.8 (band on its call-outs 516.5 to 537.8).
Regimes: S1's assumption (a boiler's chance of failing depends on its age alone) is checked on every register area and
fails on all six (removals by fifth of gas use), worst on Glan-y-Don and Maes Derw, whose returning homes burn 1.34 and
1.37 times the fleet's level; it cannot be checked on the returning boilers themselves (no record of their failures).
S2's assumption (a check's recorded defects are its home's defects) is checked only in Glan-y-Don and Maes Derw, where
both kinds of check exist, and fails there; it cannot be checked in the four contractor-only areas, which carry the
fitted contractor effect. S3's assumption (next year's call-outs follow this year's) fails wherever installs moved in
the last three years: everywhere but Pen-y-Bryn, whose steady programme still gives a series line 44 to 48 per cent high
because each cohort's units drew more call-outs until 2024.
Sharp: S1 (1) the age table reproduces the register's removals in total exactly and is internally consistent; (2) the
returning homes' use in the gas-use file and the register's removals by fifth of use refute it; (3) one hazard in age
and use, read at each returning boiler; (4) failures in proportion to use (Glan-y-Don 80.6) still misses its band;
(5) the hazard's exponent on use is fitted (1.887, the world 1.90). S2 (1) the in-house rate as it stands and a
contractor ratio both look like the fix the prompt's in-house sentence asks for; (2) the flatness check across list
lengths refutes them; (3) one joint fit read at the 2027 condition; (4) the checks on lists of eight to ten (Pen-y-Bryn
725.4) still read contractor checks; (5) the contractor effect 0.782 and 0.0713 a check on the day are fitted jointly
(the world 0.80 and 0.075). S3 (1) the series line passes a back-test on 2026; (2) the commissioning register refutes
it; (3) cohort by lag; (4) one conversion profile for every cohort (Maes Derw 403.2) still misses its band; (5) each
cohort's own level from what it has shown, the youngest at the recent cohorts' level.
Earns: each hard step lost alone 60; any two hard steps lost 35 (45 or under), in every one of the 133 pairs of wrong
forms core.py runs; the reflex route 10 (35 or under); the rigorous standard route 10, the calibrated, cut-off,
generous and hedge run routes 10 each (45 or under); one stump fixed alone on the reflex route 35.

## Build brief

World: Brynmor County Borough Council's housing service, landlord of six lettings areas in south Wales (Bryn Heulog,
Cwm Tawel, Glan-y-Don, Maes Derw, Pen-y-Bryn, Tan-y-Coed), 35,350 homes with a gas boiler and 21,063 heat-pump homes. Until 31
December 2026 its gas work is split three ways: Corsfryn Gas Services holds the safety-check and repair framework (the
council's own small team checks half of Glan-y-Don and a pilot at Maes Derw), the Tanllwyth Heat Lease owns and
maintains 7,800 boilers fitted 2009 to 2013 in the homes that burned most gas, and a heat-pump grant round commissions
units from 2019 to its last installs in December 2026. On 1 January 2027 the framework and the lease end, the lease's
boilers become the council's, and an in-house heating service starts. The process that writes each file:
`simulate_fleet` (every owned boiler's failures by a hazard in age and the home's gas use, theta 1.90; the lease's
boilers failing the same way, a condemned lease boiler replaced by a council boiler that joins the register),
`simulate_checks` (whole engineer-days, a day carrying its list of 4 to 11 checks in-house or 7 to 14 for the
contractor in one area, defects found at the home's rate times 0.80 for a contractor and 0.075 less in the log for each
check past nine) and `simulate_callouts` (units by quarter and area, each cohort's call-outs per unit rising to 2024,
spread over twelve quarters by a fixed lag profile).
Frozen: SEED 60801; every constant in core.py's filed and world blocks (HOURS, ENGINEER_HOURS, LIST_STD, HOMES, LEASED,
LEASE_YEARS, FIRST, L0, AL, BE, THETA, USE_SD, USE_AREA, USE_LEASE, NEW_HOMES, NEW_USE, PREV, INHOUSE, KAPPA, GAMMA,
LOADS, W_IN, W_CO, YEARS_CHK, NQ, LAG, SHARE, SHAPES, PROGRAMME); the arrays the generator imports and lays out as
rows, never redraws (FLEET, REG, REG_USE, HANDOVER, HAND_USE, CHK_D, CHK_N, CHK_Y, INST, CB); the estimators
(`fit_hazard`, `fit_checks`, `cohort_callouts`) and every figure in S1H, S2, S3, GOLD; the gates (`landings`,
`strong_grid`). A cut pack whose rebuilt figures differ from core.py's goes back to the architect.
Files: (1) `gas_safety_checks_2022_2026.csv`, the check visits, one row per visit (177,242 completed checks on 17,409
engineer-days, plus no-access and return visits as their own outcome, and the duplicate rows a tablet re-sync writes):
visit id, home ref, area, visit date, engineer code, employer (Brynmor or Corsfryn), outcome, defects recorded; the
contractor's rows dated day/month/year, the in-house rows ISO; engineer codes re-issued when an agency engineer
returns. A day's list is the completed checks one engineer did on one date, so every engineer-day of CHK_D is laid out
whole. (2) `boiler_register_2016_2026.csv`, the asset register, one row per boiler (35,105): serial (with and without
the manufacturer prefix), home ref, area, fitted year, removed date (blank while in service), removal reason. (3)
`heat_lease_handback_schedule.xlsx`, the lessor's schedule of the 7,800 boilers that come back: serial (always
prefixed), home ref, area, fitted year. (4) `home_gas_use_2026.csv`, one row per home with a gas boiler (35,350):
home ref, area, annual gas use in kWh (the use index times a fleet level near 11,500 kWh), read type (actual or
estimated), part-year flag. (5) `heat_pump_register_2019_2026.csv`, one row per unit (21,063): unit id, home ref, area,
commissioned date. (6) `heat_pump_callouts_2019_2026.csv`, one row per call-out ticket (16,636 call-outs, with tickets
re-opened and closed again as texture): ticket, unit id, raised date, closed date, fault code. (7)
`lettings_areas_2026.csv`: area, homes with a gas boiler, heat-pump homes, estates. (8) `heating_service_standard_2027.pdf`,
the governing document (below). (9) `heat_lease_notice_of_expiry.pdf`, the lessor's notice: the lease ends 31 December
2026 and the schedule's boilers pass to the council. (10) `heat_pump_grant_round_closure.docx`: the round's last
installs are December 2026 and no further units are funded. Distractors, unlabelled and off every graded path: (11)
the contractor's 2026 monthly performance pack (appointments kept, first-time fix, complaints) as `.xlsx`; (12) a
tenants' repairs satisfaction extract as `.csv`. The governing document files the WHAT only: the in-house heating
service's work is the breakdown replacement of the boilers returning from the heat lease, the repairs raised by the
year's safety checks (one repair job for each defect a check records) and the heat pumps' fault call-outs; the owned
stock's boiler replacements stay with the capital programme's installer; the safety checks themselves are done by the
compliance team's gas inspectors, in-house from 1 January 2027, one a year in every home with a gas boiler, on a day's
list of nine; the standard times (14 hours a replacement, 2 hours a repair, 2.5 hours a call-out); an engineer's
productive year of 1,480 hours; an area's establishment is its year's engineer-hours over 1,480, rounded up.
Never filed: the lessor's removals or any count of the lease's failures; a list-length, day-size or workload column;
a contractor detection or quality factor; a defect rate by list length or by employer; a unit generation, model or
batch on the heat-pump register; a lag profile or call-outs per unit; any sentence on how failures depend on gas use;
a file or sheet name that says hazard, survival, censoring, cohort, development, detection or adjustment; any 2027
figure.
Goldens: `area_jobs_2027.csv` (one row per area: the returning boilers' expected replacements, the repairs the 2027
checks raise, the call-outs from the heat pumps already in, engineer-hours, engineers) and
`heating_engineers_2027.xlsx` (sheet 1 the recommendation, engineers by area and the fifteen in all; then one sheet
per step with its working: the hazard fit and its check by fifth of gas use, the joint fit and the flatness check, the
cohort table and first-year call-outs by commissioning year; a routes sheet with the hurried, rigorous and run routes'
figures from core.py). Figures from figures.json, one set of numbers everywhere.
Free: nouns beyond the people and the names above, fault and defect codes, the estates, the document genres and their
layout, the distractors' content, and where the realism sweep puts benign oddities, so long as none touches a graded
path. The stock (35,350 gas homes and 21,063 heat-pump homes) is frozen; the build presents Brynmor as a large
county borough whose areas run from the valleys to the coast.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: the returning lease boilers' expected 2027 end-of-life replacements by area | hard | S1 | 25.6, 21.6, 103.8, 41.6, 18.8, 22.8 replacements | 25 |
| Independent step 2: the repairs the 2027 safety checks raise by area | hard | S2 | 974.9, 777.6, 665.5, 452.3, 959.6, 1,247.1 repair jobs | 25 |
| Independent step 3: the 2027 call-outs on the heat pumps commissioned by December 2026, by area | hard | S3 | 170.2, 206.6, 211.3, 523.9, 430.9, 538.7 call-outs | 25 |

Pair test: core.py's lattice moves step 1's six figures only with S1, step 2's only with S2 and step 3's only with S3
(corelib: no figure moves with another step's stump). Each step reads its own records: step 1 the register, the
lease schedule and the gas-use file; step 2 the check visits and the stock; step 3 the heat-pump register and the
call-out log. Step 1 lost alone files (2, 2, 2, 2, 3, 3), Glan-y-Don at 2,701 hours, and earns 60; step 2 lost alone
(2, 2, 3, 2, 2, 3), Pen-y-Bryn at 2,622, 60; step 3 lost alone (3, 2, 3, 3, 3, 4), Maes Derw at 4,062 and Tan-y-Coed
at 4,990, 60; steps 1 and 2 lost (2, 2, 2, 2, 2, 3), 35; steps 1 and 3 (2, 2, 2, 3, 3, 4), 35; steps 2 and 3 (2, 2,
3, 3, 3, 3), 35; all three (2, 2, 2, 3, 3, 3), 10. core.py's strong-run grid runs every wrong form a strong run builds
(seven for step 1, six for step 2, seven for step 3) against the call: none of the 133 pairs of two steps lost lands
it.
Combine: an area's 2027 engineer-hours are 14 times step 1's replacements, 2 times step 2's repairs and 2.5 times step
3's call-outs; its engineers are the hours over 1,480, rounded up. The hours (2,733, 2,374, 3,312, 2,797, 3,260,
4,160) need all three steps and are not graded; only the call is.
Points shape: step 1 25, step 2 25, step 3 25 (75 in all), each step two items of 12.5 (its six areas in two sentences
of three), the largest item 12.5; one hard step lost 60, two lost 35, the reflex route 10.

## Alternative paths

Valid routes: step 1, the hazard in age and use on one-, two- and three-year age bands, from the 2016 go-live or from
2018, use as a power, as a quadratic in its log or as twentieths of the homes, each admitted by the register's removals
by fifth of use (chi-square 0.0 to 3.3, refuse above 15.1) and at the top fifth in twentieths (0.0 to 1.2, refuse
above 13.3): Glan-y-Don 100.8 to 104.6, Maes Derw 40.2 to 42.0; step 2, the joint fit with a logit link, list length
in bands, as a quadratic or with its own slope for each employer: Pen-y-Bryn 940.9 to 983.5, Tan-y-Coed 1,218.3 to
1,278.2; step 3, the lag profile from cohorts 2020 to 2023 or 2022 to 2023, completed from three quarters on file or
one, the recent level from 2024 to 2025, a credibility blend of own and recent level, or each area's own cohorts:
Maes Derw 520.0 to 534.2, Pen-y-Bryn 409.0 to 434.3. Crossed, the 24 variants file the golden call.
Wrong approaches: (1) the reflex route: the register's failure rate by age read on the returning boilers, the recorded
defects per check times the homes, and last year's call-outs or the series' line carried forward: (2, 2, 2, 3, 3, 3),
Glan-y-Don two (60.1 replacements) and Maes Derw three (1,029.9 call-outs on the eight-quarter line); the gas-use file
(the returning homes at 1.34 times the fleet's level), the flatness check (0.55) and the commissioning register (no
units after December 2026) rule out each piece. (2) the rigorous standard route: an area level on the age table, one
fit of area and who checked, the series' twelve-quarter line: (3, 2, 2, 3, 3, 4), seventeen engineers; it reads the
in-house rate at the in-house team's own short lists (Pen-y-Bryn 1,163.2 repairs), which the flatness check (0.883)
and the 2027 list of nine in the standard rule out.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | the register's boiler-years at risk from the later of fitting and the 1 January 2016 go-live, with each home's gas use (282,236 boiler-years, 7,555 removals) | missingness-measurement (truncation) | the register's fitted, removed and go-live dates; the gas-use file | exact | narrow look at broad data: survival counted from the fitting date, the years before the go-live at risk (Glan-y-Don 41.0 replacements) | - | not graded (rebuilt by a careful run) |
| R2 | the returning boilers' expected 2027 replacements by area (25.6, 21.6, 103.8, 41.6, 18.8, 22.8) | modeling | the standard's scope sentence; the lease schedule | the battery's six forms (Glan-y-Don 100.8 to 104.6) | method shortcut: the register's failure rate by age read on the returning boilers as average homes (Glan-y-Don 60.1; 73.3 with an area level) | R1 | Step 1 result |
| R3 | each check's day list, rebuilt as the completed checks one engineer did on the date (17,409 engineer-days) | assembly-reconciliation | the visits' engineer, date and outcome | exact | narrow look at broad data: the defect rate read by employer only | - | not graded (rebuilt by a careful run) |
| R4 | the repairs the 2027 checks raise by area (974.9, 777.6, 665.5, 452.3, 959.6, 1,247.1) | missingness-measurement (measurement) | the standard: every 2027 check in-house on a list of nine, one repair a recorded defect, one check a home | the battery's five forms (Pen-y-Bryn 940.9 to 983.5) | method shortcut: the recorded rate (Pen-y-Bryn 640.7) or the in-house rate as it stands with who checked fitted (1,163.2) | R3 | Step 2 result |
| R5 | the 2027 call-outs from the units commissioned by December 2026 by area (170.2, 206.6, 211.3, 523.9, 430.9, 538.7) | forecasting | the prompt's population; the grant round's closure | the battery's seven forms (Maes Derw 520.0 to 534.2) | stopped at the first story: the call-out series carried forward (Maes Derw 1,029.9 on eight quarters, 740 at last year's count), or one conversion profile for every cohort (403.2) | - | Step 3 result |
| R6 | each fit against its own record: removals by fifth of gas use (2.1 against 1,741.4), the flatness of the adjusted defect rate (1.028 against 0.55, 0.883, 1.25), first-year call-outs per unit by commissioning year (0.371 to 0.741) | validation | the three records | as printed | self-confirming check: each fit judged on the total it was fitted to (the age table reproduces the register's removals exactly) | R2, R4, R5 | not graded (falsification) |
| R7 | engineers by area (2, 2, 3, 2, 3, 3; fifteen) | synthesis | the standard's times, 1,480 hours, rounded up | every admitted reading | unfinished chain: a step's figure taken from its record's own total, so the hours sum three hurried rates | R2, R4, R5 | Recommendation |

Carry-forward: R2's six figures belong to step 1 and move with S1 only; R4's six to step 2 and move with S2 only; R5's
six to step 3 and move with S3 only; R1, R3 and R6 are the working each step shows; R7 is the call.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 boiler-years at risk | Missed | Right | Right |
| R2 returning boilers' replacements | Missed | Missed | Right |
| R3 day lists | Missed | Missed | Right |
| R4 repairs from the checks | Missed | Missed | Right |
| R5 heat-pump call-outs | Missed | Missed | Right |
| R6 fits against own records | Missed | Missed | Right |
| R7 engineers by area | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "a check records fewer defects on a long day's list and when a contractor does it, and from 2027
every check is in-house on a list of nine"; rescues 2 of 7 results (R3 and R4, once the joint fit is done); its
one-step fix (only the checks on lists of eight to ten) keeps none of step 2, and with the boilers on an age table and
the series carried forward the call stays wrong (S2 fixed alone on the reflex route earns 35).
Pair estimate: the careful but hurried pass earns 10 on the v6 rubric (instruction following); a run that finishes any
one step earns 35, any two steps lost 35, 45 or under either way.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | the heating engineers' work | replacements, repairs and call-outs; also the safety checks; also the owned stock's replacements | the three kinds | the standard's scope sentence (checks by the compliance team's gas inspectors; owned replacements by the capital installer) |
| SF2 | the returning boilers | the lease schedule's 7,800; every boiler in a home the lease ever served | the schedule | the prompt ("the heat lease boilers come back") and the notice of expiry |
| SF3 | a replacement in 2027 | an end-of-life failure replaced in the year; a planned replacement | a failure replaced | the standard's scope (breakdown replacement); no planned programme for the returning boilers is filed |
| SF4 | a repair | one job for each defect a check records; one job for each check with any defect | each defect | the standard's definition |
| SF5 | the 2027 checks | one a year in every home with a gas boiler (35,350); the 2022 to 2026 average | one a home | the standard and the stock file |
| SF6 | the 2027 standard of a check | in-house on a list of nine; the contractor's way of working | in-house, nine | the prompt (the framework ends) and the standard's list of nine |
| SF7 | a day's list | completed checks by engineer and date; every visit including no-access | completed checks | the standard (a list of nine checks); same call (no-access visits are texture) |
| SF8 | the heat pumps' population | units commissioned by 31 December 2026; also 2027 installs | by December 2026 | the prompt ("already fitted") and the grant round's closure |
| SF9 | a call-out | a ticket; a ticket re-opened counted twice | one per fault, re-opens merged | the log's re-open field; same call |
| SF10 | an area's establishment | hours over 1,480 rounded up; rounded to the nearest | rounded up | the standard |
| SF11 | gas use | the file's annual kWh, actual and estimated reads alike; actual reads only | every home's figure | same call (the estimated reads are texture; the use index is fitted as a power and in twentieths) |
| SF12 | the go-live | the register's first entry date, 1 January 2016 | 2016 | the register's header and first removals; from 2018 is in the battery |
| SF13 | a breakdown replacement's removal reasons | every reason on the register; the condemned codes read as repairs (standard 3.3) | every reason | the standard's 2.1 ("A boiler condemned as unsafe and taken out counts as one that has broken down beyond repair."); every removal is followed by a new boiler at the home |
| SF14 | the day's list in the joint fit | a count of checks; its log | a count | ruled out by its figure: by employer and list length the defects over expected give a chi-square of 16.4 on the count form (p 0.29 on 14 degrees of freedom) and 26.9 in logs (p 0.02, past the 5 per cent point of 23.7), in-house on lists of five or fewer and eight or more 1.019 and 1.002 against 0.951 and 1.078 (Pen-y-Bryn 887.6 in logs); the blocks quote it |
| SF15 | the boiler-years' first year | the year after fitting or 2016; the years before 2016 left in | the year after fitting or 2016 | the blocks state it (no boiler on the register was removed in its fitting year); left in, Glan-y-Don falls to 81.8 |
| SF16 | step 1's population and step 2's window | every boiler and every year of checks; a level per area, the returning boilers' makes, 2026, 2024 to 2026 or 2025 and 2026 checks, each area's own cohorts in step 3 | all of it | same call; each taken into its band at 3 per cent of its own value, the room stopping halfway to any of the step's wrong forms (Glan-y-Don 95.3 to 116.3, Cwm Tawel 749.3 to 818.9, Bryn Heulog repairs 929.9, Bryn Heulog call-outs 176.0) |
| SF17 | step 1's gas-use link and the calendar year | gas use to a power; as an exponential; a level for each calendar year beside age and use | the power, no year level | ruled out by their figures: the exponential's fifths chi-square 65.7 against 1.9 for the power; a level for each year improves the fit by a likelihood ratio of 12.8 on 10 degrees of freedom (p 0.24); the blocks quote both |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| standard times | 14 hours a replacement, 2 a repair, 2.5 a call-out | heating_service_standard_2027.pdf, the schedule of standard times |
| an engineer's productive year | 1,480 hours | heating_service_standard_2027.pdf, the establishment section |
| the 2027 list | nine checks a day, in-house | heating_service_standard_2027.pdf, the compliance section |
| checks a year | one in every home with a gas boiler | heating_service_standard_2027.pdf; lettings_areas_2026.csv for the homes |
| returning boilers | 7,800, fitted 2009 to 2013 | heat_lease_handback_schedule.xlsx |
| register go-live | 1 January 2016 | boiler_register_2016_2026.csv, its first rows and the register's header |
| last heat-pump installs | December 2026 | heat_pump_grant_round_closure.docx |
| a condemned boiler taken out | a breakdown replacement | heating_service_standard_2027.pdf, 2.1 |
| the hazard's exponent on gas use | 1.887 (the world 1.90) | estimator family spread: power, quadratic, twentieths, band widths and windows, continuous time, a level per area, the returning boilers' makes (Glan-y-Don 95.3 to 116.3) |
| the contractor effect and the slope a check | 0.782 and -0.0713 in the log (the world 0.80 and -0.075) | estimator family spread: logit, bands, quadratic, an employer's own slope, 2026 or 2024 to 2026 checks (Pen-y-Bryn 940.9 to 1,003.1) |
| the lag profile and the young cohorts' level | from cohorts 2021 to 2023, own level from two quarters on file | estimator family spread: other mature windows, one or three quarters, a blend, by area, monthly cohorts, each area's own cohorts and profile (Maes Derw 519.3 to 542.7) |

Variant battery: 24 variants (six of step 1's form, five of step 2's, seven of step 3's, and six crossed), every
variant filing the golden call; core.py's setting grid (72 settings of the cut-off and series shortcuts) lands at
most one figure of a step at any setting, and its strong-run grid (20 wrong forms, 133 pairs) files a wrong call for
every two steps lost.

## Frontier check

Run routes: generous (age times use as the clock, each effect read on its own table and both applied, the cohorts'
rising level carried forward as a line) files (3, 3, 4, 3, 4, 4), twenty-one; calibrated (the age table scaled to each
area's own removals, area and who checked fitted, the series' line scaled to its 2026 back-test) files (3, 2, 3, 4, 3,
4), nineteen; hedge (the age table, the recorded rate and last year's call-outs kept central) files (2, 2, 2, 2, 3, 3),
fourteen; cut-off (homes split at a use quantile, days over a list length dropped, cohorts past an age only) files (2,
2, 3, 2, 2, 3), fourteen, and each of its 113 further settings files a wrong call. Each earns 10.
Validation handles: none for a stump's quantity. No file records a lease boiler's failure, a 2027 check or a 2027
call-out; the in-house checks at Glan-y-Don observe its own 2027 condition but not the four contractor-only areas, and
the contractor effect they identify is the fitted quantity, not a score of it.
Forward window: every graded figure is a 2027 quantity no record's own mean restates: the register's last three years
put Glan-y-Don's returning boilers at 65.7 replacements by removals per boiler, the check record's recorded rate puts
Pen-y-Bryn at 640.7 repairs, and last year's call-outs put Maes Derw at 740.

## Tried and rejected

- The seed's own stump, residential density against daytime presence, rejected at the draw on 2026-10-18: with the estimand filed as the people present, choosing presence over residents is reading the estimand (data semantics); left unfiled, the call is not determinate.
- Network ride times against straight-line catchments (urban network analysis), rejected at the draw: a filed twenty-minute ride makes the street network the literal method, so the decisive step would be rule application.
- The plug-in bias of the weighted density from noisy survey counts per tract, rejected at the draw: the same insight as task253 (sampling noise counted as signal).
- Attendance conditioned on commute distance as a continuous covariate, rejected at the draw: the functional form opens forks on every graded figure; the county type of residence carries the same structure with nothing to choose.
- A mobile-device presence panel, rejected at the draw: a column holding the deciding quantity scaled, which R1 forbids and which reads the call off.
- Six distinct winners on six rungs, tried in the prototype on 2026-10-18: consecutive corrections move the cores too little to clear 1.15x margins at every rung; the ladder keeps three rungs with their own winners (every job present, the share by industry group, the share by industry group and county type) and the work-from-home reflex as a hazard landing on rung 0's metro.
- The draw's prototype shares (other services 0.80, 0.45, 0.20 against a survey mix of 0.45, 0.30, 0.25 in every industry), set aside at stage 2 on 2026-10-18: a quarter of every industry's workers living outside their workplace's metro is not the national pattern; with the survey's mix by industry (other services 0.48, 0.30, 0.22) and the realistic shares, two office cores cannot both clear 1.15, so Corrisford became a port and logistics core whose drivers and remote sales staff, living mostly outside the metro, are seldom on the premises.
- The draw's registration slot, set aside at the end of stage 2 on 2026-10-18: the draw-time `guard.py check` ran before the pull that brought in task165 (composition_mix, operations_director, registered at 14:10) and task167 v2 (population, E, method_or_model_selection, 06:59), so the card filed at 16:11 carries ban.strategy, ban.role and test.same_driver BLOCKs against them; three conditioning-transfer drivers in one batch is the template the bans exist for, and the composition stump is this seed's own pitfall, so the design is kept and the card re-registered once the batch has moved past them.
- Architecture 1 (the survey's share of weekdays on the premises carried onto each commuting flow within industry group and the type of county the worker lives in), spent at stage 4 on 2026-10-18: the isolated reader, working the cut pack cold at medium effort, carried the share by industry group and HOMEREL onto every flow as a matter of course and committed Tessavon at 28,805 against Corrisford's 21,709 (`score_reader.py` exit 1, the call 5 of 5, every core density); the decisive rung was readable through the schema, because the survey carries the residence relation as a column the codebook defines against the workplace's metropolitan area, which types every flow through the delineation file, and an analyst carrying a survey rate onto counts carries it on every classifier the two sources share, so the stratum the design called decisive is the careful analyst's reflex. The judge found the call forced and Gate H passing, and two ask forks (a workplace outside any metropolitan area is HOMEREL 4 in the codebook where the golden typed those flows 3; Ask B's partner-shop rule unfiled). In this world a stratification the survey's own columns invite cannot carry the stump; the re-root draws a decisive step no classifier the sources share can reach.
- The seed DA18's world itself, set aside at the re-root on 2026-10-18: every lever the weekday-presence measure offers is a rate carried within strata the survey and the counts share (residence relation, commute distance, shift times, firm size), which the careful analyst stratifies on by reflex, or a choice the board paper already files (residents, primary jobs, latest releases, the core's tracts).
- Length-biased sampling (a census-day stock of stays weighted by inverse length, a stop's random-arrival wait), set aside at the re-root draw: task264 in this lane already weights members sampled in proportion to their events, and a wait read with the inspection paradox is the transit field's standard excess-wait formula, a reflex for a strong solver.
- Measurement-error deconvolution of a distribution's tail, set aside at the re-root draw: task246 deconvolves measurers' error and task253 in this lane shrinks noisy unit averages.
- Values below varying detection limits, detection-corrected counts, dual-list capture and capacity-censored demand, set aside at the re-root draw: task189, task242 and task462, task196 and task448, task168 carry them.
- A return-wave nowcast for leavers whose window is open (the seed DA19's natural stump) and a nowcast conditioned on whether a leaver's post is held, set aside at the re-root draw: task157 carries the calendar-gated return wave, and the held-post nowcast is a composition shift (`composition_mix`), banned against task165 in the window and spent three times in this lane.
- The stage-2 contraction model (each cell's density proportional to its habitat quality to a power solved each year), set aside at stage 3 on 2026-10-18: a large power pulls the deep band's own cells apart, so the band does not hold together and the survey's plain mean sat within noise of the stratified mean (Halmorie Deep 39 to 47 per cent against Brettach Bank's 48 in the structural runs); replaced by band multipliers, the basin read by depth band, with Halmorie Deep enlarged to 80 cells so its deep band is a tenth of the area, which puts the plain mean 14 points under the stratified mean before any noise.
- Torn and weather-missed survey stations placed anywhere, set aside at stage 3 on 2026-10-18: on Halmorie Deep or Brettach Bank a balanced-panel or imputation reading moved a graded fall across its rounding edge in most seeds; the torn stations are on Vallaskie Hole (rough edges to the hole) and the missed one on Cullardy Patch, and the call, both falls and the gap are asserted unchanged under either reading.
- Seeds 1 to 200 searched on cut packs for the ladder's margins, every graded figure 0.12 or more from its rounding edge, the gap the same from unrounded and rounded falls, the convergent readings printing alike and every ask figure missed by the cracker and the over-cleaners: seeds 22, 40, 67, 69, 94 and 184 passed; 69 kept, the widest clearance (0.31 points) with every rung's margin 1.18 or more.
- Architecture 2 (the members' catch rates against the autumn survey's fixed stations, each depth band weighted by its share of the ground's stock area), spent at stage 4 on 2026-10-18: the isolated reader, cold at medium effort, went to the survey first and weighted the bands by area as a matter of course, reading plan 4.2's "weight of haddock on its stock area" with the manual's equal stations per band, and committed Halmorie Deep at 63 per cent against Brettach Bank's 52 with every fall (`score_reader.py` exit 1); it never weighed the logbooks. The judge found the call forced and Gates G and H passing. A survey whose design document describes its strata and allocation, under an estimand filed as a total over an area, makes the design-based estimator the careful analyst's default rather than a stump; the preferential-sampling rung below it is never reached by a reader who reads the plan first.
- Architecture 3's first draft (a motor mutual's 2027 telematics pilot region by January to September claims frequency, the claims not yet notified completed claim by claim on their own notification channel's development, pooled or regional development over-completing the region that moved to the app), dropped before registration on 2026-10-18: it is task181 v2's per-route delay completion, which a solver landed once the estimand was filed, with task451's handler-speed change on top; a channel column makes the per-channel development the careful analyst's reflex.
- Re-root screens on 2026-10-18 before this draw, each set aside with its record: values below detection limits (task189, task190, task183, task248, task246), Pareto interpolation within an income band (task264's own rejection: no decision rests on it), a concentration-discharge rating curve's retransformation (task135 v1 and task452 v1: the textbook construction was the default), anchor equating of two test forms (task450, task464), demand censored at capacity (task168, task147), dual-list capture (task248, task253), informative dropout in a growth curve (task257: multiple imputation lands without the insight), the dissimilarity index's small-unit bias and tempo-adjusted fertility (each estimand names its method), beta-binomial reach extrapolation (two collinear forms fit four insertions alike) and classification consistency at a cut score (classical and IRT estimators split the figures).
- The first informative-censoring prototype (the retirement hospital's patients diagnosed later, 2026-10-18): with a worse class mix at diagnosis its true survival sat so far below the urban hospital's that Kaplan-Meier found it too; its difference now lies in age (death rates 1.10 to 1.18 times and worsening 1.25 to 1.4 times the others') on a mix like theirs, and the cardiology group's departure ends follow-up for over half of Wrenhaven's patients, so the worst-case and complete-case routes fall on Wrenhaven, not Gullhaven.
- The stage-3 world with Gullhaven's moves high in every class (a north intercept of -5.2 to -5.5, a death multiplier of 1.22 to 1.25), set aside at stage 3 on 2026-10-18: a third or more of Gullhaven's patients moved north within two years, more than a retirement coast's return of the frail carries; the moves now concentrate on class IV visits (a quarter of them end in a move) with the death multiplier at 1.16, so 22 per cent move, 96 per cent of them in class III or IV.
- Seeds searched under the kept world on cut packs (2 to 81, 302 to 347, 502 to 547, 2026-10-18): every rung's pick and margin, every form of the decisive estimator printing the same whole percent for every hospital, the golden 0.1 or more from its edges and every ask figure missed by the cracker; 28 and 515 passed, 28 kept (515's truth separated Gullhaven from Fennick by 0.7 points only). Seeds 2 to 123 of the earlier world, searched alongside, were dropped with that world.
- Ask B's re-enrolments under the new record number as its primary device, set aside at stage 4 on 2026-10-19: every solver maps the record numbers through the crosswalk to link the Florida deaths, and with every number current the re-enrolments show as one patient enrolled twice; the round-1 reader left all 143 out and hit all ten figures. They stay as a hazard.
- The overwritten diagnosis dates at the 2025 year end (a November 2025 module update), set aside the same day: they took December 2025 diagnoses out of a count by the date shown while the re-enrolments put patients in, and on the registry as it stands the two cancelled on one of Fennick's figures; at the 2024 year end both move the count the same way.
- Brenmoor's first mix at diagnosis (34 per cent in class III or IV), set aside at stage 4: the default path's gap, Fennick to Brenmoor at 2.26, printed 2 like the golden's Gullhaven to Fennick at 2.08, so a Kaplan-Meier response stated the graded gap's number.
- The relocation recorded on the date of the visit where it was reported, set aside at stage 4 on 2026-10-19 (the round-2 judge's SEND_BACK, margin_or_boundary_fragility): an analyst who takes the class from the visits before the loss date drops that visit and carries a third of Gullhaven's movers from the milder class of the visit before, which put the landmark and fixed-class estimators at 66.9 to 67.3 against the golden's 64.9 and the gap at 2, 1 or 0. The registry now records a relocation when it processes that visit's note, one to four days later (manual 3.3), so the last visit precedes the loss date under every convention.
- A move allowed only after a quarter in the same class, tried the same day to close that convention instead: it made the move depend on the class history, so weights by the class at the visit no longer matched the moves and the projection fell 0.4 to 1.1 points below the weighting in every seed searched.
- The re-consent deadline of 1 April 2024, moved to 1 January 2025 the same day: 942 withdrawals with up to twenty months left carried Wrenhaven's figure from 71 to 73 across the estimators; with a year at most left it holds at 72 under every one, and leaving the withdrawn out still names Wrenhaven.
- The round-1 and round-2 world (Gullhaven's class-specific death rate 1.16 times the others', class IV improving 8 per cent a quarter, moves at 2.2 per cent of class III visits and 24 per cent of class IV), rejected after stage 4 round 2: the judge's class-adjusted estimators put Gullhaven between 64.9 and 67.3 per cent; pooled outcome models imported the other hospitals' death rate and the fixed-last-class and landmark models misread the movers' improvement, so the gap read 2, 1 or 0 by method.
- A seed search in that world with the relocation dated after the reporting visit (450 seeds), rejected: two seeds kept every by-hospital form in one bin, none with the pooled forms agreeing, and their leads were a point; luck in the seed was not a forced answer.
- Wrenhaven's re-consent on 1 January 2025 with three in four withdrawing, rejected in fix pass 2: its 2023 patients carried up to a year past the withdrawal spread the estimators 0.5 points on Wrenhaven; the deadline moved to 1 May 2025 with nine in ten withdrawing, the spread 0.3, the dropped and dead-counted readings still on Wrenhaven.
- A later deadline with Wrenhaven's mix unchanged (1 March or 1 May 2025), or 1 June with it sicker, rejected in fix pass 2: too few withdrawals for the dropped and the dead-counted readings to land on Wrenhaven rather than Gullhaven, and the complete-case route then lands Gullhaven within a point of the golden's figure.
- The discrete projection counting a death only within 91 days of a visit, corrected in fix pass 2: a visit kept late or missed dropped about one death in twelve, so the projection ran 0.2 to 0.5 points high on Gullhaven.
- Ask A asked as "the NT-proBNP tests its laboratory reported", replaced in fix pass 3: read literally every released row is a reported test, so counting a corrected specimen once rested on a supersession rule no file states (stage 4 round 3's judge); the unit is now the specimen, filed in the prompt, and no correction crosses the referral level.
- Portal round 1 (2026-10-28): both responses missed the call (rubric average 12.5); both determinism judges failed it as answer_contradicts_files, reading the charter's 3.2 ("Every patient ... counts, including patients the registry no longer follows") as the deaths on file over every patient, a lost patient counted alive (R0, Fennick). Not a redesign: closing the reading leaves the default path (Kaplan-Meier, Fennick) where it was. Repaired at the WHAT only: 3.2 now puts every patient in the share and says the registry does not learn of the deaths of the patients who left follow-up; SF13 asserted; the write-up's steps say why the deaths on file cannot stand for survival and why the class at the move carries a lost patient's chance of dying. No estimator filed.
- Determinism repair, round 1 of the portal (2026-10-28), sent back: with 3.2 reworded the re-judge (pass 5) accepted the crude reading as closed, then returned NOT_DETERMINISTIC, SEND_BACK. Gate C: plain Kaplan-Meier, every move as ordinary censoring, is a standard reading every filed rule allows and names Fennick (61.16 against Gullhaven 62.35), while carrying the lost from their class is filed nowhere; Gate G: the mechanic classed single_conceptual_flip, a standard statistic rejected as misleading. Two corrections of one graded quantity (determinism-check section 3): filing the class-carried estimator makes the decisive step rule application, filing Kaplan-Meier makes Fennick the answer, so the stump lives in the fork and no closure keeps it. Redesign of the decisive step at stage 2 (/build task6 from 2): keep the registry world if a split off the censoring treatment can be found, else re-root. Carry forward: 3.2's wording that closes the crude reading (every patient in the share as they were at two years; the lack of a death on the registry's files does not show a lost patient alive; a first wording, "whose deaths the registry does not learn of", was still read as alive by default), the deck's embedded-workbook stamps pinned, the Linux-only rebuild, and block 1's Wrenhaven count, 347, which did not reproduce (931 every CNR event, 336 those inside the two-year window).
- Architecture 4's first card labels, Gate G `forecasting` and strategy `composition_mix`, withdrawn on 2026-10-28 before any data was cut: the vocabulary defines forecasting as a forecast the correctly read past does not pin, and this design's closed years pin the development; composition_mix and the executive forum then met task270 v11's bans. Redrawn to method_or_model_selection, forecast_method_backtest and committee_or_panel, each the honest key.
- A notifying-channel column on the claims extract (Policyholder, solicitor, claims-management company and the rest as one field), rejected at stage 2 on 2026-10-28: with the Standard's back-test filed, every grouping the extract's own columns offer is an enumerable model class behind a shipped test, which the library records as an answer key (task38). The extract keeps the claims system's coarse notified-by field, and the firm type lives on the representatives table.
- Region-level development as the default, with no filed selection criterion, rejected at the draw: task127 v3 and this slot's architecture 3 died at the judge for leaving the method open. The Standard files the back-test in general terms and puts regional estimates on the whole book's factors (3.2), so each region's own development is against the text as well as failing 2022.
- A Severn own-damage rate at its first value and a Pennine wave of 0.55 per 100 car-years, measured on the prototype on 2026-10-28: the route split itself named Mersey and Severn (Pennine 8.03 against 8.25). The wave became 0.85 per 100 car-years and Severn's own-damage rate 7 per cent lower; seed 5 is the first of six where every route-based development prints the same five figures and the back-test separates at 1.1 against 6.8 per cent.
- Ask B (private-car claims notified on 2026 accidents by region, injury against the rest, the online notification journey's abandoned first records as its device), retired at stage 4 on 2026-10-28: the determinism judge's first pass found the call and Ask A uniquely forced and Ask B open, because no shipped file says the abandoned record is the phoned claim and the Standard's 2.1 ("every claim notified counts once, including claims closed without payment") reads literally for counting it. The device cannot be both determinate and silent: identity filed or carried on the row, the careful solver executes 2.1 and the cracker keeps the ask; left unfiled, it is a fork. The twins were taken out of the world (2026 rows only, no figure of the call moved) and the ask layer became the cars on cover by all three covers, the reconstruction the judge confirmed.
- Architecture 4 (a motor insurer's 2027 telematics pilot regions, the claims not yet notified developed by notifying route, the route built by joining each claim's representative to the representatives table), spent 2026-10-31 on the learning loop's paper screen: the route sits one join away (the notified-by field and the representatives table) and development by notification channel is the reserving field's own refinement, so the decisive rung was a reflex; the slot moves to marketing-consumer-research (segmentation-market-structure), a new world, dataset, generator and prompt shell.
- Marketing draws screened on paper before this one, 2026-10-31: excess duplication judged over shoppers whose stores stock both brands (task281's note: filing the co-availability population is rule application, leaving it unfiled forks the call); a receipt-scanning panel whose submissions rise in a brand's bonus weeks (the correction needs a submission model, so the estimator family is open); a sub-panel's cross-media duplication applied to the full panel (one consistency check of the sub-panel's TV reach against the full panel's lands it); an exposure crediting quirk in the as-run log (reading what a record means, data semantics); mystery-shopper audits inflated by detection (the calibration against the CCTV census is the natural data-fusion reflex and reaches the golden).
- The bank-card reference carried on the till lines themselves (a card alias beside the Rewards card on every row), set aside at stage 2 on 2026-10-31: a self-join on a column of the main file is the one line of code the survivor anatomy's Link test refuses, so the card reference lives only in Faircourt's settlement file, reached by a match on terminal, time and amount.
- A card acceptance cost by store and quarter as the settlement file's own ask, set aside at stage 2 on 2026-10-31: the cost belongs to another owner (finance) and the organisation already has it on Faircourt's monthly statements (H18); the settlement file's second use is the counter's card payments instead.
- The Roastery's own loose beans at the counter, set aside the same day: a home buying them would open a fork on what buying the Roastery means; the counter sells guest roasters only.
- A link standing on any single shared payment, measured on the prototype on 2026-10-31: with one in three couples' links resting on one or two shared payments, a reading that needs two or three moved Oro Rosso's share by six points and named Nordhavn at three; a home's shared card is now a habit (used three times or more by each card it links, the weaker uses falling back to the member's own card), so one, two and three shared payments build the same homes.
- Counter labels matched only to card payments, set aside the same day: the counter's card takings would tie to the sold labels (an oracle for both devices); cash customers pay at the main tills and the counter terminal also takes accessories, so no total ties.
- Seeds 1 to 81 and 101 to 266 screened on the in-memory world on 2026-10-31 for every rung's winner and margin (1.15, the decisive 1.2), the runner-up a point clear of third, every share off its rounding edge (the call and runner-up by 0.15), the gap rounding alike from unrounded and rounded shares, link thresholds identical, online accounts alone never naming the call, both asks' figures off their edges and the cracker missing every ask figure: seeds 263 and 276 passed; 263 kept (its one-line adjustment stop keeps 4 of 20 against 276's 11).
- The counter's card terminal as the only way to pay, and a scale clock reset in April, set aside in the stage 3 build on 2026-10-31: with no cash route the counter's takings tied to the sold labels, and a two-week April reset moved only three cells; cash labels now go to the main tills, the reset runs 22 June to 14 July across the second and third quarters, and the funding rates are odd cents so no quarter sits on a half euro.
- Multibuy deals whose cheapest pair cost less than the deal price, found in the stage 3 build: a pair of Cafetto Original 200g at 14.98 against a two-for-15.00 deal produced negative savings; every deal now lists packs of one price.
- The counter's matching left to windows the pack never stated (stage 4 judge, FIX_NOW): 122 card sales read two ways at
  one total and 114 cash lines had two same-priced labels; the board now files the 25 minutes, the same day and the
  void at closing, and the generator re-weighs any label that allows a second reading under any window near them.
- Architecture 5 (the rival whose buying homes least often also bought the Roastery, homes assembled from the Rewards cards and online accounts that share a bank-card token in Faircourt's settlement file), spent at its first portal round on 2026-11-07: both responses named Oro Rosso, each building homes through the settlement file's card reference (one response lists its "household-linkage" assumptions). The prompt and the brief file the unit as the home, which determinism requires, and once the home is filed the shared payment card is the only record that joins two cards, so the linkage ran as a work order: filing the estimand announced the rung, and the construction is the join that cleaning the data already asks for (Layer 1 carrying the stump). No closure keeps it, since leaving the unit unfiled forks the call between cards and homes. The slot re-roots to architecture 6 in another world, dataset, generator and prompt shell, with a decisive step that no filed unit or join announces.
- Architecture 6's first candidate, set aside at the draw on 2026-11-07 before registration: a Lisbon ticketing marketplace's internal service latency SLIs read from a trace store kept under head-based sampling set per entry route, each downstream span inheriting its trace's entry rate (checkout in full, search at one per cent), so the services checkout calls look slow until each span is weighted by the inverse of its trace's entry rate. The setting and driver hit no slot note, but task452 v2 (shipped) already teaches the insight: weight each sampled record by the inclusion probability of the stratum it was drawn in, not the grouping it is analysed by. One sentence covers both, so the draw would read as a clone. The guard also showed the signature crowded: gap population with method_or_model_selection is spent on G14 (ten builds), G9 (five), G6 (nine) and E (the slot's own architecture 1), and G12 is banned against task190.
- Architecture 6's second candidate, set aside at the draw on 2026-11-07: a ride-hailing platform's 2027 background-check vendor, which moves a driver sign-up inside the activation target only where the check cleared last, the other requirements (documents, vehicle inspection, training) running alongside it. The slot screen found it spent: task127 v2 (the portal landed it) credits an intervention only with the replaced step's excess over a concurrent step, and task472 v2 credits saved work only where it moves a release into an earlier window.
- Architecture 6 first drawn with a per-service hourly sampler (2026-11-07, registered 21:54:53Z, pack built and golden
  reproduced on seed 2718): it cleared the ladder on 51 of 60 seeds (golden ratio 1.31, wrong-route margin 0.14) and was
  superseded before stage 2, because once a service's kept spans read flat at the sampler's target each hour, the hourly
  reweighting is one join from the load balancer's counts and both top responses would take it; it is rung 3 here.
- SLIs to two decimals on the edge-sampler world (2026-11-07): the standing estimators (Horvitz-Thompson on the balancer's
  count, Hajek, hour-calibrated) spread 0.01 to 0.08 points on the internal services, so almost no seed held all three on one
  two-decimal figure; SLIs are reported to one decimal, the precision 744 hours of about 24 kept traces an edge service carry
  (the golden and the world's truth differ by 0.05 to 0.1).
- accounts' sign-in texts sent through notifications (2026-11-07): 4 per cent of sign-ins, about one kept text an hour, each
  weighted at about 150 requests, moved notifications' estimate 0.3 points between seeds and opened the corridor to 0.08;
  removed from the call graph.
- Partner-gateway's seat inventory read set to a target slow share (2026-11-07): 0.25 per cent at 1,000 ms forced a 340 ms
  median, which alone put 19 per cent of seat maps over their 500 ms line; set to a fixed 85 ms read.
- Ask A, each service's releases and rollbacks in 2026, dropped at the rubric repair on 2026-11-08: both platform runs
  rebuilt production's history from the pipeline log and the rollout history and filed every figure the rubric tested
  (12 points, run 1 off the call included); the reconstruction is part of a frontier run's battery and no figure reads
  the SLI, so it could not be re-sited downstream of the deep step.
- Ask B, each service's cloud cost by half, dropped at the rubric repair on 2026-11-08: both runs followed the
  replacement links, converted US dollars at each invoice's rate and netted credits, filing every tested figure (19
  points each); no cost figure reads the SLI.
- Ask C as every service's customer-facing incident minutes by half, replaced on 2026-11-08 by the minutes in which an
  incident named at least one of the services that ran over: run 1, off the call, read 5.2's naming clock and kept all
  17 points while run 2, on the call, read the export's final lists from the declaration and lost them; per service the
  cells of services both paths name are free to a careful run off the call, while the union over the call's services
  moves with the call (1,545 and 907 against the default path's 1,518 and 755) and keeps the naming clock as the ask's
  own judgment (1,571 and 1,067 on the final lists).
- Critical components 2 and 3 (journey-search, places, seat-map and notifications at 1.3, 1.5, 1.5 and 1.6; fares,
  tickets, accounts, booking and payments at 0.6, 0.6, 0.7, 0.4 and 0.3), replaced on 2026-11-08: each is an edge or
  single-caller service the default path reproduces exactly, so run 1 kept their 14 points (rubric rows 3, 4 and 20) off
  the call; replaced by the trace mix behind partner-gateway's weights and the start-order and programme figures.
- Every service's share of the over-threshold requests as a column of service_sli_2026.csv, set aside during the
  2026-11-08 repair: booking, payments and tickets round to 0 and notifications to 1 per cent on every rung, so four of
  ten cells are free to the default path (a shallow keep of 21 per cent and a paper pair of 61.8); the shares sit in the
  review for the services the call names, where the default path keeps one of five.
- The incident ask's naming clock as its own judgment, closed on 2026-11-08: the determinism judge read PR-SLO-3 5.2
  ("named it at the time") as not saying which record defines naming, so the final-list reading (1,571 and 1,067) is a
  licensed alternative, and a loss there is a misread clause rather than an analytical one; the prompt now pins it
  (SF16), with the minute unit (SF17) and the joint share's base (SF18).
- **Architecture 6, returned at final review (2026-11-09, version 17, every platform check passed).** The breach list turned on one thing: each kept span weighted by its root edge service's hourly keep share, which moved only partner-gateway (1.4 to 2.9 per cent against 2.0, four services over to five). The reviewer called it a shallow hidden factor (built into the data so it decides one service; a single weight once noticed) and asked for the sampling to touch several services partially and for the breach list to rest on several connected pieces (weighting, periods, incident attribution). Re-rooted to a results chain in the same world, on the reviewer's own direction.
- **Architecture 7 at stage 2 (2026-11-09): five measured redesigns before the chain held.** An incident at the Cyber Week peak made journey-search and seat-map cross their budgets on attribution alone (an edge flip, the review's own example of a planted factor): the faults moved off the campaign peaks and journey-search's threshold to 1,500 ms. Notifications first flipped on the weighting alone (0.65 against 1.32): its slow operation moved to the thinly kept caller. "Most slow requests in the window" then attributed every flip correctly, so the root weighting alone rescued half the results: the 26 December incident gained the queueing of accounts' sign-ins behind the SMS calls, which out-slows the true cause on every simple measure but not on its onset. Seeds: 12 of 39 held the list, 3 of 20 every margin; seed 2711 chosen. Health probes were dropped from the export (as roots of internal services they gave absurd weights; the edge sampler never sees them), and the SMS incident's pre-symptom evidence was widened (the fault from 17:00, accounts' queueing from 18:30, more sign-ins sending a code) after the independent verifier dated it to accounts on five spans.
- **INC-1619 as the only incident where a blocked caller outran the fault, rejected at stage 4 on 2026-11-09:** the
  hurried attribution went wrong in that one incident, which alone decided notifications, the returned shape (one
  constructed factor deciding one service) in the attribution leg; rebuilt with the same pattern in INC-1611 (deciding
  fares) and INC-1579 (deciding nothing), every slowdown ramped from uneven times, and three faults strengthened so the
  over-budget intervals clear their budgets by 0.08 or more.
- **The shipped architecture 7 against the strong run, measured on 2026-11-09:** a run dated every cause right and lost
  only on the weighting; with the careful pass calibrated to it, the weighting sentence rescued three or four of six
  results (level 3). Levelled up with the store's retention (the dropped first eleven days of December, filled at their
  load), which the run's own habits do not catch; the cut is backed up in ~/Documents.
- **Early-December campaigns at saturation (3 and 10 December), rejected while levelling up:** they drove
  partner-gateway past anything the held days show, so every fill extrapolated and the forms disagreed by up to 0.27
  (journey-search 0.63 to 0.90); the first fortnight is now ordinary trading, as the calendar has it.
- **A New Year sale from 11:00, rejected:** its midday hours saturated seat-map and bent its load curve, losing
  INC-1570's onset; the sale runs on the evening only.
- **24 kept traces an hour, rejected:** the held hours' over-threshold counts were too sparse for the fill forms to
  agree at one decimal (places 1.36 to 1.47); 60 an hour.
- **The getaway push on the evening of 17 December, moved to the 16th:** it ran under INC-1594 and its load bent
  notifications' curve, so a rolling-median dating flagged a false rise; the verifier now dates by its own changepoint.
- **The onset rule at 1.4 times on any split, rejected:** it fired on 37 per cent of placebo windows, a last few noisy
  spans passing for a rise; now one sustained changepoint (half an hour and twenty spans each side) at a doubling, 6 per
  cent, and the four faults at 1.6 to 1.8 times that sat under the quiet days' floor are 2.6 to 2.8 times.
- **The verifier's rolling median as the check of the owners, rejected:** it was rival evidence (no window got both
  deciding incidents right uncalibrated); the rival detectors now sit in checks R7, calibrated on placebo windows.
- **Architecture 7 as shipped, returned on 2026-11-22 (review sheet of November 22, reward 45.0, Stumped passed, Determinism (main) failed):** journey-search's verdict turned on how the 274 hours before the export were filled. Reproduced on the shipped pack on 2026-11-25: 1.33, 1.31, 1.17, 1.13 and 0.97 with two to six load bands, 0.89 with seven to thirty, an isotonic share and both logits, 1.18 matching weekday and hour, 1.36 flat, 1.32 on the export's hours alone. The fork-is-the-result test: a flat fill is the export's own share, so closing the fork toward any fill the reviewer named puts the hurried figure in the band; the result is redesigned, not pinned.
- **The reviewer's second fix taken as it stands (journey-search moved clear so every load fill agrees), rejected on 2026-11-25:** with no record of the early hours every fill is an extrapolation, the honest family runs from the flat share to fine load bands (partner-gateway 2.3 to 3.1, places 1.4 to 1.7), every SLI's accepted range would have to hold it, and the hours before the export would grade nothing. It removes a judgment and loosens every figure.
- **The reviewer's first fix taken as it stands (the early spans shipped), rejected the same day:** nothing is left to estimate and the remedy is a union of two exports.
- **A load balancer latency statistic for the early hours, a slow-trace triage pull and a kept-trace index, each screened on paper and rejected the same day:** an all-request latency figure per service and hour scores any weighting against a known answer and hands the trace roots' weights over; a slow-only pull needs each early hour's kept-root count, which only the sampler's rule gives, and its remedy is the weights again; an index of root durations measures the edge services with nothing to build.
- **The tracing store's span metrics on the OpenTelemetry default boundaries, kept (2026-11-25):** the store's own hourly duration histogram of the spans it ingested outlives the spans, so the early hours are recorded, at a coarser grain: no trace, no root, and five of ten thresholds inside a bucket. The verdicts are forced by counts; the figures need the bucket split and the callers' weights.
- **Booking at 3,000 ms, payments at 2,000 ms and tickets at 1,500 ms under the span metrics, rejected:** each threshold sat in a bucket holding 1 to 12 per cent of the early hours' spans, so straight-line interpolation inside the bucket moved booking, payments and tickets across their budgets. Tickets at 1,000 ms and payments and booking both at 2,500 ms were infeasible (a ticket request's partner call alone exceeds 1,000 ms too often; a booking cannot be faster than the payment it waits on). Kept: booking 2,500, payments 1,000, tickets 2,500, each a boundary.
- **Partner-gateway's availability latency spread at 0.40, 0.37, 0.46, 0.48, 0.49 and 0.50, each measured and rejected:** at 0.40 journey-search sat at 0.89 with interpolation at 0.99 and the bucket's upper bound at 1.04; a tighter spread moved it up (1.45 on the export's hours at 0.37); at 0.49 partner-gateway's exact figure sat on a rounding edge (2.252). Kept: 0.52 with the availability target at 2.26 (journey-search 0.81 across December, 1.14 on the export's hours; partner-gateway 2.29), accounts' own target 1.15 and notifications' verification target 1.02 so neither crosses its line at a bucket bound.
- **The generator's corelib proof (a `generator/core.py` ending on `corelib.run`), not built for this repair:** the card was registered on 2026-11-09, before the core rule, and the same quantities (the lattice of the three judgments, the split family, the naive bridges, the load fills, the forcing block) are computed on the cut pack by `analysis.py` and written to `effort.json`. corelib's two-sided row would also refuse the third judgment as built: every bridge of the early hours, the bounds included, files the same list, which is what the review asked for.
- **freeze.py on this repair:** no mode matches a result redesigned after a determinism return (graded figures move by design: three thresholds, journey-search's level, every SLI through the measured early hours); both modes' outputs are recorded in pipeline.json rather than a snapshot retaken to pass.
- **The onset rule at a doubling on the repaired cut, recalibrated (2026-11-25):** with partner-gateway's availability spread widened it fired on 4 of 54 placebo windows (journey-search's own handling at the evening peaks of 18, 22 and 23 December), over the one-in-fourteen line it is calibrated to; at a rise of 2.2 times (level 1.9) it fires on 3 of 54. The seven owners were the same at every setting tried (2.0 to 2.2, level 1.75 to 1.9), so no window and no SLI moved.
- **A binomial interval as the interval result's hurried figure for every over-budget service, narrowed to the internal three:** with the early hours measured, seat-map's interval is a binomial one to 0.002 (every kept span of an edge service is its own trace at one weight an hour) and places' misses by 0.026; partner-gateway, fares and notifications miss by 0.047, 0.032 and 0.035. The interval is a supporting figure, never a judgment the list turns on.
- **The start order's tenth-of-a-count margin, restated at a twentieth:** raising notifications clear of its line at the bucket's lower bound brought it to within 8 per cent of seat-map in over-threshold requests; the order holds under all 26 splits and three weight bases, and the answer blocks name the margin.
- **The world's own unshipped early spans against the split (checks RES5):** the same list and the five boundary services identical; places (1.35) and accounts (1.19) land just under their split ranges, inside their 90 per cent intervals, from the binomial noise of which bucket spans crossed the threshold. The stated ranges are what the record supports, the intervals carry the rest.
- **A five-times sample of the same world (300 kept traces an hour, scratch run of 2026-11-25) as the truth check:** journey-search 0.71, fares 1.32, places 1.39, seat-map 1.89, booking 0.33, payments 0.22, tickets 0.67, accounts 1.18, partner-gateway 2.26, notifications 1.34 with the standard's exclusions under the world's own faults: the golden five, each of these inside the golden's 90 per cent interval where one is computed.
- **Judge pass 6 (2026-11-25, determinism mode), FIX_NOW, made in the generator the same day:** (1) the closing passage said both of a bucket's bounds give the list; the upper bound puts journey-search at 1.039, over its line unrounded: the passage now states it as a bound with its figure. (2) "Interpolation rebuilds 3.0 times places' and 1.9 times journey-search's count" held on one basis only (requests, incident-free hours); the judge got 3.2 and 2.0 on all the export's hours: the blocks now give the least on any basis, rounded down. (3) "A flat fill puts partner-gateway at 2.9" was the incident-free share; the export's own share is 3.1: the blocks now quote the export's hours. (4) The dated-causes leave-out's fares 0.8 and journey-search 1.2 sat on rounding lines (the judge's 0.745 and 1.146): wrong-route figures within 0.02 of a line are no longer printed. (5) A lognormal curve fitted to each early hour's histogram put fares at 1.35 and accounts at 1.34, outside their ranges, and is refuted on the held hours for accounts only: it is in the generator as a rival and the ranges hold it. The interval room went from 0.03 to 0.06 (an interval built on any SLI inside its range fits); places' interval stays centred on the golden's own estimate, the judge's 1.26 to 1.52 inside the room. The export holds no orphan spans in this cut; the note's mentions are gone.

- **The 2026-11-25 bucket-split cut, returned in the review of 2026-11-22's line and re-opened on 2026-12-07:** with the span metrics on the SDK's default boundaries, five thresholds (journey-search's among them) sat inside a bucket, and the split the held spans support left journey-search's bucket upper bound at 1.04, over its line unrounded, while straight-line interpolation reordered the start; the reviewer asked for per-hour slow counts so nothing is estimated for the deciding service. Closed by C1: the platform team's boundaries carry every PR-SLO-3 threshold (150, 300, 600 and 1,500 ms added to the SDK's defaults), so every early hour is counted over a boundary, every reading of the buckets returns the same counts (spread 0.000) and the split, its ranges and the interpolation and bound rivals are gone. Places' latency target moved 1.326 to 1.352 so its SLI (1.35 under the counts) is off its rounding line (1.41); the interval room went back to 0.03. The weights and the dated causes did not move, and the three judgments stay necessary (effort.py: careful 24.8, level 5).
- **Judge pass 7 (2026-12-07, determinism mode), FIX_NOW, made in the generator the same day:** (1) and (2) the careful pass and the leave-out of the weights and the early hours left payments off their lists; at 0.518 against its 0.5 it breaches as PR-SLO-3 3.4 reads ("exceeds its error budget", no rounding), and the generator had compared the one-decimal SLI. The programme, the verifier and the build now compare unrounded; both lists carry payments, checks R3 assert every route's list is 3.4 read literally and payments 0.01 or more over on both, and the golden list holds rounded or not. (3) Step 6's fill ranges (journey-search 0.76 to 1.22, partner-gateway 2.22 to 2.99) were the generator's own sixteen fills; the judge's fourteen gave 0.78 to 1.14 and 2.42 to 3.06, so the ranges depend on how a fill is drawn and are gone from the blocks and the review, which keep what every fill shows: flat, hour and coarse load fills put journey-search over, and the counts refuse them.

- **Architecture 7's world, set aside at the re-root of 2026-12-09:** Rotalinha's latency budgets could not carry three
  hard independent steps under the spec of 2026-12-07. The 12-07 repair had made the early hours a count off the span
  metrics (no estimate left in them), the keep-share weighting had been landed unprompted by a run and stood at risk as
  a catch (one weight, once noticed, finishes it), and the onset dating had been landed by a run on 2026-11-09; with no
  third method choice a strong run loses left in the world, the re-root moved to a new world in the same domain and
  analysis type (architecture 8, Brynmor's 2027 heating engineers).
- **Architecture 8's first configuration, rebuilt at hand-over on 2026-12-09:** its lattice priced each step's hurried
  form (the age table, the recorded rate, the series' line) and passed level 5, but the strong run's own forms left the
  call standing: an area level on the age table alone filed the golden call, one fit of area and who checked alone
  filed it, and with both lost and step 3 right a run kept the call and 50 (the bar fails at 50). Rebuilt the same day:
  the in-house team's lists shortened to four to eleven checks (the who-checked fit now reads the in-house rate 21 per
  cent high, not 11), Bryn Heulog 6,400 homes, Cwm Tawel 6,300, Maes Derw 3,100, the heat-pump programmes at Glan-y-Don
  135, Pen-y-Bryn 150 and Tan-y-Coed 205 units a quarter at their peak; core.py now runs the strong-run grid (20 wrong
  forms alone and in 133 pairs) and refuses a core in which two steps lost keep the call. The call did not move.
- **Checks drawn one at a time, replaced by whole engineer-days (2026-12-09):** a cell's checks were not a whole number
  of days of its list length, so the build could not lay out the lists the joint fit rebuilds; checks are now drawn as
  days.
- **Maes Derw's in-house pilot at 8 per cent, and the contractor's short days, measured and changed (2026-12-09):** at
  8 per cent the in-house checks on lists of eight to nine landed Glan-y-Don's and Maes Derw's repairs together, and on
  whole days the contractor's lists of seven or fewer landed Cwm Tawel and Maes Derw (a contractor check on a list of
  seven records about 0.93 of an in-house check on nine, and its few such days make that read noisy); the pilot is 5
  per cent with the stock above, and the setting grid (72 settings) lands at most one figure of a step at any setting.
  The list-of-seven landing is a sampling coincidence on 2 per cent of the contractor's days, so the grid's room there
  is thin (see the hand-over report).
- **Brynmor as a housing association, moved to a council's housing service at hand-over (2026-12-09):** task36 (a
  housing association's retrofit programme, registered 2026-12-08) came into the tree after the first registration,
  and `guard.py check` blocked the same organisation family and context artifact; the landlord is now a county borough
  council's housing service and the stakeholder's file the filed heating service standard. No figure moved.
- **A stock off the round hundreds (2026-12-09, stage 3):** gas homes and returning boilers by area drawn off round
  figures are a new realization of the frozen world, and on trial draws one in eight kept every margin above twice the
  battery's spread; the round stock stays as the architect froze it, and the realism sweep carries it as a WARN.
- **corelib's band over the judge's rivals (2026-12-09, stage 4):** the stretched band over a level per area, the
  returning boilers' makes and each area's own cohorts widened step 1's bands until removals per boiler landed three
  areas and the use cut-offs at 75 to 85 per cent two to four; each further rival is taken in at 3 per cent of its
  own value instead, and the list length in logs (deviance 9.6 above the count form) is ruled out by its figure,
  since a band holding it would hold the recorded rate in Glan-y-Don.
- **The deviance as the log form's rule-out (2026-12-09, stage 4, second judge pass):** a fit comparison is not a
  pin, and the log form passes the flatness check (1.014); it is ruled out by a calibration check in the manner of
  step 1's fifths instead (employer by list length, 26.9 in logs against 16.4, the 5 per cent point 23.7). The 2025
  and 2026 checks (Bryn Heulog 929.9) come into the bands at 3 per cent of their own value with the room stopping
  halfway to the step's wrong forms, since a plain 3 per cent would hold the recorded rate in Glan-y-Don (625.9).
- **Architecture 8 (Brynmor heating engineers, seed 60801), spent 2026-12-09 on platform run 1:** the sole platform run
  (`runs/arch8_round1_run1.md`, `runs/arch8_round1_triage.md`) landed the exact 15-engineer call (`2, 2, 3, 2, 3, 3`),
  cracked Step 1 (6 of 6 areas in band via left-truncated two-Weibull + `q^2` MLE, R121), cracked Step 2 (6 of 6 areas
  in band via joint employer + rebuilt list-length thinning evaluated at `L = 9`, R122), and cracked Step 3's cohort-by-age
  decay and grant closure (R123, missing 4 of 6 areas slightly high solely from a post-1,080-day tail floor
  `lambda_inf = 0.01155/yr`), earning ~83 to 92/100 (hard floor 75). Re-rooting to architecture 9 on a new world,
  decision form, and zero-build open lessons where 1D plots and standard single-layer regressions are genuinely masked.

