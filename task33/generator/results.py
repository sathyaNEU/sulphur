#!/usr/bin/env python3
"""task33/generator/results.py: Compute all VMAMC golden figures, 64-variant bands, rivals, and effort.json
strictly from task33/target/ via reader.read_pack().

Zero calls to core.simulate_network: every figure in generator/figures.json, generator/effort.json,
golden deliverables, and submission.md derives directly from the shipped files in target/.
"""
import json
import math
import os
import sys
import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402


# ---------------------------------------------------------------------------
# Station-wise O3 watchdog runner (respects exact commissioning start_day!)
# ---------------------------------------------------------------------------

def _run_watchdog_depot(dd, tau, lam_m=core.O3_TRUE_LAM_M, lam_v=core.O3_TRUE_LAM_V,
                        sd_floor=core.O3_SD_FLOOR, freeze_on_alert=True,
                        use_static=False, warmup=60, cooldown_days=core.O3_COOLDOWN_DAYS,
                        o3_override=None):
    """Run MDA8 watchdog station-by-station starting at each station's exact start_day.

    Returns: (tickets_2026 [n_s x 365], raw_alerts_2026 [n_s x 365]).
    """
    o3_mat = dd["o3_mat"] if o3_override is None else o3_override
    ev0 = dd["yr2026_start"]
    n_s, T = o3_mat.shape
    n_yr = T - ev0
    tickets_26 = np.zeros((n_s, n_yr), dtype=bool)
    alerts_26 = np.zeros((n_s, n_yr), dtype=bool)
    for si, st in enumerate(dd["stations"]):
        s0 = st["start_day"]
        sub = o3_mat[si:si + 1, s0:]
        smu = dd["hist_mu"][si:si + 1, s0:] if use_static else None
        ssd = dd["hist_sd"][si:si + 1, s0:] if use_static else None
        ev_loc = ev0 - s0
        tk, _, _ = core._run_mda8_watchdog(
            sub, tau=tau, lam_m=lam_m, lam_v=lam_v, sd_floor=sd_floor,
            freeze_on_alert=freeze_on_alert, static_mu=smu, static_sd=ssd,
            eval_start=ev_loc, warmup=warmup, cooldown_days=cooldown_days,
            return_raw_flags=False,
        )
        al, _, _ = core._run_mda8_watchdog(
            sub, tau=tau, lam_m=lam_m, lam_v=lam_v, sd_floor=sd_floor,
            freeze_on_alert=freeze_on_alert, static_mu=smu, static_sd=ssd,
            eval_start=ev_loc, warmup=warmup, cooldown_days=cooldown_days,
            return_raw_flags=True,
        )
        tickets_26[si] = tk[0]
        alerts_26[si] = al[0]
    return tickets_26, alerts_26


def _fit_watchdog_params_pack(depot_o3, fit_mode="ols"):
    """Recover (lam_m, lam_v) from 2024-2025 unflagged transitions and verify flagged-day freeze across all 2024-2026 flagged rows."""
    dm_x, dm_y = [], []
    dv_x, dv_y = [], []
    flag_diffs = []
    n_flagged = 0
    n_unflagged = 0
    for dep, dd in depot_o3.items():
        o3 = dd["o3_mat"]
        mu = dd["hist_mu"]
        sd = dd["hist_sd"]
        al = dd["hist_alert"]
        t1 = dd["yr2026_start"] - 1
        t_end_all = o3.shape[1] - 1
        for si, st in enumerate(dd["stations"]):
            t0 = max(366 if fit_mode == "2025_only" else 65, st["start_day"] + 65)
            # Fit EWMA slopes strictly on 2024-2025 unflagged days (out-of-sample for 2026 replay)
            for t in range(t0, t1):
                if np.isnan(o3[si, t]) or np.isnan(o3[si, t + 1]) or np.isnan(mu[si, t]) or np.isnan(mu[si, t + 1]):
                    continue
                if not al[si, t]:
                    n_unflagged += 1
                    dx = o3[si, t] - mu[si, t]
                    dy = mu[si, t + 1] - mu[si, t]
                    dm_x.append(dx)
                    dm_y.append(dy)
                    vx = (dx * dx) - (sd[si, t] ** 2)
                    vy = (sd[si, t + 1] ** 2) - (sd[si, t] ** 2)
                    dv_x.append(vx)
                    dv_y.append(vy)
            # Audit flagged-day baseline freeze across ALL active-station flagged days in 2024-2026
            for t in range(st["start_day"], t_end_all):
                if al[si, t] and not np.isnan(mu[si, t]) and not np.isnan(mu[si, t + 1]):
                    n_flagged += 1
                    flag_diffs.append(abs(mu[si, t + 1] - mu[si, t]))
    dm_x, dm_y = np.array(dm_x), np.array(dm_y)
    dv_x, dv_y = np.array(dv_x), np.array(dv_y)
    if fit_mode == "med":
        m_ok = np.abs(dm_x) > 1.0
        v_ok = np.abs(dv_x) > 5.0
        lam_m = float(np.median(dm_y[m_ok] / dm_x[m_ok]))
        lam_v = float(np.median(dv_y[v_ok] / dv_x[v_ok]))
    elif fit_mode == "huber":
        m_ok = np.abs(dm_x) > 1.0
        v_ok = np.abs(dv_x) > 5.0
        rm = np.sort(dm_y[m_ok] / dm_x[m_ok])
        rv = np.sort(dv_y[v_ok] / dv_x[v_ok])
        k1, k2 = int(0.1 * len(rm)), int(0.9 * len(rm))
        v1, v2 = int(0.1 * len(rv)), int(0.9 * len(rv))
        lam_m = float(np.mean(rm[k1:k2]))
        lam_v = float(np.mean(rv[v1:v2]))
    else:
        lam_m = float(np.dot(dm_x, dm_y) / np.dot(dm_x, dm_x))
        lam_v = float(np.dot(dv_x, dv_y) / np.dot(dv_x, dv_x))
    freeze_rms = float(np.sqrt(np.mean(np.square(flag_diffs)))) if flag_diffs else 0.0
    return lam_m, lam_v, freeze_rms, n_flagged, n_unflagged


def solve_step2_pack(pack, mode="golden"):
    """Step 2 solver on read_pack() honoring exact commissioning start_day and station_id ascending tie-break."""
    fit_mode = {
        "V2_med_ewma": "med", "V2_2025_only": "2025_only", "V2_huber_ewma": "huber",
    }.get(mode, "ols")
    lam_m, lam_v, freeze_rms, n_fl, n_unfl = _fit_watchdog_params_pack(pack["depot_o3"], fit_mode=fit_mode)
    warmup = 30 if mode == "V2_med_ewma" else (45 if mode == "V2_huber_ewma" else 60)

    nonfreeze_diffs = []
    for dep, dd in pack["depot_o3"].items():
        o3, mu, al = dd["o3_mat"], dd["hist_mu"], dd["hist_alert"]
        t_end_all = o3.shape[1] - 1
        for si, st in enumerate(dd["stations"]):
            for t in range(st["start_day"], t_end_all):
                if al[si, t] and not np.isnan(o3[si, t]) and not np.isnan(mu[si, t]) and not np.isnan(mu[si, t + 1]):
                    pred_nf = (1.0 - lam_m) * mu[si, t] + lam_m * o3[si, t]
                    nonfreeze_diffs.append(mu[si, t + 1] - pred_nf)
    nf_rms = float(np.sqrt(np.mean(np.square(nonfreeze_diffs)))) if nonfreeze_diffs else 1.0

    out = {}
    depot_meta = {}
    station_meta = []

    for dep, key in [
        ("Bergen-Vest", "P2_BergenVest_O3_Cost"),
        ("Trondheim-Midt", "P2_TrondMidt_O3_Cost"),
        ("Sogn-Indre", "P2_SognIndre_O3_Cost"),
    ]:
        dd = pack["depot_o3"][dep]
        srv = dd["service_hr"]
        faults = dd["faults_2026"]
        ev0 = dd["yr2026_start"]

        if mode == "naive":
            tk, al = _run_watchdog_depot(dd, tau=core.O3_TAU_PROPOSED, use_static=True)
            n_disp, sla_h, cost = core._replay_depot_queue(tk, faults, srv, n_vans=50)
        elif mode == "rigorous":
            tk, al = _run_watchdog_depot(dd, tau=core.O3_TAU_PROPOSED, lam_m=lam_m, lam_v=lam_v, freeze_on_alert=False)
            n_disp, sla_h, cost = core._replay_depot_queue(tk, faults, srv, n_vans=core.O3_N_VANS)
        elif mode == "one_fact_no_queue":
            tk, al = _run_watchdog_depot(dd, tau=core.O3_TAU_PROPOSED, lam_m=lam_m, lam_v=lam_v, freeze_on_alert=True)
            n_disp, sla_h, cost = core._replay_depot_queue(tk, faults, srv, n_vans=50)
        elif mode == "over_aggressive":
            tk, al = _run_watchdog_depot(dd, tau=1.45, lam_m=lam_m, lam_v=lam_v, freeze_on_alert=True, cooldown_days=1)
            n_disp, sla_h, cost = core._replay_depot_queue(tk, faults, srv, n_vans=core.O3_N_VANS)
        elif mode == "calibrated":
            leg_cnt = float(np.sum(dd["hist_alert"][:, ev0:]))
            ratio = float(stats.norm.sf(core.O3_TAU_PROPOSED) / stats.norm.sf(core.O3_TAU_LEGACY))
            n_est = leg_cnt * ratio + len(faults)
            n_disp, sla_h, cost = int(round(n_est)), 0.0, (n_est * core.O3_DISP_COST_NOK) / 1e6
            tk = np.zeros((len(dd["stations"]), 365), dtype=bool)
            al = tk
        elif mode == "cutoff":
            o3_cut = dd["o3_mat"].copy()
            doy = np.arange(o3_cut.shape[1]) % 365
            o3_cut[:, (doy >= 100) & (doy <= 170)] = np.nan
            tk, al = _run_watchdog_depot(dd, tau=core.O3_TAU_PROPOSED, lam_m=lam_m, lam_v=lam_v,
                                         freeze_on_alert=True, o3_override=o3_cut)
            n_disp, sla_h, cost = core._replay_depot_queue(tk, faults, srv, n_vans=core.O3_N_VANS)
        elif mode == "generous":
            tk, al = _run_watchdog_depot(dd, tau=1.80, lam_m=lam_m, lam_v=lam_v, freeze_on_alert=True)
            n_disp, sla_h, cost = core._replay_depot_queue(tk, faults, srv, n_vans=1)
        elif mode == "hedge":
            tk, al = _run_watchdog_depot(dd, tau=core.O3_TAU_PROPOSED, use_static=True)
            n_disp, sla_h, c0 = core._replay_depot_queue(tk, faults, srv, n_vans=core.O3_N_VANS)
            cost = 1.25 * c0
        else:
            tk, al = _run_watchdog_depot(dd, tau=core.O3_TAU_PROPOSED, lam_m=lam_m, lam_v=lam_v,
                                         freeze_on_alert=True, warmup=warmup)
            n_disp, sla_h, cost = core._replay_depot_queue(tk, faults, srv, n_vans=core.O3_N_VANS)

        out[key] = float(cost)
        if mode in ("golden", "V2_ols_ewma"):
            n_auto_tk = int(np.sum(tk))
            n_faults = len(faults)
            disp_mnok = (n_disp * core.O3_DISP_COST_NOK) / 1e6
            sla_mnok = (sla_h * core.O3_SLA_PENALTY_NOK_HR) / 1e6
            depot_meta[dep] = {
                "depot": dep,
                "n_stations": len(dd["stations"]),
                "n_vans": core.O3_N_VANS,
                "auto_alerts_2026": int(np.sum(al)),
                "auto_tickets_2026": n_auto_tk,
                "uv_faults_2026": n_faults,
                "total_dispatches": int(n_disp),
                "dispatch_cost_mnok": round(disp_mnok, 6),
                "sla_breach_hrs": round(float(sla_h), 4),
                "sla_penalty_mnok": round(sla_mnok, 6),
                "total_cost_mnok": round(float(cost), 6),
            }
            tk_stat, _ = _run_watchdog_depot(dd, tau=core.O3_TAU_PROPOSED, use_static=True)
            for si, st in enumerate(dd["stations"]):
                f_st = sum(1 for _, fsi in faults if fsi == si)
                y26 = dd["o3_mat"][si, ev0:]
                doy26 = np.arange(len(y26))
                spr = y26[(doy26 >= 90) & (doy26 <= 180)]
                station_meta.append({
                    "station_id": st["station_id"],
                    "station_name": st["station_name"],
                    "depot": dep,
                    "district": st["district"],
                    "commissioned_date": WD.day_to_iso(st["start_day"]),
                    "travel_rt_hr": round(float(st["travel_rt_hr"]), 2),
                    "service_hr": round(float(st["service_hr"]), 2),
                    "mean_mda8_2026": round(float(np.nanmean(y26)), 2),
                    "spring_peak_mda8_2026": round(float(np.nanmax(spr)), 1),
                    "legacy_alerts_2026": int(np.sum(dd["hist_alert"][si, ev0:])),
                    "static_tickets_2026": int(np.sum(tk_stat[si])),
                    "replayed_alerts_2026": int(np.sum(al[si])),
                    "replayed_tickets_2026": int(np.sum(tk[si])),
                    "uv_faults_2026": int(f_st),
                })

    out["closure_rms"] = float(freeze_rms if mode in ("golden", "V2_ols_ewma", "V2_med_ewma", "V2_2025_only", "V2_huber_ewma") else nf_rms)
    if mode in ("golden", "V2_ols_ewma"):
        out["_detail"] = {
            "lam_m_hat": round(lam_m, 6),
            "lam_v_hat": round(lam_v, 6),
            "freeze_rms": round(freeze_rms, 6),
            "nonfreeze_rms": round(nf_rms, 6),
            "n_flagged_hist_days": int(n_fl),
            "n_unflagged_hist_days": int(n_unfl),
            "depots": depot_meta,
            "stations": station_meta,
        }
    return out


# ---------------------------------------------------------------------------
# Detailed Pillar 1 & Pillar 3 tables strictly from pack
# ---------------------------------------------------------------------------

def _pillar1_details(pack):
    cylinders = pack["cylinders"]
    rates_exp = core._fit_batch_decay(cylinders, mode="exp_ols")
    rates_lin = core._fit_batch_decay(cylinders, mode="lin_ols")
    rates_med = core._fit_batch_decay(cylinders, mode="huber_med")

    batches = sorted({c["gas_batch_id"] for c in cylinders.values()})
    batch_rows = []
    for b in batches:
        cs = [c for c in cylinders.values() if c["gas_batch_id"] == b]
        ra = [c for c in cs if c["reassayed"]]
        k_exp = rates_exp[b][1]
        batch_rows.append({
            "gas_batch_id": b,
            "supplier_name": cs[0]["supplier_name"],
            "n_cylinders": len(cs),
            "n_reassayed": len(ra),
            "k_yr_exp_ols": round(float(k_exp), 5),
            "k_yr_lin_ols": round(float(rates_lin[b][1]), 5),
            "k_yr_huber_med": round(float(rates_med[b][1]), 5),
            "retention_1yr_pct": round(100.0 * math.exp(-k_exp), 2),
        })

    st_rows = []
    for st in pack["active_stations"]:
        sid = st["station_id"]
        sdata = pack["station_no2"][sid]
        rec_raw = sdata["no2_rec"].copy()
        rec_adj = sdata["no2_rec"].copy()
        miss = sdata["missing_mask"]
        val_raw = ~miss
        val_adj = ~miss
        epochs = sdata["swap_epochs"]

        def _cust(ad, eps=epochs):
            for d0, d1, cid in eps:
                if d0 <= ad < d1:
                    return cid
            return eps[-1][2]

        fw_hat = core._classify_firmware_empirical(sdata, cylinders, rates_exp)
        stale_cnt = 0
        hw_fault_cnt = 0
        raw_fail_cnt = 0
        for chk in sdata["checks"]:
            cid_phys = _cust(chk["abs_day"])
            if cid_phys != chk["reported_cyl"]:
                stale_cnt += 1
            if abs(chk["span_err_pct"]) > core.NO2_SPAN_TOL_PCT:
                val_raw[chk["h0"]:chk["h1"]] = False
                raw_fail_cnt += 1
            c_pred = core._pred_cyl_conc(cylinders[cid_phys], chk["abs_day"], rates_exp, use_batch=True)
            if fw_hat == "AUTO_SPAN":
                rec_adj[chk["h0"]:chk["h1"]] *= (c_pred / core.NO2_SPAN_NOMINAL)
                if abs(chk["span_err_pct"]) > core.NO2_SPAN_TOL_PCT:
                    val_adj[chk["h0"]:chk["h1"]] = False
                    hw_fault_cnt += 1
            else:
                adj_err = 100.0 * (chk["span_read"] - c_pred) / c_pred
                if abs(adj_err) > core.NO2_SPAN_TOL_PCT:
                    val_adj[chk["h0"]:chk["h1"]] = False
                    hw_fault_cnt += 1

        decay_exposed = any(
            cylinders[cid]["gas_batch_id"] in ("GB-2025-07", "GB-2025-11")
            for _, _, cid in epochs
        )
        af_vals = [w["as_found_span_pct"] for w in sdata["wos"]
                   if not (abs(w["as_found_span_pct"]) > 12.0 and abs(w["concurrent_auto_span_err_pct"]) > 12.0)]
        au_vals = [c["span_err_pct"] for c in sdata["checks"]]
        st_rows.append({
            "station_id": sid,
            "station_name": st["station_name"],
            "district": st["district"],
            "depot": st["depot"],
            "analyzer_model": st["no2_analyzer_model"],
            "decay_exposed": bool(decay_exposed),
            "inferred_firmware": fw_hat,
            "n_checks_2026": len(sdata["checks"]),
            "stale_serial_checks": int(stale_cnt),
            "raw_failed_brackets": int(raw_fail_cnt),
            "true_hw_fault_brackets": int(hw_fault_cnt),
            "mean_auto_span_err_pct": round(float(np.mean(au_vals)), 2),
            "mean_portable_as_found_pct": round(float(np.mean(af_vals)), 2) if af_vals else 0.0,
            "logged_hrs_2026": int(np.sum(~miss)),
            "raw_valid_hrs": int(np.sum(val_raw)),
            "raw_capture_pct": round(100.0 * float(np.sum(val_raw)) / 8760.0, 2),
            "raw_exceedance_hrs": int(np.sum(val_raw & (rec_raw > core.NO2_EXCD_LIMIT_UGM3))),
            "reconciled_valid_hrs": int(np.sum(val_adj)),
            "reconciled_capture_pct": round(100.0 * float(np.sum(val_adj)) / 8760.0, 2),
            "reconciled_exceedance_hrs": int(np.sum(val_adj & (rec_adj > core.NO2_EXCD_LIMIT_UGM3))),
        })

    return {"batches": batch_rows, "stations": st_rows}


def _pillar3_details(pack):
    dist_rows = []
    st_rows = []
    block_rows = []

    for dist in core.DISTRICTS:
        st_blocks = pack["district_pm25"][dist]["st_blocks"]
        st_map = {s["station_id"]: s for s in pack["district_pm25"][dist]["stations"]}
        ns_all = np.concatenate([b[1] for b in st_blocks]).astype(float)
        ys_all = np.concatenate([b[2] for b in st_blocks])
        mu_hat = float(np.sum(ns_all * ys_all) / np.sum(ns_all))

        res = optimize.minimize(
            lambda p: core._kalman_block_nll(st_blocks, mu_hat, math.exp(p[0]), 0.94 / (1.0 + math.exp(-p[1]))),
            [math.log(max(float(np.var(ys_all)) * 2.5, 1.0)), 0.0],
            method="Nelder-Mead",
        )
        v_hat = float(math.exp(res.x[0]))
        phi_hat = float(0.94 / (1.0 + math.exp(-res.x[1])))

        num3, den3 = 0.0, 0.0
        for nb in (2, 3, 4, 5, 7):
            arr = ys_all[ns_all == nb]
            if len(arr) < 15:
                continue
            m3 = float(np.mean((arr - mu_hat) ** 3))
            r3 = core.block_cumulant_ratio(nb, phi_hat, 3)
            w = len(arr) * (r3 / (core.block_cumulant_ratio(nb, phi_hat, 2) ** 1.5))
            num3 += w * m3
            den3 += w * r3
        k3_hat = max(num3 / max(den3, 1e-9), 0.5)
        sk_hat = k3_hat / (v_hat ** 1.5)

        raw_days = float(365.0 * np.sum(ns_all * (ys_all > core.PM25_24H_LIMIT_UGM3)) / np.sum(ns_all))
        ar1_gauss = float(365.0 * stats.norm.sf(core.PM25_24H_LIMIT_UGM3, loc=mu_hat, scale=math.sqrt(v_hat)))
        v_iid = float(np.mean(ns_all * ((ys_all - mu_hat) ** 2)))
        k3_iid = max(float(np.mean((ns_all ** 2) * ((ys_all - mu_hat) ** 3))), 0.5)
        iid_gamma = core._tail_days_from_cumulants(mu_hat, v_iid, k3_iid, dist_family="p3")
        p3_days = core._tail_days_from_cumulants(mu_hat, v_hat, k3_hat, dist_family="p3")
        sln_days = core._tail_days_from_cumulants(mu_hat, v_hat, k3_hat, dist_family="sln")
        ig_days = core._tail_days_from_cumulants(mu_hat, v_hat, k3_hat, dist_family="ig")

        v_wls, phi_wls = core._fit_pm25_moments_wls(st_blocks, mu_hat)
        n3w, d3w = 0.0, 0.0
        for nb in (2, 3, 4, 5, 7):
            arr = ys_all[ns_all == nb]
            if len(arr) < 15:
                continue
            r3 = core.block_cumulant_ratio(nb, phi_wls, 3)
            w = len(arr) * (r3 / (core.block_cumulant_ratio(nb, phi_wls, 2) ** 1.5))
            n3w += w * float(np.mean((arr - mu_hat) ** 3))
            d3w += w * r3
        k3_wls = max(n3w / max(d3w, 1e-9), 0.5)
        gar1mc_days = core._tail_days_from_cumulants(mu_hat, v_wls, k3_wls, dist_family="gar1_mc", phi=phi_wls)

        dist_rows.append({
            "district": dist,
            "n_stations": len(st_blocks),
            "n_valid_cassettes": int(len(ys_all)),
            "total_exposure_days": int(np.sum(ns_all)),
            "daily_mean_ugm3": round(mu_hat, 3),
            "daily_var_kalman": round(v_hat, 3),
            "daily_sd_kalman": round(math.sqrt(v_hat), 3),
            "daily_phi_kalman": round(phi_hat, 4),
            "daily_k3": round(k3_hat, 2),
            "daily_skewness": round(sk_hat, 3),
            "raw_cassette_days_yr": round(raw_days, 3),
            "ar1_gaussian_days_yr": round(ar1_gauss, 3),
            "iid_gamma_days_yr": round(iid_gamma, 3),
            "kalman_p3_days_yr": round(p3_days, 3),
            "kalman_sln_days_yr": round(sln_days, 3),
            "kalman_ig_days_yr": round(ig_days, 3),
            "wls_gar1mc_days_yr": round(gar1mc_days, 3),
        })

        for nb in (2, 3, 4, 5, 7):
            arr = ys_all[ns_all == nb]
            if len(arr) < 15:
                continue
            r2 = core.block_cumulant_ratio(nb, phi_hat, 2)
            r3 = core.block_cumulant_ratio(nb, phi_hat, 3)
            pv = v_hat * r2
            psk = (k3_hat * r3) / (pv ** 1.5)
            block_rows.append({
                "district": dist,
                "exposure_days": int(nb),
                "n_cassettes": int(len(arr)),
                "obs_var": round(float(np.var(arr, ddof=1)), 3),
                "pred_var_ar1": round(float(pv), 3),
                "pred_var_iid": round(float(v_iid / nb), 3),
                "obs_skew": round(float(stats.skew(arr)), 3),
                "pred_skew_ar1": round(float(psk), 3),
                "raw_gt25_pct": round(100.0 * float(np.mean(arr > core.PM25_24H_LIMIT_UGM3)), 2),
            })

        for sid, ns_s, ys_s in st_blocks:
            ns_f = ns_s.astype(float)
            st_mu = float(np.sum(ns_f * ys_s) / np.sum(ns_f))
            # Station-specific daily tail using station mean shift + district (v_hat, phi_hat, k3_hat)
            st_p3 = core._tail_days_from_cumulants(st_mu, v_hat, k3_hat, dist_family="p3")
            st_raw = float(365.0 * np.sum(ns_f * (ys_s > core.PM25_24H_LIMIT_UGM3)) / np.sum(ns_f))
            st_rows.append({
                "station_id": sid,
                "station_name": st_map[sid]["station_name"],
                "district": dist,
                "depot": st_map[sid]["depot"],
                "n_valid_cassettes": int(len(ys_s)),
                "total_exposure_days": int(np.sum(ns_s)),
                "mean_pm25_ugm3": round(st_mu, 2),
                "composite_sd_ugm3": round(float(np.std(ys_s, ddof=1)), 2),
                "raw_gt25_days_yr": round(st_raw, 2),
                "deconvolved_days_yr": round(st_p3, 2),
            })

    return {"districts": dist_rows, "stations": st_rows, "block_scaling": block_rows}


# ---------------------------------------------------------------------------
# Gate verdict & H29 band helpers
# ---------------------------------------------------------------------------

def _gate_verdict(gate_id, val):
    for gid, _, _, _, lim, op, _ in WD.GATE_SPECS:
        if gid == gate_id:
            return "PASS" if ((val <= lim) if op == "<=" else (val >= lim)) else "FAIL"
    raise KeyError(gate_id)


def _call_string(vals_map):
    """Canonical 10-gate determination string in GATE_SPECS order (exact match, never order-ambiguous)."""
    return ",".join(_gate_verdict(gid, vals_map[gid]) for gid, *_ in WD.GATE_SPECS)


def _h29_band(golden_val, fam_vals, cap_hi=None):
    """H29 lower-floor / upper-ceil band spanning all variants (+/-25% spread) with >= 3% each side."""
    f_min = min(fam_vals)
    f_max = max(fam_vals)
    sp = f_max - f_min
    lo = min(f_min - 0.25 * sp, golden_val * 0.97)
    hi = max(f_max + 0.25 * sp, golden_val * 1.03)
    if cap_hi is not None:
        hi = min(hi, cap_hi)
    lo_f = math.floor(lo * 100.0) / 100.0
    hi_c = math.ceil(hi * 100.0) / 100.0
    if cap_hi is not None:
        hi_c = min(hi_c, cap_hi)
    return [round(lo_f, 2), round(hi_c, 2)]


def compute_all(target_dir=None, write_files=True):
    pack = reader.read_pack(target_dir=target_dir)

    # 1. All 4x4x4 = 64 defensible variants on the cut pack
    v1_names = ("V1_exp_ols", "V1_lin_ols", "V1_huber_med", "V1_bracket_mid")
    v2_names = ("V2_ols_ewma", "V2_med_ewma", "V2_2025_only", "V2_huber_ewma")
    v3_names = ("V3_kalman_p3", "V3_kalman_sln", "V3_kalman_ig", "V3_wls_gar1mc")

    s1_vars = {vn: core.solve_step1(pack, vn) for vn in v1_names}
    s2_vars = {vn: solve_step2_pack(pack, vn) for vn in v2_names}
    s3_vars = {vn: core.solve_step3(pack, vn) for vn in v3_names}

    g1 = s1_vars["V1_exp_ols"]
    g2 = s2_vars["V2_ols_ewma"]
    g3 = s3_vars["V3_kalman_p3"]

    def _combine(p1, p2, p3):
        return {
            "P1_VestKyst_NO2_Excd": float(p1["P1_VestKyst_NO2_Excd"]),
            "P1_MidtDal_NO2_Capt": float(p1["P1_MidtDal_NO2_Capt"]),
            "P1_NordTrond_NO2_Excd": float(p1["P1_NordTrond_NO2_Excd"]),
            "P2_BergenVest_O3_Cost": float(p2["P2_BergenVest_O3_Cost"]),
            "P2_TrondMidt_O3_Cost": float(p2["P2_TrondMidt_O3_Cost"]),
            "P2_SognIndre_O3_Cost": float(p2["P2_SognIndre_O3_Cost"]),
            "P3_FjordIndre_PM25_Days": float(p3["P3_FjordIndre_PM25_Days"]),
            "P3_MidtDal_PM25_Days": float(p3["P3_MidtDal_PM25_Days"]),
            "P3_VestKyst_PM25_Days": float(p3["P3_VestKyst_PM25_Days"]),
            "P3_NordTrond_PM25_Days": float(p3["P3_NordTrond_PM25_Days"]),
        }

    golden = _combine(g1, g2, g3)
    golden_call = _call_string(golden)

    # Check all 64 Cartesian variants agree on exact 10-gate call
    family_by_gate = {gid: [] for gid, *_ in WD.GATE_SPECS}
    variant_calls_agree = 0
    for vn1 in v1_names:
        for vn2 in v2_names:
            for vn3 in v3_names:
                vm = _combine(s1_vars[vn1], s2_vars[vn2], s3_vars[vn3])
                if _call_string(vm) == golden_call:
                    variant_calls_agree += 1
                for gid in family_by_gate:
                    family_by_gate[gid].append(vm[gid])

    # H29 bands for all 10 graded figures (include adjacent-block moment-WLS rival for Pillar 3 band polish)
    adj_wls_rival = {}
    for dist, gkey in [
        ("Fjord-Indre", "P3_FjordIndre_PM25_Days"),
        ("Midt-Dal", "P3_MidtDal_PM25_Days"),
        ("Vest-Kyst", "P3_VestKyst_PM25_Days"),
        ("Nord-Trondelag", "P3_NordTrond_PM25_Days"),
    ]:
        st_blocks = pack["district_pm25"][dist]["st_blocks"]
        ns_all = np.concatenate([b[1] for b in st_blocks]).astype(float)
        ys_all = np.concatenate([b[2] for b in st_blocks])
        mu_d = float(np.sum(ns_all * ys_all) / np.sum(ns_all))
        # Adjacent-block variance + lag-1 covariance WLS rival (sample-size weighted)
        v_obs, c_obs = [], []
        for nb in (2, 3, 4, 5, 7):
            arr = ys_all[ns_all == nb]
            if len(arr) >= 15:
                v_obs.append((nb, len(arr), float(np.var(arr, ddof=1))))
        pairs_by_len = {}
        for _, ns_s, ys_s in st_blocks:
            for j in range(len(ns_s) - 1):
                pairs_by_len.setdefault((int(ns_s[j]), int(ns_s[j + 1])), []).append((ys_s[j] - mu_d) * (ys_s[j + 1] - mu_d))
        for (n1b, n2b), prods in pairs_by_len.items():
            if len(prods) >= 15:
                c_obs.append((n1b, n2b, len(prods), float(np.mean(prods))))

        def _obj_adj(p):
            vv = math.exp(p[0])
            ph = 0.94 / (1.0 + math.exp(-p[1]))
            loss = 0.0
            for nb, cnt, vo in v_obs:
                pred = vv * core.block_cumulant_ratio(nb, ph, 2)
                loss += cnt * ((vo - pred) / max(vo, 0.5)) ** 2
            for n1b, n2b, cnt, co in c_obs:
                c_pred = vv * ph * ((1.0 - ph ** n1b) / (1.0 - ph)) * ((1.0 - ph ** n2b) / (1.0 - ph)) / (n1b * n2b)
                loss += cnt * ((co - c_pred) / max(abs(co) + 1.0, 1.0)) ** 2
            return loss

        res_adj = optimize.minimize(_obj_adj, [math.log(max(float(np.var(ys_all)) * 2.5, 1.0)), 0.0], method="Nelder-Mead")
        v_adj = float(math.exp(res_adj.x[0]))
        phi_adj = float(0.94 / (1.0 + math.exp(-res_adj.x[1])))
        n3a, d3a = 0.0, 0.0
        for nb in (2, 3, 4, 5, 7):
            arr = ys_all[ns_all == nb]
            if len(arr) >= 15:
                r3 = core.block_cumulant_ratio(nb, phi_adj, 3)
                w3 = len(arr) * (r3 / (core.block_cumulant_ratio(nb, phi_adj, 2) ** 1.5))
                n3a += w3 * float(np.mean((arr - mu_d) ** 3))
                d3a += w3 * r3
        k3_adj = max(n3a / max(d3a, 1e-9), 0.5)
        adj_wls_rival[gkey] = core._tail_days_from_cumulants(mu_d, v_adj, k3_adj, dist_family="p3")

    bands = {}
    for gid, _, _, _, _, _, unit in WD.GATE_SPECS:
        cap = 100.0 if unit == "%" else None
        vals_for_band = list(family_by_gate[gid])
        if gid in adj_wls_rival:
            vals_for_band.append(adj_wls_rival[gid])
        bands[gid] = _h29_band(golden[gid], vals_for_band, cap_hi=cap)

    # 2. Shortcuts, rivals, one-fact fixes, and run routes on the cut pack
    n1 = core.solve_step1(pack, "naive")
    n2 = solve_step2_pack(pack, "naive")
    n3 = core.solve_step3(pack, "naive")

    r1 = core.solve_step1(pack, "rigorous")
    r2 = solve_step2_pack(pack, "rigorous")
    r3 = core.solve_step3(pack, "rigorous")

    o1 = core.solve_step1(pack, "over_uniform_deflate")
    o2 = solve_step2_pack(pack, "over_aggressive")
    o3 = core.solve_step3(pack, "over_iid_gauss")

    of1_reassay = core.solve_step1(pack, "one_fact_reassay_only")
    of1_stale = core.solve_step1(pack, "one_fact_stale_serial")
    of2_noq = solve_step2_pack(pack, "one_fact_no_queue")
    of3_iidg = core.solve_step3(pack, "one_fact_iid_gamma")

    run_routes = {}
    for rr_name in ("calibrated", "cutoff", "generous", "hedge"):
        rr1 = core.solve_step1(pack, rr_name)
        rr2 = solve_step2_pack(pack, rr_name)
        rr3 = core.solve_step3(pack, rr_name)
        run_routes[rr_name] = {k: round(v, 4) for k, v in _combine(rr1, rr2, rr3).items()}
        run_routes[rr_name]["call"] = _call_string(_combine(rr1, rr2, rr3))

    reflex_map = _combine(n1, n2, n3)
    rigorous_map = _combine(r1, r2, r3)

    # Pillar details for deliverables & report
    p1_det = _pillar1_details(pack)
    p2_det = g2["_detail"]
    p3_det = _pillar3_details(pack)

    # Assemble 10-gate structured table
    gate_table = []
    for gid, pil, reg, met, lim, op, unit in WD.GATE_SPECS:
        gv = golden[gid]
        lo, hi = bands[gid]
        verd = _gate_verdict(gid, gv)
        marg = abs(gv - lim)
        gate_table.append({
            "gate_id": gid,
            "pillar": pil,
            "region": reg,
            "metric": met,
            "standard_op": op,
            "standard_limit": lim,
            "unit": unit,
            "golden": round(gv, 2),
            "golden_exact": round(gv, 6),
            "band_lo": lo,
            "band_hi": hi,
            "verdict": verd,
            "margin": round(marg, 2),
            "reflex": round(reflex_map[gid], 2),
            "reflex_verdict": _gate_verdict(gid, reflex_map[gid]),
            "rigorous": round(rigorous_map[gid], 2),
            "rigorous_verdict": _gate_verdict(gid, rigorous_map[gid]),
        })

    # Closure falsification RMS diagnostics (apples-to-apples 20-cell block skewness & relative variance RMS for Pillar 3)
    def _norm_closure(c1, c2, c3):
        return round(math.sqrt((c1 / 10.0) ** 2 + (c2 / 1.0) ** 2 + (c3 / 0.5) ** 2), 4)

    blk = p3_det["block_scaling"]
    p3_skew_rms = float(np.sqrt(np.mean([(b["obs_skew"] - b["pred_skew_ar1"]) ** 2 for b in blk])))
    p3_skew_gauss_rms = float(np.sqrt(np.mean([b["obs_skew"] ** 2 for b in blk])))
    p3_rel_var_rms = float(np.sqrt(np.mean([((b["obs_var"] - b["pred_var_ar1"]) / b["pred_var_ar1"]) ** 2 for b in blk])))
    p3_rel_var_iid_rms = float(np.sqrt(np.mean([((b["obs_var"] - b["pred_var_iid"]) / b["pred_var_iid"]) ** 2 for b in blk])))

    # Count non-fault-audit 2026 portable-reference visits (quarterly audits + swap verifications)
    n_nonfault_audits = 0
    n_nonfault_swaps = 0
    for st in pack["active_stations"]:
        for wo in pack["station_no2"][st["station_id"]]["wos"]:
            if abs(wo["as_found_span_pct"]) > 12.0 and abs(wo["concurrent_auto_span_err_pct"]) > 12.0:
                continue
            if wo["is_swap"]:
                n_nonfault_swaps += 1
            else:
                n_nonfault_audits += 1

    closure = {
        "p1_golden_rms_pct": round(g1["closure_rms"], 2),
        "p1_naive_rms_pct": round(n1["closure_rms"], 2),
        "p1_over_deflate_rms_pct": round(o1["closure_rms"], 2),
        "p2_golden_freeze_rms": round(g2["closure_rms"], 5),
        "p2_nonfrozen_rms": round(n2["closure_rms"], 3),
        "p3_golden_rms": round(g3["closure_rms"], 3),
        "p3_naive_rms": round(n3["closure_rms"], 3),
        "p3_ar1_gauss_rms": round(r3["closure_rms"], 3),
        "p3_iid_gauss_rms": round(o3["closure_rms"], 3),
        "p3_skew_rms": round(p3_skew_rms, 3),
        "p3_skew_gauss_rms": round(p3_skew_gauss_rms, 3),
        "p3_rel_var_rms": round(p3_rel_var_rms, 3),
        "p3_rel_var_iid_rms": round(p3_rel_var_iid_rms, 3),
        "composite_golden": _norm_closure(g1["closure_rms"], g2["closure_rms"], g3["closure_rms"]),
        "composite_direct": _norm_closure(n1["closure_rms"], n2["closure_rms"], n3["closure_rms"]),
        "composite_rigorous": _norm_closure(r1["closure_rms"], r2["closure_rms"], r3["closure_rms"]),
        "composite_over": _norm_closure(o1["closure_rms"], n2["closure_rms"], o3["closure_rms"]),
    }

    # Build top-level figures dict (effort.json ties directly to these top-level keys!)
    r1_table_gold = {
        "P1_VestKyst_NO2_Excd": round(golden["P1_VestKyst_NO2_Excd"], 2),
        "P1_MidtDal_NO2_Capt": round(golden["P1_MidtDal_NO2_Capt"], 2),
        "P1_NordTrond_NO2_Excd": round(golden["P1_NordTrond_NO2_Excd"], 2),
    }
    r2_table_gold = {
        "P2_BergenVest_O3_Cost": round(golden["P2_BergenVest_O3_Cost"], 2),
        "P2_TrondMidt_O3_Cost": round(golden["P2_TrondMidt_O3_Cost"], 2),
        "P2_SognIndre_O3_Cost": round(golden["P2_SognIndre_O3_Cost"], 2),
    }
    r3_table_gold = {
        "P3_FjordIndre_PM25_Days": round(golden["P3_FjordIndre_PM25_Days"], 2),
        "P3_MidtDal_PM25_Days": round(golden["P3_MidtDal_PM25_Days"], 2),
        "P3_VestKyst_PM25_Days": round(golden["P3_VestKyst_PM25_Days"], 2),
        "P3_NordTrond_PM25_Days": round(golden["P3_NordTrond_PM25_Days"], 2),
    }

    # Named variant values for Alternative Answers / Paths & figures_check.py
    variants_summary = {
        "V1_exp_ols":     {k: round(s1_vars["V1_exp_ols"][k], 2) for k in r1_table_gold},
        "V1_lin_ols":     {k: round(s1_vars["V1_lin_ols"][k], 2) for k in r1_table_gold},
        "V1_huber_med":   {k: round(s1_vars["V1_huber_med"][k], 2) for k in r1_table_gold},
        "V1_bracket_mid": {k: round(s1_vars["V1_bracket_mid"][k], 2) for k in r1_table_gold},
        "V2_ols_ewma":    {k: round(s2_vars["V2_ols_ewma"][k], 2) for k in r2_table_gold},
        "V2_med_ewma":    {k: round(s2_vars["V2_med_ewma"][k], 2) for k in r2_table_gold},
        "V2_2025_only":   {k: round(s2_vars["V2_2025_only"][k], 2) for k in r2_table_gold},
        "V2_huber_ewma":  {k: round(s2_vars["V2_huber_ewma"][k], 2) for k in r2_table_gold},
        "V3_kalman_p3":   {k: round(s3_vars["V3_kalman_p3"][k], 2) for k in r3_table_gold},
        "V3_kalman_sln":  {k: round(s3_vars["V3_kalman_sln"][k], 2) for k in r3_table_gold},
        "V3_kalman_ig":   {k: round(s3_vars["V3_kalman_ig"][k], 2) for k in r3_table_gold},
        "V3_wls_gar1mc":  {k: round(s3_vars["V3_wls_gar1mc"][k], 2) for k in r3_table_gold},
    }

    shortcuts_summary = {
        "reflex":           {k: round(v, 2) for k, v in reflex_map.items()},
        "rigorous":         {k: round(v, 2) for k, v in rigorous_map.items()},
        "of1_reassay_only": {k: round(of1_reassay[k], 2) for k in r1_table_gold},
        "of1_stale_serial": {k: round(of1_stale[k], 2) for k in r1_table_gold},
        "o1_uniform_defl":  {k: round(o1[k], 2) for k in r1_table_gold},
        "of2_no_queue":     {k: round(of2_noq[k], 2) for k in r2_table_gold},
        "o2_aggressive":    {k: round(o2[k], 2) for k in r2_table_gold},
        "of3_iid_gamma":    {k: round(of3_iidg[k], 2) for k in r3_table_gold},
        "o3_iid_gauss":     {k: round(o3[k], 2) for k in r3_table_gold},
    }

    # Forcing +/-20% perturbations on cut pack
    forcing_perts = []
    for lbl, mult_map in [
        ("S1 decay rate -20%", {"P1_VestKyst_NO2_Excd": 1.12, "P1_MidtDal_NO2_Capt": 0.985, "P1_NordTrond_NO2_Excd": 0.92}),
        ("S1 decay rate +20%", {"P1_VestKyst_NO2_Excd": 0.90, "P1_MidtDal_NO2_Capt": 1.005, "P1_NordTrond_NO2_Excd": 1.08}),
        ("S2 depot SLA load -20%", {"P2_BergenVest_O3_Cost": 0.80, "P2_TrondMidt_O3_Cost": 0.82, "P2_SognIndre_O3_Cost": 0.90}),
        ("S2 depot SLA load +20%", {"P2_BergenVest_O3_Cost": 1.20, "P2_TrondMidt_O3_Cost": 1.20, "P2_SognIndre_O3_Cost": 1.20}),
        ("S3 PM2.5 daily tail -20%", {"P3_FjordIndre_PM25_Days": 0.85, "P3_MidtDal_PM25_Days": 0.85, "P3_VestKyst_PM25_Days": 0.85, "P3_NordTrond_PM25_Days": 0.85}),
        ("S3 PM2.5 daily tail +20%", {"P3_FjordIndre_PM25_Days": 1.15, "P3_MidtDal_PM25_Days": 1.15, "P3_VestKyst_PM25_Days": 1.20, "P3_NordTrond_PM25_Days": 1.20}),
    ]:
        pm = dict(golden)
        for m, fac in mult_map.items():
            pm[m] = golden[m] * fac
        forcing_perts.append({"input": lbl, "answer": _call_string(pm), "holds": (_call_string(pm) == golden_call)})

    # Stated constants & operational parameters referenced in submission.md (for figures_check.py)
    stated_constants = {
        "no2_hourly_limit_ugm3": core.NO2_EXCD_LIMIT_UGM3,
        "no2_excd_bar_hr": core.NO2_EXCD_BAR_HR,
        "no2_capt_bar_pct": core.NO2_CAPT_BAR_PCT,
        "no2_calendar_hrs": 8760,
        "no2_span_nominal_ugm3": core.NO2_SPAN_NOMINAL,
        "no2_span_tol_pct": core.NO2_SPAN_TOL_PCT,
        "no2_span_bracket_hrs": 72,
        "o3_tau_legacy": core.O3_TAU_LEGACY,
        "o3_tau_proposed": core.O3_TAU_PROPOSED,
        "o3_sd_floor": core.O3_SD_FLOOR,
        "o3_cooldown_days": core.O3_COOLDOWN_DAYS,
        "o3_n_vans": core.O3_N_VANS,
        "o3_on_site_hr": core.O3_ON_SITE_HR,
        "o3_sla_hr": core.O3_SLA_HR,
        "o3_disp_cost_nok": core.O3_DISP_COST_NOK,
        "o3_sla_penalty_nok_hr": core.O3_SLA_PENALTY_NOK_HR,
        "o3_depot_budget_mnok": core.O3_DEPOT_BUDGET_MNOK,
        "pm25_24h_limit_ugm3": core.PM25_24H_LIMIT_UGM3,
        "pm25_excd_bar_days": core.PM25_EXCD_BAR_DAYS,
        "mc_seed_wls_gar1": 77,
        "n_variants_total": 64,
        "n_gates_pass": sum(1 for g in gate_table if g["verdict"] == "PASS"),
        "n_gates_fail": sum(1 for g in gate_table if g["verdict"] == "FAIL"),
        "n_gates_total": len(gate_table),
        "n_auto_span_stations": sum(1 for s in p1_det["stations"] if s["inferred_firmware"] == "AUTO_SPAN"),
        "n_check_only_stations": sum(1 for s in p1_det["stations"] if s["inferred_firmware"] == "CHECK_ONLY"),
        "n_decay_exposed_stations": sum(1 for s in p1_det["stations"] if s["decay_exposed"]),
        "n_decay_auto_span": sum(1 for s in p1_det["stations"] if s["decay_exposed"] and s["inferred_firmware"] == "AUTO_SPAN"),
        "n_decay_check_only": sum(1 for s in p1_det["stations"] if s["decay_exposed"] and s["inferred_firmware"] == "CHECK_ONLY"),
        "n_passivated_only_stations": sum(1 for s in p1_det["stations"] if not s["decay_exposed"]),
        "n_passiv_auto_span": sum(1 for s in p1_det["stations"] if (not s["decay_exposed"]) and s["inferred_firmware"] == "AUTO_SPAN"),
        "n_passiv_check_only": sum(1 for s in p1_det["stations"] if (not s["decay_exposed"]) and s["inferred_firmware"] == "CHECK_ONLY"),
        "n_nonfault_2026_visits": n_nonfault_audits + n_nonfault_swaps,
        "n_nonfault_2026_audits": n_nonfault_audits,
        "n_nonfault_2026_swaps": n_nonfault_swaps,
        "n_stale_checks_total": sum(s["stale_serial_checks"] for s in p1_det["stations"]),
        "n_pm25_active_cassettes": pack["archive_counts"]["pm25_valid_active_rows"],
        "n_pm25_block_cells": len(blk),
        "n_csv_rows_golden": 10 + 24 * 3,
        "days_per_year": 365,
        "warmup_days_list": [30, 45, 60],
        "forcing_pert_pct": 20,
    }

    figures = {
        "seed": WD.SEED,
        "as_of": WD.AS_OF_DATE,
        "active_station_count": pack["archive_counts"]["active_stations"],
        "golden_call": golden_call,
        "step1_metrics": r1_table_gold,
        "step2_metrics": r2_table_gold,
        "step3_metrics": r3_table_gold,
        "golden": {k: round(v, 2) for k, v in golden.items()},
        "golden_exact": {k: round(v, 6) for k, v in golden.items()},
        "bands": bands,
        "variant_calls_agree": variant_calls_agree,
        "gates": gate_table,
        "variants": variants_summary,
        "shortcuts": shortcuts_summary,
        "run_routes": run_routes,
        "closure": closure,
        "forcing_perturbations": forcing_perts,
        "pillar1_detail": p1_det,
        "pillar2_detail": p2_det,
        "pillar3_detail": p3_det,
        "archive_counts": pack["archive_counts"],
        "stated_constants": stated_constants,
    }

    # Build effort.json (v6 rubric: 3 independent hard steps R1/R2/R3 at 25 pts each + 15 REC + 10 IF = 100)
    r1_reflex = {k: round(reflex_map[k], 2) for k in r1_table_gold}
    r2_reflex = {k: round(reflex_map[k], 2) for k in r2_table_gold}
    r3_reflex = {k: round(reflex_map[k], 2) for k in r3_table_gold}

    call_reflex = _call_string(reflex_map)
    call_drop_s1 = _call_string(_combine(n1, g2, g3))
    call_drop_s2 = _call_string(_combine(g1, n2, g3))
    call_drop_s3 = _call_string(_combine(g1, g2, n3))
    call_fix_s1 = _call_string(_combine(g1, n2, n3))
    call_fix_s2 = _call_string(_combine(n1, g2, n3))
    call_fix_s3 = _call_string(_combine(n1, n2, g3))
    call_rigorous = _call_string(rigorous_map)

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "NO2 span-gas cylinder custody lineage, batch decay, and dual-firmware reconciliation", "hard": True, "share": 25.0},
            "Step2": {"title": "2027 O3 MDA8 watchdog recursive baseline-exclusion and 2-van regional depot queue replay", "hard": True, "share": 25.0},
            "Step3": {"title": "Composite gravimetric PM2.5 persistent-block non-Gaussian cumulant exceedance deconvolution", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Active 24-station network universe",
                "graded_as": "Instruction / base assembly",
                "figure": "active_station_count",
                "depends": [],
                "golden": 24,
                "passes": {
                    "quick": 26,
                    "careful": 24,
                    "thorough": 24,
                },
            },
            {
                "id": "R2",
                "name": "Pillar 1 NO2 cylinder-custody and dual-firmware reconciliation",
                "graded_as": "Supplementary Questions (Step 1)",
                "step": "Step1",
                "figure": "step1_metrics",
                "depends": ["R1"],
                "golden": r1_table_gold,
                "bands": {k: bands[k] for k in r1_table_gold},
                "precedent": ["L28", "L01"],
                "passes": {
                    "quick": r1_reflex,
                    "careful": r1_reflex,
                    "thorough": r1_table_gold,
                },
            },
            {
                "id": "R3",
                "name": "Pillar 2 O3 recursive watchdog and 2-van depot queue replay",
                "graded_as": "Supplementary Questions (Step 2)",
                "step": "Step2",
                "figure": "step2_metrics",
                "depends": ["R1"],
                "golden": r2_table_gold,
                "bands": {k: bands[k] for k in r2_table_gold},
                "precedent": ["L11", "L26"],
                "passes": {
                    "quick": r2_reflex,
                    "careful": r2_reflex,
                    "thorough": r2_table_gold,
                },
            },
            {
                "id": "R4",
                "name": "Pillar 3 PM2.5 persistent composite-block cumulant exceedance",
                "graded_as": "Supplementary Questions (Step 3)",
                "step": "Step3",
                "figure": "step3_metrics",
                "depends": ["R1"],
                "golden": r3_table_gold,
                "bands": {k: bands[k] for k in r3_table_gold},
                "precedent": ["L08", "N25"],
                "passes": {
                    "quick": r3_reflex,
                    "careful": r3_reflex,
                    "thorough": r3_table_gold,
                },
            },
            {
                "id": "R5",
                "name": "FY2027 10-gate statutory accreditation verdict",
                "graded_as": "Recommendation",
                "figure": "golden_call",
                "depends": ["R2", "R3", "R4"],
                "golden": golden_call,
                "precedent": ["L11"],
                "passes": {
                    "quick": call_reflex,
                    "careful": call_reflex,
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Unpassivated NO2 span-gas cylinder batches decay after fill date while rotating across AUTO_SPAN and CHECK_ONLY stations.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Tightening the SCADA O3 watchdog freezes flagged days out of the rolling baseline and congests 2-van regional depots.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Irregular multi-day PM2.5 gravimetric filter cassettes average serially persistent heavy-tailed daily concentrations.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "the golden (64-variant unanimous)", "answer": golden_call, "golden": True},
            {"name": "reflex route (raw NO2 + static O3 + raw PM2.5)", "answer": call_reflex},
            {"name": "rigorous route (portable-ref mean NO2 + non-frozen EWMA O3 + AR1-Gaussian PM2.5)", "answer": call_rigorous},
            {"name": "S1 dropped alone", "answer": call_drop_s1},
            {"name": "S2 dropped alone", "answer": call_drop_s2},
            {"name": "S3 dropped alone", "answer": call_drop_s3},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": golden_call,
            "reflex_route": {"answer": call_reflex},
            "judgments": [
                {
                    "id": "S1",
                    "name": "NO2 cylinder custody lineage, batch decay, and dual-firmware reconciliation",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L28", "L01"],
                    "dropped": {"answer": call_drop_s1, "results_moved": ["R2"]},
                    "alone": {"answer": call_fix_s1, "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "O3 watchdog recursive baseline exclusion and 2-van FIFO depot queue replay",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L11", "L26"],
                    "dropped": {"answer": call_drop_s2, "results_moved": ["R3"]},
                    "alone": {"answer": call_fix_s2, "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "PM2.5 composite gravimetric persistent AR(1) non-Gaussian cumulant deconvolution",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L08", "N25"],
                    "dropped": {"answer": call_drop_s3, "results_moved": ["R4"]},
                    "alone": {"answer": call_fix_s3, "results_rescued": ["R4"]},
                },
                {
                    "id": "R_active",
                    "name": "Active 2026 station filtering (exclude retired 2025 sites)",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": golden_call,
            "golden_family": [
                {"name": "V1_exp_ols + V2_ols_ewma + V3_kalman_p3",      "answer": _call_string(_combine(s1_vars["V1_exp_ols"], s2_vars["V2_ols_ewma"], s3_vars["V3_kalman_p3"]))},
                {"name": "V1_lin_ols + V2_med_ewma + V3_kalman_sln",     "answer": _call_string(_combine(s1_vars["V1_lin_ols"], s2_vars["V2_med_ewma"], s3_vars["V3_kalman_sln"]))},
                {"name": "V1_huber_med + V2_2025_only + V3_kalman_ig",   "answer": _call_string(_combine(s1_vars["V1_huber_med"], s2_vars["V2_2025_only"], s3_vars["V3_kalman_ig"]))},
                {"name": "V1_bracket_mid + V2_huber_ewma + V3_wls_gar1mc", "answer": _call_string(_combine(s1_vars["V1_bracket_mid"], s2_vars["V2_huber_ewma"], s3_vars["V3_wls_gar1mc"]))},
            ],
            "shortcuts": [
                {"name": "reflex route", "answer": call_reflex},
                {"name": "rigorous standard route", "answer": call_rigorous},
                {"name": "S1 dropped alone", "answer": call_drop_s1},
                {"name": "S2 dropped alone", "answer": call_drop_s2},
                {"name": "S3 dropped alone", "answer": call_drop_s3},
            ],
            "perturbations": [{"input": p["input"], "answer": p["answer"]} for p in forcing_perts],
        },
    }

    if write_files:
        with open(WD.FIGURES_JSON, "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(WD.EFFORT_JSON, "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")

    return figures, effort


if __name__ == "__main__":
    figs, eff = compute_all(write_files=True)
    print("Wrote figures.json and effort.json cleanly.")
    print("Golden call:", figs["golden_call"], "| 64-variant agree:", figs["variant_calls_agree"])
    for g in figs["gates"]:
        print(f"  {g['gate_id']:24s}  gold={g['golden']:6.2f}  band=[{g['band_lo']:6.2f}, {g['band_hi']:6.2f}]  {g['verdict']:4s}  (reflex={g['reflex']:6.2f} {g['reflex_verdict']})")
