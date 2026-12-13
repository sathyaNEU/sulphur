#!/usr/bin/env python3
"""Bow Valley Hydrogen & Storage Corp. - 2028 AESO Firm FFR Bid Sizing Pipeline.

Executes the Strathmore historical staging ETL (bow_valley_scada_historian_etl.py)
on the raw 2025-2027 operational exports, loads the clean 2028 AESO outlook and plant
dispatch operating envelope, computes all three independent physical/commercial inputs,
evaluates the Schedule BV-FFR-2028 Newsvendor valuation curve across all six discrete
MW bid blocks, and writes bow_valley_2028_ffr_bid.json.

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

# Schedule BV-FFR-2028 filed commercial parameters
P_PEN_CAD_PER_MWH = 5200.0
N_CALLS_HR = 340.0
SIGMA_OP_MW = 5.5
F_COINC = 0.145
SETTLE_SHARE = 0.50
CROSSING_RM_MW = 450.0
PURGE_PRESSURE_BAR = 1.80
N_MOD_PER_BANK = 8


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
    """Invert HMI-anchored Bank A/B commissioning via Bank C PMU-audit forward EIV slope."""
    rows = []
    with open(staged_comm_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            pmu = None if r["pmu_audit_mw"] == "" else float(r["pmu_audit_mw"])
            rows.append((r["bank_id"], r["module_id"], float(r["nominal_mw"]), float(r["verified_mw"]), pmu))

    mod_pilot: Dict[str, List[Tuple[float, float]]] = {}
    for bank, mod, nom, ver, pmu in rows:
        if bank == "Bank_C" and pmu is not None:
            mod_pilot.setdefault(mod, []).append((ver - nom, pmu - nom))

    mod_dv = np.array([np.mean([x[0] for x in v]) for v in mod_pilot.values()])
    mod_db = np.array([np.mean([x[1] for x in v]) for v in mod_pilot.values()])
    k_hat = float(np.dot(mod_db, mod_dv) / np.dot(mod_db, mod_db))

    nom_per_mod = rows[0][2]
    bank_nom = N_MOD_PER_BANK * nom_per_mod
    dv_a = float(np.mean([ver - nom for bank, _, nom, ver, _ in rows if bank == "Bank_A"]))
    dv_b = float(np.mean([ver - nom for bank, _, nom, ver, _ in rows if bank == "Bank_B"]))
    db_c = float(np.mean([pmu - nom for bank, _, nom, _, pmu in rows if bank == "Bank_C" and pmu is not None]))

    bank_a = bank_nom + N_MOD_PER_BANK * (dv_a / k_hat)
    bank_b = bank_nom + N_MOD_PER_BANK * (dv_b / k_hat)
    bank_c = bank_nom + N_MOD_PER_BANK * db_c
    return {
        "Bank_A_mw": round(bank_a, 2),
        "Bank_B_mw": round(bank_b, 2),
        "Bank_C_mw": round(bank_c, 2),
        "Facility_Ceff_mw": round(bank_a + bank_b + bank_c, 2),
        "c_eff_exact": bank_a + bank_b + bank_c,
        "k_hat": round(k_hat, 3),
    }


def estimate_2028_clearing_margin(staged_aeso_csv: str, outlook_2028_csv: str) -> Dict[str, float]:
    """Fit additive CAD/MWh scarcity crossing model below 450 MW and integrate over 2028 outlook."""
    hist = {tr: {"base": [], "rm": [], "sp": []} for tr in TRANCHES}
    with open(staged_aeso_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            tr = r["wind_tranche"]
            hist[tr]["base"].append(float(r["base_pool_cad_mwh"]))
            hist[tr]["rm"].append(float(r["reserve_margin_mw"]))
            hist[tr]["sp"].append(float(r["ffr_spread_cad_mwh"]))

    plan = {tr: {"base": [], "rm": []} for tr in TRANCHES}
    with open(outlook_2028_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            tr = r["wind_tranche"]
            plan[tr]["base"].append(float(r["base_pool_cad_mwh"]))
            plan[tr]["rm"].append(float(r["reserve_margin_mw"]))

    all_base = np.concatenate([np.array(hist[tr]["base"]) for tr in TRANCHES])
    all_rm = np.concatenate([np.array(hist[tr]["rm"]) for tr in TRANCHES])
    all_sp = np.concatenate([np.array(hist[tr]["sp"]) for tr in TRANCHES])
    all_cross = (all_rm < CROSSING_RM_MW).astype(float)
    all_below = np.maximum(0.0, CROSSING_RM_MW - all_rm)
    dummies = np.column_stack([
        np.concatenate([np.ones(len(hist[t]["base"])) if t == tr else np.zeros(len(hist[t]["base"])) for t in TRANCHES])
        for tr in TRANCHES
    ])
    X = np.column_stack([dummies, all_base, all_cross, all_below])
    beta = np.linalg.lstsq(X, all_sp, rcond=None)[0]

    tr_means = {}
    total_spread_hrs = 0.0
    for idx, tr in enumerate(TRANCHES):
        b28 = np.array(plan[tr]["base"])
        rm28 = np.array(plan[tr]["rm"])
        pred = beta[idx] + beta[3] * b28 + beta[4] * (rm28 < CROSSING_RM_MW).astype(float) + beta[5] * np.maximum(0.0, CROSSING_RM_MW - rm28)
        tr_means[tr] = float(np.mean(pred))
        total_spread_hrs += float(np.sum(pred))

    r_net = SETTLE_SHARE * total_spread_hrs / 1000.0
    return {
        "Low_Wind_cad_mwh": round(tr_means["Low_Wind"], 1),
        "Moderate_Wind_cad_mwh": round(tr_means["Moderate_Wind"], 1),
        "High_Wind_cad_mwh": round(tr_means["High_Wind"], 1),
        "R_net_cad_k_mw_yr": round(r_net, 1),
        "r_net_exact": r_net,
        "jump_cad_mwh": round(float(beta[4]), 2),
        "below_slope_cad_per_mw": round(float(beta[5]), 3),
    }


def estimate_curtailment_risk(staged_trips_csv: str, staged_hist_csv: str, w_high_p: Dict[str, float]) -> Dict[str, float]:
    """Isolate normal-pressure forced trips (<1.80 bar) and incremental high-pressure trips (>=1.80 bar)."""
    diff_p_by_hr: Dict[int, float] = {}
    with open(staged_hist_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            diff_p_by_hr[int(r["hour_index"])] = float(r["stack_diff_pressure_bar"])

    n_safe = sum(1 for p in diff_p_by_hr.values() if p < PURGE_PRESSURE_BAR)
    n_high = sum(1 for p in diff_p_by_hr.values() if p >= PURGE_PRESSURE_BAR)

    safe_sevs: List[float] = []
    high_sevs: List[float] = []
    with open(staged_trips_csv, "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            p = diff_p_by_hr[int(r["hour_index"])]
            sev = float(r["curtailment_mwh"])
            if p < PURGE_PRESSURE_BAR:
                safe_sevs.append(sev)
            else:
                high_sevs.append(sev)

    lam_g = 1000.0 * len(safe_sevs) / n_safe
    d_g = float(np.mean(safe_sevs))
    lam_high_tot = 1000.0 * len(high_sevs) / n_high
    lam_p = max(0.0, lam_high_tot - lam_g)
    mwh_1k_safe = 1000.0 * sum(safe_sevs) / n_safe
    mwh_1k_high = 1000.0 * sum(high_sevs) / n_high
    d_p = (mwh_1k_high - mwh_1k_safe) / max(lam_p, 1e-6)
    e_trip_120 = 8.760 * (lam_g * d_g + w_high_p["T120"] * lam_p * d_p)
    return {
        "lam_g": lam_g,
        "d_g": d_g,
        "lam_p": lam_p,
        "d_p": d_p,
        "e_trip_120": e_trip_120,
    }


def load_dispatch_envelope(xlsx_path: str) -> Tuple[Dict[str, float], Dict[str, float]]:
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws = wb["Dispatch_Envelope_2028"]
    tier_mw: Dict[str, float] = {}
    w_high_p: Dict[str, float] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] in TIERS:
            tier_mw[row[0]] = float(row[1])
            w_high_p[row[0]] = float(row[2])
    return tier_mw, w_high_p


def run_pipeline(target_dir: str, output_json: str | None = None) -> Dict:
    target_dir = os.path.abspath(target_dir)
    tier_mw, w_high_p = load_dispatch_envelope(os.path.join(target_dir, "plant_dispatch_envelope_2028.xlsx"))

    with tempfile.TemporaryDirectory() as staged_dir:
        run_staging_etl(target_dir, staged_dir)
        s1 = estimate_fast_ramp_headroom(os.path.join(staged_dir, "staged_commissioning_tests.csv"))
        s2 = estimate_2028_clearing_margin(
            os.path.join(staged_dir, "staged_aeso_clearing.csv"),
            os.path.join(target_dir, "aeso_2028_wind_reserve_outlook.csv"),
        )
        s3 = estimate_curtailment_risk(
            os.path.join(staged_dir, "staged_dcs_trips.csv"),
            os.path.join(staged_dir, "staged_historian_pressure.csv"),
            w_high_p,
        )

    tier_curve = {}
    for t in TIERS:
        k = tier_mw[t]
        gross_m = k * s2["r_net_exact"] / 1000.0
        short_mw = expected_cap_shortfall_mw(k, s1["c_eff_exact"])
        short_mwh = N_CALLS_HR * short_mw
        trip_mwh = 8.760 * (s3["lam_g"] * s3["d_g"] + w_high_p[t] * s3["lam_p"] * s3["d_p"])
        short_pen_m = (P_PEN_CAD_PER_MWH / 1e6) * short_mwh
        trip_pen_m = (P_PEN_CAD_PER_MWH / 1e6) * F_COINC * trip_mwh
        net_m = gross_m - short_pen_m - trip_pen_m
        tier_curve[t] = {
            "commitment_mw": k,
            "w_high_p": w_high_p[t],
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
            "Low_Wind_cad_mwh": s2["Low_Wind_cad_mwh"],
            "Moderate_Wind_cad_mwh": s2["Moderate_Wind_cad_mwh"],
            "High_Wind_cad_mwh": s2["High_Wind_cad_mwh"],
            "R_net_cad_k_mw_yr": s2["R_net_cad_k_mw_yr"],
            "additive_crossing_jump_cad_mwh": s2["jump_cad_mwh"],
            "additive_below_slope_cad_per_mw": s2["below_slope_cad_per_mw"],
        },
        "curtailment_risk_envelope": {
            "baseline_normal_pressure_rate_per_1000hr": round(s3["lam_g"], 2),
            "baseline_normal_pressure_severity_mwh": round(s3["d_g"], 2),
            "incremental_high_pressure_rate_per_1000hr": round(s3["lam_p"], 2),
            "incremental_high_pressure_severity_mwh": round(s3["d_p"], 2),
            "standby_exposure_120mw_mwh_yr": int(round(s3["e_trip_120"])),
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
    print(f"120 MW Standby Curtailment Risk:    {out['curtailment_risk_envelope']['standby_exposure_120mw_mwh_yr']:,d} MWh/yr")
    return 0


if __name__ == "__main__":
    sys.exit(main())
