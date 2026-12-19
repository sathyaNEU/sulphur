Verdict: REVISE

Mode: design, siblings (task22, task23, ag_task2), 2026-12-19, re-review
Re-review: four items from the first review (2026-12-19) are closed.
- Item 1: step 2 is now a linkage with no shared key (arrivals with no dwelling number placed from evidence), and task457's vintage lesson is gone.
- Item 3: the collisions are settled. ag_task2 keeps "count each unit once" on step 3, and step 1 uses no drawn or clean subset.
- Item 4: no public table ids or release dates; the campaign report states what its shares are.
- Item 5: the deliverable is the Directorate's settlement statement in Word, framed as its own reconciliation.

Item 2 is answered in a form that opens a new problem: step 1's hardness now rests on an unpinned reading. Step 2 adds a second unpinned fork.
Siblings: no deciding lesson is shared with task23 or task22 any longer. Step 2's placement settled from third records (the consenting owner, later counter records) is linkage with no key, like task22's step 2, but the device differs: task22's key is a point name reissued and renumbered over time, this one is a dwelling number that was never posted. Not a collision.

## 1. The path in my words

The Directorate reconciles each cohesion region's provisional count of occupied dwellings to the settled count and reads the reserve class of the amount due.
- **Step 1** goes through every dwelling the inspection campaign reports as found without a registered resident. The solver weighs why each visit was made and what the visitor could see months after 1 January, and keeps a dwelling only when not-living-there reaches back to the reference date for every person registered there. Striking everything the campaign found is wrong (about 5,900 and 4,800). So is striking only where a decision states a date on or before 1 January (about 1,150 and 980). The golden is about 2,050 and 1,760.
- **Step 2** places each household that arrived at an apartment building with no dwelling number. The solver uses the moves around it, the household codes, the consenting owner and later counter records, and counts a dwelling only when it goes from no registered households to some, or the reverse.
- **Step 3** closes the 2025 stock account with every physical event once.

The three items are booked in the Directorate's reconciliation order, then the amount per dwelling is applied and the class read off.

## 2. The recipe test

- **C1.** No estimator and no recovered parameter; the results are counts reached by judging case files, placing households and pairing events. **Clear.**
- **C2.** Two regions, written as the Directorate's own annual reconciliation with each dwelling booked once. The client kept the reserve classes. **Clear.**
- **C3.** **Clear.**
- **C4.** No sample, no subset, no mix re-estimated, no visit intensity modelled. **Clear.**

## 3. The client's two questions

1. *Did I generate the data the answer depends on, using a formula I chose?* **No.** The policy values are round numbers fixed apart from the records, and core.py reports where each region lands.
2. *Does the winning model come from a contest I set up?* **No**; no model is selected.

## 4. Steps of different kinds

| Step | The work it really is | Named method |
|---|---|---|
| 1 | compare or attribute: each campaign finding attributed to register error on the reference date or to something else the visit turned up | none |
| 2 | link: households placed in dwellings with no shared key | none |
| 3 | count through an account: physical events paired across four registers and the account closed | none |

Three kinds of work, no estimate. Steps 2 and 3 are genuine.

Step 1's hardness depends on one reading. The circular says "the register stands unless verification has established otherwise as at the reference date". The cautious route (strike only where a decision dates the finding on or before 1 January) is a defensible reading of "verification has established as at the reference date". If it stays defensible, it is a second answer across the line. If the circular pins that the case file's dated facts establish the date whether or not the decision states it, the cautious route goes and the card's own fix ("date each finding to the reference date", see section 6) becomes the golden. What is left is reading codes ("not collected" is not "moved", "nobody at home" is not "empty"), which the code list settles: data semantics, which fails the clean-data test. As written, step 1 is either an unpinned definition or a closed card, and that is the unpinned-definition trap the guide warns about. **This sinks the task as written.**

## 5. The setting

This is the client's kept question. The note records that it is not to be submitted on the same day or in a batch with task23, task19 or task5. **Clear on that condition.**

## 6. The lesson

- **Step 1** sits beside the overused "today's register used for the past" card. The visit shows the dwelling in 2026, and the golden dates each finding back to 1 January. The note's only defence is the cautious route, and that defence lasts only while the reading stays open (section 4).
- **Step 2's** lesson (occupancy counted at the address when the unit is the dwelling) is not spent on file.
- **Step 3's** lesson (an event in two registers counted twice; a change of use booked as a new meaning) is the batch's one count-once step, and it stays here.

## 7. Real data and our own resemblance (C5)

The earlier tells are closed: no public table ids or release dates, no pack total presented as a published figure, the campaign report says what its shares are, and the deliverable is a settlement statement in Word with a dwelling list. The remaining check is for pack mode: the "about" row counts must come out unround.

## 8. Siblings

- **Work kinds:** compare, link, count. task22 is estimate, link, count; task23 is estimate, compare, link.
- **Data devices:** case files dated after the reference date, numbers never posted, and events in several registers. None is shared on a deciding step.
- **Answer shape:** a class per region, from a reconciliation. The others are a finding with a bay list and a top tender.

## What the author must change

1. Settle step 1. In the circular's business words, pin what "established as at the reference date" means, so the cautious route is no longer defensible. Then either give step 1 a way to go wrong that survives the pin and the card's fix, with its figure: for example, case files whose dated facts conflict, where the golden has to hold across every defensible weighing, with the spread inside the class margin. Or make step 1 the light step (about 20) and carry the call on steps 2 and 3 in a pairs profile, where any two hard steps lost earn 45 or under.
2. Close step 2's fork. Remove "or carry the range". In the circular's business words, pin what the settlement does with a household whose dwelling the records do not establish (for example, that no dwelling is counted as newly occupied on it), and have core.py show that the residual candidates cannot move a graded figure outside its band.

## What is working

Steps 2 and 3 are real linkage and reconciliation on the offices' own records, with no estimator and no subset. The collision with task23 and task457's vintage lesson are both gone. The pack no longer imitates a published release. The bridge is the Directorate's own reconciliation, written as a settlement statement.
