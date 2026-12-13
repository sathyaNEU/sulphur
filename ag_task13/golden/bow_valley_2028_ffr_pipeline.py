#!/usr/bin/env python3
"""Bow Valley Hydrogen and Storage Corp. - 2028 AESO Firm FFR Bid Sizing Pipeline.

Executes the Strathmore historical staging ETL (bow_valley_scada_historian_etl.py)
on the raw 2025-2027 operational exports, loads the scheduled HVDC intertie maintenance
calendar, 2028 AESO wind/supply outlook, and 2028 bid tier schedule, computes all three
independent physical and commercial inputs, evaluates the Schedule BV-FFR-2028 Newsvendor
valuation curve across all six discrete MW bid blocks, and writes bow_valley_2028_ffr_bid.json.

Usage:
    python3 bow_valley_2028_ffr_pipeline.py --target-dir ./target --output-json bow_valley_2028_ffr_bid.json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from typing import Dict, List, Tuple

import numpy as np
import openpyxl


TIERS = ("T040", "T060", "T080", "T100", "T120", "T140")
TRANCHES = ("Low_Wind", "Moderate_Wind", "High_Wind")
BANKS = ("Bank_A", "Bank_B", "Bank_C")

# Schedule BV-FFR-2028 filed commercial parameters
P_PEN_CAD_PER_MWH = 6800.0
N_CALLS_HR = 1150.0
SIGMA_OP_MW = 4.6
F_COINC = 0.145
SETTLE_SHARE = 1.00
N_MOD_PER_BANK = 8
N_HIST_HOURS = 26280


def expected_cap_shortfall_mw(k_mw: float, c_eff_mw: float, sigma_op: float = SIGMA_OP_MW) -> float:
    """Closed-form E[max(0, K - C_eff + eta)] for eta ~ N(0, sigma_op^2)."""
    z = (k_mw - c_eff_mw) / sigma_op
    phi = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
    Phi = 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
    return sigma_op * (phi + z * Phi)


def run_staging_etl(target_dir: str, staged_dir: str) -> Dict:
    etl_script = os.path.join(target_dir, "bow_valley_scada_historian_etl.py")
    cmd = [
        sys.executable,
        etl_script,
        "--input-dir",
        target_dir,
        "--output-dir",
        staged_dir,
        "--verify-staging",
        "--checksum-manifest",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Staging ETL exited {res.returncode}:\n{res.stdout}\n{res.stderr}")
    with open(os.path.join(staged_dir, "staging_pipeline_health.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def estimate_fast_ramp_headroom(staged_comm_csv: str) -> Dict[str, float]:
    """Invert HMI-anchored repowered Bank A/B commissioning via Bank C PMU forward EIV slope."""
    rows = []
    with open(staged_comm_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            pmu = None if r["pmu_audit_mw"] == "" else float(r["pmu_audit_mw"])
            rows.append((r["bank_id"], r["module_id"], float(r["nominal_mw"]), float(r["verified_mw"]), pmu))

    mod_pilot: Dict[str, List[Tuple[float, float]]] = {}
    bank_mod_dv: Dict[str, Dict[str, List[float]]] = {b: {} for b in BANKS}
    bank_mod_pmu: Dict[str, Dict[str, List[float]]] = {b: {} for b in BANKS}
    for bank, mod, nom, ver, pmu in rows:
        bank_mod_dv[bank].setdefault(mod, []).append(ver - nom)
        if pmu is not None:
            bank_mod_pmu[bank].setdefault(mod, []).append(pmu)
            if bank == "Bank_C":
                mod_pilot.setdefault(mod, []).append((ver - nom, pmu - nom))

    mod_dv = np.array([np.mean([x[0] for x in v]) for v in mod_pilot.values()])
    mod_db = np.array([np.mean([x[1] for x in v]) for v in mod_pilot.values()])
    k_hat = float(np.dot(mod_db, mod_dv) / np.dot(mod_db, mod_db))

    nom_per_mod = rows[0][2]
    bank_a = float(sum(nom_per_mod + float(np.mean(v)) / k_hat for v in bank_mod_dv["Bank_A"].values()))
    bank_b = float(sum(nom_per_mod + float(np.mean(v)) / k_hat for v in bank_mod_dv["Bank_B"].values()))
    bank_c = float(sum(float(np.mean(v)) for v in bank_mod_pmu["Bank_C"].values()))
    return {
        "Bank_A_mw": round(bank_a, 2),
        "Bank_B_mw": round(bank_b, 2),
        "Bank_C_mw": round(bank_c, 2),
        "Facility_Ceff_mw": round(bank_a + bank_b + bank_c, 2),
        "c_eff_exact": bank_a + bank_b + bank_c,
        "k_hat": round(k_hat, 4),
    }


def _exog_design(tr_ids: np.ndarray, load_z: np.ndarray) -> np.ndarray:
    cols = []
    for ti in range(3):
        m = (tr_ids == ti).astype(float)
        cols.append(m)
        cols.append(m * load_z)
    return np.column_stack(cols)


def estimate_2028_clearing_margin(
    staged_aeso_csv: str,
    intertie_maint_csv: str,
    outlook_2028_csv: str,
) -> Dict[str, float]:
    """Estimate structural AESO supply slope via 2SLS on scheduled HVDC intertie derates and score 2028."""
    tr_map = {t: i for i, t in enumerate(TRANCHES)}
    tr_h = np.zeros(N_HIST_HOURS, dtype=int)
    lz_h = np.zeros(N_HIST_HOURS, dtype=float)
    sc_h = np.zeros(N_HIST_HOURS, dtype=float)
    pf_h = np.zeros(N_HIST_HOURS, dtype=float)
    with open(staged_aeso_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            tr_h[hi] = tr_map[r["wind_tranche"]]
            lz_h[hi] = float(r["load_index_z"])
            sc_h[hi] = float(r["competing_ffr_supply_mw"])
            pf_h[hi] = float(r["ffr_clearing_cad_mwh"])

    z_tot = np.zeros(N_HIST_HOURS, dtype=float)
    with open(intertie_maint_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            z_tot[int(r["start_hour_idx"]):int(r["end_hour_idx"])] += float(r["planned_derate_mw"])

    tr_28 = np.zeros(8760, dtype=int)
    lz_28 = np.zeros(8760, dtype=float)
    sc_28 = np.zeros(8760, dtype=float)
    with open(outlook_2028_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["contract_hour_idx"])
            tr_28[hi] = tr_map[r["wind_tranche"]]
            lz_28[hi] = float(r["load_index_z"])
            sc_28[hi] = float(r["projected_competing_ffr_supply_mw"])

    W_h = _exog_design(tr_h, lz_h)
    W_28 = _exog_design(tr_28, lz_28)

    X1 = np.column_stack([W_h, z_tot])
    b1 = np.linalg.lstsq(X1, sc_h, rcond=None)[0]
    s_hat = X1 @ b1
    r1_full = sc_h - s_hat
    b1_red = np.linalg.lstsq(W_h, sc_h, rcond=None)[0]
    r1_red = sc_h - W_h @ b1_red
    fs_f = float((np.dot(r1_red, r1_red) - np.dot(r1_full, r1_full)) / (np.dot(r1_full, r1_full) / (N_HIST_HOURS - X1.shape[1])))

    X2 = np.column_stack([s_hat, W_h])
    b2 = np.linalg.lstsq(X2, pf_h, rcond=None)[0]
    beta_iv, gamma_iv = float(b2[0]), b2[1:]

    X_cf = np.column_stack([sc_h, W_h, r1_full])
    b_cf = np.linalg.lstsq(X_cf, pf_h, rcond=None)[0]
    res_cf = pf_h - X_cf @ b_cf
    s2_cf = float(np.dot(res_cf, res_cf) / (N_HIST_HOURS - X_cf.shape[1]))
    cov_cf = s2_cf * np.linalg.inv(X_cf.T @ X_cf)
    wh_t = float(b_cf[-1] / math.sqrt(max(cov_cf[-1, -1], 1e-12)))

    pred_28 = np.clip(beta_iv * sc_28 + W_28 @ gamma_iv, 4.0, 520.0)
    tr_means = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
    r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
    return {
        "Low_Wind_cad_mwh": round(tr_means["Low_Wind"], 1),
        "Moderate_Wind_cad_mwh": round(tr_means["Moderate_Wind"], 1),
        "High_Wind_cad_mwh": round(tr_means["High_Wind"], 1),
        "R_net_cad_k_mw_yr": round(r_net, 1),
        "r_net_exact": r_net,
        "beta_iv": round(beta_iv, 4),
        "beta_iv_abs": round(abs(beta_iv), 4),
        "fs_f": round(fs_f, 1),
        "wh_t": round(wh_t, 1),
    }


def estimate_curtailment_risk(
    staged_trips_csv: str,
    staged_dispatch_csv: str,
    tier_mw: Dict[str, float],
) -> Dict:
    """Fit bilinear shared-bus 3-bank trip rate model and score simultaneous equal-bank dispatch."""
    bank_map = {b: i for i, b in enumerate(BANKS)}
    loads = np.zeros((N_HIST_HOURS, 3), dtype=float)
    with open(staged_dispatch_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            loads[int(r["hour_index"]), bank_map[r["bank_id"]]] = float(r["bank_load_mw"])

    trips_mat = np.zeros((N_HIST_HOURS, 3), dtype=int)
    sevs: List[float] = []
    with open(staged_trips_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            trips_mat[int(r["hour_index"]), bank_map[r["bank_id"]]] += 1
            sevs.append(float(r["curtailment_mwh"]))

    d_mwh = float(np.mean(sevs))
    l_other = np.sum(loads, axis=1, keepdims=True) - loads
    li_flat = loads.reshape(-1)
    lo_flat = l_other.reshape(-1)
    y_rate_1k = trips_mat.reshape(-1).astype(float) * 1000.0

    X_j = np.column_stack([np.ones_like(li_flat), li_flat, li_flat * lo_flat])
    b_j = np.linalg.lstsq(X_j, y_rate_1k, rcond=None)[0]
    lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])

    e_trip = {}
    for t in TIERS:
        k = tier_mw[t]
        li = k / 3.0
        lo = 2.0 * k / 3.0
        rate_1k = max(0.0, lam0 + b_own * li + b_cross * li * lo)
        e_trip[t] = 3.0 * 8.760 * rate_1k * d_mwh

    return {
        "lam0": lam0,
        "b_own": b_own,
        "b_cross": b_cross,
        "b_cross_1e6": b_cross * 1000.0,
        "d_mwh": d_mwh,
        "e_trip": e_trip,
    }


def load_bid_tier_schedule(xlsx_path: str) -> Dict[str, float]:
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws = wb["Bid_Tier_Schedule_2028"]
    tier_mw: Dict[str, float] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] in TIERS:
            tier_mw[row[0]] = float(row[1])
    return tier_mw


def run_pipeline(target_dir: str, output_json: str | None = None) -> Dict:
    target_dir = os.path.abspath(target_dir)
    tier_mw = load_bid_tier_schedule(os.path.join(target_dir, "plant_dispatch_envelope_2028.xlsx"))

    with tempfile.TemporaryDirectory() as staged_dir:
        run_staging_etl(target_dir, staged_dir)
        s1 = estimate_fast_ramp_headroom(os.path.join(staged_dir, "staged_commissioning_tests.csv"))
        s2 = estimate_2028_clearing_margin(
            os.path.join(staged_dir, "staged_aeso_clearing.csv"),
            os.path.join(target_dir, "aeso_intertie_maintenance_2025_2027.csv"),
            os.path.join(target_dir, "aeso_2028_wind_reserve_outlook.csv"),
        )
        s3 = estimate_curtailment_risk(
            os.path.join(staged_dir, "staged_dcs_trips.csv"),
            os.path.join(staged_dir, "staged_bank_dispatch.csv"),
            tier_mw,
        )

    tier_curve = {}
    for t in TIERS:
        k = tier_mw[t]
        gross_m = k * s2["r_net_exact"] / 1000.0
        short_mw = expected_cap_shortfall_mw(k, s1["c_eff_exact"])
        short_mwh = N_CALLS_HR * short_mw
        trip_mwh = s3["e_trip"][t]
        short_pen_m = (P_PEN_CAD_PER_MWH / 1e6) * short_mwh
        trip_pen_m = (P_PEN_CAD_PER_MWH / 1e6) * F_COINC * trip_mwh
        net_m = gross_m - short_pen_m - trip_pen_m
        tier_curve[t] = {
            "commitment_mw": k,
            "per_bank_dispatch_mw": round(k / 3.0, 4),
            "gross_revenue_cad_m": round(gross_m, 4),
            "expected_shortfall_mw": round(short_mw, 4),
            "expected_shortfall_mwh": round(short_mwh, 2),
            "expected_trip_curtailment_mwh": round(trip_mwh, 2),
            "shortfall_penalty_cad_m": round(short_pen_m, 4),
            "trip_penalty_cad_m": round(trip_pen_m, 4),
            "total_penalty_cad_m": round(short_pen_m + trip_pen_m, 4),
            "net_value_cad_m": round(net_m, 4),
        }

    best_tier = max(TIERS, key=lambda t: tier_curve[t]["net_value_cad_m"])
    result = {
        "recommended_tier": best_tier,
        "recommended_commitment_mw": int(tier_mw[best_tier]),
        "rejected_tiers": [t for t in TIERS if t != best_tier],
        "expected_net_annual_value_cad_m": round(tier_curve[best_tier]["net_value_cad_m"], 2),
        "fast_ramp_headroom_mw": {
            "Bank_A_mw": s1["Bank_A_mw"],
            "Bank_B_mw": s1["Bank_B_mw"],
            "Bank_C_mw": s1["Bank_C_mw"],
            "Facility_Ceff_mw": s1["Facility_Ceff_mw"],
            "structural_forward_slope_k": s1["k_hat"],
        },
        "clearing_margin_2028": {
            "structural_supply_slope_cad_mwh_per_mw": s2["beta_iv"],
            "structural_supply_slope_abs": s2["beta_iv_abs"],
            "first_stage_f_stat": s2["fs_f"],
            "wu_hausman_t_stat": s2["wh_t"],
            "Low_Wind_cad_mwh": s2["Low_Wind_cad_mwh"],
            "Moderate_Wind_cad_mwh": s2["Moderate_Wind_cad_mwh"],
            "High_Wind_cad_mwh": s2["High_Wind_cad_mwh"],
            "R_net_cad_k_mw_yr": s2["R_net_cad_k_mw_yr"],
        },
        "curtailment_risk_envelope": {
            "baseline_rate_per_1000_bank_hr": round(s3["lam0"], 4),
            "own_load_slope_per_1000_bank_hr_mw": round(s3["b_own"], 4),
            "cross_bank_coupling_per_1e6_mw2_bank_hr": round(s3["b_cross_1e6"], 2),
            "mean_severity_mwh_per_trip": round(s3["d_mwh"], 2),
            "simultaneous_exposure_080mw_mwh_yr": int(round(s3["e_trip"]["T080"])),
            "simultaneous_exposure_100mw_mwh_yr": int(round(s3["e_trip"]["T100"])),
            "simultaneous_exposure_120mw_mwh_yr": int(round(s3["e_trip"]["T120"])),
        },
        "tier_valuation_curve": tier_curve,
    }

    if output_json:
        with open(output_json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(result, fh, indent=2)
            fh.write("\n")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce Bow Valley 2028 AESO Firm FFR bid tier sizing.")
    parser.add_argument("--target-dir", default=".", help="Directory containing the raw Bow Valley input pack.")
    parser.add_argument("--output-json", default=None, help="Optional destination path for bow_valley_2028_ffr_bid.json.")
    args = parser.parse_args()

    out = run_pipeline(args.target_dir, args.output_json)
    print(f"Recommended 2028 AESO Firm FFR Tier: {out['recommended_tier']} ({out['recommended_commitment_mw']} MW)")
    print(f"Expected Net Annual Contract Value: CAD {out['expected_net_annual_value_cad_m']:.2f}M")
    print(f"Facility Effective Ramp Headroom:   {out['fast_ramp_headroom_mw']['Facility_Ceff_mw']:.2f} MW")
    print(f"Projected 2028 Annual Net Margin:   {out['clearing_margin_2028']['R_net_cad_k_mw_yr']:.1f} CAD k/MW-yr")
    print(f"T120 Simultaneous Curtailment Risk: {out['curtailment_risk_envelope']['simultaneous_exposure_120mw_mwh_yr']:,d} MWh/yr")
    return 0


if __name__ == "__main__":
    sys.exit(main())
