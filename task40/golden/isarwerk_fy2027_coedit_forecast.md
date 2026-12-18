# KantenCAD Cloud FY2027 Live-CoEdit Rollout & Dedicated CRDT Sync-Cluster Sizing

**Prepared by:** Dunja Margraf (Head of Product Analytics) & Gislinde Sontag (VP Platform Engineering)
**Organisation:** Isarwerk Software GmbH (Munich & Stuttgart)
**As-of Date:** 31 December 2026 | **Target Sizing Date:** 31 December 2027 (FY2027 Q4)

## 1. Executive Recommendation

Commission **12 Dedicated CRDT Sync-Cluster shards** for FY2027 Q4 across the three enterprise verticals exceeding the 60.0% human licensed-seat Live-CoEdit migration standard (4,500 active human seats per shard, rounded up per qualifying vertical):

- **Marine:** 89.02% projected Q4 2027 adoption (15,967 active human seats across 17,937 licensed editors) -> **4 shards**
- **Semiconductor:** 70.69% projected Q4 2027 adoption (15,659 active human seats across 22,152 licensed editors) -> **4 shards**
- **Biomed:** 68.33% projected Q4 2027 adoption (16,337 active human seats across 23,907 licensed editors) -> **4 shards**

Defer **PowerGrid** (43.07%), **Civil** (36.84%), and **Aerospace** (30.43%) on the shared multi-tenant cluster through FY2027. Every qualifying vertical clears 60.0% by at least +8.33 percentage points, while the highest deferred vertical (PowerGrid) sits 16.93 percentage points below threshold. Exact discrete-seat Binomial Markov rollouts, deterministic mean-field rollouts, nonparametric 2D phase-plane velocity estimators on both `(A_t, cc * A_t)` and raw `(A_t, cc)`, and operational boundary variants all confirm **12 shards** across the identical three verticals.

## 2. Vertical Forecast Summary (31 December 2027)

| Vertical | Active Orgs | Canonical Human Seats | Dec 2026 Clean Adoption | FY2027 Q4 Org Eligibility | 12m Post-Rollout Adoption | Forecast Q4 2027 Adoption | Projected Active Seats | FY2027 Action | Dedicated Shards |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| Aerospace | 131 | 20,098 | 4.95% | 41.98% | 71.84% | 30.43% | 6,116 | Defer to FY2028 | 0 |
| Marine | 118 | 17,937 | 28.98% | 93.22% | 67.69% | 89.02% | 15,967 | FY2027 Migration | 4 |
| Semiconductor | 143 | 22,152 | 0.93% | 93.01% | 79.28% | 70.69% | 15,659 | FY2027 Migration | 4 |
| Civil | 147 | 22,412 | 10.32% | 43.54% | 70.03% | 36.84% | 8,256 | Defer to FY2028 | 0 |
| Biomed | 139 | 23,907 | 0.75% | 96.40% | 76.94% | 68.33% | 16,337 | FY2027 Migration | 4 |
| PowerGrid | 141 | 22,163 | 13.69% | 92.91% | 22.96% | 43.07% | 9,547 | Defer to FY2028 | 0 |
| **Total** | **819** | **128,669** | **9.27%** | **76.56%** | **64.76%** | **55.87%** | **71,882** (47,963 qualifying) | **3 of 6 migrate** | **12** |

## 3. Baseline Identity & Seat Closure (31 December 2026)

Raw account snapshots (`workspace_accounts_snapshot_2026_12.csv`, 158,150 rows) and December Live-CoEdit sync sessions (`coedit_session_events_2026_12.csv`, 85,049 rows) suffer opposite-signed distortion across verticals:

1. **Multi-hop SSO redirect chains:** Exact transitive Union-Find closure over `sso_redirect_log_2025_2026.csv` (41,771 edges) collapses 1-hop, 2-hop, and 3-hop legacy migration shells (15,196 multi-hop ghost accounts removed, including 11,432 in Marine alone). A standard 1-hop LEFT JOIN leaves all 2-hop and 3-hop chains uncollapsed and depresses Marine's Dec 2026 rate to 18.29% (vs 28.98% clean; raw 15.30%).
2. **Read-only viewer exclusion:** Filtering `entitlement_role == 'licensed_editor'` strips 9,107 unlicensed external share-link viewers (3,936 in Marine), restoring the exact denominator of **128,669** canonical human licensed editors.
3. **Headless OAuth service accounts:** Joining `auth_gateway_audit_2026_12.tsv` (96,275 rows) removes 16,543 headless `client_credentials` CAD-mirror service tokens emitting zero interactive cursor events (8,347 in PowerGrid, 7,389 in Aerospace). Clean Dec 2026 human adoption drops from 45.07% raw to **13.69%** in PowerGrid and from 34.24% raw to **4.95%** in Aerospace.

## 4. FY2027 Prerequisite DAG & IT Change-Freeze Replay

Auditing `org_release_audit_log_2025_2026.csv` across 2025-2026 shows **0 of 429** blocked org-months recorded any Live-CoEdit adoption prior to clearing all four prerequisites:

- **PLM bridge adapter compatibility:** Imputing the 27 orgs omitted from `org_plugin_dependencies.json` via `agent_heartbeat_telemetry_2026.csv` and joining `plm_adapter_release_roadmap.json` defers `Teamcenter_v2` and `Civil3D_Link_v3` upgrades until November 2027 (`2027-11`) and `Enovia_V6_Legacy` until February 2028 (`2028-02`).
- **IT change-freeze rollover:** Orgs under `q4_nov_dec_freeze` cannot apply a November 2027 adapter patch during the Q4 freeze, rolling effective deployment to January 2028 (`2028-01`).
- **BYOK KMS & Parent Security Groups:** Combining `kms_cutover_month` with inherited corporate parent approvals across `672` groups in `parent_sec_group_approvals.jsonl` caps FY2027 Q4 org eligibility at **41.98%** in Aerospace and **43.54%** in Civil (vs 92.91% to 96.40% in Marine, Semiconductor, Biomed, and PowerGrid).

## 5. Collaboration-Graph Critical-Mass Contagion & Validation

Monthly unlocked transitions (`org_monthly_coedit_history_2025_2026.csv` for 2025-01 to 2026-11 plus reconciled 2026-12) exhibit a sharp within-organisation phase transition when local active schematic-pod share (`pod_clustering_coeff * A_t`) crosses `phi* = 0.112`:

- **Observable historical verification (zero FY2027 data):** Among 2025-2026 org-months in mid-adoption `A_t in [0.18, 0.34]`, high-clustering orgs (`cc >= 0.48`, `n = 102`) accelerate at **+11.73 pp/mo** versus **+2.03 pp/mo** for low-clustering orgs (`cc <= 0.28`, `n = 169`), a gap of **+9.70 pp/mo**.
- **Model comparison:** The logistic-threshold contagion MLE reproduces **+9.86 pp/mo** (error 0.16 pp), whereas discrete-time survival logit (`+3.64 pp/mo`), vertical mean hazard (`+2.14 pp/mo`), and pooled Bass (`+0.07 pp/mo`) miss the bifurcation by more than 6.0 percentage points per month.
- **Exact Markov, Mean-Field, and Nonparametric confirmation:** Evaluating expected 12-month post-rollout adoption via the exact discrete-seat Binomial Markov chain gives **79.28%** for Semiconductor (86.42% mean-field; 78.50% nonparametric 2D `(A, cc*A)`; 78.07% raw `(A, cc)`), **76.94%** for Biomed (83.15% mean-field; 75.40% `(A, cc*A)`; 75.86% raw `(A, cc)`), and **22.96%** for PowerGrid, confirming the exact **12-shard** migration call across every specification.

## 6. Sensitivity & Alternative Approaches Rejected

- **Cross-method stability:** Varying Step 1 cursor-event thresholds (`>= 1` vs `>= 2`), Step 2 heartbeat fallback and Dec-2027 soak cutoffs, and Step 3 estimators (exact discrete-seat Binomial Markov, mean-field ODE, nonparametric 2D kernels on `(A, cc*A)` and raw `(A, cc)`, probit threshold, piecewise-hinge Bass, and 2026-only MLE) yields **12 shards** across `{Biomed, Marine, Semiconductor}` in every combination.
- **Rejected shortcuts:** Raw un-reconciled counts + no DAG + linear velocity sizes **8 shards** (`Aerospace, PowerGrid`); 1-hop SSO JOIN + planned/KMS dates + discrete-time survival logit sizes **15 shards** across the exact complement (`Aerospace, Civil, PowerGrid`); skipping Step 1 alone flips Marine out and PowerGrid in (12 or 12 shards); skipping Step 2 alone adds Aerospace and Civil (22 shards); skipping Step 3 alone drops Semiconductor and Biomed (4 shards).
