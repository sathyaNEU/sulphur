Verdict: REVISE

Mode: pack re-review after one fix pass on the REVISE of the same day (items 1 to 9). Cut pack as of commit 0ae21ff5
(target/ and target.zip, 23 entries, byte-identical to target/), generator/core.py, realism_scan.py. 2026-12-19.
Reviewer: send-back reviewer, cold. Read: the six send-backs, the 12-13 audit, the 12-17 notice, closed-recipes.md,
the shipped ledger, the portfolio digest (--skip ag_task2), prompt.txt, the note's Solving path, Independent steps
and the World and Files lines, generator/core.py, the target/ file list and row counts, the realism scan, and
recomputations on the shipped files (weekday and holiday profiles per office clock, cut dates against names and
stamps, cadastral code order, number years, round counts, the campaign report against the visit log, the finding
rate by order basis and unit, authors in bodies and properties). Not read: cards, vocab, precedents, Stump core,
submission.md, other builds' notes or cores.

Siblings: task22 and task23 (both DRAWING, redrawing on new questions). Neither is near this design on the record
available to me; see section 8.

## 1. The path in my words

The Budget Directorate paid each cohesion region's 2027 advance on 94 per cent of a provisional count of occupied
dwellings at 1 January 2026. The Statistical Office now settles that count line by line in the circular's statement.
Step 1 takes the 6,046 and 4,938 dwellings the Inspectorate's campaign reports as "no registered person found". For
each one it brings together the referral item, the administrative unit's procedure and every call in the visit log,
and keeps a dwelling only where every person registered there is shown gone before the reference date: 2,096 and
1,778. The rest are departures after the date, a state seen only on the day of the visit, records that disagree,
persons who appeared, persons already struck, or a second order. Step 2 takes the postings of three offices made
after the provisional reading. It places each arrival that was posted to a multi-dwelling building with no dwelling
number into a dwelling, using the household's later counter record or the consenting owner's only part, and only
then counts dwellings that went from no registered household to some, or from some to none. Step 3 carries the
dwelling stock from last year's settled annex through 2025, pairing each physical event across the cadastre change
log, the completions returns, the municipal decisions and the accommodation register so that it counts once. It
closes the account against the cadastre frame and reads which of the differences carried registered residents. The
three counts go into the statement, and EUR 450 per settled dwelling less the advance falls into a reserve class.
Nothing is fitted. Every result is a count of dwellings reached by reading, linking and pairing records.

## 2. The recipe test

- **C1.** Closest: this build's returned version (fac646a6: prior-shift EM, leave-out, ICA against tiers), the
  approved task6, and the approved ag_task5 (capture-recapture on two registers). The statement's three lines still
  add into a formula binned into classes, as the client asked when it said to keep the question and the tiers. What
  makes C1 C1 is absent: no step's golden runs an estimator, and no stream carries one structure a method recovers.
  core.py's step1_world, step2_world and step3_world draw records, and the goldens are counts over them
  (step2_counts, step3_counts). Not matched.
- **C2.** Closest: ag_task1 and task33 (returned), and the in-flight coded-unit builds. Here there are two regions,
  not a grid. There are no TEST, DRAFT or replay rows, one date format per file, no distractor named as excluded, and
  each dwelling is booked once. Not matched.
- **C3.** No shipped document or core path states a criterion by which a model wins. Not matched.
- **C4.** No visit intensity is modelled and no mix is unmixed or re-estimated. The campaign is non-random, now
  visibly so (section 7), but no step extrapolates from it. Not matched.
- **C5.** See section 7. This is the one remaining open point, and it is not at the return level.

## 3. The client's two questions

1. *Generated with a formula I chose?* No. No outcome column is written from a form a golden fits. The step 1
   finding now follows from the order's basis, the day the household left and the day of the call
   (`found = left < day`, core.py line 185), which is how a visit finds nobody. One caution: core.py line 133 and the
   note say the campaign's waiting times were "set so that the findings split as this world was first drawn", that
   is, tuned after the repair to keep step 1's counts where the class margins were fixed. That is not a fitted form,
   but it is a second place where a margin was designed. The note's sentence "the margin is designed in one place
   only" is therefore not true as written (change 3).
2. *A contest the author set up?* No. No step selects a model. The rival routes are ruled out by the dated facts,
   the household's own later record, and the account that must close.

## 4. Steps of different kinds

- **Step 1** (20, the lighter step). Count under a filed definition on messy records, with an attribution of the
  report's total across three record systems per dwelling. Named method: none.
- **Step 2** (28, hard). Link: households to dwellings with no shared key (address grain against dwelling grain).
  Named method: none.
- **Step 3** (27, hard). Count through an account closed from an opening stock, with events paired across four
  registers. Named method: none.
- Named-method steps: 0. Kinds: three, with no estimate step.
- Standing condition: step 1's short route alone files 29 / 33 against 36 / 39. A missed call is never credited to
  step 1 in the Valid Stump answer.

## 5. The setting

This is a public finance settlement of a transfer on a register count, the question the client told the author to
keep. It is not the saturated reliability benefit-cost setting. In our own portfolio it sits beside task19 (READY,
a grant determination on register populations) and task5 (READY, staffing on a population account). ag_task2 is
the one the client asked for. The batch condition of the last review stands (change 5).

## 6. The lesson

The call turns on step 2 (occupancy at the address grain against the dwelling a household is placed in) and step 3
(the frame taken as the stock against an account closed from the settled opening stock). Neither is spent. On file,
task457 grosses up a record that could not see part of the period, task39 conserves balances, and task40 merges
identities through redirects; none of them places households or pairs physical events across registers. Step 1's
lesson (a finding describes the day of the visit, not the reference date) is new, and it is the light step.

## 7. Real data and our own resemblance (C5)

Checked on the cut pack, item by item from the last review:
- **Item 2, cuts: fixed.** The change log's last posting is 30 November 2026 (stamp 1 December), and the
  accommodation register's last deregistration is 26 November. No record, stamp, zip entry or document property is
  after 11 December 2026.
- **Item 3, cadastral codes: fixed.** KO codes now run geographically: Odranci 64 to 68 and Murska Sobota 126 to 142
  at the low end, Maribor 276 to 333, Celje 811 to 843, Ljubljana 1714 to 1830, Kranj 2034 to 2069, Koper 2494 to
  2528. The correlation with municipality code is minus 0.18.
- **Item 4, numbering: fixed.** 0 of 42,058 referral numbers and 0 of 32,298 procedure numbers carry a year other
  than the year lodged or opened.
- **Item 5, round counts: fixed.** The household placement has 867,863 rows and there are 313 reversals. The
  realism scan reports 0 FAIL and 0 WARN.
- **Item 6, the monthly table: fixed in substance.** It reproduces exactly when each order is counted in the month of
  the call that recorded the finding: Zahodna February 2,040 / 509 to October 2,840 / 737, summing to 6,046, and
  Vzhodna summing to 4,938. The table's footnote says so. However, its heading ("By month of the last call") and the
  annex's line ("Visits counted in the month of the last call of the order") are literally false for 6 orders, whose
  last entry is a statement taken in November (3 in each region). Section 3 says an inspector calls "up to three
  times", while the log numbers statement entries as calls 4 to 8 (1,606 rows). A solver who checks the report
  against the log meets both points.
- **Item 7, the audit's non-randomness: fixed, and well.** Referral orders find nobody 67.6 and 67.4 per cent of the
  time, against 7.5 and 6.7 for area orders. Within referrals, owners' notices find nobody 80 to 81 per cent of the
  time against 58 per cent for returned mail. The referral share runs from 4 to 100 per cent across 58 units, and
  the report's section 1 ("a large part of the visits made on referral found nobody") is now true. core.py draws this
  from the process (the item's lag after a departure, whether the cause holds, the call day), not from a label.
- **Item 8, staff: fixed.** Blanka Kosi no longer edits Office files (the completions returns are Jani Erjavec's,
  last edited by Sandi Rus). The report, the note and the 2025 annex name their author in the body, matching the
  properties. The circular is signed by the division head named in its properties.
- **Item 1, office calendars: half fixed, with a new signature.** Weekend and holiday office dates are gone from
  every file: 0 weekend and 0 holiday in procedures opened and decided, appeals, municipal decisions and effective
  dates, referrals lodged, cadastre postings, civil batches, counter postings and inspection calls. Event dates
  (departures, transactions, events on the change log) still fall on any day, as they should. But the weekend and
  holiday mass was moved onto the adjoining working day instead of being drawn on working days:
  - Mondays carry about three times an ordinary weekday in every office file. Median per day, Monday against
    Tuesday to Friday: counter postings (UE) 1,192 against 398 to 409, all within the counters' 08:00 to 16:00
    hours; municipal decisions 9 against 3; cadastre postings 28,258 against about 9,300 in total; procedures opened
    13,791 against 4,245 to 5,291; referrals lodged 14,535 against about 6,200; accommodation registrations 7,694
    against about 2,800.
  - The working day after a holiday carries four times: counter postings on Tuesday 7 April are 2,191 and on Tuesday
    28 April 2,355, against about 540.
  - Inspection calls are doubled on Fridays (median 727 against about 425, with first calls 16,106 against about
    8,000) and on the working day before a holiday (Thursday 30 April 901, Friday 3 April 877).
  - A counter cannot take Saturday's arrivals on Monday at three times its weekday rate inside the same opening
    hours, and municipal decisions are not signed in Monday triples. Anyone who counts by weekday, the first check
    the last review ran, sees a generator that drew calendar days and shifted them. The one place a Monday surplus is
    natural is e-filing posted by a clerk after a weekend. There the known remainder (no weekend posting) is right
    as it stands.
- **Known remainder, owners' notices as uncollected mail.** The pack's referral items are internally consistent by
  referrer (OWNER with OWNER_NOTICE, POST with RETURNED_MAIL), so I could not locate the few mis-written items. An
  owner's item recorded as the post's NOT_COLLECTED code is a dated fact of the wrong kind on a step 1 case file, so
  it should be written as what it is.
- **Unchanged, still right.** Municipality codes are real and tax-number check digits are valid. Each file has one
  date format, and column names belong to the exporting systems. There is no residue in any shipped file or property
  (no version label, script name or "golden"), and metadata.json's title carries none. The governing text is a DOCX
  circular, not a charter, and no document names a distractor. The deliverables are a Word statement and a CSV.
- **Pace.** The redraw, the core, the pack and two fix passes all landed on 2026-12-19. That is a reason for change 5,
  not a pack defect.

## 8. Siblings

task22 and task23 are DRAWING on new questions I have not read, and the digest still shows their previous lessons.
On those lessons, no sibling shares an insufficient analysis, a work-kind sequence, a data device, a genre or an
answer shape with this build on a step the call turns on. Two conditions carry over to whatever they redraw into:
- Neither may make its deciding step "the record's own unit is not the unit counted, reassign it". That is step 2's
  lesson here.
- Neither may ship an official report whose headline figure is the tempting wrong route. Here that is step 1's
  device, and its short route moves both classes.

## What the author must change

1. **Draw office dates on working days. Do not shift calendar-day draws to the nearest working day.** Counter
   postings, procedures opened and decided, appeals, municipal decisions and effective dates, referrals lodged,
   cadastre postings, accommodation registrations and inspection calls should each be drawn from their office's
   working days with a flat or mildly varying weekday rhythm. Weekend arrivals walk in through the following week.
   Leave Monday's catch-up only on the e-filing channel. Do the same for core.py's LAST_WORK uses (lodged, item) and
   the build's writer. Afterwards, no office file's Monday, Friday, or day before or after a holiday may sit above
   about 1.3 times its weekday median. Re-run core.py and show that step 1's split and classes 36 / 39 hold.
2. **Make the report say what its tables count.** Retitle "By month of the last call" and Annex 1 as the month of
   the call at which the finding was recorded, or count the 6 November statement entries. Either say in section 3
   that a statement is logged as a further entry after the calls, or number statements apart from calls 1 to 3.
3. **Write the margin as it was made.** The note (and any block that repeats it) says the margin is designed only in
   the circular's three values, yet core.py tunes the campaign's waiting times so that step 1's counts stay put.
   State both, or untune the waits and re-cut the policy values once. Do not tune further.
4. **Write each referral item as what it is.** An owner's or landlord's notice is never carried with the post's
   NOT_COLLECTED code, including on a second order.
5. **Portfolio condition, standing from the last review.** Do not upload on the same day as task22 or task23, nor in
   a batch with task19 or task5. Route task19 and task5 to a send-back review against ag_task2 before either is
   submitted. No core F-ids and no "v9" on the platform title or in the paste.

## What is working

- The solving path is new in the way the client asked. It is register records with their own mess, three steps of
  three kinds, no estimate, no named method, and a count that exists before any method. A falsification check (the
  stock account must close) rules between readings without scoring the target.
- The repair to item 7 is the right one. The audit's non-randomness is now a property of the process (an owner's
  notice finds nobody four in five times, an area sweep one in fourteen), the report's own sentence is true, and
  the step 1 lesson (a finding describes the visit's day, not the reference date) is carried by the records rather
  than a label.
- Every identifier a Slovenian register worker would check now passes: real municipality codes, cadastral
  municipalities in their geographic order, year-correct case numbers, and valid tax-number check digits.
- Cuts, stamps and authorship are consistent across organisations. The report reproduces from the log on the
  definition it gives. The scan is clean, and target.zip matches target/.
- The two hard steps each move both regions' classes on their own, and the defensible forms stay well inside the
  nearest limit.
