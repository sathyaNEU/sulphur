# task33: the 2027 aerial patrol tiers

## Tags

- Domain: Physical & Environmental Sciences; subdomain: geophysical retrieval and remote sensing
- Task type: setting each surveillance sector's patrol tier from the oil discharges it is expected to see
- Analysis type: Data Quality, Monitoring & Alerting

## Final Recommendation

Fly daily patrols over Dunmore Lane and Ellery Bank, weekly patrols over Avon Lane, Brannock Deep and Glasson Outer, and keep Carrick Inshore and Fenwick Shoal on radar only with aircraft on alert, rather than the plan the raw re-sightings and the probable-polluter matches give, which drops Avon Lane, Brannock Deep and Glasson Outer to radar only and Dunmore Lane to weekly.

Only 0.251 of counted slicks are still visible after 12 hours, so the radar picked up 0.205 of Glasson Outer's discharges. 0.429 of Avon Lane's radar alerts and 0.638 of Brannock Deep's were genuine oil. Dunmore Lane carries 18,030 transits in 2027 against Carrick Inshore's 14,190 now that the July 2025 scheme moved the northbound traffic.

## Supplementary Questions

### patrol_tiers_2027_by_sector.csv

One row per sector: the expected genuine discharges in 2027, the tier, the share of its discharges the radar reported, the genuine share of its alerts and its 2027 transits.

1. How long slicks last: the share of counted slicks still visible after 12 hours.
   a. All sectors: 0.251 (band 0.233 to 0.268)
2. The share of each sector's discharges the satellite radar picked up.
   a. Glasson Outer: 0.205 (band 0.191 to 0.220)
3. The share of each sector's radar alerts that were really oil.
   a. Avon Lane: 0.429 (band 0.416 to 0.442)
   b. Brannock Deep: 0.638 (band 0.619 to 0.658)
4. Each sector's expected ship transits in 2027.
   a. Carrick Inshore: 14,190 (band 13,760 to 14,620)
   b. Dunmore Lane: 18,030 (band 17,450 to 18,580)

### patrol_tiers_2027.xlsx

The tiers on the first sheet, then the lifetime fit, the genuine shares, the transits, the checks and the routes not taken.

## Step-by-Step

Independent step 1: how long a slick lasts, and the share of each sector's discharges the radar picked up

1. Read `slick_tracking_log.csv`: 994 finds and 2,594 checks, each a usable radar scene within 48 hours of the find or the aircraft's return leg, with the hours after the find and whether the slick was seen again. A scene reports a live slick 0.85 of the time (`radar_service_handbook.pdf`) and the return leg sights it 0.90 of the time (`aircraft_operations_manual.pdf`).
2. A patrol finds the slicks alive at its pass (the times on task in `patrol_flights.csv`; no record holds a discharge time), so a found slick is a length-biased draw and its checks time only what is left of its life. Read as lifetimes, the re-sightings give a lognormal of (2.097, 1.496) and 0.433 of counted slicks lasting 12 hours or more; that is the hurried figure.
3. Fitted the residual life of a slick found alive, the lifetime's survivor integrated from the gap and divided by the mean life, by likelihood over every check with the two sighting rates: lognormal lifetime (1.574, 1.215), log-likelihood -1271.1 against Weibull -1271.5 and Erlang-2 -1315.9 (refused, 44.8 below).
4. Kept slicks visible an hour or more (`patrol_policy_2027.docx`) and took the share lasting 12 hours or more. For each sector, spread discharges over 2021 to 2026 at any hour, evenly within each month in proportion to its transits (`aircraft_operations_manual.pdf`: discharges are made at any hour of the day or night), and counted the usable scenes each slick's life covers in `radar_scenes_2021_2026.csv`; the share reported is the mean of one less 0.15 to the power of that count, integrated exactly over discharge times between the scenes' breakpoints and over the lifetime law.
5. Result: 0.251 of counted slicks last 12 hours or more (band 0.233 to 0.268); the radar reported 0.205 of Glasson Outer's discharges (band 0.191 to 0.220).

Independent step 2: the share of each sector's radar alerts that were genuine oil

1. Dropped the 39 re-processed rows of `radar_alerts_2021_2026.csv` by alert id and joined `ais_matching_runs.csv`: a vessel is named for 0.364 of Avon Lane's alerts and 0.394 of Brannock Deep's at the scene date, and for 0.160 and 0.052 at the 20 shifted dates, where no discharge can be the named vessel's.
2. `verification_flights.csv` found oil at 131 alerts and a vessel was named for 80 of them; net of each sector's shifted-date share, the run names the vessel of 0.566 of genuine slicks (the rest dark or out of the back-track).
3. The hurried figure counts an alert as oil when a vessel is named or a flight found oil: 0.391 for Avon Lane and 0.417 for Brannock Deep. It counts chance vessels in the busy lanes and drops the confirmed oil with no named vessel (0.39 of the confirmed slicks).
4. Genuine share = (named share less the shifted-date share) over (0.566 times one less the shifted-date share), per `patrol_policy_2027.docx` (oil from a ship, confirmed or not).
5. Result: 0.429 of Avon Lane's alerts were genuine oil (band 0.416 to 0.442) and 0.638 of Brannock Deep's (band 0.619 to 0.658).

Independent step 3: each sector's ship transits in 2027 after the July 2025 scheme

1. Summed `ais_monthly_transits.csv` over lanes by sector code (`sector_register.xlsx`), the lane codes renamed at the scheme and the 6 filled lane rows kept as filled.
2. The scheme (`notice_to_mariners_2025_14.pdf`) moved northbound traffic from Carrick Inshore to Dunmore Lane from 1 July 2025; the 2021 to 2026 average carries the old split (Carrick Inshore 17,061, Dunmore Lane 12,593), the hurried figure.
3. Fitted log monthly transits on a level, a yearly trend, a harmonic season and a step from July 2025, and summed the fit over 2027 with the residuals' mean factor.
4. Result: Carrick Inshore 14,190 transits in 2027 (band 13,760 to 14,620), Dunmore Lane 18,030 (band 17,450 to 18,580).

Combine

Each sector's expected genuine discharges in 2027 are its alerts times its genuine share over the share reported, per 2021 to 2026 transit, times its 2027 transits: Avon Lane 97.9 (weekly); Brannock Deep 98.0 (weekly); Carrick Inshore 61.9 (radar only); Dunmore Lane 186.1 (daily); Ellery Bank 405.1 (daily); Fenwick Shoal 26.4 (radar only); Glasson Outer 88.9 (weekly). Against the tasking rules' lines of 75 and 150 that is the call.
Each hard step alone moves it: the re-sightings read as lifetimes leave Avon Lane radar only, Brannock Deep radar only, Dunmore Lane weekly and Glasson Outer radar only; the probable-polluter share leaves Brannock Deep radar only, Dunmore Lane weekly and Glasson Outer radar only; both together leave Avon Lane radar only, Brannock Deep radar only, Dunmore Lane weekly and Glasson Outer radar only. The transits move no tier by themselves. Across 21 rebuilds (lifetime law and tracking cut, halves of the shifted dates, transit models, crossed) 21 file the same tiers. The thinnest margin is Glasson Outer, 13.9 over the 75 line against a largest rebuild move of 3.6. The falsification check, the mean hours from a named vessel's passage to first report over 80 confirmed alerts, is 9.80 observed against 9.95 under the lifetime used and 14.97 with the re-sightings read as lifetimes.

## Alternative Answers / Paths

Valid routes:

1. A Weibull lifetime in the residual-life law: 0.259 of counted slicks last 12 hours or more and Glasson Outer's share reported is 0.205; same tiers.
2. The tracking log cut at 36 or 24 hours, either law: 0.239 to 0.262 lasting 12 hours or more; same tiers.
3. Any half of the 20 shifted dates for each sector's chance share: Brannock Deep 0.629 to 0.648, Avon Lane 0.423 to 0.435; same tiers.
4. Monthly dummies in place of the harmonic season: Carrick Inshore 14,190, Dunmore Lane 18,040 transits.
5. The months since the scheme alone, season and trend from before: Carrick Inshore 14,170, Dunmore Lane 18,020.
6. The last twelve months with a year's growth: Carrick Inshore 14,210, Dunmore Lane 18,020.

Tempting wrong approaches:

1. The re-sightings read as lifetimes (an interval-censored lognormal lifetime): 0.433 of counted slicks last 12 hours or more and Glasson Outer's share reported is 0.322, filing Avon Lane radar only, Brannock Deep radar only, Dunmore Lane weekly and Glasson Outer radar only. The patrol flight log rules it out: each find is a slick alive at the patrol's pass, so its checks time only the rest of its life; the falsification check predicts 14.97 hours for the 9.80 observed.
2. A named vessel or a flight's oil taken as proof of oil: Brannock Deep 0.417 and Avon Lane 0.391 genuine, filing Brannock Deep radar only, Dunmore Lane weekly and Glasson Outer radar only. The data check rules it out: the shifted-date runs name vessels at 0.160 of Avon Lane's alerts where none can be the polluter, and 0.39 of the confirmed slicks have no named vessel.
