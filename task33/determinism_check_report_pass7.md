# Determinism Audit Report — `task33` (Holistic Audit v6, Pre-Platform Determinism Pass 7 — Final Follow-Up Verification)

## Audit Metadata & Verdict Summary

- **Mode:** Holistic Audit v6 (`determinism` mode: Step 0, Part A, Part B, plus Gates A–E; targeted follow-up verification after Pass 6 `FIX_NOW`)
- **Workspace:** `/tmp/holistic-task33-determinism-p8ey9te6` (`13` input files under `inputs/`, isolated execution via `python3 -I`)
- **Manifest MD5s:**
  - `prompt.txt`: `c639a64dc0b62f7e7fb19613c91464da` *(100% byte-identical to Pass 6)*
  - `target.zip`: `760ff60a137d0042b47015af20a99a79` *(100% byte-identical to Pass 6)*
  - `submission.md`: `1b0873ff6d075cedf880f1a34a39cd8d` *(updated strictly for the 3 Pass-6 `MUST FIX` edits)*
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Correctness (`Part A` / Gate A):** `pass`
- **Determinism (`Part B` / Gates B–E):** `pinned`
- **`unpinned_forks`:** `0`
- **`giveaways`:** `0`
- **Rule 8 (Zero template closeout / hygiene):** `PASS`
- **`MUST FIX`:** None

---

## Pass-7 Scope & Diff Audit

A fresh isolated workspace was instantiated via `python3 .claude/skills/determinism-check/holistic.py task33 --mode determinism` (`/tmp/holistic-task33-determinism-p8ey9te6`), confirming `prompt.txt` (`c639a64d...`) and `target.zip` (`760ff60a...`) are byte-for-byte identical to Pass 6. A line-by-line diff against Pass 6 confirms that `submission.md` (`1b0873ff...`) changed **only** at the exact three locations flagged in Pass 6 (Step 1 items 2–3, Step 3 items 3–4, and Alternatives Wrong Approach 2), with zero regressions in Final Recommendation, Supplementary Answers, Combine, Step 2, or Valid Routes 1–6.

---

## Independent Verification of All Three Pass-6 `MUST FIX` Fixes

All three fixes were independently recomputed directly from `/tmp/holistic-task33-determinism-p8ey9te6/inputs/` via `work/verify_pass7.py` (`python3 -I`):

| Pass-6 `MUST FIX` | Location in `submission.md` | Updated Claim | Independently Recomputed Value | Status |
|---|---|---|---|---|
| **Fix #1:** Stale cylinder string scope | Step 1, item 2 | `"superseding 1,258 stale 2026 logger cylinder strings in automated_zero_span_checks_2024_2026.csv"` | Active stations 2026 (`check_utc >= logged_utc`): **`1,258`** stale strings (exact match) | **RESOLVED** |
| **Fix #2:** All-24 firmware classification & portable-ref RMS subset | Step 1, item 3 | `"16 active stations exposed to decaying cylinder batches separate into 6 AUTO_SPAN units and 10 CHECK_ONLY units, while the 8 passivated-only stations split 5 AUTO_SPAN and 3 CHECK_ONLY with near-zero drift; across all 143 non-fault-audit 2026 portable-reference visits (95 valid quarterly audits plus 48 swap verifications), portable-reference closure RMS falls to 2.79% versus 22.81% raw and 27.61% under uniform deflation."` | Under all-years `NO2_PORTABLE_REF_AUDIT` MSE: decay-exposed `16` -> **`6 AUTO_SPAN` / `10 CHECK_ONLY`**; passivated-only `8` -> **`5 AUTO_SPAN`** (`STN-ARD`, `STN-FLA`, `STN-NOR`, `STN-STE`, `STN-VER`) / **`3 CHECK_ONLY`** (`STN-FOR`, `STN-SOG`, `STN-VOS`), including `STN-STE` which reproduces exact Nord-Trondelag `22.17 h/yr`. Across the **`143`** non-fault-audit 2026 portable-ref visits (**`95`** valid quarterly audits + **`48`** swap verifications, excluding hardware-fault audit `WO-2026-03738`): RMS = **`2.79%`** dual vs **`22.81%`** raw and **`27.61%`** uniform deflation (exact match to 0.01%). | **RESOLVED** |
| **Fix #3:** Apples-to-apples PM2.5 20-cell closure RMS | Step 3, items 3–4 & Alternatives Wrong Approach 2 | `"across all 20 district-by-length cells, multi-length block-skewness closure RMS is 0.283 and relative block-variance closure RMS is 0.105"` ... AR(1)-Gaussian `"block-skewness closure RMS 1.238 vs 0.283"` ... i.i.d. Gamma `"relative block-variance closure RMS 0.242 vs 0.105"` (synced identically in Alternatives Wrong Approach 2) | Across all 20 `(district, exposure_days)` cells (`4 districts × {2, 3, 4, 5, 7}`): block-skewness closure RMS (`m3 / s^3`, `bias=True`) = **`0.283`** under AR(1)-Pearson-III vs **`1.238`** under AR(1)-Gaussian (`0.281` vs `1.243` bias-corrected); relative block-variance closure RMS (`ddof=1`) = **`0.105`** under AR(1)-Pearson-III vs **`0.242`** under i.i.d. Gamma. Zero stale `0.102` or `1.357` tokens remain. | **RESOLVED** |

---

## Summary of Unchanged Pass-6 Audit Gates (Carried Forward on Identical Inputs & Committed Figures)

- **Step 0 (Pre-flight):** PASS (all answer fields complete; all 13 input files match VMAMC 2024–2026 records).
- **Part A / Gate A (Solution Correctness):** **PASS.** All 10 regional statutory compliance gates (`VK NO2 7.83 h/yr PASS`, `MD NO2 capture 96.27% PASS`, `NT NO2 22.17 h/yr FAIL`, `BGV O3 NOK 11.46 M/yr FAIL`, `TRD O3 NOK 11.97 M/yr FAIL`, `SOG O3 NOK 0.36 M/yr PASS`, `FI PM2.5 19.63 d/yr FAIL`, `MD PM2.5 16.45 d/yr FAIL`, `VK PM2.5 8.63 d/yr PASS`, `NT PM2.5 6.20 d/yr PASS`), the 5-PASS / 5-FAIL conditional FY2027 accreditation determination, all 6 valid routes, all wrong-approach regional figures, and every intermediate diagnostic count and RMS metric reproduce cleanly from `inputs/`.
- **Part B / Gates B–E (Determinism):** **PINNED** (`unpinned_forks = 0`, `giveaways = 0`). All 22 code-run semantic forks and rivals (including strongest non-linear rival Gaussian-Copula AR(1) and multi-seed Gamma-AR(1) across seeds `77, 101, 2027`) preserve all 10 statutory calls with wide operational margins; every governing constant, rule, tie-break, and action term is grounded in the shipped operational documents; literal prompt-instruction replay matches the golden answer.
- **Rule 8 (Zero Template Closeout / Hygiene):** **PASS.** Automated scan over the updated answer blocks returned zero internal generator boilerplate or forbidden code tags.

---

## Final Decision

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **`MUST FIX`:** None
