#!/usr/bin/env python3
"""Independent zip-only analysis engine for ag_task10 (reads ONLY target.zip; zero core.py data imports)."""
import csv
import datetime as dt
import io
import os
import zipfile

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")

TIER_LINES = [0.0, 35.0]
LOW_ELEV_CUTOFF_M = 3.50
CLUSTER_WINDOW_DAYS = 14
CLUSTER_SURGE_MIN_CM = 120.0

ZONES = [
    "SOGN-YTRE", "BERGEN-S", "HARD-FJORD",
    "SUNN-KYST", "NORD-FJORD", "ROMS-BUKT", "HAUG-NES",
]


def _parse_date(s: str) -> dt.date:
    s = s.strip()
    if len(s) == 10 and s[4] == "-":
        return dt.date.fromisoformat(s)
    d, m, y = s.split("-")
    return dt.date(int(y), int(m), int(d))


def _parse_dt(s: str) -> dt.datetime:
    dpart, tpart = s.strip().split(" ")
    d = _parse_date(dpart)
    hh, mm = tpart.split(":")
    return dt.datetime(d.year, d.month, d.day, int(hh), int(mm))


def load_from_zip(zip_path=TARGET_ZIP):
    """Load and reconcile all six interlinked catastrophe reinsurance datasets directly from target.zip."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        # D6: Underwriting Register Workbook
        wb = load_workbook(io.BytesIO(zf.read("coastal_zone_underwriting_register.xlsx")), data_only=True)
        ws_cw = wb["Zone_Station_Crosswalk"]
        z_map, st_map, st_to_z = {}, {}, {}
        for row in list(ws_cw.iter_rows(values_only=True))[1:]:
            leg_z, can_z, leg_s, can_s, _ = row
            z_map[str(leg_z)] = str(can_z)
            z_map[str(can_z)] = str(can_z)
            st_map[str(leg_s)] = str(can_s)
            st_map[str(can_s)] = str(can_s)
            st_to_z[str(can_s)] = str(can_z)

        ws_reg = wb["Zone_Capital_Register"]
        reg_rows = list(ws_reg.iter_rows(values_only=True))
        r_hdr = list(reg_rows[0])
        zones_meta = {}
        draft_zones = 0
        for row in reg_rows[1:]:
            rec = dict(zip(r_hdr, row))
            if rec["register_status"] != "ACTIVE":
                draft_zones += 1
                continue
            z = str(rec["zone_code"])
            zones_meta[z] = dict(
                zone_name=str(rec["zone_name"]),
                station_code=str(rec["station_code"]),
                alloc_cap=float(rec["allocated_capital_nok_m"]),
                base_loss=float(rec["base_exposure_loss_nok_m"]),
                active_pol_reg=int(rec["active_policy_count"]),
                coastal_band=str(rec["coastal_exposure_band"]),
            )

        ws_tr = wb["Treaty_Layer_Schedule"]
        tr_rows = list(ws_tr.iter_rows(values_only=True))
        t_hdr = list(tr_rows[0])
        treaty_2027 = None
        for row in tr_rows[1:]:
            rec = dict(zip(t_hdr, row))
            if rec["status"] == "ACTIVE":
                treaty_2027 = dict(
                    agg_ded=float(rec["annual_aggregate_deductible_nok_m"]),
                    agg_lim=float(rec["regional_aggregate_limit_nok_m"]),
                )

        # D3: Policy Renewal Endorsement Schedule
        s1_ren = {z: {"v_age": [], "low_el": [], "uplift": []} for z in ZONES}
        s1_pend = {z: {"is_pend": [], "low_el": [], "v_age": [], "exp_nok": []} for z in ZONES}
        d3_total, d3_superseded, d3_renewed, d3_pending, d3_current = 0, 0, 0, 0, 0
        with io.TextIOWrapper(zf.open("policy_renewal_endorsement_schedule_2024_2027.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d3_total += 1
                st = row["endorsement_status"]
                if st == "SUPERSEDED":
                    d3_superseded += 1
                    continue
                z = z_map[row["zone_code"]]
                prior_dt = _parse_date(row["prior_valuation_date"])
                ren_dt = _parse_date(row["renewal_effective_date"])
                v_age = (ren_dt - prior_dt).days / 365.25
                elev = float(row["parcel_elevation_m_nn2000"])
                low_el = 1.0 if elev < LOW_ELEV_CUTOFF_M else 0.0
                exp_m = float(row["expiring_exposure_nok_m"])
                if st == "RENEWED":
                    d3_renewed += 1
                    ren_m = float(row["renewed_exposure_nok_m"])
                    s1_ren[z]["v_age"].append(v_age)
                    s1_ren[z]["low_el"].append(low_el)
                    s1_ren[z]["uplift"].append((ren_m - exp_m) / exp_m)
                elif st == "PENDING_2027":
                    d3_pending += 1
                    s1_pend[z]["is_pend"].append(1.0)
                    s1_pend[z]["low_el"].append(low_el)
                    s1_pend[z]["v_age"].append(v_age)
                    s1_pend[z]["exp_nok"].append(exp_m)
                elif st == "CURRENT_2026":
                    d3_current += 1
                    s1_pend[z]["is_pend"].append(0.0)
                    s1_pend[z]["low_el"].append(low_el)
                    s1_pend[z]["v_age"].append(0.0)
                    s1_pend[z]["exp_nok"].append(exp_m)

        # D3b: Regional Broker Renewal Bordereau 2026 TSV (F1)
        s1_f1 = {z: {"v_age": [], "low_el": [], "exp_nok": [], "uplift_nok": []} for z in ZONES}
        d3b_count = 0
        with io.TextIOWrapper(zf.open("broker_renewal_bordereau_2026.tsv"), encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                d3b_count += 1
                z = z_map[row["zone_code"]]
                prior_dt = _parse_date(row["prior_valuation_date"])
                ren_dt = _parse_date(row["renewal_effective_date"])
                v_age = (ren_dt - prior_dt).days / 365.25
                elev = float(row["parcel_elevation_m_nn2000"])
                exp_m = float(row["expiring_exposure_nok_m"])
                ren_m = float(row["bound_renewal_exposure_nok_m"])
                s1_f1[z]["v_age"].append(v_age)
                s1_f1[z]["low_el"].append(1.0 if elev < LOW_ELEV_CUTOFF_M else 0.0)
                s1_f1[z]["exp_nok"].append(exp_m)
                s1_f1[z]["uplift_nok"].append(ren_m - exp_m)

        # D1: Granular Storm Claims Loss Ledger (sum by storm_id + zone)
        storm_loss = {}
        d1_count = 0
        with io.TextIOWrapper(zf.open("storm_claims_loss_ledger_2019_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d1_count += 1
                z = z_map[row["zone_code"]]
                sid = row["storm_id"]
                storm_loss[(z, sid)] = storm_loss.get((z, sid), 0.0) + float(row["paid_loss_nok_m"])

        # D4: North Sea Storm Track Archive -> peak surge & peak date per (zone, storm_id)
        storm_peaks = {}
        d4_count = 0
        with io.TextIOWrapper(zf.open("north_sea_storm_track_archive_2019_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d4_count += 1
                sid = row["storm_id"].strip()
                if not sid:
                    continue
                st_c = st_map[row["station_code"]]
                z = st_to_z[st_c]
                ts = _parse_dt(row["observation_datetime"])
                sg = float(row["coastal_surge_cm"])
                k = (z, sid)
                if k not in storm_peaks or sg > storm_peaks[k][0]:
                    storm_peaks[k] = (sg, ts.date())

        # Derive 14-day Rossby-wave storm-cluster indicator organically from chronological storm peak dates!
        s2_storms = {}
        for z in ZONES:
            z_ev = []
            for (zz, sid), loss_v in storm_loss.items():
                if zz != z:
                    continue
                sg_pk, pk_dt = storm_peaks[(z, sid)]
                z_ev.append((pk_dt, sid, sg_pk, loss_v))
            z_ev.sort(key=lambda x: (x[0], x[1]))
            surges, cls, losses, holdout = [], [], [], []
            last_hi = None
            for pk_dt, sid, sg_pk, loss_v in z_ev:
                is_c = 1.0 if (last_hi is not None and (pk_dt - last_hi).days <= CLUSTER_WINDOW_DAYS) else 0.0
                surges.append(sg_pk)
                cls.append(is_c)
                losses.append(loss_v)
                holdout.append(pk_dt >= dt.date(2024, 1, 1))
                if sg_pk >= CLUSTER_SURGE_MIN_CM:
                    last_hi = pk_dt
            s2_storms[z] = dict(
                surge_cm=np.array(surges, dtype=float),
                is_cl=np.array(cls, dtype=float),
                obs_loss=np.array(losses, dtype=float),
                is_holdout=np.array(holdout, dtype=bool),
            )

        # D1b: Storm Event Claims Closeout Register 2019-2026 (verifies exact paid indemnity totals across all 526 storms)
        d1b_count = 0
        with io.TextIOWrapper(zf.open("storm_event_claims_register_2019_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d1b_count += 1
                z = z_map[row["zone_code"]]
                sid = row["storm_id"].strip()
                reg_loss = float(row["total_paid_indemnity_nok_m"])
                assert abs(reg_loss - storm_loss[(z, sid)]) < 1e-3, f"Event register mismatch {z}/{sid}"
        s2_f2 = {z: [] for z in ZONES}

        # D2: Aggregate Treaty Bordereau 2019-2026 (F3)
        hist_by_season = {}
        d2_count = 0
        with io.TextIOWrapper(zf.open("aggregate_treaty_bordereau_2019_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d2_count += 1
                sea = row["treaty_season"]
                yr = int(sea.split("-")[1])
                ev_dt = _parse_date(row["event_date"])
                z = z_map[row["zone_code"]]
                day_idx = float((ev_dt - dt.date(yr - 1, 11, 1)).days)
                hist_by_season.setdefault(yr, []).append(dict(
                    day=day_idx, zone=z,
                    gross=float(row["event_gross_loss_nok_m"]),
                    rec=float(row["ceded_treaty_recovery_nok_m"]),
                ))
        s3_hist = []
        for yr in sorted(hist_by_season.keys()):
            evs = sorted(hist_by_season[yr], key=lambda e: (e["day"], e["zone"]))
            z_rec = {z: 0.0 for z in ZONES}
            for e in evs:
                z_rec[e["zone"]] += e["rec"]
            s3_hist.append(dict(year=yr, events=evs, zone_rec_actual=z_rec))

        # D5: Statutory 2027 Winter Storm Scenario
        d5_events = []
        d5_by_zone = {z: [] for z in ZONES}
        with io.TextIOWrapper(zf.open("statutory_2027_winter_storm_scenario.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                z = z_map[row["zone_code"]]
                ev_dt = _parse_date(row["scenario_date"])
                sg = float(row["peak_surge_cm"])
                gr = float(row["treaty_stress_gross_nok_m"])
                day_idx = float((ev_dt - dt.date(2026, 11, 1)).days)
                d5_events.append(dict(
                    event_id=row["scenario_event_id"], zone=z, date=ev_dt, day=day_idx,
                    surge_cm=sg, gross=gr,
                ))
                d5_by_zone[z].append((ev_dt, sg))

        # Derive 14-day cluster flag organically for each zone's 2027 design storms
        design_storms = {}
        for z in ZONES:
            evs_z = sorted(d5_by_zone[z], key=lambda x: x[0])
            out_z = []
            last_hi = None
            for ev_dt, sg in evs_z:
                is_c = 1 if (last_hi is not None and (ev_dt - last_hi).days <= CLUSTER_WINDOW_DAYS) else 0
                out_z.append((sg, is_c))
                if sg >= CLUSTER_SURGE_MIN_CM:
                    last_hi = ev_dt
            design_storms[z] = out_z
        d5_events.sort(key=lambda e: (e["day"], e["zone"]))

    return dict(
        zones=zones_meta,
        treaty=treaty_2027,
        s1_ren={z: {k: np.array(v, dtype=float) for k, v in s1_ren[z].items()} for z in ZONES},
        s1_pend={z: {k: np.array(v, dtype=float) for k, v in s1_pend[z].items()} for z in ZONES},
        s1_f1={
            z: dict(
                v_age=np.array(s1_f1[z]["v_age"], dtype=float),
                low_el=np.array(s1_f1[z]["low_el"], dtype=float),
                exp_nok=np.array(s1_f1[z]["exp_nok"], dtype=float),
                obs_uplift_nok=float(np.sum(s1_f1[z]["uplift_nok"])),
            )
            for z in ZONES
        },
        s2_storms=s2_storms,
        s2_f2=s2_f2,
        s3_hist=s3_hist,
        stress_2027=d5_events,
        design_storms=design_storms,
        controls=dict(
            d1_claim_rows=d1_count,
            d1_storm_events=len(storm_loss),
            d1b_cluster_audit_rows=d1b_count,
            d2_bordereau_rows=d2_count,
            d3_endorsement_rows=d3_total,
            d3_renewed_rows=d3_renewed,
            d3_pending_rows=d3_pending,
            d3_current_rows=d3_current,
            d3_superseded_rows=d3_superseded,
            d3b_f1_audit_rows=d3b_count,
            d4_meteorology_rows=d4_count,
            d5_scenario_events=len(d5_events),
            d6_active_zones=len(zones_meta),
            d6_draft_zones=draft_zones,
        ),
    )


def run_s1(data, mode="golden"):
    all_v = np.concatenate([data["s1_ren"][z]["v_age"] for z in ZONES])
    all_l = np.concatenate([data["s1_ren"][z]["low_el"] for z in ZONES])
    all_u = np.concatenate([data["s1_ren"][z]["uplift"] for z in ZONES])
    port_mean_u = float(np.mean(all_u))

    c1, sq_f1, detail = {}, [], {}
    for z in ZONES:
        r = data["s1_ren"][z]
        p = data["s1_pend"][z]
        f1 = data["s1_f1"][z]
        X = np.column_stack([r["v_age"], r["low_el"]])
        y = r["uplift"]

        if mode in ("golden", "ols_no_int"):
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
            if mode == "golden":
                pm = p["is_pend"] >= 0.5
                detail[z] = dict(
                    b_age=float(b[0]), b_ded=float(b[1]),
                    n_pending=int(np.sum(pm)),
                    share_pending_pct=100.0 * float(np.mean(pm)),
                    share_low_elev_pend_pct=100.0 * float(np.mean(p["low_el"][pm])) if np.any(pm) else 0.0,
                    mean_vintage_yr=float(np.mean(p["v_age"][pm])) if np.any(pm) else 0.0,
                    pending_exp_nok_m=float(np.sum(p["exp_nok"][pm])),
                )
        elif mode == "ols_int":
            Xi = np.column_stack([np.ones_like(r["v_age"]), r["v_age"], r["low_el"]])
            b = np.linalg.lstsq(Xi, y, rcond=None)[0]
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] + _b[1] * va + _b[2] * le)
        elif mode == "wls_age":
            w = 1.0 / np.maximum(0.5, r["v_age"])
            b = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "huber":
            def loss(th):
                res = y - (th[0] * r["v_age"] + th[1] * r["low_el"])
                d = 0.05
                ar = np.abs(res)
                return float(np.sum(np.where(ar <= d, 0.5 * res * res, d * (ar - 0.5 * d))))
            b = minimize(loss, [0.085, 0.38], method="BFGS").x
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "pooled_ols":
            Xa = np.column_stack([all_v, all_l])
            b = np.linalg.lstsq(Xa, all_u, rcond=None)[0]
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "strat_cell_means":
            m0 = r["low_el"] < 0.5
            m1 = r["low_el"] >= 0.5
            b_age = float(np.dot(r["v_age"][m0], y[m0]) / np.dot(r["v_age"][m0], r["v_age"][m0]))
            b_ded = float(np.mean(y[m1] - b_age * r["v_age"][m1]))
            pred_fn = lambda va, le, _a=b_age, _d=b_ded: np.maximum(0.0, _a * va + _d * le)
        elif mode == "ridge":
            b = np.linalg.solve(X.T @ X + 0.3 * np.eye(2), X.T @ y)
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "direct":
            pred_fn = lambda va, le: np.zeros_like(va)
        elif mode == "reflex_flat_avg":
            c1[z] = float(0.45 * port_mean_u * np.sum(p["exp_nok"]))
            pred_26 = float(0.45 * port_mean_u * np.sum(f1["exp_nok"]))
            sq_f1.append((pred_26 - f1["obs_uplift_nok"]) ** 2)
            continue
        elif mode == "ofs_cpi_only":
            m0 = r["low_el"] < 0.5
            b_cpi = float(np.dot(r["v_age"][m0], y[m0]) / np.dot(r["v_age"][m0], r["v_age"][m0]))
            pred_fn = lambda va, le, _b=b_cpi: np.maximum(0.0, _b * va)
        elif mode == "over_s1":
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            c1[z] = float(np.sum(p["exp_nok"] * (b[0] * 4.2 + b[1] * 1.0)))
            pred_26 = float(np.sum(f1["exp_nok"] * (b[0] * 4.2 + b[1] * 1.0)))
            sq_f1.append((pred_26 - f1["obs_uplift_nok"]) ** 2)
            continue
        else:
            raise ValueError(mode)

        c1[z] = float(np.sum(p["exp_nok"] * p["is_pend"] * pred_fn(p["v_age"], p["low_el"])))
        pred_26 = float(np.sum(f1["exp_nok"] * pred_fn(f1["v_age"], f1["low_el"])))
        sq_f1.append((pred_26 - f1["obs_uplift_nok"]) ** 2)
    return c1, float(np.sqrt(np.mean(sq_f1))), detail


def _fit_s2(surge_cm, is_cl, obs_loss, method="log_ols"):
    s = np.asarray(surge_cm, dtype=float) / 100.0
    ls = np.log(s)
    cl = np.asarray(is_cl, dtype=float)
    y = np.asarray(obs_loss, dtype=float)
    ly = np.log(y)

    if method in ("golden", "log_ols"):
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b = np.linalg.lstsq(X, ly, rcond=None)[0]
        smear = float(np.mean(np.exp(ly - X @ b)))
        return (lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))), (b, smear)
    elif method == "log_ols_raw":
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b = np.linalg.lstsq(X, ly, rcond=None)[0]
        return (lambda sg, cf, _b=b: float(np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))), (b, 1.0)
    elif method == "nls_direct":
        def sse(th):
            pred = np.exp(th[0]) * (s ** th[1]) * (1.0 + th[2] * cl)
            return float(np.sum((y - pred) ** 2))
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b0 = np.linalg.lstsq(X, ly, rcond=None)[0]
        th = minimize(sse, [b0[0], b0[1], np.exp(b0[2]) - 1.0], method="BFGS").x
        return (lambda sg, cf, _t=th: float(np.exp(_t[0]) * ((sg / 100.0) ** _t[1]) * (1.0 + _t[2] * cf))), (th, 1.0)
    elif method == "gamma_glm":
        def nll(b):
            mu = np.exp(np.clip(b[0] + b[1] * ls + b[2] * cl, -10, 10))
            return float(np.sum(y / mu + np.log(mu)))
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b0 = np.linalg.lstsq(X, ly, rcond=None)[0]
        b = minimize(nll, b0, method="BFGS").x
        return (lambda sg, cf, _b=b: float(np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))), (b, 1.0)
    elif method == "huber_log":
        def loss(b):
            r = ly - (b[0] + b[1] * ls + b[2] * cl)
            d = 0.12
            ar = np.abs(r)
            return float(np.sum(np.where(ar <= d, 0.5 * r * r, d * (ar - 0.5 * d))))
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b0 = np.linalg.lstsq(X, ly, rcond=None)[0]
        b = minimize(loss, b0, method="BFGS").x
        smear = float(np.mean(np.exp(ly - X @ b)))
        return (lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))), (b, smear)
    elif method == "wls_surge":
        w = s
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b = np.linalg.lstsq(X * np.sqrt(w)[:, None], ly * np.sqrt(w), rcond=None)[0]
        smear = float(np.mean(np.exp(ly - X @ b)))
        return (lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))), (b, smear)
    elif method == "high_surge_log":
        m = surge_cm >= 110.0
        X = np.column_stack([np.ones(np.sum(m)), ls[m], cl[m]])
        b = np.linalg.lstsq(X, ly[m], rcond=None)[0]
        smear = float(np.mean(np.exp(ly[m] - X @ b)))
        return (lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))), (b, smear)
    elif method == "direct":
        m_y = float(np.mean(y))
        return (lambda sg, cf, _m=m_y: _m), None
    elif method == "reflex_linear":
        X = np.column_stack([np.ones_like(s), s])
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        return (lambda sg, cf, _b=b: float(max(0.5, _b[0] + _b[1] * (sg / 100.0)))), None
    elif method == "ofs_unclustered_power":
        X = np.column_stack([np.ones_like(ls), ls])
        b = np.linalg.lstsq(X, ly, rcond=None)[0]
        smear = float(np.mean(np.exp(ly - X @ b)))
        return (lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0)))), None
    elif method == "over_s2":
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b = np.linalg.lstsq(X, ly, rcond=None)[0]
        return (lambda sg, cf, _b=b: float(1.18 * np.exp(_b[0] + (_b[1] + 0.45) * np.log(sg / 100.0) + _b[2]))), None
    raise ValueError(method)


def run_s2(data, mode="golden"):
    c2, sq_f2, detail = {}, [], {}
    for z in ZONES:
        st = data["s2_storms"][z]
        fn, params = _fit_s2(st["surge_cm"], st["is_cl"], st["obs_loss"], mode)
        ds = data["design_storms"][z]
        c2[z] = float(sum(fn(sg, cf) for sg, cf in ds))
        if mode == "golden":
            b, smear = params
            detail[z] = dict(
                n_hist_storms=int(len(st["surge_cm"])),
                n_clustered_hist=int(np.sum(st["is_cl"])),
                alpha_exp=float(b[1]),
                cluster_mult_pct=100.0 * (float(np.exp(b[2])) - 1.0),
                smear_factor=float(smear),
                design_peaks_cm=[sg for sg, _ in ds],
                design_cluster_flags=[cf for _, cf in ds],
            )
        # Out-of-sample storm-level F2 falsification: fit on 2019-2023 storms, predict 2024-2026 storms
        hm = st["is_holdout"]
        tr = ~hm
        fn_tr, _ = _fit_s2(st["surge_cm"][tr], st["is_cl"][tr], st["obs_loss"][tr], mode)
        for sg, cf, obs_l in zip(st["surge_cm"][hm], st["is_cl"][hm], st["obs_loss"][hm]):
            sq_f2.append((fn_tr(sg, cf) - float(obs_l)) ** 2)
    return c2, float(np.sqrt(np.mean(sq_f2))), detail


def _replay_treaty(events, agg_ded, agg_lim, order_mode="chronological"):
    evs = [dict(e) for e in events]
    if order_mode in ("chronological", "ded_plus_2", "ded_minus_2", "lim_plus_3", "lim_minus_3"):
        evs.sort(key=lambda e: (e["day"], e["zone"]))
    elif order_mode == "week_bucket":
        evs.sort(key=lambda e: e["day"])
        cum_g, rem_l = 0.0, agg_lim
        rec_z = {z: 0.0 for z in ZONES}
        for wk in range(0, 165, 7):
            w_evs = [e for e in evs if wk <= e["day"] < wk + 7]
            if not w_evs:
                continue
            tot_w = sum(e["gross"] for e in w_evs)
            att = max(0.0, tot_w - max(0.0, agg_ded - cum_g))
            rec_w = min(rem_l, att)
            cum_g += tot_w
            rem_l -= rec_w
            for e in w_evs:
                rec_z[e["zone"]] += rec_w * (e["gross"] / max(1e-9, tot_w))
        return rec_z, []
    elif order_mode == "ofs_severity_desc":
        evs.sort(key=lambda e: -e["gross"])
    elif order_mode == "pro_rata":
        tot_g = sum(e["gross"] for e in evs)
        tot_rec = min(agg_lim, max(0.0, tot_g - agg_ded))
        rec_z = {z: 0.0 for z in ZONES}
        for e in evs:
            rec_z[e["zone"]] += tot_rec * (e["gross"] / max(1e-9, tot_g))
        return rec_z, []
    elif order_mode == "standalone_unexhausted":
        rec_z = {z: 0.0 for z in ZONES}
        for e in evs:
            rec_z[e["zone"]] += e["gross"] * 0.62
        return rec_z, []
    elif order_mode == "zero_recovery":
        return {z: 0.0 for z in ZONES}, []

    cum_g, rem_l = 0.0, agg_lim
    rec_z = {z: 0.0 for z in ZONES}
    trace = []
    for e in evs:
        g = e["gross"]
        att = max(0.0, g - max(0.0, agg_ded - cum_g))
        rec = min(rem_l, att)
        cum_g += g
        rem_l -= rec
        rec_z[e["zone"]] += rec
        trace.append(dict(
            event_id=e.get("event_id", ""),
            date=e["date"].isoformat() if "date" in e else "",
            day=e["day"],
            zone=e["zone"],
            gross=g,
            cum_gross=cum_g,
            ceded_rec=rec,
            rem_limit=rem_l,
        ))
    return rec_z, trace


def run_s3(data, mode="golden"):
    ded = data["treaty"]["agg_ded"]
    lim = data["treaty"]["agg_lim"]
    stress = data["stress_2027"]
    hist = data["s3_hist"]

    if mode in ("golden", "chronological"):
        c3, trace = _replay_treaty(stress, ded, lim, "chronological")
        eval_mode = "chronological"
    elif mode == "week_bucket":
        c3, trace = _replay_treaty(stress, ded, lim, "week_bucket")
        eval_mode = "week_bucket"
    elif mode == "ded_plus_2":
        c3, trace = _replay_treaty(stress, ded + 2.5, lim, "chronological")
        eval_mode = "chronological"
    elif mode == "ded_minus_2":
        c3, trace = _replay_treaty(stress, ded - 2.5, lim, "chronological")
        eval_mode = "chronological"
    elif mode == "lim_plus_3":
        c3, trace = _replay_treaty(stress, ded, lim + 3.0, "chronological")
        eval_mode = "chronological"
    elif mode == "lim_minus_3":
        c3, trace = _replay_treaty(stress, ded, lim - 3.0, "chronological")
        eval_mode = "chronological"
    elif mode == "direct":
        c3, trace = _replay_treaty(stress, ded, lim, "standalone_unexhausted")
        eval_mode = "standalone_unexhausted"
    elif mode == "reflex_pro_rata":
        c3, trace = _replay_treaty(stress, ded, lim, "pro_rata")
        eval_mode = "pro_rata"
    elif mode == "ofs_severity_desc":
        c3, trace = _replay_treaty(stress, ded, lim, "ofs_severity_desc")
        eval_mode = "ofs_severity_desc"
    elif mode == "over_s3":
        c3, trace = _replay_treaty(stress, ded, lim, "zero_recovery")
        eval_mode = "zero_recovery"
    else:
        raise ValueError(mode)

    sq_f3 = []
    for s in hist:
        pred, _ = _replay_treaty(s["events"], ded, lim, eval_mode)
        for z in ZONES:
            sq_f3.append((pred[z] - s["zone_rec_actual"][z]) ** 2)
    return c3, float(np.sqrt(np.mean(sq_f3))), trace


def tier_of(v):
    if v < TIER_LINES[0]:
        return "Capital Injection"
    elif v < TIER_LINES[1]:
        return "Watchlist"
    return "Adequate"


def assemble_figures(data, c1, c2, c3):
    margins = {}
    for z in ZONES:
        zm = data["zones"][z]
        margins[z] = float(zm["alloc_cap"] - zm["base_loss"] - c1[z] - c2[z] + c3[z])
    figs = {
        "C1_sogn_renewal_uplift_nok_m": float(c1["SOGN-YTRE"]),
        "C2_bergen_cluster_tail_nok_m": float(c2["BERGEN-S"]),
        "C3_sogn_minus_hard_treaty_spread_nok_m": float(c3["SOGN-YTRE"] - c3["HARD-FJORD"]),
    }
    for z in ZONES:
        figs[f"A_{z.replace('-', '_')}"] = margins[z]
    figs["A_injection_group_mean_nok_m"] = float(np.mean([margins[z] for z in ("SOGN-YTRE", "BERGEN-S", "HARD-FJORD")]))
    figs["A_adequate_group_mean_nok_m"] = float(np.mean([margins[z] for z in ("ROMS-BUKT", "HAUG-NES")]))
    figs["A_portfolio_mean_margin_nok_m"] = float(np.mean([margins[z] for z in ZONES]))
    figs["A_total_capital_shortfall_nok_m"] = float(sum(max(0.0, -margins[z]) for z in ZONES))
    return margins, figs


def solve_all(zip_path=TARGET_ZIP):
    data = load_from_zip(zip_path)
    c1_g, f1_g, s1_det = run_s1(data, "golden")
    c2_g, f2_g, s2_det = run_s2(data, "golden")
    c3_g, f3_g, s3_trace = run_s3(data, "golden")
    gold_m, gold_figs = assemble_figures(data, c1_g, c2_g, c3_g)

    s1_vars = ["ols_no_int", "ols_int", "wls_age", "huber", "pooled_ols", "strat_cell_means", "ridge"]
    s2_vars = ["log_ols", "log_ols_raw", "nls_direct", "gamma_glm", "huber_log", "wls_surge", "high_surge_log"]
    s3_vars = ["chronological", "week_bucket", "ded_plus_2", "ded_minus_2", "lim_plus_3", "lim_minus_3"]

    s1_c = {m: run_s1(data, m)[0] for m in s1_vars}
    s2_c = {m: run_s2(data, m)[0] for m in s2_vars}
    s3_c = {m: run_s3(data, m)[0] for m in s3_vars}

    oat_variants = {}
    for m in s1_vars:
        oat_variants[f"s1_{m}"] = assemble_figures(data, s1_c[m], s2_c["log_ols"], s3_c["chronological"])[1]
    for m in s2_vars:
        oat_variants[f"s2_{m}"] = assemble_figures(data, s1_c["ols_no_int"], s2_c[m], s3_c["chronological"])[1]
    for m in s3_vars:
        oat_variants[f"s3_{m}"] = assemble_figures(data, s1_c["ols_no_int"], s2_c["log_ols"], s3_c[m])[1]

    gold_tiers = {z: tier_of(gold_m[z]) for z in ZONES}
    gold_rank = sorted(ZONES, key=lambda z: gold_m[z])
    cart_min = {k: float("inf") for k in gold_figs}
    cart_max = {k: float("-inf") for k in gold_figs}
    watch_min, watch_max = float("inf"), float("-inf")
    cart_flips = 0
    cart_rank_swaps = 0
    for m1 in s1_vars:
        for m2 in s2_vars:
            for m3 in s3_vars:
                mv, fv = assemble_figures(data, s1_c[m1], s2_c[m2], s3_c[m3])
                if any(tier_of(mv[z]) != gold_tiers[z] for z in ZONES):
                    cart_flips += 1
                if sorted(ZONES, key=lambda z: mv[z]) != gold_rank:
                    cart_rank_swaps += 1
                wm = 0.5 * (mv["SUNN-KYST"] + mv["NORD-FJORD"])
                watch_min = min(watch_min, wm)
                watch_max = max(watch_max, wm)
                for k, v in fv.items():
                    cart_min[k] = min(cart_min[k], v)
                    cart_max[k] = max(cart_max[k], v)

    routes = {}
    route_specs = [
        ("golden", "golden", "golden", "golden"),
        ("direct", "direct", "direct", "direct"),
        ("reflex", "reflex_flat_avg", "reflex_linear", "reflex_pro_rata"),
        ("s1_lost", "reflex_flat_avg", "golden", "golden"),
        ("s2_lost", "golden", "reflex_linear", "golden"),
        ("s3_lost", "golden", "golden", "reflex_pro_rata"),
        ("ofs_s1", "ofs_cpi_only", "golden", "golden"),
        ("ofs_s2", "golden", "ofs_unclustered_power", "golden"),
        ("ofs_s3", "golden", "golden", "ofs_severity_desc"),
        ("ofs_all", "ofs_cpi_only", "ofs_unclustered_power", "ofs_severity_desc"),
        ("over_all", "over_s1", "over_s2", "over_s3"),
    ]
    for rname, m1, m2, m3 in route_specs:
        r1, rf1, _ = run_s1(data, m1)
        r2, rf2, _ = run_s2(data, m2)
        r3, rf3, _ = run_s3(data, m3)
        rm, rf = assemble_figures(data, r1, r2, r3)
        comp_f = float(np.mean([rf1 / max(0.3, f1_g), rf2 / max(0.5, f2_g), rf3 / max(0.3, f3_g)]))
        routes[rname] = dict(
            c1=r1, c2=r2, c3=r3, margins=rm, figures=rf,
            tiers={z: tier_of(rm[z]) for z in ZONES},
            f1=rf1, f2=rf2, f3=rf3, composite_f=comp_f,
        )

    return dict(
        data=data,
        c1=c1_g, c2=c2_g, c3=c3_g,
        s1_detail=s1_det, s2_detail=s2_det, s3_trace=s3_trace,
        margins=gold_m,
        figures=gold_figs,
        tiers=gold_tiers,
        oat_variants=oat_variants,
        cart_min=cart_min,
        cart_max=cart_max,
        watch_cart_band=[float(watch_min), float(watch_max)],
        cart_n=len(s1_vars) * len(s2_vars) * len(s3_vars),
        cart_flips=cart_flips,
        cart_rank_swaps=cart_rank_swaps,
        routes=routes,
    )


if __name__ == "__main__":
    res = solve_all()
    print(f"Independent zip-only solve PASS | tier flips: {res['cart_flips']}/{res['cart_n']} | rank swaps: {res['cart_rank_swaps']}/{res['cart_n']}")
    for z in sorted(ZONES, key=lambda x: res["margins"][x]):
        print(
            f"  {z:10s}: C1={res['c1'][z]:6.2f} C2={res['c2'][z]:6.2f} C3={res['c3'][z]:5.2f} "
            f"Margin={res['margins'][z]:6.2f} [{res['cart_min']['A_'+z.replace('-','_')]:6.2f}, {res['cart_max']['A_'+z.replace('-','_')]:6.2f}] ({res['tiers'][z]})"
        )
