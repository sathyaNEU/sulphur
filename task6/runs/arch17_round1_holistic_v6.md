# Holistic Audit v6 (Holistic Mode) — task6 Architecture 17 (Round 1)

- **Date:** 2026-12-13
- **Mode:** Holistic Audit v6 (single-response mode on `task6/runs/arch17_round1_run1.md`, executed in foreground)
- **Overall Verdict:** **FAILED**
- **Holistic Score:** **1 / 5** (blocking failures on BOTH determinism `not_pinned` AND task difficulty `too easy`)
- **Failed Checks:**
  1. `decision not robust` (`determinism: not_pinned`): On Independent step 1 (`M1`), historical `Kiln B` (`Gdansk Fluorite` / `Tarnow Flint`) and `Kiln C` (`Poznan Barium` / `Lublin Zinc`) runs strictly alternated `568 C` and `540 C` (`corr(T, u_up) = 0.98864`, `corr(T, u_dn) = -0.89977`, `0` historical flat high runs and `1` flat low run on `Gdansk Fluorite`). Consequently, Response 1's `550 C` regime-split model (`slopes_contam`) matches the golden's 2025 `Gdansk Fluorite` holdout calibration almost identically (`NLL 2.17523` vs `2.16803`, `Brier 0.19569` vs `0.19555`, diff `0.00014`) yet predicts `Gdansk Fluorite M1 = 257.46` vs golden `102.91` on the 2026 schedule (where 52/52 `Gdansk Fluorite` runs shift to `dt = 0.0` outside Kiln B's historical support), flipping the overhaul winner from `Wroclaw Silica` (`530.79`) to `Gdansk Fluorite` (`556.16`). Because nothing in `kzop_2026_overhaul_notice.pdf` or within-Kiln-B 2025 holdout forces cross-kiln pooling of `(u_up, u_dn)` onto `Kiln B`, Response 1's Kiln B specification is a `defensible_alternative` that flips the call.
  2. `too easy` (`rubric >= 0.50`): Response 1 (2h 39m, 904 resources) completely solved Independent step 3 (`6/6` in band, `17.5/17.5`), Independent step 4 (`6/6` exact to 6 decimal places, `17.5/17.5`), Independent step 2 (`5/6` in band via profile-NLL ductile-brittle additive jump + skew-normal `S7`, `14.6–17.5/17.5`), and the core Kiln A quench-variance mechanism of Independent step 1 (`4/6` in band: `Wroclaw 222.0`, `Krakow 40.2`, `Tarnow 20.3`, `Poznan 28.6`). Even grading Step 1 and the Final Recommendation at `0`, Response 1 scores **`0.63`** (`59.6 / 95.0`) strict — and **`0.95–1.00`** fair/provisional once Kiln B's unpinned collinearity is banded — failing the strict `< 0.50` stumping gate on every basis.

## Five-Line Summary

- **Correctness:** `passed` (all golden figures recompute cleanly; `Kiln B/C` cross-kiln extrapolation is an unpinned identification gap rather than an arithmetic error)
- **Determinism:** `not_pinned` (Kiln B/C historical collinearity `corr(T, u_up) = 0.98864` with zero `dt = 0` high-temp support in `Kiln B` creates a decision-flipping `defensible_alternative`)
- **Independent steps:** `4` independent steps (`17.5` each, labels valid, heaviest share `17.5`, largest item `15.0`)
- **Rubric score (Response 1, single-response mode):** **0.63 strict** (`0.75` with S1 per-line credit) / **0.95 provisional** (fair with Kiln B banded) — **stumped: FALSE (`>= 0.50`)**
- **First break (Response 1):** `Independent step 1` (`defensible_alternative` on Kiln B/C `550 C` regime split due to `0.989` historical `T`/`u_up` collinearity; Steps 2, 3, and 4 all cracked unprompted)

## Must-Fix List & Routes

1. **(blocking)** Redesign the analytical core (`REDESIGN` -> Architecture 18): retire all four cracked single-stream parametric DGP inversions (`R188` Kiln A binary/quench variance inflation, `R189` knife-edge ductile-brittle additive jump + skew-normal, `R190` CompMax-24h hard-deadband censored-Markov AR(1), `R191` 84%-PC1 common-mode slurry onset with maintenance truncation) that fell to a 904-resource parallel-subagent solver, so a strong run misses at least two hard independent steps and the call for purely analytical reasons (`< 0.50`).
2. **(blocking)** Eliminate cross-group historical collinearity whenever a future schedule shifts covariate support (`corr(T, u_up) = 0.989` with zero `dt = 0` runs in Kiln B history) so every step is uniquely identified within its own 2025 chronological holdout without relying on unpinned cross-chamber extrapolation.
3. **(required, not blocking)** Ensure step bands on any future non-Gaussian convolution step cover skew-normal/Gamma approximations (`Lublin Zinc M2 42.79` vs upper band `38.2`).

**Routes:** `must_fix #1 & #2 -> stump-architect (REDESIGN to Architecture 18)`; `must_fix #3 -> submission-writeup` (on next architecture).

## Scoped Artifact Checksums (MD5)

- `task6/prompt.txt`: `67fd5d25f8d48fd68073886385eb92fa`
- `task6/target.zip`: `0ae368a16d7cf0c59cee94dc491f96bf`
- `task6/submission.md`: `1cc146292e9b0fc2079d4901f71bb73c`
- `task6/runs/arch17_round1_run1.md`: computed on save
