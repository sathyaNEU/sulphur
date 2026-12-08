---
name: approve
description: The author's sign-off on a built task. Checks the heart of the stump against every card and ledger row for a template or a duplicate, re-runs the surface screen, refuses a LEAK, and on PASS records the approval in pipeline.json and brings the fingerprint card up to date.
argument-hint: taskNN
effort: medium
---

# /approve

The author is signing off the build named in `$ARGUMENTS` before it is uploaded to the platform. Resolve a bare number or
`taskN` to `taskN/` at the repository root (the folder holding `CLAUDE.md`); if nothing is named, ask and stop.

Run these in order and stop at the first failure:

1. **The heart check.** `python3 .claude/skills/fingerprint/guard.py heart <task>`. It reads the
   card's `driver`, `driver_concrete` and `stump` and compares them with every card's driver, every
   lineage driver, every card's stump sentence and every shipped-ledger row, then runs the full
   structural check (the standing bans in `stumping`, the same-puzzle and same-driver tests, names, furniture).
   Exit 1 is a BLOCK and the command stops there: relay the nearest builds it printed and the axis
   to redraw. A WARN is relayed with the one-line differentiation the design note carries, or the
   lack of one, which is a finding.
   If the card's `stump` or `driver` is empty, fill it from the design note's results chain first (the driver: the
   chain's hardest move with the domain nouns stripped; `guard.py validate <task>` afterwards), because a card with
   no heart cannot be checked. A card drawn from 2026-11-09 also needs `answer_shape`, `weight` and
   `chain_signature`.
2. **The surface screen.** `python3 .claude/skills/fingerprint/guard.py surface <task>`. A promoted
   pair is a rename or a regeneration, not an approval.
3. **The paper gate, the effort test and the prompt gate.** `python3 .claude/skills/stumping/precut.py <task>`
   exits 0 on a build designed under the current skill (it runs `voice-check.py` on `prompt.txt` and `effort.py`
   on `generator/effort.json`). A build cut under the retired single-deep-step design shows the `doctrine` WARN:
   say plainly that the client returns that design since 2026-11-09 and that it should be re-rooted to a results
   chain before upload; the author decides. Then the answer blocks' form: `python3
   .claude/skills/submission-writeup/steps_block_check.py <task>` exits 0 (the form of 2026-12-07: no Critical
   Components, three or more `Independent step N` sections each ending on its result, no step using another's, the
   Alternative Answers / Paths box), and `stump_block_check.py <task>` exits 0 once both responses are saved. A FAIL
   stops the approval: the client approves only tasks in this form.
4. **The leak report.** `<task>/leak_check_report.md` must exist and its verdict line must not read
   LEAK. If it is missing, run `python3 .claude/skills/leak-check/leak.py <task> --quiet` and read
   the verdict. REVIEW passes only if every REVIEW line is answered in the design note; say which
   are not.
5. **The design note's results chain.** `DESIGN_NOTE.md` carries `## Results chain`, `## Hidden factor record`
   and `## Effort test`, and the effort table agrees with `effort.py` (`python3 .claude/skills/stumping/effort.py <task> --check-note`). Absent, the build has no argued difficulty to
   approve: stop and say so.
6. **The container gate.** `python3 .claude/skills/reduce-house-fixes/scripts/audit_containers.py <task>` exits 0
   on the zips the author will upload (`reduce-house-fixes` H1). Any FAIL stops the approval: a PDF not exported by a
   word processor, a workbook in openpyxl's form, a deck or document with its library's template, two files on one
   stamp or zip entries on one clock is returned by the client's input check before the analysis is read. Relay the
   FAIL lines and the fix route the audit prints; the repair is in the generator, never on the file.
7. **The determinism record.** If `<task>/pipeline.json` exists, read `judge` and
   `duplicate_check`. Relay the judge's determinism verdict and disposition and the duplicate-check
   line. A build with no judge pass is stated plainly, not refused: the author decides.

On PASS:

- Update the fingerprint card's `answer`, `answer_source`, `spine.rows`, `deliverables`,
  `opening_move` and `question_form` from the submission and the prompt if any is stale (`fingerprint` Part 2 step 5),
  then `guard.py validate <task>`.
- Set `approved` in `<task>/pipeline.json` to the ISO date (create the file with that one field if it does
  not exist); `status` and `stage` are left as they are.
- Tell the author: approved, the heart verdict line, the nearest build and its similarity.

This command never writes the shipped ledger and commits nothing; never edits the prompt, the
bundle or the submission, and never spawns an adjudicator. Where the heart check promotes a
pair, the author reads the two builds side by side and decides; a promoted pair against an approved build is
a duplicate risk, because Sulfur treats two tasks on the same pattern and data structure as duplicates.
