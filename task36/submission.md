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
   a. Linnet Rise 28.39 per cent (band 27.54 to 29.24).
   b. Ferrier Fields 39.57 per cent (band 38.38 to 40.75).
2. Share of those homes that will fall empty before 1 January 2030, per cent:
   a. Calder Mount 38.17 per cent (band 37.02 to 39.31).
   b. Hobart Green 18.44 per cent (band 17.89 to 19.06).
3. SAP points the works completed since each such home's last assessment have added, on average:
   a. Ravel Court 4.29 points (band 4.17 to 4.42).
   b. Mossgate 1.97 points (band 1.91 to 2.03).

### retrofit_programme_2025_2029.xlsx
Opens on the programme list (the call, the estates in and out with the share of their homes still below band C on 1 January 2030), then the estate table, the certificates' own reading error, the re-let projection, the works since, the readings set aside, and notes.

## Step-by-Step

**Independent step 1: each estate's homes not fallen empty since 1 April 2021 that were below band C at their last assessment, as a full assessment would rate them**
1. From `tenancy_register.csv` (21,160 rows) and `voids_2019_2024.csv`, the homes with no tenancy ending in a void since 1 April 2021 and a tenancy running at the end of 2024 (a succession or a mutual exchange passes the home on, per `asset_strategy_2025.pdf` 4.2): 3,775 of 4,720 homes. From `epc_certificates.csv`, 133 superseded lodgements out leaves 9,597 readings; each such home's last one.
2. The quick read counts each home whose latest certificate is below 69 (the programme's band C starts at SAP 69): Linnet Rise 35.23 and Ferrier Fields 43.05 per cent. The certificates refute it: in 2,088 pairs of consecutive readings of one home with no completed job in `works_log.csv` and no void between, the two readings differ by 5.04 points on average and 47.3 per cent of pairs by five or more; of the 679 such homes read below C, 25.5 per cent are read at C or above the next time with nothing done.
3. Half the mean squared difference of those pairs is the variance of one reading about the home's own rating, 20.02 SAP points squared. Within each estate and dwelling form, the variance of the homes' own ratings is the variance of their last readings less that (Linnet Rise 14.03 of 34.05, Ferrier Fields 12.07 of 32.10). Each home's rating is its last reading pulled toward its group's mean by the share that is the homes' own (Linnet Rise 0.412, Ferrier Fields 0.376), with that share of the reading variance left; its chance of being below band C is the normal chance of a rating under 68.5. A home with no certificate takes its group's mean and spread.
4. Check: on the homes read below C and read again with nothing done between, this model expects 26.8 per cent of second readings at C or above against 25.5 observed; readings taken as exact expect 0.0, and the reading variance with no pull toward the group expects 20.8.
5. Result: share of those homes below band C at their last assessment, Linnet Rise 28.39 per cent (band 27.54 to 29.24) and Ferrier Fields 39.57 per cent (band 38.38 to 40.75); at the other estates Tanyard 90.82, Calder Mount 44.25, Hobart Green 0.26, Mossgate 59.91, Ravel Court 49.81 per cent.

**Independent step 2: each estate's homes not fallen empty since 1 April 2021 that will fall empty before 1 January 2030**
1. The same 3,775 homes, each with its running tenancy's start date and the lead tenant's birth year from `tenancy_register.csv`. From the register's tenancies running between January 2010 and December 2024, 70,025 person-years at risk and 4,952 tenancy ends that left the home empty, by whole years since the tenancy began and the lead tenant's age reached (from the birth year at mid-year), flats and maisonettes apart; a tenancy the old system holds with no start date began before 1950.
2. The quick read runs the homes forward on a curve by tenancy length alone: Calder Mount 21.30 and Hobart Green 22.24 per cent fall empty. The register refutes it: at any tenancy length the ending rate rises with the age the tenant has reached, from 0.352 times the youngest band's rate at 50 to 64 to 2.569 from 85 and 3.824 from 90, and the homes still to be re-let are not the register's mix (Calder Mount's median lead tenant is 77.5, 61.5 per cent of them 75 or over; Hobart Green's is 54.5).
3. Fitted a Poisson model of those ends on their person-years: tenancy-length bands from 0, 1, 2, 3, 10 and 20 years, times age-reached bands from 0, 25, 35, 50, 65, 75, 80, 85 and 90, times a flat term (base 0.2664 a year, flats x 1.662). Ran each home forward month by month from January 2025 to December 2029, its tenancy length and its tenant's age rising each month; the chance it falls empty is one less the survival. No step draws at random.
4. Result: share of those homes that will fall empty before 1 January 2030, Calder Mount 38.17 per cent (band 37.02 to 39.31) and Hobart Green 18.44 per cent (band 17.89 to 19.06); at the other estates Tanyard 19.34, Linnet Rise 18.24, Ferrier Fields 14.41, Mossgate 30.11, Ravel Court 19.00 per cent.

**Independent step 3: the SAP points the works completed since each such home's last assessment have added**
1. `works_log.csv` holds 6,550 completed jobs since 2008, dated in two formats across contractors; `improvement_table.xlsx` gives each measure's typical SAP improvement for a house or bungalow and for a flat or maisonette, a boiler counted by the boiler it replaced.
2. The quick read takes each home's last certificate as its rating today, so the works since add nothing (0 points); at Ravel Court the cavity fills of 2022 to 2024 came after most homes' 2019 survey reading.
3. For each home not fallen empty since 1 April 2021, summed the table's points for the jobs completed after its last certificate's inspection date, and averaged over the estate's such homes.
4. Result: SAP points added by works since the last assessment, Ravel Court 4.29 points on average (band 4.17 to 4.42) and Mossgate 1.97 (band 1.91 to 2.03); at the other estates Tanyard 1.70, Linnet Rise 0.51, Ferrier Fields 1.02, Calder Mount 0.57, Hobart Green 0.67.

**Combine**
1. An estate's share still below band C on 1 January 2030 is the sum, over its homes not fallen empty since 1 April 2021, of each home's chance of being below C today (its rating from the first result moved up by its works points from the third) times its chance of not falling empty first (the second), over all the estate's homes: Tanyard 55.1, Linnet Rise 17.4, Ferrier Fields 23.6, Calder Mount 17.2, Hobart Green 0.1, Mossgate 23.5, Ravel Court 17.4; the programme takes one home in five or more, per the asset strategy's programme rule.
2. Each step left out: certificates read as exact put Linnet Rise at 22.5 (in); a tenancy-length curve puts Calder Mount at 22.4 (in); the works since left out put Ravel Court at 33.9 (in). Both hard steps left out bring in Tanyard, Linnet Rise, Ferrier Fields, Calder Mount, Mossgate and Ravel Court.
3. Every one of the 29 variants in the Alternative Answers files the same programme; the nearest any reading comes to the line is Linnet Rise at 17.79 (2.21 points short).

## Alternative Answers / Paths

Valid routes:
1. Every reading of a home, each carried to the last assessment by the table's points for the works between, pooled with the group's mean: Linnet Rise 28.18 to 28.73, Ferrier Fields 39.17 to 39.49 per cent below C; same programme.
2. The reading variance from clean pairs no more than 8 or 5 years apart, or with pairs beyond four standard deviations left out: 19.13 to 20.08; Linnet Rise 28.18 to 28.98 per cent below C over the 16 step 1 forms; same programme.
3. Groups by estate instead of estate and dwelling form: the same figures at every estate but Hobart Green, same programme.
4. Tenancy-length bands from 0, 1, 2, 5, 10, 20 and 30 years or from 0, 1, 2, 3, 5, 10, 15, 20 and 30, age bands in fives from 60, the fit on 2015 to 2024 only, or an estate term added: Calder Mount 37.61 to 38.41, Hobart Green 18.14 to 18.88 per cent falling empty; same programme.
5. The works since are forced: the log, the inspection dates and the table give one answer.

Tempting wrong approaches:
1. The latest certificate at face value with the works since, carried on a tenancy-length curve: Linnet Rise 23.0, Calder Mount 24.3 and Ravel Court 20.1 per cent, the programme Tanyard, Linnet Rise, Ferrier Fields, Calder Mount, Mossgate and Ravel Court. Ruled out by the clean repeat readings (25.5 per cent of homes read below C with nothing done are read at C or above next time) and by the register's person-years by age reached.
2. Each estate's own 2022 to 2024 turnover carried to 2030: Mossgate 19.0 per cent, out, the programme Tanyard and Ferrier Fields. Ruled out because the homes re-let since 2021 are mostly short tenancies, which the register shows end at 4.4 times the rate of tenancies of 10 to 19 years at the same age.
