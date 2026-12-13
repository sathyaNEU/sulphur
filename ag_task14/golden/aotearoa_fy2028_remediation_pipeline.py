#!/usr/bin/env python3
"""
Aotearoa Distributed Flex Ltd - FY2028 DER Remediation Capital Allocation Pipeline
==================================================================================
Reproduces all FY2028 program settlement recovery estimates, three-year net
economic values, and the budget-feasible capital funding slate directly from
the raw operational export folder by invoking aotearoa_der_conformation_etl.py.

Usage:
    python3 aotearoa_fy2028_remediation_pipeline.py --input-dir ./target --output-csv ./aotearoa_fy2028_remediation_slate.csv
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

BUDGET_CAP_NZDK = 1400.0
VAL_FACTOR_NZDK_PER_MWH_YR = 3.0 * 185.0 / 1000.0  # 0.555 NZD k / (MWh/yr)
CAPEX_NZDK = {
    "P1_NILM_Bayes_Filter": 660.0,
    "P2_Urban_DOE_Unlock": 700.0,
    "P3_Res_OTA_Cadence": 680.0,
    "P4_CI_Field_Calibration": 670.0,
    "P5_Rural_Static_Waiver": 660.0,
}
FP_CLAWBACK = 1.75
ANNUAL_NILM_EVENTS = 12000.0
URBAN_NONHOLD_MWH = 1040.0
URBAN_HOLD_MWH = 5200.0
RURAL_NONHOLD_MWH = 620.0
RURAL_HOLD_MWH = 5450.0
THERMAL_CLAWBACK = 3.80
T_OLD_MO = 12.0
T_NEW_MO = 6.0
N_RES_FLEET = 24000.0
N_CI_FLEET = 1200.0
PATTERNS = np.array(list(itertools.product([0, 1], repeat=4)), dtype=int)


def run_staging(input_dir: Path, staged_dir: Path) -> Dict[str, object]:
    etl = input_dir / "aotearoa_der_conformation_etl.py"
    subprocess.run(
        [
            sys.executable,
            str(etl),
            "--input-dir",
            str(input_dir),
            "--output-dir",
            str(staged_dir),
            "--verify-staging",
            "--checksum-manifest",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads((staged_dir / "staging_manifest.json").read_text(encoding="utf-8"))


def estimate_nilm_bayes(staged_nilm: Path) -> Dict[str, object]:
    votes_l, q_l = [], []
    with staged_nilm.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            votes_l.append([int(r["v_gridpulse"]), int(r["v_kiwiedge"]), int(r["v_solarsense"]), int(r["v_edgewatch"])])
            q_l.append(float(r["curtailable_mwh"]))
    votes = np.array(votes_l, dtype=int)
    q = np.array(q_l, dtype=float)
    code = votes[:, 0] * 8 + votes[:, 1] * 4 + votes[:, 2] * 2 + votes[:, 3]
    counts = np.bincount(code, minlength=16).astype(float)
    q_sums = np.bincount(code, weights=q, minlength=16).astype(float)
    n_tot = counts.sum()

    pi = 0.45
    err = np.array([0.10, 0.25, 0.35, 0.38], dtype=float)
    for _ in range(400):
        p1 = np.prod(np.where(PATTERNS == 1, 1.0 - err, err), axis=1)
        p0 = np.prod(np.where(PATTERNS == 0, 1.0 - err, err), axis=1)
        post1 = (pi * p1) / np.maximum(pi * p1 + (1.0 - pi) * p0, 1e-15)
        pi_new = float(np.sum(counts * post1) / n_tot)
        err_new = np.array([
            np.clip(
                (np.sum(counts * post1 * (PATTERNS[:, m] == 0)) + np.sum(counts * (1.0 - post1) * (PATTERNS[:, m] == 1))) / n_tot,
                1e-4,
                0.499,
            )
            for m in range(4)
        ])
        if abs(pi_new - pi) < 1e-11 and np.max(np.abs(err_new - err)) < 1e-11:
            pi, err = pi_new, err_new
            break
        pi, err = pi_new, err_new

    p1 = np.prod(np.where(PATTERNS == 1, 1.0 - err, err), axis=1)
    p0 = np.prod(np.where(PATTERNS == 0, 1.0 - err, err), axis=1)
    post1 = (pi * p1) / (pi * p1 + (1.0 - pi) * p0)
    cutoff = FP_CLAWBACK / (1.0 + FP_CLAWBACK)
    mask = post1 > cutoff
    scale = ANNUAL_NILM_EVENTS / n_tot
    net_mwh = float(scale * np.sum((q_sums * (post1 - FP_CLAWBACK * (1.0 - post1)))[mask]))
    return {"pi": pi, "err": err.tolist(), "gridpulse_err": float(err[0]), "p1_net_mwh": net_mwh}


def estimate_switching_occupancy(staged_adms: Path, staged_book: Path, staged_bay: Path) -> Dict[str, float]:
    adms = {}
    with staged_adms.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            adms[(r["substation_id"], r["slot_utc"])] = float(r["adms_allocated_mw"])
    book = {}
    with staged_book.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            k = (r["substation_id"], r["slot_utc"])
            book[k] = book.get(k, 0.0) + float(r["booked_hold_mw"])
    bay = {}
    with staged_bay.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            bay[(r["substation_id"], r["slot_utc"])] = float(r["bay_load_mw"])

    h_list, y_list = [], []
    for k in sorted(set(adms) & set(bay)):
        h = book.get(k, 0.0)
        if h > 0.0:
            h_list.append(h)
            y_list.append(bay[k] - (adms[k] - h))
    h_arr = np.array(h_list, dtype=float)
    y_arr = np.array(y_list, dtype=float)
    alpha_phys = float(np.dot(h_arr, y_arr) / np.dot(h_arr, h_arr))
    p2_mwh = URBAN_NONHOLD_MWH + (1.0 - alpha_phys) * URBAN_HOLD_MWH
    p5_mwh = RURAL_NONHOLD_MWH + (1.0 - THERMAL_CLAWBACK * alpha_phys) * RURAL_HOLD_MWH
    return {"alpha_phys": alpha_phys, "p2_urban_mwh": p2_mwh, "p5_rural_mwh": p5_mwh}


def _fit_power_nls(q: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    def sse(p: float) -> Tuple[float, float]:
        qp = q ** p
        c = float(np.dot(qp, y) / np.dot(qp, qp))
        r = y - c * qp
        return float(np.dot(r, r)), c

    lo, hi = 0.05, 3.0
    phi = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(50):
        m1 = hi - phi * (hi - lo)
        m2 = lo + phi * (hi - lo)
        if sse(m1)[0] < sse(m2)[0]:
            hi = m2
        else:
            lo = m1
    p_hat = 0.5 * (lo + hi)
    _, c_hat = sse(p_hat)
    return c_hat, p_hat


def estimate_calibration_savings(staged_cal: Path) -> Dict[str, float]:
    qr, yr, qc, yc = [], [], [], []
    with staged_cal.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            q = float(r["months_since_calibration"])
            y = float(r["drift_kwh_mo"])
            if r["segment"] == "RESIDENTIAL":
                qr.append(q)
                yr.append(y)
            else:
                qc.append(q)
                yc.append(y)
    cr, pr = _fit_power_nls(np.array(qr), np.array(yr))
    cc, pc = _fit_power_nls(np.array(qc), np.array(yc))
    res_mwh = N_RES_FLEET * 12.0 * (cr * (T_OLD_MO ** pr - T_NEW_MO ** pr) / (pr + 1.0)) / 1000.0
    ci_mwh = N_CI_FLEET * 12.0 * (cc * (T_OLD_MO ** pc - T_NEW_MO ** pc) / (pc + 1.0)) / 1000.0
    return {"p_res": pr, "p_ci": pc, "p3_res_mwh": float(res_mwh), "p4_ci_mwh": float(ci_mwh)}


def solve_capital_allocation(input_dir: Path) -> Dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="adf_run_") as tmpdir:
        sdir = Path(tmpdir)
        manifest = run_staging(input_dir, sdir)
        s1 = estimate_nilm_bayes(sdir / "staged_nilm_events.csv")
        s2 = estimate_switching_occupancy(
            sdir / "staged_adms_headroom.csv",
            sdir / "staged_switching_bookings.csv",
            sdir / "staged_substation_bay.csv",
        )
        s3 = estimate_calibration_savings(sdir / "staged_calibration_checks.csv")

    mwh_by_prog = {
        "P1_NILM_Bayes_Filter": s1["p1_net_mwh"],
        "P2_Urban_DOE_Unlock": s2["p2_urban_mwh"],
        "P3_Res_OTA_Cadence": s3["p3_res_mwh"],
        "P4_CI_Field_Calibration": s3["p4_ci_mwh"],
        "P5_Rural_Static_Waiver": s2["p5_rural_mwh"],
    }
    net_by_prog = {
        p: VAL_FACTOR_NZDK_PER_MWH_YR * mwh_by_prog[p] - CAPEX_NZDK[p]
        for p in CAPEX_NZDK
    }
    best_pair, best_val = [], -1e18
    for a, b in itertools.combinations(sorted(CAPEX_NZDK), 2):
        if CAPEX_NZDK[a] + CAPEX_NZDK[b] <= BUDGET_CAP_NZDK + 1e-9:
            tot = net_by_prog[a] + net_by_prog[b]
            if tot > best_val:
                best_val = tot
                best_pair = sorted([a, b])

    return {
        "staged_counts": {k: v["staged_rows"] for k, v in manifest["streams"].items()},
        "step1": s1,
        "step2": s2,
        "step3": s3,
        "mwh_by_prog": mwh_by_prog,
        "net_by_prog": net_by_prog,
        "funded_slate": best_pair,
        "funded_capex_nzdk": sum(CAPEX_NZDK[p] for p in best_pair),
        "funded_net_nzdk": best_val,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Reproduce Aotearoa Distributed Flex FY2028 capital allocation.")
    ap.add_argument("--input-dir", type=Path, default=Path("."))
    ap.add_argument("--output-csv", type=Path, default=None)
    args = ap.parse_args()

    res = solve_capital_allocation(args.input_dir)
    if args.output_csv is not None:
        ordered = sorted(CAPEX_NZDK.keys(), key=lambda p: -res["net_by_prog"][p])
        with args.output_csv.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow([
                "program_id", "rank", "funding_decision", "upfront_capex_nzd_k",
                "annual_recovery_mwh", "gross_3yr_value_nzd_k", "net_3yr_value_nzd_k",
            ])
            for rk, p in enumerate(ordered, start=1):
                mwh = res["mwh_by_prog"][p]
                gross = VAL_FACTOR_NZDK_PER_MWH_YR * mwh
                net = res["net_by_prog"][p]
                w.writerow([
                    p, rk, "FUND" if p in res["funded_slate"] else "DEFER",
                    f"{CAPEX_NZDK[p]:.1f}", f"{mwh:.1f}", f"{gross:.1f}", f"{net:.1f}",
                ])
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
