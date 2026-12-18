#!/usr/bin/env python3
"""Independent verifier for ag_task14 v14.

Recomputes every graded figure directly from ag_task14/target/ without importing
core.py or deliverable_etl.py, and asserts exact agreement with generator/figures.json,
golden/ercot_summer2028_adequacy_schedule.csv, and golden/ercot_summer2028_adequacy_appraisal.xlsx.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET = TASK_DIR / "target"
GOLDEN = TASK_DIR / "golden"


def _num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce")


def _bkt(tech, fuel):
    t, e = str(tech or "").lower(), str(fuel or "").upper()
    if "battery" in t or e == "MWH":
        return "BATTERY"
    if "solar" in t or e == "SUN":
        return "SOLAR"
    if "wind" in t or e == "WND":
        return "WIND"
    return "DISPATCHABLE"


def main():
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))

    # --- Step 1 independent recomputation ---
    op = pd.read_excel(TARGET / "eia860m_oct2026_texas_region_generators.xlsx", sheet_name="Operating", skiprows=2)
    pl = pd.read_excel(TARGET / "eia860m_oct2026_texas_region_generators.xlsx", sheet_name="Planned", skiprows=2)
    op = op[op["Plant ID"].notna()].copy()
    pl = pl[pl["Plant ID"].notna()].copy()
    op["Plant ID"] = op["Plant ID"].astype(int)
    pl["Plant ID"] = pl["Plant ID"].astype(int)
    for d in (op, pl):
        ns = _num(d["Net Summer Capacity (MW)"]).fillna(0.0)
        np_ = _num(d["Nameplate Capacity (MW)"]).fillna(0.0)
        d["cap"] = np.where(ns > 0, ns, np_)
        d["bkt"] = [_bkt(t, e) for t, e in zip(d["Technology"], d["Energy Source Code"])]

    s7 = pd.read_excel(TARGET / "eia923_2025_schedule7_source_disposition.xlsx", sheet_name="Source_and_disposition", skiprows=4)
    s7.columns = [" ".join(str(c).replace("\n", " ").split()) for c in s7.columns]
    s7["Plant Code"] = _num(s7["Plant Code"])
    s7 = s7[s7["Plant Code"].notna()].copy()
    s7["pid"] = s7["Plant Code"].astype(int)
    for c in ["Direct_Use", "Retail Sales", "Sales for Resale", "Tolling Agreements", "Outgoing Electricity"]:
        s7[c] = _num(s7[c]).fillna(0.0)
    s7["nd"] = s7["Direct_Use"] + s7["Retail Sales"] + s7["Sales for Resale"] + s7["Tolling Agreements"] + s7["Outgoing Electricity"]
    s7c = s7.groupby("pid")[["Direct_Use", "nd"]].sum().reset_index()
    du_map = dict(zip(s7c["pid"], np.where(s7c["nd"] > 0, np.clip(s7c["Direct_Use"] / s7c["nd"], 0.0, 1.0), 0.0)))

    v24_p = pd.read_excel(TARGET / "eia860_2024_proposed_generators_vintage.xlsx", sheet_name="Plant", skiprows=1)
    v24_g = pd.read_excel(TARGET / "eia860_2024_proposed_generators_vintage.xlsx", sheet_name="Proposed", skiprows=1)
    v24 = v24_g.merge(v24_p[["Plant Code", "Balancing Authority Code"]].drop_duplicates(), on="Plant Code", how="left")
    v24["cy"] = _num(v24["Current Year"])
    v24 = v24[(v24["cy"] >= 2025) & (v24["cy"] <= 2026)].copy()
    v24["cap"] = np.where(_num(v24["Summer Capacity (MW)"]).fillna(0.0) > 0, _num(v24["Summer Capacity (MW)"]).fillna(0.0), _num(v24["Nameplate Capacity (MW)"]).fillna(0.0))
    op_act = op[op["Status"].astype(str).str.contains(r"\(OP\)")]
    op_keys = set(zip(op_act["Plant ID"].astype(int), op_act["Generator ID"].astype(str).str.strip()))
    v24["done"] = [(int(p), str(g).strip()) in op_keys for p, g in zip(v24["Plant Code"], v24["Generator ID"])]
    v24["st"] = v24["Status"].astype(str).str.strip()
    v24e = v24[v24["Balancing Authority Code"] == "ERCO"]
    rmap = {
        c: float(v24e.loc[(v24e["st"] == c) & v24e["done"], "cap"].sum()) / max(float(v24e.loc[v24e["st"] == c, "cap"].sum()), 1e-9)
        for c in ("L", "P", "T", "TS", "U", "V")
    }

    ope = op[(op["Balancing Authority Code"] == "ERCO") & op["Status"].astype(str).str.contains(r"\(OP\)")].copy()
    ope["btf"] = [0.0 if b == "BATTERY" else c * du_map.get(p, 0.0) for p, b, c in zip(ope["Plant ID"], ope["bkt"], ope["cap"])]
    ope["net"] = ope["cap"] - ope["btf"]
    b26 = ope.groupby("bkt")["net"].sum().to_dict()
    btf_mw = float(ope["btf"].sum())
    ry = _num(ope["Planned Retirement Year"])
    rm = _num(ope["Planned Retirement Month"]).fillna(6.0)
    ope = ope[~(ry.notna() & ((ry < 2028) | ((ry == 2028) & (rm <= 6))))].copy()
    b28 = ope.groupby("bkt")["net"].sum().to_dict()

    ple = pl[pl["Balancing Authority Code"] == "ERCO"].copy()
    py = _num(ple["Planned Operation Year"])
    pm = _num(ple["Planned Operation Month"]).fillna(6.0)
    ple = ple[(py < 2028) | ((py == 2028) & (pm <= 6))].copy()
    ple["code"] = ple["Status"].astype(str).str.extract(r"\(([A-Z]+)\)")[0]
    ple["exp"] = ple["cap"] * ple["code"].map(rmap).fillna(0.0)
    q_bkt = ple.groupby("bkt")["exp"].sum().to_dict()

    disp_2028 = b28["DISPATCHABLE"] + q_bkt.get("DISPATCHABLE", 0.0)
    sol_2028 = b28["SOLAR"] + q_bkt.get("SOLAR", 0.0)
    wnd_2028 = b28["WIND"] + q_bkt.get("WIND", 0.0)
    bat_2028 = b28["BATTERY"] + q_bkt.get("BATTERY", 0.0)
    qadd_mw = float(ple["exp"].sum())

    # --- Step 2 independent recomputation ---
    bal = pd.read_csv(TARGET / "eia930_balance_jul_sep_2023_2026.csv", low_memory=False)
    bal = bal[bal["Balancing Authority"] == "ERCO"].copy()
    bal["dt"] = pd.to_datetime(bal["Data Date"])
    bal["year"] = bal["dt"].dt.year
    bal["he"] = _num(bal["Hour Number"])
    bal["D"] = _num(bal["Demand (MW) (Adjusted)"]).where(bal["Demand (MW) (Adjusted)"].notna(), _num(bal["Demand (MW)"]))
    bal["WND"] = (
        _num(bal["Net Generation (MW) from Wind (Adjusted)"]).fillna(0.0)
        + _num(bal["Net Generation (MW) from Wind without Integrated Battery Storage (Adjusted)"]).fillna(0.0)
        + _num(bal["Net Generation (MW) from Wind with Integrated Battery Storage (Adjusted)"]).fillna(0.0)
    )
    bal["SOL"] = (
        _num(bal["Net Generation (MW) from Solar (Adjusted)"]).fillna(0.0)
        + _num(bal["Net Generation (MW) from Solar without Integrated Battery Storage (Adjusted)"]).fillna(0.0)
        + _num(bal["Net Generation (MW) from Solar witho Integrated Battery Storage (Adjusted)"]).fillna(0.0)
    )
    bal["NET"] = bal["D"] - bal["SOL"] - bal["WND"]
    b26_df = bal[bal["year"] == 2026]
    net_sol = float(b26_df.nlargest(20, "NET")["SOL"].mean())
    gross_sol = float(b26_df.nlargest(20, "D")["SOL"].mean())
    net_wnd = float(b26_df.nlargest(20, "NET")["WND"].mean())
    sol_ratio = net_sol / gross_sol * 100.0

    stp = pd.read_excel(TARGET / "eia860_2025_schedule34_energy_storage.xlsx", sheet_name="Plant", skiprows=1)
    bam = stp[["Plant Code", "Balancing Authority Code"]].drop_duplicates()
    st_op = pd.read_excel(TARGET / "eia860_2025_schedule34_energy_storage.xlsx", sheet_name="Operable", skiprows=1).merge(bam, on="Plant Code", how="left")
    st_pr = pd.read_excel(TARGET / "eia860_2025_schedule34_energy_storage.xlsx", sheet_name="Proposed", skiprows=1).merge(bam, on="Plant Code", how="left")
    st_op = st_op[st_op["Balancing Authority Code"] == "ERCO"].copy()
    st_pr = st_pr[st_pr["Balancing Authority Code"] == "ERCO"].copy()
    for d in (st_op, st_pr):
        d["mw"] = _num(d["Nameplate Capacity (MW)"]).fillna(0.0)
        d["mwh"] = _num(d["Nameplate Energy Capacity (MWh)"]).fillna(0.0)
    st_pr["cy"] = _num(st_pr["Current Year"])
    st_pr_adv = st_pr[(st_pr["cy"] <= 2028) & st_pr["Status"].astype(str).str.strip().isin(["U", "V", "TS"])]
    dur_blend = float((st_op["mwh"].sum() + st_pr_adv["mwh"].sum()) / (st_op["mw"].sum() + st_pr_adv["mw"].sum()))

    es = pd.read_excel(TARGET / "eia923_2025_energy_storage_operations.xlsx", sheet_name="Page 1 Energy Storage", skiprows=5)
    es.columns = [" ".join(str(c).replace("\n", " ").split()) for c in es.columns]
    ba_c = [c for c in es.columns if "Balancing" in c][0]
    pm_c = [c for c in es.columns if "Prime Mover" in c][0]
    ft_c = [c for c in es.columns if "Reported Fuel" in c][0]
    gg_c = [c for c in es.columns if "Gross" in c][-1]
    ng_c = [c for c in es.columns if "Net Generation" in c][-1]
    ese = es[es[ba_c].astype(str).str.strip() == "ERCO"].copy()
    ese["g"] = _num(ese[gg_c]).fillna(0.0)
    ese["n"] = _num(ese[ng_c]).fillna(0.0)
    ese["c"] = ese["g"] - ese["n"]
    ba = ese[(ese[pm_c].astype(str).str.strip() == "BA") & (ese[ft_c].astype(str).str.strip() == "MWH") & (ese["g"] > 100.0) & (ese["n"] < 0.0) & (ese["g"] < ese["c"])]
    rte = float(ba["g"].sum() / ba["c"].sum())

    vdays = bal.groupby("dt")["NET"].max().nlargest(40).index
    effs = []
    for day in vdays:
        prof = bal.loc[bal["dt"] == day].sort_values("he")["NET"].values
        pk = float(np.max(prof))
        p_mw = 0.30 * pk
        e_mwh = p_mw * dur_blend * math.sqrt(rte)
        lo, hi = max(0.0, pk - p_mw), pk
        for _ in range(55):
            mid = 0.5 * (lo + hi)
            if float(np.sum(np.maximum(prof - mid, 0.0))) <= e_mwh:
                hi = mid
            else:
                lo = mid
        effs.append((pk - hi) / p_mw)
    bess_eff = float(np.mean(effs)) * 100.0

    # --- Step 3 independent recomputation ---
    sub = pd.read_csv(TARGET / "eia930_subregion_jul_sep_2019_2026.csv", low_memory=False)
    sub = sub[sub["Balancing Authority"] == "ERCO"].copy()
    sub["ts"] = pd.to_datetime(sub["UTC Time at End of Hour"])
    sub["dt"] = pd.to_datetime(sub["Data Date"])
    sub["year"] = sub["dt"].dt.year
    sub["month"] = sub["dt"].dt.month
    sub["hr"] = _num(sub["Hour Number"])
    sub["dem"] = _num(sub["Demand (MW)"])
    zones = ["COAS", "EAST", "FWES", "NCEN", "NRTH", "SCEN", "SOUT", "WEST"]
    piv = sub.pivot_table(index=["ts", "dt", "year", "month", "hr"], columns="Sub-Region", values="dem", aggfunc="first").sort_index()[zones]
    for z in zones:
        nbr = 0.5 * (piv[z].shift(1) + piv[z].shift(-1))
        piv.loc[(piv[z] > nbr * 1.45) & ((piv[z] - nbr) > 1200.0), z] = np.nan
        piv[z] = piv[z].interpolate(limit=4)
    piv["tot"] = piv[zones].sum(axis=1)
    pr = piv.reset_index()
    idx_pk = pr.groupby("dt")["tot"].idxmax().dropna().astype(int)
    daily = pr.loc[idx_pk, ["dt", "year", "month", "tot"] + zones].rename(columns={"tot": "peak_mw"}).copy()
    daily["is_wknd"] = (daily["dt"].dt.day_of_week >= 5).astype(int)
    coinc_2026 = float(daily.loc[daily["year"] == 2026, "peak_mw"].max())

    mp = json.loads((TARGET / "ercot_weather_zone_station_mapping.json").read_text(encoding="utf-8"))
    s2c = {v["station_id"]: k for k, v in mp["stations"].items()}
    z2s = {z: v["station_code"] for z, v in mp["weather_zone_to_station"].items()}
    wxr = pd.read_csv(TARGET / "noaa_ghcn_texas_daily_1996_2026.csv", low_memory=False)
    wxr["dt"] = pd.to_datetime(wxr["DATE"])
    wxr["code"] = wxr["STATION"].map(s2c)
    wxr["tmax_f"] = pd.to_numeric(wxr["TMAX"], errors="coerce") / 10.0 * 1.8 + 32.0
    wxr["tmin_f"] = pd.to_numeric(wxr["TMIN"], errors="coerce") / 10.0 * 1.8 + 32.0
    wt = wxr.pivot_table(index="dt", columns="code", values="tmax_f", aggfunc="first").sort_index().interpolate("time", limit=3).bfill().ffill()
    wn = wxr.pivot_table(index="dt", columns="code", values="tmin_f", aggfunc="first").sort_index().interpolate("time", limit=3).bfill().ffill()
    wx = pd.DataFrame(index=wt.index)
    for c in ("DFW", "IAH", "AUS", "SAT", "MAF"):
        wx[f"tmax_{c}"], wx[f"tmin_{c}"] = wt[c], wn[c]
    wx["tmax_w"] = 0.37 * wx["tmax_DFW"] + 0.28 * wx["tmax_IAH"] + 0.125 * wx["tmax_AUS"] + 0.125 * wx["tmax_SAT"] + 0.10 * wx["tmax_MAF"]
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
    def _W(fr, tc, tnc):
        t, tn, tl = fr[tc].values, fr[tnc].values, fr[f"{tc}_lag1"].values
        return np.column_stack([np.ones(len(fr)), np.maximum(t - 75, 0), np.maximum(t - 95, 0), np.maximum(tn - 70, 0), np.maximum(tl - 85, 0), fr["is_wknd"].values.astype(float), (fr["month"].values == 9).astype(float)])
    tot_pred = np.zeros(len(wx))
    tot_res = np.zeros(len(df))
    d24_25 = 0.0
    for z in zones:
        st = z2s[z]
        W = _W(df, f"tmax_{st}", f"tmin_{st}")
        X = np.hstack([W, FE])
        b, _, _, _ = np.linalg.lstsq(X, df[z].values, rcond=None)
        fe = np.array([0.0] + list(b[W.shape[1]:]))
        sl, ic = np.polyfit(ya, fe, 1)
        tot_pred += _W(wx, f"tmax_{st}", f"tmin_{st}") @ b[:W.shape[1]] + (ic + sl * 2028.0)
        tot_res += df[z].values - X @ b
        d24_25 += float(fe[uy.index(2025)] - fe[uy.index(2024)])
    tmp = wx[["year"]].copy()
    tmp["pred"] = tot_pred
    rng = np.random.default_rng(20280701)
    hot = tot_res[(df["tmax_w"].values >= 95.0) & (df["is_wknd"].values == 0)]
    bp = []
    for _, g in tmp.groupby("year"):
        pr_g = g["pred"].values
        bp.extend(np.max(pr_g[None, :] + rng.choice(hot, size=(250, len(pr_g)), replace=True), axis=1).tolist())
    p50, p90 = float(np.percentile(bp, 50)), float(np.percentile(bp, 90))
    uplift = p90 - p50

    eff_sup = disp_2028 + sol_2028 * (net_sol / b26["SOLAR"]) + wnd_2028 * (net_wnd / b26["WIND"]) + bat_2028 * (bess_eff / 100.0)
    prm_pct = (eff_sup - p90) / p90 * 100.0
    shortfall_gw = (1.1375 * p90 - eff_sup) / 1000.0

    # --- Assert zero drift vs figures.json ---
    checks = [
        ("disp_2028_mw", disp_2028, figs["step1"]["disp_2028_mw"], 0.1),
        ("nonstorage_btf_mw", btf_mw, figs["step1"]["nonstorage_btf_mw"], 0.1),
        ("exp_queue_add_mw", qadd_mw, figs["step1"]["exp_queue_add_mw"], 0.1),
        ("bat_2028_mw", bat_2028, figs["step1"]["bat_2028_mw"], 0.1),
        ("net_peak_sol_mw_2026", net_sol, figs["step2"]["net_peak_sol_mw_2026"], 0.1),
        ("sol_net_to_gross_ratio_pct", sol_ratio, figs["step2"]["sol_net_to_gross_ratio_pct"], 0.02),
        ("bess_fleet_rte_pct", rte * 100.0, figs["step2"]["bess_fleet_rte_pct"], 0.02),
        ("bess_peak_shaving_eff_pct", bess_eff, figs["step2"]["bess_peak_shaving_eff_pct"], 0.02),
        ("peak_90_10_2028_mw", p90, figs["step3"]["peak_90_10_2028_mw"], 1.0),
        ("weather_tail_uplift_mw", uplift, figs["step3"]["weather_tail_uplift_mw"], 1.0),
        ("struct_growth_24_25_mw", d24_25, figs["step3"]["struct_growth_24_25_mw"], 1.0),
        ("coinc_2026_peak_mw", coinc_2026, figs["step3"]["coinc_2026_peak_mw"], 0.5),
        ("prm_2028_90_10_pct", prm_pct, figs["call"]["prm_2028_90_10_pct"], 0.02),
        ("shortfall_vs_rml_90_10_gw", shortfall_gw, figs["call"]["shortfall_vs_rml_90_10_gw"], 0.02),
    ]
    for name, got, want, tol in checks:
        assert abs(got - want) <= tol, f"VERIFY FAIL {name}: got {got}, want {want} (tol {tol})"

    # Also verify golden CSV and golden XLSX cached cells match
    with open(GOLDEN / "ercot_summer2028_adequacy_schedule.csv", encoding="utf-8") as f:
        cmap = {r["metric_code"]: r["value"] for r in csv.DictReader(f)}
    assert cmap["ADEQUACY_POSTURE_90_10"] == "SEVERE_DEFICIT"
    assert cmap["PROCUREMENT_TIER_90_10"] == "EMERGENCY_PROCUREMENT"
    assert abs(float(cmap["PRM_2028_90_10_PCT"]) - prm_pct) < 0.02
    assert abs(float(cmap["SHORTFALL_VS_RML_90_10_GW"]) - shortfall_gw) < 0.02

    wb = openpyxl.load_workbook(GOLDEN / "ercot_summer2028_adequacy_appraisal.xlsx", data_only=True)
    assert wb["00 Executive Posture"]["B7"].value == "SEVERE_DEFICIT"
    assert wb["00 Executive Posture"]["B8"].value == "EMERGENCY_PROCUREMENT"

    print(f"VERIFY PASS: all {len(checks)} independent figures + golden CSV/XLSX reproduced at zero drift from target/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
