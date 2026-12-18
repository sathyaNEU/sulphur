# Holistic Audit v6 (Determinism Mode — Pass 2 Verification) — `ag_task14`

**Audit workspace:** `/tmp/holistic-ag_task14-determinism-hqztw30l` (built via `python3 .claude/skills/determinism-check/holistic.py ag_task14 --mode determinism`)  
**Isolation note:** Strictly isolated to the workspace (`audit_prompt.md`, `manifest.json`, `inputs/` [13 files]). `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, and `golden/` were not read. Per the determinism-judge contract (`_pass<n>.md` beside an earlier report, never over it), this pass-2 report is written beside `determinism_check_report.md`.  
**Manifest MD5s (Pass 2):**
- `prompt.txt`: `204137beebfca75d52464af74a097a74` *(byte-identical to Pass 1)*
- `target.zip`: `4259b3525bef1d15c13ed4a76a6071fe` *(byte-identical to Pass 1)*
- `submission.md`: `153d6b76f8dce6300be3065febc42fc0` *(updated from `2cab59313f92a09476feefdbc6f31272`)*

---

## Final Verdict & Audit Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Step 0 (Pre-flight & Anti-Template / Planted-Contest Gate):** `PASS` — All written answer blocks complete; 13 official federal/governing inputs byte-identical; zero planted model-selection contests (`RMSE`/`MAPE`/`BIC`/`CV`/holdout); zero giveaways; zero internal-audit/template closeout language.
- **correctness:** `PASS` — Every deciding figure, Step-by-Step sub-step rule, Valid Route, Combine shortcut, and Tempting Wrong Approach reproduces directly from `inputs/` with zero mismatches.
- **figures_checked:** All `17` deciding figures + all `5` repaired `must_fix` blocks + all newly specified formulas/shortcuts verified in `python3 -I` (in addition to Pass 1's 42-variant fork/seed battery on byte-identical `target.zip`).
- **mismatches:** `none`
- **decision_reproduces:** `yes` (`SEVERE_DEFICIT` at `+3.23%` PRM in `[0.0%, 7.5%)`; `EMERGENCY_PROCUREMENT` at `10.39 GW` shortfall in `[6.0, 14.0) GW`).
- **determinism:** `pinned` (`0` call flips across all defensible single-step ERCO methodologies, the Strongest Rival, and 4 bootstrap seeds; multiplicative log-linear rival refuted directly by computed data check; Step 2d band now covers all defensible storage peak-shaving routes).
- **unpinned_forks:** `none`
- **giveaways:** `none`
- **Margin note (`improve` only, non-blocking per Audit v6 Part B step 7):** Single-step ERCO-only variants span `+1.35% to +5.89%` PRM (`4.54 pp` spread vs `3.23 pp` gap to `0.0%` and `4.27 pp` to `7.5%`) and `7.76 to 12.48 GW` shortfall (`4.72 GW` spread vs `3.61 GW` to `14.0 GW`). Every defensible single-step variant and every ERCO-only combination of the author's Valid Routes remains strictly inside `SEVERE_DEFICIT / EMERGENCY_PROCUREMENT`.
- **must_fix:** `None`

---

## Pass-2 Repair Verification (All 5 Pass-1 `must_fix` Items Confirmed in Code)

| # | Pass-1 `must_fix` Item | Pass-2 `submission.md` Text Verified | Independent `python3 -I` Code Verification | Status |
|---|---|---|---|---|
| 1 | Step 2d day-selection error & narrow band | Step 2 item 4 updated to `"Top-40 overall summer net-load peak days across 2023-2026 (7 days in 2023, 6 in 2024, 4 in 2025, 23 in 2026)"`; band widened to **`45.00% to 61.50%`** across Q2d, Step 2 item 5, and Valid Route 4. | Top-40 overall reproduces **`51.57%`** (`48.87%` full RTE, `48.54%` operable); widened band admits `10/yr` (`47.71%`), actual `26,125 MW` (`46.84%`), pooled `2.02h` (`56.30%`), `2026-only` (`59.01%`), and Strongest Rival 2028-scaled chronological + SOC (`54.0%–61.3%`) while cleanly excluding `100.00%`. | **VERIFIED** |
| 2 | Unfiltered EIA-923 storage ratio (`209.76%`) & `BA/MWH` filter | Replaced `209.76%` with **`338.57%`** (`236-row ERCO Gross / Electric Fuel Consumption`); specified `BA/MWH` filter `Gross > 100 MWh`, `Net < 0`, `Gross < Gross - Net` -> `191` units, `Gross / (Gross - Net) = 82.74%`, median `83.51%`. | Unfiltered 236-row ERCO `Gross / Elec = 338.57%` exact; filtered `BA/MWH` reproduces **`n = 191`**, aggregate **`82.7355%` (`82.74%`)**, and median **`83.5106%` (`83.51%`)** exact. | **VERIFIED** |
| 3 | Battery capacity mislabeled as "nameplate" | Relabeled `26,125.0 MW` across Final Recommendation, Q1d, and Step 1 items 4–5 as `projected grid-deliverable battery storage net summer capability (fallback nameplate)`. | Matches `19,151.5 + 6,973.5 = 26,125.0 MW` Net Summer Capability (Nameplate `26,485.6–26,496.0 MW` stays inside `[23,738.4, 26,908.7]`). | **VERIFIED** |
| 4 | Five unstated rebuild rules in `Step-by-Step` | Added: (a) `Current Year <= 2026` cohort filter on 2024 proposed ERCO units; (b) `75,045.5 - 420.0 = 74,625.5 MW + 1,653.8 = 76,279.3 MW` and `19,151.5 + 6,973.5 = 26,125.0 MW` bridges; (c) `Status in {TS, U, V}` proposed units through 2028 for `1.7259 hr` blended duration + exact `191`-unit `BA/MWH` filter; (d) NOAA 3-day time interpolation + backfill/forward-fill for Austin 1996–1997 (29-yr `98,933 MW` noted) and exact hot-weekday pool `0.37 DFW + 0.28 IAH + 0.125 AUS + 0.125 SAT + 0.10 MAF >= 95.0 F`. | `TS/U/V` `Current Year <= 2028` (`n = 102`) reproduces **`1.725872 hr` (`1.7259 hr`)** exact; exact Step 3 NOAA fill + author weights (`n_pool = 311`) + `default_rng(20280701)` reproduces **`P10 = 91,972.6` (`91,973`)**, **`P50 = 95,036.2` (`95,036`)**, **`P90 = 98,777.0` (`98,777`)**, **`P95 = 99,770.8` (`99,771`)**, and **`tail = 3,740.8` (`3,741 MW`)** to the single megawatt. | **VERIFIED** |
| 5 | Alternatives Box & Combine cleanup | Removed non-ERCO `4-State` from Valid Route 2 (replaced with ERCO-only routes `23,794.5`, `23,011.3`, `19,746.5`, `18,945.8`, `25,497.6 MW`); added log-linear refutation (`102,013 MW`, `+14.24 +/- 7.41` vs `+43.3`, `t = -3.92`) in Valid Route 5; fixed `49.73%` to `49.71%`; clarified Combine shortcuts (`+17.40%` / `+14.56%`, `+51.28%` / `+53.56%`) & Wrong Approach 1 (`OA/OS/SB` operating-tab scope -> `+96.67% / -75.53 GW`); replaced internal-audit closeout prose with verified ERCO single-step span (`+1.35% to +5.89%`, `7.76 to 12.48 GW`). | Wrong Approach 1 (`OP+OA+OS+SB + P28 + midday solar 29,000 + midday wind 7,524.9 + 100% batt` vs `91,088`) reproduces **`+96.67% PRM` and `-75.53 GW`** exact; log-linear interaction under author weights with linear year reproduces **`+14.24 +/- 7.41 MW/(F*yr)`, `t = -3.92`** exact (`+7.93 +/- 7.17`, `t = -4.93` with year FEs); ERCO status-by-tech sits at `19.65–19.93 GW` (`19,746.5 MW` well inside `[15,648.4, 25,497.6]`). | **VERIFIED** |

---

## Fix

**Where:** `none` — ready to proceed.
