# task33 determinism check (Holistic Audit v6, determinism mode)

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B), 2026-12-11, architecture 4 (Calder Aerial
Surveillance Ltd, 2027 patrol tiers). Workspace built by `holistic.py task33 --mode determinism`; manifest md5s:
prompt.txt 4c642f0dd68cf3ed742b298d0aaf73bf, target.zip 89e2b2327cc1ea5652834e699d368180, submission.md
d54d8378f6fb79095d962f957960253a. 15 input files. No runs yet. Every figure below was computed in code from `inputs/`
(the scripts are in the session scratchpad, numpy and pandas only, run with `python3 -I`).

## Verdict

**NOT_DETERMINISTIC.** On the blocks' own method every figure reproduces and the call follows. The call is not forced,
though. Nothing in the prompt or the pack says the 2021 to 2026 discharge rate per ship transit is the rate for 2027.
On the blocks' own basis (alerts times a fixed genuine share, over reported share and transits), the data reject a
constant per-transit rate: a common log-linear decline of -0.037 a year (95% CI -0.063 to -0.011, likelihood-ratio 7.63,
p 0.006, no overdispersion: deviance 30.6 on 34 df). The decline survives dropping Carrick Inshore and Dunmore Lane
(p 0.021), Ellery Bank (p 0.015) or Glasson Outer (p 0.021). Projected to 2027, that trend leaves the call standing but
cuts Glasson Outer to 78.1. With the log-logistic residual-life law, whose 12-hour share (0.263) and Glasson share
(0.2186) both sit inside the author's own bands, Glasson Outer files **73.4 (radar only)**, or 73.5 on the genuine
basis. A second crossing on the same decision point: Avon Lane on its 2025 to 2026 genuine rate files **60.7 (radar
only)**. That rate is 0.52 of its 2021 to 2024 rate (break test likelihood-ratio 3.19, p 0.074). No quoted line rules
either out.

**Disposition: SEND_BACK** (one pin in the prompt or the policy; route `/fix-determinism`). The blocks also need the
FIX_NOW repairs listed under must_fix.

## Step 0

- Answer present: final recommendation, supplementary answers and step-by-step carry computed values. Pass.
- Inputs belong: Calder Aerial Surveillance, the seven sectors (sector_register.xlsx CAL-01 to CAL-07), the July 2025
  scheme (notice_to_mariners_2025_14.pdf) and every file the blocks name are present. Pass.

## Part A: correctness (own derivation first, then compared)

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Finds, checks | 994, 2,594 | 994, 2,594 | yes |
| Hurried lifetime law (re-sightings as lifetimes) | lognormal (2.097, 1.496), 12 h share 0.4326 | (2.097, 1.496), 0.433 | yes |
| Residual-life fit, per-find joint likelihood | lognormal (1.574, 1.215), log-likelihood -1271.1; Weibull -1271.5; Erlang-2 -1315.9 | same | yes |
| F1 share of counted slicks visible after 12 h, S(12)/S(1) | 0.2512 | 0.251 | yes |
| F2 Glasson Outer share reported (exact over births and law) | 0.2055 | 0.205 | yes |
| Re-processed rows dropped | 39 (1,911 to 1,872) | 39 | yes |
| Named share at scene date, Avon / Brannock | 0.3642 / 0.3944 | 0.364 / 0.394 | yes |
| Shifted-date share, Avon / Brannock | 0.1601 / 0.0517 | 0.160 / 0.052 | yes |
| Confirmed oil, named; share with no vessel | 131, 80; 0.389 | 131, 80; 0.39 | yes |
| q (named share of genuine slicks) | 0.5662 | 0.566 | yes |
| F3 genuine share Avon / Brannock | 0.4291 / 0.6384 | 0.429 / 0.638 | yes |
| Hurried genuine (named or flight oil), Avon / Brannock | 0.3910 / 0.4167 | 0.391 / 0.417 | yes |
| 2021 to 2026 average transits, Carrick / Dunmore | 17,061 / 12,593 | same | yes |
| F4 2027 transits, Carrick / Dunmore | 14,191 / 18,030 | 14,190 / 18,030 | yes |
| Expected genuine 2027 (A, B, C, D, E, F, G) | 97.8, 98.0, 61.9, 186.1, 404.7, 26.3, 88.9 | 97.9, 98.0, 61.9, 186.1, 405.1, 26.4, 88.9 | yes (Ellery 0.1% off) |
| Tiers | W W R D D R W | same | yes |
| Falsification check, observed mean passage-to-report hours | 9.80 | 9.80 | yes |
| Falsification check, predicted under the law used / hurried law | 9.24 / 14.41 (no chance names); 9.02 / 13.91 (with chance names) | 9.95 / 14.97 | **no: method not stated** |

Shortcut and route claims checked:
- Hurried lifetime alone files Avon R, Brannock R, Dunmore W, Glasson R (66.2, 62.8, 122.6, 56.8): **true**.
- Hurried genuine share alone files Brannock R, Dunmore W, Glasson R (64.0, 138.2, 62.0): **true**.
- Both together (60.3, 41.0, 91.1, 39.6): **true**.
- "The transits move no tier by themselves": **false**. With the step's own hurried figure (the 2021 to 2026
  average), Dunmore Lane files 130.0 (weekly); Carrick 74.4 stays radar only.
- "Largest rebuild move of 3.6" for Glasson: **false** across the defensible forms. The log-logistic law gives 83.6
  (-5.3), the two-exponential mixture at the 24-hour cut 98.8 (+9.9), the common trend 78.1 (-10.8).
- Valid route 1 (Weibull: 0.259, Glasson 0.205, same tiers): true (0.2594, 0.2056).
- Valid route 2 (36 or 24 h cut, either law: 0.239 to 0.262): true (lognormal 0.2495 and 0.2388; Weibull 0.2641 and
  0.2607).
- Valid route 3 (halves of the shifted dates): consistent; the chance rate is flat across shift distance (Avon 0.130
  to 0.170) and sign (0.159 / 0.161).
- Valid routes 4 and 5 (monthly dummies 14,190 / 18,043; post-scheme only 14,172 / 18,023): true.
- Valid route 6 (last twelve months with a year's growth, 14,210 / 18,020): **reads two ways**. The fitted trend
  growth gives 14,251 / 17,949 (inside the bands). Year-on-year growth across the scheme gives 11,901 / 21,180.

Completeness: the prompt asks the share reported and the genuine share "of each sector" and each sector's transits.
The written answer gives the share reported for Glasson only, the genuine share for Avon and Brannock only, and
transits for Carrick and Dunmore only. Missing values (mine):

| Sector | Share reported | Genuine share | 2027 transits |
|---|---|---|---|
| Avon Lane | 0.266 | 0.429 | 28,931 |
| Brannock Deep | 0.210 | 0.638 | 6,941 |
| Carrick Inshore | 0.253 | 0.434 | 14,191 |
| Dunmore Lane | 0.237 | 0.584 | 18,030 |
| Ellery Bank | 0.208 | 0.890 | 10,789 |
| Fenwick Shoal | 0.220 | 0.374 | 4,172 |
| Glasson Outer | 0.206 | 0.580 | 7,950 |

## Part B: determinism

1. Committed answer: daily Dunmore Lane and Ellery Bank; weekly Avon Lane, Brannock Deep and Glasson Outer; radar
   only Carrick Inshore and Fenwick Shoal. It rests on F1 and F2 (residual-life law), F3 (genuine shares) and F4
   (2027 transits), combined as alerts times genuine share over share reported, per 2021 to 2026 transit, times 2027
   transits.
2. Deciding steps: the residual-life law (length bias), the genuine share (chance names), the 2027 transits (the
   scheme), **and the combine's basis (a constant per-transit rate over 2021 to 2026, unstated)**.

### Fork list (run in code; tiers in sector order A B C D E F G)

| # | Fork | Figures | Tiers | Graded figure leaves band? | Call flips? | Pin |
|---|---|---|---|---|---|---|
| 1 | Residual-life law beyond lognormal and Weibull, full log: generalised gamma (-1271.1), two-exponential mixture (-1271.2), gamma (-1272.5, shape fitted to about 0), log-logistic (-1272.9); exponential (-1293.7) and Erlang-2 (-1315.9) refused | F1 0.245 to 0.272; F2 0.205 to 0.219; Glasson 83.6 to 89.1 | WWRDDRW | F1 0.272 (gamma) above 0.268 | no | band (FIX_NOW) |
| 2 | Tracking cut at 36 or 24 h, every family | F1 0.219 (log-logistic 24 h) to 0.279 (gamma 24 h); F2 0.185 (mixture 24 h) to 0.219; Glasson 83.6 to 98.8 | WWRDDRW | F1 and F2 both | no | band (FIX_NOW) |
| 3 | Likelihood over pooled checks instead of per find | lognormal (1.474, 1.244), F1 0.236, F2 0.197, Glasson 92.6 | WWRDDRW | no | no | note |
| 4 | Re-sightings read as lifetimes (wrong approach 1) | F1 0.433, F2 0.322 | RRRWDRR | yes | yes | pinned: 994 of 994 finds lie inside their patrol's on-task window (patrol_flights.csv); "discharges are made at any hour" (operations manual C0.2); field practice treats an unadjusted length-biased sample as an error |
| 5 | Birth-time integration grid (F2) | exact 0.2055; hourly on the hour 0.2016 (Glasson 90.7), on the half hour 0.2094 (87.3); Monte Carlo seeds 1, 2, 3: 0.2054, 0.2062, 0.2067; 3-hourly 0.1844 (99.1); 6-hourly from 00:00 0.1618; 12-hourly from 06:00 0.1328; daily at 06:00 or 18:00 about 0.133 | WWRDDRW to 3 h; fixed-hour grids just after the 05:50 and 17:40 passes flip Carrick (and Avon or Brannock to daily) | 3 h grid below 0.191 | fixed-hour grids only | coarse fixed-hour grids are an integration error against C0.2 "at any hour", not a reading; the blocks state exact integration; hourly grids stay inside the band |
| 6 | Births flat over the six years instead of following monthly transits | F2 0.2057 | WWRDDRW | no | no | note |
| 7 | Usable scene by wind [2.5, 11) instead of the catalogue flag | F2 0.2058 | WWRDDRW | no | no | the flag follows the handbook's 2.3 rule with 2.5 exclusive and 11 inclusive (61 scenes at 2.5 flagged N, 47 at 11.0 flagged Y) |
| 8 | Partner scenes left out | F2 0.1670; Carrick 76.9 | WWWDDRW | yes | yes | pinned: radar_service_handbook.pdf 1.2 (partner scenes are scenes), 1.3 (the catalogue lists every scene) and 2.3 ("Detection does not depend materially ... on the platform") |
| 9 | One-hour rule dropped from the reported share; F1 read as residual life after the find | over all discharges F2 0.1869, Glasson 97.8; unconditional S(12) 0.227; residual S_R(12) 0.410 | WWRDDRW | F1 0.227 and 0.410 | no | pinned: the prompt ("A discharge counts if its slick stays visible for an hour or more", "how long slicks last, as the share of counted slicks"); patrol_policy_2027.docx 3.1 |
| 10 | Re-processed rows kept | Glasson 92.0 | WWRDDRW | no | no | pinned: handbook 3.2 ("a repeated id is the same feature") |
| 11 | Chance rate pooled over sectors (0.105) | Avon 116.8, Glasson 80.3 | WWRDDRW | F3 Avon 0.513 | no | data: the sector rates run from 0.038 to 0.160 |
| 12 | q by sector instead of pooled | Fenwick 88.5, Glasson 107.8 | WWRDDWW | yes | yes (Fenwick) | breaks an identity: Fenwick's genuine share becomes 1.26 (1 named of 5 confirmed); a common q is not rejected (chi-square 8.76, p about 0.19) |
| 13 | Named or flight oil taken as oil (wrong approach 2) | Avon 0.391, Brannock 0.417 | WRRWDRR | yes | yes | pinned: the shifted-date runs (manual C5.2) name vessels at 0.160 of Avon's alerts where none can be the polluter; 51 of 131 confirmed slicks have no named vessel |
| 14 | Genuine share from the verification flights, corrected for slicks gone before arrival (0.9 times S_R(delay)) | Avon 0.363, Brannock 0.843, Glasson 0.878; daylight flights only: Avon 0.387 (28 flights), Brannock 0.997 (6) | WWRDDRW | **Avon and Brannock both** | no | not refuted, imprecise: Avon rests on 19 confirmations; 199 of 313 flights are outside 08:00 to 16:00, where the manual's 0.90 (C2.1, "in daylight") is not filed; the pooled flights fit the blocks' shares (121.9 oil predicted, 131 observed) |
| 15 | Transit models: two harmonics, no smearing, linear scale, post-scheme level; no step at July 2025; the 2021 to 2026 average | Carrick 14,172 to 14,257, Dunmore 17,891 to 18,043; no step 14,800 / 17,437; average 17,061 / 12,593 (Dunmore 130.0) | WWRDDRW; average WWRWDRW | no step (Carrick) and the average | the average only | pinned: notice_to_mariners_2025_14.pdf 1.1 and 4.1 (the step); the average is the blocks' own hurried figure |
| 16 | Transit elasticity fitted instead of one-for-one | 0.54 (95% CI -0.5 to 1.56; likelihood-ratio against 1: 0.74); Dunmore 158.1, Glasson 85.5 | WWRDDRW | no | no | note |
| 17 | **Per-transit rate trending, not constant** (common log-linear trend projected to 2027) | lognormal: Glasson 78.1, Avon 85.9, Dunmore 165.0; **log-logistic: Glasson 73.4 (totals) / 73.5 (genuine)**; gamma about 76.2 | lognormal WWRDDRW; **log-logistic WWRDDRR** | no | **yes (Glasson)** | **NO PIN FOUND.** Nothing filed says the 2021 to 2026 rate per transit is 2027's. On the blocks' own basis the constant rate is rejected at p 0.006 (on the genuine basis the same -0.037 has p 0.18) |
| 18 | Estimation window or own trend per sector | Avon on its 2025 to 2026 genuine rate **60.7**, own trend 51.1 (-0.177 a year, p 0.059); Carrick own trend 75.7; 2026 alone: Avon 53.6, Brannock 59.4, Dunmore 139.6, Glasson 80.7 (73.5 on totals); 2025 to 2026 on totals: Glasson 76.4, Avon 84.5 | crossings at Avon, Carrick, Glasson | no | **yes** | **NO PIN FOUND.** Practice favours pooling: by-sector trends jointly p 0.63, Avon's break p 0.074, single years are weak. Avon's two-year reading is still one a competent forecaster could take |
| 19 | Tier lines and inclusivity | 75 and 150; no figure within 3 of a line on the blocks' method | n/a | n/a | n/a | pinned: the prompt and policy 2.1 |
| 20 | 2027 window | calendar year 2027 | n/a | n/a | n/a | pinned: the prompt and policy 2.2 |

### Strongest rival
The most rigorous standard design the pack affords that is not the blocks' method is a Poisson model of each sector's
yearly alerts, with exposure transits times that year's reported share and a common time trend. It is the blocks' own
combine with the stationarity relaxed, and the data prefer it to the constant rate (likelihood-ratio 7.63). Alone it
files the golden's tiers, but at 78.1 Glasson Outer's margin falls from 13.9 to 3.1. That is inside the spread of the
residual-life forms the blocks' bands already admit (log-logistic Glasson 83.6, -6 per cent), and the crossed variant
files 73.4. I found no figure in the shipped files that refutes the trend or the log-logistic law. The log-logistic is
1.8 log-likelihood below the lognormal, and its falsification prediction of 8.26 hours sits within about 1.2 standard
errors of the observed 9.80.

### Convention check (own first attempt against the author)
- The basis of "expected in 2027" (the 2021 to 2026 rate per transit, carried flat): **unstated.** The prompt says
  "the genuine oil discharges a sector is expected to see that year"; policy 1.2 repeats it. No line says how the
  record sets the expectation. Searched both ways: nothing supports a trend either. The data are the only arbiter and
  they lean against the author's reading (p 0.006 on the blocks' basis).
- Per-transit scaling itself: supported by policy 3.2 (genuine discharges come from ships) and the notice (ships
  moved). Dunmore's alerts rose from 46 to 50 a year to 64 and 60 after July 2025, and Carrick's fell. A free
  elasticity keeps the call (fork 16). Forced enough.
- The one-hour rule, tier lines and the 2027 window: stated (rows 9, 19, 20).

### Prompt-instruction replay
- "The tier follows the genuine oil discharges a sector is expected to see that year": followed.
- "Under 75 ... 75 to 150 ... over 150": followed.
- "A discharge counts if its slick stays visible for an hour or more": followed (F1 as S(12)/S(1); share reported
  over discharges of an hour or more).
- "give the expected number ... and its tier, in a CSV with one row per sector": the written answer gives all seven
  in the Combine. Followed.
- "the share of counted slicks still visible after 12 hours": followed.
- "what share of each sector's discharges", "what share of each sector's radar alerts", "each sector's expected ship
  transits": values only for the graded sectors (must-fix, wording only; a literal solver files the same call).
- "Put the tiers first in a workbook": not checkable from the written fields.

### Margin
Glasson Outer 88.9 against 75 (stated margin 13.9). Across the defensible variants it runs from **73.4** (trend with
log-logistic) to 98.8 (mixture, 24-hour cut). On the blocks' frame (no trend) the low end is 83.6, a margin of 8.6
against a spread of 15.2: thin, a note. With the trend the margin is 3.1, and one defensible variant crosses: **fail**.
Avon Lane 97.8 against 75 runs from 60.7 (two-year genuine window) to 105.2: a variant crosses on the same unpinned
point. Brannock Deep 98.0 (low 80.7 under the trend with log-logistic). Dunmore Lane 186.1 against 150 (low 154.2 under
the trend with log-logistic; 139.6 on 2026 alone). Carrick Inshore 61.9 against 75 (high 75.7 on its own noisy trend,
p 0.77).

### Reproducibility
The blocks use no random step (the integration is exact) and state no seed; none is needed. My Monte Carlo
integration of F2 at seeds 1, 2 and 3 gives 0.2054, 0.2062 and 0.2067, and Glasson 89.0, 88.6 and 88.4, with the same
tiers.

### Data anomalies
- 39 re-processed alert rows: pinned by handbook 3.2.
- 316 alert scene times carry offsets (+01:00 and +00:00); UTC parsing settles them and scene ids carry the time.
- 6 filled transit rows: kept; no effect beyond rounding.
- The usable flag at exactly 2.5 and 11.0 m/s follows the handbook; 155 scenes with no wind keep the analyst's flag.
- Three same-instant scene pairs, one both usable: negligible.
- Verification outcomes are spelt three ways for nothing found (NIL, "nothing found", "NOTHING FOUND"): hygiene;
  they matter only to the flight route.
- Slick lengths are entered in km or nm: unused.

None changes a graded figure.

### Giveaways
None. No input states a tier, a deciding figure, a copy of the CSV or a script. A scan for the figures matched only
coordinate digits.

## Audit lines

- **correctness:** the author's answer is correct on its own method. Every deciding figure reproduces (table above).
  The blocks' claims about the transit shortcut, the largest rebuild move, the falsification predictions and route 6
  do not.
- **figures_checked:** 0.251, 0.205, 0.429, 0.638, 14,190, 18,030, the seven expected counts and tiers, 0.433,
  0.322, 0.391, 0.417, 0.566, 17,061, 12,593, 9.80, 9.95, 14.97, the routes' figures.
- **mismatches:** the transit shortcut moves no tier (false: Dunmore 130.0, weekly); largest rebuild move 3.6
  (false: -5.3 log-logistic, +9.9 mixture at 24 h); falsification 9.95 / 14.97 (mine 9.02 to 9.24 / 13.91 to 14.41,
  method not stated); route 6 reads two ways (14,251 / 17,949 or 11,901 / 21,180).
- **decision_reproduces:** yes on the blocks' method.
- **determinism:** not_pinned.
- **unpinned_forks:** (1) the 2027 expectation's basis: a common per-transit trend (p 0.006 on the blocks' basis) with
  the log-logistic law files Glasson Outer 73.4, radar only (tiers WWRDDRR); (2) the same point read as a recent
  window: Avon Lane on 2025 to 2026 genuine discharges files 60.7, radar only.
- **giveaways:** none.

## On the brief's thin spots

- F1 against laws beyond lognormal and Weibull: 0.219 to 0.279 over the four other families and three cuts; no tier
  moves; the 0.233 to 0.268 band is too narrow.
- F2 against coarse birth grids: hourly grids land 0.2016 and 0.2094, inside the band. A 3-hourly grid gives 0.1844,
  outside the band, with the same tiers. Only fixed-hour grids aligned just after the passes flip tiers, and those
  are an integration error, not a reading. The lifetime forms also push F2 to 0.185 at the low end.
- Avon Lane's probable-oil figure 0.391 against the 0.416 to 0.442 band: excluded, 0.025 under the floor. But the
  survival-corrected flight route lands 0.363 (daylight flights 0.387), below the floor. A band wide enough for that
  route also admits 0.391, so the rubric may have to grade Avon by side or move the graded genuine share to a sector
  where the routes agree (Ellery Bank: matching 0.890, flights 0.897, hurried 0.584).
- Whether a generous route earns 45 or more: not priced here. Scores, Part C and Part D belong to `effort.py` and
  the holistic pass. For effort.py: a route that rebuilds the residual life and the chance-netted share but takes the
  average transits files Dunmore weekly; one that adds a trend files Glasson radar only under the log-logistic law.
- Glasson Outer's margin over 75: 13.9 on the blocks' frame; 8.6 at the lowest lifetime form; 3.1 under the common
  trend; -1.6 crossed.
- Pins: the 2027 window, the one-hour rule and the tier lines are pinned (prompt and policy 2.1, 2.2, 3.1). How the
  results combine is pinned in its parts: policy 3.2 makes a genuine discharge a ship's; the handbook's 2.3 and 2.5
  give one alert per reported slick at 0.85; the notice moves the ships. The basis is not pinned: the rate per transit
  held at its 2021 to 2026 level.

## must_fix

1. **SEND_BACK (prompt or pack; route `/fix-determinism`): pin the basis of "expected in 2027".** Add one WHAT
   sentence. In the prompt: "Expect each sector to see discharges in 2027 at the rate per ship transit its 2021 to
   2026 record shows." Or in `patrol_policy_2027.docx` section 3: "3.5 A sector's expected discharges for a year are
   its genuine discharges per ship transit over the previous six years, applied to the transits expected in the
   year." Either closes forks 17 and 18. Glasson's low end returns to 83.6 (log-logistic), a thin note, not a fail.
   The pack alternative is the architect's: regenerate so the per-transit rate is stationary and Glasson clears twice
   the lifetime-form spread. Re-judge once after the fix.
2. **FIX_NOW (blocks): the Combine's "The transits move no tier by themselves".** With the 2021 to 2026 average
   (17,061 / 12,593), Dunmore Lane files 130.0, weekly. Restate.
3. **FIX_NOW (blocks): the rebuild battery and its "largest rebuild move of 3.6".** Add the log-logistic (F1 0.263,
   Glasson 83.6), the generalised gamma (0.252, 89.1), the two-exponential mixture (0.245, 87.5; 24 h: 0.228, 98.8)
   and the cuts under each. Restate the largest move (-5.3, +9.9) and the margin note.
4. **FIX_NOW (blocks, bands):** F1 0.233 to 0.268 to at least 0.215 to 0.285 (admits 0.219 to 0.279; excludes 0.433).
   F2 0.191 to 0.220 to at least 0.180 to 0.225 (admits 0.185 to 0.219; excludes 0.322).
5. **FIX_NOW (blocks): the falsification check.** 9.95 and 14.97 do not reproduce from the description. Name how the
   prediction is formed (age at first detected usable scene, the one-hour rule, chance names in or out), or drop
   the figures. 9.80 observed reproduces.
6. **FIX_NOW (blocks): valid route 6.** Name the growth ("the fitted yearly trend, 1.028 and 1.021" gives 14,251 /
   17,949) and restate the figures.
7. **FIX_NOW (blocks): completeness.** Give all seven sectors' share reported, genuine share and 2027 transits in
   the written answer (table in Part A).
8. **FIX_NOW (blocks): the alternatives box.** Add the survival-corrected verification-flight route with its figures
   (Avon 0.363, Brannock 0.843, same tiers) and why it cannot carry a ±3 per cent band: 19 Avon confirmations, and
   199 of 313 flights fly where no sighting rate is filed. Add q by sector as ruled out (Fenwick's genuine share
   1.26). Decide whether Avon's genuine share is graded by number or by side.

## Fix

- **Where:** the prompt (preferred) or `patrol_policy_2027.docx` section 3 for the basis pin, then a re-cut of
  `target.zip` and a re-judge. `submission.md` for items 2 to 8.
- **Exact change:** the basis pin of must_fix 1 (a WHAT pin: the rate per ship transit over the 2021 to 2026 record,
  applied to 2027's transits); the bands of must_fix 4; the sentences of must_fix 2, 3, 5, 6, 7 and 8.
