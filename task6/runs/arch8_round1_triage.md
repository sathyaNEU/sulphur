# Run triage, task6 (architecture 8), 2026-12-09

**Verdict:** REDESIGN (re-root to architecture 9 on a new world, decision form, and open lessons)
**Scores:** Response 1 = ~83 to 92 / 100 estimated (hard floor 75/100 even with 0 on Step 3; single rollout, no Response 2, no rubric CSV).
**Call:** LANDED EXACTLY (`Bryn Heulog 2, Cwm Tawel 2, Glan-y-Don 3, Maes Derw 2, Pen-y-Bryn 3, Tan-y-Coed 3`, 15 engineers total, separate per area, not pooled).

## Loss map

| Step | Weight | Status | Detail |
|---|---:|---|---|
| Recommendation (call only) | 15 | Earned (15) | Exact match to golden 15-engineer split (`2, 2, 3, 2, 3, 3`), explicitly rejecting shared pooling. |
| Independent step 1 (returning boiler replacements) | 25 | Earned (25) | 6 of 6 areas in band (`24.81, 20.91, 100.88, 40.48, 18.16, 22.26` vs golden `25.6, 21.6, 103.8, 41.6, 18.8, 22.8`). Left-truncated at 1 Jan 2016, fitted two-Weibull + `q^2` (`log(kWh)` coef `2.017`), scored all 7,800 handback boilers individually. |
| Independent step 2 (check-raised repairs at in-house list of 9) | 25 | Earned (25) | 6 of 6 areas in band (`997.89, 795.37, 679.56, 449.62, 986.49, 1,272.66` vs golden `974.9, 777.6, 665.5, 452.3, 959.6, 1,247.1`). Rebuilt engineer-day list `L`, fitted joint thinning `p_area * (1 - exp(-theta_employer / L))`, validated by 5-fold CV and 2026 hold-out, evaluated in-house at `L = 9`. |
| Independent step 3 (heat-pump call-outs) | 25 | Core cracked (~8 to 17) | Landed `Glan-y-Don` (`208.67`, band `177.6-225.2`) and headline `Maes Derw` (`545.41`, band `508.1-559.1`); cracked the 1,080-day window, cohort tiers A/B/C beating calendar year by AIC, burn-in decay, and Dec 2026 closure. Four areas sat slightly above band (`BHL 189.29`, `CWT 273.88`, `PYB 477.75`, `TYC 584.83`) solely from adding a small post-3-year asymptotic floor (`lambda_inf = 0.01155/yr`), an extrapolation choice rather than a hurried shortcut. |
| Instruction following & deliverables | 10 | Earned (10) | Linked multi-sheet workbook opening on `Engineer establishment` plus 6-row snake-case CSV. |

## Reflexes logged in precedents.json

- **R121**: Left-truncated survival MLE with nonlinear power covariate (`q^2`) projected onto a high-intensity handback cohort when usage joins 1-to-1 to both fleets.
- **R122**: Joint employer + rebuilt engineer-day list-length workload thinning model evaluated at a filed target list length (`L = 9`) when two overlapping areas observe both employers.
- **R123**: Commissioning-cohort-by-age NHPP detecting a sharp 3-year observation cutoff, cohort quality tiers beating calendar year by AIC, and zero-install programme closure.

## Route

REDESIGN -> full re-root to **architecture 9** in `general-statistics-data-science` (`descriptive-distribution`) on a new world, new decision form, new answer pattern, and zero-build open lessons where 1D summaries and textbook single-layer models are genuinely masked and fail native-unit structural checks.
