#!/usr/bin/env python3
"""Nordfjord Kraftsamvirke BA - 2028 Elhub Settlement Conformation Pipeline.

Reproduces the 2028 district technical line losses (E1), unbilled revenue-meter CT harmonic
drift (E2), 15-minute Elhub imbalance overshoot exposure (E3), and Protocol NK-2028-B4
compliance verdicts directly from the raw operational exports.

Usage:
    python3 nordfjord_2028_conformation_pipeline.py --input-dir <raw_exports> --output-csv <out.csv>
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import os
import pathlib
import subprocess
import sys
import tempfile
import numpy as np
from scipy import stats

DISTRICTS = ("Aurland", "Gloppen", "Norddal", "Stryn", "Sunnylven", "Volda")
METER_CLASSES = ("EV_FAST_HUB", "AQUA_INVERTER", "COMMERCIAL_HV")

# Protocol NK-2028-B4 Schedule A thresholds
CEILINGS_MWH = {
    "Aurland":   5840.0,
    "Gloppen":   4780.0,
    "Norddal":   4120.0,
    "Stryn":     3180.0,
    "Sunnylven": 3950.0,
    "Volda":     2940.0,
}

TOLERANCE_BAND_MW = {
    "Aurland":   5.05,
    "Gloppen":   5.40,
    "Norddal":   4.45,
    "Stryn":     4.75,
    "Sunnylven": 6.05,
    "Volda":     3.65,
}

QUARTERS_2028 = 35136  # 366 leap days x 96 quarter-hours


def run_staging_etl(input_dir: pathlib.Path, staging_dir: pathlib.Path) -> None:
    """Invoke the cooperative's production staging ETL to normalize and deduplicate raw feeds."""
    etl = input_dir / "nordfjord_elhub_staging_etl.py"
    subprocess.run(
        [sys.executable, str(etl), "--input-dir", str(input_dir), "--output-dir", str(staging_dir), "--quiet"],
        check=True,
    )


def estimate_step1_technical_losses(staging_dir: pathlib.Path) -> dict[str, float]:
    """Deconvolve weekday/seasonal base load from calendar-date maritime dispatch load,
    fit district quadratic resistive loss curves, and project across all 366 days of 2028."""
    hist_by_z = {z: [] for z in DISTRICTS}
    with (staging_dir / "staged_district_daily_telemetry.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d = dt.date.fromisoformat(row["obs_date"])
            hist_by_z[row["district"]].append((
                d.timetuple().tm_yday, d.weekday(), float(row["maritime_tonnes"]),
                float(row["total_load_mwh"]), float(row["total_loss_mwh"]),
            ))

    fut_by_z = {z: [] for z in DISTRICTS}
    with (staging_dir / "staged_maritime_contracts_2028.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d = dt.date.fromisoformat(row["dispatch_date"])
            fut_by_z[row["district"]].append((d.timetuple().tm_yday, d.weekday(), float(row["berth_tonnes"])))

    def build_design(doy: np.ndarray, dow: np.ndarray, tonnes: np.ndarray) -> np.ndarray:
        cols = [np.ones(len(doy))]
        for k in range(1, 7):
            cols.append((dow == k).astype(float))
        for h in range(1, 5):
            ang = 2.0 * np.pi * h * doy / 365.25
            cols.append(np.cos(ang))
            cols.append(np.sin(ang))
        is_wknd = (dow >= 5).astype(float)
        cols.append(is_wknd * np.cos(2.0 * np.pi * doy / 365.25))
        cols.append(is_wknd * np.sin(2.0 * np.pi * doy / 365.25))
        cols.append(tonnes)
        return np.column_stack(cols)

    out = {}
    for z in DISTRICTS:
        h = hist_by_z[z]
        f = fut_by_z[z]
        assert len(h) == 2191 and len(f) == 366, f"Unexpected day counts for {z}: {len(h)}, {len(f)}"
        doy_h = np.array([r[0] for r in h], dtype=float)
        dow_h = np.array([r[1] for r in h], dtype=int)
        ton_h = np.array([r[2] for r in h], dtype=float)
        load_h = np.array([r[3] for r in h], dtype=float)
        loss_h = np.array([r[4] for r in h], dtype=float)

        X_h = build_design(doy_h, dow_h, ton_h)
        coef_l, _, _, _ = np.linalg.lstsq(X_h, load_h, rcond=None)
        sig2_l = float(np.var(load_h - X_h @ coef_l, ddof=X_h.shape[1]))

        X_q = np.column_stack([load_h, load_h ** 2])
        coef_q, _, _, _ = np.linalg.lstsq(X_q, loss_h, rcond=None)

        doy_f = np.array([r[0] for r in f], dtype=float)
        dow_f = np.array([r[1] for r in f], dtype=int)
        ton_f = np.array([r[2] for r in f], dtype=float)
        load_28 = build_design(doy_f, dow_f, ton_f) @ coef_l
        loss_28 = coef_q[0] * load_28 + coef_q[1] * (load_28 ** 2 + sig2_l)
        out[z] = float(np.sum(loss_28))
    return out


def estimate_step2_meter_drift(staging_dir: pathlib.Path) -> tuple[dict[str, float], dict[str, float]]:
    """Estimate harmonic-class CT drift rates via within-meter plus district-month TWFE,
    then replay all 420 active meters month-by-month through the 2028 calibration schedule."""
    sched = {}
    with (staging_dir / "staged_calibration_schedule_2028.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sched[(row["district"], row["meter_id"])] = (
                row["harmonic_class"], dt.date.fromisoformat(row["prior_cal_date"]), row["scheduled_2028_ym"]
            )

    visits: dict[tuple[str, str], set[str]] = {}
    with (staging_dir / "staged_calibration_visits.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            visits.setdefault((row["district"], row["meter_id"]), set()).add(row["year_month"])

    panel: dict[str, dict[str, dict[int, tuple[float, float]]]] = {z: {} for z in DISTRICTS}
    with (staging_dir / "staged_meter_monthly_reconciliation.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            key = (row["district"], row["meter_id"])
            if key not in sched:
                continue
            ym = row["year_month"]
            t_idx = (int(ym[:4]) - 2023) * 12 + (int(ym[5:7]) - 1)
            panel[row["district"]].setdefault(row["meter_id"], {})[t_idx] = (
                float(row["billed_mwh"]), float(row["discrepancy_mwh"])
            )

    rows_X, rows_y = [], []
    dist_cache = {}
    for z in DISTRICTS:
        mids = sorted(panel[z].keys())
        assert len(mids) == 70, f"Expected 70 active meters in {z}, got {len(mids)}"
        B = np.zeros((len(mids), 48))
        U = np.zeros((len(mids), 48))
        tau_h = np.zeros((len(mids), 48))
        tau_28 = np.zeros((len(mids), 12))
        cls_list = []
        for i, mid in enumerate(mids):
            cls, p_dt, sc_ym = sched[(z, mid)]
            cls_list.append(cls)
            p_idx = (p_dt.year - 2023) * 12 + (p_dt.month - 1)
            v_idx = {(int(ym[:4]) - 2023) * 12 + (int(ym[5:7]) - 1) for ym in visits.get((z, mid), set())}
            cur = float(max(0, -p_idx))
            for t in range(48):
                if t in v_idx:
                    cur = 0.0
                tau_h[i, t] = cur
                cur += 1.0
                B[i, t], U[i, t] = panel[z][mid][t]
            cur += 12.0  # 2027 Elhub migration calibration moratorium
            sc_idx = -1 if sc_ym == "NONE" else (int(sc_ym[:4]) - 2023) * 12 + (int(sc_ym[5:7]) - 1)
            for m in range(12):
                if sc_idx == 60 + m:
                    cur = 0.0
                tau_28[i, m] = cur
                cur += 1.0

        y = U / B
        y_t = y - y.mean(axis=1, keepdims=True) - y.mean(axis=0, keepdims=True) + y.mean()
        cls_arr = np.array(cls_list)
        X_t = np.zeros((len(mids), 48, 3))
        for k, cname in enumerate(METER_CLASSES):
            Xk = tau_h * (cls_arr == cname).astype(float)[:, None]
            X_t[:, :, k] = Xk - Xk.mean(axis=1, keepdims=True) - Xk.mean(axis=0, keepdims=True) + Xk.mean()
        rows_X.append(X_t.reshape(-1, 3))
        rows_y.append(y_t.reshape(-1))
        dist_cache[z] = (cls_list, B, tau_28)

    gammas, _, _, _ = np.linalg.lstsq(np.vstack(rows_X), np.concatenate(rows_y), rcond=None)
    gamma_map = {c: float(gammas[k]) for k, c in enumerate(METER_CLASSES)}

    out = {}
    for z in DISTRICTS:
        cls_list, B, tau_28 = dist_cache[z]
        g_i = np.array([gamma_map[c] for c in cls_list])
        B_exp_28 = np.column_stack([B[:, m::12].mean(axis=1) for m in range(12)])
        out[z] = float(np.sum(g_i[:, None] * tau_28 * B_exp_28))
    return out, gamma_map


def estimate_step3_imbalance_overshoot(staging_dir: pathlib.Path) -> tuple[dict[str, float], dict[str, float]]:
    """Recover per-district 15-min vs 60-min variance support ratios from detrended 5-min PQ
    ramps and integrate expected positive 2028 overshoot above Schedule A tolerance bands."""
    x60_by_z: dict[str, list[float]] = {z: [] for z in DISTRICTS}
    with (staging_dir / "staged_hourly_imbalance.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            x60_by_z[row["district"]].append(float(row["imbalance_mw"]))

    pq_by_z: dict[str, dict[str, list[tuple[int, float]]]] = {z: {} for z in DISTRICTS}
    with (staging_dir / "staged_pq_5min_samples.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            pq_by_z[row["district"]].setdefault(row["campaign_id"], []).append(
                (int(row["slot_idx_in_day"]), float(row["feeder_active_mw"]))
            )

    out, kappas = {}, {}
    for z in DISTRICTS:
        x60 = np.array(x60_by_z[z], dtype=float)
        assert len(x60) == 17520, f"Expected 17,520 hourly imbalance rows for {z}, got {len(x60)}"
        blocks = [
            [v for _, v in sorted(pq_by_z[z][cid], key=lambda p: p[0])]
            for cid in sorted(pq_by_z[z].keys())
        ]
        M = np.array(blocks, dtype=float)
        M_c = M - M.mean(axis=1, keepdims=True)
        R5 = M_c - M_c.mean(axis=0, keepdims=True)
        R15 = R5.reshape(-1, 3).mean(axis=1)
        R60 = R5.reshape(-1, 12).mean(axis=1)
        kappa = float(np.std(R15, ddof=1) / np.std(R60, ddof=1))
        kappas[z] = kappa

        mu = float(np.mean(x60))
        sig15 = float(np.std(x60, ddof=1)) * kappa
        B = TOLERANCE_BAND_MW[z]
        u = (B - mu) / sig15
        ex = (mu - B) * (1.0 - float(stats.norm.cdf(u))) + sig15 * float(stats.norm.pdf(u))
        out[z] = 0.25 * QUARTERS_2028 * ex
    return out, kappas


def main() -> int:
    ap = argparse.ArgumentParser(description="Nordfjord Kraftsamvirke BA 2028 Settlement Conformation Pipeline")
    ap.add_argument("--input-dir", type=pathlib.Path, default=pathlib.Path("."))
    ap.add_argument("--output-csv", type=pathlib.Path, default=pathlib.Path("nordfjord_2028_loss_reserve_schedule.csv"))
    args = ap.parse_args()

    with tempfile.TemporaryDirectory(prefix="nk_2028_stage_") as tmp:
        sdir = pathlib.Path(tmp)
        run_staging_etl(args.input_dir.resolve(), sdir)
        e1 = estimate_step1_technical_losses(sdir)
        e2, gammas = estimate_step2_meter_drift(sdir)
        e3, kappas = estimate_step3_imbalance_overshoot(sdir)

    rows = []
    for z in DISTRICTS:
        tot = e1[z] + e2[z] + e3[z]
        cap = CEILINGS_MWH[z]
        margin = tot - cap
        status = "CERTIFY" if tot <= cap else "RESERVE_HOLD"
        rows.append({
            "district": z,
            "technical_line_losses_mwh": round(e1[z], 1),
            "unbilled_meter_drift_mwh": round(e2[z], 1),
            "imbalance_overshoot_15min_mwh": round(e3[z], 1),
            "total_unhedged_exposure_mwh": round(tot, 1),
            "statutory_ceiling_mwh": round(cap, 1),
            "margin_vs_ceiling_mwh": round(margin, 1),
            "compliance_status": status,
        })

    args.output_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.output_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("Nordfjord Kraftsamvirke BA - 2028 Elhub Settlement Certification Summary (MWh)")
    print("Fitted CT drift slopes (/month):", {k: round(v, 5) for k, v in gammas.items()})
    print("Fitted 15-min/60-min PQ support ratios:", {k: round(v, 3) for k, v in kappas.items()})
    for r in rows:
        print(
            f"  {r['district']:10s} | E1={r['technical_line_losses_mwh']:7.1f} | "
            f"E2={r['unbilled_meter_drift_mwh']:6.1f} | E3={r['imbalance_overshoot_15min_mwh']:6.1f} | "
            f"Total={r['total_unhedged_exposure_mwh']:7.1f} vs Cap={r['statutory_ceiling_mwh']:6.1f} -> {r['compliance_status']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
