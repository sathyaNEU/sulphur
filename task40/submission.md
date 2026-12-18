# Task 40 Submission Blocks: Isarwerk Software GmbH (KantenCAD Cloud FY2027 Live-CoEdit Rollout)

## Final Recommendation

Commission **12 Dedicated CRDT Sync-Cluster shards** for FY2027 Q4 (31 December 2027) across the three KantenCAD Cloud enterprise verticals projected to clear the 60.0% human licensed-seat Live-CoEdit migration standard (rounded up per qualifying vertical under the v4.2 changelog shard-capacity rule):

- **Marine:** 89.02% projected Q4 2027 adoption (15,967 active human seats across 17,937 licensed editors) -> **4 shards**
- **Semiconductor:** 70.69% projected Q4 2027 adoption (15,659 active human seats across 22,152 licensed editors) -> **4 shards**
- **Biomed:** 68.33% projected Q4 2027 adoption (16,337 active human seats across 23,907 licensed editors) -> **4 shards**

Defer **PowerGrid** (43.07%), **Civil** (36.84%), and **Aerospace** (30.43%) on the shared multi-tenant sync cluster through FY2027 and schedule them for FY2028 review. Every qualifying vertical clears 60.0% by at least 8.33 percentage points, while PowerGrid remains 16.93 percentage points below threshold. Across all 819 enterprise organisations (128,669 canonical human licensed editors), projected Q4 2027 active human seats total 71,882 (47,963 across the 3 qualifying verticals). Exact discrete-seat Binomial Markov rollouts, deterministic mean-field rollouts, and nonparametric 2D local-kernel phase-plane estimators on both `(A_t, cc * A_t)` and raw `(A_t, cc)` (including CV-optimal and Silverman bandwidths) all confirm **12 shards** across **Biomed (4)**, **Marine (4)**, and **Semiconductor (4)**.

## How is each model stumped?

*(Pending platform Response 1 run and `/triage-runs task40`.)*

## Supplementary Questions

1. **What are the reconciled 31 December 2026 human licensed-seat Live-CoEdit adoption baselines across PowerGrid, Marine, and Aerospace after resolving multi-hop SSO aliases, read-only viewers, and headless OAuth service bots?**
   - **PowerGrid:** **13.69%** (acceptable band 13.28% to 14.10%; 22,163 canonical human seats; 8,347 active headless `client_credentials` CAD-mirror bots stripped vs 45.07% raw / 49.05% 1-hop JOIN).
   - **Marine:** **28.98%** (acceptable band 28.11% to 29.85%; 17,937 canonical human seats; 11,432 multi-hop 2/3-hop SSO ghost aliases collapsed and 3,936 read-only viewers removed vs 15.30% raw / 18.29% 1-hop JOIN).
   - **Aerospace:** **4.95%** (acceptable band 4.80% to 5.10%; 20,098 canonical human seats; 7,389 active headless CI bots stripped vs 34.24% raw / 37.54% 1-hop JOIN).
   - Across all 819 enterprise organisations, exact Union-Find closure and entitlement/auth filtering establish **128,669** canonical human licensed editors (9.27% clean Dec 2026 adoption overall), stripping 16,543 headless bots, 15,196 multi-hop SSO ghost aliases, and 9,107 read-only viewers.

2. **What share of active enterprise organisations in Aerospace and Civil are operationally eligible to deploy Live-CoEdit by 31 December 2027 once PLM adapter schedules, IT change freezes, BYOK KMS cutovers, and corporate parent security-group WebSocket approvals are replayed?**
   - **Aerospace:** **41.98%** of active enterprise organisations (acceptable band 40.73% to 43.24%), down from 100.00% on planned/KMS dates alone because `Teamcenter_v2` adapters shipping in November 2027 roll across `q4_nov_dec_freeze` into January 2028 alongside `Enovia_V6_Legacy` (February 2028) and deferred corporate parent security-group WebSocket approvals.
   - **Civil:** **43.54%** of active enterprise organisations (acceptable band 42.23% to 44.84%), down from 100.00% on planned/KMS dates alone due to `Civil3D_Link_v3` November 2027 adapter rollover across Q4 change freezes, `Enovia_V6_Legacy`, and parent security-group holds.
   - By contrast, FY2027 Q4 org eligibility is **93.22%** in Marine, **93.01%** in Semiconductor, **96.40%** in Biomed, and **92.91%** in PowerGrid (76.56% overall across 819 orgs, after resolving all 27 missing scanner entries in `org_plugin_dependencies.json` via `agent_heartbeat_telemetry_2026.csv`).

3. **What are the conditional 12-month post-rollout Live-CoEdit adoption forecasts for Semiconductor and Biomed, and what historical 2025-2026 evidence verifies collaboration-graph critical-mass contagion?**
   - **Semiconductor:** **79.28%** conditional 12-month post-rollout org-mean adoption via exact discrete-seat Binomial Markov rollout (acceptable band 72.39% to 88.26%, spanning CV-optimal and smoothed nonparametric 2D local-kernel phase-plane estimators at 78.50% on `(A_t, cc * A_t)` and 78.07% on raw `(A_t, cc)` through deterministic mean-field ODE at 86.42%).
   - **Biomed:** **76.94%** conditional 12-month post-rollout org-mean adoption via exact discrete-seat Binomial Markov rollout (acceptable band 71.27% to 84.71%, spanning CV-optimal and smoothed nonparametric 2D estimators at 75.40% on `(A_t, cc * A_t)` and 75.86% on raw `(A_t, cc)` through deterministic mean-field ODE at 83.15%).
   - **PowerGrid (comparison):** **22.96%** conditional 12-month post-rollout adoption (22.89% mean-field; 22.70% nonparametric 2D `(A_t, cc * A_t)`), reflecting low schematic-pod clustering (`pod_clustering_coeff` mean 0.16 vs 0.64 in Biomed and 0.66 in Semiconductor).
   - **Historical verification (2025-2026 only):** Among unlocked org-months in mid-adoption `A_t in [0.18, 0.34]`, high-clustering orgs (`cc >= 0.48`, `n = 102`) accelerate at **+11.73 pp/mo** versus **+2.03 pp/mo** for low-clustering orgs (`cc <= 0.28`, `n = 169`), an observed bifurcation gap of **+9.70 pp/mo** matched to 0.16 pp by the contagion model (+9.86 pp/mo) while missed by discrete-time survival logit (+3.64 pp/mo) and pooled Bass (+0.07 pp/mo).

## Step-by-Step

### Independent step 1: Canonical Human Seat and Identity Closure

1. Load `workspace_accounts_snapshot_2026_12.csv` (158,150 rows) and `sso_redirect_log_2025_2026.csv` (41,771 redirect edges). Follow every redirect chain transitively to its canonical root account via Union-Find (collapsing 1-hop, 2-hop, and 3-hop M&A migration chains, stripping 15,196 multi-hop ghost shells) and keep `entitlement_role == 'licensed_editor'` (removing 9,107 `readonly_viewer` accounts) to recover exact canonical human seats: 128,669 total (Aerospace 20,098; Marine 17,937; Semiconductor 22,152; Civil 22,412; Biomed 23,907; PowerGrid 22,163).
2. Join `coedit_session_events_2026_12.csv` (85,049 sessions) with `auth_gateway_audit_2026_12.tsv` (96,275 active gateway actors). Retain only interactive human sessions (`oauth_grant_type == 'authorization_code_pkce'` and `interactive_cursor_events > 0`), stripping 16,543 headless `client_credentials` CAD-mirror service accounts (8,347 in PowerGrid, 7,389 in Aerospace).
3. Compute clean 31 December 2026 human adoption rates per vertical across all 128,669 canonical licensed editors.
Result: Reconciled 31 December 2026 clean human Live-CoEdit adoption rates are **13.69%** in PowerGrid (band 13.28% to 14.10%), **28.98%** in Marine (band 28.11% to 29.85%), and **4.95%** in Aerospace (band 4.80% to 5.10%), alongside 10.32% in Civil, 0.93% in Semiconductor, and 0.75% in Biomed (9.27% overall).

### Independent step 2: FY2027 Operational Prerequisite DAG and Change-Freeze Replay

1. Audit `org_release_audit_log_2025_2026.csv` (850 rows) against `org_monthly_coedit_history_2025_2026.csv` (2,042 rows) to verify that 0 of 429 historical `BLOCKED` rollout intervals recorded any Live-CoEdit adoption prior to clearing all four prerequisites (`ERR_PLM_BRIDGE_INCOMPAT`, `ERR_CHANGE_FREEZE_DEFERRED`, `ERR_BYOK_KMS_PENDING`, `ERR_PARENT_SEC_WS_BLOCKED`).
2. Impute the 27 orgs omitted from `org_plugin_dependencies.json` (792 orgs) using `agent_heartbeat_telemetry_2026.csv` (all 819 orgs).
3. For each org in `org_registry_2026.csv`, compute `m_client = max(planned_v42_upgrade_month, plm_adapter_ga_month)` from `plm_adapter_release_roadmap.json`, roll `m_client` past `it_change_freeze` (`q4_nov_dec_freeze` rolls Nov/Dec to Jan of the following year; `semi_annual_jun_dec_freeze` rolls Jun to Jul and Dec to Jan), and take `t_unlock = max(m_client, kms_cutover_month if byok_kms_required else 0, ws_allowlist_approval_month)` via `parent_sec_group_approvals.jsonl` (672 corporate parent groups).
Result: FY2027 Q4 (`<= 2027-12`) operational org eligibility is **41.98%** in Aerospace (band 40.73% to 43.24%) and **43.54%** in Civil (band 42.23% to 44.84%), versus 93.22% in Marine, 93.01% in Semiconductor, 96.40% in Biomed, and 92.91% in PowerGrid (76.56% overall).

### Independent step 3: Collaboration-Graph Critical-Mass Contagion Diffusion

1. Combine `org_monthly_coedit_history_2025_2026.csv` (2025-01 through 2026-11) with reconciled 2026-12 active human user counts and canonical per-org licensed seats to construct unlocked org-month transitions `(A_t, n_at_risk, n_new_adopt)`, joined to `org_collab_graph_metrics_2026.csv` (`pod_clustering_coeff`).
2. Run the observable 2025-2026 phase-transition check in mid-adoption `A_t in [0.18, 0.34]`: high-clustering orgs (`cc >= 0.48`, `n = 102`) accelerate at +11.73 pp/mo versus +2.03 pp/mo for low-clustering orgs (`cc <= 0.28`, `n = 169`), a +9.70 pp/mo bifurcation gap.
3. Fit the state-dependent contagion transition hazard `h(A, cc) = p0 + (q_base + q_peer * sigmoid((cc * A - phi*) / sigma_phi)) * A` via binomial MLE (`p0 = 0.01862`, `q_base = 0.01685`, `q_peer = 0.76035`, `phi* = 0.11156`, `sigma_phi = 0.02021`) and cross-check via exact discrete-seat Binomial Markov expectation, deterministic mean-field ODE, and nonparametric 2D local-kernel phase-plane velocity estimators on both `(A, cc * A)` and raw `(A, cc)`.
Result: Conditional 12-month post-rollout org-mean adoption is **79.28%** in Semiconductor (band 72.39% to 88.26%; 86.42% mean-field; 78.50% nonparametric `(A, cc*A)`; 78.07% raw `(A, cc)`) and **76.94%** in Biomed (band 71.27% to 84.71%; 83.15% mean-field; 75.40% `(A, cc*A)`; 75.86% raw `(A, cc)`), versus 22.96% in PowerGrid, matching the +9.70 pp/mo historical velocity gap to 0.16 pp (+9.86 pp/mo predicted).

### Combine: FY2027 Q4 Vertical Forecast and Shard Sizing

1. Roll every org with `t_unlock <= 2027-12` forward month-by-month from 31 December 2026 to 31 December 2027 (orgs with `t_unlock > 2027-12` contribute 0) via exact discrete-seat Binomial Markov expectation and compute seat-weighted vertical adoption: Marine 89.02% (90.37% mean-field), Semiconductor 70.69% (74.34% mean-field), Biomed 68.33% (71.26% mean-field), PowerGrid 43.07% (43.11% mean-field), Civil 36.84% (37.54% mean-field), Aerospace 30.43% (31.01% mean-field).
2. Apply the `kantencad_v42_changelog.txt` sizing rule (`>= 60.0%` qualifies; `ceil(active_seats / 4500)` shards per qualifying vertical): Marine 4 shards (15,967 seats), Semiconductor 4 shards (15,659 seats), Biomed 4 shards (16,337 seats) -> **12 Dedicated CRDT Sync-Cluster shards** total.

## Alternative Answers / Paths

### Valid routes

- **Deterministic mean-field ODE rollout** of the exact same contagion hazard produces Semiconductor 86.42% (12m) / 74.34% (Q4 2027), Biomed 83.15% (12m) / 71.26% (Q4 2027), Marine 90.37% (Q4 2027), PowerGrid 43.11% (Q4 2027), and files the exact same **12 shards** (`Biomed 4, Marine 4, Semiconductor 4`).
- **Nonparametric 2D local-kernel phase-plane velocity estimators** replacing the parametric threshold completely (including CV-optimal, smoothed, and Silverman bandwidths on both `(A_t, cc * A_t)` and raw `(A_t, cc)`) yield Semiconductor 78.50% (`(A_t, cc * A_t)`) / 78.07% (raw `(A_t, cc)`), Biomed 75.40% / 75.86%, and PowerGrid 22.70% / 22.96%, confirming **12 shards** under both exact Binomial Markov and mean-field rollouts.
- **Alternative threshold links and operational boundaries** including **probit threshold** (Semiconductor 79.00%, Biomed 76.64%), **piecewise-hinge Bass** (Semiconductor 77.55%, Biomed 75.01%), **2026-only MLE** (Semiconductor 79.55%, Biomed 77.23%), requiring `>= 2` Dec-2026 interactive cursor events, omitting the 27 heartbeat PLM fallbacks, or imposing a 1-month Dec-2027 soak cutoff all confirm **12 shards**.

### Tempting wrong approaches

1. **Standard 1-hop SSO JOIN + Planned/KMS Eligibility + Discrete-Time Survival Logit (`age, age^2, cc, vertical`):** Retaining 2/3-hop SSO ghost seats in the denominator and carrying persistent headless `client_credentials` bot inflation forward alongside planned/KMS unlock dates and survival logit projects Aerospace 99.03%, Civil 92.15%, and PowerGrid 95.40% while holding Marine (56.96%), Semiconductor (59.88%), and Biomed (59.16%) below 60.0%, sizing **15 shards** across the exact complement `{Aerospace, Civil, PowerGrid}` (0 of 6 verticals right). This is ruled out by three data checks: 2/3-hop redirect chains in `sso_redirect_log_2025_2026.csv` and zero-cursor `client_credentials` tokens in `auth_gateway_audit_2026_12.tsv`, 429 historical `BLOCKED` rollout audits in `org_release_audit_log_2025_2026.csv` with 0 adoptions while blocked, and the +9.70 pp/mo historical velocity bifurcation where discrete-time survival logit predicts only +3.64 pp/mo.
2. **Pooled Bass `(p, q)` Diffusion or Unconstrained Eligibility Shortcuts:** Dropping clustering-dependent contagion via pooled Bass predicts identical 53.96% 12-month adoption across all verticals (pushing PowerGrid to 80.28% while pulling Semiconductor to 49.86% and Biomed to 49.69%), sizing **8 shards** on `{Marine, PowerGrid}`, and is ruled out by the data check showing +0.07 pp/mo predicted mid-adoption velocity gap versus +9.70 pp/mo observed. Dropping the operational prerequisite DAG alone under exact Markov sends Aerospace to 79.21% and Civil to 79.75%, over-provisioning **20 shards** across 5 verticals (4 shards each), and is ruled out by the `org_release_audit_log_2025_2026.csv` data check (0 adoptions across 429 blocked intervals).
