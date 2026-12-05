# leak check, task29

**Verdict: REVIEW.** 17 files read, 33 golden figures and 1 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: reflex, closed, recorded, branch, online, broker, confirmed, income, comparison, retail, introducer, approved, reference, checked, referred, referrals, underwriter, convention, inside, applicants, funded, identity, underwriters, lineage, nothing

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `credit_policy_2024.pdf`: golden figure 4.4 appears: ...which time-stamps allocation and decision in UTC. 4.4 Starter Loan: every declined referral is offered...

## 4 design-note vocabulary (REVIEW 5)
- **REVIEW** `credit_policy_2024.pdf`: 15 of 25 stump-paragraph terms appear (closed, branch, online, broker, income, comparison); read whether the document names the move
- **REVIEW** `fraud_operations_procedure.pdf`: 6 of 25 stump-paragraph terms appear (closed, confirmed, approved, reference, inside, identity); read whether the document names the move
- **REVIEW** `income_verification_standard.pdf`: 8 of 25 stump-paragraph terms appear (branch, broker, income, comparison, retail, introducer); read whether the document names the move
- **REVIEW** `lending_standard_2027.pdf`: 12 of 25 stump-paragraph terms appear (closed, recorded, branch, online, broker, income); read whether the document names the move
- **REVIEW** `risk_appetite_statement_2027.pdf`: 7 of 25 stump-paragraph terms appear (branch, online, broker, income, comparison, retail); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 17 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Reader: one `leak-reader` on a fresh scratch copy of `prompt.txt` and `target/` (target.zip of 2026-12-05, the cut gates.py --full passed), 2026-12-05. It read every document in full and sampled every table; it solved nothing.

1. Method announced: the Lending Standard 2027 sections 3, 4.1 and 6.2 and the Risk Appetite Statement sections 3.1 and 3.2, quoted. They file the population (first applications 1 January 2024 to 30 November 2025, repeats under policy 2.4 out), the two income tests, the default definition and the fraud exclusion. These are the estimand, filed at authority as the WHAT; no sentence says how to estimate the declined referrals' outcomes, the uninvestigated fraud or the introducers' income on the verification basis. Ruled harmless.
2. Candidates ranked: none (the monitoring workbook's rank ordering is by score decile on the servicing flag, not by channel).
3. Helper-only file: none; every file has an organisational purpose.
4. Answer leak: none; no file states a channel rate or a channel's position against its line.
5. Literal reading: a channel's rate is genuine accounts in default over the applications the Standard approves in that channel, fraud out of both, at or above a line counting as over. That is the golden's estimand (closure table rows 1, 2 and 6), not the hurried figure.
6. One thing: none. The reader names four separate parts that need real work (income on the verification basis, the outcomes of the newly approved, fraud the register never opened, outcomes split across two loan books) and finds no sentence or file that settles most of it. Parts it reads as rule-following (the re-decision rules, the trigger and limit test, the definitions) are the filed estimand, applied by every route alike.

REVIEW lines:
- `credit_policy_2024.pdf`, answer-figure sweep: harmless. The flagged number is a section number ("4.4 Starter Loan"); the reader found only the old policy's parameters (45 per cent, 560, 620, 120 days, the loan scope), all restated in the Standard.
- `credit_policy_2024.pdf`, stump vocabulary (ruled in the main thread): harmless. It describes the 2024 process (score bands, referral to the Credit Hub, file checks, the Starter Loan offer, repeats closed undecided) and names no estimation move.
- `fraud_operations_procedure.pdf`, stump vocabulary: harmless. It files the two investigation triggers and the outcomes; it says nothing about fraud outside the triggers.
- `income_verification_standard.pdf`, stump vocabulary: harmless. It says introducers evidence income through their own process; it gives no size and no way to put them on the verification basis.
- `lending_standard_2027.pdf`, stump vocabulary: harmless. The rules and the estimand, no method.
- `risk_appetite_statement_2027.pdf`, stump vocabulary: harmless. The definitions and the lines table, inputs to every route.

Realism notes from the reader, each checked in the main thread:
- `branch_network.csv` listed without a year: its save time is 30 September 2026, inside the six months a directory listing prints as a time; the other files are saved December 2026 and January 2027. A reference list refreshed at the quarter end. Harmless.
- The monitoring workbook's stability index (0.0002 to 0.0007): computed from the shipped applications against 2024 Q1. The channel mix does drift (branch 27.3 to 23.6 per cent of first applications, online 14.9 to 18.5) but the channels' score distributions sit close together, so the scorecard's population barely moves. A distractor; harmless.
- The rank-ordering sheet's uneven bottom deciles: computed from the booked loans on the servicing flag, which keeps fraud in. A distractor; harmless.
- Credit Policy 2024 section 4.1 ("Underwriters do not choose or swap referrals") and the rota: a fact about how referrals are allocated, as a real credit policy files it. It names no comparison and no estimate; the analyst still has to see that the declined referrals' outcomes sit on another product and fit the two books' ratio. Harmless.
- The introducer register's status and onboarding dates: drawn independently of every introducer's convention in the generator; no pattern to find. Harmless.
- Lending Standard 6.2 reads procedural: it is the Standard's impact clause, defining the reference applications the effect is assessed on (the estimand), as a board paper would. Kept.

Verdict: no leak; nothing to fix.
