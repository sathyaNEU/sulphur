# AGENTS.md: Antigravity Workspace Manual (Sulfur)

This repository holds the Sulfur task builds (`task1` up), the client's bar (`guidelines/client/`), and the skills and subagent definitions Antigravity shares with Claude Code. **There is one copy of them**, in `.claude/skills/` and `.claude/agents/`; `.agents/skills` and `.agents/agents` are links to it, so every `.agents/...` path below reads and writes that same copy. Edit a skill or agent once, in place, and never re-create a separate copy under `.agents/`. Where a shared skill cites `CLAUDE.md` (the STOP block, its first section, a standing rule), read that passage there: it is the house doctrine both tools follow, and this file adds what is Antigravity's own. Where this file's summary below and a shared skill differ, the skill is current.

> **STOP: NO IN-HOUSE SOLVER RUNS.** Never run a solver, scored reader, call-only probe, or "cold" agent that solves the prompt and returns figures. Difficulty is proven arithmetically in `generator/core.py` (`corelib.py`, the v6 rows of the spec of 2026-12-07), checked mechanically for construction tells (`construction_tells.py`), argued in `DESIGN_NOTE.md` (`precut.py`), verified across generator passes (`effort.py`), and measured only by the platform's two rollouts (`/triage-runs`, `/holistic-check`). `leak-reader` reads for leaks only (never solves); `determinism-judge` runs the Holistic Audit v6's Step 0 and Parts A and B in `determinism` mode at stage 4 (never pricing difficulty before the runs) and the whole audit in `holistic` mode at stage 6 on the saved platform runs.

## The Client's Bar Comes First

`CLAUDE.md`'s section "The client's bar comes first" is the bar both tools follow; read it there, with the client's own text it cites, before every draw: `guidelines/client/guidelines-2026-12-07.md` (the page of 12/07), `batch-5-announcement-2026-12-07.md`, `deep-reasoning-2026-12-07.md`, `quality-checks/holistic-audit-v6-2026-12-07.md`, `quality-checks/input-files-2026-12-07.md`, `project-lead-review-2026-11-09.md`, `examples-and-prompts-2026-12-08.md` (the handbook export: the 17 end-to-end examples and the example prompts), read move by move in `.claude/skills/stumping/references/client-examples-2026-12-08.md` (the stump library every draw starts from), and `learning-modules/overused-strategies-2026-11-21.md` (the 45 closed strategies, reference only since the author's ruling of 2026-12-08). In short:

- **One recommendation fed by three or more independent steps, two or more of them hard** (the pair test: missing one step never makes another wrong). One hard step is level 3 and goes back; no single sentence of help may make the rest routine; every stump passes a coded `one_fact_shortcut` catch check and `construction_tells.py`.
- **The bar:** the two runs average below 50 (exactly 50 fails, no borderline band), and a pair goes in only when its higher-scoring run is itself under 50. The v6 rubric: the recommendation 15 (the call only), the steps about 75 (each 20 to 30, never above 30), instruction following and small asks about 10, no item at 20 or more, nothing graded across steps, no follow-through credit. Build to `corelib.py`'s v6 rows: any two hard steps lost 45 or under (aim at 35), the reflex route 35 or under, the rigorous route and every run route 45 or under.
- **The answer blocks:** Final Recommendation; How is each model stumped? (once the runs are back: per hard step the runs missed, Where it fails, Why it's fair, Why it takes reasoning); Supplementary Questions; Step-by-Step ("Independent step 1" to "Independent step N", each ending in its result, an optional Combine); Alternative Answers / Paths (valid routes with figures, one or two tempting wrong approaches and what rules each out). Critical Components is gone. Gates: `steps_block_check.py`, `stump_block_check.py`.
- **No one-thing tasks, no planted defects:** rule application, data semantics, planted defects or decoys, shallow hidden factors, catches, replays, single-fact surface stumps, unpinned ambiguities and only one hard step are banned. The 45 closed strategies are reference, not a gate: any of them, and any move in the client's 17 examples, may carry a hard step or the call, put where the dataset's own process produces it (one task per lesson, no reskin).
- **Every build that is not APPROVED or RETIRED is re-rooted to the spec of 12/07 before any upload or re-ship:** the client sends every earlier task back and approves only tasks in this spec.
- **Natural practitioner prompts on the first pass:** draft straight to **NATURAL (0 of 9 signals)** and **FEW/NO SIGNS** on the AI-writing scan (55 to 120 words, one plain paragraph, insider domain vocabulary, zero `"how X drives Y"` methodology chains, zero data-gap/metering-gap explanations, zero parallel three-factor triplets, zero `"in the ZIP"` filler, zero rounding rules, zero attached file names). Pin the formulas that define each reported figure (the business definition, the WHAT, never a step of the estimate) and the filing column lists inside the organisation's governing document in `target/`.

## Skill Routing (`.agents/skills/`)

Read `.agents/skills/<name>/SKILL.md` before doing the work it governs; when two apply, follow both in pipeline order.

| Work | Workspace Skill |
|---|---|
| Starting/re-rooting a build, duplicate/skeleton/name checks | `.agents/skills/fingerprint/SKILL.md` |
| Domain fit, answer shape, natural `prompt.txt`, `voice-check.py` | `.agents/skills/guide-to-prompt/SKILL.md` |
| Results chain, stump screen, `corelib.py`, `precut.py`, `effort.py`, `construction_tells.py` | `.agents/skills/stumping/SKILL.md` |
| Asks, the v6 rubric arithmetic, every graded figure in one independent step | `.agents/skills/supplemental-stumping/SKILL.md` |
| Bands, rivals, forks, forcing, the Alternative Answers / Paths box, Holistic Audit v6 (`holistic.py`), `figures_check.py` | `.agents/skills/determinism-check/SKILL.md` |
| Building/repairing the pack under `target/` and `metadata.json` | `.agents/skills/dataset-generation/SKILL.md` |
| Writing/updating `submission.md`, `steps_block_check.py`, `stump_block_check.py`, and golden deliverables | `.agents/skills/submission-writeup/SKILL.md` |
| Making golden deliverables look like authentic work products | `.agents/skills/golden-realism/SKILL.md` |
| Container hygiene (`officepdf.py`, `postprocess.py`, `audit_containers.py`) | `.agents/skills/reduce-house-fixes/SKILL.md` |
| Mechanical leak sweeps (`leak.py`) and isolated `leak-reader` | `.agents/skills/leak-check/SKILL.md` |
| Stage machine, `gates.py`, `status.py`, `freeze.py`, `pipeline.json` | `.agents/skills/build-pipeline/SKILL.md` |

## Workflow Skills (Slash Commands)

Each workflow lives as a first-class Antigravity skill under `.agents/skills/<name>/SKILL.md`:

| Command | Skill Path | Purpose |
|---|---|---|
| `/draw` | `.agents/skills/draw/SKILL.md` | Stages 0 to 2 in main thread: `generator/core.py` (three or more independent steps on the v6 rows), card, `DESIGN_NOTE.md`, `prompt.txt`, commit `DRAWN` |
| `/build` | `.agents/skills/build/SKILL.md` | End-to-end build: `stump-architect` (stages 0-2) -> pack/goldens/gates (stage 3) -> parallel `leak-reader` + `determinism-judge` (stage 4) -> `READY` (stage 5) |
| `/leak-check` | `.agents/skills/leak-check/SKILL.md` | Run `leak.py` mechanical sweeps + one isolated `leak-reader` subagent |
| `/approve` | `.agents/skills/approve/SKILL.md` | Pre-upload mechanical sign-off (`guard.py heart/surface`, `precut.py`, `construction_tells.py`, `leak.py`, `audit_containers.py`) |
| `/holistic-check` | `.agents/skills/holistic-check/SKILL.md` | Replay platform Holistic Audit v6 in-house via `determinism-judge` (`holistic` or `determinism` mode) |
| `/triage-runs` | `.agents/skills/triage-runs/SKILL.md` | Save platform runs, invoke `run-triage` + `determinism-judge` (holistic v6) in parallel, write and verify the Valid Stump? answer (`stump_block_check.py`), route next action |
| `/fix-determinism` | `.agents/skills/fix-determinism/SKILL.md` | Close an open fork without weakening stumps, verify via `freeze.py --mode determinism`, re-judge once |
| `/fix-rubric` | `.agents/skills/fix-rubric/SKILL.md` | Average at 50 or more: rebuild the steps and asks the runs earned, freezing the results that held, verify via `freeze.py --mode rubric` |

## Antigravity Subagents (`.agents/agents/`)

Register subagents from `.agents/agents/<name>.md` via `define_subagent` and launch via `invoke_subagent` using **`Model: inherit`** and **`Workspace: inherit`** (unless the user explicitly requests a different tier). Communicate with live subagents using `send_message`.

Each agent file's frontmatter carries both tools' keys: `enable_write_tools` and `workspace` are Antigravity's, and `tools`, `model` and `effort` are Claude Code's (Antigravity still invokes every subagent with `Model: inherit` and `Workspace: inherit`). The shared skills are written in Claude Code's terms; read them this way: "spawn" an agent is `define_subagent` + `invoke_subagent`; two agents "in one message" is one `invoke_subagent` call with both; resuming an agent (`SendMessage`) is `send_message`; a workflow skill's `$ARGUMENTS` is the arguments the user gave the command; the scratchpad is a fresh `/tmp/<name>/` directory.

| Subagent | File | `enable_write_tools` | Scope & Isolation |
|---|---|---|---|
| `stump-architect` | `.agents/agents/stump-architect.md` | `true` | Stages 0-2 design & core repairs (three or more independent steps, two hard, on the v6 rows); writes only `DESIGN_NOTE.md`, `generator/core.py`, `prompt.txt`, `pipeline.json`, and card |
| `determinism-judge` | `.agents/agents/determinism-judge.md` | `true` | Dual-mode Holistic Audit v6: `determinism` mode (Stage 4 / `/fix-determinism`, Step 0 + Parts A-B) and `holistic` mode (Stage 6 / `/holistic-check`, full Step 0-Output); strictly isolated via `holistic.py` |
| `leak-reader` | `.agents/agents/leak-reader.md` | `false` | Stage 4 & `/leak-check`; reads ONLY `/tmp/leak-<task>/` scratch copy of `prompt.txt` and `target/`; never solves |
| `run-triage` | `.agents/agents/run-triage.md` | `true` | Stage 6 `/triage-runs` (beside holistic `determinism-judge`); maps losses step by step, catches and tells, the v6 first-break labels, drafts the Valid Stump? answer per hard step; writes `runs/triage.md` |

## One-Command Gate Runner

```bash
python3 .agents/skills/build-pipeline/gates.py taskNN --full
```

Runs `precut`, `effort`, `tells` (`construction_tells.py`), `voice`, `leak`, `figures`, `stump` (`stump_block_check.py`), `steps` (`steps_block_check.py`), `containers`, `heart`, `surface`, `checks`, `verify`, and two byte-identical rebuilds in parallel, from the shared skills.

## Standing Rules & Git

1. **One branch (`main`), always pushed:** Stage paths explicitly by name (never `git add -A`), force-add `taskNN/target.zip`, `taskNN/golden/`, and `taskNN/golden.zip` from `READY` onward, run `git pull --rebase origin main`, and push before handing back. Never force-push. Status commits: `DRAWN (taskNN)`, `READY (taskNN): <call>`, `RESHIPPED (taskNN): <what>`, `SUBMITTED (taskNN): ...`, `APPROVED (taskNN)`, `RETURNED (taskNN): ...`, `SKILLS: <change>`.
2. **One shared copy of the skills and agents:** edit them in place (under `.claude/skills/` and `.claude/agents/`, or through the `.agents/` links), once and never mirrored. Git does not follow the links: stage a skill or agent change by its `.claude/...` path (`git add .agents/skills/...` fails with "beyond a symbolic link"). Leave `CLAUDE.md`, `.claude/settings*.json` and `.claude/worktrees/` untouched: they are Claude Code's own.
3. **Zero em/en dashes** in `prompt.txt`, `submission.md`, `DESIGN_NOTE.md`, or reports.
4. **No dollar sign before a digit in any skill body** (write `USD 38M`).
5. **Containers scrubbed by construction:** every shipped PDF via `.agents/skills/reduce-house-fixes/scripts/writers/officepdf.py`, every Office deliverable through `postprocess.py`, distinct timestamps, verified with `audit_containers.py taskNN` exit 0 before every ship.
6. **Exact figures everywhere:** every figure in `submission.md`, CSV, and XLSX derives from `figures.json` and recomputes from `target.zip` (checked by `figures_check.py`, `verify.py`, and LibreOffice Calc formula evaluation).
