# task30 determinism check, pass 2 (Holistic Audit v4, determinism mode: Step 0, Part A, Part B; house Gates A to E)

Run 2026-12-06 on the re-cut, before the platform's runs. Cut audited: prompt.txt 04e1ff06cfea963a1cec38af327c29be,
target.zip 8b4344e6c83aa1ddbc3803cee0b33386, submission.md 8ea6e4608f6d24ef59a9f6b9fa3a30a5 (md5s confirmed; 18 input
files; the four answer fields only, tags left out). Pass 1 (cut 177cb967 / f4bca9f7) is in git at 3da1883.

## Since pass 1

Pass 1 was NOT_DETERMINISTIC, SEND_BACK, on one fork. Agreement 1.2's clause "that a remote reset or a parameter
change clears" let a board-change controller fault leave the 85 per cent base. That moved Colby Vale across its line in
10 of 81 admitted rebuilds and took CC1 and SQ2 far out of band. Pass 1 also listed five bands and seven step lines.

A byte compare of the new unzip against the pass-1 unzip finds **one changed file, remote_desk_agreement_2026.pdf**,
and one changed line. 1.2 now reads: "A controller fault is a fault of a lift controller's processor, boards, software
or inputs." The other 17 files are byte-identical, so every figure of pass 1's fork list stands. All derived tables
were rebuilt from the new unzip and the golden chain re-run; it reproduces the same values.

| Item | Status |
|---|---|
| 1. Board fork | **Closed.** 1.2 names boards inside the definition, and 3.1 commits 85 per cent of "the call-outs on gateway-connected lifts that are controller faults". No sentence in any shipped document takes a board-change fault out of the base: I read all three PDFs, both workbooks and the code tables. Taking board-change faults out of the base now contradicts the definition. Pin quoted. |
| 2. Bands | **Hold.** All 154 admitted rebuilds land inside every graded band, including the five that fell outside in pass 1 (see the band table). The tightest headroom is CC1 Wexbourne low (+6, the 2025 cause fit at 982) and CC1 Pennar high (+9, the same fit at 1,167). No band takes the reading it rejects. |
| 3. Step lines | **All reproduce from the blocks' wording**, except that the standard error reads two ways (item 4). |
| 4. Refused cuts | **Outcomes reproduce. The blocks and I agree on every rebuild, admitted or refused.** The blocks' SE figures (176, 165, 189, 168, 176, 179) and every refusal z reproduce exactly, but only when "predicted paid hours" uses the depot's drive per site visit, not each day's recorded drive. The keyed-IPW figures (6.2, 6.6) cannot be rebuilt as worded; every IPW version I ran is refused at 13 SE or more. |

## Verdict

**DETERMINISTIC. Disposition: FIX_NOW** (two wordings in step 7; nothing solvers see).

- correctness: **correct.** Every graded figure, the call and every step-line figure reproduce, derived first.
- decision_reproduces: **yes**: Wexbourne, Pennar and Stowick are short.
- determinism: **pinned.** Across 154 admitted rebuilds, every one files the same three depots: Pennar runs +1.48 to
  +2.77 per cent over its cover and Colby Vale -2.16 to -0.98 under. Every rival that moves the call is refuted by a
  figure computed from the shipped files, or closed by a quoted sentence.
- unpinned_forks: none.
- giveaway file: none. The reworded 1.2 defines a term and states no figure or method.
- Review risk (not a fail): the margins are thin (Pennar about 950 h over, Colby Vale about 700 h under). The cause and
  hours refusals rest on likelihood tests and a paid-hours check, not on sentences a solver reads.

## Part A: figures_checked (re-derived on the re-cut)

| Figure | Mine | Blocks | Agree |
|---|---|---|---|
| lines / jobs / engineer-days / site visits / gateway call-outs | 432,701 / 430,387 / 112,176 / 297,404 / 85,667 | same | yes |
| latent controller shares, the blocks' floor (0.01 at every M-step on depot class counts, depot close-code cells and the pooled parts and event cells) | .3544 .3000 .2546 .3976 .2366 .2664 | .354 .300 .255 .398 .237 .266 | yes (Thirlmoss is now right) |
| cleared (H, CV, T, W, P, S) | 1,578.1 965.6 1,388.9 1,042.9 1,140.3 948.7 | 1,578 966 1,389 1,043 1,140 949 | yes |
| the floor's other placements: on each depot's parts and event tables before pooling; once on the observed table | 1,042.3 / 1,139.0 / 19,839; 1,043.2 / 1,140.8 / 19,862 | same | yes |
| SQ2 hours freed | 19,854.9 | 19,855 | yes |
| SQ1 2026 hours | 48,815 41,545 55,009 38,670 50,227 55,922 (floor at each M-step) | 48,812 41,543 55,006 38,669 50,224 55,920 | yes, within 3 h |
| CC2 Stowick / Colby Vale; time per site visit; hours per job; gaps | 39,093 / 26,910; unchanged from pass 1 | same | yes |
| step 4: days paid over 10 h, keyed share | 23,985 days; 0.355 against 0.152 | same | yes |
| step 7: days at or above the 90th percentile of jobs per site visit | 2.5; 15,046 days (13.4 per cent); 6.356 h; fit 0.9999; booked 1.254 | same | yes |
| step 7: keyed days, stacked fit by kind with no weights, carried to all days | 5.63 5.99 6.29 5.53 6.28 5.29 | same | yes (both readings of "that kind's site visits" give it) |
| step 7: SE per depot | 176 165 189 168 176 179 if predicted paid = visits x time per site visit (depot drive per visit) + jobs x hours; 166 148 181 143 164 159 if prediction uses each day's recorded drive | 176 165 189 168 176 179 | yes on the first reading; **the wording reads two ways** |
| step 7: refusal z | drop over 12 h 22.4; spread days only 14.8; drop over 14 h 6.1; Huber 5.7; trim 5.6; pooled 12.1; half pooling 6.1 (first reading) | same | yes |
| step 7: keyed IPW "with 30 per cent of the fleet's hours per job" (6.2); "each depot alone" (6.6) | not rebuildable: the weighting model is not stated. Six IPW specifications (logit on paid; on paid, paid squared, jobs, visits and drive; on no outcome; pooled or by depot) are refused at 13 SE or more. | 6.2; 6.6 | Refused either way; the figures are not reproduced |
| step 8 hurried readings; step 2 likelihood, AIC and BIC lines | unchanged from pass 1 | same | yes |

The Final Recommendation now reads "the close codes" (fixed). Internal consistency holds: the call follows from the
roster budget's "exceed", figures agree across blocks, and the arithmetic of cover, gaps and freed hours closes.

## Part B: determinism

**Committed call and deciding steps:** as in pass 1. The fitted controller share moves Pennar from -3.3 to +1.9 per
cent; the fitted day hours move Colby Vale from +10.2 to -1.6 per cent.

**Fork list.** The data are byte-identical, so pass 1's rows 1 to 26 stand with their figures and refutations: the cause
rules, the calibrations, gateway-raised-only and complete-case fits, class counts, table sharing, years, hygiene, hours
estimators, keyed days, booked hours, day filters, definitions and inputs. Row 0 is re-ruled, and the admission test is
re-run on the blocks' definition.

| # | Rival | On the re-cut | Status |
|---|---|---|---|
| 0 | board-change controller faults out of the 85 per cent base | as before: CC1 822 / 898, SQ2 15,645, Colby Vale -0.71 to +0.36 | **Pinned.** Agreement 1.2: "a fault of a lift controller's processor, **boards**, software or inputs"; 3.1 commits 85 per cent of all such call-outs. |
| 0c | new reading opened by "boards": a board other than the controller's | none in the pack. Every part classed "controller board" in parts_catalogue.csv has cause group "controller"; no door or drive board appears. | No fork. |
| 9, 10 | gateway-raised only; complete-case with phone call-outs scored | -0.02 and -0.59 per cent at Pennar | Refuted, unchanged: agreement 1.3 and 2.1 (the same text in the re-cut); the parts mix; 5,178.0 on 3 df; 56.4 and 85.2 on 6 df. |
| 15 | floor battery: blocks' placement; none; 0.5, 1 and 2 pooled; 0.5 and 1 on depot tables; once on the table; per depot before pooling | Pennar cleared 1,046.5 (depot tables, 1) to 1,140.8; freed 18,678 to 19,862 | Hold, all in band. |
| 16 | single-year cause fits 2023 alone, 2024 alone | Pennar cleared 1,260 and 991 (outside 1,021 to 1,176); call holds (+1.2, +2.7) | Not admitted (an older single year where later years exist), as in pass 1. The 2025 and 2024-to-2025 fits are admitted and inside. |
| 18, 19, 20, 22 | refused hours rebuilds | z as in the Part A table | Refused by the blocks' own test; my verdicts match the blocks' list rebuild for rebuild. |

**Admission test, rebuilt from the blocks' definition** (fewer than four SE at every depot, first reading):

| Rebuild | Max z | Status |
|---|---|---|
| golden | 0.2 | admitted (blocks and mine) |
| depot site-visit term with pooled job hours | 0.8 | admitted (blocks and mine) |
| 2023 fit | 2.7 | admitted (blocks and mine) |
| 2024 fit | 1.8 | admitted (blocks and mine) |
| 2025 fit | 2.9 | admitted (blocks and mine) |
| 2024 to 2025 fit | 1.6 | admitted (blocks and mine) |
| days over 16 h dropped | 1.1 | admitted (blocks and mine) |
| days under 2 h dropped | 0.3 | admitted (blocks and mine) |
| WLS 1/jobs | 0.0 | admitted (blocks and mine) |
| intercept per day | 0.0 | admitted (blocks and mine) |
| drive as a term | 0.2 | admitted (blocks and mine) |
| median regression | 8.8 to 10.6 | refused (not on the blocks' list) |

Under the second SE reading (each day's own drive) every admit and refuse decision is the same.

**Bands against the 154 admitted rebuilds** (14 cause fits x 11 hours fits):

| Figure | Band | Admitted range | Out |
|---|---|---|---|
| CC1 Wexbourne cleared | 976 to 1,088 | 982 to 1,055 | 0 |
| CC1 Pennar cleared | 1,021 to 1,176 | 1,047 to 1,167 | 0 |
| CC2 Stowick | 38,755 to 39,441 | 38,976 to 39,326 | 0 |
| CC2 Colby Vale | 26,660 to 27,088 | 26,731 to 26,970 | 0 |
| SQ1 Harnsea | 48,460 to 49,495 | 48,653 to 49,082 | 0 |
| SQ1 Colby Vale | 40,923 to 42,004 | 41,329 to 41,824 | 0 |
| SQ1 Thirlmoss | 54,661 to 55,484 | 54,796 to 55,347 | 0 |
| SQ1 Wexbourne | 38,275 to 39,145 | 38,555 to 38,929 | 0 |
| SQ1 Pennar | 49,812 to 50,812 | 50,008 to 50,646 | 0 |
| SQ1 Stowick | 55,304 to 56,465 | 55,621 to 56,280 | 0 |
| SQ2 freed | 18,278 to 20,379 | 18,640 to 20,025 | 0 |

The bands are still a check, for three reasons:
- **SQ1 bands stay on their own side of cover.** Colby Vale tops at 42,004 under 42,240; Pennar bottoms at 49,812 over
  49,280.
- **CC1 excludes every refuted cause reading.** Close code gives 382 / 2,079, any sign 890 / 2,447, plurality
  541 / 2,084, gateway-raised-only 1,209 / 1,486, missing-at-random 1,123 / 1,220, the board carve-out 822 / 898.
- **SQ2 excludes every refuted cause reading** (11,175 to 17,796, and 24,108 to 24,671).
- One caveat on SQ2: some refused hours rebuilds land inside it (drop over 12 h 19,357, STD only 19,470). Their
  refusal is carried by the call and by the SQ1 bands, not by SQ2.

## Fix (where: solution only; FIX_NOW)

1. **Step 7, the standard error.** Name the prediction: "predicted paid hours, each site visit at the depot's time per
   site visit (its drive per site visit included) and each job at its hours". With each day's recorded drive, the same
   words give 166, 148, 181, 143, 164, 159 hours and different z, though the same admit and refuse decisions.
2. **Step 7, the keyed IPW refusals.** Either state the weighting model behind "weighted for how days come to be keyed
   with 30 per cent of the fleet's hours per job" (6.2) and "each depot alone" (6.6), or replace the two figures with a
   specification a reader can rebuild. Every IPW version I ran is refused at 13 SE or more, so the refusal stands
   either way.
