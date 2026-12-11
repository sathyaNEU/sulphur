# Determinism Check Report (Pass 2): task6 (Holistic Audit v6, determinism mode)

- **Date:** 2026-12-11
- **Audit Scope:** Post-fix re-judge pass of Holistic Audit v6 Step 0, Part A, and Part B, alongside Gates A to E of `guidelines/determinism_judge_system_prompt.md` (pre-platform determinism pass; no model runs yet; Part C, Part D, and stump power not priced here).
- **Isolated Workspace:** `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bd7958c1-f7e4-4a37-833c-c8a3c31ec981/scratch/holistic-task6-arch11-pass2/`
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `db90135099467b6d2308cd1b884ec37a` (unchanged from Pass 1)
  - `target.zip`: `91427e8aa9035060c2163f5a9b19d946` (updated from Pass 1: two realism-only edits verified below)
  - `submission.md`: `3764a8464bba05456960e311affab7eb` (updated from Pass 1: all four `FIX_NOW` edits verified below)
- **Input files audited:** 12 files in `inputs/` (all verification scripts executed cleanly inside `work/` via `python3 -I`).

---

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`

### Audit Summary Lines

- **correctness:** `correct` (all 21 fleet-by-step reliability projections, all 7 statutory unit reserve burdens, all 7 fleet tiers, the EUR 19.2 million total statutory reserve, all archive conformance counts, all 21 covariate balance tests on `egt_margin_c`, all held-out 2026 verification checks, all composite normalized error ratios, all 36 listed valid routes, all 1,728 Cartesian valid-route combinations, and all single/pair-drop and shortcut figures reproduce from `inputs/`).
- **figures_checked:** 120+ figures across Pass 1 and Pass 2 verified directly from `inputs/`, including every updated figure, pack diff, and newly added conditioning diagnostic in Pass 2.
- **mismatches:** `0` (all four Pass 1 `FIX_NOW` answer-block items are cleanly resolved and verified in code).
- **decision_reproduces:** `yes` (EUR 19.2 million total statutory reserve; Standard Tier: `TOR-01`, `VRN-06`; Enhanced Tier: `MXP-02`, `VCE-03`, `GOA-05`; Intensive Tier: `BLQ-04`, `TRS-07`).
- **determinism:** `pinned` (every alternative that flips any fleet tier or total EUR reserve has a quoted Charter/Minutes pin, a field standard-practice error, and a 2026 verification refutation; `0` tier flips across all 1,728 Cartesian crosses and all 19 fork-battery stress tests).
- **unpinned_forks:** `none` (the Pass 1 unweighted hard-argmax 3-class BBSE band-edge note is cleanly settled in Alternatives #1 via the verified `STANDARD_CRUISE` recall and conditioning diagnostic `0.427` / `3.25` vs `0.666` / `2.44-2.45` prior-balanced, with zero tier impact).
- **giveaways:** `none` (zero hits for golden figures or estimator names across all Pass 2 PDF text, DOCX XML, XLSX XML, and CSV files).

---

## Pass 2 Diff and Fix Verification

### 1. Pack Diff Audit (`target.zip` Pass 1 vs Pass 2)

A byte-for-byte MD5 comparison across all 12 input files confirmed that 10 of 12 files are completely unchanged (`VAP_WRP_2027_Charter.pdf`, `blade_ndi_telemetry_2024_2026.csv`, `borescope_audit_results_2024_2026.csv`, `borescope_work_orders_2024_2026.csv`, `fleet_code_crosswalk.csv`, `fleet_operating_plan_2027.xlsx`, `jet_fuel_and_lubricant_index_2024_2026.csv`, `oem_teardown_reference_2024_2026.csv`, `regional_airfield_weather_2024_2026.csv`, and `spare_engine_transport_tariffs_2024_2026.xlsx`). Only two files changed:

1. **`aog_fault_resolution_2024_2026.csv` (`md5=7e333baae6cc32da8a962823d600540d`):**
   - Header `ambient_temp_c` renamed to `egt_margin_c`; pandas `equals()` confirms all 44,816 rows and numeric values are 100% identical after renaming (`min = -2.0`, `max = 38.0`, `mean = 18.4625`).
   - All 21 fleet-level covariate balance tests (`engine_cycles`, `egt_margin_c`, `install_year`) between `OEM_LEASE_SWAP` and non-swapped resolved spells reproduce identically with `min p = 0.1820`.
   - `submission.md` Step 3.2 is updated cleanly to match (`"across engine cycles, EGT margin, and install year"`).
2. **`board_warranty_committee_minutes_nov2026.docx` (`md5=749419984b5c99a539e164d93b7f748f`):**
   - Item 2 verb tense updated for the 24 November 2026 meeting date (`"are completing the final weeks of their 2024 to 2026 destructive metallurgical sectioning cycle through 31 December 2026"`).
   - Zero contradictions with Charter `VAP-WRP-2027` and zero giveaways.

### 2. Verification of All Four Pass 1 `FIX_NOW` Items in `submission.md`

| Pass 1 `FIX_NOW` Item | Pass 2 Answer-Block Change | Direct Code Verification on `pass2/inputs/` | Status |
|---|---|---|---|
| 1. Step 2.3 self-rebuilding 13-cell propensity grid | Explicitly defines `"9 bins streak_clean in {0..7, 8+} when m5 <= 1 plus 4 bins streak_clean in {0..3} when m5 >= 2"` | Literal formula yields exactly 13 cells and reproduces all 7 fleets to `0.00` (`TOR-01 17.45`, `MXP-02 56.55`, `VCE-03 18.02`, `BLQ-04 31.28`, `GOA-05 38.51`, `VRN-06 7.98`, `TRS-07 42.57`) | **RESOLVED** |
| 2. Combine paragraph 3 unexplained internal labels & variant count | Replaces `"48 named variants"`, `"3.10x"` / `"3.20x"`, and raw code tags with `"36 listed single-step valid variants and all 1,728 Cartesian combinations"`, 1,728-cross half-spread ratios (`BLQ-04 3.11x`, `GOA-05 3.36x`), and plain-English worst-Cartesian label (`recent 2025 to 2026 3-class SLD-EM + unit-sequence 2-state MAR-HMM + 7-day piecewise-constant hazard`, worst margin `EUR 8.08k`) | Zero internal code identifiers remain; all 36 valid routes and 1,728 Cartesian crosses produce `0` tier flips with all fleet margins exceeding `3x` half-spread (`3.80x` BLQ-04 / `4.52x` GOA-05 in our live 1,728 grid; `2.53x` / `2.90x` even at worst band-box corners) | **RESOLVED** |
| 3. Alternatives #1 unweighted hard-argmax 3-class BBSE edge | Adds conditioning parenthetical explaining why prior-balanced hard-argmax BBSE is standard (`0.427` crack recall and `cond = 3.25` unweighted in `STANDARD_CRUISE` vs `0.666` and `2.45` prior-balanced; unweighted still keeps BLQ-04 in Intensive Tier at `28.97%` and `EUR 137.47k`) | Independently reproduced on `pass2/inputs/`: unweighted `STANDARD_CRUISE` crack recall `0.4269`, `cond(C) = 3.2473`; prior-balanced recall `0.6663`, `cond(C) = 2.4443`; unweighted hard BBSE BLQ-04 `28.96%` and `EUR 137.46k` (Intensive, 0 tier flips) | **RESOLVED** |
| 4. Minor reproducibility wording in Step 1.3, Step 3.3, and Alternatives #5 | Step 1.3 specifies `"pooled-classifier sensitivity-only gross-up (p >= 0.5 divided by pooled OEM sensitivity)"`; Step 3.3 specifies `"coarse two-bin median-duration post-stratification"`; Alternatives #5 updates Weibull MLE GOA-05 to `39.39%` | Reproduced on `pass2/inputs/`: pooled-classifier `p >= 0.5 / sens` TOR-01 = `27.04%` (author `27.01%`); 2-bin median post-stratification VCE-03 `23.47%` / GOA-05 `56.83%` (global median `23.04%` / `56.99%`; author `23.45%` / `56.98%`); exact adaptive-quadrature Weibull MLE `VCE-03 42.11%`, `TOR-01 26.32%`, `GOA-05 39.39%` (0.00% diff on all three) | **RESOLVED** |

---

## Step 0, Part A, and Part B Confirmation (Gates A to E)

- **Step 0 (Pre-flight):** PASS. Complete written answers across all four blocks; all 12 inputs match task entities, dates, and charter rules.
- **Part A & Gate A (Correctness):** PASS. Re-ran full golden pipeline directly on `pass2/inputs/` confirming all 7 fleets' S1, S2, S3 estimates, unit burdens (`TOR-01 61.19k`, `MXP-02 108.84k`, `VCE-03 104.79k`, `BLQ-04 143.28k`, `GOA-05 114.64k`, `VRN-06 48.12k`, `TRS-07 158.16k`), tier assignments, and total statutory reserve (`EUR 19.2 million`), plus all 21 stated bands (`>= +-3.11%` relative width, admitting every listed valid route).
- **Part B & Gates B to E (Determinism):** PASS.
  - **Gate B (Presence & Vocabulary):** Every operative constant, scope rule, expiry date (`31 December 2026`), tier cut (`EUR 80.0k`, `EUR 130.0k`), flat allocation (`EUR 1.2M`, `2.6M`, `4.5M`), cost weight (`2.2`, `1.0`, `1.3`), and distinctive recommendation term is grounded in `VAP_WRP_2027_Charter.pdf`, `board_warranty_committee_minutes_nov2026.docx`, and `fleet_operating_plan_2027.xlsx`. Zero giveaways.
  - **Gate C (Uniqueness, 19-Row Fork Battery & Margins):** All 19 fork-battery tests from Pass 1 hold identically on Pass 2 (`10/12` files unchanged; `aog_fault_resolution_2024_2026.csv` numerically identical after `egt_margin_c` rename). Zero tier flips across all 1,728 Cartesian valid-route combinations (worst live margin `EUR 8.95k` on BLQ-04; author's grid `EUR 8.08k`; stated band corner `EUR 7.32k`), all expanded forks, and all random-seed reruns (`61,606` vs `12345`, `77777`; `61,130` vs `10001`, `88888`). Every call-flipping approach is pinned out by Charter rules, standard statistical practice, and Charter Section 3.1's 2026 verification checks.
  - **Gates D & E (Analytical Difficulty & Unambiguous Prompt):** Prompt asks for one committed EUR reserve total and exact fleet tier vector plus the three native-unit reliability schedules in the requested CSV and Excel workbook under `APPROVED_2027`; literal prompt replay matches the author's solution identically with zero unpinned semantic forks.

---

## Fix

- **Where:** `none` (`prompt`: none; `input_files`: none; `solution`: none).
- **Disposition:** `APPROVE` (ready to advance).
