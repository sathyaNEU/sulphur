## Tags

**Domain:** General Statistics & Data Science (missing data, censoring and measurement error).
**Analytical objective:** Descriptive & Distribution Analysis.
**Task type:** workforce establishment from three estimated job streams, each read at the 2027 condition.

## Final Recommendation

Staff the in-house heating service with fifteen engineers in 2027, three each in Glan-y-Don, Pen-y-Bryn and Tan-y-Coed and two each in Bryn Heulog, Cwm Tawel and Maes Derw, rather than the split that puts the third engineer in Maes Derw instead of Glan-y-Don. Glan-y-Don should expect to replace 103.8 of its returning heat lease boilers in 2027. Pen-y-Bryn's and Tan-y-Coed's safety checks should raise 959.6 and 1,247.1 repairs, and Maes Derw's heat pumps should bring 523.9 call-outs.

## Supplementary Questions

### area_jobs_2027.csv

One row per lettings area: the returning boilers it should expect to replace, the repairs its checks raise, its heat-pump call-outs and its engineers.

1. How many of the returning heat lease boilers should each area expect to replace in 2027?
   a. Bryn Heulog: 25.6 replacements (band 22.8 to 27.2)
   b. Cwm Tawel: 21.6 replacements (band 19.3 to 22.9)
   c. Glan-y-Don: 103.8 replacements (band 92.4 to 119.8)
   d. Maes Derw: 41.6 replacements (band 36.9 to 44.6)
   e. Pen-y-Bryn: 18.8 replacements (band 16.7 to 19.9)
   f. Tan-y-Coed: 22.8 replacements (band 20.2 to 24.6)

2. How many repairs will each area's 2027 safety checks raise?
   a. Bryn Heulog: 974.9 repairs (band 901.9 to 1,026.4)
   b. Cwm Tawel: 777.6 repairs (band 705.8 to 843.5)
   c. Glan-y-Don: 665.5 repairs (band 630.7 to 699.7)
   d. Maes Derw: 452.3 repairs (band 431.4 to 474.7)
   e. Pen-y-Bryn: 959.6 repairs (band 910.6 to 1,033.3)
   f. Tan-y-Coed: 1,247.1 repairs (band 1,154.0 to 1,316.3)

3. How many call-outs will each area's heat pumps already fitted bring in 2027?
   a. Bryn Heulog: 170.2 call-outs (band 157.2 to 181.3)
   b. Cwm Tawel: 206.6 call-outs (band 195.7 to 212.9)
   c. Glan-y-Don: 211.3 call-outs (band 177.6 to 225.2)
   d. Maes Derw: 523.9 call-outs (band 508.1 to 559.1)
   e. Pen-y-Bryn: 430.9 call-outs (band 388.5 to 445.6)
   f. Tan-y-Coed: 538.7 call-outs (band 522.0 to 574.4)

### heating_engineers_2027.xlsx

The recommendation and the engineers by area on the first sheet, then a sheet of working for each kind of job and a sheet of what the quicker readings give.

## Step-by-Step

### Independent step 1: the returning heat lease boilers each area should expect to replace in 2027

1. From `boiler_register_2016_2026.csv` built the boiler-years at risk: each boiler from the year after its fitting (no boiler on the register was removed in its fitting year), or from 2016 when the register went live if that is later, to its removal or the end of 2026 (282,236 boiler-years, 7,555 removals). Leaving in the years before 2016, when the register could record no removal, gives Glan-y-Don 81.8 on the same fit (41.0 on the age table alone).
2. Joined each home's annual gas use from `home_gas_use_2026.csv`, every read as supplied (estimated and part-year reads included), to the register's boilers and to the 7,800 returning boilers in `heat_lease_handback_schedule.xlsx`. The returning homes burn 1.28 times the gas of the homes on the Council's own boilers.
3. Fitted the chance of failing in a year as a level for each year of age (one level for 38 and over) times the home's gas use over 11,500 kWh to a power, by Poisson likelihood on the boiler-years: the power is 1.887. Checked it against the register: its boilers in fifths by their home's gas use, and in each fifth the removals of 2016 to 2026 against the sum of the fit's chances over that fifth's boiler-years, give a chi-square of 1.9 on the five fifths. The age table alone gives 1,742.8 (the removals run at 0.54 of its expected in the lowest fifth and 2.15 in the highest), failures in proportion to use 340.4 and an exponential in gas use 65.7. A level for each calendar year beside age and gas use is not supported by the record (likelihood ratio 12.8 on 10 degrees of freedom, p 0.24).
4. Read each returning boiler at its 2027 age and its own home's gas use and summed by area. The age table read on the returning boilers as average homes gives Glan-y-Don 60.1 (73.3 with a level for each area by indirect standardisation, each area's removals over the age table's expected), and failures in proportion to use 80.6: the returning homes sit at the top of the gas-use range, where the register's removals run far above both.
5. Result: expected replacements in 2027, Bryn Heulog 25.6 (band 22.8 to 27.2); Cwm Tawel 21.6 (band 19.3 to 22.9); Glan-y-Don 103.8 (band 92.4 to 119.8); Maes Derw 41.6 (band 36.9 to 44.6); Pen-y-Bryn 18.8 (band 16.7 to 19.9); Tan-y-Coed 22.8 (band 20.2 to 24.6).

### Independent step 2: the repairs each area's 2027 safety checks will raise

1. From `gas_safety_checks_2022_2026.csv` kept each visit id once and the completed checks, and rebuilt each day's list as the completed checks one engineer did on one date (17,409 engineer-days, 177,242 checks, 17,961 defects recorded).
2. The contractor works the long lists and four areas alone, so the defects a check records were fitted jointly on the area, who did the check and the day's list length as a count of checks (Poisson, the checks as exposure): a contractor's check records 0.782 of an in-house one, and each further check on the day's list moves the log of the rate by -0.0713. Checked the fit against the days: by employer and list length the defects over the fit's expected give a chi-square of 16.4 over the 16 cells (p 0.29 on 14 degrees of freedom), and the in-house checks on lists of five or fewer and of eight or more come to 1.019 and 1.002 of expected. With the list length in logs the same check gives 26.9 (p 0.02, past the 5 per cent point of 23.7) and 0.951 and 1.078, so the log form is rejected; it would give Pen-y-Bryn 887.6.
3. Read each area's rate in-house on a list of nine, the 2027 standard, times one check in every home with a gas boiler. The recorded rate times the homes gives Pen-y-Bryn 640.7, and fitting who checked without the day's list gives 1,163.2, the in-house rate at the in-house team's own short lists.
4. Checked the adjustment on the record: in Glan-y-Don and Maes Derw, where both kinds of check are done, the defects recorded over the fit's own expected on lists of twelve or more, divided by the same on lists of nine or fewer, come to 1.028 (flat), against 0.612 for the recorded rate and 0.883 for who checked alone.
5. Result: repairs raised by the 2027 checks, Bryn Heulog 974.9 (band 901.9 to 1,026.4); Cwm Tawel 777.6 (band 705.8 to 843.5); Glan-y-Don 665.5 (band 630.7 to 699.7); Maes Derw 452.3 (band 431.4 to 474.7); Pen-y-Bryn 959.6 (band 910.6 to 1,033.3); Tan-y-Coed 1,247.1 (band 1,154.0 to 1,316.3).

### Independent step 3: the call-outs each area's heat pumps already fitted will bring in 2027

1. Joined each ticket in `heat_pump_callouts_2019_2026.csv` to its unit in `heat_pump_register_2019_2026.csv` (21,063 units, 16,636 call-outs, a re-opened ticket once) and laid the call-outs out by commissioning quarter and quarters since commissioning.
2. A unit's call-outs come in its first three years, and the call-outs per unit rose across the programme: call-outs in the commissioning quarter and the three after it, per unit, were 0.371 to 0.405 for the units commissioned from 2019 to 2021 and 0.723 to 0.741 for those commissioned from 2024 to 2026 (the units with four quarters on file). The grant round's last units were commissioned in December 2026, so no units join in 2027.
3. Took the profile over quarters since commissioning from the 2021 to 2023 cohorts, completed each younger cohort at equal age from what it has shown (the youngest, with one quarter on file, at the level of the 2024 Q1 to 2026 Q2 cohorts), and summed each cohort's units times its own level times the profile over the quarters of 2027.
4. The call-out series carried forward follows the installs that have stopped: its eight-quarter line gives Maes Derw 1,029.9 and last year's count 740; one profile pooled over every cohort gives 403.2, because it prices the young units at the old cohorts' level.
5. Result: call-outs in 2027, Bryn Heulog 170.2 (band 157.2 to 181.3); Cwm Tawel 206.6 (band 195.7 to 212.9); Glan-y-Don 211.3 (band 177.6 to 225.2); Maes Derw 523.9 (band 508.1 to 559.1); Pen-y-Bryn 430.9 (band 388.5 to 445.6); Tan-y-Coed 538.7 (band 522.0 to 574.4).

### Combine

Each area's engineer-hours are 14 for each replacement, 2 for each repair and 2.5 for each call-out (the standard times), and its engineers the hours over 1,480, rounded up: Bryn Heulog two, Cwm Tawel two, Glan-y-Don three, Maes Derw two, Pen-y-Bryn three, Tan-y-Coed three, fifteen in all (hours Bryn Heulog 2,734, Cwm Tawel 2,374, Glan-y-Don 3,312, Maes Derw 2,797, Pen-y-Bryn 3,260, Tan-y-Coed 4,160; 18,637 in all).
The three results are independent: each comes from its own records and none uses another. With the replacements left on the age table alone the split is Bryn Heulog two, Cwm Tawel two, Glan-y-Don two, Maes Derw two, Pen-y-Bryn three, Tan-y-Coed three (fourteen); with the repairs at the recorded rate alone, Bryn Heulog two, Cwm Tawel two, Glan-y-Don three, Maes Derw two, Pen-y-Bryn two, Tan-y-Coed three (fourteen); with the call-outs on the series' line alone, Bryn Heulog three, Cwm Tawel two, Glan-y-Don three, Maes Derw three, Pen-y-Bryn three, Tan-y-Coed four (eighteen). Any two lost give thirteen (replacements and repairs), sixteen (replacements and call-outs) or sixteen engineers (repairs and call-outs), never the split above.
Why this answer and no other: the standard fixes the work (breakdown replacement of the returning boilers only, a condemned boiler included; one repair a defect; every 2027 check in-house on a list of nine), the times and the rounding, and the 24 variants of the three fits and every valid route below give the same engineers. The nearest line is Maes Derw's, 163 hours below a third engineer at 2,960 hours; the valid routes move its hours toward that line by 47 at most one step at a time (step 3 area by area) and by 87 with each step's furthest route together, so the room is under twice that movement and Maes Derw is the call's thinnest point.

## Alternative Answers / Paths

Valid routes:
1. Step 1 on two- or three-year age bands counted from age 1 (38 and over as one band), from 2018, with gas use as a quadratic in its log or in twentieths of the homes, or in continuous time (a piecewise-exponential fit with its own hazard for each year since a fitting dated 1 July, one for 46 years and over, each boiler at risk from that date or 1 January 2016 if later to its removal date or the end of 2026, gas use to a power fitted with it, power 2.017, read as each returning boiler's chance of a removal over calendar 2027): Glan-y-Don 100.8 to 106.9, Maes Derw 40.2 to 42.9; the same engineers.
2. Step 1 with a level for each area fitted jointly beside age and gas use (Glan-y-Don 116.3, Cwm Tawel 19.9), or fitted only on the register's VL and WB boilers, the returning boilers' makes (Glan-y-Don 95.3, Tan-y-Coed 20.9); the same engineers.
3. Step 2's joint fit with a logit link, the list length in bands or as a quadratic, or each employer with its own slope: Pen-y-Bryn 940.9 to 983.5, Tan-y-Coed 1,218.3 to 1,278.2; on the 2026 checks only or the 2024 to 2026 checks, Cwm Tawel 818.9 and 749.3; on the 2025 and 2026 checks, Bryn Heulog 929.9; the same engineers.
4. Step 3's profile from the 2020 to 2023 or 2022 to 2023 cohorts, young cohorts completed from one or three quarters on file, the recent level from 2024 to 2025, a blend of own and recent level, or each area's own cohort levels on the pooled profile: Maes Derw 520.0 to 534.2, Pen-y-Bryn 409.0 to 434.3; the same engineers.
5. Step 3 area by area: each area's profile from its own 2021 to 2023 cohorts, its own cohorts completed at equal age and its youngest at its own 2024 Q1 to 2026 Q2 level: Bryn Heulog 176.0, Maes Derw 542.7, Pen-y-Bryn 405.8; the same engineers.
6. Step 3 by commissioning month: Glan-y-Don 206.4 with each cohort's own level from six months on file, 194.1 from three; the same engineers.

Tempting wrong approaches:
1. The register's failure rate by age read on the returning boilers, the recorded defects per check times the homes, and the call-out series' eight-quarter line: Bryn Heulog two, Cwm Tawel two, Glan-y-Don two, Maes Derw three, Pen-y-Bryn three, Tan-y-Coed three, Glan-y-Don at 60.1 replacements and Maes Derw at 1,029.9 call-outs. Ruled out by the gas-use file (the returning homes at 1.28 times the owned homes' use, where the register's removals by fifth of gas use reject the age table at a chi-square of 1,742.8), by the checks' own record (the recorded rate's long lists at 0.612 of its short lists, against its own expected) and by the grant round's closure letter (no units after December 2026).
2. A level for each area on the age table by indirect standardisation, one fit of area and who checked, and the series' twelve-quarter line: Bryn Heulog three, Cwm Tawel two, Glan-y-Don two, Maes Derw three, Pen-y-Bryn three, Tan-y-Coed four, seventeen in all. It reads the in-house rate at the in-house team's own short lists (Pen-y-Bryn 1,163.2 repairs); ruled out by the flatness check (0.883) and the standard's list of nine.
