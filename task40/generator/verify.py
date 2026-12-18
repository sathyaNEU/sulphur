#!/usr/bin/env python3
"""
Independent from-scratch verifier for task40 v4 (Isarwerk Software GmbH / KantenCAD Cloud).
Imports ZERO modules from core.py or build.py. Reads ONLY task40/target/ files and compares
recomputed figures against task40/generator/figures.json.
"""

import csv
import json
import math
import os
import sys
from collections import defaultdict
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
FIGURES_PATH = os.path.join(GEN_DIR, "figures.json")

VERTICALS = ["Aerospace", "Marine", "Semiconductor", "Civil", "Biomed", "PowerGrid"]
THRESHOLD = 0.60
SEATS_PER_SHARD = 4500.0


def _ym_to_m(ym):
    if not ym:
        return 0
    y, m = ym.split("-")
    return (int(y) - 2025) * 12 + (int(m) - 1)


def _defer_freeze(m, fcode):
    if m >= 36 or fcode == "none":
        return int(m)
    cal = (int(m) % 12) + 1
    if fcode == "q4_nov_dec_freeze" and cal in (11, 12):
        return int(m) + (13 - cal)
    if fcode == "semi_annual_jun_dec_freeze" and cal in (6, 12):
        return int(m) + 1
    return int(m)


def _exact_markov_org_indep(h_fn, S_i, u0, cc_i, n_steps, lg):
    if n_steps <= 0 or S_i <= 0:
        return float(u0 / max(1, S_i))
    u0 = int(np.clip(u0, 0, S_i))
    us = np.arange(S_i + 1)
    As = us / float(S_i)
    hs = np.clip(h_fn(As, np.full_like(As, float(cc_i))), 1e-6, 0.95)
    u_c = us[:, None]
    v_r = us[None, :]
    k = v_r - u_c
    rem = S_i - u_c
    ok = k >= 0
    kc = np.where(ok, k, 0)
    rkc = np.where(ok, rem - k, 0)
    lp = lg[rem] - lg[kc] - lg[rkc] + kc * np.log(hs[:, None]) + rkc * np.log(1.0 - hs[:, None])
    P = np.where(ok, np.exp(np.where(ok, lp, -100.0)), 0.0)
    P[S_i, :] = 0.0
    P[S_i, S_i] = 1.0
    d = np.zeros(S_i + 1, dtype=float)
    d[u0] = 1.0
    for _ in range(n_steps):
        d = d @ P
    return float(np.dot(d, As))


def verify():
    # ------------------------------------------------------------------
    # 1. Load org_registry_2026.csv
    # ------------------------------------------------------------------
    orgs = {}
    with open(os.path.join(TARGET_DIR, "org_registry_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            orgs[row["org_id"]] = {
                "vertical": row["vertical"],
                "parent": row["parent_sec_group_id"],
                "byok": row["byok_kms_required"] == "true",
                "freeze": row["it_change_freeze"],
                "planned_m": _ym_to_m(row["planned_v42_upgrade_month"]),
                "kms_m": _ym_to_m(row["kms_cutover_month"]) if row["byok_kms_required"] == "true" else 0,
            }
    assert len(orgs) == 819, f"Expected 819 orgs, got {len(orgs)}"

    # ------------------------------------------------------------------
    # STEP 1 (FROM SCRATCH): Transitive SSO Redirect Closure + OAuth Bot & Viewer Exclusion
    # ------------------------------------------------------------------
    nxt_map = {}
    with open(os.path.join(TARGET_DIR, "sso_redirect_log_2025_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nxt_map[row["source_account_id"]] = row["target_account_id"]

    def _resolve_root(aid):
        cur = aid
        seen = set()
        while cur in nxt_map and cur not in seen:
            seen.add(cur)
            cur = nxt_map[cur]
        return cur

    org_canon_editors = defaultdict(set)
    org_raw_accounts = defaultdict(set)
    org_1hop_editors = defaultdict(set)
    with open(os.path.join(TARGET_DIR, "workspace_accounts_snapshot_2026_12.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            oid = row["org_id"]
            aid = row["account_id"]
            role = row["entitlement_role"]
            org_raw_accounts[oid].add(aid)
            if role == "licensed_editor":
                org_canon_editors[oid].add(_resolve_root(aid))
                org_1hop_editors[oid].add(nxt_map.get(aid, aid))

    auth_grant = {}
    auth_cursor = {}
    with open(os.path.join(TARGET_DIR, "auth_gateway_audit_2026_12.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            auth_grant[row["actor_id"]] = row["oauth_grant_type"]
            auth_cursor[row["actor_id"]] = int(row["interactive_cursor_events"])

    org_coedit_human = defaultdict(set)
    org_coedit_raw = defaultdict(set)
    with open(os.path.join(TARGET_DIR, "coedit_session_events_2026_12.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            oid = row["org_id"]
            aid = row["actor_id"]
            org_coedit_raw[oid].add(aid)
            if auth_grant.get(aid) == "authorization_code_pkce" and auth_cursor.get(aid, 0) > 0:
                org_coedit_human[oid].add(_resolve_root(aid))

    rate26_clean = {}
    rate26_raw = {}
    rate26_1hop = {}
    for v in VERTICALS:
        v_oids = [oid for oid, d in orgs.items() if d["vertical"] == v]
        s_cl = sum(len(org_canon_editors[o]) for o in v_oids)
        u_cl = sum(len(org_coedit_human[o]) for o in v_oids)
        s_rw = sum(len(org_raw_accounts[o]) for o in v_oids)
        u_rw = sum(min(len(org_raw_accounts[o]), len(org_coedit_raw[o])) for o in v_oids)
        s_1h = sum(len(org_1hop_editors[o]) for o in v_oids)
        u_1h = sum(min(len(org_1hop_editors[o]), len(org_coedit_raw[o])) for o in v_oids)
        rate26_clean[v] = u_cl / s_cl
        rate26_raw[v] = u_rw / s_rw
        rate26_1hop[v] = u_1h / s_1h

    # ------------------------------------------------------------------
    # STEP 2 (FROM SCRATCH): Dependency-DAG & IT Change-Freeze Replay
    # ------------------------------------------------------------------
    plm_json = json.load(open(os.path.join(TARGET_DIR, "org_plugin_dependencies.json"), encoding="utf-8"))["orgs"]
    hb_plm = {}
    with open(os.path.join(TARGET_DIR, "agent_heartbeat_telemetry_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            hb_plm[row["org_id"]] = row["detected_plm_bridge"]
    roadmap = json.load(open(os.path.join(TARGET_DIR, "plm_adapter_release_roadmap.json"), encoding="utf-8"))["adapters"]
    ship_m = {"none": 0}
    for k, info in roadmap.items():
        ship_m[k] = _ym_to_m(info["v42_compatible_ga_month"]) if info["blocks_v42_upgrade_until_ga"] else 0

    parent_ws = {}
    with open(os.path.join(TARGET_DIR, "parent_sec_group_approvals.jsonl"), encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            parent_ws[rec["parent_sec_group_id"]] = _ym_to_m(rec["ws_allowlist_approval_month"])

    unlock_m = {}
    for oid, d in orgs.items():
        p_bridge = plm_json[oid]["plm_bridge"] if oid in plm_json else hb_plm[oid]
        mc = max(d["planned_m"], ship_m[p_bridge])
        mc = _defer_freeze(mc, d["freeze"])
        unlock_m[oid] = max(mc, d["kms_m"], parent_ws[d["parent"]])

    elig_q4 = {}
    for v in VERTICALS:
        v_oids = [oid for oid, d in orgs.items() if d["vertical"] == v]
        elig_q4[v] = sum(1 for o in v_oids if unlock_m[o] <= 35) / len(v_oids)

    # Verify historical blocked audit intervals had 0 adoptions
    hist_map = defaultdict(dict)
    with open(os.path.join(TARGET_DIR, "org_monthly_coedit_history_2025_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            hist_map[row["org_id"]][_ym_to_m(row["month"])] = int(row["interactive_human_coedit_users"])
    for oid in orgs:
        if unlock_m[oid] <= 23:
            hist_map[oid][23] = len(org_coedit_human[oid])

    n_blocked = 0
    with open(os.path.join(TARGET_DIR, "org_release_audit_log_2025_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["rollout_status"] == "BLOCKED":
                n_blocked += 1
                oid = row["org_id"]
                bm = _ym_to_m(row["event_month"])
                assert bm < unlock_m[oid], f"Blocked event {oid} at {bm} >= unlock {unlock_m[oid]}"
                assert hist_map[oid].get(bm, 0) == 0, f"Non-zero adoption during blocked month for {oid}"

    # ------------------------------------------------------------------
    # STEP 3 (FROM SCRATCH): Collaboration-Graph Critical-Mass Contagion MLE (Exact Markov & Mean-Field)
    # ------------------------------------------------------------------
    org_cc = {}
    with open(os.path.join(TARGET_DIR, "org_collab_graph_metrics_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            org_cc[row["org_id"]] = float(row["pod_clustering_coeff"])

    A_l, cc_l, r_l, n_l, next_l = [], [], [], [], []
    for oid in orgs:
        um = unlock_m[oid]
        if um >= 24:
            continue
        s_i = len(org_canon_editors[oid])
        for m in range(um, 24):
            u_prev = 0 if m == um else hist_map[oid].get(m - 1, 0)
            u_cur = hist_map[oid].get(m, 0)
            rk = s_i - u_prev
            if rk <= 0:
                continue
            A_l.append(u_prev / float(s_i))
            next_l.append(u_cur / float(s_i))
            cc_l.append(org_cc[oid])
            r_l.append(rk)
            n_l.append(u_cur - u_prev)

    A = np.array(A_l)
    cc = np.array(cc_l)
    risk = np.array(r_l, dtype=float)
    new = np.array(n_l, dtype=float)
    stay = risk - new

    def _nll(x):
        p0 = expit(x[0]) * 0.25
        qb = expit(x[1]) * 0.25
        qp = expit(x[2]) * 0.90
        phi = expit(x[3]) * 0.35
        sig = math.exp(np.clip(x[4], -5.5, -1.5))
        h = np.clip(p0 + (qb + qp * expit((cc * A - phi) / sig)) * A, 1e-6, 1.0 - 1e-6)
        return -float(np.sum(new * np.log(h) + stay * np.log(1.0 - h)))

    opt = minimize(_nll, np.array([-1.9, -1.9, 0.5, -0.7, math.log(0.025)]), method="L-BFGS-B")
    p0, qb, qp, phi, sig = (
        expit(opt.x[0]) * 0.25, expit(opt.x[1]) * 0.25, expit(opt.x[2]) * 0.90,
        expit(opt.x[3]) * 0.35, math.exp(np.clip(opt.x[4], -5.5, -1.5)),
    )

    def _h(a_v, c_v):
        return np.clip(p0 + (qb + qp * expit((c_v * a_v - phi) / sig)) * a_v, 0.0, 0.95)

    from scipy.special import gammaln
    lg = gammaln(np.arange(300, dtype=float) + 1.0)

    # Conditional 12m post-rollout adoption and Q4 2027 forecast via Exact Discrete-Seat Binomial Markov
    cond12 = {}
    q4_forecast = {}
    shards_by_v = {}
    shards_mf = {}
    for v in VERTICALS:
        v_oids = [oid for oid, d in orgs.items() if d["vertical"] == v]
        cc_v = np.array([org_cc[o] for o in v_oids])
        seats_v = np.array([len(org_canon_editors[o]) for o in v_oids], dtype=int)
        um_v = np.array([unlock_m[o] for o in v_oids], dtype=int)
        u0_v = np.array([len(org_coedit_human[o]) for o in v_oids], dtype=int)

        c12_v = np.array([_exact_markov_org_indep(_h, int(seats_v[k]), 0, float(cc_v[k]), 12, lg) for k in range(len(v_oids))])
        cond12[v] = float(np.mean(c12_v))

        a_em = np.zeros(len(v_oids), dtype=float)
        for k in range(len(v_oids)):
            tu = int(um_v[k])
            if tu > 35:
                a_em[k] = 0.0
            elif tu < 24:
                a_em[k] = _exact_markov_org_indep(_h, int(seats_v[k]), int(u0_v[k]), float(cc_v[k]), 12, lg)
            else:
                a_em[k] = _exact_markov_org_indep(_h, int(seats_v[k]), 0, float(cc_v[k]), 36 - tu, lg)
        q4_forecast[v] = float(np.sum(seats_v * a_em) / np.sum(seats_v))
        if q4_forecast[v] >= THRESHOLD:
            shards_by_v[v] = int(math.ceil(float(np.sum(seats_v)) * q4_forecast[v] / SEATS_PER_SHARD))

        # Mean-Field cross-check must produce identical shard count!
        a_mf = np.where(um_v <= 23, u0_v / np.maximum(1.0, seats_v), 0.0)
        for m in range(24, 36):
            unl = um_v <= m
            a_mf = np.where(unl, a_mf + (1.0 - a_mf) * _h(a_mf, cc_v), 0.0)
        q4_mf_v = float(np.sum(seats_v * a_mf) / np.sum(seats_v))
        if q4_mf_v >= THRESHOLD:
            shards_mf[v] = int(math.ceil(float(np.sum(seats_v)) * q4_mf_v / SEATS_PER_SHARD))

    assert shards_by_v == shards_mf, f"Exact Markov {shards_by_v} != Mean-Field {shards_mf}"

    # Compare every recomputed number strictly against figures.json
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    checks = [
        ("F1_S1_power_2026", rate26_clean["PowerGrid"], figs["graded_bands"]["F1_S1_power_2026"]["golden"][0], 1e-4),
        ("F2_S1_marine_2026", rate26_clean["Marine"], figs["graded_bands"]["F2_S1_marine_2026"]["golden"][0], 1e-4),
        ("F3_S1_aero_2026", rate26_clean["Aerospace"], figs["graded_bands"]["F3_S1_aero_2026"]["golden"][0], 1e-4),
        ("F4_S2_aero_elig", elig_q4["Aerospace"], figs["graded_bands"]["F4_S2_aero_elig"]["golden"][0], 1e-4),
        ("F5_S2_civil_elig", elig_q4["Civil"], figs["graded_bands"]["F5_S2_civil_elig"]["golden"][0], 1e-4),
        ("F6_S3_semi_12m", cond12["Semiconductor"], figs["graded_bands"]["F6_S3_semi_12m"]["golden"][0], 1e-3),
        ("F7_S3_biomed_12m", cond12["Biomed"], figs["graded_bands"]["F7_S3_biomed_12m"]["golden"][0], 1e-3),
    ]
    for v in VERTICALS:
        checks.append((f"Q4_2027_{v}", q4_forecast[v], figs["combine_q4_2027"]["gold"][v][0], 1e-3))

    for name, got, exp, tol in checks:
        diff = abs(got - exp)
        assert diff <= tol, f"VERIFY FAIL on {name}: got {got:.6f} vs expected {exp:.6f} (diff {diff:.6f} > {tol})"

    assert sum(shards_by_v.values()) == figs["call"]["total_shards"] == 12, f"Shard mismatch: {shards_by_v}"
    assert shards_by_v == figs["call"]["shards_by_vertical"] == {"Biomed": 4, "Marine": 4, "Semiconductor": 4}
    assert n_blocked == figs["database_counts"]["hist_blocked_audits"] == 429

    print(f"VERIFY PASS (independent from-scratch recomputation on target/, 0 core/build imports):")
    print(f"  All {len(checks)} graded & combined figures match figures.json within tolerance.")
    print(f"  Historical blocked audits verified: {n_blocked} (0 adoptions while blocked).")
    print(f"  Call confirmed: {sum(shards_by_v.values())} Dedicated CRDT Sync-Cluster shards -> {shards_by_v}")
    return 0


if __name__ == "__main__":
    sys.exit(verify())
