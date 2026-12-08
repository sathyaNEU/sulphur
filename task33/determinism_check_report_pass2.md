# task33 determinism check, pass 2 (2026-12-08)

In-house replay of the platform's Holistic Audit v6, determinism mode (Step 0, Part A, Part B; the runs' reading and the
convention check on runs wait for the runs). Workspace `/tmp/holistic-task33-determinism-rr1dcyfa`; manifest md5s:
prompt.txt `4f6ccde5bdd205df1edab25f604fcf22`, target.zip `adc3073beedd2d115589c1a31670e553`, submission.md
`e37028cb00bd4db7394e0eb1c7eaa283`. The scripts are in the workspace `work/` folder (s1*.py, s2*.py, s3.py, comb.py).
Nothing random appears in the blocks or in this rebuild.

## Verdict

**DETERMINISTIC.** **Disposition: FIX_NOW** (answer blocks only: one missing convention sentence, two band tops, two
wordings, one claim corrected). The call (North Arm and East Passage) rebuilds from the shipped files: NAR 3.767, EPA
1.436, MCH 1.109, HEN 0.932 points over target (blocks: 3.71, 1.43, 1.12, 0.93). Run singly, every defensible
convention keeps the call. Every fork that crosses the line, run singly or stacked, either has a quoted pin or is
refuted by a figure computed from the shipped files. The margin is thin when two forks are stacked (see Margin).

## Audit lines

- **correctness:** correct. Every graded figure rebuilds within its band, and nearly all within 1.5 per cent of the
  blocks. One exception: EPA monitored hours in the year just ended rebuild at 2,243 (blocks 2,324, band 2,109 to
  2,493). 2,243 is the figure the blocks give for their own valid route 5.
- **figures_checked:** 2 per-structure rates, 9 expected outages, 18 hours-dark figures, 18 monitored-hours figures,
  9 Combine points, all 6 valid routes, both wrong approaches, the slice check, the likelihood ratios, the yield
  checks and every hurried figure quoted.
- **mismatches:** none outside a band. Wording and claim mismatches are listed under Fix.
- **decision_reproduces:** yes. NAR and EPA; MCH third at a gap of 0.327 (blocks 0.31).
- **determinism:** pinned.
- **unpinned_forks:** none.
- **giveaways:** none. No input states the call, the decisive figures or a deliverable, and no input is a script. The
  monthly return (`availability_returns_2019-2027.xlsx`) ranks Main Channel (+0.399) and Harbour Entrance (+0.287)
  first for 2026-27. That is the hurried method, not a giveaway, and is noted for the build's own Gate G.

## Step 0

- The answer is present: the call, every asked figure, and a labelled Step-by-Step (Independent steps 1 to 3, Combine).
- The inputs belong to this task: the nine districts and codes, SL-40, MS-04, the 2027-28 plan and the works programme
  are all in the pack.

## Part A: figures derived, then compared

| Figure | Mine (method) | Blocks | Agree |
|---|---|---|---|
| Dedup | 3,342 tickets, 779 "from VTS" copies dropped, 2,563 outages (2,296 desk, 267 round) | same | yes |
| S1 joint fit (structure hazard with cosine winter term; per-passage chances) | beacon 0.4556, buoy 0.6472, amplitude 0.575, general 0.0220, pilot 0.2495 | 0.456, 0.646, 0.574, 0.0223, 0.2413 | yes |
| S1 LRs | one chance 60.33; no winter term 420.78; district chance 3.59 on 8 df | 59.65; 421.04; 3.54 | yes |
| S1 hours per outage 2027-28 | HEN 62.9, MCH 68.6, INB 182.4, EPA 320.1, MAR 194.9, NAR 590.9, KEL 190.5, OBK 125.7, SRE 277.5 | 63.3, 69.2, 180.9, 316.6, 193.5, 586.0, 188.6, 125.0, 275.8 | yes, all in band |
| S1 hours dark 2026-27 (posterior spread back plus open spells) | HEN 805, MCH 879, INB 1,777, EPA 1,025, MAR 14,600, NAR 48,622, KEL 12,221, OBK 2,264, SRE 8,077 | 811, 886, 1,763, 1,013, 14,477, 48,179, 12,104, 2,251, 7,992 | yes |
| S1 hurried read (report to repair) | NAR 48.4 h, 3,667 h | 48.2, 3,628 | yes |
| S1 waits | NAR wait 3.11 nights; relit on site 191 of 267 = 0.715 | same | yes |
| S3 rates (= the S1 joint fit parameters) | 0.4556, 0.6472 | 0.456, 0.646 | yes |
| S3 expected outages | HEN 11.8, MCH 12.0, INB 10.3, EPA 6.3, MAR 83.0, NAR 89.4, KEL 66.9, OBK 20.3, SRE 33.4 | 11.8, 12.0, 10.3, 6.3, 82.9, 89.3, 66.8, 20.2, 33.4 | yes |
| S3 hurried reads | last year: 4 of 9 inside (EPA 3); record a year: 6 of 9 inside (OBK 24.1); no works: OBK 22.4 | 4 of 9, 6 of 9 (24.2); 23.3 | yes (OBK 22.4 against 23.3, both out of band) |
| S2 firmware swap | 6,989 nights on 46 units put back; 727,727 LIT | same | yes |
| S2 pairs (67 low lanterns, 0.01 V grid, crossing rule) | Swanwick median about 12.20 and 12.53 to 12.59, Ketch Point about 11.84 to 11.87 and 12.13 to 12.18 | 12.20 and 12.57; 11.85 and 12.14 | yes |
| S2 slice check | 3,036 nights; Ketch Point 1.0133, Swanwick 0.6498, difference 0.3635 | 3,036; 0.3636 | yes |
| S2 hours 2026-27 | HEN 1,056, MCH 1,157, INB 3,357, EPA 2,243, MAR 4,195, NAR 354, KEL 4,266, OBK 5,443, SRE 5,077; logged only: EPA 587 | 1,058, 1,157, 3,312, 2,324, 4,191, 354, 4,311, 5,443, 5,091; 587 | yes (EPA -3.5%, in band) |
| S2 yield | fleet median 3.417 Ah per kWh/m2, 0.0500 per W; median ratio 1.0004; per-W F 3.25 on 249 and 52,614 df (p 9e-60) | 3.43, 0.0501, 0.9996, F 3.55 | yes |
| S2 fault hours | EPA 523.7 h a year; darkness 2027-28 4,331.9 h | 524.8; 4,331.9 | yes |
| S2 hours 2027-28 (the 183 unfitted lanterns at the maker's pair) | HEN 1,219, MCH 1,445, INB 3,905, EPA 3,048, MAR 4,927, NAR 527, KEL 4,239, OBK 5,742, SRE 5,381 | 1,214, 1,456, 3,913, 3,073, 4,925, 540, 4,238, 5,790, 5,407 | yes |
| Combine | NAR 3.767, EPA 1.436, MCH 1.109, HEN 0.932, INB 0.70 | 3.71, 1.43, 1.12, 0.93, 0.70 | yes |
| Wrong approach 1 data check | HEN plus MCH: pilots 5,867 of 46,891 passages, 114 of 187 desk reports | same | yes |

The S2 2027-28 figures reproduce only when the 183 lanterns that never fell under 12.30 V are run at the maker's 11.85
and 12.15 V. The blocks do not state this (Fix 1).

## Part B: forks run in code, each beside the blocks' reading

The deciding step is the second slot: East Passage against Main Channel. The blocks' gap is 0.327.

| # | Fork (source) | Graded figure leaves its band? | Call | Pin |
|---|---|---|---|---|
| 1 | S1: one chance for pilot and general passages (box wrong approach 1) | Yes: HEN 90.6, MCH 107.4 | **Flips**: MCH 1.372 against EPA 1.356 | Pinned by a data check: in HEN and MCH, pilots are 5,867 of 46,891 passages (12.5%) but log 114 of 187 desk reports (61%), which a pooled chance cannot reproduce; LR 60.33 |
| 2 | S1: general chance fitted within each district (box valid route 2; the caller's ask) | No: EPA 280.1 and 887, INB 200.7 and 1,942, KEL 144.4 and 9,348, MCH 73.9 | Holds, gap 0.169 | Valid (LR 3.59 on 8 df) |
| 3 | S1: fit window October 2021 to September 2027 (valid route 1) | No: NAR 577.3 and 47,383, EPA 309.6 and 985 | Holds, gap 0.298 | Valid |
| 4 | S1: forward traffic. Last season (blocks); two-season mean; 2025-26 alone | 2-season mean: no (EPA 337.5, NAR 584.7, MCH 66.1, SRE 280.7). 2025-26 alone: EPA 360.4, just over 353.1 | Holds; a longer window raises EPA more than MCH | Windows reaching before May 2024 are refuted by the traffic break in NAR and SRE (NAR general 3.2 to 3.5 a night falls to 1.45 to 1.48). The blocks' test statistics are unnamed (Fix 3) |
| 5 | S2 2026-27: battery-save hours added on FAULT nights | No: INB 3,401, MAR 4,224 | Not in the call | MS-04 3.3 counts unavailable aid-hours, so an hour counts once |
| 6 | S2 2026-27: LVD nights without the battery-save hours before disconnect | Yes: INB 2,983, KEL 3,815, MAR 3,823 (6 of 9 inside) | Not in the call | MS-04 3.1 ("does not show its charted character at its nominal range") with TD-SL40 3.1 and 3.2: disconnect at 11.80 V lies at or below every battery-save setting, so the lamp ran at 40 per cent first |
| 7 | S2: pairs fitted on LIT nights only, dusk under 12.70 (valid route 5) | No: no pair moved in my rebuild; EPA 2,243 | Holds | Valid |
| 8 | S2: the maker's 11.85 and 12.15 V everywhere (box wrong approach 2) | Yes: EPA 1,493 | **Flips** to NAR and HEN | Pinned by the slice check: observed 0.3635, maker's pair 0.0000 |
| 9 | S2 forward: pair for the 183 unfitted lanterns. Maker's (reproduces the blocks) or depot median | No: depot median gives EPA 3,372 (top 3,384), MCH 1,652 (top 1,692), OBK 6,073, SRE 5,728 | Holds, gap 0.363 | Not stated in the blocks: FIX_NOW (Fix 1) |
| 10 | S2: capacity as a straight line in age | No: EPA 3,086, all nine inside | Holds, gap 0.337 | Valid |
| 11 | S2 yield: median ratio (valid route 6) | No: EPA 3,016 | Holds, gap 0.309 | Valid |
| 12 | S2 yield: partial pooling of yield per W (empirical Bayes; the strongest rival) | No: EPA 2,976 | Holds, gap 0.290 | Valid |
| 13 | S2 yield: one yield per W for the fleet | EPA 2,732 and OBK 5,131 out, 7 of 9 inside | Holds alone, gap 0.155 | Refuted by a computed figure: F 3.25 on 249 and 52,614 df (p 9e-60) from the telemetry and solar files |
| 14 | S2 yield: days picked by their own next dusk under 12.65 V | Yes: HEN 1,746, MCH 2,198 | Holds (gap 0.396) | Selection on the outcome (mean ratio 0.958 to the main yield) |
| 15 | S2: climate seasons 2019-27 only, or 30 years | Yes: 2019-27 gives EPA 2,243, HEN 766 | Holds, gap 0.116 | MS-04 4.1: "assessed over the full daily solar record ... from 1 October 1965" |
| 16 | S2: fault and battery-save hours combined as a plain sum, against the fault-share discount | No: +9 h on EPA | Holds | Immaterial |
| 17 | S2: the year just ended used as 2027-28 | Yes: EPA 2,243 | Holds, gap 0.106 | "that year has to be estimated" |
| 18 | S3: outage rate by district instead of by structure | INB 8.7 and SRE 29.4 out, 7 of 9 inside | Holds | Prompt: "the authority-wide outage rate per lit year of a beacon and of a buoy" |
| 19 | S3: lit nights from the logged records (plain count, valid route 3) or from S1's estimated dark | No: 0.438 and 0.620; NAR 85.7; all nine inside | Holds, gap 0.300 | Reads two ways in the blocks (Fix 2) |
| 20 | Combine: shortfall as a ratio to target, or as total hours | n/a | Ratio files MCH and HEN (6.55, 5.66); total hours files NAR and MAR | MS-04 3.3: "falls short of its target by the amount it exceeds the target ... in per cent" |
| 21 | Stacked: route 2 with the fleet yield per W | n/a | **Flips**: MCH 1.165, EPA 1.163. With route 1 too: MCH ahead by 0.028. With S3 plain count: 0.022 | The fleet yield is refuted (row 13). Swapping in the partial-pooling rival: EPA ahead by 0.132; with route 1 too, 0.108 |

**Strongest rival** (rule 2): within-district report chances, the 2021-27 window and partially pooled panel yields.
EPA stays ahead by 0.108.

**Box and seeds:** all six valid routes reproduce and keep the call. Both wrong approaches cross the line and both pins
are real. There is no random step.

**Margin (Part B 7):** run singly, the defensible variants put the gap between 0.155 and 0.363, against the blocks'
0.327. That spread is about 0.21, and twice it exceeds the gap. This is thin: a note, not a fail.

**Prompt-instruction replay:** the prompt has no how-to instruction. Its WHAT pins (the two districts furthest short
over the year from 1 October 2027, the per-structure rate, the hours per outage beginning that year, and the hours for
the year just ended) are each answered literally.

**Data anomalies:** each is forced by the data, so none needs a policy.
- The VTS desk prefixes aid numbers with the district code.
- The depot's next-morning copies are flagged "from VTS".
- On firmware 3.2.0, 98.3% of nights read dawn above dusk.
- The backup AIS receiver adds no duplicate keys.
- 127 solar days are flagged E; they are kept, and I did not test them separately.

**Not computed:** the S1 forecast with no winter term (refuted in the fit, LR 420.78); valid route 4's 12.75 and 12.40 V
fade cut (the capacity form, row 10, already stays inside).

## Fix (where: the answer blocks; route: `submission-writeup`, the bands and claim through `/fix-determinism`)

1. **Step 2, sub-step 7:** add the missing sentence on the 183 lanterns that never fell under 12.30 V. For example:
   "lanterns whose dawn volts never fell under 12.30 V run at the maker's 11.85 and 12.15 V". Then widen the 2027-28
   band tops so the depot-median reading sits inside with room: East Passage to at least 3,475, Main Channel to at
   least 1,705. The slice check itself shows the Swanwick depot sets its lanterns near 12.20 V, so a solver can defend
   the depot median for these lanterns.
2. **Step 3, sub-step 2:** say which lit nights the rate is fitted on. As written it reads two ways: logged dark nights
   give 0.438 and 0.620; Step 1's estimated dark nights give 0.456 and 0.646, which are Step 1's joint-fit rates. Both
   readings stay inside the bands. For Part D, note that the graded rates are parameters of Step 1's likelihood.
3. **Step 1, sub-step 4:** name the test behind "15.14, 3.10, 4.20 and 21.95" so the window refusals can be rebuilt.
4. **Combine, sub-step 3:** "the nearest the third district comes is 0.140" does not hold. Route 2, route 1 and
   partially pooled yields together reach 0.108. Also state that route 2 with one yield per W for the fleet ties
   (MCH 1.165, EPA 1.163), and that the fleet yield is ruled out by F 3.25 on 249 and 52,614 df.
5. **Step 2, result, East Passage in 2026-27:** recheck 2,324. My all-night fit gives 2,243, the figure of valid
   route 5. It is inside the band either way.
