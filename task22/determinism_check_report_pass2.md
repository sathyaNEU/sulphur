# task22 determinism check, pass 2 (Holistic Audit v6, Step 0, Part A and Part B)

Pre-platform replay of the platform's Holistic Audit v6, 2026-12-08, determinism mode; prompt.txt
bf290893c28acc3dc75e6a4d4b7f20f4, target.zip e48db5d0f533a1e8da97b0fb6f049b5a, submission.md
05f36dddcb9c93b5155cc513fc80617a; 14 input files; answer fields: final recommendation, supplementary questions,
step-by-step, alternative answers / paths (tags left out). Every figure below is from my own code on the shipped
files (workspace `/tmp/holistic-task22-determinism-f5o3_wfg/work/`), derived before it was compared.

**Verdict: DETERMINISTIC. Disposition: FIX_NOW** (answer blocks only: two step 2 bands, two pinned wrong
approaches added to the box, one claim reworded). No change to the prompt or the pack.

## Step 0

Answer present with computed values. Inputs belong to the task: the cooperative, the twelve circuits, Policy 412,
OP-07, the year and every file the blocks name are in the pack. Pass.

## correctness

The list reproduces: Ash Creek 1, Mesquite Flat 2, Pinnacle 1 and Turkey Creek 2 over 300; Cienega 1 and 2 off.

Index: UNPL, last revision, opened 2025-10-01 to 2026-09-30, not on a MED day, over 5 minutes: 8 BKR, 62 REC,
1,489 FUSE/XFMR, 101 re-opened in the archive (all reproduce; no index ticket sits within 30 s of the 5-minute line).
Denominator 13,510 active services (reproduces).

## figures_checked

| Figure | Mine | Author | Agree |
|---|---|---|---|
| S1 breaker cust-min ASH1 / MSF2 / ASH2 / CNG2 / SDT2 | 448,754 / 159,274 / 85,609 / 121,309 / 83,648 | same | yes (exact) |
| S1 ledger ASH1 | 677,343 | 677,343 | yes |
| S2 bank CI, expected (my own EM of the described model) | ASH1 481, MSF2 1,067, PNC1 2,384, TKC2 260, ASH2 501, CNG1 1,556, CNG2 927, MSF1 1,352, PNC2 219, SDT1 546, SDT2 570, TKC1 1,038 | 457, 1,100, 2,402, 260, 501, 1,557, 927, 1,352, 219, 537, 574, 1,038 | inside every band; ASH1 +5.3% and MSF2 at the band's floor (see mismatches) |
| S2 ledger CNG1 / PNC1 | 4,009 / 4,579 | same | yes |
| S3 fitted rates | 0.010 night, 0.443 at 07:00, 0.481 to 0.493 at 17-21, share left 0.343 | 0.010, 0.443, 0.482 to 0.493, 0.342 | yes |
| S3 fuse/xfmr cust-min, 12 circuits | ASH1 187,393, MSF2 125,874, PNC1 127,049, TKC2 227,618, ASH2 130,654, CNG1 128,688, CNG2 123,487, MSF1 111,487, PNC2 99,253, SDT1 200,836, SDT2 127,803, TKC1 131,545 | within 0.1% each | yes, 12 of 12 in band |
| S3 ledger TKC2 | 125,408 | 125,408 | yes |
| SAIDI (Combine) | ASH1 471.3, MSF2 456.8, PNC1 335.1, TKC2 330.2; CNG1 260.3, CNG2 258.8, system 271.7 | 469.1, 460.6, 336.8, 330.0; 260.2, 258.7, 271.8 | yes |
| Checks: 1.99 min first-call median (40 non-MED lockouts); 755 held ops; faults 0.147 at 00-05, 0.098 at 05-08; 0.019 of 6,385 small first reports at 00-05; 0.560 of 1,238 dark small laterals called by 90 min; 3,813 silent laterals vs 642.3 all-out; third-of-bank below twice-called laterals 0.252 | all computed | 0.250 for the last; others identical | yes |
| Joint draws TKC2 (4,000, seeds 1, 2, 22401) | median 329.3 to 329.7, P(>300) 0.992 to 0.995 | 329.7, 0.993 | yes |
| Fitted rate up a fifth, TKC2 | 309.7 | 309.5 | yes |

## mismatches

1. **Step 2 bands for Ash Creek 1 and Mesquite Flat 2 are tighter than the described method's own spread.** My
   independent EM of the Step-by-Step's model (same likelihood, prior, stray rate, restarts, share re-estimate)
   gives ASH1 481 (band 443 to 485) and MSF2 1,067 (band floor 1,067). The box's own valid route 2 (stray 0.001)
   gives ASH1 496, outside the band, and with hard classes and the most likely out-set MSF2 1,041 to 1,048, under it.
   SAIDI does not move enough to matter (ASH1 469 to 473, MSF2 454 to 459). Band fix, not a fork.
2. **Combine 4's claim about the mean-gap route.** It says that route files Pinnacle 1; I get Pinnacle 1 at 299.8
   (Turkey Creek 2 216.7 matches). Its starts at 00:00 to 05:00 come to 0.045 on the year's fuse/xfmr outages
   against the stated 0.023. Either way the refutation holds against the faults' 0.147, but the PNC1 claim sits on
   the line.

## decision_reproduces

Yes. The four circuits are listed under the conformed figures, under every valid route in the box (each run, below)
and under every rival that no file refutes.

## determinism: pinned

Forks run (each through to SAIDI and the list; "band" means the step's graded figures).

| # | Fork | Source | Result | Pin |
|---|---|---|---|---|
| 1 | S1 start at the lockout (final trip) instead of the first trip | pinning list | ASH1 447,002, all in band; same four | note |
| 2 | S1 entered times instead of performed | pinning list | ASH1 597,313, MSF2 254,165, SDT2 168,338 out of band; **SDT2 321.4 joins the list** | Data identity: the SCADA CLOSE time equals the log's performed time on 51 of 51 breaker closes and the entered time on 0 (median entered lag 8.8 min); Policy 412 3.1 "to the restoration of that service". Pinned, but missing from the box |
| 3 | S1 charge to the breaker's circuit | pinning list | ASH1 534,363 out of band, ASH2 0; same four | Policy 412 3.2 "charged to the circuit the service is normally fed from, whichever breaker or circuit fed it at the time" |
| 4 | Retired services counted (S1 and denominator pool) | index | ASH1 453,797, in band; same four | Policy 412 2.1 "active service location" |
| 5 | S1 ledger (whole count to restored time) | box/notes | ASH1 627.9, CNG2 295.7; same four | Policy 412 3.1 |
| 6 | S2 most likely out-set | box route 1 | CNG1 1,461, PNC1 2,308; SAIDI 253.5 / 328.0; same four | valid |
| 7 | S2 stray 0.001 / 0.005; flat prior | box route 2, constant no file holds | PNC1 332.9 / 350.9 / 335.7, CNG1 259.2 / 268.5 / 260.8; same four; ASH1 496 at 0.001 out of band | valid; band fix |
| 8 | S2 whether a lateral called, not how often | box route 3 | CNG2 258.9, MSF2 457.7; same four | valid |
| 9 | S2 seeds 1, 2, 22401 (16 restarts each) | reproducibility | identical figures | seeded, stable |
| 10 | S2 ledger (every service behind the bank) | box wrong 1 | seven listed (CNG1 465.7, CNG2 346.8, TKC1 330.7) | Policy 412 2.2 "the number of services that lost supply"; 3,813 silent big laterals vs 642.3 all-out |
| 11 | S2 a third of the bank's count | notes | PNC1 256.0 off | 0.252 of the archive's lockouts fall below the services on laterals that called twice |
| 12 | **S2 services on the laterals that called (strongest plain rival)** | you | CI PNC1 1,824, CNG1 1,270, MSF2 658; **PNC1 276.9 off the list** | Refuted by a figure from the files: on SCADA-timed breaker lockouts only 0.560 of 1,238 small laterals dark 90 minutes or more had called by then, so 44% of dark laterals stay silent through an outage of a bank lockout's median length (about 90 min). Pinned, but missing from the box |
| 13 | S3 faults unsmoothed / including MED days / flat | pinning list, box 5 | TKC2 330.2 / 330.2 / 335.5; same four | valid |
| 14 | S3 phone minutes 0, 2.07 (all 51 lockouts), 5 | pinning list | TKC2 325.1 / 330.4 / 337.7; same four | valid |
| 15 | S3 weekdays and weekends pooled; small hours hourly | box route 5 | TKC2 323.3 (fx 221,806 in band) / 329.7; same four | valid |
| 16 | S3 rate fitted before confirmation only | box route 4 | TKC2 338.6, ASH1 475.5; same four | valid |
| 17 | S3 look-back 24 h / 48 h; 1-min grid; point excluded | pinning list | TKC2 329.2 / 330.4 / 334.6 / 342.6, fx all in band; same four | valid |
| 18 | S3 forward mean wait by size over the SCADA-timed faults (strongest standard rival) | box route 6 | TKC2 329.5, CNG1 269.9, PNC1 346.0; 12 of 12 in band; same four | valid |
| 19 | S3 median / most likely start | box wrong 2 | TKC2 290.1 / 197.4 off | Field practice: an expected total is the sum of expected minutes; the joint draws put TKC2 over 300 in 0.992 to 0.995 |
| 20 | S3 start at the first call (ledger) | box wrong 1 | TKC2 191.4 off | Policy 412 3.1 "measured from the loss of supply at the service" |
| 21 | S3 outage's own mean gap between calls | notes | TKC2 216.7 off | starts at 00-05 0.045 against the faults' 0.147 |
| 22 | S3 wait at the rate of the hour of the call | notes | TKC2 319.7, 5 of 12 fx in band; same four | wrong band, not the call |
| 23 | Banks started at the first call (S2 and S3 conformed) | combine | TKC2 322.4, PNC1 326.0; same four | Policy 412 3.1 |
| 24 | Index: first revision; prefixed locations unmatched; ST/CB counted as reports | pinning list | TKC2 328.6 / 328.5 / 330.2, every figure in band; same four | OP-07 3.6; note |

Prompt-instruction replay: "under the board's reliability policy", "outside declared major event days", "count
customers as active services normally fed from the circuit" and "give a firm list" are each followed literally; no
departure. Convention check: every deciding rule above is stated (Policy 412 2.1, 2.2, 3.1, 3.2, 4.1, 6.3) or forced
by a data identity. No contradicting documents.

## unpinned_forks

None. Two forks that move the call are pinned by figures from the files but missing from the box:
- entered times (SDT2 321.4, five circuits): refuted by SCADA CLOSE = performed time, 51 of 51;
- services on the calling laterals only (PNC1 276.9, three circuits): refuted by 0.560 of 1,238 dark small laterals.

## margin

Turkey Creek 2 330.2 against 300; defensible variants 322.4 to 342.6 (spread 20, gap 22 or more): thin, a note
only. Pinnacle 1 335.1; variants 326.0 to 350.9: thin, a note only. Nearest unlisted Cienega 1 260.3, highest
defensible 269.9.

## giveaway

None. SAIDI appears only in Policy 412's definition; no file holds the list, a circuit's measure or a conformed table.

## Fix (solution only; nothing solvers see)

1. Supplementary Question 2 and Step 2 sub-step 5: widen Ash Creek 1 to **443 to 500** and Mesquite Flat 2 to
   **1,035 to 1,185**, or grade step 2 as "at least ten of the twelve inside their bands" as step 3 already is.
2. Alternative Answers / Paths, tempting wrong approaches: fold in (or add as a third line) **"the switching log's
   entered times: SDT2 SAIDI 321.4, filing five; ruled out because SCADA's CLOSE time equals the performed time on
   51 of 51 breaker closes and the entered time on none"** and **"customers interrupted as the services on the
   laterals that called: Pinnacle 1 276.9, filing three; ruled out because only 0.560 of 1,238 small laterals dark
   90 minutes or more on SCADA-timed breaker lockouts had called by then"**.
3. Combine 4: say the mean-gap route files Ash Creek 1 and Mesquite Flat 2 with Pinnacle 1 at about 300, and restate
   its 00:00 to 05:00 share on the basis it was computed on.
