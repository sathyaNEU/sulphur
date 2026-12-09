# task36 determinism check, pass 2 (re-judge after the fix pass)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B), 2026-12-09.
Workspace `/tmp/holistic-task36-determinism-cw4woa79`; prompt.txt a1bd86413d78f67cd3582576545cc657, target.zip
ba99d71380e5ff78fec7e57b369105cd (unchanged from pass 1), submission.md c2792a1fae77626d2b60df540ef38ee5. Scripts in
the workspace `work/` (ld.py, s1.py, s2.py, s3.py, cmb.py, vr1.py, vr4.py, x2.py, riv.py). No random step anywhere.
Isolation: the earlier report was not opened; the seven earlier items are checked against the fix list the build
handed over.

## Verdict

**DETERMINISTIC**, with block defects (SOLUTION_WRONG class: answer-block edits only).

## Disposition

**FIX_NOW.** No fork that moves the call is left without a pin in the prompt or the data. Three graded figures have a
defensible rival outside their bands (settled by widening the band), and four block claims do not reproduce as written.

## Audit lines

- **correctness:** the call reproduces. Programme: Tanyard 55.04, Ferrier Fields 23.55, Mossgate 23.42. Left out:
  Linnet Rise 17.33, Calder Mount 17.12, Ravel Court 17.41, Hobart Green 0.12.
- **figures_checked:** every graded figure and every working figure in the Step-by-Step was recomputed by my own code,
  derived from the text before I compared it. All of these reproduce to the stated precision:
  - **Population:** 3,775 of 4,720 homes. The register's void ends since 1 April 2021 and the voids file give the same
    945 homes. 133 superseded lodgements, 9,597 lodged readings.
  - **Step 1:** 2,088 pairs, mean absolute difference 5.04, 47.3 per cent of pairs differ by five or more,
    s2e 20.02. 679 pairs at 638 homes, 25.5 per cent read C the second time. Variances 14.03 of 34.05 and 12.07 of
    32.10, shares 0.412 and 0.376. Check figures 26.8 and 0.0. Results 28.39 and 39.57, and all five other estates.
    Quick read 35.23 and 43.05.
  - **Step 2:** 70,028.3 person-years and 4,985 ends. Results 38.41 and 18.57, and all five other estates. Quick read
    21.42 and 22.41. Age ratios 0.35, 2.57 and 3.88. Medians 77.5 and 54.5, and 61.5 per cent aged 75 or over.
  - **Step 3:** 6,550 jobs and 23 homes with no certificate. Results 4.29 and 1.97, and all five other estates.
  - **Combine:** every 2030 share. 127 homes fallen empty whose latest certificate reads below 69. Leave-one-out
    figures 22.5, 22.4 and 33.8. Pair-read effects 4.60, 2.06 and 5.03.
  - **Box:** wrong approach 1 at 33.07, 35.68, 20.4 and 22.9. The 2.6 SAP point threshold (Linnet Rise 20.01).
    Wrong approach 2 at Mossgate 18.96.
  - **Following the stated conventions as written:** the step 2 counting rule (at risk from the month after the start
    month to the end month, age from the birth year at mid-year, a missing start read as before 1950) gave 70,028 and
    4,985 at the first attempt. The 68.5 cut and the band's meaning give 28.39 and 39.57.
- **mismatches:** these figures do not reproduce:
  - **Combine 3:** the margin claim, "the nearest any variant comes is Ravel Court at 18.13". The three named
    pair-read effects give 18.26. When every measure the pairs identify takes its pair-read value (double glazing
    1.68, a boiler replacing a condensing one 0.08), Ravel Court is 18.74, 1.26 short of the line.
  - **Wrong approach 1, face value:** the claim that the programme becomes Tanyard, Linnet Rise, Ferrier Fields and
    Mossgate holds only if a home with no certificate counts as not below C. If it takes its group's mean, as step 1
    does, Ravel Court is 20.52 (in). With the group's normal it is 20.08 (in).
  - **Step 1 sub-step 4:** "one reading's variance around the first reading ... expects 20.8". One reading's variance
    gives 16.0. The 20.8 needs the variance of a difference of two readings, 2 x 20.02.
  - **Valid route 2:** Linnet Rise tops out at 28.98. The route 1 to-today form with pairs no more than 5 years apart
    gives 29.21. That is still inside the band.
  - **Valid route 4:** the Calder Mount low end of 37.61 is not reached by any listed variant. The lowest I get is
    37.70 (fit on 2015 to 2024 with age bands in fives). Hobart Green's 18.88 needs 2015 to 2024 combined with the
    0, 1, 2, 5, 10, 20, 30 bands. Both stay inside their bands.
  - **Valid route 1:** I get Linnet Rise 28.21 and Ferrier Fields 39.19 against the claimed 28.18 and 39.17. That gap
    is implementation-level and inside the band.
- **decision_reproduces:** yes.
- **determinism:** pinned. Every rival that moves the call has a pin in the prompt, the pack or the field's standard
  practice (fork rows 8, 9, 10, 16, 18 and 19). No defensible variant crosses the line. The margin is thin, which is a
  note only.
- **unpinned_forks:** none that move the call. Three graded figures leave their bands under a defensible rival. They
  are settled by a band (must_fix 1 and 2):
  - **Step 1, nonparametric prior:** Ferrier Fields comes out at 34.1 to 34.9 against the band 38.38 to 40.75.
    Linnet Rise comes out at 28.6 to 29.9 against the upper edge of 29.24. The call is the same: Linnet Rise 18.16,
    Calder Mount 17.98, Ravel Court 16.83, Ferrier Fields 21.32, Mossgate 23.99.
  - **Step 3, works effects read off the certificate pairs:** Ravel Court is 4.01, or 3.87 when every measure takes
    its pair-read value, against the band 4.17 to 4.42. The 2030 share is 18.26 or 18.74, so the call is the same.
- **giveaways:** none. No file states the programme or a deciding figure. Rent, repairs and tenant satisfaction are
  distractors.
- **prompt-instruction replay:** the golden follows all seven instruction sentences literally. These are the rule and
  its one-in-five line, the band as the full assessment would give it, the CSV row per estate, the population of homes
  not fallen empty since 1 April 2021, the four asked quantities on their stated bases (the 2030 share over all the
  estate's homes), and the workbook opening on the list. No departure.
- **seeds:** nothing is drawn at random. The "no step draws at random" line holds.

## The seven earlier items (mapped from the fix list)

1. **Step 2 fit window (ends in January 2010 dropped):** resolved. 70,028 person-years and 4,985 ends. Calder Mount
   38.41 and Hobart Green 18.57 reproduce exactly.
2. **Step 2 counting rule:** resolved. Following it as written reproduces the figures.
3. **Step 1 cut and the meaning of the band:** resolved in the blocks. The 68.5 cut and the "no further reading error"
   reading reproduce 28.39 and 39.57. The pins sit in the data and the prompt (fork rows 8 and 9).
4. **Re-read check's base and quick read's denominator:** partly resolved. The base (679 pairs, 638 homes) and the
   denominator (homes with a certificate) reproduce 25.5, 26.8, 0.0, 35.23 and 43.05. The "20.8" sentence still reads
   two ways (must_fix 5).
5. **Combine covers the homes fallen empty since April 2021:** resolved. The 127 homes reproduce and the asset
   strategy's 4.1 pin holds (fork row 16).
6. **Margin claim over 33 variants:** not resolved. 18.13 does not reproduce, and nearer approaches exist (must_fix 3).
7. **Alternatives box regrouped:** mostly resolved. Routes 1 to 6 reach the same programme. Wrong approach 1's
   face-value call depends on an unstated rule for homes with no certificate (must_fix 4). Two range ends are slightly
   off (must_fix 6).

## Fork list (run in code)

"Out of band" means a graded figure leaves its band. "Call" is the programme filed.

| # | Fork | Values | Graded figure out of band? | Call flips? | Pin |
|---|---|---|---|---|---|
| 1 | Who fell empty: register void ends or the voids file | same 945 homes, population 3,775 | no | no | identical |
| 2 | Step 1 denominator: homes with no certificate in or out | Linnet Rise 28.39, Ferrier Fields 39.57 either way | no | no | same |
| 3 | Reading variance basis: all pairs, pairs 8 or 5 years or less, 4 SD trim, de-meaned, all pre-2021 voids excluded | s2e 19.13 to 20.23; Linnet Rise 28.28 to 28.98; 2030 Linnet Rise 17.25 to 17.77 | no | no | in band |
| 4 | Estimator family: normal shrinkage (golden), pooled readings to last or to today, nonparametric prior | pooled: Linnet Rise 28.21 to 29.21, Ferrier Fields 39.19 to 39.89. Nonparametric (grid 0.1 to 0.5, 200 to 2000 iterations): Linnet Rise 28.6 to 29.9, Ferrier Fields 34.1 to 34.9; 2030 Linnet Rise 18.16, Ferrier Fields 21.32 | **yes**: Ferrier Fields, and Linnet Rise at the edge | no | none quotable ("fits better" is not a pin): band, must_fix 1 |
| 5 | Grouping: estate x form, estate, estate x dwelling type | Linnet Rise 28.35, Ferrier Fields 39.65; 2030 unchanged to 0.05 | no | no | in band |
| 6 | Prior from all 4,720 homes' last readings | Linnet Rise 25.84, Ferrier Fields 36.90; 2030 Linnet Rise 15.71, Ferrier Fields 21.86 | yes | no | strategy 4.1: the 945 voided homes were brought to C, so their readings do not describe the population |
| 7 | Cut edge, threshold inclusivity: 68.5 or 69 | step 1 Linnet Rise 33.07; 2030 Linnet Rise 20.38 | yes | **yes**: Tanyard, Linnet Rise, Ferrier Fields, Mossgate | whole-number scale: all 9,730 readings are integers, Band scale D 55 to 68 and C 69 to 80, standard continuity correction (thinnest pin, see Notes) |
| 8 | Full assessment's own scatter: none, or the certificates' 20.02 | one more reading: Linnet Rise 35.68 and 2030 22.95; flips only at SD 2.6 or more (20.01) | yes | **yes** at SD 2.6 or more | prompt and strategy 5.4 "full SAP assessment" against assessment_type RdSAP on all 9,730 readings: the certificates' scatter is not that assessment's |
| 9 | Who counts: expected share, or each home's most likely band | modal: Linnet Rise 10.90, Ferrier Fields 19.56 (out), Mossgate 23.28; step 1 Linnet Rise 18.84 | yes | **yes**: Tanyard and Mossgate only | field standard: shrunken estimates under-disperse, so a share is the sum of posterior chances |
| 10 | Step 2 exposure: exp or discrete monthly survival, calendar-year or mid-year age, no-start rows dropped or read as 1949 | Calder Mount 38.31 to 38.55, Hobart Green 18.56 to 18.61 | no | no | in band |
| 11 | Step 2 bands and terms: alternative duration bands, age in fives, estate, starter, how-began or bungalow term, full cell rates, 2015 to 2024 fit | Calder Mount 37.70 to 38.62, Hobart Green 18.26 to 18.88; 2030 within 0.3 | no | no | in band |
| 12 | Step 3 date basis: inspection or lodgement date, strict or inclusive | Ravel Court 4.29 to 4.29, Mossgate 1.97 | no | no | none same-day |
| 13 | Step 3 homes with no certificate: 0 points, every job, or excluded from the mean | Ravel Court 4.29, 4.38, 4.35 | no | no | in band |
| 14 | Step 3 effects: table, or read off the pairs (regression on job counts) | Ravel Court 4.01 (three measures) or 3.87 (all); 2030 Ravel Court 18.26 or 18.74 | **yes** | no | none quoted; the blocks run it themselves as a variant: band, must_fix 2 |
| 15 | Combined worst cases | nonparametric prior + all pair effects: Linnet Rise 19.05, Ravel Court 18.86; pair effects + s2e 19.13: Linnet Rise 18.58, Ravel Court 18.88 | n/a | no | margin note |
| 16 | Homes fallen empty since April 2021: at C, face value, or step 1's model applied | face: Calder Mount 22.28, Mossgate 29.42, Linnet Rise 19.17; model: Calder Mount 17.77 (+0.65) | n/a | face: **yes** (Calder Mount in) | strategy 4.1 "brought up to at least band C before it is let again"; consistent with step 1's scatter (20.6 per cent of 1,468 post-void certificates read below 69) |
| 17 | Rounding and order: hazard per month, survival as exp or product | within 0.15 | no | no | same |
| 18 | Re-let by tenancy length alone (box wrong approach 2a) | Calder Mount 21.42; 2030 22.37 | yes | **yes** | register age gradient: rate ratios 0.35 at 50 to 64, 2.57 at 85, 3.88 at 90+ |
| 19 | Each estate's 2022 to 2024 turnover carried flat (box wrong approach 2b) | Mossgate 18.96 in 2030 | yes | **yes**: Tanyard and Ferrier Fields | the same age and duration gradient; the homes left are not the turnover mix |
| 20 | Both hard steps left out (face value + tenancy length) | Linnet Rise 22.93, Calder Mount 24.24, Ravel Court 20.10 to 20.97 | n/a | yes, as the blocks claim | wrong approaches |

## Strongest rival

The most rigorous design the pack affords that is not the blocks' method is a nonparametric (Kiefer-Wolfowitz)
prior per estate and form in place of the normal one. It files the same programme.

- **2030 shares:** Tanyard 54.5, Ferrier Fields 21.3, Mossgate 24.0 (in). Linnet Rise 18.2, Calder Mount 18.0,
  Ravel Court 16.8 (out).
- **Step 1 figures:** Ferrier Fields 34.1 to 34.9 and Linnet Rise 28.6 to 29.9.
- **Checks that leave both forms standing:** within-group skew is between -0.15 and 0.15 and excess kurtosis between
  -0.34 and 0.14. The nonparametric fit gains at most 3.4 log-likelihood points. On the 679 re-read pairs it expects
  27.1 per cent against the normal's 26.8 and the 25.5 observed. These favour neither form enough to count as a pin
  under the audit, so the bands must admit the rival.

## Margin

The thinnest margins are Ravel Court at 17.41 and Linnet Rise at 17.33, against the line at 20.

| Estate | Gap to the line | Range across defensible variants | Spread |
|---|---|---|---|
| Linnet Rise | 2.67 | 17.22 to 19.05 | 1.83 |
| Ravel Court | 2.59 | 16.83 to 18.88 | 2.05 |

The gap is less than twice the spread, so the margin is **thin**. That is a note only, because no defensible variant
crosses the line.

## Notes (improve, not must-fix)

- **Fork row 7, the cut at 68.5:** this is the closest pinned fork. It rests on the integer readings, the integer band
  edges and the field's continuity correction, not on a sentence. A solver who assumes the full assessment truncates
  rather than rounds lands Linnet Rise in. Pinning it would need a pack line, which this pass does not require.
- **Fork row 8, the full assessment's scatter:** the call moves once that assessment scatters by 2.6 SAP points or
  more (a third of the certificates' variance). No file gives that scatter.
- **The Final Recommendation:** it states no 2030 share. The figures sit only in the Combine.

## must_fix

1. **Step 1 bands.**
   - Widen the Ferrier Fields band to admit the nonparametric-prior rival: a low edge at or below 34.1 (for example
     33.8 to 40.75). That still excludes the quick read 43.05, the cut-69 figure 45.17 and the one-more-reading
     figure 43.63.
   - Raise the Linnet Rise upper edge to 30.0 or above (for example 27.54 to 30.0). That still excludes 33.07, 35.23
     and 35.68.
   - Or list the rival as a valid route with these figures.
2. **Step 3 band for Ravel Court.** Widen it to admit the pair-read effects (4.01, or 3.87 with every measure; for
   example 3.75 to 4.42, which still excludes the quick read of 0). Alternatively, drop the pair-read variant from the
   Combine and give a quoted pin for the table. As written, valid route 5 says step 3 is forced while Combine 3 runs a
   different effect set.
3. **Combine 3, the margin claim.** Replace "Ravel Court at 18.13 ... (1.87 points short)" with figures that
   reproduce: Ravel Court 18.26 with the three named effects, or 18.74 (1.26 short) with every measure read off the
   pairs. Name the nearest approach across the variants run.
4. **Wrong approach 1, face value.** State how a home with no certificate is counted. If it takes its group's mean,
   as step 1 does, Ravel Court is 20.52 and the programme is Tanyard, Linnet Rise, Ferrier Fields, Mossgate and Ravel
   Court. If it is counted as not below C, the four-estate programme stands (Ravel Court 19.64).
5. **Step 1 sub-step 4, wording.** Replace "one reading's variance around the first reading with no pull toward the
   group expects 20.8" with "the variance of a difference of two readings (twice one reading's) around the first
   reading, with no pull toward the group, expects 20.8". One reading's variance gives 16.0.
6. **Valid route ranges.**
   - Route 2: Linnet Rise reaches 29.21 with route 1's to-today form on pairs 5 years apart or less. Give the range
     as 28.18 to 29.21, or say which forms the 16 are.
   - Route 4: say that the ends combine two variants. Hobart Green's 18.88 is the 2015 to 2024 fit with the 0, 1, 2,
     5, 10, 20, 30 bands. Give the Calder Mount low end that reproduces (37.70 is the lowest single listed variant).

**Fix:** solution only (`submission.md` Answers, Combine and Alternatives). No prompt or pack change. No graded figure
moves and the call does not move, so no re-judge is needed if the edits are exactly these.
