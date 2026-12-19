# ag_task2: determinism check, pass 2 (Holistic Audit v6 replay: Step 0, Part A, Part B)

This is an in-house replay run on 2026-12-19 in determinism mode. It is the one re-judge after the fix pass, and it was run before any platform run. The workspace was built by `holistic.py ag_task2 --mode determinism`, which exited 0 with 23 input files. The manifest md5s are prompt.txt `ec0f1c0f9943e1ae5033f4caff0885bf`, target.zip `d31a96873c8ff79cd97bd934d809e838` and submission.md `63778075961ac85b83d136ab8431aa22`, and they match the files on disk. The pack was regenerated, so 22 of the 23 inputs changed since pass 1 and every figure was recomputed in code from `inputs/` alone. This report sits beside the pass 1 report and does not replace it.

## Verdict

**NOT_DETERMINISTIC.** Disposition: **SEND_BACK** (a pack change: one WHAT pin), plus answer-block fixes.

The golden reproduces exactly:
- settled counts 340,161 and 372,322;
- amounts due EUR 9,037,143 and EUR 9,910,143;
- classes 36 and 39.

The new circular sentence does pin how late items are read, and the consent key is now defined. The margin claim holds.

One deciding point has no pin that rules out the rival: what a neighbour's or manager's statement shows. The campaign report s.6 says "A statement names the month in which the neighbour or manager last saw the registered person or in which, in their words, the person moved away". The new circular sentence says a record "shows when the person left only where it names the day or the month of leaving".

A careful analyst can read a last-seen month as not being a month of leaving, which is a two-step reading from quoted lines. Under that reading:
- a statement dated before 1 January 2026 dates nothing;
- one dated on or after it still shows a later departure;
- step 1 takes **1,647 and 1,390** dwellings off;
- Vzhodna Slovenija's settled count is 372,709, the amount due is **EUR 10,084,293**, and the class is **40**. Zahodna Slovenija stays in class 36.

No line or data check favours the golden's reading. Statements agree with the person's other dated records in only 18 of the 225 cases where both exist, and two statements on one person fall on opposite sides of the reference date 241 times out of 241.

## Step 0
- Answer present: yes, and every field gives computed values.
- Inputs belong to the task: yes. The circular 4102-17/2026/3, the provisional count, the campaign report and every file the step-by-step names are in the pack.

## Part A: correctness

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Provisional count, ZS / VS (distinct placed parts; all 212 municipalities match) | 340,509 / 372,659 | same | yes |
| S1 findings, second orders, unique dwellings | 6,046 / 4,938; 216 / 212; 5,830 / 4,726 | same | yes |
| S1 nobody registered at reading; appeared or appeal upheld | 297 / 272; 422 / 356 | same | yes |
| S1 come off | **2,096 / 1,778** | same | yes |
| S1 disagree / left after / visit only (disagree ranked first) | 216 / 186; 1,627 / 1,194; 1,172 / 940 | same | yes |
| S2 newly occupied / vacated | 2,082 / 1,725; 1,002 / 1,094 | same | yes |
| S3 lacked / left the stock | 1,278 / 1,134; 657 / 353 | same | yes, when a one-dwelling completion return matches persons registered at any dwelling number at its address (2 dwellings), and a late arrival at a one-part address whose dwelling number the register lacks counts (1 dwelling). A strict match gives 1,276 / 1,133 |
| Section 8 overlap (verification and stock) | 47 / 29; the other overlaps are 0 | 47 / 29 | yes |
| Settled count | 340,161 / 372,322 | same | yes |
| Amount due (450 x settled less 423 x provisional) | 9,037,143 / 9,910,143 | same | yes |
| Class; nearest limit | 36 / 39; 82.5 above 9,000,000; 199.7 below 10,000,000 | 36 / 39; 82; 199 | yes |

Claims about routes and shortcuts:

| Claim in the blocks | Reproduces? |
|---|---|
| Valid route 1 (2,096 / 1,730; settled 340,175 / 372,327) | yes |
| Route 2 (980 / 1,089; 340,183 / 372,327) | yes |
| Route 3 (965 / 1,084; 340,198 / 372,332) | yes |
| Route 4 (2,096 / 1,730 and 966 / 1,085; 340,211 / 372,336) | yes |
| Route 5 (pairing windows) and route 6 (2,049 / 1,749) | yes |
| S2 posting alone (1,252 / 1,363 and 1,136 / 1,141; classes 34 / 38) | yes |
| Drop UNKNOWN 1,920 / 1,638; drop move-in 2,038 / 1,746; both 1,862 / 1,605 | yes |
| After ranked first 1,686 / 1,247; decision date only 938 / 803, classes 38 / 41 | yes |
| Move-in 4 of 4; MOVED 316 of 353 | yes |
| S3 change log alone (532 / 475, 50 / 31) | yes, counting every log entry by event date |
| Annex unread (954 / 794, 645 / 350); addresses file only (1,251 / 1,127) | yes |
| Either shortcut alone 34 / 38; both 33 / 37 | yes |

These claims do not reproduce:
- **S1 late items as later departures** ("2,353 and 1,719 ... takes no dwelling off"). Read consistently (a late item dates the person on or after the reference date), step 1 takes 1,784 / 1,572 off, with 2,323 / 1,698 left after. The settled counts are 340,465 / 372,526, and **VS is class 40 (EUR 10,001,943)**, so dwellings do come off the count and the call flips. The form that leaves the off count unchanged (a late item counts only where the person has no other dated record) gives 2,349 / 1,717. Neither form gives 2,353 / 1,719.
- **UNKNOWN agreement 250 of 278.** I get 251 of 279, comparing against every other dated record of the person except returned mail.
- **Consent check 2,005 of 2,005.** I get 2,512 of 2,512 arriving households (1,249 from postings and 1,263 from the foreigners' records), or 2,318 of 2,318 posted registrations at person level. No unit gives 2,005.
- **S1 quick reading, classes 29 and 33.** This reproduces only when the 6,046 / 4,938 raw findings, second orders included, are struck with the 47 / 29 overlap credited. Striking the 5,533 / 4,454 found dwellings in the count gives 29 / 34.

## Part B: determinism

1. **Committed answer:** ZS class 36 (EUR 9,037,143) and VS class 39 (EUR 9,910,143).
2. **Deciding points:**
   - Step 1: which dated records date a departure (late items, statements, mail, notices, move-in).
   - Step 2: how late arrivals with no dwelling number are placed.
   - Step 3: the sources of the stock.
   - The ZS lower limit flips the call on a fall of 83 or more in the settled count. The VS upper limit flips it on a rise of 200 or more.

3 and 4. **Fork list, run in code.** Each row moves one item from the golden. The figure is that item's value; the call column is the classes and amount due.

| # | Fork (source) | Figure | Band | ZS / VS | Pin |
|---|---|---|---|---|---|
| 1 | S1 **statement month read as last seen**: before 1 Jan dates nothing (you, strongest surviving rival) | off 1,647 / 1,390 | out | 36 / **40** (10,084,293) | **NO PIN FOUND.** Report s.6 gives the month as "last saw ... or ... moved away", and the circular s.5 dates a leaving "only where it names the day or the month of leaving". The log carries no field that says which kind a statement is. That the circular's "month" can only mean statements (no other record names a month) shows statements can date a leaving, not that a last-seen month does |
| 2 | S1 statements dropped as unchecked (report s.6: "the inspector does not check the statement against other records") | off 1,690 / 1,431 | out | 36 / **40** (10,065,843) | Weak. Circular s.5 says "the records of the case taken together", and report s.3 records a statement "with the month it names". The data do not refute it: 18 of 225 agree |
| 3 | S1 statement read only as a bound (its month discarded) | off 2,229 / 1,888 | out | **35** / 39 | Circular s.5: it "shows when the person left ... where it names ... the month". Throwing away the month a statement names is not a competent reading |
| 4 | S1 late mail or notice read as a departure on or after 1 Jan (the pass-1 reading) | off 1,784 / 1,572 | out | 36 / **40** (10,001,943) | **Pinned by the new sentence**: "A record that finds a person gone ... shows how matters stood on the day the record was made. It shows when the person left only where it names the day or the month of leaving." A late item names no day, so it cannot show a departure on or after the date |
| 5 | S1 only records that name the date (decision, owner's left date, statement) | off 1,591 / 1,357 | out | **37** / **40** | Circular s.5, first sentence quoted in row 4: a record made before 1 Jan shows the person gone then. "The decision ... need not state the date." Mail agrees with other records 316 of 353 (MOVED) and 251 of 279 (UNKNOWN) |
| 6 | S1 disagreeing records counted off | off 2,312 / 1,964 | out | **35** / 39 | Circular s.5: "where they disagree on the date, the register stands" |
| 7 | S1 strike every finding | off 5,533 / 4,454 | out | 29 / 34 | Circular s.5; report s.7 |
| 8 | S1 drop UNKNOWN; drop move-in; both | 1,920 / 1,638; 2,038 / 1,746; 1,862 / 1,605 | out; in; out | 36 / 39 throughout | Code list UNKNOWN "Addressee unknown at the address", plus the agreement figures. Rows outside the band do not move the call |
| 9 | S1 owner notices without a left date dropped | off 2,039 / **1,719** (VS below its 1,724 floor) | out | 36 / 39 | Circular s.5, first sentence (row 4) |
| 10 | S1 REFUSED and NOT_COLLECTED mail as departures | off 2,102 / 1,786 | in | 36 / 39 (ZS 76.5 above) | Code list meanings; same call |
| 11 | S1 precedence (later departure first; visit only first) | left after 1,686 / 1,247; 1,569 / 1,151 | in; **out** | 36 / 39 | The blocks state the order (sub-step 4); same call |
| 12 | S1 official requests dated; pending stands; items at the same address only; move-in as a bound | no change | in | 36 / 39 | Same call |
| 13 | S2 no consent placement | newly 1,853 / 1,623, vacated 1,029 / 1,102 | out | **35** / 39 | **Pinned now**: code list consent_key "Key of the owner or landlord who consented to the registration; the same key scheme as the first-listed owner's key of the cadastre (LASTNIK1_KLJUC)", and KljucSoglasje "the same key scheme as consent_key". Circular s.6. Check: 2,512 of 2,512 |
| 14 | S2 no DN_SUPPL postings | 1,818 / 1,610; 1,044 / 1,115 | out | **35** / 39 | Code list DN_SUPPL; circular s.6 |
| 15 | S2 each posting alone (box wrong approach 1) | 1,252 / 1,363; 1,136 / 1,141 | out | 34 / 38 | As rows 13 and 14 |
| 16 | S2 foreigners' records left out; reversed postings kept | 34 / 38; 36 / 39 | out | as shown | Note s.2; circular s.6 |
| 17 | S2 valid routes 1 to 4 | settled +14 to +50 / +5 to +14 | in | 36 / 39 | Same call |
| 18 | S3 cadastre as read (box wrong approach 2) | 0 / 0 | out | 34 / 38 | Circular s.2 and s.7 |
| 19 | S3 change log alone | 532 / 475; 50 / 31 | out | 35 / 38 | Circular s.7, "booked on the date on which it happened" |
| 20 | S3 annex unread | 954 / 794; 645 / 350 | out | **35** / 39 | Circular s.7 |
| 21 | S3 occupancy from the addresses file only; strict return match | 1,251 / 1,127; 1,276 / 1,133 | in | 36 / 39 (ZS 55.5 and 80.5 above) | Band |
| 22 | S3 rooms let as out; whole-building decisions ignored | 31 / 37; 36 / 39 | out; in | as shown | Circular s.2 |
| 23 | Combine: section 8 ignored | 340,114 / 372,293 | n/a | 36 / 39 | Circular s.8 |
| 24 | Boundary events on 1 January 2026; region by municipality; constants (450, 94 per cent, class width, cut-off) | filed | n/a | n/a | Circular s.1 to s.4, s.10. 0 of the 112 move-in dates fall on or after 1 Jan |

**Population as named:** the provisional count rebuilds exactly from the placement file. Every person in a found dwelling has a procedure, and no found dwelling has fewer procedures than members. No recounted group is priced.

5. **Convention check** (my first reading only, since there are no runs). I matched the author on every item except two:
   - Lacked: 2 and 1 apart on the strict return match, inside the band.
   - Statements: the author's rule that a statement's month is the month of leaving is **unstated**. Searching both ways:
     - For the author: the circular's "or the month", which only statements carry, and the report's "in their words, the person moved away".
     - Against: the report's "last saw the registered person", together with the circular's "names ... the month of leaving".
6. **Prompt-instruction replay:** the prompt has no method sentence, and the asked figures and deliverables match circular s.4. No departure.
7. **Margin:**
   - **ZS** sits 82.5 dwellings above its lower limit. The step 2 placement forms the blocks admit spread 0 to +50, all upward, as the blocks claim. The step 3 form the blocks admit (addresses file only) lowers the count by 27, to 55.5 above the limit. Across the admitted single forms the spread runs from 340,134 to 340,216, which is 82 dwellings. That is thin under the literal 2x test, but every admitted variant stays on the golden's side, so it is a note only.
   - **VS** sits 199.7 below its upper limit, and the admitted forms raise it by at most 31 (move-in dropped).
   - The call is not robust because of rows 1 and 2, not because of the margin.
8. Computed then declined: not applicable before runs.
9. **Reproducibility:** there is no random step.
10. **Data anomalies:**
    - Second orders are deduplicated.
    - The 241 persons with two statements always fall on opposite sides of the reference date, and they make the disagree class.
    - 28 NOT_COLLECTED mail items sit on the persons of the found dwellings. All of them are on second-order dwellings and dated before 1 Jan. The other 15,367 found persons carry none, while the file holds 7,720 NOT_COLLECTED and 3,359 REFUSED items elsewhere.
11. **Giveaways:** none. The hits on 340161 and 372322 are fragments of household and identifier numbers. The amounts and classes appear nowhere.
12. **Decide:** not_pinned. Row 1 moves VS to class 40 with no pin found, and row 2 is only weakly pinned.

**The build's writing choice** (second-order items whose named day would date a person against the core, with the day suppressed or the item written as uncollected mail) **opens no fork on the call.**
- Counting uncollected or refused mail as departures moves the off count +6 / +8, inside its band, and ZS holds at 76.5 above its limit.
- Dropping owner notices without a day puts VS step 1 at 1,719, outside its band, but the call holds and the new circular sentence rules it out.
- It does leave a visible tell (anomaly 10 above): among the found dwellings, uncollected mail exists only on second orders. This is a realism matter for the build, not a determinism finding.

## Audit lines
- **correctness:** correct. The call and every graded figure reproduce.
- **figures_checked:**
  - provisional counts;
  - every S1 class and its sub-counts;
  - S2 newly and vacated;
  - S3 lacked and left;
  - the overlaps, settled counts, amounts, classes and margins;
  - every valid route and every shortcut claim.
- **mismatches:** late items (2,353 / 1,719, "takes no dwelling off"); UNKNOWN 250 / 278; consent check 2,005; quick reading 29 / 33 (one form only).
- **decision_reproduces:** yes, 36 / 39.
- **determinism:** not_pinned.
- **unpinned_forks:**
  - Statement month read as last seen: S1 off 1,647 / 1,390, VS EUR 10,084,293, class 40.
  - Statements dropped, weak pin: 1,690 / 1,431, VS EUR 10,065,843, class 40.
- **giveaways:** none.

## Must-fix list

**Pack** (SEND_BACK; route `/fix-determinism`; one WHAT pin; neither the call nor any figure moves):
1. Say what a statement's month is. The cleanest edit is in the campaign report s.6: "A statement names the month in which, in the neighbour's or building manager's words, the registered person moved away from the dwelling", with "last saw the registered person" deleted. The alternative is a Verification row in the code list: `statement_month`, "Month in which, by the statement, the registered person moved away". After the fix, one re-judge of step 1 rows 1 to 3.
2. Optional, realism: give the found persons uncollected and refused mail at the file's ordinary rate, or write the 28 rewritten items another way, so that the only uncollected mail among them does not sit on second orders.

**Answer blocks** (`submission-writeup`):
3. Step 1 sub-step 3: replace "2,353 and 1,719 ... takes no dwelling off". Use "1,784 and 1,572 come off and 2,323 and 1,698 left after, Vzhodna Slovenija class 40". Add it as a tempting wrong approach, pinned by the new circular sentence.
4. Step 1 sub-step 3: UNKNOWN agreement is 251 of 279. Alternatively, state the comparison set that gives 250 of 278.
5. Step 2 sub-step 2 and wrong approach 1: the consent check is 2,512 of 2,512 arriving households. Alternatively, state the unit that gives 2,005.
6. Step 1 sub-step 1: state the figure struck in the quick reading (6,046 and 4,938 findings, which give classes 29 and 33).
7. Combine: name the nearest admitted approach, the addresses-file-only form at 340,134 (55.5 dwellings above the ZS limit), beside the placement-forms sentence.
8. Optional: state the two lacked rules (a one-dwelling return matches any dwelling number at its address; a late arrival at a one-part address whose dwelling number the register lacks counts), so that 1,278 / 1,134 rebuilds exactly.
9. After fix 1: state in step 1 that statements date a leaving by the month they name, and give the figure for dropping them (1,690 / 1,431, VS class 40) as a ruled-out approach.
