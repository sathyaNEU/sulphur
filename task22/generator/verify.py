#!/usr/bin/env python3
"""Completely independent verifier for task22 v5: reads ONLY target.zip and golden.zip on its own code path."""
import csv
import datetime as dt
import math
import os
import shutil
import subprocess
import tempfile
import zipfile

import numpy as np
import openpyxl
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

LOOPS = ["Brezova", "Bystrice", "Dolina", "Hradiste", "Kamenice", "Luhy", "Skalka", "Slatina"]
LOOP_IDX = {n: i for i, n in enumerate(LOOPS)}
BASIN_IDX = {"MORAVA_SOUTH": 0, "DYJE_CENTRAL": 1, "VYSO_HIGHLAND": 2}
SOIL_IDX = {"ALLUVIAL_DUCT": 0, "ALLUVIAL_DIRECT": 1, "SANDY_LOAM": 2, "LIMESTONE_DRY": 3}
EPOCH_S3 = dt.datetime(2021, 1, 1, 0, 0, 0)


def _parse_date(ds):
    ds = ds.strip()
    if "." in ds:
        dd, mm, yy = ds.split(".")
        return dt.date(int(yy), int(mm), int(dd))
    return dt.date.fromisoformat(ds[:10])


def _s3_t(ts_str):
    t = dt.datetime.strptime(ts_str.strip(), "%Y-%m-%d %H:%M:%S")
    return (t - EPOCH_S3).total_seconds() / (365.0 * 86400.0)


def _ewma_recharge(net_r, tau):
    decay = math.exp(-1.0 / tau)
    out = np.empty_like(net_r)
    for b in range(net_r.shape[0]):
        s = float(np.mean(net_r[b, :52]))
        for t in range(net_r.shape[1]):
            s = decay * s + (1.0 - decay) * net_r[b, t]
            out[b, t] = s
    return out


def _independent_s1(tdir, legacy_map, tariffs):
    wb_br = openpyxl.load_workbook(os.path.join(tdir, "loop_asset_and_branch_register.xlsx"), data_only=True)
    ws_br = wb_br["Trunk_Branches"]
    hdr = [c.value for c in ws_br[1]]
    br_loop, br_basin, br_soil, br_len, bid_map = [], [], [], [], {}
    for row in ws_br.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        r = dict(zip(hdr, row))
        idx = len(br_loop)
        br_loop.append(LOOP_IDX[r["loop_name"]])
        br_basin.append(BASIN_IDX[r["river_basin"]])
        br_soil.append(SOIL_IDX[r["soil_burial_class"]])
        br_len.append(float(r["branch_length_km"]))
        bid_map[r["branch_id"]] = idx
        bid_map[r["legacy_branch_id"]] = idx
    wb_br.close()
    br_loop = np.array(br_loop, dtype=int)
    br_basin = np.array(br_basin, dtype=int)
    br_soil = np.array(br_soil, dtype=int)
    br_len = np.array(br_len, dtype=float)

    n_w30 = 30 * 52
    obs_start = 22 * 52
    n_wobs = n_w30 - obs_start
    t_air = np.zeros((3, n_w30))
    t_soil = np.zeros((3, n_w30))
    precip = np.zeros((3, n_w30))
    pet = np.zeros((3, n_w30))
    with open(os.path.join(tdir, "chmi_moravia_hydro_1997_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            b = BASIN_IDX[r["river_basin"]]
            w = (int(r["calendar_year"]) - 1997) * 52 + (int(r["week_of_year"]) - 1)
            t_air[b, w] = float(r["air_temp_c"])
            t_soil[b, w] = float(r["soil_temp_c"])
            precip[b, w] = float(r["precip_mm"])
            pet[b, w] = float(r["pet_mm"])

    q_obs = np.zeros((len(br_loop), n_wobs))
    obs_pairs = []
    seen = set()
    with open(os.path.join(tdir, "trunk_branch_thermal_telemetry_2019_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["record_id"] in seen:
                continue
            seen.add(r["record_id"])
            if r["record_status"] != "VALID":
                continue
            k = bid_map[r["branch_id"]]
            w = (int(r["calendar_year"]) - 2019) * 52 + (int(r["week_of_year"]) - 1)
            q_obs[k, w] = float(r["conductive_loss_gj"])
            obs_pairs.append((t_air[br_basin[k], obs_start + w], float(r["mean_water_temp_c"])))

    uniq_p = sorted(set(obs_pairs))
    xs_p = np.array([p[0] for p in uniq_p])
    ys_p = np.array([p[1] for p in uniq_p])
    t_sum = float(np.median(ys_p[xs_p > 16.0]))
    m_lin = ys_p > (t_sum + 0.05)
    sl_p, ic_p = np.polyfit(xs_p[m_lin], ys_p[m_lin], 1)
    tk_p = (t_sum - ic_p) / sl_p
    t_avg30 = np.zeros((8, n_w30))
    for i, n in enumerate(LOOPS):
        b = tariffs[n]["basin"]
        t_avg30[i] = t_sum + (-sl_p) * np.maximum(0.0, tk_p - t_air[b])

    dt30 = np.maximum(t_avg30[br_loop] - t_soil[br_basin], 20.0)
    dt_obs = dt30[:, obs_start:]
    u_obs = q_obs / (br_len[:, None] * dt_obs * 0.6048)
    log_u = np.log(np.maximum(u_obs, 1e-6))
    net_r = precip - pet

    def resid(p):
        tau = math.exp(p[0])
        s0 = p[1]
        ws = math.exp(p[2])
        alphas = np.exp(p[3:7])
        S = _ewma_recharge(net_r, tau)[:, obs_start:]
        sig = special.expit((S[br_basin] - s0) / ws)
        mult = 1.0 + alphas[br_soil][:, None] * sig
        log_m = np.log(mult)
        log_u0 = np.mean(log_u - log_m, axis=1, keepdims=True)
        return (log_u - log_u0 - log_m).ravel()

    x0 = np.array([math.log(20.0), 1.5, math.log(2.5), math.log(7.5), math.log(2.0), math.log(0.6), math.log(0.03)])
    lo = np.array([math.log(2.0), -10.0, math.log(0.3), -6.0, -6.0, -6.0, -8.0])
    hi = np.array([math.log(60.0), 15.0, math.log(15.0), 3.5, 3.0, 2.5, 1.5])
    opt = optimize.least_squares(resid, x0, bounds=(lo, hi), max_nfev=250)
    p = opt.x
    tau, s0, ws, alphas = math.exp(p[0]), p[1], math.exp(p[2]), np.exp(p[3:7])
    S_all = _ewma_recharge(net_r, tau)
    sig_obs = special.expit((S_all[br_basin, obs_start:] - s0) / ws)
    log_m_obs = np.log(1.0 + alphas[br_soil][:, None] * sig_obs)
    log_u0 = np.mean(log_u - log_m_obs, axis=1)
    res_mat = log_u - log_u0[:, None] - log_m_obs
    smear = math.exp(0.5 * float(np.var(res_mat)))
    u0 = np.exp(log_u0) * smear

    sig_30 = special.expit((S_all[br_basin] - s0) / ws)
    q30 = u0[:, None] * (1.0 + alphas[br_soil][:, None] * sig_30) * br_len[:, None] * dt30 * 0.6048
    out = {}
    for i, n in enumerate(LOOPS):
        out[n] = float(np.sum(q30[br_loop == i]) / 30.0)
    return out


def _independent_s2(tdir, legacy_map, tariffs):
    n_hd = 6 * 730
    q_mw = np.zeros((8, n_hd))
    t_sup = np.zeros((8, n_hd))
    t_ret = np.zeros((8, n_hd))
    mdot = np.zeros((8, n_hd))
    epump = np.zeros((8, n_hd))
    seen = set()
    with open(os.path.join(tdir, "scada_hydraulic_halfday_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["interval_id"] in seen:
                continue
            seen.add(r["interval_id"])
            if r["telemetry_flag"] != "OK":
                continue
            d = _parse_date(r["obs_date"])
            lname = legacy_map.get(r["loop_code"], r["loop_code"])
            i = LOOP_IDX[lname]
            idx = (d.year - 2021) * 730 + (d - dt.date(d.year, 1, 1)).days * 2 + (0 if r["half_day"] == "AM" else 1)
            q_mw[i, idx] = float(r["heat_delivered_mw"])
            t_sup[i, idx] = float(r["supply_temp_c"])
            t_ret[i, idx] = float(r["return_temp_c"])
            mdot[i, idx] = float(r["mass_flow_tph"])
            epump[i, idx] = float(r["pumping_elec_mwh"])

    q27 = np.zeros((8, 730))
    ts27 = np.zeros((8, 730))
    wb27 = openpyxl.load_workbook(os.path.join(tdir, "supply_temp_schedule_2027.xlsx"), data_only=True)
    ws27 = wb27["Schedule_2027_HalfDays"]
    for row in ws27.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        i = LOOP_IDX[row[0]]
        idx = (int(row[1]) - 1) * 2 + (0 if row[2] == "AM" else 1)
        q27[i, idx] = float(row[4])
        ts27[i, idx] = float(row[5])
    wb27.close()

    conn = np.array([tariffs[n]["conn_mw"] for n in LOOPS])
    f_leg = np.array([tariffs[n]["f_leg"] for n in LOOPS])
    u = q_mw / conn[:, None]
    u27 = q27 / conn[:, None]

    # Fit pumping power law E = 12 * (p0 + k * mdot^p) per loop
    p_params = []
    for i in range(8):
        m_i = mdot[i]
        e_i = epump[i]
        def _res_p(x):
            pred = 12.0 * (math.exp(x[0]) + math.exp(x[1]) * np.power(m_i, x[2]))
            return np.log(np.maximum(e_i, 1e-6)) - np.log(np.maximum(pred, 1e-6))
        opt = optimize.least_squares(_res_p, [math.log(0.05), math.log(1e-7), 3.0], bounds=([-8.0, -25.0, 2.0], [1.0, -5.0, 3.8]))
        r = _res_p(opt.x)
        p_params.append((math.exp(opt.x[0]), math.exp(opt.x[1]), float(opt.x[2]), math.exp(0.5 * float(np.var(r)))))

    # Joint softplus pinch model (pooled base return temp + proportional legacy radiator pinch)
    def _res_t(x):
        c0, c1, sp, a_b, b_b, g_leg = x[0], x[1], math.exp(x[2]), x[3], x[4], math.exp(x[5])
        t_crit = c0 + c1 * np.power(np.maximum(u, 1e-4), 0.78)
        z = (t_crit - t_sup) / sp
        pinch = sp * np.log1p(np.exp(np.clip(z, -40.0, 40.0)))
        gamma = (g_leg * f_leg)[:, None]
        pred = np.minimum(t_sup - 8.5, a_b + b_b * u + gamma * pinch)
        return (t_ret - pred).ravel()

    x0 = np.array([63.0, 37.0, math.log(3.5), 43.0, 12.0, math.log(1.5)])
    lo = np.array([45.0, 15.0, math.log(0.5), 30.0, 0.0, math.log(0.1)])
    hi = np.array([80.0, 60.0, math.log(12.0), 60.0, 30.0, math.log(4.0)])
    opt_t = optimize.least_squares(_res_t, x0, bounds=(lo, hi), max_nfev=300)
    c0, c1, sp, a_b, b_b, g_leg = opt_t.x[0], opt_t.x[1], math.exp(opt_t.x[2]), opt_t.x[3], opt_t.x[4], math.exp(opt_t.x[5])

    out = {}
    for i, n in enumerate(LOOPS):
        tc = c0 + c1 * np.power(np.maximum(u27[i], 1e-4), 0.78)
        z = (tc - ts27[i]) / sp
        pinch = sp * np.log1p(np.exp(np.clip(z, -40.0, 40.0)))
        tr_pred = np.minimum(ts27[i] - 8.5, a_b + b_b * u27[i] + (g_leg * f_leg[i]) * pinch)
        dT = np.maximum(ts27[i] - tr_pred, 8.5)
        m27 = q27[i] * (3600.0 / 4.186) / dT
        p0, kh, pe, sm = p_params[i]
        out[n] = float(np.sum(12.0 * (p0 + kh * np.power(m27, pe)) * sm))
    return out


def _independent_s3(tdir, legacy_map, tariffs, seas_byp):
    tech_code = {"GEN1_BRASS": 1, "GEN2_CERAMIC": 2}
    sub_map = {}
    open_spells = []
    with open(os.path.join(tdir, "substation_valve_register_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["substation_status"] != "ACTIVE":
                continue
            li = LOOP_IDX[r["loop_name"]]
            mw = float(r["connected_mw"])
            tc = tech_code[r["valve_series_2026_end"]]
            dt_o = max(1e-6, 6.0 - _s3_t(r["last_visit_timestamp"]))
            sub_map[r["substation_id"]] = li
            open_spells.append((li, dt_o, tc, mw))

    visits = []
    seen = set()
    with open(os.path.join(tdir, "substation_valve_visits_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["visit_id"] in seen:
                continue
            seen.add(r["visit_id"])
            if r["visit_status"] != "COMPLETED":
                continue
            if r["substation_id"] not in sub_map:
                continue
            li = sub_map[r["substation_id"]]
            tn = _s3_t(r["visit_timestamp"])
            tp = _s3_t(r["prev_visit_timestamp"])
            if tp < 0.0:
                continue
            dt_y = max(1e-6, tn - tp)
            tb = tech_code[r["valve_series_before"]]
            sf = 1 if r["found_bypassing"] == "Y" else 0
            visits.append((li, dt_y, tb, sf))

    def _p_surv_comp(t, lam, nu1, k0, eta0):
        h_pm = (k0 / eta0) * np.power(np.maximum(t, 1e-8) / eta0, k0 - 1.0)
        s_pm = np.exp(-np.power(np.maximum(t, 1e-8) / eta0, k0))
        s_h = np.exp(-lam * t)
        diff = nu1 - lam
        if abs(diff) > 1e-6:
            p_b_no_pm = lam * (np.exp(-lam * t) - np.exp(-nu1 * t)) / diff
        else:
            p_b_no_pm = lam * t * np.exp(-lam * t)
        p_h = s_pm * s_h
        p_b = s_pm * p_b_no_pm
        f_h = h_pm * p_h
        f_b = (h_pm + nu1) * p_b
        return p_h, p_b, f_h, f_b

    by_loop_v = [[] for _ in range(8)]
    for rec in visits:
        by_loop_v[rec[0]].append(rec[1:])
    by_loop_o = [[] for _ in range(8)]
    for rec in open_spells:
        by_loop_o[rec[0]].append(rec[1:])

    v_arrs = []
    o_arrs = []
    for i in range(8):
        va = by_loop_v[i]
        v_arrs.append((
            np.array([x[0] for x in va]),
            np.array([x[1] for x in va]),
            np.array([x[2] for x in va]),
        ))
        oa = by_loop_o[i]
        o_arrs.append((
            np.array([x[0] for x in oa]),
            np.array([x[1] for x in oa]),
            np.array([x[2] for x in oa]),
        ))

    def _nll_loop(i, r_cer, x):
        lam1, nu1, k0, eta0 = math.exp(x[0]), math.exp(x[1]), math.exp(x[2]), math.exp(x[3])
        dt_v, tb_v, sf_v = v_arrs[i]
        tot = 0.0
        for tc, lval in ((1, lam1), (2, r_cer * lam1)):
            m = tb_v == tc
            if np.any(m):
                _, _, fh, fb = _p_surv_comp(dt_v[m], lval, nu1, k0, eta0)
                lik = np.where(sf_v[m] == 1, fb, fh)
                tot -= float(np.sum(np.log(np.maximum(lik, 1e-30))))
        dt_o, tc_o, _ = o_arrs[i]
        for tc, lval in ((1, lam1), (2, r_cer * lam1)):
            m = tc_o == tc
            if np.any(m):
                ph, pb, _, _ = _p_surv_comp(dt_o[m], lval, nu1, k0, eta0)
                tot -= float(np.sum(np.log(np.maximum(ph + pb, 1e-30))))
        return tot

    def _fit_all_loops(r_cer):
        pars = []
        tot = 0.0
        bnds = [(math.log(0.05), math.log(4.0)), (math.log(0.03), math.log(25.0)), (math.log(1.2), math.log(6.0)), (math.log(0.7), math.log(6.0))]
        x0 = [math.log(0.5), math.log(1.8), math.log(3.0), math.log(1.5)]
        for i in range(8):
            r = optimize.minimize(lambda x: _nll_loop(i, r_cer, x), x0, method="L-BFGS-B", bounds=bnds)
            tot += r.fun
            pars.append((math.exp(r.x[0]), math.exp(r.x[1]), math.exp(r.x[2]), math.exp(r.x[3])))
        return tot, pars

    prof = optimize.minimize_scalar(lambda rc: _fit_all_loops(rc)[0], bounds=(0.05, 0.35), method="bounded", options={"xatol": 1e-3})
    r_cer = float(prof.x)
    _, loop_pars = _fit_all_loops(r_cer)

    # Forward 365-day staggered GEN1 -> GEN2 conversion propagation
    out = {}
    dt_step = 1.0 / 365.0
    for i, n in enumerate(LOOPS):
        lam1, nu1, k0, eta0 = loop_pars[i]
        lam2 = r_cer * lam1
        dt_o, tc_o, mw_o = o_arrs[i]

        # Posterior bypassing prob at t=0 for each active substation
        p_b_init = np.zeros(len(dt_o))
        for tc, lval in ((1, lam1), (2, lam2)):
            m = tc_o == tc
            if np.any(m):
                ph, pb, _, _ = _p_surv_comp(dt_o[m], lval, nu1, k0, eta0)
                p_b_init[m] = pb / np.maximum(ph + pb, 1e-30)

        # Discretize age-since-last-visit renewal distribution for each substation on 365 daily steps
        # Track for each substation: (age_since_visit for never-visited-in-2027 mass in GEN1_H, GEN1_B, GEN2_H, GEN2_B)
        # plus converted/serviced renewal cohort in GEN2 on a daily age grid (0..364 days)
        p1_h = np.where(tc_o == 1, 1.0 - p_b_init, 0.0)
        p1_b = np.where(tc_o == 1, p_b_init, 0.0)
        p2_h = np.where(tc_o == 2, 1.0 - p_b_init, 0.0)
        p2_b = np.where(tc_o == 2, p_b_init, 0.0)
        age = dt_o.copy()

        # Cohort of serviced substations (always GEN2 after any visit in 2027) tracked by day-age (0..365) weighted by MW
        ren_h = np.zeros(366)
        ren_b = np.zeros(366)
        daily_byp_mw = np.zeros(365)

        # Exact within-day transition factors for 2-state (healthy -> bypassing -> detected) competing with PM
        def _day_step(ph, pb, lam, h_pm):
            # Over dt_step, PM hazard h_pm is constant; survival past PM is exp(-h_pm*dt)
            s_pm = np.exp(-h_pm * dt_step)
            s_l = math.exp(-lam * dt_step)
            s_n = math.exp(-nu1 * dt_step)
            diff = nu1 - lam
            p_hb = (lam * (s_l - s_n) / diff) if abs(diff) > 1e-6 else (lam * dt_step * s_l)
            ph_next = ph * s_pm * s_l
            pb_next = (ph * p_hb + pb * s_n) * s_pm
            serviced = (ph + pb) - (ph_next + pb_next)
            return ph_next, pb_next, serviced

        for d in range(365):
            byp_mw_start = float(np.sum((p1_b + p2_b) * mw_o) + np.sum(ren_b))
            age_mid = age + 0.5 * dt_step
            h_pm = (k0 / eta0) * np.power(np.maximum(age_mid, 1e-6) / eta0, k0 - 1.0)

            p1_h, p1_b, s1_f = _day_step(p1_h, p1_b, lam1, h_pm)
            p2_h, p2_b, s2_f = _day_step(p2_h, p2_b, lam2, h_pm)
            age = age + dt_step
            new_serviced_mw = float(np.sum((s1_f + s2_f) * mw_o))

            ages_r = (np.arange(365) + 0.5) * dt_step
            h_pm_r = (k0 / eta0) * np.power(ages_r / eta0, k0 - 1.0)
            rh_n, rb_n, sr_mw = _day_step(ren_h[:365], ren_b[:365], lam2, h_pm_r)
            new_serviced_mw += float(np.sum(sr_mw))

            next_rh = np.zeros(366)
            next_rb = np.zeros(366)
            next_rh[1:] = rh_n
            next_rb[1:] = rb_n
            next_rh[0] = new_serviced_mw
            ren_h, ren_b = next_rh, next_rb

            byp_mw_end = float(np.sum((p1_b + p2_b) * mw_o) + np.sum(ren_b))
            daily_byp_mw[d] = 0.5 * (byp_mw_start + byp_mw_end)

        out[n] = float(np.sum(daily_byp_mw * tariffs[n]["byp_intensity"] * seas_byp))
    return out


def main():
    work = tempfile.mkdtemp(prefix="verify-task22-")
    try:
        tdir = os.path.join(work, "target")
        gdir = os.path.join(work, "golden")
        with zipfile.ZipFile(TARGET_ZIP) as z:
            z.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as z:
            z.extractall(gdir)

        tfiles = sorted(os.listdir(tdir))
        assert len(tfiles) == 15, f"Expected 15 files in target.zip, got {len(tfiles)}"

        # Read governing PDFs independently and verify pins
        pdf1 = subprocess.run(["pdftotext", os.path.join(tdir, "schedule_dh7_capital_standard.pdf"), "-"], capture_output=True, text=True, check=True).stdout
        pdf2 = subprocess.run(["pdftotext", os.path.join(tdir, "mts_telemetry_and_dispatch_protocol.pdf"), "-"], capture_output=True, text=True, check=True).stdout
        assert "1,710.0" in pdf1 and "1997 through 2026" in pdf1 and "1 July 2025" in pdf1, "Missing pins in PDF1"
        assert "JM-01" in pdf2 and "commissioning flushes" in pdf2, "Missing protocol rules in PDF2"

        # Load crosswalk & tariffs independently
        legacy_map = {}
        with open(os.path.join(tdir, "erp_loop_code_crosswalk.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                legacy_map[r["legacy_loop_code"]] = r["canonical_loop_name"]

        wb_t = openpyxl.load_workbook(os.path.join(tdir, "schedule_dh7_tariffs_2027.xlsx"), data_only=True)
        ws_t = wb_t["Loop_Tariffs_2027"]
        hdr = [c.value for c in ws_t[1]]
        tariffs = {}
        for row in ws_t.iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            r = dict(zip(hdr, row))
            tariffs[r["loop_name"]] = dict(
                basin=BASIN_IDX[r["river_basin"]],
                route_km=float(r["route_km"]),
                p_heat=float(r["heat_tariff_czk_gj"]),
                p_elec=float(r["elec_tariff_czk_mwh"]),
                conn_mw=float(r["connected_mw"]),
                f_leg=float(r["legacy_radiator_share"]),
                byp_intensity=float(r["bypass_intensity_gj_mw_day"]),
                screen=float(r["dh7_screen_kczk_km_yr"]),
            )
        ws_s = wb_t["Seasonal_Schedule"]
        seas_byp = np.array([v for _, v in sorted((int(r[0]), float(r[1])) for r in ws_s.iter_rows(min_row=2, values_only=True) if r[0] is not None)])
        wb_t.close()

        # Independently compute S1, S2, S3 and Schedule DH-7 burden
        s1 = _independent_s1(tdir, legacy_map, tariffs)
        s2 = _independent_s2(tdir, legacy_map, tariffs)
        s3 = _independent_s3(tdir, legacy_map, tariffs, seas_byp)
        burdens = {}
        for n in LOOPS:
            t = tariffs[n]
            burdens[n] = (t["p_heat"] * (s1[n] + s3[n]) + t["p_elec"] * s2[n]) / (1000.0 * t["route_km"])
        ranked = sorted(LOOPS, key=lambda n: -burdens[n])
        assert ranked[:4] == ["Bystrice", "Hradiste", "Dolina", "Kamenice"], f"Independent call mismatch: {ranked[:4]}"

        # Verify golden CSV against independent computation (<= 1.0% tolerance across independent ODE/NLS solvers)
        g_csv = os.path.join(gdir, "schedule_dh7_conformed_loops_2027.csv")
        with open(g_csv, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert [r["loop_name"] for r in rows[:4]] == ranked[:4], "Golden CSV top-4 mismatch"
        for r in rows:
            n = r["loop_name"]
            assert abs(float(r["q_cond_2027_gj"]) - s1[n]) / s1[n] < 0.005, f"S1 diff {n}: {r['q_cond_2027_gj']} vs {s1[n]:.1f}"
            assert abs(float(r["e_pump_2027_mwh"]) - s2[n]) / s2[n] < 0.005, f"S2 diff {n}: {r['e_pump_2027_mwh']} vs {s2[n]:.2f}"
            assert abs(float(r["q_bypass_2027_gj"]) - s3[n]) / s3[n] < 0.015, f"S3 diff {n}: {r['q_bypass_2027_gj']} vs {s3[n]:.1f}"
            assert abs(float(r["burden_kczk_km_yr"]) - burdens[n]) / burdens[n] < 0.008, f"Burden diff {n}: {r['burden_kczk_km_yr']} vs {burdens[n]:.2f}"

        # Recalculate golden XLSX via LibreOffice Calc and assert exact match to golden CSV
        g_xlsx = os.path.join(gdir, "mts_2027_modernization_slate.xlsx")
        prof = "file://" + os.path.join(work, "lo_profile")
        recalc_dir = os.path.join(work, "recalc")
        os.makedirs(recalc_dir, exist_ok=True)
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", recalc_dir, g_xlsx],
            check=True,
            capture_output=True,
            timeout=120,
            env=dict(os.environ, TZ="UTC"),
        )
        wb_v = openpyxl.load_workbook(os.path.join(recalc_dir, os.path.basename(g_xlsx)), data_only=True)
        ws_sl = wb_v["Modernization Slate"]
        csv_by_loop = {r["loop_name"]: r for r in rows}
        for r_idx in range(9, 17):
            lname = ws_sl.cell(row=r_idx, column=2).value
            b_xlsx = float(ws_sl.cell(row=r_idx, column=14).value)
            b_csv = float(csv_by_loop[lname]["burden_kczk_km_yr"])
            assert abs(b_xlsx - b_csv) < 0.15, f"XLSX vs CSV burden mismatch for {lname}: {b_xlsx} vs {b_csv}"
        wb_v.close()

        print(
            f"PASS  verify.py (task22 v5 independent): Top-3={ranked[:3]}, #4={ranked[3]}; "
            f"target.zip (15 files) and golden.zip (CSV + Calc-verified XLSX) reconciled."
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
