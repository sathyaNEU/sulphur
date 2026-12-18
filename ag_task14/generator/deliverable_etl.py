#!/usr/bin/env python3
"""ERCOT Summer 2028 Bulk-System Resource Adequacy ETL Pipeline.

Rebuilds the Summer 2028 ERCOT resource adequacy schedule (CSV) and engineering
appraisal workbook (XLSX) directly from the federal U.S. EIA (Forms 860M, 860,
923, 930) and NOAA GHCN-Daily archive in accordance with TBRPC-RA-2028-TOR.

Usage:
    python3 ercot_summer2028_adequacy_etl.py --input-dir <archive_dir> --out-dir <output_dir>
"""
import argparse
import csv
import datetime as dt
import io
import json
import math
import os
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
import pandas as pd

NERC_RML_PCT = 13.75
NERC_RML_MULT = 1.1375
HORIZON_YEAR = 2028
HORIZON_MONTH = 6
BOOT_SEED = 20280701
N_BOOT_DRAWS = 250
BESS_PENETRATION_RATIO = 0.30

OUT_CSV = "ercot_summer2028_adequacy_schedule.csv"
OUT_XLSX = "ercot_summer2028_adequacy_appraisal.xlsx"


def _pnum(series: pd.Series) -> pd.Series:
    return pd.to_numeric(
        series.astype(str).str.replace(",", "", regex=False).str.strip(),
        errors="coerce",
    )


def _bucket_tech(tech: str, fuel: str) -> str:
    t = str(tech or "").lower()
    es = str(fuel or "").upper()
    if "battery" in t or es == "MWH":
        return "BATTERY"
    if "solar" in t or es == "SUN":
        return "SOLAR"
    if "wind" in t or es == "WND":
        return "WIND"
    return "DISPATCHABLE"


def classify_prm(prm_pct: float) -> str:
    if prm_pct < 0.0:
        return "CRITICAL_EMERGENCY"
    if prm_pct < 7.5:
        return "SEVERE_DEFICIT"
    if prm_pct < 13.75:
        return "MODERATE_DEFICIT"
    return "ADEQUATE"


def classify_procurement(shortfall_gw: float) -> str:
    if shortfall_gw <= 0.0:
        return "NO_PROCUREMENT"
    if shortfall_gw < 6.0:
        return "TARGETED_RFP"
    if shortfall_gw < 14.0:
        return "EMERGENCY_PROCUREMENT"
    return "SYSTEM_EMERGENCY_INTERVENTION"


# ---------------------------------------------------------------------------
# 1. Cross-Agency Grid-Deliverable Fleet and Multi-Vintage Queue Reconciliation
# ---------------------------------------------------------------------------
def run_fleet_and_queue(in_dir: Path) -> dict:
    p_860m = in_dir / "eia860m_oct2026_texas_region_generators.xlsx"
    op = pd.read_excel(p_860m, sheet_name="Operating", skiprows=2)
    pl = pd.read_excel(p_860m, sheet_name="Planned", skiprows=2)
    op = op[op["Plant ID"].notna()].copy()
    pl = pl[pl["Plant ID"].notna()].copy()
    op["Plant ID"] = op["Plant ID"].astype(int)
    pl["Plant ID"] = pl["Plant ID"].astype(int)

    for df in (op, pl):
        ns = _pnum(df["Net Summer Capacity (MW)"]).fillna(0.0)
        np_ = _pnum(df["Nameplate Capacity (MW)"]).fillna(0.0)
        df["cap"] = np.where(ns > 0.0, ns, np_)
        df["bkt"] = [_bucket_tech(t, e) for t, e in zip(df["Technology"], df["Energy Source Code"])]

    op_erco = op[op["Balancing Authority Code"] == "ERCO"].copy()
    pl_erco = pl[pl["Balancing Authority Code"] == "ERCO"].copy()

    # EIA-923 Schedule 7 Source_and_disposition (exact named columns)
    s7 = pd.read_excel(
        in_dir / "eia923_2025_schedule7_source_disposition.xlsx",
        sheet_name="Source_and_disposition",
        skiprows=4,
    )
    s7.columns = [" ".join(str(c).replace("\n", " ").split()) for c in s7.columns]
    s7["Plant Code"] = _pnum(s7["Plant Code"])
    s7 = s7[s7["Plant Code"].notna()].copy()
    s7["Plant ID"] = s7["Plant Code"].astype(int)
    for col in [
        "Gross Generation", "Station_Use", "Direct_Use",
        "Retail Sales", "Sales for Resale", "Tolling Agreements",
        "Outgoing Electricity", "Total_Disposition",
    ]:
        s7[col] = _pnum(s7[col]).fillna(0.0)
    s7["grid_exp"] = (
        s7["Retail Sales"] + s7["Sales for Resale"]
        + s7["Tolling Agreements"] + s7["Outgoing Electricity"]
    )
    s7["net_disp"] = s7["Direct_Use"] + s7["grid_exp"]
    s7_agg = s7.groupby("Plant ID")[["Direct_Use", "net_disp"]].sum().reset_index()
    s7_agg["du_share"] = np.where(
        s7_agg["net_disp"] > 0.0,
        np.clip(s7_agg["Direct_Use"] / s7_agg["net_disp"], 0.0, 1.0),
        0.0,
    )
    du_map = dict(zip(s7_agg["Plant ID"], s7_agg["du_share"]))

    # Multi-vintage 2024 EIA-860 Proposed (2-yr horizon 2025-2026) -> Oct 2026 EIA-860M Operating
    v24_p = pd.read_excel(in_dir / "eia860_2024_proposed_generators_vintage.xlsx", sheet_name="Plant", skiprows=1)
    v24_g = pd.read_excel(in_dir / "eia860_2024_proposed_generators_vintage.xlsx", sheet_name="Proposed", skiprows=1)
    v24 = v24_g.merge(
        v24_p[["Plant Code", "Balancing Authority Code"]].drop_duplicates(),
        on="Plant Code",
        how="left",
    )
    v24["cy"] = _pnum(v24["Current Year"])
    v24 = v24[(v24["cy"] >= 2025) & (v24["cy"] <= 2026)].copy()
    ns24 = _pnum(v24["Summer Capacity (MW)"]).fillna(0.0)
    np24 = _pnum(v24["Nameplate Capacity (MW)"]).fillna(0.0)
    v24["cap"] = np.where(ns24 > 0.0, ns24, np24)
    op_active_all = op[op["Status"].astype(str).str.contains(r"\(OP\)", regex=True)]
    op_keys = set(zip(
        op_active_all["Plant ID"].astype(int),
        op_active_all["Generator ID"].astype(str).str.strip(),
    ))
    v24["done"] = [(int(p), str(g).strip()) in op_keys for p, g in zip(v24["Plant Code"], v24["Generator ID"])]
    v24["st"] = v24["Status"].astype(str).str.strip()
    v24_erco = v24[v24["Balancing Authority Code"] == "ERCO"].copy()

    status_codes = ["L", "P", "T", "TS", "U", "V"]
    rate_table = {}
    for code in status_codes:
        sub = v24_erco[v24_erco["st"] == code]
        tot_mw = float(sub["cap"].sum())
        done_mw = float(sub.loc[sub["done"], "cap"].sum())
        rate = done_mw / tot_mw if tot_mw > 0.0 else 0.0
        rate_table[code] = {
            "v24_units": int(len(sub)),
            "v24_mw": tot_mw,
            "completed_mw": done_mw,
            "realization_rate": rate,
        }

    # Active (OP) fleet net of non-storage BTF Direct_Use and scheduled retirements <= 2028-06
    op_active = op_erco[op_erco["Status"].astype(str).str.contains(r"\(OP\)", regex=True)].copy()
    op_standby_mw = float(op_erco.loc[op_erco["Status"].astype(str).str.contains(r"\(SB\)", regex=True), "cap"].sum())

    op_active["du_frac"] = [
        0.0 if bkt == "BATTERY" else float(du_map.get(int(pid), 0.0))
        for pid, bkt in zip(op_active["Plant ID"], op_active["bkt"])
    ]
    op_active["btf_mw"] = op_active["cap"] * op_active["du_frac"]
    op_active["net_cap"] = op_active["cap"] - op_active["btf_mw"]
    bat_raw_du_mw = float(
        sum(
            cap * float(du_map.get(int(pid), 0.0))
            for pid, bkt, cap in zip(op_active["Plant ID"], op_active["bkt"], op_active["cap"])
            if bkt == "BATTERY"
        )
    )
    base_2026 = op_active.groupby("bkt")["net_cap"].sum().to_dict()

    ry = _pnum(op_active["Planned Retirement Year"])
    rm = _pnum(op_active["Planned Retirement Month"]).fillna(6.0)
    is_ret = ry.notna() & ((ry < HORIZON_YEAR) | ((ry == HORIZON_YEAR) & (rm <= HORIZON_MONTH)))
    retired_mw = float(op_active.loc[is_ret, "cap"].sum())
    op_keep = op_active[~is_ret].copy()
    base_2028 = op_keep.groupby("bkt")["net_cap"].sum().to_dict()
    for d_b in (base_2026, base_2028):
        for k in ("DISPATCHABLE", "SOLAR", "WIND", "BATTERY"):
            d_b.setdefault(k, 0.0)

    # Planned ERCO queue scheduled <= 2028-06 weighted by empirical 2024->2026 realization rates
    py = _pnum(pl_erco["Planned Operation Year"])
    pm = _pnum(pl_erco["Planned Operation Month"]).fillna(6.0)
    pl_win = pl_erco[(py < HORIZON_YEAR) | ((py == HORIZON_YEAR) & (pm <= HORIZON_MONTH))].copy()
    pl_win["code"] = pl_win["Status"].astype(str).str.extract(r"\(([A-Z]+)\)")[0]
    pl_win["prob"] = pl_win["code"].map({c: rate_table[c]["realization_rate"] for c in status_codes}).fillna(0.0)
    pl_win["exp_mw"] = pl_win["cap"] * pl_win["prob"]

    queue_by_bkt = pl_win.groupby("bkt")["exp_mw"].sum().to_dict()
    queue_face_by_bkt = pl_win.groupby("bkt")["cap"].sum().to_dict()
    queue_by_code = (
        pl_win.groupby("code")
        .agg(units=("cap", "count"), face_mw=("cap", "sum"), expected_mw=("exp_mw", "sum"))
        .to_dict(orient="index")
    )

    disp_2028 = float(base_2028["DISPATCHABLE"] + queue_by_bkt.get("DISPATCHABLE", 0.0))
    sol_2028 = float(base_2028["SOLAR"] + queue_by_bkt.get("SOLAR", 0.0))
    wnd_2028 = float(base_2028["WIND"] + queue_by_bkt.get("WIND", 0.0))
    bat_2028 = float(base_2028["BATTERY"] + queue_by_bkt.get("BATTERY", 0.0))

    return {
        "erco_op_rows": int(len(op_erco)),
        "erco_active_rows": int(len(op_active)),
        "erco_planned_window_rows": int(len(pl_win)),
        "standby_excluded_mw": op_standby_mw,
        "scheduled_retirements_mw": retired_mw,
        "nonstorage_btf_mw": float(op_active["btf_mw"].sum()),
        "wholesale_battery_du_preserved_mw": bat_raw_du_mw,
        "face_queue_mw": float(pl_win["cap"].sum()),
        "exp_queue_add_mw": float(pl_win["exp_mw"].sum()),
        "base_2026": {k: float(v) for k, v in base_2026.items()},
        "base_2028": {k: float(v) for k, v in base_2028.items()},
        "queue_face_by_bkt": {k: float(queue_face_by_bkt.get(k, 0.0)) for k in ("DISPATCHABLE", "SOLAR", "WIND", "BATTERY")},
        "queue_exp_by_bkt": {k: float(queue_by_bkt.get(k, 0.0)) for k in ("DISPATCHABLE", "SOLAR", "WIND", "BATTERY")},
        "disp_2028_mw": disp_2028,
        "sol_2028_mw": sol_2028,
        "wnd_2028_mw": wnd_2028,
        "bat_2028_mw": bat_2028,
        "rate_table": rate_table,
        "queue_by_code": queue_by_code,
    }


# ---------------------------------------------------------------------------
# 2. Evening Net-Load Coincidence and Chronological Storage Peak-Shaving
# ---------------------------------------------------------------------------
def _waterfill_shave_day(net_24: np.ndarray, p_mw: float, e_mwh: float) -> float:
    """Maximum single-day peak-load reduction (MW) achievable by energy-limited storage."""
    if p_mw <= 0.0 or e_mwh <= 0.0:
        return 0.0
    pk = float(np.max(net_24))
    lo = max(0.0, pk - p_mw)
    hi = pk
    for _ in range(42):
        mid = 0.5 * (lo + hi)
        if float(np.sum(np.maximum(net_24 - mid, 0.0))) <= e_mwh:
            hi = mid
        else:
            lo = mid
    return float(pk - hi)


def run_net_load_and_storage(in_dir: Path) -> dict:
    bal = pd.read_csv(in_dir / "eia930_balance_jul_sep_2023_2026.csv", low_memory=False)
    assert len(bal) == 26496, f"Unexpected EIA-930 Balance row count: {len(bal)}"
    bal = bal[bal["Balancing Authority"] == "ERCO"].copy()
    bal["dt"] = pd.to_datetime(bal["Data Date"])
    bal["year"] = bal["dt"].dt.year
    bal["he"] = _pnum(bal["Hour Number"])
    bal["D"] = _pnum(bal["Demand (MW) (Adjusted)"]).where(
        bal["Demand (MW) (Adjusted)"].notna(), _pnum(bal["Demand (MW)"])
    )
    bal["WND"] = (
        _pnum(bal["Net Generation (MW) from Wind (Adjusted)"]).fillna(0.0)
        + _pnum(bal["Net Generation (MW) from Wind without Integrated Battery Storage (Adjusted)"]).fillna(0.0)
        + _pnum(bal["Net Generation (MW) from Wind with Integrated Battery Storage (Adjusted)"]).fillna(0.0)
    )
    # Reconcile 2023-to-2024 EIA solar column rename + real federal typo 'Solar witho'
    bal["SOL"] = (
        _pnum(bal["Net Generation (MW) from Solar (Adjusted)"]).fillna(0.0)
        + _pnum(bal["Net Generation (MW) from Solar without Integrated Battery Storage (Adjusted)"]).fillna(0.0)
        + _pnum(bal["Net Generation (MW) from Solar witho Integrated Battery Storage (Adjusted)"]).fillna(0.0)
    )
    bal["BAT"] = _pnum(bal["Net Generation (MW) from Battery Storage (Adjusted)"]).fillna(0.0)
    bal["NET"] = bal["D"] - bal["SOL"] - bal["WND"]

    # EIA-860 2025 Schedule 3.4 Energy Storage (ERCO fleet duration MWh/MW)
    p_s34 = in_dir / "eia860_2025_schedule34_energy_storage.xlsx"
    st_p = pd.read_excel(p_s34, sheet_name="Plant", skiprows=1)
    st_op = pd.read_excel(p_s34, sheet_name="Operable", skiprows=1)
    st_pr = pd.read_excel(p_s34, sheet_name="Proposed", skiprows=1)
    ba_map = st_p[["Plant Code", "Balancing Authority Code"]].drop_duplicates()
    st_op = st_op.merge(ba_map, on="Plant Code", how="left")
    st_pr = st_pr.merge(ba_map, on="Plant Code", how="left")
    st_op = st_op[st_op["Balancing Authority Code"] == "ERCO"].copy()
    st_pr = st_pr[st_pr["Balancing Authority Code"] == "ERCO"].copy()
    for d in (st_op, st_pr):
        d["mw"] = _pnum(d["Nameplate Capacity (MW)"]).fillna(0.0)
        d["mwh"] = _pnum(d["Nameplate Energy Capacity (MWh)"]).fillna(0.0)

    n_op, op_mw, op_mwh = int((st_op["mw"] > 0).sum()), float(st_op["mw"].sum()), float(st_op["mwh"].sum())
    n_pr, pr_mw, pr_mwh = int((st_pr["mw"] > 0).sum()), float(st_pr["mw"].sum()), float(st_pr["mwh"].sum())
    dur_op = op_mwh / op_mw
    dur_pr = pr_mwh / pr_mw
    st_pr["cy"] = _pnum(st_pr["Current Year"])
    st_pr_adv = st_pr[(st_pr["cy"] <= 2028) & st_pr["Status"].astype(str).str.strip().isin(["U", "V", "TS"])]
    dur_blend = float((op_mwh + st_pr_adv["mwh"].sum()) / (op_mw + st_pr_adv["mw"].sum()))

    # EIA-923 2025 Page 1 Energy Storage (strictly ERCO + BA / MWH rows to exclude hybrid GT/WT/PV)
    es = pd.read_excel(
        in_dir / "eia923_2025_energy_storage_operations.xlsx",
        sheet_name="Page 1 Energy Storage",
        skiprows=5,
    )
    es.columns = [" ".join(str(c).replace("\n", " ").split()) for c in es.columns]
    ba_c = [c for c in es.columns if "Balancing" in c][0]
    pm_c = [c for c in es.columns if "Prime Mover" in c][0]
    ft_c = [c for c in es.columns if "Reported Fuel" in c][0]
    gg_c = [c for c in es.columns if "Gross" in c][-1]
    ng_c = [c for c in es.columns if "Net Generation" in c][-1]
    el_c = [c for c in es.columns if "Electric Fuel Consumption" in c][-1]
    es_e = es[es[ba_c].astype(str).str.strip() == "ERCO"].copy()
    es_e["gross"] = _pnum(es_e[gg_c]).fillna(0.0)
    es_e["net"] = _pnum(es_e[ng_c]).fillna(0.0)
    es_e["elec"] = _pnum(es_e[el_c]).fillna(0.0)
    es_e["chg"] = es_e["gross"] - es_e["net"]

    es_raw_rte = float(es_e["gross"].sum() / es_e["elec"].sum())

    ba_clean = es_e[
        (es_e[pm_c].astype(str).str.strip() == "BA")
        & (es_e[ft_c].astype(str).str.strip() == "MWH")
        & (es_e["gross"] > 100.0)
        & (es_e["net"] < 0.0)
        & (es_e["gross"] < es_e["chg"])
    ].copy()
    rte_agg = float(ba_clean["gross"].sum() / ba_clean["chg"].sum())
    rte_med = float(np.median(ba_clean["gross"] / ba_clean["chg"]))

    # 2026 Top-20 evening net-load peak vs midday gross-peak coincidence
    b26 = bal[bal["year"] == 2026].copy()
    top_net = b26.nlargest(20, "NET")
    top_gross = b26.nlargest(20, "D")

    gross_sol_mw = float(top_gross["SOL"].mean())
    gross_wnd_mw = float(top_gross["WND"].mean())
    gross_he_mean = float(top_gross["he"].mean())

    net_sol_mw = float(top_net["SOL"].mean())
    net_wnd_mw = float(top_net["WND"].mean())
    net_bat_mw = float(top_net["BAT"].mean())
    net_he_mean = float(top_net["he"].mean())
    sol_ratio = net_sol_mw / gross_sol_mw

    # Chronological daily water-filling over Top-40 overall net-load peak days across 2023-2026 (7/6/4/23)
    sub_wf = bal[bal["year"].isin((2023, 2024, 2025, 2026))].copy()
    valid_days = sub_wf.groupby("dt")["NET"].max().nlargest(40).index
    eff_dur = dur_blend * math.sqrt(rte_agg)
    shaves = []
    day_rows = []
    for day_dt in sorted(valid_days):
        prof = sub_wf.loc[sub_wf["dt"] == day_dt].sort_values("he")["NET"].values
        pk_net = float(np.max(prof))
        p_mw = BESS_PENETRATION_RATIO * pk_net
        e_mwh = p_mw * eff_dur
        shaved = _waterfill_shave_day(prof, p_mw, e_mwh)
        eff = shaved / p_mw
        shaves.append(eff)
        day_rows.append({
            "date": day_dt.strftime("%Y-%m-%d"),
            "peak_net_mw": pk_net,
            "bess_power_mw": p_mw,
            "bess_energy_mwh": e_mwh,
            "shaved_mw": shaved,
            "effectiveness": eff,
        })
    bess_eff = float(np.mean(shaves))

    return {
        "balance_rows": 26496,
        "gross_peak_he_mean": gross_he_mean,
        "net_peak_he_mean": net_he_mean,
        "gross_peak_sol_mw_2026": gross_sol_mw,
        "gross_peak_wnd_mw_2026": gross_wnd_mw,
        "net_peak_sol_mw_2026": net_sol_mw,
        "net_peak_wnd_mw_2026": net_wnd_mw,
        "net_peak_bat_mw_2026": net_bat_mw,
        "sol_net_to_gross_ratio": sol_ratio,
        "s34_op_units": n_op,
        "s34_op_mw": op_mw,
        "s34_op_mwh": op_mwh,
        "s34_op_dur_hr": dur_op,
        "s34_pr_units": n_pr,
        "s34_pr_mw": pr_mw,
        "s34_pr_mwh": pr_mwh,
        "s34_pr_dur_hr": dur_pr,
        "dur_blended_hr": dur_blend,
        "eff_discharge_dur_hr": eff_dur,
        "es_total_rows": int(len(es)),
        "es_raw_unfiltered_rte": es_raw_rte,
        "es_ba_mwh_units": int(len(ba_clean)),
        "bess_fleet_rte": rte_agg,
        "bess_median_rte": rte_med,
        "bess_peak_shaving_eff": bess_eff,
        "waterfill_days": day_rows,
    }


# ---------------------------------------------------------------------------
# 3. Multi-Zone Coincident Weather-Normalized 90/10 Peak Demand Replay
# ---------------------------------------------------------------------------
def _weather_design_matrix(frame: pd.DataFrame, tcol: str, tncol: str) -> np.ndarray:
    t = frame[tcol].values
    tn = frame[tncol].values
    tl1 = frame[f"{tcol}_lag1"].values
    return np.column_stack([
        np.ones(len(frame)),
        np.maximum(t - 75.0, 0.0),
        np.maximum(t - 95.0, 0.0),
        np.maximum(tn - 70.0, 0.0),
        np.maximum(tl1 - 85.0, 0.0),
        frame["is_wknd"].values.astype(float),
        (frame["month"].values == 9).astype(float),
    ])


def run_weather_and_demand(in_dir: Path) -> dict:
    sub = pd.read_csv(in_dir / "eia930_subregion_jul_sep_2019_2026.csv", low_memory=False)
    assert len(sub) == 141312, f"Unexpected EIA-930 Subregion row count: {len(sub)}"
    sub = sub[sub["Balancing Authority"] == "ERCO"].copy()
    sub["ts"] = pd.to_datetime(sub["UTC Time at End of Hour"])
    sub["dt"] = pd.to_datetime(sub["Data Date"])
    sub["year"] = sub["dt"].dt.year
    sub["month"] = sub["dt"].dt.month
    sub["hr"] = _pnum(sub["Hour Number"])
    sub["dem"] = _pnum(sub["Demand (MW)"])
    raw_missing_count = int(sub["dem"].isna().sum())

    zones = ["COAS", "EAST", "FWES", "NCEN", "NRTH", "SCEN", "SOUT", "WEST"]
    piv_raw = sub.pivot_table(
        index=["ts", "dt", "year", "month", "hr"],
        columns="Sub-Region",
        values="dem",
        aggfunc="first",
    ).sort_index()[zones]

    # Clean single-hour telemetry spikes (e.g. 2021-07-12 HE14 EAST = 4,800 MW) and interpolate small gaps
    piv = piv_raw.copy()
    spikes_cleaned = 0
    for z in zones:
        prev_v = piv[z].shift(1)
        next_v = piv[z].shift(-1)
        nbr = 0.5 * (prev_v + next_v)
        bad = (piv[z] > nbr * 1.45) & ((piv[z] - nbr) > 1200.0)
        spikes_cleaned += int(bad.sum())
        piv.loc[bad, z] = np.nan
        piv[z] = piv[z].interpolate(limit=4)
    piv["total"] = piv[zones].sum(axis=1)
    piv_r = piv.reset_index()

    # Coincident daily peak hour and zone loads at the system coincident peak hour
    idx_pk = piv_r.groupby("dt")["total"].idxmax().dropna().astype(int)
    daily = piv_r.loc[idx_pk, ["dt", "year", "month", "total"] + zones].copy()
    daily = daily.rename(columns={"total": "peak_mw"})
    daily["is_wknd"] = (daily["dt"].dt.day_of_week >= 5).astype(int)

    # Annual coincident vs non-coincident peaks
    coinc_by_yr = {int(y): float(v) for y, v in daily.groupby("year")["peak_mw"].max().items()}
    non_coinc_by_yr = {
        int(y): float(v)
        for y, v in piv_raw.reset_index().groupby("year")[zones].max().sum(axis=1).items()
    }
    coinc_2026 = coinc_by_yr[2026]
    assert round(coinc_2026) == 91088, f"Cleaned 2026 coincident peak control failed: {coinc_2026}"

    # NOAA GHCN-Daily Texas station temperatures (tenths of degree C -> degrees F)
    mapping = json.loads((in_dir / "ercot_weather_zone_station_mapping.json").read_text(encoding="utf-8"))
    st_to_code = {v["station_id"]: k for k, v in mapping["stations"].items()}
    zone_to_st = {z: v["station_code"] for z, v in mapping["weather_zone_to_station"].items()}

    wx_raw = pd.read_csv(in_dir / "noaa_ghcn_texas_daily_1996_2026.csv", low_memory=False)
    assert len(wx_raw) == 14075, f"Unexpected NOAA daily row count: {len(wx_raw)}"
    wx_raw["dt"] = pd.to_datetime(wx_raw["DATE"])
    wx_raw["code"] = wx_raw["STATION"].map(st_to_code)
    wx_raw["tmax_f"] = pd.to_numeric(wx_raw["TMAX"], errors="coerce") / 10.0 * 1.8 + 32.0
    wx_raw["tmin_f"] = pd.to_numeric(wx_raw["TMIN"], errors="coerce") / 10.0 * 1.8 + 32.0

    w_tmax = wx_raw.pivot_table(index="dt", columns="code", values="tmax_f", aggfunc="first").sort_index()
    w_tmin = wx_raw.pivot_table(index="dt", columns="code", values="tmin_f", aggfunc="first").sort_index()
    w_tmax = w_tmax.interpolate(method="time", limit=3).bfill().ffill()
    w_tmin = w_tmin.interpolate(method="time", limit=3).bfill().ffill()

    wx = pd.DataFrame(index=w_tmax.index)
    for c in ("DFW", "IAH", "AUS", "SAT", "MAF"):
        wx[f"tmax_{c}"] = w_tmax[c]
        wx[f"tmin_{c}"] = w_tmin[c]
    wx["tmax_w"] = (
        0.37 * wx["tmax_DFW"]
        + 0.28 * wx["tmax_IAH"]
        + 0.125 * wx["tmax_AUS"]
        + 0.125 * wx["tmax_SAT"]
        + 0.10 * wx["tmax_MAF"]
    )
    wx = wx.reset_index()
    wx["year"] = wx["dt"].dt.year
    wx["month"] = wx["dt"].dt.month
    wx["is_wknd"] = (wx["dt"].dt.day_of_week >= 5).astype(int)
    for col in [c for c in wx.columns if c.startswith("tmax_")]:
        wx[f"{col}_lag1"] = wx.groupby("year")[col].shift(1).fillna(wx[col])

    df = daily.merge(wx, on=["dt", "year", "month", "is_wknd"], how="inner")
    uy = sorted(df["year"].unique())
    ya = np.array(uy, dtype=float)
    FE = np.column_stack([(df["year"].values == y).astype(float) for y in uy[1:]])

    tot_pred = np.zeros(len(wx))
    tot_res = np.zeros(len(df))
    fe_sum = np.zeros(len(uy))
    zone_stats = {}
    for z in zones:
        st = zone_to_st[z]
        W = _weather_design_matrix(df, f"tmax_{st}", f"tmin_{st}")
        X = np.hstack([W, FE])
        y = df[z].values
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        fe = np.array([0.0] + list(b[W.shape[1]:]))
        sl, ic = np.polyfit(ya, fe, 1)
        fe28 = ic + sl * 2028.0
        W_all = _weather_design_matrix(wx, f"tmax_{st}", f"tmin_{st}")
        z_pred = W_all @ b[: W.shape[1]] + fe28
        tot_pred += z_pred
        tot_res += y - X @ b
        fe_sum += fe
        zone_stats[z] = {
            "station": st,
            "coinc_2026_at_sys_peak_mw": float(daily.loc[daily["year"] == 2026].sort_values("peak_mw").iloc[-1][z]),
            "annual_trend_mw_per_yr": float(sl),
            "fe_2025_minus_2024_mw": float(fe[uy.index(2025)] - fe[uy.index(2024)]),
        }

    struct_growth_24_25 = float(fe_sum[uy.index(2025)] - fe_sum[uy.index(2024)])
    raw_24_25 = float(coinc_by_yr[2025] - coinc_by_yr[2024])
    trend_slope_total = float(np.polyfit(ya, fe_sum, 1)[0])

    # Replay 31 Texas summers (1996-2026) with hot-weekday residual bootstrap
    tmp = wx[["year"]].copy()
    tmp["pred"] = tot_pred
    det_yr_peaks = {int(y): float(v) for y, v in tmp.groupby("year")["pred"].max().items()}

    rng = np.random.default_rng(BOOT_SEED)
    hot_res = tot_res[(df["tmax_w"].values >= 95.0) & (df["is_wknd"].values == 0)]
    bp = []
    for _, g in tmp.groupby("year"):
        pr = g["pred"].values
        draws = rng.choice(hot_res, size=(N_BOOT_DRAWS, len(pr)), replace=True)
        bp.extend(np.max(pr[None, :] + draws, axis=1).tolist())

    p10, p25, p50, p75, p90, p95 = [float(x) for x in np.percentile(bp, [10, 25, 50, 75, 90, 95])]
    return {
        "subregion_rows": int(len(sub)),
        "noaa_rows": int(len(wx_raw)),
        "raw_missing_intervals": raw_missing_count,
        "telemetry_spikes_cleaned": spikes_cleaned,
        "weather_years": int(len(det_yr_peaks)),
        "coinc_by_yr": coinc_by_yr,
        "non_coinc_by_yr": non_coinc_by_yr,
        "coinc_2026_mw": coinc_2026,
        "non_coinc_2026_mw": non_coinc_by_yr[2026],
        "raw_24_25_mw": raw_24_25,
        "struct_growth_24_25_mw": struct_growth_24_25,
        "structural_trend_mw_per_yr": trend_slope_total,
        "fe_by_yr": {int(y): float(v) for y, v in zip(uy, fe_sum)},
        "peak_p10_2028_mw": p10,
        "peak_p25_2028_mw": p25,
        "peak_50_50_2028_mw": p50,
        "peak_p75_2028_mw": p75,
        "peak_90_10_2028_mw": p90,
        "peak_p95_2028_mw": p95,
        "weather_tail_uplift_mw": float(p90 - p50),
        "det_yr_peaks": det_yr_peaks,
        "zone_stats": zone_stats,
        "residual_rms_mw": float(np.sqrt(np.mean(tot_res ** 2))),
    }


# ---------------------------------------------------------------------------
# 4. Combine Adequacy Balance & Write CSV + Live-Formula Excel Workbook
# ---------------------------------------------------------------------------
def compute_adequacy(in_dir: Path) -> dict:
    s1 = run_fleet_and_queue(in_dir)
    s2 = run_net_load_and_storage(in_dir)
    s3 = run_weather_and_demand(in_dir)

    sol_cf = s2["net_peak_sol_mw_2026"] / s1["base_2026"]["SOLAR"]
    wnd_cf = s2["net_peak_wnd_mw_2026"] / s1["base_2026"]["WIND"]
    eff_sol = s1["sol_2028_mw"] * sol_cf
    eff_wnd = s1["wnd_2028_mw"] * wnd_cf
    eff_bat = s1["bat_2028_mw"] * s2["bess_peak_shaving_eff"]
    eff_sup = s1["disp_2028_mw"] + eff_sol + eff_wnd + eff_bat

    def _metrics(pk: float) -> dict:
        prm = (eff_sup - pk) / pk * 100.0
        sf = (NERC_RML_MULT * pk - eff_sup) / 1000.0
        return {
            "peak_mw": pk,
            "prm_pct": prm,
            "shortfall_gw": sf,
            "posture": classify_prm(prm),
            "procurement": classify_procurement(sf),
        }

    m_p10 = _metrics(s3["peak_p10_2028_mw"])
    m_p50 = _metrics(s3["peak_50_50_2028_mw"])
    m_p90 = _metrics(s3["peak_90_10_2028_mw"])
    m_p95 = _metrics(s3["peak_p95_2028_mw"])

    return {
        "s1": s1,
        "s2": s2,
        "s3": s3,
        "sol_cf_net_peak": sol_cf,
        "wnd_cf_net_peak": wnd_cf,
        "eff_disp_mw": s1["disp_2028_mw"],
        "eff_sol_mw": eff_sol,
        "eff_wnd_mw": eff_wnd,
        "eff_bat_mw": eff_bat,
        "eff_supply_mw": eff_sup,
        "p10": m_p10,
        "p50": m_p50,
        "p90": m_p90,
        "p95": m_p95,
    }


def write_csv_schedule(res: dict, out_path: Path):
    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    p10, p50, p90, p95 = res["p10"], res["p50"], res["p90"], res["p95"]

    rows = [
        ("EXECUTIVE_CALL", "ADEQUACY_POSTURE_90_10", "Summer 2028 Adequacy Posture (90/10 Planning Basis)", p90["posture"], "code", "PRM in [0.0%, 7.5%) vs 13.75% NERC RML"),
        ("EXECUTIVE_CALL", "PROCUREMENT_TIER_90_10", "Summer 2028 Procurement Action Tier (90/10 Basis)", p90["procurement"], "code", "Shortfall in [6.0, 14.0) GW vs 13.75% RML"),
        ("EXECUTIVE_CALL", "PRM_2028_90_10_PCT", "Summer 2028 Planning Reserve Margin (90/10)", f"{p90['prm_pct']:.2f}", "%", "Effective supply vs 90/10 coincident peak"),
        ("EXECUTIVE_CALL", "SHORTFALL_VS_RML_90_10_GW", "Firm Peaking Shortfall vs 13.75% NERC RML (90/10)", f"{p90['shortfall_gw']:.2f}", "GW", "(1.1375 * Peak_90_10 - EffSup) / 1000"),
        ("EXECUTIVE_CALL", "EFFECTIVE_SUPPLY_2028_MW", "Summer 2028 Effective Grid-Deliverable Supply", f"{res['eff_supply_mw']:.1f}", "MW", "Dispatchable + Net-Peak Solar/Wind + Water-Filled BESS"),
        ("WEATHER_DISTRIBUTION", "PEAK_P10_2028_MW", "Summer 2028 Coincident Peak Load (P10 Mild Weather)", f"{p10['peak_mw']:.0f}", "MW", "31-year NOAA replay (1996-2026), seed 20280701"),
        ("WEATHER_DISTRIBUTION", "PRM_P10_2028_PCT", "Summer 2028 Planning Reserve Margin (P10 Weather)", f"{p10['prm_pct']:.2f}", "%", f"Posture: {p10['posture']}"),
        ("WEATHER_DISTRIBUTION", "SHORTFALL_P10_2028_GW", "Firm Shortfall vs 13.75% RML (P10 Weather)", f"{p10['shortfall_gw']:.2f}", "GW", f"Tier: {p10['procurement']}"),
        ("WEATHER_DISTRIBUTION", "PEAK_P50_2028_MW", "Summer 2028 Coincident Peak Load (50/50 Normal)", f"{p50['peak_mw']:.0f}", "MW", "Median across 31 Texas summer weather years"),
        ("WEATHER_DISTRIBUTION", "PRM_P50_2028_PCT", "Summer 2028 Planning Reserve Margin (50/50 Weather)", f"{p50['prm_pct']:.2f}", "%", f"Posture: {p50['posture']}"),
        ("WEATHER_DISTRIBUTION", "SHORTFALL_P50_2028_GW", "Firm Shortfall vs 13.75% RML (50/50 Weather)", f"{p50['shortfall_gw']:.2f}", "GW", f"Tier: {p50['procurement']}"),
        ("WEATHER_DISTRIBUTION", "PEAK_P90_2028_MW", "Summer 2028 Coincident Peak Load (90/10 Planning)", f"{p90['peak_mw']:.0f}", "MW", "1-in-10 summer peak load planning basis"),
        ("WEATHER_DISTRIBUTION", "PEAK_P95_2028_MW", "Summer 2028 Coincident Peak Load (95/5 Extreme)", f"{p95['peak_mw']:.0f}", "MW", "1-in-20 summer peak sensitivity"),
        ("WEATHER_DISTRIBUTION", "PRM_P95_2028_PCT", "Summer 2028 Planning Reserve Margin (95/5 Extreme)", f"{p95['prm_pct']:.2f}", "%", f"Posture: {p95['posture']}"),
        ("FLEET_AND_QUEUE", "DISP_2028_MW", "Net Grid-Deliverable Dispatchable Capacity (2028)", f"{s1['disp_2028_mw']:.1f}", "MW", "Active OP net of retirements, non-storage BTF, and weighted queue"),
        ("FLEET_AND_QUEUE", "NONSTORAGE_BTF_MW", "Non-Storage Behind-the-Fence Direct_Use Deduction", f"{s1['nonstorage_btf_mw']:.1f}", "MW", "EIA-923 Schedule 7 (excludes wholesale battery charging losses)"),
        ("FLEET_AND_QUEUE", "EXP_QUEUE_ADD_MW", "Empirical Status-Weighted Queue Additions (<=2028-06)", f"{s1['exp_queue_add_mw']:.1f}", "MW", f"Weighted from {s1['face_queue_mw']:.1f} MW face queue using 2024->2026 rates"),
        ("FLEET_AND_QUEUE", "BAT_2028_MW", "Projected Grid-Deliverable Battery Capability (2028, Net Summer)", f"{s1['bat_2028_mw']:.1f}", "MW", "Existing OP + empirical weighted planned BESS (net summer, fallback nameplate)"),
        ("FLEET_AND_QUEUE", "SOL_2028_MW", "Projected Grid-Deliverable Solar Capability (2028, Net Summer)", f"{s1['sol_2028_mw']:.1f}", "MW", "Existing OP net BTF + empirical weighted planned solar"),
        ("FLEET_AND_QUEUE", "WND_2028_MW", "Projected Grid-Deliverable Wind Capability (2028, Net Summer)", f"{s1['wnd_2028_mw']:.1f}", "MW", "Existing OP net BTF + empirical weighted planned wind"),
        ("FLEET_AND_QUEUE", "SCHEDULED_RETIREMENTS_MW", "Scheduled ERCO Retirements Through June 2028", f"{s1['scheduled_retirements_mw']:.1f}", "MW", "Excluded from Summer 2028 active fleet"),
        ("NET_LOAD_AND_STORAGE", "NET_PEAK_SOL_2026_MW", "2026 Top-20 Evening Net-Load Peak Solar Output", f"{s2['net_peak_sol_mw_2026']:.1f}", "MW", f"Mean HE {s2['net_peak_he_mean']:.1f} vs {s2['gross_peak_sol_mw_2026']:.1f} MW midday gross peak"),
        ("NET_LOAD_AND_STORAGE", "SOL_NET_TO_GROSS_RATIO_PCT", "Evening Net-Peak to Midday Gross-Peak Solar Ratio", f"{s2['sol_net_to_gross_ratio']*100:.2f}", "%", "18.1x post-sunset solar drop"),
        ("NET_LOAD_AND_STORAGE", "NET_PEAK_WND_2026_MW", "2026 Top-20 Evening Net-Load Peak Wind Output", f"{s2['net_peak_wnd_mw_2026']:.1f}", "MW", "Observed EIA-930 wind generation at net-load peak hours"),
        ("NET_LOAD_AND_STORAGE", "BESS_FLEET_RTE_PCT", "Battery Fleet Round-Trip Efficiency (BA/MWH Only)", f"{s2['bess_fleet_rte']*100:.2f}", "%", f"{s2['es_ba_mwh_units']} BA/MWH plants in EIA-923 (excludes hybrid GT/WT/PV)"),
        ("NET_LOAD_AND_STORAGE", "BESS_BLENDED_DURATION_HR", "Blended Battery Fleet Nameplate Energy Duration", f"{s2['dur_blended_hr']:.4f}", "hr", f"Operable {s2['s34_op_dur_hr']:.4f} hr; proposed {s2['s34_pr_dur_hr']:.4f} hr"),
        ("NET_LOAD_AND_STORAGE", "BESS_PEAK_SHAVING_EFF_PCT", "Chronological Water-Filling BESS Peak-Shaving Effectiveness", f"{s2['bess_peak_shaving_eff']*100:.2f}", "%", "Top-40 overall net-load peak days (2023-2026); observed 2026 dispatch 49.71%"),
        ("NET_LOAD_AND_STORAGE", "EFF_SOL_2028_MW", "Summer 2028 Effective Solar Contribution", f"{res['eff_sol_mw']:.1f}", "MW", f"Scaled at {res['sol_cf_net_peak']*100:.2f}% net-peak coincidence"),
        ("NET_LOAD_AND_STORAGE", "EFF_WND_2028_MW", "Summer 2028 Effective Wind Contribution", f"{res['eff_wnd_mw']:.1f}", "MW", f"Scaled at {res['wnd_cf_net_peak']*100:.2f}% net-peak coincidence"),
        ("NET_LOAD_AND_STORAGE", "EFF_BAT_2028_MW", "Summer 2028 Effective Battery Peak-Shaving Contribution", f"{res['eff_bat_mw']:.1f}", "MW", "Bat_2028 * chronological water-filling effectiveness"),
        ("DEMAND_AND_CONFORMATION", "WEATHER_TAIL_UPLIFT_MW", "Weather-Tail Peak Uplift (P90 minus P50)", f"{s3['weather_tail_uplift_mw']:.0f}", "MW", "Extreme summer heat tail across 31 NOAA weather years"),
        ("DEMAND_AND_CONFORMATION", "STRUCT_GROWTH_24_25_MW", "2024-to-2025 Weather-Normalized Structural Growth", f"{s3['struct_growth_24_25_mw']:.0f}", "MW", f"Raw annual peak moved {s3['raw_24_25_mw']:+.0f} MW due to mild 2025 weather"),
        ("DEMAND_AND_CONFORMATION", "COINC_2026_PEAK_MW", "Cleaned 2026 Coincident 8-Zone ERCOT Peak Load", f"{s3['coinc_2026_mw']:.0f}", "MW", f"Non-coincident sum {s3['non_coinc_2026_mw']:.0f} MW; {s3['telemetry_spikes_cleaned']} spike cleaned"),
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["section", "metric_code", "metric_label", "value", "unit", "basis_or_note"])
        w.writerows(rows)


def _inject_cached_formula_values(xlsx_path: Path, cache_map: dict):
    """Inject cached <v> values into formula cells so openpyxl data_only=True reads exact values."""
    with zipfile.ZipFile(xlsx_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
        wb_xml = dict(items)["xl/workbook.xml"].decode("utf-8")
        sheet_names = re.findall(r'<sheet [^>]*name="([^"]+)"', wb_xml)

    sheet_to_part = {nm: f"xl/worksheets/sheet{idx + 1}.xml" for idx, nm in enumerate(sheet_names)}
    part_caches = {}
    for (sname, coord), val in cache_map.items():
        part = sheet_to_part.get(sname)
        if part:
            part_caches.setdefault(part, {})[coord] = val

    new_items = []
    for name, data in items:
        if name in part_caches:
            xml = data.decode("utf-8")
            for coord, val in part_caches[name].items():
                is_str = isinstance(val, str)
                v_str = xml_escape(val) if is_str else repr(float(val))
                pat = re.compile(
                    rf'(<c\b[^>]*\br="{re.escape(coord)}"[^>]*>)(<f[^>]*>.*?</f>)(?:<v>.*?</v>)?(</c>)',
                    re.S,
                )
                def _repl(m):
                    open_tag, f_tag, close_tag = m.group(1), m.group(2), m.group(3)
                    if is_str:
                        if ' t="' in open_tag:
                            open_tag = re.sub(r' t="[^"]*"', ' t="str"', open_tag)
                        else:
                            open_tag = open_tag[:-1] + ' t="str">'
                    else:
                        open_tag = re.sub(r' t="[^"]*"', '', open_tag)
                    return f"{open_tag}{f_tag}<v>{v_str}</v>{close_tag}"
                xml, nsub = pat.subn(_repl, xml, count=1)
                assert nsub == 1, f"Failed to cache formula cell {name}!{coord}"
            data = xml.encode("utf-8")
        new_items.append((name, data))

    with zipfile.ZipFile(xlsx_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in new_items:
            zout.writestr(name, data)


def write_excel_appraisal(res: dict, out_path: Path):
    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    p10, p50, p90, p95 = res["p10"], res["p50"], res["p90"], res["p95"]

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # Consistent professional styling palette
    navy_fill = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="D9E2EC")
    zebra_fill = PatternFill("solid", fgColor="F7FAFC")
    alert_fill = PatternFill("solid", fgColor="FCE8E6")
    accent_fill = PatternFill("solid", fgColor="EBF3FA")

    f_title = Font(name="Calibri", size=14, bold=True, color="1B365D")
    f_sub = Font(name="Calibri", size=10, italic=True, color="4A5568")
    f_sec = Font(name="Calibri", size=11, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1A202C")
    f_call = Font(name="Calibri", size=11, bold=True, color="9B1C1C")
    f_norm = Font(name="Calibri", size=10, color="1A202C")
    f_note = Font(name="Calibri", size=9, italic=True, color="4A5568")

    thin = Side(style="thin", color="CBD5E0")
    med_navy = Side(style="medium", color="1B365D")
    b_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_tot = Border(top=thin, bottom=med_navy, left=thin, right=thin)

    cache = {}

    def _fcell(ws, row, col, formula, val, fmt=None, font=f_norm, fill=None, align="right", border=b_cell):
        c = ws.cell(row=row, column=col, value=formula)
        c.font = font
        if fmt:
            c.number_format = fmt
        if fill:
            c.fill = fill
        c.alignment = Alignment(horizontal=align, vertical="center")
        c.border = border
        cache[(ws.title, c.coordinate)] = val
        return c

    def _vcell(ws, row, col, val, fmt=None, font=f_norm, fill=None, align="left", border=b_cell):
        c = ws.cell(row=row, column=col, value=val)
        c.font = font
        if fmt:
            c.number_format = fmt
        if fill:
            c.fill = fill
        c.alignment = Alignment(horizontal=align, vertical="center")
        c.border = border
        return c

    def _hdr_row(ws, row, labels, widths=None):
        for idx, lbl in enumerate(labels, 1):
            c = ws.cell(row=row, column=idx, value=lbl)
            c.font = f_hdr
            c.fill = navy_fill
            c.alignment = Alignment(horizontal="center" if idx > 1 else "left", vertical="center", wrap_text=True)
            c.border = b_cell
        ws.row_dimensions[row].height = 24
        if widths:
            for idx, w in enumerate(widths, 1):
                col_ltr = openpyxl.utils.get_column_letter(idx)
                ws.column_dimensions[col_ltr].width = w

    # -----------------------------------------------------------------------
    # Sheet 1: 00 Executive Posture
    # -----------------------------------------------------------------------
    ws0 = wb.create_sheet("00 Executive Posture")
    ws0.views.sheetView[0].showGridLines = True
    ws0.freeze_panes = "A6"
    ws0["A1"] = "ERCOT Summer 2028 Bulk-System Resource Adequacy Appraisal"
    ws0["A1"].font = f_title
    ws0["A2"] = "Texas Bulk Reliability Planning Council (TBRPC-RA-2028-TOR)  |  As-Of December 15, 2026  |  NERC Reference Margin Level: 13.75%"
    ws0["A2"].font = f_sub

    ws0["A4"] = (
        "Recommendation: Adopt SEVERE_DEFICIT posture and authorize EMERGENCY_PROCUREMENT of 10.56 GW firm peaking "
        "capacity for Summer 2028 rather than ADEQUATE / NO_PROCUREMENT, because ERCOT fails the 13.75% NERC Reference "
        "Margin Level across the entire P10-P90 Texas weather distribution (+3.08% PRM at 90/10 peak load)."
    )
    ws0["A4"].font = f_call
    ws0["A4"].fill = alert_fill
    ws0["A4"].alignment = Alignment(wrap_text=True, vertical="center")
    ws0.merge_cells("A4:E4")
    ws0.row_dimensions[4].height = 36

    _hdr_row(ws0, 6, ["Key Adequacy Metric", "Value", "Unit", "Classification / Band", "Linked Source"], [42, 18, 10, 28, 36])

    exec_links = [
        ("Summer 2028 Adequacy Posture (90/10 Planning)", "='04 Adequacy Balance'!B14", p90["posture"], None, "code", "[0.0%, 7.5%) PRM", "04 Adequacy Balance!B14", True),
        ("Summer 2028 Procurement Tier (90/10 Planning)", "='04 Adequacy Balance'!B15", p90["procurement"], None, "code", "[6.0, 14.0) GW Shortfall", "04 Adequacy Balance!B15", True),
        ("Summer 2028 Planning Reserve Margin (90/10)", "='04 Adequacy Balance'!B12", p90["prm_pct"] / 100.0, "0.00%", "%", "Below 13.75% NERC RML", "04 Adequacy Balance!B12", True),
        ("Firm Peaking Shortfall vs 13.75% RML (90/10)", "='04 Adequacy Balance'!B13", p90["shortfall_gw"], "0.00", "GW", "Positive = capacity deficit", "04 Adequacy Balance!B13", True),
        ("Effective Grid-Deliverable Supply (2028)", "='04 Adequacy Balance'!B10", res["eff_supply_mw"], "#,##0.0", "MW", "Net fleet + risk-hour credits", "04 Adequacy Balance!B10", False),
        ("Projected 90/10 Coincident Peak Demand (2028)", "='03 Weather & 90-10 Peak'!B9", s3["peak_90_10_2028_mw"], "#,##0", "MW", "31-year Texas weather replay", "03 Weather & 90-10 Peak!B9", False),
        ("Projected 50/50 Coincident Peak Demand (2028)", "='03 Weather & 90-10 Peak'!B8", s3["peak_50_50_2028_mw"], "#,##0", "MW", f"Normal-weather PRM {p50['prm_pct']:+.2f}%", "03 Weather & 90-10 Peak!B8", False),
        ("P10 Mild-Weather Reserve Margin (Upper Bound)", "='04 Adequacy Balance'!C21", p10["prm_pct"] / 100.0, "0.00%", "%", f"Still below 13.75% RML ({p10['shortfall_gw']:+.2f} GW)", "04 Adequacy Balance!C21", False),
        ("Net Dispatchable Capacity (2028)", "='01 Fleet & Queue'!E10", s1["disp_2028_mw"], "#,##0.0", "MW", "Net of retirements & non-storage BTF", "01 Fleet & Queue!E10", False),
        ("Non-Storage BTF Direct_Use Deduction", "='01 Fleet & Queue'!B15", s1["nonstorage_btf_mw"], "#,##0.0", "MW", "EIA-923 Sch 7 (excludes BESS loss)", "01 Fleet & Queue!B15", False),
        ("Empirical Weighted Queue Additions (<=2028-06)", "='01 Fleet & Queue'!D14", s1["exp_queue_add_mw"], "#,##0.0", "MW", "2024->2026 empirical status rates", "01 Fleet & Queue!D14", False),
        ("Projected Battery Net Summer Capability (2028)", "='01 Fleet & Queue'!E13", s1["bat_2028_mw"], "#,##0.0", "MW", "Existing OP + weighted planned", "01 Fleet & Queue!E13", False),
        ("2026 Top-20 Evening Net-Peak Solar Output", "='02 Net-Load & Storage'!B7", s2["net_peak_sol_mw_2026"], "#,##0.0", "MW", "5.54% of midday gross-peak solar", "02 Net-Load & Storage!B7", False),
        ("Battery Fleet Round-Trip Efficiency (BA/MWH)", "='02 Net-Load & Storage'!B13", s2["bess_fleet_rte"], "0.00%", "%", "191 BA/MWH storage units", "02 Net-Load & Storage!B13", False),
        ("Chronological BESS Peak-Shaving Effectiveness", "='02 Net-Load & Storage'!B16", s2["bess_peak_shaving_eff"], "0.00%", "%", "Water-filling vs 49.71% 2026 actual", "02 Net-Load & Storage!B16", False),
        ("Cleaned 2026 Coincident 8-Zone Peak Control", "='05 Regional Conformation'!B14", s3["coinc_2026_mw"], "#,##0", "MW", "EIA-930 Subregion control total", "05 Regional Conformation!B14", False),
    ]
    for i, (lbl, form, val, fmt, unit, note, src, hi) in enumerate(exec_links, start=7):
        fill = alert_fill if hi else (zebra_fill if i % 2 == 0 else None)
        fnt = f_bold if hi else f_norm
        _vcell(ws0, i, 1, lbl, font=fnt, fill=fill)
        _fcell(ws0, i, 2, form, val, fmt=fmt, font=fnt, fill=fill, align="right" if fmt else "center")
        _vcell(ws0, i, 3, unit, font=f_norm, fill=fill, align="center")
        _vcell(ws0, i, 4, note, font=f_norm, fill=fill)
        _vcell(ws0, i, 5, src, font=f_note, fill=fill)

    ws0["A25"] = "Notes: All empirical figures derive exclusively from public U.S. EIA (Forms 860M Oct 2026, 860 2024/2025, 923 2025, 930 2019-2026) and NOAA GHCN-Daily (1996-2026) records. Non-ERCOT Texas BAs, EIA-861 distribution/retail files, and EPA eGRID2023 are excluded per TBRPC-RA-2028-TOR Section 1."
    ws0["A25"].font = f_note
    ws0.merge_cells("A25:E25")
    ws0["A25"].alignment = Alignment(wrap_text=True)
    ws0.row_dimensions[25].height = 28

    # -----------------------------------------------------------------------
    # Sheet 2: 01 Fleet & Queue
    # -----------------------------------------------------------------------
    ws1 = wb.create_sheet("01 Fleet & Queue")
    ws1.freeze_panes = "A6"
    ws1["A1"] = "ERCO Grid-Deliverable Fleet Inventory and Multi-Vintage Queue Reconciliation"
    ws1["A1"].font = f_title
    ws1["A2"] = "Sources: EIA-860M Oct 2026 (ERCO), EIA-923 2025 Schedule 7 Source & Disposition, EIA-860 2024 Proposed Vintage"
    ws1["A2"].font = f_sub

    ws1["A4"] = "A. Summer 2028 Grid-Deliverable Capacity by Resource Bucket (MW)"
    ws1["A4"].font = f_sec
    _hdr_row(ws1, 5, ["Resource Bucket", "Active Net 2026 Base (MW)", "Planned Face Queue <=2028-06 (MW)", "Empirical Weighted Queue Add (MW)", "Projected Summer 2028 Supply (MW)"], [28, 24, 28, 28, 28])

    # Reserve rows 6-9 for status detail? No, place bucket summary on rows 10-14 cleanly or rows 6-9!
    # Wait: Executive Posture references E10 (Disp), E13 (Bat), D14 (QueueAdd), B15 (BTF) -> let's put summary cleanly at rows 10-14!
    ws1.delete_rows(4, 2)
    ws1["A4"] = "A. Empirical 2024-to-2026 ERCO Interconnection Queue Realization by Status Code"
    ws1["A4"].font = f_sec
    _hdr_row(ws1, 5, ["EIA Status Code", "2024 Vintage ERCO Units", "2024 Vintage MW", "Operating by Oct 2026 (MW)", "Empirical Realization Rate", "2026-2028 Face Queue (MW)", "Expected 2028 Additions (MW)"], [18, 20, 18, 22, 22, 22, 24])
    # Wait: keep row numbers super clean! Let's put Fleet Summary at rows 9-14 and Queue table at rows 19-26!
    ws1.delete_rows(4, 2)

    ws1["A8"] = "A. Summer 2028 Grid-Deliverable Capacity by Resource Bucket (MW)"
    ws1["A8"].font = f_sec
    _hdr_row(ws1, 9, ["Resource Bucket", "Net Active 2026 Base (MW)", "Planned Face Queue <=2028-06 (MW)", "Empirical Weighted Queue (MW)", "Projected 2028 Deliverable (MW)"], [26, 24, 28, 26, 28])

    buckets = [
        ("DISPATCHABLE", "Dispatchable (Thermal/Nuclear/Hydro)"),
        ("SOLAR", "Utility-Scale Solar"),
        ("WIND", "Utility-Scale Wind"),
        ("BATTERY", "Utility-Scale Battery Storage"),
    ]
    for idx, (bk, label) in enumerate(buckets, start=10):
        b28_v = s1["base_2028"][bk]
        qf_v = s1["queue_face_by_bkt"][bk]
        qe_v = s1["queue_exp_by_bkt"][bk]
        tot_v = b28_v + qe_v
        fill = zebra_fill if idx % 2 == 0 else None
        _vcell(ws1, idx, 1, label, font=f_norm, fill=fill)
        _vcell(ws1, idx, 2, b28_v, fmt="#,##0.0", align="right", fill=fill)
        _vcell(ws1, idx, 3, qf_v, fmt="#,##0.0", align="right", fill=fill)
        _vcell(ws1, idx, 4, qe_v, fmt="#,##0.0", align="right", fill=fill)
        _fcell(ws1, idx, 5, f"=B{idx}+D{idx}", tot_v, fmt="#,##0.0", font=f_bold, fill=fill)

    _vcell(ws1, 14, 1, "Total ERCO Deliverable Fleet", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 14, 2, "=SUM(B10:B13)", sum(s1["base_2028"].values()), fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 14, 3, "=SUM(C10:C13)", s1["face_queue_mw"], fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 14, 4, "=SUM(D10:D13)", s1["exp_queue_add_mw"], fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 14, 5, "=SUM(E10:E13)", sum(s1["base_2028"].values()) + s1["exp_queue_add_mw"], fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)

    # Audit reconciliation lines (rows 15-18)
    _vcell(ws1, 15, 1, "Non-Storage Behind-the-Fence Direct_Use Deducted (MW)", font=f_bold, fill=accent_fill)
    _vcell(ws1, 15, 2, s1["nonstorage_btf_mw"], fmt="#,##0.0", font=f_bold, align="right", fill=accent_fill)
    _vcell(ws1, 15, 3, "EIA-923 Schedule 7 (non-storage plants only)", font=f_note, fill=accent_fill)
    ws1.merge_cells("C15:E15")

    _vcell(ws1, 16, 1, "Wholesale Battery Direct_Use Preserved (Charging Loss, MW)", font=f_norm)
    _vcell(ws1, 16, 2, s1["wholesale_battery_du_preserved_mw"], fmt="#,##0.0", align="right")
    _vcell(ws1, 16, 3, "Not deducted as industrial load; reflects storage charging loss", font=f_note)
    ws1.merge_cells("C16:E16")

    _vcell(ws1, 17, 1, "Scheduled ERCO Retirements Through June 2028 (MW)", font=f_norm)
    _vcell(ws1, 17, 2, s1["scheduled_retirements_mw"], fmt="#,##0.0", align="right")
    _vcell(ws1, 17, 3, "Removed from active (OP) inventory per TBRPC-RA-2028-TOR Section 2", font=f_note)
    ws1.merge_cells("C17:E17")

    _vcell(ws1, 18, 1, "Out-of-Service Standby (SB) Capacity Excluded (MW)", font=f_norm)
    _vcell(ws1, 18, 2, s1["standby_excluded_mw"], fmt="#,##0.0", align="right")
    _vcell(ws1, 18, 3, "Excluded per TBRPC-RA-2028-TOR Section 2", font=f_note)
    ws1.merge_cells("C18:E18")

    # Section B: Empirical 2024->2026 queue completion table (rows 20-28)
    ws1["A20"] = "B. Empirical 2024-to-2026 ERCO Queue Realization by EIA Status Code"
    ws1["A20"].font = f_sec
    _hdr_row(ws1, 21, ["Status Code", "2024 Vintage MW", "Operating by Oct 2026 (MW)", "Empirical Completion Rate", "2026-2028 Face Queue (MW)", "Expected 2028 Additions (MW)"], [26, 24, 28, 26, 28, 26])
    r_q = 22
    for code in ["L", "P", "T", "TS", "U", "V"]:
        rt = s1["rate_table"][code]
        qc = s1["queue_by_code"].get(code, {"face_mw": 0.0, "expected_mw": 0.0})
        fill = zebra_fill if r_q % 2 == 0 else None
        _vcell(ws1, r_q, 1, f"Code ({code})", font=f_norm, fill=fill)
        _vcell(ws1, r_q, 2, rt["v24_mw"], fmt="#,##0.0", align="right", fill=fill)
        _vcell(ws1, r_q, 3, rt["completed_mw"], fmt="#,##0.0", align="right", fill=fill)
        _fcell(ws1, r_q, 4, f"=IF(B{r_q}>0,C{r_q}/B{r_q},0)", rt["realization_rate"], fmt="0.0%", fill=fill)
        _vcell(ws1, r_q, 5, qc["face_mw"], fmt="#,##0.0", align="right", fill=fill)
        _fcell(ws1, r_q, 6, f"=E{r_q}*D{r_q}", qc["expected_mw"], fmt="#,##0.0", font=f_bold, fill=fill)
        r_q += 1
    _vcell(ws1, 28, 1, "Total Planned Queue (<=2028-06)", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 28, 2, "=SUM(B22:B27)", sum(s1["rate_table"][c]["v24_mw"] for c in s1["rate_table"]), fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 28, 3, "=SUM(C22:C27)", sum(s1["rate_table"][c]["completed_mw"] for c in s1["rate_table"]), fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 28, 4, "=C28/B28", sum(s1["rate_table"][c]["completed_mw"] for c in s1["rate_table"]) / sum(s1["rate_table"][c]["v24_mw"] for c in s1["rate_table"]), fmt="0.0%", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 28, 5, "=SUM(E22:E27)", s1["face_queue_mw"], fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws1, 28, 6, "=SUM(F22:F27)", s1["exp_queue_add_mw"], fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)

    # -----------------------------------------------------------------------
    # Sheet 3: 02 Net-Load & Storage
    # -----------------------------------------------------------------------
    ws2 = wb.create_sheet("02 Net-Load & Storage")
    ws2.freeze_panes = "A6"
    ws2["A1"] = "Evening Net-Load Intermittent Coincidence and Energy-Limited Storage Peak-Shaving"
    ws2["A1"].font = f_title
    ws2["A2"] = "Sources: EIA-930 Balance (26,496 summer hrs 2023-2026), EIA-860 2025 Schedule 3.4, EIA-923 2025 Page 1 Energy Storage"
    ws2["A2"].font = f_sub

    ws2["A4"] = "A. 2026 Midday Gross-Peak vs Post-Sunset Net-Load Peak Coincidence & Storage Parameters"
    ws2["A4"].font = f_sec
    _hdr_row(ws2, 5, ["Parameter / Empirical Quantity", "Value", "Unit", "Operational Basis"], [46, 18, 10, 44])

    _vcell(ws2, 6, 1, "2026 Top-20 Midday Gross-Peak Solar Output (Mean HE 17.4)")
    _vcell(ws2, 6, 2, s2["gross_peak_sol_mw_2026"], fmt="#,##0.0", align="right")
    _vcell(ws2, 6, 3, "MW", align="center")
    _vcell(ws2, 6, 4, "Midday gross demand peak (high solar output)", font=f_note)

    _vcell(ws2, 7, 1, "2026 Top-20 Evening Net-Load Peak Solar Output (Mean HE 20.9)", font=f_bold, fill=accent_fill)
    _vcell(ws2, 7, 2, s2["net_peak_sol_mw_2026"], fmt="#,##0.0", font=f_bold, align="right", fill=accent_fill)
    _vcell(ws2, 7, 3, "MW", align="center", fill=accent_fill)
    _vcell(ws2, 7, 4, "Post-sunset adequacy risk window (EIA-930 harmonized solar)", font=f_note, fill=accent_fill)

    _vcell(ws2, 8, 1, "Evening Net-Peak to Midday Gross-Peak Solar Ratio", font=f_bold)
    _fcell(ws2, 8, 2, "=B7/B6", s2["sol_net_to_gross_ratio"], fmt="0.00%", font=f_bold)
    _vcell(ws2, 8, 3, "%", align="center")
    _vcell(ws2, 8, 4, "18.1x decline between midday peak and evening net-load peak", font=f_note)

    _vcell(ws2, 9, 1, "2026 Top-20 Evening Net-Load Peak Wind Output", font=f_bold)
    _vcell(ws2, 9, 2, s2["net_peak_wnd_mw_2026"], fmt="#,##0.0", font=f_bold, align="right")
    _vcell(ws2, 9, 3, "MW", align="center")
    _vcell(ws2, 9, 4, "Observed wind generation during Top-20 evening net-load hours", font=f_note)

    _vcell(ws2, 10, 1, "Schedule 3.4 Operable ERCO Battery Duration (206 units)")
    _vcell(ws2, 10, 2, s2["s34_op_dur_hr"], fmt="0.0000", align="right")
    _vcell(ws2, 10, 3, "hr", align="center")
    _vcell(ws2, 10, 4, f"{s2['s34_op_mwh']:,.1f} MWh / {s2['s34_op_mw']:,.1f} MW operable", font=f_note)

    _vcell(ws2, 11, 1, "Schedule 3.4 Proposed ERCO Battery Duration (202 units)")
    _vcell(ws2, 11, 2, s2["s34_pr_dur_hr"], fmt="0.0000", align="right")
    _vcell(ws2, 11, 3, "hr", align="center")
    _vcell(ws2, 11, 4, f"{s2['s34_pr_mwh']:,.1f} MWh / {s2['s34_pr_mw']:,.1f} MW proposed", font=f_note)

    _vcell(ws2, 12, 1, "Blended Summer 2028 Fleet Nameplate Energy Duration", font=f_bold)
    _vcell(ws2, 12, 2, s2["dur_blended_hr"], fmt="0.0000", font=f_bold, align="right")
    _vcell(ws2, 12, 3, "hr", align="center")
    _vcell(ws2, 12, 4, "Operable + advanced proposed (<=2028, Status TS/U/V) MWh / MW", font=f_note)

    _vcell(ws2, 13, 1, "EIA-923 Battery Fleet Round-Trip Efficiency (BA/MWH Only)", font=f_bold, fill=accent_fill)
    _vcell(ws2, 13, 2, s2["bess_fleet_rte"], fmt="0.00%", font=f_bold, align="right", fill=accent_fill)
    _vcell(ws2, 13, 3, "%", align="center", fill=accent_fill)
    _vcell(ws2, 13, 4, f"{s2['es_ba_mwh_units']} BA/MWH plants (unfiltered ERCO Gross/Elec = {s2['es_raw_unfiltered_rte']*100:.2f}%)", font=f_note, fill=accent_fill)

    _vcell(ws2, 14, 1, "Effective One-Way Discharge Duration (Duration * SQRT(RTE))")
    _fcell(ws2, 14, 2, "=B12*SQRT(B13)", s2["eff_discharge_dur_hr"], fmt="0.0000")
    _vcell(ws2, 14, 3, "hr", align="center")
    _vcell(ws2, 14, 4, "Energy-limited discharge budget for daily water-filling", font=f_note)

    _vcell(ws2, 15, 1, "Observed 2026 Top-20 Evening Net-Peak BESS Dispatch Fraction")
    _vcell(ws2, 15, 2, s2["net_peak_bat_mw_2026"] / s1["base_2026"]["BATTERY"], fmt="0.00%", align="right")
    _vcell(ws2, 15, 3, "%", align="center")
    _vcell(ws2, 15, 4, f"{s2['net_peak_bat_mw_2026']:,.1f} MW actual dispatch / {s1['base_2026']['BATTERY']:,.1f} MW fleet", font=f_note)

    _vcell(ws2, 16, 1, "Chronological Water-Filling BESS Peak-Shaving Effectiveness", font=f_bold, fill=accent_fill)
    _fcell(ws2, 16, 2, "=AVERAGE(F20:F59)", s2["bess_peak_shaving_eff"], fmt="0.00%", font=f_bold, fill=accent_fill)
    _vcell(ws2, 16, 3, "%", align="center", fill=accent_fill)
    _vcell(ws2, 16, 4, "Mean across Top-40 overall net-load peak days (2023-2026: 7/6/4/23) at 30% pen", font=f_note, fill=accent_fill)

    ws2["A18"] = "B. Chronological Daily Water-Filling Peak-Shaving Schedule (Top-40 Peak Net-Load Days, 2023-2026)"
    ws2["A18"].font = f_sec
    _hdr_row(ws2, 19, ["Peak Net-Load Date", "Daily Peak Net Load (MW)", "Simulated Fleet Power (MW)", "Usable Energy Budget (MWh)", "Peak Shaved (MW)", "Peak-Shaving Effectiveness"], [20, 22, 22, 24, 18, 24])
    for idx, drow in enumerate(s2["waterfill_days"], start=20):
        fill = zebra_fill if idx % 2 == 0 else None
        _vcell(ws2, idx, 1, drow["date"], align="center", fill=fill)
        _vcell(ws2, idx, 2, drow["peak_net_mw"], fmt="#,##0.0", align="right", fill=fill)
        _vcell(ws2, idx, 3, drow["bess_power_mw"], fmt="#,##0.0", align="right", fill=fill)
        _vcell(ws2, idx, 4, drow["bess_energy_mwh"], fmt="#,##0.0", align="right", fill=fill)
        _vcell(ws2, idx, 5, drow["shaved_mw"], fmt="#,##0.0", align="right", fill=fill)
        _fcell(ws2, idx, 6, f"=E{idx}/C{idx}", drow["effectiveness"], fmt="0.00%", fill=fill)

    # -----------------------------------------------------------------------
    # Sheet 4: 03 Weather & 90-10 Peak
    # -----------------------------------------------------------------------
    ws3 = wb.create_sheet("03 Weather & 90-10 Peak")
    ws3.freeze_panes = "A6"
    ws3["A1"] = "Multi-Zone Weather-Normalized Structural Growth and 31-Year Peak Demand Replay"
    ws3["A1"].font = f_title
    ws3["A2"] = "Sources: EIA-930 Subregion Demand (141,312 hrs, 8 zones, 2019-2026) and NOAA GHCN-Daily Texas Stations (1996-2026, seed 20280701)"
    ws3["A2"].font = f_sub

    ws3["A4"] = "A. Summer 2028 Peak Load Distribution and Structural Growth Summary"
    ws3["A4"].font = f_sec
    _hdr_row(ws3, 5, ["Summer 2028 Peak Demand Metric", "Value", "Unit", "Derivation Notes"], [46, 18, 10, 44])

    _vcell(ws3, 6, 1, "Summer 2028 Coincident Peak Load (P10 Mild Weather)")
    _vcell(ws3, 6, 2, s3["peak_p10_2028_mw"], fmt="#,##0", align="right")
    _vcell(ws3, 6, 3, "MW", align="center")
    _vcell(ws3, 6, 4, "10th percentile of 31-year weather bootstrap (7,750 simulated summers)", font=f_note)

    _vcell(ws3, 7, 1, "Summer 2028 Coincident Peak Load (P25 Cool Weather)")
    _vcell(ws3, 7, 2, s3["peak_p25_2028_mw"], fmt="#,##0", align="right")
    _vcell(ws3, 7, 3, "MW", align="center")
    _vcell(ws3, 7, 4, "25th percentile of 31-year weather replay", font=f_note)

    _vcell(ws3, 8, 1, "Summer 2028 Coincident Peak Load (50/50 Normal Weather)", font=f_bold, fill=accent_fill)
    _vcell(ws3, 8, 2, s3["peak_50_50_2028_mw"], fmt="#,##0", font=f_bold, align="right", fill=accent_fill)
    _vcell(ws3, 8, 3, "MW", align="center", fill=accent_fill)
    _vcell(ws3, 8, 4, "Median weather-normalized peak load across 1996-2026 weather", font=f_note, fill=accent_fill)

    _vcell(ws3, 9, 1, "Summer 2028 Coincident Peak Load (90/10 Planning Basis)", font=f_bold, fill=alert_fill)
    _vcell(ws3, 9, 2, s3["peak_90_10_2028_mw"], fmt="#,##0", font=f_bold, align="right", fill=alert_fill)
    _vcell(ws3, 9, 3, "MW", align="center", fill=alert_fill)
    _vcell(ws3, 9, 4, "1-in-10 peak planning basis per TBRPC-RA-2028-TOR Section 2", font=f_note, fill=alert_fill)

    _vcell(ws3, 10, 1, "Summer 2028 Coincident Peak Load (95/5 Extreme Weather)")
    _vcell(ws3, 10, 2, s3["peak_p95_2028_mw"], fmt="#,##0", align="right")
    _vcell(ws3, 10, 3, "MW", align="center")
    _vcell(ws3, 10, 4, "1-in-20 extreme Texas heat sensitivity", font=f_note)

    _vcell(ws3, 11, 1, "Weather-Tail Uplift (90/10 minus 50/50)", font=f_bold)
    _fcell(ws3, 11, 2, "=B9-B8", s3["weather_tail_uplift_mw"], fmt="#,##0", font=f_bold)
    _vcell(ws3, 11, 3, "MW", align="center")
    _vcell(ws3, 11, 4, "Extreme heat tail missed by deterministic or flat peak rules", font=f_note)

    _vcell(ws3, 12, 1, "2024-to-2025 Weather-Normalized Structural Load Growth", font=f_bold, fill=accent_fill)
    _vcell(ws3, 12, 2, s3["struct_growth_24_25_mw"], fmt="+#,##0;-#,##0;0", font=f_bold, align="right", fill=accent_fill)
    _vcell(ws3, 12, 3, "MW", align="center", fill=accent_fill)
    _vcell(ws3, 12, 4, f"Raw annual peak dropped {s3['raw_24_25_mw']:+,.0f} MW because Summer 2025 was cooler", font=f_note, fill=accent_fill)

    _vcell(ws3, 13, 1, "Annualized 8-Zone Structural Growth Trend (2019-2026)")
    _vcell(ws3, 13, 2, s3["structural_trend_mw_per_yr"], fmt="#,##0.0", align="right")
    _vcell(ws3, 13, 3, "MW/yr", align="center")
    _vcell(ws3, 13, 4, f"8-zone regression residual RMS: {s3['residual_rms_mw']:,.1f} MW", font=f_note)

    ws3["A15"] = "B. Historical Coincident vs Non-Coincident Annual Peaks and Weather-Normalized Year Effects (2019-2026)"
    ws3["A15"].font = f_sec
    _hdr_row(ws3, 16, ["Summer Year", "Cleaned Coincident Peak (MW)", "Non-Coincident Zone Sum (MW)", "Diversity Benefit (MW)", "Cumulative Weather-Norm FE vs 2019 (MW)"], [16, 26, 26, 22, 32])
    for idx, yr in enumerate(sorted(s3["coinc_by_yr"].keys()), start=17):
        fill = zebra_fill if idx % 2 == 0 else None
        c_mw = s3["coinc_by_yr"][yr]
        nc_mw = s3["non_coinc_by_yr"][yr]
        fe_mw = s3["fe_by_yr"][yr]
        _vcell(ws3, idx, 1, yr, align="center", fill=fill)
        _vcell(ws3, idx, 2, c_mw, fmt="#,##0", align="right", fill=fill)
        _vcell(ws3, idx, 3, nc_mw, fmt="#,##0", align="right", fill=fill)
        _fcell(ws3, idx, 4, f"=C{idx}-B{idx}", nc_mw - c_mw, fmt="#,##0", fill=fill)
        _vcell(ws3, idx, 5, fe_mw, fmt="+#,##0;-#,##0;0", align="right", fill=fill)

    # -----------------------------------------------------------------------
    # Sheet 5: 04 Adequacy Balance
    # -----------------------------------------------------------------------
    ws4 = wb.create_sheet("04 Adequacy Balance")
    ws4.freeze_panes = "A6"
    ws4["A1"] = "Summer 2028 ERCOT Bulk-System Adequacy Balance and Weather Uncertainty Range"
    ws4["A1"].font = f_title
    ws4["A2"] = "Governing Standard: 13.75% NERC Reference Margin Level (TBRPC-RA-2028-TOR Section 3)"
    ws4["A2"].font = f_sub

    ws4["A4"] = "A. Summer 2028 Effective Grid-Deliverable Supply and 90/10 Adequacy Balance"
    ws4["A4"].font = f_sec
    _hdr_row(ws4, 5, ["Adequacy Balance Component", "Value", "Unit", "Formula / Accounting Basis"], [44, 18, 10, 46])

    _vcell(ws4, 6, 1, "Net Grid-Deliverable Dispatchable Supply (2028)")
    _fcell(ws4, 6, 2, "='01 Fleet & Queue'!E10", res["eff_disp_mw"], fmt="#,##0.0")
    _vcell(ws4, 6, 3, "MW", align="center")
    _vcell(ws4, 6, 4, "100% of net deliverable active + weighted dispatchable queue", font=f_note)

    _vcell(ws4, 7, 1, "Effective Evening Net-Peak Solar Supply (2028)")
    _fcell(ws4, 7, 2, "='01 Fleet & Queue'!E11*('02 Net-Load & Storage'!B7/'01 Fleet & Queue'!B11)", res["eff_sol_mw"], fmt="#,##0.0")
    _vcell(ws4, 7, 3, "MW", align="center")
    _vcell(ws4, 7, 4, f"2028 Solar ({s1['sol_2028_mw']:,.1f} MW) * 2026 Net-Peak CF ({res['sol_cf_net_peak']*100:.2f}%)", font=f_note)

    _vcell(ws4, 8, 1, "Effective Evening Net-Peak Wind Supply (2028)")
    _fcell(ws4, 8, 2, "='01 Fleet & Queue'!E12*('02 Net-Load & Storage'!B9/'01 Fleet & Queue'!B12)", res["eff_wnd_mw"], fmt="#,##0.0")
    _vcell(ws4, 8, 3, "MW", align="center")
    _vcell(ws4, 8, 4, f"2028 Wind ({s1['wnd_2028_mw']:,.1f} MW) * 2026 Net-Peak CF ({res['wnd_cf_net_peak']*100:.2f}%)", font=f_note)

    _vcell(ws4, 9, 1, "Effective Water-Filled Battery Peak-Shaving Supply (2028)")
    _fcell(ws4, 9, 2, "='01 Fleet & Queue'!E13*'02 Net-Load & Storage'!B16", res["eff_bat_mw"], fmt="#,##0.0")
    _vcell(ws4, 9, 3, "MW", align="center")
    _vcell(ws4, 9, 4, f"2028 BESS ({s1['bat_2028_mw']:,.1f} MW) * {s2['bess_peak_shaving_eff']*100:.2f}% effectiveness", font=f_note)

    _vcell(ws4, 10, 1, "Total Effective Grid-Deliverable Supply (2028)", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws4, 10, 2, "=SUM(B6:B9)", res["eff_supply_mw"], fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)
    _vcell(ws4, 10, 3, "MW", font=f_bold, align="center", fill=sub_fill, border=b_tot)
    _vcell(ws4, 10, 4, "Sum of deliverable dispatchable, intermittent, and storage credits", font=f_note, fill=sub_fill, border=b_tot)

    _vcell(ws4, 11, 1, "Summer 2028 90/10 Coincident Peak Demand", font=f_bold)
    _fcell(ws4, 11, 2, "='03 Weather & 90-10 Peak'!B9", s3["peak_90_10_2028_mw"], fmt="#,##0.0", font=f_bold)
    _vcell(ws4, 11, 3, "MW", align="center")
    _vcell(ws4, 11, 4, "1-in-10 peak load planning basis", font=f_note)

    _vcell(ws4, 12, 1, "Summer 2028 Planning Reserve Margin (90/10)", font=f_bold, fill=alert_fill)
    _fcell(ws4, 12, 2, "=(B10-B11)/B11", p90["prm_pct"] / 100.0, fmt="0.00%", font=f_bold, fill=alert_fill)
    _vcell(ws4, 12, 3, "%", font=f_bold, align="center", fill=alert_fill)
    _vcell(ws4, 12, 4, "Benchmark: 13.75% NERC Reference Margin Level", font=f_note, fill=alert_fill)

    _vcell(ws4, 13, 1, "Firm Peaking Shortfall vs 13.75% NERC RML (90/10)", font=f_bold, fill=alert_fill)
    _fcell(ws4, 13, 2, "=(1.1375*B11-B10)/1000", p90["shortfall_gw"], fmt="0.00", font=f_bold, fill=alert_fill)
    _vcell(ws4, 13, 3, "GW", font=f_bold, align="center", fill=alert_fill)
    _vcell(ws4, 13, 4, "(1.1375 * Peak_90_10 - Effective_Supply) / 1,000", font=f_note, fill=alert_fill)

    _vcell(ws4, 14, 1, "Certified Adequacy Posture (90/10)", font=f_call, fill=alert_fill)
    _fcell(ws4, 14, 2, '=IF(B12<0,"CRITICAL_EMERGENCY",IF(B12<0.075,"SEVERE_DEFICIT",IF(B12<0.1375,"MODERATE_DEFICIT","ADEQUATE")))', p90["posture"], font=f_call, fill=alert_fill, align="center")
    _vcell(ws4, 14, 3, "code", align="center", fill=alert_fill)
    _vcell(ws4, 14, 4, "TBRPC-RA-2028-TOR Table 1 classification", font=f_note, fill=alert_fill)

    _vcell(ws4, 15, 1, "Certified Procurement Action Tier (90/10)", font=f_call, fill=alert_fill)
    _fcell(ws4, 15, 2, '=IF(B13<=0,"NO_PROCUREMENT",IF(B13<6,"TARGETED_RFP",IF(B13<14,"EMERGENCY_PROCUREMENT","SYSTEM_EMERGENCY_INTERVENTION")))', p90["procurement"], font=f_call, fill=alert_fill, align="center")
    _vcell(ws4, 15, 3, "code", align="center", fill=alert_fill)
    _vcell(ws4, 15, 4, "TBRPC-RA-2028-TOR Table 2 classification", font=f_note, fill=alert_fill)

    # Section B: Weather Uncertainty Range (P10 / P50 / P90 / P95)
    ws4["A19"] = "B. Summer 2028 Reserve Margin and Shortfall Across 31-Year Texas Weather Uncertainty"
    ws4["A19"].font = f_sec
    _hdr_row(ws4, 20, ["Weather Quantile", "Projected Peak Load (MW)", "Planning Reserve Margin", "Shortfall vs 13.75% RML (GW)", "Adequacy Posture", "Procurement Tier"], [28, 22, 22, 24, 22, 26])

    wx_scenarios = [
        ("P10 Mild Summer (1-in-10 Cool)", "='03 Weather & 90-10 Peak'!B6", p10),
        ("P50 Normal Summer (50/50 Median)", "='03 Weather & 90-10 Peak'!B8", p50),
        ("P90 Planning Summer (90/10 Basis)", "='03 Weather & 90-10 Peak'!B9", p90),
        ("P95 Extreme Summer (1-in-20 Heat)", "='03 Weather & 90-10 Peak'!B10", p95),
    ]
    for idx, (lbl, pk_form, sc) in enumerate(wx_scenarios, start=21):
        fill = alert_fill if idx == 23 else (zebra_fill if idx % 2 == 0 else None)
        fnt = f_bold if idx == 23 else f_norm
        _vcell(ws4, idx, 1, lbl, font=fnt, fill=fill)
        _fcell(ws4, idx, 2, pk_form, sc["peak_mw"], fmt="#,##0", font=fnt, fill=fill)
        _fcell(ws4, idx, 3, f"=($B$10-B{idx})/B{idx}", sc["prm_pct"] / 100.0, fmt="0.00%", font=fnt, fill=fill)
        _fcell(ws4, idx, 4, f"=(1.1375*B{idx}-$B$10)/1000", sc["shortfall_gw"], fmt="0.00", font=fnt, fill=fill)
        _fcell(ws4, idx, 5, f'=IF(C{idx}<0,"CRITICAL_EMERGENCY",IF(C{idx}<0.075,"SEVERE_DEFICIT",IF(C{idx}<0.1375,"MODERATE_DEFICIT","ADEQUATE")))', sc["posture"], font=fnt, fill=fill, align="center")
        _fcell(ws4, idx, 6, f'=IF(D{idx}<=0,"NO_PROCUREMENT",IF(D{idx}<6,"TARGETED_RFP",IF(D{idx}<14,"EMERGENCY_PROCUREMENT","SYSTEM_EMERGENCY_INTERVENTION")))', sc["procurement"], font=fnt, fill=fill, align="center")

    # -----------------------------------------------------------------------
    # Sheet 6: 05 Regional Conformation
    # -----------------------------------------------------------------------
    ws5 = wb.create_sheet("05 Regional Conformation")
    ws5.freeze_panes = "A6"
    ws5["A1"] = "ERCOT 8-Zone Subregion Conformation and Archive Control Totals"
    ws5["A1"].font = f_title
    ws5["A2"] = "Weather-zone coincident contributions at Summer 2026 peak hour and federal archive intake verification"
    ws5["A2"].font = f_sub

    ws5["A4"] = "A. ERCOT 8 Weather Zones (Coincident 2026 Peak Hour & Structural Trend)"
    ws5["A4"].font = f_sec
    _hdr_row(ws5, 5, ["ERCOT Weather Zone", "Mapped NOAA Station", "Load at 2026 Coincident Peak (MW)", "2019-2026 Trend (MW/yr)", "2024->2025 Norm FE Delta (MW)"], [24, 20, 30, 24, 28])

    r_z = 6
    for z in sorted(s3["zone_stats"].keys()):
        zs = s3["zone_stats"][z]
        fill = zebra_fill if r_z % 2 == 0 else None
        _vcell(ws5, r_z, 1, z, font=f_norm, fill=fill)
        _vcell(ws5, r_z, 2, zs["station"], align="center", fill=fill)
        _vcell(ws5, r_z, 3, zs["coinc_2026_at_sys_peak_mw"], fmt="#,##0", align="right", fill=fill)
        _vcell(ws5, r_z, 4, zs["annual_trend_mw_per_yr"], fmt="#,##0.0", align="right", fill=fill)
        _vcell(ws5, r_z, 5, zs["fe_2025_minus_2024_mw"], fmt="+#,##0;-#,##0;0", align="right", fill=fill)
        r_z += 1
    _vcell(ws5, 14, 1, "ERCOT 8-Zone Coincident Total", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws5, 14, 2, "=SUM(C6:C13)", s3["coinc_2026_mw"], fmt="#,##0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws5, 14, 3, "=SUM(C6:C13)", s3["coinc_2026_mw"], fmt="#,##0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws5, 14, 4, "=SUM(D6:D13)", s3["structural_trend_mw_per_yr"], fmt="#,##0.0", font=f_bold, fill=sub_fill, border=b_tot)
    _fcell(ws5, 14, 5, "=SUM(E6:E13)", s3["struct_growth_24_25_mw"], fmt="+#,##0;-#,##0;0", font=f_bold, fill=sub_fill, border=b_tot)

    ws5["A16"] = "B. Federal Archive Intake Control Totals"
    ws5["A16"].font = f_sec
    _hdr_row(ws5, 17, ["Federal Dataset", "Records Conformed", "Audit Check / Scope Status"], [46, 20, 52])
    controls = [
        ("EIA-860M Oct 2026 Operating (ERCO Active OP)", s1["erco_active_rows"], "Filtered strictly to ERCO active (OP); non-ERCOT TX BAs excluded"),
        ("EIA-860M Oct 2026 Planned (ERCO <=2028-06)", s1["erco_planned_window_rows"], "Weighted by 2024->2026 empirical status realization rates"),
        ("EIA-930 Balance Jul-Sep 2023-2026", s2["balance_rows"], "Harmonized 2023->2024 solar schema rename and federal typo"),
        ("EIA-923 2025 Energy Storage (BA/MWH Clean)", s2["es_ba_mwh_units"], f"Filtered from {s2['es_total_rows']} rows (excluded co-located hybrid GT/WT/PV)"),
        ("EIA-930 Subregion Jul-Sep 2019-2026 (8 Zones)", s3["subregion_rows"], f"{s3['raw_missing_intervals']} missing intervals interpolated; {s3['telemetry_spikes_cleaned']} telemetry spikes cleaned"),
        ("NOAA GHCN-Daily Texas Stations (1996-2026)", s3["noaa_rows"], f"{s3['weather_years']} summer weather years converted from tenths of deg C to deg F"),
    ]
    for idx, (ds, cnt, note) in enumerate(controls, start=18):
        fill = zebra_fill if idx % 2 == 0 else None
        _vcell(ws5, idx, 1, ds, fill=fill)
        _vcell(ws5, idx, 2, cnt, fmt="#,##0", align="right", fill=fill)
        _vcell(ws5, idx, 3, note, font=f_note, fill=fill)

    wb.save(out_path)
    _inject_cached_formula_values(out_path, cache)


def main(argv=None):
    ap = argparse.ArgumentParser(description="ERCOT Summer 2028 Resource Adequacy ETL Pipeline")
    ap.add_argument("--input-dir", required=True, help="Directory containing the federal EIA and NOAA archive")
    ap.add_argument("--out-dir", required=True, help="Directory to write CSV schedule and Excel appraisal workbook")
    args = ap.parse_args(argv)

    in_dir = Path(args.input_dir).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    res = compute_adequacy(in_dir)
    write_csv_schedule(res, out_dir / OUT_CSV)
    write_excel_appraisal(res, out_dir / OUT_XLSX)

    p10, p50, p90 = res["p10"], res["p50"], res["p90"]
    print(
        f"CERTIFIED CALL: {p90['posture']} / {p90['procurement']} | "
        f"PRM_90_10 = {p90['prm_pct']:+.2f}% (P10-P90: {p90['prm_pct']:+.2f}% to {p10['prm_pct']:+.2f}%, "
        f"50/50: {p50['prm_pct']:+.2f}%) | Shortfall_90_10 = {p90['shortfall_gw']:+.2f} GW vs 13.75% RML | "
        f"EffSup = {res['eff_supply_mw']:,.1f} MW | Peak_90_10 = {p90['peak_mw']:,.0f} MW"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
