# task3 determinism check, pass 3 (Holistic Audit v4, determinism mode)

In-house replay of the platform's Holistic Audit v4 (Step 0, Part A, Part B), 2026-12-07. Cut judged: prompt.txt
dd3e43599937e500ef05182972ae069b, target.zip 665f50e2a021aa7c2b0dcd2977fc875b (unzipped fresh into
/tmp/claude-0/s/600450412323/scratchpad/judge-task3-p3/pack), submission.md 6784017cdb5054399af06b5d850943ad (four
answer fields only). Workspace /tmp/holistic-task3-determinism-h6d_9kuy (manifest md5s match). Scripts in
/tmp/claude-0/s/600450412323/scratchpad/judge-task3-p3/work.

**Verdict: DETERMINISTIC. Disposition: FIX_NOW** (answer blocks only, one optional band). No prompt or pack change.

## Step 0

Golden present (recommendation, figures and steps filled). Inputs belong to the task: the eight corridors, routes,
RP-1, PCS-2, the cost schedule and the service plan named by the blocks are all in the pack.

## Part A

Deciding figures, each derived from the files before comparing (PCS-2 1.1 to 2.1 for boardings and bands; RP-1 2.2
to 3.2 for the rate, the window, lost revenue and the rule; cost schedule and service plan for fare, cost and factor).

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Records conformed: oos rows, duplicate rows, trip groups, year groups | 683, 272 (exact copies), 5,651, 502 | same | yes |
| Stop rows left | 116,619 after the two removals; 113,462 once the renumbered routes' May rows are merged by stop | 113,462 | wording (fix 1) |
| Checks, sweeps, paper rows/sweeps, riders, no fare | 226,409; 6,518; 5,295/140; 2,644,605; 145,717 (5.51%) | same | yes |
| Out below in on trip groups; type gaps A-D | 57.1%; 6.92, 4.56, 3.41, 1.70 | 57.1; 6.9, 4.6, 3.4, 1.7 | yes |
| Fitted miss curves (16 points each side) | identical to the step 3 table | | yes |
| Closing gap / type disagreement: recorded, base | 7.42 / 20.7; 0.62 / 1.4 (A 0.998, 0.993, 1.009, 1.014) | same | yes |
| Holt 2026 boardings (CC1) | 1,982 thousand (recorded 1,620) | 1,982 | yes |
| Restored share by corridor | 10.8 to 18.3% | same | yes |
| Share fit: deviance, terms, dispersion | 204,330.5; 36; 0.972 | same | yes |
| Garrow share (CC2) | 11.12% (recorded 6.53) | 11.12 | yes |
| Lost 2027, Ashby to Holt | 525.0, 443.4, 168.5, 181.9, 149.6, 117.8, 254.8, 231.7 | same | yes |
| Lines (cost / 0.60) | 198.5, 195.3, 189.0, 204.8, 198.5, 211.2, 204.8, 217.5 | same | yes |
| Funded set | Ashby, Brook, Garrow, Holt | same | yes |
| Neither / share only / boardings only rows of the table | 130.8 & 101.8 (A,B); 222.0 & 188.4, Garrow 11.09 (A,B,G); 149.7 & 124.7 (A,B) | same | yes |
| Uniformed reading; hour-one reading | Garrow 8.68, set A,B; 9.78, set A,B,G (all eight figures each match) | same | yes |
| Condition-profile check: joint fit, recorded share | 0.68; 18.45 | same | yes |
| Flat network factor shortcut | 1.698; Garrow 11.09; Calder 198.9; Holt 211.8 | same | yes |
| Cluster-by-sweep SEs, each effect moved 2 SE | set holds; Holt no lower than 228.5 | 227.1 (together) | yes |

Correctness: every decisive figure reproduces; the recommendation follows from RP-1 3.1. Two shortcut figures in
step 3 do not rebuild from their words (fix 2). Internal consistency otherwise holds.

## Part B

**Committed call:** fund Ashby, Brook, Garrow, Holt. **Deciding step:** both restorations together; Holt turns on
the boardings (funded while its boardings stay above about 1,861 thousand), Holt and Garrow on the share reading.

### Fork list (run in code; graded figure against its band, and the call)

| # | Fork | Rival | Result | Call |
|---|---|---|---|---|
| 1 | Population (PCS-2 1.2) | keep out-of-service rows | zero passages, no effect | same |
| 2 | Duplicate upload | keep both copies | exact copies; dropping either is identical | pinned |
| 3 | Renumbered routes | old numbers as separate routes | route register maps both; months split, not duplicated | pinned |
| 4 | Trip coverage | expand APC trips to on-time trips operated | on-time trips swing 654 to 3,980 a month on route 7 while APC trips are stable; ratio 0.27 to 1.83 within a route; PCS-2 3.1 every bus carries a sensor: refuted | n/a |
| 5 | Restoration basis | as recorded; mean of sides; larger side; types scaled to D | Holt 1,620; 1,573 (type 20.0); 1,746 (type 13.4); my D-scaling 1,794 to 1,848 (gap 7.6, type 15.9 to 16.6). All refuted by the type-D referee or the closing gap | A,B or A,B,G (refuted) |
| 6 | Load definition | month load; all-types load; own side; twice own side; own side knots x0.6 to x1.5 | Holt 1,981; 2,002; 1,952; 1,858 (type 7.8); 1,914 to 1,953 | same set throughout (twice own: Holt 217.53 v 217.5) |
| 7 | Curve form and ceiling | 13 knot sets incl. flat above 32/40, ceilings; quartic, cubic, quadratic, linear, power, log, log1p | admitted: Holt 1,976 to 1,984; refused forms 1,914 to 2,209 | same set in every one |
| 8 | Curve at single file (annex A constant) | knots from 0 or 0.5 | at-load-1 1.96 to 10.95 against annex A's 1%: refuted by a filed figure | same set |
| 9 | Pooling | one curve all types; one curve in and out | Holt 1,897; 1,836 (gap 2.83/4.26 times, type 17.5/14.5) | pooled sides A,B,G (refuted) |
| 10 | Row scaling and grouping | unscaled, 1/pass, 1/trips, 1/root trips; month, half-year groups | Holt 1,973 to 1,983 | same |
| 11 | Shrinkage | ridge at 0.01 to 0.1 of mean diagonal | 1,946 (admitted) down to 1,831 (gap 2.03 times, type 11.9) | drops Holt only past ridge 0.07 (refuted) |
| 12 | Closing step | none; larger side; curves x0.9 to x1.1 | Holt 1,983; 1,995; 1,941 to 2,022 | same |
| 13 | Rate condition (RP-1 2.3, prompt) | uniformed at stop 0, hour 0; plain clothes at hour 1 | Garrow 8.68 (A,B); 9.78 (A,B,G) | moves call: pinned below |
| 14 | Share link | logit | Garrow 11.01; own squared-predictor test 7.17, p 0.0074 (log link 0.02, p 0.90) | same set |
| 15 | Share terms | 27 rebuilds (by corridor, band, corridor x peak, corridor x band, single corridor; caps, steps, bends, separate levels) | admitted and banded: Garrow 10.52 to 11.23, Calder 167.3 to 185.2 | same set; four unsupported splits file Calder (below) |
| 16 | Most rigorous standard design for varying effects | partial pooling (penalised Poisson, penalty by AIC on effective df) on all4 x corridor x band, all4 x corridor x peak, all4 x corridor, dress x corridor + hours x corridor x peak | Calder 168.5 to 170.4, Garrow 10.93 to 11.12, Holt 230.5 to 231.2 | golden set |
| 17 | Window and records | 2026 checks only; 2025 to 2026; paper rows dropped | Garrow 11.19, 11.19, 11.12 | same |
| 18 | Weighting the share over bands (CC2) | recorded boardings; riders checked; equal | 11.09; 11.40; 12.31 | call unaffected (RP-1 2.4 sums by band); equal weights leave CC2's band but are not a share of riders |
| 19 | Constants in lost revenue | ledger fare; timetable-hours change; net of recovery | RP-1 2.4, 3.1, 3.2 name the cost schedule fare, the service plan factor, 60% and gross | pinned |

Not computed: the counter rebuild "the miss as a share" (true = recorded / (1 - c)) needs a nonlinear refit; my
linear shortcut is not that rebuild, so I report no figure for it.

### Pins for every answer-changing decision point

- **Restore the counts at all (forks 5, 9, 11).** PCS-2 1.1: "A boarding is one passage in ... an alighting is one
  passage out", so in equals out on a trip; the record breaks it on 57.1% of trip groups, and the older types read
  0.79 to 0.96 of type D as recorded. Every rival that drops Holt fails both checks by wide margins.
- **Single-file constant (fork 8).** PCS-2 annex A: "single-file passages were counted within 1 per cent".
- **Rate condition (fork 13).** RP-1 2.3: "the share of riders on a vehicle without a valid fare when no inspection
  is under way on the vehicle and none has been seen on the corridor that day"; 2.2: a sweep "starts when the first
  officers board a vehicle on the corridor that day"; prompt: "when they see no inspector about". Data: all 2,583
  sweeps with plain-clothes checks also carry uniformed checks from hour 0, so at a plain-clothes pair's first check
  (1.00 h at the earliest) officers have already been on the corridor an hour; at the boarding stop, 1 to 2 h in,
  plain clothes record 7.79% against uniformed 6.22% (ratio 1.15 to 1.42 on every corridor), so a uniformed team is
  seen where it checks; dress by hours adds 0.2 (p 0.62), so the hour slope holds for both dresses.
- **Window (fork 17).** RP-1 2.3: "the last three calendar years of checks".
- **Lost revenue and line (fork 19).** RP-1 2.4 and 3.1 to 3.2, cost schedule, service plan.
- **Curve form and share terms (forks 6, 7, 10, 12, 14, 15, 16).** Method choices, not the WHAT: every admitted
  rival files the golden's set, and no rival that moves the set beats the base on the file's own checks.

No NO PIN FOUND on a point that moves the call.

### Data anomalies, giveaways

Out-of-service rows, the duplicate upload, the renumbering, lower-case sensor types and dress codes, and paper
stop orders (B, B+n) each have a pinned or forced resolution. Calder's ten evening plain-clothes checks all sit at
stop order 0 (one term of the corridor-by-band fit is aliased, as the blocks say). No file states the call or a
decisive figure (CSV text, both PDFs, both workbooks, the map read); no copy of a deliverable, no script.

## Ruling 1: the two admission rules

**Counter test (three limits).** A third party can apply it and reach the same verdicts: closing gap, type
disagreement and the single-file statistic are each defined in full, and every verdict and figure I rebuilt
matches. The limits 1.25 and 5.0 are the author's constants, but the call does not rest on them. Every rebuild that
drops Holt fails both data checks by a wide margin: pooled in and out (4.26 times, type 14.5), ridge 0.07 (1.72,
10.7), ridge 0.1 (2.03, 11.9). The one near the limits, own-side load with knots x0.6 to x0.8 (type 5.1 to 5.5,
refused by the 5.0 limit only), files Holt 1,914 to 1,946 and the golden's set; at 1,914 it sits 4 below CC1's band
(fix 6). The rigorous standard design is the blocks' own method (balance in against out per trip), and the field's
shortcuts fail the type-D referee. Across my 35 admitted counter rebuilds, with the base share: Holt 1,933 to 2,010
thousand, **Holt lost 226.1 to 234.9 against 217.5; Calder lost 163.0 to 169.9 against 189.0.** Across refused
rebuilds: Holt 214.5 to 258.1, Calder 159.3 to 182.3.

**Share rule (four parts).** Parts (i) to (iii) are standard nested likelihood-ratio testing on the dispersion-scaled
deviance, with a guard against testing a subset picked out after the rows were seen. A third party reproduces the
verdicts: every named test I rebuilt matches. Part (iv), banded against refused, is a house convention that sets the
bands, not a statistical test. It is reproducible but not principled: Calder's own peak split (AIC worse by only
7.0) is refused while all four effects by corridor (AIC worse by 27.5) is banded. The call does not rest on it.

- **Admitted and banded:** all 28 crossed with my 35 admitted counter rebuilds file one set. **Calder lost 167.3 to
  185.2 against 189.0; Holt lost 223.5 at the least against 217.5.**
- **Refused rebuilds that file Calder:** all four effects by corridor x band 192.2, by corridor x peak 189.3, dress
  and hours by corridor x band 191.1, Calder's own peak split 189.3; 193.9 at the most across counter rebuilds. The
  rows do not support them (p 0.12 to 0.34, AIC worse by 7 to 114). With partial pooling, the standard estimator
  for effects that may vary by corridor and band, they all fall back to Calder 168.5 to 170.4.
- **Forward LR selection at 5% from the base** lands on dress by corridor: Calder 174.4 (175.8 at most), Garrow
  10.60.
- **The thinnest point:** dress by corridor plus hours by corridor in the peak only. It clears 5% against the base
  (34.5 on 15, p 0.0029), and the peak hours terms clear it given dress (18.1 on 8, p 0.021). It files Calder 188.8
  against 189.0 on the golden boardings, and crosses the line only with a counter rebuild at the top of Calder's
  range (about 190.4). It is a subset picked after the rows were seen, and its family fixed in advance (hours by
  corridor x peak and off-peak, given dress) gives p 0.063. Partial pooling of that family gives Calder 170.4. Not a
  rival that counts: it needs a post-hoc specification and a second choice on the other step to move the set.

## Ruling 2: named rows rebuilt from the blocks' words alone

| Named rebuild | Mine | Blocks |
|---|---|---|
| Knots 0.5,1,2,4,7,11,16,24 | 0.99, 2.4, 5.86 off zero; Holt 1,961 | 0.99, 2.4, 5.86; 1,961 |
| Knots 0,1,2,4,7,11,16,24 | 0.99, 6.6, 10.95; Holt 1,914 | same |
| Quartic above 0 | 1.10, 3.5, 2.88; Holt 1,991 | same |
| Linear above 0 | 3.13, 6.7, 4.02; Holt 2,036 | same |
| Log above 3 | 2.02, 7.2; Holt 1,997 | same |
| One curve in and out; one pair all types; twice own load | 4.26, 14.5, 1,836 (A,B,G); 2.83, 17.5, 1,897; 1.33, 7.8, 1,858 | same |
| Curves x0.9, x1.1 | 1.41, 2.3; 1.40, 2.6 | same |
| Dress by corridor | 16.4 on 7, p 0.022; Calder 174.4, Garrow 10.60 | same |
| All four by corridor | 28.5 on 28, p 0.44; Calder 183.5, Garrow 10.64 | same |
| All four by corridor x band | 131.7 on 123, p 0.28; Calder 192.2, Garrow 10.73 | same |
| Calder's four effects by peak and off-peak | own 8 terms 9.0, p 0.34; Calder 189.3 | same |
| Dress by corridor + hours by corridor in the peak | 15 terms 34.5, p 0.0029; Calder 188.8 | same |
| No uniformed x stop order; hours capped at 3 | 100.2 on 1, Garrow 11.53; 591.7, Garrow 11.49 | same |
| Corridor and band as separate levels | 209.6 on 21 | same |
| Conditions leaned to 0.95, 0.97, 0.98 | up 20.7, 7.4, 3.3 (p 0.069) | same |
| Logit link test | 7.17, p 0.0074 (log link 0.02, p 0.90) | same |
| "stop order by step" | steps for the main effect only: 1.8 on 3, p 0.62; steps in dress x stop too: 2.7 on 6, p 0.85 | p 0.33 to 0.74 (reads two ways; fix 4) |
| "the fit on the first five hours" | Garrow 11.09; p not defined by the words | p 0.069 to 0.36 (fix 3) |
| "a flat tenth on busy doors" | Holt 1,686 to 1,721 (a tenth above load 4 to 16), gap 5.45 to 6.56 | 1,667 (5.53, 20.3): no threshold stated (fix 2) |
| "sensor types scaled to type D" | 1,794 to 1,848 (per type or per type and band), gap 7.6 | 1,573 (5.66, 9.7), equal to the mean-of-sides figure (fix 2) |
| "a light ridge" | ridge strength not stated; 0.01 to 0.015 admitted (Holt 1,933 to 1,946) | named only (fix 5) |

## Audit lines

- correctness: correct (every decisive figure reproduces).
- figures_checked: 30 (table in Part A), all agree but the stop-row count's wording.
- mismatches: step 1's 113,462 (wording); the two step 3 shortcut rows (fix 2).
- decision_reproduces: yes.
- determinism: pinned.
- unpinned_forks: none that moves the call. Nearest: dress by corridor plus hours by corridor in the peak (Calder
  188.8 against 189.0, set unchanged on the golden boardings; post-hoc, family p 0.063).
- giveaway file: none.

## Fixes (all FIX_NOW, nothing solvers see)

1. Step 1 (blocks only): say the 113,462 rows remain once the renumbered routes' May rows are merged by stop
   (116,619 after the two removals).
2. Step 3 and the closing paragraph (blocks only): define "busy doors" (the load threshold) and "scaled to type D"
   (the factor's basis and the closing used), or drop the 1,667 and 1,573 rows and the two shortcut pairs built
   on them (198.2/139.8, 153.9/125.4). As written they do not rebuild.
3. Step 4 (i) (blocks only): state the test applied to the first-five-hours fit, or drop its p.
4. Step 4 banded list (blocks only): say whether "stop order by step" puts dress x stop order on steps as well.
5. Step 3 admitted list (blocks only): give the light ridge's penalty.
6. CC1 band (band, optional): own-side load with knots x0.6 files Holt 1,914, refused only by type disagreement 5.5
   against the 5.0 limit (base 1.4). Lower the band to 1,910 or quote that refutation beside the band.

## Earlier reports

Not checked. The brief allowed opening `determinism_check_report.md` and `determinism_check_report_pass2.md` after
my own work, but the environment's permission check refused the read, and the judge's own definition bars earlier
reports. So I cannot confirm finding by finding that the earlier findings are closed in this cut. This pass's
verdict rests on the cut alone.
