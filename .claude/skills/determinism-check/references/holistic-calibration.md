# The judge's holistic mode against the platform's own audits

The `determinism-judge` replays the platform's Holistic Audit v6 (`guidelines/client/quality-checks/
holistic-audit-v6-2026-12-07.md`, the in-task check since 2026-12-07; the rows below were replayed under the
version each names). This file records each blind replay on a cut the platform has already audited,
beside the platform's verdict, so an in-house verdict is read for what it has been seen to predict. Add a row
whenever the platform's audit returns on a cut the judge has also replayed.

## Record

| Cut | Platform audit | In-house replay | Agreement |
|---|---|---|---|
| task9 architecture 5, first pair (commit 04ba9cc; prompt 9302eaac, pack cab943e8) | v2, 2026-11-22, no code run (`task9/runs/holistic_audit_v2_2026-11-22.md`): failed, score 2, determinism not_pinned, depth level 4; three pins asked | v4 holistic mode, 2026-12-04, blind scratch copy, 31 tool calls (`task9/runs/holistic_check_v4_calibration_arch5_pair1.md`): failed, score 2, determinism not_pinned, depth level 4; rubric Run 1 0.58, Run 2 0.46, mean 0.52 (provisional); one pin asked | verdict, score, failing condition and depth the same; the deciding fork the same to the figure; two of the platform's three forks ruled forced by the replay |

## task9 architecture 5, first pair, fork by fork

| Fork | Platform v2 | In-house replay | Reading |
|---|---|---|---|
| A roadmap release on a family's pinned weeks | not pinned: calendar weeks 4.00 (monitor), golden 6.65 (plan), unnetted 10.27 (escalation), both runs on 10.27 | not pinned: 10.27 against 6.65, both runs on exactly 10.27, convention `unstated`, NO PIN FOUND; standard 2.1 quoted for the runs' side; no shipped run is on pinned views, so no figure can show it | the same, the platform's first pin |
| The pinned-views share, plan or actual use | not pinned: nothing tells the solver the share means realised adoption rather than the filed plan; both runs on 92.86 | `forced`: the prompt's "will run", and the 42 past family rollouts first used 2.7 to 30.7 weeks after completion (median 13.4), so the planned weeks fail as a forecast | different: the replay took a data refutation as the pin for a reading both runs drew from a filed document's words |
| How a warm-started refit's noise carries | not pinned on the golden's own sensitivity figures: 3.57 (endpoint), 6.89 (golden), 8.77 (free fit), 12.87 (thirteen refits) | pinned by computed figures: the endpoint route predicts a first-gap mean-square change of 50.93 against the record's 42.34; thirteen whole pairs fit 10 to 50 times worse in every family; the free fit implies a replicate variance of 17.44 against 12.74 measured | different, but the platform's v3 audit, running code on the repaired cut, computed the same refutations (17.44, the r of 0.92) |

## What the record says so far (one cut)

- **The fork both runs took with nothing filed against it is found, and to the figure.** The replay named the same
  deciding fork, the same rival figure, and both runs on it. It drew the same verdict and score.
- **Where the platform's auditor ran no code, the replay refuted rivals the platform left open.** On the noise
  fork the refutations are the ones the platform's own code-running v3 audit later used, so the replay reads that
  fork the way a code-running audit does.
- **The replay was more lenient than the platform on a definitional fork.** Both runs read the pinned-views share
  off a filed calendar's planned weeks, and the replay called the golden's actual-use reading forced. It pointed
  to the prompt's "will run" and to data showing that the plan forecasts badly. The platform called the same
  reading open, and the author agreed and reworded the ask. The audit's own Part B step 8 says "Learnable from the
  data is not enough on its own", and step 5 says a reading the runs justify from a document is strong evidence
  for `unstated`.
- **So read an in-house `forced` with care.** Where both runs took a document's own words, and the replay's pin is
  data showing that reading forecasts badly rather than words that select the golden's quantity, treat the call as
  a review risk: a pin in business wording is cheap before submission.
