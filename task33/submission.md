# task33: the lantern retrofit

## Tags

**Domain:** Physical & Environmental Sciences, Reliability & life data analysis (aids to navigation availability).
**Analytical objective:** Data Quality, Monitoring & Alerting.

## Final Recommendation

Put the 2027-28 lantern retrofit in East Passage and North Arm. Harbour Entrance and Main Channel, which lead the authority's monthly availability return, are not the two furthest short: the return counts an unmonitored light dark only from its report or round find and counts every lantern night logged LIT as available, so it misses most of the dark hours in the districts with thin traffic and battery-save lanterns.

## Supplementary Questions

### aton_availability_2027-28_by_district.xlsx
A first sheet with the call and the nine districts ranked on expected unavailability over target with each step's figures and a bar chart, then one sheet per step with its figures and bands by district, and a sheet of rebuilds and shortcuts.

1. Expected outages on unmonitored lights in 2027-28 by district (at least 7 of the 9 districts inside their bands), with the authority-wide outage rate per lit year:
   a. Harbour Entrance 11.8 outages (band 10.9 to 12.5).
   b. Main Channel 12.0 outages (band 11.1 to 12.7).
   c. Inner Basin 10.3 outages (band 9.6 to 10.9).
   d. East Passage 6.3 outages (band 5.7 to 6.7).
   e. Marina Approach 82.9 outages (band 77.6 to 86.8).
   f. North Arm 89.3 outages (band 80.0 to 93.8).
   g. Kelp Bay 66.8 outages (band 62.6 to 69.7).
   h. Outer Banks 20.2 outages (band 19.0 to 21.2).
   i. Southern Reach 33.4 outages (band 30.9 to 35.2).
   j. Fixed beacon 0.456 outages per lit year (band 0.416 to 0.497); floating buoy 0.646 (band 0.582 to 0.690).
2. Average hours of darkness an unmonitored outage beginning in 2027-28 leaves its light dark, and hours the district's unmonitored lights were dark from October 2026 to September 2027 (at least 7 of the 9 districts inside their bands, each figure):
   a. Harbour Entrance 63.3 hours an outage (band 53.2 to 74.2); 811 hours in the year just ended (band 673 to 963).
   b. Main Channel 69.2 hours an outage (band 57.3 to 82.4); 886 hours in the year just ended (band 740 to 1,047).
   c. Inner Basin 180.9 hours an outage (band 163.8 to 209.9); 1,763 hours in the year just ended (band 1,615 to 2,024).
   d. East Passage 316.6 hours an outage (band 264.9 to 353.1); 1,013 hours in the year just ended (band 836 to 1,138).
   e. Marina Approach 193.5 hours an outage (band 180.4 to 206.4); 14,477 hours in the year just ended (band 13,582 to 15,387).
   f. North Arm 586.0 hours an outage (band 541.0 to 631.2); 48,179 hours in the year just ended (band 44,508 to 51,951).
   g. Kelp Bay 188.6 hours an outage (band 130.6 to 214.6); 12,104 hours in the year just ended (band 8,496 to 13,699).
   h. Outer Banks 125.0 hours an outage (band 117.8 to 133.1); 2,251 hours in the year just ended (band 2,138 to 2,369).
   i. Southern Reach 275.8 hours an outage (band 254.8 to 295.5); 7,992 hours in the year just ended (band 7,495 to 8,399).
3. Hours the district's monitored lanterns will be unavailable in 2027-28, and were unavailable from October 2026 to September 2027 (at least 7 of the 9 districts inside their bands, each figure):
   a. Harbour Entrance 1,214 hours in 2027-28 (band 1,019 to 1,364); 1,058 hours in the year just ended (band 973 to 1,136).
   b. Main Channel 1,456 hours in 2027-28 (band 1,241 to 1,692); 1,157 hours in the year just ended (band 1,123 to 1,212).
   c. Inner Basin 3,913 hours in 2027-28 (band 3,645 to 4,322); 3,312 hours in the year just ended (band 3,191 to 3,412).
   d. East Passage 3,073 hours in 2027-28 (band 2,813 to 3,384); 2,324 hours in the year just ended (band 2,109 to 2,493).
   e. Marina Approach 4,925 hours in 2027-28 (band 4,653 to 5,292); 4,191 hours in the year just ended (band 3,966 to 4,410).
   f. North Arm 540 hours in 2027-28 (band 276 to 868); 354 hours in the year just ended (band 335 to 365).
   g. Kelp Bay 4,238 hours in 2027-28 (band 3,996 to 4,552); 4,311 hours in the year just ended (band 4,181 to 4,441).
   h. Outer Banks 5,790 hours in 2027-28 (band 5,490 to 6,236); 5,443 hours in the year just ended (band 5,280 to 5,606).
   i. Southern Reach 5,407 hours in 2027-28 (band 5,099 to 5,811); 5,091 hours in the year just ended (band 4,938 to 5,487).

### lantern_retrofit_decision.pptx
Four slides: the call and what it rejects with the nine districts' expected unavailability over target first, then one slide on each step's figures.

## Step-by-Step

**Independent step 1: hours an unmonitored outage leaves its light dark**
1. Assembled the unmonitored record: `fault_reports.csv` holds 3,342 tickets; with the district prefix stripped from the VTS desk's aid numbers and the depot's next-morning copy dropped (779), one outage per aid and repair date leaves 2,563 (2,296 reported, 267 found at a round). With the 13,092 visits in `inspection_rounds.csv` they cut each light's record into 15,896 spells between known-good points.
2. The hurried read dates each outage from its report or find, as `availability_returns_2019-2027.xlsx` does: North Arm 48.2 hours an outage and 3,628 hours dark in the year just ended. The rounds refute it: lights were found unlit on 325 visits after nights of logged passages with no report.
3. Fitted jointly on those spells, against the nightly counts in `ais_passages_nightly.csv`, the outage rate by structure with a winter term and a report chance per passage: 0.0223 per general passage and 0.2413 per pilot passage. One pooled chance is refused (likelihood ratio 59.65), no winter term too (421.04).
4. For 2027-28: each outage stays dark until a passage reports it on last season's traffic night for night (the 6, 24, 36 and 96-month windows refused by their own tests, 15.14, 3.10, 4.20 and 21.95), or a visit in `inspection_plan_2027-28.xlsx` finds it, then the district's mean repair wait (North Arm 3.11 days) or a repair on the spot (0.715 of finds), in `harbour_almanac_2019-2029.csv` hours. For the year just ended, each logged outage is spread back over the nights since its last known-good point by the same chances, and spells still open on 30 September 2027 are added.
5. Result: hours dark per outage beginning in 2027-28, Harbour Entrance 63.3 (band 53.2 to 74.2); Main Channel 69.2 (band 57.3 to 82.4); Inner Basin 180.9 (band 163.8 to 209.9); East Passage 316.6 (band 264.9 to 353.1); Marina Approach 193.5 (band 180.4 to 206.4); North Arm 586.0 (band 541.0 to 631.2); Kelp Bay 188.6 (band 130.6 to 214.6); Outer Banks 125.0 (band 117.8 to 133.1); Southern Reach 275.8 (band 254.8 to 295.5); hours dark from October 2026 to September 2027, Harbour Entrance 811 (band 673 to 963); Main Channel 886 (band 740 to 1,047); Inner Basin 1,763 (band 1,615 to 2,024); East Passage 1,013 (band 836 to 1,138); Marina Approach 14,477 (band 13,582 to 15,387); North Arm 48,179 (band 44,508 to 51,951); Kelp Bay 12,104 (band 8,496 to 13,699); Outer Banks 2,251 (band 2,138 to 2,369); Southern Reach 7,992 (band 7,495 to 8,399).

**Independent step 2: hours the monitored lanterns are unavailable**
1. Read `lantern_telemetry.sqlite` (730,500 lantern-nights): the 46 lanterns on the firmware batch of March 2023 write dusk volts in the dawn column on 6,989 nights, put back; 727,727 nights read LIT. `lantern_faults.csv` holds 1,249 lamp and controller faults and 231 low-voltage disconnects. The hurried read counts every LIT night available: East Passage 525 hours in 2027-28 and 587 in the year just ended. But the SL-40 datasheet runs the lamp at 40 per cent in battery-save, under its nominal range, and MS-04 counts any hour short of the nominal range as unavailable.
2. Capacity: fitted each lantern's capacity as an exponential fade in age, by least squares on the overnight drop of its full-intensity nights (dusk 12.70 V or over, dawn 12.32 V or over), the drop being 1.05 V times the night's full-intensity draw (the lamp plus 1.15 Ah per 12 hours for the controller and AIS) over the capacity. A straight line in age is refused (likelihood ratio 4.04), and so is a line in the log of the drop, by its own residuals (7.09 standard errors on the worst low lantern).
3. Panel yield: regressed each lantern's daily charge (the next dusk's rest volts less the dawn's, times the capacity over 1.05 V, plus the controller's daytime draw) on the day's exposure through the origin, on days over 0.3 kWh/m2 that could not have filled (judged before the day: the previous dusk less the night's battery-save draw, plus a panel at 1.6 times the lamp on the day's exposure, under 12.72 V). Fleet median 3.43 Ah per kWh/m2, 0.0501 per W of rated panel. The median ratio of charge to exposure on the same days agrees (mean ratio 0.9996 to this yield); one yield per watt for the fleet is refused (F 3.55), and so is a yield fitted on days picked by their own next dusk under 12.65 V, which selects on the charge it measures (mean ratio 0.908, t 9.19; Harbour Entrance 1,761 hours in 2027-28).
4. Pairs: for the 67 lanterns whose dawn volts went under 12.30 V, fitted the battery-save and restore pair on a 0.01 V grid over the datasheet's adjustable range, by least squares on the overnight drops of nights with dusk under 12.75 V. Crossing rule: a lantern not in battery-save at dusk falls at the full-intensity rate from the dusk reading, at the fitted capacity, until it reaches its battery-save voltage, then runs the rest of the night at 40 per cent; once in battery-save it stays there until a dusk at or over its restore. Swanwick's medians 12.20 and 12.57 V, Ketch Point's 11.85 and 12.14 V.
5. Check: a low lantern is in the check slice from a dawn reading under 12.20 V until a dusk reading of 12.62 V or over, on nights whose dusk reads 12.30 to 12.44 V, every status (3,036 lantern-nights). The two depots' mean overnight drop over the full-intensity drop at the fitted capacity differ by 0.3636; the fitted pairs give 0.3335, the maker's 11.85 and 12.15 V on every lantern 0.0000.
6. October 2026 to September 2027: replayed each pair on the recorded dusk volts by the crossing rule. On an LVD night the battery-save hours run from the crossing to the disconnect (the replayed hours less the disconnect's logged hours) and the disconnect's own hours count as logged; on a FAULT night none, since the fault's logged hours (every hour of darkness from the fault night to the cleared night) already cover the night.
7. 2027-28: ran each lantern's charge from its last recorded night through each of the 62 seasons of `solar_exposure_daily.csv` from 1965 (the standard's rule for solar aids), capacity faded to that year: each day adds the yield times the exposure less the controller's daytime draw, with the charge capped at full (rest volts 11.75 V plus 1.05 V times the charge, 12.80 V full); each night runs by the crossing rule and disconnects at 11.80 V. Expected lamp and controller faults at the record's hours per lantern-year by district (East Passage 524.8 hours); each lantern's battery-save and disconnect hours are counted once, times one less its expected fault share of the year's 4,331.9 hours of darkness, and added to them.
8. Result: monitored unavailable hours in 2027-28, Harbour Entrance 1,214 (band 1,019 to 1,364); Main Channel 1,456 (band 1,241 to 1,692); Inner Basin 3,913 (band 3,645 to 4,322); East Passage 3,073 (band 2,813 to 3,384); Marina Approach 4,925 (band 4,653 to 5,292); North Arm 540 (band 276 to 868); Kelp Bay 4,238 (band 3,996 to 4,552); Outer Banks 5,790 (band 5,490 to 6,236); Southern Reach 5,407 (band 5,099 to 5,811); from October 2026 to September 2027, Harbour Entrance 1,058 (band 973 to 1,136); Main Channel 1,157 (band 1,123 to 1,212); Inner Basin 3,312 (band 3,191 to 3,412); East Passage 2,324 (band 2,109 to 2,493); Marina Approach 4,191 (band 3,966 to 4,410); North Arm 354 (band 335 to 365); Kelp Bay 4,311 (band 4,181 to 4,441); Outer Banks 5,443 (band 5,280 to 5,606); Southern Reach 5,091 (band 4,938 to 5,487).

**Independent step 3: expected outages on the unmonitored lights**
1. The hurried read carries last year's logged outages forward (4 of 9 inside their bands; East Passage 3.0 against 6.3) or the record's logged outages a year (6 of 9 inside; Outer Banks 24.2).
2. Fitted the outage rate per lit night of a beacon and of a buoy (structure from `aids_register.csv`) on the light-nights each unmonitored light was lit, with a winter term (0.574 of the mean at midwinter), and applied it to every night of 2027-28.
3. Applied `works_programme_2027-28.xlsx`: the 18 Outer Banks buoys piled as beacons count as beacons from 1 December 2027, which takes Outer Banks from 23.3 to 20.2 outages.
4. Result: fixed beacon 0.456 outages per lit year (band 0.416 to 0.497), floating buoy 0.646 (band 0.582 to 0.690); expected outages in 2027-28, Harbour Entrance 11.8 (band 10.9 to 12.5); Main Channel 12.0 (band 11.1 to 12.7); Inner Basin 10.3 (band 9.6 to 10.9); East Passage 6.3 (band 5.7 to 6.7); Marina Approach 82.9 (band 77.6 to 86.8); North Arm 89.3 (band 80.0 to 93.8); Kelp Bay 66.8 (band 62.6 to 69.7); Outer Banks 20.2 (band 19.0 to 21.2); Southern Reach 33.4 (band 30.9 to 35.2).

**Combine**
1. Each district's expected unavailability over 2027-28 is its expected unmonitored outages times the hours each leaves its light dark, plus its monitored unavailable hours, over its aids' 4,331.9 hours of darkness each, less its target (MS-04): North Arm 3.71, East Passage 1.43, Main Channel 1.12, Harbour Entrance 0.93, Inner Basin 0.70, Southern Reach 0.37, Kelp Bay -0.05, Outer Banks -0.33, Marina Approach -0.40 points over target.
2. Each step left out: with outages dated from the report or find the two are Harbour Entrance and Main Channel; with every LIT night available, Main Channel and North Arm; with last year's outages as next year's, Main Channel and North Arm. Steps 1 and 2 both left out (the monthly return's method) give Harbour Entrance and Main Channel, and all three Harbour Entrance and Main Channel.
3. No other conclusion survives: across 2,777 rebuilds the tests admit the two never change, and the nearest the third district comes is 0.140 points; every shortcut the record allows files another pair.

## Alternative Answers / Paths

Valid routes:
1. Hours dark fitted on October 2021 to September 2027 only: North Arm 573.4 hours an outage and 47,116 in the year just ended, all nine districts inside both bands.
2. The general report chance fitted within each district (likelihood ratio 3.54 on 8 degrees of freedom, not refused): East Passage 280.0 hours an outage and 887 in the year just ended, Inner Basin 202.2 and 1,956, Kelp Bay 144.7 and 9,363, all inside their bands; East Passage 1.323 points over target against Main Channel's 1.148.
3. Outages as a plain count over lit light-nights by structure: beacon 0.438 and buoy 0.620 per lit year, North Arm 85.7 outages, nine inside.
4. Full nights cut at 12.75 and 12.40 V: East Passage 3,089 hours in 2027-28 and 2,353 in the year just ended, nine inside both.
5. Each pair fitted on LIT nights only (FAULT and LVD nights left out, dusk under 12.70 V): 2 lanterns change pair; East Passage 3,056 hours in 2027-28 and 2,243 in the year just ended, inside.
6. Panel yield as the median ratio of each day's charge to its exposure: East Passage 3,054 hours in 2027-28, inside.

Tempting wrong approaches:
1. One report chance for pilot and general passages alike: Harbour Entrance 93.7 and Main Channel 111.3 hours an outage, outside their bands, and the call no longer separates East Passage (1.411 points over target) from Main Channel (1.411). Ruled out by its likelihood ratio (59.65 against two chances) and by a data check: in Harbour Entrance and Main Channel pilots log 114 of the 187 desk reports on 5,867 of the 46,891 passages.
2. The maker's 11.85 and 12.15 V on every lantern: East Passage 1,485 hours in 2027-28, 5 and 1 of 9 districts inside the two bands; it files Harbour Entrance and North Arm. Ruled out by the data check on the slice nights: the maker's pair gives no difference between the depots (0.0000) against 0.3636 observed, where the fitted pairs give 0.3335.
