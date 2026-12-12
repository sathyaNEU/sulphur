#!/usr/bin/env python3
"""
task22/generator/verify.py
==========================
100% independent verifier: ZERO imports from task22/generator/.
Reads ONLY task22/target.zip, task22/golden.zip, task22/submission.md,
and task22/prompt.txt. Independently conforms the operational extracts,
recomputes all 24 subsystem figures (E1..E4 x 6 districts), all 6 district
totals, and all 6 window assignments, and asserts exact parity against the
golden CSV inside golden.zip and submission.md.
"""
import csv
import math
import os
import sys
import tempfile
import zipfile

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
DISTRICTS = ["Kajaani", "Kokkola", "Kuopio", "Oulu", "Rovaniemi", "Vaasa"]
GRADE_MAP = {"G1_HEALTHY": 0, "G2_WATCH": 1, "G3_DEGRADED": 2, "G4_CRITICAL": 3}


def _clean_csv(path, id_col, has_status=True):
    df = pd.read_csv(path)
    if has_status and "export_batch" in df.columns:
        is_r = df["export_batch"].astype(str).str.endswith("_RETRY").to_numpy(dtype=int)
        df = df.loc[np.argsort(is_r, kind="mergesort")]
    df = df.drop_duplicates(subset=[id_col], keep="first").copy()
    if has_status and "record_status" in df.columns:
        df = df[df["record_status"].astype(str).str.strip().str.upper() == "VALID"].copy()
    if "district" in df.columns:
        df["district"] = df["district"].astype(str).str.strip().str.title()
    return df.reset_index(drop=True)


def _parse_dt(series):
    s = series.astype(str).str.strip()
    is_fin = s.str.contains(r"\.", regex=True)
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    if (~is_fin).any():
        out.loc[~is_fin] = pd.to_datetime(s.loc[~is_fin], format="%Y-%m-%d")
    if is_fin.any():
        out.loc[is_fin] = pd.to_datetime(s.loc[is_fin], format="%d.%m.%Y")
    return out


def _indep_e1(tdir, outlook):
    s = _clean_csv(os.path.join(tdir, "xfmr_scada_provisional_2023_2026.csv"), "episode_id")
    r = _clean_csv(os.path.join(tdir, "xfmr_engineer_postmortem_2023_2026.csv"), "review_id")
    f = _clean_csv(os.path.join(tdir, "xfmr_fiber_blind_audit_2023_2026.csv"), "fiber_audit_id")
    m = s.merge(r[["episode_id", "reviewed_outage_mwh"]], on="episode_id", how="left")
    m = m.merge(f[["episode_id", "fiber_verified_mwh"]], on="episode_id", how="left")
    out = {}
    for d in DISTRICTS:
        sub = m[m["district"] == d]
        mp = sub["substation_class"].astype(str).str.strip().to_numpy() == "FIBER_PILOT"
        ml = ~mp
        mla = ml & sub["reviewed_outage_mwh"].notna().to_numpy()
        sc = sub["provisional_scada_mwh"].to_numpy(float)
        rv = sub["reviewed_outage_mwh"].to_numpy(float)
        fb = sub["fiber_verified_mwh"].to_numpy(float)
        xp, yp = np.log(fb[mp] / sc[mp]), np.log(rv[mp] / sc[mp])
        Xp = np.column_stack([np.ones_like(xp), xp])
        b = np.linalg.lstsq(Xp, yp, rcond=None)[0]
        k = float(b[1])
        s2r = float(np.sum((yp - Xp @ b) ** 2) / (len(xp) - 2))
        yla = np.log(rv[mla] / sc[mla])
        mu_l = float(np.mean(yla)) / k
        var_l = max((float(np.var(yla, ddof=1)) - s2r) / (k * k), 0.0)
        out[d] = (float(np.sum(fb[mp])) + float(np.sum(sc[ml])) * math.exp(mu_l + 0.5 * var_l)) / 4.0 * float(outlook[d]["xfmr_load_scale_2028"])
    return out


def _indep_e2(tdir):
    reg = _clean_csv(os.path.join(tdir, "conductor_span_register.csv"), "span_id", has_status=False)
    pan = _clean_csv(os.path.join(tdir, "conductor_span_panel_2021_2026.csv"), "panel_record_id")
    bus = _clean_csv(os.path.join(tdir, "busbar_angle_telemetry_2021_2026.csv"), "telemetry_id")
    is_m = bus["unit_code"].astype(str).str.strip().str.lower() == "mrad"
    bus["deg"] = np.where(is_m, bus["measured_angle_raw"].to_numpy(float) * (180.0 / (1000.0 * math.pi)), bus["measured_angle_raw"].to_numpy(float))
    ba = bus.groupby("span_id", as_index=False).agg(mdeg=("deg", "mean"), nom=("nominal_tap_ref_deg", "first"))
    ba["r"] = (ba["mdeg"] - ba["nom"]) / 10.0
    reg = reg.merge(ba[["span_id", "r"]], on="span_id", how="left")
    pan = pan.merge(ba[["span_id", "r"]], on="span_id", how="left")
    dmap = {d: i for i, d in enumerate(DISTRICTS)}

    def Xmat(df, is28=False):
        di = df["district"].map(dmap).to_numpy(int)
        D = np.zeros((len(di), len(DISTRICTS)))
        D[np.arange(len(di)), di] = 1.0
        kv = (df["voltage_kv"].to_numpy(float) > 150.0).astype(float)
        ag = df["conductor_age_2026"].to_numpy(float) + 2.0 if is28 else df["conductor_age"].to_numpy(float)
        ln = np.log(df["length_km"].to_numpy(float))
        sh = df["planned_dispatch_shift_2028_pct"].to_numpy(float) if is28 else df["dispatch_shift_pct"].to_numpy(float)
        rv = df["r"].to_numpy(float)
        return np.column_stack([D, kv, ag, ln, rv * sh, np.abs(sh)]), di

    Xtr, _ = Xmat(pan, False)
    ly = np.log(pan["forced_outage_mwh"].to_numpy(float))
    b = np.linalg.lstsq(Xtr, ly, rcond=None)[0]
    sm = float(np.mean(np.exp(ly - Xtr @ b)))
    Xte, di28 = Xmat(reg, True)
    pr = np.exp(Xte @ b) * sm
    return {d: float(np.sum(pr[di28 == i])) for i, d in enumerate(DISTRICTS)}


def _indep_e3(tdir, outlook):
    bh = _clean_csv(os.path.join(tdir, "breaker_annual_cohorts_2022_2025.csv"), "cohort_row_id")
    bf = _clean_csv(os.path.join(tdir, "breaker_fleet_2026_12.csv"), "breaker_id", has_status=False)
    bp = _clean_csv(os.path.join(tdir, "breaker_switching_pulse_log_2022_2026.csv"), "pulse_id")
    bp["dt"] = _parse_dt(bp["event_date"])
    et = bp["event_type"].astype(str).str.strip()
    k = ["breaker_id", "event_year"]
    lcs = bp[et == "CONTACT_DRESS_SERVICE"].groupby(k)["dt"].max().rename("lcs")
    lss = bp[et == "SPRING_RECHARGE_SERVICE"].groupby(k)["dt"].max().rename("lss")
    bp = bp.merge(lcs, on=k, how="left").merge(lss, on=k, how="left")
    pc = (et == "FAULT_CLEAR_TRIP") & (bp["lcs"].isna() | (bp["dt"] > bp["lcs"]))
    ps = ((et == "FAULT_CLEAR_TRIP") | (et == "LINE_SWITCH_OP")) & (bp["lss"].isna() | (bp["dt"] > bp["lss"]))
    bp["ac"] = np.where(pc, bp["interrupt_ka"].to_numpy(float), 0.0)
    bp["as_"] = np.where(ps, bp["cycle_count"].to_numpy(float), 0.0)
    agg = bp.groupby(k, as_index=False).agg(ac=("ac", "sum"), as_=("as_", "sum"))
    h = bh.merge(agg, left_on=["breaker_id", "cohort_year"], right_on=k, how="left").fillna({"ac": 0.0, "as_": 0.0})
    f26 = bf.merge(agg[agg["event_year"] == 2026], on="breaker_id", how="left").fillna({"ac": 0.0, "as_": 0.0})
    dmap = {d: i for i, d in enumerate(DISTRICTS)}

    def Xb(df, is26=False):
        di = df["district"].map(dmap).to_numpy(int)
        D = np.zeros((len(di), len(DISTRICTS)))
        D[np.arange(len(di)), di] = 1.0
        ag = df["breaker_age_2026"].to_numpy(float) + 2.0 if is26 else df["breaker_age"].to_numpy(float)
        hv = (df["duty_class"].astype(str).str.strip() == "HEAVY_FAULT").astype(float).to_numpy()
        return np.column_stack([D, df["depot_wear_snapshot"].to_numpy(float), df["ac"].to_numpy(float), df["as_"].to_numpy(float), ag, hv]), di

    Xtr, _ = Xb(h, False)
    y = h["next_yr_failure_mwh"].to_numpy(float)
    p = Xtr.shape[1]
    b = np.zeros(p)
    b[0] = math.log(max(float(np.mean(y)), 1e-4))
    reg = np.eye(p) * 1e-4
    reg[0, 0] = 0.0
    for _ in range(25):
        mu = np.exp(np.clip(Xtr @ b, -8.0, 8.0))
        step = np.linalg.solve((Xtr.T * mu) @ Xtr + reg + 1e-9 * np.eye(p), Xtr.T @ (y - mu) - reg @ b)
        b = b + step
        if np.max(np.abs(step)) < 1e-7:
            break
    Xte, di26 = Xb(f26, True)
    mu28 = np.exp(np.clip(Xte @ b, -8.0, 8.0))
    return {d: float(np.sum(mu28[di26 == i]) * float(outlook[d]["breaker_duty_scale_2028"])) for i, d in enumerate(DISTRICTS)}


def _indep_e4(tdir, outlook):
    jh = _clean_csv(os.path.join(tdir, "cable_joint_cohorts_2022_2025.csv"), "inspection_cohort_id")
    j26 = _clean_csv(os.path.join(tdir, "cable_joint_inspections_2026.csv"), "inspection_2026_id")
    qc = ["q1_grade", "q2_grade", "q3_grade", "q4_grade"]
    Yh = np.column_stack([jh[c].map(GRADE_MAP).to_numpy(int) for c in qc])
    mh = jh["next_yr_outage_mwh"].to_numpy(float)

    def emat(eps):
        E = np.full((4, 4), eps / 3.0)
        np.fill_diagonal(E, 1.0 - eps)
        return E

    codes = Yh[:, 0] * 64 + Yh[:, 1] * 16 + Yh[:, 2] * 4 + Yh[:, 3]
    uc, cnt = np.unique(codes, return_counts=True)
    y0, y1, y2, y3 = (uc // 64) % 4, (uc // 16) % 4, (uc // 4) % 4, uc % 4
    cf = cnt.astype(float)
    C = np.zeros((4, 4))
    for t in range(3):
        np.add.at(C, (Yh[:, t], Yh[:, t + 1]), 1.0)
    P = 0.5 * (C / C.sum(axis=1, keepdims=True)) + 0.5 * np.array([[0.90, 0.09, 0.01, 0.00], [0.01, 0.87, 0.11, 0.01], [0.00, 0.01, 0.86, 0.13], [0.00, 0.00, 0.01, 0.99]])
    P /= P.sum(axis=1, keepdims=True)
    pi1 = np.bincount(Yh[:, 0], minlength=4).astype(float) / len(Yh)
    eps = 0.03
    for _ in range(30):
        E = emat(eps)
        a0 = pi1[None, :] * E[:, y0].T
        a1 = (a0 @ P) * E[:, y1].T
        a2 = (a1 @ P) * E[:, y2].T
        a3 = (a2 @ P) * E[:, y3].T
        lk = np.maximum(np.sum(a3, axis=1, keepdims=True), 1e-300)
        b3 = np.ones_like(a3)
        b2 = (b3 * E[:, y3].T) @ P.T
        b1 = (b2 * E[:, y2].T) @ P.T
        b0 = (b1 * E[:, y1].T) @ P.T
        g0, g1, g2, g3 = (a0 * b0) / lk, (a1 * b1) / lk, (a2 * b2) / lk, (a3 * b3) / lk
        pi1 = (cf @ g0) / np.sum(cf)
        xi = np.zeros((4, 4))
        for a_t, b_np, y_np in [(a0, b1, y1), (a1, b2, y2), (a2, b3, y3)]:
            xi += (((cf[:, None] / lk) * a_t).T @ (b_np * E[:, y_np].T)) * P
        P = xi / np.maximum(xi.sum(axis=1, keepdims=True), 1e-12)
        mt = sum(np.dot(cf, g[np.arange(len(uc)), yv]) for g, yv in [(g0, y0), (g1, y1), (g2, y2), (g3, y3)])
        eps = float(np.clip(1.0 - mt / (4.0 * np.sum(cf)), 0.002, 0.35))
    Eh = emat(eps)
    a3 = (((pi1[None, :] * Eh[:, y0].T @ P) * Eh[:, y1].T @ P) * Eh[:, y2].T @ P) * Eh[:, y3].T
    lut = np.zeros((256, 4))
    lut[uc] = a3 / np.maximum(np.sum(a3, axis=1, keepdims=True), 1e-300)
    mu_z = np.maximum(np.linalg.lstsq(lut[codes], mh, rcond=None)[0], 0.001)

    out = {}
    for d in DISTRICTS:
        sub = j26[j26["district"] == d]
        Y = np.column_stack([sub[c].map(GRADE_MAP).to_numpy(int) for c in qc])
        cd = Y[:, 0] * 64 + Y[:, 1] * 16 + Y[:, 2] * 4 + Y[:, 3]
        u2, c2 = np.unique(cd, return_counts=True)
        v0, v1, v2, v3 = (u2 // 64) % 4, (u2 // 16) % 4, (u2 // 4) % 4, u2 % 4
        c2f = c2.astype(float)

        def unpack(th):
            z = np.array([th[0], th[1], th[2], 0.0])
            z -= np.max(z)
            pr = np.exp(z)
            pr /= np.sum(pr)
            ep = 0.005 + 0.695 / (1.0 + math.exp(-float(np.clip(th[3], -12, 12))))
            return pr, ep

        def nll(th):
            pr, ep = unpack(th)
            E = emat(ep)
            aa = (((pr[None, :] * E[:, v0].T @ P) * E[:, v1].T @ P) * E[:, v2].T @ P) * E[:, v3].T
            return -float(np.dot(c2f, np.log(np.maximum(np.sum(aa, axis=1), 1e-300))))

        res = minimize(nll, np.array([0.0, 0.0, 0.0, math.log((0.35 - 0.005) / 0.35)]), method="BFGS")
        pr, ep = unpack(res.x)
        E = emat(ep)
        aa = (((pr[None, :] * E[:, v0].T @ P) * E[:, v1].T @ P) * E[:, v2].T @ P) * E[:, v3].T
        post = aa / np.maximum(np.sum(aa, axis=1, keepdims=True), 1e-300)
        out[d] = float(np.dot(c2f @ post, mu_z) * float(outlook[d]["joint_exposure_scale_2028"]))
    return out


def verify(task_dir=TASK_DIR):
    tz = os.path.join(task_dir, "target.zip")
    gz = os.path.join(task_dir, "golden.zip")
    sub = open(os.path.join(task_dir, "submission.md"), encoding="utf-8").read()
    prompt = open(os.path.join(task_dir, "prompt.txt"), encoding="utf-8").read()
    assert len(prompt.strip()) > 50, "prompt empty"

    with tempfile.TemporaryDirectory() as td:
        tdir = os.path.join(td, "target")
        gdir = os.path.join(td, "golden")
        with zipfile.ZipFile(tz) as z:
            z.extractall(tdir)
        with zipfile.ZipFile(gz) as z:
            z.extractall(gdir)

        df_out = pd.read_csv(os.path.join(tdir, "district_asset_outlook_2028.csv"))
        outlook = df_out.set_index("district").to_dict(orient="index")
        e1 = _indep_e1(tdir, outlook)
        e2 = _indep_e2(tdir)
        e3 = _indep_e3(tdir, outlook)
        e4 = _indep_e4(tdir, outlook)

        csv_p = os.path.join(gdir, "pohjanmaa_2028_overhaul_schedule.csv")
        rows = {r["district"]: r for r in csv.DictReader(open(csv_p, encoding="utf-8"))}
        assert set(rows.keys()) == set(DISTRICTS)

        for d in DISTRICTS:
            tot = e1[d] + e2[d] + e3[d] + e4[d]
            win = "Spring 2028" if tot >= 620.0 else ("Autumn 2028" if tot >= 420.0 else "Defer 2029")
            r = rows[d]
            assert abs(float(r["e1_xfmr_thermal_mwh"]) - e1[d]) < 0.02, f"{d} E1 mismatch"
            assert abs(float(r["e2_conductor_sag_mwh"]) - e2[d]) < 0.02, f"{d} E2 mismatch"
            assert abs(float(r["e3_breaker_switching_mwh"]) - e3[d]) < 0.02, f"{d} E3 mismatch"
            assert abs(float(r["e4_cable_joint_mwh"]) - e4[d]) < 0.02, f"{d} E4 mismatch"
            assert abs(float(r["projected_total_mwh_yr"]) - tot) < 0.02, f"{d} total mismatch"
            assert r["overhaul_window_2028"] == win, f"{d} window mismatch: {r['overhaul_window_2028']} != {win}"
            assert f"{tot:.2f}" in sub, f"{d} total {tot:.2f} missing from submission.md"

    print("INDEPENDENT VERIFIER PASS: all 24 subsystem figures, 6 totals, 6 calls, golden.zip CSV, and submission.md verified.")


if __name__ == "__main__":
    verify(TASK_DIR)
