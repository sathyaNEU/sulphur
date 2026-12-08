# Project Sulfur guidelines

The client's text sits under `client/` unchanged; where it is newer than a skill, the client text wins and the skill
is brought up to it (`../CLAUDE.md`). The working standard is `../CLAUDE.md` and the skills under `../.claude/skills/`.

## The current bar (the spec of 2026-12-07)

- `client/guidelines-2026-12-07.md`: the guidelines page (three or more independent steps, two or more hard; the
  Step-by-Step labels; the Alternative Answers / Paths box; the rubric's shape; the Valid Stump? field).
- `client/batch-5-announcement-2026-12-07.md`: the bar at 50, the six new domains, every earlier task sent back.
- `client/deep-reasoning-2026-12-07.md`: the Deep reasoning page (`client/deep-reasoning.md` holds the fourteen
  areas and the effort test).
- `client/quality-checks/holistic-audit-v6-2026-12-07.md`: the in-task check the judge replays (`holistic.py`).
- `client/quality-checks/input-files-2026-12-07.md`: the Input files check (`leak.py`, `audit_containers.py`).
- `client/project-lead-review-2026-11-09.md`: why one-thing tasks are sent back.
- `client/examples-and-prompts-2026-12-08.md`: **the only example source**, the 17 end-to-end examples and the
  example prompts by domain group, learned in `../.claude/skills/stumping/references/client-examples-2026-12-08.md`.
- `client/domains.txt`: the domains and subdomains.

## Earlier pages (superseded, kept for reference)

`client/guidelines-2026-11-20.md`, `client/quality-checks/holistic-audit-v4-2026-11-22.md`,
`client/critical-components-question-2026-11-21.md`, `client/stump-question-2026-11-21.md`,
`client/phase-2-announcement-2026-11-21.md`, `client/approved-reviews-2026-11-14.md`, `client/overview.txt`,
`client/latest_update.txt`, `client/prompt.txt` and `client/learning-modules/`.
`determinism_judge_system_prompt.md` is an earlier platform judge's prompt the judge uses for Gates A to E.
