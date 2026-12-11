# task33 determinism check (architecture 5), determinism mode

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B) plus the house rules, 2026-12-11.
Workspace `/tmp/holistic-task33-determinism-bjmmlfyz` (holistic.py exit 0); manifest md5s: prompt.txt
6b16dc9894157338d6a4ef602e257851, target.zip 5b46c34ae7e484ff4153e3ca539fe64e, submission.md
01addfcf5640669431c9893334dc81c2. Isolation held: only the workspace and Gates A to E of the judge prompt were read.
All code is in the workspace's `work/` (life.py, catch.py, clock.py, step1b.py, step2.py, step2b.py, step3.py,
combine.py, boot.py).

**Verdict: DETERMINISTIC.** The call (Avon Lane, Ellery Bank, Glasson Outer daily; Brannock Deep, Dunmore Lane
weekly; Carrick Inshore, Fenwick Shoal radar only) reproduces from the shipped files. It holds across every admitted
form (567 combinations) and the strongest rival on each step. Every fork that moves the call has a pin in the
prompt, a shipped file or a data check. The blocks need repair: one wording, three hurried figures that do not
rebuild as written, the alternatives box missing three call-moving routes, two bands, and an incomplete answer.

**Disposition: FIX_NOW** (answer-block edits only; nothing in the prompt or the pack has to change).

## Step 0

- Answer present: the recommendation, step-by-step and alternatives carry computed values. PASS.
- Inputs belong to the task: all seven sectors, the AOIs, lane codes (CRK-N, DML-NI), the notice of July 2025 and
  every file the blocks name are in the pack. PASS.

## Part A: correctness

| Deciding figure | Author | Mine (method) | Agree |
|---|---|---|---|
| Tiers, all seven sectors | D W R W D R D | D W R W D R D | yes |
| Expected 2027 genuine discharges (Avon, Brannock, Carrick, Dunmore, Ellery, Fenwick, Glasson) | 183.1, 104.1, 60.8, 86.4, 577.2, 47.8, 195.1 | 182.6, 103.4, 60.7, 87.0, 576.5, 47.5, 194.7 | yes (under 0.7%, from the catch grid's resolution) |
| Radar's share of genuine discharges, Brannock / Glasson | 0.1252 / 0.1297 | 0.1256 / 0.1296 (log-logistic remaining-life fit, catch on usable scenes, pooled inverse-catch clock, 1 h bins) | yes |
| Share of alerts genuine, Avon / Dunmore | 0.5051 / 0.4106 | 0.5051 / 0.4106 (joint likelihood: names, 20 shifted runs, flights with age-law survival; r 0.498, f 0.900) | yes, exact |
| 2027 transits, Carrick / Dunmore | 8,460 / 19,238 | 8,459 / 19,170 (harmonic season + linear trend per lane, northbound stream as one series, logistic share) | Carrick yes; Dunmore 0.35 per cent low (19,232 with a log trend and monthly dummies); inside the band |

Other reproduced claims: 1,646 finds and 8,639 looks; mean life 7.95 h, 0.0030 under an hour; lognormal 3.87
behind; Weibull, gamma, exponential 21.99, 21.83, 20.06 behind; 27 re-processed deliveries; chance names Avon 0.1519,
Dunmore 0.0868; netted mean age 7.02 h; flights 0.478 to 0.662 of named alerts and 0.129 to 0.271 of unnamed; 0.756
gives 0.3596 / 0.3126; 0.497 gives 0.5466 / 0.4752; caught hours give 0.1824 / 0.1870 (blocks 0.1822 / 0.1874);
any hour gives 0.1926 / 0.1970 (0.1925 / 0.1975); DML-NI share 0.081 to 0.869. Combine: any hour gives Avon 120.5,
Glasson 128.1, Brannock 67.4, Dunmore 57.2 (blocks 120.6, 128.1, 67.7, 57.0); every genuine slick named gives 98.3,
96.7, 47.2, 50.0 (98.6, 96.9, 47.5, 49.8); the level step gives Dunmore 59.3 to 60.4, Carrick 100.7 to 103.1
(59.1, 101.5).

Claims that do not reproduce as written (all FIX_NOW, none moves a call):
1. Step 2.2: "a slick of that age is still there after 1 to 4 hours with chance 0.857 to 0.510". At the mean age
   7.02 h the log-logistic gives 0.784 to 0.380. 0.857 to 0.510 is the survival averaged over the age law.
2. Step 1.3 and 1.4 use two different chance nettings. 0.544 at 18 to 21 h and 0.276 at 15 to 18 h come only from
   subtracting the shifted rate times all alerts (I get 0.544 / 0.278). The mean age 7.02 h comes only from
   subtracting the rate times the alerts not truly named (that netting gives 7.02; the first gives 7.13). Under one
   rule the clock reads 0.531 / 0.268, and the inverse clock predicts 6.95 h, not 7.02. The any-hour clock
   predicts 5.12 h, not 5.21.
3. Step 3: the stated form (harmonic, trend, logistic) gives the northbound stream 12,047 (blocks 12,072), an
   average share of 0.959 (0.962) and Dunmore 19,170 (19,238). The level-step model ("monthly dummies, a trend and a
   step") gives Carrick 14,369 / Dunmore 13,320 on levels and 14,033 / 13,063 on logs, never 14,117 / 13,163.
   Alternative 4's range (Gompertz) reproduces at Carrick 8,824 and Dunmore 18,805, outside the stated 8,082 to
   8,775 and 18,922 to 19,619 but inside the bands.
4. Combine: "a rebuild spread of 2.6" for Dunmore. Across the admitted forms Dunmore runs from 81.3 to 89.1 (567
   combinations), and from 82.7 to 91.1 on half the shifted runs. The gap to 75 (11.4 to 12.0) is under twice that
   range: a thin-margin note under the audit.
5. Completeness: the prompt asks every sector's three figures. The written answer gives two sectors per figure
   (the CSV holds the rest), and the audit reads only the written fields.

## Part B: determinism

1. **Committed answer:** the tiers above. The thinnest margins are Dunmore 87.0 against 75 and Carrick 60.7 against
   75. Brannock 103.4 and Glasson 194.7 clear their lines by 28 and 45.
2. **Deciding steps:** the discharge clock (step 1), the naming rate under flight tasking (step 2), and the
   northbound share path (step 3). Each shortcut alone moves at least one tier.
3. **Fork list** (all run in code; figures are Brannock / Glasson for step 1, Avon / Dunmore for step 2, Carrick /
   Dunmore for step 3; "call" is the tier string A B C D E F G, golden DWRWDRD):

| # | Fork | Variant: graded figure | Call | Pin or settlement |
|---|---|---|---|---|
| 1 | Who counts (life of an hour or more) | all slicks vs genuine only: F(1h) 0.0030, under 0.3 per cent | same | prompt definition |
| 2 | Window and basis of the expectation | 2026-only rate: Dunmore 54.6, Brannock 142.7; 2025 to 2026: Dunmore 67.5 | flips Dunmore to R | policy 3.5 "over the whole 2021 to 2026 record, taken as one rate for the six years" |
| 3 | Re-processed duplicates (27) | Avon 289 vs 285 alerts | same | handbook 3.2 "a repeated id is the same feature" |
| 4 | Usability: flag vs wind 2.5 to 11 inclusive (101 boundary scenes) | 0.1270 / 0.1306 | same | in band |
| 5 | Lifetime law | log-logistic 0.1256 / 0.1296; lognormal 0.1275 / 0.1313; Weibull 0.1298 / 0.1335; exponential (= looks read from discharge) 0.1309 / 0.1347 | same (Dunmore 84.5 to 87.0) | Brannock band top 0.1294 excludes Weibull and exponential; AIC (20 to 22) is fit, not a pin: **band FIX_NOW** |
| 6 | Find chance in the life fit: 0.90 vs fitted (0.899) | 0.1259 / 0.1299 | same | in band |
| 7 | Clock estimator | caught hours 0.1824 / 0.1870; any hour 0.1926 / 0.1970 | flips Avon and Glasson to W, Brannock and Dunmore to R | data check: mean age at first report observed 7.02 h; inverse clock predicts 6.95, caught 4.89, any hour 5.12; and the field reads a sample selected on being caught as biased |
| 8 | Strongest rival, step 1: unit-level inverse-catch, 15-minute catch, no bins | 0.1257 / 0.1296 | same | agrees |
| 9 | Histogram binning | 1 h 0.1256, 2 h 0.1252, 3 h 0.1279 (Glasson 0.1292 to 0.1319); 4 h from 00:00 0.1640 / 0.1684 (age 5.62); 6 h from 00:00 0.1410 / 0.1452 (age 6.79) | 4 h flips Avon (140.8) and Glasson (149.8) to W, Dunmore (66.8) to R; 6 h same (Dunmore 77.6) | 4 h bins straddle the 17:55 pass and fail the age check; 6 h moves both figures out of band and only the unbinned figure 0.1257 refutes it: **box FIX_NOW** |
| 10 | Chance netting rule | rate x alerts not truly named 0.1256 / 0.1296; rate x all alerts 0.1243 / 0.1283 | same | in band (wording FIX_NOW, item 2 above) |
| 11 | Which shifted runs net the chance names | +-1..5, +-6..10, negative, positive: step 1 0.1255 to 0.1258; step 2 Avon 0.5026 to 0.5063, Dunmore 0.3904 to 0.4302 | same (Dunmore 82.7 to 91.1) | manual C5.2 (twenty runs) and the prompt's selection sentence; in band |
| 12 | One clock or one per sector | per sector 1 h: 0.1197 / 0.1329, Dunmore 0.1629; 3 h: Dunmore 0.1757 | flips Dunmore to R (73.4; 68.1) | selection sentence: the pooled clock uses every sector's names. Data check: one clock is not rejected (Monte Carlo deviance p 0.23 at 3 h, 0.67 at 6 h), and Dunmore's own clock is noise (sd 0.027, 95 per cent 0.123 to 0.228, from about 16 true names). **Missing from the box: FIX_NOW** |
| 13 | Discharge days uniform vs weighted by monthly transits | 0.1255 / 0.1298 | same | in band |
| 14 | One naming rate or one per sector | per sector: Avon 0.4706, Dunmore 0.2370 (Dunmore's rate pinned at 1.000); Brannock 121.0, Carrick 70.4 | flips Dunmore to R (50.2) | selection sentence and manual C5.1 (one tool, one procedure). Data check: likelihood ratio 6.69 on 6 df, p 0.35, and a boundary estimate from 20 flights. **Missing from the box: FIX_NOW** |
| 15 | Found slicks as they come (r 0.756) | 0.3596 / 0.3126 | flips Avon and Glasson to W, Brannock and Dunmore to R | data check: flights went to 0.478 to 0.662 of named and 0.129 to 0.271 of unnamed alerts; selection sentence |
| 16 | Tasking-weighted naming rate, IPW (0.497) | 0.5466 / 0.4752, outside both bands | same (Avon 197.6, Dunmore 100.6, Brannock 94.8) | the selection sentence (leaves NIL outcomes and delays unused); policy 3.7's "most tightly" agrees: IPW bootstrap sd 0.0716 / 0.1223 against the likelihood's 0.0614 / 0.1046 (seed 37) |
| 17 | Survival over the delay | age-law average 0.5051 / 0.4106; own age of each named alert (strongest rival) 0.5060 / 0.4093; random find's remaining life 0.5050 / 0.4107 (0.4939 / 0.4027 at f 0.90); delay ignored 0.5046 / 0.4004; lognormal 0.5050 / 0.4103 (0.4993 / 0.4062 at 0.90) | same | in band |
| 18 | Age-law binning | 1, 2, 3 h and not netted: 0.5051 to 0.5054 / 0.4106 to 0.4113 | same | in band |
| 19 | Season and trend form | harmonic 1 or 2, dummies, log trend, quadratic: Carrick 8,446 to 8,708, Dunmore 19,170 to 19,421 | same | in band |
| 20 | Share path form | logistic, binomial logistic, free asymptote (fits 1.0), Gompertz, cloglog: Carrick 8,095 to 8,824, Dunmore 18,805 to 19,545 | same | in band |
| 21 | Share held at December 2026 (0.869) | 9,563 / 18,066, both outside band | same (Carrick 68.6, Dunmore 81.9) | data: the share rises every month to the end, and a free-asymptote fit goes to 1.0 |
| 22 | Level step at July 2025, or 2026 carried flat | step 14,001 to 14,369 / 13,063 to 13,335; 2026 actuals 12,526 / 14,655 | flips Carrick to W (100.7 to 103.1; 89.9), Dunmore to R (59.3 to 60.4; 66.5) | data: DML-NI's share is still rising in the last month (0.869); the prompt's selection sentence (the totals leave the lane codes unused) |
| 23 | Tier line inclusivity | no sector within 10 of 75 or 150 | same | n/a |

4. **Pins:** every call-moving row (2, 7, 9 at 4 h, 12, 14, 15, 22) has a quoted line or a data check that only the
   golden's reading passes. Rows 12 and 14 are the weakest. They rest on the prompt's selection sentence, read
   together with a homogeneity check: pooling uses the other sectors' records, and nothing in the data shows they
   differ. A reviewer who treats per-sector estimation as the more rigorous design would find no line in the box
   against them, so the box must carry them (Fix 3).
5. **Convention check:** no runs yet. My own first attempt matched the golden at every deciding item.
6. **Prompt-instruction replay:**
   - "The contract sets each sector's tier ... above 150 a daily patrol, 75 to 150 a weekly one, under 75 radar
     only": followed (policy 2.1 and 3.5 agree).
   - "A genuine discharge is ... an hour or more": followed (catch conditioned on a life of 1 h or more).
   - "Where the record supports more than one estimate, take the one that uses every part of it that bears on the
     figure". Read literally, it selects a single estimate in three places. Step 2: the joint likelihood over the
     IPW and as-they-come routes. Step 3: the lane-code model over the sector-total step. Rows 11, 12 and 14: the
     pooled forms over the per-sector or half-run ones. It does not select:
     - between the inverse-catch and caught-hours clocks (both use the same files; the age check settles it);
     - between the lifetime laws, the curve forms or bin widths of 3 h or less (all inside the bands, except
       Weibull and exponential, Fix 4);
     - the 6 h bins (Fix 3).
     So it selects one estimate for each graded figure wherever the band does not already settle the choice.
     Policy 3.7 says "most tightly". On step 2 it points the same way (the IPW route is the wider one).
   - The CSV "loads straight into the patrol planning system": no schema ships. This is not graded, so it is a note.
7. **Margin:** Dunmore 87.0 (golden 86.4) against 75. Admitted forms 81.3 to 89.1, half runs 82.7 to 91.1, nearest
   approach 6.3 above the line. The gap is under twice the range: **thin, a note**. Dunmore's genuine share also
   carries a bootstrap sd of 0.103 to 0.107 (the line sits about 0.5 sd away; 24 to 36 per cent of draws fall under it). The audit counts defensible variants, not
   sampling noise, so this is reported, not failed. Carrick: 55.6 to 64.4 against 75, comfortable.
8. **Computed then declined:** no runs.
9. **Reproducibility:** the bootstrap (seed 37, 200 draws, alerts resampled within sector) only sizes the sd and
   never feeds the call (the call comes from the maximum-likelihood point). Reruns: see the seed line below. Nothing
   else is random. The catch is a deterministic grid.
10. **Anomalies:** the 27 re-deliveries (handbook 3.2); 239 alert times with a +01:00 offset (handbook 3.1, ISO
    8601 with offset; parse to UTC); three outcome spellings for NIL (manual C4.1 OIL/NIL); 151 scenes with no wind
    (flag set by the analyst, handbook 2.2); 101 boundary-wind scenes flagged N (row 4); 3 filled transit months
    (kept; effect under 0.1 per cent). All resolved or inside the bands.
11. **Giveaways:** none. No file states a tier, a share or a 2027 transit.
12. **Decide:** pinned.

Seeds: the bootstrap rerun (numpy default_rng, alerts resampled within sector with their 20 runs and flight) gives Avon / Dunmore sd 0.0614 / 0.1046 at seed 37 (200 draws), 0.0695 / 0.1029 at seed 11 and 0.0686 / 0.1071 at seed 2027 (100 draws each). The blocks say 0.0667 / 0.1005. The point estimates, and with them the call and every graded figure, do not depend on the seed. In 24 to 36 per cent of draws, though, Dunmore's share falls below 0.3555, the value that puts Dunmore at 75 (see the margin note).

## The audit's lines

- correctness: correct (Part A). Four hurried or descriptive figures do not rebuild as written, the survival
  wording is wrong, and the answer is incomplete for five sectors per figure.
- figures_checked: 7 tiers, 7 expectations, 2 + 2 + 2 graded figures, 3 shortcut chains, the box's 5 valid routes
  and 2 wrong approaches.
- mismatches: Dunmore 2027 transits 19,238 vs 19,170 (in band); step 1 netting (0.544 / 0.276 / 7.02 use two
  rules); step 2 survival wording; the level step 14,117 / 13,163; the "spread of 2.6".
- decision_reproduces: yes.
- determinism: pinned.
- unpinned_forks: none that move the call. Weibull / exponential lifetime laws move Brannock to 0.1298 / 0.1309
  (Glasson 0.1335 / 0.1347) outside the band with the call unchanged: band fix. 6 h bins move Brannock / Glasson to
  0.1410 / 0.1452 with the call unchanged: box fix with the refuting figure.
- giveaways: none.

## Fix (where: solution; nothing in the prompt or input_files)

1. Step 2.2: "averaged over the age law, a genuine slick at its first report is still there after 1 to 4 hours
   with chance 0.857 to 0.510 (0.784 to 0.380 at the mean age of 7.02 h)."
2. Steps 1.3 and 1.4: state one netting rule ("the scene-date run's chance names are the shifted-date rate times
   the alerts not truly named"). Then either re-derive 0.544 / 0.276 under it (0.531 / 0.268) and the inverse
   clock's predicted age (6.95 h; any hour 5.12 h), or say the hours were netted on all alerts.
3. Alternatives box, tempting wrong approaches (or a third and fourth entry if the box allows), with figures and
   what rules each out:
   - one clock per sector: Dunmore 0.1629, 73.4, radar only. Ruled out because one clock is not rejected
     (Monte Carlo p 0.23 at 3 h) and Dunmore's own clock spans 0.123 to 0.228.
   - one naming rate per sector: Dunmore 0.2370, 50.2, radar only. Ruled out because its rate sits at the 1.000
     bound on 20 flights and the ratio test gives p 0.35; one tool per manual C5.1. Cite the prompt's selection
     sentence for both.
   - bins wider than the passes allow: 4 h 0.1640 / 0.1684 (age 5.62 h); 6 h 0.1410 / 0.1452. Refuted by the
     unbinned inverse-catch 0.1257 / 0.1296.
   - the share held at December 2026: Carrick 9,563, Dunmore 18,066.
4. Bands: Brannock 0.1214 to 0.1315 and Glasson 0.1258 to 0.1355 (admits the Weibull and exponential laws, 0.1298
   to 0.1309 and 0.1335 to 0.1347; caught hours 0.1822 / 0.1874 and any hour stay out). Or quote a refuting figure
   stronger than AIC, which the audit reads as fit.
5. Step 3: name the scale and fits that give 12,072 / 0.962 / 19,238 (a log trend with monthly dummies and a logit
   least-squares share gives 12,072 / 0.960 / 19,232), and give the level step's exact form or its rebuilt figures
   (levels 14,369 / 13,320, logs 14,033 / 13,063). Also correct alternative 4's range (Gompertz 8,824 / 18,805).
6. Combine: replace "a rebuild spread of 2.6" with the admitted forms' range for Dunmore (81.3 to 89.1, 82.7 to
   91.1 with half the shifted runs), and say the margin is thin.
7. Supplementary answers: give all seven sectors for each asked figure. Reported shares: Avon 0.1428, Brannock
   0.1256, Carrick 0.1466, Dunmore 0.1376, Ellery 0.1208, Fenwick 0.1258, Glasson 0.1296. Genuine shares: 0.5051,
   0.5766, 0.5374, 0.4106, 0.8958, 0.3849, 0.7584. 2027 transits: 29,051, 6,986, 8,459, 19,170, 10,788, 4,115,
   8,108. Bands go on the graded sectors only.
