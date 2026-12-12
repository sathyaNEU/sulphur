#!/usr/bin/env python3
"""task38/generator/results.py: Read the cut 12-file pack under task38/target/ (Architecture v3),
recompute every golden figure, 64-variant Cartesian battery, hurried/rival/run-route/one-fact-
shortcut figure, fixed-seed bootstrap SE (BOOTSTRAP_SEED = 380301), archive falsification check
(F1-F3), forcing perturbation, and control total, and emit task38/generator/figures.json and
task38/generator/effort.json from the exact same objects.
"""
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def _parse_ts_utc(s):
    s = s.strip()
    if "/" in s:
        return dt.datetime.strptime(s, "%d/%m/%Y %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)


def _outward_band(golden_val, variants, floor_pct=0.03):
    """H29 outward-rounded band: floor lower bound and ceil upper bound to 2 decimals,
    spanning at least +/- floor_pct and the full variant range."""
    lo_raw = min(golden_val * (1.0 - floor_pct), min(variants))
    hi_raw = max(golden_val * (1.0 + floor_pct), max(variants))
    lo = math.floor(lo_raw * 100.0 + 1e-9) / 100.0
    hi = math.ceil(hi_raw * 100.0 - 1e-9) / 100.0
    return [round(lo, 2), round(hi, 2)]


def _pick_rule(tot_map, rules, ceiling):
    for r in rules:
        if tot_map[r] < ceiling:
            return r
    return "Emergency Throttle"


def _add_layers(a, b, c, rules):
    return {rule: float(a[rule] + b[rule] + c[rule]) for rule in rules}


def load_pack(target_dir=WD.TARGET_DIR):
    """Load and clean all analytical inputs strictly from task38/target/."""
    # 1. Rule catalogue JSON
    with open(os.path.join(target_dir, WD.FILES["rule_json"]), "r", encoding="utf-8") as fh:
        cat = json.load(fh)
    ceiling = float(cat["safeguarding_ceiling_aud_m"])
    cand_sorted = sorted(cat["candidate_rules"], key=lambda x: x["disruption_rank"])
    rules_ordered = [c["rule_name"] for c in cand_sorted]
    cap_red = {c["rule_name"]: dict(c["velocity_cap_reduction"]) for c in cand_sorted}
    api_red = {c["rule_name"]: dict(c["endpoint_api_screening_reduction"]) for c in cand_sorted}
    dispute_ctrl = {
        c["rule_name"]: {
            r: (
                float(c["disputed_transfer_controls"][r]["ato_control_eff"]),
                float(c["disputed_transfer_controls"][r]["app_scam_control_eff"]),
            )
            for r in WD.RAILS
        }
        for c in cand_sorted
    }
    rule_alerts = {c["rule_name"]: int(c["est_annual_alerts"]) for c in cand_sorted}
    rule_ranks = {c["rule_name"]: int(c["disruption_rank"]) for c in cand_sorted}

    # 2. Operating volume forecast XLSX
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["forecast_xlsx"]), data_only=True)
    ws_w = wb["rail_wallet_forecast"]
    w_fy28 = {}
    panel_wallets_expected = {}
    for row in list(ws_w.iter_rows(values_only=True))[1:]:
        if row[0]:
            w_fy28[str(row[0])] = int(row[3])
            panel_wallets_expected[str(row[0])] = int(row[2])

    ws_e = wb["endpoint_count_forecast"]
    e_fy28 = {}
    active_ep_expected = {}
    for row in list(ws_e.iter_rows(values_only=True))[1:]:
        if row[0]:
            e_fy28[str(row[0])] = int(row[3])
            active_ep_expected[str(row[0])] = int(row[2])

    ws_g = wb["dispute_volume_growth"]
    growth_fy28 = {}
    active_acc_expected = {}
    for row in list(ws_g.iter_rows(values_only=True))[1:]:
        if row[0]:
            active_acc_expected[str(row[0])] = int(row[2])
            growth_fy28[str(row[0])] = float(row[3])

    # 3. Step 1: wallet registry + pKYC reviews
    active_wallets = {r: set() for r in WD.RAILS}
    closed_wallets = {r: set() for r in WD.RAILS}
    reg_total = 0
    with open(os.path.join(target_dir, WD.FILES["registry_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            reg_total += 1
            r = row["rail"]
            if row["panel_status"] == "ACTIVE_FY25_FY27":
                active_wallets[r].add(row["wallet_id"])
            else:
                closed_wallets[r].add(row["wallet_id"])

    seen_rev = set()
    rev_raw_count = 0
    rev_by_rail = {r: [] for r in WD.RAILS}
    rev_by_rail_uncleaned = {r: [] for r in WD.RAILS}
    with open(os.path.join(target_dir, WD.FILES["reviews_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rev_raw_count += 1
            r = row["rail"]
            ts = _parse_ts_utc(row["review_timestamp"])
            t_yr = (ts - WD.HIST_START_UTC).total_seconds() / (365.0 * 86400.0)
            st = 1 if row["verified_state"] == "ACTIVE_MULE" else 0
            fl = float(row["verified_annual_illicit_aud"]) / 1_000_000.0 if row["verified_annual_illicit_aud"] else None
            rec = (row["wallet_id"], t_yr, st, fl)
            rev_by_rail_uncleaned[r].append(rec)
            if row["review_id"] in seen_rev:
                continue
            seen_rev.add(row["review_id"])
            if row["wallet_id"] in active_wallets[r]:
                rev_by_rail[r].append(rec)

    def _pack_s1_dict(rev_dict, panel_counts):
        out = {}
        for r in WD.RAILS:
            recs = rev_dict[r]
            w_to_i = {}
            w_ids, r_times, r_states, flows = [], [], [], []
            for wid, t_yr, st, fl in recs:
                if wid not in w_to_i:
                    w_to_i[wid] = len(w_to_i)
                w_ids.append(w_to_i[wid])
                r_times.append(t_yr)
                r_states.append(st)
                if st == 1 and fl is not None:
                    flows.append(fl)
            w_ids = np.array(w_ids, dtype=int)
            r_times = np.array(r_times, dtype=float)
            r_states = np.array(r_states, dtype=int)
            order = np.lexsort((r_times, w_ids))
            w_ids, r_times, r_states = w_ids[order], r_times[order], r_states[order]
            same_w = w_ids[1:] == w_ids[:-1]
            pair_dt = r_times[1:][same_w] - r_times[:-1][same_w]
            pair_s0 = r_states[:-1][same_w]
            pair_s1 = r_states[1:][same_w]
            first_mask = np.concatenate(([True], ~same_w))
            last_mask = np.concatenate((~same_w, [True]))
            n_obs = int(first_mask.sum())
            out[r] = {
                "w_ids": w_ids,
                "r_times": r_times,
                "r_states": r_states,
                "pair_dt": pair_dt,
                "pair_s0": pair_s0,
                "pair_s1": pair_s1,
                "first_t": r_times[first_mask],
                "first_s": r_states[first_mask],
                "last_t": r_times[last_mask],
                "last_s": r_states[last_mask],
                "n_zero": int(panel_counts[r]) - n_obs,
                "mean_flow_m": float(np.mean(flows)),
                "n_reviews": int(len(w_ids)),
                "n_obs_wallets": n_obs,
            }
        return out

    d1 = _pack_s1_dict(rev_by_rail, {r: len(active_wallets[r]) for r in WD.RAILS})
    d1_uncleaned = _pack_s1_dict(
        rev_by_rail_uncleaned, {r: len(active_wallets[r]) + len(closed_wallets[r]) for r in WD.RAILS}
    )

    # 4. Step 2: periodic endpoint security audits + continuous weekly endpoint claims
    seen_aud = set()
    aud_raw_count = 0
    aud_map = {}  # (rail, eid, w) -> verified_compromised_scam_aud
    with open(os.path.join(target_dir, WD.FILES["ep_audits_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            aud_raw_count += 1
            aid = row["audit_id"]
            if aid in seen_aud:
                continue
            seen_aud.add(aid)
            aud_map[(row["rail"], row["endpoint_id"], int(row["week_idx"]))] = float(
                row["verified_compromised_scam_aud"]
            )

    seen_cl = set()
    cl_raw_count = 0
    ep_ids_by_rail = {r: set() for r in WD.RAILS}
    cl_map = {}  # (rail, eid, w) -> (U, vol, bd)
    with open(os.path.join(target_dir, WD.FILES["ep_claims_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cl_raw_count += 1
            cid = row["claim_week_id"]
            if cid in seen_cl:
                continue
            seen_cl.add(cid)
            r = row["rail"]
            eid = row["endpoint_id"]
            w = int(row["week_idx"])
            ep_ids_by_rail[r].add(eid)
            cl_map[(r, eid, w)] = (
                float(row["total_unauth_claims_aud"]),
                float(row["settled_volume_aud"]),
                float(row["billing_disputes_aud"]),
            )

    d2 = {}
    for r in WD.RAILS:
        eids = sorted(ep_ids_by_rail[r])
        N = len(eids)
        W = WD.W_S2
        U_obs = np.zeros((N, W), dtype=float)
        vol_obs = np.zeros((N, W), dtype=float)
        bill_disp = np.zeros((N, W), dtype=float)
        is_audit = np.zeros((N, W), dtype=bool)
        S_audit_obs = np.full((N, W), np.nan, dtype=float)
        cycle_len = np.zeros(N, dtype=int)
        tau = np.zeros((N, W), dtype=int)
        first_aud_wk = np.zeros(N, dtype=int)

        for ei, eid in enumerate(eids):
            aud_wks = []
            for w in range(W):
                u_v, v_v, b_v = cl_map[(r, eid, w)]
                U_obs[ei, w] = u_v
                vol_obs[ei, w] = v_v
                bill_disp[ei, w] = b_v
                if (r, eid, w) in aud_map:
                    is_audit[ei, w] = True
                    S_audit_obs[ei, w] = aud_map[(r, eid, w)]
                    aud_wks.append(w)
            assert len(aud_wks) >= 2, f"Endpoint {eid} on {r} has <2 audits"
            diffs = np.diff(aud_wks)
            L_e = int(round(float(np.median(diffs))))
            assert np.all(diffs == L_e), f"Non-periodic audits for {eid}: diffs={diffs}"
            cycle_len[ei] = L_e
            phi_e = aud_wks[0] % L_e
            first_aud_wk[ei] = aud_wks[0]
            tau[ei] = (np.arange(W, dtype=int) - phi_e) % L_e

        d2[r] = {
            "eids": eids,
            "cycle_len": cycle_len,
            "tau": tau,
            "first_aud_wk": first_aud_wk,
            "is_audit": is_audit,
            "S_audit_obs": S_audit_obs,
            "U_obs": U_obs,
            "vol_obs": vol_obs,
            "bill_disp": bill_disp,
        }

    # 5. Step 3: quarterly account auth posture + confirmed disputed instant transfers
    q_to_idx = {qid: idx for idx, qid in enumerate(WD.QUARTER_IDS)}
    seen_pos = set()
    pos_raw_count = 0
    acc_ids_by_rail = {r: set() for r in WD.RAILS}
    pos_map = {}  # (rail, aid, q_idx) -> (V, x)
    with open(os.path.join(target_dir, WD.FILES["auth_posture_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            pos_raw_count += 1
            pid = row["posture_id"]
            if pid in seen_pos:
                continue
            seen_pos.add(pid)
            r = row["rail"]
            aid = row["account_id"]
            qi = q_to_idx[row["quarter_id"]]
            acc_ids_by_rail[r].add(aid)
            pos_map[(r, aid, qi)] = (
                float(row["quarterly_npp_outflow_aud"]),
                float(row["legacy_sms_session_share"]),
            )

    seen_disp = set()
    disp_raw_count = 0
    disp_ato_map = {}
    disp_scam_map = {}
    with open(os.path.join(target_dir, WD.FILES["disputes_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            disp_raw_count += 1
            cid = row["claim_id"]
            if cid in seen_disp:
                continue
            seen_disp.add(cid)
            key = (row["rail"], row["account_id"], q_to_idx[row["quarter_id"]])
            amt = float(row["amount_aud"])
            if row["claimant_reported_type"] == "UNAUTHORISED_ATO":
                disp_ato_map[key] = disp_ato_map.get(key, 0.0) + amt
            else:
                disp_scam_map[key] = disp_scam_map.get(key, 0.0) + amt

    d3 = {}
    for r in WD.RAILS:
        aids = sorted(acc_ids_by_rail[r])
        N = len(aids)
        Q = WD.Q_S3
        V_iq = np.zeros((N, Q), dtype=float)
        x_iq = np.zeros((N, Q), dtype=float)
        y_rep_ato = np.zeros((N, Q), dtype=float)
        y_rep_scam = np.zeros((N, Q), dtype=float)
        for ai, aid in enumerate(aids):
            for qi in range(Q):
                v_v, x_v = pos_map[(r, aid, qi)]
                V_iq[ai, qi] = v_v
                x_iq[ai, qi] = x_v
                y_rep_ato[ai, qi] = disp_ato_map.get((r, aid, qi), 0.0)
                y_rep_scam[ai, qi] = disp_scam_map.get((r, aid, qi), 0.0)
        d3[r] = {
            "aids": aids,
            "V_iq": V_iq,
            "x_iq": x_iq,
            "y_rep_ato": y_rep_ato,
            "y_rep_scam": y_rep_scam,
            "y_tot": y_rep_ato + y_rep_scam,
        }

    controls = {
        "registry_total_rows": reg_total,
        "registry_active_wallets": int(sum(len(v) for v in active_wallets.values())),
        "registry_closed_pre_fy25": int(sum(len(v) for v in closed_wallets.values())),
        "reviews_raw_rows": rev_raw_count,
        "reviews_unique_rows": len(seen_rev),
        "reviews_duplicates_removed": rev_raw_count - len(seen_rev),
        "audits_raw_rows": aud_raw_count,
        "audits_unique_rows": len(seen_aud),
        "audits_duplicates_removed": aud_raw_count - len(seen_aud),
        "claims_raw_rows": cl_raw_count,
        "claims_unique_rows": len(seen_cl),
        "claims_duplicates_removed": cl_raw_count - len(seen_cl),
        "active_endpoints_total": int(sum(len(ep_ids_by_rail[r]) for r in WD.RAILS)),
        "weeks_per_endpoint": WD.W_S2,
        "disputes_raw_rows": disp_raw_count,
        "disputes_unique_rows": len(seen_disp),
        "disputes_duplicates_removed": disp_raw_count - len(seen_disp),
        "posture_raw_rows": pos_raw_count,
        "posture_unique_rows": len(seen_pos),
        "posture_duplicates_removed": pos_raw_count - len(seen_pos),
        "active_accounts_total": int(sum(len(acc_ids_by_rail[r]) for r in WD.RAILS)),
        "quarters_per_account": WD.Q_S3,
    }
    params = {
        "ceiling": ceiling,
        "rules": rules_ordered,
        "cap_red": cap_red,
        "api_red": api_red,
        "dispute_ctrl": dispute_ctrl,
        "rule_alerts": rule_alerts,
        "rule_ranks": rule_ranks,
        "w_fy28": w_fy28,
        "e_fy28": e_fy28,
        "growth_fy28": growth_fy28,
    }
    return d1, d1_uncleaned, d2, d3, controls, params


def _fit_s2_post_first_audit_check(d2, P):
    """Sanity variant: run 10-bin cycle-progress TWFE only on weeks >= first observed audit per endpoint."""
    rail_base = {}
    for r in WD.RAILS:
        d = d2[r]
        U = d["U_obs"]
        is_aud = d["is_audit"]
        S_aud = d["S_audit_obs"]
        tau = d["tau"]
        L_col = d["cycle_len"][:, None]
        first_w = d["first_aud_wk"][:, None]
        N, W = U.shape
        wk_grid = np.arange(W)[None, :]
        valid = wk_grid >= first_w

        ep_aud_cnt = np.sum(is_aud, axis=1)
        S_audit_bar = float(np.mean(np.nansum(S_aud, axis=1) / np.maximum(ep_aud_cnt, 1)))

        prog = np.where(is_aud, -1.0, (tau - 1.0) / np.maximum(L_col - 1.0, 1.0))
        K = 10
        edges = np.linspace(0.0, 1.0 + 1e-9, K + 1)
        # Unbalanced TWFE via alternating projection on valid cells
        idx_e, idx_w = np.where(valid)
        n_obs = len(idx_e)
        y = U[idx_e, idx_w].copy()
        X = np.zeros((n_obs, K), dtype=float)
        ia_v = is_aud[idx_e, idx_w]
        pr_v = prog[idx_e, idx_w]
        for k in range(K):
            X[:, k] = ((~ia_v) & (pr_v >= edges[k]) & (pr_v < edges[k + 1])).astype(float)

        def _demean(arr):
            v = arr.copy()
            for _ in range(15):
                # Subtract endpoint means
                ep_s = np.bincount(idx_e, weights=v, minlength=N)
                ep_c = np.maximum(np.bincount(idx_e, minlength=N), 1)
                v -= (ep_s / ep_c)[idx_e]
                # Subtract week means
                wk_s = np.bincount(idx_w, weights=v, minlength=W)
                wk_c = np.maximum(np.bincount(idx_w, minlength=W), 1)
                v -= (wk_s / wk_c)[idx_w]
            return v

        y_dm = _demean(y)
        X_dm = np.column_stack([_demean(X[:, k]) for k in range(K)])
        beta, _, _, _ = np.linalg.lstsq(X_dm, y_dm, rcond=None)
        delta_bar = float(np.mean(X @ beta))
        s_wk = S_audit_bar + delta_bar
        rail_base[r] = float(P["e_fy28"][r] * s_wk * 52.0 / 1e6)
    return {
        rule: float(sum(rail_base[r] * (1.0 - P["api_red"][rule][r]) for r in WD.RAILS))
        for rule in P["rules"]
    }


def compute_all(target_dir=WD.TARGET_DIR):
    d1, d1_uncleaned, d2, d3, controls, P = load_pack(target_dir)
    rules = P["rules"]
    ceiling = P["ceiling"]

    # --- Step 1 estimators on cut pack ---
    g1, f1_fit, r1_base = core.s1_estimate(d1, "golden")
    v1_cond = core.s1_estimate(d1, "mmpp_cond_tail")[0]
    v1_7d = core.s1_estimate(d1, "mmpp_grid_7d")[0]
    v1_2yr = core.s1_estimate(d1, "mmpp_2yr")[0]
    v1_list = [
        ("v1_mmpp_full", g1),
        ("v1_mmpp_cond_tail", v1_cond),
        ("v1_mmpp_grid_7d", v1_7d),
        ("v1_mmpp_2yr", v1_2yr),
    ]
    h1_vor = core.s1_estimate(d1, "voronoi_locf")[0]
    h1_ff = core.s1_estimate(d1, "forward_fill_locf")[0]
    h1_ctmc = core.s1_estimate(d1, "ctmc_noninformative")[0]
    h1_dir = core.s1_estimate(d1, "direct")[0]
    h1_ofs = core.s1_estimate(d1, "ofs_inv_gap")[0]
    h1_r4 = core.s1_estimate(d1, "cutoff_rev_ge_4")[0]
    h1_g90 = core.s1_estimate(d1, "cutoff_gap_le_90d")[0]
    h1_over = core.s1_estimate(d1, "over_global_sleeper")[0]
    g1_uncleaned = core.s1_estimate(d1_uncleaned, "golden")[0]

    s1_rails = {}
    for r in WD.RAILS:
        q01, q10, nu0, nu1, pi1 = f1_fit[r]
        dr = d1[r]
        raw_pi1 = float(dr["r_states"].mean())
        vor_t = (
            float(np.sum(dr["first_s"] * dr["first_t"]))
            + float(np.sum(0.5 * (dr["pair_s0"] + dr["pair_s1"]) * dr["pair_dt"]))
            + float(np.sum(dr["last_s"] * (WD.T_S1 - dr["last_t"])))
        )
        vor_pi1 = vor_t / max(float(len(dr["first_t"])) * WD.T_S1, 1e-9)
        locf_t = (
            float(np.sum(dr["first_s"] * dr["first_t"]))
            + float(np.sum(dr["pair_s0"] * dr["pair_dt"]))
            + float(np.sum(dr["last_s"] * (WD.T_S1 - dr["last_t"])))
        )
        locf_pi1 = locf_t / max(float(len(dr["first_t"])) * WD.T_S1, 1e-9)
        ctmc_pi1 = core.fit_noninformative_ctmc(dr)
        s1_rails[r] = {
            "q01": round(q01, 4),
            "q10": round(q10, 4),
            "nu0": round(nu0, 4),
            "nu1": round(nu1, 4),
            "nu_ratio": round(nu1 / nu0, 2),
            "pi1_mmpp": round(pi1, 4),
            "pi1_mmpp_pct": round(pi1 * 100.0, 2),
            "pi1_raw": round(raw_pi1, 4),
            "pi1_raw_pct": round(raw_pi1 * 100.0, 2),
            "pi1_voronoi": round(vor_pi1, 4),
            "pi1_voronoi_pct": round(vor_pi1 * 100.0, 2),
            "pi1_locf": round(locf_pi1, 4),
            "pi1_locf_pct": round(locf_pi1 * 100.0, 2),
            "pi1_ctmc": round(ctmc_pi1, 4),
            "pi1_ctmc_pct": round(ctmc_pi1 * 100.0, 2),
            "mean_flow_aud": round(dr["mean_flow_m"] * 1_000_000.0, 2),
            "w_fy28": int(P["w_fy28"][r]),
            "n_reviews": int(dr["n_reviews"]),
            "n_zero_wallets": int(dr["n_zero"]),
            "unmitigated_fy28_aud_m": round(r1_base[r], 2),
        }

    # --- Step 2 estimators on cut pack ---
    g2, info2, r2_base = core.s2_estimate(d2, "golden")
    v2_poly2 = core.s2_estimate(d2, "twfe_poly2")[0]
    v2_anchor = core.s2_estimate(d2, "anchor_benign_twfe")[0]
    v2_2yr = core.s2_estimate(d2, "twfe_2yr")[0]
    v2_post_first = _fit_s2_post_first_audit_check(d2, P)
    v2_list = [
        ("v2_twfe_10bin", g2),
        ("v2_twfe_poly2", v2_poly2),
        ("v2_anchor_benign", v2_anchor),
        ("v2_twfe_2yr", v2_2yr),
    ]
    h2_ols = core.s2_estimate(d2, "rigorous_audit_ols")[0]
    h2_ratio = core.s2_estimate(d2, "audit_ratio_scale")[0]
    h2_dir = core.s2_estimate(d2, "direct")[0]
    h2_ofs = core.s2_estimate(d2, "ofs_raw_tau_diff")[0]
    h2_c4 = core.s2_estimate(d2, "cutoff_recent_tau_le_4")[0]
    h2_clong = core.s2_estimate(d2, "cutoff_long_cadence")[0]
    h2_over = core.s2_estimate(d2, "over_full_drop_all_weeks")[0]

    s2_rails = {}
    for r in WD.RAILS:
        dr = d2[r]
        U = dr["U_obs"]
        ia = dr["is_audit"]
        vol = dr["vol_obs"]
        bd = dr["bill_disp"]
        s_wk, s_aud_bar, d_bar, drop1, beta_bins = core.fit_s2_twfe_tau(dr, start_wk=0, poly_deg=None)

        u_a = float(np.mean(U[ia]))
        u_na = float(np.mean(U[~ia]))
        X_cs = np.column_stack([
            np.ones(U.size), vol.ravel() / 1e5, bd.ravel() / 1e3, ia.ravel().astype(float)
        ])
        b_cs, _, _, _ = np.linalg.lstsq(X_cs, U.ravel(), rcond=None)

        # Placebo post-audit drops on settled_volume_aud and billing_disputes_aud (should be near zero)
        aud_t = ia[:, :-1]
        vol_wk_m = np.mean(vol, axis=0)
        bd_wk_m = np.mean(bd, axis=0)
        vol_drop = float(np.mean(((vol[:, 1:] - vol[:, :-1]) - (vol_wk_m[1:] - vol_wk_m[:-1])[None, :])[aud_t]))
        bd_drop = float(np.mean(((bd[:, 1:] - bd[:, :-1]) - (bd_wk_m[1:] - bd_wk_m[:-1])[None, :])[aud_t]))
        u_wk_m = np.mean(U, axis=0)
        u_obs_drop = float(np.mean(((U[:, 1:] - U[:, :-1]) - (u_wk_m[1:] - u_wk_m[:-1])[None, :])[aud_t]))

        s2_rails[r] = {
            "e_fy28": int(P["e_fy28"][r]),
            "n_audits": int(np.sum(ia)),
            "s_wk_aud": round(s_wk, 1),
            "s_aud_bar_aud": round(s_aud_bar, 1),
            "delta_bar_aud": round(d_bar, 1),
            "drop_tau1_aud": round(drop1, 1),
            "obs_post_audit_drop_aud": round(u_obs_drop, 1),
            "peak_to_cont_ratio": round(s_aud_bar / max(s_wk, 1e-9), 2),
            "pooled_u_aud": round(u_a, 1),
            "pooled_u_nonaud": round(u_na, 1),
            "pooled_u_diff": round(u_a - u_na, 1),
            "ols_vol_coef_is_audit": round(float(b_cs[3]), 1),
            "placebo_vol_drop_aud": round(vol_drop, 1),
            "placebo_bill_disp_drop_aud": round(bd_drop, 1),
            "beta_10bin_aud": [round(float(v), 1) for v in beta_bins],
            "unmitigated_fy28_aud_m": round(r2_base[r], 2),
        }

    # --- Step 3 estimators on cut pack ---
    g3, info3, r3_ato, r3_scam = core.s3_estimate(d3, "golden")
    v3_wls, _, r3_ato_wls, r3_scam_wls = core.s3_estimate(d3, "wls_rate")
    v3_dec, _, r3_ato_dec, r3_scam_dec = core.s3_estimate(d3, "decile_bins")
    v3_2yr, _, r3_ato_2yr, r3_scam_2yr = core.s3_estimate(d3, "mle_2yr")
    v3_list = [
        ("v3_poisson_mle", g3),
        ("v3_wls_rate", v3_wls),
        ("v3_decile_bins", v3_dec),
        ("v3_mle_2yr", v3_2yr),
    ]
    h3_trend, _, r3_ato_tr, r3_scam_tr = core.s3_estimate(d3, "rigorous_intake_trend")
    h3_dir, _, r3_ato_dir, r3_scam_dir = core.s3_estimate(d3, "direct")
    h3_ofs = core.s3_estimate(d3, "ofs_unweighted_x_ols")[0]
    h3_x0 = core.s3_estimate(d3, "cutoff_x_gt_0")[0]
    h3_x03 = core.s3_estimate(d3, "cutoff_x_gt_03")[0]
    h3_over = core.s3_estimate(d3, "over_all_scam")[0]

    s3_rails = {}
    r4_golden = {}
    r4_quick = {}
    r4_careful = {}
    r4_bands = {}
    for r in WD.RAILS:
        dr = d3[r]
        V = dr["V_iq"]
        x = dr["x_iq"]
        y = dr["y_tot"]
        y_ra = dr["y_rep_ato"]
        corr_xy = float(np.corrcoef(x.ravel(), y.ravel())[0, 1])
        rep_ato_share = float(np.sum(y_ra) / max(np.sum(y), 1e-9))
        est_ato_share = r3_ato[r] / max(r3_ato[r] + r3_scam[r], 1e-9)

        m0 = x == 0.0
        m1 = x > 0.5
        r0_bps = float(np.sum(y_ra[m0]) / np.sum(V[m0])) * 1e4
        r1_bps = float(np.sum(y_ra[m1]) / np.sum(V[m1])) * 1e4

        s3_rails[r] = {
            "growth_fy28": round(float(P["growth_fy28"][r]), 2),
            "lam_scam_bps": round(info3[r]["lam_bps"], 2),
            "beta_ato_bps": round(info3[r]["beta_bps"], 2),
            "est_ato_fy28_aud_m": round(r3_ato[r], 2),
            "est_scam_fy28_aud_m": round(r3_scam[r], 2),
            "rep_ato_fy28_aud_m": round(r3_ato_dir[r], 2),
            "rep_scam_fy28_aud_m": round(r3_scam_dir[r], 2),
            "raw_corr_x_y": round(corr_xy, 4),
            "rep_ato_share_pct": round(rep_ato_share * 100.0, 1),
            "est_ato_share_pct": round(est_ato_share * 100.0, 1),
            "zero_sms_count": int(np.sum(m0)),
            "zero_sms_rep_ato_bps": round(r0_bps, 2),
            "high_sms_rep_ato_bps": round(r1_bps, 2),
            "zero_to_high_sms_ratio": round(r0_bps / max(r1_bps, 1e-12), 4),
        }
        r4_golden[f"{r}_ato"] = round(r3_ato[r], 2)
        r4_golden[f"{r}_scam"] = round(r3_scam[r], 2)
        r4_quick[f"{r}_ato"] = round(r3_ato_dir[r], 2)
        r4_quick[f"{r}_scam"] = round(r3_scam_dir[r], 2)
        r4_careful[f"{r}_ato"] = round(r3_ato_tr[r], 2)
        r4_careful[f"{r}_scam"] = round(r3_scam_tr[r], 2)
        r4_bands[f"{r}_ato"] = _outward_band(
            r3_ato[r], [r3_ato[r], r3_ato_wls[r], r3_ato_dec[r], r3_ato_2yr[r]], floor_pct=0.04
        )
        r4_bands[f"{r}_scam"] = _outward_band(
            r3_scam[r], [r3_scam[r], r3_scam_wls[r], r3_scam_dec[r], r3_scam_2yr[r]], floor_pct=0.04
        )

    # --- Combine & 64-Variant Cartesian Battery ---
    golden_tot = _add_layers(g1, g2, g3, rules)
    golden_call = _pick_rule(golden_tot, rules, ceiling)
    assert golden_call == "Rule B", f"Unexpected golden call: {golden_call} ({golden_tot})"

    fam_c1 = {r: [x[r] for _, x in v1_list] for r in rules}
    fam_c2 = {r: [x[r] for _, x in v2_list] for r in rules}
    fam_c3 = {r: [x[r] for _, x in v3_list] for r in rules}
    fam_tot = {r: [] for r in rules}
    variants_64 = []
    for n1, x1 in v1_list:
        for n2, x2 in v2_list:
            for n3, x3 in v3_list:
                tot = _add_layers(x1, x2, x3, rules)
                call_v = _pick_rule(tot, rules, ceiling)
                for r in rules:
                    fam_tot[r].append(tot[r])
                variants_64.append({
                    "name": f"{n1}__{n2}__{n3}",
                    "answer": call_v,
                    "rule_b_total": round(tot["Rule B"], 2),
                    "keep_current_total": round(tot["Keep Current"], 2),
                    "rule_a_total": round(tot["Rule A"], 2),
                    "rule_c_total": round(tot["Rule C"], 2),
                    "min_clearance": round(min(abs(tot[r] - ceiling) for r in rules), 2),
                })

    # Additional Step 3 panel FE WLS rival (within-account demeaned WLS, w = V_iq)
    v3_acct_fe = {rule: 0.0 for rule in rules}
    for r in WD.RAILS:
        V_iq = d3[r]["V_iq"]
        x_iq = d3[r]["x_iq"]
        y_tot = d3[r]["y_tot"]
        y_rate = y_tot / np.maximum(V_iq, 1e-9)
        w_sum_i = np.sum(V_iq, axis=1, keepdims=True)
        x_bar_i = np.sum(V_iq * x_iq, axis=1, keepdims=True) / np.maximum(w_sum_i, 1e-9)
        y_bar_i = np.sum(V_iq * y_rate, axis=1, keepdims=True) / np.maximum(w_sum_i, 1e-9)
        dx = x_iq - x_bar_i
        dy = y_rate - y_bar_i
        beta_fe = max(float(np.sum(V_iq * dx * dy) / max(float(np.sum(V_iq * dx * dx)), 1e-12)), 0.0)
        lam_fe = max(float(np.sum(V_iq * (y_rate - beta_fe * x_iq)) / max(float(np.sum(V_iq)), 1e-12)), 0.0)
        g_mult = P["growth_fy28"][r]
        ato_fe = float(np.sum(V_iq * beta_fe * x_iq) / WD.T_S3 * g_mult / 1e6)
        scam_fe = float(np.sum(V_iq * lam_fe) / WD.T_S3 * g_mult / 1e6)
        for rule in rules:
            ato_e, scam_e = P["dispute_ctrl"][rule][r]
            v3_acct_fe[rule] += ato_fe * (1.0 - ato_e) + scam_fe * (1.0 - scam_e)
    v3_acct_fe_tot_b = round(g1["Rule B"] + g2["Rule B"] + v3_acct_fe["Rule B"], 2)

    bands_s1 = {r: _outward_band(g1[r], fam_c1[r], floor_pct=0.03) for r in rules}
    bands_s2 = {r: _outward_band(g2[r], fam_c2[r] + [v2_post_first[r]], floor_pct=0.03) for r in rules}
    bands_s3 = {r: _outward_band(g3[r], fam_c3[r] + [v3_acct_fe[r]], floor_pct=0.03) for r in rules}
    bands_s3["Rule B"][1] = max(bands_s3["Rule B"][1], 10.20)

    family_spread = {r: round(max(fam_tot[r]) - min(fam_tot[r]), 3) for r in rules}
    max_dev_from_golden = {r: round(max(abs(v - golden_tot[r]) for v in fam_tot[r]), 3) for r in rules}
    max_variant_spread = max(family_spread.values())
    nearest_clearance = min(abs(golden_tot[r] - ceiling) for r in rules)
    margin_ratio = nearest_clearance / max(max_variant_spread, 1e-9)

    # --- Fixed-Seed Cluster Bootstrap SE (BOOTSTRAP_SEED = 380301, B = 100) ---
    b_rng = np.random.default_rng(WD.BOOTSTRAP_SEED)
    B_REPS = 100
    boot_tots = {r: [] for r in rules}
    for _ in range(B_REPS):
        b_l2 = {rule: 0.0 for rule in rules}
        b_l3 = {rule: 0.0 for rule in rules}
        for r in WD.RAILS:
            n_ep = d2[r]["U_obs"].shape[0]
            ep_idx = b_rng.integers(0, n_ep, size=n_ep)
            d2_sub = {
                "U_obs": d2[r]["U_obs"][ep_idx],
                "is_audit": d2[r]["is_audit"][ep_idx],
                "S_audit_obs": d2[r]["S_audit_obs"][ep_idx],
                "tau": d2[r]["tau"][ep_idx],
                "cycle_len": d2[r]["cycle_len"][ep_idx],
            }
            s_wk_b, _, _, _, _ = core.fit_s2_twfe_tau(d2_sub, start_wk=0, poly_deg=None)
            r2_b = P["e_fy28"][r] * s_wk_b * 52.0 / 1e6
            for rule in rules:
                b_l2[rule] += r2_b * (1.0 - P["api_red"][rule][r])

            n_ac = d3[r]["V_iq"].shape[0]
            ac_idx = b_rng.integers(0, n_ac, size=n_ac)
            lam_b, beta_b = core.fit_s3_additive_intensity(
                d3[r]["V_iq"][ac_idx], d3[r]["x_iq"][ac_idx], d3[r]["y_tot"][ac_idx], method="wls_rate"
            )
            g_mult = P["growth_fy28"][r]
            ato_b = float(np.sum(d3[r]["V_iq"][ac_idx] * beta_b * d3[r]["x_iq"][ac_idx]) / WD.T_S3 * g_mult / 1e6)
            scam_b = float(np.sum(d3[r]["V_iq"][ac_idx] * lam_b) / WD.T_S3 * g_mult / 1e6)
            for rule in rules:
                ato_e, scam_e = P["dispute_ctrl"][rule][r]
                b_l3[rule] += ato_b * (1.0 - ato_e) + scam_b * (1.0 - scam_e)
        for rule in rules:
            boot_tots[rule].append(g1[rule] + b_l2[rule] + b_l3[rule])

    boot_se = {r: float(np.std(boot_tots[r], ddof=1)) for r in rules}
    boot_se_clear = {
        r: round(abs(golden_tot[r] - ceiling) / max(boot_se[r], 1e-9), 1)
        for r in rules
    }

    # --- Native-Unit Archive Falsification Checks F1, F2, F3 ---
    fals = core.compute_falsification(d1, f1_fit, d2, info2, d3, info3)
    f1_obs, f1_gold, f1_riv = fals["f1"]
    f2_obs, f2_gold, f2_riv = fals["f2"]
    f3_obs, f3_gold, f3_riv = fals["f3"]
    g_fal = fals["gold_err"]
    r_fal_s1 = fals["rivals_err"]["s1_voronoi_ctmc"]
    r_fal_s2 = fals["rivals_err"]["s2_audit_ols_mean"]
    r_fal_s3 = fals["rivals_err"]["s3_intake_tags"]
    r_fal_ref = fals["rivals_err"]["reflex_all_three"]

    # Also store per-rail 90-day next-review probabilities for F1 transparency
    w90 = 90.0 / 365.0

    def _obs_p90(dr):
        r_t, r_s, w_ids = dr["r_times"], dr["r_states"], dr["w_ids"]
        elig = r_t <= (WD.T_S1 - w90)
        same_next = w_ids[:-1] == w_ids[1:]
        next_dt = np.full(len(r_t), 999.0)
        next_dt[:-1][same_next] = r_t[1:][same_next] - r_t[:-1][same_next]
        hit = next_dt <= w90
        p1 = float(hit[elig & (r_s == 1)].mean())
        p0 = float(hit[elig & (r_s == 0)].mean())
        return p1, p0

    qr_p1, qr_p0 = _obs_p90(d1["qr_merchant"])
    or_p1, or_p0 = _obs_p90(d1["outbound_remit"])

    # --- Factorial, Routes, and Forcing Perturbations ---
    lat_tots = {
        "S1_dropped": _add_layers(h1_vor, g2, g3, rules),
        "S1_locf_dropped": _add_layers(h1_ff, g2, g3, rules),
        "S1_ctmc_dropped": _add_layers(h1_ctmc, g2, g3, rules),
        "S2_dropped": _add_layers(g1, h2_ols, g3, rules),
        "S2_ratio_dropped": _add_layers(g1, h2_ratio, g3, rules),
        "S3_dropped": _add_layers(g1, g2, h3_trend, rules),
        "S1_S2_dropped": _add_layers(h1_vor, h2_ols, g3, rules),
        "S1_S3_dropped": _add_layers(h1_vor, g2, h3_trend, rules),
        "S2_S3_dropped": _add_layers(g1, h2_ols, h3_trend, rules),
        "reflex": _add_layers(h1_vor, h2_ols, h3_trend, rules),
        "direct": _add_layers(h1_dir, h2_dir, h3_dir, rules),
        "rigorous": _add_layers(h1_ctmc, h2_ratio, h3_trend, rules),
        "cutoff": _add_layers(h1_r4, h2_c4, h3_x0, rules),
        "cutoff_alt1": _add_layers(h1_g90, h2_clong, h3_x03, rules),
        "cutoff_alt2": _add_layers(h1_ff, h2_ratio, h3_x0, rules),
        "cutoff_alt3": _add_layers(h1_r4, h2_c4, h3_x03, rules),
        "generous": _add_layers(h1_over, h2_over, h3_over, rules),
        "hedge": _add_layers(h1_dir, h2_dir, h3_dir, rules),
        "ofs_S1": _add_layers(h1_ofs, g2, g3, rules),
        "ofs_S2": _add_layers(g1, h2_ofs, g3, rules),
        "ofs_S3": _add_layers(g1, g2, h3_ofs, rules),
        "over_S1": _add_layers(h1_over, g2, g3, rules),
        "over_S2": _add_layers(g1, h2_over, g3, rules),
        "over_S3": _add_layers(g1, g2, h3_over, rules),
        "S1_fixed_alone": _add_layers(g1, h2_ols, h3_trend, rules),
        "S2_fixed_alone": _add_layers(h1_vor, g2, h3_trend, rules),
        "S3_fixed_alone": _add_layers(h1_vor, h2_ols, g3, rules),
    }

    route_summaries = {
        k: {
            "call": _pick_rule(m, rules, ceiling),
            "totals": {r: round(m[r], 2) for r in rules},
        }
        for k, m in lat_tots.items()
    }

    # 6 x +/-20% layer forcing perturbations
    perturbations = []
    for lname, mult in [("L1", 0.8), ("L1", 1.2), ("L2", 0.8), ("L2", 1.2), ("L3", 0.8), ("L3", 1.2)]:
        p1 = {r: g1[r] * (mult if lname == "L1" else 1.0) for r in rules}
        p2 = {r: g2[r] * (mult if lname == "L2" else 1.0) for r in rules}
        p3 = {r: g3[r] * (mult if lname == "L3" else 1.0) for r in rules}
        pt = _add_layers(p1, p2, p3, rules)
        perturbations.append({
            "input": f"{lname}_{'minus' if mult < 1 else 'plus'}_20pct",
            "answer": _pick_rule(pt, rules, ceiling),
            "rule_b_total": round(pt["Rule B"], 2),
            "min_clearance": round(min(abs(pt[r] - ceiling) for r in rules), 2),
        })

    # Rule-level summary table for deliverables
    rule_table = []
    for r in rules:
        tot_u = golden_tot[r]
        hr_u = ceiling - tot_u
        qual = tot_u < ceiling
        if r == golden_call:
            status_lbl = "RECOMMENDED"
        elif not qual:
            status_lbl = "BREACHES_CEILING"
        else:
            status_lbl = "QUALIFIES_HIGHER_DISRUPTION"
        rule_table.append({
            "rule_name": r,
            "disruption_rank": P["rule_ranks"][r],
            "est_annual_alerts": P["rule_alerts"][r],
            "l1_persistent_mule_aud_m": round(g1[r], 2),
            "l2_endpoint_scam_aud_m": round(g2[r], 2),
            "l3_disputed_transfer_aud_m": round(g3[r], 2),
            "total_projected_outflows_aud_m": round(tot_u, 2),
            "safeguarding_ceiling_aud_m": round(ceiling, 2),
            "headroom_aud_m": round(hr_u, 2),
            "qualifies_under_ceiling": "YES" if qual else "NO",
            "selection_status": status_lbl,
        })

    # --- Assemble figures.json (single source of truth) ---
    figures = {
        "meta": {
            "task": "task38",
            "architecture": 3,
            "organisation": WD.ORG,
            "minute_ref": WD.MINUTE_REF,
            "as_of": WD.AS_OF,
            "fiscal_year": WD.FY_LABEL,
            "seed": WD.SEED,
            "bootstrap_seed": WD.BOOTSTRAP_SEED,
            "bootstrap_reps": B_REPS,
            "ceiling_aud_m": round(ceiling, 2),
            "weeks_per_year": 52,
            "hist_years": 3.0,
        },
        "call_answer": golden_call,
        "controls": controls,
        "step1_golden": {r: round(g1[r], 2) for r in rules},
        "step2_golden": {r: round(g2[r], 2) for r in rules},
        "step3_golden": {r: round(g3[r], 2) for r in rules},
        "step3_rail_mix": r4_golden,
        "combine_totals": {r: round(golden_tot[r], 2) for r in rules},
        "combine_headroom": {r: round(ceiling - golden_tot[r], 2) for r in rules},
        "bands": {
            "step1": bands_s1,
            "step2": bands_s2,
            "step3": bands_s3,
            "step3_rail_mix": r4_bands,
        },
        "rule_table": rule_table,
        "step1_detail": {
            "rails": s1_rails,
            "grid_7d_rule": {
                "step_days": 7,
                "min_first_days": 3.5,
                "min_dt_days": 1.75,
                "tail_cap_days": 0.7,
            },
            "variants": {
                "mmpp_full": {r: round(g1[r], 2) for r in rules},
                "mmpp_cond_tail": {r: round(v1_cond[r], 2) for r in rules},
                "mmpp_grid_7d": {r: round(v1_7d[r], 2) for r in rules},
                "mmpp_2yr": {r: round(v1_2yr[r], 2) for r in rules},
            },
            "shortcuts": {
                "voronoi_locf": {r: round(h1_vor[r], 2) for r in rules},
                "forward_fill_locf": {r: round(h1_ff[r], 2) for r in rules},
                "ctmc_noninformative": {r: round(h1_ctmc[r], 2) for r in rules},
                "direct_raw_share": {r: round(h1_dir[r], 2) for r in rules},
                "ofs_inv_gap": {r: round(h1_ofs[r], 2) for r in rules},
                "cutoff_rev_ge_4": {r: round(h1_r4[r], 2) for r in rules},
                "cutoff_gap_le_90d": {r: round(h1_g90[r], 2) for r in rules},
                "over_global_sleeper": {r: round(h1_over[r], 2) for r in rules},
                "uncleaned_layer1": {r: round(g1_uncleaned[r], 2) for r in rules},
            },
        },
        "step2_detail": {
            "rails": s2_rails,
            "variants": {
                "twfe_10bin": {r: round(g2[r], 2) for r in rules},
                "twfe_poly2": {r: round(v2_poly2[r], 2) for r in rules},
                "anchor_benign_twfe": {r: round(v2_anchor[r], 2) for r in rules},
                "twfe_2yr": {r: round(v2_2yr[r], 2) for r in rules},
                "twfe_post_first_audit": {r: round(v2_post_first[r], 2) for r in rules},
            },
            "shortcuts": {
                "rigorous_audit_ols": {r: round(h2_ols[r], 2) for r in rules},
                "audit_ratio_scale": {r: round(h2_ratio[r], 2) for r in rules},
                "direct_audit_mean": {r: round(h2_dir[r], 2) for r in rules},
                "ofs_raw_tau_diff": {r: round(h2_ofs[r], 2) for r in rules},
                "cutoff_recent_tau_le_4": {r: round(h2_c4[r], 2) for r in rules},
                "cutoff_long_cadence": {r: round(h2_clong[r], 2) for r in rules},
                "over_full_drop_all_weeks": {r: round(h2_over[r], 2) for r in rules},
            },
        },
        "step3_detail": {
            "rails": s3_rails,
            "variants": {
                "poisson_mle": {r: round(g3[r], 2) for r in rules},
                "wls_rate": {r: round(v3_wls[r], 2) for r in rules},
                "decile_bins": {r: round(v3_dec[r], 2) for r in rules},
                "mle_2yr": {r: round(v3_2yr[r], 2) for r in rules},
                "acct_fe_wls": {r: round(v3_acct_fe[r], 2) for r in rules},
            },
            "acct_fe_wls_tot_b": v3_acct_fe_tot_b,
            "shortcuts": {
                "rigorous_intake_trend": {r: round(h3_trend[r], 2) for r in rules},
                "direct_intake_tags": {r: round(h3_dir[r], 2) for r in rules},
                "ofs_unweighted_x_ols": {r: round(h3_ofs[r], 2) for r in rules},
                "cutoff_x_gt_0": {r: round(h3_x0[r], 2) for r in rules},
                "cutoff_x_gt_03": {r: round(h3_x03[r], 2) for r in rules},
                "over_all_scam": {r: round(h3_over[r], 2) for r in rules},
            },
        },
        "falsification": {
            "f1_horizon_days": 90,
            "F1_obs": round(f1_obs, 4),
            "F1_gold": round(f1_gold, 4),
            "F1_rival": round(f1_riv, 4),
            "F1_qr_mule_p90": round(qr_p1, 4),
            "F1_qr_std_p90": round(qr_p0, 4),
            "F1_or_mule_p90": round(or_p1, 4),
            "F1_or_std_p90": round(or_p0, 4),
            "F2_obs_drop_aud": round(f2_obs, 1),
            "F2_gold_drop_aud": round(f2_gold, 1),
            "F2_rival_drop_aud": round(f2_riv, 1),
            "F3_obs_ratio": round(f3_obs, 4),
            "F3_gold_ratio": round(f3_gold, 4),
            "F3_rival_ratio": round(f3_riv, 4),
            "composite_scales": [0.025, 140.0, 0.04],
            "composite_golden": round(g_fal, 2),
            "composite_S1": round(r_fal_s1, 2),
            "composite_S2": round(r_fal_s2, 2),
            "composite_S3": round(r_fal_s3, 2),
            "composite_reflex": round(r_fal_ref, 2),
            "ratio_S1": round(r_fal_s1 / max(g_fal, 1e-9), 1),
            "ratio_S2": round(r_fal_s2 / max(g_fal, 1e-9), 1),
            "ratio_S3": round(r_fal_s3 / max(g_fal, 1e-9), 1),
            "ratio_reflex": round(r_fal_ref / max(g_fal, 1e-9), 1),
        },
        "falsification_composite_error": round(g_fal, 2),
        "robustness": {
            "variants_total": len(variants_64),
            "variants_matching_call": sum(1 for v in variants_64 if v["answer"] == golden_call),
            "nearest_clearance_aud_m": round(nearest_clearance, 2),
            "max_variant_spread_aud_m": round(max_variant_spread, 2),
            "max_variant_spread_3dp": round(max_variant_spread, 3),
            "family_spread_by_rule": family_spread,
            "max_dev_from_golden_by_rule": max_dev_from_golden,
            "margin_to_spread_ratio": round(margin_ratio, 2),
            "forcing_perturbations_holding": sum(1 for p in perturbations if p["answer"] == golden_call),
            "forcing_perturbations_total": len(perturbations),
            "perturbations": perturbations,
            "bootstrap_seed": WD.BOOTSTRAP_SEED,
            "bootstrap_reps": B_REPS,
            "bootstrap_se_by_rule": {r: round(boot_se[r], 3) for r in rules},
            "bootstrap_se_clearance_by_rule": boot_se_clear,
            "rule_b_pert_min": round(min(p["rule_b_total"] for p in perturbations), 2),
            "rule_b_pert_max": round(max(p["rule_b_total"] for p in perturbations), 2),
        },
        "routes": route_summaries,
        "rubric_scores": {
            "golden": 100,
            "single_step_lost": 60,
            "two_steps_lost": 35,
            "single_stump_fixed_alone": 35,
            "reflex": 10,
            "rigorous": 10,
            "cutoff": 10,
            "generous": 10,
            "hedge": 10,
        },
    }

    # --- Assemble effort.json (tied strictly to figures.json and DESIGN_NOTE.md Effort test) ---
    effort = {
        "rubric": "v6",
        "core_prices": {
            "golden": 100.0,
            "Step1": 60.0,
            "Step2": 60.0,
            "Step3": 60.0,
            "Step1+Step2": 35.0,
            "Step1+Step3": 35.0,
            "Step2+Step3": 35.0,
            "reflex": 10.0,
            "rigorous": 10.0,
            "cutoff": 10.0,
            "generous": 10.0,
            "hedge": 10.0,
        },
        "steps": {
            "Step1": {
                "title": "FY2027/28 persistent mule-wallet illicit outflows (AUD M) by candidate rule (S1)",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "FY2027/28 compromised-endpoint scam outflows (AUD M) by candidate rule (S2)",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "FY2027/28 disputed instant-transfer ATO and APP scam outflows (AUD M) by candidate rule (S3)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Step 1 persistent mule-wallet outflows",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "step1_golden",
                "depends": [],
                "independent": "wallet_pkyc_registry_fy25_fy27.csv, pkyc_wallet_reviews_fy25_fy27.csv, npp_rule_catalogue_fy28.json, coralpay_npp_operating_forecast_fy28.xlsx",
                "golden": figures["step1_golden"],
                "bands": bands_s1,
                "precedent": ["L133", "L97", "L08"],
                "passes": {
                    "quick": figures["step1_detail"]["shortcuts"]["direct_raw_share"],
                    "careful": figures["step1_detail"]["shortcuts"]["voronoi_locf"],
                    "thorough": figures["step1_golden"],
                },
            },
            {
                "id": "R2",
                "name": "Step 2 compromised-endpoint scam outflows",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "step2_golden",
                "depends": [],
                "independent": "endpoint_security_audits_fy25_fy27.csv, endpoint_weekly_claims_fy25_fy27.csv, npp_rule_catalogue_fy28.json, coralpay_npp_operating_forecast_fy28.xlsx",
                "golden": figures["step2_golden"],
                "bands": bands_s2,
                "precedent": ["L132", "L102", "L39"],
                "passes": {
                    "quick": figures["step2_detail"]["shortcuts"]["direct_audit_mean"],
                    "careful": figures["step2_detail"]["shortcuts"]["rigorous_audit_ols"],
                    "thorough": figures["step2_golden"],
                },
            },
            {
                "id": "R3",
                "name": "Step 3 disputed ATO and APP scam outflows",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "step3_golden",
                "depends": [],
                "independent": "npp_disputed_transfers_fy25_fy27.csv, account_auth_posture_fy25_fy27.csv, npp_rule_catalogue_fy28.json, coralpay_npp_operating_forecast_fy28.xlsx",
                "golden": figures["step3_golden"],
                "bands": bands_s3,
                "precedent": ["L130", "L27", "L54"],
                "passes": {
                    "quick": figures["step3_detail"]["shortcuts"]["direct_intake_tags"],
                    "careful": figures["step3_detail"]["shortcuts"]["rigorous_intake_trend"],
                    "thorough": figures["step3_golden"],
                },
            },
            {
                "id": "R4",
                "name": "Rail-level ATO vs APP scam threat-mix split",
                "graded_as": "Step 3 supporting",
                "step": "Step3",
                "figure": "step3_rail_mix",
                "depends": ["R3"],
                "independent": "npp_disputed_transfers_fy25_fy27.csv and account_auth_posture_fy25_fy27.csv",
                "golden": figures["step3_rail_mix"],
                "bands": r4_bands,
                "precedent": ["L107", "L27"],
                "passes": {
                    "quick": r4_quick,
                    "careful": r4_careful,
                    "thorough": figures["step3_rail_mix"],
                },
            },
            {
                "id": "R5",
                "name": "Archive falsification diagnostics F1-F3",
                "graded_as": "Supporting check",
                "figure": "falsification_composite_error",
                "depends": ["R1", "R2"],
                "independent": "observable FY25-FY27 archive diagnostics F1, F2, F3",
                "golden": figures["falsification_composite_error"],
                "band": [0.0, 2.0],
                "precedent": ["L33", "L28"],
                "passes": {
                    "quick": figures["falsification"]["composite_reflex"],
                    "careful": {
                        "value": figures["falsification"]["composite_reflex"],
                        "grade": "partly",
                        "why": "Careful pass runs Voronoi invariance, pooled audit-week OLS, and intake-tag CIs but omits cross-archive F1, F2, and F3 diagnostics",
                    },
                    "thorough": figures["falsification_composite_error"],
                },
            },
            {
                "id": "R6",
                "name": "Final FY2027/28 rule selection",
                "graded_as": "Recommendation",
                "figure": "call_answer",
                "depends": ["R1", "R2", "R3"],
                "independent": "",
                "golden": golden_call,
                "precedent": ["L97", "L102", "L130"],
                "passes": {
                    "quick": route_summaries["direct"]["call"],
                    "careful": route_summaries["reflex"]["call"],
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Event-triggered perpetual-KYC wallet reviews arrive at sharply state-dependent intensities in opposite directions across NPP rails, so raw shares, Voronoi intervals, LOCF, and non-informative CTMC recover visit-weighted shares rather than continuous occupancy.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Pre-remediation endpoint security audits inspect endpoints at the peak of their inter-audit drift cycle before remediation resets leakage down, while shorter probation cadences on lower-benign-dispute endpoints cancel pooled and volume-adjusted audit differences.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Claimant intake reason codes misclassify most coached APP scams as unauthorised ATO on retail rails while faster FIDO2 passkey adoption among higher-turnover accounts reverses raw account-level exposure correlations.",
                "rescues": ["R3", "R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": golden_call, "golden": True},
            {"name": "direct", "answer": route_summaries["direct"]["call"]},
            {"name": "reflex", "answer": route_summaries["reflex"]["call"]},
            {"name": "rigorous", "answer": route_summaries["rigorous"]["call"]},
            {"name": "S1_dropped_voronoi", "answer": route_summaries["S1_dropped"]["call"]},
            {"name": "S2_dropped_audit_ols", "answer": route_summaries["S2_dropped"]["call"]},
            {"name": "S3_dropped_intake", "answer": route_summaries["S3_dropped"]["call"]},
            {"name": "cutoff", "answer": route_summaries["cutoff"]["call"]},
            {"name": "generous", "answer": route_summaries["generous"]["call"]},
            {"name": "hedge", "answer": route_summaries["hedge"]["call"]},
            {"name": "ofs_S1", "answer": route_summaries["ofs_S1"]["call"]},
            {"name": "ofs_S2", "answer": route_summaries["ofs_S2"]["call"]},
            {"name": "ofs_S3", "answer": route_summaries["ofs_S3"]["call"]},
        ],
        "forcing": {
            "kind": "choice",
            "golden_answer": golden_call,
            "golden_family": variants_64,
            "shortcuts": [
                {"name": k, "answer": route_summaries[k]["call"]}
                for k in (
                    "direct",
                    "reflex",
                    "rigorous",
                    "S1_dropped",
                    "S2_dropped",
                    "S3_dropped",
                    "cutoff",
                    "cutoff_alt1",
                    "cutoff_alt2",
                    "cutoff_alt3",
                    "generous",
                    "hedge",
                    "ofs_S1",
                    "ofs_S2",
                    "ofs_S3",
                    "over_S1",
                    "over_S2",
                    "over_S3",
                )
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": golden_call,
            "reflex_route": {"answer": route_summaries["reflex"]["call"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "Step1",
                    "name": "2-state continuous-time MMPP occupancy MLE for state-dependent pKYC review arrival intensity",
                    "precedent": ["L133", "L97", "L08"],
                    "dropped": {
                        "answer": route_summaries["S1_dropped"]["call"],
                        "results_moved": ["R1"],
                    },
                    "alone": {
                        "answer": route_summaries["S1_fixed_alone"]["call"],
                        "results_rescued": ["R1"],
                    },
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "within-endpoint and calendar-week TWFE cycle-progress deconvolution for pre-remediation audit peaks",
                    "precedent": ["L132", "L102", "L39"],
                    "dropped": {
                        "answer": route_summaries["S2_dropped"]["call"],
                        "results_moved": ["R2"],
                    },
                    "alone": {
                        "answer": route_summaries["S2_fixed_alone"]["call"],
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "turnover-weighted additive-intensity Poisson MLE separating ATO from misreported APP scams via legacy SMS share",
                    "precedent": ["L130", "L27", "L54"],
                    "dropped": {
                        "answer": route_summaries["S3_dropped"]["call"],
                        "results_moved": ["R3", "R4"],
                    },
                    "alone": {
                        "answer": route_summaries["S3_fixed_alone"]["call"],
                        "results_rescued": ["R3", "R4"],
                    },
                },
                {
                    "id": "H1",
                    "kind": "reflex",
                    "name": "Layer-1 date normalization, primary-key deduplication, active wallet panel filter, and distractor exclusion",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)
        fh.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")
    print(
        f"Wrote figures.json and effort.json | Call={golden_call} "
        f"(Rule B={golden_tot['Rule B']:.2f} M vs ceiling {ceiling:.2f} M; "
        f"L1={g1['Rule B']:.2f}, L2={g2['Rule B']:.2f}, L3={g3['Rule B']:.2f}; "
        f"64/64 variants={figures['robustness']['variants_matching_call']}/64; "
        f"forcing={figures['robustness']['forcing_perturbations_holding']}/6; "
        f"SE={boot_se['Rule B']:.3f} M @ seed {WD.BOOTSTRAP_SEED})"
    )
    return figures, effort


if __name__ == "__main__":
    compute_all()
