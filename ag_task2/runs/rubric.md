# Platform Holistic Audit v6 (One Model) - ag_task2 v8c (2026-12-16)

Verdict: **passed** ("Your task passes and can be submitted as it is.")
Response score: **0.17** (0.22 if the two file-located items 8 and 9 were credited; the response's files were not available in the workspace).

## Required non-blocking items
1. Add the response's occupancy route to tempting-wrong list in the alternatives box: per-municipality four-component full-covariance Gaussian mixture, choosing log or raw scaling by block fit and treating the component closest to the vacant blocks as vacant (~72.5% to 73.2% Vzhodna, ~EUR 341 million Tier IV), ruled out because it predicts ~99.8% occupied in Celje `BLK-SI03-02` where inspectors verified 4 of 47 dwellings vacant (`91.49%`), inconsistent with Resolution Section 2 field verification records.
2. Note (informational, non-blocking): Step 1 sits near the overused lesson "pooled effect does not transfer to a target with a different mix" due to channel stratification, though the core correction differs (re-estimating an unknown target prior by EM under a stable class-conditional distribution rather than reweighting to a known target mix). R2 and R3 are clear; hard count stays at 3.

## Platform Rubric Table

| # | Criterion | Points | Step | Response |
|---|---|---|---|---|
| 1 | Assigns Zahodna Slovenija to Tier II and Vzhodna Slovenija to Tier III | 15 | Rec | Fail |
| 2 | Zahodna PrimaryShare between 93.2% and 98.97% | 12 | 1 | Fail |
| 3 | Vzhodna PrimaryShare between 68.5% and 72.5% | 13 | 1 | Fail |
| 4 | Zahodna entitlement between EUR 360 and EUR 450 per household | 12 | 2 | Fail |
| 5 | Vzhodna entitlement between EUR 1,450 and EUR 1,545 per household | 13 | 2 | Fail |
| 6 | Zahodna ActiveOcc between 83.6% and 88.8% | 12 | 3 | Pass |
| 7 | Vzhodna ActiveOcc between 55.9% and 59.5% | 13 | 3 | Fail |
| 8 | Workbook and JSON give a sensitivity range for each treasury | 3 | Other | Fail (files absent) |
| 9 | Workbook and JSON report eligible households (thousands) and liability (EUR millions) per treasury | 2 | Other | Fail (files absent) |
| IF | Instruction following (5 items, 1 point each) | 5 | | 5/5 |
| | **Score** | **100** | | **0.17** |

Stumped the response: items 1 to 5 and 7 (steps 1, 2, and 3).
The response got right: item 6 (step 3).
Items 8 and 9 failed only because the response's files were not available to check; with them credited the score would be 0.22.

## Summary
- correctness: passed
- determinism: pinned
- gate: response 0.17, passed (below 0.50), one response (thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 13%
- verdict: passed
