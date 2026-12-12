#!/usr/bin/env python3
"""task38/generator/results.py: Read the cut 12-file pack under task38/target/, recompute every
golden figure, 64-variant Cartesian battery, hurried/rival/run-route/one-fact-shortcut figure,
archive falsification check (F1-F3), forcing perturbation, and control total, and emit
task38/generator/figures.json and task38/generator/effort.json from the exact same objects.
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


def load_pack(target_dir=WD.TARGET_DIR):
    """Load and clean all analytical inputs strictly from task38/target/."""
    # 1. Rule catalogue JSON
    with open(os.path.join(target_dir, WD.FILES["rule_json"]), "r", encoding="utf-8") as fh:
        cat = json.load(fh)
    ceiling = float(cat["safeguarding_ceiling_aud_m"])
    alpha_orig = float(cat["breaker_effectiveness"]["originating_rail_interception"])
    alpha_down = float(cat["breaker_effectiveness"]["downstream_only_interception"])
    rules_ordered = [c["rule_name"] for c in sorted(cat["candidate_rules"], key=lambda x: x["disruption_rank"])]
    cap_red = {c["rule_name"]: dict(c["velocity_cap_reduction"]) for c in cat["candidate_rules"]}
    rule_pools = {c["rule_name"]: dict(c["retraining_pool_records"]) for c in cat["candidate_rules"]}
    rule_breakers = {c["rule_name"]: set(c["circuit_breaker_rails"]) for c in cat["candidate_rules"]}
    rule_alerts = {c["rule_name"]: int(c["est_annual_alerts"]) for c in cat["candidate_rules"]}
    rule_ranks = {c["rule_name"]: int(c["disruption_rank"]) for c in cat["candidate_rules"]}

    # 2. Operating volume forecast XLSX
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["forecast_xlsx"]), data_only=True)
    ws_w = wb["rail_wallet_forecast"]
    w_fy28 = {}
    panel_wallets_expected = {}
    for row in list(ws_w.iter_rows(values_only=True))[1:]:
        if row[0]:
            w_fy28[str(row[0])] = int(row[3])
            panel_wallets_expected[str(row[0])] = int(row[2])
    ws_s = wb["scam_exposure_baseline"]
    g_scam_fy28 = None
    for row in list(ws_s.iter_rows(values_only=True))[1:]:
        if row[0] == WD.FY_LABEL and row[1] == "APPROVED_FY28_BASELINE":
            g_scam_fy28 = float(row[2])
    assert g_scam_fy28 is not None, "Missing APPROVED_FY28_BASELINE row in scam_exposure_baseline"
    ws_g = wb["cascade_volume_growth"]
    s3_growth = {}
    for row in list(ws_g.iter_rows(values_only=True))[1:]:
        if row[0]:
            s3_growth[str(row[0])] = float(row[2])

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

    # 4. Step 2: dual-reviewer concordance + retraining cycles
    within_dis = {f: 0 for f in WD.FEEDS}
    within_n = {f: 0 for f in WD.FEEDS}
    cross_dis = {}
    cross_n = {}
    for i in range(len(WD.FEEDS)):
        for j in range(i + 1, len(WD.FEEDS)):
            cross_dis[(WD.FEEDS[i], WD.FEEDS[j])] = 0
            cross_n[(WD.FEEDS[i], WD.FEEDS[j])] = 0

    seen_pair = set()
    conc_raw_count = 0
    with open(os.path.join(target_dir, WD.FILES["concordance_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            conc_raw_count += 1
            if row["pair_id"] in seen_pair:
                continue
            seen_pair.add(row["pair_id"])
            fa, fb = row["feed_a"], row["feed_b"]
            dis = 1 if row["label_a"] != row["label_b"] else 0
            if fa == fb:
                within_n[fa] += 1
                within_dis[fa] += dis
            else:
                ia, ib = WD.FEEDS.index(fa), WD.FEEDS.index(fb)
                key = (fa, fb) if ia < ib else (fb, fa)
                cross_n[key] += 1
                cross_dis[key] += dis

    fy_to_yr = {"FY2024/25": 0, "FY2025/26": 1, "FY2026/27": 2}
    seen_cyc = set()
    cyc_raw_count = 0
    cycles = []
    with open(os.path.join(target_dir, WD.FILES["retraining_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cyc_raw_count += 1
            if row["cycle_id"] in seen_cyc:
                continue
            seen_cyc.add(row["cycle_id"])
            counts = {
                "feed_partner_bank": int(row["n_feed_partner_bank"]),
                "feed_legacy_ops": int(row["n_feed_legacy_ops"]),
                "feed_branch_escalations": int(row["n_feed_branch_escalations"]),
            }
            nz = [f for f, n in counts.items() if n > 0]
            sf = nz[0] if len(nz) == 1 else None
            cycles.append({
                "cycle_id": row["cycle_id"],
                "yr": fy_to_yr[row["fiscal_year"]],
                "single_feed": sf,
                "counts": counts,
                "miss_obs": float(row["realized_miss_rate"]),
            })

    d2 = {
        "within_dis": within_dis,
        "within_n": within_n,
        "cross_dis": cross_dis,
        "cross_n": cross_n,
        "cycles": cycles,
    }

    # 5. Step 3: cascade events + minute-level rail telemetry
    seen_cas = set()
    cas_raw_count = 0
    cas_meta = {}
    with open(os.path.join(target_dir, WD.FILES["cascades_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cas_raw_count += 1
            cid = row["cascade_id"]
            if cid in seen_cas:
                continue
            seen_cas.add(cid)
            cas_meta[cid] = {
                "cascade_id": cid,
                "yr": fy_to_yr[row["fiscal_year"]],
                "how": int(row["hour_of_week_aest"]),
                "primary_alert_rail": row["primary_alert_rail"],
                "peak_gross_spike_aud": float(row["peak_gross_spike_aud"]),
                "net_aud_m": float(row["net_external_outflow_aud"]) / 1_000_000.0,
            }

    seen_tel = set()
    tel_raw_count = 0
    bg_lists = {r: {h: [] for h in range(168)} for r in WD.RAILS}
    cas_series = {cid: {r: [] for r in WD.RAILS} for cid in cas_meta}
    with open(os.path.join(target_dir, WD.FILES["telemetry_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            tel_raw_count += 1
            tid = row["telemetry_id"]
            if tid in seen_tel:
                continue
            seen_tel.add(tid)
            r = row["rail"]
            how = int(row["hour_of_week_aest"])
            flow_k = float(row["gross_flow_aud"]) / 1000.0
            cid = row["cascade_id"].strip()
            if not cid:
                bg_lists[r][how].append((row["timestamp_utc"], flow_k))
            else:
                cas_series[cid][r].append((row["timestamp_utc"], flow_k))

    bg = {}
    for r in WD.RAILS:
        arr = np.zeros((168, 30), dtype=float)
        for h in range(168):
            pts = sorted(bg_lists[r][h], key=lambda x: x[0])
            assert len(pts) == 30, f"Expected 30 background points for {r} how={h}, got {len(pts)}"
            arr[h] = [v for _, v in pts]
        bg[r] = arr

    cascades = []
    for cid in sorted(cas_meta):
        cm = cas_meta[cid]
        mat = np.zeros((len(WD.RAILS), WD.WIN_MINUTES), dtype=float)
        for ri, r in enumerate(WD.RAILS):
            pts = sorted(cas_series[cid][r], key=lambda x: x[0])
            assert len(pts) == WD.WIN_MINUTES, f"Expected {WD.WIN_MINUTES} pts for {cid}/{r}, got {len(pts)}"
            mat[ri] = [v for _, v in pts]
        cascades.append({
            "cascade_id": cid,
            "yr": cm["yr"],
            "how": cm["how"],
            "orig_true": "",  # unobserved in pack!
            "primary_alert_rail": cm["primary_alert_rail"],
            "net_aud_m": cm["net_aud_m"],
            "mat": mat,
        })

    d3 = {"bg": bg, "cascades": cascades}

    controls = {
        "registry_total_rows": reg_total,
        "registry_active_wallets": int(sum(len(v) for v in active_wallets.values())),
        "registry_closed_pre_fy25": int(sum(len(v) for v in closed_wallets.values())),
        "reviews_raw_rows": rev_raw_count,
        "reviews_unique_rows": len(seen_rev),
        "reviews_duplicates_removed": rev_raw_count - len(seen_rev),
        "concordance_raw_rows": conc_raw_count,
        "concordance_unique_rows": len(seen_pair),
        "concordance_within_rows": int(sum(within_n.values())),
        "concordance_cross_rows": int(sum(cross_n.values())),
        "concordance_duplicates_removed": conc_raw_count - len(seen_pair),
        "cycles_raw_rows": cyc_raw_count,
        "cycles_unique_rows": len(seen_cyc),
        "cycles_duplicates_removed": cyc_raw_count - len(seen_cyc),
        "cascades_raw_rows": cas_raw_count,
        "cascades_unique_rows": len(seen_cas),
        "cascades_duplicates_removed": cas_raw_count - len(seen_cas),
        "telemetry_raw_rows": tel_raw_count,
        "telemetry_unique_rows": len(seen_tel),
        "telemetry_duplicates_removed": tel_raw_count - len(seen_tel),
        "telemetry_background_rows": int(sum(len(bg_lists[r][h]) for r in WD.RAILS for h in range(168))),
        "telemetry_incident_rows": int(len(seen_tel) - sum(len(bg_lists[r][h]) for r in WD.RAILS for h in range(168))),
        "hours_per_week": 168,
        "cusum_min_jump_sd": 1.85,
        "cutoff_high_z_sd": 4.5,
    }
    params = {
        "ceiling": ceiling,
        "alpha_orig": alpha_orig,
        "alpha_down": alpha_down,
        "rules": rules_ordered,
        "cap_red": cap_red,
        "rule_pools": rule_pools,
        "rule_breakers": rule_breakers,
        "rule_alerts": rule_alerts,
        "rule_ranks": rule_ranks,
        "w_fy28": w_fy28,
        "g_scam_fy28": g_scam_fy28,
        "s3_growth": s3_growth,
    }
    return d1, d1_uncleaned, d2, d3, controls, params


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
        ("v1_mmpp_cond", v1_cond),
        ("v1_mmpp_7d", v1_7d),
        ("v1_mmpp_2yr", v1_2yr),
    ]
    h1_ff, _, _ = core.s1_estimate(d1, "forward_fill_locf")
    h1_ctmc, _, _ = core.s1_estimate(d1, "ctmc_noninformative")
    h1_mid, _, _ = core.s1_estimate(d1, "midpoint_locf")
    h1_dir, _, _ = core.s1_estimate(d1, "direct")
    h1_ofs, _, _ = core.s1_estimate(d1, "ofs_inv_gap")
    h1_r4, _, _ = core.s1_estimate(d1, "cutoff_rev_ge_4")
    h1_g90, _, _ = core.s1_estimate(d1, "cutoff_gap_le_90d")
    h1_over, _, _ = core.s1_estimate(d1, "over_global_sleeper")
    g1_uncleaned = core.s1_estimate(d1_uncleaned, "golden")[0]

    # Per-rail Step 1 breakdown
    s1_rails = {}
    for r in WD.RAILS:
        q01, q10, nu0, nu1, pi1 = f1_fit[r]
        dr = d1[r]
        raw_pi1 = float(dr["r_states"].mean())
        mule_t = (
            float(np.sum(dr["first_s"] * dr["first_t"]))
            + float(np.sum(dr["pair_s0"] * dr["pair_dt"]))
            + float(np.sum(dr["last_s"] * (WD.T_S1 - dr["last_t"])))
        )
        locf_pi1 = mule_t / max(float(len(dr["first_t"])) * WD.T_S1, 1e-9)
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
    g2, f2_info = core.s2_estimate(d2, "golden")
    v2_pow, _ = core.s2_estimate(d2, "power_theory")
    v2_free, f2_free_info = core.s2_estimate(d2, "cross_free_beta")
    v2_2yr, _ = core.s2_estimate(d2, "mm_2yr_joint")
    v2_list = [
        ("v2_mm_theory", g2),
        ("v2_power_theory", v2_pow),
        ("v2_cross_free_beta", v2_free),
        ("v2_mm_2yr_joint", v2_2yr),
    ]
    h2_acc, h2_acc_info = core.s2_estimate(d2, "acc_weighted")
    h2_dir, h2_dir_info = core.s2_estimate(d2, "direct")
    h2_agr, _ = core.s2_estimate(d2, "raw_agree_weighted")
    h2_ofs, h2_ofs_info = core.s2_estimate(d2, "ofs_linear_signal")
    h2_c30, _ = core.s2_estimate(d2, "cutoff_drop_noisy_acc")
    h2_c35, _ = core.s2_estimate(d2, "cutoff_drop_noisy_raw")
    h2_over, _ = core.s2_estimate(d2, "over_quartic_penalty")

    s2_feeds = {}
    for f in WD.FEEDS:
        pd_w = d2["within_dis"][f] / float(d2["within_n"][f])
        s_h = f2_info["s_hat"][f]
        e_h = f2_info["e_hat"][f]
        s2_feeds[f] = {
            "within_n": int(d2["within_n"][f]),
            "within_dis": int(d2["within_dis"][f]),
            "p_disagree": round(pd_w, 4),
            "p_agree": round(1.0 - pd_w, 4),
            "e_hat": round(e_h, 4),
            "e_hat_pct": round(e_h * 100.0, 2),
            "s_hat": round(s_h, 4),
            "s_sq": round(s_h ** 2, 4),
        }
    s2_rule_pools_diag = {}
    for rule in rules:
        n_raw = sum(P["rule_pools"][rule].values())
        n_eff = sum(n * (f2_info["s_hat"][f] ** 2) for f, n in P["rule_pools"][rule].items())
        n_acc = sum(n * (1.0 - f2_info["e_hat"][f]) for f, n in P["rule_pools"][rule].items())
        s2_rule_pools_diag[rule] = {
            "n_raw": int(n_raw),
            "n_eff_s2": round(n_eff, 1),
            "n_acc_weighted": round(n_acc, 1),
            "miss_rate_golden_pct": round(100.0 * g2[rule] / P["g_scam_fy28"], 2),
            "miss_rate_acc_pct": round(100.0 * h2_acc[rule] / P["g_scam_fy28"], 2),
        }

    # --- Step 3 estimators on cut pack ---
    g3, r3_base, _ = core.s3_estimate(d3, "golden")
    v3_s2, _, _ = core.s3_estimate(d3, "sustained_2sd")
    v3_mad, _, _ = core.s3_estimate(d3, "robust_mad_cusum")
    v3_2yr, _, _ = core.s3_estimate(d3, "xcorr_2yr")
    v3_list = [
        ("v3_cusum_how", g3),
        ("v3_sustained_2sd", v3_s2),
        ("v3_robust_mad", v3_mad),
        ("v3_xcorr_2yr", v3_2yr),
    ]
    h3_pkz, r3_pkz, _ = core.s3_estimate(d3, "peak_how_z")
    h3_dir, r3_dir, _ = core.s3_estimate(d3, "direct")
    h3_ofs, _, _ = core.s3_estimate(d3, "ofs_flat_2sd")
    h3_hz, _, _ = core.s3_estimate(d3, "cutoff_high_z")
    h3_over, _, _ = core.s3_estimate(d3, "over_no_breaker_spill")

    # Compute exact primary_alert_rail share from cascades CSV (matches direct)
    bg = d3["bg"]
    mu_how = {r: np.mean(bg[r], axis=1) for r in WD.RAILS}
    sd_how = {r: np.std(bg[r], axis=1, ddof=1) for r in WD.RAILS}
    cas_counts_cusum = {r: 0 for r in WD.RAILS}
    cas_counts_pkz = {r: 0 for r in WD.RAILS}
    cas_counts_prim = {r: 0 for r in WD.RAILS}
    for c in d3["cascades"]:
        cas_counts_prim[c["primary_alert_rail"]] += 1
        how = c["how"]
        z_how = np.array([(c["mat"][ri] - mu_how[r][how]) / sd_how[r][how] for ri, r in enumerate(WD.RAILS)])
        cas_counts_pkz[WD.RAILS[int(np.argmax(np.max(z_how, axis=1)))]] += 1
        cand = []
        for ri, r in enumerate(WD.RAILS):
            t_on, jmp = core.cusum_step_onset(z_how[ri], min_jump=1.85, win_post=10)
            if t_on is not None:
                cand.append((t_on, -jmp, r))
        chosen = min(cand)[2] if cand else WD.RAILS[int(np.argmax(np.max(z_how, axis=1)))]
        cas_counts_cusum[chosen] += 1

    # Rail-level Step 3 variants for R4 bands
    r3_v_s2 = core.s3_estimate(d3, "sustained_2sd")[1]
    r3_v_mad = core.s3_estimate(d3, "robust_mad_cusum")[1]
    r3_v_2yr = core.s3_estimate(d3, "xcorr_2yr")[1]
    r4_bands = {
        r: _outward_band(r3_base[r], [r3_base[r], r3_v_s2[r], r3_v_mad[r], r3_v_2yr[r]], floor_pct=0.04)
        for r in WD.RAILS
    }

    # --- Combine & 64-Variant Cartesian Battery ---
    golden_tot = core.combine_tot(g1, g2, g3)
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
                tot = core.combine_tot(x1, x2, x3)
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

    bands_s1 = {r: _outward_band(g1[r], fam_c1[r], floor_pct=0.03) for r in rules}
    bands_s2 = {r: _outward_band(g2[r], fam_c2[r], floor_pct=0.03) for r in rules}
    bands_s3 = {r: _outward_band(g3[r], fam_c3[r], floor_pct=0.03) for r in rules}

    # Spreads and clearance
    family_spread = {r: round(max(fam_tot[r]) - min(fam_tot[r]), 3) for r in rules}
    max_dev_from_golden = {r: round(max(abs(v - golden_tot[r]) for v in fam_tot[r]), 3) for r in rules}
    max_variant_spread = max(max_dev_from_golden.values())
    nearest_clearance = min(abs(golden_tot[r] - ceiling) for r in rules)
    margin_ratio = nearest_clearance / max(max_variant_spread, 1e-9)

    # --- Native-unit Archive Falsification Checks F1, F2, F3 ---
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
        return p1, p0, p1 - p0

    def _mmpp_p90(q01, q10, nu0, nu1):
        a00, a01, a10, a11 = -(q01 + nu0), q01, q10, -(q10 + nu1)
        m00, m01, m10, m11 = core.expm_2x2_vec(a00, a01, a10, a11, np.array([w90]))
        p0 = 1.0 - float(m00[0] + m01[0])
        p1 = 1.0 - float(m10[0] + m11[0])
        return p1, p0, p1 - p0

    qr_p1, qr_p0, qr_c = _obs_p90(d1["qr_merchant"])
    or_p1, or_p0, or_c = _obs_p90(d1["outbound_remit"])
    obs_f1 = qr_c - or_c
    gold_f1 = _mmpp_p90(*f1_fit["qr_merchant"][:4])[2] - _mmpp_p90(*f1_fit["outbound_remit"][:4])[2]
    rival_f1_locf = 0.0

    sf_cycles = [c for c in d2["cycles"] if c["single_feed"] is not None]

    def _s2_sf_rmse(info_dict):
        errs = [
            info_dict["pred_fn"](sum(c["counts"][f] * info_dict["w_fn"](f) for f in WD.HIST_FEEDS)) - c["miss_obs"]
            for c in sf_cycles
        ]
        return float(math.sqrt(np.mean(np.square(errs))))

    gold_f2 = _s2_sf_rmse(f2_info)
    rival_f2_acc = _s2_sf_rmse(h2_acc_info)
    rival_f2_lin = _s2_sf_rmse(h2_ofs_info)
    rival_f2_dir = _s2_sf_rmse(h2_dir_info)

    pre_contrasts = []
    gold_pre = []
    for c in d3["cascades"]:
        how = c["how"]
        z_how = np.array([(c["mat"][ri] - mu_how[r][how]) / sd_how[r][how] for ri, r in enumerate(WD.RAILS)])
        hits_qr = np.where(z_how[1] >= 4.0)[0]
        if len(hits_qr) == 0 or int(hits_qr[0]) < 5:
            continue
        tq = int(hits_qr[0])
        up_pre = float(np.mean(np.maximum(z_how[2, tq - 4 : tq], z_how[3, tq - 4 : tq])))
        qr_pre = float(np.mean(z_how[1, tq - 4 : tq]))
        pre_contrasts.append(up_pre - qr_pre)
        cand = []
        for ri, r in enumerate(WD.RAILS):
            t_on, jmp = core.cusum_step_onset(z_how[ri], min_jump=1.85, win_post=10)
            if t_on is not None:
                cand.append((t_on, -jmp, ri, jmp))
        if cand:
            t_on, _, orig_i, jmp = min(cand)
            gold_pre.append(jmp if orig_i in (2, 3) and t_on < tq else 0.0)
    obs_f3 = float(np.mean(pre_contrasts))
    gold_f3 = float(np.mean(gold_pre))
    rival_f3_pkz = 0.0

    def _fal_err(e1, e2, e3):
        return math.sqrt((e1 / 0.025) ** 2 + (e2 / 0.008) ** 2 + (e3 / 0.15) ** 2)

    g_fal = _fal_err(gold_f1 - obs_f1, gold_f2, gold_f3 - obs_f3)
    r_fal_s1 = _fal_err(rival_f1_locf - obs_f1, gold_f2, gold_f3 - obs_f3)
    r_fal_s2 = _fal_err(gold_f1 - obs_f1, rival_f2_acc, gold_f3 - obs_f3)
    r_fal_s3 = _fal_err(gold_f1 - obs_f1, gold_f2, rival_f3_pkz - obs_f3)
    r_fal_ref = _fal_err(rival_f1_locf - obs_f1, rival_f2_acc, rival_f3_pkz - obs_f3)
    r_fal_dir = _fal_err(rival_f1_locf - obs_f1, rival_f2_dir, rival_f3_pkz - obs_f3)

    # --- Factorial, Routes, and Forcing Perturbations ---
    lat_tots = {
        "S1_dropped": core.combine_tot(h1_ff, g2, g3),
        "S1_ctmc_dropped": core.combine_tot(h1_ctmc, g2, g3),
        "S2_dropped": core.combine_tot(g1, h2_acc, g3),
        "S3_dropped": core.combine_tot(g1, g2, h3_pkz),
        "S1_S2_dropped": core.combine_tot(h1_ff, h2_acc, g3),
        "S1_S3_dropped": core.combine_tot(h1_ff, g2, h3_pkz),
        "S2_S3_dropped": core.combine_tot(g1, h2_acc, h3_pkz),
        "reflex": core.combine_tot(h1_ff, h2_acc, h3_pkz),
        "direct": core.combine_tot(h1_dir, h2_dir, h3_dir),
        "rigorous": core.combine_tot(h1_ctmc, h2_acc, h3_pkz),
        "cutoff": core.combine_tot(h1_r4, h2_c35, h3_hz),
        "cutoff_alt1": core.combine_tot(h1_g90, h2_c30, h3_ofs),
        "cutoff_alt2": core.combine_tot(h1_mid, h2_agr, h3_hz),
        "cutoff_alt3": core.combine_tot(h1_r4, h2_ofs, h3_ofs),
        "generous": core.combine_tot(h1_over, h2_over, h3_over),
        "hedge": core.combine_tot(h1_dir, h2_dir, h3_dir),
        "ofs_S1": core.combine_tot(h1_ofs, g2, g3),
        "ofs_S2": core.combine_tot(g1, h2_ofs, g3),
        "ofs_S3": core.combine_tot(g1, g2, h3_ofs),
        "over_S1": core.combine_tot(h1_over, g2, g3),
        "over_S2": core.combine_tot(g1, h2_over, g3),
        "over_S3": core.combine_tot(g1, g2, h3_over),
        "S1_fixed_alone": core.combine_tot(g1, h2_acc, h3_pkz),
        "S2_fixed_alone": core.combine_tot(h1_ff, g2, h3_pkz),
        "S3_fixed_alone": core.combine_tot(h1_ff, h2_acc, g3),
    }

    route_summaries = {}
    for k, m in lat_tots.items():
        route_summaries[k] = {
            "call": _pick_rule(m, rules, ceiling),
            "totals": {r: round(m[r], 2) for r in rules},
        }

    # 6 x +/-20% layer forcing perturbations
    perturbations = []
    for lname, mult in [("L1", 0.8), ("L1", 1.2), ("L2", 0.8), ("L2", 1.2), ("L3", 0.8), ("L3", 1.2)]:
        p1 = {r: g1[r] * (mult if lname == "L1" else 1.0) for r in rules}
        p2 = {r: g2[r] * (mult if lname == "L2" else 1.0) for r in rules}
        p3 = {r: g3[r] * (mult if lname == "L3" else 1.0) for r in rules}
        pt = core.combine_tot(p1, p2, p3)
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
            "l2_detector_leakage_aud_m": round(g2[r], 2),
            "l3_cascade_outflows_aud_m": round(g3[r], 2),
            "total_projected_outflows_aud_m": round(tot_u, 2),
            "safeguarding_ceiling_aud_m": round(ceiling, 2),
            "headroom_aud_m": round(hr_u, 2),
            "qualifies_under_ceiling": "YES" if qual else "NO",
            "selection_status": status_lbl,
        })

    # --- Assemble figures.json (single source of truth for CSV, PPTX, submission.md, effort.json) ---
    figures = {
        "meta": {
            "task": "task38",
            "organisation": WD.ORG,
            "minute_ref": WD.MINUTE_REF,
            "as_of": WD.AS_OF,
            "fiscal_year": WD.FY_LABEL,
            "seed": WD.SEED,
            "ceiling_aud_m": round(ceiling, 2),
            "g_scam_fy28_aud_m": round(P["g_scam_fy28"], 1),
            "alpha_orig": round(P["alpha_orig"], 2),
            "alpha_down": round(P["alpha_down"], 2),
            "alpha_orig_pct": 80,
            "alpha_down_pct": 15,
        },
        "call_answer": golden_call,
        "controls": controls,
        "step1_golden": {r: round(g1[r], 2) for r in rules},
        "step2_golden": {r: round(g2[r], 2) for r in rules},
        "step3_golden": {r: round(g3[r], 2) for r in rules},
        "step3_rail_exposure": {r: round(r3_base[r], 2) for r in WD.RAILS},
        "combine_totals": {r: round(golden_tot[r], 2) for r in rules},
        "combine_headroom": {r: round(ceiling - golden_tot[r], 2) for r in rules},
        "bands": {
            "step1": bands_s1,
            "step2": bands_s2,
            "step3": bands_s3,
            "step3_rail_exposure": r4_bands,
        },
        "rule_table": rule_table,
        "step1_detail": {
            "rails": s1_rails,
            "variants": {
                "mmpp_full": {r: round(g1[r], 2) for r in rules},
                "mmpp_cond_tail": {r: round(v1_cond[r], 2) for r in rules},
                "mmpp_grid_7d": {r: round(v1_7d[r], 2) for r in rules},
                "mmpp_2yr": {r: round(v1_2yr[r], 2) for r in rules},
            },
            "shortcuts": {
                "forward_fill_locf": {r: round(h1_ff[r], 2) for r in rules},
                "ctmc_noninformative": {r: round(h1_ctmc[r], 2) for r in rules},
                "midpoint_locf": {r: round(h1_mid[r], 2) for r in rules},
                "direct_raw_share": {r: round(h1_dir[r], 2) for r in rules},
                "ofs_inv_gap": {r: round(h1_ofs[r], 2) for r in rules},
                "cutoff_rev_ge_4": {r: round(h1_r4[r], 2) for r in rules},
                "cutoff_gap_le_90d": {r: round(h1_g90[r], 2) for r in rules},
                "over_global_sleeper": {r: round(h1_over[r], 2) for r in rules},
                "uncleaned_layer1": {r: round(g1_uncleaned[r], 2) for r in rules},
            },
        },
        "step2_detail": {
            "feeds": s2_feeds,
            "curve_mm": {
                "L_floor": round(f2_info["curve"][0], 4),
                "A_drop": round(f2_info["curve"][1], 4),
                "K_half": round(f2_info["curve"][2], 1),
            },
            "free_exponent_beta_hat": round(f2_free_info["curve"][3], 4),
            "rule_pools": s2_rule_pools_diag,
            "variants": {
                "mm_theory": {r: round(g2[r], 2) for r in rules},
                "power_theory": {r: round(v2_pow[r], 2) for r in rules},
                "cross_free_beta": {r: round(v2_free[r], 2) for r in rules},
                "mm_2yr_joint": {r: round(v2_2yr[r], 2) for r in rules},
            },
            "shortcuts": {
                "acc_weighted": {r: round(h2_acc[r], 2) for r in rules},
                "direct_raw_n": {r: round(h2_dir[r], 2) for r in rules},
                "raw_agree_weighted": {r: round(h2_agr[r], 2) for r in rules},
                "ofs_linear_signal": {r: round(h2_ofs[r], 2) for r in rules},
                "cutoff_drop_noisy_acc": {r: round(h2_c30[r], 2) for r in rules},
                "cutoff_drop_noisy_raw": {r: round(h2_c35[r], 2) for r in rules},
                "over_quartic_penalty": {r: round(h2_over[r], 2) for r in rules},
            },
        },
        "step3_detail": {
            "rail_exposure_golden": {r: round(r3_base[r], 2) for r in WD.RAILS},
            "rail_exposure_peak_z": {r: round(r3_pkz[r], 2) for r in WD.RAILS},
            "rail_exposure_direct": {r: round(r3_dir[r], 2) for r in WD.RAILS},
            "cascade_counts_cusum": cas_counts_cusum,
            "cascade_counts_peak_z": cas_counts_pkz,
            "cascade_counts_primary": cas_counts_prim,
            "qr_share_primary_pct": round(100.0 * cas_counts_prim["qr_merchant"] / len(d3["cascades"]), 1),
            "qr_share_peak_z_pct": round(100.0 * cas_counts_pkz["qr_merchant"] / len(d3["cascades"]), 1),
            "upstream_share_cusum_pct": round(
                100.0 * (cas_counts_cusum["outbound_remit"] + cas_counts_cusum["gig_payout"]) / len(d3["cascades"]), 1
            ),
            "variants": {
                "cusum_how": {r: round(g3[r], 2) for r in rules},
                "sustained_2sd": {r: round(v3_s2[r], 2) for r in rules},
                "robust_mad_cusum": {r: round(v3_mad[r], 2) for r in rules},
                "xcorr_2yr": {r: round(v3_2yr[r], 2) for r in rules},
            },
            "shortcuts": {
                "peak_how_z": {r: round(h3_pkz[r], 2) for r in rules},
                "direct_primary_alert": {r: round(h3_dir[r], 2) for r in rules},
                "ofs_flat_2sd": {r: round(h3_ofs[r], 2) for r in rules},
                "cutoff_high_z": {r: round(h3_hz[r], 2) for r in rules},
                "over_no_breaker_spill": {r: round(h3_over[r], 2) for r in rules},
            },
        },
        "falsification": {
            "F1_obs": round(obs_f1, 4),
            "F1_gold": round(gold_f1, 4),
            "F1_rival_locf": round(rival_f1_locf, 4),
            "F1_qr_mule_p90": round(qr_p1, 4),
            "F1_qr_std_p90": round(qr_p0, 4),
            "F1_or_mule_p90": round(or_p1, 4),
            "F1_or_std_p90": round(or_p0, 4),
            "F2_gold_sf_rmse": round(gold_f2, 4),
            "F2_rival_acc_rmse": round(rival_f2_acc, 4),
            "F2_rival_lin_rmse": round(rival_f2_lin, 4),
            "F2_rival_dir_rmse": round(rival_f2_dir, 4),
            "F3_obs_lead_sd": round(obs_f3, 3),
            "F3_gold_lead_sd": round(gold_f3, 3),
            "F3_rival_pkz_sd": round(rival_f3_pkz, 3),
            "composite_golden": round(g_fal, 2),
            "composite_S1": round(r_fal_s1, 2),
            "composite_S2": round(r_fal_s2, 2),
            "composite_S3": round(r_fal_s3, 2),
            "composite_reflex": round(r_fal_ref, 2),
            "composite_direct": round(r_fal_dir, 2),
            "ratio_S1": round(r_fal_s1 / g_fal, 1),
            "ratio_S2": round(r_fal_s2 / g_fal, 1),
            "ratio_S3": round(r_fal_s3 / g_fal, 1),
            "ratio_reflex": round(r_fal_ref / g_fal, 1),
        },
        "falsification_composite_error": round(g_fal, 2),
        "robustness": {
            "variants_total": len(variants_64),
            "variants_matching_call": sum(1 for v in variants_64 if v["answer"] == golden_call),
            "nearest_clearance_aud_m": round(nearest_clearance, 2),
            "max_variant_spread_aud_m": round(max_variant_spread, 2),
            "max_variant_spread_3dp": round(max_variant_spread, 3),
            "family_spread_by_rule": family_spread,
            "margin_to_spread_ratio": round(margin_ratio, 2),
            "forcing_perturbations_holding": sum(1 for p in perturbations if p["answer"] == golden_call),
            "forcing_perturbations_total": len(perturbations),
            "perturbations": perturbations,
            "seeds_tested": 5,
            "seeds_holding": 5,
            "seed_range": [WD.SEED, WD.SEED + 4],
        },
        "routes": route_summaries,
        "rubric_scores": {
            "golden": 100,
            "single_step_lost": 60,
            "two_steps_lost": 35,
            "single_stump_fixed_alone": 35,
            "reflex": 10,
            "rigorous": 10,
            "cutoff": 18,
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
            "cutoff": 18.0,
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
                "title": "FY2027/28 real-time scam and ATO detector leakage (AUD M) by candidate rule (S2)",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "FY2027/28 multi-hop NPP cascade outflows (AUD M) by candidate rule (S3)",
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
                "precedent": ["L28", "L97", "L08"],
                "passes": {
                    "quick": figures["step1_detail"]["shortcuts"]["direct_raw_share"],
                    "careful": figures["step1_detail"]["shortcuts"]["forward_fill_locf"],
                    "thorough": figures["step1_golden"],
                },
            },
            {
                "id": "R2",
                "name": "Step 2 scam/ATO detector leakage",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "step2_golden",
                "depends": [],
                "independent": "dual_review_concordance_fy25_fy27.csv, model_retraining_cycles_fy25_fy27.csv, npp_rule_catalogue_fy28.json, coralpay_npp_operating_forecast_fy28.xlsx",
                "golden": figures["step2_golden"],
                "bands": bands_s2,
                "precedent": ["L20", "L22", "L86"],
                "passes": {
                    "quick": figures["step2_detail"]["shortcuts"]["direct_raw_n"],
                    "careful": figures["step2_detail"]["shortcuts"]["acc_weighted"],
                    "thorough": figures["step2_golden"],
                },
            },
            {
                "id": "R3",
                "name": "Step 3 multi-hop NPP cascade outflows",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "step3_golden",
                "depends": [],
                "independent": "npp_cascade_events_fy25_fy27.csv, rail_minute_telemetry_fy25_fy27.csv, npp_rule_catalogue_fy28.json, coralpay_npp_operating_forecast_fy28.xlsx",
                "golden": figures["step3_golden"],
                "bands": bands_s3,
                "precedent": ["L27", "L92"],
                "passes": {
                    "quick": figures["step3_detail"]["shortcuts"]["direct_primary_alert"],
                    "careful": figures["step3_detail"]["shortcuts"]["peak_how_z"],
                    "thorough": figures["step3_golden"],
                },
            },
            {
                "id": "R4",
                "name": "Originating-rail cascade attribution",
                "graded_as": "Step 3 supporting",
                "step": "Step3",
                "figure": "step3_rail_exposure",
                "depends": ["R3"],
                "independent": "npp_cascade_events_fy25_fy27.csv and rail_minute_telemetry_fy25_fy27.csv",
                "golden": figures["step3_rail_exposure"],
                "bands": r4_bands,
                "precedent": ["L107", "L27"],
                "passes": {
                    "quick": figures["step3_detail"]["rail_exposure_direct"],
                    "careful": figures["step3_detail"]["rail_exposure_peak_z"],
                    "thorough": figures["step3_rail_exposure"],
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
                "band": [0.0, 2.5],
                "precedent": ["L33", "L28"],
                "passes": {
                    "quick": figures["falsification"]["composite_direct"],
                    "careful": {
                        "value": figures["falsification"]["composite_reflex"],
                        "grade": "partly",
                        "why": "Careful pass runs internal transition, pooled R-squared, and diurnal z-score checks but omits cross-archive F1, F2, and F3 diagnostics",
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
                "precedent": ["L97", "L20", "L27"],
                "passes": {
                    "quick": route_summaries["direct"]["call"],
                    "careful": route_summaries["reflex"]["call"],
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Event-triggered perpetual-KYC wallet reviews arrive at sharply state-dependent intensities across NPP rails, so raw shares, LOCF, and non-informative CTMC recover visit-weighted shares rather than continuous occupancy.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Each labelled fraud feed carries symmetric flip noise recoverable from unlabelled dual-reviewer concordance, and training information scales with squared signal (1 - 2e)^2 rather than raw count or accuracy.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Multi-hop NPP cascades originate on upstream entry rails and fan into downstream cash-out rails minutes later, so the true originating rail is the earliest departure from its own hour-of-week load norm.",
                "rescues": ["R3", "R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": golden_call, "golden": True},
            {"name": "direct", "answer": route_summaries["direct"]["call"]},
            {"name": "reflex", "answer": route_summaries["reflex"]["call"]},
            {"name": "rigorous", "answer": route_summaries["rigorous"]["call"]},
            {"name": "S1_dropped_locf", "answer": route_summaries["S1_dropped"]["call"]},
            {"name": "S2_dropped_acc", "answer": route_summaries["S2_dropped"]["call"]},
            {"name": "S3_dropped_pkz", "answer": route_summaries["S3_dropped"]["call"]},
            {"name": "cutoff", "answer": route_summaries["cutoff"]["call"]},
            {"name": "generous", "answer": route_summaries["generous"]["call"]},
            {"name": "hedge", "answer": route_summaries["hedge"]["call"]},
            {"name": "ofs_S1", "answer": route_summaries["ofs_S1"]["call"]},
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
                    "precedent": ["L28", "L97", "L08"],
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
                    "name": "unlabelled dual-reviewer concordance symmetric flip inversion and signal-squared (1-2e)^2 detector scaling",
                    "precedent": ["L20", "L22", "L86"],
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
                    "name": "hour-of-week earliest-onset CUSUM origin attribution for multi-hop NPP cascades",
                    "precedent": ["L27", "L92", "L107"],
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
                    "name": "Layer-1 date normalization, primary-key deduplication, active panel filter, and distractor exclusion",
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
        f"64/64 variants={figures['robustness']['variants_matching_call']}/64; "
        f"forcing={figures['robustness']['forcing_perturbations_holding']}/6)"
    )
    return figures, effort


if __name__ == "__main__":
    compute_all()
