# task36 determinism check (Holistic Audit v6, Step 0, Part A, Part B)

In-house replay, determinism mode, 2026-12-09. Workspace `/tmp/holistic-task36-determinism-h_udp4ot` (11 inputs, four
answer fields, tags left out). md5: prompt.txt a1bd86413d78f67cd3582576545cc657, target.zip
ba99d71380e5ff78fec7e57b369105cd, submission.md bfdfc5137cf672fa8f2795101d4f63ae. No runs yet. Code in `work/`
(`load.py`, `s1.py`, `s2.py`, `comb.py`, `rival.py`, `forks1.py`, `forks2.py`), all `python3 -I`.

**Verdict: DETERMINISTIC, with SOLUTION_WRONG on incidental step 2 and check figures (none graded).**
**Disposition: FIX_NOW** (answer-block edits only). The call and all six graded figures reproduce. No defensible
rival crosses the line. Two forks would cross it, and the blocks must say what rules each one out: the 68.5 cut, and
treating the full SAP assessment as another noisy reading. Both rest on Linnet Rise, 2.67 points short of the line.

## Audit lines

- **correctness:** correct. Call reproduced: Tanyard 55.04, Ferrier Fields 23.56 and Mossgate 23.40 IN; Linnet Rise
  17.33, Ravel Court 17.41, Calder Mount 17.06 and Hobart Green 0.12 OUT (the blocks give 55.1, 23.6, 23.5, 17.4,
  17.4, 17.2, 0.1). Population 3,775 of 4,720.
- **figures_checked** (my value from my own code against the golden, and the band):
  - Step 1 below C at the last assessment: Linnet Rise 28.39 against 28.39 (27.54 to 29.24); Ferrier Fields 39.57
    against 39.57 (38.38 to 40.75).
  - Step 2 fall empty before 2030: Calder Mount 38.60 against 38.17 (37.02 to 39.31); Hobart Green 18.59 against 18.44
    (17.89 to 19.06). Both are inside their bands; the gap comes from the event count (see mismatches).
  - Step 3 points since the last assessment: Ravel Court 4.294 against 4.29 (4.17 to 4.42); Mossgate 1.967 against
    1.97 (1.91 to 2.03).
  - Supporting figures that reproduce: reading variance 20.02 from 2,088 clean pairs, 5.04 mean absolute difference,
    47.3 per cent of pairs at five points or more, 25.5 per cent re-read at C; group variances 34.05 and 32.10; shares
    0.412 and 0.376. The three one-step-out figures reproduce: Linnet Rise 22.51 with certificates at face value,
    Calder Mount 22.34 on a tenancy-length curve, Ravel Court 33.84 with no works since. So do wrong approach 1
    (Linnet Rise 22.95, Calder Mount 24.21, Ravel Court 20.11, six estates in) and wrong approach 2 (Mossgate 18.96;
    Tanyard and Ferrier Fields only). Calder Mount's median lead tenant is 77.5, with 61.5 per cent aged 75 or over.
- **mismatches** (incidental figures only, none graded):
  - **4,952 ends and 70,025 person-years** do not reproduce. Counting every tenancy end from 1 January 2010 to 31
    December 2024 that is not a succession or a mutual exchange gives 4,985 ends and 70,047 person-years. Every one of
    the 1,968 such ends since 2019 matches a voids-file record on the same day. This also moves the fitted figures:
    - base rate 0.2552 against 0.2664
    - flats 1.673 against 1.662
    - age ratios 0.354, 2.605 and 3.949 against 0.352, 2.569 and 3.824
    - short tenancies against those of 10 to 19 years: 4.17 times against 4.4
    - tenancy-length quick read: Calder Mount 21.52 and Hobart Green 22.26, against 21.30 and 22.24
  - **The step 1 check:** I get 838 homes (638 in the population) against the blocks' 679 homes read below C. The
    model expects 26.2 against the blocks' 26.8, and the no-pull form expects 20.5 against 20.8.
  - **The Linnet Rise quick read of 35.23** reproduces only with the three homes that have no certificate taken out
    of the denominator. With them in it is 35.07.
- **decision_reproduces:** yes.
- **determinism:** pinned, provided the FIX_NOW items are applied. Two forks cross the line and depend on blocks
  text that is missing today: the 68.5 cut and the full assessment's own scatter (rows 7 and 8 below).
- **unpinned_forks:** none that moves the call with NO PIN FOUND. The two risk forks:
  - **Cut at 69, not 68.5:** Linnet Rise goes to 20.38 per cent (IN), and its step 1 share to 33.07 (out of band).
    This is ruled out by the whole-number scale and nothing else (row 7).
  - **The full SAP assessment taken as a fresh reading with the certificates' scatter:** Linnet Rise goes to 22.95
    per cent (IN), and its step 1 share to 35.68. The call crosses once that scatter reaches a standard deviation of
    about 2.7 SAP points. This is ruled out only by the prompt's definition (row 8).
- **giveaways:** none. No input states the programme, a 2030 share or a graded figure. The asset strategy gives the
  rule only, and the TSM, rent and repairs files are unlabelled distractors.

## Step 0

The answer is present with computed values. The inputs belong to the task: Cressfield Homes, seven estates matching
the estates file, the properties file and the asset strategy's 2.1 table, and every file named in the blocks ships.

## Part A, step 6: internal consistency

- The call follows from the rule in 5.3, and the figures agree across the answer fields.
- Valid route 1 gives Ferrier Fields 39.89, against the blocks' 39.17 to 39.49, and Linnet Rise 28.89, against 28.18
  to 28.73. Both are inside the bands.
- Valid route 2 at a gap of eight years or less gives 20.18, against the stated upper end of 20.08.
- Valid route 4 gives Calder Mount 37.11 to 38.80 and Hobart Green 18.29 to 18.93, all inside the bands.
- "Nearest any reading comes is Linnet Rise at 17.79" stops holding once rows 18 and 20 are added: Ravel Court 18.24
  and Calder Mount 18.23.

## Part B

**Committed answer:** Tanyard, Ferrier Fields and Mossgate IN, the line at 20 per cent of all homes.

**Deciding steps:**
- the reading model in step 1 (Linnet Rise)
- the re-let model in step 2 (Calder Mount)
- the works since in step 3 (Ravel Court)
- the cut that converts a rating into a band (Linnet Rise again)

**Prompt-instruction replay:** every instruction sentence is followed.
- The 5.3 rule is applied as at least 20 per cent of all homes.
- "A home's band is the one the programme's full SAP assessment would give it" is read as the home's own rating
  (row 8).
- "Take each estate's homes that have not fallen empty since 1 April 2021" gives 3,775 homes. Requiring a tenancy
  still running at the end of 2024 gives the same set.
- The shares, the average points and the share of all homes still below C each have the denominator the prompt names.
- The CSV has one row per estate, and the workbook opens on the programme list.

No literal reading changes what a solver does.

**Convention check:** the rules the blocks rely on are stated or forced.
- Succession and mutual exchange do not leave a home empty: stated in the asset strategy, 4.2.
- A home that fell empty since 2021 is at band C: stated in 4.1.
- Band C is SAP 69 to 80: stated in 5.4 and the Band scale sheet.
- The cut at 68.5: forced by the whole-number scale, but not written in the blocks.
- No certificate means no points since the last assessment: not written in the blocks.

**Seeds:** no step draws at random.

**Data anomalies** (each has a policy that the data force or a document states):
- 133 superseded lodgements are excluded by `lodgement_status`.
- Hartwell writes its 1,688 dates as dd-Mon-yyyy, which cannot be misread.
- 49 spellings of the end reason: the mapping is checked against the voids file, 1,968 matches out of 1,968.
- 511 tenancies have no start date. All recorded starts fall on or after 3 January 1950, and any start before 1990
  lands in the same 20-years-or-more band.
- 2,561 tenancies have no birth year, none of them in the 2010 to 2024 window.
- 23 homes have no certificate (rows 16 and 4 of the Fix list).
- 82 homes were empty at the end of 2024, all of them voids since 2021, so outside the population.

**Margin:**
- Smallest gap to the line: Ravel Court at 17.41, 2.59 points short.
- Its defensible variants run from 17.09 to 18.24. Twice that spread is 2.30, so the margin is not thin.
- Calder Mount's variants run from 16.91 to 18.23 (twice the spread is 2.64, against a 2.94-point gap). Adding the
  late-void effect (+0.28) still leaves it out.
- Ferrier Fields stays between 22.61 and 23.88, Mossgate between 23.02 and 23.55, Linnet Rise between 17.19 and 17.77
  (rows 7 and 8 aside).

## Fork list

Each row was run in code. "Band" is whether the graded figures stay inside their bands; "Call" is whether the
programme list changes.

| # | Fork | Graded figures, 2030 shares at the line | Band | Call | Pin or answer |
|---|---|---|---|---|---|
| 1 | Population: no void in the register, no void in the voids file, or a tenancy running at the end of 2024 | 3,775 every way | in | same | forced |
| 2 | Pairs left out across a void: only voids since 2021 (20.02), every void end (20.23), the voids file (19.87), or works-adjusted pairs (20.20) | LIN 28.24 to 28.49, FER 39.48 to 39.63; Linnet Rise up to 17.41 | in | same | band |
| 3 | Pair gap of eight or five years at most, or a four-SD trim (19.13 to 20.18) | LIN 28.27 to 28.98, FER 39.50 to 39.89; Linnet Rise up to 17.77 | in | same | band |
| 4 | Groups: estate alone, estate and form, estate and dwelling type, or estate, form and build period | LIN 28.35 to 28.41, FER 39.48 to 39.65 | in | same | band |
| 5 | Group statistics taken from all homes, voided homes included | LIN 25.84, FER 36.90 | out | same (Ferrier Fields 21.87, Mossgate 21.57) | refuted: 4.1, and Linnet Rise's post-void readings average 74.8 against 70.6 |
| 6 | Strongest rival: every reading carried to today by the works between, pooled to the group | LIN 28.89, FER 39.89; Linnet Rise 17.42, Ferrier Fields 22.79, Mossgate 23.02, Ravel Court 17.12, Calder Mount 16.91 | in | same | valid route |
| 7 | **Cut at 69, not 68.5** | LIN 33.07, FER 45.17; **Linnet Rise 20.38** | out | **flips** | forced by whole-number ratings and band edges (Band scale: D 55 to 68, C 69 to 80; all 9,730 readings are whole numbers). Under round or floor alike, 68 and 69 part at 68.5 on the readings' own scale, and a home read 69 every time would be called below C half the time at 69. **The blocks do not say this.** |
| 8 | **The full SAP assessment as a fresh reading with RdSAP scatter** | LIN 35.68; **Linnet Rise 22.95** (crosses at an SD of about 2.7) | out | **flips** | pinned by the prompt's definition ("A home's band is the one the programme's full SAP assessment would give it": one band per home). The rival needs a scatter for the full assessment that no file gives. **The blocks do not say this.** |
| 9 | Certificates at face value (shortcut) | LIN 35.07; Linnet Rise 22.51 | out | flips | refuted: 25.5 per cent of homes read below C with nothing done are re-read at C |
| 10 | Tenancy-length bands 0, 1, 2, 5, 10, 20, 30, or nine bands | CAL 38.77 to 38.80, HOB 18.57 to 18.67 | in | same | band |
| 11 | Age bands in fives from 60, or ten-year bands | CAL 37.11 to 38.50, HOB 18.61 to 18.93 | in | same | band |
| 12 | Fit on 2015 to 2024, or 2019 to 2024 | CAL 37.85 and 38.03, HOB 18.70 and 18.74 | in | same | band |
| 13 | Estate term, or a starter-tenancy term | CAL 38.61 to 38.71, HOB 18.29 to 18.64 | in | same | band |
| 14 | Tenancy-length curve only (shortcut) | CAL 21.52, HOB 22.26; Calder Mount 22.34 | out | flips | refuted: person-years by age reached |
| 15 | Each estate's own 2022 to 2024 turnover (wrong approach 2) | Mossgate 18.96 | n/a | flips | refuted: tenancy-length rates in the register |
| 16 | Step 3, a home with no certificate: 0 points (golden), all its works, or left out | RAV 4.29, 4.38 or 4.35 | in | same | **the blocks do not state the rule** |
| 17 | Step 3, inspection or lodgement date, strict or on the day | RAV 4.294 against 4.382 (homes with no certificate counted) | in | same | band |
| 18 | Step 3, effects estimated from certificate pairs instead of the table | RAV 4.02; Ravel Court 18.24 | out | same | refuted: the pair estimates match the table (cavity 4.57 ± 0.51 against 5, loft 2.15 ± 0.21 against 2, boiler 5.00 ± 0.28 against 5); works-adjusted pairs give 20.41 against 20.02 for clean pairs |
| 19 | Points averaged over homes that had works since, not all such homes | RAV 5.36, MOS 5.62 | out | same | pinned by the prompt: "Take each estate's homes ... the average SAP points added by works completed since that assessment" |
| 20 | 127 homes voided since 2021 have a post-void certificate below 69 | read at face value: Calder Mount 21.44 (flips); shrunk: Calder Mount 18.23 | n/a | same when shrunk | pinned by 4.1 ("brought up to at least band C"). Face value is the step 1 shortcut. **The blocks do not state it.** |
| 21 | A home falling empty in the last 53 days of 2029 is still void on 1 January 2030 | +0.12 to +0.39 per estate | n/a | same | note |
| 22 | Seeds | no random step | n/a | same | n/a |

## Fix (must_fix, all in the solution blocks: `submission-writeup`)

1. **Step 1, sub-step 3: say why the cut is 68.5.** Add: "SAP ratings and the band scale's edges are whole numbers
   (Band scale: D 55 to 68, C 69 to 80; all 9,730 readings), so on the readings' own scale a home is below C when its
   rating is under 68.5." Add this to Tempting wrong approaches: "the chance of a rating under 69 calls a home read 69
   every time below C half the time: Linnet Rise 33.07 per cent below C, 20.38 in 2030, in." This is a convention the
   pack already forces.
   *Hardening, optional, SEND_BACK class (`/fix-determinism`):* add a note to the Band scale sheet that ratings are
   whole numbers. The margin is the reason: every tenth of a SAP point on the cut moves Linnet Rise by about 0.6
   points.
2. **Step 1: state that the full assessment's band is the home's own rating,** per the prompt's definition. Add the
   fresh-noisy-reading rival to Alternatives with its figure (Linnet Rise 22.95) and what rules it out: no file gives
   a scatter for the full assessment.
   *Hardening, optional, `/fix-determinism`:* a line in 5.4 saying the full assessment gives each home its own rating.
3. **Combine 1: say that homes fallen empty since 1 April 2021 count at band C, per 4.1.** Their 127 post-void
   certificates below 69 are the readings' own scatter: shrunk, Calder Mount goes to 18.23.
4. **Step 3, sub-step 3: add "a home with no certificate (23) adds 0 points".** Counting all of its works instead
   gives Ravel Court 4.38, inside the band.
5. **Step 2: correct the figures or state the event rule.** Either correct 4,952 ends and 70,025 person-years (4,985
   and 70,047 by the stated rule), the base 0.2664, flats 1.662, the ratios 0.352, 2.569, 3.824 and 4.4, and the
   quick reads 21.30 and 22.24, or state the rule that gives 4,952. The graded figures stay in band either way.
6. **Step 1, sub-steps 2 and 4: correct the check figures, or say how they were counted.**
   - 679 homes: I get 838, or 638 in the population.
   - 26.8: I get 26.2. 20.8: I get 20.5.
   - Linnet Rise's quick read of 35.23 leaves the homes with no certificate out of the denominator; say so.
7. **Combine 3 and the Alternatives:** add rows 18 and 20. The nearest approach becomes 18.24 (Ravel Court, 1.76
   short), not 17.79. Widen the valid route 1 range to Ferrier Fields 39.89 and Linnet Rise 28.89.
