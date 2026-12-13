# Determinism Audit Report (Pass 2) — `ag_task14` (Holistic Audit v6, Determinism Mode)

- **Audit workspace**: `/tmp/holistic-ag_task14-determinism-vsl14yiv` (11 input files; determinism mode; client spec `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`; strict workspace isolation honored — only `holistic.py` workspace inputs and written answer blocks were read; `DESIGN_NOTE.md`, `generator/`, `golden/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, the stump answer, and Pass 1's report file were never read).
- **Input MD5s (`manifest.json`)**:
  - `prompt.txt`: `b0d79f6cbb2adaa5d507f0e2df970155` (unchanged)
  - `target.zip`: `ac2719fa3fd2c07ac6b4d5a194c57c71` (Pass 2 rebuild)
  - `submission.md`: `7cdb75e041d1f84a6c5b8c4b8f7e0f3c` (Pass 2 `FIX_NOW` edits applied)

---

## Verdict & Disposition

- **Verdict**: **`DETERMINISTIC`**
- **Disposition**: **`APPROVE`**

### Holistic Audit Summary Lines
- **correctness**: `pass` (all staged counts, Step 1/2/3 figures, Combine ranking, propagated acceptance bands, valid box variants, and wrong-approach diagnostics independently derived from the Pass 2 workspace inputs and matched to reported precision)
- **figures_checked**: 26 deciding/supporting figures + 5 propagated Net Value bands + 16 valid box variants + wrong approaches + Pass 2 clean-room ETL diff (all run in code via `python3 -I`)
- **mismatches**: `0` (trivial non-blocking diagnostic rounding note only: `t = 218.6` / `563.1` in Alternatives box vs exact `218.66` / `563.03` on `df = 8,344`)
- **decision_reproduces**: `yes` — Fund **`P1_NILM_Bayes_Filter` + `P2_Urban_DOE_Unlock`** (Capex `NZD 1,360.0k <= 1,400k`, 3-yr Net Value `NZD 4,176.7k`, margin `+NZD 255.4k` over runner-up `P1 + P4` at `NZD 3,921.3k`)
- **determinism**: `pinned` (decision uniquely forced across every defensible rival; all Pass 1 `FIX_NOW` band and Rule 6 items resolved cleanly; Pass 2 `schedule_adf_flex_2028.pdf` prose cleanup introduces zero new forks)
- **unpinned_forks**: `none`
- **giveaways**: `none` (0 hits on Pass 2 `schedule_adf_flex_2028.pdf` and input bundle)

---

## Step 0: Pre-flight — PASS
- All four answer fields populated with concrete figures and propagated bands.
- All 11 input files belong to Aotearoa Distributed Flex Ltd (FY2028 DER remediation program).

---

## Part A: Pass 2 Independent Verification — PASS

### 1. Stage 0 Staging & Clean-Room Verification (Pass 2 Rebuild)
Executed `inputs/aotearoa_der_conformation_etl.py` unmodified (`Schema audit: PASS (0 issues)`) and independently staged all five raw CSV streams directly from `schedule_adf_flex_2028.pdf` Section 1.2 (including explicit handling of the 1 `NZ_WALL_1` autumn-fallback DST row in `substation_bay_load_2025_2027.csv` with `fold = 1`):

| Stream | Raw (Pass 2) | `BENCH_DIAG` | Dups | Wrap | Units | Staged (Shipped) | Staged (Clean-Room) | `max_diff` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `nilm_events` | 37,251 | 240 | 1,011 | 1,314 | 1,085 | 36,000 | 36,000 | `2.22e-16` |
| `adms_headroom` | 27,043 | 150 | 613 | 0 | 377 | 26,280 | 26,280 | `3.55e-15` |
| `switching_bookings` | 8,710 | 90 | 275 | 0 | 356 | 8,345 | 8,345 | `1.78e-15` |
| `substation_bay` | 26,960 | 150 | 530 | 13,466 | 0 | 26,280 | 26,280 | `0.00e+00` |
| `calibration_checks` | 14,839 | 120 | 319 | 2,484 | 519 | 14,400 | 14,400 | `5.00e-05` |

`ADMS == BAY` keys: `True` (exact 26,280-hour 1:1 join; `stale_dropped = 0`).

### 2. Analytical Invariance & Propagated Band Verification (Pass 2 Inputs)

| Metric | Pass 2 Derived | Author Written | Stated Band | Propagated Check | Status |
|---|---:|---:|---|---|---|
| **Step 1**: GridPulse-v3 error rate | `0.0636` (`0.064`) | `0.064` | `0.049 to 0.079` | — | Exact |
| **Step 1**: `P1` Annual Net Recovery | `5,190.7030` | `5,190.7` | `5,009.0 to 5,372.4` | — | Exact |
| **Step 1**: `P1` 3-yr Net Value | `2,220.8402` | `2,220.8` | `2,120.0 to 2,321.7` | `0.555 * [5009.0, 5372.4] - 660 = [2120.00, 2321.68]` | Exact |
| **Step 2**: `alpha_phys` | `0.279728` (`SE 0.001279`) | `0.2797` / `0.280` | `0.260 to 0.300` | — | Exact |
| **Step 2**: `P2` Annual Recovery | `4,785.4146` | `4,785.4` | `4,617.9 to 4,952.9` | — | Exact |
| **Step 2**: `P2` 3-yr Net Value | `1,955.9051` | `1,955.9` | `1,862.9 to 2,048.9` | `0.555 * [4617.9, 4952.9] - 700 = [1862.93, 2048.86]` | Exact |
| **Step 2**: `P5` Annual Recovery | `276.8339` | `276.8` | `-136.8 to 691.6` | `alpha in [0.2597, 0.2997] -> [-136.79, 691.61]` | Exact (admits Huber `394.0`) |
| **Step 2**: `P5` 3-yr Net Value | `-506.3572` | `-506.4` | `-735.9 to -276.2` | `0.555 * [-136.8, 691.6] - 660 = [-735.92, -276.16]` | Exact (admits Huber `-441.3`) |
| **Step 3**: `P3` Annual Savings | `3,321.5770` | `3,321.6` | `3,188.7 to 3,454.5` | — | Exact |
| **Step 3**: `P3` 3-yr Net Value | `1,163.4753` | `1,163.5` | `1,089.7 to 1,237.2` | `0.555 * [3188.7, 3454.5] - 680 = [1089.73, 1237.25]` | Exact (admits emp mean `1,110.6` & WNLS `1,200.0`) |
| **Step 3**: `P4` Annual Savings | `4,271.1391` | `4,271.1` | `4,100.3 to 4,441.9` | — | Exact |
| **Step 3**: `P4` 3-yr Net Value | `1,700.4822` | `1,700.5` | `1,605.6 to 1,795.3` | `0.555 * [4100.3, 4441.9] - 670 = [1605.67, 1795.25]` | Exact (admits emp mean `1,614.3` & WNLS `1,756.2`) |
| **Combine**: Optimal Slate | `P1 + P2` (`1,360.0k`, `4,176.745k`, margin `+255.423k`) | `P1 + P2` (`1,360.0k`, `4,176.7k`, margin `+255.4k`) | — | Exact | Exact |

---

## Part B: Pass 2 `FIX_NOW` & PDF Cleanup Confirmation — PASS

1. **Propagated Net Value bands & `P4`/`P5` coverage**: Verified in `Answers to the supplementary questions` — all five programs (`P1`–`P5`) now carry linearly propagated Net Value bands (`3 * 0.185 * MWh - Capex`), and `P5` carries explicit MWh (`-136.8 to 691.6`) and Net Value (`-735.9 to -276.2`) bands mapped from `alpha_phys = 0.2797 +/- 0.020`. Previously failing valid rivals (`Huber IRLS` `P5 = 394.0 / -441.3k`, `Direct empirical mean` `P3 = 3,226.3 / 1,110.6k`, `WNLS 1/mu^2` `P4 = 4,371.6 / 1,756.2k`) now pass EVERY graded band simultaneously.
2. **Rule 6 precision fixes**: Verified in `Step-by-step solution` and `Alternatives the author considered and ruled out`:
   - Stage 0 explicitly instructs running `aotearoa_der_conformation_etl.py` unmodified (keeping `EdgeFrameSynchronizer.reconcile_edge_frames` enabled).
   - Step 1 specifies `closed-form symmetric triplet spectral method of moments` and `1%-Winsorized [1%, 99%] event volume (5,183.7 MWh/yr)`.
   - Step 2 states `df = 8,344`.
   - Step 3 specifies `5-knot [1, 3, 6, 9, 12] month piecewise-linear spline (3,370.4 / 4,281.8)` and reports `1-month` (`3,298.3 / 4,258.3`) and `2-month` (`3,292.8 / 4,253.2`) Riemann age bins separately.
   - Tempting wrong approaches explicitly distinguish the equal-accuracy projected P1 value (`3,727.9 MWh/yr` / `NZD 1,409.0k`) from realized recovery under heterogeneous posteriors (`4,085.0 MWh/yr` / `NZD 1,607.2k`).
3. **Pass 2 `schedule_adf_flex_2028.pdf` prose audit**: Full PDF visual + OCR inspection confirms Sections 1.1–3.3 preserve every single commercial parameter, engineering definition (`+1.00 / -1.75`, `12,000 events/yr`, `P2 = 1,040 + (1 - alpha_phys) * 5,200`, `P5 = 620 + (1 - 3.80 * alpha_phys) * 5,450`, `zero drift at elapsed age zero`, `12 -> 6 mo`, `3 x 0.185 x Annual Recovery - Capex`, `<= NZD 1,400k`), and reporting item verbatim in mathematical meaning, with zero new forks and zero giveaways.

---

## Fix

- **Prompt (`prompt.txt`)**: None.
- **Input files (`target/`)**: None.
- **Solution (`submission.md`)**: None (all Pass 1 `FIX_NOW` items resolved; ready for approval).
