# task33: which towns go on Lorne Firth Council's frequent-alert list for 2027

Architecture 3, drawn 2026-12-10 by the stump-architect (Opus 5.5, the author's choice while Fable is limited). Domain
physical-environmental-sciences (subdomain environmental-monitoring-exceedance); analysis type Data Quality,
Monitoring & Alerting. A town expected to take 8.0 or more flood alerts in 2027 (coastal, river and surface-water
together) goes on the list. Three gauge networks each misstate 2027 in their own way; each is one independent hard
step. Level 5, profile `pairs`.

## Stump core

`python3 task33/generator/core.py` (seed 33, 3 s), the core table (expected 2027 alerts; S columns are the lattice with
that stump's shortcut taken):

```
town             truth  golden |  coast  river   pluv |     S1     S2     S3 |   S1+S2   S1+S3   S2+S3  reflex
Arnmouth         11.50   12.41 |  10.54   0.00   1.87 |  12.58  12.41  12.16 |   12.58   12.33   12.16   12.33
Brackley Quay    10.03   11.34 |   5.37   4.50   1.47 |   9.31   9.58  10.94 |    7.55    8.91    9.18    7.15
Carran           10.87   11.27 |   5.55   0.00   5.73 |   8.92  11.27   9.03 |    8.92    6.67    9.03    6.67
Dunlin Bay        6.76    6.92 |   5.48   0.00   1.44 |   5.42   6.92   6.62 |    5.42    5.11    6.62    5.11
Elmsford         11.12   11.06 |   0.00   6.27   4.79 |  11.06   9.03   8.96 |    9.03    8.96    6.93    6.93
Fennick           6.72    6.52 |   0.00   2.25   4.27 |   6.52   6.52   5.99 |    6.52    5.99    5.99    5.99
Glenarrow         2.42    2.37 |   0.00   0.00   2.37 |   2.37   2.37   1.99 |    2.37    1.99    1.99    1.99
Hallowmoss        9.70    9.04 |   0.00   8.18   0.85 |   9.04   9.04   8.84 |    9.04    8.84    8.84    8.84
family spread by town: Arnmouth 0.603, Brackley Quay 0.555, Carran 0.326, Dunlin Bay 0.607, Elmsford 0.182, Fennick 0.352, Glenarrow 0.297, Hallowmoss 0.216
```

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Arnmouth | 8 | 12.41 | 0.603 | 12.33 | 10.82 | 12.83 | forced |
| Brackley Quay | 8 | 11.34 | 0.555 | 7.153 | 7.197 | 7.765 | forced |
| Carran | 8 | 11.27 | 0.326 | 6.673 | 6.88 | 7.866 | S1 |
| Dunlin Bay | 8 | 6.92 | 0.607 | 5.113 | 5.538 | 5.785 | forced |
| Elmsford | 8 | 11.06 | 0.182 | 6.934 | 7.07 | 7.213 | S2, S3 |
| Fennick | 8 | 6.518 | 0.352 | 5.993 | 5.993 | 6.434 | forced |
| Glenarrow | 8 | 2.37 | 0.297 | 1.992 | 1.992 | 2.261 | forced |
| Hallowmoss | 8 | 9.036 | 0.216 | 8.84 | 8.84 | 8.955 | forced |

| Run route | Call | Arnmouth | Brackley Quay | Carran | Dunlin Bay | Elmsford | Fennick | Glenarrow | Hallowmoss |
|---|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 13.06 | 7.991 | 8.293 | 5.989 | 7.65 | 6.858 | 2.58 | 9.076 |
| cutoff | wrong | 12.11 | 8.082 | 7.885 | 5.976 | 6.86 | 6.019 | 1.997 | 8.84 |
| generous | wrong | 12.6 | 18.48 | 20.62 | 12.3 | 12.34 | 6.767 | 2.622 | 9.164 |
| hedge | wrong | 12.33 | 6.538 | 6.673 | 5.113 | 7.07 | 5.993 | 1.992 | 8.84 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1 | R1 | 5.366 | 4.981 to 5.775 | moves | - | - | lost |
| F2 | R1 | 5.548 | 5.133 to 5.714 | moves | - | - | lost |
| F3 | R2 | 4.499 | 3.902 to 4.765 | - | moves | - | lost |
| F4 | R2 | 6.268 | 6.08 to 6.456 | - | moves | - | lost |
| F5 | R3 | 5.725 | 5.553 to 5.897 | - | - | moves | lost |
| F6 | R3 | 4.79 | 4.592 to 4.934 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | right | 75 |
| R2 lost alone | right | 75 |
| R3 lost alone | right | 75 |
| R1 and R2 lost | wrong | 35 |
| R1 and R3 lost | wrong | 35 |
| R2 and R3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 35 |
| hedge run route | wrong | 10 |
```

Each figure on the run routes (core.py): F1 generous 12.44, calibrated 3.71, hedge 3.34, cut-off 4.08; F2 13.82, 3.96,
3.19, 4.40; F3 4.36, 2.79, 2.13, 2.93; F4 6.33, 4.11, 4.38, 4.16; F5 6.80, 4.34, 3.48, 3.49; F6 6.01, 3.54, 2.70, 2.70.
The cut-off family (window since 2024, 2025, 2026 with the maker's correction above 60, 90, 120 mm/h) files a wrong
call at every setting (Elmsford under the line on all; Brackley Quay 7.71 to 8.53, Carran 7.44 to 8.53).

Battery refusals printed by core.py:

```
battery refusals:
  Brackley Quay: ordinary regression's extended floods sd 0.434 against the town's paired floods sd 0.486 (F 1.26): refused, it shrinks the spread
  Elmsford: ordinary regression's extended floods sd 0.539 against the town's paired floods sd 0.611 (F 1.28): refused, it shrinks the spread
  Brackley Quay: quarterly amplitude against surveyed depth r 0.89; before the programme sd 0.0125 m; a constant amplitude refused (the post-2022 quarters sit 2.6 sd above it)
  Carran: quarterly amplitude against surveyed depth r 0.91; before the programme sd 0.0141 m; a constant amplitude refused (the post-2022 quarters sit 3.2 sd above it)
  Carran gauge: field-check loss 0.00099 per mm/h at installation, wear 0.000343 per year (maker 0.0010): one loss for the gauge's life refused (slope t 11.7)
  Elmsford gauge: field-check loss 0.00077 per mm/h at installation, wear 0.000376 per year (maker 0.0010): one loss for the gauge's life refused (slope t 12.3)
  half-year tide analyses: 3 of the programme's periods hold a campaign (2021.50, 2022.50, 2023.50); refused, the quarterly analyses break at every campaign
  Brackley Quay skew-surge spread: October and March 0.162 m, November to February 0.164 m, April to September 0.080 m; a November-to-February season refused
  Carran skew-surge spread: October and March 0.167 m, November to February 0.174 m, April to September 0.086 m; a November-to-February season refused
  Carran gauge: field checks' squared misfit, straight wear 0.0179, compounding wear through the manual's new-bucket loss 0.1275 (ratio 7.11); refused
  Elmsford gauge: field checks' squared misfit, straight wear 0.0200, compounding wear through the manual's new-bucket loss 0.2248 (ratio 11.25); refused
  the wear fitted free at each gauge, the new-bucket loss it implies at the pivot's renewal against the manual's 0.0010: straight Carran 0.00058, Elmsford 0.00082 (within 1.4 standard errors at every gauge); compounding Carran 0.00276 (13.3 standard errors above), Elmsford 0.00261 (13.1 standard errors above); the compounding wear refused
```

Last line: `CORE PASS level 5  task33`.

Unobserved part: the 2027 alert count per town is a forward expectation no record holds. The tide record carries a
channel that was 8.0 m until 2021, dredged to 11.5 m by October 2023 and silting at 0.70 m a year since (9.2 m at the
end of 2026); 2027 runs at about 9.1 m until the April maintenance dredge back to 11.5 m (year mean 10.61 m against
9.58 m in 2026). Brackley Quay's and Elmsford's river gauges began in 2019, inside eight years with fewer and smaller
frontal floods (rate x0.62, log peak -0.18); each town river's upstream gauge (40 years) holds the climate but not the
town's tributary floods. Each rain gauge's tip record understates intense rain by a loss that grows from the maker's
new-bucket figure (0.0010 per mm/h) at the pivot's renewal along the gauge's own wear.
Instruments: (1) the tide gauges' high waters 2012 to 2026 at Arnmouth, Brackley Quay, Carran and Dunlin Bay, blind to
the 2027 channel; read raw over the last five years they file Brackley Quay 6.60 and Carran 6.88 total alerts (the
direct route); (2) the hydrographic office's 2027 tables (constants of its 2022 analysis), blind to everything after
2022, filing Brackley Quay 3.22 and Carran 3.14 coastal alert tides; (3) the port's half-yearly channel surveys and
its 2027 plan, which see the depth and not the tide; (4) the town river gauges (2019 on), blind to the long climate,
and the four upstream gauges (1987 on, one on each town's river), blind to tributary floods; read raw the town gauges file Brackley Quay 3.17 and
Elmsford 4.83 river alert floods; (5) the tip loggers' tip times, blind to the bucket's loss; read raw they file
Carran 3.48 and Elmsford 2.70 surface-water alert storms; (6) the monthly field checks from 2022, which see the loss at a test rate
on the check's date only; (7) Glenarrow's weighing gauge beside its tipping bucket from 2021, the referee.
Referee: Glenarrow's weighing gauge beside its tipping bucket, 2021 to 2026, the sum of each storm's wettest 60
minutes (Glenarrow is no member's deciding stream and the weighing gauge loses nothing): truth 2053.8 mm, golden
2053.0 (off 0.81, the loss path inverted minute by minute on the minutes rebuilt from the tip times); nominal tips
1944.3 (off 109), the maker's correction 1999.6 (off 54.1), the field checks' average loss on the hour 2035.7 (off
18.1), the checks' average loss held for the record 2063.3 (off 9.5), the golden's inversion on tips binned by the
minute 2065.9 (off 12.2; a whole 0.2 mm tip in one minute is inverted as a burst, and the inversion is convex). It
covers no member's target and does not score the 2027 count; read raw (the tips) it files 1944.3.
Strongest standard route: per open member, the most rigorous standard design is a harmonic analysis of 2026 for the
tide, an ordinary regression of town peaks on upstream peaks with its residual spread integrated for the river, and
the maker's dynamic calibration minute by minute for the rain: Brackley Quay 7.64, Carran 7.82, Elmsford 7.21, all
under the line. Refuted by: the surveys and the 2027 plan (the 2026 channel is 1.0 m shallower than 2027's), the
upstream record's eight-year dry spell and the town peaks with no upstream peak, and the field checks' loss at two to
seven times the maker's figure.
Said out loud: S1 "the tide inside the firth follows the channel's depth, and the port dredges the channel back to
11.5 m in April 2027" leaves the quarterly analyses with nodal correction, the depth relation's form, the surge
distribution by season and the exceedance sum (4 steps). S2 "a regression of the town's floods on the upstream
gauge's understates their spread and misses the town's own tributary floods" leaves pairing the peaks, the
variance-keeping line, the long-run rate and size of the extended floods and the tributary floods' rate and size (4).
S3 "each tipping bucket under-records hard rain, and more every year as its pivot wears" leaves the loss model per
mm/h, the anchor at the renewal, the wear fitted per gauge, the minute-by-minute inversion and the 60-minute maxima's
tail (4).
Worth: S1 2.35 on Carran (7.2 times the family's spread 0.326); S2 2.03 on Elmsford (11.1 times 0.182); S3 2.10 on
Elmsford (11.5 times 0.182). Bands (core.py's printed table, the family's range with a quarter of it either side and
never narrower than 3 per cent of the golden each side): F1 4.98 to 5.78, F2 5.13 to 5.71, F3 3.90 to 4.77, F4 6.08 to
6.46, F5 5.55 to 5.90, F6 4.59 to 4.93. The field checks' average loss on the hour (Carran 6.08, Elmsford 5.22) and
the checks' average loss held (6.80, 6.01) sit outside F5's and F6's bands.
Regimes: S1 checked on Arnmouth (open coast, no depth relation, r about 0) and on the pre-2021 quarters (amplitude
flat at 8.0 m, sd 0.0125 m), fails at Brackley Quay, Carran and Dunlin Bay (r 0.89 and 0.91 against depth). S2
checked at Fennick and Hallowmoss (40-year town records), fails at Brackley Quay and Elmsford. S3 checked at
Glenarrow (the weighing gauge), fails at every gauge renewed before 2016 (Carran 2008, Elmsford 2009).
Sharp: S1, the remedy is a fitted relation read at a filed plan (the 2027 depth), not a filter; the shortcut is the
field's own (published tables, the latest year's analysis); the referee is the pre-2021 flatness and Arnmouth; the
error is 1.5 to 2.4 alerts per town; once named the form of the relation and the exceedance sum remain. S2, the remedy
is MOVE.1 on paired floods plus the unpaired floods at their own rate; the shortcut is the textbook regression
(shrinks extended floods, F 1.26 to 1.28) and the inner join; the referee is the town records at Fennick and
Hallowmoss; 1.4 to 2.0 alerts; once named the variance-keeping line and the tributary rate remain. S3, the remedy is
a per-gauge loss path anchored at the renewal and inverted per minute; the shortcuts are the tips, the maker's
figure (L22) and the checks held as a level (L86); the referee is Glenarrow's weighing gauge; 1.8 to 2.3 alerts;
once named the anchor, the wear fit and the per-minute inversion remain.
Earns: one hard step lost 75 each (the call holds, profile pairs); any two lost 35; reflex 10; rigorous 10;
calibrated 10, cut-off 10, generous 35, hedge 10; each stump fixed alone on the reflex route 35.

## Build brief

World: Lorne Firth Council (west of Scotland, an invented firth at 55.9 N) runs a flood warning service for eight
towns: Arnmouth and Dunlin Bay on the firth's outer shore (Dunlin Bay inside the dredged reach, Arnmouth outside it),
Brackley Quay and Carran up the firth beside Lorne Firth Port, Elmsford, Fennick, Glenarrow and Hallowmoss inland on
the river system. Four tide gauges (2012 on) write high waters to the council's telemetry; the port's hydrographic
surveys (half-yearly) and its dredging log record the channel; the hydrographic office publishes 2027 tables from its
2022 analysis. River gauges: four upstream gauges since 1987, one on each town's river (Brack Water at Dalnavert,
Elm Water at Tornacraig, River Fenn at Auchenvey, Hallow Water at Glenturrock), Fennick's and Hallowmoss's town
gauges on long records, Brackley Quay's and Elmsford's since 2019 (new telemetry). Eight tipping-bucket rain gauges
(0.2 mm buckets) on event loggers record each tip's time to the second; until
its pivot renewal a gauge was serviced yearly with a new pivot (the asset register files each renewal: Arnmouth
2019.4, Brackley Quay 2016.6, Carran 2008.3, Dunlin Bay 2018.1, Elmsford 2009.7, Fennick 2021.2, Glenarrow 2020.5,
Hallowmoss 2017.8); the 2022 maintenance contract added a monthly dynamic field check (a rate between 20 and 150 mm/h,
the volume per tip measured). Glenarrow has a weighing gauge beside its bucket since 2021. core.py's dials: COAST,
CAMPAIGNS, PLAN_2027, DESIGN_DEPTH, SILT, OFFICE0/1, RIVER, DRY, OV0, PLUV, K_MAKER, CHK0, SEED 33.
Frozen: every dial above; the golden estimators (tide_model "golden" quarterly on surveyed depth read at depth(T_FWD)
with the plan; const at Arnmouth; coastal_est with the empirical surge distribution by October-to-March season and an
exponential tail past the 97th percentile; river_est "golden" MOVE.1 plus local floods by a normal fit over the
town's own years; long records at Fennick and Hallowmoss; pluv_est form "anchored" per minute, on the minutes
rebuilt from the tip times by minutes_from_tips, with rate_over's exponential tail over 0.55 T); the line 8.0; the shortcuts and run routes as coded; the battery (45 variants) and
its refusals; the figures F1 to F6 and their steps.
Files (each from the process that writes it):
- tide_gauge_high_waters.csv (telemetry export, about 42,400 rows: gauge, time, height above chart datum; gaps,
  a datum note across a 2018 gauge relocation at Dunlin Bay, duplicated rows after a modem retry): the large CSV.
- monthly_mean_sea_level.csv (the gauges' monthly means, 720 rows).
- hydrographic_surveys.csv (the port: survey date, reach, maintained depth; half-yearly) and dredging_log.xlsx
  (campaign dates, volumes, depth achieved): depth only, never tide.
- port_dredging_plan_2027.pdf (the port's plan: the April 2027 maintenance dredge to 11.5 m; the 2029 phase to the
  13.5 m design depth).
- tide_tables_2027.csv (the hydrographic office's predicted high waters at the four gauges, from its 2022 analysis).
- river_peaks.csv (peaks over threshold: station, time, peak flow; the four upstream stations 1987 on, Fennick and
  Hallowmoss long, the two young town gauges 2019 on; two station codes across the 2019 telemetry change) and
  river_gauge_register.xlsx.
- rain_gauge_tips.csv (one row per tip: gauge, the logger's time of the tip to the second, the logger's clock;
  2012 to 2026, several hundred thousand rows; a storm's tips uploaded twice after a failed acknowledgement, an hour's
  offset after battery swaps): the second large CSV.
- rain_gauge_field_checks.csv (monthly from 2022: gauge, date, test rate, volume per 100 tips; rates entered in mm/h
  and in mm/min across two contractors) and rain_gauge_asset_register.xlsx (model, installation, pivot renewal).
- tipping_bucket_manual.pdf (the maker's manual: dynamic calibration of a new bucket, loss 0.0010 per mm/h, how a
  field check is run).
- glenarrow_weighing_gauge.csv (2021 on, minute depths of the rain that fell to 0.01 mm; the referee).
- flood_warning_policy_2027.pdf (the governing document): the frequent-alert list (8.0 expected alerts in the coming
  year); a coastal alert tide is a high water at or above the town's alert level (table); a river alert flood is a
  peak at or above the town's warning flow, peaks 72 hours apart; a surface-water alert storm is a storm whose rain
  in any 60 consecutive minutes reaches the town's threshold (table), the rain that fell, not the tips; the coming
  year is expected under that year's planned conditions on the long-run climate of each record.
- Distractors (unlabelled): flood_line_calls_2024_2026.csv, coastal_defence_inspections.xlsx.
Never filed: any sentence that the tide follows depth or that tide tables go stale; any sentence on a regression's
spread, on floods the upstream gauge misses, or on a dry spell; the word wear or any statement that the loss grows
with age; a table of amplitudes by quarter; a fitted loss per gauge; any file that scores a 2027 count or ranks the
towns; the design note's vocabulary (MOVE, nodal, anchor, pairs).
Goldens: flood_alerts_2027_by_town.csv (town, coastal alert tides, river alert floods, surface-water alert storms,
total; figures.json F1 to F6 and the totals) and frequent_alert_list_2027.xlsx (first sheet: the list and the call;
one sheet per step with its estimator, the rivals and the battery; a routes sheet with the shortcuts' figures).
Free: texture, the distractors' content, document genres beyond the policy, the people (Alexandra Thompson, Donald
Warren, Martyn Jones from guard.py names), file names beyond the roles above.
To be rewritten by the build (architecture 2 files, not touched here): generator/build.py, checks.py, deliver.py,
docs.py, effort.json, figures.json, metadata.py, pack.py, reader.py, results.py, verify.py, world.py, writeup.py.
Ruling of 2026-12-10 on the cut pack (the referee row failed on minute-binned tips): core.py now records each storm as
tip times (tip_times: the bucket empty at the storm's start, rain even within a minute, a tip each time the caught
depth reaches the next 0.2 mm, the time rounded to the second) and every rain estimator, the golden and every rival,
reads the minutes rebuilt from them (minutes_from_tips: the first tip of a storm counts 0.2 mm in its own minute;
each later tip's 0.2 mm is spread evenly over the interval since the previous tip, across the minutes it spans). The
minute-binned record (minutes_binned) is kept as the referee's rival and fork SF12. The compounding wear left the
battery (refused by printed test), and core.py's printed bands now carry the 3 per cent floor. The build changes,
so that results.py on the pack passes as core.py does on the world:
  1. pack.py write_tips ships one row per tip (gauge_id, tipped_at to the second, logger_clock), computed within each
     storm episode exactly as core.tip_times does from that episode's caught minute depths (carry from zero at the
     episode's first minute, the crossing time inside the minute linear in the minute's depth); the duplicate uploads
     and the UTC+1 spells stay as they are, now on tip rows. The caught depths are core's world field "rec_true":
     pack.rain_minutes' default field changes from "rec" (in core.py now the minutes rebuilt from the tips, the
     reader's own array) to "rec_true".
  2. reader.py rain() parses the tip times to the second, corrects the clock, drops repeated (gauge, time) rows,
     splits storms at six hours without a tip, and sets each storm's "rec" to core.minutes_from_tips on the tip times
     in minutes from the storm's first tip minute (the array the storm's span plus 60 minutes long) and its "rec_bin"
     to core.minutes_binned on the same times; core.main() now reads w["rec_bin"] at Glenarrow for the referee.
  3. results.py's on_pack carries "rec_bin" (and "rec") from the reader into the pluvial arrays it hands core, and
     prints the referee row from the shipped weighing gauge as it does; the row must pass on the pack (the
     golden's error a third or less of every rival's). The truth on the pack sits below the world's 2053.8 where two
     storms within six hours are one storm under the policy; that holds for the truth and every estimator alike.
  4. figures.json is regenerated from results.py: the bands now carry the 3 per cent floor (F4 6.08 to 6.46; F5 and
     F6 move with the rebuild, about 5.55 to 5.90 and 4.59 to 4.93).
  5. checks.py asserts, on the pack, that the field checks' average loss on the hour lands outside F5's and F6's bands
     (world: Carran 6.08 against a top of 5.90, Elmsford 5.22 against 4.93) and that the compounding-wear refusal
     prints (the free compounding renewal loss 13 standard errors above the manual's at Carran and Elmsford).
Ruling of 2026-12-11 (finding 1, the high-water pattern): core.py's coastal estimators no longer read the world's
pattern. The record's pattern is fitted from the high waters (fit_pattern: (HW - MSL) over the M2 nodal factor on
spring-neap, anomalistic and declinational cosines and sines, each calendar quarter's amplitude scaling it, the two
fitted in turn; quarter_amps and tide_model take it); 2027's pattern is the office's predictions as shipped, rescaled
from the office's 2022 amplitude to the amplitude each route reads (coastal_est fwd="tables"); the own fit carried
forward (fwd="fit", and pat="pre", "extra") is in the battery. Two world fixes made the solver's harmonic fit honest:
the monthly mean sea level now carries the month's mean surge (mean_surge: a gauge's hourly record holds it; without
it every harmonic fit put the spring-neap ratio 0.0014 low), and the M2 nodal factor scales the whole pattern
(diurnal term included), so a fit on the record and the office's predictions agree to sampling (fitted spring-neap
ratio 0.2990 to 0.3008). The tables were printed to 0.1 m; that rounding alone moved Dunlin Bay's count 13 per cent
(5.22 to 5.89), so the predictions file gives the centimetre. Brackley Quay's coastal target moved 4.6 to 4.75 (its
alert level 2.92 m in the world) for the pairs room. The build changes:
  1. pack.py write_tables prints each gauge's w["tab"] (core.office_tables: the office's 2022 amplitude on 2027's
     astronomy, already rounded) plus its chart-datum offset to two decimals ("%.2f"); world.py's TIDE offsets must
     equal core.TAB_OFF (assert it). The tide and MSL files regenerate from core's world (the MSL values rise by the
     season's mean surge, about 1 cm; every high water moves with the pattern change).
  2. reader.py reads tide_tables_2027.csv into each gauge's 2027 cycles in C_FWD order (heights in chart datum, the
     datum the pack's high waters are in) and results.py on_pack sets CW[k]["tab"] from it; nothing else in on_pack
     changes (fit_pattern caches on the world dict).
  3. results.py's working figures call tide_model and quarter_amps with the default pattern (fitted); the office
     amplitude it reports is the solver's (mean of 2022's quarters on the fitted pattern).
  4. verify.py keeps its own path: its main route (the office's predictions rescaled) and its harmonic route must both
     land inside F1 and F2 (world: Brackley Quay 5.37 and 5.45, Carran 5.55 and 5.46); the WARN line becomes a check.
  5. figures.json, effort.json, the policy's Table 1 (alert levels 5.75, 5.86, 6.34, 5.06 m above chart datum) and
     every coastal figure in submission.md and the goldens regenerate; checks.py asserts the two printed world
     fixes (fitted spring-neap ratio within 0.0015 of 0.30 at every gauge) and that office and latest-year routes land
     outside F1's and F2's bands (3.34 and 3.71 against 4.98; 3.19 and 3.96 against 5.13).
Ruling of 2026-12-11 (finding 2, the wear's realism): the author ruled step 3 rebuilt; the rebuild did not clear (see
Tried and rejected, 2026-12-11, and the hand-back), so nothing in pack, reader, results, docs, checks or verify changes
yet. The level-4 rebuild that followed (S3 demanding) fails two rows that rest on frozen S2 (Tried and rejected, 2026-12-11), so core.py still keeps the
present wear (field checks to 41 mm per 100 tips at 150 mm/h at Carran and Elmsford). Believable losses (a new
bucket 3 per cent at 100 mm/h, the worst gauge about 20 per cent at 150 mm/h, 24 mm per 100 tips) take S3's worth on
Carran from 2.25 to 0.51 alerts on the present storms and to 0.8 to 1.4 on convective bursts, while the rain step's
honest tail forms spread about 0.6 at Carran; under profile pairs Carran needs S3 worth above twice that spread and
the maker's correction to leave Carran under the line, about 40 per cent of its surface-water count. Do not run the
judge on R3 until the author rules.
Names ruling: the towns stay as named. They are invented towns on an invented firth; no organisation is named or
imitated, and a likeness to real place names elsewhere (Alnmouth, Elmsford in New York, Carran in Clare) is ordinary
for invented places and decides nothing. No rename in core.py.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: the 2027 coastal alert tides on the redredged firth | hard | S1 | expected coastal alert tides per town in 2027 (Brackley Quay 5.37, Carran 5.55) | 25 |
| Independent step 2: the 2027 river alert floods at the young town gauges | hard | S2 | expected river alert floods per town in 2027 (Brackley Quay 4.50, Elmsford 6.27) | 25 |
| Independent step 3: the 2027 surface-water alert storms from the tips | hard | S3 | expected surface-water alert storms per town in 2027 (Carran 5.73, Elmsford 4.79; 5.725 and 4.790 in core.py) | 25 |

Pair test: each step's figures are unmoved by the other steps' stumps (core.py: "no figure moves with another
step's stump"); a step reads only its own files (tide gauges, surveys, plan; river peaks and register; tips, checks,
register, manual). Left out alone each step keeps the call (Brackley Quay 9.19, 9.40, 10.76; Carran 8.87, -, 8.98;
Elmsford -, 9.03, 8.97); in pairs: R1 and R2 lost Brackley Quay 7.43, R1 and R3 lost Carran 6.62, R2 and R3 lost
Elmsford 6.94, each a wrong call.
Combine: each town's three expected counts add to its 2027 load; a town at 8.0 or more goes on the list. The totals
need two or three steps and are not graded; only the call is.
Points shape: three shares of 25 (two figures of 12.5 each, largest item 12.5); one hard step lost earns 75 (call
right); any two lost 35; the reflex route 10.

## Alternative paths

Valid routes: (1) the depth relation in log form (Brackley Quay coastal 5.10, Carran 5.38) or quadratic (5.41, 5.16);
(2) monthly analyses in place of quarterly (same figures within 0.01); (3) MOVE.2 for the river (Brackley Quay 4.48,
Elmsford 6.25 region) or empirical exceedance counts on the extended record; (4) a free-intercept straight wear fit
(Carran 5.66; a compounding wear is refused, its renewal loss 13 standard errors above the manual's); (5) the
60-minute tail counted empirically, a 2- or 5-minute inversion grain, or the tips binned by the minute (Carran 5.85,
Elmsford 4.89, inside the bands though the referee prefers the rebuild from tip times); every one
inside its band and filing the same list (45 variants, core.py).
Wrong approaches: (a) the office's 2027 tables with the regression on upstream peaks and the tips as logged: Arnmouth
and Hallowmoss alone (Brackley Quay 7.03, Carran 6.62, Elmsford 6.94); ruled out by the surveys and the plan (the
2022 channel was 8.6 to 10.2 m), the paired floods' spread (F 1.26 and 1.28 against the regression) and the field
checks (losses two to seven times the maker's). (b) the field checks' average loss held for the whole record with
the programme's 13.5 m design depth: adds Dunlin Bay (11.85); ruled out by the plan (2027 is 11.5 m, the design depth
is the 2029 phase) and by Glenarrow's weighing gauge (the held loss over-reads 2021 to 2026 by 10 mm against 0.34).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | each quarter's nodal-corrected tidal amplitude at the three firth gauges against the surveyed channel depth | modeling | the surveys and high waters | the battery's forms (linear, log, quadratic, since 2016 or 2018) | method shortcut: the office's 2022 constants or the latest year's analysis taken as 2027's tide | - | Step 1 working |
| R2 | expected 2027 coastal alert tides per town (Brackley Quay 5.37, Carran 5.55) | forecasting | the policy's alert levels and the 2027 plan | F1 4.98 to 5.78; F2 5.13 to 5.71 | dismissed own evidence: the dredging plan read as context and the latest year carried flat | R1 | Step 1 result |
| R3 | the young gauges' flood record extended on the 40-year upstream gauge with the tributary floods kept | missingness-measurement | the river peaks | MOVE.1 or MOVE.2, normal or empirical tails | method shortcut: an ordinary regression on upstream peaks and an inner join that drops the town-only floods | - | Step 2 working |
| R4 | expected 2027 river alert floods per town (Brackley Quay 4.50, Elmsford 6.27) | forecasting | the policy's warning flows | F3 3.90 to 4.77; F4 6.08 to 6.46 | narrow look: the town gauge's own eight dry years counted per year | R3 | Step 2 result |
| R5 | each rain gauge's tip loss per mm/h from its pivot renewal along its field-checked wear | validation | the manual, the asset register, the checks | straight wear, anchored at the manual's figure or free | stopped at the first story: the maker's figure, or the checks' average held as one level | - | Step 3 working |
| R6 | expected 2027 surface-water alert storms per town (Carran 5.73, Elmsford 4.79) | forecasting | the policy's thresholds on the rain that fell | F5 5.55 to 5.90; F6 4.59 to 4.93 | self-confirming check: the hourly totals corrected and checked against the same tips | R5 | Step 3 result |
| R7 | the 2027 list: Arnmouth, Brackley Quay, Carran, Elmsford and Hallowmoss | synthesis | the policy's 8.0 line | the call | unfinished chain: the towns' counts read off whichever stream looked settled | R2, R4, R6 | the call |

Carry-forward: F1 and F2 belong to Step 1 and move with S1 only; F3 and F4 to Step 2 and move with S2 only; F5 and F6
to Step 3 and move with S3 only.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 amplitude on depth | Missed | Right | Right |
| R2 coastal alert tides | Missed | Missed | Right |
| R3 extended river record | Missed | Missed | Right |
| R4 river alert floods | Missed | Missed | Right |
| R5 tip loss path | Missed | Right | Right |
| R6 surface-water alert storms | Missed | Missed | Right |
| R7 the list | Missed | Missed | Right |
| Roughly | 0 of 7 | 2 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (written at the build)
Largest single hint: "the tide inside the firth follows the channel's depth, and the port dredges the channel back
to 11.5 m in April 2027"; rescues 2 of 7 results (R1, R2) and leaves the call wrong while the other two steps take
their short routes (S1 fixed alone on the reflex route earns 35).
Pair estimate: the careful but hurried pass (the latest year's tide, the regression with its residual spread,
Glenarrow's calibrated loss for every gauge) earns 10 on the v6 rubric; any two steps lost 35.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | 2027 "as planned" | the channel as it is at the end of 2026; at the 2027 plan; at the design depth | the April 2027 maintenance dredge to 11.5 m | the prompt ("2027 as planned") and port_dredging_plan_2027.pdf (the design depth is the 2029 phase) |
| SF2 | a typical year's weather | the record's last year; the record's own years; each record's long-run climate | each record's long-run climate (surges 2012 to 2026, river 1987 to 2026, storms 2012 to 2026) | flood_warning_policy_2027.pdf |
| SF3 | surface-water alert | the gauge's logged tips reach the threshold; the rain that fell reaches it | the rain that fell in any 60 consecutive minutes | flood_warning_policy_2027.pdf |
| SF4 | river alert flood | every reading over the warning flow; each independent peak | each peak at or above the warning flow, peaks 72 hours apart | flood_warning_policy_2027.pdf |
| SF5 | coastal alert tide | any hour over the level; each high water at or above it | each high water at or above the town's alert level | flood_warning_policy_2027.pdf |
| SF6 | Arnmouth's tide | fitted on depth like the firth gauges; one whole-record analysis | one whole-record analysis (outside the dredged reach, no depth relation) | hydrographic_surveys.csv (the survey reaches) and the data (r about 0); same call |
| SF7 | storm season for surges | October to March; November to February | October to March | core.py's printed refusal (October and March surges 0.162 m against winter 0.164 m and summer 0.080 m); same call |
| SF8 | the tide model's form | the depth relation linear, log, quadratic, since 2012, 2016 or 2018; 2027's high-water pattern from the office's predictions rescaled or the record's own harmonic fit carried forward (whole record, before the programme, with seasonal terms) | linear on all quarters, the office's predictions rescaled | the battery; same call (the own fit: Brackley Quay 5.45 and 5.59, Carran 5.46 and 5.48 against 5.37 and 5.55, inside F1's and F2's bands) |
| SF9 | half-year analyses | quarterly; half-yearly | quarterly | core.py's printed refusal (three half-years hold a campaign) |
| SF10 | wear's shape | straight; compounding, through the manual's figure or free | straight | core.py's printed refusals (through the manual's figure the compounding wear misfits the checks 7.1 and 11.3 times; fitted free it puts a new bucket's loss at 0.00276 and 0.00261, 13.3 and 13.1 standard errors above the manual's 0.0010, while the free straight wear sits within 1.4 at every gauge) |
| SF12 | the tip record turned into minutes | each tip's 0.2 mm spread over the interval since the previous tip (the first tip of a storm in its own minute); the tips binned by the minute they fall in | spread over the interval since the previous tip | same call (binned: Carran 5.85, Elmsford 4.89, inside F5's and F6's bands); Glenarrow's weighing gauge prefers the spread (off 0.81 against 12.2) |
| SF11 | tributary floods' size | a normal fit; the empirical count | a normal fit | the battery; same call |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| the list line | 8.0 expected alerts in 2027 | prompt.txt and flood_warning_policy_2027.pdf |
| coastal alert levels | Arnmouth 5.75, Brackley Quay 5.86, Carran 6.34, Dunlin Bay 5.06 m above chart datum (core.py's 3.04, 2.92, 3.26, 2.63 m plus each gauge's chart-datum offset 2.71, 2.94, 3.08, 2.43 m) | flood_warning_policy_2027.pdf, Table 1 |
| river warning flows | Brackley Quay 61.0, Elmsford 70.0, Fennick 40.3, Hallowmoss 57.8 m3/s (core.py's log-unit levels 0.16, -0.182, 0.2, -0.731 on each town station's median flow 52, 84, 33, 120 m3/s) | flood_warning_policy_2027.pdf, Table 2 |
| surface-water thresholds | Arnmouth 27.9, Brackley Quay 29.4, Carran 27.6, Dunlin Bay 27.4, Elmsford 28.8, Fennick 26.8, Glenarrow 29.4, Hallowmoss 27.5 mm of rain in 60 minutes | flood_warning_policy_2027.pdf, Table 3 |
| the 2027 channel | 11.5 m from April 2027; 13.5 m design depth in 2029 | port_dredging_plan_2027.pdf |
| the new-bucket loss | 0.0010 per mm/h | tipping_bucket_manual.pdf |
| pivot renewal dates | per gauge | rain_gauge_asset_register.xlsx |
| tidal response to depth | fitted, B 0.012 and C, D 0.010 per m in the world | estimator family, spread 0.326 (Carran) to 0.607 (Dunlin Bay) |
| the 2027 high-water pattern | the office's 2027 predictions (to the centimetre, its 2022 amplitude), rescaled to the 2027 amplitude | tide_tables_2027.csv; the record's own harmonic fit carried forward is in the battery (SF8, same call) |
| the record's high-water pattern | fitted from the high waters (spring-neap, anomalistic month, declinational inequality, the M2 nodal factor), each quarter's amplitude scaling it | estimator family (whole record, before the programme, with seasonal terms), spread 0.326 (Carran) to 0.607 (Dunlin Bay) |
| river extension and tributary rate | fitted | estimator family, spread 0.182 (Elmsford) to 0.555 (Brackley Quay) |
| wear per gauge | fitted, 0.00020 to 0.00036 per mm/h per year in the world | estimator family, spread 0.182 (Elmsford) to 0.352 (Fennick) |

Variant battery: 55 variants (17 crossed over the three steps, 16 coastal, 11 river, 11 rain: the depth relation's
form and window, the surge tail, the MSL window and 2027's high-water pattern (the office's predictions rescaled, or
the record's own harmonic fit on all years, before the programme or with seasonal terms carried forward); MOVE.1 or MOVE.2 with normal or empirical tails for the extended and the
tributary floods; the wear form, the tail and the inversion grain), all filing one answer.

## Open members

Direct route: the tide gauges' last five years counted, the town river gauges' own years counted, the tips at face
value.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Brackley Quay | 3.16 | 0.548 | 7.03 | 6.60 | S1 with S2 |
| Carran | 3.22 | 0.334 | 6.62 | 6.88 | S1 with S3 |
| Elmsford | 3.06 | 0.182 | 6.93 | 7.07 | S2 with S3 |

Nearest approach: Hallowmoss 1.04 over the line (4.8 times its spread 0.216); Dunlin Bay 1.34 under (2.26 times its
spread 0.594); Fennick 1.48 under (4.2 times 0.352). Every single shortcut leaves each member it moves two or more spreads from the line (tightest:
Brackley Quay with S1 lost, 9.19, 1.19 over against 1.10 needed).

## Template check

Chain signature: modeling, forecasting, missingness-measurement, forecasting, validation, forecasting, synthesis.
Question form: which (a set of towns over a line).
Nearest build: task3 v3 (a service's resource allocation by demand; here a set over a line from three gauge
streams, led by a tide-on-depth fit); task22 v2 (a set over a line from two recording algorithms on a balance; here
three physical estimators summed, no balance).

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

