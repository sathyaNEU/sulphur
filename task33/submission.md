# task33: the 2027 aerial patrol tiers

## Tags

- Domain: Physical & Environmental Sciences; subdomain: geophysical retrieval and remote sensing
- Task type: setting each surveillance sector's patrol tier from the oil discharges it is expected to see
- Analysis type: Data Quality, Monitoring & Alerting

## Final Recommendation

Fly daily patrols over Avon Lane, Ellery Bank and Glasson Outer, weekly patrols over Brannock Deep and Dunmore Lane, and keep Carrick Inshore and Fenwick Shoal on radar only with aircraft on alert, rather than the plan the record gives at face value, which keeps only Ellery Bank on patrol and leaves every other sector to the radar.

The radar reported only 0.1252 of Brannock Deep's genuine discharges from 2021 to 2026 and 0.1297 of Glasson Outer's, because most ships discharge in the evening after the dusk pass. 0.5051 of Avon Lane's alerts and 0.4106 of Dunmore Lane's were genuine discharges. Carrick Inshore will see 8,460 transits in 2027 and Dunmore Lane 19,238, as the northbound traffic is still moving to the new offshore lane.

## Supplementary Questions

### patrol_tiers_2027_by_sector.csv

One row per sector: the expected genuine discharges in 2027, the tier, the share of its 2021 to 2026 genuine discharges the radar reported, the share of its 2021 to 2026 alerts that were genuine discharges and its 2027 transits.

1. The share of each sector's 2021 to 2026 genuine discharges that the radar reported.
   a. Avon Lane: 0.1428
   b. Brannock Deep: 0.1252 (band 0.1214 to 0.1345)
   c. Carrick Inshore: 0.1462
   d. Dunmore Lane: 0.1388
   e. Ellery Bank: 0.1208
   f. Fenwick Shoal: 0.1253
   g. Glasson Outer: 0.1297 (band 0.1258 to 0.1390)
2. The share of each sector's 2021 to 2026 radar alerts that were genuine discharges.
   a. Avon Lane: 0.5051 (band 0.4899 to 0.5202)
   b. Brannock Deep: 0.5766
   c. Carrick Inshore: 0.5374
   d. Dunmore Lane: 0.4106 (band 0.3804 to 0.4402)
   e. Ellery Bank: 0.8958
   f. Fenwick Shoal: 0.3849
   g. Glasson Outer: 0.7584
3. The vessel transits each sector will see in 2027.
   a. Avon Lane: 29,134
   b. Brannock Deep: 7,012
   c. Carrick Inshore: 8,460 (band 7,909 to 8,949)
   d. Dunmore Lane: 19,238 (band 18,661 to 19,815)
   e. Ellery Bank: 10,808
   f. Fenwick Shoal: 4,129
   g. Glasson Outer: 8,131

### patrol_tiers_2027.xlsx

The tiers and every sector's figures on the first sheet, then the working for each figure: the slick lifetime fit, the radar's catch by hour, the discharge clock and its check, the age and survival tables, the genuine-share likelihood and the estimates it was preferred to, the lane fits, and the rebuilds.

## Step-by-Step

**Independent step 1: the share of each sector's 2021 to 2026 genuine discharges the radar reported**

1. Fitted the slick lifetime to `slick_tracking_log.csv` (1,646 finds, 8,639 looks on station and on later sorties within 48 hours). A find is a slick alive at a random sortie time, so each find's looks follow its remaining life, seen 0.90 of the time per the operations manual. The log-logistic law is best by AIC, the lognormal 3.9 behind; Weibull, gamma and exponential fit far worse (20.1 to 22.0 behind) but give the same tiers. Mean life 7.95 h, 0.0030 of slicks under an hour.
2. From `radar_scenes_2021_2026.csv` (usable at 2.5 to 11 m/s, a live slick reported 0.85 of the time per the handbook), worked out each sector's chance of reporting a counted discharge made at each hour of the day. A discharge just before the dawn or dusk pass is usually caught; one made after the dusk pass waits about ten hours and is caught far less often.
3. Took the named ships' passage hours on the scene date from `ais_matching_runs.csv` in 1-hour bins and netted the chance names: with a sector's shifted-date rate c, its truly named alerts are (named - c x alerts) / (1 - c), and c times the alerts not truly named come off, spread over the shifted runs' passage hours. Each sector's netted hours over its catch at that hour, summed, give the clock: 0.544 of discharges at 18 to 21 h. Read as they come, the caught hours put 0.276 at 15 to 18 h and give Brannock Deep 0.1822 and Glasson Outer 0.1874; discharges at any hour give 0.1925 and 0.1975.
4. Checked the clocks against the named alerts' mean age at first report, netted the same way (their ages less c times the alerts not truly named times the shifted runs' mean age, over the truly named alerts): observed 7.02 h, the inverse-catch clock predicts 7.02 h, the caught hours 4.91 h and any hour 5.21 h.
5. Result: the share of genuine discharges the radar reported, Brannock Deep 0.1252 (band 0.1214 to 0.1345), Glasson Outer 0.1297 (band 0.1258 to 0.1390).

**Independent step 2: the share of each sector's 2021 to 2026 radar alerts that were genuine discharges**

1. Dropped the 27 re-processed deliveries in `radar_alerts_2021_2026.csv` by alert id and read each alert's named status from the scene-date run in `ais_matching_runs.csv`. The twenty shifted-date runs give each sector's chance of naming a ship by accident (Avon Lane 0.1519, Dunmore Lane 0.0868).
2. Built the age of a genuine slick at its first report from the named alerts' report time less the passage time, the chance names' ages netted with the shifted-date offsets: mean 7.02 h. With the tracking log's lifetime law, averaged over the age law, a genuine slick at its first report is still there after 1 to 4 hours with chance 0.857 to 0.510 (0.784 to 0.380 at the mean age of 7.02 h).
3. Joined `verification_flights.csv`: flights went to 0.478 to 0.662 of named alerts against 0.129 to 0.271 of unnamed ones, so the slicks found are mostly named ones. Taken as they come they give a naming rate of 0.756 and genuine shares of 0.3596 (Avon Lane) and 0.3126 (Dunmore Lane).
4. Fitted one likelihood over every alert's named status, each sector's shifted-date runs and every flight's outcome: an alert is genuine with its sector's share, a genuine alert names a ship at the naming rate plus chance and a look-alike by chance only, and a flown genuine slick is found at the find chance times its survival over the delay given its age. Flights enter given the named status, so the tasking drops out. Naming rate 0.498, find chance 0.900. The tasking-weighted naming rate alone (0.497) gives 0.5466 and 0.4752 but leaves the flights' NIL outcomes and delays unused.
5. Result: the share of alerts that were genuine discharges, Avon Lane 0.5051 (band 0.4899 to 0.5202), Dunmore Lane 0.4106 (band 0.3804 to 0.4402).

**Independent step 3: each sector's 2027 vessel transits**

1. Summed `ais_monthly_transits.csv` by sector and lane code, keeping the 3 receiver-outage months as filled from the neighbouring station.
2. Treated CRK-N and DML-NI as one northbound stream, per the July 2025 notice to mariners. DML-NI's share of it rose from 0.081 in July 2025 to 0.869 in December 2026 and is still rising.
3. Fitted the log monthly counts of CRK-S, DML and the northbound stream each on an intercept, 12 and 6-month harmonics and a linear trend by least squares over 2021 to 2026, back-transformed with the mean of the exponentiated residuals: the stream carries 12,072 in 2027. DML-NI's share is a least-squares line of its logit on months since July 2025, read for each 2027 month and applied to that month's fitted stream; it averages 0.962 over 2027.
4. The usual model, each sector's total as log monthly counts on twelve monthly dummies, a linear trend and a step from July 2025, least squares, back-transformed the same way, averages the first eighteen months of the move: Carrick Inshore 14,117, Dunmore Lane 13,163.
5. Result: transits in 2027, Carrick Inshore 8,460 (band 7,909 to 8,949), Dunmore Lane 19,238 (band 18,661 to 19,815).

**Combine**

Each sector's expected genuine discharges in 2027 are its 2021 to 2026 alerts times its genuine share, times the share of slicks lasting an hour or more over the radar's share of all slicks, per 2021 to 2026 transit, times its 2027 transits (policy 3.5), against 75 and 150: Avon Lane 183.1, daily; Brannock Deep 104.1, weekly; Carrick Inshore 60.8, radar only; Dunmore Lane 86.4, weekly; Ellery Bank 577.2, daily; Fenwick Shoal 47.8, radar only; Glasson Outer 195.1, daily. Each step left out alone moves the call: the any-hour clock files Avon Lane 120.6 and Glasson Outer 128.1 weekly and Brannock Deep 67.7 and Dunmore Lane 57.0 radar only; every genuine slick named files the same four lower (98.6, 96.9, 47.5, 49.8); the level step files Dunmore Lane 59.1 radar only and Carrick Inshore 101.5 weekly. Every admitted form of each step crossed with the others' (792 combinations: the lifetime laws and clock bins, the likelihood's variants, the share paths and season forms) keeps the call, but the margin is thin: Dunmore Lane sits 11.4 over the line at 75 and runs from 75.3 to 92.5 across them (80.8 to 92.4 with half the shifted-date runs), its lowest 0.3 above the line.

## Alternative Answers / Paths

Valid routes:
1. The lognormal lifetime law (admitted at 3.9 behind) and the clock on 2 or 3-hour bins or on half the shifted-date runs: Brannock Deep 0.1250 to 0.1285, Glasson Outer 0.1295 to 0.1329, the same tiers.
2. The likelihood with the lognormal law, the find chance held at the manual's 0.90, the age law on 2 or 3-hour bins, or half the shifted-date runs: Avon Lane 0.4993 to 0.5069, Dunmore Lane 0.3904 to 0.4302, the same tiers.
3. The likelihood with a flown slick's survival taken from a random find's remaining life instead of its age at the report: Avon Lane 0.5050 and Dunmore Lane 0.4107 with the find chance fitted, 0.4939 and 0.4027 at 0.90, the same tiers.
4. The offshore share on a Gompertz or complementary log-log path, or monthly dummies for the season: Carrick Inshore 8,082 to 8,775, Dunmore Lane 18,922 to 19,619, the same tiers.
5. The naming rates alone, the found slicks weighted by the inverse of their alert's flight rate: Avon Lane 0.5466 and Dunmore Lane 0.4752, the same tiers, outside both bands; the prompt asks for the estimate that uses every part of the record that bears on the figure, and this one leaves the flights' NIL outcomes, their delays and the ages unused.
6. The Weibull, gamma or exponential lifetime law, which fit the tracking log far worse: Brannock Deep 0.1305 to 0.1335, Glasson Outer 0.1347 to 0.1378, the same tiers.

Tempting wrong approaches:
1. The found slicks taken as they come for the naming rate (0.756): Avon Lane 0.3596 and Dunmore Lane 0.3126, Avon Lane and Glasson Outer weekly, Brannock Deep and Dunmore Lane radar only. Ruled out by a data check: `verification_flights.csv` joined to the scene-date runs shows flights went to 0.478 to 0.662 of named alerts and 0.129 to 0.271 of unnamed ones, so the found slicks are selected on being named. One naming rate per sector in the same likelihood (Avon Lane 0.4706, Dunmore Lane 0.2370; Dunmore Lane 49.9 discharges, radar only) is ruled out by the prompt's rule to take the estimate that uses every part of the record that bears on the figure: one rate uses every sector's flights, while Dunmore Lane's own rests on its 20 flights and stops at 1.000, and the record does not tell the rates apart (seven rates against one: likelihood ratio 6.69 on 6 degrees of freedom, p 0.35); the operations manual runs the same matching tool on every alert.
2. The named passage hours read as the hours ships discharge: Brannock Deep 0.1822 and Glasson Outer 0.1874, the same four sectors a tier low. Ruled out by a data check: that clock predicts a mean age at first report of 4.91 h for the named alerts against 7.02 h observed; the inverse-catch clock predicts 7.02 h. The same check rules out the clock on 4-hour bins (0.1639 and 0.1689; Avon Lane weekly, Dunmore Lane radar only and Glasson Outer weekly), which predicts 5.68 h; 6-hour bins (0.1411 and 0.1458, the same tiers) pool hours whose catch differs (Brannock Deep's runs from 0.193 to 0.321 within 12 to 18 h), and the clock on its quarter-hour points with no bins gives 0.1256 and 0.1301. One clock per sector (Brannock Deep 0.1196, Glasson Outer 0.1333; Dunmore Lane 0.1651 and 72.7 discharges, radar only) is ruled out by the prompt's same rule: the pooled clock uses every sector's names, while Dunmore Lane's own rests on 18.0 truly named alerts. A level step in the transits at July 2025 (Carrick Inshore 14,117, Dunmore Lane 13,163; Carrick Inshore weekly and Dunmore Lane radar only), or DML-NI's share held at its December 2026 level of 0.869 (Carrick Inshore 9,576, Dunmore Lane 18,122, the same tiers), is ruled out by the record itself: DML-NI's share of the northbound stream is still rising in its last month.
