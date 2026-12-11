# task33: the 2027 aerial patrol tier for each of the coastguard's seven oil-surveillance sectors

Architecture 4 (drawn 2026-12-11, send-back repair the same day). Calder Aerial Surveillance Ltd, which flies the coastguard's oil-pollution
surveillance of the Calder Approaches (an invented sea area off north-east England) under contract, sets each sector's 2027 patrol
tier from the genuine oil discharges (slicks visible an hour or more) the sector is expected to see: under 75 radar
only with flights on alert, 75 to 150 a weekly patrol, over 150 a daily patrol. Two hard steps (the slick lifetime
and the radar's catch; the genuine share of radar alerts) and one demanding step (the 2027 transits after the July
2025 traffic scheme) feed seven banded calls, profile each.

## Stump core

`python3 generator/core.py` (seed 37, numpy and math only, about 65 seconds; every figure by exact integration, no random draws in an estimator) prints, before the tables below:

```
two-exponential mixture, log to 48 h: fitted -1271.18, slow tail at 1,000 h -1275.22 (the fit)
two-exponential mixture, log to 36 h: fitted -1158.75, slow tail at 1,000 h -1160.78 (the fit)
two-exponential mixture, log to 24 h: fitted -1020.06, slow tail at 1,000 h -1019.95 (the tail)
residual-life forms on the full log, log-likelihood (admitted within 6 of the best, -1271.1): lognormal -1271.1 admitted, Weibull -1271.5 admitted, log-logistic -1272.9 admitted, gamma -1272.5 admitted, two-exponential mixture -1271.2 admitted, generalised gamma -1272.0 admitted, exponential -1293.7 REFUSED, Erlang-2 -1315.9 REFUSED
tracking-log fits (residual-life law): lognormal loglik -1271.1, Weibull -1271.5, Erlang-2 -1315.9 (refused, 45 below)
tracking log: 994 finds; lifetime golden lognormal (1.574, 1.215); read as lifetime (2.097, 1.496); re-sighting half-life 8.14 h
share of counted slicks lasting 12 h or more: world 0.232; golden 0.251, v_weibull 0.259, v_w36 0.262, v_24 0.239, v_36 0.250, v_w24 0.259, v_ll 0.263, v_ll36 0.248, v_ll24 0.219, v_ga 0.272, v_ga36 0.278, v_ga24 0.279, v_mx 0.245, v_mx36 0.243, v_mx24 0.228, v_gg 0.266, v_gg36 0.268, v_gg24 0.266, hurried 0.433, rigorous 0.495, over 0.086, halflife 0.392, cut24 0.440
attribution rate from the confirmed alerts 0.566 (world 0.55)
sector            Ctrue      Cg      Cn   Ptrue      Pg   Pflag     Pfl      Tg   Tmean   Ttrue  alerts   truth  golden      S1      S2  reflex  spread near/sp
Avon Lane         0.253   0.266   0.393   0.433   0.429   0.391   0.241   28931   26647   29118     335   110.0    97.9    66.2    89.2    60.4     7.1     3.2
Brannock Deep     0.200   0.210   0.328   0.711   0.638   0.417   0.556    6941    6457    7045     180   100.2    98.0    62.8    64.0    41.0    10.1     2.3
Carrick Inshore   0.241   0.253   0.378   0.415   0.434   0.358   0.241   14191   17061   14136     260    50.0    61.9    41.5    51.0    34.1     6.2     2.1
Dunmore Lane      0.225   0.237   0.359   0.630   0.584   0.434   0.532   18030   12593   18269     316   230.1   186.1   122.6   138.2    91.0    16.1     2.2
Ellery Bank       0.198   0.208   0.325   0.869   0.890   0.583   0.597   10789    9897   10802     521   399.8   405.1   259.5   265.7   170.1    41.4     6.2
Fenwick Shoal     0.209   0.220   0.339   0.414   0.374   0.287   0.385    4175    3898    4227      87    28.0    26.4    17.1    20.3    13.2     2.5    19.4
Glasson Outer     0.196   0.205   0.322   0.636   0.580   0.405   0.571    7946    7278    7984     173   110.1    88.9    56.8    62.0    39.6     9.2     1.5
over S1 (the length-biased shift on the lifetime fit): Avon 175.9, Brannock 181.8, Carrick 111.8, Dunmore 339.9, Ellery 750.2, Fenwick 48.5, Glasson 165.0
over S2 (named-ship share over the confirmed alerts' named-ship share, no netting): Avon 136.0, Brannock 99.2, Carrick 81.7, Dunmore 214.7, Ellery 407.8, Fenwick 27.9, Glasson 92.8
one-fact S2 (chance netted, every genuine slick assumed to carry its ship): Avon 55.4, Brannock 55.5, Carrick 35.0, Dunmore 105.4, Ellery 229.4, Fenwick 14.9, Glasson 50.4
falsification: observed 9.80 h (n 80); golden 9.95; rivals: re-sightings read as lifetimes 14.97, interval-censored Weibull lifetime 12.82, lifetimes inside 24 hours 15.43 (the over side's law 7.77); chance-ship offset from the shifted-date runs 6.09 h
falsification method: flights 1.50 to 4.99 h after the scene (the sheets' own range); the world's law 10.19; the honest family: Weibull 10.53, log-logistic 8.86, gamma 10.91, mixture 10.25, generalised gamma 10.73; without the flight's survival 8.91; without chance names 10.25
```

Columns: C the share of a sector's counted discharges the radar reported (true, golden, read as lifetime), P the
genuine share of its alerts (true, golden, the desk's probable-oil flag, the flights' confirmed share), T the 2027
transits (golden fit, the 2021 to 2026 average, true), the 2027 genuine discharges (truth, golden, S1 lost, S2 lost,
both lost), the honest family's spread and the nearest line's distance over that spread.

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Avon Lane | 75/150 | 97.86 | 7.07 | 60.36 | 55.83 | 35.07 | forced |
| Brannock Deep | 75/150 | 98.04 | 10.1 | 40.99 | 38.63 | 52.48 | S2 |
| Carrick Inshore | 75/150 | 61.89 | 6.25 | 34.15 | 33.55 | 21.85 | forced |
| Dunmore Lane | 75/150 | 186.1 | 16.1 | 91.04 | 86 | 106.3 | forced |
| Ellery Bank | 75/150 | 405.1 | 41.4 | 170.1 | 160.3 | 167.5 | forced |
| Fenwick Shoal | 75/150 | 26.37 | 2.51 | 13.16 | 11.15 | 16.87 | forced |
| Glasson Outer | 75/150 | 88.94 | 9.22 | 39.6 | 35.94 | 53.83 | S1 |

| Run route | Call | Avon Lane | Brannock Deep | Carrick Inshore | Dunmore Lane | Ellery Bank | Fenwick Shoal | Glasson Outer |
|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 37.12 | 54.65 | 23.04 | 111.7 | 174.2 | 17.61 | 55.93 |
| cutoff | wrong | 36.84 | 34.77 | 23.04 | 68.05 | 143.6 | 9.48 | 31.44 |
| generous | wrong | 244.4 | 183.9 | 147.6 | 392.2 | 755.1 | 51.34 | 172.2 |
| hedge | wrong | 55.83 | 38.63 | 33.55 | 86 | 160.3 | 11.15 | 35.94 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|
| F1 | R1 | 0.2512 | 0.2039 to 0.2942 | moves | - | lost |
| F2 | R1 | 0.2054 | 0.178 to 0.2269 | moves | - | lost |
| F3 | R2 | 0.4291 | 0.4162 to 0.442 | - | moves | lost |
| F4 | R2 | 0.6384 | 0.6193 to 0.6576 | - | moves | lost |
| F5 | R3 | 1.419e+04 | 1.376e+04 to 1.462e+04 | - | - | earned |
| F6 | R3 | 1.803e+04 | 1.746e+04 to 1.857e+04 | - | - | earned |

| Step | Stumps | Share |
|---|---|---|
| R1 | S1 | 27.5 |
| R2 | S2 | 27.5 |
| R3 | none (demanding) | 20.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | wrong | 58 |
| R2 lost alone | wrong | 58 |
| R1 and R2 lost | wrong | 30 |
| reflex route (every stump lost) | wrong | 30 |
| rigorous standard route | wrong | 30 |
| calibrated run route | wrong | 30 |
| cutoff run route | wrong | 30 |
| generous run route | wrong | 44 |
| hedge run route | wrong | 30 |

CORE PASS level 4  task33

Unobserved part: each sector's genuine oil discharges (slicks visible an hour or more) per transit in 2021 to 2026,
carried to 2027's transits. No record holds a discharge: the radar reports only the slicks alive at a scene in a
moderate wind, and mixes them with look-alikes; nothing records the slicks it missed.
Instruments: the radar alerts (every dark feature at its first report; blind to slicks that die between window scenes
and to which features are oil; read raw as discharges, Glasson Outer 173 alerts over six years, 29 a year); the
tracking log (each slick a patrol found, then whether each later window scene and the aircraft's return leg saw it
again; blind to the slick's age, so it times only the remaining life of slicks found alive; read raw as lifetimes, the
share lasting 12 hours or more is 0.433 against the golden's 0.251); the AIS matching run (the named ship whose track
the back-track along the drift meets before each alert, with its passage time, and the same run at twenty shifted dates; blind to dark ships and to which passages are
chance; read raw as the genuine share, Brannock Deep 0.417 against 0.638); the verification sheets (a flight's
outcome hours after the scene; blind to slicks that dispersed before it arrived; read raw, Avon Lane 0.241 against
0.429); the monthly AIS transit counts (blind to nothing in the record, but 2027 follows the July 2025 scheme; read
as the six-year average, Dunmore Lane 12,593 against 18,030).
Referee: a falsification check that never observes a sector's discharges: the mean age at first report (hours since
the named ship passed) of the 80 alerts a flight confirmed and a ship was named for, against each lifetime law's
prediction through the radar schedule (exact integration over births and the law), the chance passages at the
shifted-date runs' own mean offset (6.09 h). Observed 9.80 h; the golden law predicts 9.95 (off 0.15); the re-sightings
read as lifetimes 14.97 (off 5.17), the interval-censored Weibull lifetime 12.82 (off 3.02), the lifetime fitted inside
24 hours 15.43 (off 5.63); every rival at 20 times the golden's error or more, every honest form between 8.86
(log-logistic) and 10.91 (gamma), the world's own law 10.19. Read raw (the ages as lifetimes) it says nothing about the
radar's catch.
The prediction, exactly (for the blocks): for each sector, discharges are born evenly within each month in proportion
to its recorded transits, with lifetimes from the law (every lifetime: the one-hour rule does not enter, since a slick
a flight still finds has lasted longer); a slick is first reported at the i-th usable scene inside its life with
chance 0.85 times 0.15 to the power i - 1, its age then that scene's time less its birth; it is confirmed only if it
still lives when the flight arrives, the delay spread evenly over the verification sheets' own range (1.50 to 4.99
hours), so each age is weighted by that chance; the own-ship prediction is the weighted mean age. A named ship on a
confirmed alert is the slick's own with chance a / (a + (1 - a) c), a the netted matched share of confirmed oil (0.566)
and c the sector's shifted-date naming rate, and otherwise a chance ship at the shifted-date runs' mean offset (6.09
hours); sectors are weighted by their confirmed, ship-named alerts (80). Without the flight's survival the golden law
reads 8.91 and without chance names 10.25: the judge's 9.02 to 9.24 leave out the survival weighting.
Strongest standard route: an interval-censored Weibull lifetime fitted to the tracking log (the reliability textbook)
with the flights' confirmed share as the genuine share (the labelled subsample): Avon Lane 35.1, Brannock Deep 52.5,
Glasson Outer 53.8 (radar only), Dunmore Lane 106.3 (weekly), Ellery Bank 167.5; refuted by the patrol flight log
(the finds were made at the patrol's pass, so they are slicks alive then) and by the verification sheets' delay column
(oil found falls with the hours since the scene).
Said out loud: S1 "a patrol finds the slicks that last, and the tracking log times only what is left of each, so the
re-sighting curve is not the lifetime curve" leaves four steps (the residual-life law and its likelihood over interval
gaps with two sighting rates, the inversion to the lifetime of counted slicks, each sector's catch through its own
scene schedule and wind window, the discharges per transit); S2 "a named ship is not proof of oil in a busy lane and a
missing one is not proof of a look-alike anywhere" leaves four (the chance rate from the shifted-date runs, the
matched share of confirmed oil netted for chance, each sector's genuine share, its carriage to discharges).
Worth: S1 on Glasson Outer 32.1 (88.9 to 56.8) over the family's spread 9.22, 3.5 times; S2 on Brannock Deep 34.1 (98.0
to 64.0) over 10.1, 3.4 times. Glasson Outer sits 13.9 from the 75 line, 1.5 times its spread, under the twice this
note's rule asks: the spread is the far side (the two-exponential mixture on the log cut at 24 hours, its slow tail
unrefuted, lifts Glasson Outer to 98.2, away from the line); on the near side the largest move is the log-logistic on
the full log, 83.5 (5.4 under the golden, 2.6 times). Brannock Deep sits 23.0 from 75, 2.3 spreads; Dunmore Lane 36.1
from 150, 2.2; Carrick Inshore 13.1 under 75, 2.1.
Regimes: S1's assumption (the found slicks are a draw of the slicks alive at the patrol's pass) is checked on every
sector through the falsification check and holds; it fails nowhere in the record. S2's netting is checked on the quiet
sectors (Fenwick Shoal, Brannock Deep, Glasson Outer: chance rates 0.04 to 0.06, where the flag errs only by the dark
ships) and the busy lanes (Avon Lane, Carrick Inshore: 0.16 and 0.14, where it errs both ways); `second stump` for
the lane step.
Sharp: S1: (1) the field's move is an interval-censored lifetime fit on the tracking log, R124's reflex; (2) the
assumption waved through is that a found slick's later sightings time its life; (3) the patrol flight log's pass times
and the absence of any discharge time in the log refute it; (4) naming it still needs the equilibrium-law likelihood
and its inversion through each schedule; (5) the over side (the textbook length-bias shift applied to the re-sightings
as if they were whole lives) files every sector a tier high. S2: (1) the move is the desk's probable-oil flag or the
flights' confirmed share; (2) the assumption is that a named ship marks oil and no ship marks a look-alike; (3) the
shifted-date runs and the confirmed oil with no named ship refute it; (4) naming it still needs the chance rate per
sector, the netted matched share of confirmed oil and the division; (5) the over side (no netting) lifts the busy lanes
a tier.
Earns: one hard step lost 58 (each); the two hard steps lost 30; the reflex route 30; the rigorous standard route 30;
the calibrated route 30, the cutoff route 30, the hedge route 30, the generous route 44 (it keeps Brannock Deep's
genuine share, 0.646, inside its band, and step 3).

## Build brief

World: Calder Aerial Surveillance Ltd, the contractor that flies the coastguard's oil-pollution surveillance of the Calder
Approaches under contract (an invented sea area off north-east England; it holds the satellite radar subscription, runs
the ship-matching desk and two patrol aircraft, and the contract's tasking rules set each sector's patrol tier; seven sectors: Avon Lane, Brannock Deep, Carrick Inshore, Dunmore Lane, Ellery Bank, Fenwick Shoal, Glasson Outer),
2021-01-01 to 2026-12-31, with core.py's `world()` as the process: radar scenes per sector (two fixed passes at 05:50
and 17:40 on 0.36 times the sector's scene rate of days, commercial scenes at random times, Rayleigh wind at the
sector's mean), monthly transits (seasonal swing 0.12, growth 2.5 per cent a year, the scheme moving 5,160 transits a
year from Carrick Inshore to Dunmore Lane from 1 July 2025), discharges Poisson on transits at the sector's rate,
lifetimes lognormal (median 4 h, log-spread 1.3), the radar's report chance 0.85 per window scene (wind 2.5 to 11
m/s), look-alikes per window scene (2.5 times as many below 4 m/s), the AIS match (own ship 0.55 with its passage the slick's age before the alert, chance ship at the sector's rate with
its passage `plac_off` hours before the search time, twenty shifted-date runs), verification flights (the sector's share, 1.5 to 5 hours after the scene,
oil found 0.95 of the time when the slick is still there), patrols (the sector's rate a week, 08:00 to 16:00, each
seeing a live slick 0.90 of the time, the return leg 1 to 3.5 hours later at 0.90, the tracking log over 48 hours).
Frozen: SEED 37; `SECT`, `MED_L`, `SIG_L`, `A_TRUE`, `P_DET`, `P_SEE`, `WIN`, `L_MIN`, `GROWTH`, `MOVED`, `TSS_H`,
`N_PLAC`, `GAP_MAX`, `QUAD_ROOM`; the golden estimators `fit_life(GS, "lognormal", "eq")`, `share_beyond`, `report_curve`,
`catch_share` and `age_check` (exact integration over births and the law, births weighted by each month's recorded
transits), `ppv(kind="golden")`,
`transits_2027(kind="golden")`, `discharges`; the variant battery (V1, V2, V3 and the six crossed rebuilds); the
routes and the falsification check as coded. The build imports `core.py` and moves none of them.
Files (twelve, three categories):
- `radar_alerts_2021_2026.csv` (the radar service's delivery, one row per alert: alert id, sector, scene id, scene
  time UTC, feature centre, area km2, the service's confidence class A or B drawn independently of oil; about 1,900
  rows): duplicate deliveries after re-processing (about 2 per cent, same alert id), scene times in UTC and local time
  in the 2023 deliveries.
- `radar_scenes_2021_2026.csv` (the scene catalogue: scene id, sector, time, satellite, wind speed at the scene, usable
  for oil yes or no by the handbook's window; about 17,000 rows, the large CSV): satellite names changed in 2024, wind
  missing on 1 per cent with the usable flag filled.
- `ais_matching_runs.csv` (the matching desk's run per alert, the actual date and the twenty shifted dates: alert id,
  shift in days, named ship's MMSI or blank, its passage time (the actual date's from the slick's age, a shifted date's
from core's `plac_off`: search time less `plac_off`); about 39,000 rows, the second large CSV): MMSI with
  leading zeros dropped in one export, passage times to the minute.
- `ais_monthly_transits.csv` (monthly transits per sector and lane code, 2021-01 to 2026-12): lane codes renamed at the
  scheme, three receiver-outage months filled from the neighbouring station and flagged.
- `patrol_flights.csv` (each patrol: date, aircraft, sectors flown, take-off and landing, the time over each sector).
- `slick_tracking_log.csv` (each slick a patrol found: find id, patrol, sector, time found, size class, then one row
  per later window scene within 48 hours and the return leg: gap in hours, source, seen again yes or no): free-text
  observer notes, sizes in km and nautical miles. Never a discharge time, an age, a lifetime or a "last seen" summary.
- `verification_flights.csv` (alert id, flight time, hours since the scene, outcome coded OIL, NIL or "nothing found"
  three ways).
- `radar_service_handbook.pdf` (the service's product description: the wind window 2.5 to 11 m/s, the report chance
  0.85 for a slick present in a usable scene, the delivery format).
- `patrol_policy_2027.docx` (the coastguard contract's 2027 tasking rules issued to the contractor: the tier lines 75 and 150, a discharge counted if its slick is visible an hour or more,
  the calendar year, a genuine discharge is oil from a ship).
- `aircraft_operations_manual.pdf` (the observers' sighting rate in their sector, 9 in 10 in daylight; the return leg
  passes each find again; the 48-hour tracking practice; the matching desk's back-track along the drift to the first
  ship track it meets, with no time limit, the passage time recorded as the track gives it; one background sentence,
  "discharges are made at any hour of the day or night", in the section on why patrols fly by day and the radar by
  night).
- `notice_to_mariners_2025_14.pdf` (the traffic separation scheme in force from 1 July 2025, the inshore lane's
  northbound traffic moved to the Dunmore lane; no traffic figure).
- `sector_register.xlsx` (sector codes, names in two spellings, areas, the base airfield distance).
- Distractors: `aircraft_maintenance_log.csv`, `wave_buoy_hourly.csv`, `fishing_licence_register.csv`.
Never filed: residual life, length bias, inspection paradox, equilibrium law, chance rate, chance match, placebo,
dark ship, attribution rate, sensitivity, any lifetime law or figure, any genuine share, any catch share, any
sector's discharges or tier; no file ranks the sectors; no column scores a sector's discharges; no document describes
how the tracking log samples slicks.
Goldens: `patrol_tiers_2027_by_sector.csv` (sector, expected genuine discharges 2027, tier, the share of its counted
discharges the radar reported, the genuine share of its alerts, its 2027 transits) and `patrol_tiers_2027.xlsx`
(sheet 1 the tiers and figures, then the lifetime fit with the share lasting 12 hours or more, the catch by sector,
the chance rates and the matched share of confirmed oil, the transits fit, the falsification check, the variant
battery and the routes the note lists, from `figures.json`).
Documents: each of the four runs 2 to 4 pages in its genre (handbook, manual, tasking rules, notice), filled with the
genre's own texture (scope, contacts, revision table, procedures, formats, safety, reporting lines), never a new
constant, a method, a figure the golden uses or a sentence on how the tracking log samples slicks.
Supplementary Questions: the six graded figures only (F1 to F6); every sector's catch, genuine share and transits sit
in the golden CSV and workbook ungraded, because a graded per-sector figure where a shortcut lands near its band (Avon
Lane's flag 0.391) leaks partial credit.
Free: texture, the three distractors' content, the documents' genre, people (Peter Blake, Kate Reid, Graham
Thomas from `guard.py names`), aircraft names, the confidence class rates.
Send-back repair (2026-12-11, gates.py --full on ba40500), what the build changes, nothing else moving:
- `results.py` reruns `core.main()` on the pack and refreshes `figures.json`, `effort.json`, the goldens and
  `submission.md`: F1 0.2512 (band 0.2331 to 0.2677), F2 0.2054 (0.1911 to 0.2198), F3 to F6 unchanged; every
  catch, member total and route figure from the new core (Glasson Outer 88.9, Brannock Deep 98.0 on the world).
- `pack.py` writes each shifted-date passage as `w["a_t"][i] + 24.0 * s - float(w["plac_off"][i, c])` (core's own
  stream, `placebo_passage`) in place of `r.uniform(0, 12)`; nothing else in the runs file moves.
- `reader.py` adds `W[k]["plac_off"]`, an (n, 20) array in core's shift order: (alert time + 24 times the shift) less
  the recorded passage time where a ship is named, NaN where none is (core pools `plac_off[plac]`).
- `world.py` (ORG, AGENCY), `docs.py`, `metadata.py` and `writeup.py` carry the contractor (Calder Aerial Surveillance Ltd) for the coastguard
  unit, the tier lines as the contract's tasking rules, the manual's back-track with no time limit and its one
  background sentence on discharge hours; the four documents to 2 to 4 pages (Documents above); no new pin.
- `verify.py` keeps its own quadrature (a 44-minute birth grid lands F2 0.2053, inside the band); the catch convention
  (births even within each month in proportion to its recorded transits) is filed in the pinning list.
- The build removes the 12-hour window from every document, the writeup and the fork table it carries.
Send-back repair 2 (2026-12-11, the determinism judge on 6a4c0b4, NOT_DETERMINISTIC), what the build changes:
- `patrol_policy_2027.docx` section 3 gains two sentences, verbatim: "3.5 A sector's expected genuine discharges for a
  tasking year are its genuine discharges per ship transit over the whole 2021 to 2026 record, taken as one rate for
  the six years, times the ship transits expected in that sector in that year." and "3.6 Where the record supports
  more than one estimate of a figure, the contractor reports the one the whole record supports most tightly." The
  prompt does not change.
- `results.py` reruns `core.main()`: the battery is now 33 rebuilds (18 residual-life laws: lognormal, Weibull,
  log-logistic, gamma, two-exponential mixture and generalised gamma, each on the log to 48, 36 and 24 hours, the
  mixture's slow tail held at 1,000 hours where the cut log cannot refute it); F1's band 0.2039 to 0.2942, F2's 0.178
  to 0.2269, F3 to F6 as before (F5 and F6 move by under 10 transits at the edges); route 6 grows the last twelve months
  by the fitted trend (14,251 and 17,949), not a filed growth.
- The blocks state the falsification check's method as the note's Referee paragraph gives it (the flight's survival
  weighting, the sheets' delay range, chance names at a / (a + (1 - a) c), the shifted-date offset), with observed 9.80,
  golden 9.95, the honest forms 8.86 to 10.91 and the rivals 14.97, 12.82 and 15.43.
- The blocks restate: the 2021 to 2026 average transits file Dunmore Lane weekly (130.0); the largest rebuild moves on
  Glasson Outer are the log-logistic (83.5, 5.4 under) and the mixture's slow tail at 24 hours (98.2, 9.3 over), the
  call unmoved by all 33; route 6 with the fitted growth.
- Supplementary Questions list every sector's share reported, genuine share and 2027 transits in the written answer
  (the judge's Part A table), the rubric grading only F1 to F6; F3 stays Avon Lane by number.
- The alternatives box files the survival-corrected flight route (Avon Lane 0.363, Brannock Deep 0.843, the golden's
  tiers) and why it carries no band (Alternative paths), and rules out the naming rate per sector (Fenwick Shoal 1.26).
- `checks.py` asserts SF16 (3.5's sentence in the policy; the golden's rate per transit is one pooled rate), SF17
  (3.6's sentence; the flight route, carried through, files the golden's call), SF18 (the naming rate
  per sector puts Fenwick Shoal's share above 1), beside SF13 to SF15.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: how long a slick lasts and the share of each sector's discharges the radar reported | hard | S1 | the share of counted slicks lasting 12 hours or more 0.251; Glasson Outer's discharges the radar reported 0.205 | 27.5 |
| Independent step 2: the share of each sector's radar alerts that were genuine oil | hard | S2 | Avon Lane 0.429; Brannock Deep 0.638 | 27.5 |
| Independent step 3: each sector's 2027 transits after the July 2025 scheme | demanding | none | Carrick Inshore 14,190; Dunmore Lane 18,030 | 20 |

Pair test: core.py's lattice: with S2 lost step 1's figures stay 0.251 and 0.205, with S1 lost step 2's stay 0.429
and 0.638, and step 3's 14,190 and 18,030 move with neither; step 1 alone lost files Avon Lane, Brannock Deep and
Glasson Outer radar only and Dunmore Lane weekly; step 2 alone lost files Brannock Deep and Glasson Outer radar only
and Dunmore Lane weekly; both lost file step 1's call.
Combine: each sector's 2027 genuine discharges are its alerts times step 2's genuine share over step 1's catch, per
2021 to 2026 transit, times step 3's 2027 transits; the sector totals (Glasson Outer 88.9, Brannock Deep 98.0) need
two or three steps right and are never graded.
Points shape: shares 27.5, 27.5 and 20 (75 in all), the largest item 13.75; one hard step lost 58, two lost 30, the
reflex route 30.

## Alternative paths

Valid routes: the lognormal residual-life law (golden, 0.251 lasting 12 hours or more, Glasson Outer's catch 0.205);
the Weibull residual-life law (0.259, Glasson Outer 88.9); the log-logistic (0.263, Glasson Outer's catch 0.219,
Glasson Outer 83.5), the gamma (0.272, 86.8), the two-exponential mixture (0.245, 87.5) and the generalised gamma (0.266,
87.9), each within 6 of the best log-likelihood and admitted (the exponential, 22.6 below, and the Erlang-2, 44.8 below,
refused); every form on the log cut at 36 or 24 hours (0.219 to 0.279; the mixture at 24 hours runs flat out along a
slow tail the cut log cannot see, 0.228, catch 0.186, Glasson Outer 98.2); the battery's 33 rebuilds all file the
golden's call, F1's band 0.204 to 0.294 and F2's 0.178 to 0.227 hold them; the catch integrated by any honest
quadrature over births (random birth times, 10,000 or more, or a grid of 3 hours or finer: 0.184 to 0.208); the age at first report of confirmed, ship-named alerts fitted through the scene schedule (a third estimator
of the same law, its prediction 9.95 h on the 9.80 h observed); the finds per patrol carried through the residual-life law's density of remaining life at one hour (each sector's
counted discharges without the radar: Glasson Outer 91.4, the golden's call); the genuine share with the chance rate from any half
of the twenty shifted-date runs (Brannock Deep 0.629 to 0.648); the 2027 transits from monthly dummies, from the months
since the scheme alone, or the last twelve months carried with a year of the fitted trend's growth (14,251 and
17,949; inside 13,760 to 14,620 and 17,460 to 18,570).
Filed but not graded: the verification flights' share corrected for slicks gone before the flight (Avon Lane 0.363,
Brannock Deep 0.843, Glasson Outer 0.878, the golden's tiers) rests on the verified alerts alone (Avon Lane 79 flights
and 19 confirmations, raw share 0.241 with a standard error of 0.048; Brannock Deep 18 and 10, 0.556 and 0.117), needs a
find rate at night the pack does not file (199 of 313 flights outside 08:00 to 16:00; the manual's 0.90 is for
daylight) and needs step 1's remaining life after the first report, so it is not as tight as the whole record supports
(tasking rules 3.6) and cannot carry a band of 3 per cent; the matching run netted for chance uses every alert. A
naming rate of genuine slicks per sector in place of one for the record is ruled out: Fenwick Shoal's genuine share
comes out 1.26 (1 named of 5 confirmed), and one rate is not rejected (chi-square 8.76 on 6 df, p 0.19).
Wrong approaches: the re-sightings read as lifetimes (an interval-censored lognormal or Weibull lifetime, 0.433 or
0.495 lasting 12 hours or more, Glasson Outer's catch 0.322), which files Avon Lane, Brannock Deep and Glasson Outer
radar only, ruled out by the patrol flight log (each find is a slick alive at the patrol's pass) and the falsification
check (it predicts 15.0 h for an observed 9.8 h); the probable-oil flag as the genuine share (Brannock Deep 0.417,
Avon Lane 0.391), which files Brannock Deep and Glasson Outer radar only, ruled out by the confirmed oil with no named
ship (39 per cent of the 131 confirmed slicks) and by the shifted-date runs; the 2021 to 2026 average transits (Carrick
Inshore 17,061, Dunmore Lane 12,593), which files Dunmore Lane weekly (130.0), ruled out by the notice's scheme; a
trend in the rate per transit or a recent window (Glasson Outer 73.4 under the log-logistic, Avon Lane 60.7 on 2025 and
2026), ruled out by tasking rules 3.5 (one rate for the six years).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | the residual-life law of the found slicks fitted to the tracking log and inverted to the lifetime of counted slicks (lognormal 1.574, 1.215) | modeling | the tracking log, the flight log, the manual's sighting rate and the handbook's report chance | the variant battery's laws | method shortcut: fits the re-sightings as lifetimes, so slicks come out twice as long | - | Step 1 working |
| R2 | the share of counted slicks lasting 12 hours or more 0.251; Glasson Outer's discharges the radar reported 0.205 | missingness-measurement | R1 and each sector's scene catalogue, wind window and monthly transits | 0.204 to 0.294; 0.178 to 0.227 | unfinished chain: carries the lifetime fit through without asking which slicks a patrol finds (0.433; 0.322) | R1 | Independent step 1 result |
| R3 | each sector's chance rate from the twenty shifted-date runs and the matched share of confirmed oil netted for chance (0.566) | decomposition-attribution | the matching runs and the verification sheets | the half-run rebuilds | stopped at the first story: a named ship means oil, no ship means a look-alike | - | Step 2 working |
| R4 | the genuine share of Avon Lane's alerts 0.429 and Brannock Deep's 0.638 | validation | R3 and each sector's alerts | 0.416 to 0.442; 0.619 to 0.658 | dismissed own evidence: the flights' oil with no named ship set aside (0.391; 0.417) | R3 | Independent step 2 result |
| R5 | the 2027 transits of Carrick Inshore 14,190 and Dunmore Lane 18,030 | forecasting | the monthly counts and the notice's scheme date | 13,770 to 14,620; 17,460 to 18,570 | narrow look at broad data: the 2021 to 2026 average across the scheme (17,061; 12,593) | - | Independent step 3 result |
| R6 | each sector's 2027 genuine discharges and tier: Dunmore Lane and Ellery Bank daily, Avon Lane, Brannock Deep and Glasson Outer weekly, Carrick Inshore and Fenwick Shoal radar only | synthesis | the policy's lines, the count definition and R2, R4, R5 | the battery holds the call | self-confirming check: the reflex figures checked against the raw alert counts, which they track | R2, R4, R5 | Recommendation |

Carry-forward: R2's two figures belong to step 1 and move with S1 only; R4's to step 2 and move with S2 only; R5's to
step 3 and move with no stump; R6 is the call (15) and the sector totals are a Combine, never graded.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 residual-life law | Missed | Missed | Right |
| R2 step 1 figures | Missed | Missed | Right |
| R3 chance rate and matched share | Missed | Right | Right |
| R4 step 2 figures | Missed | Missed | Right |
| R5 step 3 transits | Right | Right | Right |
| R6 tiers | Missed | Missed | Right |
| Roughly | 1 of 6 | 2 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (architecture 3's effort.json is stale; the
build writes architecture 4's)
Largest single hint: "a patrol finds the slicks that last, and the tracking log times only what is left of each";
rescues 2 of 6 results (R1, R2) and leaves the call wrong (S1 fixed alone on the reflex route earns 58)
Pair estimate: 30 on the v6 rubric (45 or under): the careful but hurried pass loses steps 1 and 2 and the call

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | a discharge | every discharge; a slick visible an hour or more | an hour or more | the prompt and `patrol_policy_2027.docx` |
| SF2 | genuine | any oil; oil from a ship; confirmed oil | oil from a ship, confirmed or not | `patrol_policy_2027.docx` |
| SF3 | the year | 2027 calendar; the next twelve months; the patrol season | calendar 2027 | the prompt and the policy |
| SF4 | the tier at a line | 75 in the lower or upper tier | 75 to 150 weekly, over 150 daily, under 75 radar only | the prompt |
| SF5 | transits | ships through a sector, each direction; port calls | ships through a sector, each direction, as `ais_monthly_transits.csv` counts them | the AIS file's lane definition |
| SF6 | the radar's usable wind | the handbook's 2.5 to 11 m/s; any wind | 2.5 to 11 m/s | `radar_service_handbook.pdf` |
| SF7 | the report chance per usable scene | 0.85; 1 | 0.85 | `radar_service_handbook.pdf` |
| SF8 | the aircraft's sighting rate | 0.90; 1 | 0.90 | `aircraft_operations_manual.pdf` |
| SF9 | the lifetime law | lognormal, Weibull, log-logistic, gamma, two-exponential mixture, generalised gamma; the log to 48, 36 or 24 hours | lognormal on 48 hours | same call (V1, 18 laws; the bands hold them) |
| SF10 | the chance rate's shifted dates | all twenty runs; any half | all twenty | same call (V2) |
| SF11 | the 2027 transit model | harmonic or dummy season, post-scheme months, last twelve months | harmonic season, trend and the scheme's step | same call (V3) |
| SF12 | the record window | 2021 to 2026; since the scheme | 2021 to 2026 for discharges per transit | same call (the rate per transit does not move at the scheme) |
| SF13 | the matching run's reach | a 12-hour or 24-hour window; the back-track along the drift with no limit | no limit, the passage time as recorded; the chance ships' offsets measured from the shifted-date runs (mean 6.09 h) | `aircraft_operations_manual.pdf` (the back-track has no time limit) and the data (153 of 657 own-ship passages fall more than 12 hours before their alert, up to 119 hours) |
| SF14 | when discharges happen | at any hour, in proportion to traffic; by day; at the month's mean | any hour, evenly within each month in proportion to its recorded transits (calendar or equal months move a catch by 0.00004) | `aircraft_operations_manual.pdf` ("discharges are made at any hour of the day or night") and `ais_monthly_transits.csv`; the transit weighting moves a catch by 0.002 to 0.004, inside F2's band |
| SF15 | the catch's integration over births | exact breakpoints; random birth times; a birth grid | any honest quadrature: exact, 10,000 random births or more (0.202 to 0.208), a grid of 3 hours or finer (0.184 to 0.208), all inside 0.178 to 0.227 | same call (F2's band holds them); a fixed-hour grid of 6 hours or coarser locks onto the fixed passes' 12-hour rhythm (Glasson Outer 0.13 to 0.16) and is a numerical error against the manual's "any hour", not a reading |
| SF16 | the basis of a year's expectation | one rate per ship transit over 2021 to 2026; a trend in the rate; a recent window | one rate per transit for the six years, times the year's expected transits | `patrol_policy_2027.docx` 3.5 (the world's rate per transit is stationary; the apparent decline on alerts is look-alikes, which follow scenes, not transits) |
| SF17 | which estimate where several are valid | the matching run on every alert netted for chance; the verification flights corrected for survival; a cut log | the estimate the whole record supports most tightly | `patrol_policy_2027.docx` 3.6 |
| SF18 | the naming rate of genuine slicks | one for the record; one per sector | one for the record (0.566) | data: per sector it breaks a share (Fenwick Shoal 1.26) and one rate is not rejected (p 0.19); and 3.6 |
| SF19 | the estimate of each sector's genuine share under 3.6 | the matching run netted for chance; the matching runs and flights fitted together; the flights alone | the matching run (F3 and F4 bands hold the joint fit) | same call: the joint fit gives Brannock Deep 0.677 to 0.680 and Avon Lane 0.427 to 0.429 across the 18 laws, the golden's tiers; F4's band widened to 0.619 to 0.701 and F3's to 0.413 to 0.442 (the joint range with the 3% floor); the flights alone spread twice the matching run (seed 1, 200 draws) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| the tier lines | 75 and 150 | `patrol_policy_2027.docx`, the tier table, and the prompt |
| the counted discharge | a slick visible 1 hour or more | `patrol_policy_2027.docx`, the definitions |
| the radar's usable wind | 2.5 to 11 m/s | `radar_service_handbook.pdf`, the detection section, and `radar_scenes_2021_2026.csv`'s usable flag |
| the radar's report chance | 0.85 | `radar_service_handbook.pdf`, the detection section |
| the aircraft's sighting rate | 0.90 | `aircraft_operations_manual.pdf`, observer procedures |
| the chance-ship passage offset | 6.09 h on average | measured: `ais_matching_runs.csv`'s shifted-date rows (search time less passage time); no window is filed |
| when discharges happen | at any hour, evenly within each month in proportion to its transits | `aircraft_operations_manual.pdf`, background ("discharges are made at any hour of the day or night") and `ais_monthly_transits.csv` |
| the scheme date | 1 July 2025 | `notice_to_mariners_2025_14.pdf` |
| the lifetime law | lognormal (1.574, 1.215) | the residual-life family (six forms, three windows), spread 0.219 to 0.279 lasting 12 hours or more |
| the basis of a year's expectation | one rate per ship transit over 2021 to 2026, times the year's expected transits | `patrol_policy_2027.docx` 3.5 |
| how an estimate is chosen | the one the whole record supports most tightly | `patrol_policy_2027.docx` 3.6 |
| the chance rates and matched share | per sector; 0.566 | the shifted-date half-run family, spread 0.629 to 0.648 on Brannock Deep |

Variant battery: 33 variants of every modelled transport (18 residual-life laws: six forms on the log to 48, 36 and 24
hours; six shifted-date half runs; four transit models; six crossed rebuilds), all filing one answer

## Leak review

Rulings on `leak_check_report.md`'s REVIEW lines (2026-12-11):
- `aircraft_operations_manual.pdf` and `notice_to_mariners_2025_14.pdf` share 3 of 25 stump terms (report, record,
  approach; report, traffic, approach): ordinary words of the genre, and "approach" is the sea area's own name (the
  Calder Approaches). Neither names a move: the manual says how observers sight and how the desk back-tracks, never how
  the tracking log samples slicks, never an age, a lifetime or a residual; the notice gives the scheme and its date and
  no traffic figure. The swept term list is stale (district, carran from architectures 2 and 3); the build reruns
  `leak.py` once the documents are rewritten. Cleared.
- `patrol_flights.csv` and `slick_tracking_log.csv` name the sectors beside times: process records, one row per flight
  or per find, ranking nothing on the 2027 question. The flights' weekly rate follows the old tasking by traffic (Avon
  Lane and Carrick Inshore 3.5, Dunmore Lane and Ellery Bank 3.0, the rest 2.5), which orders the sectors neither as the
  golden nor as any shortcut. The finds per patrol are evidence a solver may use: carried through the residual-life law
  (f_eq(1), the density of remaining life at one hour) they give each sector's counted discharges directly, a valid
  route that needs S1 and files the golden's call (Glasson Outer 91.4, Avon Lane 119.4, Brannock Deep 122.2, Carrick
  Inshore 46.6, Dunmore Lane 204.5, Ellery Bank 442.9, Fenwick Shoal 23.6), while the re-sightings read as lifetimes
  put it at S1's lost call (Glasson Outer 37.7, Avon Lane 49.3, Brannock Deep 50.4, Dunmore Lane 84.4). No column
  scores a sector's discharges. Cleared, and the route is filed under Alternative paths.

## Tried and rejected


- A call that names the k worst workshops: died because a top-k has no line to hold a margin against and the direct route got the order right.
- An aviation rotables setting (line-replaceable units across airframes): died on realism of the refit rule and on a published reliability method that covers it.
- A per-fitment mixture estimator with no state carried between fitments: biased on D and C; replaced by two chains fitted by forward-backward.
- The wear clock (hours since full rebuild, not since the job) as a stump: a closed card and a reflex once the workscope column is read; kept as a hazard term.
- A worn-rod reseal term and the overload term as stumps: mechanisms the rows carry, modelled on sight; one is dropped, one is a supporting term.
- Rod wear as a graded member with its own line: worth under three times the family's spread.
- A break-even line for each remedy: unpinned without filed costs, and filing them made the call a rule.
- Defects arising in service and not at changeouts: the states were not identified from the order of returns.
- The struts and positions to act on as 2027 flows, and as the two stumps' components: the prompt had to name both mechanisms to ask for them.
- A half fit on alternate quarters, and half fits on a sub-record: biased by cutting the chains; replaced by weights on the estimating equations with the states tracked over the whole record.
- A shipped write-up of mounting repairs: a validation handle for S2.
- Truck-side defects with no refit rule: a by-site average share landed the call, so S2 was a catch; the refit rule, stated in the standard, makes exposure follow the state.
- Pearson cell tests for nested poolings: admitted poolings that are false in the world; replaced by likelihood-ratio tests.
- A fixed pseudo-hours shrinkage: a constant only core.py knew; replaced by a method-of-moments pull.
- The pull list as a count over one half (7 to 20 struts) and the truck-side count as separate asks: two single-stump figures whose asking sentences named the mechanisms; replaced by one count per pit of positions carrying either condition.
- Defect sums by workshop as asks: replaced by claim counts on the agreement's more-likely-than-not test.
- Lines at 5 and 12, 5 and 13, 6 and 13, 7 and 14, and A's dial at 0.040: a member inside 8 per cent of a line under the freest rebuild on some seed.
- The exchange refit falling back to resealed units before a purchase: the repeat-return check no longer separated the frailty model from the golden (164 against 64 on seed 11).
- New struts bought with no core returned: about 1,900 idle units piled up in the stores over six years; replaced by the exchange arrangement against cores.
- One year-end figure for the fleet: the cut-off route priced 52 to 59 on seven of eight seeds; split by pit.
- Seeds 11, 12, 15 and 17 as the shipped seed of the first cut: a corelib row failed on each.
- The first cut's classes (lines at 7 and 16, A at 2.3 under the lower line, B at 24.2 over the upper, D at 11.3 between): A's band ran from 0.3 to 6.9, most of its class, so every route that took A under its line earned its component, and the cut at the warranty window landed both components (47 on the house rubric, 56 on v4). Replaced by A, B and D in the middle band, a line each side.
- A truck-side defect that takes a strut off slowly: the cut-off family crossed A's earned range at some setting between 500 and 2,000 hours; with a mean of 150 hours A reads under 7 at every setting.
- A strut defect that takes a strut off slowly, with a larger onset chance: one stump as a chance with no memory landed D and earned 94; and the first-order repeat check was matched by the plain fit (57.5 against 51.5), because exchange units and new struts sit only on positions that just lost one. The defect now fails a strut in about 300 hours on average and the check counts two early returns in a row.
- B as a very bad workshop (about 40 per 100, in step-in): the strut defect's chances free by workshop were supported at 5 per cent and moved B to 34.6, the freest rebuilds to 21 to 26. B sits near 20, and no workshop is in step-in.
- A rule that a strut is resealed only after it ran 2,000, 3,000 or 4,000 hours: D's golden moved by 4 either way from seed to seed and by 4 to 6 with S2 lost, so the components were no longer independent.
- A higher early-failure rate for new struts (0.08 and 0.15), to break the comparison with new struts: C's figure collapsed with S2 lost and D's fit drifted (14.5 against a truth of 21.3).
- The rebuild interval lengthened to 13,000 hours in 2024: enough reseals followed long fitments that the cut at 1,500 and 2,000 hours read D inside its earned range; 9,000.
- Lines at 7 and 34: the comparison with new struts filed the golden's call. Lines at 16.5 and 30: a member inside 8 per cent of a line under an admitted rebuild on 5 of 8 seeds. Lines at 13 and 32, 12.5 and 32 and 12 and 32: the hedge at 75 per cent filed the golden's call (C at 11.7 to 12.3 under the line). At 11 and 32 the hedge reads C 0.7 over the lower line and the cut at 2,000 hours reads D 0.8 under it.
- C at 5 and at 7 per 100, to lift the hedge's C clear of the lower line: the hedge moved by 0.6; at 7 the dearest halfway route earned 61 and D's golden fell to 18.2 against a truth of 22.5.
- The comparison with new struts taken on each side of the position's history: 13 new struts follow anything but an early return, so it is the same figure.
- A, B and D at about 27.5 per 100 with lines at 18 and 38, to put the cut at 2,000 hours and the hedge well clear of the lower line: on four seeds the dearest halfway route earned 56 to 66, D's golden fell 5 to 6 under the truth on two, S1's one-step fix filed the golden's call on three and an admitted rebuild came within 1 per cent of a line on seed 14.
- Seeds 13, 15 and 18 as the shipped seed: a corelib row fails on each (see Seed sweep).
- Architecture 1, the strut workshops' workmanship returns (a standing defect on the serial and one on the truck position, fitted together; a banded call at 11 and 32 returns per 100 jobs), spent at design after two cuts and never built: the first cut's band for A covered most of its class, so every route that took A under its line earned its component; the second held every corelib row on 5 of 8 seeds only, the halfway average-share routes earned 60 on three seeds and the lower line sat between two shortcuts' figures on the shipped seed.
- Architecture 2's first worlds at about half the present fleet (v4 to v21, about 300 aids): the bands, set by the fit's own uncertainty, were wide enough that the best simple estimator (a constant report chance per district with the record's battery-save level) earned over 50 on some seeds; the counts were doubled to 624 aids.
- A falsification slice on the South depot's lanterns alone (29 nights on seed 12): too few nights to separate the golden pair from one pair for the fleet; replaced by both depots' drop ratios on the slice from 12.30 to 12.44 V since a dawn under 12.20 V.
- The North depot at 11.85 and 11.95 V, and at 11.95 and 12.30 V: the first is a restore inside 0.10 V of the setting, which the datasheet's controller refuses; the second landed C2 under the maker's pair on two seeds.
- A seeded variant of the outage rate (vO1): C1's truth fell outside its band on seed 11.
- A degradation term in the panel yield (PDEG) and a traffic-dependent repair wait (TRV): each widened the bands more than it moved any shortcut.
- A traffic note in the 2027-28 inspection plan: it said out loud that the report chance follows traffic; dropped.
- An S1 check of the inspections' finds against the fitted report race: 16 finds against 11.6 under the golden and 10.3 under the reflex dating, so it separated nothing.
- Battery-save settings drawn without the controller's range (some lanterns at 12.36 or 11.71 V): a lantern the datasheet says cannot be set there; the draws are clipped to the adjustable range.
- A restore at 12.75 V for the South depot (12.25 and 12.75): a battery at rest seldom passes 12.70, so those lanterns never left battery-save and C2's truth ran to 12,340 hours.
- The South depot's pair raised (12.25 and 12.60, 12.30 and 12.60): the top of the adjustable range no longer overshot C2, and dawn volts under 12.30 V landed it.
- A traffic step in Inner Basin (vG1, vG4, vG5): Inner Basin rose into the top two and broke the call.
- One pair per district in place of one per depot (vP1, vP2): every district's S2 spread grew, the bands widened and the maker's pair and the pooled pair earned 54 to 60.
- Heavier traffic steps with no other change (vS1 to vS4, vT2), and the forward year's rounds made seasonal (vF): the constant report chance per district and the prevalence route still earned 54 to 66 on some seeds, and the seasonal rounds widened the bands so the S2 halfway routes rose to 54 to 60.
- The ferry withdrawn later, in 2025 (vM3): the constant report chance fell to 43 to 54, but C1's truth fell outside its band on seed 12 and the pooled pair earned 60 on seed 14.
- The bands narrowed by leaving the interval ends uncrossed with the conventions: 10 to 20 per cent narrower only, since the ends carry the width.
- Every count of the fleet doubled (vN2, 1,248 aids): the S1 halfway routes fell to 43 to 54, but the core ran 140 seconds, C2's truth fell outside its band on seed 12 and the call's nearest approach fell to 0.03 points on two seeds.
- The unmonitored lights doubled in the five districts whose traffic moved (vN3): the S1 halfway routes fell to 43 to 54, but the maker's pair and the pooled pair rose to 54 to 60, because the extra unmonitored lights thinned the South depot's lanterns' share in Southern Reach and Outer Banks.
- The unmonitored lights doubled in North Arm, Kelp Bay and Marina Approach only (vN4): the S2 halfway routes held at 48, but the constant report chance per district earned 54 on three seeds, landing Marina Approach, where traffic is heavy enough that a report comes within a few nights at any level.
- Outer Banks' traffic thinned to 2.5 passages a night as well as Marina Approach's (vN6): Outer Banks' band widened with its share of S1 and the constant report chance per district rose to 54 to 60.
- East Passage on the withdrawn ferry's route (vN7): its unmonitored lights carried it into the top two with LIT counted lit, so S2 no longer opened it.
- Southern Reach and Outer Banks doubled whole on top of that (vN8): the prevalence route fell to 48, but the Swanwick depot's low lanterns became the majority, so one fitted pair for the fleet snapped to its pair and earned 70 on seed 14, and Marina Approach's truth fell outside its band on seed 15.
- Outer Banks on the withdrawn ferry's route as well (vN9), and Marina Approach's summer swing damped on top (vN10): the constant report chance per district fell to 48 on two of three seeds, but the prevalence route held at 54, and one fitted pair for the fleet rose to 60 to 70 on seed 14 because the Swanwick depot's low lanterns became the majority again.
- The ferry withdrawn in May 2025 on the present fleet (vN12) and on the vN11 fleet (vN13): one season of the new traffic left the projection short (the golden's C1 45,946 hours against a truth of 53,110 on seed 13), the constant report chance per district and the prevalence route rose to 60, and Marina Approach's truth fell outside its band on seed 15.
- Leisure growth in Inner Basin's traffic (vN14): the constant report chance per district or the prevalence route still earned 54 to 60 on each of seeds 13, 15 and 17, and Marina Approach's truth fell outside its band on seed 15.
- Architecture 2 as it stood on 2026-12-07 (two critical components and a district ask whose figures moved with both stumps): failed the spec of 2026-12-07, because a figure graded across two steps is follow-through credit and the district Combine was itself graded; the same world was brought to three independent steps, each owning its own figures, the Combine ungraded.
- A third hard step from the world as it stood (the repair waits lengthening in winter, buoys dragged off station, the firmware batch's swapped columns, the receiver gaps in the traffic file): none reached a stump; each was either earned on sight, worth under three times its family's spread, or a hygiene move, so step 3 is the demanding works-plan count and the build is level 4.
- The north depot's pair moved to 12.00 and 12.30 V to give S2 a second open member: Inner Basin rose to 1.43 over East Passage and one pooled pair for the fleet snapped to the north depot's, so S2 opened nothing; the maker's pair kept.
- Step 1's year just ended graded on the realised dark hours: too noisy to band (Inner Basin's realised hours sat 164 per cent above its expectation on one seed), so it is graded on the expected hours at the fitted rates, including the spells unseen at the record's end.
- The per-district figures graded one criterion per district: priced the calibrated route at 45 and the rigorous at 44, at the edge of the gate, because a lost stump leaves most districts inside; each step's set is graded as at least 7 of its 9 districts inside their bands.
- Step 1 as S1 (each unmonitored outage dated from the report or the find, the report race fitted on the logged traffic): died on the duplicate guard on 2026-12-08, `ban.strategy` informative_censoring against ag_task12 v3, the live card registered immediately before task33; a relabel was refused, so the stump goes, not the label.
- Lens fouling between inspection rounds as step 1's replacement (each round reads the lantern before cleaning it, so the record holds every lens at its dirtiest and the hours below the nominal range are rebuilt from the fouling path between cleanings): prototyped on seed 12 and died; a saturating path fitted on each district's own readings landed every district on the golden (North Arm 517,394 hours against 517,394, Kelp Bay 263,904 against 263,904), so the most rigorous standard route earns it and naming the readings' timing leaves only routine work (a catch), and it shares with step 2 the reading that a light below its nominal range is unavailable.
- Primary-pack exhaustion, buoys dragged off station (tracked through the AIS-fitted buoys), self-clearing autonomy spells on unmonitored solar lights, the depots' spare-lantern pool and slippage on the works programme, each judged on paper as step 1's replacement: the first three are dated from a report or a find again (S1 under another name); the spare pool needs step 3's outage count (fails the pair test) and slippage sits in Outer Banks alone.
- The solar record as the station's seasonal mean times a lognormal day factor: died at the build on 2026-12-08, because it passed the top-of-atmosphere irradiation at 42.1 S in every month (the 99th percentile above it in all twelve, December up to 20.65 kWh per m2 against 12.34), which a solar-literate reader takes for a generated file or cleans, moving step 2; replaced by the top-of-atmosphere irradiation times a clearness index bounded at 0.77 with the same seasonal means and day-to-day persistence.
- The determinism judge's pass 1 (2026-12-08, DETERMINISTIC with SOLUTION_WRONG, FIX_NOW), repaired in the core: step 1's bands left out the general-traffic report chance fitted within each district (likelihood ratio 3.54 on 8 df, never refused), now admitted to the battery and the bands; step 2 counted a FAULT night's battery-save hours on top of the fault's logged hours (Inner Basin 43.2 and Marina Approach 28.7 hours over in the year just ended), now counted once, in 2027-28 by each lantern's expected fault share and in the truth night by night; the judge's replay without the save hours before a disconnect (9 to 14 per cent low in Inner Basin, Marina Approach and Kelp Bay) is refused by MS-04 3.1; its Main Channel of 1,026 is the log-drop capacity, refused by its residuals, not the pair (the LIT-only pair moves two lanterns and is admitted); the median-ratio yield admitted, one yield per watt and the outcome-selected yield refused by their printed tests; a hindcast of 2026-27 used as a pin, dropped (the golden's own charge model misses it by 8 to 17 per cent in five districts). The nearest approach fell from 0.239 to 0.140 points.
- Step 1 as a hard step on the report race (the interval-censored outage fit with a per-passage report chance by class on the nightly AIS): run 1 made it at full strength, 9 of 9 districts in band on both figures (R124), so the call fell on step 2 alone.
- Step 1 deepened by each light's own sighting share (2026-12-10, after run 1; the unit axis: the nightly passages are counted per district, a light off the track sees few of them, and only a per-light frailty on the report chance with each light's posterior carried forward recovers it): prototyped on seed 12 and died on the call. With 30 per cent of lights off the track (sighting share 0.015 to 0.05, the rest 0.7 to 1.0) the joint race of R124 errs both ways on the Combine (truth less R124: Kelp Bay +1.07, Harbour Entrance +0.17, Outer Banks +0.17; North Arm -0.98, East Passage -0.56, Southern Reach -0.35, Inner Basin -0.24 points), but the truth's top two and R124's are the same (North Arm and Kelp Bay, Kelp Bay 2.61 against East Passage 2.58 under R124), and S2 lost leaves Kelp Bay at 2.99, so neither stump opens a member. With the share set by district (East Passage half off the track) R124 reads East Passage 1.72 against a truth of 3.02, but one report chance per district (likelihood ratio 52.9 on 8 df, a stratification a careful run fits) reads 3.47 and files the truth's call, and S2 lost leaves East Passage second at 1.80.
- The ferry as a regular reporter (2026-12-10; a report chance per general passage that fell when the ferry went in May 2024): on paper only. It lowers only the three ferry districts under R124, so its member is Kelp Bay or Southern Reach entering the second slot (+1.48 and +1.06 points needed, their unmonitored hours 1.7 and 1.5 times R124's), the slot S2 already opens; once named its remedy is the fit window cut at the withdrawal, a filter, so a catch.
- Step 3 made hard (2026-12-10): a wear-out hazard on battery or lantern age from the register's dates is the runs' reflex (R116, R118, R121, R123); the works programme's 18 buoys chosen on their own outages (regression to the mean, L13 and L14) moves Outer Banks alone by 0.46 points at most, a district 1.8 points from the line, and sits only in the works district.
- Any second hard step under the top-two call (2026-12-10): North Arm stands at +3.71 points, 6.64 of its 6.71 per cent unmonitored hours that R124 lands (run 1: +3.87), so only the second slot is contested; S2 lost can only lower East Passage, and a stump whose shortcut also lowers the slot's holder opens East Passage again (corelib's row `open members opened by different stumps` needs two). A second member opens only where a stump's shortcut raises a rival over East Passage: Main Channel's unmonitored hours 1.67 times the golden's (+0.32 points), Harbour Entrance's 2.2 times, Inner Basin's 1.6 times; the largest overstatement on a rival in the prototypes is Inner Basin +0.34 and Southern Reach +0.36 points. Architecture 2 holds one hard step the runs miss (S2), so the call falls on one step.
- Step 3's district counts banded on the count family alone (2026-12-08 to 12-10): run 1's rates sat inside their bands (beacon 0.4818, buoy 0.6781) and 4 of its 9 district counts outside (Marina Approach 87.2 against 77.7 to 86.8); the counts' bands now hold the counts at the corners of the rates' bands and are graded on eight of nine, so run 1's counts land 9 of 9 and the fault log's yearly count 7 of 9 misses.
- Architecture 2, the Corran Harbour lantern retrofit (unmonitored outages dated by a joint interval-censored fit with a per-passage report chance; battery-save logged LIT), spent 2026-12-10 at the author's word: platform run 1 made step 1 (now reflex R124) and missed only step 2, so the call fell on one hard step, and the redesign pass found no second hard step under the top-two call; re-rooted to architecture 3.
- Architecture 3 candidates screened on paper (2026-12-10): airport noise monitors (a recording-algorithm inversion; the event-detection rule once read is executed), low-cost particulate sensors (the humidity growth curve is a reflex fit), nitrogen dioxide diffusion tubes under local air-quality management (the bias-adjustment chain is filed in the field's guidance, so the whole chain is one reflex), river nutrient loads, groundwater triggers, a radar rain relation, a seismic traffic light and bathing-water classification: each either a filed textbook chain or a single correction.
- A coastal step on skew surge against non-tidal residual (2026-12-10): a definitional fork; pinning the term hands the method over and leaving it open is a second defensible answer.
- The river step as record extension by MOVE.1 alone (2026-12-10): one factor from the both-observed cases, a catch once named; kept only with the tributary floods the upstream gauge never sees, at their own rate and size.
- The first architecture 3 core (2026-12-10): a channel deepened in yearly steps to 11.0 m with a 2027 plan to 11.6 m read past the record, the office's constants from 2006 to 2024: the depth relation's form (linear, log, quadratic) moved Carran by 1.0 alert, S1 alone flipped Brackley Quay (8.52 to 5.27) and the generous route filed the golden's call (every miss below the line). Replaced by a dredge to 11.5 m in 2023, silting since and the 2027 maintenance dredge back inside the record's range, and Dunlin Bay inside the dredged reach so the design depth lifts it over the line.
- The field checks three times a year from installation (2026-12-10): a per-gauge constant loss fitted to all checks landed the 2027 count (Carran 5.66 against 5.71), so S3 was a catch; the checks now start with the 2022 contract and the checks' average loss held for the record over-reads (Carran 6.81).
- Field checks from 2025 only (2026-12-10): the wear's form (straight against compounding) moved Carran and Elmsford by 0.5 alerts with nothing in two years of checks to choose; five years from 2022 refuse the compounding form by misfit (7.1 and 11.3 times).
- Brackley Quay's direct and calibrated routes landing the call (2026-12-10): with six town years from 2021 and a mild dry spell the town gauge's own count (4.50) exceeded the golden; the gauges now start in 2019 in a drier spell (rate x0.62) and Glenarrow's bucket was renewed in 2020, so the calibrated loss (0.00195) under-corrects the old gauges.
- The tips shipped as whole tips counted by the minute (2026-12-10, the first cut): the per-minute inversion is convex, so a whole 0.2 mm tip inverted as a one-minute burst over-corrects (Glenarrow's referee 2065.9 against 2053.8 on the world's own storms, the golden beaten by the hour-total route on the pack); the loggers now ship tip times and the minutes are rebuilt by spreading each tip over the interval since the previous one (2053.0).
- A compounding wear fitted free as a battery member (2026-12-10): it fits the checks only by putting a new bucket's loss at 2.6 to 2.8 times the manual's figure (13 standard errors), and it widened F5's band to 6.17 (and F6's to 5.39 on the pack) so the hour-total route landed inside; refused by printed test, F5's band is 5.55 to 5.90 and F6's 4.59 to 4.93.
- The coastal golden on the world's exact high-water pattern (2026-12-11, finding 1): no shipped file holds it; a
  solver's own harmonic fit put Brackley Quay and Carran at 4.95 and 4.99 against floors of 5.01 and 5.09. Fitted from
  the record with the office's predictions for 2027, the tables printed to 0.1 m moved Dunlin Bay 13 per cent by
  rounding alone, and every fit sat 0.0014 low in spring-neap ratio (the mean surge absorbed into the amplitude) and
  3 per cent low in 2027 (the M2 nodal factor on the diurnal term the world left unmodulated): the battery's spread
  reached 0.88 at Brackley Quay and 0.67 at Carran and the pairs room failed. Fixed in the world (the centimetre, the
  mean surge in the MSL, the nodal factor on the whole pattern), spreads 0.555 and 0.326.
- Believable bucket losses under profile pairs (2026-12-11, finding 2): new-bucket loss 0.0003 per mm/h and wear 0.000045
  to 0.00008 a year (24 mm per 100 tips at 150 mm/h at worst) left S3's worth at 0.51 (Carran) on the present storms;
  convective bursts (median peak 85 to 115 mm/h, e-folding 2.5 to 9 minutes) raised it to 0.81 and 0.82 while the
  empirical-tail form moved Carran 0.61, so the pairs room, the generous route (held loss inside F5, 60) and the
  rigorous and direct routes at Carran (8.33, 8.05) and Elmsford (8.13, 8.13) failed; with twice the storms 1.2 to 1.4,
  and more uniform storms broke the exponential tail (golden 8.08 against the record's 4.40). Profile each (S1 on
  Carran, S2 and S3 on Elmsford) left S3 2.8 times Elmsford's spread and its over side filing the golden's call.
- Step 3 re-drawn on fixed clock-hour totals carried to the policy's sliding 60 minutes (2026-12-11, the author's
  rebuild of step 3): prototyped with frontal rain and embedded coastal bursts, hourly totals at the towns and minute
  data at Glenarrow. The towns' heavy-storm ratio of the 60-minute to the clock-hour maximum came out 1.10 to 1.14,
  the textbook constant is 1.13 and Glenarrow's calibrated ratio 1.07 to 1.11, so the textbook landed Carran within
  1 per cent (5.53 against 5.50) and the calibrated ratio within 6 per cent (5.22). A gap needs 25 to 50 mm/h bursts
  carrying the alert storms, with thresholds near 15 mm at five storms a year, beyond the west of Scotland's climate.
  Any minute-resolution record (the towns' own tips summed to clock hours, or a second site) is the overlap a run
  calibrates on sight.
- Wind-driven undercatch at exposed town gauges (2026-12-11, screened on paper): the only believable mechanism of
  the needed size (10 to 20 per cent of frontal rain in gales). Its correction is a catch ratio on wind, fitted on
  sight from any pit-gauge pairs (the obvious covariate) or executed from a published transfer function, so it is a
  reflex either way.
- Informative gauge outages (2026-12-11, screened on paper): rain lost while a gauge is down in the storms that
  matter. This is R124's class (interval-censored outages with a report chance), modelled on sight once the outage
  log ships.
- What the frozen steps leave to step 3 (2026-12-11, arithmetic): under profile pairs only Brackley Quay carries both
  S1 and S2, so a second open member must be Carran (S1 with S3) or Elmsford (S2 with S3).
  - Carran's frozen coastal count (5.55, S1 lost 3.19) needs a surface-water count of 4.81 plus twice the family's
    spread there (0.33), at least 5.46 a year, and S3's shortcut under 4.81.
  - The binding term is the rigorous route. Carran is then open, so the rigorous route must land it under the line.
    The frozen rigorous tide count is 3.96, so the rigorous surface-water count must be under 4.04: at least 26 per
    cent below the golden, whatever the threshold.
  - A 60-minute threshold that five or six storms a year reach in the west of Scotland gives a count elasticity to
    depth of about 2.5 to 3. So the field's best standard correction must be about 10 per cent low in depth at alert
    intensities. No believable gauge error survives a standard correction by that much: clock-hour transfer 2 to
    6 per cent, wind undercatch a few per cent after a catch curve, bucket losses under 2 per cent at 10 mm/h.
  - Elmsford alone does not answer the S1 and S3 pair (no coastal count). Dunlin Bay's tide shortcut barely moves it
    (5.48 to 5.42), so no over side serves either.
  - Profile each fails S2's over side (Brackley Quay and Elmsford are both on the list) and leaves 0.06 of room on
    Brackley Quay.
  - Level 4 (step 3 light) opens Brackley Quay alone.
- Level 4 with S1 and S2 frozen and a demanding S3 (2026-12-11, the author's ruling).
  - The world: storms of frontal rain with embedded showers at believable rates (wettest-hour annual medians 8.8 to
    13.4 mm, thresholds 8.3 to 11.6 mm in 60 minutes, 0.7 to 3.9 alert storms a year). The tip loss is 0.00055 to
    0.00066 per mm/h, inside the published range, and tip times are logged 2007 to 2026. The golden counts the tips'
    wettest 60 minutes; the step's short route, the loggers' hourly summary, lands 27 to 40 per cent low, outside the
    band. The referee holds: Glenarrow's weighing gauge, golden off 1.2 against the hourly summary 51, the tips binned
    by the minute 19.2, and the hourly summary times 1.13 29.1.
  - Profile pairs fails for structural reasons. Each hard step lost alone must keep the call, so fixing either stump on
    the reflex route lands it (72 against 30, over a third). The lattice holds one wrong call, and only Brackley Quay
    opens (the one town with both a coastal and a river count). The generous route earns 58, because S2's
    over-correction stays in R2's band (4.357 and 6.333) and S3 is earned. With Carran and Elmsford off the list, the
    cutoff routes file the golden's call.
  - Profile each (Carran's surface water 3.80, Elmsford's 2.63) clears every row but two, both from frozen S2.
    - S2 two-sided: S2 moves only Brackley Quay and Elmsford, both on the list, so its over-correction files the golden's
      call.
    - The generous route earns 58: R2 27.5, R3 20 and instructions 10.

- Architecture 3 (Lorne Firth Council's 2027 frequent-alert list: the tide read at the re-dredged channel's depth, the
  young river gauges extended by MOVE.1 with their unseen tributary floods, each tipping bucket's tip loss along its
  wear) spent 2026-12-11 at the author's word after the build reached stage 3: the third hard step held only with a
  bucket loss no hydrometrist would accept (half the rain at 150 mm/h); believable losses, clock-hour transfers and
  west-of-Scotland storms could not carry a hard step, and level 4 on the coastal and river steps alone failed corelib
  under both profiles (the river step's over side only lifted towns already on the list, so the generous route earned
  58). Lessons kept: the golden never reads a pattern only the generator knows (the tide shape), the bands hold a
  solver's own fitted forms, every dial is believable to a specialist.
- Architecture 4 screen, killed on paper: a gamma dose-rate early-warning network's alert tiers (radon washout, snow
  attenuation, counting noise): the dose record observes the outcome directly, so the hardness rested on forward
  changes, and the wind-sector washout is modelled on sight; an air-quality analyser network's calibration-visit tiers
  (drift caught by neighbour cross-checks, a discontinued cross-check, a contractor calendar): one strong step, the
  others reflex hygiene, and the nouns swap to any sensor network; a dam's hydrostatic-season-time monitoring (an
  operating-rule change confounding the reservoir and time terms, drain clogging): specialist realism at risk and the
  maintenance-log steps reflex.
- Architecture 4 first core (slick lifetime median 6.4 h, log-spread 1.05, every discharge counted): the re-sightings
  read as lifetimes moved the radar's catch by only 13 per cent (the lifetime reading's wider spread cancels most of
  the length bias at that log-spread), and the residual-life law left the lifetime's short end unidentified (the
  Weibull, lognormal and Erlang forms gave mean lives of 3.7 to 7.5 h on the same log), so the battery could not hold a
  call. Mended by counting discharges whose slick is visible an hour or more (the policy's definition; the forms then
  agree on the catch within 2.5 per cent), a log-spread of 1.3 at a 4-hour median (0.5 h to 34 h between the 5th and
  95th percentiles), and the patrol's return leg in the tracking log.
- Architecture 4, the busy lane with a chance-ship rate of 0.30 and a genuine share near 0.2: the genuine share's
  sampling error over six years (about 20 per cent) put the golden on the wrong side of the line from the world's;
  the busy lanes now carry chance rates of 0.14 to 0.16 and genuine shares near 0.43.
- Architecture 4's goldens for F1 and F2 from 3,000 fixed lifetime draws and random births (2026-12-11, the build's
  gates): the exact share under the golden's own law was 0.252 against a draw figure of 0.265 and a band floor of 0.248,
  so a solver's exact route sat at the band's edge. Replaced by exact integration (the law's tail ratio; the report
  curve integrated between the breakpoints where a window scene enters or leaves, births weighted by each month's
  recorded transits); F1 0.2512 and F2 0.2054 equal the build's verifier (0.2512, 0.2053), F2's band holds a solver's
  own quadrature (plus or minus 7 per cent).
- A 12-hour upwind matching window as a pin (2026-12-11): the world's own-ship passages run up to 119 hours before the
  alert (153 of 657 beyond 12), so a filed cap contradicts the shipped passage times; the back-track has no limit and
  the chance ships' offsets are measured from the shifted-date runs.
- The coastguard agency as the organisation and measurement as the weight (2026-12-11, `guard.py heart` BLOCKs
  `ban.org_family` against ag_task4 v2 and `ban.weight` against ag_task2 v2): redrawn as the contractor that flies
  the surveillance under contract (professional services) with the weight on the hard-to-measure discharges; the core
  does not move.
- Architecture 4's battery on lognormal and Weibull only (2026-12-11, the determinism judge): the log-logistic, gamma,
  two-exponential mixture and generalised gamma sit within 2 of the best log-likelihood and moved F1 to 0.219 to 0.279
  and F2 down to 0.185 against bands of 0.233 to 0.268 and 0.191 to 0.220; all six forms on three windows are now in
  the battery. The mixture on the log cut at 24 hours has no maximum (its likelihood runs flat along a slow component
  the cut cannot see) and is held at a 1,000-hour tail; a 3,000-hour tail made the fit's coordinate search unstable.
- Route 6's growth at the world's own yearly 2.5 per cent (2026-12-11): a constant only core.py knew; the fitted trend.
- The matching run named as the tightest estimate under 3.6 (2026-12-11): the joint fit of runs and flights is tighter; it is now a valid route inside F3's and F4's bands, same tiers.
- Architecture 4 as built (2026-12-11): Response 1 made step 1 by reflex (the residual-life inversion and the scene replay, R140) and step 3, and missed only step 2 (the naming rate from the fishing register, L128); one hard step lost is level 3 in practice. Redesigned for three hard steps.
