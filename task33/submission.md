# task33: the 2027 frequent-alert list

## Tags

**Domain:** Physical & Environmental Sciences, Extreme-value & environmental-hazard (return-period) analysis (flood warning alerts from tide, river and rain gauges).
**Analytical objective:** Data Quality, Monitoring & Alerting.

## Final Recommendation

Put Arnmouth, Brackley Quay, Carran, Elmsford and Hallowmoss on the 2027 frequent-alert list and leave Dunlin Bay, Fennick and Glenarrow off; the shorter reading of the record, which takes the hydrographic office's 2027 tide tables, the young town river gauges' own years and the rain gauges' tips as logged, would list Arnmouth and Hallowmoss alone and is rejected.
On the channel the port redredges to 11.5 m in April 2027, Brackley Quay can expect 5.21 coastal alert tides and Carran 5.51. Carried back on the upstream gauges' record with their own tributary floods kept, Brackley Quay can expect 4.50 river alert floods and Elmsford 6.27. From the rain that fell rather than the tips logged, Carran can expect 5.73 surface-water alert storms and Elmsford 4.80.

## Supplementary Questions

### flood_alerts_2027_by_town.csv
One row per town with its expected coastal alert tides, river alert floods and surface-water alert storms in 2027 and their total.

1. Expected coastal alert tides in 2027 at the towns up the firth:
   a. Brackley Quay 5.21 (band 5.00 to 5.57).
   b. Carran 5.51 (band 5.08 to 5.69).
2. Expected river alert floods in 2027 at the towns whose river gauges started in 2019:
   a. Brackley Quay 4.50 (band 3.90 to 4.77).
   b. Elmsford 6.27 (band 6.08 to 6.46).
3. Expected surface-water alert storms in 2027 at the towns with the oldest rain gauge pivots:
   a. Carran 5.73 (band 5.55 to 5.90).
   b. Elmsford 4.80 (band 4.62 to 4.95).

### frequent_alert_list_2027.xlsx
The list and the call on the first sheet with every town's three counts and total, then the coastal, river and surface-water working, the shorter methods' lists, and the definitions used.

## Step-by-Step

**Independent step 1: Expected coastal alert tides in 2027 on the redredged channel**
1. Read the high waters in `tide_gauge_high_waters.csv` against the coastal alert levels of `flood_warning_policy_2027.pdf` Table 1 (Brackley Quay 5.87 m, Carran 6.35 m above chart datum): 221 repeated rows from modem retries dropped, Dunlin Bay before its May 2018 move put on chart datum from `tide_gauge_register.csv`, 10,411 high-water cycles kept.
2. The hurried read takes `tide_tables_2027.csv`, the hydrographic office's predictions from its 2022 analysis, as 2027's tide: Brackley Quay 3.26 and Carran 3.16 alert tides (the latest year's analysis carried flat gives 3.62 and 3.93). `hydrographic_surveys.csv` and `dredging_log.xlsx` show 3 capital campaigns from 2021 deepening the reach, and each quarter's tidal amplitude moving with the surveyed depth (r 0.88 at Brackley Quay, 0.91 at Carran); one amplitude for the record is refused, the quarters after 2022 sit 2.5 and 3.3 standard deviations above it.
3. Fitted each quarter's amplitude on the surveyed mean depth of its reach (0.02105 m of amplitude per m of depth at Brackley Quay, 0.02411 at Carran, 0.01579 at Dunlin Bay) and read it at the 2027 channel: the maintenance dredge to 11.5 m from 20 April 2027 in `port_dredging_plan_2027.pdf`, silting at 0.69 m a year, a mean of 10.63 m in 2027 against 9.60 m in 2026. The 13.5 m design depth is the 2029 phase (at it Brackley Quay would read 12.08 and Carran 13.67). Arnmouth, outside the dredged reach, takes one analysis of its whole record.
4. Built 2027's high waters from that amplitude and the mean sea level in `monthly_mean_sea_level.csv`, added the skew surges of 2012 to 2026 by season (October to March against April to September, with an exponential tail past the 97th percentile) and counted the expected high waters at or above each alert level.
5. Result: expected coastal alert tides in 2027, Brackley Quay 5.21 (band 5.00 to 5.57), Carran 5.51 (band 5.08 to 5.69).

**Independent step 2: Expected river alert floods in 2027 at the young town gauges**
1. Read the peaks in `river_peaks.csv`, the former station codes joined through `river_gauge_register.xlsx`, peaks under 72 hours apart taken as one flood and counted against the warning flows of the policy's Table 2 (Brackley Quay 61.0, Elmsford 70.0 m3/s). Both town gauges start in 2019; the upstream gauges on their rivers run from 1987.
2. The hurried read counts the town gauges' own years: Brackley Quay 2.12 and Elmsford 4.38, a dry run of years read as the climate. Regressing the town peaks on the upstream peaks gives 2.74 and 4.24, but the regression shrinks the spread (extended floods' sd 0.434 against the paired floods' 0.486 at Brackley Quay, F 1.26; 0.539 against 0.611 at Elmsford, F 1.28), and joining only on upstream peaks drops the 31 and 22 floods the town gauges caught with no upstream peak.
3. Paired each town peak with an upstream peak 0 to 48 hours before it (correlation 0.856 and 0.869 in log flow) and carried the town record back over the upstream record by the line of organic correlation (MOVE.1), which keeps the town's own spread: 222 and 224 extended floods.
4. Added the tributary floods the upstream gauge never sees, 3.875 a year at Brackley Quay and 2.75 at Elmsford, their sizes from a normal fit over the town's own years, and counted the expected peaks at or above the warning flow. Fennick and Hallowmoss count on their own long records.
5. Result: expected river alert floods in 2027, Brackley Quay 4.50 (band 3.90 to 4.77), Elmsford 6.27 (band 6.08 to 6.46).

**Independent step 3: Expected surface-water alert storms in 2027 from the rain that fell**
1. Read `rain_gauge_tips.csv`: 5,565 repeated tip rows from re-sent uploads dropped, 3,912 tips logged on UTC+1 after battery swaps put back on UTC, storms split at 6 hours without a tip as the policy defines them, and each tip's 0.2 mm spread over the time since the previous tip to rebuild the minutes.
2. The hurried read counts the tips as logged (Carran 3.50, Elmsford 2.74) or applies the manual's new-bucket loss of 0.0010 per mm/h from `tipping_bucket_manual.pdf` (3.92 and 3.14). `rain_gauge_field_checks.csv`, with the second contractor's mm/min rates put in mm/h, shows each gauge losing more the longer since its pivot renewal: one loss for the gauge's life is refused (slope t 11.7 at Carran, 12.3 at Elmsford). Holding the checks' average loss over 2012 to 2026 over-reads (6.78 and 6.00), and applying it to hourly totals checks the tips against themselves (6.08 and 5.23).
3. Fitted each gauge's loss as a straight path from the manual's new-bucket loss at its pivot renewal in `rain_gauge_asset_register.xlsx` (Carran April 2008, Elmsford September 2009) to the field checks: 0.00034 per mm/h a year at Carran and 0.000365 at Elmsford. A compounding path is refused: fitted free it puts a new bucket's loss 13.3 and 13.1 standard errors above the manual's.
4. Corrected every minute of 2012 to 2026 by its gauge's loss on that date, took each storm's largest 60-minute rain against the Table 3 threshold (Carran 27.6 mm, Elmsford 28.8 mm) and counted the expected storms a year with an exponential tail above 0.55 of the threshold. `glenarrow_weighing_gauge.csv` checks the correction: over 104 storms the corrected peaks sum to 2045.5 mm against 2046.0 mm fallen, while the checks' average held misses by 9.7 and the maker's loss by 54.3.
5. Result: expected surface-water alert storms in 2027, Carran 5.73 (band 5.55 to 5.90), Elmsford 4.80 (band 4.62 to 4.95).

**Combine**
1. Each town's three expected counts add to its 2027 total; a town at 8.0 or more goes on the list (Flood Warning Policy 2027, 3.1): Arnmouth 12.18, Carran 11.24, Brackley Quay 11.19, Elmsford 11.07, Hallowmoss 9.03, Dunlin Bay 6.64, Fennick 6.49, Glenarrow 2.38.
2. Any one step taken the short way keeps the call: the office's tables leave Brackley Quay 9.24 and Carran 8.89; the regression leaves Brackley Quay 9.43 and Elmsford 9.04; the tips as logged leave Carran 9.01 and Elmsford 9.01. Any two flip it: tables and regression leave Brackley Quay 7.48, tables and tips Carran 6.66, regression and tips Elmsford 6.98, and all three list Arnmouth and Hallowmoss alone.
3. The thinnest margin is Hallowmoss, 1.03 over the line against a spread of 0.22 across the 45 alternative forms of the three estimates, all of which file this list; Dunlin Bay's margin is -1.36. The siltation rate and the manual's new-bucket loss moved 20 per cent each way keep the list.

## Alternative Answers / Paths

Valid routes:
1. The amplitude's depth relation in log form (Brackley Quay 5.10, Carran 5.40), quadratic (5.47, 5.19) or fitted on monthly analyses (5.21, 5.50): each inside the coastal bands, same list.
2. MOVE.2 in place of the line of organic correlation (Brackley Quay 4.37, Elmsford 6.23), or counting exceedances on the extended record empirically (4.30, 6.25): same list.
3. The straight loss path fitted with a free starting loss instead of the manual's (Carran 5.66, Elmsford 4.77): same list.
4. The 60-minute tail counted empirically (Carran 5.73, Elmsford 4.73) or the loss corrected on 5-minute totals (5.70, 4.78): same list.
5. The tips binned by the minute they fall in rather than spread over their interval (Carran 5.85, Elmsford 4.91): inside the bands and the same list, though Glenarrow's weighing gauge prefers the spread (off 12.2 mm against 0.5).

Tempting wrong approaches:
1. The office's 2027 tables, a regression on the upstream peaks and the tips as logged: Brackley Quay 7.09, Carran 6.66 and Elmsford 6.98, so Arnmouth and Hallowmoss alone. What rules it out: the surveys and the 2027 dredging plan for the tide (the amplitude follows the channel the port has deepened since 2021), the paired floods' spread for the river (F 1.26 and 1.28 against the regression), and the field checks for the rain (losses growing with time since renewal, slope t 11.7 and 12.3).
2. The 13.5 m design depth, the town's whole spread on the paired line and the checks' average loss held for the whole record: Dunlin Bay rises to 11.77 and joins the list (Arnmouth, Brackley Quay, Carran, Dunlin Bay, Elmsford and Hallowmoss). The pin rules it out: the port's plan declares 11.5 m from 20 April 2027 and puts the design depth in the 2029 phase, and Glenarrow's weighing gauge shows the held loss over-reading by 9.7 mm against 0.5.
