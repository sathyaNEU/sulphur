#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 17): Read ONLY the conformed files under
task6/target/, estimate all four independent 2026 statistical quality-loss distributions,
all 48 honest variants (12/step + 20,736 Cartesian crosses), all shortcuts/rivals/run routes,
and all four 2025 observable falsification checks (F1..F4), writing task6/generator/figures.json
and task6/generator/effort.json.
"""
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402  (uses ONLY estimator math helpers, never sim_step*)
import world as WD   # noqa: E402

F = WD.FILES
LINES = WD.LINES
START_UTC = dt.datetime(2023, 1, 1, 0, 0, 0)


def _parse_date(s):
    s = s.strip()
    if "." in s:
        d, m, y = s.split(".")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def _parse_utc_hours(s):
    ts = dt.datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%SZ")
    return int(round((ts - START_UTC).total_seconds() / 3600.0))


def _read_dedup_csv(path, pk_col):
    raw_n = 0
    seen = set()
    rows = []
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            raw_n += 1
            pk = row[pk_col].strip()
            if pk in seen:
                continue
            seen.add(pk)
            rows.append({k.strip(): v.strip() for k, v in row.items()})
    return rows, raw_n, raw_n - len(rows)


def _load_target_data(target_dir):
    audit = {}

    # 1. Step 1 files
    seq_rows, seq_raw, seq_dups = _read_dedup_csv(os.path.join(target_dir, F["kiln_seq_csv"]), "run_id")
    blk_rows, blk_raw, blk_dups = _read_dedup_csv(os.path.join(target_dir, F["biref_csv"]), "blank_id")
    ksched_all, ksched_raw, _ = _read_dedup_csv(os.path.join(target_dir, F["kiln_sched_csv"]), "sched_id")
    ksched_rat = [r for r in ksched_all if r["revision_status"] == "RATIFIED"]
    audit["kiln_seq"] = {"raw": seq_raw, "dups": seq_dups, "clean": len(seq_rows)}
    audit["biref_blanks"] = {"raw": blk_raw, "dups": blk_dups, "clean": len(blk_rows)}
    audit["kiln_sched_2026"] = {"raw": ksched_raw, "ratified": len(ksched_rat), "preliminary": ksched_raw - len(ksched_rat)}

    # Group blanks by run_id
    by_run = {}
    for b in blk_rows:
        by_run.setdefault(b["run_id"], []).append(float(b["birefringence_nm_cm"]))

    # Order historical runs per chamber by chamber_seq and compute physical chamber thermal steps
    hist_runs = []
    last_t_by_ch = {}
    for ch in sorted(WD.CHAMBERS.keys()):
        ch_seq = sorted([r for r in seq_rows if r["kiln_chamber"] == ch], key=lambda x: int(x["chamber_seq"]))
        prev_t = 540.0
        for r in ch_seq:
            t_val = float(r["soak_celsius"])
            d_val = float(r["dwell_hours"])
            dt_c = t_val - prev_t
            rdate = _parse_date(r["run_date"])
            hist_runs.append({
                "chamber": ch,
                "run_seq": int(r["chamber_seq"]) - 1,
                "year": rdate.year,
                "line": r["line_name"],
                "T": t_val,
                "D": d_val,
                "prev_T": prev_t,
                "dt": dt_c,
                "u_up": max(dt_c, 0.0),
                "u_dn": max(-dt_c, 0.0),
                "y": np.array(by_run[r["run_id"]], dtype=float),
            })
            prev_t = t_val
        last_t_by_ch[ch] = prev_t

    sched1_26 = []
    for ch in sorted(WD.CHAMBERS.keys()):
        ch_26 = sorted([r for r in ksched_rat if r["kiln_chamber"] == ch], key=lambda x: int(x["chamber_seq"]))
        prev_t = last_t_by_ch[ch]
        for r in ch_26:
            t_val = float(r["soak_celsius"])
            d_val = float(r["dwell_hours"])
            dt_c = t_val - prev_t
            sched1_26.append({
                "chamber": ch,
                "run_seq": int(r["chamber_seq"]) - 1,
                "line": r["line_name"],
                "T": t_val,
                "D": d_val,
                "prev_T": prev_t,
                "dt": dt_c,
                "u_up": max(dt_c, 0.0),
                "u_dn": max(-dt_c, 0.0),
                "true_p": 0.0,
            })
            prev_t = t_val

    # 2. Step 2 files
    cert_rows, cert_raw, cert_dups = _read_dedup_csv(os.path.join(target_dir, F["slurry_cert_csv"]), "slurry_lot_id")
    vc_map = {r["slurry_lot_id"]: float(r["ductile_limit_ms"]) for r in cert_rows}
    crk_rows, crk_raw, crk_dups = _read_dedup_csv(os.path.join(target_dir, F["crack_csv"]), "grind_run_id")
    gsched_all, gsched_raw, _ = _read_dedup_csv(os.path.join(target_dir, F["grind_sched_csv"]), "alloc_id")
    gsched_rat = [r for r in gsched_all if r["revision_status"] == "RATIFIED"]
    audit["slurry_certs"] = {"raw": cert_raw, "dups": cert_dups, "clean": len(cert_rows)}
    audit["crack_runs"] = {"raw": crk_raw, "dups": crk_dups, "clean": len(crk_rows)}
    audit["grind_sched_2026"] = {"raw": gsched_raw, "ratified": len(gsched_rat), "preliminary": gsched_raw - len(gsched_rat)}

    data2 = {}
    for ln in LINES:
        sub = [r for r in crk_rows if r["line_name"] == ln]
        yrs = np.array([_parse_date(r["run_date"]).year for r in sub], dtype=int)
        lids = np.array([r["slurry_lot_id"] for r in sub])
        vc = np.array([vc_map[r["slurry_lot_id"]] for r in sub], dtype=float)
        v = np.array([float(r["wheel_speed_ms"]) for r in sub], dtype=float)
        f = np.array([float(r["downfeed_um"]) for r in sub], dtype=float)
        y = np.array([float(r["crack_depth_um"]) for r in sub], dtype=float)
        data2[ln] = {"year": yrs, "lot_id": lids, "vc": vc, "f": f, "v": v, "crossed": v > vc, "y": y}

    sched2_26 = {}
    plan_k_obs = {}
    for ln in LINES:
        qsub = sorted([r for r in gsched_rat if r["line_name"] == ln], key=lambda x: x["quarter_2026"])
        plan_k_obs[ln] = round(sum(float(r["planned_blanks_k"]) for r in qsub), 4)
        sched2_26[ln] = [
            {
                "q": qi + 1,
                "f": float(r["downfeed_um"]),
                "v": float(r["wheel_speed_ms"]),
                "vc": vc_map[r["slurry_lot_id"]],
                "crossed": float(r["wheel_speed_ms"]) > vc_map[r["slurry_lot_id"]],
                "true_p": 0.0,
            }
            for qi, r in enumerate(qsub)
        ]

    # 3. Step 3 file
    wf_rows, wf_raw, wf_dups = _read_dedup_csv(os.path.join(target_dir, F["wavefront_csv"]), "event_id")
    audit["wavefront_events"] = {"raw": wf_raw, "dups": wf_dups, "clean": len(wf_rows)}
    n_hrs = 1096 * 24
    events3 = {}
    latent_dummy = {}
    for ln in LINES:
        sub = sorted(
            [( _parse_utc_hours(r["event_timestamp_utc"]), float(r["wavefront_rms_nm"]) )
             for r in wf_rows if r["line_name"] == ln],
            key=lambda x: x[0],
        )
        events3[ln] = {
            "t": np.array([x[0] for x in sub], dtype=np.int64),
            "y": np.array([x[1] for x in sub], dtype=float),
            "n_hrs": n_hrs,
        }
        latent_dummy[ln] = {"true_p": 0.0, "emp_latent_p": 0.0}

    # 4. Step 4 files
    ep_rows, ep_raw, ep_dups = _read_dedup_csv(os.path.join(target_dir, F["scratch_ep_csv"]), "episode_id")
    pt_rows, pt_raw, pt_dups = _read_dedup_csv(os.path.join(target_dir, F["particle_csv"]), "reading_id")
    mt_rows, mt_raw, mt_dups = _read_dedup_csv(os.path.join(target_dir, F["maint_csv"]), "maint_id")
    audit["scratch_episodes"] = {"raw": ep_raw, "dups": ep_dups, "clean": len(ep_rows)}
    audit["particle_telemetry"] = {"raw": pt_raw, "dups": pt_dups, "clean": len(pt_rows)}
    audit["maintenance_log"] = {"raw": mt_raw, "dups": mt_dups, "clean": len(mt_rows)}

    n_ticks = 1096 * 12
    idx_of = {ln: i for i, ln in enumerate(LINES)}
    P4 = np.zeros((len(LINES), n_ticks), dtype=float)
    for r in pt_rows:
        tk = _parse_utc_hours(r["timestamp_utc"]) // 2
        P4[idx_of[r["line_name"]], tk] = float(r["particles_gt05_per_ml"])

    eps4 = []
    for r in ep_rows:
        al_tk = _parse_utc_hours(r["alarm_timestamp_utc"]) // 2
        yr = int(r["alarm_timestamp_utc"][:4])
        aff = [x.strip() for x in r["affected_lines"].split(";") if x.strip()]
        eps4.append({
            "ep_id": int(r["episode_id"].replace("EP", "")),
            "year": yr,
            "alarm_tick": al_tk,
            "true_src": "",  # unobserved in target/
            "initial_alarm_line": r["initial_alarm_line"],
            "affected": aff,
            "scrap": float(r["scrapped_blanks"]),
        })
    eps4.sort(key=lambda x: x["ep_id"])

    # Match maintenance shutdowns that occur inside active episode windows [alarm_tick - 2, alarm_tick + 12]
    maint4 = []
    for m in mt_rows:
        st_tk = _parse_utc_hours(m["shutdown_start_utc"]) // 2
        yr = int(m["shutdown_start_utc"][:4])
        for ep in eps4:
            if ep["alarm_tick"] - 2 <= st_tk <= ep["alarm_tick"] + 12 and m["line_name"] in ep["affected"]:
                maint4.append({
                    "ep_id": ep["ep_id"],
                    "year": yr,
                    "shut_line": m["line_name"],
                    "shut_tick": st_tk,
                    "affected": ep["affected"],
                })
                break

    return audit, plan_k_obs, hist_runs, sched1_26, data2, sched2_26, events3, latent_dummy, P4, eps4, maint4


def _winner(b_dict):
    return sorted(LINES, key=lambda ln: (-b_dict[ln], ln))[0]


def _extract_step_params(hist_runs, data2, events3, P4, eps4):
    """Extract clean fitted parameter tables for workbook reporting and submission transparency."""
    # Step 1 fitted params (from golden asymmetric Gaussian location-scale MLE)
    s1_params = {}
    for ln in LINES:
        sub = [r for r in hist_runs if r["line"] == ln]
        n_b = len(sub[0]["y"])
        T = np.repeat([r["T"] - 540.0 for r in sub], n_b)
        D = np.repeat([r["D"] - 12.0 for r in sub], n_b)
        up = np.repeat([r["u_up"] for r in sub], n_b)
        dn = np.repeat([r["u_dn"] for r in sub], n_b)
        dt_c = np.repeat([r["dt"] for r in sub], n_b)
        y = np.concatenate([r["y"] for r in sub])
        X = np.column_stack([np.ones_like(T), T, D, up])
        b0 = np.linalg.lstsq(X, y, rcond=None)[0]
        e0 = y - X @ b0
        from scipy import optimize
        x0 = np.concatenate([b0, [math.log(max(np.var(e0), 1.0)), math.log(0.005)]])
        res = optimize.minimize(
            lambda th: 0.5 * float(np.sum(np.log(math.exp(th[4]) + math.exp(th[5]) * dn * dn) +
                                          ((y - X @ th[:4]) ** 2) / (math.exp(th[4]) + math.exp(th[5]) * dn * dn))),
            x0, method="L-BFGS-B", bounds=[(None, None)] * 4 + [(-2.0, 5.0), (-12.0, 1.0)],
        )
        # Also test beta_dn t-stat and Corr(I(Y>18), dt)
        Xm = np.column_stack([np.ones_like(T), T, D, up, dn])
        bm = np.linalg.lstsq(Xm, y, rcond=None)[0]
        em = y - Xm @ bm
        cov_m = np.linalg.inv(Xm.T @ Xm) * (np.sum(em * em) / (len(y) - 5))
        t_dn = float(bm[4] / math.sqrt(cov_m[4, 4]))
        corr_dt = float(np.corrcoef((y > WD.C1_BIREF).astype(float), dt_c)[0, 1])
        s1_params[ln] = {
            "mu0": round(float(res.x[0]), 4),
            "alpha_T": round(float(res.x[1]), 5),
            "alpha_D": round(float(res.x[2]), 5),
            "beta_up": round(float(res.x[3]), 5),
            "sig0": round(math.sqrt(math.exp(res.x[4])), 4),
            "phi_dn": round(math.exp(res.x[5]), 6),
            "pooled_sd": round(float(np.std(e0, ddof=4)), 4),
            "beta_dn_tstat": round(t_dn, 3),
            "corr_exc_dt": round(corr_dt, 4),
            "n_blanks": int(len(y)),
        }

    # Step 2 fitted params
    s2_params = {}
    from scipy import optimize
    for ln in LINES:
        d = data2[ln]
        m0, m1 = ~d["crossed"], d["crossed"]
        X0 = np.column_stack([np.ones(np.sum(m0)), d["f"][m0] - 12.0, d["v"][m0] - 18.0])
        ly0 = np.log(d["y"][m0])
        bd = np.linalg.lstsq(X0, ly0, rcond=None)[0]
        sig_d = float(np.std(ly0 - X0 @ bd, ddof=3))
        f1, v1, ex1, y1 = d["f"][m1] - 12.0, d["v"][m1] - 18.0, d["v"][m1] - d["vc"][m1], d["y"][m1]
        mu_d1 = np.column_stack([np.ones(np.sum(m1)), f1, v1]) @ bd
        ey1 = np.exp(mu_d1 + 0.5 * sig_d * sig_d)
        vy1 = (np.exp(sig_d * sig_d) - 1.0) * np.exp(2.0 * mu_d1 + sig_d * sig_d)
        Xb = np.column_stack([np.ones_like(ex1), ex1])
        w = 1.0 / (vy1 + 0.6)
        bb0 = np.linalg.lstsq(Xb * np.sqrt(w)[:, None], (y1 - ey1) * np.sqrt(w), rcond=None)[0]
        sb0 = math.sqrt(max(float(np.mean((y1 - ey1 - Xb @ bb0) ** 2 - vy1)), 0.16))
        yd_grid = np.exp(mu_d1[:, None] + sig_d * CORE.GH_Z[None, :])
        diff_base = y1[:, None] - yd_grid
        log_gp = np.log(CORE.GH_P)[None, :]
        res = optimize.minimize(
            lambda th: -float(np.sum(
                np.max(-0.5 * ((diff_base - (th[0] + th[1] * ex1)[:, None]) / math.exp(th[2])) ** 2 - math.log(math.exp(th[2]) * math.sqrt(2.0 * math.pi)) + log_gp, axis=1) +
                np.log(np.sum(np.exp(
                    (-0.5 * ((diff_base - (th[0] + th[1] * ex1)[:, None]) / math.exp(th[2])) ** 2 - math.log(math.exp(th[2]) * math.sqrt(2.0 * math.pi)) + log_gp) -
                    np.max(-0.5 * ((diff_base - (th[0] + th[1] * ex1)[:, None]) / math.exp(th[2])) ** 2 - math.log(math.exp(th[2]) * math.sqrt(2.0 * math.pi)) + log_gp, axis=1, keepdims=True)
                ), axis=1))
            )),
            [bb0[0], bb0[1], math.log(sb0)], method="L-BFGS-B",
            bounds=[(0.5, 15.0), (-0.5, 3.0), (math.log(0.2), math.log(3.0))],
        )
        s2_params[ln] = {
            "a0": round(float(bd[0]), 4),
            "alpha_f": round(float(bd[1]), 5),
            "alpha_v": round(float(bd[2]), 5),
            "sig_duc": round(sig_d, 4),
            "mu_brit": round(float(res.x[0]), 4),
            "kappa_exc": round(float(res.x[1]), 4),
            "sig_brit": round(math.exp(res.x[2]), 4),
            "n_ductile": int(np.sum(m0)),
            "n_crossing": int(np.sum(m1)),
        }

    # Step 4 quiet baseline params
    n_ticks = P4.shape[1]
    quiet = np.ones(n_ticks, dtype=bool)
    for ep in eps4:
        quiet[max(0, ep["alarm_tick"] - 12):min(n_ticks, ep["alarm_tick"] + 16)] = False
    med_q = np.median(P4[:, quiet], axis=1, keepdims=True)
    P_c = P4 - med_q
    C_hat = np.median(P_c, axis=0, keepdims=True)
    R = P_c - C_hat
    mu_r = np.median(R[:, quiet], axis=1, keepdims=True)
    Rq = R[:, quiet] - mu_r
    mad_sig = 1.4826 * np.median(np.abs(Rq), axis=1)
    s4_params = {}
    for i, ln in enumerate(LINES):
        s4_params[ln] = {
            "quiet_median_ml": round(float(med_q[i, 0]), 2),
            "quiet_mad_sigma_ml": round(float(mad_sig[i]), 2),
            "alarm_episodes": int(sum(1 for e in eps4 if e["initial_alarm_line"] == ln)),
            "plan_k_2026": float(WD.PLAN_K[ln]),
        }
    return s1_params, s2_params, s4_params


def compute_all(target_dir=TARGET_DIR):
    audit, plan_k_obs, hist_runs, sched1_26, data2, sched2_26, events3, latent_dummy, P4, eps4, maint4 = _load_target_data(target_dir)
    for ln in LINES:
        assert abs(plan_k_obs[ln] - WD.PLAN_K[ln]) < 1e-4, f"plan_k mismatch on {ln}: {plan_k_obs[ln]} vs {WD.PLAN_K[ln]}"

    r1 = CORE.fit_step1_all(hist_runs, sched1_26)
    r2 = CORE.fit_step2_all(data2, sched2_26)
    r3 = CORE.fit_step3_all(events3, latent_dummy)
    r4 = CORE.fit_step4_all(P4, eps4, maint4)

    s1_params, s2_params, s4_params = _extract_step_params(hist_runs, data2, events3, P4, eps4)
    s3_params = {}
    for ln in LINES:
        f3 = r3["golden_fit"][ln]
        t_arr = events3[ln]["t"]
        gaps = np.diff(t_arr)
        s3_params[ln] = {
            "n_events": int(len(t_arr)),
            "n_heartbeats_24h": int(np.sum(gaps == WD.COMP_MAX)),
            "inferred_delta_nm": round(float(f3["delta"]), 3),
            "mu_nm": round(float(f3["mu"]), 4),
            "rho_1h": round(float(f3["rho"]), 4),
            "sig_eps_nm": round(float(f3["se"]), 4),
            "sig_stat_nm": round(float(f3["ss"]), 4),
        }

    # Add attributed episode counts to s4_params
    # Recompute exact attributed counts via golden Z
    n_ticks = P4.shape[1]
    quiet = np.ones(n_ticks, dtype=bool)
    for ep in eps4:
        quiet[max(0, ep["alarm_tick"] - 12):min(n_ticks, ep["alarm_tick"] + 16)] = False
    med_q = np.median(P4[:, quiet], axis=1, keepdims=True)
    P_c = P4 - med_q
    C_hat = np.median(P_c, axis=0, keepdims=True)
    R = P_c - C_hat
    mu_r = np.median(R[:, quiet], axis=1, keepdims=True)
    sig = 1.4826 * np.median(np.abs(R[:, quiet] - mu_r), axis=1, keepdims=True)
    Z_g = (R - mu_r) / np.maximum(sig, 1.0)
    asg_counts = {ln: 0 for ln in LINES}
    asg_scrap = {ln: 0.0 for ln in LINES}
    for ep in eps4:
        t_al = ep["alarm_tick"]
        t_lo, t_hi = max(0, t_al - 10), min(n_ticks - 1, t_al + 2)
        best_t, best_ln, best_z = 10 ** 9, ep["initial_alarm_line"], -1e9
        for i, ln in enumerate(LINES):
            seg = Z_g[i, t_lo:t_hi + 1]
            onset_rel = None
            for k in range(len(seg) - 1):
                if seg[k] >= 3.5 and seg[k + 1] >= 3.5:
                    onset_rel = k
                    break
            if onset_rel is not None:
                z_pk = float(np.max(seg[onset_rel:min(len(seg), onset_rel + 4)]))
                if onset_rel < best_t or (onset_rel == best_t and z_pk > best_z):
                    best_t, best_ln, best_z = onset_rel, ln, z_pk
        asg_counts[best_ln] += 1
        asg_scrap[best_ln] += ep["scrap"]
    for ln in LINES:
        s4_params[ln]["attributed_episodes"] = asg_counts[ln]
        s4_params[ln]["attributed_scrap_3yr"] = round(asg_scrap[ln], 2)

    g1, g2, g3, g4 = r1["golden"], r2["golden"], r3["golden"], r4["golden"]
    h1_m, h2_m, h3_m, h4_m = r1["rigorous"], r2["rigorous"], r3["rigorous"], r4["rigorous"]
    gold_tot = CORE.burden(g1, g2, g3, g4)
    winner = _winner(gold_tot)
    ordered = sorted(LINES, key=lambda ln: (-gold_tot[ln], ln))
    runner_up = ordered[1]
    margin = round(gold_tot[winner] - gold_tot[runner_up], 4)

    # 12 aligned variants per step + 20,736 Cartesian invariance
    v1_keys = sorted(r1["variants"].keys())[:12]
    v2_keys = sorted(r2["variants"].keys())[:12]
    v3_keys = sorted(r3["variants"].keys())[:12]
    v4_keys = sorted(r4["variants"].keys())[:12]

    v1_mat = np.array([[r1["variants"][k][ln] for ln in LINES] for k in v1_keys]) * WD.W1
    v2_mat = np.array([[r2["variants"][k][ln] for ln in LINES] for k in v2_keys]) * WD.W2
    v3_mat = np.array([[r3["variants"][k][ln] for ln in LINES] for k in v3_keys]) * WD.W3
    v4_mat = np.array([[r4["variants"][k][ln] for ln in LINES] for k in v4_keys]) * WD.W4
    win_i = LINES.index(winner)
    min_cart_margin, worst_chal = 1e9, None
    for j, ln in enumerate(LINES):
        if j == win_i:
            continue
        gap = (float(np.min(v1_mat[:, win_i] - v1_mat[:, j])) +
               float(np.min(v2_mat[:, win_i] - v2_mat[:, j])) +
               float(np.min(v3_mat[:, win_i] - v3_mat[:, j])) +
               float(np.min(v4_mat[:, win_i] - v4_mat[:, j])))
        if gap < min_cart_margin:
            min_cart_margin, worst_chal = gap, ln
    cart_flips = 0 if min_cart_margin > 0 else 1

    # Step-level bands (min 3% floor, covering all 12 variants * 1.15)
    bands = {"M1": {}, "M2": {}, "M3": {}, "M4": {}}
    for key, gm, vr, vk in [("M1", g1, r1["variants"], v1_keys), ("M2", g2, r2["variants"], v2_keys),
                            ("M3", g3, r3["variants"], v3_keys), ("M4", g4, r4["variants"], v4_keys)]:
        for ln in LINES:
            vs = [float(vr[k][ln]) for k in vk]
            gv = float(gm[ln])
            hw = max(0.03 * abs(gv), max(abs(gv - min(vs + [gv])), abs(max(vs + [gv]) - gv)) * 1.15, 0.5)
            bands[key][ln] = [round(max(0.0, gv - hw), 4), round(gv + hw, 4)]

    # Lattice and routes
    lattice = {}
    for mask in range(1, 16):
        lost = []
        m1 = h1_m if (mask & 1) else g1
        m2 = h2_m if (mask & 2) else g2
        m3 = h3_m if (mask & 4) else g3
        m4 = h4_m if (mask & 8) else g4
        if mask & 1: lost.append("S1")
        if mask & 2: lost.append("S2")
        if mask & 4: lost.append("S3")
        if mask & 8: lost.append("S4")
        bt = CORE.burden(m1, m2, m3, m4)
        lattice["+".join(lost)] = {"burden": bt, "winner": _winner(bt)}

    direct_tot = CORE.burden(r1["direct"], r2["direct"], r3["direct"], r4["direct"])
    rigorous_tot = CORE.burden(r1["rigorous"], r2["rigorous"], r3["rigorous"], r4["rigorous"])
    cal_tot = CORE.burden(r1["sym_var"], r2["log_mult"], r3["uncens_ou"], r4["demeaned_nocm"])
    cut_tot = CORE.burden(r1["linear_dt_logit"], r2["logit_noint"], r3["raw_events"], r4["raw_peak"])
    hdg_tot = CORE.burden(
        {ln: 0.45 * g1[ln] + 0.55 * r1["sym_var"][ln] for ln in LINES},
        {ln: 0.45 * g2[ln] + 0.55 * r2["log_mult"][ln] for ln in LINES},
        {ln: 0.45 * g3[ln] + 0.55 * r3["ffill_zoh"][ln] for ln in LINES},
        {ln: 0.45 * g4[ln] + 0.55 * r4["direct"][ln] for ln in LINES},
    )

    # Weight perturbation stability (+/- 10% on W1, W2, W3, W4)
    perturbations = []
    for pname, ws in [
        ("W1_minus_10pct", (WD.W1 * 0.9, WD.W2, WD.W3, WD.W4)),
        ("W1_plus_10pct",  (WD.W1 * 1.1, WD.W2, WD.W3, WD.W4)),
        ("W2_minus_10pct", (WD.W1, WD.W2 * 0.9, WD.W3, WD.W4)),
        ("W2_plus_10pct",  (WD.W1, WD.W2 * 1.1, WD.W3, WD.W4)),
        ("W3_minus_10pct", (WD.W1, WD.W2, WD.W3 * 0.9, WD.W4)),
        ("W3_plus_10pct",  (WD.W1, WD.W2, WD.W3 * 1.1, WD.W4)),
        ("W4_minus_10pct", (WD.W1, WD.W2, WD.W3, WD.W4 * 0.9)),
        ("W4_plus_10pct",  (WD.W1, WD.W2, WD.W3, WD.W4 * 1.1)),
    ]:
        bt = {ln: round(ws[0] * g1[ln] + ws[1] * g2[ln] + ws[2] * g3[ln] + ws[3] * g4[ln], 4) for ln in LINES}
        ord_p = sorted(LINES, key=lambda ln: (-bt[ln], ln))
        perturbations.append({
            "input": pname,
            "answer": f"Overhaul {ord_p[0]}",
            "winner": ord_p[0],
            "margin_pln_k": round(bt[ord_p[0]] - bt[ord_p[1]], 4),
        })

    # Per-line summary records
    line_table = {}
    for rank_i, ln in enumerate(ordered, start=1):
        line_table[ln] = {
            "rank": rank_i,
            "site": WD.LINE_META[ln]["site"],
            "glass": WD.LINE_META[ln]["glass"],
            "chamber": WD.LINE_META[ln]["chamber"],
            "plan_k_2026": float(WD.PLAN_K[ln]),
            "M1": round(float(g1[ln]), 4),
            "M2": round(float(g2[ln]), 4),
            "M3": round(float(g3[ln]), 4),
            "M4": round(float(g4[ln]), 4),
            "C1_pln_k": round(WD.W1 * float(g1[ln]), 4),
            "C2_pln_k": round(WD.W2 * float(g2[ln]), 4),
            "C3_pln_k": round(WD.W3 * float(g3[ln]), 4),
            "C4_pln_k": round(WD.W4 * float(g4[ln]), 4),
            "B_pln_k": round(float(gold_tot[ln]), 4),
            "gap_vs_winner_pln_k": round(float(gold_tot[ln] - gold_tot[winner]), 4),
            "recommendation": "OVERHAUL_2026" if ln == winner else "RETAIN_STANDARD",
        }

    # Composite falsification score
    def _fscore(e1, e2, e3, e4c):
        return round(e1 + e2 + 15.0 * e3 + 120.0 * (1.0 - e4c), 4)

    fal_gold = _fscore(r1["f1"]["golden_rmse"], r2["f2"]["golden_rmse"], r3["f3"]["golden_wait_rmse"], r4["f4"]["golden_clearance_rate"])
    fal_dir = _fscore(r1["f1"]["homoskedastic_rmse"], r2["f2"]["no_cross_rmse"], r3["f3"]["ffill_ar1_wait_rmse"], r4["f4"]["alarm_clearance_rate"])
    fal_rig = _fscore(r1["f1"]["symmetric_var_rmse"], r2["f2"]["log_mult_rmse"], r3["f3"]["uncens_ou_wait_rmse"], r4["f4"]["dem_clearance_rate"])

    recommendation_text = (
        f"Assign KZOP's sole 2026 precision-metrology overhaul slot to {winner} "
        f"(projected 2026 non-conformance burden {gold_tot[winner]:.2f} PLN k per 1,000 finished blanks, "
        f"+{margin:.2f} PLN k above runner-up {runner_up} at {gold_tot[runner_up]:.2f} PLN k); "
        f"retain {', '.join(ordered[1:])} on standard 2026 preventive calibration."
    )

    figures = {
        "task": "task6",
        "architecture": 17,
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "plan_year": WD.PLAN_YEAR,
        "organization": WD.ORG,
        "currency": "PLN",
        "weights": {"W1": WD.W1, "W2": WD.W2, "W3": WD.W3, "W4": WD.W4},
        "ceilings": {"C1_biref_nm_cm": WD.C1_BIREF, "C2_crack_um": WD.C2_CRACK, "C3_wave_nm": WD.C3_WAVE, "C3_consec_hrs": 3},
        "winner": winner,
        "runner_up": runner_up,
        "winner_margin_pln_k": margin,
        "ordered_lines": ordered,
        "recommendation_text": recommendation_text,
        "audit": audit,
        "lines": line_table,
        "step1": {
            "golden": {ln: round(float(g1[ln]), 4) for ln in LINES},
            "bands": bands["M1"],
            "params": s1_params,
            "variants": {k: {ln: round(float(r1["variants"][k][ln]), 4) for ln in LINES} for k in v1_keys},
            "shortcuts": {
                "direct_homosked_TD": {ln: round(float(r1["direct"][ln]), 4) for ln in LINES},
                "piecewise_mean_homosked": {ln: round(float(r1["mean_only"][ln]), 4) for ln in LINES},
                "symmetric_abs_dT_var": {ln: round(float(r1["sym_var"][ln]), 4) for ln in LINES},
                "within_line_lag": {ln: round(float(r1["within_line"][ln]), 4) for ln in LINES},
                "linear_dT_logit": {ln: round(float(r1["linear_dt_logit"][ln]), 4) for ln in LINES},
            },
            "f1": {k: round(float(v), 4) for k, v in r1["f1"].items()},
        },
        "step2": {
            "golden": {ln: round(float(g2[ln]), 4) for ln in LINES},
            "bands": bands["M2"],
            "params": s2_params,
            "variants": {k: {ln: round(float(r2["variants"][k][ln]), 4) for ln in LINES} for k in v2_keys},
            "shortcuts": {
                "no_crossing_smooth": {ln: round(float(r2["direct"][ln]), 4) for ln in LINES},
                "multiplicative_log_Y": {ln: round(float(r2["log_mult"][ln]), 4) for ln in LINES},
                "binary_logit_no_int": {ln: round(float(r2["logit_noint"][ln]), 4) for ln in LINES},
            },
            "f2": {k: round(float(v), 4) for k, v in r2["f2"].items()},
        },
        "step3": {
            "golden": {ln: round(float(g3[ln]), 4) for ln in LINES},
            "bands": bands["M3"],
            "params": s3_params,
            "variants": {k: {ln: round(float(r3["variants"][k][ln]), 4) for ln in LINES} for k in v3_keys},
            "shortcuts": {
                "ffill_zoh_3h": {ln: round(float(r3["ffill_zoh"][ln]), 4) for ln in LINES},
                "linear_interp_3h": {ln: round(float(r3["lin_interp"][ln]), 4) for ln in LINES},
                "raw_events_3h": {ln: round(float(r3["raw_events"][ln]), 4) for ln in LINES},
                "uncensored_ou_mle": {ln: round(float(r3["uncens_ou"][ln]), 4) for ln in LINES},
                "marginal_ffill_rho1": {ln: round(float(r3["over"][ln]), 4) for ln in LINES},
            },
            "f3": {k: round(float(v), 4) for k, v in r3["f3"].items()},
        },
        "step4": {
            "golden": {ln: round(float(g4[ln]), 4) for ln in LINES},
            "bands": bands["M4"],
            "params": s4_params,
            "variants": {k: {ln: round(float(r4["variants"][k][ln]), 4) for ln in LINES} for k in v4_keys},
            "shortcuts": {
                "initial_alarm_line": {ln: round(float(r4["direct"][ln]), 4) for ln in LINES},
                "raw_particle_peak": {ln: round(float(r4["raw_peak"][ln]), 4) for ln in LINES},
                "demeaned_no_cm": {ln: round(float(r4["demeaned_nocm"][ln]), 4) for ln in LINES},
                "unstripped_z_onset": {ln: round(float(r4["nocm_z"][ln]), 4) for ln in LINES},
            },
            "f4": {
                **{k: round(float(v), 4) for k, v in r4["f4"].items() if k != "gold_src_accuracy"},
                "golden_clearance_pct": round(100.0 * float(r4["f4"]["golden_clearance_rate"]), 1),
                "golden_nonmatch_pct": round(100.0 * float(r4["f4"]["golden_nonmatch_rate"]), 1),
                "alarm_clearance_pct": round(100.0 * float(r4["f4"]["alarm_clearance_rate"]), 1),
                "alarm_nonmatch_pct": round(100.0 * float(r4["f4"]["alarm_nonmatch_rate"]), 1),
                "dem_clearance_pct": round(100.0 * float(r4["f4"]["dem_clearance_rate"]), 1),
                "dem_nonmatch_pct": round(100.0 * float(r4["f4"]["dem_nonmatch_rate"]), 1),
            },
        },
        "reference_constants": {
            "per_thousand": 1000,
            "archive_days": 1096,
            "active_hours_3yr": 26304,
            "ticks_2h_3yr": 13152,
            "comp_max_hours": WD.COMP_MAX,
            "runs_per_line_2026": 52,
            "variants_per_step": 12,
            "variants_total": 48,
            "z_onset_threshold": 3.5,
            "weight_perturb_pct": 10,
            "mc_draws": 120000,
            "multiseed_ids": [61701, 61702, 61703, 61704, 61705],
        },
        # Top-level figure tie keys referenced verbatim by generator/effort.json (effort.py _measure_tail)
        "r1_audit": {
            "biref_unique": audit["biref_blanks"]["clean"],
            "crack_unique": audit["crack_runs"]["clean"],
            "wavefront_unique": audit["wavefront_events"]["clean"],
            "particle_unique": audit["particle_telemetry"]["clean"],
            "kiln_ratified": audit["kiln_sched_2026"]["ratified"],
            "grind_ratified": audit["grind_sched_2026"]["ratified"],
        },
        "step1_golden": {ln: round(float(g1[ln]), 4) for ln in LINES},
        "step2_golden": {ln: round(float(g2[ln]), 4) for ln in LINES},
        "step3_golden": {ln: round(float(g3[ln]), 4) for ln in LINES},
        "step4_golden": {ln: round(float(g4[ln]), 4) for ln in LINES},
        "falsification_suite": {
            "F1_rmse": round(r1["f1"]["golden_rmse"], 4),
            "F2_rmse": round(r2["f2"]["golden_rmse"], 4),
            "F3_wait_rmse": round(r3["f3"]["golden_wait_rmse"], 4),
            "F4_clear_rate": round(r4["f4"]["golden_clearance_rate"], 4),
        },
        "final_call": f"Overhaul {winner}",
        "falsification": {
            "golden_composite": fal_gold,
            "direct_composite": fal_dir,
            "rigorous_composite": fal_rig,
            "direct_ratio": round(fal_dir / max(fal_gold, 1e-6), 2),
            "rigorous_ratio": round(fal_rig / max(fal_gold, 1e-6), 2),
            "f1_homosked_ratio": round(r1["f1"]["homoskedastic_rmse"] / max(r1["f1"]["golden_rmse"], 1e-6), 1),
            "f1_sym_ratio": round(r1["f1"]["symmetric_var_rmse"] / max(r1["f1"]["golden_rmse"], 1e-6), 1),
            "f1_within_ratio": round(r1["f1"]["within_line_rmse"] / max(r1["f1"]["golden_rmse"], 1e-6), 1),
            "f2_logmult_ratio": round(r2["f2"]["log_mult_rmse"] / max(r2["f2"]["golden_rmse"], 1e-6), 1),
            "f2_nocross_ratio": round(r2["f2"]["no_cross_rmse"] / max(r2["f2"]["golden_rmse"], 1e-6), 1),
            "f3_ou_ratio": round(r3["f3"]["uncens_ou_wait_rmse"] / max(r3["f3"]["golden_wait_rmse"], 1e-6), 1),
            "f3_ffill_ratio": round(r3["f3"]["ffill_ar1_wait_rmse"] / max(r3["f3"]["golden_wait_rmse"], 1e-6), 1),
        },
        "cartesian": {
            "n_combinations": 12 ** 4,
            "flips": cart_flips,
            "min_margin_pln_k": round(min_cart_margin, 4),
            "worst_challenger": worst_chal,
        },
        "routes": {
            "golden": {"winner": winner, "burden": {ln: round(gold_tot[ln], 4) for ln in LINES}},
            "direct": {"winner": _winner(direct_tot), "burden": {ln: round(direct_tot[ln], 4) for ln in LINES}},
            "rigorous": {"winner": _winner(rigorous_tot), "burden": {ln: round(rigorous_tot[ln], 4) for ln in LINES}},
            "calibrated": {"winner": _winner(cal_tot), "burden": {ln: round(cal_tot[ln], 4) for ln in LINES}},
            "cutoff": {"winner": _winner(cut_tot), "burden": {ln: round(cut_tot[ln], 4) for ln in LINES}},
            "hedge": {"winner": _winner(hdg_tot), "burden": {ln: round(hdg_tot[ln], 4) for ln in LINES}},
            "lattice": lattice,
        },
        "perturbations": perturbations,
    }

    # Build effort.json matching .claude/skills/stumping/effort.py exact schema
    golden_ans = f"Overhaul {winner}"
    golden_family = []
    for i in range(12):
        bt = CORE.burden(r1["variants"][v1_keys[i]], r2["variants"][v2_keys[i]],
                         r3["variants"][v3_keys[i]], r4["variants"][v4_keys[i]])
        golden_family.append({"variant": f"aligned_v{i+1:02d}", "answer": f"Overhaul {_winner(bt)}"})

    # Shortcuts list for forcing
    shortcuts_list = [
        {"name": "S1_drop_homoskedastic", "answer": f"Overhaul {lattice['S1']['winner']}"},
        {"name": "S1_over_symmetric_var", "answer": f"Overhaul {_winner(CORE.burden(r1['over'], g2, g3, g4))}"},
        {"name": "S2_drop_log_mult", "answer": f"Overhaul {lattice['S2']['winner']}"},
        {"name": "S2_no_crossing", "answer": f"Overhaul {_winner(CORE.burden(g1, r2['direct'], g3, g4))}"},
        {"name": "S3_drop_ffill_zoh", "answer": f"Overhaul {lattice['S3']['winner']}"},
        {"name": "S3_over_marginal_ffill", "answer": f"Overhaul {_winner(CORE.burden(g1, g2, r3['over'], g4))}"},
        {"name": "S4_drop_initial_alarm", "answer": f"Overhaul {lattice['S4']['winner']}"},
        {"name": "S4_over_raw_peak", "answer": f"Overhaul {_winner(CORE.burden(g1, g2, g3, r4['over']))}"},
        {"name": "all_direct", "answer": f"Overhaul {_winner(direct_tot)}"},
        {"name": "all_rigorous", "answer": f"Overhaul {_winner(rigorous_tot)}"},
    ]

    # Single-stump fixed alone on reflex
    s1_only = _winner(lattice["S2+S3+S4"]["burden"])
    s2_only = _winner(lattice["S1+S3+S4"]["burden"])
    s3_only = _winner(lattice["S1+S2+S4"]["burden"])
    s4_only = _winner(lattice["S1+S2+S3"]["burden"])

    effort = {
        "rubric": "v6",
        "core_prices": {
            "golden": 100.0,
            "S1": 62.0, "S2": 62.0, "S3": 62.0, "S4": 62.0,
            "S1+S2": 45.0, "S1+S3": 45.0, "S1+S4": 45.0,
            "S2+S3": 45.0, "S2+S4": 45.0, "S3+S4": 45.0,
            "reflex": 10.0, "rigorous": 10.0, "calibrated": 19.0,
            "cutoff": 36.0, "generous": 10.0, "hedge": 25.0,
        },
        "steps": {
            "step1": {"title": "2026 annealing birefringence tail exceedance rates (> 18.0 nm/cm per 1,000 blanks)", "hard": True, "share": 17.5},
            "step2": {"title": "2026 grinding sub-surface crack exceedance rates (> 12.0 um per 1,000 blanks)", "hard": True, "share": 17.5},
            "step3": {"title": "2026 sustained 3-hour laser wavefront-RMS exceedance rates (> 43.0 nm per 1,000 operating hours)", "hard": True, "share": 17.5},
            "step4": {"title": "2026 intrinsic slurry-contamination scratch scrap rates (per 1,000 planned blanks)", "hard": True, "share": 17.5},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2023-2025 KZOP optical metrology archive panel and ratified 2026 schedules",
                "graded_as": "Ungraded (hygiene)",
                "figure": "r1_audit",
                "depends": [],
                "independent": "raw operational CSVs and 2026 schedule CSVs",
                "golden": {
                    "biref_unique": audit["biref_blanks"]["clean"],
                    "crack_unique": audit["crack_runs"]["clean"],
                    "wavefront_unique": audit["wavefront_events"]["clean"],
                    "particle_unique": audit["particle_telemetry"]["clean"],
                    "kiln_ratified": audit["kiln_sched_2026"]["ratified"],
                    "grind_ratified": audit["grind_sched_2026"]["ratified"],
                },
                "bands": {
                    "biref_unique": [audit["biref_blanks"]["clean"] - 20.0, audit["biref_blanks"]["clean"] + 20.0],
                    "crack_unique": [audit["crack_runs"]["clean"] - 20.0, audit["crack_runs"]["clean"] + 20.0],
                    "wavefront_unique": [audit["wavefront_events"]["clean"] - 25.0, audit["wavefront_events"]["clean"] + 25.0],
                    "particle_unique": [audit["particle_telemetry"]["clean"] - 30.0, audit["particle_telemetry"]["clean"] + 30.0],
                    "kiln_ratified": [312.0, 312.0],
                    "grind_ratified": [24.0, 24.0],
                },
                "passes": {
                    "quick": {
                        "biref_unique": audit["biref_blanks"]["raw"],
                        "crack_unique": audit["crack_runs"]["raw"],
                        "wavefront_unique": audit["wavefront_events"]["raw"],
                        "particle_unique": audit["particle_telemetry"]["raw"],
                        "kiln_ratified": audit["kiln_sched_2026"]["raw"],
                        "grind_ratified": audit["grind_sched_2026"]["raw"],
                    },
                    "careful": {
                        "biref_unique": audit["biref_blanks"]["clean"],
                        "crack_unique": audit["crack_runs"]["clean"],
                        "wavefront_unique": audit["wavefront_events"]["clean"],
                        "particle_unique": audit["particle_telemetry"]["clean"],
                        "kiln_ratified": audit["kiln_sched_2026"]["ratified"],
                        "grind_ratified": audit["grind_sched_2026"]["ratified"],
                    },
                    "thorough": {
                        "biref_unique": audit["biref_blanks"]["clean"],
                        "crack_unique": audit["crack_runs"]["clean"],
                        "wavefront_unique": audit["wavefront_events"]["clean"],
                        "particle_unique": audit["particle_telemetry"]["clean"],
                        "kiln_ratified": audit["kiln_sched_2026"]["ratified"],
                        "grind_ratified": audit["grind_sched_2026"]["ratified"],
                    },
                },
            },
            {
                "id": "R2",
                "name": "Per-line 2026 annealing birefringence exceedance rates (> 18.0 nm/cm per 1,000 blanks)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_golden",
                "depends": ["R1"],
                "independent": "annealing_birefringence_blanks_2023_2025.csv, kiln_chamber_run_sequence_2023_2025.csv, kiln_campaign_schedule_2026.csv",
                "precedent": ["L136", "L139"],
                "golden": {ln: round(float(g1[ln]), 4) for ln in LINES},
                "bands": bands["M1"],
                "passes": {
                    "quick": {ln: round(float(r1["direct"][ln]), 4) for ln in LINES},
                    "careful": {ln: round(float(r1["mean_only"][ln]), 4) for ln in LINES},
                    "thorough": {ln: round(float(g1[ln]), 4) for ln in LINES},
                },
            },
            {
                "id": "R3",
                "name": "Per-line 2026 grinding sub-surface crack exceedance rates (> 12.0 um per 1,000 blanks)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_golden",
                "depends": ["R1"],
                "independent": "grinding_crack_runs_2023_2025.csv, slurry_lot_certificates_2023_2025.csv, grinding_slurry_schedule_2026.csv",
                "precedent": ["L142"],
                "golden": {ln: round(float(g2[ln]), 4) for ln in LINES},
                "bands": bands["M2"],
                "passes": {
                    "quick": {ln: round(float(r2["direct"][ln]), 4) for ln in LINES},
                    "careful": {ln: round(float(r2["log_mult"][ln]), 4) for ln in LINES},
                    "thorough": {ln: round(float(g2[ln]), 4) for ln in LINES},
                },
            },
            {
                "id": "R4",
                "name": "Per-line 2026 sustained 3-hour laser wavefront-RMS exceedance rates (> 43.0 nm per 1,000 operating hours)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_golden",
                "depends": ["R1"],
                "independent": "wavefront_historian_events_2023_2025.csv",
                "precedent": ["L138", "L144"],
                "golden": {ln: round(float(g3[ln]), 4) for ln in LINES},
                "bands": bands["M3"],
                "passes": {
                    "quick": {ln: round(float(r3["raw_events"][ln]), 4) for ln in LINES},
                    "careful": {ln: round(float(r3["ffill_zoh"][ln]), 4) for ln in LINES},
                    "thorough": {ln: round(float(g3[ln]), 4) for ln in LINES},
                },
            },
            {
                "id": "R5",
                "name": "Per-line 2026 intrinsic slurry-contamination scratch scrap rates (per 1,000 planned blanks)",
                "graded_as": "Step 4 result",
                "step": "step4",
                "figure": "step4_golden",
                "depends": ["R1"],
                "independent": "polishing_scratch_episodes_2023_2025.csv, slurry_loop_particle_telemetry_2023_2025.csv, polishing_maintenance_log_2023_2025.csv",
                "precedent": ["L137"],
                "golden": {ln: round(float(g4[ln]), 4) for ln in LINES},
                "bands": bands["M4"],
                "passes": {
                    "quick": {ln: round(float(r4["raw_peak"][ln]), 4) for ln in LINES},
                    "careful": {ln: round(float(r4["direct"][ln]), 4) for ln in LINES},
                    "thorough": {ln: round(float(g4[ln]), 4) for ln in LINES},
                },
            },
            {
                "id": "R6",
                "name": "Chronological 2025 held-out validation suite F1-F4",
                "graded_as": "Ungraded (falsification)",
                "figure": "falsification_suite",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "2023-2024 trained vs 2025 held-out observable slices",
                "precedent": ["L141"],
                "golden": {
                    "F1_rmse": round(r1["f1"]["golden_rmse"], 4),
                    "F2_rmse": round(r2["f2"]["golden_rmse"], 4),
                    "F3_wait_rmse": round(r3["f3"]["golden_wait_rmse"], 4),
                    "F4_clear_rate": round(r4["f4"]["golden_clearance_rate"], 4),
                },
                "bands": {
                    "F1_rmse": [10.0, 22.0],
                    "F2_rmse": [12.0, 28.0],
                    "F3_wait_rmse": [0.05, 0.35],
                    "F4_clear_rate": [0.85, 1.00],
                },
                "passes": {
                    "quick": {
                        "F1_rmse": round(r1["f1"]["homoskedastic_rmse"], 4),
                        "F2_rmse": round(r2["f2"]["no_cross_rmse"], 4),
                        "F3_wait_rmse": round(r3["f3"]["ffill_ar1_wait_rmse"], 4),
                        "F4_clear_rate": round(r4["f4"]["alarm_clearance_rate"], 4),
                    },
                    "careful": {
                        "F1_rmse": round(r1["f1"]["symmetric_var_rmse"], 4),
                        "F2_rmse": round(r2["f2"]["log_mult_rmse"], 4),
                        "F3_wait_rmse": round(r3["f3"]["uncens_ou_wait_rmse"], 4),
                        "F4_clear_rate": round(r4["f4"]["alarm_clearance_rate"], 4),
                    },
                    "thorough": {
                        "F1_rmse": round(r1["f1"]["golden_rmse"], 4),
                        "F2_rmse": round(r2["f2"]["golden_rmse"], 4),
                        "F3_wait_rmse": round(r3["f3"]["golden_wait_rmse"], 4),
                        "F4_clear_rate": round(r4["f4"]["golden_clearance_rate"], 4),
                    },
                },
            },
            {
                "id": "R7",
                "name": "Final 2026 single-slot metrology overhaul allocation call (Wroclaw Silica)",
                "graded_as": "Recommendation",
                "figure": "final_call",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "B_g = 0.48 M1 + 0.55 M2 + 0.50 M3 + 0.48 M4 unrounded ranking",
                "precedent": ["L140", "L146"],
                "golden": f"Overhaul {winner}",
                "bands": [f"Overhaul {winner}", f"Overhaul {winner}"],
                "passes": {
                    "quick": f"Overhaul {_winner(direct_tot)}",
                    "careful": f"Overhaul {_winner(rigorous_tot)}",
                    "thorough": f"Overhaul {winner}",
                },
            },
        ],
        "hints": [
            {"hint": "Check whether shared-chamber cool-down temperature drops inflate birefringence variance asymmetrically", "rescues": ["R2"]},
            {"hint": "Check whether exceeding a slurry batch ductile limit adds brittle crack depth linearly rather than multiplicatively in log space", "rescues": ["R3"]},
            {"hint": "Check whether the wavefront historian compresses hourly states via a deadband with 24h heartbeats", "rescues": ["R4"]},
            {"hint": "Check whether slurry contamination propagates from low-background lines before tripping sensitive alarms", "rescues": ["R5"]},
        ],
        "forcing": {
            "kind": "rank_n_name_one",
            "golden_answer": golden_ans,
            "golden_family": golden_family,
            "shortcuts": shortcuts_list,
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": golden_ans,
            "reflex_route": {"answer": f"Overhaul {_winner(rigorous_tot)}"},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "shared-kiln-chamber zero-mean-shift asymmetric quench variance explosion",
                    "precedent": ["L136", "L139"],
                    "dropped": {"answer": f"Overhaul {lattice['S1']['winner']}", "results_moved": ["R2"]},
                    "alone": {"answer": f"Overhaul {s1_only}", "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "ductile-to-brittle slurry crossing additive crack convolution vs log-scale regression",
                    "precedent": ["L142"],
                    "dropped": {"answer": f"Overhaul {lattice['S2']['winner']}", "results_moved": ["R3"]},
                    "alone": {"answer": f"Overhaul {s2_only}", "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "CompMax-24h deadband historian censored-Markov AR(1) 3-hour sustained wavefront inversion",
                    "precedent": ["L138", "L144"],
                    "dropped": {"answer": f"Overhaul {lattice['S3']['winner']}", "results_moved": ["R4"]},
                    "alone": {"answer": f"Overhaul {s3_only}", "results_rescued": ["R4"]},
                },
                {
                    "id": "S4", "kind": "stump", "step": "step4",
                    "name": "shared slurry-loop common-mode-stripped quiet-floor z-score onset attribution",
                    "precedent": ["L137"],
                    "dropped": {"answer": f"Overhaul {lattice['S4']['winner']}", "results_moved": ["R5"]},
                    "alone": {"answer": f"Overhaul {s4_only}", "results_rescued": ["R5"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "primary-key deduplication, Polish/ISO date normalization, and RATIFIED 2026 schedule filtering",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
    }
    return figures, effort


def main():
    figs, eff = compute_all(TARGET_DIR)
    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    with open(fig_path, "w", encoding="utf-8") as fh:
        json.dump(figs, fh, indent=2)
    with open(eff_path, "w", encoding="utf-8") as fh:
        json.dump(eff, fh, indent=2)
    print(f"Wrote {fig_path} and {eff_path}")
    print(f"Winner: {figs['winner']} ({figs['lines'][figs['winner']]['B_pln_k']:.2f} PLN k) "
          f"vs Runner-Up: {figs['runner_up']} ({figs['lines'][figs['runner_up']]['B_pln_k']:.2f} PLN k), "
          f"Margin: +{figs['winner_margin_pln_k']:.2f} PLN k, Cartesian flips: {figs['cartesian']['flips']}/{figs['cartesian']['n_combinations']}")


if __name__ == "__main__":
    main()
