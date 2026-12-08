# task22 determinism check (Holistic Audit v6, determinism mode), 2026-12-08

In-house replay of the audit's Step 0, Part A and Part B, before the platform's runs. Scope: prompt.txt
bf290893c28acc3dc75e6a4d4b7f20f4, target.zip f998c61da6fbe409980d80ed4b55d38d, submission.md
b510c7a6fce5dd58b69932de9566907c (the answer fields only; tags left out). Workspace
/tmp/holistic-task22-determinism-umxptnzo; every figure below comes from code in its work/ folder, run on the 14
shipped files.

**Verdict:** DETERMINISTIC
**Disposition:** FIX_NOW. Only the answer blocks need edits: bands, two missing rule sentences, one check figure, one
box row. Nothing solvers see changes.

## Step 0
The answer is present, with computed values in every field. The inputs belong to this task: Dos Cabezas Electric
Cooperative, the twelve circuits, Policy 412 and OP-07 all appear in the pack.

## Part A: correctness

My derivation follows Policy 412 sections 1 to 7 and OP-07, without the blocks' method:
- The index is 1,559 tickets: 8 BKR, 62 REC and 1,489 FUSE/XFMR. This matches the blocks.
- 408 archive bank tickets, 10,968 archive fuse and transformer tickets, 755 held SCADA operations off MED days and
  13,510 active services all reproduce.

figures_checked (mine / author's / agree):

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Step 1 breaker customer-minutes, ASH1 / MSF2 / ASH2 / CNG2 / SDT2 | 448,754 / 159,274 / 85,609 / 121,309 / 83,648 | the same | exact |
| Step 1 ledger ASH1 | 677,343 | 677,343 | exact |
| Step 2 CI: ASH1, ASH2, CNG1, CNG2, MSF1, MSF2 | 454, 501, 1,610, 926, 1,352, 1,088 | 457, 501, 1,557, 927, 1,352, 1,100 | yes (in band) |
| Step 2 CI: PNC1, PNC2, SDT1, SDT2, TKC1, TKC2 | 2,481, 219, 532, 574, 1,035, 260 | 2,402, 219, 537, 574, 1,038, 260 | yes (in band) |
| Step 2 ledger CI, CNG1 / PNC1 | 4,009 / 4,579 | the same | exact |
| Step 3 customer-minutes (12 circuits) | +1.0% to +2.2% over the author's, e.g. TKC2 231,807, ASH1 191,495, PNC1 129,254 | 227,468, 187,287, 127,010 | yes (all 12 in band) |
| Step 3 ledger TKC2 | 125,408 | 125,408 | exact |
| Calling rate, weekday | 0.010 at 00:00 to 05:00; 0.442 at 07:00; 0.482 to 0.492 from 17:00 to 21:00; share left after confirmation 0.343 | 0.010; 0.443; 0.482 to 0.493; 0.342 | yes |
| Median lag from trip to first call | 1.99 min | 1.99 | exact |
| Small laterals that had called by 90 min | 1,238 laterals; predicted 0.546, observed 0.560 | 0.543 / 0.560 | yes |
| Like pairs | 347 pairs, 0.081 differ by over 15% | 0.081 of 347 | exact |
| Silent laterals of 12 services or more | 3,813 | 3,813 | exact |
| Third of the bank's count below the laterals with two or more callers | 0.252 | 0.250 | yes |
| SAIDI (my Combine), listed | ASH1 472.6, MSF2 466.2, PNC1 351.9, TKC2 336.8 | 469.1, 460.6, 336.8, 330.0 | same list |
| SAIDI (my Combine), unlisted | CNG1 271.4, CNG2 262.9, ASH2 244.7, SDT2 244.2, all others under 201; system 277.4 | 260.2, 258.7, 241.3, 240.1, ...; system 271.8 | same list |
| The ledger's list | CNG1 401.3, CNG2 340.1 (303.1 with the switching log replayed), TKC2 256.4 | the same | exact |

correctness: **correct**. Every graded figure reproduces inside its band. The recommendation reproduces: Ash Creek 1,
Mesquite Flat 2, Pinnacle 1 and Turkey Creek 2 on the list; Cienega 1 and Cienega 2 off.

mismatches (none changes the call):
1. **Step 3 runs about 2% high in my rebuild.** My implementation of sub-steps 2 and 3, as written, lands every step-3
   figure 1.0% to 2.2% above the author's. One unstated detail of the grid or the lag accounts for it; I could not
   isolate it. This leaves the box's own valid routes at the band edge or past it (see the bands below).
2. **"All-out predicts 642.3" does not reproduce.** I could not get it under any reading. All-out at each lockout's own
   all-out rate predicts 2,646. At the fitted per-lockout rate it predicts 1,289. At the fuse calling share it predicts
   19. The pin survives every reading, because 3,813 silent laterals is above them all. The figure needs its rate
   named.
3. **Two wrong-approach figures differ from the box.** They stay on the same side.
   - Gaps between calls: my Turkey Creek 2 SAIDI is 238.1 against the author's 216.7, and the share of starts from
     00:00 to 05:00 is 0.054 against 0.023. The rule for tickets with a single caller is unstated; I filled them with
     the mean gap.
   - Call volume over the calling share: like pairs differ at 0.830 in my rebuild against the author's 0.781.
4. **Not computed (budget):**
   - "0.662 of lockouts on no whole number of phases". It depends on the fitted phase groups; the model-free 0.252
     check already carries that pin.
   - "Starts from 05:00 to 08:00 at 0.226 against 0.098".
   - "First reports of one to three services predicted 0.014". Observed in the year: 0.016.
   - "1.0115".

decision_reproduces: **yes**

## Part B: determinism

Committed answer: Ash Creek 1, Mesquite Flat 2, Pinnacle 1 and Turkey Creek 2 are over 300. The deciding points:
- step 1: how breaker restorations are timed and charged;
- step 2: Pinnacle 1 and Cienega 1, through the bank's customers interrupted;
- step 3: Turkey Creek 2, through the start of each fuse and transformer outage.

### Evidence: the forks run

SAIDI is my full Combine unless marked "(author's parts)". That mark means my step-3 figure was added to the author's
own step-1 and step-2 parts.

| # | Alternative | Source | Figure / list | Pin |
|---|---|---|---|---|
| 1 | Ledger index (whole count behind the bank, start at the first call, with or without the switching replay) | box wrong 1 | CNG1 401.3, CNG2 303.1/340.1, TKC2 256.4; files ASH1, CNG1, CNG2, MSF2, PNC1 | Policy 2.2 "the number of services that lost supply"; 3.1 "measured from the loss of supply at the service"; OP-07 5.3; 3,813 silent laterals of 12 services or more where all-out predicts 2,646 at the lockout's own rate |
| 2 | Switching log's entered times in place of performed | Pinning list | ASH1 597,313, MSF2 254,165, SDT2 168,338; SDT2 SAIDI 325.7, so **SDT2 joins the list** | OP-07 7.1 keeps both times, and Policy 3.1 times restoration. SCADA logs a CLOSE at the performed second on 35 of 35 of the year's breaker and tie closings |
| 3 | Breaker start at the lockout, not the first trip | Pinning list | ASH1 447,002 (in band) | same call |
| 4 | Sister circuit not carried (ASH2 riding ASH1, ticket 25-02874) | Pinning list | ASH2 drops to 168.2 | same call; Policy 3.2 is stated |
| 5 | Retired services counted as customers (step 1; step 2 exposure) | Pinning list | ASH1 453,797; CNG1 1,601, PNC1 2,378 | same call, in band; Policy 4.1 "active services" |
| 6 | Last vs first revision restored (13 fuse and transformer tickets in the year, 1 REC) | Pinning list | TKC2 230,593 (author's parts: 334.0) | same call, in band; Policy 1.2 |
| 7 | MED day by opened date; 5-minute rule; over vs at-or-over 300 | Pinning list | no year ticket under 26 min; no circuit within 28 of 300 | stated (Policy 1.1, 5.2, 6.3, 7.1); no live fork |
| 8 | Service locations keyed with the substation prefix (2,578 calls) | Pinning list | step 2: MSF2 1,145, PNC1 2,424; step 3: TKC2 230,744 | same call, in band |
| 9 | Repeat OUT calls, or ST and CB calls, counted | Pinning list | TKC2 CI 277 (band to 275); rate fit unchanged | same call |
| 10 | Each lockout's most likely out-set (box route 1) | box valid | CNG1 1,484, PNC1 2,307; SAIDI 261.6 / 335.7 | same call |
| 11 | Stray calls at 0.001 / 0.005 (box route 2) | box valid | PNC1 2,325 / **2,637**, MSF2 **1,182** / 1,095; PNC1 337.5 / 366.2 | same call; **outside bands** (bold) |
| 12 | Even prior on the units opened (box route 2): over the 7 sets / over the 3 sizes | box valid | CNG1 1,591 / 1,716; PNC1 2,412 / **2,697**; MSF2 1,120 / **1,321**; CNG1 SAIDI 270.0 / 279.9 | same call; the size reading leaves bands |
| 13 | Prior not updated (fixed 0.8/0.12/0.08) | you (reading of sub-step 3) | ASH1 **480**, CNG1 1,528, PNC1 2,311; CNG1 266.0 | same call; ASH1 outside the 443 to 471 band |
| 14 | Whether a lateral called (box route 3) | box valid | CNG2 262.9, MSF2 467.7 | same call |
| 15 | Seeds 22401, 1 and 7 (32 restarts) | Pinning list | CNG1 1,566 to 1,610, PNC1 2,325 to 2,500 | the call holds across seeds |
| 16 | Mean-field variational fit of the same model | you | CNG1 1,946 (seed 22401) / 1,815; **CNG1 SAIDI 303.3** / 291.0 | refuted: its phase classes score an exact marginal log-likelihood of -384.0 against -312.4 for the fit kept. It is a failed optimum of the stated model, not a reading. The blocks do not say how the restart is chosen (Fix 3) |
| 17 | A flat third of the bank's count | box wrong 2 | PNC1 261.7, list ASH1, MSF2, TKC2 | In 0.252 of the 408 lockouts, a third of the count is fewer than the services on laterals where two or more members called. This is model-free |
| 18 | Services on laterals that called only | you | PNC1 283.4, list ASH1, MSF2, TKC2 | Policy 2.2. Only 0.319 of dark households ever call on fuse and transformer tickets (21,662 of 67,922), so silence is not supply. Field practice: calls undercount the customers out |
| 19 | Call volume over the calling share | box Combine 4 | CNG1 206.9, PNC1 245.5 (off) | like pairs differ 0.830 against 0.081 |
| 20 | Calling rate: weekday and weekend pooled / small hours hour by hour (box route 5) | box valid | TKC2 225,872 / 231,550; author's parts: 328.0 / 335.2 | same call, in band |
| 21 | Faults flat on the clock (box route 5) | box valid | TKC2 **235,665**, ASH1 **193,869**; author's parts: 340.5; 5 of 12 outside bands | same call; outside bands |
| 22 | Rate fitted before confirmation first (box route 4) | box valid | TKC2 **236,900**, ASH1 **196,327**; author's parts: 342.1; 7 of 12 outside bands | same call; outside bands |
| 23 | Mean wait by size, forward from SCADA-timed faults (box route 6) | box valid | TKC2 228,626 (author's parts: 331.5); PNC1 **134,192**, MSF1 **118,808**, CNG2 **129,734**, MSF2 **130,836** | same call; 4 of 12 just outside |
| 24 | Lag 0 / grid 1 min / look-back 24 or 48 h / smoothing 1 or 5 h / fault clock with MED days (842 ops) / rate scaled by 1.015 (calibrated on the breaker slice) / rate fit on the year alone / with MED tickets | Pinning list, you | TKC2 228,366 to 232,565; author's parts: 331.2 to 336.5 | same call, in band |
| 25 | Each outage's own gaps between calls as the wait | box wrong 2 | TKC2 155,797; author's parts: 238.1 (off) | Implied starts from 00:00 to 05:00 are 0.054 against the faults' 0.147. The gaps are timed after the first call, at the hours after it. Moderate pin; see Improve |
| 26 | Wait at the calling rate of the hour of the call | box Combine 4 | TKC2 220,629; full SAIDI 315.9 (same list) | same call; its figures scatter from -7% to +19%, and 5 of 12 sit inside the bands |
| 27 | **Each outage's posterior median start, summed** | you (strongest rival on step 3) | TKC2 202,703 (all 12 outside bands); **full SAIDI 296.6, TKC2 off** | Field practice: an expected total is the sum of the expected durations. Drawing the starts (seed 20261208, 4,000 draws) puts the median of TKC2's total SAIDI at 336.4, the 5th to 95th percentiles at 315.5 to 359.4, and P(over 300) at 0.999. Applied to the total, the median gives the same list. Not in the box (Fix 4) |
| 28 | Each outage's most likely (MAP) start, summed | you | TKC2 SAIDI 204.0 (off) | same pin as row 27 |

**Strongest rival.** House rule 2 names the most rigorous standard design on step 3: the full posterior of the total,
by simulation. It gives TKC2 336.4 and P(over 300) of 0.999, so it confirms the call. Calibrating the calling rate on
the breaker slice, where the start is known, gives a factor of 1.015 and TKC2 333.9 (author's parts); same call. On
step 2 the exact-marginal classification fit is the rigorous form. Its seeds and constants all file the same four.

### Convention check and the rest of Part B

- **Convention check:** every deciding rule is stated (Policy 1.2, 2.1, 2.2, 3.1, 3.2, 4.1, 5.2, 6.1 to 6.3, 7.1;
  OP-07 3.1 to 3.6, 5.2, 5.3, 7.1) or forced by a computed check (rows 2, 17 to 19, 27).
- **Prompt-instruction replay:** "under the board's reliability policy" and "count customers as active services
  normally fed from the circuit" are followed literally by the blocks. No departure.
- **Margin:**
  - Nearest listed, TKC2: 336.8 in my rebuild (author 330.0). Defensible variants run 328.0 to 342.1 (author's parts),
    so it holds.
  - Nearest unlisted, CNG1: 271.4 in my rebuild (author 260.2). Step-2 variants run 261.6 to 279.9. The gap of 20.1 at
    worst is under twice the spread (18.3): **thin, a note only.**
- **Reproducibility:** the seed is stated (22401, with stream 700 plus the circuit index) and the call holds across
  seeds.
- **Data anomalies:** each has a policy or a forced resolution, and none moves the call:
  - prefixed service locations (2,578 calls);
  - 101 re-opened tickets;
  - 190 retired locations on the model, and 61 pending ones off it;
  - pre-2021 device names (none in the year);
  - 2 outages opened on 2025-10-01;
  - a circuit riding its sister's breaker (25-02874).
- **giveaway file:** none. No file states the list, a SAIDI or a graded figure.
- **Gate B, distinctive terms:** "ledger" appears in no shipped file. It sits in the explanation, not the action, so
  wording alone is no finding.

determinism: **pinned**. unpinned_forks: none. Every alternative that changes the call was run, and each is ruled out
by a quoted line or a figure computed from the files (rows 1, 2, 16, 17, 18, 19, 25, 27, 28).

## Fix (solution only; FIX_NOW)

1. **Step 3 bands.** Raise each upper edge to about +7% of the stated value and keep the lower edges at -3%. This takes
   my rebuild of the blocks' own method (+1.0% to +2.2%) and the box's routes 4, 5 and 6 (largest: MSF1 118,808 at
   +6.6%, PNC1 134,192 at +5.7%). The ledger (-45%), the gaps (-31%) and the posterior median (-11%) stay out. Grade
   step 3 as "at least 10 of the 12 inside band". The wait-at-the-call-hour route then still fails, since only 5 or 6
   of its 12 land inside.
2. **Step 2 bands**, or the rule that closes them:
   - widen: ASH1 to 485, MSF2 to 1,185, PNC1 to 2,700, TKC2 to 277, CNG1's lower edge to 1,450, SDT1 to 565;
   - the wrong routes stay far outside: a third gives PNC1 1,526, call volume 1,445, called laterals only 1,824.
3. **Missing sentences, Independent step 2 sub-step 3.**
   - How the prior is updated. Example: "the unit-count shares re-estimated each pass from the out-set posteriors of the
     lockouts with 10 calls or more, the 0.8, 0.12 and 0.08 counted as one lockout". A fixed prior moves ASH1 to 480.
   - That the restart kept is the one with the highest marginal likelihood.
   - Which services set a lateral's exposure (active on 2026-09-30).
   - In sub-step 2, name the rate behind "all-out predicts 642.3" or restate the figure; mine are 2,646 and 1,289.
4. **Box, tempting wrong approaches.** Add the per-outage posterior median (or most likely) start, summed:
   - figures: Turkey Creek 2 SAIDI about 297 (204 at the mode), filing Ash Creek 1, Mesquite Flat 2 and Pinnacle 1;
   - what rules it out: an expected total is the sum of the expected durations. Drawn jointly, Turkey Creek 2's total
     has a median of 336 and is over 300 with probability 0.999.
   - Since the box holds two wrong approaches, this one replaces the "flat third" row, which the 0.252 check already
     pins in Step-by-Step sub-step 4.
5. **Gaps rule.** State how the gaps route treats single-caller tickets, so its 216.7 and 0.023 rebuild.

**Improve (notes):**
- CNG1's margin is thin against the spread of the step-2 variants.
- The gaps route's pin is the implied start clock against the SCADA fault clock, which assumes fuse and transformer
  faults keep that clock. It is a modelled link, not a filed one. The first-report check (0.016 observed in the year
  for one to three services, 00:00 to 05:00) is the model-free support. Quote it beside the pin.
