# ag_task2 v5 Platform Response 1 (2026-12-13)

- **Duration / Resources:** 2h 12m, 219 resources
- **Golden Call:** Zahodna Slovenija Tier II (EUR 215.75M), Vzhodna Slovenija Tier III (EUR 243.71M)
- **Response 1 Call:** Zahodna Slovenija Tier I (EUR 179.18M), Vzhodna Slovenija Tier IV (EUR 273.82M) — **BOTH WRONG**
- **Step-by-step Outcome:**
  - Recommendation: **MISS** (`0/15`) — both treasuries misclassified.
  - Step 1 (`PrimaryShare`): **STUMPED** (`0/18.75`) — Zahodna `82.58%` vs golden `95.59%` (`[92.73, 98.46]`, `-13.0 pp`, refuted by 2026 covariates at `|z| = 40.3`); Vzhodna `91.11%` vs golden `81.63%` (`[79.19, 84.08]`, `+9.5 pp`, refuted at `|z| = 25.2`). Model fitted discriminative logit with an `audit_year` dummy and linearly extrapolated `audit_year = 2` into 2026 instead of running generative prior-shift deconvolution on unlabeled 2026 covariates.
  - Step 2 (`Entitlement`): **CRACKED** (`18.75/18.75`) — `EUR 637.65 / 840.88` vs golden `644.80 / 856.97` (through-origin reversal on 2025 calibration file).
  - Step 3 (`PermitLapse`): **CRACKED** (`18.75/18.75`) — `49.28k / 17.58k` vs golden `50.12k / 17.11k` (direct discrete hazard + terminal cause shares from labeled SQLite events).
  - Step 4 (`ActiveOcc`): **CRACKED** (`18.75/18.75`) — `95.23% / 85.62%` vs golden `95.82% / 83.94%` (linear `coverage_days` + `annualized_units` logit on 2025 snapshots bypassed accrual conservation because 2025 coverage range overlapped 79-83% of 2026).
  - Estimated v6 score: **~66 / 100** (above 50 bar; Holistic Audit skipped per user rule; routed straight to v6 3-step `25/25/25` hardening keeping Step 1 and replacing Steps 2-4 with two brand-new `[PURE-OPEN]` stumps).

## Verbatim Response 1

Reviewed 219 resources
· 2h 12m
Recommendation. Zahodna Slovenija requires Tier I (Standard Reserve), with a projected CY 2027 liability of EUR 179.18 million; Vzhodna Slovenija requires Tier IV (Emergency Reserve), with a projected CY 2027 liability of EUR 273.82 million.
The decision uses each treasury's point-estimate liability independently, under the left-inclusive statutory brackets. Zahodna's liability is EUR 179.178 million against the Tier I bracket [0, 205) and cap of EUR 205.0 million, leaving EUR 25.822 million of headroom and 87.4% of cap used. Vzhodna's liability is EUR 273.820 million, inside Tier IV [255, ∞); its cap is EUR 295.0 million, leaving EUR 21.180 million of headroom and 92.8% of cap used. Sensitivities below are ranges, not alternative tier votes.

Final answers. Figures are rounded for reading; the workbook and JSON retain full precision. Each answer is in the workbook (00 Filing Summary table B, 06 Regional Build rows 13-24, and the component sheets) and in slovenia_2027_equalization_filing.json (filings[0] for Zahodna, filings[1] for Vzhodna).
Zahodna Slovenija (SI04, Ljubljana; certified stock 420.0 thousand dwellings)
Requires Tier I (Standard Reserve), bracket [EUR 0.0, 205.0) million, cap EUR 205.0 million, headroom EUR 25.822 million; liability share of cap 0.8740.
PrimaryShare 82.576% habitual primary residence (non-resident share 17.424%); 95% model-based interval 79.240%-85.912%.
ActiveOcc 95.229% full-year active occupancy (vacancy 4.771%); interval 94.553%-95.905%.
Entitlement EUR 637.65 per eligible resident household per year; interval EUR 620.48-654.82.
PermitLapse 49.276 thousand households (49,276 households), split into 45.103 thousand early mid-term departures and 4.173 thousand actual unrenewed expirations; interval 48.009-50.542 thousand.
Gross resident housing stock 330.271 thousand households: 420.0 × 0.8257597 × 0.9522864 = 330.2710803.
Eligible households 280.995 thousand households, i.e. 280,995 households: 330.2710803 - 49.2757275 = 280.9953528.
Projected liability EUR 179.178 million: 280.9953528 × 637.6545293 / 1000 = 179.1779595.

Vzhodna Slovenija (SI03, Maribor; certified stock 440.0 thousand dwellings)
Requires Tier IV (Emergency Reserve), bracket [EUR 255.0, ∞) million, cap EUR 295.0 million, headroom EUR 21.180 million; liability share 0.9282.
PrimaryShare 91.109% (non-resident 8.891%); interval 89.860%-92.358%.
ActiveOcc 85.616% (vacancy 14.384%); interval 83.980%-87.252%.
Entitlement EUR 840.88 per household per year; interval EUR 805.66-876.09.
PermitLapse 17.582 thousand households (17,582 households): 6.672 thousand early departures and 10.910 thousand actual unrenewed expirations; interval 16.611-18.552 thousand.
Gross stock 343.218 thousand households: 440.0 × 0.9110912 × 0.8561621 = 343.2183656.
Eligible households 325.636 thousand households, i.e. 325,636 households: 343.2183656 - 17.5818791 = 325.6364864.
Projected liability EUR 273.820 million: 325.6364864 × 840.8772079 / 1000 = 273.8202995.

Summary of methods used by Response 1:
- PrimaryShare: Separate logistic models per treasury x filing channel on postal/tax/municipal indices + audit_year indicator (2024=0, 2025=1), extrapolated linearly to audit_year=2 for 2026 signs-of-life (Zahodna year terms -1.012 / -1.171 -> 82.576%; Vzhodna -0.092 / +0.047 -> 91.109%).
- ActiveOcc: Pooled CY 2025 logit on utility_posted_index + coverage_days + annualized billed units (log-loss 0.2504, AUC 0.7983), scored on 2026 snapshots (95.229% / 85.616%).
- Entitlement: Through-origin structural reversal true_hat = (reported - gamma*prompt)/(1-gamma) fitted per treasury x mode on 2025 tax calibration (EUR 637.65 / 840.88).
- PermitLapse: Constant discrete monthly mid-term hazard + observed 2024-2026 terminal actual-unrenewed expiry shares by treasury x permit class (49.276k / 17.582k).
