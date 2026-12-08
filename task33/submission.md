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
   c. Inner Basin 180.9 hours an outage (band 166.8 to 194.8); 1,763 hours in the year just ended (band 1,643 to 1,886).
   d. East Passage 316.6 hours an outage (band 285.2 to 349.0); 1,013 hours in the year just ended (band 906 to 1,124).
   e. Marina Approach 193.5 hours an outage (band 180.4 to 206.4); 14,477 hours in the year just ended (band 13,582 to 15,387).
   f. North Arm 586.0 hours an outage (band 541.0 to 631.2); 48,179 hours in the year just ended (band 44,508 to 51,951).
   g. Kelp Bay 188.6 hours an outage (band 171.7 to 206.4); 12,104 hours in the year just ended (band 11,074 to 13,183).
   h. Outer Banks 125.0 hours an outage (band 117.8 to 133.1); 2,251 hours in the year just ended (band 2,138 to 2,369).
   i. Southern Reach 275.8 hours an outage (band 259.0 to 294.6); 7,992 hours in the year just ended (band 7,602 to 8,378).
3. Hours the district's monitored lanterns will be unavailable in 2027-28, and were unavailable from October 2026 to September 2027 (at least 7 of the 9 districts inside their bands, each figure):
   a. Harbour Entrance 1,183 hours in 2027-28 (band 1,030 to 1,327); 1,097 hours in the year just ended (band 1,062 to 1,157).
   b. Main Channel 1,340 hours in 2027-28 (band 1,186 to 1,558); 1,013 hours in the year just ended (band 983 to 1,068).
   c. Inner Basin 4,023 hours in 2027-28 (band 3,771 to 4,398); 3,798 hours in the year just ended (band 3,659 to 3,921).
   d. East Passage 2,927 hours in 2027-28 (band 2,622 to 3,294); 2,348 hours in the year just ended (band 2,148 to 2,754).
   e. Marina Approach 5,071 hours in 2027-28 (band 4,809 to 5,370); 4,691 hours in the year just ended (band 4,521 to 4,951).
   f. North Arm 541 hours in 2027-28 (band 434 to 772); 339 hours in the year just ended (band 330 to 349).
   g. Kelp Bay 4,328 hours in 2027-28 (band 4,060 to 4,642); 4,737 hours in the year just ended (band 4,596 to 4,880).
   h. Outer Banks 5,786 hours in 2027-28 (band 5,525 to 6,063); 6,002 hours in the year just ended (band 5,662 to 6,183).
   i. Southern Reach 5,356 hours in 2027-28 (band 5,080 to 5,720); 5,199 hours in the year just ended (band 5,043 to 5,354).

### lantern_retrofit_decision.pptx
Four slides: the call and what it rejects with the nine districts' expected unavailability over target first, then one slide on each step's figures.

## Step-by-Step

**Independent step 1: hours an unmonitored outage leaves its light dark**
1. Assembled the unmonitored record: `fault_reports.csv` holds 3,342 tickets; with the district prefix stripped from the VTS desk's aid numbers and the depot's next-morning copy dropped (779), one outage per aid and repair date leaves 2,563 (2,296 reported, 267 found at a round). With the 13,092 visits in `inspection_rounds.csv` they cut each light's record into 15,896 spells between known-good points.
2. The hurried read dates each outage from its report or find, as `availability_returns_2019-2027.xlsx` does: North Arm 48.2 hours an outage and 3,628 hours dark in the year just ended. The rounds refute it: lights were found unlit on 325 visits after nights of logged passages with no report.
3. Fitted jointly on those spells, against the nightly counts in `ais_passages_nightly.csv`, the outage rate by structure with a winter term and a report chance per passage: 0.0223 per general passage and 0.2413 per pilot passage. One pooled chance is refused (likelihood ratio 59.65), no winter term too (421.04).
4. For 2027-28: each outage stays dark until a passage reports it on last season's traffic night for night (the 6, 24, 36 and 96-month windows refused by their own tests, 15.14, 3.10, 4.20 and 21.95), or a visit in `inspection_plan_2027-28.xlsx` finds it, then the district's mean repair wait (North Arm 3.11 days) or a repair on the spot (0.715 of finds), in `harbour_almanac_2019-2029.csv` hours. For the year just ended, each logged outage is spread back over the nights since its last known-good point by the same chances, and spells still open on 30 September 2027 are added.
5. Result: hours dark per outage beginning in 2027-28, Harbour Entrance 63.3 (band 53.2 to 74.2); Main Channel 69.2 (band 57.3 to 82.4); Inner Basin 180.9 (band 166.8 to 194.8); East Passage 316.6 (band 285.2 to 349.0); Marina Approach 193.5 (band 180.4 to 206.4); North Arm 586.0 (band 541.0 to 631.2); Kelp Bay 188.6 (band 171.7 to 206.4); Outer Banks 125.0 (band 117.8 to 133.1); Southern Reach 275.8 (band 259.0 to 294.6); hours dark from October 2026 to September 2027, Harbour Entrance 811 (band 673 to 963); Main Channel 886 (band 740 to 1,047); Inner Basin 1,763 (band 1,643 to 1,886); East Passage 1,013 (band 906 to 1,124); Marina Approach 14,477 (band 13,582 to 15,387); North Arm 48,179 (band 44,508 to 51,951); Kelp Bay 12,104 (band 11,074 to 13,183); Outer Banks 2,251 (band 2,138 to 2,369); Southern Reach 7,992 (band 7,602 to 8,378).

**Independent step 2: hours the monitored lanterns are unavailable**
1. Read `lantern_telemetry.sqlite` (730,500 lantern-nights): the 46 lanterns on the firmware batch of March 2023 write dusk volts in the dawn column on 6,989 nights, put back; 727,730 nights read LIT. `lantern_faults.csv` holds 1,249 lamp and controller faults and 228 low-voltage disconnects.
2. The hurried read counts every LIT night available: East Passage 525 hours in 2027-28 and 587 in the year just ended. But the SL-40 datasheet runs the lamp at 40 per cent in battery-save, under its nominal range, and MS-04 counts any hour short of the nominal range as unavailable.
3. Fitted each lantern's capacity on its full-intensity nights (dusk 12.70 V or over, dawn 12.32 V or over) with an exponential fade (a straight line refused, 4.01). For the 68 lanterns whose dawn volts went under 12.30 V, fitted the battery-save and restore pair from the overnight drops on a 0.01 V grid: Swanwick's medians 12.20 and 12.57 V, Ketch Point's 11.85 and 12.16 V.
4. Checked on 3,345 lantern-nights with dusk volts 12.30 to 12.44 V since a dawn under 12.20 V: the depots' mean overnight drop over the full-intensity drop differs by 0.1678; the fitted pairs predict 0.1563, the maker's 11.85 and 12.15 V on every lantern 0.0000.
5. Replayed each lantern's charge, battery-save and disconnect hours for 2027-28 from its last recorded night over the 62 climate seasons of `solar_exposure_daily.csv` from 1965 (the standard's rule for solar aids), with its capacity faded to that year, and added lamp and controller faults at the record's rate per lantern-year. The year just ended replays the pairs on the recorded dusk volts and adds the logged faults and disconnects.
6. Result: monitored unavailable hours in 2027-28, Harbour Entrance 1,183 (band 1,030 to 1,327); Main Channel 1,340 (band 1,186 to 1,558); Inner Basin 4,023 (band 3,771 to 4,398); East Passage 2,927 (band 2,622 to 3,294); Marina Approach 5,071 (band 4,809 to 5,370); North Arm 541 (band 434 to 772); Kelp Bay 4,328 (band 4,060 to 4,642); Outer Banks 5,786 (band 5,525 to 6,063); Southern Reach 5,356 (band 5,080 to 5,720); from October 2026 to September 2027, Harbour Entrance 1,097 (band 1,062 to 1,157); Main Channel 1,013 (band 983 to 1,068); Inner Basin 3,798 (band 3,659 to 3,921); East Passage 2,348 (band 2,148 to 2,754); Marina Approach 4,691 (band 4,521 to 4,951); North Arm 339 (band 330 to 349); Kelp Bay 4,737 (band 4,596 to 4,880); Outer Banks 6,002 (band 5,662 to 6,183); Southern Reach 5,199 (band 5,043 to 5,354).

**Independent step 3: expected outages on the unmonitored lights**
1. The hurried read carries last year's logged outages forward (4 of 9 inside their bands; East Passage 3.0 against 6.3) or the record's logged outages a year (6 of 9 inside; Outer Banks 24.2).
2. Fitted the outage rate per lit night of a beacon and of a buoy (structure from `aids_register.csv`) on the light-nights each unmonitored light was lit, with a winter term (0.574 of the mean at midwinter), and applied it to every night of 2027-28.
3. Applied `works_programme_2027-28.xlsx`: the 18 Outer Banks buoys piled as beacons count as beacons from 1 December 2027, which takes Outer Banks from 23.3 to 20.2 outages.
4. Result: fixed beacon 0.456 outages per lit year (band 0.416 to 0.497), floating buoy 0.646 (band 0.582 to 0.690); expected outages in 2027-28, Harbour Entrance 11.8 (band 10.9 to 12.5); Main Channel 12.0 (band 11.1 to 12.7); Inner Basin 10.3 (band 9.6 to 10.9); East Passage 6.3 (band 5.7 to 6.7); Marina Approach 82.9 (band 77.6 to 86.8); North Arm 89.3 (band 80.0 to 93.8); Kelp Bay 66.8 (band 62.6 to 69.7); Outer Banks 20.2 (band 19.0 to 21.2); Southern Reach 33.4 (band 30.9 to 35.2).

**Combine**
1. Each district's expected unavailability over 2027-28 is its expected unmonitored outages times the hours each leaves its light dark, plus its monitored unavailable hours, over its aids' 4,331.9 hours of darkness each, less its target (MS-04): North Arm 3.71, East Passage 1.36, Main Channel 1.05, Harbour Entrance 0.91, Inner Basin 0.77, Southern Reach 0.36, Kelp Bay -0.04, Outer Banks -0.33, Marina Approach -0.38 points over target.
2. Each step left out: with outages dated from the report or find the two are Harbour Entrance and Main Channel; with every LIT night available, Main Channel and North Arm; with last year's outages as next year's, Main Channel and North Arm. Steps 1 and 2 both left out (the monthly return's method) give Harbour Entrance and Main Channel, and all three Harbour Entrance and Main Channel.
3. No other conclusion survives: across 1,541 rebuilds the tests admit the two never change, and the nearest the third district comes is 0.218 points; every shortcut the record allows files another pair.

## Alternative Answers / Paths

Valid routes
1. Hours dark fitted on October 2021 to September 2027 only: North Arm 573.4 hours an outage and 47,116 in the year just ended, all nine districts inside both bands.
2. Repair waits from the last three years: North Arm 585.3 hours an outage, nine inside.
3. Outages as a plain count over lit light-nights by structure: beacon 0.438 and buoy 0.620 per lit year, North Arm 85.7 outages, nine inside.
4. Outages counted only on the nights a light is lit: North Arm 82.4, nine inside.
5. Full nights cut at 12.75 and 12.40 V: East Passage 2,961 hours in 2027-28 and 2,348 in the year just ended, nine inside both.
6. Panel yield from days that could not have passed 12.65 V: East Passage 2,893 hours in 2027-28, nine inside.

Tempting wrong approaches
1. The monthly return read as it stands (outages from report or find, LIT as available): North Arm 48.2 hours an outage and 3,628 dark in the year just ended, East Passage 525 monitored hours in 2027-28; it files Harbour Entrance and Main Channel. Ruled out by a data check: rounds found lights unlit on 325 visits after nights of logged traffic, which the fitted report chance of 0.0223 per passage explains, and the overnight drops fall to the battery-save draw on nights the status reads LIT.
2. The maker's 11.85 and 12.15 V on every lantern: East Passage 1,381 hours in 2027-28, 5 and 2 of 9 districts inside the two bands; it files Harbour Entrance and North Arm. Ruled out by the data check on the slice nights, where the maker's pair predicts no difference between the depots (0.0000) against the 0.1678 observed, and the fitted pairs miss by 0.0115.
