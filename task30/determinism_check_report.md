# task30 determinism check (Holistic Audit v4, determinism mode: Step 0, Part A, Part B; house Gates A to E)

Run 2026-12-06 before the platform's runs. Cut audited: prompt.txt 04e1ff06cfea963a1cec38af327c29be, target.zip
177cb96765eee171226ebf93b3c678fe, submission.md f4bca9f75eef14399f28e527d3afac19 (18 input files; the four answer
fields only, tags left out).

## Verdict

**NOT_DETERMINISTIC. Disposition: SEND_BACK** (one sentence in the pack). Answer-block repairs (FIX_NOW) are listed
under Fix.

- correctness: **correct as written**, with step-line slips. Every graded figure and the call reproduce from the
  shipped files by the blocks' method, derived first. The slips sit in step lines, not graded figures: Thirlmoss's
  share is 0.26 for 0.25, a keyed-days range does not reproduce, and an overrun split does not reproduce.
- decision_reproduces: **yes**, under the blocks' reading of "controller fault".
- determinism: **not_pinned**, on one fork: which controller faults the desk's 85 per cent applies to.
  - **What the agreement says.** Remote desk agreement 1.2 defines "A controller fault is a fault of a lift
    controller's processor, software or inputs **that a remote reset or a parameter change clears**." Read
    restrictively, call-outs on which the controller board had to be changed are out of the 85 per cent base.
  - **How the files mark those call-outs.** Close code CT-BRD is "Controller board changed". The parts catalogue
    classes every controller part as "controller board". The latent fit's controller class draws a board on 0.211 of
    its call-outs, against 0.005 to 0.021 for the other classes.
  - **What the rival does to the graded figures.** Under that reading, on the golden's own two fits:
    - cleared falls to Wexbourne 822 and Pennar 898, against CC1 bands of 976 to 1,088 and 1,052 to 1,169;
    - hours freed fall to 15,645, against the SQ2 band of 18,761 to 20,241;
    - Colby Vale sits 114 hours under its cover (-0.27 per cent).
  - **What it does to the call.** Across the 81 admitted rebuilds, Colby Vale runs -0.71 to +0.36 per cent, and 10 of
    the 81 name Colby Vale short (four depots).
  - **No pin.** No file sentence settles whether a board-change controller fault is in the base:
    - for the golden: close_codes.csv and parts_catalogue.csv put board changes in cause group "controller", and the
      85 per cent itself implies some controller faults need attendance;
    - for the rival: 1.2's restrictive clause.
  - This is the author's reading being the more natural one: NO PIN FOUND.
- Every other rival that moves the call is refuted by a figure from the shipped files, or closed by a definition
  sentence (fork list below). Without the board fork, the call holds in all 81 admitted rebuilds: Pennar +1.5 to +2.8
  per cent and Colby Vale -2.1 to -1.0.
- giveaway file: none.

## Step 0

Golden present. Inputs belong: Corvane, the six depots, the agreement, the 2026 schedule and roster budget are in the
pack.

## Part A: figures_checked

I derived each figure from the files before comparing it.
- **Links.** I dropped the twice-sent lines (FS-07 5.1) and mapped the old depot codes through the register.
- **Records of the cause.** Parts are tied to a job by a direct issue to the job, or by a van issue followed by its
  van-to-job move. The event is the last fault event on the lift before the ticket, with UTC converted to UK local
  time (every lag is 0 to 4 minutes).
- **Cause model.** A latent class EM on the 85,667 call-outs on gateway-connected lifts. Close code, parts and event
  each have 4 levels ("none" is a level). There are 4 classes, depot class shares and depot close-code tables; the
  parts and event tables are shared; the floor is 0.01 and there are 1,500 iterations. Random and diagonal starts all
  converge to the same likelihood.
- **Hours.** OLS by depot with no intercept, of paid hours less vehicle drive on site visits and jobs by kind. The
  depot's drive per site visit is then added back.
- **Admission rule.** I admit a rebuild when it reproduces each depot's 2023 to 2025 paid hours within |z| of 3.7. Here
  z = (predicted minus recorded total) / (the golden fit's residual sd x the square root of the depot's days), the
  blocks' 3.7 on my metric.

| Figure | Mine | Blocks | Agree |
|---|---|---|---|
| lines / jobs / engineer-days / site visits / gateway call-outs | 432,701 / 430,387 / 112,176 / 297,404 / 85,667 | same | yes |
| close-code and event controller shares by depot | .136 .169 .115 .146 .432 .364; .191 .167 .151 .205 .143 .152 | same to 2 dp | yes |
| latent controller share (H, CV, T, W, P, S) | .354 .300 **.254** .397 .236 .266 | .35 .30 **.26** .40 .24 .27 | Thirlmoss **no**: author error. The share is 0.2543 to 0.2547 under either floor placement, and the blocks' own 1,389 implies 0.2546. |
| 2 x LL: K=3 loss / K=5 gain; AIC and BIC; tables freed by depot; one close-code table | 4,587.6 / 45.7; 570,356 and 571,423 vs 570,371 and 571,718; +111.1 on 120; -4,537.7 | 4,587.6 / 44.8; same; +111.1; -4,537.4 | yes |
| off-gateway call-outs added with one mix (-743.8 on 18) | not computed: how the event record enters off the gateway cannot be rebuilt from the blocks | | n/a (incidental) |
| CC1 cleared Wexbourne / Pennar | 1,042.3 / 1,139.0 (floor in each M-step); 1,043.2 / 1,140.8 (floor once on the table) | 1,043 / 1,140 | yes (within 1; the floor's placement reads two ways) |
| cleared, all depots | 1,577 965 1,388 1,042 1,139 948 | 1,578 966 1,389 1,043 1,140 949 | yes, within 1 |
| close code as cause: Wex / Pen cleared | 382 / 2,079 | same | yes |
| time per site visit; fleet hours per job | .94 1.07 .86 1.25 1.01 1.15; 1.78 2.29 3.22 3.41 .58 1.80 | same | yes |
| CC2 planned-visit hours Stowick / Colby Vale (and all six) | 39,093 / 26,910 (31,197 26,910 34,202 26,015 33,373 39,093) | same | yes |
| SQ1 2026 hours | 48,815 41,545 55,009 38,670 50,227 55,922 | 48,812 41,543 55,006 38,669 50,224 55,920 | yes (within 3 h) |
| cover and gaps | 56,320 ... 51,040; -13.33 -1.64 -13.18 +9.86 +1.92 +9.57 | same | yes |
| SQ2 hours freed | 19,840 (floor in each M-step); 19,862 (floor once on the table) | 19,855 | yes at band precision. 19,855 is the blocks' own cleared counts x time per call-out; those counts sit between the two floor placements. |
| step 7: disagreement share; latent ratio; close-code ratio | 0.0596; 0.9947; 0.399 | 0.0596; 0.9948; 0.394 | yes |
| step 7: busiest tenth, mean paid hours; fit and booked ratios | 6.356; 1.0000; 1.254, only as days at or above the 90th percentile of jobs per site visit (13.4 per cent of days, ties at 2.5). The first tenth by rank gives 6.14, 1.0009, 1.287. | 6.36; 1.0000; 1.254 | yes on one reading; "tenth" reads two ways |
| step 7: keyed days with no weights overstate paid hours | 4.21 to 6.16 per cent | 5.29 to 6.29 | **no** |
| step 4: keyed share on overrun days vs others | paid > 10 h: 0.355 / 0.152; > standard sum: 0.208 / 0.072; > fit + 1 h: 0.344 / 0.165 | 0.36 / 0.09 | **no** ("overran" undefined) |
| step 8: the four hurried readings | CV +12.81, Pen -4.35; CV +10.23 with four depots; Pen -3.32; Pen -5.38 | same | yes |
| step 7: refusals (half pooling 6.1, keyed weighted 6.2, "each depot alone" 6.6 SE); 89 rebuilds | Half pooling z up to 7.2. Keyed IPW 13 to 27. "Each depot alone" is not identifiable. The 89 are not enumerable. | | The refusals reproduce in direction; the SE is undefined |

**mismatches:**
- Thirlmoss 0.26 should read 0.25.
- The keyed-days range does not reproduce.
- The 0.36 / 0.09 overrun split does not reproduce.
- Undefined rules: the floor's placement, "tenth", the SE, and "each depot alone".

None touches a graded figure or the call. Internal consistency holds:
- the call follows from the roster budget's "exceed";
- figures agree across blocks;
- cover = budgeted engineers x 1,760;
- freed = cleared x (time per site visit + call-out hours).

## Part B: determinism

**Committed call and deciding step.** The call is Wexbourne, Pennar and Stowick short. The deciding steps separate it
from the hurried call (Colby Vale, Wexbourne and Stowick):
- the controller share fitted across three records (Pennar moves from -3.3 to +1.9 per cent);
- day hours fitted on visits and jobs, not booked line hours (Colby Vale moves from +10.2 to -1.6 per cent).

**Fork list (run in code).** Gaps are Pennar / Colby Vale, in per cent over cover.

| # | Class | Rival | Pen / CV | Call | Status |
|---|---|---|---|---|---|
| **0** | **which faults the 85 % covers** | **controller faults, less those where a board was changed (agreement 1.2's "that a remote reset or a parameter change clears"): latent share x (1 - P(board given the controller class))** | **+3.27 / -0.27 on the golden fits; +2.9 to +4.0 / -0.71 to +0.36 over 81 admitted rebuilds** | **same on the golden fits; CV, W, P, S in 10 of 81** | **NO PIN FOUND. CC1 falls to 822 / 898 and SQ2 to 15,645, all far outside their bands; Colby Vale straddles its line.** |
| 0b | same | close code CT-RST, CT-PAR, CT-SWL only | -1.86 / +2.21 | CV, W, S | Refuted as a close-code reading (row 1). |
| 1 | cause, one record | close code as the cause | -3.32 / +1.20 | CV, W, S | Refuted. Predicts 0.399 of the 0.0596 disagreement share (latent fit 0.995); its shares fixed in the fit lose 3,619.9 in 2LL on 6 df. |
| 2 | cause, one record | event only | +4.44 / +1.23 | CV, W, P, S | Refuted. Predicts 1.56 x. |
| 3 | cause, one record | parts only | +6.67 / +3.26 | CV, W, P, S | Refuted. Predicts 1.20 x. |
| 4 | cause, rule | any sign | -5.38 / -1.89 | W, S | Refuted. Predicts 0.586 x. |
| 5 | cause, rule | plurality, ties to close code | -3.35 / +0.40 | CV, W, S | Refuted. Predicts 0.622 x. |
| 6 | cause, rule | precedence event > parts > close; parts > event > close | -0.48 / +0.13; -0.65 / -0.06 | CV, W, S; W, S | Refuted. Predicts 1.44 x and 1.60 x. |
| 7 | cause, calibration | close code deconvolved on parts = event agreement | -6.39 / -2.34 | W, S | Refuted. Fixed shares lose 2,058.2 in 2LL on 6 df. |
| 8 | cause, calibration | P(controller given close code) from agreement cases | +2.84 / +0.73 | CV, W, P, S | Refuted. Loses 443.0 on 6 df. |
| 9 | which call-outs enter | latent fit on gateway-raised call-outs only, shares applied to all gateway call-outs | -0.02 / -2.83 | W, S | Refuted. See the note on rows 9 and 10 below the table. |
| 10 | which call-outs enter | that complete-case fit, phone-raised call-outs scored from close code and parts | -0.59 / -2.94 | W, S | Refuted. As row 9; fixed shares lose 85.2 on 6 df. |
| 11 | which call-outs enter | event missing at random for phone-raised call-outs, fitted jointly | +1.47 / -2.03 | same | Holds. CC1 at 1,123 / 1,220 is outside the bands, but the 5,178.0 likelihood ratio refutes it, so no band change. |
| 12 | which call-outs enter | all call-outs on and off the gateway, one mix | +0.95 / -0.81 | same | Holds. Population: agreement 2.3. |
| 13 | number of classes | K=3; K=5; K=6 | -7.62 / -6.41; +1.86 / -1.65; +2.86 / -0.64 | W, S; same; same | K=3 refuted (4,587.6, AIC, BIC). K=6 refused by AIC and BIC. |
| 14 | shared vs depot tables | all by depot; all shared; close code with event by depot; close code with parts by depot | +2.13 / -2.00; -2.91 / +1.58; +1.95 / -1.78; +1.98 / -1.74 | same; CV, W, S; same; same | All by depot: refused by AIC and BIC (its freed hours, 16,693, are noted). All shared: refused by 4,537.7. |
| 15 | smoothing, starts, iterations | floor 0; floor 1 per cell; 200 or 5,000 iterations; random and diagonal starts | +1.91; +2.44 / -1.29; +2.06; same | same | Hold. Floor 1 is a constant no file holds; it moves Pennar cleared to 1,047 and freed hours to 18,685: band. |
| 16 | years (cause) | 2025; 2024 to 2025; 2023 alone; 2024 alone | +1.82; +2.31; +1.28; +2.76 | same | Hold. 2023 and 2024 alone (Pennar cleared 1,254 and 990) are not the latest year: noted, not admitted. |
| 17 | hygiene (cause) | parts without van moves; UTC read as local; nearest event either side | +1.89; +1.92; +1.92 | same | Immaterial. |
| 18 | hours estimator | fully pooled; half pooled; depot site-visit term with pooled job hours; intercept per day; drive as a regressor; no drive data; visit-type drive split; WLS 1/jobs | +2.5 / -1.8; +2.2 / -1.7; +1.95 / -1.88; +1.94 / -1.77; same; +1.9; +1.93; +2.0 | same | Hold. Pooled refused (z up to 14.3); half pooled refused (7.2). The rest are admitted (|z| at most 0.9). The pooled-jobs variant puts Stowick at 39,326 and Colby Vale at 26,731: band. |
| 19 | hours estimator | Huber; median regression | +1.25 / -2.20; +0.95 / -2.61 | same | Hold. Refused: z -5.2 to -6.4 and -8.8 to -10.6 (they fit a location other than the mean that total hours need). |
| 20 | keyed days (the strongest hours rival) | MAN days only; IPW of keyed days (logit on paid; on paid, paid squared, jobs, visits and drive; on no outcome; pooled or by depot); keyed line hours per job | +9.1 / +5.3; +4.2 to +8.3 / +0.4 to +3.9; +8.6 / +18.2 | CV, W, P, S | Refuted. They over-predict every depot's recorded paid hours, z +13 to +80. |
| 21 | booked hours | booked line hours per job (depot; fleet) | +0.4 / +10.2; +2.5 / +7.2 | CV, W, P, S | Refuted. FS-07 2.1 (STD lines are the day's paid hours spread by standard times), and booked hours over-predict the busiest days 1.254 x. |
| 22 | days in | drop days over 12 h; over 14 h; over 16 h; under 2 h; trim 1 to 99 per cent; STD days only; drop Saturdays | -0.20 / -3.62; +1.37; +1.83; +1.93; +1.4; +0.13 / -3.08; +1.94 | over 12 h: W, S; rest same | Over 12 h is refuted by plan 2.1 ("every paid hour of a field day counts"), FS-07 4.1 (hours past ten are approved paid hours) and z of -14.6 to -21.4. Trim (z to -5.6), over 14 h (to -6.0) and STD only (to -14.0) are refused. Over 16 h, under 2 h and Saturdays are admitted. |
| 23 | years (hours) | 2023; 2024; 2025; 2024 to 2025 | +1.8; +1.6; +2.3; +2.0 | same | Hold. The 2025 fit (z 0.2 on its year, at most 2.8 on all) puts Stowick at 39,278: band. |
| 24 | hygiene (hours) | re-sent lines kept | +2.55 / -1.11 | same | Holds. Pinned by FS-07 5.1 ("one line for each job, engineer and date"). |
| 25 | definitions | hours without drive; cover from engineers in post; freed hours as the call-out job's hours only | all under, by 12 to 25; P, S; 12,597 | moves | Pinned by plan 2.1; by the roster budget basis ("budgeted engineers at 1,760 net hours ... exceed its cover is short"); by plan 2.4 with 2.5. |
| 26 | inputs | 2026 gateway call-outs | schedule column "Expected call-outs on gateway-connected lifts" | n/a | Stated. |

Note on rows 9 and 10. Both assume the gateway-raised cause mix holds for phone-raised call-outs. The population pin
is agreement 1.3 and 2.1: the desk takes every call-out on a gateway lift, "whether it was raised by the gateway, by
a customer or by a member of the public".

The evidence reads both ways:
- **Parts.** Phone-raised call-outs carry a lower parts controller share at every depot (Harnsea 0.050 against
  0.101; Pennar 0.034 against 0.077).
- **Close code.** It shows the opposite at Pennar (0.486 against 0.395) and Stowick (0.387 against 0.352). The latent
  fit attributes that to those two depots' close-code bias toward controller (their depot close-code tables).
- **Likelihood.** The constraint that raising is independent of class loses 5,178.0 in 2LL on 3 df. The rivals'
  fixed shares lose 56.4 (row 9) and 85.2 (row 10) on 6 df.

**Strongest rival run (rule 2).**
- **Hours side:** keyed days reweighted for how days come to be keyed (row 20). Every specification flips the call,
  and every one is refuted by the depots' recorded paid hours.
- **Cause side:** the complete-case latent fit with phone-raised call-outs scored (row 10). It is refuted as in the
  note above.
- **Definitions:** row 0 is not a method rival but a reading of the agreement's definition, and nothing in the files
  refutes it.

**Gate B:** Every term in the Final Recommendation is in a shipped file except "technicians'", which sits in the
rejected-reading clause (wording only).

**Gate C/E:** Row 0 is an operationalization fork on "the call-outs the desk will clear": agreement 1.2 against 3.1
and the files' cause-group taxonomy. The other asks are defined by plan §2 and the roster budget basis.

## Fix

**SEND_BACK (input_files): one pin, in the pack, in business wording.** Settle which call-outs the 85 per cent covers.
The least leaky way is to drop agreement 1.2's restrictive clause, so it reads: "A controller fault is a fault of a
lift controller's processor, boards, software or inputs." An alternative is a sentence in the plan brief §2 or the
agreement 3.1 saying the commitment counts every call-out whose cause is a controller fault, whatever the engineer
fitted. Either way it names the WHAT (which call-outs), never how the cause is found. After the change, rebuild
target.zip and re-judge once.

**FIX_NOW (solution, with the re-cut):**
1. **Bands, for rebuilds admitted at |z| up to 3.7.** Each band below is widened to take an admitted rebuild. The call
   is unchanged in every case.
   - CC1 Pennar: about **1,045 to 1,169** (floor 1 gives 1,047).
   - CC2 Stowick: about **38,798 to 39,330** (the pooled-jobs variant gives 39,326; the 2025 fit gives 39,278).
   - CC2 Colby Vale: about **26,725 to 27,072** (the pooled-jobs variant gives 26,731).
   - SQ2: about **18,640 to 20,241** (floor 1 with the 2023 fit gives 18,647).
   - SQ1e Pennar: about **49,849 to 50,650** (floor 1 with the 2025 fit gives 50,645).
   - Or refute those two variants by figures from the files.
   - The admission line is itself a constant no file holds. If it is set at 5.6, trimming puts Stowick at 38,725, and
     the bottom of the Stowick band would need about 38,700.
2. Step 2: Thirlmoss **0.25**.
3. Step 2: say where the 0.01 floor goes (once on the observed table, or on each record's table at every M-step).
   Restate the cleared counts and SQ2 from that fit: 19,862 and 19,840 respectively, against 19,855 now.
4. Step 4: define "overran" and restate 0.36 against 0.09 (on paid over ten hours the files give 0.355 against 0.152).
5. Step 7:
   - Restate the keyed-days overstatement (4.21 to 6.16 per cent on the blocks' own spec) or name its spec.
   - Define the standard error that admits and refuses rebuilds, and "the same each depot alone".
   - Say "days at or above the ninetieth percentile of jobs per site visit" in place of "the tenth".
6. Final Recommendation: "the technicians' close codes" should read "the close codes".
