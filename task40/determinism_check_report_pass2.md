# Determinism Audit Report (Pass 2) - `task40` (Holistic Audit v6, Determinism Mode)

- **Workspace:** `/tmp/holistic-task40-determinism-mzza2j46`
- **Audit Mode:** `determinism` (Holistic Audit v6 Step 0, Part A, Part B + Gates A-E + Client Guardrails 2026-12-13 / 2026-12-17)
- **Manifest MD5s:**
  - `prompt.txt`: `dd04155f598840de4946733a54cf1468`
  - `target.zip`: `8d3e76b7c6039a6c35cfe59926eea202`
  - `submission.md`: `e793b7a98c1e9c00796b0d3d8d0020c3`
- **Isolation Note:** Per determinism-judge isolation rules, this audit read only the fresh holistic workspace (`audit_prompt.md`, `manifest.json`, and the 12 files in `inputs/target/`). Deliverable files under `golden/` (`fy2027_allowance_dial_forecast.csv`, `fy2027_canvas_automate_rollout_model.xlsx`) are outside the isolated audit workspace and were not opened; all written answer fields from `submission.md` were audited directly.

---

## Executive Verdict & Holistic Audit v6 Summary

- **Verdict:** `DETERMINISTIC` (`pinned`)
- **Disposition:** `APPROVE` *(zero remaining determinism, correctness, text, giveaway, or shipped-document contest defects; see Advisory Policy Note below regarding retained 3-estimator architecture under 2026-12-17 anti-templating rules)*

### Holistic Audit v6 Lines
- `correctness`: `correct` (all 16 committed headline figures and all 25 structural, diagnostic, valid-route, and shortcut figures reproduce cleanly from the refreshed shipped files)
- `figures_checked`: `41` (all independently derived via `python3 -I` in `work/pass2_full_verify.py`)
- `mismatches`: `0` (all four Pass-1 minor discrepancies are fully resolved: unconstrained biprobit `2,564 / 3,923` with `dLL = 913.7` and WA1 `CAD 8.784M`, exact theoretical Brownian first-passage CV `0.8022`, Valid Route 2 raw `|x| <= 3.2 (about 2.55 SD)` giving `4,905`, and exact unrounded Combine lead `CAD 1.225M`)
- `decision_reproduces`: `yes` (`Dial-240`, `CAD 8.046M`, runner-up `Dial-320` at `CAD 6.821M`, lead `+CAD 1.225M`)
- `determinism`: `pinned`
- `unpinned_forks`: `none` (0 of 21 forks flip the call; every defensible rival confirms `Dial-240` inside all committed bands)
- `giveaways`: `none` (zero method names, contest terms, or golden answers found across all 12 shipped files)

---

## Verification of Pass-2 Stage 4 Changes

1. **Commercial Brief (`FY2027_Canvas_Automate_Commercial_Brief.pdf`):** Confirmed the Pass-1 `"Launch Governance and Empirical Fidelity"` contest clause is completely removed. Finance and RevOps conventions (`annual / 12` cadence normalization, `1.36 CAD/USD` FX translation, and `record_state = active` superseding `superseded`) are consolidated cleanly under `"Billing Schedule and Revenue-Operations Accounting Conventions"`.
2. **Infrastructure Note (`fy2027_workspace_runner_architecture.pdf`):** Confirmed `Out-of-Scope Telemetry`, the 6-file `Platform Export` directory table, and econometric signposting (`chain downstream Product Ops alerts onto upstream Data Engineering outputs`) are removed. Header date is `23 December 2026` with footer through `22 December 2026`.
3. **Cross-Table Entity Continuity:** Verified directly in code across all operational tables:
   - `dept_adoption_rollout_history.tsv`: `12,000` workspaces (`5,053` dual-team adopters).
   - `metered_automation_billing.csv` + `legacy_rate_cards.xlsx`: `1,800` unique accounts; **1,800 / 1,800** match dual-team adopters in rollout history.
   - `paid_seat_amendment_ledger.csv`: `3,741` unique accounts; **3,741 / 3,741** match dual-team adopters in rollout history, with **1,770** accounts overlapping directly with metered billing. Pre-logged `log_seat_step` column is removed.
   - `onboarding_utilization_benchmarks.json`: `2,400` unique active `workspace_id` records (**2,400 / 2,400** in dual-team adopters), relabeled to `Pilot-160` through `Pilot-400` (`pilot_free_allowance_runs`) with unequal realistic cohort sizes (`583, 619, 591, 607`).
   - `workspace_sso_login_latency.ndjson`: `2,920` unique workspaces; **2,920 / 2,920** in rollout history.
4. **Authentic 2-Decimal USD Rate Cards:** Verified `Legacy_Metered_Plans` USD overage list rates are strictly 2-decimal values (`0.18, 0.33, 0.51, 0.70`; counts `101, 115, 140, 113`), alongside CAD list rates (`0.25, 0.45, 0.70, 0.95`).

---

## Part A: Refreshed Derivation & Correctness Table

| Quantity | Dial-160 | Dial-240 | Dial-320 | Dial-400 | Author Values (`submission.md`) | Status |
|---|---:|---:|---:|---:|---|---|
| **Step 1: `A_2027(q)`** | `3,797.47` (`3,797`) | `4,894.30` (`4,894`) | `5,625.73` (`5,626`) | `6,143.73` (`6,144`) | `3,797 / 4,894 / 5,626 / 6,144` | **Exact match** |
| **Step 2: `p_pay(q)`** | `90.03%` | `82.96%` | `73.29%` | `61.44%` (`61.45%` rnd) | `90.03% / 82.96% / 73.29% / 61.45%` | **Agree** (<=0.01 pp) |
| **Step 3: `M_exp(q)`** | `1.0975x` | `1.1653x` | `1.0160x` | `0.8703x` | `1.0975x / 1.1653x / 1.0160x / 0.8703x` | **Exact match** |
| **Combine: `V(q)` (CAD M)** | `6.5109` (`6.511`) | `8.0461` (`8.046`) | `6.8207` (`6.821`) | `4.9309` (`4.931`) | `6.511 / 8.046 / 6.821 / 4.931` | **Exact match** |
| **Lead `V(240) - V(320)`** | - | `+1.2254M` (`1.225M`) | - | - | `CAD 1.225M` | **Exact match** |

### Supporting Parameters, Valid Routes & Shortcuts (All Verified)
- **Step 1:** 10 Tamer MLE parameters match to 4 d.p.; unconstrained biprobit (`rho = 0.9884`) yields `2,564 / 3,923`, `-0.32 pp` lift, `dLL = 913.65` (`913.7`); Valid Routes `24-node = 4,894`, `L2 = 4,894`, `|x| <= 3.2 (2.55 SD) = 4,905`, `hist covs = 4,838` all match exactly.
- **Step 2:** Polished Burtless-Hausman MLE recovers `mu_eta = 880.30` (author `880.31`), `sig_eta = 241.89`, `sig_eps = 140.64`, `gamma = 560.13` (author `560.15`), surplus shift `409.9`; raw exceedance (`99.20/97.99/95.25/90.30%`), OLS RF (`gamma = 190.4`, `98.62/96.29/91.44/82.93%`), kink `+-45` clustering (`40.89% vs 12.33%`), and Valid Routes `2-step = 82.95%`, `0.5% trim = 84.58%`, `14-month = 83.07%` all match exactly.
- **Step 3:** Derived `ln(new_seats / prev_seats)` across `16,000` active spells recovers `p_U = 0.6215`, `E[tau] = 8.76817`, `Delta_U = 0.29982`, `Delta_L = 0.23988`, `theta = 2.70031`, `mu = 0.01090`, `sigma = 0.08984`, empirical `CV = 0.8098`, exact analytical theoretical `CV = 0.8022` (now exact match with author `0.8022`), active `z0 = +0.0484 / +0.1189 / -0.0507 / -0.2083`, reset-zero baseline `1.0567x`, and Valid Routes `301x360 = 1.1653x`, `median jumps = 1.1653x`, `99.5th pct wait trim = 1.1680x` all match exactly.
- **Wrong Approach 1 combo:** Unconstrained biprobit + raw exceedance + flat `1.0567x` reproduces Dial-400 `CAD 8.784M` vs Dial-240 `CAD 6.936M` exactly.

---

## Part B: Determinism, Forks & Strongest Rival Summary

- **Fork Stability (Pass 2 refresh):** Re-running the refreshed Step 2 and Step 3 forks confirms zero semantic forks and zero call flips across all 21 forks tested in Pass 1 + Pass 2:
  - Unnormalized legacy rate cards (`K & P` raw): `p_pay = 89.84 / 81.67 / 70.30 / 56.48%` -> Dial-240 still wins (pinned out by Commercial Brief).
  - No FX conversion only: `p_pay = 89.01 / 81.47 / 71.34 / 59.14%` -> Dial-240 still wins (pinned out by Commercial Brief).
  - Including `superseded` rows in Step 3: `M_exp(240) = 1.1653x` (inside band; pinned out by Commercial Brief).
  - End-of-month-12 spot multiplier: `1.2050 / 1.2929 / 1.0915 / 0.9322x` -> Dial-240 still wins (pinned out by Commercial Brief).
  - Individual-audit average over 2,400 active audits: `M_exp(240) = 1.1687x` (strictly inside `1.130x-1.200x` band).
  - Discrete end-of-month `t = 1..12` accrual average: `M_exp(240) = 1.1777x` (strictly inside `1.130x-1.200x` band).
- **Strongest Combined Rival** (`Simultaneous Logit Binary Game + Two-Step BH + Individual-Audit Renewal PDE`):
  - `V(q) = {Dial-160: 6.609M, Dial-240: 8.128M, Dial-320: 6.845M, Dial-400: 4.972M}` -> **Dial-240 wins by `+CAD 1.283M`**, with all 12 tier forecasts inside the author's bands.
- **Gates A-E:** All PASS cleanly.

---

## Client Guardrails Check (Rules 8, 9, and 10)

- **Rule 8 (Zero template closeout):** **PASS.** No generator boilerplate (`F1/F2/F3`, `drop-one lattice`, `Cartesian method grid`, `0/N flips`) appears in `submission.md`.
- **Rule 9 (Zero planted model-selection contests in governing documents):** **PASS.** All contest / empirical-fidelity prescription language has been stripped from both shipped PDFs (`FY2027_Canvas_Automate_Commercial_Brief.pdf` and `fy2027_workspace_runner_architecture.pdf`).
- **Rule 10 (Real-world mirroring & anti-templating):**
  - **Data-level operational continuity:** **RESOLVED.** Cross-table entity continuity across rollout history, metered billing, seat amendments, onboarding audits, and SSO logs is verified (100% linkage to dual-team adopters, 1,770 accounts bridging billing and seat amendments), 2-decimal USD tariffs and unequal pilot cohorts are in place, and pre-logged helper columns are removed.
  - **Advisory Risk Note (retained architecture):** All three independent analytical steps remain parallel structural/econometric estimation steps (`Tamer binary-game MLE`, `Burtless-Hausman kink MLE`, `(S,s) Brownian inversion + PDE`) feeding `V(q)` rather than mixing non-modeling step kinds (`max 1 model_or_estimator_choice` in `guidelines/client/anti-templating-audit-2026-12-17.md`). This does not affect mathematical determinism (`DETERMINISTIC` / `pinned`), and the author has explicitly elected to retain this operational build after clearing `template_check.py` and `construction_tells.py`; logged here strictly as an external-review risk note.

---

## Fix

- **Where:** `none` (for determinism, mathematical correctness, answer-block consistency, and shipped-pack hygiene). All Pass-1 determinism and text discrepancies are closed.
