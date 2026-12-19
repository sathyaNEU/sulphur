# AGENTS.md: Antigravity workspace manual (Sulfur)

This repository holds the Sulfur task builds (`task1` up), the client's bar (`guidelines/client/`), and Antigravity's
own skills and subagents in `.agents/skills/` and `.agents/agents/`. They are a separate copy, not links: Claude Code
keeps its own harness in `.claude/`, and neither side edits the other's. Read `DUPLICATES.md` at the repository root
before any draw or rebuild: it records why the 2026-12 builds came back as duplicates.

**`.agents/RULEBOOK.md` is Antigravity's rulebook** (`CLAUDE.md` is Claude Code's): read it before every draw. It holds the stop rule (no in-house
solver), the **2026-12-17 Anti-Template & Planted-Contest Rules** (`guidelines/client/anti-templating-audit-2026-12-17.md`,
`guidelines/client/planted-model-races-2026-12-17.md`), the client's bar of 2026-12-07, what a stump is (analytical or
methodological, beyond the box, never a planted thing), **strict cross-task isolation** (NEVER read, imitate, or borrow
from any other task's `DESIGN_NOTE.md`, `core.py`, `submission.md`, `runs/`, or winning `L###` mechanisms; consult
`fingerprint` tools and `precedents.json` `R###` reflexes strictly as a negative blocklist of what NOT to repeat), the
banned family, the data and answer-block rules, the workflow with its time boxes, git and the standing rules. The example
sources are `guidelines/client/examples-and-prompts-2026-12-08.md` and the two accepted examples of
`guidelines/client/review-guide-2026-12-08.md`, summarized in `.agents/skills/stumping/references/client-examples-2026-12-08.md`
(depth calibration only, never a menu of moves to copy).

## MANDATORY GUARDRAILS (2026-12-17): ZERO DUPLICATES, ZERO TEMPLATES, ZERO PLANTED CONTESTS

Before every draw, build, or upload:
1. **Zero duplicate recipes or renamed lessons:** NEVER repeat the Gen-1 additive-channels skeleton, the Gen-2
   policy-PDF + 3-disjoint-estimator-stream + ratified-tier-table factory, or any Fellow-ID approved/retired lesson
   (including renamed aliases). Mix genuinely different `skeleton.step_kinds` (at most ONE `model_or_estimator_choice`
   step).
2. **Zero planted model-selection contests:** NEVER put a holdout RMSE/MAPE/Brier, BIC, CV, or diagnostic-test contest
   into a governing document or design note.
3. **Unique production-mirroring synthetic data OR real public data (never random/toy generation):** unique synthetic
   data is completely fine (as are public datasets) as long as it **mirrors production data closely and is
   business-realistic** (calibrated empirical distributions, cross-table conservation, organic entity lifecycles,
   domain-native mess; never disjoint `simulate_world1/2/3` toys or textbook `N(0,1)` round grids). Enforced
   mechanically as a hard `BLOCK` by `template_check.py` and `construction_tells.py`.

## Skills (`.agents/skills/<name>/SKILL.md`)

Read the skill before the work it governs; when two apply, follow both in pipeline order. The routing table is in
`.agents/RULEBOOK.md` (Skill routing). The commands are skills of their own: `draw`, `build`, `leak-check`, `approve`,
`holistic-check`, `triage-runs`, `fix-determinism`, `fix-rubric`, each with its `model` and `effort` in its frontmatter.

## Subagents (`.agents/agents/`)

Register each from `.agents/agents/<name>.md` with `define_subagent` and launch it with `invoke_subagent`, using
**`Model: inherit`** and **`Workspace: inherit`**. The frontmatter carries both tools' keys: `enable_write_tools` and
`workspace` are Antigravity's; `tools`, `model` and `effort` are Claude Code's.

| Subagent | `enable_write_tools` | Role |
|---|---|---|
| `stump-architect` | `true` | stages 0 to 2: reads `portfolio_audit.py brief` first, proves core in `generator/core.py`, card, note, prompt |
| `duplicate-auditor` | `true` | stage 2 (design mode) and stage 4 / `/approve` (pack mode): cold Fellow-portfolio duplicate & Gen-N recipe audit (`UNIQUE` required) |
| `determinism-judge` | `true` | the client's Holistic Audit v6: determinism mode at stage 4, holistic mode on the runs |
| `leak-reader` | `false` | stage 4 and `/leak-check`: reads only a scratch copy of `prompt.txt` and `target/` |
| `run-triage` | `true` | stage 6: maps both runs' losses, drafts the Valid Stump? answer, routes the build |

## Mandatory gates (run in every session)

Before drawing any task (Stage 0 Intake), read the Fellow Portfolio Closure Brief so closed recipes, saturated combine
archetypes, and spent concept families are avoided up front:

```bash
python3 .agents/skills/fingerprint/portfolio_audit.py brief taskNN
```

Immediately after `stump-architect` finishes Stage 2 (before committing `DRAWN` or entering Stage 3), run the
universal artifact-truth portfolio duplicate, emergent Gen-N cap, planted-model-race, and anti-template gates AND
invoke `duplicate-auditor` (`design` mode, requiring `Verdict: UNIQUE` in `duplicate_audit_report.md`); stop and
redesign on any `BLOCK` or `DUPLICATE_BLOCK`:

```bash
python3 .agents/skills/fingerprint/portfolio_audit.py check taskNN --enforce
python3 .agents/skills/fingerprint/template_check.py taskNN
```

One command for every free gate (includes `portfolio`, `template`, `precut`, `heart`, `surface`, `containers`, etc.):

```bash
python3 .agents/skills/build-pipeline/gates.py taskNN --full
```

## Git

One branch, `main`, always pushed: stage paths by name (never `git add -A`), add `target.zip`, the golden ZIP and
`golden/` with `git add -f` from READY on, `git pull --rebase origin main` before every push, never force-push. The
rest is in `.agents/RULEBOOK.md` (Git).
