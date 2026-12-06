# task3 determinism check, pass 2 (Holistic Audit v4, determinism mode)

Run 2026-12-06 in workspace `/tmp/holistic-task3-determinism-k5pdqgnd`. Cut seen: prompt.txt 30977d7161c12fb0869f8545e11b0314,
target.zip 665f50e2a021aa7c2b0dcd2977fc875b, submission.md 3c43b8215b83eabd2c743f410a93dcff (14 input files, the four
answer fields; tags left out). Every figure below was computed in the workspace's `work/` from the shipped files.

## Verdict

- **Verdict:** DETERMINISTIC.
- **Disposition:** FIX_NOW. These are edits to the answer blocks only. The call (fund Ashby, Brook, Garrow and Holt)
  is forced by the shipped files on every rival I ran. The blocks' own admission test for the share fit is written so
  that it admits one rebuild that files a different call. Four refusal rows do not reproduce, and two answer-changing
  readings of the condition are missing from the blocks.

## Step 0

The golden is present: all four fields carry computed figures. The inputs belong to this task: the Harrowmere
commission, the eight corridors of RP-1 1.2, and every file the steps name are in the pack. Both checks pass.

## Part A: correctness

`correctness`: correct. `decision_reproduces`: yes. `mismatches`: none on a graded figure.

I derived each figure from the files first, then compared it with the author's:

| Figure | Mine | Author | |
|---|---|---|---|
| Stop rows after out-of-service (683) and second uploads (272) removed, May renumbering merged | 113,462 in 5,651 trip groups | 113,462 / 5,651 | agree |
| Recorded network share, checks 2024 to 2026 | 145,717 / 2,644,605 | 5.51% | agree |
| Closing gap and type disagreement, as recorded | 7.42, 20.7 | 7.42, 20.7 | agree |
| Holt boardings 2026, recorded / restored (CC1) | 1,620k / 1,982k | 1,620 / 1,982 | agree |
| Fitted miss table, closing gap 0.62, type disagreement 1.4 | reproduces to 0.1 | as stated | agree |
| Garrow share, recorded / at plain clothes, first stop, hour 0 (CC2) | 6.53 / 11.12 | 6.53 / 11.12 | agree |
| Pearson scale of the share fit | 0.972 | 0.972 | agree |
| Lost 2027: A, B, C, D, E, F, G, H | 525.0, 443.4, 168.5, 181.9, 149.6, 117.8, 254.8, 231.7 | same | agree |
| Lines (cost / 0.60) | 198.5, 195.3, 189.0, 204.8, 198.5, 211.2, 204.8, 217.5 | same | agree |
| Set | A, B, G, H | A, B, G, H | agree |
| Neither step (G, H) / share only / boardings only | 130.8, 101.8 / 222.0, 188.4 / 149.7, 124.7 | same | agree |
| Network factor 1.698 laid flat | Calder 198.9, Holt 211.8 | same | agree |

Internal consistency (step 5): the recommendation follows from the figures and RP-1 3.1, and each figure is stated
the same way in every block. I could only rebuild the blocks after settling the following:

- **WLS weights.** "Weights one over the root of the group's recorded passages" can be read two ways. The table
  reproduces exactly only when 1/sqrt(P) scales the rows, which gives squared-residual weights of 1/P. Read the
  other way, type A's miss at load 4 moves from 4.2 to 4.5. No graded figure moves.
- **Shortcut and refusal claims that do not reproduce:**
  - "load each side's own": I get closing gap 0.68 (1.10 times the fit's) and type disagreement 4.6, which passes
    the blocks' own test, with Holt 1,952k. The blocks say 0.82, 1.33 and 7.8.
  - log above 3: type disagreement 11.8, against 7.2 in the blocks.
  - log above 5: 1.86 times and 2.9, against 2.24 and 6.2.
  - knots from 0.5: 5.24% missed at one passage, against 5.86. Quartic: 2.72, against 2.88.
  - Effects free by corridor: Calder 183.5, against "181.5 at the most".
  - All of these land on the same set.
- **"The specification's flat 2 per cent".** No shipped file states 2 per cent. PCS-2 Annex A says "within 1 per
  cent".

## Part B: determinism

**Committed call:** fund Ashby, Brook, Garrow and Holt.
- Tightest margin: Holt, 231.7 against a line of 217.5 (+6.5%).
- Then Calder, 168.5 against 189.0, and Dunmore, 181.9 against 204.8.
- Holt clears only if restored boardings are at least about 1,860k and its band share at least about 5.73%.

**Deciding step:** both restorations together. Restoring the boardings is needed for Holt. Reading the share at the
no-inspection condition is needed for Garrow and Holt.

### Fork list (run in code; graded figures and set)

**Miss curve.** The share is the fitted one throughout this table.

| # | Rebuild | Gap (x fit) | Type dis. | Miss at 1/door | Holt 2026 (k) | Holt lost | Set |
|---|---|---|---|---|---|---|---|
| 1 | Golden | 1.00 | 1.4 | 0.00 | 1,982 | 231.7 | ABGH |
| 2 | Weights 1/sqrtP or unweighted | 1.00 | 1.6 to 1.7 | 0 | 1,982 to 1,983 | 231.8 | ABGH |
| 3 | First knot 1 or 3; knots 2,5,10,15,24; 2,4,8,16,32; 2,6,12,24; flat from 16 or 30 | 1.00 to 1.15 | 1.0 to 2.9 | 0 | 1,975 to 1,987 | 231.0 to 232.3 | ABGH |
| 4 | Curve starting at 0 / 0.5 (fails PCS-2 Annex A 1%) | 0.99 | 1.6 / 2.4 | 1.88 / 5.24 | 1,970 / 1,961 | 230.4 / 229.3 | ABGH |
| 5 | Load by month / over all types / each side's own | 1.09 / 1.12 / 1.10 | 1.4 / 2.3 / 4.6 | 0 | 1,981 / 2,008 / 1,952 | 231.6 / 234.8 / 228.2 | ABGH |
| 6 | Fit on month groups; H1 only; H2 only | 1.00 | 1.3 to 1.4 | 0 | 1,975 to 1,982 | 230.9 to 231.8 | ABGH |
| 7 | Ridge 0.01 / 0.1 | 1.01 / 1.49 | 1.8 / 4.9 | 0 | 1,981 / 1,949 | 231.6 / 227.8 | ABGH |
| 8 | Miss as a share of true (refit) | 1.00 | 1.8 | 0 | 1,982 | 231.8 | ABGH |
| 9 | Closing: none / out side / larger corrected side | 1.00 | 1.0 / 2.0 / 2.5 | 0 | 1,981 to 1,995 | 231.6 to 233.2 | ABGH |
| 10 | Curves leaned 0.90 / 0.93 / 1.07 / 1.10 | 1.41 / 1.21 / 1.21 / 1.40 | 1.9 to 2.6 | 0 | 1,941 to 2,022 | 227.0 to 236.3 | ABGH |
| 11 | Sensor types pooled | 2.83 | 17.5 | 0 | 1,897 | 221.8 | ABGH |
| 12 | In and out pooled | 4.25 | 14.5 | 0 | 1,836 | **215.5** | **ABG** |
| 13 | Linear above 0 / 2; sqrt above 1 / 3; log above 1 / 3 / 5; quadratic, cubic above 2; quartic above 0 | 1.09 to 3.14 | 2.9 to 21.8 | 0 to 4.02 | 1,961 to 2,227 | 228.7 to 260.4 | ABGH |
| 14 | Joint fit, balance plus type agreement, feasible GLS (lambda 1.57), the strongest rival | 1.00 | 0.9 | 0 | 1,977 | 231.1 | ABGH |
| 15 | Same joint fit, type agreement overweighted (lambda 100) | 2.64 | 2.8 | 0 | 1,858 | **217.3** | **ABG** |
| 16 | No curve: recorded / mean of two sides / larger side / older types scaled to D (in, larger) | n/a | 13.4 to 20.7 | n/a | 1,573 to 1,815 | 185.1 to 213.0 | **ABG** |
| 17 | Second uploads kept | | | | 1,982 | 231.7 (Brook 450.3, Calder 170.8) | ABGH |
| 18 | Route jackknife (16 routes) | | | | 1,978 to 1,983, SE 4.0 | | ABGH |

**Share fit.** The boardings are the restored ones throughout this table.

| # | Rebuild | Test vs fit (scaled dev., df, p) | Garrow share | Holt / Garrow / Calder lost | Set |
|---|---|---|---|---|---|
| 19 | Golden Poisson, 36 terms | | 11.12 | 231.7 / 254.8 / 168.5 | ABGH |
| 20 | Logit (binomial) link; logit with dress by hours | not nested | 11.01 / 10.98 | 234.8 / 252.4 / 168.5 | ABGH |
| 21 | Sweep-by-band fixed effects (within-sweep slopes), the strongest rival | | 11.16 | 232.4 / 255.6 / 169.4 | ABGH |
| 22 | Stop by step; dress by hours; hours squared; bends at 1, 2, 4 | -1.0 to +56.1 | 11.05 to 11.12 | 230.2 to 231.6 | ABGH |
| 23 | Hours capped at 3 / 5 | +591.7 / +31.3, 0 df | 11.49 / 11.21 | 236.9 / 263.3 / 173.3 (cap 3) | ABGH |
| 24 | No dress-by-stop term | +100.2, 1 df, p 1e-23 | 11.53 | 240.4 / 264.2 / 175.2 | ABGH |
| 25 | Corridor and band as separate effects | +209.6 | 11.04 | 233.6 | ABGH |
| 26 | Effects free by corridor | -28.5 on +28, p 0.44 | 10.64 | 235.5 / 243.8 / 183.5 | ABGH |
| 27 | Effects free by band | -3.6 on +12, p 0.99 | 11.16 | 232.6 | ABGH |
| 28 | **Effects free by corridor and band (32 separate fits)** | **-131.7 on +123, p 0.28; AIC +118** | 10.80 | 240.4 / 245.9 / **192.2** | **ABCGH** |
| 29 | Paper rows dropped; paper B classed as stop 1 (+76.1) | | 11.12 to 11.13 | 231.1 to 231.9 | ABGH |
| 30 | Checks 2026 only / 2025 to 2026 / first 5 hours only | | 11.19 / 11.19 / 11.09 | 227.8 / 232.0 / 230.9 | ABGH |
| 31 | **Read at uniformed team, first stop, hour 0** | same fit | **8.68** | 180.9 / 198.9 / 131.6 | **AB** |
| 32 | **Read at plain clothes, first stop, hour 1 (earliest plain-clothes check)** | same fit | **9.78** | 203.8 / 224.1 | **ABG** |
| 33 | Cleanest checks by corridor (plain clothes, stop 0, under 2 h) | | 8.87 | 209.1 / 203.3 | AB |
| 34 | Cleanest checks' network factor; first-stop only; plain clothes only | | 7.32 to 9.24 | 148.3 to 176.4 | AB or ABG |
| 35 | Network factor 1.698 on the recorded share | | 11.09 | 211.8 / 254.2 / 198.9 | ABCG |
| 36 | Band weights for Garrow's share: recorded boardings / riders checked / equal | | 11.09 / 11.40 / **12.31** | lost unaffected | |

**Margins.**
- Cluster-robust SE of lost revenue, by sweep, from the share fit: Holt 2.9, so Holt sits +4.9 SE above its line;
  Calder sits -6.4 SE below and Dunmore -9.8 SE below.
- Route-jackknife SE on Holt's boardings: 4.0k.
- Holt's margin is thin but clean.

### Pins for every rival that moves the call

- **12 (in/out pooled) and 16 (no curve, or types scaled to D).**
  - **Data:** the closing gap is 2.64 against an achievable 0.62. True passages in and out balance over a closed
    trip by PCS-2 1.1. The type disagreement is 13.4 to 20.7 against 1.4. Type D itself shows out below in by 1.7%,
    so scaling to D leaves D's own miss.
  - **Check is independent:** the golden fit never uses the type disagreement, yet it lands at 1.4, and the joint fit
    (14) gets it to 0.9. This is a check from outside the fit, not a self-confirming one.
  - **Verdict:** pinned.
- **15 (joint fit, type agreement overweighted).** It is dominated by the feasible-GLS weighting (14) on both checks:
  closing gap 1.64 against 0.62, and type disagreement 2.8 against 0.9. Pinned.
- **28 (effects free by corridor and band).**
  - **Not supported by the data:** the 123 extra terms reduce the scaled deviance by 131.7 (p 0.28), and AIC is
    worse by 118.
  - **Calder's cells are thin:** they hold 262 plain-clothes checks between them (only 10 in the evening), and the
    log-share SEs in those cells are 0.11 to 0.26. The crossing (+3.2 on 189.0, 1.7%) sits inside that noise.
  - **Verdict:** pinned by the data, but the blocks' own rule ("one that fits no worse is kept") admits this rebuild.
    That rule is the FIX_NOW below.
- **31 (uniformed reading).**
  - **Documents:** RP-1 2.3 defines the rate when no inspection is under way and "none has been seen on the corridor
    that day". The prompt's own words are "when no inspector is about".
  - **Data:**
    - At the boarding stop, in the same 1 to 2 hour window, plain-clothes checks record 7.79% without a valid fare
      against 6.22% for uniformed teams.
    - Both check the same number of riders per check (16.4 against 16.6), so plain-clothes pairs are checking whole
      vehicles, not picking riders.
    - The gap appears on every corridor (1.16 to 1.36 times).
    - The gap grows with stops ridden (+0.083 per stop within sweeps), which is the pattern of riders reacting to
      officers they can see.
    - So the uniformed reading keeps the effect of a visible inspection in the share that RP-1 defines without one.
  - **Verdict:** pinned. This is the softest pin in the build, and the blocks do not name this rival.
- **32 (hour-1 reading).** RP-1 2.2 starts a sweep "when the first officers board a vehicle on the corridor that
  day", and 2.3 requires that none has been seen that day, so the reading belongs at hour 0. Dress by hours fits no
  better (-0.2) and moves Garrow only to 11.05, so carrying the plain-clothes effect back to hour 0 is supported.
  Pinned.
- **33 to 35 (cleanest checks, first-stop only, plain clothes only, network factor).**
  - **Hours trend:** within every dress the share falls with hours (-0.127 per hour, within sweeps), so subsets at 1
    to 2 hours sit below hour 0.
  - **Condition mix:** corridors were checked under different conditions. Calder averages stop 0.30 and 0.80 hours
    with 7.5% of checks in plain clothes; Holt averages 1.68 and 2.21 hours with 14.3%. That breaks a single network
    factor.
  - **Verdict:** pinned.
- **36 (equal band weights, Garrow 12.31).** The prompt's "the share of its riders" makes this a rider-weighted share.
  Pinned. This rival moves only CC2.

**Fixed constants and window:** 60 per cent recoverable, the cost schedule, average fares, service-plan factors and
the three-year window are all filed (RP-1 2.3, 2.4, 3.1; the cost schedule; the service plan). No constant in the
blocks lacks a file.

**Data anomalies (step 6):** none moves a graded figure past its band, and none moves the set.
- Out-of-service runs: zero passages.
- Second uploads: identical; kept, Brook files 450.3 (in band).
- Renumbered routes: mapped through the route register, both numbers posted in May.
- Paper rows: "B" means stop 0 under RP-1 2.2.
- Dress case: upper and lower case folded together.

**Giveaways (step 7):** none. The feedback, fault log, on-time and ledger files carry no figure or call. The fault
log's "Paper sheets issued; keyed by office staff" explains the paper rows and gives nothing away.

**The limits in the blocks' tests:**
- **Closing gap 1.25 times and type disagreement 5.0:** these are the author's own limits, not forced by any file.
  No rebuild near them moves the call: lean 0.90 (1.41), ridge 0.1 (1.49) and log above 5 (1.86) all file ABGH.
  Every rebuild that crosses the line fails by a large distance.
- **The 1% miss at one passage per door:** forced by PCS-2 Annex A. The rebuilds it refuses still file ABGH.
- **The deviance test:** valid for nested Poisson rebuilds. It is not valid for the logit link (a binomial against a
  Poisson deviance), and as written it admits rebuild 28.

**Results:**
- `determinism`: pinned.
- `unpinned_forks`: none.
- Every rival that moves the call (12, 15, 16, 28, 31 to 35) is refuted by a figure from the shipped files or by a
  quoted line of RP-1 or the prompt.

## Fix (solution only; nothing solvers see)

1. **Admission test for the share fit (step 4).** Replace "one that fits no worse is kept" with a likelihood-ratio
   rule on added terms: a richer rebuild is kept only when its drop in scaled deviance is significant at 5 per cent.
   Add rebuild 28 to the refusal table: +123 terms, -131.7, p 0.28, Garrow 10.80, Calder 192.2.
2. **Name the condition readings that change the call (step 4).**
   - Uniformed team, first stop, hour 0: Garrow 8.68 per cent, Holt 180.9, Garrow 198.9, funds Ashby and Brook. It
     is ruled out by RP-1 2.3 and by the 7.79 against 6.22 dress gap at the boarding stop with equal riders checked.
   - Plain clothes at hour 1: Garrow 9.78, Holt 203.8, funds Ashby, Brook and Garrow. It is ruled out by RP-1 2.2 and
     2.3.
3. **Correct or define the refusal rows that do not reproduce** (Part A): load each side's own (it passes under the
   plain reading, Holt 1,952), log above 3 and 5, knots from 0.5, quartic, and "Calder 181.5 at the most" (183.5
   with all four effects free by corridor).
4. **Logit link.** Refuse it on a ground other than a Poisson-against-binomial deviance difference, or admit it: it
   files ABGH, Garrow 11.01.
5. **Wording.** State the WLS weights as row scaling by 1/sqrt(P) (squared-residual weight 1/P). Remove or source
   "the specification's flat 2 per cent": PCS-2 says 1 per cent.

No change to `prompt.txt` or `target.zip` is needed. Optional hardening for the author, not required by this
verdict: the uniformed-reading pin rests on reading RP-1 2.3's "seen". If the prompt is rewritten, "when riders see
no inspector about" would make the pin literal.
