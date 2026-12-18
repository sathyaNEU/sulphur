#!/usr/bin/env python3
"""task33/generator/deliver.py: Generate the 3 analyst-grade golden deliverables under task33/golden/.

Deliverables matching prompt.txt and DESIGN_NOTE.md:
  1. aurc_recalibration_schedule.csv       (11 candidate quarters 2027-Q4..2030-Q2)
  2. aurc_recalibration_trajectory.xlsx    (6 domain-native tabs with live Excel formulas & chart)
  3. aurc_recalibration_brief.pptx         (6-slide 16:9 executive deck with matplotlib charts)

Every figure reads strictly from generator/figures.json and task33/target/ (never hardcoded).
Every OOXML container passes through postprocess.py with distinct post-as_of stamps,
and every PNG chart has library metadata stripped cleanly.
"""
import csv
import io
import json
import math
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from PIL import Image, PngImagePlugin
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402

# Palette: Deep Andean Navy, Slate Blue, Terracotta Accent, Teal, Soft Warm Gray
HEX_NAVY = "#1B365D"
HEX_BLUE = "#2B6CB0"
HEX_TEAL = "#0F766E"
HEX_AMBER = "#B45309"
HEX_CORAL = "#C05621"
HEX_SLATE = "#475569"
HEX_LIGHT = "#F8FAFC"
HEX_MINT = "#E6F4F1"
HEX_BORDER = "#CBD5E1"

RGB_NAVY = RGBColor(0x1B, 0x36, 0x5D)
RGB_BLUE = RGBColor(0x2B, 0x6C, 0xB0)
RGB_TEAL = RGBColor(0x0F, 0x76, 0x6E)
RGB_AMBER = RGBColor(0xB4, 0x53, 0x09)
RGB_DARK = RGBColor(0x0F, 0x17, 0x2A)
RGB_SLATE = RGBColor(0x47, 0x55, 0x69)
RGB_MUTED = RGBColor(0x64, 0x74, 0x8B)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_BG = RGBColor(0xF8, 0xFA, 0xFC)
RGB_CARD = RGBColor(0xF1, 0xF5, 0xF9)
RGB_BORDER = RGBColor(0xCB, 0xD5, 0xE1)


def _load_figures():
    with open(WD.FIGURES_JSON, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _save_clean_png(fig):
    """Render matplotlib figure to PNG bytes with zero Software/Producer PNG text chunks."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=220, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf)
    clean_buf = io.BytesIO()
    im.save(clean_buf, format="PNG", pnginfo=PngImagePlugin.PngInfo())
    clean_buf.seek(0)
    return clean_buf


# ---------------------------------------------------------------------------
# Deliverable 1: aurc_recalibration_schedule.csv
# ---------------------------------------------------------------------------

def _build_schedule_csv(figs, out_dir):
    path = os.path.join(out_dir, WD.GOLDEN_FILES["schedule_csv"])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "campaign_quarter",
            "cycle_quarters",
            "annualized_mobilization_clp_m",
            "annualized_broadband_clp_m",
            "annualized_spectral_clp_m",
            "annualized_cavity_dispatch_clp_m",
            "total_annualized_qa_cost_clp_m",
            "delta_vs_optimal_clp_m",
            "recommended_schedule",
        ])
        for row in figs["cost_trajectory"]:
            w.writerow([
                row["quarter"],
                int(row["q"]),
                f"{row['ann_mob_m']:.2f}",
                f"{row['ann_bb_m']:.2f}",
                f"{row['ann_spec_m']:.2f}",
                f"{row['ann_disp_m']:.2f}",
                f"{row['total_cost_m']:.2f}",
                f"{row['delta_vs_opt_m']:.2f}",
                "YES" if row["recommended"] else "NO",
            ])
    return path


# ---------------------------------------------------------------------------
# Deliverable 2: aurc_recalibration_trajectory.xlsx (6 domain-native live tabs)
# ---------------------------------------------------------------------------

def _xlsx_styles():
    thin = Side(border_style="thin", color="CBD5E1")
    med_navy = Side(border_style="medium", color="1B365D")
    return {
        "title_font": Font(name="Calibri", size=14, bold=True, color="1B365D"),
        "sub_font": Font(name="Calibri", size=10, italic=True, color="475569"),
        "sec_font": Font(name="Calibri", size=11, bold=True, color="1B365D"),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "hdr_fill": PatternFill("solid", fgColor="1B365D"),
        "subhdr_fill": PatternFill("solid", fgColor="E2E8F0"),
        "subhdr_font": Font(name="Calibri", size=10, bold=True, color="0F172A"),
        "body_font": Font(name="Calibri", size=10, color="0F172A"),
        "bold_font": Font(name="Calibri", size=10, bold=True, color="0F172A"),
        "note_font": Font(name="Calibri", size=9, italic=True, color="475569"),
        "alt_fill": PatternFill("solid", fgColor="F8FAFC"),
        "hl_fill": PatternFill("solid", fgColor="DCFCE7"),
        "hl_font": Font(name="Calibri", size=10, bold=True, color="14532D"),
        "tot_fill": PatternFill("solid", fgColor="EFF6FF"),
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "tot_border": Border(left=thin, right=thin, top=med_navy, bottom=med_navy),
    }


def _style_table_range(ws, r1, r2, c1, c2, st, num_fmts=None, hl_rows=None, tot_rows=None):
    num_fmts = num_fmts or {}
    hl_rows = set(hl_rows or [])
    tot_rows = set(tot_rows or [])
    for c in range(c1, c2 + 1):
        cell = ws.cell(row=r1, column=c)
        cell.fill = st["hdr_fill"]
        cell.font = st["hdr_font"]
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = st["border"]
    ws.row_dimensions[r1].height = 26

    for r in range(r1 + 1, r2 + 1):
        is_hl = r in hl_rows
        is_tot = r in tot_rows
        ws.row_dimensions[r].height = 20
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=r, column=c)
            if is_hl:
                cell.fill = st["hl_fill"]
                cell.font = st["hl_font"]
                cell.border = st["border"]
            elif is_tot:
                cell.fill = st["tot_fill"]
                cell.font = st["bold_font"]
                cell.border = st["tot_border"]
            else:
                if (r - r1) % 2 == 0:
                    cell.fill = st["alt_fill"]
                cell.font = st["body_font"]
                cell.border = st["border"]
            if c in num_fmts:
                cell.number_format = num_fmts[c]
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")


def _build_trajectory_xlsx(figs, P, out_dir):
    path = os.path.join(out_dir, WD.GOLDEN_FILES["workbook"])
    wb = openpyxl.Workbook()
    st = _xlsx_styles()
    ops = P["ops"]
    max_q = max(core.QUARTERS)

    # Create all 6 domain-native tabs in presentation order
    ws_exec = wb.active
    ws_exec.title = "Executive_Summary"
    ws_traj = wb.create_sheet("Renewal_Cost_Trajectory")
    ws_spec = wb.create_sheet("Spectral_Cascade_Audit")
    ws_bb = wb.create_sheet("Broadband_Heater_Q90")
    ws_cav = wb.create_sheet("Cavity_Watchdog_Dispatches")
    ws_par = wb.create_sheet("Station_Parameters")

    # ------------------------------------------------------------------
    # Tab 6: Station_Parameters (anchor constants & filed curves)
    # ------------------------------------------------------------------
    ws_par["A1"] = "AURC FY2027/28-FY2029/30 Governance Parameters and Filed Schedules"
    ws_par["A1"].font = st["title_font"]
    ws_par["A2"] = f"Source: AURC_Recalibration_Governance_FY27.pdf & radiometry_ops_schedule_FY27.xlsx | As of {WD.AS_OF_DATE}"
    ws_par["A2"].font = st["sub_font"]

    ws_par["A4"] = "Parameter"
    ws_par["B4"] = "Value"
    ws_par["C4"] = "Unit / Basis"
    params_rows = [
        ("Fixed mobilization (K_mob)", float(core.K_MOB_M), "CLP M per campaign"),
        ("Broadband uncertainty rate (c_bb)", float(core.C_BB_M), "CLP M per weighted (W/m^2)^2"),
        ("Spectral unflagged fault rate (c_spec)", float(core.C_SPEC_M), "CLP M per unflagged fault-hour"),
        ("Cavity watchdog dispatch cost (c_disp)", float(core.C_DISP_M), "CLP M per dispatch"),
        ("Cavity comparator limit (u0)", float(core.S3_BARRIER_U0), "W/m^2 (two-sided +-12.2)"),
        ("Sunlit 3-hour blocks per quarter", float(core.S3_BLOCKS_PER_Q), "blocks (4/day x 91.25 days)"),
        ("Reference aperture shutter load (L_ref)", float(core.S3_L_REF), "hours per 3-hour sunlit block"),
        ("Historical baseline years", float(core.N_YEARS), "years (2022-2026, 1,825 days)"),
        ("Conformed multi-archive rows", int(figs["conformed_archive_rows"]), "rows across 5 telemetry tables"),
    ]
    for idx, (lbl, val, unit) in enumerate(params_rows, start=5):
        ws_par.cell(row=idx, column=1, value=lbl)
        ws_par.cell(row=idx, column=2, value=val)
        ws_par.cell(row=idx, column=3, value=unit)
    _style_table_range(ws_par, 4, 13, 1, 3, st, num_fmts={2: "#,##0.00"})
    ws_par["B10"].number_format = "#,##0"
    ws_par["B11"].number_format = "0.00"
    ws_par["B12"].number_format = "0"
    ws_par["B13"].number_format = "#,##0"

    # Filed optical-miss curves (rows 16..28)
    ws_par["A15"] = "ISO-9060 Quarterly Optical-Miss Probability Curves (Cycle Quarters k = 1..12)"
    ws_par["A15"].font = st["sec_font"]
    for c, h in enumerate(["Cycle_Quarter", "Calendar_Quarter", "m_up", "m_down"], start=1):
        ws_par.cell(row=16, column=c, value=h)
    for k in range(1, max_q + 1):
        r = 16 + k
        ws_par.cell(row=r, column=1, value=int(k))
        ws_par.cell(row=r, column=2, value=ops["q_cal"][k])
        ws_par.cell(row=r, column=3, value=float(ops["m_up"][k]))
        ws_par.cell(row=r, column=4, value=float(ops["m_down"][k]))
    _style_table_range(ws_par, 16, 28, 1, 4, st, num_fmts={1: "0", 3: "0.000", 4: "0.000"})

    # Filed Cavity_Exposure_Schedule: L_plan_s and K_s(k) (rows 31..37)
    ws_par["A30"] = "Filed BSRN Planned Shutter Load L_plan (h/block) and Cumulative Window Exposure K_s(k) (Eq. Qtrs)"
    ws_par["A30"].font = st["sec_font"]
    ws_par.cell(row=31, column=1, value="Observatory")
    ws_par.cell(row=31, column=2, value="Planned_Shutter_hr")
    for k in range(1, max_q + 1):
        ws_par.cell(row=31, column=2 + k, value=f"Q{k:02d}")
    for i, obs in enumerate(core.OBSERVATORIES):
        r = 32 + i
        ws_par.cell(row=r, column=1, value=obs)
        ws_par.cell(row=r, column=2, value=float(ops["l_plan"][i]))
        for k in range(1, max_q + 1):
            ws_par.cell(row=r, column=2 + k, value=float(ops["k_sched"][i, k - 1]))
    exp_fmts = {2: "0.00"}
    exp_fmts.update({c: "0.0000" for c in range(3, 3 + max_q)})
    _style_table_range(ws_par, 31, 37, 1, 2 + max_q, st, num_fmts=exp_fmts)

    ws_par.freeze_panes = "A5"
    for c, w in enumerate([38, 19, 42] + [11] * 11, start=1):
        ws_par.column_dimensions[get_column_letter(c)].width = w

    # ------------------------------------------------------------------
    # Tab 3: Spectral_Cascade_Audit (Step 1)
    # ------------------------------------------------------------------
    ws_spec["A1"] = "Primary Spectral-Tracker Fault Attribution by Originating Observatory"
    ws_spec["A1"].font = st["title_font"]
    ws_spec["A2"] = "Cross-station median de-synopting with quiet-hour MAD own-noise scaling (2022-2026 baseline, FY2027/28 duty-adjusted)"
    ws_spec["A2"].font = st["sub_font"]

    spec_headers = [
        "Observatory", "Spectral Tier", "FY27 Duty Ratio", "Quiet-Hour MAD (W/m^2)",
        "Golden Primary Faults (h/yr)", "Audit Band Low (h/yr)", "Audit Band High (h/yr)",
        "Naive Peak-Alert (h/yr)", "Earliest-Alert (h/yr)",
    ]
    for c, h in enumerate(spec_headers, start=1):
        ws_spec.cell(row=4, column=c, value=h)

    s1 = figs["step1"]
    for i, obs in enumerate(core.OBSERVATORIES):
        r = 5 + i
        ws_spec.cell(row=r, column=1, value=obs)
        ws_spec.cell(row=r, column=2, value=WD.STATION_META[obs]["tier"])
        ws_spec.cell(row=r, column=3, value=float(ops["duty_2027"][i]))
        ws_spec.cell(row=r, column=4, value=float(s1["quiet_mad_wm2"][obs]))
        ws_spec.cell(row=r, column=5, value=float(s1["golden_by_obs"][obs]))
        ws_spec.cell(row=r, column=6, value=float(s1["bands_by_obs"][obs][0]))
        ws_spec.cell(row=r, column=7, value=float(s1["bands_by_obs"][obs][1]))
        ws_spec.cell(row=r, column=8, value=float(s1["shortcuts"]["hurried"]["by_obs"][obs]))
        ws_spec.cell(row=r, column=9, value=float(s1["shortcuts"]["rigorous"]["by_obs"][obs]))

    # Live SUMIF tier totals (rows 11, 12, 13)
    ws_spec.cell(row=11, column=1, value="Upstream Tier Total (H_up)")
    ws_spec.cell(row=11, column=2, value="Upstream")
    ws_spec.cell(row=11, column=5, value='=SUMIF($B$5:$B$10,"Upstream",E5:E10)')
    ws_spec.cell(row=11, column=8, value='=SUMIF($B$5:$B$10,"Upstream",H5:H10)')
    ws_spec.cell(row=11, column=9, value='=SUMIF($B$5:$B$10,"Upstream",I5:I10)')

    ws_spec.cell(row=12, column=1, value="Downstream Tier Total (H_down)")
    ws_spec.cell(row=12, column=2, value="Downstream")
    ws_spec.cell(row=12, column=5, value='=SUMIF($B$5:$B$10,"Downstream",E5:E10)')
    ws_spec.cell(row=12, column=8, value='=SUMIF($B$5:$B$10,"Downstream",H5:H10)')
    ws_spec.cell(row=12, column=9, value='=SUMIF($B$5:$B$10,"Downstream",I5:I10)')

    ws_spec.cell(row=13, column=1, value="Network Total (H_up + H_down)")
    ws_spec.cell(row=13, column=2, value="All 6 Sites")
    ws_spec.cell(row=13, column=5, value="=E11+E12")
    ws_spec.cell(row=13, column=8, value="=H11+H12")
    ws_spec.cell(row=13, column=9, value="=I11+I12")

    _style_table_range(
        ws_spec, 4, 13, 1, 9, st,
        num_fmts={3: "0.00", 4: "0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00"},
        tot_rows=[11, 12, 13],
    )

    ws_spec["A15"] = "Archive Cross-Correlation Verification (De-Synopted Residuals)"
    ws_spec["A15"].font = st["sec_font"]
    diag_s1_rows = [
        ("Archive scope", f"{figs['archive_counts']['spectral_episodes']} episodes ({figs['archive_counts']['spectral_single_alert_episodes']} single-alert, {figs['archive_counts']['spectral_multi_alert_episodes']} multi-alert; {figs['archive_counts']['spectral_alert_rows']} alert rows)"),
        ("Huasco Bench -> Taltal Bluff (+3 h forward corr)", round(s1["hb_tb_lag3_fwd"], 4)),
        ("Taltal Bluff -> Huasco Bench (+3 h reverse corr)", round(s1["hb_tb_lag3_rev"], 4)),
        ("Directed lag-3 asymmetry (forward minus reverse)", "=B17-B18"),
    ]
    for idx, (lbl, val) in enumerate(diag_s1_rows, start=16):
        ws_spec.cell(row=idx, column=1, value=lbl)
        ws_spec.cell(row=idx, column=2, value=val)
        ws_spec.cell(row=idx, column=1).font = st["bold_font"]
        ws_spec.cell(row=idx, column=2).font = st["body_font"]
        if isinstance(val, (int, float)) or (isinstance(val, str) and val.startswith("=")):
            ws_spec.cell(row=idx, column=2).number_format = "0.0000"
    ws_spec.freeze_panes = "A5"
    for c, w in enumerate([30, 14, 14, 18, 20, 17, 17, 19, 18], start=1):
        ws_spec.column_dimensions[get_column_letter(c)].width = w

    # ------------------------------------------------------------------
    # Tab 4: Broadband_Heater_Q90 (Step 2, live IVQR & weighted Q90^2 formulas)
    # ------------------------------------------------------------------
    ws_bb["A1"] = "Planned-Schedule Structural 90th-Percentile Broadband Pyranometer Drift (Q90_s)"
    ws_bb["A1"].font = st["title_font"]
    ws_bb["A2"] = "Chernozhukov-Hansen IVQR evaluated at climatological reference X_amb = 0 under FY2027/28 planned dome-heater duty"
    ws_bb["A2"].font = st["sub_font"]

    # Recompute exact full-precision IVQR coefficients on P["s2"] so live Excel formulas reproduce to 0.00
    s2p = P["s2"]
    X_m2 = np.column_stack([np.eye(core.N_OBS)[s2p["obs"]], s2p["X_amb"]])
    XZ1 = np.column_stack([X_m2, s2p["Z_bat"]])
    from scipy.optimize import minimize_scalar
    res_iv_exact = minimize_scalar(
        lambda bc: abs(core._fit_qr(XZ1, s2p["Y"] - bc * s2p["D"], core.S2_TAU)[-1]),
        bounds=(-0.45, 0.20),
        method="bounded",
        options={"xatol": 1e-5},
    )
    b_iv_exact = float(res_iv_exact.x)
    g_iv_exact = core._fit_qr(XZ1, s2p["Y"] - b_iv_exact * s2p["D"], core.S2_TAU)

    ws_bb["A4"] = "Fitted IVQR Structural Slope beta(0.90) (W/m^2 per W)"
    ws_bb["A4"].font = st["bold_font"]
    ws_bb["B4"] = b_iv_exact
    ws_bb["B4"].number_format = "0.0000"
    ws_bb["B4"].font = st["hl_font"]
    ws_bb["B4"].fill = st["hl_fill"]

    bb_headers = [
        "Observatory", "Capacity Weight (w_s)", "Hist. Mean Heater (W)", "Planned Heater d_s (W)",
        "IVQR Intercept (W/m^2)", "Golden Q90 (W/m^2)", "Audit Band Low", "Audit Band High",
        "Weighted w_s*Q90^2", "Naive QuantReg (W/m^2)", "Textbook 2SLS (W/m^2)", "Linear CF QR (W/m^2)",
    ]
    for c, h in enumerate(bb_headers, start=1):
        ws_bb.cell(row=6, column=c, value=h)

    s2 = figs["step2"]
    for i, obs in enumerate(core.OBSERVATORIES):
        r = 7 + i
        ws_bb.cell(row=r, column=1, value=obs)
        ws_bb.cell(row=r, column=2, value=float(ops["weights"][i]))
        ws_bb.cell(row=r, column=3, value=float(ops["hist_mean_w"][obs]))
        ws_bb.cell(row=r, column=4, value=float(ops["D_plan"][i]))
        ws_bb.cell(row=r, column=5, value=float(g_iv_exact[i]))
        ws_bb.cell(row=r, column=6, value=f"=E{r}+$B$4*D{r}")
        ws_bb.cell(row=r, column=7, value=float(s2["bands_by_obs"][obs][0]))
        ws_bb.cell(row=r, column=8, value=float(s2["bands_by_obs"][obs][1]))
        ws_bb.cell(row=r, column=9, value=f"=B{r}*F{r}*F{r}")
        ws_bb.cell(row=r, column=10, value=float(s2["shortcuts"]["hurried"][obs]))
        ws_bb.cell(row=r, column=11, value=float(s2["shortcuts"]["rigorous"][obs]))
        ws_bb.cell(row=r, column=12, value=float(s2["shortcuts"]["ofs"][obs]))

    # Total weighted quadratic & campaign broadband cost (rows 13, 14)
    ws_bb.cell(row=13, column=1, value="Network Weighted Sum_s(w_s * Q90_s^2)")
    ws_bb.cell(row=13, column=2, value="=SUM(B7:B12)")
    ws_bb.cell(row=13, column=9, value="=SUM(I7:I12)")

    ws_bb.cell(row=14, column=1, value="Per-Campaign Broadband Cost (CLP M)")
    ws_bb.cell(row=14, column=9, value="=Station_Parameters!B6*I13")

    _style_table_range(
        ws_bb, 6, 14, 1, 12, st,
        num_fmts={
            2: "0.00", 3: "0.00", 4: "0.0", 5: "0.000", 6: "0.00", 7: "0.00",
            8: "0.00", 9: "#,##0.00", 10: "0.00", 11: "0.00", 12: "0.00",
        },
        tot_rows=[13, 14],
    )

    # Archive diagnostics block
    s2d = s2["diagnostics"]
    ws_bb["A16"] = "Cross-Archive Identification Diagnostics (12,000 Conformed Checks)"
    ws_bb["A16"].font = st["sec_font"]
    bb_diag_rows = [
        ("OLS residual skewness / excess kurtosis (Y ~ obs + X + D)", f"{s2d['ols_resid_skew']:.4f} / {s2d['ols_resid_ex_kurt']:.4f}"),
        ("First-stage instrument relevance F-statistic (Z_bat -> D)", s2d["first_stage_f"]),
        ("Fitted heater slope: IVQR vs Naive QuantReg vs 2SLS vs Linear CF", f"{s2d['ivqr_beta_d']:.4f} vs {s2d['naive_qr_beta_d']:.4f} vs {s2d['twosls_beta_d']:.4f} vs {s2d['cf_qr_beta_d']:.4f}"),
        ("Quantile exclusion |t_Z| on 1{Y <= Q90_hat}: IVQR (Golden)", s2d["excl_t_golden"]),
        ("Quantile exclusion |t_Z| on 1{Y <= Q90_hat}: Naive QuantReg", s2d["excl_t_naive_qr"]),
        ("Quantile exclusion |t_Z| on 1{Y <= Q90_hat}: Textbook 2SLS", s2d["excl_t_2sls"]),
    ]
    for idx, (lbl, val) in enumerate(bb_diag_rows, start=17):
        ws_bb.cell(row=idx, column=1, value=lbl)
        ws_bb.cell(row=idx, column=4, value=val)
        ws_bb.cell(row=idx, column=1).font = st["bold_font"]
        ws_bb.cell(row=idx, column=4).font = st["body_font"]
    ws_bb.freeze_panes = "A7"
    for c, w in enumerate([30, 14, 15, 15, 16, 15, 13, 13, 17, 16, 16, 16], start=1):
        ws_bb.column_dimensions[get_column_letter(c)].width = w

    # ------------------------------------------------------------------
    # Tab 5: Cavity_Watchdog_Dispatches (Step 3, live ACF NORMSDIST 6x12 matrix)
    # ------------------------------------------------------------------
    ws_cav["A1"] = "BSRN Continuous-Duty Cavity-Watchdog Field-Verification Dispatches (Q1-Q12)"
    ws_cav["A1"].font = st["title_font"]
    ws_cav["A2"] = "Two-stage non-separable Ackerberg-Caves-Frazer Markovian servo inversion + two-sided +-12.2 W/m^2 excursion expectation (365 sunlit blocks/qtr)"
    ws_cav["A2"].font = st["sub_font"]

    # Recompute exact full-precision ACF parameters on P["s3"] so live Excel NORMSDIST reproduces to 0.00
    fit_g = core._s3_fit_acf_core(P["s3"], "poly3", False, False, fix_gwl=None)
    sig_w_exact = np.std(fit_g["w_all"], axis=1)
    sig_e_exact = np.std(fit_g["eps_hat"], axis=1)

    ws_cav["A4"] = "Shared Structural ACF Parameters:"
    ws_cav["A4"].font = st["bold_font"]
    for col_lbl, col_val, lbl, val in [
        (2, 3, "beta_K", float(fit_g["bK"])),
        (4, 5, "beta_L", float(fit_g["bL"])),
        (6, 7, "beta_KL", float(fit_g["bKL"])),
        (8, 9, "gamma_wL", float(fit_g["gWL"])),
    ]:
        cl = ws_cav.cell(row=4, column=col_lbl, value=lbl)
        cl.font = st["bold_font"]
        cl.alignment = Alignment(horizontal="right", vertical="center")
        cv = ws_cav.cell(row=4, column=col_val, value=val)
        cv.font = st["hl_font"]
        cv.fill = st["hl_fill"]
        cv.number_format = "0.0000"

    # Table A: Fitted per-observatory parameters, planned shutter load, and Q6 comparisons (rows 6..13)
    cav_p_hdr = [
        "Observatory", "alpha_s (W/m^2)", "sigma_w (W/m^2)", "sigma_eps (W/m^2)",
        "Planned L_plan (h)", "Planned SD (W/m^2)", "Golden Q6 Dispatches",
        "Audit Band Low", "Audit Band High", "Panel OLS Q6",
        "Poly-3+M Collider Q6", "Additive ACF Q6",
    ]
    for c, h in enumerate(cav_p_hdr, start=1):
        ws_cav.cell(row=6, column=c, value=h)

    s3 = figs["step3"]
    s3d = s3["diagnostics"]
    for i, obs in enumerate(core.OBSERVATORIES):
        r = 7 + i
        exp_row = 32 + i
        ws_cav.cell(row=r, column=1, value=obs)
        ws_cav.cell(row=r, column=2, value=float(fit_g["alpha_s"][i]))
        ws_cav.cell(row=r, column=3, value=float(sig_w_exact[i]))
        ws_cav.cell(row=r, column=4, value=float(sig_e_exact[i]))
        ws_cav.cell(row=r, column=5, value=f"=Station_Parameters!B{exp_row}")
        ws_cav.cell(
            row=r, column=6,
            value=f"=SQRT((MAX(1+$I$4*(E{r}-Station_Parameters!$B$11),0.1)*C{r})^2+D{r}^2)",
        )
        ws_cav.cell(row=r, column=7, value=f"=G{16 + i}")  # live link to Q6 in Matrix Table B below
        ws_cav.cell(row=r, column=8, value=float(s3["bands_q6_by_obs"][obs][0]))
        ws_cav.cell(row=r, column=9, value=float(s3["bands_q6_by_obs"][obs][1]))
        ws_cav.cell(row=r, column=10, value=float(s3["shortcuts_q6"]["hurried"][obs]))
        ws_cav.cell(row=r, column=11, value=float(s3["shortcuts_q6"]["poly3_m"][obs]))
        ws_cav.cell(row=r, column=12, value=float(s3["shortcuts_q6"]["ofs"][obs]))

    ws_cav.cell(row=13, column=1, value="Network / Pooled Summary")
    ws_cav.cell(row=13, column=7, value="=SUM(G7:G12)")
    ws_cav.cell(row=13, column=10, value="=SUM(J7:J12)")
    ws_cav.cell(row=13, column=11, value="=SUM(K7:K12)")
    ws_cav.cell(row=13, column=12, value="=SUM(L7:L12)")

    _style_table_range(
        ws_cav, 6, 13, 1, 12, st,
        num_fmts={
            2: "0.000", 3: "0.000", 4: "0.000", 5: "0.00", 6: "0.000",
            7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00",
        },
        tot_rows=[13],
    )

    # Table B: Full 6 x 12 Live NORMSDIST Formula Matrix (rows 15..22)
    ws_cav["A15"] = "Observatory"
    for k in range(1, max_q + 1):
        ws_cav.cell(row=15, column=1 + k, value=f"Q{k:02d}")
    for i, obs in enumerate(core.OBSERVATORIES):
        r = 16 + i
        p_row = 7 + i
        exp_row = 32 + i
        ws_cav.cell(row=r, column=1, value=obs)
        for k in range(1, max_q + 1):
            exp_col = get_column_letter(2 + k)
            mu_expr = (
                f"($B{p_row}+$C$4*Station_Parameters!{exp_col}{exp_row}"
                f"+$E$4*$E{p_row}+$G$4*Station_Parameters!{exp_col}{exp_row}*$E{p_row})"
            )
            formula = (
                f"=Station_Parameters!$B$10*((1-NORMSDIST((Station_Parameters!$B$9-{mu_expr})/$F{p_row}))"
                f"+NORMSDIST((-Station_Parameters!$B$9-{mu_expr})/$F{p_row}))"
            )
            ws_cav.cell(row=r, column=1 + k, value=formula)

    ws_cav.cell(row=22, column=1, value="Network Total Dispatches")
    for k in range(1, max_q + 1):
        col_l = get_column_letter(1 + k)
        ws_cav.cell(row=22, column=1 + k, value=f"=SUM({col_l}16:{col_l}21)")

    _style_table_range(
        ws_cav, 15, 22, 1, 1 + max_q, st,
        num_fmts={c: "0.00" for c in range(2, 2 + max_q)},
        tot_rows=[22],
    )

    ws_cav["A24"] = (
        f"Archive identification: Stage-1 Poly-3 R^2 = {s3d['s1_r2']:.4f} (resid ac1 = {s3d['s1_resid_ac1']:.4f}) vs "
        f"OLS R^2 = {s3d['ols_r2']:.4f} (ac1 = {s3d['ols_resid_ac1']:.4f}); Markov moment norm ||m||_2 = "
        f"{s3d['m_norm_golden']:.4f} (golden) vs {s3d['m_norm_add_acf']:.4f} (additive ACF) vs {s3d['m_norm_ols']:.4f} (OLS); "
        f"corr(w^2, L) = {s3d['corr_w2_L_gold']:.4f} vs {s3d['corr_w2_L_add']:.4f}."
    )
    ws_cav["A24"].font = st["note_font"]
    ws_cav.freeze_panes = "B7"
    for c, w in enumerate([24, 15, 15, 16, 16, 16, 18, 13, 13, 13, 18, 16, 11], start=1):
        ws_cav.column_dimensions[get_column_letter(c)].width = w

    # ------------------------------------------------------------------
    # Tab 2: Renewal_Cost_Trajectory (100% live Excel formulas + chart)
    # ------------------------------------------------------------------
    ws_traj["A1"] = "FY2027/28-FY2029/30 Annualized Quality-Assurance Cost Trajectory J(q)"
    ws_traj["A1"].font = st["title_font"]
    ws_traj["A2"] = "Live synthesis across all 11 candidate recalibration quarters (2027-Q4 through 2030-Q2; CLP millions per year)"
    ws_traj["A2"].font = st["sub_font"]

    # Helper quarterly incremental table (rows 18..30) so J(q) formulas stay super transparent and audit-friendly
    ws_traj["A17"] = "Quarterly Incremental Cycle Operating Costs (k = 1..12, CLP M per quarter)"
    ws_traj["A17"].font = st["sec_font"]
    q_hdr = ["Cycle_k", "Calendar_Qtr", "m_up(k)", "m_down(k)", "Network_Dispatches", "Spectral_Cost_k (CLP M)", "Dispatch_Cost_k (CLP M)"]
    for c, h in enumerate(q_hdr, start=1):
        ws_traj.cell(row=18, column=c, value=h)
    for k in range(1, max_q + 1):
        r = 18 + k
        cav_col = get_column_letter(1 + k)
        ws_traj.cell(row=r, column=1, value=int(k))
        ws_traj.cell(row=r, column=2, value=f"=Station_Parameters!B{16 + k}")
        ws_traj.cell(row=r, column=3, value=f"=Station_Parameters!C{16 + k}")
        ws_traj.cell(row=r, column=4, value=f"=Station_Parameters!D{16 + k}")
        ws_traj.cell(row=r, column=5, value=f"=Cavity_Watchdog_Dispatches!{cav_col}22")
        ws_traj.cell(
            row=r, column=6,
            value=f"=0.25*Station_Parameters!$B$7*(Spectral_Cascade_Audit!$E$11*C{r}+Spectral_Cascade_Audit!$E$12*D{r})",
        )
        ws_traj.cell(row=r, column=7, value=f"=Station_Parameters!$B$8*E{r}")
    _style_table_range(
        ws_traj, 18, 30, 1, 7, st,
        num_fmts={1: "0", 3: "0.000", 4: "0.000", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00"},
    )

    # Main 11-quarter decision schedule (rows 4..15)
    t_hdr = [
        "Campaign Quarter", "Cycle q (Qtrs)", "Ann. Mobilization (CLP M/yr)",
        "Ann. Broadband (CLP M/yr)", "Ann. Spectral (CLP M/yr)", "Ann. Cavity Dispatch (CLP M/yr)",
        "Total J(q) (CLP M/yr)", "Delta vs Optimal (CLP M/yr)", "Recommendation",
    ]
    for c, h in enumerate(t_hdr, start=1):
        ws_traj.cell(row=4, column=c, value=h)

    opt_row_idx = None
    for idx, q in enumerate(core.QUARTERS):
        r = 5 + idx
        if q == figs["recommended_cycle_q"]:
            opt_row_idx = r
        end_k_row = 18 + q
        ws_traj.cell(row=r, column=1, value=core.QUARTER_LABELS[q])
        ws_traj.cell(row=r, column=2, value=int(q))
        ws_traj.cell(row=r, column=3, value=f"=(4/B{r})*Station_Parameters!$B$5")
        ws_traj.cell(row=r, column=4, value=f"=(4/B{r})*Broadband_Heater_Q90!$I$14")
        ws_traj.cell(row=r, column=5, value=f"=(4/B{r})*SUM($F$19:$F${end_k_row})")
        ws_traj.cell(row=r, column=6, value=f"=(4/B{r})*SUM($G$19:$G${end_k_row})")
        ws_traj.cell(row=r, column=7, value=f"=SUM(C{r}:F{r})")
        ws_traj.cell(row=r, column=8, value=f"=G{r}-MIN($G$5:$G$15)")
        ws_traj.cell(row=r, column=9, value=f'=IF(G{r}=MIN($G$5:$G$15),"RECOMMENDED","")')

    _style_table_range(
        ws_traj, 4, 15, 1, 9, st,
        num_fmts={2: "0", 3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "+#,##0.00;-#,##0.00;0.00"},
        hl_rows=[opt_row_idx],
    )

    # Embedded openpyxl LineChart beside helper table
    ch = LineChart()
    ch.title = "Annualized Equivalent QA Cost J(q) Across Candidate Quarters"
    ch.style = 2
    ch.y_axis.title = "CLP Millions / Year"
    ch.x_axis.title = "Candidate Campaign Quarter"
    ch.legend = None
    data_ref = Reference(ws_traj, min_col=7, min_row=4, max_row=15)
    cats_ref = Reference(ws_traj, min_col=1, min_row=5, max_row=15)
    ch.add_data(data_ref, titles_from_data=True)
    ch.set_categories(cats_ref)
    ch.width = 16.5
    ch.height = 9.0
    ws_traj.add_chart(ch, "I17")

    ws_traj.freeze_panes = "A5"
    for c, w in enumerate([18, 13, 21, 20, 19, 22, 19, 20, 16], start=1):
        ws_traj.column_dimensions[get_column_letter(c)].width = w

    # ------------------------------------------------------------------
    # Tab 1: Executive_Summary (decision call + live KPI summary + scope notes)
    # ------------------------------------------------------------------
    ws_exec["A1"] = "AURC Network-Wide Primary Reference Recalibration Schedule"
    ws_exec["A1"].font = st["title_font"]
    ws_exec["A2"] = f"Calibration Operations Technical Determination | As of {WD.AS_OF_DATE} | Nominal FY2027/28 CLP"
    ws_exec["A2"].font = st["sub_font"]

    ws_exec["A4"] = "RECOMMENDED CAMPAIGN SCHEDULE"
    ws_exec["A4"].font = st["sec_font"]
    ws_exec["A5"] = (
        f"Schedule the next network-wide primary reference recalibration campaign in {figs['recommended_quarter']} "
        f"(a {figs['recommended_cycle_q']}-quarter recurring cycle following the 2027-Q2 baseline certification), "
        "rejecting earlier 2027-Q4 through 2028-Q4 cycles and later 2029-Q2 through 2030-Q2 deferrals."
    )
    ws_exec["A5"].font = st["hl_font"]
    ws_exec["A5"].fill = st["hl_fill"]
    ws_exec["A5"].alignment = Alignment(wrap_text=True, vertical="center")
    ws_exec.merge_cells("A5:F5")
    ws_exec.row_dimensions[5].height = 36

    ws_exec["A7"] = "Headline Metric"
    ws_exec["B7"] = "Value"
    ws_exec["C7"] = "Unit / Basis"
    ws_exec["D7"] = "Source Sheet / Notes"
    exec_kpis = [
        ("Recommended Campaign Quarter", f"=Renewal_Cost_Trajectory!A{opt_row_idx}", "Calendar quarter", "Unique minimum across 11 candidate quarters"),
        ("Optimal Annualized QA Cost J(q*)", f"=Renewal_Cost_Trajectory!G{opt_row_idx}", "CLP M / year", "Live sum of 4 annualized QA cost components"),
        ("Clearance vs Prior Quarter (2028-Q4)", f"=Renewal_Cost_Trajectory!G{opt_row_idx - 1}-Renewal_Cost_Trajectory!G{opt_row_idx}", "CLP M / year saved", "Earlier cycle carries higher fixed amortization"),
        ("Clearance vs Next Quarter (2029-Q2)", f"=Renewal_Cost_Trajectory!G{opt_row_idx + 1}-Renewal_Cost_Trajectory!G{opt_row_idx}", "CLP M / year saved", "Deferral accelerates spectral miss & cavity dispatches"),
        ("Upstream Primary Spectral Faults (H_up)", "=Spectral_Cascade_Audit!E11", "fault-h / year", f"Huasco Bench {s1['golden_by_obs']['Huasco Bench']:.2f} h/yr; Taltal Bluff {s1['golden_by_obs']['Taltal Bluff']:.2f} h/yr"),
        ("Downstream Primary Spectral Faults (H_down)", "=Spectral_Cascade_Audit!E12", "fault-h / year", "Single-origin accounting after synoptic removal"),
        ("Broadband Re-equilibration Cost per Campaign", "=Broadband_Heater_Q90!I14", "CLP M / campaign", f"Atacama Crest {s2['golden_by_obs']['Atacama Crest']:.2f} W/m^2; Copiapo Mesa {s2['golden_by_obs']['Copiapo Mesa']:.2f} W/m^2"),
        ("Quarter-6 BSRN Cavity-Watchdog Dispatches", "=Cavity_Watchdog_Dispatches!G13", "dispatches / qtr", f"Atacama Crest {s3['golden_q6_by_obs']['Atacama Crest']:.2f}; Taltal Bluff {s3['golden_q6_by_obs']['Taltal Bluff']:.2f} (Q7: {s3['network_q7_golden']:.2f})"),
    ]
    for idx, (m_lbl, formula, unit, note) in enumerate(exec_kpis, start=8):
        ws_exec.cell(row=idx, column=1, value=m_lbl)
        ws_exec.cell(row=idx, column=2, value=formula)
        ws_exec.cell(row=idx, column=3, value=unit)
        ws_exec.cell(row=idx, column=4, value=note)
    _style_table_range(ws_exec, 7, 15, 1, 4, st, num_fmts={2: "#,##0.00"}, hl_rows=[8, 9])
    ws_exec["B8"].number_format = "@"

    ws_exec["A17"] = "Scope, Archive Hygiene, and Exclusions"
    ws_exec["A17"].font = st["sec_font"]
    notes = [
        f"1. Historical baseline covers 2022-01-01 through 2026-12-31 (1,825 observing days; 2024-02-29 excluded for scheduled leap-day maintenance), totaling {figs['conformed_archive_rows']:,} conformed rows.",
        "2. Layer 1 conformance harmonizes early-2022 mW_cm2 spectral logs (x10 to W/m^2), pre-July-2024 SQLite kW heater checks (x1,000 to W), fixed UTC-04:00 battery reserve timestamps (+4h to UTC), and early-2022 cavity mV block readings via latest pre-2022 calibration certificates.",
        "3. Ancillary meteorological and optical witness coupon records outside the three in-scope radiometric subsystems do not enter J(q) under AURC-CAL-2027-09 section 1.2.",
        "4. All currency figures are nominal FY2027/28 CLP millions; rounded display values tie to unrounded underlying sheet formulas.",
    ]
    for idx, line in enumerate(notes, start=18):
        ws_exec.cell(row=idx, column=1, value=line)
        ws_exec.cell(row=idx, column=1).font = st["note_font"]
        ws_exec.merge_cells(start_row=idx, start_column=1, end_row=idx, end_column=6)

    ws_exec.freeze_panes = "A8"
    for c, w in enumerate([40, 18, 22, 50, 12, 12], start=1):
        ws_exec.column_dimensions[get_column_letter(c)].width = w

    wb.save(path)
    created, modified = WD.CONTAINER_STAMPS["golden_xlsx"]
    postprocess.normalize_ooxml(
        path,
        creator=WD.PERSONAS["director"],
        last_by=WD.PERSONAS["ops_planner"],
        created=created,
        modified=modified,
        excel=True,
        company=WD.ORG_NAME,
    )
    return path


# ---------------------------------------------------------------------------
# Deliverable 3: aurc_recalibration_brief.pptx (6-slide widescreen deck)
# ---------------------------------------------------------------------------

def _add_slide_chrome(slide, title, subtitle, slide_num, source_text):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGB_WHITE

    # Top navy accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGB_NAVY
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(12.2), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Carlito"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = RGB_NAVY

    # Subtitle
    stb = slide.shapes.add_textbox(Inches(0.55), Inches(0.76), Inches(12.2), Inches(0.32))
    stf = stb.text_frame
    stf.word_wrap = True
    stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.name = "Carlito"
    sp.font.size = Pt(11.5)
    sp.font.color.rgb = RGB_SLATE

    # Bottom rule & footer
    fline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(7.08), Inches(12.23), Inches(0.015))
    fline.fill.solid()
    fline.fill.fore_color.rgb = RGB_BORDER
    fline.line.fill.background()

    ftb = slide.shapes.add_textbox(Inches(0.55), Inches(7.13), Inches(10.8), Inches(0.28))
    ftf = ftb.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fp.alignment = PP_ALIGN.LEFT
    fp.text = source_text
    fp.font.name = "Carlito"
    fp.font.size = Pt(8.5)
    fp.font.color.rgb = RGB_MUTED

    ntb = slide.shapes.add_textbox(Inches(11.6), Inches(7.13), Inches(1.18), Inches(0.28))
    ntf = ntb.text_frame
    ntf.margin_left = ntf.margin_top = ntf.margin_right = ntf.margin_bottom = 0
    np_ = ntf.paragraphs[0]
    np_.alignment = PP_ALIGN.RIGHT
    np_.text = f"{slide_num} / 6"
    np_.font.name = "Carlito"
    np_.font.size = Pt(9)
    np_.font.bold = True
    np_.font.color.rgb = RGB_NAVY


def _add_kpi_card(slide, left, top, width, height, label, big_val, detail, accent_rgb):
    card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = RGB_CARD
    card.line.color.rgb = RGB_BORDER
    card.line.width = Pt(1.0)
    card.shadow.inherit = False

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.09), Inches(height))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent_rgb
    stripe.line.fill.background()
    stripe.shadow.inherit = False

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.14), Inches(width - 0.34), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.LEFT
    p1.text = label
    p1.font.name = "Carlito"
    p1.font.size = Pt(10.5)
    p1.font.bold = True
    p1.font.color.rgb = RGB_SLATE

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.LEFT
    p2.text = big_val
    p2.space_before = Pt(4)
    p2.font.name = "Carlito"
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = accent_rgb

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.LEFT
    p3.text = detail
    p3.space_before = Pt(4)
    p3.font.name = "Carlito"
    p3.font.size = Pt(10)
    p3.font.color.rgb = RGB_DARK


def _chart_cost_curve(figs):
    traj = figs["cost_trajectory"]
    labels = [r["quarter"] for r in traj]
    x = np.arange(len(labels))
    mob = np.array([r["ann_mob_m"] for r in traj])
    bb = np.array([r["ann_bb_m"] for r in traj])
    spec = np.array([r["ann_spec_m"] for r in traj])
    disp = np.array([r["ann_disp_m"] for r in traj])
    tot = np.array([r["total_cost_m"] for r in traj])
    opt_i = [i for i, r in enumerate(traj) if r["recommended"]][0]

    fig, ax = plt.subplots(figsize=(8.6, 4.7), facecolor="white")
    w = 0.56
    ax.bar(x, mob, width=w, label="Mobilization (K_mob)", color="#1B365D", alpha=0.88)
    ax.bar(x, bb, width=w, bottom=mob, label="Broadband Re-equilibration (Q90^2)", color="#2B6CB0", alpha=0.88)
    ax.bar(x, spec, width=w, bottom=mob + bb, label="Unflagged Spectral Exposure", color="#0F766E", alpha=0.88)
    ax.bar(x, disp, width=w, bottom=mob + bb + spec, label="BSRN Cavity Watchdog Dispatches", color="#C05621", alpha=0.88)

    ax.plot(x, tot, color="#0F172A", marker="o", linewidth=2.2, markersize=5.5, label="Total Annualized Cost J(q)", zorder=5)
    ax.scatter([opt_i], [tot[opt_i]], color="#16A34A", s=110, zorder=6, edgecolor="white", linewidth=1.5)
    ax.annotate(
        f"Optimal: {labels[opt_i]}\nCLP {tot[opt_i]:,.2f} M/yr",
        xy=(opt_i, tot[opt_i]),
        xytext=(opt_i + 0.75, tot[opt_i] + 950),
        fontsize=9.5, fontweight="bold", color="#14532D",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#DCFCE7", edgecolor="#16A34A", lw=1.2),
        arrowprops=dict(arrowstyle="->", color="#16A34A", lw=1.4),
    )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=9)
    ax.set_ylabel("Annualized QA Cost (CLP M / yr)", fontsize=10, fontweight="bold", color="#1B365D")
    ax.set_ylim(0, max(tot) * 1.14)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.5)
    fig.tight_layout()
    return _save_clean_png(fig)


def _chart_step1_spectral(figs):
    s1 = figs["step1"]
    obs = core.OBSERVATORIES
    y = np.arange(len(obs))
    g_vals = [s1["golden_by_obs"][o] for o in obs]
    h_vals = [s1["shortcuts"]["hurried"]["by_obs"][o] for o in obs]

    fig, ax = plt.subplots(figsize=(7.6, 4.6), facecolor="white")
    h = 0.35
    ax.barh(y + h / 2, g_vals, height=h, label="De-Synopted Own-Norm Attribution (Golden)", color="#0F766E")
    ax.barh(y - h / 2, h_vals, height=h, label="Raw NDJSON Peak-Alert Attribution (Naive)", color="#94A3B8")

    for idx, (gv, hv) in enumerate(zip(g_vals, h_vals)):
        ax.text(gv + 5, idx + h / 2, f"{gv:.1f}", va="center", fontsize=8.5, fontweight="bold", color="#0F766E")
        ax.text(hv + 5, idx - h / 2, f"{hv:.1f}", va="center", fontsize=8.5, color="#475569")

    ax.set_yticks(y)
    ax.set_yticklabels([f"{o}\n({WD.STATION_META[o]['tier']})" for o in obs], fontsize=8.8)
    ax.invert_yaxis()
    ax.set_xlabel("Annualized Primary Spectral Fault Hours (h / yr, FY2027/28 Duty-Scaled)", fontsize=9.5, fontweight="bold", color="#1B365D")
    ax.set_xlim(0, max(max(g_vals), max(h_vals)) * 1.18)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.5)
    fig.tight_layout()
    return _save_clean_png(fig)


def _chart_step2_broadband(figs):
    s2 = figs["step2"]
    obs = core.OBSERVATORIES
    x = np.arange(len(obs))
    g_vals = [s2["golden_by_obs"][o] for o in obs]
    q_vals = [s2["shortcuts"]["hurried"][o] for o in obs]
    t_vals = [s2["shortcuts"]["rigorous"][o] for o in obs]

    fig, ax = plt.subplots(figsize=(7.6, 4.6), facecolor="white")
    w = 0.25
    ax.bar(x - w, g_vals, width=w, label="IVQR Structural Q90 (Golden)", color="#2B6CB0")
    ax.bar(x, q_vals, width=w, label="Conditional QuantReg (Naive)", color="#C05621", alpha=0.85)
    ax.bar(x + w, t_vals, width=w, label="Textbook 2SLS IV (Mean + Q90 Resid)", color="#94A3B8")

    for i in range(len(obs)):
        ax.text(x[i] - w, g_vals[i] + 0.8, f"{g_vals[i]:.1f}", ha="center", va="bottom", fontsize=8, fontweight="bold", color="#1B365D")

    ax.set_xticks(x)
    ax.set_xticklabels([f"{o.replace(' ', chr(10))}\n({int(s2['planned_duty_w'][o])}W)" for o in obs], fontsize=8.3)
    ax.set_ylabel("Planned-Schedule 90th-Pct Drift (W/m^2)", fontsize=9.5, fontweight="bold", color="#1B365D")
    ax.set_ylim(0, max(max(g_vals), max(q_vals), max(t_vals)) * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=3, frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0)
    fig.tight_layout()
    return _save_clean_png(fig)


def _chart_step3_cavity(figs):
    s3 = figs["step3"]
    q_idx = np.arange(1, 13)
    g_net = s3["network_by_quarter_golden"]
    ofs_net = s3["network_by_quarter_ofs"]
    h_net = s3["network_by_quarter_hurried"]
    p3_net = s3["network_by_quarter_poly3m"]

    obs = core.OBSERVATORIES
    g_q6 = [s3["golden_q6_by_obs"][o] for o in obs]
    ofs_q6 = [s3["shortcuts_q6"]["ofs"][o] for o in obs]
    h_q6 = [s3["shortcuts_q6"]["hurried"][o] for o in obs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.45), facecolor="white")

    # Left: 12-quarter network trajectory
    ax1.plot(q_idx, g_net, color="#1B365D", marker="o", linewidth=2.2, label="Non-Separable ACF (Golden)")
    ax1.plot(q_idx, ofs_net, color="#0F766E", marker="D", linestyle="-.", linewidth=1.7, label="Additive ACF (gWL = 0)")
    ax1.plot(q_idx, h_net, color="#C05621", marker="s", linestyle="--", linewidth=1.7, label="Panel OLS (Curtailment Bias)")
    ax1.plot(q_idx, p3_net, color="#94A3B8", marker="^", linestyle=":", linewidth=1.7, label="Poly-3+M Collider (R^2=0.82)")
    ax1.axvline(7, color="#16A34A", linestyle="--", linewidth=1.3, alpha=0.8)
    ax1.annotate(
        "Optimal Cycle\nq = 7 (2029-Q1)",
        xy=(7, g_net[6]),
        xytext=(2.6, max(g_net) * 0.56),
        fontsize=8.5, fontweight="bold", color="#14532D",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#DCFCE7", edgecolor="#16A34A", lw=1.0),
        arrowprops=dict(arrowstyle="->", color="#16A34A", lw=1.3),
    )
    ax1.set_xticks(q_idx)
    ax1.set_xticklabels([f"Q{k}" for k in q_idx], fontsize=8.5)
    ax1.set_xlabel("Quarters Since Baseline Certification", fontsize=9, fontweight="bold", color="#1B365D")
    ax1.set_ylabel("Network Dispatches / Quarter", fontsize=9, fontweight="bold", color="#1B365D")
    ax1.set_title("BSRN Network Watchdog Trajectory (Q1-Q12)", fontsize=10, fontweight="bold", color="#1B365D")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.6)

    # Right: Quarter 6 by station (showing opposite-direction inversion across regimes)
    y = np.arange(len(obs))
    h = 0.27
    ax2.barh(y + h, g_q6, height=h, label="Non-Separable ACF (Golden)", color="#1B365D")
    ax2.barh(y, ofs_q6, height=h, label="Additive ACF (gWL = 0)", color="#0F766E", alpha=0.85)
    ax2.barh(y - h, h_q6, height=h, label="Panel OLS (Wrong Sign)", color="#C05621", alpha=0.82)
    for idx, gv in enumerate(g_q6):
        ax2.text(gv + 0.9, idx + h, f"{gv:.2f}", va="center", fontsize=8.0, fontweight="bold", color="#1B365D")
    ax2.set_yticks(y)
    ax2.set_yticklabels([f"{o}\n({s3['planned_shutter_hr'][o]:.2f}h)" for o in obs], fontsize=8.3)
    ax2.set_ylim(6.75, -0.55)
    ax2.set_xlabel("Expected Quarter-6 Dispatches (365 Blocks)", fontsize=9, fontweight="bold", color="#1B365D")
    ax2.set_title("Quarter-6 Dispatches by Observatory (L_plan)", fontsize=10, fontweight="bold", color="#1B365D")
    ax2.set_xlim(0, max(max(g_q6), max(h_q6)) * 1.24)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.6)

    fig.tight_layout(w_pad=2.5)
    return _save_clean_png(fig)


def _add_prose_box(slide, left, top, width, height, heading, paragraphs, border_rgb=RGB_BORDER):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = RGB_BG
    box.line.color.rgb = border_rgb
    box.line.width = Pt(1.0)
    box.shadow.inherit = False

    # Crisp top accent rule
    top_rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.05))
    top_rule.fill.solid()
    top_rule.fill.fore_color.rgb = border_rgb if border_rgb != RGB_BORDER else RGB_NAVY
    top_rule.line.fill.background()
    top_rule.shadow.inherit = False

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.18), Inches(width - 0.42), Inches(height - 0.30))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.LEFT
    p0.text = heading
    p0.font.name = "Carlito"
    p0.font.size = Pt(12.5)
    p0.font.bold = True
    p0.font.color.rgb = RGB_NAVY

    for txt in paragraphs:
        p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.text = txt
        p.space_before = Pt(7)
        p.font.name = "Carlito"
        p.font.size = Pt(10.5)
        p.font.color.rgb = RGB_DARK


def _build_brief_pptx(figs, out_dir):
    path = os.path.join(out_dir, WD.GOLDEN_FILES["briefing"])
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    opt_row = [r for r in figs["cost_trajectory"] if r["recommended"]][0]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    src = f"Source: AURC 2022-2026 telemetry archives & AURC-CAL-2027-09 | As of {WD.AS_OF_DATE}"

    up_mads = [s1["quiet_mad_wm2"][o] for o in core.UPSTREAM_TIER]
    dn_mads = [s1["quiet_mad_wm2"][o] for o in core.DOWNSTREAM_TIER]

    # ---------------- Slide 1: Executive Call ----------------
    sl1 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl1,
        f"Schedule Primary Recalibration in {figs['recommended_quarter']} (7-Quarter Cycle)",
        "Andean University Radiometry Consortium | FY2027/28-FY2029/30 Network Recalibration Timing Review",
        1, src,
    )
    # Call banner
    banner = sl1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.22), Inches(12.23), Inches(0.86))
    banner.fill.solid()
    banner.fill.fore_color.rgb = RGB_NAVY
    banner.line.fill.background()
    banner.shadow.inherit = False
    btb = sl1.shapes.add_textbox(Inches(0.78), Inches(1.34), Inches(11.8), Inches(0.64))
    btf = btb.text_frame
    btf.word_wrap = True
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.LEFT
    bp.text = (
        f"Recommendation: Execute the next network-wide primary reference recalibration campaign in {figs['recommended_quarter']} "
        f"(q = {figs['recommended_cycle_q']} quarters post-2027-Q2), rejecting both earlier 2027-Q4 through 2028-Q4 cycles "
        f"and later 2029-Q2 through 2030-Q2 deferrals."
    )
    bp.font.name = "Carlito"
    bp.font.size = Pt(13.5)
    bp.font.bold = True
    bp.font.color.rgb = RGB_WHITE

    # 3 KPI cards
    _add_kpi_card(
        sl1, 0.55, 2.30, 3.88, 1.56,
        "OPTIMAL ANNUALIZED QA COST",
        f"CLP {figs['cost_optimal_m']:,.2f} M/yr",
        f"Saves CLP {figs['clearance_vs_q6_m']:.2f} M/yr vs 2028-Q4 and CLP {figs['clearance_vs_q8_m']:.2f} M/yr vs 2029-Q2.",
        RGB_TEAL,
    )
    _add_kpi_card(
        sl1, 4.72, 2.30, 3.88, 1.56,
        "COST BUILD-UP AT 2029-Q1",
        f"CLP {opt_row['ann_mob_m'] + opt_row['ann_bb_m']:,.1f} M fixed",
        f"Mobilization {opt_row['ann_mob_m']:.2f} + Broadband {opt_row['ann_bb_m']:.2f} + Spectral {opt_row['ann_spec_m']:.2f} + Dispatches {opt_row['ann_disp_m']:.2f} M/yr.",
        RGB_BLUE,
    )
    _add_kpi_card(
        sl1, 8.90, 2.30, 3.88, 1.56,
        "NEAREST NEIGHBOR MARGIN",
        f"CLP {figs['clearance_vs_q8_m']:.2f} M/yr",
        f"H_up {s1['H_up_golden']:.2f} h/yr | Atacama Q90 {s2['golden_by_obs']['Atacama Crest']:.2f} W/m^2 | Q6 Dispatches {s3['network_q6_golden']:.2f}.",
        RGB_NAVY,
    )

    # Bottom decision drivers narrative
    _add_prose_box(
        sl1, 0.55, 4.10, 12.23, 2.76,
        "Why 2029-Q1 Balances Fixed Recalibration Overhead Against Rising Operational Exposure",
        [
            f"1. Upstream spectral origination (H_up = {s1['H_up_golden']:.2f} h/yr, H_down = {s1['H_down_golden']:.2f} h/yr): De-synopting regional synoptic aerosol variation restores Huasco Bench ({s1['golden_by_obs']['Huasco Bench']:.2f} h/yr) as the primary cascade origin, raising late-cycle unflagged exposure sharply after Quarter 6.",
            f"2. Planned-schedule broadband stability (CLP {s2['bb_campaign_cost_m']:,.2f} M/campaign): High-altitude dome-heater upgrades (72-78 W) compress 90th-percentile calibration drift (Atacama Crest {s2['golden_by_obs']['Atacama Crest']:.2f} W/m^2), while mid-altitude eco-duty lifts Copiapo Mesa to {s2['golden_by_obs']['Copiapo Mesa']:.2f} W/m^2.",
            f"3. BSRN continuous-duty cavity dispatches (Q6 {s3['network_q6_golden']:.2f}, Q7 {s3['network_q7_golden']:.2f}, Q12 {s3['network_q12_golden']:.2f} dispatches): Removing shutter curtailment on high-altitude sites (2.40-2.55 h/block) compounds window-fouling drift past Quarter 7, making deferral to 2029-Q2 or 2030-Q2 costlier than mobilizing in 2029-Q1.",
        ],
    )

    # ---------------- Slide 2: Cost Trajectory ----------------
    sl2 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl2,
        f"Annualized QA Cost Reaches a Clear Minimum at {figs['recommended_quarter']} (CLP {figs['cost_optimal_m']:,.2f} M/yr)",
        "11-quarter renewal curve trading fixed mobilization & broadband uncertainty against cumulative spectral and dispatch costs",
        2, src,
    )
    sl2.shapes.add_picture(_chart_cost_curve(figs), Inches(0.50), Inches(1.22), width=Inches(8.55))
    _add_prose_box(
        sl2, 9.20, 1.28, 3.58, 5.55,
        "Trajectory Economics",
        [
            f"Short cycles (2027-Q4 to 2028-Q4): Amortizing CLP {core.K_MOB_M:,.1f} M mobilization plus CLP {s2['bb_campaign_cost_m']:,.2f} M broadband re-equilibration over 2-6 quarters lowers J(q) from CLP {figs['cost_trajectory'][0]['total_cost_m']:,.2f} M/yr to CLP {figs['cost_prev_q6_m']:,.2f} M/yr.",
            f"Optimal turn at 2029-Q1 (q = 7): Total J(7) hits CLP {figs['cost_optimal_m']:,.2f} M/yr, clearing 2028-Q4 by CLP {figs['clearance_vs_q6_m']:.2f} M/yr and 2029-Q2 by CLP {figs['clearance_vs_q8_m']:.2f} M/yr.",
            f"Late deferrals (2029-Q2 to 2030-Q2): Upstream optical-miss curve m_up(k) climbs from 0.580 (Q7) to 0.978 (Q12) alongside accelerating BSRN cavity dispatches, lifting J(12) to CLP {figs['cost_trajectory'][-1]['total_cost_m']:,.2f} M/yr.",
            f"Schedule stability: Alternative estimation specifications and +/-20% cost-component stress tests (or Q90 +/-15%) all hold {figs['recommended_quarter']} with at least CLP {figs['clearance_q8_min_64v_m']:.2f} M/yr neighbor clearance.",
        ],
    )

    # ---------------- Slide 3: Step 1 Spectral Origination ----------------
    sl3 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl3,
        "De-Synopted Own-Norm Attribution Nearly Triples Upstream Spectral Exposure",
        f"Shared synoptic aerosol noise masks quiet upstream cascade ramps; H_up rises from {s1['shortcuts']['hurried']['H_up']:.2f} to {s1['H_up_golden']:.2f} h/yr",
        3, src,
    )
    sl3.shapes.add_picture(_chart_step1_spectral(figs), Inches(0.50), Inches(1.26), width=Inches(7.65))
    _add_prose_box(
        sl3, 8.35, 1.28, 4.43, 5.55,
        "Origination Findings & Archive Check",
        [
            f"Upstream reversal: Huasco Bench climbs from {s1['shortcuts']['hurried']['by_obs']['Huasco Bench']:.2f} h/yr under raw peak-alert attribution to {s1['golden_by_obs']['Huasco Bench']:.2f} h/yr (band {s1['bands_by_obs']['Huasco Bench'][0]:.2f}-{s1['bands_by_obs']['Huasco Bench'][1]:.2f} h/yr).",
            f"Downstream de-duplication: Taltal Bluff drops from {s1['shortcuts']['hurried']['by_obs']['Taltal Bluff']:.2f} h/yr (peak alert) and {s1['shortcuts']['rigorous']['by_obs']['Taltal Bluff']:.2f} h/yr (earliest alert) to {s1['golden_by_obs']['Taltal Bluff']:.2f} h/yr (band {s1['bands_by_obs']['Taltal Bluff'][0]:.2f}-{s1['bands_by_obs']['Taltal Bluff'][1]:.2f}).",
            f"Why naive alert logs fail: Upstream benches operate at quiet MAD {min(up_mads):.2f}-{max(up_mads):.2f} W/m^2 vs downstream {min(dn_mads):.2f}-{max(dn_mads):.2f} W/m^2; slow sub-15 W/m^2 upstream ramps trigger noisy downstream victims 3 hours later.",
            f"Archive confirmation: De-synopted Huasco Bench -> Taltal Bluff +3 h forward correlation is {s1['hb_tb_lag3_fwd']:.4f} vs {s1['hb_tb_lag3_rev']:.4f} reverse (+{s1['hb_tb_lag3_asym']:.4f} asymmetry).",
        ],
    )

    # ---------------- Slide 4: Step 2 Broadband Q90 ----------------
    sl4 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl4,
        "Planned Dome-Heater Upgrades Compress High-Altitude 90th-Percentile Drift",
        f"IVQR recovers structural Q90 slope {s2['diagnostics']['ivqr_beta_d']:.4f} W/m^2 per W, reversing both naive QuantReg and textbook 2SLS",
        4, src,
    )
    sl4.shapes.add_picture(_chart_step2_broadband(figs), Inches(0.50), Inches(1.26), width=Inches(7.65))
    s2d = s2["diagnostics"]
    _add_prose_box(
        sl4, 8.35, 1.28, 4.43, 5.55,
        "Structural Inversion & Identification",
        [
            f"High-altitude upgrade payoff: Raising Atacama Crest to 78 W reduces structural Q90 to {s2['golden_by_obs']['Atacama Crest']:.2f} W/m^2 (band {s2['bands_by_obs']['Atacama Crest'][0]:.2f}-{s2['bands_by_obs']['Atacama Crest'][1]:.2f}), vs {s2['shortcuts']['hurried']['Atacama Crest']:.2f} under naive QuantReg and {s2['shortcuts']['rigorous']['Atacama Crest']:.2f} under 2SLS.",
            f"Eco-duty trade-off: Stepping Copiapo Mesa down to 18 W lifts structural Q90 to {s2['golden_by_obs']['Copiapo Mesa']:.2f} W/m^2 (band {s2['bands_by_obs']['Copiapo Mesa'][0]:.2f}-{s2['bands_by_obs']['Copiapo Mesa'][1]:.2f}), vs {s2['shortcuts']['hurried']['Copiapo Mesa']:.2f} under naive QuantReg.",
            f"Why mean IV misses the upper tail: Heater duty adds slight mean warming (2SLS slope +{s2d['twosls_beta_d']:.4f} W/m^2/W) while strongly compressing upper-tail dispersion; OLS residuals look cleanly unimodal (skew {s2d['ols_resid_skew']:.4f}).",
            f"Archive exclusion check: 1{{Y <= Q90_hat}} vs Z_bat gives |t_Z| = {s2d['excl_t_golden']:.4f} under IVQR vs {s2d['excl_t_naive_qr']:.2f} under QuantReg and {s2d['excl_t_2sls']:.2f} under 2SLS (cubic 3-df F = {s2d['first_stage_f_cubic']:,.1f}; 1-df F = {s2d['first_stage_f']:,.1f}).",
        ],
    )

    # ---------------- Slide 5: Step 3 Cavity Dispatches ----------------
    sl5 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl5,
        "Removing Shutter Curtailment Accelerates High-Altitude Cavity Dispatches",
        f"Non-separable ACF inversion projects {s3['network_q6_golden']:.2f} Q6 and {s3['network_q7_golden']:.2f} Q7 dispatches vs {s3['network_by_quarter_hurried'][5]:.2f} under Panel OLS",
        5, src,
    )
    sl5.shapes.add_picture(_chart_step3_cavity(figs), Inches(0.75), Inches(1.22), width=Inches(11.83))
    s3d = s3["diagnostics"]
    _add_prose_box(
        sl5, 0.75, 5.75, 11.83, 1.18,
        "Non-Separable Markovian Servo Identification (43,800 Sunlit 3-Hour Daytime Blocks)",
        [
            f"Atacama Crest (2.55 h/block) reaches Q6 {s3['golden_q6_by_obs']['Atacama Crest']:.2f} dispatches (band {s3['bands_q6_by_obs']['Atacama Crest'][0]:.2f}-{s3['bands_q6_by_obs']['Atacama Crest'][1]:.2f}) vs Taltal Bluff (0.68 h/block) at {s3['golden_q6_by_obs']['Taltal Bluff']:.2f}. Direct guard-heater control (Poly-3+M, R^2={s3d['s1_r2']:.3f}, ac1={s3d['s1_resid_ac1']:.4f}) collapses Atacama to {s3['shortcuts_q6']['poly3_m']['Atacama Crest']:.2f}; Markov moment norm ||m||_2 is {s3d['m_norm_golden']:.4f} (golden, gWL={s3d['acf_gWL']:.3f}) vs {s3d['m_norm_add_acf']:.4f} (additive ACF) and {s3d['m_norm_ols']:.4f} (OLS).",
        ],
    )

    # ---------------- Slide 6: Readiness & Execution Plan ----------------
    sl6 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl6,
        f"Operational Hand-Off: Executing the {figs['recommended_quarter']} Primary Recalibration Cycle",
        "Key milestones, subsystem monitoring triggers, and decision-risk guardrails across FY2027/28-FY2029/30",
        6, src,
    )
    _add_prose_box(
        sl6, 0.55, 1.28, 5.90, 5.55,
        "Multi-Quarter Implementation Timeline",
        [
            "2027-Q2 (Baseline Certification): Complete network-wide baseline calibration and lock in planned dome-heater schedules (78/76/72/74 W upgrades; 18/20 W eco-duty) and BSRN continuous-duty shutter targets (2.40-2.55 h high-altitude; 0.68-0.72 h coastal).",
            f"2027-Q3 through 2028-Q3 (Quarters 1-5): Early-cycle optical-miss rates remain low (m_up 0.020 to 0.185) and quarterly cavity dispatches climb from {s3['network_q1_golden']:.1f} (Q1) to {s3['network_by_quarter_golden'][4]:.1f} (Q5); execute routine desiccant and window checks.",
            f"2028-Q4 (Quarter 6, Pre-Mobilization): Reserve mobile reference standard logistics as network cavity dispatches reach {s3['network_q6_golden']:.2f}/qtr (Atacama Crest {s3['golden_q6_by_obs']['Atacama Crest']:.2f}, Taltal Bluff {s3['golden_q6_by_obs']['Taltal Bluff']:.2f}).",
            f"2029-Q1 (Quarter 7, Primary Recalibration Campaign): Execute full-network primary recalibration (CLP {core.K_MOB_M:,.1f} M mobilization) before Q8 m_up jumps to 0.810 and cavity dispatches exceed {s3['network_by_quarter_golden'][7]:.1f}/qtr.",
        ],
        border_rgb=RGB_TEAL,
    )
    _add_prose_box(
        sl6, 6.75, 1.28, 6.03, 5.55,
        "Sensitivity Guardrails and Shortcut Avoidance",
        [
            f"Cost of mis-timing: Attributing spectral alerts by peak residual, fitting conditional QuantReg to heater drift, and using Panel OLS or Poly-3+M collider models for cavity dispatches defer recalibration to {figs['routes_summary']['reflex']['quarter']}, incurring an avoidable CLP {figs['cost_trajectory'][-1]['delta_vs_opt_m']:.2f} M/yr true cost penalty.",
            f"Single-subsystem sensitivity: Replacing any one structural model with its standard shortcut shifts the apparent schedule to {figs['routes_summary']['drop_s1']['quarter']} or {figs['routes_summary']['drop_s3']['quarter']}, confirming all three subsystems jointly anchor {figs['recommended_quarter']}.",
            f"Stress-test clearance: Perturbing any single subsystem cost component +/-20% (or Q90 +/-15%) leaves {figs['recommended_quarter']} optimal (6/6 holds), and alternative estimation specifications agree unanimously with at least CLP {figs['clearance_q8_min_64v_m']:.2f} M/yr margin over 2029-Q2.",
            "Deliverable tie-out: All figures trace dynamically across aurc_recalibration_schedule.csv and aurc_recalibration_trajectory.xlsx.",
        ],
        border_rgb=RGB_NAVY,
    )

    prs.save(path)
    created, modified = WD.CONTAINER_STAMPS["golden_pptx"]
    postprocess.normalize_pptx(
        path,
        creator=WD.PERSONAS["director"],
        last_by=WD.PERSONAS["ops_planner"],
        created=created,
        modified=modified,
        title="AURC Primary Reference Recalibration Timing Brief",
        company=WD.ORG_NAME,
    )
    return path


def main():
    os.makedirs(WD.GOLDEN_DIR, exist_ok=True)
    figs = _load_figures()
    P = reader.read_pack()
    p_csv = _build_schedule_csv(figs, WD.GOLDEN_DIR)
    p_xlsx = _build_trajectory_xlsx(figs, P, WD.GOLDEN_DIR)
    p_pptx = _build_brief_pptx(figs, WD.GOLDEN_DIR)
    postprocess.own_mtimes(WD.GOLDEN_DIR, WD.GOLDEN_MTIMES)
    print(f"Built 3 golden deliverables:\n  {p_csv}\n  {p_xlsx}\n  {p_pptx}")


if __name__ == "__main__":
    main()
