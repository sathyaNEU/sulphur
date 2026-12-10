#!/usr/bin/env python3
"""task38/generator/results.py: Read ONLY task38/target/, conform all Layer-1 mess
(hub crosswalk, mixed dates, deduplication, APPROVED_2027 plan, and a1-b5 staging shard
reconciliation while excluding out-of-scope b7/b8/card/ATM distractors), compute every
golden figure, 64-variant battery, hurried/direct/rigorous/cutoff/generous/hedge/OFS
route, native-unit falsification diagnostics F1-F3, b5/date-diff/DKK-weight/CIF ablations,
and emit task38/generator/figures.json and task38/generator/effort.json from the exact
same computed objects.
"""
import csv
import datetime as dt
import json
import math
import os
import re
import sys
import numpy as np
import openpyxl
from scipy.integrate import quad
from scipy.optimize import minimize
from scipy.stats import gamma as sp_gamma

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core         # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
HUBS = WD.HUBS

ISO_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
DK_RE = re.compile(r"^(\d{2})-(\d{2})-(\d{4})$")


def parse_date(s):
    t = (s or "").strip()
    m = ISO_RE.match(t)
    if m:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = DK_RE.match(t)
    if m:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    raise ValueError(f"Bad date: {s!r}")


def parse_utc(s):
    t = (s or "").strip()
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    return dt.datetime.fromisoformat(t).astimezone(dt.timezone.utc)


def read_plan_workbook(target_dir):
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["plan_xlsx"]), data_only=True)
    # 1. Crosswalk
    ws_cw = wb["hub_code_crosswalk"]
    cw_rows = list(ws_cw.iter_rows(values_only=True))
    cw_hdr = list(cw_rows[0])
    legacy_to_canon = {}
    hub_names = {}
    for row in cw_rows[1:]:
        d = dict(zip(cw_hdr, row))
        legacy_to_canon[str(d["legacy_hub_code"]).strip()] = str(d["canonical_hub_code"]).strip()
        hub_names[str(d["canonical_hub_code"]).strip()] = str(d["hub_name"]).strip()

    # 2. Binding APPROVED_2027 plan
    ws_pl = wb["clearing_plan_2027"]
    pl_rows = list(ws_pl.iter_rows(values_only=True))
    pl_hdr = list(pl_rows[0])
    plan_2027 = {}
    draft_2026 = {}
    for row in pl_rows[1:]:
        d = dict(zip(pl_hdr, row))
        st = str(d["plan_status"]).strip()
        h = str(d["hub_code"]).strip()
        rec = {
            "vol_bn": float(d["projected_cleared_vol_dkk_bn"]),
            "d27": int(d["planned_app_disputes_2027"]),
            "w27": int(d["planned_active_pkyc_wallets_2027"]),
        }
        if st == "APPROVED_2027":
            plan_2027[h] = rec
        elif st == "DRAFT_2026":
            draft_2026[h] = rec

    # 3. Approved 2027 operating schedule (freeze days vs normal days)
    ws_op = wb["ops_schedule_2027"]
    op_rows = list(ws_op.iter_rows(values_only=True))
    op_hdr = list(op_rows[0])
    freeze_days_2027 = set()
    for row in op_rows[1:]:
        d = dict(zip(op_hdr, row))
        if str(d["plan_status"]).strip() == "APPROVED_2027" and str(d["event_category"]).strip() == "STATUTORY_CLOSE_FREEZE":
            sd = parse_date(str(d["start_date"]))
            ed = parse_date(str(d["end_date"]))
            cur = sd
            while cur <= ed:
                freeze_days_2027.add(cur)
                cur += dt.timedelta(days=1)

    days_2027_freeze = len(freeze_days_2027)
    days_2027_norm = 365 - days_2027_freeze
    return legacy_to_canon, hub_names, plan_2027, draft_2026, days_2027_norm, days_2027_freeze


def canon_hub(code, cw):
    c = (code or "").strip()
    return cw.get(c, c)


def load_ops_freeze_dates(target_dir):
    fz_dates = set()
    with open(os.path.join(target_dir, F["ops_cal"]), "r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["event_category"].strip() == "STATUTORY_CLOSE_FREEZE":
                sd = parse_date(row["start_date"])
                ed = parse_date(row["end_date"])
                cur = sd
                while cur <= ed:
                    fz_dates.add(cur)
                    cur += dt.timedelta(days=1)
    return fz_dates


def load_step1_from_target(target_dir, cw, include_b5=True):
    """Read TM alerts (+ companion b5 shard when include_b5=True), FIU inquiries, and ops calendar."""
    fz_dates = load_ops_freeze_dates(target_dir)
    all_dates = [dt.date(2024, 1, 1) + dt.timedelta(days=i) for i in range(WD.HIST_N_DAYS)]
    date_to_idx = {d: i for i, d in enumerate(all_dates)}
    is_freeze = np.array([1 if d in fz_dates else 0 for d in all_dates], dtype=int)

    # Read main TM alerts and deduplicate on episode_ref
    tm_seen = {}
    tm_raw_rows = 0
    with open(os.path.join(target_dir, F["tm_alerts"]), "r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tm_raw_rows += 1
            eref = row["episode_ref"].strip()
            if eref not in tm_seen:
                tm_seen[eref] = {
                    "hub": canon_hub(row["hub_code"], cw),
                    "date": parse_date(row["alert_date"]),
                    "dkk": float(row["estimated_chain_dkk"]),
                    "disp": row["disposition_status"].strip(),
                }

    # Layer-1 ETL reconciliation: ingest skipped dwell-buffer shard b5 (commercial scope only)
    b5_added_all = 0
    b5_added_conf = 0
    if include_b5:
        a1_keys = set()
        with open(os.path.join(target_dir, F["drop_a1"]), "r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if row["rail_scope"].strip() == "COMMERCIAL_INSTANT_RAIL":
                    a1_keys.add((row["clearing_batch_key"].strip(), row["episode_ref"].strip()))
        with open(os.path.join(target_dir, F["drop_b5"]), "r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if row["rail_scope"].strip() != "COMMERCIAL_INSTANT_RAIL":
                    continue
                key = (row["clearing_batch_key"].strip(), row["episode_ref"].strip())
                eref = row["episode_ref"].strip()
                if key in a1_keys and eref not in tm_seen:
                    b5_added_all += 1
                    disp = row["disposition_status"].strip()
                    if disp == "CONFIRMED_AML_STRUCTURING":
                        b5_added_conf += 1
                    tm_seen[eref] = {
                        "hub": canon_hub(row["hub_code"], cw),
                        "date": parse_date(row["alert_date"]),
                        "dkk": float(row["estimated_chain_dkk"]),
                        "disp": disp,
                    }

    # Read FIU correspondent inquiries and deduplicate on episode_ref (keeping confirmed)
    fiu_seen = {}
    fiu_raw_rows = 0
    with open(os.path.join(target_dir, F["fiu_rfis"]), "r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            fiu_raw_rows += 1
            eref = row["episode_ref"].strip()
            if eref not in fiu_seen:
                fiu_seen[eref] = {
                    "hub": canon_hub(row["hub_code"], cw),
                    "date": parse_date(row["clearing_date"]),
                    "dkk": float(row["estimated_chain_dkk"]),
                    "disp": row["inquiry_disposition"].strip(),
                }

    tm_conf = {k: v for k, v in tm_seen.items() if v["disp"] == "CONFIRMED_AML_STRUCTURING"}
    fiu_conf = {k: v for k, v in fiu_seen.items() if v["disp"] == "CONFIRMED_AML_STRUCTURING"}

    data = {}
    for h in HUBS:
        n11 = np.zeros(WD.HIST_N_DAYS, dtype=int)
        n10 = np.zeros(WD.HIST_N_DAYS, dtype=int)
        n01 = np.zeros(WD.HIST_N_DAYS, dtype=int)
        vals = []
        keys_tm_h = {k for k, v in tm_conf.items() if v["hub"] == h}
        keys_fiu_h = {k for k, v in fiu_conf.items() if v["hub"] == h}
        both = keys_tm_h & keys_fiu_h
        only_tm = keys_tm_h - keys_fiu_h
        only_fiu = keys_fiu_h - keys_tm_h
        for k in both:
            rec = tm_conf[k]
            n11[date_to_idx[rec["date"]]] += 1
            vals.append(rec["dkk"] / 1_000_000.0)
        for k in only_tm:
            rec = tm_conf[k]
            n10[date_to_idx[rec["date"]]] += 1
            vals.append(rec["dkk"] / 1_000_000.0)
        for k in only_fiu:
            rec = fiu_conf[k]
            n01[date_to_idx[rec["date"]]] += 1
            vals.append(rec["dkk"] / 1_000_000.0)
        data[h] = {
            "is_freeze": is_freeze,
            "n11": n11,
            "n10": n10,
            "n01": n01,
            "mean_val_m": float(np.mean(vals)),
            "n_obs": len(vals),
        }

    meta = {
        "tm_raw_rows": tm_raw_rows,
        "tm_unique_rows": len(tm_seen),
        "tm_confirmed_unique": len(tm_conf),
        "fiu_raw_rows": fiu_raw_rows,
        "fiu_unique_rows": len(fiu_seen),
        "fiu_confirmed_unique": len(fiu_conf),
        "overlap_confirmed": len(set(tm_conf) & set(fiu_conf)),
        "b5_added_all": b5_added_all,
        "b5_added_conf": b5_added_conf,
        "hist_days": WD.HIST_N_DAYS,
        "hist_freeze_days": int(is_freeze.sum()),
        "hist_norm_days": int((is_freeze == 0).sum()),
    }
    return data, meta


def s1_estimate_pack(data, plan_2027, d27_norm, d27_fz, mode="golden", years_slice=None):
    # Leap year 2024 has 366 days -> 2025-2026 starts at day index 366
    n_tot = WD.HIST_N_DAYS
    if years_slice == "2025_2026":
        sl = slice(366, n_tot)
    elif years_slice == "2024_2025":
        sl = slice(0, 731)
    else:
        sl = slice(0, n_tot)

    counts = {}
    for h in HUBS:
        d = data[h]
        fz = d["is_freeze"][sl]
        n11, n10, n01 = d["n11"][sl], d["n10"][sl], d["n01"][sl]
        counts[h] = {}
        for r in (0, 1):
            m = fz == r
            counts[h][r] = (int(m.sum()), int(n11[m].sum()), int(n10[m].sum()), int(n01[m].sum()))

    pA_sys, pB_sys = {}, {}
    for r in (0, 1):
        tot11 = sum(counts[h][r][1] for h in HUBS)
        tot10 = sum(counts[h][r][2] for h in HUBS)
        tot01 = sum(counts[h][r][3] for h in HUBS)
        pA_sys[r] = tot11 / max(tot11 + tot01, 1.0)
        pB_sys[r] = tot11 / max(tot11 + tot10, 1.0)

    out = {}
    for h in HUBS:
        val_m = data[h]["mean_val_m"]
        vol_m = plan_2027[h]["vol_bn"] * 1000.0
        d0, c11_0, c10_0, c01_0 = counts[h][0]
        d1, c11_1, c10_1, c01_1 = counts[h][1]
        nA0, nB0, obs0 = c11_0 + c10_0, c11_0 + c01_0, c11_0 + c10_0 + c01_0
        nA1, nB1, obs1 = c11_1 + c10_1, c11_1 + c01_1, c11_1 + c10_1 + c01_1

        if mode == "golden":
            pc0 = 1.0 - (1.0 - pA_sys[0]) * (1.0 - pB_sys[0])
            pc1 = 1.0 - (1.0 - pA_sys[1]) * (1.0 - pB_sys[1])
            n27 = d27_norm * ((obs0 / pc0) / d0) + d27_fz * ((obs1 / pc1) / d1)
        elif mode == "hub_chapman":
            N0 = (nA0 + 1.0) * (nB0 + 1.0) / (c11_0 + 1.0) - 1.0
            N1 = (nA1 + 1.0) * (nB1 + 1.0) / (c11_1 + 1.0) - 1.0
            n27 = d27_norm * (N0 / d0) + d27_fz * (N1 / d1)
        elif mode == "hub_lp":
            N0 = (nA0 * nB0) / max(c11_0, 1.0)
            N1 = (nA1 * nB1) / max(c11_1, 1.0)
            n27 = d27_norm * (N0 / d0) + d27_fz * (N1 / d1)
        elif mode == "pooled_chapman":
            nA, nB, c11 = nA0 + nA1, nB0 + nB1, c11_0 + c11_1
            N_tot = (nA + 1.0) * (nB + 1.0) / (c11 + 1.0) - 1.0
            n27 = 365.0 * N_tot / (d0 + d1)
        elif mode == "direct":
            n27 = 365.0 * (obs0 + obs1) / (d0 + d1)
        elif mode == "drop_freeze":
            pc0 = 1.0 - (1.0 - pA_sys[0]) * (1.0 - pB_sys[0])
            n27 = 365.0 * ((obs0 / pc0) / d0)
        elif mode == "monthly_chapman":
            d = data[h]
            n11_s, n10_s, n01_s = d["n11"][sl], d["n10"][sl], d["n01"][sl]
            n_m = len(n11_s) // 30
            N_sum = 0.0
            for m_i in range(n_m):
                a, b = m_i * 30, (m_i + 1) * 30
                m11 = int(n11_s[a:b].sum())
                mA = m11 + int(n10_s[a:b].sum())
                mB = m11 + int(n01_s[a:b].sum())
                N_sum += (mA + 1.0) * (mB + 1.0) / (m11 + 1.0) - 1.0
            n27 = 365.0 * N_sum / (n_m * 30.0)
        elif mode == "weekly_chapman":
            d = data[h]
            n11_s, n10_s, n01_s = d["n11"][sl], d["n10"][sl], d["n01"][sl]
            n_w = len(n11_s) // 7
            N_sum = 0.0
            for w_i in range(n_w):
                a, b = w_i * 7, (w_i + 1) * 7
                m11 = int(n11_s[a:b].sum())
                mA = m11 + int(n10_s[a:b].sum())
                mB = m11 + int(n01_s[a:b].sum())
                N_sum += (mA + 1.0) * (mB + 1.0) / (m11 + 1.0) - 1.0
            n27 = 365.0 * N_sum / (n_w * 7.0)
        elif mode == "over_global_freeze_capture":
            pc1 = 1.0 - (1.0 - pA_sys[1]) * (1.0 - pB_sys[1])
            n27 = 365.0 * ((obs0 + obs1) / pc1) / (d0 + d1)
        else:
            raise ValueError(mode)

        out[h] = float(n27 * val_m / vol_m * 10000.0)
    return out, pA_sys, pB_sys


def load_step2_from_target(target_dir, cw):
    outcome_inv = {
        "CONFIRMED_APP_FRAUD_LOSS": 1,
        "CLEARED_COMMERCIAL_DISPUTE": 2,
        "PILOT_BILATERAL_CLAWBACK": 3,
        "OPEN_AT_120D": 0,
    }
    seen = {}
    raw_rows = 0
    with open(os.path.join(target_dir, F["app_disputes"]), "r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            raw_rows += 1
            cid = row["case_id"].strip()
            if cid not in seen:
                od = parse_date(row["open_date"])
                rd_s = row["resolution_date"].strip()
                rd = parse_date(rd_s) if rd_s else None
                bday_diff = float(np.busday_count(od.isoformat(), rd.isoformat())) if rd else core.HORIZON_S2
                seen[cid] = {
                    "hub": canon_hub(row["hub_code"], cw),
                    "T": float(row["resolution_business_days"]),
                    "T_bday": max(0.5, bday_diff),
                    "E": outcome_inv[row["terminal_outcome"].strip()],
                    "yr": od.year,
                    "amt": float(row["dispute_dkk"]) / 1_000_000.0,
                }
    data = {}
    for h in HUBS:
        recs = [v for v in seen.values() if v["hub"] == h]
        data[h] = {
            "T": np.array([r["T"] for r in recs], dtype=float),
            "T_bday": np.array([r["T_bday"] for r in recs], dtype=float),
            "E": np.array([r["E"] for r in recs], dtype=int),
            "yr": np.array([r["yr"] for r in recs], dtype=int),
            "amt": np.array([r["amt"] for r in recs], dtype=float),
        }
    return data, {"app_raw_rows": raw_rows, "app_unique_rows": len(seen)}


def s2_estimate_pack(data, plan_2027, mode="golden", yr_min=2023, use_bday=False, dkk_weighted=False, uncond_cif=False):
    out = {}
    fitted = {}
    for h in HUBS:
        d = data[h]
        m = d["yr"] >= yr_min
        T = d["T_bday"][m] if use_bday else d["T"][m]
        E = d["E"][m]
        amt = d["amt"][m]
        val_m = float(amt[E == 1].mean())
        d27 = plan_2027[h]["d27"]
        vol_m = plan_2027[h]["vol_bn"] * 1000.0

        if mode == "golden":
            if dkk_weighted:
                # DKK-weighted cause-specific Weibull MLE
                w = amt
                T_pos = np.maximum(T, 1e-4)

                def fit_w(mask):
                    w_ev = float(w[mask].sum())
                    w_logT = float((w[mask] * np.log(T_pos[mask])).sum())

                    def nll(x):
                        k = math.exp(x[0])
                        eta_k = float((w * (T_pos ** k)).sum()) / max(w_ev, 1e-9)
                        return -(w_ev * math.log(k) - w_ev * math.log(eta_k) + (k - 1.0) * w_logT - w_ev)

                    res = minimize(nll, [0.0], method="BFGS")
                    k = math.exp(float(res.x[0]))
                    eta = (float((w * (T_pos ** k)).sum()) / max(w_ev, 1e-9)) ** (1.0 / k)
                    return k, eta

                kF, etaF = fit_w(E == 1)
                kC, etaC = fit_w(E == 2)
                cif_f, _ = quad(lambda u: (kF / etaF) * (u / etaF) ** (kF - 1.0) * math.exp(-((u / etaF) ** kF + (u / etaC) ** kC)), 0.0, core.HORIZON_S2)
                surv_h = math.exp(-((core.HORIZON_S2 / etaF) ** kF + (core.HORIZON_S2 / etaC) ** kC))
                p_fraud = cif_f / max(1.0 - surv_h, 1e-12)
                val_m = float(amt.mean())
            else:
                kF, etaF = core.fit_cause_weibull(T, E == 1)
                kC, etaC = core.fit_cause_weibull(T, E == 2)
                cif_f, _ = quad(lambda u: (kF / etaF) * (u / etaF) ** (kF - 1.0) * math.exp(-((u / etaF) ** kF + (u / etaC) ** kC)), 0.0, core.HORIZON_S2)
                if uncond_cif:
                    p_fraud = float(cif_f)
                else:
                    surv_h = math.exp(-((core.HORIZON_S2 / etaF) ** kF + (core.HORIZON_S2 / etaC) ** kC))
                    p_fraud = float(cif_f / max(1.0 - surv_h, 1e-12))
            fitted[h] = (kF, etaF, kC, etaC)
        elif mode == "nelson_aalen_1d":
            p_fraud = core.nelson_aalen_post_sunset(T, E, bin_width=1.0)
        elif mode == "piecewise_8":
            p_fraud = core.piecewise_exp_post_sunset(T, E, n_knots=8)
        elif mode == "aj_exact":
            ev_times = np.unique(T[(E == 1) | (E == 2)])
            S = 1.0
            cif_f = 0.0
            for tv in ev_times:
                Y = float(np.sum(T >= tv))
                if Y <= 0.0:
                    break
                dF = float(np.sum((T == tv) & (E == 1)))
                dC = float(np.sum((T == tv) & (E == 2)))
                cif_f += S * (dF / Y)
                S *= max(0.0, 1.0 - (dF + dC) / Y)
            p_fraud = float(cif_f)
        elif mode == "aj_daily":
            Td = np.ceil(T)
            S = 1.0
            cif_f = 0.0
            for tv in range(1, int(core.HORIZON_S2) + 1):
                Y = float(np.sum(Td >= tv))
                if Y <= 0.0:
                    break
                dF = float(np.sum((Td == tv) & (E == 1)))
                dC = float(np.sum((Td == tv) & (E == 2)))
                cif_f += S * (dF / Y)
                S *= max(0.0, 1.0 - (dF + dC) / Y)
            p_fraud = float(cif_f)
        elif mode == "pe8_uncond":
            res_fc = T[(E == 1) | (E == 2)]
            qs = np.linspace(0.0, 1.0, 9)
            edges = np.unique(np.concatenate(([0.0], np.quantile(res_fc, qs)[1:-1], [core.HORIZON_S2])))
            S = 1.0
            cif_f = 0.0
            for lo, hi in zip(edges[:-1], edges[1:]):
                w = float(hi - lo)
                if w <= 1e-9:
                    continue
                exp_t = float(np.sum(np.clip(T - lo, 0.0, w)))
                if exp_t < 1e-6:
                    continue
                in_b = (T > lo) & (T <= hi)
                lF = float(np.sum(in_b & (E == 1))) / exp_t
                lC = float(np.sum(in_b & (E == 2))) / exp_t
                tot_l = lF + lC
                if tot_l > 1e-12:
                    cif_f += S * (lF / tot_l) * (1.0 - math.exp(-tot_l * w))
                    S *= math.exp(-tot_l * w)
            p_fraud = float(cif_f)
        elif mode == "gamma":
            T_pos = np.maximum(T, 1e-4)

            def _fit_gam(mask):
                def _nll(x):
                    a, sc = math.exp(x[0]), math.exp(x[1])
                    return -float(
                        np.sum(sp_gamma.logpdf(T_pos[mask], a, scale=sc))
                        + np.sum(sp_gamma.logsf(T_pos[~mask], a, scale=sc))
                    )
                res = minimize(_nll, [0.5, 3.0], method="L-BFGS-B", bounds=[(-2.5, 3.5), (-1.0, 8.0)])
                return math.exp(float(res.x[0])), math.exp(float(res.x[1]))

            aF, sF = _fit_gam(E == 1)
            aC, sC = _fit_gam(E == 2)
            cif_f, _ = quad(lambda u: sp_gamma.pdf(u, aF, scale=sF) * sp_gamma.sf(u, aC, scale=sC), 0.0, core.HORIZON_S2)
            p_fraud = float(cif_f)
        elif mode == "loglogistic":
            T_pos = np.maximum(T, 1e-4)
            logT = np.log(T_pos)

            def _fit_ll(mask):
                def _nll(x):
                    b = math.exp(x[0])
                    z = b * (logT - x[1])
                    lp1 = np.logaddexp(0.0, z)
                    ll_ev = x[0] - x[1] + (b - 1.0) * (logT[mask] - x[1]) - 2.0 * lp1[mask]
                    ll_c = -lp1[~mask]
                    return -float(np.sum(ll_ev) + np.sum(ll_c))
                res = minimize(_nll, [0.5, 3.5], method="L-BFGS-B", bounds=[(-2.5, 3.5), (-1.0, 8.0)])
                return math.exp(float(res.x[0])), math.exp(float(res.x[1]))

            bF, alF = _fit_ll(E == 1)
            bC, alC = _fit_ll(E == 2)
            cif_f, _ = quad(
                lambda u: (bF / alF) * (u / alF) ** (bF - 1.0) / (1.0 + (u / alF) ** bF) ** 2 / (1.0 + (u / alC) ** bC),
                0.0,
                core.HORIZON_S2,
            )
            p_fraud = float(cif_f)
        elif mode == "naive_delete":
            p_fraud = float(np.sum(E == 1)) / max(float(np.sum((E == 1) | (E == 2))), 1.0)
        elif mode == "direct":
            p_fraud = float(np.sum(E == 1)) / float(len(E))
        elif mode == "ofs_5050":
            p_fraud = (float(np.sum(E == 1)) + 0.50 * float(np.sum(E == 3))) / float(len(E))
        elif mode == "cutoff_dur_ge_20":
            sub = (T >= 20.0) & ((E == 1) | (E == 2))
            p_fraud = float(np.sum(sub & (E == 1))) / max(float(np.sum(sub)), 1.0)
        elif mode == "cutoff_dur_ge_40":
            sub = (T >= 40.0) & ((E == 1) | (E == 2))
            p_fraud = float(np.sum(sub & (E == 1))) / max(float(np.sum(sub)), 1.0)
        elif mode == "over_all_clawbacks_fraud":
            p_fraud = float(np.sum((E == 1) | (E == 3))) / float(len(E))
        else:
            raise ValueError(mode)

        out[h] = float(d27 * p_fraud * val_m / vol_m * 10000.0)
    return out, fitted


def load_step3_from_target(target_dir, cw):
    # Read active monitored wallet roster
    active_wallets_by_hub = {h: set() for h in HUBS}
    roster_total = 0
    with open(os.path.join(target_dir, F["pkyc_roster"]), "r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            roster_total += 1
            if row["account_status"].strip() == "ACTIVE_2024_2026":
                h = canon_hub(row["hub_code"], cw)
                active_wallets_by_hub[h].add(row["wallet_id"].strip())

    epoch_0 = dt.datetime(2024, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    total_sec = float(WD.HIST_N_DAYS * 86400)

    seen = {}
    rev_raw = 0
    with open(os.path.join(target_dir, F["pkyc_reviews"]), "r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            rev_raw += 1
            rid = row["review_id"].strip()
            if rid not in seen:
                ts = parse_utc(row["review_timestamp"])
                t_yr = (ts - epoch_0).total_seconds() / total_sec * core.T_S3
                st = 1 if row["verified_state"].strip() == "ILLICIT_MULE" else 0
                fl_s = row["verified_annualized_illicit_flow_dkk"].strip()
                seen[rid] = (
                    canon_hub(row["hub_code"], cw),
                    row["wallet_id"].strip(),
                    t_yr,
                    st,
                    float(fl_s) / 1_000_000.0 if fl_s else None,
                )

    data = {}
    for h in HUBS:
        w_list = sorted(active_wallets_by_hub[h])
        w_to_idx = {w: i for i, w in enumerate(w_list)}
        recs = [v for v in seen.values() if v[0] == h and v[1] in w_to_idx]
        w_ids = np.array([w_to_idx[r[1]] for r in recs], dtype=int)
        r_times = np.array([r[2] for r in recs], dtype=float)
        r_states = np.array([r[3] for r in recs], dtype=int)
        flows = [r[4] for r in recs if r[3] == 1 and r[4] is not None]
        order = np.lexsort((r_times, w_ids))
        w_ids, r_times, r_states = w_ids[order], r_times[order], r_states[order]

        same_w = w_ids[1:] == w_ids[:-1]
        pair_dt = r_times[1:][same_w] - r_times[:-1][same_w]
        pair_s0 = r_states[:-1][same_w]
        pair_s1 = r_states[1:][same_w]
        first_mask = np.concatenate(([True], ~same_w))
        last_mask = np.concatenate((~same_w, [True]))
        n_obs_w = int(first_mask.sum())
        n_zero = len(w_list) - n_obs_w

        data[h] = {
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
            "n_zero": n_zero,
            "n_active_wallets": len(w_list),
            "mean_flow_m": float(np.mean(flows)),
        }
    return data, {
        "pkyc_roster_total": roster_total,
        "pkyc_active_wallets": sum(len(v) for v in active_wallets_by_hub.values()),
        "pkyc_raw_reviews": rev_raw,
        "pkyc_unique_reviews": len(seen),
    }


def s3_estimate_pack(data, plan_2027, mode="golden"):
    out = {}
    fitted = {}
    for h in HUBS:
        d = data[h]
        flow_m = d["mean_flow_m"]
        w27 = plan_2027[h]["w27"]
        vol_m = plan_2027[h]["vol_bn"] * 1000.0

        if mode == "golden":
            q01, q10, nu0, nu1, pi1 = core.fit_mmpp(d, "full")
            fitted[h] = (q01, q10, nu0, nu1, pi1)
        elif mode == "mmpp_cond_tail":
            _, _, _, _, pi1 = core.fit_mmpp(d, "cond_tail")
        elif mode == "mmpp_grid_7d":
            _, _, _, _, pi1 = core.fit_mmpp(d, "grid_7d")
        elif mode == "mmpp_2yr":
            _, _, _, _, pi1 = core.fit_mmpp(d, "window_2yr")
        elif mode == "direct":
            pi1 = float(d["r_states"].mean())
        elif mode == "ctmc_noninformative":
            pi1 = core.fit_noninformative_ctmc(d)
        elif mode == "latest_review":
            pi1 = float(d["last_s"].mean())
        elif mode == "midpoint_locf":
            dt_v = d["pair_dt"]
            pi1 = float(np.sum(0.5 * (d["pair_s0"] + d["pair_s1"]) * dt_v) / max(np.sum(dt_v), 1e-9))
        elif mode == "ofs_inv_gap":
            m0 = float(d["pair_dt"][d["pair_s0"] == 0].mean())
            m1 = float(d["pair_dt"][d["pair_s0"] == 1].mean())
            n0 = float(np.sum(d["r_states"] == 0))
            n1 = float(np.sum(d["r_states"] == 1))
            pi1 = (n1 * m1) / (n1 * m1 + n0 * m0)
        elif mode == "cutoff_rev_ge_4":
            uniq, cnts = np.unique(d["w_ids"], return_counts=True)
            keep_w = set(uniq[cnts >= 4])
            mask = np.isin(d["w_ids"], list(keep_w))
            pi1 = float(d["r_states"][mask].mean())
        elif mode == "cutoff_gap_le_90d":
            mask = d["pair_dt"] <= (90.0 / 365.0)
            pi1 = float(0.5 * (d["pair_s0"][mask].mean() + d["pair_s1"][mask].mean()))
        elif mode == "over_global_sleeper":
            raw = float(d["r_states"].mean())
            odds = raw / max(1.0 - raw, 1e-6)
            pi1 = (2.5 * odds) / (1.0 + 2.5 * odds)
        else:
            raise ValueError(mode)

        out[h] = float(w27 * pi1 * flow_m / vol_m * 10000.0)
    return out, fitted


def top3_str(totals):
    ranked = sorted(HUBS, key=lambda h: -totals[h])
    return ",".join(sorted(ranked[:3]))


def top3_ordered(totals):
    return sorted(HUBS, key=lambda h: -totals[h])[:3]


def band_with_floor(golden_val, fam_vals):
    lo = min(min(fam_vals), golden_val * 0.97)
    hi = max(max(fam_vals), golden_val * 1.03)
    return [round(lo, 2), round(hi, 2)]


def compute_all(target_dir):
    cw, hub_names, plan_2027, draft_2026, d27_norm, d27_fz = read_plan_workbook(target_dir)
    d1, m1 = load_step1_from_target(target_dir, cw, include_b5=True)
    d1_no_b5, m1_no_b5 = load_step1_from_target(target_dir, cw, include_b5=False)
    d2, m2 = load_step2_from_target(target_dir, cw)
    d3, m3 = load_step3_from_target(target_dir, cw)

    # Golden estimates
    g1, pA_sys, pB_sys = s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "golden")
    g1_no_b5, _, _ = s1_estimate_pack(d1_no_b5, plan_2027, d27_norm, d27_fz, "golden")
    g2, f2 = s2_estimate_pack(d2, plan_2027, "golden")
    g3, f3 = s3_estimate_pack(d3, plan_2027, "golden")
    golden = core.combine_tot(g1, g2, g3)

    # 64-variant Cartesian battery (4 x 4 x 4)
    v1_list = [
        ("v1_sys_3yr", g1),
        ("v1_hub_chapman", s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "hub_chapman")[0]),
        ("v1_hub_lp", s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "hub_lp")[0]),
        ("v1_sys_2yr", s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "golden", "2025_2026")[0]),
    ]
    v2_list = [
        ("v2_weibull_4yr", g2),
        ("v2_na_1d", s2_estimate_pack(d2, plan_2027, "nelson_aalen_1d")[0]),
        ("v2_pw_8", s2_estimate_pack(d2, plan_2027, "piecewise_8")[0]),
        ("v2_weibull_3yr", s2_estimate_pack(d2, plan_2027, "golden", yr_min=2024)[0]),
    ]
    v3_list = [
        ("v3_mmpp_full", g3),
        ("v3_mmpp_cond", s3_estimate_pack(d3, plan_2027, "mmpp_cond_tail")[0]),
        ("v3_mmpp_7d", s3_estimate_pack(d3, plan_2027, "mmpp_grid_7d")[0]),
        ("v3_mmpp_2yr", s3_estimate_pack(d3, plan_2027, "mmpp_2yr")[0]),
    ]

    fam_c1 = {h: [x[h] for _, x in v1_list] for h in HUBS}
    fam_c2 = {h: [x[h] for _, x in v2_list] for h in HUBS}
    fam_c3 = {h: [x[h] for _, x in v3_list] for h in HUBS}
    fam_tot = {h: [] for h in HUBS}
    cart_rows = []
    for n1, x1 in v1_list:
        for n2, x2 in v2_list:
            for n3, x3 in v3_list:
                tot = core.combine_tot(x1, x2, x3)
                for h in HUBS:
                    fam_tot[h].append(tot[h])
                ord_h = sorted(HUBS, key=lambda h: -tot[h])
                cart_rows.append({
                    "name": f"{n1}__{n2}__{n3}",
                    "answer": top3_str(tot),
                    "top3_ordered": ord_h[:3],
                    "margin_34": round(tot[ord_h[2]] - tot[ord_h[3]], 2),
                })

    # Additional standard competing-risk Channel 2 rivals (for widened admissible bands)
    v2_extra_list = [
        ("aj_exact", s2_estimate_pack(d2, plan_2027, "aj_exact")[0]),
        ("aj_daily", s2_estimate_pack(d2, plan_2027, "aj_daily")[0]),
        ("pe8_uncond", s2_estimate_pack(d2, plan_2027, "pe8_uncond")[0]),
        ("gamma", s2_estimate_pack(d2, plan_2027, "gamma")[0]),
        ("loglogistic", s2_estimate_pack(d2, plan_2027, "loglogistic")[0]),
    ]

    # Additional SF ablations (SF4 no_b5, SF11 dkk_weighted, SF12 uncond_cif, bday_diff)
    g2_bday, _ = s2_estimate_pack(d2, plan_2027, "golden", use_bday=True)
    g2_dkkw, _ = s2_estimate_pack(d2, plan_2027, "golden", dkk_weighted=True)
    g2_uncond, _ = s2_estimate_pack(d2, plan_2027, "golden", uncond_cif=True)
    tot_no_b5 = core.combine_tot(g1_no_b5, g2, g3)
    tot_bday = core.combine_tot(g1, g2_bday, g3)
    tot_dkkw = core.combine_tot(g1, g2_dkkw, g3)
    tot_uncond = core.combine_tot(g1, g2_uncond, g3)

    # Hurried / Direct / Rigorous / OFS / Cutoff / Over-corrected routes
    h1_pool = s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "pooled_chapman")[0]
    h1_dir = s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "direct")[0]
    h1_ofs = s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "drop_freeze")[0]
    h1_mon = s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "monthly_chapman")[0]
    h1_wk = s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "weekly_chapman")[0]
    h1_over = s1_estimate_pack(d1, plan_2027, d27_norm, d27_fz, "over_global_freeze_capture")[0]

    h2_del = s2_estimate_pack(d2, plan_2027, "naive_delete")[0]
    h2_dir = s2_estimate_pack(d2, plan_2027, "direct")[0]
    h2_ofs = s2_estimate_pack(d2, plan_2027, "ofs_5050")[0]
    h2_d20 = s2_estimate_pack(d2, plan_2027, "cutoff_dur_ge_20")[0]
    h2_d40 = s2_estimate_pack(d2, plan_2027, "cutoff_dur_ge_40")[0]
    h2_over = s2_estimate_pack(d2, plan_2027, "over_all_clawbacks_fraud")[0]

    h3_ctmc = s3_estimate_pack(d3, plan_2027, "ctmc_noninformative")[0]
    h3_dir = s3_estimate_pack(d3, plan_2027, "direct")[0]
    h3_lat = s3_estimate_pack(d3, plan_2027, "latest_review")[0]
    h3_locf = s3_estimate_pack(d3, plan_2027, "midpoint_locf")[0]
    h3_ofs = s3_estimate_pack(d3, plan_2027, "ofs_inv_gap")[0]
    h3_r4 = s3_estimate_pack(d3, plan_2027, "cutoff_rev_ge_4")[0]
    h3_g90 = s3_estimate_pack(d3, plan_2027, "cutoff_gap_le_90d")[0]
    h3_over = s3_estimate_pack(d3, plan_2027, "over_global_sleeper")[0]

    # Lattice routes
    lat = {
        "S1_dropped": core.combine_tot(h1_pool, g2, g3),
        "S2_dropped": core.combine_tot(g1, h2_del, g3),
        "S3_dropped": core.combine_tot(g1, g2, h3_ctmc),
        "S1+S2_dropped": core.combine_tot(h1_pool, h2_del, g3),
        "S1+S3_dropped": core.combine_tot(h1_pool, g2, h3_ctmc),
        "S2+S3_dropped": core.combine_tot(g1, h2_del, h3_ctmc),
        "reflex": core.combine_tot(h1_pool, h2_del, h3_ctmc),
        "direct": core.combine_tot(h1_dir, h2_dir, h3_dir),
        "rigorous": core.combine_tot(h1_pool, h2_del, h3_locf),
        "generous": core.combine_tot(h1_over, h2_over, h3_over),
        "hedge": core.combine_tot(h1_dir, h2_dir, h3_dir),
        "cutoff": core.combine_tot(h1_ofs, h2_d20, h3_r4),
        "cutoff_mon": core.combine_tot(h1_mon, h2_d20, h3_g90),
        "cutoff_wk": core.combine_tot(h1_wk, h2_d40, h3_r4),
        "cutoff_lat": core.combine_tot(h1_ofs, h2_d40, h3_lat),
        "ofs_S1": core.combine_tot(h1_ofs, g2, g3),
        "ofs_S2": core.combine_tot(g1, h2_ofs, g3),
        "ofs_S3": core.combine_tot(g1, g2, h3_ofs),
        "over_S1": core.combine_tot(h1_over, g2, g3),
        "over_S2": core.combine_tot(g1, h2_over, g3),
        "over_S3": core.combine_tot(g1, g2, h3_over),
    }

    # Falsification diagnostics F1, F2, F3
    obs_f1 = sum(int(d1[h]["n11"][d1[h]["is_freeze"] == 1].sum()) for h in HUBS) / float(
        sum(int((d1[h]["n11"] + d1[h]["n10"])[d1[h]["is_freeze"] == 1].sum()) for h in HUBS)
    )
    gold_f1 = pB_sys[1]
    rival_f1 = sum(int(d1[h]["n11"].sum()) for h in HUBS) / float(
        sum(int((d1[h]["n11"] + d1[h]["n10"]).sum()) for h in HUBS)
    )

    def _f2_stat(d_hub):
        T, E = d_hub["T"], d_hub["E"]
        e_m = (T <= 15.0) & ((E == 1) | (E == 2))
        l_m = (T > 35.0) & ((E == 1) | (E == 2))
        return float(np.sum(l_m & (E == 1))) / max(float(np.sum(l_m)), 1.0) - float(np.sum(e_m & (E == 1))) / max(float(np.sum(e_m)), 1.0)

    obs_f2 = _f2_stat(d2["AAR-OST"]) - _f2_stat(d2["CPH-MTR"])

    def _f2_pred(kF, etaF, kC, etaC, kB, etaB):
        t = np.linspace(0.05, 119.95, 1200)
        dt_s = t[1] - t[0]
        hF = (kF / etaF) * (t / etaF) ** (kF - 1.0)
        hC = (kC / etaC) * (t / etaC) ** (kC - 1.0)
        S = np.exp(-((t / etaF) ** kF + (t / etaC) ** kC + (t / etaB) ** kB))
        e_m, l_m = t <= 15.0, t > 35.0
        p_e = float(np.sum(hF[e_m] * S[e_m] * dt_s) / np.sum((hF[e_m] + hC[e_m]) * S[e_m] * dt_s))
        p_l = float(np.sum(hF[l_m] * S[l_m] * dt_s) / np.sum((hF[l_m] + hC[l_m]) * S[l_m] * dt_s))
        return p_l - p_e

    kB_aar, etaB_aar = core.fit_cause_weibull(d2["AAR-OST"]["T"], d2["AAR-OST"]["E"] == 3)
    kB_cph, etaB_cph = core.fit_cause_weibull(d2["CPH-MTR"]["T"], d2["CPH-MTR"]["E"] == 3)
    gold_f2 = _f2_pred(*f2["AAR-OST"], kB_aar, etaB_aar) - _f2_pred(*f2["CPH-MTR"], kB_cph, etaB_cph)
    rival_f2 = 0.0

    w90 = 90.0 / 365.0

    def _obs_p90(d_hub):
        r_t, r_s, w_ids = d_hub["r_times"], d_hub["r_states"], d_hub["w_ids"]
        elig = r_t <= (core.T_S3 - w90)
        same_next = w_ids[:-1] == w_ids[1:]
        next_dt = np.full(len(r_t), 999.0)
        next_dt[:-1][same_next] = r_t[1:][same_next] - r_t[:-1][same_next]
        hit = next_dt <= w90
        return float(hit[elig & (r_s == 1)].mean()) - float(hit[elig & (r_s == 0)].mean())

    def _mmpp_p90(q01, q10, nu0, nu1):
        a00, a01, a10, a11 = -(q01 + nu0), q01, q10, -(q10 + nu1)
        m00, m01, m10, m11 = core.expm_2x2_vec(a00, a01, a10, a11, np.array([w90]))
        return (1.0 - float(m10[0] + m11[0])) - (1.0 - float(m00[0] + m01[0]))

    obs_f3 = _obs_p90(d3["KOL-SYD"]) - _obs_p90(d3["ODE-FYN"])
    gold_f3 = _mmpp_p90(*f3["KOL-SYD"][:4]) - _mmpp_p90(*f3["ODE-FYN"][:4])
    rival_f3 = 0.0

    def _fal_err(e1, e2, e3):
        return math.sqrt((e1 / 0.02) ** 2 + (e2 / 0.04) ** 2 + (e3 / 0.02) ** 2)

    g_fal = _fal_err(gold_f1 - obs_f1, gold_f2 - obs_f2, gold_f3 - obs_f3)
    r_fal_pool = _fal_err(rival_f1 - obs_f1, gold_f2 - obs_f2, gold_f3 - obs_f3)
    r_fal_del = _fal_err(gold_f1 - obs_f1, rival_f2 - obs_f2, gold_f3 - obs_f3)
    r_fal_ctmc = _fal_err(gold_f1 - obs_f1, gold_f2 - obs_f2, rival_f3 - obs_f3)
    r_fal_reflex = _fal_err(rival_f1 - obs_f1, rival_f2 - obs_f2, rival_f3 - obs_f3)

    # Diagnostic masking stats (marginal daily TM alerts on ESB-VST; clawback year & DKK balance on AAR-OST)
    esb_tm_norm = float((d1["ESB-VST"]["n11"] + d1["ESB-VST"]["n10"])[d1["ESB-VST"]["is_freeze"] == 0].mean())
    esb_tm_frz = float((d1["ESB-VST"]["n11"] + d1["ESB-VST"]["n10"])[d1["ESB-VST"]["is_freeze"] == 1].mean())
    aar_d = d2["AAR-OST"]
    cph_d = d2["CPH-MTR"]
    aar_cb_share = float(np.mean(aar_d["E"] == 3))
    cph_cb_share = float(np.mean(cph_d["E"] == 3))
    aar_cb_amt = float(aar_d["amt"][aar_d["E"] == 3].mean())
    aar_ncb_amt = float(aar_d["amt"][aar_d["E"] != 3].mean())

    # Bands (3% floor or full defensible rival spread across all standard non-parametric/parametric rivals)
    fam_c2_wide = {
        h: fam_c2[h] + [x[h] for _, x in v2_extra_list] + [g2_bday[h]]
        for h in HUBS
    }
    bands_c1 = {h: band_with_floor(g1[h], fam_c1[h]) for h in HUBS}
    bands_c2 = {h: band_with_floor(g2[h], fam_c2_wide[h]) for h in HUBS}
    bands_c3 = {h: band_with_floor(g3[h], fam_c3[h]) for h in HUBS}

    ranked_hubs = sorted(HUBS, key=lambda h: -golden[h])
    top3 = ranked_hubs[:3]
    top3_key = top3_str(golden)
    margin_34 = golden[ranked_hubs[2]] - golden[ranked_hubs[3]]
    dev_by_hub = {h: max(abs(v - golden[h]) for v in fam_tot[h]) for h in HUBS}
    max_dev_hub = max(HUBS, key=lambda h: dev_by_hub[h])
    max_spread = dev_by_hub[max_dev_hub]
    full_spread_by_hub = {h: max(fam_tot[h]) - min(fam_tot[h]) for h in HUBS}
    max_full_spread_hub = max(HUBS, key=lambda h: full_spread_by_hub[h])
    max_full_spread = full_spread_by_hub[max_full_spread_hub]

    # +/-20% forcing perturbations
    perts = []
    for ch_name, mult in [("Ch1", 0.8), ("Ch1", 1.2), ("Ch2", 0.8), ("Ch2", 1.2), ("Ch3", 0.8), ("Ch3", 1.2)]:
        p1 = {h: g1[h] * (mult if ch_name == "Ch1" else 1.0) for h in HUBS}
        p2 = {h: g2[h] * (mult if ch_name == "Ch2" else 1.0) for h in HUBS}
        p3 = {h: g3[h] * (mult if ch_name == "Ch3" else 1.0) for h in HUBS}
        pt = core.combine_tot(p1, p2, p3)
        ord_p = sorted(HUBS, key=lambda h: -pt[h])
        perts.append({
            "input": f"{ch_name}_{'minus' if mult < 1 else 'plus'}_20pct",
            "answer": top3_str(pt),
            "margin_34": round(pt[ord_p[2]] - pt[ord_p[3]], 2),
        })

    # Structured figures.json (all numbers emitted from one source of truth!)
    hub_table = []
    for rank_i, h in enumerate(ranked_hubs, start=1):
        hub_table.append({
            "hub_code": h,
            "hub_name": hub_names[h],
            "cleared_vol_2027_dkk_bn": round(plan_2027[h]["vol_bn"], 2),
            "ch1_structuring_bps": round(g1[h], 2),
            "ch2_app_fraud_bps": round(g2[h], 2),
            "ch3_pkyc_mule_bps": round(g3[h], 2),
            "total_unmitigated_illicit_bps": round(golden[h], 2),
            "total_gross_dkk_m": round(golden[h] * plan_2027[h]["vol_bn"] / 10.0, 2),
            "rank_2027": rank_i,
            "examination_designation": "MANDATORY_ONSITE_EXAM" if rank_i <= 3 else "ROUTINE_MONITORING",
        })

    # R1 exact control counts
    r1_controls = {
        "tm_confirmed_unique": m1["tm_confirmed_unique"],
        "fiu_confirmed_unique": m1["fiu_confirmed_unique"],
        "overlap_confirmed": m1["overlap_confirmed"],
        "app_unique_rows": m2["app_unique_rows"],
        "pkyc_unique_reviews": m3["pkyc_unique_reviews"],
        "pkyc_active_wallets": m3["pkyc_active_wallets"],
        "b5_added_conf": m1["b5_added_conf"],
    }

    step1_graded = {h: round(g1[h], 2) for h in ("ESB-VST", "AAR-OST", "ODE-FYN")}
    step2_graded = {h: round(g2[h], 2) for h in ("AAR-OST", "CPH-MTR", "ODE-FYN")}
    step3_graded = {h: round(g3[h], 2) for h in ("ODE-FYN", "KOL-SYD", "ESB-VST")}

    r5_falsification = {
        "F1_obs": round(obs_f1, 4),
        "F1_gold": round(gold_f1, 4),
        "F1_rival_pool": round(rival_f1, 4),
        "F2_obs": round(obs_f2, 4),
        "F2_gold": round(gold_f2, 4),
        "F2_rival_del": round(rival_f2, 4),
        "F3_obs": round(obs_f3, 4),
        "F3_gold": round(gold_f3, 4),
        "F3_rival_ctmc": round(rival_f3, 4),
        "f1_scale": 0.02,
        "f2_scale": 0.04,
        "f3_scale": 0.02,
        "composite_rmse_gold": round(g_fal, 2),
        "composite_rmse_pool": round(r_fal_pool, 2),
        "composite_rmse_del": round(r_fal_del, 2),
        "composite_rmse_ctmc": round(r_fal_ctmc, 2),
        "composite_rmse_reflex": round(r_fal_reflex, 2),
    }

    b5_max_tot = max(abs(golden[h] - tot_no_b5[h]) for h in HUBS)

    figures = {
        "seed": core.SEED,
        "as_of": WD.AS_OF,
        "books_close": WD.BOOKS_CLOSE,
        "call_top3_ordered": top3,
        "call_top3_set": top3_key,
        "runner_up": ranked_hubs[3],
        "margin_34_bps": round(margin_34, 2),
        "max_variant_spread_bps": round(max_spread, 2),
        "max_dev_hub": max_dev_hub,
        "margin_to_spread_ratio": round(margin_34 / max(max_spread, 1e-9), 2),
        "max_full_spread_bps": round(max_full_spread, 2),
        "max_full_spread_hub": max_full_spread_hub,
        "margin_to_full_spread_ratio": round(margin_34 / max(max_full_spread, 1e-9), 2),
        "grid_7d_gap_floor_wk": 0.25,
        "r1_controls": r1_controls,
        "archive_meta": {**m1, **m2, **m3, "days_2027_norm": d27_norm, "days_2027_freeze": d27_fz},
        "hub_table": hub_table,
        "step1_all_bps": {h: round(g1[h], 2) for h in HUBS},
        "step2_all_bps": {h: round(g2[h], 2) for h in HUBS},
        "step3_all_bps": {h: round(g3[h], 2) for h in HUBS},
        "step1_unrounded": {h: g1[h] for h in HUBS},
        "step2_unrounded": {h: g2[h] for h in HUBS},
        "step3_unrounded": {h: g3[h] for h in HUBS},
        "total_all_bps": {h: round(golden[h], 2) for h in HUBS},
        "step1_graded": step1_graded,
        "step2_graded": step2_graded,
        "step3_graded": step3_graded,
        "step1_bands": bands_c1,
        "step2_bands": bands_c2,
        "step3_bands": bands_c3,
        "step1_params": {
            "pA_norm": round(pA_sys[0], 4), "pB_norm": round(pB_sys[0], 4),
            "pA_freeze": round(pA_sys[1], 4), "pB_freeze": round(pB_sys[1], 4),
            "esb_tm_norm_day": round(esb_tm_norm, 3), "esb_tm_freeze_day": round(esb_tm_frz, 3),
        },
        "step2_params": {
            h: {"kF": round(f2[h][0], 3), "etaF": round(f2[h][1], 2), "kC": round(f2[h][2], 3), "etaC": round(f2[h][3], 2)}
            for h in HUBS
        },
        "step2_balance": {
            "aar_clawback_share": round(aar_cb_share, 4),
            "cph_clawback_share": round(cph_cb_share, 4),
            "aar_clawback_share_pct": round(aar_cb_share * 100.0, 1),
            "cph_clawback_share_pct": round(cph_cb_share * 100.0, 1),
            "aar_clawback_mean_dkk_m": round(aar_cb_amt, 4),
            "aar_nonclawback_mean_dkk_m": round(aar_ncb_amt, 4),
        },
        "step3_params": {
            h: {
                "q01": round(f3[h][0], 3), "q10": round(f3[h][1], 3),
                "nu0": round(f3[h][2], 3), "nu1": round(f3[h][3], 3),
                "pi1": round(f3[h][4], 4), "nu1_over_nu0": round(f3[h][3] / f3[h][2], 2),
            }
            for h in HUBS
        },
        "variants_step1": {n: {h: round(x[h], 2) for h in HUBS} for n, x in v1_list},
        "variants_step2": {n: {h: round(x[h], 2) for h in HUBS} for n, x in v2_list},
        "variants_step2_extra": {n: {h: round(x[h], 2) for h in HUBS} for n, x in v2_extra_list},
        "variants_step3": {n: {h: round(x[h], 2) for h in HUBS} for n, x in v3_list},
        "cartesian_64_summary": {
            "n_variants": len(cart_rows),
            "n_flips": sum(1 for r in cart_rows if r["answer"] != top3_key),
            "min_margin_34": round(min(r["margin_34"] for r in cart_rows), 2),
            "max_margin_34": round(max(r["margin_34"] for r in cart_rows), 2),
        },
        "sf_ablations": {
            "no_b5": {
                "answer": top3_str(tot_no_b5),
                "max_ch1_diff_bps": round(max(abs(g1[h] - g1_no_b5[h]) for h in HUBS), 4),
                "max_tot_diff_bps": round(b5_max_tot, 4),
                "max_tot_diff_bps_3dp": round(b5_max_tot, 3),
                "max_tot_diff_bps_2dp": round(b5_max_tot, 2),
                "esb_ch1": round(g1_no_b5["ESB-VST"], 2),
            },
            "bday_diff": {
                "answer": top3_str(tot_bday),
                "max_ch2_diff_bps": round(max(abs(g2[h] - g2_bday[h]) for h in HUBS), 4),
                "aar_ch2": round(g2_bday["AAR-OST"], 2),
            },
            "dkk_weighted": {
                "answer": top3_str(tot_dkkw),
                "max_ch2_diff_bps": round(max(abs(g2[h] - g2_dkkw[h]) for h in HUBS), 4),
                "aar_ch2": round(g2_dkkw["AAR-OST"], 2),
            },
            "uncond_cif": {
                "answer": top3_str(tot_uncond),
                "max_ch2_diff_bps": round(max(abs(g2[h] - g2_uncond[h]) for h in HUBS), 4),
                "aar_ch2": round(g2_uncond["AAR-OST"], 2),
            },
        },
        "hurried_channels": {
            "s1_pooled_chapman": {h: round(h1_pool[h], 2) for h in HUBS},
            "s1_direct": {h: round(h1_dir[h], 2) for h in HUBS},
            "s1_drop_freeze_ofs": {h: round(h1_ofs[h], 2) for h in HUBS},
            "s1_monthly_chapman": {h: round(h1_mon[h], 2) for h in HUBS},
            "s1_weekly_chapman": {h: round(h1_wk[h], 2) for h in HUBS},
            "s1_over_global_freeze": {h: round(h1_over[h], 2) for h in HUBS},
            "s2_naive_delete": {h: round(h2_del[h], 2) for h in HUBS},
            "s2_direct": {h: round(h2_dir[h], 2) for h in HUBS},
            "s2_ofs_5050": {h: round(h2_ofs[h], 2) for h in HUBS},
            "s2_cutoff_dur20": {h: round(h2_d20[h], 2) for h in HUBS},
            "s2_cutoff_dur40": {h: round(h2_d40[h], 2) for h in HUBS},
            "s2_over_all_clawbacks": {h: round(h2_over[h], 2) for h in HUBS},
            "s3_ctmc_noninformative": {h: round(h3_ctmc[h], 2) for h in HUBS},
            "s3_direct": {h: round(h3_dir[h], 2) for h in HUBS},
            "s3_latest_review": {h: round(h3_lat[h], 2) for h in HUBS},
            "s3_midpoint_locf": {h: round(h3_locf[h], 2) for h in HUBS},
            "s3_ofs_inv_gap": {h: round(h3_ofs[h], 2) for h in HUBS},
            "s3_cutoff_rev4": {h: round(h3_r4[h], 2) for h in HUBS},
            "s3_cutoff_gap90": {h: round(h3_g90[h], 2) for h in HUBS},
            "s3_over_global_sleeper": {h: round(h3_over[h], 2) for h in HUBS},
        },
        "routes_totals": {
            k: {
                "answer": top3_str(v),
                "top3_ordered": top3_ordered(v),
                "totals": {h: round(v[h], 2) for h in HUBS},
            }
            for k, v in lat.items()
        },
        "r5_falsification": r5_falsification,
        "r5_golden": {
            "F1_gold": round(gold_f1, 4),
            "F2_gold": round(gold_f2, 4),
            "F3_gold": round(gold_f3, 4),
        },
        "forcing_perturbations": perts,
    }

    # Build effort.json directly from the exact same objects
    effort = {
        "rubric": "v6",
        "core_prices": {
            "golden": 100.0,
            "S1": 60.0, "S2": 60.0, "S3": 60.0,
            "S1+S2": 35.0, "S1+S3": 35.0, "S2+S3": 35.0,
            "reflex": 10.0, "rigorous": 10.0, "cutoff": 10.0, "generous": 10.0, "hedge": 10.0,
        },
        "steps": {
            "step1": {"title": "2027 cross-border structuring leakage rate by hub (S1)", "hard": True, "share": 25.0},
            "step2": {"title": "2027 post-sunset APP/BEC push-payment fraud loss rate by hub (S2)", "hard": True, "share": 25.0},
            "step3": {"title": "2027 perpetual-KYC active mule-wallet illicit flow rate by hub (S3)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2023-2026 Kattegat clearing archives (shard b5 included, b7/b8 excluded, deduped)",
                "graded_as": "Supporting hygiene",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSVs, ETL landing log, crosswalk, and APPROVED_2027 workbook",
                "golden": r1_controls,
                "bands": {k: [round(v * 0.9985, 2), round(v * 1.0015, 2)] for k, v in r1_controls.items()},
                "passes": {
                    "quick": {
                        "tm_confirmed_unique": m1_no_b5["tm_confirmed_unique"],
                        "fiu_confirmed_unique": m1["fiu_confirmed_unique"],
                        "overlap_confirmed": m1["overlap_confirmed"],
                        "app_unique_rows": m2["app_raw_rows"],
                        "pkyc_unique_reviews": m3["pkyc_raw_reviews"],
                        "pkyc_active_wallets": m3["pkyc_active_wallets"],
                        "b5_added_conf": 0,
                    },
                    "careful": r1_controls,
                    "thorough": r1_controls,
                },
            },
            {
                "id": "R2",
                "name": "Projected 2027 cross-border structuring leakage rate (bps) by hub",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "tm_structuring_alerts_2024_2026.csv, fiu_correspondent_inquiries_2024_2026.csv, clearing_ops_calendar_2024_2026.csv",
                "golden": step1_graded,
                "bands": {h: bands_c1[h] for h in ("ESB-VST", "AAR-OST", "ODE-FYN")},
                "precedent": ["L120", "L101", "L03"],
                "passes": {
                    "quick": {h: round(h1_dir[h], 2) for h in ("ESB-VST", "AAR-OST", "ODE-FYN")},
                    "careful": {h: round(h1_pool[h], 2) for h in ("ESB-VST", "AAR-OST", "ODE-FYN")},
                    "thorough": step1_graded,
                },
            },
            {
                "id": "R3",
                "name": "Projected 2027 post-sunset APP/BEC push-payment fraud loss rate (bps) by hub",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "app_dispute_cases_2023_2026.csv",
                "golden": step2_graded,
                "bands": {h: bands_c2[h] for h in ("AAR-OST", "CPH-MTR", "ODE-FYN")},
                "precedent": ["L121", "L12"],
                "passes": {
                    "quick": {h: round(h2_dir[h], 2) for h in ("AAR-OST", "CPH-MTR", "ODE-FYN")},
                    "careful": {h: round(h2_del[h], 2) for h in ("AAR-OST", "CPH-MTR", "ODE-FYN")},
                    "thorough": step2_graded,
                },
            },
            {
                "id": "R4",
                "name": "Projected 2027 pKYC active mule-wallet illicit flow rate (bps) by hub",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "pkyc_wallet_reviews_2024_2026.csv, pkyc_monitored_wallet_roster_2024_2026.csv",
                "golden": step3_graded,
                "bands": {h: bands_c3[h] for h in ("ODE-FYN", "KOL-SYD", "ESB-VST")},
                "precedent": ["L97", "L08", "L28"],
                "passes": {
                    "quick": {h: round(h3_dir[h], 2) for h in ("ODE-FYN", "KOL-SYD", "ESB-VST")},
                    "careful": {h: round(h3_ctmc[h], 2) for h in ("ODE-FYN", "KOL-SYD", "ESB-VST")},
                    "thorough": step3_graded,
                },
            },
            {
                "id": "R5",
                "name": "Native-unit archive falsification diagnostics F1, F2, and F3",
                "graded_as": "Supporting verification",
                "figure": "r5_golden",
                "depends": ["R2", "R3", "R4"],
                "independent": "observable 2023-2026 archive statistics (zero target observation)",
                "golden": {
                    "F1_gold": round(gold_f1, 4),
                    "F2_gold": round(gold_f2, 4),
                    "F3_gold": round(gold_f3, 4),
                },
                "bands": {
                    "F1_gold": [round(obs_f1 - 0.02, 4), round(obs_f1 + 0.02, 4)],
                    "F2_gold": [round(obs_f2 - 0.15, 4), round(obs_f2 + 0.15, 4)],
                    "F3_gold": [round(obs_f3 - 0.04, 4), round(obs_f3 + 0.04, 4)],
                },
                "precedent": ["L60", "L28"],
                "passes": {
                    "quick": {"F1_gold": 0.0, "F2_gold": 0.0, "F3_gold": 0.0},
                    "careful": {
                        "value": {"F1_gold": round(rival_f1, 4), "F2_gold": 0.0, "F3_gold": 0.0},
                        "grade": "partly",
                        "why": "Careful pass checks marginal alert flatness, clawback year/DKK balance, and CTMC transition matrices without checking F1 overlap, F2 duration slope, or F3 arrival contrast.",
                    },
                    "thorough": {
                        "F1_gold": round(gold_f1, 4),
                        "F2_gold": round(gold_f2, 4),
                        "F3_gold": round(gold_f3, 4),
                    },
                },
            },
            {
                "id": "R6",
                "name": "Final 2027 Group Internal Audit Top-3 Mandatory Onsite Examination Slate",
                "graded_as": "Recommendation",
                "figure": "call_top3_set",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": top3_key,
                "precedent": ["L120", "L121", "L97"],
                "passes": {
                    "quick": top3_str(lat["direct"]),
                    "careful": top3_str(lat["reflex"]),
                    "thorough": top3_key,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Automated TM and external FIU structuring capture both collapse during statutory close-freeze blocks while cross-border structuring surges, leaving marginal daily alert counts nearly flat.",
                "rescues": ["R2"],
            },
            {
                "sentence": "The discontinued 2023-2026 bilateral clawback pilot terminated early and pre-empted slow competing outcomes under opposite-signed non-proportional fraud versus clearing duration hazards.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Event-triggered perpetual-KYC review arrival rates differ sharply between illicit mule and clean wallet states, so raw shares and standard Markov models recover visit-weighted shares instead of time-in-state occupancy.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": top3_key, "golden": True},
            {"name": "direct", "answer": top3_str(lat["direct"])},
            {"name": "reflex", "answer": top3_str(lat["reflex"])},
            {"name": "rigorous", "answer": top3_str(lat["rigorous"])},
            {"name": "cutoff", "answer": top3_str(lat["cutoff"])},
            {"name": "generous", "answer": top3_str(lat["generous"])},
            {"name": "hedge", "answer": top3_str(lat["hedge"])},
            {"name": "ofs_S1", "answer": top3_str(lat["ofs_S1"])},
            {"name": "ofs_S2", "answer": top3_str(lat["ofs_S2"])},
            {"name": "ofs_S3", "answer": top3_str(lat["ofs_S3"])},
            {"name": "over_S1", "answer": top3_str(lat["over_S1"])},
            {"name": "over_S2", "answer": top3_str(lat["over_S2"])},
            {"name": "over_S3", "answer": top3_str(lat["over_S3"])},
        ],
        "forcing": {
            "kind": "choice",
            "golden_answer": top3_key,
            "golden_family": [
                {"name": r["name"], "answer": r["answer"], "margin_34": r["margin_34"]}
                for r in cart_rows
            ],
            "shortcuts": [
                {"name": k, "answer": top3_str(lat[k])}
                for k in (
                    "direct", "reflex", "rigorous", "cutoff", "generous", "hedge",
                    "S1_dropped", "S2_dropped", "S3_dropped",
                    "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3",
                )
            ],
            "perturbations": perts,
        },
        "factorial": {
            "golden_answer": top3_key,
            "reflex_route": {"answer": top3_str(lat["reflex"])},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "regime-stratified freeze-block dual-channel capture-recapture MLE",
                    "precedent": ["L120", "L101", "L03"],
                    "dropped": {"answer": top3_str(lat["S1_dropped"]), "results_moved": ["R2"]},
                    "alone": {"answer": top3_str(lat["S2+S3_dropped"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "non-proportional competing-risk cause-specific Weibull integration with clawback hazard zeroed",
                    "precedent": ["L121", "L12"],
                    "dropped": {"answer": top3_str(lat["S2_dropped"]), "results_moved": ["R3"]},
                    "alone": {"answer": top3_str(lat["S1+S3_dropped"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "exact 2-state continuous-time MMPP MLE separating state occupancy from review intensity",
                    "precedent": ["L97", "L08", "L28"],
                    "dropped": {"answer": top3_str(lat["S3_dropped"]), "results_moved": ["R4"]},
                    "alone": {"answer": top3_str(lat["S1+S2_dropped"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "ETL a1-b5 shard reconciliation, b7/b8 scope exclusion, legacy crosswalk, and deduplication",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    return figures, effort


def main():
    target_dir = os.path.join(TASK_DIR, "target")
    figures, effort = compute_all(target_dir)

    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    with open(fig_path, "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)
        fh.write("\n")
    with open(eff_path, "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")

    print("Top-3 call:", figures["call_top3_ordered"], "| margin_34:", figures["margin_34_bps"],
          "bps | max_spread:", figures["max_variant_spread_bps"], "bps | flips:", figures["cartesian_64_summary"]["n_flips"])
    print("b5 ablation:", figures["sf_ablations"]["no_b5"])
    print("Falsification:", figures["r5_falsification"])


if __name__ == "__main__":
    main()
