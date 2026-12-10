# task34 determinism check, pass 4 (re-judge after the core repair)

In-house replay of the platform's Holistic Audit v6, determinism mode (Step 0, Part A, Part B), 2026-12-10.
Workspace `/tmp/holistic-task34-determinism-rxsw4dh4`; md5 from its manifest: prompt.txt 941e6c60e7fd385ae0b0493526695512,
target.zip 9af202ba9f1b6f2dda1fa21fb6cb36ac, submission.md fdf1a4f9e54bbd84ff9b4968eaea4e9a. No runs yet. I read only
the workspace (the prompt, the eleven input files, the answer fields) and Gates A to E. Every figure below comes from
my own code on the pack: a Poisson hazard on loan-month cells (book, grade, 3-month age bin, calendar year, plus share
times the index's log move), fitted outside both floods, then each loan performing at 31 December 2026 carried through
2027 with a flat 1.1 per cent monthly early-repayment hazard (the record's rate in every year, 1.09 to 1.12) and
maturity ending exposure.

## Verdict: DETERMINISTIC. Disposition: FIX_NOW (answer-block edits only)

Both pass-3 send-backs are closed by the pack.

1. **The Northern district's 2027 fade is identified.** Every fitted decay form stays under the 3.98 line. The
   likelihood fit with a free floor puts the floor at 0.00 from every peak month 17 to 36 (0.07 from month 27), and
   no fitted form gets above 3.61. Holding a level does cross in some windows (holding all of 2026 gives 4.09). But
   the record refutes holding: 2026's slope has LR 8.85, p 0.003, and the back-test a year earlier shows holds
   overshot. Details in the ND row below.
2. **Online personal's own age curve does not cross.** Its own tilt, power, bands and quadratic give 3.58 to 3.89.
   None is significant (p 0.21 to 0.63), and all sit above its 3.20 line.

No defensible form crosses a line. Several graded bands and two block sentences need repair (see Fix).

## Step 0
Answer present, with computed values. The inputs belong to the task: the six books, CRP-07, the branch list, the
declarations and the TWI series all match the prompt and the blocks.

## Part A: the deciding figures, derived then compared

| Figure | Mine | Blocks | Agree |
|---|---|---|---|
| Ledger rows / re-run rows / re-runs differing on default | 6,855,817 / 14,223 / 0 | same | yes |
| Renumbered loans (no chains, no month overlaps) | 2,403 | 2,403 | yes |
| Performing 31 Dec 2026: loans, NZD m | 96,420, 1,383.57 | 96,420, 1,383.6 | yes |
| At-risk loan-months from Jan 2019, defaults | 6,743,613, 19,782 | same | yes |
| Lines (1.5 x balance-weighted approval) ED/ND/TB/AS/GR/OP | 4.141/3.984/4.321/2.821/4.255/3.196 | 4.14/3.98/4.32/2.82/4.26/3.20 | yes |
| ND O/E months 0-2 / 18-20 / 45-47; 0-10 / 11-22; ED 0-10 | 1.82/3.32/1.33; 1.84/2.69; 1.69 | same | yes |
| ED scale, hazard multiple in 2027 | 0.804, 1.63 to 3.06 | same | yes |
| ND WLS decay half-life; LR against a 0.30 floor from 18 | 8.50; 12.75 | 8.5; 12.7 | yes |
| 2026 ND quarters; slope | 1.55, 1.52, 1.31, 1.33; LR 8.85, p 0.0029 | 1.55 to 1.33, p 0.003 | yes |
| **ED 2027** | 5.407 | 5.42 | yes (within 0.3%, my flat prepayment) |
| **ND 2027** | 3.348 | 3.35 | yes |
| Shares AS / TB | 0.158 / 0.008 | same | yes |
| TWI Feb-Sep 2026, Dec | +15.93%, 80.33 | 15.9%, 80.33 | yes |
| Dollar coefficient (18 to 6) | 8.72 | 8.72 | yes |
| 2022 importer/exporter: observed, book fit, share fit (loan level) | 2.924, 1.046, 2.987 | same | yes |
| Window likelihoods | (18,6) 0, (18,5) -0.83, next (19,5) -2.31, worst (12,0) -59.78 | 2.3 to 59.8 | yes |
| **TB / AS 2027** | 3.858 / 3.314 | 3.86 / 3.32 | yes |
| Quick reads: TB/AS one sensitivity | 3.293 / 2.245 | 3.30 / 2.25 | yes |
| Quick reads: ED/ND level; ND 2026 hold | 3.922 / 5.893; 4.092 | 3.93 / 5.90; 4.10 | yes |
| Age curve peak | 2.22x at 15-17 months | same | yes |
| **GR / OP 2027** | 3.219 / 3.655 | 3.22 / 3.65 | yes |
| Own 2026 rate, Dec 2025 balance: GR / OP | 2.815 / 3.374 | 2.82 / 3.37 | figures yes; **"under its line of 3.20" is false** |
| OP own age tilt LR p | 0.63 (linear in age), 0.54 (log age) | 0.66 | **does not reproduce** |

Internal consistency: the call follows from the figures. Combine 2's four alternative sets reproduce: own 2026 rates
give ND 4.19 > 3.97 and OP 3.37 > 3.23, so the set is {ND, OP}. That contradicts step 3.2's "under its line".

## Part B: determinism

**Committed answer.** Move ED (5.41 vs 4.14), AS (3.31 vs 2.82) and OP (3.66 vs 3.20). Keep ND (3.35 vs 3.98),
TB (3.86 vs 4.32) and GR (3.22 vs 4.26).

**Fork list (run in code).** No row flips a call unless the row says so and gives the refuting figure.

| # | Fork | Figures (2027, %) | Leaves a band? | Call |
|---|---|---|---|---|
| 1 | Population, window, default, performing | pinned by CRP-07 3.1, 3.2, 3.4; no cures in the ledger | no | same |
| 2 | Re-run rows: first or last | never differ on default (0 of 14,223) | no | same |
| 3 | Renumbered loans: age from the first or the new number | not computed; CRP-07 3.5 pins "the same loan" | n/a | pinned |
| 4 | Hazard weighted by count or by balance | ED 5.53, ND 3.42 (half-life 10.2), base TB 3.71, AS 3.29, GR 3.23, OP 3.56 | **TB 3.71 < 3.74** | same |
| 5 | Age bins 2/3/4/6 months | OP 3.52-3.67, GR 3.06-3.25, ND/ED base +-0.01 | no | same |
| 6 | Calendar effect: 2026 held, or the mean of 2025-26 | ND base -1.4%; OP 3.60; GR 3.17 | no | same |
| 7 | Age curve from consumer books only | OP 3.67, GR 3.25 | no | same |
| 8 | Dollar window, 143 windows (12..24 by 0..12 back) | within dll 2.5: AS 3.14-3.31, TB 3.71-3.86; AS first under 2.82 at dll -10.5; worst (12,0) AS 2.35 at -59.8; TB max 4.05 | **AS 3.149/3.138 < 3.17, TB 3.72/3.71 < 3.74 at (19,5)/(20,5), dll -2.31/-2.43** | same within dll 10 |
| 9 | Share over 4 / 8 / all quarters | AS 3.31/3.34/3.35, TB 3.86/3.88/3.88 | no | same |
| 10 | One dollar sensitivity per book | AS 2.25, TB 3.29 | yes | **AS flips; refuted** by 2022: observed 2.924 against 1.046 (book) and 2.987 (share) |
| 11 | ND decay forms | WLS (smooth 1/3/5, from 18/24) 3.22-3.40; Poisson ML exponential from 17-36 3.32-3.44; free floor (c = 0.00, 0.07 at 27) 3.34-3.44; power collapses to exponential; floored 2026 line 3.06, quarterly line 3.15-3.18; **log-link decay 3.55-3.61** from 17-20 (dll -3.0 to -3.4 at equal parameters); floor fixed at 0.30: 3.76-3.95 (refused LR 12.75 from 18, 5.26 from 24) | **log-link 3.61 > 3.55** | same |
| 12 | ND holds (count / balance) | last 1, 3, 6, 9, 12 months: 3.79/3.83/3.80/3.98/4.09; balance-weighted last 3, 6, 9 months: 3.95/4.04/4.15; balance-weighted 2026 hold 4.26 | yes | **straddles; refuted**: 2026 falls every quarter (LR 8.85, p 0.003, balance 1.69 to 1.45); back-test: holding 2025 predicted 2026 O/E 2.23, holding 2025-Q4 1.79, decay fitted on months 18-35 1.54, observed 1.43 |
| 13 | ND gamma impulse shape from month 0 | 3.81 | yes | same; refuted: predicts 2026 O/E 1.64 against 1.43, dll -12.9 on the 2026 months |
| 14 | ED profile: smooth 1/3/5, scaling ratio or LS, from month 0 or 3 | 5.30-5.65; unscaled 6.13 | no | same |
| 15 | ED from its own months (decay from the month-3 peak) | 2.74 | yes | **flips; refuted**: on ED months 0-10 the scaled Northern profile beats it, ll 1057.28 vs 1052.03 with one parameter fewer, and the Northern record dips at months 6-11 before its surge. ED level read 3.92 is refuted by Northern months 11-22 (2.69) against 0-10 (1.84) |
| 16 | OP own age forms on the curve | linear tilt 3.58 (p 0.63), log-age power 3.59 (p 0.54), 12-month bands 3.58 (p 0.43), **6-month bands 3.80** (p 0.21), quadratic 3.89 (p 0.44) | **3.80, 3.89 > 3.76** | same (all over 3.20) |
| 17 | GR own age forms | 3.26-3.89 (12-month bands 3.886) | 3.886 at the 3.88 edge | same (all under 4.26) |
| 18 | Maturity month, prepayment rate | my conventions reproduce within 0.3% | no | same |

**Strongest rival.** A Poisson-likelihood decay with a free floor for ND (3.44). The scaled Northern profile carried
to ED under balance weighting (5.53). The window chosen by likelihood with shares over all quarters (AS 3.35, TB 3.88).
All give the same three books.

**Population as named.** The prompt's "loans still performing at that date" is exactly the 96,420 priced.

**Prompt-instruction replay.**
- Balance weighting: followed.
- "Hold interest rates, the exchange rate and prices": TWI held at 80.33 and the 2026 calendar effect held. Followed.
- "As close to what 2027 will bring as the record honestly supports": this is the business-words selection rule that
  licenses the likelihood choices in rows 8, 11, 13 and 15. Followed.

No departure.

**Margins.**
- ND: 3.35 against 3.98. Defensible fitted forms run 3.06 to 3.61 (spread 0.55). The gap of 0.63 is under twice the
  spread, so the margin is **thin** (a note). The only knife-edge sits in the refuted hold family: holding the last
  nine months gives 3.983 against a 3.984 line.
- OP: 3.65 against 3.20, variants 3.52 to 3.89. Thin (0.32 against a 0.37 spread).
- AS: 3.31 against 2.82. The nearest window inside dll 10 gives 2.86.
- TB: 4.05 at most, against 4.32.
- ED: 5.10 at least, against 4.14.
- GR: 3.89 at most, against 4.26.

**Seeds.** No random step. **Data anomalies.** Duplicates, the two date formats, one-letter statuses, renumbering and
the branch recode are all resolved by the data or CRP-07 (3.5, 2.1). **Giveaways.** None.

## Audit lines
- correctness: correct. Every deciding figure reproduces within 0.3%, except two block sentences (step 3.2's line
  claim; the OP tilt p).
- figures_checked: 40 or more, listed above.
- mismatches:
  - step 3.2 "Online personal 3.37, under its line of 3.20": 3.37 is over the line.
  - step 3.3 tilt p 0.66: I get 0.63 (linear) or 0.54 (log age).
  - route 4's "Online personal 3.52 to 3.67" fails for six-month own bands (3.80).
  - Route 3 and the AS and TB bands do not admit windows (19,5) and (20,5) at dll 2.3 to 2.4 (AS 3.14 to 3.15, TB
    3.71 to 3.72). They also do not admit balance weighting (TB 3.71).
- decision_reproduces: yes.
- determinism: pinned.
- unpinned_forks: none.
  - Refuted crossings: ND holds (4.04 to 4.26) by the 2026 slope and the back-test; AS one-sensitivity (2.25) by
    2022; ED own-decay (2.74) by likelihood; ND gamma (3.81, no cross) by the 2026 overshoot.
- giveaways: none.

## Fix (where: solution; no prompt or pack change)

FIX_NOW findings, each with the figure that shows it:

1. **Step 3.2.** The sentence "Online personal 3.37, under its line of 3.20" is false (3.374 against 3.196). Rewrite it
   as "over its line of 3.20". This item is for the build gates, not priced here: on the pack as cut, step 3's
   shortcut does not move the Online personal call, and Green stays on both routes (2.82 and 3.22 against 4.26). So
   step 3's hurried route changes no call. The architect should hear this before the runs.
2. **Step 3.3.** "Likelihood-ratio p 0.66" does not reproduce. Name the tilt's form, or quote 0.63 (linear in age).
3. **ND band, upper edge.** Widen 3.55 to 3.62 to admit the log-link decay from peaks 17-20 (3.55-3.61). Or name it
   in the blocks as refused by its fit (dll 3.0 to 3.4 at equal parameters). Either way the hurried 4.10 and 5.90
   stay excluded.
4. **OP band and route 4.** Widen 3.76 to 3.81 and route 4's OP range to 3.52-3.80 (six-month own bands give 3.80).
   Or state the band widths used and that own forms are refused as not significant. Green's upper edge goes 3.88 to
   3.89 (12-month bands 3.886).
5. **Step 2.4 and route 3.** Name the 22 windows and the admission rule (1.92 in log-likelihood reads as the 5 per
   cent chi-square). Then either keep the bands and say (19,5) and (20,5) are refused by that rule, or widen AS to
   3.13-3.52 and TB to 3.70-4.01. The TB edge of 3.70 also admits balance-weighted hazards (TB 3.71).
6. **Already stated and reproducing:**
   - step 1.4's weighting by expected defaults (half-life 8.50);
   - step 2.4's admitted set (18 to 6 and 18 to 5) and the borrower-fit cell specification (8.72);
   - route 2 (3.06 to 3.55, the floored 2026 line at 3.06 against the 3.07 edge by rounding);
   - Combine 3's nearest approach (TB 4.01 among admitted forms; refused windows reach 4.05).

Not a fix, a note: the ND and OP margins are thin under the audit's test.
