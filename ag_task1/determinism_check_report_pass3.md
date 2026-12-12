# Determinism Audit Report Pass 3 (Holistic Audit v6 - Determinism Mode): ag_task1

Audited from isolated `holistic.py --mode determinism` Pass 3 workspace (`/tmp/holistic-ag_task1-determinism-88vrgbc3`), 2026-12-12.
Inputs manifest MD5s (`manifest.json`):
- `prompt.txt`: `6c0dee4eb01b4437bf95100838bb2dea` (unchanged from Pass 1 and Pass 2)
- `target.zip`: `58d135bfb016c560e586a58a4a34fafa` (unchanged from Pass 2)
- `submission.md`: `140453d90f5bacc97e901907dd83450c` (single-line Pass 3 fix verified)

Written beside `determinism_check_report.md` and `determinism_check_report_pass2.md` per `.agents/agents/determinism-judge.md` Contract Rule 4 (never overwriting earlier passes). Strict isolation observed throughout.

---

## Executive Verdict and Audit Output Lines (Pass 3 - Final)

- **Verdict:** DETERMINISTIC
- **Disposition:** APPROVE
- **correctness:** correct (all committed figures, rankings, bands, equations, held-out referees F1/F2/F3, and every wrong-approach shortcut figure reproduce cleanly in code on `target.zip` `58d135bfb016c560e586a58a4a34fafa`)
- **figures_checked:** 41 deciding, intermediate, referee, and wrong-approach figures verified from `inputs/` via `python3 -I`
- **mismatches:** none
- **decision_reproduces:** yes (`Harbour Dispersion Overlay`, Rank #1 at `SGD 10.03 million`, `209.1 bps` of NAV, beating #2 `Equatorial Dynamic Corridor` at `SGD 11.58 million` by `+SGD 1.55 million`)
- **determinism:** pinned (0 call flips across all 2,744 defensible Cartesian combinations, min clearance `+SGD 1.340M` to `+1.361M`, and 0 call flips across all 6,336 extended adversarial combinations, min clearance `+SGD 0.733M`; every call-flipping alternative is ruled out by quoted governing document rules and data checks F1/F2/F3)
- **unpinned_forks:** none (all 26 fork rows verified in Passes 1-2; both non-call-flipping band-only rivals -- Step 2 omitting `|S|`/`S^2` and Step 3 `LIVE`-only outage hours -- are explicitly refuted with code-verified diagnostics in `submission.md`)
- **giveaway_check:** clean

---

## Pass 3 Single-Line Fix Verification

- **Verified edit in `submission.md` (Alternatives Box, Tempting wrong approaches, bullet 2):**
  The unverified secondary wrong-route pair (`7.13 million vs 13.73 million`) has been removed. The block now cites exclusively code-verified wrong routes:
  1. ISO-week variance only: `Straits Calendar Collar SGD 9.45M` (`9.455M`) vs `Harbour SGD 12.94M` (`12.939M`).
  2. Flow-blind skew only: `Marina Variance Shield SGD 9.80M` (`9.799M`) vs `Harbour SGD 12.95M` (`12.949M`).
  3. 2026 collar-roll shadow pilot (RCT) only: `Equatorial Dynamic Corridor SGD 4.56M` (`4.559M`) vs `Harbour SGD 8.30M` (`8.297M`).
  4. Full reflex route (`ISO-week + pooled FE + RCT-only`): `Equatorial Dynamic Corridor SGD 7.26M` (`7.255M`) vs `Harbour #5 SGD 14.11M` (`14.114M`).

## Complete Resolution Summary Across Passes 1-3

| Item | Status |
|---|---|
| Step 0 Pre-flight completeness & perimeter (5 binding proposals, 3 excluded distractors, 250 SGX 2027 trading days, 16 clean files) | PASS |
| Part A Independent reproduction (`Harbour 10.03M`, `Equatorial 11.58M`, `Shenton 11.94M`, `Straits 12.66M`, `Marina 12.91M`; F1/F2/F3 exact) | PASS |
| Pass 1 Fix 1: Step 2 explicit signed equation (`beta_gamma = -0.7219`, centered `V_t - 17.5`) | RESOLVED (Pass 2) |
| Pass 1 Fix 2: Alternatives Box wrong-approach claims 100% code-verified | RESOLVED (Pass 3) |
| Pass 1 Fix 3: F2 held-out threshold `(|S| >= 60 bps, n = 4,320)` stated explicitly | RESOLVED (Pass 2) |
| Pass 1 Fix 4: Step 2 (`|S|`/`S^2` convexity `t=44.56`, `delta-AIC=1,903`) and Step 3 (`LIVE`-vs-`STANDBY` homogeneity `p=0.083..0.739`) band-rival refutations stated | RESOLVED (Pass 2) |
| Part B Adversarial fork battery (26 rows; 0/2,744 and 0/6,336 Cartesian call flips; prompt-instruction replay 5/5 literal; Gates A-E all pass) | PASS |

---

## Fix

- **Where:** none
- **Must-fix list:** None
