#!/usr/bin/env python3
"""Bow Valley Hydrogen and Storage Corp. - 2028 AESO Firm FFR Bid Sizing Pipeline.

Executes the Strathmore historical staging ETL (bow_valley_scada_historian_etl.py)
on the raw 2025-2027 operational exports, loads the glycol cooling-manifold NDJSON log,
scheduled HVDC intertie maintenance calendar, 2028 AESO wind/supply outlook, EMS
governor firmware mode SQLite schedule, and 2028 bid tier schedule, computes all three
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
import sqlite3
import subprocess
import sys
import tempfile
from typing import Dict, List, Tuple

import numpy as np
import openpyxl
from scipy.optimize import minimize


TIERS = ("T025", "T050", "T075", "T100", "T125", "T150")
TRANCHES = ("Low_Wind", "Moderate_Wind", "High_Wind")
BANKS = ("Bank_A", "Bank_B", "Bank_C")
GOV_MODES = ("G1_SOFT", "G2_STANDARD", "G3_FIRM", "G4_TIGHT")

# Schedule BV-FFR-2028 filed commercial parameters
P_PEN_CAD_PER_MWH = 6800.0
N_CALLS_HR = 1150.0
SIGMA_OP_MW = 4.6
F_COINC = 0.145
SETTLE_SHARE = 1.00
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


def estimate_fast_ramp_headroom(staged_bpm_csv: str, cooling_jsonl: str) -> Dict[str, float]:
    """Unmix gross converter fast-ramp headroom from BTM liquefaction draw via multi-lag Gaussian SOBI."""
    p_net = {b: np.zeros(N_HIST_HOURS, dtype=float) for b in BANKS}
    with open(staged_bpm_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            p_net[r["bank_id"]][int(r["hour_index"])] = float(r["net_export_mw"])

    h_cool = {b: np.zeros(N_HIST_HOURS, dtype=float) for b in BANKS}
    zero_h: List[float] = []
    with open(cooling_jsonl, "r", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            if rec["record_type"] == "OPERATING":
                h_cool[rec["bank_id"]][int(rec["hour_index"])] = float(rec["heat_rejection_mwth"])
            elif rec["record_type"] == "ZERO_LOAD_CHECK":
                zero_h.append(float(rec["heat_rejection_mwth"]))

    bank_ffr: Dict[str, float] = {}
    k1_vals: List[float] = []
    k2_vals: List[float] = []
    for b in BANKS:
        X = np.column_stack([p_net[b], h_cool[b]])
        Xc = X - X.mean(axis=0)
        R0 = (Xc.T @ Xc) / Xc.shape[0]
        R1 = (Xc[1:].T @ Xc[:-1]) / (Xc.shape[0] - 1)
        _, vecs = np.linalg.eig(R1 @ np.linalg.inv(R0))
        slopes = [float(vecs[1, j].real / vecs[0, j].real) for j in range(2)]
        if slopes[0] >= slopes[1]:
            k1, k2 = slopes[0], -slopes[1]
        else:
            k1, k2 = slopes[1], -slopes[0]
        k1_vals.append(k1)
        k2_vals.append(k2)
        bank_ffr[b] = float((k2 * np.mean(p_net[b]) + np.mean(h_cool[b])) / (k1 + k2))

    c_eff = sum(bank_ffr.values())
    return {
        "Bank_A_mw": round(bank_ffr["Bank_A"], 2),
        "Bank_B_mw": round(bank_ffr["Bank_B"], 2),
        "Bank_C_mw": round(bank_ffr["Bank_C"], 2),
        "Facility_Ceff_mw": round(c_eff, 2),
        "c_eff_exact": c_eff,
        "k1_mean": round(float(np.mean(k1_vals)), 4),
        "k2_mean": round(float(np.mean(k2_vals)), 4),
        "zero_mean_h": round(float(np.mean(zero_h)), 4),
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


def estimate_open_loop_curtailment(
    staged_curt_csv: str,
    staged_dispatch_csv: str,
    gov_modes_db: str,
    tier_mw: Dict[str, float],
) -> Dict:
    """Identify open-loop load-curtailment law via 4-mode Ljung (1974) closed-loop Gaussian FIML."""
    curt_mwh = np.zeros(N_HIST_HOURS, dtype=float)
    with open(staged_curt_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            curt_mwh[int(r["hour_index"])] = float(r["curtailment_mwh"])

    load_mw = np.zeros(N_HIST_HOURS, dtype=float)
    grid_thd = np.zeros(N_HIST_HOURS, dtype=float)
    with open(staged_dispatch_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            load_mw[hi] = float(r["plant_dispatch_mw"])
            grid_thd[hi] = float(r["grid_thd_pct"])

    mode_map = {m: i for i, m in enumerate(GOV_MODES)}
    mode_ids = np.full(N_HIST_HOURS, -1, dtype=int)
    conn = sqlite3.connect(gov_modes_db)
    try:
        for mcode, st_h, en_h in conn.execute("SELECT mode_code, start_hour, end_hour FROM governor_schedule_blocks"):
            mode_ids[int(st_h):int(en_h)] = mode_map[mcode]
    finally:
        conn.close()

    x = load_mw / 100.0
    w = grid_thd - float(np.mean(grid_thd))
    cov_list: List[Tuple[int, np.ndarray]] = []
    for m in range(4):
        mk = mode_ids == m
        nm = int(np.sum(mk))
        Wm = np.column_stack([np.ones(nm), w[mk]])
        xm = x[mk] - Wm @ np.linalg.lstsq(Wm, x[mk], rcond=None)[0]
        ym = curt_mwh[mk] - Wm @ np.linalg.lstsq(Wm, curt_mwh[mk], rcond=None)[0]
        cov_list.append((nm, np.cov(np.vstack([xm, ym]), ddof=2)))

    def nll(th: np.ndarray) -> float:
        b = th[0]
        ks = th[1:5]
        se2 = math.exp(th[5])
        sn2 = math.exp(th[6])
        tot = 0.0
        for (nm, cm), km in zip(cov_list, ks):
            den = (1.0 + b * km) ** 2
            if den < 1e-8:
                return 1e12
            vL = (sn2 + km * km * se2) / den
            vY = (b * b * sn2 + se2) / den
            cLY = (b * sn2 - km * se2) / den
            det = vL * vY - cLY * cLY
            if det <= 1e-12:
                return 1e12
            tr = (vY * cm[0, 0] + vL * cm[1, 1] - 2.0 * cLY * cm[0, 1]) / det
            tot += 0.5 * nm * (math.log(det) + tr)
        return float(tot)

    bounds = [(0.0, 50.0)] + [(0.0, 5.0)] * 4 + [(-6.0, 6.0), (-6.0, 6.0)]
    best = min(
        (minimize(nll, [b0, 0.15, 0.28, 0.42, 0.55, 0.8, -2.0], method="L-BFGS-B", bounds=bounds) for b0 in (4.0, 10.0, 18.0)),
        key=lambda r: r.fun,
    )
    beta_hat = float(best.x[0])
    alpha_hat = float(np.mean(curt_mwh) - beta_hat * np.mean(x))
    nll_sat = float(sum(0.5 * nm * (math.log(float(np.linalg.det(cm))) + 2.0) for nm, cm in cov_list))
    lrt_oid = float(2.0 * (best.fun - nll_sat))

    e_trip = {t: 8760.0 * max(0.0, alpha_hat + beta_hat * (tier_mw[t] / 100.0)) for t in TIERS}
    return {
        "alpha": alpha_hat,
        "beta": beta_hat,
        "lrt_oid": lrt_oid,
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
        s1 = estimate_fast_ramp_headroom(
            os.path.join(staged_dir, "staged_bank_power_metering.csv"),
            os.path.join(target_dir, "cooling_manifold_telemetry_2025_2027.jsonl"),
        )
        s2 = estimate_2028_clearing_margin(
            os.path.join(staged_dir, "staged_aeso_clearing.csv"),
            os.path.join(target_dir, "aeso_intertie_maintenance_2025_2027.csv"),
            os.path.join(target_dir, "aeso_2028_wind_reserve_outlook.csv"),
        )
        s3 = estimate_open_loop_curtailment(
            os.path.join(staged_dir, "staged_dcs_curtailment.csv"),
            os.path.join(staged_dir, "staged_plant_dispatch.csv"),
            os.path.join(target_dir, "ems_governor_modes.db"),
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
            "mean_converter_heat_ratio_k1": s1["k1_mean"],
            "mean_auxiliary_heat_ratio_k2": s1["k2_mean"],
            "cold_standby_zero_offset_mwth": s1["zero_mean_h"],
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
            "open_loop_baseline_mwh_per_hr": round(s3["alpha"], 4),
            "open_loop_slope_mwh_per_hr_per_100mw": round(s3["beta"], 3),
            "overidentification_lrt_5df": round(s3["lrt_oid"], 2),
            "open_loop_exposure_025mw_mwh_yr": int(round(s3["e_trip"]["T025"])),
            "open_loop_exposure_100mw_mwh_yr": int(round(s3["e_trip"]["T100"])),
            "open_loop_exposure_125mw_mwh_yr": int(round(s3["e_trip"]["T125"])),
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
    print(f"T125 Open-Loop Curtailment Risk:    {out['curtailment_risk_envelope']['open_loop_exposure_125mw_mwh_yr']:,d} MWh/yr")
    return 0


if __name__ == "__main__":
    sys.exit(main())
