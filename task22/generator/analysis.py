#!/usr/bin/env python3
"""
task22/generator/analysis.py
============================
Reads ONLY the shipped CSVs under task22/target/, cleans all Layer 1 operational mess from
scratch, computes all three independent steps (E1 overhead linkage false-merge recovery,
E2 FLISR stale-RTU cache-TTL per-feeder CTMC rescaling, E3 underground cable OMS-anchoring
decompression), runs all 15x15x15 = 3,375 Cartesian variants, +/-20% forcing perturbations,
all shortcut and run routes, and held-out 2026 contrasts F1/F2/F3, then writes
task22/generator/figures.json and task22/generator/effort.json from one single source of truth.
"""
import datetime as dt
import json
import math
import os
import sys
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as W  # noqa: E402

AREAS = W.AREAS
N_AREAS = len(AREAS)
AREA_TO_IDX = {a: i for i, a in enumerate(AREAS)}
FEEDER_CLASSES = ["ALPINE_BARE", "RURAL_WOOD", "PERI_URBAN", "IND_SPUR"]
CLS_TO_IDX = {c: i for i, c in enumerate(FEEDER_CLASSES)}
CABLE_CLASSES = ["XLPE_20KV", "PAPER_OIL_20KV", "RMU_SWITCHGEAR"]
CBL_TO_IDX = {c: i for i, c in enumerate(CABLE_CLASSES)}
TIER_NAMES = {0: "Defer", 1: "Hold", 2: "Activate"}


def _sigmoid(z):
    z = np.clip(z, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def _probit(z):
    return ndtr(np.clip(z, -8.0, 8.0))


def _cloglog(z):
    z = np.clip(z, -20.0, 4.0)
    return 1.0 - np.exp(-np.exp(z))


def _parse_mixed_date(series):
    """Parse mixed ISO YYYY-MM-DD and European DD/MM/YYYY date strings cleanly."""
    s = series.astype(str).str.strip()
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    eur = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    parsed = iso.fillna(eur)
    assert not parsed.isna().any(), f"Unparseable dates found: {s[parsed.isna()].head().tolist()}"
    return parsed


def _norm_area(series):
    s = series.astype(str).str.strip().str.title()
    bad = set(s.unique()) - set(AREAS)
    assert not bad, f"Unknown areas after normalization: {bad}"
    return s


def _clean_table(path, pk, status_col=None, date_cols=(), area_col="area"):
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    n_raw = len(raw)
    df = raw.copy()
    if area_col and area_col in df.columns:
        df[area_col] = _norm_area(df[area_col])
    if pk in df.columns:
        df[pk] = df[pk].str.strip().str.upper()
    df = df.drop_duplicates(subset=[pk], keep="first").copy()
    n_after_dedup = len(df)
    n_dups = n_raw - n_after_dedup
    n_excluded_status = 0
    if status_col and status_col in df.columns:
        st = df[status_col].str.strip().str.upper()
        keep = ~st.isin(["CANCELLED", "TEST"])
        n_excluded_status = int((~keep).sum())
        df = df[keep].copy()
    for dc in date_cols:
        if dc in df.columns:
            df[dc + "_dt"] = _parse_mixed_date(df[dc])
            df[dc + "_iso"] = df[dc + "_dt"].dt.strftime("%Y-%m-%d")
    df = df.reset_index(drop=True)
    meta = {
        "raw_rows": int(n_raw),
        "duplicates_removed": int(n_dups),
        "status_excluded": int(n_excluded_status),
        "clean_rows": int(len(df)),
    }
    return df, meta


def load_clean_pack(target_dir):
    """Load and clean all 12 operational CSVs from target_dir (never touches distractors)."""
    F = W.FILES
    plan = pd.read_csv(os.path.join(target_dir, F["plan"]))
    plan["area"] = _norm_area(plan["area"])
    plan = plan.set_index("area").loc[AREAS].reset_index()

    call_df, m_call = _clean_table(os.path.join(target_dir, F["call_tickets"]), "ticket_id", "record_status", ("event_date",))
    crew_df, m_crew = _clean_table(os.path.join(target_dir, F["crew_orders"]), "order_id", "record_status", ("event_date",))
    link_df, m_link = _clean_table(os.path.join(target_dir, F["linkage"]), "link_id", None, ("event_date",))
    fpi_df, m_fpi = _clean_table(os.path.join(target_dir, F["fpi_log"]), "fpi_log_id", "record_status", ("event_date",))

    reg_df, m_reg = _clean_table(os.path.join(target_dir, F["feeder_reg"]), "feeder_id", None, ())
    rtu_df, m_rtu = _clean_table(os.path.join(target_dir, F["rtu_log"]), "poll_id", "rtu_status", ())
    flisr_df, m_flisr = _clean_table(os.path.join(target_dir, F["flisr_hist"]), "fault_id", "record_status", ("fault_date",))

    oms_df, m_oms = _clean_table(os.path.join(target_dir, F["ug_oms"]), "outage_id", "record_status", ("outage_date",))
    desk_df, m_desk = _clean_table(os.path.join(target_dir, F["desk_audit"]), "audit_id", "record_status", ("audit_date",))
    ami_df, m_ami = _clean_table(os.path.join(target_dir, F["ami_blind"]), "ami_ver_id", "record_status", ("verify_date",))

    # Numeric conversions
    call_df["ticket_cmi"] = call_df["ticket_cmi"].astype(float)
    call_df["caller_count"] = call_df["caller_count"].astype(int)
    crew_df["crew_cmi"] = crew_df["crew_cmi"].astype(float)
    fpi_df["fault_current_a"] = fpi_df["fault_current_a"].astype(float)
    for c in ("length_km", "expected_faults_2028", "manual_excess_min", "hist_poll_hr", "hist_cache_ttl_hr", "plan_2028_poll_hr", "plan_2028_cache_ttl_hr"):
        reg_df[c] = reg_df[c].astype(float)
    for c in ("rated_kva", "switch_count", "customers_2028"):
        reg_df[c] = reg_df[c].astype(int)
    flisr_df["restoration_min"] = flisr_df["restoration_min"].astype(float)
    oms_df["customers_affected"] = oms_df["customers_affected"].astype(int)
    oms_df["oms_provisional_min"] = oms_df["oms_provisional_min"].astype(float)
    desk_df["desk_reconciled_min"] = desk_df["desk_reconciled_min"].astype(float)
    ami_df["ami_verified_min"] = ami_df["ami_verified_min"].astype(float)
    ami_df["meter_sample_count"] = ami_df["meter_sample_count"].astype(int)

    # Normalize join keys
    link_df["ticket_id"] = link_df["ticket_id"].str.strip().str.upper()
    link_df["order_id"] = link_df["order_id"].str.strip().str.upper()
    fpi_df["ticket_id"] = fpi_df["ticket_id"].str.strip().str.upper()
    desk_df["outage_id"] = desk_df["outage_id"].str.strip().str.upper()
    ami_df["outage_id"] = ami_df["outage_id"].str.strip().str.upper()

    controls = {
        "call_center_tickets": m_call,
        "crew_dispatch_tickets": m_crew,
        "legacy_overhead_linkage": m_link,
        "substation_fpi_phase_log": m_fpi,
        "feeder_automation_register": m_reg,
        "rtu_heartbeat_log": m_rtu,
        "flisr_fault_history": m_flisr,
        "underground_oms_provisional": m_oms,
        "desk_audit_reconciliations": m_desk,
        "ami_blind_verification": m_ami,
    }
    return {
        "plan": plan,
        "call": call_df,
        "crew": crew_df,
        "link": link_df,
        "fpi": fpi_df,
        "reg": reg_df,
        "rtu": rtu_df,
        "flisr": flisr_df,
        "oms": oms_df,
        "desk": desk_df,
        "ami": ami_df,
        "controls": controls,
    }


# ======================================================================================
# STEP 1: OVERHEAD FEEDER OUTAGE SAIDI E1 (CONFLICT-MARKER FALSE-MERGE RECOVERY)
# ======================================================================================

def _s1_design_matrix(area, cls, cell_size, day_tot, mode="base"):
    n = len(area)
    cols = [np.ones(n)]
    for a in range(1, N_AREAS):
        cols.append((area == a).astype(float))
    for c in range(1, len(FEEDER_CLASSES)):
        cols.append((cls == c).astype(float))
    lcs = np.log(np.maximum(cell_size, 1.0))
    ldt = np.log(np.maximum(day_tot, 1.0))
    cols.append(lcs)
    cols.append(ldt)
    if mode == "interact":
        is_storm_cls = ((cls == 0) | (cls == 1)).astype(float)
        cols.append(is_storm_cls * lcs)
        cols.append(is_storm_cls * ldt)
    elif mode == "quad":
        cols.append(lcs ** 2)
        cols.append(ldt ** 2)
    return np.column_stack(cols)


def _s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr,
                         q_eff_area, e0_area, link="logit", mode="base",
                         year_min=0, weighted=False, per_area=False):
    link_fn = {"logit": _sigmoid, "probit": _probit, "cloglog": _cloglog}[link]
    mask = (p_fpi == 1) & (p_yr >= year_min)

    if per_area:
        f_pred_all = np.zeros(len(p_area))
        for a in range(N_AREAS):
            ma = mask & (p_area == a)
            ya = p_conf[ma].astype(float)
            wa = p_cmi[ma] / np.mean(p_cmi[ma]) if weighted else np.ones(int(np.sum(ma)))
            Xa = np.column_stack([
                np.ones(int(np.sum(ma))),
                (p_cls[ma] == 1).astype(float),
                (p_cls[ma] == 2).astype(float),
                (p_cls[ma] == 3).astype(float),
                np.log(np.maximum(p_cs[ma], 1.0)),
                np.log(np.maximum(p_dt[ma], 1.0)),
            ])
            e0 = e0_area[a]
            qe = q_eff_area[a]

            def nll(b):
                f = link_fn(Xa @ b)
                p = np.clip(e0 + (qe - e0) * f, 1e-6, 1.0 - 1e-6)
                return -float(np.sum(wa * (ya * np.log(p) + (1.0 - ya) * np.log(1.0 - p)))) + 0.05 * float(np.sum(b[1:] ** 2))

            res = minimize(nll, np.zeros(Xa.shape[1]), method="BFGS")
            pa = p_area == a
            Xp = np.column_stack([
                np.ones(int(np.sum(pa))),
                (p_cls[pa] == 1).astype(float),
                (p_cls[pa] == 2).astype(float),
                (p_cls[pa] == 3).astype(float),
                np.log(np.maximum(p_cs[pa], 1.0)),
                np.log(np.maximum(p_dt[pa], 1.0)),
            ])
            f_pred_all[pa] = link_fn(Xp @ res.x)
        return f_pred_all

    X = _s1_design_matrix(p_area[mask], p_cls[mask], p_cs[mask], p_dt[mask], mode=mode)
    y = p_conf[mask].astype(float)
    w = (p_cmi[mask] / np.mean(p_cmi[mask])) if weighted else np.ones(int(np.sum(mask)))
    e0_vec = e0_area[p_area[mask]]
    qe_vec = q_eff_area[p_area[mask]]

    def nll(b):
        f = link_fn(X @ b)
        p = np.clip(e0_vec + (qe_vec - e0_vec) * f, 1e-6, 1.0 - 1e-6)
        return -float(np.sum(w * (y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))) + 0.05 * float(np.sum(b[1:] ** 2))

    res = minimize(nll, np.zeros(X.shape[1]), method="BFGS")
    X_all = _s1_design_matrix(p_area, p_cls, p_cs, p_dt, mode=mode)
    return link_fn(X_all @ res.x)


def run_step1(data):
    plan = data["plan"]
    n_cust = plan["served_customers_2028"].to_numpy(dtype=float)
    ov_scale = plan["overhead_exposure_scale_2028"].to_numpy(dtype=float)

    call = data["call"]
    crew = data["crew"]
    link = data["link"]
    fpi = data["fpi"]

    # Base CMI (direct 4-key deduplication): all Feed A tickets + all Feed B orders NOT present in linkage
    linked_orders = set(link["order_id"])
    unlinked_crew = crew[~crew["order_id"].isin(linked_orders)]
    base_cmi_area = np.zeros(N_AREAS)
    for a_idx, area in enumerate(AREAS):
        ca = float(call.loc[call["area"] == area, "ticket_cmi"].sum())
        cb = float(unlinked_crew.loc[unlinked_crew["area"] == area, "crew_cmi"].sum())
        base_cmi_area[a_idx] = ca + cb

    # Daily total tickets (Feed A + Feed B) and 4-key cell size (Feed A + Feed B)
    day_a = call.groupby(["area", "event_date_iso"]).size()
    day_b = crew.groupby(["area", "event_date_iso"]).size()
    day_tot_ser = day_a.add(day_b, fill_value=0).astype(int)

    key_cols = ["area", "event_date_iso", "substation_sector", "feeder_class", "cause_code"]
    cell_a = call.groupby(key_cols).size()
    cell_b = crew.groupby(key_cols).size()
    cell_size_ser = cell_a.add(cell_b, fill_value=0).astype(int)

    # Enrich linked pairs with crew_cmi, repaired_phase, fpi_phase, day_tot, cell_size
    pairs = link.merge(crew[["order_id", "crew_cmi", "repaired_phase"]], on="order_id", how="left", validate="one_to_one")
    pairs = pairs.merge(fpi[["ticket_id", "fpi_phase"]], on="ticket_id", how="left", validate="one_to_one")
    pairs["day_tot"] = pairs.set_index(["area", "event_date_iso"]).index.map(day_tot_ser).to_numpy(dtype=int)
    pairs["cell_size"] = pairs.set_index(key_cols).index.map(cell_size_ser).to_numpy(dtype=int)
    pairs["has_fpi"] = pairs["fpi_phase"].notna().astype(int)
    pairs["conflict"] = np.where(pairs["has_fpi"] == 1, (pairs["fpi_phase"] != pairs["repaired_phase"]).astype(int), -1)
    pairs["area_idx"] = pairs["area"].map(AREA_TO_IDX).to_numpy(dtype=int)
    pairs["cls_idx"] = pairs["feeder_class"].map(CLS_TO_IDX).to_numpy(dtype=int)
    pairs["year_idx"] = pairs["event_date_dt"].dt.year.to_numpy(dtype=int) - 2023

    p_area = pairs["area_idx"].to_numpy(dtype=int)
    p_cls = pairs["cls_idx"].to_numpy(dtype=int)
    p_cs = pairs["cell_size"].to_numpy(dtype=int)
    p_dt = pairs["day_tot"].to_numpy(dtype=int)
    p_fpi = pairs["has_fpi"].to_numpy(dtype=int)
    p_conf = pairs["conflict"].to_numpy(dtype=int)
    p_cmi = pairs["crew_cmi"].to_numpy(dtype=float)
    p_yr = pairs["year_idx"].to_numpy(dtype=int)

    # Baseline calm-day isolated FPI phase-coding noise e0
    iso = (p_fpi == 1) & (p_dt <= 4) & (p_cs == 2)
    e0_pool = float(np.mean(p_conf[iso]))
    e0_pool_arr = np.full(N_AREAS, e0_pool)
    e0_area = np.array([
        float(np.mean(p_conf[iso & (p_area == a)])) if int(np.sum(iso & (p_area == a))) >= 30 else e0_pool
        for a in range(N_AREAS)
    ])

    # Distinct-pair phase collision probability q_eff(a) from empirical phase distribution in crew_dispatch_tickets
    q_ph = np.zeros(N_AREAS)
    for a_idx, area in enumerate(AREAS):
        ph_counts = crew.loc[crew["area"] == area, "repaired_phase"].value_counts(normalize=True)
        q_ph[a_idx] = 1.0 - float(np.sum(ph_counts.to_numpy(dtype=float) ** 2))
    q_eff_area = (1.0 - e0_pool) * q_ph + e0_pool * (1.0 - 0.5 * q_ph)
    q_eff_23 = np.full(N_AREAS, 2.0 / 3.0)

    def saidi_from_f(f_pair):
        out = np.zeros(N_AREAS)
        for a in range(N_AREAS):
            recov = float(np.sum(f_pair[p_area == a] * p_cmi[p_area == a]))
            out[a] = ((base_cmi_area[a] + recov) / 4.0) * ov_scale[a] / n_cust[a]
        return out

    def stratified_inversion(shrink=0.0):
        cg_all = (p_cls >= 2).astype(int)
        dg_all = np.where(p_dt <= 5, 0, np.where(p_dt <= 18, 1, 2))
        s_all = p_area * 6 + cg_all * 3 + dg_all
        f_pair = np.zeros(len(p_area))
        prior_f = {}
        e0_m = float(np.mean(e0_pool_arr))
        qe_m = float(np.mean(q_eff_area))
        for cg in (0, 1):
            for dg in (0, 1, 2):
                m = (p_fpi == 1) & (cg_all == cg) & (dg_all == dg)
                r = float(np.mean(p_conf[m])) if np.any(m) else 0.02
                prior_f[(cg, dg)] = float(np.clip((r - e0_m) / max(qe_m - e0_m, 0.1), 0.0, 1.0))
        for a in range(N_AREAS):
            e0 = e0_pool_arr[a]
            qe = q_eff_area[a]
            for cg in (0, 1):
                for dg in (0, 1, 2):
                    sid = a * 6 + cg * 3 + dg
                    m_fpi = (s_all == sid) & (p_fpi == 1)
                    n_fpi = int(np.sum(m_fpi))
                    if n_fpi > 0:
                        r_obs = float(np.mean(p_conf[m_fpi]))
                        f_raw = float(np.clip((r_obs - e0) / max(qe - e0, 0.1), 0.0, 1.0))
                        f_hat = (n_fpi * f_raw + shrink * prior_f[(cg, dg)]) / (n_fpi + shrink)
                    else:
                        f_hat = prior_f[(cg, dg)]
                    f_pair[s_all == sid] = f_hat
        return saidi_from_f(f_pair)

    f_gold = _s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, link="logit", mode="base")
    gold = saidi_from_f(f_gold)

    variants = [
        ("V1_logit_base", gold),
        ("V2_probit", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, link="probit"))),
        ("V3_cloglog", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, link="cloglog"))),
        ("V4_interact", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, link="logit", mode="interact"))),
        ("V5_quad", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, link="logit", mode="quad"))),
        ("V6_per_area", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, per_area=True))),
        ("V7_strat_raw", stratified_inversion(shrink=0.0)),
        ("V8_strat_eb15", stratified_inversion(shrink=15.0)),
        ("V9_strat_eb40", stratified_inversion(shrink=40.0)),
        ("V10_area_e0", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_area))),
        ("V11_q23", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_23, e0_pool_arr))),
        ("V12_cmi_wls", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, weighted=True))),
        ("V13_int_probit", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, link="probit", mode="interact"))),
        ("V14_per_area_wls", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, weighted=True, per_area=True))),
        ("V15_quad_probit", saidi_from_f(_s1_fit_conflict_glm(p_area, p_cls, p_cs, p_dt, p_fpi, p_conf, p_cmi, p_yr, q_eff_area, e0_pool_arr, link="probit", mode="quad"))),
    ]

    direct = saidi_from_f(np.zeros(len(p_area)))

    # Rigorous standard: independent-field Fellegi-Sunter blocking on date
    combined_ab = pd.concat([
        call[["area", "substation_sector", "feeder_class", "cause_code"]],
        crew[["area", "substation_sector", "feeder_class", "cause_code"]],
    ], ignore_index=True)
    f_fs = np.zeros(len(p_area))
    for a_idx, area in enumerate(AREAS):
        sub_ab = combined_ab[combined_ab["area"] == area]
        ps = sub_ab["substation_sector"].value_counts(normalize=True).to_numpy(dtype=float)
        pc = sub_ab["feeder_class"].value_counts(normalize=True).to_numpy(dtype=float)
        pk = sub_ab["cause_code"].value_counts(normalize=True).to_numpy(dtype=float)
        u_indep = float(np.sum(ps ** 2) * np.sum(pc ** 2) * np.sum(pk ** 2))
        pa_m = p_area == a_idx
        f_fs[pa_m] = np.clip(u_indep * p_dt[pa_m] * 0.25, 0.0, 0.10)
    rigorous = saidi_from_f(f_fs)

    # One-fact shortcut: unstratified area-pooled FPI conflict rate
    f_ofs = np.zeros(len(p_area))
    pooled_fpi_conflict = {}
    for a_idx, area in enumerate(AREAS):
        m = (p_fpi == 1) & (p_area == a_idx)
        r_pool = float(np.mean(p_conf[m]))
        pooled_fpi_conflict[area] = r_pool
        f_ofs[p_area == a_idx] = float(np.clip((r_pool - e0_pool) / (q_eff_area[a_idx] - e0_pool), 0.0, 1.0))
    ofs = saidi_from_f(f_ofs)

    cutoff = saidi_from_f(((p_fpi == 1) & (p_conf == 1)).astype(float))
    cutoff_d12 = saidi_from_f((p_dt >= 12).astype(float))
    cutoff_d25 = saidi_from_f((p_dt >= 25).astype(float))
    over = saidi_from_f(np.ones(len(p_area)))
    hedge = 0.5 * direct + 0.5 * ofs

    # Held-out 2026 contrast F1
    tr_m = (p_fpi == 1) & (p_yr < 3)
    X_tr = _s1_design_matrix(p_area[tr_m], p_cls[tr_m], p_cs[tr_m], p_dt[tr_m])
    y_tr = p_conf[tr_m].astype(float)
    e0_tr = e0_pool_arr[p_area[tr_m]]
    qe_tr = q_eff_area[p_area[tr_m]]

    def nll_tr(b):
        p = np.clip(e0_tr + (qe_tr - e0_tr) * _sigmoid(X_tr @ b), 1e-6, 1.0 - 1e-6)
        return -float(np.sum(y_tr * np.log(p) + (1.0 - y_tr) * np.log(1.0 - p))) + 0.05 * float(np.sum(b[1:] ** 2))

    b_tr = minimize(nll_tr, np.zeros(X_tr.shape[1]), method="BFGS").x
    te_hi = (p_yr == 3) & (p_fpi == 1) & (p_cls <= 1) & (p_dt >= 10)
    te_lo = (p_yr == 3) & (p_fpi == 1) & (p_dt <= 5)
    f1_obs = float(np.mean(p_conf[te_hi]) - np.mean(p_conf[te_lo]))

    def pred_p_2026(mask, f_vals):
        return float(np.mean(e0_pool + (q_eff_area[p_area[mask]] - e0_pool) * f_vals))

    X_hi = _s1_design_matrix(p_area[te_hi], p_cls[te_hi], p_cs[te_hi], p_dt[te_hi])
    X_lo = _s1_design_matrix(p_area[te_lo], p_cls[te_lo], p_cs[te_lo], p_dt[te_lo])
    f1_gold = pred_p_2026(te_hi, _sigmoid(X_hi @ b_tr)) - pred_p_2026(te_lo, _sigmoid(X_lo @ b_tr))
    f1_direct = 0.0
    f1_rig = pred_p_2026(te_hi, f_fs[te_hi]) - pred_p_2026(te_lo, f_fs[te_lo])
    f1_ofs = pred_p_2026(te_hi, f_ofs[te_hi]) - pred_p_2026(te_lo, f_ofs[te_lo])

    # Summary stats per area for workbook
    area_summary = []
    for a_idx, area in enumerate(AREAS):
        m_p = p_area == a_idx
        m_fpi = m_p & (p_fpi == 1)
        m_alp = m_p & (p_cls <= 1)
        m_urb = m_p & (p_cls >= 2)
        area_summary.append({
            "area": area,
            "call_tickets": int((call["area"] == area).sum()),
            "crew_orders": int((crew["area"] == area).sum()),
            "linked_pairs": int(np.sum(m_p)),
            "fpi_pairs": int(np.sum(m_fpi)),
            "fpi_cov_alpine_rural": float(np.mean(p_fpi[m_alp])) if np.any(m_alp) else 0.0,
            "fpi_cov_urban_ind": float(np.mean(p_fpi[m_urb])) if np.any(m_urb) else 0.0,
            "fpi_conflict_pooled": pooled_fpi_conflict[area],
            "q_eff": float(q_eff_area[a_idx]),
            "base_cmi_4yr": float(base_cmi_area[a_idx]),
            "recov_cmi_4yr": float(np.sum(f_gold[m_p] * p_cmi[m_p])),
            "mean_f_hat": float(np.mean(f_gold[m_p])),
            "e1_direct": float(direct[a_idx]),
            "e1_rigorous": float(rigorous[a_idx]),
            "e1_ofs": float(ofs[a_idx]),
            "e1_golden": float(gold[a_idx]),
        })

    return {
        "golden": gold,
        "variants": variants,
        "direct": direct,
        "rigorous": rigorous,
        "hurried": direct,
        "ofs": ofs,
        "cutoff": cutoff,
        "cutoff_d12": cutoff_d12,
        "cutoff_d25": cutoff_d25,
        "over": over,
        "hedge": hedge,
        "e0_pool": e0_pool,
        "q_eff_area": q_eff_area,
        "f1": {"obs": f1_obs, "golden": f1_gold, "direct": f1_direct, "rigorous": f1_rig, "ofs": f1_ofs},
        "area_summary": area_summary,
    }


# ======================================================================================
# STEP 2: FLISR STALE-RTU EXCESS SAIDI E2 (PER-FEEDER CTMC CACHE-TTL RESCALING)
# ======================================================================================

def _ctmc_p11(pi_d, lam_sum, delta):
    return pi_d + (1.0 - pi_d) * np.exp(-lam_sum * delta)


def _ctmc_stale(pi_d, lam_sum, delta, ttl_hr):
    k = int(round(ttl_hr / delta))
    p11 = _ctmc_p11(pi_d, lam_sum, delta)
    return pi_d * (p11 ** (k - 1))


def _s2_transitions(polls_sub):
    prev = polls_sub[:, :-1]
    curr = polls_sub[:, 1:]
    n00 = np.sum((prev == 0) & (curr == 0), axis=1).astype(float)
    n01 = np.sum((prev == 0) & (curr == 1), axis=1).astype(float)
    n10 = np.sum((prev == 1) & (curr == 0), axis=1).astype(float)
    n11 = np.sum((prev == 1) & (curr == 1), axis=1).astype(float)
    return n00, n01, n10, n11


def run_step2(data):
    plan = data["plan"]
    n_cust = plan["served_customers_2028"].to_numpy(dtype=float)

    reg = data["reg"].copy()
    reg["area_idx"] = reg["area"].map(AREA_TO_IDX).to_numpy(dtype=int)
    reg = reg.sort_values(["area_idx", "feeder_id"], kind="mergesort").reset_index(drop=True)
    n_f = len(reg)
    fa = reg["area_idx"].to_numpy(dtype=int)
    v_2028 = reg["plan_2028_cache_ttl_hr"].to_numpy(dtype=float)
    delta_hist = float(reg["hist_poll_hr"].iloc[0])
    v_hist = float(reg["hist_cache_ttl_hr"].iloc[0])
    delta_2028 = float(reg["plan_2028_poll_hr"].iloc[0])
    exp_weight = (
        reg["expected_faults_2028"].to_numpy(dtype=float)
        * reg["customers_2028"].to_numpy(dtype=float)
        * reg["manual_excess_min"].to_numpy(dtype=float)
    )
    fid_to_idx = {fid: i for i, fid in enumerate(reg["feeder_id"])}

    rtu = data["rtu"].copy()
    rtu["f_idx"] = rtu["feeder_id"].map(fid_to_idx)
    assert not rtu["f_idx"].isna().any(), "Unmapped feeder_id in rtu_heartbeat_log"
    rtu["ts_dt"] = pd.to_datetime(rtu["poll_ts_utc"], format="%Y-%m-%d %H:%M:%S")
    rtu = rtu.sort_values(["f_idx", "ts_dt"], kind="mergesort").reset_index(drop=True)
    n_polls = len(rtu) // n_f
    assert n_polls * n_f == len(rtu), "Uneven poll grid across feeders"
    polls = (rtu["rtu_status"].to_numpy() == "FAIL").astype(np.int8).reshape(n_f, n_polls)
    ts_grid = rtu["ts_dt"].to_numpy()[:n_polls]
    half = int(np.sum(ts_grid < np.datetime64("2026-01-01")))

    # Historical FLISR faults & lockouts by feeder and year
    flisr = data["flisr"].copy()
    flisr["f_idx"] = flisr["feeder_id"].map(fid_to_idx)
    flisr["yr"] = flisr["fault_date_dt"].dt.year.to_numpy(dtype=int)
    flisr["is_lock"] = (flisr["flisr_outcome"] == "STALE_LOCKOUT").astype(int)
    hist_f25 = np.zeros(n_f, dtype=int)
    hist_l25 = np.zeros(n_f, dtype=int)
    hist_f26 = np.zeros(n_f, dtype=int)
    hist_l26 = np.zeros(n_f, dtype=int)
    for (fi, yr), grp in flisr.groupby(["f_idx", "yr"]):
        if yr == 2025:
            hist_f25[int(fi)] = len(grp)
            hist_l25[int(fi)] = int(grp["is_lock"].sum())
        elif yr == 2026:
            hist_f26[int(fi)] = len(grp)
            hist_l26[int(fi)] = int(grp["is_lock"].sum())

    def fit_ctmc(polls_sub, prior_w=1.0, stationary_pi=False, multi_lag=False):
        n00, n01, n10, n11 = _s2_transitions(polls_sub)
        p01_area = np.zeros(N_AREAS)
        p10_area = np.zeros(N_AREAS)
        for a in range(N_AREAS):
            m = fa == a
            p01_area[a] = np.sum(n01[m]) / max(np.sum(n00[m] + n01[m]), 1.0)
            p10_area[a] = np.sum(n10[m]) / max(np.sum(n10[m] + n11[m]), 1.0)
        p01_f = (n01 + prior_w * p01_area[fa]) / (n00 + n01 + prior_w)
        p10_f = (n10 + prior_w * p10_area[fa]) / (n10 + n11 + prior_w)
        pi_d = np.mean(polls_sub, axis=1).astype(float) if stationary_pi else (p01_f / np.maximum(p01_f + p10_f, 1e-6))
        rho1 = np.clip(1.0 - p01_f - p10_f, 0.015, 0.995)
        lam_sum = -np.log(rho1) / delta_hist
        if multi_lag:
            lam_ml = np.copy(lam_sum)
            for f in range(polls_sub.shape[0]):
                x = polls_sub[f].astype(float)
                xm = x - np.mean(x)
                var = float(np.mean(xm ** 2))
                if var > 1e-6:
                    r1 = float(np.mean(xm[:-1] * xm[1:]) / var)
                    r2 = float(np.mean(xm[:-2] * xm[2:]) / var)
                    if r1 > 0.03 and r2 > 0.015:
                        lam_ml[f] = 0.70 * (-math.log(min(r1, 0.995)) / delta_hist) + 0.30 * (-math.log(min(r2, 0.99)) / (2.0 * delta_hist))
            lam_sum = lam_ml
        return pi_d, lam_sum

    def eval_saidi(pi_d, lam_sum, delta=delta_2028, v_arr=None):
        if v_arr is None:
            v_arr = v_2028
        stale = np.array([_ctmc_stale(pi_d[f], lam_sum[f], delta, v_arr[f]) for f in range(n_f)])
        return np.array([
            float(np.sum(stale[fa == a] * exp_weight[fa == a])) / n_cust[a]
            for a in range(N_AREAS)
        ])

    def runlength_fit(polls_sub):
        pi_d = np.mean(polls_sub, axis=1).astype(float)
        lam_sum = np.zeros(n_f)
        for f in range(n_f):
            seq = polls_sub[f]
            runs = []
            cur = 0
            for v in seq:
                if v == 1:
                    cur += 1
                elif cur > 0:
                    runs.append(cur)
                    cur = 0
            if cur > 0:
                runs.append(cur)
            mean_run = float(np.mean(runs)) if runs else 1.1
            p11_hat = float(np.clip(1.0 - 1.0 / max(mean_run, 1.02), pi_d[f] + 0.012, 0.99))
            rho = float(np.clip((p11_hat - pi_d[f]) / max(1.0 - pi_d[f], 0.05), 0.015, 0.995))
            lam_sum[f] = -math.log(rho) / delta_hist
        return eval_saidi(pi_d, lam_sum)

    def exp_stratum_ctmc(polls_sub, n_bins=3):
        n00, n01, n10, n11 = _s2_transitions(polls_sub)
        pi_d = np.zeros(n_f)
        lam_sum = np.zeros(n_f)
        for a in range(N_AREAS):
            idx = np.where(fa == a)[0]
            ew = exp_weight[idx]
            qs = np.quantile(ew, np.linspace(0, 1, n_bins + 1))
            for b in range(n_bins):
                m = idx[(ew >= qs[b]) & (ew < qs[b + 1])] if b < n_bins - 1 else idx[ew >= qs[b]]
                p01 = float(np.sum(n01[m])) / max(float(np.sum(n00[m] + n01[m])), 1.0)
                p10 = float(np.sum(n10[m])) / max(float(np.sum(n10[m] + n11[m])), 1.0)
                pi_d[m] = p01 / max(p01 + p10, 1e-6)
                rho_b = float(np.clip(1.0 - p01 - p10, 0.015, 0.995))
                lam_sum[m] = -math.log(rho_b) / delta_hist
        return eval_saidi(pi_d, lam_sum)

    def numeric_mle(polls_sub, reg_w=0.01):
        n00, n01, n10, n11 = _s2_transitions(polls_sub)
        pi_d = np.zeros(n_f)
        lam_sum = np.zeros(n_f)
        for f in range(n_f):
            c00, c01, c10, c11 = n00[f], n01[f], n10[f], n11[f]

            def nll(th):
                a_r = math.exp(np.clip(th[0], -7.0, 2.5))
                b_r = math.exp(np.clip(th[1], -5.0, 2.5))
                ls = a_r + b_r
                pd_ = a_r / ls
                e = math.exp(-ls * delta_hist)
                p01 = np.clip(pd_ * (1.0 - e), 1e-8, 1.0 - 1e-8)
                p11 = np.clip(pd_ + (1.0 - pd_) * e, 1e-8, 1.0 - 1e-8)
                return -(c00 * math.log(1.0 - p01) + c01 * math.log(p01) + c10 * math.log(1.0 - p11) + c11 * math.log(p11)) + reg_w * (th[0] ** 2 + th[1] ** 2)

            res = minimize(nll, [-2.4, -0.8], method="BFGS")
            a_hat = math.exp(np.clip(res.x[0], -7.0, 2.5))
            b_hat = math.exp(np.clip(res.x[1], -5.0, 2.5))
            lam_sum[f] = a_hat + b_hat
            pi_d[f] = a_hat / lam_sum[f]
        return eval_saidi(pi_d, lam_sum)

    pi_g, lam_g = fit_ctmc(polls, prior_w=1.0)
    gold = eval_saidi(pi_g, lam_g)
    stale_g_f = np.array([_ctmc_stale(pi_g[f], lam_g[f], delta_2028, v_2028[f]) for f in range(n_f)])

    pi_0, lam_0 = fit_ctmc(polls, prior_w=0.01)
    pi_05, lam_05 = fit_ctmc(polls, prior_w=0.5)
    pi_2, lam_2 = fit_ctmc(polls, prior_w=2.0)
    pi_4, lam_4 = fit_ctmc(polls, prior_w=4.0)
    pi_st, lam_st = fit_ctmc(polls, prior_w=1.0, stationary_pi=True)
    pi_st0, lam_st0 = fit_ctmc(polls, prior_w=0.01, stationary_pi=True)
    pi_ml, lam_ml = fit_ctmc(polls, prior_w=1.0, multi_lag=True)
    pi_st2, lam_st2 = fit_ctmc(polls, prior_w=2.0, stationary_pi=True)
    pi_025, lam_025 = fit_ctmc(polls, prior_w=0.25)

    variants = [
        ("V1_ctmc_eb1", gold),
        ("V2_ctmc_mle", eval_saidi(pi_0, lam_0)),
        ("V3_ctmc_eb0.5", eval_saidi(pi_05, lam_05)),
        ("V4_ctmc_eb2", eval_saidi(pi_2, lam_2)),
        ("V5_ctmc_eb4", eval_saidi(pi_4, lam_4)),
        ("V6_stat_pi", eval_saidi(pi_st, lam_st)),
        ("V7_stat_mle", eval_saidi(pi_st0, lam_st0)),
        ("V8_multilag", eval_saidi(pi_ml, lam_ml)),
        ("V9_num_mle", numeric_mle(polls, reg_w=0.005)),
        ("V10_num_mle_reg", numeric_mle(polls, reg_w=0.03)),
        ("V11_runlen", runlength_fit(polls)),
        ("V12_exp_q3", exp_stratum_ctmc(polls, n_bins=3)),
        ("V13_exp_q4", exp_stratum_ctmc(polls, n_bins=4)),
        ("V14_stat_eb2", eval_saidi(pi_st2, lam_st2)),
        ("V15_ctmc_eb0.25", eval_saidi(pi_025, lam_025)),
    ]

    raw_pi = np.mean(polls, axis=1)
    raw_pi_saidi = np.array([float(np.sum(raw_pi[fa == a] * exp_weight[fa == a])) / n_cust[a] for a in range(N_AREAS)])

    tot_f = hist_f25 + hist_f26
    tot_l = hist_l25 + hist_l26
    area_hist_rate = np.array([float(np.sum(tot_l[fa == a])) / max(float(np.sum(tot_f[fa == a])), 1.0) for a in range(N_AREAS)])
    hist_rate_saidi = np.array([area_hist_rate[a] * float(np.sum(exp_weight[fa == a])) / n_cust[a] for a in range(N_AREAS)])

    indep_stale = np.array([raw_pi[f] ** int(round(v_2028[f] / delta_2028)) for f in range(n_f)])
    indep_bern = np.array([float(np.sum(indep_stale[fa == a] * exp_weight[fa == a])) / n_cust[a] for a in range(N_AREAS)])

    n00, n01, n10, n11 = _s2_transitions(polls)
    pi_pool = np.zeros(n_f)
    lam_pool = np.zeros(n_f)
    for a in range(N_AREAS):
        m = fa == a
        p01 = float(np.sum(n01[m])) / float(np.sum(n00[m] + n01[m]))
        p10 = float(np.sum(n10[m])) / float(np.sum(n10[m] + n11[m]))
        pi_pool[m] = p01 / (p01 + p10)
        lam_pool[m] = -math.log(max(1.0 - p01 - p10, 0.005)) / delta_hist
    ofs = eval_saidi(pi_pool, lam_pool)

    k2_emp = np.mean((polls[:, :-1] == 1) & (polls[:, 1:] == 1), axis=1)
    cutoff_k2 = np.array([float(np.sum(k2_emp[fa == a] * exp_weight[fa == a])) / n_cust[a] for a in range(N_AREAS)])
    k3_emp = np.mean((polls[:, :-2] == 1) & (polls[:, 1:-1] == 1) & (polls[:, 2:] == 1), axis=1)
    cutoff_k3 = np.array([float(np.sum(k3_emp[fa == a] * exp_weight[fa == a])) / n_cust[a] for a in range(N_AREAS)])

    over = raw_pi_saidi
    hedge = 0.5 * hist_rate_saidi + 0.5 * raw_pi_saidi

    # Held-out 2026 contrast F2 (trained on 2025 polls; polarity sign inferred from 2025 polls!)
    pi_25, lam_25 = fit_ctmc(polls[:, :half], prior_w=1.5)
    s26_gold_f = np.array([_ctmc_stale(pi_25[f], lam_25[f], delta_hist, v_hist) for f in range(n_f)])
    raw_pi_25 = np.mean(polls[:, :half], axis=1)
    s26_indep_f = raw_pi_25 ** int(round(v_hist / delta_hist))

    # Sign per area learned strictly from 2025 training polls (positive if high-exposure feeders have higher 2025 predicted 6h staleness)
    train_sign = {}
    for a in range(N_AREAS):
        idx = np.where(fa == a)[0]
        med_e = float(np.median(exp_weight[idx]))
        hi = idx[exp_weight[idx] >= med_e]
        lo = idx[exp_weight[idx] < med_e]
        train_sign[a] = +1.0 if float(np.mean(s26_gold_f[hi])) >= float(np.mean(s26_gold_f[lo])) else -1.0

    def f2_contrast(rate_f=None, is_counts=False):
        diffs = []
        for a in range(N_AREAS):
            idx = np.where(fa == a)[0]
            med_e = float(np.median(exp_weight[idx]))
            hi = idx[exp_weight[idx] >= med_e]
            lo = idx[exp_weight[idx] < med_e]
            if is_counts:
                r_hi = float(np.sum(hist_l26[hi])) / max(float(np.sum(hist_f26[hi])), 1.0)
                r_lo = float(np.sum(hist_l26[lo])) / max(float(np.sum(hist_f26[lo])), 1.0)
            else:
                r_hi = float(np.sum(rate_f[hi] * hist_f26[hi])) / max(float(np.sum(hist_f26[hi])), 1.0)
                r_lo = float(np.sum(rate_f[lo] * hist_f26[lo])) / max(float(np.sum(hist_f26[lo])), 1.0)
            diffs.append(train_sign[a] * (r_hi - r_lo))
        return float(np.mean(diffs))

    f2_obs = f2_contrast(is_counts=True)
    f2_gold = f2_contrast(s26_gold_f)
    f2_direct = f2_contrast(raw_pi_25)
    f2_indep = f2_contrast(s26_indep_f)
    f2_pool = 0.0

    # Feeder-level detail table for workbook
    feeder_rows = []
    for f in range(n_f):
        a = int(fa[f])
        p11_28 = float(_ctmc_p11(pi_g[f], lam_g[f], delta_2028))
        feeder_rows.append({
            "feeder_id": reg.at[f, "feeder_id"],
            "area": AREAS[a],
            "feeder_tier": reg.at[f, "feeder_tier"],
            "customers_2028": int(reg.at[f, "customers_2028"]),
            "expected_faults_2028": float(reg.at[f, "expected_faults_2028"]),
            "manual_excess_min": float(reg.at[f, "manual_excess_min"]),
            "plan_2028_cache_ttl_hr": float(v_2028[f]),
            "n00": int(n00[f]),
            "n01": int(n01[f]),
            "n10": int(n10[f]),
            "n11": int(n11[f]),
            "raw_fail_rate": float(raw_pi[f]),
            "pi_d_ctmc": float(pi_g[f]),
            "lam_sum_hr": float(lam_g[f]),
            "p11_1h": p11_28,
            "stale_prob_2028": float(stale_g_f[f]),
            "saidi_contrib_min": float(stale_g_f[f] * exp_weight[f] / n_cust[a]),
        })

    area_summary = []
    for a_idx, area in enumerate(AREAS):
        m = fa == a_idx
        area_summary.append({
            "area": area,
            "feeders": int(np.sum(m)),
            "hist_faults_25_26": int(np.sum(tot_f[m])),
            "hist_lockouts_25_26": int(np.sum(tot_l[m])),
            "hist_6h_lockout_rate": float(area_hist_rate[a_idx]),
            "exp_weighted_raw_pi": float(np.sum(raw_pi[m] * exp_weight[m]) / np.sum(exp_weight[m])),
            "exp_weighted_stale_2028": float(np.sum(stale_g_f[m] * exp_weight[m]) / np.sum(exp_weight[m])),
            "e2_hist_6h": float(hist_rate_saidi[a_idx]),
            "e2_indep_bern": float(indep_bern[a_idx]),
            "e2_raw_pi": float(raw_pi_saidi[a_idx]),
            "e2_ofs_pool": float(ofs[a_idx]),
            "e2_golden": float(gold[a_idx]),
        })

    return {
        "golden": gold,
        "variants": variants,
        "direct": hist_rate_saidi,
        "rigorous": indep_bern,
        "hurried": hist_rate_saidi,
        "raw_pi": raw_pi_saidi,
        "indep_bern": indep_bern,
        "ofs": ofs,
        "cutoff": cutoff_k2,
        "cutoff_k3": cutoff_k3,
        "over": over,
        "hedge": hedge,
        "f2": {"obs": f2_obs, "golden": f2_gold, "direct": f2_direct, "indep": f2_indep, "pool": f2_pool},
        "feeder_rows": feeder_rows,
        "area_summary": area_summary,
    }


# ======================================================================================
# STEP 3: UNDERGROUND CABLE SAIDI E3 (OMS DESK-AUDIT ANCHORING DECOMPRESSION)
# ======================================================================================

def run_step3(data):
    plan = data["plan"]
    n_cust = plan["served_customers_2028"].to_numpy(dtype=float)
    cbl_scale = plan["cable_exposure_scale_2028"].to_numpy(dtype=float)

    oms = data["oms"].copy()
    desk = data["desk"][["outage_id", "desk_reconciled_min"]].copy()
    ami = data["ami"][["outage_id", "ami_verified_min"]].copy()

    df = oms.merge(desk, on="outage_id", how="left", validate="one_to_one")
    df = df.merge(ami, on="outage_id", how="left", validate="one_to_one")

    area_arr = df["area"].map(AREA_TO_IDX).to_numpy(dtype=int)
    yr_arr = df["outage_date_dt"].dt.year.to_numpy(dtype=int) - 2023
    cls_arr = df["cable_class"].map(CBL_TO_IDX).to_numpy(dtype=int)
    is_pilot = (df["substation_gen"] == "PILOT_2G_AMI").to_numpy(dtype=bool)
    cust = df["customers_affected"].to_numpy(dtype=float)
    oms_min = df["oms_provisional_min"].to_numpy(dtype=float)
    desk_min = df["desk_reconciled_min"].to_numpy(dtype=float)
    ami_min = df["ami_verified_min"].to_numpy(dtype=float)
    sigma_ami = 0.018  # 1-minute 2G smart-meter precision (~1/55 min)

    def estimate(slope_mode="ols", var_mode="exact", year_min=0, stratify_cls=False, weighted=False):
        n_yrs = float(4 - year_min)
        saidi = np.zeros(N_AREAS)
        yr_m = yr_arr >= year_min

        sig_desk_list = []
        for a in range(N_AREAS):
            ov = yr_m & (area_arr == a) & (~np.isnan(ami_min)) & (~np.isnan(desk_min))
            x = np.log(ami_min[ov]) - np.log(oms_min[ov])
            y = np.log(desk_min[ov]) - np.log(oms_min[ov])
            xm, ym = x - np.mean(x), y - np.mean(y)
            k_tmp = float(np.sum(xm * ym) / np.sum(xm ** 2))
            res = y - (np.mean(y) + k_tmp * xm)
            sig_desk_list.append(float(np.var(res, ddof=2)))
        sig2_pool = float(np.mean(sig_desk_list))

        params = []
        for a in range(N_AREAS):
            ma = yr_m & (area_arr == a)
            ov = ma & (~np.isnan(ami_min)) & (~np.isnan(desk_min))
            x = np.log(ami_min[ov]) - np.log(oms_min[ov])
            y = np.log(desk_min[ov]) - np.log(oms_min[ov])
            w_ov = cust[ov] / np.mean(cust[ov]) if weighted else np.ones(len(x))

            if slope_mode == "ols":
                xm = np.average(x, weights=w_ov)
                ym = np.average(y, weights=w_ov)
                k_a = float(np.sum(w_ov * (x - xm) * (y - ym)) / np.sum(w_ov * (x - xm) ** 2))
                res = y - (ym + k_a * (x - xm))
                sig2_desk = float(np.sum(w_ov * (res ** 2)) / max(np.sum(w_ov) - 2.0, 1.0))
            elif slope_mode == "noint":
                k_a = float(np.sum(w_ov * x * y) / np.sum(w_ov * x ** 2))
                res = y - k_a * x
                sig2_desk = float(np.sum(w_ov * (res ** 2)) / max(np.sum(w_ov) - 1.0, 1.0))
            elif slope_mode == "huber":
                def huber_loss(par):
                    r = y - (par[0] + par[1] * x)
                    d = 0.12
                    return float(np.sum(np.where(np.abs(r) <= d, 0.5 * r ** 2, d * (np.abs(r) - 0.5 * d))))
                par = minimize(huber_loss, [0.0, 0.5], method="BFGS").x
                k_a = float(par[1])
                res = y - (par[0] + k_a * x)
                sig2_desk = float(np.var(res, ddof=2))
            elif slope_mode == "deming":
                xm, ym = float(np.mean(x)), float(np.mean(y))
                sxx = float(np.var(x, ddof=1))
                sxy = float(np.cov(x, y, ddof=1)[0, 1])
                k_a = sxy / max(sxx - sigma_ami ** 2, 1e-4)
                res = y - (ym + k_a * (x - xm))
                sig2_desk = float(np.var(res, ddof=2))
            elif slope_mode == "free_log":
                X_f = np.column_stack([np.ones(len(x)), np.log(oms_min[ov]), np.log(ami_min[ov])])
                beta = np.linalg.lstsq(X_f, np.log(desk_min[ov]), rcond=None)[0]
                k_a = float(beta[2])
                res = np.log(desk_min[ov]) - X_f @ beta
                sig2_desk = float(np.var(res, ddof=3))
            elif slope_mode == "quantile":
                def l1_loss(par):
                    return float(np.sum(np.abs(y - par[0] - par[1] * x)))
                par = minimize(l1_loss, [0.0, 0.5], method="Nelder-Mead").x
                k_a = float(par[1])
                res = y - (par[0] + k_a * x)
                sig2_desk = float(np.var(res, ddof=2))
            elif slope_mode == "eb_sig":
                xm, ym = float(np.mean(x)), float(np.mean(y))
                k_a = float(np.sum((x - xm) * (y - ym)) / np.sum((x - xm) ** 2))
                res = y - (ym + k_a * (x - xm))
                sig2_desk = 0.5 * float(np.var(res, ddof=2)) + 0.5 * sig2_pool
            else:
                raise ValueError(slope_mode)

            k_a = float(np.clip(k_a, 0.08, 1.25))
            tot_cmi_a = 0.0
            leg_mu_desk = 0.0
            leg_var_desk = 0.0
            leg_mult = 1.0
            pil_mult = 1.0

            for pil_flag in (False, True):
                sub_groups = [0, 1, 2] if (stratify_cls and not pil_flag) else [None]
                for cg in sub_groups:
                    ms = ma & (is_pilot == pil_flag)
                    if cg is not None:
                        ms = ms & (cls_arr == cg)
                    ms_aud = ms & (~np.isnan(desk_min))
                    d_desk = np.log(desk_min[ms_aud]) - np.log(oms_min[ms_aud])
                    w_aud = cust[ms_aud] / np.mean(cust[ms_aud]) if weighted else np.ones(len(d_desk))

                    if pil_flag:
                        ms_ami = ms & (~np.isnan(ami_min))
                        d_ami = np.log(ami_min[ms_ami]) - np.log(oms_min[ms_ami])
                        mult = math.exp(float(np.mean(d_ami)) + 0.5 * float(np.var(d_ami, ddof=1)))
                        pil_mult = mult
                    else:
                        mu_desk = float(np.average(d_desk, weights=w_aud))
                        var_desk = float(np.average((d_desk - mu_desk) ** 2, weights=w_aud)) * len(d_desk) / max(len(d_desk) - 1.0, 1.0)
                        mu_true = mu_desk / k_a
                        var_true = max((var_desk - sig2_desk) / (k_a ** 2), 0.0)
                        if var_mode == "exact":
                            mult = math.exp(mu_true + 0.5 * var_true)
                        elif var_mode == "duan":
                            shrink_r = math.sqrt(max(var_desk - sig2_desk, 0.0) / max(var_desk, 1e-8))
                            u_decomp = (d_desk - mu_desk) * shrink_r / k_a
                            mult = math.exp(mu_true) * float(np.mean(np.exp(u_decomp)))
                        elif var_mode == "ami_var":
                            var_ami = float(np.var(x, ddof=1))
                            mult = math.exp(mu_true + 0.5 * var_ami)
                        else:
                            raise ValueError(var_mode)
                        if cg is None:
                            leg_mu_desk = mu_desk
                            leg_var_desk = var_desk
                            leg_mult = mult
                    tot_cmi_a += float(np.sum(cust[ms] * oms_min[ms])) * mult

            saidi[a] = (tot_cmi_a / n_yrs) * cbl_scale[a] / n_cust[a]
            params.append({
                "area": AREAS[a],
                "k_hat": k_a,
                "alpha_hat": 1.0 - k_a,
                "sig2_desk": sig2_desk,
                "leg_mu_desk": leg_mu_desk,
                "leg_var_desk": leg_var_desk,
                "leg_mult": leg_mult,
                "pil_mult": pil_mult,
            })
        return saidi, params

    gold, gold_params = estimate(slope_mode="ols", var_mode="exact")

    variants = [
        ("V1_ols_exact", gold),
        ("V2_noint_exact", estimate(slope_mode="noint", var_mode="exact")[0]),
        ("V3_huber_exact", estimate(slope_mode="huber", var_mode="exact")[0]),
        ("V4_deming_exact", estimate(slope_mode="deming", var_mode="exact")[0]),
        ("V5_freelog_exact", estimate(slope_mode="free_log", var_mode="exact")[0]),
        ("V6_quant_exact", estimate(slope_mode="quantile", var_mode="exact")[0]),
        ("V7_ebsig_exact", estimate(slope_mode="eb_sig", var_mode="exact")[0]),
        ("V8_ols_duan", estimate(slope_mode="ols", var_mode="duan")[0]),
        ("V9_ols_amivar", estimate(slope_mode="ols", var_mode="ami_var")[0]),
        ("V10_strat_cls", estimate(slope_mode="ols", var_mode="exact", stratify_cls=True)[0]),
        ("V11_cust_wls", estimate(slope_mode="ols", var_mode="exact", weighted=True)[0]),
        ("V12_3yr_24_26", estimate(slope_mode="ols", var_mode="exact", year_min=1)[0]),
        ("V13_deming_duan", estimate(slope_mode="deming", var_mode="duan")[0]),
        ("V14_huber_amivar", estimate(slope_mode="huber", var_mode="ami_var")[0]),
        ("V15_noint_amivar", estimate(slope_mode="noint", var_mode="ami_var")[0]),
    ]

    # Direct: raw desk-audit ratio
    direct = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = area_arr == a
        aud = ma & (~np.isnan(desk_min))
        ratio = float(np.sum(cust[aud] * desk_min[aud]) / np.sum(cust[aud] * oms_min[aud]))
        direct[a] = (float(np.sum(cust[ma] * oms_min[ma])) * ratio / 4.0) * cbl_scale[a] / n_cust[a]

    # Calibrated on 2G AMI pilot ratio
    calibrated_ami = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = area_arr == a
        ami_m = ma & (~np.isnan(ami_min))
        ratio_ami = float(np.sum(cust[ami_m] * ami_min[ami_m]) / np.sum(cust[ami_m] * oms_min[ami_m]))
        calibrated_ami[a] = (float(np.sum(cust[ma] * oms_min[ma])) * ratio_ami / 4.0) * cbl_scale[a] / n_cust[a]

    # One-fact shortcut: pooled national k_pool mean-only
    ov_all = (~np.isnan(ami_min)) & (~np.isnan(desk_min))
    x_all = np.log(ami_min[ov_all]) - np.log(oms_min[ov_all])
    y_all = np.log(desk_min[ov_all]) - np.log(oms_min[ov_all])
    k_pool = float(np.cov(x_all, y_all)[0, 1] / np.var(x_all))
    ofs = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = area_arr == a
        leg_aud = ma & (~is_pilot) & (~np.isnan(desk_min))
        d_desk = np.log(desk_min[leg_aud]) - np.log(oms_min[leg_aud])
        mult_leg = math.exp(float(np.mean(d_desk)) / k_pool)
        tot = float(np.sum(cust[ma & (~is_pilot)] * oms_min[ma & (~is_pilot)])) * mult_leg
        tot += float(np.sum(cust[ma & is_pilot] * oms_min[ma & is_pilot]))
        ofs[a] = (tot / 4.0) * cbl_scale[a] / n_cust[a]

    # Cutoff: |log(desk/oms)| > 0.12
    cutoff = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = area_arr == a
        aud = ma & (~np.isnan(desk_min))
        d = np.log(desk_min[aud]) - np.log(oms_min[aud])
        big = np.abs(d) > 0.12
        mult = math.exp(float(np.mean(d[big])) + 0.5 * float(np.var(d[big]))) if np.any(big) else 1.0
        cutoff[a] = (float(np.sum(cust[ma] * oms_min[ma])) * mult / 4.0) * cbl_scale[a] / n_cust[a]

    # Over-corrected: strongest anchoring k_min globally
    k_min = min(
        float(np.cov(
            np.log(ami_min[ov_all & (area_arr == a)]) - np.log(oms_min[ov_all & (area_arr == a)]),
            np.log(desk_min[ov_all & (area_arr == a)]) - np.log(oms_min[ov_all & (area_arr == a)]),
        )[0, 1] / np.var(np.log(ami_min[ov_all & (area_arr == a)]) - np.log(oms_min[ov_all & (area_arr == a)])))
        for a in range(N_AREAS)
    )
    over = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = area_arr == a
        leg_aud = ma & (~is_pilot) & (~np.isnan(desk_min))
        d_desk = np.log(desk_min[leg_aud]) - np.log(oms_min[leg_aud])
        mu_t = float(np.mean(d_desk)) / k_min
        var_t = max((float(np.var(d_desk)) - 0.007) / (k_min ** 2), 0.0)
        tot = float(np.sum(cust[ma & (~is_pilot)] * oms_min[ma & (~is_pilot)])) * math.exp(mu_t + 0.5 * var_t)
        tot += float(np.sum(cust[ma & is_pilot] * oms_min[ma & is_pilot]))
        over[a] = (tot / 4.0) * cbl_scale[a] / n_cust[a]

    hedge = 0.5 * direct + 0.5 * ofs

    # Held-out 2026 contrast F3
    ov_tr = ov_all & (yr_arr < 3)
    ov_te = ov_all & (yr_arr == 3)
    k_tr = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        m = ov_tr & (area_arr == a)
        xa = np.log(ami_min[m]) - np.log(oms_min[m])
        ya = np.log(desk_min[m]) - np.log(oms_min[m])
        k_tr[a] = float(np.cov(xa, ya)[0, 1] / np.var(xa))
    k_tr_pool = float(np.cov(
        np.log(ami_min[ov_tr]) - np.log(oms_min[ov_tr]),
        np.log(desk_min[ov_tr]) - np.log(oms_min[ov_tr]),
    )[0, 1] / np.var(np.log(ami_min[ov_tr]) - np.log(oms_min[ov_tr])))

    x_te = np.log(ami_min[ov_te]) - np.log(oms_min[ov_te])
    y_te = np.log(desk_min[ov_te]) - np.log(oms_min[ov_te])
    a_te = area_arr[ov_te]
    weak_m = (a_te == 3) | (a_te == 4)
    strong_m = a_te <= 2
    pos_x = x_te >= 0.25
    neg_x = x_te <= -0.25

    def f3_contrast(y_vec):
        c_weak = float(np.mean(y_vec[weak_m & pos_x]) - np.mean(y_vec[weak_m & neg_x]))
        c_strong = float(np.mean(y_vec[strong_m & pos_x]) - np.mean(y_vec[strong_m & neg_x]))
        return c_weak - c_strong

    f3_obs = f3_contrast(y_te)
    f3_gold = f3_contrast(k_tr[a_te] * x_te)
    f3_direct = f3_contrast(1.0 * x_te)
    f3_pool = f3_contrast(k_tr_pool * x_te)

    pilot_mean_gap = np.array([
        float(np.mean(np.log(desk_min[ov_all & (area_arr == a)]) - np.log(ami_min[ov_all & (area_arr == a)])))
        for a in range(N_AREAS)
    ])

    area_summary = []
    for a_idx, area in enumerate(AREAS):
        ma = area_arr == a_idx
        gp = gold_params[a_idx]
        area_summary.append({
            "area": area,
            "total_outages": int(np.sum(ma)),
            "legacy_outages": int(np.sum(ma & (~is_pilot))),
            "pilot_outages": int(np.sum(ma & is_pilot)),
            "desk_audits": int(np.sum(ma & (~np.isnan(desk_min)))),
            "ami_overlap": int(np.sum(ov_all & ma)),
            "pilot_mean_log_gap": float(pilot_mean_gap[a_idx]),
            "k_hat": gp["k_hat"],
            "alpha_hat": gp["alpha_hat"],
            "sig2_desk": gp["sig2_desk"],
            "leg_mu_desk": gp["leg_mu_desk"],
            "leg_var_desk": gp["leg_var_desk"],
            "leg_mult": gp["leg_mult"],
            "pil_mult": gp["pil_mult"],
            "leg_oms_cmi_4yr": float(np.sum(cust[ma & (~is_pilot)] * oms_min[ma & (~is_pilot)])),
            "pil_oms_cmi_4yr": float(np.sum(cust[ma & is_pilot] * oms_min[ma & is_pilot])),
            "e3_direct": float(direct[a_idx]),
            "e3_calibrated_ami": float(calibrated_ami[a_idx]),
            "e3_ofs_pool": float(ofs[a_idx]),
            "e3_golden": float(gold[a_idx]),
        })

    return {
        "golden": gold,
        "variants": variants,
        "direct": direct,
        "rigorous": direct,
        "calibrated_ami": calibrated_ami,
        "hurried": direct,
        "ofs": ofs,
        "cutoff": cutoff,
        "over": over,
        "hedge": hedge,
        "k_pool": k_pool,
        "f3": {"obs": f3_obs, "golden": f3_gold, "direct": f3_direct, "pool": f3_pool},
        "pilot_mean_gap": pilot_mean_gap,
        "area_summary": area_summary,
    }


def _tier_code(val, lo=36.0, hi=48.0):
    if val >= hi:
        return 2
    if val >= lo:
        return 1
    return 0


def _call_str(tot_arr):
    codes = [_tier_code(float(tot_arr[i])) for i in range(N_AREAS)]
    return ", ".join(f"{AREAS[i]}:{TIER_NAMES[codes[i]]}" for i in range(N_AREAS))


def _band(gold_val, var_vals):
    """House-fix H29: floor lower bound, ceil upper bound; at least +/-3% or full 15-variant spread."""
    lo_raw = min(gold_val * 0.97, float(np.min(var_vals)))
    hi_raw = max(gold_val * 1.03, float(np.max(var_vals)))
    return [math.floor(lo_raw * 100.0) / 100.0, math.ceil(hi_raw * 100.0) / 100.0]


def run_full_analysis(target_dir, write_outputs=True):
    data = load_clean_pack(target_dir)
    r1 = run_step1(data)
    r2 = run_step2(data)
    r3 = run_step3(data)

    e1_g, e2_g, e3_g = r1["golden"], r2["golden"], r3["golden"]
    tot_g = e1_g + e2_g + e3_g
    gold_call_codes = tuple(_tier_code(float(tot_g[i])) for i in range(N_AREAS))
    gold_call_str = _call_str(tot_g)

    # Bands for all 15 graded area-component figures
    e1_mat = np.array([v[1] for v in r1["variants"]])
    e2_mat = np.array([v[1] for v in r2["variants"]])
    e3_mat = np.array([v[1] for v in r3["variants"]])
    bands = {"E1": {}, "E2": {}, "E3": {}}
    for i, area in enumerate(AREAS):
        bands["E1"][area] = _band(float(e1_g[i]), e1_mat[:, i])
        bands["E2"][area] = _band(float(e2_g[i]), e2_mat[:, i])
        bands["E3"][area] = _band(float(e3_g[i]), e3_mat[:, i])

    # Full 15 x 15 x 15 = 3,375 Cartesian combinations
    n_v = len(r1["variants"])
    cart_flips = 0
    min_cart_margin = 1e9
    for i1 in range(n_v):
        for i2 in range(n_v):
            for i3 in range(n_v):
                tot_c = e1_mat[i1] + e2_mat[i2] + e3_mat[i3]
                c_vec = tuple(_tier_code(float(tot_c[i])) for i in range(N_AREAS))
                if c_vec != gold_call_codes:
                    cart_flips += 1
                for i in range(N_AREAS):
                    min_cart_margin = min(min_cart_margin, min(abs(float(tot_c[i]) - 36.0), abs(float(tot_c[i]) - 48.0)))

    # 17 aligned + envelope golden family variants
    golden_family = []
    for k in range(n_v):
        t_k = e1_mat[k] + e2_mat[k] + e3_mat[k]
        golden_family.append({
            "name": f"{r1['variants'][k][0]}__{r2['variants'][k][0]}__{r3['variants'][k][0]}",
            "answer": _call_str(t_k),
            "totals": {AREAS[i]: round(float(t_k[i]), 2) for i in range(N_AREAS)},
            "min_margin": round(min(min(abs(float(t_k[i]) - 36.0), abs(float(t_k[i]) - 48.0)) for i in range(N_AREAS)), 2),
        })
    t_min_env = np.min(e1_mat, axis=0) + np.min(e2_mat, axis=0) + np.min(e3_mat, axis=0)
    t_max_env = np.max(e1_mat, axis=0) + np.max(e2_mat, axis=0) + np.max(e3_mat, axis=0)
    golden_family.append({
        "name": "joint_min_envelope",
        "answer": _call_str(t_min_env),
        "totals": {AREAS[i]: round(float(t_min_env[i]), 2) for i in range(N_AREAS)},
        "min_margin": round(min(min(abs(float(t_min_env[i]) - 36.0), abs(float(t_min_env[i]) - 48.0)) for i in range(N_AREAS)), 2),
    })
    golden_family.append({
        "name": "joint_max_envelope",
        "answer": _call_str(t_max_env),
        "totals": {AREAS[i]: round(float(t_max_env[i]), 2) for i in range(N_AREAS)},
        "min_margin": round(min(min(abs(float(t_max_env[i]) - 36.0), abs(float(t_max_env[i]) - 48.0)) for i in range(N_AREAS)), 2),
    })

    # 6 +/-20% forcing perturbations
    perturbations = []
    for pname, e1p, e2p, e3p in [
        ("E1_minus_20pct", e1_g * 0.80, e2_g, e3_g),
        ("E1_plus_20pct",  e1_g * 1.20, e2_g, e3_g),
        ("E2_minus_20pct", e1_g, e2_g * 0.80, e3_g),
        ("E2_plus_20pct",  e1_g, e2_g * 1.20, e3_g),
        ("E3_minus_20pct", e1_g, e2_g, e3_g * 0.80),
        ("E3_plus_20pct",  e1_g, e2_g, e3_g * 1.20),
    ]:
        tp = e1p + e2p + e3p
        perturbations.append({
            "input": pname,
            "answer": _call_str(tp),
            "min_margin": round(min(min(abs(float(tp[i]) - 36.0), abs(float(tp[i]) - 48.0)) for i in range(N_AREAS)), 2),
        })

    # Composite held-out 2026 falsification error (F1, F2, F3)
    fal_g = (abs(r1["f1"]["golden"] - r1["f1"]["obs"]) / 0.25 + abs(r2["f2"]["golden"] - r2["f2"]["obs"]) / 0.05 + abs(r3["f3"]["golden"] - r3["f3"]["obs"]) / 0.50) / 3.0
    fal_d = (abs(r1["f1"]["direct"] - r1["f1"]["obs"]) / 0.25 + abs(r2["f2"]["direct"] - r2["f2"]["obs"]) / 0.05 + abs(r3["f3"]["direct"] - r3["f3"]["obs"]) / 0.50) / 3.0
    fal_r = (abs(r1["f1"]["rigorous"] - r1["f1"]["obs"]) / 0.25 + abs(r2["f2"]["indep"] - r2["f2"]["obs"]) / 0.05 + abs(r3["f3"]["direct"] - r3["f3"]["obs"]) / 0.50) / 3.0
    fal_p = (abs(r1["f1"]["ofs"] - r1["f1"]["obs"]) / 0.25 + abs(r2["f2"]["pool"] - r2["f2"]["obs"]) / 0.05 + abs(r3["f3"]["pool"] - r3["f3"]["obs"]) / 0.50) / 3.0

    # Lattice and routes
    routes_tot = {
        "golden": tot_g,
        "reflex": r1["hurried"] + r2["hurried"] + r3["hurried"],
        "rigorous": r1["rigorous"] + r2["rigorous"] + r3["rigorous"],
        "calibrated": r1["rigorous"] + r2["rigorous"] + r3["calibrated_ami"],
        "cutoff": r1["cutoff"] + r2["cutoff"] + r3["cutoff"],
        "generous": r1["over"] + r2["over"] + r3["over"],
        "hedge": r1["hedge"] + r2["hedge"] + r3["hedge"],
        "drop_S1": r1["hurried"] + e2_g + e3_g,
        "drop_S2": e1_g + r2["hurried"] + e3_g,
        "drop_S3": e1_g + e2_g + r3["hurried"],
        "drop_S1_S2": r1["hurried"] + r2["hurried"] + e3_g,
        "drop_S1_S3": r1["hurried"] + e2_g + r3["hurried"],
        "drop_S2_S3": e1_g + r2["hurried"] + r3["hurried"],
        "alone_S1": e1_g + r2["hurried"] + r3["hurried"],
        "alone_S2": r1["hurried"] + e2_g + r3["hurried"],
        "alone_S3": r1["hurried"] + r2["hurried"] + e3_g,
        "over_S1": r1["over"] + e2_g + e3_g,
        "over_S2": e1_g + r2["over"] + e3_g,
        "over_S3": e1_g + e2_g + r3["over"],
        "ofs_S1": r1["ofs"] + e2_g + e3_g,
        "ofs_S2": e1_g + r2["ofs"] + e3_g,
        "ofs_S3": e1_g + e2_g + r3["ofs"],
    }

    r1_controls_clean = {k: v["clean_rows"] for k, v in data["controls"].items()}

    # Build figures.json (single source of truth for submission.md, effort.json, and goldens)
    figures = {
        "call_answer": gold_call_str,
        "thresholds": {"defer_ceiling": 36.0, "activate_floor": 48.0},
        "served_customers_2028": {AREAS[i]: int(data["plan"]["served_customers_2028"].iloc[i]) for i in range(N_AREAS)},
        "overhead_exposure_scale_2028": {AREAS[i]: float(data["plan"]["overhead_exposure_scale_2028"].iloc[i]) for i in range(N_AREAS)},
        "cable_exposure_scale_2028": {AREAS[i]: float(data["plan"]["cable_exposure_scale_2028"].iloc[i]) for i in range(N_AREAS)},
        "r1_controls": r1_controls_clean,
        "r1_controls_full": data["controls"],
        "step1_golden": {AREAS[i]: round(float(e1_g[i]), 2) for i in range(N_AREAS)},
        "step1_bands": bands["E1"],
        "step1_direct": {AREAS[i]: round(float(r1["direct"][i]), 2) for i in range(N_AREAS)},
        "step1_rigorous": {AREAS[i]: round(float(r1["rigorous"][i]), 2) for i in range(N_AREAS)},
        "step1_ofs": {AREAS[i]: round(float(r1["ofs"][i]), 2) for i in range(N_AREAS)},
        "step1_over": {AREAS[i]: round(float(r1["over"][i]), 2) for i in range(N_AREAS)},
        "step1_variants": {name: {AREAS[i]: round(float(vec[i]), 2) for i in range(N_AREAS)} for name, vec in r1["variants"]},
        "step1_diagnostics": {
            "e0_pool": round(r1["e0_pool"], 4),
            "e0_pool_pct": round(r1["e0_pool"] * 100.0, 2),
            "q_eff": {AREAS[i]: round(float(r1["q_eff_area"][i]), 4) for i in range(N_AREAS)},
            "fpi_cov_alpine_rural_pct": {s["area"]: round(s["fpi_cov_alpine_rural"] * 100.0, 1) for s in r1["area_summary"]},
            "fpi_cov_urban_ind_pct": {s["area"]: round(s["fpi_cov_urban_ind"] * 100.0, 1) for s in r1["area_summary"]},
            "fpi_conflict_pooled_pct": {s["area"]: round(s["fpi_conflict_pooled"] * 100.0, 2) for s in r1["area_summary"]},
            "spread_max": round(float(np.max(np.max(e1_mat, axis=0) - np.min(e1_mat, axis=0))), 2),
        },
        "step2_golden": {AREAS[i]: round(float(e2_g[i]), 2) for i in range(N_AREAS)},
        "step2_bands": bands["E2"],
        "step2_direct_hist6h": {AREAS[i]: round(float(r2["direct"][i]), 2) for i in range(N_AREAS)},
        "step2_rigorous_bern": {AREAS[i]: round(float(r2["rigorous"][i]), 2) for i in range(N_AREAS)},
        "step2_raw_pi": {AREAS[i]: round(float(r2["raw_pi"][i]), 2) for i in range(N_AREAS)},
        "step2_ofs_pool": {AREAS[i]: round(float(r2["ofs"][i]), 2) for i in range(N_AREAS)},
        "step2_variants": {name: {AREAS[i]: round(float(vec[i]), 2) for i in range(N_AREAS)} for name, vec in r2["variants"]},
        "step2_diagnostics": {
            "hist_poll_hr": 1.5,
            "hist_cache_ttl_hr": 6.0,
            "plan_2028_poll_hr": 1.0,
            "plan_2028_ttl_urban_suburban_hr": 3.0,
            "plan_2028_ttl_alpine_hr": 4.0,
            "n_polls_per_feeder": 1080,
            "eb_prior_weights": [0.01, 0.25, 0.5, 1.0, 2.0, 4.0],
            "hist_lockouts_total": int(sum(s["hist_lockouts_25_26"] for s in r2["area_summary"])),
            "spread_max": round(float(np.max(np.max(e2_mat, axis=0) - np.min(e2_mat, axis=0))), 2),
        },
        "step3_golden": {AREAS[i]: round(float(e3_g[i]), 2) for i in range(N_AREAS)},
        "step3_bands": bands["E3"],
        "step3_direct_desk": {AREAS[i]: round(float(r3["direct"][i]), 2) for i in range(N_AREAS)},
        "step3_calibrated_ami": {AREAS[i]: round(float(r3["calibrated_ami"][i]), 2) for i in range(N_AREAS)},
        "step3_ofs_pool": {AREAS[i]: round(float(r3["ofs"][i]), 2) for i in range(N_AREAS)},
        "step3_over": {AREAS[i]: round(float(r3["over"][i]), 2) for i in range(N_AREAS)},
        "step3_variants": {name: {AREAS[i]: round(float(vec[i]), 2) for i in range(N_AREAS)} for name, vec in r3["variants"]},
        "step3_diagnostics": {
            "k_hat": {s["area"]: round(s["k_hat"], 4) for s in r3["area_summary"]},
            "alpha_hat": {s["area"]: round(s["alpha_hat"], 4) for s in r3["area_summary"]},
            "k_pool": round(r3["k_pool"], 4),
            "pilot_mean_log_gap": {AREAS[i]: round(float(r3["pilot_mean_gap"][i]), 4) for i in range(N_AREAS)},
            "legacy_share_pct": 84.0,
            "pilot_share_pct": 16.0,
            "spread_max": round(float(np.max(np.max(e3_mat, axis=0) - np.min(e3_mat, axis=0))), 2),
        },
        "combine_totals": {AREAS[i]: round(float(tot_g[i]), 2) for i in range(N_AREAS)},
        "combine_tiers": {AREAS[i]: TIER_NAMES[gold_call_codes[i]] for i in range(N_AREAS)},
        "combine_margins": {
            AREAS[i]: round(min(abs(float(tot_g[i]) - 36.0), abs(float(tot_g[i]) - 48.0)), 2)
            for i in range(N_AREAS)
        },
        "min_golden_margin": round(min(min(abs(float(tot_g[i]) - 36.0), abs(float(tot_g[i]) - 48.0)) for i in range(N_AREAS)), 2),
        "cartesian_total": int(n_v ** 3),
        "cartesian_flips": int(cart_flips),
        "min_cartesian_margin": round(float(min_cart_margin), 2),
        "forcing_perturbations": perturbations,
        "routes_totals": {k: {AREAS[i]: round(float(v[i]), 2) for i in range(N_AREAS)} for k, v in routes_tot.items()},
        "routes_calls": {k: _call_str(v) for k, v in routes_tot.items()},
        "falsification": {
            "F1": {k: round(float(v), 4) for k, v in r1["f1"].items()},
            "F2": {k: round(float(v), 4) for k, v in r2["f2"].items()},
            "F3": {k: round(float(v), 4) for k, v in r3["f3"].items()},
            "composite_golden": round(float(fal_g), 3),
            "composite_direct": round(float(fal_d), 3),
            "composite_rigorous": round(float(fal_r), 3),
            "composite_pooled": round(float(fal_p), 3),
            "ratio_direct_vs_golden": round(float(fal_d / max(fal_g, 1e-6)), 1),
            "ratio_rigorous_vs_golden": round(float(fal_r / max(fal_g, 1e-6)), 1),
            "ratio_pooled_vs_golden": round(float(fal_p / max(fal_g, 1e-6)), 1),
        },
        "falsification_composite_err": round(float(fal_g), 3),
        "rubric_points": {
            "recommendation": 15.0,
            "step1": 25.0,
            "step2": 25.0,
            "step3": 25.0,
            "instruction_following": 10.0,
            "golden_score": 100.0,
            "one_step_lost": 60.0,
            "two_steps_lost": 35.0,
            "reflex_score": 10.0,
            "rigorous_score": 10.0,
        },
    }

    # Build effort.json (v6 rubric schema, exact match to DESIGN_NOTE.md Effort test table!)
    effort = {
        "rubric": "v6",
        "steps": {
            "step1": {
                "title": "2028 overhead-feeder outage SAIDI after storm-day joint-frequency false-merge recovery (E1)",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "2028 FLISR stale-RTU manual-restoration excess SAIDI under 1.0h polling and 3h/4h TTLs (E2)",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "2028 underground-cable and switchgear outage SAIDI after OMS desk-audit anchoring decompression (E3)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Clean conformed archives & deliverable format",
                "graded_as": "Instruction following",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSV exports and circular conformance rules",
                "golden": r1_controls_clean,
                "passes": {
                    "quick": r1_controls_clean,
                    "careful": r1_controls_clean,
                    "thorough": r1_controls_clean,
                },
            },
            {
                "id": "R2",
                "name": "2028 overhead-feeder outage SAIDI (E1, Step 1)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_golden",
                "depends": ["R1"],
                "independent": "2023-2026 call-center tickets, crew work orders, legacy linkage, and substation FPI log",
                "golden": figures["step1_golden"],
                "bands": figures["step1_bands"],
                "precedent": ["L35", "L49", "L92", "N07"],
                "passes": {
                    "quick": figures["step1_direct"],
                    "careful": figures["step1_direct"],
                    "thorough": figures["step1_golden"],
                },
            },
            {
                "id": "R3",
                "name": "2028 FLISR stale-RTU excess SAIDI (E2, Step 2)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_golden",
                "depends": ["R1"],
                "independent": "automated feeder register, 2025-2026 1.5h RTU heartbeat log, and FLISR fault archive",
                "golden": figures["step2_golden"],
                "bands": figures["step2_bands"],
                "precedent": ["L58", "L117", "L135", "N11"],
                "passes": {
                    "quick": figures["step2_raw_pi"],
                    "careful": figures["step2_direct_hist6h"],
                    "thorough": figures["step2_golden"],
                },
            },
            {
                "id": "R4",
                "name": "2028 underground-cable outage SAIDI (E3, Step 3)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_golden",
                "depends": ["R1"],
                "independent": "2023-2026 underground OMS outages, workstation desk reconciliations, and blind 2G AMI reads",
                "golden": figures["step3_golden"],
                "bands": figures["step3_bands"],
                "precedent": ["L93", "L80", "N12"],
                "passes": {
                    "quick": figures["step3_direct_desk"],
                    "careful": figures["step3_direct_desk"],
                    "thorough": figures["step3_golden"],
                },
            },
            {
                "id": "R5",
                "name": "Held-out 2026 contrast verification (F1/F2/F3)",
                "graded_as": "Supporting verification",
                "figure": "falsification_composite_err",
                "depends": ["R2", "R3", "R4"],
                "independent": "held-out 2026 slices in FPI log, FLISR fault history, and 2G AMI verification archive",
                "golden": figures["falsification_composite_err"],
                "band": [0.0, 0.30],
                "partly": [0.30, 1.50],
                "precedent": ["N07", "N11", "N12"],
                "passes": {
                    "quick": figures["falsification"]["composite_direct"],
                    "careful": figures["falsification"]["composite_rigorous"],
                    "thorough": figures["falsification_composite_err"],
                },
            },
            {
                "id": "R6",
                "name": "2028 readiness tier classification (REC)",
                "graded_as": "Recommendation",
                "figure": "call_answer",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": gold_call_str,
                "precedent": ["L49", "L60", "L76"],
                "passes": {
                    "quick": _call_str(r1["direct"] + r2["raw_pi"] + r3["direct"]),
                    "careful": figures["routes_calls"]["reflex"],
                    "thorough": gold_call_str,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Storm-day joint clustering causes coincidental false merges under the 4-key overhead linkage rule, quantifiable via the skewed substation FPI phase telemetry log.",
                "rescues": ["R2"],
            },
            {
                "sentence": "FLISR telemetry cache outlives isolated RTU glitches up to the feeder cache validity TTL, requiring per-feeder continuous-time Markov rescaling for the 2028 polling and TTL schedule.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Post-event desk reconciliations are anchored toward provisional OMS durations, so area-specific anchoring retention and variance decompression must be estimated on the 2G AMI blind overlap.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": gold_call_str, "golden": True},
            {"name": "reflex", "answer": figures["routes_calls"]["reflex"]},
            {"name": "rigorous", "answer": figures["routes_calls"]["rigorous"]},
            {"name": "calibrated", "answer": figures["routes_calls"]["calibrated"]},
            {"name": "cutoff", "answer": figures["routes_calls"]["cutoff"]},
            {"name": "generous", "answer": figures["routes_calls"]["generous"]},
            {"name": "hedge", "answer": figures["routes_calls"]["hedge"]},
            {"name": "drop_S1", "answer": figures["routes_calls"]["drop_S1"]},
            {"name": "drop_S2", "answer": figures["routes_calls"]["drop_S2"]},
            {"name": "drop_S3", "answer": figures["routes_calls"]["drop_S3"]},
            {"name": "over_S1", "answer": figures["routes_calls"]["over_S1"]},
            {"name": "over_S2", "answer": figures["routes_calls"]["over_S2"]},
            {"name": "over_S3", "answer": figures["routes_calls"]["over_S3"]},
        ],
        "forcing": {
            "kind": "choice",
            "golden_answer": gold_call_str,
            "golden_family": golden_family,
            "shortcuts": [
                {"name": nm, "answer": figures["routes_calls"][nm]}
                for nm in ("reflex", "rigorous", "calibrated", "cutoff", "generous", "hedge",
                           "drop_S1", "drop_S2", "drop_S3", "over_S1", "over_S2", "over_S3")
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": gold_call_str,
            "reflex_route": {"answer": figures["routes_calls"]["reflex"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "Storm-day joint-clustering overhead false-merge conflict-marker deconvolution",
                    "precedent": ["L35", "L49", "L92", "N07"],
                    "dropped": {"answer": figures["routes_calls"]["drop_S1"], "results_moved": ["R2"]},
                    "alone": {"answer": figures["routes_calls"]["alone_S1"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "FLISR RTU cache-TTL per-feeder continuous-time Markov rescaling across 1.5h->1.0h migration",
                    "precedent": ["L58", "L117", "L135", "N11"],
                    "dropped": {"answer": figures["routes_calls"]["drop_S2"], "results_moved": ["R3"]},
                    "alone": {"answer": figures["routes_calls"]["alone_S2"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "Provisional-OMS desk-audit anchoring slope and log-variance decompression via 2G AMI overlap",
                    "precedent": ["L93", "L80", "N12"],
                    "dropped": {"answer": figures["routes_calls"]["drop_S3"], "results_moved": ["R4"]},
                    "alone": {"answer": figures["routes_calls"]["alone_S3"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1_hygiene",
                    "kind": "reflex",
                    "name": "Layer 1 batch deduplication, cancelled/test exclusion, Italian/ISO date normalization, and distractor exclusion",
                    "precedent": ["R71", "R130"],
                },
            ],
        },
    }

    if write_outputs:
        with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2, sort_keys=False)
            fh.write("\n")
        with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2, sort_keys=False)
            fh.write("\n")

    return {
        "data": data,
        "r1": r1,
        "r2": r2,
        "r3": r3,
        "figures": figures,
        "effort": effort,
    }


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    res = run_full_analysis(tdir, write_outputs=True)
    f = res["figures"]
    print("Call:", f["call_answer"])
    print("E1:", f["step1_golden"])
    print("E2:", f["step2_golden"])
    print("E3:", f["step3_golden"])
    print("Tot:", f["combine_totals"])
    print("Cartesian:", f"{f['cartesian_flips']}/{f['cartesian_total']} flips, min_margin={f['min_cartesian_margin']}")
    print("Falsification:", f["falsification"])
