# task40 v4 Design Note: Isarwerk Software GmbH (KantenCAD Cloud FY2027 Live-CoEdit Rollout Forecast)

## Stump core

Proved in `task40/generator/core.py` (`python3 task40/generator/core.py` -> `CORE PASS level 5`, 36/36 checks green, 100% entity-conserved unified database `build_isarwerk_production_db(seed=4044026)`):

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Aerospace | 0.60 | 0.4356 | 0.00931 | 0.6712 | 0.6712 | 0.9885 | S2 |
| Biomed | 0.60 | 0.7470 | 0.02210 | 0.2240 | 0.2240 | 0.5561 | forced |
| Civil | 0.60 | 0.4207 | 0.00702 | 0.5112 | 0.5112 | 0.9072 | forced |
| Marine | 0.60 | 0.8811 | 0.01810 | 0.2971 | 0.2971 | 0.5553 | forced |
| PowerGrid | 0.60 | 0.5406 | 0.00858 | 0.6574 | 0.6574 | 0.9744 | S1 |
| Semiconductor | 0.60 | 0.7480 | 0.01440 | 0.2311 | 0.2311 | 0.5652 | S3 |

| Run route | Call | Aerospace | Biomed | Civil | Marine | PowerGrid | Semiconductor |
|---|---|---|---|---|---|---|---|
| calibrated | wrong | 0.7002 | 0.6280 | 0.7128 | 0.8296 | 0.8355 | 0.6278 |
| cutoff | wrong | 0.5279 | 0.2192 | 0.2924 | 0.3429 | 0.6972 | 0.2219 |
| generous | wrong | 0.0880 | 0.3954 | 0.1637 | 0.3952 | 0.4685 | 0.4015 |
| hedge | wrong | 0.6712 | 0.2240 | 0.5112 | 0.2971 | 0.6574 | 0.2311 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_S1_power_2026 | Step1 | 0.1772 | 0.1719 to 0.1826 | moves | - | - | lost |
| F2_S1_marine_2026 | Step1 | 0.2435 | 0.2362 to 0.2508 | moves | - | - | lost |
| F3_S1_aero_2026 | Step1 | 0.0935 | 0.0907 to 0.0963 | moves | - | - | lost |
| F4_S2_aero_elig | Step2 | 0.5175 | 0.5020 to 0.5330 | - | moves | - | lost |
| F5_S2_civil_elig | Step2 | 0.5212 | 0.5055 to 0.5368 | - | moves | - | lost |
| F6_S3_semi_12m | Step3 | 0.8241 | 0.7994 to 0.8488 | - | - | moves | lost |
| F7_S3_biomed_12m | Step3 | 0.8039 | 0.7719 to 0.8280 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 35 |
| cutoff run route | wrong | 35 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

`CORE PASS level 5  task40`

Unobserved part: Which of Isarwerk Software GmbH's six enterprise verticals (`Aerospace`, `Marine`, `Semiconductor`, `Civil`, `Biomed`, `PowerGrid`) will reach at least `60.0%` (`0.600`) human licensed-seat adoption of KantenCAD Cloud `Live-CoEdit` by 31 December 2027 (`2027-Q4`), qualifying for mandatory Dedicated CRDT Sync-Cluster migration. No single shipped file holds (S1) exact canonical human licensed editor denominators and interactive human Live-CoEdit counts net of multi-hop SSO migration aliases, read-only share-link viewers, and headless OAuth `client_credentials` CAD-mirror service accounts, (S2) effective FY2027 org-level Live-CoEdit unlock months across legacy PLM bridge adapter schedules, enterprise IT change-freeze calendar rollovers, BYOK KMS cutovers, and inherited corporate parent security-group WebSocket approvals, or (S3) Q4 2027 post-ignition adoption trajectories for high-clustering verticals (`Semiconductor`, `Biomed`) whose primary unlock wave occurred in Q4 2026 to Q1 2027.

Instruments: (S1) `workspace_accounts_snapshot_2026_12.csv` (~85,500 account rows across 3,427 orgs) and `coedit_session_events_2026_12.csv` (~31,500 active actor rows) report raw Dec 2026 adoption rates of `PowerGrid 45.67%`, `Aerospace 35.16%`, and `Marine 13.71%`; resolving 1-hop, 2-hop, and 3-hop redirect chains in `sso_redirect_log_2025_2026.csv` via exact transitive Union-Find closure (`8,177` multi-hop ghost aliases collapsed), filtering `entitlement_role == 'licensed_editor'` (`5,008` read-only viewers removed), and joining `auth_gateway_audit_2026_12.tsv` (`oauth_grant_type == 'authorization_code_pkce'` and `interactive_cursor_events > 0`, removing `8,047` headless `client_credentials` CAD-mirror bots) restores exact human Dec 2026 adoption (`PowerGrid 17.72%`, `Marine 24.35%`, `Aerospace 9.35%`); (S2) `org_registry_2026.csv` lists planned `v4.2` client upgrades and BYOK KMS dates showing `100%` planned FY2027 eligibility, while `org_plugin_dependencies.json` (with `131` missing scanner entries resolved via `agent_heartbeat_telemetry_2026.csv`), `plm_adapter_release_roadmap.json`, `parent_sec_group_approvals.jsonl` (`2,809` corporate parent security groups), and `org_release_audit_log_2025_2026.csv` (`1,808` historical blocked rollout audits with `0/1,808` adoption while blocked) reveal true FY2027 Q4 eligibility (`Aerospace 51.75%`, `Civil 52.12%`, `Marine 94.79%`, `Semiconductor 92.87%`, `Biomed 94.27%`, `PowerGrid 94.89%`); (S3) `org_monthly_coedit_history_2025_2026.csv` (~32,000 exact unlocked org-month rows) linked to `org_collab_graph_metrics_2026.csv` (`pod_clustering_coeff`, `mean_collab_degree`) identifies the within-org critical-mass phase transition as `pod_clustering_coeff * A_t` crosses `phi* ~ 0.104`, captured cleanly by both parametric threshold MLE and nonparametric 2D phase-plane kernel velocity (`Semiconductor 82.41%` / `80.66%` 12m conditional, `Biomed 80.39%` / `77.62%`, `PowerGrid 24.64%` / `24.38%`).

Referee: Operational verification check on observable 2025-2026 historical unlocked org-months with zero FY2027 target coverage: among org-months currently sitting in mid-adoption `A_t in [0.18, 0.34]`, comparing high-clustering orgs (`pod_clustering_coeff >= 0.48`, `n = 447`) against low-clustering orgs (`pod_clustering_coeff <= 0.28`, `n = 716`), observed next-month adoption velocity `Delta_A` is `+10.89 pp/mo` vs `+2.58 pp/mo`, an observed bifurcation gap of `+8.32 pp/mo` (`+0.0832`); the golden contagion model predicts `+8.29 pp/mo` (error `0.000276`), whereas every rival misses by `230x to 300x` golden error (`rigorous` discrete-time survival logit `+0.0196`, error `0.0635`; `reflex` `+0.0150`, error `0.0681`; `pooled Bass` `-0.0004`, error `0.0836`). Independently, Step 1 reconciles exact canonical licensed human seats (`69,273`) with zero remaining duplicate redirect chains or `client_credentials` sync actors, and Step 2 verifies `0 / 1,808` adoption during historical blocked intervals in `org_release_audit_log_2025_2026.csv`.

Strongest standard route: Rigorous standard workflow applies a 1-hop `LEFT JOIN` on `sso_redirect_log_2025_2026.csv` and drops read-only viewers while leaving 2-hop/3-hop SSO ghost aliases (`8,177`) and headless OAuth `client_credentials` bots (`8,047`) uncleaned (`PowerGrid 49.40%`, `Marine 15.74%`, `Aerospace 37.87%`), takes `max(planned_v42_upgrade_month, kms_cutover_month)` without PLM adapter blocks, Q4 IT change-freeze rollovers, or inherited parent security-group WebSocket holds (`Aerospace 100%`, `Civil 100%`), and fits discrete-time survival logistic regression on `(age, age^2, pod_clustering_coeff, vertical_dummies)` without state-dependent `cc * A_t` contagion feedback (`Semiconductor 51.55%`, `Biomed 51.07%` 12m conditional), calling the **exact complement** `{Aerospace (98.85%), Civil (90.72%), PowerGrid (97.44%)}` (`0/6` verticals right, earning `10/100` on v6 rubric). Refuted by transitive redirect closure and `auth_gateway_audit_2026_12.tsv` grant types (Step 1), `1,808` historical `BLOCKED` rollout audit events (Step 2), and the observable `+8.32 pp/mo` mid-adoption velocity bifurcation (Step 3).

Said out loud: (S1) "Multi-hop SSO redirect aliases, read-only share-link viewers, and headless OAuth CAD-sync service bots distort baseline active-seat adoption in opposite directions" still leaves 3 dependent reconciliation steps (transitive Union-Find collapse of 2-hop and 3-hop redirect chains, entitlement role filtering, and OAuth grant-type + cursor-telemetry join across `auth_gateway_audit_2026_12.tsv`), and the obvious 1-hop JOIN shortcut misses the call (`{Aerospace, Biomed, PowerGrid, Semiconductor}`) and keeps 0% of Step 1; (S2) "Enterprise Live-CoEdit rollout is gated by legacy PLM plugin adapter release dates rolling across IT change freezes, BYOK KMS cutovers, and inherited parent security-group WebSocket approvals" still leaves 4 dependent operational replay steps (heartbeat imputation of 131 missing PLM records, adapter release join, IT freeze calendar rollover across Nov-Dec into Jan 2028, and parent security-group inheritance), and the planned-plus-KMS shortcut misses the call (`{Aerospace, Biomed, Civil, Marine, Semiconductor}`) and keeps 0% of Step 2; (S3) "Live-CoEdit adoption ignites nonlinearly once an org's local schematic-pod active fraction (clustering x adoption) crosses critical mass" still leaves 3 dependent modeling steps (constructing exact unlocked org-month risk sets, fitting state-dependent `(A_t, cc_i * A_t)` contagion velocity, and rolling every unlocked org forward through Dec 2027), and the pooled Bass shortcut misses the call (`{Marine, PowerGrid}`) and keeps 0% of Step 3.

Worth: S1 worth `0.192` on `PowerGrid` (`22.4x` family spread `0.00858`, `F1_S1_power_2026` band `0.1719 to 0.1826`, `F2_S1_marine_2026` band `0.2362 to 0.2508`, `F3_S1_aero_2026` band `0.0907 to 0.0963`); S2 worth `0.403` on `Aerospace` (`43.2x` family spread `0.00931`, `F4_S2_aero_elig` band `0.5020 to 0.5330`, `F5_S2_civil_elig` band `0.5055 to 0.5368`); S3 worth `0.230` on `Semiconductor` (`16.0x` family spread `0.01440`, `F6_S3_semi_12m` band `0.7994 to 0.8488`, `F7_S3_biomed_12m` band `0.7719 to 0.8280`).

Regimes: `profile = each` with 3/3 Level-5 independent hard steps and 3 distinct single-drop wrong calls: golden calls `{Biomed (74.70%), Marine (88.11%), Semiconductor (74.80%)}` and excludes `{Aerospace (43.56%), Civil (42.07%), PowerGrid (54.06%)}` across all 12 coupled variants (minimum margin to 60.0% = `5.94 pp` on PowerGrid, `14.70 pp` on Biomed). Dropping S1 alone flips to `{Biomed, PowerGrid, Semiconductor}` (reflex) or `{Aerospace, Biomed, PowerGrid, Semiconductor}` (1-hop rigorous); dropping S2 alone flips to `{Aerospace, Biomed, Civil, Marine, Semiconductor}`; dropping S3 alone flips to `{Marine, PowerGrid}` (both rigorous survival logit and pooled Bass); over-correcting each stump alone also flips (`S1_over` -> `{Biomed, Semiconductor}`, `S2_over` -> `{}`, `S3_over` -> `{Biomed, Marine, PowerGrid, Semiconductor}`).

Sharp: (1) Observation-process estimand: true Q4 2027 vertical adoption, qualifying verticals, and Dedicated CRDT Sync-Cluster shard count are absent from every single file; (2) No validation handle: zero shipped files contain FY2027 actual adoption or FY2027 cutovers; (3) Two-sided forcing: shortcuts miss BOTH above (`Aerospace`, `Civil`, `PowerGrid`) and below (`Biomed`, `Marine`, `Semiconductor`) the 60.0% threshold, and over-corrections also flip cleanly; (4) Clean-data persistence: all three traps survive with zero policy PDF rule checklists; (5) Honest variant stability: all 12 coupled variants (including completely nonparametric 2D phase-plane kernel velocity, probit threshold, piecewise-hinge Bass, and 2026-only MLE) file `12` Dedicated CRDT Sync-Cluster shards across `{Biomed (4), Marine (4), Semiconductor (4)}`.

Earns: Golden `100`; any single hard step lost alone `60` (`Step1`, `Step2`, `Step3` each flip the call under `profile = each`); any two hard steps lost `35`; any single stump fixed alone on reflex `35`; reflex route `10`; rigorous standard route `10`; calibrated `35`; cutoff `35`; generous `10`; hedge `10`.

## Build brief

World: Isarwerk Software GmbH (Munich and Stuttgart, Germany; reporting currency EUR; as-of 31 December 2026), operating KantenCAD Cloud (browser-based collaborative CAD and schematic design platform) across six enterprise engineering verticals (`Aerospace`, `Marine`, `Semiconductor`, `Civil`, `Biomed`, `PowerGrid`). Key internal engineers and analysts (`guard.py names --geo de --seed 4044`): Gislinde Sontag (VP Platform Engineering), Dunja Margraf (Head of Product Analytics), Ingbert Rust (Staff Identity and Auth Engineer), Silvana Keudel (Director of Enterprise Rollout Operations), Waldemar Roskoth (Principal Distributed Systems Architect), Iwona Gerlach (Security and Compliance Engineering Lead). ONE 100% entity-conserved unified production database (`build_isarwerk_production_db(seed=4044026)`) links all `3,427` active enterprise organisations (`ORG-0001`..`ORG-3427`), `2,809` corporate parent security groups (`PSEC-0001`..`PSEC-2809`), `69,273` canonical licensed human CAD editors, `8,177` 2-hop/3-hop SSO aliases, `5,008` read-only viewers, `8,047` active headless OAuth `client_credentials` bots, `1,808` historical blocked release-audit events, and ~32,000 exact monthly post-rollout adoption rows with zero cross-table contradictions.

Frozen: Exact `core.py` seed `4044026`, `THRESHOLD = 0.600`, `SEATS_PER_SHARD = 2500`, exact vertical org counts (`543 / 518 / 589 / 614 / 576 / 587`), exact human editor counts (`10,687 / 10,318 / 12,391 / 12,548 / 11,848 / 11,481`), golden figures (`F1_S1_power_2026 = 0.1772`, `F2_S1_marine_2026 = 0.2435`, `F3_S1_aero_2026 = 0.0935`; `F4_S2_aero_elig = 0.5175`, `F5_S2_civil_elig = 0.5212`; `F6_S3_semi_12m = 0.8241`, `F7_S3_biomed_12m = 0.8039`; Q4 2027 forecast: `Aerospace 43.56%`, `Marine 88.11%`, `Semiconductor 74.80%`, `Civil 42.07%`, `Biomed 74.70%`, `PowerGrid 54.06%`; call = `12` Dedicated CRDT Sync-Cluster shards across `{Biomed (4), Marine (4), Semiconductor (4)}`), and all rival/variant/verification margins.

Files: All generated strictly from `build_isarwerk_production_db(seed=4044026)` with shared keys (`org_id`, `parent_sec_group_id`, `account_id`, `actor_id`), organic non-round counts, real operational missingness on an analytical key (`131` missing PLM entries resolved via `agent_heartbeat_telemetry_2026.csv`), and zero PDF or parameter workbook files (`operational_records_only` pack):
- `kantencad_v42_changelog.txt` (engineering changelog by Gislinde Sontag and Waldemar Roskoth stating the `60.0%` Q4 2027 human licensed-seat adoption standard and `2,500` active seats/shard Dedicated CRDT Sync-Cluster sizing rule plus factual v4.2 technical release specs; zero filter checklists or modeling instructions)
- `eng_platform_chat_q4_2026.txt` (internal `#platform-rollout-eu` engineering Slack export between Dunja Margraf, Ingbert Rust, Silvana Keudel, and Iwona Gerlach with factual operational chatter on Q4 2026 SSO migrations, headless CI mirror webhooks, PLM connector delays, and Q4 change freezes; zero formulas or checklists)
- `org_registry_2026.csv` (`3,427` rows: `org_id`, `org_name`, `vertical`, `parent_sec_group_id`, `hq_city`, `byok_kms_required`, `it_change_freeze`, `planned_v42_upgrade_month`, `kms_cutover_month`)
- `workspace_accounts_snapshot_2026_12.csv` (~85,500 rows, large messy CSV #1: `account_id`, `org_id`, `entitlement_role`, `created_date`, `department_tag` with 3.2% operational missingness; contains canonical human editors, 1/2/3-hop SSO alias ghost shells, and read-only share-link viewers)
- `sso_redirect_log_2025_2026.csv` (~10,900 rows: `redirect_id`, `org_id`, `source_account_id`, `target_account_id`, `redirect_date`, `migration_batch` containing 1-hop, 2-hop, and 3-hop chains)
- `auth_gateway_audit_2026_12.tsv` (~33,000 rows, large messy TSV #2: Dec 2026 OAuth gateway auth telemetry per active `actor_id` with `actor_id`, `org_id`, `oauth_grant_type`, `token_refresh_count`, `interactive_cursor_events`, `api_sync_calls`, `tls_cipher_suite` with 3.0% missingness)
- `coedit_session_events_2026_12.csv` (~31,500 rows, large messy CSV #3: Dec 2026 Live-CoEdit active-actor ledger by `actor_id`, `org_id`, `session_count`, `crdt_ops_count`, `interactive_cursor_events`)
- `org_monthly_coedit_history_2025_2026.csv` (~32,000 rows: exact monthly active org-level human Live-CoEdit counts across Jan 2025-Dec 2026 conserving exact Dec 2026 counts per org)
- `org_collab_graph_metrics_2026.csv` (`3,427` rows: per-org schematic co-authorship graph topology `pod_clustering_coeff`, `mean_collab_degree`, `active_project_pods`)
- `org_plugin_dependencies.json` (`3,296` orgs; `131` orgs omitted by legacy scanner timeout, resolved via `agent_heartbeat_telemetry_2026.csv`)
- `agent_heartbeat_telemetry_2026.csv` (`3,427` rows: live client heartbeat pings reporting `detected_plm_bridge`, `client_version`, `last_ping_utc`)
- `plm_adapter_release_roadmap.json` (vendor v4.2-compatible PLM adapter GA release months)
- `parent_sec_group_approvals.jsonl` (`2,809` lines: corporate parent security-group `CRDT-WebSocket` firewall allowlist approval months)
- `org_release_audit_log_2025_2026.csv` (~5,200 rows: historical 2025-2026 rollout audit events proving 100% gate binding across `1,808` blocked intervals)
- Two domain-native unlabelled German engineering SaaS distractors: `cad_render_crash_dumps_2026.csv` (~2,410 rows) and `enterprise_support_nps_2026.csv` (~1,890 rows).

Never filed: Never add `is_bot`, `is_alias`, `is_eligible_2027`, or `true_unlock_month` columns; never write a numbered filter checklist or modeling specification into any `.txt` file; never ship FY2027 actual adoption rows; never ship a data dictionary or readme narrating traps.

Goldens: Two deliverables matching the platform engineering capacity-planning workflow (`md+xlsx`):
- `isarwerk_fy2027_coedit_forecast.md` (concise Markdown engineering Architecture Decision Record / capacity rollout report checked into Platform Engineering's Git repository, opening on `12` Dedicated CRDT Sync-Cluster shards across `{Biomed (4), Marine (4), Semiconductor (4)}`, Q4 2027 adoption table vs `60.0%`, baseline entity closure audit, FY2027 prerequisite DAG eligibility summary, critical-mass diffusion validation, and sensitivity checks)
- `isarwerk_fy2027_coedit_model.xlsx` with five formula-driven tabs (opening on `12` shards across `{Biomed, Marine, Semiconductor}`): `Executive Rollout Call`, `Seat & Identity Closure`, `FY27 Eligibility DAG`, `Contagion Diffusion Model`, and `Validation & Sensitivity`. Every number synced from `figures.json`.

Free: Prose tone in release notes and Slack archive, formatting polish of `.md` and `.xlsx`, non-decisive metadata columns, and distractor row content.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Reconcile 31 Dec 2026 licensed human editors and interactive Live-CoEdit active users across transitive 1/2/3-hop SSO redirect chains, entitlement roles, and OAuth gateway audit logs (entity linkage and reconciliation) | hard | S1 | Clean 31 Dec 2026 active Live-CoEdit human seat rates: PowerGrid 17.72%, Marine 24.35%, Aerospace 9.35% | 25.0 |
| Independent step 2: Replay deterministic FY2027 org-level Live-CoEdit rollout eligibility across heartbeat-imputed PLM plugin adapters, IT change-freeze calendar rollovers, BYOK KMS cutovers, and inherited parent security-group WebSocket approvals (operational rule and boundary replay) | hard | S2 | FY2027 Q4 operational org eligibility share: Aerospace 51.75%, Civil 52.12% (vs Marine 94.79%, Semiconductor 92.87%, Biomed 94.27%, PowerGrid 94.89%) | 25.0 |
| Independent step 3: Forecast post-rollout Live-CoEdit adoption trajectories via collaboration-graph critical-mass contagion diffusion on `(A_t, cc_i * A_t)` cross-checked by nonparametric 2D phase-plane velocity (single modeling and estimation step) | hard | S3 | Conditional 12-month post-rollout adoption: Semiconductor 82.41%, Biomed 80.39% (vs PowerGrid 24.64%) | 25.0 |

Pair test: Verified in `task40/generator/core.py` (`no figure moves with another step's stump`): dropping S1 moves only Step 1 figures (`F1_S1_power_2026`, `F2_S1_marine_2026`, `F3_S1_aero_2026`); dropping S2 moves only Step 2 figures (`F4_S2_aero_elig`, `F5_S2_civil_elig`); dropping S3 moves only Step 3 figures (`F6_S3_semi_12m`, `F7_S3_biomed_12m`). Under `profile = each`, dropping any single hard step alone flips the qualifying set and Dedicated CRDT Sync-Cluster shard count away from `12` (`{Biomed, Marine, Semiconductor}`) onto three distinct wrong calls.

Combine: For each vertical `v`, Q4 2027 (31 Dec 2027) seat-weighted adoption `Adopt_2027Q4(v)` sums `S_human[i] * 1[t_unlock(i) <= 2027-12] * A_i(2027-12)` divided by `sum(S_human[i])`, yielding `Aerospace 43.56%`, `Marine 88.11%`, `Semiconductor 74.80%`, `Civil 42.07%`, `Biomed 74.70%`, and `PowerGrid 54.06%`. Verticals reaching `>= 60.0%` (`{Biomed, Marine, Semiconductor}`) require `ceil(S_human(v) * Adopt_2027Q4(v) / 2500)` Dedicated CRDT Sync-Cluster shards each (`4 + 4 + 4 = 12` total shards). Combined vertical forecasts require multiple steps and are never graded as standalone criteria (only the `12`-shard / `{Biomed, Marine, Semiconductor}` call is graded under Recommendation = 15 points).

Points shape: Recommendation 15.0 + Step 1 25.0 (3 items: 8.75 / 8.75 / 7.50 pts) + Step 2 25.0 (2 items at 12.50 pts) + Step 3 25.0 (2 items at 12.50 pts) + Instruction following 10.0 = 100.0; largest single item 12.50 (< 20.0 cap). One hard step lost alone earns 60; any two hard steps lost earn 35; reflex, rigorous standard, generous, and hedge earn 10; calibrated and cutoff earn 35.

## Alternative paths

Valid routes: Twelve coupled defensible specifications across all three steps (combining exact closure / 1-cursor-event borderline exclusion in Step 1, exact DAG / no-heartbeat-fallback / 1-month Dec-2027 soak in Step 2, and five distinct Step 3 diffusion estimators including logistic-threshold MLE, completely nonparametric 2D local-kernel phase-plane velocity on `(A_t, cc*A_t)`, probit-threshold MLE, piecewise-hinge Bass, and 2026-only MLE) all file the exact same call: `12` Dedicated CRDT Sync-Cluster shards across `{Biomed (4), Marine (4), Semiconductor (4)}` with every vertical staying 5.9 to 28.1 percentage points clear of `60.0%`.

Wrong approaches: (1) Reflex / Hedge route (raw un-reconciled accounts/sessions, ignoring PLM/freeze/parent-sec prerequisites, and vertical mean monthly hazard) sizes `7` shards across `{Aerospace (67.12%), PowerGrid (65.74%)}` (`10/100`), refuted by `auth_gateway_audit_2026_12.tsv` `client_credentials` bots, `1,808` historical `BLOCKED` rollout audits, and the `+8.32 pp/mo` mid-adoption velocity bifurcation; (2) Rigorous Standard route (1-hop SSO JOIN leaving 2/3-hop ghost seats and bots intact, `max(planned, KMS)` ignoring PLM/freeze/parent-sec gates, and discrete-time survival logit on `age, age^2, cc, vertical`) sizes `15` shards across the exact complement `{Aerospace (98.85%), Civil (90.72%), PowerGrid (97.44%)}` (`10/100`), refuted by transitive Union-Find redirect chains, `1,808` blocked release audits, and the `+8.32 pp/mo` velocity bifurcation (`+1.96 pp/mo` predicted); (3) Calibrated / Cutoff / Generous routes (fixing Step 1 but using planned/KMS dates + pooled Bass, or 1-hop JOIN + vertical hazard, or stripping all PLM/BYOK orgs) size `23` shards across all 6 verticals (`35/100`), `4` shards on `{PowerGrid}` (`35/100`), or `0` shards (`10/100`).

## Results chain

| Result | Area | Pinned | Band | Hurried | Depends | Graded as |
|---|---|---|---|---|---|---|
| R1 (`F1_S1_power_2026`) | assembly-reconciliation | 17.72% Dec 2026 PowerGrid human active CoEdit rate after Union-Find SSO & OAuth bot closure | 17.19% to 18.26% | first story: raw 45.67% or 1-hop 49.40% counts headless bots | Step1 only | Step 1 result (8.75 pts) |
| R2 (`F2_S1_marine_2026`) | assembly-reconciliation | 24.35% Dec 2026 Marine human active CoEdit rate after collapsing 2/3-hop aliases & viewers | 23.62% to 25.08% | narrow look: raw 13.71% or 1-hop 15.74% keeps 2/3-hop ghost seats | Step1 only | Step 1 result (8.75 pts) |
| R3 (`F3_S1_aero_2026`) | assembly-reconciliation | 9.35% Dec 2026 Aerospace human active CoEdit rate after OAuth bot & alias closure | 9.07% to 9.63% | first story: raw 35.16% or 1-hop 37.87% includes CI mirror bots | Step1 only | Step 1 result (7.50 pts) |
| R4 (`F4_S2_aero_elig`) | framing | 51.75% Aerospace FY2027 Q4 eligible org share after PLM/freeze/KMS/parent-sec DAG replay | 50.20% to 53.30% | unfinished chain: planned/KMS-only reads 100% ignoring PLM freeze & parent holds | Step2 only | Step 2 result (12.50 pts) |
| R5 (`F5_S2_civil_elig`) | framing | 52.12% Civil FY2027 Q4 eligible org share after PLM/freeze/KMS/parent-sec DAG replay | 50.55% to 53.68% | unfinished chain: planned/KMS-only reads 100% ignoring Civil3D Nov-freeze rollover | Step2 only | Step 2 result (12.50 pts) |
| R6 (`F6_S3_semi_12m`) | modeling | 82.41% conditional 12m post-rollout Semiconductor adoption via critical-mass contagion | 79.94% to 84.88% | method shortcut: reflex 22.15%, logit 51.55%, or pooled Bass 60.29% misses ignition | Step3 only | Step 3 result (12.50 pts) |
| R7 (`F7_S3_biomed_12m`) | validation | 80.39% conditional 12m post-rollout Biomed adoption verified by +8.32 pp/mo velocity gap | 77.19% to 82.80% | dismissed own evidence: ignores +8.32 pp/mo high-vs-low clustering bifurcation | Step3 only | Step 3 result (12.50 pts) |

Carry-forward: Step 1 owns R1 (`F1_S1_power_2026`), R2 (`F2_S1_marine_2026`), and R3 (`F3_S1_aero_2026`), moved only by S1; Step 2 owns R4 (`F4_S2_aero_elig`) and R5 (`F5_S2_civil_elig`), moved only by S2; Step 3 owns R6 (`F6_S3_semi_12m`) and R7 (`F7_S3_biomed_12m`), moved only by S3; the Recommendation (`12` Dedicated CRDT Sync-Cluster shards across `{Biomed, Marine, Semiconductor}`) combines all three steps and is graded solely under Recommendation (15.0 points).

## Effort test

| Result | Quick | Careful but hurried | Thorough |
|---|---|---|---|
| R1 (`F1_S1_power_2026`) | Missed | Missed | Right |
| R2 (`F2_S1_marine_2026`) | Missed | Missed | Right |
| R3 (`F3_S1_aero_2026`) | Missed | Missed | Right |
| R4 (`F4_S2_aero_elig`) | Missed | Missed | Right |
| R5 (`F5_S2_civil_elig`) | Missed | Missed | Right |
| R6 (`F6_S3_semi_12m`) | Missed | Partly | Right |
| R7 (`F7_S3_biomed_12m`) | Missed | Missed | Right |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any single step mechanism rescues at most 2 of 7 results (1 step = 25 points, leaving reflex + 1 fixed step at 35/100); rescues 2 of 7 results
Pair estimate: 16.2

## Semantic fork table

| Fork | Literal reading | Alternative | Impact on call |
|---|---|---|---|
| SF1 | Step 1 SSO alias collapse: full transitive Union-Find closure over 1/2/3-hop redirect chains | 1-hop LEFT JOIN or raw uncollapsed accounts | Flips Marine below 60% (`55.6%` / `46.3%`) and shifts shard count; multi-hop chains in `sso_redirect_log_2025_2026.csv` identify exact duplicate human seats |
| SF2 | Step 1 human active seat filter: licensed editors (`entitlement_role == 'licensed_editor'`) with interactive PKCE auth (`oauth_grant_type == 'authorization_code_pkce'`, `interactive_cursor_events > 0`) | Keeping `client_credentials` headless bots or `readonly_viewer` rows | Flips PowerGrid above 60% (`73.2%` / `77.1%`) and Marine below 60%; `kantencad_v42_changelog.txt` specifies human licensed-seat adoption |
| SF3 | Step 1 borderline cursor activity: `interactive_cursor_events >= 1` | Requiring `>= 2` cursor events | Moves Dec 2026 rates by `< 0.3 pp`; shard count holds (`12` shards across `{Biomed, Marine, Semiconductor}`) |
| SF4 | Step 2 PLM adapter & IT freeze rollover: impute 131 missing JSON PLM rows from `agent_heartbeat_telemetry_2026.csv` and roll Nov/Dec adapter releases past change freeze into Jan 2028 | Ignoring PLM blocks, IT change freeze, or missing heartbeat lookup | Ignoring PLM/freeze flips Aerospace and Civil above 60% (`83.8%` / `82.8%`, `21` shards); dropping the 131 missing rows moves eligibility `< 1.1 pp` and shard count holds |
| SF5 | Step 2 corporate parent security-group WebSocket approval: inherited by all subsidiary orgs in `parent_sec_group_approvals.jsonl` | Ignoring parent security-group holds | Overstates Aerospace/Civil eligibility; `org_release_audit_log_2025_2026.csv` proves `0` adoptions while `ERR_PARENT_SEC_WS_BLOCKED` |
| SF6 | Step 2 Dec-2027 soak cutoff: orgs completing deployment through Dec 2027 (`m <= 35`) count in FY2027 | Requiring 1 full month live (`m <= 34`) | Moves vertical Q4 2027 rates by `< 0.6 pp`; shard count holds (`12` shards) |
| SF7 | Step 3 contagion functional form: logistic-threshold binomial MLE on `(A_t, cc * A_t)` | Nonparametric 2D local-kernel phase-plane velocity, probit threshold, piecewise-hinge Bass, 2026-only MLE | All 5 stay inside band and call `12` shards across `{Biomed, Marine, Semiconductor}` |
| SF8 | Unlabelled distractor files excluded (`cad_render_crash_dumps_2026.csv`, `enterprise_support_nps_2026.csv`) | Including crash/NPS scores as covariates | Verified invariant in `checks.py`; zero link to adoption forecast |

## Pinning list

| Constant | Value | Home |
|---|---|---|
| Dedicated CRDT Sync-Cluster migration threshold & shard capacity | `60.0%` (`0.600`) Q4 2027 human licensed-seat adoption; `2,500` active seats/shard (rounded up per qualifying vertical) | `kantencad_v42_changelog.txt` |
| Forecast target & as-of cutoff | As-of `31 December 2026`; target `31 December 2027` (`2027-Q4`) | `kantencad_v42_changelog.txt` |
| PLM v4.2-compatible adapter release dates | SolidWorks Nov 2025, Windchill Oct 2026, Teamcenter Nov 2027, Civil3D Nov 2027, Enovia Feb 2028 | `plm_adapter_release_roadmap.json` |
| Enterprise IT change-freeze calendars | `q4_nov_dec_freeze` (Nov-Dec -> Jan), `semi_annual_jun_dec_freeze` (Jun -> Jul, Dec -> Jan) | `org_registry_2026.csv`, `org_release_audit_log_2025_2026.csv` |
| Corporate parent security-group WebSocket approvals | Per-parent approval month (`2,809` corporate parent groups linked via `parent_sec_group_id`) | `org_registry_2026.csv`, `parent_sec_group_approvals.jsonl` |
| Live-CoEdit eligibility denominator | Canonical human `licensed_editor` accounts per vertical (`69,273` total) | `workspace_accounts_snapshot_2026_12.csv`, `sso_redirect_log_2025_2026.csv` |

Variant battery: 12 variants of every modelled transport and edge convention (3 Step 1 cursor-boundary specs, 3 Step 2 heartbeat/soak specs, and 5 Step 3 contagion estimators including nonparametric 2D phase-plane kernel, probit threshold, piecewise-hinge Bass, and 2026-only MLE), all filing one answer (`12` Dedicated CRDT Sync-Cluster shards across `{Biomed, Marine, Semiconductor}`).

## Draw

Analysis type: Forecasting and predictive modeling (`forecasting`)
Task type: Feature adoption and diffusion modeling (`feature-adoption-diffusion-modeling`)
Answer shape: A schedule or capacity sizing to a standard (`schedule-capacity`)
Weight: Assembly (`assembly`)
Data-native sentence: Isarwerk Software GmbH Platform Engineering must size how many Dedicated CRDT Sync-Cluster shards to commission for Q4 2027 across KantenCAD Cloud enterprise verticals reaching the 60.0% human licensed-seat Live-CoEdit standard, delivering a working Excel capacity spreadsheet and a concise Markdown rollout report (justified because Platform Engineering checks Markdown capacity Architecture Decision Records directly into its Git infrastructure repo).
People: Gislinde Sontag, Dunja Margraf, Ingbert Rust, Silvana Keudel, Waldemar Roskoth, Iwona Gerlach (`guard.py names --geo de --seed 4044`).

## Data provenance

Source: Real-world-mirroring unified operational German enterprise CAD SaaS database (`process_mirror`: calibrated to German enterprise collaborative CAD identity graphs, PLM release governance, and multi-seat feature diffusion benchmarks) generated deterministically by `build_isarwerk_production_db(seed=4044026)`.
Behaves like the real thing: 3,427 enterprise organisations across six industrial engineering verticals (543 Aerospace, 518 Marine, 589 Semiconductor, 614 Civil, 576 Biomed, 587 PowerGrid), 2,809 corporate parent security groups, lognormal licensed human editor counts (8 to 95 editors/org, 69,273 total), realistic multi-hop M&A SSO redirect chains (1/2/3-hop), OAuth `client_credentials` headless CAD-mirror service accounts, 3.82% missing PLM scanner entries (`131` orgs) resolved via live client heartbeats, 1,808 historical blocked rollout audits, organic schematic-pod clustering distributions, and exact integer conservation of every user and org across all 16 files.
Genuine patterns: (1) Multi-hop SSO alias ghost seats and read-only viewers bloating Marine's raw denominator while headless `client_credentials` CAD-mirror bots inflate PowerGrid and Aerospace raw numerators; (2) Deterministic multi-prerequisite enterprise rollout gating across PLM adapter releases, IT change-freeze rollovers, BYOK KMS cutovers, and parent security-group WebSocket holds verified 100% binding on 1,808 historical blocked audits; (3) Within-org collaboration-graph critical-mass contagion where high-clustering schematic pods ignite past `cc * A ~ 0.104` (`+8.32 pp/mo` observable mid-adoption velocity bifurcation) while low-clustering hub-and-spoke PowerGrid silos plateau below 60%.
Problems by process: Enterprise M&A identity migrations leave uncollapsed 2-hop and 3-hop SSO redirect chains; legacy PLM plugin inventory scanner timed out on 131 orgs; automated CI CAD-mirror webhooks emit sync events to the CoEdit telemetry pipeline under `client_credentials` tokens.
Breadth: 16 shipped files across 4 formats (TXT, CSV, TSV, JSON/JSONL) including 3 large messy tables (~85.5k, ~33k, and ~31.5k rows) and 2 unlabelled German engineering SaaS distractors, with zero PDF files (`operational_records_only`).

## Tried and rejected

- v1 (2026-12-18, voided, `runs/v1_void/run1.md`): Vervain Canvas Automate (Canada/CAD), 3 estimator-recovery steps on disjoint panels; voided after Run 1 cracked Burtless-Hausman Step 2 (`R292`) and upgraded `portfolio_audit.py` blocked 6/6 axes.
- v2 (2026-12-18, voided, `runs/v2_void/run1.md`): Alderbrook Systems Ltd (UK/GBP) ARR covenant milestone; voided after Platform Run 1 scored `91.67` strict (`2027-Q3`) because PDF memos codified filter checklists verbatim (`R297`, `R298`) and cell-saturating Logit+OLS cancelled opposite-signed 36m errors (`R299`).
- v3 (2026-12-18, blocked at Stage 2 design audit, `duplicate_audit_report.md`): Harbourline Digital Pty Ltd (AU/AUD) paid-acquisition + GPU queue + shared-frailty LTV; abandoned before Stage 3 because cold `duplicate-auditor` flagged 4 structural FAILs (closed strategies `OS-31`/`OS-49`/`OS-50`/`OS-51`, dishonest Step 2 estimator relabel, uncoupled Stream 2 vs Stream 3 counts, and parallel `task1 v8` paid-ads + `task40 v1` `csv+xlsx` collision).
- v4 resolves every single defect cleanly: `operational_records_only` doc frame (zero policy PDF, zero filter checklists), `count_to_standard` combine archetype (`how_many` Dedicated CRDT Sync-Cluster shards, `md+xlsx` deliverables), 100% entity-conserved unified German enterprise CAD database, 2 genuinely non-modeling steps (transitive Union-Find SSO/bot closure + PLM dependency-DAG freeze replay) + 1 modeling step (collaboration-graph critical-mass contagion converged by nonparametric 2D phase-plane kernel), zero `OS-01..OS-55`, zero `BP-01..BP-20`, and `36/36 CORE PASS level 5` (`rigorous = 10/100`, exact complement `0/6` verticals right!).

