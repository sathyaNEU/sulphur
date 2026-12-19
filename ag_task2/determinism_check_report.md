# ag_task2: determinism check (Holistic Audit v6 replay: Step 0, Part A, Part B)

In-house replay, 2026-12-19, determinism mode, run before any platform runs. The workspace was built by `holistic.py ag_task2 --mode determinism` (exit 0, 23 input files). Manifest md5s: prompt.txt `ec0f1c0f9943e1ae5033f4caff0885bf`, target.zip `a7c7229813284c9b047077e254230884`, submission.md `cb3224647009b9c325cf7a6b56815e6c`. They match the files on disk. Every figure below was computed in code from `inputs/` only (scripts in the workspace `work/`).

## Verdict

**DETERMINISTIC.** The call (Zahodna Slovenija class 36, Vzhodna Slovenija class 39) reproduces. Every rival that moves the call is ruled out by a quoted line in the circular or code list, or by a figure from the data. Several claims in the blocks about shortcuts and valid routes do not reproduce. Those are fixes to the answer blocks only.

**Disposition: FIX_NOW** (answer blocks only). There is one advisory pack line (the consent key) for the author to decide on before upload.

## Step 0
- Answer present: yes. Every field gives computed values.
- Inputs belong to the task: yes. The cohesion regions, the circular (4102-17/2026/3), the provisional count, the campaign report and every file the step-by-step names are present.

## Part A: correctness

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Provisional count, ZS / VS (placement file, distinct parts by municipality) | 340,509 / 372,659 | 340,509 / 372,659 | yes, all 212 municipalities |
| S1 unique dwellings found empty (second orders 230 / 195) | 5,749 / 4,687 | 5,979 less 230 / 4,882 less 195 | yes |
| S1 nobody registered at reading; appeared or appeal upheld | 335 / 287; 375 / 315 | same | yes |
| S1 come off | 2,078 / 1,777 | 2,078 / 1,777 | yes |
| S1 left on or after the reference date | 1,552 / 1,201 (disagree ranked first), 1,629 / 1,251 (later departure ranked first) | 1,552 / 1,201 | yes, under one unstated precedence (fix 4) |
| S1 visit only; records disagree | 1,149 / 923; 260 / 184 | same | yes |
| S2 newly occupied | 2,082 / 1,725 | 2,082 / 1,725 | yes |
| S2 vacated | 1,002 / 1,094 | 1,002 / 1,094 | yes |
| S3 lacked (occupied) | 1,276 / 1,132 | 1,278 / 1,134 | 2 apart in each region, inside the band; the route difference was not isolated |
| S3 left the stock (occupied) | 657 / 353 | 657 / 353 | yes |
| Verification off also removed under stock (section 8) | 47 / 29 | 47 / 29 | yes; vacated and stock overlap 0, verification and vacated overlap 0 |
| Settled count | 340,177 / 372,321 (mine); 340,179 / 372,323 (with the author's lacked) | 340,179 / 372,323 | yes, at the author's lacked |
| Amount due (450 x settled less 423 x provisional; 94 per cent of 450 is exactly 423, so there is no rounding fork) | 9,044,343 / 9,909,693 (mine); 9,045,243 / 9,910,593 | 9,045,243 / 9,910,593 | yes |
| Class | 36 / 39 | 36 / 39 | yes |
| Nearest limit | 100.5 dwellings above 9,000,000 (ZS); 198.7 below 10,000,000 (VS) | 101 / 199 | yes |

Internal consistency: the recommendation, the supplementary answers and the step-by-step state the same figures, and the Combine arithmetic closes. These claims do not reproduce:
- **S2 hurried (each posting alone)**: newly occupied comes out at **1,252 / 1,363**, not 1,279 / 1,375. Vacated 1,136 / 1,141 reproduces, and so do classes 34 / 38. I also tried keeping reversed postings (1,350 / 1,420), a strict dwelling-number match (835 / 748), no ownership basis (no change) and counting per household (1,466 / 1,597). None gives 1,279 / 1,375.
- **S3 change log alone**: **521 / 470** lacked and **49 / 30** out, not 455 / 380 and 35 / 25. Classes 35 / 38 reproduce. No subset I tried reproduces the claim: by type (NEW_PART only 469 / 425), by event year (2025 only 444 / 375), losses without mergers (42 / 22) or without deletions (43 / 20).
- **Valid route 1**: 2,096 / 1,730 and settled 340,193 / 372,328 (claimed 2,092, 340,189). **Valid route 2**: 980 / 1,089 and 340,201 / 372,328 (claimed 981, 340,200). **Valid route 3**: 965 / 1,084 and 340,216 / 372,333 (claimed 972 / 1,085, 340,209 / 372,332). **Valid route 4**: 340,229 / 372,337 (claimed 340,219). All stay in class 36 / 39. With these figures the ZS spread across admitted forms is 52, not 40, and the VS spread is 16, not 14.
- Valid routes 5 and 6 reproduce: pairing is moot when matching on the dwelling key, and 2,078 less 47 is 2,031, 1,777 less 29 is 1,748. Both shortcuts together give 33 / 37, and either alone gives 34 / 38. Both reproduce.

## Part B: determinism

1. **Committed answer:** ZS class 36 (EUR 9,045,243), VS class 39 (EUR 9,910,593). These rest on the three items' figures above.
2. **Deciding points:** Step 1's evidence standard (which dated records show a departure before 1 January 2026). Step 2's placement of late arrivals with no dwelling number (later DN_SUPPL postings, the consenting owner's only part). Step 3's sources for the stock (returns, decisions, accommodation register, the 2025 annex). The ZS line is the lower limit (any rival that lowers the settled count by about 101 or more flips it). The VS line is the upper limit (any rival that raises the settled count by about 199 or more flips it).

3 and 4. **Fork list, run in code.** Each row changes that item only; every other item stays at the golden. For each row: the figure, whether it leaves its band, the call, and the pin.

| # | Fork (source) | Figure | Band | Call ZS / VS | Pin |
|---|---|---|---|---|---|
| 1 | S1: strike every finding (notes, quick reading) | off 5,414 / 4,400 | out | 30 / 34, **flips** | Circular s.5: "where they show only how the dwelling stood on the day of the visit ... the register stands"; report s.7: "describes the day of the visit" |
| 2 | S1: disagreeing records counted off (choice point) | off +260 / +184 | out | **35** / 39 | Circular s.5: "or where they disagree on the date, the register stands" |
| 3 | S1: returned mail "addressee unknown" not taken as a departure (you) | off 1,922 / 1,639 | **out** | 36 / 39 | Code list: UNKNOWN "Addressee unknown at the address". Data: UNKNOWN agrees with the person's other dated records 345 of 427 times, MOVED 350 of 434. Same behaviour. The blocks do not quote this (fix 5) |
| 4 | S1: other occupants' moving-in date not taken (you) | off 1,949 / 1,649 | **out** | 36 / 39 | Data: the move-in date never disagrees with another dated record of the same person (216 of 216). Report s.3 and s.7 record it as a dated record. Not quoted in the blocks (fix 5) |
| 5 | S1: rows 3 and 4 together | VS 10,036,143 | out | 36 / **40** | Refuted by the figures in rows 3 and 4 |
| 6 | S1 **strongest rival**: only records that date the departure itself (decision date, owner's left date, statement); returned mail and move-in dates rejected as bounds | VS 10,088,793 | out | 36 / **40** | Circular s.5 asks only that the records show the person "had stopped living there before 1 January 2026", which an earlier bound shows; "The decision ... need not state the date"; code list MOVED "Addressee has moved". Mail agrees with other records as often as owners' notices (350 of 434 against 702 of 852) |
| 7 | S1: precedence among standing classes (choice point) | left after 1,629 / 1,251 (later departure first), 1,560 / 1,193 (visit only first) | in | 36 / 39 | Band; the blocks do not state the precedence (fix 4) |
| 8 | S1: REFUSED or NOT_COLLECTED mail as departures; official requests dated; owner notices without a left date dropped; pending cases standing | no change | in | 36 / 39 | Same call |
| 9 | S2: no consent-key placement (you) | newly 1,853 / 1,623, vacated 1,029 / 1,102 | out | **35** / 39 | Circular s.6: "counted in the dwelling that the registers taken together show it occupies". Data: where an arrival's dwelling number fixes the part at a multi-dwelling address, its consent key is that part's first-listed owner in 2,512 of 2,512 cases and never another part's owner. No file defines `consent_key` or `KljucSoglasje` (see the advisory) |
| 10 | S2: no later DN_SUPPL postings (box wrong approach 1, partly) | newly 1,818 / 1,610, vacated 1,044 / 1,115 | out | **35** / 39 | Code list: DN_SUPPL "Dwelling number supplied for an existing registration"; circular s.6. All 3,868 DN_SUPPL postings have event dates before the reference date |
| 11 | S2: each posting alone (box wrong approach 1) | newly 1,252 / 1,363, vacated 1,136 / 1,141 | out | 34 / 38 | As rows 9 and 10. The claimed newly 1,279 / 1,375 does not reproduce (fix 1) |
| 12 | S2: reversed postings kept | newly 2,180 / 1,782 | out | 36 / 39 | Circular s.6: "A posting that the register reverses is treated as never made" |
| 13 | S2: foreigners' office batches left out | newly 1,157 / 1,161 | out | 35 / 39 | Note s.2: "registrations of foreign nationals are posted from the foreigners' records" |
| 14 | S2: valid routes 1 to 4 (box) | see Part A | in | 36 / 39 | Same call; figures to correct (fix 3) |
| 15 | S2: posting's dwelling number unmatched at a one-part address leaves the household unplaced | newly 1,665 / 1,110 | out | 35 / 39 | Note s.4, OFF basis: "where the address has a single residential part". Rejecting the only part at the address is not a competent reading |
| 16 | S3: cadastre as read is the stock (box wrong approach 2) | 0 / 0 and 0 / 0 | out | 34 / 38 | Circular s.2 (stock meaning) and s.7 ("booked on the date on which it happened, not on the date on which a register recorded it") |
| 17 | S3: change log alone (box wrong approach 2) | 521 / 470 lacked, 49 / 30 out | out | 35 / 38 | As row 16; the claimed 455 / 380 and 35 / 25 do not reproduce (fix 2) |
| 18 | S3: 2025 annex outstanding items left unread | 952 / 792 lacked, 645 / 350 out | out | **35** / 39 | Circular s.7 as row 16; the annex lists events "the cadastre had not entered" and the 2026 register still lacks them |
| 19 | S3: rooms let counted as leaving the stock | out 3,255 / 1,426 | out | 31 / 37 | Circular s.2: "rooms let in a household's own dwelling do not take the dwelling out of the stock" |
| 20 | S3: gains with no dwelling number (multi-dwelling returns, decisions) not matched | lacked 1,251 / 1,116 | in | 36 / 39 | Band |
| 21 | S3: demolition decisions on a whole building (no part number) ignored | out 654 / 350 | in | 36 / 39 | Band |
| 22 | S3: late arrivals with no part not used for occupancy | lacked 1,250 / 1,125 | in | 36 / 39 | Band |
| 23 | Combine: section 8 ignored (overlaps removed twice) | 9,024,093 / 9,897,543 | n/a | 36 / 39 | Circular s.8 |
| 24 | Boundary: events dated 1 January 2026 (97 registrations, 78 deregistrations, 74 foreigners' records, 53 deaths, 4 decisions) treated as before | not computed: pinned verbatim | n/a | n/a | Circular s.2: "what happens on or after 1 January 2026 does not change it" |
| 25 | Region by administrative unit rather than municipality (the Litija unit straddles both regions) | not computed: no graded count is built by unit | n/a | n/a | Circular s.1: "The amounts of each municipality are summed to the two cohesion regions" |
| 26 | Constants: EUR 450, 94 per cent, class width 250,000, a limit falls in the upper class, cut-off 30 November 2026 | filed | n/a | n/a | Circular s.1, 3, 4, 10. No posting, decision or visit after the cut-off touches a pre-reference event (the 7 change-log rows entered in December 2026 all have 2026 event dates) |

Population as named (rule 4): the prompt's population is "each region's provisional count". The count rebuilds exactly from the placement file, and the blocks price that population. No other group was found. Every placed dwelling with a verification procedure is in the campaign's findings (9,814 of 9,814), so procedures outside the campaign add no dwellings. No placed person was struck before the reading.

5. **Convention check** (my first reading only, since there are no runs). My first reading matched the author's at every item. The exceptions are the lacked count, 2 dwellings apart and inside its band, and the step-1 precedence. The precedence is unstated in the blocks, and the band admits both readings.

6. **Prompt-instruction replay.** The prompt has no instruction sentences on method. "Reconcile ... to the count the settlement will pay on" is followed: settled count per circular s.4 (a) to (e). The asked figures match the circular's items, and the deliverables are a Word statement and a CSV. No departure found.

7. **Margin.**
- ZS: 100.5 dwellings above the 9,000,000 limit. The admitted variants run from 340,177 to 340,229, a spread of 52. That spread falls under the literal 2x test (104 > 100.5) only because it runs away from the line: the nearest admitted variant toward the line is 2 dwellings below the golden. Note only.
- VS: 198.7 dwellings below 10,000,000, spread 16. Not thin.
- Closest refuted rivals: ZS rows 2, 9, 10 and 18 (class 35); VS rows 5 and 6 (class 40).

8. Computed then declined: not applicable before runs.

9. **Reproducibility:** no random step, so no seed applies.

10. **Data anomalies:**
- Second orders on one dwelling: deduplicated (230 / 195).
- Reversals: pinned.
- 27 arrivals at addresses with no part, and 6 with an unmatched dwelling number: these feed the lacked count.
- Deaths abroad: 141 in gone households. They are deaths, pinned by circular s.6.
- No late births into gone households.
- The December 2026 change-log rows: irrelevant (2026 events).

11. **Giveaways:** none. No input holds the classes, the settled counts or the amounts. The grep hits on 340179, 372323 and 9045243 are fragments of identifiers.

12. **Decide:** pinned.

## Audit lines
- correctness: correct. The call and the step figures reproduce, and the lacked count is 2 apart in each region, inside the band.
- figures_checked: provisional counts; S1 off and left-after plus their sub-counts; S2 newly and vacated; S3 lacked and left; the overlaps; settled counts; amounts; classes; margins; every shortcut and valid-route claim.
- mismatches: S2 hurried newly (1,252 / 1,363 against 1,279 / 1,375); S3 change log alone (521 / 470 and 49 / 30 against 455 / 380 and 35 / 25); valid routes 1 to 4 (Part A); lacked 1,276 / 1,132 against 1,278 / 1,134 (inside the band).
- decision_reproduces: yes, 36 / 39.
- determinism: pinned.
- unpinned_forks: none. Rivals that move the call are rows 1, 2, 5, 6, 9, 10, 13, 15, 16, 17, 18 and 19, and each has the pin quoted in its row. Rivals that move only a graded figure are rows 3 and 4 (S1 out of band, call held), refuted by the data figures in their rows.
- giveaways: none.

## Fixes (the answer blocks; `submission-writeup`)
1. Step 2 sub-step 3 and wrong approach 1: replace 1,279 and 1,375 newly occupied with **1,252 and 1,363**, or state the rule that gives 1,279 / 1,375. Keep 1,136 / 1,141 and classes 34 / 38.
2. Step 3 sub-step 4 and wrong approach 2: replace "455 and 380 lacked, 35 and 25 out" with **521 and 470 lacked, 49 and 30 out**, or state the rule. Classes 35 / 38 hold.
3. Valid routes 1 to 4 and the Combine margin sentence: 2,096 / 1,730 and 340,193 / 372,328; 980 / 1,089 and 340,201 / 372,328; 965 / 1,084 and 340,216 / 372,333; 340,229 / 372,337. The spread becomes 52 and 16 dwellings. Alternatively, state each route's matching rule exactly so that the stated figures rebuild.
4. Step 1 sub-step 4: state the precedence that gives 1,552 / 1,201. For example: "a dwelling where any person's records disagree is booked as disagreeing; otherwise a later departure; otherwise visit only". Ranking later departure first reads 1,629 / 1,251. Both are inside the band.
5. Step 1 sub-step 3: add the two data figures that keep the evidence classes. The occupants' moving-in date never disagrees with another dated record (216 of 216). Returned mail "addressee unknown" agrees with the other records as often as "moved" (345 of 427 against 350 of 434). Dropping either puts step 1 out of its band (1,922 / 1,639 or 1,949 / 1,649), and dropping both moves VS to class 40.
6. Wrong approach 1, reason: add the data check that the consent key is the first-listed owner of the dwelling-number part in 2,512 of 2,512 checkable arrivals. The circular's sentence alone does not say what the key is.
7. Optional: the lacked count is 1,278 / 1,134 against my 1,276 / 1,132. Name which late arrivals with no part count, so the figure rebuilds exactly.

**Advisory (pack, the author's call before upload, `/fix-determinism`):** no shipped file defines `consent_key` (CRP) or `KljucSoglasje` (foreigners' XML). The code list's Register postings sheet omits it. Without the consent placement ZS files class 35 (row 9). I rate it pinned by the field name, by the key matching cadastre owner keys (5,459 of 8,345 late registrations) and by the 2,512 of 2,512 check. A one-row WHAT definition would close it fully: "consent_key: key of the owner who consented to the registration, as in the cadastre's first-listed owner key". It says what the key is, not how to place. If added before upload, the pack changes and needs one re-judge of row 9 only.

## Known build notes weighed
- Merge events without records: the change-log MERGER rows that touch a graded figure (7 ZS and 8 VS occupied parts inside 657 / 353) reproduce. No graded figure depends on the missing merges.
- The PDFs are shorter than the brief (the note is 4 pages, the campaign report 11). This is not a determinism matter, and Part C and D are out of scope in this mode.
