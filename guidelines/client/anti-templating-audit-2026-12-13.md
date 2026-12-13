# Client Anti-Templating Audit Ruling (2026-12-13)

Source: Direct Slack audit feedback from Michael (Handshake AI) on 2026-12-13 covering 9 recent submissions across batches, including `60f7ae51` and `ff19f7b8` (approved one-time with original Rebuild feedback shared for auditing) and `eb2d6d23` and `c6f70dbb` (returned for reusing both the skeleton and a previously used stumping lesson).

## Binding ruling going forward

> "From now on, any task that reuses this structure will be returned, even if the data and topic are new. Each task needs to teach something new in how the problem is built, not just in the dataset. That means a different kind of decision, a different step structure, and traps that work differently."

## The retired house template (permanently banned)

Every element below was explicitly named in the client audit of `ff19f7b8` and `60f7ae51` (and linked back to `9ce82dc8`, `75d16538`, `775d2410`, `eb2d6d23`, and `c6f70dbb`):

1. **Coded unit grid:** A handful of coded units (e.g., 5 to 9 coded regions, corridors, desks, zones, or lines) scored identically across parallel tracks.
2. **Boilerplate cleaning opening:** Mixed ISO (`YYYY-MM-DD`) and day-first (`DD/MM/YYYY`) dates, exact batch-retry duplicate rows, `TEST`/`CANCELLED`/`SANDBOX` status rows, and two generic out-of-scope CSV files set aside at the start.
3. **Parallel additive channels vs threshold, cap, or ranking:** Three or four independent estimation channels per unit (`C1 + C2 + C3`, `E1 + E2 + E3 (+ E4)`), each with a quick "standard" route ruled out by a closed-archive diagnostic (`F1`/`F2`/`F3`), summed per unit and compared against a flat policy threshold, funding sleeve/block rule, or ranked to pick a winner.
4. **Template closeout devices:** A uniform closed-archive diagnostic (`F1`/`F2`/`F3`) across every step, a drop-one-step check / drop-one lattice, and a Cartesian method grid (`0/N flips`) closing out the answer blocks or workbook tabs.
5. **Repeated stumping lesson across Fellow ID:** `eb2d6d23` and `c6f70dbb` were returned specifically because they also repeated a previously used lesson: `state_dependent_observation_intensity` (observation intensity that depends on state).

## Required changes on every new draw and rebuild

1. **Change the decision and combination topology:** Never build a per-unit sum of parallel channels compared with a threshold, budget block, or ranking. Vary `skeleton.combination_structure` and `skeleton.decision_form` genuinely across builds (e.g., single macro estimate + clustered/design uncertainty bound against a statutory ceiling; policy dial or monitoring trigger optimization; multiplicative/ratio unit-economics or hazard composition; constrained rollout schedule or dispatch queue; multi-period forecast trajectory with binding date; Go/Hold/Stop program counterfactual; reconciled root-cause bridge; entity/schema conformance certification).
2. **Change the data layout and the role cleaning plays:** Do not default to the boilerplate quartet (mixed ISO/day-first dates + exact batch-retry duplicates + TEST/CANCELLED rows + generic administrative CSV distractors). Use domain-authentic file formats (SQLite databases, JSON/NDJSON exports, multi-sheet Excel agency workbooks, TSV/semicolon-delimited files, XML/HTML/text operational logs alongside the two required large messy CSVs) and authentic process-native hygiene (unaligned fiscal vs calendar boundaries, schema cutovers, vintage restatements, partial-period extracts, unit/basis transitions, irregular timestamps, free-text log parsing).
3. **Drop fixed closing devices from deliverables and writeups:** Remove `F1/F2/F3` closed-archive diagnostic tables, drop-one lattices, and Cartesian method grids from `submission.md` and golden workbooks. Vary how each trap is verified across steps (accounting closure, natural experiment, design-based variance, event replay, structural physics, out-of-sample check).
4. **Quality over padded step count:** The platform bar requires 3+ independent steps with 2+ hard steps stumping the model (score `< 50` and wrong call). Put maximum craft into at least 2 deeply engineered, genuinely novel, non-templated hard steps (plus a 3rd genuinely novel hard step, or as a disciplined last resort a clean, non-templated demanding 3rd step rather than bolting on a recycled template channel).
5. **Mandatory post-architect clone check:** Run `python3 .claude/skills/fingerprint/template_check.py taskNN` immediately after `stump-architect` finishes (and inside `precut.py` and `gates.py`). Never enter Stage 3 build if the template/clone gate BLOCKs.
