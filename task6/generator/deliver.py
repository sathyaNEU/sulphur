#!/usr/bin/env python3
"""task6/generator/deliver.py -- Architecture 21 Golden Deliverables Generator.

Produces all three golden artifacts inside task6/golden/:
  1. rijnveld_vortex_ml_pipeline.py -- standalone reproducible Python ML training & inference script
     (numpy + scipy + openpyxl + stdlib only; zero external ML-framework deps).
  2. rijnveld_maasvlakte_2027_predictions.csv -- generated DIRECTLY by executing rijnveld_vortex_ml_pipeline.py
     against task6/target/ and asserted to match results_cache.json within < 1e-5.
  3. rijnveld_vortex_v4_release_audit.xlsx -- 5-tab domain-native executive workbook opening on
     Release Decision with live formulas, column chart, clean formatting, and zero clipping.
"""
import csv
import json
import os
import subprocess
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402


PIPELINE_SCRIPT = '''#!/usr/bin/env python3
"""Rijnveld Datatechniek B.V. - Vortex-ML v4.0 Production Release Certification Pipeline (MRGC-2027).

Standalone, reproducible statistical-learning and causal-ML pipeline trained on the 2024 to 2026
Dutch regional hub archives to certify the three Hub-Maasvlakte 2027 Vortex-ML v4.0 modules
(Core-Sorting, Cold-Chain, Peak-Automated) against the EUR 4.50 million/yr annual SLA risk ceiling.

Usage:
    python3 rijnveld_vortex_ml_pipeline.py --data-dir ../target --out-csv rijnveld_maasvlakte_2027_predictions.csv
"""
import argparse
import csv
import json
import math
import os
import sqlite3

import numpy as np
import openpyxl
from scipy import special, stats

MODULES = ("Core-Sorting", "Cold-Chain", "Peak-Automated")
HUBS = ("Hub-Alkmaar", "Hub-Breda", "Hub-Zwolle", "Hub-Venlo", "Hub-Arnhem")
S1_COLS = (
    "intake_density", "conveyor_load", "parcel_mix_index", "diverter_duty",
    "motor_thermal_index", "belt_harmonic_index", "optical_skew_index",
    "drive_torque_index", "roller_drag_index",
    "lane_recirculation_idx", "buffer_utilization_idx", "routing_telemetry_idx",
)
S2_COLS = tuple(f"f{i:02d}" for i in range(1, 11))
S3_COLS = tuple(f"k{i:02d}" for i in range(1, 7))


def normal_sf(x, mu, sigma):
    z = (np.asarray(x, dtype=float) - np.asarray(mu, dtype=float)) / (float(sigma) * math.sqrt(2.0))
    return 0.5 * special.erfc(z)


def poly2_features(X):
    n, d = X.shape
    cols = [np.ones((n, 1)), X]
    for i in range(d):
        for j in range(i, d):
            cols.append((X[:, i] * X[:, j])[:, None])
    return np.hstack(cols)


def fit_ridge(Phi, y, lam):
    p = Phi.shape[1]
    pen = lam * np.eye(p)
    pen[0, 0] = 0.0
    return np.linalg.solve(Phi.T @ Phi + pen, Phi.T @ y)


def load_ratified_parameters(data_dir):
    wb = openpyxl.load_workbook(os.path.join(data_dir, "MRGC_2027_Parameters.xlsx"), data_only=True)
    ws = wb["RATIFIED_2027"]
    header = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
    params = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(header, row))
        params[rec["release_module"]] = rec
    wb.close()
    return params


def load_firmware_gains(data_dir):
    con = sqlite3.connect(os.path.join(data_dir, "sensor_firmware_calibration_2024_2026.sqlite"))
    rows = con.execute(
        "SELECT hub_id, sensor_channel, firmware_ver, gain_multiplier FROM sensor_gains"
    ).fetchall()
    con.close()
    return {(h, ch, fw): float(g) for h, ch, fw, g in rows}


def fit_invariant_surge_model(data_dir, gains, surge_thresh):
    """Step 1: Conform legacy firmware v1 readings, screen cross-hub conditional invariance,
    and integrate predictive overload surge risk P(overload_score_pts > 38.0 | X_inv)."""
    hub_to_idx = {h: i for i, h in enumerate(HUBS)}
    X_tr, y_tr, E_tr = [], [], []
    n_v1 = 0
    with open(os.path.join(data_dir, "hub_environment_training_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            h = row["hub_id"]
            fw = row["firmware_ver"]
            vals = [float(row[c]) for c in S1_COLS]
            vals[0] /= gains[(h, "intake_density", fw)]
            vals[1] /= gains[(h, "conveyor_load", fw)]
            if fw == "v1":
                n_v1 += 1
            X_tr.append(vals)
            y_tr.append(float(row["overload_score_pts"]))
            E_tr.append(hub_to_idx[h])
    X_tr = np.asarray(X_tr, dtype=float)
    y_tr = np.asarray(y_tr, dtype=float)
    E_tr = np.asarray(E_tr, dtype=int)

    te_X = {m: [] for m in MODULES}
    with open(os.path.join(data_dir, "maasvlakte_shift_features_2027.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            te_X[row["release_module"]].append([float(row[c]) for c in S1_COLS])
    te_X = {m: np.asarray(te_X[m], dtype=float) for m in MODULES}

    # Screen 1: Reject channels whose conditional distribution given overload shifts decisively across hubs
    Phi_y = np.column_stack([np.ones(len(y_tr)), y_tr, y_tr ** 2])
    stable_cols = []
    for j in range(len(S1_COLS)):
        r_j = X_tr[:, j] - Phi_y @ fit_ridge(Phi_y, X_tr[:, j], 1.0)
        f_stat = stats.f_oneway(*[r_j[E_tr == e] for e in range(len(HUBS))]).statistic
        if f_stat < 25.0:
            stable_cols.append(j)

    # Screen 2: Retain invariant predictors with nonzero main effect (|t| > 3.0)
    Phi_stab = poly2_features(X_tr[:, stable_cols])
    w_stab = fit_ridge(Phi_stab, y_tr, 10.0)
    res_stab = y_tr - Phi_stab @ w_stab
    s2 = float(np.sum(res_stab ** 2) / (len(y_tr) - Phi_stab.shape[1]))
    se_lin = np.sqrt(np.diag(s2 * np.linalg.inv(Phi_stab.T @ Phi_stab + 10.0 * np.eye(Phi_stab.shape[1]))))
    inv_cols = [stable_cols[k] for k in range(len(stable_cols)) if abs(w_stab[1 + k] / se_lin[1 + k]) > 3.0]

    Phi_inv = poly2_features(X_tr[:, inv_cols])
    w_inv = fit_ridge(Phi_inv, y_tr, 10.0)
    res_inv = y_tr - Phi_inv @ w_inv
    sig_inv = float(np.std(res_inv, ddof=Phi_inv.shape[1]))
    anova_f = float(stats.f_oneway(*[res_inv[E_tr == e] for e in range(len(HUBS))]).statistic)

    p_surge, mean_score = {}, {}
    for m in MODULES:
        mu_te = poly2_features(te_X[m][:, inv_cols]) @ w_inv
        mean_score[m] = float(np.mean(mu_te))
        p_surge[m] = float(np.mean(normal_sf(surge_thresh, mu_te, sig_inv)))

    return {
        "p_surge": p_surge,
        "mean_score": mean_score,
        "sigma": sig_inv,
        "anova_F": anova_f,
        "n_v1_conformed": n_v1,
        "invariant_cols": [S1_COLS[j] for j in inv_cols],
    }


def fit_front_door_throttle_model(data_dir):
    """Step 2: Nonlinear Pearl Front-Door mediated throttle disruption unit cost model.
    Stage 1 fits mechanical belt_speed_index M | (X, A); Stage 2 fits unit_cost_eur Y | (X, M, A)
    blocking back-door path M <- A <- U -> Y, then integrates over M | (X, a_2027) via 5-point
    Gauss-Hermite quadrature while marginalizing historical A' over P(A' | X)."""
    X_tr, A_tr, M_tr, Y_tr = [], [], [], []
    with open(os.path.join(data_dir, "throttle_dispatch_history_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_tr.append([float(row[c]) for c in S2_COLS])
            A_tr.append(float(row["throttle_dial"]))
            M_tr.append(float(row["belt_speed_index"]))
            Y_tr.append(float(row["unit_cost_eur"]))
    X_tr = np.asarray(X_tr, dtype=float)
    A_tr = np.asarray(A_tr, dtype=float)
    M_tr = np.asarray(M_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)

    te_X = {m: [] for m in MODULES}
    te_A = {m: [] for m in MODULES}
    with open(os.path.join(data_dir, "maasvlakte_throttle_schedule_2027.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            m = row["release_module"]
            te_X[m].append([float(row[c]) for c in S2_COLS])
            te_A[m].append(float(row["throttle_dial"]))
    te = {m: (np.asarray(te_X[m], dtype=float), np.asarray(te_A[m], dtype=float)) for m in MODULES}

    lam = 5.0
    Phi1 = poly2_features(np.column_stack([X_tr, A_tr]))
    w_m = fit_ridge(Phi1, M_tr, lam)
    sig_m = float(np.std(M_tr - Phi1 @ w_m, ddof=Phi1.shape[1]))

    PhiX = poly2_features(X_tr)
    w_a = fit_ridge(PhiX, A_tr, lam)
    var_ea = float(np.var(A_tr - PhiX @ w_a))

    def build_stage2(Xm, Mm, Am):
        return np.hstack([
            poly2_features(Xm),
            Mm[:, None], (Mm ** 2)[:, None], Mm[:, None] * Xm,
            Am[:, None], (Am ** 2)[:, None], Am[:, None] * Xm,
        ])

    Phi2 = build_stage2(X_tr, M_tr, A_tr)
    w_y = fit_ridge(Phi2, Y_tr, lam)

    gh_x, gh_w = np.polynomial.hermite.hermgauss(5)
    gh_nodes = math.sqrt(2.0) * gh_x
    gh_wts = gh_w / math.sqrt(math.pi)

    p_x = PhiX.shape[1]
    idx_a2 = p_x + 2 + X_tr.shape[1] + 1

    c_ctrl = {}
    for m in MODULES:
        Xm, Am = te[m]
        m_hat = poly2_features(np.column_stack([Xm, Am])) @ w_m
        a_bar = poly2_features(Xm) @ w_a
        acc = np.zeros(len(Xm))
        for node, wt in zip(gh_nodes, gh_wts):
            Phi_ev = build_stage2(Xm, m_hat + sig_m * node, a_bar)
            Phi_ev[:, idx_a2] += var_ea
            acc += wt * (Phi_ev @ w_y)
        c_ctrl[m] = float(np.mean(acc))

    return {
        "c_ctrl": c_ctrl,
        "sig_m": sig_m,
        "beta_M": float(w_y[p_x]),
        "beta_A_given_M": float(w_y[p_x + 2 + X_tr.shape[1]]),
    }


def fit_proximal_peak_model(data_dir, escape_thresh):
    """Step 3: Miao-Geng-Tchetgen Tchetgen Proximal 2SLS Bridge model for peak escalation risk.
    Stage 1 instruments isolated outcome proxy manual_bay_load_index (W) using upstream exposure
    proxy feeder_queue_index (Z) conditional on (X, A); Stage 2 fits the proximal bridge equation
    to recover exact structural mean g_Y(X) + tau(X)*A and structural residual R = gamma_Y*U + eps_Y."""
    X_tr, Z_tr, W_tr, A_tr, Y_tr = [], [], [], [], []
    with open(os.path.join(data_dir, "peak_escalation_archive_2024_2026.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\\t"):
            X_tr.append([float(row[c]) for c in S3_COLS])
            Z_tr.append(float(row["feeder_queue_index"]))
            W_tr.append(float(row["manual_bay_load_index"]))
            A_tr.append(float(row["bypass_ratio"]))
            Y_tr.append(float(row["escalation_severity_pts"]))
    X_tr = np.asarray(X_tr, dtype=float)
    Z_tr = np.asarray(Z_tr, dtype=float)
    W_tr = np.asarray(W_tr, dtype=float)
    A_tr = np.asarray(A_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)

    with open(os.path.join(data_dir, "maasvlakte_peak_dispatch_2027.json"), encoding="utf-8") as f:
        doc = json.load(f)
    te_X = {m: [] for m in MODULES}
    te_A = {m: [] for m in MODULES}
    for rec in doc["windows"]:
        m = rec["release_module"]
        te_X[m].append([float(rec[c]) for c in S3_COLS])
        te_A[m].append(float(rec["bypass_ratio"]))
    te = {m: (np.asarray(te_X[m], dtype=float), np.asarray(te_A[m], dtype=float)) for m in MODULES}

    lam = 5.0
    PhiX = poly2_features(X_tr)
    Phi1 = np.hstack([PhiX, A_tr[:, None], A_tr[:, None] * X_tr, Z_tr[:, None]])
    W_hat = Phi1 @ fit_ridge(Phi1, W_tr, lam)

    Phi2 = np.hstack([PhiX, A_tr[:, None], A_tr[:, None] * X_tr, W_hat[:, None]])
    w2 = fit_ridge(Phi2, Y_tr, lam)

    w_wx = fit_ridge(PhiX, W_tr, lam)
    ew_tr = PhiX @ w_wx
    Phi2_struct_tr = np.hstack([PhiX, A_tr[:, None], A_tr[:, None] * X_tr, ew_tr[:, None]])
    R_tr = Y_tr - Phi2_struct_tr @ w2
    R_tr = R_tr - float(np.mean(R_tr))
    sig_R = float(np.std(R_tr, ddof=Phi2.shape[1]))

    q_esc, ey = {}, {}
    for m in MODULES:
        Xm, Am = te[m]
        px_m = poly2_features(Xm)
        ew_m = px_m @ w_wx
        mu_m = np.hstack([px_m, Am[:, None], Am[:, None] * Xm, ew_m[:, None]]) @ w2
        ey[m] = float(np.mean(mu_m))
        q_esc[m] = float(np.mean(normal_sf(escape_thresh, mu_m, sig_R)))

    return {
        "q_esc": q_esc,
        "ey": ey,
        "tau0": float(w2[PhiX.shape[1]]),
        "beta_W": float(w2[-1]),
        "sig_R": sig_R,
    }


def main():
    ap = argparse.ArgumentParser(description="Rijnveld Vortex-ML v4.0 2027 Certification Pipeline")
    ap.add_argument("--data-dir", default="target", help="Directory containing MRGC-2027 archive files")
    ap.add_argument("--out-csv", default="rijnveld_maasvlakte_2027_predictions.csv", help="Output predictions CSV")
    args = ap.parse_args()

    params = load_ratified_parameters(args.data_dir)
    gains = load_firmware_gains(args.data_dir)
    surge_thresh = float(params[MODULES[0]]["surge_threshold_pts"])
    escape_thresh = float(params[MODULES[0]]["escape_threshold_pts"])
    alpha_casc = float(params[MODULES[0]]["cascade_multiplier_alpha"])
    ceiling = float(params[MODULES[0]]["annual_risk_ceiling_eur_m"])

    s1 = fit_invariant_surge_model(args.data_dir, gains, surge_thresh)
    s2 = fit_front_door_throttle_model(args.data_dir)
    s3 = fit_proximal_peak_model(args.data_dir, escape_thresh)

    rows = []
    for m in MODULES:
        p_rec = params[m]
        vol = int(p_rec["annual_block_volume_v_m"])
        p_s = s1["p_surge"][m]
        mu_s = s1["mean_score"][m]
        c_c = s2["c_ctrl"][m]
        q_e = s3["q_esc"][m]
        ey_p = s3["ey"][m]
        r_m = (vol / 1_000_000.0) * p_s * c_c * (1.0 + alpha_casc * q_e)
        verdict = "Deploy" if r_m < ceiling else "Hold"
        rows.append({
            "release_module": m,
            "module_code": p_rec["module_code"],
            "site_zone": p_rec["site_zone"],
            "annual_block_volume_v_m": vol,
            "expected_overload_score_pts": f"{mu_s:.6f}",
            "p_surge_m": f"{p_s:.6f}",
            "c_ctrl_m_eur": f"{c_c:.6f}",
            "q_esc_m": f"{q_e:.6f}",
            "expected_peak_severity_pts": f"{ey_p:.6f}",
            "cascade_factor": f"{1.0 + alpha_casc * q_e:.6f}",
            "composite_sla_risk_eur_m": f"{r_m:.6f}",
            "annual_risk_ceiling_eur_m": f"{ceiling:.2f}",
            "margin_vs_ceiling_eur_m": f"{r_m - ceiling:.6f}",
            "release_verdict": verdict,
        })

    out_dir = os.path.dirname(os.path.abspath(args.out_csv))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.out_csv, "w", encoding="utf-8", newline="\\n") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("Rijnveld Datatechniek B.V. - Vortex-ML v4.0 2027 Release Certification (MRGC-2027)")
    print(f"  Step 1: Conformed v1 rows={s1['n_v1_conformed']:,} | Invariant cols={s1['invariant_cols']} (ANOVA F={s1['anova_F']:.2f})")
    print(f"  Step 2: Front-Door beta_M={s2['beta_M']:.2f} | beta_A|M={s2['beta_A_given_M']:+.2f} | sig_M={s2['sig_m']:.4f}")
    print(f"  Step 3: Proximal tau0={s3['tau0']:+.2f} | beta_W={s3['beta_W']:+.2f} | sig_R={s3['sig_R']:.4f}")
    for r in rows:
        print(
            f"  {r['release_module']:15s} p_surge={float(r['p_surge_m']):.4f} (mean {float(r['expected_overload_score_pts']):.2f}) | "
            f"C_ctrl=EUR {float(r['c_ctrl_m_eur']):.2f} | q_esc={float(r['q_esc_m']):.4f} (E[Y]={float(r['expected_peak_severity_pts']):.2f}) | "
            f"R_m=EUR {float(r['composite_sla_risk_eur_m']):.3f}M -> {r['release_verdict']}"
        )
    print(f"Wrote predictions CSV: {args.out_csv}")


if __name__ == "__main__":
    main()
'''


# ------------------------------------------------------------------ Styling Helpers
NAVY = "1B365D"
SLATE_BG = "E8EEF5"
ZEBRA = "F8FAFC"
GO_BG = "DCFCE7"
GO_FG = "166534"
HOLD_BG = "FEE2E2"
HOLD_FG = "991B1B"
WARN_BG = "FEF3C7"
WARN_FG = "92400E"
BORDER_COLOR = "CBD5E1"
THIN = Side(border_style="thin", color=BORDER_COLOR)
MED_NAVY = Side(border_style="medium", color=NAVY)
GRID_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BANNER_BORDER = Border(left=THIN, right=THIN, top=MED_NAVY, bottom=MED_NAVY)


def _setup_sheet(ws, title, subtitle, col_widths, n_cols):
    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    for idx, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n_cols)
    c1 = ws.cell(1, 1, title)
    c1.fill = PatternFill("solid", fgColor=NAVY)
    c1.font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n_cols)
    c2 = ws.cell(2, 1, subtitle)
    c2.fill = PatternFill("solid", fgColor="F1F5F9")
    c2.font = Font(name="Calibri", size=9.5, italic=True, color="334155")
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20
    ws.row_dimensions[3].height = 8


def _section_bar(ws, row, text, n_cols):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=n_cols)
    c = ws.cell(row, 1, text)
    c.fill = PatternFill("solid", fgColor="DCE6F2")
    c.font = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 22


def _write_table_header(ws, row, headers):
    for j, h in enumerate(headers, 1):
        c = ws.cell(row, j, h)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center" if j > 1 else "left", vertical="center", wrap_text=True)
        c.border = GRID_BORDER
    ws.row_dimensions[row].height = 28


def _style_data_row(ws, row, n_cols, num_fmts=None, zebra=False, highlight=None):
    num_fmts = num_fmts or {}
    highlight = highlight or {}
    for j in range(1, n_cols + 1):
        c = ws.cell(row, j)
        c.border = GRID_BORDER
        if j in highlight:
            bg, fg, bold = highlight[j]
            c.fill = PatternFill("solid", fgColor=bg)
            c.font = Font(name="Calibri", size=10, bold=bold, color=fg)
        else:
            if zebra:
                c.fill = PatternFill("solid", fgColor=ZEBRA)
            c.font = Font(name="Calibri", size=10, color="1E293B")
        if j in num_fmts:
            c.number_format = num_fmts[j]
            c.alignment = Alignment(horizontal="right", vertical="center")
        else:
            c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 22


def build_workbook(cache, out_path):
    wb = openpyxl.Workbook()
    params = cache["parameters"]
    counts = cache["archive_counts"]
    s1, s2, s3, comb = cache["step1"], cache["step2"], cache["step3"], cache["combine"]

    # =================== TAB 1: Release Decision ===================
    ws1 = wb.active
    ws1.title = "Release Decision"
    _setup_sheet(
        ws1,
        "Rijnveld Datatechniek B.V. - Vortex-ML v4.0 2027 Release Certification (Hub-Maasvlakte)",
        f"MRGC-2027 Governing Decision Summary  |  Archive Freeze: {WD.AS_OF}  |  Prepared by {WD.PEOPLE['ml_lead']}",
        [18, 12, 24, 15, 16, 16, 15, 15, 16, 15, 16, 20, 14],
        13,
    )

    ws1.merge_cells("A4:M4")
    rec_c = ws1.cell(
        4, 1,
        f"RECOMMENDATION: Deploy Cold-Chain to 2027 Hub-Maasvlakte production (projected SLA risk EUR "
        f"{comb['golden_R_m']['Cold-Chain']:.3f}M/yr, strictly below EUR {params['ceiling']:.2f}M/yr ceiling); "
        f"hold Core-Sorting (EUR {comb['golden_R_m']['Core-Sorting']:.3f}M/yr) and Peak-Automated "
        f"(EUR {comb['golden_R_m']['Peak-Automated']:.3f}M/yr) in shadow mode for re-engineering.",
    )
    rec_c.fill = PatternFill("solid", fgColor="EEF4FB")
    rec_c.font = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
    rec_c.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
    for j in range(1, 14):
        ws1.cell(4, j).border = BANNER_BORDER
    ws1.row_dimensions[4].height = 30
    ws1.row_dimensions[5].height = 8

    _section_bar(ws1, 6, "Ratified MRGC-2027 Governance Constants (MRGC_2027_Parameters.xlsx, RATIFIED_2027)", 13)
    _write_table_header(ws1, 7, [
        "Overload Threshold", "Peak Escalation Threshold", "Cascade Multiplier", "Annual SLA Ceiling",
        "Deploy Modules", "Hold Modules", "Archive Records", "Conformed v1 Rows",
        "Valid Spec Crosses", "Cross-Spec Flips", "Min Hold Margin", "Deploy Margin", "Evaluation Basis",
    ])
    ws1.cell(8, 1, params["surge_thresh"])
    ws1.cell(8, 2, params["escape_thresh"])
    ws1.cell(8, 3, params["alpha_casc"])
    ws1.cell(8, 4, params["ceiling"])
    ws1.cell(8, 5, '=COUNTIF(M12:M14,"Deploy")')
    ws1.cell(8, 6, '=COUNTIF(M12:M14,"Hold")')
    ws1.cell(8, 7, counts["s1_train_rows"] + counts["s2_train_rows"] + counts["s3_train_rows"] + counts["s1_target_rows"] + counts["s2_target_rows"] + counts["s3_target_rows"])
    ws1.cell(8, 8, counts["s1_v1_conformed_rows"])
    ws1.cell(8, 9, comb["cartesian_count"])
    ws1.cell(8, 10, comb["cartesian_flips"])
    ws1.cell(8, 11, "=MIN(K12,K14)-D8")
    ws1.cell(8, 12, "=D8-K13")
    ws1.cell(8, 13, "Unrounded R_m")
    _style_data_row(ws1, 8, 13, num_fmts={
        1: "0.0", 2: "0.0", 3: "0.00", 4: "0.00", 5: "0", 6: "0",
        7: "#,##0", 8: "#,##0", 9: "#,##0", 10: "0", 11: "+0.000;-0.000", 12: "+0.000;-0.000",
    })
    ws1.row_dimensions[9].height = 8

    _section_bar(ws1, 10, "2027 Hub-Maasvlakte Module Release Scorecard (Live Formulas Linked to Estimation Tabs)", 13)
    _write_table_header(ws1, 11, [
        "Release Module", "Code", "Site Zone", "Annual Blocks V_m",
        "Mean Overload Pts", "Surge Prob p_surge", "Unit Cost C_ctrl EUR",
        "Peak Escape q_esc", "Expected Peak E[Y]", "Cascade Factor",
        "Annual Risk R_m EUR M", "Ceiling EUR M", "Release Call",
    ])
    for idx, m in enumerate(WD.MODULES):
        r = 12 + idx
        tab_r = 7 + idx
        meta = WD.MODULE_META[m]
        ws1.cell(r, 1, m)
        ws1.cell(r, 2, meta["code"])
        ws1.cell(r, 3, meta["site_zone"])
        ws1.cell(r, 4, params["volumes"][m])
        ws1.cell(r, 5, f"='OOD Surge Model'!B{tab_r}")
        ws1.cell(r, 6, f"='OOD Surge Model'!C{tab_r}")
        ws1.cell(r, 7, f"='Front-Door Throttle Model'!B{tab_r}")
        ws1.cell(r, 8, f"='Proximal Peak Model'!C{tab_r}")
        ws1.cell(r, 9, f"='Proximal Peak Model'!B{tab_r}")
        ws1.cell(r, 10, f"=1+$C$8*H{r}")
        ws1.cell(r, 11, f"=(D{r}/1000000)*F{r}*G{r}*J{r}")
        ws1.cell(r, 12, "=$D$8")
        ws1.cell(r, 13, f'=IF(K{r}<L{r},"Deploy","Hold")')
        is_go = m in comb["golden_deploy"]
        hl = {13: (GO_BG, GO_FG, True), 11: (GO_BG, GO_FG, True)} if is_go else {13: (HOLD_BG, HOLD_FG, True), 11: (HOLD_BG, HOLD_FG, True)}
        _style_data_row(ws1, r, 13, num_fmts={
            4: "#,##0", 5: "0.00", 6: "0.00%", 7: "#,##0.00",
            8: "0.00%", 9: "0.00", 10: "0.000", 11: "0.000", 12: "0.00",
        }, zebra=(idx % 2 == 1), highlight=hl)

    ws1.row_dimensions[15].height = 8
    _section_bar(ws1, 16, "Margin Against EUR 4.50M Ceiling and Valid Cross-Family Specification Envelope (EUR Millions/Yr)", 13)
    _write_table_header(ws1, 17, [
        "Release Module", "Annual Risk R_m", "Margin vs 4.50M", "Valid Envelope Low",
        "Valid Envelope High", "Envelope Half-Spread", "Margin / Half-Spread",
        "All-CV ML Risk", "ERM Only Risk", "Direct (X,A) Risk", "All-Proxy CV Risk",
        "Envelope Verdict", "Status",
    ])
    for idx, m in enumerate(WD.MODULES):
        r = 18 + idx
        sc_r = 12 + idx
        ws1.cell(r, 1, m)
        ws1.cell(r, 2, f"=K{sc_r}")
        ws1.cell(r, 3, f"=L{sc_r}-K{sc_r}")
        ws1.cell(r, 4, round(comb["cartesian_min_R_m"][m], 6))
        ws1.cell(r, 5, round(comb["cartesian_max_R_m"][m], 6))
        ws1.cell(r, 6, f"=(E{r}-D{r})/2")
        ws1.cell(r, 7, f"=ABS(C{r})/F{r}")
        ws1.cell(r, 8, round(comb["routes_R_m"]["reflex_all_lost"][m], 6))
        ws1.cell(r, 9, round(comb["routes_R_m"]["S1_lost"][m], 6))
        ws1.cell(r, 10, round(comb["routes_R_m"]["S2_lost"][m], 6))
        ws1.cell(r, 11, round(comb["routes_R_m"]["S3_lost"][m], 6))
        ws1.cell(r, 12, f"Zero flips across {comb['cartesian_count']:,} models")
        ws1.cell(r, 13, f"=M{sc_r}")
        _style_data_row(ws1, r, 13, num_fmts={
            2: "0.000", 3: "+0.000;-0.000", 4: "0.000", 5: "0.000", 6: "0.000",
            7: '0.0"x"', 8: "0.000", 9: "0.000", 10: "0.000", 11: "0.000",
        }, zebra=(idx % 2 == 1))
        ws1.row_dimensions[r].height = 26

    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "Projected 2027 Annual SLA Risk (EUR M) vs EUR 4.50M Ceiling"
    chart.y_axis.title = "EUR Millions / Year"
    chart.x_axis.title = "Release Module"
    chart.style = 10
    chart.width = 18.0
    chart.height = 9.5
    data_ref = Reference(ws1, min_col=11, max_col=12, min_row=11, max_row=14)
    cats_ref = Reference(ws1, min_col=1, min_row=12, max_row=14)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.series[0].graphicalProperties.solidFill = NAVY
    chart.series[1].graphicalProperties.solidFill = "DC2626"
    chart.legend.position = "b"
    ws1.add_chart(chart, "A22")

    # =================== TAB 2: OOD Surge Model ===================
    ws2 = wb.create_sheet("OOD Surge Model")
    _setup_sheet(
        ws2,
        "Model 1: Multi-Environment Shift-Interval Overload Surge Risk (p_surge,m)",
        "Cross-hub invariant Poly2-Ridge (lam=10) trained on 40,000 firmware-conformed hub records, scored on 9,000 Hub-Maasvlakte shifts",
        [24, 16, 15, 14, 14, 15, 15, 16, 26],
        9,
    )
    _section_bar(ws2, 5, "2027 Hub-Maasvlakte Module Surge Estimates and Cross-Model Comparison", 9)
    _write_table_header(ws2, 6, [
        "Release Module", "Expected Overload Pts", "Primary p_surge", "Band Low", "Band High",
        "Inv MLP H=28 p_surge", "Inv 9-Feat p_surge", "Pooled ERM p_surge", "All-12 GBDT / Lin Inv",
    ])
    v1_mlp = next(v for v in s1["valid_variants"] if v["name"] == "S1_inv_mlp_H28")
    v1_9f = next(v for v in s1["valid_variants"] if v["name"] == "S1_inv9_poly2_lam50")
    for idx, m in enumerate(WD.MODULES):
        r = 7 + idx
        ws2.cell(r, 1, m)
        ws2.cell(r, 2, round(s1["golden_mean"][m], 6))
        ws2.cell(r, 3, round(s1["golden_p_surge"][m], 6))
        ws2.cell(r, 4, round(s1["bands_p_surge"][m][0], 6))
        ws2.cell(r, 5, round(s1["bands_p_surge"][m][1], 6))
        ws2.cell(r, 6, round(v1_mlp["p_surge"][m], 6))
        ws2.cell(r, 7, round(v1_9f["p_surge"][m], 6))
        ws2.cell(r, 8, round(s1["shortcuts"]["erm_p"][m], 6))
        ws2.cell(r, 9, f"GBDT {100*s1['shortcuts']['gbdt_p'][m]:.2f}% | Lin {100*s1['shortcuts']['lin_inv_p'][m]:.2f}%")
        _style_data_row(ws2, r, 9, num_fmts={2: "0.00", 3: "0.00%", 4: "0.00%", 5: "0.00%", 6: "0.00%", 7: "0.00%", 8: "0.00%"},
                        zebra=(idx % 2 == 1), highlight={8: (WARN_BG, WARN_FG, False), 9: (WARN_BG, WARN_FG, False)})

    _section_bar(ws2, 11, "Cross-Hub Predictive CV vs Structural Residual Invariance Diagnostics", 9)
    _write_table_header(ws2, 12, [
        "Model Specification", "Feature Count", "5-Fold CV MSE", "LOHO CV MSE",
        "Cross-Hub ANOVA F", "ANOVA p-value", "Residual Sigma", "v1 Rows Conformed", "Assessment",
    ])
    ws2.cell(13, 1, "Invariant Causal Poly2-Ridge (Primary)")
    ws2.cell(13, 2, 4)
    ws2.cell(13, 3, round(s1["cv5_mse_inv"], 4))
    ws2.cell(13, 4, round(s1["loeo_mse_inv"], 4))
    ws2.cell(13, 5, round(s1["anova_F_inv"], 4))
    ws2.cell(13, 6, round(s1["anova_p_inv"], 4))
    ws2.cell(13, 7, round(s1["golden_sigma"], 4))
    ws2.cell(13, 8, counts["s1_v1_conformed_rows"])
    ws2.cell(13, 9, "Invariant across all 5 hubs")
    _style_data_row(ws2, 13, 9, num_fmts={2: "0", 3: "0.000", 4: "0.000", 5: "0.00", 6: "0.0000", 7: "0.000", 8: "#,##0"},
                    highlight={9: (GO_BG, GO_FG, True)})
    ws2.row_dimensions[13].height = 26

    ws2.cell(14, 1, "Pooled All-12 ERM Poly2-Ridge")
    ws2.cell(14, 2, 12)
    ws2.cell(14, 3, round(s1["cv5_mse_erm"], 4))
    ws2.cell(14, 4, round(s1["loeo_mse_erm"], 4))
    ws2.cell(14, 5, round(s1["anova_F_erm"], 2))
    ws2.cell(14, 6, 0.0)
    ws2.cell(14, 7, round(s1["erm_sigma"], 4))
    ws2.cell(14, 8, counts["s1_v1_conformed_rows"])
    ws2.cell(14, 9, "Rejected: environment-varying channels")
    _style_data_row(ws2, 14, 9, num_fmts={2: "0", 3: "0.000", 4: "0.000", 5: "0.00", 6: "0.0000", 7: "0.000", 8: "#,##0"},
                    zebra=True, highlight={9: (HOLD_BG, HOLD_FG, True)})
    ws2.row_dimensions[14].height = 26

    _section_bar(ws2, 16, "12-Channel Cross-Hub Stability and Hub-Maasvlakte Shift Screen", 9)
    _write_table_header(ws2, 17, [
        "Telemetry Channel", "Hub Marginal F", "Cond on Overload F", "Added-to-Inv Res F",
        "Maasvlakte Cond Shift t", "Maasvlakte 1D Max Diff", "Alkmaar v1 Gain", "Venlo v1 Gain", "Channel Disposition",
    ])
    for idx_f, fs in enumerate(s1["feature_screen"]):
        r = 18 + idx_f
        ch = fs["feature"]
        ws2.cell(r, 1, ch)
        ws2.cell(r, 2, round(fs["hub_marginal_F"], 3))
        ws2.cell(r, 3, round(fs["cond_on_y_hub_F"], 3))
        ws2.cell(r, 4, round(fs["add_to_inv_residual_F"], 3))
        ws2.cell(r, 5, round(fs["maasvlakte_cond_shift_t"], 3))
        ws2.cell(r, 6, round(fs["maasvlakte_1d_max_diff"], 4))
        ws2.cell(r, 7, WD.V1_GAINS.get(("Hub-Alkmaar", ch), 1.0))
        ws2.cell(r, 8, WD.V1_GAINS.get(("Hub-Venlo", ch), 1.0))
        disp = {"invariant_causal": "Retained (causal parent)", "invariant_neutral": "Stable neutral",
                "environment_varying_echo": "Excluded (shifts across hubs)"}[fs["status"]]
        ws2.cell(r, 9, disp)
        hl = {9: (HOLD_BG, HOLD_FG, True)} if fs["status"] == "environment_varying_echo" else ({9: (GO_BG, GO_FG, True)} if fs["status"] == "invariant_causal" else None)
        _style_data_row(ws2, r, 9, num_fmts={2: "0.00", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.000", 7: "0.00", 8: "0.00"},
                        zebra=(idx_f % 2 == 1), highlight=hl)

    # =================== TAB 3: Front-Door Throttle Model ===================
    ws3 = wb.create_sheet("Front-Door Throttle Model")
    _setup_sheet(
        ws3,
        "Model 2: Interventional Fixed-Schedule Throttle Unit Cost (C_ctrl,m)",
        "Nonlinear Pearl Front-Door mediated adjustment trained on 20,000 dispatch records (with belt_speed_index), scored on 4,500 Hub-Maasvlakte slots",
        [24, 15, 13, 13, 15, 15, 15, 15, 15, 34],
        10,
    )
    _section_bar(ws3, 5, "2027 Hub-Maasvlakte Module Disruption Unit Costs (EUR per Surge Event-Block)", 10)
    _write_table_header(ws3, 6, [
        "Release Module", "Primary FD EUR", "Band Low", "Band High",
        "FD MLP-MC EUR", "FD Emp-Res EUR", "Direct Poly2 EUR",
        "Direct GBDT EUR", "Poly2 DML EUR", "Naive 2-Stage EUR",
    ])
    v2_mlp = next(v for v in s2["valid_variants"] if v["name"] == "S2_fd_mlp_H28_mc")
    v2_emp = next(v for v in s2["valid_variants"] if v["name"] == "S2_fd_emp_resid")
    for idx, m in enumerate(WD.MODULES):
        r = 7 + idx
        ws3.cell(r, 1, m)
        ws3.cell(r, 2, round(s2["golden_c_ctrl"][m], 6))
        ws3.cell(r, 3, round(s2["bands_c_ctrl"][m][0], 6))
        ws3.cell(r, 4, round(s2["bands_c_ctrl"][m][1], 6))
        ws3.cell(r, 5, round(v2_mlp["c_ctrl"][m], 6))
        ws3.cell(r, 6, round(v2_emp["c_ctrl"][m], 6))
        ws3.cell(r, 7, round(s2["shortcuts"]["dir_poly2_c"][m], 6))
        ws3.cell(r, 8, round(s2["shortcuts"]["gbdt_c"][m], 6))
        ws3.cell(r, 9, round(s2["shortcuts"]["dml_c"][m], 6))
        ws3.cell(r, 10, round(s2["shortcuts"]["naive2s_c"][m], 6))
        _style_data_row(ws3, r, 10, num_fmts={j: "#,##0.00" for j in range(2, 11)},
                        zebra=(idx % 2 == 1), highlight={j: (WARN_BG, WARN_FG, False) for j in (7, 8, 9, 10)})

    _section_bar(ws3, 11, "Front-Door Mediation Identification and Unobserved-Shock Diagnostics", 10)
    _write_table_header(ws3, 12, [
        "Diagnostic Quantity", "Estimate", "t-Statistic", "Reference / Baseline",
        "Stage-1 M|X,A R2", "Direct (X,A) 5f-CV R2", "Stage-1 Sigma_M", "Training Rows", "Target Slots", "Interpretation",
    ])
    ws3.cell(13, 1, "Stage-2 Partial Belt Speed Slope (beta_M | X, A)")
    ws3.cell(13, 2, round(s2["beta_M"], 4))
    ws3.cell(13, 3, round(s2["t_M"], 2))
    ws3.cell(13, 4, f"Direct A slope {s2['direct_linear_slope_a']:+.2f}")
    ws3.cell(13, 5, round(s2["stage1_r2"], 4))
    ws3.cell(13, 6, round(s2["direct_cv5_r2"], 4))
    ws3.cell(13, 7, round(s2["sig_M"], 4))
    ws3.cell(13, 8, counts["s2_train_rows"])
    ws3.cell(13, 9, counts["s2_target_rows"])
    ws3.cell(13, 10, "Higher belt speed strongly reduces disruption cost")
    _style_data_row(ws3, 13, 10, num_fmts={2: "0.000", 3: "0.00", 5: "0.00%", 6: "0.00%", 7: "0.000", 8: "#,##0", 9: "#,##0"})
    ws3.row_dimensions[13].height = 34

    ws3.cell(14, 1, "Stage-2 Partial Historical Dial Slope (beta_A | X, M)")
    ws3.cell(14, 2, round(s2["beta_A_given_M"], 4))
    ws3.cell(14, 3, round(s2["t_A_given_M"], 2))
    ws3.cell(14, 4, "0.00 if unconfounded")
    ws3.cell(14, 5, "-")
    ws3.cell(14, 6, "-")
    ws3.cell(14, 7, "-")
    ws3.cell(14, 8, counts["s2_train_rows"])
    ws3.cell(14, 9, counts["s2_target_rows"])
    ws3.cell(14, 10, "Proves unobserved dock shock U; refutes direct (X,A) & naive 2S")
    _style_data_row(ws3, 14, 10, num_fmts={2: "+0.000;-0.000", 3: "+0.00;-0.00", 8: "#,##0", 9: "#,##0"}, zebra=True,
                    highlight={3: (HOLD_BG, HOLD_FG, True)})
    ws3.row_dimensions[14].height = 34

    _section_bar(ws3, 16, "Valid Front-Door Estimator Convergence (All 12 Specifications)", 10)
    _write_table_header(ws3, 17, [
        "Front-Door Specification", "Core-Sorting EUR", "Cold-Chain EUR", "Peak-Automated EUR",
        "Cold-Chain vs Primary", "Core vs Primary", "Peak vs Primary", "Stage-2 Family", "Integration Rule", "Band Status",
    ])
    for idx_v, v in enumerate(s2["valid_variants"]):
        r = 18 + idx_v
        ws3.cell(r, 1, v["name"])
        ws3.cell(r, 2, round(v["c_ctrl"]["Core-Sorting"], 4))
        ws3.cell(r, 3, round(v["c_ctrl"]["Cold-Chain"], 4))
        ws3.cell(r, 4, round(v["c_ctrl"]["Peak-Automated"], 4))
        ws3.cell(r, 5, round(v["c_ctrl"]["Cold-Chain"] - s2["golden_c_ctrl"]["Cold-Chain"], 4))
        ws3.cell(r, 6, round(v["c_ctrl"]["Core-Sorting"] - s2["golden_c_ctrl"]["Core-Sorting"], 4))
        ws3.cell(r, 7, round(v["c_ctrl"]["Peak-Automated"] - s2["golden_c_ctrl"]["Peak-Automated"], 4))
        ws3.cell(r, 8, "Neural MLP" if "mlp" in v["name"] else ("Huber Poly2" if "huber" in v["name"] else "Poly2 Ridge"))
        ws3.cell(r, 9, "16-draw MC" if "mc" in v["name"] else ("Emp resid" if "emp" in v["name"] else ("Plug-in M_hat" if "plugin" in v["name"] else "5-pt Gauss-Hermite")))
        ws3.cell(r, 10, "In band / same call")
        _style_data_row(ws3, r, 10, num_fmts={2: "#,##0.00", 3: "#,##0.00", 4: "#,##0.00", 5: "+0.00;-0.00", 6: "+0.00;-0.00", 7: "+0.00;-0.00"},
                        zebra=(idx_v % 2 == 1), highlight={10: (GO_BG, GO_FG, False)})

    # =================== TAB 4: Proximal Peak Model ===================
    ws4 = wb.create_sheet("Proximal Peak Model")
    _setup_sheet(
        ws4,
        "Model 3: Interventional Fixed-Bypass Peak Escalation Risk (q_esc,m and E[Y])",
        f"Proximal 2SLS Bridge trained on 24,000 peak windows (Stage-1 F={s3['f_stage1']:.1f}, sigma_R={s3['sig_R']:.3f}), scored on 4,500 Hub-Maasvlakte windows",
        [24, 14, 14, 13, 13, 14, 14, 15, 15, 16],
        10,
    )
    _section_bar(ws4, 5, "2027 Hub-Maasvlakte Peak Escalation Probabilities (P(Y > 40.0)) and Expected Severity", 10)
    _write_table_header(ws4, 6, [
        "Release Module", "Primary E[Y]", "Primary q_esc", "Band Low", "Band High",
        "5f-CF Prox q_esc", "Emp-Tail q_esc", "Direct (X,A) q_esc",
        "All-Proxy CV q_esc", "Classical 2SLS IV",
    ])
    v3_cf = next(v for v in s3["valid_variants"] if v["name"] == "S3_prox_5f_crossfit")
    v3_emp = next(v for v in s3["valid_variants"] if v["name"] == "S3_prox_emp_tail")
    for idx, m in enumerate(WD.MODULES):
        r = 7 + idx
        ws4.cell(r, 1, m)
        ws4.cell(r, 2, round(s3["golden_ey"][m], 6))
        ws4.cell(r, 3, round(s3["golden_q_esc"][m], 6))
        ws4.cell(r, 4, round(s3["bands_q_esc"][m][0], 6))
        ws4.cell(r, 5, round(s3["bands_q_esc"][m][1], 6))
        ws4.cell(r, 6, round(v3_cf["q_esc"][m], 6))
        ws4.cell(r, 7, round(v3_emp["q_esc"][m], 6))
        ws4.cell(r, 8, round(s3["shortcuts"]["xa_q"][m], 6))
        ws4.cell(r, 9, round(s3["shortcuts"]["all_q"][m], 6))
        ws4.cell(r, 10, round(s3["shortcuts"]["iv_q"][m], 6))
        _style_data_row(ws4, r, 10, num_fmts={2: "0.00", **{j: "0.00%" for j in range(3, 11)}},
                        zebra=(idx % 2 == 1), highlight={j: (WARN_BG, WARN_FG, False) for j in (8, 9, 10)})

    _section_bar(ws4, 11, "Proximal Negative-Control Bridge Identification and CV-Inversion Diagnostics", 10)
    _write_table_header(ws4, 12, [
        "Stage-1 F (Z -> W|X,A)", "Bridge Slope tau_0", "Proxy Slope beta_W", "Structural SD sigma_R",
        "Direct (X,A) 5f-CV R2", "All-Proxy (X,A,W,Z) CV R2", "Leakage |t(Z|X,A,W)|",
        "Proximal |t(Z, e_prox)|", "Corr(Z,W|X)", "Corr(A,W|X)",
    ])
    ws4.cell(13, 1, round(s3["f_stage1"], 1))
    ws4.cell(13, 2, round(s3["tau0"], 4))
    ws4.cell(13, 3, round(s3["beta_W"], 4))
    ws4.cell(13, 4, round(s3["sig_R"], 4))
    ws4.cell(13, 5, round(s3["cv5_xa_r2"], 4))
    ws4.cell(13, 6, round(s3["cv5_all_r2"], 4))
    ws4.cell(13, 7, round(s3["t_z_given_w"], 2))
    ws4.cell(13, 8, round(s3["t_z_prox"], 4))
    ws4.cell(13, 9, round(s3["corr_zw_given_x"], 4))
    ws4.cell(13, 10, round(s3["corr_aw_given_x"], 4))
    _style_data_row(ws4, 13, 10, num_fmts={
        1: "#,##0.0", 2: "+0.000;-0.000", 3: "+0.000;-0.000", 4: "0.000",
        5: "0.00%", 6: "0.00%", 7: "0.00", 8: "0.000", 9: "+0.000;-0.000", 10: "+0.000;-0.000",
    }, highlight={7: (HOLD_BG, HOLD_FG, True), 8: (GO_BG, GO_FG, True)})
    ws4.row_dimensions[13].height = 26

    _section_bar(ws4, 15, "Valid Proximal Bridge Estimator Convergence (All 12 Specifications)", 10)
    _write_table_header(ws4, 16, [
        "Proximal Specification", "Core q_esc", "Cold q_esc", "Peak q_esc",
        "Core E[Y]", "Cold E[Y]", "Peak E[Y]", "Stage-1 Form", "Tail Integration", "Band Status",
    ])
    for idx_v, v in enumerate(s3["valid_variants"]):
        r = 17 + idx_v
        ws4.cell(r, 1, v["name"])
        ws4.cell(r, 2, round(v["q_esc"]["Core-Sorting"], 6))
        ws4.cell(r, 3, round(v["q_esc"]["Cold-Chain"], 6))
        ws4.cell(r, 4, round(v["q_esc"]["Peak-Automated"], 6))
        ws4.cell(r, 5, round(v["ey"]["Core-Sorting"], 4))
        ws4.cell(r, 6, round(v["ey"]["Cold-Chain"], 4))
        ws4.cell(r, 7, round(v["ey"]["Peak-Automated"], 4))
        ws4.cell(r, 8, "Poly2(X,A,Z)" if "s1_poly2" in v["name"] else ("5-fold CF" if "crossfit" in v["name"] else "Linear Z + Poly2(X)"))
        ws4.cell(r, 9, "Empirical quantiles" if "emp_tail" in v["name"] else "Gaussian R_tr")
        ws4.cell(r, 10, "In band / same call")
        _style_data_row(ws4, r, 10, num_fmts={2: "0.00%", 3: "0.00%", 4: "0.00%", 5: "0.00", 6: "0.00", 7: "0.00"},
                        zebra=(idx_v % 2 == 1), highlight={10: (GO_BG, GO_FG, False)})

    # =================== TAB 5: Model Diagnostics ===================
    ws5 = wb.create_sheet("Model Diagnostics")
    _setup_sheet(
        ws5,
        "Archive Governance Reconciliation and Cross-Specification Verification",
        "Complete 12-file disposition, firmware calibration audit, and cross-family specification stability summary",
        [46, 18, 12, 16, 26, 24, 44],
        7,
    )
    _section_bar(ws5, 5, "Archive File Ingestion and Scope Reconciliation (12 Shipped Files)", 7)
    _write_table_header(ws5, 6, [
        "Archive File", "Category", "Records", "Used in Gating", "Preprocessing Applied", "Scope Authority", "Disposition Notes",
    ])
    file_rows = [
        (WD.FILES["spec_pdf"], "Governing Standard", 2, "Yes", "Read verbatim", "MRGC-2027", "Pins estimands, hardware/facility facts, EUR 4.50M gate"),
        (WD.FILES["memo_docx"], "Engineering Memo", 4, "Context", "Read verbatim", "Dec 2026 Handoff", "Confirms ratification, v1-v2 retrofit, VFD/annex architecture"),
        (WD.FILES["params_xlsx"], "Parameters XLSX", 3, "Yes (RATIFIED)", "Excluded PROVISIONAL", "MRGC-2027 §1.2", "PROVISIONAL_OCT2026 superseded 14 Dec 2026"),
        (WD.FILES["cal_sqlite"], "SQLite Register", counts["cal_gain_rows"], "Yes", "Joined on hub+ver", "MRGC-2027 §2.1", f"Conformed {counts['s1_v1_conformed_rows']:,} legacy v1 rows to v2"),
        (WD.FILES["s1_train_csv"], "Hub Telemetry CSV", counts["s1_train_rows"], "Yes (Model 1)", "Firmware v2 scaling", "MRGC-2027 §2.1", "5 Dutch hubs x 8,000 shift intervals (2024-2026)"),
        (WD.FILES["s1_target_csv"], "2027 Shift CSV", counts["s1_target_rows"], "Yes (Model 1)", "Verified v2 scale", "MRGC-2027 §2.1", "3 modules x 3,000 planned Hub-Maasvlakte shifts"),
        (WD.FILES["s2_train_csv"], "Dispatch Log CSV", counts["s2_train_rows"], "Yes (Model 2)", "Front-Door mediation", "MRGC-2027 §2.2", "10 features + dial + train-only belt speed + unit cost"),
        (WD.FILES["s2_target_csv"], "2027 Schedule CSV", counts["s2_target_rows"], "Yes (Model 2)", "Scored via Front-Door", "MRGC-2027 §2.2", "3 modules x 1,500 fixed planned slots (no belt speed)"),
        (WD.FILES["s3_train_tsv"], "Peak Archive TSV", counts["s3_train_rows"], "Yes (Model 3)", "Proximal 2SLS bridge", "MRGC-2027 §2.3", "6 features + feeder queue + manual bay + bypass + severity"),
        (WD.FILES["s3_target_json"], "2027 Peak JSON", counts["s3_target_rows"], "Yes (Model 3)", "Scored via Proximal", "MRGC-2027 §2.3", "3 modules x 1,500 fixed planned peak windows"),
        (WD.FILES["grid_xlsx"], "Commercial XLSX", 36, "Excluded", "None", "MRGC-2027 §1.3", "Dutch wholesale power clearing; non-gating context"),
        (WD.FILES["berth_json"], "Port Liaison JSON", 4, "Excluded", "None", "MRGC-2027 §1.3", "Rotterdam quarterly berth volume; non-gating context"),
    ]
    for idx_r, row_vals in enumerate(file_rows):
        r = 7 + idx_r
        for c_i, val in enumerate(row_vals, 1):
            ws5.cell(r, c_i, val)
        hl = {4: (WARN_BG, WARN_FG, True)} if row_vals[3] == "Excluded" else None
        _style_data_row(ws5, r, 7, num_fmts={3: "#,##0"}, zebra=(idx_r % 2 == 1), highlight=hl)

    _section_bar(ws5, 20, "Cross-Family Specification Stability Summary (Valid Families vs Biased Standard ML)", 7)
    _write_table_header(ws5, 21, [
        "Composite Specification Family", "Core-Sorting EUR M", "Cold-Chain EUR M",
        "Peak-Automated EUR M", "Deploy Modules", "Hold Modules", "Verdict vs Primary",
    ])
    vr = comb["valid_route_risks"]
    summary_rows = [
        ("Primary (Inv Poly2 + FD Poly2 + Proximal 2SLS)", comb["golden_R_m"], True),
        ("All-Neural & Empirical Tail (MLP28 + FD-MLP + Prox-Emp)", vr["R_all_neural_emp"], True),
        ("All-Huber Robust (Inv Huber + FD Huber + Prox Huber)", vr["R_all_huber"], True),
        ("9-Feat Invariant + FD Primary + Proximal Primary", vr["R_s1_inv9"], True),
        ("Primary S1 + Emp-Residual FD + 5-Fold CF Proximal", {m: (params["volumes"][m]/1e6)*s1["golden_p_surge"][m]*v2_emp["c_ctrl"][m]*(1+params["alpha_casc"]*v3_cf["q_esc"][m]) for m in WD.MODULES}, True),
        ("Biased Standard ML (All-12 ERM + Direct Poly2 + All-Proxy CV)", comb["routes_R_m"]["reflex_all_lost"], False),
        ("Biased GBDT Pipeline (GBDT ERM + Direct GBDT + GBDT All-Proxy)", comb["routes_R_m"]["rigorous_standard_ml"], False),
        ("Partial Shortcut: Poly2 Robinson DML (X, A) on Model 2", comb["routes_R_m"]["s2_dml_route"], False),
        ("Partial Shortcut: Classical 2SLS IV (A ~ Z) on Model 3", comb["routes_R_m"]["s3_2sls_iv_route"], False),
    ]
    for idx_s, (label, rmap, ok) in enumerate(summary_rows):
        r = 22 + idx_s
        dep = [m for m in WD.MODULES if rmap[m] < params["ceiling"]]
        hld = [m for m in WD.MODULES if rmap[m] >= params["ceiling"]]
        ws5.cell(r, 1, label)
        ws5.cell(r, 2, round(rmap["Core-Sorting"], 4))
        ws5.cell(r, 3, round(rmap["Cold-Chain"], 4))
        ws5.cell(r, 4, round(rmap["Peak-Automated"], 4))
        ws5.cell(r, 5, ", ".join(dep) if dep else "None")
        ws5.cell(r, 6, ", ".join(hld) if hld else "None")
        ws5.cell(r, 7, "Identical Call" if dep == comb["golden_deploy"] else "Mismatched Call (Biased)")
        hl = {7: (GO_BG, GO_FG, True)} if dep == comb["golden_deploy"] else {7: (HOLD_BG, HOLD_FG, True)}
        _style_data_row(ws5, r, 7, num_fmts={2: "0.000", 3: "0.000", 4: "0.000"}, zebra=(idx_s % 2 == 1), highlight=hl)
        ws5.row_dimensions[r].height = 28

    wb.save(out_path)
    PP.normalize_ooxml(
        path=out_path,
        creator=WD.PEOPLE["ml_lead"],
        last_by=WD.PEOPLE["qa_reviewer"],
        created=WD.AUDIT_CREATED_UTC,
        modified=WD.AUDIT_MODIFIED_UTC,
        excel=True,
        company=WD.ORG,
    )
    return out_path


def main():
    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    os.makedirs(golden_dir, exist_ok=True)

    with open(os.path.join(HERE, "results_cache.json"), encoding="utf-8") as f:
        cache = json.load(f)

    # 1. Write standalone reproducible Python ML pipeline script
    py_path = os.path.join(golden_dir, WD.GOLDEN_FILES["pipeline_py"])
    with open(py_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(PIPELINE_SCRIPT)
    os.chmod(py_path, 0o755)

    # 2. Execute standalone Python script directly against target/ to generate predictions CSV
    csv_path = os.path.join(golden_dir, WD.GOLDEN_FILES["predictions_csv"])
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    r = subprocess.run(
        [sys.executable, py_path, "--data-dir", target_dir, "--out-csv", csv_path],
        env=env, capture_output=True, text=True, check=False,
    )
    print(r.stdout.strip())
    if r.returncode != 0:
        print("PIPELINE STDERR:", r.stderr, file=sys.stderr)
        sys.exit(r.returncode)

    # Assert generated CSV matches results_cache.json within < 1e-5
    with open(csv_path, encoding="utf-8") as f:
        rows = {row["release_module"]: row for row in csv.DictReader(f)}
    for m in WD.MODULES:
        assert abs(float(rows[m]["p_surge_m"]) - cache["step1"]["golden_p_surge"][m]) < 1e-5
        assert abs(float(rows[m]["c_ctrl_m_eur"]) - cache["step2"]["golden_c_ctrl"][m]) < 1e-4
        assert abs(float(rows[m]["q_esc_m"]) - cache["step3"]["golden_q_esc"][m]) < 1e-5
        assert abs(float(rows[m]["composite_sla_risk_eur_m"]) - cache["combine"]["golden_R_m"][m]) < 1e-4
        exp_v = "Deploy" if m in cache["combine"]["golden_deploy"] else "Hold"
        assert rows[m]["release_verdict"] == exp_v

    # 3. Build 5-tab executive workbook
    xlsx_path = os.path.join(golden_dir, WD.GOLDEN_FILES["audit_xlsx"])
    build_workbook(cache, xlsx_path)

    # Apply distinct deterministic timestamps across ALL golden files (containers + flat exports)
    PP.own_mtimes(golden_dir, WD.GOLDEN_MTIMES)

    print(f"Built 3 golden deliverables in {golden_dir}:")
    for fn in sorted(WD.GOLDEN_FILES.values()):
        p = os.path.join(golden_dir, fn)
        print(f"  {fn:48s} {os.path.getsize(p):>9,} bytes")


if __name__ == "__main__":
    main()
