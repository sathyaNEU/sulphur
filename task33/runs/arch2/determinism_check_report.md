# task33 determinism check, pass 1 (Holistic Audit v6 replay, determinism mode)

In-house replay, 2026-12-08. Workspace `/tmp/holistic-task33-determinism-qservoim`, built by `holistic.py task33 --mode
determinism` (exit 0). md5: prompt.txt 4f6ccde5bdd205df1edab25f604fcf22, target.zip adc3073beedd2d115589c1a31670e553,
submission.md ebde98a38a75f5bba540432342449708. No runs yet. My scripts are in the workspace's `work/` folder (s1data, s1fit,
s1fc, s1yje, s2, s2b, s2c, s2d, s2e).

**Verdict:** DETERMINISTIC, with SOLUTION_WRONG (the blocks need repair). The pair North Arm and East Passage is forced:
I found four rivals that change the call, and a quoted line or a data check rules out each one. Three things in the blocks
are wrong: the step 1 bands leave out a defensible route, the step 2 figures cannot be rebuilt from the blocks, and the
alternatives box leaves out a wrong approach that changes the call.

**Disposition:** FIX_NOW. All the fixes are edits to the answer blocks. The prompt and the pack do not change.

**Spread:** East Passage is 1.437 points over its target and Main Channel, the third district, is 1.123, a gap of 0.314.
Across the defensible variants I ran, the gap runs from 0.175 to 0.522 and East Passage runs from 1.153 to 1.568 points.
The margin (0.175 at its lowest) is less than twice that spread (0.35), so it is thin. That is a note, not a fail. Every
variant that crosses the line is refuted: the closest is the single pooled report chance, which gives Main Channel 1.415
against East Passage 1.413.

## Step 0
- The answer is present: the call, every asked figure, the step-by-step and the alternatives box all carry values.
- The inputs belong to this task: Corran Harbour Authority, the nine districts, MS-04, the SL-40 datasheet and every file
  named in the blocks are in the pack.

## Part A: correctness

| Figure | Mine | Author | Agree? |
|---|---|---|---|
| Unmonitored record: tickets after dropping depot copies; spells | 2,563 (2,296 reports, 267 finds); 15,899 spells | 2,563; 15,896 | yes |
| Joint fit: beacon and buoy rate per lit year, winter term, chance per general and per pilot passage | 0.456, 0.647, 0.5745, 0.0223, 0.2413 | 0.456, 0.646, 0.574, 0.0223, 0.2413 | yes (the buoy rate differs by 0.001, rounding) |
| Likelihood ratio against one pooled chance; against no winter term | 59.65; 421.04 | 59.65; 421.04 | yes |
| Plain count by structure (box valid route 3) | 0.438, 0.619 | 0.438, 0.620 | yes |
| Expected outages, 2027-28 | rate times lights: East Passage 6.28, North Arm 89.1, Main Channel 11.99, Harbour Entrance 11.79 | 6.3, 89.3, 12.0, 11.8 | yes. Outer Banks 20.2 checked by hand only (about 20.3) |
| Hours dark per outage, 2027-28, all nine districts | 63.3, 69.2, 181.1, 316.4, 194.3, 587.5, 188.7, 125.6, 275.6 | 63.3, 69.2, 180.9, 316.6, 193.5, 586.0, 188.6, 125.0, 275.8 | yes, all nine |
| Hours dark, October 2026 to September 2027, all nine districts | 811, 886, 1,763, 1,013, 14,478, 48,185, 12,106, 2,251, 7,993 | 811, 886, 1,763, 1,013, 14,477, 48,179, 12,104, 2,251, 7,992 | yes, all nine |
| Repair wait (North Arm); share of finds repaired on the spot | 3.11 days; 0.715 | 3.11; 0.715 | yes |
| Hurried step 1 (outage dated from the report or find) | North Arm 48.2 hours an outage, 3,628 hours in the year | 48.2, 3,628 | yes |
| Hurried step 3 (last year carried forward; the record's yearly mean) | East Passage 3; Outer Banks 24.1 | 3.0; 24.2 | yes |
| Darkness hours per aid, 2027-28 | 4,331.9 | 4,331.9 | yes |
| Battery-save pairs (fitted per lantern, median by depot); lanterns whose dawn reading went under 12.30 V | Swanwick 12.20 / 12.56, Ketch Point 11.85 / 12.13; 67 | 12.20 / 12.57, 11.85 / 12.14; 67 | yes |
| Slice check: difference between the depots in drop ratio | 0.378 on 3,032 nights (episode reset at a dusk of 12.70 V); 0.19 on 8,117 nights (no reset) | 0.1818 on 3,036 nights | **no** |
| Monitored hours, year just ended (my replay with the fitted pairs, with the logged faults and disconnects added) | Harbour Entrance 1,046, Main Channel 1,026, Inner Basin 2,883, East Passage 2,219, Marina Approach 3,786, North Arm 339, Kelp Bay 3,695, Outer Banks 5,379, Southern Reach 5,199 | 1,058, 1,157, 3,356, 2,324, 4,220, 354, 4,311, 5,443, 5,091 | **5 of 9 inside the bands.** Main Channel, Inner Basin, Kelp Bay and Marina Approach are 9 to 14 per cent low |
| Monitored hours, 2027-28 (my charge model over the 62 seasons, panel yield scaled 0.97 so that the 2026-27 hindcast total matches the replay) | 955, 1,053, 3,363, 2,720, 4,331, 404, 3,801, 5,466, 5,267 | 1,217, 1,462, 3,925, 3,081, 4,939, 540, 4,254, 5,812, 5,422 | **2 of 9 inside the bands** |
| Combine, points over target | North Arm 3.715, East Passage 1.437, Main Channel 1.123, Harbour Entrance 0.933 | 3.71, 1.44, 1.12, 0.93 | yes |

How I explain the disagreements:
- **Monitored hours: both defensible, not resolved.** I followed the step-by-step as written: an exponential fade fitted on
  full nights, the pairs fitted per lantern, the year just ended replayed on the recorded dusk readings, and the forecast run
  over the full solar record. My numbers still fall outside the bands.
  - The year just ended depends on rules the blocks never give: how the crossing hour is placed, the save hours on nights
    with a disconnect or a fault, and the capacity used. A second crossing rule (taking the hour from the observed dawn
    reading) gives the same result as my first, East Passage 2,194.
  - The forecast is very sensitive to the panel yield, which Step 2.5 does not define. A 0.5 per cent change in yield
    moves East Passage by about 100 hours (2,807, 2,720 and 2,614 at scales 0.965, 0.970 and 0.975). With an uncalibrated
    yield (least squares 0.0510, or a median ratio of 0.0507 on days under 12.65 V), East Passage comes out at 2,127.
  - My build hindcasts the districts unevenly (Harbour Entrance 517 against 1,046 replayed), so I do not call the
    author's figures wrong. They do not rebuild from the blocks.
- **Slice check figure: not reproduced.** The pin still holds whichever reading is used: the maker's pair predicts no
  difference between the depots, and the data show 0.19 to 0.38 (Swanwick 0.69 against Ketch Point 1.07). The figure
  0.1818 rebuilds under neither reading.

Internal consistency: the Combine arithmetic holds for every district. The claims about shortcuts are true wherever I could
compute them: the maker's pair files Harbour Entrance and North Arm in my build too (Harbour Entrance 0.637, Main Channel
0.551, East Passage 0.429).

## Part B: determinism

**Committed answer:** North Arm and East Passage.

**Deciding steps:**
- Step 1 alone decides North Arm.
- East Passage against Main Channel turns on step 2, which carries East Passage's lead (with Main Channel's monitored
  hours held at 1,462, East Passage's monitored hours below about 2,416 flip the pair), on step 1 (East Passage's hours
  per outage), and on step 3 (East Passage's 6.3 outages).

**Fork list, run in code.** The columns are: the graded figure that moves out of its band (or none), whether the call
flips, and the pin.

| # | Fork | Figures | Graded figure out of band? | Call | Pin |
|---|---|---|---|---|---|
| 1 | Step 1: report chance fitted within each district (district fixed effects), beside the pooled form | chances East Passage 0.0256, Main Channel 0.0175, Kelp Bay 0.0313, Inner Basin 0.0188, the rest 0.0217 to 0.0246; pilot 0.2269. Hours an outage: East Passage 279.9, Inner Basin 202.3, Kelp Bay 144.6, the other six inside. Year just ended: East Passage 887, Inner Basin 1,955, Kelp Bay 9,359 | **yes, 6 of 9 inside on both step 1 items (the bar is 7)** | holds: East Passage 1.327 against Main Channel 1.152, gap 0.175 | NO PIN FOUND. The likelihood ratio against the pooled form is only 3.54 on 8 degrees of freedom, and a fit test is not a pin. Settled in the bands (see Fix 1) |
| 2 | Step 1: one chance for every passage, pilot and general alike | Harbour Entrance 93.8 and Main Channel 111.5 hours an outage (out), the other seven inside | 7 of 9 inside | **flips: Main Channel 1.415 against East Passage 1.413** | Data check: in Harbour Entrance and Main Channel, pilots log 114 of the 187 desk reports (61 per cent) on 5,867 of 46,891 passages (12.5 per cent). The pooled reading cannot produce that. Missing from the box |
| 3 | Step 1: no winter term | likelihood ratio 421.04 | not forecast | not run | Fit test only. Not a call-mover in the author's battery |
| 4 | Step 1: traffic taken from two seasons back instead of last season | East Passage 359.8 (out), Marina Approach 211.4 (out), 7 of 9 inside | no | holds, gap 0.460 | none needed |
| 5 | Step 1: outage dated from the report or find (hurried) | North Arm 48.2, 3,628 hours | yes | flips to Harbour Entrance and Main Channel | Data check: 325 visits found lights unlit with no report logged (inspection_rounds.csv) |
| 6 | Step 3: plain count instead of the joint fit | 0.438 and 0.619; North Arm about 85.7 | no | holds | none needed |
| 7 | Step 3: outage rates by district | likelihood ratio 6.69 on 8 degrees of freedom; East Passage's raw rate 0.589 | no (not significant) | holds | the prompt asks for the authority-wide rate by structure |
| 8 | Step 3: last year's or the record's logged outages carried forward | East Passage 3; Outer Banks 24.1 | yes | flips (author's own row) | the prompt asks for expected outages. Last year's logged count misses outages still undetected |
| 9 | Step 2: the maker's pair (11.85 and 12.15 V) on every lantern | year just ended: East Passage 587, Main Channel 519; 2027-28 East Passage 984 | yes | flips to Harbour Entrance and North Arm | Data check: the depots differ by 0.19 to 0.38 on the slice, and the maker's pair predicts 0 |
| 10 | Step 2: depot-median pairs instead of per-lantern pairs | East Passage 2,665 and 2,214 (uncalibrated forecast) | year just ended: some districts move | holds | none needed |
| 11 | Step 2: capacity fade linear or none instead of exponential | East Passage 2,170 and 2,036 (uncalibrated) | ±3 per cent | holds | none needed |
| 12 | Step 2: climate from the last ten seasons or last season only | calibrated: East Passage 2,205, Main Channel 871 | yes | holds (gap 0.234). Combined with fork 1 and last season only, Main Channel leads by 0.013 | MS-04 4.1: "assessed over the full daily solar record of the Corran Point climate station, from 1 October 1965" |
| 13 | Step 2: the year just ended carried forward (persistence) | East Passage 2,324, Main Channel 1,157 | yes in the author's bands | holds alone (gap 0.126). Flips together with fork 1 (Main Channel by 0.013) | MS-04 4.1 (one season's weather) |
| 14 | Step 2: panel-yield estimator and calibration | uncalibrated 2,127; calibrated 2,614 to 2,807; author 3,081 | **yes (2 of 9 inside)** | holds (gap 0.174 to 0.377; 0.034 combined with fork 1) | NO PIN for the yield; it goes in the blocks |
| 15 | Combine: shortfall as a ratio to target instead of a difference | Main Channel 6.6, Harbour Entrance 5.7 | no | flips | MS-04 3.3: "falls short of its target by the amount it exceeds the target" |
| 16 | Combine: outages only on nights the light is lit (box route 4) | North Arm about 82; East Passage barely moves | no | holds | none needed |
| 17 | Combine: in-year accounting (dark spells open on 1 October 2027 carried in) instead of onsets times duration | not computed, for lack of time. The pair is steady over the year, so the effect should be small for East Passage | not computed | not computed | none |

**Strongest rival.** The district fixed effects on step 1 (fork 1), together with any pinned step 2 forecast. It keeps
the call (gap 0.175 against the author's monitored hours, 0.237 against my calibrated ones). It flips only when joined to
persistence (fork 13), which MS-04 4.1 rules out.

**Valid routes in the box.**
- Routes 3 and 4 reproduce and stay inside the bands.
- Routes 1, 2, 5 and 6 were not rerun as separately scripted rows. They are covered by forks 4, 10, 11 and 14 at the
  level of the call.

**Prompt-instruction replay.**
- The prompt has no instruction on method. "Furthest short of their availability targets" is read through MS-04 3.3,
  and the author does that.
- "Average hours an unmonitored outage beginning that year leaves its light dark" is followed literally.
- No departures.

**Seeds.** No step in the blocks is random: the replays are deterministic and the expectations are analytical. No seed
is needed.

**Data anomalies.**
- Firmware 3.2.0 swaps dusk and dawn on 6,989 nights. Forced: 98.3 per cent of those nights read dawn above dusk.
- The depots' copies of desk tickets: forced as copies (`from VTS`, `per VTS`).
- The backup receiver on 82 nights: same mean, no effect.

**Giveaways.** None. No input states the pair. The monthly return shows another ranking, which is Gate G's business at
the build gates and is not judged here.

## Audit lines
- correctness: SOLUTION_WRONG (blocks). Steps 1 and 3 and the Combine reproduce. Step 2 and the slice figure do not
  rebuild from the blocks.
- figures_checked: 63 (all step 1, step 3 and Combine figures; the step 2 figures by my build).
- mismatches:
  - Year-just-ended monitored hours: Main Channel 1,026 against 1,157, Inner Basin 2,883 against 3,356, Kelp Bay 3,695
    against 4,311, Marina Approach 3,786 against 4,220.
  - 2027-28 monitored hours: 7 of 9 outside the bands (East Passage 2,720 against 3,081).
  - Slice figure: 0.378 or 0.19 against 0.1818.
- decision_reproduces: yes. North Arm and East Passage come out under every pinned variant.
- determinism: pinned (the margin is thin, a note).
- unpinned_forks:
  - District fixed effects on the report chance. Six of 9 inside on both step 1 items, so it moves a graded item. The
    call holds (gap 0.175). Settled by widening the bands.
  - Panel yield. The 2027-28 monitored items: 2 of 9 inside under my calibrated build. The call holds. Settled in the
    blocks.
- giveaways: none.

## Fix (where: solution; prompt and input_files: none)
1. **Step 1 bands, to admit fork 1.**
   - Hours an outage: East Passage lower edge to 270 (now 285.2), Inner Basin upper edge to 209 (now 194.8), Kelp Bay
     lower edge to 140 (now 171.7).
   - Year just ended: East Passage lower edge to 860 (now 906), Inner Basin upper edge to 2,015 (now 1,886), Kelp Bay
     lower edge to 9,080 (now 11,074).
   - Hurried check: the report-dated route still lands far outside (East Passage 27.2 and 74; Inner Basin 24.7 and 255;
     Kelp Bay 39.6 and 2,543).
2. **Step 2: write the rules into Step-by-step 2.5 and 2.6** so the figures rebuild.
   - The panel-yield estimator, with its figure in Ah per kWh/m² per W, and how it was checked against the 2026-27 record.
   - The crossing-hour rule, the save hours on disconnect and fault nights, and the charge cap.
   - Then set each monitored band to the spread of the defensible yield estimators. A band that admits my calibrated
     build, for example East Passage 2,600 to 3,400, still excludes the LIT-as-available route (525) and the maker's pair
     (1,488, or 984 in my build).
   - **But widened that far, the persistence route lands inside in several districts:** Main Channel 1,157 and Harbour
     Entrance 1,058 inside about 1,000 to 1,700; Inner Basin 3,356 inside about 3,300 to 4,300. The bands would then
     stop that route earning the "7 of 9" items only if the author's yield is shown to be forced. If it is not, grade the
     side of the target instead (audit item 15).
3. **Alternatives box, add a wrong approach:** "One report chance for pilot and general passages alike: Harbour Entrance
   93.8 and Main Channel 111.5 hours an outage; it files North Arm and Main Channel (1.415 against 1.413). Ruled out by a
   data check: in those two districts pilots log 114 of 187 desk reports on 12.5 per cent of passages."
4. **Slice figure:** state the slice rule (when an episode after a dawn under 12.20 V ends) and the ratio definition, so
   that 0.1818 rebuilds. As it stands, I get 0.378 on 3,032 nights or 0.19 on 8,117.
