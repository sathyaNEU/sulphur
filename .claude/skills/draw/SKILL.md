---
name: draw
description: Design the core of one Sulfur task in this thread on the strongest model (the stump architect's contract, stages 0 to 2): find the analytical stumps the strongest careful run loses, prove them in generator/core.py, register the card, write the design note to precut.py exit 0 and draft the prompt, then stop for /build. Also re-draws the core of a returned build.
argument-hint: taskNN <domain> <analysis type> [starter kit path] | new <domain> <analysis type> | taskNN from 1 | taskNN repair <the send-back or the triage finding>
model: fable
effort: xhigh
---

# /draw

Do the stump architect's work for `$ARGUMENTS` in this thread: read `.claude/agents/stump-architect.md` and follow it
as written, with `stumping` as the rule behind it. The only difference from the spawned agent is that you commit.
Start from the stump library (`stumping/references/client-examples-2026-12-08.md`), screen three candidates, take the
first core that clears level 4 with its margin designed in, and keep to the two-hour box.

- `taskNN <domain> <analysis type>` or `new ...`: stages 0 to 2 for a new build.
- `taskNN from 1`: a re-root. Read the build's `## Tried and rejected`, its `runs/` and every review first;
  `architecture` goes up by one; a landed scaffold is never re-pointed (`stumping`, re-root rules).
- `taskNN repair <finding>`: a returned build whose core must change (not difficult enough, a forced member, a figure
  the audit found unforced). The world is kept only where the reviewer asked; the core is re-proved in core.py.

When `generator/core.py`, `python3 .claude/skills/fingerprint/template_check.py taskNN` (**0 BLOCK**), `precut.py taskNN`,
and `voice-check.py taskNN` all exit 0, show the author the draw in ten lines, the core table (member, golden and band,
family spread, the hurried, direct and rigorous routes, opened by), what each route earns on the v6 rubric (each step's
share, each step lost alone, any two hard steps, the reflex, rigorous and four run routes), the referee and its scores,
and any assertion with little room. Commit `DRAWN (taskNN)` on `main` with the task folder and card, push, and name the
next step: `/build taskNN from 3`.

Do not build the pack, the goldens or `submission.md` here. A core that will not hold is dropped and redrawn in this
thread, never handed on.
