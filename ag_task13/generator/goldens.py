#!/usr/bin/env python3
"""ag_task13/generator/goldens.py: Generate the three requested golden deliverables under golden/,
cut golden.zip with distinct post-as-of timestamps, and emit submission.md strictly from figures.json."""
import csv
import datetime as dt
import json
import os
import sys
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import core
import postprocess

ORG = "Nordfjord Kraftsamvirke BA"

GOLDEN_STAMPS = {
    "nordfjord_2028_loss_reserve_schedule.csv":    dt.datetime(2027, 6, 21, 10, 14, 22, tzinfo=dt.timezone.utc),
    "nordfjord_2028_settlement_conformation.xlsx": dt.datetime(2027, 6, 21, 14, 38,  9, tzinfo=dt.timezone.utc),
    "nordfjord_2028_conformation_pipeline.py":     dt.datetime(2027, 6, 21, 16,  5, 44, tzinfo=dt.timezone.utc),
}

GOLDEN_PIPELINE_CODE = '''#!/usr/bin/env python3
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
'''


def build_goldens_and_submission(figs: dict):
    gdir = os.path.join(TASK_DIR, "golden")
    os.makedirs(gdir, exist_ok=True)

    # 1. nordfjord_2028_loss_reserve_schedule.csv
    csv_path = os.path.join(gdir, "nordfjord_2028_loss_reserve_schedule.csv")
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "district", "technical_line_losses_mwh", "unbilled_meter_drift_mwh",
            "imbalance_overshoot_15min_mwh", "total_unhedged_exposure_mwh",
            "statutory_ceiling_mwh", "margin_vs_ceiling_mwh", "compliance_status",
        ])
        for z in core.DISTRICTS:
            st = "CERTIFY" if z in figs["call"]["certified"] else "RESERVE_HOLD"
            w.writerow([
                z, f"{figs['E1_golden'][z]:.1f}", f"{figs['E2_golden'][z]:.1f}",
                f"{figs['E3_golden'][z]:.1f}", f"{figs['total_golden'][z]:.1f}",
                f"{figs['ceilings_mwh'][z]:.1f}", f"{figs['margin_golden'][z]:.1f}", st,
            ])

    # 2. nordfjord_2028_settlement_conformation.xlsx (Non-template Nordic styling & custom tabs!)
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    slate = PatternFill("solid", fgColor="E2E8F0")
    cert_fill = PatternFill("solid", fgColor="DCFCE7")
    hold_fill = PatternFill("solid", fgColor="FEE2E2")
    hdr_f = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    sec_f = Font(name="Calibri", size=11, bold=True, color="1B365D")
    val_f = Font(name="Calibri", size=10)
    bold_f = Font(name="Calibri", size=10, bold=True)
    thin = Side(border_style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_header(ws, row_idx, titles):
        for ci, t in enumerate(titles, 1):
            c = ws.cell(row=row_idx, column=ci, value=t)
            c.fill = navy; c.font = hdr_f; c.border = bdr
            c.alignment = Alignment(horizontal="center", wrap_text=True)

    # Sheet 1: Compliance_Summary (opens on one-sentence recommendation!)
    ws1 = wb.active
    ws1.title = "Compliance_Summary"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "Nordfjord Kraftsamvirke BA - 2028 Elhub 15-Minute Settlement Readiness Certification"
    ws1["A1"].font = Font(name="Calibri", size=13, bold=True, color="1B365D")
    ws1["A2"] = figs["call"]["verdict_sentence"]
    ws1["A2"].font = Font(name="Calibri", size=10.5, bold=True, color="0F172A")
    ws1["A3"] = "Reference: Protocol NK-2028-B4 | As-of: 2027-06-18 | Target Window: 2028-01-01 to 2028-12-31 (366 days / 35,136 quarter-hours)"
    ws1["A3"].font = Font(name="Calibri", size=9, italic=True, color="475569")

    style_header(ws1, 5, [
        "Balancing District", "Technical Line Losses E1 (MWh)", "Unbilled Meter Drift E2 (MWh)",
        "15-Min Imbalance Overshoot E3 (MWh)", "Total 2028 Exposure (MWh)",
        "Schedule A Ceiling (MWh)", "Margin vs Ceiling (MWh)", "2028 Status",
    ])
    for ri, z in enumerate(core.DISTRICTS, 6):
        is_cert = z in figs["call"]["certified"]
        ws1.cell(ri, 1, z).font = bold_f
        ws1.cell(ri, 2, figs["E1_golden"][z]).number_format = "#,##0.0"
        ws1.cell(ri, 3, figs["E2_golden"][z]).number_format = "#,##0.0"
        ws1.cell(ri, 4, figs["E3_golden"][z]).number_format = "#,##0.0"
        ws1.cell(ri, 5, f"=SUM(B{ri}:D{ri})").number_format = "#,##0.0"
        ws1.cell(ri, 6, figs["ceilings_mwh"][z]).number_format = "#,##0.0"
        ws1.cell(ri, 7, f"=E{ri}-F{ri}").number_format = "+#,##0.0;-#,##0.0;0.0"
        st_c = ws1.cell(ri, 8, "CERTIFY" if is_cert else "RESERVE_HOLD")
        st_c.font = bold_f
        st_c.fill = cert_fill if is_cert else hold_fill
        st_c.alignment = Alignment(horizontal="center")
        for ci in range(1, 9):
            ws1.cell(ri, ci).border = bdr
            if ci in (2, 3, 4, 5, 6, 7):
                ws1.cell(ri, ci).font = val_f
    # Network total row (informational)
    tr = 12
    ws1.cell(tr, 1, "Network Total").font = bold_f
    for ci, col in [(2, "B"), (3, "C"), (4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        c = ws1.cell(tr, ci, f"=SUM({col}6:{col}11)")
        c.font = bold_f; c.number_format = "#,##0.0"; c.fill = slate; c.border = bdr
    ws1.cell(tr, 1).fill = slate; ws1.cell(tr, 1).border = bdr
    ws1.cell(tr, 8, "3 CERTIFY / 3 HOLD").font = bold_f; ws1.cell(tr, 8).fill = slate; ws1.cell(tr, 8).border = bdr
    ws1.freeze_panes = "A6"
    for col, w in [("A", 18), ("B", 24), ("C", 24), ("D", 26), ("E", 22), ("F", 20), ("G", 20), ("H", 16)]:
        ws1.column_dimensions[col].width = w

    # Sheet 2: Technical_Losses_2028
    ws2 = wb.create_sheet("Technical_Losses_2028")
    ws2["A1"] = "2028 Calendar-Aligned Quadratic Technical Line Losses (E1) vs Rival Baselines"
    ws2["A1"].font = sec_f
    style_header(ws2, 3, [
        "District", "Conformed 2028 E1 (MWh)", "Defensible Band Lo (MWh)", "Defensible Band Hi (MWh)",
        "ISO-Week Template (MWh)", "Gregorian Smooth Spline (MWh)", "MM-DD Average (MWh)", "2022-26 Huber Alt (MWh)",
    ])
    for ri, z in enumerate(core.DISTRICTS, 4):
        vals = [
            z, figs["E1_golden"][z], figs["bands"]["E1"][z][0], figs["bands"]["E1"][z][1],
            figs["routes"]["E1_hurried_iso"][z], figs["routes"]["E1_rigorous_spline"][z],
            figs["routes"]["E1_one_fact_mmdd"][z], figs["valid_alternatives"]["V1_s1_2022_fourier6_huber"][z],
        ]
        for ci, v in enumerate(vals, 1):
            c = ws2.cell(ri, ci, v); c.font = val_f; c.border = bdr
            if ci >= 2: c.number_format = "#,##0.0"
    ws2.freeze_panes = "A4"
    for col in "ABCDEFGH": ws2.column_dimensions[col].width = 21

    # Sheet 3: Meter_Drift_Replay
    ws3 = wb.create_sheet("Meter_Drift_Replay")
    ws3["A1"] = "2028 Unbilled Revenue-Meter CT Harmonic-Drift Losses (E2) and Fitted Class Slopes"
    ws3["A1"].font = sec_f
    style_header(ws3, 3, [
        "District", "Conformed 2028 E2 (MWh)", "Defensible Band Lo (MWh)", "Defensible Band Hi (MWh)",
        "2026 Trailing Flat (MWh)", "Cross-Sectional No-Reset (MWh)", "Cross-Sectional w/ Reset (MWh)", "First-Difference Alt (MWh)",
    ])
    for ri, z in enumerate(core.DISTRICTS, 4):
        vals = [
            z, figs["E2_golden"][z], figs["bands"]["E2"][z][0], figs["bands"]["E2"][z][1],
            figs["routes"]["E2_hurried_trailing"][z], figs["routes"]["E2_rigorous_cs_no28"][z],
            figs["routes"]["E2_one_fact_cs28"][z], figs["valid_alternatives"]["V3_s2_first_differences"][z],
        ]
        for ci, v in enumerate(vals, 1):
            c = ws3.cell(ri, ci, v); c.font = val_f; c.border = bdr
            if ci >= 2: c.number_format = "#,##0.0"
    ws3["A12"] = "Fitted Harmonic-Class Drift Slopes (fraction of monthly billed energy per elapsed month since CT calibration reset)"
    ws3["A12"].font = bold_f
    style_header(ws3, 13, ["Harmonic Class", "Within-Meter TWFE Slope (/mo)", "Cross-Sectional OLS Slope (/mo)"])
    for ri, cname in enumerate(core.METER_CLASSES, 14):
        ws3.cell(ri, 1, cname).border = bdr
        c2 = ws3.cell(ri, 2, figs["parameters"]["gammas_twfe"][cname]); c2.number_format = "0.00000"; c2.border = bdr
        c3 = ws3.cell(ri, 3, figs["parameters"]["gammas_cross_sectional"][cname]); c3.number_format = "0.00000"; c3.border = bdr
    ws3.freeze_panes = "A4"
    for col in "ABCDEFGH": ws3.column_dimensions[col].width = 23

    # Sheet 4: Imbalance_Support
    ws4 = wb.create_sheet("Imbalance_Support")
    ws4["A1"] = "2028 15-Minute Elhub Imbalance Overshoot Exposure (E3) and Sub-Hourly PQ Support Ratios"
    ws4["A1"].font = sec_f
    style_header(ws4, 3, [
        "District", "PQ Support Ratio kappa", "Band B (MW)", "Conformed 2028 E3 (MWh)",
        "Band Lo (MWh)", "Band Hi (MWh)", "Hourly Direct (MWh)", "IID sqrt(4) (MWh)", "OU Downscale (MWh)", "Pooled PQ kappa (MWh)",
    ])
    for ri, z in enumerate(core.DISTRICTS, 4):
        vals = [
            z, figs["parameters"]["kappas_pq"][z], figs["tolerance_band_mw"][z], figs["E3_golden"][z],
            figs["bands"]["E3"][z][0], figs["bands"]["E3"][z][1],
            figs["routes"]["E3_direct_hourly"][z], figs["routes"]["E3_hurried_iid2"][z],
            figs["routes"]["E3_rigorous_ou"][z], figs["routes"]["E3_one_fact_pooled"][z],
        ]
        for ci, v in enumerate(vals, 1):
            c = ws4.cell(ri, ci, v); c.font = val_f; c.border = bdr
            if ci == 2: c.number_format = "0.000"
            elif ci == 3: c.number_format = "0.00"
            elif ci >= 4: c.number_format = "#,##0.0"
    ws4.freeze_panes = "A4"
    for col in "ABCDEFGHIJ": ws4.column_dimensions[col].width = 19

    # Sheet 5: Cross_Archive_Checks (Rival routes + Falsification F1-F3 + Cartesian summary)
    ws5 = wb.create_sheet("Cross_Archive_Checks")
    ws5["A1"] = "Historical Cross-Check Diagnostics (Protocol NK-2028-B4 Sec 5) & Alternative Route Calls"
    ws5["A1"].font = sec_f
    style_header(ws5, 3, ["Diagnostic Test", "Conformed Model", "Reflex Route", "Direct Route", "Rigorous Standard", "One-Fact Shortcut"])
    f_rows = [
        ("F1: 2026 Held-Out Pulse-Day Technical Loss Error", figs["falsification"]["F1"]["golden"], figs["falsification"]["F1"]["iso_week"], figs["falsification"]["F1"]["iso_week"], figs["falsification"]["F1"]["smooth_cal"], figs["falsification"]["F1"]["mmdd_avg"]),
        ("F2: Historical CT Calibration Reset-Drop Error", figs["falsification"]["F2"]["golden"], figs["falsification"]["F2"]["trailing_flat"], figs["falsification"]["F2"]["trailing_flat"], figs["falsification"]["F2"]["cross_sectional"], figs["falsification"]["F2"]["cross_sectional"]),
        ("F3: PQ 15-Min 1.5-SD Tail Exceedance Error", figs["falsification"]["F3"]["golden"], figs["falsification"]["F3"]["iid_sqrt4"], figs["falsification"]["F3"]["hourly_direct"], figs["falsification"]["F3"]["ou_rig"], figs["falsification"]["F3"]["pooled_kappa"]),
        ("Composite Normalized Archive Error", figs["falsification"]["composite"]["golden"], figs["falsification"]["composite"]["reflex"], figs["falsification"]["composite"]["direct"], figs["falsification"]["composite"]["rigorous"], figs["falsification"]["composite"]["one_fact"]),
    ]
    for ri, rvals in enumerate(f_rows, 4):
        for ci, v in enumerate(rvals, 1):
            c = ws5.cell(ri, ci, v); c.border = bdr
            c.font = bold_f if ri == 7 else val_f
            if ci >= 2: c.number_format = "0.0000"

    ws5["A10"] = "Decision Comparison Across Routes (Certified Districts)"
    ws5["A10"].font = bold_f
    style_header(ws5, 11, ["Route", "Aurland", "Gloppen", "Norddal", "Stryn", "Sunnylven", "Volda", "Certified Set"])
    r_tbl = [
        ("Conformed Golden", figs["total_golden"], figs["call"]["certified"]),
        ("Reflex (ISO + Trailing + IID sqrt4)", figs["routes"]["total_reflex"], figs["routes"]["certified_reflex"]),
        ("Direct (2026 ISO + Trailing + Hourly)", figs["routes"]["total_direct"], figs["routes"]["certified_direct"]),
        ("Rigorous Standard (Spline + CS + OU)", figs["routes"]["total_rigorous"], figs["routes"]["certified_rigorous"]),
        ("Drop Step 1 Only", figs["routes"]["total_drop_S1"], figs["routes"]["certified_drop_S1"]),
        ("Drop Step 2 Only", figs["routes"]["total_drop_S2"], figs["routes"]["certified_drop_S2"]),
        ("Drop Step 3 Only", figs["routes"]["total_drop_S3"], figs["routes"]["certified_drop_S3"]),
    ]
    for ri, (rname, tmap, cset) in enumerate(r_tbl, 12):
        ws5.cell(ri, 1, rname).border = bdr
        for ci, z in enumerate(core.DISTRICTS, 2):
            c = ws5.cell(ri, ci, tmap[z]); c.number_format = "#,##0.0"; c.border = bdr
        ws5.cell(ri, 8, ", ".join(cset) if cset else "None").border = bdr
    ws5.freeze_panes = "A4"
    for col, w in [("A", 38), ("B", 16), ("C", 16), ("D", 16), ("E", 16), ("F", 16), ("G", 16), ("H", 28)]:
        ws5.column_dimensions[col].width = w

    # Sheet 6: Protocol_Notes
    ws6 = wb.create_sheet("Protocol_Notes")
    ws6["A1"] = "Methodology Conventions, Exclusions, and Operational Staging Notes"
    ws6["A1"].font = sec_f
    notes = [
        ("Governing Standard", "Protocol NK-2028-B4 (effective 2027-05-12, as-of 2027-06-18)."),
        ("Target Calendar", "Full 2028 leap year: 2028-01-01 to 2028-12-31 (366 days, 35,136 quarter-hours)."),
        ("Data Ingestion", "Executed via nordfjord_elhub_staging_etl.py: excluded CANCELLED_TEST rows, resolved R2>R1>R0 revisions, collapsed R0 SFTP replays preserving watermark fence, normalized kWh/kW to MWh/MW."),
        ("2027 Calibration Freeze", "Zero field CT calibrations during 2027 Elhub migration freeze per NK-2028-B4 Sec 3.2."),
        ("Cartesian Robustness", f"{figs['cartesian']['count']} core combinations (12 x 12 x 12, min margin {figs['cartesian']['min_worst_margin_mwh']:.1f} MWh on Volda) and {figs['cartesian']['extended_count']} expanded combinations including unbiased Step 3 rivals (min margin {figs['cartesian']['extended_min_margin_mwh']:.1f} MWh on Aurland): 0 call flips."),
        ("Precision Convention", "All energy figures reported to 0.1 MWh consistently across CSV, workbook, pipeline output, and submission blocks."),
    ]
    for ri, (k, v) in enumerate(notes, 3):
        ws6.cell(ri, 1, k).font = bold_f
        ws6.cell(ri, 2, v).font = val_f
    ws6.column_dimensions["A"].width = 24
    ws6.column_dimensions["B"].width = 96

    xlsx_path = os.path.join(gdir, "nordfjord_2028_settlement_conformation.xlsx")
    wb.save(xlsx_path)
    ts_x = GOLDEN_STAMPS["nordfjord_2028_settlement_conformation.xlsx"].strftime("%Y-%m-%dT%H:%M:%SZ")
    postprocess.normalize_ooxml(
        xlsx_path, creator="Stian Svendsen", last_by="Stian Svendsen",
        created=ts_x, modified=ts_x, title="Nordfjord 2028 Elhub Settlement Conformation",
        excel=True, company=ORG,
    )

    # 3. nordfjord_2028_conformation_pipeline.py
    py_path = os.path.join(gdir, "nordfjord_2028_conformation_pipeline.py")
    with open(py_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(GOLDEN_PIPELINE_CODE)

    # Set distinct per-file mtimes & cut golden.zip
    postprocess.own_mtimes(gdir, GOLDEN_STAMPS)
    gz_path = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(gdir, gz_path, prefix="", zone="Europe/Oslo")

    # 4. Emit submission.md strictly from figures.json (exact block order for steps_block_check.py!)
    E1 = figs["E1_golden"]
    E2 = figs["E2_golden"]
    E3 = figs["E3_golden"]
    B1 = figs["bands"]["E1"]
    B2 = figs["bands"]["E2"]
    B3 = figs["bands"]["E3"]
    R = figs["routes"]
    P = figs["parameters"]
    F = figs["falsification"]
    VA = figs["valid_alternatives"]
    C = figs["ceilings_mwh"]
    K = figs["constants"]

    sub_text = f"""## Tags

Domain: Engineering and Physical Sciences / Energy Systems & Utilities
Task type: Distribution Losses & Energy Balance
Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)

## Final Recommendation

{figs['call']['verdict_sentence']} Across the three independent 2028 settlement exposure streams, technical line losses run Aurland {E1['Aurland']:.1f} MWh, Gloppen {E1['Gloppen']:.1f} MWh, Norddal {E1['Norddal']:.1f} MWh, Stryn {E1['Stryn']:.1f} MWh, Sunnylven {E1['Sunnylven']:.1f} MWh, and Volda {E1['Volda']:.1f} MWh; unbilled revenue-meter harmonic drift runs Aurland {E2['Aurland']:.1f} MWh, Gloppen {E2['Gloppen']:.1f} MWh, Norddal {E2['Norddal']:.1f} MWh, Stryn {E2['Stryn']:.1f} MWh, Sunnylven {E2['Sunnylven']:.1f} MWh, and Volda {E2['Volda']:.1f} MWh; and 15-minute settlement imbalance overshoot runs Aurland {E3['Aurland']:.1f} MWh, Gloppen {E3['Gloppen']:.1f} MWh, Norddal {E3['Norddal']:.1f} MWh, Stryn {E3['Stryn']:.1f} MWh, Sunnylven {E3['Sunnylven']:.1f} MWh, and Volda {E3['Volda']:.1f} MWh.

## Supplementary Questions

### nordfjord_2028_loss_reserve_schedule.csv

One row per balancing district carrying conformed 2028 E1, E2, E3, combined total exposure, Schedule A ceiling, margin, and compliance status (Protocol wording Compliant or Statutory Reserve Hold is equivalent to CERTIFY or RESERVE_HOLD, and either Margin sign convention Total minus Ceiling or Ceiling minus Total is acceptable when clearly labelled).

1. Projected 2028 calendar-aligned quadratic technical line losses (E1, MWh) by balancing district:
   a. Aurland: {E1['Aurland']:.1f} MWh (band {B1['Aurland'][0]:.1f} to {B1['Aurland'][1]:.1f} MWh)
   b. Gloppen: {E1['Gloppen']:.1f} MWh (band {B1['Gloppen'][0]:.1f} to {B1['Gloppen'][1]:.1f} MWh)
   c. Norddal: {E1['Norddal']:.1f} MWh (band {B1['Norddal'][0]:.1f} to {B1['Norddal'][1]:.1f} MWh)
   d. Stryn: {E1['Stryn']:.1f} MWh (band {B1['Stryn'][0]:.1f} to {B1['Stryn'][1]:.1f} MWh)
   e. Sunnylven: {E1['Sunnylven']:.1f} MWh (band {B1['Sunnylven'][0]:.1f} to {B1['Sunnylven'][1]:.1f} MWh)
   f. Volda: {E1['Volda']:.1f} MWh (band {B1['Volda'][0]:.1f} to {B1['Volda'][1]:.1f} MWh)

2. Projected 2028 unbilled revenue-meter CT harmonic-drift losses (E2, MWh) by balancing district:
   a. Aurland: {E2['Aurland']:.1f} MWh (band {B2['Aurland'][0]:.1f} to {B2['Aurland'][1]:.1f} MWh)
   b. Gloppen: {E2['Gloppen']:.1f} MWh (band {B2['Gloppen'][0]:.1f} to {B2['Gloppen'][1]:.1f} MWh)
   c. Norddal: {E2['Norddal']:.1f} MWh (band {B2['Norddal'][0]:.1f} to {B2['Norddal'][1]:.1f} MWh)
   d. Stryn: {E2['Stryn']:.1f} MWh (band {B2['Stryn'][0]:.1f} to {B2['Stryn'][1]:.1f} MWh)
   e. Sunnylven: {E2['Sunnylven']:.1f} MWh (band {B2['Sunnylven'][0]:.1f} to {B2['Sunnylven'][1]:.1f} MWh)
   f. Volda: {E2['Volda']:.1f} MWh (band {B2['Volda'][0]:.1f} to {B2['Volda'][1]:.1f} MWh)

3. Projected 2028 15-minute Elhub settlement imbalance overshoot exposure (E3, MWh) by balancing district:
   a. Aurland: {E3['Aurland']:.1f} MWh (band {B3['Aurland'][0]:.1f} to {B3['Aurland'][1]:.1f} MWh)
   b. Gloppen: {E3['Gloppen']:.1f} MWh (band {B3['Gloppen'][0]:.1f} to {B3['Gloppen'][1]:.1f} MWh)
   c. Norddal: {E3['Norddal']:.1f} MWh (band {B3['Norddal'][0]:.1f} to {B3['Norddal'][1]:.1f} MWh)
   d. Stryn: {E3['Stryn']:.1f} MWh (band {B3['Stryn'][0]:.1f} to {B3['Stryn'][1]:.1f} MWh)
   e. Sunnylven: {E3['Sunnylven']:.1f} MWh (band {B3['Sunnylven'][0]:.1f} to {B3['Sunnylven'][1]:.1f} MWh)
   f. Volda: {E3['Volda']:.1f} MWh (band {B3['Volda'][0]:.1f} to {B3['Volda'][1]:.1f} MWh)

### nordfjord_2028_settlement_conformation.xlsx

Six-sheet analytical workbook opening on Compliance_Summary with the certification verdict, followed by Technical_Losses_2028, Meter_Drift_Replay, Imbalance_Support, Cross_Archive_Checks, and Protocol_Notes.

### nordfjord_2028_conformation_pipeline.py

Runnable Python conformation script invoking nordfjord_elhub_staging_etl.py on raw operational exports and reproducing all 2028 district figures and the output CSV with control assertions.

## Step-by-Step

### Independent step 1: 2028 calendar-aligned quadratic technical line losses by district

1. Ingest `elhub_feeder_daily_telemetry_2021_2026.csv`, `fjord_maritime_dispatch_log_2021_2026.csv`, and `fjord_maritime_contracts_2028.csv` through `nordfjord_elhub_staging_etl.py` intact (retaining its base-pull watermark deduplication fence, resolving formal market amendments over base transfers, excluding CANCELLED_TEST rows, and normalizing kWh to MWh) to obtain 2,191 clean historical days per district (2021-01-01 to 2026-12-31) and 366 contracted days for leap year 2028.
2. Compute the hurried ISO-week loss template on 2024-2026 (`Aurland` {R['E1_hurried_iso']['Aurland']:.1f}, `Gloppen` {R['E1_hurried_iso']['Gloppen']:.1f}, `Norddal` {R['E1_hurried_iso']['Norddal']:.1f}, `Stryn` {R['E1_hurried_iso']['Stryn']:.1f}, `Sunnylven` {R['E1_hurried_iso']['Sunnylven']:.1f}, `Volda` {R['E1_hurried_iso']['Volda']:.1f} MWh) and the smooth Gregorian Fourier-6 spline on raw losses (`Aurland` {R['E1_rigorous_spline']['Aurland']:.1f}, `Norddal` {R['E1_rigorous_spline']['Norddal']:.1f} MWh). Both fail the held-out 2026 pulse-day cross-check F1 (`{F['F1']['iso_week']:.4f}` and `{F['F1']['smooth_cal']:.4f}` mean relative error vs `{F['F1']['golden']:.4f}` for the deconvolved quadratic model) because 2026 includes ISO week 53 and 2028 is a leap year shifting Gregorian maritime campaigns by two to three weekdays against weekday residential base load.
3. For each district across 2021-2026, regress daily feeder load on weekday indicators, four annual Fourier harmonics (`cos` and `sin` of `2*pi*h*doy/365.25` for `h=1..4`), weekend-by-season interactions (`weekend * cos(2*pi*doy/365.25)` and `weekend * sin(2*pi*doy/365.25)`), and daily maritime berth tonnage to separate weekday-anchored base demand from calendar-date dispatch load (preserving residual load variance), then fit the district quadratic resistive loss curve (`loss = beta*L + alpha*L^2`) via OLS.
4. Evaluate the fitted load and quadratic loss equations across all 366 days of 2028 using exact 2028 Gregorian weekdays and scheduled 2028 berth tonnage from `fjord_maritime_contracts_2028.csv`, including the daily weather load variance Jensen term `alpha*sigma^2` where `sigma^2` is the unbiased OLS residual variance `RSS / (n - p)` from the first-stage load regression.
5. Result: 2028 technical line losses E1 are Aurland {E1['Aurland']:.1f} MWh (band {B1['Aurland'][0]:.1f} to {B1['Aurland'][1]:.1f}), Gloppen {E1['Gloppen']:.1f} MWh ({B1['Gloppen'][0]:.1f} to {B1['Gloppen'][1]:.1f}), Norddal {E1['Norddal']:.1f} MWh ({B1['Norddal'][0]:.1f} to {B1['Norddal'][1]:.1f}), Stryn {E1['Stryn']:.1f} MWh ({B1['Stryn'][0]:.1f} to {B1['Stryn'][1]:.1f}), Sunnylven {E1['Sunnylven']:.1f} MWh ({B1['Sunnylven'][0]:.1f} to {B1['Sunnylven'][1]:.1f}), and Volda {E1['Volda']:.1f} MWh ({B1['Volda'][0]:.1f} to {B1['Volda'][1]:.1f}).

### Independent step 2: 2028 unbilled revenue-meter CT harmonic-drift losses by district

1. Ingest `ci_meter_monthly_reconciliation_2023_2026.csv`, `ct_calibration_field_register_2023_2026.csv`, and `calibration_schedule_2028.csv` through `nordfjord_elhub_staging_etl.py` intact, restricting to the 420 active 2028 meters (70 per district, 20,160 balanced meter-months across 2023-01 to 2026-12).
2. Reconstruct each meter's exact integer months elapsed since its prior CT calibration (`tau`) from `last_pre2023_cal_date` and completed calibration visits in `ct_calibration_field_register_2023_2026.csv`, resetting `tau` to 0 at every completed visit. Carrying 2026 trailing discrepancies flat (`Gloppen` {R['E2_hurried_trailing']['Gloppen']:.1f}, `Stryn` {R['E2_hurried_trailing']['Stryn']:.1f} MWh) or fitting district-month demeaned cross-sectional OLS without meter fixed effects (`gammas`: EV_FAST_HUB {P['gammas_cross_sectional']['EV_FAST_HUB']:.5f}, AQUA_INVERTER {P['gammas_cross_sectional']['AQUA_INVERTER']:.5f}, COMMERCIAL_HV {P['gammas_cross_sectional']['COMMERCIAL_HV']:.5f} /mo; `Gloppen` {R['E2_one_fact_cs28']['Gloppen']:.1f} MWh) fails the historical calibration-reset drop cross-check F2 (`{F['F2']['trailing_flat']:.4f}` and `{F['F2']['cross_sectional']:.4f}` error vs `{F['F2']['golden']:.4f}` for within-meter TWFE) because persistent sub-bus meter offsets confound cross-sectional age and recent 2026 calibrations in Gloppen invert against Q1-2028 resets in Stryn.
3. Fit fractional monthly discrepancy (`discrepancy_mwh / billed_mwh`) on elapsed months since reset interacted with harmonic class using exact two-way within-meter and district-month fixed effects, recovering per-month harmonic drift rates EV_FAST_HUB {P['gammas_twfe']['EV_FAST_HUB']:.5f}, AQUA_INVERTER {P['gammas_twfe']['AQUA_INVERTER']:.5f}, and COMMERCIAL_HV {P['gammas_twfe']['COMMERCIAL_HV']:.5f}.
4. Replay all 420 active meters month-by-month through the 2027 Elhub migration calibration moratorium (+12 months with zero field calibrations per Protocol NK-2028-B4) and all twelve months of 2028, resetting `tau` to 0 on each meter's scheduled 2028 calibration month in `calibration_schedule_2028.csv`, and multiply by each meter's 2023-2026 seasonal monthly billed throughput.
5. Result: 2028 unbilled revenue-meter harmonic-drift losses E2 are Aurland {E2['Aurland']:.1f} MWh (band {B2['Aurland'][0]:.1f} to {B2['Aurland'][1]:.1f}), Gloppen {E2['Gloppen']:.1f} MWh ({B2['Gloppen'][0]:.1f} to {B2['Gloppen'][1]:.1f}), Norddal {E2['Norddal']:.1f} MWh ({B2['Norddal'][0]:.1f} to {B2['Norddal'][1]:.1f}), Stryn {E2['Stryn']:.1f} MWh ({B2['Stryn'][0]:.1f} to {B2['Stryn'][1]:.1f}), Sunnylven {E2['Sunnylven']:.1f} MWh ({B2['Sunnylven'][0]:.1f} to {B2['Sunnylven'][1]:.1f}), and Volda {E2['Volda']:.1f} MWh ({B2['Volda'][0]:.1f} to {B2['Volda'][1]:.1f}).

### Independent step 3: 2028 15-minute settlement imbalance overshoot exposure by district

1. Ingest `hourly_imbalance_settlement_2025_2026.csv` (17,520 hourly observations per district) and `substation_pq_5min_samples_2025_2026.csv` (72 complete 24-hour 5-minute PQ monitoring campaigns per district) through `nordfjord_elhub_staging_etl.py` intact.
2. Evaluating overshoot directly at 60-minute hourly grain (`Sunnylven` {R['E3_direct_hourly']['Sunnylven']:.1f}, `Volda` {R['E3_direct_hourly']['Volda']:.1f} MWh), applying textbook i.i.d. sqrt(4) = 2.0 variance scaling (`Sunnylven` {R['E3_hurried_iid2']['Sunnylven']:.1f}, `Volda` {R['E3_hurried_iid2']['Volda']:.1f} MWh), downscaling hourly autocorrelation via continuous-time OU (`Sunnylven` {R['E3_rigorous_ou']['Sunnylven']:.1f}, `Volda` {R['E3_rigorous_ou']['Volda']:.1f} MWh), or pooling a single network PQ support ratio (`kappa_pooled` = {P['kappa_pooled']:.3f}; `Sunnylven` {R['E3_one_fact_pooled']['Sunnylven']:.1f}, `Volda` {R['E3_one_fact_pooled']['Volda']:.1f} MWh) all fail the PQ 15-minute 1.5-SD tail reproduction cross-check F3 (`{F['F3']['hourly_direct']:.4f}` hourly, `{F['F3']['iid_sqrt4']:.4f}` iid, `{F['F3']['ou_rig']:.4f}` OU, `{F['F3']['pooled_kappa']:.4f}` pooled vs `{F['F3']['golden']:.4f}` district-specific PQ support).
3. For each district, remove each 24-hour campaign's mean and the district's 5-minute time-of-day diurnal profile from `substation_pq_5min_samples_2025_2026.csv`, aggregate residuals into exact 15-minute (3-slot) and 60-minute (12-slot) blocks, and compute the empirical 15-min/60-min variance support ratio `kappa = SD(15-min) / SD(60-min)` using sample `ddof=1` PQ SDs: Aurland {P['kappas_pq']['Aurland']:.3f}, Gloppen {P['kappas_pq']['Gloppen']:.3f}, Norddal {P['kappas_pq']['Norddal']:.3f}, Stryn {P['kappas_pq']['Stryn']:.3f}, Sunnylven {P['kappas_pq']['Sunnylven']:.3f}, and Volda {P['kappas_pq']['Volda']:.3f}.
4. Integrate `0.25 * 35,136 * E[max(0, X_15 - B)]` under `X_15 ~ Normal(mu_hi, (kappa * sd_hi)^2)` using each district's observed 2025-2026 hourly mean imbalance `mu_hi` and sample `ddof=1` hourly standard deviation `sd_hi` from `hourly_imbalance_settlement_2025_2026.csv` against Schedule A tolerance bands B (`Aurland` 5.05, `Gloppen` 5.40, `Norddal` 4.45, `Stryn` 4.75, `Sunnylven` 6.05, `Volda` 3.65 MW).
5. Result: 2028 15-minute imbalance overshoot E3 is Aurland {E3['Aurland']:.1f} MWh (band {B3['Aurland'][0]:.1f} to {B3['Aurland'][1]:.1f}), Gloppen {E3['Gloppen']:.1f} MWh ({B3['Gloppen'][0]:.1f} to {B3['Gloppen'][1]:.1f}), Norddal {E3['Norddal']:.1f} MWh ({B3['Norddal'][0]:.1f} to {B3['Norddal'][1]:.1f}), Stryn {E3['Stryn']:.1f} MWh ({B3['Stryn'][0]:.1f} to {B3['Stryn'][1]:.1f}), Sunnylven {E3['Sunnylven']:.1f} MWh ({B3['Sunnylven'][0]:.1f} to {B3['Sunnylven'][1]:.1f}), and Volda {E3['Volda']:.1f} MWh ({B3['Volda'][0]:.1f} to {B3['Volda'][1]:.1f}).

### Combine

1. Summing `E1 + E2 + E3` per Protocol NK-2028-B4 Section 3.0 and comparing against Schedule A ceilings (`E_total <= C` certifies): Aurland {figs['total_golden']['Aurland']:.1f} vs {C['Aurland']:.1f} (+{figs['margin_golden']['Aurland']:.1f}, RESERVE_HOLD), Gloppen {figs['total_golden']['Gloppen']:.1f} vs {C['Gloppen']:.1f} (+{figs['margin_golden']['Gloppen']:.1f}, RESERVE_HOLD), Norddal {figs['total_golden']['Norddal']:.1f} vs {C['Norddal']:.1f} ({figs['margin_golden']['Norddal']:.1f}, CERTIFY), Stryn {figs['total_golden']['Stryn']:.1f} vs {C['Stryn']:.1f} ({figs['margin_golden']['Stryn']:.1f}, CERTIFY), Sunnylven {figs['total_golden']['Sunnylven']:.1f} vs {C['Sunnylven']:.1f} (+{figs['margin_golden']['Sunnylven']:.1f}, RESERVE_HOLD), and Volda {figs['total_golden']['Volda']:.1f} vs {C['Volda']:.1f} ({figs['margin_golden']['Volda']:.1f}, CERTIFY).
2. Independence verified by single-step drops: omitting Step 1 flips Aurland, Norddal, and Volda (certifying {', '.join(R['certified_drop_S1'])}); omitting Step 2 flips Aurland, Gloppen, and Stryn (certifying {', '.join(R['certified_drop_S2'])}); omitting Step 3 flips all six districts (certifying {', '.join(R['certified_drop_S3'])}); omitting all three inverts all six districts (certifying {', '.join(R['certified_reflex'])}).
3. All {figs['cartesian']['count']} Cartesian combinations of the 12 x 12 x 12 core variant batteries keep the exact golden certification call with zero flips (min margin {figs['cartesian']['min_worst_margin_mwh']:.1f} MWh on Volda); expanding Step 3 to include unbiased DF-corrected, additive-orthogonal, empirical-convolution, 2026-only, and hour-of-day heteroskedastic rivals also yields zero flips across all joint combinations (thinnest margin +{K['ext_single_step_aurland_margin_mwh']:.1f} MWh single-step and +{K['joint_all_rivals_aurland_margin_mwh']:.1f} MWh joint worst-case on Aurland).

## Alternative Answers / Paths

Valid routes:
1. Step 1 fitted on 2022-2026 with six Fourier harmonics and Huber robust quadratic loss regression yields Aurland {VA['V1_s1_2022_fourier6_huber']['Aurland']:.1f}, Gloppen {VA['V1_s1_2022_fourier6_huber']['Gloppen']:.1f}, Norddal {VA['V1_s1_2022_fourier6_huber']['Norddal']:.1f}, Stryn {VA['V1_s1_2022_fourier6_huber']['Stryn']:.1f}, Sunnylven {VA['V1_s1_2022_fourier6_huber']['Sunnylven']:.1f}, Volda {VA['V1_s1_2022_fourier6_huber']['Volda']:.1f} MWh (OLS with unconstrained intercept on 2021-2026 yields Aurland {VA['V2_s1_2021_fourier4_ols_int']['Aurland']:.1f}, Norddal {VA['V2_s1_2021_fourier4_ols_int']['Norddal']:.1f} MWh; same certification call).
2. Step 2 within-meter first-differences net of district-month means yields Aurland {VA['V3_s2_first_differences']['Aurland']:.1f}, Gloppen {VA['V3_s2_first_differences']['Gloppen']:.1f}, Norddal {VA['V3_s2_first_differences']['Norddal']:.1f}, Stryn {VA['V3_s2_first_differences']['Stryn']:.1f}, Sunnylven {VA['V3_s2_first_differences']['Sunnylven']:.1f}, Volda {VA['V3_s2_first_differences']['Volda']:.1f} MWh (throughput-weighted WLS TWFE on 2024-2026 yields Gloppen {VA['V4_s2_wls_2024_2026']['Gloppen']:.1f}, Stryn {VA['V4_s2_wls_2024_2026']['Stryn']:.1f} MWh; same certification call).
3. Step 3 Fourier-4 PQ diurnal detrending with empirical rescaled hourly residuals yields Aurland {VA['V5_s3_fourier4_empirical']['Aurland']:.1f}, Gloppen {VA['V5_s3_fourier4_empirical']['Gloppen']:.1f}, Sunnylven {VA['V5_s3_fourier4_empirical']['Sunnylven']:.1f}, Volda {VA['V5_s3_fourier4_empirical']['Volda']:.1f} MWh (median-detrended PQ ramps with Student-t df=40 yields Sunnylven {VA['V6_s3_median_student_t']['Sunnylven']:.1f}, Volda {VA['V6_s3_median_student_t']['Volda']:.1f} MWh; same certification call).
4. Step 3 additive orthogonal variance decomposition (`Var(X_60_hourly) + Var_unbiased(PQ_15 - PQ_60)`) yields Aurland {VA['V7_s3_additive_ortho_df']['Aurland']:.1f}, Gloppen {VA['V7_s3_additive_ortho_df']['Gloppen']:.1f}, Norddal {VA['V7_s3_additive_ortho_df']['Norddal']:.1f}, Stryn {VA['V7_s3_additive_ortho_df']['Stryn']:.1f}, Sunnylven {VA['V7_s3_additive_ortho_df']['Sunnylven']:.1f}, Volda {VA['V7_s3_additive_ortho_df']['Volda']:.1f} MWh (same certification call).
5. Step 3 exact non-parametric empirical convolution (`X_60_hourly + (PQ_15 - PQ_60)`, achieving F3 = {K['f3_emp_convolve']:.4f}) yields Aurland {VA['V8_s3_emp_convolve']['Aurland']:.1f}, Gloppen {VA['V8_s3_emp_convolve']['Gloppen']:.1f}, Norddal {VA['V8_s3_emp_convolve']['Norddal']:.1f}, Stryn {VA['V8_s3_emp_convolve']['Stryn']:.1f}, Sunnylven {VA['V8_s3_emp_convolve']['Sunnylven']:.1f}, Volda {VA['V8_s3_emp_convolve']['Volda']:.1f} MWh (same certification call).
6. Step 3 ANOVA degrees-of-freedom corrected support ratio (`71*23` df for 60-min and `71*96` df for intra-hour PQ residuals) yields Aurland {VA['V9_s3_dfcorr_ratio']['Aurland']:.1f}, Gloppen {VA['V9_s3_dfcorr_ratio']['Gloppen']:.1f}, Norddal {VA['V9_s3_dfcorr_ratio']['Norddal']:.1f}, Stryn {VA['V9_s3_dfcorr_ratio']['Stryn']:.1f}, Sunnylven {VA['V9_s3_dfcorr_ratio']['Sunnylven']:.1f}, Volda {VA['V9_s3_dfcorr_ratio']['Volda']:.1f} MWh (same certification call).

Tempting wrong approaches:
1. Legacy ISO-week loss template + 2026 trailing meter discrepancy + textbook i.i.d. sqrt(4) 15-minute imbalance scaling (reflex route) yields Aurland {R['total_reflex']['Aurland']:.1f}, Gloppen {R['total_reflex']['Gloppen']:.1f}, Norddal {R['total_reflex']['Norddal']:.1f}, Stryn {R['total_reflex']['Stryn']:.1f}, Sunnylven {R['total_reflex']['Sunnylven']:.1f}, Volda {R['total_reflex']['Volda']:.1f} MWh, certifying {', '.join(R['certified_reflex'])} and inverting all six districts. Ruled out by Protocol NK-2028-B4 Section 5.1 ("estimates shall rest on the specification that best reproduces historical out-of-sample cross-check diagnostics across the archived operating periods") because its closed-archive cross-check error is {F['composite']['reflex']:.4f} vs {F['composite']['golden']:.4f} ({K['reflex_error_ratio']}x worse across F1, F2, and F3).
2. Smooth Gregorian Fourier-6 plus day-of-week spline on daily losses + district-month demeaned cross-sectional OLS on meter calibration age without meter fixed effects and without 2028 reset replay + continuous-time OU hourly autocorrelation downscaling yields Aurland {R['total_rigorous']['Aurland']:.1f}, Gloppen {R['total_rigorous']['Gloppen']:.1f}, Norddal {R['total_rigorous']['Norddal']:.1f}, Stryn {R['total_rigorous']['Stryn']:.1f}, Sunnylven {R['total_rigorous']['Sunnylven']:.1f}, Volda {R['total_rigorous']['Volda']:.1f} MWh, certifying {', '.join(R['certified_rigorous'])} and inverting all six districts. Ruled out by Protocol NK-2028-B4 Section 5.1 and standard panel/support econometrics because its closed-archive cross-check error is {F['composite']['rigorous']:.4f} vs {F['composite']['golden']:.4f} ({K['rigorous_error_ratio']}x worse, with F3 OU error {F['F3']['ou_rig']:.4f}).
"""
    with open(os.path.join(TASK_DIR, "submission.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(sub_text)
    print("Wrote 3 golden deliverables, golden.zip, and submission.md cleanly.")


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        figs = json.load(fh)
    build_goldens_and_submission(figs)


if __name__ == "__main__":
    main()
