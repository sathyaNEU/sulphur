# AGENTS.md: Antigravity workspace manual (Sulfur)

This repository holds the Sulfur task builds (`task1` up), the client's bar (`guidelines/client/`), and the skills and
subagents Antigravity shares with Claude Code. **There is one copy of them**, in `.claude/skills/` and
`.claude/agents/`; `.agents/skills` and `.agents/agents` are links to it. Edit a skill or agent once, never mirrored.

**`CLAUDE.md` is the rulebook for both tools**: read it before every draw. It holds the stop rule (no in-house
solver), the **2026-12-17 Planted Model Races RED FLAG BAN** (`guidelines/client/planted-model-races-2026-12-17.md`),
the client's bar of 2026-12-07, what a stump is (analytical or methodological, beyond the box, never a
planted thing), **strict cross-task isolation** (NEVER read, imitate, or borrow from any other task's `DESIGN_NOTE.md`,
`core.py`, `submission.md`, `runs/`, or winning `L###` mechanisms; consult `fingerprint` tools and `precedents.json`
`R###` reflexes strictly as a negative blocklist of what NOT to repeat), the banned family, the data and answer-block
rules, the workflow with its time boxes, git and the standing rules. The example sources are
`guidelines/client/examples-and-prompts-2026-12-08.md` and the two accepted examples of
`guidelines/client/review-guide-2026-12-08.md`, summarized in `.agents/skills/stumping/references/client-examples-2026-12-08.md`
(depth calibration only, never a menu of moves to copy).

## RED FLAG (HARD BAN, 2026-12-17): NO PLANTED MODEL RACES OR GENERATED DECIDING FORMULAS

**STOP BEFORE EVERY DRAW, BUILD, OR UPLOAD (`guidelines/client/planted-model-races-2026-12-17.md`).** Ask two questions:
1. **Did I write code that generates the columns the answer depends on, using a formula I chose?**
2. **Does the winning model come from a contest (holdout error, BIC, cross-validation, diagnostic tests) I set up so my formula wins?**

If EITHER answer is **YES**, STOP and **REBUILD on REAL PUBLIC DATA where the real public data decides the answer**,
with steps of genuinely different kinds (definition forced by real data, real cross-record reconciliation gap, at most
one process-grounded estimate). Removing holdout rules, using diagnostic tests/BIC/CV, using advanced formulas, or
hiding identification steps in generated streams (Examples 17 and 27) is STILL sent back. Enforced mechanically as a
hard `BLOCK` by `template_check.py`.

## Skills (`.agents/skills/<name>/SKILL.md`)

Read the skill before the work it governs; when two apply, follow both in pipeline order. The routing table is in
`CLAUDE.md` (Skill routing). The commands are skills of their own: `draw`, `build`, `leak-check`, `approve`,
`holistic-check`, `triage-runs`, `fix-determinism`, `fix-rubric`, each with its `model` and `effort` in its frontmatter.

## Subagents (`.agents/agents/`)

Register each from `.agents/agents/<name>.md` with `define_subagent` and launch it with `invoke_subagent`, using
**`Model: inherit`** and **`Workspace: inherit`**. The frontmatter carries both tools' keys: `enable_write_tools` and
`workspace` are Antigravity's; `tools`, `model` and `effort` are Claude Code's.

| Subagent | `enable_write_tools` | Role |
|---|---|---|
| `stump-architect` | `true` | stages 0 to 2: the core proved in `generator/core.py`, the card, the note, the prompt |
| `determinism-judge` | `true` | the client's Holistic Audit v6: determinism mode at stage 4, holistic mode on the runs |
| `leak-reader` | `false` | stage 4 and `/leak-check`: reads only a scratch copy of `prompt.txt` and `target/` |
| `run-triage` | `true` | stage 6: maps both runs' losses, drafts the Valid Stump? answer, routes the build |

## Mandatory gates (run in every session)

Immediately after `stump-architect` finishes Stage 2 (before committing `DRAWN` or entering Stage 3), run the
planted-model-race, structural clone, and anti-template gate (`guidelines/client/planted-model-races-2026-12-17.md` and
`guidelines/client/anti-templating-audit-2026-12-13.md`); stop and redesign if it returns `BLOCK`:

```bash
python3 .agents/skills/fingerprint/template_check.py taskNN
```

One command for every free gate (includes `template`, `precut`, `heart`, `surface`, `containers`, etc.):

```bash
python3 .agents/skills/build-pipeline/gates.py taskNN --full
```

## Git

One branch, `main`, always pushed: stage paths by name (never `git add -A`), add `target.zip`, the golden ZIP and
`golden/` with `git add -f` from READY on, `git pull --rebase origin main` before every push, never force-push. The
rest is in `CLAUDE.md` (Git).
