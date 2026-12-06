# Determinism check, task31 (determinism mode, pass 1)

In-house replay of the Holistic Audit v4 Step 0, Part A and Part B, with Gates A to E of the house supplement, 2026-12-06.
Cut seen: prompt.txt 64d75b721d3e6cba457341d32aa631f5, target.zip d71bc7d9fd61d8f5cf1ffd885cc6b3c2, submission.md
bdaea1067dd5f23c2b2111b43d1b4d87 (15 input files; tags left out). No runs yet.

## Verdict

- **Verdict:** DETERMINISTIC.
- **Disposition:** FIX_NOW. The edits are to the answer blocks only. Every call reproduces. Every rival that moves a call is ruled out by a figure computed from the shipped files. Four sentences in the Step-by-Step need repair: one boundary I had to guess, one robustness claim that is false as worded, and two rival figures that cannot be rebuilt or carry no refusal.

## The audit's own lines

- **Step 0:** the golden is present, and the inputs belong to the task. The six carriers, their codes, the contract (FS-TR-2025), RP-03, the draft award and every file the blocks name are all in the pack.
- **correctness:** correct. The recommendation reproduces: renew TAN and MSC, improvement notice for CLV and BTT, re-tender RCZ and GDP.
- **figures_checked** (mine against the author's):

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Delivered consignments, conforming counts (150,000; by carrier and lane) | identical | as stated | yes |
| Naive on-time shares, CLV / MSC (confirmation, check-in, earlier stamp) | 63.28/71.82, 76.17/72.88, 82.84/86.07 | same | yes |
| CC1, CLV on time at gate | 89.56 (2-min grid, cells edged at slot end; 89.60 at 1 min) | 89.51 (89.33 to 89.89) | within band, not at rounding (0.05) |
| CC2, MSC on time at gate | 93.31 (93.30 at 1 min) | 93.33 (93.13 to 93.62) | yes |
| Other on-time shares, TAN / RCZ / BTT / GDP | 96.44 / 89.53 / 93.42 / 85.63 | 96.43 / 89.57 / 93.45 / 85.71 | TAN, RCZ and BTT yes; GDP 0.08 apart, not at rounding (not graded) |
| Cross-dock loss per 1,000 consigned, TAN / CLV / RCZ / MSC / BTT / GDP | 7.211 / 4.757 / 9.851 / 6.169 / 7.842 / 7.632 | identical (CC3 9.851, CC4 7.842) | yes, exact |
| Direct door rates per 1,000 | 1.499 / 2.406 / 1.799 / 2.392 / 2.198 / 2.605 | identical | yes |
| Counting-branch null: mean absolute coefficient; Wald with no stock term | 0.22; 285.9 | 0.22; 285.9 | yes |
| Charge, TAN | 2.004 (1-min) / 2.002 (2-min) | 2.003 | yes |
| Charge, CLV | 3.188 / 3.197 | 3.206 (3.035 to 3.321) | within band, not at rounding (0.01 to 0.02 apart), likely the blocks' 6 by 6 kernel classing against my row-by-row residuals |
| Charge, RCZ | 4.061 / 4.060 | 4.053 | yes |
| Charge, MSC | 2.210 / 2.207 | 2.205 | yes |
| Charge, BTT | 2.894 | 2.889 | yes |
| Charge, GDP | 4.395 / 4.405 | 4.390 | yes |
| 2026 carriage by carrier and lane | equals the award sheet's 2026 column to the cent | n/a | yes |
| Hurried routes: earlier stamp with fitted loss (CLV, MSC) | 4.551, 3.683 | 4.551, 3.683 | yes |
| Hurried routes: both steps hurried (CLV, RCZ, MSC, BTT) | 4.195, 2.908, 3.487, 2.109 | 4.195, 2.908, 3.487, 2.110 | yes |
| Hurried routes: earlier stamp less mean residual (MSC on time; MSC charge) | 91.29; 2.631 | 91.29; 2.631 | yes |
| Two-stamp check, golden: S1 predicted against observed | 13.138 against 13.113 (total miss 0.10) | 13.143 against 13.113 (total miss 0.232) | yes |
| Within-cell CV of the gap's two sides | 1.024 / 0.996 | 1.020 / 0.996 | yes |
| Loss refusals: "slopes by branch, categories stacked"; "slopes common to a category" | 27.4; 45.4 (levels by branch and category) | 27.4; 45.4 | yes |
| Counted-stock slope at the counting branches | 4.38 per 1,000, t 19.2 (branch-clustered) | 4.38, t 39.2 | the slope agrees; the t does not (incidental) |
| Two-way regression of the gap (CLV 3.873, RCZ 3.035, MSC 3.154, BTT 2.272) | not reproducible: the normalisation is unstated (see mismatches) | as stated | not computed as written |
| "Moving the fitted delays or loss rates by a fifth either way moves none" | false when both delays are shortened together (MSC 2.510) | as stated | **disagree** |

- **mismatches:**
  1. *Step 10's robustness claim.* Each delay moved alone by a fifth holds every call: driver delay ×0.8 gives MSC 2.333; desk delay ×0.8 gives MSC 2.415. The loss rates ×0.8 and ×1.2 also hold every call. But shortening both delays by a fifth together files MSC at **2.510**, an improvement notice. This is an author error in wording, not a fork. The delays' real spread is about 1 per cent: fitted on even days or on odd days, MSC is 2.192 or 2.222.
  2. *Step 4's grid boundary is unstated.* "The mass at or before the slot end" on a 2-minute grid depends on where the cells sit. With a grid node at the slot end that is counted on time, CLV is 90.27 and MSC 93.77, both outside the CC1 and CC2 bands; the charges stay in band and no call moves. This is a discretisation artefact: as the grid shrinks the node-at-zero values converge on the edged-grid values (CLV 90.27, 89.89 and 89.73 at 2, 1 and 0.5 minutes, against 89.56 to 89.60 edged; MSC 93.77, 93.56 and 93.38, against 93.28 to 93.31). Still, it is a boundary I had to guess (house rule 5).
  3. *Step 5 and the closing paragraph's two-way regression.* The regression of the gap on driver and desk fixes the delays only up to a common constant, and the blocks never say how they set it, so CLV 3.873 RT, RCZ 3.035, MSC 3.154, BTT 2.272 and the 8.01 miss cannot be rebuilt from the blocks. I swept the constant. Every setting is refuted (Evidence, row 6), but the refusal the blocks give, a miss on the two-stamp statistics, does not hold at every setting: set to match the share of earlier stamps after the slot end, the reading passes S1 to S3 and is refused only by the earlier stamp's histogram.
  4. *The mean-residual shift has no refusal.* The closing paragraph says it flips MSC (2.631, confirmed) but gives no figure that rules it out. My refutations are in the Evidence section (row 4).
  5. *Refusal statistics differ in the counting.* Every refusal reproduces in direction, but my counts of cells and bins give other figures. Desk cells pooled to lane type and clerks: mine 2ΔLL 14,542 on 583 cells (1 per cent point 665); blocks 15,613 on 997. Shrinkage to 60 gaps: mine 1,266; blocks 1,382 against 1,103. Two-normal lateness: mine histogram χ² 435 on 219 df (point 271); blocks 288 on 188 (point 236). These are incidental and need no fix unless the author wants the numbers to rebuild exactly.
- **decision_reproduces:** yes, all six calls.
- **determinism:** pinned.
- **unpinned_forks:** none that move a call. Every call-moving rival is listed in the Evidence section with the figure that refutes it. One recorded note: the prompt says "per 1,000 delivered", while contract Schedule 4.2 and the blocks say "consigned". On delivered units (advised less lost), RCZ is 9.949 and BTT 7.904 per 1,000, inside the CC3 and CC4 bands, with the same call.
- **giveaway file:** none. `draft_award_2027.xlsx` holds only planned carriage, the invoices hold only carriage and fuel, and the fuel index and vehicle inspections are unused distractors.

## Gates A to E (house supplement)

- **Gate A:** passes. Grain is honoured: receipts are by branch, category, cycle and carrier, and counts by branch, category and cycle, with 26 cycles for all 2,400 cells. Attribution checks: the door rates and the claims figures belong to the carriers and lanes the blocks name, and the 2026 carriage equals the award sheet to the cent. Nothing is overclaimed except mismatch 1.
- **Gate B:** passes. The contract fixes every deciding rule. Clause 14.1 sets the window, the lane-by-lane calculation and the planned-carriage weights. Clause 14.2 sets the lines, inclusive and unrounded. Clause 14.3 makes arrival the gate and requires a reasonable estimate from both parties' records. Schedule 3.1 to 3.4 sets late, early, the slot in force, the 20 per cent credit on carriage and the share counted by consignment. Schedule 4.1 to 4.3 sets the loss definition, the per-1,000-consigned basis and the three-times credit pro rata to units. RP-03 2.1, 3.1 to 3.3 and 5.1 to 5.3 set the receiving modes, both stamps trailing arrival, and the count write-off and its cycle. "Renew", "improvement notice" and "re-tender" all appear in clause 14.2.
- **Gate C:** passes. The nearest margins are CLV at 0.29 to 0.31 under 3.5, MSC at 0.29 to 0.30 under 2.5 and BTT at 0.39 over 2.5. Every surviving rigorous variant stays on the golden side, and the delays' and loss rates' own spreads are far smaller than the margins.
- **Gate D:** passes. The rival readings that split the answer are estimators (which stamp, the mean shift, the deconvolution; the door rate, the claims, the stock-count regression) and are separated by the data, not by a word.
- **Gate E:** passes, with the "delivered" against "consigned" note above. The prompt fixes the call (the lines), the basis (the 2027 draft award) and the windows ("2026 records").

## Evidence: the fork list run

Each row gives the figure, then MSC, CLV, RCZ and BTT charges, then whether the calls match the golden, then the ruling. The arrival rows use the golden loss fit, and the loss rows use the golden late shares.

| # | Fork | Answer | Calls | Ruling |
|---|---|---|---|---|
| 1 | Arrival = handheld confirmation | CLV 8.394, MSC 6.360 | 3 wrong | refused by RP-03 3.1 and clause 14.3. Predicted S1 27.9 against 13.1 observed (z 38), S3 −5.9 against −1.6 |
| 2 | Arrival = check-in | CLV 5.883, MSC 6.564, BTT 5.218 | 4 wrong | refused by RP-03 3.2. S2 (clerk gap) −9.9 against −1.7 (z −40) |
| 3 | Arrival = earlier stamp | CLV 4.551 RT, MSC 3.683 RT | 2 wrong | refused: the "arrival" shows a desk-staffing gap of −1.68 points, z −8.1. Paired S1 miss −5.04, z −20.7 |
| 4 | Earlier stamp less mean residual (one-step repair) | MSC on time 91.29, charge 2.631 IN | MSC wrong | refused on three counts. First, the same correction gives different arrival shares depending on the stamp it starts from: MSC 91.29 from the earlier stamp, 87.78 from the check-in, 85.38 from the confirmation, against 93.31, 93.43 and 92.79 by deconvolution. Second, the earlier stamp's histogram gives χ² 530 on 277 df (1 per cent point 335; golden 40 on 273). Third, the paired S1 miss is −0.77 points, z −14.9 (S2 z 3.7, S3 z 3.4), with branch-clustered SE on obs − predicted. **The simple test alone does not refuse it**: the clerk-staffing gap of its own "arrival" is −0.34, t −2.0, and the handheld gap t −1.7. A platform auditor who runs only that test will find it standing, which is why Fix 3 matters |
| 5 | Delay model row by row, flat prior on arrival | CLV 3.619 RT, MSC 2.856 IN | 2 wrong | refused: its "arrival" shows a staffing gap of −0.72, z −4.5 |
| 6 | Two-way gap regression of the gap on driver and desk; the constant swept | constant at fastest desk cell 0, mean of shifted stamps: RCZ 3.476 IN. Constant set so predicted S1 equals observed (c = −3.36): CLV 3.635 RT, MSC 2.745 IN | 1 to 2 wrong | refused at every setting. Away from the S1-matched constant it misses S1 (z 17.5 at fastest-cell 0). At the S1-matched constant it passes S1, S2 and S3 (z 0.0, 0.9, 0.3) but fails the earlier stamp's histogram, χ² 7,354 on 282 df (point 340; golden 40 on 273). The refusal that holds at every constant: with one constant, the shifted check-in and the shifted confirmation still disagree by 23.8 minutes (SD) per consignment, and give CLV 88.40 against 83.50 and MSC 89.73 against 87.41 on time, so fixed shifts do not remove the delays. Check-in-shifted, S1-matched: MSC 2.904 IN, refused on S2 (z 9.6) and the histogram (χ² 10,588 on 293) |
| 7 | Deconvolve the check-in alone, Exp(desk mean) | CLV 89.64 / MSC 93.43; 3.175 / 2.170 | same | rival on the golden side |
| 8 | Deconvolve the confirmation alone (at-once share plus driver mean) | CLV 89.48 / MSC 92.79; 3.175 / 2.271 | same | rival on the golden side |
| 9 | Residual not conditioned on the gap's sign | CLV 3.226, MSC 2.226 | same | rival on the golden side |
| 10 | Driver cells: carrier by generation, or generations together | 3.181 / 2.196; 3.197 / 2.203 | same | rival on the golden side |
| 11 | Desk cells: lane by clerks / branch only / shrunk to 60 gaps | CLV ot 90.45 / 89.71 / 90.00; CLV 3.013 / 3.168 / 3.107 | same | lane by clerks leaves the CC1 band and the CLV charge band; it is refused by the gap's likelihood (2ΔLL 14,542 on 583 cells, 1 per cent point 665). Branch-only is refused at 5,836. The shrunk version leaves the CC1 band; an in-sample likelihood cannot refuse partial pooling, so I tested it out of sample: desk means fitted on even days and scored on odd days' gaps, and the reverse. Held-out log-likelihood: unshrunk −341,379; shrunk to 30, 60 and 120 gaps −341,581, −342,133 and −343,018. Shrinkage loses out of sample, so it is refused |
| 12 | Desk at-once share instead of driver at-once | n/a | n/a | refused. It needs P(G>0) of at least μd/(μd+μk), but BTT shows 0.096 against about 0.43. Only 187 exact-zero gaps are on file, against about 42 expected under a continuous model |
| 13 | Delay form other than exponential | within-cell CV 1.024 / 0.996 | n/a | the exponential is supported |
| 14 | Thin-cell floors doubled / removed | 3.182 / 2.205; 3.199 / 2.209 | same | rival on the golden side |
| 15 | Delays fitted on even days / odd days | MSC 2.192 / 2.222; CLV 3.186 / 3.190 | same | the delays' own spread |
| 16 | Lateness one normal / two-normal mixture | CLV ot 88.12 / MSC ot 93.71; calls same | same | each leaves a CC band, and both are refused by the earlier stamp's histogram: one normal χ² 17,616 on 202 df (point 252); the mixture 435 on 219 (point 271); the golden 40 on 273 |
| 17 | EM grid and iterations: 0.5, 1 or 2 min; 45 or 2,000 iterations | CLV 89.56 to 89.60, MSC 93.28 to 93.31 when cells are edged at slot end | same | a node at slot end gives 90.27 / 93.77 at 2 min (mismatch 2) |
| 18 | Delays ×0.8 or ×1.2 (each alone, both together, at-once share ±20%) | both ×0.8: MSC 2.510 | MSC wrong only when both are shortened by a fifth | the delays' spread is about 1 per cent (row 15). Mismatch 1 |
| 19 | Loss = door rate carried over / claims | RCZ 2.638 / 2.700 IN; BTT 1.966 / 1.887 RN | 2 wrong | refused by Schedule 4.1 (whether or not booked or claimed) and RP-03 2.1. The cross-dock branches book 0 shortages |
| 20 | Loss with no stock term / book stock / counted stock only / levels only | 10.93 / 9.74 / 14.39 / 18.69 per 1,000 RCZ | book stock same; stock-only flips CLV; levels-only flips 4 | book stock passes (counting Wald 9.9). The others are refused at the counting branches: 285.9 / 467.4 / 1,322.6 against 16.8 |
| 21 | Slopes common to a category / pooled, no branch structure | CLV 3.688 RT; CLV 3.682 RT, MSC 2.52 IN | flip | refused at the counting branches: 54.0 (45.4 with branch-by-category levels) and 39.6 against 16.8 |
| 22 | Slopes by branch (one level, or category levels) | RCZ 9.80 / 9.99 | same | rival on the golden side (8.0 passes; 27.4 is refused) |
| 23 | Strongest rival on loss: two-way FE adding count-cycle effects; WLS by sales; carrier by category, advised-weighted; each carrier alone | RCZ 9.85 / 9.85 / 9.89 / 10.90; all calls same | same | rival on the golden side |
| 24 | Excess count loss per unit sold over the counting branches (by share / by regression) | RCZ 13.50 / 14.23; CLV 4.007 / 3.973 RT, MSC 2.598 / 2.622 IN | 2 wrong | refused: no stock term. At the counting branches the counted stock carries 4.38 per 1,000 after sales (t 19.2), and a sales-only shrink baseline fails the counting null (285.9) |
| 25 | Per 1,000 delivered rather than consigned | RCZ 9.949, BTT 7.904 | same | inside the bands |
| 26 | Late credit on the count of late consignments rather than carriage | CLV 3.167, MSC 2.212 | same | rival on the golden side. Also pinned by Schedule 3.3 |
| 27 | Weights: 2026 carriage / equal lane types | MSC 2.317 / 2.690 IN | equal weights flip MSC | 2026 weights give the same call. Equal weights are refused by clause 14.1 (weighted by the planned carriage) |
| 28 | Hygiene: re-sent events, GDP's UTC platform, renumbered branches, re-bookings, cancelled and refused consignments, branch renumbering in the roster | counts reproduce exactly | n/a | each is pinned by the register, `branches.csv` or contract Schedule 3.2. No delivered booking was re-made on its delivery day, and every confirmed booking is the latest booked for its consignment (150,000 of 150,000) |
| 29 | Lines: at or over, rounding first | nearest rate is 0.29 from a line | same | pinned by clause 14.2 |

**The strongest rival is run.** On arrival, the most rigorous standard alternatives deconvolve the check-in alone or the confirmation alone (rows 7 and 8). On loss, they are two-way fixed effects with cycle effects and the category-specific carriers (row 23). All of them land on the golden's call.

**Constants no file holds** are each varied: the thin-cell floors (25, 12 and 40, row 14), the EM grid and iterations (row 17), the 1 per cent refusal level and the exponential form (row 13). None moves a call.

## Fix (solution only; nothing the solvers see)

1. **Step 4:** add "the grid's cells end at the slot end, so a consignment counts as on time only on mass in cells wholly at or before it". Alternatively, widen CC1 to 89.33 to 90.30 and CC2 to 93.13 to 93.80; the sentence is better.
2. **Step 10:** replace "moving the fitted delays or the loss rates by a fifth either way moves none" with "moving either fitted delay alone, or the loss rates, by a fifth either way moves no call (shortening both delays together by a fifth puts Meseta Carga at 2.51); the delays fitted on even and on odd days differ by about 1 per cent".
3. **Closing paragraph:** after the mean-residual sentence, add its refusal. "The same correction lands Meseta Carga at 91.29 from the earlier stamp, 87.78 from the check-in and 85.38 from the confirmation, where the recovered distribution gives 93.31, 93.43 and 92.79; a share estimate that depends on which stamp it starts from has not removed the delays."
4. **Step 5 and the closing paragraph's two-way regression:** state how the constant is set (which cell or stamp is taken as zero delay and how the arrival is read from the two shifted stamps), so CLV 3.873 and the 8.01 miss rebuild; otherwise drop those figures. Also add the refusal that holds at every constant: "whatever constant is set, the two shifted stamps still disagree by about 24 minutes a consignment and file Cargas Levantia at 88.4 and 83.5 per cent on time, and where the constant matches the share of earlier stamps after the slot end the earlier stamp's histogram refuses it (χ² 7,354 on 282 bins against 340)".
5. Optional: give the t of the counted-stock slope on branch-clustered errors (19.2), or state the basis of 39.2.

Workspace: /var/folders/qv/38k71jrj1wv74w7mcj2_h6kr0000gn/T/holistic-task31-determinism-a7pny02w (scripts in `work/`).
