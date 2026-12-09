# determinism-check report, task6 (architecture 8), pass after the fix, 2026-12-09

In-house replay of the platform's Holistic Audit v6, determinism mode (Step 0, Part A, Part B; the runs' reading and the convention check on runs wait for the runs). prompt.txt 188614c764f660a308fa2d114b9a7053, target.zip 2407b9088bc3b42b509d97277f6e4951 (a fresh unzip is byte-identical to the workspace's twelve inputs), submission.md e9378e669db41718c02d7d8a96efdcc2. Workspace `/tmp/holistic-task6-determinism-eq3z9sxi`, scripts in its `work/`. Read: the workspace, Gates A to E and the previous report only. This report replaces the previous pass at the caller's instruction (the agent contract asks for a `_pass<n>.md` beside it; the caller's instruction was followed); the previous pass's findings and their status are in the table below.

## Verdict
**DETERMINISTIC, with SOLUTION_WRONG (minor)**: the call (15 engineers, 2/2/3/2/3/3) is forced and holds under every fork and every combination of the forks' extremes; one route figure does not reproduce and three graded figures still have a defensible variant outside their band. **Disposition: FIX_NOW** (answer blocks only). The S1 pin is settled in the pack.

## Earlier findings, status
| Earlier must_fix | Status now |
|---|---|
| Bands: GYD replacements to admit area level and VL/WB | settled: band 92.4 to 119.8 holds 116.3 and 95.3 |
| Bands: step 2 low ends under the log list form | **open**: kept, defended by "deviance 9.6 higher", which the audit does not accept as a pin (see must_fix 1) |
| Bands: CWT repairs top (2026 only 818.9), BHL call-outs top (own-area 176.0) | settled: 843.5 and 181.3 |
| Step 1 rebuild: read rule, power, boiler-years, chi-squares | settled: every read gives power 1.887 and the six figures; 282,236 boiler-years and 7,555 removals from the stated start rule; chi-squares 1.9 / 1,742.8 / 340.4 on fifths of the register's boilers by gas use |
| Shortcut claims (fitting-year, age table with area, ratios) | settled: 81.8 and 41.0 without left truncation, 73.3 by indirect standardisation, 60.1, 80.6, 1.28, 0.612, 0.883, 1.028 all reproduce |
| Route ranges | settled for routes 2 to 6; route 1's piecewise-exponential figure does not reproduce (must_fix 2) |
| Wording: thinnest margin, BHL 2,734, "rose across the programme" | settled: Maes Derw 163 h, 2,734, first-year rates 0.371 to 0.405 then 0.723 to 0.741 |
| S1 pin (condemned removals) | settled: standard 2.1 now reads "A boiler condemned as unsafe and taken out counts as one that has broken down beyond repair." |

## Audit lines
- **Step 0:** answer present (call, 18 figures, Step-by-Step, routes); inputs belong (Brynmor, Tanllwyth, Corsfryn, six areas, every named file present).
- **correctness:** every deciding figure reproduces from the shipped files. Step 1: power 1.887, BHL 25.6, CWT 21.6, GYD 103.8, MDW 41.6, PYB 18.8, TYC 22.8. Step 2: 17,409 engineer-days, 177,242 checks, 17,961 defects, contractor 0.782, slope -0.0713, then 974.9, 777.6, 665.5, 452.3, 959.6, 1,247.1. Step 3: 21,063 units, 16,636 call-outs, then 170.2, 206.6, 211.3, 523.9, 430.9, 538.7. Combine: hours 2,734 / 2,374 / 3,312 / 2,797 / 3,260 / 4,160 (18,637), engineers 2/2/3/2/3/3 = 15.
- **figures_checked:** the call, all 18 graded figures, every shortcut, wrong-approach and route figure in the blocks, the single-step splits (14, 14, 18), the pairs (13, 16, 16), wrong approach 1 (2/2/2/3/3/3) and wrong approach 2 (3/2/2/3/3/4, 17; GYD 2,957 h).
- **mismatches:** route 1's piecewise-exponential fit: blocks say power 2.017 with GYD up to 106.9 and MDW up to 42.9; on years since a mid-year fitting, yearly intervals, 38 and over pooled, I get power 1.96 to 1.99, GYD 107.5 to 108.5, MDW 43.1 to 43.5 (inside the bands, call holds). The "87 hours with each step's furthest route together" becomes about 93 with that figure. Nothing else.
- **decision_reproduces:** yes.
- **determinism:** pinned.
- **unpinned_forks:** none that moves the call. Graded figures outside their band, call held: step 2 with the list length in logs (BHL 902.1, CWT 719.0, GYD 615.6, MDW 418.7, PYB 887.6, TYC 1,153.5; every low end missed); step 2 on the 2025 to 2026 checks (BHL 929.9 under 938.2); step 1 exponential in kWh (TYC 25.8 over 24.6); step 1 year factor read at 2026 (BHL 27.3, CWT 23.0, PYB 20.1, each 0.1 to 0.2 over; year effect LR 12.8 on 10 df, p 0.24, not supported: note only).
- **giveaways:** none (no file states an engineer number, a job forecast, standard-time hours or a replacement, repair or call-out figure; the Corsfryn KPI pack and the satisfaction survey are distractors).
- **seeds:** no random step; nothing to seed.

## Prompt-instruction replay and population
The prompt has no how-sentences; the deliverable sentences (CSV by area, spreadsheet with engineers on the first sheet) are met by the blocks' file descriptions. The standard: 2.1 scope and the condemned sentence, 2.2 own boilers out, 3.1 in-house on a list of nine in every home with a gas boiler, 3.2 one repair per defect, 4.1 a re-opened call-out once, 5.1 14 / 2 / 2.5 h, 6.1 1,480 h, 6.2 round up per area, 6.3 no sharing. The golden follows each literally. Population as named: the 7,800 Schedule A boilers, the 35,350 gas-boiler homes (lettings file equals the gas-use file by area), the 21,063 registered heat pumps (equals the lettings file's heat-pump homes and the closure letter). The golden prices exactly these.

## Margin
Nearest line Maes Derw, 163 h below 2,960 (then BHL 226, TYC 280, PYB 300 above, GYD 352 above). Every fork's extreme taken together per area: BHL 2,544 to 2,821, CWT 2,221 to 2,480, GYD 3,051 to 3,542, MDW 2,669 to 2,905, PYB 3,032 to 3,374, TYC 3,931 to 4,312; engineers never change. MDW's defensible movement toward the line is at most about 108 h (96 h without the unsupported year factor and the refuted exponential form), so the gap is under twice the spread: thin, a note only.

## Fork list (run in code)
| # | Fork | Figure | Band? | Call |
|---|---|---|---|---|
| 1 | S1 risk from fitting year (no left truncation) | GYD 81.8, age table 41.0 | out | holds (GYD 3,004 h); standard-practice error, record_created 2016-01-01 on 25,191 boilers |
| 2 | S1 drop both condemned codes | GYD 74.4 | out | would flip GYD to 2; **pinned** by standard 2.1's new sentence |
| 3 | S1 area level beside age and use (LR 12.7, p 0.026) | GYD 116.3, CWT 19.9 | in | holds |
| 4 | S1 VL/WB makes only | GYD 95.3, TYC 20.9 | in | holds |
| 5 | S1 exponential in kWh | TYC 25.8, GYD 109.9 | TYC out | holds; fifths chi-square 65.7 (power form 1.9), refutable, not quoted |
| 6 | S1 year factor read at 2026 / linear year | BHL 27.3, CWT 23.0, PYB 20.1 / not significant (LR 3.0) | 0.1 to 0.2 out | holds; year effect p 0.24 |
| 7 | S1 age form: 2-yr, 3-yr bands, cap 30/35/40, cloglog, logit, age x use, quadratic in log, twentieths | GYD 97.1 to 107.5 | in | holds |
| 8 | S1 actual reads / full-year actual / window 2018+ / 2021+ | GYD 103.0 / 102.6 / 103.3 / 106.7 | in | holds |
| 9 | S1 piecewise exponential (route 1) | power 1.96 to 1.99, GYD 107.5 to 108.5 | in | holds; blocks' 2.017 / 106.9 not reproduced |
| 10 | S2 list length in logs | PYB 887.6, BHL 902.1, GYD 615.6 | out (all six) | holds (PYB 3,116 h, GYD 3,212 h); passes the blocks' flatness check (1.014) |
| 11 | S2 list as factor, bands, quadratic, logit, employer slope, no-access in list, Annual only, linear year, year factor | PYB 940.9 to 983.6, TYC 1,218.3 to 1,278.5 | in | holds |
| 12 | S2 2026 only / 2024-26 / 2025-26 | CWT 818.9 / 749.3; BHL 929.9 (2025-26) | BHL out by 8 | holds |
| 13 | S2 no dedup of the 634 repeated visit ids | TYC 1,297.3 | in | rows are exact duplicates, forced |
| 14 | S2 who checks, list length, homes base | contractor rate, own short lists (PYB 1,163.2), recorded rate (PYB 640.7) | out | pinned by 3.1 (in-house, list of nine, every gas home) |
| 15 | S3 profile cohorts 2019-23, 2020-23, 2022-23; young from 1 or 3 quarters; recent 2024-25; blend | MDW 520.0 to 527.4 | in | holds |
| 16 | S3 strongest rival: ODP chain ladder (cohort quarter + age) | 172.0 / 208.0 / 219.6 / 526.5 / 434.7 / 543.4 | in | holds |
| 17 | S3 own-area levels / area by area | MDW 534.2 / 542.7, PYB 409.0 / 405.8, BHL 176.0 | in | holds |
| 18 | S3 monthly cohorts (3 or 6 months) | GYD 194.1 / 206.4 | in | holds |
| 19 | S3 linear cohort trend | MDW 614.1 | out | would flip MDW to 3; refuted by the data: the trend's own 2026 cohorts run at O/E 0.865, and first-year call-outs are flat at 0.730 / 0.741 / 0.723 for 2024 to 2026 (quoted in the blocks) |
| 20 | Combine constants and rounding | 14 / 2 / 2.5 / 1,480, round up per area | n/a | pinned (5.1, 6.1 to 6.3) |

Shortcuts recomputed: GYD age table 60.1, in proportion to use 80.6, use ratio 1.28, PYB recorded rate 640.7, who alone 1,163.2, flatness 1.028 / 0.612 / 0.883, MDW 8-quarter line 1,029.9, 12-quarter line 884.8, last year 740, pooled profile 403.2; splits 14 / 14 / 18 and 13 / 16 / 16 as stated.

## must_fix (FIX_NOW, blocks only)
1. **Step 2 bands against the list length in logs.** "Fits the days worse (deviance 9.6 higher)" is a fit comparison, which the audit does not take as a pin, and the log form passes the blocks' own flatness check (1.014). Either widen the low ends about 3% under the log figures where the shortcuts stay out (BHL to 875, CWT 697, MDW 406, PYB 861, TYC 1,119; this also covers the 2025 to 2026 window's BHL 929.9), or quote a calibration check the log form fails, in the manner of step 1's fifths: by employer and list length the linear form's defects over expected give a chi-square of 16.4 on 16 cells (p 0.29) against 26.9 (p 0.02), and in-house over expected on lists of five or fewer and eight or more is 1.019 / 1.002 against 0.951 / 1.078. GYD needs the check rather than a band: its log figure 615.6 sits below the recorded-rate shortcut 625.9, so no GYD band admits one and excludes the other.
2. **Route 1's piecewise-exponential figure** (power 2.017, GYD to 106.9, MDW to 42.9) does not reproduce: state its construction (time origin, intervals, the oldest band) or give my figures (power 1.96 to 1.99, GYD 107.5 to 108.5, MDW 43.1 to 43.5), and update "by 87 with each step's furthest route together" (about 93).
3. **TYC replacements band against the exponential in kWh** (25.8 over 24.6): quote the fifths check on that form (chi-square 65.7 against 1.9) in step 1, or widen the top to 26.6.

## should_fix
- Optional: widen the step 1 tops by 0.2 to admit the year factor read at 2026 (BHL 27.3, CWT 23.0, PYB 20.1), or leave it: the year effect is not significant (p 0.24).
- Margin: MDW's 163 h is under twice its variants' movement (about 108 h); note it in the blocks' margin sentence.
- "The register's removals rise with gas use at every age": at ages 1 to 5 the middle and fourth fifths are level (6.1 and 5.9 per thousand); "at every age band from 6" or "at every age, within noise" is exact.

## Fix
Where: solution (blocks) only; no prompt or pack change. The exact changes are must_fix 1 to 3.
