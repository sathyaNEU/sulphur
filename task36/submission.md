# task36: which estates go into the 2025 to 2029 energy retrofit programme

## Tags

**Domain:** Property & Real Estate Management (social housing asset management).
**Task type:** which estates enter a retrofit programme under a filed rule. **Analysis type:** Descriptive Distribution.

## Final Recommendation

Put Tanyard, Ferrier Fields and Mossgate into the 2025 to 2029 retrofit programme, and leave Linnet Rise, Calder Mount, Hobart Green and Ravel Court to the void standard. Counting each home below band C on its latest certificate and carrying the homes forward on tenancy length alone would also bring in Linnet Rise, Calder Mount and Ravel Court, but certificates scatter around a home's own rating, the homes still to be re-let hold older tenants who leave far sooner than their tenancy length suggests, and the works done since each home's last assessment have already lifted part of Ravel Court to band C.

## Supplementary Questions

### estate_retrofit_need_2030.csv
One row per estate: homes, homes not fallen empty since 1 April 2021, their share below band C at the last assessment, their share that will fall empty before 1 January 2030, the average SAP points works since the last assessment have added, the share of all homes still below band C on 1 January 2030, and the programme flag.

1. Share of the homes not fallen empty since 1 April 2021 that were below band C at their last assessment, as the programme's full assessment would rate them, per cent:
   a. Linnet Rise 28.39 per cent (band 27.54 to 29.97).
   b. Ferrier Fields 39.57 per cent (band 32.76 to 41.32).
2. Share of those homes that will fall empty before 1 January 2030, per cent:
   a. Calder Mount 38.41 per cent (band 37.26 to 39.56).
   b. Hobart Green 18.57 per cent (band 18.02 to 19.13).
3. SAP points the works completed since each such home's last assessment have added, on average:
   a. Ravel Court 4.29 points (band 4.17 to 4.42).
   b. Mossgate 1.97 points (band 1.91 to 2.03).

### retrofit_programme_2025_2029.xlsx
Opens on the programme list (the call, the estates in and out with the share of their homes still below band C on 1 January 2030), then the estate table, the certificates' own reading error, the re-let projection, the works since, the readings set aside, and notes.

## Step-by-Step

**Independent step 1: each estate's homes not fallen empty since 1 April 2021 that were below band C at their last assessment, as a full assessment would rate them**
1. From `tenancy_register.csv` (21,160 rows) and `voids_2019_2024.csv`, the homes with no tenancy ending in a void since 1 April 2021 and a tenancy running at the end of 2024 (a succession or a mutual exchange passes the home on, per `asset_strategy_2025.pdf` 4.2): 3,775 of 4,720 homes. From `epc_certificates.csv`, 133 superseded lodgements out leaves 9,597 readings; each such home's last one.
2. The quick read counts each home whose latest certificate is below 69 (the programme's band C starts at SAP 69), over the homes with a certificate: Linnet Rise 35.23 and Ferrier Fields 43.05 per cent. The certificates refute it: in 2,088 pairs of consecutive readings of one home with no completed job in `works_log.csv` and no void since 1 April 2021 between, the two readings differ by 5.04 points on average and 47.3 per cent of pairs by five or more; of the 679 such pairs at these homes whose first reading is below C (638 homes), 25.5 per cent read at C or above the second time with nothing done.
3. Half the mean squared difference of those pairs is the variance of one reading about the home's own rating, 20.02 SAP points squared. Within each estate and dwelling form, the variance of the homes' own ratings is the variance of their last readings less that (Linnet Rise 14.03 of 34.05, Ferrier Fields 12.07 of 32.10). Each home's rating is its last reading pulled toward its group's mean by the share that is the homes' own (Linnet Rise 0.412, Ferrier Fields 0.376), with that share of the reading variance left. The band is the one the full assessment gives the home, so it is set by the home's own rating, the level its certificates scatter around, with no further reading error on top. Ratings and the band edges are whole numbers (every one of the readings; `improvement_table.xlsx` Band scale, C 69 to 80), so 68 and 69 part at 68.5: a home's chance of being below band C is the normal chance of a rating under 68.5. A home with no certificate takes its group's mean and spread.
4. Check: on those 679 pairs, this model, run from each pair's first reading, expects 26.8 per cent of second readings at C or above against 25.5 observed; readings taken as exact expect 0.0, and the second reading spread around the first by twice the reading variance, with no pull toward the group, expects 20.8.
5. Result: share of those homes below band C at their last assessment, Linnet Rise 28.39 per cent (band 27.54 to 29.97) and Ferrier Fields 39.57 per cent (band 32.76 to 41.32); at the other estates Tanyard 90.82, Calder Mount 44.25, Hobart Green 0.26, Mossgate 59.91, Ravel Court 49.81 per cent.

**Independent step 2: each estate's homes not fallen empty since 1 April 2021 that will fall empty before 1 January 2030**
1. The same 3,775 homes, each with its running tenancy's start date and the lead tenant's birth year from `tenancy_register.csv`. From the register's tenancies running between January 2010 and December 2024, counted by calendar month (a tenancy at risk from the month after the one it began in to the month it ended), 70,028 person-years at risk and 4,985 tenancy ends that left the home empty (every end in those months but a succession or a mutual exchange, per `asset_strategy_2025.pdf` 4.2), by whole years since the tenancy began and the lead tenant's age reached (from the birth year at mid-year), flats and maisonettes apart; a tenancy the old system holds with no start date began before 1950.
2. The quick read runs the homes forward on a curve by tenancy length alone: Calder Mount 21.42 and Hobart Green 22.41 per cent fall empty. The register refutes it: at any tenancy length the ending rate rises with the age the tenant has reached, from about a third of the youngest band's rate at 50 to 64 to two and a half times from 85 and nearly four times from 90, and the homes still to be re-let are not the register's mix (Calder Mount's median lead tenant is 77.5, 61.5 per cent of them 75 or over; Hobart Green's is 54.5).
3. Fitted a Poisson model of those ends on their person-years: tenancy-length bands from 0, 1, 2, 3, 10 and 20 years, times age-reached bands from 0, 25, 35, 50, 65, 75, 80, 85 and 90, times a flat term. Ran each home forward month by month from January 2025 to December 2029, its tenancy length and its tenant's age rising each month; the chance it falls empty is one less the survival. No step draws at random.
4. Result: share of those homes that will fall empty before 1 January 2030, Calder Mount 38.41 per cent (band 37.26 to 39.56) and Hobart Green 18.57 per cent (band 18.02 to 19.13); at the other estates Tanyard 19.44, Linnet Rise 18.31, Ferrier Fields 14.47, Mossgate 30.32, Ravel Court 19.09 per cent.

**Independent step 3: the SAP points the works completed since each such home's last assessment have added**
1. `works_log.csv` holds 6,550 completed jobs since 2008, dated in two formats across contractors; `improvement_table.xlsx` gives each measure's typical SAP improvement for a house or bungalow and for a flat or maisonette, a boiler counted by the boiler it replaced.
2. The quick read takes each home's last certificate as its rating today, so the works since add nothing (0 points); at Ravel Court the cavity fills of 2022 to 2024 came after most homes' 2019 survey reading.
3. For each home not fallen empty since 1 April 2021, summed the table's points (the typical improvement each measure gives, which the asset team keeps for planning works, `asset_strategy_2025.pdf` 3.2) for the jobs completed after its last certificate's inspection date, and averaged over the estate's such homes; a home with no certificate (23 of them) has no assessment to count from and adds 0 points.
4. Result: SAP points added by works since the last assessment, Ravel Court 4.29 points on average (band 4.17 to 4.42) and Mossgate 1.97 (band 1.91 to 2.03); at the other estates Tanyard 1.70, Linnet Rise 0.51, Ferrier Fields 1.02, Calder Mount 0.57, Hobart Green 0.67.

**Combine**
1. An estate's share still below band C on 1 January 2030 is the sum, over its homes not fallen empty since 1 April 2021, of each home's chance of being below C today (its rating from the first result moved up by its works points from the third) times its chance of not falling empty first (the second), over all the estate's homes: Tanyard 55.0, Linnet Rise 17.3, Ferrier Fields 23.6, Calder Mount 17.1, Hobart Green 0.1, Mossgate 23.4, Ravel Court 17.4; the programme takes one home in five or more, per the asset strategy's programme rule. A home fallen empty since 1 April 2021 was brought to at least band C before it was let again (`asset_strategy_2025.pdf` 4.1) and adds nothing; the 127 of them whose latest certificate, taken after the void, reads below 69 show one reading's scatter, not a home below C.
2. Each step left out: certificates read as exact (a home with no certificate counted as not below C) put Linnet Rise at 22.5 (in); a tenancy-length curve puts Calder Mount at 22.4 (in); the works since left out put Ravel Court at 33.8 (in). Both hard steps left out bring in Tanyard, Linnet Rise, Ferrier Fields, Calder Mount, Mossgate and Ravel Court.
3. Every one of the 40 variants run, the valid routes in the Alternative Answers, files the same programme. The thinnest margin is Ravel Court, 2.59 points short of the line; the nearest any variant comes to it is Ferrier Fields at 21.27, 1.27 points above it, with the group's own ratings on a grid prior.

## Alternative Answers / Paths

Valid routes:
1. Every reading of a home pooled with its group, each carried by the table's points for the works since it: to the last assessment with the group's mean and spread from the last readings, or to today with them from the homes' averaged readings: Linnet Rise 28.18 to 28.89, Ferrier Fields 39.17 to 39.89 per cent below C; same programme.
2. The reading variance from clean pairs no more than 8 or 5 years apart by inspection month, or with pairs beyond four standard deviations left out (19.13 to 20.08), or groups by estate alone instead of estate and dwelling form: every step 1 share inside its band; same programme.
3. The group's spread of own ratings estimated on a grid (a nonparametric prior) instead of taken as normal: Linnet Rise 29.30 to 29.61, Ferrier Fields 34.19 to 35.31 per cent below C; Ferrier Fields 21.27 to 22.04 per cent below C in 2030; same programme.
4. Tenancy-length bands from 0, 1, 2, 5, 10, 20 and 30 years or from 0, 1, 2, 3, 5, 10, 15, 20 and 30, age bands in fives from 60 and the fit on 2015 to 2024 only, alone or together, or an estate term added: Calder Mount 37.61 to 38.62, Hobart Green 18.26 to 18.88 per cent falling empty; same programme.
5. The works since are forced: the log, the inspection dates and the table give one answer. A home with no certificate counted with every job the log holds for it gives Ravel Court 4.38 points on average; same programme.

Tempting wrong approaches:
1. The band read with part of the certificates' own error left in: the latest certificate at face value (a home with no certificate counted as not below C), the chance of a rating under 69 instead of under 68.5, or the full assessment taken as one more reading with the certificates' scatter. Linnet Rise is then 35.23, 33.07 or 35.68 per cent below C and 22.5, 20.4 or 22.9 per cent below C in 2030, and the programme becomes Tanyard, Linnet Rise, Ferrier Fields and Mossgate. Ruled out by the clean repeat readings (25.5 per cent of first readings below C read at C or above the second time with nothing done), by the whole-number scale (Band scale: D 55 to 68, C 69 to 80, so a cut at 69 calls a home rated 69 below C half the time), and by the prompt's definition: the band is the one the full assessment gives the home, and no file gives that assessment a scatter of its own (the call moves only once it scatters by 2.6 SAP points or more).
2. The re-let share read off the register's history without the tenant's age: a curve by tenancy length alone (Calder Mount 21.42 per cent falling empty, 22.4 per cent below C in 2030, the programme Tanyard, Ferrier Fields, Calder Mount and Mossgate) or each estate's own 2022 to 2024 turnover carried to 2030 (Mossgate 19.0 per cent, out, the programme Tanyard and Ferrier Fields). Ruled out by the register's person-years: at any tenancy length the ending rate rises with the age the tenant has reached, and the homes re-let since 2021 are mostly short tenancies, which end at more than four times the rate of tenancies of 10 to 19 years at the same age.
