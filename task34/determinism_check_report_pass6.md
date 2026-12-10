# task34 determinism check, pass 6 (prompt change only)

In-house replay of the platform's Holistic Audit v6 in determinism mode (Step 0, Part A, Part B), 2026-12-10.
Workspace `/tmp/holistic-task34-determinism-io241drz`; manifest md5s: prompt.txt 9f6a3d3139af0b784c75088ca1b0bfbf,
target.zip 9a47fcf63b06015dad2cea3e3c73b0a3 (same as pass 5), submission.md 0c9ecd86918ff7456b1391ae45fba3fd. All 11
input files are byte-identical to pass 5 (md5 per file compared). The audit prompt differs from pass 5 only in the
prompt paragraph and in four block passages (step 2.4's 18-to-5 sentence, step 3.3's "restriction" clause and Green
quadratic sentence, wrong approach 2's industry-code flags); each of those new claims is recomputed below.
Pass-5 cells, base fit and performing set (`/tmp/holistic-task34-determinism-vjlldiea/work/`) are reused; new
scripts are in `/tmp/holistic-task34-determinism-io241drz/work/`.

**Verdict: DETERMINISTIC.** **Disposition: FIX_NOW** (one answer-block edit). No SEND_BACK finding.

## What the prompt change opens, and where each definition is now pinned

The prompt (731 characters) no longer states the weighting or the settings. Each definition the call needs is still
pinned by a quoted line in `credit_risk_policy_CRP-07_allowance.pdf`, the document the prompt invokes as "our
allowance policy" (its title: "Expected credit loss allowance: lending books and staging"):

| Definition | Pin (quoted) |
|---|---|
| Weighting of the default rate and the approval rate | 4.2 "its twelve-month default rate for the calendar year that follows, weighted by the balances of its loans performing at the balance date, is more than one and a half times the approval rate of those loans, weighted the same way" |
| The balance a default counts at | 3.4 "the share of the balance its performing loans owe at the balance date that is owed by loans reaching default during the year, each counted at the balance it owed on the balance date, whether or not it later cures. A loan repaid during the year, or reaching the end of its term, stops counting in the month it does so." |
| 2027 settings | 4.4 "Interest rates, the trade-weighted exchange rate index and price indices are held where they stood at the balance date." |
| Window | prompt "its default rate for calendar 2027"; 4.2 "the calendar year that follows" |
| Population | prompt "our lending books" with 1.1 "It applies to the six books in section 2. Home lending and overdrafts ... are outside this policy" (the register holds only the six books); 3.2 performing; 3.4 and 4.2 "loans performing at the balance date" |
| Basis | prompt "as close to what the year will bring as the record honestly supports"; 4.4 "the bank's best estimate from its own record, as close to what the year will bring as the record honestly supports" |
| Approval rate | 3.3 "as held in the approval_rate_pct field of the loan register" |

The prompt and the policy agree on every point; neither contradicts the other. The prompt's paraphrase ("the rate its
loans were approved at") is a looser form of 4.2, not a rival rule.

## Readings the new prompt allows, run in code

Golden route as reproduced (balance-weighted, Dec 2026 balance): ED 5.27, ND 3.10, TB 3.82, AS 3.31, GR 3.34,
OP 3.67 (blocks 5.28, 3.11, 3.82, 3.32, 3.34, 3.67; same offset as pass 5's accepted reproduction).

| # | Reading (source: choice point opened by the dropped sentence unless noted) | Figures | Call | Pin |
|---|---|---|---|---|
| 1 | Default rate by loan count, not balance | ED 4.70, ND 2.82, TB 3.43, AS 2.96, GR 3.38, OP 3.70 | same three move | 4.2, 3.4 (TB 3.43 leaves its band 3.46 to 4.08, so pinned, not banded) |
| 2 | Line from the unweighted mean approval rate of performing loans | lines ED 4.13, ND 3.57, TB 4.68, AS 2.61, GR 4.24, OP 3.43 | same | 4.2 "weighted the same way" |
| 3 | Line from every loan the book wrote (register, unweighted / amount-weighted) | OP 3.459 / 3.459, AS 2.653 / 2.654, ND 3.685 / 3.686, ED 4.20 | same | 4.2 "those loans" |
| 4 | Line from loans written in 2026 only | OP 3.461, AS 2.663, ND 3.665 | same | 4.2 |
| 5 | **Default counted at its balance in the month of default** (annuity at 9 per cent, linear, or prior month) | OP 3.18 to 3.32, AS 2.78 to 2.92, ED 4.33 to 4.56, ND 2.61 to 2.74, TB 3.21 to 3.37, GR 2.91 to 3.04 | **flips: OP stays, set becomes ED and AS** | 3.4 "each counted at the balance it owed on the balance date" (quoted pin; does not count) |
| 6 | Default rate over every loan in the book during 2027, new 2027 lending included | not computed: no file holds 2027 originations | n/a | 3.4 "the balance its performing loans owe at the balance date" |
| 7 | Index forecast instead of held: 12-month trend continued | TB 4.05, AS 3.62 | same, inside bands | 4.4 |
| 8 | Index reverting to its 2019 to 2026 mean (69.02) through 2027 | TB 3.70, AS 3.13 | same, inside bands | 4.4 |
| 9 | Dollar effect frozen at its December 2026 move (0.0835) rather than the index held | TB 3.38, AS 2.72 | same (AS 2.72 over 2.64; both below band) | 4.4 holds the index level, not the lagged move; a reading only (no defensible analyst freezes observed lags) |
| 10 | Calendar conditions: mean of 2025 and 2026 / mean of all years / 2024 held | OP 3.61 / 3.64 / 4.09; GR 3.29 / 3.32 / 3.73; AS 3.26 / 3.28 / 3.69 | same | 4.4 balance-date conditions (2026); the 2024 hold is ruled out, the others are inside bands |
| 11 | Early repayment 0, 1.05, 1.15 per cent a month | OP 3.91 / 3.68 / 3.66, AS 3.51 / 3.32 / 3.30 | same | 3.4 "stops counting"; zero prepayment breaks 3.4 |
| 12 | Age bins 1, 2, 4, 6 months | OP 3.68 / 3.68 / 3.65 / 3.57; GR 3.37 / 3.36 / 3.29 / 3.13 | same | likelihood test (pass 5); six-month bins refused |
| 13 | Fit from 2020, 2021, 2022 | TB 3.83 to 3.91, AS 3.24 to 3.32, OP 3.68 to 3.70 | same | inside bands |
| 14 | Dollar window 18 to 5, 19 to 5, 18 to 4 (block step 2.4) | TB 3.69 / 3.68 / 3.56; AS 3.16 / 3.15 / 3.00 | same, inside bands | admitted windows |
| 15 | Consumer-book curve only | GR 3.35, OP 3.67 | same | valid route 4 |

Only row 5 moves the call, and CRP-07 3.4 rules it out by name. Under the old prompt the dropped sentence ("weighted
by the balances of the book's loans still performing at that date") only partly covered this point; 3.4 was always
the governing line and still is. Note for `/fix-determinism`, not a finding: OP's margin (3.67 against 3.44) rests on
3.4's clause, so a run that misreads 3.4 loses OP. That would be a misread of a quoted pin, not an analytical miss,
and it does not count toward not_pinned.

## Prompt-instruction replay

| Sentence | Literal solver | Golden |
|---|---|---|
| "Under our allowance policy a book moves when its default rate for calendar 2027 is more than one and a half times the rate its loans were approved at." | applies CRP-07 4.2, strict inequality | same |
| "each book's rate has to come from the record to date, as close to what the year will bring as the record honestly supports" | estimates from the ledger, register and summary, with the policy's held settings | same (4.4 index held at 80.33) |
| "lead it with the decision and a chart of each book's 2027 rate against its line" | workbook opens on the decision and chart | blocks: "Opens on the books that move, with a chart of each book's 2027 rate and range against its line" |
| "The year-end staging run loads a CSV with one row per book. Each row needs the 2027 default rate in per cent with the range you'd stand behind, the approval rate, the line and whether the book moves." | six-row CSV with those five fields | blocks: `book_staging_2026-12-31.csv` "One row per book: the 2027 default rate with its range, the approval rate, the line at one and a half times it, and the decision" |

No sentence points away from the golden; no departure. Deliverables match: the prompt asks for a spreadsheet and a
CSV; the blocks name `lifetime_staging_review_2026-12-31.xlsx` and `book_staging_2026-12-31.csv`, and the graded
asks sit in the CSV (item 1 a to f), where the prompt puts them. (The golden ZIP itself was not opened, per isolation.)

## New block claims, recomputed

- Step 2.4: window 18 to 5 gives TB 3.69 and AS 3.16 (blocks 3.70, 3.17) with log-likelihood 0.38 above 18 to 6
  (blocks 0.44). Same offset as my base (AS 3.31 against 3.32); reproduces within my cell build. Admitted either way.
- Step 3.3: Green's quadratic tilt, likelihood ratio 2.82 on 2 df, p 0.244 (blocks 0.25); carried past its oldest
  loan (age 15) 4.88 (blocks 4.84), capped at 15 gives 3.37 (blocks 3.36). Reproduces.
- Wrong approach 2: flags from the register's ANZSIC class (exporting processors and wholesalers +1, importing
  classes -1, support, timber, other goods, commission and leasing 0) give TB 3.356 and AS 2.525 (blocks 3.36,
  2.53). Reproduces.

## The audit's lines

- **Step 0:** answer present; inputs belong to the task (the six books, the branches, the floods, CRP-07 all in the files).
- **correctness:** reproduced (pass-5 reproduction reused; prompt change touches no computation).
- **figures_checked:** the six 2027 rates, the six lines, the call, the three new block claims, rows 1 to 15.
- **mismatches:** none beyond rounding of the cell build (above). One completeness gap: finding 1.
- **decision_reproduces:** yes, ED, AS and OP move; ND, TB and GR stay.
- **determinism:** pinned.
- **unpinned_forks:** none. Row 5 (balance at default: OP 3.18 to 3.32 against 3.44, set ED and AS) is pinned by CRP-07 3.4.
- **margin:** nearest approach OP 3.61 (blocks' 94 forms) against lines 3.43 to 3.46 across rows 2 to 4; gap from
  the golden 3.67 to 3.44 is 0.23, twice the OP variant spread (3.61 to 3.69) is 0.16: not thin.
- **seeds:** no random step in the blocks.
- **giveaways:** none; CRP-07 states rules and no figure; the prompt names no method or file.

## Findings

1. **FIX_NOW (answer blocks, completeness).** The prompt asks each CSV row for "the approval rate", and the written
   answer never states one (the Combine gives only the lines). Part A step 2 counts an asked figure with no value as
   incomplete. Add to the Supplementary Questions block, under `book_staging_2026-12-31.csv`, a second item:
   "Each book's approval rate, balance-weighted over its loans performing at 31 December 2026 (CRP-07 section 4.2),
   and its line at one and a half times it: Eastern district 2.76 (line 4.14), Northern district 2.41 (3.62), Trade
   business 3.14 (4.71), Agri services 1.76 (2.64), Green 2.83 (4.25), Online personal 2.29 (3.44)." Recomputed:
   lines 4.142, 3.617, 4.710, 2.643, 4.249, 3.436. These are lookups, so the item should sit with the small asks,
   not with a step. Also in item 1, call each "band" "the range we stand behind" to match the prompt's word.

No other finding. Fix: where solution (the Supplementary Questions block only); prompt and input files: none.
